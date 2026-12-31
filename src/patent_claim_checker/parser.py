"""Splits plain text into numbered claims and finds which claims each one refers to."""

import re

from patent_claim_checker.models import Claim

# "1. A pump", "1) A pump" or "Claim 1: A pump" at the start of a line. Text must
# follow on the same line, so a wrapped "...of claim\n1." does not start a new claim.
CLAIM_START = re.compile(
    r"^[ \t]*(?:claim[ \t]+)?(\d{1,3})[ \t]*[.):][ \t]+(?=\S)", re.IGNORECASE | re.MULTILINE
)

# "claim 1", "claims 1 to 3", "claims 1, 2 or 4", "claims 1-3".
JOINER = r"(?:\s*,\s*(?:or|and)\s+|\s*,\s*|\s*[-\u2013]\s*|\s+(?:to|through|or|and)\s+)"
CLAIM_REF = re.compile(rf"\bclaims?\s+(\d{{1,3}}(?:{JOINER}\d{{1,3}}\b)*)", re.IGNORECASE)
RANGE = re.compile(r"(\d+)(?:\s*[-\u2013]\s*|\s+(?:to|through)\s+)(\d+)|(\d+)", re.IGNORECASE)

# "any preceding claim", "any one of the previous claims".
ALL_EARLIER = re.compile(r"\b(?:preceding|previous|foregoing)\s+claims?\b", re.IGNORECASE)


def parse_claims(text: str) -> list[Claim]:
    """Return the claims in ``text``. Anything before the first number is ignored."""
    starts = list(CLAIM_START.finditer(text))
    if not starts:
        return []
    ends = [m.start() for m in starts[1:]] + [len(text)]
    numbers = [int(m.group(1)) for m in starts]

    claims = []
    for start, end, number in zip(starts, ends, numbers, strict=True):
        body = " ".join(text[start.end() : end].split())
        claims.append(Claim(number, body, _find_references(body, number, numbers)))
    return claims


def _find_references(body: str, own_number: int, all_numbers: list[int]) -> tuple[int, ...]:
    """Expand every claim reference in ``body`` into a sorted tuple of claim numbers."""
    found: set[int] = set()
    for reference in CLAIM_REF.finditer(body):
        for first, last, single in RANGE.findall(reference.group(1)):
            if single:
                found.add(int(single))
            else:
                found.update(range(int(first), int(last) + 1))
    if ALL_EARLIER.search(body):
        found.update(n for n in all_numbers if n < own_number)
    return tuple(sorted(found))
