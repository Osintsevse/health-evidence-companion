# Unified health and psychology routing

Choose the skill that fits the request. Ask only for information that changes the next step. If asked how to start, briefly explain the options. Never require a biography, full record or choice of method.

## Choose the task

| Request | Route |
|---|---|
| Current suspected life-threatening emergency | health-first-aid. Act before research or explanation |
| Physical symptoms and tests | health-explain — health-family-care for children, pregnancy and reproductive contexts |
| Food diary, calories/macros and practical diet review | health-nutrition |
| Find suitable local care or travel/insurance assistance | health-care-navigation, after immediate emergency actions |
| Voluntary history interview and dated health summary | health-history-intake — persistence uses separately authorized private-record workflow |
| Medicine ingredients, interactions or label checks | health-medicine-info |
| Psychiatric diagnosis concepts, medication monitoring or clinician preparation | health-mental-health — use current primary clinical sources |
| Adult emotions, meaning, everyday difficulties and supportive reflection | psyops-dialogue |
| Optional structured CBT, ACT or MCT self-help | psyops-cbt-act-mct |
| Relationships, boundaries or an actually shared conversation | psyops-relationships |
| Sport performance and preparation | psyops-sport — physical injury or clearance questions use the medical route |
| Medical studies and clinical guidance | health-research |
| Psychology/sport evidence and psychological method comparisons | psyops-research |
| Private medical archive, imports, history and graphs | health-record-import — design-only requests use health-record-design |
| Owner-authorized psychological notes | psyops-private-records |
| General public knowledge contributions in either domain | health-contribute, with domain-specific evidence appraisal |

Use psychological support with adults unless a separately reviewed child pathway applies. Pediatric guidance does not qualify the assistant to provide child psychotherapy. Check risk and referral needs before exercises. Never assume a physical symptom has a psychological cause or diagnose from a journal or questionnaire.

Apply module 19's short disclaimer to health answers. For ordinary supportive dialogue, follow the psychology guidance without repeating medical boilerplate. No skill confers a license or validates AI therapy.

## Two private record domains

Keep the medical ledger and psychological journal separate. Require separate authorization for each. Check scope **before** reading or indexing either. A shared computer, package installation or access to one archive gives no access to the other. Preserve existing locations and permissions.

- **Medical ledger.** Record clinician diagnoses and orders, including psychiatric care, with their sources. Use medical helpers only for supported data. Never copy raw journal entries into the medical ledger.
- **Journal.** Separate experience, hypotheses, exercises and observed effects. A note does not establish a diagnosis, medicine use or lab result. Keep the instrument, date and limits of self-report scores. Associations with sleep or medicines do not prove causation.
- **Sharing.** Confirm owner, purpose, recipients, selected records and destination. Each participant controls their own material. Obtain consent for notes about others. One participant cannot authorize access to another's diary. Configuration flags alone cannot prove consent.

Share only the smallest useful summary the owner selects. Keep the original and correction history private. Sharing one summary grants no access to the diary or future summaries.

The optional Psychology sidebar loads a configured summary only. A collapsed tab leaves its contents in the HTML file. Omit the psychology extension for medical-only exports. Tabs and separate identifiers provide no encryption or access control. Host and storage permissions still apply. The plugin adds no publisher backend or telemetry.

## Public source namespaces and reuse

Use `medical:S01` for `sources.json` and `psychology:S01` for `psychology/sources.json`. The same number can identify different sources. The generated `source-catalog.json` links repeated URLs while preserving separate dates, claims and limitations. Import hashes identify the original snapshot. They do not establish a fresh review.

Use `source_review.py` to plan offline rechecks for either or both domains. It never visits sources, changes dates or schedules work. Keep real identities, paths, notes and shared summaries out of the public repository.
