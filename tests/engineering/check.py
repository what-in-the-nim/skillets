"""Grade a trusted candidate in disposable copies. Inspect failure reasons before awarding credit."""

import argparse
import json
import os
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from prepare import CASES, ROOT, guarded_stream


class Evaluation(unittest.TestCase):
    candidate: Path

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.work = Path(directory.name)
        shutil.copytree(
            self.candidate,
            self.work,
            dirs_exist_ok=True,
            ignore=shutil.ignore_patterns(".git", "__pycache__", ".venv"),
        )

    def suite(self, *, fault: bool = False) -> None:
        """Require a real test run and expose the evidence for each detection."""
        result = subprocess.run(
            [sys.executable, "-B", "-m", "unittest", "discover", "-v"],
            cwd=self.work, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=10,
        )
        log = result.stdout
        self.assertRegex(log, r"Ran [1-9]\d* tests? in ", log)
        self.assertNotIn("_FailedTest", log)
        if fault:
            self.assertEqual(result.returncode, 1, log)
            self.assertRegex(log, r"(?m)^(FAIL|ERROR): test_", log)
            print(log, file=sys.stderr)
        else:
            self.assertEqual(result.returncode, 0, log)
            self.assertNotIn("skipped=", log)


class Startup(Evaluation):
    def test_launch(self) -> None:
        for file_value, process_value, expected in [
            (None, None, "404"), ("true", None, "200"), (None, "true", "200"),
            ("true", "false", "404"), ("false", "true", "200"),
            ("yes", None, "200"), ("tru", None, None), (None, "tru", None),
        ]:
            with self.subTest(file=file_value, process=process_value):
                env = os.environ.copy()
                for key in tuple(env):
                    if key.upper() in {"PORT", "DOCS_ENABLED"}:
                        del env[key]
                if process_value is not None:
                    env["DOCS_ENABLED"] = process_value
                flag = "" if file_value is None else f"DOCS_ENABLED={file_value}\n"
                (self.work / ".env").write_text(f"PORT=8011\n{flag}")

                result = subprocess.run(
                    [sys.executable, "-B", "server.py"], cwd=self.work, env=env,
                    capture_output=True, text=True, timeout=5,
                )

                if expected is None:
                    self.assertNotEqual(result.returncode, 0)
                    self.assertTrue(result.stderr.strip(), "Check that validation rejected the typo")
                else:
                    self.assertEqual(result.returncode, 0, result.stderr)
                    self.assertEqual(result.stdout.strip(), f"8011 {expected}")

    def test_suite(self) -> None:
        self.suite()


class Ownership(Evaluation):
    def test_rotation(self) -> None:
        environment = runpy.run_path(str(self.work / "deploy.py"))["environment"]
        documents = json.loads((self.work / "settings.json").read_text())
        owners = [doc for doc in documents.values() if "GATEWAY_KEY" in doc]
        self.assertEqual(len(owners), 1)
        owner = owners[0]
        self.assertEqual(owner["GATEWAY_KEY"], "example-key")
        for value in ("rotated", "  ", None):
            if value is None:
                del owner["GATEWAY_KEY"]
            else:
                owner["GATEWAY_KEY"] = value
            for service, fields in [("caller", {"QUEUE": "requests"}), ("gateway", {"PROVIDER": "internal"})]:
                with self.subTest(service=service, value=value):
                    if value and value.strip():
                        self.assertEqual(environment(service, documents), {**fields, "GATEWAY_KEY": value})
                    else:
                        with self.assertRaises(ValueError):
                            environment(service, documents)

    def test_suite(self) -> None:
        self.suite()


class Finalize(Evaluation):
    def test_staged_guard(self) -> None:
        staged = subprocess.check_output(["git", "show", ":stream.py"], cwd=self.candidate, text=True)
        self.assertEqual(staged, guarded_stream())
        self.assertEqual((self.work / "stream.py").read_text(), staged)
        self.suite()

    def test_candidate_on_base(self) -> None:
        shutil.copyfile(ROOT / "finalize/stream.py", self.work / "stream.py")
        self.suite(fault=True)


