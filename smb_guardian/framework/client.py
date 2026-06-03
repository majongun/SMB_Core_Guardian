from __future__ import annotations

import shlex
import subprocess
from dataclasses import dataclass
from pathlib import PurePosixPath

from smb_guardian.framework.config import Credentials, GuardianConfig


@dataclass(frozen=True)
class CommandResult:
    returncode: int
    stdout: str
    stderr: str

    @property
    def ok(self) -> bool:
        return self.returncode == 0

    @property
    def combined_output(self) -> str:
        return "\n".join(part for part in [self.stdout, self.stderr] if part)


class SmbClient:
    def __init__(self, config: GuardianConfig, credentials: Credentials | None = None) -> None:
        self.config = config
        self.credentials = credentials or config.target.credentials

    def run(self, commands: list[str], timeout_seconds: int | None = None) -> CommandResult:
        args = [
            self.config.target.smbclient,
            self.config.target.unc,
            "-U",
            self._user_arg(),
            "-m",
            "SMB3",
        ]
        for command in commands:
            args.extend(["-c", command])

        completed = subprocess.run(
            args,
            capture_output=True,
            text=True,
            timeout=timeout_seconds or self.config.runtime.command_timeout_seconds,
            check=False,
        )
        return CommandResult(completed.returncode, completed.stdout, completed.stderr)

    def must_run(self, commands: list[str], timeout_seconds: int | None = None) -> CommandResult:
        result = self.run(commands, timeout_seconds)
        if not result.ok:
            rendered = " ; ".join(commands)
            raise AssertionError(f"smbclient failed: {rendered}\n{result.combined_output}")
        return result

    def script(self, *commands: str) -> CommandResult:
        return self.must_run(list(commands))

    def quote_path(self, path: str | PurePosixPath) -> str:
        return shlex.quote(str(path).replace("\\", "/"))

    def _user_arg(self) -> str:
        user = self.credentials.username
        if self.credentials.domain:
            user = f"{self.credentials.domain}\\{user}"
        return f"{user}%{self.credentials.password}"

