"""Exercise storage, transfer, isolation and real hook input without model calls."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
from capture import Journal, digest
from recall import recall
import experience_hook as hook
import search

NOTE = {"id": "clay", "kind": "failure", "scope": "ceramic batch profile blue",
        "trigger": "clay furnace retry", "action": "Use the original deadline",
        "except": "manual override", "check": "Two timers agree on retry",
        "failed": "Starting a new timer extended the deadline", "evidence": "run A, test 12",
        "aliases": ["가마 재시도", "중복 시작"]}


class ExperienceTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve()
        self.p = self.home / "project"
        self.p.mkdir()
        self.state = self.home / "personal"
        env = patch.dict(os.environ, ONESTEP_HOME=str(self.state))
        env.start()
        self.addCleanup(env.stop)

    def cmd(self, script, *args, data=None, rc=0):
        result = subprocess.run([sys.executable, "-B", "-X", "utf8", str(SCRIPTS / script),
                                 *args, "--project", str(self.p)], cwd=self.p,
                                input=json.dumps(data).encode(), capture_output=True)
        self.assertEqual(result.returncode, rc, result.stderr)
        return json.loads(result.stdout) if not rc else result.stderr

    def test_fresh_process_transfer_and_no_project_changes(self):
        self.assertFalse(self.cmd("recall.py", "--query", "중복 시작")["candidates"])
        self.assertFalse(self.state.exists())
        self.cmd("capture.py", "save", data=NOTE)
        result = self.cmd("recall.py", "--query", "중복 시작을 다시 확인")
        self.assertEqual(result["candidates"][0]["ref"], "private:clay")
        self.assertEqual(result["candidates"][0]["action"], NOTE["action"])
        self.assertFalse(any(self.p.iterdir()))
        self.assertFalse(recall(self.sibling(), ["clay"])["candidates"])

    def sibling(self):
        other = self.home / "other"
        other.mkdir(exist_ok=True)
        return other

    def test_rejected_writes_and_transaction_recovery(self):
        with Journal(self.p, True) as j:
            j.mark("paused", "pending")
        with self.assertRaises(RuntimeError):
            with Journal(self.p, True) as j:
                j.save(NOTE, turn="paused")
                raise RuntimeError("simulated interruption")
        with Journal(self.p) as j:
            self.assertEqual(j.pending(), ["paused"])
            self.assertEqual(j.notes(), [])
        for unsafe in (dict(NOTE, evidence="api_key=do-not-save"), dict(NOTE, extra="raw chat"),
                       dict(NOTE, check=""), dict(NOTE, kind="guess")):
            with self.assertRaises(ValueError), Journal(self.p, True) as j:
                j.save(unsafe)
        self.cmd("capture.py", "save", "--turn", "paused", data=NOTE)
        self.assertEqual(self.cmd("capture.py", "status")["pending"], [])

    def test_revision_dedup_and_invalidation(self):
        with Journal(self.p, True) as j:
            self.assertTrue(j.save(NOTE)["changed"])
            self.assertFalse(j.save(NOTE)["changed"])
            with self.assertRaises(ValueError):
                j.save(dict(NOTE, id="duplicate"))
            with self.assertRaises(ValueError):
                j.save(dict(NOTE, action="overwritten"))
            v = digest(j.notes()[0])
            for _ in range(2):
                j.outcome("private:clay", v, "retry", "failed", "test r1")
            self.assertEqual(j.status()["outcomes"], {"failed": 1})
        result = recall(self.p, ["clay manual override"])["candidates"][0]
        self.assertTrue(result["check_exception"])
        self.assertIn("review", result)
        with Journal(self.p, True) as j:
            j.outcome("private:clay", v, "test", "invalidated", "test r2")
        self.assertFalse(recall(self.p, ["clay"])["candidates"])
        with Journal(self.p, True) as j:
            j.save(dict(NOTE, action="replace timer"), expected=1)
            with self.assertRaises(ValueError):
                j.outcome("private:clay", v, "retry", "verified", "test r3")
        self.assertEqual(recall(self.p, ["clay"])["candidates"][0]["revision"], 2)

    def test_registered_native_only(self):
        for f in ("Guide.md", "other.md", "Guide.kr.md"):
            (self.p / f).write_text("Furnace thermal schedule", encoding="utf-8")
        with Journal(self.p, True) as j:
            for path in ("../Guide.md", ".git/Guide.md", "Guide.kr.md", "Guide.KR.MD", "/Guide.md"):
                with self.assertRaises(ValueError):
                    j.configure([path], [])
            with self.assertRaises(ValueError):
                j.configure([], ["knowledge/../other"])
            j.configure(["Guide.md"], [])
        self.assertEqual([x["path"] for x in recall(self.p, ["thermal"])["candidates"]], ["Guide.md"])
        (self.p / "Guide.md").unlink()
        self.assertTrue(recall(self.p, ["thermal"])["warnings"])

    def test_intent_controls(self):
        for a, b, rule in (
            ("이동 중 뒤쪽으로 당겨져", "벽 충돌로 이동 중 뒤쪽으로 당겨져", "movement-pullback"),
            ("멀리 원점 좌표가 흔들려", "그림자 원점에서 멀리 떨려", "origin-precision"),
            ("입력창에서 엔터 누르면 두번 제출", "자막 줄바꿈 영상 생성", "repeated-submit"),
            ("같은 사람 대사 붙이기", "서로 다른 화자 대사 합치기", "same-speaker-edit")):
            def inferred(q):
                return [c["id"] for c in search.analyze_query(q)[1]]
            self.assertIn(rule, inferred(a))
            self.assertNotIn(rule, inferred(b))

    def test_hook_round_trip(self):
        import link_project
        link_project.connect(self.p, False)
        link_project.remember(self.p, "shared")
        event = dict(cwd=str(self.p), prompt="clay furnace retry", hook_event_name="UserPromptSubmit",
                     turn_id="t", session_id="a")
        self.assertEqual(hook.handle(event), {})
        with Journal(self.p, True) as j:
            j.configure([], [])
            j.save(NOTE)
        hint = hook.handle(event)["hookSpecificOutput"]["additionalContext"]
        self.assertIn("private:clay", hint)
        self.assertNotIn(NOTE["action"], hint)
        self.assertIn("systemMessage", hook.handle(dict(event, hook_event_name="Stop")))
        with Journal(self.p, True) as j:
            j.mark(j.pending()[0], "skipped")
        self.assertEqual(hook.handle(dict(event, hook_event_name="Stop")), {})
        self.assertEqual(hook.handle(dict(event, cwd=str(self.sibling()))), {})
        nested = self.p / "nested"
        (nested / ".git").mkdir(parents=True)
        self.assertEqual(hook.handle(dict(event, cwd=str(nested))), {})
        self.assertFalse(hook.handle(dict(event, prompt="저장하지 말고 확인해")))

    def test_hook_install_preserves_user_config(self):
        cfg = self.home / "hooks.json"
        original = {"hooks": {"Stop": [{"hooks": [{"command": "another"}]}]}}
        cfg.write_text(json.dumps(original), encoding="utf-8")
        self.assertTrue(hook.install(cfg)["changed"])
        self.assertFalse(hook.install(cfg, check=True)["changed"])
        hook.install(cfg, remove=True)
        self.assertEqual(json.loads(cfg.read_bytes()), original)
