# FRONTLINE — Building registry foundation

## What this change establishes

- Pins the existing serialized building IDs 0–9 without changing their meaning.
- Preserves **Bastion = 5** as a legacy type outside the official 46-building product roster.
- Registers all official future building type IDs from **10 through 46**, including StrategicSystemsComplex.
- Rejects unknown/corrupt serialized IDs during building restore and production queue restore rather than clamping them to TradeExchange.
- Keeps match-save schema **v19** unchanged because no save fields or record layouts are added.

## Important implementation boundary

Registering an enum value does **not** make a building buildable. The existing nine build plans, existing mesh mappings and current build-menu actions remain the only implemented construction set. New types are not exposed as constructible until their verified mesh, footprint, cost, construction duration, type limit, prerequisites, gameplay service and save/runtime behavior are defined.

No speculative resource costs or footprint sizes were invented. The 46-building roster still requires the full data-driven catalog and gameplay integrations described in FRONTLINE_PHASE_2_BUILDING_REGISTRY_AR.md.

## Compatibility behavior

Older saves retain the existing IDs. A malformed building type or production-facility type above 46 is skipped during restore instead of being silently reinterpreted as another building. This is a defensive source change; a full Unreal 5.9 compile and save/load runtime pass are still required before release acceptance.
