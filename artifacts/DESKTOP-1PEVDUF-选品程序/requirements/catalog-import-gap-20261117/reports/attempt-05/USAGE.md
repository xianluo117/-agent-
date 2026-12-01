# Executable catalog slice

## Offline preview (works without SQLAlchemy)

From `D:\Code\xuanping-worktrees\catalog-20261117`:

```powershell
& 'D:\Code\xuanping\.venv\Scripts\python.exe' -B -m selection_pipeline.catalog_import import --file reports/catalog-import-gap-20261117/attempt-05/synthetic.json --org synthetic-org --shop synthetic-shop --mode dry-run
```

Input is UTF-8 (optional BOM): a nonempty JSON array or CSV with one nonempty, unique header row. Canonical legacy names: `product_id`, `product_url`, `source_platform`, `title`, `main_image`, `source_record_id`. Identity must be a numeric 1688 ID or a legacy-supported unambiguous 1688 offer URL. Other fields are optional, according to the reused legacy normalizer. Unknown fields stay in both raw evidence and the normalized record. This is **not a verified raw dianleida export mapping**. Do not rename vendor columns speculatively.

Limits: 4 MiB original bytes; 10,000 logical rows; 65,536 UTF-8 bytes per text field/key; nesting depth 32. Blank CSV records and wrong column counts fail the whole file. Duplicate JSON keys, duplicate CSV headers, malformed quoting, invalid UTF-8, NaN/Infinity/overflow and unsupported file suffixes fail closed. Structurally valid rows with invalid identities are individually rejected. Later valid rows with the same normalized identity are rejected as `duplicate_identity`; this is an explicit preview collision policy, not a product-update or PG commit-idempotency claim.

Output includes full raw rows and may contain private business data: retain it in an authorized artifact location, not ordinary public logs. It is JSON only. CSV formulas remain inert strings and are never evaluated; spreadsheet export sanitization is not implemented in this importer. File errors return a sanitized message and exit 2. Partial/rejected previews are valid previews and exit 0; inspect `status` and counts.

The preview ID binds scope, raw-byte hash, format, parser/mapping/normalizer versions, row range and all results. No timestamp, local path or random UUID enters it. It is not authorization. No currency, price, percentage or active-generation semantics are guessed; no canonical business-content hash is claimed.

## Explicit PostgreSQL API (schema/live validation pending)

`selection_pipeline.catalog_pg.CatalogStore` takes a caller-authorized engine and exact org/shop scope. It rejects SQLite. Use the established `selection_pipeline.pg_product_number.create_number_engine` to construct a bounded psycopg engine **only from securely injected configuration**, not environment discovery, a password file or argv supplied to this module.

The candidate DDL in `candidate-schema.sql` is review-only. The importer never executes it. Migration-owner integration and task-owned PG validation are required before use. Do not run it against an existing or production database.

After authorized provisioning, the embedding application calls:

```python
from selection_pipeline.catalog_import import preview_file, main
from selection_pipeline.catalog_pg import CatalogStore

# authorized_engine comes from the application's approved credential boundary.
store = CatalogStore(authorized_engine, org='approved-org', shop='approved-shop')
p = preview_file(controlled_path, org=store.org, shop=store.shop)
# Display/review p, then require explicit operator authorization before this call:
receipt = store.commit_file(controlled_path, preview_id=p['preview_id'],
    expected_file_sha256=p['file_sha256'], actor=authorized_actor)
summary = store.batch(receipt['batch_id'])
observations = store.product_observations('123456', limit=100)
```

Alternatively embed `main(argv, repository=store)` for `import --mode commit --preview ... --expected-file-sha256 ... --actor ...`, `batch --org ... --shop ... --id ...`, or `product --org ... --shop ... --id ...`. All commands require exact scope matching. A normal `python -m` PG invocation deliberately refuses because no repository is injected; there is no ambient credential fallback.

Commit rereads the file and recomputes the preview before connecting. One transaction inserts the original bytes, preview and every accepted/rejected row. A composite PK plus PostgreSQL `ON CONFLICT DO NOTHING` makes identical scoped batch retries return the existing immutable batch. A fresh READ COMMITTED statement verifies stored evidence after a conflict wait. Row writes are chunked inside the same transaction, not independently committed. Raw JSON evidence is canonical ASCII JSON in TEXT (rather than JSONB) so raw NUL escapes/numeric representations do not acquire PostgreSQL JSONB restrictions.

Batch query returns a summary. Product query returns bounded, deterministically ordered **accepted observations across batches**, not current/active product state. No source freshness is inferred. No workflow tasks, business numbers, confirmation, SKU requests, model calls, images or Web projections are created. Authorization, reader/writer grants, active product/generation model and outbox integration remain outside this first slice.
