# Installation and updates

Follow [manual quick setup](quick-start.md) and use the [setup prompt](setup-prompt.txt). Choose a personal copy, an admin-managed workspace or [local skills](platforms.md) according to your host's permissions. Stop if the host rejects this use. A ZIP cannot grant access or override policy.

## Which download to use

| File | Purpose |
|---|---|
| [Latest ChatGPT plugin ZIP](https://github.com/Osintsevse/health-evidence-companion/releases/latest/download/health-evidence-companion-chatgpt-plugin.zip) | Install or share the latest release. The ZIP has `plugin.json` at its root. |
| `health-evidence-companion-claude-skills.zip` | Extract and upload individual skills in Claude. See [platform setup](platforms.md). |
| `SHA256SUMS.txt` and build report | Verify a download and inspect the build. |
| `-source.zip` and GitHub source archives | Inspect or contribute code. |

[GitHub Actions](https://github.com/Osintsevse/health-evidence-companion/actions) shows checks on proposed changes. Download published packages from Releases. A skill's `SKILL.md` and UI metadata describe the skill.

## Updates and contributions

Update personal copies manually. In ChatGPT on the web use **Plugins → Installed → Health Evidence Companion → Edit** where available. Upload the latest plugin ZIP, save and check the version, references and a sample response in a fresh chat. See [agent setup](agent-setup.md) and [optional release checks](release-check.md). A workspace tag stays fixed. Branch sync depends on admin settings. For standalone PsyOps, read [combined-package migration](unification.md). No installation moves private records.

Follow the [contribution workflow](contribution-workflow.md) for research proposals. GitHub write access, installation and private data access require separate permissions. A pull request does not establish approval or clinical validity.

Guidance checked 2026-10-07 — [Build plugins](https://learn.chatgpt.com/docs/build-plugins), [Plugins](https://learn.chatgpt.com/docs/plugins), [GitHub workspace import](https://learn.chatgpt.com/docs/enterprise/plugin-management), [Local skills](https://learn.chatgpt.com/docs/build-skills).
