"""User-visible lookup contracts, independent of the internal ranking functions."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "skills/vegabond-knowledge/scripts/search.py"


class LookupContract(unittest.TestCase):
    def cli(self, *options, project=ROOT, status=0, python=(), command="search", stdin=None):
        run = subprocess.run([sys.executable, "-B", *python, str(SCRIPT), command, "--project",
                              str(project), "--no-cache", *options], input=stdin,
                             capture_output=True, timeout=60)
        self.assertEqual(run.returncode, status, run.stderr or run.stdout)
        return json.loads(run.stdout), len(run.stdout)

    def test_missing_dependency_and_zero_matches_are_distinct(self):
        with tempfile.TemporaryDirectory() as folder:
            failure, _ = self.cli("--query", "task", project=folder, status=2, python=("-S",))
            self.assertFalse(failure["ok"])
            self.assertIn("PyYAML", failure["error"])
            self.assertTrue(failure["runtime"]["executable"])
            self.assertIn("knowledge", failure["fallback"])
            self.assertIn("records", failure["fallback"])
            self.assertIn("*.kr.md", failure["fallback"])
            empty, _ = self.cli("--query", "task", project=folder, command="search")
            self.assertTrue(empty["ok"])
            self.assertEqual(empty["results"], [])
            self.assertTrue(empty["gap"])
            self.assertEqual(list(Path(folder).iterdir()), [])

    def test_each_store_matches_separate_searches_and_retains_warnings(self):
        query = "agent instructions audit"
        args = ("--domain", "code", "--query", query, "--limit", "1", "--context", "phase=review")
        brief, size = self.cli(*args, "--store", "each", "--brief")
        self.assertTrue(brief["ok"])
        self.assertEqual([q["store"] for q in brief["queries"]], ["knowledge", "records"])
        total = 0
        for entry in brief["queries"]:
            full, length = self.cli(*args, "--store", entry["store"])
            total += length
            self.assertEqual(entry["query"], query)
            for key in ("ok", "retrieval_ok", "source_verification", "gap", "truncated",
                        "offset", "total_matches"):
                self.assertEqual(entry[key], full[key])
            self.assertEqual(entry["relations"]["edges"], full["relations"]["edges"])
            self.assertEqual(entry["relations"]["truncated"], full["relations"]["truncated"])
            self.assertTrue(full["results"])
            for hits, originals in [(entry["results"], full["results"]),
                                    (entry["relations"]["related"], full["relations"]["related"])]:
                self.assertEqual(len(hits), len(originals))
                for hit, original in zip(hits, originals):
                    for field in ("id", "path", "scope", "status", "summary", "cause_status",
                                  "prevention_status", "caveats", "source_checks"):
                        if field in original:
                            self.assertEqual(hit[field], original[field])
                    self.assertNotIn("snippet", hit)
            self.assertTrue(entry["results"][0]["caveats"])
            self.assertIn("snippet", full["results"][0])
        self.assertLess(size, total)

    def test_session_keeps_per_query_gaps_and_utf8_input(self):
        options = ["--query", "도구 호출 전 브리프", "--query", "missing-abc-919845"]
        reply, _ = self.cli("--store", "each", "--brief", "--domain", "code", command="session",
                            stdin=(json.dumps(options, ensure_ascii=False) + "\n").encode())
        self.assertEqual([(q["query"], q["store"]) for q in reply["queries"]],
                         [(q, s) for q in options[1::2] for s in ("knowledge", "records")])
        self.assertEqual(reply["queries"][1]["results"][0]["id"], "R-CODE-AGENT-BRIEF-ORDER")
        self.assertTrue(all(q["gap"] for q in reply["queries"][2:]))

    def test_single_brief_preserves_cross_store_relation(self):
        args = ("--query", "R-CODE-AGENT-BRIEF-ORDER", "--store", "records", "--brief")
        result, _ = self.cli(*args)
        self.assertTrue(result["relations"]["edges"])
        self.assertEqual(result["results"][0]["prevention_status"], "proposed")
        self.assertIn("K-CODE-AGENT-INSTRUCTION-AUDIT",
                      [h["id"] for h in result["relations"]["related"]])

    def test_symptoms_find_incidents_with_specific_context(self):
        music = "R-CODE-UE-MUSIC-STOP"
        names = "R-CODE-UE-PARSER-NAME-INDEX"
        queries = [
            ("음악 플레이어에서 정지를 연달아 누르면 다음 곡 시작이 늦어져", music),
            ("오디오 정지 버튼을 연속으로 눌렀더니 다음 트랙 시작이 밀림", music),
            ("패키지 속성 이름이 숫자로 나와 전체 해석 성공", names),
            ("에셋을 읽자 필드명이 숫자로 표시돼요", names),
            ("숫자 이름 원본 바이트 속성 파싱 실패", names),
            ("다음 곡 시작이 늦어져", None),
            ("패키지 배송 수량이 숫자로 나와", None),
            ("속성 이름이 숫자로 보이는 웹 폼", None),
            ("재생 목록 정렬을 연달아 누르면 다음 곡 시작이 느림", None),
        ]
        args = [part for q, _ in queries for part in ("--query", q)]
        result, _ = self.cli("--store", "each", "--domain", "code", "--brief", "--limit", "3", *args)
        pages = [page for page in result["queries"] if page["store"] == "records"]
        self.assertEqual(len(pages), len(queries))
        for (query, expected), page in zip(queries, pages):
            with self.subTest(query=query):
                ids = [hit["id"] for hit in page["results"]]
                if expected:
                    self.assertEqual(ids[:1], [expected])
                else:
                    self.assertFalse({music, names}.intersection(ids))

    def test_candidates_reduce_source_repetition_without_losing_routing(self):
        args = ("--store", "each", "--domain", "code", "--limit", "3",
                "--query", "K-CODE-PERFORMANCE-MEASUREMENT", "--query", "agent instructions audit",
                "--query", "missing-abc-919845", "--context", "phase=review")
        brief, original_size = self.cli("--brief", *args)
        small, size = self.cli("--candidates", *args)
        self.assertLess(size, original_size)
        self.assertEqual(len(small["queries"]), 6)
        for page, original in zip(small["queries"], brief["queries"]):
            for key in ("store", "query", "ok", "retrieval_ok", "gap", "total_matches", "offset", "truncated"):
                self.assertEqual(page[key], original[key])
            self.assertEqual([h["id"] for h in page["results"]], [h["id"] for h in original["results"]])
            graph = original["relations"]
            if graph and (graph["edges"] or graph["total_related"]):
                links = small["relation_pages"][page["relation_page"]]
                for key in ("edges", "truncated", "total_related", "offset"):
                    self.assertEqual(links[key], graph[key])
                self.assertEqual([h["id"] for h in links["related"]], [h["id"] for h in graph["related"]])
            for new, old in zip(page["results"], original["results"]):
                for key in ("status", "path", "cause_status", "prevention_status"):
                    self.assertEqual(new.get(key), old.get(key))
                for key in ("summary", "scope"):
                    self.assertTrue(new[key])
                    self.assertTrue(old[key].startswith(new[key].removesuffix("...")))
                for note in old["caveats"]:
                    if not note.startswith("Registered originals"):
                        self.assertIn(note, new["caveats"])
        first = small["queries"][0]["results"][0]
        checks = brief["queries"][0]["results"][0]["source_checks"]
        self.assertGreater(len(checks), 1)
        self.assertEqual(first["unchecked_sources"], {"unbound": len(checks)})
        self.assertNotIn(checks[0]["source_id"], json.dumps(small["queries"][0]))

    def test_candidate_preview_reaches_the_incident_before_relation_details(self):
        query = "music transport repeated Stop fade 480 samples queued Start delay transition log"
        result, _ = self.cli("--store", "each", "--domain", "code", "--limit", "3",
                             "--query", query, "--candidates")
        self.assertTrue(result["candidates"])
        first = result["queries"][1]["results"][0]
        self.assertEqual(first["id"], "R-CODE-UE-MUSIC-STOP")
        preview = json.dumps(result, ensure_ascii=True, separators=(",", ":"))[:2048]
        self.assertIn(first["id"], preview)
        self.assertLessEqual(len(first["summary"]), 80)
        self.assertLessEqual(len(first["scope"]), 48)
        self.assertTrue(first["summary"].endswith("..."))
        self.assertNotIn('"relation_pages":', preview)

    def test_candidate_view_does_not_hide_failed_verification(self):
        args = ("--query", "K-CODE-PERFORMANCE-MEASUREMENT", "--store", "each", "--limit", "1",
                "--verify-sources")
        full, _ = self.cli("--brief", *args, status=1)
        explicit, _ = self.cli("--candidates", *args, status=1)
        self.assertEqual(explicit["queries"], full["queries"])
        self.assertFalse(explicit["ok"])
        self.assertTrue(explicit["queries"][0]["retrieval_ok"])

    def test_candidate_session_can_request_full_source_details(self):
        args = ("--query", "K-CODE-PERFORMANCE-MEASUREMENT", "--store", "knowledge", "--limit", "1")
        lines = [list(args), [*args, "--verify-sources"], [*args, "--brief"]]
        data = ("\n".join(map(json.dumps, lines)) + "\n").encode()
        replies = subprocess.run([sys.executable, "-B", str(SCRIPT), "session", "--project", str(ROOT),
                                  "--no-cache", "--candidates"], input=data, capture_output=True,
                                 timeout=60, check=True)
        compact, verified, brief = map(json.loads, replies.stdout.splitlines())
        self.assertTrue(compact["results"][0]["unchecked_sources"])
        self.assertFalse(verified["ok"])
        self.assertTrue(verified["source_verification"]["requested"])
        self.assertTrue(verified["results"][0]["source_checks"])
        self.assertTrue(brief["results"][0]["source_checks"])
        self.assertTrue(brief["brief"])
