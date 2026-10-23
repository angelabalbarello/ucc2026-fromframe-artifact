# R1 — Primeira entrega: diagnóstico, ambiente revisado, testes, piloto e custo

Data: 23/10/2026. Trabalho experimental na branch local `experimental/r1-sim-revision`,
criada a partir do commit `dc16362`. Nenhum arquivo congelado, resultado, manuscrito ou
artefato histórico foi alterado. Todo o código novo está em `r1/`, fora de `artifact/`.
Não foi misturado com Ad Hoc Networks nem com E12/E13.

## 1. O que foi feito

| Entregável | Arquivo |
|---|---|
| Hashes da referência histórica | `r1/REFERENCE_HASHES.sha256` (22 arquivos congelados) |
| Diagnóstico do contrato (medido na semente de desenvolvimento 201) | `r1/diagnostics/contract_diagnostics.py` → `contract_diag_seed201.json` |
| Especificação do contrato e do ambiente revisado | `r1/docs/R1_SPEC.md` |
| Ponte experimental com ambientes E0–E4 | `r1/sim/scenarios_r1.py` |
| Testes de propriedades da especificação (11, todos passam) | `r1/tests/test_r1_contract.py` |
| Piloto: braços originais sem retuning, sementes de desenvolvimento 201–205 | `r1/pilot/run_pilot.py`, `analyze_pilot.py` → `pilot_summary.{md,json}` |

## 2. Diagnóstico em uma página

* **A. L02.** Alvo declarado 0,35, mas o pico latente é 0,73: o piso de 0,75 de
  `peak_then_drop` se sobrepõe ao alvo. Em v7.1 o pico vai a 0,39.
* **B. Atenção.** A01–A03 não têm segmento de evento. A curva da receita nunca é
  aplicada, e o latente fica em 0,05, igual ao das receitas normais. Os alvos de
  0,18–0,22 não têm efeito.
* **C. Saída contextualizada descartada.** O gerador calcula `y_frame_obs`, que soma
  contexto (chuva, noite, trânsito, cinto) e eventos, e a ponte E10 a descarta.
  - Nas receitas de atenção, ela dá 0,15, 0,24 e 0,22: realiza os alvos e a faixa
    "0,10–0,25" do cabeçalho do gerador.
  - Ela também soma +0,30 por falta de cinto ao episódio inteiro de C03 e C07, levando
    o risco antes do onset a cerca de 0,45, e satura os críticos em 1,0. O próprio
    gerador anota que o termo de cinto mede gravidade de lesão, não probabilidade de
    colisão.
* **D. Composição.** A executada é 6/2/2/1/1 por viagem; a descrita era
  50/15/15/10/10.
  - Rótulos: só "Critico" exige alerta; "Alerta" (L01–L03) e "Atencao" contam como não
    críticos.
  - Onset = primeiro quadro fora de `ESTADO_NORMAL`, independente do escore.
  - Os rótulos não dependem da previsão nem do braço (testado).
* **`risk_target`** não tem um significado único: é nível, pico mínimo ou pico sorteado,
  conforme a família, e só atua dentro de segmentos de evento. Foi registrada a hipótese
  H-target (alvo = pico pretendido), com sensibilidade planejada.
* **Atributos.** Mudar a curva muda também os canais 9, 10, 12, 13, 14, 29 e 30, porque
  o gerador deriva cinemática, olhar e faixa da curva limpa. Os testes confirmam que
  todos os sorteios aleatórios permanecem idênticos.

## 3. Ambientes

| Ambiente | Definição |
|---|---|
| E0 | original; reproduz o E10 bit a bit |
| E1 | só A (= análise de sensibilidade do artigo) |
| **E2** | A + C sem cinto (primário proposto); resolve B pela via que o próprio gerador define |
| E3 | A + saída contextualizada completa |
| E4 | C sem A |

