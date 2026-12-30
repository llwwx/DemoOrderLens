<div align="center">

<img src="assets/banner.zh-CN.svg" alt="DemoOrderLens · 答对转错与答错转对各一题" width="100%">

**比较少样本示例重排前后的逐题答案，即使准确率不变，也能发现原先答对的问题转错。**

[English](README.md) · **简体中文** · [持续集成](https://github.com/llwwx/DemoOrderLens/actions/workflows/ci.yml)

[快速开始](#快速开始) · [集成示例](#集成示例) · [输入与输出](#输入与输出) · [命令行参考](#命令行参考) · [开发验证](#开发验证)

</div>

选择提示词顺序时逐题查看差异。如果已有正确答案必须保持，就把 `lost_correct` 与准确率一起核对。

## 一分钟上手 · 准确率相同，答错的问题却变了

两种顺序的准确率都是 50%。变体答对了 `q2`，却丢掉原来唯一答对的 `q1`。即使允许全部预测翻转，设置 `max_regression_rate: 0` 仍会发现这种退化。

在仓库根目录使用 Python 3.11+，无需安装。

```bash
python demoorderlens.py examples/swapped_errors.json --json
```

[完整输入](examples/swapped_errors.json) · [完整报告](examples/swapped_errors.report.json) · 退出码 `1` · `summary`

```json
{
  "variants": 1,
  "queries": 2,
  "unstable_queries": 2,
  "max_flip_rate": 1.0,
  "worst_accuracy": 0.5,
  "reference_correct": 1,
  "max_regression_rate": 1.0
}
```

提供完整 `truth`，并将门槛设为 [0,1] 内的值，含边界。每个变体以 `lost_correct` 的数量除以**参考顺序答对的题数**。若参考顺序没有答对任何题，此项无定义，启用时会报输入错误。新答对的 `gained_correct` 和错到错的 `wrong_to_wrong` 分别列出。原翻转率检查仍生效。

<img src="assets/demo.zh-CN.svg" alt="swapped_errors.json 的终端结果及退出码 1" width="100%">

## 为什么用 DemoOrderLens

- 重排示例后答案翻转。
- 平均准确率掩盖不同错误。
- 最差顺序未被发现。

<img src="assets/concept.zh-CN.svg" alt="答对转错与答错转对各一题" width="100%">

`q1` 与 `q2` 的答案都从 A 变成 B。最初只答对了**一道题**，重排后该题答错，退化率为 1/1。

## 快速开始

在仓库根目录使用 **Python 3.11 或更高版本** 即可运行，只需标准库。

```bash
python demoorderlens.py examples/clean.json
python -m pip install .
demoorderlens examples/clean.json --json
```

下一条命令预期返回退出码 1。查看报告即可定位触发复核的原因。

```bash
demoorderlens examples/flagged.json
```

## 工作原理

按查询 ID 逐一比较各排列与基准。翻转率为标签发生变化的查询数除以查询总数。报告列出至少变化过一次的查询。提供 `truth` 后，最差准确率取基准及全部变体中的最低值。

## 集成示例

### 只改一处，验证判定边界

在内存中修改通过检查的样例，观察判定如何改变。原文件保持不变。

```python
import json
from pathlib import Path
from demoorderlens import analyze

path = Path("examples/clean.json")
payload = json.loads(path.read_text(encoding="utf-8"))
assert analyze(payload, path.parent)["ok"]
payload["variants"][0]["predictions"]["q1"] = "B"
report = analyze(payload, path.parent)
assert not report["ok"]
print(report["summary"])
```

预期摘要

```json
{
  "variants": 1,
  "queries": 2,
  "unstable_queries": 1,
  "max_flip_rate": 0.5,
  "worst_accuracy": 0.5
}
```

### 持续集成检查

安装后可在流水线中运行通过样例并保存 JSON 报告。将输入路径换成自己的文件即可执行相同检查。

```bash
demoorderlens examples/clean.json --json > report.json
```

## 输入与输出

`reference` 和 `variants` 中至少一个变体都需使用互不重复的非空字符串 `id`。各 `demo_order` 必须是同一组至少两个唯一示例 ID 的不同排列。非空的 `predictions` 和可选的 `truth` 必须覆盖完全相同的查询 ID，标签均为字符串。`max_flip_rate` 位于 [0, 1]。

下表列出 [clean.json](examples/clean.json) 和 [flagged.json](examples/flagged.json) 的字段。括号内为集合大小，横线表示该样例未提供此字段。

| 输入字段 | clean | flagged |
| --- | --- | --- |
| `reference` | 对象 (3) | 对象 (3) |
| `variants` | 数组 (1) | 数组 (1) |
| `truth` | 对象 (2) | 对象 (2) |
| `max_flip_rate` | `0.25` | `0.25` |

报告包含版本 `schema_version`、布尔判定 `ok`、摘要 `summary` 和明细 `details`。以下为两份样例的实测摘要。

| 摘要字段 | clean | flagged |
| --- | --- | --- |
| `variants` | `1` | `1` |
| `queries` | `2` | `2` |
| `unstable_queries` | `0` | `1` |
| `max_flip_rate` | `0.0` | `0.5` |
| `worst_accuracy` | `1.0` | `0.5` |

[clean.report.json](examples/clean.report.json) · [flagged.report.json](examples/flagged.report.json)

## 命令行参考

```text
demoorderlens [-h] [--version] [--json] input
```

使用 `--json` 输出结构化报告，`--version` 查看版本，`-h` 显示帮助。

| 退出码 | 含义 |
| ---: | --- |
| 0 | 输入通过了所配置的检查。 |
| 1 | 输入有效，检查结果需要复核。请查看 `details`。 |
| 2 | 命令或输入有误。请查看标准错误流后再试。 |

## 适用范围与限制

请固定模型、采样种子、模板、评估集和其他设置。工具只读取导出的预测，不运行模型。配对差异本身不能证明因果关系。

## 开发验证

<img src="assets/badges.zh-CN.svg" alt="Python 3.11+，零运行依赖，版本 0.1.0，Ruff 0.17.8，0BSD" height="22">

仓库的[工作流](.github/workflows/ci.yml)覆盖 Linux、Windows、macOS 和 Python 3.11、3.12。可在干净的环境中从仓库根目录用 Bash 复核。

```bash
python -m pip install build "ruff==0.17.8"
ruff check .
ruff format --check .
python -m build
python -m pip install dist/*.whl
python -m unittest discover -s tests -v
python tools/check_release.py
```

[测试](tests/) · [贡献指南](CONTRIBUTING.md) · [更新记录](CHANGELOG.md)

## 许可证

[Zero-Clause BSD (0BSD)](LICENSE)
