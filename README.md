# Health Evidence Companion

**First, send this message to your AI agent.**

> Help me set up Health Evidence Companion in my language. Read the setup guide at https://github.com/Osintsevse/health-evidence-companion and walk me through installation and my first question. Ask before setting up a private record.

Your agent can follow the [setup guide for agents](docs/agent-setup.md). You can ask about symptoms, medicines, test results or adult psychology without a medical record, paid medical API or dedicated server.

**[Download ChatGPT plugin ZIP](https://github.com/Osintsevse/health-evidence-companion/releases/latest/download/health-evidence-companion-chatgpt-plugin.zip)** · [Quick setup](docs/quick-start.md) · [Setup prompt](docs/setup-prompt.txt) · [Releases](https://github.com/Osintsevse/health-evidence-companion/releases) · [Codex and Claude](docs/platforms.md)

If you suspect an emergency, call local emergency services immediately. See [first aid](knowledge/clinical/EMERGENCY.md) and [urgent signs](knowledge/clinical/URGENT_SIGNS.md). This is an information tool. It cannot diagnose, prescribe, change treatment or replace clinical care. It is not intended for use as a medical device.

## Psychology in Health

The Health plugin already includes all six PsyOps skills. [Migration and privacy](docs/unification.md)

## Install or update in ChatGPT

This plugin is distributed through GitHub, outside the public ChatGPT store. Download the latest **ChatGPT plugin ZIP** above and keep it zipped.

- **Install** in ChatGPT on the web under **Plugins → Add from archive**. Select the ZIP and confirm.
- **[Update](docs/quick-start.md#updating-and-privacy)** via **Plugins → Manage → Health Evidence Companion → View details → … → Edit → … → Upload new version**. Select the latest plugin ZIP, wait for confirmation and verify the version in a new chat.

Controls vary by account. See [quick setup](docs/quick-start.md) for alternatives, optional update notices and a first test. Stop if your host refuses this use. Personal updates are manual.

## Finding a clinical question

Start with the [topic index](knowledge/00_INDEX.md) or [clinical navigation index](knowledge/clinical/CLINICAL_INDEX.md). The [specialty comparison](docs/specialty-coverage.md) identifies gaps. [Offline search](docs/knowledge-search.md) uses Python and SQLite FTS5 to find passages in the checkout or a single skill. It does not search private records.

| Topic | Guides |
|---|---|
| Symptoms and conditions | [Adult health](knowledge/00_INDEX.md#adult-health-questions-and-source-verification), [organ systems](knowledge/clinical/ORGAN_SYSTEMS.md), [skin](knowledge/clinical/DERMATOLOGY.md), [living with a condition](knowledge/clinical/LIVING_WITH_CONDITIONS.md), [overlapping conditions](knowledge/clinical/MULTIMORBIDITY.md) |
| Treatment | [Oncology](knowledge/clinical/ONCOLOGY.md), [emerging therapies](knowledge/clinical/EMERGING_THERAPIES.md), [drug combinations](knowledge/clinical/DRUG_INTERACTIONS.md), [older medicines and alternatives](knowledge/clinical/MEDICINE_REVIEW.md), [treatment evidence and homeopathy](knowledge/18_TREATMENT_EVIDENCE_AND_HOMEOPATHY.md) |
| Tests and procedures | [Dental care](knowledge/clinical/DENTISTRY.md), [imaging](knowledge/clinical/IMAGING.md), [X-ray and DICOM guidance](knowledge/08_MEDICAL_AI.md#x-ray-images-local-viewers-and-clinical-ai), [image privacy](knowledge/30_PRIVATE_IMAGES_GENETICS_AND_ACTIVITY.md#photos-and-imaging), [operations](knowledge/clinical/OPERATIONS.md), [perioperative care](knowledge/clinical/PERIOPERATIVE.md), [life after organ removal](knowledge/clinical/AFTER_SURGERY.md) |
| Birth to 59 months | [Growth and preventive care](knowledge/clinical/PEDIATRIC_CARE.md), [illness and procedures](knowledge/clinical/PEDIATRICS.md), [fontanelles and head growth](knowledge/clinical/FONTANELS.md), [cranial ultrasound](knowledge/clinical/PEDIATRIC_NEUROSONOGRAPHY.md) |
| Daily life | [Everyday health and prevention](knowledge/00_INDEX.md#everyday-health-and-prevention), [common concerns](knowledge/41_EVERYDAY_HEALTH_NOTES.md), [weekly activity](knowledge/clinical/WEEKLY_ACTIVITY.md), [choosing a sport](knowledge/clinical/CHOOSING_ACTIVITIES.md), [yoga](knowledge/clinical/YOGA.md), [habit formation](knowledge/clinical/HABITS.md), [dependence](knowledge/clinical/HARMFUL_HABITS.md) |
| Prevention and ageing | [Shared decisions](knowledge/29_PREVENTION_NUTRITION_AND_SHARED_DECISIONS.md), [longevity evidence](knowledge/57_LONGEVITY_AND_PREVENTION.md), [human studies](knowledge/longevity/50_RESEARCH_UPDATE.md), [study plan](docs/longevity-study-plan.md), [annotated bibliography](docs/longevity-bibliography.md) |
| Research | [Open journals and references](knowledge/clinical/OPEN_SOURCES.md), [appraising trials](knowledge/clinical/JOURNAL_APPRAISAL.md), [verifying sources](knowledge/clinical/VERIFY_EVIDENCE.md), [access limits](docs/evidence-access.md), [communicating risk](knowledge/32_RISK_COMMUNICATION.md) |

## Skills

Ask a question directly. For example, “What could explain these symptoms, what can I check at home, and when do I need care?” Use [the routing guide](knowledge/35_UNIFIED_HEALTH_AND_PSYCHOLOGY.md) for questions spanning medicine and psychology.

| Skill | Use it for |
|---|---|
| `health-first-aid` | Immediate actions in a suspected emergency |
| `health-explain` | Possible causes, urgency, self-care, lab results and vaccines |
| [`health-allergology`](skills/health-allergology/SKILL.md) | Allergy tests, referral, rhinitis medicines and Serbian labels |
| `health-medicine-info` | Ingredients, formulations, interactions and label checks |
| `health-mental-health` | Psychiatric symptoms, medicines and clinician questions |
| `health-family-care` | Young children, pregnancy, reproductive health and rehabilitation |
| `health-prevention` | Screening, healthy ageing, shared decisions and accurate insurance information |
| `health-nutrition` | Food diaries, nutrient estimates and diet quality |
| `health-care-navigation` | Local services, travel and insurance assistance |
| `health-history-intake` | [Full history form](docs/history-questionnaire.md), [guided interview](docs/history-interview.md), updates and optional private import |
| `health-record-design` | Blank forms, source tracking and medicine reconciliation |
| `health-record-import` | Authorized imports, corrections, history and charts |
| `health-research` | Guidelines, studies and systematic reviews |
| `health-feedback` | Problems, ideas, missing topics and prompt proposals |
| `health-contribute` | Evidence updates for maintainer review |
| `psyops-dialogue` | Supportive adult conversation |
| `psyops-cbt-act-mct` | Optional CBT, ACT and MCT self-help |
| `psyops-relationships` | Boundaries, consent and shared conversations |
| `psyops-sport` | Sport and motorsport preparation |
| `psyops-research` | Psychology and sport research |
| `psyops-private-records` | Separately authorized psychological notes |

## Keep a private medical history

Share only essential details in an authorized conversation. Keep real cases out of public files, issues, pull requests, logs and searches. The plugin connects no account and runs no patient database. Read the [knowledge policy](knowledge/00_KNOWLEDGE_POLICY.md), [privacy rules](PRIVACY.md) and [security guidance](SECURITY.md).

1. [Choose private storage](docs/private-archive-setup.md). Read existing settings first. For new archives default to a [JSON file ledger](knowledge/FILE_LEDGER.md) with originals stored separately. SQLite and Sheets remain options using the same [row contract](knowledge/archive_tables.json). Keep psychological journals separate. Only an explicitly selected summary may appear in a medical view.
2. [Import documents](knowledge/20_PRIVATE_DOCUMENT_IMPORT_AND_HISTORY.md). Link each fact to its source and page. Keep uncertain readings pending. Record orders separately from reported use. Without safe ledger access, use [a private inbox](knowledge/36_PRIVATE_INTAKE_QUEUE.md). Queued files still need review.
3. [Verify each update](knowledge/24_INCREMENTAL_ARCHIVE_SAVES.md). Check the saved rows before refreshing [reader views](knowledge/21_READABLE_ARCHIVE_VIEWS.md). A saved supplement alone does not confirm import. The sync planner neither uploads files nor locks remote storage.
4. Review [lab identity and corrections](knowledge/22_LAB_IDENTITY_AND_FEEDBACK.md), [graphs and clinical interpretation](knowledge/25_LAB_GRAPHS_AND_HEALTH_REVIEW.md), [blood pressure](knowledge/38_BLOOD_PRESSURE_AND_MEASUREMENT.md) and [medicine timelines](knowledge/23_MEDICATION_TIMELINES_AND_ARCHIVE_DEFAULTS.md). Current use requires dated confirmation.

### Genetic provider exports

[MyHeritage and Genotek intake](knowledge/33_GENETIC_PROVIDER_IMPORT.md) separates reports, genealogy and raw calls. The local helper stages supported CSV, TSV and single-sample text VCF files in a separate SQLite dataset. Check headers first. It cannot process FASTQ or CRAM.

The [analysis guide](docs/genetic-analysis-workflow.md) covers local ClinVar and ClinGen data, annotation comparisons and reviewed summaries. Gene evidence alone cannot classify a variant. A [transfer plan](knowledge/37_GENETIC_EVIDENCE_SOURCES_AND_CONSENT.md) grants no consent and sends no data. See [private data boundaries](knowledge/30_PRIVATE_IMAGES_GENETICS_AND_ACTIVITY.md).

## Suggest an improvement

[Suggest an improvement](https://github.com/Osintsevse/health-evidence-companion/issues/new/choose) using the [feedback guide](docs/feedback.md). Use public sources or clearly fictional examples. A draft needs no GitHub access. See the [code of conduct](CODE_OF_CONDUCT.md) and [accessibility statement](ACCESSIBILITY.md).

## Extend the project

Follow the [contribution workflow](docs/contribution-workflow.md) and [rules](CONTRIBUTING.md). Submission requires authorized GitHub access. Otherwise prepare an evidence card and a pull request draft. `@Osintsevse` reviews proposals. Contributors do not approve or merge their own work.

- **Where to start** — [Clinical routing](knowledge/26_CLINICAL_ROUTING_AND_SCOPE.md), [specialty and life-stage guidance](knowledge/28_SPECIALTY_AND_LIFE_STAGE_ROUTING.md), [foundational concepts](knowledge/27_FOUNDATIONS_AND_LEARNING_INDEX.md), [broad learning map](knowledge/40_BROAD_HEALTH_LEARNING_MAP.md).
- **How to check evidence** — [Reasoning](knowledge/39_GROUNDED_REASONING.md), [textbook workflow](docs/textbook-workflow.md), [learning programme](docs/learning-programme.md), [question cards](knowledge/42_STUDIED_QUESTIONS.md), [source maintenance](knowledge/31_SOURCE_MAINTENANCE.md), [source catalog](knowledge/source-catalog.json).
- **Reviews** — [Validation](docs/validation.md), [coverage](docs/knowledge-expansion-2026-10-08.md), [foundations](docs/grounded-knowledge-review.md), [everyday health](docs/everyday-health-review-2026-11.md), [adult care](docs/adult-evidence-review.md), [pediatrics](docs/pediatrics-under-five-review.md), [pediatric replies](docs/pediatrics-under-five-forward-checks.md), [neurosonography](docs/pediatric-neurosonography-review.md).

MIT covers original material. External sources retain their rights. The plugin excludes textbook collections, third-party interaction datasets, model weights and the optional DrugBank example. See [NOTICE](NOTICE.md).

## Build and release

Use Python 3.11+ with SQLite FTS5 for the core checks.

```sh
python3 scripts/update_registry.py
python3 scripts/update_clinical_index.py
python3 scripts/generate_archive_templates.py --check
python3 scripts/sync_references.py
python3 scripts/sync_platforms.py
python3 scripts/validate.py
python3 scripts/evaluate_knowledge_search.py --root . --cases evals/knowledge-search-cases.json --validate-only
python3 -m unittest discover -s tests -v
python3 -m unittest discover -s examples/drugbank -v
python3 scripts/build.py
```

Run `python3 scripts/source_review.py --domain all --as-of YYYY-MM-DD --interval-days 90` with the review date to list sources due for review. This offline command leaves reading dates unchanged.

CI checks structure and behavior. It cannot establish clinical accuracy. The release workflow publishes archives, checksums and setup files from `main`. See [maintainer setup](docs/maintainer-setup.md) and [distribution boundaries](docs/publication.md).
