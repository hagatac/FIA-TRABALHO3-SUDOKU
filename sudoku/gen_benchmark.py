"""Gera o benchmark de 30 tabuleiros (10 easy + 10 medium + 10 hard).

Os 6 tabuleiros de data/sample_boards.csv (do professor) são mantidos como
estão; este script acrescenta 8 tabuleiros novos por dificuldade (24 no total),
todos com SOLUÇÃO ÚNICA (verificada com python-sat).

Critério de dificuldade dos tabuleiros novos (nº de pistas):
    easy   : 7-8 pistas
    medium : 5-6 pistas
    hard   : 4 pistas (mínimo para unicidade em 4x4)

Uso (reproduzível, semente fixa):
    python -m sudoku.gen_benchmark --out data/benchmark.csv --seed 42
"""
from __future__ import annotations
import argparse, csv, random
from pathlib import Path
from pysat.solvers import Minisat22
from .kb import build_kb, var_index

N_NEW_PER_LEVEL = 8
CLUES = {"easy": (7, 8), "medium": (5, 6), "hard": (4, 4)}
LEVELS = ["easy", "medium", "hard"]


def _cnf(board):
    return [[var_index(r, c, k) * s for (r, c, k, s) in cl]
            for cl in build_kb(board)]


def n_solutions(board, limit=3) -> int:
    """Nº de soluções do tabuleiro (truncado em `limit`)."""
    n = 0
    with Minisat22(bootstrap_with=_cnf(board)) as s:
        for _ in s.enum_models():
            n += 1
            if n >= limit:
                break
    return n


def random_solution(rng):
    """Uma grade 4x4 completa e válida, escolhida ao acaso."""
    vazio = [[0] * 4 for _ in range(4)]
    with Minisat22(bootstrap_with=_cnf(vazio)) as s:
        models = list(s.enum_models())
    m = rng.choice(models)
    pos = {l for l in m if l > 0}
    return [[next(k for k in range(1, 5) if var_index(r, c, k) in pos)
             for c in range(1, 5)] for r in range(1, 5)]


def make_board(rng, n_clues):
    """Tabuleiro com `n_clues` pistas e solução única (por tentativa e erro)."""
    while True:
        sol = random_solution(rng)
        cells = [(r, c) for r in range(4) for c in range(4)]
        keep = rng.sample(cells, n_clues)
        b = [[0] * 4 for _ in range(4)]
        for r, c in keep:
            b[r][c] = sol[r][c]
        if n_solutions(b) == 1:
            return b


def flat(b):
    return [x for row in b for x in row]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--samples", type=Path, default=Path("data/sample_boards.csv"))
    ap.add_argument("--out", type=Path, default=Path("data/benchmark.csv"))
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()
    rng = random.Random(args.seed)

    by_level = {lv: [] for lv in LEVELS}
    seen = set()
    with open(args.samples) as f:
        for row in csv.reader(f):
            if not row:
                continue
            by_level[row[16]].append([int(x) for x in row[:16]])
            seen.add(tuple(int(x) for x in row[:16]))

    for lv in LEVELS:
        lo, hi = CLUES[lv]
        added = 0
        while added < N_NEW_PER_LEVEL:
            b = make_board(rng, rng.randint(lo, hi))
            t = tuple(flat(b))
            if t in seen:
                continue
            seen.add(t)
            by_level[lv].append(flat(b))
            added += 1

    with open(args.out, "w", newline="") as f:
        w = csv.writer(f)
        for lv in LEVELS:
            for v in by_level[lv]:
                w.writerow(v + [lv])
    print(f"{sum(len(v) for v in by_level.values())} tabuleiros -> {args.out}")


if __name__ == "__main__":
    main()
