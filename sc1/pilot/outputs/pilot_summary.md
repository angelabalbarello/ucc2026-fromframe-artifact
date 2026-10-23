# SC1 — piloto em desenvolvimento (sementes 12001–12005, 60 clusters persona×semente, 20 viagens × 12 episódios por cluster)

Configurações congeladas do E10, sem busca. Média por cluster; contrastes pareados com IC 95%.

## Por braço

| Medida | REF | A1 | A2 | A2-all | A2T | REF-G2 | A1-G2 | A2T-G1 |
|---|---|---|---|---|---|---|---|---|
| Cobertura (todos os críticos) | 0.882 | 0.880 | 0.886 | 0.869 | 1.000 | 1.000 | 1.000 | 0.910 |
| Cobertura — abruptos | 0.878 | 0.878 | 0.872 | 0.859 | 1.000 | 1.000 | 1.000 | 0.915 |
| Cobertura — progressivos | 0.887 | 0.883 | 0.899 | 0.878 | 1.000 | 0.999 | 0.999 | 0.906 |
| Atraso entre detectados (s, média por cluster) | 1.462 | 1.459 | 1.898 | 1.880 | 1.705 | 1.625 | 1.625 | 1.594 |
| Carga: alertas/viagem | 2.771 | 2.778 | 2.433 | 2.526 | 3.048 | 2.638 | 2.690 | 2.850 |
| Alertas fora de eventos requeridos/viagem | 0.453 | 0.442 | 0.003 | 0.006 | 0.005 | 0.037 | 0.034 | 0.214 |
|   · em Normais | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
|   · em Atenção | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
|   · em Limítrofes | 0.453 | 0.442 | 0.003 | 0.006 | 0.005 | 0.037 | 0.034 | 0.214 |
|   · em Críticos antes do onset | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| Repetições dentro do evento requerido/viagem | 0.552 | 0.575 | 0.658 | 0.783 | 1.043 | 0.602 | 0.657 | 0.815 |
| Alertas com classe redundante/viagem | 0.985 | 0.951 | 0.974 | 1.060 | 1.263 | 0.702 | 0.708 | 0.711 |
| SAR (fração de alertas com >60% de quadros reutilizados nos últimos 12) | 0.000 | 0.014 | 0.003 | 0.000 | 0.006 | 0.000 | 0.012 | 0.006 |
| Fração de alertas cujo valor dominante é reutilizado | 0.000 | 0.079 | 0.068 | 0.000 | 0.076 | 0.000 | 0.095 | 0.053 |
| Execuções do detector/episódio (de 96) | 96.000 | 42.652 | 42.678 | 96.000 | 42.678 | 96.000 | 42.652 | 42.678 |
| Fração de quadros computados | 1.000 | 0.444 | 0.445 | 1.000 | 0.445 | 1.000 | 0.444 | 0.445 |
| Pedidos de recomputação/viagem | 0.000 | 0.000 | 0.509 | 0.000 | 0.509 | 0.000 | 0.000 | 0.509 |
| Execuções forçadas em quadros que o MHEG não teria computado/viagem (não é o acréscimo líquido total) | 0.000 | 0.000 | 0.301 | 0.000 | 0.301 | 0.000 | 0.000 | 0.301 |

## Agregado (episódios/alertas reunidos)

| Medida | REF | A1 | A2 | A2-all | A2T | REF-G2 | A1-G2 | A2T-G1 |
|---|---|---|---|---|---|---|---|---|
| Críticos detectados (n) | 2118 | 2112 | 2126 | 2085 | 2400 | 2399 | 2399 | 2185 |
| Atraso p50 (s) | 1.719 | 1.615 | 2.292 | 2.292 | 1.510 | 0.938 | 0.938 | 0.729 |
| Atraso p90 (s) | 2.812 | 2.812 | 3.438 | 3.438 | 3.229 | 3.125 | 3.125 | 3.021 |
| Alertas (n) | 3325 | 3333 | 2920 | 3031 | 3658 | 3166 | 3228 | 3420 |
| Idade do valor dominante no alerta, p50 (quadros) | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 |
| Idade do valor dominante no alerta, p90 (quadros) | 0.000 | 0.000 | 7.000 | 7.000 | 7.000 | 0.000 | 0.000 | 7.000 |
| Idade do último cálculo no alerta, média (quadros) | 0.000 | 0.176 | 0.236 | 0.000 | 0.192 | 0.000 | 0.242 | 0.149 |
| Fração reutilizada na janela W no alerta (A2) | — | — | 0.127 | 0.000 | 0.132 | — | — | 0.133 |

