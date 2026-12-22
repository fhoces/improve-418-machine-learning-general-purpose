"""Robustness, not a result: the two Gini measures by 2-digit sector, from the counts PRINTED in Tables A2.1 to A2.4.

The paper says its findings hold with 2-digit industries (footnote 5, p16) and prints the counts, not the Ginis.
So there is no printed value to compare with, and nothing here is computed from postings. Standard Gini on counts over the
20 printed sectors, zeros kept. Writes the table to the file given as the first argument.
Needs printed/a2_cells.csv, which is not in this repository: without it the script says so and stops, leaving the file as it is."""
import sys
from pathlib import Path

import pandas as pd

from gpt_measures import gini, load_a2, load_definitions

P = Path(__file__).resolve().parent / "printed"
a = load_a2(P)
if a is None:                                  # the typed tables are not in this repository: the file given as argument is left as it is
    sys.exit(0)
S = list(a.columns[4:24])
a["gini"] = [gini(r) for r in a[S].to_numpy()]
w = a.pivot(index="technology", columns=["postings", "year"], values="gini")
w.columns = [f"gini2_{p}_{y}" for p, y in w.columns]
_, techs, in7 = load_definitions()
w = w.reindex(techs)
t = pd.read_csv(P / "tables_4_5_6_7.csv").set_index("technology")
sixteen = w.index.isin(in7)
w["rank2_widespread_use"] = w.loc[sixteen, "gini2_all_2019"].rank().astype("Int64")
w["printed_rank_widespread_use"] = t["rank_widespread_use"].astype("Int64")
w["rank2_research_spread"] = w.loc[sixteen, "gini2_research_2019"].rank().astype("Int64")
w["printed_rank_research_spread"] = t["rank_research_spread"].astype("Int64")
w.round(3).to_csv(sys.argv[1])
print(w.round(3).to_string())
for x in ("widespread_use", "research_spread"):
    print(f"rank correlation with the printed ranks, {x}: {w[f'rank2_{x}'].astype(float).corr(w[f'printed_rank_{x}'].astype(float)):.2f}")
