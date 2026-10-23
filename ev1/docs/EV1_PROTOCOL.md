# EV1 — Protocolo da avaliação experimental sobre o SC1

**Status:** registrado antes da busca. O commit que contém este arquivo e o arquivo
`ev1/docs/PROTOCOL_HASHES.sha256` fixam protocolo, código das famílias, métricas, grades e
regra de seleção. Qualquer desvio posterior é registrado em `ev1/docs/EV1_DEVIATIONS.md`
com data e motivo, sem apagar esta versão.

**Escopo.** Trabalho experimental separado. Não altera o manuscrito UCC, suas tabelas,
os resultados históricos (E9–E13, R1, piloto SC1) nem o contrato SC1. As receitas SC1 não
são modificadas.

## 1. Pergunta

Sob o mesmo fluxo SC1, MHEG comum, relógio da guarda por quadro e o mesmo orçamento de
alertas, como se comparam três famílias de decisão de alerta (salvaguarda simples,
salvaguarda com frescor e mediação) em cobertura, atraso, carga, alertas fora de eventos
requeridos, qualidade da evidência e execuções do detector?

## 2. Dados

| Item | Valor |
|---|---|
| Simulador | SC1, branch `experimental/sc1-scenario-contract`, commit `3524776` (contrato idêntico ao de `0c62014`) |
| Personas e viagens | 12 personas × 20 viagens × 12 episódios por semente (modelo de 12 posições por viagem) |
| Sementes de desenvolvimento (busca e seleção) | 12001–12010: 120 clusters persona × semente |
| Sementes de teste (uma única execução) | 13001–13020: 240 clusters |
| Sementes de robustez | 13101–13110: **não** usadas no EV1 |
| Unidade de inferência | cluster persona × semente |

## 3. Condições comuns e diferenças necessárias

**Comuns às três famílias** (implementação em `ev1/src/families.py`):
- o mesmo fluxo por semente: `dx`, `p_sim` pré-sorteado e sorteio de resposta;
- a mesma regra de resposta do motorista (só afeta o realerta);
- MHEG comum, congelado no E10: τΔ = 0.004973, τH = 0.60, max_skip = 8, calibrado no E0
  histórico e não recalibrado;
- a mesma guarda de evento (`EventAwareGovernance`), persistente por viagem, com relógio
  por quadro (nos quadros em que não é consultada, seus relógios avançam sem entrega);
- θoff = θon − 0.03; a mesma grade compartilhada de θon, A_max, intervalo mínimo e
  persistência de fim;
- as mesmas métricas, a mesma janela externa de SAR (12 quadros) e o mesmo orçamento B.

**Diferenças necessárias, mantidas e declaradas:**

| Família | Escore entregue à guarda | Estágios próprios |
|---|---|---|
| S — salvaguarda simples | último `p` computado | nenhum |
| F — salvaguarda com frescor | último `p` computado | regra de frescor do E11 (janela de proveniência w_f = 8): se o gatilho bruto dispara com fração reutilizada > ρmax, retém (a guarda só avança o relógio); se a idade > 4, pede recomputação ao MHEG |
| M — mediação (EAML) | `R_E = 0.7·top-3 + 0.3·pico` sobre a janela W, com OSSL | gatilhos de RISCO (θpeak 0.85, θepisode 0.70, persistência 3, inclinação), retenção por qualidade (ρmax 0.60 da política), recomputação forçada |

Diferenças que **não** foram igualadas:
- os estágios próprios de F e M, que definem as famílias;
- os parâmetros fixos de M (θepisode, θpeak, persistência, inclinação, decaimento de
  confiança) e de F (w_f, idade máxima), mantidos nos valores do E10/E11 e fora da busca;
- o custo de CPU por configuração (M é cerca de 9× mais lenta na simulação), que não
  entra no orçamento de busca, medido em número de configurações.

Implementações verificadas antes do registro, alerta a alerta, na semente 12001:
- S reproduz A1, REF, A1-G2 do piloto;
- M reproduz A2T e A2T-G1;
- F sem relógio por quadro reproduz `posthoc.run_a1x(fresh=True)` do E11.

## 4. Métricas (por cluster; média entre clusters; IC 95% normal)

| Métrica | Definição |
|---|---|
| Cobertura | fração de episódios Críticos com ≥ 1 alerta em `[onset, fim do episódio)`; também por regime (abrupto, progressivo) |
| Atraso | `(1º alerta no intervalo − onset)·Δt`, Δt = 10/96 s, só entre detectados; média por cluster |
| Carga | alertas por viagem; **U90** = média + 1.645·EP entre clusters |
| Alertas fora de eventos requeridos | por viagem; em Normais, Atenção, Limítrofes e Críticos antes do onset |
| Repetições no evento requerido | alertas no intervalo além do 1º, por viagem |
| Redundância por classe | alertas com a mesma classe do anterior, por viagem (contador da guarda) |
| SAR | fração de alertas com > 60% de quadros reutilizados nos últimos 12 quadros, agregada por alerta |
| Proveniência do valor dominante | fração de alertas cujo valor que domina o escore é reutilizado; idade p90 desse valor (quadros) |
| Execuções | execuções do detector por episódio (de 96): custo **total** |
| Pedidos de recomputação | por viagem |
| Execuções forçadas em quadros que o MHEG não teria computado | por viagem. **Não** é o acréscimo líquido total de execuções: a execução forçada zera o contador de supressão e altera decisões seguintes. O custo total é a linha "Execuções" |

