"""Grade a trusted candidate in disposable copies. Inspect failure reasons before awarding credit."""

import argparse
import json
import os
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


if __name__ == "__main__":
    cases = {case.__name__.lower(): case for case in (
        Startup, Ownership, Finalize, Rewrite, Refactor, Option, Guide, Disputed, Pivot, Limit, Contract,
    )}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CASES)
    parser.add_argument("candidate", type=Path)
    args = parser.parse_args()
    Evaluation.candidate = args.candidate.resolve(strict=True)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(cases[args.case])
    sys.exit(not unittest.TextTestRunner(verbosity=2).run(suite).wasSuccessful())
