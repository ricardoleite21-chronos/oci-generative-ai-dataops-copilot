# Relatório de qualidade

## Execuções locais

| Evidência | Resultado |
|---|---:|
| Testes automatizados unittest | 36/36 |
| Questões de smoke test | 22/22 |
| Questões de stress — baseline | 8/10 |
| Questões de stress — após ajuste | 10/10 |
| Hit@3, MRR@3, fontes esperadas, validade das citações — smoke | 1,00 |
| Checagem sintática JavaScript e Python | OK |

Os testes de stress identificaram recuperação inadequada e resposta fora de domínio. Foram incluídos aliases e regra de cobertura lexical para melhorar o índice local. O corpus foi preservado. Compare [baseline](../examples/stress-baseline.json), [resultado revisado](../examples/stress-evaluation.json) e [smoke](../examples/evaluation.json).

As métricas são baseadas em um corpus pequeno e sintético. O conjunto de stress foi usado para ajuste, portanto não é um teste independente de generalização. Não medem fidelidade/qualidade de LLM, desempenho cloud ou eficácia de segurança em produção. A latência observada é apenas a desse ambiente e pode variar.

Testes automatizados cobrem recuperação, controles de entrada, citações, fluxo de abstinência, rastreamento, contratos de API e adaptadores cloud com doubles. A interface web teve seus arquivos servidos e sintaxe verificada, mas não foi inspecionada visualmente em navegador por indisponibilidade do binário. Docker e GitHub Actions foram configurados, não executados. Python 3.12 foi utilizado localmente; a matriz CI prevê 3.11 e 3.12.

```bash
python -m unittest discover -s tests -v
python -m copilot evaluate
python -m copilot evaluate --questions data/eval/stress_questions.json --output output/stress.json
```

## Métricas

- Hit@3: proporção das perguntas respondíveis em que a fonte esperada aparece nos três primeiros resultados.
- MRR@3: média do inverso da posição da fonte esperada (zero quando ausente).
- Cited source accuracy: proporção de perguntas respondíveis em que a fonte esperada é citada.
- Citation validity: presença de citações válidas no contexto recuperado para respostas; abstinência não deve inventar citações.
- Negative status accuracy: classificação correta dos pedidos sem evidência ou bloqueados.

Os dados de avaliação preservam casos e resultados individuais para reexecução e auditoria.
