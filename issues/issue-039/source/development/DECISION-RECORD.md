# Decision record — Issue 39

Times are in America/Los_Angeles (PT), November 29, 2026. Later author turns that reached the editor as relayed instructions, rather than as a verbatim transcript, are marked described in the development record.

## 1. Request · about 7:46 PM

The author sent the usual issue request: a rough draft / brain dump, the usual 800–1,200-word editorial prompt, and a machine-only question. Typos in the brain dump were kept (“the word on demand”, “style,engaging”, “leaning”). The brain dump is entirely the author’s own text; no AI research text is mixed in.

The machine question, in the author’s own words, was: For the machine only essay, let’s use the following question: “Can AI actually make learning and keeping up with complicated, boring subjects fun? If so, how?”

## 2. Isolated runs · 7:52–8:04 PM

Four author-assist models and four machine-only models, one message each, streaming, no tools, provider fallbacks off. Claude Fable 5.2 used max_tokens 48,000; the others used 32,000. Gemini 4 Neon ran at reasoning xhigh; the others at max. No retries were needed. Machine runs did not see the author’s brain dump or editorial prompt. Author-assist runs did not see the machine question. Draft-stage API-reported cost: $4.512507.

## 3. Selection · about 9:12 PM (described, not verbatim)

The author chose Muse Wonder as the author-essay base, borrowed Gemini 4 Neon’s title and dek, asked to keep Muse’s invented personal details as artistic license, and asked for a redline that folded in Astra’s shorts-and-memes beat and, at that stage, a Fable Society of Dilettanti paragraph, with specified wording edits.

## 4. Redline and freeze approval · about 9:31 PM (described, not verbatim)

A merged redline was prepared. The author approved the freezes and said to proceed with the audit. The frozen author essay is the Muse base plus the Astra shorts-and-memes beat, Neon’s title and dek, and the author’s edits. A Fable Dilettanti paragraph that had been considered in the redline was cut from the freeze. The machine essay is Claude Fable 5.2, unchanged.

- Author freeze sha256 `c7e3c152f2fd2e6b86c05b533584b32f1b438ae835d92a94cbcbd047140d086c`, 1,233 words of body.
- Machine freeze sha256 `841c6de38e4fd69cb505c01f8f6edb930d288860faecd45a00af45589b831345`, 1,234 words of body, byte-identical to the Fable output.

## 5. Official Stage C models · about 9:34 PM (described, not verbatim)

The owner directed that official Stage C use GPT-6.2 Sol (reasoning effort medium) and Gemini 4 Neon (reasoning effort medium), instead of the prior-issue slate (Kimi K3 and Claude Opus 4.1). That explicit pick is the official critique for this issue. Prompts, isolation, max_tokens 12,000, and the no-tools setting stayed as in the prior issue.

Kimi K3 and Claude Opus 4.1 had already returned. Those four legs are kept in this record as supplementary only and are not official Stage C.

## 6. Official Stage C and source checks · about 9:35–9:41 PM

Official Stage C: four calls, one freeze per critic, all first-attempt successes, API-reported cost $0.180037. Grok Bot did the source checks. A supplementary claim-script extraction (Neon) cost $0.142602. No fabricated event, quote, or number was found. Recommended ruling: A for both essays.

## 7. Rulings · 9:54 PM

The owner gave Ruling A for both essays: both ship byte-identical to the frozen files, and every nit and Stage C critique goes on the audit pages only. There is no editor’s or correction note above either essay.

## 8. Cost

API-reported total for the issue, including the supplementary (not official) Stage C calls and the claim-script extraction: **$5.156202776**, made up of $4.512507 (drafts), $0.180037 (official Stage C), $0.321056776 (supplementary Stage C), and $0.142602 (claim-script extraction). The per-call ledger is [costs.json](../metadata/costs.json).