## Contrastes pareados (Δ médio [IC 95%])

### A1 − REF — isola: seletividade em A1 (mesma regra e guarda; só a computação difere)

| Medida | Δ | IC 95% |
|---|---|---|
| Cobertura (todos os críticos) | -0.002 | [-0.005, +0.000] |
| Cobertura — abruptos | +0.000 | [-0.002, +0.002] |
| Cobertura — progressivos | -0.005 | [-0.009, -0.001] |
| Atraso entre detectados (s, média por cluster) | -0.003 | [-0.007, +0.000] |
| Carga: alertas/viagem | +0.007 | [+0.002, +0.012] |
| Alertas fora de eventos requeridos/viagem | -0.011 | [-0.017, -0.005] |
| em Normais | +0.000 | [+0.000, +0.000] |
| em Atenção | +0.000 | [+0.000, +0.000] |
| em Limítrofes | -0.011 | [-0.017, -0.005] |
| em Críticos antes do onset | +0.000 | [+0.000, +0.000] |
| Repetições dentro do evento requerido/viagem | +0.023 | [+0.014, +0.031] |
| Alertas com classe redundante/viagem | -0.034 | [-0.048, -0.020] |
| SAR (fração de alertas com >60% de quadros reutilizados nos últimos 12) | +0.014 | [+0.010, +0.018] |
| Fração de alertas cujo valor dominante é reutilizado | +0.079 | [+0.069, +0.089] |
| Execuções do detector/episódio (de 96) | -53.348 | [-53.893, -52.804] |
| Fração de quadros computados | -0.556 | [-0.561, -0.550] |
| Pedidos de recomputação/viagem | +0.000 | [+0.000, +0.000] |
| Execuções forçadas em quadros que o MHEG não teria computado/viagem (não é o acréscimo líquido total) | +0.000 | [+0.000, +0.000] |

### A2 − A2-all — isola: seletividade em A2 (mesma regra e guarda; só a computação difere)

| Medida | Δ | IC 95% |
|---|---|---|
| Cobertura (todos os críticos) | +0.017 | [+0.009, +0.025] |
| Cobertura — abruptos | +0.013 | [+0.003, +0.023] |
| Cobertura — progressivos | +0.021 | [+0.009, +0.033] |
| Atraso entre detectados (s, média por cluster) | +0.018 | [+0.001, +0.035] |
| Carga: alertas/viagem | -0.092 | [-0.116, -0.069] |
| Alertas fora de eventos requeridos/viagem | -0.003 | [-0.005, +0.000] |
| em Normais | +0.000 | [+0.000, +0.000] |
| em Atenção | +0.000 | [+0.000, +0.000] |
| em Limítrofes | -0.003 | [-0.005, +0.000] |
| em Críticos antes do onset | +0.000 | [+0.000, +0.000] |
| Repetições dentro do evento requerido/viagem | -0.124 | [-0.147, -0.101] |
| Alertas com classe redundante/viagem | -0.086 | [-0.110, -0.062] |
| SAR (fração de alertas com >60% de quadros reutilizados nos últimos 12) | +0.003 | [+0.001, +0.005] |
| Fração de alertas cujo valor dominante é reutilizado | +0.068 | [+0.058, +0.078] |
| Execuções do detector/episódio (de 96) | -53.322 | [-53.869, -52.776] |
| Fração de quadros computados | -0.555 | [-0.561, -0.550] |
| Pedidos de recomputação/viagem | +0.509 | [+0.449, +0.569] |
| Execuções forçadas em quadros que o MHEG não teria computado/viagem (não é o acréscimo líquido total) | +0.301 | [+0.259, +0.342] |

### A2T − A2 — isola: relógio da guarda de A2 (por quadro vs. só quando consultada)

