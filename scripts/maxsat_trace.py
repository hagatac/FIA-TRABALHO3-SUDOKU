"""Traces do MaxSAT repair para o §4 do ANALISE.md (Pessoa 4).

Gera docs/traces_maxsat.md com 3 casos completos: tabuleiro inicial, trace do solver
(LBM ou LTN), laço MaxSAT com as 3 heurísticas (violações + células resetadas por
iteração), solução final e número de reparos.

Uso (na raiz do projeto):
    python -m scripts.maxsat_trace              # semente 0; casos LBM e LTN
    python -m scripts.maxsat_trace --no-ltn     # sem LTN (se o torch não estiver instalado)
    python -m scripts.maxsat_trace --seed 1 --out docs/traces_maxsat.md
"""
import argparse
import csv
import time

from sudoku.kb import build_kb, build_rule_clauses
from sudoku.maxsat_repair import repair, count_violations
from scripts.lbm_trace import trace_rows

HEURISTICAS = ("degree", "random", "greedy")


def carregar(path="data/benchmark.csv"):
    out = []
    with open(path, newline="", encoding="utf-8") as f:
        for row in csv.reader(f):
            if not row:
                continue
            v = [int(x) for x in row[:16]]
            out.append(([v[i * 4:(i + 1) * 4] for i in range(4)], row[16].strip()))
    return out


def fmt(b):
    return "\n".join(" ".join(str(v) if v else "." for v in row) for row in b)


def r1_r4():
    regras = build_rule_clauses()
    return [cl for n in ("R1", "R2", "R3", "R4") for cl in regras[n]]


def solver_lbm(b, seed):
    from sudoku.lbm_solver import LogicalBoltzmannMachine
    return LogicalBoltzmannMachine(build_kb(b)).solve(b, seed=seed)


def solver_ltn(b, seed):
    from sudoku.ltn_solver import solve
    return solve(b, seed=seed)


SOLVERS = {"LBM": solver_lbm, "LTN": solver_ltn}


def com_cache(kind, seed):
    """Solver com memória: a mesma entrada devolve o mesmo resultado, então as 3
    heurísticas partem exatamente da mesma tentativa inicial (comparação justa)."""
    cache = {}

    def fn(b):
        chave = str(b)
        if chave not in cache:
            cache[chave] = SOLVERS[kind](b, seed)
        return cache[chave]
    return fn, cache


