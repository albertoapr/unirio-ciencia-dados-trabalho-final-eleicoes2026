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

O notebook consulta a API pública do Zenodo e baixa os arquivos automaticamente para `data/raw/`. A extração reconhece subpastas e arquivos ZIP aninhados. Caso algum CSV não esteja disponível no depósito, o notebook utiliza como contingência o ZIP correspondente no CDN oficial do TSE. Os downloads grandes são feitos em blocos e podem ser retomados ao reexecutar a célula. Não é necessário montar o Google Drive nem fazer upload manual dos CSVs. Os arquivos locais já existentes são reutilizados.

## Construção da base

A base principal possui uma linha por zona eleitoral de um município. A chave de identificação é composta por UF, código do município e número da zona. São construídas também bases agregadas por município, incluindo uma seleção de municípios com pelo menos três zonas.

As transformações consideram, entre outras regras descritas no enunciado, a exclusão do exterior e de zonas com menos de 1.000 eleitores aptos, a soma de votos por partido, o cálculo de percentuais sobre votos válidos, a classificação dos partidos em espectros políticos e a agregação municipal por médias ponderadas.

Os dados processados são salvos em `data/processed/`; gráficos, tabelas e demais resultados são organizados em `results/`.

## Técnicas previstas

| Desafio | Técnicas principais |
|---|---|
| 1. Voto presidencial explicado pelos outros cargos | Regressão linear e LASSO |
| 2. Perfil eleitoral das cidades | Análise de Componentes Principais (PCA) e agrupamento (k-médias ou GMM) |
| 3. Mudança entre turnos | Regressão logística com regularização |

O notebook documenta a construção dos dados, os experimentos e as análises desenvolvidas pelo grupo. O relatório final deve apresentar, para cada desafio, enquadramento, hipóteses, modelos, experimento, resultados e respostas às perguntas propostas.

## Limites de interpretação

Os resultados do TSE são agregados por zona e município. Como o voto é secreto, não permitem identificar escolhas individuais. Portanto, associações entre resultados de diferentes cargos devem ser interpretadas no nível das localidades (inferência ecológica), sem concluir que os mesmos eleitores fizeram escolhas específicas. Associações estatísticas também não demonstram causalidade.

## Estrutura do repositório

```text
.
├── Eleicoes2026_Zenodo.ipynb
├── README.md
├── requirements.txt
├── .gitignore
├── data/
│   ├── raw/          # CSVs originais baixados do Zenodo
│   └── processed/    # Bases construídas pelo notebook
└── results/
    ├── figures/
    ├── tables/
    └── models/
```

## Como executar

### Google Colab

[![Abrir no Google Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/github/albertoapr/unirio-ciencia-dados-trabalho-final-eleicoes2026/blob/main/Eleicoes2026_Zenodo.ipynb)

1. Abra o notebook pelo botão **Open in Colab** acima.
2. Execute as células em ordem.
3. O notebook cria a estrutura de diretórios e consulta o registro Zenodo `24991114`.
4. Os CSVs são extraídos do Zenodo para `data/raw/`. Se algum estiver ausente, o notebook baixa o ZIP correspondente do CDN oficial do TSE; transferências interrompidas podem ser retomadas reexecutando a célula.
5. Continue a execução para construir as bases e gerar os resultados.

### Execução local

1. Clone este repositório.
2. Instale as dependências: `pip install -r requirements.txt`.
3. Abra o notebook a partir da raiz do projeto no Jupyter, JupyterLab ou VS Code.
4. Execute as células em ordem. Na ausência dos CSVs locais, o notebook tenta primeiro o Zenodo e, se necessário, consulta o CDN oficial do TSE.

A primeira obtenção dos dados requer conexão com a internet.

## Referências

- Tribunal Superior Eleitoral (TSE). **Portal de Dados Abertos — Resultados 2026.** https://dadosabertos.tse.jus.br/
- Tribunal Superior Eleitoral (TSE). **Dados eleitorais do TSE — Eleições 2026** [conjunto de dados]. Zenodo. https://doi.org/10.5281/zenodo.24991114
- Bolognesi, B.; Ribeiro, E.; Codato, A. **Uma nova classificação ideológica dos partidos políticos brasileiros.** *Dados*, v. 66, n. 2, 2023. https://doi.org/10.1590/dados.2023.66.2.303
- Bolognesi, B.; Ribeiro, E.; Codato, A.; Silva, B. F. **Opinião Pública**, v. 31, e31120, 2025.

---

Este README apresenta o escopo e a metodologia definidos na descrição do trabalho. As hipóteses efetivamente apoiadas, decisões experimentais, resultados e conclusões devem refletir os experimentos realizados pelo grupo.
