import os
from urllib.parse import urlsplit

import requests
from bs4 import BeautifulSoup

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

MAX_RESPONSE_BYTES = 2 * 1024 * 1024

def is_allowed_url(url):
    """Only permit explicitly trusted HTTPS news hosts."""
    try:
        parsed = urlsplit(url)
        hosts = {host.strip().lower() for host in os.getenv("ARTICLE_ALLOWED_HOSTS", "").split(",") if host.strip()}
        return (
            parsed.scheme == "https"
            and parsed.hostname in hosts
            and parsed.username is None
            and parsed.password is None
            and parsed.port in (None, 443)
        )
    except ValueError:
        return False

def extract_text_from_url(url):
    """
    Extracts the main article text from a given URL.
    Prioritizes <article> tags and falls back to <p> tags.
    """
    try:
        if not is_allowed_url(url):
            return ""
        with requests.Session() as session:
            session.trust_env = False
            with session.get(url, timeout=(5, 10), headers=HEADERS, stream=True, allow_redirects=False) as res:
                if res.status_code != 200:
                    return ""
                content_type = res.headers.get("Content-Type", "").split(";")[0].strip().lower()
                if content_type not in {"text/html", "application/xhtml+xml"}:
                    return ""
                body = bytearray()
                for chunk in res.iter_content(chunk_size=8192):
                    body.extend(chunk)
                    if len(body) > MAX_RESPONSE_BYTES:
                        return ""
        soup = BeautifulSoup(bytes(body), 'html.parser')

        # Remove script, style, nav, footer, header noise
        for tag in soup.find_all(['script', 'style', 'nav', 'footer', 'header', 'aside']):
            tag.decompose()

        # Strategy 1: Try <article> tag first (most news sites use this)
        article = soup.find('article')
        if article:
            paragraphs = article.find_all('p')
            text = " ".join(p.get_text() for p in paragraphs)
            if text.strip():
                return text.strip()

        # Strategy 2: Look for common news content containers
        for selector in ['.article-body', '.story-body', '.entry-content', '.post-content', '[itemprop="articleBody"]']:
            container = soup.select_one(selector)
            if container:
                paragraphs = container.find_all('p')
                text = " ".join(p.get_text() for p in paragraphs)
                if text.strip():
                    return text.strip()

        # Strategy 3: Fall back to all <p> tags but filter short ones (likely nav/footer text)
        paragraphs = soup.find_all('p')
        # Only keep paragraphs with meaningful length (>40 chars)
        meaningful = [p.get_text() for p in paragraphs if len(p.get_text().strip()) > 40]
        text = " ".join(meaningful)
        
        return text.strip()
    except Exception as e:
        print("Article extraction failed")
        return ""
