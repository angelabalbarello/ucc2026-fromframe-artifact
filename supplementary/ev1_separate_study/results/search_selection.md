# EV1 — seleção nas sementes de desenvolvimento 12001–12010

Regra pré-registrada: viável ⇔ U90(alertas/viagem) ≤ B e SAR ≤ 0.05; maior cobertura (margem 0.01); menor atraso (margem 0.05 s); menos alertas fora de eventos requeridos; menos execuções; menor cfg_id.

CPU da busca por família (s): F 1001, M 8340, S 970

| Família | B | Configs | Orçamento ok | SAR ok | Viáveis | Selecionada | Cobertura | Atraso (s) | Alertas/viagem (U90) | Fora de req./viagem | Execuções/ep. |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S | 2.00 | 144 | 40 | 144 | 40 | S125 | 0.923 | 1.729 | 1.983 (1.992) | 0.000 | 42.6 |
| S | 2.25 | 144 | 48 | 144 | 48 | S125 | 0.923 | 1.729 | 1.983 (1.992) | 0.000 | 42.6 |
| S | 2.50 | 144 | 64 | 144 | 64 | S117 | 1.000 | 1.691 | 2.449 (2.481) | 0.003 | 42.6 |
| S | 2.75 | 144 | 78 | 144 | 78 | S092 | 1.000 | 1.626 | 2.672 (2.713) | 0.031 | 42.6 |
| S | 3.00 | 144 | 112 | 144 | 112 | S068 | 0.994 | 1.546 | 2.867 (2.921) | 0.150 | 42.6 |
| F | 2.00 | 144 | 40 | 144 | 40 | F124 | 0.921 | 1.718 | 1.983 (1.992) | 0.000 | 42.6 |
| F | 2.25 | 144 | 48 | 144 | 48 | F124 | 0.921 | 1.718 | 1.983 (1.992) | 0.000 | 42.6 |
| F | 2.50 | 144 | 66 | 144 | 66 | F116 | 1.000 | 1.693 | 2.401 (2.430) | 0.003 | 42.6 |
| F | 2.75 | 144 | 76 | 144 | 76 | F093 | 1.000 | 1.626 | 2.612 (2.652) | 0.031 | 42.6 |
| F | 3.00 | 144 | 112 | 144 | 112 | F068 | 0.996 | 1.549 | 2.740 (2.790) | 0.143 | 42.6 |
| M | 2.00 | 144 | 48 | 144 | 48 | M124 | 0.874 | 1.812 | 1.969 (1.985) | 0.000 | 42.6 |
| M | 2.25 | 144 | 48 | 144 | 48 | M124 | 0.874 | 1.812 | 1.969 (1.985) | 0.000 | 42.6 |
| M | 2.50 | 144 | 54 | 144 | 54 | M108 | 0.983 | 1.747 | 2.474 (2.500) | 0.000 | 42.6 |
| M | 2.75 | 144 | 68 | 144 | 68 | M092 | 1.000 | 1.705 | 2.712 (2.747) | 0.003 | 42.6 |
| M | 3.00 | 144 | 106 | 144 | 106 | M068 | 0.998 | 1.637 | 2.838 (2.885) | 0.052 | 42.6 |

Configurações selecionadas:

- S@2.00: S125 — amax=2, endp=1, esc=0.2, gap=2, theta_on=0.75
- S@2.25: S125 — amax=2, endp=1, esc=0.2, gap=2, theta_on=0.75
- S@2.50: S117 — amax=4, endp=1, esc=0.2, gap=2, theta_on=0.7
- S@2.75: S092 — amax=4, endp=1, esc=0.1, gap=2, theta_on=0.65
- S@3.00: S068 — amax=4, endp=1, esc=0.1, gap=2, theta_on=0.6
- F@2.00: F124 — amax=2, endp=1, esc=0.1, gap=2, rho_max=0.45, theta_on=0.75
- F@2.25: F124 — amax=2, endp=1, esc=0.1, gap=2, rho_max=0.45, theta_on=0.75
- F@2.50: F116 — amax=4, endp=1, esc=0.1, gap=2, rho_max=0.45, theta_on=0.7
- F@2.75: F093 — amax=4, endp=1, esc=0.1, gap=2, rho_max=0.6, theta_on=0.65
- F@3.00: F068 — amax=4, endp=1, esc=0.1, gap=2, rho_max=0.45, theta_on=0.6
- M@2.00: M124 — W=4, amax=2, endp=1, esc=0.1, gap=2, theta_on=0.75
- M@2.25: M124 — W=4, amax=2, endp=1, esc=0.1, gap=2, theta_on=0.75
- M@2.50: M108 — W=4, amax=3, endp=1, esc=0.1, gap=2, theta_on=0.7
- M@2.75: M092 — W=4, amax=4, endp=1, esc=0.1, gap=2, theta_on=0.65
- M@3.00: M068 — W=4, amax=4, endp=1, esc=0.1, gap=2, theta_on=0.6
