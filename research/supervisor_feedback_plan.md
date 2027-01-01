# Supervisor feedback: priorities (written 2026-12-30, ARR deadline 4 Jan 2027)

The **complexity** column runs from 1 (an edit) to 5 (a new study). The **by 4 Jan?** column is my estimate of feasibility before the deadline.
API costs are rough estimates for GPT-5.4-mini, based on our logged tokens (DCS costs about $0.0035 per log). Mistral costs are not known.

## Tier 1: text and script fixes, no new runs (half a day in total)

| # | Comment | What we do | Complexity | By 4 Jan? |
|---|---|---|---|---|
| 1 | Numbering is not new (DoVer) | Agreed. Our own notes (`research/review.md`, M0) record that A2P's Table 3 already showed step prefixes adding about 30 points. Present the numbering result as a replication of prior work, not a contribution, and cite A2P and DoVer. | 1 | Yes |
| 2 | DCS-1 beats DCS on Ministral and Nemo | Say plainly that on clean logs the list adds nothing and the gain comes from the prompt. Item 7 tests the cascades. | 1 | Yes |
| 8 | "Keeps its accuracy" is wrong for Nemo (48.6 → 39.6) | Rewrite the sentence with the actual drop for each judge. | 1 | Yes |
| 9 | GPT DCS distraction rate goes 4.5 → 23.4%, about twice chance | Report it as a limitation of the claim. Change "much harder to distract" to "less distracted than AAO#". | 1 | Yes |
| 11 | The published comparison is unfair, and our hand-crafted score of 20.7 is lower | Move the published numbers into the related-work table, state that the hand-crafted result is lower, and drop the "same range" claim. | 1 | Yes |
| 15 | Report agent-level accuracy | Compute it from the stored predictions; the agent field is already in the result files. | 1 | Yes |
| 17 | Define CARMA; add missing DOIs and URLs | Edit; look up DOIs through Crossref. | 1 | Yes |
| 16 | Method diagram, example log, failure cases, related-work table | TikZ diagram, plus appendix pages with a real cascaded log and 3 failure cases. | 2 | Yes |

## Tier 2: small new runs (about 1 day, roughly $15–25 for GPT plus Mistral)

| # | Comment | What we do | Complexity | By 4 Jan? |
|---|---|---|---|---|
| 7 | Run DCS-1 on the cascades | `run.py --method dcs1 --variant cascade` for all 3 judges (about $0.5 for GPT). | 1 | Yes |
| 13 | Results without the correct answer | `--gt 0` for AAO#, DCS-1 and DCS on algorithm logs (about $3 for GPT). | 2 | Yes |
| 3 | Add DCS components one at a time | Prompt variants on top of AAO#: (a) the earliest-error definition, (b) the propagation warning, (c) JSON with probability, (d) K=5 list. That is 4 variants × 3 judges, about $2 for GPT. | 2–3 | Yes |
| 10a | Step-by-Step baseline on the same models | Already in the code (`--method sbs`). It uses many calls per log, about $5–10 for GPT. | 2 | Yes |
| 12a | Three runs per experiment | 2 more runs of the main GPT configurations (about $8). Mistral runs at temperature 0, so the reruns mainly confirm the numbers are stable. | 2 | Yes |

## Tier 3: needs a new design, other people or a larger budget (1–2 days each, risky)

| # | Comment | What we do | Complexity | By 4 Jan? |
|---|---|---|---|---|
| 4 | Errors are planted only after t*, so a prompt that prefers early steps looks good | **The most important comment scientifically.** (i) A cheap control: a position-prior baseline that always picks the earliest DCS candidate or an early step. (ii) A new variant that plants an independent error *before* t*. The gold label stays t*, because that error does not cause the failure. Needs new injection calls with ministral-8b. | 3 | Maybe: (i) yes, (ii) a stretch |
| 6 | Two people verify a sample of planted errors | 50 rewrites, 2 annotators, report agreement (kappa). The two new co-authors could be the annotators. | 2 | Only if the annotators are available by 2–3 Jan |
| 12b | Add a strong model | A full GPT-5.6-sol run, about $35–40. The 30-log pilot showed the AAO# vs DCS gap shrinking for this judge, so if we add it the paper must report this and drop the "lightweight only" framing. | 2 | Yes if the budget allows, a 1-day run |
| 10b | A2P, TRIAGE and DoVer prompts on the same models | Needs each paper's exact prompts or code. Re-implementing them risks unfair baselines. One of them (A2P) may be possible if its code is public. | 4 | Low |

## Tier 4: after 4 Jan (journal version or next cycle)

| # | Comment | Why later | Complexity |
|---|---|---|---|
| 5 | Errors that actually propagate | Needs consistent multi-step rewrites plus verification. This is a new benchmark component. | 4–5 |
| 14 | More datasets (Who&When Pro, TraceElephant) | Data adapters plus full reruns. He framed this as a journal requirement. | 5 |

## ARR policy check (aclrollingreview.org: cfp, qualifications and sustainable-reviewing pages, read 2026-12-30)

- Confirmed: the service contributor need not be an author, does about 5 reviews (at most 10, because one person can cover at most 2 submissions), and must vouch that the paper is ready for a top-tier venue. They must submit a registration form within 48 h of the deadline (by 6 Jan). Without one, the paper goes into a lottery.
- Confirmed: PhD holders, postdocs and faculty qualify with at least 2 publications in major CL venues or Findings. Industry and demo tracks do not count.
- Confirmed, with a nuance: "Your qualification as a service contributor must cover the track of the submission". Two publications in the ACL Anthology qualify a person for all tracks. Someone qualified only through external venues such as ICLR or NeurIPS counts for the tracks that match those venues' field. Interpretability and Analysis needs ACL Anthology publications or a matching external venue. OpenReview's qualifications checker shows which tracks a person qualifies for.
- Authors: the author list is frozen at submission (4 Jan). All authors need OpenReview profiles with ORCID, plus DBLP and ACL Anthology links where they have them, by 11 Jan. Papers in a clearly wrong track are desk-rejected.
- ACL 2027 is reachable only through the January cycle. The dates page lists no later cycle yet. ARR runs about 5 cycles a year, so the next one would feed later venues such as EMNLP 2027.

## Status update (2027-01-01)

Done, GPT-5.4-mini (spend about $6): #4 errors planted before t* (65 logs), #7 DCS-1 on the cascade, #13 runs without the correct answer,
#3 prompt ablation (+definition, +warning), #12a three runs. Result: DCS resists later errors but is drawn to earlier ones
as often as AAO# (64.6 vs 63.1%), so the paper is reframed as an analysis of position preferences.
Open: Mistral judges on the before-t* set (key limited to 2 requests/min), #6 human check, #10 other baselines, #5, #14.
