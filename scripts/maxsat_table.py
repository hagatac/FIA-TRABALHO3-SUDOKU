"""Tabelas do MaxSAT para a §2.4 e as perguntas 8 e 9 do ANALISE.md (Pessoa 4).

Uso (na raiz do projeto):
    python -m scripts.maxsat_table results.csv
    python -m scripts.maxsat_table results.csv --out docs/resultados_maxsat.md

O results.csv vem de `python -m sudoku.experiments` e precisa ter métodos como
`ltn+maxsat:degree`, `lbm+maxsat:random` etc. (sem sufixo = degree).
"""
import argparse
import pandas as pd
from sudoku.analysis import md_table

HEURISTICAS = ["degree", "random", "greedy"]


def separar(metodo):
    """'lbm+maxsat:random' -> ('lbm', 'random'); 'ltn' -> ('ltn', None)."""
    base, _, h = metodo.partition(":")
    solver = base.split("+")[0]
    return solver, ((h or "degree") if "+maxsat" in base else None)


def pct(x):
    return f"{100 * x:.1f}%"


def montar(df):
    df = df.copy()
    df[["solver", "heur"]] = df["method"].apply(lambda m: pd.Series(separar(m)))
    df["solved"] = df["solved"].astype(float)
    com = df[df["heur"].notna()]
    out = []

    # 1) formato do template (§2.4): uma linha por heurística, LTN e LBM juntos
    t1 = (com.groupby("heur").agg(reparos=("n_repairs", "mean"), tempo=("time", "mean"))
             .reindex([h for h in HEURISTICAS if h in set(com["heur"])]))
    t1.columns = ["Nº médio de reparos", "Tempo médio (s)"]
    t1.index.name = "Heurística"
    out += ["## §2.4 — formato do template (LTN e LBM juntos)", "", md_table(t1, nd=3), ""]

    # 2) detalhe por solver
    linhas = []
    for (solver, h), g in com.groupby(["solver", "heur"], sort=False):
    	linhas.append({"solver": solver, "heurística": h, "execuções": len(g),
                       "resolvidos": pct(g["solved"].mean()),
                       "reparos (média)": g["n_repairs"].mean(),
                       "reparos (só onde houve)": g.loc[g["n_repairs"] > 0, "n_repairs"].mean(),
                       "tempo médio (s)": g["time"].mean(),
                       "pistas alteradas (média)": g["clues_changed"].mean()})
    t2 = pd.DataFrame(linhas)
    out += ["## Detalhe por solver e heurística", "", md_table(t2, index=False, nd=3), ""]

    # 3) pergunta 9: quem se beneficia mais do MaxSAT
    linhas = []
    for solver in sorted(set(df["solver"])):
        for dif in ["easy", "medium", "hard"]:
            base = df[(df["solver"] == solver) & (df["heur"].isna()) & (df["difficulty"] == dif)]
            if base.empty:
                continue
            lin = {"solver": solver, "dificuldade": dif,
                   "sem MaxSAT": pct(base["solved"].mean())}
            for h in HEURISTICAS:
                g = df[(df["solver"] == solver) & (df["heur"] == h) & (df["difficulty"] == dif)]
                lin[f"+{h}"] = pct(g["solved"].mean()) if len(g) else "—"
            linhas.append(lin)
    if linhas:
        out += ["## Pergunta 9 — taxa de solução sem e com MaxSAT", "",
                md_table(pd.DataFrame(linhas), index=False), ""]

    # 4) pergunta 8: tabuleiros em que houve reparo (média de reparos por semente)
    precisou = com[com["n_repairs"] > 0][["solver", "board_idx"]].drop_duplicates()
    if len(precisou):
        sel = com.merge(precisou, on=["solver", "board_idx"])
        p = (sel.pivot_table(index=["solver", "board_idx", "difficulty"], columns="heur",
                             values="n_repairs", aggfunc="mean")
                .reindex(columns=[h for h in HEURISTICAS if h in set(sel["heur"])]))
        out += ["## Pergunta 8 — reparos por tabuleiro (só onde algum reparo foi preciso; "
                "média das sementes)", "", md_table(p, nd=2), ""]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("results")
    ap.add_argument("--out", default=None)
    args = ap.parse_args()
    texto = montar(pd.read_csv(args.results))
    if args.out:
        open(args.out, "w", encoding="utf-8").write(texto)
        print("escrito", args.out)
    else:
        print(texto)


if __name__ == "__main__":
    main()
