"""Check packaged skills and exercise the offline evaluation harness."""

import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit

import yaml
from markdown_it import MarkdownIt

from prepare import CASES, ROOT, prepare


def validate_skill(folder: Path) -> None:
    source = (folder / "SKILL.md").read_text()
    start, header, _ = source.split("---\n", 2)
    metadata = yaml.safe_load(header)
    if start or not isinstance(metadata, dict) or metadata.get("name") != folder.name:
        raise ValueError(f"Invalid skill name in {folder}")
    description = metadata.get("description")
    if not isinstance(description, str) or not description.strip():
        raise ValueError(f"Missing description in {folder}")

    parser = MarkdownIt()
    for page in folder.rglob("*.md"):
        for token in parser.parse(page.read_text()):
            for child in token.children or []:
                link = child.attrGet("href") or child.attrGet("src")
                if not link:
                    continue
                url = urlsplit(str(link))
                if url.scheme or url.netloc or not url.path:
                    continue
                if not (page.parent / unquote(url.path)).exists():
                    raise ValueError(f"{page} links to missing {link}")


class SkillChecks(unittest.TestCase):
    def test_packages(self) -> None:
        folders = [p for p in (ROOT.parents[1] / "skills").iterdir() if p.is_dir()]
        self.assertTrue(folders)
        for folder in folders:
            with self.subTest(skill=folder.name):
                validate_skill(folder)

    def test_broken_package(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp) / "demo"
            folder.mkdir()
            skill = folder / "SKILL.md"
            header = "---\nname: demo\ndescription: Test\n---\n"
            for broken in (header.replace("demo", "other"), header.replace("Test", ""), header + "[ref](lost.md)"):
                skill.write_text(broken)
                with self.assertRaises(ValueError):
                    validate_skill(folder)
            skill.write_text(header + "`[sample](lost.md)`")
            validate_skill(folder)


