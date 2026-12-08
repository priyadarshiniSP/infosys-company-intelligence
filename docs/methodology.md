# Methodology

## Scope and source selection

This research covers the company profile, business offerings, founders, leadership, a sample of office locations, selected subsidiaries and strategic alliance partners, and major shareholders. `data/processed/references.json` lists the official Infosys sources and the fact areas they support. The location sample comes from the Infosys Annual Report 2025–26 global locations directory. The report states that Infosys operated across 290 locations in 59 countries as of 31 March 2026. Its shareholder table lists non-promoter, non-ADR holders above 1% as of 31 March 2026. These are dated snapshots, not live feeds.

The scraper checks the publisher's `robots.txt` before each page request, identifies itself with a descriptive user-agent, uses a 20-second timeout, and makes a small fixed number of requests. It does not use login-only content, bypass blocks, or crawl recursively. The included starting dataset is a dated, source-reviewed reference snapshot. Automated Requests calls currently receive HTTP 403; refresh reports this and preserves the reviewed snapshot. Saved rows are not described as fresh extraction. The alliance and selected subsidiary rows are source-linked reference records; they are not currently collected by the automated scraper.

## Collection and extraction

`scraper/http_client.py` checks robots rules and downloads HTML with Requests. BeautifulSoup with the lxml parser extracts visible text, accessible image alt text, headings, nearby designations, and profile links. The company collector selects the company overview paragraph and parses the registered address from the shareholder FAQ page. Each extracted row stores its source URL and UTC collection timestamp.

## Cleaning and validation

Whitespace and Unicode are normalized in `processing/data_cleaner.py`; duplicate leadership entries are removed by normalized name and designation. `processing/validator.py` checks required company fields, leadership names, provenance, and duplicates. Validation reports are saved with pipeline status. A source record is retained so users can revisit the original page.

## AI-assisted processing

The dashboard uses deterministic parsing by default. `processing/ai_processor.py` can call the OpenAI Responses API only when `OPENAI_API_KEY` is configured and the optional `openai` package is installed. Its prompt restricts extraction to explicit facts from supplied text; returned values still require source validation. Any API error falls back to deterministic extraction. Do not treat generated summaries as independent evidence.

## Storage choices

CSV is convenient for Pandas, spreadsheets, filtering, and downloads. JSON preserves nested fields such as service lists and pipeline logs. `data/raw/` stores records from machine extraction attempts; `data/processed/` stores the dashboard-ready company profile, leadership, founders, sample locations, selected network entities, shareholders and status files. The reference snapshots are structured data too, but are separately dated and provenance linked.

## Dashboard

Streamlit provides overview, people, global network, analytics, and data workflow pages. Search, role filters, linked biographies, source tables, downloads, refresh and status reporting are available in the interface. Plotly summarizes grouped leadership functions and named service categories; geographic charts count only sample office rows. The company-reported global total is labeled by date and is not calculated from the sample.

## Known limitations

Public HTML changes over time, so selectors can need maintenance. Infosys returned HTTP 403 to the Requests collector during the last refresh, so the site starts with dated snapshots. A successful later request should be reviewed against linked official pages. The office list is an illustrative sample, not a complete 290-row directory, and the selected network entities are not a complete corporate structure. AI is optional and source-bounded; deterministic parsing is the default.
