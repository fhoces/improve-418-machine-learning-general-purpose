"""The method of Goldfarb, Taska and Teodoridis (NBER Working Paper 29767, February 2022), written from the paper.

Not the authors' code: none was found. It has never been run on the postings, which a vendor sells. Page numbers (p...) are
pages of the working paper's PDF. Every choice the paper leaves open is a named setting, explained in switches.md.

Chain: skills file -> technology and research flags -> counts by technology, year, research flag and 3-digit NAICS
       -> four measures per technology and year -> ranks (the paper's Table 7).
"""
import csv
import re
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent

# ---------------------------------------------------------------- settings
# Column names of the vendor's files; change them here to match the delivery. The first five follow another study's public
# reader of the same vendor's files. The title column is a guess and is read only with research_title.
COLUMNS = dict(id="BGTJobId", cluster="SkillCluster", skill="Skill", date="JobDate", naics="NAICS3", title="CleanTitle")
NO_INDUSTRY = {"", "na", "n/a", "nan", "none", "null", "-999", "-999.0", "999", "0", "000"}   # read as "no industry code"

# p15 and the note of Table A1.1 (page 54)
RESEARCH_CLUSTERS = ["Research Methodology", "Laboratory Research", "Medical Research", "Clinical Research"]
PERIOD = ("2010-01-01", "2019-10-31")            # p14; 2019 is ten months and is used as a year

DEFAULTS = dict(
    gini_input="counts",       # counts | shares    (p16 against p13)
    zeros="keep",              # keep | drop        (industries with no posting of the technology)
    industries="observed",     # observed | year | path of a text file with one 3-digit code per line
    no_industry="gini",        # gini: left out of the Gini only | all: left out of every measure | category: one more industry
    small_sample=False,        # True multiplies the Gini by n / (n - 1)
    research_title=False,      # True also counts a posting as research when its title holds the word "research" (rejected on p15)
)
ALL, NONE = "ALL", "none"
A2_MISSING = ("NOT INCLUDED: the typed Tables A2.1 to A2.4 of the paper (postings by 20 two-digit sectors, all and research, 2010 and 2019; "
              "PDF pages 55 to 58 of the working paper). This part is skipped. To run it, type them into printed/a2_cells.csv "
              "(columns table, postings, year, technology, the 20 sector codes 11 to 92, pdf_page).")


def load_a2(folder):
    """The typed Tables A2.1 to A2.4, or None with a one-line message when printed/a2_cells.csv is not there (it is not part of this repository)."""
    f = Path(folder) / "a2_cells.csv"
    if not f.exists():
        if not getattr(load_a2, "said", False):
            print(A2_MISSING)
            load_a2.said = True
        return None
    return pd.read_csv(f, dtype={"table": str})

SECTOR = {"31": "31-33", "32": "31-33", "33": "31-33", "44": "44-45", "45": "44-45", "48": "48-49", "49": "48-49"}


def norm(s):
    """Lower case, single spaces, no space round a slash. The paper itself prints the 3D printing name both ways."""
    return re.sub(r"\s*/\s*", "/", re.sub(r"\s+", " ", str(s))).strip().lower()


def load_definitions(path=HERE / "definitions.csv"):
    d = pd.read_csv(path, dtype=str)
    return d, list(dict.fromkeys(d["technology"])), set(d.loc[d["in_table_7"] == "yes", "technology"])


def read(path, cols, chunk):
    sep = "\t" if re.search(r"\.(tsv|txt)(\.gz|\.zip)?$", str(path)) else ","
    return pd.read_csv(path, sep=sep, usecols=cols, dtype=str, keep_default_na=False, chunksize=chunk,
                       quoting=csv.QUOTE_MINIMAL)


