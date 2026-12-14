# corrections/ — candidata corrigida pós-v1.1.0

| Arquivo | Conteúdo |
|---|---|
| `CHANGELOG.md` | o que mudou, por quê, classificação e alcance |
| `IMPACT_REPORT.md` | impacto medido antes/depois, com alcance declarado |
| `RESULTS_BEFORE_AFTER.csv` | tabela commit × cenário × sementes × braço × métrica (antes, depois, delta, evidência) |
| `ERRATA_PROPOSAL.md` | proposta de errata (EV1) e verificação de que o artigo não muda |
| `RELEASE_NOTES_PROPOSAL.md` | proposta de notas de versão (não publicada) |
| `README_PUBLIC.diff`, `README_main_proposed.md` | proposta para o README do `main` (não aplicada) |
| `U90_NOTE.md` | significado correto do "U90" histórico |
| `CHANGED_FILES_VS_V1.1.0.txt` | arquivos congelados alterados, com hashes da v1.1.0 |
| `CANDIDATE_MANIFEST.sha256` | SHA-256 de todos os arquivos versionados da candidata |
| `RELEASE_MANIFEST_DIVERGENCE.txt` | entradas do `RELEASE_MANIFEST.sha256` (v1.1.0) que mudam nesta candidata |
| `scripts/` | reprodução (abaixo) |
| `runs/<nome>_<commit>/` | saídas das reanálises (nunca sobrescritas) |

## Reprodução

A partir da raiz da candidata (Python 3.12+, numpy; desenvolvido com 3.13.18 / numpy 2.5.3):

```
python -m pytest -q artifact/tests                                   # inclui test_refresh_age.py
python -I corrections/scripts/compare_a2.py original                 # E10, A2, holdout 3001-3020
python -I corrections/scripts/compare_a2.py peak                     # idem, gerador v7.1 (K1)
python -I corrections/scripts/compare_m_ev1.py --ev1-root <checkout de d8079fd> --set test
python -I corrections/scripts/compare_m_ev1.py --ev1-root <checkout de d8079fd> --set dev --grid-w4
python -I corrections/scripts/build_results_table.py
```

As reanálises usam conjuntos históricos públicos; não são testes novos. Nenhuma semente reservada ao EV2 (14001–16010) é usada aqui.
