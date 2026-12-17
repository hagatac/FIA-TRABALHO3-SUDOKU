"""Análise par a par LTN x LBM a partir do results.csv (itens 1-5 da seção 7.1).

Uso:
    python -m sudoku.analysis --results results.csv --out docs/resultados_auto.md

Gera tabelas em Markdown (nada é copiado à mão para o README/ANALISE):
  1. resumo por método x dificuldade (README, §2.1-2.3)
  2. tabuleiro x células diferentes entre LTN e LBM (pergunta 1)
  3. tempo médio por dificuldade e quem foi mais rápido (pergunta 2)
  4. estabilidade entre sementes (pergunta 3)
  5. matriz de concordância (pergunta 4)
  6. violações por regra nas execuções que falharam (pergunta 5)
"""
from __future__ import annotations
import argparse
from pathlib import Path
import numpy as np
import pandas as pd

RULES = ["v_R1", "v_R2", "v_R3", "v_R4"]
DIFFS = ["easy", "medium", "hard"]


def _fmt(x, nd=3):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return "—"
    if isinstance(x, (float, np.floating)):
        return f"{x:.{nd}f}"
    return str(x)


def md_table(df: pd.DataFrame, index=True, nd=3) -> str:
    d = df.reset_index() if index else df
    head = "| " + " | ".join(str(c) for c in d.columns) + " |"
    sep = "|" + "|".join("---" for _ in d.columns) + "|"
    body = ["| " + " | ".join(_fmt(v, nd) for v in row) + " |"
            for row in d.itertuples(index=False)]
    return "\n".join([head, sep] + body)


def diff_cells(a: str, b: str) -> int:
    return sum(x != y for x, y in zip(a, b))


def summary_table(df):
    d = df.assign(solved=df["solved"].astype(float))
    g = d.groupby(["difficulty", "method"], sort=False)
    s = g.agg(execucoes=("solved", "size"), resolvidos=("solved", "sum"),
              taxa=("solved", "mean"), tempo_medio_s=("time", "mean"),
              viol_residuais=("n_viol", "mean"),
              reparos=("n_repairs", "mean"))
    s["resolvidos"] = s["resolvidos"].astype(int)
    return s


def paired(df, a="ltn", b="lbm"):
    """Une as execuções de a e b (mesmo tabuleiro e mesma semente)."""
    keys = ["board_idx", "seed", "difficulty"]
    da = df[df.method == a][keys + ["board_final", "solved", "time", "n_viol"]]
    db = df[df.method == b][keys + ["board_final", "solved", "time", "n_viol"]]
    m = da.merge(db, on=keys, suffixes=(f"_{a}", f"_{b}"))
    m["cells_diff"] = [diff_cells(x, y) for x, y in
                       zip(m[f"board_final_{a}"], m[f"board_final_{b}"])]
    return m


def q1_cells_diff(m):
    pivot = m.pivot_table(index=["board_idx", "difficulty"], columns="seed",
                          values="cells_diff", aggfunc="first")
    pivot.columns = [f"seed {c}" for c in pivot.columns]
    pivot["identica_em_todas"] = (pivot == 0).all(axis=1)
    resumo = m.groupby("difficulty").agg(
        pares=("cells_diff", "size"),
        identicos=("cells_diff", lambda s: int((s == 0).sum())),
        celulas_dif_media=("cells_diff", "mean"))
    resumo = resumo.reindex([d for d in DIFFS if d in resumo.index])
    return pivot, resumo


def q2_time(m, a="ltn", b="lbm"):
    g = m.groupby("difficulty").agg(
        tempo_ltn=(f"time_{a}", "mean"), tempo_lbm=(f"time_{b}", "mean"))
    g = g.reindex([d for d in DIFFS if d in g.index])
    g["mais_rapido"] = np.where(g.tempo_ltn < g.tempo_lbm, "LTN", "LBM")
    g["razao_lbm/ltn"] = g.tempo_lbm / g.tempo_ltn
    total = pd.DataFrame({"tempo_ltn": [m[f"time_{a}"].mean()],
                          "tempo_lbm": [m[f"time_{b}"].mean()]},
                         index=["todos"])
    total["mais_rapido"] = np.where(total.tempo_ltn < total.tempo_lbm, "LTN", "LBM")
    total["razao_lbm/ltn"] = total.tempo_lbm / total.tempo_ltn
    return pd.concat([g, total]).rename_axis("dificuldade")


