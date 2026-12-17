# Traces do MaxSAT repair (gerado por `python -m scripts.maxsat_trace`)

Os tempos variam por máquina; violações, células resetadas e soluções são reproduzíveis com a mesma semente. O MaxSAT conta as violações no tabuleiro *decodificado* (argmax por célula, cláusulas R1–R4).

### Caso 1 — LBM + MaxSAT, tabuleiro sem solução (médio)

Tabuleiro #10 (medium), solver LBM, semente 0. MaxSAT: `max_iter=10`, `k_reset=1`, cláusulas R1–R4.

Tabuleiro inicial:

```
. . . 1
3 . . .
. 2 . .
. . 3 .
```

Trace do LBM (iteração 0 do laço, igual para as 3 heurísticas):

| reinício | passo | energia | violações |
|---|---|---|---|
| 0 | 0 | 36 | 36 |
| 0 | 5000 | 8 | 8 |
| 0 | 10000 | 6 | 6 |
| 0 | 15000 | 6 | 6 |
| 0 | 20000 | 6 | 6 |
| 1 | 0 | 40 | 40 |
| 1 | 5000 | 12 | 12 |
| 1 | 10000 | 6 | 6 |
| 1 | 15000 | 6 | 6 |
| 1 | 20000 | 6 | 6 |
| 2 | 0 | 40 | 40 |
| 2 | 5000 | 6 | 6 |
| 2 | 10000 | 6 | 6 |
| 2 | 15000 | 6 | 6 |
| 2 | 20000 | 6 | 6 |

**MaxSAT — degree**

| iter | violações (R1–R4) | células resetadas |
|---|---|---|
| 0 | 25 | [(2, 1)] |
| 1 | 0 | — |

Resolvido=True, reparos=1, pistas alteradas=1.

**MaxSAT — random**

| iter | violações (R1–R4) | células resetadas |
|---|---|---|
| 0 | 25 | [(4, 3)] |
| 1 | 0 | — |

Resolvido=True, reparos=1, pistas alteradas=1.

**MaxSAT — greedy**

| iter | violações (R1–R4) | células resetadas |
|---|---|---|
| 0 | 25 | [(2, 1)] |
| 1 | 0 | — |

Resolvido=True, reparos=1, pistas alteradas=1.

Comparação das heurísticas neste tabuleiro:

| heurística | resolvido | reparos | pistas alteradas | células resetadas (ordem) |
|---|---|---|---|---|
| degree | True | 1 | 1 | [(2, 1)] |
| random | True | 1 | 1 | [(4, 3)] |
| greedy | True | 1 | 1 | [(2, 1)] |

Solução final (degree):

```
2 3 4 1
1 4 2 3
3 2 1 4
4 1 3 2
```

### Caso 2 — LBM + MaxSAT, tabuleiro sem solução (difícil)

Tabuleiro #20 (hard), solver LBM, semente 0. MaxSAT: `max_iter=10`, `k_reset=1`, cláusulas R1–R4.

Tabuleiro inicial:

```
. . . 2
1 . . .
. . 3 .
. . 4 .
```

Trace do LBM (iteração 0 do laço, igual para as 3 heurísticas):

| reinício | passo | energia | violações |
|---|---|---|---|
| 0 | 0 | 34 | 34 |
| 0 | 5000 | 6 | 6 |
| 0 | 10000 | 6 | 6 |
| 0 | 15000 | 6 | 6 |
| 0 | 20000 | 6 | 6 |
| 1 | 0 | 45 | 45 |
| 1 | 5000 | 6 | 6 |
| 1 | 10000 | 4 | 4 |
| 1 | 15000 | 4 | 4 |
| 1 | 20000 | 4 | 4 |
| 2 | 0 | 38 | 38 |
| 2 | 5000 | 4 | 4 |
| 2 | 10000 | 4 | 4 |
| 2 | 15000 | 4 | 4 |
| 2 | 20000 | 4 | 4 |

**MaxSAT — degree**

| iter | violações (R1–R4) | células resetadas |
|---|---|---|
| 0 | 21 | [(1, 4)] |
| 1 | 0 | — |

