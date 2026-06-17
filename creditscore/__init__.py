"""Educational FICO-style credit score simulator."""

from .score import (
    CreditProfile,
    compute_score,
    CreditScore,
    FactorScore,
)

__all__ = ["CreditProfile", "compute_score", "CreditScore", "FactorScore"]
__version__ = "1.0.0"
