# A-OSC-SC1 — especificação e validação em desenvolvimento

**Estado (14/12/2026, commit `b288296`):** **implementado conforme a proposta abaixo (decisão P1), mas NÃO validado.** Na validação em desenvolvimento, os critérios (i) e (ii) passaram e o critério (iii) **falhou**: o estresse aumentou os alertas fora de evento requerido e reduziu a cobertura, mas **reduziu** as cópias (SAR12, DSR2, fração de pico reutilizado) e não aumentou os alertas por viagem de forma detectável. O item de prontidão continua falso e `run_final.py stress` continua recusando. Nenhuma semente 16001–16010 foi gerada. Nenhum resultado do A-OSC histórico (E10, sementes 5001–5010) é transferido.

Implementação: `ev2/src/aosc_sc1.py` (não altera `sc1/sim/sc1.py`); parâmetros em `config/ev2_config.json` → `aosc_sc1`; acesso só por `stream.stream(..., scenario="aosc_sc1")`, com a guarda de sementes antes do cache; hash do gerador inclui `aosc_sc1.py` e os parâmetros. Sementes finais presas ao cenário: 15001–15020 só nominal, 16001–16010 só A-OSC-SC1.

## Validação em desenvolvimento (só B0; sementes 14002–14011)

Saída: `outputs/diagnostics/aosc_validate_dev_5b2dcacb875c5537/result.json` (`python -I ev2/src/diagnose.py aosc-validate`). Diferenças estresse − nominal com bootstrap pareado de clusters (20.000 réplicas), limites unilaterais 95%.

| Critério | Resultado |
|---|---|
| (i) com A = 0 o fluxo é idêntico ao SC1 | **passou** — hash exógeno idêntico nas 10 sementes (e teste automatizado na semente de integração 14001) |
| (ii) rótulos, onsets, intervalos SC1, dx, resposta e observações antes do onset inalterados | **passou** nas 10 sementes; 100% dos episódios têm observação alterada em algum quadro |
| (iii) frequência de cópias e de alertas sobe | **falhou** (tabela abaixo) |

| B0 | Nominal | A-OSC-SC1 | Δ (LI95; LS95) |
|---|---|---|---|
| Alertas/viagem | 2,437 | 2,448 | +0,011 (−0,006; +0,028) |
| Fora de evento requerido/viagem | 0,000 | 0,070 | +0,070 (+0,053; +0,088) |
| Cobertura | 0,984 | 0,964 | −0,020 (−0,026; −0,015) |
| TTA efetiva (s) | 1,97 | 2,29 | — |
| SAR12 | 0,0203 | 0,0152 | −0,0052 (−0,0080; −0,0024) |
| DSR2 bruta | 0,0672 | 0,0478 | −0,0194 (−0,0251; −0,0136) |
| Fração de pico reutilizado | 0,064 | 0,038 | −0,026 (−0,032; −0,020) |
| Execuções/viagem | 510,0 | 509,0 | — |

Leitura: com estes parâmetros o A-OSC-SC1 funciona como estresse de **alarmes fora de evento e perda de cobertura**, não de **reúso de cópias**. Uma hipótese (não testada) é que a oscilação de 2,5 s cria picos computados que deslocam as cópias do top-3. O critério (iii) foi fixado antes da execução e **não** foi alterado depois do resultado.

## Decisão pendente P1b (antes do congelamento)

1. **Aceitar o gerador como está e reescrever o papel do estresse** (robustez de cobertura e de alarmes fora de evento, sem exigir mais cópias). O critério (iii) seria declarado reprovado e substituído por um critério de papel, com registro explícito.
2. **Alterar o gerador** (por exemplo, oscilação mais lenta, amplitude maior ou oscilação também em dx) e validar de novo. Isso é ajuste em desenvolvimento e precisa ficar registrado com todas as variantes tentadas, para não virar busca do estresse que favorece as intervenções.
3. **Retirar o estresse do EV2** e relatar só o teste nominal (as sementes 16001–16010 continuam reservadas e fechadas).

## Proposta aceita em P1 (mantida como registro)

Nota: o desenvolvimento passou a ser 14002–14011 (P6); a linha "Sementes" abaixo é o texto original da proposta.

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
