import copy
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tools"))
import matrix  # noqa: E402


def test_issued_matrix_is_valid():
    errors, warnings = matrix.validate(matrix.load())
    assert errors == []
    assert warnings == []


def test_shared_source_vote_is_flagged():
    m = copy.deepcopy(matrix.load())
    del m["functions"]["CF-03"]["common_source_accepted"]
    _, warnings = matrix.validate(m)
    assert any("CF-03" in w and "not independent" in w for w in warnings)


def test_slow_response_is_rejected():
    m = copy.deepcopy(matrix.load())
    m["functions"]["CF-01"]["required_response_s"] = 200  # more than half of 300 s
    errors, _ = matrix.validate(m)
    assert any("CF-01" in e and "half the attack safety time" in e for e in errors)


def test_forensics_alone_is_not_containment():
    m = copy.deepcopy(matrix.load())
    m["functions"]["CF-02"]["effects"] = ["FE-04"]
    errors, _ = matrix.validate(m)
    assert any("CF-02" in e and "no safety-related final element" in e for e in errors)


def test_vote_must_match_causes():
    m = copy.deepcopy(matrix.load())
    m["functions"]["CF-02"]["voting"] = "2oo2"
    errors, _ = matrix.validate(m)
    assert any("CF-02" in e and "3 causes" in e for e in errors)
