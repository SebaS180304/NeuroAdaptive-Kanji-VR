<p align="center">
  <img src="docs/assets/andon_icon_light.svg" width="96" alt="NeuroAdaptive VR icon: a paper andon lamp with two eyes">
</p>

<h1 align="center">NeuroAdaptive VR</h1>

<p align="center">
  A virtual-reality kanji lesson that adapts its environment and its help to the learner's attention,<br>
  using behaviour and, optionally, live EEG.
</p>

<p align="center">
  <img alt="Unity 6000.5" src="https://img.shields.io/badge/Unity-6000.5-14171C?logo=unity&logoColor=white">
  <img alt="Meta Quest 2" src="https://img.shields.io/badge/Meta%20Quest-2-0B6A73?logo=meta&logoColor=white">
  <img alt="FastAPI" src="https://img.shields.io/badge/FastAPI-backend-0B6A73?logo=fastapi&logoColor=white">
  <img alt="PostgreSQL 16" src="https://img.shields.io/badge/PostgreSQL-16-0B6A73?logo=postgresql&logoColor=white">
  <img alt="React 19" src="https://img.shields.io/badge/React-19-0B6A73?logo=react&logoColor=white">
  <img alt="Lab Streaming Layer" src="https://img.shields.io/badge/EEG-LSL%20%2B%20AURA%208%20ch-F2A93B">
  <img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-14171C">
  <img alt="Pilot study" src="https://img.shields.io/badge/pilot-6%20participants%2C%2024%20visits-F2A93B">
</p>

<p align="center">
  <img src="docs/assets/screenshots/vr_room_esl_high_s7.jpg" width="49%" alt="The VR room at high environmental stimulation, during an adaptive retrieval trial">
  <img src="docs/assets/screenshots/vr_room_esl_low.jpg" width="49%" alt="The same room at low environmental stimulation">
</p>
<p align="center"><sub>The same room at high (left) and low (right) environmental stimulation. The engine moves this level, and the level of help, one step at a time.</sub></p>

## What it is

Many students find it hard to stay focused on an academic task, with or without a formal diagnosis. A
static lesson gives everyone the same distractions and the same help. NeuroAdaptive VR is a research
prototype that changes two things, trial by trial, while the learner studies kanji in a traditional
Japanese room:

- **Environmental stimulation (ESL):** how much the room moves and shows at the edge of the view.
- **Learning assistance (LAL):** how much help the learner gets during the task.

The kanji themselves never change, so that any effect can be attributed to supporting attention.
Every decision is made by explainable rules, stored with its reason, and judged afterwards by its outcome.

The study compares three conditions, each one a full visit:

| Condition | What adapts the lesson | EEG |
| --- | --- | --- |
| Static | nothing | recorded only |
| Behaviour-adaptive | behaviour: pace, accuracy, idle time, head turned away, glances at distractors | recorded only |
| Multimodal-adaptive | behaviour, with the EEG confirming, vetoing or leading a change | used live |

It was built and piloted at Mirai Innovation Research Institute (MIRAI), Osaka, from August to December 2026, with MIRAI's 8-channel AURA EEG cap.

## How it works

<p align="center">
  <img src="docs/assets/pipeline.svg" width="100%" alt="Pipeline: learner in VR, Unity client, FastAPI backend, PostgreSQL and the research portal; the EEG path goes from the AURA cap over Lab Streaming Layer to LabRecorder and a live EEG process that writes epochs to the database">
</p>

1. **Unity** runs a nine-stage session (S1–S9): orientation, a system check with synchronisation taps,
   an EEG baseline, learning (S5), guided practice (S6), 20 adaptive retrieval trials (S7), an immediate
   post-test (S8) and a closing stage.
2. Every event goes to the **backend** over a WebSocket. After each S7 answer the backend estimates the
   learner's state over the last three trials (stable, disengaged, overloaded or underchallenged) against
   the learner's own S6 practice, and a rule moves ESL or LAL by at most one step.
3. In the multimodal condition, a **live EEG process** on the same PC reads the cap over Lab Streaming
   Layer, cuts 5 s epochs, removes eye artefacts with ICA, and turns the Engagement Index and frontal theta
   into z-scores against S6. The EEG can confirm, veto or lead a decision; with a poor signal the engine
   falls back to behaviour alone.
4. **LabRecorder** keeps the raw recording (XDF). After the session, a script re-cuts it, replays the
   engine on it and runs SQL checks.
5. The **research portal** shows every session, decision and outcome, and a **live monitor** follows the
   session on a second screen without being able to change anything.

<table>
  <tr>
    <td width="50%"><img src="docs/assets/screenshots/vr_s5_derivation.jpg" alt="Learning stage: the kanji for bamboo and its older forms"></td>
    <td width="50%"><img src="docs/assets/screenshots/vr_s7_hint.jpg" alt="Adaptive retrieval: a reading question with a pictographic hint"></td>
  </tr>
  <tr>
    <td><sub><b>S5, learning.</b> Each kanji grows out of the object it comes from, through its older forms.</sub></td>
    <td><sub><b>S7, adaptive retrieval.</b> A reading question with the pictographic hint, one of the levels of help.</sub></td>
  </tr>
</table>

