
import os
import pymupdf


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


def extract_document(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"File not found: {file_path}")

    extension = os.path.splitext(file_path)[1].lower()

    if extension == ".pdf":
        return extract_pdf_pages(file_path)

    elif extension == ".txt":
        return extract_txt(file_path)

    else:
        raise ValueError("Unsupported file format")
