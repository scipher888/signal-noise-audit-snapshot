# Signal & Noise, Issue 39: dual source and floor audit

*Update after publication: the rulings were confirmed on November 29, 2026, and the essays are live. The status sentences in this document were written before that and are kept as written; they did not withdraw any finding.*

Prepared Nov 29, 2026, about 9:41 PM PT (America/Los_Angeles). Private; not published. Both freezes are unchanged. This is a record of objections and evidence, not a validation.

- Sources: [SOURCE-LOG.md](sources/SOURCE-LOG.md). Methods: [execution method](execution-method.md). Official critic returns: [stage-c-synthesis.md](stage-c-synthesis.md). Claim-script: the supplementary claim-script (author: 2 PASS / 10 NEEDS-HUMAN; machine: 9 PASS / 3 NEEDS-HUMAN; no FAIL).
- Default recommendation is Ruling A (findings stay in the audit; freezes untouched). See [RULINGS.md](../RULINGS.md).

**Freezes** (hashes verified before Stage C and again at write-up)

- Author/AI essay: `author/frozen/issue-039-author-FROZEN.md`, sha256 `c7e3c152f2fd2e6b86c05b533584b32f1b438ae835d92a94cbcbd047140d086c`, 7,277 bytes, **1,233 body words** (whitespace tokens; title and dek excluded). Title: *In Praise of the AI Dilettante*. Dek: *Welcome to the age of the dilettante.*
- Machine essay: `machine/frozen/issue-039-machine-FROZEN.md`, sha256 `841c6de38e4fd69cb505c01f8f6edb930d288860faecd45a00af45589b831345`, 7,028 bytes, **1,234 body words**. Byte-identical to Claude Fable 5.2's machine-only draft (`machine/read/01-claude-fable-5.2.md`). Title: *The Tutor Who Never Sighs.*

The official Stage C critics reviewed these exact hashes.

## Executive brief

**Blocking defects under the Issue 34–37 floor definition: none.** The floor means a fabricated event, quote, or number presented as fact. Neither freeze invents a study, a quotation, or a number. The machine essay's named studies exist and are characterized fairly, with two calibration/wording nits noted below. The author essay's first-person personal and product details were accepted by the owner as artistic license; they are listed here and are not treated as FLOOR.

Official Stage C (GPT-6.2 Sol medium and Gemini 4 Neon medium, per owner an owner message) raised substantial ARGUMENT and SCOPE objections, especially: the hoped-for sports briefing vs. the high-effort Daily State of AI example; personalization vs. common ground; and, on the machine essay, the leap from a carefully built physics tutor to "any subject, at any hour," plus a verification story that does not cover the flagship examples. Those objections belong in the audit. They are not FLOOR.

Recommended ruling: **A for both essays.**

## Known artistic license (author essay)

The owner accepted Muse Wonder's invented personal details as artistic license. The following first-person specifics, as they stand in the freeze, are logged as license and are not FLOOR. None of them makes a checkable claim about a named third party or a public event.

- The author has never watched a Los Angeles sports team play a full game — not the Dodgers, not the Lakers, not the Rams — and cannot sit through three hours of a game or follow trades, injuries, and standings.
- Colleagues talk about sports a lot; the author is tired of standing outside those pre-meeting conversations.
- The author is assembling an AI pipeline that will deliver a personalized Los Angeles sports briefing ("something I could not have built without AI"). The freeze presents this as work in progress, not as a completed public product already delivering daily fluency.
- The author built the Daily State of AI, a briefing pipeline to track papers, launches, arguments, and "framings not yet in the mainstream coverage."
- The author has been turning some of that material into funny short videos and memes; looking for the joke produces close reading.
- The author claims a personal improvement in spotting meaningful developments and distinguishing hype from substance "more often than I could before," and mentions "a dozen subjects that were previously closed to me."

If a later check showed one of these to be a claim about a third party or the world (for example, a named colleague, a public product metric, or a quoted source), it would be re-opened. None currently is.

The $9,000 griddle / food-truck owner scene in the machine essay is explicitly illustrative ("Picture a woman…") and is not a real-person fact claim.

## Opinion Piece constitution §5 seven-item opinion-piece floor (constitution v1.2 §5)

Recorded claim by claim. This audit does not authorize publication. Identification (item 5) is a packaging requirement and is deferred until any issue-level wrap.

