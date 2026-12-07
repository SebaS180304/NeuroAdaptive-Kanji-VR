# Pilot results

!!! note "Status"
    Final, 7 December 2026: all 24 visits, the final evaluation, the frozen exploratory analysis and a
    post hoc look at attention signals by condition. Only aggregates are reported here; no individual
    participant appears.

## What was run

- Six participants, three visits with the cap each (one per condition), plus a short fourth visit:
  **24 of 24 visits done**.
- **18 of 18 visits with the cap were valid**, six per condition, each condition in a different order
  and with a different kanji set for each participant.
- Sessions lasted 12–20 minutes inside VR; fitting the cap under the headset took about 30 minutes.

## Feasibility

| Pre-registered criterion | Target | Result |
| --- | --- | --- |
| Participants who complete the four visits | ≥ 80 % | 6 of 6 (100 %) |
| Cap fitting with the headset on | ≤ 35 min | ≈ 30 min |
| Multimodal sessions where the EEG counts in ≥ 60 % of the S7 windows | 2 of 3 per participant | 6 of 6 sessions (five at 100 %, one at 83 %) |
| Serious adverse events | 0 | 0 |
| Sessions stopped for cybersickness | reported | 0 |

The EEG path, session by session:

- eyes-closed alpha check passed in 18 of 18 sessions;
- the clock offset was measured and corrected in 17 of 18, all within 50 ms of spread (in one static
  session only 2 of the 5 taps were clear);
- eye artefacts were found and removed live by ICA in 17 of 18; the other session used the fallback rule
  by design;
- replaying each recording through the engine reproduced the live decisions.

## Accuracy by condition

| Condition | Sessions | S7, adaptive | S8, post-test | Block R, retention | Changes applied in S7 |
| --- | --- | --- | --- | --- | --- |
| Static | 6 | 105/120 (88 %) | 82/90 (91 %) | 76/90 (84 %) | — |
| Behaviour-adaptive | 6 | 113/120 (94 %) | 83/90 (92 %) | 77/90 (86 %) | 10 |
| Multimodal-adaptive | 6 | 107/120 (89 %) | 85/90 (94 %) | 77/90 (86 %) | 8 |
| All | 18 | 325/360 (90 %) | 250/270 (93 %) | 230/270 (85 %) | 18 |

- **S8** (15 trials with no help and no adaptation) is the measure comparable across conditions. In S7
  the adaptive conditions change help and environment during the block.
- **Retention** is 15 multiple-choice trials at the start of the next visit on the previous visit's set,
  counted in the condition in which the set was learned, one to five days later (all 18 sets).

## What the pilot shows so far

- **A ceiling effect.** Accuracy is high and similar in the three conditions. With five kanji per visit
  the task is easy for adults, and the rules had little room to act: 18 changes in 12 adaptive sessions.
- **The adaptations went unnoticed.** No participant used the hint button and none reported noticing a
  change. That is the aim of a peripheral change, but it limits what the assistance dimension can show.
- **The EEG works in the loop**, and rarely changed a decision: in the six multimodal sessions it changed
  an action once (it confirmed an overload response early). Otherwise it was neutral, or confirmed or
  vetoed when no action was possible.
- **One rule changed during the pilot**, with the supervisor's approval: once ICA is applied, discarding
  epochs with dense task sounds removed usable data, so it was relaxed from the third visits on. No action
  changed in the sessions that used it; the extreme case was not tested.

## Final evaluation

At visit 4, each participant wrote the reading and the meaning of the 15 kanji they studied and of 5
kanji never shown to anyone. Every answer was scored 0–2 (reading + meaning) blind to participant,
condition and visit; doubtful answers were marked partial and counted both ways.

| Measure | Studied (15 per person) | Never shown (5 per person) |
| --- | --- | --- |
| Mean score, 0–2 | 0.91 (range by person 0.67–1.33) | 0.00 |
| Meaning written correctly | 80 % | 0 % |
| Reading written correctly | 11 % | 0 % |
| “I know it” | 84 % | 0 % |

- **Learning above chance:** studied minus never shown = +0.91 (95 % CI 0.76–1.10), positive in all six
  participants. Counting partial answers as correct: +0.98 (0.79–1.21).
- The pre-test, in the same format, scored 0.02 on the same kanji.
- **By the condition in which each set was learned:** static 0.87, behaviour-adaptive 0.97,
  multimodal-adaptive 0.90.
- The portal's own scoring agreed with the blind scoring in 100 % of readings and 99 % of meanings
  (κ = 0.93); the official figures are the blind ones.

## Statistical analysis

Planned, frozen and declared before any final-evaluation answer was seen, as an exploratory deviation
from the descriptive protocol. With six participants the pilot is not powered to detect a difference
between conditions, and a non-significant result is reported as such.

