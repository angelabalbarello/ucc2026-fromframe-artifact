# EV2 — Resultados finais (14/12/2026)

Execução única, autorizada pela autora (D11), depois do congelamento (marco 2, commit `94a6dc8`, `FREEZE_MARK.json`; hash de código `24b6d028…`, o mesmo do desenvolvimento). O congelamento foi verificado antes e depois das campanhas (`freeze.verify()` sem divergências). Nenhuma unidade foi repetida ou retomada.

| Campanha | Sementes | Início | Duração |
|---|---|---|---|
| Nominal (confirmatória) | 15001–15020 | 14:27:43 | 19 min |
| Estresse A-OSC-SC1 (descritiva) | 16001–16010 | logo após | 10 min |

Saídas: `outputs/final/nominal_*.json`, `stress_*.json`, `analysis.json` (`analyze.py`), `analysis_stress.json` (`analyze.py --stress`), `tables.json` (`tools/final_tables.py`, só relato). Unidade: persona × semente (240 clusters no nominal, 120 no estresse); bootstrap pareado de clusters, 20.000 réplicas, RNG 20261214.

## 1. Teste confirmatório (nominal, H1–H5, Bonferroni)

Uma hipótese é confirmada quando o limite superior unilateral 99% de Δ(selecionada − B0) no desfecho primário fica abaixo de 0 **e** todos os critérios de segurança são cumpridos no teste.

| H | Configuração | Desfecho | B0 | Selecionada | Δ | LS99 de Δ | Critérios | **Resultado** |
|---|---|---|---|---|---|---|---|---|
| H1 | I1_0 (W_f = 12) | SAR12 | 0,0206 | 0,0000 | −0,0206 | −0,0175 | **carga reprovada** (LS95 2,507 > 2,5) | **não confirmada** |
| H2 | I2_2 (α = 1,0) | SAR12 | 0,0206 | 0,0160 | −0,0045 | −0,0018 | todos | **confirmada** |
| H3 | I3_0 (λ = 0,5) | DSR2 bruta | 0,0693 | 0,0330 | −0,0363 | −0,0321 | todos | **confirmada** |
| H4 | I4_0 (a = 2) | DSR2 bruta | 0,0693 | 0,0086 | −0,0608 | −0,0551 | todos | **confirmada** |
| H5 | I5_0 (max_skip 2) | SAR12 | 0,0206 | 0,0008 | −0,0198 | −0,0167 | todos | **confirmada** |

**H1 não confirmada.** O efeito sobre a SAR12 é grande e claro, mas a regra exige todos os critérios, e o I1 aumentou levemente a carga: 2,489 alertas/viagem contra 2,473 de B0, com limite superior de 2,507 acima do orçamento B = 2,5. B0 ficou perto do próprio limite no teste (LS95 de 2,490). O resultado não foi reinterpretado: pela regra registrada, H1 fica não confirmada. Na sensibilidade por semente inteira (P5, só relato), o limite da carga do I1 é 2,501, também acima de 2,5. Efeito colateral adicional: o I1 aumentou a DSR2 bruta (0,069 → 0,082).

Margens de segurança das quatro confirmadas no teste (pior caso): limite inferior de Δcobertura −0,0027 (progressivos, I5; margem −0,02); limite superior de ΔTTA +0,036 s (margem +1,0 s); nenhum alerta fora de evento requerido; custo até +0,66% de execuções (I4; margem +10%).

**Sensibilidade por semente inteira (P5, relatada, não é critério):** as cinco conclusões sobre o desfecho primário se mantêm (todos os LS99 < 0).

**Leituras obrigatórias** (registradas no desenvolvimento, `DEV_RESULTS.md`): I1 zera a SAR12 por construção; I2 com α = 1 zera a DSR2 por construção (0,0000 também no teste); em I5, q não é identificável e o parâmetro efetivo é max_skip_risco = 2.

## 2. Contrastes secundários (nominal)

| Contraste | Desfecho | Δ | IC95 | Leitura |
|---|---|---|---|---|
| I4 − aleatório pareado (RF_1) | DSR2 bruta | −0,0602 | −0,0650 a −0,0555 | mesmo custo (Δ execuções +0,16/viagem, IC inclui 0); o ganho vem de **onde** se computa |
| I5 − aleatório pareado (RF_0) | SAR12 | −0,0194 | −0,0221 a −0,0168 | idem (Δ execuções +0,29/viagem) |
| I4 − C_age | DSR2 bruta | −0,0592 | — | todos os critérios cumpridos: o ganho de I4 não é só a correção da idade |
| C − B0 | todos os desfechos | — | — | combinação admissível nas cinco hipóteses: SAR12 0,0000, DSR2 0,0044, 2,34 alertas/viagem, cobertura 0,984, +0,78% execuções |

As forças aleatórias pareadas quase não mudam nada em relação a B0 (SAR12 0,0200–0,0201; DSR2 0,0688–0,0690). B0 com max_skip 2 uniforme tem as mesmas métricas de alerta do I5 (SAR12 0,0003 contra 0,0008), mas com 680,5 execuções/viagem contra 512,0.

## 3. Estresse A-OSC-SC1 (descritivo, sem critérios; P1b)

Δ(braço − B0) no mesmo cenário; entre parênteses, o limite inferior unilateral 95%.

| Braço | Δcobertura | Δcobertura progressivos | Δfora de evento/viagem | ΔSAR12 | ΔDSR2 bruta | Δalertas/viagem |
|---|---|---|---|---|---|---|
| I1_0 | +0,0002 (−0,0010) | +0,0004 (−0,0021) | +0,0008 | −0,0153 | **+0,0151** | +0,0142 |
| I2_2 | +0,0038 (+0,0023) | +0,0067 (+0,0042) | +0,0013 | −0,0061 | −0,0506 | −0,0237 |
| I3_0 | +0,0013 (−0,0010) | +0,0017 (−0,0025) | +0,0029 | −0,0076 | −0,0268 | −0,0433 |
| I4_0 | +0,0038 (+0,0019) | +0,0067 (+0,0029) | +0,0021 | −0,0144 | −0,0397 | −0,0258 |
| I5_0 | −0,0008 (−0,0023) | −0,0021 (−0,0050) | 0,0000 | −0,0145 | −0,0052 | +0,0021 |
| C | +0,0088 (+0,0062) | +0,0154 (+0,0112) | −0,0042 | −0,0153 | −0,0438 | −0,0908 |

**Nenhum braço recebeu a marca de perda de cobertura além da margem** (todos os limites inferiores acima de −0,02). Sob estresse, B0 tem cobertura de 0,962, 0,060 alerta fora de evento por viagem e carga com LS95 de 2,512 (acima de B; o estresse não tem critério de carga). As reduções de reúso persistem no estresse, mas com efeitos menores, porque a base tem menos cópias nesse cenário (SAR12 0,015, DSR2 0,051).

## 4. Limites

1. Ambiente sintético (SC1), 12 personas: a inferência é condicionada a elas.
2. As cinco intervenções foram escolhidas no desenvolvimento, nas sementes 14002–14011; o teste avalia só as escolhidas.
3. Cópia não é alerta errado: SAR12 e DSR2 medem dependência de valores não recalculados, não erro.
4. I1 e I2 têm efeitos por construção sobre as métricas de reúso; o que mostram de substantivo é o comportamento das margens de segurança (e, para I1, o aumento de carga que reprovou H1).
5. O estresse falhou no seu critério de validação original (iii) e foi reclassificado como descritivo antes de qualquer intervenção rodar nele (D6–D7).
