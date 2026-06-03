from __future__ import annotations

from smb_guardian.framework.testcase import CaseContext, SkipCase, TestCase


def byte_range_lock_smoke(ctx: CaseContext) -> None:
    raise SkipCase("byte-range lock requires smbprotocol support in the next layer")


LOCK_CASES = [
    TestCase("byte range lock blocks conflicting writer", "LOCK", byte_range_lock_smoke, feature="lock"),
]

