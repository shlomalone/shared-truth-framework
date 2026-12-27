# Architecture and decision record

## Separate repositories, pinned vendored core

The framework owns shared_truth.py, shared_repo.py and database/schema.sql. An independent instance owns knowledge/, generated context/, private agents/prompts/configuration, history, integrations and a .framework-lock.json pin. It may retain its existing root-level CLI entry points. Neither repository is a Git fork or merge target of the other.

`private knowledge/*.json → validated snapshot → context/*.md + .local/shared-truth.sqlite3`

Canonical schema version and framework release version are independent. The Python validator checks record shape and replays propose/accept/correct transitions, acceptance metadata and timezone-aware history timestamps. The JSON Schema documents structure for editors; structural validation alone cannot establish valid transitions or authorization. IDs are project-scoped in the canonical format; the current derived SQLite index additionally requires global uniqueness and fails on cross-project collisions.

The CLI locks cooperating writers, checks expected revisions, atomically replaces/fsyncs canonical files and retains corrections. The builder reads a locked snapshot but another write may occur afterward: rebuild and check before commit. Markdown full views escape literal record JSON in preformatted HTML, bounded start views escape/truncate text. This reduces structural spoofing, not semantic prompt injection. Orphan Markdown blocks rebuild/check until explicitly reviewed and archived/removed. SQLite is disposable, never a second write API. Derived Markdown is not an atomic set with the database.

## Why not upstream/downstream repository merging?

The existing instance includes intentionally private history and configurations. Bidirectional branch merges create an unnecessary disclosure path; deleting files later does not remove their history. All framework import/export is based on exact reviewed file paths, never a whole tree, remote mirror or cherry-picked private commit.

## Why not a core package immediately?

A package is a sensible later step, but this codebase is small, stdlib-only, and agents already invoke root-level scripts. Packaging now adds interpreter/install/version discovery and entry-point migration without solving privacy. Hash-pinned vendoring is an explicit bounded dependency, not permission to fork arbitrary core behavior forever. Revisit packaging once there are multiple independent adopters or a public Python API contract. A package must keep legacy CLI wrappers for at least a documented deprecation cycle.

## Extensions

Keep instance policy and connection registries outside the three core paths. Do not add user-specific branches to core. Framework changes that add files require explicit code review of the core allowlist and synchronization tests; no wildcard expansion. A future remote adapter needs authenticated scopes, transport protection, review authorization, idempotency, audit and a real receiving-client round trip before being called connected.
