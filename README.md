# Identity & access governance

**Who still has access after leaving or changing roles, and can any enabled account create and approve a payment?**

**[Live Demo](https://elaahafiz-grc.github.io/identity-access-governance/)** · [Offline HTML](docs/index.html) · [Example executive PDF](example.pdf) · [Mobile view](mobile.png) · [Original lab](README-v1.md)

Open the self-contained demo locally by downloading `docs/index.html` and opening it in a browser. GitHub file view displays source.

The public demo runs entirely in your browser with synthetic records. Review flags are temporary. Use the local FastAPI edition to edit source records and save revisions.

![Running application dashboard](dashboard.png)

## Case study

Northstar Paper is fictional. This exercise uses synthetic data to demonstrate a decision process.

**Skills demonstrated** — Entitlement certification, privileged access reviews, separation of duties and joiner, mover and leaver controls

Review legacy-import and the terminated account Rae Elm. In the local Grants tab revoke Old account, then disable the associated identity. Close the leaver ticket only after both actions. Next revoke the Checker grant for Avery Moss and inspect the payment conflict counter. Compare campaign completion with remaining exposure.

## Snapshot findings

Two enabled accounts lack an active employment link, one account combines payment creation and approval, and 159 grants await review. Flags can overlap on one identity.

**Recommended next step** — Contain inappropriate access first, then reconcile the source directory and document the business decision. Prioritize administrator grants when scheduling reviews.

These results describe the bundled synthetic exercise. Time-based values can change on local refresh or rebuild.

## Guided review

1. Use the summary and chart to identify the largest concentration. Select a nonempty bar to inspect its records.
2. Open a record, inspect the fields and set an analyst disposition. Close the detail pane. Export JSON to retain the full filtered selection with decisions.
3. Export the PDF to brief a stakeholder. It summarizes the portfolio and up to seven priority records from the selection. Reset the demo to clear the review.
4. For changes to the underlying records, run the local service below. Save a change and reopen the record to inspect revision history.

## How to interpret the metrics

An enabled identity without an active employment link is orphaned. Pending and certified grants count as assigned. Enabled identities with both payment permissions create a conflict. Privileged roles include administrative permission regardless of the flag. Account counts overlap. The highest priority flag sets the row score (100 orphan, 90 conflict, 70 privileged). Campaign completion counts decisions, including revocations. Closure checks require approved target grants and removal of superseded access. Reopen completed tickets before later changes that would invalidate their closure checks.

The analysis and demo fixtures are in [domain.py](domain.py). Reference material is provided for context. Local scoring choices and illustrative mappings have no official standing.

[NIST CSF 2.0 PR.AA-01 and PR.AA-05](https://nvlpubs.nist.gov/nistpubs/CSWP/NIST.CSWP.29.pdf)

## Architecture

```mermaid
flowchart LR
  UI[React and TypeScript] --> API[FastAPI validation]
  API --> Rules[Python analysis]
  API --> DB[(SQLite and revisions)]
  Fixtures[Synthetic fixtures] --> Rules
  Rules --> Snapshot[Build-time snapshot]
  Snapshot --> Static[Isolated HTML demo]
```

The browser demo has no backend or network dependency. It uses a build-time snapshot. Review flags live in the current tab and disappear on reload. Reset clears those flags and filters. The full-stack edition supports validated edits, optimistic version checks, transactional revisions and recalculation. Review flags remain temporary in both editions. V2 defaults to `portfolio-v2.sqlite`, leaving the original database alone. Use a new LAB_DB path for a separate exercise. Do not reuse a V1 file.

## Installation

Use Python 3.12 in a fresh activated virtual environment and Node 24 or newer with npm. From the repository root run

```sh
python -m pip install -r requirements.txt
npm ci
npm run build
python -m uvicorn server:app --host 127.0.0.1 --port 8915
```

Open http://127.0.0.1:8915. The build uses Python to generate the browser snapshot directly from the fixtures. It does not export your SQLite database.

## Tests and evidence

```sh
python -m pytest -q
python -m playwright install chromium
python capture.py
python verify_demo.py
```

Local Windows result — 7 passed, 1 warning in 4.12s. The Starlette test client emitted a deprecation warning. Both Chromium scripts passed. The local review also ran axe-core on the initial browser dashboard and parsed the downloaded PDF. The CI workflow repeats the build, pytest and browser scripts. [View GitHub Actions runs](https://github.com/ElaaHafiz-GRC/identity-access-governance/actions/workflows/verify.yml). Running the scripts regenerates screenshots and the PDF.

## Boundaries and authorship

This is a local entitlement model with a single payment conflict rule. It does not provision accounts or enforce access against an identity provider.

Synthetic, single-user loopback exercise only. No login, tenant isolation, tamper-proof history, live enforcement or assurance opinion. Keep sensitive information out of forms and downloads. PDF output uses a short ASCII summary. Use JSON for full text. The portfolio was developed with AI assistance for implementation, documentation, fixtures and testing. It represents a simulated case study and makes no claim of employment, audit authority or certification.
