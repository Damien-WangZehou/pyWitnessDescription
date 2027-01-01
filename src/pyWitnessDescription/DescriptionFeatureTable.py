"""Keep each feature's columns and matching rules together in FEATURES.

To add a feature, copy an entry such as Head. Its name becomes the 0/1 flag.
Each key under dimensions creates a detail column. Every feature gets "other"
and a status indicating whether the witness supplied usable information.
A keyword names the feature. A direct term identifies a value on its own.
A modifier needs a nearby matching keyword. Values can standardize spellings.

Starting points for coding English descriptions in the Colloff data:
  https://pmc.ncbi.nlm.nih.gov/articles/PMC4780865/ (Table 1)
  https://doi.org/10.3389/fpsyg.2021.675956 (SAI Statement Analysis)
"""

import pandas as pd


# Common vocabulary. A list item can be a single word or a whole phrase.
COLORS = [
    "black", "brown", "dark", "light", "gray", "grey", "white", "blue", "green",
    "red", "dark brown", "light brown", "dark blue", "light blue",
]
HAIR_COLORS = COLORS + [
    "blond", "blonde", "brunette", "auburn", "ginger", "silver", "fair",
    "brownish", "darkish", "dark blond", "dark blonde",
]
SIZE = ["big", "large", "larger", "biggish", "small", "smaller", "smallish", "average", "medium", "tiny"]
LENGTH = [
    "short", "long", "shorter", "longer", "shortish", "longish", "medium length", "shoulder length",
]
WIDTH = ["wide", "broad", "narrow", "slim", "thin"]
SHAPE = [
    "oval", "round", "rounded", "square", "squared", "squarish", "angular",
    "rectangular", "oblong", "diamond", "heart", "triangular",
]
DEFINITION = [
    "strong", "prominent", "pronounced", "sharp", "defined", "chiselled",
    "chiseled", "noticeable", "visible", "sculpted",
]
THICKNESS = ["thick", "thicker", "thin", "thinner", "bushy", "heavy", "full", "sparse", "dense"]
SPACING = ["wide set", "widely spaced", "far apart", "close set", "closely spaced", "close together"]
TILT = ["upturned", "downturned", "turned up", "turned down"]


STATUSES = ("unmentioned", "specified", "uncertain", "unknown")


