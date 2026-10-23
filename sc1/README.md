# SC1 — simulador de comunicação de eventos sintéticos (experimental)

Contrato: `docs/SC1_SPEC.md`. Tabela das 19 receitas: `docs/SC1_RECIPES.md` (gerada).

    # a partir da raiz do repositório (Python >= 3.10, numpy, pytest, matplotlib)
    python -m pytest -q sc1/tests                       # 25 testes do contrato
    python -I sc1/diagnostics/recipe_table.py           # regenera a tabela das receitas
    python -I sc1/diagnostics/difficulty_and_traces.py 201,202   # amostra diagnóstica (dev)

Nenhum braço é executado nesta etapa, exceto no teste de vazamento de rótulos.
As sementes de teste e de robustez estão travadas em `sim/sc1.py` (`RESERVED_SEEDS`).
O gerador congelado não é alterado: SC1 usa uma instância isolada e substitui apenas
`curve_for_name` dessa instância.
