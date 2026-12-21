---
name: health-record-design
description: Design private medical archives and blank forms for source-linked laboratory, visit, prescription and actual medicine-use histories. Use for choosing storage/structure, provenance, reconciliation, corrections and graph-ready data. For actual owner-authorized report import or history retrieval, route to health-record-import; public knowledge contains no patient records.
---

# Private record design

Reply in the user's language. Apply [response limits and the short disclaimer](references/19_SYMPTOM_REASONING_AND_SELF_CARE.md) to every health answer, including follow-ups. Emergencies take priority. Read the [policy](references/00_KNOWLEDGE_POLICY.md), [universal rules](references/14_PATIENT_RECORD_RULES.md) and [template guide](references/templates/README.md). Explain or provide blank forms without requesting identity, birth dates, results, medication lists or private links.

## Select storage

- Existing archive → read settings first. Reuse the authorized ledger. Never migrate on access failure.
- Authorized new setup → default to [file-ledger-v1](references/FILE_LEDGER.md) unless another backend is selected. SQLite is optional for transactions or joins. Use verified backups. Follow [module 20](references/20_PRIVATE_DOCUMENT_IMPORT_AND_HISTORY.md).
- Reader lacks SQL → check index freshness against the ledger before reading selected pages. Follow module 20 for the configured backend. Keep one ledger. State required tools and connections.
- Real private work → health-record-import with explicit source and destination permission. Verify recipients before sharing. Folder placement cannot guarantee privacy. No automatic access, updates, encryption or unseen chat history.

## Preserve meaning

Keep originals, snapshots, receipts, ledger and derived views distinct. Follow the [row contract](references/archive_tables.json). Separate event and recording dates, reports, documents and inference, unknown and negative findings, orders and actual use, reactions and allergies. Retain precision, units and corrections. Empty lists cannot prove absence. Past orders cannot establish present use.

Cover summaries, physical episodes, psychiatric monitoring, medicines, reactions, vaccines, investigations and uncertainty. Psychotherapy may require separate permission. Use blank [summary](references/templates/patient_card.template.md), [archive](references/templates/patient_record.template.json), [medicine](references/templates/medication_entry.template.json) and [episode](references/templates/episode_entry.template.json) forms. FHIR-inspired JSON is unvalidated and unofficial. Use only synthetic examples. Exclude even de-identified cases and completed forms from source, PRs and releases.

## Readable archive views

Use the [archive workflow](references/21_READABLE_ARCHIVE_VIEWS.md) for inbox processing, vaccines, measurements and HTML/PDF exports. Reuse the authorized layout and ledger. Verify each output separately.

## Laboratory identity and clarification

Use [laboratory identity and feedback](references/22_LAB_IDENTITY_AND_FEEDBACK.md) for multilingual names, specimens, measured properties, units and feedback. Preserve raw rows. Grouping tests does not establish comparability. Keep a separate page of source-linked questions and previous answers. Verify corrections against their sources.

Follow [default views and timeline rules](references/23_MEDICATION_TIMELINES_AND_ARCHIVE_DEFAULTS.md) for full archives or medication histories. Use the owner's store and available tools. Provide the standard reader and system layout with linked sources. Reconcile all supplied medicines. Separate orders, actual use and explicit non-initiation. Retain unknown dates and doses. Collapse answered questions after acceptance.

Follow [incremental saves and recovery](references/24_INCREMENTAL_ARCHIVE_SAVES.md). Track source, ledger and view status separately, using stable operation IDs and private verified hashes. Support small updates without full rebuilds.

Follow [graphs and health-review rules](references/25_LAB_GRAPHS_AND_HEALTH_REVIEW.md) for plots, AI reviews and follow-up questions. Distinguish reference comparisons from assessments. Save reviews separately with dates, sources and uncertainty. Flag stale reviews after changes. The offline renderer neither calls AI nor predicts outcomes.

Consult [private data and image limits](references/30_PRIVATE_IMAGES_GENETICS_AND_ACTIVITY.md) for genetics, fitness exports, symptom photos and radiology. These workflows support review without live connections or diagnostic validation. Never send patient data to the author or public tracker.

Follow [provider intake](references/33_GENETIC_PROVIDER_IMPORT.md). Keep provider reports and raw calls in separate source-linked datasets. Never force variants into laboratory tables, diagnoses or quantitative charts.

For psychological support, relationships, sport or sharing across domains, follow [unified routing](references/35_UNIFIED_HEALTH_AND_PSYCHOLOGY.md) and use the relevant psyops-* skill if available. Medical archive access excludes psychological journals. Load only explicitly authorized, selected summaries.

For authorized chat saves check the configured ledger first. For [file-ledger-v1](references/FILE_LEDGER.md) verify direct commit capabilities. Without safe ledger access, use [private intake queues](references/36_PRIVATE_INTAKE_QUEUE.md). Read back the source and content from the authorized inbox. Report queuing, ledger verification and view verification separately. If upload is unavailable or fails, provide a download and placement instructions. Use `intake_queue.py` on an authorized host. Reserve `accept_owner_report.py` for configured SQLite. No extra devices, server or ledger are required. Keep family reports distinct from personal diagnoses and allergies.

## History and assessment structure

Use [history/test guidance](references/DIAGNOSTICS.md) and [clinical navigation](references/CLINICAL_INDEX.md) for voluntary intake and dated reviews. Separate symptoms, function, medicine use, family reports, evidence, hypotheses, goals and open questions. Allow unknown and declined answers. Blank fields cannot establish absence of disease.

Tool versions and names grant no permission to reproduce scores or diagnose. Track facts and interpretations separately. Keep interviews, food diaries, genetic data and reports in the authorized private store.

## Blood pressure and measurement

For cuff choice, BP readings or charts, follow [blood pressure and measurement](references/38_BLOOD_PRESSURE_AND_MEASUREMENT.md). Keep each source's pair intact and retain unknown dates or times. Never pair separate same-day values by guesswork. Show pulse separately and both pressures with source in tooltips. Label optional adult color categories. Avoid universal scores and distinguish historical readings from current urgency.

## Search the package

Follow [the knowledge search guide](references/knowledge-search.md). Use `scripts/knowledge_search.py` with Python or the linked indexes. Search only public package notes. Read the relevant section and check source restrictions and reading limits before drawing conclusions.

## Clinical claims

Never delay emergency action or record-only tasks for research. For medical explanations, use [source verification](references/VERIFY_EVIDENCE.md). Check relevant local guidance. Cite inspected primary sources beside key claims. Separate dated observations from current guidance, diagnoses and treatment decisions. Exclude private data from searches.

After routine use only, follow [release checks](references/release-check.md) if opted in and due. Skip urgent, sensitive and private record work.
