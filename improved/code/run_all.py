"""One command: python3 code/run_all.py <inputs folder> [<output folder>]"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pipeline  # noqa: E402

NEEDED = ["ipr.csv", "glassai.csv", "postings.csv", "orbis.csv", "baruffaldi2020.pdf"]


def main():
    if len(sys.argv) < 2:
        raise SystemExit("usage: python3 code/run_all.py <inputs folder> [<output folder>]")
    inputs = sys.argv[1]
    out = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "out")
    missing = [f for f in NEEDED if not os.path.exists(os.path.join(inputs, f))]
    if missing:
        raise SystemExit(f"stop: missing input files in {inputs}: {missing}")
    r = pipeline.run(inputs)
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "figure_4_1.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["broad_sector", "adopters", "share"])
        for lab, k, s in r["figure_4_1"]:
            w.writerow([lab, k, f"{s:.4f}"])
    with open(os.path.join(out, "groups.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["group", "adopters"])
        for g, k in sorted(r["by_group"].items()):
            w.writerow([g, k])
    with open(os.path.join(out, "match_rates.csv"), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["source_group", "entities", "unique", "multiple", "unmatched"])
        for g, m in r["match_rates"].items():
            w.writerow([g, m["entities"], m["unique"], m["multiple"], m["unmatched"]])
    print(f"AI adopters after filters: {r['n']}")
    for lab, k, s in r["figure_4_1"]:
        print(f"  {lab:30s} {k:6d} {100 * s:5.1f}%")


if __name__ == "__main__":
    main()
