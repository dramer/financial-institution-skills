#!/usr/bin/env python3
"""Calculate dates under s. 655.0323, Florida Statutes.

Standard library only. Makes no network calls and writes no files.
"""
import argparse
from datetime import date, timedelta


def complaint_deadline(action):
    """Last day for a customer to complain about an action."""
    return action + timedelta(days=30)


def response_deadline(office_notice):
    """Last day for the institution's complaint response report."""
    return office_notice + timedelta(days=90)


def next_attestation(today):
    """The next July 1, counting today."""
    due = date(today.year, 7, 1)
    return due if today <= due else date(today.year + 1, 7, 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    iso = date.fromisoformat
    parser.add_argument("--action", type=iso, help="date service was denied, limited or ended (YYYY-MM-DD)")
    parser.add_argument("--office-notice", type=iso, help="date of the office's notice of a complaint")
    parser.add_argument("--today", type=iso, default=date.today(), help="defaults to today's date")
    args = parser.parse_args()
    if args.action and args.office_notice and args.office_notice < args.action:
        parser.error("--office-notice is before --action")

    if args.action:
        print(f"Customer's complaint to the office: no later than {complaint_deadline(args.action)}  (4)")
    if args.office_notice:
        print(f"Institution's complaint response report: no later than {response_deadline(args.office_notice)}  (5)")
    print(f"Next yearly attestation: {next_attestation(args.today)}  (3)")
    print("Calendar days. Confirm how the office counts days and treats a weekend or holiday.")


if __name__ == "__main__":
    main()
