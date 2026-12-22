"""Checks that use only values printed in the paper (typed in printed/). Nothing here is computed from job postings.

1. The last link: the ranks of the printed Tables 4 to 6 against the printed Table 7.
2. The research share against the two printed counts.
3. The typed appendix tables against each other (the lines on Tables A2.1 to A2.4 need printed/a2_cells.csv, not in this repository).
4. Which reading of the Gini coefficient the printed tables allow (the smallest Gini that the printed counts by
   2-digit sector permit at the 3-digit level, against the printed Gini).
Writes the result to the file given as the first argument, or to the screen.
"""
import csv
import random
import sys
from pathlib import Path

import pandas as pd

from gpt_measures import A2_MISSING, RANKS, gini, load_a2, rank_table

P = Path(__file__).resolve().parent / "printed"
out = open(sys.argv[1], "w") if len(sys.argv) > 1 else sys.stdout
say = lambda *a: print(*a, file=out)
fail = 0


def check(name, ok, detail=""):
    global fail
    fail += not ok
    say(f"{'PASS' if ok else 'FAIL'}  {name}{': ' + detail if detail else ''}")


t = pd.read_csv(P / "tables_4_5_6_7.csv", na_values="n/a")
t8 = pd.read_csv(P / "table_8.csv", na_values="n/a")
a1 = pd.read_csv(P / "a11_counts.csv")
a2 = load_a2(P)           # None when the typed Tables A2.1 to A2.4 are not there: parts 3 (A2 lines) and 4 are then skipped
S = list(a2.columns[4:24]) if a2 is not None else []

say("1. LAST LINK ONLY: Table 7 from the printed Tables 4 to 6 (no posting was read)")
m = t.rename(columns={"gini_all_2019": "gini_all", "research_2019": "research", "pct_research_2019": "pct_research",
                      "gini_research_2019": "gini_research"}).assign(year=2019)
r = rank_table(m, 2019, set(t["technology"])).set_index("technology")
bad, ties, exact = [], [], 0
for col in RANKS:
    for _, x in t.iterrows():
        k, printed, mine = x["technology"], x[col], int(r.loc[x["technology"], col])
        size = int((m[RANKS[col][0]] == m.loc[m["technology"] == k, RANKS[col][0]].iloc[0]).sum())
        exact += size == 1 and printed == mine
        if size > 1:
            ties.append((col, k, mine, printed))
        if not mine <= printed <= mine + size - 1:
            bad.append((col, k, mine, printed))
check("64 ranks of Table 7", not bad, f"{exact} equal, {len(ties)} inside a tie of the printed digits, {len(bad)} wrong {bad or ''}")
for col, k, mine, printed in ties:
    say(f"      tie: {col}, {k}: shared rank {mine}, printed {printed}")

say("\n2. Research share = research postings / postings, at the printed digit")
for d, y, dig in [(t, 2019, 1), (t, 2010, 1), (t8, 2019, 2), (t8, 2010, 2)]:
    x = d[d[f"total_{y}"] > 0]
    v = 100 * x[f"research_{y}"] / x[f"total_{y}"]
    off = x[(v - x[f"pct_research_{y}"]).abs() > 0.5 * 10 ** -dig + 1e-9]
    check(f"Table {'5' if dig == 1 else '8b'}, {y}", off.empty, f"{len(x) - len(off)} of {len(x)} lines " + "; ".join(
        f"{k}: {v[i]:.2f} against {x.loc[i, f'pct_research_{y}']}" for i, k in off["technology"].items()))

say("\n3. The typed appendix tables")
check("Table A1.1, research + non-research = total", (a1.iloc[:, 1] + a1.iloc[:, 2] == a1.iloc[:, 3]).all(), f"{len(a1)} lines")
both = pd.concat([t, t8[t8["technology"] != "ML"]]).set_index("technology")
A = a1.set_index("technology").reindex(both.index)
check("Table A1.1 totals hold 2010 + 2019", (A["total_2010_2019"] >= both["total_2010"] + both["total_2019"]).all()
      and (A["research_2010_2019"] >= both["research_2010"] + both["research_2019"]).all(), "21 lines, all and research")
if a2 is None:
    say('SKIPPED  the lines on Tables A2.1 to A2.4. ' + A2_MISSING)
