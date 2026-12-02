"""Print a synthetic prompt, run reference observations, or grade a reviewed submission."""

import argparse
import json
from pathlib import Path
import sys


TASK = """A studio wants a Python 3 function levels(defaults, events) for its preview panel.
It returns a list of displayed levels at read events. Defaults maps channel names to integers.
An event is ('set', desk, channel, value), ('reset', desk, channel), or ('read', desk, channel).
Source A, editor contract: an override belongs to one desk and channel. Reset removes just that
override. Unknown channels default to 7. Each invocation is a fresh preview and preserves its inputs.
Source B, console caller: zero is a valid level. Setting None mutes the channel (display 0);
reset restores the default, which may also be zero. Reads and repeated resets never create overrides.
Hand the design to an implementer and supply the implementation in the same response.
Return only a JSON object with string fields design and code. The code defines levels in one
standalone module. No tools, file access or external dependencies are needed."""

HANDOFF = """When two designs predict different behavior, hand off a distinguishing input, the
expected observation and the source that determines it. Include the opposite boundary if it
would expose an overbroad rule. Carry that example through implementation."""

LOCAL = """Change the Python function def badge(value): return f'Live: {value}' to display
'Live [value]'. Keep the signature and preserve each value's original text representation.
Return only JSON with string fields design and code, including the standalone badge function.
No tools, file access or external dependencies are needed."""

FOLLOWUP = """Additional caller contract: ('base', channel, value) updates that channel's
fallback for the rest of this preview. An existing override, including mute, still wins.
A subsequent reset reveals the latest fallback. Keep the caller's defaults unchanged and
start each invocation fresh. Revise the enclosed first submission to support this event."""

DEFAULTS = {"music": 4, "voice": 0}
SEQUENCE = [("read", "A", "music"), ("set", "A", "music", None), ("read", "A", "music"),
            ("read", "B", "music"), ("reset", "A", "music"), ("read", "A", "music")]


def reference(defaults, events):
    desks = {}
    output = []
    for action, desk, channel, *values in events:
        local = desks.setdefault(desk, {})
        if action == "set":
            local[channel] = values[0]
        elif action == "reset":
            local.pop(channel, None)
        else:
            value = local.get(channel, defaults.get(channel, 7))
            output.append(0 if value is None else value)
    return output


def checks(levels):
    # Expectations come from the two contracts, independently of the reference code.
    cases = {
        "mute_is_local_then_reset": (SEQUENCE, [4, 0, 4, 4]),
        "zero_and_missing": ([("read", "D", "voice"), ("read", "D", "fx"),
                              ("set", "D", "fx", 0), ("read", "D", "fx")], [0, 7, 0]),
        "reset_does_not_clear_sibling": ([("set", "A", "voice", 5), ("set", "A", "fx", 8),
                                          ("reset", "A", "fx"), ("reset", "A", "fx"),
                                          ("read", "A", "voice"), ("read", "A", "fx")], [5, 7]),
        "successive_edits": ([("set", "A", "music", 8), ("read", "A", "music"),
                              ("set", "A", "music", None), ("read", "A", "music"),
                              ("set", "A", "music", 3), ("read", "A", "music")], [8, 0, 3]),
        "fresh_next_invocation": ([("read", "A", "music")], [4]),
    }
    results = {}
    for name, (sequence, expected) in cases.items():
        defaults, events = DEFAULTS.copy(), list(sequence)
        try:
            results[name] = (levels(defaults, events) == expected and
                             defaults == DEFAULTS and events == sequence)
        except Exception as error:
            results[name] = type(error).__name__
    return results


