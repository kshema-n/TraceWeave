
import pytest
from traceweave.ingestion.source_manager import normalize_url


def test_normalize_url_removes_trailing_slash():
    result = normalize_url("https://example.com/")

    assert result == "https://example.com"


def test_normalize_url_ignores_domain_case():
    result = normalize_url("https://EXAMPLE.COM")

    assert result == "https://example.com"


def test_normalize_url_removes_fragment():
    result = normalize_url("https://example.com/page#section")

    assert result == "https://example.com/page"


def test_normalize_url_preserves_query():
    result = normalize_url("https://example.com/search?q=test")

    assert result == "https://example.com/search?q=test"

import hashlib
from traceweave.ingestion.source_manager import calculate_file_hash


def test_calculate_file_hash(tmp_path):
    file_path = tmp_path / "sample.txt"
    file_path.write_bytes(b"TraceWeave")

    result = calculate_file_hash(str(file_path))
    expected = hashlib.sha256(b"TraceWeave").hexdigest()

    assert result == expected

import pytest
from traceweave.storage import database


@pytest.fixture
def isolated_database(tmp_path, monkeypatch):
    test_db_path = tmp_path / "test_traceweave.db"

    monkeypatch.setattr(database, "DB_PATH", str(test_db_path))

    database.initialize_database()

    return database
    


def make_source(
    source_type="pdf",
    name="sample.pdf",
    source_location="sample.pdf",
    content_hash="hash123",
    source_id="source-1",
    content=None
):
    if content is None:
        content = [
            {
                "page_no": 1,
                "text": "Company A acquired Company B in 2022"
            }
        ]

    return {
        "source_id": source_id,
        "source_type": source_type,
        "source_name": name,
        "source_location": source_location,
        "content_hash": content_hash,
        "ingested_at": "2026-12-31T00:00:00+00:00",
        "content": content
    }


def test_save_complete_source_successfully(isolated_database):
    source = make_source()

    isolated_database.save_complete_source(source)

    connection = isolated_database.get_connection()

    try:
        source_count = connection.execute(
            "SELECT COUNT(*) FROM sources"
        ).fetchone()[0]

        record_count = connection.execute(
            "SELECT COUNT(*) FROM source_records"
        ).fetchone()[0]

        assert source_count == 1
        assert record_count == 1

    finally:
        connection.close()

def test_duplicate_file_is_rejected(isolated_database):
    first_source = make_source()
    isolated_database.save_complete_source(first_source)

    duplicate_source = make_source(
        source_id="source-2",
        name="another_name.pdf"
    )

    with pytest.raises(ValueError, match="Duplicate source detected"):
        isolated_database.save_complete_source(duplicate_source)

    connection = isolated_database.get_connection()

    try:
        source_count = connection.execute(
            "SELECT COUNT(*) FROM sources"
        ).fetchone()[0]

        record_count = connection.execute(
            "SELECT COUNT(*) FROM source_records"
        ).fetchone()[0]

        assert source_count == 1
        assert record_count == 1

    finally:
        connection.close()

def test_duplicate_url_is_rejected(isolated_database):
    first_source = make_source(
        source_type="url",
        name="https://example.com",
        source_location="https://example.com",
        content_hash=None
    )

    isolated_database.save_complete_source(first_source)

    duplicate_source = make_source(
        source_type="url",
        name="https://EXAMPLE.COM/",
        source_location="https://EXAMPLE.COM/",
        content_hash=None,
        source_id="source-2"
    )

    with pytest.raises(ValueError, match="Duplicate source detected"):
        isolated_database.save_complete_source(duplicate_source)

    connection = isolated_database.get_connection()

    try:
        source_count = connection.execute(
            "SELECT COUNT(*) FROM sources"
        ).fetchone()[0]

        assert source_count == 1

    finally:
        connection.close()

import sqlite3


def test_save_complete_source_rolls_back_on_evidence_failure(isolated_database):
    connection = isolated_database.get_connection()

    try:
        connection.execute("""
            CREATE TRIGGER force_evidence_failure
            BEFORE INSERT ON source_records
            BEGIN
                SELECT RAISE(ABORT, 'Intentional test failure');
            END;
        """)

    finally:
        connection.close()

    source = make_source(
        source_id="rollback-test",
        content_hash="rollback-hash"
    )

    with pytest.raises(sqlite3.IntegrityError):
        isolated_database.save_complete_source(source)

    connection = isolated_database.get_connection()

    try:
        source_count = connection.execute(
            "SELECT COUNT(*) FROM sources"
        ).fetchone()[0]

        record_count = connection.execute(
            "SELECT COUNT(*) FROM source_records"
        ).fetchone()[0]

        assert source_count == 0
        assert record_count == 0

    finally:
        connection.close()
