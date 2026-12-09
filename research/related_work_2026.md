# Related work check (Dec 2026) and realignment for an ACL short paper

Date: 2026-12-09. Purpose: check whether the two planned contributions are still new, and adjust the framing.

- **A. Distraction:** a judge blames an injected later error; DCS resists.
- **B. Root resolution:** a deterministic lexical provenance graph re-ranks the judge's candidate list after the judge.

**How the papers were checked**
- **Read in full:** 18 arXiv papers. Their full text was downloaded through the arXiv export mirror and converted to text; the readers' notes quote the papers directly.
- **Seen only in search snippets:** the papers marked "snippet only" below. Open each one before citing it.

## 1. Papers read in full

Abbreviations: Alg = algorithm-generated logs; HC = hand-crafted logs; GT = ground-truth answer given to the judge; AAO = All-at-Once.

| arXiv | Name (venue) | Method | Graph | Injection / multi-error | Overlap A | Overlap B |
|---|---|---|---|---|---|---|
| 2612.08485 | When Should the Judge Be Asked? (Tracedown; cs.SE, 5 Dec 2026) | 11 deterministic rule detectors, lexical value-reuse links, walk back to the earliest flagged step; an LLM judge is called only when the rule score is below 0.8 | **Deterministic and lexical**: B depends on A if A's output value appears verbatim in B's input (identifiers, dates, sentences, numbers of 100 or more). Used **before** the judge | none | partial: numbered transcript and an "EARLIEST step, root not symptom" prompt; no injection | **close to strong.** Lexical provenance plus walk-back to root is already published. Their top-3 rerank policy (S6) *hurt* (Alg 22.2 vs 46.0) |
| 2611.14980 | CoLFA (Nov 2026) | Deterministic handoff and step expansion plus cross-referenced content, then **1 LLM call** | **Deterministic and lexical**: recurring numbers, identifiers and text, IDF-filtered, excluding task-given content. Used **before** the judge | none | partial: single call, origin-vs-propagation guidance, "earliest decisive mistake" | **partial to strong** on the mechanism |
| 2611.38588 | SIRCA (Nov 2026) | Feedback attribution graph, origin/propagation/manifestation roles, static interventions; many calls | **Hybrid**: shared numbers and artifacts (files, URLs) plus LLM-scored edges; origin strength discounted by inherited propagation. Before/inside the decision | own 50-log multi-root wireless set; no injection | partial: origin/propagation roles, ranked list | **closest in spirit** (lexical links plus downstream discount), but LLM-scored and not a post-judge re-ranker |
| 2608.29646 | **DuoTrace** (Oct 2026; arXiv 2608.29646 is DuoTrace, not a paper titled "Cascade Failure Attribution") | Trained Tree-LSTM VAE anomaly filter keeps the top 20% of nodes, then any LLM judge | Invocation tree (deterministic) plus a learned anomaly score; before the judge | none | partial (motivation: "distraction from redundant … details") | partial |
| 2610.11600 | EMFA (AAAI-27 line) | LLM producer–consumer dependency graph, propagation and loop branches, counterfactual verifier | LLM-built; before the verifier | none | partial (symptom vs propagation carrier, earliest decisive error) | partial |
| 2610.18780 | BLADE (Oct 2026) | Jev relations, audit of information use, blame graph as hints for AAO | LLM-built; before the judge | evaluates on Who&When Pro (single injection) | partial ("first decisive error … not a later symptom") | partial |
| 2608.24361 | Adaptive Influence Graphs (Aug 2026) | Agentic LLM graph builder, critic, agentic reader | LLM-built; before the decision | none | none | partial |
| 2609.04749 | DCFA (EMNLP 2026) | Global LLM dependency graph plus local counterfactual search; needs GT | LLM-built | multi-error, but decisive error = **largest-reduction** step, *not* the earliest (conflicts with our definition) | partial | partial |
| 2610.01256 | DeFA (Oct 2026) | LLM-induced protocol plus semantic dependency and propagation graphs, adjudicator; 8.73 calls/log | LLM-built | none | none | partial |
| 2610.13105 | SOAP (Oct 2026) | Spectral hidden-state scores plus attention dependency graph pushing blame upstream | attention-based | "downstream contamination" (inherited, not independent errors). Their "earliest of top-5" heuristic gets only 21.2 on Alg | partial | partial |
| 2605.07509 | MASPrism (May 2026) | Prefill NLL and attention from symptom to source, small LM | attention-based | none | none | partial |
| 2608.10646 | ASCon (Aug 2026) | Supervised GNN; its top-k list plus step IDs fed to a judge | learned; before the judge | none | none | partial. Its prompt adds step IDs, which mixes in our numbering effect |
| 2607.07989 | Who Broke the System? (COLM 2026) | Judge plus 3 evaluators, LoRA fine-tune | none | none | partial ("misattribute downstream symptoms") | none |
| 2606.03467 | StepFinder (KDD 2026) | Supervised embedding scorer with an early-position bias | none | none | none | none |
| 2609.13463 | Continual Search (Scale AI) | Agentic multi-turn judge | none | none | partial (prompt: "terminal error is only a symptom") | none |
| 2610.17747 | Auditing Failure Attribution (Purdue) | Audit: cue-only predictors, cue following | none | **adds benign text after the error** ("Task continued"); judges mostly robust, fine-tuned judges move late | **partial; closest experimental design** (but benign content, not a 2nd error; not Who&When) | none |
| 2607.09996 | Who&When Pro (NeurIPS 2026 D&B) | 12,326 traces, **one** injected error per run; GPT-5.4 72.3 step acc. (text) | none | single injection | none (no 2nd error) | none |
| 2603.25001 | MP-Bench | Multi-annotator ranked ground truth; experts disagree on the step often | none | — | none, but it challenges the single-decisive-step label | none |

