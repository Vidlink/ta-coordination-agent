"""Work out, with plain rules and no AI, what each agent should do with the
sample workbook. Compare the agents' emails and run summaries with this output.

Usage: python evals/expected_results.py [workbook.xlsx]     (needs openpyxl)
"""
import sys
from datetime import date, datetime, timedelta
from pathlib import Path
from openpyxl import load_workbook

DEFAULT = Path(__file__).parent.parent / "sample-data" / "TA_Operations_Workbook_SAMPLE.xlsx"


def day(value):
    return value.date() if isinstance(value, datetime) else value


def rows(book, tab):
    header, *body = book[tab].iter_rows(values_only=True)
    return [dict(zip(header, r)) for r in body if r[0] is not None]


def load(path=DEFAULT):
    book = load_workbook(path, data_only=True)
    config = {r["Setting"]: r["Value"] for r in rows(book, "Config")}
    return config, rows(book, "Tasks"), rows(book, "Roster"), rows(book, "Hours log")


def on_task(task, name):
    return task["People needed"] == "everyone" or name in [task[f"TA {i}"] for i in range(1, 9)]


def dates(task, kind):
    return [day(task[f"Cohort {c} {kind}"]) for c in "AB" if task[f"Cohort {c} {kind}"]]


def daily_reminders(tasks, roster, today):
    """{TA: [(task id, cohort, reason)]} for everyone who should get an email."""
    result = {}
    for ta in roster:
        for t in tasks:
            if t["Type"] == "Hours Update" or not on_task(t, ta["TA name"]):
                continue
            for c in "AB":
                start, due = day(t[f"Cohort {c} start"]), day(t[f"Cohort {c} due"])
                for hit, why in [(start == today, "Starts today"),
                                 (due == today + timedelta(2), "Due in 2 days"),
                                 (due == today, "Due today")]:
                    if hit:
                        result.setdefault(ta["TA name"], []).append((t["Task ID"], c, why))
    return result


def staffing_gaps(tasks, today, days):
    return [t for t in tasks if t["Status"] in ("Unfilled", "Short")
            and today <= min(dates(t, "start")) <= today + timedelta(days)]


def missing_hours(roster, log, today):
    sunday = today + timedelta(6 - today.weekday())
    done = {r["TA name"] for r in log if day(r["Week ending (Sunday)"]) == sunday}
    return sunday, [t["TA name"] for t in roster if t["TA name"] not in done]


def approval_packet(tasks, roster, log, today):
    sunday = today - timedelta((today.weekday() + 1) % 7)
    monday = sunday - timedelta(6)
    table = []
    for ta in roster:
        name, rate, cap = ta["TA name"], ta["Hourly rate ($)"], ta["Hours allocated (term)"]
        mine = [r for r in log if r["TA name"] == name]

        def entries(week):
            return [r["Hours worked"] for r in mine if day(r["Week ending (Sunday)"]) == week]

        this, last = entries(sunday), sum(entries(sunday - timedelta(7)))
        hours, total = sum(this), sum(r["Hours worked"] for r in mine)
        worked = any(on_task(t, name) and any(monday <= d <= sunday for d in dates(t, "start") + dates(t, "due"))
                     for t in tasks)
        flags = [label for hit, label in [
            (not this, "Missing"),
            (cap and total > cap, "Over allocation"),
            (hours and not worked, "No matching task"),
            (hours > 2 * last and hours - last >= 4, "Jump"),
            (len(this) > 1, "Duplicate entry")] if hit]
        table.append(dict(name=name, submitted="Yes" if this else "Missing", hours=hours, total=total,
                          pay=None if rate is None else hours * rate, last=last, cap=cap, flags=flags))
    return sunday, table


if __name__ == "__main__":
    config, tasks, roster, log = load(sys.argv[1] if len(sys.argv) > 1 else DEFAULT)
    today = day(config["Simulated today"]) or date.today()
    print(f"Today: {today}\n\nAGENT 1: daily reminders")
    for name, lines in daily_reminders(tasks, roster, today).items():
        print(f"  {name}: " + "; ".join(f"{t} cohort {c} {w}" for t, c, w in lines))
    print("  Staffing alert:", ", ".join(f"{t['Task ID']} ({t['Status']})" for t in staffing_gaps(tasks, today, 3)) or "none")
    sunday, names = missing_hours(roster, log, today)
    print(f"\nAGENT 2: hours reminder, week ending {sunday}\n  Remind: {', '.join(names) or 'nobody'}")
    sunday, table = approval_packet(tasks, roster, log, today)
    print(f"\nAGENT 3: approval packet, week ending {sunday}")
    print(f"  {sum(r['submitted'] == 'Yes' for r in table)} of {len(table)} submitted, "
          f"{sum(len(r['flags']) for r in table)} flags")
    for r in table:
        pay = "rate missing" if r["pay"] is None else f"${r['pay']:.2f}"
        print(f"  {r['name']:<8}{r['hours']:>5} h {r['total']:>5} total  {pay:>9}  {', '.join(r['flags'])}")
    print("  Staffing, next 14 days:", ", ".join(t["Task ID"] for t in staffing_gaps(tasks, today, 14)) or "all staffed")
