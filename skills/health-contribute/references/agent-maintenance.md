# Maintain Health Evidence Companion

For a repository link or a setup request, start with `docs/agent-setup.md` in the repository. For an installed copy use `health-explain` and its setup reference. Do not start a contribution, import data or edit files just because someone shared the link.

Use this procedure in a checkout. Installed skills contain generated copies. Paths below are repository-relative.

## Continue unfinished research

For an open-ended or time-limited research request, start with the research queue in `docs/research-queue.md`. Use the current activity log, select a feasible question and record a precise handoff before finishing.

## Choose the smallest change

1. Check the branch, diff, related issues and current guidance in `CONTRIBUTING.md`. Protect unrelated changes. Submit a PR only when requested. Leave approval and merge to the maintainer.
2. Apply `knowledge/00_KNOWLEDGE_POLICY.md`. Use public general questions and explicitly synthetic tests. Exclude real cases, query logs, credentials, private links and filled forms, even after redaction.
3. Search existing sections first. Follow `docs/knowledge-search.md`. Select by task, urgency, population, setting and jurisdiction. A symptom, a suspected diagnosis and a confirmed diagnosis require different evidence.
4. Extend the section that owns the decision. Create a module only for a distinct task or scope. Keep one authoritative explanation. Link to it from other routes. Keep each skill usable alone.

## Write for agents

- README and setup guides explain use to people. In skills and knowledge files use concise English, searchable headings, explicit conditions, actions, exceptions and stop criteria. Use tables for choices. Skip introductions, metaphors, repeated disclaimers and decorative prose. Preserve required runtime warnings.
- Put task selection and first actions in `SKILL.md`. Put evidence and procedures in the relevant module. Keep historical review notes separate from current guidance. Avoid copying entire topic lists into skills.
- Before shortening, compare old and new decisions on the same synthetic inputs. Preserve urgency, timing, age, pregnancy, exclusions, units, dose and formulation, negation, uncertainty, source limits and permissions. Preserve unknown versus absent, plan versus completion and one event versus a full history.
- Compare changed canonical word counts separately from generated copies. Explain growth by naming the new decision or evidence. Remove duplication before cutting qualifications. Never shorten to a quota.

## Maintain archive behavior

- For private operations verify scope and owner first. Read the selected archive's private AGENTS.md and archive-config.json. Stop on conflicting bindings. Never treat a missing file, connector failure or stale index as an empty archive.
- For authorized new archives default to `file-ledger-v1` (see `knowledge/FILE_LEDGER.md` in the repository). Keep existing JSON, SQLite, Sheets or other ledgers until an explicit migration passes backup, identity, completeness and readback checks. After cutover record the time, old snapshot status, active paths and recovery procedure privately. Never update a retired snapshot.
- Keep one accepted history. Append immutable events with stable IDs, source locators and explicit corrections. Rebuild indexes and pages from committed facts. Preserve original files, raw labels and previous versions. Dictionary aliases aid discovery only. Keep local aliases private.
- Maintain storage decisions in modules 20, 21 and 24 and test the installed skills. Exercise retries, stale indexes and unavailable writers. Keep public note search and its disposable SQLite FTS index separate from private history.

## Record evidence

Check `knowledge/clinical/source-use-policy.json` and actual provider terms before reading, indexing or redistributing. Never bypass restrictions with snippets or mirrors. Use independent permitted evidence. Verify current primary guidance, the exact local product label where relevant, conflicting evidence and dates. Apply modules 18 and 39 and `knowledge/EVIDENCE_METHODS.md`.

| Record | Where to write |
| --- | --- |
| Medical publication | `knowledge/sources.json` stores id, title, url, region, retrieval_status, use and checked_on. Reuse the same work and edition. Assign a new stable S ID for a distinct source. |
| Later clinical reading | `knowledge/clinical/source-review.json` records source_id, topic, actual URL, version, date, sections read, limits and rights. Preserve earlier scope and dates. |
| Psychology | `knowledge/psychology/sources.json` has its own IDs and schema. Maintain its count and bibliography. Never transfer IDs between domains. |
| Claim | Cite the supporting ID beside the statement. Use qualified IDs such as `medical:S104` and `psychology:S104` across domains. Preserve source and section locators. Separate findings, recommendations and inference. |

Check title, edition, DOI and URL before adding a record. A URL, abstract, portal or registration alone cannot support a full-text conclusion. Keep restricted pointers out of active evidence. Never advance reading dates during regeneration.

## Connect the change

- Numbered module: link from `knowledge/00_INDEX.md`. For psychology use `knowledge/psychology/00_COMMON_INDEX.md`. Add a short task trigger in the relevant skill when needed.
- Clinical topic: update `knowledge/clinical/navigation.json` with module, reference_name, skills, keywords, source_ids, reading_depth and coverage_limits. Connect route_ids to `routes.json` and evaluation_ids to `evals/medical-expansion/cases.json`. Keep bibliographic pointers separate. Include minimum context, actions, avoidances and escalation in each route. Test the intended choice and a plausible wrong choice. Fixtures alone prove no clinical behavior.
- Discovery: edit `knowledge/search-aliases.json` for search concepts and `knowledge/clinical/terminology.json` for clinical terminology. Keep language, scope and exclusions. Aliases do not authorize diagnosis or data merging.
- Distribution: update `MAP` or its source groups in `scripts/sync_references.py`. Register new clinical modules in `CLINICAL_TOPICS`. Check each installed destination and its links. Add only reviewed paths to `scripts/source-files.txt`, including generated copies. Never edit generated files by hand.

## Rebuild and check

Run from the repository root with Python 3.11+ and SQLite FTS5.

```text
python scripts/update_registry.py
python scripts/update_clinical_index.py
python scripts/generate_archive_templates.py --check
python scripts/sync_references.py
python scripts/sync_platforms.py
python scripts/validate.py
python scripts/evaluate_knowledge_search.py --root . --cases evals/knowledge-search-cases.json --validate-only
python -m unittest discover -s tests
python -m unittest discover -s examples/drugbank
python scripts/build.py
```

Registry generation updates the medical CSV, source map and qualified catalog. Reference sync updates installed search maps. Rebuild any disposable FTS index after corpus changes. Never commit caches. Review changed evaluation passages before updating their locators or hashes. Preserve relevance criteria.

Check a synthetic query in the checkout and the target skill. Follow the hit to the intended section, route and permitted source. Check the near miss. Inspect ZIP paths and contents. Report scope, limitations, checks and open questions. CI cannot establish clinical correctness, licensing or installed updates.

After pushing and again before reporting readiness, check PR comments, reviews and unresolved inline threads, including outdated ones. Compare each finding with the current head. Report pending reviews and unresolved findings separately from CI.
