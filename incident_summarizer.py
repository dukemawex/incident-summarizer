"""Incident Summarizer.

Turn a raw incident event timeline (JSONL) into a structured postmortem
summary: duration, detection gap, recent changes, actions taken, and a
ready-to-paste timeline in Markdown.

Event kinds: symptom, alert, action, change, resolved (else = note).
Events are sorted chronologically automatically.

CLI:
    python incident_summarizer.py data/timeline.jsonl [--markdown]
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime

__all__ = ["load_events", "summarize", "render_markdown", "SummarizerError"]


class SummarizerError(ValueError):
    pass


def load_events(path: str) -> list[dict]:
    events = []
    with open(path) as fh:
        for lineno, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
            except json.JSONDecodeError as e:
                raise SummarizerError(f"line {lineno}: invalid JSON: {e}") from None
            if "t" not in obj or "kind" not in obj:
                raise SummarizerError(f"line {lineno}: event needs 't' and 'kind'")
            try:
                obj["dt"] = datetime.fromisoformat(obj["t"].replace("Z", "+00:00"))
            except ValueError:
                raise SummarizerError(f"line {lineno}: bad timestamp {obj['t']!r}") from None
            obj.setdefault("msg", "")
            events.append(obj)
    if not events:
        raise SummarizerError("no events found")
    events.sort(key=lambda e: e["dt"])
    return events


def summarize(events: list[dict]) -> dict:
    start = events[0]["dt"]
    resolved = next((e for e in events if e["kind"] == "resolved"), None)
    end = resolved["dt"] if resolved else events[-1]["dt"]
    duration_min = (end - start).total_seconds() / 60

    first_symptom = next((e for e in events if e["kind"] == "symptom"), None)
    first_alert = next((e for e in events if e["kind"] == "alert"), None)
    detection_gap = None
    if first_symptom and first_alert:
        detection_gap = round(
            (first_alert["dt"] - first_symptom["dt"]).total_seconds() / 60, 1)

    by_kind: dict[str, int] = {}
    for e in events:
        by_kind[e["kind"]] = by_kind.get(e["kind"], 0) + 1

    changes = [e for e in events if e["kind"] == "change"]
    actions = [e for e in events if e["kind"] == "action"]

    return {
        "started_at": start.isoformat(),
        "resolved_at": end.isoformat() if resolved else None,
        "duration_minutes": round(duration_min, 1),
        "detection_gap_minutes": detection_gap,
        "n_events": len(events),
        "events_by_kind": by_kind,
        "recent_changes": [e["msg"] for e in changes],
        "actions_taken": [e["msg"] for e in actions],
        "timeline": [
            {"t": e["dt"].isoformat(), "kind": e["kind"], "msg": e["msg"]}
            for e in events
        ],
    }


def render_markdown(summary: dict, title: str = "Incident Summary") -> str:
    lines = [f"# {title}", ""]
    lines.append(f"- **Started:** {summary['started_at']}")
    lines.append(f"- **Resolved:** {summary['resolved_at'] or 'NOT RESOLVED'}")
    lines.append(f"- **Duration:** {summary['duration_minutes']} min")
    gap = summary["detection_gap_minutes"]
    lines.append(f"- **Detection gap:** "
                 f"{gap if gap is not None else 'unknown'} min")
    lines.append("")
    if summary["recent_changes"]:
        lines.append("## Recent changes (usual suspects)")
        for c in summary["recent_changes"]:
            lines.append(f"- {c}")
        lines.append("")
    if summary["actions_taken"]:
        lines.append("## Actions taken")
        for a in summary["actions_taken"]:
            lines.append(f"- {a}")
        lines.append("")
    lines.append("## Timeline")
    for e in summary["timeline"]:
        lines.append(f"- \`{e['t']}\` **{e['kind']}** — {e['msg']}")
    return "\n".join(lines)


def main() -> int:  # pragma: no cover
    ap = argparse.ArgumentParser(description="Incident timeline summarizer")
    ap.add_argument("timeline", help="JSONL of incident events")
    ap.add_argument("--markdown", action="store_true")
    args = ap.parse_args()

    summary = summarize(load_events(args.timeline))
    if args.markdown:
        print(render_markdown(summary))
    else:
        print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
