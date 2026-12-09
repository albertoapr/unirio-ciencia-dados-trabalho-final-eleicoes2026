import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from src import tse, zenodo
from src.downloader import obter_dados
from src.validacao import COLUNAS, extrair_zip, validar_csv

def csv_bytes(nome):
    colunas = sorted(COLUNAS[nome])
    return (";".join(colunas) + "\n" + ";".join(["1"] * len(colunas)) + "\n").encode()

class TestDownload(unittest.TestCase):
    def test_catalogo(self):
        self.assertEqual(tse.selecionar_urls(list(tse.URLS_PUBLICADAS.values())), tse.URLS_PUBLICADAS)
    def test_zenodo_entries(self):
        self.assertEqual(zenodo.normalizar_files({"entries": {"a.zip": {"size": 10}}})[0]["key"], "a.zip")
    def test_zip_aninhado(self):
        nome = next(iter(COLUNAS))
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            with zipfile.ZipFile(p / "inner.zip", "w") as z:
                z.writestr("sub/" + nome, csv_bytes(nome))
            with zipfile.ZipFile(p / "outer.zip", "w") as z:
                z.write(p / "inner.zip", "inner.zip")
            self.assertEqual(extrair_zip(p / "outer.zip", p / "raw", {nome}), {nome})
            validar_csv(p / "raw" / nome)
    def test_cache_sem_rede(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            for nome in COLUNAS:
                (p / nome).write_bytes(csv_bytes(nome))
            with patch("src.tse.descobrir_urls", side_effect=AssertionError("não acessar rede")):
                manifesto = obter_dados(p)
            self.assertEqual(set(manifesto), set(COLUNAS))
            self.assertTrue(all(v["status"] == "CACHE" for v in manifesto.values()))
    def test_fallback(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)
            raw = p / "raw"
            itens = [{"key": nome, "size": len(csv_bytes(nome))} for nome in COLUNAS]
            def fake_baixar(url, cache, nome, *args):
                if nome.endswith(".zip"):
                    raise IOError("TSE indisponível")
                destino = p / nome
                destino.write_bytes(csv_bytes(nome))
                return destino, {"url": url, "bytes_download": destino.stat().st_size}
            with patch("src.tse.descobrir_urls", return_value=tse.URLS_PUBLICADAS), patch("src.zenodo.listar_arquivos", return_value=itens), patch("src.downloader.baixar", side_effect=fake_baixar):
                manifesto = obter_dados(raw)
            self.assertTrue(all(v["fonte"] == "ZENODO" for v in manifesto.values()))

if __name__ == "__main__":
    unittest.main()
