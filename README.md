# Incident Summarizer

Turn a raw incident event timeline (JSONL) into a structured postmortem:
duration, **detection gap** (first symptom → first alert), recent changes
(the usual suspects), actions taken, and a ready-to-paste Markdown timeline.

## Event kinds
`symptom`, `alert`, `action`, `change`, `resolved` (anything else = note).
Events are sorted chronologically automatically.

## Usage
```bash
python incident_summarizer.py data/timeline.jsonl            # JSON
python incident_summarizer.py data/timeline.jsonl --markdown # postmortem
```

Output fields: started_at, resolved_at, duration_minutes,
detection_gap_minutes, events_by_kind, recent_changes, actions_taken,
timeline.

## Tests
```bash
python -m unittest discover -v
```

## CI
Actions runs tests + a CLI smoke test on every push.

## Docker
```bash
docker build -t incident-summarizer .
docker run --rm -v "$PWD/data:/data" incident-summarizer incident_summarizer.py /data/timeline.jsonl
```

## Honest limitations
The summary is only as good as the timeline discipline: if nobody logs the
first symptom, the detection gap is unknowable (the tool says so rather
than guessing).

## License
MIT
