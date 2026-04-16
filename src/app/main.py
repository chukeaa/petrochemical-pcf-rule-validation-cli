from __future__ import annotations

from pathlib import Path

import typer

from app.loaders import load_dictionary, load_input, load_rules
from app.reporters import export_json, export_markdown
from app.rule_engine import build_report

app = typer.Typer(help="石化产品碳足迹规则校验与报告生成 CLI", add_completion=False)


@app.callback()
def cli() -> None:
    """CLI entrypoint."""


@app.command("validate")
def validate(
    rules: Path = typer.Option(..., exists=True, readable=True, help="规则文件路径"),
    input_path: Path = typer.Option(..., "--input", exists=True, readable=True, help="输入 JSON 路径"),
    dict_path: Path = typer.Option(..., "--dict", exists=True, readable=True, help="字段字典 CSV 路径"),
    output_dir: Path = typer.Option(..., help="输出目录"),
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    loaded_rules = load_rules(rules)
    payload = load_input(input_path)
    load_dictionary(dict_path)

    report = build_report(
        rules=loaded_rules,
        payload=payload,
        input_file=input_path,
        dictionary_file=dict_path,
    )

    stem = input_path.stem.replace("input_", "report_")
    json_path = output_dir / f"{stem}.json"
    markdown_path = output_dir / f"{stem}.md"
    templates_dir = Path(__file__).resolve().parent / "templates"
    export_json(report, json_path)
    export_markdown(report, markdown_path, templates_dir)

    typer.echo(f"Report status: {report.summary.status}")
    typer.echo(f"JSON report: {json_path}")
    typer.echo(f"Markdown report: {markdown_path}")


if __name__ == "__main__":
    app()
