# Clinical claim mapping coverage

Generate the machine-readable inventory from the checkout with Python 3.11+.

```text
python scripts/clinical_coverage.py --output path-to-inventory.json
```

The output uses the canonical knowledge search parser, stable section IDs, exact line ranges and LF-normalized SHA-256 hashes. Source mentions have their own line locator and hash. The script does not copy passages or source content, and excludes psychology-domain notes, templates and generated bibliographies. Explicit qualified psychology references inside medical notes retain their namespace. Unqualified S IDs in medical notes are interpreted in the medical namespace as in knowledge search.

Use `reverse_source_mentions` with a qualified ID (for example, `medical:S879`) to find lexical occurrences. The reverse records identify the canonical module, stable section ID, section and line hashes, line number, associated navigation topic IDs and whether the identifier exists in the catalog. Navigation associations come from the containing module and establish no claim relationship. The current inventory contains 1,230 distinct identifiers and 3,226 line mentions. Each occurrence carries `lexical_mentions_unverified` status.

`review_queue` lists the 386 sections with no lexical source ID candidate, including 75 in navigation modules. The queue includes locators, topic IDs and any selected claim IDs. Its `no_inline_source_id_candidate` status means the lexical scan found no matching identifier. Evidence may exist elsewhere or be linked through a claim record. The queue does not establish absence of evidence or that every listed section requires a clinical citation.

## Coverage by module group

| Scope | Modules | Sections | Sections containing source mentions |
| --- | ---: | ---: | ---: |
| Clinical navigation topics | 47 | 525 | 450 |
| Other canonical medical search notes | 78 | 614 | 303 |

The other notes include workflows, maintenance, methods and the longevity packet. Topic-level source IDs guide navigation. A lexical match on an individual line can refer to a bibliography, an example or an evidence source. Its role and permissions require inspection.

The clinical manifest contains 201 records across 47 navigation modules. Of those, 199 map to 167 sections and two have policy-held links. Its 205 source relations comprise 187 verified primary locators and 18 historical-only reviews. The source checkout also contains 21 records mapped to 16 sections of numbered notes and 30 longevity statistics mapped to 16 sections of the longevity packet. Use `python scripts/knowledge_search.py claims --topic expanded-movement --include-numbered` to include numbered-note evidence in an interactive lookup. The coverage inventory includes it automatically.

Together, 250 active claim locators cover 199 distinct sections. Compared with the preceding inventory, 31 sections gained their first locator and four previously mapped sections gained additional claim records. Of the 940 sections without exact mappings, 358 are in the navigation modules and 582 are in the other notes. Some contain headings, methods, source lists or workflows. Sections with mapped claims can also contain unappraised statements. The total number of individual assertions requiring evidence remains unknown.

The [expanded section audit](clinical-audit-expanded-sections.md) documents the preceding review. For current claim locators and applicability limits, query the relevant claim manifest.

## Follow-up

The [editorial section review](medical-section-review.json) records a scope assessment and a limitation or outstanding question for each of the 1,139 sections in the 125 canonical modules. Each record identifies one primary role. A workflow section may also contain medical statements. The generated clinical index is classified as navigation throughout.

To retrieve current evidence mappings, match `section_id`, `canonical_module` and `content_sha256` to the generated inventory and read its `recorded_claim_ids`. The registry omits claim IDs so a withdrawn, changed or policy-held record cannot persist there as active evidence. Editorial review covers the sections. Individual assertions still require applicable sources and independent clinical appraisal.

Select a decision-critical passage from a canonical section, inspect its citation role and existing source-review entry, check the provider's current terms and permitted primary evidence, and add an exact claim-level record with preserved qualifiers. Prioritize consequential claims concerning urgent actions, dosing, treatment contraindications and vulnerable populations. A missing citation, an unverified lexical mention, a policy-held source or an unknown ID requires appraisal before use. Keep existing historical reading dates and distinguish newly reviewed evidence from inherited provenance.
