# Health and PsyOps packages

## PsyOps for ChatGPT Projects

From Health 0.15.0, extract [psyops-chatgpt-project.zip](https://github.com/Osintsevse/health-evidence-companion/releases/latest/download/psyops-chatgpt-project.zip) and follow `START_HERE.md`. Upload only `PROJECT_KNOWLEDGE.md` and `SOURCE_REGISTER.json`. Copy `PROJECT_INSTRUCTIONS.md` into the project instructions. The ZIP does not install a plugin or move private files.

## Private archives in Codex and Claude

Installation grants no account, file or Drive access. For private records, use a host that can access the files and destination you authorize. Local helpers require Python. Image previews can use Pillow. Use the host's PDF and spreadsheet tools where available. The optional Artifact Tool adapter may be unavailable in Claude.

## Codex CLI and desktop

```sh
codex plugin marketplace add Osintsevse/health-evidence-companion
codex plugin add health-evidence-companion@health-evidence-companion-community
```

Restart the desktop app after local changes. The marketplace catalog and Codex manifest point to the same root package. To install skills only, copy each complete skill folder into the project's `.agents/skills/` or your `~/.agents/skills/`. Keep references, assets, scripts and existing unrelated skills. See [manual setup](quick-start.md) for workspace import.

[OpenAI plugin packaging](https://developers.openai.com/plugins/build/plugins) · [Codex local skills](https://learn.chatgpt.com/docs/build-skills)

## Claude Code

```sh
claude plugin marketplace add Osintsevse/health-evidence-companion
claude plugin install health-evidence-companion@health-evidence-companion-community
```

To test a local checkout or extracted plugin, run `claude --plugin-dir /absolute/path/to/health-evidence-companion`. Invoke `/health-evidence-companion:health-record-import` or describe the task. The Claude manifest uses the root `skills/` directory.

[Claude plugin overview](https://code.claude.com/docs/en/plugins) · [marketplaces](https://code.claude.com/docs/en/plugin-marketplaces) · [manifest reference](https://code.claude.com/docs/en/plugins-reference)

## Claude chat and Cowork

Extract `health-evidence-companion-claude-skills.zip`. Under **Customize > Skills > Create skill > Upload a skill**, upload the individual ZIPs you need. For archives, start with `health-record-import.zip` and `health-record-design.zip`. Each contains a complete skill. The outer ZIP holds the collection.

[Use skills in Claude](https://support.claude.com/en/articles/12512180-use-skills-in-claude) · [custom skill ZIP layout](https://support.claude.com/en/articles/12512198-how-to-create-custom-skills)

## First archive request and updates

“Organize these reports in my existing private archive at [location]. Keep the originals and source links. Create reader views, a medicine timeline and a clarification page.”

Modules 20–23 describe a single ledger, dated facts, original values, uncertainties, corrections and separate records for prescriptions and actual use. Reader views include lab results by date, diagnoses, allergies, medicines, previews and confirmed answers. Preserve the owner's layout. Report missing access or failed writes without switching destinations.

Installation grants no file or Drive access and starts no storage or background service. Check the installed version after updates. Before replacing standalone PsyOps, read [combined-package migration](unification.md).

Test each host with fictional data. Include an uncertain result, an order with no use evidence, a reported dose and an accepted unknown answer. Confirm the reader keeps these distinctions and shows the sources. Keep personal records out of public tests.

Host guidance was checked on 2026-10-08. Features and permissions vary. Local package checks cannot confirm installation in another account or workspace.
