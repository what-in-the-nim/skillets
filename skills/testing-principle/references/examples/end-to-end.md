# End-to-end example · tests/e2e/test_wallet_transfer.py

Assume isolated THB wallets provisioned through the application and a signed-in page object. Its transfer method fills and submits the real form. Its assertion helpers wait for visible text with bounded timeouts and report expected and actual values. Reloading checks that balances survive a fresh page load.

```python
class TestWalletTransfer:
    def test_shows_updated_balances_after_reload(self, wallet_page, make_wallet):
        sender = make_wallet(name="Everyday", balance=100)
        receiver = make_wallet(name="Savings", balance=20)
        wallet_page.open()

        wallet_page.transfer(sender.name, receiver.name, amount=30)

        wallet_page.expect_confirmation("Transfer completed")
        wallet_page.reload()
        wallet_page.expect_balance(sender.name, "70 THB")
        wallet_page.expect_balance(receiver.name, "50 THB")

    def test_explains_insufficient_funds_without_moving_money(
        self, wallet_page, make_wallet
    ):
        sender = make_wallet(name="Everyday", balance=100)
        receiver = make_wallet(name="Savings", balance=20)
        wallet_page.open()

        wallet_page.transfer(sender.name, receiver.name, amount=101)

        wallet_page.expect_error("Insufficient balance")
        wallet_page.reload()
        wallet_page.expect_balance(sender.name, "100 THB")
        wallet_page.expect_balance(receiver.name, "20 THB")
```

The [integration suite](integration.md) owns HTTP details. The [unit suite](unit.md) explores arithmetic boundaries. Here the reader sees what the user submits and observes.
