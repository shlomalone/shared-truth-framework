# Shared Truth

**Shared context across AI platforms—not another chat session.**

You might use Claude to plan, ChatGPT to write, and Gemini to implement. Each can have its own ongoing conversation and subagents, but a decision made in one does not automatically reach the others.

Shared Truth gives authorized assistants a common, inspectable ledger of the decisions, facts and task states you choose to share. It keeps sources, authorship, acceptance and unresolved disagreements visible **without merging your entire conversations**. It is not a promise of universal memory or objective truth.

## A cross-platform example

Consider this hypothetical workflow:

1. **Decide with Claude:** you agree that a demo must work offline. An authorized operator records and accepts that constraint in your private Shared Truth instance.
2. **Implement with Gemini:** you explicitly give your Gemini agent access to the relevant record or a scoped context packet. It can consult that constraint without needing the Claude conversation.
3. **Review with ChatGPT:** it proposes a change. The suggestion stays a proposal until an authorized reviewer accepts it; other assistants see the updated decision only when they read the new snapshot.

**Today this uses explicit reads, scoped handoffs and reviewed updates—not automatic synchronization between apps.** Each assistant needs an authorized access path or an intentionally shared packet. This project does not connect your accounts, watch conversations or update another assistant's native memory.

## Why not one long-running orchestrator session?

Keep it if it works for you. An orchestrator coordinates work and subagents inside its own system; Shared Truth coordinates selected knowledge across independent systems. The two approaches complement each other. If all your work stays reliably inside one system, you may not need the cross-platform layer.

The same ledger can also preserve context across sessions, but session recovery is a secondary benefit—not the main purpose.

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
