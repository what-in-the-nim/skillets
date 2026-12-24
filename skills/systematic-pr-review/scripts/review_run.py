"""Prepare and finalize private review runs with the existing report validator."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from pathlib import Path

from render_report import build_report, has_text, require
from review_tools import PROFILES, load, reviewer_count, usage


def save(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, indent=2) + "\n")


def recheck(previous: Path, delta: dict, pins: dict, pr: str, risk: str) -> dict:
    """Select obligations conservatively, including both sides of renames."""
    old = load(previous / "review.json")
    ledger = load(previous / "accepted.json")
    require(
        all(old[k] == ledger[k] for k in ("pr", "base_sha", "head_sha")),
        "Mixed previous records",
    )
    require(
        old["pr"] == pr and old["head_sha"] == delta["fix_from"] and all(delta[k] == pins[k] for k in pins),
        "Wrong previous review or delta",
    )
    changed = {path for f in delta["files"] for path in f["paths"]}
    dependencies = {o["id"]: set(o.get("dependencies", [])) for o in old["obligations"]}
    unknown = changed.difference(*dependencies.values())
    broad = bool(unknown or old["base_sha"] != pins["base_sha"] or old["risk"] != risk)
    invalid = [key for key, paths in dependencies.items() if broad or not paths or paths & changed]
    return {
        "previous_base": old["base_sha"],
        "previous_head": old["head_sha"],
        "prior_findings": ledger["findings"],
        "reopen_discovery": broad,
        "invalidated_obligations": invalid,
        "obligations": [{**o, "status": "UNVERIFIED", "evidence": "Pending"} for o in old["obligations"]],
        "tracking": [
            {"id": f["id"], "previous": f["status"], "current": "", "evidence": ""}
            for f in ledger["findings"]
        ],
    }


def initialize(
    root: Path,
    scope: dict,
    pr: str,
    risk: str,
    passes: list,
    previous: Path | None = None,
    delta: dict | None = None,
    approval_policy: str | None = None,
) -> None:
    """Pin assignments before dispatch and seed only unexamined coverage."""
    require(approval_policy is None or has_text(approval_policy), "Approval policy requires a nonempty source")
    pins = {key: scope[key] for key in ("base_sha", "head_sha")}
    require(
        passes and all(re.fullmatch(r"[\w-]+", p["id"]) for p in passes),
        "Invalid pass IDs",
    )
    require(len({p["id"] for p in passes}) == len(passes), "Duplicate pass IDs")
    history = recheck(previous, delta or scope, pins, pr, risk) if previous else {}
    require(previous or not (delta or scope.get("fix_from")), "Supply the prior run")
    require(
        not (scope.get("fix_from") and history["reopen_discovery"]),
        "Reopen full discovery",
    )
    root.mkdir(mode=0o700)
    if history:
        save(root / "history.json", history)
    save(root / "scope.json", scope)
    assignments = {**pins, "passes": passes, "pr": pr, "risk": risk}
    if approval_policy:
        assignments["approval_policy"] = approval_policy
    save(root / "assignments.json", assignments)
    save(
        root / "judgment.json",
        {
            "summary": "",
            "independence": "",
            "budget_exhausted": False,
            "checks": [],
            "limitations": [],
            "obligations": [],
            "decisions": [],
            **history,
            "file_coverage": [
                {"path": f["paths"][-1], "status": "UNREVIEWED", "evidence": "Pending"}
                for f in scope["files"]
            ],
        },
    )


def digest(package: dict) -> str:
    return hashlib.sha256(json.dumps(package, sort_keys=True).encode()).hexdigest()


def import_evidence(root: Path, package: dict) -> None:
    """Store external claims separately from independent observations."""
    pins = load(root / "assignments.json")
    require(package["schema"] == "review-input/v1", "Unsupported evidence format")
    require(
        str(package["pr"]) == pins["pr"]
        and package["base"] == pins["base_sha"]
        and package["head"] == pins["head_sha"],
        "Evidence belongs to another review",
    )
    require(
        isinstance(package["claims"], dict) and package["claims"],
        "Missing external claims",
    )
    require(
        isinstance(package["discussion"], str) and package["discussion"].strip(),
        "Missing discussion revision",
    )
    path = root / "input.json"
    require(not path.exists(), "Use a fresh run for changed evidence")
    judgment = load(root / "judgment.json")
    current = {o["id"]: o for o in judgment["obligations"]}
    for key, claim in package["claims"].items():
        require(key.strip() and isinstance(claim, str) and claim.strip(), "Invalid claim")
        if key in current:
            require(current[key]["obligation"] == claim, "Reconcile conflicting obligation IDs")
            current[key].update(status="UNVERIFIED", evidence="Pending")
        else:
            judgment["obligations"].append(
                {
                    "id": key,
                    "obligation": claim,
                    "status": "UNVERIFIED",
                    "evidence": "Pending",
                }
            )
    save(root / "judgment.json", judgment)
    save(root / "input-pin.json", {"digest": digest(package)})
    save(path, package)


def adjudicate(root: Path, judgment: dict, pins: dict) -> dict:
    decisions = judgment.pop("decisions")
    findings = judgment.pop("prior_findings", [])
    if (root / "history.json").exists():
        prior = load(root / "history.json")
        require(judgment["previous_head"] == prior["previous_head"], "Wrong prior head")
        if "previous_base" in prior:
            require(judgment.get("previous_base") == prior["previous_base"], "Wrong prior base")
        require(
            set(prior["invalidated_obligations"]) <= set(judgment["invalidated_obligations"])
            and {o["id"] for o in prior["obligations"]} <= {o["id"] for o in judgment["obligations"]},
            "Lost prior obligations",
        )
        tracking = judgment["tracking"]
        expected = {f["id"]: f["status"] for f in prior["prior_findings"]}
        require(
            len(tracking) == len(expected) == len(findings)
            and {t["id"]: t["previous"] for t in tracking} == expected
            and {t["id"]: t["current"] for t in tracking} == {f["id"]: f["status"] for f in findings}
            and all(t["evidence"].strip() for t in tracking),
            "Verify every previous finding",
        )
    else:
        require(not findings and "previous_head" not in judgment, "Supply the prior run")
    for decision in decisions:
        if decision["status"] == "ACCEPTED":
            finding = decision.pop("finding")
            require(finding["status"] != "RESOLVED", "New finding marked resolved")
            finding.setdefault("id", "F-" + decision["candidate_id"])
            decision["finding_id"] = finding["id"]
            findings.append(finding)
    return {**pins, "decisions": decisions, "findings": findings}


def statistics(passes: list, decisions: list, coordinator: dict) -> tuple[dict, list]:
    rows = [p.get("usage", {}) for p in passes] + [coordinator]
    metrics = usage(rows)
    metrics.update(
        candidates=sum(len(p["candidates"]) for p in passes),
        accepted=sum(d["status"] == "ACCEPTED" for d in decisions),
        duplicates=sum(d["status"] == "DUPLICATE" for d in decisions),
    )
    new = {d["candidate_id"] for d in decisions if d["status"] == "ACCEPTED"}
    models = [
        {
            "role": p["id"],
            "model": p.get("model", "unknown"),
            "effort": p.get("effort", "unknown"),
            "new_findings": sum(c["id"] in new for c in p["candidates"]),
        }
        for p in passes
    ]
    return metrics, models


def validate_evidence(root: Path, review: dict) -> dict | None:
    require(
        review["summary"].strip() and review["independence"].strip(),
        "Describe scope and independence",
    )
    require(
        review["phase"] == "verification" or not review.get("tracking"),
        "Tracking requires verification",
    )
    package = None
    if (root / "input-pin.json").exists():
        package = load(root / "input.json")
        require(
            digest(package) == load(root / "input-pin.json")["digest"]
            and package["head"] == review["head_sha"]
            and package["base"] == review["base_sha"]
            and str(package["pr"]) == review["pr"],
            "Mismatched evidence",
        )
        require(
            package["claims"].items() <= {(o["id"], o["obligation"]) for o in review["obligations"]},
            "Missing imported claims",
        )
    for obligation in review["obligations"]:
        require(
            obligation["status"] == "UNVERIFIED" or obligation["evidence"] != "Pending",
            "Provide obligation evidence",
        )
    for file in review["file_coverage"]:
        require(
            file["status"] == "UNREVIEWED" or file["evidence"] != "Pending",
            "Provide path evidence",
        )
    return package


def export_receipt(
    root: Path, package: dict, review: dict, findings: list, verdict: str, *, independent: bool, delta: bool
) -> None:
    verified = {o["id"] for o in review["obligations"] if o["status"] == "PASS"}
    opened = [f["id"] for f in findings if f["status"] != "RESOLVED"]
    passed = (
        independent
        and package["claims"].keys() <= verified
        and not opened
        and not delta
        and verdict == "NO_BLOCKING_FINDINGS"
    )
    save(
        root / "receipt.json",
        {
            "schema": "review-receipt/v1",
            "pr": review["pr"],
            "base": review["base_sha"],
            "head": review["head_sha"],
            "discussion": package["discussion"],
            "independent": independent,
            "findings_open": opened,
            "input_digest": digest(package),
            "verdict": "pass" if passed else "blocked",
            "review_verdict": verdict,
            "scope": "delta" if delta else "full",
            "evidence": str((root / "report.md").resolve()),
        },
    )


def assemble(root: Path, head: str, *, independent: bool = False) -> dict:
    """Expand decisions once and render only reconciled evidence."""
    output = root / "receipt.json"
    output.unlink(missing_ok=True)
    scope = load(root / "scope.json")
    assigned = load(root / "assignments.json")
    judgment = load(root / "judgment.json")
    passes = []
    for entry in assigned["passes"]:
        key = entry["id"]
        require(re.fullmatch(r"[\w-]+", key), "Invalid pass ID")
        receipt = load(root / f"pass-{key}.json")
        require(receipt["id"] == key, "Wrong pass receipt")
        passes.append(receipt)
    pins = {k: assigned[k] for k in ("pr", "base_sha", "head_sha")}
    accepted = adjudicate(root, judgment, pins)
    metrics, models = statistics(passes, accepted["decisions"], judgment.pop("coordinator_usage", {}))
    _, cap, clean, _ = PROFILES[assigned["risk"]]
    review = {
        **judgment,
        **pins,
        "risk": assigned["risk"],
        "round_cap": cap,
        "clean_required": clean,
        "phase": "verification" if "previous_head" in judgment else "discovery",
        "models": models,
        "usage": metrics,
        "approval_policy": assigned.get("approval_policy"),
        "fresh_context": independent,
    }
    package = validate_evidence(root, review)
    report = build_report(
        review,
        scope,
        accepted,
        final_head=head,
        candidate_passes=passes,
        assignments=assigned,
    )
    save(root / "accepted.json", accepted)
    save(root / "review.json", review)
    save(root / "metrics.json", metrics)
    (root / "report.md").write_text(report.markdown)
    (root / "summary.md").write_text(report.summary)
    if package:
        export_receipt(
            root,
            package,
            review,
            accepted["findings"],
            report.verdict,
            independent=independent,
            delta=bool(scope.get("fix_from")),
        )
    return metrics


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    init = commands.add_parser("init")
    init.add_argument("root", type=Path)
    init.add_argument("scope")
    init.add_argument("pr")
    init.add_argument("risk", choices=PROFILES)
    init.add_argument("passes", nargs="?", help="Optional JSON array of pass assignments")
    init.add_argument("--concern", action="append")
    init.add_argument("--previous", type=Path)
    init.add_argument("--delta", help="Fix inventory when retaining full scope")
    init.add_argument("--approval-policy", help="Source of a fresh-context review requirement")
    evidence = commands.add_parser("evidence")
    evidence.add_argument("root", type=Path)
    evidence.add_argument("package")
    finish = commands.add_parser("finalize")
    finish.add_argument("root", type=Path)
    finish.add_argument("head")
    finish.add_argument("--independent", action="store_true", help="Attest fresh-context review")
    args = parser.parse_args()
    try:
        if args.command == "init":
            if args.passes:
                require(not args.concern, "Choose custom passes or adaptive routing")
                passes = load(args.passes)
            else:
                count = reviewer_count(args.risk, args.concern)
                passes = [{"id": f"review-{i+1}", "kind": "DISCOVERY", "round": 1} for i in range(count)]
                passes.extend(
                    {"id": f"audit-{i+1}", "kind": "AUDIT", "round": i + 2}
                    for i in range(PROFILES[args.risk][2])
                )
                for i, concern in enumerate(args.concern or []):
                    passes[i % count].setdefault("concerns", []).append(concern)
            initialize(
                args.root,
                load(args.scope),
                args.pr,
                args.risk,
                passes,
                args.previous,
                load(args.delta) if args.delta else None,
                args.approval_policy,
            )
        elif args.command == "evidence":
            import_evidence(args.root, load(args.package))
        else:
            print(json.dumps(assemble(args.root, args.head, independent=args.independent)))
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