# ---------------------------------------------------------------- 1. flags
def flag_skills(files, definitions, chunk=2_000_000, columns=COLUMNS):
    """One line per posting and skill in; out: (posting, technology) pairs, research postings, definitions never met."""
    c = columns
    want = {"cluster": {}, "skill": {}}
    for i, r in definitions.iterrows():
        want[r["field"]].setdefault(norm(r["string"]), []).append(i)
    tech = definitions["technology"].to_dict()
    research = {norm(x) for x in RESEARCH_CLUSTERS}
    cache = {}
    pairs, res, met, res_met = [], [], set(), set()
    for f in files:
        for d in read(f, [c["id"], c["cluster"], c["skill"]], chunk):
            for field in ("cluster", "skill"):
                col = d[c[field]]
                for v in col.unique():
                    if v not in cache:
                        cache[v] = norm(v)
                n = col.map(cache)
                hit = n.isin(want[field])
                for v, ids in d.loc[hit, c["id"]].groupby(n[hit]):
                    for k in want[field][v]:
                        met.add(k)
                        pairs.append(pd.DataFrame({"id": ids.str.strip().to_numpy(), "technology": tech[k]}))
                if field == "cluster":
                    r = n.isin(research)
                    res.append(d.loc[r, c["id"]].str.strip())
                    res_met |= set(n[r].unique())
        # one line per pair, file by file, so memory stays with the flagged postings
        if pairs:
            pairs = [pd.concat(pairs, ignore_index=True).drop_duplicates()]
        if res:
            res = [pd.concat(res, ignore_index=True).drop_duplicates()]
    pairs = pairs[0] if pairs else pd.DataFrame({"id": [], "technology": []}, dtype=str)
    research_ids = pd.Index(res[0]) if res else pd.Index([])
    never = [f"{r['technology']}: {r['field']} \"{r['string']}\"" for i, r in definitions.iterrows() if i not in met]
    never += [f'research: cluster "{x}"' for x in RESEARCH_CLUSTERS if norm(x) not in res_met]
    return pairs, research_ids, never


def clean_naics(s):
    """The 3-digit code, or NONE. Longer codes are cut to three digits. Second value: codes that are there and cannot be read."""
    s = s.str.strip().str.replace(r"\.0$", "", regex=True)
    blank = s.str.lower().isin(NO_INDUSTRY) | s.str[:3].isin(NO_INDUSTRY)          # 999990, "unclassified", is no industry
    ok = ~blank & s.str.match(r"^\d{3}")
    return s.str[:3].where(ok, NONE), ~blank & ~ok


# ---------------------------------------------------------------- 2. counts
def count_postings(files, pairs, research_ids, period=PERIOD, research_title=False, chunk=2_000_000, columns=COLUMNS):
    """Counts by technology, year, research flag (0/1) and 3-digit industry; the technology ALL holds every posting.
    Also the co-occurrence shares of the paper's Tables 3a and 3b, and a small log."""
    c = columns
    cols = [c["id"], c["date"], c["naics"]] + ([c["title"]] if research_title else [])
    flagged = pd.Index(pairs["id"].unique())
    totals, kept, log = [], [], dict(lines_read=0, out_of_period=0, date_not_read=0, industry_code_not_read=0)
    lo, hi = pd.Timestamp(period[0]), pd.Timestamp(period[1])
    for f in files:
        for d in read(f, cols, chunk):
            log["lines_read"] += len(d)
            when = pd.to_datetime(d[c["date"]].str.strip(), errors="coerce", format="mixed").dt.normalize()
            log["date_not_read"] += int(when.isna().sum())
            inside = when.between(lo, hi)
            log["out_of_period"] += int((~inside & when.notna()).sum())
            d, when = d[inside], when[inside]
            ids = d[c["id"]].str.strip()
            is_res = ids.isin(research_ids)
            if research_title:
                is_res |= d[c["title"]].str.contains(r"\bresearch\b", case=False, regex=True)
            code, unread = clean_naics(d[c["naics"]])
            log["industry_code_not_read"] += int(unread.sum())                # for example a 2-digit code: counted as no industry
            x = pd.DataFrame({"id": ids, "year": when.dt.year, "research": is_res.astype(int), "naics3": code})
            totals.append(x.groupby(["year", "research", "naics3"]).size())
            kept.append(x[ids.isin(flagged)])
    kept = pd.concat(kept, ignore_index=True)
    log["flagged_postings_in_two_lines"] = int(kept["id"].duplicated().sum())
    kept = kept.drop_duplicates("id")                                     # first line kept
    log["flagged_postings_not_in_main_file_or_period"] = int((~flagged.isin(kept["id"])).sum())
    t = pd.concat(totals).groupby(level=[0, 1, 2]).sum().rename("postings").reset_index()
    t.insert(0, "technology", ALL)
    m = pairs.merge(kept, on="id")                                        # p15: a posting counts for each of its technologies
    k = m.groupby(["technology", "year", "research", "naics3"]).size().rename("postings").reset_index()
    counts = pd.concat([t, k], ignore_index=True)
    log["postings_in_period"] = int(t["postings"].sum())
    log["postings_with_no_industry"] = int(t.loc[t["naics3"] == NONE, "postings"].sum())
    log["research_postings_in_period"] = int(t.loc[t["research"] == 1, "postings"].sum())
    return counts, cooccurrence(m), log


