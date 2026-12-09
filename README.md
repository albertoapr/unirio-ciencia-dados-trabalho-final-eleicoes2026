# Trabalho Final — Eleições de 2026

**UNIRIO · Departamento de Informática Aplicada · Programação 2**  
**Professor:** Carlos Eduardo  
**Período:** novembro de 2026

## Sobre o projeto

Este trabalho aplica técnicas de Ciência de Dados aos resultados das eleições gerais brasileiras de 2026, disponibilizados pelo Tribunal Superior Eleitoral (TSE). A análise utiliza dados agregados por zona eleitoral e município para investigar padrões territoriais de votação, coerência entre cargos, perfis eleitorais municipais e mudanças entre o primeiro e o segundo turno.

O projeto é organizado em três desafios:

1. **O voto para Presidente explicado pelos outros cargos:** modelar o percentual de votos presidenciais no primeiro turno a partir das votações para Governador, Senador, Deputado Federal e Deputado Estadual/Distrital, considerando também o perfil dos municípios.
2. **O perfil eleitoral de cada cidade:** identificar perfis municipais segundo os espectros de esquerda, centro e direita e produzir uma visualização compreensível para o público geral.
3. **A mudança entre turnos:** medir a variação dos votos entre o primeiro e o segundo turno e investigar se indicadores do primeiro turno ajudam a identificar municípios suscetíveis a mudar o resultado.

## Dados

