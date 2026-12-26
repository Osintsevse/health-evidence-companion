# Health Evidence Companion: knowledge index

English edition, 2026-10-09. Scope: health information with selected child, pregnancy and specialty pathways, with Serbian, Russian and international sources. This is a maintained reference library and a set of workflows. It does not retrain model weights, confer a medical qualification or establish diagnostic accuracy.

## Contents

Start searching across medical topics with this table of contents. Psychology and combined health routing have their own section below.

| Module | Purpose |
|---|---|
| [01](01_SOURCE_MAP.md) | Official sources and verification rules |
| [02](02_PRIMARY_CARE.md) | Primary care reasoning and urgency |
| [03](03_RESPIRATORY.md) | Colds, cough, sore throat and nasal symptoms |
| [04](04_MEDICATIONS.md) | Medicine classes, product labels and label checks |
| [05](05_ALLERGY_SKIN_EYES.md) | Allergy, skin, eyes and respiratory symptoms |
| [06](06_PSYCHIATRY.md) | Psychiatry and medication monitoring |
| [07](07_LABS_PREVENTION_METABOLISM.md) | Laboratory tests, prevention and metabolism |
| [08](08_MEDICAL_AI.md) | Medical AI, models, APIs and architecture |
| [09](09_STUDY_LOG_AND_ROADMAP.md) | Study log, coverage gaps and development roadmap |
| [10](10_WORKFLOW_AND_TEMPLATES.md) | General workflows and blank response structures |
| [11](11_PHARMACOLOGY_FOUNDATIONS.md) | Pharmacology, ADME and formulations |
| [12](12_DRUG_INTERACTIONS.md) | Drug interactions and compatibility |
| [13](13_MEDICAL_CURRICULUM.md) | Curriculum across medical disciplines |
| [14](14_PATIENT_RECORD_RULES.md) | Universal private health record rules |
| [15](15_ALLERGOLOGY.md) | Allergy, respiratory testing, contact reactions, medicines and emergencies |
| [16](16_LABORATORY_LITERACY.md) | Laboratory literacy, eosinophil counts, confirmation and interference |
| [17](17_VACCINATION.md) | Historical vaccine records, infection evidence and local schedule checks |
| [18](18_TREATMENT_EVIDENCE_AND_HOMEOPATHY.md) | Treatment evidence, homeopathy and an indication-specific watchlist |
| [19](19_SYMPTOM_REASONING_AND_SELF_CARE.md) | Symptom differential, safe self-checks, basic self-care and response limits |
| [20](20_PRIVATE_DOCUMENT_IMPORT_AND_HISTORY.md) | Owner-authorized document import, Drive/local archive, laboratory/visit/medicine history, corrections and charts |

[00_KNOWLEDGE_POLICY.md](00_KNOWLEDGE_POLICY.md) governs every copy and export. [sources.json](sources.json) and [sources.csv](sources.csv) retain the medical entries and all original stable IDs. Three secondary medicine lists are explicitly discovery leads, not primary clinical evidence. Record/storage sources support a data workflow, not clinical accuracy. [archive_tables.json](archive_tables.json) defines the private longitudinal row contract; `templates/` contains twelve blank forms plus their guide. The repository review and access-audit scope are documented under `docs/`.

## Use

Read the relevant module, then verify the current guideline and the exact local product label. Distinguish evidence, interpretation and missing information. A stored note is not permanently current. Respond in the user's language; explain unfamiliar terminology.

Keep general knowledge separate from personal records. No real history, personal documents, filled forms or links to private records belong in this repository, its ZIPs, PDFs or retrieval corpus. Removing a person's name does not make their history eligible.

The curriculum describes intended coverage. This edition has not completed a medical degree, a full pharmacology course or clinical validation. Consult modules 09 and 13 for actual status.

- [21: Readable private archive views](21_READABLE_ARCHIVE_VIEWS.md) - dashboards, vaccination tables, date-by-analyte matrices and repeatable private generation.

- [22: Laboratory identity and owner feedback](22_LAB_IDENTITY_AND_FEEDBACK.md) - multilingual display grouping, unit/scale distinctions and persistent clarification answers.

- [Medication timelines and complete archive defaults](23_MEDICATION_TIMELINES_AND_ARCHIVE_DEFAULTS.md).

