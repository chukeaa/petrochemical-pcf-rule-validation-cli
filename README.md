# 石化产品碳足迹规则校验与报告生成系统

一个可直接运行的 Python CLI，用于读取石化产品碳足迹统一示例数据，执行规则校验，并导出 JSON / Markdown 报告。

## 功能

- 支持 `required`、`enum`、`numeric_range`、`cross_field_compare`、`sum_match` 五类规则
- 支持对统一石化 PCF 数据集中的方法学字段、共享单元字段和产品级排放字段进行校验
- 支持合规样例和不合规样例的对比校验
- 导出机器可读的 JSON 报告和人工可读的 Markdown 报告

## 安装

```bash
python3.14 -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]"
```

## 运行

```bash
python -m app.main validate \
  --rules data/rules.json \
  --input data/input_invalid.json \
  --dict data/pcf_input.csv \
  --output-dir outputs/invalid
```

也可以运行合规样例：

```bash
python -m app.main validate \
  --rules data/rules.json \
  --input data/input_valid.json \
  --dict data/pcf_input.csv \
  --output-dir outputs/valid
```

## 测试

```bash
pytest
```

## 目录

```text
project-01-rule-validation-cli/
├── data/
├── src/app/
├── tests/
└── outputs/
```
