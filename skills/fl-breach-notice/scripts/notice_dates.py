#!/usr/bin/env python3
"""Calculate notice dates under s. 501.171, Florida Statutes.

Standard library only. Makes no network calls and writes no files.
"""
import argparse
from datetime import date, timedelta


def notice_plan(determined, affected, good_cause=False):
    """Return [(who, latest date or None, rule)] for the covered entity's own notices."""
    limit = determined + timedelta(days=30)
    people = determined + timedelta(days=45) if good_cause else limit
    plan = [("Affected people in Florida", people, "(4)(a)" + (" with 15 more days under (3)(a)" if good_cause else ""))]
    if affected >= 500:
        plan.append(("Department of Legal Affairs", limit, "(3)(a)"))
    if affected > 1000:
        plan.append(("Nationwide consumer reporting agencies", None, "(5)"))
    return plan


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    iso = date.fromisoformat
    parser.add_argument("--determined", type=iso, required=True,
                        help="date the breach was determined, or there was first reason to believe it (YYYY-MM-DD)")
    parser.add_argument("--affected", type=int, required=True, help="number of people in Florida affected")
    parser.add_argument("--good-cause", action="store_true",
                        help="written good cause was given to the department within the first 30 days")
    args = parser.parse_args()
    if args.affected < 1:
        parser.error("--affected must be 1 or more")

    print(f"Breach determined, or first reason to believe: {args.determined}")
    for who, latest, rule in notice_plan(args.determined, args.affected, args.good_cause):
        when = f"no later than {latest}" if latest else "without unreasonable delay, no fixed date"
        print(f"{who}: {when}  {rule}")
    print("These are outer limits in calendar days. Notice is due as quickly as practicable.")


if __name__ == "__main__":
    main()
