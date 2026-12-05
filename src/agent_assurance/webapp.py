from __future__ import annotations

import argparse
import json
import sqlite3
import time
from pathlib import Path
from typing import Any
from uuid import uuid4

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
import yaml

from .compare import compare_documents
from .policy import evaluate_policy
from .session import analyze_session


class AnalysisRequest(BaseModel):
    approved: dict[str, Any] = Field(min_length=1)
    observed: dict[str, Any] = Field(min_length=1)
    policy: dict[str, Any] | None = None
    session: dict[str, Any] | None = None
    name: str = Field(default="Untitled analysis", max_length=120)


class RunStore:
    def __init__(self, path: Path):
        self.path = path
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(self.path) as db:
            db.execute("CREATE TABLE IF NOT EXISTS runs (id TEXT PRIMARY KEY, name TEXT, status TEXT, score INTEGER, created REAL, result TEXT NOT NULL)")

    def save(self, name: str, result: dict[str, Any], score: int) -> str:
        run_id = uuid4().hex
        with sqlite3.connect(self.path) as db:
            db.execute("INSERT INTO runs VALUES (?, ?, ?, ?, ?, ?)", (run_id, name, result["status"], score, time.time(), json.dumps(result)))
        return run_id

    def list(self) -> list[dict[str, Any]]:
        with sqlite3.connect(self.path) as db:
            rows = db.execute("SELECT id,name,status,score,created FROM runs ORDER BY created DESC LIMIT 50").fetchall()
        return [{"id": r[0], "name": r[1], "status": r[2], "score": r[3], "created": r[4]} for r in rows]

    def get(self, run_id: str) -> dict[str, Any] | None:
        with sqlite3.connect(self.path) as db:
            row = db.execute("SELECT result FROM runs WHERE id=?", (run_id,)).fetchone()
        return json.loads(row[0]) if row else None


def analyze(payload: AnalysisRequest) -> tuple[dict[str, Any], int]:
    result = compare_documents(payload.approved, payload.observed)
    if payload.session:
        session = analyze_session(payload.approved, payload.session)
        result["signals"] = list(
            dict.fromkeys(result.get("signals", []) + session["comparison"].get("signals", []))
        )
        result["runtimeFindings"] = session["runtimeFindings"]
        result["timeline"] = session["timeline"]
        if session["status"] == "fail":
            result["status"] = "fail"
    findings: list[dict[str, Any]] = []
    if payload.policy:
        findings.extend(evaluate_policy(payload.approved, payload.observed, result, payload.policy))
    if findings:
        result["policyFindings"] = findings
        result["status"] = "fail"
    all_findings = result.get("policyFindings", []) + result.get("runtimeFindings", [])
    score = 4 if result["status"] == "pass" else min(99, 48 + len(result["changes"]) * 10 + len(all_findings) * 18)
    result["riskScore"] = score
    result["runMeta"] = {"engine": "agent-assurance", "version": "1.0.0-alpha", "deterministic": True}
    return result, score


def create_app(root: Path | None = None, db_path: Path | None = None) -> FastAPI:
    root = (root or Path.cwd()).resolve()
    store = RunStore(db_path or root / ".agent-assurance/runs.sqlite3")
    app = FastAPI(title="Boundary Signal", version="1.0.0-alpha", docs_url="/api/docs", redoc_url="/api/redoc")

    @app.get("/api/v1/health")
    def health():
        return {"status": "ok", "service": "agent-assurance", "version": app.version}

    @app.get("/api/scenarios")
    def scenarios():
        return {
            "clean": {"label": "Approved surface"},
            "drift": {"label": "Added tool + changed schema"},
            "runtime": {"label": "Read-only tool writes at runtime"},
        }

    @app.post("/api/check")
    def legacy_check(payload: dict[str, Any]):
        scenario = payload.get("scenario", "clean")
        observed_name = "observed.json" if scenario == "drift" else "observed_pass.json"
        analysis = AnalysisRequest(
            name=f"Demo: {scenario}",
            approved=json.loads((root / "examples/approved.json").read_text(encoding="utf-8")),
            observed=json.loads((root / "examples" / observed_name).read_text(encoding="utf-8")),
            policy=yaml.safe_load((root / "examples/policy.yml").read_text(encoding="utf-8")) if scenario == "drift" else None,
            session=json.loads((root / "examples/session.json").read_text(encoding="utf-8")) if scenario == "runtime" else None,
        )
        result, _ = analyze(analysis)
        return result

    @app.get("/api/v1/runs")
    def runs():
        return {"items": store.list()}

    @app.post("/api/v1/runs", status_code=201)
    def create_run(payload: AnalysisRequest):
        result, score = analyze(payload)
        run_id = store.save(payload.name, result, score)
        return {"id": run_id, "result": result}

    @app.get("/api/v1/runs/{run_id}")
    def get_run(run_id: str):
        result = store.get(run_id)
        if result is None:
            raise HTTPException(status_code=404, detail="Run not found")
        return result

    @app.get("/")
    def frontend():
        return FileResponse(root / "demo/index.html")

    @app.get("/assets/attack-story.svg")
    def attack_story():
        return FileResponse(root / "docs/attack-story.svg", media_type="image/svg+xml")

    @app.get("/brand/logo")
    def brand_logo():
        return FileResponse(root / "brand/boundary-signal-logo.png", media_type="image/png")

    demo_dir = root / "demo"
    if demo_dir.is_dir():
        app.mount("/assets", StaticFiles(directory=demo_dir), name="assets")
    return app


app = create_app()


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the Agent Assurance Lab 1.0 web application.")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8787)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    import uvicorn

    uvicorn.run(create_app(args.root), host=args.host, port=args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
