# Classify your data first

You cannot pick a safe destination until you know how sensitive the data is. Use a few levels and keep them simple, so people actually use them.

## The four levels

| Level | Meaning | Examples | May go to |
|---|---|---|---|
| PUBLIC | Already public or harmless | Published papers, public docs, generic questions | Any approved tool |
| INTERNAL | Not secret, but not for outsiders | Meeting notes without personal data, internal process docs | Vendor API with agreement, or better |
| CONFIDENTIAL | Harm if leaked, to the business or to people | Customer emails and phones, contracts, unreleased plans, source code | Enterprise agreement, private cloud or self-hosted; redact first elsewhere |
| RESTRICTED | Serious harm or a legal duty | Health records, government IDs, card numbers, passwords, keys, legal case files | Self-hosted, or a reviewed and contracted environment only; never a consumer app |

These are sensible defaults. Change them to match your own contracts and write the result down (chapter 3).

## A quick decision test

Ask in order and stop at the first yes.

1. Does it contain a password, key, token or private certificate? **RESTRICTED.** Never paste it anywhere except a secrets tool.
2. Does it identify a person together with health, money or a government ID? **RESTRICTED.**
3. Is it about a person at all (name, email, phone, address)? **CONFIDENTIAL.**
4. Is it business information not meant to be public? **INTERNAL or CONFIDENTIAL.**
5. Otherwise **PUBLIC.**

When two answers fit, take the stricter one. When you are unsure, assume the higher level and ask the data owner.

## Examples

| Text | Level | Why |
|---|---|---|
| "Explain gradient boosting" | PUBLIC | No data |
| "Notes from our team's sprint planning" | INTERNAL | Not personal, not public |
| "Reply to this.person@example.com about invoice 4471" | CONFIDENTIAL | Personal contact plus business detail |
| "Patient MRN A1234567, DOB 04/12/1980" | RESTRICTED | Health identifiers |
| "Fix this: `api_key='sk-...'`" | RESTRICTED | Live secret |

## Rules for mixed data

1. **The highest level wins.** One restricted item makes the whole prompt restricted.
2. **Outputs inherit the level of their inputs.** A summary of confidential notes is confidential, and models can echo input back.
3. **Combinations can rise in level.** A first name alone is harmless. A first name, a small town and a rare condition can identify one person.

The **data owner** sets the level for each kind of data, once, in writing, so users do not re-decide every time. A short table ("support tickets are CONFIDENTIAL, patient notes are RESTRICTED") removes most daily guesswork.

## Send less

After you classify, condense the data. The model only needs what the task needs.

- Replace identifiers with placeholders or random codes.
- Send a sample or a schema instead of the full table.
- Aggregate: counts and averages instead of rows.
- Cut dates to month or year when day-level detail is not needed.
- Remove free-text notes, which are where names and surprises hide.

Example: instead of 5,000 claim rows, send the column names and five simulated rows and ask for the SQL. You then run the SQL yourself on the real data.

**Removing names alone is not de-identification.** Rare combinations (small town, rare condition, age) can re-identify a person. For health data, follow your formal de-identification process, not a quick edit.

## Limits of automatic scanning

Software can scan text for patterns such as email addresses, phone numbers, card numbers and key formats. It is a useful safety net, with limits:

- **It finds patterns, not meaning.** "Maria Gonzalez, diabetes, lives on Elm Street" has no strong pattern, yet it is private health information. Names with no title or label are the hardest part.
- **Formats vary** by country and by how people write them, and look-alike text such as order numbers can be flagged by mistake.

The practical answer is to label whole datasets by their source ("patient data is always RESTRICTED") and use scanning as a second line of defense, never the only one.
