# Choices the paper leaves open

p = page of the working paper's PDF. Defaults are at the top of gpt_measures.py and are options of run.py.

1. **Input of the Gini** (`--gini-input counts` or `shares`). p16 says the Gini is computed "on job postings by 3-digit NAICS": counts.
   p13 says it is "based on the percentage of technology skill types in job postings across industries": the technology's share of
   each industry's own postings. (The share of the technology's postings that falls in each industry gives the same Gini as counts, so
   it is not a third reading.) Default: counts.
   **The printed tables rule out the default as it stands, counts over all 99 industries with empty ones at zero.** Tables A2.1 to
   A2.4 print the counts by 2-digit sector. Spreading each sector's count evenly over its 3-digit industries gives the smallest Gini
   that counts can have over the 99 industries of the 2017 NAICS. In 2019 the printed Gini is below that floor for 12 of 21
   technologies (all postings) and 8 of 21 (research postings). For machine learning it is 0.65 against a floor of 0.686.
   Two readings are left. (a) `shares`. It cannot be tested from the paper, which prints no total of postings by industry.
   (b) Counts over fewer industries, for example without the empty ones (`--zeros drop`). Then the floor is lower and the conflict stays
   for Business Intelligence only (2010 and 2019; in 2019: 0.42 printed, 0.435 the lowest found by a search). Such a floor needs each sector's postings
   to be evenly spread, which real postings are not, so (b) is less likely than the count of conflicts says. That is a judgment, not a
   proof. A holder of the data should try `shares` first, then `--zeros drop`.
   Limits of this argument: it takes the postings with a sector code to be the same as those with a 3-digit code, the usual Gini
   formula, and the public list of industries. The table is out/gini_floor.csv. It was made from the typed Tables A2.1 to A2.4, which are not in this repository (see the report).
   Every run writes gini_readings.csv: the Ginis and ranks under both inputs, with and without empty industries.
2. **Industries with no posting of the technology** (`--zeros keep` or `drop`). Not stated. p13 calls "small and zero values"
   informative. Default: keep.
3. **List of industries** (`--industries observed`, `year` or a file). Not stated, nor is the NAICS vintage. Default: every 3-digit code
   met in the data in the period.
4. **Postings with no industry code** (`--no-industry gini`, `all` or `category`). Not mentioned. Tables 4 and 5 hold more postings than
   Tables A2.1 to A2.4 (machine learning in 2019: 152,002 against 108,938; research 19,772 against 15,225), so the totals and the
   research share use all postings. Default: out of the Gini only.
   A code that starts with 999 (unclassified) is read as no code. A code with fewer than three digits is read as no code too, and
   run_log.txt gives the number of such postings, and of postings that a list in a file leaves out of the Gini.
5. **Small-sample factor** (`--small-sample`). Formula not printed. Default: off.
6. **Research from titles** (`--research-title`). The paper rejects titles (p15). Default: off. The pattern (the word "research") is
   ours, and so is the name of the title column.
7. **Ties.** Not stated. The code gives equal values the same rank and marks them. In the printed tables four pairs tie at two digits.
8. **The ten months of 2019.** Used as a year, as in the paper. No rank or share depends on it.
9. **Repeated postings.** The vendor removes duplicates (p14). If a flagged posting has two lines in the main file, the first is kept
   and the number is written in run_log.txt. The totals of all postings are not checked for repeats.
10. **Spelling.** Names are matched without letter case and with no space round a slash. A definition never met in the skills file is
    printed as a warning. Later deliveries of the data may use other cluster names. One name of Table A1.1, "CRISPR-DM" (p50), is close to CRISP-DM,
    a method of data mining. It may be a misprint, or the vendor's own name (not known to us). It is kept as printed. If the warning
    names it, look for "CRISP-DM" in the vendor's list.
