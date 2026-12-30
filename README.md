<div align="center">

# OCI Generative AI — DataOps Copilot

**RAG aplicado à engenharia de dados, sustentação e observabilidade**

[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![Oracle Cloud](https://img.shields.io/badge/Oracle_Cloud-Generative_AI-F80000?style=flat-square&logo=oracle&logoColor=white)](https://docs.oracle.com/en-us/iaas/Content/generative-ai/home.htm)
[![LangChain](https://img.shields.io/badge/LangChain-OCI-1C3C3C?style=flat-square)](docs/03-oci-setup.md)
[![Oracle Vector Search](https://img.shields.io/badge/Oracle-AI_Vector_Search-C74634?style=flat-square)](sql/oracle_vector_schema.sql)
[![FastAPI](https://img.shields.io/badge/FastAPI-API-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=flat-square&logo=docker&logoColor=white)](Dockerfile)
[![Testes locais](https://img.shields.io/badge/Testes_locais-47%2F47-2EA44F?style=flat-square)](tests/test_regression.py)
[![Cobertura Python](https://img.shields.io/badge/Cobertura_Python-100%25-2EA44F?style=flat-square)](tests/test_regression.py)
[![Certificação](https://img.shields.io/badge/OCI-GenAI_Professional_2025-D09337?style=flat-square)](docs/01-certification.md)
[![Licença](https://img.shields.io/badge/License-MIT-blue?style=flat-square)](LICENSE)

<img src="docs/assets/oci-generative-ai-professional.png" width="260" alt="Selo Oracle Certified Professional — OCI Generative AI 2025">

**Ricardo Oliveira Junqueira Leite**

</div>

## Visão geral

Laboratório independente de Inteligência Artificial Generativa inspirado na certificação **Oracle Cloud Infrastructure 2025 Certified Generative AI Professional**. O projeto converte conhecimentos de LLMs, embeddings, RAG e busca vetorial em um caso de uso de engenharia de dados: um assistente de consulta a runbooks para diagnóstico de incidentes e apoio à tomada de decisão operacional.

A solução recupera evidências, cita fontes, registra metadados de rastreabilidade e se abstém quando não encontra contexto suficiente. Não executa comandos, não altera infraestrutura e não utiliza dados reais de empregadores.

| Ambiente | Recursos | Estado |
|---|---|---|
| Local | RAG extrativo, vetores esparsos TF-IDF, recuperação cosseno, CLI, API e interface web | Testado |
| OCI | Chat e embeddings via LangChain OCI, recuperação vetorial no Oracle | Implementado; contratos testados com doubles; execução cloud não validada |
| OCI Generative AI Agents | Roteiro de migração para serviço gerenciado | Documentado; não implantado |
| Docker / GitHub Actions | Configuração de execução e validação automatizada | Configurado; execução ainda não verificada |

O modo local não é um LLM: usa recuperação lexical e resposta extrativa determinística. Funciona sem assinatura OCI ou chave de API. O modo cloud é opcional e requer autorização explícita.

## Certificação

| Informação | Detalhes |
|---|---|
| Credencial | Oracle Cloud Infrastructure 2025 Certified Generative AI Professional |
| Emissor | Oracle |
| Emissão informada | novembro de 2025 |
| Validade informada | novembro de 2027 |
| Evidência | [Selo original](docs/assets/oci-generative-ai-professional.webp) · [Matriz de competências e código](docs/01-certification.md) |
| Verificação oficial | [Oracle CertView](https://certview.oracle.com/) |

O selo foi fornecido pelo titular. A credencial nominativa e sua situação não foram verificadas independentemente. Consulte a documentação para os dados informados e o procedimento oficial de verificação.

## Arquitetura

```mermaid
flowchart TD
    A[CLI / Interface web / REST API] --> B[Guardrails e escopo]
    B --> C{Modo de recuperação}
    D[Runbooks sintéticos] --> E[TF-IDF e cosseno]
    D --> F[Embeddings OCI]
    C --> E
    C --> F
    F --> G[Oracle AI Vector Search]
    E --> H[Gerador extrativo]
    G --> I[OCI LLM via LangChain]
    H --> J[Controle de citações e abstinência]
    I --> J
    J --> K[Resposta com evidências]
    J --> L[Trace JSONL]
```

[Decisões arquiteturais](docs/02-architecture.md) · [Integração OCI](docs/03-oci-setup.md) · [Roteiro OCI Agents](docs/04-managed-agent.md)

## Casos de uso

- Atraso de workflows ETL e descumprimento de SLA.
- Dependência de pipelines e diagnóstico de predecessores.
- Reprocessamento controlado e critérios de escalonamento.
- Expiração de credenciais temporárias.
- Falhas Spark, perda de executores e shuffle.
- Concorrência de escrita, qualidade de dados, gestão de identidades e comunicação de incidentes.

São dez runbooks sintéticos, com vinte trechos recuperáveis. Não há logs, nomes de tabelas, dados pessoais ou procedimentos internos copiados de empresas.

## Como executar

Requisitos: Python 3.11 ou 3.12, terminal e ambiente virtual. O modo local de CLI utiliza a biblioteca padrão; para API e testes, instale as dependências.

```bash
python -m venv .venv
source .venv/bin/activate  # Linux/macOS
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m copilot ask "Como diagnosticar uma falha de shuffle?" 
```

### Interface e REST API

```bash
uvicorn copilot.api:build_app --factory --host 127.0.0.1 --port 8000
```

- Interface: http://127.0.0.1:8000
- Swagger: http://127.0.0.1:8000/docs
- Prontidão local: http://127.0.0.1:8000/health

```bash
curl -X POST http://127.0.0.1:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question":"Como investigar atraso de workflow ETL e SLA?","top_k":3}'
```

Veja uma [resposta JSON real gerada pelo modo local](examples/answer.json). Os traces são escritos em `output/traces.jsonl` e não guardam as perguntas e respostas brutas.

### Docker (opcional)

```bash
docker compose up --build
```

A configuração usa modo local, bind de porta em loopback e usuário não-root. A construção da imagem ainda não foi executada neste laboratório.

### OCI e Oracle Vector Search (opcional)

Consulte o [guia cloud](docs/03-oci-setup.md). São necessários um ambiente Oracle compatível com VECTOR, uma tenancy OCI autorizada, IDs de modelos disponíveis e permissões IAM. Nenhuma chamada cloud ocorre por padrão. Use somente dados de teste e confirme os custos antes de liberar a ingestão.

## Avaliação de qualidade

| Indicador | Resultado local |
|---|---:|
| Testes automatizados | **47/47 (100%)** |
| Cobertura de instruções Python em `copilot/` | **336/336 (100%)** |
| Smoke test | **22/22** |
| Stress test inicial | 8/10 |
| Stress test após correções | **10/10** |
| Hit@3 e MRR@3 no smoke test | 1,00 |
| Validade das citações no smoke test | 1,00 |

```bash
python -m pip install coverage==7.18.1
python -m coverage run --source=copilot -m unittest discover -s tests -v
python -m coverage report -m --fail-under=100
python -m copilot evaluate
python -m copilot evaluate --questions data/eval/stress_questions.json --output output/stress.json
```

**Revalidação de 30/12/2026:** 11 novos [testes de regressão](tests/test_regression.py), incluindo CLI, API, entradas inválidas e contratos simulados dos SDKs OCI/Oracle, com Python 3.12.16. O corpus, smoke e stress foram preservados. Foi removida uma condição inalcançável no chunking, sem alterar os resultados. [GitHub Actions](https://github.com/ricardoleite21-chronos/oci-generative-ai-dataops-copilot/actions) restaurado para Python 3.11/3.12; execução remota pendente. Cobertura Python não representa cobertura de JavaScript, homologação dos SDKs reais nem validação de produção.

[Relatório original de qualidade](docs/05-evaluation.md) · [Resultado de smoke](examples/evaluation.json) · [Stress baseline](examples/stress-baseline.json) · [Stress revisado](examples/stress-evaluation.json)

Essas métricas são restritas ao corpus sintético e aos casos testados. Os casos de stress foram usados na otimização, não constituindo conjunto independente. Não são métricas de uma implantação OCI, de avaliação humana do LLM ou de produção. Os guardrails são demonstrativos e não substituem gestão de acesso e segurança.

## Organização do repositório

```text
.
├── .github/workflows/ci.yml   # Pipeline de validação
├── copilot/                  # Núcleo RAG, CLI, API, OCI e avaliação
├── data/
│   ├── runbooks/             # Base fictícia de conhecimento
│   └── eval/                 # Casos de teste e stress
├── docs/                     # Certificação, arquitetura, guias e qualidade
│   └── assets/               # Evidência visual da certificação
├── examples/                 # Resultados reais de execução local
├── sql/                      # DDL Oracle Vector Search
├── tests/                    # Testes automatizados
├── web/                      # Interface web
├── .env.example              # Configuração sem segredos
├── Dockerfile
├── compose.yaml
├── requirements.txt
├── requirements-oci.txt
└── LICENSE
```

## Limitações e próximos passos

- Validar o caminho OCI/LangChain e DDL/conexão Oracle em ambiente autorizado.
- Implantar OCI Generative AI Agents conforme roteiro separado.
- Realizar avaliação independente de fidelidade, robustez e latência, com casos inéditos.
- Adicionar controles de segurança de produção, limites de custo e observabilidade distribuída.

## Referências e autoria

Projeto de portfólio de Ricardo Oliveira Junqueira Leite, desenvolvido para demonstrar competências adquiridas na certificação e aplicá-las a DataOps. Não é um repositório oficial Oracle. Dados, código e documentação do laboratório são originais; referências consultadas estão em [docs/06-references.md](docs/06-references.md).

Licença [MIT](LICENSE) para o software e a documentação originais. Marcas e selo Oracle pertencem aos respectivos titulares e não integram a licença MIT.
