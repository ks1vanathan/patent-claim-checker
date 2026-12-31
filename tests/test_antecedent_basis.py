"""Tests for the antecedent basis check. Add an example here for every wrong result found."""

import pytest

from patent_claim_checker.parser import parse_claims
from patent_claim_checker.rules.antecedent_basis import check_antecedent_basis


def messages(text: str) -> list[tuple[int, str]]:
    return [(i.claim, i.message) for i in check_antecedent_basis(parse_claims(text))]


@pytest.mark.parametrize(
    "claim",
    [
        "A pump comprising a valve, wherein the valve is open.",
        "A pump comprising a pressure relief valve, wherein said valve is open.",
        "A pump comprising a valve (10), wherein the valve (10) is open.",
        "A pump comprising at least one valve, wherein the at least one valve is open.",
        "A pump comprising a plurality of valves, wherein each of the valves is open.",
        "A process comprising feeding water to a tank and heating the water.",
        "A pump comprising a housing and a seal mounted in the housing.",
        "A pump comprising a valve movable by a motor, wherein the valve is a ball valve.",
        "A pump comprising a first valve and a second valve, the second being larger.",
        "A pump comprising a rod, wherein the length of the rod is 10 mm.",
        "A plate having a substantially flat face, wherein the flat face is coated.",
        "A mixture comprising an acid selected from the group consisting of X and Y.",
    ],
)
def test_accepts_correct_claims(claim):
    assert messages(f"1. {claim}") == []


@pytest.mark.parametrize(
    ("claim", "term"),
    [
        ("A pump comprising a motor, wherein the valve is open.", "the valve"),
        ("A pump comprising a valve seat, wherein the valve is open.", "the valve"),
        ("A pump comprising a valve, wherein the control valve is open.", "the control valve"),
        ("A pump comprising a motor, wherein said shaft rotates.", "the shaft"),
    ],
)
def test_reports_terms_never_introduced(claim, term):
    assert messages(f"1. {claim}") == [(1, f'"{term}" has not been introduced')]


def test_reports_term_used_before_it_is_introduced():
    found = messages("1. A pump wherein the valve is open, the pump comprising a valve.")
    assert found == [(1, '"the valve" is used before it is introduced')]


def test_dependent_claim_inherits_terms_through_a_chain():
    text = "1. A pump comprising a motor.\n2. A pump of claim 1 having a fan.\n"
    assert messages(text + "3. A pump of claim 2, wherein the motor drives the fan.") == []


def test_term_must_be_introduced_on_every_route():
    text = "1. A pump.\n2. A pump of claim 1 having a valve.\n"
    found = messages(text + "3. A pump of claim 1 or 2, wherein the valve is open.")
    assert found == [
        (3, '"the valve" is not introduced when this claim depends on claim 1'),
    ]


def test_missing_term_is_reported_once():
    text = "1. A pump wherein the valve is open and the valve is steel.\n"
    assert len(messages(text + "2. A pump of claim 1, wherein the valve is round.")) == 1


def test_claim_with_only_a_bad_reference_is_skipped():
    assert (
        messages("1. A pump having a motor.\n2. A pump of claim 7, wherein the motor runs.") == []
    )


@pytest.mark.xfail(reason="Known limit: possessives such as 'the pump's outlet' are not linked")
def test_known_limit_possessive():
    assert messages("1. A pump, wherein the pump's outlet is open.") != []
