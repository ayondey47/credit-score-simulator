"""Command-line interface for the credit score simulator.

Usage:
    python cli.py --on-time 0.98 --utilization 0.15 --age 6 --types 3 --inquiries 1
"""

from __future__ import annotations

import argparse

from creditscore import CreditProfile, compute_score


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Estimate a FICO-style credit score (educational model)."
    )
    parser.add_argument("--on-time", type=float, default=1.0,
                        help="Fraction of payments made on time (0-1)")
    parser.add_argument("--utilization", type=float, default=0.0,
                        help="Revolving balance / total limit (0-1+)")
    parser.add_argument("--age", type=float, default=0.0,
                        help="Average account age in years")
    parser.add_argument("--types", type=int, default=1,
                        help="Number of distinct account types")
    parser.add_argument("--inquiries", type=int, default=0,
                        help="Hard inquiries in the last ~12 months")
    args = parser.parse_args(argv)

    profile = CreditProfile(
        on_time_payment_rate=args.on_time,
        utilization=args.utilization,
        avg_account_age_years=args.age,
        num_account_types=args.types,
        recent_inquiries=args.inquiries,
    )
    print(compute_score(profile).summary())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
