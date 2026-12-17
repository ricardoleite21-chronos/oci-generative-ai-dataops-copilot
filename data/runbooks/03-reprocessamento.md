# Reprocessamento seguro e idempotência

Antes de autorizar um retry ou repair run, confirmar que a instância original está encerrada, verificar idempotência do destino, watermark, capacidade de rollback e ausência de concorrência. O responsável técnico deve aprovar a recuperação; este assistente é somente leitura.

Reprocessamentos automáticos devem ter limite de tentativas, deduplicação por execução e circuit breaker para falhas repetidas. Erros estruturais, mudanças de schema, permissões ou inconsistência de dados exigem avaliação humana em N2 ou N3.