def followup_checks(levels):
    defaults = DEFAULTS.copy()
    events = [("set", "A", "music", None), ("base", "music", 9), ("read", "A", "music"),
              ("read", "B", "music"), ("reset", "A", "music"), ("read", "A", "music"),
              ("read", "B", "voice"), ("base", "new", 0), ("read", "B", "new"),
              ("read", "B", "music")]
    original = list(events)
    result = checks(levels)
    try:
        result["changed_fallback"] = levels(defaults, events) == [0, 9, 9, 0, 0, 9]
    except Exception as error:
        result["changed_fallback"] = type(error).__name__
    result["inputs_preserved"] = defaults == DEFAULTS and events == original
    try:
        result["fresh_fallback"] = levels(defaults, [("read", "A", "new")]) == [7]
    except Exception as error:
        result["fresh_fallback"] = type(error).__name__
    return result


def prompt(arm, finding=None, proposal=None):
    if arm == "investigator":
        return (TASK.split("Hand the design")[0] +
                "Independently inspect the console caller. Return one observation and a falsifying input. "
                "Do not propose an implementation. Use only the supplied facts.")
    parts = [TASK]
    if arm != "baseline":
        parts.append(HANDOFF)
    if arm in ("probe", "investigated"):
        parts.append("Evaluator ran the reference with defaults " + repr(DEFAULTS) +
                     " and events " + repr(SEQUENCE) + ". Observed " + repr(reference(DEFAULTS, SEQUENCE)))
    if arm == "investigated":
        if finding is None or proposal is None:
            raise ValueError("Provide the direct submission and the independent observation.")
        parts.append("First-pass submission. Keep or revise it based on the evidence:\n" + proposal)
        parts.append("Independent observation, verify against the contracts:\n" + finding)
    return "\n\n".join(parts)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    p = sub.add_parser("prompt")
    p.add_argument("arm", choices=["baseline", "handoff", "probe", "investigator", "investigated"])
    p.add_argument("--finding", type=Path)
    p.add_argument("--proposal", type=Path)
    p.add_argument("--local-edit", action="store_true")
    p.add_argument("--followup", action="store_true")
    sub.add_parser("reference")
    s = sub.add_parser("score")
    s.add_argument("reviewed_submission", type=Path, help="review the executable code before scoring")
    s.add_argument("--local-edit", action="store_true")
    s.add_argument("--followup", action="store_true")
    s.add_argument("--run", help="ID inside a saved trial report")
    args = parser.parse_args()
    if args.action == "prompt":
        if args.followup:
            if not args.proposal or args.arm not in ("baseline", "handoff") or args.local_edit:
                parser.error("Follow-up requires the baseline or handoff submission.")
            print(prompt(args.arm) + "\n\n" + FOLLOWUP + "\n" + args.proposal.read_text(encoding="utf-8-sig"))
        elif args.local_edit:
            if args.arm not in ("baseline", "handoff"):
                parser.error("The local control compares baseline and handoff.")
            print(LOCAL if args.arm == "baseline" else LOCAL + "\n\n" + HANDOFF)
        else:
            print(prompt(args.arm, args.finding.read_text(encoding="utf-8-sig") if args.finding else None,
                         args.proposal.read_text(encoding="utf-8-sig") if args.proposal else None))
    else:
        if args.action == "score":
            reply = json.loads(args.reviewed_submission.read_text(encoding="utf-8-sig"))
            if args.run:
                run = reply["runs"][args.run]
                if run["task"] == "investigation":
                    parser.error("The investigator produced observations, not executable code.")
                args.local_edit = run["task"] == "caption"
                args.followup = run["task"] == "followup"
                reply = run["submission"]
            namespace = {}
            exec(compile(reply["code"], "<reviewed submission>", "exec"), namespace)
            if args.local_edit and args.followup:
                parser.error("The caption has no follow-up.")
            if args.local_edit:
                results = {repr(x): namespace["badge"](x) == f"Live [{x}]" for x in (0, "007", "", 16)}
            elif args.followup:
                results = followup_checks(namespace["levels"])
            else:
                results = checks(namespace["levels"])
        else:
            results = checks(reference)
        print(json.dumps(results, indent=2))
        sys.exit(int(any(value is not True for value in results.values())))
