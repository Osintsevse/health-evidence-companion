# Health and PsyOps unification

Health Evidence Companion has included all six `psyops-*` skills since 0.6.0. The standalone edition is deprecated. Use Health for updates, issues and contributions. Earlier releases remain in the original repository.

## Choose a package

- For medical and psychology skills, use the [Health plugin](installation.md).
- For adult psychology in a ChatGPT Project, use [the Project instructions](psychology/DISTRIBUTION.md). Health builds `psyops-chatgpt-project.zip` starting with 0.15.0. Replace both uploaded files and the instructions together. Keep journals separate.

Neither route grants access to existing records.

## Preserved content

The psychology folders retain the original modules, blank forms, sources, evaluations and audits. [Import provenance](psychology/import-provenance.json) records the upstream commit and hashes. Importing preserved the original reading dates and limits without reassessing the studies.

## Install and migrate

Install the combined package. Verify its version and skill list, including all six `psyops-*` skills, before disabling the standalone copy. Avoid enabling both copies. Installation leaves archives and permissions unchanged.

## Use and private sharing

Follow [routing and boundaries](../knowledge/35_UNIFIED_HEALTH_AND_PSYCHOLOGY.md). Keep journals separate. The optional Psychology tab accepts only an explicitly selected summary. A collapsed tab still exposes embedded text in the file. Omit the psychology configuration for a medical-only export.

## Source maintenance

The [Unified source catalog](../knowledge/source-catalog.json) distinguishes medical and psychology IDs. Shared URLs retain separate reading histories. After editing canonical records, run `python scripts/update_registry.py` and `python scripts/sync_references.py`. Use `python scripts/source_review.py --domain all --as-of YYYY-MM-DD` with the review date to plan offline checks. It does not update reading dates.

## Project migration check

The original import covered 59 files, including six skill definitions, blank forms, evaluation examples and audit documents. All 102 original psychology source IDs retain their URLs. Later Health additions and corrections remain in place. The standalone skill reference folders duplicate the source material.

The Project build adapts the two general guides from the original `browser/` folder under the original MIT terms (Copyright 2026 Osintsevse). [Project instructions](psyops-project/PROJECT_INSTRUCTIONS.md) and [setup](psyops-project/START_HERE.md) live here. The build combines the numbered modules listed in `PSYCHOLOGY_FILES` and copies `knowledge/psychology/sources.json` unchanged. It includes the Health license, privacy policy and terms. No checkout of the original repository is required.

The psychology index now links the additional modules and identifies the old edition. The evidence guide dates the original source count. The [distribution guide](psychology/DISTRIBUTION.md) describes the Health release. These editorial updates are recorded in the [amendment log](psychology/post-import-amendments.json). They do not change evidence ratings or review dates.
