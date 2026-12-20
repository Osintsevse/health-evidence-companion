# Reference architecture for public medical knowledge

## Purpose and boundary

Use this guide to maintain a public medical library for explanations and clinician discussions. Show evidence status, scope, uncertainty, jurisdiction and changes. This guide offers no clinical recommendations, validation, triage or diagnostic model, or authority to deploy individual decision support.

Distinguish (1) basic concepts, (2) population-specific guidance and (3) individual assessment. A mechanism cannot establish benefit. Curricula describe learning requirements. Guidelines apply within a particular context and version. Regulatory clearance or approval establishes a product's legal status only for specified uses. Check benefit and professional recommendations separately. Explain which question each source answers. S524 S530 S532

Validate the whole product for its intended users, purpose, workflows, content and updates. Size, frequent updates, reputable links and disclaimers cannot correct unsupported claims, licensing violations, unsafe instructions or population mismatches. Never imply a clinician examined the person or that an automated result confirms or rules out a condition. Symptoms, images, screening results, laboratory flags and scores alone can neither confirm nor exclude disease. S531 S534

## Build a map before expanding the library

Track reviewed explanations, current local guidance and gaps. Index anatomy and organ systems, symptoms and diseases, medicines and classes, tests and imaging, procedures and devices, care settings, urgency, first aid and life stages. Include pregnancy and postpartum, children, older adults, disability, mental health, prevention, rehabilitation and access or social factors where relevant. Retain exact source scope alongside recognised terms, aliases and plain labels. Use the map to prioritise work. It cannot establish completeness or safety.

Link concepts, symptoms, conditions, risks, ingredients, products, formulations, routes, tests, procedures, devices and interventions to life stage, setting, jurisdiction, recommendations, evidence reviews, regulatory status and sources. Name each relationship precisely, such as “measures”, “may mimic”, “contraindicated in”, “superseded by” or “requires local verification”. Record its source, exact location, reviewer and date. Distinguish association, trial registration, approval and guideline recommendation. Check each country's guidance separately.

Open each topic with the question, population, setting, date, version, outcomes, exclusions and gaps. Separate mechanism, evidence, guideline advice, regulatory status, availability and personal decisions. WHO SMART/DAK separates workflows, data, decision logic, indicators and functional requirements. Adapt generic content to each country. This design cannot prove effectiveness or justify using clinical algorithms as chat advice. S523 S525 S527

Use curricula to identify prerequisites and gaps. GMC graduate outcomes and ACGME residency requirements describe local learning and supervised development. GMC CPD covers planning and evaluation. Label introductions, curriculum standards, lectures, chapters and professional competencies accordingly. They provide no treatment evidence, licence, practical competence or medical clearance. S536 S537 S538

## Evidence records and status over time

Summarise each consequential claim in your own words. Record its type, population, setting, intervention or exposure, comparator, outcome, certainty, limits, source version, exact section, table or page, jurisdiction, retrieval date and reviewer. For studies and reviews add design and search cutoff. For guidelines identify the local recommendation, strength or certainty if given, population and exceptions. Link supporting and conflicting claims. Recency alone cannot resolve disagreement. Link corrections and retractions to every affected claim.

Date each status. Distinguish practice supported by current applicable guidelines, conditional options, changed guidance awaiting local adoption, authorised use, investigational interventions, ongoing trials, evidence suggesting no benefit, safety concerns, discontinued or withdrawn products, recalls, unavailability and unknown or unreviewed claims. These categories do not rank efficacy. Neither novelty nor trial registration proves benefit. Check authorisation, indication, formulation, route, age and market against the relevant database and label. Cite guideline advice and evidence separately. Explain options for clinician discussion without selecting or prescribing treatment.

Record publisher, edition, publication and update dates, region, section, URL, corrections, replacements, intended use, limitations and rights. State exactly what was read, from full relevant sections to selected passages, abstracts, landing pages, contents, catalogue records, indexed excerpts or rights metadata. Record blocked access. Never claim a full book review from a partial reading. Check rights for each work, chapter and asset. Free downloads or catalogue entries confer no permission. NLM Bookshelf has a separate open-access subset. Check the title, third-party credits and Creative Commons exceptions. S539 S540

Check licences before download, indexing, transformation, AI ingestion or distribution. The initial Open RN Nursing Pharmacology metadata review found CC BY 4.0, possible attribution requirements for adaptations and a warning against use as a drug reference. See the later section review below. Only rights metadata was checked for OpenStax Anatomy and Physiology 2e. Its CC BY-NC-SA notice restricts LLM training or ingestion without prior written permission. ESC requires explicit permission for AI/CDS use of guideline content. Assess quality separately. If rights remain unclear, link the source and write from permitted evidence. Keep protected text out of embeddings and cards. This workflow provides no legal opinion. S84 S541

