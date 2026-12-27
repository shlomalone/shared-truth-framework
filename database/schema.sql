-- Derived SQLite schema v1. Canonical records live in knowledge/*.json.
PRAGMA foreign_keys = ON;
PRAGMA user_version = 1;
CREATE TABLE projects (
  project TEXT PRIMARY KEY, title TEXT NOT NULL, revision INTEGER NOT NULL CHECK(revision >= 0)
);
CREATE TABLE records (
  id TEXT PRIMARY KEY,
  project TEXT NOT NULL REFERENCES projects(project),
  key TEXT NOT NULL,
  kind TEXT NOT NULL CHECK(kind IN ('fact','decision','constraint','status','question')),
  content TEXT NOT NULL,
  status TEXT NOT NULL CHECK(status IN ('proposed','active','superseded')),
  source TEXT NOT NULL,
  author TEXT NOT NULL,
  evidence TEXT NOT NULL CHECK(evidence IN ('user-stated','tool-verified','agent-inferred')),
  accepted_by TEXT,
  created_at TEXT NOT NULL,
  record_json TEXT NOT NULL
);
CREATE TABLE events (
  project TEXT NOT NULL REFERENCES projects(project), revision INTEGER NOT NULL,
  action TEXT NOT NULL CHECK(action IN ('propose','accept','correct')),
  record_id TEXT NOT NULL REFERENCES records(id), actor TEXT NOT NULL, timestamp TEXT NOT NULL,
  PRIMARY KEY(project, revision)
);
CREATE INDEX records_project_key ON records(project, key);
CREATE INDEX records_author ON records(author);
CREATE VIEW active_context AS SELECT * FROM records WHERE status = 'active';
