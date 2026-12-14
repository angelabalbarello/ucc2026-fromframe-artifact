# Correções — candidata pós-v1.1.0 (branch `codex/artifact-corrections`, base `88f577e`)

**Estado:** candidata local, revisável. Não publicada, sem tag e sem DOI. A tag `v1.1.0` (→ `88f577e`) continua sendo a versão que corresponde ao artigo publicado e não foi movida.

## Mudança de comportamento (runtime)

| Item | Antes (v1.1.0) | Depois (candidata) | Classificação |
|---|---|---|---|
| Idade usada no pedido de recomputação forçada da EAML | `EpisodicBuffer.last_compute_age()`, limitada a len(janela) ≤ W | idade real desde a última computação do episódio (`OSS_t.elapsed_since_compute`; 0 num quadro computado), selecionável por `EdgePolicy.refresh_age_mode` | **correção de defeito latente**, que só se manifesta quando W ≤ `max_skip_safe` (ver abaixo) |

Arquivos: `artifact/edge_runtime/eaml.py`, `artifact/edge_runtime/policy_state.py` (commit `8a5172a`). Modo padrão da candidata: `"since_last_compute"`; o comportamento da v1.1.0 continua disponível com `refresh_age_mode="window_truncated"`. `AlertDecision` ganha `refresh_age` e `refresh_age_mode`; `last_compute_age` continua registrando a idade na janela, como antes.

**Por que é defeito, e não só mudança de semântica.** A intenção documentada é a idade real da última computação:
- artigo publicado, §III (E3): "if the newest computation is also older than four frames, the EAML requests a refresh";
- `eaml.py` (docstring do módulo): `last_compute_age > max_skip_safe`; `policy_state.py`: `max_skip_safe` = "idade máxima da última computação";
- protocolo EV1, §3: a família M inclui "recomputação forçada" entre suas diferenças necessárias.

A implementação limitava a idade a W. Como o primeiro quadro de cada episódio é sempre computado (entropia inicial 1,0 ≥ τH), a idade na janela é exata enquanto for menor que W e vale W quando não há computação na janela. Logo, o predicado `idade > max_skip_safe` só difere da intenção quando **W ≤ max_skip_safe**: nesse caso, a idade truncada nunca passa de 4 e o pedido de recomputação é inalcançável. O docstring de `last_compute_age` ("W se não houver") documenta o limite do método, não a intenção do predicado.

**Alcance:** com `max_skip_safe = 4`, a diferença existe só para W ≤ 4.
- Configurações do artigo: A2 (W=8) e todas as variantes publicadas (W 6, 8, 10, 12; idade 2 e 6 com W=8; A3/A4/A5 com W=8) têm W > 4. Identidade provada pelo argumento acima, testada em `artifact/tests/test_refresh_age.py` e **reexecutada** no holdout 3001–3020 (cenário original e de pico): 0 episódios alterados.
- EV1, família M: 72 das 144 configurações têm W=4, incluindo todas as selecionadas (M124, M108, M092, M068). Nelas o comportamento muda (ver `IMPACT_REPORT.md`).

## Correções de documentação (sem mudança de comportamento)

- `supplementary/ev1_separate_study/ADDENDUM_2026-12-14.md` (novo; os relatórios históricos não foram reescritos): recomputação forçada inalcançável nas configurações M com W=4; reanálise com a correção; nome "U90"; escopo da causalidade do SC1; estado de publicação.
- `CHANGELOG.md` (raiz): nova seção para esta candidata; a seção v1.1.0 permanece como foi escrita, com nota de que a v1.1.0 foi publicada em 07/12/2026.
- `corrections/U90_NOTE.md`: "U90" = média + 1,645·EP = limite superior **unilateral 95%** (aprox. normal). Campos e funções históricos mantêm o nome `u90` por compatibilidade; o fator 1,645 não foi trocado.

## Integridade

- `artifact/MANIFEST.sha256` (v1.1.0) **não foi regenerado**. Os dois arquivos alterados estão listados em `CHANGED_FILES_VS_V1.1.0.txt` com os hashes da v1.1.0; `test_integrity.py` verifica todos os demais e afirma explicitamente que esses dois divergem.
- Saídas congeladas (`artifact/experiments/*/outputs*`) inalteradas. Reanálises em `corrections/runs/<nome>_<commit>/`.
- Manifesto da candidata: `corrections/CANDIDATE_MANIFEST.sha256`.

## Fora do escopo desta candidata

Causalização integral do gerador (olhar e faixa ainda com suavização centrada no SC1) e reotimização da guarda: extensões separadas, não misturadas com a correção de idade.
