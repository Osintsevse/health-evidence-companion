# Start a private medical history

Follow the [inbox, vaccination, measurement and HTML/PDF checklist](../knowledge/21_READABLE_ARCHIVE_VIEWS.md#from-inbox-to-html-and-pdf) for a complete update or a scoped report.

Use `health-record-import` with storage the owner authorizes. The plugin supplies [blank forms](../knowledge/templates/README.md) and a [table contract](../knowledge/archive_tables.json). It cannot connect an account or save records by itself.

## Initial setup

1. Verify the owner, folder ID, parent folders and effective permissions. Keep the existing layout and ledger, including SQLite where configured. Store IDs and schema version in a private copy of `archive_config.template.json`.
2. Separate originals, immutable import snapshots and receipts, reader views and dated backups. For a new Drive archive, create one native Google Sheet using the contract's tabs and columns. Verify its location.
3. Check that the host can preserve originals, write structured data and read it back. Finding a folder proves none of these capabilities.
4. Use one writer unless a tested lock or conditional write protects the archive. Back up before migration. Keep earlier entries and unknown values. Never silently convert the older `patient_record.template.json` 1.0 summary into a longitudinal database.

## Example user requests

- “Import these pages and list any unreadable values.”
- “Record the prescription. I haven't confirmed whether I took it.”
- “Record the date I started taking this medicine separately from the prescription.”
- “Show the dated results, units, reference intervals, source links and reasons for excluding points from the graph.”
- “Correct the reading from this clearer image and keep the original entry.”

Limit each operation to the agreed records and destination. Reuse standing permission within that scope. Explanation alone grants no upload or publication rights. Confirm the recipient and destination before sharing or exporting.

## What happens after new photos

Follow [the full workflow](../knowledge/20_PRIVATE_DOCUMENT_IMPORT_AND_HISTORY.md). Inspect each page, dates, units and row alignment. Preserve the received bytes. Stage source-linked facts, flag unclear fields and verify saved rows and the import receipt before reporting success. Identical bytes can share a source. A new scan or repeated value alone does not prove a duplicate event.

For a new Drive archive, the Sheet is the authoritative ledger. It holds Documents, Observations, ClinicalEntries, MedicationOrders, MedicationUseEvents, Corrections and Imports. JSON snapshots preserve extraction versions. Derived charts and summaries need source row IDs and an as-of date.

## Local or other storage

Use the same contract with private UTF-8 files or a database outside the repository. Keep the owner's chosen destination until they explicitly select another. Before using cloud storage, verify durable retrieval, access, export and versioning. Never assume chat attachments will persist.

The offline helper validates extracted bundles and stages CSV. It performs no OCR or Drive upload. CSV and JSON do not coordinate concurrent writes. FHIR compatibility requires separate mapping and validation.

## Maintain an existing archive

Use [incremental saves](../knowledge/24_INCREMENTAL_ARCHIVE_SAVES.md) with stable operation IDs. Verify source, ledger and reader views separately. Preserve the existing ledger across small updates.

For optional sync planning, run `scripts/plan_archive_sync.py` with `--root`, `--managed`, `--state`, `--archive-key`, `--operation-id` and `--output`. Keep arguments and results private. State includes `archive_key` and `files`. A verified entry includes `status: verified`, the remote readback hash `sha256`, `file_id` and `remote_version`. Inspect unknown or failed outcomes. A plan cannot authorize writes or prove remote freshness.

## External chats and pending intake

Use [private intake queues](../knowledge/36_PRIVATE_INTAKE_QUEUE.md) if a chat can save a file but lacks safe ledger access. An authorized reviewer must check the source and verify the ledger and reader separately. Keep real records and private links out of public files and tests.
