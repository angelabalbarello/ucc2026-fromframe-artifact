# EV2 — Desvios e ocorrências

Registro cronológico. Cada item indica o momento em relação ao acesso a dados de desenvolvimento e ao teste final (nunca acessado).

| # | Data | Ocorrência | Efeito | Tratamento |
|---|---|---|---|---|
| D1 | 14/12/2026 | Durante a integração, antes do registro, a semente de desenvolvimento **14001** foi gerada e todos os braços (B0, C_age, um ponto de cada I1–I5, controles) rodaram uma vez para verificar execução e tempos. Os números foram exibidos na sessão de trabalho. | Exposição parcial de uma das 10 sementes de desenvolvimento antes do registro da regra de seleção. As regras de seleção, margens e grades já estavam fixadas no plano revisado de 14/12, e nada foi ajustado em função desses números. | Registrado como P6. Opções: manter 14001 (o desenvolvimento não é confirmatório e as regras não mudaram) ou substituí-la por uma semente nova verificada no registro. |
| D2 | 14/12/2026 | `metrics.py` do EV2 foi renomeado para `evmetrics.py` por conflito de nome com `ev1/src/metrics.py` no `sys.path`. | Nenhum efeito em decisões. | — |
| D3 | 14/12/2026 | Diferença em relação ao plano: o max_skip=2 do controle "B0 max_skip uniforme" e do I5 é aplicado **só ao MHEG**; a política da EAML/OSSL mantém max_skip=8 (que só afeta o rótulo "unsafe" da OSSL, inalcançável com max_skip menor). | Torna a intervenção uma mudança apenas de agendamento, como o plano descreve. | Declarado no protocolo. |
