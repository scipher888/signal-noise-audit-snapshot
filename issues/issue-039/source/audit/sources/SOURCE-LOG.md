# Issue 39 source log

Prepared Nov 29, 2026, PT. Grok Bot review of public pages and local snapshots. Not a paid model protocol.

Frozen hashes were verified before any critique or claim-script work, and again at write-up:

- Author: `author/frozen/issue-039-author-FROZEN.md`, sha256 `c7e3c152f2fd2e6b86c05b533584b32f1b438ae835d92a94cbcbd047140d086c`, 7,277 bytes, 1,233 body words (whitespace tokens; title and dek excluded).
- Machine: `machine/frozen/issue-039-machine-FROZEN.md`, sha256 `841c6de38e4fd69cb505c01f8f6edb930d288860faecd45a00af45589b831345`, 7,028 bytes, 1,234 body words. Byte-identical to `machine/read/01-claude-fable-5.2.md`.

Raw fetches live in `audit/raw-fetch/`. Claim-script snapshots live in `audit/claim-script/sources/issue-039/` (index and sha256 in `index.json`). Prepared texts in `audit/claim-script/prepared-sources/`.

## Machine-essay studies (checkable)

### Kestin et al. (2025), Harvard physics RCT

- Paper: Kestin, Miller, Klales, Milbourne & Ponti, "AI tutoring outperforms in-class active learning: an RCT introducing a novel research-based design in an authentic educational setting," *Scientific Reports* (Nature), 2025. https://www.nature.com/articles/s41598-025-97652-6
- Local: `raw-fetch/kestin-2025.pdf` and `kestin-2025.txt` (full text extracted).
- Site: Harvard University, undergraduate physics course (Physical Sciences 2 context), N=194.
- Findings used against the freeze: median learning gains in the AI-tutored group were "over double" those in the in-class active learning group; students "learn significantly more in less time"; median AI time on task 49 minutes vs. an assumed 60 minutes of learning in a 75-minute class period (15 minutes pre/post tests); students "feel more engaged and more motivated." The custom tutor is described as "carefully designed," informed by the same pedagogical best practices as the in-class lessons, with expert-crafted prompts and sequential scaffolding.
- Essay wording: "roughly twice as much" is a fair rounding of "over double." "Well-run interactive class" is a paraphrase of the paper's active-learning control, not a fabricated design. "Carefully built" matches the paper.
- Method nuance (nit, not FLOOR): the Harvard system was also given comprehensive step-by-step answers in its prompts so explanations would be accurate. Grouping it as built on "the same principle" as Bastani's hints-not-answers tutor is a high-level grouping, tighter than the methods sections strictly support.

### Bastani et al., Penn-led high-school math field experiment

- Author PDF (used; PNAS HTML was blocked by a Cloudflare interstitial): https://hamsabastani.github.io/education_llm.pdf — `raw-fetch/bastani-education_llm.pdf` and `.txt`.
- Title: "Generative AI Without Guardrails Can Harm Learning: Evidence from High School Mathematics." Authors include Hamsa Bastani, Osbert Bastani, Alp Sungu (University of Pennsylvania / Wharton), and others. Field site: a large high school in Turkey, Fall 2023–2024; Penn IRB. The essay correctly says "led by researchers at the University of Pennsylvania" and "high school math students"; it does not mention Turkey (omission, not a contradiction).
- GPT Base (ordinary GPT-4 chat meant to mimic ChatGPT): +48% on assisted practice vs. control; then statistically significantly worse on the unassisted exam, by 17%.
- GPT Tutor (hints, not direct answers; seeded with solutions): practice gains larger still (127% in the paper; the essay does not use that figure). Negative exam effect "largely mitigated"; performance "statistically indistinguishable from that of the control"; the negative effect "essentially eradicated."
- Essay wording: "solved far more practice problems correctly" and "scored worse on an exam taken without it" are accurate for GPT Base. "Did no such damage" for the hint-only version is a fair plain-language reading of "statistically indistinguishable from control," slightly punchier than "largely mitigated." Calibration nit, not a fabricated result.

### Bloom (1984), the 2-sigma problem

- Benjamin S. Bloom, "The 2 Sigma Problem: The Search for Methods of Group Instruction as Effective as One-to-One Tutoring," *Educational Researcher* 13(6), Jun–Jul 1984, pp. 4–16.
- Intended public PDF: https://facultycenter.ischool.syr.edu/wp-content/uploads/2012/02/2-sigma.pdf
- Limits of the local snapshot: `raw-fetch/bloom-2sigma.pdf` is a JSTOR citations-only file (not the article). A direct Syracuse fetch from this box failed (curl HTTP 000; WebFetch 500). The prepared excerpt in `claim-script/prepared-sources/primary-bloom-1984.txt` is taken from that public PDF as indexed in this session, and is enough to confirm: average tutored student about two standard deviations above the conventional-class average (above 98% of the control class); the paper is framed as a search for group methods as effective as one-to-one tutoring.
- Essay wording: "outperformed classroom students by so wide a margin" and the challenge paraphrase are fair. The essay does not invent the 2-sigma figure; it also does not name it.

### VanLehn (2011), later tutoring effect sizes

- Kurt VanLehn, "The Relative Effectiveness of Human Tutoring, Intelligent Tutoring Systems, and Other Tutoring Systems," *Educational Psychologist* 46(4), 2011, 197–221. DOI 10.1080/00461520.2011.611369. Publisher: https://www.tandfonline.com/doi/full/10.1080/00461520.2011.611369
- A direct PDF fetch did not yield the article (HTML block page). Effect sizes used here are from the publisher abstract and the paper's widely reported Table 1: vs. no tutoring, human tutoring d = 0.79 (much lower than the believed d = 2.0); step-based ITS d = 0.76.
- This supports the essay's hedge: "Later research puts the advantage lower than Bloom did, but it remains large."

## Author-essay supporting notes (not third-party events)

- **Amateur etymology:** Wiktionary, https://en.wiktionary.org/wiki/amateur (fetched Nov 29, 2026). Borrowed from French *amateur*, from Latin *amātor* ("lover"), from *amāre* ("to love"); also, a person who cultivates a pursuit without engaging in it professionally. The essay's "amateur in the original sense, someone motivated by love or curiosity rather than profession" is a fair paraphrase, not a verbatim historical quotation. Etymonline was blocked by a Cloudflare interstitial.
- **Dunning–Kruger:** Wikipedia, https://en.wikipedia.org/wiki/Dunning–Kruger_effect. The effect is overconfidence of people with low ability in a specific area (Dunning & Kruger, 1999). Popular culture sometimes flattens this. The essay's "Dunning-Kruger effect now comes with citations and a confident tone of voice" is rhetorical, not a measured finding.
- **Hallucination / composed falsehoods:** supported in general by Kestin ("uncanny confidence when giving an incorrect answer") and Bastani (GPT Base hallucinations; "Generative AI is fallible").
- **Personal and product details** (never watched a full LA sports game; colleagues; sports pipeline being assembled; Daily State of AI; shorts and memes): accepted by the owner as artistic license. Listed in the dual audit. Not treated as FLOOR unless they make a checkable claim about third parties or the world. None do.

## Failed or partial fetches (disclosed)

- PNAS page for Bastani: Cloudflare interstitial. Used the author's PDF instead.
- Bloom MIT/JSTOR PDF: citations only, not the article.
- Bloom Syracuse PDF: fetch from this box failed; excerpt taken from the public PDF as indexed.
- VanLehn full PDF: not obtained; abstract and standard reported effect sizes used.
- Etymonline: Cloudflare interstitial; Wiktionary used.
