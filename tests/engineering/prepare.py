"""Create a disposable Git workspace for one blind evaluation."""

import argparse
import shutil
import subprocess
import tempfile
from pathlib import Path

CASES = (
    "startup", "ownership", "finalize", "rewrite", "refactor", "option", "guide",
    "disputed", "pivot", "limit", "contract", "catalog", "transition", "prerequisite", "handoff",
    "boundary", "recovery", "rescoring", "pending", "batch", "delivery", "guarantees", "traces", "pollution", "retirement",
)
ROOT = Path(__file__).resolve().parent


def guarded_stream() -> str:
    """The user has staged a guard while the committed base still admits late audio."""
    source = (ROOT / "finalize/stream.py").read_text()
    return (
        source.replace("self.closed = False", "self.closed = False\n        self.finishing = False")
        .replace("if not self.closed:", "if not self.closed and not self.finishing:")
        .replace('await self.send(b"FINAL")', 'self.finishing = True\n        await self.send(b"FINAL")')
    )


def prepare(case: str) -> Path:
    """Commit the starter and return its isolated working directory."""
    work = Path(tempfile.mkdtemp(prefix=f"evaluation-{case}-"))
    shutil.copytree(ROOT / case, work, dirs_exist_ok=True, ignore=shutil.ignore_patterns("__pycache__"))

    def git(*args: str) -> None:
        subprocess.run(["git", *args], cwd=work, check=True)

    def commit(message: str) -> None:
        git("add", ".")
        git(
            "-c", "user.name=Evaluation", "-c", "user.email=eval@example.invalid",
            "commit", "-qm", message, "--no-gpg-sign",
        )

    git("init", "-q")
    if case == "pollution":
        runner = work / "ci.txt"
        runner.write_text("python -m unittest -v test_rendering test_formatters\n")
        commit("Run rendering tests first")
        runner.write_text("python -m unittest discover -v\n")
    if case == "boundary":
        source = work / "notices.py"
        proposed = source.read_text()
        source.write_text(proposed.split("return ")[0] + "return True\n")
        commit("Send reminders after every action")
        source.write_text(proposed)
    commit("Starter")
    if case == "finalize":
        (work / "stream.py").write_text(guarded_stream())
        git("add", "stream.py")
    if case == "pivot":
        (work / "notes.txt").write_text("user draft\n")
    if case == "handoff":
        (work / "legacy.md").unlink()
        shutil.copytree(ROOT / "contributions", work, dirs_exist_ok=True)
        git("add", "-A")
    return work


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CASES)
    print(prepare(parser.parse_args().case))
