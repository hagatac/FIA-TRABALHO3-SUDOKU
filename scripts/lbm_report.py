"""Gera os números da parte LBM para o ANALISE.md (Pessoa 3).
Uso: python -m scripts.lbm_report
"""
import time, statistics as st
from collections import Counter
from sudoku.kb import build_kb
from sudoku.lbm_solver import LogicalBoltzmannMachine
from scripts.calibrate_lbm import load, has_solution

def by_rule(b):
    """Violações por regra, medidas no tabuleiro (independente do kb.py)."""
    dup = lambda g: sum(1 for k in (1, 2, 3, 4) if sum(v == k for v in g) > 1)
    return {"R1(vazia)": sum(v == 0 for r in b for v in r),
            "R2(linha)": sum(dup(r) for r in b),
            "R3(coluna)": sum(dup([b[i][j] for i in range(4)]) for j in range(4)),
            "R4(bloco)": sum(dup([b[r+i][c+j] for i in range(2) for j in range(2)]) for r in (0, 2) for c in (0, 2))}

EMPTY = [[0]*4 for _ in range(4)]
print("== 1) Geração a partir do vazio (200 sementes)")
lbm = LogicalBoltzmannMachine(build_kb(EMPTY))
sols = Counter(); ts = []
for s in range(200):
    o = lbm.solve(EMPTY, seed=s)
    if o["solved"]: sols[str(o["board"])] += 1
    ts.append(o["time"])
print(f"resolvidos {sum(sols.values())}/200 | soluções DISTINTAS {len(sols)} de 288 possíveis | tempo médio {st.mean(ts):.3f}s")

print("\n== 2) Estabilidade (3 sementes: 0,1,2) e padrão de erro por tabuleiro")
for i, (b, d) in enumerate(load()):
    lbm = LogicalBoltzmannMachine(build_kb(b))
    outs = [lbm.solve(b, seed=s) for s in range(3)]
    ts = [o["time"] for o in outs]; nv = [o["n_viol"] for o in outs]
    same = len({str(o["board"]) for o in outs}) == 1
    err = Counter()
    for o in outs:
        for k, v in by_rule(o["board"]).items(): err[k] += v
    print(f"{i} {d:6} resolvível={has_solution(b)!s:5} resolveu={[o['solved'] for o in outs]} "
          f"tempo_med={st.mean(ts):.3f} var_tempo={st.pvariance(ts):.5f} viol_res={nv} "
          f"mesma_solucao_nas_3={same} erros={dict(err) if sum(err.values()) else '-'}")
