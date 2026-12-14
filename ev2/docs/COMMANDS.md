# EV2 — Comandos reproduzíveis

Todos a partir da raiz do repositório, com Python 3.12+ e numpy (desenvolvido com Python 3.13.18, numpy 2.5.3). `-I` isola o interpretador.

| Etapa | Comando | Pré-condição / proteção |
|---|---|---|
| Testes rápidos | `python -m pytest -q ev2/tests -m "not slow"` | nenhuma semente gerada |
| Teste de integração | `python -m pytest -q ev2/tests -m slow` | gera só a semente de desenvolvimento 14001 |
| Reprodução EV1 (reanálise) | `python -I ev2/src/diagnose.py reproduce-ev1` | sementes históricas 12001–12010 (modo `reanalysis`) |
| Frequência e precisão | `python -I ev2/src/diagnose.py frequency` | só B0 e controles, sementes 14001–14010 |
| Registro (marco 1) | commit de `ev2/docs/EV2_PROTOCOL.md`, `config/`, `src/`, `tests/` com `FREEZE_READINESS.json` atualizado | decisões de `PENDING_DECISIONS.md` |
| Busca (desenvolvimento) | `python -I ev2/src/run_dev.py --nproc 2` (lista: `--dry-run`) | só 14001–14010; retomável; recusa misturar versões de código |
| Seleção | `python -I ev2/src/select.py` | todas as unidades de desenvolvimento presentes |
| Combinação | `python -I ev2/src/run_dev.py --arms C` e `python -I ev2/src/select.py --check-combination` | ≥ 2 intervenções selecionadas |
| Calibração do controle aleatório | `python -I ev2/src/run_dev.py --arms RF_0,RF_1,RF_2,RF_3,RF_4,RF_5` (escolher a prob. de custo mais próximo ao candidato; registrar erro de pareamento) | após a seleção |
| Congelamento (marco 2) | `python -I ev2/src/freeze.py` | recusa enquanto algum item de prontidão for falso |
| Teste final nominal | `python -I ev2/src/run_final.py nominal` | recusa sem congelamento verificado ou com código alterado; `FINAL_LOCK`; retomada só de unidades faltantes com `--resume` |
| Estresse final | `python -I ev2/src/run_final.py stress` | recusa até o A-OSC-SC1 existir e ser congelado |
| Análise | `python -I ev2/src/analyze.py` | recusa sem `FINAL_DONE_nominal` |

Nesta entrega foram executados apenas os testes, a reprodução EV1 e o diagnóstico de frequência (ver `REPORT_2026-12-14.md`).
