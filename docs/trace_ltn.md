# Traces do LTN (para a seção 4, Pessoa 4)

SatAgg nas iterações 1, 10, 50, 100, 500 e na última.

## Tabuleiro #0
- inicial: [[1, 0, 0, 0], [0, 0, 4, 0], [0, 3, 0, 0], [0, 0, 0, 2]]
- trace: it 1: 0.384, it 10: 0.390, it 50: 0.399, it 54: 0.399
- final: [[1, 4, 2, 3], [3, 2, 4, 1], [2, 3, 1, 4], [4, 1, 3, 2]] (iterações: 54, resolvido: True)

## Tabuleiro #17
- inicial: [[0, 0, 0, 0], [0, 4, 0, 1], [0, 0, 1, 0], [3, 0, 4, 0]]
- trace: it 1: 0.384, it 10: 0.390, it 50: 0.399, it 100: 0.403, it 127: 0.420
- final: [[1, 3, 2, 4], [2, 4, 3, 1], [4, 2, 1, 3], [3, 1, 4, 2]] (iterações: 127, resolvido: True)

## Tabuleiro #10 (sem solução) com LTN + MaxSAT (degree)
- inicial: [[0, 0, 0, 1], [3, 0, 0, 0], [0, 2, 0, 0], [0, 0, 3, 0]]
- iter 0: 12 violações, reset [(1, 4)]
- iter 1: 13 violações, reset [(3, 2)]
- iter 2: 12 violações, reset [(4, 3)]
- iter 3: 12 violações, reset [(2, 1)]
- iter 4: 0 violações, reset []
- final: [[1, 2, 3, 4], [3, 4, 1, 2], [4, 3, 2, 1], [2, 1, 4, 3]] (reparos: 4, resolvido: True)