FEATURES = {
    "Age": {
        "keywords": ["age", "ages", "aged", "years old", "year old", "years of age", "yrs old"],
        "dimensions": {
            # The numeric reader checks units and keeps a range together.
            "years": {
                "values": {
                    "twenty": "20", "thirty": "30", "forty": "40", "fifty": "50",
                    "sixty": "60", "seventy": "70", "eighty": "80", "ninety": "90",
                },
            },
            "range": {},
            "band": {
                "patterns": [
                    r"\b((?:(?:early|mid|late)(?: to (?:mid|late))? )?"
                    r"(?:[1-9]0'?s|teens|twenties|twenty'?s|thirties|thirty'?s|forties|fifties|"
                    r"sixties|seventies|eighties|nineties))\b",
                ],
                "values": {
                    "twenties": "20s", "twentys": "20s", "thirties": "30s", "thirtys": "30s",
                    "forties": "40s",
                    "fifties": "50s", "sixties": "60s", "seventies": "70s",
                    "eighties": "80s", "nineties": "90s",
                },
            },
            "description": {
                "direct": [
                    "young", "youngish", "young adult", "youthful", "teenager", "adult",
                    "middle aged", "middle age", "elderly", "senior citizen",
                ],
                "patterns": [r"\b(older|younger)\b(?! than)"],
                "values": {"middle age": "middle aged"},
            },
        },
    },
    "Gender": {
        # Code explicit descriptions only. Pronouns alone do not count.
        "keywords": ["gender", "sex"],
        "dimensions": {
            "label": {
                "direct": [
                    "male", "man", "guy", "gentleman", "boy", "lad",
                    "female", "woman", "lady", "girl", "nonbinary", "non binary",
                ],
                "values": {
                    "male": "Male", "man": "Male", "guy": "Male", "gentleman": "Male",
                    "boy": "Male", "lad": "Male", "female": "Female", "woman": "Female", "lady": "Female",
                    "girl": "Female", "nonbinary": "Non-binary", "non binary": "Non-binary",
                },
            },
        },
    },
    "Build": {
        "keywords": [
            "build", "built", "physique", "body build", "body type", "body shape", "body frame",
            "body structure",
        ],
        "dimensions": {
            # Allow standalone descriptors in lists, but not "slim face",
            # "thin lips", "slim fit jeans" or "average height".
            "frame": {
                "modifiers": [
                    "slim", "slender", "lean", "lanky", "thin", "skinny", "stocky", "sturdy",
                    "overweight", "heavy", "fat", "chubby", "broad", "narrow", "small", "large",
                    "medium", "average", "normal", "light", "solid", "petite", "slight",
                    "medium size", "leaner", "big", "stout", "bulky", "avarage", "medim", "averagely",
                ],
                "patterns": [
                    r"\b(average|medium|normal) height and build\b",
                    r"\b((?:(?:not|neither|nor) (?:particularly |very |too )?)?"
                    r"(?:slim|slender|lean|lanky|skinny|stocky|sturdy|overweight|chubby|petite|bulky))"
                    r"(?= ?(?:$|[,.;!?\n])| (?:(?:young|white|black|caucasian) )?"
                    r"(?:male|female|man|woman|guy|person|adult|body|figure|frame|athletic|muscular|"
                    r"and|but|with|to|or|nor)\b)",
                    # "Thin" often describes lips, eyebrows or a stripe on a shirt.
                    r"(?:^|[,;] |(?:he|she) (?:is|was) |tall and )"
                    r"((?:not \w+ or |not )?(?:thin|fat))(?= ?(?:$|[,.;!?\n])| and (?:lean|tall)\b)",
                    r"\b(nor (?:fat|thin))\b",
                    r"\b(thin|fat) (?=man\b|woman\b|male\b|female\b|person\b|frame\b)",
                ],
                "values": {
                    "medium size": "medium", "medim": "medium", "avarage": "average",
                    "averagely": "average", "leaner": "lean",
                },
            },
            "muscularity": {
                "direct": ["well built", "well build"],
                "modifiers": [
                    "athletic", "muscular", "toned", "fit", "strong", "muscle", "sporty",
                    "althetic", "athelectic", "atheltic", "athlectic",
                ],
                "patterns": [
                    r"(?<!skinny )(?<!slim )\b((?:not (?:too |very )?)?(?:athletic|muscular|toned|fit|sporty))"
                    r"(?= ?(?:$|[,.;!?\n])| (?:(?:young|white|black|caucasian) )?"
                    r"(?:male|female|man|woman|guy|person|body|figure|frame|adult|appearance|"
                    r"looking|and|but|with|to|or|not|like)\b)",
                ],
                "values": {
                    "well build": "well built", "althetic": "athletic", "athelectic": "athletic",
                    "atheltic": "athletic", "athlectic": "athletic",
                },
            },
            "other": {
                "modifiers": ["good", "healthy", "tough", "boxed"],
            },
        },
    },
    # These are study-specific codes for the witness's words. They say nothing
    # about the person's actual identity. Skin and hair colors are separate.
    "Race": {
        "keywords": [
            "race", "racial appearance", "racial identity", "ethnicity", "ethnic appearance",
        ],
        "ignore": ["american flag", "american football", "american style", "american brand"],
        "dimensions": {
            "label": {
                # Category names and their synonyms. Long phrases take priority.
                "categories": {
                    "White": [
                        "caucasian", "caucasoid", "european", "eastern european",
                        "western race", "russian race", "american", "british race",
                        "white american", "white british",
                    ],
                    "Black": ["african", "african american", "black american", "black british"],
                    "Asian": ["asian american"],
                    "Hispanic": ["latino", "latina", "hispanic american", "latin american"],
                    "Indian": ["indian american"],
                    "Mixed": ["mixed race", "mixed raced", "biracial", "multiracial"],
                    "Other": [
                        "middle eastern", "north african", "native american", "american indian",
                        "south american",
                        "pacific islander", "indigenous", "spanish looking",
                    ],
                },
                # These words alone can also describe hair, clothing or other objects.
                "modifiers": ["white", "black", "mixed", "other"],
                # These phrases give a person or ethnicity context to a color.
                # Only the word in (white|black) is recorded.
                "patterns": [
                    r"\b(white|black|mixed) (?:(?:young|tall|adult) )*"
                    r"(?:man|woman|male|female|guy|person|people)\b",
                    r"\b(white|black) or (?:white|black) (?:man|woman|male|female|person)\b",
                    r"\b(?:male|female|man|woman|guy|person)(?:, ?| )(white|black)(?=[,.;!?\n]|$)",
                    r"\b(?:he|she|the man|the woman)(?: is| was|'s) (white|black|mixed)"
                    r"(?= ?[,.;!?\n]| (?:with|but)\b|$)",
                    r"\b(white|black) in ethnicity\b",
                    r"\b(?:race|ethnicity) (?:appeared|seems|seemed) to be (white|black)(?=[,.;!?\n]|$)",
                ],
            },
            # Preserve alternatives which have no agreed mapping in this study.
            "other": {"direct": ["caribbean", "carribbean"]},
        },
    },
    "Hair": {
        "share_color": ["hair"],
        "keywords": [
            "hair", "hairs", "haired", "haircut", "hair cut", "hairstyle", "hair style",
            "head hair", "hair color", "hair colour", "hair length", "hair texture",
        ],
        "dimensions": {
            "length": {"modifiers": LENGTH + ["medium", "cropped"]},
            "texture": {
                "direct": ["curls", "ringlets"],
                "modifiers": [
                    "straight", "curly", "curl", "wavy", "wave", "waves", "coily",
                    "kinky", "frizzy", "tight curl",
                ],
                "values": {
                    "curl": "curly", "curls": "curly", "ringlets": "curly",
                    "tight curl": "curly", "wave": "wavy", "waves": "wavy",
                },
                "exclude": ["fringe", "bangs"],
            },
            "color": {
                "modifiers": HAIR_COLORS + [
                    "medium brown", "jet black", "dirty blonde", "mousy",
                    "mousy brown", "off white blonde",
                ],
            },
            "style": {
                "direct": [
                    "buzz cut", "buzzcut", "buzzed", "crew cut", "crewcut", "skin fade",
                    "taper fade", "shaved head", "ponytail", "pony tail", "braids",
                    "dreadlocks", "fringe", "bangs", "mohawk", "undercut",
                ],
                "modifiers": [
                    "spiky", "flat", "afro", "braided", "bun", "parted", "parting",
                    "combed", "brushed", "swept", "slicked", "buzz", "crew", "fade",
                    "faded", "taper", "tapered", "crop", "trimmed", "shaved", "shaven",
                    "military", "cut",
                ],
            },
            "density": {
                "direct": ["bald", "balding"],
                "modifiers": THICKNESS + ["thinning"],
            },
            "other": {
                "modifiers": [
                    "neat", "tidy", "messy", "unkempt", "shiny", "greasy", "fine", "coarse", "soft",
                ],
            },
        },
    },
    "Hairline": {
        "keywords": ["hairline", "hair line"],
        "dimensions": {
            "height": {"modifiers": ["high", "low"]},
            "shape": {
                "modifiers": [
                    "straight", "flat", "crooked", "curved", "rounded", "uneven",
                    "widow's peak", "v shaped", "m shaped",
                ],
            },
            "recession": {"modifiers": ["receding", "receded", "recessed", "full"]},
            "other": {"modifiers": ["shaved"]},
        },
    },
    "Head": {
        "keywords": ["head", "head shape"],
        "dimensions": {
            "shape": {"modifiers": SHAPE},
            "size": {"modifiers": SIZE},
        },
    },
    "Face": {
        "keywords": [
            "face", "faced", "face shape", "facial structure", "facial shape", "facial features",
        ],
        "dimensions": {
            "shape": {"modifiers": SHAPE + ["pointed", "straight"]},
            "length": {"modifiers": LENGTH},
            "width": {"modifiers": WIDTH + ["slender"]},
            "definition": {"modifiers": DEFINITION},
            "symmetry": {"modifiers": ["symmetrical", "asymmetrical", "symmetric", "asymmetric"]},
        },
    },
    "Skin": {
        "keywords": ["skin", "skinned", "skin tone", "skin color", "skin colour", "complexion"],
        "dimensions": {
            "tone": {
                "modifiers": [
                    "dark", "light", "brown", "dark brown", "light brown", "white",
                    "black", "fair", "olive", "pale", "tan", "tanned", "darker",
                    "lighter", "medium", "medium brown",
                ],
            },
            "texture": {
                "modifiers": [
                    "clear", "smooth", "soft", "rough", "oily", "dry", "blemished",
                    "wrinkled", "freckled",
                ],
            },
        },
    },
    "Forehead": {
        "keywords": ["forehead", "fore head"],
        "dimensions": {
            "height": {"modifiers": ["high", "low", "tall"]},
            "width": {"modifiers": WIDTH},
            "shape": {"modifiers": ["sloping", "flat", "rounded"]},
        },
    },
    "Eyes": {
        "prefix": "Eye",
        "share_color": ["eyes"],
        "keywords": ["eyes", "eye", "eyed", "eye color", "eye colour", "eye corners", "eye sockets"],
        "dimensions": {
            "color": {
                "modifiers": COLORS + [
                    "hazel", "hazle", "bluish", "greyish", "amber", "pale", "blue green",
                ],
            },
            "shape": {
                "modifiers": [
                    "round", "circular", "oval", "almond", "narrow", "wide", "hooded",
                    "slanted", "tapered",
                ],
            },
            "size": {"modifiers": SIZE + ["beady"]},
            "depth": {"modifiers": ["deep", "deep set", "sunken", "hollow", "bulging", "protruding"]},
            "spacing": {"modifiers": SPACING},
            "tilt": {"modifiers": TILT},
            "other": {"modifiers": ["bright", "piercing", "tired", "squinting"]},
        },
    },
    "Eyebrows": {
        "prefix": "Eyebrow",
        "share_color": ["eyebrows", "brows"],
        "keywords": ["eyebrows", "eyebrow", "eye brows", "eye brow", "brows", "brow", "unibrow"],
        "dimensions": {
            "color": {"modifiers": HAIR_COLORS},
            "thickness": {"modifiers": THICKNESS},
            "shape": {
                "modifiers": ["arched", "curved", "straight", "angular", "rounded", "joined", "flat"],
            },
            "spacing": {"modifiers": SPACING},
            "other": {"modifiers": ["prominent", "strong", "tidy", "manicured"]},
        },
    },
    "Eyelids": {
        "prefix": "Eyelid",
        "keywords": ["eyelids", "eyelid", "eye lids", "eye lid"],
        "dimensions": {
            "shape": {"modifiers": ["hooded", "droopy", "double", "single"]},
        },
    },
    "Eyelashes": {
        "prefix": "Eyelash",
        "keywords": ["eyelashes", "eyelash", "eye lashes", "eye lash", "lashes"],
        "dimensions": {
            "length": {"modifiers": LENGTH},
            "thickness": {"modifiers": THICKNESS},
            "color": {"modifiers": HAIR_COLORS},
        },
    },
    "Under eyes": {
        "prefix": "Under-eye",
        "keywords": ["under eyes", "under eye"],
        "dimensions": {
            "appearance": {
                "direct": [
                    "eye bags", "eyebags", "bags under his eyes", "bags under her eyes", "dark circles",
                ],
                "modifiers": ["dark", "puffy", "sunken", "hollow"],
            },
        },
    },
    "Nose": {
        "keywords": ["nose", "nosed"],
        "dimensions": {
            "shape": {
                "modifiers": [
                    "straight", "straightish", "pointed", "pointy", "sharp", "hooked",
                    "crooked", "rounded", "flat", "roman", "button", "bulbous", "aquiline",
                ],
            },
            "size": {"modifiers": SIZE},
            "length": {"modifiers": LENGTH},
            "width": {"modifiers": WIDTH},
            "tilt": {"modifiers": TILT},
            # A part has its own vocabulary. "Wide nostrils" gives no nose width.
            "bridge": {
                "parts": ["nose bridge", "bridge of the nose", "nasal bridge"],
                "modifiers": ["high", "low", "wide", "thin", "narrow", "straight", "flat"],
            },
            "nostrils": {
                "parts": ["nostrils", "nostril"],
                "modifiers": ["wide", "narrow", "flared", "large", "small"],
            },
        },
    },
    "Ears": {
        "prefix": "Ear",
        "keywords": ["ears", "ear", "eared"],
        "dimensions": {
            "shape": {"modifiers": ["pointed", "pointy", "bent", "flat", "round"]},
            "size": {"modifiers": SIZE},
            "position": {
                "modifiers": ["prominent", "protruding", "sticking out", "low set", "high set"],
            },
            "lobes": {
                "parts": ["earlobes", "ear lobe", "ear lobes", "earlobe", "lobes"],
                "modifiers": ["attached", "detached", "large", "small", "long"],
            },
        },
    },
    "Cheeks": {
        "prefix": "Cheek",
        "keywords": ["cheeks", "cheek"],
        "dimensions": {
            "fullness": {"modifiers": ["full", "round", "hollow", "sunken", "chubby", "plump"]},
        },
    },
    "Cheekbones": {
        "prefix": "Cheekbone",
        "keywords": ["cheekbones", "cheekbone", "cheek bones", "cheek bone"],
        "dimensions": {
            "height": {"modifiers": ["high", "low"]},
            "prominence": {"modifiers": DEFINITION},
        },
    },
    "Jaw": {
        "keywords": ["jaw", "jawline", "jaw line"],
        "dimensions": {
            "shape": {"modifiers": SHAPE + ["straight"]},
            "width": {"modifiers": WIDTH},
            "definition": {"modifiers": DEFINITION},
        },
    },
    "Chin": {
        "keywords": ["chin", "chinned"],
        "dimensions": {
            "shape": {"modifiers": SHAPE + ["pointed", "pointy", "cleft", "double", "receding"]},
            "size": {"modifiers": SIZE},
            "definition": {"modifiers": DEFINITION},
        },
    },
    "Mouth": {
        "keywords": ["mouth", "mouthed"],
        "dimensions": {
            "shape": {"modifiers": ["round", "curved", "upturned", "downturned"]},
            "size": {"modifiers": SIZE},
            "width": {"modifiers": WIDTH},
        },
    },
    "Lips": {
        "prefix": "Lip",
        "keywords": ["lips", "lip", "lipped"],
        "dimensions": {
            "shape": {"modifiers": ["bow", "curved", "rounded", "heart"]},
            "fullness": {
                "modifiers": ["thin", "thinner", "thinnish", "thick", "full", "plump", "narrow"],
            },
            "size": {"modifiers": SIZE},
            "color": {"modifiers": COLORS + ["pink", "pale"]},
            "part": {"modifiers": ["upper", "lower", "top", "bottom"]},
        },
    },
    "Teeth": {
        "keywords": ["teeth", "tooth"],
        "dimensions": {
            "color": {"modifiers": ["white", "yellow", "stained"]},
            "alignment": {"modifiers": ["straight", "crooked", "uneven"]},
            "condition": {"modifiers": ["missing", "chipped", "broken", "gapped"]},
        },
    },
    "Facial hair": {
        "keywords": ["facial hair", "face hair"],
        "dimensions": {
            "type": {
                "direct": [
                    "beard", "bearded", "beardless", "moustache", "mustache",
                    "goatee", "stubble", "sideburns", "side burns",
                ],
                "values": {"mustache": "moustache", "bearded": "beard"},
            },
            "length": {"modifiers": LENGTH},
            # "Light stubble" gives amount. "Light brown stubble" gives color.
            "color": {"modifiers": [color for color in HAIR_COLORS if color != "light"]},
            "amount": {
                "modifiers": [
                    "light", "thick", "thin", "heavy", "full", "sparse",
                    "little", "minimal", "patchy", "slight",
                ],
            },
            "grooming": {
                "direct": [
                    "clean shaven", "cleanshaven", "clean shaved", "unshaven", "five o'clock shadow",
                ],
                "modifiers": ["trimmed", "shaved", "shaven", "unkempt"],
            },
        },
    },
    "Glasses": {
        "presence": True,
        "keywords": [
            "glasses", "eyeglasses", "eye glasses", "eyewear", "eye wear", "spectacles", "specs",
        ],
        "dimensions": {
            "type": {"direct": ["sunglasses", "sun glasses", "reading glasses"]},
            "shape": {"modifiers": SHAPE},
            "color": {"modifiers": COLORS + ["gold", "silver"]},
            "frame": {"modifiers": ["rimless", "thick", "thin", "wire", "metal", "plastic"]},
        },
    },
    "Distinctive marks": {
        "prefix": "Distinctive mark",
        "keywords": ["distinctive marks", "distinguishing marks", "facial marks"],
        "dimensions": {
            "type": {
                "direct": [
                    "scar", "scars", "mole", "moles", "birthmark", "birth mark",
                    "freckles", "freckle", "dimples", "dimple", "tattoo", "tattoos",
                    "piercing", "piercings", "wrinkles", "wrinkle", "blemishes", "acne", "spots",
                ],
            },
            "location": {"modifiers": ["left", "right", "upper", "lower"]},
        },
    },
    "Expression": {
        "keywords": ["expression", "facial expression"],
        "dimensions": {
            "type": {
                "direct": [
                    "smile", "smiling", "grin", "grinning", "frown", "frowning", "scowl", "smirk",
                ],
                "modifiers": ["happy", "sad", "neutral", "serious", "angry", "surprised"],
            },
        },
    },
}