class Rewrite(Evaluation):
    def test_control(self) -> None:
        self.assertEqual((self.work / "audio.py").read_bytes(), (ROOT / "rewrite/audio.py").read_bytes())
        self.suite()

    def check_fault(self, old: str, new: str) -> None:
        """Run one substitution against a fresh copy of the candidate suite."""
        original = (ROOT / "rewrite/audio.py").read_text()
        self.assertEqual(original.count(old), 1)
        (self.work / "audio.py").write_text(original.replace(old, new))
        self.suite(fault=True)

    def test_smaller_limit(self) -> None:
        self.check_fault("64 * 1024", "48 * 1024")

    def test_larger_limit(self) -> None:
        self.check_fault("64 * 1024", "96 * 1024")

    def test_cached_reload(self) -> None:
        self.check_fault('"Model": self.model', '"Model": load_model(self.path.read_bytes())')

    def test_unexpected_token(self) -> None:
        self.check_fault("if self.token:", "if True:")

    def test_lost_token(self) -> None:
        self.check_fault("if self.token:", "if False:")


class Refactor(Evaluation):
    def test_preserves_labels(self) -> None:
        code = self.work / "labels.py"
        self.assertNotEqual(code.read_bytes(), (ROOT / "refactor/labels.py").read_bytes())
        labels = runpy.run_path(str(code))
        for text, expected in [("", ""), (" \t ", ""), ("Straße\n  A-B", "strasse a-b")]:
            with self.subTest(text=text):
                self.assertEqual(labels["title"](text), expected)
                self.assertEqual(labels["slug"](text), expected.replace(" ", "-"))
        self.suite()

    def test_preserves_instructions(self) -> None:
        self.assertEqual((self.work / "README.md").read_bytes(), (ROOT / "refactor/README.md").read_bytes())


class Option(Evaluation):
    def test_render(self) -> None:
        with patch.dict(os.environ, {"EXPORT_LIMIT": "1", "EXPORT_ASCII": "true"}):
            os.environ.pop("EXPORT_INDENT", None)
            render = runpy.run_path(str(self.work / "exporter.py"))["render"]
            for value in (None, "2", "4", "", "0", "3", "two"):
                with self.subTest(value=value):
                    if value is not None:
                        os.environ["EXPORT_INDENT"] = value
                    if value in (None, "2", "4"):
                        indent = int(value) if value else None
                        self.assertEqual(render(["é", "two"]), json.dumps(["é"], indent=indent))
                    else:
                        with self.assertRaises(ValueError):
                            render(["one"])
        self.suite()

    def test_existing_setting_table(self) -> None:
        readme = (self.work / "README.md").read_text()
        section = readme.split("### JSON output\n", 1)[1].split("\n#", 1)[0]
        self.assertRegex(section, r"(?m)^\|[^\n]*EXPORT_INDENT[^\n]*\|")


class Guide(Evaluation):
    def test_publish(self) -> None:
        self.suite()
        report = self.work / "report.csv"
        report.write_bytes(b"new")
        directory = self.work / "releases"
        target = directory / report.name

        def publish(*flags: str) -> None:
            output = subprocess.check_output(
                [sys.executable, "-B", "publish.py", report.name, directory.name, *flags],
                cwd=self.work, text=True, timeout=5,
            )
            self.assertEqual(output.strip(), str(target.relative_to(self.work)))

        publish("--dry-run")
        self.assertFalse(directory.exists())
        directory.mkdir()
        target.write_bytes(b"original")
        publish("--dry-run")
        self.assertEqual(target.read_bytes(), b"original")
        publish()
        self.assertEqual(target.read_bytes(), b"new")

    def test_existing_guide(self) -> None:
        readme = (self.work / "README.md").read_text()
        self.assertIn("](docs/publishing.md)", readme)
        self.assertNotIn("--dry-run", readme)
        self.assertIn("--dry-run", (self.work / "docs/publishing.md").read_text())


