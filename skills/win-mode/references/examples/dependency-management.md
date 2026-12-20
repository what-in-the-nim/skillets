# Choose dependencies callers understand

Compare these call sites for a player that owns its queue and counters.

```python
player = Player(transport, audio_format, Queue(), Counters(), Clock())
player = Player(transport, audio_format)
```

The second keeps internal construction private. If playback depends on simulated time, supply a time source at the boundary that needs it. If several players must synchronize, an explicitly shared clock makes sense. Packing every dependency into one bag still forces the caller to understand all of them.
