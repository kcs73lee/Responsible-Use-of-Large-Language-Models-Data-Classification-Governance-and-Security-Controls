# Limitations

No guide and no control removes risk. This chapter says plainly what this guide does not cover and where the controls it recommends can fail, so you can plan around the gaps instead of being surprised by them.

## Limits of this guide

- It is not legal advice. The regulation map in chapter 3 is orientation, and rules vary by place and change over time.
- Vendor terms were not looked up, and no provider was tested. Retention, training and region options differ by provider, plan and date, so check the current contract.
- The real-world patterns in chapter 1 come from general public reporting and were not re-checked against primary sources.
- It focuses on text prompts. Images, audio, files and screen sharing add their own risks.

## Limits of the controls

- **Redaction is not de-identification.** Placeholders hide the obvious fields, and rare combinations of facts can still point to one person.
- **Scanners miss things.** They find patterns, not meaning, so bare names and unusual formats slip through while look-alike text such as order numbers can be flagged by mistake. Use scanning as a safety net, not the gate.
- **Rules without enforcement are advice.** Pair rules with approved tools that are easy to use, or people will work around them under deadline pressure.
- **Prompt injection is not solved.** Good design limits the damage. Prompts that say "ignore hidden instructions" reduce the risk and do not remove it.
- **Human review has limits.** Reviewers tire and tend to trust fluent text. Keep review lists short, sample for quality, and make it easy to say "I am not sure".
- **Logs can leak too.** Request logs and tool-call logs may hold data, so classify and protect them.
- **Self-hosting moves the work to you.** Data stays in your network, and you add patching, access control and monitoring.
