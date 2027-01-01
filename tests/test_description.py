"""Small artificial descriptions keep the tests independent of study data."""

import unittest
from importlib.util import find_spec

import pandas as pd

from pyWitnessDescription import (
    DescriptionFeatureTable,
    DescriptionParser,
    ParserBackendDictionaryContext,
    ParserBackendMatch,
)


def parse(text):
    parser = DescriptionParser(text)
    parser.addParserBackend(ParserBackendMatch())
    parser.addParserBackend(ParserBackendDictionaryContext())
    return parser.parse()


class DescriptionTests(unittest.TestCase):
    def test_attributes_stay_with_their_feature(self):
        row = parse("Short curly black hair, big blue eyes, dark skin.").iloc[0]
        self.assertEqual(row["Hair length"], "short")
        self.assertEqual(row["Hair texture"], "curly")
        self.assertEqual(row["Hair color"], "black")
        self.assertEqual(row["Eye size"], "big")
        self.assertEqual(row["Eye color"], "blue")
        self.assertEqual(row["Skin tone"], "dark")
        self.assertEqual(row["Race"], 0)

    def test_hairline_and_indirect_curls(self):
        table = parse(["straight hairline", "short curls on top", "hair with a little curl in it"])
        self.assertEqual(table["Hair"].tolist(), [0, 1, 1])
        self.assertEqual(table.loc[0, "Hairline shape"], "straight")
        self.assertTrue(pd.isna(table.loc[0, "Hair texture"]))
        self.assertEqual(table.loc[1:, "Hair texture"].tolist(), ["curly", "curly"])

    def test_codebook_and_original_index(self):
        descriptions = pd.Series(["Male, mid-twenties, athletic build", ""], index=[9, 9])
        table = parse(descriptions)
        self.assertIsInstance(table, DescriptionFeatureTable)
        self.assertEqual(table.index.tolist(), [9, 9])
        self.assertEqual(table["Description"].tolist(), descriptions.tolist())
        self.assertEqual(table.iloc[0]["Gender label"], "Male")
        self.assertEqual(table.iloc[0]["Age band"], "mid 20s")
        self.assertEqual(table.iloc[0]["Build muscularity"], "athletic")
        book = DescriptionFeatureTable.codebook()
        self.assertTrue(book["Column"].is_unique)
        self.assertTrue(set(book["Column"]).issubset(table.columns))

    def test_four_statuses_and_explicit_absence(self):
        table = parse(["no glasses", "short hair", "possibly curly hair", "I cannot remember his hair"])
        self.assertEqual(table["Hair status"].tolist(), [
            "unmentioned", "specified", "uncertain", "unknown",
        ])
        self.assertEqual(table.loc[0, "Glasses status"], "specified")
        self.assertEqual(table.mention_counts()["Hair"], 3)
        self.assertTrue(table.status_counts().sum(axis=1).eq(len(table)).all())

    def test_one_count_per_dimension_per_description(self):
        table = parse(["brown or black hair", "short hair", "blue eyes"])
        self.assertEqual(table.loc[0, "Hair color"], "brown | black")
        all_rows = table.dimension_frequency("Hair").set_index("Column")
        hair = table.dimension_frequency("Hair", denominator="feature").set_index("Column")
        self.assertEqual(all_rows.loc["Hair color", "Count"], 1)
        self.assertAlmostEqual(all_rows.loc["Hair color", "Percentage"], 100 / 3)
        self.assertEqual(hair.loc["Hair color", "Percentage"], 50)
        self.assertEqual(hair.loc["Hair texture", "Percentage"], 0)
        self.assertNotIn("Hair status", hair.index)
        nose = table.dimension_frequency("Nose", denominator="feature")
        self.assertTrue(nose["Percentage"].isna().all())

    def test_missing_backend_and_invalid_input(self):
        with self.assertRaises(ValueError):
            DescriptionParser("short hair").parse()
        with self.assertRaisesRegex(TypeError, "index 42"):
            parse(pd.Series([None], index=[42]))

    @unittest.skipUnless(find_spec("matplotlib"), "Install the plot extra to test figures.")
    def test_plots(self):
        import matplotlib.pyplot as plt

        table = parse(["short brown hair", "black hair", "no glasses"])
        fig, axes = plt.subplots(3, 1, figsize=(12, 10), layout="constrained")
        self.addCleanup(plt.close, fig)
        table.plot_mention_frequency(["Hair"], ax=axes[0])
        table.plot_status_distribution(["Hair"], ax=axes[1])
        table.plot_dimension_frequency("Hair", denominator="feature", ax=axes[2])
        fig.canvas.draw()
        self.assertAlmostEqual(axes[0].patches[0].get_width(), 200 / 3)
        self.assertEqual(len(axes[1].containers), 4)
        self.assertEqual(axes[2].patches[0].get_width(), 100)


if __name__ == "__main__":
    unittest.main()