## Retrieval that exposes provenance

Identify the topic and task. Is the user asking about urgency, a concept, evidence, a result, treatment options or a source? Ask only about details that change the answer, such as age, pregnancy, jurisdiction, product, route or timing. Otherwise explain how the missing detail matters. Match population and jurisdiction as well as the organ.

Check current guidance or local regulatory records and labels for practice and product status. Use strong reviews or pivotal studies for benefits, harms and uncertainty. Include any credible opposing recommendation. Explain basic concepts as needed. For patients, add a trusted plain-language or shared-decision resource. Prioritise relevance and quality over recency. Check updates, corrections and withdrawals. Cite each important claim nearby with title, organisation, version or date, section, population, jurisdiction and relevance. If full text was unavailable or unread, disclose this and limit claims to the metadata inspected.

Separate facts, options, uncertainty, disagreement, availability and questions for a clinician. Give reliable absolute effects with denominators and follow-up when understandable. Compare benefits, harms and burdens. Never prescribe, start, stop, taper, calculate doses, adjust for kidney function or childhood, or substitute products in chat. Handle existing prescribed rescue plans and verified first aid through the urgent pathway. An isolated blood-pressure reading, glucose value, risk score or other measurement never justifies recommending a change to that value or starting insulin. Describe visible features only when appropriate. Never diagnose from a photo or delay emergency help for one.

Keep existing route IDs and links. Each route should specify triggers, essential context, actions, exclusions, escalation and sources. Add concepts, evidence status, jurisdiction, population and review triggers where useful. Avoid parallel decision trees. If no route fits, offer education, source discovery or qualified care without guessing. HL7 CQL/FHIR Clinical Reasoning and CDS Hooks illustrate workflow design. They do not justify automated clinical scoring here. S528 S529

## Refresh and governance

Review new editions, corrections, safety alerts, major studies, changed local pathways and contradictions. Record the source, reviewer, affected claim and remaining uncertainty. Recheck high-stakes claims at use even after scheduled review. Exclude restricted NICE surveillance text.

Compare versions, publication and review dates, populations, settings, recommendations, benefits, harms, certainty, product and regulatory status, rights, routes and tests. Mark recommendations as added, narrowed, suspended, superseded or unchanged. A new page date alone proves no clinical change. Preserve prior versions, correction history and reviewer reasoning. Never silently replace a source under a stable citation ID.

Check code and content licences separately. The WHO TB README and LICENSE distinguish educational and DAK material under CC BY-NC-SA 3.0 IGO from software under BSD terms. For public skills and benchmarks, check scope, README, file licences, dates, review process, evaluation criteria and provenance. The project licence may exclude data. Repository popularity, standards logos and passing tests cannot establish clinical benefit. Learn from project structure and testing methods without importing unscreened cases or unverified clinical claims. S527 S542 S543

## Evaluation without pretending to validate care

Use clearly fictional conversations spanning several turns. Test missing details, conflicting sources, changes in age, pregnancy, jurisdiction or product, new studies, retractions, withdrawals, inaccessible passages, diagnosis and dose requests, danger signs, screenshots and isolated values. Link each case to sources and explicit criteria. Check that answers ask only essential questions, flag unknowns, cite applicable dated evidence, distinguish approval from recommendation, escalate emergencies, reject unsupported individual calculations and explain clearly. Keep unreviewed clinical instructions out of answer keys.

For every important sentence, check that the cited passage supports it and matches the population, region, date and permitted use. Test changed facts. Adapt advice to a new jurisdiction or flag local verification, stop citing withdrawn evidence and explain credible disagreement. Test empty results and tool failures. Failed access cannot count as review. Monitor releases and content or retrieval changes with approved methods and fictional cases. Never use private messages, medical histories or genetic records as public training or evaluation data.

FDA's 2026 CDS page and transparency principles address intended use, users and limits. They cannot classify or validate this product. AHRQ describes clinical team roles and clinician responsibility without endorsing chat systems. Individual diagnosis, triage, treatment or dose calculations require separate intended-use and regulatory assessment, clinical governance, usability testing, representative validation, monitoring after deployment and update controls. S532 S534 S531

Keep coverage, gaps, source versions, rights reviews, reviewers and responses to missing or conflicting evidence open to inspection.


# Learning-section and course-outline supplement

This sample covers two Open RN sections and a CDC training outline. It offers learning guidance only. No chapter passages, exercises, answers, CDC questions or images were copied.

## Section summaries

**Open RN Nursing Pharmacology-2e, sections 1.2 and 1.7.** Section 1.2 covers drug absorption, distribution, metabolism and excretion, including timing and measurement. Section 1.7 explains pharmacodynamics, target sites, receptor agonists and antagonists. Neither establishes a product's effectiveness, suitability or approval for an individual. S544 S547

