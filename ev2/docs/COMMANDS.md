# EV2 — Comandos reproduzíveis

Todos a partir da raiz do repositório, com Python 3.12+ e numpy (desenvolvido com Python 3.13.18, numpy 2.5.3). `-I` isola o interpretador.

| Etapa | Comando | Pré-condição / proteção |
|---|---|---|
| Testes rápidos | `python -m pytest -q ev2/tests -m "not slow"` | nenhuma semente gerada |
| Teste de integração | `python -m pytest -q ev2/tests -m slow` | gera só a semente de integração 14001 (retirada do desenvolvimento, P6; modo `integration`) |
| Reprodução EV1 (reanálise) | `python -I ev2/src/diagnose.py reproduce-ev1` | sementes históricas 12001–12010 (modo `reanalysis`) |
| Frequência e precisão | `python -I ev2/src/diagnose.py frequency` | só B0 e controles, sementes de desenvolvimento 14002–14011 |
| Validação do A-OSC-SC1 | `python -I ev2/src/diagnose.py aosc-validate` | só B0, sementes 14002–14011, nominal × estresse; verifica (i)–(iii) de `AOSC_SC1_SPEC.md` |
| Registro (marco 1) | commit de `ev2/docs/EV2_PROTOCOL.md`, `config/`, `src/`, `tests/` com `FREEZE_READINESS.json` atualizado | decisões de `PENDING_DECISIONS.md` |
| Busca (desenvolvimento) | `python -I ev2/src/run_dev.py --nproc 2` (lista: `--dry-run`) | só 14002–14011; retomável; recusa misturar versões de código |
| Seleção | `python -I ev2/src/select.py` | todas as unidades de desenvolvimento presentes |
| Combinação | `python -I ev2/src/run_dev.py --arms C` e `python -I ev2/src/select.py --check-combination` | ≥ 2 intervenções selecionadas |
| Calibração do controle aleatório | `python -I ev2/src/select.py --calibrate-random` (os braços RF_0–RF_5 já rodam na busca; escolhe a prob. de custo mais próximo de cada I4/I5 selecionado e registra o erro de pareamento em `selection.json`) | após a seleção |
| Reavaliação do tamanho amostral | `python -I ev2/tools/precision_after_selection.py` | depois da seleção; só relata (fora do hash de código) |
| Congelamento (marco 2) | `python -I ev2/src/freeze.py` | recusa enquanto algum item de prontidão for falso |
| Teste final nominal | `python -I ev2/src/run_final.py nominal` | recusa sem congelamento verificado ou com código alterado; `FINAL_LOCK`; retomada só de unidades faltantes com `--resume` |
| Estresse final | `python -I ev2/src/run_final.py stress` | recusa sem congelamento verificado e sem o papel do A-OSC-SC1 registrado (P1b, D7) |
| Análise | `python -I ev2/src/analyze.py` | recusa sem `FINAL_DONE_nominal` |
| Análise do estresse (descritiva) | `python -I ev2/src/analyze.py --stress` | recusa sem `FINAL_DONE_stress`; só Δ braço − B0, sem critérios |

Nesta entrega foram executados apenas os testes, a reprodução EV1 e o diagnóstico de frequência (ver `REPORT_2026-12-14.md`).
