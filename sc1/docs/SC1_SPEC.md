# SC1 — Contrato do simulador de comunicação de eventos sintéticos (versão 1)

Versão experimental, identificada como **SC1**:
- branch local `experimental/sc1-scenario-contract`, a partir de `a64157e` (R1 etapa 1),
  que por sua vez parte de `dc16362`;
- não substitui E0–E4 nem os resultados do R1, do E10 ou do artigo;
- não tem relação com Ad Hoc Networks nem com E13.

**Pergunta.** Como a inferência seletiva, a preservação de evidência e a mediação
temporal afetam cobertura, atraso, carga e qualidade da evidência dos alertas diante de
eventos sintéticos conhecidos?

**O que o simulador não faz.** Não estima probabilidade de acidente nem simula fisicamente
a condução. As categorias são definições experimentais, não recomendações de segurança.

## 1. Quatro elementos separados

| Elemento | Definição em SC1 | Código |
|---|---|---|
| **A. Situação gerada** | Sequência de estados comportamentais e contexto (velocidade, chuva, noite, trânsito, cinto) com durações reescaladas para T = 96 quadros (Δt = 10/96 s). Gera os 31 atributos `X` com as funções de estado e os sorteios do gerador histórico v7 | `sc1.build_situation` (instância isolada do v7) |
| **B. Escore de referência** | `ref(t) = clip(comportamental(t) + contexto(t), 0, 1)`. Sinal sintético de intensidade operacional; **não é probabilidade calibrada de colisão** | `Situation.reference` |
| **C. Previsão simulada** | Não há detector treinado. `p_sim(t) = clip(ref(t)·exposição_persona + ε_t·0.10·(1.2 − ω), 0, 1)`, com ε ~ N(0,1) pré-sorteado; sem atraso; disponível só quando o método executa | `generate_seed_sc1` |
| **D. Referência de comunicação** | Evento que exige aviso, intervalo de correspondência e regras de perda e repetição (§3), definidos **só** pela situação, antes de qualquer braço | `communication_reference(situation)` |

**Componente comportamental.** É a curva explícita da receita (§4), aplicada só no
segmento comportamental, sobre a base 0.05, com a cauda persistente dos críticos
(parâmetros explícitos, §4). É suavizada de forma **causal**: `comportamental(t)` é a média
de `curva(t−2), curva(t−1), curva(t)` (menos quadros no início do episódio). Consequências
medidas e testadas:
- nada sobe antes do onset (o histórico, com núcleo centrado, antecipava a subida em 1
  quadro);
- `comportamental(t)` depende só da curva até `t` (teste de perturbação do futuro);
- o pico de pulsos curtos cai em até cerca de 0.04 (C01: 1.00 → 0.96), como antes;
- a subida atrasa em média 1 quadro em relação ao núcleo centrado.

A curva antes da suavização é capturada na instância isolada do gerador, no ponto em que
o v7 a passa ao gerador de olhar (depois da cauda), sem consumir sorteios. Aplicar a ela
o núcleo centrado histórico reproduz bit a bit o `y_frame_clean` do E0 (testado), o que
confirma que a situação é a mesma e só a suavização mudou. Os campos de `meta` herdados do
gerador que medem cruzamentos (`onset_gap_*`, `detect_*`) continuam calculados sobre a
curva centrada histórica e não são usados pelo SC1.

**Contexto.** É aditivo, aplicado uma única vez, por quadro e depois da suavização:
- valores: chuva +0.10, noite +0.07, trânsito congestionado +0.12;
- esses valores são as magnitudes históricas do gerador, não calibradas;
- o contexto não entra no componente comportamental (testado).

Fica **fora do escore**, por escolha de escopo, sem alegação de validade empírica dos
demais termos:
- o termo histórico de cinto (+0.30), porque o próprio gerador o anota como gravidade de
  lesão;
- os acréscimos de evento do gerador (`event_risk_boost`), porque duplicariam a
  intensidade comportamental já codificada na curva.

**Exposição da persona.** O fator `risk_mod`, entre 0.80 e 1.32, multiplica o escore
inteiro, base e contexto inclusive (como no histórico). É uma hipótese sintética.

## 2. Categorias

