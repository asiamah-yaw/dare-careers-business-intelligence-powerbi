"""Make three test folders, to see how the report copes.

Run:  py checks/make_test_folders.py "data/Module 7 Data"

data/test_next_quarter  things that WILL happen: an extra week, and a new Data Engineering track.
data/test_bad_files     things that MIGHT go wrong. The Data checks page should count each one.
data/test_1000_learners the same intake with 1,000 learners. The extra learners are invented, and each of
                        their days and scores is drawn at random from the real ones in the same track.

Point RootFolder at each folder in turn and refresh. Your real data is only read, never changed.
All names and emails added here are invented.
"""
import csv
import datetime as dt
import random
import shutil
import sys
from pathlib import Path

import openpyxl

random.seed(7)
HEAD = ["Name", "Email", "Join Time", "Leave Time", "Duration", "Role"]


def zoom_file(path, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow(HEAD)
        writer.writerows(rows)


def read_zoom(path):
    with open(path, newline="", encoding="utf-8-sig") as handle:
        return list(csv.reader(handle))[1:]


def edit_book(folder, change):
    path = next(folder.glob("*.xlsx"))
    book = openpyxl.load_workbook(path)
    change(book)
    book.save(path)


def new_book(path, sheets):
    path.parent.mkdir(parents=True, exist_ok=True)
    book = openpyxl.Workbook()
    book.remove(book.active)
    for name, rows in sheets.items():
        sheet = book.create_sheet(name)
        for row in rows:
            sheet.append(row)
    book.save(path)


def next_quarter(source, target):
    shutil.copytree(source, target)
    # 1. One more week lands for Cloud: a new week folder, new register rows, a Week 11 score column.
    cloud = target / "Cloud Training"
    friday = read_zoom(cloud / "Zoom Attendance/Week 10/11-Oct-2024.csv")
    days = [dt.date(2024, 10, 14) + dt.timedelta(days=i) for i in range(5)]
    for day in days:
        zoom_file(cloud / f"Zoom Attendance/Week 11/{day:%d-%b-%Y}.csv", friday)

    def more_days(book):
        last = book.worksheets[0].cell(book.worksheets[0].max_row, 2).value
        for day in days:
            book.worksheets[0].append([f"{day:%d-%b-%Y}", last])

    def week_11(book):
        for sheet in book.worksheets:
            sheet.cell(1, 12, "Week 11")
            for row in range(2, sheet.max_row + 1):
                sheet.cell(row, 12, 50)
        book.move_sheet("Quizzes", offset=-1)      # 2. Someone also swaps the sheet order.

    edit_book(cloud / "Participation", more_days)
    edit_book(cloud / "Labs & Quizes", week_11)
    # 3. A third track arrives, with the folder spelled correctly, odd letter case and real date cells.
    track = target / "Data Engineering Training"
    people = [(f"Test Learner {i:02}", f"test.learner{i:02}@example.com") for i in range(1, 13)]
    start, register = dt.date(2025, 1, 6), [["Date", "Participants"]]
    for week in range(4):
        for weekday in range(5):
            day, rows = start + dt.timedelta(days=7 * week + weekday), []
            for i, (name, mail) in enumerate(people):
                if i == 11 and week > 0:
                    continue                       # this learner stops joining after week 1
                length = 20 if i == 0 else 75
                rows.append([name, mail.upper() if weekday == 2 else mail, "18:00", f"{18 + length // 60}:{length % 60:02}", length, "Participant"])
            zoom_file(track / f"Zoom Attendance/Week {week + 1}/{day:%d-%b-%Y}.csv", rows)
            register.append([dt.datetime.combine(day, dt.time()), ", ".join(n for i, (n, _) in enumerate(people) if i not in (0, 11))])
    new_book(track / "Participation/register.xlsx", {"Jan": register})
    marks = [["Email"] + [f"Week {w}" for w in range(1, 5)]] + [[m] + [random.randint(45, 95) for _ in range(4)] for _, m in people]
    new_book(track / "Labs & Quizzes/scores.xlsx", {"Quizzes": marks, "Labs": marks})
    (track / "Status of Learners").mkdir()         # no results yet: the intake is still running


def bad_files(source, target):
    shutil.copytree(source, target)
    cloud, power = target / "Cloud Training/Zoom Attendance", target / "PowerBI Training/Zoom Attendance"
    # Lengths written a third way: 4 rows.
    path = power / "Week 9/30-Sep-2024.csv"
    rows = read_zoom(path)
    for row in rows[:4]:
        row[4] = "1h 46m"
    zoom_file(path, rows)
    # Length that disagrees with the clock: 2 rows. Exact repeats: 3 rows. Joined twice: 1 row.
    path = cloud / "Week 9/01-Oct-2024.csv"
    rows = read_zoom(path)
    for row in rows[:2]:
        row[4] = "1"
    rejoin = list(rows[5])
    rejoin[2:5] = ["20:30", "20:40", "10"]
    zoom_file(path, rows + rows[10:13] + [rejoin])
    # A holiday: one file missing in each track.
    (cloud / "Week 5/06-Sep-2024.csv").unlink()
    (power / "Week 5/06-Sep-2024.csv").unlink()
    # A learner missing from one day, and one learner's name in capitals on one day.
    path = cloud / "Week 9/02-Oct-2024.csv"
    rows = read_zoom(path)
    rows[0][0] = rows[0][0].upper()
    zoom_file(path, rows[:-1])
    # A file whose name is not a date, and a file in an unknown folder.
    zoom_file(cloud / "Week 10/final class.csv", rows[:1])
    (target / "Cloud Training/Old exports").mkdir()
    (target / "Cloud Training/Old exports/notes.csv").write_text("nothing\n")

    def unknown_name(book):
        book.worksheets[0].cell(2, 2).value += ", Nobody Known"

    def bad_marks(book):
        book["Labs"]["B2"] = "absent"
        book["Labs"]["B3"] = 140
        book["Labs"]["B4"] = None

    edit_book(target / "Cloud Training/Participation", unknown_name)
    edit_book(target / "Cloud Training/Labs & Quizes", bad_marks)


def thousand_learners(source, target):
    shutil.copytree(source, target)
    for track, wanted in (("Cloud Training", 300), ("PowerBI Training", 700)):
        folder = target / track
        files = sorted((folder / "Zoom Attendance").glob("*/*.csv"))
        extra = [(f"Invented {track.split()[0]} {i:04}", f"invented.{track.split()[0].lower()}{i:04}@example.com")
                 for i in range(wanted - len(read_zoom(files[0])))]
        share = {}
        for path in files:
            rows = read_zoom(path)
            zoom_file(path, rows + [[name, mail] + random.choice(rows)[2:] for name, mail in extra])
            share[path.stem] = len(rows)

        def more_names(book):
            sheet = book.worksheets[0]
            for row in range(2, sheet.max_row + 1):
                names = str(sheet.cell(row, 2).value)
                chance = len(names.split(",")) / share[str(sheet.cell(row, 1).value)]
                sheet.cell(row, 2, names + "".join(f", {name}" for name, _ in extra if random.random() < chance))

        def more_scores(book):
            for sheet in book.worksheets:
                last = sheet.max_row
                for _, mail in extra:
                    sheet.append([mail] + [sheet.cell(random.randint(2, last), week).value for week in range(2, sheet.max_column + 1)])

        def more_results(book):
            sheet, last = book.worksheets[0], book.worksheets[0].max_row
            for _, mail in extra:
                like = random.randint(2, last)
                sheet.append([mail, sheet.cell(like, 2).value, sheet.cell(like, 3).value])

        edit_book(folder / "Participation", more_names)
        edit_book(folder / "Labs & Quizes", more_scores)
        edit_book(folder / "Status of Learners", more_results)


EXPECTED = """
test_next_quarter: open the report with nothing picked
  Track filter shows three tracks, and the week shown is 27 Jan 2025.
  The call list shows Test Learner 01 (short sessions) and Test Learner 12 (stopped joining), and nobody else.
  Data checks: nothing to fix. 15 learner-days with no Zoom row, 12 learners with no result yet.
  Then: py checks/recount.py data/test_next_quarter --name recount_next_quarter, and compare as in the README.

test_bad_files: open the Data checks page. Everything not listed here should be 0.
  Lengths not readable 4. Length disagrees with clock 2. File name not a date 1. File in unknown folder 1.
  Exact repeats removed 3. More than one row in a day 1. No Zoom row 1. Weekdays with no file 2.
  Register days with no Zoom file 2. Register names with no learner 1. Names spelled two ways 1.
  Scores not from 0 to 100: 2. Scores missing 2.

test_1000_learners: time the refresh, and time how long the first page takes to change week.
  The first page still shows 10 names. The full list is longer: see outputs/recount_1000.md after
  py checks/recount.py data/test_1000_learners --name recount_1000
"""

if __name__ == "__main__":
    source = Path(sys.argv[1]) if len(sys.argv) == 2 else None
    if source is None or not source.is_dir():
        sys.exit('ERROR: give the folder that holds the track folders, for example "data/Module 7 Data"')
    builds = (("test_next_quarter", next_quarter), ("test_bad_files", bad_files), ("test_1000_learners", thousand_learners))
    for name, build in builds:
        target = source.parent / name
        if target.exists():
            sys.exit(f"ERROR: {target} already exists. Delete it yourself first, so nothing is lost by mistake.")
        build(source, target)
        print("made", target)
    print(EXPECTED)
