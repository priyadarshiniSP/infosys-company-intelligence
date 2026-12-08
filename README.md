# Infosys Company Intelligence Platform

A professional company research site built with Streamlit. It combines a source reviewed Infosys snapshot with a polite Requests/BeautifulSoup collection workflow, data validation, interactive visualizations, searchable records and CSV/JSON exports.

## Run the website

Open PowerShell in this project folder and run the existing environment (no new virtual environment is needed):

```powershell
.\run_dashboard.bat
```

Then open `http://localhost:8502` if a browser tab does not open automatically. Keep the terminal window running while you use the site. Stop it with `Ctrl+C`.

To start directly (using the Python environment configured on your computer):

```powershell
python -m streamlit run app.py --server.port 8502
```

## What the website includes

- **Overview:** company profile, industry, services, reported company footprint, source register and data freshness note.
- **People:** searchable board and executive committee, plus the seven founders in a separate tab.
- **Global network:** sample of named office cities, selected subsidiaries and alliance partners, plus major shareholders from the FY2025–26 report.
- **Analytics:** interactive leadership role and designation counts, office-location sample, and business offering categories based on included records.
- **Data workflow:** collection log, validation checks, searchable datasets, CSV/JSON downloads and a short AI/methodology note.

## Data collection and limits

Press **Refresh public sources** in the sidebar to run the small official-page collector. It checks `robots.txt`, sends a descriptive user agent, and does not bypass access restrictions. The Infosys pages tested returned HTTP 403 to the Requests client. When that happens, the pipeline reports the error and retains the last reviewed dataset; the interface distinguishes these cached rows from records obtained during the latest run.

The local reference snapshot is linked to official Infosys sources. The locations dataset contains a small sample from the Infosys Annual Report 2025–26 directory, not every office. The network dataset contains selected examples, not a complete subsidiary or alliance register. The company-reported total of 290 locations in 59 countries is dated 31 March 2026 and is displayed separately. See [methodology](docs/methodology.md) for collection and interpretation details.

AI-assisted field extraction is optional. It requires the optional `openai` package and an `OPENAI_API_KEY` supplied through the environment or Streamlit Secrets. The default pipeline works without a key. AI output is source bounded and reviewed; the source page, not the model, remains the evidence. Claude and Codex were used as development assistants.

## Assessment deliverables

- **Live website:** pending Streamlit Community Cloud deployment.
- **GitHub repository:** [Infosys Company Intelligence](https://github.com/priyadarshiniSP/infosys-company-intelligence) (private repository; access must be granted to reviewers or changed to public before submission).
- **Structured data:** `data/processed/` contains company, leadership, founders, locations, relationships, shareholders and pipeline status files. Download CSV/JSON from **Data workflow**.
- **Automation explanation:** see [methodology](docs/methodology.md).
- **AI and tools explanation:** see [methodology](docs/methodology.md) and [interview preparation](docs/interview_preparation.md).
- **Screenshots:** save overview, leadership, footprint and analytics screenshots under `screenshots/` before submission.
- **Challenges:** see [challenges](docs/challenges.md).

### Publish with Streamlit Community Cloud

1. Connect the GitHub repository `priyadarshiniSP/infosys-company-intelligence` in Streamlit Community Cloud.
2. Create an app from the repository and select `app.py` on branch `main`.
3. Deploy and open the provided URL to confirm the site is reachable.
4. Add any API secrets only in the Cloud app's Secrets settings. The app can run without AI credentials.
5. Add the final repository and live site URLs above and capture the required screenshots.

The repository is private at present. Before sharing the project with assessors, either grant their GitHub accounts access or make the repository public. Add the final live app URL here after deployment.

## Project layout

```text
app.py                  Streamlit pages and visualizations
scraper/                robots-aware Requests collection and HTML parsing
processing/             text cleaning, AI-assisted extraction, validation
utils/                  local data loading and refresh pipeline
data/raw/               last machine-extracted source records
data/processed/         dashboard datasets and dated reference snapshot
docs/                   methodology, challenges and interview notes
screenshots/            assessment screenshot directory
```

This is an educational research project and is not an Infosys product or official company publication.
