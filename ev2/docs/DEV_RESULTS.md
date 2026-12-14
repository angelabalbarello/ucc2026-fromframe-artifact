# EV2 — Resultados de desenvolvimento (14/12/2026)

Sementes de desenvolvimento 14002–14011 (10 sementes × 12 personas × 20 viagens). Busca feita **depois** do registro (marco 1, commit `b4bc730`) com o código `8d990f1` (hash `24b6d02856351ad6…`). Nenhuma semente final foi gerada. Isto é desenvolvimento: os números abaixo escolhem configurações e **não** são o resultado confirmatório.

Saídas: `outputs/dev/dev_log.jsonl` (260 unidades + 10 da combinação), `outputs/dev/selection.json` / `.md`, `outputs/dev/precision_24b6d02856351ad6/result.json`.

## 1. Seleção (critérios do protocolo §5, todos contra B0)

As 14 configurações passaram em todos os critérios. A escolha é o menor desfecho primário entre as admissíveis.

| Hipótese | Selecionada | Desfecho | B0 | Selecionada | Δ | Execuções/viagem (B0 = 510,0) |
|---|---|---|---|---|---|---|
| H1 | I1_0 (W_f = 12) | SAR12 | 0,0203 | 0,0000 | −0,0203 | 510,0 |
| H2 | I2_2 (α = 1,0) | SAR12 | 0,0203 | 0,0128 | −0,0075 | 510,0 |
| H3 | I3_0 (λ = 0,5) | DSR2 bruta | 0,0672 | 0,0323 | −0,0349 | 510,0 |
| H4 | I4_0 (a = 2) | DSR2 bruta | 0,0672 | 0,0089 | −0,0583 | 513,2 (+0,6%) |
| H5 | I5_0 (max_skip 2, q = 0,55) | SAR12 | 0,0203 | 0,0003 | −0,0200 | 511,7 (+0,3%) |

Margens de segurança das selecionadas (pior caso entre elas): limite inferior de Δcobertura −0,0054 (progressivos, I5_0; margem −0,02); limite superior de ΔTTA +0,072 s (margem +1,0 s); carga até 2,481 (B = 2,5); nenhum alerta fora de evento requerido; custo até 1,0066 (margem 1,10).

**Leituras que precisam acompanhar estes números:**
1. **I1 zera a SAR12 por construção** (a retenção usa a mesma janela de 12 quadros da métrica). Já estava previsto no relatório de preparação. O teste relevante de H1 são as margens de segurança, não o tamanho do efeito.
2. **I2 com α = 1,0 zera a DSR2 bruta** (0,0672 → 0,0000), embora o desfecho de H2 seja a SAR12. Com W = 4, duas cópias no top-3 já levam o índice ponderado acima de 0,60, e o alerta é retido. Também é efeito de construção e deve ser dito assim.
3. **I5: q não faz diferença.** I5_0 e I5_1 (q = 0,55 e 0,70) dão resultados idênticos, assim como I5_2 e I5_3. Explicação: com p entre 0,55 e 0,70, a entropia já passa de τH = 0,60, e o MHEG computa todo quadro de qualquer forma. O desempate escolheu I5_0 pelo identificador. Na prática, o parâmetro efetivo é só max_skip_risco.
4. **I5 obtém o mesmo efeito do max_skip 2 uniforme com custo 100 vezes menor.** As métricas de alerta coincidem com as de B0 com max_skip 2 (SAR12 0,0003, DSR2 0,0581 e cobertura 0,983 nos dois), mas com 511,7 execuções/viagem em vez de 680,2.
5. **C_age** (só a correção da idade) reduz a SAR12 de 0,0203 para 0,0127, menos que qualquer intervenção selecionada, exceto I2.

## 2. Combinação C

C = I1_0 + I2_2 + I3_0 + I4_0 + I5_0 (I2 pondera o buffer de frescor de I1). **Admissível em desenvolvimento** para as cinco hipóteses: SAR12 0,0000, DSR2 bruta 0,0045, carga 2,32 alertas/viagem, cobertura 0,985, TTA efetiva 2,01 s, 513,9 execuções/viagem (+0,8%).

## 3. Calibração do controle aleatório (P4, regra do desvio D9)

| Candidato | Execuções/viagem | Aleatório pareado | Prob. | Execuções/viagem | Erro relativo |
|---|---|---|---|---|---|
| I4_0 | 513,19 | RF_1 | 0,005 | 513,06 | −0,03% |
| I5_0 | 511,74 | RF_0 | 0,0025 | 511,51 | −0,04% |

No desenvolvimento, gastar as mesmas computações a mais **ao acaso** quase não muda o desfecho: o candidato fica bem melhor que o aleatório pareado. Para I4, ΔDSR2 = −0,058 (IC95 −0,064 a −0,051); para I5, ΔSAR12 = −0,020 (IC95 −0,024 a −0,016). Ou seja, o efeito vem de **onde** se computa, não de **quanto**. Esse é o contraste secundário previsto e entra na campanha final.

## 4. Reavaliação do tamanho amostral (condição de P2)

Com os erros-padrão reais dos contrastes das selecionadas (bootstrap pareado, 10 sementes, projeção por 1/√sementes), teste unilateral 99% (Bonferroni):

| H | Δ dev | EP (10 sem.) | MDE com 20 sementes (poder 80%) | Poder com 20 sementes se o efeito real for metade do dev |
|---|---|---|---|---|
| H1 | −0,0203 | 0,0022 | 0,0049 | ≈ 1,00 |
| H2 | −0,0075 | 0,0017 | 0,0037 | **0,81** |
| H3 | −0,0349 | 0,0024 | 0,0053 | ≈ 1,00 |
| H4 | −0,0583 | 0,0033 | 0,0073 | ≈ 1,00 |
| H5 | −0,0200 | 0,0022 | 0,0049 | ≈ 1,00 |

**Conclusão:** 20 sementes são suficientes. O caso mais apertado é H2: mesmo que o efeito real seja metade do observado no desenvolvimento (proteção contra o otimismo de quem escolhe o melhor da grade), o poder fica em 0,81. Com 40 sementes subiria para 0,99, mas as sementes 15021–15040 teriam de ser registradas antes de qualquer acesso. **Recomendo manter 20.** Script: `tools/precision_after_selection.py` (fora do hash de código; só relata).

## 5. O que falta

Todos os itens de prontidão estão satisfeitos (D10). O **congelamento (marco 2)** e as **campanhas finais** (nominal 15001–15020 e estresse 16001–16010) não foram executados: dependem de autorização explícita da autora, porque são irreversíveis (`FINAL_LOCK`, execução única).
