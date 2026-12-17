# Falha de shuffle e perda de executor

Em erro FetchFailedException ou perda de executor Spark, verificar eventos de remoção de workers, disponibilidade dos nós, pressão de memória, volume de shuffle e possíveis falhas transitórias de infraestrutura. Confirmar quais estágios e tarefas falharam.

Antes do reprocessamento, verificar o histórico de commits e a integridade do destino; não afirmar que nenhuma alteração ocorreu sem evidência transacional. Escalar a indisponibilidade recorrente para avaliação do tamanho do cluster e estratégia de particionamento.
