"""Tests of the code on made-up postings. No number here says anything about the paper and none is compared with it.

  python3 test/test_all.py            (writes its files in a temporary folder and prints one line per check)
"""
import csv
import random
import subprocess
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import gpt_measures as g  # noqa: E402

fails = 0


def check(name, ok, detail=""):
    global fails
    fails += not ok
    print("PASS" if ok else "FAIL", name, detail)


close = lambda a, b: abs(a - b) < 1e-9
tmp = Path(tempfile.mkdtemp())
defs, techs, in7 = g.load_definitions()

# ---- 1. closed cases of the Gini and of the ranks
check("Gini, all equal", close(g.gini([7] * 9), 0))
check("Gini, one of 9 holds everything", close(g.gini([0] * 8 + [5]), 8 / 9))
check("Gini, same with the small-sample factor", close(g.gini([0] * 8 + [5], True), 1))
check("Gini, (1, 3) is 0.25", close(g.gini([1, 3]), 0.25))
check("Gini, nothing gives no value", g.gini([0, 0]) != g.gini([0, 0]))
x = pd.DataFrame(dict(technology=list("abc"), year=2019, gini_all=[.2, .1, .2], total=9, research=[3, 5, 1], pct_research=[1., 2., 3.], gini_research=[.3, .2, .1]))
r = g.rank_table(x, 2019, {"a", "b", "c"}).set_index("technology")
check("ranks: low Gini first, high count first, ties shared", list(r.loc[["a", "b", "c"], "rank_widespread_use"]) == [2, 1, 2]
      and list(r.loc[["a", "b", "c"], "rank_research_count"]) == [2, 1, 3] and bool(r.loc["a", "rank_widespread_use_tied"]))
check("names: spaces round a slash and letter case", g.norm(" 3D Printing /  Additive Manufacturing (AM)") == g.norm("3D PRINTING/Additive Manufacturing (AM)"))


