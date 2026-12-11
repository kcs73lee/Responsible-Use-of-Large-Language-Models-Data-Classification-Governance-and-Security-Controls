# Introduction: why responsible use of Large Language Models (LLM) matters

This chapter explains why using LLMs responsibly matters, what happens to your text when you send it to one, and the five rules that cover most of the risk. It also points each kind of reader to the chapters that matter most for their role.

## About this guide

Large Language Models (LLM) are now part of daily work. People use them to draft emails, explain code, summarize documents and answer questions. They are useful, and they are easy to use without thinking about where the words go.

This guide helps you use LLMs responsibly: getting their benefits while keeping control of your data, your decisions and your accountability. It is written for people who are new to using LLMs, and also for everyday users, team leads and managers, privacy and security leads, small business owners, clinicians, researchers and the developers who build tools on top of models. No technical background is needed.

It is general guidance, not legal advice. Vendor terms, laws and models change, so confirm anything important against your current contract and with your own advisers.

## Why it matters

- **A prompt is a data transfer.** The text you type goes to a company's servers. Depending on your plan and contract, the company may store it, review it or use it to improve its products. If you would not email the content to an outside company, do not paste it into an LLM until you have checked the terms.
- **Mistakes are hard to spot.** Pasting takes seconds and leaves no obvious trace. Without written rules, everyone guesses what is safe, and the guesses differ.
- **Confidently incorrect.** Models can invent facts, citations and numbers in confident prose. A person must check output that affects people.
- **Models can be steered.** A model cannot reliably tell your instructions from instructions hidden in a document or web page it reads. This is called prompt injection. When the model also has tools such as email, files or code, a tricked model can take real actions.
- **Duties follow the data.** Health, personal, payment and customer data carry legal and contract duties whatever tool you use. Trust is slow to rebuild once lost.

Public reporting describes the same patterns again and again: staff pasting source code or meeting notes into public chatbots, regulators questioning how personal data was handled, and professionals filing AI-written documents with citations that did not exist. This guide does not re-check specific cases, so look up primary sources before quoting one. The failures are ordinary, they come from convenience, and simple rules prevent most of them.

## What happens when you send a prompt

1. Your text leaves your device and travels to the provider's servers.
2. The model reads it and writes an answer.
3. The provider may keep the text for some time (logs, abuse checks, support, sometimes training), depending on your plan and contract.
4. Your own tools may keep copies too: chat history, browser extensions, app logs, screenshots, caches.

## Four ways to run a model

From least to most control:

| Option | Example | Where data goes | Main risk | Typical fit |
|---|---|---|---|---|
| Consumer chat app | Free or personal plan of any chatbot | Provider, often under consumer terms that may allow review or training | Leakage, no contract | Public information only |
| Vendor API with agreement | A model API under a business agreement | Provider, under a data processing agreement | Retention window, vendor breach | Internal, some confidential |
| Cloud-hosted under your account | Models served through your own cloud tenant | Your cloud account, region and access controls | Misconfiguration | Confidential, regulated with review |
| Self-hosted open-weight model | A model you download and run on your own hardware | Never leaves your network | Your team must patch, secure and monitor it | Restricted data |

Open-weight does not mean automatically safe. It means you hold the data, so you also hold all of the security work.

## Five rules that cover most of the risk

1. **Classify the data first** (chapter 2), then choose the destination.
2. **Send the minimum.** Remove names, IDs and anything the task does not need.
3. **Use approved, contracted tools.** No personal accounts for work data.
4. **Give models the least access they need.** Read-only, one folder, no send-email.
5. **A human reviews** anything that affects a person, money, health or safety.

## How to use this guide

| If you are... | Read |
|---|---|
| New to LLMs, or anyone who uses one at work | This chapter, then the reference sheets (chapter 7) |
| A manager or team lead | Chapters 2, 3 and 7 |
| A privacy, legal or security lead | Chapters 2, 3 and 4 |
| A developer building a tool or agent | Chapters 4, 5 and 6 |
| Working in health, finance or law | All chapters, and ask your compliance team before using any model with client or patient data |

## Key terms

| Term | Plain meaning |
|---|---|
| Prompt | The text you send to the model, including pasted files |
| Provider or vendor | The company that runs the model |
| API | A way for software, not a person, to send prompts to a model |
| Open-weight model | A model whose files you can download and run yourself |
| Retention | How long the provider or your tools keep your text |
| Training | Using stored text to improve a model. Whether this happens depends on plan and contract |
| Personal data | Information that identifies a person, such as a name with an email or ID. Health information that identifies a person is the most sensitive kind |
| De-identification | A formal process that removes the ability to link data back to a person. Deleting names alone is not enough |
| Redaction | Replacing sensitive parts of a text with placeholders before sending |
| Prompt injection | Hidden instructions in data that try to steer the model |
| Agent | A model that can use tools, such as search, files, email or code, to take actions |
| Human in the loop | A person who reviews and can override the model's output before it has an effect |
