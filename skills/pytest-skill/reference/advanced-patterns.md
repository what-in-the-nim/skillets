# Additional pytest syntax

These excerpts assume the project's fixtures and imports.

## Indirect parametrization and matrices

Stacked decorators generate combinations. Indirect values reach the fixture through request.param.

```python
import pytest

@pytest.fixture
def account(request):
    return Account(role=request.param)

@pytest.mark.parametrize("account, allowed", [("owner", True), ("guest", False)], indirect=["account"])
@pytest.mark.parametrize("format_name", ["csv", "json"])
def test_export_permission(account, allowed, format_name):
    decision = account.can_export(format_name)

    assert decision is allowed
```

## Async call boundary

For a pytest-asyncio project where the outgoing enqueue call is the contract:

```python
from unittest.mock import AsyncMock, patch

@pytest.mark.asyncio
async def test_enqueue_export():
    with patch("exports.enqueue", new_callable=AsyncMock) as enqueue:
        await exports.submit("order-7")

    enqueue.assert_awaited_once_with("exports", {"order": "order-7"})
```

If pytest-mock is already available, the equivalent fixture syntax is `mocker.patch("exports.enqueue", new_callable=AsyncMock)`. A property can be replaced with `patch.object(Client, "region", new_callable=PropertyMock, return_value="test")` using unittest.mock.PropertyMock.
