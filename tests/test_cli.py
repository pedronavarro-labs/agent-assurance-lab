import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from agent_assurance.evidence import (
    create_signed_evidence,
    generate_ed25519_private_key,
    public_key_from_private_key,
)

REPO_ROOT = Path(__file__).resolve().parents[1]


def _run_cli(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "agent_assurance.cli", *args],
        cwd=REPO_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


class CliIntegrationTests(unittest.TestCase):
    def test_passing_static_check_exits_zero(self):
        proc = _run_cli(
            "--approved",
            "examples/approved.json",
            "--observed",
            "examples/observed_pass.json",
            "--format",
            "json",
        )
        self.assertEqual(proc.returncode, 0, proc.stderr)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["status"], "pass")
        self.assertEqual(payload["changes"], [])

    def test_sarif_output_contains_driver_metadata_and_findings(self):
        proc = _run_cli(
            "--approved",
            "examples/approved.json",
            "--observed",
            "examples/observed.json",
            "--policy",
            "examples/policy.yml",
            "--format",
            "sarif",
        )
        self.assertEqual(proc.returncode, 1)
        sarif = json.loads(proc.stdout)
        self.assertEqual(sarif["version"], "2.1.0")
        driver = sarif["runs"][0]["tool"]["driver"]
        self.assertEqual(driver["name"], "agent-assurance")
        self.assertIn("version", driver)
        self.assertIn("informationUri", driver)
        self.assertGreaterEqual(len(sarif["runs"][0]["results"]), 2)

    def test_html_report_is_written_to_output_path(self):
        with tempfile.TemporaryDirectory() as directory:
            out_file = Path(directory) / "report.html"
            proc = _run_cli(
                "--approved",
                "examples/approved.json",
                "--observed",
                "examples/observed.json",
                "--format",
                "html",
                "--output",
                str(out_file),
            )
            self.assertEqual(proc.returncode, 1)
            html_content = out_file.read_text(encoding="utf-8")
            self.assertIn("Agent Assurance report", html_content)
            self.assertIn("delete_file", html_content)

    def test_signed_evidence_verification_with_external_public_key(self):
        approved = json.loads((REPO_ROOT / "examples/approved.json").read_text(encoding="utf-8"))
        private_key = generate_ed25519_private_key()
        public_key = public_key_from_private_key(private_key)
        bundle = create_signed_evidence(approved, private_key)

        with tempfile.TemporaryDirectory() as directory:
            tmp = Path(directory)
            evidence_path = tmp / "approval-evidence.json"
            pubkey_path = tmp / "approval-public.pem"
            evidence_path.write_text(json.dumps(bundle), encoding="utf-8")
            pubkey_path.write_bytes(public_key)

            proc = _run_cli(
                "--approved",
                "examples/approved.json",
                "--observed",
                "examples/observed_pass.json",
                "--evidence",
                str(evidence_path),
                "--public-key",
                str(pubkey_path),
                "--format",
                "json",
            )
            self.assertEqual(proc.returncode, 0, proc.stderr)
            payload = json.loads(proc.stdout)
            self.assertTrue(payload["evidenceVerified"])

            # Tampering with the bundle must fail verification
            bundle["evidence"]["manifestHash"] = "0" * 64
            evidence_path.write_text(json.dumps(bundle), encoding="utf-8")
            tampered = _run_cli(
                "--approved",
                "examples/approved.json",
                "--observed",
                "examples/observed_pass.json",
                "--evidence",
                str(evidence_path),
                "--public-key",
                str(pubkey_path),
                "--format",
                "json",
            )
            self.assertNotEqual(tampered.returncode, 0)

    def test_agentreplay_jsonl_session_cli_flow(self):
        proc = _run_cli(
            "--approved",
            "examples/approved.json",
            "--observed",
            "examples/observed_pass.json",
            "--session",
            "examples/agentreplay-session.jsonl",
            "--session-format",
            "agentreplay-jsonl",
            "--format",
            "json",
        )
        self.assertEqual(proc.returncode, 1)
        payload = json.loads(proc.stdout)
        self.assertEqual(payload["status"], "fail")
        self.assertTrue(payload["runtimeFindings"])


if __name__ == "__main__":
    unittest.main()
