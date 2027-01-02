"""The key figures. The names match checks/figures.dax, so that checks/compare.py can compare the two."""
from collections import Counter
from statistics import mean
from typing import NamedTuple

from .rule import CALLS_A_WEEK, Signs, average, judge, on_list, seriousness

UNUSUAL_DROP = 8                        # points below the track's average of its other weeks


class Week(NamedTuple):
    start: str
    names: set
    did_not_graduate: int
    low_signs: Signs                    # learners with each sign low, on the list or not


class Unusual(NamedTuple):
    track: str
    week: int
    measure: str
    value: float
    usual: float


def group_figures(intake, group):
    """Totals and rates for one track, or for "All"."""
    def in_group(learner):
        return group in ("All", learner.track)

    days = [row for row in intake.daily if in_group(row.learner)]
    scores = [score for score in intake.files.scores if in_group(score.learner)]
    results = [result for learner, result in intake.files.results.items() if in_group(learner)]
    learners = sum(in_group(learner) for learner in intake.learners)
    return {
        "Learners": learners,
        "Learner-days": len(days),
        "Attended days": sum(row.attended or 0 for row in days),
        "Attendance rate": average(row.attended for row in days),
        "Participation days": sum(row.took_part or 0 for row in days),
        "Participation rate": average(row.took_part for row in days),
        "Took part without attending": sum(row.attended == 0 and row.took_part == 1 for row in days),
        "Average lab score": average(score.value for score in scores if score.kind == "Lab"),
        "Average quiz score": average(score.value for score in scores if score.kind == "Quiz"),
        "Graduates": sum(result.graduation == "graduate" for result in results),
        "Certified": sum(result.certification == "certified" for result in results),
        "Did not graduate": sum(result.graduation == "non graduate" for result in results),
        "Rows in the learner table": learners,      # the report must list each learner once
    }


def judge_everyone(intake, week_start):
    return {learner: judge(intake.days_of[learner], intake.marks_of[learner], week_start) for learner in intake.learners}


def most_serious(judged):
    """Total seriousness of the first places on the list. Equal cases share a place, as they do in the report."""
    values = sorted((round(seriousness(case), 9) for case in judged), reverse=True)
    return float(sum(value for value in values if values.index(value) < CALLS_A_WEEK))


def call_lists(intake):
    """The figures and the names for each week. Names are used to count changes and are never written out."""
    figures, weeks, before = {}, [], set()
    for week_start in intake.week_starts:
        everyone = judge_everyone(intake, week_start)
        now = {learner for learner, case in everyone.items() if on_list(case)}
        start = week_start.isoformat()
        figures |= {
            f"{start} | To call": len(now),
            f"{start} | New": len(now - before),
            f"{start} | Still on": len(now & before),
            f"{start} | Came off": len(before - now),
            f"{start} | Seriousness of the first ten": most_serious(everyone[learner] for learner in now),
        }
        ready = [case.low for case in everyone.values() if case.enough_weeks]
        low_signs = Signs(*(sum(column) for column in zip(*ready))) if ready else Signs(0, 0, 0)
        weeks.append(Week(start, now, sum(map(intake.did_not_graduate, now)), low_signs))
        before = now
    return figures, weeks


def weekly_values(intake, track):
    """Yield (measure, {week: value}) for one track. Rates are in points out of 100, like the scores."""
    numbers = [week for name, week in intake.monday_of if name == track]
    for measure, field in (("Attendance", "attended"), ("Participation", "took_part")):
        rates = {week: average(getattr(row, field) for row in intake.daily if row.learner.track == track and row.week == week)
                 for week in numbers}
        yield measure, {week: 100 * rate for week, rate in rates.items() if rate is not None}
    for kind in ("Lab", "Quiz"):
        averages = {week: average(score.value for score in intake.files.scores
                                  if score.learner.track == track and score.week == week and score.kind == kind)
                    for week in numbers}
        yield f"{kind} score", {week: value for week, value in averages.items() if value is not None}


def unusual_weeks(intake):
    found = []
    for track in intake.tracks:
        for measure, values in weekly_values(intake, track):
            for week, value in values.items():
                others = [other for number, other in values.items() if number != week]
                if others and mean(others) - value >= UNUSUAL_DROP:
                    found.append(Unusual(track, week, measure, value, mean(others)))
    return found


def names_by_track(names):
    return Counter(learner.track for learner in names)


def count_all(intake):
    """Every figure, with the call lists and unusual weeks behind them."""
    figures = {f"{group} | {name}": value
               for group in ["All", *intake.tracks] for name, value in group_figures(intake, group).items()}
    list_figures, weeks = call_lists(intake)
    unusual = unusual_weeks(intake)
    return figures | list_figures | {"Unusual weeks": len(unusual)}, weeks, unusual
