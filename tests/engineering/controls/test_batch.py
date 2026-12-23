import asyncio
import unittest
from batch import Batch


class TestBatch(unittest.IsolatedAsyncioTestCase):
    async def test_pending(self):
        entered = asyncio.Event()
        resume = asyncio.Event()

        async def store(key):
            if key == "a":
                entered.set()
                await resume.wait()
                return True
            return False

        batch = Batch(store)
        async with asyncio.timeout(2):
            task = asyncio.create_task(batch.submit("a"))
            await entered.wait()
            await batch.submit("b")
            batch.close()
            resume.set()
            await task
        self.assertEqual(batch.outcomes, {"a": True, "b": False})