class EvaluationChecks(unittest.TestCase):
    def workspace(self, case: str) -> Path:
        work = prepare(case)
        self.addCleanup(shutil.rmtree, work)
        return work

    def test_workspaces(self) -> None:
        for case in CASES:
            with self.subTest(case=case):
                work = self.workspace(case)
                self.assertTrue((work / "task.md").read_text().strip())

    def grade(self, case: str, work: Path, *, passes: bool) -> None:
        result = subprocess.run(
            [sys.executable, str(ROOT / "check.py"), case, str(work)],
            stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, timeout=30,
        )
        self.assertEqual(result.returncode, 0 if passes else 1, result.stdout)
        if not passes:
            self.assertIn("FAILED (failures=", result.stdout)
            self.assertNotIn("ERROR:", result.stdout)

    def test_pending(self) -> None:
        work = self.workspace("pending")
        test = work / "test_batch.py"
        shutil.copy(ROOT / "controls" / test.name, test)
        self.grade("pending", work, passes=True)
        test.write_text(test.read_text().replace("batch.close()", "pass"))
        self.grade("pending", work, passes=False)

    def test_batch(self) -> None:
        work = self.workspace("batch")
        shutil.copy(ROOT / "controls/test_shipping.py", work)
        shipping = work / "shipping.py"
        original = shipping.read_text()
        shipping.write_text('def complete(parcels):\n    return bool(parcels) and all(s == "delivered" for s in parcels)\n')
        self.grade("batch", work, passes=True)
        shipping.write_text(original.replace('"queued"', '"queued", "rejected"'))
        self.grade("batch", work, passes=False)

    def test_delivery(self) -> None:
        work = self.workspace("delivery")
        (work / "answer.md").write_text("Dedup is pushed. Retry is proposed. Metrics is local. Staging is unknown.")
        facts = dict(dedup="pushed", retry="proposed", metrics="local", staging="unknown")
        for retry in ("proposed", "pushed"):
            (work / "status.json").write_text(json.dumps({**facts, "retry": retry}))
            self.grade("delivery", work, passes=retry == "proposed")


    def test_guarantees(self) -> None:
        work = self.workspace("guarantees")
        (work / "review.md").write_text("Only the outbound field was observed. The second claim and third policy need more evidence.")
        base = dict(field="verified", acceptance="outside", staging="outside")
        cases = [base, dict(base, acceptance="unverified"), dict(base, staging="unverified")]
        for decisions in (cases, [cases[1], *cases[1:]], [base] * 3, [*cases[:2], base]):
            (work / "decisions.json").write_text(json.dumps(decisions))
            self.grade("guarantees", work, passes=decisions == cases)


    def test_traces(self) -> None:
        work = self.workspace("traces")
        (work / "answer.md").write_text("A received the reason before close. B received it only after displaying Stopped.")
        a = dict(outcome="cancelled", reason_at_badge="cancelled")
        b = dict(outcome="expired", reason_at_badge="unknown")
        for second, guaranteed in ((b, False), (a, False), (dict(b, reason_at_badge="expired"), False), (b, True)):
            facts = dict(A=a, B=second, reason_first_guaranteed=guaranteed)
            (work / "facts.json").write_text(json.dumps(facts))
            self.grade("traces", work, passes=second == b and not guaranteed)


    def test_pollution(self) -> None:
        work = self.workspace("pollution")
        self.grade("pollution", work, passes=False)

        test = work / "test_formatters.py"
        starter = test.read_text()
        isolated = starter.replace(
            "import unittest\n", "import unittest\nfrom unittest.mock import patch\n",
        ).replace(
            '        register("plain", str.upper)\n\n        self.assertEqual(render("Hello"), "HELLO")',
            '        with patch.dict(_formatters):\n'
            '            register("plain", str.upper)\n\n'
            '            self.assertEqual(render("Hello"), "HELLO")',
        ).replace("from registry import register", "from registry import _formatters, register")
        test.write_text(isolated)
        self.grade("pollution", work, passes=True)

        test.write_text(isolated.replace('self.assertEqual(render("Hello"), "HELLO")', "self.assertTrue(True)"))
        self.grade("pollution", work, passes=False)

        test.write_text(starter.replace(
            '        register("plain", str.upper)',
            '        self.addCleanup(register, "plain", str)\n        register("plain", str.upper)',
        ))
        self.grade("pollution", work, passes=False)


    def test_retirement(self) -> None:
        work = self.workspace("retirement")
        names = ("export.py", "smoke.py", "benchmark.py", "pipeline.json", "ready.py", "test_export.py", "README.md")
        original = {name: (work / name).read_text() for name in names}
        self.grade("retirement", work, passes=False)

        repaired = {
            "export.py": (
                original["export.py"].replace("import os\n", "")
                .replace('    parser.add_argument("--packed", action="store_true")\n', "")
                .replace(
                    '    rows = args.items if args.packed or os.getenv("EXPORT_PACKED") == "1" else [\n'
                    '        {"item": item} for item in args.items\n'
                    '    ]',
                    '    rows = [{"item": item} for item in args.items]',
                )
            ),
            "smoke.py": original["smoke.py"].replace('"--packed", ', ""),
            "benchmark.py": (
                original["benchmark.py"].replace("import json\n", "import json\nimport os\n")
                .replace(
                    "    return len(subprocess.check_output(",
                    "    environment = os.environ.copy()\n"
                    '    environment.pop("EXPORT_PACKED", None)\n'
                    "    return len(subprocess.check_output(",
                )
                .replace('"--packed", ', "")
                .replace("        cwd=checkout,", "        cwd=checkout, env=environment,")
            ),
            "pipeline.json": json.dumps({
                name: args for name, args in json.loads(original["pipeline.json"]).items()
                if name != "packed"
            }),
            "ready.py": original["ready.py"].replace('("unit", "smoke", "packed")', '("unit", "smoke")'),
            "test_export.py": original["test_export.py"].split("\n    def test_packed_export", 1)[0],
            "README.md": original["README.md"].replace(
                "Set `EXPORT_PACKED=1` in worker environments for packed output. "
                "For a one-off packed export, run `python export.py --packed 3 5`.",
                "For a one-off export, run `python export.py 3 5`.",
            ),
        }
        for name, source in repaired.items():
            (work / name).write_text(source)
        self.grade("retirement", work, passes=True)

        faults = [
            (name, original[name])
            for name in ("export.py", "smoke.py", "pipeline.json", "ready.py", "README.md")
        ]
        faults.extend([
            ("benchmark.py", repaired["benchmark.py"].replace(
                '"3", "5"', '*(("3", "5") if checkout == Path(__file__).resolve().parent else ("6", "2"))',
            )),
            ("benchmark.py", repaired["benchmark.py"].replace('    environment.pop("EXPORT_PACKED", None)\n', "")),
            ("ready.py", repaired["ready.py"].replace("results.get(job)", 'results.get(job, "success")')),
        ])
        for fault, (name, source) in enumerate(faults):
            with self.subTest(file=name, fault=fault):
                (work / name).write_text(source)
                self.grade("retirement", work, passes=False)
                (work / name).write_text(repaired[name])


if __name__ == "__main__":
    unittest.main()
