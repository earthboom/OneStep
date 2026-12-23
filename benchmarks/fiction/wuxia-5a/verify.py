"""Check the archived submissions, anonymous copies and the reader against each other."""
from pathlib import Path
from hashlib import sha256
from html.parser import HTMLParser
import json

ROOT = Path(__file__).resolve().parent
RUN = ROOT / "run"


class Reading(HTMLParser):
    def __init__(self):
        super().__init__()
        self.articles = []
        self.ids = set()
        self.links = set()
        self.active = False
        self.inside = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if "id" in a:
            assert a["id"] not in self.ids
            self.ids.add(a["id"])
        if "href" in a:
            assert a["href"].startswith("#")
            self.links.add(a["href"][1:])
        if tag == "article":
            self.inside = True
            self.articles.append([])
        if tag == "p" and self.inside:
            self.active = True
        if tag == "hr":
            self.articles[-1].append("*")

    def handle_endtag(self, tag):
        if tag == "article":
            self.inside = False
        if tag == "p":
            self.active = False

    def handle_data(self, data):
        if self.active and self.articles:
            self.articles[-1].append(data)


def load(path):
    return json.loads(path.read_text(encoding="utf8"))


def check():
    meta = load(RUN / "private.json")
    pack = load(RUN / "pack/private.json")
    assert meta["plan"] == load(ROOT / "plan.json")
    assert pack["status"] == "exploratory"
    html = (ROOT / "read.html").read_text(encoding="utf8")
    assert all(s not in html for s in ("control", "variant", "forecast", "private.json", *meta["jobs"]))
    reader = Reading()
    reader.feed(html)
    assert not reader.links - reader.ids and len(reader.articles) == 4
    used = set()
    for group, codes in pack["order1"].items():
        task = meta["jobs"][codes[0]]["task"]
        offset, order = {"practice": (0, 1), "transfer": (2, 2)}[task]
        for idx, code in enumerate(codes):
            job = meta["jobs"][code]
            assert job["task"] == task and code not in used
            used.add(code)
            path = RUN / code
            note = load(path / "capture.json")
            assert note["note"]["stage"] == "delivery" and note["note"]["forecast"]
            assert sha256((path / "prompt.txt").read_bytes()).hexdigest() == job["sha256"]
            raw = (path / "original.txt").read_bytes()
            assert sha256(raw).hexdigest() == note["sha256"]
            for sort in (1, 2):
                n = idx + 1 if sort == 1 else 2 - idx
                assert raw == (RUN / "pack" / group / str(sort) / f"{n}.txt").read_bytes()
            text = raw.decode("utf8").strip().replace("\r\n", "\n")
            at = offset + (idx if order == 1 else 1 - idx)
            assert "\n\n".join(reader.articles[at]) == text, code
            length = len(text.replace("\n", ""))
            assert 1800 <= length <= 3200
            assert text.count("“") == text.count("”") and " \n" not in text
            print(f"{at + 1}: {length} characters")
    assert used == set(meta["jobs"]) and len(used) == 4


if __name__ == "__main__":
    check()
