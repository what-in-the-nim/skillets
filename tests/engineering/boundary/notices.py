def send_reminder(action: str, succeeded: bool) -> bool:
    return action != "transfer" and not succeeded
