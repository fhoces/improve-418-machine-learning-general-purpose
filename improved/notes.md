# Where the paper defines each step

Paper: NBER Working Paper 29767, February 2022. p = PDF page (the printed page number is one lower).

| Step | What the paper says | Where |
|---|---|---|
| Data | 202,049,236 US postings of Burning Glass Technologies, January 1, 2010 to October 31, 2019 | p14 |
| Vocabulary | 17,422 skills in 644 skill clusters | p15 |
| Technologies | 21 from the Gartner hype cycle, defined in Table A1.1; 16 of them in Table 7 | p14; p44 to 54 |
| Technology flag | at least one skill in the named cluster, or the named skill | p15 and Table A1.1; see definitions.csv |
| Several technologies | the posting counts for each | footnote 4, p15 |
| Research flag | at least one skill in Research Methodology, Laboratory Research, Medical Research or Clinical Research; 4,269,779 postings | p15; note of Table A1.1, p54 |
| Titles | rejected as a sign of research | p15 |
| Measure 1, widespread use | Gini on postings by 3-digit NAICS | p16; Table 4 |
| Measures 2 and 3, ongoing improvement | number of research postings; their share of the technology's postings | p16; Table 5 |
| Measure 4, innovation in application sectors | Gini on research postings by 3-digit NAICS | p16; Table 6 |
| Input of the Gini, second wording | "based on the percentage of technology skill types in job postings across industries" | p13 |
| Related technologies | share of the row's postings that also carry the column's technology | p20; Tables 3a and 3b |
| Left out of Table 7 | the five technologies close to machine learning: Business Intelligence, Big Data, Data Mining, Data Science, NLP | p20, p24 |
| Ranking | the order on each measure; no formula joins the four | p14, p23; Table 7 |

definitions.csv holds the 27 strings of the 21 definitions. Each was read by eye on its PDF page and found again by script in
the Definition column of the page.
