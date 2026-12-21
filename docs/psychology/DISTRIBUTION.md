# PsyOps installation and sharing

Health Evidence Companion maintains PsyOps. The old standalone plugin is deprecated.

## Plugin and skills

For all six PsyOps skills, follow [Health setup](../quick-start.md) and [migration guidance](../unification.md). You can also install individual skills where supported. Verify your installation before disabling an older copy. The package requires no personal archive, paid provider, MCP server or API key. See [plugin packaging](https://developers.openai.com/plugins/build/plugins).

## Maintenance

Edit the English modules and source register in `knowledge/psychology/`. Keep the user's language preference in the skills. Run `python scripts/sync_references.py`, then [validate, test and build](../../README.md). The plugin includes all six psychology skills. Keep private journals separate and check sharing permissions. A release does not update installed copies or monitor new literature.
