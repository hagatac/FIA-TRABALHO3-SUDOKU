"""Testes do LBM (Pessoa 3). Rodar: python tests/test_lbm.py  (ou pytest)."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from sudoku.kb import build_kb
from sudoku.lbm_solver import LogicalBoltzmannMachine, board_to_state, state_to_board

EMPTY = [[0] * 4 for _ in range(4)]
EASY = [[1, 0, 0, 0], [0, 0, 4, 0], [0, 3, 0, 0], [0, 0, 0, 2]]
UNSAT = [[0, 0, 0, 1], [3, 0, 0, 0], [0, 2, 0, 0], [0, 0, 3, 0]]  # sem solução (confirmado)
SOLUTION = [[1, 2, 3, 4], [3, 4, 1, 2], [2, 1, 4, 3], [4, 3, 2, 1]]

def valid(b):
    ok = lambda g: sorted(g) == [1, 2, 3, 4]
    rows = all(ok(r) for r in b); cols = all(ok([b[i][j] for i in range(4)]) for j in range(4))
    blk = all(ok([b[r+i][c+j] for i in range(2) for j in range(2)]) for r in (0, 2) for c in (0, 2))
    return rows and cols and blk

def onehot(b):
    x = np.zeros(64)
    for r in range(4):
        for c in range(4):
            x[(r*4+c)*4 + b[r][c]-1] = 1
    return x

def test_energy_of_known_solution_is_zero():
    lbm = LogicalBoltzmannMachine(build_kb(EMPTY))
    assert lbm.energy(onehot(SOLUTION)) == 0 and lbm.n_violations(onehot(SOLUTION)) == 0

def test_energy_counts_violations():
    lbm = LogicalBoltzmannMachine(build_kb(EMPTY), lam=1.0)
    assert lbm.n_violations(np.zeros(64)) == 64   # as 64 cláusulas 'pelo menos um' (R1a-R4a)
    bad = onehot(SOLUTION); bad[0] = 0                     # célula (1,1) fica vazia
    assert lbm.n_violations(bad) >= 1 and lbm.energy(bad) == lbm.lam * lbm.n_violations(bad)

def test_lam_scales_energy():
    x = np.zeros(64)
    a, b = LogicalBoltzmannMachine(build_kb(EMPTY), 1.0), LogicalBoltzmannMachine(build_kb(EMPTY), 10.0)
    assert abs(b.energy(x) - 10 * a.energy(x)) < 1e-9

def test_incremental_matches_full_energy():
    lbm = LogicalBoltzmannMachine(build_kb(EASY))
    x0 = board_to_state(EASY, rng=np.random.default_rng(1))
    bx, be, _ = lbm.sample(x0, n_steps=300, rng=np.random.default_rng(1))
    assert abs(lbm.energy(bx) - be) < 1e-9

def test_state_roundtrip_keeps_clues():
    x = board_to_state(EASY, rng=np.random.default_rng(0))
    b = state_to_board(x, EASY)
    assert all(b[r][c] == EASY[r][c] for r in range(4) for c in range(4) if EASY[r][c])
    assert state_to_board(onehot(SOLUTION), EMPTY) == SOLUTION

def test_solves_easy_and_keeps_clues():
    out = LogicalBoltzmannMachine(build_kb(EASY)).solve(EASY, seed=0)
    assert out["solved"] and valid(out["board"])
    assert all(out["board"][r][c] == EASY[r][c] for r in range(4) for c in range(4) if EASY[r][c])

def test_generates_from_empty():
    out = LogicalBoltzmannMachine(build_kb(EMPTY)).solve(EMPTY, seed=3)
    assert out["solved"] and valid(out["board"])

def test_reproducible_with_seed():
    f = lambda: LogicalBoltzmannMachine(build_kb(EASY)).solve(EASY, seed=7)
    a, b = f(), f()
    assert a["board"] == b["board"] and a["trace"] == b["trace"]

def test_inconsistent_board_is_not_solved():
    out = LogicalBoltzmannMachine(build_kb(UNSAT)).solve(UNSAT, n_restarts=1, n_steps=3000, seed=0)
    assert not out["solved"] and out["n_viol"] > 0

def test_result_keys():
    out = LogicalBoltzmannMachine(build_kb(EASY)).solve(EASY)
    assert {"x", "board", "energy", "n_viol", "trace"} <= set(out)

if __name__ == "__main__":
    fs = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for f in fs:
        f(); print("ok  ", f.__name__)
    print(f"{len(fs)} testes passaram")