| Medida | Δ | IC 95% |
|---|---|---|
| Cobertura (todos os críticos) | +0.114 | [+0.101, +0.127] |
| Cobertura — abruptos | +0.128 | [+0.109, +0.146] |
| Cobertura — progressivos | +0.101 | [+0.083, +0.119] |
| Atraso entre detectados (s, média por cluster) | -0.193 | [-0.214, -0.173] |
| Carga: alertas/viagem | +0.615 | [+0.563, +0.667] |
| Alertas fora de eventos requeridos/viagem | +0.002 | [-0.001, +0.004] |
| em Normais | +0.000 | [+0.000, +0.000] |
| em Atenção | +0.000 | [+0.000, +0.000] |
| em Limítrofes | +0.002 | [-0.001, +0.004] |
| em Críticos antes do onset | +0.000 | [+0.000, +0.000] |
| Repetições dentro do evento requerido/viagem | +0.385 | [+0.344, +0.426] |
| Alertas com classe redundante/viagem | +0.288 | [+0.245, +0.332] |
| SAR (fração de alertas com >60% de quadros reutilizados nos últimos 12) | +0.003 | [+0.001, +0.006] |
| Fração de alertas cujo valor dominante é reutilizado | +0.009 | [+0.001, +0.016] |
| Execuções do detector/episódio (de 96) | +0.000 | [+0.000, +0.000] |
| Fração de quadros computados | +0.000 | [+0.000, +0.000] |
| Pedidos de recomputação/viagem | +0.000 | [+0.000, +0.000] |
| Execuções forçadas em quadros que o MHEG não teria computado/viagem (não é o acréscimo líquido total) | +0.000 | [+0.000, +0.000] |

### A1-G2 − REF-G2 — isola: seletividade em A1 com a guarda de A2 (só a computação difere)

| Medida | Δ | IC 95% |
|---|---|---|
| Cobertura (todos os críticos) | +0.000 | [+0.000, +0.000] |
| Cobertura — abruptos | +0.000 | [+0.000, +0.000] |
| Cobertura — progressivos | +0.000 | [+0.000, +0.000] |
| Atraso entre detectados (s, média por cluster) | +0.000 | [-0.000, +0.000] |
| Carga: alertas/viagem | +0.052 | [+0.037, +0.067] |
| Alertas fora de eventos requeridos/viagem | -0.002 | [-0.005, +0.000] |
| em Normais | +0.000 | [+0.000, +0.000] |
| em Atenção | +0.000 | [+0.000, +0.000] |
| em Limítrofes | -0.002 | [-0.005, +0.000] |
| em Críticos antes do onset | +0.000 | [+0.000, +0.000] |
| Repetições dentro do evento requerido/viagem | +0.054 | [+0.040, +0.069] |
| Alertas com classe redundante/viagem | +0.006 | [-0.006, +0.018] |
| SAR (fração de alertas com >60% de quadros reutilizados nos últimos 12) | +0.012 | [+0.008, +0.015] |
| Fração de alertas cujo valor dominante é reutilizado | +0.095 | [+0.084, +0.107] |
| Execuções do detector/episódio (de 96) | -53.348 | [-53.893, -52.804] |
| Fração de quadros computados | -0.556 | [-0.561, -0.550] |
| Pedidos de recomputação/viagem | +0.000 | [+0.000, +0.000] |
| Execuções forçadas em quadros que o MHEG não teria computado/viagem (não é o acréscimo líquido total) | +0.000 | [+0.000, +0.000] |

### A2T − A1-G2 — isola: escore de decisão: R_E/W=8 com OSSL vs. último p (mesma guarda, relógio e MHEG)

| Medida | Δ | IC 95% |
|---|---|---|
| Cobertura (todos os críticos) | +0.000 | [-0.000, +0.001] |
| Cobertura — abruptos | +0.000 | [+0.000, +0.000] |
| Cobertura — progressivos | +0.001 | [-0.001, +0.002] |
| Atraso entre detectados (s, média por cluster) | +0.080 | [+0.077, +0.082] |
| Carga: alertas/viagem | +0.358 | [+0.312, +0.405] |
| Alertas fora de eventos requeridos/viagem | -0.029 | [-0.051, -0.008] |
| em Normais | +0.000 | [+0.000, +0.000] |
| em Atenção | +0.000 | [+0.000, +0.000] |
| em Limítrofes | -0.029 | [-0.051, -0.008] |
| em Críticos antes do onset | +0.000 | [+0.000, +0.000] |
| Repetições dentro do evento requerido/viagem | +0.387 | [+0.344, +0.429] |
| Alertas com classe redundante/viagem | +0.555 | [+0.474, +0.636] |
| SAR (fração de alertas com >60% de quadros reutilizados nos últimos 12) | -0.006 | [-0.009, -0.003] |
| Fração de alertas cujo valor dominante é reutilizado | -0.019 | [-0.030, -0.008] |
| Execuções do detector/episódio (de 96) | +0.026 | [+0.021, +0.030] |
| Fração de quadros computados | +0.000 | [+0.000, +0.000] |
| Pedidos de recomputação/viagem | +0.509 | [+0.449, +0.569] |
| Execuções forçadas em quadros que o MHEG não teria computado/viagem (não é o acréscimo líquido total) | +0.301 | [+0.259, +0.342] |

