"""Tests compare_to_printed.py with a results folder filled with the printed values themselves: all must agree. Then with
one value moved in each block: exactly those must fail. No posting and no made-up result is compared with the paper."""
import sys
import tempfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from compare_to_printed import compare  # noqa: E402
from gpt_measures import RANKS, load_a2  # noqa: E402

P = ROOT / "printed"
t, t8 = (pd.read_csv(P / f, na_values="n/a") for f in ("tables_4_5_6_7.csv", "table_8.csv"))
a1, a2 = pd.read_csv(P / "a11_counts.csv").set_index("technology"), load_a2(P)   # a2 is None when printed/a2_cells.csv is not there: block 3 is then skipped
rows = []
for _, r in pd.concat([t, t8[t8["technology"] != "ML"]]).iterrows():
    k = r["technology"]
    for y in (2010, 2019):
        n, q = r[f"total_{y}"], r[f"research_{y}"]
        rows.append((k, y, r[f"gini_all_{y}"], n, q, 100 * q / n if n else None, r[f"gini_research_{y}"]))
    # one filler year, so that the ten years add up to the totals of Table A1.1
    rows.append((k, 2015, .5, a1.loc[k, "total_2010_2019"] - r["total_2010"] - r["total_2019"], a1.loc[k, "research_2010_2019"] - r["research_2010"] - r["research_2019"], 1, .5))
m = pd.DataFrame(rows, columns=["technology", "year", "gini_all", "total", "research", "pct_research", "gini_research"])
if a2 is not None:
    two = a2.melt(["table", "postings", "year", "technology", "pdf_page"], var_name="sector").pivot_table(index=["technology", "year", "sector"], columns="postings", values="value").reset_index()
else:
    two = pd.DataFrame(columns=["technology", "year", "sector", "all", "research"])
d = Path(tempfile.mkdtemp())


def save(m, two, t7, n):
    m.to_csv(d / "measures.csv", index=False); two.to_csv(d / "counts_2digit.csv", index=False); t7.to_csv(d / "table7.csv", index=False)
    (d / "run_log.txt").write_text(f"year\t2019\npostings_in_period\t{n}\nresearch_postings_in_period\t4269779\n")


t7 = t[["technology", *RANKS]]
save(m, two, t7, 202049236)
a = compare(d)
ok = bool(a["agrees"].all())
print("PASS" if ok else "FAIL", f"printed values against themselves: {a['agrees'].sum()} of {len(a)} agree", a[~a["agrees"]].to_string() if not ok else "")
m2, two2, t72 = m.copy(), two.copy(), t7.copy()
i = m2.index[(m2["technology"] == "GIS") & (m2["year"] == 2019)][0]
m2.loc[i, "gini_all"] += 0.05                                                                       # 1 cell
if a2 is not None:
    j = two2.index[(two2["technology"] == "ML") & (two2["year"] == 2019) & (two2["sector"] == "54")][0]
    two2.loc[j, "all"] *= 1.05                                                                      # 1 cell
t72 = t72.set_index("technology")
t72.loc[["ML", "Robotics"], "rank_research_count"] = [3, 1]                                          # 2 cells, a real swap
t72.loc[["RFID", "Quantum Computing"], "rank_research_spread"] = [15, 14]                            # a swap inside a printed tie: allowed
save(m2, two2, t72.reset_index(), 150000000)                                                        # 1 cell
b = compare(d)
b = b[~b["agrees"]]
n = 5 if a2 is not None else 4                   # without the typed A2 tables the sector cell is not moved
ok2 = len(b) == n
print("PASS" if ok2 else "FAIL", f"{n} values moved: {len(b)} flagged:", "; ".join(b["what"]))
sys.exit(not (ok and ok2))
