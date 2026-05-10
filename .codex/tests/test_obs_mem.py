import importlib.machinery
import importlib.util
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from unittest import mock
from pathlib import Path
from typing import Optional


REPO_ROOT = Path(__file__).resolve().parents[2]
OBS_MEM = REPO_ROOT / ".codex" / "bin" / "obs-mem"
WORKSPACE_ROOT = REPO_ROOT.parent
CLAUDE_HOOK = WORKSPACE_ROOT / ".claude" / "hooks" / "agent-memory.py"
CODEX_STOP_HOOK = Path("/Users/dkx/.codex/hooks/obs_mem_session_end.py")


def load_obs_mem_module():
    loader = importlib.machinery.SourceFileLoader("obs_mem_cli", str(OBS_MEM))
    spec = importlib.util.spec_from_loader("obs_mem_cli", loader)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load_python_script(path: Path, module_name: str):
    loader = importlib.machinery.SourceFileLoader(module_name, str(path))
    spec = importlib.util.spec_from_loader(module_name, loader)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class ObsMemCliTest(unittest.TestCase):
    def run_obs_mem(
        self,
        vault: Path,
        *args: str,
        cwd: Optional[Path] = None,
        env_extra: Optional[dict[str, str]] = None,
        set_vault: bool = True,
    ) -> subprocess.CompletedProcess[str]:
        env = os.environ.copy()
        env.pop("OBS_MEM_PROJECT", None)
        env.pop("OBS_MEM_VAULT", None)
        if set_vault:
            env["OBS_MEM_VAULT"] = str(vault)
        env["OBS_MEM_NOW"] = "2026-05-08T10:11:12+08:00"
        if env_extra:
            env.update(env_extra)
        return subprocess.run(
            [str(OBS_MEM), *args],
            cwd=cwd or REPO_ROOT,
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
            raw_log = vault / "99-系统记录" / "Raw" / "workplace" / "2026-05-08.jsonl"
            self.assertTrue(raw_log.exists())
            event = json.loads(raw_log.read_text().strip())
            self.assertEqual(event["project"], "Workplace")
            self.assertEqual(event["workspace"], str(REPO_ROOT.parent))
            self.assertEqual(event["repo"], "Knowledge")
            self.assertEqual(event["type"], "command")
            self.assertEqual(event["category"], "verification")
            self.assertEqual(event["status"], "failed")
            self.assertIn("[REDACTED]", event["command"])
            self.assertNotIn("sk-test", event["command"])
            self.assertIn("[REDACTED]", event["note"])

    def test_session_end_writes_progress(self) -> None:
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
            note = vault / "99-系统记录" / "Sessions" / "workplace" / "2026-05-08-agent-memory-script.md"
            self.assertTrue(note.exists())
            content = note.read_text()
            self.assertIn("type: agent-session", content)
            self.assertIn(f"workspace: {REPO_ROOT.parent}", content)
            self.assertIn("实现 agent memory 记录脚本", content)
            self.assertIn("## 分类摘要", content)
            self.assertIn("- file: 1", content)
            self.assertIn("- verification: 1", content)
            self.assertIn("pnpm test", content)
            self.assertIn("src/app.ts", content)
            self.assertIn("缺少依赖", content)
            semantic_note = vault / "20-报错解决" / "workplace" / "2026-05-08--agent-memory-script--workplace.md"
            self.assertFalse(semantic_note.exists())
            change_note = vault / "10-projects" / "workplace" / "changes" / "2026-05-08--agent-memory-script--workplace.md"
            self.assertTrue(change_note.exists())
            change_content = change_note.read_text(encoding="utf-8")
            self.assertIn("type: change-record", change_content)
            self.assertIn("project: Workplace", change_content)
            self.assertIn("source_session: 99-系统记录/Sessions/workplace/2026-05-08-agent-memory-script.md", change_content)
            self.assertIn("# 实现 agent memory 记录脚本 — 2026-05-08", change_content)
            self.assertIn("暂未捕获修改前内容；Phase 3 将通过 --capture-diff 写入。", change_content)
            self.assertIn("src/app.ts", change_content)
            self.assertIn("pnpm test", change_content)

            progress = vault / "10-projects" / "workplace" / "progress.md"
            self.assertTrue(progress.exists())
            progress_content = progress.read_text(encoding="utf-8")
            marker = "<!-- 新条目追加到此行下方 -->"
            self.assertIn("updated: 2026-05-08", progress_content)
            self.assertLess(progress_content.index(marker), progress_content.index("## 2026-05-08 10:11 — 实现 agent memory 记录脚本"))
            self.assertIn("> [!summary]- 概览", progress_content)
            self.assertIn("> **分类**: fix | **Agent**: codex", progress_content)
            self.assertIn("> **影响文件**: `src/app.ts`", progress_content)
            self.assertIn("**变更摘要**: 补齐事件记录和会话总结写入。", progress_content)
            self.assertIn("- [[10-projects/workplace/changes/2026-05-08--agent-memory-script--workplace|📋 变更详情]]", progress_content)
            self.assertIn("- [[99-系统记录/Sessions/workplace/2026-05-08-agent-memory-script|🗂 Session 记录]]", progress_content)
            self.assertIn("- 项目状态：[[10-projects/workplace/status]]", content)
            self.assertIn("- 变更记录：[[10-projects/workplace/changes/2026-05-08--agent-memory-script--workplace]]", content)

    def test_session_end_can_write_legacy_semantic_note_when_requested(self) -> None:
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
            )

            result = self.run_obs_mem(
                vault,
                "session-end",
                "--project",
                "Workplace",
                "--goal",
                "legacy semantic compatibility",
                "--summary",
                "按需写旧编号语义笔记。",
                "--slug",
                "legacy-semantic",
                "--legacy-semantic",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            semantic_note = vault / "20-报错解决" / "workplace" / "2026-05-08--legacy-semantic--workplace.md"
            self.assertTrue(semantic_note.exists())
            semantic_content = semantic_note.read_text(encoding="utf-8")
            self.assertIn("category: 报错解决", semantic_content)
            self.assertIn("source_session: 99-系统记录/Sessions/workplace/2026-05-08-legacy-semantic.md", semantic_content)

    def test_change_record_with_diff(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            vault = root / "vault"
            project_dir = root / "Project"
            project_dir.mkdir()
            project_dir.joinpath(".agent-memory.json").write_text(
                json.dumps({"project": "Workplace", "vault": str(vault)}),
                encoding="utf-8",
            )
            before_file = root / "before-files.json"
            before_file.write_text(
                json.dumps(
                    {
                        "src/app.py": "print('before')\npassword=old-secret-value\n",
                    },
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )
            diff_lines = [
                "diff --git a/src/app.py b/src/app.py",
                "index 1111111..2222222 100644",
                "--- a/src/app.py",
                "+++ b/src/app.py",
                "@@ -1,1 +1,120 @@",
                "+OPENAI_API_KEY=sk-abc123456789",
            ]
            diff_lines.extend(f"+generated line {index}" for index in range(120))
            mock_diff = "\n".join(diff_lines)
            obs_mem = load_obs_mem_module()

            def fake_run(command, **kwargs):
                if command == ["git", "diff", "HEAD"]:
                    return subprocess.CompletedProcess(command, 0, mock_diff, "")
                if command[:2] == ["git", "branch"]:
                    return subprocess.CompletedProcess(command, 0, "codex/test\n", "")
                if command[:3] == ["git", "rev-parse", "--short"]:
                    return subprocess.CompletedProcess(command, 0, "abc1234\n", "")
                if command[:3] == ["git", "rev-parse", "--show-toplevel"]:
                    return subprocess.CompletedProcess(command, 0, str(project_dir) + "\n", "")
                return subprocess.CompletedProcess(command, 1, "", "")

            old_cwd = Path.cwd()
            old_env = {key: os.environ.get(key) for key in ["OBS_MEM_VAULT", "OBS_MEM_NOW", "OBS_MEM_PROJECT"]}
            try:
                os.chdir(project_dir)
                os.environ["OBS_MEM_VAULT"] = str(vault)
                os.environ["OBS_MEM_NOW"] = "2026-05-08T10:11:12+08:00"
                os.environ.pop("OBS_MEM_PROJECT", None)
                with mock.patch.object(obs_mem.subprocess, "run", side_effect=fake_run):
                    result = obs_mem.main(
                        [
                            "session-end",
                            "--project",
                            "Workplace",
                            "--goal",
                            "Phase 3 diff capture",
                            "--summary",
                            "记录修改前和 diff。",
                            "--slug",
                            "phase3-diff",
                            "--capture-diff",
                            "--before-files",
                            str(before_file),
                        ]
                    )
            finally:
                os.chdir(old_cwd)
                for key, value in old_env.items():
                    if value is None:
                        os.environ.pop(key, None)
                    else:
                        os.environ[key] = value

            self.assertEqual(result, 0)
            change_note = vault / "10-projects" / "workplace" / "changes" / "2026-05-08--phase3-diff--workplace.md"
            self.assertTrue(change_note.exists())
            change_content = change_note.read_text(encoding="utf-8")
            self.assertIn("## 修改前", change_content)
            self.assertIn("### `src/app.py`", change_content)
            self.assertIn("print('before')", change_content)
            self.assertIn("password=[REDACTED]", change_content)
            self.assertNotIn("old-secret-value", change_content)
            self.assertIn("## 修改后", change_content)
            self.assertIn("```diff", change_content)
            self.assertIn("diff --git a/src/app.py b/src/app.py", change_content)
            self.assertIn("OPENAI_API_KEY=[REDACTED]", change_content)
            self.assertNotIn("sk-abc123456789", change_content)
            self.assertIn("（截断，原始共 126 行）", change_content)

    def test_capture_git_diff_redaction(self) -> None:
        obs_mem = load_obs_mem_module()
        diff = "\n".join(
            [
                "diff --git a/app.py b/app.py",
                "+token=sk-abc123456789",
                "Binary files a/image.png and b/image.png differ",
            ]
        )

        def fake_run(command, **kwargs):
            self.assertEqual(command, ["git", "diff", "HEAD"])
            self.assertEqual(kwargs["cwd"], Path("/tmp/workspace"))
            return subprocess.CompletedProcess(command, 0, diff, "")

        with mock.patch.object(obs_mem.subprocess, "run", side_effect=fake_run):
            output = obs_mem.capture_git_diff(Path("/tmp/workspace"))

        self.assertIn("[REDACTED]", output)
        self.assertNotIn("sk-abc123456789", output)
        self.assertNotIn("Binary files", output)

    def test_snapshot_writes_to_projects(self) -> None:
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

            project_status = vault / "10-projects" / "workplace" / "status.md"
            self.assertTrue(project_status.exists())
            project_status_content = project_status.read_text(encoding="utf-8")
            self.assertIn("type: project-status", project_status_content)
            self.assertIn("last_agent:", project_status_content)
            self.assertIn("health:", project_status_content)
            for heading in ["## 概述", "## 技术栈", "## 关键路径", "## 依赖与接口"]:
                self.assertIn(heading, project_status_content)
            self.assertIn("第二步 obs-mem 脚本开发中", project_status_content)

            legacy_status = vault / "10-项目状态" / "workplace" / "Status.md"
            self.assertFalse(legacy_status.exists())

            search = self.run_obs_mem(vault, "search", "obs-mem")
            self.assertEqual(search.returncode, 0, search.stderr)
            self.assertIn("10-projects/workplace/status.md", search.stdout)
            self.assertIn("obs-mem", search.stdout)

    def test_distill_writes_candidates_without_promoting_them(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)
            sessions = vault / "99-系统记录" / "Sessions" / "workplace"
            sessions.mkdir(parents=True)
            (sessions / "2026-05-08-debug-agent-memory.md").write_text(
                """---
created: 2026-05-08
type: agent-session
project: Workplace
---

# 2026-05-08 Workplace Session

## 目标

修复 agent memory 记录

## 改动摘要

- 增加 Claude hooks 和 Codex 规则。

## 失败和修复

- hooks 从错误 cwd 写入；通过固定 OBS_MEM_VAULT 修复。

## 验证结果

python3 .codex/tests/test_obs_mem.py: OK

## 后续行动

- [ ] 将稳定流程提炼为 skill。
""",
                encoding="utf-8",
            )
            raw_dir = vault / "99-系统记录" / "Raw" / "workplace"
            raw_dir.mkdir(parents=True)
            raw_dir.joinpath("2026-05-08.jsonl").write_text(
                "\n".join(
                    [
                        json.dumps(
                            {
                                "project": "Workplace",
                                "date": "2026-05-08",
                                "type": "failure",
                                "category": "issue",
                                "status": "failed",
                                "command": "obs-mem event",
                                "file": "",
                                "note": "未设置 OBS_MEM_VAULT 导致写入错误目录，修复为强制设置 vault",
                            },
                            ensure_ascii=False,
                        ),
                        json.dumps(
                            {
                                "project": "Workplace",
                                "date": "2026-05-08",
                                "type": "decision",
                                "category": "skill-candidate",
                                "status": "ok",
                                "command": "",
                                "file": "AGENTS.md",
                                "note": "非纯问答任务结束时默认写 session-end 和 snapshot",
                            },
                            ensure_ascii=False,
                        ),
                        json.dumps(
                            {
                                "project": "Workplace",
                                "date": "2026-05-08",
                                "type": "command",
                                "category": "verification",
                                "status": "ok",
                                "command": "python3 .codex/tests/test_obs_mem.py",
                                "file": "",
                                "note": "测试通过",
                            },
                            ensure_ascii=False,
                        ),
                    ]
                )
                + "\n",
                encoding="utf-8",
            )

            result = self.run_obs_mem(
                vault,
                "distill",
                "--project",
                "Workplace",
                "--date",
                "2026-05-08",
                "--min-sessions",
                "3",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            note = vault / "90-待整理" / "Distill-Candidates" / "workplace" / "2026-05-08-candidates.md"
            self.assertTrue(note.exists())
            content = note.read_text(encoding="utf-8")
            self.assertIn("type: agent-distillation", content)
            self.assertIn("Sessions reviewed: 1", content)
            self.assertIn("样本不足", content)
            self.assertIn("## Skill Candidates", content)
            self.assertIn("非纯问答任务结束时默认写 session-end 和 snapshot", content)
            self.assertIn("## Incident Candidates", content)
            self.assertIn("未设置 OBS_MEM_VAULT", content)
            self.assertIn("## Runbook Candidates", content)
            self.assertIn("python3 .codex/tests/test_obs_mem.py", content)
            self.assertFalse((vault / "70-复用手册" / "非纯问答任务结束时默认写 session-end 和 snapshot.md").exists())

    def test_distill_cross_project_includes_multiple_projects(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)
            for project_slug, project_name, note in [
                ("workplace", "Workplace", "Workplace session 提炼 obs-mem 验证流程"),
                ("projectbeta", "ProjectBeta", "ProjectBeta session 提炼 API 401 排查流程"),
            ]:
                sessions = vault / "99-系统记录" / "Sessions" / project_slug
                sessions.mkdir(parents=True)
                sessions.joinpath(f"2026-05-08-{project_slug}.md").write_text(
                    f"""---
created: 2026-05-08
type: agent-session
project: {project_name}
---

# {project_name} Session

- {note}
""",
                    encoding="utf-8",
                )
                raw_dir = vault / "99-系统记录" / "Raw" / project_slug
                raw_dir.mkdir(parents=True)
                raw_dir.joinpath("2026-05-08.jsonl").write_text(
                    json.dumps(
                        {
                            "project": project_name,
                            "date": "2026-05-08",
                            "type": "decision",
                            "category": "skill-candidate",
                            "status": "ok",
                            "note": f"{project_name} 可复用流程",
                        },
                        ensure_ascii=False,
                    )
                    + "\n",
                    encoding="utf-8",
                )
                change = vault / "10-projects" / project_slug / "changes" / f"2026-05-08--{project_slug}.md"
                change.parent.mkdir(parents=True)
                change.write_text(f"project: {project_name}\n\n- {project_name} change 提炼项\n", encoding="utf-8")

            result = self.run_obs_mem(
                vault,
                "distill",
                "--project",
                "Workplace",
                "--date",
                "2026-05-08",
                "--cross-project",
                "--min-sessions",
                "1",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            note = vault / "90-待整理" / "Distill-Candidates" / "cross-project" / "2026-05-08-candidates.md"
            self.assertTrue(note.exists())
            content = note.read_text(encoding="utf-8")
            self.assertIn("project: cross-project", content)
            self.assertIn("Sessions reviewed: 2", content)
            self.assertIn("Raw events reviewed: 2", content)
            self.assertIn("Workplace 可复用流程", content)
            self.assertIn("ProjectBeta 可复用流程", content)
            self.assertIn("[[99-系统记录/Sessions/workplace/2026-05-08-workplace]]", content)
            self.assertIn("[[99-系统记录/Sessions/projectbeta/2026-05-08-projectbeta]]", content)
            self.assertIn("[[10-projects/projectbeta/changes/2026-05-08--projectbeta]]", content)

    def test_distill_output_to_library(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)
            raw_dir = vault / "99-系统记录" / "Raw" / "workplace"
            raw_dir.mkdir(parents=True)
            raw_dir.joinpath("2026-05-08.jsonl").write_text(
                "\n".join(
                    [
                        json.dumps(
                            {
                                "project": "Workplace",
                                "date": "2026-05-08",
                                "type": "failure",
                                "category": "issue",
                                "status": "failed",
                                "note": "API 中转站 401 认证冲突",
                            },
                            ensure_ascii=False,
                        ),
                        json.dumps(
                            {
                                "project": "Workplace",
                                "date": "2026-05-08",
                                "type": "decision",
                                "category": "skill-candidate",
                                "status": "ok",
                                "note": "知识库迁移检查清单",
                            },
                            ensure_ascii=False,
                        ),
                        json.dumps(
                            {
                                "project": "Workplace",
                                "date": "2026-05-08",
                                "type": "command",
                                "category": "config",
                                "status": "ok",
                                "note": "OBS_MEM_VAULT 环境变量配置模式",
                            },
                            ensure_ascii=False,
                        ),
                        json.dumps(
                            {
                                "project": "Workplace",
                                "date": "2026-05-08",
                                "type": "decision",
                                "category": "decision",
                                "status": "ok",
                                "note": "跨项目经验库默认人工复核后沉淀",
                            },
                            ensure_ascii=False,
                        ),
                    ]
                )
                + "\n",
                encoding="utf-8",
            )

            result = self.run_obs_mem(
                vault,
                "distill",
                "--project",
                "Workplace",
                "--date",
                "2026-05-08",
                "--output-to-library",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertFalse((vault / "90-待整理" / "Distill-Candidates" / "workplace" / "2026-05-08-candidates.md").exists())
            expected = {
                "20-library/errors/2026-05-08-workplace-incident-candidates.md": ("API 中转站 401 认证冲突", "category: errors"),
                "20-library/playbooks/2026-05-08-workplace-skill-candidates.md": ("知识库迁移检查清单", "category: playbooks"),
                "20-library/tooling/2026-05-08-workplace-runbook-candidates.md": ("OBS_MEM_VAULT 环境变量配置模式", "category: tooling"),
                "20-library/decisions/2026-05-08-workplace-decision-candidates.md": ("跨项目经验库默认人工复核后沉淀", "category: decisions"),
            }
            for relative_path, expectations in expected.items():
                note = vault / relative_path
                self.assertTrue(note.exists(), relative_path)
                content = note.read_text(encoding="utf-8")
                self.assertIn("type: library-entry", content)
                if isinstance(expectations, tuple):
                    for expected_text in expectations:
                        self.assertIn(expected_text, content)
                else:
                    self.assertIn(expectations, content)

    def test_project_resolution_from_env_and_config_writes_project_directories(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            project_dir = Path(tmp) / "Alpha Project"
            project_dir.mkdir()
            project_dir.joinpath(".agent-memory.json").write_text(
                json.dumps({"project": "Alpha Project", "vault": str(vault)}),
                encoding="utf-8",
            )

            config_result = self.run_obs_mem(
                vault,
                "event",
                "--type",
                "note",
                "--note",
                "from config",
                cwd=project_dir,
                set_vault=False,
            )
            self.assertEqual(config_result.returncode, 0, config_result.stderr)
            config_raw = vault / "99-系统记录" / "Raw" / "alpha-project" / "2026-05-08.jsonl"
            self.assertTrue(config_raw.exists())
            config_event = json.loads(config_raw.read_text().strip())
            self.assertEqual(config_event["project"], "Alpha Project")

            env_result = self.run_obs_mem(
                vault,
                "event",
                "--type",
                "note",
                "--note",
                "from env",
                cwd=project_dir,
                env_extra={"OBS_MEM_PROJECT": "Beta Project"},
            )
            self.assertEqual(env_result.returncode, 0, env_result.stderr)
            env_raw = vault / "99-系统记录" / "Raw" / "beta-project" / "2026-05-08.jsonl"
            self.assertTrue(env_raw.exists())
            env_event = json.loads(env_raw.read_text().strip())
            self.assertEqual(env_event["project"], "Beta Project")

    def test_legacy_flat_paths_remain_readable(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)
            legacy_raw = vault / "70-Agent-Memory" / "Raw"
            legacy_raw.mkdir(parents=True)
            legacy_raw.joinpath("2026-05-08.jsonl").write_text(
                json.dumps(
                    {
                        "project": "Workplace",
                        "date": "2026-05-08",
                        "type": "command",
                        "category": "verification",
                        "status": "ok",
                        "command": "legacy test command",
                        "file": "",
                        "note": "",
                    }
                )
                + "\n",
                encoding="utf-8",
            )
            legacy_sessions = vault / "70-Agent-Memory" / "Sessions"
            legacy_sessions.mkdir(parents=True)
            legacy_sessions.joinpath("2026-05-08-legacy.md").write_text(
                "project: Workplace\n\n# Legacy Session\n",
                encoding="utf-8",
            )

            result = self.run_obs_mem(vault, "distill", "--project", "Workplace", "--date", "2026-05-08")

            self.assertEqual(result.returncode, 0, result.stderr)
            content = (vault / "90-待整理" / "Distill-Candidates" / "workplace" / "2026-05-08-candidates.md").read_text(
                encoding="utf-8"
            )
            self.assertIn("legacy test command", content)
            self.assertIn("[[70-Agent-Memory/Sessions/2026-05-08-legacy]]", content)

    def test_malformed_project_config_fails_clearly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            project_dir = Path(tmp) / "Broken Project"
            project_dir.mkdir()
            project_dir.joinpath(".agent-memory.json").write_text("{not valid json", encoding="utf-8")

            result = self.run_obs_mem(vault, "event", "--type", "note", "--note", "bad", cwd=project_dir, set_vault=False)

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("invalid .agent-memory.json", result.stderr)

    def test_search_uses_vault_from_project_config(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp) / "vault"
            project_dir = Path(tmp) / "Search Project"
            project_dir.mkdir()
            project_dir.joinpath(".agent-memory.json").write_text(
                json.dumps({"project": "Search Project", "vault": str(vault)}),
                encoding="utf-8",
            )
            note = vault / "10-项目状态" / "search-project" / "Status.md"
            note.parent.mkdir(parents=True)
            note.write_text("needle from configured vault\n", encoding="utf-8")
            project_note = vault / "10-projects" / "search-project" / "changes" / "2026-05-08--needle--search-project.md"
            project_note.parent.mkdir(parents=True)
            project_note.write_text("---\nproject: Search Project\n---\nneedle from project layer\n", encoding="utf-8")

            result = self.run_obs_mem(vault, "search", "needle", cwd=project_dir, set_vault=False)

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("10-projects/search-project/changes/2026-05-08--needle--search-project.md", result.stdout)
            self.assertIn("10-项目状态/search-project/Status.md", result.stdout)
            self.assertNotIn("vault/10-项目状态", result.stdout)

    def test_unconfigured_workspace_child_uses_directory_name_instead_of_workspace_project(self) -> None:
        with tempfile.TemporaryDirectory(dir=REPO_ROOT.parent) as project_tmp, tempfile.TemporaryDirectory() as vault_tmp:
            project_dir = Path(project_tmp)
            vault = Path(vault_tmp)

            result = self.run_obs_mem(
                vault,
                "event",
                "--type",
                "note",
                "--note",
                "child fallback",
                cwd=project_dir,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            expected_slug = project_dir.name.lower()
            raw_log = vault / "99-系统记录" / "Raw" / expected_slug / "2026-05-08.jsonl"
            self.assertTrue(raw_log.exists())
            event = json.loads(raw_log.read_text(encoding="utf-8").strip())
            self.assertEqual(event["project"], project_dir.name)
            self.assertNotEqual(event["project"], "Workplace")

    def test_search_includes_projects_and_library(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)
            project_note = vault / "10-projects" / "workplace" / "changes" / "2026-05-08--project--workplace.md"
            project_note.parent.mkdir(parents=True)
            project_note.write_text("---\nproject: Workplace\nscope: project\n---\nneedle project\n", encoding="utf-8")
            library_note = vault / "20-library" / "errors" / "needle-error.md"
            library_note.parent.mkdir(parents=True)
            library_note.write_text("---\nscope: global\n---\nneedle library\n", encoding="utf-8")
            semantic = vault / "30-工具配置" / "workplace" / "2026-05-08--tooling--workplace.md"
            semantic.parent.mkdir(parents=True)
            semantic.write_text(
                "---\nproject: Workplace\nscope: project\n---\nneedle semantic\n",
                encoding="utf-8",
            )
            system = vault / "99-系统记录" / "Sessions" / "workplace" / "2026-05-08-system.md"
            system.parent.mkdir(parents=True)
            system.write_text("needle system\n", encoding="utf-8")
            legacy = vault / "70-Agent-Memory" / "Sessions" / "2026-05-08-legacy.md"
            legacy.parent.mkdir(parents=True)
            legacy.write_text("needle legacy\n", encoding="utf-8")

            default = self.run_obs_mem(vault, "search", "needle")
            self.assertEqual(default.returncode, 0, default.stderr)
            self.assertIn("10-projects/workplace/changes/2026-05-08--project--workplace.md", default.stdout)
            self.assertIn("20-library/errors/needle-error.md", default.stdout)
            self.assertIn("30-工具配置/workplace/2026-05-08--tooling--workplace.md", default.stdout)
            self.assertNotIn("99-系统记录", default.stdout)
            self.assertNotIn("70-Agent-Memory", default.stdout)

            legacy_result = self.run_obs_mem(vault, "search", "needle", "--legacy")
            self.assertEqual(legacy_result.returncode, 0, legacy_result.stderr)
            self.assertIn("30-工具配置/workplace/2026-05-08--tooling--workplace.md", legacy_result.stdout)
            self.assertNotIn("10-projects/workplace", legacy_result.stdout)
            self.assertNotIn("20-library/errors", legacy_result.stdout)

            system_result = self.run_obs_mem(vault, "search", "needle", "--system")
            self.assertEqual(system_result.returncode, 0, system_result.stderr)
            self.assertIn("99-系统记录/Sessions/workplace/2026-05-08-system.md", system_result.stdout)
            self.assertIn("70-Agent-Memory/Sessions/2026-05-08-legacy.md", system_result.stdout)

    def test_extract_summary_skips_json(self) -> None:
        obs_mem = load_obs_mem_module()
        message = """```json
{"suggestions":["不要写入 progress"]}
```

{"metadata":"noise"}

已完成 Phase 3 摘要提取逻辑。"""

        self.assertEqual(obs_mem.extract_summary(message), "已完成 Phase 3 摘要提取逻辑。")

    def test_extract_summary_empty_returns_fallback(self) -> None:
        obs_mem = load_obs_mem_module()

        self.assertEqual(obs_mem.extract_summary(""), "本轮 Agent 响应结束（无明确摘要）")

    def test_extract_title_uses_slug_if_provided(self) -> None:
        obs_mem = load_obs_mem_module()

        self.assertEqual(obs_mem.extract_title("忽略消息", "phase3-summary-quality"), "phase3 summary quality")

    def test_extract_title_no_noise(self) -> None:
        obs_mem = load_obs_mem_module()

        title = obs_mem.extract_title('{"suggestions":["noise"]}', "auto")

        self.assertRegex(title, r"^Agent 响应 \d{2}:\d{2}$")
        self.assertNotEqual(title, "Codex 自动记录本轮响应结束")

    def test_append_progress_entry_concurrency(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp).resolve()
            obs_mem = load_obs_mem_module()
            obs_mem.ensure_project_dirs(vault, "workplace", "Workplace")

            worker_code = """
import importlib.machinery
import importlib.util
import pathlib
import sys

obs_mem_path = pathlib.Path(sys.argv[1])
vault = pathlib.Path(sys.argv[2]).resolve()
index = int(sys.argv[3])
loader = importlib.machinery.SourceFileLoader(f"obs_mem_worker_{index}", str(obs_mem_path))
spec = importlib.util.spec_from_loader(f"obs_mem_worker_{index}", loader)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
module.append_progress_entry(
    vault,
    "workplace",
    f"2026-05-08 10:{10 + index}",
    f"并发写入验证 {index}",
    "验证 marker 定位和 frontmatter 更新",
    [f"src/app-{index}.ts"],
    f"[[10-projects/workplace/changes/2026-05-08--concurrency-{index}--workplace]]",
    f"[[99-系统记录/Sessions/workplace/2026-05-08-concurrency-{index}]]",
    "codex",
    "verification",
)
"""
            workers = [
                subprocess.Popen(
                    [sys.executable, "-c", worker_code, str(OBS_MEM), str(vault), str(index)],
                    cwd=REPO_ROOT,
                    text=True,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.PIPE,
                )
                for index in range(5)
            ]
            results = [worker.communicate(timeout=10) for worker in workers]
            for worker, (_, stderr) in zip(workers, results):
                self.assertEqual(worker.returncode, 0, stderr)

            path = vault / "10-projects" / "workplace" / "progress.md"
            content = path.read_text(encoding="utf-8")
            marker = "<!-- 新条目追加到此行下方 -->"
            self.assertEqual(content.count(marker), 1)
            self.assertIn("updated: 2026-05-08", content)
            for index in range(5):
                heading = f"## 2026-05-08 10:{10 + index} — 并发写入验证 {index}"
                self.assertIn(heading, content)
                self.assertLess(content.index(marker), content.index(heading))
                self.assertIn("> [!summary]- 概览", content)
                self.assertIn(f"> **影响文件**: `src/app-{index}.ts`", content)
                self.assertIn(
                    f"[[10-projects/workplace/changes/2026-05-08--concurrency-{index}--workplace|📋 变更详情]]",
                    content,
                )

    def test_progress_callout_format(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp).resolve()
            obs_mem = load_obs_mem_module()
            obs_mem.ensure_project_dirs(vault, "workplace", "Workplace")

            written = obs_mem.append_progress_entry(
                vault,
                "workplace",
                "2026-05-08 10:11",
                "Phase 2 progress 格式",
                "改用 callout 格式记录进展。",
                ["src/app.ts"],
                change_slug="2026-05-08--phase2--workplace",
                session_slug="2026-05-08-phase2",
                agent="codex",
                category="change",
                session_id="phase2-session",
            )

            self.assertTrue(written)
            content = (vault / "10-projects" / "workplace" / "progress.md").read_text(encoding="utf-8")
            self.assertIn("## 2026-05-08 10:11 — Phase 2 progress 格式", content)
            self.assertIn("> [!summary]- 概览", content)
            self.assertIn("> **分类**: change | **Agent**: codex", content)
            self.assertIn("> **影响文件**: `src/app.ts`", content)
            self.assertIn("> <!-- session_id:phase2-session -->", content)
            self.assertIn("**变更摘要**: 改用 callout 格式记录进展。", content)
            self.assertIn("- [[10-projects/workplace/changes/2026-05-08--phase2--workplace|📋 变更详情]]", content)
            self.assertIn("- [[99-系统记录/Sessions/workplace/2026-05-08-phase2|🗂 Session 记录]]", content)

    def test_progress_dedup_by_session_id(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp).resolve()
            obs_mem = load_obs_mem_module()
            obs_mem.ensure_project_dirs(vault, "workplace", "Workplace")

            first = obs_mem.append_progress_entry(
                vault,
                "workplace",
                "2026-05-08 10:11",
                "第一次写入",
                "同一 session 只保留一次。",
                ["a.py"],
                agent="codex",
                category="change",
                session_id="same-session",
            )
            second = obs_mem.append_progress_entry(
                vault,
                "workplace",
                "2026-05-08 10:12",
                "第二次写入",
                "这条不应该写入。",
                ["b.py"],
                agent="codex",
                category="change",
                session_id="same-session",
            )

            content = (vault / "10-projects" / "workplace" / "progress.md").read_text(encoding="utf-8")
            self.assertTrue(first)
            self.assertFalse(second)
            self.assertEqual(content.count("<!-- session_id:same-session -->"), 1)
            self.assertIn("第一次写入", content)
            self.assertNotIn("第二次写入", content)

    def test_progress_files_summary_short(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp).resolve()
            obs_mem = load_obs_mem_module()
            obs_mem.ensure_project_dirs(vault, "workplace", "Workplace")

            obs_mem.append_progress_entry(
                vault,
                "workplace",
                "2026-05-08 10:11",
                "短文件列表",
                "列出所有文件。",
                ["a.py", "b.py", "c.py"],
                agent="codex",
                category="change",
            )

            content = (vault / "10-projects" / "workplace" / "progress.md").read_text(encoding="utf-8")
            self.assertIn("> **影响文件**: `a.py`, `b.py`, `c.py`", content)

    def test_progress_files_summary_long(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp).resolve()
            obs_mem = load_obs_mem_module()
            obs_mem.ensure_project_dirs(vault, "workplace", "Workplace")

            obs_mem.append_progress_entry(
                vault,
                "workplace",
                "2026-05-08 10:11",
                "长文件列表",
                "只展示前两个文件和总数。",
                ["a.py", "b.py", "c.py", "d.py"],
                agent="codex",
                category="change",
            )

            content = (vault / "10-projects" / "workplace" / "progress.md").read_text(encoding="utf-8")
            self.assertIn("> **影响文件**: `a.py`, `b.py`（共 4 个）", content)

    def test_progress_files_summary_omits_absolute_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp).resolve()
            obs_mem = load_obs_mem_module()
            obs_mem.ensure_project_dirs(vault, "workplace", "Workplace")

            obs_mem.append_progress_entry(
                vault,
                "workplace",
                "2026-05-08 10:11",
                "绝对路径摘要",
                "影响文件不展示绝对路径。",
                ["/tmp/example/src/app.py", "docs/readme.md"],
                agent="codex",
                category="change",
            )

            content = (vault / "10-projects" / "workplace" / "progress.md").read_text(encoding="utf-8")
            self.assertIn("> **影响文件**: `app.py`, `docs/readme.md`", content)
            self.assertNotIn("/tmp/example", content)

    def test_search_help_registers_legacy_flag(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)

            result = self.run_obs_mem(vault, "search", "--help")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("--legacy", result.stdout)

    def test_doctor_status_and_version_report_new_context(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)
            self.run_obs_mem(vault, "event", "--project", "Workplace", "--type", "note", "--note", "doctor raw")
            self.run_obs_mem(
                vault,
                "snapshot",
                "--project",
                "Workplace",
                "--state",
                "doctor status state",
            )

            doctor = self.run_obs_mem(vault, "doctor", "--project", "Workplace")
            self.assertEqual(doctor.returncode, 0, doctor.stderr)
            self.assertIn("resolved vault:", doctor.stdout)
            self.assertIn("resolved project: Workplace", doctor.stdout)
            self.assertIn("project slug: workplace", doctor.stdout)
            self.assertIn("project dir: 10-projects/workplace/ (status.md: ✓, progress.md: ✓)", doctor.stdout)
            self.assertIn("99-系统记录/Raw/workplace/2026-05-08.jsonl", doctor.stdout)
            for legacy_dir in [
                "10-项目状态",
                "20-报错解决",
                "30-工具配置",
                "40-项目变更记录",
                "50-想法碰撞",
                "60-学习记录",
                "70-复用手册",
                "70-Agent-Memory",
                "80-协作上下文",
            ]:
                self.assertFalse((vault / legacy_dir).exists(), legacy_dir)

            progress = vault / "10-projects" / "workplace" / "progress.md"
            progress.write_text(
                """---
created: 2026-05-08
updated: 2026-05-08
type: progress
project: Workplace
---

# Workplace 变更日志

<!-- 新条目追加到此行下方 -->

## 2026-05-08 10:11 — doctor recent change

- **变更**: 验证 status 输出最近变更
""",
                encoding="utf-8",
            )
            change_dir = vault / "10-projects" / "workplace" / "changes"
            change_dir.mkdir(parents=True, exist_ok=True)
            (change_dir / "2026-05-08--doctor--workplace.md").write_text("change record\n", encoding="utf-8")

            status = self.run_obs_mem(vault, "status", "--project", "Workplace")
            self.assertEqual(status.returncode, 0, status.stderr)
            self.assertIn("10-projects/workplace/status.md", status.stdout)
            self.assertIn("legacy project status: none", status.stdout)
            self.assertIn("99-系统记录/Raw/workplace/2026-05-08.jsonl", status.stdout)
            self.assertIn("recent changes:", status.stdout)
            self.assertIn("- 2026-05-08 10:11 — doctor recent change", status.stdout)
            self.assertIn("change records: 1 files", status.stdout)

            version = subprocess.run(
                [str(OBS_MEM), "--version"],
                cwd=REPO_ROOT,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=False,
            )
            self.assertEqual(version.returncode, 0, version.stderr)
            self.assertRegex(version.stdout, r"obs-mem 0\.3\.0")

    def test_init_project_creates_standard_project_files_idempotently(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)

            first = self.run_obs_mem(
                vault,
                "init-project",
                "Alpha Project",
                "--workspace",
                "/tmp/alpha-project",
            )

            self.assertEqual(first.returncode, 0, first.stderr)
            project_dir = vault / "10-projects" / "alpha-project"
            self.assertTrue((project_dir / "status.md").exists())
            self.assertTrue((project_dir / "progress.md").exists())
            self.assertTrue((project_dir / "rules.md").exists())
            self.assertTrue((project_dir / "changes").is_dir())

            status = (project_dir / "status.md").read_text(encoding="utf-8")
            for heading in [
                "## 概述",
                "## 技术栈",
                "## 关键路径",
                "## 运行方式",
                "## 当前状态",
                "## 已知问题",
                "## 下一步行动",
                "## 依赖与接口",
            ]:
                self.assertIn(heading, status)
            self.assertIn("type: project-status", status)
            self.assertIn("project: Alpha Project", status)
            self.assertIn("workspace: /tmp/alpha-project", status)
            self.assertIn("health: unknown", status)

            progress = (project_dir / "progress.md").read_text(encoding="utf-8")
            self.assertIn("type: progress", progress)
            self.assertIn("project: Alpha Project", progress)
            self.assertIn("<!-- 新条目追加到此行下方 -->", progress)

            rules = (project_dir / "rules.md").read_text(encoding="utf-8")
            self.assertIn("type: project-rules", rules)
            self.assertIn("## agent 行为指引", rules)

            for path in [
                vault / "20-library" / "errors",
                vault / "20-library" / "patterns",
                vault / "20-library" / "playbooks",
                vault / "20-library" / "tooling",
                vault / "20-library" / "decisions",
            ]:
                self.assertTrue(path.is_dir())
            self.assertFalse((vault / "projects").exists())
            self.assertFalse((vault / "library").exists())
            for legacy_dir in [
                "10-项目状态",
                "20-报错解决",
                "30-工具配置",
                "40-项目变更记录",
                "50-想法碰撞",
                "60-学习记录",
                "70-复用手册",
                "70-Agent-Memory",
                "80-协作上下文",
            ]:
                self.assertFalse((vault / legacy_dir).exists(), legacy_dir)

            before_status = (project_dir / "status.md").read_text(encoding="utf-8")
            second = self.run_obs_mem(vault, "init-project", "Alpha Project")

            self.assertEqual(second.returncode, 0, second.stderr)
            self.assertEqual(before_status, (project_dir / "status.md").read_text(encoding="utf-8"))

            help_result = self.run_obs_mem(vault, "init-project", "--help")
            self.assertEqual(help_result.returncode, 0, help_result.stderr)
            self.assertIn("--workspace", help_result.stdout)

    def test_ensure_project_dirs_creates_documents(self) -> None:
        module = load_obs_mem_module()
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp).resolve()

            module.ensure_project_dirs(vault, "alpha-project", "Alpha Project")

            project_dir = vault / "10-projects" / "alpha-project"
            self.assertTrue((project_dir / "documents").is_dir())
            self.assertTrue((project_dir / "documents" / ".gitkeep").exists())

    def test_documents_readme_created_on_init(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)

            result = self.run_obs_mem(vault, "init-project", "Alpha Project")

            self.assertEqual(result.returncode, 0, result.stderr)
            readme = vault / "10-projects" / "alpha-project" / "documents" / "README.md"
            self.assertTrue(readme.exists())
            content = readme.read_text(encoding="utf-8")
            self.assertIn("# Alpha Project — 文档版本索引", content)
            self.assertIn("| 版本 | 文档 | 创建时间 |", content)

    def test_update_documents_readme_adds_row(self) -> None:
        module = load_obs_mem_module()
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp).resolve()
            module.ensure_project_dirs(vault, "alpha-project", "Alpha Project")

            module.update_documents_readme(
                vault,
                "alpha-project",
                "v0.4",
                ["PRD", "project-design"],
                "2026-05-10",
            )

            content = (vault / "10-projects" / "alpha-project" / "documents" / "README.md").read_text(
                encoding="utf-8"
            )
            self.assertIn(
                "| v0.4 | [[10-projects/alpha-project/documents/v0.4/PRD|PRD]], "
                "[[10-projects/alpha-project/documents/v0.4/project-design|project-design]] | 2026-05-10 |",
                content,
            )

    def test_update_documents_readme_idempotent(self) -> None:
        module = load_obs_mem_module()
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp).resolve()
            module.ensure_project_dirs(vault, "alpha-project", "Alpha Project")

            for _ in range(2):
                module.update_documents_readme(
                    vault,
                    "alpha-project",
                    "v0.4",
                    ["PRD", "project-design"],
                    "2026-05-10",
                )

            content = (vault / "10-projects" / "alpha-project" / "documents" / "README.md").read_text(
                encoding="utf-8"
            )
            self.assertEqual(content.count("| v0.4 |"), 1)

    def test_update_status_version_docs_replaces_existing_section(self) -> None:
        module = load_obs_mem_module()
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp).resolve()
            module.ensure_project_dirs(vault, "alpha-project", "Alpha Project")

            module.update_status_version_docs(
                vault,
                "alpha-project",
                "v0.4",
                ["PRD", "project-design", "implementation-plan"],
            )
            module.update_status_version_docs(vault, "alpha-project", "v0.5", ["PRD"])

            status = (vault / "10-projects" / "alpha-project" / "status.md").read_text(encoding="utf-8")
            self.assertEqual(status.count("## 版本文档"), 1)
            self.assertIn("当前版本：v0.5", status)
            self.assertIn("- [[10-projects/alpha-project/documents/v0.5/PRD]]", status)
            self.assertNotIn("documents/v0.4", status)

    def test_snapshot_current_version_updates_status_docs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)

            result = self.run_obs_mem(
                vault,
                "snapshot",
                "--project",
                "Alpha Project",
                "--state",
                "v0.4 Phase 1",
                "--current-version",
                "v0.4",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            status = (vault / "10-projects" / "alpha-project" / "status.md").read_text(encoding="utf-8")
            self.assertIn("## 版本文档", status)
            self.assertIn("当前版本：v0.4", status)
            self.assertIn("- [[10-projects/alpha-project/documents/v0.4/PRD]]", status)
            self.assertIn("- [[10-projects/alpha-project/documents/v0.4/project-design]]", status)
            self.assertIn("- [[10-projects/alpha-project/documents/v0.4/implementation-plan]]", status)

    def test_project_document_templates_exist(self) -> None:
        expected = {
            "project-prd.md": "type: prd",
            "project-design.md": "type: project-design",
            "project-implementation-plan.md": "type: implementation-plan",
            "project-adr.md": "type: adr",
        }
        for filename, type_line in expected.items():
            path = REPO_ROOT / "95-模板" / filename
            self.assertTrue(path.exists(), filename)
            content = path.read_text(encoding="utf-8")
            self.assertIn(type_line, content)
            self.assertIn("version:", content)
            self.assertIn("project:", content)

    def test_ensure_project_initialized_creates_dirs(self) -> None:
        module = load_obs_mem_module()
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp).resolve()

            created = module.ensure_project_initialized(vault, "Beta Project")

            project_dir = vault / "10-projects" / "beta-project"
            self.assertTrue(created)
            self.assertTrue((project_dir / "status.md").exists())
            self.assertTrue((project_dir / "progress.md").exists())
            self.assertTrue((project_dir / "rules.md").exists())
            self.assertTrue((project_dir / "documents" / "README.md").exists())

            self.assertFalse(module.ensure_project_initialized(vault, "Beta Project"))

    def test_event_preinitializes_new_project(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)

            result = self.run_obs_mem(vault, "event", "--project", "Tools", "--type", "note", "--note", "pre-init")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue((vault / "10-projects" / "tools" / "status.md").exists())
            self.assertTrue((vault / "10-projects" / "tools" / "progress.md").exists())
            self.assertTrue((vault / "99-系统记录" / "Raw" / "tools" / "2026-05-08.jsonl").exists())

    def test_register_creates_agent_memory_json(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)
            workspace = vault / "tools-workspace"
            workspace.mkdir()

            result = self.run_obs_mem(
                vault,
                "init-project",
                "Tools",
                "--workspace",
                str(workspace),
                "--register",
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            config = json.loads((workspace / ".agent-memory.json").read_text(encoding="utf-8"))
            self.assertEqual(config, {"project": "Tools", "vault": str(vault.resolve())})
            self.assertIn(f"Registered Tools -> {workspace.resolve() / '.agent-memory.json'}", result.stdout)

    def test_register_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)
            workspace = vault / "tools-workspace"
            workspace.mkdir()

            first = self.run_obs_mem(vault, "init-project", "Tools", "--workspace", str(workspace), "--register")
            second = self.run_obs_mem(vault, "init-project", "Tools", "--workspace", str(workspace), "--register")

            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertEqual(second.returncode, 0, second.stderr)
            config = json.loads((workspace / ".agent-memory.json").read_text(encoding="utf-8"))
            self.assertEqual(config["project"], "Tools")
            self.assertIn("Already registered Tools", second.stdout)

    def test_register_conflict_does_not_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)
            workspace = vault / "tools-workspace"
            workspace.mkdir()
            config_path = workspace / ".agent-memory.json"
            config_path.write_text(json.dumps({"project": "Other", "vault": "/tmp/other"}), encoding="utf-8")

            result = self.run_obs_mem(vault, "init-project", "Tools", "--workspace", str(workspace), "--register")

            self.assertNotEqual(result.returncode, 0)
            self.assertIn("registration conflict", result.stderr)
            self.assertEqual(json.loads(config_path.read_text(encoding="utf-8"))["project"], "Other")

    def test_index_projects_generates_table(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)
            self.run_obs_mem(vault, "init-project", "Workplace")
            self.run_obs_mem(vault, "init-project", "Tools")

            result = self.run_obs_mem(vault, "index-projects")

            self.assertEqual(result.returncode, 0, result.stderr)
            index = vault / "00-总览" / "项目索引.md"
            content = index.read_text(encoding="utf-8")
            self.assertIn("## 已注册项目", content)
            self.assertIn("| Workplace | [[10-projects/workplace/status|status]] | active | 2026-05-08 |", content)
            self.assertIn("| Tools | [[10-projects/tools/status|status]] | active | 2026-05-08 |", content)

    def test_index_projects_updates_existing_table(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)
            overview = vault / "00-总览"
            overview.mkdir(parents=True)
            index = overview / "项目索引.md"
            index.write_text(
                """# 项目索引

保留介绍。

## 已注册项目

| stale |

## 其他

保留尾部。
""",
                encoding="utf-8",
            )
            self.run_obs_mem(vault, "init-project", "Tools", "--no-index")

            result = self.run_obs_mem(vault, "index-projects")

            self.assertEqual(result.returncode, 0, result.stderr)
            content = index.read_text(encoding="utf-8")
            self.assertIn("保留介绍。", content)
            self.assertIn("## 其他\n\n保留尾部。", content)
            self.assertNotIn("| stale |", content)
            self.assertEqual(content.count("## 已注册项目"), 1)
            self.assertIn("| Tools | [[10-projects/tools/status|status]] | active | 2026-05-08 |", content)

    def test_init_project_updates_index_unless_disabled(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)

            self.run_obs_mem(vault, "init-project", "Tools")
            self.run_obs_mem(vault, "init-project", "Hidden Project", "--no-index")

            content = (vault / "00-总览" / "项目索引.md").read_text(encoding="utf-8")
            self.assertIn("| Tools | [[10-projects/tools/status|status]] | active | 2026-05-08 |", content)
            self.assertNotIn("Hidden Project", content)

    def test_doctor_warns_uninitialized_project(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)

            result = self.run_obs_mem(vault, "doctor", "--project", "Missing Project")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("项目未初始化", result.stdout)
            self.assertIn("obs-mem init-project Missing Project", result.stdout)

    def test_claude_hook_captures_before_files_and_passes_them_to_session_end(self) -> None:
        hook = load_python_script(CLAUDE_HOOK, "claude_agent_memory_hook_test")
        session_id = "unit-phase4-claude"
        before_path = Path(f"/tmp/obs-mem-before-{session_id}.json")
        if before_path.exists():
            before_path.unlink()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                target = Path(tmp) / "edited.py"
                target.write_text("\n".join(f"line {index}" for index in range(60)), encoding="utf-8")
                context = hook.MemoryContext(project="Workplace", vault=REPO_ROOT)
                commands: list[tuple[str, ...]] = []

                def fake_run_obs_mem(_context, *args, hook_event=""):
                    commands.append(tuple(args))

                with mock.patch.object(hook, "run_obs_mem", side_effect=fake_run_obs_mem):
                    hook.handle_post_tool_use(
                        context,
                        {
                            "hook_event_name": "PostToolUse",
                            "session_id": session_id,
                            "tool_name": "Edit",
                            "tool_input": {"file_path": str(target)},
                            "tool_response": {"status": 0},
                        },
                    )

                    self.assertTrue(before_path.exists())
                    before_data = json.loads(before_path.read_text(encoding="utf-8"))
                    target_key = str(target.resolve())
                    self.assertIn(target_key, before_data)
                    self.assertIn("line 0", before_data[target_key])
                    self.assertIn("line 49", before_data[target_key])
                    self.assertNotIn("line 50", before_data[target_key])

                    hook.handle_session_end(
                        context,
                        {
                            "hook_event_name": "SessionEnd",
                            "session_id": session_id,
                            "reason": "unit-test",
                        },
                    )

                session_commands = [command for command in commands if command and command[0] == "session-end"]
                self.assertEqual(len(session_commands), 1)
                session_command = session_commands[0]
                self.assertIn("--capture-diff", session_command)
                self.assertIn("--before-files", session_command)
                self.assertEqual(session_command[session_command.index("--before-files") + 1], str(before_path))
                self.assertFalse(before_path.exists())
        finally:
            if before_path.exists():
                before_path.unlink()

    def test_claude_hook_pre_tool_use_captures_before_write(self) -> None:
        hook = load_python_script(CLAUDE_HOOK, "claude_agent_memory_pre_hook_test")
        session_id = "unit-phase4-pre"
        before_path = Path(f"/tmp/obs-mem-before-{session_id}.json")
        if before_path.exists():
            before_path.unlink()
        try:
            with tempfile.TemporaryDirectory() as tmp:
                target = Path(tmp) / "relative-edit.md"
                target.write_text("before content\n", encoding="utf-8")
                payload = {
                    "hook_event_name": "PreToolUse",
                    "session_id": session_id,
                    "cwd": tmp,
                    "tool_name": "Write",
                    "tool_input": {"file_path": "relative-edit.md"},
                }

                hook.handle_pre_tool_use(payload)
                target.write_text("after content\n", encoding="utf-8")
                hook.handle_pre_tool_use(payload)

                before_data = json.loads(before_path.read_text(encoding="utf-8"))
                target_key = str(target.resolve())
                self.assertEqual(before_data[target_key], "before content")
        finally:
            if before_path.exists():
                before_path.unlink()

    def test_codex_stop_hook_passes_capture_diff_to_session_end(self) -> None:
        hook = load_python_script(CODEX_STOP_HOOK, "codex_stop_hook_test")
        commands: list[list[str]] = []

        def fake_run_obs_mem(cmd, cwd, env, session_id, turn_id, action):
            commands.append(cmd)
            return subprocess.CompletedProcess(cmd, 0, "ok", "")

        payload = {
            "session_id": "unit-phase4-codex",
            "turn_id": "turn-1",
            "cwd": str(WORKSPACE_ROOT),
            "model": "gpt-5.5",
            "transcript_path": "/tmp/test.jsonl",
            "last_assistant_message": "测试 v0.3 hook 适配。",
        }
        with mock.patch.object(hook, "run_obs_mem", side_effect=fake_run_obs_mem), mock.patch.object(
            hook, "log"
        ), mock.patch.object(hook, "log_vault"), mock.patch.object(
            sys, "stdin", io.StringIO(json.dumps(payload, ensure_ascii=False))
        ):
            self.assertEqual(hook.main(), 0)

        session_commands = [command for command in commands if len(command) > 1 and command[1] == "session-end"]
        self.assertEqual(len(session_commands), 1)
        self.assertIn("--capture-diff", session_commands[0])

    def test_codex_stop_hook_extracts_readable_summary_and_title(self) -> None:
        hook = load_python_script(CODEX_STOP_HOOK, "codex_stop_hook_json_summary_test")
        commands: list[list[str]] = []

        def fake_run_obs_mem(cmd, cwd, env, session_id, turn_id, action):
            commands.append(cmd)
            return subprocess.CompletedProcess(cmd, 0, "ok", "")

        payload = {
            "session_id": "unit-phase3-codex",
            "turn_id": "turn-json",
            "cwd": str(WORKSPACE_ROOT),
            "model": "gpt-5.5",
            "transcript_path": "/tmp/test.jsonl",
            "last_assistant_message": """```json
{"suggestions":["ignore me"]}
```

已完成 Stop hook 摘要提取。""",
        }
        with mock.patch.object(hook, "run_obs_mem", side_effect=fake_run_obs_mem), mock.patch.object(
            hook, "log"
        ), mock.patch.object(hook, "log_vault"), mock.patch.object(
            sys, "stdin", io.StringIO(json.dumps(payload, ensure_ascii=False))
        ):
            self.assertEqual(hook.main(), 0)

        session_command = [command for command in commands if len(command) > 1 and command[1] == "session-end"][0]
        self.assertEqual(session_command[session_command.index("--goal") + 1], "已完成 Stop hook 摘要提取")
        self.assertEqual(session_command[session_command.index("--summary") + 1], "已完成 Stop hook 摘要提取。")
        self.assertNotIn("Codex 自动记录本轮响应结束", session_command)

    def test_claude_stop_hook_extracts_readable_summary(self) -> None:
        hook = load_python_script(CLAUDE_HOOK, "claude_agent_memory_stop_summary_test")
        commands: list[tuple[str, ...]] = []
        context = hook.MemoryContext(project="Workplace", vault=Path("/tmp/test-vault"))

        def fake_run_obs_mem(context, *args, hook_event=""):
            commands.append(args)

        payload = {
            "hook_event_name": "Stop",
            "last_assistant_message": """{"suggestions":["ignore me"]}

Claude hook 已提取自然语言摘要。""",
        }

        with mock.patch.object(hook, "run_obs_mem", side_effect=fake_run_obs_mem):
            hook.handle_stop(context, payload)

        event_command = commands[0]
        self.assertIn("--note", event_command)
        self.assertEqual(
            event_command[event_command.index("--note") + 1],
            "Claude final response: Claude hook 已提取自然语言摘要。",
        )

    def test_migrate_project_dry_run_lists_legacy_project_files(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)
            legacy_note = vault / "20-报错解决" / "workplace" / "2026-05-08--fix--workplace.md"
            legacy_note.parent.mkdir(parents=True)
            legacy_note.write_text("legacy fix\n", encoding="utf-8")
            readme = legacy_note.parent / "README.md"
            readme.write_text("ignore me\n", encoding="utf-8")

            result = self.run_obs_mem(vault, "migrate-project", "Workplace", "--dry-run")

            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(
                "20-报错解决/workplace/2026-05-08--fix--workplace.md -> "
                "10-projects/workplace/changes/2026-05-08--fix--workplace.md",
                result.stdout,
            )
            self.assertNotIn("README.md", result.stdout)
            self.assertFalse((vault / "10-projects" / "workplace" / "changes" / legacy_note.name).exists())

    def test_migrate_project_full_copies_files_updates_links_and_backfills_progress(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            vault = Path(tmp)
            legacy_note = vault / "30-工具配置" / "alpha-project" / "2026-05-08--tooling--alpha-project.md"
            legacy_note.parent.mkdir(parents=True)
            legacy_note.write_text(
                "---\nproject: Alpha Project\n---\n# Legacy tooling\n",
                encoding="utf-8",
            )
            linked_note = vault / "80-协作上下文" / "alpha-project" / "links.md"
            linked_note.parent.mkdir(parents=True)
            linked_note.write_text(
                "[[30-工具配置/alpha-project/2026-05-08--tooling--alpha-project]]\n",
                encoding="utf-8",
            )
            session = vault / "99-系统记录" / "Sessions" / "alpha-project" / "2026-05-08-alpha-session.md"
            session.parent.mkdir(parents=True)
            session.write_text(
                """---
created: 2026-05-08
project: Alpha Project
agent: codex
---

# Alpha Session

## 目标

迁移旧记录

## 改动摘要

- 搬迁工具配置记录。

## 文件变更

- 30-工具配置/alpha-project/2026-05-08--tooling--alpha-project.md
""",
                encoding="utf-8",
            )

            result = self.run_obs_mem(vault, "migrate-project", "Alpha Project")

            self.assertEqual(result.returncode, 0, result.stderr)
            migrated = vault / "10-projects" / "alpha-project" / "changes" / legacy_note.name
            self.assertTrue(migrated.exists())
            self.assertEqual(migrated.read_text(encoding="utf-8"), legacy_note.read_text(encoding="utf-8"))
            self.assertIn(
                "[[10-projects/alpha-project/changes/2026-05-08--tooling--alpha-project]]",
                linked_note.read_text(encoding="utf-8"),
            )
            progress = vault / "10-projects" / "alpha-project" / "progress.md"
            self.assertTrue(progress.exists())
            progress_content = progress.read_text(encoding="utf-8")
            self.assertIn("## 2026-05-08 00:00 — 迁移旧记录", progress_content)
            self.assertIn("**变更摘要**: 搬迁工具配置记录。", progress_content)
            self.assertIn(
                "- [[10-projects/alpha-project/changes/2026-05-08--tooling--alpha-project|📋 变更详情]]",
                progress_content,
            )
            self.assertIn(
                "- [[99-系统记录/Sessions/alpha-project/2026-05-08-alpha-session|🗂 Session 记录]]",
                progress_content,
            )
            self.assertIn("migrated: 2 files", result.stdout)


if __name__ == "__main__":
    unittest.main()
