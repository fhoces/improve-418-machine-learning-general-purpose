# Improvement report: job postings and general purpose technologies

| | |
|---|---|
| Study | Could Machine Learning be a General Purpose Technology? A Comparison of Emerging Technologies Using Data from Online Job Postings |
| Authors | Avi Goldfarb, Bledi Taska and Florenta Teodoridis, 2022 |
| Version used | NBER Working Paper 29767, February 2022, https://www.nber.org/papers/w29767. The later article (Research Policy 52(1), 2023, https://doi.org/10.1016/j.respol.2022.104653) was not seen |
| Census score before | 2 of 6: method described in detail; no code or data published |
| Census score after | 3 of 6: code written by the census project from the paper, never run on the job postings; mark "our code" |
| Date | 22 December 2026 |
| Done by | Claude Opus 5.6 (claude-opus-5-6); plan by Claude Fable 5.2; second check on the same day by another Claude Opus 5.6 agent; under the census project's improvement protocol |
| Cost | 4.45 dollars at API list prices: 2.91 for the searches, the code and its checks and 1.54 for the second check, both of 22 December |

## 1. Summary
The paper describes its method in detail and comes with no code and no data. This repository adds code that goes from a vendor's job
postings to the paper's main table, the ranking of 16 technologies in Table 7. The postings are commercial and were not obtained. **The code
has never run on the job postings.** It has run only on small made-up files that test it. **Ranking the printed Tables 4 to 6 checks the last link
only**: the sorting, from values the paper prints. The new score means that the method now exists as code, not that the result was reproduced.

## 2. What the authors published
The paper, and nothing else that was found. It has no statement on data or code. Places searched on 22 December 2026, by script or
public API (full list in `out/places.tsv`):

- DataCite, which covers the deposits of openICPSR, Mendeley Data, Zenodo, Harvard Dataverse, OSF and Figshare: deposits of the
  authors for other papers, none for this one. Zenodo, OSF and GitHub searched directly: nothing.
