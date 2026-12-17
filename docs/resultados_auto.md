# Resultados gerados automaticamente

> Gerado por `python -m sudoku.analysis`. Não editar à mão.

Execuções: 720 · métodos: ltn, lbm, ltn+maxsat, lbm+maxsat, ltn+maxsat:random, ltn+maxsat:greedy, lbm+maxsat:random, lbm+maxsat:greedy · sementes: [0, 1, 2] · tabuleiros: 30

## 1. Resumo por dificuldade e método

| difficulty | method | execucoes | resolvidos | taxa | tempo_medio_s | viol_residuais | reparos |
|---|---|---|---|---|---|---|---|
| easy | ltn | 30 | 30 | 1.000 | 2.360 | 0.000 | 0.000 |
| easy | lbm | 30 | 30 | 1.000 | 0.083 | 0.000 | 0.000 |
| easy | ltn+maxsat | 30 | 30 | 1.000 | 1.472 | 0.000 | 0.000 |
| easy | lbm+maxsat | 30 | 30 | 1.000 | 0.087 | 0.000 | 0.000 |
| easy | ltn+maxsat:random | 30 | 30 | 1.000 | 0.815 | 0.000 | 0.000 |
| easy | ltn+maxsat:greedy | 30 | 30 | 1.000 | 0.738 | 0.000 | 0.000 |
| easy | lbm+maxsat:random | 30 | 30 | 1.000 | 0.088 | 0.000 | 0.000 |
| easy | lbm+maxsat:greedy | 30 | 30 | 1.000 | 0.089 | 0.000 | 0.000 |
| medium | ltn | 30 | 25 | 0.833 | 9.501 | 2.067 | 0.000 |
| medium | lbm | 30 | 27 | 0.900 | 0.506 | 1.300 | 0.000 |
| medium | ltn+maxsat | 30 | 27 | 0.900 | 15.284 | 1.200 | 0.800 |
| medium | lbm+maxsat | 30 | 30 | 1.000 | 0.474 | 0.000 | 0.100 |
| medium | ltn+maxsat:random | 30 | 27 | 0.900 | 14.219 | 1.200 | 0.800 |
| medium | ltn+maxsat:greedy | 30 | 27 | 0.900 | 14.162 | 1.200 | 0.800 |
| medium | lbm+maxsat:random | 30 | 30 | 1.000 | 0.505 | 0.000 | 0.100 |
| medium | lbm+maxsat:greedy | 30 | 30 | 1.000 | 0.469 | 0.000 | 0.100 |
| hard | ltn | 30 | 23 | 0.767 | 13.295 | 3.000 | 0.000 |
| hard | lbm | 30 | 27 | 0.900 | 1.008 | 0.967 | 0.000 |
| hard | ltn+maxsat | 30 | 25 | 0.833 | 17.406 | 2.000 | 0.933 |
| hard | lbm+maxsat | 30 | 30 | 1.000 | 0.966 | 0.000 | 0.100 |
| hard | ltn+maxsat:random | 30 | 25 | 0.833 | 18.578 | 2.000 | 0.933 |
| hard | ltn+maxsat:greedy | 30 | 25 | 0.833 | 18.404 | 2.000 | 0.933 |
| hard | lbm+maxsat:random | 30 | 30 | 1.000 | 0.923 | 0.000 | 0.100 |
| hard | lbm+maxsat:greedy | 30 | 30 | 1.000 | 0.940 | 0.000 | 0.100 |

### Tabelas no formato do ANALISE.md (§2.1–2.3)

### 2.1 Tabuleiros fáceis

| Método | Resolvidos | Tempo (s) | Violações residuais |
|---|---|---|---|
| LTN | 30/30 | 2.36 | 0.00 |
| LBM | 30/30 | 0.08 | 0.00 |
| LTN + MaxSAT(degree) | 30/30 | 1.47 | 0.00 |
| LBM + MaxSAT(degree) | 30/30 | 0.09 | 0.00 |

### 2.2 Tabuleiros médios

| Método | Resolvidos | Tempo (s) | Violações residuais |
|---|---|---|---|
| LTN | 25/30 | 9.50 | 2.07 |
| LBM | 27/30 | 0.51 | 1.30 |
| LTN + MaxSAT(degree) | 27/30 | 15.28 | 1.20 |
| LBM + MaxSAT(degree) | 30/30 | 0.47 | 0.00 |

### 2.3 Tabuleiros difíceis

| Método | Resolvidos | Tempo (s) | Violações residuais |
|---|---|---|---|
| LTN | 23/30 | 13.29 | 3.00 |
| LBM | 27/30 | 1.01 | 0.97 |
| LTN + MaxSAT(degree) | 25/30 | 17.41 | 2.00 |
| LBM + MaxSAT(degree) | 30/30 | 0.97 | 0.00 |


### Heurísticas do MaxSAT (§2.4)

