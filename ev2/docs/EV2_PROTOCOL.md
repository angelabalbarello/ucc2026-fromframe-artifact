# EV2 — Protocolo (rascunho para congelamento)

**Estado em 14/12/2026 (atualizado depois das decisões P1–P7, D4–D6):** implementado e testado; **não registrado nem congelado** (aberta só a P8, revisão do protocolo; P1b decidida em 14/12, D7). Base documental: `docs/ev2_review_2026-12-14/02_PLANO_EV2_REVISADO.md` (plano revisado, que substitui o plano de 07/12 como proposta). Nenhuma semente final (15001–15020, 16001–16010) foi gerada ou inspecionada. O congelamento depende dos itens de `FREEZE_READINESS.json`, todos falsos nesta entrega.

## 1. Pergunta, base e o que não muda

Pergunta: cinco intervenções reduzem o reúso e a dominância de cópias nos alertas, mantendo cobertura, atraso, carga e custo dentro de margens declaradas? Cópia não é tratada como prova de alerta incorreto.

| Item | Valor | Origem |
|---|---|---|
| Código de partida | `studies/ev1-sc1-reselection`, `d8079fd` | publicado |
| Referência do artigo | tag `v1.1.0` → `88f577e` | publicada |
| Base B0 | **M108**: W=4, θon=0,70, θoff=0,67, A_max=3/viagem, intervalo 20 quadros, persistência de fim 10 quadros, escalada 0,10; top-3, θepisode=0,70, persistência de risco 3; MHEG τΔ=0,004973, τH=0,60, max_skip=8 | importada de `ev1/outputs/search/selection.json` (`M@2.50`) e verificada contra `config/ev2_config.json` por `plan.b0_cfg()`; `gap=2`/`endp=1` são unidades de 10 quadros |
| Ambiente | SC1 inalterado (escore comportamental causal; olhar e faixa ainda com suavização centrada nos atributos que entram em dx/MHEG) | `sc1/sim/sc1.py` |
| Guarda | por quadro, persistente por viagem; buffers, OSSL e MHEG reiniciados por episódio, como no EV1 | `ev1/src/families.py` |

B0 executa os componentes históricos sem modificação (`artifact/edge_runtime` de `d8079fd` e `ev1/src/families.py`). A instrumentação só lê o buffer depois de cada decisão. Testes: B0 instrumentado = `families.run_m` alerta a alerta.

**Idade truncada (registrada, não corrigida em B0).** Em B0, a idade usada no pedido de recomputação é `EpisodicBuffer.last_compute_age()`, limitada a len(janela) ≤ W=4; o gatilho exige idade > 4, logo nunca dispara (0 pedidos no EV1 e no desenvolvimento). **C_age** troca só essa idade pela idade real desde a última computação (porte da correção `codex/artifact-corrections` `8a5172a`, implementado em `arms.EAMLx(refresh_age="since_last_compute")`).

## 2. Braços

| Braço | Definição operacional | Grade |
|---|---|---|
| B0 | M108 histórico | — |
| C_age | B0 com idade real no gatilho de recomputação | — |
| I1/H1 | buffer de frescor separado de 12 quadros; ρ12 substitui ρW na qualidade e no predicado de recomputação; risco em W=4; idade histórica | W_f=12, ρmax=0,60 |
| I2/H2 | ρ := média em W de `reuse_i·(1+α·min(idade_origem_i,8)/8)`, idade no instante da decisão; limiar 0,60; índice pode exceder 1 | α ∈ {0,25; 0,50; 1,00} |
| I3/H3 | p_eff = p (computado), λ·p (cópia) em pico, top-k, persistência, inclinação, classe e R_E; qualidade/confiança sobre dados brutos | λ ∈ {0,50; 0,70; 0,90} |
| I4/H4 | com RISCO, retém se algum item do top-3 **bruto** for cópia com idade da origem > a; pede computação em t+1 | a ∈ {2, 4, 6} |
| I5/H5 | max_skip_risco enquanto o último p **computado** ≥ q | max_skip_risco ∈ {2, 4}; q ∈ {0,55; 0,70} |
| Controles | S117, F116 (EV1); B0 com max_skip=2 uniforme (só no MHEG); C_age; B0 com W=8 (ponte estrutural, não A2); forças aleatórias causais (calibração) | prob ∈ {0,0025; 0,005; 0,01; 0,02; 0,04; 0,08} |

