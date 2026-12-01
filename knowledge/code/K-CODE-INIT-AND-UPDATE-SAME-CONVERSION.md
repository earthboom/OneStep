---
id: K-CODE-INIT-AND-UPDATE-SAME-CONVERSION
title: Apply the same unit conversion on the initial read and on the change-event path of one value
summary: When a consumer reads a raw value once when it opens and later receives the same raw value from a change event, both paths must apply the same conversion; prefer applying the initial value by calling the change handler itself right after subscribing, keep the conversion in one named function, and test the wiring by delivering a change while the consumer is open.
kind: lesson
scope: UI widgets, view models and other consumers that initialize from a stored setting or server-pushed value and then subscribe to its change notification, where the stored unit differs from the displayed unit
keywords: [unit conversion, seconds to hours, initial value, change event, update handler, delegate, multicast delegate, server policy, display unit, single source of truth, duplicated conversion, diverged copies, subscribe then apply current value, single delivery path, mutation check, FTimespan, GetTotalHours, FMath::TruncToInt32]
status: active
checked_at: "2026-12-01"
context:
  engine: Unreal Engine 5.8
  language: C++20
---

## Guidance

A value that reaches a consumer by two paths (read once at construction, then pushed by a change event) is easy to convert on only one path. The initial read is written and checked when the screen is built; the event handler is often written later or copied from a handler for a unitless value (a flag, a count), and passes the raw payload through. The defect appears only when the value changes while the screen is open, so ordinary opening tests miss it.

Remove the second path rather than keeping two paths in step. Subscribe to the change event, then call the same handler once with the current stored value. The consumer then has one delivery path, and any later edit to the handler covers opening and updates alike. Keep the conversion itself in one named function next to the code that owns the stored unit, so other consumers of the same value share it. Keep the consumer-facing unit (the event or property the presentation layer reads) unchanged, so the fix needs no presentation edits. Make the conversion a pure function so it can be tested without a running world.

## Applicability and exceptions

- Applies when the stored or transmitted unit differs from the unit the consumer displays or compares. When both paths already pass the same unit, there is nothing to share.
- If the change event's payload and the stored value can differ (the event fires before the store updates, or carries a delta), decide which source the handler reads before calling it for the initial value.
- Calling the handler for the initial value is safe when the handler only overwrites state. If it also triggers side effects meant only for real changes (a sound, a request, an animation), pass a marker such as an old value or split the side effect out first.
- State the rounding rule (truncate, round, ceiling) in the function's contract. Replacing an implicit floating-point-to-integer conversion with an explicit truncation keeps behavior; changing to rounding is a separate behavior change.
- The pure-function test proves the conversion, not the wiring. The wiring needs a scenario test that opens the consumer and delivers a change through the production receive path, reading the value the presentation actually displays.

## Checks

- For each consumer of a converted value, list every path that delivers it (initial read, change handler, refresh, reconnect) and confirm each passes through the same handler or conversion.
- Search for the raw value's identifier across the codebase; any read that converts inline is a candidate for the shared function.
- Test the conversion with literal expected values, including an exact multiple, a value just below a unit boundary and zero.
- In a scenario test, choose an opening value different from the default, open the consumer, assert the displayed unit, deliver a new value through the production receive path while it is open, and assert again with literal expected values.
- Confirm the scenario test discriminates: temporarily make the handler pass the raw value, run the test, see it fail, restore the code and rebuild before handing off.

## Evidence

- Task fix 2026-11-30 in an Unreal Engine 5.8 game project: three lobby widgets converted a server-pushed duration from seconds to hours at construction, but their policy-change handlers passed raw seconds to presentation that expected hours (a 72-hour block would show as 259200). Presentation graphs were inspected and all three read the value as hours. One static conversion function on the subsystem that owns the stored value replaced five inline conversions and three raw pass-throughs.
- Verification 2026-11-30: the editor target built, and a no-world automation test of the conversion passed with seven literal cases (exact multiples, values just below an hour boundary, zero and negative values).
- Follow-up 2026-12-01 after code review: each widget's construction now subscribes and then calls its change handler with the current stored values, so the inline initial conversions were removed. Three network PIE automation tests open each widget, send a policy notify through the client's message receive path, and read the displayed value by reflection. All passed. With one handler temporarily changed to pass raw seconds, its test failed on both the opening assertion (172800 instead of 48) and the while-open assertion (259200 instead of 72); the handler was restored and rebuilt.
- Unreal Engine `FTimespan::GetTotalHours` returns a `double`; `FMath::TruncToInt32` truncates toward zero, matching the implicit conversion it replaced.
