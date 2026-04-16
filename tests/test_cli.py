from pathlib import Path

from typer.testing import CliRunner

from app.main import app


runner = CliRunner()
DATA_DIR = Path(__file__).resolve().parents[1] / "data"


def test_cli_generates_reports(tmp_path: Path) -> None:
    result = runner.invoke(
        app,
        [
            "validate",
            "--rules",
            str(DATA_DIR / "rules.json"),
            "--input",
            str(DATA_DIR / "input_invalid.json"),
            "--dict",
            str(DATA_DIR / "pcf_input.csv"),
            "--output-dir",
            str(tmp_path),
        ],
    )
    assert result.exit_code == 0
    assert (tmp_path / "report_invalid.json").exists()
    assert (tmp_path / "report_invalid.md").exists()