São **14 configurações de intervenção**, com grades declaradas de tamanhos diferentes (1, 3, 3, 3, 4); não há concurso sob igual orçamento de otimização. Sensibilidades W_f=10/16 e risco W8 ficam fora da seleção primária.

**Ordem de execução em cada quadro** (`arms.EAMLx.step`): (1) MHEG (I5 / controles atuam aqui); (2) evidência entra na janela; contabilidade de pedido atendido (I4); (3) estatísticas sobre a janela (efetiva em I3) e índice de reúso (W, I1 ou I2); (4) gatilhos de RISCO; (5) recomputação forçada histórica; (6) retenção I4 (+ pedido); (7) retenções de qualidade/confiança; (8) guarda de evento. Se a guarda não foi consultada, o executor avança seu relógio uma vez (`families.tick`).

**I4 — pedidos:** no máximo um pendente; atendido sempre no quadro seguinte (o MHEG prioriza a força); não renovado para o mesmo conjunto de origens ofensivas já atendido; retenção continua enquanto essas origens estiverem no top-3; nova origem ofensiva gera novo pedido; pedido no último quadro do episódio é contado como não atendido por fronteira. Não se apaga o buffer nem se força alerta.

**Combinação C:** exatamente as intervenções selecionadas; I5 no MHEG; I3 na transformação; I1 no buffer de frescor; I2 com I1 pondera o buffer de frescor (interação explícita); I4 usa top-3 bruto e o mesmo pedido pendente. Com < 2 selecionadas, não há C. Se C falhar no desenvolvimento: "combinação inviável", sem busca de subconjuntos.

## 3. Métricas

Cada alerta registra (ver `LOG_SCHEMA.md`): instante, itens do top-3 bruto e efetivo (instante do item, instante da origem, cópia/computação, p), ρ12, ρW, idades da origem e do item, origens distintas e empate na fronteira do top-3.

| Métrica | Definição |
|---|---|
| SAR12 | alertas com fração de reúso > 0,60 nos últimos até 12 quadros do episódio / alertas |
| DSR2 bruta | alertas com ≥ 2 cópias entre os min(3, n) maiores valores **brutos** (empate: item mais antigo primeiro) / alertas auditados; DSR1: ≥ 1 cópia |
| DSR2/DSR1 efetivas | mesma contagem no ranking pós-desconto (I3) |
| Sensibilidades | DSR2 com desempate "mais recente primeiro"; fração com empate; fração de janelas < 3 |
| Fração de pico reutilizado | compatível com EV1 (`dominant_reused_frac`) |
| Cobertura | episódios requeridos com alerta no intervalo SC1 / requeridos; agregada, abruptos, progressivos |
| Atraso entre detectados | soma dos atrasos / detectados (denominador relatado) |
| TTA efetiva | detectado: (1º alerta no intervalo − onset)·Δt; perdido: (T − onset)·Δt + 10 s; Δt=10/96 s, T=96 — adaptação explícita da regra E10 ao SC1 |
| Carga | alertas/viagem; B=2,5 restringe a média populacional estimada, não cada motorista |
| Fora de evento requerido | alertas/viagem em Normais, Atenção, Limítrofes e críticos antes do intervalo |
| Custo | execuções/viagem e /episódio; pedidos históricos, I4 (pedidos, atendidos, não atendidos), aleatórios; execuções forçadas que o MHEG não faria |
| Diagnósticos | retenções por motivo, realertas, viagens com A_max esgotado, alertas com cópias por viagem |

Taxas primárias são **razões de somas**; contadores ficam por cluster para reamostragem. Taxa sem denominador é NA, nunca zero. SAR12 e DSR2 são também estratificadas em primeiro alerta e realerta.

Desfecho primário: H1, H2 e H5 → SAR12; H3 e H4 → DSR2 bruta. Não há troca de desfecho conforme o resultado. Eficiência secundária: η_SAR = (SAR_B0 − SAR_I)/(exec_I − exec_B0) e η_DSR separada, só com custo extra > 0.

## 4. Sementes e proteção

