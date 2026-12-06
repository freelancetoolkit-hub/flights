Pluggable price tracker for Mahmoud Shehata's domestic flight site.

Run from the repository root with Python 3.10+ (stdlib only):

- `python3 -m unittest -v test_adapters.py` validates source safety.
- `python3 validate.py` checks route schema and rendered UI hooks.
- `python3 render_site.py` regenerates index.html and request.html from templates.
- `python3 update_tracker.py fetch` asks enabled adapters for readings and merges returned data into routes.json.
- `python3 update_tracker.py render` renders the cards from routes.json.
- `python3 update_tracker.py build` fetches then renders.
- `python3 manage_routes.py add ...` adds/upserts a route; `cancel ...` removes an exact origin/destination/date/flight-number match.

`routes.json` at repository root is the single route-data file. A real request comes as a paste-ready WhatsApp block. A handler/parser converts the approved block to ISO airport/date/passenger fields and calls `manage_routes.py add`; a cancellation block calls `manage_routes.py cancel`. A Flyin link is only stored in `source_url`, never opened by the automated run. For a one-time user-requested read, the main agent can read the supplied page once and record a dated fare in the same route data. The page itself is static and shows only public route fields, including the fare's reading date, not source labels.

## Architecture

Every source implements `search(FareQuery) -> SourceResult` in `source_base.py`. A query carries origin, destination, date, party size and optional flight number. A fare result carries airline, flight number, departure/arrival times, price, currency, reading timestamp and source name. The `source_registry.py` runner isolates failures. Site rendering has no source-specific branches; private source provenance stays in routes.json. Today the Travelpayouts Data API adapter is the only automated adapter. It is a cached feed, not a live inventory guarantee, and it cannot match party sizes over one or invent arrival times. If it cannot answer, the last dated reading remains unchanged.

`NdcSource` is intentionally inactive. It makes no HTTP request. The scheduled runner injects any vault-approved NDC values into process memory as `NDC_AGENCY_CODE`, `NDC_USERNAME`, `NDC_PASSWORD`, and optional API fields; `source_ndc_credentials.py` reads them on demand. It does not write them to disk. Do not create credential files or store any secret in Git or in the public page. Merely adding credentials does not activate NDC. First obtain NDC's API docs, response schema, limits, and written permission for scheduled automated queries/display. When confirmed, implement the agreed endpoint in `source_ndc.py` only; keep the common interface unchanged. See `NDC_ADAPTER_REQUIREMENTS.md`.

## Scheduled publication

The daily 09:00 Africa/Cairo scheduled runner is the backend. It must inject permitted source credentials from the vault directly into the process memory/environment, runs `python3 update_tracker.py build`, `python3 validate.py`, and `python3 -m unittest -v test_adapters.py`, then commits changed `routes.json` and rendered static pages. GitHub Pages only serves `index.html` and `request.html`; it has no secrets or server-side code. Never put a credential in repo, page, logs, or generated files. Ignav is never called. No source that charges money or credits is enabled. A scheduled workflow file is not currently installed in the repository; the existing 09:00 agent wake is the runner until its orchestration calls these commands in its execution environment. Do not claim autonomous code execution until that wiring is installed and verified.

## Current non-code boundary

The repository is kept flat so each file is easy to inspect. At present, a human/main-agent step is still required to receive and interpret the user's WhatsApp submission and translate the exact block into the CLI fields; static GitHub Pages cannot receive or persist submissions by itself. Likewise, cancellations arrive as user-authorized blocks and need parsing. This can later be automated through an authorized message-ingestion route. A one-time Flyin reading remains an explicit manual page view only. NDC access remains pending external API and automation permission confirmation.
