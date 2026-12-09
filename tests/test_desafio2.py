"""Teste sintético do Desafio 2, sem rede e sem dados eleitorais reais."""
import json
import tempfile
from pathlib import Path
import contextlib
import io
import unittest
import importlib.util
import gc
import sys
import subprocess
import numpy as np
import pandas as pd

class TestDesafio2(unittest.TestCase):
    def test_pipeline(self):
        nb = json.loads((Path(__file__).resolve().parents[1] /
                         "Eleicoes2026_AlbertoPaulino.ipynb").read_text(encoding="utf-8"))
        codigos = [c for c in nb["cells"] if c["cell_type"] == "code"
                   and c["metadata"].get("id","").startswith("d2-code-")]
        self.assertEqual(len(codigos),6)
        rng = np.random.default_rng(42)
        n = 90
        base = pd.DataFrame({
            "SG_UF":["RJ","SP","BA"]*30,"CD_MUNICIPIO":np.arange(n),
            "NM_MUNICIPIO":[f"Cidade {i}" for i in range(n)],
            "REGIAO":["SE","SE","NE"]*30,"CAPITAL":0,
            "APTOS_MUNICIPIO":rng.integers(1000,500000,n),
            "QTD_ZONAS":1,"ID_MUNICIPIO":[f"ID_{i}" for i in range(n)]
        })
        perfis = np.array([[65,15,20],[20,60,20],[20,15,65]])
        for cargo in ["PRES1","GOV1","SEN1","DFED1","DEST1"]:
            x=np.vstack([rng.dirichlet(perfis[i%3]) * 100 for i in range(n)])
            for j,e in enumerate(["ESQ","CEN","DIR"]):
                base[f"{cargo}_{e}"]=x[:,j]
        base.loc[0,["GOV1_ESQ","GOV1_CEN","GOV1_DIR"]]=np.nan
        for cargo in ["GOV1","SEN1","DFED1"]:
            base.loc[1,[f"{cargo}_{e}" for e in ["ESQ","CEN","DIR"]]]=np.nan
        with tempfile.TemporaryDirectory() as tmp:
            pasta=Path(tmp)
            (pasta/"figures").mkdir()
            (pasta/"tables").mkdir()
            def salvar_base(df,nome): df.to_csv(pasta/nome,index=False)
            ns=dict(base_municipios=base,pd=pd,np=np,Path=Path,gc=gc,
                    importlib=__import__("importlib"),sys=sys,subprocess=subprocess,
                    informar_memoria=lambda *a:None,display=lambda *a:None,
                    salvar_base=salvar_base,PASTA_RESULTADOS=pasta,NO_COLAB=True)
            with contextlib.redirect_stdout(io.StringIO()):
                for c in codigos:
                    codigo="".join(c["source"]).replace("MOSTRAR_GRAFICOS_D2 = True","MOSTRAR_GRAFICOS_D2 = False")
                    exec(compile(codigo,c["metadata"]["id"],"exec"),ns)
            dados=ns["df_desafio2"]
            self.assertEqual(len(dados),n)
            self.assertEqual(dados.loc[0,"STATUS_D2"],"Com imputação")
            self.assertTrue(pd.isna(dados.loc[0,"GOV1_ESQ"]))
            self.assertTrue(pd.isna(dados.loc[1,"GRUPO_D2"]))
            self.assertEqual(dados["GRUPO_D2"].notna().sum(),n-1)
            self.assertTrue((pasta/"perfis_municipais_desafio2.csv").is_file())
            painel=(pasta/"figures"/"desafio2_perfil_eleitoral.html").read_text(encoding="utf-8")
            self.assertIn("dados-cidades",painel)
            self.assertIn("Cidade 1",painel)
            self.assertIn("atualizarBusca",painel)
