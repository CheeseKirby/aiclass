"""Scoped SQLite memory and source-backed retrieval; no model-written permissions."""

import hashlib
import json
import os
import re
import sqlite3
import time
import uuid
from contextlib import contextmanager
from pathlib import Path

from . import config, tools


def project_key(root):
    return hashlib.sha256(
        os.path.normcase(str(Path(root).resolve())).encode()
    ).hexdigest()


def checked_note(text, limit=8000):
    if not isinstance(text, str) or not text.strip() or len(text) > limit:
        raise ValueError("text must be nonempty and bounded")
    if re.search(
        r"(?i)(?:sk-[a-z0-9_-]{12,}|-----BEGIN .*PRIVATE KEY|bearer\s+\S+|(?:api[_ -]?key|password|secret)\s*[:=]\s*\S+)",
        text,
    ):
        raise ValueError("credential-like content cannot enter memory")
    return text


class MemoryStore:
    def __init__(self, directory):
        self.directory = Path(directory).resolve()
        self.directory.mkdir(parents=True, exist_ok=True)
        self.path = self.directory / "state.sqlite3"
        with self.connection() as db:
            version = db.execute("PRAGMA user_version").fetchone()[0]
            if version not in (0, 1):
                raise ValueError("unsupported state schema version")
            db.executescript(
                """
                CREATE TABLE IF NOT EXISTS tasks (
                    id TEXT PRIMARY KEY, owner TEXT NOT NULL, project TEXT NOT NULL,
                    root TEXT NOT NULL, goal TEXT NOT NULL, constraints TEXT NOT NULL,
                    profile TEXT NOT NULL, status TEXT NOT NULL, budget TEXT,
                    result TEXT, cancelled INTEGER NOT NULL DEFAULT 0, started REAL, writable INTEGER NOT NULL DEFAULT 0);
                CREATE TABLE IF NOT EXISTS snapshots (
                    task TEXT PRIMARY KEY, data TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS actions (
                    id TEXT PRIMARY KEY, task TEXT NOT NULL, fingerprint TEXT NOT NULL,
                    name TEXT NOT NULL, path TEXT, result TEXT,
                    UNIQUE(task, fingerprint));
                CREATE TABLE IF NOT EXISTS notes (
                    id TEXT PRIMARY KEY, owner TEXT NOT NULL, project TEXT NOT NULL,
                    scope TEXT NOT NULL, task TEXT NOT NULL, text TEXT NOT NULL,
                    source TEXT, version TEXT, status TEXT NOT NULL,
                    created REAL NOT NULL, expires REAL);
                PRAGMA user_version=1;
            """
            )

    @contextmanager
    def connection(self):
        db = sqlite3.connect(self.path, timeout=5)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA secure_delete=ON")
        try:
            with db:
                yield db
        finally:
            db.close()

    def outside(self, root):
        if self.directory.is_relative_to(Path(root).resolve()):
            raise ValueError("state must be outside the agent-writable workspace")

    @contextmanager
    def claim(self, task_id):
        """OS lock releases on process death; never guess whether a worker is alive."""
        if not re.fullmatch(r"[0-9a-f]{32}", task_id):
            raise ValueError("invalid task id")
        lock = (self.directory / (task_id + ".lock")).open("a+b")
        try:
            lock.seek(0)
            if os.name == "nt":
                import msvcrt

                try:
                    msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
                except OSError as exc:
                    raise RuntimeError("task already running") from exc
            else:
                import fcntl

                try:
                    fcntl.flock(lock.fileno(), fcntl.LOCK_EX | fcntl.LOCK_NB)
                except OSError as exc:
                    raise RuntimeError("task already running") from exc
            yield
        finally:
            lock.close()

    def create_task(
        self,
        owner,
        project,
        root,
        goal,
        constraints=(),
        profile="balanced",
        writable=False,
        snapshot=None,
    ):
        self.outside(root)
        config.get_inference_profile(profile)
        if not Path(root).is_dir() or type(writable) is not bool:
            raise ValueError("invalid workspace or permission")
        checked_note(project, 100)
        checked_note(owner, 100)
        checked_note(goal, 16000)
        if not isinstance(constraints, (list, tuple)) or len(constraints) > 30:
            raise ValueError("invalid constraints")
        constraints = [checked_note(item, 2000) for item in constraints]
        task_id = uuid.uuid4().hex
        with self.connection() as db:
            db.execute(
                "INSERT INTO tasks(id,owner,project,root,goal,constraints,profile,status,writable) VALUES(?,?,?,?,?,?,?,?,?)",
                (
                    task_id,
                    owner,
                    project,
                    str(Path(root).resolve()),
                    goal,
                    json.dumps(constraints),
                    profile,
                    "ready",
                    int(writable),
                ),
            )
            if snapshot is not None:
                db.execute(
                    "INSERT INTO snapshots VALUES(?,?)",
                    (task_id, json.dumps(snapshot, ensure_ascii=True)),
                )
        return task_id

    def task(self, task_id, owner):
        with self.connection() as db:
            row = db.execute(
                "SELECT * FROM tasks WHERE id=? AND owner=?", (task_id, owner)
            ).fetchone()
        if row is None:
            raise KeyError("task not found")
        result = dict(row)
        for key in ("constraints", "budget", "result"):
            result[key] = json.loads(result[key]) if result[key] is not None else None
        return result

    def update_task(self, task_id, owner, **fields):
        allowed = {"status", "budget", "result", "cancelled", "started"}
        if not fields or not set(fields) <= allowed:
            raise ValueError("invalid task update")
        self.task(task_id, owner)
        values = [
            (
                json.dumps(value, ensure_ascii=True)
                if key in {"budget", "result"}
                else value
            )
            for key, value in fields.items()
        ]
        with self.connection() as db:
            db.execute(
                "UPDATE tasks SET "
                + ",".join(key + "=?" for key in fields)
                + " WHERE id=? AND owner=?",
                (*values, task_id, owner),
            )

    def propose(
        self,
        owner,
        project,
        scope,
        text,
        *,
        task="",
        source=None,
        context=None,
        ttl=None
    ):
        checked_note(text)
        context_task = task
        checked_note(owner, 100)
        if scope not in {"task", "project", "user"}:
            raise ValueError("invalid memory scope")
        if scope == "task":
            record = self.task(task, owner)
            if record["project"] != project:
                raise ValueError("task project mismatch")
        else:
            task = ""
        if scope == "user":
            project = ""
            if source is not None:
                raise ValueError("user memory cannot reference project files")
        if ttl is not None and (
            type(ttl) not in (int, float) or not 0 < ttl <= 31536000
        ):
            raise ValueError("invalid memory TTL")
        version = None
        if source is not None:
            if context is None:
                raise ValueError("source needs workspace context")
            self._check_context(owner, project, context_task, context)
            result = tools.execute_tool("read_file", {"path": source}, context)
            if result.status != "ok":
                raise ValueError("memory source unavailable")
            source, version = result.evidence["path"], result.evidence["version"]
        note_id = uuid.uuid4().hex
        now = time.time()
        with self.connection() as db:
            db.execute(
                "INSERT INTO notes VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                (
                    note_id,
                    owner,
                    project,
                    scope,
                    task,
                    text,
                    source,
                    version,
                    "candidate",
                    now,
                    None if ttl is None else now + ttl,
                ),
            )
        return note_id

    def approve(self, note_id, owner):
        with self.connection() as db:
            cursor = db.execute(
                "UPDATE notes SET status='active' WHERE id=? AND owner=? AND status='candidate'",
                (note_id, owner),
            )
            if cursor.rowcount != 1:
                raise KeyError("candidate not found")

    def forget(self, note_id, owner):
        with self.connection() as db:
            db.execute("DELETE FROM notes WHERE id=? AND owner=?", (note_id, owner))

    def _check_context(self, owner, project, task, context):
        expected = project_key(context.project_root)
        if task:
            record = self.task(task, owner)
            if (
                record["project"] != project
                or Path(record["root"]) != context.project_root
            ):
                raise ValueError("memory context mismatch")
        elif expected != project:
            raise ValueError("memory project mismatch")

    def recall(self, owner, project, task, query, context, limit=8):
        self._check_context(owner, project, task, context)
        if (
            not isinstance(query, str)
            or len(query) > 8000
            or type(limit) is not int
            or not 1 <= limit <= 20
        ):
            raise ValueError("invalid recall query")
        if task:
            record = self.task(task, owner)
            if record["project"] != project:
                raise ValueError("task project mismatch")
        with self.connection() as db:
            rows = db.execute(
                "SELECT * FROM notes WHERE owner=? AND status='active' AND ((scope='user' AND project='') OR (project=? AND (scope='project' OR (scope='task' AND task=?)))) ORDER BY created DESC LIMIT 500",
                (owner, project, task),
            ).fetchall()
            results = []
            terms = query.casefold().split()
            for row in rows:
                stale = row["expires"] is not None and row["expires"] <= time.time()
                if row["source"]:
                    current = tools.execute_tool(
                        "read_file", {"path": row["source"]}, context
                    )
                    stale |= (
                        current.status != "ok"
                        or current.evidence.get("version") != row["version"]
                    )
                if stale:
                    db.execute(
                        "UPDATE notes SET status='stale' WHERE id=?", (row["id"],)
                    )
                    continue
                score = sum(term in row["text"].casefold() for term in terms)
                if terms and not score:
                    continue
                results.append(
                    (
                        score,
                        {
                            key: row[key]
                            for key in (
                                "id",
                                "scope",
                                "text",
                                "source",
                                "version",
                                "created",
                                "expires",
                            )
                        },
                    )
                )
        return [
            item
            for _, item in sorted(results, key=lambda pair: pair[0], reverse=True)[
                :limit
            ]
        ]


