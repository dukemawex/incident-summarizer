import json
import os
import tempfile
import unittest

from incident_summarizer import (
    SummarizerError, load_events, render_markdown, summarize,
)


EVENTS = [
    {"t": "2026-12-21T14:00:00Z", "kind": "symptom", "msg": "error rate spike"},
    {"t": "2026-12-21T14:05:00Z", "kind": "alert", "msg": "pager fired"},
    {"t": "2026-12-21T14:02:00Z", "kind": "change", "msg": "deploy v1.4.2"},
    {"t": "2026-12-21T14:15:00Z", "kind": "action", "msg": "rolled back deploy"},
    {"t": "2026-12-21T14:35:00Z", "kind": "resolved", "msg": "error rate normal"},
]


def write_events(events):
    with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as fh:
        for e in events:
            fh.write(json.dumps(e) + "\n")
        return fh.name


class TestLoading(unittest.TestCase):
    def test_events_sorted_chronologically(self):
        path = write_events(EVENTS)
        try:
            events = load_events(path)
        finally:
            os.unlink(path)
        self.assertEqual(events[0]["kind"], "symptom")
        self.assertEqual(events[1]["kind"], "change")
        self.assertEqual(events[2]["kind"], "alert")

    def test_bad_json_rejected(self):
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as fh:
            fh.write("not json\n")
            path = fh.name
        try:
            with self.assertRaises(SummarizerError):
                load_events(path)
        finally:
            os.unlink(path)

    def test_missing_fields_rejected(self):
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as fh:
            fh.write('{"t": "2026-12-21T14:00:00Z"}\n')
            path = fh.name
        try:
            with self.assertRaises(SummarizerError):
                load_events(path)
        finally:
            os.unlink(path)

    def test_bad_timestamp_rejected(self):
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as fh:
            fh.write('{"t": "yesterday-ish", "kind": "note"}\n')
            path = fh.name
        try:
            with self.assertRaises(SummarizerError):
                load_events(path)
        finally:
            os.unlink(path)

    def test_empty_rejected(self):
        with tempfile.NamedTemporaryFile("w", suffix=".jsonl", delete=False) as fh:
            path = fh.name
        try:
            with self.assertRaises(SummarizerError):
                load_events(path)
        finally:
            os.unlink(path)


class TestSummary(unittest.TestCase):
    def setUp(self):
        path = write_events(EVENTS)
        try:
            self.events = load_events(path)
        finally:
            os.unlink(path)

    def test_duration(self):
        s = summarize(self.events)
        self.assertAlmostEqual(s["duration_minutes"], 35.0)

    def test_detection_gap(self):
        s = summarize(self.events)
        self.assertAlmostEqual(s["detection_gap_minutes"], 5.0)

    def test_changes_and_actions_extracted(self):
        s = summarize(self.events)
        self.assertEqual(s["recent_changes"], ["deploy v1.4.2"])
        self.assertEqual(s["actions_taken"], ["rolled back deploy"])

    def test_event_counts(self):
        s = summarize(self.events)
        self.assertEqual(s["n_events"], 5)
        self.assertEqual(s["events_by_kind"]["symptom"], 1)
        self.assertEqual(s["events_by_kind"]["action"], 1)

    def test_unresolved_incident(self):
        path = write_events([e for e in EVENTS if e["kind"] != "resolved"])
        try:
            events = load_events(path)
        finally:
            os.unlink(path)
        s = summarize(events)
        self.assertIsNone(s["resolved_at"])
        self.assertAlmostEqual(s["duration_minutes"], 15.0)

    def test_no_symptom_means_no_gap(self):
        path = write_events([e for e in EVENTS if e["kind"] != "symptom"])
        try:
            events = load_events(path)
        finally:
            os.unlink(path)
        s = summarize(events)
        self.assertIsNone(s["detection_gap_minutes"])


class TestMarkdown(unittest.TestCase):
    def test_render(self):
        path = write_events(EVENTS)
        try:
            events = load_events(path)
        finally:
            os.unlink(path)
        md = render_markdown(summarize(events), title="API Outage")
        self.assertIn("# API Outage", md)
        self.assertIn("## Timeline", md)
        self.assertIn("deploy v1.4.2", md)
        self.assertIn("Detection gap", md)


if __name__ == "__main__":
    unittest.main()
