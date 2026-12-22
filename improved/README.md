# Job postings and general purpose technologies: the method in code

Code for the method of Goldfarb, Taska and Teodoridis, "Could Machine Learning be a General Purpose Technology? A Comparison of Emerging
Technologies Using Data from Online Job Postings", NBER Working Paper 29767 (2022). Not the authors' code. What was done, how it was checked and
what it does not do: [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

The code goes from the vendor's job postings to the paper's Table 7, a ranking of 16 technologies on four measures. The postings are sold by a
vendor and are not here, so **the code has never been run on them**. It has run only on small made-up files that test it, and it reproduces no
measure of the paper. **Ranking the printed Tables 4 to 6 checks the last link only.**

## Run (from this folder)

    pip install -r requirements.txt
    python3 check_printed.py out/checks_printed.txt   # what the printed tables alone can check
    python3 test/test_all.py                          # tests on made-up postings
    python3 test/test_compare.py                      # test of the comparison script
    python3 gini_2digit.py out/gini_2digit.csv        # the 2-digit variant, from printed counts

With the postings:

    python3 run.py --main 'main/*.csv' --skills 'skills/*.csv' --out results
    python3 compare_to_printed.py results

`check_printed.py` ends with "1 failed": one printed percentage of Table 5 (Telecommunications, 1.6) is 1.545 (so 1.5) when computed from the two
printed counts. The ranks do not change.

## What is not included

The typed Tables A2.1 to A2.4 of the paper (postings by 20 two-digit sectors, PDF pages 55 to 58) are left out on purpose. Four scripts use them:
`check_printed.py`, `compare_to_printed.py`, `gini_2digit.py` and `test/test_compare.py`. Without `printed/a2_cells.csv` each prints one line that
says what is missing and where it is in the paper, skips that part and runs the rest. To run those parts, type the tables into
`printed/a2_cells.csv` with the columns `table, postings, year, technology`, the 20 sector codes (11, 21, 22, 23, 31-33, 42, 44-45, 48-49, 51, 52,
53, 54, 55, 56, 61, 62, 71, 72, 81, 92) and `pdf_page`, one row per table and technology. The results made with them are kept in
`out/gini_floor.csv`, `out/gini_2digit.csv` and the files `out/*_with_a2_tables.txt`.

## Files

Column names of the vendor's files are at the top of `gpt_measures.py`. Read `switches.md` before a run: the default Gini (posting counts over
all industries, empty ones at zero) cannot give the paper's printed values over the full list of 99 industries. Try `--gini-input shares`
first, then `--zeros drop`. Every run writes all of these readings side by side. `targets.md` gives the order in which to meet the printed
numbers, and `notes.md` the place in the paper of each step.