| Question | Test | Result |
| --- | --- | --- |
| Learning above chance | Studied vs never shown, within person (Wilcoxon, n = 6) | p = 0.031, the smallest possible with six people; 6 of 6 positive |
| Any difference between conditions | Exact permutation test, 3!⁶ = 46 656 assignments, adaptive minus static | Post-test p = 0.60; retention p = 0.84; final evaluation p = 0.71 |
| | Friedman (Kendall's W) | Post-test p = 0.70 (W = 0.06); retention p = 0.96 (W = 0.01); final p = 0.35 (W = 0.18) |
| Each adaptive condition vs static | Wilcoxon, Holm correction | p = 1.00 after correction in every measure |
| Per trial, post-test | Mixed logistic model, participant and kanji as random effects, set and visit as fixed effects | Behaviour OR 1.15 (0.52–2.56); multimodal OR 2.70 (1.09–6.67) |

- The per-trial model is the only test that separates a condition from static. The person-level tests,
  which are the primary ones, do not confirm it; it is read as a hint for a future study, not as a result.
- **Smallest detectable difference** in the post-test, at 80 % power with six people: about 14
  percentage points. The observed differences were 1–3 points.
- **Forgetting** (post-test minus retention) was 7–9 points in every condition (Friedman p = 0.82) and
  did not depend on the days between visits (Spearman ρ = 0.15).
- **Order and set:** post-test accuracy by visit 89 %, 96 %, 93 % (Friedman p = 0.09, a possible
  practice effect, kept as a covariate); by set 94 %, 92 %, 91 % (p = 0.39).
- **Each applied change** (18: 12 assistance, 6 environment; 6 judged positive, 12 neutral): accuracy
  in the three trials after a change minus the three before was −0.02, against +0.02 after decisions
  with no change (permutation p = 0.58).

### EEG and the next trial (multimodal sessions)

In the six multimodal sessions, the EEG of each decision window (replayed from the recordings with the
pilot's rules; 111 window–next-trial pairs) did not predict the next S7 trial:

| Index | Next response time, per 1 z (95 % CI) | Next answer correct |
| --- | --- | --- |
| Engagement Index | +8 % (−11 to +31 %), p = 0.42 | no relation |
| Theta at Fz | −10 % (−21 to +2 %), p = 0.11 | slightly more errors after higher theta (11 errors in all) |

A link between higher theta and faster, less accurate answers appeared in two of six sensitivity
analyses only, and disappeared over all 18 visits (−3 %, p = 0.50). The pilot cannot confirm it. Live
and replayed windows agreed within 0.07 z except in one session.

## Attention signals by condition (post hoc)

Added after the learning results were known, as an exploratory question: **did attention hold better in
the adaptive conditions?** Each session's adaptive block (S7) is compared with the same person's
practice block (S6), which is identical in all conditions, so cap placement between visits does not
matter. Indices per 5 s epoch, from the recordings, in natural log; non-POOR epochs only.

| S7 relative to S6 | Static | Behaviour-adaptive | Multimodal-adaptive | Adaptive vs static, exact permutation |
| --- | --- | --- | --- | --- |
| Engagement Index, level | +3 % | −5 % | −3 % | p = 0.16 |
| Theta at Fz, level | 0 % | +8 % | +7 % | p = 0.29 |
| Workload θFz / parietal α, level | −4 % | −4 % | −6 % | p = 0.93 |
| θ/β, level | −3 % | +4 % | +2 % | p = 0.33 |
| Parietal α, change per minute of S7 | +25 % | −4 % | +7 % | p = 0.04 |
| Engagement Index, change per minute | +7 % | −1 % | +3 % | p = 0.27 |
| Response-time variability (CV), S7 | 0.61 | 0.64 | 0.70 | p = 0.27 |
| Share of each trial without interaction, S7 | 42 % | 60 % | 57 % | p = 0.005 |

- **No consistent difference.** Of 15 EEG comparisons (5 indices × level in S7, level in S8, slope in
  S7), one is below 0.05, about what chance alone produces. Excluding the 10 s after each environment
  or assistance change, or using the eyes-open baseline instead of S6, does not change this.
- **The one pattern worth testing:** in the static condition, parietal α rose during the block, a
  classic sign of attention drifting, while it stayed nearly flat in the adaptive conditions. The
  Engagement Index does not show the same pattern, and environment changes can move α by themselves.
- **Behaviour:** people spent more of each trial without interacting in the adaptive conditions, with no
  difference in response time; that can be thinking or drifting. Head turned away and sustained looks
  at distractors were absent in S6–S8 in every session, so they could not be compared.
- An epoch-level mixed model (participant as random effect, number of task sounds and environment level
  as covariates) points the same ways, but overlapping epochs make it anticonservative; the person-level
  permutation tests are the ones reported.

Declared: the intervals from visit 3 to visit 4 were 1–2 days in one group and about 4 days in the
other; the researcher saw the portal's automatic scoring on screen during visit 4; one answer was saved
with that automatic mark uncorrected, and was scored blind from what was written, like every other.

## Limitations and next steps

- Six participants; the protocol estimates 33, with dropout, for a powered within-subject study.
- Harder or longer content, or learners with attention difficulties, to move away from the ceiling.
- A causal filter, so that the live and the offline EEG cuts are identical.
- Letting the Learner Profile shape how the next session starts.
