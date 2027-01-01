# pyWitnessDescription

把英文目击描述编码成一张 pandas 表格。每条描述占一行，可以查看原文、特征是否被提及、具体维度的取值和四种状态，并绘制频率图。

## 安装

在本项目根目录运行以下命令。可编辑安装后，修改源码无需重新安装。

```powershell
python -m pip install -e ".[plot]"
```

需要 Python 3.10 或更高版本。只做解析和统计时用 `python -m pip install -e .`，仅需 pandas。绘图还需要 Matplotlib。

在 Jupyter 中，可直接在所用内核执行以下命令，然后重启内核。

```python
%pip install -e "D:/PhD/Software/pyWitnessDescription[plot]"
```

## 分析一条或多条描述

```python
import pandas as pd
import pyWitnessDescription as pwd

descriptions = pd.Series([
    "Black short curly hair, low hairline, dark skin.",
    "Possibly brown or black hair, big blue eyes.",
    "I cannot remember his hair.",
    "No glasses.",
])

parser = pwd.DescriptionParser(descriptions)
parser.addParserBackend(pwd.ParserBackendMatch())
parser.addParserBackend(pwd.ParserBackendDictionaryContext())
featureTable = parser.parse()

print(featureTable[["Hair", "Hair status", "Hair length", "Hair texture", "Hair color"]])
```

`ParserBackendMatch` 查找明确的特征词和固定短语。`ParserBackendDictionaryContext` 根据词典把修饰词与附近的特征关联。两者可以独立使用，也可以同时使用。表格会合并重复的值。

分析 CSV 时，将示例中的 `descriptions` 换成一列文本，再执行相同的解析步骤。

```python
data = pd.read_csv("data.csv", encoding="utf-8-sig")
descriptions = data["VerbalDescription"].dropna()
```

这里选择排除缺失值，保留原始索引。解析器接受单个字符串、字符串列表或 Series。非字符串会触发异常，空字符串保留在分母中。请根据研究设计决定是否排除空白描述。

## 查看编码和统计结果

```python
codebook = pwd.DescriptionFeatureTable.codebook()
print(codebook[codebook["Feature"] == "Hair"])
print(pwd.FEATURES["Hair"])               # 查看原始词典与规则

print(featureTable.mention_counts())      # 特征和维度的计数
print(featureTable.status_counts())       # 每个特征的四种状态
print(featureTable.dimension_frequency()) # 全部维度的计数、分母和百分比
print(featureTable.dimension_frequency("Hair", denominator="feature"))
```

| 状态 | 含义 |
| --- | --- |
| `unmentioned` | 未识别到该特征 |
| `specified` | 有明确描述，包括明确否定，如 no glasses |
| `uncertain` | 描述者表示不确定或给出备选项 |
| `unknown` | 提到了该特征，但无法回忆或未提供可编码的细节 |

一个特征或维度在同一行最多计一次。维度按非空编码值计数，多个值用 ` | ` 分隔。不同维度可以同时出现，百分比无需合计为 100%。这些统计反映当前规则的识别结果，研究时可对照 `Description` 列抽查原文。

`denominator="all"` 使用所有传入的描述，`denominator="feature"` 使用提到相应特征的描述，包含不确定和未知状态。后者分母为零时，表中为 NaN，图中为 N/A。`include_other=False` 可排除 other 维度。

## 绘图

```python
import matplotlib.pyplot as plt

featureTable.plot_mention_frequency(top_n=10)
featureTable.plot_status_distribution(["Hair", "Eyes", "Age"], labels="percent")
fig = featureTable.plot_dimension_frequency("Hair", denominator="feature")
fig.savefig("hair.png", dpi=300, bbox_inches="tight")
plt.show()
```

## 从原项目迁移

旧代码中这三个模块的导入前缀从 `pyWitnessAI` 改为 `pyWitnessDescription`，也可直接从包顶层导入类。建议从原始描述重新运行解析。旧的 pickle 可能引用原模块路径。

| 文件 | 职责 |
| --- | --- |
| `DescriptionFeatureTable.py` | `FEATURES` 词典、特征表、状态、统计和绘图 |
| `DescriptionParser.py` | 接收描述、按顺序调用后端、合并结果 |
| `ParserBackends.py` | 关键词匹配、词典上下文和预留的后端接口 |

新增特征时，在 `FEATURES` 中添加词典条目，重启 Python 后重新解析。列名、状态和图表会随词典生成。研究中采用的 `Race` 映射是项目编码约定，部分国籍词也被映射成类别，不代表当事人的真实身份。换用其他研究样本前应复核规则。

spaCy 和 OpenAI 后端仅预留接口，当前分析在本地完成。后续计划见 `todolisl.txt`。

## 验证

安装后在项目根目录运行 `python -m unittest discover -s tests -v`。测试使用内置的短句，无需研究数据。未安装 Matplotlib 时跳过绘图测试。
