# Issue 39: factual-risk flags for the audit (Nov 29, 2026, PST)

These are flags only. No essay or draft text was changed. Historical and study claims were checked this session against public reference pages and the papers' abstracts; they still need confirmation against primary sources before any freeze.

## 1. Invented or overstated facts about the author (fairness risk: HIGH)

The brain dump is first-person and specific. Several drafts invent biography, timelines, or results the author did not state.

**What the author actually said (an owner message):**
- He has a "current daily state of AI pipeline (impossible for me to build before AI)" that keeps him up to date, "presents takes/framing/insights others missed (or just aren’t discussing)," and engages him in improving the pipeline and, recently, in "learning to build funny shorts and/or memes."
- He is "duplicating the process to build 'the daily state of LA Sports'." He has "never really enjoyed sports enough to sit through an entire game or follow them in the news or on social media." Colleagues talk about sports "A LOT," which leaves him "out of the loop." He wants "an easy, fun, and extremely efficient way to learn and keep up with sports using [his] preferred way of leaning" (typo for "learning"). He is "just starting this one but I’m optimistic."
- "Will any of this make me an expert? Zero chance."

**Risks in the drafts:**
- **Gemini 4 Neon (highest risk):** "Every Monday morning, I quietly vanish from conversations" invents a ritual and a schedule. "Over the past year, I built a custom 'Daily State of AI' pipeline" invents a timeframe. The LA Sports briefing is described as already in operation: "It filters the chaos into a brisk, witty digest calibrated to my exact learning style," though the author said he is just starting. Do not import these details into any other base.
- **Muse Wonder:** "something I could not have built two years ago" invents a timeframe (the author said only "before AI"). "I have never watched a Los Angeles sports team play a full game. Not the Dodgers, not the Lakers, not the Rams" goes past the author's wording (games in general, no team names). "Framings not yet in the mainstream coverage" and "distinguish hype from substance more often than I could before" slightly outrun "takes/framing/insights others missed." The sports pipeline is correctly left in the future tense.
- **Claude Fable 5.2:** it flags its own invented placeholders in "Before you file": the Dodgers' bullpen, a Lakers trade, and Monday morning. Swap those for the author's real details, or cut them. The pipeline paragraph restates the "others missed" claim fairly and correctly treats the sports project as unproven.
- **GPT-6.2 Astra:** the most careful. It does not invent a timeline, does not claim the sports desk already works, and softens the pipeline into "a claim I can try out on my own project." Safe to treat as a model for how to handle the author's material.
- **Team names generally:** the author said "LA Sports," not Dodgers, Lakers, or Rams. Naming those teams is a reasonable inference about Los Angeles, but it is still an inference. Ask the author before freezing any of them.
- **Named product voice:** "the Daily State of AI" / "Daily State of LA Sports" as formal titles is close to the author's own phrasing and is fine if he wants it; do not add circulation, schedule, or results he did not describe.

## 2. The "others missed" pipeline claim (overclaim risk: MEDIUM)

The author attributes insight-spotting to his AI briefing. That is his account, not an independently checked fact. Neon and Muse lean on it more heavily than Astra. If the line is kept, keep it in the author's voice as what the briefing is *for*, not as a demonstrated scoop record. Fable's pressure test already warns that a dilettante is poorly placed to know whether a "missed" take is brilliant or slop.

## 3. Society of Dilettanti, etymology, and Walpole (Fable addition; attribution: LOW–MEDIUM)

Fable added this history; Neon and Muse use the etymology only.

- **"Dilettante" from Italian *dilettare*, to delight:** correct.
- **Founded in 1734:** this is the conventional date (Wikipedia; Getty Villa). The Oxford DNB describes the society as active from 1732 and notes that the first recorded meeting is 6 March 1736. "Founded in 1734" is acceptable if hedged ("believed to have been established in 1734") or left as the usual date with a check in the audit.
- **Walpole's jab:** fair. In a letter to Horace Mann dated 14 April 1743, Walpole called it "a club, for which the nominal qualification is having been in Italy, and the real one, being drunk." Fable's paraphrase is close; quote the letter if used, and do not imply the sneer was the society's official rule.
- **Expeditions and the Greek Revival:** fair on a first pass. The society sponsored James Stuart and Nicholas Revett's work in Athens and later Ionian / Greek expeditions; the resulting publications helped feed the Greek Revival. "Bankroll expeditions that documented the ruins of ancient Greece and helped spark the Greek Revival" is a reasonable summary. Confirm wording against a standard history (DNB; Getty; British Museum Greek Revival materials) before freezing.

## 4. Dunning-Kruger and the "smarter or dumber" camps (overclaim risk: MEDIUM)

Neon and Muse invoke the Dunning-Kruger effect. The named effect is real; the popular shorthand (a little knowledge makes people most confident) is often overstated. If the phrase is kept, use it for counterfeit confidence, not as a proven law of dilettantes.

Fable's "studies warning that chatbots are eroding our capacity to think" and "executives promising Ph.D.-level expertise in every pocket" are generic. They work as atmosphere, not as evidence, until a specific study or quote is named and checked.

## 5. Claims in the machine essays to check before anything is frozen

**Claude Fable 5.2** (most of the checkable citations):
- **Bloom, 1984, "The 2 Sigma Problem":** real. Students with one-on-one tutoring outperformed classroom students by about two standard deviations in Bloom's report. Fable correctly notes that later research puts the advantage lower, while still calling it large. Fair, if slightly compressed.
- **Harvard physics AI tutor:** real. Greg Kestin, Kelly Miller and colleagues, "AI tutoring outperforms in-class active learning," *Scientific Reports*, 3 June 2025 (RCT in Harvard's Physical Sciences 2, N = 194, fall 2023). Median learning gains were "over double" those of a well-run active-learning class, in less time (median 49 minutes versus an assumed 60), and students reported feeling more engaged and more motivated. Fable's "roughly twice as much… in less time… more engaged and more motivated," and the emphasis on a "carefully built" tutor, are fair. This was a custom course tutor, not a generic chatbot. The finding should not be generalized past that design.
- **University of Pennsylvania high-school math study:** real. Hamsa Bastani et al., "Generative AI without guardrails can harm learning," *PNAS* (Penn IRB; field experiment with nearly 1,000 high-school math students in Turkey). A ChatGPT-like "GPT Base" tool improved practice-problem performance (about 48%) but students then scored worse on an unaided exam than peers who never had the tool (about 17% lower). A "GPT Tutor" version that gave hints rather than answers, and was seeded with teacher solutions and common mistakes, largely mitigated the exam harm. Fable's characterization is fair; "did no such damage" is a bit cleaner than the paper's "largely mitigated." The students were in Turkey, not at Penn; Fable does not say otherwise, and that distinction should be kept.

**GPT-6.2 Astra:**
- The opening transit sentence ("Vehicles may be held at designated stops to improve headway regularity") reads like a composite of real scheduling language, not a cited source. The bunching / holding explanation is standard operations knowledge and looks right on a first pass. Keep it as a worked example, not as a quotation from a named report, unless a source is added.
- The bakery / accounts-receivable vignette is illustrative.

**Gemini 4 Neon and Muse Wonder:**
- "Flow" (Csikszentmihalyi) is a fair general reference; neither names him, which is fine.
- Analogies and composite vignettes (grid balancing as ensemble timing, seniority as salary caps, entropy as a kitchen) are illustrative, not factual claims.
- No named empirical studies. Nothing else flagged on a first pass.

**Independence.** None of the machine essays mentions the author's pipeline, the LA Sports project, or the word "dilettante" in the author's sense. No biography risk on the machine side.
