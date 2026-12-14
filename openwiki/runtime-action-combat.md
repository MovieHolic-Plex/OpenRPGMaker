> 저장소 전환 안내(2026-09-21): 아래 옛 원격 DB·설정·명령은 과거 기록이다. 현재 저장·이관 지침은 [프로젝트 저장 전환](storage-retirement.md)과 AGENTS를 따른다.

# Runtime Action Combat

> **2D 타일 액션 전투 지원 (2026-09-07).** 기존 액션 런타임을 신규 저작에도 사용한다. `action-rpg` 장르는 시스템 설정을 켜며, 개별 맵의 옵트인은 계속 명시적으로 지정한다. RM식(`rm2k3`)과 포켓몬식(`gen1`)은 턴제 전투 모델이고, 액션 전투는 별도의 이중 옵트인 패키지다. 스폰 수·대기·턴제 씬 테스트는 액션 검증이 아니다. 브라우저 AI의 완료 판정은 현재 프로젝트에 귀속된 실제 플레이어 전투 증거를 요구한다.

The action HUD displays the lead actor's effective equipped weapon and the
canonical attack/moving-dodge bindings. The farming hand chip is hidden on
action maps without farmable areas; mixed maps keep an explicitly labelled
farming chip. Menus and dialogue retain their existing HUD suppression.

This page is the authority for the real-time action-combat package in OPRN Studio. It documents the activation contract, pure rule modules under `src/battle/action/`, the scene integration layer, player and enemy capabilities, schema definitions, authoring boundaries, and verification targets.

## Activation contract

Action combat is strictly opt-in and dual-gated:

```ts
// src/project/actionCombat.ts
export function isActionCombatMap(project: Project, map: GameMap | undefined | null): boolean {
  return project.system.actionCombat?.enabled === true && map?.actionCombat === true;
}
```

Both conditions must hold:
1. `project.system.actionCombat.enabled === true`
2. `map.actionCombat === true`

If either condition is falsy, field-spawn contact routes to standard turn-based battles via `runFieldSpawnEventBattle` in `src/player/playSceneFieldSpawns.ts`. When both are true, contact enters real-time action combat in `src/player/playSceneActionCombat.ts`, and random encounters on that map are suppressed (`test/battleActionSuite.test.ts`).

The shipped action map is:
- `map_mine_1f` in the farming demo project (`createFarmingDemoProject` in `src/project/defaults/defaultProject.ts`), spawning `troop_bat_swarm` and `troop_golem_guard`.

## Architecture and pure rule modules

Action-combat rules live in pure TypeScript modules under `src/battle/action/`. These modules do not import Phaser, DOM elements, or scene state. They take plain data inputs and return immutable outcomes.

```
src/battle/action/
├── attackWindow.ts      # Player attack input buffering during weapon cooldown
├── combatMath.ts        # Swing damage and contact damage calculation
├── contact.ts           # Conditional contact damage rules
├── dodge.ts             # Stamina-costed dodge with invulnerability frames (i-frames)
├── guard.ts             # Hold-guard damage reduction and stamina drain
├── hitbox.ts            # Discrete swing arc cells and sub-tile point overlap
├── hitstop.ts           # Micro hitstop freeze calculation
├── kiting.ts            # Ranged enemy distance bands (retreat / hold / advance)
├── knockback.ts         # Real 1-tile grid knockback with collision and resist checks
├── simulate.ts          # Headless balance simulator consuming the pure rule modules
├── skillSlots.ts        # Action skill slot filtering, capping, and cycling
└── stagger.ts           # Enemy hit stagger and windup/dash cancellation
```

### Phase 1–2 weapon combo, parry & hybrid weapon pivot (2026-12-08)

- **`src/battle/action/weaponArchetypes.ts`**:
  Resolves five weapon archetypes (`sword | spear | dagger | heavy | ranged`) from explicit `ActionWeaponProfile.archetype` or weapon ID/name, drives multi-hit combo chains (`advanceComboSwing`, `COMBO_GRACE_AFTER_COOLDOWN_MS = 520`), spear 2-tile narrow thrust hitbox + tip sweet-spot (`1.25x`), dagger rear backstab (`1.4x`), heavy/finisher wall-slam bonus (`+35%`), and ranged bow/wand basic bolts.
- **`src/battle/action/parry.ts`**:
  Evaluates `PARRY_WINDOW_MS = 145` Just Guard (0 damage, +18 stamina, attacker `PARRY_GROGGY_MS = 1150` groggy with `1.35x` incoming vulnerability, and `1.4x` enemy projectile reflection) and `PERFECT_DODGE_WINDOW_MS = 125` Perfect Dodge (+15 stamina refund + `COUNTER_EMPOWER_MS = 2200` `1.35x` counter strike while still emitting `"dodge-rejection"` for QA proof).
