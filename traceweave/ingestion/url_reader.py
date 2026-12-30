
import requests
from bs4 import BeautifulSoup


def extract_url(url):
    response = requests.get(
        url,
        timeout=15,
        headers={"User-Agent": "TraceWeave/0.1"}
    )

    response.raise_for_status()

    content_type = response.headers.get("Content-Type", "")

    if "text/html" not in content_type.lower():
        raise ValueError("URL does not point to an HTML webpage")

    soup = BeautifulSoup(response.text, "html.parser")

    title = soup.title.get_text(strip=True) if soup.title else None

    for element in soup(["script", "style", "nav", "footer"]):
        element.decompose()

    page_text = soup.get_text(separator=" ", strip=True)

    return [{
        "page_no": None,
        "title": title,
        "text": page_text
    }]
