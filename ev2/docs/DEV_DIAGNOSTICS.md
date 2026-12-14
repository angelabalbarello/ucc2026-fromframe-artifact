# EV2 — Diagnósticos antes do registro (14/12/2026)

Somente o que foi executado de fato. Saídas em `ev2/outputs/diagnostics/` (diretórios identificados pelo hash do código; nunca sobrescritos).

## 1. B0 reproduz o EV1 (reanálise, sementes históricas 12001–12010)

`diagnose.py reproduce-ev1` → `outputs/diagnostics/reproduce_ev1_c3d5f0ea42ef51f1/` (código do commit `f4a0188`).

| Verificação | Resultado |
|---|---|
| Episódios / alertas | 28.800 / 5.938 |
| B0 instrumentado vs `families.run_m` (alertas, `ev`, execuções, forçadas), alerta a alerta | **0 diferenças** |
| Executor EV1 vs `ev1/outputs/search/search_log.jsonl` (M108; alertas, detecções, soma de atrasos, SAR, valor dominante, execuções, pedidos) | **0 divergências**; hashes exógenos iguais |

Além disso, `corrections/runs/m_ev1_test_8a5172a/` (linha de correção) mostra que o modo histórico reproduz os registros de teste do EV1 (13001–13020) alerta a alerta para M124, M108, M092 e M068. Teste automatizado: `test_b0_instrumented_equals_ev1_runner_and_c_age_differs_on_dev_seed` (semente 14001).

Traço histórico A2/W8 (t=92), separado de M108: `test_historical_a2_w8_trace_t92_is_copy_dominated_but_not_sar12_stale` — top-3 bruto = cópias dos quadros 85–87 (DSR2=1); ρ12 = 5/12 ≤ 0,60 (fora da SAR12); R_E = 1; ρW = 0,375.

## 2. Frequência das métricas e benchmark (desenvolvimento EV2, 14001–14010)

`diagnose.py frequency` → `outputs/diagnostics/frequency_dev_8251813de8eaac80/` (commit `3935f10`). **Só B0 e dois controles; nenhum braço de intervenção.** 120 clusters (12 personas × 10 sementes).

| Métrica | B0 | C_age | B0 max_skip 2 |
|---|---|---|---|
| Alertas/viagem | 2,445 | 2,445 | 2,442 |
| Limite superior unilateral 95% da carga de B0 | **2,472 ≤ 2,5** (B0 cumpre o próprio orçamento) | | |
| Cobertura (abruptos / progressivos) | 0,983 (1,000 / 0,967) | 0,983 (1,000 / 0,966) | 0,982 (1,000 / 0,965) |
| TTA efetiva (s) | 1,985 | 1,993 | 1,999 |
| SAR12 | 0,0199 | 0,0121 | 0,0003 |
| DSR2 bruta (DSR1) | 0,0675 (0,140) | 0,0643 (0,139) | 0,0566 (0,134) |
| DSR2 com empate "mais recente primeiro" | 0,0825 | 0,0793 | 0,0780 |
| Fração de pico reutilizado (EV1) | 0,066 | 0,062 | 0,037 |
| Alertas com empate na fronteira do top-3 | 3,6% | 3,7% | 4,0% |
| Execuções/viagem | 510,0 | 510,3 | 680,2 |
| Pedidos de recomputação (regra histórica)/viagem | 0 | 0,397 | 0 |
| Viagens com A_max esgotado | 44,9% | 44,8% | 44,5% |
| Alertas fora de evento requerido/viagem | 0 | 0 | 0 |
| Alertas (total) | 5.869 | 5.867 | 5.861 |

Leituras:
- A base SC1 tem SAR12 ≈ 0,020 e DSR2 ≈ 0,067: os desfechos não são raros (≈ 120 e 400 alertas por 10 sementes). O dimensionamento não deve partir da SAR histórica A2 = 0,002.
- **C_age sozinho reduz SAR12 de 0,020 para 0,012** com +0,26 execução/viagem (+0,05%). O contraste I4 − C_age é necessário para separar o refresh dirigido da simples correção de idade.
- A regra de desempate muda a DSR2 em cerca de 1,5 ponto (0,0675 → 0,0825). Ela já está fixada (mais antigo primeiro); a sensibilidade deve ser relatada sempre.
- Quase metade das viagens esgota A_max: o regime é limitado pelo orçamento, e a perda de cobertura de B0 se concentra nos progressivos.

Benchmark (2 CPUs, Python 3.13): geração SC1 ≈ 9,6 s/semente; um braço M ≈ 3,9–4,3 s por semente. Busca completa em desenvolvimento (26 braços × 10 sementes, incluindo calibração do controle aleatório) ≈ **1.100 s de CPU** (~19 min). O orçamento computacional não restringe o desenho.

## 3. Precisão esperada e recomendação de tamanho

Erro-padrão bootstrap pareado (20.000 réplicas) dos contrastes de **controle** com B0, em 10 sementes, usado como aproximação da variabilidade dos contrastes de intervenção (que não foram medidos antes do registro). Efeito mínimo detectável (MDE) para limite unilateral 99% (Bonferroni) com poder 80%: (2,326 + 0,842)·EP, projetado por EP ∝ 1/√(sementes).

| Desfecho | Contraste de referência | EP (10 sementes) | MDE 20 sementes | MDE 40 | MDE 60 |
|---|---|---|---|---|---|
| SAR12 (B0 = 0,020) | C_age − B0 | 0,0012 | 0,0028 (14% de B0) | 0,0020 | 0,0016 |
| SAR12 | max_skip 2 − B0 | 0,0021 | 0,0046 (23%) | 0,0032 | 0,0027 |
| DSR2 bruta (B0 = 0,067) | C_age − B0 | 0,0010 | 0,0023 (3%) | 0,0016 | 0,0013 |
| DSR2 bruta | max_skip 2 − B0 | 0,0019 | 0,0043 (6%) | 0,0031 | 0,0025 |

**Recomendação (a decidir em P2, antes do registro):**
1. Manter **20 sementes** no teste nominal se a equipe aceitar como meta detectar reduções de SAR12 a partir de ≈ 0,005 (≈ 25% da base) e de DSR2 a partir de ≈ 0,005. Para efeitos menores, 40 sementes reduzem o MDE em ~30%; o custo computacional é desprezível (seção 2), mas novas sementes finais precisam ser acrescentadas ao registro antes de qualquer acesso.
2. Repetir esta estimativa com os contrastes reais das intervenções **depois** da busca em desenvolvimento e **antes** do congelamento; se o EP observado for maior que o dos controles, revisar o tamanho antes de abrir o teste.
3. Limites: EPs condicionados às 12 personas sintéticas; clusters de uma mesma semente compartilham a semente (relatar a sensibilidade por semente inteira, `stats.bootstrap_by_seed`); para diferenças pequenas o critério de não inferioridade de cobertura (−0,02) é folgado e não deve ser lido como equivalência.

## 4. O que ainda impede o congelamento

| Evidência que falta | Onde |
|---|---|
| Gerador A-OSC-SC1 implementado e validado em desenvolvimento | `AOSC_SC1_SPEC.md` (P1) |
| Decisão sobre o tamanho amostral com base nesta seção e nos contrastes reais | P2 |
| Decisão sobre a semente 14001 exposta na integração | P6 / `EV2_DEVIATIONS.md` D1 |
| Busca completa em desenvolvimento, seleção, combinação e calibração do controle aleatório — só depois do registro | `COMMANDS.md` |
| Revisão humana do protocolo | P8 |
