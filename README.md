# Improvement of "Could Machine Learning be a General Purpose Technology? A Comparison of Emerging Technologies Using Data from Online Job Postings" (Goldfarb, Taska and Teodoridis)

NBER Working Paper 29767, February 2022 (later in Research Policy 52(1), 2023).

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper by
the census project, from a vendor's job postings to the ranking of 16 technologies in Table 7. Everything is in `improved/`. It holds none of the
authors' materials and no input data. **The code has never run on the job postings.** It has run only on made-up files, and ranking the printed
Tables 4 to 6 checks the last link only.

## Where to get the original materials

- **The paper**: https://www.nber.org/papers/w29767. The authors published no code and no data for it. Section 2 of the report lists the places searched.
  The later article is https://doi.org/10.1016/j.respol.2022.104653.
- **Job postings**: Burning Glass Technologies (now sold as Lightcast, as far as we know), by commercial licence. Not obtained.
- **List of 3-digit industries** (public): https://www.census.gov/naics/2017NAICS/2-6%20digit_2017_Codes.xlsx. Only the number of industries in
  each sector is kept here, in `improved/printed/`.
- **Tables A2.1 to A2.4 of the paper** (PDF pages 55 to 58 of the working paper): not included. Section 4 of the report says which checks need them.

## Running

Python 3.11 with numpy and pandas (`pip install -r improved/requirements.txt`). From `improved/`:

    python3 check_printed.py out/checks_printed.txt   # ends with "1 failed", the one printed miss of the report
    python3 test/test_all.py
    python3 test/test_compare.py

With the postings (not included), `python3 run.py --main 'main/*.csv' --skills 'skills/*.csv' --out results`, then
`python3 compare_to_printed.py results`. See `improved/README.md`.
