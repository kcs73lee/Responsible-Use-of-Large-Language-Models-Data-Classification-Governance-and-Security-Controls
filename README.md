# Responsible Use of Large Language Models (LLM): Data Security and Governance

A guide to using LLMs responsibly.

**Read the guide online: https://kcs73lee.github.io/Responsible-Use-of-Large-Language-Models-Data-Classification-Governance-and-Security-Controls/**

The published site is the HTML book built from the chapters in `docs/`. It has a contents panel, search, light and dark themes and adjustable text size.

## Project summary
This project explains what happens to your data when you use a Large Language Model (LLM) and how to use one responsibly. It has eight short chapters: an introduction on why this matters, how to classify your data, governance, security controls, examples, limitations, reference sheets, and further reading. It is written for people who are new to using LLMs, and also for everyday users, managers, privacy and security leads, and developers who build tools on models. The chapters are markdown files, and a small script turns them into a bookdown-style website, published on GitHub Pages.

## Motivation
The purpose of this guide is to help people follow best practices and keep data secure when they use LLMs for work. Sending a prompt is a data transfer to another company, and the rules that apply (contracts, retention, training use, regulation) are rarely clear to the person typing. Many organizations now allow LLMs without simple written rules, so mistakes such as pasted secrets, personal data in consumer apps and unchecked answers happen quietly. Health, finance and legal teams carry the highest duty of care. A short, honest guide that people will actually read closes part of that gap.

## Goals
- Explain why responsible LLM use matters and what happens to a prompt after it is sent.
- Provide a four-level data classification and a table of where each level may go.
- Provide governance a team can adopt: roles, policy rules, a vendor checklist, a use-case approval page and incident steps.
- Describe security controls, including prompt injection and agent permissions, without overstating what they achieve.
- Show practices to avoid and better alternatives through examples, and state plainly what the guide and its controls cannot do.
- Summarize the key points on reference sheets for users, managers, leads and developers.
- Stay short and use plain language so beginners can follow it, while remaining useful to security staff. Teach what to ask vendors rather than state facts that will go stale.

## Impact
A team can read the guide in about 25 minutes, adopt the seven policy rules and four data levels within a day, and use the vendor checklist before approving a tool. This lowers the chance of the most common mistakes. It does not remove risk: real protection also needs approved contracts, access control, technical controls and trained people.

## Tools and methods
What the project is made of:
- **Markdown** for the content: one file per chapter in `docs/`.
- **Python 3.12** (standard library only, no packages to install) in `tools/build_book.py`: converts the markdown into linked HTML pages in `book/`, builds the sidebar, numbered sections, previous and next links and the search index, and runs the checks.
- **HTML** for the pages: static files, with no server or database.
- **CSS** (`tools/assets/style.css`) for the layout, the light and dark themes, adjustable text size and the print style.
- **JavaScript** (`tools/assets/book.js`, no libraries) for the theme and text-size buttons, the contents panel and the offline search.
- **Git and GitHub** for version control and hosting.

How it is built and checked:
- The build has a `--check` mode that confirms every internal link and anchor resolves, ids are unique, tags are balanced and no em dashes slipped in. It also runs accessibility checks: it computes the contrast ratio of every text, link, button, focus and level-tag color pair in both themes against the WCAG AA minimums (4.5 to 1 for text, 3 to 1 for interface parts), and checks page structure (language, one title and one main heading, a skip link, labelled navigation landmarks, named buttons and links, table headers, no skipped heading levels).
- Designed for WCAG 2.2 level A and AA: text sizes use rem so they follow the browser setting and the A- and A+ buttons; keyboard-only use works, with a skip link, visible focus rings, scrollable tables that can be focused, and a contents panel that cannot be tabbed into while hidden; there are no single-key shortcuts; search results are announced to screen readers; motion is reduced when the system asks for it; and level tags carry their word, so color is never the only signal.
- The light or dark choice and text size travel inside the page links (for example `?theme=dark`), so every chapter opens the way you left it, even when the browser blocks storage for local files.
- Frameworks referenced for orientation only: OWASP Top 10 for LLM Applications, NIST AI Risk Management Framework, ISO/IEC 42001 and ISO/IEC 27001.
- Authorship: drafted with assistance from Claude (Anthropic), then reviewed and edited by the author, who is responsible for the content.

## Limitations
- Not legal advice. The regulation table is orientation only.
- Vendor terms were not looked up. The guide makes no claim about any specific provider's retention or training behavior.
- The real-world patterns described in chapter 1 come from general public reporting and were not re-checked against primary sources.
- Examples are illustrative.
- The book pages were checked in one browser (Mozilla Firefox, headless): screenshots, a scripted search test, a theme-persistence test, a keyboard focus test and a 320 pixel wide reflow test. Other browsers, mobile devices and screen readers were not tested. These checks were run on local files; the published GitHub Pages site has not been checked yet.
- Text prompts only. Images, audio, files and screen sharing are not covered.

## Potential future work
1. Have two or three real readers (one non-technical, one security lead) read it and mark what is unclear, then revise.
2. Look up current vendor terms for the providers you actually use and add them as a dated appendix, with sources.
3. Re-check the public cases mentioned in chapter 1 against primary sources and cite them.

## License
The guide text (`docs/` and the text of the generated `book/` pages) is licensed under [CC BY 4.0](LICENSE-CONTENT.txt): you may share and adapt it with credit. The code (`tools/`) is licensed under the [MIT License](LICENSE).