## Research portal and live monitor

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/screenshots/portal_session_view_trials_dark.png">
  <img src="docs/assets/screenshots/portal_session_view_trials_light.png" alt="Session view: where the time went, the adaptations and their outcome, and the timeline of the session">
</picture>
<p align="center"><sub>Session view: where the time went, each adaptation with its outcome, and an eight-lane timeline. Data from a demonstration session.</sub></p>

<p align="center">
  <img src="docs/assets/screenshots/monitor_s7.png" alt="Live session monitor during S7: signal quality per channel, live indices, adaptation decisions, the eight filtered channel traces and the event console">
</p>
<p align="center"><sub>The live monitor during S7 on the 1920 × 1080 second screen: signal quality per channel, the live indices with each decision, the eight channel traces and the event console.</sub></p>

More screens, including the Learner Profile, are on the [portal page](docs/portal.md).

## Pilot study

A within-subject pilot with six adults with no previous study of Japanese, from 26 November to
7 December 2026. Each participant did three visits with the cap, one per condition and kanji set in a
Latin-square order, and a short fourth visit without the cap for delayed retention and a final
evaluation. Participants are identified only by code, and all their data, including the raw EEG, stays
on the offline lab PC.

All 18 visits with the cap were valid. In every multimodal session the EEG counted in at least 83 % of
the decision windows (100 % in five of six), above the pre-registered 60 %. Accuracy was high in all
three conditions (immediate post-test 91–94 %), a ceiling effect that leaves little room for the
adaptation to act. The pilot was designed to test feasibility, not to show a learning effect.
All six participants learned the kanji well above chance (final evaluation, blind-scored), while no
difference between conditions could be detected with six people. Details in
[Pilot results](docs/results.md).

## Repository layout

| Folder | Contents |
| --- | --- |
| [`unity-client/`](unity-client/README.md) | Unity 6000.5.10f1 project for Meta Quest 2 over Link, with its Editor test harness |
| [`backend/`](backend/README.md) | FastAPI, SQLAlchemy 2.0 and Alembic; the adaptation engine (`app/adaptation/`) and the EEG path (`app/eeg/`); pytest |
| [`dashboard/`](dashboard/README.md) | Research portal and live monitor (React 19, Vite, TanStack Query, Tailwind 4); Vitest and Playwright |
| [`database/`](database/README.md) | Generated `schema.sql`, entity-relationship diagram, event contract and the read-only checks |
| [`tools/`](tools/README.md) | Offline kanji content tools (difficulty metrics, seed SQL), in their own container |
| [`docs/`](docs/index.md), `mkdocs.yml` | The documentation site |
| `docker-compose.yml` | PostgreSQL 16, backend, portal (nginx) and pgAdmin, all on `127.0.0.1` |

## Getting started

```bash
cp backend/.env.example backend/.env
docker compose up -d --build
docker compose exec backend alembic upgrade head
(cd dashboard && npm ci && npm run build)          # the portal is served on http://127.0.0.1:5300
docker compose exec backend python -m pytest -q    # tests run inside the container
```

Then open `unity-client/` in Unity Hub. The EEG path runs on the PC, not in Docker, because Lab
Streaming Layer is local. The full setup, from a clean Windows PC to a recorded session, is in
[Install from scratch](docs/install.md) and [Running a session](docs/session.md).

## Documentation

The documentation site in [`docs/`](docs/index.md) is written for whoever has to install, run or extend
the system:

| Page | What it covers |
| --- | --- |
| [Overview and architecture](docs/index.md) | Components, data flow, where things are |
| [Study protocol](docs/protocol.md) | Conditions, visits, stages, measures, ethics and data handling |
| [Install from scratch](docs/install.md) | Docker stack, portal, the PC side of the EEG path, Unity, AURA, LabRecorder |
| [Running a session](docs/session.md) | Before, during and after a visit; `autorun`; the live monitor |
| [Adaptation engine](docs/adaptation.md) | Indicators, estimator, rules, outcomes and the EEG's part |
| [EEG pipeline](docs/eeg.md) | Streams and clocks, epochs, ICA, the reference, the live and offline cuts |
| [Research portal](docs/portal.md) | Every screen of the portal and the live monitor |
| [Data model](docs/data-model.md) | Tables, migrations, event contract |
| [Settings](docs/env.md), [Tests](docs/testing.md), [Troubleshooting](docs/troubleshooting.md) | Configuration, test suites, known problems |
| [Pilot results](docs/results.md) | Feasibility, accuracy, retention, final evaluation (aggregates only) |

Build it offline with `requirements-docs.txt` (see [Overview](docs/index.md#build-this-site)).

## Credits

Built by **Diego Sebastián Ramos Cuevas** as a MIRAI Research Intern, within the International
Engagement Experience of Tecnológico de Monterrey, under the supervision of **Rafael Hernandez** at
Mirai Innovation Research Institute. Thanks to the MIRAI EEG staff and to the pilot participants.

Development used generative AI (Claude, by Anthropic) for code, documentation and project management,
and ChatGPT for 3D reference images; the 3D models were made for the project. Every rule and decision
was set by the author, and every change was checked in the headset or on recorded data.

## License

The code and documentation are released under the [MIT License](LICENSE). The screenshots show test
participants only.

Repository documentation is in English. The design documents and the decision log of the project are
kept outside this repository.
