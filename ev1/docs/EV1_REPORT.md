# EV1 — Relatório da avaliação experimental sobre o SC1

Trabalho experimental separado do artigo UCC. Não substitui tabelas, números nem
conclusões do artigo, nem resultados históricos. O SC1 e suas receitas não foram
modificados. Os resultados valem para este cenário sintético e não sustentam, sozinhos,
superioridade de nenhuma família.

## 1. O que foi feito, na ordem

| Etapa | Commit (branch local `experimental/sc1-ev1-search`) | Quando |
|---|---|---|
| Protocolo, famílias, métricas, grades e regra de seleção registrados | `dbcc23b` | antes da busca |
| Busca nas sementes 12001–12010 (4.320 execuções) e seleção | — | 13:29–14:58 |
| Congelamento: código, configurações, seleção, scripts do teste e da análise (`FREEZE.sha256`) | `80b142e` | antes de abrir 13001–13020 |
| Teste final em 13001–13020, executado uma vez (trava `TEST_LOCK`) | — | 15:00–15:07 |
| Análise congelada do teste; exploratório pós-teste rotulado; este relatório | commit final do branch | depois do teste |

Verificações:
- antes do registro, os executores reproduzem alerta a alerta os braços já verificados
  (A1, REF, A1-G2, A2T, A2T-G1 do piloto; A1F do E11 sem relógio por quadro);
- os hashes do protocolo conferem no congelamento;
- o script de teste recusa uma segunda execução, o que foi testado num diretório
  temporário com sementes de desenvolvimento e descartado;
- uma recontagem com código independente reproduz cobertura, carga e alertas fora de
  eventos requeridos da análise congelada.

**CPU:**
- busca: 2,86 h (M 8.340 s; S 970 s; F 1.001 s);
- teste: cerca de 0,25 h;
- total dentro das 4–5 h autorizadas;
- sem serviços pagos.

## 2. Desvios e observações de execução

- **Nenhum desvio da regra de seleção ou do teste.** `EV1_DEVIATIONS.md` continua sem
  entradas.
- **Teste dos scripts antes do congelamento:** usou só sementes de desenvolvimento, num
  diretório temporário descartado. Nenhuma semente de teste foi gerada antes do
  congelamento.
- **Contraparte F116-all:** tem U90 = 2,510 > 2,5. Não é uma configuração selecionada; é
  relatada só como referência de custo, como previsto.
- **Execuções por episódio:** quase não variam entre configurações. O painel
  correspondente de `tradeoff_dev.png` tem eixo de 42,63 a 42,65. Os pedidos de
  recomputação de F são os mesmos em todas as configurações de F na semente 12001: na
  amostra, a regra de frescor só dispara em platôs de risco alto com longas sequências
  de reutilização. O fator ρmax, ainda assim, altera os alertas: nenhum par de
  configurações que difere só no fator próprio produziu resultados idênticos, em
  nenhuma família.
- **Painel de atraso em `tradeoff_dev.png`:** a fronteira considera só atraso contra
  carga, sem cobertura. Os pontos de atraso mais baixo, perto de 2 alertas/viagem, são
  configurações com cobertura baixa. Leia esse painel junto com o de cobertura.

## 3. Seleção em desenvolvimento (12001–12010, 120 clusters)

| Família | B | Viáveis / 144 | Selecionada | θon | A_max | Fator próprio | Cobertura | Atraso (s) | Carga (U90) |
|---|---|---|---|---|---|---|---|---|---|
| S | 2,00 e 2,25 | 40; 48 | S125 | 0,75 | 2 | esc 0,20 | 0,923 | 1,729 | 1,983 (1,992) |
| S | 2,50 | 64 | **S117** | 0,70 | 4 | esc 0,20 | 1,000 | 1,691 | 2,449 (2,481) |
| S | 2,75 | 78 | S092 | 0,65 | 4 | esc 0,10 | 1,000 | 1,626 | 2,672 (2,713) |
| S | 3,00 | 112 | S068 | 0,60 | 4 | esc 0,10 | 0,994 | 1,546 | 2,867 (2,921) |
| F | 2,00 e 2,25 | 40; 48 | F124 | 0,75 | 2 | ρmax 0,45 | 0,921 | 1,718 | 1,983 (1,992) |
| F | 2,50 | 66 | **F116** | 0,70 | 4 | ρmax 0,45 | 1,000 | 1,693 | 2,401 (2,430) |
| F | 2,75 | 76 | F093 | 0,65 | 4 | ρmax 0,60 | 1,000 | 1,626 | 2,612 (2,652) |
| F | 3,00 | 112 | F068 | 0,60 | 4 | ρmax 0,45 | 0,996 | 1,549 | 2,740 (2,790) |
| M | 2,00 e 2,25 | 48; 48 | M124 | 0,75 | 2 | W 4 | 0,874 | 1,812 | 1,969 (1,985) |
| M | 2,50 | 54 | **M108** | 0,70 | 3 | W 4 | 0,983 | 1,747 | 2,474 (2,500) |
| M | 2,75 | 68 | M092 | 0,65 | 4 | W 4 | 1,000 | 1,705 | 2,712 (2,747) |
| M | 3,00 | 106 | M068 | 0,60 | 4 | W 4 | 0,998 | 1,637 | 2,838 (2,885) |

