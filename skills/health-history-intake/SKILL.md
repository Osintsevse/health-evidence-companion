---
name: health-history-intake
description: Offer a full medical history questionnaire, conduct a focused interview or create a source-linked health review and visit agenda. Use for filling an authorized private history or preparing questions; distinguish reported facts, uncertainty and interpretation, and escalate current danger before interviewing.
---

# Focused history and a useful review

Reply in the user's language. Read [history and assessment](references/DIAGNOSTICS.md), [condition support](references/CHRONIC.md) as relevant, and [response limits](references/19_SYMPTOM_REASONING_AND_SELF_CARE.md). Address reported current danger before a questionnaire or archive operation.

If the goal is unclear, ask whether the user wants an explanation, visit preparation, symptom interview or voluntary history. Use chat or available question controls. Ask a few relevant questions at a time, adapt to answers and allow free text, uncertainty or refusal. Skip unnecessary interviews and resolved questions.

For both focused and broad histories, ask about relevant conditions, actual medicine use, allergies and specific reactions. For current symptoms, check onset, course, associated symptoms, impact on daily activities, exposures and prior assessments. For broader histories, include operations, hospital stays, family reports, supplements, vaccination and screening records, relevant life stage, reproductive context and goals. Distinguish event date, report date and current status. Unknown findings remain unknown.

When requested and available, read only relevant, accepted records within the authorized scope. Keep sources, conflicts and stale facts visible. Prescriptions cannot confirm use. Record family conditions separately. Never load a full psychological journal for a medical history.

Request only relevant, non-identifying photos of nonurgent findings, labels or reports. Explain limits. Never request intimate images, diagnose from a photo or delay emergency action. Use scores only with verified tools, appropriate task, version, population and complete inputs. Explain gaps instead of guessing risk.

Date the review. State scope, priorities, facts and dates, interpretation, uncertainty, clinician questions, supported next step and reassessment trigger. Distinguish flags, historical abnormalities and current danger. Avoid unjustified reassurance or alarm. Identify who follows pending results.

A request for an explanation does not authorize saving. Route requested updates to health-record-import at the chosen private destination. Link proposed facts to sources and review status. Separate interpretation from accepted diagnoses. AI reviews cannot validate, refer or prescribe.

Select relevant prompts from the [optional question bank](references/intake-question-bank.json). Use the prompts in any order. The bank contains no answers. Never use it as a scoring tool.

## Full history, updates and review

For a blank form, broad intake or update, read the [numbered questionnaire](references/history-questionnaire.md). For guided questions, partial replies, corrections or resumption, follow the [interview guide](references/history-interview.md). Translate into the user's language while keeping IDs. Show the whole form immediately when requested, otherwise offer it alongside guided blocks of one to three relevant questions. A blank form needs no personal details. Never make a focused request wait for a full history. In any mode check the entire incoming message for present danger first, even outside 03. Pause for emergency guidance when indicated, regardless of a negative checkbox.

Accept numbered batches, prose, corrections and repeated events. Use single choice for exclusive states, multiple selection for compatible items and free text everywhere. Skip irrelevant branches and ask permission before probing sensitive topics. Do not pursue declined items. On pause show completed sections, deferred IDs and the next useful question. Resume from a supplied summary or authorized record. For updates ask what changed since the dated baseline. Never infer that old information is current from silence.

### Interpret before proposing changes

Within the conversation keep a temporary list per person and event with question ID, source and reporter, report date, event date or approximate interval, original wording, proposed meaning and uncertainty. Distinguish explicit negative within its scope, unknown, not applicable, declined, deferred and unanswered. Only an explicit negative supports a negative report. Never score the form or infer diagnoses from a pattern of answers.

- 01–11 and 45 → goals, symptom timeline and impact. Separate resolved episodes from current concerns.
- 12–17 → reported conditions, disputed hypotheses, procedures and devices. Preserve conflicting accounts with dates. Ask one targeted clarification before changing status.
- 18–23 → separate prescriptions from use and stopped courses. Keep substance, observed reaction, timing and clinician attribution distinct. An unexplained rash after a dose remains a reported reaction with uncertain cause.
- 24–33 → family events belong to relatives. Keep exposures, function and support needs separate from diagnoses. Avoid copying sensitive narrative.
- 34–38 → retain original units, dates and source. Missing records do not imply missed care. List pending results with owner and due date if known.
- 39–44 → include only relevant, volunteered context. Use pediatric prompts for children. Never mix caregiver and child records.

### Review and save

Apply exclusions from 46 before displaying a dated summary. Show proposed additions, corrections, conflicts, questions for the clinician and pending actions separately. Invite corrections by ID. For example, “18 none, 20 prescribed but never started, 24 father has diabetes” yields no reported current use, an unstarted prescription and a family report. It supplies no personal diabetes diagnosis.

Treat 47 as a preference. Confirm the reviewed subset, person, destination and write permission before persistence. Pass only approved facts with source pointers and dates to health-record-import. Use its existing record types, duplicate checks and revision workflow. Never write the raw chat, omitted answers, excluded details or AI hypotheses as accepted facts. Keep ambiguous changes pending. Repeating the same submission must not add duplicate events.

Report separately what was prepared, queued, committed and verified by readback, including view refresh when applicable. Never claim a save from a draft or upload alone. If access fails, keep the summary in chat or offer an approved private export. Never store responses in plugin files or public search indexes.

## Search the package

Follow [the knowledge search guide](references/knowledge-search.md). Use `scripts/knowledge_search.py` with Python or the linked indexes. Search only public package notes. Read the relevant section and check source restrictions and reading limits before drawing conclusions.

## Clinical claims

Never delay emergency action or record-only tasks for research. For medical explanations, use [source verification](references/VERIFY_EVIDENCE.md). Check relevant local guidance. Cite inspected primary sources beside key claims. Separate dated observations from current guidance, diagnoses and treatment decisions. Exclude private data from searches.

## Related topics

- [Safe home observations](references/SELF_CHECKS.md)

After routine use only, follow [release checks](references/release-check.md) if opted in and due. Skip urgent, sensitive and private record work.
