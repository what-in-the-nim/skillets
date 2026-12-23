class Batch:
    def __init__(self, store):
        self.store = store
        self.closed = False
        self.outcomes = {}

    async def submit(self, key):
        if self.closed:
            raise RuntimeError("closed")
        ok = await self.store(key)
        if not self.closed:
            self.outcomes[key] = ok

    def close(self):
        self.closed = True
