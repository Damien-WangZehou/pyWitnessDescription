"""Backends yield (feature, dimension, value) for each mention in one text.

An empty dimension means that only the feature itself was mentioned.
The status dimension carries local cues, such as "possibly" or "no glasses".
"""

import re

from .DescriptionFeatureTable import FEATURES


def _normalize(text):
    text = text.lower().replace("’", "'")
    return re.sub(r"[ \t\-‑–]+", " ", text).strip()


def _add_words(index, words, meaning):
    """A word may have only one meaning within a particular lookup table."""
    if isinstance(words, str):
        raise TypeError(f"Expected a list of terms for {meaning}, got {words!r}")
    for word in words:
        key = _normalize(word)
        if not key:
            raise ValueError(f"Empty term for {meaning}")
        if key in index and index[key] != meaning:
            raise ValueError(f"Conflicting meanings for {word!r}: {index[key]} and {meaning}")
        index[key] = meaning


def _build_dictionaries():
    """Index feature nouns, local modifiers and explicit phrases once on import."""
    nouns = {}
    modifiers = {}
    patterns = []
    for feature, spec in FEATURES.items():
        unknown = spec.keys() - {
            "keywords", "dimensions", "prefix", "share_color", "presence", "ignore",
        }
        if unknown:
            raise ValueError(f"Unknown settings for {feature}: {sorted(unknown)}")
        _add_words(nouns, spec.get("keywords", []), (feature, ""))
        modifiers[feature] = {}
        for dimension, rule in spec["dimensions"].items():
            unknown = rule.keys() - {
                "direct", "modifiers", "parts", "values", "exclude", "patterns", "categories",
            }
            if unknown:
                raise ValueError(f"Unknown settings for {feature} {dimension}: {sorted(unknown)}")
            _add_words(nouns, rule.get("direct", []), (feature, dimension))
            for label, synonyms in rule.get("categories", {}).items():
                terms = [label.lower(), *synonyms]
                direct = [term for term in terms if term not in rule.get("modifiers", [])]
                _add_words(nouns, direct, (feature, dimension))

            # A subpart such as "nostrils" has its own vocabulary.
            words = rule.get("modifiers", [])
            if "parts" in rule:
                _add_words(nouns, rule["parts"], (feature, ""))
                for part in rule["parts"]:
                    key = _normalize(part)
                    if key in modifiers:
                        raise ValueError(f"Duplicate part: {part}")
                    modifiers[key] = {}
                    _add_words(modifiers[key], words, dimension)
            else:
                _add_words(modifiers[feature], words, dimension)

            for expression in rule.get("patterns", []):
                pattern = re.compile(expression)
                if pattern.groups != 1:
                    raise ValueError(f"Expected one captured value for {feature} {dimension}")
                patterns.append((feature, dimension, pattern))

    return nouns, modifiers, patterns


NOUNS, DETAILS, PATTERNS = _build_dictionaries()


def _token_pattern():
    # Longest phrases first. "Facial hair" and "hair line" stay intact.
    words = set(NOUNS)
    for spec in FEATURES.values():
        words.update(spec.get("ignore", []))
    for modifiers in DETAILS.values():
        words.update(modifiers)
    phrases = sorted((word for word in words if " " in word), key=len, reverse=True)
    pattern = "|".join(re.escape(phrase) for phrase in phrases)
    return re.compile(r"\b(?:" + pattern + r")\b|\w+|[^\w\s]|\n")


TOKEN = _token_pattern()


def _mention(feature, dimension, word):
    if not dimension:
        return feature, "", ""
    rule = FEATURES[feature]["dimensions"][dimension]
    if feature == "Age" and dimension == "band":
        # "mid twenties", "mid 20's" and "mid 20s" share a code.
        prefix, space, decade = word.replace("'", "").rpartition(" ")
        return feature, dimension, prefix + space + rule["values"].get(decade, decade)
    value = rule.get("values", {}).get(word, word)
    return feature, dimension, value