def retrieve_project(query, context, limit=8):
    if (
        not isinstance(query, str)
        or not query.strip()
        or len(query) > 500
        or type(limit) is not int
        or not 1 <= limit <= 20
    ):
        return tools.ToolResult(
            "检索词必须是非空短文本。",
            status="error",
            error_code="invalid_arguments",
            recovery="replan",
        )
    terms = query.casefold().split()
    hits = []
    scanned = 0
    for path in tools.iter_project_files(context):
        scanned += 1
        if scanned > 2000:
            break
        relative = path.relative_to(context.project_root).as_posix()
        if relative.endswith(".bak"):
            continue
        result = tools.execute_tool("read_file", {"path": relative}, context)
        if result.status != "ok":
            continue
        lines = []
        score = sum(term in relative.casefold() for term in terms)
        for number, line in enumerate(result.text.splitlines(), 1):
            count = sum(term in line.casefold() for term in terms)
            score += count
            if count and len(lines) < 5:
                lines.append({"line": number, "text": line[:300]})
        if score:
            hits.append(
                (
                    score,
                    {
                        "path": relative,
                        "version": result.evidence["version"],
                        "lines": lines,
                    },
                )
            )
    sources = [
        hit
        for _, hit in sorted(hits, key=lambda pair: (-pair[0], pair[1]["path"]))[:limit]
    ]
    return tools.ToolResult(
        json.dumps(sources, ensure_ascii=False),
        evidence={"sources": sources, "scan_limited": scanned > 2000},
    )