- [24: Incremental archive saves and recovery](24_INCREMENTAL_ARCHIVE_SAVES.md) - small updates, current-record retrieval, verified completion stages and bounded retry.

## Expanded routes

| Module | Purpose |
|---|---|
| [25](25_LAB_GRAPHS_AND_HEALTH_REVIEW.md) | Laboratory plots and a separately dated health review |
| [26](26_CLINICAL_ROUTING_AND_SCOPE.md) | Clinical workflow and knowledge routing |
| [27](27_FOUNDATIONS_AND_LEARNING_INDEX.md) | Foundations cards, curricula, textbook and lecture reading index |
| [28](28_SPECIALTY_AND_LIFE_STAGE_ROUTING.md) | Pediatrics, reproductive health, dentistry, eyes, skin, lungs and rehabilitation |
| [29](29_PREVENTION_NUTRITION_AND_SHARED_DECISIONS.md) | Prevention, lipid risk in younger adults, nutrition, visits and insurance |
| [30](30_PRIVATE_IMAGES_GENETICS_AND_ACTIVITY.md) | Private images, genetic exports and activity-data boundaries |
| [31](31_SOURCE_MAINTENANCE.md) | Source inventory and periodic review procedure |
| [32](32_RISK_COMMUNICATION.md) | Adverse effects, absolute risks and understandable probabilities |

For exposure history, targeted tests or allergy medicines, use health-allergology and [module 15](15_ALLERGOLOGY.md). Health-family-care and health-prevention cover the life-stage routes. Load only relevant references; sources and book indices do not establish completed medical training.

- [33: Genetic provider exports](33_GENETIC_PROVIDER_IMPORT.md) - MyHeritage, Genotek, report-versus-raw distinctions and offline private staging.

- [Genetic annotation and interpretation](34_GENETIC_ANNOTATION_AND_INTERPRETATION.md): offline ClinVar, array limits, report review, pharmacogenomics and risk communication.

## Psychology and combined routing

[Unified routing and private record boundaries](35_UNIFIED_HEALTH_AND_PSYCHOLOGY.md) describes how the medical and psychology skills work together. The [psychology index](psychology/00_COMMON_INDEX.md) and its source register preserve the original reading history. [Qualified source catalog](source-catalog.json) connects both namespaces without treating overlapping IDs or URLs as interchangeable evidence.

- [37: Genetic evidence sources, repeat review and external-data consent](37_GENETIC_EVIDENCE_SOURCES_AND_CONSENT.md)

- [36 - Private intake queues and external-chat handoff](36_PRIVATE_INTAKE_QUEUE.md).

## Expanded clinical navigation

Use the [clinical index](clinical/CLINICAL_INDEX.md) to find routes, skills, sources and synthetic examples for first aid, nutrition, local care and history taking. For jurisdiction, reading depth, access and rights, see `clinical/source-review.json`. The question bank contains prompts only. Counts do not measure clinical validity.

Detailed birth-through-59-month navigation: [well-child care and local plans](clinical/PEDIATRIC_CARE.md), [illness and procedures](clinical/PEDIATRICS.md), and [fontanelles/skull/head growth](clinical/FONTANELS.md). Chronological age governs routing; prematurity correction is specific to the chart or developmental question.

- [38 - Blood pressure, cuff principles and complete measurement views](38_BLOOD_PRESSURE_AND_MEASUREMENT.md).

## Studied question packets

- [Grounded reasoning](39_GROUNDED_REASONING.md), [broad learning map](40_BROAD_HEALTH_LEARNING_MAP.md) and [everyday notes](41_EVERYDAY_HEALTH_NOTES.md).
- [Methods, GI, sleep and other first studied questions](42_STUDIED_QUESTIONS.md).
- [Evidence, sleep, ageing, dementia and endometriosis questions](43_EVIDENCE_SLEEP_AGEING_REPRODUCTIVE.md).

- [Lab results, blood pressure, allergy and child care](44_LABS_BP_ALLERGY_CHILDREN.md).
- [Psychological methods and outcomes](45_PSYCHOLOGICAL_METHODS_AND_OUTCOMES.md).

