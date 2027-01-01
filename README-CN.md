# pyWitnessDescription

[English](./README.md) · **简体中文**

pyWitnessDescription 是一个基于规则的 Python 包，用于分析目击者对人物外貌的英文描述。程序将每条描述编码为 pandas 表格中的一行，保留原文，并记录提及的特征、具体细节以及规则识别出的不确定性。

例如，“No glasses” 也算一次对眼镜的**提及**。判断描述是否准确，还需要独立的参照信息。

## 安装

需要 Python 3.10 或更高版本。在终端运行以下命令，从源码安装并启用绘图功能。

```bash
git clone https://github.com/Damien-WangZehou/pyWitnessDescription.git
cd pyWitnessDescription
python -m pip install -e ".[plot]"
```

核心功能依赖 pandas ≥ 2.0，绘图另需 Matplotlib ≥ 3.7。只做解析和统计时，安装命令可改为 `python -m pip install -e .`。

使用 Jupyter 时，可在仓库根目录运行 `%pip install -e ".[plot]"`，然后重启内核。

## 快速上手

以下四条虚构描述分别展示了头发（`Hair`）的四种编码状态。

```python
import pyWitnessDescription as pwd


def parse_descriptions(texts):
    parser = pwd.DescriptionParser(texts)
    parser.addParserBackend(pwd.ParserBackendMatch())
    parser.addParserBackend(pwd.ParserBackendDictionaryContext())
    return parser.parse()


table = parse_descriptions([
    "Short curly black hair.",
    "Possibly brown or black hair, big blue eyes.",
    "I cannot remember his hair.",
    "No glasses.",
])

print(table[["Hair", "Hair status", "Hair length", "Hair texture", "Hair color"]])
```

`ParserBackendMatch` 识别关键词和固定短语。`ParserBackendDictionaryContext` 把修饰词与附近的特征关联起来。例如，在第二条描述中，它把 “black” 归到头发，把 “blue” 归到眼睛。两个后端都在本地运行，可以单独使用，也可以组合使用。

| `Hair status` | `Hair` | 如何解读 |
| --- | ---: | --- |
| `specified` | 1 | 第一条明确描述了头发的长度、卷直程度和颜色。 |
| `uncertain` | 1 | 目击者表示不确定或给出备选项。第二条保留了两种可能的发色。 |
| `unknown` | 1 | 目击者提到头发，但无法回忆或未提供可编码的细节。 |
| `unmentioned` | 0 | 程序没有识别到对头发的提及。第四条明确说没戴眼镜，因此 `Glasses status` 为 `specified`。 |

### 读取 CSV 中的一列

`DescriptionParser` 接受单个字符串、字符串列表或 pandas Series。它会保留 Series 的索引，遇到非字符串元素时报错。下面的示例排除了缺失值。传给解析器的空字符串和纯空白字符串仍计入总行数。

```python
import pandas as pd

data = pd.read_csv("data.csv", encoding="utf-8-sig")
csv_table = parse_descriptions(data["VerbalDescription"].dropna())
```

## 编码表与提及频率

一个**特征**（如 `Hair`）可以包含多个**维度**（如 `Hair length` 和 `Hair color`）。下面继续使用前面的四条示例描述。

```python
codebook = pwd.DescriptionFeatureTable.codebook()
print(codebook[codebook["Feature"] == "Hair"])
print(pwd.FEATURES["Hair"])

print(table.mention_counts()[["Hair", "Hair color"]])
print(table.status_counts().loc["Hair"])
print(table.dimension_frequency("Hair", denominator="feature"))
```

每条描述中，同一特征最多计一次，每个有编码值的维度也最多计一次。第二条将两种发色保存在同一单元格中，记为 `brown | black`，发色只计一次。同一条描述可涉及多个维度，因此各维度的百分比之和可能超过 100%。

| `denominator` | 分母包含的描述 | 示例中 `Hair color` 的提及率 |
| --- | --- | ---: |
| `"all"`（默认） | 全部描述 | 2/4 = 50% |
| `"feature"` | 提到头发的描述，包括 `uncertain` 和 `unknown` | 2/3 = 66.67% |

`table.dimension_frequency()` 汇总所有特征的维度。设置 `include_other=False` 可以排除 `other` 维度。分母为零时，表格显示 `NaN`，图中显示 `N/A`。

## 绘图

各绘图方法均返回 Matplotlib 图形对象。

```python
import matplotlib.pyplot as plt

table.plot_mention_frequency(top_n=10)
table.plot_status_distribution(["Hair", "Eyes", "Glasses"], labels="percent")
fig = table.plot_dimension_frequency("Hair", denominator="feature")
fig.savefig("hair.png", dpi=300, bbox_inches="tight")
plt.show()
```

## 研究使用

- **抽查编码结果**，对照 `Description` 列中的原文，尤其注意词典未覆盖的表达、否定和修饰关系不明确的语句。
- **复核 `Race` 词典**。部分映射沿用了特定研究的编码约定，例如将 “American” 映射为 `White`。国籍不能用来判定个人的种族身份。
- **报告编码方法**，包括所用后端、规则修改、排除标准和统计分母。当一名目击者提供多条描述时，每条描述单独计为一行。

编码表参考了 [Davis 等（2015）表 1 的访谈问题](https://doi.org/10.3791/53298)和 [Handler 与 Frühholz（2021）的 SAI 陈述编码方法](https://doi.org/10.3389/fpsyg.2021.675956)。请在自己的研究样本上验证自动编码规则。

## 软件引用

如果在研究中使用 pyWitnessDescription，请引用实际使用的版本。若使用开发版本，请同时注明 Git 提交号（`git rev-parse HEAD`）。

> Wang, D. *pyWitnessDescription* (Version 0.1.0) [Computer software]. [GitHub](https://github.com/Damien-WangZehou/pyWitnessDescription).

引用信息见 [CITATION.cff](./CITATION.cff)。在 GitHub 仓库首页选择 **Cite this repository**，即可复制 APA 或 BibTeX 格式的引用。

## 许可证

你可以按照 [BSD 3-Clause 许可证](./LICENSE) 的条款使用、修改和再分发 pyWitnessDescription。

## 开发与测试

| 模块 | 职责 |
| --- | --- |
| [DescriptionFeatureTable.py](./src/pyWitnessDescription/DescriptionFeatureTable.py) | 特征定义、建表、统计和绘图 |
| [DescriptionParser.py](./src/pyWitnessDescription/DescriptionParser.py) | 处理输入并调用各个后端 |
| [ParserBackends.py](./src/pyWitnessDescription/ParserBackends.py) | 关键词匹配和词典上下文分析 |

新增特征时，扩展 `FEATURES` 词典，重启 Python 并重新解析。请在[测试](./tests/test_description.py)中加入虚构示例和预期编码结果。spaCy 和 OpenAI 后端目前只预留了接口，详见[开发计划](./todolisl.txt)。

在仓库根目录运行以下命令。测试使用虚构描述，无需研究数据。未安装 Matplotlib 时会跳过绘图测试。

```bash
python -m unittest discover -s tests -v
```

如果你正在**从 pyWitnessAI 迁移**，请将上述三个模块的导入前缀改为 `pyWitnessDescription`。旧的 pickle 文件可能引用原模块路径，建议用原始描述重新生成表格。
