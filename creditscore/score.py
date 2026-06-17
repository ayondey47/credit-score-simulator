"""Educational FICO-style credit score model — pure functions, no I/O.

Estimates a 300-850 credit score from the five factor categories FICO publishes,
using their published *weights*:

* Payment history    35%
* Credit utilization 30%
* Length of history  15%
* Credit mix         10%
* New credit         10%

Each factor is scored 0-1, combined by weight, and mapped onto the 300-850 range.
The model also explains which factors are dragging the score down and suggests
the highest-impact improvement.

This is an educational approximation. Real FICO/VantageScore models are
proprietary and far more complex; do not treat the output as your actual score.
"""

from __future__ import annotations

from dataclasses import dataclass

SCORE_MIN, SCORE_MAX = 300, 850

WEIGHTS = {
    "payment_history": 0.35,
    "utilization": 0.30,
    "credit_age": 0.15,
    "credit_mix": 0.10,
    "new_credit": 0.10,
}


@dataclass
class CreditProfile:
    """Inputs describing a borrower's credit behavior."""

    on_time_payment_rate: float = 1.0   # 0-1 fraction of payments made on time
    utilization: float = 0.0            # revolving balance / total limit (0-1+)
    avg_account_age_years: float = 0.0  # average age of open accounts
    num_account_types: int = 1          # distinct types (card, auto, mortgage, ...)
    recent_inquiries: int = 0           # hard inquiries in the last ~12 months


def _clamp(x: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, x))


def _payment_factor(rate: float) -> float:
    # Late payments hurt sharply, so square the on-time rate.
    return _clamp(rate) ** 2


def _utilization_factor(util: float) -> float:
    # Best under 10%; degrades to zero as utilization approaches 100%.
    if util <= 0.10:
        return 1.0
    return _clamp(1 - (util - 0.10) / 0.90)


def _age_factor(years: float) -> float:
    # Full credit at ~10 years of average account age.
    return _clamp(years / 10.0)


def _mix_factor(num_types: int) -> float:
    # Full credit at 4 distinct account types.
    return _clamp(num_types / 4.0)


def _new_credit_factor(inquiries: int) -> float:
    # Each inquiry costs ~1/6; six or more recent inquiries zeroes the factor.
    return _clamp(1 - inquiries / 6.0)


@dataclass
class FactorScore:
    """A single factor's contribution."""

    name: str
    weight: float
    factor: float          # 0-1
    points: float          # contribution to the 0-1 weighted total

    @property
    def rating(self) -> str:
        if self.factor >= 0.8:
            return "excellent"
        if self.factor >= 0.6:
            return "good"
        if self.factor >= 0.4:
            return "fair"
        return "poor"


@dataclass
class CreditScore:
    """Result of a credit score estimate."""

    score: int
    rating: str
    factors: list[FactorScore]

    def weakest(self) -> FactorScore:
        return min(self.factors, key=lambda f: f.factor)

    def suggestion(self) -> str:
        worst = self.weakest()
        tips = {
            "payment_history": "Bring every account current and never miss a due date.",
            "utilization": "Pay balances down below 10% of your credit limits.",
            "credit_age": "Keep older accounts open to raise your average account age.",
            "credit_mix": "A healthy mix of credit types (card, installment) helps.",
            "new_credit": "Avoid opening several new accounts in a short period.",
        }
        return tips[worst.name]

    def summary(self) -> str:
        lines = [f"Estimated score: {self.score}  ({self.rating})", "",
                 f"{'factor':<18}{'weight':>8}{'rating':>12}"]
        for f in self.factors:
            lines.append(f"{f.name:<18}{f.weight:>7.0%}{f.rating:>12}")
        lines.append(f"\nBiggest opportunity: {self.weakest().name}")
        lines.append(f"  -> {self.suggestion()}")
        return "\n".join(lines)


def _rating(score: int) -> str:
    if score >= 800:
        return "Exceptional"
    if score >= 740:
        return "Very Good"
    if score >= 670:
        return "Good"
    if score >= 580:
        return "Fair"
    return "Poor"


def compute_score(profile: CreditProfile) -> CreditScore:
    """Compute an estimated credit score and factor breakdown."""
    factor_values = {
        "payment_history": _payment_factor(profile.on_time_payment_rate),
        "utilization": _utilization_factor(profile.utilization),
        "credit_age": _age_factor(profile.avg_account_age_years),
        "credit_mix": _mix_factor(profile.num_account_types),
        "new_credit": _new_credit_factor(profile.recent_inquiries),
    }

    factors: list[FactorScore] = []
    weighted_total = 0.0
    for name, weight in WEIGHTS.items():
        f = factor_values[name]
        points = f * weight
        weighted_total += points
        factors.append(FactorScore(name=name, weight=weight, factor=f, points=points))

    score = round(SCORE_MIN + weighted_total * (SCORE_MAX - SCORE_MIN))
    return CreditScore(score=score, rating=_rating(score), factors=factors)
