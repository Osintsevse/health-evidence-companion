# Source-grounded reasoning

Reviewed 2026-10-17. Use this workflow to explain evidence. It cannot diagnose or establish clinical validity. Consult `EVIDENCE_METHODS.md` (installed as `evidence-methods.md`), `27_FOUNDATIONS_AND_LEARNING_INDEX.md`, the topic guide and the source-use policy.

## Match support to the question

| Question | Support to inspect | Inference to avoid |
|---|---|---|
| What does a concept mean? | Exact textbook edition and section or an authoritative educational source | Treating a definition or mechanism as evidence that an intervention works |
| What does a measurement show? | What was measured, how, in whom and under what conditions | Equating a proxy, positive test or observed behavior with the condition or process of interest |
| Does an intervention help? | Applicable current guidance and outcome-specific studies covering comparator, benefits, harms and uncertainty | Inferring benefit from plausibility, improvement without a comparator, or a surrogate alone |
| Does this apply here? | Age, anatomy, setting, formulation, baseline risk and relevant alternatives | Transferring an adult result to a newborn or a group average to an individual prediction |
| What can this source support? | Actual sections read, access limits, version and applicable rights | Treating a search hit, abstract, bibliography or recent retrieval date as full current appraisal |

## Construct an answer

1. For immediate danger, follow the emergency skill first. Otherwise identify the question and ask only for details that change the answer.
2. Separate reported observations, measurements, evidence and interpretation. Keep plausible alternatives when the evidence cannot distinguish them.
3. Match each consequential claim to a specific section. Textbooks can explain mechanisms. For diagnosis, treatment, dose and safety, check current applicable evidence. If access is missing or restricted, narrow the claim and say what remains unchecked.
4. Check for selection bias, confounding, measurement error, other mechanisms and population differences. State which explanations have evidence.
5. Explain in plain language the conclusion, confidence, practical limits and the observation or professional assessment that could resolve uncertainty. Never invent probabilities, causes or treatment advice.

## Bounded concept links

- Random sampling determines who enters a study. Random assignment determines which group they join. Neither guarantees the other.
- A task measures performance under specific conditions. Inferring a mental process needs further evidence.
- Innate and adaptive immunity interact. This alone cannot identify an individual's immune defect or justify treatment.
- Gestational age and birthweight measure different things. Neither determines the other or predicts individual risk on its own.
- Sensitization alone cannot confirm clinical allergy. The meaning of negative imaging depends on the condition.

## Source identity and learning status

Qualify cross-domain IDs as `medical:Snn` or `psychology:Snn`. An unqualified ID belongs to the document's domain. Distinguish metadata, abstracts, selected sections and full texts. State what you opened now and what the project previously recorded. Reading a card does not mean you read the cited paper. Update the reading record only for sections actually inspected.

Write an original summary with the question, scope, edition, section, reading date, uncertainty and recheck trigger. Never reconstruct chapters or copy protected figures and tables. Maintainer review is separate from technical tests. Editing notes neither trains a model nor proves better patient outcomes.

## Broad topic selection

Start with the [broad learning map](40_BROAD_HEALTH_LEARNING_MAP.md). For a medical question in a psychology conversation, use the relevant health skill. Read the complete section, continuing after truncated output. Check current primary evidence and report conflicts. Preserve the source type, date, corrections, country, age group, instrument and study population. State what was measured and what was modeled. A missing answer here cannot establish ineffectiveness or a recommendation against treatment.

Keep recommendation strength, certainty, population, endpoint and update date separate. A carried-forward recommendation may rely on older evidence. Never fill gaps in an unread guideline from memory. If a source review changes what a claim can support, correct the claim as well as the citation.

| Guide | Questions and limits |
|---|---|
| [Everyday health](41_EVERYDAY_HEALTH_NOTES.md) | Adult reflux, sleep habits, convergence insufficiency, scalp symptoms and bites |
| [Studied questions](42_STUDIED_QUESTIONS.md) | Statistical significance, test purpose, sleep and function, learning transfer, lab identity, blood pressure, neck and shoulder symptoms, massage, vision and scalp |
| [Evidence and life stages](43_EVIDENCE_SLEEP_AGEING_REPRODUCTIVE.md) | Mechanisms versus outcomes, measurement properties, sleep testing, ageing, dementia tools and endometriosis |
| [Labs, allergy and children](44_LABS_BP_ALLERGY_CHILDREN.md) | Reference intervals versus decision limits, blood pressure confirmation, sensitization, cold versus rhinitis, child feeding, development and urgency. See AR3 for supervised penicillin follow-up. |
| [Psychological methods](45_PSYCHOLOGICAL_METHODS_AND_OUTCOMES.md) | Adult therapy fit and separate symptom, function and harm outcomes |
| [Movement, vision and scalp](46_EXERCISE_VISION_AND_SCALP.md) | Exercise, device safety, screen symptoms and exact product labels |
| [Ticks and snakebite](47_TICKS_AND_SNAKEBITES.md) | Conflicting official removal advice, regional prevention and immediate actions |
| [Cells and kidneys](48_CELLULAR_AND_RENAL_FOUNDATIONS.md) | Adaptation, injury, tissue labels and renal estimates. A marker or simplified model alone cannot establish a diagnosis or treatment. |
| [Inflammation, energy and headache](49_INFLAMMATION_ENERGY_AND_HEADACHE.md) | Infection, regeneration, function, ATP, headache patterns and test purposes |
| [Measurements and models](50_MEASUREMENTS_MODELS_AND_TRANSFER.md) | Oxygen, carbon dioxide, acid-base measures, glucose, clearance, half-life and cognitive transfer. Sensitivity checks on observed participants cannot recover missing outcomes. |
| [Methods and follow-up](51_METHODS_POPULATIONS_AND_FOLLOWUP.md) | H. pylori testing and medicines, observed versus modeled outcomes, charts and age conventions. A software implementation cannot answer a different clinical question. |
| [Detection and attention](52_DETECTION_OUTCOMES_AND_ATTENTION.md) | Blood pressure detection versus program outcomes, attention tasks versus sport performance |
| [Diagnosis and treatment](53_TREATMENT_OUTCOMES_AND_DIAGNOSTIC_REASONING.md) | DX-E1 separates diagnostic probability, pathway validation and severity. PAIN-E1 compares acceptance and pain outcomes. |
| [Sleep strategies and iron](54_MODELS_STRATEGIES_AND_IRON_MARKERS.md) | SLEEP-D2 covers strategy outcomes versus test interchangeability. HAEM-D1 separates marker comparisons from individual diagnosis. |
| [Circulation, infection and pregnancy](55_VOLUME_INFECTION_AND_PREGNANCY.md) | VOLUME-F1, MICRO-D1 and MAT-F1 cover concentration versus circulation, microbial targets versus illness and gestational hemoglobin. Check sampling and stage. |
| [Bilirubin and puberty](56_BILIRUBIN_AND_PUBERTAL_DEVELOPMENT.md) | HEP-B1 and ADO-P1 cover bilirubin processing and fraction tests, pubertal signaling, growth and skeletal maturation. |
| [Social connection](psychology/35_SOCIAL_CONNECTION.md) | SOC-C1 distinguishes contact, loneliness and support in adults. Optional questions lack therapy validation. |

For paired measurements, sampling distributions and fitted averages, see STAT-F1, STAT-F4 and STAT-F5 in evidence methods. Check the analysis unit, standard error, model assumptions, supported range and missing data.
