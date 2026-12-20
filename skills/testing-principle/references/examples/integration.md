# Integration example · tests/integration/wallet/test_transfer.py

Assume an isolated PostgreSQL database per test, a setup session `db`, a fresh session factory `read_session`, and an authenticated FastAPI `client` using the same database. This illustrative API commits before responding and returns 201 on creation and 200 on replay. Independent reads reveal missing commits and stale ORM state.

```python
from decimal import Decimal
from uuid import UUID, uuid4

import pytest

from wallet.models import Wallet


@pytest.fixture
def make_wallet(db):
    def create(balance: int = 0, currency: str = "THB") -> UUID:
        wallet = Wallet(id=uuid4(), balance=Decimal(balance), currency=currency)
        db.add(wallet)
        db.commit()
        return wallet.id

    return create


@pytest.fixture
def get_balance(read_session):
    def read(wallet_id: UUID) -> Decimal:
        with read_session() as session:
            return session.get(Wallet, wallet_id).balance

    return read


def transfer_payload(sender_id, receiver_id, amount):
    return {
        "sender_id": str(sender_id),
        "receiver_id": str(receiver_id),
        "amount": amount,
        "idempotency_key": str(uuid4()),
    }


def assert_transfer_error(response, *, status, code):
    assert response.status_code == status
    assert response.json()["error"]["code"] == code


class TestWalletTransfer:
    @pytest.mark.parametrize(
        ("amount", "sender_remaining", "receiver_total"),
        [
            pytest.param(30, 70, 50, id="partial-balance"),
            pytest.param(100, 0, 120, id="entire-balance"),
        ],
    )
    def test_transfers_money(
        self, client, make_wallet, get_balance, amount, sender_remaining, receiver_total
    ):
        sender_id = make_wallet(balance=100)
        receiver_id = make_wallet(balance=20)
        payload = transfer_payload(sender_id, receiver_id, amount=amount)

        response = client.post("/transfers", json=payload)

        assert response.status_code == 201
        assert response.json()["status"] == "completed"
        assert get_balance(sender_id) == sender_remaining
        assert get_balance(receiver_id) == receiver_total

    def test_rejects_insufficient_balance(self, client, make_wallet, get_balance):
        sender_id = make_wallet(balance=100)
        receiver_id = make_wallet(balance=20)
        payload = transfer_payload(sender_id, receiver_id, amount=101)

        response = client.post("/transfers", json=payload)

        assert_transfer_error(response, status=409, code="INSUFFICIENT_BALANCE")
        assert get_balance(sender_id) == 100
        assert get_balance(receiver_id) == 20

    def test_rejects_different_currencies(self, client, make_wallet, get_balance):
        sender_id = make_wallet(balance=100, currency="THB")
        receiver_id = make_wallet(balance=20, currency="USD")
        payload = transfer_payload(sender_id, receiver_id, amount=30)

        response = client.post("/transfers", json=payload)

        assert_transfer_error(response, status=422, code="CURRENCY_MISMATCH")
        assert get_balance(sender_id) == 100
        assert get_balance(receiver_id) == 20

    def test_rejects_negative_amount(self, client, make_wallet, get_balance):
        sender_id = make_wallet(balance=100)
        receiver_id = make_wallet(balance=20)
        payload = transfer_payload(sender_id, receiver_id, amount=-1)

        response = client.post("/transfers", json=payload)

        assert_transfer_error(response, status=422, code="INVALID_AMOUNT")
        assert get_balance(sender_id) == 100
        assert get_balance(receiver_id) == 20


class TestTransferIdempotency:
    def test_repeated_request_transfers_money_once(
        self, client, make_wallet, get_balance
    ):
        sender_id = make_wallet(balance=100)
        receiver_id = make_wallet(balance=20)
        payload = transfer_payload(sender_id, receiver_id, amount=30)

        first = client.post("/transfers", json=payload)
        second = client.post("/transfers", json=payload)

        assert first.status_code == 201
        assert second.status_code == 200
        assert first.json()["id"]
        assert first.json()["id"] == second.json()["id"]
        assert get_balance(sender_id) == 70
        assert get_balance(receiver_id) == 50
```