# Read ranges before normalizing hyphens. Never code their endpoints twice.
AGE_NUMBER = re.compile(
    r"(?<![\w.'])\b(\d{1,3})(?:\s*(-|–|—|to|and|or|/)\s*(\d{1,3}))?(?!\d)"
)
AGE_CUE = re.compile(
    r"\b(?:age|ages|aged|age of|age is|age range|around|about|approx\.?|approximately|"
    r"roughly|probably|maybe|possibly|looks|looked|between|he is|she is|he was|she was|"
    r"male|female|man|woman|guy|person|man is|woman is)\s*[:=,]?\s*$"
)
AGE_UNIT = re.compile(r"[- ]*(?:years?\b|yrs?\b|yo\b|y/o\b|in age\b|ish\b)")
MEASUREMENT = re.compile(
    r"[- ]*(?:cm|m|metres?|meters?|ft|feet|foot|inch(?:es)?|tall|kg|kgs|kilograms?|"
    r"lb|lbs|pounds?|stone|seconds?|minutes?|hours?|days?|months?)(?![a-z])| *['\"%:]"
)
AGE_ESTIMATE = re.compile(r"\b(?:around|about|approx\.?|approximately|roughly|probably|maybe|possibly)\s*$")

TENS = FEATURES["Age"]["dimensions"]["years"]["values"]
ONES = "zero one two three four five six seven eight nine".split()
NUMBER_WORDS = re.compile(
    r"\b(" + "|".join(TENS) + r")(?:[ -](" + "|".join(ONES) + r"))?\b"
)


def _digits(match):
    """Convert 'twenty-five' to '25' for the numeric age reader only."""
    tens, ones = match.groups()
    number = int(TENS[tens])
    if ones:
        number += ONES.index(ones)
    return str(number)


def _numeric_ages(text):
    """Require an age cue for a single number, e.g. 'aged 28' or '28 years old'."""
    text = text.lower().replace("’", "'")
    text = NUMBER_WORDS.sub(_digits, text)
    text = re.sub(r"\b(age|aged|about|around)(?=\d)", r"\1 ", text)
    for match in AGE_NUMBER.finditer(text):
        first, separator, last = match.groups()
        before = text[:match.start()]
        after = text[match.end():]
        # Ignore heights such as 5ft10, 5' 11" and 5 foot 10.
        if MEASUREMENT.match(after) or re.search(r"(?:ft|\bfoot|\bfeet|\b[4-7]|['\"])\s*$", before):
            continue
        if re.match(r"s\b|\.\d", after) or int(first) > 120:
            continue
        if int(first) < 10 and not AGE_UNIT.match(after):
            continue

        limit = re.search(r"\b(under|over|at least|at most|(?:no )?(?:younger|older) than)\s+$", before)
        if last:
            if not int(first) <= int(last) <= 120:
                continue
            if int(last) > 99 and not AGE_UNIT.match(after):
                continue
            if separator in {"or", "/"}:
                yield "Age", "years", first
                yield "Age", "years", last
                yield "Age", "status", "uncertain"
            else:
                yield "Age", "range", f"{first}-{last}"
        elif limit:
            yield "Age", "range", f"{limit.group(1)} {first}"
        elif after.startswith("+"):
            yield "Age", "range", first + "+"
        elif after.startswith(" something") and first.endswith("0"):
            yield "Age", "band", first + "s"
        elif AGE_UNIT.match(after) or AGE_CUE.search(before):
            yield "Age", "years", first
        else:
            continue

        if AGE_ESTIMATE.search(before) or re.match(r"[- ]*ish\b", after):
            yield "Age", "status", "uncertain"


# A cue belongs to its own clause. In "unknown race but olive skin", the
# unknown status must stop before the skin description.
BREAK = re.compile(r"[,.;!?\n]|\b(?:but|and|with|however|while|whereas)\b")
UNKNOWN = re.compile(
    r"\b(?:unknown|not known|no idea|unable to|cannot|can't|couldn't|could not|"
    r"(?:don't|do not|didn't|did not) (?:know|remember|recall|see|notice|recognize))\b"
)
UNCERTAIN = re.compile(
    r"\b(?:possibly|possible|probably|maybe|perhaps|unsure|uncertain|not sure|"
    r"might|could be|may be|seems? to be|seemed to be|i think|i guess|not certain)\b"
)
ABSENT = re.compile(r"\b(?:no|without|did not have|didn't have|not wearing|did not wear|didn't wear)\b")
PRESENT = re.compile(r"\b(?:has|had|wears|wore|wearing) (?:some |a pair of )?$")


