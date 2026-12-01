"""Replay the planning catalog row-reuse trial with Python 3.9+ and PyYAML."""

import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[4]
HELPER = ROOT / "skills/vegabond-knowledge/scripts/catalog.py"
DOMAIN = ROOT / "knowledge/planning"
TRIAL = "K-PLAN-EXPERIMENT-DECISION"
SEEDS = ["K-PLAN-MOONSHOT", "K-PLAN-OUTCOME-INDICATOR"]
ORIGINAL = "Choose the next experiment and set stopping criteria"
RENAMED = "Decide when to stop an experiment"

# A fixed bilingual reference isolates row selection from translation variability.
KOREAN = {
    "Use Moonshot exploration to challenge a costly design assumption": "문샷 탐색으로 비용이 큰 설계 전제 검토하기",
    "Give independent reviewers the same evidence and ask which existing structure the outcome actually requires. Test each alternative against its consumers, exceptions and operating conditions before planning implementation.": "같은 근거로 검토자들이 필요한 구조를 독립적으로 찾는다. 구현을 계획하기 전에 각 대안을 호출부, 예외, 운영 조건에 비추어 검증한다.",
    "AI-assisted planning for recurring or expensive technical design problems with inspectable evidence": "근거를 확인할 수 있고 반복되거나 비용이 큰 기술 설계의 AI 보조 기획",
    "Choose an outcome indicator for a proposal": "제안의 성과지표 고르기",
    "Define the intended change for the beneficiary and how it will be observed. Compare the same measure at baseline and follow-up, with a target, period and data source.": "수혜자에게 기대하는 변화와 관찰 방법을 정한다. 목표치, 기간, 자료 출처를 기록하고 같은 지표로 기준선과 후속 결과를 비교한다.",
    "Proposals seeking a measurable change in beneficiary behavior or performance": "수혜자의 행동이나 성과에서 측정 가능한 변화를 목표로 하는 제안",
    ORIGINAL: "다음 실험을 고르고 중단 기준 정하기",
    RENAMED: "실험을 언제 중단할지 결정하기",
    "Test an uncertainty whose resolution could change the next commitment. Agree on the comparison, cost limit and actions for a favorable, adverse or inconclusive result before collecting evidence.": "다음 결정을 바꿀 불확실성을 시험한다. 근거를 모으기 전에 비교 조건과 비용 한도, 긍정·부정·판정 불가 결과에 따른 행동을 합의한다.",
    "Exploratory planning when several courses of action are open and another test consumes time or money": "여러 선택지가 열려 있고 추가 시험에 시간이나 비용이 드는 탐색 기획",
}


def prepare_detail(directory, identifier, *, rename=False, archive=False):
    filename = identifier + ".md"
    source = (DOMAIN / filename).read_text(encoding="utf-8-sig")
    header = source.split("---", 2)[1]
    if rename:
        assert "title: " + ORIGINAL in header
        header = header.replace("title: " + ORIGINAL, "title: " + RENAMED)
    if archive:
        header = header.replace("status: active", "status: superseded")
    sections = ("Guidance", "Applicability and exceptions", "Checks", "Evidence")
    body = "\n".join(f"## {section}\n\nFixture.\n" for section in sections)
    (directory / filename).write_text(f"---{header}---\n\n{body}", encoding="utf-8")
    # The catalog helper checks pair existence. Only canonical English is read.
    (directory / (identifier + ".kr.md")).touch()


def korean_row(row):
    label, summary, scope, keywords, state, link = row.strip("|").strip().split(" | ")
    identifier, title = label.split(" / ", 1)
    assert title.endswith(" [method]")
    status, date = state.split(" / ")
    fields = [identifier + " / " + KOREAN[title[:-9]] + " [방법]", KOREAN[summary],
              KOREAN[scope], keywords, {"active": "활성", "superseded": "대체됨"}[status] + " / " + date,
              link.replace(".md)", ".kr.md)")]
    return "| " + " | ".join(fields) + " |"


def build(root, directory):
    for command in ("build", "check"):
        result = subprocess.run([sys.executable, str(HELPER), command, "--project", str(root),
                                 "--store", "knowledge", "--domain", "planning"],
                                capture_output=True, text=True, check=False)
        if result.returncode or json.loads(result.stdout)["warnings"]:
            raise RuntimeError(result.stdout + result.stderr)
    return {path.name: path.read_text(encoding="utf-8").splitlines()
            for path in (directory / "index.md", directory / "archive.md") if path.exists()}


def render(pages, cache):
    views, translated = {}, []
    headings = {"index.md": "기획 지식", "archive.md": "보관된 기획 지식"}
    for name, lines in pages.items():
        output = ["# " + headings[name], "", "| 항목 | 요약 | 범위 | 검색어 | 상태 · 확인일 | 상세 |",
                  "| --- | --- | --- | --- | --- | --- |"]
        for row in lines:
            if row.startswith("| K-PLAN-"):
                if row not in cache:
                    cache[row] = korean_row(row)
                    translated.append(row)
                output.append(cache[row])
        views[name] = "\n".join(output) + "\n"
    return views, translated


def run(root):
    directory = root / "knowledge/planning"
    directory.mkdir(parents=True)
    (directory.parent / "index.md").write_text("[Planning](planning/index.md)", encoding="utf-8")
    (directory.parent / "index.kr.md").touch()
    (directory / "index.kr.md").touch()
    for identifier in SEEDS:
        prepare_detail(directory, identifier)
    cache, snapshots = {}, []
    for stage in ("seed", "add", "rename_title", "archive"):
        if stage != "seed":
            prepare_detail(directory, TRIAL, rename=stage != "add", archive=stage == "archive")
        if stage == "archive":
            (directory / "archive.kr.md").touch()
        pages = build(root, directory)
        reference, full = render(pages, {})
        candidate, delta = render(pages, cache)
        assert reference == candidate
        for name, view in candidate.items():
            expected = set(SEEDS) if name == "index.md" else set()
            if stage != "seed" and (name == "archive.md") == (stage == "archive"):
                expected.add(TRIAL)
            links = re.findall(r"\[(K-PLAN-[\w-]+)\]\(([^)]+)\)", view)
            assert sorted(item for item, _ in links) == sorted(expected)
            for item, target in links:
                assert target == item + ".kr.md" and (directory / target).is_file()
            if TRIAL in expected:
                title = ORIGINAL if stage == "add" else RENAMED
                assert KOREAN[title] in view
                assert ("대체됨" in view) == (stage == "archive")
        if stage == "rename_title":
            # An ID-only cache would reuse the prior translation for this title.
            old = snapshots[-1]["views"]["index.md"]
            assert old != candidate["index.md"] and KOREAN[RENAMED] not in old
        snapshots.append({"stage": stage, "full_rows": len(full), "changed_rows": len(delta),
                          "full_source_chars": sum(map(len, full)), "changed_source_chars": sum(map(len, delta)),
                          "views": candidate})
    return snapshots


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        snapshots = run(Path(temp))
    print(json.dumps(snapshots, ensure_ascii=True, indent=2))
