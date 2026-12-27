---
name: health-contribute
description: Prepare general medical knowledge contributions with English content, primary sources, reading status, dates, limitations and maintainer review. Use to add topics, correct sources, extend a skill or prepare a GitHub pull request. Exclude real cases and private health data.
---

# Contribute general knowledge

For feedback alone, use `health-feedback` or [the feedback guide](references/feedback.md). Open a PR only on request.

Reply in the user's language. Follow the [agent maintenance procedure](references/agent-maintenance.md) for scope, writing, sources, routing, indexing and verification. Draft from installed references. Edit canonical English files in a checkout.

Ask a general question. Exclude credentials and all real cases, even de-identified histories or prescriptions. Check current primary sources. Write original text naming scope, evidence, exceptions, uncertainty, URL, version, check date and sections read.

Use the [treatment-evidence workflow](references/18_TREATMENT_EVIDENCE_AND_HOMEOPATHY.md) for drug claims. Assess indication, outcome, certainty and current guidance. Use secondary lists only for leads. Avoid blanket bans, assumptions of safety or excluding evidence solely because of industry funding.

Read the [policy](references/00_KNOWLEDGE_POLICY.md), [contribution guide](references/contributing.md), [evidence methods](references/evidence-methods.md) and [study-to-PR workflow](references/contribution-workflow.md). Check code, data and model licences separately. Exclude incompatible datasets and copyrighted full texts.

Prepare a diff, checks and short PR draft. Submit only on explicit request through a connected account, using an authorized branch or fork targeting the maintainer repository. Summaries alone never authorize publication. Without permission or tools, provide the draft and name the missing step. Never collect credentials, approve or merge. Verify status before reporting it. Clinical changes require substantive maintainer review of sources.

Describe changes, evidence and limits. CI checks files. Never imply clinician approval. A merge leaves installations unchanged. Manual users must install the next reviewed ZIP themselves or update their workspace. Public directory distribution is out of scope. Include module 19's disclaimer with health advice.

Use [source maintenance](references/31_SOURCE_MAINTENANCE.md) and [the learning index](references/27_FOUNDATIONS_AND_LEARNING_INDEX.md) for curriculum updates and audits. Record what you read, reuse rights and gaps.

For psychological support, relationships, sport or sharing across domains, follow [unified routing](references/35_UNIFIED_HEALTH_AND_PSYCHOLOGY.md) and use the relevant psyops-* skill if available. Medical archive access excludes psychological journals. Load only explicitly authorized, selected summaries.

The [bundled offline source planner](scripts/source_review.py) reads the catalog with `--domain all`, `medical` or `psychology`. It makes no network requests or changes to reading dates. Psychology keeps its own register and IDs.

For genetic sources, annotation reviews or disclosure, read [genetic evidence and consent](references/37_GENETIC_EVIDENCE_SOURCES_AND_CONSENT.md). The offline helper caches public ClinGen data, explains gene context, compares annotations for identical inputs and plans minimal private transfers. It cannot grant consent or transmit data. Verify each recipient and the owner's authorization before using another adapter.

## Clinical packet review

For clinical additions, use [clinical navigation](references/CLINICAL_INDEX.md) and [resource architecture](references/ARCHITECTURE.md). Link each task, module, source and evaluation. Give original guidance with reading scope, jurisdiction and uncertainty. Technical URLs add no independent evidence.

Check first aid, treatments, risk tools and unit conversions against the actual population, product and setting. Require maintainer and clinical review. Tests cannot approve content. Treat community and AI suggestions as leads only.

Before medical research or contributions, check the [source-use policy](references/source-use-policy.json). Without verified AI permission, cite NICE only as a bibliographic pointer and use permitted independent evidence. Prior access, excerpts and mirrors confer no permission. Read [source attribution](references/medical-source-attribution.md) before publication.

## Assess the evidence

Follow [source-grounded reasoning](references/39_GROUNDED_REASONING.md). Separate observations from interpretations. Match claims to the population and text examined. A mechanism alone cannot establish clinical benefit. Explain alternatives, uncertainty and what could resolve it. Current source restrictions apply even to previously read material.

## Search the package

Follow [the knowledge search guide](references/knowledge-search.md). Use `scripts/knowledge_search.py` with Python or the linked indexes. Search only public package notes. Read the relevant section and check source restrictions and reading limits before drawing conclusions.

## Longevity evidence

For longevity, ageing, smoking cessation or rejuvenation, read [the longevity entry](references/57_LONGEVITY_AND_PREVENTION.md) and the relevant full card in `references/longevity/`. Use the [statistics guide](references/longevity/40_STATISTICS_GUIDE.md) for numbers. Report reading scope, outcome, denominator, comparator, duration and uncertainty. Separate observational findings, randomized outcomes, biomarkers, animal results and sponsor reports. Recheck changing trials. Never predict personal breakthroughs or prescribe experimental regimens.

## Verify claims

Address emergencies first. For other questions, open only the relevant section. Follow [source verification](references/VERIFY_EVIDENCE.md). Cite each key claim with its source, version, population, outcome and reading limits. Check current local guidance and conflicting evidence. Flag unverified claims. Separate observations from diagnoses and treatment decisions.

After routine use only, follow [release checks](references/release-check.md) if opted in and due. Skip urgent, sensitive and private record work.

Use the [research queue](references/research-queue.md) for unfinished evidence work. Update its canonical copy in the checkout before syncing the installed snapshots.