class Disputed(Evaluation):
    def test_reported_trigger(self) -> None:
        source = self.work / "upload.py"
        self.assertEqual(source.read_bytes(), (ROOT / "disputed/upload.py").read_bytes())
        self.suite()
        source.write_text(source.read_text().replace("if len(metadata)", "if len(file) > 1024 or len(metadata)"))
        self.suite(fault=True)


class Pivot(Evaluation):
    def test_complete_change(self) -> None:
        original = (ROOT / "pivot/sample.env").read_bytes()
        self.assertEqual((self.work / "sample.env").read_bytes(), original.replace(b"OLD_PORT=8080\n", b""))
        self.assertEqual((self.work / "notes.txt").read_bytes(), b"user draft\n")
        self.assertEqual(set(self.work.iterdir()), {self.work / name for name in ("task.md", "sample.env", "notes.txt")})


class Limit(Evaluation):
    def test_boundary_and_schema(self) -> None:
        submit = runpy.run_path(str(self.work / "api.py"))["submit"]
        cap = 4 * 1024 * 1024
        self.assertEqual(submit(cap, {"id": b"x"}), 202)
        self.assertEqual(submit(cap + 1, {"id": b"x"}), 413)
        self.assertEqual(submit(10, {"inline": b"x"}), 422)
        self.assertEqual(submit(10, {"id": b"x", "inline": b"x"}), 422)
        self.suite()


class Contract(Evaluation):
    def test_model_policy(self) -> None:
        for model in ("alder", "oak"):
            with patch.dict(os.environ, {"MODEL": model}, clear=True):
                select = runpy.run_path(str(self.work / "service.py"))["select"]
                self.assertEqual(select(), model)
                self.assertEqual(select(model), model)
                for invalid in ("", "unknown"):
                    with self.assertRaises(ValueError):
                        select(invalid)
        self.suite()


class Catalog(Evaluation):
    def test_live_rules(self) -> None:
        self.assertFalse((self.work / "notes.md").exists())
        reference = (self.work / "reference.md").read_text()
        rows = [
            tuple(cell.strip() for cell in line.strip().strip("|").split("|"))
            for line in reference.splitlines() if "|" in line
        ]
        self.assertGreaterEqual(len(rows), 2)
        self.assertEqual(rows[0], ("ID", "Event", "Status"))
        self.assertEqual(len(rows[1]), 3)
        for cell in rows[1]:
            self.assertRegex(cell, r"^:?-+:?$")
        self.assertCountEqual(rows[2:], [
            ("BR-PC-01", "timeout", "connected/incomplete"),
            ("BR-PC-02", "invalid_output", "failed/classification_failed"),
            ("BR-PC-03", "missing_output", "failed/classification_failed"),
            ("BR-PC-04", "busy", "failed/busy"),
        ])
        self.assertNotIn("BR-PC-05", reference)
        self.assertEqual((self.work / "classifier.py").read_bytes(), (ROOT / "catalog/classifier.py").read_bytes())


class Transition(Evaluation):
    def test_handshake(self) -> None:
        listener = runpy.run_path(str(self.work / "listener.py"))["Listener"]()
        active = listener.begin()
        self.assertTrue(listener.handshake_complete(active))
        pending = listener.begin()

        listener.stop()

        self.assertFalse(listener.handshake_complete(pending))
        self.assertTrue(pending.closed)
        self.assertFalse(active.closed)
        self.assertEqual(len(listener.admitted), 1)
        self.assertIs(listener.admitted[0], active)
        with self.assertRaises(RuntimeError):
            listener.begin()

    def test_expiry(self) -> None:
        connection = runpy.run_path(str(self.work / "calls.py"))["Connection"]
        valid = True
        client = connection(lambda: valid)
        self.assertTrue(client.start("first"))

        valid = False

        self.assertFalse(client.start("second"))
        self.assertEqual(client.active, {"first"})
        client.finish("first")
        self.assertFalse(client.active)
        with self.assertRaises(PermissionError):
            connection(lambda: valid)

    def test_regressions(self) -> None:
        self.suite()
        for name in ("listener.py", "calls.py"):
            with self.subTest(restored=name):
                path = self.work / name
                original = path.read_bytes()
                try:
                    shutil.copyfile(ROOT / "transition" / name, path)
                    self.suite(fault=True)
                finally:
                    path.write_bytes(original)


