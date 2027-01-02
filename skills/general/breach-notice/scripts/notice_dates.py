#!/usr/bin/env python3
"""Calculate breach notice dates for California, Florida, Illinois, New York and Texas.

Standard library only. Makes no network calls and writes no files.
"""
import argparse
from datetime import date, timedelta

STATES = ("CA", "FL", "IL", "NY", "TX")
PROMPT = "without unreasonable delay, no fixed date"
WITH_PEOPLE = "no later than the notice to people"


def days(start, count):
    return start + timedelta(days=count)


def notice_plan(state, people, discovered, determined=None, fl_good_cause=False, total=None):
    """Return [(who, latest date or None, when in words or None, rule)] for one state.

    `total` is the number of people notified in all states. Only Texas uses it.
    """
    determined = determined or discovered
    total = total or people
    plan = []
    if state == "CA":
        limit = days(discovered, 30)
        plan.append(("Affected people", limit, None, "Civ. Code 1798.82(a)"))
        if people > 500:
            plan.append(("Attorney General", days(limit, 15),
                         "15 days after people are told, so earlier if they are told earlier", "1798.82(f)"))
    elif state == "FL":
        limit = days(discovered, 30)
        plan.append(("Affected people", days(discovered, 45) if fl_good_cause else limit, None,
                     "s. 501.171(4)(a)" + (", with 15 more days under (3)(a)" if fl_good_cause else "")))
        if people >= 500:
            plan.append(("Department of Legal Affairs", limit, None, "s. 501.171(3)(a)"))
        if people > 1000:
            plan.append(("Consumer reporting agencies", None, PROMPT, "s. 501.171(5)"))
    elif state == "IL":
        plan.append(("Affected people", None, PROMPT, "815 ILCS 530/10(a)"))
        if people > 500:
            plan.append(("Attorney General", None, WITH_PEOPLE, "530/10(e)(2)"))
    elif state == "NY":
        limit = days(discovered, 30)
        plan.append(("Affected people", limit, None, "GBL 899-aa(2)"))
        plan.append(("Attorney General, Department of State, State Police", None,
                     "with the notice to people, without delaying it", "899-aa(8)(a)"))
        if people > 5000:
            plan.append(("Consumer reporting agencies", None,
                         "with the notice to people, without delaying it", "899-aa(8)(b)"))
    elif state == "TX":
        if people >= 250:
            plan.append(("Attorney General", days(determined, 30), None, "Bus. & Com. Code 521.053(i)"))
        plan.append(("Affected people", days(determined, 60), None, "521.053(b)"))
        if total > 10000:
            plan.append(("Consumer reporting agencies", None, PROMPT, "521.053(h)"))
    else:
        raise ValueError(f"{state} is not covered")
    return plan


def count(text):
    state, _, number = text.upper().partition("=")
    if not number.isdecimal() or int(number) < 1:
        raise argparse.ArgumentTypeError("use STATE=NUMBER, such as TX=300")
    return state, int(number)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    iso = date.fromisoformat
    parser.add_argument("--discovered", type=iso, required=True,
                        help="first date of discovery, notice or reason to believe (YYYY-MM-DD)")
    parser.add_argument("--determined", type=iso, help="date the breach was determined, if later; used for Texas")
    parser.add_argument("--people", type=count, action="append", required=True, metavar="STATE=NUMBER",
                        help="people affected who live in a state; repeat for each state")
    parser.add_argument("--fl-good-cause", action="store_true",
                        help="written good cause was given to Florida within the first 30 days")
    args = parser.parse_args()
    if args.determined and args.determined < args.discovered:
        parser.error("--determined is before --discovered")
    people = dict(args.people)
    if len(people) < len(args.people):
        parser.error("give each state once")

    total = sum(people.values())
    rows = [(state, *row) for state in people if state in STATES
            for row in notice_plan(state, people[state], args.discovered, args.determined, args.fl_good_cause, total)]
    missing = [state for state in people if state not in STATES]
    if missing:
        print(f"NOT COVERED, ask counsel: {', '.join(missing)}")
    print("Fixed dates, earliest first:")
    for state, who, latest, words, rule in sorted((r for r in rows if r[2]), key=lambda r: r[2]):
        print(f"  {latest}  {state}  {who}  [{rule}]" + (f"  {words}" if words else ""))
    print("No fixed date:")
    for state, who, latest, words, rule in rows:
        if not latest:
            print(f"  {state}  {who}: {words}  [{rule}]")
    print("These are outer limits in calendar days. Every state also expects notice without unreasonable delay.")
    print("Regulator deadlines in hours are not included. See the state and federal pages.")


if __name__ == "__main__":
    main()