def tabela_trace_solver(kind, trace):
    if not trace:
        return "_(o solver não devolveu trace)_"
    if kind == "LBM":
        linhas = ["| reinício | passo | energia | violações |", "|---|---|---|---|"]
        linhas += [f"| {rs} | {st} | {e:g} | {int(nv)} |"
                   for rs, st, e, nv in trace_rows(trace, every=5000)]
        return "\n".join(linhas)
    # LTN: SatAgg por iteração -> mostra ~10 pontos
    passo = max(1, len(trace) // 10)
    idx = sorted(set(list(range(0, len(trace), passo)) + [len(trace) - 1]))
    linhas = ["| iteração | SatAgg |", "|---|---|"]
    linhas += [f"| {i} | {float(trace[i]):.4f} |" for i in idx]
    return "\n".join(linhas)


def pistas_alteradas(inicial, final):
    return sum(1 for r in range(4) for c in range(4)
               if inicial[r][c] and final[r][c] != inicial[r][c])


def caso(titulo, idx, dif, board, kind, seed, solver_fn, cache, clauses):
    partes = [f"### {titulo}\n",
              f"Tabuleiro #{idx} ({dif}), solver {kind}, semente {seed}. "
              "MaxSAT: `max_iter=10`, `k_reset=1`, cláusulas R1–R4.\n",
              f"Tabuleiro inicial:\n\n```\n{fmt(board)}\n```\n"]
    resultados = {}
    for h in HEURISTICAS:
        resultados[h] = repair(board, solver_fn, clauses=clauses, heuristic=h,
                               seed=seed, verbose=False)
    inicial = cache[str(board)]
    partes.append(f"Trace do {kind} (iteração 0 do laço, igual para as 3 heurísticas):\n\n"
                  f"{tabela_trace_solver(kind, inicial.get('trace'))}\n")
    for h in HEURISTICAS:
        res = resultados[h]
        linhas = ["| iter | violações (R1–R4) | células resetadas |", "|---|---|---|"]
        for it in res["history"]:
            linhas.append(f"| {it['iter']} | {it['n_viol']} | {it['reset_cells'] or '—'} |")
        partes.append(f"**MaxSAT — {h}**\n\n" + "\n".join(linhas) +
                      f"\n\nResolvido={res['solved']}, reparos={res['n_repairs']}, "
                      f"pistas alteradas={pistas_alteradas(board, res['board'])}.\n")
    comp = ["| heurística | resolvido | reparos | pistas alteradas | células resetadas (ordem) |",
            "|---|---|---|---|---|"]
    for h in HEURISTICAS:
        res = resultados[h]
        ordem = [c for it in res["history"] for c in it["reset_cells"]]
        comp.append(f"| {h} | {res['solved']} | {res['n_repairs']} | "
                    f"{pistas_alteradas(board, res['board'])} | {ordem or '—'} |")
    partes.append("Comparação das heurísticas neste tabuleiro:\n\n" + "\n".join(comp) + "\n")
    partes.append(f"Solução final (degree):\n\n```\n{fmt(resultados['degree']['board'])}\n```\n")
    return "\n".join(partes)


def achar_falha_ltn(boards, clauses, candidatos=(12, 21, 29), sementes=(0, 1, 2)):
    """Procura um (tabuleiro, semente) em que o LTN sozinho falha em R1–R4."""
    for idx in candidatos:
        for seed in sementes:
            fn, cache = com_cache("LTN", seed)
            b = boards[idx][0]
            if count_violations(fn(b)["board"], clauses) > 0:
                return idx, seed, fn, cache
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--no-ltn", action="store_true")
    ap.add_argument("--out", default="docs/traces_maxsat.md")
    args = ap.parse_args()

    boards = carregar()
    clauses = r1_r4()
    t0 = time.perf_counter()
    partes = ["# Traces do MaxSAT repair (gerado por `python -m scripts.maxsat_trace`)\n",
              "Os tempos variam por máquina; violações, células resetadas e soluções são "
              "reproduzíveis com a mesma semente. O MaxSAT conta as violações no tabuleiro "
              "*decodificado* (argmax por célula, cláusulas R1–R4).\n"]

    for n, (titulo, idx) in enumerate([("Caso 1 — LBM + MaxSAT, tabuleiro sem solução (médio)", 10),
                                       ("Caso 2 — LBM + MaxSAT, tabuleiro sem solução (difícil)", 20)], 1):
        b, dif = boards[idx]
        fn, cache = com_cache("LBM", args.seed)
        partes.append(caso(titulo, idx, dif, b, "LBM", args.seed, fn, cache, clauses))
        print(f"caso {n} ok")

    if args.no_ltn:
        partes.append("### Caso 3 — LTN + MaxSAT\n\n_(não gerado: rode sem `--no-ltn`)_\n")
    else:
        try:
            achado = achar_falha_ltn(boards, clauses)
        except ImportError as e:
            achado = None
            partes.append(f"### Caso 3 — LTN + MaxSAT\n\n_(não gerado: {e})_\n")
            print("LTN indisponível:", e)
        else:
            if achado is None:
                partes.append("### Caso 3 — LTN + MaxSAT\n\n_(o LTN resolveu todos os "
                              "candidatos testados; sem falha para reparar)_\n")
            else:
                idx, seed, fn, cache = achado
                b, dif = boards[idx]
                partes.append(caso("Caso 3 — LTN + MaxSAT, tabuleiro com solução em que o LTN falha",
                                   idx, dif, b, "LTN", seed, fn, cache, clauses))
                print("caso 3 ok")

    with open(args.out, "w", encoding="utf-8") as f:
        f.write("\n".join(partes))
    print(f"escrito {args.out} ({time.perf_counter() - t0:.1f} s)")


if __name__ == "__main__":
    main()
