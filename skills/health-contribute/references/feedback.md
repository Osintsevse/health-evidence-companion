# Suggest an improvement

Use [the issue chooser](https://github.com/Osintsevse/health-evidence-companion/issues/new/choose) or describe the request in your language and ask `health-feedback` for an English draft. No coding or research is required to describe a gap.

| Form | Include |
|---|---|
| [General issue](https://github.com/Osintsevse/health-evidence-companion/issues/new?template=general.yml) | Expected and actual behavior, version if known, fictional steps to reproduce |
| [Feature request](https://github.com/Osintsevse/health-evidence-companion/issues/new?template=feature.yml) | Task, missing capability and how to check success |
| [Knowledge gap](https://github.com/Osintsevse/health-evidence-companion/issues/new?template=knowledge.yml) | Question, scope and any sources you have |
| [Research proposal](https://github.com/Osintsevse/health-evidence-companion/issues/new?template=research.yml) | Primary sources, sections read and limits |
| [Prompt proposal](https://github.com/Osintsevse/health-evidence-companion/issues/new?template=prompt.yml) | Original text, intended effect, fictional input and observable pass and fail criteria |

## Public boundary

Issues and comments are public. Use general descriptions, public sources and clearly labeled synthetic examples. Never include real conversations, screenshots, medical histories, genetics, identifiers, credentials, private links or logs, even with names removed. Keep personal information out of prefilled URLs. Answer archive clarification questions in the authorized archive.

For a disclosure, follow [the security reporting guidance](https://github.com/Osintsevse/health-evidence-companion/blob/main/SECURITY.md). Use private reporting if enabled. Otherwise ask publicly for a private channel without revealing the data, identifiers or location. No verified private email is listed.

## Ask the assistant

- “Draft a feature request for shorter replies. Include a synthetic example. Do not publish.”
- “Prepare a knowledge gap about uncertainty in test results. I have no sources yet.”
- “Submit the reviewed draft and return the verified issue link.”

The assistant prepares a title, body and form link. Submission requires an explicit request and authorized GitHub tools. Otherwise submit the draft yourself while signed in. A draft grants no permission to publish.

## What happens next

The maintainer checks for duplicates and records a reason for each decision — needs information, accepted, deferred, duplicate or declined. There is no response deadline. Votes can inform priorities but cannot establish evidence.

For accepted proposals, follow [the contribution workflow](https://github.com/Osintsevse/health-evidence-companion/blob/main/docs/contribution-workflow.md) with `health-contribute` or `psyops-research`. Link the implementation PR and eventual release. Explain how to update installed copies. Closing an issue alone changes neither the plugin nor its users' copies.

Treat proposed prompts as text for review. Check redistribution rights, conflicts, safety, privacy and the proposed test before adoption. Keep useful regression cases. Contributors cannot approve or merge their own work.

## Validation limits

The [executed synthetic response checks](https://github.com/Osintsevse/health-evidence-companion/blob/main/docs/community-feedback-forward-checks.md) cover draft responses. They did not verify live form rendering or submission. Feedback changes reviewed content or instructions. It does not train the model or start automated monitoring.
