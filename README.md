# Shared Truth

**Explicit, sourced context shared between people and authorized AI assistants.**

Assistants lose context between sessions, disagree about task status, and sometimes turn their own suggestions into supposed facts. Shared Truth keeps a small, inspectable ledger of what was said, who summarized it, what was accepted, and what still conflicts. It is not a promise of universal memory or objective truth.

## Status

Local-first developer preview for Linux/POSIX, Python 3.10+. No third-party Python packages. Licensed under [MIT-0](LICENSE): use, modify, share or sell it without an attribution requirement. See [licensing](docs/LICENSING.md) for scope and tradeoffs.

## Design

- **Propose before accepting.** A proposal is not accepted because a PR merged.
- **Keep sources and disagreements.** Multiple accepted values remain visible; newest timestamp does not win.
- **One write authority.** Canonical JSON; readable Markdown and SQLite are rebuildable views.
- **Separate framework from knowledge.** This checkout contains code and fictional examples only. Your records live in an independent private instance.
- **No silent synchronization.** Explicit revisions, review, pinned core releases and a private staging area.

## Try it locally

Run from a trusted framework checkout. Choose an empty sibling path, not a directory within this checkout:

```sh
git clone https://github.com/shlomalone/shared-truth-framework.git
cd shared-truth-framework
python3 -W error::ResourceWarning -m unittest discover -v
python3 tools/new_instance.py ../my-truth
cd ../my-truth
python3 shared_truth.py --store knowledge init garden --title 'My garden project'
python3 shared_truth.py --store knowledge propose garden --key goal --kind decision --content 'Try container gardening.' --source 'My explicit example request' --author example-assistant --evidence user-stated --expected-revision 0
python3 shared_truth.py --store knowledge list garden
```

Inspect the actual returned record ID. If you decide to accept it, run `accept garden RECORD_ID --actor YOUR_LABEL --expected-revision 1` with the same `--store knowledge` prefix. Do not copy a guessed ID. Then:

```sh
python3 shared_repo.py build
python3 shared_repo.py check
python3 shared_truth.py --store knowledge packet garden
```

Initialize Git in **your instance** if desired and keep its remote private. Setup makes no remote, copies no Git history and starts with an empty knowledge directory. The illustrative [demo record](examples/knowledge/garden.json) is entirely fictional; it is not copied into your instance.

## What works

Project-scoped records, evidence/source/author labels, propose/accept/correct, event replay validation, revisions, advisory writer locking, atomic canonical saves, bounded JSON packets that retain competing values together, generated full and bounded start views, disposable SQLite index, unit/integration tests, and reviewed core-upgrade/export staging.

## What does not

No deployed server, API/MCP, encryption, authenticated record signatures, per-agent access enforcement, chat ingestion, hosted memory or background sync. Agent prompts are instructions, not live connections. A label such as `tool-verified` is a writer assertion, not proof. Anyone with access to an instance Git repository sees its tracked knowledge and history. The builder requires a trusted checkout/filesystem; it is not a hostile-directory sandbox. Derived views are not atomically published as a set: run check after rebuild. There is no reject/withdraw transition yet; unaccepted records remain proposals. Task progress is a documented text convention, not a structured task engine.

## For agents and maintainers

- [Agent contract](AGENTS.md), [read/start](instructions/01-read-and-start.md), [writeback](instructions/02-propose-and-writeback.md)
- [Architecture and tradeoffs](docs/ARCHITECTURE.md)
- [Maintainer workflow, releases, migrations and recovery](docs/MAINTAINING.md)
- [Reviewed synchronization](docs/SYNCHRONIZATION.md)
- [Privacy and disclosure boundaries](docs/PRIVACY.md)
- [Contribution review](CONTRIBUTING.md), [security reporting](SECURITY.md)
- [Schema](schemas/project-v1.schema.json); Python semantic validation remains authoritative.

## Feedback wanted

Try an isolated fictional instance. Can you distinguish proposed from accepted records without explanation? Does a stale-revision conflict guide you to reconcile safely? Are source/evidence labels clear? Would an installed core package improve your workflow enough to justify another deployment dependency? Which real client can complete a scoped read → proposal → authorized acceptance → reread cycle? File minimal fictional reproductions, never your actual records or private logs.
