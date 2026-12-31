"""Flags claims that refer to themselves, to a later claim or to a missing claim."""

from patent_claim_checker.models import Claim, Issue

NAME = "claim-reference"


def check_claim_references(claims: list[Claim]) -> list[Issue]:
    """Check that every claim reference points to an earlier claim that exists."""
    known = {claim.number for claim in claims}
    issues = []
    for claim in claims:
        for target in claim.refers_to:
            if target == claim.number:
                problem = "refers to itself"
            elif target not in known:
                problem = f"refers to claim {target}, which does not exist"
            elif target > claim.number:
                problem = f"refers to claim {target}, which comes later"
            else:
                continue
            issues.append(Issue(claim.number, NAME, problem))
    return issues
