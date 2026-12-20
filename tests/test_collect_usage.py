"""Exercise the usage export through its public CLI."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/skill-improvement/scripts/collect_usage.py"
NOW = "2026-01-01T00:00:00Z"


def usage(agent: str, **changes: object) -> dict:
    return dict(type="token_usage_record", payload=dict(
        thread_id=agent, session_id="root", root_turn_id="t", model="small", response_id="r",
        usage=dict(input_tokens=100, cached_input_tokens=50, output_tokens=10, total_tokens=110),
    ) | changes)


class UsageExport(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.rates = self.root / "rates.json"
        self.rates.write_text(json.dumps({"small": {"standard": [2, 1, 5]}}))

    def trace(self, agent: str, *events: dict, parent: str | None = None) -> None:
        header = dict(type="session_meta", payload=dict(id=agent, session_id="root", parent_thread_id=parent))
        context = dict(type="turn_context", payload=dict(turn_id="t", root_turn_id="t", effort="high"))
        with (self.root / f"{agent}.jsonl").open("w") as stream:
            for event in (header, context, *events):
                print(json.dumps({"timestamp": NOW, **event}), file=stream)

    def collect(self, *extra: str, status: int = 0) -> list[dict]:
        result = subprocess.run([
            sys.executable, str(SCRIPT), str(self.root), "--lead", "root", "--turn", "t",
            "--cutoff", NOW, "--rates", str(self.rates), *extra,
        ], capture_output=True, text=True)
        self.assertEqual(result.returncode, status, result.stderr)
        return json.loads(result.stdout) if result.stdout else []

    def test_scope_segments_and_nested_workers(self) -> None:
        later = usage("root", response_id="late") | {"timestamp": "2026-01-01T00:00:01Z"}
        self.trace("root", usage("root"), usage("root"), later, usage("root", root_turn_id="other"),
                   usage("root", model="new", response_id="b"))
        self.trace("worker", usage("worker"), parent="root")
        self.trace("nested", usage("nested"), parent="worker")

        rows = self.collect()

        self.assertEqual(rows, self.collect())
        self.assertEqual(len(rows), 4)
        self.assertEqual(sum(r["total_tokens"] for r in rows), 440)
        self.assertEqual([r["cost_usd"] for r in rows if r["model"] == "small"], [0.0002] * 3)
        self.assertIsNone(next(r for r in rows if r["model"] == "new")["cost_usd"])
        self.assertEqual(next(r for r in rows if r["agent_id"] == "nested")["parent_id"], "worker")

    def test_missing_worker_and_turn_remain_unknown(self) -> None:
        activity = dict(type="SubAgentActivity", kind="started", agent_thread_id="absent")
        self.trace("root", usage("root"), dict(type="event_msg", payload=dict(item=activity)))

        rows = self.collect("--turn", "missing", status=1)

        self.assertEqual({r["agent_id"] for r in rows if r.get("coverage") == "unknown"}, {"absent", "root"})

    def test_rejects_bad_counts_conflicting_duplicates_and_identity(self) -> None:
        invalid = dict(input_tokens=10, cached_input_tokens=11, output_tokens=0, total_tokens=10)
        for record in (usage("root", response_id="bad", usage=invalid), usage("root", model="other"), usage("other")):
            self.trace("root", usage("root"), record)
            self.assertEqual(self.collect(status=2), [])
        self.trace("root", usage("root"))
        (self.root / "root.jsonl").rename(self.root / "fake.jsonl")
        self.assertEqual(self.collect(status=2), [])

    def test_long_price_and_missing_cache(self) -> None:
        self.rates.write_text(json.dumps({"small": {"threshold": 99, "long": [4, 2, 10]}}))
        self.trace("root", usage("root"))
        self.assertEqual(self.collect()[0]["cost_usd"], 0.0004)
        self.trace("root", usage("root", usage=dict(input_tokens=10, output_tokens=1, total_tokens=11)))
        self.assertIsNone(self.collect()[0]["cost_usd"])

    def test_uncertain_usage_never_becomes_free(self) -> None:
        self.rates.write_text("{}")
        self.trace("root", usage("root"))
        self.assertIsNone(self.collect()[0]["cost_usd"])

        self.rates.write_text(json.dumps({"small": {"standard": [2, 1, 5]}}))
        counts = dict(input_tokens=100, output_tokens=10, total_tokens=110)
        self.trace("root", usage("root"), usage("root", response_id="b", usage=counts))
        row = self.collect()[0]
        self.assertIsNone(row["cached_input_tokens"])
        self.assertIsNone(row["cost_usd"])
        self.assertEqual(row["total_tokens"], 220)

    def test_task_boundaries_and_top_level_tools(self) -> None:
        call = dict(type="response_item", payload=dict(type="custom_tool_call"))
        self.trace("root", call, usage("root"), dict(type="event_msg", payload=dict(type="task_complete")), call)
        self.assertEqual(self.collect()[0]["agent_tool_calls"], 1)
