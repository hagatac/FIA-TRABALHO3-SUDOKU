"""Laço de reparo inspirado em MaxSAT (raciocínio simbólico sobre a KB).

Uso:
    from .maxsat_repair import repair
    result = repair(
        board     = [[1,0,0,0],[0,0,4,0],[0,3,0,0],[0,0,0,2]],
        solver_fn = lambda b: ltn_solve(b, max_iter=500),
        clauses   = build_kb(board),
        heuristic = 'degree',    # 'degree' | 'random' | 'greedy'
        max_iter  = 10,
    )
"""
from __future__ import annotations
import copy
import random
from typing import Callable, Dict, List, Tuple
from .kb import Clause, build_kb, N


def _eval_literal(board, lit):
    r, c, k, sign = lit
    cell = board[r - 1][c - 1]
    if cell == 0:
        return 0
    is_true = (cell == k)
    return int(is_true) if sign == +1 else int(not is_true)


def clause_satisfied(board, clause) -> bool:
    return any(_eval_literal(board, lit) for lit in clause)


def count_violations(board, clauses) -> int:
    return sum(1 for cl in clauses if not clause_satisfied(board, cl))


def violated_clauses(board, clauses) -> List[int]:
    return [i for i, cl in enumerate(clauses)
            if not clause_satisfied(board, cl)]


def _cells_of_clause(clause):
    seen = set()
    cells = []
    for (r, c, _, _) in clause:
        if (r, c) not in seen:
            seen.add((r, c))
            cells.append((r, c))
    return cells


# Heurísticas (TODO)
def heuristic_degree(board, clauses, violadas, k=1):
    """Reseta as k células em mais cláusulas violadas."""
    contagem = {}
    for i in violadas:
        for celula in _cells_of_clause(clauses[i]):
            contagem[celula] = contagem.get(celula, 0) + 1
    ordenadas = sorted(contagem, key=lambda cel: (-contagem[cel], cel))
    return ordenadas[:k]


def heuristic_random(board, clauses, violadas, k=1, rng=None):
    """Escolhe k células aleatórias entre as violadas."""
    if rng is None:
        rng = random.Random(0)
    celulas = sorted({cel for i in violadas
                      for cel in _cells_of_clause(clauses[i])})
    return rng.sample(celulas, min(k, len(celulas)))


def heuristic_greedy(board, clauses, violadas, k=1):
    """Para cada célula candidata, testa reset e conta violações restantes;
    escolhe as k que mais reduzem."""
    celulas = sorted({cel for i in violadas
                      for cel in _cells_of_clause(clauses[i])})
    restantes = {}
    for r, c in celulas:
        # resetar a célula também solta a pista dela (cláusula unitária)
        livres = [cl for cl in clauses
                  if not (len(cl) == 1 and cl[0][:2] == (r, c))]
        tentativa = copy.deepcopy(board)
        contagens = []
        for valor in range(1, N + 1):
            tentativa[r - 1][c - 1] = valor
            contagens.append(count_violations(tentativa, livres))
        restantes[(r, c)] = min(contagens)
    ordenadas = sorted(celulas, key=lambda cel: (restantes[cel], cel))
    return ordenadas[:k]


HEURISTICS = {
    'degree': heuristic_degree,
    'random': heuristic_random,
    'greedy': heuristic_greedy,
}


# Laço principal (TODO)
def repair(board, solver_fn, clauses=None, heuristic="degree",
           max_iter=10, k_reset=1, seed=0, verbose=True) -> Dict:
    """Laço de reparo estilo MaxSAT.

    Retorna dict: 'solved', 'board', 'n_repairs', 'history'.
    O 'history' é lista de dicts com 'iter', 'n_viol', 'reset_cells',
    'board'. Deve ser mostrado no relatório.
    """
    if clauses is None:
        clauses = build_kb(board)
    rng = random.Random(seed)
    atual = copy.deepcopy(board)   # pistas que vão sendo relaxadas
    history = []

    for it in range(max_iter + 1):
        solucao = solver_fn(atual)['board']
        violadas = violated_clauses(solucao, clauses)
        resetar = []

        if violadas and it < max_iter:
            extra = {'rng': rng} if heuristic == 'random' else {}
            ranking = HEURISTICS[heuristic](solucao, clauses, violadas,
                                            k=N * N, **extra)
            # só adianta resetar células que ainda são pistas
            pistas = [(r, c) for r, c in ranking if atual[r - 1][c - 1] != 0]
            if not pistas:
                pistas = [(r, c) for r in range(1, N + 1)
                          for c in range(1, N + 1) if atual[r - 1][c - 1] != 0]
                rng.shuffle(pistas)
            resetar = pistas[:k_reset]

        history.append({'iter': it, 'n_viol': len(violadas),
                        'reset_cells': resetar,
                        'board': copy.deepcopy(solucao)})
        if verbose:
            print(f"iter {it}: {len(violadas)} violações, reset {resetar}")

        if not violadas or it == max_iter or not resetar:
            break
        for r, c in resetar:
            atual[r - 1][c - 1] = 0

    return {'solved': not violadas, 'board': solucao,
            'n_repairs': it, 'history': history}