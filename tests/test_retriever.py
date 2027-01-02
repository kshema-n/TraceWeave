
from traceweave.investigation.retriever import (
    chunk_evidence_records,
    retrieve_evidence
)


def test_chunk_evidence_records():
    records = [{
        "text": "Microsoft acquired Activision Blizzard. Google partnered with NASA.",
        "source_id": "source-1",
        "source_name": "sample.txt",
        "page_no": None,
        "record_id": 1
    }]

    chunks = chunk_evidence_records(records)

    assert len(chunks) == 2
    assert chunks[0]["text"] == "Microsoft acquired Activision Blizzard."
    assert chunks[1]["text"] == "Google partnered with NASA."


def test_chunk_preserves_source_information():
    records = [{
        "text": "Microsoft acquired Activision Blizzard.",
        "source_id": "source-1",
        "source_name": "sample.txt",
        "page_no": 2,
        "record_id": 5
    }]

    chunks = chunk_evidence_records(records)

    assert chunks[0]["source_id"] == "source-1"
    assert chunks[0]["source_name"] == "sample.txt"
    assert chunks[0]["page_no"] == 2
    assert chunks[0]["record_id"] == 5


def test_empty_records_return_no_chunks():
    assert chunk_evidence_records([]) == []


def test_retriever_returns_ranked_evidence():
    results = retrieve_evidence(
        "What did Microsoft acquire?",
        top_k=2
    )

    assert len(results) <= 2
    assert results[0]["text"].startswith("Microsoft acquired")
    assert results[0]["source_name"] == "day9_sample.txt"
