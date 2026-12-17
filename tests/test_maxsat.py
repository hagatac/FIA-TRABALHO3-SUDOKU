"""Testes do MaxSAT repair (Pessoa 4). Rodar: python -m tests.test_maxsat  (ou pytest)."""
import sys, os, random
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sudoku.kb import build_kb, build_rule_clauses
from sudoku.maxsat_repair import (count_violations, violated_clauses, _cells_of_clause,
                                  heuristic_degree, heuristic_random, heuristic_greedy, repair)

CERTO = [[1, 2, 3, 4], [3, 4, 1, 2], [2, 1, 4, 3], [4, 3, 2, 1]]
ERRADO = [[1, 1, 3, 4], [3, 4, 1, 2], [2, 1, 4, 3], [4, 3, 2, 1]]   # célula (1,2): 2 -> 1
PISTAS = [[1, 0, 0, 4], [0, 0, 1, 0], [0, 1, 0, 0], [4, 0, 0, 0]]   # consistentes com CERTO e ERRADO
UNSAT = [[0, 0, 0, 1], [3, 0, 0, 0], [0, 2, 0, 0], [0, 0, 3, 0]]    # sem solução (benchmark #10)

_regras = build_rule_clauses()
KB = [cl for nome in ("R1", "R2", "R3", "R4") for cl in _regras[nome]]   # só R1-R4, como run_one


def solver_que_erra(n):
    """Solver falso: devolve ERRADO nas n primeiras chamadas e CERTO depois."""
    chamadas = []

    def solver(tab):
        chamadas.append([linha[:] for linha in tab])
        return {"board": ERRADO if len(chamadas) <= n else CERTO}
    solver.chamadas = chamadas
    return solver


def test_contagem_de_violacoes():
    assert count_violations(CERTO, KB) == 0
    assert count_violations(ERRADO, KB) == 6


def test_degree_escolhe_a_celula_errada():
    assert heuristic_degree(ERRADO, KB, violated_clauses(ERRADO, KB)) == [(1, 2)]


def test_greedy_escolhe_a_celula_errada():
    assert heuristic_greedy(ERRADO, KB, violated_clauses(ERRADO, KB)) == [(1, 2)]


def test_random_reprodutivel_e_so_celulas_violadas():
    v = violated_clauses(ERRADO, KB)
    a = heuristic_random(ERRADO, KB, v, k=2, rng=random.Random(0))
    b = heuristic_random(ERRADO, KB, v, k=2, rng=random.Random(0))
    assert a == b and len(set(a)) == 2
    assert set(a) <= {cel for i in v for cel in _cells_of_clause(KB[i])}


def test_repair_resolve_com_solver_falso():
    res = repair(PISTAS, solver_que_erra(2), clauses=KB, verbose=False)
    assert res["solved"] and res["n_repairs"] == 2 and res["board"] == CERTO
    assert [h["iter"] for h in res["history"]] == [0, 1, 2]
    assert [h["n_viol"] for h in res["history"]] == [6, 6, 0]


def test_repair_so_reseta_pistas_e_acumula():
    s = solver_que_erra(2)
    res = repair(PISTAS, s, clauses=KB, verbose=False)
    resetadas = [c for h in res["history"] for c in h["reset_cells"]]
    assert len(resetadas) == len(set(resetadas)) == 2
    assert all(PISTAS[r - 1][c - 1] != 0 for r, c in resetadas)
    assert all(s.chamadas[-1][r - 1][c - 1] == 0 for r, c in resetadas)


def test_repair_nao_altera_o_tabuleiro_de_entrada():
    copia = [linha[:] for linha in PISTAS]
    repair(PISTAS, solver_que_erra(1), clauses=KB, verbose=False)
    assert PISTAS == copia


def test_repair_para_quando_acabam_as_pistas():
    s = solver_que_erra(99)
    res = repair(PISTAS, s, clauses=KB, max_iter=10, verbose=False)
    n_pistas = sum(1 for linha in PISTAS for v in linha if v)
    assert not res["solved"] and res["n_repairs"] == n_pistas == 5
    assert len(s.chamadas) == n_pistas + 1          # nenhuma chamada repetida à toa


def test_repair_respeita_max_iter():
    res = repair(PISTAS, solver_que_erra(99), clauses=KB, max_iter=2, verbose=False)
    assert not res["solved"] and res["n_repairs"] == 2


def test_repair_com_as_tres_heuristicas():
    for h in ("degree", "random", "greedy"):
        res = repair(PISTAS, solver_que_erra(1), clauses=KB, heuristic=h, seed=0, verbose=False)
        assert res["solved"] and res["n_repairs"] == 1, h


def test_repair_com_lbm_em_tabuleiro_sem_solucao():
    from sudoku.lbm_solver import LogicalBoltzmannMachine
    solver = lambda b: LogicalBoltzmannMachine(build_kb(b)).solve(b, seed=0)
    res = repair(UNSAT, solver, clauses=KB, verbose=False)
    assert res["solved"] and res["n_repairs"] >= 1


if __name__ == "__main__":
    testes = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_")]
    for nome, f in testes:
        f()
        print("ok  ", nome)
    print(f"{len(testes)} testes passaram")