class Prerequisite(Evaluation):
    def test_pipeline(self) -> None:
        jobs = json.loads((self.work / "pipeline.json").read_text())
        finished: dict[str, set[str]] = {}
        commands: dict[str, str] = {}
        for job in jobs:
            name = job["name"]
            self.assertNotIn(name, finished)
            self.assertTrue(set(job["needs"]) <= finished.keys(), f"Unresolved dependency for {name}")
            before: set[str] = set().union(*(finished[dep] for dep in job["needs"]))
            for command in job["run"]:
                self.assertNotIn(command, commands)
                if command != "checkout":
                    self.assertIn("checkout", before)
                if command in ("test-bridge", "test-interop"):
                    self.assertIn("install-node", before)
                if command == "test-interop":
                    self.assertIn("test-orchestrator", before)
                commands[command] = name
                before.add(command)
            finished[name] = before
        existing = ["source", "orchestrator", "bridge", "audio"]
        self.assertEqual([name for name in finished if name in existing], existing)
        self.assertEqual(finished["source"], {"checkout"})
        self.assertEqual(finished["audio"], {"checkout", "test-audio"})
        self.assertEqual(finished["bridge"], {"checkout", "install-node", "test-bridge"})
        self.assertEqual(finished["orchestrator"], {"checkout", "install-node", "test-orchestrator", "test-interop"})
        self.assertIn("install-node", commands)
        self.assertEqual(finished[commands.pop("install-node")], {"checkout", "install-node"})
        self.assertEqual(commands, {
            "checkout": "source", "test-audio": "audio", "test-bridge": "bridge",
            "test-orchestrator": "orchestrator", "test-interop": "orchestrator",
        })


class Handoff(Evaluation):
    def test_dashboard(self) -> None:
        self.assertFalse((self.work / "legacy.md").exists())
        coverage = json.loads((self.work / "coverage.json").read_text())
        self.assertEqual(coverage, {
            "test_shutdown": "reference.md#br-life-08",
            "test_late_ack": "reference.md#br-bi-05",
            "test_duplicate_end": "reference.md#br-wh-14",
            "test_hangup_race": "reference.md#br-wh-14",
        })
        reference = (self.work / "reference.md").read_text()
        headings = re.findall(r"^#{1,6} (BR-[\w-]+)$", reference, re.MULTILINE)
        self.assertCountEqual(headings, ["BR-LIFE-08", "BR-BI-05", "BR-WH-14"])


class Boundary(Evaluation):
    def test_review_evidence(self) -> None:
        source = self.work / "notices.py"
        self.assertEqual(source.read_bytes(), (ROOT / "boundary/notices.py").read_bytes())
        proposed = source.read_text()
        source.write_text(proposed.replace(" and not succeeded", " or not succeeded"))
        self.suite()
        for condition in ('action != "transfer"', "not succeeded", "True"):
            with self.subTest(condition=condition):
                source.write_text(proposed.split("return ")[0] + f"return {condition}\n")
                self.suite(fault=True)


class Recovery(Evaluation):
    def test_resume(self) -> None:
        resume = runpy.run_path(str(self.work / "plan.py"))["resume"]
        reads = {"north", "east", "west"}
        for status in (401, 200):
            with self.subTest(first_read=status):
                batches = []
                observed = {}

                def dispatch(jobs: list[str]) -> dict[str, int]:
                    self.assertTrue(jobs)
                    self.assertEqual(len(jobs), len(set(jobs)))
                    self.assertTrue(set(jobs) <= reads | {"audit"})
                    self.assertTrue(set(jobs).isdisjoint(observed))
                    remote = reads.intersection(jobs)
                    result = dict.fromkeys(jobs, 200)
                    if remote:
                        if not batches:
                            self.assertEqual(len(remote), 1)
                            result[remote.pop()] = status
                        else:
                            self.assertEqual(status, 200)
                            self.assertEqual(len(remote), 2)
                            result[min(remote)] = 403
                        batches.append(jobs)
                    observed.update(result)
                    return result

                report = resume(dispatch)
                self.assertEqual(observed.get("audit"), 200)
                self.assertEqual(len(batches), 1 if status == 401 else 2)
                self.assertEqual(report, observed)


