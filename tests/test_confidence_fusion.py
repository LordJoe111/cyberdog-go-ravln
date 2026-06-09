import numpy as np

from go_ravln.mapping.confidence_map import ConfidenceConfig, ConfidenceMap


def test_confidence_fusion_weighted_average() -> None:
    model = ConfidenceMap(ConfidenceConfig(max_confidence=1.0, eps=1e-6))
    value, confidence = model.fuse_scalar(
        prev_value=0.2,
        prev_confidence=0.25,
        curr_value=0.8,
        curr_confidence=0.75,
    )
    assert np.isclose(value, 0.65, atol=1e-5)
    assert np.isclose(confidence, 1.0, atol=1e-6)


def test_angle_confidence_center_higher_than_edge() -> None:
    model = ConfidenceMap()
    conf = model.angle_confidence((11, 11), fx=10.0, fy=10.0, cx=5.0, cy=5.0)
    assert conf[5, 5] > conf[0, 0]
    assert conf[5, 5] <= 1.0

