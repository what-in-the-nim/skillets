"""Manage export jobs."""


class Job:
    """Track one export."""

    def __init__(self):
        self.running = False
        self.finished = False

    def start(self):
        if self.running:
            raise ValueError("running")
        self.running = True

    def finish(self):
        if not self.running:
            raise ValueError("idle")
        self.running = False
        self.finished = True


def download(job):
    if not job.finished:
        raise ValueError("unavailable")
    return "payload"


def describe(job):
    return {"available": job.finished}
