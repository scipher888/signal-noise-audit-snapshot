# Decision record — Issue 40

Times are in America/Los_Angeles (PT), December 4–5, 2026. Author turns are quoted verbatim, typographic errors included (operational/credential details omitted where noted).

## 1. Request · Dec 4, 9:51 PM

The author sent the Issue 40 seed: a raw brain dump (written without AI, typos kept) and the originating question for the machine essay:

> Question for the machine essay: “When someone is iterating on a complex AI workflow, what is the biggest practical limitation of building with an AI assistant compared to an experienced human collaborator?”

## 2. Isolated runs · Dec 4, 9:53 PM – 10:21 PM

- **Author-assist (4 models):** `Claude Fable 5.2`, `GPT-6.2 Astra`, `Gemini 4 Neon`, and `Muse Wonder` ran in parallel via OpenRouter (`provider.allow_fallbacks: false`, no tools, single user message containing the editorial prompt + verbatim brain dump). Cost: `$2.162248`.
- **Machine-only (4 models, dedicated isolated subagent):** A completely separate Gemini subagent that never saw the author's brain dump, editorial prompt, or Stage A drafts chose a reflective magazine-craft essay format (`900–1,300` words, title + italic dek, continuous prose), ran the same 4 models in parallel on OpenRouter (`$2.834821`), and locked **Claude Fable 5.2** (*The Only Witness*, `1,159` body words) verbatim.

## 3. Revision tie-breaker and Cross-Picks proposal · Dec 5, 7:00 AM

The author wrote, verbatim:

> OK. These are all fantastic, but from a human readability standpoint, Neon and Muse are head and shoulders above the others.  So close I am struggling to pick my favorite. To help me decide, I'm tempted to have these models revise/modify/update these essays to include the following issue that I forgot to include in my original brain dump: while AI models can also critique your current plan/workflow/design, find the biggest failure modes, and even suggest a better revised structure, guess what happens if you follow the AI's advise, update your workflow, and then run the critique again? Maybe you guessed it, but your AI model will find more flaws and suggest more changes *and* we can repeat this cycle...on and on, forever, in an infinite regress...finding more and more obscure and unimportant "problems" and "fixes". In contrast,  while a skilled human advisor (or our fairy godmother) would have the experience and judgment to say something closer to "given your goals (or asking for your goals first) - this is the structure with the lowest entropy/cost and these are the tradeoffs that still remain." instead of giving you excellent advise for just 6 inches ahead on your developmnet path.  Does this make sense? What do you think? Also, when we publish our essays, I think it might be interesting to include/reveal your pick for the best human/AI essay (which will almost certainly be different than my pick) and my pick for the best machine essay (which will almost certainly be different than your pick). What do you think?

## 4. Neon + Muse revision pass · Dec 5, 7:05 AM – 7:09 AM

The author wrote, verbatim:

> Yes, fire off the Neon + Muse revision pass now (but don't mention anything about the "Three weeks later" to Muse...we will deal with this if it remains and if Muse is my top choice during the audit run).  And I will take a look at the other machine essays now.

Both models ran on OpenRouter (`$0.477900` combined): `Gemini 4 Neon (rev1)` returned `1,156` body words; `Muse Wonder (rev1)` returned `1,123` body words.

## 5. Author's reaction to the machine runs · Dec 5, 7:18 AM

The author wrote, verbatim:

> OK. I will read these revisions later and get back to you. I did just skim the machine essays and am kind-of blown away with how close Neon's essay (and Muse in second place) landed to the gravitational center of my essay. In a delicious bit of irony, the Neon model in particular, nailes the genie problem so clearly (albeit using different language) when asked directly (with our machine essay prompt), it kind-of illustrates my point the the knowlege was sitting right there in its weights the whole time - it just neded the right prompt to surface it.

## 6. Selection, em-dash thinning, and lock · Dec 5, 7:49 AM – 7:52 AM

The author wrote, verbatim:

> OK. Wow. Both of these essays are fantastic. Yes, Neon is the stronger/higher fidelity essay imo, but Muse really nails the essense in a highly readable/low cognitive load way, so muse is my final pick. My only edits are as follows: Change "The builders I know are now exhausted by that sentence." to either "I am now exhausted by that sentence." or "Some of the builders I know are now exhausted by that sentence." - becuase many more experienced builders are probably not impacted by this issue at all. Also, let's thin out (remove) as many of the em dashes as we can without breaking anything.  They work so well for redability but it also screams "AI generated" so frequently it's almost jarring.

A deterministic redline replaced all 15 em dashes (`15 → 0`) and changed the kicker sentence to `"I am now exhausted by that sentence."` (`1,107` body words). The author then wrote, verbatim:

> Lock it. My final cross-pick for the Neon Essay is #1 Neon.

## 7. Independent GPT-6.2 Sol (low) audit & Ethical Floor timeline fix · Dec 5, 7:53 AM – 8:01 AM

- **Stage C audit:** `openai/gpt-6.2-sol` (`reasoning: low`) audited both frozen essays in isolation (`$0.0201045`). Result: `0 FLOOR` on both essays (5 `ARGUMENT` objections on the author essay; 3 `ARGUMENT` + 1 `SCOPE` on the machine essay).
- **Source check / Ethical Floor call:** The source check flagged Muse's `"Three weeks later we had more than 4,000 lines of instructions."` because the author's brain dump said `"Over time... eventually over 4000 lines"` with no three-week claim. The author directed Option A (fix before final freeze):

> For quick calls: 1 - Option A

*(Operational API-key logistics from the same message omitted.)*

`"Three weeks later"` was replaced with `"Before long,"` (`1,106` body words), the author freeze was re-locked read-only, and GPT-6.2 Sol (`low`) re-audited the final author freeze (`$0.009586`: 4 `ARGUMENT` objections, `0 FLOOR`).

- **Final Author freeze:** `author-essay-FROZEN.md`, sha256 `8ed650fda20251239b43c6d37b5ab25ccf791bd648c0f8b1c815fd00c5965252`, `1,106` body words.
- **Final Machine freeze:** `machine-essay-FROZEN-v1.0.md`, sha256 `814fea2d461772d010751b4225c019cddc4a9f3998e02c4c9ea12509a6bbcb3c`, `1,159` body words, byte-identical to Claude Fable 5.2's output.
- **Source material:** `source-material-PUBLIC.md`, sha256 `274bd8fe4ca2e02429d6ca6f29343f28019f51e2cb4f1b79c3a3029e8df73d0f`.

## 8. Cost

API-reported OpenRouter total across all 13 calls: **$5.5046595** (`$2.162248` author initial drafts + `$2.834821` machine drafts + `$0.477900` Neon/Muse rev1 + `$0.0296905` Stage C audits). Per-call ledger in [costs.json](../metadata/costs.json).