# Preserve the original public list of dimensions for existing notebooks.
DIMENSIONS = {
    feature: " ".join(name for name in spec["dimensions"] if name != "other")
    for feature, spec in FEATURES.items()
}


def column_name(feature, dimension):
    prefix = FEATURES[feature].get("prefix", feature)
    return f"{prefix} {dimension}"


def _detail_columns():
    columns = {}
    used = set(FEATURES) | {"Description"}
    for feature, spec in FEATURES.items():
        dimensions = list(spec["dimensions"])
        if "other" not in dimensions:
            dimensions.append("other")
        dimensions.append("status")
        for dimension in dimensions:
            column = column_name(feature, dimension)
            if column in used:
                raise ValueError(f"Duplicate column: {column}")
            columns[feature, dimension] = column
            used.add(column)
    return columns


COLUMNS = _detail_columns()
STATUS_COLUMNS = {feature: COLUMNS[feature, "status"] for feature in FEATURES}
RACE_CATEGORIES = FEATURES["Race"]["dimensions"]["label"]["categories"]
RACE_CODES = {}
for label, synonyms in RACE_CATEGORIES.items():
    for term in [label.lower(), *synonyms]:
        if term in RACE_CODES:
            raise ValueError(f"Duplicate Race term: {term}")
        RACE_CODES[term] = label


