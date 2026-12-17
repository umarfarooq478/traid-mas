# ARR submission plan for the CARMA short paper (January 2027 cycle, aimed at ACL 2027)

Sources, read on 17 Dec 2026:
- aclrollingreview.org/cfp
- aclrollingreview.org/authors
- aclrollingreview.org/dates

Nothing here has been run. This is the plan only.

## 1. Dates (January 2027 cycle)

| What | Date |
|---|---|
| Submission site opens (about 2 weeks before the deadline) | about 21 Dec 2026 |
| **Submission deadline** (PDF and author list become final) | **4 Jan 2027** |
| Metadata, Responsible NLP checklist and service contributor form | 6 Jan 2027 (48 h grace) |
| OpenReview profile with ORCID for every author | 11 Jan 2027 at the latest (the submitting author needs one *before* 4 Jan) |
| Reviews due | 6 Feb 2027 |
| Author response | 14–20 Feb 2027 |
| Meta-reviews released | 9 Mar 2027 |
| Cycle ends | 12 Mar 2027 |
| **ACL 2027 commitment deadline** | **15 Mar 2027** |

- The deadline time zone is not on the dates page; check it on the OpenReview cycle page.
- ARR advises submitting at least one hour early.
- ARR reviews can be committed to a venue for up to 6 months after the meta-review.

## 2. Hard rules that lead to desk rejection, and our status

| Rule | Our status | Action |
|---|---|---|
| ACL official style; templates from other conferences are not allowed | The paper is in the ICLR style | Port it to `paper_acl/` using the ACL Overleaf template; reuse `make_short.py` |
| Short paper: at most 4 pages of content; Limitations not counted; unlimited references | ICLR version is about 4 pages | Re-fit in the two-column layout |
| A section titled **"Limitations"** after the conclusion, before the references, with no new results in it | Our limitations are in Appendix B | Move it and rewrite it as soundness caveats only |
| Appendices after the references, in **double-column** format | Ours are single-column (ICLR) | Reformat |
| Related work must be in the main text, not only in an appendix | OK | Keep a compressed paragraph in the main text |
| Two-way anonymity: no names or affiliation; repo links must be anonymised (e.g. Anonymous GitHub); no Dropbox or Drive | The GitHub repo name identifies the author | Use an anonymous repo mirror or an anonymised zip in the supplementary material |
| No "hallucitations" | 24 references checked; 8 have venues, 16 are arXiv | Re-check every entry before submission |
| Responsible NLP checklist must be correct and complete | Not started | See section 4 |
| No prompt-injection or hidden text | OK | Nothing to do |
| No dual submission to archival venues while under ARR review (4 Jan to 9 Mar) | ICLR workshop deadline is 1 Feb | Only submit there if that workshop is **non-archival**; otherwise drop it |
| Paper must meet the quality bar (two chairs can now desk-reject without review) | Depends on the GPT results | See section 6 |

## 3. Scope and framing changes the CFP forces

- **The "LLM agents" track is gone.** ARR says agent papers must make "a concrete contribution to the computational processing of natural language".
  - Frame the paper as **LLM-as-judge analysis of long natural-language interaction logs**.
  - Area choice:
    - First: **Resources and Evaluation**, because CARMA-Cascade is a test resource and DR is a metric.
    - Second: **Interpretability and Analysis of Models for NLP**.
  - Contribution types:
    - "NLP engineering experiment"
    - "Data resources" (CARMA-Cascade)
    - "Publicly available software"
- **"A short paper is not a shortened long paper."** It needs one small, focused contribution.
  - Our current four contributions read like a long paper.
  - For the short version:
    - One claim: *scored candidate lists (DCS, with optional CARR re-ranking) resist a planted downstream error that pulls a standard judge late.*
    - Support: numbering control, DCS, CARR, and the cascade test with DR.
    - Hand-crafted logs and calibration go to the appendix.
- **Contemporaneous work.** Anything posted after about 4 Oct 2026 is contemporaneous; we must cite it but need not compare experimentally.
  - Contemporaneous: Tracedown, CoLFA, SIRCA, EDGE, BLADE and EMFA.
  - Not contemporaneous, so a stated comparison is needed:
    - DCFA (EMNLP 2026)
    - AIG (Aug 2026)
    - the Aug–Sep 2026 cascade paper (DuoTrace)
  - Table 3 (published numbers) covers these, with a caveat that the judges differ.
- **Negative results are explicitly welcome.**
  - The original CARR null result (v0) can stay in the appendix as an honest ablation.
- **AI writing and coding assistance must be disclosed** in the checklist, with details in Acknowledgements (added at camera-ready).
  - Our use covers ACL categories (c) literature search, (d) low-novelty text, and coding help.
  - Category (e), new ideas, applies if the CARR or DCS idea came from an AI suggestion.
  - Disclose honestly. The authors remain responsible for every number.
- **Preprint choice.** Tick "no non-anonymous preprint" (no arXiv until 9 Mar).
  - This gives priority for borderline papers and makes the paper eligible for anonymous-paper awards.

## 4. Forms (from the authors page)

### Due at submission (4 Jan, metadata until 6 Jan)

1. **Main submission form** (OpenReview, `aclweb.org/ACL/ARR/2027/January`). It holds:
   - title, abstract, author list (final at the deadline), PDF (final at the deadline)
   - area and contribution types
   - preprint status
   - **designated service contributor** nomination
   - "concurrent submissions" field (only if related papers by the same authors are under review)
   - optional supplementary software zip and data zip, both anonymised
   - opt-in consent for the review metadata dataset
   - resubmission fields (link, explanation of revisions): not applicable to us
