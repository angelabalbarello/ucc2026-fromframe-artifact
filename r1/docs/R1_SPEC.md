# R1 — Contrato do simulador e especificação do ambiente revisado

Versão experimental, separada do artigo UCC 2026. Não substitui nenhum resultado publicado.
Referência histórica: branch `release/v1.0.0`, commit `dc16362`; hashes dos arquivos
congelados em `r1/REFERENCE_HASHES.sha256`. Diagnósticos medidos na semente de
desenvolvimento 201 (`r1/diagnostics/contract_diag_seed201.json`).

## 1. Contrato atual (diagnóstico do código original)

| Elemento | No código original | Observação |
|---|---|---|
| Escore latente de risco | `y_frame_clean`: curva da receita aplicada **só nos segmentos de evento** (estados ≠ `ESTADO_NORMAL`), sobre a base 0.05, suavizada em 3 quadros (`generate_episode`) | Escore sintético em [0, 1]; não é probabilidade calibrada de colisão |
| Escore contextualizado | `y_frame_obs`: `apply_motion_guard(clip(base + context_risk_boost + event_risk_boost))`. Contexto: chuva +0.10, noite +0.07, trânsito congestionado +0.12, **sem cinto em movimento +0.30**. Evento: celular em velocidade, cinemática, giroscópio | Calculado pelo gerador e **descartado** pela ponte E10 (`scenarios.py` usa a 3ª saída, `y_frame_clean`) |
| Modificador da persona | `p_true = clip(latente · risk_mod)`, com `risk_mod` entre 0.80 e 1.32 | Multiplica também a base e o contexto |
| Atributos observáveis | `X` com 31 colunas por quadro. Canais 9, 10, 12, 13, 14, 29 e 30 derivam da curva limpa (medido: são os únicos que mudam quando a curva muda) | Entram só no `dx` do MHEG |
| Previsão do "detector" | `p_obs = clip(p_true + ε · 0.10 · (1.2 − ω))`; não há detector treinado | O braço vê `p_obs` só quando o MHEG executa |
| Rótulo de referência | `categoria` da receita (Normal/Atencao/Alerta/Critico) e onset = 1º quadro fora de `ESTADO_NORMAL` | Independe da previsão e do braço (testado) |
| Evento que exige alerta | `categoria == "Critico"` e onset ≥ 0; detectado se houver alerta no onset ou depois dele, dentro do episódio | O gerador também calcula `detectable_start_{035,045,055}` (1º cruzamento da curva limpa), que o E10 não usa |
| Falso alerta | Alerta em episódio não crítico ou antes do onset de um crítico | Receitas "Alerta" (L01–L03) contam como não críticas |
| Rótulo de episódio do gerador | 2ª saída (`y_ep_sev = 0.7·média + 0.3·p95` da curva limpa) | Não usado pelo E10 |

**Significado pretendido das categorias, segundo o cabeçalho do gerador (seção 9):**
- *Atenção*: só `ESTADO_NORMAL` com contexto adverso; "espera-se max_prob ≈ 0.10–0.25".
- *Alerta (limítrofe)*: comportamentos conhecidos em grau intermediário; "max_prob ≈ 0.30–0.55".
- *Ordem pretendida*: Normal < Atenção < Alerta < Crítico.

**Significado de `risk_target` no código: não é único.**
- `flat_low`: nível = 0.8·alvo.
- `low_bump`: pico = max(0.35, alvo + 0.05).
- `peak_then_drop`: pico = max(0.75, alvo + 0.05).
- `sine_then_spike`: pico = max(0.7, alvo) + 0.15.
- `step_then_decay_low`: max(0.55, alvo + 0.05).
- Progressivos: pico sorteado em U(max(0.78, alvo − 0.08), max(0.95, alvo)).

Em todos os casos o alvo só atua dentro de segmentos de evento (sonda em
`05_saidas_detalhadas/geradas_2026-10-23/curve_family_probe.csv` do pacote de auditoria).

**Intensidade, duração, contexto e onset:**
- *Intensidade*: vem de `risk_target` e da família.
- *Duração*: vem de `sequence`, reescalada para T = 96.
- *Contexto*: entra em X e só no escore contextualizado.
- *Onset*: definido pelos estados, não pelo escore.

### Divergências medidas (semente 201, mediana do pico)

