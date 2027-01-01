# Update email to Dr. Akhtar Jamil (draft)

**Subject:** CARMA paper: results of the experiments you asked for, and a reframed version

Dear Dr. Akhtar,

I ran the experiments from your comments, and I have attached the revised paper and an updated 11-minute video. The repository has all code and logs: https://github.com/umarfarooq478/traid-mas (branch ccr-3210b5ee-os04am).

The key result came from your comment 4. We planted the error *before* the decisive step instead of after it (65 logs, GPT-5.4-mini):

- DCS now names the planted error as often as the numbered baseline (64.6% vs 63.1%).
- DCS accuracy drops from 35.4% to 7.7%.
- So, as you suspected, its robustness to later errors was mostly a preference for early steps.

Because of this, I reframed the paper as an analysis paper for the Interpretability & Analysis track. The new title is *"Drawn to the Wrong Error: Position Preferences of LLM Judges in Multi-Agent Failure Attribution"*. The main claim is now that both judges are pulled toward planted errors, and the earliest-error prompt only changes which direction. We offer the two-sided test as a resource.

Other comments addressed:

- **#7:** DCS-1 on the cascade: distracted like the baseline (54.1%). So the ranked list is what shifts blame earlier.
- **#13:** Without the correct answer, the methods end up about equal (42.1 / 42.9 / 43.7%).
- **#3:** Ablation: the earliest-error definition gives most of the gain on clean logs; the propagation warning adds nothing.
- **#12:** Three runs of the main settings; the results hold.
- **Mistral judges on the before-step set:** same pattern (DCS names the earlier error in 55.4% and 60.0% of logs vs 61.5% and 55.4% for the baseline).

Still open:

- **#6 human check of the planted errors:** I suggest the two co-authors check 50 rewrites.
- **#10 other baselines, #5 propagating errors, #14 more datasets.**

Would you be comfortable vouching for a January 4 submission in this form, or should we target the next ARR cycle?

Best regards,
Umar

---

## WhatsApp (short)

Assalam o Alaikum Dr. Akhtar. I've emailed the revised paper and an updated 11-minute video. Your before-step check was decisive: DCS is pulled to earlier errors as much as the baseline is to later ones. So I reframed the paper as an analysis of position bias for the Interpretability track. Please let me know whether you'd vouch for Jan 4 or prefer the next cycle.
