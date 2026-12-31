"""Tests for the claim reference check."""

import pytest

from patent_claim_checker.parser import parse_claims
from patent_claim_checker.rules.claim_references import check_claim_references


@pytest.mark.parametrize(
    ("target", "expected"),
    [(1, None), (2, "refers to itself"), (3, "comes later"), (9, "does not exist")],
)
def test_claim_references(target, expected):
    text = f"1. A pump.\n2. A pump according to claim {target}.\n3. A valve."
    issues = check_claim_references(parse_claims(text))
    if expected is None:
        assert issues == []
    else:
        assert len(issues) == 1
        assert issues[0].claim == 2
        assert expected in issues[0].message
