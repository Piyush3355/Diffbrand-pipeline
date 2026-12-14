"""Environment-backed runtime configuration for DiffBrand E2E runs."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path
from urllib.parse import urlsplit

from dotenv import load_dotenv

_PROJECT_ROOT = Path(__file__).resolve().parents[2]
load_dotenv(_PROJECT_ROOT / ".env")


def _require(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def _optional(name: str, default: str) -> str:
    value = os.getenv(name)
    return default if value is None or value.strip() == "" else value.strip()


def _bool(name: str, default: bool = False) -> bool:
    raw = os.getenv(name)
    if raw is None or raw.strip() == "":
        return default
    return raw.strip().lower() in {"1", "true", "yes", "on"}


@dataclass(frozen=True, slots=True)
class Settings:
    base_url: str
    auth_email: str
    auth_password: str
    workspace_slug: str
    headed: bool
    slow_mo_ms: int
    default_timeout_ms: int
    navigation_timeout_ms: int
    traces_dir: Path
    artifacts_dir: Path
    screenshots_dir: Path
    videos_dir: Path
    storage_state_path: Path
    trace_on_failure: bool
    record_video_mode: str
    allow_mutations: bool

    @property
    def login_url(self) -> str:
        return f"{self.base_url.rstrip('/')}/auth"

    def url(self, path: str) -> str:
        return f"{self.base_url.rstrip('/')}/{path.lstrip('/')}"

    def workspace_url(self, landing_url: str, path: str) -> str:
        """Use an explicitly configured workspace, or the login redirect default."""
        base = urlsplit(self.base_url)
        landing = urlsplit(landing_url)
        match = re.fullmatch(r"/([^/]+)/brand-brief/?", landing.path)
        if not match or (landing.scheme, landing.netloc) != (base.scheme, base.netloc):
            raise ValueError(
                f"Expected an authenticated workspace Brand Brief URL, got {landing_url!r}"
            )
        slug = self.workspace_slug if self.workspace_slug != "default" else match.group(1)
        if not re.fullmatch(r"[A-Za-z0-9_-]+", slug):
            raise ValueError("DIFFBRAND_WORKSPACE must be a workspace slug, not a URL")
        return f"{self.base_url.rstrip('/')}/{slug}/{path.lstrip('/')}"


def load_settings() -> Settings:
    artifacts = Path(_optional("E2E_ARTIFACTS_DIR", str(_PROJECT_ROOT / "artifacts")))
    video_mode = _optional("E2E_RECORD_VIDEO", "off").lower()
    if video_mode not in {"off", "critical_on_failure", "on_failure"}:
        raise ValueError(
            f"Invalid E2E_RECORD_VIDEO={video_mode!r}; expected off, critical_on_failure, or on_failure"
        )
    return Settings(
        base_url=_optional(
            "DIFFBRAND_BASE_URL",
            "https://brand-core-alchemy-38047.lovable.app",
        ),
        auth_email=_optional("DIFFBRAND_EMAIL", "piyush+automation@sattvabit.com"),
        auth_password=_require("DIFFBRAND_PASSWORD"),
        workspace_slug=_optional("DIFFBRAND_WORKSPACE", "default"),
        headed=_bool("E2E_HEADED", False),
        slow_mo_ms=int(_optional("E2E_SLOW_MO_MS", "0")),
        default_timeout_ms=int(_optional("E2E_DEFAULT_TIMEOUT_MS", "15000")),
        navigation_timeout_ms=int(_optional("E2E_NAVIGATION_TIMEOUT_MS", "30000")),
        traces_dir=artifacts / "traces",
        artifacts_dir=artifacts,
        screenshots_dir=artifacts / "screenshots",
        videos_dir=artifacts / "videos",
        storage_state_path=artifacts / "auth" / "storage_state.json",
        trace_on_failure=_bool("E2E_TRACE_ON_FAILURE", False),
        record_video_mode=video_mode,
        allow_mutations=_bool("E2E_ALLOW_MUTATIONS", False),
    )
