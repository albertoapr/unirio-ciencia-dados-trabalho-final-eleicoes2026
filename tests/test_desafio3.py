"""Teste sintético do Desafio 3: mudanças, cobertura, divisão e logística."""
import ast
import json
from pathlib import Path
import unittest
import numpy as np
import pandas as pd

class TestDesafio3(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        nb = json.loads((Path(__file__).resolve().parents[1] /
                         "Eleicoes2026_AlbertoPaulino.ipynb").read_text(encoding="utf-8"))
        cells = [c for c in nb["cells"] if c["metadata"].get("id","").startswith("d3-code-")]
        assert len(cells) == 6
        ns = {"np":np,"pd":pd}
        for cell in cells:
            codigo = "".join(cell["source"])
            tree = ast.parse(codigo)
            compile(codigo,cell["metadata"]["id"],"exec")
            nomes = {"CHAVE_MUN_D3","CHAVE_ZONA_D3","CHAVE_TURNO_D3","SEMENTE_D3","categoricas_d3"}
            corpo = [x for x in tree.body if isinstance(x,(ast.Import,ast.ImportFrom,ast.FunctionDef))
                or isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id in nomes for t in x.targets)]
            exec(compile(ast.Module(body=corpo,type_ignores=[]),"<d3>","exec"),ns)
        cls.ns = ns
        cls.medir = staticmethod(ns["medir_mudanca_d3"])
        cls.dividir = staticmethod(ns["dividir_d3"])
        cls.limiar = staticmethod(ns["escolher_limiar_d3"])
        cls.criar = staticmethod(ns["criar_logistica_d3"])

    def test_mudancas(self):
        candidatos, oficiais, municipios, zonas = [],[],[],[]
        for i in range(6):
            chave = dict(SG_UF="RJ",CD_MUNICIPIO=i,NR_ZONA=1)
            zonas.append(chave)
            municipios.append(dict(SG_UF="RJ",CD_MUNICIPIO=i,
                ABST1=20,ABST2=25,PRES1_BN=4,PRES2_BN=3))
            t1 = [50,40,10] if i!=3 else [45,45,10]
            t2 = [40,60] if i in [0,3] else [60,40]
            for turno,votos in [(1,t1),(2,t2)]:
                oficiais.append(dict(chave,CD_CARGO=1,NR_TURNO=turno,
                    QT_TOTAL_VOTOS_VALIDOS=101 if i==4 and turno==2 else 100))
                for candidato,v in zip([13,22,55],votos):
                    candidatos.append(dict(chave,NR_TURNO=turno,NR_CANDIDATO=candidato,VOTOS_NOMINAIS=v))
        out,fin,cov,rank = self.medir(pd.DataFrame(candidatos),pd.DataFrame(oficiais),
            pd.DataFrame(zonas),pd.DataFrame(municipios))
        self.assertEqual(fin,[13,22])
        self.assertEqual(out.loc[0,"VIRADA"],1)
        self.assertEqual(out.loc[1,"VIRADA"],0)
        self.assertTrue(pd.isna(out.loc[3,"VIRADA"]))
        self.assertTrue(pd.isna(out.loc[4,"VIRADA"]))
        self.assertEqual(out.loc[0,"DELTA_FINALISTA1"],-10)
        self.assertEqual(out.loc[0,"DELTA_ABST"],5)
        self.assertEqual(out.loc[0,"DELTA_BN"],-1)
        self.assertAlmostEqual(out.loc[0,"ELIMINADOS_T1"],10)

    def test_divisao_e_logistica(self):
        y=pd.Series([0]*80+[1]*20)
        particoes=self.dividir(y)
        self.assertEqual(sum(map(len,particoes.values())),100)
        self.assertEqual(len(set(np.concatenate(list(particoes.values())))),100)
        self.assertTrue(all(y.iloc[i].nunique()==2 for i in particoes.values()))
        X=pd.DataFrame({"MARGEM_T1":np.r_[np.full(80,20.),np.full(20,2.)],"REGIAO":"SE"})
        treino=particoes["Treino"];val=particoes["Validação"];teste=particoes["Teste"]
        modelo=self.criar(["MARGEM_T1","REGIAO"],"l2",1.,None)
        modelo.fit(X.iloc[treino],y.iloc[treino])
        limiar,f1=self.limiar(y.iloc[val],modelo.predict_proba(X.iloc[val])[:,1])
        self.assertGreater(f1,0.8)
        p=modelo.predict_proba(X.iloc[teste])[:,1]
        self.assertGreater(self.ns["metricas_d3"](y.iloc[teste],p>=limiar,p)["AUC_ROC"],0.8)
        self.assertIsNone(self.dividir(pd.Series([0]*99+[1])))

    def test_limiar_equivalente_busca_exaustiva(self):
        from sklearn.metrics import f1_score
        rng=np.random.default_rng(8)
        y=rng.integers(0,2,120)
        p=np.round(rng.random(120),2)
        candidatos=np.unique(np.r_[np.linspace(.05,.95,19),p,.5])
        esperado=max(candidatos,key=lambda t:(
            f1_score(y,p>=t,zero_division=0),-abs(t-.5),-t))
        limiar,f1=self.limiar(y,p)
        self.assertAlmostEqual(f1,f1_score(y,p>=esperado,zero_division=0))
        self.assertAlmostEqual(f1,f1_score(y,p>=limiar,zero_division=0))
