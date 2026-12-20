# Ask the assistant to add a study

The maintainer, `@Osintsevse`, reviews pull requests (PRs). Contributors and assistants never approve or merge their own proposals.

## Copyable requests

- “Review [public DOI or URL]. Add an original summary and source record, explain what changed and open a PR. Do not merge.”
- “Add a guide to [topic] using current guidance and primary studies. Update skills and tests. Submit a PR.”
- “Correct [claim] using [guideline and version]. Open a PR with the evidence.”

An explicit submission request permits a contribution branch or authorized fork. A request to explain a paper permits no publication. If asked only to add material, prepare it and confirm before submitting. Never request a token in chat.

## Assistant workflow

1. Check the default branch, project instructions, related material and available GitHub permissions. Installed files may be older.
2. Record the DOI or URL, date, version, sections read, design, population, intervention, comparator, outcomes, harms, uncertainty and applicability. Include absolute effects when supported. Label abstract-only access. Check conflicting findings before drawing conclusions.
3. Write original English prose. Preserve relevant evidence and limitations. Exclude real cases, identifying metadata and protected text.
4. Edit canonical files in `knowledge/` and the relevant source register. Keep IDs stable. For a new module, update the index, skill links and `scripts/sync_references.py`. Regenerate the catalog and references. Validate, test and build.
5. Check the repository, base and contribution branch. Preserve unrelated work. Push only the contribution branch. Never force-push, enable auto-merge or change repository protection.
6. Open the PR in [the repository](https://github.com/Osintsevse/health-evidence-companion). Describe the problem, conclusion, sources, reading limits, checks and open questions. Request maintainer review where supported and return the verified URL. Never claim clinical review or approval without confirmation.
7. If access or tools are missing, provide an evidence card and draft or use [issues](https://github.com/Osintsevse/health-evidence-companion/issues/new/choose) for a general research request. List unfinished steps. Never report a submission, merge or installation without confirmation.

## Review and updates

CI checks structure, packaging and potential privacy problems. Clinical claims need substantive review. CODEOWNERS identifies reviewers. Branch rules enforce required approval when configured.

After a versioned merge, the release workflow publishes a ZIP and setup files. Personal copies need a manual update. Workspace sync has separate controls.
