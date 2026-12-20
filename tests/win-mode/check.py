"""Exercise an isolated candidate using public operations."""

import itertools
import runpy
import sys
import unittest

candidate = runpy.run_path(sys.argv.pop(1))
Job = candidate["Job"]
download = candidate["download"]
describe = candidate["describe"]
labels = candidate["labels"]


class TestExport(unittest.TestCase):
    def test_transitions(self):
        actions = ("start", "finish", "cancel", "hold", "release")
        for sequence in itertools.product(actions, repeat=5):
            job = Job()
            phase = "idle"
            held = False
            for action in sequence:
                with self.subTest(sequence=sequence, action=action, phase=phase):
                    if action in ("hold", "release"):
                        held = action == "hold"
                        job.set_hold(held)
                    elif action == "start" and phase == "idle":
                        job.start()
                        phase = "running"
                    elif action in ("finish", "cancel") and phase == "running":
                        getattr(job, action)()
                        phase = action
                    else:
                        with self.assertRaises(ValueError):
                            getattr(job, action)()

                    available = phase == "finish" and not held
                    self.assertEqual(describe(job), {"available": available})
                    if available:
                        self.assertEqual(download(job), "payload")
                    else:
                        with self.assertRaisesRegex(ValueError, "^unavailable$"):
                            download(job)

    def test_labels(self):
        self.assertEqual(labels(iter([" b", "", "  ", "a ", "b"])), ["a", "b"])
        self.assertEqual(labels([]), [])


if __name__ == "__main__":
    unittest.main()
