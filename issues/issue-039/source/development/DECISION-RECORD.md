# Decision record — Issue 39

Times are in America/Los_Angeles (PT), November 29, 2026. Later author turns in the development record are quoted verbatim, typographic errors included.

## 1. Request · about 7:46 PM

The author sent the usual issue request: a rough draft / brain dump, the usual 800–1,200-word editorial prompt, and a machine-only question. Typos in the brain dump were kept (“the word on demand”, “style,engaging”, “leaning”). The brain dump is entirely the author’s own text; no AI research text is mixed in.

The machine question, in the author’s own words, was: For the machine only essay, let’s use the following question: “Can AI actually make learning and keeping up with complicated, boring subjects fun? If so, how?”

## 2. Isolated runs · 7:52–8:04 PM

Four author-assist models and four machine-only models, one message each, streaming, no tools, provider fallbacks off. Claude Fable 5.2 used max_tokens 48,000; the others used 32,000. Gemini 4 Neon ran at reasoning xhigh; the others at max. No retries were needed. Machine runs did not see the author’s brain dump or editorial prompt. Author-assist runs did not see the machine question. Draft-stage API-reported cost: $4.512507.

## 3. Follow-ups after the drafts

The author wrote, verbatim:

> Yes, let's include a claim-checking script.

> Can you provide a link to the human author/AI GPT and Neon essays here too?

> Oh, and the GPT human/author essay please.

> Sorry, meant the Claude fable human/AI essay (since you already linked GPT's)

## 4. Selection · about 9:12 PM

The author wrote, verbatim:

> Agree with Muse for the human/AI essay. Muses' inventions are close enough to reality I think we can leave them (artistic license). If it doesn't break anything, let's also include (from the borrowings you mentioned) - • Fables short take on 18th-century Society of Dilettanti • Astra's beat on making shorts and memes. Also, let's tweak the following: Borrow Title: In praise of the AI Dilettante. Change 'something I could not have built two years ago' to 'something I could not have built without AI'. Change 'Al is ushering in the age of the dilettante - and we should stop treating that word as an insult.' to something closer to: Al is ushering in the age of the dilettante - in the very best sense of this word. Change 'Rational people opted out.' to something closer to 'Rational people sometimes opt out.'

## 5. Redline and freeze · about 9:12–9:31 PM

A merged redline was prepared (1,339 words, 139 over the requested cap; the overage was reported rather than silently cut). The author then wrote, verbatim:

> Let’s cut Fable’s short take (excellent but ruins the flow). And change “But the answer is not to sneer at dilettantism. It is to practice it honestly. The good dilettante knows exactly what they are: an amateur in the original sense, someone motivated by love or curiosity rather than profession.” To “But the good dilettante knows exactly what they are: an amateur in the original sense, someone motivated by love or curiosity rather than profession.” and see where our word count is.

Both of those edits were applied (1,233 words, 33 over). The author wrote, verbatim:

> Let’s just change “spoils” to “weakens” in this part: “Here is the detail that spoils my efficiency pitch:” And lock it as-is despite being a little over the limit.

> Excellent. Please proceed.

The frozen author essay is the Muse base plus the Astra shorts-and-memes beat, Neon’s title and dek, and the author’s edits. A Fable Dilettanti paragraph that had been considered in the redline was cut from the freeze. The machine essay is Claude Fable 5.2, unchanged.

- Author freeze sha256 `c7e3c152f2fd2e6b86c05b533584b32f1b438ae835d92a94cbcbd047140d086c`, 1,233 words of body.
- Machine freeze sha256 `841c6de38e4fd69cb505c01f8f6edb930d288860faecd45a00af45589b831345`, 1,234 words of body, byte-identical to the Fable output.

## 6. Official Stage C models · about 9:34 PM

The author wrote, verbatim:

> Wait, can you verify these are the models still running out audits?

> Let’s use GPT 6.2 Sol (med) and Gemini Neon (med)  the audits…

> I should have updated you, but GPT 6.2 Sol can be excellent (with supervision) and auditing is one of its strong points….

That explicit pick (GPT-6.2 Sol and Gemini 4 Neon, each at reasoning medium) is the official critique for this issue. Prompts, isolation, max_tokens 12,000, and the no-tools setting stayed as in the prior issue.

Kimi K3 and Claude Opus 4.1 had already returned. Those four legs are kept in this record as supplementary only and are not official Stage C.

## 7. Official Stage C and source checks · about 9:35–9:41 PM

Official Stage C: four calls, one freeze per critic, all first-attempt successes, API-reported cost $0.180037. Grok Bot did the source checks. A supplementary claim-script extraction (Neon) cost $0.142602. No fabricated event, quote, or number was found. Recommended ruling: A for both essays.

## 8. Rulings · 9:54 PM

The author wrote, verbatim:

> Ruling A for both essays

Both essays ship byte-identical to the frozen files, and every nit and Stage C critique goes on the audit pages only. There is no editor’s or correction note above either essay.

## 9. Cost

API-reported total for the issue, including the supplementary (not official) Stage C calls and the claim-script extraction: **$5.156202776**, made up of $4.512507 (drafts), $0.180037 (official Stage C), $0.321056776 (supplementary Stage C), and $0.142602 (claim-script extraction). The per-call ledger is [costs.json](../metadata/costs.json).
