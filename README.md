# Identity & access governance

ElaaHafiz-GRC | Interactive local portfolio lab using fictional Northstar Paper data. No certification or assurance opinion.

![Running dashboard](dashboard.png)

## Demonstration
Open Grants and revoke Checker grant. Verify that the payment segregation conflict disappears and the campaign advances. Disable legacy-import to reduce orphan exposure. Search Grants for Privileged to review administrator access.

Grant IDs reference the identity, role and campaign shown in their tabs. A grant participates in one campaign at a time. Pending and certified grants are assigned. Only enabled accounts count toward exposure. Orphans score 100, payment conflicts 90 and privileged access 70. Campaign priority is outstanding decisions. Changes simulate a local entitlement model.


Select an outcome bar to filter. Search includes record details. Export JSON includes filtered records and their revisions with portfolio-wide metrics. Print brief uses the visible dashboard.

## Run locally
Use Python 3.12+ in a fresh virtual environment and Node 22+ with npm. From this directory run

```sh
python -m pip install -r requirements.txt
npm ci
npm run build
python -m uvicorn server:app --host 127.0.0.1 --port 8915
```

Open http://127.0.0.1:8915. SQLite seeds on first run. Set LAB_DB to a fresh file path for a separate demo.

## Verification
After building, run in this directory

```sh
python -m pytest -q
python -m playwright install chromium
python capture.py
```

The browser test writes desktop and [mobile](mobile.png) captures and edits only temporary data. Use a disposable LAB_DB for pytest if you want to avoid initializing the default file on import.

## Architecture
```mermaid
flowchart LR
  UI[React + TypeScript] -->|GET report| API[FastAPI]
  UI -->|POST records| API
  API --> Rules[domain.py]
  API -->|transaction| DB[(SQLite records and revisions)]
```

The domain schema drives form controls and server validation. Writes compare versions and recompute outcomes before commit. A failed validation rolls back both the record and revision. History uses UTC and is mutable by anyone with database access.

Single-user loopback only. No login or tenant isolation. Host checks, a custom write header, origin validation, a content security policy and parameterized SQL restrict the demo surface. Keep data synthetic, including exports. No external integrations or live enforcement.
