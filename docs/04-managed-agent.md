# Extensão proposta: OCI Generative AI Agents

A versão atual implementa RAG na aplicação, não um recurso gerenciado OCI Agent. Este roteiro documenta como o laboratório pode evoluir para o serviço gerenciado, alinhado ao domínio da certificação.

1. Validar região, permissões IAM e custo do serviço de agentes.
2. Criar fonte de conhecimento isolada com os runbooks sintéticos; escolher mecanismo de armazenamento/indexação suportado.
3. Configurar o agente, base de conhecimento e endpoint com instruções de somente leitura, delimitação de escopo e resposta com evidências.
4. Realizar avaliação com perguntas positivas/negativas, injeção de prompt e casos inéditos; comparar cobertura, citações, fidelidade, latência e custo.
5. Documentar resultados e recursos criados, sem divulgar chaves ou identificadores de infraestrutura privada.
6. Desativar recursos de teste após uso.

Não há implantação, chamada remota ou benchmark de agente gerenciado neste repositório.

Referência: [OCI Generative AI Agents](https://docs.oracle.com/en-us/iaas/Content/generative-ai-agents/home.htm).
