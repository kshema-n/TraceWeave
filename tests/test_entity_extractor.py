
from traceweave.nlp.entity_extractor import extract_entities

def test_entities_returns_list():
  text = "Microsoft acquired Activision Blizzard in 2023"
  entities = extract_entities(text)
  assert isinstance(entities, list)

def test_extract_entities_finds_microsoft():
  text = "Microsoft acquired Activision Blizzard in 2023"
  entities = extract_entities(text)
  entity_names = [entity["text"] for entity in entities]
  assert "Microsoft" in entity_names

def test_extract_entities_finds_date():
  text = "Microsoft acquired Activision Blizzard in 2023"
  entities = extract_entities(text)
  entity_names = [entity["text"] for entity in entities]
  assert "2023" in entity_names

def test_entity_character_positions():
  text = "Google partnered with NASA in 2024."
  entities = extract_entities(text)
  nasa = next(entity for entity in entities if entity["text"] == "NASA")
  assert text[nasa["start_char"]:nasa["end_char"]] == "NASA"

def test_empty_text_returns_empty_list():
  entities = extract_entities("")
  assert entities == []