## 4. Piloto (desenvolvimento, sem retuning; 60 clusters por ambiente)

Configurações congeladas do E10. SAR em janela externa uniforme de 12 quadros.
Diferenças pareadas contra A1, média de cluster com IC 95% normal.

**Controle de reprodução.** Em E0, o A2 produz 2,4967 alertas/viagem, igual à candidata
44 do desenvolvimento congelado.

| Amb. | Braço | Recall | TTA_ef (s) | FAR/viagem | Alertas/viagem | Exec./viagem | Δrecall vs A1 [IC95] | ΔTTA vs A1 [IC95] | Admissível? |
|---|---|---|---|---|---|---|---|---|---|
| E0 | A1 | 0,834 | 3,97 | 0,875 | 2,893 | 368,6 | ref. | ref. | — |
| E0 | A2 | 0,840 | 4,29 | 0,362 | 2,497 | 368,9 | +0,005 [−0,026; +0,037] | +0,32 [−0,14; +0,78] | sim |
| E0 | A3 | 0,821 | 4,54 | 0,346 | 2,563 | 368,6 | −0,013 [−0,046; +0,019] | +0,57 [+0,10; +1,04] | não |
| E1 | A1 | 0,920 | 2,68 | 0,434 | 2,698 | 368,9 | ref. | ref. | — |
| E1 | A2 | 0,885 | 3,53 | 0,003 | 2,343 | 369,2 | −0,034 [−0,064; −0,005] | +0,84 [+0,42; +1,27] | não |
| **E2** | A1 | 0,906 | 2,79 | 0,409 | 2,754 | 508,6 | ref. | ref. | — |
| **E2** | A1+F | 0,917 | 2,63 | 0,417 | 2,734 | 508,9 | +0,011 [+0,006; +0,015] | −0,17 [−0,23; −0,10] | não (G3, G4) |
| **E2** | A2 | 0,887 | 3,43 | 0,002 | 2,433 | 508,9 | −0,019 [−0,047; +0,009] | +0,64 [+0,23; +1,05] | não (G1 e G2, abruptos) |
| **E2** | A3 | 0,862 | 3,81 | 0,001 | 2,517 | 508,6 | −0,045 [−0,072; −0,017] | +1,02 [+0,62; +1,42] | não |
| E3 | A1 | 0,801 | 4,29 | 0,755 | 2,857 | 514,1 | ref. | ref. | — |
| E3 | A2 | 0,872 | 3,48 | 0,032 | 2,545 | 514,5 | +0,070 [+0,037; +0,104] | −0,81 [−1,33; −0,29] | não (G3) |
| E4 | A1 | 0,818 | 4,15 | 0,836 | 2,909 | 508,3 | ref. | ref. | — |
| E4 | A2 | 0,842 | 4,19 | 0,349 | 2,574 | 508,6 | +0,025 [−0,005; +0,055] | +0,04 [−0,40; +0,48] | não (G3) |

A tabela completa, com A0, recall por regime, atraso entre detectados, redundância, SAR
e falsos alertas por categoria, está em `r1/pilot/pilot_summary.md`.

**Leituras (desenvolvimento; nada aqui é resultado de teste):**
1. **O efeito de ambiente domina.** Com as mesmas configurações:
   - A1 e A2 mudam muito entre E0 e E2.
   - A admissibilidade congelada do A2 só vale em E0. Em E1, E2, E3 e E4 o A2 congelado
     falha: em latência e recall nos abruptos (E1, E2) ou no orçamento (E3, E4).
2. **Falsos alertas.**
   - Todos recaem sobre as receitas limítrofes; com o contexto (E2), as de atenção
     continuam sem alerta.
   - Em E3, o termo de cinto cria falsos alertas antes do onset em C03 e C07: 0,32 por
     viagem no A1.
   - A vantagem de FAR do A2 (cerca de −0,4 por viagem) persiste em todos os ambientes.
