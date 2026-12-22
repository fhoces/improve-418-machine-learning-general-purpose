"""For a holder of the postings: the results folder of run.py against the numbers the paper prints, in the order of targets.md.

  python3 compare_to_printed.py results

A value agrees when it rounds to the printed digits or lies within 4 percent. A rank agrees when it is the printed one, or
when the printed values behind it are equal at the printed digits and the two technologies have swapped.
Never run it on made-up postings.
"""
import sys
from pathlib import Path

import pandas as pd

from gpt_measures import RANKS, load_a2

P = Path(__file__).resolve().parent / "printed"


def agrees(mine, printed, digits):
    if pd.isna(printed) or pd.isna(mine):
        return pd.isna(printed) and (pd.isna(mine) or mine == 0)
    return abs(mine - printed) <= max(0.5 * 10 ** -digits + 1e-9, 0.04 * abs(printed))


def compare(folder):
    R = Path(folder)
    m = pd.read_csv(R / "measures.csv").set_index(["technology", "year"])
    log = dict(l.rstrip("\n").split("\t", 1) for l in open(R / "run_log.txt"))
    if log.get("year") != "2019":
        sys.exit("run.py must be run with --year 2019: the printed Table 7 is for 2019")
    out = []
    add = lambda block, what, mine, printed, d: out.append((block, what, mine, printed, agrees(mine, printed, d)))
    add("1 totals", "postings, p14", int(log["postings_in_period"]), 202049236, 0)
    add("1 totals", "research postings, p15", int(log["research_postings_in_period"]), 4269779, 0)
    for _, r in pd.read_csv(P / "a11_counts.csv").iterrows():
        x = m.xs(r["technology"])[["total", "research"]].sum()
        add("2 Table A1.1", r["technology"] + ", total", x["total"], r["total_2010_2019"], 0)
        add("2 Table A1.1", r["technology"] + ", research", x["research"], r["research_2010_2019"], 0)
    a2 = load_a2(P)                                                        # block 3 is skipped when the typed Tables A2.1 to A2.4 are not there
    if a2 is not None:
        two = pd.read_csv(R / "counts_2digit.csv", dtype={"sector": str}).set_index(["technology", "year", "sector"])
        for _, r in a2.iterrows():
            for s in a2.columns[4:24]:
                k = (r["technology"], r["year"], s)
                add(f"3 Table {r['table']}", f"{k[0]}, sector {s}", int(two.loc[k, r["postings"]]) if k in two.index else 0, r[s], 0)
    t = pd.read_csv(P / "tables_4_5_6_7.csv", na_values="n/a")
    t8 = pd.read_csv(P / "table_8.csv", na_values="n/a")
    for d, names, share in ((t, ("4 Table 4 or 5, counts", "5 Table 4, Gini", "6 Table 6, Gini"), 1), (t8, ("7 Table 8", "7 Table 8", "7 Table 8"), 2)):
        for _, r in d.iterrows():
            for y in (2010, 2019):
                x = m.loc[(r["technology"], y)] if (r["technology"], y) in m.index else pd.Series(dict(total=0, research=0, pct_research=float("nan"), gini_all=float("nan"), gini_research=float("nan")))
                for b, mine, printed, dig in ((0, "total", "total", 0), (0, "research", "research", 0), (0, "pct_research", "pct_research", share),
                                              (1, "gini_all", "gini_all", 2), (2, "gini_research", "gini_research", 2)):
                    add(names[b], f"{r['technology']}, {mine}, {y}", x[mine], r[f"{printed}_{y}"], dig)
    r7 = pd.read_csv(R / "table7.csv").set_index("technology")
    col = {"gini_all": "gini_all_2019", "research": "research_2019", "pct_research": "pct_research_2019", "gini_research": "gini_research_2019"}
    for rk, (c, _) in RANKS.items():
        for _, r in t.iterrows():
            same = t.loc[t[col[c]] == r[col[c]], rk]                       # printed ranks of the technologies tied at the printed digits
            mine = r7.loc[r["technology"], rk]
            out.append(("8 Table 7, ranks", f"{r['technology']}, {rk}", mine, r[rk], bool(same.min() <= mine <= same.max())))
    return pd.DataFrame(out, columns=["block", "what", "computed", "printed", "agrees"])


if __name__ == "__main__":
    d = compare(sys.argv[1])
    d.to_csv(Path(sys.argv[1]) / "against_printed.csv", index=False)
    s = d.groupby("block")["agrees"].agg(["sum", "count"])
    for b, r in s.iterrows():
        print(f"{b}: {r['sum']} of {r['count']} agree")
    print("Table 7", "MATCHES" if d[d["block"].str.startswith("8")]["agrees"].all() else "does not match")