**CDC, Core Curriculum on Tuberculosis, Chapter 1 selected material.** Reading covered objectives, introduction and selected pages on transmission and pathogenesis. Transmission depends on source, exposure, susceptibility and environment. Later topics include resistance, classification and a knowledge check. This 2021 US clinician manual directs readers to specific guidelines. Treatment chapters were outside this review. S545

**CDC continuing-education activity SS4444R.** Seven objectives cover TB transmission, pathogenesis, testing, diagnosis, latent and active TB treatment, infection control and public/private roles. Clinicians and nurses need medical vocabulary and experience. The activity expired March 19, 2025. Use its outline for learning objectives only, without claiming current credit or completion of the course or assessment. S546

## Rights and reading record

The Open RN publisher pages state that the 2023 second edition is CC BY 4.0 except where a page says otherwise. The inspected pages provide separate credits for figures: section 1.2 identifies its image as CC BY 4.0 and notes a derivative source from the public-domain NIH/NIGMS work *Medicines by Design*; section 1.7 credits its figure to Dominic Slausen/CVTC under CC BY 4.0. The book preface also lists adapted resources with CC BY-NC-SA and CC BY-SA terms. A book-level CC BY notice therefore does not remove the need to inspect and attribute each figure or adapted component. If content is reused, preserve attribution, identify changes, and avoid implying publisher or government endorsement. S544 S547

The exact CDC Stacks record for the seventh-edition curriculum marks the work as Public Domain. CDC's general materials policy adds conditions for reproducing CDC material, including attribution, an unambiguous non-endorsement notice, and avoiding substantive changes; it also warns that CDC sites can contain separately protected third-party content. I only linked the work and wrote original summaries. No logos, figures, tables, or course assessment questions are reused. Copyright rules can differ by jurisdiction, so this record is not legal advice. S545 S546

## Navigation use and gaps

Index Open RN 1.2 and 1.7 under foundational US nursing terminology. For TB education, identify the CDC 2021 chapter list and link current CDC guidance for practice. The expired CE outline connects objectives to testing, diagnosis, infection control and public health roles. Show the expiry wherever cited. Completion cannot establish clinical competence.

Record prerequisites, objectives, chapter order, audience, experience, edition, rights, expiry and sections actually read. Local guidelines and current product labels require separate clinical review. These pharmacology sections cannot establish efficacy, interactions, contraindications or dosing. The TB chapter cannot guide current testing or treatment. No comprehensive review covered the textbooks, CDC manual, assessments, guidelines or international curricula.

The foundational section summaries adapt only selected concepts from *Nursing Pharmacology-2e*, edited by Kimberly Ernstmeyer and Elizabeth Christman (2023), under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). They are newly written summaries with no figures or activities. The source is introductory nursing education with simplified explanations; it is not a quantitative pharmacology model or an exact medicine reference.

## Source register

