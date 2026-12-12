# Author-Assist Draft Comparison: Issue 41

All four models received the identical single-turn op-ed prompt (`submitted-prompt.md`) containing the 4-step editorial template and the author's verbatim raw notes (`277` words), with `system_prompt: null`, no tools, no web search, and `provider.allow_fallbacks: false`.

| Model | Title | Body Words | Em Dashes | API Cost (USD) |
|---|---|---:|---:|---:|
| **Claude Fable 5.2** | *The Stamina Tax Is About to Be Repealed* | 990 | 0 | $1.293584 |
| **GPT-6.3 Astra** | *What If AI Makes Us Smarter?* | 1,055 | 0 | $0.179536 *(+$1.285176 attempt 1)* |
| **Gemini 4 Neon** | *The Coming Enlightenment of the Undisciplined Mind* | 1,099 | 12 | $0.180399 |
| **Muse Wonder** | *Forget Making Us Dumber. AI Is About to Make Complexity Legible to Everyone.* | 1,134 | 16 | $0.1629268 |

## Editorial Partner Assessment (recorded before author selection)

- **Claude Fable 5.2 (AI editorial partner's Cross-Pick):** Tightest op-ed spine and sharpest central metaphor ("the stamina tax"). Preserved the full scale of the author's notes (GEB, both models, link, Terence Tao, creator economy, Enlightenment), kept zero em dashes, and refused to invent what was inside the GEB videos (leaving an explicit `[ONE CONCRETE MOMENT]` bracket). Added four memory citations (Bloom, Chetty, MOOCs, *Encyclopédie*) that would require fact-checking if kept.
- **GPT-6.3 Astra (AI editorial partner's runner-up):** Warmest human voice, zero em dashes, and two standout analytical moves: (1) **"the missing counterfactual"** (*comparing AI learning to idealized mastery rather than to learning that never happens*) and (2) letting the reader experience Hofstadter's MIU puzzle directly, closing on *"discipline looks considerably different on the other side of fascination."* Tradeoff: dropped Terence Tao, the Enlightenment framing, and the named models, and cited a PNAS DOI from memory.
- **Gemini 4 Neon (Author's chosen base):** Closest to the author's own voice and faithful to every beat of the raw notes (*two-key lock*, GEB experiment, Terence Tao, creator economy, Enlightenment as translation out of scholarly Latin). Needed cleanup on 12 em dashes, two invented timeline phrases (*"in a single afternoon"*, *"ten minutes"*), and a slightly purple *"cathedral doors"* ending.
- **Muse Wonder:** Memorable individual lines (*"Then I cheated"*, *"builds a staircase where there was a cliff"*), but heavy on em dashes (16), dropped the link and model names, and invented *"started it three times"* and *"in twenty minutes."*
