# For a holder of the postings: what to meet, in this order

`python3 compare_to_printed.py results` does blocks 1 to 8. Block 3 needs the typed Tables A2.1 to A2.4 in `printed/a2_cells.csv`, which is not in this repository: without that file the script says so and skips the block. A value agrees when it rounds to the printed digits or lies within 4 percent.

1. 202,049,236 postings (p14) and 4,269,779 research postings (p15).
2. Table A1.1: total and research postings of 2010 to 2019 for 21 technologies (p44 to 54). A miss here is a wrong definition string.
3. Tables A2.1 to A2.4: postings by 20 sectors, all and research, 2010 and 2019 (p55 to 58). A miss here is the industry code.
4. Tables 4 and 5: totals, research postings and research share (p39 and 40).
5. Table 4: the Gini of all postings. Try the switches in the order of switches.md, `--gini-input shares` first, then
   `--zeros drop`.
6. Table 6: the Gini of research postings (p41).
7. Tables 8a to 8c: the same for the six data technologies (p43).
8. Table 7: the ranks (p42). Machine learning is 5, 1, 4, 1. Technologies tied at the printed digits may swap: Polymer Science with
   Nanotechnology and CRISPR with Quantum Computing in column 1, Virtual Reality with CRISPR and RFID with Quantum Computing in column 4.

By eye: cooccurrence.csv against Tables 3a and 3b (p37 and 38). Also 17,422 skills and 644 clusters (p15) in the vendor's list.
