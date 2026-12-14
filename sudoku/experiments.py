"""Experimentos do Trabalho 3.

Uso:
    python -m sudoku.experiments --benchmark data/benchmark.csv --out results.csv
    python -m sudoku.experiments --benchmark data/benchmark.csv --out results.csv \
        --seeds 0 1 2 --methods ltn lbm ltn+maxsat lbm+maxsat:greedy

Métodos aceitos em --methods:
    ltn | lbm | ltn+maxsat | lbm+maxsat          (MaxSAT com heurística 'degree')
    ltn+maxsat:<h> | lbm+maxsat:<h>              (h = degree | random | greedy)

Definição de "resolvido" (decisão do grupo, igual em repair e run_one):
    solved  <=> o tabuleiro final é uma grade completa que satisfaz R1-R4
                (n_viol == 0). Isso é medido SÓ contra R1-R4.
    clues_changed = nº de pistas originais (R5) que o tabuleiro final não
                respeita. É sempre 0 para ltn/lbm puros (as pistas são
                preservadas) e pode ser > 0 nos métodos com MaxSAT, que tratam
                as pistas como soft clauses.
O laço de reparo usa apenas R1-R4 como cláusulas (as pistas são soft).
"""
from __future__ import annotations
import argparse, csv, time, signal, contextlib
from pathlib import Path
import pandas as pd
from .kb import build_kb, build_rule_clauses, count_violations_by_rule

METHODS = ("ltn", "lbm", "ltn+maxsat", "lbm+maxsat")
HEURISTICS = ("degree", "random", "greedy")


# ---------------------------------------------------------------------------
# Utilitários
# ---------------------------------------------------------------------------
def board_to_str(board) -> str:
    """Tabuleiro 4x4 -> string de 16 dígitos (linha a linha)."""
    return "".join(str(int(v)) for row in board for v in row)


def str_to_board(s: str):
    """Inverso de board_to_str."""
    return [[int(s[r * 4 + c]) for c in range(4)] for r in range(4)]


def _r1_r4_clauses():
    rules = build_rule_clauses()
    return [cl for name in ("R1", "R2", "R3", "R4") for cl in rules[name]]


def _parse_method(method: str):
    """'lbm+maxsat:random' -> ('lbm', True, 'random')."""
    base, _, heur = method.partition(":")
    if base in ("ltn", "lbm"):
        if heur:
            raise ValueError(f"heurística só vale com maxsat: {method!r}")
        return base, False, None
    if base in ("ltn+maxsat", "lbm+maxsat"):
        heur = heur or "degree"
        if heur not in HEURISTICS:
            raise ValueError(f"heurística desconhecida: {heur!r}")
        return base.split("+")[0], True, heur
    raise ValueError(f"método desconhecido: {method!r}")


class _Timeout(Exception):
    pass


@contextlib.contextmanager
def _time_limit(seconds: float):
    """Interrompe o bloco após `seconds` (Unix, thread principal).
    Em outros sistemas não interrompe; o tempo ainda é medido."""
    if not seconds or not hasattr(signal, "setitimer"):
        yield
        return

    def _handler(signum, frame):
        raise _Timeout()

    try:
        old = signal.signal(signal.SIGALRM, _handler)
    except ValueError:               # não é a thread principal
        yield
        return
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, old)


def _n_solutions(board, limit=3) -> int:
    """Nº de soluções do tabuleiro (truncado em limit); -1 se python-sat faltar."""
    try:
        from .gen_benchmark import n_solutions
    except ImportError:
        return -1
    return n_solutions(board, limit)


# ---------------------------------------------------------------------------
# API pedida pelo template
# ---------------------------------------------------------------------------
def load_benchmark(path: Path) -> pd.DataFrame:
    """CSV (sem cabeçalho) com 16 inteiros + rótulo de dificuldade.

    Retorna DataFrame com colunas: 'board' (lista 4x4) e 'difficulty'.
    O índice (0..n-1) é a posição no arquivo e vira 'board_idx'.
    """
    rows = []
    with open(path, newline="") as f:
        for lineno, row in enumerate(csv.reader(f), start=1):
            row = [x.strip() for x in row]
            if not row or all(x == "" for x in row):
                continue
            if len(row) != 17:
                raise ValueError(f"{path}:{lineno}: esperado 16 inteiros + "
                                 f"rótulo, veio {len(row)} campos")
            vals = [int(x) for x in row[:16]]
            if any(v < 0 or v > 4 for v in vals):
                raise ValueError(f"{path}:{lineno}: valores devem estar em 0..4")
            rows.append({"board": [vals[i * 4:(i + 1) * 4] for i in range(4)],
                         "difficulty": row[16]})
    return pd.DataFrame(rows)


