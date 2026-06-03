from __future__ import annotations

import argparse
import sys
import tempfile
import time
from pathlib import Path
from uuid import uuid4

from smb_guardian.cases import ALL_CASES
from smb_guardian.framework.client import SmbClient
from smb_guardian.framework.config import load_config
from smb_guardian.framework.report import print_summary, write_json_report
from smb_guardian.framework.testcase import CaseContext, SuiteResult, run_case


def parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run SMB Core Guardian smoke checks.")
    parser.add_argument("--config", default="config/testbed.yaml", help="Path to testbed YAML.")
    parser.add_argument("--report-dir", default="reports", help="Directory for JSON reports.")
    parser.add_argument("--case", action="append", help="Run only cases whose name contains this text.")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv or sys.argv[1:])
    config = load_config(args.config)
    client = SmbClient(config)
    workdir = f"{config.runtime.workdir_prefix}-{int(time.time())}-{uuid4().hex[:8]}"

    fixture_dir = tempfile.TemporaryDirectory(prefix="smb-guardian-")
    fixture_path = Path(fixture_dir.name)
    empty_file = fixture_path / "empty.bin"
    small_file = fixture_path / "small.txt"
    empty_file.write_bytes(b"")
    small_file.write_text("SMB Core Guardian\n", encoding="utf-8")

    client.must_run([f"mkdir {client.quote_path(workdir)}"])
    context = CaseContext(
        config=config,
        client=client,
        workdir=workdir,
        local_empty_file=empty_file.as_posix(),
        local_small_file=small_file.as_posix(),
    )

    selected_cases = ALL_CASES
    if args.case:
        filters = [value.lower() for value in args.case]
        selected_cases = [
            case for case in selected_cases if any(value in case.name.lower() for value in filters)
        ]

    suite = SuiteResult()
    try:
        for case in selected_cases:
            result = run_case(case, context)
            suite.results.append(result)
            suffix = f" - {result.message}" if result.message else ""
            print(f"{result.status:4} {result.command:<15} {result.name}{suffix}", flush=True)
    finally:
        if not config.runtime.keep_workdir:
            client.run(
                [
                    "recurse ON",
                    "prompt OFF",
                    f"del {client.quote_path(workdir)}/*",
                    f"rmdir {client.quote_path(workdir)}",
                ]
            )
        fixture_dir.cleanup()

    print()
    print_summary(suite)
    report_path = write_json_report(suite, config, args.report_dir)
    print(f"\nReport: {report_path}")
    return 1 if suite.failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
