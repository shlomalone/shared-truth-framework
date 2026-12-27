# Propose and write back (private instance)

Use `python3 shared_truth.py --store knowledge` from the authorized private instance root. Read `--help` and the current project/revision first. Propose a stable key, kind, precise content, original source/speaker/date, actual author label and evidence label with `--expected-revision` set to the revision actually read. Your own inferences remain agent-inferred even after acceptance.

Acceptance requires an actual user decision or separately established review delegation. Actor labels do not grant it. `correct` only targets an active record and immediately accepts the replacement, preserving its predecessor. Multiple accepted conflicting values need explicit reconciliation, never last-write-wins. No reject transition is currently implemented; leave unaccepted proposals clearly proposed.

On stale revision, reread and reconcile. Do not blindly retry or mechanically concatenate event histories. Merging Git changes does not accept proposals or mark tasks done. Task progress convention: a status-kind record under project tasks begins `Status: open. Task: ...` (also in-progress/on-hold/done/dropped); this is not a new schema field.

With authorized tooling: use a private branch, preserve attribution/history, rebuild views, run tests/checks, request appropriate review, publish only to the instance's private remote and reread the exact record. Without tooling: return a sourced proposal with base revision if known, clearly labeled NOT SAVED. Never claim automatic memory retention, notifications or another client's reread.
