from __future__ import annotations

from smb_guardian.framework.client import SmbClient
from smb_guardian.framework.testcase import CaseContext, SkipCase, TestCase


def readonly_cannot_write(ctx: CaseContext) -> None:
    readonly = ctx.config.users.get("readonly")
    if readonly is None:
        raise SkipCase("readonly user is not configured")

    path = ctx.path("acl-readonly-deny.txt")
    readonly_client = SmbClient(ctx.config, readonly)
    result = readonly_client.run(
        [f"put {readonly_client.quote_path(ctx.local_empty_file)} {readonly_client.quote_path(path)}"]
    )
    if result.ok:
        raise AssertionError("readonly user unexpectedly wrote a file")


ACL_CASES = [
    TestCase("readonly user cannot write", "ACL", readonly_cannot_write, feature="acl"),
]