else:
    cells = {n: g.set_index("technology")[S] for n, g in a2.groupby("table")}
    check("ML row sums of A2.2 and A2.4", (cells["A2.2"].loc["ML"].sum(), cells["A2.4"].loc["ML"].sum()) == (108938, 15225))
    for res, al, y in [("A2.3", "A2.1", 2010), ("A2.4", "A2.2", 2019)]:
        over = [(k, s, int(cells[res].loc[k, s]), int(cells[al].loc[k, s])) for k in cells[al].index for s in S
                if cells[res].loc[k, s] > cells[al].loc[k, s]]
        check(f"{res} cell never above {al} cell", not over, f"{len(cells[al]) * 20} cells {over or ''}")
        for n, tot in [(al, "total"), (res, "research")]:
            gap = [(k, int(cells[n].loc[k].sum()), int(both.loc[k, f"{tot}_{y}"])) for k in cells[n].index
                   if cells[n].loc[k].sum() > both.loc[k, f"{tot}_{y}"]]
            share = cells[n].sum(axis=1).sum() / both[f"{tot}_{y}"].sum()
            check(f"{n} row sums never above the printed {tot} of {y}", not gap,
                  f"the sector tables hold {100 * share:.0f} percent of the postings {gap or ''}")

say("\n4. Which reading of the Gini do the printed tables allow?")
if a2 is None:
    say("SKIPPED  " + A2_MISSING + " The results of an earlier run with them are in out/gini_floor.csv.")
    say(f"\n{fail} failed")
    sys.exit(fail > 0)
say("   Input: the printed counts by 2-digit sector, and the 99 three-digit industries of the 2017 NAICS (Census Bureau).")
N = {r["sector"]: int(r["three_digit_industries"]) for r in csv.DictReader(open(P / "naics2017_industries_by_sector.csv"))}
random.seed(1)


def floor_zeros_in(row):
    """Smallest possible Gini on counts over all 99 industries: each sector's postings spread evenly over its industries."""
    return gini([row[s] / N[s] for s in S for _ in range(N[s])])


def lowest_zeros_out(row, starts=60):
    """Lowest Gini found when empty industries are left out (a search over how many industries of each sector are used)."""
    f = lambda k: gini([row[s] / k[s] for s in k for _ in range(k[s])])
    best = 1
    for _ in range(starts):
        k = {s: random.randint(1, N[s]) for s in S if row[s] > 0}
        v, moved = f(k), True
        while moved:
            moved = False
            for s in k:
                for n in range(1, N[s] + 1):
                    old, k[s] = k[s], n
                    w = f(k)
                    if w < v - 1e-12:
                        v, moved = w, True
                    else:
                        k[s] = old
        best = min(best, v)
    return best


tally = {}
rows = []
for _, x in a2.iterrows():
    k, y, kind = x["technology"], x["year"], x["postings"]
    if x[S].sum() == 0:
        continue
    printed = both.loc[k, f"gini_{kind}_{y}"]
    lo, lo0 = floor_zeros_in(x), lowest_zeros_out(x, 60 if y == 2019 else 10)
    rows.append([k, y, kind, int(x[S].sum()), printed, f"{lo:.3f}", f"{lo0:.3f}", lo > printed + 0.005, lo0 > printed + 0.005])
    a = tally.setdefault((kind, y), [0, 0, 0])
    a[0] += 1; a[1] += rows[-1][-2]; a[2] += rows[-1][-1]
with open(Path(__file__).resolve().parent / "out" / "gini_floor.csv", "w") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow(["technology", "year", "postings", "postings_with_sector", "printed_gini", "lowest_possible_counts_zeros_in",
                "lowest_found_counts_zeros_out", "printed_below_lowest_zeros_in", "printed_below_lowest_zeros_out"])
    w.writerows(rows)
for (kind, y), a in tally.items():
    say(f"   {kind} postings, {y}: printed Gini below the lowest possible in {a[1]} of {a[0]} technologies with zeros in; "
        f"below the lowest found in {a[2]} with zeros out")
z = next(r for r in rows if r[0] == "ML" and r[1] == 2019 and r[2] == "all")
say(f"   ML, all postings, 2019: printed {z[4]}, lowest possible on counts with zeros in {z[5]}")
say(f"\n{fail} failed")
sys.exit(fail > 0)
