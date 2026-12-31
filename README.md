# patent-claim-checker

Command line tool that checks draft UK and European patent claims for common errors.
It runs on your own computer and sends nothing over the internet.

**Status:** early version. It has been tested on made-up claims only.

## Install

Needs Python 3.10 or later.

```bash
pip install git+https://github.com/ks1vanathan/patent-claim-checker
```

## Use

Save the claims as a plain text file, with each claim starting like `1. A pump`.

```bash
patent-claim-checker check examples/pump.txt
```

```text
Claim 1: "the shaft" has not been introduced [antecedent-basis]
Claim 3: "the valve" is not introduced when this claim depends on claim 1 [antecedent-basis]
Claim 4: refers to claim 6, which does not exist [claim-reference]
Claims checked: 4. Possible errors: 3.
```

The exit code is 0 if nothing is found, 1 if there are possible errors and 2 if the file
cannot be checked.

## What it checks

| Check | What it reports |
|---|---|
| `antecedent-basis` | "the valve" used before "a valve" is introduced, including on only some of the claims it depends on |
| `claim-reference` | A claim that refers to itself, a later claim or a missing claim |

Planned: missing or repeated claim numbers, vague terms, inconsistent reference signs.

## Limits

This is a drafting aid, not legal advice. It uses word lists rather than a full grammar
model, so it will miss some errors and flag some correct claims. It reads English plain
text only.

## Contributing

Wrong results are the most useful thing to report. See [CONTRIBUTING.md](CONTRIBUTING.md).

## Use of AI

The first version of the code, tests and documentation was written with Claude, a
generative AI tool. Later changes are recorded in [LOGBOOK.md](LOGBOOK.md).
