"""Testes de regressão da revisão de entrega."""
import ast
import json
from pathlib import Path
import io
import re
import unicodedata
import zipfile
import unittest
import numpy as np
import pandas as pd

class TestRevisaoEntrega(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.nb=json.loads((Path(__file__).resolve().parents[1]/"Eleicoes2026_AlbertoPaulino.ipynb").read_text(encoding="utf-8"))
        cls.code={c["metadata"]["id"]:"".join(c["source"]) for c in cls.nb["cells"] if c["cell_type"]=="code"}
        for id,code in cls.code.items():
            compile(code,id,"exec")

    def test_capitais(self):
        linha=next(x for x in self.code["d2-code-4"].splitlines() if x.startswith("perfil_grupos_d2['PCT_CAPITAIS'] ="))
        grupos=pd.DataFrame({"CAPITAIS":pd.Series([7,7,13],dtype="int8"),"MUNICIPIOS":[1559,976,3036]})
        exec(linha,{"perfil_grupos_d2":grupos})
        np.testing.assert_allclose(grupos["PCT_CAPITAIS"],np.array([7,7,13])*100/np.array([1559,976,3036]))

    def test_correspondencia(self):
        tree=ast.parse(self.code["TJ_9_cgZBkez"])
        funcoes=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in ["normalizar_coluna_ibge","interpretar_correspondencia"]]
        ns=dict(pd=pd,io=io,re=re,unicodedata=unicodedata,zipfile=zipfile)
        exec(compile(ast.Module(body=funcoes,type_ignores=[]),"<ibge>","exec"),ns)
        dados=b"CD_MUNICIPIO_TSE;CD_MUNICIPIO_IBGE\n6009;1600303\n"
        out=ns["interpretar_correspondencia"](dados)
        self.assertEqual(out.iloc[0]["CD_IBGE"],1600303)
        with self.assertRaises(ValueError):
            ns["interpretar_correspondencia"](dados+b"6009;1600402\n")
