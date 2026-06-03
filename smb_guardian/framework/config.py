from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


@dataclass(frozen=True)
class Credentials:
    username: str
    password: str
    domain: str = ""


@dataclass(frozen=True)
class TargetConfig:
    server: str
    share: str
    credentials: Credentials
    smbclient: str = "smbclient"

    @property
    def unc(self) -> str:
        return f"//{self.server}/{self.share}"


@dataclass(frozen=True)
class RuntimeConfig:
    workdir_prefix: str = "smb_guardian"
    command_timeout_seconds: int = 30
    keep_workdir: bool = False


@dataclass(frozen=True)
class GuardianConfig:
    target: TargetConfig
    runtime: RuntimeConfig = field(default_factory=RuntimeConfig)
    users: dict[str, Credentials] = field(default_factory=dict)
    features: dict[str, bool] = field(default_factory=dict)


def load_config(path: str | Path) -> GuardianConfig:
    try:
        import yaml
    except ModuleNotFoundError as exc:
        raise RuntimeError("PyYAML is required to read testbed YAML. Install with: python -m pip install -e .") from exc

    raw = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
    target = raw.get("target") or {}
    runtime = raw.get("runtime") or {}

    credentials = Credentials(
        username=str(target.get("username", "")),
        password=str(target.get("password", "")),
        domain=str(target.get("domain", "")),
    )

    users = {
        name: Credentials(
            username=str(value.get("username", "")),
            password=str(value.get("password", "")),
            domain=str(value.get("domain", "")),
        )
        for name, value in (raw.get("users") or {}).items()
        if isinstance(value, dict)
    }

    return GuardianConfig(
        target=TargetConfig(
            server=str(target["server"]),
            share=str(target["share"]),
            credentials=credentials,
            smbclient=str(target.get("smbclient", "smbclient")),
        ),
        runtime=RuntimeConfig(
            workdir_prefix=str(runtime.get("workdir_prefix", "smb_guardian")),
            command_timeout_seconds=int(runtime.get("command_timeout_seconds", 30)),
            keep_workdir=bool(runtime.get("keep_workdir", False)),
        ),
        users=users,
        features={str(k): bool(v) for k, v in (raw.get("features") or {}).items()},
    )


def redact_config(config: GuardianConfig) -> dict[str, Any]:
    return {
        "target": {
            "server": config.target.server,
            "share": config.target.share,
            "username": config.target.credentials.username,
            "domain": config.target.credentials.domain,
            "password": "***",
        },
        "runtime": {
            "workdir_prefix": config.runtime.workdir_prefix,
            "command_timeout_seconds": config.runtime.command_timeout_seconds,
            "keep_workdir": config.runtime.keep_workdir,
        },
        "features": config.features,
    }
