from __future__ import annotations

import json
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path

from smb_guardian.framework.config import GuardianConfig, redact_config
from smb_guardian.framework.testcase import SuiteResult


def print_summary(suite: SuiteResult) -> None:
    for result in suite.results:
        suffix = f" - {result.message}" if result.message else ""
        print(f"{result.status:4} {result.command:<15} {result.name}{suffix}")

    print()
    print("Total:")
    print(f"Pass: {suite.passed}")
    print(f"Fail: {suite.failed}")
    print(f"Skip: {suite.skipped}")


def write_json_report(suite: SuiteResult, config: GuardianConfig, report_dir: str | Path) -> Path:
    output_dir = Path(report_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    report_path = output_dir / f"smb-guardian-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}.json"
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "config": redact_config(config),
        "summary": {
            "pass": suite.passed,
            "fail": suite.failed,
            "skip": suite.skipped,
            "total": len(suite.results),
        },
        "results": [asdict(result) for result in suite.results],
    }
    report_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return report_path