| Categoria SC1 | Rótulo histórico | Definição experimental |
|---|---|---|
| Normal | `Normal` (N01–N03) | Condição de baixo risco, sem evento que exija aviso |
| Atenção | `Atencao` (A01–A03) | Contexto adverso ou risco aumentado, sem evento que exija aviso neste protocolo |
| Limítrofe | `Alerta` (L01–L03) | Sinal comportamental transitório de intensidade intermediária, sem aviso requerido; serve para testar sensibilidade excessiva e persistência |
| Crítico | `Critico` (C01–C10) | Evento definido previamente como exigindo aviso |

A necessidade de aviso é **atribuída pela categoria, antes da execução**. Intensidade
alta isolada não a determina. A duração não entra no critério, porque não separa as
categorias: C01 dura 13 quadros e L02 dura 15.

## 3. Contabilização dos alertas

| Situação do alerta | Classificação |
|---|---|
| 1º alerta em `[onset, fim do episódio)` de um episódio Crítico | **detecção**; atraso = (t − onset)·Δt |
| Alertas seguintes no mesmo intervalo | **repetição dentro do evento requerido**; não é falso alerta. É distinta da *redundância por classe* da guarda (mesma classe do alerta anterior), que é relatada à parte |
| Nenhum alerta no intervalo | **perda**; TTA efetivo = (T − onset)·Δt + 10 s (regra histórica); o atraso entre detectados é relatado à parte |
| Alerta em episódio Normal, Atenção ou Limítrofe, ou antes do onset de um Crítico | **alerta fora de evento requerido pelo protocolo**, decomposto por categoria |

Um alerta fora de evento requerido **não** é declarado inútil nem perigoso. O simulador
não tem modelo de desfecho que permita afirmar isso.

A resposta do motorista (sorteio pré-amostrado, probabilidade histórica com fadiga) só
modifica a possibilidade de realerta na guarda. Não altera a situação nem reduz o risco;
não há mitigação física nesta versão.

## 4. Parâmetros explícitos no lugar de `risk_target`

`risk_target` deixa de ser lido pelo SC1 como parâmetro da curva. A conversão por receita
está em `SC1_RECIPES.md` (gerada pelo código).

| Parâmetro | Significado | Valor |
|---|---|---|
| `BASE_LEVEL` | nível de base | 0.05 |
| `CONTEXT_TERMS` | patamar contextual aditivo por fator | chuva 0.10, noite 0.07, trânsito congestionado 0.12 |
| `PERSISTENT_CONTEXT` | condições que valem no episódio inteiro | chuva e noite |
| `event = None` | sem evento comportamental | N, A |
| `event.shape` | formato temporal | `bump`, `pulse`, `sine_spike`, `progressive` |
| `event.peak` | pico do componente comportamental, antes do contexto e da suavização | por receita |
| `event.spike` | degrau final de `sine_spike` | 0.15 |
| `event.peak_lo`, `peak_hi` | faixa do pico sorteado dos progressivos | por receita |
| `SMOOTHING_FRAMES` | suavização causal: média dos últimos k quadros | 3 |
| `tail.p` | probabilidade de cauda persistente após o último segmento (só críticos) | 0.30 |
| `tail.floor` | piso da cauda, sorteado | U(0.12, 0.24) |
| `tail.start_level` | nível mínimo de início da cauda; início = max(último valor do segmento, piso, `start_level`); decaimento linear até o piso | min(0.90, alvo histórico): 0.89–0.90 por receita |
| `tail.final_zone`, `tail.final_floor` | últimos quadros do episódio com piso sorteado | 6 quadros; U(0.16, 0.28) |
| onset, duração e transições | vêm dos estados da situação | por receita |

Validação: `validate_recipes()` rejeita chaves desconhecidas, evento declarado em receita
sem segmento, segmento sem evento declarado, e cauda ausente em crítico ou presente em
não crítico. Nenhum parâmetro é ignorado em silêncio.

**Cauda persistente.** No v7 os valores vinham de constantes globais e de `risk_target`.
No SC1 a função da instância isolada é substituída por uma que lê só `tail` da receita,
com os mesmos valores numéricos e os mesmos sorteios, na mesma ordem. Testes: identidade
com a função histórica em 200 sementes por receita; efeito do parâmetro (`p = 1` força a
cauda e o piso final); e identidade dos canais `X` com o histórico em toda receita fora de
L02/C02/C06/C10, o que só ocorre se a cauda for a mesma.

**Tabela de receitas.** `SC1_RECIPES.md` é gerada da sequência **executada**
(`sc1_sequence`, com chuva e noite persistentes), não da sequência histórica por bloco.
Um teste confere, para toda receita, o contexto por quadro implicado pela tabela contra
`context_level(X)` da situação gerada. A tabela inclui os parâmetros da cauda.

