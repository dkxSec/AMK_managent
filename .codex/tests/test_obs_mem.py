import json
import os
import subprocess
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[2]
OBS_MEM = REPO_ROOT / ".codex" / "bin" / "obs-mem"


class ObsMemCliTest(unittest.TestCase):
    def run_obs_mem(self, vault: Path, *args: str) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env["OBS_MEM_VAULT"] = str(vault)
        env["OBS_MEM_NOW"] = "2026-05-08T10:11:12+08:00"
        return subprocess.run(
            [str(OBS_MEM), *args],
            cwd=REPO_ROOT,
            env=env,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )

    def test_event_appends_redacted_jsonl(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)

            result = self.run_obs_mem(
                vault,
                "event",
                "--project",
                "Workplace",
                "--type",
                "command",
                "--category",
                "verification",
                "--cmd",
                "OPENAI_API_KEY=sk-test1234567890abcdef pnpm test",
                "--status",
                "failed",
                "--note",
                "token=secret-token-value",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            raw_log = vault / "70-Agent-Memory" / "Raw" / "2026-05-08.jsonl"
            self.assertTrue(raw_log.exists())
            event = json.loads(raw_log.read_text().strip())
            self.assertEqual(event["project"], "Workplace")
            self.assertEqual(event["type"], "command")
            self.assertEqual(event["category"], "verification")
            self.assertEqual(event["status"], "failed")
            self.assertIn("[REDACTED]", event["command"])
            self.assertNotIn("sk-test", event["command"])
            self.assertIn("[REDACTED]", event["note"])

    def test_session_end_writes_markdown_summary_from_events(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)
            self.run_obs_mem(
                vault,
                "event",
                "--project",
                "Workplace",
                "--type",
                "command",
                "--category",
                "verification",
                "--cmd",
                "pnpm test",
                "--status",
                "failed",
                "--note",
                "缺少依赖，随后通过 pnpm install 修复",
            )
            self.run_obs_mem(
                vault,
                "event",
                "--project",
                "Workplace",
                "--type",
                "file",
                "--file",
                "src/app.ts",
                "--status",
                "changed",
            )

            result = self.run_obs_mem(
                vault,
                "session-end",
                "--project",
                "Workplace",
                "--goal",
                "实现 agent memory 记录脚本",
                "--summary",
                "补齐事件记录和会话总结写入。",
                "--slug",
                "agent-memory-script",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            note = vault / "70-Agent-Memory" / "Sessions" / "2026-05-08-agent-memory-script.md"
            self.assertTrue(note.exists())
            content = note.read_text()
            self.assertIn("type: agent-session", content)
            self.assertIn("实现 agent memory 记录脚本", content)
            self.assertIn("## 分类摘要", content)
            self.assertIn("- file: 1", content)
            self.assertIn("- verification: 1", content)
            self.assertIn("pnpm test", content)
            self.assertIn("src/app.ts", content)
            self.assertIn("缺少依赖", content)

    def test_snapshot_updates_project_status_and_search_finds_it(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)

            snapshot = self.run_obs_mem(
                vault,
                "snapshot",
                "--project",
                "Workplace",
                "--state",
                "第二步 obs-mem 脚本开发中",
                "--next",
                "接入 AGENTS.md 和 Claude hooks",
                "--command",
                "python -m unittest .codex/tests/test_obs_mem.py",
            )
            self.assertEqual(snapshot.returncode, 0, snapshot.stderr)

            status_note = vault / "70-Agent-Memory" / "Projects" / "Workplace Status.md"
            self.assertTrue(status_note.exists())
            self.assertIn("第二步 obs-mem 脚本开发中", status_note.read_text())

            search = self.run_obs_mem(vault, "search", "obs-mem")
            self.assertEqual(search.returncode, 0, search.stderr)
            self.assertIn("Workplace Status.md", search.stdout)
            self.assertIn("obs-mem", search.stdout)


if __name__ == "__main__":
    unittest.main()