Read each relevant section in full. Check the sources, scope and gaps. Indexing alone cannot establish clinical validity.

- [Movement, device safety, vision and scalp products](46_EXERCISE_VISION_AND_SCALP.md).
- [Tick and snake exposures](47_TICKS_AND_SNAKEBITES.md), including the unresolved difference in official tick-removal advice.

- [Cellular, renal and measurement foundations](48_CELLULAR_AND_RENAL_FOUNDATIONS.md): source conflicts and reading limits.

- [Inflammation, energy and headache foundations](49_INFLAMMATION_ENERGY_AND_HEADACHE.md): see **evidence methods** for paired measurements.

- [Measurement, kinetic-model and transfer study](50_MEASUREMENTS_MODELS_AND_TRANSFER.md): selected oxygen/acid-base, glucose-regulation, PK-model and cognitive-trial questions.

- [Methods, populations and follow-up](51_METHODS_POPULATIONS_AND_FOLLOWUP.md): GI test purpose, selected endometriosis extension appraisal and chart-specific growth interpretation.

- [Detection, programme outcomes and attention tasks](52_DETECTION_OUTCOMES_AND_ATTENTION.md): hypertension screening and attention tasks in adult sport. See **evidence methods** for sampling models.

- [Treatment outcomes and diagnostic reasoning](53_TREATMENT_OUTCOMES_AND_DIAGNOSTIC_REASONING.md)
- [Models, strategies and iron markers](54_MODELS_STRATEGIES_AND_IRON_MARKERS.md)
- [Volume, infection and pregnancy](55_VOLUME_INFECTION_AND_PREGNANCY.md)
- [Bilirubin and pubertal development](56_BILIRUBIN_AND_PUBERTAL_DEVELOPMENT.md)
- [Longevity, prevention and radical extension](57_LONGEVITY_AND_PREVENTION.md)

## Everyday health and prevention

- [Building a regular sleep schedule, chronic insomnia and shift work](58_ADULT_SLEEP_AND_REGULARITY.md)
- [Finding a doctor in Russia or Serbia](59_FINDING_CARE_RUSSIA_SERBIA.md)
- [Digestive symptoms, lactose and dietary restriction](60_DIGESTION_AND_FOOD_TOLERANCE.md)
- [Hair shedding, traction, dandruff and biotin](61_HAIR_SCALP_AND_DANDRUFF.md)
- [Smoking, vaping, alcohol and support for change](62_TOBACCO_VAPING_AND_ALCOHOL.md)
- [Physical activity, strength and mobility](63_ACTIVITY_FOR_HEALTH.md)
- [Healthy eating in everyday life](64_HEALTHY_EATING_IN_PRACTICE.md)
- [Recent human evidence on healthy longevity](longevity/50_RESEARCH_UPDATE.md)

## Sleep treatment, sensory health and hair loss

- [Insomnia, sleep apnea, wearables and exercise timing](65_SLEEP_TREATMENT_AND_MEASUREMENT.md)
- [Hair loss, regrowth and medicine safety](66_HAIR_LOSS_EVIDENCE.md)
- [Hearing, vision, everyday function and cognition](longevity/60_FUNCTION_AND_COGNITION.md)

## Adult health questions and source verification

- [Adult urology](clinical/UROLOGY.md) — urinary retention, visible blood in urine, kidney infection, acute scrotal pain, UTI prevention
- [Gynaecology and cervical screening](clinical/GYNAECOLOGY.md) — pelvic pain, pregnancy bleeding, endometriosis, postmenopausal bleeding, cervical HPV testing
- [Geriatrics and maintaining independence](clinical/GERIATRICS.md) — frailty, falls, delirium, medication reconciliation, fracture prevention
- [Dementia and Alzheimer disease](clinical/DEMENTIA.md) — memory, mild cognitive impairment, Alzheimer disease, amyloid blood tests, caregiving
- [Sleep health and daytime alertness](clinical/SLEEP_HEALTH.md) — insomnia, sleep apnea testing, positive airway pressure, drowsy driving
- [Immune function and recurrent infections](clinical/IMMUNE_HEALTH.md) — immunodeficiency, recurrent infection, immunoglobulins, zinc and supplements
- [Nutrition evidence and diagnostic pitfalls](clinical/NUTRITION_EVIDENCE.md) — food substitutions, saturated fat, blood pressure, residential nutrition, celiac testing
- [Healthy ageing and prevention outcomes](clinical/HEALTHY_AGEING.md) — mobility, serious injury, cognitive rehabilitation, epigenetic clocks, screening follow-up
- [Finding, verifying and extending evidence](clinical/VERIFY_EVIDENCE.md)

