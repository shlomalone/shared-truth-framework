# Contributing

Use fictional reproductions and small framework-only changes. Read AGENTS.md and docs/MAINTAINING.md. No personal context, account settings, private logs, tokens or instance Git history in code, tests, PRs or issues. If generic work began privately, follow docs/SYNCHRONIZATION.md; an export is UNREVIEWED, not sanitized.

Run `python3 -W error::ResourceWarning -m unittest discover -v`. Add regression tests before behavior changes. Report what actually ran, supported environments, schema/CLI implications and limitations. Preserve source attribution and required third-party notices; affirm you have rights to contribute and included no confidential material. Contributions intentionally submitted for inclusion are offered under the project's [MIT-0 license](LICENSE), unless explicitly identified otherwise before submission. Do not submit material you lack permission to license this way.

Inventory/hash changes and core allowlist changes require explicit privacy review. A passing scanner is not an authorization or a proof. Never put private compatibility failures into public CI logs. Submit proposed records only to an authorized private instance; merging a code PR accepts no knowledge.
