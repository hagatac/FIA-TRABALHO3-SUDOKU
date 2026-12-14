"""Geração programática da KB do Sudoku 4x4."""
from __future__ import annotations
from itertools import combinations
from typing import List, Tuple

N = 4
BLOCK = 2
N_BLOCKS = 4
Literal = Tuple[int, int, int, int]
Clause  = List[Literal]


def block_cells(b: int) -> List[Tuple[int, int]]:
    """Retorna as 4 células do bloco b (1..4)."""
    r0 = ((b - 1) // BLOCK) * BLOCK
    c0 = ((b - 1) % BLOCK) * BLOCK
    return [(r0 + dr, c0 + dc) for dr in range(1, BLOCK + 1)
                                 for dc in range(1, BLOCK + 1)]


def block_of(r: int, c: int) -> int:
    """Bloco b (1..4) que contém a célula (r, c)."""
    return ((r - 1) // BLOCK) * BLOCK + ((c - 1) // BLOCK) + 1


# ---------------------------------------------------------------------------
# Convenção: literal = (r, c, k, sinal), 1-indexado; sinal +1 = x, -1 = NOT x.
# Clausula = lista de literais (disjunção).
# ---------------------------------------------------------------------------
_RANGE = range(1, N + 1)


def _pos(r: int, c: int, k: int) -> Literal:
    return (r, c, k, +1)


def _neg(r: int, c: int, k: int) -> Literal:
    return (r, c, k, -1)


# R1: cada célula tem exatamente um número
def clause_cell_has_value(r: int, c: int) -> Clause:
    """R1a: x_{r,c,1} OR x_{r,c,2} OR x_{r,c,3} OR x_{r,c,4}."""
    return [_pos(r, c, k) for k in _RANGE]


def clause_cell_unique(r: int, c: int) -> List[Clause]:
    """R1b: C(4,2) = 6 cláusulas binárias NOT(x_{r,c,k1} AND x_{r,c,k2})."""
    return [[_neg(r, c, k1), _neg(r, c, k2)]
            for k1, k2 in combinations(_RANGE, 2)]


# R2: cada número uma vez por linha
def clause_row_has_value(r: int, k: int) -> Clause:
    """R2a: x_{r,1,k} OR x_{r,2,k} OR x_{r,3,k} OR x_{r,4,k}."""
    return [_pos(r, c, k) for c in _RANGE]


def clause_row_unique(r: int, k: int) -> List[Clause]:
    """R2b: 6 cláusulas binárias sobre pares de colunas."""
    return [[_neg(r, c1, k), _neg(r, c2, k)]
            for c1, c2 in combinations(_RANGE, 2)]


# R3: cada número uma vez por coluna
def clause_col_has_value(c: int, k: int) -> Clause:
    """R3a: x_{1,c,k} OR x_{2,c,k} OR x_{3,c,k} OR x_{4,c,k}."""
    return [_pos(r, c, k) for r in _RANGE]


def clause_col_unique(c: int, k: int) -> List[Clause]:
    """R3b: 6 cláusulas binárias sobre pares de linhas."""
    return [[_neg(r1, c, k), _neg(r2, c, k)]
            for r1, r2 in combinations(_RANGE, 2)]


# R4: cada número uma vez por bloco 2x2
def clause_block_has_value(b: int, k: int) -> Clause:
    """R4a: OR_{(r,c) em block(b)} x_{r,c,k}."""
    return [_pos(r, c, k) for (r, c) in block_cells(b)]


def clause_block_unique(b: int, k: int) -> List[Clause]:
    """R4b: 6 cláusulas binárias para pares distintos do bloco."""
    return [[_neg(r1, c1, k), _neg(r2, c2, k)]
            for (r1, c1), (r2, c2) in combinations(block_cells(b), 2)]


# R5: células pré-preenchidas (cláusulas unitárias)
def clause_prefilled(board: List[List[int]]) -> List[Clause]:
    """R5: para cada (r,c) com board[r-1][c-1] = k != 0, emite [(r,c,k,+1)]."""
    return [[_pos(r, c, board[r - 1][c - 1])]
            for r in _RANGE for c in _RANGE
            if board[r - 1][c - 1] != 0]


# KB completa
def build_rule_clauses() -> dict:
    """Cláusulas de R1..R4 separadas por regra: {'R1': [...], ..., 'R4': [...]}.

    Cada regra tem 112 cláusulas (16 x (1 + 6)). Útil para contar violações
    por regra (pergunta 5 do enunciado).
    """
    r1: List[Clause] = []
    r2: List[Clause] = []
    r3: List[Clause] = []
    r4: List[Clause] = []
    for r in _RANGE:
        for c in _RANGE:
            r1.append(clause_cell_has_value(r, c))
            r1.extend(clause_cell_unique(r, c))
    for r in _RANGE:
        for k in _RANGE:
            r2.append(clause_row_has_value(r, k))
            r2.extend(clause_row_unique(r, k))
    for c in _RANGE:
        for k in _RANGE:
            r3.append(clause_col_has_value(c, k))
            r3.extend(clause_col_unique(c, k))
    for b in range(1, N_BLOCKS + 1):
        for k in _RANGE:
            r4.append(clause_block_has_value(b, k))
            r4.extend(clause_block_unique(b, k))
    return {"R1": r1, "R2": r2, "R3": r3, "R4": r4}


def build_kb(board: List[List[int]]) -> List[Clause]:
    """KB = R1 U R2 U R3 U R4 U R5. Contagem esperada: 448 + p."""
    rules = build_rule_clauses()
    kb: List[Clause] = []
    for name in ("R1", "R2", "R3", "R4"):
        kb.extend(rules[name])
    kb.extend(clause_prefilled(board))
    return kb


# Violações por regra (extensão combinada pelo grupo)
def _lit_true(board, lit: Literal) -> bool:
    """Valor do literal sobre um tabuleiro. Célula vazia (0) => literal falso."""
    r, c, k, sign = lit
    cell = board[r - 1][c - 1]
    if cell == 0:
        return False
    return (cell == k) if sign == +1 else (cell != k)


def count_violations_by_rule(board: List[List[int]],
                             clues: List[List[int]] | None = None) -> dict:
    """Nº de cláusulas violadas por regra: {'R1': n, 'R2': n, 'R3': n, 'R4': n}.

    Mesma semântica de maxsat_repair.clause_satisfied (célula 0 torna falsos
    todos os literais da célula). Se `clues` for dado, acrescenta a chave 'R5'
    (nº de pistas originais não respeitadas por `board`).
    """
    out = {}
    for name, clauses in build_rule_clauses().items():
        out[name] = sum(1 for cl in clauses
                        if not any(_lit_true(board, lit) for lit in cl))
    if clues is not None:
        out["R5"] = sum(1 for cl in clause_prefilled(clues)
                        if not any(_lit_true(board, lit) for lit in cl))
    return out


# DIMACS
def var_index(r: int, c: int, k: int) -> int:
    """(r,c,k) 1-indexado -> inteiro 1..64 para DIMACS."""
    return (r - 1) * (N * N) + (c - 1) * N + k

def write_cnf(clauses: List[Clause], path: str) -> None:
    """Exporta a KB para o formato DIMACS CNF.

    Formato de cada linha do arquivo:
        <lit1> <lit2> ... <litn> 0
    onde lit > 0 codifica x_{r,c,k} e lit < 0 codifica NOT x_{r,c,k}.

    Uso típico (validação cruzada com SAT solver externo):
        from sudoku.kb import build_kb, write_cnf
        kb = build_kb(board)
        write_cnf(kb, "sudoku.cnf")
        # depois: minisat sudoku.cnf resultado.txt

    Compatível com Minisat, Glucose, CryptoMiniSat e pySAT.
    """
    n_vars = N * N * N
    with open(path, "w") as f:
        f.write(f"p cnf {n_vars} {len(clauses)}\n")
        for cl in clauses:
            lits = []
            for (r, c, k, sign) in cl:
                idx = var_index(r, c, k)
                lits.append(idx if sign == +1 else -idx)
            f.write(" ".join(map(str, lits)) + " 0\n")


if __name__ == "__main__":
    vazio = [[0] * N for _ in range(N)]
    exemplo = [[1, 0, 0, 0], [0, 0, 4, 0], [0, 3, 0, 0], [0, 0, 0, 2]]
    print("KB vazio  :", len(build_kb(vazio)), "(esperado 448)")
    print("KB exemplo:", len(build_kb(exemplo)), "(esperado 452)")
