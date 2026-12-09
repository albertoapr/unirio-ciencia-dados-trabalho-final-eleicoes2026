# Trabalho final — Eleições 2026
**Alberto Paulino Rodrigues — UNIRIO**

## Versão preliminar: metodologia e resultados da execução anterior
A versão definitiva depende da nova execução. Os valores históricos estão em Resultados_execucao_anterior.md. Não substituir resultados pendentes por valores antigos.

## 1. Construção da base
Dados TSE por candidato, partido e detalhe de votação. Chave UF, município, zona, cargo, turno. Exclui exterior e zonas com mínimo de aptos inferior a 1.000. Consolida majoritários pela fonte de candidatos e proporcionais pela fonte partidária (nominais + legenda total válida). Concilia com denominadores oficiais. Divergências não são normalizadas artificialmente. Agrega por município com votos válidos, aptos ou votos totais conforme o indicador. OUTROS usa limiar nacional de 2%, preservando espectro. A população estimada de 2026 é ligada por tabela oficial TSE–IBGE. Relatar cobertura e exclusões após a nova execução. A classificação adicional DEMOCRATA/CEN e MISSÃO/DIR é decisão do grupo e precisa de justificativa bibliográfica.

## 2. Desafio 1
Hipótese: voto para senador acompanha mais o presidencial; contexto e região podem modificar a relação. Regressão linear, baseline média, LASSO com espectros, interações regionais, e comparação por partido × cargo. Validação por UF inteira, com imputação, escala e seleção de alpha dentro do treino. Métricas R², MAE, RMSE. Ablação por cargo, seleção de variáveis e erros por município e zona. Na execução anterior o Senado contribuiu mais; perfil beneficiou esquerda e direita, centro teve baixo desempenho. Reavaliar nas tabelas d1_* e demais resultados após revisão.

## 3. Desafio 2
Hipótese: poucos componentes representam parte relevante da variação, e agrupamentos revelam perfis territoriais. PCA padronizada sobre 15 percentuais; retenção de 80% de variância, k-médias, k de 2 a 8 escolhido por silhueta. Imputação mediana composicional quando há 3 ou 4 cargos completos; análise de sensibilidade ARI. Visualização pública: painel HTML com busca, plano CP1 × CP2 e ternário presidencial, região por cor, aptos por tamanho, cobertura explícita. Limitações: perda de informação na projeção, sobreposição, grupos não naturais, tamanho mínimo, aptos não são habitantes. Execução anterior selecionou 5 CP e 3 grupos; atualizar com novas métricas.

## 4. Desafio 3
Hipóteses: margem reduzida, eliminados, perfil e incoerência podem se associar à virada. Define virada pela troca do vencedor local, sem rótulo para empate/cobertura incompleta. Deltas em p.p., análises regionais e por grupo D2. Logística L1/L2 com treino/validação/teste estratificado, baseline majoritária, limiar por F1 na validação. Compara com/sem incoerência; apenas dados do primeiro turno. Na execução anterior: 212 viradas; F1 0,7000 sem e 0,6914 com incoerência; não houve ganho consistente. Atualizar com resultados da revisão. Coeficientes elevados e ausência de calibração independente limitam interpretação.

## 5. Limites e validação
Inferência ecológica: descreve municípios e zonas, não eleitores. Associação não é causalidade. A conferência externa do TSE, validação do painel no navegador, justificativa das classificações adicionais e confirmação das fontes/população permanecem pendentes até execução e registro de evidências.

## Referências
TSE: https://dadosabertos.tse.jus.br/ ; https://resultados.tse.jus.br/
Zenodo: https://doi.org/10.5281/zenodo.24991114
IBGE: https://sidra.ibge.gov.br/tabela/6579 ; https://www.ibge.gov.br/estatisticas/sociais/populacao/9103-estimativas-de-populacao
Bolognesi, Ribeiro e Codato (2023), https://doi.org/10.1590/dados.2023.66.2.303
