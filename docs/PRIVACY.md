# Privacy and publication policy

Framework code and private knowledge are separate disclosure domains, not just folders. Personal records, derived context, individual prompts/registries, account settings, backups and history stay in the private instance. Repository privacy is not encryption or per-project isolation. Prompts and filesystem modes do not isolate agents sharing one OS identity.

## Explicit publication inventory

PUBLICATION.json lists every eligible public file and its SHA-256, excluding its own self-reference. Review the manifest itself; record its digest in the owner's approval outside this repository. `python3 tools/publication_gate.py --approved-manifest-sha256 APPROVED_DIGEST` verifies the exact worktree/index inventory, file hashes and basic sensitive-pattern checks. It rejects new/unlisted files, changed files, links and special files. Only untracked Python bytecode caches and Git internals are excluded from filesystem inventory; the Git index must still contain exactly the publication inventory.

Do not regenerate an inventory as a substitute for review. The approved manifest digest, commit ID and a review checklist form the release boundary. Publication tooling contains no push command. A file allowlist limits scope but cannot tell whether an allowlisted source file now contains a secret. Human review and private identifiers scanning remain mandatory. Heuristic patterns cannot prove absence of arbitrary personal context or all credentials.

## Before publication

- Review full source, docs, examples, tests, configs and automation; inspect hardcoded paths, account names, URLs, emails, IPs, tokens and provenance.
- Examples must be written from scratch and declared fictional, not pseudonymized copies of real records.
- Create fresh Git history with a reviewed project identity. Inspect commit author/committer names/emails/message, all refs and reachable objects; never import private branches, tags, Git objects, remotes, hooks, notes or alternates. Do not publish private source SHA links as provenance.
- Review workflow permissions, dependency actions, log content and artifacts. Public automation must run only fictional fixtures. Do not pass private instance paths/credentials, upload real compatibility outputs or echo environment variables. Use contents:read and checkout without persisted credentials.
- Inspect release archives and exact file list after extraction. Exclude .git, caches, databases, lock files, private review reports and backups.
- Obtain explicit owner approval of the sanitized version or explicit authority to finalize, audit and publish it before any public repository creation/push, package release, Pages site, gist, artifact or issue attachment. Record the exact reviewed commit/inventory and authorized target privately. Changes outside that authorization require renewed approval.

## Incidents

Stop publication/sync. Preserve private evidence, revoke exposed credentials through the proper private mechanism, and notify the owner. Deleting a file or rewriting Git history does not recall forks, clones or logs. Review provider caches/artifacts and exposure scope without reproducing secrets in reports. Do not promise erasure or zero risk.
