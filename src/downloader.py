"""Orquestra downloads paralelos, cache, retomada e rastreabilidade."""
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import hashlib
import json
import shutil
import subprocess
import time
import zipfile

from . import tse, zenodo
from .validacao import ARQUIVOS_ORIGINAIS, extrair_zip, hash_arquivo, validar_csv

def _python_download(url, path, tentativas):
    parcial = path.with_suffix(path.suffix + ".part")
    for tentativa in range(tentativas):
        try:
            offset = parcial.stat().st_size if parcial.exists() else 0
            headers = {"User-Agent": tse.UA, "Accept-Encoding": "identity"}
            if offset:
                headers["Range"] = f"bytes={offset}-"
            with urlopen(Request(url, headers=headers), timeout=90) as r:
                retoma = offset and r.status == 206
                if retoma and not r.headers.get("Content-Range", "").startswith(f"bytes {offset}-"):
                    parcial.unlink(missing_ok=True)
                    raise IOError("Content-Range incompatível")
                recebidos = offset if retoma else 0
                inicial = recebidos
                length = r.headers.get("Content-Length")
                total = int(length) + inicial if length and length.isdigit() else None
                aviso = recebidos + 100 * 1024**2
                with parcial.open("ab" if retoma else "wb") as f:
                    while True:
                        bloco = r.read(4 * 1024**2)
                        if not bloco:
                            break
                        f.write(bloco)
                        recebidos += len(bloco)
                        if recebidos >= aviso:
                            print(f"[{path.name}] {recebidos/1024**2:.0f} MiB", flush=True)
                            aviso += 100 * 1024**2
                if total is not None and recebidos != total:
                    raise IOError("Transferência incompleta")
                cr = r.headers.get("Content-Range", "").rsplit("/", 1)[-1]
                if retoma and cr.isdigit() and recebidos != int(cr):
                    raise IOError("Arquivo parcial")
            parcial.replace(path)
            return
        except Exception as erro:
            if isinstance(erro, HTTPError) and erro.code == 416:
                parcial.unlink(missing_ok=True)
            if tentativa + 1 == tentativas:
                raise
            time.sleep(min(2**tentativa, 15))

def baixar(url, pasta, nome, conexoes=4, tentativas=5, checksum=None, tamanho=None):
    """Cada URL tem cache próprio; nunca mistura parciais de fontes distintas."""
    pasta = Path(pasta)
    pasta.mkdir(parents=True, exist_ok=True)
    prefix = hashlib.sha256(url.encode()).hexdigest()[:16]
    path = pasta / f"{prefix}_{Path(nome).name}"
    inicio = time.monotonic()
    cache = path.exists()
    def validar():
        if tamanho is not None and path.stat().st_size != int(tamanho):
            raise IOError("Tamanho diferente do publicado")
        if checksum:
            algoritmo, esperado = checksum.split(":", 1)
            if hash_arquivo(path, algoritmo) != esperado:
                raise IOError("Checksum diferente do publicado")
        if nome.lower().endswith(".zip") and not zipfile.is_zipfile(path):
            raise IOError("Resposta não é ZIP")
    try:
        if cache:
            try:
                validar()
            except Exception:
                path.unlink(missing_ok=True)
                cache = False
        if not cache:
            aria = shutil.which("aria2c")
            if aria:
                parcial = path.with_suffix(path.suffix + ".aria")
                cmd = [aria, "--continue=true", "--auto-file-renaming=false",
                       "--allow-overwrite=true", "--file-allocation=none",
                       "--check-certificate=true", "--summary-interval=10",
                       "--console-log-level=warn", "--download-result=hide",
                       f"--max-connection-per-server={conexoes}", f"--split={conexoes}",
                       "--min-split-size=10M", f"--max-tries={tentativas}",
                       "--retry-wait=5", "--connect-timeout=30", "--timeout=90",
                       f"--dir={pasta.resolve()}", f"--out={parcial.name}", url]
                try:
                    subprocess.run(cmd, check=True)
                    parcial.replace(path)
                except (OSError, subprocess.CalledProcessError) as erro:
                    print(f"[aria2] {nome}: {erro}; tentando Python", flush=True)
                    # O arquivo segmentado não é um prefixo contíguo; não reutilizar no Python.
                    _python_download(url, path, tentativas)
            else:
                _python_download(url, path, tentativas)
            validar()
        segundos = time.monotonic() - inicio
        return path, {"url": url, "bytes_download": path.stat().st_size,
                      "segundos": round(segundos, 2), "cache_download": cache,
                      "MiB_s": None if cache else round(path.stat().st_size / 1024**2 / max(segundos, .001), 2)}
    except Exception:
        path.unlink(missing_ok=True)
        raise

