"""Consulta do depósito fixo, sem dependência das URLs do TSE."""
import json
from urllib.parse import quote, urlparse
from urllib.request import Request, urlopen

RECORD_ID = "24991114"
DOI = "10.5281/zenodo.24991114"

def normalizar_files(payload):
    files = payload.get("files", payload.get("entries", []))
    if isinstance(files, dict):
        files = files.get("entries", files)
        if isinstance(files, dict):
            files = [dict(v, key=v.get("key", k)) for k, v in files.items() if isinstance(v, dict)]
    return [x for x in files if isinstance(x, dict)] if isinstance(files, list) else []

def listar_arquivos():
    erros = []
    for url in (f"https://zenodo.org/api/records/{RECORD_ID}", f"https://zenodo.org/api/records/{RECORD_ID}/files"):
        try:
            with urlopen(Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"}), timeout=45) as r:
                itens = normalizar_files(json.load(r))
            if itens:
                return itens
        except Exception as erro:
            erros.append(str(erro))
    raise RuntimeError(f"Zenodo sem lista de arquivos: {erros}")

def url_arquivo(item):
    links = item.get("links") or {}
    key = item.get("key", "")
    for url in (links.get("content"), links.get("download"), links.get("self")):
        if isinstance(url, str):
            p = urlparse(url)
            if p.scheme == "https" and p.hostname == "zenodo.org" and ("/content" in p.path or "/records/" in p.path and "/files/" in p.path and "/api/" not in p.path):
                return url
    return f"https://zenodo.org/records/{RECORD_ID}/files/{quote(key, safe='')}?download=1"
