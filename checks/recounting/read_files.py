"""Read every track folder into plain rows. Nothing is counted or judged here."""
import csv
import datetime as dt
import sys
from collections import defaultdict
from typing import NamedTuple

import openpyxl


class Learner(NamedTuple):
    track: str
    email: str


class ZoomRow(NamedTuple):
    learner: Learner
    day: dt.date
    week: int
    length_text: str
    minutes: float | None               # None when the length cannot be read


class Score(NamedTuple):
    learner: Learner
    week: int
    kind: str                           # "Lab" or "Quiz"
    value: float


class Result(NamedTuple):
    graduation: str
    certification: str


class Files(NamedTuple):
    zoom: list
    register: dict                      # (track, day) -> names that took part
    scores: list
    results: dict                       # learner -> Result
    learners_named: dict                # (track, name) -> learners with that name


def tidy(text):
    """The same text whatever its letter case or spacing."""
    return " ".join(str(text or "").split()).lower()


def minutes(text):
    """66 -> 66, 1:46:00 -> 106, anything else -> None."""
    parts = text.strip().split(":")
    if not all(part.replace(".", "", 1).isdigit() for part in parts):
        return None
    if len(parts) == 1:
        return float(parts[0])
    if len(parts) == 3:
        hours, mins, seconds = (float(part) for part in parts)
        return hours * 60 + mins + seconds / 60
    return None


def class_date(value):
    if isinstance(value, dt.datetime):
        return value.date()
    return dt.datetime.strptime(str(value).strip(), "%d-%b-%Y").date()


def file_date(path):
    """The class date in a Zoom file's name. Stops with one clear line when the name is not a date."""
    try:
        return class_date(path.stem)
    except ValueError:
        sys.exit(f"ERROR: {path.parent.name}/{path.name} does not have a date as its name, such as 05-Aug-2024.csv")


def sheet_rows(sheet):
    """Each row as a dictionary, with the headings as keys."""
    rows = list(sheet.iter_rows(values_only=True))
    headings = [tidy(heading) for heading in rows[0]]
    return [dict(zip(headings, row)) for row in rows[1:] if any(cell is not None for cell in row)]


def books(folder):
    """Every workbook in a folder, without the hidden copies Excel makes while a file is open."""
    for path in folder.glob("[!~]*.xlsx"):
        yield openpyxl.load_workbook(path, read_only=True)


def read_zoom(folder, track):
    for path in sorted(folder.glob("*/*.csv")):
        day = file_date(path)
        week = int("".join(filter(str.isdigit, path.parent.name)))
        with open(path, encoding="utf-8-sig", newline="") as handle:
            exact_repeats_removed = {tuple(row.items()): row for row in csv.DictReader(handle)}
        for row in exact_repeats_removed.values():
            learner = Learner(track, tidy(row["Email"]))
            yield tidy(row["Name"]), ZoomRow(learner, day, week, row["Duration"], minutes(row["Duration"]))


def read_register(folder):
    for book in books(folder):
        for row in sheet_rows(book.worksheets[0]):
            names = {tidy(name) for name in str(row["participants"] or "").split(",")}
            yield class_date(row["date"]), names - {""}


def read_scores(folder, track):
    for book in books(folder):
        for sheet in book.worksheets:
            kind = {"lab": "Lab", "qui": "Quiz"}[tidy(sheet.title)[:3]]
            for row in sheet_rows(sheet):
                for heading, value in row.items():
                    if heading.startswith("week") and value is not None:
                        yield Score(Learner(track, tidy(row["email"])), int(heading[4:]), kind, float(value))


def read_results(folder, track):
    for book in books(folder):
        for row in sheet_rows(book.worksheets[0]):
            result = Result(tidy(row["graduation status"]), tidy(row["certification status"]))
            yield Learner(track, tidy(row["email"])), result


def read_all(root):
    """Read all four feeds of every track. The first word of a folder name says which feed it is."""
    zoom, register, scores, results, learners_named = [], defaultdict(set), [], {}, defaultdict(set)
    for track_folder in sorted(path for path in root.iterdir() if path.is_dir()):
        track = track_folder.name
        feeds = {tidy(path.name).split()[0]: path for path in track_folder.iterdir() if path.is_dir()}
        for name, row in read_zoom(feeds["zoom"], track):
            zoom.append(row)
            learners_named[(track, name)].add(row.learner)
        for day, names in read_register(feeds["participation"]):
            register[(track, day)] |= names
        scores.extend(read_scores(feeds["labs"], track))
        results.update(read_results(feeds["status"], track))
    return Files(zoom, register, scores, results, learners_named)