def obter_dados(raw, cache=None, conexoes=4, simultaneos=3, tentativas=5, fonte_principal="TSE"):
    """Retorna o manifesto após obter e validar os três CSVs nacionais."""
    if fonte_principal not in {"TSE", "ZENODO"}:
        raise ValueError("Fonte principal deve ser TSE ou ZENODO")
    if not 1 <= conexoes <= 4 or not 1 <= simultaneos <= 3 or tentativas < 1:
        raise ValueError("Limites: 1–4 conexões, 1–3 downloads, pelo menos uma tentativa")
    raw = Path(raw)
    raw.mkdir(parents=True, exist_ok=True)
    cache = Path(cache) if cache else raw.parent / "downloads"
    manifest_path = raw / "manifesto_download.json"
    try:
        manifesto = json.loads(manifest_path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        manifesto = {}
    nomes = set(ARQUIVOS_ORIGINAIS.values())
    erros = []
    faltantes = set()
    for nome in sorted(nomes):
        p = raw / nome
        try:
            validar_csv(p)
            sha = hash_arquivo(p)
            anterior = manifesto.get(nome, {})
            if anterior.get("sha256") and anterior["sha256"] != sha:
                raise ValueError("SHA-256 diferente do manifesto local")
            manifesto[nome] = {**anterior, "fonte": anterior.get("fonte", "LOCAL"),
                               "sha256": sha, "bytes_csv": p.stat().st_size, "status": "CACHE"}
        except (ValueError, OSError) as erro:
            if p.exists():
                print(f"[CACHE INVÁLIDO] {nome}: {erro}")
            faltantes.add(nome)

    def registrar(nome, fonte, info):
        p = validar_csv(raw / nome)
        manifesto[nome] = {**info, "fonte": fonte, "sha256": hash_arquivo(p),
                           "bytes_csv": p.stat().st_size, "obtido_em_utc": datetime.now(timezone.utc).isoformat(),
                           "status": "OK"}
        faltantes.discard(nome)
        gravar()
        print(f"[OK] {nome} — {fonte}", flush=True)

    def gravar():
        temp = manifest_path.with_suffix(".tmp")
        temp.write_text(json.dumps(manifesto, ensure_ascii=False, indent=2), encoding="utf-8")
        temp.replace(manifest_path)

    def baixar_tse():
        urls = tse.descobrir_urls()
        def tarefa(nome):
            url = urls[nome]
            path, info = baixar(url, cache, tse.ZIPS[nome], conexoes, tentativas)
            try:
                if nome not in extrair_zip(path, raw, {nome}):
                    raise ValueError(f"ZIP sem {nome}")
                return info
            except Exception:
                path.unlink(missing_ok=True)
                raise
        with ThreadPoolExecutor(max_workers=simultaneos) as pool:
            futures = {pool.submit(tarefa, nome): nome for nome in sorted(faltantes)}
            for future in as_completed(futures):
                nome = futures[future]
                try:
                    registrar(nome, "TSE", future.result())
                except Exception as erro:
                    erros.append(f"TSE {nome}: {erro}")
                    print("[AVISO]", erros[-1], flush=True)

    def baixar_zenodo():
        itens = zenodo.listar_arquivos()
        # Arquivos CSV individuais primeiro, seguidos por ZIPs específicos e pacotes gerais.
        def prioridade(item):
            key = Path(item.get("key", "")).name.lower()
            return (0 if key.endswith(".csv") else 1 if key in {z.lower() for z in tse.ZIPS.values()} else 2, key)
        for item in sorted(itens, key=prioridade):
            if not faltantes:
                break
            key = Path(item.get("key", "")).name
            matching = {n for n in faltantes if key.casefold() == n.casefold()}
            if not matching and not key.lower().endswith(".zip"):
                continue
            conhecidos = {n for n, z in tse.ZIPS.items() if z.casefold() == key.casefold()}
            if conhecidos and not conhecidos & faltantes:
                continue
            try:
                path, info = baixar(zenodo.url_arquivo(item), cache, key, conexoes, tentativas,
                                    item.get("checksum"), item.get("size"))
                info["doi"] = zenodo.DOI
                if matching:
                    nome = next(iter(matching))
                    validar_csv(path, nome)
                    parcial = raw / (nome + ".extract")
                    shutil.copyfile(path, parcial)
                    parcial.replace(raw / nome)
                    registrar(nome, "ZENODO", info)
                else:
                    # Um ZIP pode conter apenas parte das três fontes.
                    try:
                        encontrados = extrair_zip(path, raw, faltantes.copy())
                    except Exception:
                        path.unlink(missing_ok=True)
                        # Arquivos já extraídos e validados são preservados.
                        encontrados = set()
                        for nome in faltantes.copy():
                            try:
                                validar_csv(raw / nome)
                                encontrados.add(nome)
                            except (OSError, ValueError):
                                pass
                        if not encontrados:
                            raise
                    for nome in sorted(encontrados):
                        registrar(nome, "ZENODO", info)
            except Exception as erro:
                erros.append(f"Zenodo {key}: {erro}")
                print("[AVISO]", erros[-1], flush=True)
    ordem = [("TSE", baixar_tse), ("ZENODO", baixar_zenodo)]
    if fonte_principal == "ZENODO":
        ordem.reverse()
    for fonte, func in ordem:
        if not faltantes:
            break
        try:
            func()
        except Exception as erro:
            erros.append(f"{fonte}: {erro}")
            print("[AVISO]", erros[-1], flush=True)
    gravar()
    if faltantes:
        raise RuntimeError(f"Arquivos faltantes: {sorted(faltantes)}. Erros: {erros}. Reexecute para aproveitar o cache.")
    return {n: manifesto[n] for n in sorted(nomes)}
