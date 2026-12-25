"""Filing text.

www.sec.gov refuses automated requests that do not declare a contact, so documents come
from the Internet Archive's capture of the same SEC URL. The list of filings, their dates
and accession numbers come from data.sec.gov, which does accept our generic User-Agent.
"""
import re
import warnings

from bs4 import BeautifulSoup, XMLParsedAsHTMLWarning

from .config import RAW
from .http import get

warnings.filterwarnings("ignore", category=XMLParsedAsHTMLWarning)  # inline XBRL is HTML with extra tags

BLOCKS = ["p", "div", "tr", "li", "table", "br", "h1", "h2", "h3", "h4", "h5", "h6"]


def sec_url(cik: int, accession: str, document: str) -> str:
    return f"https://www.sec.gov/Archives/edgar/data/{int(cik)}/{accession.replace('-', '')}/{document}"


def html_to_text(html: str) -> str:
    """Visible text, one block element per line. Hidden inline-XBRL data is dropped."""
    soup = BeautifulSoup(html, "lxml")
    for tag in soup.find_all(["script", "style", "ix:header"]):
        tag.decompose()
    for tag in soup.find_all(BLOCKS):
        tag.append("\n")
    text = soup.get_text().replace("\xa0", " ")
    lines = (re.sub(r"[ \t]+", " ", line).strip() for line in text.splitlines())
    return "\n".join(line for line in lines if line)


def looks_like_10k(text: str) -> bool:
    head = text[:15000].lower()
    return len(text) > 50_000 and "10-k" in head and "annual report" in head


def is_major_us_listing(exchange: str) -> bool:
    return any(name in exchange.lower() for name in ("new york stock exchange", "nyse", "nasdaq"))


def cover_listing(html: str, known_ticker: str = "") -> tuple[str, str]:
    """(first trading symbol, NYSE or Nasdaq listing) tagged on the filing's own cover page.

    Read from the filing because SEC's current metadata shows today's listing, which would
    silently drop companies that merged or delisted after the event. Some companies tag several
    exchanges, so every tag is checked, not just the first. A few covers carry no tags at all;
    then we accept known_ticker only if the visible cover prints it right before the exchange.
    """
    soup = BeautifulSoup(html, "lxml")

    def tagged(name: str) -> list[str]:
        nodes = soup.find_all("ix:nonnumeric", attrs={"name": name})
        return [text for node in nodes if (text := re.sub(r"\s+", " ", node.get_text()).strip())]

    symbols = tagged("dei:TradingSymbol")
    exchanges = [e for e in tagged("dei:SecurityExchangeName") if is_major_us_listing(e)]
    if not symbols and known_ticker:
        cover = html_to_text(html)[:15000]
        printed = re.search(rf"{re.escape(known_ticker)}\s*((?:The )?(?:New York Stock Exchange|Nasdaq))", cover, re.I)
        return (known_ticker, printed[1]) if printed else ("", "")
    return symbols[0] if symbols else "", exchanges[0] if exchanges else ""


def cached_html(key: str) -> str:
    return (RAW / "filings" / f"{key}.htm").read_bytes().decode("utf-8", errors="replace")


def load_text(key: str, url: str, filing_date: str) -> tuple[str, str]:
    """Return (text, archive_url), downloading once and caching both HTML and text."""
    folder = RAW / "filings"
    folder.mkdir(parents=True, exist_ok=True)
    text_path, link_path = folder / f"{key}.txt", folder / f"{key}.url"
    if text_path.exists() and link_path.exists():
        source, link = link_path.read_text(encoding="utf-8").split("\n")[:2]
        if source == url:
            return text_path.read_text(encoding="utf-8"), link
    # The archive redirects to the capture nearest the requested moment.
    response = get(f"https://web.archive.org/web/{filing_date.replace('-', '')}id_/{url}", gap=12, timeout=180, backoff=60)
    stamp = re.search(r"/web/(\d{14})id_/", response.url)
    text = html_to_text(response.content.decode("utf-8", errors="replace"))
    same_document = response.url.endswith("/".join(url.split("/")[-3:]))  # cik/accession/file name
    if not stamp or not same_document or not looks_like_10k(text):
        raise RuntimeError(f"No usable archive capture for {url}")
    link = f"https://web.archive.org/web/{stamp[1]}/{url}"
    (folder / f"{key}.htm").write_bytes(response.content)
    text_path.write_text(text, encoding="utf-8")
    link_path.write_text(f"{url}\n{link}\n", encoding="utf-8")
    return text, link
