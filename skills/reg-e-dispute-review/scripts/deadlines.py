#!/usr/bin/env python3
"""Calculate Regulation E (12 CFR 1005.11) error resolution dates.

Standard library only. Makes no network calls and writes no files.
"""
import argparse
from datetime import date, timedelta


def add_business_days(start, count, holidays=(), saturday_open=False):
    """Return the date `count` business days after `start` (start excluded)."""
    last_open_weekday = 5 if saturday_open else 4
    day = start
    while count:
        day += timedelta(days=1)
        if day.weekday() <= last_open_weekday and day not in holidays:
            count -= 1
    return day


def deadlines(notice, new_account=False, foreign=False, pos=False,
              holidays=(), saturday_open=False):
    initial_days = 20 if new_account else 10
    extended_days = 90 if (new_account or foreign or pos) else 45
    return {
        "initial_days": initial_days,
        "initial": add_business_days(notice, initial_days, holidays, saturday_open),
        "extended_days": extended_days,
        "extended": notice + timedelta(days=extended_days),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    iso = date.fromisoformat
    parser.add_argument("--notice", type=iso, required=True,
                        help="date the institution received the notice (YYYY-MM-DD)")
    parser.add_argument("--statement", type=iso,
                        help="date the statement first showing the error was sent")
    parser.add_argument("--new-account", action="store_true",
                        help="transfer was within 30 days after the first deposit")
    parser.add_argument("--foreign", action="store_true",
                        help="transfer was not initiated within a US state")
    parser.add_argument("--pos", action="store_true",
                        help="point-of-sale debit card transaction")
    parser.add_argument("--holiday", type=iso, action="append", default=[],
                        help="date the institution is closed (repeatable)")
    parser.add_argument("--saturday-open", action="store_true",
                        help="count Saturdays as business days")
    args = parser.parse_args()

    result = deadlines(args.notice, args.new_account, args.foreign, args.pos,
                       set(args.holiday), args.saturday_open)
    print(f"Notice received: {args.notice}")
    if args.statement:
        last_day = args.statement + timedelta(days=60)
        status = "within" if args.notice <= last_day else "AFTER"
        print(f"60-day notice period ended or ends: {last_day} (notice is {status} it)")
    print(f"Decide, or give provisional credit, by: {result['initial']} "
          f"({result['initial_days']} business days)")
    print(f"If provisional credit is given, decide by: {result['extended']} "
          f"({result['extended_days']} calendar days)")
    closed = ", ".join(str(d) for d in sorted(args.holiday)) or "none entered"
    weekend = "Sundays" if args.saturday_open else "Saturdays and Sundays"
    print(f"Days skipped: {weekend}; holidays: {closed}")


if __name__ == "__main__":
    main()
