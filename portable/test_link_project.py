"""Exercise live checkout links through Git and the public setup command."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
ENTRY = Path("agents/vegabond-agent.md")
POINTER = Path(".onestep/checkout.local.json")


class LinkedProjectTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.base = Path(self.temp.name)
        self.origin = self.base / "upstream"
        self.origin.mkdir()
        for name in (ENTRY, Path("link_project.py"), Path("skills/vegabond-scout/SKILL.md"),
                     Path("knowledge/game/index.md"), Path("knowledge/code/index.md"),
                     Path("records/code/index.md")):
            dest = self.origin / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / name, dest)
        self.git(self.origin, "init", "-q")
        self.git(self.origin, "add", ".")
        self.commit()
        self.checkout = self.base / "AI 자료"
        self.git(self.base, "clone", "-q", str(self.origin), str(self.checkout))
        self.project = self.base / "게임 프로젝트"
        self.project.mkdir()
        self.user_env = dict(os.environ, CODEX_HOME=str(self.base / "codex"),
                             CLAUDE_CONFIG_DIR=str(self.base / "claude"),
                             GEMINI_CLI_HOME=str(self.base / "gemini"),
                             ONESTEP_HOME=str(self.base / "private"))

    def git(self, cwd, *args):
        return subprocess.run(["git", *args], cwd=cwd, capture_output=True, check=True)

    def commit(self):
        self.git(self.origin, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                 "-c", "commit.gpgsign=false", "commit", "-qam", "fixture")

    def link(self, project, *args, ok=True):
        run = subprocess.run([sys.executable, str(self.checkout / "link_project.py"), str(project), *args],
                             cwd=self.base, env=self.user_env, capture_output=True)
        self.assertEqual(run.returncode == 0, ok, run.stdout + run.stderr)
        return run.stdout

    def test_bulk_only_updates_stock_and_preserves_unrelated_text(self):
        import importlib.util
        spec = importlib.util.spec_from_file_location("linker", self.checkout / "link_project.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.link(self.project)
        legacy = self.project / "AGENTS.md"
        before = b"\xef\xbb\xbfLocal\r\n" + mod.PREVIOUS_RULE.replace("\n", "\r\n").encode() + b"\r\nTail"
        legacy.write_bytes(before)
        self.link("--check-all", ok=False)
        self.assertEqual(legacy.read_bytes(), before)
        self.link("--update-all")
        self.assertEqual(legacy.read_bytes(), mod.merge_rule(before))
        self.link("--check-all")
        self.link("--doctor")
        self.assertEqual(json.loads(self.link("--list"))[str(self.project.resolve())], "shared")
        changed = before.replace(b"## OneStep", b"## Customized")
        legacy.write_bytes(changed)
        self.link("--update-all", ok=False)
        self.assertEqual(legacy.read_bytes(), changed)
        self.link("--update-all", "--check", ok=False)

    def test_direct_tracking_and_conflict(self):
        target = self.project / "AGENTS.md"
        text = "\n".join(f"`{self.checkout.as_posix()}/{path}`" for path in
                         ("agents/vegabond-agent.md", "skills/vegabond-scout/SKILL.md"))
        target.write_text(text, encoding="utf-8")
        self.link("--track", self.project)
        self.link("--update-all")
        self.assertEqual(target.read_text(encoding="utf-8"), text)
        self.assertFalse((self.project / POINTER).exists())
        target.write_text(text + "\nvegabond-create", encoding="utf-8")
        self.link("--check-all", ok=False)
        self.link("--update-all", ok=False)
        self.assertIn("vegabond-create", target.read_text(encoding="utf-8"))

    def test_unknown_and_removed_links_are_not_recreated(self):
        self.link("--track", self.project, ok=False)
        self.assertFalse((self.project / "AGENTS.md").exists())
        self.link(self.project)
        (self.project / "CLAUDE.md").unlink()
        self.link("--update-all", ok=False)
        self.assertFalse((self.project / "CLAUDE.md").exists())

    def test_shared_pull_across_projects_and_new_pc(self):
        sibling = self.base / "소설"
        sibling.mkdir()
        self.git(self.project, "init", "-q")
        original = b"\xef\xbb\xbf# Team instructions\r\nOriginal line\r\n"
        (self.project / "CLAUDE.md").write_bytes(original)
        for target in (self.project, sibling):
            self.link(target)
            self.link(target, "--check")
            self.assertIn(b"0 files updated", self.link(target))
        self.git(self.project, "check-ignore", "--quiet", POINTER.as_posix())
        self.assertTrue((self.project / "CLAUDE.md").read_bytes().startswith(original))
        for name in ("AGENTS.md", "CLAUDE.md", "GEMINI.md"):
            self.assertIn(POINTER.as_posix(), (self.project / name).read_text(encoding="utf-8-sig"))
        with (self.origin / ENTRY).open("a", encoding="utf-8") as out:
            out.write("\nUpdated upstream fixture\n")
        self.commit()
        self.git(self.checkout, "pull", "--ff-only")
        for target in (self.project, sibling):
            source = json.loads((target / POINTER).read_text(encoding="utf-8"))["checkout"]
            self.assertIn("Updated upstream fixture", (target / source / ENTRY).read_text(encoding="utf-8"))
            self.assertFalse((target / "onestep-strategy").exists())
        self.git(self.project, "add", ".")
        self.git(self.project, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                 "-c", "commit.gpgsign=false", "commit", "-qm", "shared instructions")
        other_pc = self.base / "other PC"
        other_pc.mkdir()
        self.git(other_pc, "clone", "-q", str(self.project), "game")
        self.git(other_pc, "clone", "-q", str(self.origin), "OneStep")
        self.checkout = other_pc / "OneStep"
        target = other_pc / "game"
        self.assertFalse((target / POINTER).exists())
        self.link(target, "--check")

    def test_migrate_zip_relink_and_preserve_custom_files(self):
        from build import ADAPTER
        rule = self.project / "GEMINI.md"
        rule.write_text("# Custom\n" + ADAPTER + "\nKeep this too.", encoding="utf-8")
        (self.project / "AGENTS.override.md").write_text("My override", encoding="utf-8")
        self.link(self.project)
        text = rule.read_text(encoding="utf-8")
        self.assertNotIn("onestep-strategy/agents/", text)
        self.assertIn("Keep this too.", text)
        self.assertIn(POINTER.as_posix(), (self.project / "AGENTS.override.md").read_text(encoding="utf-8"))
        moved = self.base / "새 위치"
        self.checkout.rename(moved)
        self.checkout = moved
        self.link(self.project, "--check", ok=False)
        self.link(self.project)
        self.link(self.project, "--check")

    def test_invalid_entry_aborts_before_writing(self):
        (self.project / "GEMINI.md").write_bytes(b"\xff\xfeX\x00")
        self.link(self.project, ok=False)
        self.assertFalse((self.project / "AGENTS.md").exists())
        self.assertFalse((self.project / POINTER).exists())

    def test_personal_connection_preserves_team_rules_and_uses_private_binding(self):
        self.git(self.project, "init", "-q")
        for name in ("AGENTS.md", "CLAUDE.md", "GEMINI.md"):
            (self.project / name).write_bytes(b"# Team rules\n")
        self.git(self.project, "add", ".")
        self.git(self.project, "-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                 "-c", "commit.gpgsign=false", "commit", "-qm", "team")
        register = [sys.executable, str(self.checkout / "link_project.py"), "--register"]
        self.link(self.project, "--local", ok=False)
        self.assertFalse((self.project / ".git/onestep-local.json").exists())
        subprocess.run(register, env=self.user_env, check=True, capture_output=True)
        self.link(self.project, "--local", "--check", ok=False)
        self.link(self.project, "--local")
        self.link(self.project, "--check")
        self.link(self.project, "--local", "--check")
        self.assertIn(b"0 files updated", self.link(self.project, "--local"))
        self.assertIn(b"0 files updated", self.link(self.project))
        self.assertFalse((self.project / POINTER).exists())
        self.assertEqual(self.git(self.project, "status", "--porcelain", "-uall").stdout, b"")
        private = self.project / ".git/onestep-local.json"
        for entry in (self.base / "codex/AGENTS.md", self.base / "claude/CLAUDE.md",
                      self.base / "gemini/.gemini/GEMINI.md"):
            self.assertIn("onestep-local.json", entry.read_text(encoding="utf-8"))
        self.assertTrue((Path(json.loads(private.read_text(encoding="utf-8"))["checkout"]) / ENTRY).is_file())
        sibling = self.base / "worktree"
        self.git(self.project, "worktree", "add", "--detach", str(sibling))
        self.link(sibling, "--local", "--check", ok=False)
        self.link(sibling, "--local")
        self.link(sibling, "--check")
        context = subprocess.check_output([sys.executable, "-I", str(self.checkout / "link_project.py"),
                                           "--gemini-session-start"], cwd=sibling, env=self.user_env)
        self.assertIn((self.checkout / ENTRY).read_bytes().decode("utf-8"),
                      json.loads(context)["hookSpecificOutput"]["additionalContext"])
        self.assertEqual(self.git(sibling, "status", "--porcelain", "-uall").stdout, b"")
        with patch.dict(self.user_env, {"PATH": str(self.base / "no-git")}):
            self.link(sibling, ok=False)
        self.assertEqual(self.git(sibling, "status", "--porcelain", "-uall").stdout, b"")
        with (self.project / "AGENTS.md").open("ab") as stream:
            stream.write(b"Uncommitted team edit\n")
        self.link(self.project, "--local")
        self.assertEqual((self.project / "AGENTS.md").read_bytes(), b"# Team rules\nUncommitted team edit\n")
        private.write_text("{}", encoding="utf-8")
        self.link(self.project, "--check", ok=False)
        self.link(sibling, "--check")

    def test_personal_check_respects_shared_checkout_and_reports_active_hosts(self):
        self.git(self.project, "init", "-q")
        self.link(self.project)
        subprocess.run([sys.executable, str(self.checkout / "link_project.py"), "--register"],
                       env=self.user_env, check=True, capture_output=True)
        self.link(self.project, "--local")
        before = (self.project / "AGENTS.md").read_bytes()
        self.link("--update-all")
        self.assertEqual((self.project / "AGENTS.md").read_bytes(), before)
        codex = self.base / "codex/AGENTS.md"
        codex.write_text("# Test profile", encoding="utf-8")
        self.assertIn(b"Missing startup rule: Codex", self.link(self.project, "--check"))
        pointer = self.project / POINTER
        pointer.write_text(json.dumps({"checkout": str(self.origin)}), encoding="utf-8")
        contents = pointer.read_bytes()
        self.link(self.project, "--local", "--check", ok=False)
        self.link(self.project, "--local", ok=False)
        self.assertEqual(pointer.read_bytes(), contents)

    def test_gemini_startup_reads_live_documents_only_for_the_bound_worktree(self):
        self.git(self.project, "init", "-q")
        subprocess.run([sys.executable, str(self.origin / "link_project.py"), "--register"],
                       env=self.user_env, check=True, capture_output=True)
        hook_file = self.base / "gemini/.gemini/extensions/onestep-personal/hooks/hooks.json"
        hook = json.loads(hook_file.read_bytes())["hooks"]["SessionStart"][0]["hooks"][0]
        command = [hook["env"]["ONESTEP_PYTHON"], "-I", hook["env"]["ONESTEP_LINKER"], "--gemini-session-start"]
        nested = self.project / "작업 폴더"
        nested.mkdir()

        def startup(cwd):
            output = subprocess.check_output(command, cwd=cwd, env=self.user_env)
            return json.loads(output)

        self.assertEqual(startup(nested), {})
        self.link(self.project, "--local")
        self.assertIn(b"Registered hosts: Codex, Claude Code, Gemini CLI", self.link(self.project, "--check"))
        team = self.project / "GEMINI.md"
        team.write_bytes(b"# Team instructions\r\nUncommitted local edit\r\n")
        status_before = self.git(self.project, "status", "--porcelain", "-uall").stdout
        names = [ENTRY, Path("skills/vegabond-scout/SKILL.md")]
        for name in names:
            with (self.checkout / name).open("ab") as stream:
                stream.write(("\nBound checkout only: " + str(name) + "\n").encode())
        response = startup(nested)["hookSpecificOutput"]
        self.assertEqual(response["hookEventName"], "SessionStart")
        for name in names:
            self.assertIn((self.checkout / name).read_bytes().decode("utf-8"), response["additionalContext"])
        self.assertEqual(team.read_bytes(), b"# Team instructions\r\nUncommitted local edit\r\n")
        self.assertEqual(self.git(self.project, "status", "--porcelain", "-uall").stdout, status_before)
        # A nested, unlinked repository and a removed binding receive no personal instructions.
        self.git(nested, "init", "-q")
        self.assertEqual(startup(nested), {})
        (self.project / ".git/onestep-local.json").unlink()
        self.assertEqual(startup(self.project), {})
        hook_file.write_text("{}", encoding="utf-8")
        self.assertIn(b"Missing startup rule: Gemini CLI", self.link(self.project, "--local"))

    def test_gemini_startup_finds_existing_shared_links(self):
        # The registered linker may be in a different checkout from the shared one.
        command = [sys.executable, "-I", str(self.origin / "link_project.py"), "--gemini-session-start"]
        nested = self.project / "Assets"
        nested.mkdir()
        team = self.project / "GEMINI.md"
        team.write_bytes(b"\xef\xbb\xbfTeam instructions\r\n")
        self.link(self.project)
        original = team.read_bytes()
        pointer = self.project / POINTER
        relative = pointer.read_bytes()

        def startup(cwd):
            return json.loads(subprocess.check_output(command, cwd=cwd, env=self.user_env))

        def check_shared(cwd):
            context = startup(cwd)["hookSpecificOutput"]["additionalContext"]
            for name in (ENTRY, Path("skills/vegabond-scout/SKILL.md")):
                self.assertIn((self.checkout / name).read_bytes().decode("utf-8"), context)

        check_shared(nested)  # A project without Git, like ParryStep.
        self.assertEqual(pointer.read_bytes(), relative)
        self.assertEqual(team.read_bytes(), original)
        team.write_bytes(b"Only team instructions\n")
        self.assertEqual(startup(nested), {})  # A pointer alone is insufficient.
        team.write_bytes(original)
        self.git(self.project, "init", "-q")
        pointer.write_text(json.dumps({"checkout": str(self.checkout)}), encoding="utf-8")
        check_shared(nested)
        self.git(nested, "init", "-q")
        self.assertEqual(startup(nested), {})
        pointer.unlink()
        self.checkout.rename(self.base / "OneStep")
        self.checkout = self.base / "OneStep"
        check_shared(self.project)
        pointer.write_bytes(b"{}")
        result = subprocess.run(command, cwd=self.project, env=self.user_env, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b"")
        # An existing private binding takes precedence over the broken shared pointer.
        (self.project / ".git/onestep-local.json").write_text(
            json.dumps({"checkout": str(self.checkout)}), encoding="utf-8")
        check_shared(self.project)

    def test_gemini_startup_includes_directly_referenced_project_rules(self):
        gemini = self.project / "GEMINI.md"
        gemini.write_bytes(b"\xef\xbb\xbfFollow [AGENTS.md](AGENTS.md) and [team rules](./AGENTS.md).\r\n")
        rules = self.project / "AGENTS.md"
        rules.write_bytes(b"Project rule with [details](notes.md).\r\n")
        (self.project / "notes.md").write_bytes(b"Details for a later task.")
        self.link(self.project)
        command = [sys.executable, "-I", str(self.checkout / "link_project.py"), "--gemini-session-start"]

        def context():
            output = subprocess.check_output(command, cwd=self.project, env=self.user_env)
            return json.loads(output)["hookSpecificOutput"]["additionalContext"]

        body = rules.read_bytes().decode("utf-8-sig")
        loaded = context()
        self.assertEqual(loaded.count(body), 1)
        self.assertNotIn("Details for a later task.", loaded)
        self.git(self.project, "init", "-q")
        (self.project / ".git/onestep-local.json").write_text(
            json.dumps({"checkout": str(self.checkout)}), encoding="utf-8")
        gemini.write_bytes(b"Follow [team rules](./AGENTS.md).")
        self.assertIn(body, context())
        gemini.write_bytes(b"See AGENTS.md, [other](sub/AGENTS.md) and [other](../AGENTS.md).")
        self.assertNotIn(body, context())

    def test_registration_preserves_unrelated_gemini_extension(self):
        directory = self.base / "gemini/.gemini/extensions/onestep-personal"
        directory.mkdir(parents=True)
        manifest = directory / "gemini-extension.json"
        original = b'{"name":"onestep-personal","version":"custom"}'
        manifest.write_bytes(original)
        run = subprocess.run([sys.executable, str(self.checkout / "link_project.py"), "--register"],
                             env=self.user_env, capture_output=True)
        self.assertNotEqual(run.returncode, 0)
        self.assertEqual(manifest.read_bytes(), original)
        self.assertFalse((directory / "hooks/hooks.json").exists())
        self.assertFalse((self.base / "codex/AGENTS.md").exists())

    def test_discovery_from_an_unlinked_project(self):
        home = self.base / "사용자 설정"
        codex, claude = home / "codex", home / "claude"
        codex.mkdir(parents=True)
        claude.mkdir()
        override = codex / "AGENTS.override.md"
        original = b"\xef\xbb\xbf# Personal rules\r\nKeep this line.\r\n"
        override.write_bytes(original)
        global_claude = claude / "CLAUDE.md"
        gemini = home / ".gemini/GEMINI.md"
        env = dict(os.environ, CODEX_HOME=str(codex), CLAUDE_CONFIG_DIR=str(claude),
                   GEMINI_CLI_HOME=str(home))

        def register(*args, success=True):
            run = subprocess.run([sys.executable, str(self.checkout / "link_project.py"), "--register", *args],
                                 env=env, cwd=self.project, capture_output=True)
            self.assertEqual(run.returncode == 0, success, run.stdout + run.stderr)
            return run.stdout

        register("--check", success=False)
        global_claude.write_bytes(b"<!-- onestep:discovery:end -->")
        register(success=False)
        self.assertEqual(override.read_bytes(), original)
        self.assertFalse(gemini.exists())
        global_claude.write_text("# Claude preferences\n", encoding="utf-8")
        register()
        self.assertTrue(override.read_bytes().startswith(original))
        self.assertFalse((codex / "AGENTS.md").exists())
        self.assertIn(b"0 files updated", register())
        register("--check")
        for path in (override, global_claude, gemini):
            text = path.read_text(encoding="utf-8-sig")
            checkout = Path(text.split("Local checkout: `", 1)[1].split("`", 1)[0])
            self.assertEqual(checkout, self.checkout)
            self.assertIn("OneStep 연결해줘", text)
            self.assertIn("이번 작업에 OneStep 써줘", text)
            self.assertTrue((checkout / ENTRY).is_file())
            self.assertTrue((checkout / "skills/vegabond-scout/SKILL.md").is_file())
        self.assertEqual(list(self.project.iterdir()), [])
        self.link(self.project)
        self.link(self.project, "--check")


if __name__ == "__main__":
    unittest.main(verbosity=2)
