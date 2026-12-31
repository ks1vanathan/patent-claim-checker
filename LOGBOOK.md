# Logbook

## 0.1.0 (31 December 2026)

**Aim:** read a plain text claim set and find terms used without an introduction.

**Done**
- Parser for numbered claims and references such as "claims 1 to 3" and "any preceding claim".
- Checks for claim references and antecedent basis.

**Decisions**
- Word lists instead of a language model or grammar library. Results are repeatable, there is
  nothing extra to install, and drafts stay on the user's computer.
- A term must be introduced on every route when a claim depends on several others.
- A missing term is reported once, not again in each dependent claim.

**Known limits**
- Tested on made-up claims only.
- Verbs missing from the word lists can be read as part of a noun.
- "The pump's outlet" is not checked.

**Next:** run it on published EP and GB claims, record the wrong results and add them as tests.
