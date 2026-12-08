# Interview preparation

## Explain the project in one minute

"This is a Streamlit company intelligence site for Infosys. It includes dated records for the company profile, seven founders, 23 leadership profiles, a sample of office cities, selected subsidiaries and alliance partners, and major shareholders. The refresh workflow checks `robots.txt`, requests public pages, parses fields with BeautifulSoup, cleans and deduplicates them, validates required fields and source links, then stores CSV and JSON. Infosys returned HTTP 403 to the Requests collector during the last refresh, so the app transparently shows the source-reviewed snapshot and logs the failed live requests. The tables and charts are based on those records, and the datasets can be downloaded. Claude and Codex assisted with development; optional runtime AI extraction is available when configured, while deterministic parsing is the default."

## Main files

- `app.py`: creates five main pages: overview, people, global network, analytics and data workflow. Founders and office/subsidiary tables are grouped in tabs.
- `scraper/http_client.py`: polite HTTP requests and robots policy check.
- `scraper/company_scraper.py`: parses the official About page.
- `scraper/leadership_scraper.py`: parses official board and executive directories.
- `processing/data_cleaner.py`: normalizes text and removes duplicate rows.
- `processing/ai_processor.py`: optional API-based extraction with a deterministic fallback.
- `processing/validator.py`: checks required fields, source URLs and duplicates.
- `utils/data_loader.py`: loads files and runs the full pipeline.
- `data/raw/`: machine-readable extracted source records.
- `data/processed/`: dashboard-ready profile and tables, including selected network entities.
- `docs/methodology.md`: detailed collection and validation approach.

## Libraries

- **Requests** downloads public HTML.
- **BeautifulSoup4** navigates HTML tags and attributes.
- **lxml** parses HTML efficiently.
- **Pandas** reads, filters and exports tabular records.
- **Plotly Express** builds the interactive role-count chart.
- **Streamlit** turns Python functions and data into the web interface.
- **JSON and CSV** provide portable structured and tabular storage.

## AI tools

Claude and Codex were used as coding assistants during project development. Runtime AI extraction is optional and was not required for the reviewed local snapshot; the collector defaults to deterministic parsing. Always distinguish AI-assisted coding from AI-generated company facts.

## Typical workflow

1. Activate or invoke the existing Python 3.12 environment.
2. Run `streamlit run app.py` from the project directory.
3. Select **Refresh public sources**. The client checks robots rules before requesting each source. If the source returns 403, it records the result and preserves the reviewed snapshot.
4. Review validation results and follow source links to confirm records.
5. Search and download datasets on **Data workflow**.

## Why no API key is required

The deterministic parser is the default. If a key is supplied through an environment variable or Streamlit secrets and the optional `openai` package is installed, AI extraction can be enabled separately. Never commit secrets or accept AI output without source validation.
