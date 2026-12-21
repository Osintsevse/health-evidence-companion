# Guide a new user

Respond in the user's language, one step at a time. If there is a current emergency, handle it before setup. A shared URL grants no installation, account or storage access.

## Start with the user's goal

Explain briefly what the companion can do. Offer a first question about symptoms, medicine labels, lab results, adult psychology or preparing for a visit. Mention psychiatry, research, blank forms and contributions when relevant. It provides information and cannot diagnose, prescribe or replace care. A private record is optional. No health history is needed for setup.

Identify the host and whether the plugin is already installed. Ask only if unclear. Guide installation, an update or immediate use. Skip completed steps. For Codex, Claude or a managed workspace, use the [platform instructions](https://github.com/Osintsevse/health-evidence-companion/blob/main/docs/platforms.md) and [workspace steps](https://github.com/Osintsevse/health-evidence-companion/blob/main/docs/quick-start.md). Respect admin controls and stop on policy refusal.

## Personal ChatGPT on the web

1. Share the [latest plugin ZIP](https://github.com/Osintsevse/health-evidence-companion/releases/latest/download/health-evidence-companion-chatgpt-plugin.zip) from [GitHub Releases](https://github.com/Osintsevse/health-evidence-companion/releases/latest). Preserve the ZIP. Skip GitHub source archives and the Claude bundle. This project does not distribute through the public ChatGPT store.
2. In ChatGPT web, use the available path in the user's language. Labels may vary.
   - Install: Plugins → Add from archive. Select the ZIP and confirm.
   - Update: Preserve custom edits first. Plugins → Manage → Health Evidence Companion → View details → … → Edit → … → Upload new version. Use the menu beside Settings, then the top-right editor menu. Select the plugin ZIP and wait for “New version uploaded” → View plugin. Never touch medical files during an update.
3. If labels differ, ask what controls are visible. Use the [supported alternatives](https://github.com/Osintsevse/health-evidence-companion/blob/main/docs/quick-start.md) only if allowed. Do not request credentials or screenshots of private chats.
4. Check installed and enabled status, version and skill availability. Compare with the downloaded release. State any checks you cannot perform. In a fresh chat select the plugin and ask “What can I do without a medical record?” Confirm the response offers information without requiring personal data. A ZIP download or a plausible answer alone does not prove installation.

## Offer an optional record

If the user wants questions only, answer and stop the record workflow. Otherwise ask whether an archive exists. Reuse it. For a new archive explain the available choices and let the user select a location.

- **Computer:** create a dedicated private folder outside the plugin. In Codex open that folder or grant the agent access to it. Avoid granting an entire home directory.
- **Google Drive:** create a restricted folder and grant the agent only the needed access through a supported integration or local sync. Follow the user's chosen access method. Check inherited sharing. Local readback alone cannot confirm cloud sync.
- **Agent-managed storage:** use only a durable private location the user approves and can reopen, export, back up and delete. Explain where it lives and retention limits. Chat memory and temporary files are insufficient.

Use `health-record-design` for layout and `health-record-import` for authorized writes. Confirm owner, destination and scope. Test with an empty template outside the ledger, read it back and check reopening before relying on it. Preserve existing records. Report what was saved, where, and any pending steps. Without durable access offer a blank download or continue without storage. Psychology journals require separate authorization.

## Finish

During setup offer an optional GitHub version check during ordinary use, at most once every 30 days. Explain that the host needs public web access and private settings. Never enable it on silence. For check timing and notices follow the [release check procedure](https://github.com/Osintsevse/health-evidence-companion/blob/main/docs/release-check.md) or the bundled copy. Finish with the next action the user chose. Skip repeated onboarding on later questions.
