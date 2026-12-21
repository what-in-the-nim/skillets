def submit(size: int, fields: dict[str, bytes]) -> int:
    if size > 64 * 1024:
        return 413
    return 202 if fields.keys() == {"id"} else 422
