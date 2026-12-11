# Reference sheets

This chapter repeats the key points of the earlier chapters and consolidates them in one place.

## Before you paste, ask four questions

1. **What level is this?** PUBLIC, INTERNAL, CONFIDENTIAL or RESTRICTED.
2. **Is this tool approved for that level?** If unsure, assume PUBLIC only.
3. **Can I send less?** Placeholders, simulated rows, aggregates, a schema.
4. **Who checks the answer?** Anything about a person, money, health or safety needs a human.

## Which destination

| Data | Consumer chat | Vendor API (agreement) | Enterprise or private cloud | Self-hosted |
|---|---|---|---|---|
| PUBLIC | Yes | Yes | Yes | Yes |
| INTERNAL | No | Yes | Yes | Yes |
| CONFIDENTIAL | No | Redact first | Yes | Yes |
| RESTRICTED | No | No | Only if reviewed | Yes |

## Never paste

- Passwords, API keys, tokens, private keys, connection strings
- Government IDs, card numbers, bank details
- Patient or member records with identifiers
- Unreleased financials, legal matters, customer lists
- Anything under an NDA that forbids third-party processors

## If you made a mistake

Stop, tell your security lead, and rotate any key you pasted.

## For managers

- Name a data owner for each kind of data and write the level down.
- Publish a list of approved tools and the level each may handle.
- Make it easy to ask "is this allowed?" and safe to report a mistake.
- Review each use case once a year.

## For privacy, legal and security leads

- Run the vendor checklist (chapter 3) in writing before approving a provider.
- Get retention, training and region commitments from the contract, not only from a setting.
- Keep metadata logs, not prompt text.
- Know the breach clock for each regulation that applies to you, and test deletion and the kill switch.

## For developers

- Route all model calls through one gateway, and deny unknown destinations by default.
- Log metadata, never prompt text.
- Give tools the least power, and have a person confirm risky actions.
- Treat model output as untrusted input.
- Test with simulated data, and write down what your detectors miss.

## The five rules

1. Classify first.
2. Send the minimum.
3. Use approved tools.
4. Least access.
5. A human reviews what matters.
