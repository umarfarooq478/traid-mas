# Narration and slide specs for the explainer video.
# Every number comes from results/RESULTS.md and paper_acl/*numbers.tex.

GPT, M14, NEMO = "GPT-5.4-mini", "Ministral-14B", "Nemo-12B"

SCENES = [
 dict(id="title", title="", beats=[
  "Hi. In this video I'll walk you through our short paper: Drawn to the Wrong Error: Position Preferences of L L M Judges in Multi-Agent Failure Attribution.",
  "In about ten minutes we'll cover the problem, the benchmark, a simple numbering control, a one-call prompt called Dense Candidate Scoring, and a two-sided stress test called Karma Cascade, which shows that the judges are drawn to errors by where they sit, not by whether they caused the failure.",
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
  "So the question running through this paper is simple. Does the judge find the error that caused the failure, or does it follow where errors sit in the log?",
 ]),
 dict(id="bench", title="Benchmark and setup", beats=[
  "We use the Who and When benchmark. It has one hundred twenty-six algorithm-generated failure logs, with eight point seven steps on average, and fifty-eight hand-crafted logs, which are much longer.",
  "Each log is labelled with the decisive agent and step. Our metric is strict step accuracy: the judge must name exactly the right step.",
  "The standard baseline is called All-at-Once: one call, the whole log, the official prompt. For reference, always answering step zero already gets fifteen point nine percent on the algorithm-generated logs, and a random step gets about twelve.",
  "We use three judges: G P T five point four mini through the Open A I A P I, and two open-weight Mistral models, Ministral fourteen B and Mistral Nemo twelve B. For G P T five point four mini we repeat the main runs three times.",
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
  "We also test D C S one: the same prompt, but asking for only one candidate. This tells us whether an effect comes from the list or from the instructions. Ranked lists are not new, a method called TRIAGE also returns one, so we treat D C S as a prompt to study, not as a new method.",
 ]),
 dict(id="clean", title="Results on clean logs", beats=[
  "Here are the results on the clean, algorithm-generated logs.",
  "D C S reaches forty-six point eight percent with G P T five point four mini, forty-one point three with Ministral, and forty-three point seven with Nemo. That is twenty-six to twenty-nine points above the official baseline.",
  "Against the fair, numbered baseline, the gain is smaller: about eight points for G P T, which is not significant on its own, seven for Ministral, and thirteen and a half for Nemo, which is significant.",
  "An ablation with G P T shows where the gain comes from. Adding only the earliest-error definition to the numbered baseline takes it from thirty-eight point nine to forty-two point nine. The propagation warning adds nothing. And D C S one, with a single candidate, is as good as D C S, so on clean logs the list adds nothing.",
  "When the judge is not shown the correct final answer, the methods converge: forty-two point one, forty-two point nine and forty-three point seven percent.",
  "On the long hand-crafted logs, G P T five point four mini rises from five point two to twenty point seven percent, a significant gain, while the two Mistral judges stay near chance.",
 ]),
 dict(id="cascade", title="CARMA-Cascade: planted errors on both sides", beats=[
  "Clean logs only tell part of the story. To measure distraction directly, we built Karma Cascade.",
  "For each log, we pick, with a fixed seed, one step written by a reasoning agent, either after the decisive step or before it. A separate small model, Ministral eight B, which is never used as a judge, rewrites that step so it contains one new, self-contained error, in the same voice and length.",
  "This gives one hundred eleven logs with a later error and sixty-five with an earlier one. The label does not change. The planted error is independent: nothing later reuses it, and it did not cause the failure. So a judge that names it, even the earlier one, has confused where an error sits with what caused the failure.",
  "We measure the distraction rate: the share of predictions that land exactly on the planted step. A judge picking steps at random would do this about twelve percent of the time.",
 ]),
 dict(id="cascres", title="Error planted after the decisive step", beats=[
  "Here is what happens to the numbered baseline. On the clean versions of these logs, it picks that later step in nine to fourteen percent of cases. After planting, it names the planted step in forty-nine percent of logs for both G P T five point four mini and Ministral, and thirty-seven percent for Nemo.",
  "Its accuracy falls by up to thirteen and a half points.",
  "D C S is far less distracted: twenty-three percent for G P T, five percent for Ministral, and fourteen percent for Nemo. Its accuracy drops by less than four points for G P T and Ministral. For Nemo it drops nine, but from a higher start, so it still ends well ahead.",
  "On the cascaded logs, D C S beats the numbered baseline on every judge: by nineteen point eight points for G P T, twenty-five point two for Ministral, and thirteen point five for Nemo. All three hold after Holm correction, and the pattern holds over three runs. Interestingly, D C S one, with a single candidate, is distracted like the baseline, fifty-four percent. So far, D C S looks robust.",
 ]),
 dict(id="pre", title="Error planted before the decisive step", beats=[
  "But a one-sided test can mislead. So we planted the error before the decisive step instead, on sixty-five logs. The chart shows G P T five point four mini.",
  "Now the picture flips. The numbered baseline names the planted earlier step in sixty-three point one percent of logs. D C S names it in sixty-four point six percent. That is no difference at all.",
  "D C S accuracy collapses from thirty-five point four to seven point seven percent. So its robustness to later errors was a preference for early steps, not better reading of causes.",
  "D C S one, with a single candidate, is the least distracted here, at forty-four point six percent. Moving from one candidate to a ranked list moves blame earlier on both sides. None of the one-call judges we tested is robust on both sides.",
  "The two Mistral judges agree. D C S names the earlier planted step in fifty-five point four and sixty percent of logs, against sixty-one point five and fifty-five point four percent for the baseline, and its accuracy falls to three point one and six point two percent.",
 ]),
 dict(id="why", title="The same shift on clean logs", beats=[
  "The clean logs tell the same story. On clean logs, D C S picks the step that we later plant in only two to five percent of cases, which is below the twelve percent of random guessing.",
  "And when D C S is wrong, the direction is lopsided.",
  "Look at the logs where the right step is in the D C S list but not ranked first. For G P T five point four mini, the right step comes after the top candidate in forty cases, and before it in only three. Ministral shows fifty-three versus four, and Nemo forty-one versus thirteen.",
  "So D C S mostly errs too early. Its earliest-error definition counters the late preference of plain judges, and then overshoots. This is also why a provenance re-ranker we tried, which moves blame even earlier, changed almost nothing.",
 ]),
 dict(id="limits", title="Limitations", beats=[
  "Some limitations. D C S one, the ablation and the repeated runs use only G P T five point four mini, and the before-step set has sixty-five logs. We use lightweight judges by design, and stronger judges may be less distracted.",
  "The planted errors are synthetic and independent, so they test distraction, not propagation, and they have not yet been checked by people.",
  "And D C S is a prompt, not a new method. The contribution is the two-sided test and what it reveals.",
 ]),
 dict(id="takeaways", title="Takeaways", beats=[
  "To sum up, four takeaways.",
  "One: number the steps. It costs nothing, and adds sixteen to nineteen points to the standard baseline.",
  "Two: lightweight judges are strongly drawn to a planted error, and where it sits decides how they fail.",
  "Three: an earliest-error prompt resists later errors but falls for earlier ones just as often. Much of what looks like better attribution is a shift in position preference.",
  "Four: test attribution methods with errors planted on both sides of the decisive step, and with and without the correct answer.",
  "Thanks for watching. Every number in this video is generated by script from the logged runs in our repository.",
 ]),
]
