# Research portal

The researcher's tool, in `dashboard/` (React 19, Vite, TanStack Query, Tailwind 4). It runs on the lab
PC at `http://127.0.0.1:5300`, served by nginx in Docker, and reads the backend's read-only `/research`
API. The only writes are the pre-test, the free-recall form of block R and the final evaluation.
Participants appear only by code.

Light and dark themes follow the operating system. Visual values (fonts, colours, spacing) come from the
project's validated design system; the portal ships its own fonts, so it works offline.

All screenshots on this page come from a demonstration instance with test participants (`T90`–`T92`)
and synthetic EEG, never from the pilot's database.

## Sessions

![Session list](assets/screenshots/portal_sessions_list_light.png)

Every session with its participant, condition, visit, status, number of trials and adaptations, accuracy
and data quality. Filters by participant, condition, status and date. The bar at the top counts
sessions per condition.

## Session view

![Session view, top: where the time went, adaptations, timeline](assets/screenshots/portal_session_view_trials_light.png)

One session rebuilt trial by trial:

- **Summary:** condition, visit, set, number of trials, and how many changes the system made and Unity
  applied.
- **Where the time went:** the duration of each stage, accuracy from S5 to S8, response time and its
  variability, head-away and hints.
- **Adaptations:** how many decisions, how many changed something, and the outcome of each change.
- **Timeline:** eight lanes on one time axis: stages, environment level (ESL), assistance level (LAL),
  trials, hints, peripheral events, head-away episodes and adaptation decisions with their cooldown.
  It can show the whole session or S7 only.
- **Export CSV** of the session.

Below the timeline, three tabs:

| Tab | What |
| --- | --- |
| Trials | Every trial with its type, kanji, ESL and LAL, response time, answer, idle and head-away time, hints, estimated state and action; the tutorial's trials are hidden by default |
| Adaptations | Every S7 decision: after which trial, estimated state, cause, confidence, the change, whether Unity applied it, the cooldown and the outcome. Decisions with no change can be shown too |
| Plan and execution | The planned trials of each block against those started and completed, with each block's seed, and where the session stopped |

![Adaptations tab](assets/screenshots/portal_session_view_adaptations_light.png)

![Plan and execution tab](assets/screenshots/portal_session_view_plan_light.png)

## Participants and Learner Profile

![Participant list](assets/screenshots/portal_participants_list_light.png)

The participant list shows the pre-test status, the number of sessions, the conditions, the last session
and its accuracy, and the researcher's notes.

![Learner Profile](assets/screenshots/portal_learner_profile_light.png)

Each participant's page holds the **Learner Profile**: a summary of the completed sessions in windows of
trials. It describes what happened, not the person:

- usual performance in practice (S6): response time per task type, accuracy, time looking away and
  time on room objects;
- what followed each kind of adaptation, with how many times it was held;
- trends across sessions, from three sessions on;
- the pre-test, and the kanji it replaced.

During the pilot the profile is computed after each session but, by design, does not change how the next
session starts.

## Pre-test

Registration and the kanji pre-test of visit 1. Any kanji the participant already knows is replaced from
the reserve before the first session.

## Data quality

Four blocks: the open projection errors by code (events that could not be turned into trials or
states), the verification checks, the errors to resolve one by one, and the sessions not projected.

## Live session monitor

![Live monitor during S7](assets/screenshots/monitor_s7.png)

`/monitor` follows the session in progress; `/monitor/<session id>` pins one. It is designed for the
second screen (1920 × 1080, and 1440 × 900 at least) and is **read-only**: nothing on it changes the
session, because from S4 to S8 nobody touches the PC. Each state carries a shape and a word, not only a
colour, and data that stops arriving shows as old ("No data for n s"), never as current.

| Panel | What |
| --- | --- |
| Top bar | Stage, clock since the start, session, participant code, condition, set and visit; one line for the only alert of the moment |
| Signal quality | One row per channel (Fp1, F3, Fz, F4, Cz, P3, Pz, P4): OK, Watch or Bad over the last 5 s, 60 Hz, RMS and the share over 100 µV; a channel excluded by the engine stays marked |
| Live indices | Engagement Index and theta at Fz. In S7, z against the learner's S6 with the normal range, the lead line and each decision; outside S7, a 20 s window. In the conditions where the EEG does not decide, the same reading with no decision marks |
| Channel traces | The eight filtered channels over the last 20 s, with a scale selector and the RMS of the last second |
| Adaptation decisions | Each decision with its estimated state, the EEG's effect, the action and the resulting levels |
| System | LabRecorder, `autorun`, the live process's heartbeat, the excluded channel, the S4 alpha check and the S3 sync |
| Events | The event stream, newest first; routine events in grey |

![Live monitor during the S4 baseline](assets/screenshots/monitor_s4_baseline.png)

The panels follow display-only switches in `backend/.env` (see [Settings](env.md)); none of them changes
an epoch, a window or a decision.
