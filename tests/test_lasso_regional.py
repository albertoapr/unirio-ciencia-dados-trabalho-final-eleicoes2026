"""Testes de regressão da preparação do LASSO e da documentação."""
import ast
import json
from pathlib import Path
import re
import unittest
import numpy as np
import pandas as pd

class TestLassoRegional(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.nb = json.loads((Path(__file__).resolve().parents[1] / "Eleicoes2026_AlbertoPaulino.ipynb").read_text(encoding="utf-8"))
        cell = next(c for c in cls.nb["cells"] if c.get("metadata", {}).get("id") == "mcaDFJGqe_tM")
        tree = ast.parse("".join(cell["source"]))
        ns = {"pd": pd, "np": np}
        exec(compile(ast.Module(body=[x for x in tree.body if isinstance(x, ast.FunctionDef) and x.name == "preparar_matrizes_lasso"], type_ignores=[]), "<lasso>", "exec"), ns)
        cls.preparar = staticmethod(ns["preparar_matrizes_lasso"])

    def test_matrizes(self):
        df = pd.DataFrame({"VOTO": [20, 40, 80, np.inf], "APTOS": [1000, 2000, 3000, 4000],
                           "REGIAO": ["CO", "NE", None, "S"]}, index=[10, 2, 8, 5])
        a, b = self.preparar(df, ["VOTO", "APTOS"], ["VOTO"])
        self.assertEqual(a.index.tolist(), df.index.tolist())
        self.assertEqual(b.index.tolist(), df.index.tolist())
        self.assertEqual(a.shape, (4, 6))
        self.assertEqual(b.shape, (4, 10))
        self.assertEqual(b.loc[2, "VOTO_X_REGIAO_NE"], 40)
        self.assertEqual(b.loc[10, "VOTO_X_REGIAO_NE"], 0)
        self.assertTrue(pd.isna(a.loc[8, "REGIAO_NE"]))
        self.assertTrue(pd.isna(a.loc[5, "VOTO"]))

    def test_documentacao(self):
        cells = self.nb["cells"]
        titles = []
        for i, c in enumerate(cells):
            if c["cell_type"] == "code":
                self.assertEqual(cells[i-1]["cell_type"], "markdown")
                match = re.match(r"## (\d+\.\d+) — ", "".join(cells[i-1]["source"]))
                self.assertIsNotNone(match)
                titles.append(match.group(1))
        self.assertEqual(len(titles), len(set(titles)))
