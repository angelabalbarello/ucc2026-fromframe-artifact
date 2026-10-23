# EV1 — Teste final (sementes 13001–13020, 240 clusters; execução única)

## Vereditos (viável no teste ⇔ U90(alertas/viagem) ≤ B e SAR ≤ 0.05)

| Família@B | Selecionada (dev) | U90 carga | SAR | Orçamento | SAR ok | Viável no teste | Cobertura dev → teste | Atraso dev → teste (s) |
|---|---|---|---|---|---|---|---|---|
| S@2.00 | S125 | 1.990 | 0.003 | sim | sim | **sim** | 0.923 → 0.927 | 1.729 → 1.729 |
| S@2.25 | S125 | 1.990 | 0.003 | sim | sim | **sim** | 0.923 → 0.927 | 1.729 → 1.729 |
| S@2.50 | S117 | 2.472 | 0.013 | sim | sim | **sim** | 1.000 → 0.999 | 1.691 → 1.687 |
| S@2.75 | S092 | 2.696 | 0.014 | sim | sim | **sim** | 1.000 → 0.999 | 1.626 → 1.621 |
| S@3.00 | S068 | 2.889 | 0.015 | sim | sim | **sim** | 0.994 → 0.994 | 1.546 → 1.546 |
| F@2.00 | F124 | 1.990 | 0.000 | sim | sim | **sim** | 0.921 → 0.923 | 1.718 → 1.716 |
| F@2.25 | F124 | 1.990 | 0.000 | sim | sim | **sim** | 0.921 → 0.923 | 1.718 → 1.716 |
| F@2.50 | F116 | 2.429 | 0.000 | sim | sim | **sim** | 1.000 → 0.999 | 1.693 → 1.689 |
| F@2.75 | F093 | 2.646 | 0.006 | sim | sim | **sim** | 1.000 → 0.999 | 1.626 → 1.621 |
| F@3.00 | F068 | 2.766 | 0.000 | sim | sim | **sim** | 0.996 → 0.996 | 1.549 → 1.548 |
| M@2.00 | M124 | 1.981 | 0.012 | sim | sim | **sim** | 0.874 → 0.871 | 1.812 → 1.805 |
| M@2.25 | M124 | 1.981 | 0.012 | sim | sim | **sim** | 0.874 → 0.871 | 1.812 → 1.805 |
| M@2.50 | M108 | 2.484 | 0.021 | sim | sim | **sim** | 0.983 → 0.983 | 1.747 → 1.745 |
| M@2.75 | M092 | 2.725 | 0.025 | sim | sim | **sim** | 1.000 → 1.000 | 1.705 → 1.701 |
| M@3.00 | M068 | 2.851 | 0.023 | sim | sim | **sim** | 0.998 → 0.999 | 1.637 → 1.634 |

## Selecionadas com B = 2.5 e contrapartes com todos os quadros (média por cluster [IC 95%])

