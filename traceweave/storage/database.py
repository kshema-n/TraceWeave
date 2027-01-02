

import sqlite3
import json

DB_PATH = "/content/drive/MyDrive/TraceWeave/traceweave.db"

def get_connection():
    connection = sqlite3.connect(DB_PATH, timeout=30)
    connection.execute("PRAGMA foreign_keys = ON")
    connection.execute("PRAGMA busy_timeout = 30000")
    return connection


def initialize_database():
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS sources (
            source_id TEXT PRIMARY KEY,
            source_type TEXT NOT NULL,
            source_name TEXT NOT NULL,
            source_location TEXT NOT NULL,
            content_hash TEXT,
            ingested_at TEXT NOT NULL
        )
        """)

        cursor.execute("""
        CREATE TABLE IF NOT EXISTS source_records (
            record_id INTEGER PRIMARY KEY AUTOINCREMENT,
            source_id TEXT NOT NULL,
            page_no INTEGER,
            row_no INTEGER,
            title TEXT,
            text TEXT,
            data TEXT,
            FOREIGN KEY (source_id) REFERENCES sources(source_id)
        )
        """)

        cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS unique_file_hash
        ON sources(source_type, content_hash)
        WHERE content_hash IS NOT NULL
        AND source_type != 'url'
        """)

        cursor.execute("""
        CREATE UNIQUE INDEX IF NOT EXISTS unique_url_location
        ON sources(source_location)
        WHERE source_type = 'url'
        """)

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def save_source(source):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
        INSERT INTO sources (
            source_id,
            source_type,
            source_name,
            source_location,
            content_hash,
            ingested_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
        """, (
            source["source_id"],
            source["source_type"],
            source["source_name"],
            source["source_location"],
            source.get("content_hash"),
            source["ingested_at"]
        ))

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()


def save_source_records(source_id, records):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        for record in records:
            cursor.execute("""
            INSERT INTO source_records (
                source_id,
                page_no,
                row_no,
                title,
                text,
                data
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """, (
                source_id,
                record.get("page_no"),
                record.get("row_no"),
                record.get("title"),
                record.get("text"),
                json.dumps(record["data"]) if "data" in record else None
            ))

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()



def save_complete_source(source):
    connection = get_connection()

    try:
        cursor = connection.cursor()

        # Check for duplicate files using their content hash
        if source["source_type"] != "url":
            cursor.execute("""
                SELECT source_id
                FROM sources
                WHERE source_type = ? AND content_hash = ?
            """, (source["source_type"], source.get("content_hash")))

        # Check for duplicate URLs using their location
        else:
            from traceweave.ingestion.source_manager import normalize_url

            normalized_location = normalize_url(source["source_location"])

            cursor.execute("""
                SELECT source_id
                FROM sources
                WHERE source_type = 'url' AND source_location = ?
            """, (normalized_location,))

        existing_source = cursor.fetchone()

        if existing_source:
            raise ValueError(
                f"Duplicate source detected. Existing source ID: {existing_source[0]}"
            )

        # Save source metadata
        cursor.execute("""
            INSERT INTO sources (
                source_id, source_type, source_name,
                source_location, content_hash, ingested_at
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            source["source_id"],
            source["source_type"],
            source["source_name"],
            source["source_location"],
            source.get("content_hash"),
            source["ingested_at"]
        ))

        # Save evidence records
        for record in source["content"]:
            cursor.execute("""
                INSERT INTO source_records (
                    source_id, page_no, row_no, title, text, data
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                source["source_id"],
                record.get("page_no"),
                record.get("row_no"),
                record.get("title"),
                record.get("text"),
                json.dumps(record["data"]) if "data" in record else None
            ))

        connection.commit()
        return source["source_id"]

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()

def get_all_evidence_records():
    """Retrieve evidence records along with their source information."""

    connection = get_connection()

    try:
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                sr.record_id,
                sr.source_id,
                s.source_name,
                s.source_type,
                s.source_location,
                sr.page_no,
                sr.row_no,
                sr.title,
                sr.text,
                sr.data,
                s.ingested_at
            FROM source_records sr
            JOIN sources s
                ON sr.source_id = s.source_id
            ORDER BY sr.record_id
        """)

        rows = cursor.fetchall()
        columns = [column[0] for column in cursor.description]

        return [
            dict(zip(columns, row))
            for row in rows
        ]

    finally:
        connection.close()
