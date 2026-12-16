# Traces do LBM (gerado por `python -m scripts.lbm_trace`)

Os tempos variam por máquina; energias e soluções são reproduzíveis com a mesma semente.

### Caso 1 — reinício salva a busca (difícil)

Tabuleiro #22 do benchmark, semente 0 (λ=1, T 1,0→0,1, 20 000 passos, até 3 reinícios).

Tabuleiro inicial:

```
. . . .
. . 4 .
. 3 . 1
. 1 . .
```

| reinício | passo | energia | violações |
|---|---|---|---|
| 0 | 0 | 33 | 33 |
| 0 | 2000 | 14 | 14 |
| 0 | 4000 | 6 | 6 |
| 0 | 6000 | 4 | 4 |
| 0 | 8000 | 4 | 4 |
| 0 | 10000 | 4 | 4 |
| 0 | 12000 | 4 | 4 |
| 0 | 14000 | 4 | 4 |
| 0 | 16000 | 4 | 4 |
| 0 | 18000 | 4 | 4 |
| 0 | 20000 | 4 | 4 |
| 1 | 0 | 44 | 44 |
| 1 | 2000 | 4 | 4 |
| 1 | 4000 | 6 | 6 |
| 1 | 6000 | 4 | 4 |
| 1 | 6213 | 0 | 0 |

Resultado: resolvido=True, reinícios usados=2, violações finais=0, tempo=1.12 s.

Solução final:

```
3 4 1 2
1 2 4 3
4 3 2 1
2 1 3 4
```

### Caso 2a — tabuleiro com duas soluções, semente 0

Tabuleiro #21 do benchmark, semente 0 (λ=1, T 1,0→0,1, 20 000 passos, até 3 reinícios).

Tabuleiro inicial:

```
2 . . .
. 1 . .
. . . 3
. . 4 .
```

| reinício | passo | energia | violações |
|---|---|---|---|
| 0 | 0 | 36 | 36 |
| 0 | 1580 | 0 | 0 |

Resultado: resolvido=True, reinícios usados=1, violações finais=0, tempo=0.07 s.

Solução final:

```
2 3 1 4
4 1 3 2
1 4 2 3
3 2 4 1
```

### Caso 2b — mesmo tabuleiro, semente 1

Tabuleiro #21 do benchmark, semente 1 (λ=1, T 1,0→0,1, 20 000 passos, até 3 reinícios).

Tabuleiro inicial:

```
2 . . .
. 1 . .
. . . 3
. . 4 .
```

| reinício | passo | energia | violações |
|---|---|---|---|
| 0 | 0 | 40 | 40 |
| 0 | 1999 | 0 | 0 |

Resultado: resolvido=True, reinícios usados=1, violações finais=0, tempo=0.07 s.

Solução final:

```
2 4 3 1
3 1 2 4
4 2 1 3
1 3 4 2
```

As duas soluções são válidas e diferem em 12 células: o LBM *sorteia* entre os modelos da KB (generatividade).

### Caso 3 — tabuleiro sem solução: LBM + MaxSAT (degree)

Tabuleiro #10 (medium), semente 0.

```
. . . 1
3 . . .
. 2 . .
. . 3 .
```

LBM sozinho: resolvido=False, violações finais=6 (esgota 3 reinícios, 2.6 s).

| iter | violações (R1–R4) | células resetadas |
|---|---|---|
| 0 | 25 | [(2, 1)] |
| 1 | 0 | — |

Resolvido=True, reparos=1.

Obs.: o MaxSAT conta as violações no tabuleiro *decodificado* (argmax por célula, cláusulas R1–R4), por isso o número da iteração 0 difere das violações do estado de 64 bits que o LBM reporta sozinho.

Solução final:

```
2 3 4 1
1 4 2 3
3 2 1 4
4 1 3 2
```
