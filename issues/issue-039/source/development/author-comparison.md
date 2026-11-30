# Issue 39: author-assist drafts compared (Grok Bot, Nov 29, 2026, PST)

All four received the identical submitted prompt: the author's editorial prompt, with the brain dump in place of the placeholder. Each was a single isolated turn through OpenRouter, with no tools. Word counts are for the draft body, excluding the title and dek (whitespace split). Clean essay-only files are in `author/essays/`.

| Model (effort) | Title | Thesis (short) | Words | Cost (USD) |
|---|---|---|---:|---:|
| Claude Fable 5.2 (max) | AI Won't Make You an Expert. It Will Make You a Dilettante. Good. | AI leaves the price of real expertise untouched while collapsing the price of being conversant, and the age of the dilettante deserves celebration. | 1,025 | 1.142424 |
| GPT-6.2 Astra (max) | The Age of the Honest Dilettante | AI's underrated promise is not turning amateurs into experts, but turning bystanders into honest dilettantes who can join conversations they would otherwise sit out. | 881 | 0.928640 |
| Gemini 4 Neon (xhigh) | In Praise of the AI Dilettante | AI is inaugurating a golden age of the dilettante, turning low-friction dabbling from an intellectual sin into a superpower for play and social connection. | 1,017 | 0.139053 |
| Muse Wonder (max) | AI Won’t Make You an Expert. That’s the Point. | AI's biggest cultural effect is mass-producing honest dilettantes who can reach useful conversational fluency without paying the still-irreducible price of expertise. | 1,175 | 0.244140 |

**Claude Fable 5.2**
- Strengths:
  - Closest to the author's own landing and cadence: "Zero chance," the sports experiment left unproven, and the oyster kicker.
  - The only draft that earns the word historically, with the Society of Dilettanti (1734), Walpole's jab, and the Greek expeditions. Those claims check out on a first pass; see factual-risks.md.
  - The cleanest answer to the overconfidence objection: the dividing line is "the willingness to say 'zero chance' out loud."
  - It flags its own invented placeholders (the Dodgers' bullpen, a Lakers trade, Monday morning) in a "Before you file" note.
- Risks:
  - Those sports specifics, and the generic "two camps" (unnamed studies and executives), need swapping or citing before publication.
  - It dropped the shorts-and-memes beat, which is one of the author's distinctive details.
  - It is a sample of one, as Fable itself notes.

**GPT-6.2 Astra**
- Strengths:
  - The most factually careful of the four. It refuses to claim the sports desk already works, or that the AI pipeline spots things "others missed."
  - It keeps a beat the others underweight: the author likes *building* the thing, and the funny shorts are a way of paying attention, not a time-saver.
  - The fact-versus-interpretation rule (the starter still pitching in the seventh versus "the manager left him in too long") is the best practical guardrail in any draft.
  - The kicker is the sharpest line in the set: a machine can furnish the first question; the test is whether you can ask the second one yourself.
- Risks:
  - It is the shortest, at 881 words, and reads more like a personal craft essay than a cultural argument.
  - "Dilettante" is reclaimed more quietly; there is no etymology or history.

**Gemini 4 Neon**
- Strengths:
  - Strong voice and a clear social stake: high-barrier silos and the "social drawbridge."
  - It uses the *dilettare* etymology well and closes on credentialism and the right to wander.
  - The honest-dilettante versus charlatan distinction is clearly drawn.
- Risks:
  - Highest invented-biography risk of the four (factual-risks.md §1): "Every Monday morning, I quietly vanish," "Over the past year I built," and the LA Sports briefing described as already filtering chaos into a digest, though the author said he is just starting.
  - It slightly strengthens the author's pipeline claim into "contrarian framing and overlooked angles that conventional feeds skip."
  - The tone is the most heated ("drooling automatons," "suffocating obsession").

**Muse Wonder**
- Strengths:
  - The most complete argument, and the best conceptual spine: expertise still costs what it always did; "the middle was expensive to occupy. Now it is cheap, personalized, and pleasurable."
  - Faithful to the sports project as an experiment still being assembled, in the future tense, with no fake Monday-morning success.
  - It turns a real tension into an asset: building and refining the pipeline is itself a form of skill, "its own quiet irony."
  - Strong ethic of honest dilettantism, plus the gateway argument (lowering the first step may paradoxically create more experts) and the "common ground" close.
- Risks:
  - A few invented specifics: "two years ago," and "I have never watched a Los Angeles sports team play a full game. Not the Dodgers, not the Lakers, not the Rams" (the author spoke of games in general, and did not name teams).
  - "Framings not yet in the mainstream coverage" and "distinguish hype from substance more often than I could before" slightly outrun what the brain dump claims.
  - At 1,175 words it sits near the top of the 800–1,200 range.

**Grok Bot's view (not a decision).** Muse Wonder is the strongest base: the fullest statement of the author's thesis, honest about the sports experiment, and already within range. Fable is a close second and tighter; its Society of Dilettanti passage is worth inserting, as is Astra's fact-versus-interpretation rule, the shorts-as-attention beat, and (optionally) Astra's "second question" kicker. Neon has usable phrases, but its invented personal details should not be imported. The author decides.