## 5. Decisões por receita

* **L02 (ajuste de rádio, 15 quadros, 48 km/h, urbano moderado).** Distração breve e
  leve.
  - O pico comportamental é 0.40, pela convenção alvo + 0.05 que L01 e L03 já realizam;
    o alvo declarado é 0.35.
  - O piso histórico de 0.75 não é mantido: colocaria a intensidade na faixa crítica e
    uma duração equivalente à de C01, o que tornaria o rótulo incoerente com a situação.
  - Sem aviso requerido. O que este sinal testa é a sensibilidade excessiva a uma
    excursão breve e moderada.
* **A01–A03.** Só `ESTADO_NORMAL`, sem comportamento anômalo inventado. O contexto da
  própria situação cria o patamar durante todo o episódio:
  - A01, chuva: 0.15;
  - A02, noite + trânsito congestionado: 0.24;
  - A03, chuva + noite: 0.22.

  Isso fica próximo dos alvos históricos 0.20, 0.18 e 0.22, sem os usar.
* **Normais com contexto.** N03 (noite) fica em 0.12; N01 e N02 em 0.05. A distinção
  para Atenção está na categoria atribuída à receita (contexto adverso pretendido) e,
  numericamente, no patamar: 0.12 < 0.15–0.24. Com a exposição da persona, os patamares
  de pessoas diferentes se sobrepõem; dentro de uma mesma persona a ordem se mantém.
* **Críticos.** Os parâmetros históricos são mantidos: são coerentes com a categoria e
  dão picos realizados de 0.96–1.00. Com contexto, saturam em 1.0 em 3–8% dos quadros do
  episódio (C02, C03, C07).

## 6. Integração

* **Relação entre atributos e escore.** Os atributos `X` vêm da situação. Os canais 9,
  10, 12, 13, 14, 29 e 30 (cinemática, precursor visual, olhar e faixa) seguem o
  **componente comportamental**, como no gerador histórico, e não o contexto.
  - As flags de contexto de `X` (canais 19, 20 e 23) definem o patamar contextual.
  - O `dx` do MHEG vem de `X`.
* **O que os braços acessam.** Só `dx` e `p_sim` (este quando executam). Categoria,
  onset, intervalo requerido e informação futura nunca chegam aos braços. O teste troca
  os rótulos e verifica que os alertas não mudam.
* **Canais aleatórios.** Receitas, situação (gerador), observação e resposta continuam
  separados; as mesmas realizações exógenas valem para todos os métodos.
  - Em relação ao histórico, a situação só muda na L02 (canais acoplados) e no sinal de
    noite das caudas de C02, C06 e C10.
  - Ruído e respostas são idênticos (testado).
* **Sementes.** As reservadas ao teste final (13001–13020) e à robustez (13101–13110)
  ficam travadas no código.

## 7. O que foi corrigido por coerência interna

1. **L02:** o piso do pico foi removido; o pico segue a convenção das outras
   limítrofes.
2. **Atenção:** o patamar contextual passa a existir; antes o alvo não tinha efeito e o
   escore era igual ao normal.
3. **Contexto:** passa a entrar no escore de referência, uma única vez. Antes era
   descartado.
4. **Chuva e noite** persistem no episódio. Antes, a noite desligava no bloco final de
   C02, C06 e C10.
5. **`risk_target` substituído** por parâmetros explícitos e validados.
6. **Termos de categoria e contabilização** declarados, com o nome "Limítrofe".
7. **Suavização causal** no lugar do núcleo centrado, que deixava o escore de referência
   subir 1 quadro antes do onset.
8. **Cauda persistente** com parâmetros explícitos por receita, mesmos valores e sorteios.
9. **Tabela de receitas** gerada do contexto efetivamente executado e testada contra ele.

## 8. O que continua sendo hipótese sintética (sensibilidade planejada)

