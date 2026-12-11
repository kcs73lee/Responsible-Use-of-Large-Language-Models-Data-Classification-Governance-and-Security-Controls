# Governance: rules, owners and evidence

Governance means three things: written rules, named owners, and evidence that the rules are followed. A small team can do this in a few pages.

## Who does what

| Role | Duty |
|---|---|
| Data owner | Labels data with a level (chapter 2) and approves what may go to which tool |
| Security lead | Reviews vendors, sets technical controls, handles incidents |
| Privacy or legal lead | Checks contracts, consent, regulations and data transfer rules |
| Tool owner | Runs one approved tool: access, settings, cost, logs |
| Every user | Follows the policy, reports mistakes quickly and without blame |

One person can hold several roles in a small group. What matters is that each duty has a name beside it.

## The seven policy rules

Copy these and edit them to fit your organization.

1. Only approved tools may be used with work data. A tool is approved per data level.
2. Personal accounts and consumer chat apps: PUBLIC data only.
3. No secrets (keys, passwords, tokens) in any prompt, ever. Use a secrets manager.
4. Personal and health data: minimum necessary, redacted or de-identified, approved destination only.
5. Every LLM-assisted decision about a person, money, health or safety has a human reviewer who can override it.
6. Requests through company systems are logged (who, when, where, data level, decision) without storing the prompt text.
7. Suspected leaks are reported within 24 hours.

## Vendor review checklist

Before approving any provider, ask in writing and keep the answers.

- [ ] Is customer data used to train models? Can that be switched off by contract, not just by a setting?
- [ ] How long are prompts and outputs retained, and who at the vendor can read them? Is zero or short retention available?
- [ ] Where is data processed and stored, and which sub-processors are used? Can we pin a region?
- [ ] Is there a signed data processing agreement? For US health data, a business associate agreement (BAA) where required.
- [ ] Which security attestations exist (for example SOC 2 Type II, ISO 27001)? Ask for the report, not just the logo.
- [ ] Is data encrypted in transit and at rest, with customer-managed keys available?
- [ ] Are single sign-on, role-based access and audit logs available to us?
- [ ] What is the breach notification time and process?
- [ ] How do we delete our data, how is deletion confirmed, and what happens if the vendor is acquired or ends service?

## Records to keep

| Record | Why |
|---|---|
| Approved tools list with data level per tool | Shows what is allowed |
| Vendor review answers and contracts | Shows due diligence |
| Request log (metadata only) | Shows the rules were followed |
| Incident log with fixes | Shows you learn from mistakes |
| Training record | Shows people were told the rules |
| Use-case register: purpose, data, owner, risk | Shows what the models are used for |

A request log should hold the time, user, destination, data level, decision (allowed, redacted, blocked), counts of what was found, and a short one-way hash of the prompt so a log line can be matched to a complaint. It should **not** hold the prompt itself. A log full of prompts is a second copy of everything people were trying to protect.

## Approving a new use case

Use one page per use case.

1. What is the task and who benefits?
2. What data goes in, at what level, and can we shrink it?
3. Which destination, and is it approved for that level?
4. What can go wrong (wrong answer, leak, injection), and how bad is it?
5. Who reviews outputs, and what is the fallback if the model is down or wrong?
6. Who is the owner, and when is the next review? Re-approve at least yearly.

**Worked example.** Use case: "Summarize patient feedback comments for the quality team."

- **Data:** free-text comments that may contain names and conditions. RESTRICTED.
- **Options:** a self-hosted model, or a vendor under a BAA after review. Consumer chat is not allowed.
- **Minimization:** strip names and contact details first, drop comments under five words, keep only the theme output.
- **Risk:** the summary invents a complaint. **Control:** a reviewer checks 20 comments against the summary each month.
- **Decision:** approved for self-hosted only, owner named, review in 12 months.

## Retention, training and culture

- Decide how long chat history, logs and cached outputs live. Shorter is safer, and outputs take the level of their inputs.
- Test deletion: get the vendor's confirmation in writing and check your own copies too.
- Rules fail when people do not know them or fear reporting. Brief every user with real examples, repeat it yearly, and make it easy to ask "is this allowed?". A team that reports a mistake in an hour is safer than one that hides it for a month.

## Regulation map

Orientation only. Ask counsel, because rules and enforcement change.

| Topic | Where it bites |
|---|---|
| Health data (US HIPAA) | A vendor handling patient data typically needs a BAA, and you need the minimum necessary |
| EU or UK personal data (GDPR) | Lawful basis, transfer rules, data subject rights, impact assessment for risky uses |
| California and other US state privacy laws | Notice, opt-out and deletion rights |
| Payment cards (PCI DSS) | Card numbers should not enter general tools |
| EU AI Act | Risk-based duties for some AI uses, depending on the use case |
| Contracts and NDAs | Customer or partner terms may forbid sharing with third-party processors |
