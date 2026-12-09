"""Validação estrutural, extração segura e identificação dos dados."""
import csv
import hashlib
import shutil
import tempfile
import zipfile
from pathlib import Path

ARQUIVOS_ORIGINAIS = {
    "candidatos": "votacao_candidato_munzona_2026_BRASIL.csv",
    "partidos": "votacao_partido_munzona_2026_BRASIL.csv",
    "detalhes": "detalhe_votacao_munzona_2026_BRASIL.csv",
}
CHAVES = {"SG_UF", "CD_MUNICIPIO", "NR_ZONA", "CD_CARGO", "NR_TURNO"}
COLUNAS = {
    ARQUIVOS_ORIGINAIS["candidatos"]: CHAVES | {"NR_PARTIDO", "SG_PARTIDO", "QT_VOTOS_NOMINAIS_VALIDOS"},
    ARQUIVOS_ORIGINAIS["partidos"]: CHAVES | {"NR_PARTIDO", "QT_VOTOS_NOMINAIS_VALIDOS", "QT_VOTOS_LEGENDA_VALIDOS", "QT_TOTAL_VOTOS_LEG_VALIDOS"},
    ARQUIVOS_ORIGINAIS["detalhes"]: CHAVES | {"NM_MUNICIPIO", "QT_APTOS", "QT_COMPARECIMENTO", "QT_ABSTENCOES", "QT_TOTAL_VOTOS_VALIDOS", "QT_VOTOS_BRANCOS", "QT_TOTAL_VOTOS_NULOS"},
}

def hash_arquivo(path, algoritmo="sha256"):
    h = hashlib.new(algoritmo)
    with Path(path).open("rb") as f:
        for bloco in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(bloco)
    return h.hexdigest()

def validar_csv(path, nome=None):
    """Confere cabeçalho e primeira linha; não é auditoria eleitoral completa."""
    path = Path(path)
    nome = nome or path.name
    if not path.is_file() or not path.stat().st_size:
        raise ValueError(f"CSV ausente ou vazio: {path}")
    with path.open(encoding="latin-1", newline="") as f:
        leitor = csv.reader(f, delimiter=";")
        cab = [x.strip().lstrip("\ufeffï»¿") for x in next(leitor, [])]
        faltantes = COLUNAS[nome] - set(cab)
        linha = next(leitor, [])
        if faltantes or len(linha) != len(cab):
            raise ValueError(f"CSV inválido {nome}: colunas ausentes {sorted(faltantes)} ou linha inválida")
    return path

def extrair_zip(path, raw, nomes, max_depth=3):
    """Extrai apenas os CSVs nacionais esperados; a leitura integral verifica o CRC."""
    raw = Path(raw)
    raw.mkdir(parents=True, exist_ok=True)
    faltantes = {n.casefold(): n for n in nomes}
    encontrados = set()

    def visitar(pacote, depth):
        for membro in pacote.infolist():
            if not faltantes:
                break
            if membro.is_dir():
                continue
            base = membro.filename.replace("\\", "/").rsplit("/", 1)[-1]
            nome = faltantes.get(base.casefold())
            if nome:
                destino = raw / nome
                parcial = destino.with_suffix(".csv.extract")
                try:
                    with pacote.open(membro) as origem, parcial.open("wb") as saida:
                        shutil.copyfileobj(origem, saida, 8 * 1024 * 1024)
                    validar_csv(parcial, nome)
                    parcial.replace(destino)
                    encontrados.add(nome)
                    faltantes.pop(base.casefold())
                except (OSError, ValueError, RuntimeError, zipfile.BadZipFile) as erro:
                    print(f"[ZIP] Ignorando {membro.filename}: {erro}", flush=True)
                finally:
                    parcial.unlink(missing_ok=True)
            elif base.lower().endswith(".zip") and depth < max_depth:
                try:
                    with tempfile.TemporaryDirectory(dir=raw) as pasta:
                        nested = Path(pasta) / "nested.zip"
                        with pacote.open(membro) as origem, nested.open("wb") as saida:
                            shutil.copyfileobj(origem, saida, 8 * 1024 * 1024)
                        with zipfile.ZipFile(nested) as sub:
                            visitar(sub, depth + 1)
                except (OSError, ValueError, RuntimeError, zipfile.BadZipFile) as erro:
                    print(f"[ZIP] Ignorando pacote {membro.filename}: {erro}", flush=True)
    with zipfile.ZipFile(path) as pacote:
        visitar(pacote, 0)
    return encontrados
