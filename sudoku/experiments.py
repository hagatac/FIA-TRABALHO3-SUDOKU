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
# Execução em lote (paralela, retomável)
# ---------------------------------------------------------------------------
def _init_worker():
    """1 thread de torch por processo (evita briga entre processos)."""
    try:
        import torch
        torch.set_num_threads(1)
    except ImportError:
        pass


def _task(args):
    board, method, timeout, seed, board_idx, difficulty, n_sol = args
    r = run_one(board, method, timeout=timeout, seed=seed)
    r["difficulty"] = difficulty
    r["board_idx"] = board_idx
    r["n_solutions"] = n_sol
    return r


def _append_row(path: Path, row: dict) -> None:
    pd.DataFrame([row]).to_csv(path, mode="a", index=False,
                               header=not path.exists())


def _finalize(path: Path, methods) -> pd.DataFrame:
    """Lê o CSV acumulado, tira duplicatas e ordena (seed, tabuleiro, método)."""
    df = pd.read_csv(path, dtype={"board_final": str})
    df = df.drop_duplicates(["seed", "board_idx", "method"], keep="last")
    ordem = {m: i for i, m in enumerate(methods)}
    df = (df.assign(_o=df["method"].map(ordem).fillna(len(ordem)))
            .sort_values(["seed", "board_idx", "_o"]).drop(columns="_o"))
    df.to_csv(path, index=False)
    return df


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--benchmark", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--methods", nargs="+", default=list(METHODS))
    ap.add_argument("--timeout", type=float, default=120.0)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--seeds", type=int, nargs="+", default=None,
                    help="várias sementes (sobrepõe --seed), ex.: --seeds 0 1 2")
    ap.add_argument("--jobs", type=int, default=1,
                    help="processos em paralelo (ex.: --jobs 4)")
    ap.add_argument("--resume", action="store_true",
                    help="se --out já existe, pula o que já foi rodado e "
                         "acrescenta o resto (senão --out é recomeçado)")
    ap.add_argument("--budget", type=float, default=None,
                    help="para de iniciar execuções após N segundos "
                         "(rode de novo com --resume para continuar)")
    args = ap.parse_args()
    seeds = args.seeds if args.seeds else [args.seed]
    for m in args.methods:
        _parse_method(m)                       # falha cedo se o nome é inválido

    bench = load_benchmark(args.benchmark)
    nsol = {i: _n_solutions(row["board"]) for i, row in bench.iterrows()}

    done = set()
    if args.out.exists():
        if args.resume:
            old = pd.read_csv(args.out)
            done = set(zip(old["seed"], old["board_idx"], old["method"]))
        else:
            args.out.unlink()

    tasks = [(row["board"], m, args.timeout, seed, i, row["difficulty"], nsol[i])
             for seed in seeds for i, row in bench.iterrows()
             for m in args.methods if (seed, i, m) not in done]
    total = len(tasks)
    print(f"{total} execuções a fazer ({len(done)} já feitas)", flush=True)

    t_start = time.perf_counter()
    n_done = 0

    def _report(r):
        nonlocal n_done
        _append_row(args.out, r)
        n_done += 1
        print(f"[{n_done}/{total}] seed={r['seed']} board={r['board_idx']} "
              f"{r['method']}: solved={r['solved']} viol={r['n_viol']} "
              f"t={r['time']:.1f}s", flush=True)

    if args.jobs <= 1:
        for t in tasks:
            if args.budget and time.perf_counter() - t_start > args.budget:
                print("orçamento de tempo esgotado; use --resume para continuar")
                break
            _report(_task(t))
    else:
        from concurrent.futures import ProcessPoolExecutor, as_completed
        with ProcessPoolExecutor(max_workers=args.jobs,
                                 initializer=_init_worker) as ex:
            it = iter(tasks)
            pending = set()
            exhausted = False
            while pending or not exhausted:
                while not exhausted and len(pending) < args.jobs:
                    if args.budget and time.perf_counter() - t_start > args.budget:
                        print("orçamento de tempo esgotado; "
                              "use --resume para continuar")
                        exhausted = True
                        break
                    t = next(it, None)
                    if t is None:
                        exhausted = True
                        break
                    pending.add(ex.submit(_task, t))
                if not pending:
                    break
                fin = next(as_completed(pending))
                pending.discard(fin)
                _report(fin.result())

    if not args.out.exists():
        print("nada foi rodado")
        return
    df = _finalize(args.out, args.methods)
    print("\n=== Resumo ===")
    print(summarize(df).to_string())


if __name__ == "__main__":
    main()
