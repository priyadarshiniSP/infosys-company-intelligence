# Challenges and solutions

| Challenge | Handling |
|---|---|
| Public pages change their layout | Keep selectors localized in the scraper modules and show source links and collection status. |
| Network, robots, or server errors | Check `robots.txt`, use a timeout, report per-source failures, and preserve previously saved processed data. |
| Names or roles may appear on multiple pages | Deduplicate normalized name/designation pairs while retaining provenance. |
| AI can make unsupported claims | Rule-based extraction is the default; the optional AI prompt requires explicit source evidence and failures fall back locally. |
| A city sample could be mistaken for all 290 locations | Label office rows as a sample and show the company-reported total with its as-of date separately. |
| Scraper access is blocked | Keep the reviewed source-linked snapshots, report the HTTP 403, and do not bypass publisher access controls. |
| The existing environment is outside the open workspace | Invoke its Python executable directly; do not create or move a virtual environment. |

During an assessment, explain that missing coverage is a known limitation and describe which official source and extraction rule you would add next.
