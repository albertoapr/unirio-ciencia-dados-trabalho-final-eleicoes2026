"""Teste sintético da construção eleitoral, sem rede nem arquivos reais."""
import json
from pathlib import Path
import tempfile
import unittest
import contextlib
import io
import gc
import time
import unicodedata

import numpy as np
import pandas as pd

class TestPipelineNotebook(unittest.TestCase):
    def test_base_unica_em_blocos(self):
        notebook = json.loads((Path(__file__).resolve().parents[1] /
                               "Eleicoes2026_AlbertoPaulino.ipynb").read_text(encoding="utf-8"))
        codigos = []
        for i, cell in enumerate(notebook["cells"]):
            if cell["cell_type"] == "code":
                titulo = "".join(notebook["cells"][i-1]["source"]).splitlines()[0]
                codigos.append((titulo, "".join(cell["source"])))
        # Verificação de sintaxe inclusive dos modelos, sem treiná-los.
        for titulo, codigo in codigos:
            compile(codigo, titulo, "exec")
        candidatos, partidos, detalhes = [], [], []
        for uf, municipio, nome, zona, aptos in [
            ("RJ",1,"RIO DE JANEIRO",1,2000),
            ("RJ",1,"RIO DE JANEIRO",2,2000),
            ("DF",2,"BRASILIA",1,1500),
            ("AP",3,"MACAPA",1,1500),
            ("SP",4,"SAO PAULO",1,500),
        ]:
            for cargo in [1,3,5,6,8 if uf=="DF" else 7]:
                for turno in ([1,2] if cargo==1 else [1]):
                    chave = dict(SG_UF=uf,CD_MUNICIPIO=municipio,NR_ZONA=zona,
                                 CD_CARGO=cargo,NR_TURNO=turno,ST_VOTO_EM_TRANSITO="N")
                    # AP: divergência deliberada apenas na eleição de deputado.
                    total = 101 if uf=="AP" and cargo==6 else 100
                    detalhes.append(dict(chave,NM_MUNICIPIO=nome,QT_APTOS=aptos,
                        QT_COMPARECIMENTO=110,QT_ABSTENCOES=aptos-110,
                        QT_TOTAL_VOTOS_VALIDOS=total,QT_VOTOS=110,
                        QT_VOTOS_BRANCOS=4,QT_TOTAL_VOTOS_NULOS=6))
                    for partido,sigla,nv,lv in [(13,"PT",60,10),(22,"PL",40,5)]:
                        proporcional = cargo in [6,7,8]
                        nominal = nv-lv if proporcional else nv
                        candidatos.append(dict(chave,NR_PARTIDO=partido,SG_PARTIDO=sigla,
                            NM_PARTIDO=sigla,NR_CANDIDATO=partido,QT_VOTOS_NOMINAIS_VALIDOS=nominal))
                        partidos.append(dict(chave,NR_PARTIDO=partido,SG_PARTIDO=sigla,
                            NM_PARTIDO=sigla,QT_VOTOS_NOMINAIS_VALIDOS=nominal,
                            QT_TOTAL_VOTOS_LEG_VALIDOS=lv if proporcional else 0))
        fontes = {k:pd.DataFrame(v) for k,v in [
            ("candidatos",candidatos),("partidos",partidos),("detalhes",detalhes)
        ]}
        with tempfile.TemporaryDirectory() as d:
            pasta = Path(d)
            caminhos = {}
            for nome, fonte in fontes.items():
                caminhos[nome] = pasta / f"{nome}.csv"
                fonte.to_csv(caminhos[nome],sep=";",index=False)
            def salvar_base(df,nome):
                df.to_csv(pasta/nome,index=False)
            ns = dict(pd=pd,np=np,Path=Path,gc=gc,time=time,unicodedata=unicodedata,
                      caminhos=caminhos,TAMANHO_BLOCO=7,ARQUIVOS_ORIGINAIS={
                          k:p.name for k,p in caminhos.items()},
                      PASTA_DADOS_RAW=pasta,PASTA_DADOS_PROCESSED=pasta,
                      EXPORTAR_EXCEL=False,display=lambda *a:None,
                      salvar_base=salvar_base,informar_memoria=lambda *a:None)
            # Usar o leitor real de 2.2 e todo o processamento de 3.1 até 4.2.
            with contextlib.redirect_stdout(io.StringIO()):
                for titulo,codigo in codigos:
                    if titulo.startswith(("## 2.2 ","## 3.","## 4.1 ","## 4.2 ")):
                        exec(compile(codigo,titulo,"exec"),ns)
            zona=ns["base_final"]
            mun=ns["df_municipios"].set_index("SG_UF")
            self.assertEqual(len(zona),4)
            self.assertEqual(len(mun),3)
            self.assertEqual(mun.loc["RJ","APTOS"],4000)
            self.assertEqual(mun.loc["RJ","PRES1_ESQ"],60)
            self.assertAlmostEqual(mun.loc["RJ","PRES1_BN"],100*10/110)
            self.assertEqual(mun.loc["DF","DEST1_DIR"],40)
            self.assertTrue(pd.isna(mun.loc["AP","DFED1_ESQ"]))
            self.assertTrue((pasta/"base_municipios.csv").is_file())
