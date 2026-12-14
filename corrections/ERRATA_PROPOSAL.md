# Proposta de errata (não enviada)

## Artigo UCC 2026 (paper 3998) — nenhuma errata proposta

A correção não altera nenhum resultado do artigo. A2 e todas as variantes publicadas usam W ≥ 6 > `max_skip_safe` = 4, caso em que a idade truncada e a idade real dão o mesmo predicado (argumento e testes em `CHANGELOG.md`). O holdout 3001–3020 foi reexecutado nos cenários original e de pico corrigido, com 0 episódios alterados e o lado "antes" idêntico às saídas congeladas. O parágrafo do EV1 em §VI continua correto para as configurações selecionadas, executadas com a correção (cobertura, atraso e alertas limítrofes inalterados; ver `IMPACT_REPORT.md`, seção 2). A descrição do mecanismo E3 no artigo ("if the newest computation is also older than four frames, the EAML requests a refresh") já corresponde ao comportamento corrigido.

Resultados não reexecutados (A-OSC, sensibilidade, EGS reotimizado, desenvolvimento E10, pós-hoc A3–A5) ficam cobertos apenas pelo argumento e pelos testes, não por reexecução.

## EV1 (relatório, relatório companheiro e `supplementary/ev1_separate_study/`) — proposta

**Onde:** tabela de métricas do teste (linha "Pedidos de recomputação/viagem"), descrição da família M (protocolo §3 e relatório companheiro, linha "Necessary differences") e comparação de SAR entre famílias.

**Texto proposto:**

> Erratum (December 2026). In the runtime used by EV1, the age that triggers the forced refresh of the mediation family was bounded by the EAML window length. With W = 4 — 72 of the 144 M configurations, including every selected one (M124, M108, M092, M068) — the age never exceeded the 4-frame threshold, so the forced refresh described for family M was inactive; hence 0 refresh requests per trip for M108. With the corrected age and the same frozen configurations on the same test seeds, coverage, detected-event delay, load and budget verdicts are unchanged (M108: coverage 0.983, delay 1.745 s, upper one-sided 95% load bound 2.484), M108's stale-alert rate falls from 0.021 to 0.013, refresh requests rise from 0 to 0.42 per trip and executions rise by 0.05%. Applying the pre-registered EV1 selection rule to the development seeds with the corrected age selects the same configuration at every budget. The study's conclusions — all families met the budget, the simple safeguards were competitive, and a general superiority of mediation was not established — are unchanged.

**Também:** "U90" no EV1 é média + 1,645·EP = limite superior unilateral de 95% (nome histórico; `U90_NOTE.md`).

A decisão de publicar a errata e o canal ficam com os autores.
