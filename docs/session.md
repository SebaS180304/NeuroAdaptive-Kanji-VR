# Running a session

The operator kit of each day is written outside the repo, in the development drafts. This page is what
does not change from one day to the next. Participants appear **only by code**.

## Before the session

1. Reopen Unity. Open the AURA software with **LSL Stream Out** on, the portal in Edge and LabRecorder.
   Close Firefox, VS Code, ChatGPT, Codex and Blender (they caused frame hitches). Keep Unity's Profiler
   closed.
2. Switch the network off before the cap goes on (Ethernet and Wi-Fi); on again when `autorun` says
   *both streams recorded*.
3. Run `preflight`:

    ```powershell
    cd backend; .\.venv\Scripts\python.exe -m app.eeg.preflight
    ```

    It checks the backend (`/health`, `/health/db`), the portal, the database port, a clean `git status`,
    one Unity Editor and how long it has been open, the AURA software, Edge and LabRecorder running, the
    programs that must be closed, no `UnityMarkers` before Play, the network, `LabRecorderCLI`, and the
    XDF folder. **No `FAIL` before the cap.**

## autorun

From `backend\`, in its own window, before Play:

```powershell
$env:POSTGRES_HOST='127.0.0.1'; $env:ENVIRONMENT='production'; .venv\Scripts\python -m app.eeg.autorun
```

(`ENVIRONMENT=production` only in that window keeps SQLAlchemy's SQL log out of the console.)

What it prints, in order:

- `waiting for a new session`, then the session id at Play;
- `RECORDING (automatic): AURA + UnityMarkers of <PC> -> <xdf>` (or `MANUAL: <reason>`: record by hand);
- `live: AURA at 250.0 Hz and UnityMarkers; cutting from the end of S3; EEG rule <rule>`;
- S3 warnings (a bad channel, a head turned away) and each sync tap: `tap n/5: clear (peak … uV)`;
- `S3 offset … ms`, the S4 alpha ratio and whether it passes (≥ 1.2);
- at S6, with rule `ica`: `ICA identified (…)`, `ICA not identified (…): option (2) for this session`,
  or `ICA dropped: …`;
- `reference from S6 (n epochs)` (or S4 eyes open as the fallback);
- at S9: live epochs saved, recording stopped, `both streams recorded`, `live vs XDF: k of n epochs
  differ`, then the summary and `exit code 0`.

Save the whole console as `autorun.txt` with the session's export: the official reference of a session
is its `autorun` line plus `backend\logs\<8>-live_epochs.csv`.

After the session, `backend\logs\` holds `<8>-summary.txt`, `<8>-live_epochs.csv`, `<8>-verify_eeg.txt`
and the other verification outputs.

## The live monitor

`http://127.0.0.1:5300/monitor` on the second screen, read-only. It follows the session in progress;
`/monitor/<session id>` pins one. Its panels: signal quality per channel, live indices, adaptation
decisions, the eight channel traces, system and sync, and the event console. Which panels show depends
on the display-only switches in [Settings](env.md). From S4 to S8 nobody touches the PC. Every panel is
described in [Research portal](portal.md#live-session-monitor).

## Block R (visits 2–4)

Each visit after the first starts with an unannounced retention block on the previous visit's kanji set,
before S1: a free recall that the researcher marks in the portal's form (the researcher ends it with
the **R** key in Unity), a yes/no recognition, and 15 multiple-choice trials. See
[Study protocol](protocol.md#block-r-delayed-retention).

## After the session

- Wait for `exit code 0` before closing `autorun`. Network back on.
- Export for the EEG analysis without the XDF (the recording never leaves the PC): the session's rows
  read-only, `replay --rule <rule>` in the container, the frame hitches from the XDF, `ocul.py`. The
  scripts of each export are kept next to it, outside the repository.

## Visit 4 (no cap)

Visit 4 is short and uses no EEG at all: no cap, no `preflight`, no `autorun`, no LabRecorder and no sync
taps. Unity does not need to be reopened. Two checks stay:

1. Read the `SessionBootstrap` values in the Inspector aloud before Play (participant code, condition,
   kanji set, visit). Without a fresh Unity, the Inspector can still hold the previous visit's values.
2. The backend must be up and the new session must appear in the portal before the participant starts,
   because block R and the final evaluation are stored there.

The visit is block R on the third set, then the **final evaluation** in the portal: the 15 kanji the
participant studied plus 5 never-shown kanji, 20 in all, one at a time. No menu leads to it: open
`http://127.0.0.1:5300/final/<participant id>` (the id is in the address of the participant's page).
The researcher first picks how it is taken (*In person* or *Remote*) and ticks the verbal consent; it
cannot be redone or edited. For each kanji the participant says whether they know it (*No*, *Not sure*,
*Yes*) and, with *Not sure* or *Yes*, writes its reading and its meaning. The portal scores each answer as it is saved. The official score is a later blind re-scoring of all
answers, without participant, condition or visit (see [Study protocol](protocol.md#final-evaluation-visit-4)).

