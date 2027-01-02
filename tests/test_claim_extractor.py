
from traceweave.nlp.claim_extractor import extract_claims


def test_direct_relationship():
    result = extract_claims(
        "Amazon acquired Whole Foods in 2017."
    )

    assert result[0]["subject"] == "Amazon"
    assert result[0]["predicate"] == "acquired"
    assert result[0]["object"] == "Whole Foods"


def test_prepositional_relationship():
    result = extract_claims(
        "Google partnered with NASA in 2024."
    )

    assert result[0]["subject"] == "Google"
    assert result[0]["predicate"] == "partnered with"
    assert result[0]["object"] == "NASA"


def test_date_extraction():
    result = extract_claims(
        "Microsoft invested in OpenAI in 2023."
    )

    assert result[0]["date"] == "2023"


def test_complete_entity_names():
    result = extract_claims(
        "Microsoft acquired Activision Blizzard in 2023."
    )

    assert result[0]["object"] == "Activision Blizzard"


def test_sentence_without_relationship():
    result = extract_claims(
        "The weather was pleasant today."
    )

    assert result == []
