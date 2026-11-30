# Issue 39: machine-only essays compared, with a recommendation (Grok Bot, Nov 29, 2026, PST)

Prompt: the author's question, verbatim, plus the Issue 37 format paragraph, minus the ranking sentence (`machine/prompt.md`). Each was one message, with no system prompt, no tools, and no access to the author's brain dump. Word counts are for the essay body, excluding the title and dek (whitespace split). Clean files are in `machine/essays/`.

| Model (effort) | Title | Words | Cost (USD) |
|---|---|---:|---:|
| Claude Fable 5.2 (max) | The Tutor Who Never Sighs | 1,234 | 1.177480 |
| GPT-6.2 Astra (max) | The Pleasure of Having a Hunch | 951 | 0.470624 |
| Gemini 4 Neon (xhigh) | The Hidden Drama of Boring Subjects | 1,166 | 0.274758 |
| Muse Wonder (max) | The Tutor Who Never Gets Tired of Your Questions | 1,202 | 0.135388 |

**Recommendation: Claude Fable 5.2, unchanged and not combined.**
- **It answers both halves directly.** "Can AI make it fun?": yes, as the pleasure of a long conversation with a patient tutor, not as limericks or streaks. "If so, how?": start from the learner's own question, quiz before explaining, put updates in the form of a plot, and keep the effort in the loop.
- **It carries the most checkable evidence of the four:** Bloom's 1984 two-sigma tutoring result (hedged: later research finds a smaller advantage); the Harvard Physical Sciences 2 AI-tutor RCT (Kestin et al., *Scientific Reports*, 2025), fairly summarized as roughly twice the learning in less time, with more engagement; and the Penn-led high-school math field experiment (Bastani et al., *PNAS*), in which an ordinary chatbot raised practice scores and then hurt the unaided exam, while a hints-not-answers version largely avoided that damage. Each is a real study; see factual-risks.md for nuances.
- **It distinguishes learning from keeping up**, and gives a concrete method for each (the food-truck depreciation dialogue; "what changed, for someone in your position, and who fought it").
- **It has an original human point:** a lot of adult boredom with technical subjects is embarrassment, and "a listener who cannot be exasperated takes the embarrassment away."
- **It will read as independent of the author essay.** It never mentions dilettantes, sports desks, or personal pipelines.
- **Risks:** it is the longest (1,234 words, still inside the 900–1,300 request) and the most expensive ($1.18). The studies need the usual confirmation against the primary papers before any freeze.

**The others**
- **Muse Wonder (close second):** a lucid, complete answer with a strong last line ("the hardness started to feel playable"). It covers translation, conversation, flow, spaced keeping-up, and role-play, plus a clear warning against flattery and effortless summaries. Its evidence is general rather than named.
- **Gemini 4 Neon:** well organized, with a good frame ("thaw frozen text back into conversation") and a sharp dismissal of pirate-voice gimmicks and pre-digested summaries. More abstract; the vignettes are composite, not sourced.
- **GPT-6.2 Astra:** the most literary. The bus-bunching puzzle *shows* how a dull report becomes a hunch worth testing, and the keeping-up section (old packet versus new, page numbers, a prediction) is excellent. It answers more by demonstration than by a general argument, and at 951 words it is the slightest.

Nothing is frozen. The author decides.
