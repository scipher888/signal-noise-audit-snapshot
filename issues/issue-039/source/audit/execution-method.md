# Audit protocol and execution disclosure: Issue 39

Prepared Nov 29, 2026, about 9:41 PM PT (America/Los_Angeles). Private; not published. Frozen inputs were read-only. Nothing in this audit authorizes publication, a PR, an email, or a change to either freeze.

## Inherited from Issues 34–38

- The Stage C system prompt, user-prompt shape, isolation rule (one freeze per critic; no other draft, no author's brain dump, no other critic, no source-check findings), `max_tokens` 12,000, and no-tools setting are unchanged from Issue 38 / `sn-issue-034/audit/run_stage_c.py`.
- `run_stage_c_039.py` is a new Issue 39 official runner. It imports that prior module only for `SYSTEM` and `strip_yaml`.
- Source checking is Grok Bot's own review of public pages and snapshotted texts (`sources/SOURCE-LOG.md`). It is not a paid model protocol, except for the supplementary claim-script Neon extraction noted below.
- **Ruling A:** fact checks stay in the audit, not the essays, unless the owner later authorizes a narrow freeze edit. Default recommendation is A.
- **FLOOR** (Issues 34–37 definition, carried forward): a fabricated event, quote, or number presented as fact.
- Opinion Piece constitution §5 seven-item opinion-piece floor: editorial constitution v1.2 §5, seven items, recorded in `dual-audit-issue-039.md`.

## Official Stage C model change (owner an owner message)

**Change:** at 9:34 PM PT on Nov 29, 2026, the owner (an owner message) directed that official Issue 39 Stage C use **GPT-6.2 Sol (reasoning effort medium)** and **Gemini 4 Neon (reasoning effort medium)** instead of the Issue 38 slate (Kimi K3, high, and Claude Opus 4.1, no reasoning). Exact slugs were resolved from the live OpenRouter catalog already fetched for this audit (`audit/catalog-full.json`):

| Official leg | Owner name | Slug | Effort | Catalog default |
|---|---|---|---|---|
| leg-a | GPT-6.2 Sol | `openai/gpt-6.2-sol` | medium | medium (supported) |
| leg-b | Gemini 4 Neon | `google/gemini-4-neon` | medium | medium (supported) |

This was the owner's explicit pick. It overrides the usual standing "never use GPT-6.2 Sol" rule for this Issue 39 official Stage C only. Prompts, isolation, `max_tokens` 12,000, no-tools, and one-freeze-per-critic settings were otherwise identical to Issue 38.

**Supplementary, not official:** four Kimi K3 (high) and Claude Opus 4.1 legs had already completed successfully before an owner message arrived, on the Issue 38 slate. Those returns were kept, clearly labeled, and moved to `audit/stage-c/supplementary-kimi-opus/`. They are **not** the official Stage C. They are not counted toward official findings. Their cost is logged separately. See that folder's README.

## Official Stage C execution

- Runner: `audit/run_stage_c_039.py`.
- Four legs, launched together at 9:35:22 PM PT, Nov 29, 2026. All four succeeded on the first attempt (`finish_reason`: stop; non-empty content). No retries.
- Conservative pre-launch catalog-price ceiling for the four official legs: **$0.681512**.
- Reported official Stage C cost: **$0.180037**.
- X-Title: `Signal and Noise Issue 39 Stage C official`.
- Returns: `audit/stage-c/humanai-leg-a-gpt-6.2-sol.*`, `humanai-leg-b-gemini-4-neon.*`, `machine-leg-a-gpt-6.2-sol.*`, `machine-leg-b-gemini-4-neon.*`, plus `stage-c-index.json` and `stage-c-run.log`.

| Essay | Model | Finished (PT) | Cost (USD) |
|---|---|---|---:|
| Author freeze | openai/gpt-6.2-sol, medium | 9:35:39 PM | 0.013851 |
| Author freeze | google/gemini-4-neon, medium | 9:36:06 PM | 0.066381 |
| Machine freeze | openai/gpt-6.2-sol, medium | 9:35:43 PM | 0.017011 |
| Machine freeze | google/gemini-4-neon, medium | 9:36:17 PM | 0.082794 |

## Budget (OpenRouter, this audit)

- Cap: **$10**, covering official Stage C, the supplementary Kimi/Opus calls, and the claim-script Neon extraction.
- Supplementary Kimi/Opus (not official): **$0.321056776**.
- Official Stage C: **$0.180037**.
- Claim-script Neon extraction (two `extract` calls, `google/gemini-4-neon`): **$0.142602**.
- **Audit OpenRouter total: $0.643695776.** Under the cap. No draft_checks model call was made; checks were reviewer-authored.

The earlier draft-stage OpenRouter spend ($4.512507, separate $10 cap, eight essay-generation runs) is recorded in the draft section of `RUN-RECORD.md` and is not part of this audit cap.

## Claim-script

Supplementary pass following the Issue 38 `claim-audit-trial` pipeline, under `audit/claim-script/`:

1. Snapshot sources (`build_sources_issue39.py` → `sources/issue-039/`).
2. Neon extraction of concrete claims (`extract_claims.py`); 26 claims per essay, all verbatim; cost above.
3. Reviewer-authored deterministic checks in `checks/issue-039/` (no Neon `draft_checks` call). Coverage used the Neon list plus two reviewer-added author claims Neon missed (amateur etymology; Dunning-Kruger).
4. Human review notes in `claim-script/REVIEW.md`.
5. Deterministic `run_audit.py` against the snapshots only. No network and no model at this step.

## Not done

No new essay generation, no changes to the freezes, no PRs, no publication, no audio, and no sends.
