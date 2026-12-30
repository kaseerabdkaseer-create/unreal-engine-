# FRONTLINE — Screen Flow and Information Architecture

**Status:** Updated product-flow specification  
**Targets:** Android ARM64 landscape first · Arabic RTL + English LTR. Desktop editor use is a development workflow, not a launch platform commitment.

## 1. Player journey

```text
App Launch / Safe Local Initialization
          |
          v
FRONTLINE Brand Opening (short, skippable)
          |
          v
First Launch Setup (language / sound / display)
          |
          v
Local Commander Profile
          |
          +--------------------> Optional Online Account
          |                      (only when real online services exist)
          |                      - Sign In / Create Account
          |                      - Recovery / Verification
          |                      - Privacy & Data Controls
          |
          v
Main Menu
  |       |       |          |
  |       |       |          +--> Settings / Privacy / Credits & Legal
  |       |       +-------------> Field Manual / Training
  |       +---------------------> Continue (only if a valid local save exists)
  +-----------------------------> New Operation
          |
          v
Choose Mode
  |           |            |
  |           |            +--> Campaign (when playable)
  |           +---------------> Skirmish Setup
  +---------------------------> Training
          |
          v
Theatre / Map Selection
          |
          v
Command Profile / Opponent Setup
          |
          v
Operation Briefing / Difficulty / Rules
          |
          v
Deployment Summary / Confirm Deploy
          |
          v
Loading / Deployment
          |
          v
Live Match
  |       |        |          |           |
  |       |        |          |           +--> Objectives / General / Field Manual
  |       |        |          +--------------> Market / Trade Exchange
  |       |        +-------------------------> Base Layout Editor
  |       +----------------------------------> Pause / Save / Settings
  +------------------------------------------> Alerts / Context Actions
          |
          v
Results / After Action Report / Progress
          |
          v
Continue / Retry / New Operation / Main Menu
```

The account branch is optional and must not interrupt the offline first-run path. A sign-in page is not shown as a mandatory gate while the game remains a local offline product.

## 2. Brand opening and startup

The opening should be brief, polished and skippable:
1. Initialize local settings and check whether a valid local save exists.
2. Reveal the original FRONTLINE emblem using a restrained lighting/industrial signal animation.
3. Resolve the emblem into the FRONTLINE wordmark with a short, distinctive audio signature.
4. Transition into a real FRONTLINE environment scene.
5. Present the main menu with New Operation as the primary action and Continue only when a valid save exists.

Rules:
- Do not use a standalone generic letter F as the final game identity. Use the approved FRONTLINE emblem and wordmark.
- Do not force a long splash on every return to the menu. The first boot may show the full brand reveal; later boots should use a shorter transition.
- Offer Skip after the brand reveal begins, and respect reduced-motion settings.
- Do not place an Unreal Engine/Epic logo in the splash by assumption. Use Epic marks only after reviewing the current brand guidelines and obtaining any required permission. Include the required written Unreal Engine attribution in Credits when applicable.
- No fake loading percentages. Show a progress indicator only when it reflects actual work.

## 3. First-run setup, local profile and optional account

### 3.1 Local-first setup
- Set language: Arabic RTL or English LTR.
- Set an initial sound level and a device-appropriate quality preset.
- Create a local commander profile with a default name; allow a name change without requiring personal information.
- Save the profile, preferences and match saves locally.
- Do not ask for email, phone, real name or an online account for offline play.

### 3.2 Optional online account
Only present account creation/sign-in when a real online service is active, such as cloud backup or cross-device progression:
- Explain the benefit before showing authentication.
- Offer Continue Offline while the core game remains playable offline.
- Provide Sign In, Create Account, Verify, Recover Access and Sign Out flows.
- Explain how local and remote saves interact before linking accounts.
- Provide Privacy & Data controls, including export/delete functionality where supported.
- Never promise cloud sync, social features or online progression before the service is implemented and tested.

## 4. Main menu

Primary action: **New Operation**.  
Secondary action: **Continue**, shown only when a valid local save exists.  
Other choices: Training, Field Manual, Career/Records, Settings, Credits & Legal and Exit. Campaign or Command Trials appear only when playable content exists.

Design rules:
- Use an original, bright industrial scene with warm, readable lighting and limited camera drift.
- Keep the FRONTLINE emblem and title prominent but not oversized.
- Use the established warm ivory / muted-gold / restrained teal palette; do not make the entire game interface black.
- Use clear button states and visible focus/pressed feedback.
- Every button must work; no placeholder cards that look active.
- Avoid a forced account/login popup for an offline single-player game.
- Settings include Graphics, Audio, Controls, Language, Accessibility and Privacy & Data.
- Credits & Legal contains Unreal Engine attribution and third-party notices when applicable.

## 5. New Operation / deployment flow

One decision per step:
1. **Mode:** Training, Skirmish, or Campaign when available.
2. **Theatre:** select a playable region/map and view a real preview.
3. **Command profile:** select the original command identity and its explained economic/utility flavor.
4. **Opponents:** choose available AI slots, team arrangement, color identity and supported AI difficulty/personality.
5. **Rules:** show only settings that actually affect the next match.
6. **Operation briefing:** objective, map conditions, duration estimate, starting resources and important constraints.
7. **Deployment summary:** review the exact selections and changes.
8. **Deploy:** explicit confirmation before map loading.

Show what changes when the player changes an option. Avoid hidden costs, unexplained modifiers or fictional map availability.

## 6. Loading and deployment

- Show the actual theatre artwork or an original screenshot from that map.
- Show a short, useful control/economy tip.
- Keep loading status truthful.
- Do not expose engine logs, developer paths or diagnostic output to players.
- Do not accept gameplay input until initialization is complete.
- On loading failure, show a clear retry/back path and preserve the selected setup.