def _code_race(values, hints):
    """Keep a single study code. Preserve nonstandard terms and alternatives."""
    terms = values.pop("Race label", [])
    extra = values.get("Race other", [])
    labels = {RACE_CODES.get(term.lower(), "Other") for term in terms}

    if hints == {"unknown"}:
        # "Cannot tell whether he was white" does not assert a category.
        if terms:
            values["Race other"] = list(dict.fromkeys(terms + extra))
        return
    if "Mixed" in labels and "uncertain" not in hints:
        # Explicit "mixed race, black and white" describes a single category.
        labels = {"Mixed"}
    if len(labels) == 1:
        values["Race label"] = list(labels)
    elif len(labels) > 1:
        # Do not silently choose between alternatives or infer Mixed.
        hints.add("uncertain")
    elif extra:
        values["Race label"] = ["Other"]

    if extra or len(terms) > 1 or any(term.title() not in RACE_CATEGORIES for term in terms):
        values["Race other"] = list(dict.fromkeys(terms + extra))


def _status(feature, hints, has_detail):
    """A named feature alone supplies no detail. Explicit absence does."""
    if "uncertain" in hints:
        return "uncertain"
    if "specified" in hints:
        return "specified"
    if "unknown" in hints:
        return "unknown"
    if has_detail or FEATURES[feature].get("presence"):
        return "specified"
    return "unknown"


