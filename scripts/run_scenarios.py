"""Run every scripted scenario and write transcripts (Markdown + JSON) for the report.

Usage:  python scripts/run_scenarios.py
Output: transcripts/<ID>.md, transcripts/all_transcripts.md, transcripts/results.json
The date is pinned to 2026-12-03 and a fresh bookings file is used, so output is reproducible.
"""
from __future__ import annotations

import json
import sys
import tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "tests")]

from scenarios import SCENARIOS  # noqa: E402
from triage_assistant.dialogue import DialogueManager  # noqa: E402
from triage_assistant.mock_services import OPDService  # noqa: E402

TODAY = date(2026, 12, 3)
OUT = ROOT / "transcripts"


def run(scenario: dict, bookings: Path) -> dict:
    service = OPDService(bookings_path=bookings, today_fn=lambda: TODAY)
    dm = DialogueManager(service=service, today_fn=lambda: TODAY)
    lines = [f"## {scenario['id']}: {scenario['title']}", "", f"**Goal:** {scenario['goal']}  ",
             f"**Reference date:** {TODAY:%a %d %b %Y}", "", f"**Bot:** {dm.greet()}", ""]
    for turn in scenario["turns"]:
        if turn == "<OUTAGE>":
            service.simulate_outage(1)
            lines += ["> _[test harness: next mock OPD service call will fail]_", ""]
            continue
        reply = dm.handle(turn)
        actions = dm.history[-1].actions
        lines += [f"**User:** {turn}", ""]
        if actions:
            def detail(a):
                for k in ("result", "token_id", "reason", "error", "type", "trigger", "to"):
                    if a.get(k):
                        return f"→{a[k]}"
                return ""
            shown = [a["action"] + detail(a) for a in actions]
            lines += [f"> _system actions: {', '.join(shown)}_", ""]
        lines += ["**Bot:** " + reply.replace("\n", "  \n"), ""]

    checks = []
    for key, expected in scenario["expect"].items():
        actual = getattr(dm.state, key)
        checks.append({"field": key, "expected": expected, "actual": actual, "pass": actual == expected})
    passed = all(c["pass"] for c in checks)
    lines += ["**Final state checks:**", "", "| Field | Expected | Actual | Result |", "|---|---|---|---|"]
    lines += [f"| {c['field']} | {c['expected']} | {c['actual']} | {'PASS' if c['pass'] else 'FAIL'} |" for c in checks]
    if dm.state.token:
        lines += ["", f"Token stored by mock service: `{dm.state.token['token_id']}`"]
    lines.append("")
    return {"id": scenario["id"], "title": scenario["title"], "passed": passed, "checks": checks,
            "turns": [h.__dict__ for h in dm.history], "markdown": "\n".join(lines)}


def main() -> int:
    OUT.mkdir(exist_ok=True)
    results = []
    with tempfile.TemporaryDirectory() as tmp:
        for sc in SCENARIOS:
            res = run(sc, Path(tmp) / f"{sc['id']}.json")
            (OUT / f"{sc['id']}.md").write_text(res["markdown"], encoding="utf-8")
            results.append(res)
            print(f"{'PASS' if res['passed'] else 'FAIL'}  {sc['id']:5} {sc['title']}")
    (OUT / "all_transcripts.md").write_text(
        "# Conversation transcripts (Group 146 — Hospital Department Triage Assistant)\n\n"
        + "\n---\n\n".join(r["markdown"] for r in results), encoding="utf-8")
    (OUT / "results.json").write_text(
        json.dumps([{k: v for k, v in r.items() if k != "markdown"} for r in results], indent=2, default=str),
        encoding="utf-8")
    n = sum(r["passed"] for r in results)
    print(f"\n{n}/{len(results)} scenarios passed. Transcripts in {OUT.relative_to(ROOT)}/")
    return 0 if n == len(results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
