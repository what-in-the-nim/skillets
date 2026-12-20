# Python

Annotate parameters and returns, including constructors. Add local or field annotations when inference obscures intent. Use syntax supported by the project's minimum version. Investigate broad Any, unchecked casts and suppressions.

Prefer frozen dataclasses for internal values, TypedDict for established dictionary schemas, NamedTuple for tuple contracts, Enum for alternatives and the project's runtime validation tools at external boundaries. Use Protocol for meaningful behavioral contracts. Use keyword-only independent boolean options.

Give meaningful modules, public classes, functions, methods, properties and substantive private helpers concise docstrings. Explain construction and special methods when surprising. Empty package markers and obvious internals need no filler. Follow testing-principle for tests.

Start with a contract summary. When complexity warrants more, use applicable NumPy sections for shapes, units, ownership, errors or effects. Example excerpt for an existing implementation:

```python
def trim(samples: bytes, start: int) -> bytes:
    """Return signed 16-bit mono PCM beginning at a sample offset.

    Parameters
    ----------
    start : int
        Zero-based sample offset. The end offset yields empty audio.

    Raises
    ------
    ValueError
        If the buffer contains a partial sample or the offset is out of range.
    """
    if len(samples) % 2 or not 0 <= start <= len(samples) // 2:
        raise ValueError("Invalid PCM buffer or sample offset")

    return samples[start * 2:]
```

Read annotations as a caller. For a known collaborator, name its existing type or describe the small capability the caller supplies. An object annotation plus dynamic attribute lookup hides required methods from both readers and type checkers. Keep genuinely opaque pass-through values opaque.
