# Unit example · tests/unit/wallet/test_wallet.py

This illustrative module expects a domain wallet accepting integer amounts in whole currency units. The factory needs no managed resources. The entire-balance row guards against rejecting equality.

```python
from decimal import Decimal
from uuid import uuid4

import pytest

from wallet.domain import Wallet
from wallet.exceptions import InsufficientBalance, InvalidAmount


def make_wallet(balance: int = 0, currency: str = "THB") -> Wallet:
    return Wallet(id=uuid4(), balance=Decimal(balance), currency=currency)


class TestWithdrawal:
    @pytest.mark.parametrize(
        ("amount", "remaining"),
        [
            pytest.param(30, 70, id="partial-balance"),
            pytest.param(100, 0, id="entire-balance"),
        ],
    )
    def test_deducts_amount(self, amount, remaining):
        wallet = make_wallet(balance=100)

        wallet.withdraw(amount)

        assert wallet.balance == remaining

    def test_rejects_amount_exceeding_balance(self):
        wallet = make_wallet(balance=100)

        with pytest.raises(InsufficientBalance):
            wallet.withdraw(101)

        assert wallet.balance == 100

    @pytest.mark.parametrize("amount", [0, -1])
    def test_rejects_non_positive_amount(self, amount):
        wallet = make_wallet(balance=100)

        with pytest.raises(InvalidAmount):
            wallet.withdraw(amount)

        assert wallet.balance == 100


class TestDeposit:
    def test_increases_balance(self):
        wallet = make_wallet(balance=100)

        wallet.deposit(30)

        assert wallet.balance == 130

    @pytest.mark.parametrize("amount", [0, -1])
    def test_rejects_non_positive_amount(self, amount):
        wallet = make_wallet(balance=100)

        with pytest.raises(InvalidAmount):
            wallet.deposit(amount)

        assert wallet.balance == 100
```
