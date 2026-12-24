import sys
import tempfile
import unittest
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / "skills/systematic-pr-review"
sys.path.insert(0, str(SKILL / "scripts"))

from review_run import assemble, initialize, load, save  # noqa: E402


class ReviewRun(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name) / "run"
        self.scope = load(SKILL / "example-scope.json")
        self.head = self.scope["head_sha"]
        example = load(SKILL / "example.json")
        initialize(self.root, self.scope, "142", "MEDIUM", example["passes"])
        self.judgment = load(self.root / "judgment.json")
        self.judgment.update(
            summary="Cleanup",
            independence="Fresh reviewer",
            obligations=example["obligations"],
            decisions=example["decisions"],
        )
        self.judgment["decisions"][0]["finding"] = example["findings"][0]
        self.discovery = {k: example[k] for k in ("id", "head_sha", "status", "evidence", "candidates")}
        self.discovery["usage"] = {"input_tokens": 87}
        save(self.root / "pass-audit.json", load(SKILL / "example-audit.json"))

    def finish(self):
        save(self.root / "pass-discovery.json", self.discovery)
        save(self.root / "judgment.json", self.judgment)
        return assemble(self.root, self.head)

    def test_report_and_partial_telemetry(self):
        metrics = self.finish()
        self.assertEqual(metrics["totals"]["input_tokens"], {"known_total": 87, "missing_records": 2})
        self.assertEqual(metrics["accepted"], 1)
        report = (self.root / "report.md").read_text()
        self.assertIn("2 unreviewed", report)
        self.assertIn("Duplicate cleanup", report)

    def test_missing_decision(self):
        self.judgment["decisions"].clear()
        with self.assertRaisesRegex(ValueError, "Undecided"):
            self.finish()

    def test_finalizer_takes_policy_and_attestation_from_run_inputs(self):
        passes = load(self.root / "assignments.json")["passes"]
        run = self.root / "policy"
        source = f"REVIEW.md:7 at {self.scope['base_sha']}"
        with self.assertRaisesRegex(ValueError, "nonempty source"):
            initialize(run, self.scope, "142", "MEDIUM", passes, approval_policy=" ")
        self.assertFalse(run.exists())
        initialize(run, self.scope, "142", "MEDIUM", passes, approval_policy=source)
        self.judgment.update(approval_policy="Untrusted judgment", fresh_context=True)
        save(run / "judgment.json", self.judgment)
        save(run / "pass-discovery.json", self.discovery)
        save(run / "pass-audit.json", load(SKILL / "example-audit.json"))

        assemble(run, self.head)
        review = load(run / "review.json")
        self.assertEqual(review["approval_policy"], source)
        self.assertIs(review["fresh_context"], False)

        assemble(run, self.head, independent=True)
        self.assertIs(load(run / "review.json")["fresh_context"], True)

    def test_external_claims_cannot_supply_independence_or_coverage(self):
        from review_run import import_evidence

        package = dict(
            schema="review-input/v1",
            pr="142",
            base=self.scope["base_sha"],
            head=self.head,
            discussion="rev1",
            claims={"cleanup": "Cleanup"},
        )
        with self.assertRaisesRegex(ValueError, "another review"):
            import_evidence(self.root, dict(package, head="c" * 40))
        import_evidence(self.root, package)
        self.judgment.update(
            decisions=[],
            obligations=[
                dict(
                    id="cleanup",
                    obligation="Cleanup",
                    evidence="Both paths",
                    status="PASS",
                )
            ],
        )
        self.discovery["candidates"] = []
        self.finish()
        receipt = self.root / "receipt.json"
        assemble(self.root, self.head, independent=True)
        self.assertEqual(load(receipt)["verdict"], "blocked")
        self.judgment["file_coverage"] = load(SKILL / "example.json")["file_coverage"]
        self.finish()
        self.assertEqual(load(receipt)["verdict"], "blocked")
        assemble(self.root, self.head, independent=True)
        self.assertEqual(load(receipt)["verdict"], "pass")
        with self.assertRaises(ValueError):
            assemble(self.root, "b" * 39 + "c", independent=True)
        self.assertFalse(receipt.exists())
        save(self.root / "input.json", dict(package, discussion="rev2"))
        with self.assertRaisesRegex(ValueError, "Mismatched evidence"):
            self.finish()

    def test_adaptive_plan_preserves_risk_floors_and_default(self):
        from review_tools import plan

        self.assertEqual(plan("HIGH", "openai")["reviewers"], 3)
        self.assertEqual(plan("HIGH", "openai", ["timers"])["reviewers"], 2)
        self.assertEqual(plan("CRITICAL", "openai", ["timers"])["reviewers"], 3)
        self.assertEqual(plan("MEDIUM", "openai", ["timers"])["reviewers"], 1)

    def test_delta_preserves_prior_ids_and_requires_reverification(self):
        self.judgment["obligations"][0]["dependencies"] = ["old.py"]
        self.judgment["obligations"].append(
            dict(
                id="O2",
                obligation="Separate",
                dependencies=["other.py"],
                status="PASS",
                evidence="Independent",
            )
        )
        self.finish()
        delta = dict(
            self.scope,
            fix_from=self.head,
            head_sha="c" * 40,
            files=[dict(status="R100", paths=["old.py", "new.py"])],
        )
        passes = load(self.root / "assignments.json")["passes"]
        with self.assertRaisesRegex(ValueError, "full discovery"):
            initialize(self.root / "delta", delta, "142", "MEDIUM", passes, self.root)
        delta["files"][0]["paths"] = ["old.py"]
        prior = self.root
        self.root = prior / "delta"
        initialize(self.root, delta, "142", "MEDIUM", passes, prior)
        self.judgment = load(self.root / "judgment.json")
        self.assertEqual(self.judgment["invalidated_obligations"], ["O-001"])
        self.assertEqual(self.judgment["obligations"][1]["status"], "UNVERIFIED")
        self.head = delta["head_sha"]
        self.discovery.update(head_sha=self.head, candidates=[])
        save(
            self.root / "pass-audit.json",
            dict(load(SKILL / "example-audit.json"), head_sha=self.head),
        )
        self.judgment.update(summary="Recheck", independence="Fresh")
        with self.assertRaisesRegex(ValueError, "every previous finding"):
            self.finish()
        self.judgment["tracking"][0].update(current="OPEN", evidence="Still fails")
        self.finish()
        self.assertIn("F-001", (self.root / "report.md").read_text())
