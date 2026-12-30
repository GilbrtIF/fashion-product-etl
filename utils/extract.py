import re
import time
import requests
from bs4 import BeautifulSoup
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

from datetime import datetime, timezone
from .errors import checked

HEADERS = {"User-Agent": "FashionProductETL/1.0"}


@checked
def create_session():
    """Membuat session dengan retry agar request lebih stabil."""
    session = requests.Session()

    retry_strategy = Retry(
        total=5,
        backoff_factor=2,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
    )

    adapter = HTTPAdapter(max_retries=retry_strategy)
    session.mount("http://", adapter)
    session.mount("https://", adapter)
    session.headers.update(HEADERS)

    return session


@checked
def extract_product_data(section):
    """Mengekstrak data fashion dari satu elemen."""
    text = section.get_text("\n", strip=True)

    title_tag = section.find("h3")
    title = title_tag.text.strip() if title_tag else None

    price_match = re.search(r"\$\s*(\d+(?:\.\d+)?)", text)
    if price_match:
        price = price_match.group(0)
    elif "Price Unavailable" in text:
        price = "Price Unavailable"
    else:
        price = None

    if "Rating: Not Rated" in text:
        rating = "Not Rated"
    else:
        rating_match = re.search(
            r"Rating:\s*⭐?\s*(\d+(?:\.\d+)?\s*/\s*5|Invalid Rating\s*/\s*5)",
            text
        )
        rating = rating_match.group(1).strip() if rating_match else None

    colors_match = re.search(r"(\d+)\s+Colors", text, flags=re.IGNORECASE)
    colors = colors_match.group(0) if colors_match else None

    size_match = re.search(r"Size:\s*([A-Za-z0-9]+)", text)
    size = f"Size: {size_match.group(1).strip()}" if size_match else None

    gender_match = re.search(r"Gender:\s*([A-Za-z]+)", text)
    gender = f"Gender: {gender_match.group(1).strip()}" if gender_match else None

    return {
        "Title": title,
        "Price": price,
        "Rating": rating,
        "Colors": colors,
        "Size": size,
        "Gender": gender,
    }


@checked
def fetch_page_content(session, url):
    """Mengambil konten HTML dari URL dengan user-agent dan retry."""
    try:
        response = session.get(url, timeout=20)
        response.raise_for_status()
        return response.content
    except requests.exceptions.RequestException as e:
        print(f"Error: {url}: {e}")
        return None


@checked
def scrape_fashion_data(session, url):
    """Melakukan scraping untuk semua data produk dari satu halaman."""
    content = fetch_page_content(session, url)
    if not content:
        return []

    timestamp = datetime.now(timezone.utc).isoformat()
    soup = BeautifulSoup(content, "html.parser")
    data = []

    h3_tags = soup.find_all("h3")
    sections = []
    seen = set()

    for h3 in h3_tags:
        parent = h3
        while parent:
            parent = parent.parent
            if parent is None:
                break

            text = parent.get_text(" ", strip=True)
            if len(parent.find_all("h3")) == 1 and "Size:" in text and "Gender:" in text and "Rating:" in text:
                if id(parent) not in seen:
                    sections.append(parent)
                    seen.add(id(parent))
                break

    for section in sections:
        fashion_data = extract_product_data(section)
        fashion_data["timestamp"] = timestamp
        data.append(fashion_data)

    return data


@checked
def scrape_all_fashion_data(start_page=1, end_page=50, delay=2):
    """Melakukan scraping untuk seluruh halaman website."""
    all_data = []
    if not 1 <= start_page <= end_page <= 50 or delay < 0:
        raise ValueError("Halaman atau jeda tidak valid")
    with create_session() as session:
        for page in range(start_page, end_page + 1):
            url = "https://fashion-studio.dicoding.dev/"
            if page > 1:
                url += f"page{page}"
            rows = scrape_fashion_data(session, url)
            if len(rows) != 20:
                raise ValueError(f"Halaman {page}: {len(rows)}/20 produk")
            all_data.extend(rows)
            if page < end_page:
                time.sleep(delay)
    return all_data
