# Improvement of "Identifying and characterising AI adopters: A novel approach based on big data" (Calvino, Samek, Squicciarini and Morris)

OECD Science, Technology and Industry Working Paper 2022/06.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, from the four record files the paper describes to Figure 4.1 (UK AI adopters by broad sector, 2019), with tests on
made-up files. It has never run on the authors' data. Everything is in `improved/`. It holds none of the authors' materials and no input data.

## Where to get the original materials

- **The paper**: https://doi.org/10.1787/154981d7-en. The authors published no code and no data for it. Section 2 of the report lists the places
  searched.
- **AI keywords** (public, free): Annex Table C.1 (pages 66 and 67) of Baruffaldi et al. (2020), "Identifying and measuring developments in
  artificial intelligence: Making the impossible possible", OECD Science, Technology and Industry Working Paper 2020/05,
  https://doi.org/10.1787/5f65ff7e-en. The OECD site refuses scripts: save the PDF through a browser as `baruffaldi2020.pdf` in the inputs folder.
  The code reads the table from it.
- **AI patent and trademark applicants**: OECD STI Micro-data Lab, Intellectual Property Database (http://oe.cd/ipstats), built on PATSTAT of the
  European Patent Office (sold). Not public.
- **Firms whose websites mention AI**: GlassAI, file delivered to the OECD in January 2021. Not public.
- **Job postings**: Lightcast (formerly Burning Glass Technologies), UK postings 2012-20, under licence.
- **Firm accounts**: Orbis 2.2020 of Bureau van Dijk (Moody's), under licence.

## Running

Python 3; PyMuPDF (`pip install pymupdf`) only to read Table C.1. From `improved/`:

    python3 test/test_all.py                       # made-up files, no file of the authors needed, a few seconds
    python3 code/keywords.py <inputs>/baruffaldi2020.pdf   # prints how many keywords and groups were read
    python3 code/run_all.py <inputs> [<output folder>]     # needs ipr.csv, glassai.csv, postings.csv, orbis.csv and baruffaldi2020.pdf

The columns each file must have are in `improved/code/pipeline.py`; every open choice is a switch in `improved/code/settings.py`.
