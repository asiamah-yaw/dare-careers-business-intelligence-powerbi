# Dare Careers: business intelligence and dashboard in Power BI

A report for Abena Osei, Program Director at Dare Careers. It opens on the learners who need a call this week and says why.

> This repository must stay private. The report holds learner names and emails. The `data/` folder is never committed.

What the brief asks for is listed in [checks/requirements_de07.csv](checks/requirements_de07.csv).

## Check the numbers

The recount reads the trainers' files directly and does not use the report. Later it is compared with the report, figure by figure.

You need:

- Windows with Python 3.10 or newer. Tested on Python 3.15.2.
- The trainers' files, unzipped so that you have `data/Module 7 Data/Cloud Training`.

```powershell
py -m pip install -r checks/requirements.txt
py -m unittest discover checks
py checks/recount.py "data/Module 7 Data"
```

The second line tries the rules on made-up rows. The third writes the results to [outputs/recount.md](outputs/recount.md), totals only.

**Main number so far:** 6,585 of 7,000 learner-days count as attended, which means more than 30 minutes in the session.

## Status

| Part | Status |
|---|---|
| Recount script | Run on the shipped files |
| Power BI report | Not in the repository yet |

## Use of AI

AI was used to draft the code and documents, to argue against each decision, and to check the figures.