### Snippet only, to verify before citing
- **"One Reflex, Two Answers"** (Scavotto, MAKE 2026, doi 10.3390/make8090275). Reported finding: with injected faults, judges "blame the step that produced the result". This is potentially **strong overlap with A**; it **must be read** (MDPI is blocked here).
- Aegis 2509.14295 (ICLR 2026, injection for training data)
- TRAIL 2505.08638 (multi-error traces)
- AgentDebug 2509.25370
- LongRCA 2608.15242
- FALAT 2606.00765
- Knowledge-based zero-replay 2606.14805
- Provenance survey 2606.04990
- Tyen et al. 2311.08516 and ProcessBench 2412.06559 (support the earliest-error definition)

## 2. What this means

### Claim A (distraction): still novel as an experiment
- **Not done in any paper read:**
  - injecting a second, root-independent error after the decisive step
  - measuring how often the judge blames it
  - comparing prompt designs on that test with a numbered control
- **Closest designs:**
  - Auditing Failure Attribution adds benign continuation text.
  - Who&When Pro injects one error.
- **Unverified risk:** "One Reflex, Two Answers". Read it first.
- **Wording that is no longer new:** many papers now use "earliest decisive error, not a symptom" (CoLFA, Tracedown, BLADE, EMFA, Continual Search). So "our prompt says earliest" is not new. The new part is the **controlled measurement** of distraction and the result that the prompt design, not numbering, controls it.
- **Numbering:** others feed step IDs (ASCon, BLADE, CoLFA, Tracedown). AIG shows that formatting alone adds more than 20 points. **No one isolates numbering**, so our 16–19-point ablation is a useful supporting finding.

### Claim B (lexical provenance re-ranking): mechanism already published, placement is not
- Tracedown (2612.08485) and CoLFA already use deterministic verbatim value reuse. SIRCA discounts candidates that inherit errors.
- **What remains new:**
  - provenance applied **after** the judge
  - used to re-rank the **judge's own scored candidate list**
  - judge-agnostic, at zero extra LLM calls
