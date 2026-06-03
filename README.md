# SMB Core Guardian

SMB Core Guardian is a CI-oriented smoke guardian for SMB protocol health checks.
It is intentionally not a full SMB specification test suite. The goal is to
finish in about 30 minutes and catch the regressions that usually break core
file-system semantics after SMB server changes.

## Scope

The first layer covers the operations that most often expose regressions:

- `CREATE`
- `CLOSE`
- `READ`
- `WRITE`
- `QUERY_DIRECTORY`
- `SET_INFO` for rename and delete
- Optional `ACL`
- Optional `LOCK`
- Optional alternate data streams

The default runner uses `smbclient` because it behaves like a real Linux SMB
client and is stable enough for smoke coverage. Lower-level cases can be added
later with `smbprotocol`.

## Quick Start

Install dependencies:

```bash
python -m pip install -e .
```

Create a testbed config:

```bash
cp config/testbed.example.yaml config/testbed.yaml
```

Edit `config/testbed.yaml`, then run:

```bash
python -m smb_guardian --config config/testbed.yaml
```

Run a subset:

```bash
python -m smb_guardian --config config/testbed.yaml --case rename
```

## Reports

The runner prints a terminal summary and writes a JSON report under `reports/`:

```text
PASS CREATE          create file
PASS READ            read empty file
PASS SET_INFO        rename file

Total:
Pass: 8
Fail: 0
Skip: 3
```

## Testbed Notes

Use a disposable share. The runner creates a unique working directory and
removes it at the end unless `runtime.keep_workdir` is enabled.

Feature flags are disabled by default for cases that require extra server or
account setup:

- `features.acl`
- `features.lock`
- `features.streams`

## Roadmap

- Add real byte-range lock and share-mode cases with `smbprotocol`.
- Add Windows-client comparison jobs.
- Add metadata cases for timestamps, readonly, hidden, and sparse files.
- Add JUnit XML output for CI systems.

