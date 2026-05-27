# MODEL

## Why These Tables
- Client: Represents each enterprise customer. Everything else keys to this for multi-tenancy.
- IngestionJob: One upload event per file. Tracks the source type, status, row count, and errors.
- RawRow: Immutable source-of-truth for every row in the uploaded file. Never deleted.
- EmissionRecord: Normalized, reviewable rows created from RawRow. All analytics and review flows use this table.
- AuditLog: Every edit or review action is captured with before/after snapshots.

## Multi-Tenancy
Every table that contains business data has a `client` foreign key. Queries in the API filter by `client_id` to prevent cross-client mixing. `IngestionJob` and `EmissionRecord` both store the `client` explicitly so that filtering does not depend on joins through `RawRow`.

## Source-of-Truth and Audit Trail
- `RawRow` stores the original row JSON and row number for traceability.
- `EmissionRecord` links to `RawRow` via `raw_row_id` so a reviewer can always trace back to the original data.
- `AuditLog` records create/review actions with `before_json` and `after_json` so reviewers can see exactly what changed.

## Emission Scope Categorization
- SAP fuel data maps to Scope 1 and category `fuel`.
- Utility electricity data maps to Scope 2 and category `electricity`.
- Corporate travel data maps to Scope 3 with categories `flight`, `hotel`, and `ground`.

This lets the dashboard report totals per scope and the review queue filter by scope and category.

## UI Data Flow Note
The current React UI uses mocked data to demonstrate the analyst workflow and review UX. The backend APIs and data model are complete and ready to wire; live integration is a deliberate follow-up step noted in TRADEOFFS.md.
