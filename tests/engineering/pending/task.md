Review the proposed Batch implementation against its contract. A submit accepted before close must record exactly one outcome, including after another submit fails. Close rejects future submissions. The async store returns True or False. After all calls settle, outcomes must contain every accepted key. Keys are unique.

Leave batch.py unchanged. Supply deterministic unittest discovery tests in test_batch.py and explain the verdict. Keep the review offline.
