"""User profile persistence for personalized rationality calibration."""

from __future__ import annotations

import json
from dataclasses import asdict
from pathlib import Path

from .models import UserProfile

DEFAULT_PROFILE_PATH = Path.home() / ".agentconsumer" / "profile.json"


def load_profile(path: Path | None = None) -> UserProfile:
    target = path or DEFAULT_PROFILE_PATH
    if not target.exists():
        return UserProfile()
    try:
        data = json.loads(target.read_text(encoding="utf-8"))
        return UserProfile(**{
            k: v for k, v in data.items() if k in UserProfile.__dataclass_fields__
        })
    except (OSError, json.JSONDecodeError, TypeError):
        return UserProfile()


def save_profile(profile: UserProfile, path: Path | None = None) -> Path:
    target = path or DEFAULT_PROFILE_PATH
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(asdict(profile), indent=2), encoding="utf-8")
    return target