def cooccurrence(m):
    """Share of the postings of the row's technology that also carry the column's (p20)."""
    out = []
    for y, g in m.groupby("year"):
        x = pd.crosstab(g["id"], g["technology"]).clip(upper=1)
        n = x.T @ x
        s = n.div(np.diag(n), axis=0)
        out.append(s.rename_axis("technology").reset_index().melt("technology", var_name="also", value_name="share").assign(year=y))
    return pd.concat(out, ignore_index=True)[["year", "technology", "also", "share"]] if out else pd.DataFrame()


# ---------------------------------------------------------------- 3. measures
def gini(x, small_sample=False):
    """0 when all values are equal, (n - 1) / n when one of n holds everything (1 with small_sample). NaN when all are zero."""
    x = np.sort(np.asarray(x, dtype=float))
    n, s = len(x), x.sum()
    if n == 0 or s <= 0:
        return np.nan
    g = float(((2 * np.arange(1, n + 1) - n - 1) * x).sum() / (n * s))
    return g * n / (n - 1) if small_sample and n > 1 else g


def industry_list(counts, year, how):
    a = counts[(counts["technology"] == ALL) & (counts["naics3"] != NONE)]
    if how == "observed":
        return sorted(a["naics3"].unique())
    if how == "year":
        return sorted(a.loc[a["year"] == year, "naics3"].unique())
    return sorted({l.strip()[:3] for l in open(how) if re.match(r"\s*\d{3}", l)})


def one_gini(counts, tech, year, research_only, s):
    c = counts[(counts["year"] == year) & ((counts["research"] == 1) | (not research_only))]
    inds = industry_list(counts, year, s["industries"]) + ([NONE] if s["no_industry"] == "category" else [])
    x = c[c["technology"] == tech].groupby("naics3")["postings"].sum().reindex(inds, fill_value=0).astype(float)
    if s["gini_input"] == "shares":                                       # share of the industry's own postings
        base = c[c["technology"] == ALL].groupby("naics3")["postings"].sum().reindex(inds, fill_value=0)
        x = (x / base)[base > 0]                                          # an industry with no posting at all has no share
    if s["zeros"] == "drop":
        x = x[x > 0]
    return gini(x, s["small_sample"])


def measures(counts, technologies, **settings):
    s = {**DEFAULTS, **settings}
    rows = []
    for y in sorted(counts["year"].unique()):
        for t in technologies:
            c = counts[(counts["technology"] == t) & (counts["year"] == y)]
            if s["no_industry"] == "all":
                c = c[c["naics3"] != NONE]
            total, res = int(c["postings"].sum()), int(c.loc[c["research"] == 1, "postings"].sum())
            rows.append(dict(technology=t, year=int(y), gini_all=one_gini(counts, t, y, False, s), total=total, research=res,
                             pct_research=100 * res / total if total else np.nan, gini_research=one_gini(counts, t, y, True, s)))
    return pd.DataFrame(rows)


# ---------------------------------------------------------------- 4. ranks
RANKS = {"rank_widespread_use": ("gini_all", True), "rank_research_count": ("research", False),
         "rank_research_share": ("pct_research", False), "rank_research_spread": ("gini_research", True)}


def rank_table(m, year, keep):
    """Table 7: low Gini first, high count and high share first. Equal values share the best rank and are marked tied."""
    d = m[(m["year"] == year) & m["technology"].isin(keep)].set_index("technology")
    out = pd.DataFrame(index=d.index)
    for name, (col, up) in RANKS.items():
        out[name] = d[col].rank(method="min", ascending=up).astype("Int64")
        out[name + "_tied"] = d[col].duplicated(keep=False) & d[col].notna()
    return out.sort_values(["rank_research_spread", "rank_research_count"]).reset_index()


def two_digit(counts):
    """Counts by the 20 sectors of the paper's Tables A2.1 to A2.4."""
    c = counts[counts["naics3"] != NONE].copy()
    c["sector"] = c["naics3"].str[:2].map(lambda x: SECTOR.get(x, x))
    a = c.groupby(["technology", "year", "sector"])["postings"].sum().rename("all")
    r = c[c["research"] == 1].groupby(["technology", "year", "sector"])["postings"].sum().rename("research")
    return pd.concat([a, r], axis=1).fillna(0).astype(int).reset_index()
