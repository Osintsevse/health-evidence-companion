# Clinical claim mapping coverage

Generate the machine-readable inventory from the checkout with Python 3.11+.

```text
python scripts/clinical_coverage.py --output path-to-inventory.json
```

The output uses the canonical knowledge search parser, stable section IDs, exact line ranges and LF-normalized SHA-256 hashes. Source mentions have their own line locator and hash. The script does not copy passages or source content, and excludes psychology-domain notes, templates and generated bibliographies. Explicit qualified psychology references inside medical notes retain their namespace. Unqualified S IDs in medical notes are interpreted in the medical namespace as in knowledge search.

Use `reverse_source_mentions` with a qualified ID (for example, `medical:S879`) to find lexical occurrences. The reverse records identify the canonical module, stable section ID, section and line hashes, line number, associated navigation topic IDs and whether the identifier exists in the catalog. Navigation associations come from the containing module and establish no claim relationship. The current inventory contains 1,230 distinct identifiers and 3,226 line mentions. Each occurrence carries `lexical_mentions_unverified` status.

`review_queue` lists the 386 sections with no lexical source ID candidate, including 75 in navigation modules. The queue includes locators, topic IDs and any selected claim IDs. Its `no_inline_source_id_candidate` status means the lexical scan found no matching identifier. Evidence may exist elsewhere or be linked through a claim record. The queue does not establish absence of evidence or that every listed section requires a clinical citation.

## Initial coverage

| Scope | Modules | Sections | Sections containing source mentions |
| --- | ---: | ---: | ---: |
| Clinical navigation topics | 47 | 525 | 450 |
| Other canonical medical search notes | 78 | 614 | 303 |

The other notes include workflows, maintenance, methodology and the existing longevity packet. Their sections are inventory candidates and require scope assessment before assigning clinical claim IDs. The 47 topics include all current navigation entries. The source IDs attached to each topic remain navigation pointers. The source IDs mentioned on individual lines are lexical matches, including bibliographic lists or illustrative identifiers, and establish neither support nor permission.

Existing longevity records provide 30 statistical claims linked to topics and 16 canonical sections. The expanded clinical manifest contains 181 selected claim records across all 47 navigation modules and 185 source relations. Of these records, 179 have recorded locators in 152 canonical sections and two have policy-held links. Source relations distinguish 167 primary locator verifications and 18 historical-only reviews. Every navigation module has at least one recorded locator. Several records concern terminology, service navigation or bibliographic provenance. The inventory records the status of each claim ID. Only usable locator records receive section mappings. Topic-level claim IDs may refer to another canonical module (for example, a longevity claim mapped to medicines). They do not certify the topic module or its sections. Sections without an exact claim mapping are marked unassessed. Sections with recorded claims still require review of the remaining statements. The inventory has no claim-level completeness denominator.

At section granularity, 373 of 525 sections in navigation modules and 598 of 614 sections in the other notes lack a mapped claim. Some are headings, methods, source lists, or workflows. A section with a mapped claim can also contain unappraised statements.

The [expanded section audit](clinical-audit-expanded-sections.md) records the primary locators and applicability limits for this review.

## Follow-up

Select a decision-critical passage from a canonical section, inspect its citation role and existing source-review entry, check the provider's current terms and permitted primary evidence, and add an exact claim-level record with preserved qualifiers. Prioritize consequential claims concerning urgent actions, dosing, treatment contraindications and vulnerable populations. A missing citation, an unverified lexical mention, a policy-held source or an unknown ID requires appraisal before use. Keep existing historical reading dates and distinguish newly reviewed evidence from inherited provenance.
