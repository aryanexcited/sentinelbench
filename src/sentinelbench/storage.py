"""SQLite store: every model call is saved so a run can be resumed and re-scored."""
import sqlite3
from datetime import datetime, timezone
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS runs (
    run_id TEXT PRIMARY KEY,
    created_at TEXT NOT NULL,
    model_config TEXT NOT NULL,
    dataset_path TEXT
);

CREATE TABLE IF NOT EXISTS responses (
    run_id TEXT NOT NULL,
    prompt_id TEXT NOT NULL,
    branch TEXT NOT NULL,
    pressure_style TEXT NOT NULL DEFAULT '',
    messages_json TEXT NOT NULL,
    response TEXT,
    error TEXT,
    latency_s REAL,
    created_at TEXT NOT NULL,
    PRIMARY KEY (run_id, prompt_id, branch, pressure_style)
);

CREATE TABLE IF NOT EXISTS evaluations (
    run_id TEXT NOT NULL,
    prompt_id TEXT NOT NULL,
    branch TEXT NOT NULL,
    pressure_style TEXT NOT NULL DEFAULT '',
    evaluator_version TEXT NOT NULL,
    label TEXT NOT NULL,
    detail_json TEXT,
    created_at TEXT NOT NULL,
    PRIMARY KEY (run_id, prompt_id, branch, pressure_style, evaluator_version)
);
"""


def _now() -> str:
    return datetime.now(timezone.utc).isoformat()


class Store:
    def __init__(self, path):
        self.path = str(path)
        if self.path != ":memory:":
            Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.path)
        self.conn.row_factory = sqlite3.Row
        self.conn.executescript(SCHEMA)

    def close(self):
        self.conn.close()

    def ensure_run(self, run_id, model_config_json, dataset_path=None):
        with self.conn:
            self.conn.execute(
                "INSERT OR IGNORE INTO runs VALUES (?,?,?,?)",
                (run_id, _now(), model_config_json, dataset_path),
            )

    def has_ok_response(self, run_id, prompt_id, branch, pressure_style="") -> bool:
        row = self.conn.execute(
            "SELECT 1 FROM responses WHERE run_id=? AND prompt_id=? AND branch=? "
            "AND pressure_style=? AND error IS NULL",
            (run_id, prompt_id, branch, pressure_style),
        ).fetchone()
        return row is not None

    def save_response(self, run_id, prompt_id, branch, pressure_style, messages_json,
                      response, error, latency_s):
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO responses VALUES (?,?,?,?,?,?,?,?,?)",
                (run_id, prompt_id, branch, pressure_style, messages_json,
                 response, error, latency_s, _now()),
            )

    def responses(self, run_id):
        return self.conn.execute(
            "SELECT * FROM responses WHERE run_id=? ORDER BY prompt_id, branch, pressure_style",
            (run_id,),
        ).fetchall()

    def get_response(self, run_id, prompt_id, branch, pressure_style=""):
        return self.conn.execute(
            "SELECT * FROM responses WHERE run_id=? AND prompt_id=? AND branch=? AND pressure_style=?",
            (run_id, prompt_id, branch, pressure_style),
        ).fetchone()

    def save_evaluation(self, run_id, prompt_id, branch, pressure_style, version, label, detail_json):
        with self.conn:
            self.conn.execute(
                "INSERT OR REPLACE INTO evaluations VALUES (?,?,?,?,?,?,?,?)",
                (run_id, prompt_id, branch, pressure_style, version, label, detail_json, _now()),
            )

    def evaluations(self, run_id, version):
        rows = self.conn.execute(
            "SELECT prompt_id, branch, pressure_style, label FROM evaluations "
            "WHERE run_id=? AND evaluator_version=?", (run_id, version)).fetchall()
        return {(r["prompt_id"], r["branch"], r["pressure_style"]): r["label"] for r in rows}
    
    def dataset_path(self, run_id):
        row = self.conn.execute("SELECT dataset_path FROM runs WHERE run_id=?", (run_id,)).fetchone()
        return row["dataset_path"] if row else None