### 1. Accuracy

- **Author:** no third-party study, quotation, or precise statistic is presented as fact. "Three hours," "60-second video," "minutes," "millions," and "a dozen subjects" are casual or forward-looking language, not reported measurements. **Pass**, with unquantified-scale items under item 3.
- **Machine:** Bloom (1984) is real and fairly paraphrased. Kestin et al. (2025) is a real Harvard physics RCT; "roughly twice as much" fairly rounds "over double"; "in less time" matches median 49 vs. assumed 60 minutes; engagement and motivation match the paper; "carefully built" matches "carefully designed." Bastani et al. is a real Penn-led high-school math experiment; +48% practice and −17% unaided exam for the ordinary chatbot are accurate. "Did no such damage" for the hint-only tutor is discussed under Calibration. **Pass**, with those nits.

### 2. Named-person fairness

- Bloom is a named historical researcher, characterized fairly. "Researchers at the University of Pennsylvania" and "a recent experiment at Harvard" are institutional attributions, accurate as far as they go (Bastani's field site in Turkey is omitted, not misstated). No living person is accused of misconduct. Author colleagues are unnamed. **Pass** for both.

### 3. Receipt or cut

Unquantified-frequency or existence claims flagged, not silently cut:

- Author: "has never been shorter"; "unprecedented scale"; "millions of people who know a little…"
- Machine: "nobody offers tutoring in your industry's revised reporting rules" (hyperbolic existence claim).

These lack receipts. They are rhetorical, not fabricated counts. Under recommended Ruling A they stay in the prose and in this audit. They would need support or a cut only if the owner later wants a strict pre-publication constitution §5 seven-item opinion-piece floor clean-up.

### 4. Calibration

- "Roughly twice as much" sits at or slightly under "over double." Fine.
- "Later research puts the advantage lower than Bloom did, but it remains large" matches VanLehn (2011) human-tutoring d = 0.79 vs. a believed ~2.0, still a large effect. Fine.
- **"Did no such damage"** is the live calibration nit: Bastani says negative effects were "largely mitigated," the unaided-exam result was "statistically indistinguishable from that of the control," and the negative effect was "essentially eradicated." The freeze's wording is a fair plain-language reading of the exam result, slightly punchier than "largely mitigated." Not a fabrication. Recommended A.
- **"The Harvard tutor was built on the same principle: guide the student one step at a time, and don't hand over the whole solution"** groups two carefully built tutors fairly at a high level, but Kestin's method also supplied the model with step-by-step answers so explanations would be accurate, while guiding students sequentially through problem parts. The "don't hand over the whole solution" clause is closer to Bastani's GPT Tutor. Wording nit. Recommended A.

### 5. Identification

Not assessed here. Opinion-Piece identification belongs on the subject line, archive listing, and on-page standfirst at packaging time.

### 6. Integrity

Both essays are coherent. The machine freeze is byte-identical to the Fable draft; the author freeze is a documented merge (see Attribution) plus owner edits, including the cut of the Society of Dilettanti paragraph and the "sneer / practice it honestly" sentences, and the change of Astra's "spoils" to "weakens." No unearned process claim is borrowed as if it were a study result. Body word counts (1,233 / 1,234) remain slightly over the 800–1,200 request; hygiene, already disclosed. **Pass**, with that hygiene note. Corrections, if any later, should extend the public record rather than silently rewrite it.

### 7. No empty hedging

Hedges that carry weight: "at least not primarily"; "It may make me something else"; "roughly twice as much"; "Later research puts the advantage lower… but it remains large"; "To be sure, the danger is real"; "provided you let it make you work." **Pass.**

## Top factual and calibration nits

None is FLOOR.

1. **Machine — "did no such damage."** See Calibration. Preferable audit gloss: the hint-only tutor's unaided-exam score was statistically indistinguishable from control; negative effects were largely mitigated.
2. **Machine — "same principle" as the Harvard tutor.** High-level grouping of two pedagogically constrained systems; tighter than Kestin's methods section if read as "hints, not solutions."
3. **Machine — "A good AI system approximates that tutor, for any subject, at any hour."** The cited evidence is a custom tutor for one undergraduate physics course, plus Bloom on human tutoring. Official Stage C (both critics): SCOPE. Overgeneralization, not a fake study.
4. **Machine — omitted pointers.** No paper titles, links, or N=194 / Turkey site details. Official Sol: HYGIENE. The claims that *are* made check out.
5. **Machine — "well-run interactive class."** Paraphrase of Kestin's in-class active-learning / best-practices control. Fair, not fabricated.
6. **Author — unquantified superlatives and forecasts.** "Never been shorter," "unprecedented scale," "millions." Receipt-or-cut hygiene.
7. **Author — "amateur in the original sense."** Fair paraphrase of Latin *amator* / "lover" and the non-professional sense. Not a verbatim citation.
8. **Author — Dunning-Kruger "now comes with citations."** Rhetorical use of the popular shorthand, not a measured finding.
9. **Author body length:** 1,233 words vs. an 800–1,200 request. Hygiene.

## Official Stage C (an owner message models)

See `stage-c-synthesis.md` for the full digest. Short version:

- **Author / Sol:** hoped-for sports result treated as established; realized example supports engagement-through-building more than cheap consumption; honesty ≠ reliability; personalization ≠ common ground; old middle discounted; "largest" impact is SCOPE.
- **Author / Neon:** sports talk is shared ritual, not an info problem; lived example undercuts the efficiency thesis; existing recaps already existed; "good dilettante" honesty is wishful; personalization may fragment common ground; mastery contrast is too tidy.
- **Machine / Sol:** evidence narrower than "any subject"; verification advice fails the griddle and "who objected" cases; embarrassment claim is too strong; enjoyment/learning causality over-read; effort-removal line too categorical; missing citations (HYGIENE).
- **Machine / Neon:** engineered-tutor evidence vs. self-regulation advice; verification safeguard fails flagship uses; sycophancy and lost social stakes ignored; "any subject" leap; novices' unknown unknowns; "begin there" overpromises a shortcut to expert engagement.

Supplementary Kimi/Opus returns are labeled and stored separately. They are not official Stage C.

## Claim-script results

Pipeline under `audit/claim-script/`, following Issue 38 `claim-audit-trial`. Neon extracted 26 verbatim claims per essay ($0.142602). Checks are reviewer-authored (no `draft_checks` model call) against snapshotted sources. Deterministic `run_audit.py`:

| artifact | PASS | FAIL | NEEDS-HUMAN | ERROR |
|---|---:|---:|---:|---:|
| author | 2 | 0 | 10 | 0 |
| machine | 9 | 0 | 3 | 0 |

**No FAIL, no ERROR.**

Author PASSes: "Today's models hallucinate" (supported as a general property); "amateur in the original sense" (fair etymology paraphrase; reviewer-added, because Neon missed that span). Author NEEDS-HUMAN items are artistic-license first-person details, unquantified scale, and argumentative contrasts.

Machine PASSes: Bloom margin and challenge; later-research hedge (VanLehn); Harvard "roughly twice as much… in less time"; engagement/motivation; systems saying false things with composure; Penn practice gains; Penn unaided-exam decline; "did no such damage" (PASS with the calibration note above). Machine NEEDS-HUMAN: "any subject, at any hour"; "same principle" wording; the explicitly imagined griddle example.

Full rows: `claim-script/out/issue-039/audit.md`.

## Attribution

How the frozen texts were made. This is process history, not a claim that any model "stands behind" the published opinion.

- **Muse Wonder:** base of the author essay.
- **GPT-6.2 Astra:** shorts-and-memes beat (and related tinkering/attention material) carried into the author freeze.
- **Gemini 4 Neon:** title *In Praise of the AI Dilettante* and the dek *Welcome to the age of the dilettante.*
- **Claude Fable 5.2:** the machine essay, byte-identical in the freeze. A Fable "Society of Dilettanti" paragraph was considered in an earlier redline and was **cut** from the frozen author text.
- **Owner edits:** among them, "ushering in the age of the dilettante — in the very best sense of the word"; "Rational people sometimes opted out" (past tense kept); "Here is the detail that weakens my efficiency pitch" (owner changed "spoils" to "weakens"); the "sneer at dilettantism / practice it honestly" sentences were cut.
- **Grok Bot / the editor:** merge work, isolation, freezes, this audit, and process running. Not a co-author of either opinion.

## Recommended rulings

**Author: A. Machine: A.** No FLOOR. No narrow B is offered. Word-count overage is already disclosed. This audit does not authorize publication, a PR, an email, or a change to either freeze.