### A2T-G1 − A1 — isola: escore de decisão com a guarda de A1 (mesma guarda, relógio e MHEG)

| Medida | Δ | IC 95% |
|---|---|---|
| Cobertura (todos os críticos) | +0.030 | [+0.022, +0.039] |
| Cobertura — abruptos | +0.038 | [+0.025, +0.050] |
| Cobertura — progressivos | +0.023 | [+0.009, +0.038] |
| Atraso entre detectados (s, média por cluster) | +0.136 | [+0.121, +0.150] |
| Carga: alertas/viagem | +0.072 | [+0.051, +0.094] |
| Alertas fora de eventos requeridos/viagem | -0.228 | [-0.263, -0.194] |
| em Normais | +0.000 | [+0.000, +0.000] |
| em Atenção | +0.000 | [+0.000, +0.000] |
| em Limítrofes | -0.228 | [-0.263, -0.194] |
| em Críticos antes do onset | +0.000 | [+0.000, +0.000] |
| Repetições dentro do evento requerido/viagem | +0.240 | [+0.212, +0.268] |
| Alertas com classe redundante/viagem | -0.240 | [-0.295, -0.185] |
| SAR (fração de alertas com >60% de quadros reutilizados nos últimos 12) | -0.008 | [-0.011, -0.004] |
| Fração de alertas cujo valor dominante é reutilizado | -0.026 | [-0.035, -0.016] |
| Execuções do detector/episódio (de 96) | +0.026 | [+0.021, +0.030] |
| Fração de quadros computados | +0.000 | [+0.000, +0.000] |
| Pedidos de recomputação/viagem | +0.509 | [+0.449, +0.569] |
| Execuções forçadas em quadros que o MHEG não teria computado/viagem (não é o acréscimo líquido total) | +0.301 | [+0.259, +0.342] |

### A1-G2 − A1 — isola: parâmetros da guarda: os de A2 vs. os de A1 (mesmo escore e MHEG)

| Medida | Δ | IC 95% |
|---|---|---|
| Cobertura (todos os críticos) | +0.120 | [+0.093, +0.146] |
| Cobertura — abruptos | +0.122 | [+0.090, +0.155] |
| Cobertura — progressivos | +0.117 | [+0.090, +0.143] |
| Atraso entre detectados (s, média por cluster) | +0.166 | [+0.148, +0.185] |
| Carga: alertas/viagem | -0.087 | [-0.132, -0.043] |
| Alertas fora de eventos requeridos/viagem | -0.408 | [-0.485, -0.331] |
| em Normais | +0.000 | [+0.000, +0.000] |
| em Atenção | +0.000 | [+0.000, +0.000] |
| em Limítrofes | -0.408 | [-0.485, -0.331] |
| em Críticos antes do onset | +0.000 | [+0.000, +0.000] |
| Repetições dentro do evento requerido/viagem | +0.082 | [+0.033, +0.131] |
| Alertas com classe redundante/viagem | -0.243 | [-0.309, -0.178] |
| SAR (fração de alertas com >60% de quadros reutilizados nos últimos 12) | -0.002 | [-0.006, +0.002] |
| Fração de alertas cujo valor dominante é reutilizado | +0.017 | [+0.005, +0.029] |
| Execuções do detector/episódio (de 96) | +0.000 | [+0.000, +0.000] |
| Fração de quadros computados | +0.000 | [+0.000, +0.000] |
| Pedidos de recomputação/viagem | +0.000 | [+0.000, +0.000] |
| Execuções forçadas em quadros que o MHEG não teria computado/viagem (não é o acréscimo líquido total) | +0.000 | [+0.000, +0.000] |

### A2 − A1 — isola: A2 vs. A1 congelados (difere em escore, limiares, A_max, relógio e computação)

