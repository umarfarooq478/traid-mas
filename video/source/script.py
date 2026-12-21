# Narration and slide specs for the explainer video.
# Every number comes from results/RESULTS.md and paper_acl/*numbers.tex.

GPT, M14, NEMO = "GPT-5.4-mini", "Ministral-14B", "Nemo-12B"

SCENES = [
 dict(id="title", title="", beats=[
  "Hi. In this video I'll walk you through our short paper: Distracted by the Last Error? Scored Candidates for Failure Attribution in Multi-Agent L L M Logs.",
  "In about ten minutes we'll cover the problem, the benchmark, two simple controls that change how we should read existing results, our method, which we call Dense Candidate Scoring, a new stress test called Karma Cascade, and one negative result that turned out to be informative.",
 ]),
 dict(id="problem", title="The problem: failure attribution", beats=[
  "Let's start with the setting. Many systems now solve tasks with a team of language-model agents. An orchestrator makes a plan, a web surfer searches, an assistant reasons, a coder writes and runs code, and they pass long messages to each other.",
  "When the team fails, a developer wants to know two things: which agent went wrong, and at which step. This is called failure attribution.",
  "Reading these logs by hand is slow. So the common approach is to give the whole log to another language model, a judge, and ask it to name the decisive step: the earliest mistake that, if fixed, would most likely have let the team succeed.",
 ]),
 dict(id="propagate", title="Why it is hard: errors propagate", beats=[
  "Here is what makes this hard. Errors propagate. Suppose that at step two, an agent copies a wrong number from a web page.",
  "Step four computes with that number, step five reports it, and the final answer is wrong. Now the log contains several steps that look wrong.",
  "But only step two is the decisive error. The later ones are consequences. A judge that blames the last visible mistake, or the most obvious one, will point at step five, and be marked wrong.",
  "So the question running through this paper is simple. How often are judges distracted by later errors? And can a cheap prompt make them less distracted?",
 ]),
 dict(id="bench", title="Benchmark and setup", beats=[
  "We use the Who and When benchmark. It has one hundred twenty-six algorithm-generated failure logs, with eight point seven steps on average, and fifty-eight hand-crafted logs, which are much longer.",
  "Each log is labelled with the decisive agent and step. Our metric is strict step accuracy: the judge must name exactly the right step.",
  "The standard baseline is called All-at-Once: one call, the whole log, the official prompt. For reference, always answering step zero already gets fifteen point nine percent on the algorithm-generated logs, and a random step gets about twelve.",
  "We use three judges: G P T five point four mini through the Open A I A P I, and two open-weight Mistral models, Ministral fourteen B and Mistral Nemo twelve B. Each judge is run once.",
 ]),
 dict(id="numbering", title="Finding 1: number the steps", beats=[
  "Our first finding is a control, not a method. The official All-at-Once prompt shows the log without step numbers. To report an index, the judge has to count the messages itself.",
  "So we added just one thing: a number in front of each step. Same prompt, same single call.",
  "That alone lifts accuracy a lot. G P T five point four mini goes from twenty point six to thirty-eight point nine percent. Ministral goes from fifteen point one to thirty-four point one, and Nemo from fourteen point three to thirty point two.",
  "That is a gain of sixteen to nineteen points on every judge, all significant under a paired McNemar test. The official baseline is barely above the always-step-zero rule, so it underestimates what a plain judge can do. From here on, we use the numbered version as the fair baseline.",
 ]),
 dict(id="dcs", title="Method: Dense Candidate Scoring (DCS)", beats=[
  "Now our method, Dense Candidate Scoring, or D C S. It is still a single call to the judge.",
  "Instead of one answer, the judge returns a short JSON list of up to five candidate steps. Each candidate has a step number, a probability, and a label: origin, meaning the error starts here, or propagated, meaning it was inherited from an earlier step.",
  "The prompt also defines the decisive error as the earliest error that caused the failure, and warns that a later step may look wrong only because it reused an earlier wrong result. We take the top-scored candidate as the prediction.",
  "We also test D C S one: the same prompt, but asking for only one candidate. This tells us whether a gain comes from the list or from the instructions. A related method, TRIAGE, also returns a ranked list. Our focus is how such a list behaves when a later error is present.",
 ]),
 dict(id="clean", title="Results on clean logs", beats=[
  "Here are the results on the clean, algorithm-generated logs.",
  "D C S reaches forty-six point eight percent with G P T five point four mini, forty-one point three with Ministral, and forty-three point seven with Nemo. That is twenty-six to twenty-nine points above the official baseline.",
  "Against the fair, numbered baseline, the gain is smaller: about eight points for G P T, which is not significant on its own, seven for Ministral, and thirteen and a half for Nemo, which is significant.",
  "And D C S one is close to D C S on every judge. So on clean logs, the gain comes mostly from the scoring prompt and its definition, not from listing several steps.",
  "On the long hand-crafted logs, G P T five point four mini rises from five point two to twenty point seven percent, a significant gain, while the two Mistral judges stay near chance.",
  "For context, published methods that use larger judges and several calls per log report about forty-two to fifty-two percent on this split. Those are not controlled comparisons, but one cheap call with a small model lands in the same range.",
 ]),
 dict(id="cascade", title="CARMA-Cascade: a planted later error", beats=[
  "Clean logs only tell part of the story. To measure distraction directly, we built Karma Cascade.",
  "For each log, we pick, with a fixed seed, one step after the decisive one that was written by a reasoning agent. A separate small model, Ministral eight B, which is never used as a judge, rewrites that step so it contains one new, self-contained error, in the same voice and length.",
  "Rewrites that announce the change are filtered out, leaving one hundred eleven logs. The correct answer does not change: the decisive step is still the earliest one. But now there is a tempting later mistake.",
  "We measure the distraction rate: the share of predictions that land exactly on the planted step. A judge picking steps at random would do this about twelve percent of the time.",
 ]),
 dict(id="cascres", title="Cascade results", beats=[
  "Here is what happens to the numbered baseline. On the clean versions of these logs, it picks that later step in nine to fourteen percent of cases. After planting, it names the planted step in forty-nine percent of logs for both G P T five point four mini and Ministral, and thirty-seven percent for Nemo.",
  "Its accuracy falls by up to thirteen and a half points. The judge really does follow the last visible error.",
  "D C S is far less distracted: twenty-three percent for G P T, five percent for Ministral, and fourteen percent for Nemo. Its accuracy drops by less than four points for G P T and Ministral. For Nemo it drops nine, but from a higher start, so it still ends well ahead.",
  "On the cascaded logs, D C S beats the numbered baseline on every judge: by nineteen point eight points for G P T, twenty-five point two for Ministral, and thirteen point five for Nemo. All three hold after Holm correction for multiple tests, and so does the drop in distraction.",
 ]),
 dict(id="carr", title="A negative result: provenance re-ranking", beats=[
  "The last part is a negative result. We expected provenance to help. If a later step reuses a value produced by an earlier step, perhaps blame should flow back to the source.",
  "So we built a lexical artifact graph that links steps sharing values such as numbers, file names or code identifiers, and a re-ranker we call CARR. It lowers a candidate's score when an earlier, strongly scored candidate feeds into it, and raises a candidate whose outputs feed later candidates.",
  "It did almost nothing. It changed at most three of one hundred twenty-six predictions, and moved accuracy by at most one point six.",
 ]),
 dict(id="why", title="Why? Direction of the remaining errors", beats=[
  "We wanted to understand why. Part of it is coverage: the decisive step has a downstream link in only sixty-one percent of algorithm-generated logs, and forty-one percent of hand-crafted ones.",
  "But CARR does nothing even on linked logs, where D C S is much more accurate. The main reason is direction.",
  "Look at the logs where the right step is in the D C S list but not ranked first. For G P T five point four mini, the right step comes after the top candidate in forty cases, and before it in only three. Ministral shows fifty-three versus four, and Nemo forty-one versus thirteen.",
  "So D C S mostly errs too early, not too late. Its earliest-error definition already counters the late bias, and then overshoots. CARR pushes blame even earlier, which is the wrong direction for the errors that remain.",
 ]),
 dict(id="limits", title="Limitations", beats=[
  "Some limitations. We used three small or mid-sized judges, each run once. A stronger judge may be less distracted by a later error, so the cascade gain of D C S may shrink as judges improve.",
  "The planted errors are synthetic. The provenance graph is lexical, so reasoning errors that leave no reused value are invisible to it. And, as in the benchmark default, all judges see the correct final answer.",
  "Finally, we did not run D C S one on the cascades, so we cannot yet say whether the list itself, or the prompt, drives the robustness.",
 ]),
 dict(id="takeaways", title="Takeaways", beats=[
  "To sum up, four takeaways.",
  "One: number the steps. It costs nothing, and adds sixteen to nineteen points to the standard baseline.",
  "Two: test attribution with a planted later error. Plain judges blame it in up to half of the logs.",
  "Three: asking for scored candidates, with an earliest-error definition, makes a single call more accurate and much harder to distract.",
  "Four: if you design a re-ranker, design it for the errors that actually remain. For D C S, that means blame placed too early, not too late.",
  "Thanks for watching. Every number in this video is generated by script from the logged runs in our repository.",
 ]),
]