| Medida | S117 | F116 | M108 | S117-all | F116-all | M108-all |
|---|---|---|---|---|---|---|
| Cobertura | 0.999 [0.999, 1.000] | 0.999 [0.999, 1.000] | 0.983 [0.981, 0.986] | 0.999 [0.999, 1.000] | 0.999 [0.999, 1.000] | 0.982 [0.979, 0.984] |
| Cobertura — abruptos | 1.000 [0.999, 1.000] | 1.000 [0.999, 1.000] | 1.000 [0.999, 1.000] | 1.000 [0.999, 1.000] | 1.000 [0.999, 1.000] | 1.000 [0.999, 1.000] |
| Cobertura — progressivos | 0.999 [0.997, 1.000] | 0.999 [0.998, 1.000] | 0.967 [0.962, 0.972] | 0.999 [0.997, 1.000] | 0.999 [0.997, 1.000] | 0.964 [0.958, 0.969] |
| Atraso entre detectados (s) | 1.687 [1.673, 1.702] | 1.689 [1.674, 1.703] | 1.745 [1.729, 1.761] | 1.687 [1.673, 1.702] | 1.687 [1.673, 1.702] | 1.743 [1.727, 1.759] |
| Carga (alertas/viagem) | 2.449 [2.423, 2.476] | 2.409 [2.386, 2.433] | 2.466 [2.444, 2.488] | 2.415 [2.389, 2.440] | 2.486 [2.459, 2.514] | 2.451 [2.429, 2.472] |
| Fora de eventos requeridos/viagem | 0.005 [0.002, 0.007] | 0.005 [0.002, 0.007] | 0.000 [0.000, 0.000] | 0.005 [0.002, 0.007] | 0.005 [0.002, 0.007] | 0.000 [0.000, 0.000] |
|   · Normais | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
|   · Atenção | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
|   · Limítrofes | 0.005 [0.002, 0.007] | 0.005 [0.002, 0.007] | 0.000 [0.000, 0.000] | 0.005 [0.002, 0.007] | 0.005 [0.002, 0.007] | 0.000 [0.000, 0.000] |
|   · Críticos antes do onset | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| Repetições no evento requerido/viagem | 0.446 [0.421, 0.472] | 0.406 [0.384, 0.429] | 0.499 [0.476, 0.523] | 0.411 [0.387, 0.436] | 0.483 [0.457, 0.510] | 0.487 [0.464, 0.510] |
| Redundância por classe/viagem | 0.724 [0.699, 0.749] | 0.709 [0.687, 0.731] | 1.263 [1.229, 1.297] | 0.702 [0.679, 0.726] | 0.759 [0.734, 0.785] | 1.246 [1.213, 1.280] |
| Execuções/episódio (custo total) | 42.594 [42.313, 42.874] | 42.615 [42.334, 42.897] | 42.594 [42.313, 42.874] | 96.000 [96.000, 96.000] | 96.000 [96.000, 96.000] | 96.000 [96.000, 96.000] |
| Pedidos de recomputação/viagem | 0.000 [0.000, 0.000] | 0.423 [0.396, 0.450] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| Execuções forçadas em quadros que o MHEG não teria computado/viagem | 0.000 [0.000, 0.000] | 0.241 [0.223, 0.260] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| U90 da carga | 2.472 | 2.429 | 2.484 | 2.436 | 2.510 | 2.469 |
| SAR | 0.013 | 0.000 | 0.021 | 0.000 | 0.000 | 0.000 |
| Alertas com valor dominante reutilizado | 0.073 | 0.037 | 0.066 | 0.000 | 0.000 | 0.000 |
| Idade p90 do valor dominante (quadros) | 0.000 | 0.000 | 3.000 | 0.000 | 0.000 | 3.000 |
| Atraso p50 (s, agregado) | 1.042 | 1.146 | 0.938 | 1.042 | 1.042 | 0.938 |
| Atraso p90 (s, agregado) | 3.229 | 3.229 | 3.333 | 3.229 | 3.229 | 3.333 |
| Críticos detectados | 9592 | 9593 | 9440 | 9592 | 9592 | 9425 |
| Críticos | 9600 | 9600 | 9600 | 9600 | 9600 | 9600 |
| Alertas | 11757 | 11565 | 11837 | 11590 | 11935 | 11763 |

## Contrastes pareados (Δ [IC 95%])

Leitura pré-declarada: diferença só se o IC exclui 0; não inferioridade com margens -0.02 (cobertura) e +0.25 s (atraso).

### M108 (M) − S117 (S)

Cobertura: diferença=True, não inferior (−0.02)=True; atraso: diferença=True, não inferior (+0.25 s)=True.

| Medida | Δ | IC 95% |
|---|---|---|
| Cobertura | -0.016 | [-0.018, -0.013] |
| Cobertura — abruptos | +0.000 | [+0.000, +0.000] |
| Cobertura — progressivos | -0.032 | [-0.037, -0.027] |
| Atraso entre detectados (s) | +0.058 | [+0.054, +0.062] |
| Carga (alertas/viagem) | +0.017 | [+0.002, +0.032] |
| Fora de eventos requeridos/viagem | -0.005 | [-0.007, -0.002] |
| Normais | +0.000 | [+0.000, +0.000] |
| Atenção | +0.000 | [+0.000, +0.000] |
| Limítrofes | -0.005 | [-0.007, -0.002] |
| Críticos antes do onset | +0.000 | [+0.000, +0.000] |
| Repetições no evento requerido/viagem | +0.053 | [+0.040, +0.067] |
| Redundância por classe/viagem | +0.539 | [+0.510, +0.567] |
| Execuções/episódio (custo total) | +0.000 | [+0.000, +0.000] |
| Pedidos de recomputação/viagem | +0.000 | [+0.000, +0.000] |
| Execuções forçadas em quadros que o MHEG não teria computado/viagem | +0.000 | [+0.000, +0.000] |

### M108 (M) − F116 (F)

Cobertura: diferença=True, não inferior (−0.02)=True; atraso: diferença=True, não inferior (+0.25 s)=True.

