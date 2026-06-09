import numpy as np

from go_ravln.planning.risk_aware_los import RiskAwareLOS


def test_risk_aware_los_rejects_high_risk_segment() -> None:
    occupancy = np.zeros((10, 10), dtype=np.float32)
    safety_mu = np.ones((10, 10), dtype=np.float32)
    safety_sigma = np.zeros((10, 10), dtype=np.float32)
    for i in range(10):
        safety_mu[i, i] = 0.1

    los = RiskAwareLOS(safety_threshold=0.5, uncertainty_weight=1.0)
    result = los.check((0, 0), (9, 9), occupancy, safety_mu, safety_sigma)

    assert not result.accepted
    assert result.reason == "rejected_by_risk"


def test_risk_aware_los_accepts_safe_segment() -> None:
    occupancy = np.zeros((10, 10), dtype=np.float32)
    safety_mu = np.ones((10, 10), dtype=np.float32)
    safety_sigma = np.zeros((10, 10), dtype=np.float32)

    los = RiskAwareLOS(safety_threshold=0.5)
    result = los.check((0, 0), (9, 9), occupancy, safety_mu, safety_sigma)

    assert result.accepted

