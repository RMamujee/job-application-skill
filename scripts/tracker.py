"""Application tracker: a local CSV file that opens in Excel or any spreadsheet app.

Usage:
  python scripts/tracker.py list            print every logged application
  python scripts/tracker.py add row.json    log one application (row.json = array of the 9 values)

Columns: Company, Role, Location, Date Applied, Status, Last Update, Next Step, Applied Via, Notes.
"add" refuses a row whose company + role is already logged, so nothing is recorded twice.
The file location comes from "tracker_csv" in config.json (default: tracker.csv in the skill folder).
"""
import csv
import os
import re
import sys

from _common import load_config, read_input, utf8_console

HEADER = ["Company", "Role", "Location", "Date Applied", "Status", "Last Update", "Next Step", "Applied Via", "Notes"]


def read_rows(path):
    if not os.path.exists(path):
        return []
    try:
        try:
            with open(path, newline="", encoding="utf-8-sig") as f:
                table = list(csv.reader(f))
        except UnicodeDecodeError:
            # Excel's plain "CSV" save writes the Windows code page, not UTF-8.
            with open(path, newline="", encoding="cp1252", errors="replace") as f:
                table = list(csv.reader(f))
        return [row for row in table[1:] if any(cell.strip() for cell in row)]
    except PermissionError:
        sys.exit(f"ERR cannot read {path}: close it in Excel (or any other program) and run this again")


def write_rows(path, rows):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    temp = path + ".tmp"
    try:
        # Write a complete copy first, then swap it in, so a failure cannot leave half a log.
        # utf-8-sig so that Excel reads accented names correctly.
        with open(temp, "w", newline="", encoding="utf-8-sig") as f:
            csv.writer(f).writerows([HEADER] + rows)
        os.replace(temp, path)
    except PermissionError:
        if os.path.exists(temp):
            os.remove(temp)
        sys.exit(f"ERR cannot write {path}: close it in Excel (or any other program) and run this again")


def safe_cell(value):
    """Company and role names come from web pages. A cell that starts with = + - @ would run as a
    formula when the CSV is opened in a spreadsheet, so store it as text instead."""
    text = "" if value is None else str(value)
    return "'" + text if re.match(r"[=+\-@\t\r]", text) else text


def norm(value):
    return re.sub(r"^'", "", str(value or "")).strip().lower()


def cell(row, index):
    return row[index] if len(row) > index else ""


def main():
    utf8_console()
    path = load_config()["tracker_csv"]
    args = sys.argv[1:]
    if args == ["list"]:
        rows = read_rows(path)
        for row in rows:
            print(" | ".join(cell(row, i) for i in (0, 1, 3, 4)))
        print(f"{len(rows)} application(s) logged in {path.replace(os.sep, '/')}")
    elif len(args) == 2 and args[0] == "add":
        values = read_input(args[1], list)
        if len(values) != len(HEADER):
            sys.exit(f"ERR row.json must be an array of {len(HEADER)} values: {', '.join(HEADER)}")
        row = [safe_cell(v) for v in values]
        rows = read_rows(path)
        if any(norm(cell(r, 0)) == norm(row[0]) and norm(cell(r, 1)) == norm(row[1]) for r in rows):
            print("already logged:", row[0], "|", row[1])
            return
        write_rows(path, [row] + rows)  # newest first
        print("logged:", row[0], "|", row[1])
    else:
        sys.exit("usage: python scripts/tracker.py list | add row.json")


if __name__ == "__main__":
    main()
