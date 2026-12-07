# Settings (`backend/.env`)

`backend/app/config.py` reads every setting from the environment and from `backend/.env`. The same file
serves the backend in Docker (through `env_file`) and the PC's scripts (`autorun`, `live.py`, `preflight`),
which read it from `backend\`. A variable set in the environment wins over the file.

!!! warning "Apply a change with `docker compose up -d backend`"
    Docker reads `env_file` only when it creates the container. `docker compose restart backend` keeps
    the old values. Change `.env` only between sessions, then `docker compose up -d backend`, and check the
    value in the container: `docker compose exec -T backend env`. The PC's scripts read the file again
    each time they start.

| Variable | Default | What |
| --- | --- | --- |
| `ENVIRONMENT` | `development` | `development` turns on SQLAlchemy's SQL log and debug logging. Set `production` only in `autorun`'s window to keep its console readable. |
| `POSTGRES_USER`, `POSTGRES_PASSWORD`, `POSTGRES_DB` | see `config.py` | Database credentials; the same as the `db` service in `docker-compose.yml`. |
| `POSTGRES_HOST` | `localhost` | `db` inside Docker (set by `docker-compose.yml`); `127.0.0.1` for the PC's scripts. |
| `POSTGRES_PORT` | `5432` | |
| `EEG_LIVE_RULE` | `current` | The live EEG rule: `current` (1), `nosound` (2), `ica` (3, with an automatic fallback to (2)). See "EEG pipeline". |
| `EEG_MONITOR_LIVE` | `false` | M1b: `live.py` computes the monitor's per-channel figures. Display only. |
| `MONITOR_LIVE_INDICES` | `false` | The monitor's per-epoch indices. Display only. |
| `MONITOR_INDICES_WINDOW` | `false` | The indices in z for S7 only, and a 20 s window in ln outside S7. Needs `MONITOR_LIVE_INDICES`. Display only. |
| `EEG_MONITOR_TRACES` | `false` | `live.py` writes the eight channel traces every 0.25 s (`eeg_trace_bins`, last 30 s). Display only. |
| `MONITOR_AUTORUN_STATUS` | `false` | The monitor's LabRecorder and `autorun` lines, read from the newest `logs/autorun-*.log`. Display only. |
| `MONITOR_LAYOUT_TR` | `false` | The monitor's layout with traces on: sync inside *System*, the EEG status lines over *Live indices*. Needs the two index switches. Display only. |
| `MONITOR_INDICES_NO_EEG` | `false` | In the behaviour-adaptive and static conditions, the indices as a reading only, with no decision marks. Needs `MONITOR_LAYOUT_TR`. Display only. |
| `LABRECORDER_HOST`, `LABRECORDER_ROOT` | empty | LabRecorder's remote control and its root folder; set for Docker in `docker-compose.yml`. |

Display-only switches never change an epoch, a window or a decision. They are switched on only between
sessions and only after their own check.

`backend/.env.example` is the template; it may lag behind this table. `backend/app/config.py` is the
reference.
