"""The brief's 30-minute rule and the at-risk rule (ADR-001, ADR-003, ADR-006). Every limit is set here once."""
import datetime as dt
from statistics import mean
from typing import NamedTuple

ATTENDED_OVER = 30                      # minutes: more than, not at least
WEEKS_LOOKED_AT = 3
LOW_SIGNS_NEEDED = 2
CALLS_A_WEEK = 10


class Signs(NamedTuple):
    """One value for each sign, always in this order."""
    attendance: object
    participation: object
    score: object


LIMITS = Signs(attendance=0.75, participation=0.85, score=40)


class Judged(NamedTuple):
    low: Signs                          # True where the sign is below its limit
    values: Signs                       # None where there is nothing to average
    enough_weeks: bool


def attended(minutes):
    return None if minutes is None else int(minutes > ATTENDED_OVER)


def average(values):
    """The average of what is known, or None when nothing is."""
    known = [value for value in values if value is not None]
    return mean(known) if known else None


def monday(day):
    return day - dt.timedelta(days=day.weekday())


def judge(days, marks, week_start):
    """Judge one learner in one week.

    days   the learner's DayRows
    marks  (Monday, score) pairs for the same learner
    """
    first_week = week_start - dt.timedelta(weeks=WEEKS_LOOKED_AT - 1)
    recent = [row for row in days if first_week <= monday(row.day) <= week_start]
    values = Signs(average(row.attended for row in recent),
                   average(row.took_part for row in recent),
                   average(score for start, score in marks if first_week <= start <= week_start))
    low = Signs(*(value is not None and value < limit for value, limit in zip(values, LIMITS)))
    weeks_so_far = {row.week for row in days if monday(row.day) <= week_start}
    return Judged(low, values, len(weeks_so_far) >= WEEKS_LOOKED_AT)


def on_list(judged):
    return judged.enough_weeks and sum(judged.low) >= LOW_SIGNS_NEEDED


def seriousness(judged):
    """How far each low sign is below its limit, as a share of the limit, added up."""
    return sum((limit - value) / limit for low, value, limit in zip(judged.low, judged.values, LIMITS) if low)