| Medida | Δ | IC 95% |
|---|---|---|
| Cobertura | -0.016 | [-0.018, -0.013] |
| Cobertura — abruptos | +0.000 | [+0.000, +0.000] |
| Cobertura — progressivos | -0.032 | [-0.037, -0.027] |
| Atraso entre detectados (s) | +0.057 | [+0.053, +0.061] |
| Carga (alertas/viagem) | +0.057 | [+0.042, +0.071] |
| Fora de eventos requeridos/viagem | -0.005 | [-0.007, -0.002] |
| Normais | +0.000 | [+0.000, +0.000] |
| Atenção | +0.000 | [+0.000, +0.000] |
| Limítrofes | -0.005 | [-0.007, -0.002] |
| Críticos antes do onset | +0.000 | [+0.000, +0.000] |
| Repetições no evento requerido/viagem | +0.093 | [+0.080, +0.107] |
| Redundância por classe/viagem | +0.554 | [+0.526, +0.582] |
| Execuções/episódio (custo total) | -0.022 | [-0.024, -0.020] |
| Pedidos de recomputação/viagem | -0.423 | [-0.450, -0.396] |
| Execuções forçadas em quadros que o MHEG não teria computado/viagem | -0.241 | [-0.260, -0.223] |

### F116 (F) − S117 (S)

Cobertura: diferença=False, não inferior (−0.02)=True; atraso: diferença=True, não inferior (+0.25 s)=True.

| Medida | Δ | IC 95% |
|---|---|---|
| Cobertura | +0.000 | [-0.000, +0.000] |
| Cobertura — abruptos | +0.000 | [+0.000, +0.000] |
| Cobertura — progressivos | +0.000 | [-0.000, +0.001] |
| Atraso entre detectados (s) | +0.001 | [+0.001, +0.002] |
| Carga (alertas/viagem) | -0.040 | [-0.051, -0.029] |
| Fora de eventos requeridos/viagem | -0.000 | [-0.001, +0.000] |
| Normais | +0.000 | [+0.000, +0.000] |
| Atenção | +0.000 | [+0.000, +0.000] |
| Limítrofes | -0.000 | [-0.001, +0.000] |
| Críticos antes do onset | +0.000 | [+0.000, +0.000] |
| Repetições no evento requerido/viagem | -0.040 | [-0.051, -0.029] |
| Redundância por classe/viagem | -0.015 | [-0.026, -0.004] |
| Execuções/episódio (custo total) | +0.022 | [+0.020, +0.024] |
| Pedidos de recomputação/viagem | +0.423 | [+0.396, +0.450] |
| Execuções forçadas em quadros que o MHEG não teria computado/viagem | +0.241 | [+0.223, +0.260] |

### S117 (S) − S117-all (todos os quadros)

Cobertura: diferença=False, não inferior (−0.02)=True; atraso: diferença=False, não inferior (+0.25 s)=True.

| Medida | Δ | IC 95% |
|---|---|---|
| Cobertura | +0.000 | [+0.000, +0.000] |
| Cobertura — abruptos | +0.000 | [+0.000, +0.000] |
| Cobertura — progressivos | +0.000 | [+0.000, +0.000] |
| Atraso entre detectados (s) | +0.000 | [-0.000, +0.000] |
| Carga (alertas/viagem) | +0.035 | [+0.029, +0.041] |
| Fora de eventos requeridos/viagem | +0.000 | [+0.000, +0.000] |
| Normais | +0.000 | [+0.000, +0.000] |
| Atenção | +0.000 | [+0.000, +0.000] |
| Limítrofes | +0.000 | [+0.000, +0.000] |
| Críticos antes do onset | +0.000 | [+0.000, +0.000] |
| Repetições no evento requerido/viagem | +0.035 | [+0.029, +0.041] |
| Redundância por classe/viagem | +0.022 | [+0.016, +0.028] |
| Execuções/episódio (custo total) | -53.406 | [-53.687, -53.126] |
| Pedidos de recomputação/viagem | +0.000 | [+0.000, +0.000] |
| Execuções forçadas em quadros que o MHEG não teria computado/viagem | +0.000 | [+0.000, +0.000] |

### F116 (F) − F116-all (todos os quadros)

Cobertura: diferença=False, não inferior (−0.02)=True; atraso: diferença=True, não inferior (+0.25 s)=True.

| Medida | Δ | IC 95% |
|---|---|---|
| Cobertura | +0.000 | [-0.000, +0.000] |
| Cobertura — abruptos | +0.000 | [+0.000, +0.000] |
| Cobertura — progressivos | +0.000 | [-0.000, +0.001] |
| Atraso entre detectados (s) | +0.001 | [+0.001, +0.002] |
| Carga (alertas/viagem) | -0.077 | [-0.087, -0.067] |
| Fora de eventos requeridos/viagem | -0.000 | [-0.001, +0.000] |
| Normais | +0.000 | [+0.000, +0.000] |
| Atenção | +0.000 | [+0.000, +0.000] |
| Limítrofes | -0.000 | [-0.001, +0.000] |
| Críticos antes do onset | +0.000 | [+0.000, +0.000] |
| Repetições no evento requerido/viagem | -0.077 | [-0.087, -0.067] |
| Redundância por classe/viagem | -0.050 | [-0.060, -0.041] |
| Execuções/episódio (custo total) | -53.385 | [-53.666, -53.103] |
| Pedidos de recomputação/viagem | +0.423 | [+0.396, +0.450] |
| Execuções forçadas em quadros que o MHEG não teria computado/viagem | +0.241 | [+0.223, +0.260] |