- The websites of Goldfarb and Teodoridis, and Teodoridis's CV and faculty page: links to the article only.
- Not looked at: the article and its supplementary files (the publisher's page refuses scripts), Harvard Dataverse's own search (timed
  out on each of five tries), a page of Taska (no address known), Goldfarb's faculty page (its address has changed), the SSRN copy. The NBER page
  refused the script on that day. A copy saved on 17 November 2026 holds no link to code or data.

The authors did publish the code of another paper on the same data (openICPSR 117124, on health care). It was not opened or used.

## 3. What was improved
All of it is in `improved/`.

- **Definitions as data.** `definitions.csv` holds the 27 skill and skill cluster names that define the 21 technologies, each with its
  page (Table A1.1, PDF pages 44 to 53). `notes.md` gives the place in the paper of every step.
- **The chain in code.** `gpt_measures.py` and `run.py` flag postings by technology, flag research postings, count them by year and
  3-digit industry, compute the four measures (Gini of postings, number and share of research postings, Gini of research postings) and
  rank the technologies. They also write the overlap of technologies (Tables 3a and 3b) and the counts by 2-digit sector (Appendix 2).
- **Open choices as switches.** `switches.md` lists ten choices the paper leaves open, with a default and the alternatives.
- **Targets for a holder of the data.** `printed/` holds the paper's Tables 4 to 8 and the counts of Table A1.1 as files. `targets.md` gives the
  order to meet them, and `compare_to_printed.py` makes the comparison (328 values here, 2,008 with the typed Tables A2.1 to A2.4).
  **The typed Tables A2.1 to A2.4 (postings by 20 sectors, PDF pages 55 to 58) are not included**, on purpose: they are the authors' material.
  Every script that needs them (`check_printed.py`, `compare_to_printed.py`, `gini_2digit.py`, `test/test_compare.py`) says in one line what
  is missing and where in the paper it is, skips that part and runs the rest.
- **A finding on the Gini coefficient.** The paper words its input in two ways: job postings by 3-digit industry (PDF page 16), and the
  percentage of technology skills in job postings across industries (PDF page 13). The sector counts of Tables A2.1 to A2.4 (not included, see above) rule out one
  reading: posting counts over all 99 industries with the empty ones at zero (usual formula, 2017 industry list). The Gini of machine learning in 2019 would then be at least
  0.686, and Table 4 prints 0.65. The conflict appears for 12 of the 21 technologies in 2019 (all postings). Percentages remain possible
  and cannot be tested from the paper. Counts without the empty industries remain possible too, except for Business Intelligence.
- **A 2-digit variant.** `gini_2digit.py` computes the two Gini measures from the printed sector counts (it needs the tables that are not included;
  its result, made with them, is in `out/gini_2digit.csv`). The paper says its findings hold
  with 2-digit industries and prints no Gini for them, so there is nothing to compare with.

## 4. How it was checked
Run by the implementing agent, then again by a second agent in a copy: every output was the same. Those runs had the typed Tables A2.1 to A2.4, which are
not in this repository: their results are in `out/checks_printed_with_a2_tables.txt` and `out/checks_code_with_a2_tables.txt`. The files
`out/checks_printed.txt` and `out/checks_code.txt` are from a run of this repository, without those tables.

| Check | Result |
|---|---|
| The 27 definition strings of Table A1.1, one by one, by eye and by script on the PDF pages, by both agents | passed: 27 of 27, and cluster or skill as the paper says |
| Every printed row of Tables 4 to 8 and A2.1 to A2.4 against a second reading of the PDF by word position (second agent) | passed |
| **Last link only:** ranking the printed values of Tables 4 to 6 against the printed Table 7 | passed: 56 of 64 ranks equal, the other 8 sit in four pairs that tie at the printed digits, none wrong |
| Research share from the two printed counts, Tables 5 and 8b | **one miss of 42**: Telecommunications 2019 prints 1.6, the counts give 1.545 (1.5 at one digit). It looks like a double rounding in the paper. No rank changes |
| Typed appendix tables: sums, research cells below all cells, sector sums below totals | passed |
| Gini function on closed cases | passed |
| A made-up file counted by hand: every definition, research flag, two technologies in one posting, no industry code, dates at the edge of the period, a repeated line | passed |
| A larger made-up file against a second calculation that shares no code with the first, four Gini readings | passed |
| Each option of `run.py`, on a made-up file, changes the output (second agent) | passed |
| Industry codes: 999990 ("unclassified") is no industry; unreadable codes and industries left out by a list are counted in the log | failed at first, corrected by the second agent, now passed and tested |
| The comparison script: printed values against themselves, then five moved values | passed: 2,008 of 2,008 agree, then exactly the five are flagged (with the typed A2 tables); 328 of 328 agree, then exactly the four that are not in the sector tables are flagged (this repository) |

**Checks that were run with the typed Tables A2.1 to A2.4, and are not included:**

- the second reading of the PDF, for the rows of those four tables;
- in "Typed appendix tables": the sums of A2.2 and A2.4 for machine learning, research cells below all cells (A2.3 under A2.1, A2.4 under A2.2) and
  sector sums below the printed totals (the sector tables hold 69 to 86 percent of the postings);
- part 4 of `check_printed.py`, the floor of the Gini (section 3), with its table `out/gini_floor.csv`;
- the 1,680 sector cells of the comparison script and the sector cell moved in its test;
- `gini_2digit.py`.

Their results stay in `out/` as results of ours. Without the tables each of these scripts prints one line (what is missing and the PDF pages 55 to 58),
skips that part and runs the rest. The skipped parts cannot be rerun from this repository.

The line "Last link only" is not a reproduction of the result. It starts from the paper's own printed measures and tests only the
sorting. No measure was computed from a job posting, and no number from the made-up files was compared with the paper.

## 5. What it does not do
- It does not reproduce any number of the paper from data, and it does not confirm that machine learning ranks 5, 1, 4 and 1.
- It does not settle how the authors computed the Gini coefficient. The finding of section 3 is an argument from printed tables.
- It does not cover the comparison with patent measures (Tables 1a, 1b and 2) or Appendix 3, or the
  yearly charts of Appendix 4. Tables 3a and 3b are computed by the code but their printed values are not typed.
- It does not check the published article, which may differ from the working paper.
- It takes no view on whether the ranking is a good sign of a general purpose technology.

## 6. Choices the paper does not state
Full list in `out/choices.tsv` and `switches.md`. The ones that matter:

- **Input of the Gini:** posting counts by default, shares of each industry's postings as the switch. The printed tables rule out the
  default when it is taken over all 99 industries (section 3). Each run writes both, with and without empty industries.
- **Empty industries:** kept at zero. **List of industries:** the codes met in the data. **No industry code:** out of the Gini only.
- **Ties:** equal values share a rank. Four pairs tie at the printed digits: Polymer Science with Nanotechnology and CRISPR with Quantum
  Computing in Table 4, Virtual Reality with CRISPR and RFID with Quantum Computing in Table 6.
- **A skill cluster name that may be a misprint:** Table A1.1 prints "CRISPR-DM" (PDF page 50), close to CRISP-DM, a data mining method.
  Kept as printed. The code warns when a name is never met in the data.

Points the census project keeps open for its score:

- the working paper stands for the article as the version scored;
- Table 7, and not the comparison with patents, decides the level;
- the match rule for a ranking: same order, where technologies tied at the printed digits may swap, and values that round to the
  printed digits or lie within 4 percent;
- the authors' code for another paper on the same data is not material of this study;
- whether the default for the Gini should move from counts to shares. Both agents recommend it.

## 7. How to get the data
- **Job postings:** Burning Glass Technologies (Emsi Burning Glass in the paper's author note; sold today under the name
  Lightcast, as far as we know). A commercial licence is needed. Not obtained. The paper uses the
  US postings of January 2010 to October 2019, with the industry code of each posting and its list of skills and skill clusters. The
  vendor may have changed its skill clusters since.
- **List of 3-digit industries:** US Census Bureau, 2017 NAICS,
  https://www.census.gov/naics/2017NAICS/2-6%20digit_2017_Codes.xlsx (public, downloaded on 22 December 2026). Only the number of
  industries in each sector is kept here.
- **The printed tables** were typed by script from the working paper. The typed Tables A2.1 to A2.4 (PDF pages 55 to 58) are not in this repository.

## 8. How to run it
From the folder `improved/`. Python 3.11 with numpy 1.26.4 and pandas 2.2.3 (`pip install -r requirements.txt`). Then:

    python3 check_printed.py out/checks_printed.txt
    python3 test/test_all.py
    python3 test/test_compare.py
    python3 gini_2digit.py out/gini_2digit.csv

The last command needs the typed Tables A2.1 to A2.4, which are not included: without them it prints one line and leaves the file as it is.
With the postings:

    python3 run.py --main 'main/*.csv' --skills 'skills/*.csv' --out results
    python3 compare_to_printed.py results

The first command ends with "1 failed", the one miss of section 4. The code has not been timed on files of the real size.

## 9. Files
- `improved/`: the code (`gpt_measures.py`, `run.py`, `check_printed.py`, `compare_to_printed.py`, `gini_2digit.py`), the definitions
  (`definitions.csv`), the printed tables (`printed/`, Tables 4 to 8, the counts of Table A1.1 and the number of 3-digit industries by sector), the
  tests (`test/`), and the notes (`switches.md`, `targets.md`, `notes.md`).
- `improved/out/`: places searched, choices, results of the checks (with and without the typed A2 tables), the Gini floor and the 2-digit variant.
- Not included: the authors' files (none were published) and the typed Tables A2.1 to A2.4.

## Note of 29 December 2026: the 10 percent match rule

On 29 December 2026 the project lead changed the census project's match rule: a re-run number matches when it is within 10 percent of the printed number and in the same direction. The condition that it also round to the printed digits was dropped, and a printed bound is compared as the printed number. The rules for a match stated in this file are those in force when it was written (within 4 percent, and in some cases rounding to the printed digits). Under the new rule the level of this study, 3 of 6, does not change.