- **`src/player/actionWeaponRig.ts`** (Hybrid Option #2):
  `Actor1(0~7)` keeps its built-in 4-direction `ActorPoses17~40` combat sheets (with combo reverse-frame playback), while all non-Actor1 characters (`FantasyPeople1~25` and custom charsets) render the equipped `32×32` weapon/shield icon (`EquipmentRecord.imageResourceId` / `iconResourceId`) with auto-detected diagonal hilt pivot and 4-direction Z-order switching (`depth - 0.5` behind the back when facing `up`, `depth + 0.5` in front otherwise). Dodge rolls use an edge-armed latch (`isDodgeArmed` / `consumeDodgeArm`) with `1.55x` burst step speed and 3 ghost afterimages so holding `Shift` to sprint no longer drains stamina continuously.
- **`src/battle/action/bossPhase.ts` & Direct Event Enemies (`EventPage.actionEnemy`)**:
  Map event pages may bind `actionEnemy: { enemyId, boss?, factionId?, onDefeatSwitchId?, onDefeatSelfSwitch? }` directly without `Enemy → Troop → FieldSpawn` indirection. Boss profiles (`boss`, `bossTitle`, `maxPoise`, `phaseThresholds`) maintain super-armor poise until depleted (`BOSS_BREAK_DURATION_MS = 3400`, `1.6x` break vulnerability), step up attack tempo across phase thresholds, render on the top-center `ActionHud` boss bar (`[data-testid="action-boss-hud"]`), and flip `GameMap.actionArena.onClearSwitchId` when all hostiles on the map are defeated.
- **`src/player/actionVfx.ts` & `src/project/defaults/actionCombatDemoProject.ts`**:
  Renders directional diamond pixel bolts with fading wake trails, hit spark bursts, and parry/phase/break shockwave rings. Canvas right-click (`eventLayerContextMenu.ts`) and `make_action_enemy.eventPlacement` place direct action enemies and multi-phase bosses in one step; `createActionCombatDemoProject` / `createActionCombatShowcaseProject` build the canonical ruin & boss-arena demo project.

### Rule module responsibilities

- **`attackWindow.ts`**:
  Manages the player attack buffer. When the player presses attack during swing cooldown, `bufferAttackPress` stores the request with a bounded lifetime (`ATTACK_BUFFER_LIFETIME_MS = 250`). When cooldown reaches zero, `tickAttackBuffer` fires exactly one swing and clears the buffer. Old presses beyond the lifetime window expire without firing.
- **`combatMath.ts`**:
  Calculates swing and contact damage.
  - `computeSwingDamage`: `Math.max(1, Math.round(attackerAttack + bonus - defenderDefense / 2)) * (0.9 + rand() * 0.2)`
  - `computeContactDamage`: `Math.max(1, Math.round(rawContactDamage - defenderDefense / 4))`
- **`contact.ts`**:
  Gates contact damage so standing still does not harm the player. `enemyIsClosing` requires the enemy to be actively moving or in `dash` mode. Enemies in `windup` or `recover` do not deal contact damage. `contactTouches` checks Chebyshev adjacency (distance <= 1).
- **`dodge.ts`**:
  Evaluates dodge attempts. Consumes stamina (`dodgeStaminaCost`, default 25) and grants an invulnerability window (`dodgeIframesMs`, default 300ms). While an active dodge window runs, subsequent presses do not double-spend stamina.
- **`guard.ts`**:
  Evaluates hold-guard. While the guard key is held and stamina remains, incoming damage is multiplied by `1 - reductionPercent / 100` (`clampGuardReductionPercent` enforces a hard cap at `GUARD_MAX_DAMAGE_REDUCTION_PERCENT = 90`). Stamina drains at `drainPerSec` (default 20/s). Dodge and guard are mutually exclusive.
- **`hitbox.ts`**:
  Generates facing swing arc cells with `swingArcCells(facing, originX, originY, range)`. Checks intersection via `cellInArc` and sub-tile interpolating entity overlap via `swingArcOverlapsPoint(facing, originX, originY, range, targetX, targetY)` with a 0.5-tile box tolerance.
- **`hitstop.ts`**:
  Provides `consumeHitstop(remainingMs, deltaMs)`. Yields `skipUpdate: true` to pause combat frame progression for impact punch without locking global engine loops.
- **`kiting.ts`**:
  Calculates spacing intent for projectile enemies. `kiteBandForAttack` sets a minimum range of 2 and preferred range based on attack range. `resolveKiteIntent` returns `retreat` when closer than minimum, `advance` when farther than preferred, and `hold` when inside the sweet spot.
- **`knockback.ts`**:
  Resolves true 1-tile map displacement. If `roll >= knockbackResist`, displacement picks the dominant axis away from the player. It checks bounds (`inBounds`), terrain passability (`isPassable`), and entity occupancy (`isOccupied`). Blocked paths return specific reasons (`resisted`, `out-of-bounds`, `blocked`, `occupied`).
- **`stagger.ts`**:
  Transitions an enemy to `stagger` mode upon receiving a hit. Cancels active `windup` (clearing telegraphs) and `dash`. While staggered, `canActInMode` returns false, preventing attacks and movement. When stagger timer expires, `tickStagger` returns mode to `combat` and arms a cooldown to avoid instant counter-attacks.
- **`skillSlots.ts`**:
  Extracts up to `ACTION_SKILL_SLOT_MAX = 3` action-enabled skills from learned skills, removes duplicates, and supports cycling via `cycleActionSkillSlot`.
- **`simulate.ts`**:
  Headless balance simulator running 50ms discrete steps. Directly exercises `combatMath`, `dodge`, `guard`, and `stagger` to evaluate balance without spinning up Phaser.

## Scene integration layer

`src/player/playSceneActionCombat.ts` is the glue between PlayScene and the rule modules.

Responsibilities:
- **Initialization & teardown**: `initializeActionCombatForScene` configures `ActionCombatSceneState`, switches input mode via `scene.input_.setAttackMode(true)`, syncs field enemies from `scene.fieldSpawnState`, mounts the HUD, and builds skill slots.
- **Per-frame tick**: `updateActionCombat(deltaMs)` is called from `updatePlayScene`. It consumes hitstop, ticks stamina regeneration (`ACTION_STAMINA_REGEN_PER_SEC = 25`), ticks player iframes, advances enemy state machines, updates projectiles, checks swing overlap, and updates HUD representations.
- **Player actions**:
  - `Space`: Weapon swing. Uses attack buffer if on cooldown. Consumes swing stamina (`ACTION_SWING_STAMINA_COST = 10`), triggers swing arc visual, plays swing audio (`easyrpg-sound-attack1`), checks `swingArcOverlapsPoint` on living enemies.
  - `Shift` (Dash key): Dodge roll with i-frames and stamina cost.
  - `C`: Hold-guard, reducing damage and draining stamina.
  - `Q`: Casts active action skill. Verifies MP cost and item ammunition cost (`ActionSkillProfile.itemCost`), firing player projectiles.
  - `Tab` / `E`: Cycles active action skill slot.
- **Impact & death beat**:
  On enemy defeat, `DEATH_BEAT_MS = 220` triggers a white flash and alpha fade. Once expired, gold, drop item roll, and party EXP (`applyActorLevelUp`) are awarded, and `recordFieldSpawnKill` updates persistence (`session.killedFieldSpawns`).
- **Single player damage gate**: All incoming enemy damage (melee strike, dash hit, projectile, closing contact) flows through `damagePlayer`, ensuring unified evaluation of dodge i-frames, hitstop (`HITSTOP_PLAYER_HURT_MS = 110`), guard reduction, camera shake, red flash, and party death transition.

## Schema definitions and clamps

Action-combat data is authored in database records and normalized via `src/project/actionCombat.ts`:

### `SystemActionCombat` (`project.system.actionCombat`)
- `enabled`: boolean toggle.
- `playerIframesMs`: clamped 0..10000 (default 800).
- `swingCooldownMs`: clamped 50..5000 (default 350).
- `swingDamageBonus`: clamped 0..9999 (default 0).
- `fourWayMovement`: boolean (disables diagonal movement on action maps).
- `dodgeStaminaCost`: clamped 0..100 (default 25).
- `dodgeIframesMs`: clamped 0..3000 (default 300).
- `guardDamageReductionPercent`: clamped 0..90 (default 50).
- `guardStaminaDrainPerSec`: clamped 0..100 (default 20).
- `hud`: `ActionCombatHudConfig` (`hearts?: boolean`, `stamina?: boolean`, `enemyHpBars?: "always" | "damaged" | "never"`).

### `EnemyActionProfile` (`EnemyRecord.actionProfile`)
- `contactDamage`: clamped 0..9999.
- `moveIntervalMs`: clamped 50..10000 (default 500).
- `aggroRange`: clamped 1..30 (default 5).
- `knockbackResist`: clamped 0..1 (default 0).
- `attack`: `EnemyActionAttack`:
  - `kind`: `"melee" | "projectile" | "dash"`.
  - `windupMs`: clamped 100..5000 (default 500).
  - `recoverMs`: clamped 0..5000 (default 500).
  - `damage`: clamped 1..9999.
  - `range`: clamped 1..20.
  - `cooldownMs`: clamped 0..30000 (default 1200).
  - `projectileSpeedTilesPerSec`: clamped 1..30 (default 6).

### `ActionWeaponProfile` (`EquipmentRecord.actionWeapon`)
- `swingRange`: clamped 1..5 (default 1).
- `swingCooldownMs`: clamped 50..5000 (default 350).
- `swingDamageBonus`: clamped 0..9999 (default 0).

### `ActionSkillProfile` (`SkillRecord.actionSkill`)
- `kind`: `"projectile"`.
- `damage`: clamped 1..9999.
- `range`: clamped 1..20 (default 8).
- `speedTilesPerSec`: clamped 1..30 (default 6).
- `itemCost`: optional `{ itemId: string, amount: number (1..99) }`.

## HUD presentation

Action HUD is split between DOM and Phaser:
- **DOM overlay (`src/player/actionHud.ts`)**: Mounted on `.play-stage` (`data-testid="action-hud"`). Renders player HP hearts or bar, stamina gauge, guard indicator, and active skill slot chips.
- **Phaser graphics**: Enemy overhead HP bars above sprites, controlled by `config.enemyHpBars` (`always`, `damaged`, or `never`). Renders windup telegraph boxes (red fill for melee arc, line for dash, path for projectile). The telegraph cells are painted once at windup start and the graphics alpha rises with windup progress (`telegraphAlpha`, `src/battle/action/areaPattern.ts`), so "about to land" reads without a number. A melee attack may set `shape` (`arc` default, `circle` = every cell within `range` including diagonals, `ring` = only the outer layer at `range`, `cross` = four straight lines; distance is Chebyshev, the same metric as the attack-start gate); `enemyMeleeCells` is the single source for both the drawn telegraph and the strike hit test, so what is painted is what hits. Idea after OpenWorld (MIT, "The OpenWorld authors"); implemented from scratch on this repo's footprint model.

**Attack kit (`EnemyActionProfile.extraAttacks`, up to 3 beside `attack`)**: `pickEnemyAttack` (`src/battle/action/enemyKit.ts`) walks the kit from the attack after the last used one and takes the first whose range rule passes (same rules as a lone attack) and whose optional `hpBelowPercent` allows it, so one monster can mix a lunge, a bolt and a bite or gain a new pattern at half health. No random numbers: the same situation always picks the same attack. A profile with only `attack` behaves exactly as before. The cooldown of the attack just used gates the next pick; the keep-distance band of a ranged enemy is fixed by the kit's first (base) attack; the headless `simulate.ts` mirror still reads only `attack` (kits are not simulated there).

## Design decision: Tile-grid movement vs pixel movement

OPRN Studio action combat intentionally preserves tile-grid movement rather than adopting free pixel-physics movement.

Key reasons:
1. **RPG Maker engine compatibility**: Map triggers, passability checks (`isPassable`), directional facing, autotiles, and event layers operate on discrete tile grids.
2. **Unified entity collision**: Autonomous NPC movers and enemy chase logic share existing grid-based pathfinding without requiring a separate physics engine.
3. **Seamless mode coexistence**: A project can have standard RPG exploration maps alongside action-combat maps without divergent collision geometries.
4. **Predictable tactical spacing**: Weapon swing arcs, telegraph zones, dodge distances, and knockback steps are clear and readable on 16x16 / 32x32 grids.

## Factions and NPC-vs-NPC combat

Action combat is no longer player-centric. Combatants carry a faction, and each enemy's target is resolved from the roster instead of being hardcoded to the player.

### Data flow

`project.factions` (see `openwiki/runtime-project-schema.md`) is resolved once per scene into `ActionCombatSceneState.factions` via `resolveFactionTable`. Each `ActionEnemyState` gets a `factionId` at sync time with precedence spawn definition > enemy record > reserved `enemy`. The party is the reserved `player` faction under the sentinel combatant id `PLAYER_COMBATANT_ID` (`"__player__"`).

### Runtime stance overlay and its save rule

Authored stance is read-only at runtime. Live changes ride the sparse overlay `PlaySession.factionStanceOverrides`, owned by `src/project/factionRuntime.ts`: keys are `JSON.stringify([from, to])` pairs (a separator inside an id cannot collide, and the save stays human-readable), values are continuous and clamped to `-2..2` so a 0.25 reputation step is not rounded away, and `effectiveFactionStance` reads the overlay over the resolved table while still taking `Math.min` of both directions. `setEffectiveFactionStance` / `adjustEffectiveFactionStance` back the `changeFactionStance` event command (`=` sets, `+=` / `-=` accumulate through the current effective value); `applyPlayerKillReputation` cools the defeated faction plus its friends toward the player and warms its enemies by the same weight when `factions.playerKillReputation` is authored. The scene shares one overlay object (`playSceneActionCombat.ts` assigns `scene.session.factionStanceOverrides ??= {}`), so a mid-fight change re-targets existing NPCs on the next retarget tick.

Persistence is split by what each boundary knows. `createSaveSnapshot` writes the overlay only when it is non-empty, so old saves and projects without factions stay byte-identical. The shared slot/autosave wire parser (`parseSessionRecord`) calls `parseFactionStanceOverrides` **without** a table because it has no `Project` yet, so it validates key/value shape only — the same reason calendar normalization waits for `applySaveSnapshot`. `applySaveSnapshot(project, snapshot)` then passes `resolveFactionTable(project.factions)`, and any key naming a faction that no longer exists is dropped: otherwise stale pairs accumulate through every later save, and every lookup would alias them into the reserved `enemy` slot through the unknown-id fallback, quietly shifting the player's standing with real enemies. reusing a deleted faction's id inherits its overlay on purpose. Id is identity for session state, exactly as it already is for `killedFieldSpawns` and `switches`; if you want a clean slate, use a new id. Contract: `test/battleActionSuite.test.ts`.

### Pure rule module

`src/battle/action/factionTargeting.ts`:
- `resolveHostileTarget({ self, candidates, table, aggroRange, forcedTargetId })` returns the nearest combatant the actor will attack on sight, or `null`. Distance is Chebyshev and ties break by **lowest id**, so the result never depends on candidate array order (that is, on `Map` insertion order or spawn history). A live `forcedTargetId` wins over both stance and range.
- `resolveNpcDamage({ hp, damage, protectedFromNpcs })` applies NPC-inflicted damage; a protected faction floors at 1 HP instead of dying.

Stance and aggression resolution live in `src/project/factions.ts`: `factionStance` symmetrizes with `Math.min`, `willAttackOnSight` gates the four aggression levels, and `isHittableByFaction` exempts friend/ally from stray projectiles. The Database enemy relationship preview applies `willAttackOnSight` in both directions because target acquisition uses each attacker's own aggression; any pair where either side attacks on sight remains expanded, while only pairs where neither side initiates combat may be collapsed.

### Scene behaviour

- **Target acquisition** (`acquireEnemyTarget`) re-resolves every `TARGET_RETARGET_MS` (400ms) rather than every frame, and is **frozen during `windup` and `dash`** so a telegraphed attack lands where it was telegraphed. `aggroRange` comes from the mover's `sightRange`, defaulting to 8.
- **Chasing an NPC** is expressed through `AutonomousMover.chaseTarget`, which `playSceneAutonomous.ts` feeds into `nextChaseDecision` in place of the player tile. When `chaseTarget` is set, a `touch` decision does **not** fire `eventTouch` — inter-NPC contact is not an authoring trigger.
- **Damage routing**: melee arc hits, dash impacts, and projectiles all funnel through `damageActionTarget`, which dispatches to the existing `damagePlayer` gate or to `damageEnemyByNpc`.
- **Contact damage stays player-only**, and only from an enemy whose current target *is* the player. Between NPCs there are no invulnerability frames, so per-frame contact damage would melt both sides instantly; NPC-vs-NPC damage therefore flows exclusively through telegraphed attacks. A neutral enemy walking past the player deals nothing.
- **Projectiles** carry `ownerId` and `ownerFactionId` snapshotted at spawn, so attribution survives the owner dying mid-flight. A projectile hits any combatant that is not friendly to the owner faction (`stance <= 0`); same-faction members are exempt because the matrix diagonal defaults to ally.
- **Retaliation latch**: any damage sets the victim's `forcedTargetId` to the attacker for `RETALIATION_LATCH_MS` (4000ms), including damage from the player. Without it, stray projectiles and friendly fire read as a bug.
- **NPC kills grant the player nothing.** `damageEnemyByNpc` calls `resolveFieldSpawnVictory` (despawn plus respawn timer) but deliberately **not** `recordFieldSpawnKill`, so `session.killedFieldSpawns` persistence and `onKillSwitchId` stay player-only. Ambient skirmishes must not advance authored progress.
- **Readability**: the enemy HP bar frame is drawn in `stanceBarColor(stance to player)` — hostile red, neutral amber, friendly teal. It replaced the flat black backdrop and is the only cue distinguishing sides in a three-way fight.
- **Knockback remains player-sourced only** (`resolveKnockback` still takes the player tile); NPC hits stagger but do not displace.

### Bounding the simulation

There is no new budget system. Field spawns already cap concurrency with `maxAlive` (default 3) and `respawnSec` (default 10), which is the spawn budget for a faction war. Raising `maxAlive` raises target-scan cost linearly: the scan is O(combatants) per enemy and runs on the 400ms retarget tick, not per frame.

## Out of scope / deliberately unsupported

- **Pixel-physics collision**: No Box2D, Arcade Physics bodies, or non-grid velocity vectors.
- **Multi-phase boss scripts in real-time mode**: Complex boss encounters should use standard `battleProcessing` event battles.
- **Wall occlusion shadows for projectiles**: Projectiles check wall tile collision on substeps, but do not cast dynamic line-of-sight shadow geometry.

## Verification and test coverage

### Runtime-owned AI action proof (2026-09-07)

`src/editor/actionCombatRuntimeProbe.ts` exports
`runActionCombatTest(project, { mapId, signal?, timeoutMs? })`.
It copies the project and opens a separate built player (`player.html`) iframe,
with the exported store shim and explicit `qaInstrumentation` boot capability.
It never enters editor play mode, writes authored content, or treats the
turn-based `sceneTestRunner` contact simulation as action evidence.

The immutable `ActionCombatProofReceipt` and
`isVerifiedActionCombatProof(receipt, project, mapId)` live in
`src/testing/actionCombatProof.ts`. The guard requires exact in-memory issuer
ownership, the current whole-project fingerprint, matching map, and a completed
passing run. JSON copies, model-supplied objects, stale revisions, missing
outcomes, wrong-map results, cancellation and timeouts cannot verify. The receipt
includes `version`, `projectFingerprint`, `mapId`, `scenarioId`, `runId`,
`status`, `pass`, numeric `observations`, and an optional failure `reason`.
The public runner has no evidence-input argument or public receipt-minting API.
The fingerprint is canonical whole-project FNV-1a 64-bit. Two unsigned 32-bit
words preserve the exact digest without per-character BigInt overhead; an
independent BigInt oracle test covers the arithmetic.

The fixed `action-combat-v1` scenario runs in `playSceneTestHooks.ts`. It requires
live authored melee and projectile field spawns, passable staging cells and an
actor who survives the control strike. It parks background movers and relocates
live runtime actors for reproducibility; it does not replace authored combat
stats, rewards, weapons, collision rules or the real scene input dispatcher.
It subscribes before input, then pairs the same seed-731 melee strike with
stationary Shift and directional Shift. `damagePlayer` must observe actual
damage in the first case and the **dodge-specific damage rejection gate** in
the second, with the same attack identity. Positive iframe counters, walking
away, and post-hit invulnerability do not establish dodge proof.

The remaining required observations are swing hit, enemy defeat, stamina spent,
stamina recovered, enemy projectile creation and reward grant. They come from
the real combat mutation sites, not UI snapshots or guessed state deltas.
`subscribeActionCombatObservations` is QA-capability gated; normal exports
install no proof globals or observers. The scenario has a 45-second deadline;
the transport defaults to 120 seconds, including a cold development-player build,
and caps caller overrides at the same 120 seconds. An explicit shorter deadline
still cancels and cleans up the owned frame.
Outcome/post-frame listeners are removed on completion or abort, and every
transport exit removes its iframe, timer, abort/message listeners and blob URL.
Execution unavailable or incomplete returns `unverified`, never simulated success.

Focused checks:

```bash
npm test -- test/actionCombatProof.test.ts test/actionCombatRuntimeProof.test.ts test/actionCombatProbeBoot.test.ts
npm run typecheck:app
node scripts/qa/runtime/action-rpg.scenario.mjs
```

The action scenario is a direct executable because the existing visual beat
runner does not expose this async receipt transport. It starts a private
Vite server on **45973**, tests the existing authored action demo on
`map_mine_1f`, and writes
`verify-shots/runtime-qa/action-rpg/{SUMMARY.md,receipt.json,player-proof.png}`.
Read `SUMMARY.md` first. No SQLite or project-content writes are made.
The scenario uses a blank host and the real `/export-player/` deployment from
`devPlayerBundlesPlugin`, without browser request routing. The plugin builds the
player and standalone bundles on first access; `npm run build:player` is the
production player build command. Only the private probe boot resolves public
game resources against the parent editor directory: normal exported games still
resolve assets inside their own deployment directory.

### Pure rule and faction unit tests
- `test/battleActionSuite.test.ts`: Consolidated action-combat and faction suite covering attack buffering, combat math, config/map opt-in, closing contact damage, dodge i-frames, guard reduction/drain, swing hitbox & sub-tile overlap, hitstop, kiting, knockback, skill slots, stagger, MP/ammo costs, enemy/editor authoring clamps, encounter suppression, survival/kill persistence, headless simulation, AI action tools, faction stance/targeting, runtime stance overlays, and save-slot persistence.
- `test/factionNpcCombat.test.ts`: Scene-level integration on a stubbed Phaser surface (faction precedence, NPC-vs-NPC combat, no player rewards/kill persistence on NPC kills, neutral/protected factions, player-only contact damage).

### E2E browser specifications
- `test/e2e/action-combat.spec.ts`: Full real-time attack, dodge, guard, and enemy response in browser player.
- `test/e2e/action-survival.spec.ts`: Survival mechanics, stamina depletion, and persistent kills.

## Feature16 field skill profiles (2026-09-21)

`SkillRecord.actionSkill` now accepts `projectile | melee | dash | trap`. System/map
activation and the three learned-skill slots remain unchanged; `rm2k3`/`gen1`
selection is independent. `databaseActionSkillForm.ts` owns the action card UI.
Normalization remains in `project/actionCombat.ts`: damage 1..9999, range 1..20,
speed 1..30 tiles/s, cooldown 50..30000ms (runtime default 350), trap duration
100..30000ms (default 5000). Optional `fieldStatus` has `kind: poison | slow` and
100..30000ms duration. MP and optional ammunition are checked together before
spending; blocked cooldown/capacity/busy dash attempts cost nothing.

`playSceneActionSkills.ts` owns scene-local cooldown, dash route, at most 16 traps,
and enemy status timers. `battle/action/skillEffects.ts` owns pure cost eligibility,
wall ray/line tests, and bounded poison ticks. Melee uses the existing facing/body
arc with wall occlusion; dash uses the existing player movement route with
`stopOnBlocked`, normal terrain/placement/event/footprint collision and one hit per
enemy per cast. Trap placement stops at the last passable tile of its facing ray
(or the caster tile when immediately blocked); the first eligible enemy consumes
it. Friendly targets do not consume traps. Projectile endpoint hits are evaluated
before range expiry; player casts are capped at 128 live projectiles.

Damage retains faction immunity, element multipliers, stagger/knockback, kill
rewards and field-spawn death handling. Poison deals ceil(maxHP * .05) each active
second; slow scales mover time and attack progression by .5. Reapplication refreshes
rather than stacking a same-kind timer. Map reload, scene teardown and enemy removal
clean up effects; they are transient and not written into saves. Dialogue and
hitstop pause combat clocks. Existing `session.actorStateIds`, battle states, and
`applyGen1FieldPoisonStep` (one tick every four completed steps) already support
other state paths and remain separate.

Parent-owned validation: `npm test -- test/feature16World*.test.ts`;
`npm run qa:runtime -- --scenario feature16-world` boots the dedicated player;
`node scripts/capture-feature16-world-player.mjs` adds keyboard door/cast proof for
all four profiles. Derived JSON stays under `test/fixtures/feature16-world/` and is
ignored. No project-service content writes are part of these checks.


## 옆보기 중력 · 액션 동료 AI · 전술 격자 전투 (명작 공백 #13 #30 #31, 2026-09-27)

기존 엔진 안에서 도는 **최소 실행 모드**다(대형 시스템은 이후 확장).

- **옆보기(횡스크롤) 맵** `GameMap.sideView`(+ `sideViewJumpTiles` 기본 2, `sideViewFallTiles` 기본 4, `sideViewFallDamage` 기본 10). 켜면 주인공이 매 걸음 중력으로 떨어지고
  위 키는 점프, 지형 기록 `climbable` 칸(사다리·밧줄)은 위아래로 오른다. 넘은 낙하 칸마다 파티 전원 피해. `src/player/sideViewPhysics.ts`, 맵 속성 패널 토글.
- **액션 전투 동료** `system.actionCombat.allies` — 따라오는 파티 동료가 가까운 적을 스스로 때리고, V 키가 조작 캐릭터(선두)를 바꾼다. `src/player/actionAllies.ts`.
- **전술 격자 전투** 명령 `tacticsBattle {troopId, width?=8, height?=6, canLose?, victoryBranch?, defeatBranch?}` — 파티와 적 그룹을 격자 양 끝에 세우고
  이동력 안 이동 + 인접 공격을 번갈아 하다 한쪽이 전멸하면 끝난다. 결과는 `session.battleResult` 와 분기로 이어지고 canLose=false 에 지면 게임 오버.
  `src/player/tacticsBattle.ts`(규칙) · `tacticsBattleOverlay.ts`(키보드 UI) · `playSceneTactics.ts`.
- 테스트: `test/battleActionSuite.test.ts` (옆보기·동료 AI·전술 격자 전투 계약 포함). QA: `scripts/qa/runtime/mg-l8-modes.scenario.mjs`.

## 지형 높이 게임 규칙 (2026-10-03)

`map.terrainDesign.gameplay`의 선택 설정으로 시야 차단·고지 시야 증가·발사체 높이 충돌을
각각 저작한다. UI/저장/기본 호환 계약은 [terrain-design-suite.md](terrain-design-suite.md#게임-시야와-높이).
`terrainGameplay.ts`는 relief의 실제 연속 경사 들림을 읽는다. NPC 감지와 전투 타깃에는 높이 ray를
추가하고, 투사체는 발사 시 비행 높이를 스냅샷하여 중간 지형에 충돌시킨다.
`PlayScene.update`는 `terrainWater`와 `terrainVision`의 맵/위치/규칙 캐시를 동기화한다.
기존 맵은 옵션이 없으므로 투사체/시야 동작이 바뀌지 않는다.

## Soulslike hardcore ruleset (`ruleset: "soulslike"`, 2026-12-10)

`SystemActionCombat.ruleset` defaults to `"arcade"` (omitted when `"arcade"` so existing projects and `action-combat-v1` proofs remain byte-identical). Setting `ruleset: "soulslike"` (via Combat Studio, F8 live tuner, `applyActionRuleset`, or `set_action_combat`) activates the 4-pillar Soulslike combat model without disturbing arcade projects:

1. **3-Stage Attack Commitment & Stamina Physics (`src/battle/action/commitment.ts`, `dodge.ts`, `guard.ts`)**:
   - Weapons resolve `startupMs → activeMs → recoveryMs` frames (`resolveWeaponCommitmentFrames`, overridable per weapon via `ActionWeaponProfile.{startupMs,activeMs,recoveryMs}`). Player walking is locked during commitment; hits fire at `startup → active` (interruptible if struck during `startup` without heavy finisher hyper-armor), and dodge roll-cancel opens only in the final 42% of `recoveryMs`.
   - Dodge splits into `dodgeIframesMs` (`220ms`) followed by vulnerable `dodgeRecoveryMs` (`190ms`) where panic-rolling is locked and exposed to boss roll-catches (`ROLL CATCH!`). Spending stamina arms `staminaRegenDelayMs` (`850ms`, `1400ms` on exhaustion).
   - Blocking in `soulslike` evaluates shield `stability` (`resolveGuardImpact`, `ActionWeaponProfile.shieldStability` / `SystemActionCombat.guardStability`); exhausting stamina triggers **`GUARD BREAK!`** (`1200ms` helpless stun with `1.6×` incoming instability damage).
2. **Boss Combo Chains, Turn-Tracking, Lunge, Poise Decay & Sprite Tell (`bossPhase.ts`, `enemyKit.ts`, `playSceneActionCombat.ts`)**:
   - `EnemyActionAttack` supports `comboNextIndex` (immediate follow-up chain when target stays in range), `turnTrackingRatio` (default `0.55` directional tracking during early windup), `lungeTiles` (forward strike step), `delayFeint` (delayed coil to bait early rolls), and `healPunish` (prioritizes gap-closer/projectile when player drinks Estus).
   - Boss poise regenerates naturally after `6000ms` without poise hits (`SOULSLIKE_POISE_REGEN_DELAY_MS`), caps single-hit non-parry poise chunking, and allows a close-range frontal **Riposte (`치명 일격! 2.2×`)** via `consumeBossRiposte` that immediately consumes break.
   - `telegraphStyle: "spriteTell"` suppresses MMO red floor boxes and instead coils the enemy sprite backward with crimson eye cross-flare and a `105ms` pre-strike white-gold glint.
3. **Real-Time Estus Flask (`H`), No-Pause Menu, Fog Gate & Bonfire Corpse Run (`src/player/soulslikeLoop.ts`)**:
   - `H` (`isEstusFlaskKey`) drinks a finite Estus Flask (`estusMaxCharges`, default `4`) over `estusDrinkMs` (`780ms` stationary lock; interrupted on hit).
   - `noCombatPause: true` keeps autonomous movers, spawns, and `updateActionCombat` running in real time even while `[data-testid="main-menu"]` is open during active combat.
   - Boss aggro seals arena transfer exits with a shimmering **Fog Gate** (`isFogGateBlockingTransferEvent`), and `bonfireRespawn: true` replaces Title Game Over with Bonfire respawn, Estus refill, boss/enemy reset, and a glowing **Bloodstain (`혈흔`)** at the death tile holding dropped gold (lost if the player dies again before reclaiming).
4. **Combat Studio & Headless Physics Simulator (`simulate.ts`, `combatStudio*.ts`)**:
   - `simulateActionCombat` models full Soulslike commitment, roll-catch, guard break, 6s poise decay, combo chains, and Estus flasks across `"mash"` vs `"souls-disciplined"` strategies, powering the 30-trial Combat Studio simulator.

## Dual movement mode: Sub-tile (`"pixel"`) locomotion, companion ribbon tracking & 4-dir guard-strafe (2026-12-11)

While classic JRPG maps default to `"grid"` movement (`resolveMapMovementMode`, `src/project/movementMode.ts`), action-combat maps (`"pixel"` default when action combat is active, overridable per project or map via `movementMode: "grid" | "pixel"`) run continuous 60Hz sub-tile physics (`src/battle/action/subtilePhysics.ts`, `src/player/playSceneSubtile.ts`) while preserving full compatibility with integer-tile triggers, step counts, save snapshots, forced routes, ledge hops, furniture pushes, and ice slides:

- **Sub-tile collision shapes & 3D `map.relief` cliff safety (`tilesetSubCollision.ts`, `subtilePhysics.ts`)**: Resolves freestanding pillar circles, `2×2` sub-quads, diagonal slopes, `±6px` doorway corner-sliding, `map.relief` sheer-cliff rims, and forward Z-ray interaction queries (`subtileActionCandidateCells`).
- **3/4 top-down diagonal & wall-slide facing alignment (`playSceneSubtile.ts`)**: Non-guard 45° diagonal movement prioritizes horizontal side-profile (`left` / `right`) and aligns `scene.facing` to actual post-collision displacement along walls/cliffs, eliminating camera-staring sideways crab-walks.
- **4-direction locked-facing Guard-Strafe (`playSceneSubtile.ts`, `playerAutoPose.ts`, `actionWeaponRig.ts`)**: Holding Guard (`C`) locks `scene.facing` toward the threat while strafing laterally/diagonally at `0.68×` speed with 1:1 ground-distance stride stepping (`SUBTILE_STRAFE_STRIDE_TILES = 0.23`), using two-handed weapon cross-guard or separated shield-forward + hip-chambered 1H weapon poses (replacing static front-only Actor1 Slot 5 overrides).
- **Continuous companion ribbon-carrot tracking (`subtileFollowerMotion.ts`, `playSceneFollowers.ts`, `actionAllies.ts`)**: Party companions project onto the leader's collision-tested sub-tile ribbon polyline with a `0.56`-tile lookahead carrot, hero-speed feedforward + hysteresis deadband, personal-space diagonal yielding, `readSubtileFollowerWorldTile` surface-refresh preservation, and live strike-target orientation (`notifySubtileFollowerStrike`).

## 2026-12-11 오너 결정: 실시간 2D 액션 저작 표면 보류(Shelved) 및 보존 자산 아카이브

- **단일 스위치:** `electron/shared/realtimeAction.ts` (`REALTIME_ACTION_STUDIO_ENABLED = false`, `electron/shared/lifeSim.ts` 의 `LIFE_SIM_ENABLED = false` 와 동일한 저장소 패턴).
- **결정 배경 (왜 지금은 보류하는가):**
  1. **4방향 3프레임 도트 규격의 한계:** RM2000 `24×32` 4방향 걷기 시트 위에 60Hz 자유 각도 이동·방어 게걸음·무기 오버레이를 얹으면, 서브타일 물리·리본 추적을 보정해도 대각선 시선·상하체 분리 타격 모션에서 고전 2D 액션 RPG 수준의 자연스러운 자세가 나오지 않는다.
  2. **적 이동계 비대칭:** 주인공과 파티 동료는 연속 서브타일(`"pixel"`)로 움직이는 반면 맵 적 이벤트 본체는 정수 칸(`16×16`) 보간 이동기에 묶여 있어 실시간 근접 교전 간격과 회피 감각이 어긋난다.
  3. **저작 도구 미비:** 타일셋 `2×2` 서브충돌(`tilesetSubCollision.ts`)은 자동 추론만 있고 에디터 칩셋 탭에 수동 브러시가 아직 없다.
- **보류 중 사용자 표면 범위 (전투 스튜디오 = 턴제 + 심리스 전용):**
  - **`⚔ 전투 스튜디오` 유지:** 주 전투 엔진 카드는 **턴제 2종**(`측면 파티 턴제·ATB` · `몬스터 대치 포획 턴제`)과 **심리스 1종**(`현장 커맨드 합체기`) 3카드만 노출하고, 보조 모듈(`🚩 RTS 다진영 외교` · `♟ 8×6 전술 격자 SRPG`)은 그대로 유지한다(`combatStudioState.ts`, `combatStudioArchTab.ts`, `combatStudioEnemiesTab.ts`). `무기·스킬 & F8 손맛 공방` 탭과 `아케이드 vs 소울라이크` 규칙 카드·맵별 실시간 액션 일괄 스위치는 숨긴다.
  - **신규 게임·자료집·인스펙터·AI 라우팅:** 시작 화면 전투 선택기(`src/start/combatModePicker.ts`)는 `턴제(측면 파티)` vs `심리스(현장 커맨드)` 2종만 제시한다. `자료집 › 전투 화면`(`databaseBattleScreenTab.ts`), 맵 속성(`mapProps.ts`), 이벤트 쪽(`pageProps.ts`)에서는 이미 해당 프로젝트/맵/이벤트에 액션이 켜진 기존 저장본을 열었을 때만 설정을 보여 주고(전투 스튜디오 상단 `cs-action-shelved-banner` 에서 원클릭으로 턴제·심리스 전환 가능), 신규 프로젝트에는 노출하지 않는다. AI 청사진(`write_blueprint`, `conceptMake.ts`, `projectInterviewStartup.ts`)도 `"side" | "fieldCommand" | "monster"` 로만 라우팅하며 `"action"` 요청은 `"fieldCommand"` 로 폴백한다.
  - **하위 호환 및 단위 테스트 보존:** 기존 저장 프로젝트(`battleMethod: "action"`), 런타임 물리·전투 루프, 저수준 `자료집` 레코드 필드 및 AI 동사(`set_action_combat`, `make_action_enemy`) 계약은 삭제하지 않고 100% 보존한다.
- **보존된 기술 자산 목록 (삭제 금지 · 추후 재개 시 재사용):**
  - **이중 이동 모드 & 60Hz 서브타일 물리:** `src/project/movementMode.ts`, `src/project/tilesetSubCollision.ts`, `src/battle/action/subtilePhysics.ts`, `src/player/subtileState.ts`, `src/player/playSceneSubtile.ts`.
  - **연속 리본 동료 추적 & 교전 시선 정렬:** `src/player/subtileFollowerMotion.ts`, `src/player/playSceneFollowers.ts`, `src/player/actionAllies.ts`.
  - **달리기 시트 합성 & 4방향 무기/방패 리그:** `src/player/characterRunSheet.ts`, `src/player/characterLocomotion.ts`, `src/player/actionWeaponRig.ts`, `src/player/playerAutoPose.ts`.
  - **아케이드·소울라이크 전투 규칙·시뮬레이터·F8 튜너·데모:** `src/battle/action/{commitment,dodge,guard,bossPhase,enemyKit,simulate}.ts`, `src/player/soulslikeLoop.ts`, `src/player/actionCombatTunerOverlay.ts`, `src/editor/panels/combatStudio/combatStudioActionFeelTab.ts`, `src/demo/ruinsWardenActionGame.ts`.
- **재개 전 선행 조건 (`REALTIME_ACTION_STUDIO_ENABLED = true` 전환 조건):**
  1. 8방향 또는 상·하체 분리 공격/방어 전용 액션 스프라이트 파이프라인 확보.
  2. 적 이벤트의 연속 서브타일 조향(steering)·장애물 우회 추적기 통합.
  3. `자료집 › 칩셋` 내 `2×2` 서브충돌·히트박스 브러시 편집기 제공.