def run_one(board, method, timeout=120.0, seed=0) -> dict:
    """Roda um método e retorna um dict com as métricas.

    method: 'ltn' | 'lbm' | 'ltn+maxsat' | 'lbm+maxsat' (opcional ':<heurística>').
    Chaves: method, seed, solved, time, n_viol, v_R1..v_R4, clues_changed,
            n_repairs, iters, converged, timeout, error, board_final.
    """
    base, use_repair, heur = _parse_method(method)
    clauses_r1r4 = _r1_r4_clauses()

    out = {"method": method, "seed": seed, "solved": False, "time": 0.0,
           "n_viol": None, "v_R1": None, "v_R2": None, "v_R3": None,
           "v_R4": None, "clues_changed": None, "n_repairs": 0,
           "iters": None, "converged": None, "timeout": False,
           "error": "", "board_final": board_to_str(board)}

    def solver_fn(b):
        if base == "ltn":
            from .ltn_solver import solve as solve_ltn
            return solve_ltn(b, seed=seed)
        from .lbm_solver import LogicalBoltzmannMachine
        return LogicalBoltzmannMachine(build_kb(b)).solve(b, seed=seed)

    final = board
    t0 = time.perf_counter()
    try:
        with _time_limit(timeout):
            if use_repair:
                from .maxsat_repair import repair
                res = repair(board, solver_fn, clauses=clauses_r1r4,
                             heuristic=heur, seed=seed, verbose=False)
                out["n_repairs"] = res.get("n_repairs", 0)
            else:
                res = solver_fn(board)
            final = res["board"]
            if "iters" in res:
                out["iters"] = res["iters"]
            elif "trace" in res and res["trace"]:
                out["iters"] = len(res["trace"])
            out["converged"] = res.get("converged", res.get("solved"))
    except _Timeout:
        out["timeout"] = True
        out["error"] = f"timeout>{timeout}s"
    except Exception as e:                     # não derruba a bateria inteira
        out["error"] = f"{type(e).__name__}: {e}"
    out["time"] = time.perf_counter() - t0

    viol = count_violations_by_rule(final, clues=board)
    out["v_R1"], out["v_R2"] = viol["R1"], viol["R2"]
    out["v_R3"], out["v_R4"] = viol["R3"], viol["R4"]
    out["n_viol"] = viol["R1"] + viol["R2"] + viol["R3"] + viol["R4"]
    out["clues_changed"] = viol["R5"]
    out["solved"] = bool(out["n_viol"] == 0 and not out["error"])
    out["board_final"] = board_to_str(final)
    return out


def summarize(df: pd.DataFrame) -> pd.DataFrame:
    """Agrupa por (method, difficulty): taxa de solução, tempo, iterações,
    violações residuais e nº de reparos (médias; desvio do tempo incluso)."""
    d = df.copy()
    d["solved"] = d["solved"].astype(float)
    g = d.groupby(["method", "difficulty"], sort=False)
    s = g.agg(n=("solved", "size"),
              solved_rate=("solved", "mean"),
              time_mean=("time", "mean"),
              time_std=("time", "std"),
              iters_mean=("iters", "mean"),
              viol_mean=("n_viol", "mean"),
              repairs_mean=("n_repairs", "mean"))
    return s.round(4)


# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--benchmark", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--methods", nargs="+", default=list(METHODS))
    ap.add_argument("--timeout", type=float, default=120.0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--seeds", type=int, nargs="+", default=None,
                    help="várias sementes (sobrepõe --seed), ex.: --seeds 0 1 2")
    args = ap.parse_args()
    seeds = args.seeds if args.seeds else [args.seed]

    bench = load_benchmark(args.benchmark)
    nsol = {i: _n_solutions(row["board"]) for i, row in bench.iterrows()}
    total = len(bench) * len(args.methods) * len(seeds)
    rows, done = [], 0
    for seed in seeds:
        for i, row in bench.iterrows():
            for m in args.methods:
                r = run_one(row["board"], m, timeout=args.timeout, seed=seed)
                r["difficulty"] = row["difficulty"]
                r["board_idx"] = i
                r["n_solutions"] = nsol[i]
                rows.append(r)
                done += 1
                print(f"[{done}/{total}] seed={seed} board={i} {m}: "
                      f"solved={r['solved']} viol={r['n_viol']} "
                      f"t={r['time']:.1f}s", flush=True)
    df = pd.DataFrame(rows)
    df.to_csv(args.out, index=False)
    print("\n=== Resumo ===")
    print(summarize(df).to_string())


if __name__ == "__main__":
    main()
