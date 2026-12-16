"""Calibração do SA do LBM (Pessoa 3).

Varre (lam, tau_init, tau_final, n_steps) e mede a taxa de sucesso (energia 0 em
um único reinício) em vários tabuleiros e sementes.
Uso: python -m scripts.calibrate_lbm
"""
import csv, itertools, time
import numpy as np
from sudoku.kb import build_kb
from sudoku.lbm_solver import LogicalBoltzmannMachine, board_to_state

def load(path="data/benchmark.csv"):
    out = []
    for r in csv.reader(open(path)):
        v = list(map(int, r[:16])); out.append(([v[i*4:(i+1)*4] for i in range(4)], r[16]))
    out.append(([[0]*4 for _ in range(4)], "vazio"))
    return out

def has_solution(b):
    g = [row[:] for row in b]
    def ok(r, c, k):
        if any(g[r][j] == k for j in range(4)) or any(g[i][c] == k for i in range(4)): return False
        r0, c0 = r//2*2, c//2*2
        return all(g[r0+i][c0+j] != k for i in range(2) for j in range(2))
    def go(p=0):
        if p == 16: return True
        r, c = divmod(p, 4)
        if g[r][c]: return go(p+1)
        for k in range(1, 5):
            if ok(r, c, k):
                g[r][c] = k
                if go(p+1): return True
                g[r][c] = 0
        return False
    return go()

def success_rate(boards, lam, ti, tf, steps, seeds):
    from sudoku.lbm_solver import N
    wins = tot = 0; t0 = time.perf_counter()
    for b, _ in boards:
        lbm = LogicalBoltzmannMachine(build_kb(b), lam=lam)
        frozen = np.zeros(64, bool)
        for r in range(4):
            for c in range(4):
                if b[r][c]: frozen[(r*4+c)*4:(r*4+c+1)*4] = True
        for s in seeds:
            rng = np.random.default_rng(s)
            _, e, _ = lbm.sample(board_to_state(b, rng=rng), n_steps=steps, tau_init=ti,
                                 tau_final=tf, rng=rng, frozen=frozen)
            wins += e == 0; tot += 1
    return wins / tot, (time.perf_counter() - t0) / tot

if __name__ == "__main__":
    boards = load()
    for b, d in boards: print(d, "tem solução:", has_solution(b))
    seeds = range(8)
    print("\nlam tau_i tau_f steps | sucesso  tempo/run(s)")
    for lam, ti, tf, st in itertools.product([1.0, 10.0], [1.0, 3.0, 5.0], [0.05, 0.3], [20000]):
        sr, t = success_rate(boards, lam, ti, tf, st, seeds)
        print(f"{lam:4} {ti:5} {tf:5} {st:6} | {sr:6.2%}  {t:.2f}")
