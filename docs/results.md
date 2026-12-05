# Pilot results

!!! note "Status"
    Preliminary, as of 5 December 2026: the 18 visits with the cap and the first group's visit 4. The
    second group's visit 4, the final evaluation and the statistical analysis are added after
    8 December. Only aggregates are reported here; no individual participant appears.

<!-- PM: update after V4 of group B (7 Dec) and after the blind grading and the analysis (8 Dec). -->

## What was run

- Six participants, three visits with the cap each (one per condition), plus a short fourth visit.
- **18 of 18 visits with the cap were valid**, six per condition, each condition in a different order
  and with a different kanji set for each participant.
- Sessions lasted 12–20 minutes inside VR; fitting the cap under the headset took about 30 minutes.

## Feasibility

| Pre-registered criterion | Target | Result |
| --- | --- | --- |
| Participants who complete the four visits | ≥ 80 % | 3 of 6 so far; 3 of 6 on 7 Dec |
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
| Static | 6 | 105/120 (88 %) | 82/90 (91 %) | 64/75 (85 %) | — |
| Behaviour-adaptive | 6 | 113/120 (94 %) | 83/90 (92 %) | 64/75 (85 %) | 10 |
| Multimodal-adaptive | 6 | 107/120 (89 %) | 85/90 (94 %) | 67/75 (89 %) | 8 |
| All | 18 | 325/360 (90 %) | 250/270 (93 %) | 195/225 (87 %) | 18 |

- **S8** (15 trials with no help and no adaptation) is the measure comparable across conditions. In S7
  the adaptive conditions change help and environment during the block.
- **Retention** is 15 multiple-choice trials at the start of the next visit on the previous visit's set,
  counted in the condition in which the set was learned: 15 of 18 sets so far (the last set of the
  second group is measured on 7 December).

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

<!-- PM: fill on 8 Dec, after the blind grading. Aggregates only. -->

To be added after the blind grading of 8 December 2026: studied against never-shown kanji, and the 15
studied kanji by condition.

## Planned analysis

Frozen before any final-evaluation answer was seen, and declared as an exploratory deviation from the
descriptive protocol:

1. **Learning against chance:** studied against never-shown kanji in the final evaluation, scored 0–2.
2. **Conditions within each person:** an exact permutation test over every assignment of conditions
   within participants, the Friedman test, and planned contrasts against the static condition with Holm
   correction.
3. **Per trial:** mixed models with the participant as a random effect.
4. **EEG:** descriptive, over all 18 recordings replayed with the same rules.

Every result is reported with its effect size and confidence interval. With six participants the pilot is
not powered to detect a difference between conditions, and a non-significant result is reported as such.

<!-- PM: results of the analysis go here on 8 Dec. -->

## Limitations and next steps

- Six participants; the protocol estimates 33, with dropout, for a powered within-subject study.
- Harder or longer content, or learners with attention difficulties, to move away from the ceiling.
- A causal filter, so that the live and the offline EEG cuts are identical.
- Letting the Learner Profile shape how the next session starts.