Registro em `config/seed_registry.json`. Desenvolvimento **14002–14011** (14001 retirada por exposição na integração, decisão P6; usada só no modo `integration` pelos testes); nominal final 15001–15020 (20 sementes, P2), presas ao cenário nominal; estresse final 16001–16010 (10 sementes), presas ao cenário A-OSC-SC1; 13101–13110 excluídas. A auditoria de uso (14/12/2026) não encontrou essas faixas nos 4 branches publicados nem nos 8 branches locais e na árvore aberta da autora; outros projetos e lotes de nuvem não foram auditados. `seeds.check()` roda antes de qualquer leitura de cache ou chamada ao gerador; o cache é indexado também pelo hash dos arquivos do gerador/contrato. Sementes finais só com o token obtido por `run_final.py` depois do congelamento verificado.

## 5. Desenvolvimento, seleção e combinação

Critérios contra B0, todos obrigatórios, por bootstrap pareado de clusters (`gates.evaluate`):

| Critério | Exigência | Rótulo |
|---|---|---|
| Carga | limite superior unilateral 95% de alertas/viagem ≤ 2,5 | restrição herdada |
| Cobertura | limite inferior unilateral 95% de Δ ≥ −0,02, agregado e por regime | margem da proposta ligada ao artigo |
| TTA efetiva | limite superior unilateral 95% de Δ < +1,0 s, agregado e por regime | margem da proposta ligada ao artigo |
| Fora de evento | limite superior unilateral 95% de Δ ≤ +0,05/viagem | **escolha de engenharia do EV2** |
| Custo | limite superior unilateral 95% de execuções_I/execuções_B0 ≤ 1,10 | **escolha de engenharia do EV2** |
| Benefício | Δ pontual estritamente negativo no desfecho primário | — |

Limite NA (> 1% de réplicas indefinidas) reprova o critério. Escolha: menor desfecho primário entre admissíveis; empates até 1e-12: menos execuções, menor TTA efetiva, cfg_id. Todas as linhas e motivos de rejeição ficam em `outputs/dev/selection.json`. Sem candidato: "sem candidato", sem relaxar regras. **Se B0 não cumprir o próprio B no desenvolvimento**, isso é relatado e não se reajusta B0 (ver `DEV_DIAGNOSTICS.md`).

## 6. Inferência e teste único

Unidade: persona × semente, pareada entre braços; inferência condicionada às 12 personas sintéticas. Bootstrap pareado de clusters, 20.000 réplicas, RNG de análise 20261214, razões de somas recalculadas em cada réplica; sensibilidade reamostrando sementes inteiras (`stats.bootstrap_by_seed`), relatada ao lado e **não usada como critério** (P5). `1,645·EP` (e o quantil 95% do bootstrap) é **limite unilateral 95%**; o nome histórico "U90" do E10/EV1 se refere a esse mesmo limite e não é usado no EV2; 1,282 seria o fator unilateral 90%.

Família confirmatória H1–H5; Bonferroni: limite superior unilateral 99% de Δ(intervenção − B0) < 0 **e** todos os critérios no teste (`gates.confirmatory`). Hipótese sem candidato continua sem candidato. C e I4 − C_age são secundários. Nominal é confirmatório; A-OSC-SC1 é estresse sem seleção (gerador em `src/aosc_sc1.py`, parâmetros A = 0,30 e P = 24 quadros; validação (iii) reprovada em desenvolvimento; papel **descritivo** decidido em P1b: Δ(braço − B0) no mesmo cenário em cobertura, alertas fora de evento, TTA efetiva, carga, SAR12 e DSR2, sem critérios, fora de H1–H5, com sinalização de perda de cobertura além de −0,02 — `AOSC_SC1_SPEC.md`). A variante integralmente causal do gerador é estudo separado, fora do EV2 (P7).

Execução única: `run_final.py` exige o marco de congelamento, cria `FINAL_LOCK`, nunca repete unidades concluídas; retomada técnica só de unidades faltantes com hashes idênticos e registro de incidente.

## 7. Verificações implementadas

Ver `ev2/tests/test_ev2.py` e `REPORT_2026-12-14.md` (resultados reais). Cobertura: idade truncada × C_age; EAMLx sem ganchos = EAML histórica; B0 = executor EV1 (semente de desenvolvimento); ranking e empates; origem compartilhada; janelas < 3; contagens DSR contra implementação independente; pedido I4 em t+1 com cópias remanescentes e sem renovação; pedido no último quadro; guarda avançando uma vez por quadro; I5 sem acesso ao futuro; RNG exógeno do controle aleatório; bloqueio de sementes finais mesmo com cache; executor final e congelamento recusando sem prontidão; zero alertas → NA e reprovação; bootstrap com efeito conhecido; desempate e regras de combinação.
