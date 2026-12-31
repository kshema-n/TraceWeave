
import os
import uuid
import hashlib
from urllib.parse import urlsplit, urlunsplit
from datetime import datetime, timezone

from traceweave.ingestion.document_reader import extract_document


def calculate_file_hash(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(4096), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def normalize_url(url):
    parts = urlsplit(url)
    normalized_path = parts.path.rstrip("/")

    return urlunsplit((
        parts.scheme.lower(),
        parts.netloc.lower(),
        normalized_path,
        parts.query,
        ""
    ))


def create_source(source_location):
    source_id = str(uuid.uuid4())

    if source_location.startswith(("http://", "https://")):
        source_type = "url"
        source_location = normalize_url(source_location)
        source_name = source_location
        content_hash = None

    else:
        source_type = os.path.splitext(source_location)[1].lower().replace(".", "")
        source_name = os.path.basename(source_location)
        content_hash = calculate_file_hash(source_location)

    content = extract_document(source_location)
    ingested_at = datetime.now(timezone.utc).isoformat()

    source_record = {
        "source_id": source_id,
        "source_type": source_type,
        "source_name": source_name,
        "source_location": source_location,
        "content_hash": content_hash,
        "ingested_at": ingested_at,
        "content": content
    }

    return source_record