Os dados de entrada são os arquivos do conjunto **Resultados 2026**, do [Portal de Dados Abertos do TSE](https://dadosabertos.tse.jus.br/). Os três arquivos originais utilizados foram reunidos e publicados no Zenodo:

- **Dataset:** [Dados eleitorais do TSE — Eleições 2026](https://doi.org/10.5281/zenodo.24991114)
- **DOI:** [10.5281/zenodo.24991114](https://doi.org/10.5281/zenodo.24991114)
- **Registro Zenodo:** `24991114`

O pacote contém:

| Arquivo | Conteúdo |
|---|---|
| `votacao_candidato_munzona_2026_BRASIL.csv` | Votos por candidato para Presidente, Governador e Senador, incluindo partido. |
| `votacao_partido_munzona_2026_BRASIL.csv` | Votos nominais e de legenda por partido para Deputado Federal e Deputado Estadual/Distrital. |
| `detalhe_votacao_munzona_2026_BRASIL.csv` | Eleitores aptos, comparecimento, abstenções, votos brancos e nulos por cargo. |

A aquisição é modular: consulta o catálogo oficial do TSE (API CKAN e página HTML), baixa até três arquivos em paralelo, com até quatro conexões por arquivo usando aria2 quando disponível, e consulta o Zenodo para os CSVs ainda ausentes. Sem aria2, utiliza Python com retomada HTTP e novas tentativas. Arquivos locais válidos são reutilizados. Os ZIPs e parciais são mantidos em `data/downloads/`; os CSVs são extraídos para `data/raw/` com validação de colunas e CRC na extração. O manifesto `data/raw/manifesto_download.json` registra fonte, URL (quando conhecida), data, SHA-256, tamanho e métricas de transferência; o resumo é salvo em `results/tables/downloads.csv`. A validação estrutural não substitui as auditorias eleitorais. O cache é local à sessão do Colab e pode desaparecer ao encerrar a máquina virtual.

Por padrão, `FONTE_PRINCIPAL = 'TSE'`. Para priorizar a versão fixa do Zenodo, escolha `'ZENODO'` e utilize uma pasta de dados vazia. O fallback pode misturar origens; confira o manifesto antes de comparar resultados. Não há medição real de desempenho publicada ainda.

## Construção da base

A base principal possui uma linha por zona eleitoral de um município. A chave de identificação é composta por UF, código do município e número da zona. São construídas também bases agregadas por município, incluindo uma seleção de municípios com pelo menos três zonas.

As transformações consideram, entre outras regras descritas no enunciado, a exclusão do exterior e de zonas com menos de 1.000 eleitores aptos, a soma de votos por partido, o cálculo de percentuais sobre votos válidos, a classificação dos partidos em espectros políticos e a agregação municipal por médias ponderadas.

Todo o processamento científico está no notebook, com subseções numeradas e comentários em português. A refatoração lê candidatos e partidos em blocos de 100 mil linhas, mantém somente as colunas necessárias, acumula resultados agregados, libera intermediários e limita os modelos a um processo por padrão. A exportação Excel é opcional. A análise considera os partidos individualmente, e não as federações. A política de trânsito segue a reconstrução anterior; quando o indicador não existe, a conciliação deve ser verificada. A classificação OUTROS é nacional antes do filtro de zonas pequenas. Os pesos de brancos e nulos usam votos totais e a abstenção usa aptos do respectivo turno. Divergências são mantidas ausentes quando não conciliadas. A integração populacional está implementada via SIDRA e tabela TSE–IBGE; a cobertura deve ser conferida na execução. Os desafios 1, 2 e 3 estão implementados nas seções 5, 6 e 7, respectivamente.

Os dados processados são salvos em `data/processed/`; gráficos, tabelas e demais resultados são organizados em `results/`.

## Técnicas previstas

| Desafio | Técnicas principais |
|---|---|
| 1. Voto presidencial explicado pelos outros cargos | Regressão linear e LASSO |
| 2. Perfil eleitoral das cidades | Análise de Componentes Principais (PCA) e agrupamento (k-médias ou GMM) |
| 3. Mudança entre turnos | Regressão logística com regularização |

O notebook documenta a construção dos dados, os experimentos e as análises desenvolvidas pelo grupo. O relatório final deve apresentar, para cada desafio, enquadramento, hipóteses, modelos, experimento, resultados e respostas às perguntas propostas.

## Desafio 2 — Perfil eleitoral das cidades

A seção 6 aplica PCA aos 15 percentuais ideológicos do primeiro turno, padroniza as variáveis e retém pelo menos 80% da variância (mínimo de dois componentes). Compara k-médias para k de 2 a 8 pela silhueta em amostra fixa de até 1.500 municípios e apresenta perfis médios, cargas e cobertura. Municípios com pelo menos três cargos válidos são modelados; os demais continuam pesquisáveis sem grupo. A imputação por cargo utiliza um perfil mediano normalizado, apenas no modelo. A análise de sensibilidade compara os casos completos via ARI.

O arquivo `results/figures/desafio2_perfil_eleitoral.html` é gerado ao executar a seção 6. É um painel autônomo com busca de cidade, plano CP1 × CP2, ternário presidencial e grupos. As tabelas de diagnóstico são geradas em `results/tables/d2_*.csv`; a base `data/processed/perfis_municipais_desafio2.csv` (e Parquet, se habilitado) conserva a chave municipal e `GRUPO_D2` para o Desafio 3. A execução com dados reais é necessária para conhecer a variância, o k selecionado e os perfis efetivos.

## Desafio 3 — Mudança de voto entre turnos

A seção 7 identifica os finalistas pela votação nacional do primeiro turno, concilia os votos presidenciais por candidato e zona com os denominadores oficiais e calcula mudanças em pontos percentuais, abstenção, brancos e nulos, intensidade e troca de vencedor municipal. Empates ou cobertura incompleta não recebem rótulo. Os grupos do Desafio 2 são usados na descrição. A regressão logística L1/L2 utiliza somente indicadores do primeiro turno, com divisão estratificada treino/validação/teste, baseline majoritária e escolha do limiar pela F1 de validação. Compara modelos com e sem a diferença ideológica entre cargos, sem usar votos do segundo turno como preditores.

A base `data/processed/mudanca_municipal_desafio3.csv` e os arquivos `results/tables/d3_*.csv` e `results/figures/d3_*.html` são produzidos na execução. As conclusões e métricas reais dependem da execução do notebook.

## Limites de interpretação

Os resultados do TSE são agregados por zona e município. Como o voto é secreto, não permitem identificar escolhas individuais. Portanto, associações entre resultados de diferentes cargos devem ser interpretadas no nível das localidades (inferência ecológica), sem concluir que os mesmos eleitores fizeram escolhas específicas. Associações estatísticas também não demonstram causalidade.

## Estrutura do repositório

~~~text
.
├── Eleicoes2026_AlbertoPaulino.ipynb
├── README.md
├── requirements.txt
├── .gitignore
├── src/
│   ├── __init__.py
│   ├── downloader.py
│   ├── tse.py
│   ├── zenodo.py
│   └── validacao.py
├── tests/
│   ├── test_download.py
│   ├── test_agregacao.py
│   ├── test_brancos_nulos.py
│   ├── test_lasso_regional.py
│   ├── test_pipeline_notebook.py
│   ├── test_desafio2.py
│   └── test_desafio3.py
├── data/
│   ├── raw/
│   ├── downloads/
│   └── processed/
└── results/
    ├── figures/
    ├── tables/
    └── models/
~~~

## Como executar

### Google Colab

[![Abrir no Google Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/albertoapr/unirio-ciencia-dados-trabalho-final-eleicoes2026/blob/main/Eleicoes2026_AlbertoPaulino.ipynb)

1. Abra o notebook pelo botão **Open in Colab** acima.
2. Execute as células em ordem.
3. O notebook localiza ou clona automaticamente os módulos do projeto e prepara o aria2 quando possível.
4. O TSE é consultado primeiro; arquivos faltantes são procurados no Zenodo. Downloads interrompidos podem ser retomados na mesma sessão.
5. Continue a execução para construir as bases e gerar os resultados. A função de exportação salva CSV e, por padrão, Parquet.

### Execução local

1. Clone este repositório.
2. Instale as dependências: `pip install -r requirements.txt`.
3. Abra o notebook a partir da raiz do projeto no Jupyter, JupyterLab ou VS Code.
4. Execute as células em ordem. Instale aria2 pelo gerenciador de pacotes do sistema se desejar downloads segmentados; sem ele, Python funciona como alternativa.
5. Para executar os testes locais sem internet: `python -m unittest discover -s tests -v`.

A primeira obtenção dos dados requer conexão com a internet.

## Referências

- Tribunal Superior Eleitoral (TSE). **Portal de Dados Abertos — Resultados 2026.** https://dadosabertos.tse.jus.br/
- Tribunal Superior Eleitoral (TSE). **Dados eleitorais do TSE — Eleições 2026** [conjunto de dados]. Zenodo. https://doi.org/10.5281/zenodo.24991114
- Bolognesi, B.; Ribeiro, E.; Codato, A. **Uma nova classificação ideológica dos partidos políticos brasileiros.** *Dados*, v. 66, n. 2, 2023. https://doi.org/10.1590/dados.2023.66.2.303
- Bolognesi, B.; Ribeiro, E.; Codato, A.; Silva, B. F. **Opinião Pública**, v. 31, e31120, 2025.

---

Este README apresenta o escopo e a metodologia definidos na descrição do trabalho. As hipóteses efetivamente apoiadas, decisões experimentais, resultados e conclusões devem refletir os experimentos realizados pelo grupo.

## Revisão para entrega

A revisão corrige o percentual de capitais, utiliza os nominais da fonte partidária para cargos proporcionais, acrescenta população do IBGE, LASSO por partido × cargo, erros por zona e verificações finais. A execução revisada ainda deve ser validada. Consulte `docs/Resultados_execucao_anterior.md`, `docs/Relatorio_preliminar.md` e `docs/Registro_Uso_IA.md`.
