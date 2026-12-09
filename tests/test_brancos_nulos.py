"""Regressão: auditoria de BN com chave de turno explícita."""
import ast
import json
from pathlib import Path
import unittest
import pandas as pd
import numpy as np

class TestBrancosNulos(unittest.TestCase):
    def test_turno_e_ausencia(self):
        nb = json.loads((Path(__file__).resolve().parents[1] / "Eleicoes2026_AlbertoPaulino.ipynb").read_text(encoding="utf-8"))
        cell = next(c for c in nb["cells"] if (c.get("metadata", {}).get("id") or c.get("id")) == "hrBtgemG9PK_")
        tree = ast.parse("".join(cell["source"]))
        body = [x for x in tree.body if isinstance(x, ast.FunctionDef) or (
            isinstance(x, ast.Assign) and any(isinstance(t, ast.Name) and t.id == "CHAVES_ZONA" for t in x.targets))]
        ns = {"pd": pd}
        exec(compile(ast.Module(body=body, type_ignores=[]), "<auditoria_bn>", "exec"), ns)
        f = ns["reconstruir_bn_primeiro_turno"]
        dados = pd.DataFrame({
            "SG_UF": ["RJ"]*3, "CD_MUNICIPIO": [1]*3, "NR_ZONA": [1,1,2],
            "CD_CARGO": [1]*3, "NR_TURNO": [1,2,1], "QT_VOTOS": [100,200,0],
            "QT_VOTOS_BRANCOS": [2,10,0], "QT_TOTAL_VOTOS_NULOS": [3,20,0]})
        bn = f(dados)
        self.assertEqual(bn["NR_TURNO"].tolist(), [1,1])
        self.assertEqual(bn["PCT_BN"].iloc[0], 5)
        self.assertTrue(np.isnan(bn["PCT_BN"].iloc[1]))
        with self.assertRaises(ValueError):
            f(dados.drop(columns="NR_TURNO"))
        with self.assertRaises(ValueError):
            f(pd.concat([dados, dados.iloc[:1]]))
