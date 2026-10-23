# SC1 — Relatório do piloto em desenvolvimento

Trabalho experimental separado do artigo UCC. Não substitui nenhuma tabela, número ou
conclusão do artigo, nem os resultados históricos (E9–E13, R1). **Nenhuma conclusão sobre
os métodos é tirada deste piloto.**

## 1. Escopo

| Item | Valor |
|---|---|
| Contrato | SC1 com suavização causal, cauda persistente explícita, contexto executado (`sc1/docs/SC1_SPEC.md`) |
| Sementes | desenvolvimento 12001–12005 (5 das 10 reservadas a desenvolvimento) |
| Não aberto | sementes de teste 13001–13020 e de robustez 13101–13110 (travadas no código) |
| Amostra | 12 personas × 5 sementes = 60 clusters; 20 viagens × 12 episódios por cluster; 14.400 episódios por braço, 2.400 críticos |
| Configurações | as congeladas do E10 (`spec_e10.json`), sem alteração e sem busca |
| MHEG | τΔ = 0.004973, τH = 0.60, max_skip 8: calibrados no E0 histórico, **não** recalibrados para o SC1 |
| Inferência | cluster persona × semente; contrastes pareados; IC 95% normal (média ± 1,96·EP) |

## 2. Braços e o que cada contraste isola

Todos os braços leem o mesmo fluxo SC1 (mesmos `dx`, `p_sim`, sorteios de resposta) e
usam a mesma regra de resposta do motorista.

| Braço | Computação | Escore de decisão | Guarda (θon/θoff, A_max) | Relógio da guarda |
|---|---|---|---|---|
| REF (referência simples) | todos os quadros | `p_sim(t)` | A1: 0.55/0.52, 3 | por quadro |
| A1 (congelado) | MHEG | último `p` computado | A1: 0.55/0.52, 3 | por quadro |
| A2 (congelado) | MHEG + recomputação forçada | `R_E` (W=8, OSSL, retenção por qualidade) | A2: 0.65/0.62, 4 | só quando a EAML consulta a guarda |
| A2-all | todos os quadros | `R_E` | A2 | como A2 |
| A2T | como A2 | `R_E` | A2 | por quadro |
| REF-G2 | todos os quadros | `p_sim(t)` | A2 | por quadro |
| A1-G2 | MHEG | último `p` | A2 | por quadro |
| A2T-G1 | como A2 | `R_E` | A1 | por quadro |

Os demais parâmetros de guarda são iguais em todos (intervalo mínimo 20 quadros,
escalonamento 0.10, persistência de fim 10 quadros). REF-G2, A1-G2 e A2T-G1 **igualam**
a guarda nos dois sentidos, com valores copiados das configurações congeladas antes de
qualquer resultado; não são ajustes escolhidos pelo piloto.

| Contraste | Difere apenas em |
|---|---|
| A1 − REF; A1-G2 − REF-G2 | computação seletiva (escore, guarda e relógio iguais) |
| A2 − A2-all | computação seletiva dentro de A2 |
| A2T − A2 | relógio da guarda |
| A2T − A1-G2; A2T-G1 − A1 | escore de decisão (`R_E` com OSSL, recomputação e retenção vs. último `p`); guarda, relógio e MHEG iguais |
| A1-G2 − A1 | parâmetros da guarda |
| A2 − A1; A2 − REF (congelados) | tudo ao mesmo tempo: escore, limiares, A_max, relógio e computação |

**Diferenças remanescentes, declaradas.**
- Nos contrastes de escore, A2T/A2T-G1 mantêm os gatilhos internos da EAML congelada
  (θpeak 0.85, θepisode 0.70, persistência 3, inclinação) antes da guarda; A1 não tem
  esse estágio. Não há como igualá-los sem mudar um dos métodos.
- O relógio por quadro de A2T vem do instrumento do E11 (`TickingGuard`), não da
  implementação congelada.
- O atraso médio entre detectados é calculado sobre os críticos que cada braço detecta;
  quando a cobertura difere, os conjuntos diferem.
- A guarda guarda estado entre episódios da mesma viagem (como no artefato).

## 3. Verificações

- Os executores do piloto reproduzem, alerta a alerta e execução a execução, os
  executores congelados do artefato (`arms.run_a1`, `arms.run_a2`) nas 5 sementes.
- Testes: 30 do SC1 e 11 do R1 passam; os 37 do artefato também.

