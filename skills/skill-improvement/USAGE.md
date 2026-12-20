# Collect recorded usage

For Codex JSONL with per-response token_usage_record events, run from this skill directory with Python 3.10+. Select the smallest directory containing the session and its workers. Use a common ancestor for sessions spanning midnight. Read the lead ID from session_meta and root turn IDs from turn_context. Freeze a UTC cutoff at task completion or the last complete event of an active run. Use a private output directory outside the trace tree.

```sh
python3 scripts/collect_usage.py "$TRACES" --lead "$LEAD_ID" --turn "$ROOT_TURN" \
  --cutoff "$CUTOFF" --expect "$WORKER_ID" --rates "$RATES" > "$RUN/usage-records.json"
```

Repeat --turn for more turns. Supply --expect for each known worker, including nested agents. Omit it for solo runs. The collector also follows recorded start events and includes same-session workers and automatic reviewers matching the root turns. Reconcile the roster with dispatch history. For other trace layouts or providers, use their own usage metadata.

Omit --rates for token counts alone. To estimate cost, supply a local JSON object keyed by exact model ID for one verified pricing mode and service tier. Use USD per million uncached input, cached input and output, in that order. For example, these are fictional rates.

```json
{"example-model":{"standard":[2,0.1,10],"threshold":100000,"long":[4,0.2,15]}}
```

Omit threshold and long for flat pricing. The long rate applies to the entire response above the inclusive input threshold. Separate runs across tariff changes. Missing rates, missing cache counts and separately billed cache writes leave cost unknown. Preserve the pricing source and date in the ledger.

The JSON array contains one row per agent, model and effort. Agent span (first scoped context to last scoped event, including gaps) and top-level calls appear once per agent. Keep rows private because they include local paths. Exit 0 means selected usage was found, 1 emits partial rows with unknown coverage, and 2 rejects invalid input. Confirm final responses are present before treating an active snapshot as complete. For a discrepancy, retain the original records and investigate before pricing.

For a review, use the existing summarizer from the review skill directory after the run. Keep the new summary alongside the original metrics. It covers the full invocation including dispatch and automatic reviewers. Count each response once across both sources.

```sh
python3 scripts/review_tools.py usage "$RUN/usage-records.json" > "$RUN/usage-summary.json"
```
