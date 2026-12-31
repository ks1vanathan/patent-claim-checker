"""The list of checks.

A rule is a function that takes the full list of claims and returns a list of issues.
To add one, write it in its own file in this folder and add it to ``RULES``.
"""

from collections.abc import Callable

from patent_claim_checker.models import Claim, Issue
from patent_claim_checker.rules.antecedent_basis import check_antecedent_basis
from patent_claim_checker.rules.claim_references import check_claim_references

Rule = Callable[[list[Claim]], list[Issue]]

RULES: list[Rule] = [check_claim_references, check_antecedent_basis]


def run_rules(claims: list[Claim]) -> list[Issue]:
    """Run every rule and return the issues in claim order."""
    issues = [issue for rule in RULES for issue in rule(claims)]
    return sorted(issues, key=lambda issue: issue.claim)