- **A reviewer can fairly say "lexical walk-back = Tracedown".** B only stands if:
  1. it improves accuracy significantly over DCS top-1 on every judge;
  2. it beats "earliest candidate" (Tracedown already breaks ties toward earlier steps; SOAP's earliest-of-top-5 got 21.2);
  3. it is shown as a plug-in on at least one other method's candidate list.
- Tracedown's own post-judge top-3 re-rank (S6) *lost* about 24 points. That is a useful contrast, and a warning.

### Absolute accuracy: the biggest new risk
Recent training-free methods report **Alg step accuracy of about 50–59%** on Who&When:

| Method | Judge | GT | Alg step acc. (%) |
|---|---|---|---|
| CoLFA | GLM-5.3 | yes | 54.8 |
| AIG | Opus-5 | no | 55.2 |
| DCFA | DeepSeek-R1-671B | yes | 53.2 |
| DuoTrace + CORRECT | — | not stated | 58.7 |
| DeFA | — | not stated | 52.7 pooled |

- **Ours:** DCS gets **40.5%** with a 14B judge.
- **AAO baselines with GPT judges in these papers:** GPT-4o 11.9–15.9; GPT-5 15.9–18.5. So our reproduction is in line.

A reviewer will compare absolute numbers. **We cannot sell DCS as a state-of-the-art attribution method.** The paper must be framed as an **analysis / evaluation paper** (a protocol and a failure mode), with the method as a light, cheap fix. Absolute numbers must be reported honestly next to the strongest published numbers.

### Definition conflict
DCFA defines the decisive error as the largest-reduction step, not the earliest, and MP-Bench shows annotators disagree. The paper needs one sentence justifying the earliest-error definition: it is Who&When's own definition and that of Tyen et al. / ProcessBench.

## 3. Realigned framing for a 4-page ACL short

**Working title:** *Blamed for the Wrong Error: Measuring and Reducing Distraction in LLM Failure Attribution*

1. **Main contribution (A): a distraction test.**
   - CARMA-Cascade protocol: one independent later error injected after t\*.
   - Distraction rate, with pre-injection and chance levels.
   - Run on 2–3 GPT judges plus ministral-14b, and on **at least one recent single-call method** (a CoLFA-style or Tracedown-style prompt) to show the problem is general, not only in the 2025 AAO prompt.
   - Supporting finding: numbering alone is worth 16–19 points, so all methods are compared on numbered logs.
2. **Secondary contribution (B): a post-judge provenance re-ranker** (only if it passes the bar in §2), positioned against Tracedown, CoLFA and SIRCA.
   - If it does not pass: report as a one-line negative result. Explain the over-confidence cause, and give the contrast with Tracedown S6.
3. **Cut:** BS, rollback/RTR, hand-crafted logs (one line), most reproduction detail.

## 4. Experiments this implies (in priority order)

1. **Read "One Reflex, Two Answers"** (user to download; MDPI is blocked here) and adjust A's claims.
2. **GPT judges:** AAO, numbered AAO, DCS on original and cascaded logs. 2–3 runs each.
3. **"Earliest-error one-line" control:** numbered AAO plus one sentence ("pick the earliest error; later errors may be consequences"). This is the key test of whether DCS is more than a prompt line.
4. **A recent-method prompt on the cascade set** (CoLFA-style single call) → distraction rate.
5. **Propagating injection variant:** the injected error reuses the root's output, so CARR's root-vs-symptom job is actually tested.
6. **Redesigned B:**
   - Freeze the design before scoring, or use a held-out split.
   - Report against DCS top-1, earliest-candidate, temporal-graph and a Tracedown-style walk-back.
7. **Optional external validity:** apply the cascade injection to a Who&When Pro subset.

## 5. New citations to add (all read in full above)
2612.08485, 2611.14980, 2611.38588, 2608.29646, 2610.11600, 2610.18780, 2608.24361, 2609.04749, 2610.01256, 2610.13105, 2605.07509, 2610.17747, 2607.09996, 2603.25001. Also the snippet-only items, once verified.