| Hipótese | Alternativa registrada |
|---|---|
| Contexto aditivo ao comportamento | `max(comportamental, base + contexto)`, sem composição |
| Chuva e noite persistentes | flags por bloco, como no histórico (`PERSISTENT_CONTEXT = ()`) |
| Magnitudes de contexto (0.10, 0.07, 0.12) e base 0.05 | variar ±50% |
| L02 com pico 0.40 | limítrofe "excursão breve na faixa de alerta" (pico 0.55–0.60). Só é coerente se o protocolo adotar um critério explícito de persistência que também reavalie C01 (13 quadros) |
| Picos de L01 e L03 (0.43 e 0.45) | variar ±0.10 |
| Exposição da persona multiplica o escore inteiro | aplicar só ao componente comportamental |
| Ruído branco 0.10·(1.2 − ω), sem atraso | ganho 0.05/0.20, AR(1) e atraso de observação de 1–3 quadros |
| Intervalo de correspondência `[onset, fim do episódio)` | `[onset, fim do segmento + 2 s)` |
| Penalidade de perda de +10 s | relatar também o atraso só entre detectados (já previsto) |

## 9. O que mudou na dificuldade

Medido nas sementes de desenvolvimento 201–202, com suavização causal; sem braços. A
tabela completa está em `sc1/diagnostics/outputs/difficulty_table.md`.

* **Limítrofes continuam moderadas** (decisão mantida). L02: pico com persona, mediana
  0.85 → 0.46; episódios com `p_sim` ≥ 0.65 em algum quadro: 90% → 0%. L01 e L03 ficam
  como no histórico (medianas 0.49 e 0.52).
* **Atenção** fica acima do normal, mas `p_sim` nunca chega a 0.55.
* **Críticos.** Com contexto, mais tempo acima de 0.65 (+0.03 a +0.05 da fração de
  quadros). Com a suavização causal, o 1º cruzamento de 0.65 nos abruptos passa de 0.31 s
  para 0.42 s após o onset (mediana), porque a subida deixa de ser antecipada. Os
  progressivos cruzam 0.65 só 2.3–3.3 s após o onset.
* **Diagnóstico retrospectivo da amostra (AUC do máximo de `p_sim` no episódio
  inteiro).** Crítico contra Normal e Atenção: 1.000 já no E0 e no SC1; contra Limítrofe:
  0.972 → 1.000; Atenção contra Normal: 0.48 → 0.97.

  Leitura: esta medida olha o episódio completo, depois de terminado. Ela descreve que,
  nesta amostra, as intensidades máximas das categorias não se sobrepõem. **Não**
  demonstra que a detecção causal seja trivial. Um método precisa decidir no instante t
  só com o passado, sob ruído, atraso de subida (progressivos cruzam 0.65 2–3 s após o
  onset), computação seletiva, guarda com estado entre episódios e orçamento por viagem.
  O piloto (§11) mostra que, nesta amostra, perdas e atrasos dependem desses elementos.

  Também não é um defeito a corrigir pelo resultado dos braços. A sobreposição entre
  categorias é uma propriedade do contrato; a alternativa da L02 no §8 continua
  registrada como sensibilidade, não adotada.

## 10. O que precisa ser congelado antes de comparar métodos

1. Este contrato e a versão do código, com hash.
2. As regras de §3: detecção, perda, repetição dentro do evento, redundância por classe e
   alertas fora de evento requerido por categoria.
3. As métricas e suas definições: recall geral e por regime; atraso entre detectados; TTA
   efetivo com perdas; alertas por viagem e por categoria; repetições dentro do evento;
   redundância por classe; SAR numa janela externa única para todos os braços; idade e
   proveniência dos valores dominantes; execuções, pedidos de refresh e execuções
   líquidas.
4. A unidade de inferência (cluster persona × semente), os intervalos pareados e as
   margens.
5. O papel de B e de A_max, definidos sem usar o resultado de A2.
6. Os parâmetros do MHEG (τΔ, τH, max_skip): recalibrados em desenvolvimento por regra
   declarada, ou congelados. τΔ foi calibrado em E0, e τH, num escore sem contexto.
7. As famílias de métodos, o orçamento de busca igual entre elas e a regra de seleção.
8. As sementes: desenvolvimento 12001–12010; teste 13001–13020, executado uma única vez;
   robustez 13101–13110.
9. Quais alternativas do §8 entram como sensibilidade pré-declarada.

## 11. Piloto em desenvolvimento

Executado nas sementes 12001–12005, sem busca, com as configurações congeladas do E10
(τΔ e τH do MHEG calibrados no E0 histórico, não recalibrados). Resultados, braços de
condição equivalente e diferenças remanescentes em `sc1/pilot/SC1_PILOT_REPORT.md`.
Nenhuma conclusão sobre os métodos é tirada do piloto.