Em todas as seleções: intervalo mínimo de 20 quadros e persistência de fim de 10 quadros.
Houve candidato viável em todas as famílias e em todos os B; nenhuma regra precisou ser
avaliada sem candidato.

Curva de B (`budget_sensitivity_dev.png`):
- com B ≤ 2,25, as três famílias ficam com A_max = 2, e M tem a menor cobertura (0,874
  contra 0,92);
- com B = 2,5, S e F chegam a 1,000 com A_max = 4; M fica em 0,983 com A_max = 3;
- com A_max = 4, só 2 das 48 configurações de M têm U90 ≤ 2,5 (melhor cobertura 0,984),
  contra 6 de S e 6 de F;
- com B entre 2,65 e 3,00, as três ficam entre 0,994 e 1,000;
- com B ≥ 2,8 (F) ou ≥ 2,9 (S e M), a regra troca até 0,006 de cobertura por menor
  atraso: escolhe θon 0,60, dentro da margem de 0,01, e com isso surgem cerca de 0,14
  alerta fora de evento requerido por viagem em S e F e 0,05 em M;
- o atraso de M é 0,05–0,09 s maior em quase toda a faixa.

## 4. Teste final (13001–13020, 240 clusters, execução única)

**Vereditos.** As 15 seleções (3 famílias × 5 B) foram **viáveis no teste**: U90 ≤ B e
SAR ≤ 0,05 em todas. Cobertura e atraso mudaram no máximo 0,004 e 0,007 s entre
desenvolvimento e teste.

**Selecionadas com B = 2,5** (média por cluster [IC 95%]):

| Medida | S117 (S) | F116 (F) | M108 (M) |
|---|---|---|---|
| Cobertura | 0,999 [0,999; 1,000] | 0,999 [0,999; 1,000] | 0,983 [0,981; 0,986] |
| — abruptos / progressivos | 1,000 / 0,999 | 1,000 / 0,999 | 1,000 / 0,967 |
| Atraso entre detectados (s) | 1,687 | 1,689 | 1,745 |
| Atraso p50 / p90 (s) | 1,04 / 3,23 | 1,15 / 3,23 | 0,94 / 3,33 |
| Carga (U90) | 2,449 (2,472) | 2,409 (2,429) | 2,466 (2,484) |
| Fora de eventos requeridos/viagem | 0,005 (só Limítrofes) | 0,005 (só Limítrofes) | 0,000 |
| Repetições no evento requerido/viagem | 0,446 | 0,406 | 0,499 |
| Redundância por classe/viagem | 0,724 | 0,709 | 1,263 |
| SAR (janela de 12 quadros) | 0,013 | 0,000 | 0,021 |
| Alertas com valor dominante reutilizado | 7,3% | 3,7% | 6,6% |
| Idade p90 do valor dominante (quadros) | 0 | 0 | 3 |
| Execuções/episódio (de 96) | 42,59 | 42,62 | 42,59 |
| Pedidos de recomputação/viagem | 0 | 0,423 | 0 |
| Execuções forçadas em quadros que o MHEG não teria computado/viagem | 0 | 0,241 | 0 |

Nenhum braço alertou em episódios Normais, de Atenção ou antes do onset de Críticos.

**Contrastes pareados, leitura pré-declarada** (diferença só se o IC 95% exclui 0; não
inferioridade com margens −0,02 na cobertura e +0,25 s no atraso):

| Contraste | Cobertura | Atraso (s) | Carga | Fora de req./viagem | Repetições | Redundância por classe | Execuções/ep. |
|---|---|---|---|---|---|---|---|
| M − S | −0,016 [−0,018; −0,013] (diferença; não inferior) | +0,058 [+0,054; +0,062] (diferença; não inferior) | +0,017 [+0,002; +0,032] | −0,005 [−0,007; −0,002] | +0,053 | +0,539 | 0,000 |
| M − F | −0,016 [−0,018; −0,013] (diferença; não inferior) | +0,057 [+0,053; +0,061] (diferença; não inferior) | +0,057 [+0,042; +0,071] | −0,005 [−0,007; −0,002] | +0,093 | +0,554 | −0,022 |
| F − S | 0,000 [−0,000; +0,000] (sem diferença; não inferior) | +0,001 [+0,001; +0,002] (diferença; não inferior) | −0,040 [−0,051; −0,029] | −0,000 | −0,040 | −0,015 | +0,022 |
| S − S-all | 0,000 | 0,000 | +0,035 | 0,000 | +0,035 | +0,022 | −53,41 |
| F − F-all | 0,000 | +0,001 | −0,077 | −0,000 | −0,077 | −0,050 | −53,39 |
| M − M-all | +0,002 [+0,001; +0,002] | +0,002 | +0,015 | 0,000 | +0,012 | +0,016 | −53,41 |

