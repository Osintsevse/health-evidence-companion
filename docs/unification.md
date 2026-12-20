# Health and PsyOps unification

Health Evidence Companion has included all six `psyops-*` skills since 0.6.0. The standalone repository preserves earlier editions.

## Preserved content

The psychology folders retain the original modules, blank forms, sources, evaluations and audits. [Import provenance](psychology/import-provenance.json) records the upstream commit and hashes. Importing preserved the original reading dates and limits without reassessing the studies.

## Install and migrate

Install the combined package. Verify its version and skill list, including all six `psyops-*` skills, before disabling the standalone copy. Avoid enabling both copies. Installation leaves archives and permissions unchanged.

## Use and private sharing

Follow [routing and boundaries](../knowledge/35_UNIFIED_HEALTH_AND_PSYCHOLOGY.md). Keep journals separate. The optional Psychology tab accepts only an explicitly selected summary. A collapsed tab still exposes embedded text in the file. Omit the psychology configuration for a medical-only export.

## Source maintenance

The [Unified source catalog](../knowledge/source-catalog.json) distinguishes medical and psychology IDs. Shared URLs retain separate reading histories. After editing canonical records, run `python scripts/update_registry.py` and `python scripts/sync_references.py`. Use `python scripts/source_review.py --domain all --as-of YYYY-MM-DD` with the review date to plan offline checks. It does not update reading dates.
