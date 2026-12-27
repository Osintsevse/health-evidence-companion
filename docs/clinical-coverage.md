# Clinical claim mapping coverage

Generate the machine-readable inventory from the checkout with Python 3.11+.

```text
python scripts/clinical_coverage.py --output path-to-inventory.json
```

The output uses the canonical knowledge search parser, stable section IDs, exact line ranges and LF-normalized SHA-256 hashes. Source mentions have their own line locator and hash. The script does not copy passages or source content, and excludes psychology-domain notes, templates and generated bibliographies. Explicit qualified psychology references inside medical notes retain their namespace. Unqualified S IDs in medical notes are interpreted in the medical namespace as in knowledge search.

Use `reverse_source_mentions` with a qualified ID (for example, `medical:S879`) to find lexical occurrences. The reverse records identify the canonical module, stable section ID, section and line hashes, line number, associated navigation topic IDs and whether the identifier exists in the catalog. Navigation associations come from the containing module and establish no claim relationship. The current inventory contains 1,363 distinct identifiers and 3,755 line mentions. Each occurrence carries `lexical_mentions_unverified` status.

`review_queue` lists the 389 sections with no lexical source ID candidate, including 69 in index modules. The queue includes locators, topic IDs and any selected claim IDs. Its `no_inline_source_id_candidate` status means the lexical scan found no matching identifier. Evidence may exist elsewhere or be linked through a claim record. The queue does not establish absence of evidence or that every listed section requires a clinical citation.

## Coverage by module group

| Scope | Modules | Sections | Sections containing source mentions |
| --- | ---: | ---: | ---: |
| Clinical navigation topics | 47 | 573 | 498 |
| Other canonical medical search notes | 78 | 663 | 349 |

The other notes include workflows, maintenance, methods and the longevity packet. Topic-level source IDs guide navigation. A lexical match on an individual line can refer to a bibliography, an example or an evidence source. Its role and permissions require inspection.

At the review baseline (`2697554`), 250 active claim locators covered 199 sections. Of the 940 sections without a locator, the editorial registry classified 271 as clinical. The remainder included methods, navigation, workflows and bibliographies. The scope assessment for a section can identify clinical material even when its primary role is another category.

The [clinical section follow-up](clinical-271-review.json) records a decision for every member of that baseline cohort. Join its section ID and digest to the editorial registry to recover the canonical path. For two revised pediatric sections, prior_section_sha256 preserves the earlier digest and content_sha256 identifies the current text. Source IDs identify materials considered during review. Claim IDs identify the exact passages selected for support. To check their current status and limits, use the coverage inventory and the source manifests. For an interactive query that includes numbered notes and reviewed longevity prose, run `python scripts/knowledge_search.py claims --topic adult-healthy-ageing --include-numbered`.

The first pass added an exact locator to 246 of those 271 sections. A second pass reviewed the remaining 25 sections and preserved the first decision and its reason in each entry's `previous_reviews`. It found a supported fragment in 24 more sections. One hair-loss chapter opening remains a navigation aid within the clinical-role inventory. It provides no independent evidence that the three presentations co-occur or predict permanent hair loss.

In total, 270 of the original 271 clinical sections now have a partial mapping. Across the corpus, 538 active claim locators cover 477 of 1,236 canonical sections. Two more claims remain on policy hold. Among the 759 sections without an active locator, 83 have the clinical primary role. The new clinical sections with source mentions still need passage-level appraisal where no locator is recorded. The number of individual assertions still needing appraisal remains unknown.

The abdominal-pain section in `clinical/SYMPTOMS.md` now links emergency evaluation for vomiting blood or black sticky stool to NHS England. The onset criterion retains a clinical-review flag. NHS England joins sudden onset and severity in one emergency criterion. The Scottish NHS inform page includes very sudden onset or severe pain as alternatives. Its jurisdiction, onset qualifier and separate terms of use matter for applying that comparison. The canonical precaution remains in place pending clinician review. [NHS England](https://www.nhs.uk/symptoms/stomach-ache/), [NHS inform](https://www.nhsinform.scot/illnesses-and-conditions/stomach-liver-and-gastrointestinal-tract/stomach-ache-and-abdominal-pain), [NHS inform terms](https://www.nhsinform.scot/terms-and-conditions).

The [expanded section audit](clinical-audit-expanded-sections.md) documents the preceding review. For current claim locators and applicability limits, query the relevant claim manifest.

Each source retains its own terms. For example, the JAMA yoga trial and cataract cohort specify CC BY, while some BMJ and Nature Medicine articles specify noncommercial terms. An agency's site-wide permission can exclude licensed third-party materials. A catalog result of `unknown` grants no permission. Before a new use, check the record's source, version, provider terms and intended purpose, including restrictions on AI input. A link to a primary source records the evidence reviewed and grants no right to ingest or distribute its full text.

## Follow-up

The [editorial section review](medical-section-review.json) records a scope assessment and a limitation or outstanding question for each of the 1,236 sections in the 125 canonical modules. Each record identifies one primary role. A workflow section may also contain medical statements. The generated clinical index is classified as navigation throughout.

To retrieve current evidence mappings, match `section_id`, `canonical_module` and `content_sha256` to the generated inventory and read its `recorded_claim_ids`. The registry omits claim IDs so a withdrawn, changed or policy-held record cannot persist there as active evidence. Editorial review covers the sections. Individual assertions still require applicable sources and independent clinical appraisal.

Select a decision-critical passage from a canonical section, inspect its citation role and existing source-review entry, check the provider's current terms and permitted primary evidence, and add an exact claim-level record with preserved qualifiers. Prioritize consequential claims concerning urgent actions, dosing, treatment contraindications and vulnerable populations. A missing citation, an unverified lexical mention, a policy-held source or an unknown ID requires appraisal before use. Keep existing historical reading dates and distinguish newly reviewed evidence from inherited provenance.
