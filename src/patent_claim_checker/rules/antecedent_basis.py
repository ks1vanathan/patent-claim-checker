"""Flags terms such as "the valve" that appear before "a valve" is introduced.

How it works
------------
1. Each claim is cut into short phrases at small words, punctuation and common verbs.
2. A phrase that follows "the" or "said" is a reference. Any other phrase counts as an
   introduction, because plurals and materials need no article ("comprising water").
3. A reference passes if its words match an earlier introduction in the same claim, or
   an introduction in the claims it depends on.
4. If a claim can depend on several claims, the term must be introduced on every route.

This uses word lists, not a grammar model, so it makes mistakes in both directions. The
lists live in ``word_lists.py`` and are meant to be extended.
"""

import re
from dataclasses import dataclass

from patent_claim_checker.models import Claim, Issue
from patent_claim_checker.rules import word_lists as words

NAME = "antecedent-basis"

REFERENCE_SIGN = re.compile(r"\(\s*\d+[a-z']*(?:\s*[,;\-\u2013]\s*\d+[a-z']*)*\s*\)", re.IGNORECASE)
# A word (hyphens allowed), or any other visible character, which always ends a phrase.
TOKEN = re.compile(r"[^\W\d_]\w*(?:-\w+)*|\S")
# "the at least one valve", "the plurality of valves": skip to the noun.
QUANTIFIER = re.compile(
    r"\s+(?:at\s+least\s+\w+|one\s+or\s+more|(?:plurality|pair|set|number)\s+of"
    r"|two|three|four|five|six|said|respective|same)\b(?=\s+\w)",
    re.IGNORECASE,
)


@dataclass(frozen=True)
class Phrase:
    """A run of words that is probably a noun phrase."""

    terms: tuple[str, ...]  # lower case, singular
    shown: str  # as written, for messages
    is_reference: bool  # True after "the" or "said"
    before_of: bool  # True if the next word is "of"


def check_antecedent_basis(claims: list[Claim]) -> list[Issue]:
    """Report each reference that has no introduction, once per claim."""
    phrases = {claim.number: find_phrases(claim.text) for claim in reversed(claims)}
    known = {number: _introductions(found) for number, found in phrases.items()}
    # Bad references are reported by the claim-reference rule, so ignore them here.
    parents = {
        c.number: [n for n in c.refers_to if n in phrases and n < c.number]
        for c in reversed(claims)
    }

    cache: dict[tuple[tuple[str, ...], int], bool] = {}

    def introduced_in(terms: tuple[str, ...], number: int) -> bool:
        """True if ``terms`` is introduced in this claim or on every route above it."""
        key = (terms, number)
        if key not in cache:
            above = parents[number]
            cache[key] = _matches(terms, known[number]) or (
                bool(above) and all(introduced_in(terms, n) for n in above)
            )
        return cache[key]

    refers_nowhere_valid = {c.number for c in claims if c.refers_to and not parents[c.number]}

    issues = []
    for number in sorted(phrases):
        if number in refers_nowhere_valid:
            continue  # nothing to compare against until the claim reference is fixed
        so_far: list[tuple[str, ...]] = []
        for phrase in phrases[number]:
            if not phrase.is_reference:
                so_far.append(phrase.terms)
                continue
            if _needs_no_introduction(phrase) or _matches(phrase.terms, so_far):
                continue
            missing = [n for n in parents[number] if not introduced_in(phrase.terms, n)]
            if parents[number] and not missing:
                continue
            some_routes_work = len(missing) < len(parents[number])
            message = _message(phrase, known[number], missing if some_routes_work else [])
            issues.append(Issue(number, NAME, message))
            # Report a missing term once, not again in every dependent claim.
            so_far.append(phrase.terms)
            known[number].append(phrase.terms)
    return issues


def find_phrases(text: str) -> list[Phrase]:
    """Cut claim text into phrases and mark which ones follow "the" or "said"."""
    text = REFERENCE_SIGN.sub(" ", text)
    phrases: list[Phrase] = []
    current: list[str] = []
    is_reference = False
    position = 0

    def close(next_word: str = "") -> None:
        nonlocal is_reference
        if current:
            terms = tuple(singular(word.lower()) for word in current)
            phrases.append(Phrase(terms, " ".join(current), is_reference, next_word == "of"))
            current.clear()
        is_reference = False

    while match := TOKEN.search(text, position):
        position = match.end()
        token = match.group()
        word = token.lower()
        if word in ("the", "said"):
            close()
            is_reference = True
            if quantifier := QUANTIFIER.match(text, position):
                position = quantifier.end()
        elif not token[0].isalpha() or word in words.BOUNDARY:
            close(word)
        elif _ends_phrase(word) and not _only_describing(current):
            close()
        elif word.endswith("ly") and word not in words.NOUNS_LIKE_VERBS:
            continue  # "a substantially flat plate" is the same thing as "the flat plate"
        else:
            current.append(token)
    close()
    return phrases


def singular(word: str) -> str:
    """Rough singular form, so that "valves" matches "valve"."""
    if len(word) <= 3 or word.endswith(("ss", "us", "is")):
        return word
    if word.endswith("ies"):
        return word[:-3] + "y"
    if word.endswith(("xes", "ches", "shes", "sses")):
        return word[:-2]
    return word[:-1] if word.endswith("s") else word


def _ends_phrase(word: str) -> bool:
    """True for words such as "mounted", "driving" or "movable" when they follow a noun."""
    endings = ("ed", "ing", "ly", "able", "ible")
    return word.endswith(endings) and word not in words.NOUNS_LIKE_VERBS


def _only_describing(current: list[str]) -> bool:
    """True if no noun has been seen yet, as in "the second [mixing] chamber"."""
    return all(word.lower() in words.DESCRIBING for word in current)


def _introductions(phrases: list[Phrase]) -> list[tuple[str, ...]]:
    return [phrase.terms for phrase in phrases if not phrase.is_reference]


def _matches(reference: tuple[str, ...], introductions: list[tuple[str, ...]]) -> bool:
    """True if an introduction has the same last word and contains the other words in order.

    "the valve" matches "a pressure relief valve", but not "a valve seat".
    """
    for introduction in introductions:
        if introduction[-1] == reference[-1]:
            remaining = iter(introduction)
            if all(term in remaining for term in reference):
                return True
    return False


def _needs_no_introduction(phrase: Phrase) -> bool:
    last = phrase.terms[-1]
    return (
        last in words.NO_INTRODUCTION
        or _only_describing(list(phrase.terms))
        or (phrase.before_of and last in words.BUILT_IN_FEATURES)
    )


def _message(phrase: Phrase, own_terms: list[tuple[str, ...]], missing: list[int]) -> str:
    quoted = f'"the {phrase.shown}"'
    if missing:
        numbers = ", ".join(str(n) for n in missing)
        return f"{quoted} is not introduced when this claim depends on claim {numbers}"
    if _matches(phrase.terms, own_terms):
        return f"{quoted} is used before it is introduced"
    return f"{quoted} has not been introduced"
