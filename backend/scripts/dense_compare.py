r"""dense_compare.py -- the dense-sounds rule before and after D-F6-341, for the analysis with the two rules
(D-F6-341 (4), D-F6-347 (2)). One S7 trial per row: learner state, action, the window's sounds_per_s, and the EEG
effect with each rule. Read-only: it reads the database and the XDF; no signal leaves the PC. It does not touch the
engine or the live path: it replays twice through `replay`'s own functions.

  new rule       the code as it is: the mark does not apply while the ICA holds (window.density_applies)
  previous rule  the same windows with dense_applies forced to True, which is what the engine did before D-F6-341

Inside the backend container, with a copy of the XDF in /tmp (delete it after):
  python scripts/dense_compare.py run <session prefix> <out prefix> [xdf path]   -> <out prefix>_current.json, _new.json
  python scripts/dense_compare.py merge <folder>                                 -> <label>.csv and resumen.md
"current" in the file names is the previous rule: the name the 30 Nov export used (eeg_export_30nov_replay_dense).
"""
import csv
import json
import sys
from pathlib import Path


def _trials(rp, events, source):
    seen = {}

    def spy(first_start_ms, decision_ms):
        seen[decision_ms] = w = source(first_start_ms, decision_ms)
        return w

    _, rows = rp.replay(events, None, eeg_source=spy)
    live = {e["payload"].get("trial_id"): e["payload"] for e in events if e["event_type"] == "ADAPTATION_DECISION"}
    trials = []
    for row in rows:
        t, d = row["trial"], row["decision"].as_dict()
        w = seen.get(t.answered_ms) or {}
        eeg = d.get("eeg") or {}
        lv = live.get(t.trial_id) or {}
        trials.append({
            "trial": t.trial_id, "state": d["learner_state"], "cause": d["cause"], "action": d["action"],
            "from_level": d["from_level"], "to_level": d["to_level"], "reason": d["reason_code"],
            "outcome": row["outcome"].as_dict()["outcome"] if row["outcome"] else None,
            "effect": eeg.get("effect"), "counted": eeg.get("counted"), "ei_z": eeg.get("ei_z"),
            "theta_z": eeg.get("theta_z"), "sounds_per_s": w.get("sounds_per_s"), "dense": w.get("dense"),
            "dense_applies": w.get("dense_applies"), "non_poor": w.get("non_poor"), "clean_s": w.get("clean_s"),
            "live_action": lv.get("action"), "live_from": lv.get("from_level"), "live_to": lv.get("to_level"),
            "live_reason": lv.get("reason_code"), "live_effect": (lv.get("eeg") or {}).get("effect"),
        })
    return trials


