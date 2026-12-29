# First refresh in Power BI Desktop

28 December 2026, Power BI Desktop 2.161.851.0. Totals only.

## Totals beside the recount

The recount reads the same files with a separate script, see [recount.md](recount.md).

| Figure | Power BI | Recount |
|---|---|---|
| Learners | 140 | 140 |
| Learner-days | 7,000 | 7,000 |
| Attended days | 6,585 | 6,585 |
| Participation days | 6,037 | 6,037 |
| Average lab score | 50.09 | 50.09 |
| Average quiz score | 51.53 | 51.53 |
| Attended days, Cloud Training | 1,585 | 1,585 |
| Participation days, Cloud Training | 1,784 | 1,784 |
| Average lab score, Cloud Training | 50.94 | 50.94 |
| Average quiz score, Cloud Training | 52.75 | 52.75 |
| Attended days, PowerBI Training | 5,000 | 5,000 |
| Participation days, PowerBI Training | 4,253 | 4,253 |
| Average lab score, PowerBI Training | 49.75 | 49.75 |
| Average quiz score, PowerBI Training | 51.04 | 51.04 |
| Graduates | 119 | 119 |
| Certified | 92 | 92 |
| Did not graduate | 21 | 21 |

All 20 data checks found 0. No row is unmatched on any of the 10 relationships.

## Attendance load time

| Version | Attendance finished | All tables finished |
|---|---|---|
| Before the change | 212 seconds | 212 seconds |
| After the change | 8 seconds | 11 seconds |

The change: days with a register are now marked before the join and expanded in one go, instead of testing the joined table for each of the 7,000 rows. Every total stayed the same.

How it was timed: seconds from the first table finishing to the time shown, using the refresh times that Power BI stores for each table. Each version was timed once, on the same computer, with 140 learners. The first run was also the first time the project was opened, which may have added a little.