def _is_value(word, feature):
    """A modifier or a standalone term that supplies information about this feature."""
    if word in DETAILS[feature]:
        return True
    name, dimension = NOUNS.get(word, ("", ""))
    return name == feature and bool(dimension)


def _alternatives(words, feature):
    # "Blue or brown eyes" gives alternatives. "A man in his 20s or 30s" does
    # not introduce uncertainty about an earlier description of the face.
    for i in range(1, len(words) - 1):
        if words[i] in {"or", "/"}:
            if _is_value(words[i - 1], feature) and _is_value(words[i + 1], feature):
                return True
    return False


def _anchors(clause):
    for match in TOKEN.finditer(clause):
        if match.group() in NOUNS:
            yield NOUNS[match.group()][0], match
    for feature, _, pattern in PATTERNS:
        for match in pattern.finditer(clause):
            yield feature, match


def _status_hints(text):
    """Report only explicit cues. The table handles missing and ordinary details."""
    # Keep alternatives such as "brown, or maybe blue" in the same clause.
    text = re.sub(r",\s+or\b", " or", text)
    has_unknown = UNKNOWN.search(text)
    for clause in BREAK.split(text):
        clause = clause.strip()
        words = TOKEN.findall(clause)
        for feature, match in _anchors(clause):
            before = clause[:match.start()]
            after = clause[match.end():].strip()
            # A following hedge needs to describe this feature, as in
            # "eyes were probably blue", not "blue eyes, probably aged 25".
            describes_feature = any(_is_value(w, feature) for w in TOKEN.findall(after))
            if UNKNOWN.search(before) or UNKNOWN.match(after):
                yield feature, "status", "unknown"
            elif UNCERTAIN.search(before) or (describes_feature and UNCERTAIN.search(after)):
                yield feature, "status", "uncertain"
            elif ABSENT.search(before):
                yield feature, "status", "specified"
            elif _alternatives(words, feature):
                yield feature, "status", "uncertain"
            elif PRESENT.search(before):
                yield feature, "status", "specified"
            elif has_unknown and any(_is_value(w, feature) for w in words):
                # "Long hair, but I cannot remember his hair color" still
                # gives a definite length in a separate clause.
                yield feature, "status", "specified"


class ParserBackendMatch:
    """Match explicit names, standalone terms and phrases with a clear referent.

    >>> list(ParserBackendMatch().parse("White male"))
    [('Gender', 'label', 'Male'), ('Race', 'label', 'white')]
    >>> list(ParserBackendMatch().parse("White shirt and black hair"))
    [('Hair', '', '')]
    >>> list(ParserBackendMatch().parse("Male, mid-twenties"))
    [('Gender', 'label', 'Male'), ('Age', 'band', 'mid 20s')]
    >>> list(ParserBackendMatch().parse("Around 5ft10, 75 kg"))
    []
    """

    name = "ParserBackend-Match"

    def parse(self, text):
        yield from _numeric_ages(text)
        text = _normalize(text)
        for word in TOKEN.findall(text):
            if word in NOUNS:
                feature, dimension = NOUNS[word]
                yield _mention(feature, dimension, word)
        for feature, dimension, pattern in PATTERNS:
            previous_end = None
            for match in pattern.finditer(text):
                if previous_end is not None and text[previous_end:match.start()].strip() in {"or", "/"}:
                    yield feature, "status", "uncertain"
                yield _mention(feature, dimension, match.group(1))
                previous_end = match.end()
        yield from _status_hints(text)


FILLERS = set(
    "very fairly quite rather slightly really somewhat a little bit moderate neatly closely "
    "and or to shaped sized colored coloured toned well front inner outer / "
    "probably possibly maybe also not color colour".split()
)
LINKS = set("is was were are looks looked appears appeared that which with of like : =".split())


def _before(words, index, modifiers):
    """Return the positions of 'large round blue' in 'large round blue eyes'."""
    found = []
    for i in range(index - 1, -1, -1):
        word = words[i]
        if word in modifiers:
            # Avoid treating "white, short hair" as evidence of white hair.
            if word == "white" and words[i + 1] == ",":
                break
            # In "white and short dark hair", a color is already specified.
            if word in {"white", "black"} and found and modifiers[words[found[-1]]] == "length":
                if any(modifiers[words[pos]] == "color" for pos in found):
                    break
            found.append(i)
        elif word in {",", "and"}:
            # Stop at a new clause, e.g. "hair was brown, blue eyes".
            if i == index - 1 or (i >= 2 and words[i - 2] in LINKS):
                break
        elif word not in FILLERS:
            break
    return found[::-1]


