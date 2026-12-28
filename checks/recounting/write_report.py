"""Turn the figures into outputs/<name>.md. Totals only: no names and no emails."""
from statistics import mean

from .figures import names_by_track
from .rule import ATTENDED_OVER, attended
from .what_if import learner_averages, list_sizes, week_to_week


def show(value):
    if value is None:
        return "none"
    return f"{value:.4f}" if isinstance(value, float) else str(value)


def section(title, headings, rows, note=None):
    """One heading, an optional note and a table."""
    lines = ["", f"## {title}", ""]
    if note:
        lines += [note, ""]
    lines += [f"| {' | '.join(headings)} |", "|" + "---|" * len(headings)]
    return lines + [f"| {' | '.join(str(cell) for cell in row)} |" for row in rows]


def session_lengths(zoom):
    with_colon = [row for row in zoom if ":" in row.length_text]
    without_colon = [row for row in zoom if ":" not in row.length_text]
    return section("Session lengths", ["Count", "Value"], [
        ("Zoom rows", len(zoom)),
        ("Lengths written like 1:46:00", len(with_colon)),
        ("Exactly 30 minutes", sum(row.minutes == ATTENDED_OVER for row in zoom)),
        ("Attended if at least 30 counted", sum((row.minutes or 0) >= ATTENDED_OVER for row in zoom)),
        ("Attended if lengths like 1:46:00 failed to convert", sum(attended(row.minutes) or 0 for row in without_colon)),
    ])


def call_list(intake, weeks):
    def by_track(names):
        return ", ".join(f"{track}: {count}" for track, count in sorted(names_by_track(names).items())) or "-"

    ever = set().union(*(week.names for week in weeks))
    lines = section(
        "Call list by week",
        ["Week starting", "To call", "By track", "Did not graduate in the end", "Low attendance", "Low participation", "Low scores"],
        [(week.start, len(week.names), by_track(week.names), week.did_not_graduate, *week.low_signs) for week in weeks],
        note="Low signs count every learner with that sign, on the list or not.")
    return lines + ["", f"Learners on the list at least once: {len(ever)} of {len(intake.learners)}. "
                        f"Of these, {sum(map(intake.did_not_graduate, ever))} did not graduate."]


def unusual_section(unusual):
    return section("Unusual weeks", ["Track", "Week", "Measure", "Value", "Usual"],
                   [(case.track, case.week, case.measure, f"{case.value:.1f}", f"{case.usual:.1f}") for case in unusual])


def other_versions(intake):
    def span(values):
        return f"{min(values)} to {max(values)}"

    rows = [(label, span([week.total() for week in weeks]), *(span([week[track] for week in weeks]) for track in intake.tracks))
            for label, weeks in list_sizes(intake)]
    return section("What if the rule or a reading were different?", ["Version", "To call", *intake.tracks], rows,
                   note="Lowest and highest number to call in any week.")


def graduates_or_not(intake):
    graduates = [learner for learner, result in intake.files.results.items() if result.graduation == "graduate"]
    others = [learner for learner in intake.files.results if intake.did_not_graduate(learner)]
    if not graduates or not others:
        return []
    averages = dict(learner_averages(intake))

    def group_average(values, group, track):
        known = [values[learner] for learner in group if track in (None, learner.track)]
        return f"{mean(known):.3f}" if known else "none"

    def row(label, values, track=None):
        return label, group_average(values, graduates, track), group_average(values, others, track)

    rows = [row(measure, values) for measure, values in averages.items()]
    rows += [row(f"Attendance rate, {track}", averages["Attendance rate"], track) for track in intake.tracks
             if any(learner.track == track for learner in intake.files.results)]
    return section("Do the signs separate graduates from the rest?",
                   ["Measure", f"Graduates ({len(graduates)})", f"Did not graduate ({len(others)})"], rows,
                   note="Averages of learner averages.")


def next_week(intake):
    return section("Does one week say anything about the next?", ["Measure", "Correlation"],
                   [(measure, f"{value:.2f}") for measure, value in week_to_week(intake)],
                   note="Correlation of a learner's value with their value the week after. 0 means nothing, 1 means everything.")


def write(intake, figures, weeks, unusual):
    lines = ["# Recount from the files", "", "Written by `checks/recount.py`. Totals only."]
    lines += section("Key figures", ["Figure", "Value"], [(name.replace(" | ", ": "), show(value)) for name, value in figures.items()])
    lines += session_lengths(intake.files.zoom)
    lines += call_list(intake, weeks)
    lines += unusual_section(unusual)
    lines += other_versions(intake)
    lines += graduates_or_not(intake)
    lines += next_week(intake)
    return "\n".join(lines) + "\n"