Resolvido=True, reparos=1, pistas alteradas=1.

**MaxSAT — random**

| iter | violações (R1–R4) | células resetadas |
|---|---|---|
| 0 | 21 | [(3, 3)] |
| 1 | 0 | — |

Resolvido=True, reparos=1, pistas alteradas=1.

**MaxSAT — greedy**

| iter | violações (R1–R4) | células resetadas |
|---|---|---|
| 0 | 21 | [(1, 4)] |
| 1 | 0 | — |

Resolvido=True, reparos=1, pistas alteradas=1.

Comparação das heurísticas neste tabuleiro:

| heurística | resolvido | reparos | pistas alteradas | células resetadas (ordem) |
|---|---|---|---|---|
| degree | True | 1 | 1 | [(1, 4)] |
| random | True | 1 | 1 | [(3, 3)] |
| greedy | True | 1 | 1 | [(1, 4)] |

Solução final (degree):

```
2 4 1 3
1 3 2 4
4 1 3 2
3 2 4 1
```

### Caso 3 — LTN + MaxSAT, tabuleiro com solução em que o LTN falha

Tabuleiro #12 (medium), solver LTN, semente 0. MaxSAT: `max_iter=10`, `k_reset=1`, cláusulas R1–R4.

Tabuleiro inicial:

```
. . 2 .
4 . . 1
. . 1 .
1 . 4 .
```

Trace do LTN (iteração 0 do laço, igual para as 3 heurísticas):

| iteração | SatAgg |
|---|---|
| 0 | 0.3835 |
| 200 | 0.5460 |
| 400 | 0.6327 |
| 600 | 0.6483 |
| 800 | 0.6545 |
| 1000 | 0.6578 |
| 1200 | 0.6598 |
| 1400 | 0.6611 |
| 1600 | 0.6621 |
| 1800 | 0.6628 |
| 1999 | 0.6633 |

**MaxSAT — degree**

| iter | violações (R1–R4) | células resetadas |
|---|---|---|
| 0 | 6 | [(3, 3)] |
| 1 | 6 | [(2, 4)] |
| 2 | 6 | [(4, 3)] |
| 3 | 6 | [(1, 3)] |
| 4 | 16 | [(2, 1)] |
| 5 | 12 | [(4, 1)] |
| 6 | 0 | — |

Resolvido=True, reparos=6, pistas alteradas=5.

**MaxSAT — random**

| iter | violações (R1–R4) | células resetadas |
|---|---|---|
| 0 | 6 | [(4, 3)] |
| 1 | 6 | [(3, 3)] |
| 2 | 6 | [(2, 4)] |
| 3 | 6 | [(1, 3)] |
| 4 | 16 | [(2, 1)] |
| 5 | 12 | [(4, 1)] |
| 6 | 0 | — |

Resolvido=True, reparos=6, pistas alteradas=5.

**MaxSAT — greedy**

| iter | violações (R1–R4) | células resetadas |
|---|---|---|
| 0 | 6 | [(2, 4)] |
| 1 | 6 | [(3, 3)] |
| 2 | 6 | [(4, 3)] |
| 3 | 6 | [(1, 3)] |
| 4 | 16 | [(2, 1)] |
| 5 | 12 | [(4, 1)] |
| 6 | 0 | — |

Resolvido=True, reparos=6, pistas alteradas=5.

Comparação das heurísticas neste tabuleiro:

| heurística | resolvido | reparos | pistas alteradas | células resetadas (ordem) |
|---|---|---|---|---|
| degree | True | 6 | 5 | [(3, 3), (2, 4), (4, 3), (1, 3), (2, 1), (4, 1)] |
| random | True | 6 | 5 | [(4, 3), (3, 3), (2, 4), (1, 3), (2, 1), (4, 1)] |
| greedy | True | 6 | 5 | [(2, 4), (3, 3), (4, 3), (1, 3), (2, 1), (4, 1)] |

Solução final (degree):

```
1 2 3 4
3 4 1 2
4 3 2 1
2 1 4 3
```