def run(session: str, out: str, xdf: str | None = None) -> None:
    sys.path.insert(0, ".")
    from app.adaptation import replay as rp
    from app.eeg import epochs, lsl_reader

    events = rp.load_from_db(session)
    path, montage, origin = rp.xdf_of(session)
    path = xdf or path
    source, info = rp.xdf_source(path, montage, origin, "ica")
    # the previous rule: the mark always applied with rules (2) and (3)
    previous = lambda a, b: {**source(a, b), "dense_applies": True}
    d6 = epochs.sound_density(epochs.markers_of(lsl_reader.load_xdf(path).get(lsl_reader.MARKER_STREAM)))[1]
    for name, src in (("current", previous), ("new", source)):
        Path(f"{out}_{name}.json").write_text(json.dumps(
            {"session": session, "s6_sounds_per_s": d6, "rule": info["rule"], "ica": info.get("ica"),
             "epochs": info["epochs"], "trials": _trials(rp, events, src)}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{session}: -> {out}_current.json, {out}_new.json")


def _r(v, n=3):
    return "" if v is None else round(v, n)


def merge(folder: str) -> None:
    folder = Path(folder)
    lines = ["# Dense-sounds rule: previous (\"current\") against new (D-F6-341) · replay --xdf --rule ica", ""]
    for cur_file in sorted(folder.glob("*_current.json")):
        label = cur_file.name[:-len("_current.json")]
        cur = json.loads(cur_file.read_text(encoding="utf-8"))
        new = json.loads((folder / f"{label}_new.json").read_text(encoding="utf-8"))
        multimodal = any(t["live_effect"] for t in cur["trials"])
        rows, diff_action, diff_live_cur, diff_live_new = [], [], [], []
        for a, b in zip(cur["trials"], new["trials"]):
            assert a["trial"] == b["trial"]
            act = lambda t: (t["action"], t["from_level"], t["to_level"], t["reason"])
            changed = act(a) != act(b)
            if changed:
                diff_action.append(a["trial"])
            live = (a["live_action"], a["live_from"], a["live_to"], a["live_reason"])
            if multimodal and act(a) != live:
                diff_live_cur.append(a["trial"])
            if multimodal and act(b) != live:
                diff_live_new.append(a["trial"])
            fmt = lambda t: t["action"] + (f" {t['from_level']}->{t['to_level']}" if t["from_level"] else "")
            rows.append({
                "trial": a["trial"], "state": a["state"], "cause": a["cause"] or "",
                "sounds_per_s": _r(a["sounds_per_s"]), "s6_sounds_per_s": _r(cur["s6_sounds_per_s"]),
                "ratio_to_s6": _r(a["sounds_per_s"] / cur["s6_sounds_per_s"], 2) if a["sounds_per_s"] is not None and cur["s6_sounds_per_s"] else "",
                "dense": a["dense"], "ei_z": _r(b["ei_z"]), "theta_z": _r(b["theta_z"]),
                "effect_current": a["effect"], "effect_new": b["effect"],
                "action_current": fmt(a), "reason_current": a["reason"],
                "action_new": fmt(b), "reason_new": b["reason"], "outcome_new": b["outcome"] or "",
                "action_changes": changed,
                "live_effect": a["live_effect"] or "", "live_action": (a["live_action"] or "") + (f" {a['live_from']}->{a['live_to']}" if a["live_from"] else ""),
                "live_reason": a["live_reason"] or "",
                "state_new": b["state"], "dense_applies_new": b["dense_applies"],
            })
        with open(folder / f"{label}.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)
        count = lambda ts: {k: sum(t["effect"] == k for t in ts) for k in sorted({t["effect"] for t in ts})}
        with_eeg = lambda ts: sum(t["effect"] != "UNAVAILABLE" for t in ts)
        lines += [f"## {label} · `{cur['session']}`" + (" · multimodal" if multimodal else " · replay only"), "",
                  f"- ICA: identified {new['ica'].get('identified')}, corr {new['ica'].get('corr')}, switched {new['ica'].get('switched_to_nosound_at')}; "
                  f"S6 {_r(cur['s6_sounds_per_s'])} sounds/s; dense windows {sum(bool(t['dense']) for t in cur['trials'])}/20",
                  f"- EEG effect, current rule: {count(cur['trials'])} · with EEG {with_eeg(cur['trials'])}/20",
                  f"- EEG effect, new rule: {count(new['trials'])} · with EEG {with_eeg(new['trials'])}/20",
                  f"- Actions that differ between the rules: {len(diff_action)} {diff_action or ''}"]
        if multimodal:
            lines += [f"- Against live: current rule differs in {len(diff_live_cur)} {diff_live_cur or ''}; "
                      f"new rule differs in {len(diff_live_new)} {diff_live_new or ''}",
                      f"- Live effects: {count([{'effect': t['live_effect']} for t in cur['trials']])}"]
        moved = [r for r in rows if r["effect_current"] != r["effect_new"]]
        lines += ["", "| trial | state | sounds/s (× S6) | EI z | theta z | current | new | action (new) | reason (new) |",
                  "| --- | --- | --- | --- | --- | --- | --- | --- | --- |"]
        lines += [f"| {r['trial']} | {r['state']} | {r['sounds_per_s']} ({r['ratio_to_s6']}) | {r['ei_z']} | {r['theta_z']} | "
                  f"{r['effect_current']} | **{r['effect_new']}** | {r['action_new']} | {r['reason_new']} |" for r in moved]
        lines += ["" if moved else "_No window changes its EEG effect._", ""]
    (folder / "resumen.md").write_text("\n".join(lines), encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    run(*sys.argv[2:5]) if sys.argv[1] == "run" else merge(sys.argv[2])