| Item | Original (E0) | Contrato pretendido |
|---|---|---|
| A. L02 (alvo 0.35, `peak_then_drop`) | latente 0.73 (piso 0.75) | 0.30–0.55 |
| B. A01–A03 (alvos 0.20/0.18/0.22) | latente 0.05 (sem segmento) | 0.10–0.25 |
| C. Saída contextualizada | descartada | A01 0.15, A02 0.24, A03 0.22 — realiza os alvos de atenção; satura críticos em 1.0; C03/C07 recebem +0.30 de cinto no episódio inteiro (0.45 antes do onset) |
| D. Composição | descrita como 50/15/15/10/10 | executada como 6/2/2/1/1 por viagem |

Outras observações registradas e **não alteradas**:
- O sinal de rodovia nunca é ligado (chave `highway` contra `is_highway`).
- O sinal urbano nunca é desligado.
- Nenhum dos dois entra no risco.

## 2. Contrato adotado para R1 (hipóteses registradas)

* **H-target.** `risk_target` é o **pico pretendido** do risco latente do evento.
  - Base: o mapeamento OR → alvo do cabeçalho do gerador e as faixas esperadas por
    categoria.
  - Não há fundamentação empírica além disso.
  - Sensibilidade: E1 (apenas A) contra E0.
* **H-context.** O risco latente que alimenta a observação inclui o contexto ambiental
  (chuva, noite, trânsito congestionado) como o gerador já o define. Isso realiza a
  categoria Atenção sem criar curvas novas.
  - O termo de cinto é **excluído**: o próprio gerador o anota como gravidade de lesão,
    não probabilidade de colisão.
  - `event_risk_boost` também é excluído: ele duplica a intensidade comportamental já
    codificada na curva.
  - Sensibilidade: E3 (saída contextualizada completa do gerador).
* **H-labels.** Os rótulos e a regra de métrica do E10 são mantidos:
  - só Crítico exige alerta;
  - Alerta e Atenção contam como não críticos;
  - a composição executada 6/2/2/1/1 é mantida.

  Os falsos alertas são decompostos por categoria para que o leitor veja onde recaem.
  Sensibilidade planejada: alertas em receitas "Alerta" tratados como neutros.
* **Fora de escopo.** Não há novo simulador nem detector treinado. As escolhas acima
  são as menores que tornam o latente coerente com o contrato declarado no próprio
  gerador.

## 3. Ambientes

| Ambiente | Gerador | Latente | Uso |
|---|---|---|---|
| E0 | v7 | `y_frame_clean` | referência histórica (reproduz E10 bit a bit) |
| E1 | v7.1 | `y_frame_clean` | só A (= análise de sensibilidade do artigo) |
| **E2** | v7.1 | `guarda(clip(y_clean + contexto sem cinto))` | **ambiente revisado primário (A + B/C)** |
| E3 | v7.1 | `y_frame_obs` completo do gerador | sensibilidade de C |
| E4 | v7 | como E2 | efeito de C sem A |

Canais aleatórios: receitas, gerador, observação e resposta permanecem independentes e
idênticos entre ambientes. Os atributos acoplados ao risco só mudam na L02 (E0 contra
E1). Tudo isso é testado em `r1/tests/test_r1_contract.py`, com 11 testes:
- reprodução bit a bit de E0;
- independência dos canais aleatórios;
- rótulos e onset independentes da observação;
- limites do latente;
- efeito de A só na L02 e monotonicidade do alvo;
- contexto na Atenção e ausência de cinto;
- duração e onset preservados;
- ausência de vazamento de rótulo para os braços.

## 4. Separação entre ambiente, configuração e mecanismo (plano)

1. **Ambiente:** braços originais com as configurações congeladas do E10, sem retuning,
   em E0–E4, só nas sementes de desenvolvimento.
2. **Mecanismo:** uma alteração por vez na mediação, em desenvolvimento, no ambiente E2:
   - proveniência dos valores dominantes (top-k e pico);
   - persistência por computações distintas em vez de cópias;
   - relógio dos intervalos e do fechamento;
   - interação entre refresh e janela.
3. **Configuração:** busca com orçamento igual para a família da mediação e para a
   família da salvaguarda, nos mesmos dados de desenvolvimento.
4. **Teste:** sementes novas, congeladas antes de qualquer execução e rodadas uma única
   vez (protocolo em `r1/docs/R1_PROTOCOL.md`, a congelar antes do teste).
