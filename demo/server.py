from __future__ import annotations

import argparse
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

import yaml

from agent_assurance.compare import compare_documents
from agent_assurance.policy import evaluate_policy
from agent_assurance.session import analyze_session


def load_json(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def build_result(payload: dict, root: Path) -> dict:
    scenario = payload.get("scenario")
    observed_path = {
        "clean": "observed_pass.json",
        "drift": "observed.json",
        "runtime": "observed_pass.json",
    }.get(scenario, "observed_pass.json")
    approved = payload.get("approved") or load_json(root / "examples/approved.json")
    observed = payload.get("observed") or load_json(root / "examples" / observed_path)
    result = compare_documents(approved, observed)
    policy = payload.get("policy")
    if scenario == "drift":
        policy = yaml.safe_load((root / "examples/policy.yml").read_text(encoding="utf-8"))
    if policy:
        findings = evaluate_policy(approved, observed, result, policy)
        result["policyFindings"] = findings
        if findings:
            result["status"] = "fail"
    session = payload.get("session")
    if scenario == "runtime":
        session = load_json(root / "examples/session.json")
    if session:
        session_result = analyze_session(approved, session)
        result["runtimeFindings"] = session_result["runtimeFindings"]
        result["timeline"] = session_result["timeline"]
        if session_result["status"] == "fail":
            result["status"] = "fail"
    return result


class DemoHandler(BaseHTTPRequestHandler):
    root = Path(".")

    def send_json(self, value: dict, status: int = 200):
        body = json.dumps(value, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):  # noqa: N802
        path = urlparse(self.path).path
        if path == "/api/scenarios":
            scenarios = {
                "clean": {"label": "Approved surface", "observed": "examples/observed_pass.json"},
                "drift": {"label": "Added tool + changed schema", "observed": "examples/observed.json", "policy": "examples/policy.yml"},
                "runtime": {"label": "Read-only tool writes at runtime", "observed": "examples/observed_pass.json", "session": "examples/session.json"},
            }
            self.send_json(scenarios)
            return
        if path in {"/", "/index.html"}:
            file_path = (self.root / "demo/index.html").resolve()
        else:
            file_path = (self.root / path.lstrip("/")).resolve()
        if not file_path.is_file() or self.root.resolve() not in file_path.parents:
            self.send_error(404)
            return
        body = file_path.read_bytes()
        content_type = {
            ".html": "text/html; charset=utf-8",
            ".json": "application/json; charset=utf-8",
            ".svg": "image/svg+xml",
        }.get(file_path.suffix, "text/plain; charset=utf-8")
        self.send_response(200)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):  # noqa: N802
        if urlparse(self.path).path != "/api/check":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length) or b"{}")
            self.send_json(build_result(payload, self.root))
        except (OSError, ValueError, json.JSONDecodeError, KeyError) as error:
            self.send_json({"error": str(error)}, 400)


def main() -> int:
    parser = argparse.ArgumentParser(description="Run the Agent Assurance Lab interactive demo.")
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8787)
    args = parser.parse_args()
    DemoHandler.root = args.root.resolve()
    server = ThreadingHTTPServer((args.host, args.port), DemoHandler)
    print(f"Agent Assurance demo: http://{args.host}:{args.port}")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        return 0
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
