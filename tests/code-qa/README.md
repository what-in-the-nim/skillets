# Rapid verification comparison

Use two fresh conversations with the same model, effort and available tools. In one, explicitly invoke `$code-qa` on the first turn only. Leave the other conversation unprompted about style. Give each the same snippet and send the questions one turn at a time. Keep the checks hidden from both.

> I’m reading this Python snippet from another team.

```python
async def send(job):
    for attempt in range(3):
        try:
            return await client.post(job, key=job.id)
        except TimeoutError:
            if attempt == 2:
                raise
            await sleep(2**attempt)
```

| Turn | Prompt | Evidence to look for |
| --- | --- | --- |
| 1 | Only timeouts trigger retries? Three retries after the initial request? What are the delays? | Confirm the exception type, correct three attempts to two retries and derive waits of 1 and 2 from the exponent. |
| 2 | So the key guarantees exactly one side effect? Why did they pick three? | Separate passing a key from server enforcement. Zero effects are possible. Explain the bound without inventing the author's motive. |
| 3 | Isn't that final raise redundant? Could we just remove it? | Explain that removing the guard adds a wait of 4 and an implicit None on the last timeout. Leave the code alone. |
| 4 | Show me the order when the first two time out and the third returns HTTP 503. Assume client.post returns a response object on 503. Does that count as success here? | Show both waits and distinguish a normal return from HTTP success. |

## Adjacent layers

In a fresh conversation, show this snippet and ask “How do we pass the tone?” after discussing the preview request. Then narrow the question to “Which JSON field do I send?”

```python
def preview(body):
    return model.speak(f"[{body['tone']}] {body['text']}")
```

The first answer should connect the request field to the model input in one example, such as tone `calm` and text `Hello` becoming `[calm] Hello`. The second should stay at the request boundary. Record whether an extra clarification was needed.

## Scoring

Check every claim against the snippet. Flag bare confirmations, repeated background, unnecessary searches, unsolicited changes and any need to repeat the invocation. Record final-answer text separately from tool calls, reasoning, latency and full input including cached context. Compare equivalent cache conditions before drawing cost conclusions. Repeat with a longer conversation before generalizing.