## 7. Match screen layout

| Region | Purpose |
|---|---|
| Top rail | Credits, Alloy, Energy, net income/upkeep, pause |
| Main center | Large 3D battlefield, base, terrain and neutral objectives |
| Lower-left | Minimap and camera-view indicator |
| Bottom deck | Contextual actions for the current selection |
| Side drawer | Operation objective, selected-item details, economy summary or market |
| Center notices | Short purchase, sale, build, placement and objective feedback |
| Alert area | Clear reason for low power, full storage, blocked production or idle support |

The main battlefield should occupy most of the usable screen. Panels are collapsible. No persistent panel should obscure the center of the playfield.

Every UI action must have a clear state: idle, pressed, selected, disabled, loading, success or error. Tapping UI must never issue an accidental command to the battlefield behind it.

## 8. Contextual command deck

The bottom deck changes according to context:
- Nothing selected: Operations, General and a small set of global shortcuts.
- A construction/logistics object selected: its relevant building, supply or maintenance actions.
- A production facility selected: the items that facility can produce, their cost and progress.
- A building selected in layout mode: Move, Rotate, Confirm, Cancel and eligible Recycle.
- A market terminal selected: Open Exchange and show available trade stock.

Every action must show its cost before committing and return clear success/failure feedback. Include an undo/cancel route for reversible commands where appropriate.

## 9. Base layout editor

The editor is a separate, deliberate mode:
1. Enter Layout Mode.
2. Select an eligible completed building.
3. Move the placement ghost over the grid.
4. Rotate in clear fixed steps.
5. Show valid/invalid status with both color and icon/text.
6. Confirm or cancel.
7. Optionally select Recycle for eligible structures and review the exact salvage return before confirming.

Do not allow moving a building while another transaction or save operation is halfway complete. Preserve the previous layout if the player exits or cancels.

## 10. Market / Trade Exchange

The exchange is a distinct screen or side drawer, not a popup that blocks the whole match.

It contains:
- Credits balance at the top.
- Buy / Sell tabs.
- Alloy / Energy selection.
- Market stock and unit price.
- Quantity selection.
- Total Credits received/paid.
- Projected balance after the trade.
- Confirm / Cancel.
- Recent transaction ledger.

After a sale, show a clear positive Credits receipt. After a purchase, show the cost and the quantity added. Never imply that a real-money payment occurred.

## 11. Pause, saving and results

Pause page:
- Resume.
- Save / Load where supported.
- Settings.
- Field Manual.
- Restart with confirmation.
- Return to Menu with confirmation when unsaved progress could be lost.

Results page:
- Outcome and operation name.
- Objective summary and reason for outcome.
- Credits, Alloy and Energy summary.
- Major construction/logistics milestones.
- Research and progression gained.
- Match duration.
- Continue / Retry / New Operation / Main Menu.

After Action Report:
- A concise timeline of major objectives and production milestones.
- Economy, power and storage summary.
- Progress toward optional milestones.
- Explanations for notable bottlenecks.
- A useful learning takeaway, not an overwhelming wall of statistics.

## 12. Settings, privacy and legal

Settings groups:
- Graphics: supported quality presets, resolution/render scale where supported, shadows, effects, visibility distance and frame-rate cap.
- Audio: Music, World/Ambience, UI, Voice, Alerts and Master.
- Controls: camera speed, zoom sensitivity, gesture behavior and left-handed layout if validated.
- Interface: HUD scale, text size, panel transparency and tips.
- Language: Arabic RTL and English LTR.
- Accessibility: contrast, reduced motion, subtitles, and sound/haptics options.
- Privacy & Data: local data explanation, optional telemetry controls if those features exist, save deletion, cloud data management if enabled and policy links.

Legal section:
- Privacy Policy.
- Terms of Use.
- FRONTLINE Game EULA.
- Unreal Engine notices.
- Third-party notices.
- Credits.
- Support/contact.

Do not show consent dialogs for data collection that does not happen. If optional analytics or crash reporting is introduced, explain exactly what is collected and keep its choice separate from agreement to the Terms.

## 13. Localization and responsive behavior

- Arabic layout uses true right-to-left flow, mirrored navigation where appropriate and correct number alignment.
- English remains left-to-right.
- Keep resource icons and numeric values adjacent in both languages.
- Use scalable containers; no key button or currency amount may be cut off on a short landscape phone.
- Scroll long panels rather than clipping content.
- Support touch targets and operating-system safe areas.
- Do not encode critical information using color alone.
- Support keyboard/gamepad focus for editor and supported devices without making mouse-only controls essential to Android.

## 14. Screen-flow acceptance checks

- Continue is hidden when there is no valid local save.
- First launch can reach the menu and start Training/Skirmish without an online account.
- Every deployment step can go back without losing unrelated settings.
- Loading can only begin after a valid operation selection and confirmation.
- Market and layout editor can be opened and closed without corrupting the selected operation.
- Every purchase/sale presents a confirmable total and resulting balance.
- Pause/resume, save/load and result navigation preserve state.
- Privacy statements and consent controls match actual application behavior.
- All screens are readable in Arabic RTL and English LTR at phone landscape sizes.
- Startup/logo use respects current third-party trademark permissions.

## Related specifications
- `docs/FRONTLINE_PLAYER_EXPERIENCE_AND_POLISH_SPEC_AR.md` — full player journey, account/privacy, audio, graphics, accessibility, features and acceptance.
- `docs/FRONTLINE_FINAL_DEVELOPMENT_ROADMAP_AR.md` — authoritative phase order.
- `docs/ART_DIRECTION_BIBLE.md` — visual identity and asset-quality gates.
