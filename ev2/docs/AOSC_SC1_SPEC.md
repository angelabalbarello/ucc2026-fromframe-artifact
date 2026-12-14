# A-OSC-SC1 — especificação proposta (NÃO implementada; bloqueia o congelamento do estresse)

**Estado:** proposta. Nenhum gerador A-OSC-SC1 foi implementado nesta entrega e nenhum resultado numérico do A-OSC histórico (E10, sementes 5001–5010) é transferido. `run_final.py stress` recusa a execução enquanto este documento não estiver resolvido e congelado.

## O que o A-OSC histórico fazia (E10)

`artifact/experiments/e10_eaml/scenarios.py` (`_osc_recipe`, `_osc_dx`): substituía episódios por curvas de risco oscilantes construídas à parte, com dx derivado da própria curva. Era um contrato diferente do SC1 (sem intervalos de comunicação SC1).

## Escolhas que precisam ser fixadas antes de qualquer configuração ser experimentada

| Item | Proposta | Por que ainda é pendente |
|---|---|---|
| Transformação temporal | multiplicar o escore de referência SC1 por um fator oscilante 1 + A·sin(2πt/P + φ), recortado em [0,1], aplicado só depois do onset nos críticos e ao longo do episódio nos não críticos | precisa preservar a classificação SC1 (requer/não requer alerta) e os intervalos de comunicação |
| Intensidade e período | A ∈ {0,3}, P = 24 quadros (≈2,5 s), φ sorteada por episódio de um canal RNG próprio | valores do E10 não são transferíveis diretamente |
| Ruído de observação | o mesmo do SC1 (ganho 0,10, ruído branco) | manter igualdade com o nominal |
| dx / MHEG | recalcular dx dos atributos SC1 sem alterar a suavização herdada; o fator oscilante não entra em dx | evitar que a oscilação seja "vista" diretamente pelo gate |
| Onset, rótulos, contextos | os do SC1, inalterados | — |
| RNG | novo canal derivado de SeedSequence(seed).spawn(5)[4], sem alterar os quatro canais SC1 | garantir fluxos nominais idênticos |
| Sementes | 16001–16010 (estresse final); desenvolvimento do estresse em 14001–14010 com o mesmo gerador | — |
| Validação | em desenvolvimento: (i) o nominal é idêntico com A=0; (ii) os intervalos SC1 não mudam; (iii) frequência de cópias e de alertas sobe em relação ao nominal | — |
| Hashes | hash do gerador incluído no cache e no congelamento | — |

Decisão pendente: aceitar ou alterar esta proposta (PENDING_DECISIONS.md, item P1).
