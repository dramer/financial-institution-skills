#!/usr/bin/env python3
"""Calculate dormancy, notice and report dates under chapter 717, Florida Statutes.

Standard library only. Makes no network calls and writes no files.
"""
import argparse
from datetime import date, timedelta

YEARS = {
    "deposit": 5,
    "official-check": 5,
    "money-order": 7,
    "travelers-check": 15,
    "safe-deposit": 3,
    "virtual-currency": 7,
    "other": 5,
}


def add_years(day, years):
    try:
        return day.replace(year=day.year + years)
    except ValueError:  # February 29
        return date(day.year + years, 3, 1)


def property_dates(kind, start, value, died=None, filing=None):
    """Return the dates as a dict. A notice that is not required is None."""
    abandoned = add_years(start, YEARS[kind])
    if kind == "safe-deposit":  # "more than" 3 years
        abandoned += timedelta(days=1)
    if died:
        abandoned = min(abandoned, add_years(died, 2))
    last_day = date(abandoned.year + 1, 4, 30)  # due before May 1
    filing = filing or last_day
    if filing <= abandoned:
        raise ValueError("the filing date must be after the property is presumed abandoned")
    first = (filing - timedelta(days=180), filing - timedelta(days=90)) if value >= 50 else None
    return {
        "abandoned": abandoned,
        "report_year": abandoned.year,
        "last_day": last_day,
        "filing": filing,
        "first_notice": first,
        "second_notice": filing - timedelta(days=60) if value > 1000 else None,
        "box_delivery": last_day + timedelta(days=120) if kind == "safe-deposit" else None,
        "sale_from": filing - timedelta(days=30) if kind == "virtual-currency" else None,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    iso = date.fromisoformat
    parser.add_argument("--type", choices=YEARS, required=True)
    parser.add_argument("--start", type=iso, required=True, help="date the clock starts (YYYY-MM-DD)")
    parser.add_argument("--value", type=float, required=True, help="value in dollars")
    parser.add_argument("--owner-died", type=iso, help="date of death, if the institution knows of it")
    parser.add_argument("--filing", type=iso, help="planned filing date; defaults to April 30")
    args = parser.parse_args()
    if not 0 <= args.value < float("inf"):
        parser.error("--value must be 0 or more")
    try:
        d = property_dates(args.type, args.start, args.value, args.owner_died, args.filing)
    except ValueError as error:
        parser.error(str(error))

    print(f"Presumed abandoned if there is no owner activity: {d['abandoned']}")
    print(f"Goes in the report for {d['report_year']}, last day to file: {d['last_day']}  717.117(11)")
    print(f"Planned filing date: {d['filing']}" + ("  LATE unless extended" if d["filing"] > d["last_day"] else ""))
    if d["first_notice"]:
        print(f"First notice: from {d['first_notice'][0]} to {d['first_notice'][1]}  717.117(2)")
    else:
        print("First notice: not required under $50")
    if d["second_notice"]:
        print(f"Second notice, certified mail: no later than {d['second_notice']}  717.117(3)")
    else:
        print("Second notice: not required at $1,000 or less")
    if d["box_delivery"]:
        print(f"Box contents: deliver no earlier than {d['box_delivery']}  717.119(6)")
    if d["sale_from"]:
        print(f"Virtual currency: sell between {d['sale_from']} and {d['filing']}  717.119(4)")
    if args.owner_died:
        print("The date of death was used. Ask counsel to confirm that the 2-year rule applies to this property.")
    print("Owner activity restarts the clock. Run this again if the filing date changes.")


if __name__ == "__main__":
    main()
