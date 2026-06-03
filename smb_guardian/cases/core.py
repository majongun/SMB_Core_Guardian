from __future__ import annotations

from smb_guardian.framework.testcase import CaseContext, TestCase


def _assert_list_contains(ctx: CaseContext, path_fragment: str) -> None:
    result = ctx.client.must_run([f"ls {ctx.client.quote_path(ctx.workdir)}"])
    if path_fragment not in result.combined_output:
        raise AssertionError(f"expected listing to contain {path_fragment!r}\n{result.combined_output}")


def create_file(ctx: CaseContext) -> None:
    path = ctx.path("create-file.txt")
    ctx.client.script(f"put {ctx.client.quote_path(ctx.local_empty_file)} {ctx.client.quote_path(path)}")
    _assert_list_contains(ctx, "create-file.txt")


def create_overwrite(ctx: CaseContext) -> None:
    path = ctx.path("overwrite.txt")
    ctx.client.script(
        f"put {ctx.client.quote_path(ctx.local_empty_file)} {ctx.client.quote_path(path)}",
        f"put {ctx.client.quote_path(ctx.local_small_file)} {ctx.client.quote_path(path)}",
    )
    _assert_list_contains(ctx, "overwrite.txt")


def read_empty(ctx: CaseContext) -> None:
    path = ctx.path("read-empty.txt")
    ctx.client.script(
        f"put {ctx.client.quote_path(ctx.local_empty_file)} {ctx.client.quote_path(path)}",
        f"get {ctx.client.quote_path(path)} -",
    )


def write_small(ctx: CaseContext) -> None:
    remote = ctx.path("write-small.txt")
    ctx.client.script(f"put {ctx.client.quote_path(ctx.local_small_file)} {ctx.client.quote_path(remote)}")
    _assert_list_contains(ctx, "write-small.txt")


def rename_file(ctx: CaseContext) -> None:
    old = ctx.path("rename-old.txt")
    new = ctx.path("rename-new.txt")
    ctx.client.script(
        f"put {ctx.client.quote_path(ctx.local_empty_file)} {ctx.client.quote_path(old)}",
        f"rename {ctx.client.quote_path(old)} {ctx.client.quote_path(new)}",
    )
    _assert_list_contains(ctx, "rename-new.txt")


def delete_file(ctx: CaseContext) -> None:
    path = ctx.path("delete-me.txt")
    ctx.client.script(
        f"put {ctx.client.quote_path(ctx.local_empty_file)} {ctx.client.quote_path(path)}",
        f"del {ctx.client.quote_path(path)}",
    )
    result = ctx.client.must_run([f"ls {ctx.client.quote_path(ctx.workdir)}"])
    if "delete-me.txt" in result.combined_output:
        raise AssertionError("deleted file is still visible")


def directory_lifecycle(ctx: CaseContext) -> None:
    nested = ctx.path("dir-a/dir-b")
    ctx.client.script(
        f"mkdir {ctx.client.quote_path(ctx.path('dir-a'))}",
        f"mkdir {ctx.client.quote_path(nested)}",
        f"rmdir {ctx.client.quote_path(nested)}",
        f"rmdir {ctx.client.quote_path(ctx.path('dir-a'))}",
    )


def query_directory(ctx: CaseContext) -> None:
    ctx.client.script(
        f"put {ctx.client.quote_path(ctx.local_empty_file)} {ctx.client.quote_path(ctx.path('query-directory.txt'))}"
    )
    _assert_list_contains(ctx, "query-directory.txt")


CORE_CASES = [
    TestCase("create file", "CREATE", create_file),
    TestCase("create overwrite", "CREATE", create_overwrite),
    TestCase("read empty file", "READ", read_empty),
    TestCase("write small file", "WRITE", write_small),
    TestCase("rename file", "SET_INFO", rename_file),
    TestCase("delete file", "SET_INFO", delete_file),
    TestCase("directory lifecycle", "QUERY_DIRECTORY", directory_lifecycle),
    TestCase("query directory", "QUERY_DIRECTORY", query_directory),
]