def q3_stability(df, methods=("ltn", "lbm")):
    rows = []
    for meth in methods:
        d = df[df.method == meth]
        if d.empty:
            continue
        g = d.groupby(["board_idx", "difficulty"])
        per = g.agg(var_tempo=("time", lambda s: s.var(ddof=0)),
                    var_viol=("n_viol", lambda s: s.var(ddof=0)),
                    boards_distintos=("board_final", "nunique"),
                    n_seeds=("seed", "nunique")).reset_index()
        for dif in DIFFS:
            p = per[per.difficulty == dif]
            if p.empty:
                continue
            rows.append({"metodo": meth, "dificuldade": dif,
                         "var_tempo_media": p.var_tempo.mean(),
                         "var_viol_media": p.var_viol.mean(),
                         "tabuleiros_com_solucao_variavel":
                             int((p.boards_distintos > 1).sum()),
                         "de": len(p), "seeds": int(p.n_seeds.max())})
    return pd.DataFrame(rows)


def q4_concordance(m, a="ltn", b="lbm"):
    sa, sb = m[f"solved_{a}"].astype(bool), m[f"solved_{b}"].astype(bool)
    tab = pd.DataFrame(
        [[int((sa & sb).sum()), int((sa & ~sb).sum())],
         [int((~sa & sb).sum()), int((~sa & ~sb).sum())]],
        index=[f"{a.upper()} resolveu", f"{a.upper()} falhou"],
        columns=[f"{b.upper()} resolveu", f"{b.upper()} falhou"])
    tab.index.name = f"{a.upper()} \\ {b.upper()}"
    both = m[sa & sb]
    return tab, len(both), int((both.cells_diff == 0).sum())


def q5_rule_pattern(df, methods=("ltn", "lbm")):
    rows = []
    for meth in methods:
        d = df[(df.method == meth) & (~df.solved.astype(bool))]
        tot = d[RULES].sum()
        rows.append({"metodo": meth, "execucoes_falhas": len(d),
                     **{r.replace("v_", ""): int(tot[r]) for r in RULES},
                     **{r.replace("v_", "") + "_%":
                        (100 * tot[r] / tot.sum() if tot.sum() else np.nan)
                        for r in RULES}})
    return pd.DataFrame(rows)


def label(method: str) -> str:
    """'ltn+maxsat:random' -> 'LTN + MaxSAT(random)'; sem sufixo = degree."""
    base, _, h = method.partition(":")
    if "+maxsat" in base:
        return f"{base.split('+')[0].upper()} + MaxSAT({h or 'degree'})"
    return base.upper()


MAIN_METHODS = ["ltn", "lbm", "ltn+maxsat", "lbm+maxsat"]


def analise_tables(df) -> str:
    """Tabelas §2.1-2.3 no formato do ANALISE.md (Resolvidos = x/n)."""
    nomes = {"easy": "2.1 Tabuleiros fáceis", "medium": "2.2 Tabuleiros médios",
             "hard": "2.3 Tabuleiros difíceis"}
    out = []
    for dif in DIFFS:
        d = df[df.difficulty == dif]
        if d.empty:
            continue
        rows = []
        for m in MAIN_METHODS:
            x = d[d.method == m]
            if x.empty:
                continue
            rows.append({"Método": label(m),
                         "Resolvidos": f"{int(x.solved.sum())}/{len(x)}",
                         "Tempo (s)": x.time.mean(),
                         "Violações residuais": x.n_viol.mean()})
        out += [f"### {nomes[dif]}", "",
                md_table(pd.DataFrame(rows), index=False, nd=2), ""]
    return "\n".join(out)


def heuristics_table(df) -> str:
    """§2.4: reparos e tempo por heurística, para cada solver.

    'todas' = todas as execuções do método; 'com reparo' = só os pares
    (semente, tabuleiro) em que alguma heurística precisou reparar.
    """
    rows = []
    for solver in ("ltn", "lbm"):
        ms = [f"{solver}+maxsat", f"{solver}+maxsat:random",
              f"{solver}+maxsat:greedy"]
        sub = df[df.method.isin(ms)]
        if sub.empty:
            continue
        key = sub.assign(k=list(zip(sub.seed, sub.board_idx)))
        precisou = set(key[key.n_repairs > 0].k)
        for m in ms:
            x = key[key.method == m]
            if x.empty:
                continue
            y = x[x.k.isin(precisou)]
            rows.append({"Solver": solver.upper(),
                         "Heurística": m.partition(":")[2] or "degree",
                         "execuções": len(x),
                         "resolvidas": int(x.solved.sum()),
                         "reparos (todas)": x.n_repairs.mean(),
                         "tempo s (todas)": x.time.mean(),
                         "execuções com reparo": len(y),
                         "reparos (com reparo)": y.n_repairs.mean() if len(y) else np.nan,
                         "tempo s (com reparo)": y.time.mean() if len(y) else np.nan,
                         "pistas alteradas (com reparo)":
                             y.clues_changed.mean() if len(y) else np.nan})
    return md_table(pd.DataFrame(rows), index=False, nd=2) if rows else ""


