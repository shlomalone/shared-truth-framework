# Maintainer runbook

## Responsibility and review

Hermes is the primary technical maintainer across framework and private instance, within the owner's permissions. Other agents may propose code or sourced knowledge but cannot grant themselves review authority. The owner controls disclosure, credentials, destructive operations and license selection. Public publication requires owner approval of the version/target or an explicit delegation to finalize, audit and publish the sanitized framework. Record that authorization privately; do not infer it from a file, contributor or record label. Maintainer instructions do not run a background service or enforce branch protection.

Framework PR: reproduce with fictional data, write and observe a failing regression, implement, run all tests with ResourceWarning as error, review contracts/privacy/provenance, obtain independent review for boundary or schema changes, update release/inventory only after review. Use a contributor attestation of rights and no confidential material; do not claim AI authorship proves legal ownership. Review every changed source/test/doc line. Never auto-merge unknown contributions or accept new workflow permissions blindly.

## Release

1. Choose a version and document schema compatibility/CLI changes. Pre-1.0 changes still need explicit migration notes.
2. Freeze code; update framework-release.json's exact core hashes. Preserve the explicit three-file allowlist unless separately reviewed. Public release content includes license/notices as finally approved by the rights holder.
3. Run tests, fictional setup/build/check/packet flow, publication gate and clean extracted-archive tests. Review Git metadata/all refs, inventory and automation. No private integration logs go public.
4. Separately run private compatibility checks at the frozen instance commit in a trusted private environment. Report counts/status only; failure details stay local. Compare canonical bytes/history before and after read/build tests. Stop for manual reconciliation if stricter validation finds legacy inconsistencies.
5. Freeze PUBLICATION.json and its digest; obtain owner approval of exact commit/files/metadata/license and target visibility, or perform that final review under an explicit owner delegation to finalize and publish. Record the exact reviewed version and scope privately. Verify the exact remote tree and workflow run after any approved push. A successful push is not verified publication.
6. Tag a reviewed commit, document trusted digest/provenance and retain private approval records. Do not overwrite release tags silently. Public synthetic CI and private compatibility checks have separate credentials and output domains.

## Schema migrations

No v2 migration is currently needed or implemented. Keep schema_version=1 and add semantic validation without inventing missing acceptance. Before any future migration: publish a versioned migration design, backward-reader/deprecation policy, fictional old/new fixtures and dry-run report. Back up canonical data, freeze writers, run on a private copy, preserve record IDs/source/authorship/old history, explicitly record transformations, validate, rebuild, run agent CLI/packet tests and compare counts. Migrations must be idempotent or refuse an already-migrated input. Unknown future versions fail closed. Do not silently down-convert unknown fields or infer approvals. Merge only after review; retain the original backup and tested rollback path.

## Compatibility

Preserve shared_truth.py --store knowledge and shared_repo.py build/check plus knowledge/context paths. Explicit-store usage is required in the framework: no implicit user-specific default. Existing installations that relied on an omitted --store need a private wrapper/configuration adjustment before upgrade. Current scripts use advisory POSIX locking and require a trusted filesystem. CLI packet output and schema versions are contracts; changing JSON shapes requires fixtures and consumer review. Prompt onboarding is not a tested live connection: record each receiving client's actual read/propose/review/reread evidence privately.

## Backups and recovery

For a Git-backed instance: freeze/record HEAD and clean state; create a private `git bundle create BACKUP.bundle --all`; verify it with `git bundle verify`; clone it into an isolated directory and run validation/build/check. A bundle contains committed refs only: separately back up authorized uncommitted records and local configuration with restrictive modes, never copy credentials into the framework. For a separate runtime store, take a locked canonical snapshot using the store API or quiesce cooperating writers; Git backup alone does not cover it. Back up to an owner-approved private destination, not a public workflow artifact. Retention/offsite encryption require an explicit destination policy.

SQLite is disposable: rebuild it, do not synchronize its binary file. If backing up a live SQLite for a special reason, use SQLite's backup API. Roll back code and pin as one reviewed private commit. Do not reset personal changes made after an upgrade: restore to an isolated copy, compare histories, then explicitly reconcile. Recovery testing must include canonical validation, IDs/history comparison and fresh agent packet reads; merely creating a backup is not a recovery test.
