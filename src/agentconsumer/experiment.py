"""Experiment tooling for Psychology consumer-decision & dark-pattern studies."""

from __future__ import annotations

import csv
import json
import random
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal

ConditionType = Literal["control", "generic_warning", "agentconsumer"]
CONDITIONS: tuple[ConditionType, ...] = ("control", "generic_warning", "agentconsumer")


@dataclass
class ExperimentTrial:
    participant_id: str
    condition: ConditionType
    vignette_id: str
    decision: str  # buy_now | wait_cooling_off | skip
    unchecked_addon: bool
    chose_bnpl: bool
    purchase_intention_1_7: int
    perceived_manipulation_1_7: int
    reaction_time_ms: int
    timestamp_utc: str = ""

    def __post_init__(self) -> None:
        if not self.timestamp_utc:
            self.timestamp_utc = datetime.now(timezone.utc).isoformat()


def assign_condition(seed: int | None = None) -> ConditionType:
    """Randomly assign a participant to one of the 3 experimental arms."""
    rng = random.Random(seed)
    return rng.choice(CONDITIONS)


def log_trial(trial: ExperimentTrial, log_path: Path) -> Path:
    """Append a single anonymized trial record to a JSONL file."""
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as fh:
        fh.write(json.dumps(asdict(trial)) + "\n")
    return log_path


def export_csv(log_path: Path, csv_path: Path) -> int:
    """Convert JSONL experiment logs into an SPSS/JASP/R-ready CSV file."""
    if not log_path.exists():
        return 0
    rows = [
        json.loads(line)
        for line in log_path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    if not rows:
        return 0

    fieldnames = list(ExperimentTrial.__dataclass_fields__.keys())
    csv_path.parent.mkdir(parents=True, exist_ok=True)
    with csv_path.open("w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    return len(rows)
