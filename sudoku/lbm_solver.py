"""Solucionador LBM para Sudoku 4x4 (raciocínio por amostragem).

IDEIA CENTRAL (leia antes do código)
------------------------------------
Um estado x é um vetor de 64 bits: x[i] = 1 significa "a célula (r,c) contém k".
Cada cláusula da KB vira uma penalidade phi_i(x) >= 0:

    phi_i(x) = PROD_{l em C_i} (1 - val_x(l))      val_x(l) = x_j        se l é positivo
                                                              1 - x_j    se l é negado

Para x binário, phi_i = 1 só se TODOS os literais da cláusula são falsos
(cláusula violada); caso contrário phi_i = 0. A energia é

    E(x) = lambda * SUM_i phi_i(x)   (= lambda * nº de cláusulas violadas)

e a distribuição  p(x) ∝ exp(-E(x))  dá mais massa a estados que satisfazem a KB.
Como p(x) é uma distribuição sobre configurações, dá para AMOSTRAR dela: é por isso
que o LBM é generativo. Resolver o Sudoku = amostrar um estado de energia 0.
Usamos simulated annealing (SA) com Metropolis-Hastings: p_T(x) ∝ exp(-E(x)/T),
com a temperatura T caindo ao longo do tempo.
"""
from __future__ import annotations
import math
import time
import numpy as np
from typing import List, Optional
from .kb import Clause, var_index, N


