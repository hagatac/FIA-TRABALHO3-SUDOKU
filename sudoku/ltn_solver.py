"""Solucionador LTN para Sudoku 4x4 (raciocínio por diferenciação)."""
from __future__ import annotations
import torch
import ltn
from typing import List
from .kb import N, count_violations_by_rule

# Hiperparâmetros (padrões de solve: max_iter=2000, lr=1e-2, lambda=10)
P_EXISTS = 6   # p do "existe" (média-p: quanto maior, mais perto do máximo)
P_FORALL = 4   # p do "para todo" (erro médio-p)
P_SAT = 2      # p do SatAgg que junta R1..R4
INIT_STD = 1e-4  # ruído inicial mínimo (depende da semente)


def _definir_operadores():
    """O LTNtorch não traz ltn.Not, ltn.And, ltn.Forall etc. prontos; eles são
    criados aqui com os nomes que compute_R1 (do template) já usa."""
    ops = ltn.fuzzy_ops
    ltn.Not = ltn.Connective(ops.NotStandard())
    ltn.And = ltn.Connective(ops.AndProd())
    ltn.Implies = ltn.Connective(ops.ImpliesReichenbach())
    ltn.Exists = ltn.Quantifier(ops.AggregPMean(p=P_EXISTS), quantifier="e")
    ltn.Forall = ltn.Quantifier(ops.AggregPMeanError(p=P_FORALL), quantifier="f")
    ltn.eq = ltn.Predicate(func=lambda a, b: (a == b).float())


_definir_operadores()
ltn.device = torch.device("cpu")  # problema pequeno: roda tudo na CPU


class LTNSudoku(torch.nn.Module):
    def __init__(self):
        super().__init__()
        self.x_tensor = torch.nn.Parameter(torch.zeros(N, N, N))

    def x(self, r, c, k):
        return torch.sigmoid(self.x_tensor[r.long(), c.long(), k.long()])

    def x_block(self, b, dr, dc, k):
        xb = (self.x_tensor
              .reshape(2, 2, 2, 2, N)
              .permute(0, 2, 1, 3, 4)
              .reshape(4, 2, 2, N))
        return torch.sigmoid(xb[b.long(), dr.long(), dc.long(), k.long()])


def compute_R1(x_fn, r, c, k, k1, k2) -> torch.Tensor:
    """R1: cada célula tem exatamente um número (FORNECIDO como referência)."""
    at_least = ltn.Exists(k, x_fn(r, c, k))
    neq      = ltn.Not(ltn.eq(k1, k2))
    both     = ltn.And(x_fn(r, c, k1), x_fn(r, c, k2))
    at_most  = ltn.Forall(k1, ltn.Forall(k2, ltn.Implies(neq, ltn.Not(both))))
    return ltn.Forall(r, ltn.Forall(c, ltn.And(at_least, at_most)))


def compute_R2(x_fn, r, c, k, c1, c2) -> torch.Tensor:
    """R2: cada número exatamente 1x por linha."""
    at_least = ltn.Exists(c, x_fn(r, c, k))
    neq      = ltn.Not(ltn.eq(c1, c2))
    both     = ltn.And(x_fn(r, c1, k), x_fn(r, c2, k))
    at_most  = ltn.Forall(c1, ltn.Forall(c2, ltn.Implies(neq, ltn.Not(both))))
    return ltn.Forall(r, ltn.Forall(k, ltn.And(at_least, at_most)))


def compute_R3(x_fn, r, c, k, r1, r2) -> torch.Tensor:
    """R3: cada número exatamente 1x por coluna."""
    at_least = ltn.Exists(r, x_fn(r, c, k))
    neq      = ltn.Not(ltn.eq(r1, r2))
    both     = ltn.And(x_fn(r1, c, k), x_fn(r2, c, k))
    at_most  = ltn.Forall(r1, ltn.Forall(r2, ltn.Implies(neq, ltn.Not(both))))
    return ltn.Forall(c, ltn.Forall(k, ltn.And(at_least, at_most)))


def compute_R4(x_fn_block, b, k, dr, dc, dr1, dc1, dr2, dc2) -> torch.Tensor:
    """R4: cada número exatamente 1x por bloco 2x2."""
    at_least = ltn.Exists([dr, dc], x_fn_block(b, dr, dc, k))
    # duas posições são diferentes se a linha OU a coluna dentro do bloco diferem
    same     = ltn.And(ltn.eq(dr1, dr2), ltn.eq(dc1, dc2))
    neq      = ltn.Not(same)
    both     = ltn.And(x_fn_block(b, dr1, dc1, k), x_fn_block(b, dr2, dc2, k))
    at_most  = ltn.Forall([dr1, dc1, dr2, dc2],
                          ltn.Implies(neq, ltn.Not(both)))
    return ltn.Forall(b, ltn.Forall(k, ltn.And(at_least, at_most)))


