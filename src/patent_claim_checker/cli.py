"""Command line entry point.

Exit codes: 0 = nothing found, 1 = possible errors found, 2 = could not run.
"""

import argparse
import sys
from pathlib import Path

from patent_claim_checker import __version__
from patent_claim_checker.parser import parse_claims
from patent_claim_checker.rules import run_rules


def main(argv: list[str] | None = None) -> int:
    """Run the tool and return its exit code."""
    parser = argparse.ArgumentParser(
        prog="patent-claim-checker", description="Check draft patent claims for common errors."
    )
    parser.add_argument("--version", action="version", version=__version__)
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="check a plain text file of claims")
    check.add_argument("file", type=Path, help="text file with numbered claims")
    args = parser.parse_args(argv)

    try:
        text = _read_text(args.file)
    except (OSError, UnicodeDecodeError) as error:
        print(f"Could not read {args.file} as a text file: {error}", file=sys.stderr)
        return 2

    claims = parse_claims(text)
    if not claims:
        print('No claims found. Each claim should start like "1. A pump".', file=sys.stderr)
        return 2

    issues = run_rules(claims)
    for issue in issues:
        print(f"Claim {issue.claim}: {issue.message} [{issue.rule}]")
    print(f"Claims checked: {len(claims)}. Possible errors: {len(issues)}.")
    return 1 if issues else 0


def _read_text(path: Path) -> str:
    """Read UTF-8, or the older Windows encoding that Word uses for plain text files."""
    try:
        return path.read_text(encoding="utf-8-sig")
    except UnicodeDecodeError:
        return path.read_text(encoding="cp1252")
