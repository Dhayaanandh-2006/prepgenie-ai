"""Used by the free option: find pages with ddgs and read them with trafilatura."""
import ipaddress
import socket
from urllib.parse import quote, urljoin, urlparse

import requests
import trafilatura
import urllib3
from ddgs import DDGS

# Pages from these sites are tried first.
TRUSTED = (
    ".edu", ".gov", ".ac.in", ".ac.uk", "wikipedia.org", "khanacademy.org", "britannica.com",
    "geeksforgeeks.org", "python.org", "mozilla.org", "libretexts.org", "openstax.org",
    "nptel.ac.in", "scikit-learn.org", "w3schools.com", "programiz.com", "byjus.com",
)
MAX_PAGE_BYTES = 2_000_000


def search(topic):
    """Return search results, trusted sites first, with only one page from each site."""
    results = DDGS().text(f"{topic} explained tutorial", max_results=20)
    results = sorted(results, key=lambda r: not _site(r["href"]).endswith(TRUSTED))
    seen, picked = set(), []
    for result in results:
        site = _site(result["href"])
        if site and site not in seen:
            seen.add(site)
            picked.append({"title": result["title"], "url": result["href"]})
    return picked


def search_wikipedia(topic):
    """The 3 best Wikipedia articles. Used by the "web" option."""
    reply = requests.get("https://en.wikipedia.org/w/api.php", timeout=10,
                         headers={"User-Agent": "Mozilla/5.0 (study helper)"},
                         params={"action": "query", "list": "search", "srsearch": topic,
                                 "srlimit": 3, "format": "json"})
    reply.raise_for_status()
    return [wikipedia_page(r["title"]) for r in reply.json()["query"]["search"]]


def wikipedia_page(title):
    return {"title": title + " - Wikipedia", "url": "https://en.wikipedia.org/wiki/" + quote(title.replace(" ", "_"))}


def read_page(url):
    """Download a page and return only its main text ('' if it cannot be read)."""
    try:
        for _ in range(4):                       # follow at most 3 redirects
            if not is_public_url(url):
                return ""
            with requests.get(url, timeout=10, stream=True, allow_redirects=False,
                              headers={"User-Agent": "Mozilla/5.0 (study helper)"}) as reply:
                if reply.is_redirect:
                    url = urljoin(url, reply.headers["Location"])
                    continue
                if not reply.ok or "html" not in reply.headers.get("Content-Type", ""):
                    return ""
                html = reply.raw.read(MAX_PAGE_BYTES, decode_content=True)
                return trafilatura.extract(html) or ""
    except (requests.RequestException, urllib3.exceptions.HTTPError, OSError, ValueError):
        pass                                     # one bad page should not stop the research
    return ""


def is_public_url(url):
    """Block links to your own computer or home network (an 'SSRF' attack)."""
    parts = urlparse(url)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        return False
    try:
        addresses = socket.getaddrinfo(parts.hostname, None)
    except (OSError, UnicodeError):
        return False
    return all(ipaddress.ip_address(a[4][0].split("%")[0]).is_global for a in addresses)


def _site(url):
    return (urlparse(url).hostname or "").removeprefix("www.")
