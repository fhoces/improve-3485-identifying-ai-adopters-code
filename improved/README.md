# Code for Figure 4.1 of Calvino, Samek, Squicciarini and Morris (2022), written from the paper

The report is [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md).

- `code/settings.py`: every choice the paper leaves open, as a named switch with its page.
- `code/keywords.py`: reads Annex Table C.1 of Baruffaldi et al. (2020) from its PDF, one keyword group per cell.
- `code/pipeline.py`: from the four record files to the adopters and Figure 4.1 (names, matching to Orbis, groups, filters, broad sectors).
- `code/run_all.py`: one command for the whole chain; stops when an input is missing.
- `test/make_fixtures.py`, `test/test_all.py`: made-up files built so that the right answer is known, switches, and planted errors that must fail.
- `out/checks.txt`: the result of the tests. `out/choices.tsv`: every choice with its place in the paper.
- `log/frozen.txt`: the note written before the code, with its clock. `inputs/SOURCES.tsv`: who holds each input.
