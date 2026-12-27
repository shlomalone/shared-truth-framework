# Changelog

## 0.1.0-preview.1 — developer preview

- Separate generic framework from independent private instances using hash-pinned, three-file core vendoring.
- Require an explicit store instead of an instance-specific default path.
- Validate event/state/acceptance consistency and timezone-aware event timestamps.
- Escape full record rendering and reject stale orphan Markdown projections.
- Add new-instance setup, read-only private snapshot compatibility checks, upgrade/export staging, exact publication inventory gates and fictional regression tests.
- Document agent onboarding, attributed proposals/review/writeback, conflict preservation, private/public maintenance, migration and recovery procedures.

Released under MIT-0 for unrestricted reuse without an attribution requirement. No service, account connection or automatic synchronization is introduced. Canonical schema remains v1. Existing explicit-store CLI usage is retained; omitted-store callers require an instance-local compatibility adjustment before upgrading. Full-view Markdown presentation changes and must be regenerated.
