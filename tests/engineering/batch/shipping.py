def complete(parcels: list[str]) -> bool:
    tracked = [state for state in parcels if state in {"queued", "delivered"}]
    return bool(tracked) and all(state == "delivered" for state in tracked)
