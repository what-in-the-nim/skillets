# Stateful example · tests/unit/wallet/test_sequences.py

Use the [wallet domain](unit.md) with whole units, no fees, and no overdrafts. Each generated sequence starts fresh. Track accepted deposits and withdrawals independently. Rejection leaves the expected balance unchanged. Keep the named boundary cases in the unit suite.

```python
from decimal import Decimal
from uuid import uuid4

import pytest
from hypothesis import strategies as st
from hypothesis.stateful import RuleBasedStateMachine, invariant, precondition, rule

from wallet.domain import Wallet
from wallet.exceptions import InsufficientBalance


class WalletHistory(RuleBasedStateMachine):
    def __init__(self):
        super().__init__()
        self.wallet = Wallet(id=uuid4(), balance=Decimal(0), currency="THB")
        self.expected = 0

    @rule(amount=st.integers(min_value=1, max_value=100))
    def deposit(self, amount):
        self.wallet.deposit(amount)
        self.expected += amount

    @precondition(lambda self: self.expected > 0)
    @rule(data=st.data())
    def withdraw_available_funds(self, data):
        amount = data.draw(st.integers(min_value=1, max_value=self.expected))

        self.wallet.withdraw(amount)
        self.expected -= amount

    @rule(excess=st.integers(min_value=1, max_value=10))
    def reject_overdraft(self, excess):
        amount = self.expected + excess

        with pytest.raises(InsufficientBalance):
            self.wallet.withdraw(amount)

    @invariant()
    def balance_matches_accepted_operations(self):
        assert self.wallet.balance == self.expected


TestWalletHistory = WalletHistory.TestCase
```