class LogicalBoltzmannMachine:
    """lam=1.0, tau 1.0 -> 0.1 e 20 000 passos foram CALIBRADOS (scripts/calibrate_lbm.py):
    100% de sucesso nos tabuleiros resolviveis. Só a razao lam/T importa: lam=10 com
    tau 10 -> 1 e equivalente. O template sugeria lam=10, tau 5 -> 0.05 (so ~41%)."""

    def __init__(self, clauses: List[Clause], lam: float = 1.0):
        self.clauses = clauses
        self.lam = lam
        self._clause_idx = self._precompute()
        # índice invertido: variável -> lista de (cláusula, sinal). Serve para
        # recalcular a energia de forma INCREMENTAL (só as cláusulas afetadas).
        self._var_to_clauses = [[] for _ in range(N ** 3)]
        for ci, lits in enumerate(self._clause_idx):
            for (v, sign) in lits:
                self._var_to_clauses[v].append((ci, sign))

    # ------------------------------------------------------------------ energia
    def _precompute(self):
        """Para cada cláusula, lista de (idx0, sign) (idx0 em 0..63)."""
        return [[(var_index(r, c, k) - 1, sign) for (r, c, k, sign) in cl]
                for cl in self.clauses]

    def clause_violation(self, x: np.ndarray, i: int) -> float:
        """phi_i(x) = PROD (1 - val_x(l)). Aceita x real em [0,1] também."""
        phi = 1.0
        for (v, sign) in self._clause_idx[i]:
            val = x[v] if sign == +1 else 1.0 - x[v]
            phi *= (1.0 - val)
        return float(phi)

    def energy(self, x: np.ndarray) -> float:
        """E(x) = lambda * SUM_i phi_i(x)."""
        return self.lam * sum(self.clause_violation(x, i)
                              for i in range(len(self._clause_idx)))

    def n_violations(self, x: np.ndarray) -> int:
        """Número de cláusulas violadas (x é binarizado em 0.5)."""
        xb = (np.asarray(x) >= 0.5).astype(float)
        return sum(1 for i in range(len(self._clause_idx))
                   if self.clause_violation(xb, i) > 0.5)

    # ---------------------------------------------------------- amostragem (SA)
    def sample(self, x_init, n_steps=20_000, tau_init=1.0, tau_final=0.1,
               rng=None, frozen=None):
        """SA com Metropolis-Hastings. Retorna (best_x, best_energy, trace).

        trace é lista de (step, energy, n_viol).
        frozen: máscara booleana (64,) de bits que nunca mudam (as pistas).

        Propostas (ambas SIMÉTRICAS, condição para o MH ser válido sem correção):
          (a) inverter um bit;
          (b) trocar dois bits dentro da mesma célula (move o "1" de k1 para k2).
        A troca (b) é o que faz o SA andar rápido: mantém a célula com um só valor.
        Aceitação: sempre se dE <= 0; senão com probabilidade exp(-dE / T).
        """
        rng = rng or np.random.default_rng(0)
        x = (np.asarray(x_init) >= 0.5).astype(np.int8).copy()
        frozen = np.zeros(N ** 3, bool) if frozen is None else np.asarray(frozen, bool)
        free_bits = np.flatnonzero(~frozen)
        free_cells = [cell for cell in range(N * N)
                      if not frozen[cell * N:(cell + 1) * N].any()]

        # contadores: quantos literais verdadeiros há em cada cláusula
        nclauses = len(self._clause_idx)
        true_cnt = [0] * nclauses
        for ci, lits in enumerate(self._clause_idx):
            true_cnt[ci] = sum(1 for (v, s) in lits if (x[v] == 1) == (s == +1))
        n_viol = sum(1 for t in true_cnt if t == 0)

        def flip(v):
            """Inverte o bit v e devolve a variação no nº de violações."""
            d = 0
            new = 1 - x[v]
            for (ci, s) in self._var_to_clauses[v]:
                was_true = (x[v] == 1) == (s == +1)
                if was_true:
                    true_cnt[ci] -= 1
                    if true_cnt[ci] == 0:
                        d += 1
                else:
                    true_cnt[ci] += 1
                    if true_cnt[ci] == 1:
                        d -= 1
            x[v] = new
            return d

        lam = self.lam
        best_x, best_viol = x.copy(), n_viol
        trace = [(0, lam * n_viol, n_viol)]
        log_every = max(1, n_steps // 200)
        ratio = tau_final / tau_init

        for step in range(1, n_steps + 1):
            if n_viol == 0:                       # energia mínima: achamos uma solução
                break
            tau = tau_init * ratio ** (step / n_steps)   # resfriamento geométrico
            if len(free_cells) and rng.random() < 0.5:   # proposta (b): troca na célula
                cell = free_cells[rng.integers(len(free_cells))]
                k1, k2 = rng.choice(N, 2, replace=False)
                a, b = cell * N + k1, cell * N + k2
                # bits iguais: trocar não muda nada (movimento nulo)
                moves = () if x[a] == x[b] else (a, b)
            else:                                 # proposta (a): inverter um bit
                moves = (int(free_bits[rng.integers(len(free_bits))]),)
            d = 0
            for v in moves:
                d += flip(v)
            dE = lam * d
            if dE > 0 and rng.random() >= math.exp(-dE / tau):
                for v in reversed(moves):         # rejeitado: desfaz
                    flip(v)
            else:
                n_viol += d
                if n_viol < best_viol:
                    best_x, best_viol = x.copy(), n_viol
            if step % log_every == 0:
                trace.append((step, lam * n_viol, n_viol))
        trace.append((step if n_steps else 0, lam * best_viol, best_viol))
        return best_x.astype(float), lam * best_viol, trace

    def solve(self, board, n_restarts=3, n_steps=20_000, seed=0) -> dict:
        """Roda SA com reinícios (semente seed, seed+1, ...). Para no 1º sucesso.

        Retorna dict com 'x', 'board', 'energy', 'n_viol', 'trace' (+ 'time',
        'restarts_used', 'solved' como extras)."""
        t0 = time.perf_counter()
        frozen = np.zeros(N ** 3, bool)
        for r in range(N):
            for c in range(N):
                if board[r][c] != 0:
                    frozen[(r * N + c) * N:(r * N + c + 1) * N] = True
        best = None
        full_trace = []
        used = 0
        for rs in range(n_restarts):
            used += 1
            rng = np.random.default_rng(seed + 1000 * rs)
            x0 = board_to_state(board, rng=rng)
            x, e, tr = self.sample(x0, n_steps=n_steps, rng=rng, frozen=frozen)
            full_trace += [(rs, *t) for t in tr]
            if best is None or e < best[1]:
                best = (x, e)
            if e == 0:
                break
        x, e = best
        return {"x": x, "board": state_to_board(x, board), "energy": e,
                "n_viol": int(round(e / self.lam)), "trace": full_trace,
                "time": time.perf_counter() - t0, "restarts_used": used,
                "solved": e == 0}


def board_to_state(board, noise=0.1, rng=None):
    """Tabuleiro 4x4 -> x (64,). Pistas viram one-hot; o resto é ruído Bernoulli(noise)."""
    rng = rng or np.random.default_rng(0)
    x = (rng.random(N ** 3) < noise).astype(float)
    for r in range(N):
        for c in range(N):
            k = board[r][c]
            if k != 0:
                base = (r * N + c) * N
                x[base:base + N] = 0.0
                x[base + k - 1] = 1.0
    return x


def state_to_board(x, original):
    """x (64,) -> tabuleiro 4x4. Cada célula recebe o k com maior x (0 se nenhum
    bit está ligado). Células preenchidas no tabuleiro original são preservadas."""
    x = np.asarray(x).reshape(N, N, N)
    out = [[0] * N for _ in range(N)]
    for r in range(N):
        for c in range(N):
            if original[r][c] != 0:
                out[r][c] = int(original[r][c])
            elif x[r, c].max() >= 0.5:
                out[r][c] = int(np.argmax(x[r, c])) + 1
    return out
