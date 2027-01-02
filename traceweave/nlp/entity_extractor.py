
import spacy
nlp = spacy.load("en_core_web_sm")

def extract_entities(text):
  doc = nlp(text)
  entities = []

  for entity in doc.ents:
    entity_data = {
      "text": entity.text,
      "label": entity.label_,
      "description": spacy.explain(entity.label_),
      "start_char": entity.start_char,
      "end_char": entity.end_char
    }
    entities.append(entity_data)
  return entities