3. **Custo.** O latente contextual (E2, E3, E4) aumenta as execuções do detector de
   369 para 509 por viagem (+38%) em **todos** os braços.
   - Causa provável: o portão de entropia (τH = 0,60 bit, ou seja, p entre 0,146 e
     0,854) passa a disparar nos episódios de atenção.
   - É uma interação entre ambiente e configuração do MHEG, que foi calibrado em E0.
4. **Comparadores.** O A1+F (reúso/idade + refresh) melhora pouco o A1: +0,011 de
   recall e −0,17 s, sem alterar FAR nem carga.
5. **No ambiente revisado primário (E2), o compromisso é claro.** O A2 congelado tem:
   - menos falsos alertas e menos carga;
   - pior latência (+0,64 s) e recall um pouco menor que o A1, sobretudo nos abruptos.

   A pergunta para a etapa de mecanismos passa a ser se o atraso vem da própria
   mediação (janela W, persistência sobre cópias, relógio da guarda) ou da configuração
   escolhida em E0.

## 5. Custo computacional da continuação (CPU, 2 núcleos, sem GPU)

Medido: cerca de 29 s por par ambiente × semente para 5 braços (cerca de 6 s por braço e
semente), mais geração.

| Etapa | Estimativa (2 núcleos) |
|---|---|
| Ablações de mecanismo, uma por vez (≈ 8 variantes × 10 sementes de desenvolvimento, E2) | ≈ 10–15 min |
| Busca de configuração com orçamento igual: mediação (162 candidatas) e salvaguarda (162) × 10 sementes | ≈ 3–4 h |
| Avaliação final única: 20 sementes novas × ≈ 8 braços × 2 ambientes | ≈ 15–20 min |
| Robustez (10 sementes) e curvas de compromisso | ≈ 20 min |

Total ≈ 4–5 h de CPU. Não há custo pago nem GPU, mas é processamento prolongado. Por
isso paro aqui, conforme a regra do prompt.

## 6. Sementes propostas para R1

Já usadas no seu repositório, em todas as branches:
- E9: 101–105, 1001–1020 e 2011–2015.
- E10/E11: 201–205, 3001–3020, 5001–5010, 6001–6010 e 7001–7010.
- E12: 8001–8010, 9001–9020, 9101–9110 e 9501–9510.
- E13: 10001–10010, 11001–11020, 11101–11110 e 11501–11510.

Nenhuma ocorrência de 12000–13199 foi encontrada. Proposta:

| Uso | Sementes |
|---|---|
| Desenvolvimento R1 | 12001–12010 (a faixa 201–205 continua só como piloto) |
| Teste final (executado uma única vez) | 13001–13020 |
| Robustez | 13101–13110 |

## 7. Decisões que dependem de você antes de continuar

1. **Ambiente primário.** Adotar E2 (alvo como pico pretendido; contexto sem o termo de
   cinto), com E1 e E3 como sensibilidades? A exclusão do cinto se apoia só na anotação
   do próprio gerador.
2. **Rótulo das receitas "Alerta".** Manter o critério do E10 (alerta em L é falso
   alerta), com uma análise de sensibilidade que os trata como neutros? Ou o contrato
   deve tratá-los de outro modo desde o início?
3. **B e A_max no novo protocolo.** Proposta, sem usar o resultado do A2:
   - B = 2,5 mantido como restrição de engenharia herdada, só pela continuidade;
   - curvas de compromisso relatadas para B entre 2,0 e 3,0;
   - A_max na grade de busca, com os mesmos valores para a família da mediação e para a
     da salvaguarda.
4. **MHEG.** O τH foi calibrado em E0 e eleva o custo em E2. Ele entra na busca, igual
   para todas as famílias, ou fica congelado (com o aumento de custo relatado como
   efeito do ambiente)?
5. **Autorização para as cerca de 4–5 h de CPU** (busca em desenvolvimento e teste único).
