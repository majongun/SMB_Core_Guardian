from __future__ import annotations

from smb_guardian.framework.testcase import CaseContext, TestCase


def alternate_data_stream(ctx: CaseContext) -> None:
    path = ctx.path("ads.txt:guardian")
    ctx.client.script(f"put {ctx.client.quote_path(ctx.local_empty_file)} {ctx.client.quote_path(path)}")


STREAM_CASES = [
    TestCase("alternate data stream create", "CREATE", alternate_data_stream, feature="streams"),
]
