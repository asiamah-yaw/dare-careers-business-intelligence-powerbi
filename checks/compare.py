"""Compare the report's figures with the recount.

Run:  py checks/compare.py                      (outputs/recount.json against outputs/powerbi_numbers.csv)
      py checks/compare.py recount_next_quarter powerbi_next_quarter

Prints every difference, finishes with MATCH or ERROR, and saves the same text in outputs/comparison.md
(or comparison_<recount name>.md). Exit code 1 on any difference.
"""
import csv
import json
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "outputs"
TOLERANCE = 0.0001                      # rates and averages are compared to four decimals


def read_report(path):
    text = path.read_text(encoding="utf-8-sig")
    rows = list(csv.reader(text.splitlines(), delimiter="\t" if "\t" in text else ","))
    return {name.strip(): (float(value) if value.strip() else None) for name, value in (r[:2] for r in rows[1:] if r)}


def main(recount="recount", report="powerbi_numbers"):
    files = json.loads((OUT / f"{recount}.json").read_text(encoding="utf-8"))
    shown = read_report(OUT / f"{report}.csv")
    lines = []
    for name in sorted(files.keys() | shown.keys()):
        a, b = files.get(name), shown.get(name)
        if name not in files or name not in shown or (a is None) != (b is None) or (a is not None and abs(a - b) > TOLERANCE):
            lines.append(f"- DIFFERENT {name}: files {a}, report {b}")
    result = f"{'ERROR' if lines else 'MATCH'}: {len(files)} figures recounted, {len(shown)} from the report, {len(lines)} different"
    title = "comparison" if recount == "recount" else f"comparison_{recount}"
    text = "\n".join(["# Report against recount", "", "Written by `checks/compare.py`.", "", *lines, *([""] if lines else []), result])
    (OUT / f"{title}.md").write_text(text + "\n", encoding="utf-8")
    print("\n".join([*lines, result]))
    return 1 if lines else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:]))
