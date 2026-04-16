from __future__ import annotations

import csv
import json
from pathlib import Path

from app.models import Rule


def load_rules(path: Path) -> list[Rule]:
    data = json.loads(path.read_text(encoding="utf-8"))
    return [Rule(**item) for item in data]


def load_input(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def load_dictionary(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))