## Specialty questions, daily life and sources

- [Cancer assessment and care](clinical/ONCOLOGY.md) — oncology, screening, biopsy, stage and grade, biomarkers, fever on chemotherapy, palliative care
- [Emerging therapies and trial evidence](clinical/EMERGING_THERAPIES.md) — clinical trials, accelerated approval, tumor response, gene therapy, ctDNA
- [Checking medicine combinations](clinical/DRUG_INTERACTIONS.md) — drug interactions, ingredient duplication, food interactions, sedation, medicine compatibility
- [Older medicines and alternatives](clinical/MEDICINE_REVIEW.md) — generics, withdrawals, restrictions, therapeutic alternatives, monitoring
- [Dental pain, injury and imaging](clinical/DENTISTRY.md) — dentistry, dental trauma, gum disease, dental swelling, cone beam CT
- [X-rays, CT and reports](clinical/IMAGING.md) — radiology, X-ray, CT, projection, windows, contrast, radiation, report
- [Time-critical symptoms and injuries](clinical/URGENT_SIGNS.md) — stroke, heart attack, fracture, head injury, sepsis, emergency assessment
- [Safe home observations](clinical/SELF_CHECKS.md) — blood pressure, oximeter, thermometer, glucose meter, measurement limits
- [Daily life with asthma, allergy or diabetes](clinical/LIVING_WITH_CONDITIONS.md) — asthma action plan, food allergy, exercise, diabetes travel, sick days, hypoglycaemia
- [When conditions and treatments interact](clinical/MULTIMORBIDITY.md) — multimorbidity, asthma and allergy, steroids and glucose, kidney and heart disease, diabetes complications
- [Life after organ removal](clinical/AFTER_SURGERY.md) — appendectomy, cholecystectomy, adhesions, asplenia, solitary kidney, stomach and thyroid surgery
- [Map of operations and surgical sources](clinical/OPERATIONS.md) — surgery, operation name, surgical access, indication, reconstruction, operative report
- [Before and after an operation](clinical/PERIOPERATIVE.md) — anaesthesia, preparation, medication review, complications, transfusion, intensive care, transplant
- [Organ diseases and overlapping symptoms](clinical/ORGAN_SYSTEMS.md) — heart, lungs, liver, pancreas, bowel, kidneys, thyroid, brain, nerves, eyes, ears, joints, blood, systemic disease
- [Sexual health and time-sensitive prevention](clinical/SEXUAL_HEALTH.md) — STI testing, sexual exposure, PEP, testing windows, contraception, pelvic pain
- [Skin diseases and changing lesions](clinical/DERMATOLOGY.md) — rash, eczema, contact dermatitis, psoriasis, acne, rosacea, hives, skin infection, melanoma
- [Open journals and medical references](clinical/OPEN_SOURCES.md) — journal directories, reference books, regional indexes, article access, corrections, preprints, subscriptions
- [Reading clinical trials](clinical/JOURNAL_APPRAISAL.md) — water softeners, eczema bath additives, diabetes prevention, gallstones, effect estimates, trial limitations
- [Building an active week](clinical/WEEKLY_ACTIVITY.md) — physical activity, moderate and vigorous minutes, household movement, strength, balance, recovery
- [Choosing between exercise options](clinical/CHOOSING_ACTIVITIES.md) — walking, running, elliptical, gym, strength, pool, cycling, tennis, football
- [Choosing and practising yoga](clinical/YOGA.md) — yoga, class selection, modifications, chronic back pain, hot yoga
- [Building, changing and sustaining habits](clinical/HABITS.md) — habits, automaticity, cues, repetition, barriers, recovery from lapses
- [Harm reduction and dependence](clinical/HARMFUL_HABITS.md) — smoking, alcohol withdrawal, sedative dependence, gaming, gambling, lapse
