"""Testes da KB (rodar: python -m tests.test_kb  ou  pytest tests/)."""
from sudoku.kb import (build_kb, build_rule_clauses, count_violations_by_rule,
                       var_index, block_cells)
from pysat.solvers import Minisat22

VAZIO = [[0] * 4 for _ in range(4)]
SOLUCAO = [[1, 2, 3, 4], [3, 4, 1, 2], [2, 1, 4, 3], [4, 3, 2, 1]]


def _cnf(kb):
    return [[var_index(r, c, k) * s for (r, c, k, s) in cl] for cl in kb]


def test_contagens():
    rules = build_rule_clauses()
    assert all(len(rules[r]) == 112 for r in ("R1", "R2", "R3", "R4"))
    assert len(build_kb(VAZIO)) == 448
    com_pistas = [[1, 0, 0, 0], [0, 0, 4, 0], [0, 3, 0, 0], [0, 0, 0, 2]]
    assert len(build_kb(com_pistas)) == 448 + 4


def test_tamanhos_das_clausulas():
    kb = build_kb(VAZIO)
    assert sum(len(c) == 4 for c in kb) == 64
    assert sum(len(c) == 2 for c in kb) == 384


def test_288_solucoes():
    with Minisat22(bootstrap_with=_cnf(build_kb(VAZIO))) as s:
        assert sum(1 for _ in s.enum_models()) == 288


def test_solucao_valida_nao_viola():
    v = count_violations_by_rule(SOLUCAO, clues=SOLUCAO)
    assert v == {"R1": 0, "R2": 0, "R3": 0, "R4": 0, "R5": 0}


def test_violacao_por_regra():
    # troca duas células da linha 1: continua uma linha válida, quebra colunas/blocos
    b = [row[:] for row in SOLUCAO]
    b[0][0] = 2          # linha 1 passa a ter dois 2
    v = count_violations_by_rule(b)
    assert v["R1"] == 0 and v["R2"] > 0 and v["R3"] > 0


def test_celula_vazia_viola_R1():
    b = [row[:] for row in SOLUCAO]
    b[2][2] = 0
    assert count_violations_by_rule(b)["R1"] >= 1


def test_blocos():
    assert block_cells(1) == [(1, 1), (1, 2), (2, 1), (2, 2)]
    assert block_cells(4) == [(3, 3), (3, 4), (4, 3), (4, 4)]


if __name__ == "__main__":
    for name, fn in list(globals().items()):
        if name.startswith("test_"):
            fn()
            print("ok", name)
