# Label exports

Use `title(text)` for a display label or `slug(text)` for its URL component. Both fold case, trim surrounding whitespace and collapse runs of whitespace.

| Input | Title | Slug |
| --- | --- | --- |
| `Night Market` | `night market` | `night-market` |
| `B2 West` | `b2 west` | `b2-west` |

## Development

Run `python3 -m unittest discover` with Python 3.11.
