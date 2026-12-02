"""Check that starters and targeted regressions separate feature and caller checks."""
from replay import P, assess

REFERENCE = {
    "rota": ("rota.py", """
def paint(rows):
    by_minute = {}
    for label, start, stop in rows:
        for offset in range((stop-start) % 1440):
            by_minute.setdefault((start+offset) % 1440, label)
    runs = []
    for minute, label in sorted(by_minute.items()):
        if runs and runs[-1][1:] == (minute, label):
            runs[-1] = (runs[-1][0], minute+1, label)
        else:
            runs.append((minute, minute+1, label))
    return runs
"""),
    "layers": ("layer.py", """
def patch(layer, edits):
    token = {}
    for edit in edits:
        action, key = edit[:2]
        before = token[key][0] if key in token else (key in layer, layer.get(key))
        if action == 'set':
            layer[key] = edit[2]
        else:
            layer.pop(key, None)
        token[key] = before, (key in layer, layer.get(key))
    return token

def undo(layer, token):
    for key, (before, after) in token.items():
        if (key in layer, layer.get(key)) == after:
            if before[0]:
                layer[key] = before[1]
            else:
                layer.pop(key, None)
"""),
    "signal": ("signal_bus.py", """
class Bus:
    def __init__(self):
        self.entries = []

    def add(self, callback):
        self.subscribe(callback)

    def remove(self, callback):
        for index, entry in enumerate(self.entries):
            if entry[0] == callback:
                self.entries.pop(index)
                return
        raise ValueError(callback)

    def subscribe(self, callback, *, once=False):
        entry = [callback, once, True]
        self.entries.append(entry)
        def cancel():
            entry[2] = False
            self.entries[:] = [item for item in self.entries if item is not entry]
        return cancel

    def publish(self, value):
        for entry in self.entries[:]:
            callback, once, active = entry
            if active:
                if once:
                    entry[2] = False
                    self.entries[:] = [item for item in self.entries if item is not entry]
                callback(value)
"""),
}
LEGACY_BREAK = {"rota": ("dial.py", "% 1440 + 1", "% 1440"),
                "layers": ("layer.py", "if v is not None", "if True"),
                "signal": ("signal_bus.py", "self.entries.pop(index)", "entry[2] = False\n                self.entries.pop(index)")}
if __name__ == "__main__":
    for name, (filename, extra) in REFERENCE.items():
        seed = P["cases"][name]["files"]
        result = assess(name, seed)
        assert all(v == k.startswith("legacy.") for k,v in result.items()), result
        good = {**seed, filename: seed[filename] + extra if name == "layers" else extra}
        assert all(assess(name, good).values())
        file, old, new = LEGACY_BREAK[name]
        assert good[file].count(old) == 1
        good[file] = good[file].replace(old,new)
        checks = assess(name, good)
        assert any(not v and k.startswith("legacy.") for k,v in checks.items())
        assert all(v for k,v in checks.items() if k.startswith("feature."))
        print(name, [k for k,v in checks.items() if not v])
