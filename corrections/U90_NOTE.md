# Nota sobre o nome "U90"

No E9/E10/EV1, "U90" é calculado como **média + 1,645 · EP** entre clusters (`artifact/experiments/e10_eaml/metrics.py`, `Z_ONE_SIDED = 1.645`; `ev1/src/metrics.py`, `Z90 = 1.645`). Sob aproximação normal, 1,645 é o quantil 95% da normal padrão: o valor é um **limite superior unilateral de 95%** (equivalente ao limite superior de um intervalo bilateral de 90%, daí o nome histórico). O limite unilateral de 90% usaria 1,282.

- Os números publicados não mudam: o fator sempre foi 1,645, e os critérios foram aplicados com ele.
- Campos e funções históricos mantêm o nome `u90` por compatibilidade com saídas congeladas.
- Interfaces novas (EV2) usam "limite superior unilateral 95%" e não usam "U90".
