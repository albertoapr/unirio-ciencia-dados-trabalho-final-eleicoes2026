"""Teste da célula 24 sem dados reais nem conexão com a internet."""
import ast
import contextlib
import io
import json
from pathlib import Path
import unittest

import numpy as np
import pandas as pd

class TestAgregacaoMunicipal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        notebook = json.loads((Path(__file__).resolve().parents[1] / "Eleicoes2026_AlbertoPaulino.ipynb").read_text(encoding="utf-8"))
        cell = next(c for c in notebook["cells"] if c.get("metadata", {}).get("id") == "sEOjvT4LFUEc" or c.get("id") == "sEOjvT4LFUEc")
        tree = ast.parse("".join(cell["source"]))
        # Carrega a função real do notebook, sem executar o bloco de exibição.
        ns = {}
        exec(compile(ast.Module(body=[x for x in tree.body if isinstance(x, (ast.Import, ast.ImportFrom, ast.FunctionDef))], type_ignores=[]), "<cell24>", "exec"), ns)
        cls.consolidar = staticmethod(ns["consolidar_municipios"])

    def test_ponderacao_cobertura_contagens(self):
        rng = np.random.default_rng(42)
        n = 25000
        g = rng.integers(0, 5000, n)
        base = pd.DataFrame({"SG_UF": np.array(["RJ", "SP", "MG"])[g % 3], "CD_MUNICIPIO": g,
            "NR_ZONA": np.arange(n), "NM_MUNICIPIO": g.astype(str), "REGIAO": "SE", "CAPITAL": 0,
            "APTOS": rng.integers(1000, 5000, n), "VAL_PRES1": rng.integers(0, 4000, n),
            "VAL_GOV2": np.nan, "ABST1": rng.uniform(0, 30, n), "GOV2_PT": np.nan})
        base = pd.concat([base, pd.DataFrame({f"PRES1_P{i}": rng.uniform(0, 100, n) for i in range(100)})], axis=1)
        base.loc[0, "PRES1_P0"] = np.nan
        with contextlib.redirect_stdout(io.StringIO()):
            out = self.consolidar(base)
        key = ["SG_UF", "CD_MUNICIPIO"]
        group = base.groupby(key, sort=False)
        idx = out.set_index(key)
        np.testing.assert_array_equal(idx.APTOS, group.APTOS.sum())
        self.assertTrue(idx.GOV2_PT.isna().all())
        for c in ["PRES1_P0", "PRES1_P99", "ABST1"]:
            w = base.APTOS if c == "ABST1" else base.VAL_PRES1
            v = base[c]
            ok = v.notna() & w.notna() & (w > 0)
            keys = [base[k] for k in key]
            expected = ((v*w).where(ok).groupby(keys, sort=False).sum(min_count=1) /
                w.where(ok).groupby(keys, sort=False).sum(min_count=1)).where(
                ok.groupby(keys, sort=False).sum().eq(group.NR_ZONA.nunique()))
            np.testing.assert_allclose(idx[c], expected, rtol=1e-12, equal_nan=True)

if __name__ == "__main__":
    unittest.main()