### M108 (M) − M108-all (todos os quadros)

Cobertura: diferença=True, não inferior (−0.02)=True; atraso: diferença=True, não inferior (+0.25 s)=True.

| Medida | Δ | IC 95% |
|---|---|---|
| Cobertura | +0.002 | [+0.001, +0.002] |
| Cobertura — abruptos | +0.000 | [+0.000, +0.000] |
| Cobertura — progressivos | +0.003 | [+0.002, +0.005] |
| Atraso entre detectados (s) | +0.002 | [+0.001, +0.003] |
| Carga (alertas/viagem) | +0.015 | [+0.011, +0.020] |
| Fora de eventos requeridos/viagem | +0.000 | [+0.000, +0.000] |
| Normais | +0.000 | [+0.000, +0.000] |
| Atenção | +0.000 | [+0.000, +0.000] |
| Limítrofes | +0.000 | [+0.000, +0.000] |
| Críticos antes do onset | +0.000 | [+0.000, +0.000] |
| Repetições no evento requerido/viagem | +0.012 | [+0.008, +0.017] |
| Redundância por classe/viagem | +0.016 | [+0.012, +0.021] |
| Execuções/episódio (custo total) | -53.406 | [-53.687, -53.126] |
| Pedidos de recomputação/viagem | +0.000 | [+0.000, +0.000] |
| Execuções forçadas em quadros que o MHEG não teria computado/viagem | +0.000 | [+0.000, +0.000] |

## Todas as configurações executadas no teste

| Execução | Selecionada para | Cobertura | Atraso (s) | Carga (U90) | Fora de req./viagem | SAR | Execuções/ep. |
|---|---|---|---|---|---|---|---|
| S125 | S@2.00; S@2.25 | 0.927 | 1.729 | 1.983 (1.990) | 0.000 | 0.003 | 42.6 |
| S117 | S@2.50 | 0.999 | 1.687 | 2.449 (2.472) | 0.005 | 0.013 | 42.6 |
| S092 | S@2.75 | 0.999 | 1.621 | 2.666 (2.696) | 0.032 | 0.014 | 42.6 |
| S068 | S@3.00 | 0.994 | 1.546 | 2.851 (2.889) | 0.143 | 0.015 | 42.6 |
| F124 | F@2.00; F@2.25 | 0.923 | 1.716 | 1.983 (1.990) | 0.000 | 0.000 | 42.6 |
| F116 | F@2.50 | 0.999 | 1.689 | 2.409 (2.429) | 0.005 | 0.000 | 42.6 |
| F093 | F@2.75 | 0.999 | 1.621 | 2.618 (2.646) | 0.031 | 0.006 | 42.6 |
| F068 | F@3.00 | 0.996 | 1.548 | 2.730 (2.766) | 0.137 | 0.000 | 42.6 |
| M124 | M@2.00; M@2.25 | 0.871 | 1.805 | 1.969 (1.981) | 0.000 | 0.012 | 42.6 |
| M108 | M@2.50 | 0.983 | 1.745 | 2.466 (2.484) | 0.000 | 0.021 | 42.6 |
| M092 | M@2.75 | 1.000 | 1.701 | 2.699 (2.725) | 0.006 | 0.025 | 42.6 |
| M068 | M@3.00 | 0.999 | 1.634 | 2.818 (2.851) | 0.044 | 0.023 | 42.6 |
| S117-all | S@2.50 (contraparte, todos os quadros) | 0.999 | 1.687 | 2.415 (2.436) | 0.005 | 0.000 | 96.0 |
| F116-all | F@2.50 (contraparte, todos os quadros) | 0.999 | 1.687 | 2.486 (2.510) | 0.005 | 0.000 | 96.0 |
| M108-all | M@2.50 (contraparte, todos os quadros) | 0.982 | 1.743 | 2.451 (2.469) | 0.000 | 0.000 | 96.0 |

## Alertas fora de eventos requeridos por receita (por 100 episódios), selecionadas B = 2.5

| Receita | S117 | F116 | M108 | S117-all | F116-all | M108-all |
|---|---|---|---|---|---|---|
| L01 | 0.19 | 0.16 | 0.00 | 0.19 | 0.19 | 0.00 |
| L03 | 0.51 | 0.51 | 0.00 | 0.51 | 0.51 | 0.00 |
(receitas omitidas: zero em todas as colunas)
