"""Tests for splitting text into claims and reading claim references."""

import pytest

from patent_claim_checker.parser import parse_claims


def test_splits_numbered_claims_and_joins_wrapped_lines():
    claims = parse_claims("CLAIMS\n\n1. A pump comprising\na motor.\n\n2) A pump of claim 1.")
    assert [(c.number, c.text) for c in claims] == [
        (1, "A pump comprising a motor."),
        (2, "A pump of claim 1."),
    ]


def test_claim_number_at_a_line_break_does_not_start_a_new_claim():
    claims = parse_claims("1. A pump.\n2. A pump according to claim\n1.\n3. A valve.")
    assert [c.number for c in claims] == [1, 2, 3]


@pytest.mark.parametrize(
    ("wording", "expected"),
    [
        ("claim 1", (1,)),
        ("claim 1 or claim 3", (1, 3)),
        ("claims 1 to 3", (1, 2, 3)),
        ("claims 1-3", (1, 2, 3)),
        ("claims 1, 2 or 4", (1, 2, 4)),
        ("claims 1, 2, or 4", (1, 2, 4)),
        ("claims 1 to 2 or 4", (1, 2, 4)),
        ("any preceding claim", (1, 2, 3, 4)),
        ("any one of the previous claims", (1, 2, 3, 4)),
    ],
)
def test_reads_claim_references(wording, expected):
    text = "1. A.\n2. B.\n3. C.\n4. D.\n" + f"5. A pump according to {wording}, having a motor."
    assert parse_claims(text)[-1].refers_to == expected


def test_no_claims():
    assert parse_claims("This text has no numbered claims.") == []
