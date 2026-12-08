import unittest
from unittest.mock import patch

from app import (
    app,
    detect_technologies,
    discover_company_website,
    extract_report,
    normalize_website_url,
)


class ResearchHelpersTests(unittest.TestCase):
    def test_normalize_adds_https_and_rejects_credentials(self):
        self.assertEqual(normalize_website_url("example.com"), "https://example.com/")
        with self.assertRaises(ValueError):
            normalize_website_url("https://user:pass@example.com")

    def test_extracts_homepage_report_fields(self):
        html = """
        <html>
          <head>
            <title>Example Company</title>
            <meta name="description" content="A Gujarat technology company">
          </head>
          <body>
            <a href="https://www.linkedin.com/company/example/">LinkedIn</a>
            <a href="/careers">Careers</a>
            <script src="/assets/react.production.min.js"></script>
            <script src="https://www.googletagmanager.com/gtag/js"></script>
          </body>
        </html>
        """
        report = extract_report(
            "Example",
            "https://example.com/",
            html,
            {"Server": "nginx"},
        )

        self.assertEqual(report["title"], "Example Company")
        self.assertEqual(report["description"], "A Gujarat technology company")
        self.assertEqual(report["linkedin"], "https://www.linkedin.com/company/example/")
        self.assertEqual(report["career_page"], "https://example.com/careers")
        self.assertEqual(
            report["technologies"],
            ["Google Analytics", "Nginx", "React"],
        )

    def test_unknown_technologies_are_not_guessed(self):
        self.assertEqual(detect_technologies("<html></html>", {}), [])

    def test_local_addresses_are_rejected_before_fetching(self):
        client = app.test_client()
        response = client.post(
            "/",
            data={"company": "Example", "website": "http://127.0.0.1"},
        )

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Only publicly reachable websites", response.data)

    def test_company_search_requires_api_key(self):
        with patch("app.os.environ.get", return_value=None):
            with self.assertRaisesRegex(ValueError, "Serper API key"):
                discover_company_website("Infosys")

    def test_company_name_can_be_submitted_without_a_website(self):
        client = app.test_client()
        with patch("app.discover_company_website", side_effect=ValueError("Search not configured.")):
            response = client.post("/", data={"company": "Infosys"})

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Search not configured.", response.data)

    def test_company_search_skips_social_sites_and_returns_company_domain(self):
        response = unittest.mock.Mock()
        response.json.return_value = {
            "organic": [
                {"link": "https://www.linkedin.com/company/example/"},
                {"link": "https://www.example.com/about-us"},
            ]
        }
        with patch("app.os.environ.get", return_value="test-key"):
            with patch("app.requests.post", return_value=response) as search:
                website = discover_company_website("Example")

        self.assertEqual(website, "https://www.example.com/")
        self.assertEqual(
            search.call_args.kwargs["headers"]["X-API-KEY"],
            "test-key",
        )
        self.assertEqual(
            search.call_args.kwargs["json"],
            {"q": "Example official website"},
        )

    def test_company_report_renders_with_the_updated_layout(self):
        html = """
        <html>
          <head><title>Example Tech</title></head>
          <body><script src="/assets/react.production.min.js"></script></body>
        </html>
        """
        client = app.test_client()
        with patch("app.discover_company_website", return_value="https://example.com/"):
            with patch("app.fetch_homepage", return_value=(html, {"Server": "nginx"})):
                with patch("app.get_domain_registration_year", return_value=1992):
                    response = client.post("/", data={"company": "Example"})

        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Example Tech", response.data)
        self.assertIn(b"Research complete", response.data)
        self.assertIn(b"React", response.data)
        self.assertIn(b"Domain", response.data)


if __name__ == "__main__":
    unittest.main()
