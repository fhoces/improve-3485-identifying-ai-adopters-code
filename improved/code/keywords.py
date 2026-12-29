"""The AI keywords: Annex Table C.1 of Baruffaldi et al. (2020), read from their PDF, one group per cell.

Footnote 9 of the paper sends the reader to that table. The reader of the table is the one of the census project's public
build of "Demand for AI skills in jobs" (Squicciarini and Nachtigall 2021), repository ai-skills-job-postings-oecd-code,
whose rule for AI postings this paper follows (footnote 47).

    python3 code/keywords.py <baruffaldi2020.pdf>     prints the number of keywords and groups read (no list is printed)
"""
import os
import sys

import settings as S


def read_c1(pdf):
    """[(keyword, group)], one group per cell of Table C.1. Stops when the table is not where settings.py says."""
    try:
        import fitz
    except ImportError:
        sys.exit("STOP: PyMuPDF is needed to read Table C.1 (pip install pymupdf)")
    if not os.path.isfile(pdf):
        sys.exit(f"STOP: no file {pdf}. Download Baruffaldi et al. (2020), https://doi.org/10.1787/5f65ff7e-en, "
                 "and save it under that name in the inputs folder")
    doc = fitz.open(pdf)
    pages = S.C1_PAGES
    if S.C1_TITLE not in doc[pages[0] - 1].get_text():
        sys.exit(f"STOP: '{S.C1_TITLE}' is not on page {pages[0]} of {pdf}; check C1_PAGES in settings.py")
    out = []
    for p in pages:
        page = doc[p - 1]
        tabs = page.find_tables().tables
        if len(tabs) != 1:
            sys.exit(f"STOP: expected one table on page {p}, found {len(tabs)}")
        spans = [s for b in page.get_text("dict")["blocks"] for ln in b.get("lines", []) for s in ln["spans"]]
        for r, row in enumerate(tabs[0].rows):
            for c, box in enumerate(row.cells):
                if box is None:
                    continue
                x0, y0, x1, y1 = box
                lines = {}
                for s in spans:
                    sx0, sy0, sx1, sy1 = s["bbox"]
                    if sx0 >= x0 - 1 and sx1 <= x1 + 1 and sy0 >= y0 - 1 and sy1 <= y1 + 1 and s["text"].strip():
                        key = round((sy0 + sy1) / 2)
                        lines[key] = (lines.get(key, "") + s["text"]).strip()
                for _, txt in sorted(lines.items()):
                    out.append((" ".join(txt.split()), f"c1-p{p}-r{r:02d}-c{c}"))
    if not out:
        sys.exit("STOP: no keyword read from Table C.1")
    return out


if __name__ == "__main__":
    kw = read_c1(sys.argv[1])
    print(f"{len(kw)} keywords in {len({g for _, g in kw})} groups")