def prefilled_loss(x_tensor, board):
    mask = torch.zeros(N, N, N)
    for r in range(N):
        for c in range(N):
            k = board[r][c]
            if k > 0:
                mask[r, c, k - 1] = 1.0
    probs = torch.sigmoid(x_tensor)
    return ((1.0 - probs) * mask).pow(2).sum()


def _variaveis():
    """Variáveis LTN sobre os índices 0..3 (linha, coluna, número, bloco)."""
    dominios = {"r": 4, "c": 4, "k": 4, "b": 4, "r1": 4, "r2": 4,
                "c1": 4, "c2": 4, "k1": 4, "k2": 4, "dr": 2, "dc": 2,
                "dr1": 2, "dc1": 2, "dr2": 2, "dc2": 2}
    return {nome: ltn.Variable(nome, torch.arange(n))
            for nome, n in dominios.items()}


def sat_rules(model) -> torch.Tensor:
    """SatAgg(R1, R2, R3, R4): grau de satisfação das regras, em [0, 1]."""
    v = _variaveis()
    x = ltn.Predicate(func=lambda r, c, k: model.x(r, c, k))
    xb = ltn.Predicate(func=lambda b, dr, dc, k: model.x_block(b, dr, dc, k))
    R1 = compute_R1(x, v["r"], v["c"], v["k"], v["k1"], v["k2"])
    R2 = compute_R2(x, v["r"], v["c"], v["k"], v["c1"], v["c2"])
    R3 = compute_R3(x, v["r"], v["c"], v["k"], v["r1"], v["r2"])
    R4 = compute_R4(xb, v["b"], v["k"], v["dr"], v["dc"],
                    v["dr1"], v["dc1"], v["dr2"], v["dc2"])
    sat_agg = ltn.fuzzy_ops.SatAgg(ltn.fuzzy_ops.AggregPMeanError(p=P_SAT))
    return sat_agg(R1, R2, R3, R4)


def ltn_loss(model, board, lambda_prefilled=10.0):
    """L = (1 - SatAgg(R1,R2,R3,R4)) + lambda * prefilled_loss."""
    return ((1.0 - sat_rules(model))
            + lambda_prefilled * prefilled_loss(model.x_tensor, board))


def solve(board, max_iter=2000, lr=1e-2, lambda_prefilled=10.0, seed=0) -> dict:
    """Treina o tensor com Adam. Para assim que o tabuleiro extraído for válido.

    Retorna 'board', 'sat' (SatAgg final), 'iters', 'converged' e 'trace'
    (SatAgg a cada iteração).
    """
    model = LTNSudoku()
    # O tensor começa (quase) em zero. Um ruído grande atrapalha: o Adam dá
    # passos de tamanho parecido mesmo para gradientes pequenos, e o modelo
    # "decide" valores ao acaso antes de as pistas se propagarem.
    gerador = torch.Generator().manual_seed(seed)
    with torch.no_grad():
        model.x_tensor.copy_(INIT_STD * torch.randn(N, N, N, generator=gerador))
    otimizador = torch.optim.Adam(model.parameters(), lr=lr)

    trace, iters, converged = [], 0, False
    for it in range(1, max_iter + 1):
        otimizador.zero_grad()
        sat = sat_rules(model)
        loss = (1.0 - sat) + lambda_prefilled * prefilled_loss(model.x_tensor, board)
        loss.backward()
        otimizador.step()
        trace.append(float(sat.detach()))
        iters = it
        solucao = extract_solution(model, board)
        if sum(count_violations_by_rule(solucao).values()) == 0:
            converged = True
            break

    with torch.no_grad():
        sat_final = float(sat_rules(model))
    return {"board": extract_solution(model, board), "sat": sat_final,
            "iters": iters, "converged": converged, "trace": trace}


def extract_solution(model, board):
    """argmax_k sigmoid(x_tensor[r,c,k]); as pistas são preservadas."""
    melhores = torch.sigmoid(model.x_tensor.detach()).argmax(dim=2)
    return [[board[r][c] if board[r][c] > 0 else int(melhores[r, c]) + 1
             for c in range(N)] for r in range(N)]
