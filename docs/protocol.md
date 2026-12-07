# Study protocol

The pilot that this system was built for. It tests **feasibility**: whether the closed loop, with live
EEG from a cap under a VR headset, runs end to end with real participants. It was not designed to show a
learning effect, and six participants cannot show one.

## Design

- **Within-subject**, three conditions: `STATIC`, `BEHAVIOR_ADAPTIVE` and `MULTIMODAL_ADAPTIVE`
  (see [Overview](index.md#the-three-conditions)).
- **Three kanji sets** (A, B, C) of five kanji each, matched with difficulty metrics. Each participant meets each condition once and
  each set once.
- **Order:** a 3 × 3 Latin square crosses visit, condition and set, so that no condition is always first
  or always paired with the same set.
- **Pre-test** (portal, visit 1): any kanji of the three sets that the participant already knows is
  replaced from a reserve of 20 kanji before the first session.

## Participants

- Six adults with no previous study of Japanese, recruited inside the host institute by an open
  invitation, unpaid.
- Written informed consent before visit 1, with the right to stop at any time.
- Identified only by a code. No name appears in the data, the portal or this repository.
- Split into two groups so that one cap could serve every visit within the pilot window.

## Visits

| Visit | With the cap | Condition and set | What happens |
| --- | --- | --- | --- |
| V1 | yes | from the Latin square | consent, pre-test, cap fitting, full session S1–S9 |
| V2 | yes | from the Latin square | block R on V1's set, full session (no tutorial) |
| V3 | yes | from the Latin square | block R on V2's set, full session (no tutorial) |
| V4 | no | — | block R on V3's set, final evaluation of all 15 kanji |

Visits are two to four days apart; V4 came one to four days after V3. The real intervals are recorded
and reported.

## Stages of a session

| Stage | What happens | Main data |
| --- | --- | --- |
| R | Block R, visits 2–4 (below) | Delayed retention |
| S1–S2 | Welcome and controls tutorial (tutorial on visit 1 only) | — |
| S3 | System check; five synchronisation taps on the cap at Cz | Offset between the EEG and the event clocks |
| S4 | Eyes-open and eyes-closed EEG baseline | Alpha check; fallback reference |
| S5 | Learning: each kanji's 3D object approaches, then its older forms, readings and pictographic story, and a guided assembly | Exposure, dwell |
| S6 | Guided practice, 15 trials | The learner's own reference (behaviour and EEG) |
| S7 | Adaptive retrieval, 20 trials, a decision after each answer | Decisions and their outcomes |
| S8 | Immediate post-test, 15 trials, no help and no adaptation, environment in focus mode | Immediate accuracy |
| S9 | Closing and summary | — |

Content, room, sequence and measures are the same in all three conditions. The only difference is
whether ESL and LAL can change in S7, and which data the engine may use (see
[Adaptation engine](adaptation.md)).

| S5, an object approaching | S8, the immediate post-test |
| --- | --- |
| ![S5: the object approaches](assets/screenshots/vr_s5_object.jpg) | ![S8: the immediate post-test](assets/screenshots/vr_s8_trial.jpg) |

## Block R: delayed retention

Unannounced, at the start of visits 2–4, on the previous visit's set, before any new learning:

1. **Free recall.** The participant says every kanji they remember; the researcher marks meaning and
   reading for each in the portal, without prompting. Marked with nothing means nothing recalled; never
   saved means not recorded.
2. **Yes/no recognition.**
3. **15 multiple-choice trials** on the previous set, in the same format as S8.

Retention is counted in the condition in which that set was learned.

## Final evaluation (visit 4)

At the end of visit 4, each participant takes a final evaluation in the portal, in person or, if needed,
remotely with verbal consent recorded:

- the **15 kanji they studied** and **5 kanji never shown** to anyone, declared to be about a third
  more complex than the studied ones;
- for each kanji, first a self-report (*No*, *Not sure*, *Yes*: do you know it?); with *Not sure* or
  *Yes*, the reading and the meaning are then written freely, in the same format as the visit-1 pre-test.
  The evaluation cannot be repeated or edited;
- the portal scores each answer when it is saved, as in the pre-test, and shows that score to the
  researcher. The score used in the analysis is a second one: after the last visit, every answer is
  re-scored 0–2 (reading and meaning) **blind** to participant, condition and visit, together with the
  pre-test answers. The never-shown kanji give the empirical chance level.

This evaluation was added during the pilot as a protocol amendment, approved in writing by the
supervisor before any visit 4.

## Pre-registered feasibility criteria

| Criterion | Target |
| --- | --- |
| Participants who complete the four visits | ≥ 80 % |
| Cap fitting with the headset on | ≤ 35 min |
| Multimodal sessions in which the EEG counts in ≥ 60 % of the S7 decision windows | 2 of 3 per participant |
| Serious adverse events | 0 |
| Sessions stopped for cybersickness | reported |

The analysis of the learning measures was planned, frozen and declared before any final-evaluation
answer was seen; see [Pilot results](results.md#statistical-analysis).

## Ethics and data handling

- The host institute has no ethics committee. The ethics protocol and the consent forms were approved in
  writing by the supervisor at MIRAI.
- All data stay on the **offline lab PC**: the database, the XDF recordings and the exports. The PC is
  disconnected from the network while the cap is on.
- Only pseudonymised per-trial tables and per-window EEG aggregates leave the PC, for the analysis. The
  raw EEG never does.
- This repository holds code, documentation, screenshots made with test participants only, and
  aggregate results. It holds no participant data.
- No vibration and no hover sounds in VR: both can contaminate the EEG.
