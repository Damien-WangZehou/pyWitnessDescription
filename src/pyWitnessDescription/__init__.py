"""Parse English eyewitness descriptions and summarize coded features."""

from .DescriptionFeatureTable import FEATURES, STATUSES, DescriptionFeatureTable
from .DescriptionParser import DescriptionParser
from .ParserBackends import (
    ParserBackendDictionaryContext,
    ParserBackendLLMOpenAI,
    ParserBackendMatch,
    ParserBackendNLPSpacy,
)

__all__ = [
    "DescriptionParser",
    "DescriptionFeatureTable",
    "ParserBackendMatch",
    "ParserBackendDictionaryContext",
    "ParserBackendNLPSpacy",
    "ParserBackendLLMOpenAI",
    "FEATURES",
    "STATUSES",
]
