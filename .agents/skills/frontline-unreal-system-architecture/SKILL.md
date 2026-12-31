---
name: frontline-unreal-system-architecture
description: "Unreal Engine 5.9 architecture rules for FRONTLINE: subsystem lifetime, actor ownership, GC-safe references, simulation boundaries, input/UI separation, save migration and testable gameplay state."
---

# FRONTLINE Unreal System Architecture

Use this skill for new systems or cross-system changes in the Unreal 5.9 FRONTLINE project. It replaces the Godot-specific legacy architecture notes for Unreal implementation.

## 1. Inspect before moving ownership

1. Read AGENTS.md and the router, then the closest Unreal specialist skill.
2. Inspect the active .uproject, module Build.cs, owning class, call sites and save data before editing.
3. Identify the authoritative owner for each state value. Do not duplicate economy, objective, unit-order or research state in widgets.
4. Preserve established subsystem boundaries unless a documented bug or design change requires moving them.

## 2. Prefer explicit Unreal ownership

Use the narrowest lifetime that matches the data:
- GameInstanceSubsystem for state/services that must survive a world transition, such as the local profile or cross-operation progression.
- WorldSubsystem for state tied to one loaded world, such as map navigation, build placement, or match-local simulation.
- Actor/component for state that belongs to a concrete building, unit, deposit, or other world object.
- GameMode for match rules and server-authoritative flow; PlayerController for local input, selection and player intent; widgets for presentation and input reporting only.
- Use GameState/PlayerState only where their lifecycle and audience genuinely fit the feature; do not add multiplayer complexity to the offline single-player game without a requirement.

These are defaults, not automatic refactors. Inspect the current class and lifetime before choosing.

## 3. UObject lifetime and references

- Reflected UObject members that must be kept alive use UPROPERTY with TObjectPtr where supported.
- Non-owning actor/object references use TWeakObjectPtr when lifetime is not owned by the holder.
- Check validity before dereferencing weak references and clear stale assignments on EndPlay/destruction.
- Do not use raw UObject pointers as long-lived unreflected members.
- Create default components in constructors with CreateDefaultSubobject; create runtime components with NewObject and register/attach them correctly.
- Do not create a second owner for a property merely to expose it to Blueprint.

## 4. Simulation and presentation boundaries

- Keep player intent, authoritative state transitions, movement execution, economy simulation, AI decisions and presentation effects distinct.
- Widgets read state and report requests; they do not directly mutate economy ledgers, unit transforms, fog visibility or save data.
- Route commands through public subsystem/actor methods so validation, failure reasons and feedback stay consistent.
- Use one authoritative movement path per movement domain. Avoid separate widget, AI and actor code paths that independently set the same unit transform.
- Expensive world scans and UI summaries must be bounded and scheduled; do not create unbounded work per unit per frame.
- Preserve deterministic, inspectable economy and match updates where possible. Do not silently change simulation cadence when balancing a rate.

## 5. Persistence and schema changes

- Treat save data as a versioned external contract.
- When adding or changing saved fields: increment the schema version, define safe defaults for older saves, migrate older data explicitly, and test load/save/load.
- Save stable identifiers and values, not transient pointers, widget state or runtime object addresses.
- Restore actors only after required world/subsystems are available; restore dependent references in a deliberate second pass when necessary.
- Do not reset progression or match state because an optional field is absent.

## 6. C++ and reflection

- Follow unreal-cpp-gameplay for UCLASS, UPROPERTY, UFUNCTION, generated headers and Build.cs.
- Add only required module dependencies, public or private according to header exposure.
- Keep reflected type prefixes correct: AActor, UObject, USTRUCT, UENUM, interface.
- Avoid name shadowing warnings; this project treats warnings as errors in relevant build configurations.
- Do not use Godot nodes, autoloads, signals, resources or GDScript patterns in the Unreal runtime.

## 7. Verification

For each change:
1. Add or update a narrow source/automation contract where useful.
2. Compile FRONTLINEEditor with Unreal 5.9; a Python contract pass is not a compile.
3. Run relevant automation tests and PIE/test-map scenarios.
4. Verify save migration if persistent state changed.
5. Inspect runtime logs for warnings, invalid references, duplicate ticks or stale actor pointers.
6. State what remains untested on Android.

## Review checklist

- Is every mutable value owned by one authoritative system?
- Does the owner live for the required duration and no longer?
- Are UObject references GC-safe?
- Do UI and AI issue requests through the same validated contracts?
- Are movement and economy updates single-sourced?
- Are save versions/defaults/migrations explicit?
- Are tests and editor/device evidence separated honestly?
