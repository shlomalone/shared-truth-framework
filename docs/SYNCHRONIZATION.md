# Reviewed synchronization

No tool in this project pushes, adds remotes or modifies an existing instance. All staging directories are private and must be outside source repositories. Treat staged diffs as sensitive: a modified core file can itself contain private values.

## Initial adoption by an existing instance

1. Freeze the reviewed instance commit and exact framework release. Back up privately and test recovery. Inspect local core customizations before classifying any file as generic.
2. Run `python3 tools/framework_sync.py baseline --instance INSTANCE --output NEW_PRIVATE_REVIEW_DIR` to capture current hashes. Review and install its framework.lock.json as the instance's .framework-lock.json in a private integration branch. This baseline records existing code; it does not falsely claim the instance already matches a public release.
3. Independently approve the SHA-256 of framework-release.json. That manifest pins exactly three paths; hashes provide content identity, not publisher authentication. Obtain releases through a trusted channel and require reviewed tags/commit provenance.
4. Stage an upgrade with `python3 tools/framework_sync.py plan --framework FRAMEWORK --instance INSTANCE --lock INSTANCE/.framework-lock.json --release-sha256 APPROVED_DIGEST --output NEW_PRIVATE_REVIEW_DIR`.
5. Inspect upgrade.patch, review.json and next-lock.json locally. Run `git apply --check` then apply the reviewed patch **only in a private isolated integration branch**, verify base commit/revision are still current, test and rebuild there. No apply is automatic. Install next-lock.json as .framework-lock.json only with the successful integration commit. Empty patch needs no apply.
6. If both local and upstream changed a core file, staging fails without producing a patch. Reconcile semantically in private, use fictional regression tests, and restart review. Local-only edits are retained and reported rather than overwritten; the lock pins upstream hashes, so they remain visible as local differences.
7. Run the public synthetic tests against the staged core plus private read/build/check/packet tests in the private environment. `python3 tools/check_instance.py --instance IMMUTABLE_PRIVATE_SNAPSHOT` copies only canonical JSON to a private temporary directory, validates/rebuilds/queries it and emits counts/status without record values; it never writes the source. Use a frozen checkout or quiesce writers, not a live store. Verify old record IDs and prior history unchanged, private agent paths intact and private remote unchanged. Only then merge privately. CI failing never justifies rewriting an approval ledger.

## Generic improvements discovered privately

Prefer reproducing the issue and writing the fix from fictional fixtures directly in a framework branch. Otherwise `python3 tools/framework_sync.py export --instance INSTANCE --output NEW_PRIVATE_REVIEW_DIR` stages exactly the three allowlisted files and an UNREVIEWED hash inventory. This does not sanitize them or authorize publication. Inspect every changed line, source comments, tests and embedded strings; rewrite identifying details and minimize the diff against the public baseline. Recreate fictional fixtures; never copy actual records to anonymize them.

Move only reviewed changes to a local framework branch without private Git metadata. Run tests, publication inventory/hash gates, secret/identifier review and a second human/agent review. Public publication needs owner approval or an explicit owner delegation covering final sanitation and publication; record the exact reviewed candidate privately. Never attach a private patch, backup, real error payload, source commit log or export directory to a public PR.

## Steady state

Develop generic fixes upstream first; keep instance differences in private configuration. Check the pin when starting framework work and at releases, not every message. Upgrade on a private review branch, not a timer that writes automatically. Public CI uses fictional compatibility fixtures. Private CI/local checks may test real data but must not upload it or logs/artifacts to public automation. Neither workflow receives a token for the other repository. Do not use pull_request_target or run untrusted PR code with secrets.
