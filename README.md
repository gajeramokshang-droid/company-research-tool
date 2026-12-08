# Gujarat IT Company Research

A beginner-friendly first version of a company research tool. It reads one
company's public homepage and reports its page title, description, visible
LinkedIn and careers links, a few technology signatures, the server header,
and (when available) the domain registration year from RDAP.

## Run it

1. Install Python 3.10 or later.
2. Create a Serper API key from the [Serper API dashboard](https://serper.dev/api-keys).
   Check your account's current plan and available credits before using the API.
3. In the project folder, copy `.env.example` to `.env`:

   ```powershell
   Copy-Item .env.example .env
   ```

   Open `.env`, replace the placeholder with your new key, and save it. Keep
   `.env` private; it is excluded from Git.
4. In a terminal opened in this project folder, run:

   ```powershell
   py -m venv .venv
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   .\.venv\Scripts\python.exe app.py
   ```

5. Open `http://127.0.0.1:5000`, enter a company name such as `Infosys`, and
   leave the website field blank. You can still enter a website manually to
   skip the search API.

To run the offline helper tests, use `.\.venv\Scripts\python.exe -m unittest`.

## What this version does not do yet

- Company-name search uses Serper results to choose a likely website.
  Verify the selected website, especially for companies with similar names.
- It reads the homepage only. It does not scrape LinkedIn or crawl other pages.
- Technology checks are heuristic signatures, not proof of the complete tech
  stack. Some servers hide their server header.
- A domain's registration year is not necessarily the company's founding year.

Use public pages responsibly, review each website's terms and robots.txt, and
avoid collecting personal or login-protected data.