def _after(words, index, modifiers):
    """Read 'was short and brown' or 'with a little curl in it'."""
    tail = words[index + 1:]
    if not tail or tail[0] in {",", "and", "or"}:
        return []

    # Only commit a group of words once we know it does not modify another noun.
    complete = []
    group = []
    for position, word in enumerate(tail, start=index + 1):
        if word in modifiers:
            group.append(position)
        elif word in {"and", "with", ","}:
            complete.extend(group)
            group = []
        elif word in LINKS or word in FILLERS:
            continue
        elif word in {".", ";", "!", "?", "\n", "in", "on", "at", "but", "while", "especially"}:
            break
        else:
            # Keep 'short' but drop 'blue' in 'hair was short and blue eyes'.
            return complete
    return complete + group


def _shared_colors(words, index, modifiers):
    """Share only color in 'dark hair and eyes', never length or size."""
    if index < 2 or words[index - 1] != "and":
        return []
    previous = words[index - 2]
    for noun in (previous, words[index]):
        if noun not in NOUNS:
            return []
        feature, _ = NOUNS[noun]
        if noun not in FEATURES[feature].get("share_color", []):
            return []

    previous_feature = NOUNS[previous][0]
    preceding = DETAILS[previous_feature]
    colors = []
    for position in _before(words, index - 2, preceding):
        word = words[position]
        if preceding[word] == modifiers.get(word) == "color":
            colors.append(position)
    return colors


def _build_word(words, position):
    """Keep the negation in 'not slim' and 'not very muscular'."""
    start = position
    if start and words[start - 1] in {"too", "very", "particularly"}:
        start -= 1
    if start and words[start - 1] in {"not", "neither", "nor"}:
        return " ".join(words[start - 1:position + 1])
    return words[position]


def _mark_location(words, index):
    """Keep the preposition and side in phrases such as 'above his left eye'."""
    tail = words[index + 1:]
    if not tail or tail[0] not in {"on", "above", "below", "under", "near"}:
        return ""
    location = [tail[0]]
    for word in tail[1:]:
        if word in {"his", "her", "their", "the"}:
            continue
        if word in {"left", "right", "upper", "lower"}:
            location.append(word)
        elif word in NOUNS:
            return " ".join(location + [word])
        else:
            break
    return ""


class ParserBackendDictionaryContext:
    """Attach attributes to a nearby compatible noun using its own dictionary.

    >>> list(ParserBackendDictionaryContext().parse("Race: Black, white shirt"))
    [('Race', 'label', 'black')]
    >>> list(ParserBackendDictionaryContext().parse("Dark skin, black hair"))
    [('Skin', 'tone', 'dark'), ('Hair', 'color', 'black')]
    """

    name = "ParserBackend-DictionaryContext"

    def parse(self, text):
        text = _normalize(text)
        words = TOKEN.findall(text)
        for index, noun in enumerate(words):
            if noun not in NOUNS:
                continue
            feature, _ = NOUNS[noun]
            modifiers = DETAILS.get(noun, DETAILS[feature])
            nearby = _before(words, index, modifiers)
            nearby.extend(_after(words, index, modifiers))
            if not nearby:
                nearby = _shared_colors(words, index, modifiers)

            if "location" in FEATURES[feature]["dimensions"]:
                location = _mark_location(words, index)
                if location:
                    yield feature, "location", location

            for position in nearby:
                word = words[position]
                dimension = modifiers[word]
                rule = FEATURES[feature]["dimensions"][dimension]
                if feature == "Build":
                    word = _build_word(words, position)
                if noun not in rule.get("exclude", []):
                    yield _mention(feature, dimension, word)

        # Either backend can run independently. The table merges repeated cues.
        yield from _status_hints(text)


class ParserBackendNLPSpacy:
    name = "ParserBackend-NLP-spaCy"

    def parse(self, text):
        raise NotImplementedError("The spaCy backend is planned for future work.")


class ParserBackendLLMOpenAI:
    name = "ParserBackend-LLM-OpenAI"

    def parse(self, text):
        raise NotImplementedError("The OpenAI backend is planned for future work.")