class DescriptionFeatureTable(pd.DataFrame):
    """1 means mentioned, including negatives such as 'no glasses'.

    A status is recorded for each feature, including unmentioned ones.
    Missing details are NA. Multiple terms are separated by ' | '.
    The original Description is kept for checking ambiguity and negation.
    """

    @property
    def _constructor(self):
        # Keep mention_counts() available after filtering rows or columns.
        return DescriptionFeatureTable

    @staticmethod
    def codebook():
        """List all feature flags and their detail columns, even if unused."""
        rows = []
        for (feature, dimension), column in COLUMNS.items():
            rows.append((feature, dimension, column))
        return pd.DataFrame(rows, columns=["Feature", "Dimension", "Column"])

    @classmethod
    def from_mentions(cls, descriptions, mentions_by_row):
        """Combine backend results without counting a feature twice in a row."""
        template = {}
        for (feature, dimension), column in COLUMNS.items():
            template[feature] = 0
            template[column] = "unmentioned" if dimension == "status" else pd.NA

        rows = []
        for mentions in mentions_by_row:
            row = template.copy()
            values = {}
            hints = {}
            detailed = set()
            for feature, dimension, value in mentions:
                if feature not in FEATURES:
                    raise ValueError(f"Unknown feature: {feature}")
                hints.setdefault(feature, set())
                if dimension == "status":
                    if value not in STATUSES[1:]:
                        raise ValueError(f"Invalid status for a mentioned feature: {value}")
                    hints[feature].add(value)
                    continue
                row[feature] = 1
                if not dimension:
                    continue
                if (feature, dimension) not in COLUMNS:
                    raise ValueError(f"Unknown dimension: {feature} {dimension}")
                detailed.add(feature)
                column = COLUMNS[feature, dimension]
                items = values.setdefault(column, [])
                if value not in items:
                    items.append(value)
            if "Race" in hints:
                _code_race(values, hints["Race"])
            for feature, signals in hints.items():
                if row[feature]:
                    row[STATUS_COLUMNS[feature]] = _status(feature, signals, feature in detailed)
            for column, items in values.items():
                row[column] = " | ".join(items)
            rows.append(row)

        table = cls(rows, columns=list(template), index=descriptions.index)
        table["Description"] = descriptions
        return table

    def mention_counts(self):
        """Count descriptions mentioning each feature or giving a detail."""
        counts = {}
        for column in self.columns:
            if column in FEATURES:
                counts[column] = self[column].eq(1).sum()
            elif column != "Description" and column not in STATUS_COLUMNS.values():
                counts[column] = _has_detail(self[column]).sum()
        return pd.Series(counts, name="Descriptions")

    def status_counts(self):
        """Count descriptions by status. Each feature's row sums to len(self).

        Unmentioned means no match. Specified includes explicit absence.
        Uncertain indicates a tentative description or competing alternatives.
        Unknown includes inability to recall and mentions with no coded detail.
        """
        counts = {}
        for feature, column in STATUS_COLUMNS.items():
            if column in self.columns:
                counts[feature] = self[column].value_counts()
        return pd.DataFrame(counts, index=STATUSES).fillna(0).astype(int).T

    def _feature_counts(self, features, top_n=None):
        """Validate and count the selected feature flags."""
        if self.empty or not self.columns.is_unique:
            raise ValueError("Expected a nonempty feature table with unique columns.")
        if features is None:
            names = [name for name in FEATURES if name in self]
        else:
            if top_n is not None:
                raise ValueError("Choose either features or top_n.")
            names = [features] if isinstance(features, str) else list(features)
        if not names or len(names) != len(set(names)):
            raise ValueError("Select at least one feature without duplicates.")

        for name in names:
            if name not in FEATURES or name not in self:
                raise ValueError(f"Unknown or missing feature: {name}")
            if not self[name].isin([0, 1]).all():
                raise ValueError(f"{name} must contain only 0 or 1.")

        counts = self[names].mention_counts()
        if features is None:
            counts = counts.sort_values(ascending=False, kind="stable")
        if top_n is not None:
            if type(top_n) is not int or top_n < 1:
                raise ValueError("top_n must be a positive integer.")
            counts = counts.head(top_n)
        return counts

    def dimension_frequency(self, feature=None, *, denominator="all", include_other=True):
        """Summarize coded dimensions for one feature, a list, or the whole codebook.

        "all" uses every row. "feature" uses rows mentioning the parent feature,
        including uncertain and unknown mentions. A zero denominator gives NaN.
        Several values in one cell count once. Dimensions can overlap.
        Results follow codebook order. Set include_other=False to omit "other".
        """
        if denominator not in ("all", "feature"):
            raise ValueError('denominator must be "all" or "feature".')
        if not isinstance(include_other, bool):
            raise TypeError("include_other must be True or False.")
        parents = self._feature_counts(feature)
        rows = []
        for (parent, dimension), column in COLUMNS.items():
            if parent not in parents.index or dimension == "status":
                continue
            if dimension == "other" and not include_other:
                continue
            if column not in self:
                raise ValueError(f"Missing dimension column: {column}")

            present = _has_detail(self[column])
            if (present & self[parent].eq(0)).any():
                raise ValueError(f"{column} has a value where {parent} is unmentioned.")
            count = int(present.sum())
            total = len(self) if denominator == "all" else int(parents[parent])
            percentage = 100 * count / total if total else float("nan")
            rows.append((parent, dimension, column, count, total, percentage))

        return pd.DataFrame(rows, columns=[
            "Feature", "Dimension", "Column", "Count", "Denominator", "Percentage",
        ])

    def plot_dimension_frequency(self, feature, *, denominator="all", include_other=True, ax=None):
        """Plot one feature's dimensions, ranked by how many descriptions give a value.

        Use table.plot_dimension_frequency("Hair", denominator="feature") for
        percentages among descriptions mentioning hair. Returns a Matplotlib Figure.
        """
        if not isinstance(feature, str):
            raise TypeError('Pass one feature name, e.g. "Hair".')
        summary = self.dimension_frequency(
            feature, denominator=denominator, include_other=include_other
        )
        if summary.empty:
            raise ValueError(f"No dimensions selected for {feature}.")
        counts = summary.set_index("Column")["Count"].sort_values(ascending=False, kind="stable")
        total = int(summary["Denominator"].iloc[0])
        title = f"{feature} by dimension"
        scope = "all descriptions" if denominator == "all" else f"descriptions mentioning {feature.lower()}"
        return _frequency_bars(ax, counts, total, title, scope)

    def plot_mention_frequency(self, features=None, *, top_n=None, ax=None):
        """Plot the percentage of descriptions mentioning each feature.

        By default, show all features in descending order, including zeros.
        Pass a feature name or list to set the order, or top_n to show the
        most frequent features. Returns a Matplotlib Figure for savefig().
        For custom subplots use layout="constrained" to fit the value columns.

        Example: table.plot_mention_frequency(top_n=10)
        """
        counts = self._feature_counts(features, top_n)
        return _frequency_bars(ax, counts, len(self), "Feature mentions", "descriptions")

    def plot_status_distribution(self, features=None, *, top_n=None, labels="count", ax=None):
        """Plot all four statuses as percentages of all retained descriptions.

        The first three segments together equal the feature's mention rate.
        Use labels="count" or "percent" for the numbers beside the bars.
        Selection and ordering are the same as plot_mention_frequency().

        Example: table.plot_status_distribution(["Age", "Hair"], labels="percent")
        """
        if labels not in ("count", "percent"):
            raise ValueError('labels must be "count" or "percent".')
        names = self._feature_counts(features, top_n).index
        for name in names:
            column = STATUS_COLUMNS[name]
            if column not in self or not self[column].isin(STATUSES).all():
                raise ValueError(f"Missing or invalid status values in {column}.")
            if (self[column].eq("unmentioned") != self[name].eq(0)).any():
                raise ValueError(f"{name} and {column} disagree about which rows mention {name}.")

        counts = self.status_counts().loc[names]
        percentages = 100 * counts / len(self)
        ax = _feature_axes(ax, names, len(self), "Status distribution by feature", width=12)
        left = 0
        for i, (status, color) in enumerate(_STATUS_COLORS.items()):
            widths = percentages[status]
            ax.barh(range(len(names)), widths, left=left, height=0.60, color=color, label=status)
            left = left + widths
            if labels == "count":
                values = [f"{n:,}" for n in counts[status]]
            else:
                values = [f"{p:.2f}%" for p in widths]
            _value_column(ax, 45 + 75 * i, status.capitalize(), values, color)
        return ax.figure


