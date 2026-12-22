"""From the two vendor files to the paper's Table 7.

  python3 run.py --main 'main/*.csv' --skills 'skills/*.csv' --out results
  python3 run.py --main ... --skills ... --out results --gini-input shares     (see switches.md)

Needs the Burning Glass (now Lightcast) US postings, 2010 to October 2019: one line per posting (id, date, 3-digit NAICS)
and one line per posting and skill (id, skill cluster, skill). Column names: COLUMNS at the top of gpt_measures.py.
"""
import argparse
import glob
import itertools
from pathlib import Path

import pandas as pd

import gpt_measures as g


def main(argv=None):
    p = argparse.ArgumentParser()
    p.add_argument("--main", required=True)
    p.add_argument("--skills", required=True)
    p.add_argument("--out", required=True)
    p.add_argument("--year", type=int, default=2019)
    p.add_argument("--gini-input", choices=["counts", "shares"], default=g.DEFAULTS["gini_input"])
    p.add_argument("--zeros", choices=["keep", "drop"], default=g.DEFAULTS["zeros"])
    p.add_argument("--industries", default=g.DEFAULTS["industries"], help="observed, year, or a text file of 3-digit codes")
    p.add_argument("--no-industry", choices=["gini", "all", "category"], default=g.DEFAULTS["no_industry"])
    p.add_argument("--small-sample", action="store_true")
    p.add_argument("--research-title", action="store_true")
    p.add_argument("--chunk", type=int, default=2_000_000)
    a = p.parse_args(argv)
    main_files, skill_files = sorted(glob.glob(a.main)), sorted(glob.glob(a.skills))
    if not main_files or not skill_files:
        p.error("no file matches --main or --skills")
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    defs, techs, in7 = g.load_definitions()
    pairs, research, never = g.flag_skills(skill_files, defs, a.chunk)
    counts, co, log = g.count_postings(main_files, pairs, research, research_title=a.research_title, chunk=a.chunk)
    log["postings_outside_industry_list"] = 0
    if a.industries not in ("observed", "year"):                       # a list in a file can leave industries out of the Gini
        t = counts[(counts["technology"] == g.ALL) & (counts["naics3"] != g.NONE)]
        log["postings_outside_industry_list"] = int(t.loc[~t["naics3"].isin(g.industry_list(counts, a.year, a.industries)), "postings"].sum())
    s = dict(gini_input=a.gini_input, zeros=a.zeros, industries=a.industries, no_industry=a.no_industry, small_sample=a.small_sample)
    m = g.measures(counts, techs, **s)
    counts.to_csv(out / "counts.csv", index=False)
    co.to_csv(out / "cooccurrence.csv", index=False)
    g.two_digit(counts).to_csv(out / "counts_2digit.csv", index=False)
    m.to_csv(out / "measures.csv", index=False)
    g.rank_table(m, a.year, in7).to_csv(out / "table7.csv", index=False)
    # the ranks under every reading of the Gini, so that no reader has to trust one
    rows = []
    for gi, z in itertools.product(["counts", "shares"], ["keep", "drop"]):
        v = g.measures(counts, techs, **{**s, "gini_input": gi, "zeros": z})
        v = v[v["year"] == a.year]
        r = g.rank_table(v, a.year, in7).merge(v[["technology", "gini_all", "gini_research"]], on="technology")
        rows.append(r.assign(gini_input=gi, zeros=z)[["gini_input", "zeros", "technology", "gini_all", "gini_research",
                                                     "rank_widespread_use", "rank_research_spread"]])
    pd.concat(rows).to_csv(out / "gini_readings.csv", index=False)
    with open(out / "run_log.txt", "w") as f:
        for k, v in {"year": a.year, **s, "research_title": a.research_title, **log}.items():
            f.write(f"{k}\t{v}\n")
        for x in never:
            f.write(f"NEVER MET IN THE SKILLS FILE\t{x}\n")
    for x in never:
        print("warning, never met in the skills file:", x)
    print("written to", out)


if __name__ == "__main__":
    main()
