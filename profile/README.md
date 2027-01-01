# Contact OS

Contact OS is the communications layer of the [Caldrion](https://ventures.caldrion.com) studio: one contact centre, Moraph Omnichannel, where AI agents and people answer the calls, texts, email, website chat, forms and social messages of the studio's companies, so no one who gets in touch goes unanswered.

Caldrion Ventures combines venture capital with a hands-on studio that identifies opportunities, validates concepts and incubates businesses through launch and growth. Contact OS is shared infrastructure for those businesses.

**Links:** [Website](https://ventures.caldrion.com)

## What we build

| Product | What it does | Repository | Live |
|---|---|---|---|
| Moraph Omnichannel (formerly Telephony OS, then Moraph Contact) | The contact centre for the studio's brands on one Cloudflare Worker: AI phone receptionists (Twilio ConversationRelay, ElevenLabs voices, Claude), texts, email, website chat, web forms, social, post, reputation and PR, one inbox for the people who work it, a REST API and an MCP server for Claude. | [contact-os/telephony-mcp](https://github.com/contact-os/telephony-mcp) (private) | Dashboard, API and MCP server on [omnichannel.moraph.com](https://omnichannel.moraph.com) |
| Email OS (retired) | The earlier email agents for the studio's domains. Omnichannel now takes that mail; the Worker has no web address and is kept only for the mail it stored. | [contact-os/email-os](https://github.com/contact-os/email-os) (private) | None |

Omnichannel logs calls and conversations to the studio CRM (`caldrion-com/crm`).

## How we work

- **Issue forms.** Every repository uses the org's default templates: Bug, Feature, Work item, Decision needed, Epic and Initiative. New feature requests arrive labelled `needs-triage`.
- **Issue hierarchy.** Work is organised as **Initiative** (a portfolio-level outcome, a quarter or more) > **Epic** (a shippable body of work) > **Feature / Task / Bug**, linked with sub-issues. Blocking relationships are recorded as issue dependencies.
- **Labels.** Labels describe state and area, not type: `needs-triage`, `needs-info`, `blocked`, `security`, `documentation`, `dependencies`, plus `platform:*` (worker, mcp, web) and `area:*` labels per repository.
- **Project board.** One GitHub Project, "Caldrion · Contact OS", covers every contact-os repository, with Status (Backlog, Ready, In progress, In review, Done), Priority (P0–P3), Size (XS–XL) and two-week iterations.
- **Pull requests.** PRs use the default template and reference their issue with `Closes #<n>`, so merging closes the issue and moves it to Done.

## Contact

Send a message through the contact form at [www.caldrion.com/contact](https://www.caldrion.com/contact); our [support page](https://github.com/contact-os/.github/blob/main/SUPPORT.md) says what to include. Please report security issues privately rather than in a public issue; see our [security policy](https://github.com/contact-os/.github/blob/main/SECURITY.md).

<sub>© Caldrion LLC. All rights reserved.</sub>
