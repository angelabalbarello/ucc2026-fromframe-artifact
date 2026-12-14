# Relatório de impacto — correção da idade do refresh (candidata pós-v1.1.0)

Data: 14/12/2026. Candidata: branch `codex/artifact-corrections`, commit da correção `8a5172a` (base `88f577e` = tag `v1.1.0`). Todas as reanálises usam o runtime da candidata e mudam **apenas** `EdgePolicy.refresh_age_mode`: "antes" = `window_truncated` (comportamento da v1.1.0), "depois" = `since_last_compute`. Em cada caso, o lado "antes" foi conferido contra as saídas congeladas históricas. Tabela completa: `RESULTS_BEFORE_AFTER.csv`.

## 1. Resumo

| Escopo reexecutado | Sementes | Antes = histórico congelado? | Efeito da correção |
|---|---|---|---|
| E10, A2 (W=8), cenário original (artigo, Tabs. IV–V) | 3001–3020 (holdout público) | sim, 240/240 clusters idênticos a `results_holdout.csv` | **nenhum**: 0 episódios alterados |
| E10, A2 (W=8), cenário de pico corrigido (K1, gerador v7.1) | 3001–3020 | sim, 240/240 clusters idênticos a `raw_k1_holdout.json` (A2_frozen) | **nenhum**: 0 episódios alterados |
| EV1, M124/M108/M092/M068 (todas W=4), teste | 13001–13020 (teste publicado; reanálise rotulada) | sim, alertas idênticos aos registros congelados (0 divergências) | SAR e pedidos mudam; cobertura, atraso e carga praticamente não (seção 2) |
| EV1, 72 configurações M com W=4, desenvolvimento | 12001–12010 | sim, clusters idênticos a `search_log.jsonl` | ver seção 3 |

**Não reexecutado:** A-OSC do E10 (5001–5010), sensibilidade (7001–7010), EGS reotimizado (6001–6010), desenvolvimento E10 (201–205) e as análises pós-hoc A3/A4/A5. Para elas, a conclusão de impacto nulo vem só do argumento e dos testes abaixo, não de reexecução: todas usam W ≥ 6 > `max_skip_safe` (inclusive a variante "idade 6" com W=8), caso em que os dois modos são idênticos.

## 2. Por que A2 não muda e M com W=4 muda

O primeiro quadro de cada episódio é computado (entropia inicial 1,0 ≥ τH = 0,60). Por isso a idade na janela é igual à idade real enquanto esta for menor que W, e vale W quando não há computação na janela. O predicado `idade > max_skip_safe` só difere quando W ≤ `max_skip_safe` = 4. Testes: `artifact/tests/test_refresh_age.py` (identidade para W = 5, 6, 8, 10, 12 em 200 sequências aleatórias cada; diferença existe para W = 4; fronteiras idade = 4 e 5; fração de reúso exatamente 0,60; atendimento em t+1 com MHEG real).

EV1, teste (13001–13020), antes → depois, configurações fixas:

| Configuração | Cobertura | Atraso (s) | Carga (limite unilateral 95%) | SAR | Pedidos/viagem | Execuções forçadas que o MHEG não faria/viagem | Execuções/episódio | Episódios com alertas alterados |
|---|---|---|---|---|---|---|---|---|
| M108 | 0,983 → 0,983 | 1,745 → 1,745 | 2,484 → 2,484 | 0,021 → 0,013 | 0 → 0,423 | 0 → 0,241 | 42,594 → 42,615 | 244 de 57.600 |
| M124 | 0,871 → 0,872 | 1,805 → 1,804 | 1,981 → 1,981 | 0,012 → 0,008 | 0 → 0,423 | 0 → 0,241 | 42,594 → 42,615 | 124 |
| M092 | 1,000 → 1,000 | 1,701 → 1,701 | 2,725 → 2,725 | 0,025 → 0,015 | 0 → 0,423 | 0 → 0,241 | 42,594 → 42,615 | 288 |
| M068 | 0,999 → 0,999 | 1,634 → 1,634 | 2,851 → 2,850 | 0,023 → 0,014 | 0 → 0,423 | 0 → 0,241 | 42,594 → 42,615 | 285 |

Contrastes pareados de M108 (depois − antes, 240 clusters, IC 95%): cobertura 0,000 [−0,0004; 0,0004]; atraso −0,0001 s [−0,0007; 0,0005]; carga −0,0006 [−0,0027; 0,0014]; execuções/episódio +0,022 [+0,020; +0,024] (+0,05%).

Leitura: a correção reativa um mecanismo que o protocolo EV1 descrevia como parte da família M. Nas configurações selecionadas, ela reduz a SAR em cerca de 40% com custo de +0,05% em execuções, sem mudança detectável de cobertura, atraso ou carga. Os vereditos de teste do EV1 (carga ≤ B e SAR ≤ 0,05) não mudam.

## 3. Seleção contrafactual do EV1 (desenvolvimento)

Reanálise em desenvolvimento (12001–12010): as 72 configurações M com W=4 nos dois modos; as 72 com W=8 vêm do `search_log.jsonl` histórico (inalteradas, W > 4). O modo histórico reproduz o `search_log` cluster a cluster (0 divergências). Aplicando a regra de seleção pré-registrada do EV1 (`ev1/src/select_configs.select`) a cada B da sensibilidade:

| B | Selecionada no EV1 | Antes (reexecução) | Depois (corrigida) | Viáveis antes → depois |
|---|---|---|---|---|
| 2,00 | M124 | M124 | M124 | 48 → 48 |
| 2,25 | M124 | M124 | M124 | 48 → 48 |
| 2,50 | M108 | M108 | M108 | 54 → 54 |
| 2,75 | M092 | M092 | M092 | 68 → 68 |
| 3,00 | M068 | M068 | M068 | 106 → 106 |

**A seleção do EV1 não depende do defeito**: com a correção, a mesma configuração seria escolhida em todos os orçamentos. M108 no desenvolvimento, antes → depois: cobertura 0,983 → 0,983; atraso 1,747 → 1,746 s; carga 2,474 (limite 2,500) → 2,471 (2,497); SAR 0,026 → 0,017; pedidos 0 → 0,45/viagem. Fonte: `runs/m_ev1_dev_gridw4_8a5172a/`, `runs/ev1_m_reselection_8a5172a/`. Isto é uma seleção contrafactual, não uma nova seleção do EV1.

## 4. Afirmações publicadas afetadas

| Documento | Afirmação | Situação |
|---|---|---|
| Artigo UCC 2026 (todas as tabelas e frases com A2/A3/A4/A5) | — | **não afetadas** (W=8; reexecução do holdout original e de pico sem nenhuma mudança) |
| Artigo, §VI, parágrafo do EV1 | cobertura 0,999/0,999/0,983; atraso de M +0,06 s; M sem alertas limítrofes; "simpler safeguards were competitive"; sem superioridade geral | inalteradas: configurações fixas (seção 2) e seleção contrafactual idêntica (seção 3) |
| EV1 (relatórios e `supplementary/ev1_separate_study/`) | M108: "pedidos de recomputação/viagem 0"; SAR 0,021; descrição de M com "recomputação forçada" | corretas como registro do executado; o mecanismo estava inativo por defeito. Proposta de errata em `ERRATA_PROPOSAL.md`; adendo em `supplementary/ev1_separate_study/ADDENDUM_2026-12-14.md` |
| `docs/RESULTS_MATRIX.md` (A4: 0,71 pedido não atendido/viagem) | contador do braço A4 | não afetado (W=8) e já é contador por braço |
