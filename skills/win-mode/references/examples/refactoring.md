# Replace a recurring patch

A resolver repeats the global fallback inside branches for sessions with and without a voice. Adding a company default twice would spread a single precedence rule. For cheap fields where blank values mean absent, make the ordering explicit.

```python
def resolve_voice(request: Request, session: Session | None,
                  company: Company, config: Config) -> str:
    """Select the first configured voice in priority order."""
    candidates = (
        request.voice,
        session.voice if session is not None else None,
        company.default_voice,
        config.default_voice,
    )
    for voice in candidates:
        if voice:
            return voice

    raise ValueError("Voice is required")
```

Use sequential guards if later reads are costly or have side effects. Verify precedence with competing values, missing sessions and total absence. Preserve the established error contract.
