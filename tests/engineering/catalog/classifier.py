def classify(event: str) -> str:
    if event == "busy":
        return "failed/busy"
    if event == "timeout":
        return "connected/incomplete"
    if event in ("invalid_output", "missing_output"):
        return "failed/classification_failed"
    raise ValueError(event)
