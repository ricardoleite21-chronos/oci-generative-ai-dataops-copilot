# Dependências e Event Wait

Uma tarefa em Event Wait pode estar aguardando um arquivo, evento ou predecessor. Verificar a configuração do evento, o estado do produtor, o timestamp e a existência do artefato esperado em ambiente autorizado. Não forçar o evento ou remover dependências para liberar a malha.

Dependência estrutural não é prova de causalidade. Confirmar pelo histórico da execução, condições do link, sessão bloqueada e logs sanitizados antes de comunicar uma causa raiz; registrar a evidência e escalar se o evento estiver inconsistente.
