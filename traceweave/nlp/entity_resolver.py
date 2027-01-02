
import re
from rapidfuzz import fuzz

def normalize_entity_name(name):
    """Standardise an entity name for comparison."""

    if not isinstance(name, str):
        raise TypeError("Entity name must be a string")

    name = name.lower()
    name = re.sub(r"[^\w\s]", "", name)
    name = " ".join(name.split())

    return name


# Known aliases mapped to their canonical entity names
ENTITY_ALIASES = {
    "microsoft": [
        "microsoft",
        "microsoft corporation",
        "msft"
    ],
    "google": [
        "google",
        "google llc",
        "alphabet"
    ]
}


def resolve_entity(name, threshold = 85):
    """Resolve an entity and return its matching confidence."""

    normalized_name = normalize_entity_name(name)

    for canonical_name, aliases in ENTITY_ALIASES.items():
        normalized_aliases = [
            normalize_entity_name(alias) for alias in aliases
        ]

        if normalized_name in normalized_aliases:
            return {
                "canonical_name": canonical_name,
                "confidence": 100.0,
                "match_type": "exact"
            }

    best_match = None
    highest_score = 0

    for canonical_name, aliases in ENTITY_ALIASES.items():
      for alias in aliases:
        normalized_alias = normalize_entity_name(alias)
        score = fuzz.ratio(normalized_name, normalized_alias)

        if score > highest_score:
          highest_score = score
          best_match = canonical_name
      
    if highest_score >= threshold:
      return {
                "canonical_name": best_match,
                "confidence": round(highest_score, 2),
                "match_type": "fuzzy"
            }
    
    return {
                "canonical_name": None,
                "confidence": round(highest_score, 2),
                "match_type": "unresolved"
            }
