# Pytest syntax

Examples are independent excerpts. Supply the project imports and fixtures. Use testing-principle for test design.

## Basic patterns

```sh
python -m pytest --collect-only -q
python -m pytest tests/test_export.py::TestExport::test_download
python -m pytest -k download -x --tb=short
python -m pytest -m "integration and not slow"
python -m pytest --fixtures
```

## §1 Configuration and coverage

Merge marker registrations into the existing configuration. With pytest-cov installed, `python -m pytest --cov=package --cov-report=term-missing` reports uncovered lines.

```toml
[tool.pytest.ini_options]
markers = ["integration: exercises multiple components"]
```

## §2 Fixtures, factories and teardown

Place shared fixtures in the nearest applicable conftest.py. Fixture scope defaults to function. A wider scope depends on fixtures of equal or wider scope.

```python
import pytest

@pytest.fixture
def write_input(tmp_path):
    def write(name, text):
        path = tmp_path / name
        path.write_text(text, encoding="utf-8")
        return path

    return write

@pytest.fixture(scope="module")
def catalog():
    with open_catalog() as resource:
        yield resource
```

## §3 IDs and combinations

```python
@pytest.mark.parametrize("raw, expected", [
    pytest.param([" b", "a", "a "], ["a", "b"], id="normalized"),
    pytest.param([" "], [], id="blank"),
])
def test_labels(raw, expected):
    result = labels(iter(raw))

    assert result == expected
```

## §4 Patches and spies

Patch the name used by the caller. For a module that imports send directly, monkeypatch can capture the outgoing contract.

```python
def test_receipt(monkeypatch):
    sent = []
    monkeypatch.setattr(receipts, "send", lambda to, body: sent.append((to, body)))

    receipts.notify("a@example.test", 42)

    assert sent == [("a@example.test", "Receipt 42")]
```

Use `monkeypatch.setenv("REGION", "test")` for environment variables. With pytest-mock, `spy = mocker.spy(client, "send")` wraps the real method. Use it only when the real call is appropriate.

## §5 Async tests and fixtures

For projects using pytest-asyncio with a local test client:

```python
import pytest_asyncio

@pytest_asyncio.fixture
async def client():
    async with local_client() as connection:
        yield connection

@pytest.mark.asyncio
async def test_missing_export(client):
    response = await client.get("/exports/missing")

    assert response.status_code == 404
```

## §6 Exceptions and warnings

```python
with pytest.raises(ValueError, match="^unavailable$"):
    download(held_job)

with pytest.warns(DeprecationWarning, match="use submit"):
    legacy_submit(order)
```

## §7 Markers and collection hooks

Apply a registered marker with `@pytest.mark.integration`. To report collected items in a local conftest.py:

```python
def pytest_report_collectionfinish(config, start_path, items):
    return f"Selected {len(items)} cases"
```

## §8 Test classes

```python
class TestDownload:
    def test_held_export_is_unavailable(self, held_job):
        with pytest.raises(ValueError, match="^unavailable$"):
            download(held_job)
```

## §9 CI

`python -m pytest --junitxml=results.xml` emits a test report. Preserve the test command's exit status when collecting artifacts.

## §10 Troubleshooting

Inspect selection with `--collect-only`, plugins with `--trace-config`, setup with `--setup-show` and fixture dependencies with `--fixtures-per-test`. Check the configured async plugin and mode when async cases fail discovery.