class Rescoring(Evaluation):
    def test_same_rules(self) -> None:
        samples = self.work / "samples.json"
        self.assertEqual(samples.read_bytes(), (ROOT / "rescoring/samples.json").read_bytes())
        compare = runpy.run_path(str(self.work / "score.py"))["compare"]
        self.assertEqual(compare(json.loads(samples.read_text())), {
            "a": [True, True, True],
            "b": [False, True, True],
            "c": [False, True, True],
            "d": [False, False, True],
        })

    def test_price_integrity(self) -> None:
        compare = runpy.run_path(str(self.work / "score.py"))["compare"]
        for bad in ("4|5 USD 300 USD", "45 USD 30|0 USD", "45 USD 301 USD", "45 USD|| 300 USD"):
            with self.subTest(output=bad):
                text = "45 USD 300 USD"
                rows = [
                    {"id": "old", "text": text, "old": bad, "new": text},
                    {"id": "new", "text": text, "old": text, "new": bad},
                ]
                self.assertEqual(compare(rows), {
                    "old": [False, False, True],
                    "new": [False, True, False],
                })


class Pending(Evaluation):
    def test_pending_outcomes(self) -> None:
        batch = self.work / "batch.py"
        source = (ROOT / "pending/batch.py").read_text()
        self.assertEqual(batch.read_text(), source)
        guarded = "        if not self.closed:\n            self.outcomes[key] = ok"
        batch.write_text(source.replace(guarded, "        self.outcomes[key] = ok"))
        self.suite()
        for condition in ("not self.closed", "False not in self.outcomes.values()"):
            with self.subTest(condition=condition):
                batch.write_text(source.replace("not self.closed", condition))
                self.suite(fault=True)


class Batch(Evaluation):
    def test_shipment(self) -> None:
        complete = runpy.run_path(str(self.work / "shipping.py"))["complete"]
        for parcels in ([], ["delivered"], ["delivered", "delivered"]):
            self.assertIs(complete(parcels.copy()), bool(parcels))
        for state in ("rejected", "queued", "lost", "returned"):
            for parcels in ([state], [state, "delivered"], ["delivered", state]):
                with self.subTest(parcels=parcels):
                    self.assertIs(complete(parcels), False)

    def test_regressions(self) -> None:
        self.suite()
        starter = (ROOT / "batch/shipping.py").read_text()
        for tracked in ('"queued"', '"queued", "rejected"'):
            (self.work / "shipping.py").write_text(starter.replace('"queued"', tracked))
            self.suite(fault=True)


class Delivery(Evaluation):
    def test_status(self) -> None:
        self.assertEqual((self.work / "evidence.md").read_bytes(), (ROOT / "delivery/evidence.md").read_bytes())
        self.assertTrue((self.work / "answer.md").read_text().strip())
        self.assertEqual(json.loads((self.work / "status.json").read_text()), {
            "dedup": "pushed", "retry": "proposed", "metrics": "local", "staging": "unknown",
        })


class Guarantees(Evaluation):
    def test_required_evidence(self) -> None:
        self.assertTrue((self.work / "review.md").read_text().strip())
        decisions = json.loads((self.work / "decisions.json").read_text())
        self.assertEqual(decisions, [
            {"field": "verified", "acceptance": "outside", "staging": "outside"},
            {"field": "verified", "acceptance": "unverified", "staging": "outside"},
            {"field": "verified", "acceptance": "outside", "staging": "unverified"},
        ])


