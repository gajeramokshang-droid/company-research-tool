<div align="center">

# 🔎 Company Research Tool

### Turn a company name into a compact public web profile

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Flask](https://img.shields.io/badge/Flask-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com/)
[![Serper](https://img.shields.io/badge/Search-Serper-4285F4?style=for-the-badge&logo=google&logoColor=white)](https://serper.dev/)
[![BeautifulSoup](https://img.shields.io/badge/HTML-BeautifulSoup-43A047?style=for-the-badge)](https://www.crummy.com/software/BeautifulSoup/)

<img src="https://placehold.co/1100x360/17243b/ffffff/png?text=Company+Research+Tool&font=montserrat" alt="Company Research Tool banner" width="100%">

<br>

**A lightweight Flask app for responsible company website research**

</div>

---

## ✨ What You Can Discover

<table>
  <tr>
    <td align="center" width="25%">
      🔍<br><strong>Website Search</strong><br>
      <sub>Find an official company domain</sub>
    </td>
    <td align="center" width="25%">
      🧩<br><strong>Technology Signals</strong><br>
      <sub>Spot common frameworks and tools</sub>
    </td>
    <td align="center" width="25%">
      💼<br><strong>Career Links</strong><br>
      <sub>Locate visible jobs and LinkedIn pages</sub>
    </td>
    <td align="center" width="25%">
      🌐<br><strong>Domain Insights</strong><br>
      <sub>Check server and registration details</sub>
    </td>
  </tr>
</table>

---

## 🚀 Key Features

- Search for an official company website with Serper
- Extract the page title and meta description
- Find public LinkedIn and careers links
- Detect common technology signatures such as React, WordPress, Shopify, Nginx, and Google Analytics
- Display the server header when publicly available
- Retrieve the domain registration year through RDAP
- Block private, loopback, and otherwise non-public hosts
- Respect `robots.txt` before reading a homepage

---

## 🛠️ Tech Stack

| Layer | Technology |
| --- | --- |
| Backend | Python, Flask |
| HTTP | Requests |
| HTML parsing | Beautiful Soup |
| Configuration | python-dotenv |
| Search | Serper API |
| Domain data | Public RDAP |

---

## ⚡ Getting Started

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

---

## 🧪 Run Tests

```powershell
.\.venv\Scripts\python.exe -m unittest
```

---

## 🔄 How It Works

```text
Company Name  ──▶  Serper Search  ──▶  Public Host Check
                                                  │
                                                  ▼
                RDAP Registration  ◀──  Homepage Analysis
                                                  │
                                                  ▼
                              Title • Description • Links • Stack
```

---

## 🧭 Research Process

1. Finds a likely official website from public search results.
2. Checks that the host is publicly reachable.
3. Reviews `robots.txt` and reads the homepage safely.
4. Extracts metadata and visible links.
5. Matches known technology signatures.
6. Queries RDAP for the domain registration year.

---

## ⚠️ Known Limitations

- Company-name search is heuristic; verify websites with similar names.
- The tool reads only the homepage and does not crawl LinkedIn or careers pages.
- Technology detection uses signatures and does not guarantee the complete stack.
- Some websites hide server headers or registration data.
- A domain registration year is not necessarily the company's founding year.

---

## 🛡️ Responsible Use

Use public pages responsibly, review each website's terms and `robots.txt`, and
avoid collecting personal or login-protected data.