| Medida | Δ | IC 95% |
|---|---|---|
| Cobertura (todos os críticos) | +0.006 | [-0.028, +0.040] |
| Cobertura — abruptos | -0.005 | [-0.044, +0.034] |
| Cobertura — progressivos | +0.017 | [-0.019, +0.052] |
| Atraso entre detectados (s, média por cluster) | +0.439 | [+0.416, +0.463] |
| Carga: alertas/viagem | -0.344 | [-0.389, -0.299] |
| Alertas fora de eventos requeridos/viagem | -0.439 | [-0.528, -0.350] |
| em Normais | +0.000 | [+0.000, +0.000] |
| em Atenção | +0.000 | [+0.000, +0.000] |
| em Limítrofes | -0.439 | [-0.528, -0.350] |
| em Críticos antes do onset | +0.000 | [+0.000, +0.000] |
| Repetições dentro do evento requerido/viagem | +0.083 | [+0.036, +0.131] |
| Alertas com classe redundante/viagem | +0.023 | [-0.066, +0.113] |
| SAR (fração de alertas com >60% de quadros reutilizados nos últimos 12) | -0.011 | [-0.015, -0.007] |
| Fração de alertas cujo valor dominante é reutilizado | -0.011 | [-0.023, +0.001] |
| Execuções do detector/episódio (de 96) | +0.026 | [+0.021, +0.030] |
| Fração de quadros computados | +0.000 | [+0.000, +0.000] |
| Pedidos de recomputação/viagem | +0.509 | [+0.449, +0.569] |
| Execuções forçadas em quadros que o MHEG não teria computado/viagem (não é o acréscimo líquido total) | +0.301 | [+0.259, +0.342] |

### A2 − REF — isola: A2 congelado vs. referência simples

| Medida | Δ | IC 95% |
|---|---|---|
| Cobertura (todos os críticos) | +0.003 | [-0.030, +0.037] |
| Cobertura — abruptos | -0.005 | [-0.044, +0.034] |
| Cobertura — progressivos | +0.012 | [-0.023, +0.046] |
| Atraso entre detectados (s, média por cluster) | +0.436 | [+0.412, +0.459] |
| Carga: alertas/viagem | -0.338 | [-0.382, -0.293] |
| Alertas fora de eventos requeridos/viagem | -0.450 | [-0.541, -0.359] |
| em Normais | +0.000 | [+0.000, +0.000] |
| em Atenção | +0.000 | [+0.000, +0.000] |
| em Limítrofes | -0.450 | [-0.541, -0.359] |
| em Críticos antes do onset | +0.000 | [+0.000, +0.000] |
| Repetições dentro do evento requerido/viagem | +0.106 | [+0.056, +0.155] |
| Alertas com classe redundante/viagem | -0.011 | [-0.101, +0.079] |
| SAR (fração de alertas com >60% de quadros reutilizados nos últimos 12) | +0.003 | [+0.001, +0.005] |
| Fração de alertas cujo valor dominante é reutilizado | +0.068 | [+0.058, +0.078] |
| Execuções do detector/episódio (de 96) | -53.322 | [-53.869, -52.776] |
| Fração de quadros computados | -0.555 | [-0.561, -0.550] |
| Pedidos de recomputação/viagem | +0.509 | [+0.449, +0.569] |
| Execuções forçadas em quadros que o MHEG não teria computado/viagem (não é o acréscimo líquido total) | +0.301 | [+0.259, +0.342] |

## Decomposição das perdas (críticos sem alerta no intervalo requerido; contagens agregadas)

Classificação sequencial: orçamento da viagem esgotado antes do onset → p_sim (oráculo) nunca atinge θon no intervalo → outro.

| Causa | REF | A1 | A2 | A2-all | A2T | REF-G2 | A1-G2 | A2T-G1 |
|---|---|---|---|---|---|---|---|---|
| total | 282 | 288 | 274 | 315 | 0 | 1 | 1 | 215 |
| orçamento esgotado antes do onset | 282 | 288 | 0 | 0 | 0 | 1 | 1 | 215 |
| outro (guarda ativa herdada, intervalo mínimo, escalonamento ou escore ≠ p_sim) | 0 | 0 | 274 | 315 | 0 | 0 | 0 | 0 |

## Alertas fora de eventos requeridos por receita (por 100 episódios; críticos: só antes do onset)

| Receita | REF | A1 | A2 | A2-all | A2T | REF-G2 | A1-G2 | A2T-G1 |
|---|---|---|---|---|---|---|---|---|
| A01 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| A02 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| A03 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| C01 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| C02 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| C03 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| C04 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| C05 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| C06 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| C07 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| C08 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| C09 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| C10 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| L01 | 23.60 | 23.22 | 0.00 | 0.00 | 0.00 | 1.00 | 1.00 | 8.74 |
| L02 | 5.52 | 5.52 | 0.00 | 0.00 | 0.00 | 0.51 | 0.51 | 1.93 |
| L03 | 38.05 | 36.83 | 0.49 | 0.85 | 0.73 | 3.90 | 3.54 | 20.98 |
| N01 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| N02 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| N03 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
