import os
import unittest
from unittest.mock import patch

from backend.services.url_extractor import is_allowed_url, extract_text_from_url


class URLPolicyTests(unittest.TestCase):
    @patch.dict(os.environ, {"ARTICLE_ALLOWED_HOSTS": "news.example"})
    def test_allowed_https(self):
        self.assertTrue(is_allowed_url("https://news.example/article"))

    @patch.dict(os.environ, {"ARTICLE_ALLOWED_HOSTS": "news.example"})
    def test_rejected_urls(self):
        for url in ("http://news.example/", "https://127.0.0.1/",
                    "https://news.example.evil.example/", "https://news.example:8443/",
                    "https://user@news.example/", "file:///etc/passwd"):
            with self.subTest(url=url):
                self.assertFalse(is_allowed_url(url))

    @patch.dict(os.environ, {"ARTICLE_ALLOWED_HOSTS": ""})
    @patch("backend.services.url_extractor.requests.Session")
    def test_disabled_by_default(self, session):
        self.assertEqual(extract_text_from_url("https://news.example/"), "")
        session.assert_not_called()

    @patch.dict(os.environ, {"ARTICLE_ALLOWED_HOSTS": "news.example"})
    @patch("backend.services.url_extractor.requests.Session")
    def test_redirect_rejected(self, session):
        client = session.return_value.__enter__.return_value
        response = client.get.return_value.__enter__.return_value
        response.status_code = 302
        self.assertEqual(extract_text_from_url("https://news.example/"), "")
        self.assertFalse(client.get.call_args.kwargs["allow_redirects"])


if __name__ == "__main__":
    unittest.main()
