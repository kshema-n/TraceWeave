
from traceweave.nlp.entity_resolver import (normalize_entity_name, resolve_entity)

def test_normalize_entity_name():
  assert normalize_entity_name(" MICROSOFT! ") == "microsoft"

def test_exact_entity_match():
  result = resolve_entity("Microsoft")
  assert result["canonical_name"] == "microsoft"
  assert result["match_type"] == "exact"

def test_alias_entity_match():
    result = resolve_entity("MSFT")
    assert result["canonical_name"] == "microsoft"
    assert result["match_type"] == "exact"


def test_fuzzy_entity_match():
    result = resolve_entity("Googlle")
    assert result["canonical_name"] == "google"
    assert result["match_type"] == "fuzzy"
    assert result["confidence"] >= 85


def test_unknown_entity_remains_unresolved():
    result = resolve_entity("Unknown Company")
    assert result["canonical_name"] is None
    assert result["match_type"] == "unresolved"
