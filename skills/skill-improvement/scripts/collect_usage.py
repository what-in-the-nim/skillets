"""Export per-agent Codex JSONL usage for selected root turns."""

import argparse
import json
from datetime import datetime
from decimal import Decimal
from pathlib import Path


def instant(value: str) -> datetime:
    """Require an absolute cutoff across machines."""
    time = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if time.tzinfo is None:
        raise ValueError("Include the UTC offset")
    return time


def price(usage: dict, rate: dict) -> Decimal | None:
    """Price a response using inclusive input and a caller-selected USD tariff."""
    count = usage["input_tokens"]
    cached = usage.get("cached_input_tokens")
    if cached is None or usage.get("cache_write_input_tokens") or not rate:
        return None
    values = rate.get("long" if count > rate.get("threshold", count) else "standard")
    if values is None:
        return None
    regular, hit, output = (Decimal(str(v)) for v in values)
    if any(not v.is_finite() or v < 0 for v in (regular, hit, output)):
        raise ValueError("Invalid USD rate")
    return ((count - cached) * regular + cached * hit + usage["output_tokens"] * output) / 1_000_000


def add_response(row: dict, usage: dict, rate: dict) -> None:
    """Keep unknown cached counts and costs unknown across a segment."""
    for key in ("input_tokens", "output_tokens", "total_tokens", "cached_input_tokens"):
        if key == "cached_input_tokens" and usage.get(key) is None:
            row[key] = None
            continue
        if type(usage[key]) is not int or usage[key] < 0:
            raise ValueError(f"Invalid {key}")
        if row.get(key, 0) is not None:
            row[key] = row.get(key, 0) + usage[key]
    if (usage.get("cached_input_tokens") or 0) > usage["input_tokens"]:
        raise ValueError("Cached input exceeds input")
    reasoning = usage.get("reasoning_output_tokens", 0)
    if type(reasoning) is not int or not 0 <= reasoning <= usage["output_tokens"]:
        raise ValueError("Invalid reasoning output")
    if usage["input_tokens"] + usage["output_tokens"] != usage["total_tokens"]:
        raise ValueError("Reported total differs from input plus output")
    cost = price(usage, rate)
    if cost is None:
        row["cost_usd"] = None
    elif row.get("cost_usd", 0) is not None:
        row["cost_usd"] = row.get("cost_usd", 0) + cost
    row["responses"] += 1


def read_trace(path: Path, args: argparse.Namespace, expected: set[str], observed: set[str]) -> list[dict]:
    """Count only the trace owner's increments within the frozen scope."""
    segments = {}
    seen = {}
    active = False
    start = None
    calls = 0
    end = None
    effort = None
    with path.open() as stream:
        header = json.loads(next(stream, "{}"))
        if header.get("type") != "session_meta":
            return []
        meta = header["payload"]
        agent = meta["id"]
        if meta.get("session_id", agent) != args.lead:
            return []
        if not path.stem.endswith("-" + agent) and path.stem != agent:
            raise ValueError(f"Trace identity mismatch in {path}")
        source = meta.get("source")
        child = source.get("subagent", {}) if isinstance(source, dict) else {}
        role = child.get("thread_spawn", {}).get("agent_path", child.get("other", "unknown"))
        if agent == args.lead:
            role = "lead"
        for line in stream:
            event = json.loads(line)
            timestamp = instant(event["timestamp"])
            if timestamp > args.cutoff:
                continue
            data = event["payload"]
            if event["type"] == "turn_context":
                active = (data.get("root_turn_id") or data["turn_id"]) in args.turn
                effort = data.get("effort")
                if active:
                    expected.add(agent)
            if active:
                start = start or timestamp
                end = timestamp
                if event["type"] == "response_item" and data["type"] in (
                    "function_call", "custom_tool_call", "web_search_call"
                ):
                    calls += 1
            if active and event["type"] == "event_msg":
                item = data.get("item", {})
                if item.get("type") == "SubAgentActivity" and item.get("kind") == "started":
                    expected.add(item["agent_thread_id"])
            if event["type"] == "event_msg" and data.get("type") == "task_complete":
                active = False
            if event["type"] != "token_usage_record" or data["root_turn_id"] not in args.turn:
                continue
            if data["thread_id"] != agent or data["session_id"] != args.lead:
                raise ValueError(f"Usage identity mismatch in {path}")
            key = data["response_id"]
            if not key:
                raise ValueError("Missing response ID")
            record = (data["model"], data["usage"], data["root_turn_id"])
            if key in seen:
                if seen[key] != record:
                    raise ValueError(f"Conflicting response {key}")
                continue
            seen[key] = record
            if agent == args.lead:
                observed.add(data["root_turn_id"])
            model = data["model"]
            row = segments.setdefault((model, effort), dict(
                agent_id=agent, parent_id=meta.get("parent_thread_id"), role=role,
                model=model, effort=effort, responses=0, trace=str(path),
            ))
            add_response(row, data["usage"], args.rates.get(model, {}))
    if start and end and segments:
        first = next(iter(segments.values()))
        first["agent_tool_calls"] = calls
        first["agent_span_seconds"] = (end - start).total_seconds()
    return list(segments.values())


def main() -> None:
    """Emit review-compatible rows and explicit unknowns for unavailable agents."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directory", type=Path)
    parser.add_argument("--lead", required=True)
    parser.add_argument("--turn", action="append", required=True)
    parser.add_argument("--cutoff", type=instant, required=True)
    parser.add_argument("--expect", action="append", default=[])
    parser.add_argument("--rates", type=Path)
    args = parser.parse_args()
    try:
        args.rates = json.loads(args.rates.read_text()) if args.rates else {}
        expected = {args.lead, *args.expect}
        observed = set()
        found = set()
        rows = []
        if not args.directory.is_dir():
            raise ValueError("Trace directory missing")
        for path in sorted(args.directory.rglob("*.jsonl")):
            segments = read_trace(path, args, expected, observed)
            if segments:
                agent = segments[0]["agent_id"]
                if agent in found:
                    raise ValueError(f"Duplicate trace for {agent}")
                found.add(agent)
                rows.extend(segments)
        missing = expected - found
        for turn in sorted(set(args.turn) - observed):
            rows.append(dict(agent_id=args.lead, root_turn_id=turn, coverage="unknown"))
        rows.extend(dict(agent_id=agent, coverage="unknown") for agent in sorted(missing - {args.lead}))
        print(json.dumps(rows, indent=2, default=float, allow_nan=False))
        if missing or set(args.turn) - observed:
            parser.exit(1, "Incomplete usage coverage\n")
    except (OSError, ValueError, KeyError, TypeError, AttributeError, ArithmeticError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
