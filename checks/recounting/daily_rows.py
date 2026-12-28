"""One row for every learner and every class day held, whether they joined or not."""
import datetime as dt
from collections import defaultdict
from typing import NamedTuple

from .read_files import Learner
from .rule import attended, monday


class DayRow(NamedTuple):
    learner: Learner
    day: dt.date
    week: int
    attended: int | None                # 1, 0, or None when the length could not be read
    took_part: int | None               # 1, 0, or None when there is no register for the day


class Intake(NamedTuple):
    files: object
    learners: list
    tracks: list
    daily: list
    days_of: dict                       # learner -> DayRows
    marks_of: dict                      # learner -> (Monday, score) pairs
    monday_of: dict                     # (track, week number) -> Monday

    @property
    def week_starts(self):
        return sorted(set(self.monday_of.values()))

    def did_not_graduate(self, learner):
        return learner in self.files.results and self.files.results[learner].graduation == "non graduate"


def build(files):
    learners = sorted({row.learner for row in files.zoom} | {score.learner for score in files.scores} | set(files.results))
    week_of = {(row.learner.track, row.day): row.week for row in files.zoom}
    minutes_of = {(row.learner, row.day): row.minutes for row in files.zoom}

    daily = []
    for learner in learners:
        for (track, day), week in week_of.items():
            if track != learner.track:
                continue
            took_part = None
            if (track, day) in files.register:      # a name shared by two learners is credited to neither
                took_part = int(any(files.learners_named[(track, name)] == {learner} for name in files.register[(track, day)]))
            daily.append(DayRow(learner, day, week, attended(minutes_of.get((learner, day), 0)), took_part))

    monday_of = {}
    for (track, day), week in week_of.items():
        monday_of[(track, week)] = min(monday_of.get((track, week), dt.date.max), monday(day))

    days_of, marks_of = defaultdict(list), defaultdict(list)
    for row in daily:
        days_of[row.learner].append(row)
    for score in files.scores:
        start = monday_of.get((score.learner.track, score.week))
        if start:                                   # a week with no classes yet has no Monday
            marks_of[score.learner].append((start, score.value))
    return Intake(files, learners, sorted({learner.track for learner in learners}), daily, days_of, marks_of, monday_of)