# ---- 2. a small file counted by hand
def write(folder, main, skills):
    folder.mkdir(parents=True, exist_ok=True)
    for n, h, rows in [("main.csv", ["BGTJobId", "JobDate", "NAICS3", "CleanTitle"], main), ("skills.csv", ["BGTJobId", "SkillCluster", "Skill"], skills)]:
        with open(folder / n, "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(h)
            w.writerows(rows)


main, skills = [], []
# one posting for each of the 27 definition lines, 2019, industry 541, not research (ids d0 to d26)
for i, d in defs.iterrows():
    main.append([f"d{i}", "2019-03-01", "541", "Engineer"])
    skills.append([f"d{i}", d["string"], "x"] if d["field"] == "cluster" else [f"d{i}", "Some Other Cluster", d["string"]])
# research postings, one for each research cluster, each also ML
for i, c in enumerate(g.RESEARCH_CLUSTERS):
    main.append([f"r{i}", "2019-05-02", ["541", "541", "611", "325"][i], "Scientist"])
    skills += [[f"r{i}", c, "s"], [f"r{i}", "machine learning", "Deep Learning"], [f"r{i}", "Machine Learning", "Boosting"]]
main += [["two", "2019-06-01", "336", "Engineer"], ["noind", "2019-06-01", "-999", "Engineer"],      # two technologies; no industry code
         ["late", "2019-11-01", "541", "Engineer"], ["last", "2019-10-31", "336", "Engineer"], ["early", "2009-12-31", "541", "Engineer"],
         ["old", "2010-01-01", "541", "Engineer"], ["title", "2019-07-01", "336", "Market Research Analyst"],
         ["plain", "2019-07-01", "722", "Cook"], ["plain2", "2019-07-01", "611", "Teacher"], ["last", "2019-10-31", "336", "Engineer"]]  # a repeated line
skills += [["two", "Machine Learning", "a"], ["two", "Robotics", "b"], ["noind", "Machine Learning", "a"], ["late", "Machine Learning", "a"],
           ["last", "Machine Learning", "a"], ["early", "Machine Learning", "a"], ["old", "Machine Learning", "a"],
           ["title", "Machine Learning", "a"], ["plain", "Food Service", "Polymer science fiction"], ["lost", "Machine Learning", "a"],
           # near misses that must not count: a skill name where the paper asks for a cluster, and the reverse
           ["plain2", "Teaching", "Machine Learning"], ["plain2", "Blockchain", "Teaching"]]
write(tmp / "hand", main, skills)
subprocess.run([sys.executable, ROOT / "run.py", "--main", tmp / "hand/main.csv", "--skills", tmp / "hand/skills.csv", "--out", tmp / "hand/out", "--chunk", "7"],
               check=True, stdout=subprocess.DEVNULL)
m = pd.read_csv(tmp / "hand/out/measures.csv")
y = m[m["year"] == 2019].set_index("technology")
hand = dict(zip(techs, [1] * 21))                              # one each from the definition lines ...
hand.update({"Business Intelligence": 2, "Cloud Computing": 3, "CRISPR": 2, "Virtual Reality": 2, "Blockchain": 2, "Robotics": 2})
hand["ML"] = 1 + 4 + 1 + 1 + 1 + 1                             # definition, research, two, noind, last, title
check("hand count, postings of 2019, 21 technologies", dict(y["total"]) == hand, str({k: (int(y.loc[k, 'total']), v) for k, v in hand.items() if y.loc[k, 'total'] != v} or ""))
check("hand count, ML research postings and share", y.loc["ML", "research"] == 4 and close(y.loc["ML", "pct_research"], 400 / 9))
check("hand count, ML postings of 2010", int(m[(m["year"] == 2010) & (m["technology"] == "ML")]["total"].iloc[0]) == 1)
c = pd.read_csv(tmp / "hand/out/counts.csv", dtype={"naics3": str}, keep_default_na=False)
ml = c[(c["technology"] == "ML") & (c["year"] == 2019)].groupby("naics3")["postings"].sum().to_dict()
check("hand count, ML by industry", ml == {"541": 3, "611": 1, "325": 1, "336": 3, "none": 1}, str(ml))
# industries met in the file: 325 336 541 611 722 -> ML (1, 3, 3, 1, 0): sorted 0 1 1 3 3, Gini = (-4*0 -2*1 +0*1 +2*3 +4*3) / (5*8) = 0.4
check("hand Gini, ML, counts, zeros kept", close(y.loc["ML", "gini_all"], 0.4), str(y.loc["ML", "gini_all"]))
# research ML: 541 2, 611 1, 325 1, 336 0, 722 0: sorted 0 0 1 1 2 -> (0*1 +2*1 +4*2) / (5*4) = 0.5
check("hand Gini, ML research", close(y.loc["ML", "gini_research"], 0.5), str(y.loc["ML", "gini_research"]))
read_ = pd.read_csv(tmp / "hand/out/gini_readings.csv")
v = read_[(read_["gini_input"] == "counts") & (read_["zeros"] == "drop") & (read_["technology"] == "ML")]["gini_all"].iloc[0]
check("hand Gini, ML, zeros left out", close(v, (-3 - 1 + 3 + 9) / (4 * 8)), str(v))             # 1 1 3 3 -> 0.25
co = pd.read_csv(tmp / "hand/out/cooccurrence.csv")
f = lambda a, b: co[(co["year"] == 2019) & (co["technology"] == a) & (co["also"] == b)]["share"].iloc[0]
check("co-occurrence is not symmetric", close(f("Robotics", "ML"), 1 / 2) and close(f("ML", "Robotics"), 1 / 9))
log = dict(l.rstrip("\n").split("\t", 1) for l in open(tmp / "hand/out/run_log.txt"))
check("log: period, repeated line, posting without a main line", (log["out_of_period"], log["flagged_postings_in_two_lines"], log["flagged_postings_not_in_main_file_or_period"]) == ("2", "1", "3"), str(log))
check("every definition was met, none reported missing", "NEVER MET IN THE SKILLS FILE" not in log)
t7 = pd.read_csv(tmp / "hand/out/table7.csv")
check("the ranking holds the 16 technologies of Table 7", set(t7["technology"]) == in7 and len(t7) == 16)
# switches
pairs, res, never = g.flag_skills([tmp / "hand/skills.csv"], defs)
cnt, _, _ = g.count_postings([tmp / "hand/main.csv"], pairs, res, research_title=True)
check("switch research_title adds the posting with research in its title", int(g.measures(cnt, ["ML"]).query("year == 2019")["research"].iloc[0]) == 5)
cnt, _, _ = g.count_postings([tmp / "hand/main.csv"], pairs, res)
q = lambda **k: g.measures(cnt, ["ML"], **k).query("year == 2019").iloc[0]
check("switch no_industry=all drops the posting without a code from the total", q(no_industry="all")["total"] == 8)
check("switch no_industry=category adds one industry", close(q(no_industry="category")["gini_all"], g.gini([0, 1, 1, 3, 3, 1])))
(tmp / "list.txt").write_text("111\n325\n336\n541\n611\n722\n")
check("switch industries=file", close(q(industries=str(tmp / "list.txt"))["gini_all"], g.gini([0, 0, 1, 1, 3, 3])))
small = defs[defs["technology"] == "ML"]
_, _, never = g.flag_skills([tmp / "hand/skills.csv"], pd.concat([small, small.assign(string="No Such Cluster")], ignore_index=True))
check("a definition that is never met is reported", never == ['ML: cluster "No Such Cluster"'])

code, unread = g.clean_naics(pd.Series(["541", "541.0", "541511", "999990", "-999", "", "54", "31-33"]))
check("industry codes: long ones are cut, 999990 is no industry, a 2-digit code is reported", list(code) == ["541"] * 3 + [g.NONE] * 5
      and list(unread) == [False] * 6 + [True] * 2)
write(tmp / "codes", [["a", "2019-01-02", "54", ""], ["b", "2019-01-02", "999990", ""], ["c", "2019-01-02", "541", ""], ["d", "2019-01-02", "722", ""]],
      [[i, "Machine Learning", "x"] for i in "abcd"])
(tmp / "short.txt").write_text("541\n")
subprocess.run([sys.executable, ROOT / "run.py", "--main", tmp / "codes/main.csv", "--skills", tmp / "codes/skills.csv", "--out", tmp / "codes/out",
                "--industries", tmp / "short.txt"], check=True, stdout=subprocess.DEVNULL)
log = dict(l.rstrip("\n").split("\t", 1) for l in open(tmp / "codes/out/run_log.txt"))
check("log: postings that a code or a list leaves out of the Gini", (log["industry_code_not_read"], log["postings_with_no_industry"], log["postings_outside_industry_list"]) == ("1", "2", "1"))

# ---- 3. a larger random file against a second, plain-Python calculation that shares no code with the first
random.seed(418)
inds = ["111", "221", "325", "334", "336", "441", "511", "522", "541", "561", "611", "622", "722", "923", "", "-999"]
main, skills, truth = [], [], {}
for i in range(4000):
    day = f"{random.randint(2009, 2019)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}"
    ind = random.choices(inds, [1, 2, 4, 5, 6, 2, 9, 9, 20, 9, 4, 8, 3, 1, 9, 9])[0]
    rows = []
    for _ in range(random.randint(0, 4)):
        d = defs.iloc[random.randrange(27)]
        rows.append([d["string"], "x"] if d["field"] == "cluster" else ["Other", d["string"]])
    if random.random() < 0.2:
        rows.append([random.choice(g.RESEARCH_CLUSTERS), "y"])
    rows += [["Communication", "Writing"]] * random.randint(0, 2)
    main.append([str(i), day, ind, "t"])
    skills += [[str(i)] + r for r in rows]
random.shuffle(skills)
write(tmp / "rand", main, skills)
by = defaultdict(list)
for i, a, b in skills:
    by[i].append((a, b))
cell, every = defaultdict(int), defaultdict(int)
for i, day, ind, _ in main:
    if not "2010-01-01" <= day <= "2019-10-31":
        continue
    has = {d["technology"] for _, d in defs.iterrows() if any((a if d["field"] == "cluster" else b) == d["string"] for a, b in by[i])}
    isres = any(a in g.RESEARCH_CLUSTERS for a, _ in by[i])
    ind = ind if ind[:1].isdigit() else None
    for kind in ["all"] + ["research"] * isres:
        every[day[:4], kind, ind] += 1
        for t in has:
            cell[t, day[:4], kind, ind] += 1


def plain_gini(v):                                     # mean absolute difference over twice the mean
    n, s = len(v), sum(v)
    return sum(abs(a - b) for a in v for b in v) / (2 * n * s) if s else None


pairs, res, never = g.flag_skills([tmp / "rand/skills.csv"], defs, chunk=501)
cnt, _, _ = g.count_postings([tmp / "rand/main.csv"], pairs, res, chunk=333)
codes = [x for x in inds if x[:1].isdigit()]
for gi in ("counts", "shares"):
    for z in ("keep", "drop"):
        mm = g.measures(cnt, techs, gini_input=gi, zeros=z)
        wrong = 0
        for _, r in mm.iterrows():
            yy, t = str(int(r["year"])), r["technology"]
            for kind, col, tot in (("all", "gini_all", "total"), ("research", "gini_research", "research")):
                n = [cell[t, yy, kind, i] for i in codes]
                wrong += sum(n) + cell[t, yy, kind, None] != r[tot]
                if gi == "shares":
                    n = [a / every[yy, kind, i] for a, i in zip(n, codes) if every[yy, kind, i]]
                if z == "drop":
                    n = [a for a in n if a]
                e = plain_gini(n) if n else None
                wrong += not (pd.isna(r[col]) if e is None else close(e, r[col]))
        check(f"random file, {gi}, zeros {z}: {len(mm)} technology-years, counts and both Ginis", wrong == 0 and len(mm) == 210, f"{wrong} differ")
print(fails, "failed")
sys.exit(fails > 0)