O que os números mostram, sem declarar vencedor:
- **Computação seletiva:** nas três famílias reduz as execuções em cerca de 55,6% (de
  96 para cerca de 42,6 por episódio). Cobertura e atraso entre detectados ficaram dentro
  das margens de não inferioridade pré-declaradas em relação à contraparte com todos os
  quadros, com pequenos aumentos de atraso em F (+0,001 s) e M (+0,002 s). O atraso
  considera só eventos detectados, cujos conjuntos podem diferir. (Redação corrigida em
  23/10, após o teste: antes dizia "sem perda de cobertura nem de atraso".) Em S e M a carga sobe 0,015–0,035 alerta/viagem; em
  F cai 0,077.
- **F contra S:** mesma cobertura e mesmo atraso (diferença de 0,001 s); 0,04 alerta a
  menos por viagem; SAR 0 contra 0,013. Custa 0,42 pedido de recomputação e +0,02
  execução por episódio.
- **M contra S e F:** zera os alertas em Limítrofes (que em S e F já eram 0,005 por
  viagem). Tem cobertura 1,6 ponto menor, concentrada nos progressivos (0,967), e atraso
  0,06 s maior; as duas diferenças ficam dentro das margens de não inferioridade. Tem
  mais repetições e muito mais redundância por classe (+0,54/viagem). Com B = 2,5, M
  ficou com A_max = 3; S e F, com A_max = 4.
- Todas as diferenças são pequenas em termos absolutos. Sua relevância prática não pode
  ser avaliada neste simulador, que não tem modelo de desfecho.

## 5. Exploratório pós-teste (não pré-registrado; não altera seleção nem vereditos)

`ev1/outputs/posttest_exploratory/misses_and_crosscheck.md`:
- Das 160 perdas de M108, 149 ocorrem com o orçamento da viagem (A_max = 3) esgotado
  antes do onset, e 159 são progressivas.
- S117 e F116 perdem 8 e 7 críticos; S068 e F068 (B = 3,0, θon 0,60) perdem 53 e 34,
  todas com orçamento esgotado.
- Leitura possível, não testada: a cobertura menor de M com B = 2,5 acompanha o A_max
  menor a que a regra de seleção chegou para M. Isso decorre da carga de M com A_max = 4
  (mais repetições e redundância) e não indica, por si, pior detecção. Não houve
  reajuste nem nova execução.

## 6. Limites da interpretação

1. **Teto de detecção no SC1.** Quando a guarda não bloqueia, a cobertura fica perto de
   1. O cenário discrimina pouco a qualidade de detecção; as diferenças vêm de orçamento,
   A_max, repetições e atraso.
2. **Herança do gerador.** Os atributos de olhar e de faixa continuam suavizados de forma
   centrada e entram no MHEG (§9 do protocolo). O efeito não foi quantificado.
3. **Calibração.** MHEG calibrado no E0 histórico; parâmetros fixos de M e F nos valores
   do E10/E11; B e margens são escolhas de engenharia.
4. **Resposta e desfecho.** A resposta do motorista não mitiga risco; não há modelo de
   desfecho. Alertas fora de eventos requeridos não são declarados inúteis nem
   prejudiciais.
5. **Sementes de robustez.** 13101–13110 não foram usadas.

## 7. Reprodução

```
git checkout experimental/sc1-ev1-search            # a partir do bundle entregue
python -m pytest -q sc1/tests ev1/tests             # contrato SC1 e equivalência dos executores
python -I ev1/src/search.py 2                       # busca (retomável) ~1,5 h em 2 núcleos
python -I ev1/src/select_configs.py                 # seleção e curvas (desenvolvimento)
python -I ev1/src/run_test.py 2                     # teste final: recusa se TEST_LOCK existir
python -I ev1/src/analyze_test.py                   # análise congelada
python -I ev1/src/exploratory_misses.py             # exploratório pós-teste
```

Para reproduzir o teste do zero, apague `ev1/outputs/test/` num clone, sem alterar os
arquivos de `FREEZE.sha256`. Hashes: `ev1/docs/{PROTOCOL_HASHES,FREEZE}.sha256` e
`ev1/outputs/SHA256SUMS`.