2. **Responsible NLP Checklist.** This is now a *separate* form in the author console and appears after a first submission.
   - It skips sections that do not apply.
   - Due within 48 h.
   - It is published with accepted papers.
   - Answers we will need:
     - artifacts used and their licences (Who&When; the Mistral and GPT APIs)
     - artifacts created and their licence (CARMA-Cascade, code)
     - compute and API cost
     - number of runs and seeds
     - statistics reported (bootstrap CI, McNemar, Holm)
     - no human subjects, so no IRB
     - AI-assistance disclosure
3. **Service contributor registration form.** It is filled by the nominated contributor in their "contributor console", within 48 h.
   - Without a qualified contributor, the paper goes into a **review lottery**, and papers not drawn are desk-rejected.
   - The contributor must be a *qualified* reviewer, chair or senior chair.
   - The CFP links a reviewer-qualifications page, which I have not read. It usually requires prior \*ACL publications, so a first-time student author is unlikely to qualify.
   - **Ask your supervisor or a co-author with \*ACL papers.**
   - That person must vouch the paper is "ready for consideration at a top-tier conference", must review up to 5 papers, and can cover at most 2 submissions.
4. **OpenReview profile for every author.** It needs:
   - ORCID, affiliation history, career status, emails, conflicts
   - DBLP and ACL Anthology links if the author has prior papers
   - date of birth

   Every author must have one within 1 week; the submitting author must have one before submitting. Email verification takes time, so do this now.

### Later in the cycle

5. **Author response:** one general response plus one per review, at most 5,000 characters each, text only, no links (a link means desk rejection). Small new experiments are allowed only if a reviewer asked for them.
6. **Review issue report:** flags a review for issue types I1–I12. Use it only for real negligence.
7. **Meta-review issue report:** for procedural problems.
8. **Commitment form:** ACL 2027's form; give the OpenReview forum URL by 15 Mar.
9. **Camera-ready:** includes the final version of the checklist.
10. **Resubmission form**, only if we revise for a later cycle:
    - link to the previous version
    - explanation-of-revisions PDF
    - same or new reviewers
    - same or new AC

## 5. What I need from you, and where it goes

Drop one JSONL file per (judge, split, method) here:

```
results/<model-id>/orig_alg_<stem>_gt1_L0.jsonl      # 126 Who&When algorithm logs
results/<model-id>/orig_hand_<stem>_gt1_L0.jsonl     # 57 hand-crafted logs
results/<model-id>/cascade_alg_<stem>_gt1_L0.jsonl   # 111 CARMA-Cascade logs
```

`<stem>` is one of the following:

| Stem | Method | Notes |
|---|---|---|
| `aao` | official AAO | |
| `aao_idx` | numbered AAO | |
| `aao_idx_early` | numbered AAO with the earliest-step sentence | optional control |
| `dcs1` | DCS with K=1 | |
| `dcs` | DCS with K=5 | `candidates` must be included |
| `carma` | DCS + the new CARR | the final re-ranked answer goes in `step` and `agent` |

One line per log. The same fields as the existing Mistral files, for example `results/ministral-14b-latest/orig_alg_dcs_gt1_L0.jsonl`:

```json
{"tid": "alg/1", "T": 6, "gold_agent": "Excel_Expert", "gold_step": 0,
 "agent": "Excel_Expert", "step": 0, "extra_error_steps": [],
 "candidates": [{"step": 0, "agent": "Excel_Expert", "p": 0.85, "kind": "origin"}, ...]}
```

- In cascade files, `tid` is `alg-cas/N` and `extra_error_steps` lists the planted step.
- Then add each judge to `paper_short/judges.json`:

  ```json
  "gpt5mini": {"model": "<exact model id = folder name>", "short": "GPT-5-mini", "main": true}
  ```

- Also send a small `carma_config.json` with the final CARR settings: γ, β, how p̃ was calibrated, and the provenance-graph settings. The method section must describe exactly what was run.
- The aggregate files `results/master_runs.json`, `results/quoted_numbers.json` and `results/extra_analysis.json` are regenerated from these files; you do not hand-edit them.

## 6. Steps (in order)

1. **Today to about 21 Dec.**
   - All authors create OpenReview accounts with ORCID.
   - Decide the service contributor and confirm they qualify.
   - Open the submission site once it is live and look at the forms.
2. **Port to the ACL template** (`paper_acl/`, no results needed yet).
   - two-column format
   - Limitations section
   - optional "Ethical considerations"
   - double-column appendix
   - anonymised everything
   - one-claim short-paper framing
   - area wording aimed at NLP
3. **Freeze the CARR design before scoring.** Write the γ, β and calibration choice in the paper first, so it is not tuned on the test set.
4. **You deliver the GPT JSONL files**, ideally by about 28 Dec so there are 6 days left.
5. Run `make_short.py`, then:
   - fill the TBD sentences
   - resolve the 5 `\chk` notes
   - rewrite claims to match the real numbers, including CARR if it is null again
6. Build the anonymised supplementary zip: code, prompts, CARMA-Cascade, JSONL outputs, and a README stating AI-assisted coding.
7. Pre-submit check against ARR's desk-reject checklist (page count, Limitations, anonymity, references, checklist).
8. **Submit by 3 Jan.** Complete the checklist and the contributor form by 6 Jan, and all author profiles by 11 Jan.
9. After the reviews:
   - Respond on 14–20 Feb.
   - On 9 Mar, decide whether to commit to ACL 2027 (by 15 Mar), commit to an ACL 2027 workshop, or revise and resubmit.

**If the GPT results cannot arrive before about 1 Jan, do not rush.** Take the next ARR cycle; EMNLP 2027 usually uses a spring cycle. A weak first submission keeps its reviews attached to every resubmission.
