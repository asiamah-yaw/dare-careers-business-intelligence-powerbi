"""Evidence for the decisions: how the list changes under other rules, and whether the signs predict anything."""
from collections import defaultdict
from statistics import mean

from .figures import names_by_track
from .rule import ATTENDED_OVER, LOW_SIGNS_NEEDED, average, judge


def chosen_rule(low):
    return sum(low) >= LOW_SIGNS_NEEDED


def any_sign(low):
    return any(low)


def all_signs(low):
    return all(low)


def low_attendance(low):
    return low.attendance


def low_participation(low):
    return low.participation


def low_score(low):
    return low.score


def as_read(zoom_row, attended):
    return attended


def colon_lengths_fail(zoom_row, attended):
    """What happens when lengths like 1:46:00 fail to convert and count as absent."""
    return 0 if zoom_row and ":" in zoom_row.length_text else attended


def at_least_thirty(zoom_row, attended):
    """What happens when the brief's "more than 30" is read as "at least 30"."""
    return int(zoom_row.minutes >= ATTENDED_OVER) if zoom_row and zoom_row.minutes is not None else attended


VERSIONS = (
    ("Chosen rule: two of three signs", chosen_rule, as_read),
    ("Any one sign", any_sign, as_read),
    ("All three signs", all_signs, as_read),
    ("Low attendance only", low_attendance, as_read),
    ("Low participation only", low_participation, as_read),
    ("Low scores only", low_score, as_read),
    ("Chosen rule, lengths like 1:46:00 failed and counted as absent", chosen_rule, colon_lengths_fail),
    ("Low attendance only, lengths like 1:46:00 failed", low_attendance, colon_lengths_fail),
    ("Chosen rule, exactly 30 minutes counted as attended", chosen_rule, at_least_thirty),
)


def judged_weeks(intake, reading):
    """For each week that can be judged, each learner's low signs under one way of reading the lengths."""
    zoom_of = {(row.learner, row.day): row for row in intake.files.zoom}
    days_of = {learner: [row._replace(attended=reading(zoom_of.get((learner, row.day)), row.attended)) for row in rows]
               for learner, rows in intake.days_of.items()}
    weeks = []
    for start in intake.week_starts:
        cases = {learner: judge(days_of[learner], intake.marks_of[learner], start) for learner in intake.learners}
        ready = {learner: case.low for learner, case in cases.items() if case.enough_weeks}
        if ready:
            weeks.append(ready)
    return weeks


def list_sizes(intake):
    """Yield (label, one count by track for each week) for every version."""
    weeks_by_reading = {reading: judged_weeks(intake, reading) for reading in (as_read, colon_lengths_fail, at_least_thirty)}
    for label, rule, reading in VERSIONS:
        yield label, [names_by_track(learner for learner, low in week.items() if rule(low)) for week in weeks_by_reading[reading]]


def learner_averages(intake):
    """Yield (measure, {learner: average}) over the whole intake."""
    yield "Attendance rate", {learner: average(row.attended for row in intake.days_of[learner]) for learner in intake.learners}
    yield "Participation rate", {learner: average(row.took_part for row in intake.days_of[learner]) for learner in intake.learners}
    for kind in ("Lab", "Quiz"):
        values = defaultdict(list)
        for score in intake.files.scores:
            if score.kind == kind:
                values[score.learner].append(score.value)
        yield f"{kind} score", {learner: average(values[learner]) for learner in intake.learners}


def correlation(pairs):
    firsts, seconds = zip(*pairs)
    first_mean, second_mean = mean(firsts), mean(seconds)
    together = sum((first - first_mean) * (second - second_mean) for first, second in pairs)
    spread = sum((first - first_mean) ** 2 for first in firsts) * sum((second - second_mean) ** 2 for second in seconds)
    return together / spread ** 0.5


def week_to_week(intake):
    """Yield (measure, correlation between a learner's week and the week after)."""
    by_measure = {f"{kind} score": {(score.learner, score.week): score.value for score in intake.files.scores if score.kind == kind}
                  for kind in ("Lab", "Quiz")}
    took_part = defaultdict(list)
    for row in intake.daily:
        took_part[(row.learner, row.week)].append(row.took_part)
    by_measure["Participation rate"] = {week: average(values) for week, values in took_part.items()}
    for measure, values in by_measure.items():
        pairs = [(value, values[(learner, week + 1)]) for (learner, week), value in values.items() if (learner, week + 1) in values]
        yield measure, correlation(pairs)
