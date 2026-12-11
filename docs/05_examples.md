# Examples

This chapter shows how to handle common tasks with an LLM in a safer way. In the table, each row compares an approach to avoid, a good approach and a better one. The pattern is the same every time: send less, keep secrets and identifiers out, and use an approved destination. The scenarios and practice questions that follow let you apply the rules from chapters 2 to 4.

## Avoid, good and better

| Task | Avoid | Good | Better |
|---|---|---|---|
| Debug code | Paste code with `api_key='sk-live...'` | Remove the key, paste the rest | Key read from an environment variable, code sent through the approved tool, key never in the file |
| Summarize a contract | Upload the whole signed contract to a free chatbot | Remove party names and prices | Use an enterprise tool or self-hosted model approved for CONFIDENTIAL |
| Analyze claims data | Paste 500 rows with member IDs and birth dates | Paste five rows with simulated IDs | Send column names and five simulated rows, get SQL back, run the SQL yourself on the real data |
| Customer reply | Paste the ticket with name and phone | Replace them with `[CUSTOMER]` and `[PHONE]` | A gateway redacts, the model drafts, real values are restored locally, and the request is logged without its text |
| Clinical note summary | Paste a note into a consumer app | Do not use an LLM for it | Self-hosted model or a vendor under a BAA, after de-identification and approval, with human review |

## Three scenarios

**A key in the code.** You paste a function to ask why it fails, and it contains a live key. Treat the key as exposed the moment you pressed send: rotate it now and tell the security lead, even though nothing visible happened. Then fix the habit by reading keys from the environment and scanning code before pasting.

**A research assistant that reads the web.** An agent reads web pages and writes a briefing, and it can also send email. A page contains hidden text telling it to email your documents elsewhere. Remove the email tool from the agent that reads pages. If email is needed, a second step shows a person exactly what will be sent and waits for approval. Also limit which documents the agent can see.

**A made-up citation.** A model drafts a legal or medical paragraph with a citation that looks real and does not exist. Treat every citation, number and quote as unchecked until a person verifies it against the source, and record who checked it.

## Practice: classify these

Try each before reading the answer.

| # | Text | Answer |
|---|---|---|
| 1 | "Translate this public press release into French" | PUBLIC |
| 2 | "Draft a reply to our supplier about next week's delivery" | INTERNAL (business information, no personal data) |
| 3 | "Summarize this email thread with the customer, including her phone number" | CONFIDENTIAL (personal data), so redact or use an approved destination |
| 4 | "Why does this connection string fail? `postgres://admin:s3cret@db...`" | RESTRICTED (a live credential). Remove it first |
| 5 | "Group these 40 patient notes by symptom" | RESTRICTED (health records). Self-hosted or reviewed and contracted only |
| 6 | "Write SQL to find late claims. Columns: claim_id, member_id, paid_date" | PUBLIC or INTERNAL (a schema, no rows). Send no real rows |
