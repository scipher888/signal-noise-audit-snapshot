# Audit protocol and execution disclosure: Issue 40

Prepared December 5, 2026 (PT).

## Protocol (v2 Playbook)

- **Independent auditor:** `openai/gpt-6.2-sol` (reasoning effort `low`, `max_tokens: 12000`, `provider.allow_fallbacks: false`, no tools).
- **Non-self-auditing rule:** Because Gemini acted as the primary editorial partner on Issue 40, Gemini did not serve as a Stage C critic.
- **Isolation:** Each Stage C call saw only one frozen essay (never the other essay, never the author's brain dump, never alternative drafts).
- **Ethical Floor rule:** `FLOOR` = a fabricated event, quote, or number presented as fact; an unfair/defamatory claim about a named person; or unsafe medical/physiological advice. `FLOOR` items are fixed before publication; `ARGUMENT`, `SCOPE`, and `HYGIENE` critiques are published in the audit record without churning essay prose.

## Runs executed

| Leg | Essay | Model | Status | Cost (USD) |
|---|---|---|---|---:|
| Pre-fix author leg (superseded) | Author freeze v1 (had *"Three weeks later"*) | `openai/gpt-6.2-sol` (`low`) | `stop`, 5 ARGUMENT / 0 FLOOR | 0.009906 |
| Official machine leg | Machine freeze `v1.0` | `openai/gpt-6.2-sol` (`low`) | `stop`, 3 ARGUMENT + 1 SCOPE / 0 FLOOR | 0.0101985 |
| Official author leg (final) | Author freeze (post-Option-A *"Before long,"*) | `openai/gpt-6.2-sol` (`low`) | `stop`, 4 ARGUMENT / 0 FLOOR | 0.009586 |

**Total Stage C audit API cost:** `$0.0296905` (`$0.0197845` for the two official final-freeze legs plus `$0.009906` for the superseded pre-fix leg).