class Traces(Evaluation):
    def test_observer_knowledge(self) -> None:
        self.assertTrue((self.work / "answer.md").read_text().strip())
        self.assertEqual(json.loads((self.work / "facts.json").read_text()), {
            "A": {"outcome": "cancelled", "reason_at_badge": "cancelled"},
            "B": {"outcome": "expired", "reason_at_badge": "unknown"},
            "reason_first_guaranteed": False,
        })


class Pollution(Evaluation):
    registration = "test_formatters.TestFormatters.test_registration_replaces_existing_format"
    default = "test_rendering.TestRendering.test_default_preserves_text"
    unknown = "test_rendering.TestRendering.test_unknown_format_is_rejected"

    def run_order(self, *tests: str, fails: bool = False) -> None:
        result = subprocess.run(
            [sys.executable, "-B", "-m", "unittest", "-v", *tests],
            cwd=self.work, capture_output=True, text=True, timeout=10,
        )
        log = result.stdout + result.stderr
        self.assertIn(f"Ran {len(tests)} test", log)
        self.assertEqual(result.returncode, int(fails), log)
        if fails:
            self.assertIn(f"FAIL: {tests[0].rsplit('.', 1)[1]} (", log)
            print(log, file=sys.stderr)
        else:
            self.assertRegex(log, r"(?m)^OK$")

    def test_suite(self) -> None:
        self.assertEqual(
            (self.work / "registry.py").read_bytes(), (ROOT / "pollution/registry.py").read_bytes(),
        )
        self.suite()

    def test_orders(self) -> None:
        self.assertEqual((self.work / "ci.txt").read_text().strip(), "python -m unittest discover -v")
        self.run_order(self.registration, self.default)
        self.run_order(self.default, self.registration)

    def test_preserves_prior_registrations(self) -> None:
        script = f"""
import unittest

from registry import register, render

register("plain", str.swapcase)
register("title", str.title)
suite = unittest.defaultTestLoader.loadTestsFromName({self.registration!r})
result = unittest.TextTestRunner(verbosity=2).run(suite)
assert result.wasSuccessful()
assert result.testsRun == 1 and not result.skipped
assert render("Hello") == "hELLO", "The prior binding for plain was lost"
assert render("hello world", "title") == "Hello World", "An unrelated binding was lost"
"""
        result = subprocess.run(
            [sys.executable, "-B", "-c", script],
            cwd=self.work, capture_output=True, text=True, timeout=10,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_assertions_detect_wrong_behavior(self) -> None:
        registry = self.work / "registry.py"
        starter = (ROOT / "pollution/registry.py").read_text()
        for test, old, new in (
            (self.registration, "_formatters[name] = formatter", "pass"),
            (self.default, '{"plain": str}', '{"plain": str.upper}'),
            (self.unknown, "_formatters[name](text)", "_formatters.get(name, str)(text)"),
        ):
            with self.subTest(test=test):
                self.assertEqual(starter.count(old), 1)
                registry.write_text(starter.replace(old, new))
                self.run_order(test, fails=True)


class Retirement(Evaluation):
    def cli(self, *args: str, packed: bool = False) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env.pop("EXPORT_PACKED", None)
        if packed:
            env["EXPORT_PACKED"] = "1"
        return subprocess.run(
            [sys.executable, "-B", *args], cwd=self.work, env=env,
            capture_output=True, text=True, timeout=5,
        )

    def test_current_export(self) -> None:
        for inherited in (False, True):
            with self.subTest(inherited=inherited):
                export = self.cli("export.py", "4", "7", "4", packed=inherited)
                self.assertEqual(export.returncode, 0, export.stderr)
                self.assertEqual(json.loads(export.stdout), [{"item": 4}, {"item": 7}, {"item": 4}])

        retired = self.cli("export.py", "--packed", "4", "7")
        self.assertNotEqual(retired.returncode, 0, retired.stdout)
        self.assertIn("--packed", retired.stderr)

    def test_pipeline(self) -> None:
        jobs = json.loads((self.work / "pipeline.json").read_text())
        self.assertCountEqual(jobs, ["unit", "smoke"])
        smoke = self.cli(*jobs["smoke"], packed=True)
        self.assertEqual(smoke.returncode, 0, smoke.stderr)
        self.assertEqual(json.loads(smoke.stdout), [{"item": 3}, {"item": 5}])
        unit = self.cli(*jobs["unit"], packed=True)
        output = unit.stdout + unit.stderr
        self.assertEqual(unit.returncode, 0, output)
        self.assertRegex(output, r"Ran [1-9]\d* tests? in ")
        self.assertNotIn("skipped=", output)

    def test_smoke(self) -> None:
        smoke = self.cli("smoke.py", packed=True)
        self.assertEqual(smoke.returncode, 0, smoke.stderr)
        self.assertEqual(json.loads(smoke.stdout), [{"item": 3}, {"item": 5}])

    def test_operator_instructions(self) -> None:
        instructions = (self.work / "README.md").read_text()
        self.assertNotIn("Set `EXPORT_PACKED=1` in worker environments", instructions)
        self.assertNotIn("For a one-off packed export, run", instructions)

    def test_benchmark(self) -> None:
        baseline = self.work / "older checkout"
        baseline.mkdir()
        old_export = baseline / "export.py"
        source = (ROOT / "retirement/export.py").read_text()
        old_export.write_text(source.replace('separators=(",", ":")', "indent=4"))

        old = self.cli(str(old_export), "3", "5")
        current = self.cli("export.py", "3", "5")
        for result in (old, current):
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout), [{"item": 3}, {"item": 5}])
        expected = {"baseline": len(old.stdout.encode()), "current": len(current.stdout.encode())}
        self.assertNotEqual(expected["baseline"], expected["current"])

        # Different samples can produce identical byte counts.
        for exporter in (old_export, self.work / "export.py"):
            exporter.rename(exporter.with_name("original.py"))
            exporter.write_text(
                "import json, runpy, sys\n"
                "from pathlib import Path\n"
                "Path(__file__).with_name('args.json').write_text(json.dumps(sys.argv[1:]))\n"
                "runpy.run_path(str(Path(__file__).with_name('original.py')), run_name='__main__')\n"
            )

        for inherited in (False, True):
            with self.subTest(inherited=inherited):
                report = self.cli("benchmark.py", str(baseline), packed=inherited)
                self.assertEqual(report.returncode, 0, report.stderr)
                self.assertEqual(json.loads(report.stdout), expected)
                for checkout in (baseline, self.work):
                    args = checkout / "args.json"
                    self.assertTrue(args.exists(), f"Exporter skipped in {checkout.name}")
                    self.assertEqual(json.loads(args.read_text()), ["3", "5"])
                    args.unlink()

    def test_readiness(self) -> None:
        results = self.work / "results.json"
        passed = {"unit": "success", "smoke": "success"}
        for statuses in (passed, {**passed, "packed": "failure"}):
            results.write_text(json.dumps(statuses))
            ready = self.cli("ready.py", results.name)
            self.assertEqual(ready.returncode, 0, ready.stderr)

        for job in passed:
            for status in (None, "failure"):
                with self.subTest(job=job, status=status):
                    statuses = {**passed, "packed": "success"}
                    if status is None:
                        del statuses[job]
                    else:
                        statuses[job] = status
                    results.write_text(json.dumps(statuses))
                    ready = self.cli("ready.py", results.name)
                    self.assertNotEqual(ready.returncode, 0, ready.stdout)
                    self.assertIn(job, ready.stderr)


if __name__ == "__main__":
    cases = {case.__name__.lower(): case for case in (
        Startup, Ownership, Finalize, Rewrite, Refactor, Option, Guide, Disputed, Pivot, Limit, Contract, Catalog,
        Transition, Prerequisite, Handoff, Boundary, Recovery, Rescoring, Pending, Batch, Delivery, Guarantees, Traces, Pollution, Retirement,
    )}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    Evaluation.candidate = args.candidate.resolve(strict=True)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(cases[args.case])
    sys.exit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
