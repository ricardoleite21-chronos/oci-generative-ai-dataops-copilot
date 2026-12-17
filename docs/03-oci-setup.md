# Integração opcional — OCI Generative AI + Oracle AI Vector Search

**Estado:** implementação e testes com doubles; não houve execução em tenancy OCI nem no Oracle Database real. A disponibilidade de modelo, permissões, assinatura dos pacotes e preço devem ser confirmados antes de usar o serviço. Nenhum passo cloud é necessário para executar os testes locais.

1. Crie/selecione uma tenancy e um compartment **de laboratório**, com acesso IAM autorizado a inferência Generative AI. Confira a disponibilidade dos modelos na sua região e as tarifas.
2. Configure autenticação de usuário via perfil OCI e arquivo local de configuração conforme a documentação oficial. Nunca faça commit de chaves privadas, OCIDs sensíveis, wallets, senhas ou tokens.
3. Em banco Oracle Database 23ai ou posterior compatível com VECTOR, peça ao administrador um schema de teste e execute [DDL](../sql/oracle_vector_schema.sql) nele. A conta da aplicação deve ter apenas os privilégios necessários. Ajuste a dimensão e as quotas conforme o modelo escolhido.
4. Instale `python -m pip install -r requirements-oci.txt`.
5. Defina as variáveis de [.env.example](../.env.example) no shell ou por gerenciador de segredos; o aplicativo não carrega automaticamente arquivos .env. Informe IDs reais dos modelos de chat e embedding compatíveis com o SDK e região.
6. Somente após aprovar custo e dados: `export COPILOT_ALLOW_CLOUD=1`.
7. Ingestão (envia o corpus e grava no banco): `python -m copilot ingest-cloud --confirm`.
8. Consulta: `python -m copilot ask "Como diagnosticar falha de shuffle?" --mode oci`.
9. Interface: `COPILOT_MODE=oci uvicorn copilot.api:build_app --factory --host 127.0.0.1 --port 8000`.

A ingestão usa namespace por hash de corpus/modelo e MERGE transacional. O índice executa busca cosseno e bind de vetor. O índice não é ANN nem particionado; o limiar de similaridade é inicial e deve ser calibrado para cada modelo. Não exponha a interface à internet. Perguntas e contexto são transmitidos à OCI no modo cloud.

## Checklist para validação nativa

- [ ] Autorização IAM e acesso ao endpoint regional.
- [ ] Criação da tabela VECTOR e teste de bind real.
- [ ] Confirmação de dimensão, ingestão, repetição idempotente.
- [ ] Consulta e retorno de citações de fonte original.
- [ ] Medição de qualidade semântica, latência, consumo e custo.
- [ ] Testes de falha de rede, autenticação, limites e proteção de dados.

## Documentação

- [OCI Generative AI](https://docs.oracle.com/en-us/iaas/Content/generative-ai/home.htm)
- [LangChain com OCI](https://docs.oracle.com/en-us/iaas/Content/generative-ai/langchain.htm)
- [Oracle AI Vector Search](https://docs.oracle.com/en/database/oracle/oracle-database/23/vecse/)
- [OCI SDK configuration](https://docs.oracle.com/en-us/iaas/Content/API/Concepts/sdkconfig.htm)
