"""Tests for the credit score simulator."""

import pytest

from creditscore import CreditProfile, compute_score
from creditscore.score import SCORE_MIN, SCORE_MAX, WEIGHTS


def test_weights_sum_to_one():
    assert sum(WEIGHTS.values()) == pytest.approx(1.0)


def test_perfect_profile_is_near_max():
    profile = CreditProfile(
        on_time_payment_rate=1.0, utilization=0.05,
        avg_account_age_years=15, num_account_types=4, recent_inquiries=0,
    )
    result = compute_score(profile)
    assert result.score == SCORE_MAX
    assert result.rating == "Exceptional"


def test_worst_profile_is_near_min():
    profile = CreditProfile(
        on_time_payment_rate=0.0, utilization=1.0,
        avg_account_age_years=0, num_account_types=0, recent_inquiries=10,
    )
    result = compute_score(profile)
    assert result.score == SCORE_MIN
    assert result.rating == "Poor"


def test_score_within_bounds():
    profile = CreditProfile(0.5, 0.5, 5, 2, 3)
    result = compute_score(profile)
    assert SCORE_MIN <= result.score <= SCORE_MAX


def test_late_payments_dominate():
    # Payment history is the heaviest factor; missing payments tanks the score.
    good = compute_score(CreditProfile(1.0, 0.1, 8, 3, 0)).score
    bad = compute_score(CreditProfile(0.6, 0.1, 8, 3, 0)).score
    assert bad < good - 80


def test_low_utilization_beats_high():
    low = compute_score(CreditProfile(1.0, 0.05, 5, 3, 0)).score
    high = compute_score(CreditProfile(1.0, 0.90, 5, 3, 0)).score
    assert low > high


def test_weakest_factor_identified():
    # Everything strong except utilization.
    profile = CreditProfile(1.0, 0.95, 10, 4, 0)
    result = compute_score(profile)
    assert result.weakest().name == "utilization"
    assert "below 10%" in result.suggestion()


def test_factor_points_sum_maps_to_score():
    profile = CreditProfile(0.9, 0.2, 6, 3, 1)
    result = compute_score(profile)
    total = sum(f.points for f in result.factors)
    expected = round(SCORE_MIN + total * (SCORE_MAX - SCORE_MIN))
    assert result.score == expected


@pytest.mark.parametrize("score,rating", [
    (810, "Exceptional"), (760, "Very Good"), (700, "Good"),
    (600, "Fair"), (500, "Poor"),
])
def test_rating_bands(score, rating):
    from creditscore.score import _rating
    assert _rating(score) == rating


def test_summary_renders():
    text = compute_score(CreditProfile(0.95, 0.2, 5, 3, 1)).summary()
    assert "Estimated score" in text
    assert "Biggest opportunity" in text