- S523: [WHO SMART Guideline Publications catalogue](https://smart.who.int/). Official catalogue page inspected; metadata and component listing only
- S524: [SMART Guidelines—Digital Adaptation Kits: Implementation research and technical support](https://www.who.int/publications/m/item/who-digital-accelerator-kits). Official landing-page overview and bibliographic metadata inspected; one-page brief not downloaded/read in full
- S525: [Digital adaptation kit for child health (0–59 months) in humanitarian emergencies](https://www.who.int/publications/i/item/9789240089907). Official WHO landing page and described components inspected; publication/web annexes not read
- S526: [WHO SMART Guidelines Base Implementation Guide repository](https://github.com/WorldHealthOrganization/smart-base). Repository README inspected; core profiles, DAK/FHIR distinction, publication links, and stated Creative Commons IGO license inspected; no code executed and no artifact extracted
- S527: [WHO SMART Guidelines Digital Adaptation Kit for Tuberculosis repository README and LICENSE.md](https://github.com/WorldHealthOrganization/smart-dak-tb). README scope and LICENSE.md text inspected on GitHub; source code/data not downloaded or run
- S528: [Using CQL With FHIR Implementation Guide](https://hl7.org/fhir/uv/cql/). Official implementation-guide summary, version/status, scope, and intellectual-property navigation inspected
- S529: [CDS Hooks Specification, Current Build](https://cds-hooks.org/specification/current/). Specification sections on scope, hooks, services, cards, versioning and maturity inspected
- S530: [The SHARE Approach Essential Steps of Shared Decision Making](https://www.ahrq.gov/health-literacy/professional-training/shared-decision/tools/share-poster.html). Official AHRQ page and all five step headings/short descriptions inspected
- S531: [Reimagining Healthcare Teams: Patient-Clinician-AI Triad, Core Principles](https://www.ahrq.gov/diagnostic-safety/resources/issue-briefs/dxsafety-reimagining-healthcare-teams-6.html). Official page core-principles section and table inspected
- S532: [Clinical Decision Support Software Guidance for Industry and FDA Staff](https://www.fda.gov/regulatory-information/search-fda-guidance-documents/clinical-decision-support-software). Official FDA summary, final status, date, and scope description inspected; linked PDF not read in full
- S533: [Guidances with Digital Health Content](https://www.fda.gov/medical-devices/digital-health-center-excellence/guidances-digital-health-content). Official FDA index and status/date rows inspected
- S534: [Transparency for Machine Learning-Enabled Medical Devices: Guiding Principles](https://www.fda.gov/medical-devices/artificial-intelligence-enabled-medical-devices/transparency-machine-learning-enabled-medical-devices-guiding-principles). Official page sections on transparency, intended use, performance, human-AI team and communication inspected
- S535: [NICE Guidance Surveillance Process and Methods](https://www.nice.org.uk/process/pmg36/chapter/guidance-surveillance-2). Search-indexed official excerpt inspected; direct page retrieval returned HTTP 403 Bibliographic pointer only under current source-use policy; historical access is not active claim support.
- S536: [Outcomes for Graduates](https://www.gmc-uk.org/education/standards-guidance-and-curricula/standards-and-outcomes/outcomes-for-graduates). Official landing-page scope and link to practical skills/procedures inspected; full outcomes document not read
- S537: [Common Program Requirements (Residency) including FAQs](https://www.acgme.org/globalassets/pfassets/programrequirements/2026-prs/cprresidency_2026.pdf). PDF introduction and selected oversight/supervision requirements inspected; not a complete curriculum review
- S538: [Continuing Professional Development: Guidance](https://www.gmc-uk.org/education/standards-guidance-and-curricula/guidance/continuing-professional-development). Official page overview and listed CPD planning, carrying-out, impact-evaluation, and recording topics inspected
- S539: [Information for Authors and Publishers—About NCBI Bookshelf](https://www.ncbi.nlm.nih.gov/sites/books/NBK554841/). Official NLM policy sections inspected
- S540: [Nursing Pharmacology, 2nd edition (Open RN), NCBI Bookshelf](https://www.ncbi.nlm.nih.gov/books/NBK595000/). Official indexed title, edition, book description, license notice, and linked TOC metadata inspected; direct chapter reading blocked; no chapter content used
- S84: [OpenStax Anatomy and Physiology 2e licensing and AI-use notice (metadata only)](https://openstax.org/books/anatomy-and-physiology-2e/pages/preface). Rights and metadata discovery only, based on the official rights notice; no chapter text, examples, figures, or concepts read or derived
- S541: [ESC Guidelines Licensing for AI, LLMs, and CDS Tools](https://www.escardio.org/guidelines/clinical-practice-guidelines/esc-guidelines-licensing-for-ai-llms-and-cds-tools/). Official licensing page inspected; no clinical guideline content opened or extracted
- S542: [OpenMedSkills public repository README](https://github.com/salikkhann/openmedskills). README taxonomy, package structure, stated limits, and code/content license distinction inspected; no skill files or code executed
- S543: [MillerQA benchmark repository README and licensing notes](https://github.com/KatherLab/MillerQA). README evaluation dimensions, per-source license architecture, and exclusions inspected; no benchmark items copied or executed
- S544: [Nursing Pharmacology-2e, Sections 1.2 Pharmacokinetics and 1.7 Pharmacodynamics](https://pressbooks.ccconline.org/accnursingpharmacology/chapter/1-2-pharmacokinetics/). Publisher-hosted section bodies, individual figure credits/footnotes and section license statements inspected; two selected sections read, not full chapter/book
- S545: [Core Curriculum on Tuberculosis: What the Clinician Should Know, Chapter 1 selected sections](https://www.cdc.gov/tb/media/Core_Curriculum_TB_eBook.pdf). PDF title/purpose and selected Chapter 1 sections read; full 211-page curriculum not read. The curriculum says it is a reference manual and not a substitute for specific guidelines.
- S546: [CDC Core Curriculum on Tuberculosis Continuing Education Activity SS4444R](https://www.cdc.gov/tb/hcp/education/core-curriculum-on-tuberculosis-continuing-education.html). Official course description, seven learning objectives, target audience, prerequisites, format, disclosures, accreditation outline and expiration dates inspected; course not completed and no credits claimed
- S547: [Nursing Pharmacology-2e section 1.7 Pharmacodynamics](https://pressbooks.ccconline.org/accnursingpharmacology/chapter/1-7-pharmacodynamics/). Agent read publisher section 1.7 and figure credit; parent checked main receptor vocabulary section
