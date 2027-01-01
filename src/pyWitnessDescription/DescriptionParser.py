"""Run one or more independent backends on English verbal descriptions.

    import pyWitnessDescription as pwd

    parser = pwd.DescriptionParser("Black short curly hair, low hairline, dark skin")
    parser.addParserBackend(pwd.ParserBackendMatch())
    parser.addParserBackend(pwd.ParserBackendDictionaryContext())
    table = parser.parse()
"""

import pandas as pd

from .DescriptionFeatureTable import DescriptionFeatureTable


class DescriptionParser:
    """Accept one string, a list of strings, or a Series with its original index."""

    def __init__(self, descriptions):
        if descriptions is None:
            raise TypeError("Expected a string or a sequence of strings.")
        if isinstance(descriptions, str):
            descriptions = [descriptions]
        self.descriptions = pd.Series(descriptions, dtype=object)
        self.backends = []

    def addParserBackend(self, backend):
        """backend.parse(text) must return (feature, dimension, value) triples."""
        self.backends.append(backend)

    def parse(self):
        if not self.backends:
            raise ValueError("Use addParserBackend() before parse().")

        rows = []
        for index, text in self.descriptions.items():
            if not isinstance(text, str):
                raise TypeError(f"Expected a description string at index {index!r}.")
            mentions = []
            for backend in self.backends:
                mentions.extend(backend.parse(text))
            rows.append(mentions)

        return DescriptionFeatureTable.from_mentions(self.descriptions, rows)
