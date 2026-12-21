def upload(file: bytes, caption: str) -> int:
    metadata = caption.encode()
    if len(metadata) > 1024 or len(file) + len(metadata) > 4 * 1024 * 1024:
        return 413
    return 201
