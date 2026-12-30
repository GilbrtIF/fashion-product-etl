from contextlib import nullcontext
import requests
from bs4 import BeautifulSoup

from utils.extract import (
    HEADERS,
    create_session,
    extract_product_data,
    fetch_page_content,
    scrape_fashion_data,
    scrape_all_fashion_data,
)


def test_create_session_has_user_agent():
    session = create_session()
    assert session.headers["User-Agent"] == HEADERS["User-Agent"]


def test_extract_product_data_valid():
    html = """
    <div class="card">
        <h3>T-shirt 2</h3>
        <p>$102.15</p>
        <p>Rating: 3.9 / 5</p>
        <p>3 Colors</p>
        <p>Size: M</p>
        <p>Gender: Women</p>
    </div>
    """
    soup = BeautifulSoup(html, "html.parser")
    section = soup.find("div")

    result = extract_product_data(section)

    assert result["Title"] == "T-shirt 2"
    assert result["Price"] == "$102.15"
    assert result["Rating"] == "3.9 / 5"
    assert result["Colors"] == "3 Colors"
    assert result["Size"] == "Size: M"
    assert result["Gender"] == "Gender: Women"


def test_extract_product_data_handles_invalid_values():
    html = """
    <div class="card">
        <h3>Unknown Product</h3>
        <p>Price Unavailable</p>
        <p>Rating: Not Rated</p>
        <p>5 Colors</p>
        <p>Size: L</p>
        <p>Gender: Men</p>
    </div>
    """
    soup = BeautifulSoup(html, "html.parser")
    section = soup.find("div")

    result = extract_product_data(section)

    assert result["Title"] == "Unknown Product"
    assert result["Price"] == "Price Unavailable"
    assert result["Rating"] == "Not Rated"
    assert result["Colors"] == "5 Colors"
    assert result["Size"] == "Size: L"
    assert result["Gender"] == "Gender: Men"


class DummyResponseSuccess:
    def __init__(self, content):
        self.content = content

    def raise_for_status(self):
        return None


class DummySessionSuccess:
    def get(self, url, timeout=20):
        return DummyResponseSuccess(b"<html></html>")


class DummySessionFail:
    def get(self, url, timeout=20):
        raise requests.exceptions.RequestException("Connection error")


def test_fetch_page_content_success():
    session = DummySessionSuccess()
    content = fetch_page_content(session, "https://dummy-url.com")
    assert content == b"<html></html>"


def test_fetch_page_content_failure():
    session = DummySessionFail()
    content = fetch_page_content(session, "https://dummy-url.com")
    assert content is None


def test_scrape_fashion_data_parses_multiple_products(monkeypatch):
    sample_html = """
    <html>
      <body>
        <div class="card">
          <div>
            <h3>T-shirt 2</h3>
            <p>$102.15</p>
            <p>Rating: 3.9 / 5</p>
            <p>3 Colors</p>
            <p>Size: M</p>
            <p>Gender: Women</p>
          </div>
        </div>

        <div class="card">
          <div>
            <h3>Jacket 10</h3>
            <p>$200.00</p>
            <p>Rating: 4.8 / 5</p>
            <p>4 Colors</p>
            <p>Size: L</p>
            <p>Gender: Men</p>
          </div>
        </div>
      </body>
    </html>
    """

    from utils import extract

    def mock_fetch_page_content(session, url):
        return sample_html.encode("utf-8")

    monkeypatch.setattr(extract, "fetch_page_content", mock_fetch_page_content)

    session = create_session()
    result = scrape_fashion_data(session, "https://dummy-url.com")

    assert len(result) == 2
    assert result[0]["Title"] == "T-shirt 2"
    assert result[1]["Title"] == "Jacket 10"


def test_scrape_fashion_data_returns_empty_when_no_content(monkeypatch):
    from utils import extract

    def mock_fetch_page_content(session, url):
        return None

    monkeypatch.setattr(extract, "fetch_page_content", mock_fetch_page_content)

    session = create_session()
    result = scrape_fashion_data(session, "https://dummy-url.com")

    assert result == []


def test_scrape_all_fashion_data_builds_urls_and_aggregates(monkeypatch):
    from utils import extract

    called_urls = []

    def mock_create_session():
        return nullcontext("dummy-session")

    def mock_scrape_fashion_data(session, url):
        called_urls.append(url)
        return [
            {
                "Title": "Sample Product",
                "Price": "$10.00",
                "Rating": "4.0 / 5",
                "Colors": "2 Colors",
                "Size": "Size: M",
                "Gender": "Gender: Men",
            }
        ] * 20

    def mock_sleep(_):
        return None

    monkeypatch.setattr(extract, "create_session", mock_create_session)
    monkeypatch.setattr(extract, "scrape_fashion_data", mock_scrape_fashion_data)
    monkeypatch.setattr(extract.time, "sleep", mock_sleep)

    result = scrape_all_fashion_data(start_page=1, end_page=3, delay=0)

    assert len(result) == 60
    assert called_urls == [
        "https://fashion-studio.dicoding.dev/",
        "https://fashion-studio.dicoding.dev/page2",
        "https://fashion-studio.dicoding.dev/page3",
    ]