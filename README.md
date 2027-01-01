# pyWitnessDescription

**English** · [简体中文](./README-CN.md)

pyWitnessDescription is a rule-based Python package for analyzing how eyewitnesses describe a person's appearance in English. It returns a pandas table with one row per description. Each row preserves the original text and records the features mentioned, the details provided, and any uncertainty the rules detect.

“No glasses” counts as a **mention** of glasses. Checking the accuracy of a description requires independent information about the person.

## Installation

Install from source with Python 3.10 or later. The following commands include plotting support.

```bash
git clone https://github.com/Damien-WangZehou/pyWitnessDescription.git
cd pyWitnessDescription
python -m pip install -e ".[plot]"
```

The core package requires pandas ≥ 2.0. Plotting requires Matplotlib ≥ 3.7. For parsing and statistics alone, use `python -m pip install -e .`.

In Jupyter, run `%pip install -e ".[plot]"` from the repository root and restart the kernel.

## Quick start

Each synthetic description below illustrates a different coding status for hair.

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

`ParserBackendMatch` finds keywords and fixed expressions. `ParserBackendDictionaryContext` links modifiers to nearby features. In the second description, it assigns “black” to hair and “blue” to eyes. Both backends run locally and can be used separately or together.

| `Hair status` | `Hair` | Interpretation |
| --- | ---: | --- |
| `specified` | 1 | The first description specifies hair length, texture, and color. |
| `uncertain` | 1 | The witness expresses doubt or gives alternatives. Both colors are retained. |
| `unknown` | 1 | The witness mentions hair but cannot recall it or gives no codable detail. |
| `unmentioned` | 0 | The parser finds no mention of hair. “No glasses” gives `Glasses status` = `specified`. |

### Read a CSV column

`DescriptionParser` accepts a string, a list of strings, or a pandas Series. It preserves the Series index and rejects non-string entries. The example drops missing values. Blank strings passed to the parser still count as rows.

```python
import pandas as pd

data = pd.read_csv("data.csv", encoding="utf-8-sig")
csv_table = parse_descriptions(data["VerbalDescription"].dropna())
```

## Codebook and frequencies

The codebook groups **dimensions** such as `Hair length` and `Hair color` under a **feature** such as `Hair`. The following examples use the four descriptions above.

```python
codebook = pwd.DescriptionFeatureTable.codebook()
print(codebook[codebook["Feature"] == "Hair"])
print(pwd.FEATURES["Hair"])

print(table.mention_counts()[["Hair", "Hair color"]])
print(table.status_counts().loc["Hair"])
print(table.dimension_frequency("Hair", denominator="feature"))
```

Each description counts at most once per feature and once per dimension with a recorded value. The second row stores `brown | black` in one cell and counts once for hair color. Several dimensions can occur together, so their percentages can sum to more than 100%.

| `denominator` | Descriptions included | `Hair color` in this example |
| --- | --- | ---: |
| `"all"` (default) | All rows | 2/4 = 50% |
| `"feature"` | Rows mentioning hair, including `uncertain` and `unknown` | 2/3 = 66.67% |

Use `table.dimension_frequency()` for all features. Set `include_other=False` to omit the `other` dimensions. A zero denominator gives `NaN` in the table and `N/A` in the plot.

## Plots

Each plotting method returns a Matplotlib figure.

```python
import matplotlib.pyplot as plt

table.plot_mention_frequency(top_n=10)
table.plot_status_distribution(["Hair", "Eyes", "Glasses"], labels="percent")
fig = table.plot_dimension_frequency("Hair", denominator="feature")
fig.savefig("hair.png", dpi=300, bbox_inches="tight")
plt.show()
```

## Research use

- **Check a sample of coded rows** against the original `Description` column. Pay particular attention to unfamiliar phrasing, negation, and ambiguous modifiers.
- **Review the `Race` dictionary** before using this variable. Some mappings are study-specific, including “American” to `White`. Nationality does not establish racial identity.
- **Report your coding choices**, including the backends, rule changes, exclusions, and denominator. If a witness provides several descriptions, each description contributes a separate row.

The codebook draws on the interview prompts in [Davis et al. (2015), Table 1](https://doi.org/10.3791/53298) and the coding procedure in [Handler and Frühholz (2021), SAI Statement Analysis](https://doi.org/10.3389/fpsyg.2021.675956). Validate the automated rules on your own data.

## Citation

If you use pyWitnessDescription in research, please cite the version you used. For a development version, include the Git commit (`git rev-parse HEAD`).

> Wang, D. *pyWitnessDescription* (Version 0.1.0) [Computer software]. [GitHub](https://github.com/Damien-WangZehou/pyWitnessDescription).

See [CITATION.cff](./CITATION.cff) for the citation metadata. On GitHub, select **Cite this repository** to copy an APA or BibTeX citation.

## License

You may use, modify, and redistribute pyWitnessDescription under the terms of the [BSD 3-Clause License](./LICENSE).

## Development and tests

| Module | Role |
| --- | --- |
| [DescriptionFeatureTable.py](./src/pyWitnessDescription/DescriptionFeatureTable.py) | Feature definitions, table construction, counts, and plots |
| [DescriptionParser.py](./src/pyWitnessDescription/DescriptionParser.py) | Input handling and coordination of backends |
| [ParserBackends.py](./src/pyWitnessDescription/ParserBackends.py) | Keyword matching and dictionary context |

To add a feature, extend `FEATURES`, restart Python, and parse the descriptions again. Include a synthetic example and the expected coding in the [tests](./tests/test_description.py). The spaCy and OpenAI backends are [planned](./todolisl.txt).

Run the tests from the repository root. They use synthetic data and skip the plot test if Matplotlib is unavailable.

```bash
python -m unittest discover -s tests -v
```

If you are **migrating from pyWitnessAI**, change the import prefix for these modules to `pyWitnessDescription`. Recreate tables from the original text where possible, as older pickle files may reference the previous module paths.
