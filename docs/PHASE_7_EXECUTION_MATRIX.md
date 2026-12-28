# FRONTLINE — Phase 7 execution and acceptance matrix

Updated: 28 December 2026  
Engine target: Unreal Engine 5.9 / C++  
Active branch: feature/air-domain-wraith-flight

## Scope

Phase 7 covers the player-side command progression and technology loop. Existing General/Command Point/doctrine/veterancy/career systems are preserved and hardened; player research tracks are added as a new, persisted gameplay system.

| Feature | Source implementation | Player-facing effect | Acceptance coverage |
|---|---|---|---|
| General rank | Three ranks; promotions cost 280 Alloy + 160 Energy, then 420 Alloy + 260 Energy | Each promotion adds 10% production speed and one CP of capacity | Promotion costs, max-rank guard, resource failure and save/restore |
| Relay rewards | First capture of each Relay ID awards 100 General XP, one Skill Point and one CP up to capacity | Strategic progress without repeated capture farming | Unique Relay ID guard, duplicate capture, progression cap and restore |
| General abilities | Logistics Efficiency, Field Service and Industrial Planning; one Skill Point per unlock | +25% Surveyor gather, +25% repair and +10% production respectively | Valid ability enum, one-time unlock, insufficient-point rejection and saved abilities |
| Command Points / Convoy | CP capacity starts at 3 and rises with promotion; convoy costs 1 CP | Adds 150 Alloy and 100 Energy | Storage space for both resources is checked before CP is spent |
| Command doctrines | Atlas, Northwatch and Bastion | +12% income, +610 cm friendly vision or -10% build cost | Selectable before deployment, applied only to the selected player side and persisted |
| Player research | Armor, Optics and Logistics, two levels per track | Armor: 6% less impact per level for friendly units; Optics: +8% vision per level; Logistics: +12% Surveyor gather per level | Research Lab, operational state, power, RP, resource cost and no-rival-leak checks |
| Research generation | 0.65 Research Points per second per completed operational friendly Research Lab; cap 500 RP | Research pauses if power is insufficient | Operational-lab count, zero labs, power shortage, fractional progression and cap |
| Veterancy | Three ranks at 100 / 300 / 600 XP thresholds | Existing movement/impact benefits remain attached to veteran units | XP thresholds, persistent restore and legacy-safe unit loading |
| Career | Local match/W-L-D totals and latest ten match records | Deployment shows the latest five outcomes with operation, reason, duration and score | One-time result transition, bounded record list and visible recent-history binding |
| Match save | Schema v18 adds player RP and Armor/Optics/Logistics levels | Technology progress resumes after save/load | v18 round-trip; pre-v18 saves restore the new tracks to zero without changing v17 final-result migration |

## Research upgrade costs

Each track has two levels. These are FRONTLINE balance values and can be tuned after runtime playtesting.

| Track | Level 1 | Level 2 |
|---|---|---|
| Armor | 60 RP + 200 Alloy + 130 Energy | 100 RP + 320 Alloy + 220 Energy |
| Optics | 55 RP + 170 Alloy + 150 Energy | 95 RP + 260 Alloy + 240 Energy |
| Logistics | 50 RP + 180 Alloy + 100 Energy | 90 RP + 300 Alloy + 160 Energy |

Total Research Point cost to complete all six upgrades is 450 RP, below the 500 RP storage cap.

## Source-contract test

The dedicated tests are in tests/test_rts_research_contract.py and run inside .github/workflows/unreal-scaffold-check.yml. They inspect:

- research-point generation and lab/power gates;
- all track costs, levels and purchase prerequisites;
- friendly-only effect wiring;
- General promotion, one-time Relay rewards, ability unlocks and Convoy storage safety;
- veterancy thresholds and persistence;
- schema v18 player-research save/restore and safe defaults for pre-v18 saves;
- scrollable General research UI and the latest-five career history.

## Runtime acceptance still required

Green GitHub Source Contract checks do not compile Unreal C++ and do not simulate a match. Final phase acceptance still requires:

1. Compile the FRONTLINE Editor target with a complete Unreal Engine 5.9 installation.
2. Launch the project and verify General/Research UI layout, scrolling and touch hit areas.
3. Build a Research Lab, verify RP rate, no-power pause, purchase costs and each gameplay modifier.
4. Save, close, reopen and load v18 progress; also load a pre-v18 save and verify safe defaults.
5. Play matches through Relay awards, rank promotions, Convoy, veterancy and career record transitions.
6. Package and test on a physical Android device.

No source-contract result should be represented as proof that these runtime gates have passed.

## Latest source-contract result

- GitHub Actions run 52229855637: success.
- Tested source commit: 95a1aee9a73a6cf0b63776c3a9ac2f919af6dd17.
- The dedicated research suite ran 11 tests successfully, followed by the repository Unreal descriptor/module/include and feature-contract checks.
- CI states explicitly that it is not a C++ or Unreal Engine compile.
