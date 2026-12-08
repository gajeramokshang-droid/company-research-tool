import ipaddress
import os
import socket
from datetime import datetime
from pathlib import Path
from urllib.parse import urljoin, urlsplit, urlunsplit
from urllib.robotparser import RobotFileParser #
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from flask import Flask, render_template, request


load_dotenv(Path(__file__).with_name(".env"))
app = Flask(__name__)
USER_AGENT = "GujaratTechResearch/1.0 (public homepage research)"
MAX_PAGE_BYTES = 2_000_000
REDIRECT_CODES = {301, 302, 303, 307, 308}
SERPER_SEARCH_URL = "https://google.serper.dev/search"
NON_COMPANY_RESULT_DOMAINS = {
    "facebook.com",
    "instagram.com",
    "linkedin.com",
    "twitter.com",
    "wikipedia.org",
    "x.com",
    "youtube.com",
}


def discover_company_website(company):
    api_key = os.environ.get("SERPER_API_KEY")
    if not api_key:
        raise ValueError(
            "Company-name search needs a Serper API key. Set "
            "SERPER_API_KEY, or enter a website manually."
        )

    response = requests.post(
        SERPER_SEARCH_URL,
        json={"q": company + " official website"},
        headers={"X-API-KEY": api_key},
        timeout=(4, 10),
    )
    if response.status_code in {401, 403}:
        raise ValueError("Serper rejected the API key. Check that it is valid.")
    if response.status_code == 429:
        raise ValueError("Serper request limit reached. Check your account or try again later.")
    response.raise_for_status()
    try:
        results = response.json().get("organic", [])
    except (AttributeError, ValueError) as error:
        raise ValueError("Serper returned an invalid response.") from error
    if not isinstance(results, list):
        raise ValueError("Serper returned an invalid response.")

    for result in results:
        if not isinstance(result, dict):
            continue
        result_url = result.get("link")
        if not isinstance(result_url, str):
            continue
        parts = urlsplit(result_url)
        hostname = (parts.hostname or "").lower()
        if (
            parts.scheme not in {"http", "https"}
            or not hostname
            or any(
                hostname == domain or hostname.endswith("." + domain)
                for domain in NON_COMPANY_RESULT_DOMAINS
            )
        ):
            continue

        website = urlunsplit((parts.scheme, parts.netloc, "/", "", ""))
        return normalize_website_url(website)

    raise ValueError(
        "No suitable company website was found. Try a more specific company "
        "name or enter its website manually."
    )


def normalize_website_url(value):
    value = value.strip()
    if not value:
        raise ValueError("Enter the company's website.")
    if "://" not in value:
        value = "https://" + value

    parts = urlsplit(value)
    if parts.scheme not in {"http", "https"} or not parts.hostname:
        raise ValueError("Enter a valid http:// or https:// website address.")
    if parts.username or parts.password:
        raise ValueError("Website addresses cannot include a username or password.")
    if parts.port and parts.port not in {80, 443}:
        raise ValueError("For this first version, use a standard website port.")

    path = parts.path or "/"
    return urlunsplit((parts.scheme, parts.netloc, path, parts.query, ""))


def _check_public_host(hostname):
    try:
        addresses = [ipaddress.ip_address(hostname)]
    except ValueError:
        try:
            addresses = [
                ipaddress.ip_address(item[4][0])
                for item in socket.getaddrinfo(hostname, None, type=socket.SOCK_STREAM)
            ]
        except socket.gaierror as error:
            raise ValueError("The website host could not be resolved.") from error

    if not addresses or any(not address.is_global for address in addresses):
        raise ValueError("Only publicly reachable websites can be researched.")


def _get_response(session, url):
    current_url = url
    for _ in range(6):
        parts = urlsplit(current_url)
        _check_public_host(parts.hostname)
        response = session.get(
            current_url,
            allow_redirects=False,
            stream=True,
            timeout=(4, 10),
            headers={"User-Agent": USER_AGENT},
        )
        if response.status_code in REDIRECT_CODES:
            location = response.headers.get("Location")
            response.close()
            if not location:
                raise ValueError("The website returned an invalid redirect.")
            current_url = normalize_website_url(urljoin(current_url, location))
            continue
        return response
    raise ValueError("The website redirected too many times.")


def _read_limited_body(response):
    chunks = []
    size = 0
    for chunk in response.iter_content(chunk_size=16_384):
        size += len(chunk)
        if size > MAX_PAGE_BYTES:
            raise ValueError("The homepage is too large for this first version to inspect.")
        chunks.append(chunk)
    return b"".join(chunks)