## 4. Resultados por braço (média por cluster)

| Medida | REF | A1 | A2 | A2-all | A2T | REF-G2 | A1-G2 | A2T-G1 |
|---|---|---|---|---|---|---|---|---|
| Cobertura, todos os críticos | 0.882 | 0.880 | 0.886 | 0.869 | 1.000 | 1.000 | 1.000 | 0.910 |
| — abruptos | 0.878 | 0.878 | 0.872 | 0.859 | 1.000 | 1.000 | 1.000 | 0.915 |
| — progressivos | 0.887 | 0.883 | 0.899 | 0.878 | 1.000 | 0.999 | 0.999 | 0.906 |
| Atraso entre detectados (s) | 1.46 | 1.46 | 1.90 | 1.88 | 1.71 | 1.63 | 1.63 | 1.59 |
| Atraso p50 / p90 (s, agregado) | 1.72/2.81 | 1.62/2.81 | 2.29/3.44 | 2.29/3.44 | 1.51/3.23 | 0.94/3.13 | 0.94/3.13 | 0.73/3.02 |
| Carga (alertas/viagem) | 2.77 | 2.78 | 2.43 | 2.53 | 3.05 | 2.64 | 2.69 | 2.85 |
| Fora de eventos requeridos/viagem | 0.453 | 0.442 | 0.003 | 0.006 | 0.005 | 0.037 | 0.034 | 0.214 |
| Repetições no evento requerido/viagem | 0.55 | 0.58 | 0.66 | 0.78 | 1.04 | 0.60 | 0.66 | 0.82 |
| Classe redundante/viagem | 0.99 | 0.95 | 0.97 | 1.06 | 1.26 | 0.70 | 0.71 | 0.71 |
| SAR (janela externa de 12 quadros) | 0.000 | 0.014 | 0.003 | 0.000 | 0.006 | 0.000 | 0.012 | 0.006 |
| Alertas com valor dominante reutilizado | 0.000 | 0.079 | 0.068 | 0.000 | 0.076 | 0.000 | 0.095 | 0.053 |
| Idade do valor dominante, p90 (quadros) | 0 | 0 | 7 | 7 | 7 | 0 | 0 | 7 |
| Execuções do detector por episódio (de 96) | 96.0 | 42.7 | 42.7 | 96.0 | 42.7 | 96.0 | 42.7 | 42.7 |
| Pedidos de recomputação/viagem | 0 | 0 | 0.51 | 0 | 0.51 | 0 | 0 | 0.51 |
| Execuções forçadas em quadros que o MHEG não teria computado/viagem¹ | 0 | 0 | 0.30 | 0 | 0.30 | 0 | 0 | 0.30 |

¹ Nome corrigido (antes: "execuções extras líquidas"). O contador não representa
necessariamente o acréscimo líquido total: a execução forçada zera o contador de
supressão do MHEG e altera as decisões seguintes, efeito que não é medido.

Os alertas fora de eventos requeridos ocorrem só em Limítrofes. Nenhum braço alertou
em Normais, Atenção ou antes do onset de Críticos. Por 100 episódios:

| Receita | REF | A1 | A2 | A2T | REF-G2 | A1-G2 | A2T-G1 |
|---|---|---|---|---|---|---|---|
| L01 | 23.6 | 23.2 | 0.0 | 0.0 | 1.0 | 1.0 | 8.7 |
| L02 | 5.5 | 5.5 | 0.0 | 0.0 | 0.5 | 0.5 | 1.9 |
| L03 | 38.1 | 36.8 | 0.5 | 0.7 | 3.9 | 3.5 | 21.0 |

**Perdas de críticos, por causa** (contagem agregada; classificação sequencial):

| Causa | REF | A1 | A2 | A2-all | A2T | REF-G2 | A1-G2 | A2T-G1 |
|---|---|---|---|---|---|---|---|---|
| Total | 282 | 288 | 274 | 315 | 0 | 1 | 1 | 215 |
| Orçamento da viagem esgotado antes do onset | 282 | 288 | 0 | 0 | 0 | 1 | 1 | 215 |
| Outra (com orçamento disponível) | 0 | 0 | 274 | 315 | 0 | 0 | 0 | 0 |

Contrastes pareados completos, com IC 95%: `outputs/pilot_summary.md` e `.json`.

## 5. Observações (sem conclusão sobre os métodos)

