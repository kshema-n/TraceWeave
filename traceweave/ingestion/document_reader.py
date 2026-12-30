
import os
import pymupdf
import pandas as pd
from traceweave.ingestion.url_reader import extract_url

def extract_pdf_pages(file_path):
    doc = pymupdf.open(file_path)
    pages = []

    for page_number, page in enumerate(doc, start=1):
        page_data = {
            "page_no": page_number,
            "text": page.get_text()
        }
        pages.append(page_data)

    doc.close()
    return pages


def extract_txt(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        text = file.read()

    return [{
        "page_no": None,
        "text": text
    }]


def extract_csv(file_path):
    df = pd.read_csv(file_path)

    records = []

    for index, row in df.iterrows():
        record = {
            "row_no": index + 1,
            "data": row.to_dict()
        }

        records.append(record)

    return records


def extract_document(file_path):
    if file_path.startswith(("http://", "https://")):
        return extract_url(file_path)

    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".pdf":
        return extract_pdf_pages(file_path)

    elif extension == ".txt":
        return extract_txt(file_path)

    elif extension == ".csv":
        return extract_csv(file_path)

    else:
        raise ValueError("Unsupported file format")