def fetch_homepage(url):
    session = requests.Session()
    session.trust_env = False
    try:
        robots_url = urljoin(url, "/robots.txt")
        with _get_response(session, robots_url) as response:
            if response.status_code in {401, 403}:
                raise ValueError("The website does not allow this tool to read its robots.txt.")
            if response.status_code >= 500:
                raise ValueError("The website's robots.txt could not be checked safely.")
            if response.status_code == 200:
                parser = RobotFileParser()
                parser.set_url(robots_url)
                parser.parse(_read_limited_body(response).decode("utf-8", errors="replace").splitlines())
                if not parser.can_fetch(USER_AGENT, url):
                    raise ValueError("The website's robots.txt disallows homepage research.")

        with _get_response(session, url) as response:
            response.raise_for_status()
            content_type = response.headers.get("Content-Type", "").lower()
            if "text/html" not in content_type:
                raise ValueError("The supplied website did not return an HTML page.")
            html = _read_limited_body(response)
            return html.decode(response.encoding or "utf-8", errors="replace"), response.headers
    finally:
        session.close()


def detect_technologies(html, headers):
    technologies = set()
    soup = BeautifulSoup(html, "html.parser")
    page_text = html.lower()
    script_urls = " ".join(
        script.get("src", "").lower() for script in soup.find_all("script")
    )
    combined = page_text + " " + script_urls

    if any(token in combined for token in ("react-dom", "react.production", "data-reactroot")):
        technologies.add("React")
    if any(token in combined for token in ("google-analytics.com", "gtag(", "googletagmanager.com")):
        technologies.add("Google Analytics")
    if "wp-content/" in combined or "wp-includes/" in combined:
        technologies.add("WordPress")
    if "shopify" in combined:
        technologies.add("Shopify")
    if "nginx" in headers.get("Server", "").lower():
        technologies.add("Nginx")
    return sorted(technologies)


def extract_report(company, website, html, headers):
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(" ", strip=True) if soup.title else "Not found on homepage"
    description_tag = soup.find("meta", attrs={"name": "description"})
    description = (
        description_tag.get("content", "").strip()
        if description_tag
        else "Not found on homepage"
    )

    linkedin = "Not found on homepage"
    career_page = "Not found on homepage"
    for anchor in soup.find_all("a", href=True):
        href = urljoin(website, anchor["href"])
        parsed_href = urlsplit(href)
        label = anchor.get_text(" ", strip=True).lower()
        if linkedin == "Not found on homepage" and "linkedin.com/company/" in parsed_href.netloc.lower() + parsed_href.path.lower():
            linkedin = href
        if career_page == "Not found on homepage" and any(
            word in (parsed_href.path + " " + label).lower()
            for word in ("career", "jobs", "join us")
        ):
            career_page = href

    server = headers.get("Server", "Not disclosed")
    return {
        "company": company.strip(),
        "website": website,
        "title": title or "Not found on homepage",
        "description": description or "Not found on homepage",
        "linkedin": linkedin,
        "career_page": career_page,
        "technologies": detect_technologies(html, headers),
        "server": server,
    }


def get_domain_registration_year(domain):
    response = requests.get(
        "https://rdap.org/domain/" + domain,
        timeout=(4, 10),
        headers={"User-Agent": USER_AGENT, "Accept": "application/rdap+json"},
    )
    response.raise_for_status()
    data = response.json()
    for event in data.get("events", []):
        if event.get("eventAction", "").lower() in {"registration", "registered"}:
            date_value = event.get("eventDate", "")
            try:
                return datetime.fromisoformat(date_value.replace("Z", "+00:00")).year
            except ValueError:
                continue
    raise ValueError("The domain registry did not provide a registration date.")


@app.route("/", methods=["GET", "POST"])
def index():
    report = None
    error = None
    if request.method == "POST":
        company = request.form.get("company", "").strip()
        try:
            if not company:
                raise ValueError("Enter a company name.")
            website_input = request.form.get("website", "").strip()
            website = (
                normalize_website_url(website_input)
                if website_input
                else discover_company_website(company)
            )
            html, headers = fetch_homepage(website)
            report = extract_report(company, website, html, headers)

            domain = urlsplit(website).hostname
            try:
                report["domain_year"] = get_domain_registration_year(domain)
                report["domain_note"] = "Registration year from public RDAP data."
            except (requests.RequestException, ValueError):
                report["domain_year"] = None
                report["domain_note"] = "Registration year was not available from RDAP."
        except (ValueError, requests.RequestException) as exception:
            error = str(exception) or "The website could not be researched."

    return render_template("index.jinja2", report=report, error=error)


if __name__ == "__main__":
    app.run()

