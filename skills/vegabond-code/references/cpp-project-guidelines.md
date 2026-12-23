# C++ Project Guidelines

Apply the common rules to all C++ code and the additional rules to Unreal C++ code. Follow the working project's instructions and conventions first.

When introducing a new language feature or ownership model, designing a public API, choosing a design pattern, or tuning performance, consult the relevant section of the [C++ Implementation Guide](cpp-implementation.md).

## Common C++ Rules

1. **Start from the existing call path and justify wider boundaries.**
   - **When to apply** — Before editing, read the implementation and its callers, identify the state owner, and reuse an API that meets the requirement. If you add or widen a public API, extension point, base class, or module dependency, name the caller or requirement in the change summary.
   - **Plain C++ example** — Check how `Inventory::TryAdd()` handles insufficient space before reusing it for quest rewards.
   - **Unreal C++ example** — Trace quest rewards to `UInventoryComponent` and reuse its grant operation.

2. **Keep responsibilities and dependencies within their intended boundaries.**
   - **When to apply** — Put a rule in the module that owns the decision and coordinate multiple modules in the caller. Use public APIs, follow the existing dependency direction, and avoid cycles. When an optional feature changes, check that core behavior still works in affected supported configurations with the feature disabled.
   - **Plain C++ example** — A parser returns the same result with optional telemetry disabled.
   - **Unreal C++ example** — A supported dedicated server grants quest rewards without a HUD.

3. **Use the simplest structure that meets the current requirement.**
   - **When to apply** — Start with a function or concrete type. Pass only the needed values and make required collaborators explicit. Compose behaviors that vary independently. Add an interface when you need to swap implementations or reverse a dependency. Use `public` inheritance when callers need to substitute derived types that honor the base contract.
   - **Plain C++ example** — Pass the player level and reward settings to `CalculateReward()` and supply an event-specific formula as a function when needed.
   - **Unreal C++ example** — Attach a `UInteractionComponent` to Actors that need interaction.

4. **Hide internal state and define the contract callers rely on.**
   - **When to apply** — Keep state and implementation `private` by default. Expose needed operations as `public` and intentional subclass hooks as `protected`. Change state through operations on its owner. Where relevant, specify thread, lifetime, execution order, and authority requirements. Define what can change, what remains valid, and whether retry is safe after failure or cancellation.
   - **Plain C++ example** — A failed `ReloadConfig()` leaves the last valid configuration active.
   - **Unreal C++ example** — The server grants a reward once and returns the recorded result for a duplicate request within the supported retry window.

5. **Verify behavior through the real call path.**
   - **When to apply** — For bug fixes, reproduce the issue first when possible and rerun after the fix with the same input and initial state. For new behavior, check the expected outcome through the public API or feature entry point. Report any verification step you could not run and why.
   - **Plain C++ example** — With a full inventory, verify that the reward operation reports failure and leaves item counts intact.
   - **Unreal C++ example** — In Play In Editor (PIE), repeat the same item pickup before and after the fix and check the displayed count.

6. **Compare viable designs when quality goals conflict.**
   - **When to apply** — If at least two options meet the requirements and trade off important goals, compare them using the same representative scenario and acceptance criteria. Measure an uncertain outcome when it could change the choice.
   - **Plain C++ example** — Compare in-place reload and snapshot replacement on peak memory and failed-reload behavior.
   - **Unreal C++ example** — Compare preloaded and on-demand inventory icons on the same device for first-open frame time and peak memory.

## Additional Unreal C++ Rules

1. **Follow existing engine entry points and lifecycles.**
   - **When to apply** — Before changing an Actor, Component, or Subsystem, identify how it is created, initialized, and shut down. Use the existing lifecycle hooks.
   - **Unreal C++ example** — Use the existing initialization and cleanup hooks in `UInteractionComponent`.

2. **Expose only the operations Blueprint callers need.**
   - **When to apply** — Base Blueprint exposure on actual Blueprint callers. Route state changes from C++ and Blueprint through the same validation and explain any wider exposure in the change summary.
   - **Unreal C++ example** — Expose the validated reward grant function to Blueprint and keep the stack array `private`.

3. **Author editable settings in Blueprints or Data Assets.**
   - **When to apply** — Before adding or changing a setting, trace the active class, inherited defaults, placed instance overrides and data references to the runtime consumer. Reuse the project's existing source of truth. Choose Blueprint defaults or components for per-class settings such as camera offsets, the Widget Blueprint Designer for layout and styling, and Data Assets or Data Tables for shared balance, waves and content references. Use the project's dedicated assets for input mappings and material parameters.
   - **C++ responsibilities** — Keep types, algorithms, runtime state, validation and genuine implementation invariants in C++. Expose only the required properties or references. Keep content-specific literals, asset paths and duplicate fallback values out of native initializers, lookup tables and setup code. Preserve authored overrides through construction, initialization and updates. Validate missing references and invalid ranges with actionable diagnostics.
   - **Unreal C++ example** — Save a wave's spawn interval in its Data Asset and assign the asset to the active spawner Blueprint. Let C++ validate the interval and schedule the timer. A native constant copied into an editable property or written by a generator on each run still hardcodes the setting.
   - **Review and verification** — Check the saved asset and its actual binding. In a test copy, change a representative value, save, reload and verify the result in Play In Editor without recompiling C++. Check cooked references when packaging is affected. Report the asset and field, justify any unavoidable native constraint and identify any check that could not run. An exposed property alone does not complete the change.
