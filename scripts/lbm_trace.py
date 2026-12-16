"""Traces de resolução do LBM para o §4 do ANALISE.md (Pessoa 3).

Gera docs/traces_lbm.md com 3 casos completos (tabuleiro inicial, energia por passo,
solução final) e, no caso impossível, o laço MaxSAT em cima do LBM.
Uso: python -m scripts.lbm_trace            (semente 0; saída em docs/traces_lbm.md)
"""
import sys
from sudoku.kb import build_kb, build_rule_clauses
from sudoku.lbm_solver import LogicalBoltzmannMachine
from sudoku.maxsat_repair import repair
from scripts.calibrate_lbm import load

OUT = "docs/traces_lbm.md"
BOARDS = [b for b, _ in load()]          # índices = linhas do benchmark.csv

def fmt(b):
    return "\n".join(" ".join(str(v) if v else "." for v in row) for row in b)

def trace_rows(trace, every=2000):
    """Reduz o trace (restart, passo, energia, nº viol) a pontos a cada `every` passos."""
    rows, last = [], {}
    for (rs, step, e, nv) in trace:
        last[rs] = (rs, step, e, nv)
        if step % every == 0:
            rows.append((rs, step, e, nv))
    for rs, t in last.items():            # garante o ponto final de cada reinício
        if t not in rows:
            rows.append(t)
    return sorted(set(rows))

def trace_table(trace):
    out = ["| reinício | passo | energia | violações |", "|---|---|---|---|"]
    for rs, step, e, nv in trace_rows(trace):
        out.append(f"| {rs} | {step} | {e:g} | {int(nv)} |")
    return "\n".join(out)

def lbm_case(title, idx, seed):
    b = BOARDS[idx]
    o = LogicalBoltzmannMachine(build_kb(b)).solve(b, seed=seed)
    return (f"### {title}\n\nTabuleiro #{idx} do benchmark, semente {seed} "
            f"(λ=1, T 1,0→0,1, 20 000 passos, até 3 reinícios).\n\n"
            f"Tabuleiro inicial:\n\n```\n{fmt(b)}\n```\n\n{trace_table(o['trace'])}\n\n"
            f"Resultado: resolvido={o['solved']}, reinícios usados={o['restarts_used']}, "
            f"violações finais={o['n_viol']}, tempo={o['time']:.2f} s.\n\n"
            f"Solução final:\n\n```\n{fmt(o['board'])}\n```\n"), o

def main():
    parts = ["# Traces do LBM (gerado por `python -m scripts.lbm_trace`)\n",
             "Os tempos variam por máquina; energias e soluções são reproduzíveis com a mesma semente.\n"]
    # Caso 1: LBM empaca num reinício e o seguinte resolve
    t1, _ = lbm_case("Caso 1 — reinício salva a busca (difícil)", 22, 0)
    # Caso 2: duas soluções válidas -> sementes diferentes, soluções diferentes (generativo)
    t2a, o_a = lbm_case("Caso 2a — tabuleiro com duas soluções, semente 0", 21, 0)
    t2b, o_b = lbm_case("Caso 2b — mesmo tabuleiro, semente 1", 21, 1)
    diff = sum(o_a["board"][r][c] != o_b["board"][r][c] for r in range(4) for c in range(4))
    parts += [t1, t2a, t2b,
              f"As duas soluções são válidas e diferem em {diff} células: o LBM *sorteia* "
              "entre os modelos da KB (generatividade).\n"]
    # Caso 3: tabuleiro sem solução -> LBM falha -> MaxSAT (degree) relaxa pista
    b = BOARDS[10]
    o = LogicalBoltzmannMachine(build_kb(b)).solve(b, seed=0)
    rules = build_rule_clauses()
    r14 = [c for n in ("R1", "R2", "R3", "R4") for c in rules[n]]
    rep = repair(b, lambda x: LogicalBoltzmannMachine(build_kb(x)).solve(x, seed=0),
                 clauses=r14, heuristic="degree", verbose=False)
    hist = ["| iter | violações (R1–R4) | células resetadas |", "|---|---|---|"]
    for h in rep["history"]:
        hist.append(f"| {h['iter']} | {h['n_viol']} | {h['reset_cells'] or '—'} |")
    parts.append(f"### Caso 3 — tabuleiro sem solução: LBM + MaxSAT (degree)\n\n"
                 f"Tabuleiro #10 (medium), semente 0.\n\n```\n{fmt(b)}\n```\n\n"
                 f"LBM sozinho: resolvido={o['solved']}, violações finais={o['n_viol']} "
                 f"(esgota 3 reinícios, {o['time']:.1f} s).\n\n" + "\n".join(hist) +
                 f"\n\nResolvido={rep['solved']}, reparos={rep['n_repairs']}.\n\n"
                 "Obs.: o MaxSAT conta as violações no tabuleiro *decodificado* (argmax por célula, "
                 "cláusulas R1–R4), por isso o número da iteração 0 difere das violações do estado "
                 "de 64 bits que o LBM reporta sozinho.\n\n"
                 f"Solução final:\n\n```\n{fmt(rep['board'])}\n```\n")
    open(OUT, "w", encoding="utf-8").write("\n".join(parts))
    print(f"escrito {OUT}")

if __name__ == "__main__":
    main()
