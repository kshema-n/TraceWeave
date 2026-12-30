import os
import uuid
from datetime import datetime, timezone

from traceweave.ingestion.document_reader import extract_document

def create_source(source_location):
  source_id = str(uuid.uuid4())
  
  if source_location.startswith(("http://", "https://")):
    source_type = "url"
    source_name = source_location

  else: 
    source_type = os.path.splitext(source_location)[1].lower().replace(".", "")
    source_name = os.path.basename(source_location)

  content = extract_document(source_location)
  ingested_at = datetime.now(timezone.utc).isoformat()

  source_record = {
      "source_id": source_id,
      "source_type": source_type,
      "source_name": source_name,
      "source_location": source_location,
      "ingested_at": ingested_at,
      "content": content
  }
  return source_record
