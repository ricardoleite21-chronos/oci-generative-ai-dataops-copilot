# Arquitetura

```mermaid
flowchart LR
  U[Operador DataOps] --> API[CLI / API FastAPI]
  API --> G[Validação e guardrails]
  G --> R[Recuperação top-k]
  D[Runbooks sintéticos] --> R
  R --> M[Resposta baseada em fontes]
  M --> C[Validação de citações]
  C --> U
  C --> T[Trace JSONL]
  E[Avaliação automatizada] --> G
```

No modo local, o índice usa embeddings **esparsos TF-IDF**, sem modelo neural, recuperação cosseno e resposta extrativa. Normalização e aliases auxiliam consultas em português e erros técnicos em inglês. Não exige serviços externos. Em modo OCI, embeddings e geração são delegados ao serviço por LangChain e a recuperação usa Oracle AI Vector Search com busca exata.

| Decisão | Justificativa |
|---|---|
| Arquitetura por interfaces | Permite testar sem credenciais e trocar implementação do índice e gerador. |
| Fontes com ID por conteúdo | Facilita auditoria; versão determinística do corpus. |
| Resposta somente leitura | Separa diagnóstico de alteração de infraestrutura. |
| Abstinência | Sem evidência suficiente, evita recomendar passos inventados. |
| Logs mínimos | Não persiste pergunta/resposta bruta; guarda metadados técnicos. |
| Dados fictícios | Protege informações de clientes, rotinas, credenciais e incidentes de empregadores. |

Conceitos de LLM: tokenização, janela de contexto, geração condicionada pelo contexto, embeddings e recuperação de documentos. RAG não muda pesos do modelo (diferentemente de fine-tuning). Controle de contexto e validade das citações não comprovam fidelidade semântica; revisão humana continua necessária.

Em produção: avaliação independente, autorização por documento, SSO, rate limiting, filtragem de dados, proteção contra injeção indireta, observabilidade centralizada, políticas IAM de menor privilégio e gestão de custos. O laboratório não possui essas garantias.
