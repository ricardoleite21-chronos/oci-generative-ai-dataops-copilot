# Concorrência de escrita Delta

Uma ConcurrentWriteException indica conflito de escrita ou operação concorrente na tabela Delta. Confirmar transações concorrentes no histórico, particionamento, escopo do MERGE e concorrência entre jobs. Identificar quem escreveu e se houve commit.

Evitar reexecuções simultâneas e não desabilitar proteções de concorrência. Solicitar ao responsável a revisão de isolamento ou serialização conforme o desenho do pipeline; recuperar somente após avaliação de impacto e idempotência.
