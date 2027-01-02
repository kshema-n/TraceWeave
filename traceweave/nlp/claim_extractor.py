import spacy
nlp = spacy.load("en_core_web_sm")

def extract_claims(text):
  doc = nlp(text)
  claims = []

  for sentence in doc.sents:
    subject = None
    predicate = None
    obj = None
    date = None

    #extract dates
    for ent in sentence.ents:
      if ent.label_ == "DATE":
        date = ent.text 

    for token in sentence:
      if token.dep_ == "ROOT" and token.pos_ == "VERB":
        predicate = token.text
        for child in token.children:
         if child.dep_ in ("nsubj", "nsubjpass"):
          subject = child
         elif child.dep_ in ("dobj", "obj"):
          obj = child
         elif child.dep_ == "prep":
          for prep_child in child.children:
            if prep_child.dep_ == "pobj":
              #ignore dates as relationship objects
              is_date = any(ent.start <= prep_child.i < ent.end
                            and ent.label_ == "DATE"
                            for ent in sentence.ents)
              if not is_date:
                obj = prep_child
                predicate = f"{predicate} {child.text}"
    if subject:
      subject_text = next(
         (ent.text for ent in doc.ents 
         if ent.start <= subject.i <ent.end),
         subject.text
      )
    else:
      subject_text = None
    
    if obj:
      object_text = next(
          (ent.text for ent in doc.ents
           if ent.start <= obj.i <ent.end),
          obj.text
      )
    else:
      object_text = None
    
    #store only claims with a subject, predicate and object
    if subject_text and predicate and object_text:
      claims.append({
          "subject": subject_text,
          "predicate": predicate,
          "object": object_text,
          "date": date,
          "evidence": sentence.text
      })
  return claims
