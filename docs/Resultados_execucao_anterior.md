# Resultados da execução anterior — 09/12/2026

Fonte: notebook executado Eleicoes2026_Zenodo.ipynb, enviado pelo aluno; 34 células de código, todas executadas. Os resultados abaixo são históricos, anteriores à correção da fonte proporcional, da população e do percentual de capitais. Não devem ser apresentados como resultados da versão revisada.

## Base
6.106 zonas, 5.571 municípios, 78 municípios com três ou mais zonas, 27 capitais. Nenhuma zona excluída pelo filtro de aptos entre as zonas de referência. 36 divergências proporcionais no Amapá (18 DFED e 18 DEST), sem divergências no Maranhão. Na zona 1 de Macapá, 3.257 válidos para DFED e 3.138 para DEST; a soma partidária antiga foi respectivamente 61 e 130. Conciliação interna, não conferência independente. OUTROS: AGIR, CIDADANIA, DC, DEMOCRATA, MOBILIZA, PCB, PCdoB, PCO, PRD, PRTB, PSTU, PV, SOLIDARIEDADE, UP. Classificações adicionais: DEMOCRATA = CEN, MISSÃO = DIR.

## Desafio 1
R² regressão somente votos: esquerda 0,4216; centro -0,3646; direita 0,4654. Votos e perfil: 0,7583; -0,4299; 0,7173. LASSO principal: 0,7429; -0,1168; 0,7694. A ablação de Senado apresentou maior perda média de R² (0,0589). O centro foi mais difícil de prever. O perfil melhora a previsão de esquerda e direita.

## Desafio 2
5 componentes explicaram 81,99%; CP1 + CP2 = 56,96%. K=3, silhueta 0,3289. Grupos: esquerda 1.559, centro 976, direita 3.036. ARI 0,9978 na comparação com casos completos. Capitais por grupo: 7, 7, 13; percentuais recalculados: 0,45%, 0,72%, 0,43%. O código antigo apresentou valores negativos por aritmética de inteiros estreitos.

## Desafio 3
212 viradas, 5.356 não viradas, 3 sem rótulo; 3,81% de 5.568 rotulados. Margem média do primeiro turno: 2,91 p.p. entre viradas, 32,88 p.p. entre não viradas. Teste com 1.114 municípios e 42 viradas. Baseline F1=0; logística sem incoerência F1=0,7000, AUC=0,9927; com incoerência F1=0,6914, AUC=0,9926. Modelo com incoerência selecionado pela validação: VN=1061, FP=11, FN=14, VP=28. Ganho de F1 no teste=-0,0086. Não há evidência de melhora consistente com incoerência. Coeficientes muito elevados das margens indicam necessidade de cautela, inclusive possível quase separação.

## Limitação
Estatísticas extraídas das saídas gravadas. Não representam a nova execução e não comprovam causalidade ou escolhas individuais.
