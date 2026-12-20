# PsyOps installation and sharing

Health Evidence Companion maintains PsyOps. The old standalone plugin is deprecated.

## ChatGPT Project

1. Download [psyops-chatgpt-project.zip](https://github.com/Osintsevse/health-evidence-companion/releases/latest/download/psyops-chatgpt-project.zip) from a [Health release](https://github.com/Osintsevse/health-evidence-companion/releases) starting with 0.15.0. Extract the ZIP.
2. Follow [START_HERE.md](../psyops-project/START_HERE.md). Upload `PROJECT_KNOWLEDGE.md` and `SOURCE_REGISTER.json` to a project.
3. Copy [PROJECT_INSTRUCTIONS.md](../psyops-project/PROJECT_INSTRUCTIONS.md) into the project instructions. Check the version in the knowledge file. Replace all three together when updating.

Use the package only where your host permits it. The files are in English. Replies follow the user's language or stated preference. A GitHub link alone cannot create a project.

Share only general files. Check permissions and memory settings. Keep personal journals, results and links separate. Instructions cannot isolate data or grant Drive access. See [Projects documentation](https://learn.chatgpt.com/docs/projects).

## Plugin and skills

For all six PsyOps skills, follow [Health setup](../quick-start.md) and [migration guidance](../unification.md). You can also install individual skills where supported. Verify your installation before disabling an older copy. The package requires no personal archive, paid provider, MCP server or API key. See [plugin packaging](https://developers.openai.com/plugins/build/plugins).

## Maintenance

Edit the English modules and source register in `knowledge/psychology/`. Keep the user's language preference in both skills and Project instructions. Run `python scripts/sync_references.py`, then [validate, test and build](../../README.md). The build generates the Project ZIP and checksums in `dist/`. A release does not update installed copies or monitor new literature.
