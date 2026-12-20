# Predict the next variation

One speech provider with fixed caching can look up a validated immutable request inside a service. If several providers or cache policies are planned, make the caller depend on synthesis and compose a cache around the selected provider.

```python
provider = CachedProvider(azure, cache, namespace)
service = Conversation(speech=provider)
```

Include output-affecting configuration and isolation requirements in cache identity. A new provider can now use the same policy. Introduce a registry only if selection is dynamic. A one-off list transformation with no such variation stays a function.
