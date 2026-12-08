# Company Research Tool

<div align="center">

**Discover a company's public web footprint from a single search.**

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-3.x-000000?logo=flask&logoColor=white)](https://flask.palletsprojects.com/)

A lightweight Flask application that identifies a company website and summarizes
public homepage information, visible career links, technology signals, server
details, and domain registration data.

</div>

## Features

- Search for an official company website with Serper
- Extract the page title and meta description
- Find public LinkedIn and careers links
- Detect common technology signatures such as React, WordPress, Shopify, Nginx, and Google Analytics
- Display the server header when publicly available
- Retrieve the domain registration year through RDAP
- Block private, loopback, and otherwise non-public hosts
- Respect `robots.txt` before reading a homepage

## Tech Stack

| Layer | Technology |
| --- | --- |
| Backend | Python, Flask |
| HTTP | Requests |
| HTML parsing | Beautiful Soup |
| Configuration | python-dotenv |
| Search | Serper API |
| Domain data | Public RDAP |

## Getting Started

### Prerequisites

- Python 3.10 or later
- A [Serper API key](https://serper.dev/api-keys)

### Installation

```powershell
git clone https://github.com/gajeramokshang-droid/company-research-tool.git
cd company-research-tool

py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` and replace the placeholder:

```env
SERPER_API_KEY=your-serper-api-key
```

### Run the Application

```powershell
.\.venv\Scripts\python.exe app.py
```

Visit [http://127.0.0.1:5000](http://127.0.0.1:5000).

Enter a company name such as `Infosys` and leave the website field empty to use
Serper, or enter a website directly to skip company-name search.

## Run Tests

```powershell
.\.venv\Scripts\python.exe -m unittest
```

## How It Works

1. Finds a likely official website from public search results.
2. Checks that the host is publicly reachable.
3. Reviews `robots.txt` and reads the homepage safely.
4. Extracts metadata and visible links.
5. Matches known technology signatures.
6. Queries RDAP for the domain registration year.

## Known Limitations

- Company-name search is heuristic; verify websites with similar names.
- The tool reads only the homepage and does not crawl LinkedIn or careers pages.
- Technology detection uses signatures and does not guarantee the complete stack.
- Some websites hide server headers or registration data.
- A domain registration year is not necessarily the company's founding year.

## Responsible Use

Use public pages responsibly, review each website's terms and `robots.txt`, and
avoid collecting personal or login-protected data.
