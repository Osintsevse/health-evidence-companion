# Set up Health Evidence Companion

Send your agent [this repository](https://github.com/Osintsevse/health-evidence-companion) and ask it to guide you in your language using the [agent setup guide](https://github.com/Osintsevse/health-evidence-companion/blob/main/docs/agent-setup.md). You can start without a medical record.

**[Download latest ChatGPT plugin ZIP](https://github.com/Osintsevse/health-evidence-companion/releases/latest/download/health-evidence-companion-chatgpt-plugin.zip)** · [Releases](https://github.com/Osintsevse/health-evidence-companion/releases) · [Setup prompt](https://github.com/Osintsevse/health-evidence-companion/blob/main/docs/setup-prompt.txt)

The plugin answers in your language. A supported browser installation needs no local server, Codex, Python or medical API key. Host features and policies vary. If the host rejects the medical use, stop. Do not remove safeguards or change installation methods to bypass a refusal.

## Personal ChatGPT copy

1. Use the latest GitHub release. This project is outside the public ChatGPT store. Download `health-evidence-companion-chatgpt-plugin.zip` and leave it zipped. Avoid the source archives.
2. Open ChatGPT on the web. Look near the upper left for **Plugins → Add from archive**. If available, choose the ZIP and confirm. Names and permissions vary.
3. If ZIP import is unavailable and Plugin Creator is allowed, select it with `@`, attach the ZIP and send the setup prompt above. If it cannot read the ZIP, supply the requested extracted skills and references.
4. Check the installed version, skill list, links, safety and privacy instructions. In a new chat select Health Evidence Companion and ask “What can I do without a medical record?”

A host may omit files during import. We have not tested installation in a separate personal account or workspace.

## Workspace import

Where available, an admin can use **Admin > Plugins > Add > Import marketplace**. Enter `https://github.com/Osintsevse/health-evidence-companion` and leave the root path blank. The catalog is `.agents/plugins/marketplace.json`. Choose a release tag for a fixed version or `main` for supported sync. Review findings and assign roles. GitHub account access requires separate permission.

## If plugin creation is unavailable

Where permitted, use the relevant general modules, policies and source map as Project references. File limits and citation support vary. This does not install a plugin. For local skills or Claude, see [platform setup](https://github.com/Osintsevse/health-evidence-companion/blob/main/docs/platforms.md).

## Updating and privacy

Preserve custom edits and download the latest plugin ZIP above. In ChatGPT on the web, labels and permissions may vary.

1. Open **Plugins → Manage → Health Evidence Companion → View details**.
2. On the plugin page, open **…** next to **Settings** and choose **Edit**.
3. In the editor, open **…** at the top right beside **Save and publish** and choose **Upload new version**.
4. Select or drop `health-evidence-companion-chatgpt-plugin.zip` without unpacking it. Wait for **New version uploaded**, then select **View plugin**.
5. Compare the installed version with the release and repeat the checks in step 4 of **Personal ChatGPT copy**.

If the upload option is missing, use the allowed editing workflow or ask the workspace admin. Never upload your medical folder as part of an update.

You can ask your agent to check GitHub during ordinary use up to once every 30 days. This needs web access and durable private preferences. Say “Stop checking for updates” to opt out. Otherwise ask “Check for a new Health Evidence Companion release now.” There is no background service or automatic personal installation. Workspace sync is separate. Read the [PsyOps migration guide](https://github.com/Osintsevse/health-evidence-companion/blob/main/docs/unification.md) before disabling a standalone copy.

Share only necessary, non-identifying details in an authorized conversation. Never put real cases in public reports, code or searches. Follow [private archive setup](https://github.com/Osintsevse/health-evidence-companion/blob/main/docs/private-archive-setup.md) for personal records. Installation grants no storage access. Health replies include a short disclaimer and cannot confirm diagnoses or change prescriptions.

See [Build plugins](https://learn.chatgpt.com/docs/build-plugins), [Plugins](https://learn.chatgpt.com/docs/plugins), [Workspace GitHub import](https://learn.chatgpt.com/docs/enterprise/plugin-management) and [Local skills](https://learn.chatgpt.com/docs/build-skills). The ZIP steps describe an available interface variant. OpenAI's guides do not guarantee those controls on every account.
