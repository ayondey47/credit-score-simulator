# Credit Score Simulator

[![tests](https://github.com/ayondey47/credit-score-simulator/actions/workflows/tests.yml/badge.svg)](https://github.com/ayondey47/credit-score-simulator/actions/workflows/tests.yml)

A dependency-free, educational **FICO-style credit score** simulator. It
estimates a 300-850 score from the five factor categories FICO publishes, using
their published *weights*:

| Factor | Weight |
|--------|:------:|
| Payment history | 35% |
| Credit utilization | 30% |
| Length of credit history | 15% |
| Credit mix | 10% |
| New credit (recent inquiries) | 10% |

Each factor is scored 0-1, combined by weight, mapped onto 300-850, and the tool
explains which factor is holding the score back and the highest-impact fix.

> Educational approximation only. Real FICO/VantageScore models are proprietary
> and far more complex — this is not your actual score.

## Install

Python 3.10+ standard library only.

```bash
git clone https://github.com/ayondey47/credit-score-simulator.git
cd credit-score-simulator
```

## Usage

```bash
python cli.py --on-time 0.98 --utilization 0.15 --age 6 --types 3 --inquiries 1
```

```
Estimated score: 777  (Very Good)

factor              weight      rating
payment_history       35%   excellent
utilization           30%   excellent
credit_age            15%        good
credit_mix            10%        good
new_credit            10%   excellent

Biggest opportunity: credit_age
  -> Keep older accounts open to raise your average account age.
```

## Library use

```python
from creditscore import CreditProfile, compute_score

profile = CreditProfile(
    on_time_payment_rate=0.98, utilization=0.15,
    avg_account_age_years=6, num_account_types=3, recent_inquiries=1,
)
result = compute_score(profile)
result.score          # 777
result.rating         # "Very Good"
result.weakest().name # "credit_age"
result.suggestion()
```

## Tests

```bash
python -m pytest
```

14 tests verify the weights sum to 1.0, the perfect/worst profiles hit the
score bounds, payment history dominates, lower utilization helps, the weakest
factor is identified, and the rating bands.

## License

MIT — see [LICENSE](LICENSE).
