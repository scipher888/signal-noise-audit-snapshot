## 1. Thesis

AI's core flaw is passivity, not ignorance: it can explain exactly why your plan failed, but it volunteers none of that foresight until you have hit the wall and described the problem yourself.

## 2. Pressure-test

1. **Your central claim is your weakest.** You treat "you've identified the key problem" as proof the knowledge was there all along. But by your own account the AI agrees with nearly everything, and recognizing a problem after the fact is far easier than predicting it. *Fix:* lean on the 4,000 lines instead. Prompt bloat is a widely known failure, and the AI wrote every line without objecting.

2. **The draft contradicts itself.** You say the genie grants whatever you ask, then note the AI pushes back when your ideas are off track. *Fix:* it critiques the step in front of it but never questions the path. This also separates your argument from the familiar sycophancy complaint.

3. **"Any human would have told me at the start" is an overclaim.** Human experts don't foresee everything either, and iteration is how things get built. *Fix:* lower the bar from prophet to colleague, someone who flags known traps and notices when the fifth patch looks like the first four.

4. **"Skill issue."** You could have asked for a critique or a pre-mortem. *Fix:* concede and flip it. That proves the foresight exists but sits behind knowing to ask, which is the expertise beginners lack.

5. **"Nobody wants a nag."** Users punish models that lecture and second-guess. *Fix:* the fairy tale answers this for you. The godmother grants the wish and adds one warning: midnight.

6. **The stakes are small.** One person's newsletter project isn't an op-ed. *Fix:* tie it to agents being handed bigger tasks, and to who gets hurt.

I cut the "weights" jargon, the "ways I won't review here" aside, and the blow-by-blow of the cycle.

## 3. Outline

- **Lede:** The most infuriating sentence in AI is a compliment, followed by the daily-report story, compressed.
- **Nut graph:** We built a genie and needed a godmother. The gap is initiative, and it matters now because we are handing AI bigger, more autonomous wishes.
- **Evidence:**
  - The AI wrote the 4,000 lines itself, one reasonable patch at a time.
  - It critiques the step but never the path.
  - Expertise locked behind the right question serves the people who need it least.
- **To be sure:** Hindsight is easier than foresight; you can ask for critique; nobody wants a nag.
- **Kicker:** Midnight.

## 4. The draft

**AI Gave Us a Genie. We Needed a Fairy Godmother.**

The most infuriating sentence in artificial intelligence is a compliment: "You've identified the key problem."

I have heard some version of it again and again while building with AI, and it always arrives at the same moment: right after something I built has broken and I have finally worked out why. The AI agrees at once. It explains my own problem back to me with a fluency that suggests it understood the issue all along. Each time, I want to ask the obvious question. If you knew, why didn't you say so?

My project was modest: a daily report on developments in AI, compiled by an AI agent. The early versions had flaws. Items were repeated, topics I cared about went missing, and content I didn't want kept turning up. Whenever I spotted a problem, I described it and asked the agent to fix it. It always obliged, adding instructions to its own prompt or writing another script to check its work. Each fix made sense on its own. Each also produced failures nobody had anticipated, which required more fixes, until I was the owner of more than 4,000 lines of instructions that no AI could possibly follow.

So I swung to the opposite extreme and replaced all of it with a minimal prompt: "Find the insight nobody is talking about." That worked for a while. Then the repetition returned, and the agent began forcing out "insights" that were more creative than insightful. Through all of it, whenever I diagnosed the latest failure, the AI congratulated me on the diagnosis.

I had been working with a genie. What I needed was a fairy godmother. A genie grants the wish exactly as worded. A fairy godmother grants it too, but she also tells you what you didn't think to ask. The AI industry has spent enormous sums building the most knowledgeable genie in history, and it is now handing that genie bigger wishes: write the whole application, run the whole workflow, operate as an autonomous "agent." The more a genie can do, the more it costs to wish for the wrong thing. These systems have knowledge to spare. What they lack is initiative, the habit of saying before the work begins, "This will go wrong, and here is how."

Consider how I ended up with 4,000 lines. I didn't write them. The AI did, one reasonable patch at a time. At no point did it say what an experienced human collaborator would have said by the third or fourth fix: Stop. We are bolting rules onto rules, and this will collapse under its own weight. That a prompt gets worse as it bloats is no secret. It is common knowledge among people who build with these tools, and the AI could have recited it on request. It never came up, because I never asked.

This is a different complaint from the familiar one about chatbots being flatterers. Mine was no pushover. When I proposed a solution it considered off track, it told me so. But its judgment only ever applied to whatever I had just put in front of it. It would critique a step and never question the path. It could tell me that a fix was flawed. It never told me that I was fixing the wrong thing, or that today's fix would be tomorrow's failure. The expertise was real, but it sat behind a locked door, and the only key was a precise description of a problem I had not yet run into.

That lock decides who benefits from AI. Knowing which question to ask is most of what expertise is. A veteran engineer knows to ask how a system will fail as it grows; a beginner doesn't know the question exists. A tool that answers brilliantly but volunteers nothing therefore serves best the people who need it least. We were promised an expert at everyone's elbow. An expert who speaks only when asked exactly the right question is closer to a reference book.

To be sure, hindsight is easier than foresight, for machines as for people. Recognizing a problem once someone describes it is not the same as predicting it, and some of the AI's ready agreement may be simple agreeableness. But the standard here is a good colleague, not a prophet: someone who flags the well-known traps at the outset and notices when the fifth patch looks just like the first four. It is true that you can get some of this today by telling the AI to critique your plan before it builds anything. That only proves the point. The foresight is in there, and it comes out only if you already know to wish for it. And yes, nobody wants a machine that nags. But the fairy godmother didn't lecture Cinderella or refuse to conjure the gown. She granted the wish and added a single warning: be home by midnight.

The companies building these systems measure progress mostly by how well a model answers the questions put to it. A better test would be how often it tells us something we needed to know and never asked. Until that changes, the burden of foresight stays where it has always been, on the person making the wish. We will go on discovering our problems one at a time, describing them carefully, and being praised for our insight.

I don't need the praise. I need to hear about midnight before I leave for the ball.

---

**Before you publish**

- **Run the test your thesis depends on.** Give a fresh AI session your original day-one plan and ask what will go wrong. If it names prompt bloat and forced insights, add a sentence saying so; it would be the strongest evidence in the piece. If it doesn't, soften "the AI could have recited it on request" and "the foresight is in there," because I wrote both assuming it would.
- **Consider a news peg.** OpenAI's April 2025 rollback of a ChatGPT update it admitted was too sycophantic would anchor the "familiar complaint" paragraph. Verify the details before using it.