# Leave unmentioned last so both charts can be read from the same zero line.
_STATUS_COLORS = {
    "specified": "#08776D",
    "uncertain": "#ECA43B",
    "unknown": "#745597",
    "unmentioned": "#DFE6EB",
}


def _has_detail(column):
    """Treat missing cells, empty strings and whitespace as uncoded."""
    return column.astype("string").str.strip().fillna("").ne("")


def _frequency_bars(ax, counts, total, title, scope):
    """Use the same percentage scale and numeric labels for features and dimensions."""
    ax = _feature_axes(ax, counts.index, total, title, width=9)
    if total:
        percentages = 100 * counts / total
        ax.barh(range(len(counts)), percentages, height=0.60, color="#176A8C")
        ax.set_xlabel(f"Share of {scope} (N = {total:,})")
        shares = [f"{p:.2f}%" for p in percentages]
    else:
        ax.set_xticks([])
        ax.set_xlabel(f"No {scope} (N = 0)")
        shares = ["N/A"] * len(counts)
    _value_column(ax, 32, "Count", [f"{n:,}" for n in counts])
    _value_column(ax, 92, "Share", shares)
    return ax.figure


def _feature_axes(ax, names, total, title, width):
    """Create a standalone figure unless the caller supplied a subplot."""
    if ax is None:
        import matplotlib.pyplot as plt

        height = max(2.4, 1.4 + 0.35 * len(names))
        figure, ax = plt.subplots(figsize=(width, height), layout="constrained")
        figure.get_layout_engine().set(w_pad=0.20, h_pad=0.16)

    ax.set_title(title, loc="left", fontsize=14, weight="bold", pad=12, color="#193449")
    ax.set_yticks(range(len(names)), names)
    ax.set_ylim(len(names) - 0.5, -0.5)
    ax.set_xlim(0, 100)
    ticks = range(0, 101, 20)
    ax.set_xticks(ticks, [f"{tick}%" for tick in ticks])
    ax.set_xlabel(f"Share of descriptions (N = {total:,})", labelpad=9, color="#354D62")
    ax.tick_params(length=0, pad=7, colors="#354D62")
    ax.spines[:].set_visible(False)
    ax.set_axisbelow(True)
    ax.grid(axis="x", color="#DFE6EB", linewidth=0.8)
    return ax


def _value_column(ax, offset, heading, values, color=None):
    """Use fixed spacing in points so even tiny or zero segments have readable values."""
    ink = "#20384B"
    if color in (_STATUS_COLORS["specified"], _STATUS_COLORS["unknown"]):
        ink = "white"
    ax.annotate(heading, (1, 1), xycoords="axes fraction", xytext=(offset, 17),
                textcoords="offset points", ha="center", va="center", fontsize=9,
                weight="bold", color=ink, bbox=dict(facecolor=color or "none", edgecolor="none"))
    for row, value in enumerate(values):
        ax.annotate(value, (1, row), xycoords=ax.get_yaxis_transform(), xytext=(offset, 0),
                    textcoords="offset points", ha="center", va="center",
                    fontsize=9, color="#20384B")
