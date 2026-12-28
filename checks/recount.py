"""Recount the key figures straight from the files, without using the report.

Run:  py checks/recount.py "data/Module 7 Data"
      py checks/recount.py "data/test_next_quarter" --name recount_next_quarter
      py checks/recount.py "data/Module 7 Data" --learner someone@example.com   (prints to screen only)

Writes outputs/recount.json and outputs/recount.md. Both hold totals only: no names, no emails.
The report is right when outputs/powerbi_numbers.csv shows the same figures (see checks/compare.py).
Needs Python 3.10+ and openpyxl.
"""
import argparse
import json
from pathlib import Path

from recounting import daily_rows, figures, read_files, rule, write_report

OUTPUTS = Path(__file__).resolve().parent.parent / "outputs"


def print_learner(intake, email):
    """Show one learner week by week, to compare with the Learner story page by hand."""
    for learner in (learner for learner in intake.learners if learner.email == read_files.tidy(email)):
        for start in intake.week_starts:
            case = rule.judge(intake.days_of[learner], intake.marks_of[learner], start)
            print(start, "attendance, participation, score:", [write_report.show(value) for value in case.values],
                  "low:", sum(case.low), "on list:", rule.on_list(case))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", type=Path, help="the folder that holds one folder per track")
    parser.add_argument("--learner", help="show one learner week by week, on screen only")
    parser.add_argument("--name", default="recount", help="name of the output files")
    options = parser.parse_args()
    if not options.folder.is_dir():
        parser.error(f"no such folder: {options.folder}")

    intake = daily_rows.build(read_files.read_all(options.folder))
    if options.learner:
        print_learner(intake, options.learner)
        return
    counted, weeks, unusual = figures.count_all(intake)
    OUTPUTS.mkdir(exist_ok=True)
    (OUTPUTS / f"{options.name}.json").write_text(json.dumps(counted, indent=1), encoding="utf-8")
    (OUTPUTS / f"{options.name}.md").write_text(write_report.write(intake, counted, weeks, unusual), encoding="utf-8")
    print(f"{len(counted)} figures written to outputs/{options.name}.json and .md")


if __name__ == "__main__":
    main()
