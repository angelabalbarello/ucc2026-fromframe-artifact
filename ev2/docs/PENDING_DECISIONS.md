# EV2 — Decisões pendentes antes do congelamento

| # | Decisão | Proposta / evidência | Bloqueia |
|---|---|---|---|
| P1 | Gerador A-OSC-SC1 | proposta em `AOSC_SC1_SPEC.md`; não implementado | estresse final |
| P2 | Tamanho amostral | ver `DEV_DIAGNOSTICS.md`: precisão estimada com B0 e controles em 10 sementes de desenvolvimento | teste nominal |
| P3 | B0 e o próprio orçamento | ver `DEV_DIAGNOSTICS.md` (limite superior da carga de B0 no desenvolvimento). Se B0 não cumprir B, decidir antes do registro: manter B0 histórico e relatar (recomendado pelo plano) ou mudar o desenho explicitamente | interpretação do critério de carga |
| P4 | Controle aleatório | grade de probabilidades registrada; calibração só após a seleção de I4/I5, em desenvolvimento | contraste "onde × quanto" |
| P5 | Sensibilidade por semente inteira | implementada (`stats.bootstrap_by_seed`); falta decidir se entra como critério ou só como relato | relatório final |
| P6 | Integração exploratória já feita | ver `EV2_DEVIATIONS.md` D1: uma semente de desenvolvimento (14001) rodou todos os braços uma vez durante a integração, antes do registro | decidir se 14001 continua no conjunto de desenvolvimento |
| P7 | Variante integralmente causal | extensão separada; não implementada | — |
| P8 | Revisão humana do protocolo | — | registro |
