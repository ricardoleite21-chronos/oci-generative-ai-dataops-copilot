# Credencial temporária expirada

O erro ExpiredToken indica que a credencial temporária usada na chamada não está mais válida. Verificar duração da sessão, validade do token, renovação automática e permissões da identidade autorizada sem imprimir o segredo. Correlacionar a falha com o tempo de processamento e o acesso ao armazenamento.

Escalar ao responsável pela identidade cloud para revisar a estratégia de renovação ou identidade de serviço. Não inserir tokens em logs, notebooks, tickets nem prompts. Uma nova tentativa somente pode ser autorizada após a resolução e a verificação de idempotência.
