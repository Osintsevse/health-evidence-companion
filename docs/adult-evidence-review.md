# Adult health evidence review, 15 December 2026

This record covers the initial eight adult modules and the retrieval checks at that stage. For the later specialty and daily-life work in the same version see the [coverage comparison](specialty-coverage.md) and [expanded reading list](evidence-access.md).

The starting point was version 0.12.1 with 21 skills, 963 medical records and 117 psychology records. Existing modules covered selected life stages, allergy and vaccination, endometriosis, sleep and insomnia, nutrition, neurological illness, physical function and longevity. This update adds 36 question-level notes in eight linked sections to those existing skills. It does not create a second medical archive.

| Section | Added questions | What still needs case-specific verification |
|---|---:|---|
| [Urology](../knowledge/clinical/UROLOGY.md) | 6 | Urgency, examination, culture, local treatment recommendations |
| [Gynaecology](../knowledge/clinical/GYNAECOLOGY.md) | 4 | Pregnancy, bleeding origin and current screening pathways |
| [Geriatrics](../knowledge/clinical/GERIATRICS.md) | 6 | Functional baseline, acute change and the intended discharge prescriptions |
| [Dementia](../knowledge/clinical/DEMENTIA.md) | 3 | Specialist work-up, assay version and local eligibility |
| [Sleep](../knowledge/clinical/SLEEP_HEALTH.md) | 4 | Sleep history, study quality and treatment coverage |
| [Immune health](../knowledge/clinical/IMMUNE_HEALTH.md) | 3 | Infection history, acquired causes and assay limitations |
| [Nutrition](../knowledge/clinical/NUTRITION_EVIDENCE.md) | 5 | Dietary substitution, safety exclusions and diagnostic context |
| [Healthy ageing](../knowledge/clinical/HEALTHY_AGEING.md) | 5 | Clinical endpoints, setting and follow-up responsibility |

## What changed in the evidence

The 59 distinct medical source IDs used in this review include 13 previously registered works and 46 additions. The [reading history](../knowledge/clinical/source-review.json) preserves separate checks of the same work. IDs include methods pages, clinical education, regulatory files and research reports. They do not measure independent clinical replication. Only these selected questions were examined. Other records retain their earlier statuses.

The US Lumipulse example now uses the formal indications and decision summary for age and setting while keeping the conflicting release visible. It also flags a lot-specific FDA correction requiring a laboratory check. The Serbian cervical screening example separates national programme information from a completed two-city pilot. A dietary trial uses the sodium value supported by the result table, narrative and indexed abstract, with a different value in extracted PDF abstract text flagged for review. Several study summaries are explicitly abstract-only. These checks do not constitute a complete systematic review or clinical sign-off.

## Reproduce the checks

Use the [verification guide](../knowledge/clinical/VERIFY_EVIDENCE.md) and [maintenance procedure](../knowledge/31_SOURCE_MAINTENANCE.md). The repository development commands rebuild the registry, reference copies and packages. Run the following in a checkout.

```sh
python3 scripts/source_review.py --as-of 2026-12-15 --trace medical:S974
python3 scripts/evaluate_knowledge_search.py --root . --cases evals/knowledge-search-cases.json --validate-only
python3 -m unittest discover -s tests -p test_adult_evidence.py -v
```

[The 25 synthetic search queries](../evals/adult-search.json) check whether the intended question appears among the first five results. They were developed alongside the navigation vocabulary. The [clinical cases](../evals/medical-expansion/cases.json) contain review criteria for separate evaluation. Tests check retrieval and links. They do not establish clinical answer quality or safety. Maintainer and clinical review remain pending.

## Retrieval observations

On the dated candidate, all 25 new Russian prompts found the intended question in the first five results. In the older 200-query evaluation, only 68 prompts have reviewed passage labels. The target passage appeared among the first 20 results for 38 of those 68 with native queries and 54 of 68 with the supplied alternatives. The remaining 132 queries have no scored passage judgment. Older results and this recheck agree on these aggregate hit counts. Direct navigation and source inspection remain important, particularly for long or multilingual prompts.

A separate synthetic question about the conflicting Lumipulse ages exceeded the query length limit. A shorter Russian phrase plus an English alternative located the diagnostic example, device scope and worked verification. The search guide now specifies how to shorten overlong questions safely.
