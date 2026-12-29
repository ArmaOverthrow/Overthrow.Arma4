# Engine and Tooling Traps

Known traps in the Enfusion engine, EnforceScript, the Workbench and this repo's tooling. Each one
cost real time once. **Check this list before you debug something that "cannot happen".**

Most entries were measured at runtime between 2026-08 and 2026-09 on Reforger 1.7.0 / 1.8.0.10.
Vanilla paths are relative to the reference tree at `/mnt/n/Projects/Arma 4/ArmaReforger`.
An entry that says "see `<file>`" is covered in full there and only summarised here.

Contents: [EnforceScript language](#enforcescript-language) ·
[Prefabs and components](#prefabs-and-components) · [Persistence](#persistence) ·
[Networking](#networking) · [UI and input](#ui-and-input) · [AI and vehicles](#ai-and-vehicles) ·
[Entities and spawning](#entities-and-spawning) · [Debug drawing](#debug-drawing) ·
[Workbench and test tooling](#workbench-and-test-tooling) ·
[Local server and install](#local-server-and-install)

---

## EnforceScript language

### `array.Remove(index)` is swap-with-last

- `array<T>.Remove(index)` fills the hole with the **last** element. `RemoveOrdered(index)` keeps
  order (slower). Source: `scripts/Core/proto/Types.c` (`Remove` / `RemoveOrdered`).
- Use `RemoveOrdered` for any array whose order is visible to the user or whose indices are
  remembered. Backward-iterating removal loops are safe either way.
- A 3-element fixture with the middle removed gives the same result under both, so it proves
  nothing. Test with **four** elements and drop the second.
- Proof: `logistics/ui` cart, where removing a middle line moved the last line into its slot and the
  UI re-focused the wrong item.

### `int / int` does not always truncate

- Truncation depends on the type context of the enclosing expression, not only on the operands.
- Fractional: `(1 - (stock_level / max_stock)) * (price * 0.1)` in
  `OVT_EconomyManagerComponent.GetSellPrice`, both operands `int`. Measured prices 1116 → 1067 → 1018
  at stock 1/50/100 of max 101 (base 1000) match float division. A float operand elsewhere in the
  expression promotes the whole tree.
- Truncating: `57 / 15` in a pure-int expression gave 3 (BUG-024 pagination).
- Do not file an "integer division truncates" bug from reading source; probe at runtime. BUG-105 was
  filed that way and disproven by `OVT_TEST_Campaign_Economy_ScarcityPriceGradient`.
- In new code, cast explicitly: `(float)a / b`.

### `owned` is a reserved word

- `owned` is a parameter-ownership modifier (like `out`, `inout`, `notnull`). A local named `owned`
  fails with `error: Broken expression (missing ';'?)` on a line that reads fine.
- When compile-check reports "Broken expression" on a correct-looking line, suspect the identifier
  name before the expression. `out` is reserved the same way.

### `float` is IEEE binary32

- Absolute time counted from year zero loses all useful precision. A stamp of
  `(year * 366 + dayInYear) * 24 + hour + minute / 60` at the default campaign year **1989**
  (`SCR_TimeAndWeatherHandlerComponent.c`, `defvalue "1989"`, range 1899-2050) is about 1.75e7, where
  the float increment is **2**. A 12-minute difference reads exactly `0.0`.
- Measure from an epoch. `OVT_SleepSchedule` uses `EPOCH_YEAR = 1989`, which puts a default campaign
  near 4.8e3 hours.
- Even then the increment near 4.8e3 is about 0.00049 h, so the shared test `EPSILON` (1e-4) is too
  tight for a difference of two stamps: a 12-minute delta measures `0.2001953`. Use a local
  tolerance of about 0.01. Exact halves and whole hours stay exact.
- A float64 model mispredicts results: `FormatRemaining(4.2)` gives `"4h 11m"` in binary32 and
  `"4h 12m"` in float64. Compute expected test values in float32.

### `RandomGenerator.RandInt` is max-exclusive

- `RandInt(min, max)` never returns `max`. `RandInt(0, 1)` only returns 0. `RandInt(0, 0)` is an
  empty range and logs `SCRIPT (E): RandomGenerator.RandInt: invalid parameters`.
  `RandIntInclusive(min, max)` is the inclusive variant
  (`Scripts/Core/generated/System/RandomGenerator.c`).
- Index rolls use `RandInt(0, list.Count())`, never `Count() - 1`. BUG-008 was 13 call sites written
  the wrong way: an error on every single-element list and the last element never picked.
- Still latent (left alone because a fix shifts gameplay distributions): value rolls with inclusive
  intent that error when min == max, such as `RandInt(item.minStock, item.maxStock)`
  (`OVT_TownController`, `OVT_EconomyManagerComponent`), `RandInt(1, maxToBuy)`,
  `RandInt(1, GetDemand(id))`, `RandInt(patrolGroupsMin, patrolGroupsMax)`. The correct fix is
  `RandIntInclusive`.

### `vector.Distance` is not correctly rounded

- Measured on 1.7.0: exact at 1, 5, 100, **1024**, **1500** and **2048** m; **+1 ULP at 1000 m**
  (1000.000061) and **at 2000 m** (2000.00012).
- A test that asserts behaviour exactly at a range boundary can pin nothing. At range 1000 the
  measured value fails both `<` and `<=`, so swapping them does not turn the case red.
- Some boundaries cannot be reached through geometry at all: no pair of points returns exactly
  2000.0 (the form `(1200, 0, 1600)` gives the same result).
- Probe the engine's return before writing a boundary test and use a separation measured exact
  (1500 m). If the boundary is unreachable, move the comparison into a `float`-taking helper, as
  `OVT_InfluenceRules.IsWithinMomentumRange(float)` does.
- Side effect, not a defect: two towns exactly 2000 m apart do not exchange revolutionary momentum.

---

## Prefabs and components

### Same-GUID prefab and conf overrides are deltas, not replacements

- An addon file that reuses a vanilla resource GUID is **merged onto** the vanilla resource. A
  3-line override strips nothing, and an empty `components { }` block removes nothing.
- The merge is element-wise, keyed on element GUID: a new GUID appends, a reused GUID replaces that
  element. A delta that restates an array replaces the array.
- Proof: `OVT_TEST_Init_FieldManual_DeltaMergesAndLinksResolve` (repointing Overthrow's field-manual
  category at vanilla's Introduction GUID `{5668E0CC56064794}` took the count 6 → 5; restoring
  `{59908331EDFD9788}` restored the append). Also `Prefabs/Characters/Core/Character_Base.et` is 4
  lines over vanilla's 1,258, and `Configs/System/chimeraInputCommon.conf` is a fraction of
  vanilla's 9,583 lines, yet characters have components and the game has keybindings.
- Inverse trap: do not conclude a component is **absent** from the delta plus the parent named in
  its header line. If the Overthrow file's `.et.meta` GUID equals a vanilla prefab GUID, the
  vanilla same-GUID file is the real inheritance source. Overthrow's
  `TransmitterTower_01{,_medium,_small}_base.et` say `: Tower_Base.et` and show no `RplComponent`,
  but their GUIDs (`{68CA807F237FFB7A}` etc.) match vanilla prefabs that carry one
  (`TransmitterTower_01_base.et:129`).
- The reference extraction has no `.meta` files, so grep both trees by path when you look for a GUID.
- **Conflicts with `docs/features/core/persistence/tasks.md`** (lines ~59 and ~202), which still says
  Overthrow's `PlayableGroup.et` override "strips" vanilla's `RplComponent`, `Persistence`,
  `m_bPlayable` and others. `CreateNewPlayableGroup` returns null without the group's `RplComponent`,
  and dedicated-server logs show groups created fine.
- Also noted in one line in `.claude/skills/enforcescript-patterns/persistence.md`.

### Overthrow prefabs written from scratch can lack vanilla components

- A prefab that replaces a vanilla manager but is a bare entity (not a child or delta of the vanilla
  base) silently lacks what vanilla relies on. This is a different failure from the delta case
  above: neither base nor delta declares the component.
- BUG-088: `Prefabs/GameMode/OVT_OverthrowFactionManager.et` had no `RplComponent` (vanilla
  `Prefabs/MP/Managers/Factions/FactionManager_Base.et` carries `RplComponent { Streamable Disabled }`).
  With no `RplComponent`, `Replication.BumpMe()` is a silent no-op, so
  `SCR_FactionManager.m_aPlayerFactionInfo` never reached a client. Single-player was immune.
- BUG-132: the same prefab lacked `SCR_DelegateFactionManagerComponent`. Faction relations reach
  clients only through the delegate entities it spawns, so every faction was hostile to itself on
  clients and "get in" was refused as "Hostile". Pinned by `OVT_TEST_Init_FactionDelegates_Spawn`.
- Still absent against vanilla, on purpose: `Persistence`, `m_DefaultRanks`.
- Rule: when server state is correct and the client disagrees, first check that the entity that owns
  the `RplProp` is replicated. Diff Overthrow manager prefabs against the vanilla base they replace.
- `SCR_GetInUserAction` lacks the self-hostile-faction guard that the door and handbrake actions
  carry; Overthrow's modded copy adds it.

### A second `ActionsManagerComponent` makes later components unreachable

- Adding an `ActionsManagerComponent` with a fresh GUID to a prefab that already **inherits** one
  puts two on the entity. The engine then drops components, and the symptom shows somewhere else.
- Proof (2026-08-22): on `Prefabs/Structures/Industrial/Houses/Warehouse_01/OVT_Warehouse.et` it made
  `OVT_StructureDestructionComponent` unreachable, so sabotage would have deleted the warehouse. The
  inherited manager came from Overthrow's own `Warehouse_01_Base.et` delta
  (`ActionsManagerComponent "{6A8E2D0000000030}"`).
- `compile-check.sh` cannot see it. Only
  `OVT_TEST_Init_StructureDamage_CEveryBuildableIsRetrofitted` did ("carries no reachable
  OVT_StructureDestructionComponent").
- Before adding an actions manager, walk the whole parent chain, including Overthrow's same-path
  deltas. "The sibling prefab worked" proves nothing.
- Fix: re-declare the inherited component GUID and restate **every** context and action, inherited
  ones included.

### `FindEntitySource` on an unloaded prefab returns an empty, non-null source

- `SCR_BaseContainerTools.FindEntitySource(Resource.Load(prefab))` on a prefab that nothing has
  loaded yet returns a non-null `IEntitySource` with `GetComponentCount() == 0`.
- Guard with `if (!source || source.GetComponentCount() == 0)`.
- A per-prefab cache built on that read memoises "declares nothing" for the session. Read first and
  insert into the cache only on a successful read (`OVT_PrefabPartUtils.GetDeclaredParts`, fixed
  2026-08-24). Measured: `Vest_6B3.et` → 12 components (loaded), `Scabbard_Bayonet_6Kh4.et` → 0.
- A test that spawns the prefab first cannot catch it, because the spawn loads the resource.
- Related facts:
  - `FindEntitySource` does resolve inheritance (an empty delta reports its base's components).
  - `BaseInventoryStorageComponent` inherits `InventoryItemComponent`, so "has an
    `InventoryItemComponent`" is not a "can be carried" test.
  - `GenericComponent`, `BaseLoadoutClothComponent` and `AttachmentSlotComponent` have no
    `GetOwner()`. Use `InventoryStorageSlot.GetStorage().GetOwner()`.
  - Vanilla declares slot parts in four places: `BaseLoadoutClothComponent.Slots`,
    `AttachmentSlotComponent.AttachmentSlot`, `BaseEquipmentStorageComponent.InitialStorageSlots`,
    `BaseSlotComponent.AttachType`.

### Vanilla supply crates are pre-hidden slots, not spawns

- Every vanilla cargo bed (`Ural4320_cargo.et`, `M923A1_cargo.et`) has a `SlotManagerComponent` with
  six slots `SupplyStorage_01..06`, each holding `SupplyStack_Large_01_Vehicle.et` (250 supplies
  each). `SCR_ResourceComponent.EOnInit` hides every stack whose container reads 0.
- Showing a crate is `SetFlags(EntityFlags.VISIBLE | EntityFlags.TRACEABLE, true)` on the stack.
  Play-tested 2026-08-22: the flags alone are enough; skip vanilla's simulation-state change.
- The bed is a **slotted child**, so its `EOnInit` hide runs after a root component's `OnPostInit`.
  Defer the first look, and bound the retry, because tanker/ammo/repair trucks have no supply slots.
  The truck root slot is named `Cargo` on both families.
- Vanilla's Get In supply gate is player-only: `SCR_GetInUserAction.CanBePerformedScript` refuses
  with `#AR-UserAction_SeatOccupied` when `BlockSuppliesIfOccupied()` and stored supplies > 0.
  `m_bBlockSuppliesIfOccupied 1` is authored on the bed's compartment manager only. For AI use
  `SetCompartmentsAccessibleForAI(false)`, but `SCR_AIGroup` writes the same flag in its own
  boarding flow, so the block can lapse.
- A `modded class` that fully replaces a method drops everything vanilla did there. Overthrow's
  `SCR_GetInUserAction` override had lost the supply block, `IsLoitering` and
  `IsGetInAndOutBlockedByDoorUser`. Diff against vanilla after each game update.

---

## Persistence

### Save contexts key each property by the local variable's name

- `SaveContext.Write(x)` writes a property named `"x"`. `LoadContext.Read(y)` reads a property named
  `"y"`. The format is name-keyed, not positional.
- A `Deserialize` whose locals have different names from `Serialize`'s finds nothing, leaves every
  destination at zero, and **returns success**. A binary container's `Read` always returns true
  (`LoadContext.c`: "Binary container will always return true!"), so only a round-trip test case
  can catch a rename.
- A per-instance field loop cannot work: writing `configName` once per record writes one property N
  times. Use one `array<ref OVT_PersistedX>` of a record class (`OVT_PersistedJobV2`,
  `OVT_PersistedLoadoutItem`).
- Check every `Read()` return where it can fail. On failure abort the payload and log an error;
  do not apply an empty result over live state.
- Do not write `array<bool>`; nothing in the tree shows it round-trips. Use `array<int>` of 0/1.
- Proof: `OVT_JobManagerSerializer.DeserializeVersion2()` carries the note (2026-08-09). It was hit
  again in `occupying/objectives` (reader locals `readConfigName` against writer `configName`
  restored nothing and wiped the live objective).
- **Conflicts with `.claude/skills/enforcescript-patterns/persistence.md`**, whose template comments
  `context.Read(someValue); // SAME ORDER as Serialize`. Order is not what matters; the names are.

### Scripted persistence config rules are never called

- A script-defined `PersistenceConfigRule` bound in a persistence `.conf` is dead code. Measured
  2026-08-03 (BUG-018): `IsMatch` was called 0 times across world load, the first tracking of every
  character, and 300 forced `ReloadConfig()` calls. Still true in 1.8 (`docs/bugs/reforger/RFG-004.md`).
- Use `PersistenceSystem.GetConfig(entity)` → change (for example `m_bSelfSpawn = true`) →
  `SetConfig(entity, config)`. Wrapped as `OVT_PersistenceTracking.MarkForSelfSpawn()`.
- `ReloadConfig()` resets a scripted config to the rule-matched one. Never re-match an entity after
  marking it.
- Also in `.claude/skills/enforcescript-patterns/persistence.md`.

### `RequestSpawn` and lazy tracking hazards

Main facts are in `.claude/skills/persistence-forensics/SKILL.md` (collection-wide `RequestSpawn`
wedges every later save; registration is lazy, so untracking needs an `IsTracked()` retry). Extra
facts measured for BUG-118 on 1.7.0:

- The collection-wide callback never fired even on collections with no live instances
  (AIGroup, AIWaypoint). Only the Include-a-single-id form is proven to work.
- There is no delete-record-by-id API. An orphan record with a `SelfSpawn 0` config cannot be reached
  from script.
- Lazy registration can land up to about 300 frames after spawn. Never trust the return value of
  `StartTracking` / `StopTracking`.
- Untrack rebuild-on-boot entities through `OVT_PersistenceManagerComponent.UntrackTransient()`.
  Choke points: modded `SCR_AIGroup` (including `OnAgentAdded`, which catches AI that joins a group
  without `AddAIEntityToGroup`) and `OVT_Global.SpawnEntityPrefab` for waypoints.
- `SpawnEntityPrefabEx(res, true)` swaps in a random `SCR_EditableEntityVariant` prefab, so a
  record's prefab GUID can name a variant that nobody spawns by name.
- When a leak survives the obvious hooks, a pre-save census (`QueryEntitiesBySphere`, print tracked
  characters) separates "never hooked" from "untrack failed" in one run.

### Game Master arsenal boxes do not save deposited items

- Items put in a GM-spawned arsenal box are written nowhere (BUG-116, reproduced 2026-08-10).
  Vanilla `Storage/Arsenal.conf` has no `BaseInventoryStorageComponentSerializer`, and an item with a
  storage parent does not write its own root record. No error line.
- `OVT_AmmoBox_Placed`, vehicles and the `StorageBox.conf` crate family round-trip items correctly.
  "Items vanished from a box on restart": first ask if it is an arsenal box.
- `Item_Base.et` carries the native `Persistence` component, so every inventory item is tracked at
  spawn. Nested children are written with their ids inside the container's record; that is where
  normal load-time `already existing id` lines come from.
- A mod `.conf` override **does** win rule selection at `Priority >= 32500`. Vanilla's unset default
  is about 32500 (32400 loses, 32500 wins; measured 2026-08-25 on 1.8.0.10). Earlier attempts at
  30000 and 1 were below it. This proves selection only; the serializer round trip is untested. See
  `docs/bugs/reforger/RFG-006.md` and `docs/bugs/BUG-116.md`.
- To measure which config won: arsenal boxes have no native `Persistence` component (call
  `StartTracking(box, lazy: false)`), and vanilla's defaults are `SelfSpawn=true StorageRoot=true`,
  so the override must invert those flags or it reads as a win at every priority.
- Do not untrack items at spawn through a modded `SCR_EditableEntityComponent`: the arsenal box
  itself has an `InventoryItemComponent` and would be untracked too.
- Decoded record framing: `id (16 B, big-endian) | 8b 00 00 00 | 8 B prefab tag | flags | bit-packed
  payload`. Section headers carry the true root count; the decoder's "records" count includes
  nested-child ids.

---

## Networking

### `Rpc()` argument count and types are not checked at compile time

- The engine declares `proto protected void Rpc(func method, void p0 = NULL, ... void p7 = NULL);`
  (`scripts/GameLib/generated/Components/GenericComponent.c`, also `GenericEntity`, `WorldSystem`,
  `WorldController`). Every parameter is an untyped `void` with a default.
- A call with the wrong number or type of arguments compiles clean and silently does not deliver.
  `compile-check.sh` exit 0 says nothing about RPC call shape.
- Proof: BUG-090. `OVT_ContainerTransferComponent.SendProgressUpdate` sent four arguments to a
  three-parameter RPC, so progress bars never moved for anyone.
- Check the target method's parameter list by hand for every `Rpc(...)` you touch or review.
- `ScriptInvoker.Invoke(...)` is untyped in the same way. The typed `ScriptInvokerBase<func>`
  typedefs in `OVT_ProgressEventHandler.c` are the safe pattern.

### `ScriptBitWriter` / `ScriptBitReader` cannot be round-tripped from script

- `new ScriptBitWriter()` and `new ScriptBitReader()` compile and return non-null. The first proto
  call crashes the process: `Access violation. Illegal read ... at 0x28` at `writer.Tell()`.
  Measured 2026-08-12. The script object has no engine-side storage.
- `scripts/Core/proto/EnNetwork.c` gives no way to move bits between them (only `Tell()`). The
  engine's intended pattern is `SSnapSerializer.MakeWriter/MakeReader` over an `SSnapshot`.
  `new ScriptBit` has zero hits in the base game.
- So a hand-rolled positional `RplSave` / `RplLoad` stream (notably
  `OVT_OverthrowConfigComponent`) cannot have an automated round-trip test. A write without its
  matching read corrupts every later field, and it shows only on a real client.
- Do instead: list the positional type sequence of both methods and compare slot by slot, edit
  writer and reader together, bump the stream version so a mismatched build aborts loudly, and read
  the received value on a real client. Do not substitute a test that asserts something else.

### Hiding a reserved character: two traps

Both are invisible on a dedicated server. Fixed 2026-08-24 in `OVT_ReservationSyncComponent`
(BUG-185 / BUG-189 follow-ups).

- **Never take a character's physics body to `SimulationState.NONE`.** A proxy derives movement
  speed from its own body, while stance and gestures come from replicated commands. After a
  `NONE` → restore round trip the released player slides with still legs, but only on machines that
  ran the round trip. "Only walking is broken" is the diagnosis.
- Take collision off **per geom**: save each `GetGeomInteractionLayer(i)`, set it to 0, restore each.
  The body-level `SetInteractionLayer` / `GetInteractionLayer` answers for the whole body, so a
  restore stamps one merged mask on every geom (this left a released vehicle unable to drive).
  Vanilla works per geom too: `SCR_PhysicsHelper.RemapInteractionLayer`. Vehicles keep the
  `SimulationState.NONE` route.
- **Root-only `ClearFlags(VISIBLE)` does not hide a character on a machine that renders.** The
  geometry is in child entities (body, clothing, weapons). Vanilla hides with `recursively: true`
  and waits for `EOnInit` (`SCR_EditableEntityVisibilityChildComponent.c`). Overthrow stays
  non-recursive on purpose (`GetFlags()` reports only the root, so an exact restore is impossible).
  If visible reserved bodies are reported, suspect this first.
- Pinned by `OVT_TEST_Init_Persistence_ReservedCharacterKeepsItsSimulation`.
  `OVT_ReservationSyncComponent.s_bPhysicsHalfOnCharacters` is its A/B switch, not dead code.

---

## UI and input

### ActionContext priority alone does not shadow; flag bit `0x8` does

- A higher-priority `ActionContext` does not take an input away from lower contexts unless it has
  flag bit `0x8` (exclusive). Proof: BUG-156 (2026-08-13). Raising `OverthrowPlaceContext` from
  Priority 10 to 46 changed nothing; `Flags 2` → `0xa` fixed every double-fire (A place+jump,
  Y rotate+weapon, Esc cancel+pause menu).
- Vanilla recipe for an overlay that claims inputs while the character tier stays live:
  **Priority 45+, `Flags 0xa`** (`0x2` gameplay | `0x8` exclusive). `CharacterPlacementContext`,
  `ActionMenuContext`, gadget contexts and vanilla `BuildingContext` use it. Menu-mode contexts use
  `0x4`, often `0xc` / `0xe`.
- Exclusivity applies per input the context binds, not to the whole context. Sticks and WASD keep
  working when no ref binds them.
- The vanilla pause menu is `MenuOpen` in `IngameContext` (Priority 10, `Flags 0x2`). An exclusive
  context above 10 that binds `KC_ESCAPE` (for example through `MenuBack`) suppresses it.
- An unfiltered button source in an exclusive context repeats every frame under a PRESSED listener
  and still suppresses lower claimants (BUG-157/158).
- `InputFilterRepeat` plays the UI click sound on every pulse. For smooth repeat use an unfiltered
  source.
- `left_trigger` cannot be a combo modifier: vanilla `FocusAnalog` is an unfiltered analog axis in
  `PlayerCameraContext` (40) and zooms at once. **RB (`shoulder_right`) + d-pad** is the safe chord;
  RB is unbound in the character and vehicle gameplay tiers.
- **Conflicts with `.claude/skills/overthrow-ui-patterns/keybindings.md`** (lines ~142-146), which
  says a gameplay context uses `Priority 10` / `Flags 2`, names `OverthrowPlaceContext` as the
  example, and says "the base game uses `Flags 0` everywhere". Vanilla `chimeraInputCommon.conf`
  has 17 contexts at `Flags 0xa`, and `OverthrowPlaceContext` is `Priority 46` / `Flags 0xa` now.
  BUG-154 (F6) and BUG-156's analysis text state "priority claims the input", which only holds with
  bit `0x8`.

### A panel on the fullscreen map needs its own ActionContext

- `ActionContext MapContext` has no `Menu*` navigation action, and `chimeraMenus.conf` gives
  `MenuPreset MapMenu` only `MapContext`. D-pad navigation is dead in any panel docked on the map.
- Vanilla's fix, twice: `TaskListMapContext` (Priority 70, `Flags 0x26 0`), activated every frame by
  `SCR_UITaskManagerComponent`; `MapMarkerEditContext` (Priority 60, `Flags 0xc`) from
  `SCR_MapMarkersUI`.
- Add an `Overthrow<Screen>Context` that re-references the existing `Menu*` actions above
  `MapContext`'s priority 50, and call `ActivateContext` every frame only while the panel is
  visible. The default duration is 0 (one frame), so not calling it is the whole teardown.
  Reference: `OverthrowMapLayersContext` + `OVT_MapLayersUI`.
- Costs while the panel is open: `MenuUp/Down/Left/Right` at 70 shadow `MapToolMenuFocus` (d-pad left
  no longer returns to the tool strip), `MapPanVGamepad` / `MapPanHGamepad` (left stick stops
  panning) and `CharacterForward` / `CharacterRight`.
- `MenuLeft` is still needed for a `SCR_CheckboxComponent` row (`SCR_ToolboxComponent` registers only
  `MenuLeft` / `MenuRight`, and with `m_bCycleMode` false YES→NO is `MenuLeft` alone).
- Leave `MenuBack` unclaimed so `MapEscape` (`gamepad0:b`, `GadgetMapContext` priority 55) still
  closes the map.
- Nothing consumes the actions until focus is inside the panel (`SCR_ToolboxComponent` registers in
  `OnFocus`). Add a one-frame delay before the first activation: the click that opens the panel is
  A, and the context puts `MenuSelect` on A.

### Input-conflict checker: prove it sees your context

- The checker's coverage (inline `ActionContext` actions, VON at priority 110 on `KC_T` and
  `shoulder_left`) is described in `.claude/skills/overthrow-ui-patterns/keybindings.md`.
- A combo inherits every collision of its parts (vanilla ships `HintDismiss` on `pad_left + y` over
  live `pad_left` and `y`). A chord does not avoid a conflict.
- Zero findings from a tool that cannot see your context is not a pass. Inject a deliberate
  collision into your context, confirm
  `.claude/skills/overthrow-ui-patterns/scripts/check-input-conflicts.py` reports an `ERROR` and
  exits 1, then revert. The same applies to any lint or gate.

### Closing the map view is not stowing the map item

- `SCR_MapGadgetComponent.SetMapMode(false)` closes the map view only. The character keeps the map
  raised in hand. Vanilla stows the gadget and the view closes as a result.
- Correct order:
  ```
  comp.ToggleFocused(false);                                    // closes the view now
  gadgetManager.SetGadgetMode(gadget, EGadgetMode.IN_STORAGE);  // plays the stow
  ```
- `ToggleFocused(false)` does everything `SetMapMode(false)` does, and also clears `m_bFocused` and
  calls `SCR_PlayerController.SetGadgetFocus(false)`.
- Stowing first delays the close by the stow animation and causes a second close about 0.3 s later.
- `SetGadgetMode`'s hand→storage branch returns early for `EGadgetType.MAP`
  (`SCR_GadgetManagerComponent.c`), so `SetGadgetMode(IN_STORAGE)` alone never closes the view
  synchronously.
- Guard the stow: no gadget entity, no local controlled character, dead character, no
  `SCR_GadgetManagerComponent`, or `GetHeldGadget() != gadget` → do nothing.
- `ShowMap()` keeps `SetMapMode(true)` on purpose (no equip animation). Both `HideMap()` methods
  (`OVT_OverthrowMapUI`, `OVT_MapContext`) use the pattern since 2026-08-10. No compile check or
  test tier can see gadget state.

### A `#key` inside a larger string does resolve

- `"#OVT-MainMenu_FastTravel ($300)"` renders as `Fast Travel ($300)`. The engine resolves `#` keys
  as tokens bounded by whitespace and punctuation. Measured 2026-08-10 with
  `WidgetManager.Translate` in a live client. Concatenation onto a key is not a bug.
- `Translate("#OVT-Travelled ($%1)")` with no parameter renders `Travelled ($)`: an unsupplied `%n`
  is empty. A `#` key passed as a `%n` parameter resolves too.
- A raw key on screen almost always means the key is in `Language/localization_Overthrow.st` but
  not yet in the generated `localization_Overthrow.<lang>.conf` exports. Check with
  `grep '"OVT-YourKey"' Language/localization_Overthrow.en-us.conf`. The exports are regenerated in
  Workbench by a person; never edit them by hand.
- `%1` / `%2` placeholders are right for translation (word order), but an unresolved key then drops
  the numbers as well as the words.
- `SCR_InputButtonComponent` has no format-capable setter (`SetLabel` is a plain `SetText`). Build
  the string with `WidgetManager.Translate(...)` and pass it to `SetLabel`.

### A hover target cannot be enlarged through the widget tree

- Hit-tracing is clipped to the parent's arranged rect. A child larger than its parent draws
  outside the box (with `Clipping` off) but never gets `OnMouseEnter` there.
- Growing the inner container is squeezed by ancestor size overrides
  (`OVT_MapLocationElement.layout`'s outer `SizeLayout0` caps content at 32×60).
- Use a cursor-proximity magnet: each frame, hover the nearest eligible element within a screen
  radius of `SCR_MapEntity.GetMapCursorWorldPosition` (radius px ÷ `GetCurrentZoom()` = metres). The
  gamepad's virtual cursor drives it the same way. Route through the elements' real
  `OnMouseEnter` / `OnMouseLeave` with idempotence guards.
- Reference: `OVT_OverthrowMapUI.TickHoverMagnet` and `m_fHoverRadius` (2026-08-13).

### `.layout` measure and slot traps

Measured in a live Workbench check, 2026-08-15. Write-up:
`docs/features/gm/overthrow-panel/context.md`.

- Overlay measure ignores `AlignableSlot` **vertical** padding. Top/bottom padding applies only at
  arrange, so content spills past a stretched background by T+B. Put vertical spacing on child
  `LayoutSlot` paddings (those are measured) and keep only horizontal padding on the alignable slot.
- Slot align values: 0 = left/top, 1 = center, 2 = right/bottom, 3 = stretch.
- `FrameWidgetSlot` positions through `OffsetLeft` / `OffsetTop`. `PositionX` / `PositionY` are
  Workbench mirrors the engine does not read; position alone renders at 0,0. Write both.

---

## AI and vehicles

### AI vehicle driving levers

- **Never copy an absolute `FrictionCoefficient` across vehicle classes.** `Wheeled_Truck_Base`
  ships 0.055, `Wheeled_APC_Base` 0.15. The Chotain stuck-truck fix is `FrictionCoefficient 0.1` on
  `Ural4320_transport.et` and `M923A1_transport.et` only; the same 0.1 on a BRDM-2 or LAV-25 is a
  grip reduction. Other defaults: `Min Prediction Distance` truck 3 / APC 2.3 / car 2;
  `MaxReverseTravelDistance` 15 everywhere (30 permits a 30 m manoeuvre loop; not needed).
- **No script can press or release a vehicle horn.** `SetVehicleHorn` has no caller in the vanilla
  tree; horn use is native AI driving. Known triggers: a MOVE order the crew keeps failing, and an
  obstacle in front. The only script remedy is a watchdog that writes `SetVehicleHorn(0)`.
- Levers that work:
  - `AICarMovementComponent` prefab attributes (on the vehicle): `Min/Max Prediction Distance`,
    `SteeringPID`, `FrictionCoefficient`, `CruiseVehicleSpeedKmh`, `Max Stuck Time`,
    `MaxReverseTravelDistance`. The script surface is only `SetCruiseSpeed`.
  - Stuck hook: `SCR_AIGroupUtilityComponent.GetOnMoveFailed()` →
    `(EMoveError moveResult, vehicleUsed, isWaypointRelated, moveLocation)`. Vanilla's STUCK
    response is get out and walk (`SCR_AIProcessFailedMovementResult.c`); its `UNKNOWN` + waypoint
    branch returns RUNNING forever.
  - Detour: `RoadNetworkManager.GetReachableWaypointInRoad(agentPos, goal, range, out pos)` +
    `AIGroup.AddWaypointAt(wp, 0)` (recipe in `SCR_ResupplyTaskSolver.c`). Moving a waypoint
    (`SetOrigin` + `OnTransformReset()`) forces a replan.
  - Path: `AIBaseMovementComponent.GetCurrentPath(out points)`.
  - Physics nudge template: `SCR_PushVehicleAction.c`. Wheel lift:
    `VehicleWheeledSimulation.WheelHasContact(i)`. Safe teleport: `BaseGameEntity.Teleport(mat)` +
    `SCR_TerrainHelper.OrientToTerrain` + zero both velocities; never `SetOrigin`.
  - Navmesh cost-out at runtime: spawn a blocker on physics layer `EPhysicsLayerDefs.NavmeshVehicle`
    only, then `SCR_AIWorld.RequestNavmeshRebuildEntity` (server; `SCR_DestructionUtility.c`). The
    rebuild covers the bbox across all navmesh projects.
- Dead ends: dynamic navmesh obstacles or carving, per-project rebuild,
  `AIPathfindingComponent.SetAreaCosts` (no config class), `AITaskSetPathfindingFilters` (empty
  stub), runtime navlinks, AWD / diff-lock, a "roads only" waypoint flag (does not exist),
  `AIExtraMoveParams` (soldier combat move only). `SetThrottle` / `SetSteering` fight the AI driver
  every tick unless you `DeactivateAI()` first.

### AI at elevated posts, smart actions and perception

- Ladder pathing works since Reforger 1.8; tower and sniper placements are fine. Teleport-to-post
  is still the proven spawn pattern. Vanilla's version:
  `SCR_AIAllocateActionsForDefendActivity.OccupySA()` (`Teleport` → `ReserveAction` →
  `SCR_AIMessage_PerformAction`), triggered by `SCR_DefendWaypoint.SetFastInit(true)` + preset tags.
- `AISmartActionComponent.GetActionOffset()` is **local** space. Correct:
  `mat[3] + offset.Multiply3(mat)` (`SCR_AIGetSmartActionSentinelParams.c`). Vanilla `OccupySA` and
  `SCR_AISetPosition` omit the rotation; do not copy them.
- `SCR_AISmartActionComponent.ReserveAction` leaks when the user entity is deleted.
  `IsActionAccessible()` then stays false. Call `ReleaseAction()` before a despawn.
  `IsActionAccessible()` is a reservation flag, not a reachability test.
- `SCR_AIGroup` member spawns are frame-deferred (`m_delayedSpawnList`), snapped to the nearest
  navmesh and clamped to terrain height. Never position a member synchronously; hook
  `GetOnAgentAdded()`.
- `SA_CoverPost.bt` wraps its move in `ForceNodeResult Success`, so the AI poses wherever it stands
  (the "sniper guarding from under the tower"). `SA_ObservationPost.bt` fails hard and releases.
- **Window glass blocks AI perception traces.** A guard at `GuardTower_01`'s authored cabin post
  sees nobody through intact glass. Same on vanilla Everon.
- **Smart actions never fire a weapon.** The only fire nodes are under `Attack.bt` →
  `Attack_Default.bt` → `Fire_*.bt`. Attack (priority 90) pre-empts PerformAction (30) only when the
  engine selects a target, which needs line of sight.
- Recipe for a guard that fires from height: teleport to an **open-air** position (the walkway,
  +1.5 m forward of the `GuardTower_01` post) and give **no waypoint**. An idle group keeps full
  threat reactions; every post waypoint parks it in the blind cabin.
- AI skill: `SCR_AICombatComponent.m_eAISkillDefault` sets the aim-error sigma: NOOB 4 / ROOKIE 2 /
  REGULAR 1 / VETERAN 0.5 / EXPERT 0.25 / CYLON 0. Error scales with distance (×0.05 point-blank to
  ×1.4 at 200 m+), ×2 in poor light, ×0.5 for sniper rifles. **Vanilla
  `SCR_AICombatComponentSerializer` restores the saved skill over the prefab default**, so tracked
  characters keep an old skill after a prefab retune. Call `ResetAISkill()` when a body attaches
  (`OVT_RecruitManagerComponent`).
- Civilians have the full combat AI stack (all on `Character_Base.et`). They are meek through data:
  the CIV faction is friendly to all, and they have no weapon. To make one fight, change faction
  and give a weapon and magazines; no entity swap.
- Recruits that will not fight (BUG-146) had three causes: vanilla `GetPlayerFaction()` returns
  null/CIV for Overthrow players (they register as civilian on purpose); the disguise gate in modded
  `SCR_ChimeraAIAgent` must be bypassed on `HasAnyWeapon()` (`IsVisiblyArmed()` is hands only);
  commanding slave groups have no faction in vanilla, and `IsMilitary()` gates group perception.
- Moonwalking AI (BUG-147): releasing possession while an inventory menu still exists on the
  possessed character pins its facing. Server-side resets (`OVT_WorldUtils.ResetAIAimState`) do not
  cure it. Defer the possession restore (300 ms after the close event, which fires when teardown
  starts) and make the `m_OnInventoryOpenInvoker` subscription one-shot.
- Group prefab `.et` files can be edited by hand: the resource GUID is in the `.meta`, and a child
  overrides parent components by the **parent's** component GUIDs.

---

## Entities and spawning

### Teleport and spawn-point traps

- **Never `SetOrigin` an entity that sits in a vehicle compartment.** It throws the entity
  somewhere unrecoverable (map marker in the ocean, south-west) while the compartment still thinks
  it is seated. Test `CompartmentAccessComponent.IsInCompartment()` first. Vanilla's exit is
  `GetOutVehicle_NoDoor(transform, ...)`, sent through an owner-targeted RPC
  (`SCR_EditableCharacterComponent.GetOutVehicleOwner`); a bare server call is unproven.
- `SCR_Global.TeleportPlayer` swaps the character for its vehicle and moves the whole vehicle
  (`Functions.c`), so occupants come along. Do not gather them separately.
- `SCR_Global.TeleportPlayer` sets **position only**. Apply facing separately
  (`Math3D.AnglesToMatrix` → `BaseGameEntity.Teleport`). Proof: BUG-165.
- `OVT_WorldUtils.FindSafeSpawnPosition` ignores its mins/maxs box when the spawn-point search runs:
  it returns the nearest `OVT_SpawnPointComponent`'s **pedestrian** point first. A vehicle-sized
  caller must pass `skipSpawnPointSearch = true` (`FindSafeVehicleSpawnPosition` does). It also
  never tests `pos` itself; it samples a 2 m sphere and raises Y up to 2 m. "Near but not on top of
  X" needs a real ring search. Proof: BUG-163.
- `RoadNetworkManager.GetClosestRoad` and `BaseRoad.GetPoints` have no vanilla call site, but
  Overthrow's wrappers are proven: `OVT_WorldUtils.FindNearestRoadSpawn` and
  `OVT_TownVehicleSourceConfig.FindRoadsideSpot`. Fail closed on a null road manager.

---

## Debug drawing

### `Shape.Create*` draws only in Workbench

- `Shape.CreateLine` / `CreateLines` / `CreateCircle` / `CreateSphere` (in
  `scripts/Core/generated/Debug/Shape.c`) are debug geometry. In a shipped client they succeed,
  return a `ref Shape`, log nothing and draw nothing.
- Proof (2026-08-23, `gm/waypoint-viz`): perfect in Workbench Play mode, invisible to a GM on a
  dedicated server while the renderer logged `DRAWING 3 points` every frame. A per-frame "I am
  drawing" trace with nothing on screen means the draw primitive is wrong, not the data.
- Almost every vanilla `Shape.Create` call sits behind `#ifdef WORKBENCH`, `ENABLE_DIAG` or a
  DiagMenu gate. `SCR_WaypointLinesEditorUIComponent.c` is ungated but also has a `CanvasWidget`
  path.
- For a line a player or GM must see: `workspace.ProjWorldToScreenNative(worldPos, world)` into
  `LineDrawCommand.m_Vertices`, then `canvas.SetDrawCommands(commands)`. `SetDrawCommands` replaces
  the whole list, so own your canvas; do not share one.
- "Verified in Workbench" verifies nothing visual.
- **Conflicts with `Scripts/Game/Components/GM/OVT_GMWaypointRenderer.c` in this tree**: its header
  ("WHY Shape AND ONLY Shape") argues for `Shape.CreateLine` alone and it has no canvas path.

### `Shape.CreateLines` / `CreateTris` family crashes per-frame Workbench viz

- Do not use `Shape.CreateLines`, `CreateLinesLoop`, `CreateSeparateLines` or `CreateTris` in
  `_WB_AfterWorldUpdate`. It crashed Workbench twice on 2026-08-18.
  - With method-local vertex buffers: the call references the caller's array and renders after the
    method returns → jitter, then a native access violation.
  - With class-member buffers sized exactly to `num` (the vanilla `SCR_PowerLineJointEntity.c`
    pattern): still crashed. Cause never found.
- Use the copy-safe calls: `Shape.CreateArrow` (see `OVT_BaseControllerComponent`), `CreateCircle`,
  `CreateSphere`, `Create`. A bare `ShapeFlags.ONCE` call needs no stored handle.
- A buffer passed to `CreateLines` must be exactly `num` long or nothing renders
  (`OVT_GMWaypointRenderer.c`; its comment that vanilla "only ever passes a LOCAL array" is too
  broad).
- Unfixed instance: `Scripts/Game/Entities/OVT_StartCameraPos.c` (local `vector points[12]` →
  `CreateTris` in a Workbench-only block). Selecting that entity in Workbench can crash.
- Editing a live `[Attribute]` declaration while Workbench runs can crash it by itself. After a
  crash that follows a script edit, restart Workbench before you trust a value-dependent repro.

---

## Workbench and test tooling

### An open Workbench can play-test stale scripts

- Workbench does not always pick up script files edited from WSL while it is open. A play session
  can run the old compiled scripts even though `tools/compile-check.sh` (a separate instance)
  passed. Proof: BUG-080.
- When a play-test contradicts what the code can do, first ask the user to stop play, focus
  Workbench, run **Validate and Reload Scripts** (Script Editor `Shift+F7`), and retest.
- To inspect live state, give the user a Script Console snippet as a `.tmp/*.c` file (chat paste
  damages snippets). `= {}` array initializers do not parse in the console; use `new array<T>()`.

### `[Overthrow] Save point FAILED` on every Workbench autosave is normal

- It fires on each 10-minute autosave in a Workbench session. Autosaves work in deployed SP and MP.
  Not a defect; the user relies on it to force manual saves.
- Workbench play-test logs: `<My Games>/ArmaReforgerWorkbench/logs/logs_<date>/console.log`.

### Autotest framework facts not in the tool docs

The contract is in `tools/README.md`, authoring rules are in
`.claude/skills/workbench-workflow/SKILL.md`, and who may run what is in `.claude/test-policy.md`.
Extra facts:

- `SetResultFailure` takes a format string plus at most **three** parameters
  (`SCR_AutotestCaseBase.c`). A fourth passes `compile-check.sh` (exit 0); the runtime compiler then
  rejects the file and `run-tests.sh` reports exit 2 with no `junit.xml`. Concatenate instead.
  `PrintFormat` has the same three-string limit.
- So compile-check exit 0 does not prove the scripts load. This and `Rpc()` arity are the two known
  blind spots; both are argument-count faults on variadic or defaulted prototypes.
- A case class with no `[Test(suite: ...)]` compiles and **never runs**, with no warning. The only
  sign is that the suite's total count does not change. Compare totals after adding cases.
- A case that restores its caller with `SCR_Global.TeleportPlayer` leaves that teleport in flight at
  case end, and it overrides the next case's teleport, which then polls forever at the old
  destination. Re-issue the teleport on every poll while not arrived. A case that passes alone and
  fails in its suite has this shape (`OVT_TEST_Init_ProductionSeam_ISiteAccessGate`,
  `OVT_TEST_Campaign_ResourcePort`).
- The framework is inherited without an `addon.gproj` change: `ArmaReforger.gproj` adds
  `scripts/Autotest/Game` to the base game's `game` script module.
- Workbench CLI (`ArmaReforgerWorkbenchSteamDiag.exe`): `-gproj`, `-wbmodule`, `-exitAfterInit`,
  `-wbsilent` (needed for exit codes), `-plugin`, `-loadAddons`, `-scriptAuthorizeAll`,
  `-packAddon*`, `-publishAddon*`. `WorkbenchPlugin.RunCommandline()` is the hook for custom
  automation. Evidence: `docs/features/dev-ops/workbench-automation/findings.md` and
  `docs/features/dev-ops/autotest-foundation/findings.md`.

### Which checkout did the tool actually test

Every Overthrow checkout has addon ID `Overthrow` and GUID `59B657D731E2A11D`. The addon farm and
the file-identity guard that handle this are in `tools/README.md` ("The addon farm"). Extra facts:

- `compile-check.sh`'s **verdict** can belong to another checkout. All checkouts share the
  `OverthrowCI` profile and the tool picks the log directory by timestamp. Seen 2026-08-21: a clean
  `compile-check: OK` whose log began with another tree's `-gproj`. Confirm with
  `tools/compile-check.sh --keep-log` then `grep -n "CLI Params" .tmp/compile-check/last.log`. A
  different file count between checkouts is the other sign.
- Fast tree-identity check for a test run: find a test class this branch renamed and grep
  `autotest.log` for both names.
- Never add a path-string fallback to the addon-load guard. One turned a wrong-tree run into a
  false green. (`compile-check.sh` still has a hardcoded `Overthrow\.Arma4` match in its
  proof-of-load message; harmless there, do not copy it.)
- `cmd.exe /c mklink /J <link> <target>` needs the two paths as separate arguments.

### Python text mode destroys a lone CR in source files

- Some source files have a lone CR (0x0D) byte in the middle of a line.
  `Scripts/Game/Tests/TestSuites/Init/OVT_TEST_InitSuite.c` has two (`//! ` + CR + `eturn ...`).
  EnforceScript compiles them because they stay inside a comment.
- `open(path)` in text mode turns each lone CR into `\n`. Writing back splits the comment and gives
  `error: Syntax error` about 11,500 lines from the region you edited.
- Script edits in **binary mode** (`open(p, 'rb')` / `'wb'`) or with `newline=''` on both calls.
  Check with `grep -c $'\r' <file>` before and after; the count must not change.
- Conflict markers from `git checkout --merge` are `<<<<<<< ours` / `>>>>>>> theirs`.

### Code execution in a live session is possible

- `ScriptModule.CompileScript(GetGame().GetScriptModule(), text, out err, out line)` + `.Call()` is
  a runtime eval in Workbench, diag and headless builds. `LoadScript` compiles from a `$profile:`
  path.
- NetAPI: a Workbench-only TCP RPC server on port **5775** (`enableNetApi=true`) that dispatches to
  script-side Net Handlers of a loaded mod. Example: `github.com/steffenbk/enfusion-mcp-BK`.
- Reload hotkeys: Script Editor `Shift+F7` (Validate and Reload Scripts), World Editor `Shift+R`
  (Reload Game Scripts). A hot reload is almost certainly a full VM teardown.
- EnforceScript has no file-mtime API. A file protocol must be based on existence or a sequence
  number, and only `$profile:` allows write and delete.
- Full research (1.7.0.54): `docs/features/dev-ops/workbench-automation/live-session-debug-research.md`.

---

### Merge `localization_Overthrow.st` entry by entry, never by text hunk

- Resolving git conflict hunks duplicated a whole entry (`OVT-Msg-WantedSeen`, main to v1.5 merge, 2026-08-19). `git checkout -m` re-runs the merge driver at a different granularity than the original merge, so hunk indices are not stable.
- Treat the file as structured data: parse, 3-way merge keyed by `Id`, re-emit. Per field: both sides equal, keep; one side equals base, take the other; both differ, ask the user.
- Format: `StringTable { ItemClassName "CustomStringTableItem"` then `Items { ... } }`, with no trailing newline after the final `}`. Entries sort case-insensitively by `Id`. Each entry is `CustomStringTableItem "{GUID}" {`, field lines, `}`.
- A value can continue onto the next line with a trailing `\`. A naive line parser breaks on it.
- Verify after the merge: entry count is the union, no duplicate `Id`, brace balance is 0, and every value came from one of the two sides. An unbalanced brace in this file is data loss on the next Workbench save.
- The `.conf` exports beside it are Workbench output. Never write them (see `AGENTS.md`, Working Rules).

## Local server and install

### `launch-server.sh --mode dedicated` packs the tree and deletes root files

See `tools/README.md` ("`--mode dedicated` is refused"). Summary: against a source tree it writes
`data.pak` and removes non-addon root files; afterwards every launch loads the pak while
`Loaded addons:` still names the source path. The sign is `(packed)` beside this repo's
`addon.gproj` in the log. Verify which tree compiled by a script warning's file:line, never by the
addon list. Guards: `--mode dedicated` needs `--config`; `ovt_assert_unpacked()` refuses to launch
while `<repo>/data.pak` exists. A present `data.pak` also changes `compile-check.sh`'s file count.

### Local dedicated server and client join

See `tools/README.md` (`launch-server.sh`, "Local mode has no player identities", "The Workbench
cannot be the client"). Summary and extras:

- Use `--mode local`. Join with
  `tools/launch-game.sh --profile OverthrowClient1 --timeout 3600 -- -client 127.0.0.1:2001`.
  The client default timeout is 600 s and kills a session mid-play.
- `-config` and `-addons` together are fatal (`-config cannot be used together with addons!`).
- Local mode authenticates nobody; `-ovtDevUid` makes `OVT_Global.GetPlayerUID` synthesise
  `DEV_<playerId>`. It is a CLI gate, not a compile gate: `addon.gproj` defines `WORKBENCH` /
  `PERSISTENCE_DEBUG` only in its `workbench` configuration, so `#ifdef WORKBENCH` is dead code on a
  dedicated server.
- `58D0FB3206B6F859` is the base game `ArmaReforger.gproj`, not EPF, whatever `ADDONS_OVT` in
  `OVT_AutotestFramework.c` suggests.
- A source client and a source server validate with no `rpl-validation-*` switch. Needing one means
  the two ends differ.
- A client join to a dedicated-mode local server stalled twice at backend auth
  (`ServerImpl: authentication timeout`, reason=3).

### Reforger install path and reference extraction

The extract → compare → report flow is in `docs/reforger/README.md`. Extras:

- Game install: `N:\Program Files (x86)\Steam\steamapps\common\Arma Reforger` (the old
  `N:\SteamLibrary` path is dead). The build id comes from `steamapps\appmanifest_1874880.acf`.
- `update-arma-scripts.ps1` needs `N:\Temp\PakEntpacker\PakEntpacker.exe`. From WSL:
  `powershell.exe -NoProfile -ExecutionPolicy Bypass -File "N:\Projects\Arma 4\Overthrow.Arma4\update-arma-scripts.ps1" -VersionLabel "<label>"`
  (about 7 GB of paks, takes minutes). A re-run on the same build replaces in place; an archive of
  an old build is about 1.5 GB.
- Game updates move content between numbered paks. On "Source folder not found", find which
  extracted `dataNNN` folder holds it now and update `$extractionMap`. The map must stay
  `[ordered]@{}`, because later paks layer over earlier ones.
- The extracted reference tree has no `.meta` files.

## Traps found during feature work

These entries came out of individual feature builds. Each one names the feature doc that holds the full record.

### Hit-zone max health caps at 65 535
- The engine stores hit-zone health in 16 bits. `SetHitZoneHealth(200000)` reads back 65 535.
- A multi-phase destructible whose `m_fBaseHealth + sum(m_fPhaseHealth)` is above the cap spawns past its ruin line, and the first registering hit ruins it.
- Rule: keep base + all phases at or under 65 535 (Overthrow uses 32 000 + 32 000 with `DamageThreshold 50`).
- Net: `tools/check-destructible-health.py` scans every `.et`; Init cases E/F of `OVT_TEST_Init_StructureDamage` pin it.
- Proof: `docs/features/core/damage/context.md` (post-close fixes 2026-08-21 and 2026-08-22).

### A ruined hit zone stays at 0 / 0; only FULLHEAL lifts it
- Vanilla zeroes the hit zone (health 0, max 0) at the last destruction phase. `GoToDamagePhase(0)` does not restore it.
- `SetHitZoneHealth(v)` does not lift a zone out of 0 / 0 (reads back 0 / 64000).
- Fix: `SetMaxHealth(v, ESetMaxHealthFlags.FULLHEAL)`.
- Proof: `docs/features/core/damage/context.md`.

### `OnDamage()` is handed the pre-hit health
- One overkill hit never crosses a phase line; only a sequence of hits does.
- Tests that assert a phase change must loop hits through `DamageManagerComponent.HandleDamage(SCR_DamageContext)`.
- Proof: `docs/features/core/damage/context.md` (near line 626).

### A damage manager with zero hit zones is silently dropped
- A `SCR_DestructionMultiPhaseComponent`-family component with no hit zone is removed by the engine. The only sign is `DEFAULT (E): HitZoneContainers require at least one hitzone`; `FindComponent` then returns null.
- Fix: always author `"Additional hit zones" { SCR_HitZone Default { HZDefault 1 ... } }`.
- Proof: `docs/features/core/damage/context.md`.

### `GetModelAndRemapFromResource` does not walk prefab inheritance
- A damage-phase model given as a prefab that inherits its mesh resolves to nothing.
- Fix: phase models must be a bare `.xob`, or a prefab with its own inline `Object` line.
- Proof: `docs/features/core/damage/context.md`, `implementation.md`.

### A destruction phase change swaps the root's model only
- Child entities stay visible and traceable after the root becomes a ruin (furniture and lights float; rubble sits inside intact sandbags).
- Fix: hide and restore the child subtree in the `SetDamagePhase` funnel. Record only children that were visible at ruin time (pre-hidden children are a real vanilla shape) and run a second pass about 500 ms later for slotted children. Visibility is local render state, so run it on every machine.
- Proof: `docs/features/core/damage/context.md` (2026-08-22), Init case G.

### Engine-driven phase changes bypass script ruin paths
- Game Master "Neutralize" calls `Kill()`, which goes through `OnDamage`'s total-destruction branch and replicates silently. A script-side ruin RPC never runs.
- Fix: hang effects and state toggles off an overridden `SetDamagePhase()` funnel, with a suppress flag for restore and JIP.
- Proof: `docs/features/core/damage/context.md`.

### Vanilla has no area fire
- `FireDamageSystem` ticks only entities that are themselves alight. `SCR_FlammableHitZone` damages its own occupants, never bystanders. A burning ruin is cosmetic.
- Fix used: a server-side 1 Hz `QueryEntitiesBySphere` that calls `SCR_CharacterDamageManagerComponent.DamageRandomHitZones(dps, EDamageType.FIRE, ...)`.
- Proof: `docs/features/core/damage/context.md` (2026-08-22).

### `CallLater` rejects `EntityID` arguments
- Error: "Pointer inherited type 'EntityID' is not supported".
- Fix: pass the `IEntity` and null-check it on arrival (house idiom, see `OVT_InventoryManagerComponent.c`).
- Proof: `docs/features/resistance/field-repair/context.md`.

### `SCR_AutotestCaseBase.PrintFormat` / `SetFailure` take at most 3 string params
- The fourth parameter is `LogLevel`. A call with four strings is a compile error.
- Fix: `Print(string.Format(...))` for four or more.
- Proof: `docs/features/occupying/deployments/context.md`, `docs/features/logistics/vehicle-rearm/context.md`.

### Item previews spawn a throwaway instance with no world
- `ItemPreviewManagerEntity.SetPreviewItemFromPrefab` renders an icon from a spawned instance whose `GetWorld()` is null.
- Any component whose `OnPostInit` uses `GetOwner().GetWorld()` null-dereferences on a previewable prefab (shop houses, fuel stations, garages, warehouses).
- Fix: null-world guard in `OVT_Component.OnPostInit`; components that allocate state return early for a preview.
- Proof: `docs/features/logistics/storage/context.md` and `tasks.md`.

### Binary save containers cannot report a missing key (extends "Save contexts key each property by the local variable's name")
- `LoadContext.c`: `DoesKeyExist` / `DoesObjectExist` carry "Binary container will always return true!".
- A mismatched name cannot fail. It yields a default-constructed value, and compile-check gives the same exit code and file count.
- A checked `Read()` cannot catch it. Only a save and reload round-trip case can.
- Proof: `docs/features/logistics/resource-production/context.md`.

### `ReapplyLatestSaveData()` re-applies only the game-mode entity's record
- The request is `Instances = {owner}`. No round-trip case can reload a buildable, vehicle or placeable.
- It re-applies into a live session, so an apply path must go through the broadcasting setters. A direct write to a replicated field passes a one-machine suite and leaves every client stale.
- A load-time credit to state that a later serializer clears (for example the deployment pool) must be queued to `PostGameStart()` / `CallLater(0)`.
- Proof: `docs/features/economy/fuel/context.md`, `logistics/resource-production/context.md`, `virtualization/base-defense-migration/context.md`.

### Persistence config priority: vanilla's unset default is about 32500
- A config with no `Priority` competes at about 32500 (32400 loses, 32500 wins). A mod override below that is never selected.
- Overthrow's Buildable config (`Priority 35000`) beats the vanilla Building config, so a built structure sees only the Buildable config's serializers.
- `ComponentSerializers` declared in a same-GUID `.conf` delta replaces the inherited array; it does not merge.
- When probing which config won, invert the flags: vanilla's `SelfSpawn` / `StorageRoot` defaults are true / true.
- Proof: `docs/bugs/reforger/RFG-006.md`, `docs/features/logistics/resources/implementation.md` (D15), `logistics/storage/context.md`.

### `ObserversSystem.InsertObserverSP` with a null entity freezes the client
- Main thread hangs, the log goes silent, and harness timeouts never fire. No vanilla caller passes null to the SP variant.
- Fix: refuse a null entity before the call (`OVT_VirtualizationManagerComponent` does).
- Proof: `docs/features/virtualization/core/api.md`, `context.md`.

### `out` is a reserved identifier too (extends "`owned` is a reserved word")
- A local named `out` breaks the same way as `owned`.
- Proof: `docs/features/virtualization/core/context.md` (near line 377).

### Parameter names are part of an override's signature
- EnforceScript enforces override argument names. 1.8 renamed `SCR_BaseRadialCommand.Execute`'s `target` to `groupEnt` and broke an override.
- A subclass constructor reaches the parent constructor by same-named parameters. Keep vanilla's names.
- Proof: `docs/reforger/1.8.0.10-changes.md`, `docs/features/occupying/deployments/context.md`.

### 1.8 AI group lifecycle traps
- Dormancy ratchet: any despawn during a refill in progress records the unspawned slots as dead for good (`SCR_AIGroup.c:2876`). Re-assert `SetDormantCounts` after a despawn.
- `SetEliminateWhenReached(true)` plus the 150 m very-near block deletes a dormant group. Stamp it only after a real wipe.
- `OnEmpty` fires on every despawn teardown, not only on a wipe. `GetAgentsCount() == 0` does not mean dead.
- `ExpandOneMember` always fills slot == agentsBefore, so tail roles die first.
- `SetLifecyclePolicy` ignores a non-positive distance and silently uses vanilla 600 / 800. Map a 0 override to the `Manual` policy.
- `m_bSpawnImmediately` queues a full spawn at entity init and re-checks observer presence only, so it ignores the Manual policy. The modded `SCR_AIGroup` guard (`ArmOVTManualSpawn`) refuses it.
- Observers are not only players: the deploy-point preload observer (`SCR_SpawnRequestComponent.c:541`), cameras, and the optics far-observer all count.
- Proof: `docs/features/virtualization/core/context.md`, `api.md`, `virtualization/movement/context.md`.

### `SCR_AIGroup.m_bDeleteWhenEmpty` defaults to 1
- The engine deletes an empty group entity about 1 ms after its last member dies, before any prune hook runs.
- Fix: `SetDeleteWhenEmpty(false)` at spawn for any group that a registry must see die.
- Proof: `docs/features/virtualization/civilians/context.md`.

### 1.8 has no vehicle-side compartment-entry invoker
- "Somebody got into this vehicle" cannot be a subscription on the vehicle. Poll on a tick or hook the character side.
- Proof: `docs/features/virtualization/civilians/context.md`.

### Timed waypoints: set radius and hold before `AddWaypoint`
- `AIWaypoint_Wait.et` `{531EC45063C1F57B}` already authors `m_TimedWaypointParameters`, so `SetHoldingTime` works.
- `AIWaypoint_SearchAndDestroy.et` lays a navmesh grid over its completion radius and completes after `SetHoldingTime()`. It is a usable "search this building for N seconds" primitive. The grid is built once, so set the radius and hold before the waypoint is added.
- Vanilla search posture (crouch, run, weapon raised) comes from `AssignInvestigationPositions` sending `dangerous = true` and from `MoveAndInvestigate.bt` hard-coding stance and speed. No flag changes it.
- Proof: `docs/features/occupying/deployments/context.md` (2026-08-21 entries).

### Hand-authored behaviour trees register
- The `.bt.meta` resource class is `BehaviorTreeResourceClass`. A hand-minted GUID resolves (proven by `Resource.Load` in an Init case).
- Goal messages are indexed by an engine enum and their reactions are registered per prefab on vanilla `Group_Base.et`. Add a waypoint-tree node that calls `AddAction` in place of a new goal message.
- Open each text-authored `.bt` in the BT editor once and save it again.
- Proof: `docs/features/occupying/deployments/context.md`, `Scripts/Game/AI/Behavior/OVT_HouseSearchAI.c`.

### Init-tier autotest worlds never run `PostGameStart()`
- `RequiresStartedCampaign()` is false there, so no manager tick is installed.
- A case that asserts tick behaviour must call the manager's idempotent `PostGameStart()` in Arrange. Without it a "never moves" case passes for the wrong reason and a "moves" case goes red.
- A fixture that registers groups or deployments must use null / DEFEND plans and mark deployments `SetSpawnedUnitsEliminated(true)`, or the autotest camera materialises them.
- Proof: `docs/features/virtualization/movement/context.md`, `virtualization/integration/context.md`.

### Autotest verdicts that are not real failures
- Exit 2 with a full success list: the client hung at engine shutdown (no log line after `Audio -> Stop`). Run it again.
- Exit 2 "addon absent from the Loaded addons block" while a Workbench is open: contention on `resourceDatabase.rdb`. Retry.
- `Setup_Checkpoint` "Timed out after 500ms" as an error element with about 3 s case time and no assertion text: I/O jitter on the NTFS mount.
- The alphabetically first case of a suite can report a bogus `timeout` with `Output: <none>` at suite start. Any other timeout is real.
- A burst of `Virtualization_*` / `VirtualMovement_*` reds after several suites in a row is a load artefact. Run the Init suite on its own.
- The Init suite's junit attaches `<failure>` elements one case out of step with the `name` attributes. Trust the `run-tests.sh` stdout name.
- Never run suites while an agent writes `Configs/` or `Language/`: the client froze mid scenario change (300 s, no verdict).
- Persistence-suite cases run alphabetically and `..._Capability_SaveGameProducesASave` asserts that no save exists yet. A case that takes a real save must sort after "Capability".
- `compile-check.sh` compiles script only. `.conf` and prefab faults need an Init case that spawns the prefab.
- Proof: `docs/features/core/options/context.md`, `logistics/ui/context.md`, `logistics/storage/context.md`, `virtualization/movement/context.md`, `occupying/objectives/context.md`, `virtualization/civilians/context.md`, `virtualization/base-defense-migration/context.md`.

### The reference extraction has zero `.meta` files
- `/mnt/n/Projects/Arma 4/ArmaReforger` holds 0 of about 17 466 `.meta` files. "Find the `.et.meta` with this GUID" fails for every asset.
- Before you call a GUID dangling, grep Overthrow's own tree too: the asset can be an Overthrow file or a same-GUID delta.
- Vanilla GUIDs are still recoverable: grep the reference tree for `{GUID}path` cross-references. Compare overrides by mirrored path, not by GUID.
- Proof: `docs/features/resistance/field-repair/context.md` (near line 266), `core/damage/implementation.md`.

### `EStoragePurpose`: `PURPOSE_DEPOSIT` is not an "unequipped" partition
- Ordinals and flag bits diverge from GADGET_PROXY onward. The character loadout storage is purpose `0x9` (DEPOSIT | LOADOUT_PROXY), so `GetItems(PURPOSE_DEPOSIT)` returns worn clothing.
- Fix: classify per item by slot / storage class (`OVT_SellableItemScanner.IsEquipped`).
- Proof: `docs/bugs/BUG-083.md`, `docs/features/economy/shop-ux/context.md`.

### `TryDeleteItem` on a container cascades into its contents
- A bulk-delete loop deletes a full backpack and credits one line.
- Fix: queue contents ahead of their container and skip a container that still holds something.
- Also: there are exactly seven `Loadout*Area` classes. `LoadoutArmoredVestSlotArea` and `LoadoutHandwearArea` are not vanilla classes (the real one is `LoadoutHandwearSlotArea`); a `ClassName()` string compare against them never matches.
- Proof: `docs/bugs/BUG-083.md`, `docs/features/logistics/storage/context.md`.

### `SCR_InputButtonComponent` registers a global action listener
- `OnInput()` does not gate on the button being focused. A footer button bound to `MenuSelect` fires together with a focused row that also handles it.
- Fix: subscribe to the inherited `m_OnClicked`. It fires only for a real click on that button, or for MenuSelect while that button is focused.
- A dedicated named action is already routed to `m_OnActivated`. A second context-side listener double-fires.
- Proof: `docs/features/logistics/storage/tasks.md` (near line 242), `logistics/ui/context.md`.

### Stock WLib widgets with dead or placeholder settings
- `WLib_SpinBox.layout` ships `m_sLabel "SpinBox"` and `m_bUseLabel` defaults true. Call `SetLabel()` in script; do not re-declare the component in the `.layout`.
- `SCR_SliderComponent.SetShownValueMultiplier` does nothing on stock `WLib_Slider.layout` (`m_bRoundValue` 0, no setter). Use a same-GUID layout delta with rounding on (`OptionsSlider.layout`).
- Proof: `docs/features/logistics/storage/tasks.md`, `docs/features/core/options/implementation.md`.

### Menu modality and focus islands
- A Flags 4 / Priority 50 menu context never blocks the character tier. Real modality is `SetDisableViewControls` / `SetDisableWeaponControls` / `SetDisableMovementControls` on the character controller (vanilla recipe: `SCR_PlayerController.SetDisableControls`).
- A focusable widget on `EHudLayers.ALWAYS_TOP` becomes a gamepad focus island over menus. Set `WidgetFlags.NOFOCUS` on HUD prompts that are action-driven or mouse-driven.
- Proof: `docs/bugs/BUG-156.md`, `docs/bugs/BUG-159.md`, `docs/features/new-player-experience/tutorial-system/context.md`.

### A conf merge can drop ActionContexts and keep their Actions
- A merge of `Configs/System/chimeraInputCommon.conf` lost two contexts while all their actions survived. The conflict checker stayed green and `ActivateContext("missing")` is a silent no-op.
- Guard: compare `grep -c "ActionContext Overthrow"` before and after any merge of that file.
- Proof: `docs/features/new-player-experience/tutorial-system/context.md`, `docs/bugs/BUG-159.md`.

### On a listen host the server path runs inline
- A refusal drawn synchronously is overwritten by the caller's own "accepted" refresh (`OVT_TransferContext.Accept()` -> `Clear()` -> `Refresh()`). Defer the draw one call-queue pass.
- Show an optimistic hint before the request call, or it overwrites the refusal.
- A refusal of a request made from a user action with no screen open needs its own route (`SCR_HintManagerComponent`), because screen subscribers return early when inactive.
- Proof: `docs/features/logistics/storage/context.md` (near line 749), `tasks.md`.

### Single player reports no admin role
- `GetPlayerRoles` is empty in single player. Admin-only features need a host fallback; a dedicated server needs the real admin role.
- Proof: `docs/features/core/options/implementation.md`.

### Support station and fuel API traps
- `SCR_SupportStationManagerComponent.GetArrayOfSupportStationType` returns its internal array (a miss inserts an empty bucket). Copy it (`OVT_GetSupportStationsOfType`).
- `OnFuelAddedToVehicleServer` gets `node == null` on the backup-flow path and vanilla returns early. Charge before `super`.
- A non-empty `GetActionStringParam` on a refuel action suppresses the fill-% readout. Append after `super.GetActionNameScript`.
- `SCR_SupportStationAreaMeshComponent.GetRadius()` returns the station's live range, not `m_fRadius`. The ring is visible in Game Master only.
- `FuelTank_02_Pump_*` variants embed a full paid vanilla pump child (50 000 L). Do not use them for a free fuel source.
- Truck cargo tanks are slotted children with no `RplComponent`. Address them as root `RplId` + fuel tank id.
- Proof: `docs/features/economy/fuel/context.md`, `docs/features/resistance/field-repair/context.md`, `tasks.md`.

### An unbalanced brace in the `.st` master is data loss
- Workbench's next save repairs the brace and silently deletes the keys it parsed as nested inside the broken entry (it removed `OVT-StartUprising` and `OVT-SupportTooLow`).
- Insert new entries alphabetically, not at end of file, and check brace balance after any scripted edit.
- Proof: `docs/features/economy/fuel/context.md`.

### UUID conversion traps
- The backend can transiently answer an identity lookup with the NULL UUID (`00000000-...`). It is non-empty, so it passes every `IsEmpty()` guard. Test with `IsNull()`.
- `UUID u = "DEV_1"` does not parse and answers `IsNull()` true. A null-UUID guard must exempt synthesised dev ids (`OVT_Global.DEV_UID_PREFIX`).
- Proof: `docs/bugs/BUG-187.md`, `docs/features/dev-ops/mp-testing/findings.md`, `OVT_PlayerManagerComponent.c` (near line 740).

### Batched money paths need a quantity bound
- A cart bounded by line count only: 16 lines at `int.MAX` overflow the money total negative. A negative total passes `PlayerHasMoney()`, and `TakePlayerMoney()` then pays the player.
- Fix: a per-line quantity cap (`MAX_LINE_QUANTITY`) and `< 0` tripwires on every running total. Gate value-moving operations server-side in the request component, never in the screen.
- Proof: `docs/features/logistics/resources/context.md` (near line 127), `logistics/storage/context.md`.

### Vehicle collision resolves per geometry, not per body
- `GetInteractionLayer()` answers for the body, but collision resolves per geometry. Zeroing and restoring one aggregate mask stamps chassis and wheels alike, and the released vehicle cannot drive.
- Fix: `ChangeSimulationState(SimulationState.NONE)` and restore the saved state.
- Proof: BUG-189 fix (`OVT_PersistenceReservation`). Note that `docs/` does not name `GetInteractionLayer`; the only written record was the session note.

### `tools/check-shop-coverage.py` summary misses a single-shop regression
- "Reachable" means reachable by any shop. Removing one of two rules leaves the summary counts identical.
- Use `--mode all` and read the per-item shop column.
- Proof: `docs/features/resistance/field-repair/context.md`.

### WSL loses Windows interop after a crash-reboot
- Symptom: every Windows `.exe` dies with `Exec format error` (the binfmt `WSLInterop` entry is gone).
- Fix: `sudo sh -c 'echo ":WSLInterop:M::MZ::/init:PF" > /proc/sys/fs/binfmt_misc/register'`. Do not run `wsl.exe --shutdown`; it kills the session.
- Proof: session note only (integration build, 2026-08-17). The repo did not record the command.