README_INI = "<!-- RESULTADOS:INICIO -->"
README_FIM = "<!-- RESULTADOS:FIM -->"


def update_block(path: Path, text: str) -> None:
    """Troca o trecho entre os marcadores README_INI/README_FIM por `text`."""
    s = path.read_text(encoding="utf-8")
    if README_INI not in s or README_FIM not in s:
        raise SystemExit(f"marcadores {README_INI} / {README_FIM} não "
                         f"encontrados em {path}")
    a = s.index(README_INI) + len(README_INI)
    b = s.index(README_FIM)
    path.write_text(s[:a] + "\n" + text.strip() + "\n" + s[b:],
                    encoding="utf-8")


def readme_block(df) -> str:
    seeds = sorted(df.seed.unique().tolist())
    cab = (f"Gerado por `python -m sudoku.analysis` a partir de `results.csv` "
           f"({len(df)} execuções, sementes {seeds}; 30 tabuleiros). "
           f"Tempos dependem da máquina. Detalhes em "
           f"`docs/resultados_auto.md`. Resolvidos = x/n, com n = tabuleiros × "
           f"sementes rodadas.")
    return cab + "\n\n" + analise_tables(df)


def build_report(df) -> str:
    out = ["# Resultados gerados automaticamente",
           "",
           "> Gerado por `python -m sudoku.analysis`. Não editar à mão.",
           "",
           f"Execuções: {len(df)} · métodos: {', '.join(df.method.unique())} · "
           f"sementes: {sorted(df.seed.unique().tolist())} · "
           f"tabuleiros: {df.board_idx.nunique()}", ""]
    out += ["## 1. Resumo por dificuldade e método", "",
            md_table(summary_table(df)), "",
            "### Tabelas no formato do ANALISE.md (§2.1–2.3)", "",
            analise_tables(df), ""]
    ht = heuristics_table(df)
    if ht:
        out += ["### Heurísticas do MaxSAT (§2.4)", "", ht, ""]
    if "n_solutions" in df.columns:
        b = df.drop_duplicates("board_idx")
        unsat = b[b.n_solutions == 0].board_idx.tolist()
        multi = b[b.n_solutions > 1].board_idx.tolist()
        out += [f"Tabuleiros sem solução (R1–R4 + pistas inconsistentes): "
                f"{unsat or 'nenhum'}; com mais de uma solução: "
                f"{multi or 'nenhum'}.", ""]
    if {"ltn", "lbm"} <= set(df.method):
        m = paired(df)
        pivot, resumo = q1_cells_diff(m)
        out += ["## 2. Pergunta 1 — solução idêntica? (células diferentes)", "",
                md_table(pivot), "", md_table(resumo), "",
                "## 3. Pergunta 2 — tempo médio (s)", "",
                md_table(q2_time(m)), "",
                "## 4. Pergunta 3 — estabilidade entre sementes", "",
                "Variância populacional entre as sementes, média sobre os "
                "tabuleiros de cada dificuldade.", "",
                md_table(q3_stability(df), index=False), ""]
        tab, n_both, n_same = q4_concordance(m)
        out += ["## 5. Pergunta 4 — matriz de concordância", "",
                "(contagem sobre pares tabuleiro × semente)", "",
                md_table(tab), "",
                f"Quando ambos resolvem ({n_both} pares), "
                f"{n_same} deram exatamente o mesmo tabuleiro.", "",
                "## 6. Pergunta 5 — violações por regra (execuções falhas)", "",
                md_table(q5_rule_pattern(df), index=False, nd=1), ""]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", type=Path, required=True)
    ap.add_argument("--out", type=Path, default=Path("docs/resultados_auto.md"))
    ap.add_argument("--readme", type=Path, default=None,
                    help="README.md com os marcadores RESULTADOS:INICIO/FIM "
                         "para atualizar a tabela de resultados")
    args = ap.parse_args()
    df = pd.read_csv(args.results, dtype={"board_final": str})
    rep = build_report(df)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(rep, encoding="utf-8")
    if args.readme:
        update_block(args.readme, readme_block(df))
    print(rep)


if __name__ == "__main__":
    main()
