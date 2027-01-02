# Dare Careers: business intelligence and dashboard in Power BI

A report for Abena Osei, Program Director at Dare Careers. It opens on the learners who need a call this week and says why.

> This repository is public. Learner names and emails must never be in it, so the `data/` folder and the finished `.pbix` are not committed. The `.pbix` is handed in separately.

What the brief asks for is listed in [checks/requirements_de07.csv](checks/requirements_de07.csv).

## Open the report

You need Windows and Power BI Desktop (free). Built with version 2.161, December 2026.

1. Unzip the trainers' files so that you have `data\Module 7 Data\Cloud Training`.
2. Open `powerbi\Dare Careers.pbip`.
3. Choose Home > Transform data > Edit parameters. Set `RootFolder` to the full path of your `Module 7 Data` folder.
4. Choose Home > Refresh. If asked about privacy levels, choose Organizational.

## Check the numbers

The recount reads the trainers' files directly and does not use the report. It is then compared with the report, figure by figure.

You need:

- Windows with Python 3.10 or newer. Tested on Python 3.15.2.
- The trainers' files, unzipped so that you have `data/Module 7 Data/Cloud Training`.

```powershell
py -m pip install -r checks/requirements.txt
py -m unittest discover checks
py checks/recount.py "data/Module 7 Data"
```

The second line tries the rules on made-up rows. The third writes the results to [outputs/recount.md](outputs/recount.md), totals only.

To compare the report with the recount, run [checks/figures.dax](checks/figures.dax) in Desktop's DAX query view, save the result as `outputs/powerbi_numbers.csv`, then run `py checks/compare.py`. The result is in [outputs/comparison.md](outputs/comparison.md).

**Main number so far:** 6,585 of 7,000 learner-days count as attended, which means more than 30 minutes in the session.

## Status

| Part | Status |
|---|---|
| Recount script | Run on the shipped files |
| Folder reading, tables and date table | Refreshed in Power BI Desktop. Totals match the recount |
| Calculations, first page, learner page and data checks page | Refreshed in Power BI Desktop. All 90 figures match the recount |
| Board, unusual weeks and changes pages | Not in the repository yet |

## Use of AI

AI was used to draft the code and documents, to argue against each decision, and to check the figures.
