# EV2 — Esquema de registros

## Registro por episódio (`arms.run_m`)

Campos compatíveis com o EV1 (`families._rec`): `persona, trip, slot, recipe, cat, progressive, requires, onset, match_start, match_end, alerts[t], ev[(redundante, valor_dominante_reutilizado, idade_dominante, rho12)], computed, forced, forced_not_otherwise`.

Campo `ev2`:

| Campo | Significado |
|---|---|
| `audit[]` | um item por alerta entregue (abaixo) |
| `holds{motivo: n}` | quadros retidos por motivo: `stale_evidence` (recomputação forçada histórica), `i4_copy_dominance`, `evidence_quality`, `low_confidence`, `event_guard` |
| `hist_force_requests` | pedidos de recomputação pela regra histórica (C_age reativa) |
| `i4_requests`, `i4_served`, `i4_unserved_boundary`, `i4_holds`, `i4_renew_skipped` | contadores I4 |
| `random_requests` | forças do controle aleatório |
| `risk_skip_frames` | quadros com max_skip reduzido (I5) |
| `guard_alerts_trip` | alertas acumulados na viagem ao fim do episódio |

## Item de auditoria por alerta (`arms.audit_alert`)

| Campo | Significado |
|---|---|
| `t`, `n_win`, `short_window` | instante; itens na janela; janela < 3 |
| `rho12`, `rhoW` | fração de reúso nos últimos até 12 quadros do episódio; na janela W |
| `top3_raw[(t_item, t_origem, cópia, p)]` | ranking bruto: valor decrescente, empate pelo item mais antigo |
| `top3_eff[(t_item, t_origem, cópia)]` | ranking efetivo (I3); igual ao bruto nos demais braços |
| `dsr2_raw`, `dsr1_raw`, `dsr2_eff`, `dsr1_eff` | ≥2 / ≥1 cópia no top-min(3,n) bruto / efetivo |
| `dsr2_raw_newest` | sensibilidade com empate pelo item mais recente |
| `tie_top3` | o 3º e o 4º valores brutos empatam |
| `n_sources_top3` | origens distintas no top-3 bruto |
| `dom_copy`, `dom_src_age` | o item dominante é cópia; idade da sua origem |
| `ages_src_top3`, `ages_item_top3` | idades da origem (t − t_origem) e do item (t − t_item) |
| `first_in_episode`, `redundant` | primeiro alerta do episódio; redundância de classe |

Idade desde a última execução = `elapsed_since_compute` do OSS do quadro (0 num quadro computado). Uma recomputação não transforma cópias antigas da janela em evidência nova.

## Contadores por cluster (`evmetrics.COUNTERS`)

Somas por persona × semente (contagens de episódios, detecções, somas de atraso e TTA, alertas por categoria, alertas SAR12/DSR, empates, janelas curtas, execuções, pedidos, retenções, viagens com A_max esgotado). Toda estatística é razão de duas somas (`evmetrics.RATIOS`).

## Linha de log de desenvolvimento (`outputs/dev/dev_log.jsonl`)

`arm, seed, arm_hash, code_hash, generator_hash, exogenous_hash, runtime_s, clusters[]`. Uma linha por (braço, semente); unidades com hashes diferentes não são misturadas.
