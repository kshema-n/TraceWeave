
import re

from traceweave.storage.database import get_all_evidence_records
from traceweave.nlp.semantic_search import (
    generate_embeddings,
    semantic_search
)


def chunk_evidence_records(records):
    """Split evidence records into searchable sentences."""

    chunks = []

    for record in records:
        text = record.get("text")

        if not text or not text.strip():
            continue

        sentences = re.split(r'(?<=[.!?])\s+', text.strip())

        for sentence in sentences:
            if sentence.strip():
                chunks.append({
                    "text": sentence.strip(),
                    "source_id": record["source_id"],
                    "source_name": record["source_name"],
                    "page_no": record["page_no"],
                    "record_id": record["record_id"]
                })

    return chunks


def retrieve_evidence(query, top_k=5):
    """Search stored evidence and return ranked results with provenance."""

    records = get_all_evidence_records()

    chunks = chunk_evidence_records(records)

    if not chunks:
        return []

    chunk_texts = [chunk["text"] for chunk in chunks]

    embeddings = generate_embeddings(chunk_texts)

    results = semantic_search(
        query,
        chunk_texts,
        embeddings,
        top_k=top_k
    )

    retrieved_evidence = []
    used_indices = set()

    for result in results:
        for index, chunk in enumerate(chunks):
            if (
                index not in used_indices
                and chunk["text"] == result["text"]
            ):
                used_indices.add(index)

                retrieved_evidence.append({
                    **result,
                    "source_id": chunk["source_id"],
                    "source_name": chunk["source_name"],
                    "page_no": chunk["page_no"],
                    "record_id": chunk["record_id"]
                })

                break

    return retrieved_evidence
