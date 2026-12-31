# Contributing

## Report a wrong result

Open an issue with the claim text, what the tool said and what it should have said.
Never post confidential or unpublished claims. Use a published patent or a made-up example.

## Set up

```bash
git clone https://github.com/ks1vanathan/patent-claim-checker
cd patent-claim-checker
pip install -e ".[dev]"
pytest
ruff check .
```

## Fix a word

Many wrong results come from a word missing from
`src/patent_claim_checker/rules/word_lists.py`. Add it, then add the claim that went wrong
to `tests/test_antecedent_basis.py`.

## Add a check

1. Create a file in `src/patent_claim_checker/rules/` with a function that takes a list of
   claims and returns a list of issues. `claim_references.py` is a short example.
2. Add the function to `RULES` in `rules/__init__.py`.
3. Add tests for claims that should pass and claims that should fail.
