"""Data passed between the parser, the rules and the command line."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Claim:
    """One numbered claim.

    ``refers_to`` holds every claim number this claim points at, in order. It may
    include numbers that do not exist, so that a rule can report them.
    """

    number: int
    text: str
    refers_to: tuple[int, ...] = ()


@dataclass(frozen=True)
class Issue:
    """One possible error found by a rule."""

    claim: int
    rule: str
    message: str
