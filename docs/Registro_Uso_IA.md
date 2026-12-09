# Registro de utilização de IA
**Alberto Paulino Rodrigues — versão para revisão pelo aluno**

A IA foi utilizada para revisar e implementar o notebook. O aluno executou o Colab e enviou os resultados. As propostas foram verificadas mediante erros reais e saídas; não se atribui execução de testes à IA sem evidência.

| Prompt / solicitação registrada | Aceito ou ajustado | Como foi verificado |
|---|---|---|
| “Quero que vc leia o notebook colab em anexo e faça as modificações necessárias” | Estrutura de três desafios e auditorias | Comparação com o enunciado |
| “Qual melhoria podemos fazer para baixar esses arquivos ?” | Download TSE/Zenodo, cache, retomada, validação | Execução integral pelo aluno |
| “Tem um erro na celula que faz a consolidação código por município” | Agregação vetorizada por NumPy | Execução anterior: 0,2 s na consolidação |
| “Acho que tem muitas celulas, é possível simplificar ?” | Refatoração; aluno rejeitou modularização científica externa | Código científico permaneceu no notebook |
| “Também é bom evitar estouro de memória. Pode implementar as mudanças” | Leitura em blocos e controle de threads | Saídas registradas de RAM |
| “Agora precisamos implementar o desafio 2” | PCA, k-médias e painel interativo | Saídas do notebook executado |
| “Implemente também o desafio 3” | Logística regularizada, avaliação estratificada | Métricas e matriz de confusão da execução |

## Erros concretos da IA e correções
1. KeyError NR_TURNO na auditoria de brancos e nulos: a tabela intermediária omitia a chave de turno. Detectado pelo traceback enviado pelo aluno. Correção: reconstrução com a chave completa e teste de duplicidade.
2. NameError X_lasso_principal: a rotina utilizava matrizes não declaradas. Detectado pelo traceback da célula 65. Correção: função preparar_matrizes_lasso e armazenamento das previsões por índice.
3. Percentual de capitais negativo: detectado na auditoria das saídas do Desafio 2; multiplicação inteira estreita podia transbordar. Correção: converter contagens em float64, multiplicar por 100.0 e verificar intervalo de 0 a 100.
4. Fonte proporcional: soma de nominais de candidatos e legenda deixou 36 divergências no Amapá; a comparação das fontes e o enunciado motivaram a alteração para nominais e legenda da fonte partidária. O efeito da correção ainda precisa ser confirmado.

## Responsabilidade e pendências
O aluno deve revisar a justificativa das classificações ideológicas adicionais, conferir uma zona com fonte externa, executar a versão revisada, validar as saídas e confirmar os prompts e decisões aqui descritos. O registro é uma síntese fiel das solicitações conhecidas; não é uma transcrição integral da conversa.
