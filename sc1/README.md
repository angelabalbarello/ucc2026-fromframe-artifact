# SC1 — simulador de comunicação de eventos sintéticos (experimental)

Trabalho experimental separado do artigo UCC: não altera o manuscrito, as tabelas nem os
resultados históricos. Contrato: `docs/SC1_SPEC.md`. Tabela das 19 receitas:
`docs/SC1_RECIPES.md` (gerada da sequência executada).

    # a partir da raiz do repositório (Python >= 3.10, numpy, pytest, matplotlib)
    python -m pytest -q sc1/tests                       # 30 testes do contrato
    python -I sc1/diagnostics/recipe_table.py           # regenera a tabela das receitas
    python -I sc1/diagnostics/difficulty_and_traces.py 201,202   # amostra diagnóstica (dev)
    python -I sc1/pilot/run_pilot_sc1.py 12001,12002,12003,12004,12005   # piloto (dev, ~5 min em 2 núcleos)
    python -I sc1/pilot/analyze_pilot_sc1.py            # resumo do piloto

Piloto: `pilot/SC1_PILOT_REPORT.md` (sem conclusão sobre os métodos).
As sementes de teste e de robustez estão travadas em `sim/sc1.py` (`RESERVED_SEEDS`).
O gerador congelado não é alterado: SC1 usa uma instância isolada e substitui nela
`curve_for_name` (curvas explícitas), `inject_critical_persistent_tail` (cauda com
parâmetros explícitos, mesmos sorteios) e envolve `generate_eye_gaze_series` só para
capturar a curva comportamental, sem consumir sorteios; a suavização causal é aplicada
pelo SC1.
