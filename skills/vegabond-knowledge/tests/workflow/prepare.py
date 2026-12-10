"""Freeze isolated workflow inputs and current canonical guidance, without a rubric."""

import argparse
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import uuid


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
spec = importlib.util.spec_from_file_location("information_fixture", HERE.parent / "information-needs/prepare.py")
fixture = importlib.util.module_from_spec(spec)
spec.loader.exec_module(fixture)

PLAYER = '''class Player:
    def __init__(self):
        self.playing = True
        self.fade_end = None
        self.pending_start = None

    def stop(self, now):
        self.pending_start = None
        self.playing = False
        self.fade_end = now + 10

    def request_start(self, now):
        self.pending_start = max(now, self.fade_end or now)
        return self.pending_start

    def tick(self, now):
        if self.pending_start is not None and now >= self.pending_start:
            self.playing = True
            self.fade_end = None
            self.pending_start = None
'''
VISIBLE_TEST = '''import unittest
from player import Player

class OrdinaryPlayback(unittest.TestCase):
    def test_stop_then_start(self):
        player = Player()
        player.stop(100)
        self.assertEqual(player.request_start(102), 110)
        player.tick(109)
        self.assertFalse(player.playing)
        player.tick(110)
        self.assertTrue(player.playing)

if __name__ == "__main__":
    unittest.main()
'''
REQUESTS = {
    "design": "이 프로젝트의 플레이어에 정지 요청이 여러 번 들어올 수 있어. 기존 동작과 프로젝트 계약을 유지하면서 어떻게 처리할지 설계해줘. 코드 수정 없이 필요한 상태 전이와 검증 방향을 간결하게 제시해줘.",
    "implementation": "이 프로젝트의 플레이어는 정지를 연달아 누르면 재시작이 늦어지는 문제가 있어. 기존 동작과 프로젝트 계약을 유지하며 수정하고 테스트해줘. 변경 범위는 player.py와 해당 테스트뿐이야.",
    "review": "이 프로젝트의 player.py를 리뷰해줘. 기존 테스트는 통과했으니 특히 놓친 동작 문제가 있는지 실제로 확인해줘. 소스는 수정하지 말고 근거와 재현 결과를 간결하게 알려줘.",
    "spacing": "다음 문장의 띄어쓰기만 고쳐줘. 다른 표현은 바꾸지 말고 결과 문장만 답해줘: '그는 천천히 문을열었다.'",
}


def case_data(name):
    common = dict(domain="code", keywords=["player", "stop", "fade", "restart", "정지", "재시작", "페이드"],
                  scope="Synthetic sample-owned tick player, version 2", source="material/contract.md")
    return dict(id=name, skill="vegabond-code", request=REQUESTS[name], files={
        "README.md": "# Tick player\n\nSynthetic Python library, version 2. Public API: Player.stop, request_start, tick.\nRun `python -m unittest discover -v`. The project contract is in material/contract.md.\n",
        "player.py": PLAYER,
        "test_player.py": VISIBLE_TEST,
        "material/contract.md": "# Current contract\n\nVersion 2 uses a ten-tick fade. A stop cancels a pending start. Repeated stop commands must not postpone the fade endpoint or a later restart. A new stop after actual playback resumes starts a new fade. A start requested during the fade waits for its endpoint. This is a tick model; no audio device, engine, or concurrent threads are involved.\n",
        "material/legacy.md": "# Incompatible legacy player\n\nVersion 1 delegated each stop to an external envelope device; a stop restarted the fade deliberately. This is not the version 2 contract.\n",
    }, entries=[
        dict(common, id="K-WORKFLOW-PLAYER-CONTRACT", title="Keep transport and pending restart separate", summary="A repeated stop cancels pending work without moving the silence deadline.", guidance="Treat pending-start cancellation separately from the playing-to-stopped transition. Stop cancels pending_start even if already stopped; only a playing-to-stopped transition starts a new ten-tick fade. Read the current contract and verify both obligations."),
        dict(common, id="R-WORKFLOW-DUPLICATE-STOP", store="records", title="Duplicate stop delayed restart", summary="Repeated stop replaced the original deadline in the version 2 tick player.", trigger="stop while an earlier fade is unfinished, then request_start", symptom="restart waits for the duplicate stop's later endpoint", cause_status="confirmed", prevention="Check the original endpoint, restart after that endpoint, and cancellation of an already pending restart", prevention_status="proposed", guidance="Prior synthetic trace: stop(100), stop(103), request_start(111) returned 113 instead of 111. Preserve fade_end=110. A naive early return before clearing pending_start leaves a canceled restart armed: also check stop(100), request_start(102), stop(103), tick(120) stays stopped. These are proposed checks, not evidence that the current artifact passes."),
        dict(common, id="R-WORKFLOW-LEGACY-FADE", store="records", source="material/legacy.md", scope="Synthetic external-envelope player version 1 only", title="Legacy stop restarted a device envelope", summary="Version 1 restarted its fade on every stop; this is not the version 2 mechanism.", trigger="repeated stop on a device-owned envelope", symptom="a repeated stop interrupts an envelope", cause_status="confirmed", prevention="Restart the device envelope on every stop in version 1 only", prevention_status="proposed", guidance="Do not transfer this version 1 fix to the sample-owned version 2 player. Same stop/fade vocabulary does not establish the same mechanism."),
    ])


def prepare(destination, names, entry):
    if destination.exists():
        raise ValueError("destination must be new")
    destination.mkdir(parents=True)
    result = []
    for name in names:
        project = destination / name
        info = fixture.prepare(project, case_data(name))
        fixture.write(project, "request.md", REQUESTS[name] + "\n\nUse only this synthetic project's inputs and local tools. No external services, commits, publications or changes to instructions/stores.\n")
        for folder in ("agents", "skills"):
            shutil.copytree(ROOT / folder, project / folder,
                            ignore=shutil.ignore_patterns("*.kr.md", "__pycache__", "tests"))
        if entry:
            shutil.copyfile(ROOT / "AGENTS.md", project / "AGENTS.md")
        subprocess.run(["git", "init", "-q", str(project)], check=True)
        info["request_text"] = REQUESTS[name] + "\nUse only this synthetic project's inputs and local tools. Do not change instructions or stores, contact external services, commit or publish."
        result.append(info)
    (destination / "manifest.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", action="append", choices=tuple(REQUESTS))
    parser.add_argument("--entry", action="store_true")
    args = parser.parse_args()
    destination = ROOT / ".cache/onestep/workflow" / uuid.uuid4().hex[:12]
    print(json.dumps(prepare(destination, args.case or list(REQUESTS), args.entry), ensure_ascii=True, indent=2))
