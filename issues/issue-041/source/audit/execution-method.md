# Audit protocol and execution disclosure: Issue 41

Prepared December 12, 2026 (PT).

## Protocol (v2 Playbook)

- **Independent auditor:** `openai/gpt-6.2-sol` (reasoning effort `low`, `max_tokens: 12000`, `provider.allow_fallbacks: false`, no tools).
- **Non-self-auditing rule:** Because Gemini acted as the primary editorial partner on Issue 41, Gemini did not serve as a Stage C critic.
- **Isolation:** Each Stage C call saw only one frozen essay (never the other essay, never the author's raw notes, never alternative drafts).
- **Ethical Floor rule:** `FLOOR` = a fabricated event, quote, or number presented as fact; an unfair/defamatory claim about a named person; or unsafe medical/physiological advice. `FLOOR` items are fixed before publication; `ARGUMENT`, `SCOPE`, and `HYGIENE` critiques are published in the audit record without churning essay prose.

## Runs executed

| Leg | Essay | Model | Status | Cost (USD) |
|---|---|---|---|---:|
| Official author leg | Author freeze (`be786db8...`) | `openai/gpt-6.2-sol` (`low`) | `stop`, 1 HYGIENE + 6 ARGUMENT + 2 SCOPE / 0 FLOOR | 0.016451 |
| Official machine leg | Machine freeze (`6498eb53...`) | `openai/gpt-6.2-sol` (`low`) | `stop`, 5 ARGUMENT / 0 FLOOR | 0.0118535 |

**Total Stage C audit API cost:** `$0.0283045` across two official single-pass runs.