1. **Computação seletiva com escore e guarda iguais.** A1 − REF e A1-G2 − REF-G2: −55,6%
   de execuções; cobertura e atraso praticamente iguais (|Δ| ≤ 0,005 e ≤ 0,003 s);
   8–10% dos alertas se apoiam num valor reutilizado; SAR ≤ 1,4%. Em A2 − A2-all: −55,5%
   de execuções, com 0,51 pedidos de recomputação e 0,30 execução forçada por viagem em
   quadros que o MHEG não teria computado; a cobertura muda +0,017 [+0,009, +0,025]. Como as perdas dos dois braços
   ocorrem com orçamento disponível (abaixo) e as de A2 desaparecem com o relógio por quadro, a
   diferença acompanha a trajetória da guarda; não indica detecção melhor.
2. **Parâmetros da guarda.** Com θon 0.55 e A_max 3 (REF, A1), todas as perdas ocorrem
   com o orçamento da viagem esgotado antes do onset. Os alertas em Limítrofes (0,44 por
   viagem) e as repetições consomem esse orçamento. Com os parâmetros de A2 (A1-G2), as
   Limítrofes caem para 0,03 por viagem e a cobertura sobe +0,120 [+0,093, +0,146].
3. **Relógio da guarda de A2.** As 274 perdas de A2 ocorrem com orçamento disponível. Com
   o relógio por quadro (A2T), não há perdas: +0,114 [+0,101, +0,127] de cobertura, ao
   custo de +0,62 alerta por viagem, sobretudo repetições no evento requerido. É
   coerente com o que o E11 já indicava sobre a base de tempo da guarda.
4. **Escore de decisão, com guarda, relógio e MHEG iguais.** Os resultados dependem da
   guarda usada na comparação:
   - com a guarda de A2 (A2T − A1-G2): mesma cobertura; atraso +0,08 s; carga +0,36
     alerta por viagem (repetições +0,39); Limítrofes −0,03 por viagem;
   - com a guarda de A1 (A2T-G1 − A1): cobertura +0,030; atraso +0,14 s; carga +0,07;
     Limítrofes −0,23 por viagem; repetições +0,24.
   Nos dois casos, a fração de alertas com valor dominante reutilizado é 2–3 pontos
   menor, e há 0,30 execução forçada por viagem em quadros que o MHEG não teria
   computado.
5. **Teto de detecção na amostra.** Sempre que a guarda não bloqueia (A2T, REF-G2,
   A1-G2), a cobertura fica em 0,999–1,000. É coerente com o diagnóstico retrospectivo
   da amostra (SC1_SPEC §9): nesta amostra, as intensidades máximas dos críticos não se
   sobrepõem às das demais categorias. Por isso o piloto **não discrimina a qualidade de
   detecção**. As diferenças observadas vêm de guarda, orçamento, relógio, limiar e
   computação. O atraso, sim, é sensível ao escore (janela W) e ao limiar.
6. **Os contrastes entre os braços congelados (A2 − A1, A2 − REF) misturam cinco
   diferenças** e não devem ser lidos como efeito da arquitetura.

## 6. Limitações

- Cinco sementes de desenvolvimento; os IC refletem só a variação entre clusters.
- As configurações foram selecionadas no E10, sob outro cenário. Não foram reajustadas
  para o SC1 e não devem ser, a partir deste piloto, em benefício de nenhum braço.
- O orçamento B e A_max ainda não foram definidos para o SC1 (SC1_SPEC §10).
- O TTA efetivo com penalidade de perda não é usado aqui; cobertura e atraso entre
  detectados são relatados em separado.
- A resposta do motorista só altera o realerta; não há mitigação física.
- A guarda carrega estado entre episódios de uma mesma viagem; os efeitos de relógio e
  de orçamento são, em parte, efeitos dessa composição da viagem (2 críticos e 2
  Limítrofes em 12 episódios).

## 7. Custo e reprodução

Cerca de 130 s por semente para os 8 braços e as verificações, com 2 processos em
paralelo (cerca de 5 min para as 5 sementes). Para 10 sementes de desenvolvimento:
cerca de 11 min.

```
python -I sc1/pilot/run_pilot_sc1.py 12001,12002,12003,12004,12005
python -I sc1/pilot/analyze_pilot_sc1.py
```

Hashes das saídas: `sc1/pilot/outputs/SHA256SUMS`.
