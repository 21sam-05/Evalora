from statistics import mean, pstdev

from scipy.stats import spearmanr
from scipy.stats import scoreatpercentile


def calculate_mae(actual, predicted):
    if not actual or len(actual) != len(predicted):
        raise ValueError("Invalid score lists")

    errors = [
        abs(a - p)
        for a, p in zip(actual, predicted)
    ]

    return round(mean(errors), 4)


def calculate_spearman(actual, predicted):
    if len(actual) != len(predicted):
        raise ValueError("Score lengths must match")

    if len(actual) < 2:
        return None

    if len(set(actual)) == 1 or len(set(predicted)) == 1:
        return None

    correlation = spearmanr(actual, predicted).statistic

    return round(float(correlation), 4)


def calculate_latency(latencies):
    if not latencies:
        return None

    return {
        "average_ms": round(mean(latencies), 2),
        "p95_ms": round(
            float(scoreatpercentile(latencies, 95)), 2
        ),
    }


def calculate_failure_rate(total, successful):
    if total <= 0 or not 0 <= successful <= total:
        raise ValueError("Invalid evaluation counts")

    return round(
        ((total - successful) / total) * 100,
        2,
    )


def calculate_consistency(scores):
    if len(scores) < 2:
        return None

    return round(pstdev(scores), 4)