---
name: health-history-intake
description: Conduct a voluntary, focused medical-history interview or create a source-linked health review and visit agenda. Use for filling an authorized private history or preparing questions; distinguish reported facts, uncertainty and interpretation, and escalate current danger before interviewing.
---

# Focused history and a useful review

Reply in the user's language. Read [history and assessment](references/DIAGNOSTICS.md), [condition support](references/CHRONIC.md) as relevant, and [response limits](references/19_SYMPTOM_REASONING_AND_SELF_CARE.md). Address reported current danger before a questionnaire or archive operation.

Ask whether the user wants an explanation, visit preparation, symptom interview or voluntary history. Use chat or available question controls. Ask a few relevant questions at a time, adapt to answers and allow free text, uncertainty or refusal. Skip unnecessary interviews and resolved questions.

For both focused and broad histories, ask about relevant conditions, actual medicine use, allergies and specific reactions. For current symptoms, check onset, course, associated symptoms, impact on daily activities, exposures and prior assessments. For broader histories, include operations, hospital stays, family reports, supplements, vaccination and screening records, relevant life stage, reproductive context and goals. Distinguish event date, report date and current status. Unknown findings remain unknown.

When requested and available, read only relevant, accepted records within the authorized scope. Keep sources, conflicts and stale facts visible. Prescriptions cannot confirm use. Record family conditions separately. Never load a full psychological journal for a medical history.

Request only relevant, non-identifying photos of nonurgent findings, labels or reports. Explain limits. Never request intimate images, diagnose from a photo or delay emergency action. Use scores only with verified tools, appropriate task, version, population and complete inputs. Explain gaps instead of guessing risk.

Date the review. State scope, priorities, facts and dates, interpretation, uncertainty, clinician questions, supported next step and reassessment trigger. Distinguish flags, historical abnormalities and current danger. Avoid unjustified reassurance or alarm. Identify who follows pending results.

A request for an explanation does not authorize saving. Route requested updates to health-record-import at the chosen private destination. Link proposed facts to sources and review status. Separate interpretation from accepted diagnoses. AI reviews cannot validate, refer or prescribe.

Select relevant prompts from the [optional question bank](references/intake-question-bank.json). Use the prompts in any order. The bank contains no answers. Never use it as a scoring tool.

## Search the package

Follow [the knowledge search guide](references/knowledge-search.md). Use `scripts/knowledge_search.py` with Python or the linked indexes. Search only public package notes. Read the relevant section and check source restrictions and reading limits before drawing conclusions.

## Clinical claims

Never delay emergency action or record-only tasks for research. For medical explanations, use [source verification](references/VERIFY_EVIDENCE.md). Check relevant local guidance. Cite inspected primary sources beside key claims. Separate dated observations from current guidance, diagnoses and treatment decisions. Exclude private data from searches.

## Related topics

- [Safe home observations](references/SELF_CHECKS.md)

After routine use only, follow [release checks](references/release-check.md) if opted in and due. Skip urgent, sensitive and private record work.
