"""Descoberta dos recursos oficiais do TSE."""
import json
from html.parser import HTMLParser
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

from .validacao import ARQUIVOS_ORIGINAIS

CATALOGO = "https://dadosabertos.tse.jus.br/dataset/resultados-2026"
API = "https://dadosabertos.tse.jus.br/api/3/action/package_show?id=resultados-2026"
UA = "Mozilla/5.0 (compatible; Eleicoes2026/1.0)"
ZIPS = {n: n.replace("_BRASIL.csv", ".zip") for n in ARQUIVOS_ORIGINAIS.values()}
# Links publicados no catálogo oficial em dezembro de 2026.
URLS_PUBLICADAS = {
    n: "https://cdn.tse.jus.br/estatistica/sead/odsele/" + z.removesuffix("_2026.zip") + "/" + z
    for n, z in ZIPS.items()
}

def ler_url(url):
    with urlopen(Request(url, headers={"User-Agent": UA}), timeout=30) as r:
        return r.read().decode("utf-8")

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            href = dict(attrs).get("href")
            if href:
                self.urls.append(urljoin(CATALOGO, href))

def selecionar_urls(urls):
    resultado = {}
    for url in urls:
        if not isinstance(url, str):
            continue
        p = urlparse(url)
        if p.scheme != "https" or p.hostname != "cdn.tse.jus.br":
            continue
        for nome, zip_nome in ZIPS.items():
            if p.path.rsplit("/", 1)[-1].lower() == zip_nome.lower():
                resultado[nome] = url
    return resultado

def descobrir_urls():
    urls = {}
    try:
        recursos = json.loads(ler_url(API))["result"]["resources"]
        urls.update(selecionar_urls([r.get("url") for r in recursos]))
    except Exception as erro:
        print(f"[TSE] API do catálogo indisponível: {erro}")
    if len(urls) < len(ZIPS):
        try:
            parser = Links()
            parser.feed(ler_url(CATALOGO))
            for nome, url in selecionar_urls(parser.urls).items():
                urls.setdefault(nome, url)
        except Exception as erro:
            print(f"[TSE] Página do catálogo indisponível: {erro}")
    for nome, url in URLS_PUBLICADAS.items():
        if nome not in urls:
            print(f"[TSE] Usando último link publicado para {nome}")
            urls[nome] = url
    return urls