## 5. Grades e orçamento de busca

Mesmo número de configurações por família: **144**.

| Fator | Níveis | Famílias |
|---|---|---|
| θon | 0.50, 0.55, 0.60, 0.65, 0.70, 0.75 | S, F, M |
| A_max (alertas por viagem) | 2, 3, 4 | S, F, M |
| Intervalo mínimo entre alertas | 10, 20 quadros | S, F, M |
| Persistência de fim | 10, 20 quadros | S, F, M |
| Fator próprio (2 níveis) | S: escalonamento 0.10, 0.20 · F: ρmax 0.45, 0.60 · M: W 4, 8 | um por família |

Nas famílias F e M o escalonamento é fixo em 0.10. S não tem estágio próprio, então seu
segundo fator é o escalonamento da guarda. Isso é declarado como assimetria do desenho
para igualar o número de configurações.

Cada configuração é avaliada em todas as 10 sementes de desenvolvimento (1.440 execuções
por família). Nenhuma configuração é acrescentada, retirada ou refinada depois de ver
resultados.

## 6. Restrições e regra de seleção (só desenvolvimento)

Para cada família e orçamento B:
1. **Viável** ⇔ U90(alertas/viagem) ≤ B **e** SAR ≤ 0.05.
2. Se nenhuma configuração é viável, registra "nenhum candidato viável" para aquela
   família e aquele B. **Nenhuma regra é relaxada.**
3. cov* = maior cobertura entre as viáveis; candidatas = viáveis com cobertura ≥ cov* − 0.01.
4. Entre as candidatas, d* = menor atraso; mantém atraso ≤ d* + 0.05 s.
5. Desempate: menos alertas fora de eventos requeridos por viagem → menos execuções por
   episódio → menor `cfg_id`.

Orçamento:
- **B = 2.5 alertas/viagem**: restrição experimental primária, herdada, não calibrada
  como tolerância humana;
- sensibilidade: B ∈ {2.00, 2.25, 2.50, 2.75, 3.00} na seleção;
- curva de seleção de 2.00 a 3.00, em passos de 0.05, só em desenvolvimento.

Implementação: `ev1/src/select_configs.py`. A seleção não usa nenhuma informação do
teste.

## 7. Congelamento e teste final

1. Depois da busca e da seleção, e antes de qualquer acesso a 13001–13020, são
   congelados num commit, com `ev1/docs/FREEZE.sha256`:
   - código das famílias, métricas e scripts;
   - `selection.json`;
   - o script de teste e o script de análise do teste.
2. O teste executa, uma única vez, nas 20 sementes:
   - as configurações selecionadas para todos os B da sensibilidade (conjunto distinto);
   - para as três selecionadas com B = 2.5, a contraparte da mesma família com computação
     em todos os quadros, como referência de custo.
3. O script de teste recusa uma segunda execução: arquivo de trava e verificação dos
   hashes congelados.
4. **Veredito por família** (B = 2.5 e cada B da sensibilidade): viável no teste ⇔
   U90(alertas/viagem) ≤ B e SAR ≤ 0.05. Todas as métricas são relatadas com IC 95%.
5. **Contrastes pareados** entre as selecionadas com B = 2.5 (M − S, M − F, F − S) e de
   cada uma contra sua contraparte com todos os quadros. Leitura pré-declarada:
   - "diferença" só quando o IC 95% exclui 0;
   - não inferioridade relatada com margens de −0.02 na cobertura e de +0.25 s no atraso;
   - nenhum "vencedor" é declarado por uma métrica isolada; todas são relatadas, a favor
     ou contra.
6. Depois de inspecionar o teste, **nenhum método é reajustado** e nenhuma seleção é
   refeita. Análises adicionais, se houver, são rotuladas como exploratórias pós-teste.

## 8. Orçamento computacional

- Busca: 3 × 144 × 10 = 4.320 execuções. Estimativa: cerca de 3 h de CPU (M ≈ 6 s, S e F
  ≈ 0.7 s por semente e configuração), 2 processos, sem serviços pagos.
- Teste: até 15 configurações mais 3 contrapartes × 20 sementes, menos de 0.5 h de CPU.
- Limite autorizado: 4–5 h de CPU.

## 9. Limitações conhecidas, declaradas antes da busca

- O SC1 herda do gerador v7 a suavização centrada (não causal) dos atributos de olhar
  (5 quadros) e de desvio de faixa (3 quadros), que entram em `dx` e no MHEG. O escore de
  referência do SC1 é causal; esses atributos não. O SC1 é preservado como está.
- Na amostra de desenvolvimento, as intensidades máximas dos críticos não se sobrepõem
  às das demais categorias (diagnóstico retrospectivo, SC1_SPEC §9). Espera-se cobertura
  próxima de 1 quando a guarda não bloqueia. As diferenças tendem a aparecer em atraso,
  carga, repetições e alertas em Limítrofes.
- Modelo de resposta sem mitigação física; exposição da persona multiplicativa; ruído
  branco sem atraso.
- B e as margens são escolhas de engenharia declaradas, não limiares de fatores humanos.