| Solver | Heurística | execuções | resolvidas | reparos (todas) | tempo s (todas) | execuções com reparo | reparos (com reparo) | tempo s (com reparo) | pistas alteradas (com reparo) |
|---|---|---|---|---|---|---|---|---|---|
| LTN | degree | 90 | 82 | 0.58 | 11.39 | 12 | 4.33 | 75.33 | 3.00 |
| LTN | random | 90 | 82 | 0.58 | 11.20 | 12 | 4.33 | 77.95 | 3.00 |
| LTN | greedy | 90 | 82 | 0.58 | 11.10 | 12 | 4.33 | 77.59 | 3.00 |
| LBM | degree | 90 | 90 | 0.07 | 0.51 | 6 | 1.00 | 3.89 | 1.00 |
| LBM | random | 90 | 90 | 0.07 | 0.51 | 6 | 1.00 | 3.94 | 1.00 |
| LBM | greedy | 90 | 90 | 0.07 | 0.50 | 6 | 1.00 | 3.85 | 1.00 |

Tabuleiros sem solução (R1–R4 + pistas inconsistentes): [10, 20]; com mais de uma solução: [21].

## 2. Pergunta 1 — solução idêntica? (células diferentes)

| board_idx | difficulty | seed 0 | seed 1 | seed 2 | identica_em_todas |
|---|---|---|---|---|---|
| 0 | easy | 0 | 0 | 0 | True |
| 1 | easy | 0 | 0 | 0 | True |
| 2 | easy | 0 | 0 | 0 | True |
| 3 | easy | 0 | 0 | 0 | True |
| 4 | easy | 0 | 0 | 0 | True |
| 5 | easy | 0 | 0 | 0 | True |
| 6 | easy | 0 | 0 | 0 | True |
| 7 | easy | 0 | 0 | 0 | True |
| 8 | easy | 0 | 0 | 0 | True |
| 9 | easy | 0 | 0 | 0 | True |
| 10 | medium | 4 | 7 | 6 | False |
| 11 | medium | 0 | 0 | 0 | True |
| 12 | medium | 1 | 0 | 1 | False |
| 13 | medium | 0 | 0 | 0 | True |
| 14 | medium | 0 | 0 | 0 | True |
| 15 | medium | 0 | 0 | 0 | True |
| 16 | medium | 0 | 0 | 0 | True |
| 17 | medium | 0 | 0 | 0 | True |
| 18 | medium | 0 | 0 | 0 | True |
| 19 | medium | 0 | 0 | 0 | True |
| 20 | hard | 7 | 5 | 6 | False |
| 21 | hard | 0 | 11 | 0 | False |
| 22 | hard | 0 | 0 | 0 | True |
| 23 | hard | 0 | 0 | 0 | True |
| 24 | hard | 0 | 0 | 0 | True |
| 25 | hard | 0 | 0 | 0 | True |
| 26 | hard | 0 | 0 | 0 | True |
| 27 | hard | 0 | 0 | 0 | True |
| 28 | hard | 0 | 0 | 0 | True |
| 29 | hard | 1 | 1 | 1 | False |

| difficulty | pares | identicos | celulas_dif_media |
|---|---|---|---|
| easy | 30 | 30 | 0.000 |
| medium | 30 | 25 | 0.633 |
| hard | 30 | 23 | 1.067 |

## 3. Pergunta 2 — tempo médio (s)

| dificuldade | tempo_ltn | tempo_lbm | mais_rapido | razao_lbm/ltn |
|---|---|---|---|---|
| easy | 2.360 | 0.083 | LBM | 0.035 |
| medium | 9.501 | 0.506 | LBM | 0.053 |
| hard | 13.295 | 1.008 | LBM | 0.076 |
| todos | 8.385 | 0.532 | LBM | 0.063 |

## 4. Pergunta 3 — estabilidade entre sementes

Variância populacional entre as sementes, média sobre os tabuleiros de cada dificuldade.

| metodo | dificuldade | var_tempo_media | var_viol_media | tabuleiros_com_solucao_variavel | de | seeds |
|---|---|---|---|---|---|---|
| ltn | easy | 0.465 | 0.000 | 0 | 10 | 3 |
| ltn | medium | 43.163 | 5.156 | 2 | 10 | 3 |
| ltn | hard | 43.698 | 0.800 | 2 | 10 | 3 |
| lbm | easy | 0.026 | 0.000 | 0 | 10 | 3 |
| lbm | medium | 0.062 | 7.267 | 1 | 10 | 3 |
| lbm | hard | 0.852 | 6.422 | 2 | 10 | 3 |

## 5. Pergunta 4 — matriz de concordância

(contagem sobre pares tabuleiro × semente)

| LTN \ LBM | LBM resolveu | LBM falhou |
|---|---|---|
| LTN resolveu | 78 | 0 |
| LTN falhou | 6 | 6 |

Quando ambos resolvem (78 pares), 78 deram exatamente o mesmo tabuleiro.

## 6. Pergunta 5 — violações por regra (execuções falhas)

| metodo | execucoes_falhas | R1 | R2 | R3 | R4 | R1_% | R2_% | R3_% | R4_% |
|---|---|---|---|---|---|---|---|---|---|
| ltn | 12 | 0 | 52 | 46 | 54 | 0.0 | 34.2 | 30.3 | 35.5 |
| lbm | 6 | 14 | 16 | 24 | 14 | 20.6 | 23.5 | 35.3 | 20.6 |
