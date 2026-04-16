from pathlib import Path

from app.loaders import load_input, load_rules
from app.rule_engine import build_report


DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def test_valid_input_passes() -> None:
    report = build_report(
        rules=load_rules(DATA_DIR / "rules.json"),
        payload=load_input(DATA_DIR / "input_valid.json"),
        input_file=DATA_DIR / "input_valid.json",
        dictionary_file=DATA_DIR / "pcf_input.csv",
    )
    assert report.summary.status == "pass"
    assert report.summary.failed_rules == 0


def test_invalid_input_fails() -> None:
    report = build_report(
        rules=load_rules(DATA_DIR / "rules.json"),
        payload=load_input(DATA_DIR / "input_invalid.json"),
        input_file=DATA_DIR / "input_invalid.json",
        dictionary_file=DATA_DIR / "pcf_input.csv",
    )
    assert report.summary.status == "fail"
    assert report.summary.failed_rules == 6
