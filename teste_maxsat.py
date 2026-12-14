from itertools import combinations
from sudoku.kb import block_cells
from sudoku.maxsat_repair import count_violations, violated_clauses


def kb_temporaria():
    grupos = []
    for a in range(1, 5):
        for b in range(1, 5):
            grupos.append([(a, b, k) for k in range(1, 5)])        # R1: celula (a,b)
            grupos.append([(a, c, b) for c in range(1, 5)])        # R2: linha a, numero b
            grupos.append([(r, a, b) for r in range(1, 5)])        # R3: coluna a, numero b
            grupos.append([(r, c, b) for r, c in block_cells(a)])  # R4: bloco a, numero b
    kb = []
    for g in grupos:
        kb.append([(r, c, k, +1) for r, c, k in g])   # pelo menos um
        for x, y in combinations(g, 2):
            kb.append([(*x, -1), (*y, -1)])           # no maximo um
    return kb


certo = [[1, 2, 3, 4],
         [3, 4, 1, 2],
         [2, 1, 4, 3],
         [4, 3, 2, 1]]
errado = [linha[:] for linha in certo]
errado[0][1] = 1   # troca o 2 por 1 na linha 1

kb = kb_temporaria()
print("clausulas:", len(kb))
print("violacoes no certo:", count_violations(certo, kb))
print("violacoes no errado:", count_violations(errado, kb))
for i in violated_clauses(errado, kb):
    print("  ", kb[i])

from sudoku.maxsat_repair import heuristic_degree

violadas = violated_clauses(errado, kb)
print("degree escolheu:", heuristic_degree(errado, kb, violadas))

import random
from sudoku.maxsat_repair import heuristic_random

rng = random.Random(0)
print("random escolheu:", heuristic_random(errado, kb, violadas, rng=rng))

from sudoku.maxsat_repair import heuristic_greedy

print("greedy escolheu:", heuristic_greedy(errado, kb, violadas))

from sudoku.maxsat_repair import repair

pistas = [[1, 0, 0, 4],
          [0, 0, 1, 0],
          [0, 1, 0, 0],
          [4, 0, 0, 0]]
kb_pistas = kb + [[(r + 1, c + 1, pistas[r][c], 1)]
                  for r in range(4) for c in range(4) if pistas[r][c]]

chamadas = []


def solver_falso(tabuleiro):
    chamadas.append(1)
    return {"board": errado if len(chamadas) < 3 else certo}


res = repair(pistas, solver_falso, clauses=kb_pistas)
print("resolvido:", res["solved"], "| reparos:", res["n_repairs"])