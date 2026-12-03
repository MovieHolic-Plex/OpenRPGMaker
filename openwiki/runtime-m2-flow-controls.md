# Runtime M2 Flow Controls

M2 runtime commands: event processing, erase, graphic pattern, movement, checkpoint, kill, ending, scroll, camera, cutscene, lighting, weather, animation, picture, spawn/remove event, and scene test runner.

## Quest companion presence query (2026-10-01)

Modern `Data Query` (`m2-217-data-query`) adds `query:"followerPresent"` with
`target:<exact follower name>` and a registered `variableId`. It records 1 for a
live named follower, otherwise 0. Quest escorts check this after addFollower and
at arrival: capacity rejection, transfer clearing, or other removal cannot falsely
complete an escort. The missing follower path resets joining so the source NPC can
be approached again. No display text is used to identify the follower.
Evidence: `scripts/qa/quest-library.mjs` and the shipped-player `quest-library` scenario.

## Map-effect repair boundary (2026-09-06)

- `Set Event Location` and `Swap Event Location` commit `session.eventLocations` using current runtime views, preserve each event's facing, and keep spawned map ownership/template metadata consistent. Authored events remain unchanged. The internal `relocateEvents` step carries affected IDs to foreground/parallel hosts for movement cancellation and refresh; `sceneTestRunner` consumes the same handoff and keeps later chase movement in the authoritative location record.
- System BGM/SE and Parallax prefer present `resourceId` (including an explicit empty string), falling back to legacy `value` only when absent. System resource records remain strings; authored volume is retained as `system_bgm_volume` / `system_se_volume`. System BGM/SE remain partial, metadata-only commands: the public fields do not select a system-cue slot, and no new playback semantics or support promotion is implied.
- M2 weather honors explicit intensity, including zero, in both recorded weather and the emitted step. Omitted intensity preserves legacy embedded strength/defaults and raw recording; `transitionMs` still falls back to `durationMs`.
- Regression: `test/eventCommandMapRepairs.test.ts` covers direct/common calls, active-mover foreground/parallel dispatch, spawned cross-map location/swap, headless handoff/resume, resource presence, volume and weather. Real-player QA is separate from these deterministic runtime tests.

## Sound Layer audio controls (2026-09-06)

- Sound Layer emits optional `channel`, authored `volume` (0..100), and `fadeInMs` on the existing `playAudio` handoff. BGM/BGS/ambient loop independently; ME/SE are one-shots. Native commands without these fields keep their previous defaults.
- A `playAudio` volume strictly between 0 and 1 is a gain fraction (0.6 = 60%), which is how quieter door and train cues are authored. 0 and 1..100 stay percents (1 = 1%, 63 = 63%). Resume uses the same reading, so a saved fraction is not replayed at a hundredth of that gain.
- The engine keeps per-track gain (0..1) and fade envelope separate from user mixer volume. Same-resource requests update gain without restarting playback. Mixer changes affect loops and one-shots in their own group (ME uses BGM), including mute/unmute during a fade. Native one-shots remain immediate unless a fade is explicitly supplied.
- The unlock queue and real save-slot parser retain ambient and track controls. Resume restores looping channels only; explicit zero gain/fade survives. Malformed persisted volume/fade values are rejected at the save boundary.

## M2 Runtime Flow Controls


- `End Event Processing` terminates the current interpreter run, including common-event and map-event call frames.
- `Erase Event` emits a scene step that records the current event id in `session.erasedEventIds`, removes its active movement routes, and refreshes runtime surfaces.
- `setEventGraphicPattern` is a native event command / tool for runtime-only sprite frame changes. The interpreter emits a scene step; `PlayScene` stores the absolute frame in `eventGraphicPatternOverrides` and applies `sprite.setFrame(pattern)`. Overrides survive `refreshRuntimeSurfaces` / wait mid-sequence and clear on map reset. Authored event-page graphics stay unchanged so map reload/page refresh (without an override) returns to the saved graphic. **Object1 door open** uses the same character slot and walk-column 0 while changing **direction** down → right → up (`houseDoorFrameIndex` steps 0/1/2 → frames e.g. ch0: 24,12,0; ch4: 72,60,48) — not left/center/right on the down row. House door pages author `animationType: "fixedGraphic"` so action-turn/idle remapping cannot snap the door closed.
- `Wait for All Movement` waits for command-issued `moveEvent` routes and forced player routes to finish; page autonomous movement is not treated as a blocking command / tool route.
- `Stop All Movement` cancels command-issued event routes and forced player routes without mutating authored page movement.
- `checkpointSave` is the native checkpoint command / tool and is also wired to the Modern M2 `Checkpoint Save` entry. It snapshots the current runtime session through `createSaveSnapshot` into the session-only checkpoint slot.
- `killPlayer { message? }` is the instant-death trap primitive. It applies party death state and emits a `gameOver` step carrying the optional message for the overlay.
- `triggerEnding { endingId? }` resolves the project ending registry, sets `session.flags["ending:<id>"]`, optionally plays a compiled epilogue, then enters the existing ending/title-return flow.
- `Scroll Map` emits a `scrollMap` scene step. The camera stops following the player while the pan tween runs; `mode: "return"` pans back to the player and resumes follow, `mode: "lock"` leaves follow disabled at the panned position, and the default non-lock path resumes follow after the pan. `wait` controls whether the interpreter blocks for the pan.
- Modern `Camera Control` emits a `cameraControl` scene step instead of only recording `m2Runtime.camera`. It supports pan-to tile coordinates or event/player targets, follow player, follow event, fixed camera, and return-to-player follow. `durationMs` drives the camera pan tween and `wait` controls interpreter blocking. Persistent camera mode/target/offset/zoom lives on `PlaySession.camera` and is included in save snapshots.
- `cutsceneControl` is the native runtime command / tool for explicit cutscene input lock. `begin` marks session flags plus `m2Runtime.cutscene.lockPlayer`, blocking player movement/action/menu even for parallel events; `end` clears the lock. Event completion also releases the owner lock, so abandoned queues do not strand input. When `skippable` is true, play mode treats Escape twice within the skip window as a jump to the compiler-owned `cutscene_end` label, where camera/tint/picture cleanup commands run before `end`.
- `setLighting`, `addLight`, and `removeLight` are native runtime commands. `setLighting` can block on a deterministic fixed-step ambient transition, while `addLight` replaces same-id sources and `removeLight { all:true }` clears the current session source list without mutating map defaults.
- 광원 `color` 는 어둠을 걷어 낸 자리에 그 색을 옅게 얹는다(`player/lighting.ts`, 세기 = intensity × 0.4 × ambient, 2026-10-22). 예전엔 색이 무시돼 가로등이 «덜 어두운 자리»로만 보였다. 색 없는 광원은 그대로다.
- 두 칸 폭 승강기 칸(문 `interior: lit`, 폭 짝수)에 혼자 멈춰 선 인물은 칸 가운데로 반 칸 옮겨 그린다(`playSceneDoors.ts` `centreCabinOccupant`, 논리 칸은 그대로).
- `advanceTime`, `setTime`, `sleepUntilMorning`, and `advanceCropGrowth` are native runtime commands for low-level calendar/crop control. `sleepUntilMorning` fades out, runs optional `system.timeSystem.onDayEnd` immediately before the next day starts, advances farm plots for the new morning season, sets the clock to `dayStartHour`, and fades back in. `advanceCropGrowth` mutates only farm plots and leaves the clock unchanged.
- `changeFriendship { npcKey?, delta }` and `getFriendship { npcKey?, variableId }` are native runtime commands. Empty `npcKey` resolves to the current event id, so villager pages can keep stable self-key behavior while still branching through normal variable conditions after `getFriendship`.
- `giveMonster { speciesId, level, nickname? }`, `moveMonster { instanceId, to }`, and `evolveMonster { instanceId, toSpeciesId?, successBranch?, failureBranch? }` are native runtime commands for starter gifts, party/box management, and evolution. They mutate only the live session monster collection and rely on project species records for validation/display; `evolveMonster` also records `session.flags.evolveMonsterSuccess` and runs the selected success/failure branch without pausing.
- **Hide Screen / Show Screen fade.** The event list calls these a fade, and the command preview plays one, but the player used to cut to black or back in a single frame. They now fade for `HIDE_SHOW_SCREEN_FADE_MS` (300ms, the same length as that preview) and the interpreter waits out the fade before the next command. The request lives on `screen.hideFadeMs`, which `syncScreenEffects` reads once and does not save, so a loaded hidden screen stays black instead of fading in from a visible map. A surface refresh while a tint or this fade is already moving toward the same color does not restart the clock.
- `setWeather` is the native runtime weather command. It writes normalized weather to `m2Runtime.screen.weather`, emits a scene step for the Phaser weather layer, and may transition the visible intensity without blocking the interpreter.
- `showAnimation` is the native map-scene battle animation command. Its target can be `"player"`, `{eventId}`, or fixed `{x,y}` tile coordinates; `wait:true` blocks the interpreter until playback duration completes, while non-wait playback is fire-and-forget and is cleared on map/session reset.
- `Move Picture` supports `durationMs` and `waitForPicture`/`wait` in M2 fields. The interpreter applies the picture state through the existing runtime picture layer and, when requested, blocks until the tween duration completes. Omitted `scale`/`zoom`, `opacity`, and `rotation`/`angle` keep the picture already on that slot (same rule as `blendMode: keep`); a move that only sets position or rotation must not snap the still back to 100% / fully opaque / 0°. A slot that never had those fields still omits them. Native `showPicture` also carries optional transform fields and `waitForPicture` for compiler-generated picture beats.
- **Screen distortion — wave / mosaic / tilt (2026-10-02).** Modern `Screen Effect` gained four options: `wave` (per-line horizontal sine, HDMA-style), `mosaic` (hard SNES blocks), `rotate` (screen tilt, degrees) and `clearDistortion`. `value` is the strength (empty = default 4 / 8 / 8, `0` = turn only that axis off); `durationMs` is the transition. `planScreenEffect` returns `{kind:"distortion"}`, `m2ModernRuntime.applyScreenEffect` writes `runtime.screen.distortion` (+ `distortionDurationMs`); neutral state deletes the key. The model and limits live in `src/project/eventCommands/screenDistortion.ts`. Rendering is `src/player/playSceneScreenDistortion.ts`, called every frame from `PlayScene.update`: wave+mosaic are **one custom PostFXPipeline** (`OprnScreenDistort`) on the main camera — Phaser's built-in Pixelate averages corners and looks blurry, not SNES — and tilt is `camera.setRotation`. Transitions use `scene.time.now` (deterministic under QA frame control) with an ease-in-out curve. Canvas renderer: tilt only, one console warning. DOM layers (pictures, dialogue, tint overlay) are outside the canvas and are **not** distorted. Saves persist `distortion` (`SaveScreenState.distortion`) and restore it without a transition. The state survives map transfers; authors must turn it off explicitly. Cutscene DSL: `distort{effect:'wave|mosaic|rotate|clear', amount?, durationMs, wait}`; cleanup re-applies the final per-axis state so skipping a cutscene lands on the same screen. Evidence: `scripts/qa/runtime/screen-distortion.capture.mjs`.
- **Picture / camera easing (2026-10-02).** `src/project/easing.ts` owns the curve names (`linear|easeIn|easeOut|easeInOut`, omitted = linear, `normalizeEasing` drops linear so old JSON bytes stay). Pictures: native `showPicture.easing`, M2 `Move Picture` field `easing`, persisted on `PictureState.easing`; `runtimeDom.stepPictureTweens` decides completion from the **time** progress and applies the curve only to interpolation (`easedTweenProgress`). Camera: M2 `Camera Control` field `easing` → `CameraControlStep.easing` → `panCamera(..., easing)` passes the same curve's Phaser name (`phaserEaseName`: Quad / Sine) to `camera.pan`. Cutscene DSL `camera` / `picture` beats accept `easing` (`CUTSCENE_BEAT_SCHEMA`). Not covered: `scrollMap` pans stay Linear. The native Show Picture form now also carries `waitForPicture` through `commit`.
- **Tile doors open and close: `doorOpen` / `doorClose` + `map.doors` auto doors (2026-10-21).** Door art is chipset tiles, so it has no frames. `Screen Effect` options `doorOpen` / `doorClose` take `value = "x,y,w,h,slide|swing|shutter,left|right|both[,lit|dark|none][,lN,rN,tN,bN][,fit]"`: the top-left cell of the door art, its size in cells, the motion, the hinge, what shows behind it, and the frame thickness in 16-px art pixels. The model and parser are in `src/project/eventCommands/doorAnimation.ts`. `planScreenEffect` returns `{kind:"door"}`, and `m2ModernRuntime` writes `runtime.screen.doors[doorKey(mapId,x,y)]`. The renderer is `src/player/playSceneDoors.ts`, which runs every frame from `updateFieldStaging`:
  - It copies the door cells' own tile frames. Only the part inside the frame insets moves; the frame strips (floor indicator, wall) are redrawn in place, and the original art is hidden with alpha 0, because tile culling keeps resetting `visible`.
  - `slide` splits from the middle into the frame and clips at the hole. `swing` folds toward the hinge down to 15 % and darkens.
  - Behind the leaves sits an interior plate: `lit` is a warm lift-car plate with a glow, `dark` is a dark inside, `none` is a walk-through doorway whose floor stays visible.
  - Depth: the plate is at `base−0.5` and the leaves at `base+0.5`, where `base = characterDepth("same", bottom of the door art)`. An actor standing in the door's bottom row therefore disappears behind closed leaves, and an actor in front of the door draws over it. Leaves from layers 1–2 (floor-level doors) and walk-through doorways (`interior: none`) stay at floor depth so posts and leaves never slice a passer-by.
  - Saves keep `screen.doors`. Entries for other maps are dropped on transfer.
  - `map.doors: MapDoorDef[]` with `auto: true` opens when the player or a visible event is in the door columns within 2 rows (slide) or 1 row (swing) above or below. It closes 500 ms after the area is empty and plays `openSe`/`closeSe`. On the first frame of a map, a door that already has someone in it starts open without sound, so the door you just came through does not reopen behind you.
  - **Door kinds × footprint (2026-10-30).** One model covers every door in every game: kind `auto` (glass automatic slide — opens on approach, closes when empty, `chimeSe` only when the player opens it), `swing` (one leaf), `double` (`style:swing, hinge:"both"` — 2×1/2×2, two leaves fold to both posts as one object), `slide` (hand sliding / lattice / shoji), `shutter` (`style:"shutter"` — the leaf rolls up and is clipped at the lintel), `kit` (the tileset's own closed/open pair, `project/kitDoors.ts`), `none` (archways, passages, castle gate passages — no leaf). `doorKindName(def)` maps a `MapDoorDef` back to the kind. Inference lives in one place, `src/project/mapDoorKinds.ts` (`classifyDoorLabel`, `inferMapDoor`): label first (tags only when the label decides nothing — the Joseon gate tag `gate_4` used to read as a passage), storefront door = 2×2 auto, small placed door kit = its size, otherwise same-stem neighbours whose front cell is walkable (≤4) and height 2 when the cell above is blocked. **Building kits (2026-11-12):** a structure kit that declares an `entrance` part on blocked art is a building, and every cell of it carries the same label, so same-stem widening used to stretch its door over walls and windows (a 6-wide tavern got a 4-wide double door and transfer triggers on the wall cells). In such a kit only the declared entrance cells and the row above them are door pictures (`kitWallTiles`); the kit as a whole is not a placed door kit either. Kits whose entrance is a walkable step, kits that are the door itself (entrance spans the full width, or ≤2 rows with the entrance covering half the width) and a shutter drawn with one repeated tile are read as before. Kit table: `scripts/qa/assistant-v2/doorWidthKits.mts`.
    - `fit: "art"` measures the leaf rectangle (and the split line between two leaves) from the door's own pixels (`measureDoorLeaves`/`leavesFromPixels` in `playSceneDoors.ts`: dominant colour in the central band, columns/rows over 30 %, gaps ≤3 px merged), so no hand-typed `lN,rN,tN,bN` and no new art. Value string: `...,fit`.
    - Transfer doors: `playDoorOpenBeforeTransfer` first asks `mapDoorForCells` — when a `map.doors` door (authored, or inferred for old maps without one: auto/slide/shutter/double only) covers the transfer cell or its front row, that door opens with its whole art (`openMapDoorNow`, `TRANSFER_OPEN_MS` slide 380 / swing 420 / shutter 620) instead of the old procedural half-leaf swing; an automatic door that is already open does not replay. Plain single swing doors and kit pairs keep the older paths (backward compatible).
    - Authoring: `set_map_door` (`src/editor/tools/mapDoorTools.ts`) sets/fixes kind and size; `link_jp_city_interior` (width now inferred from the art — the konbini right leaf used to be a wall), `create_transfer_pair` and `link_maps` record non-swing doors automatically and widen a one-cell trigger to the door width (`widenDoorTriggers`). Default sounds `DOOR_KIND_SOUNDS` (CC0). Evidence: `scripts/qa/runtime/door-kinds.fixture.mts` + `door-kinds.clips.mjs`, before/after videos `~/claude-viz/door-kinds/`.
  - **Walking into a door (2026-10-30).** A transfer bound to a door no longer fires when the player merely steps onto the cell in front of it (user: 「문 앞에 서자마자 이동되는건 판정으로서 별로」). `project/doorEntries.ts` (`doorEntriesForMap`) gives every other-map touch transfer (`touch`/`playerTouch` page, `transfer.door !== false`) whose cell is a door (`map.doors`, else `inferMapDoor`, kind ≠ `none`) an entry: `step` = the walkable cell below the door's bottom row, `door` = the door cell, `dir` = `up`. Both authoring forms are read — the event on the door cell (new tools; blocked door cells use `priority:"same"` + `overlapForbidden` bump) and the event on the step (old pads, `onStep`). Wide doors (2×1/2×2) give an entry to every column; a column without its own event uses the door's event.
    - Trigger (`player/playSceneDoorEntry.ts`): `tryStartMove` calls `tryEnterDoor` first — standing on a step and moving toward the door runs the event. The action button facing the door does the same (`performAction`, RM convention that action also fires touch events in front). `fireTouchTriggers` skips old step pads (`isDoorstepPad`), so walking across the doorstep row never transfers. Touch/mouse tap on a door cell or an old pad walks to the step, turns to the door and injects an action edge (`handlePointerMove` → `doorEntryForTappedCell`). The virtual pad/stick is ordinary movement input. Opt out per transfer with `door:false` (then the step pad behaves as before).
    - Walk-in: after `playDoorOpenBeforeTransfer` (door opens; an auto door is already open from the approach) the interpreter calls `walkIntoDoorway` — the hero sprite walks one cell into the doorway (≈ one step, 180–320 ms, walk frames, depth from y so the leaves cover it) and only then the transfer fade starts. The logical cell does not change; if the transfer is refused the sprite returns.
    - Arrival: `transferTo` asks `doorstepArrival` — landing on a step faces away from the door (when the transfer has no direction), and an old landing one cell below a pad that leads back to the map just left is lifted onto the step. `noteDoorArrival` sets a guard: while the player stays on that step, held movement toward the door does not re-enter until the input is released once or the player leaves the cell (no ping-pong). The action button ignores the guard.
    - Authoring: `link_jp_city_interior` puts the enter events on the door cells (bump) and lands the exit on the middle step facing down; `link_maps` binds a gate to the door above it or to `doorAt` (`bindGateToDoor` in `mapDoorTools.ts`); `create_transfer_pair` already did. Evidence: `scripts/qa/runtime/door-enter.clips.mjs`, page `~/claude-viz/door-enter.html`.
  - The QA recorder (`recordUntilJs` in `scripts/lib/runtimeQaRun.mjs`) reads `scene.__doorPose` and the camera, so door motion and camera pans are captured every `frameMs`, like walking.
  - The first-love demo uses it for:
    - the lobby glass door;
    - the lift, played as a real ride (call button → ding → doors open → step in with `setThrough` → doors close → floor caption → open on arrival);
    - NPC exits, through `leave()` in `firstLove.ts`;
    - the rooftop steel door;
    - the meeting-room glass door and the konbini automatic door, both auto doors.
- **Field staging: letterbox, shake axis, particles, sprite look (2026-10-02).** Vocabulary owner: `src/project/eventCommands/cinematicStaging.ts` (letterbox %, shake directions, 8 particle presets, 5 poses, `SpriteLook`, `nextSpriteLook` keep/reset merge, `spriteLookKey` = `player` or `<mapId>/<eventId>`). Renderer: `src/player/playSceneFieldStaging.ts`, called every frame from `PlayScene.update` after `updateScreenDistortion`.
- **Field particle `paper` is a sheet simulation, not an emitter (2026-10-30).** `src/player/paperFlutter.ts` (pure: `spawnPaperSheets`/`stepPaperSheet`/`paperPose`) + `playSceneFieldStaging.playPaperFlutter`. Sheets burst from chest height, air drag kills the burst, then they sway side to side (tilting into the sway, faster at the ends of the swing) and fall slowly, flip front/back (grey-blue back face `TEX.paperBack`), land flat around the feet (`characterDepth("below")`), stay 1.6s and fade. Count = `durationMs/200` clamped 4..14. The old emitter thrown with gravity + constant spin + fade in the air read as white X-blobs exploding upward (첫사랑 출근길 부딪힘, user 「종이 떨어지는 거 이상함」).
  - Letterbox = `Screen Effect` options `letterbox` (value = bar %, empty = 12) / `clearLetterbox` → `m2Runtime.screen.letterbox` (+ `letterboxDurationMs`), saved. Two DOM bars (`runtime-letterbox-top/bottom`) on the screen overlay host at **z 28** (above pictures 26 and screen effect 27, below timer 29 / HUD 30 / dialogue 39) — canvas bars would be bent by camera rotate/wave.
  - Shake axis = `Shake Screen` field `direction` (`both|horizontal|vertical`) → `shakeScreen.direction` → `camera.shake(ms, Vector2)` with the other axis 0.
  - Particles = new modern command **m2-224 Particle Effect** (`preset`, `target player|this-event|event|tile`, `eventId`, `x`, `y`, `durationMs`, `sizePercent` 25~400 기본 100, `wait`) → step `particleEffect` (non-blocking unless `wait`; parallel events fire-and-forget). Phaser emitter with five canvas textures built once per scene through **`addCanvas` on a pre-drawn canvas** (createCanvas+refresh renders nothing here — characterShadow.ts). **Following emitters must be created at (0,0)**: `startFollow` emits in world coordinates and the emitter position is added again at draw time (measured: particles rendered off-screen when created at the sprite).
  - `sizePercent`(2026-10-26): 레시피의 세계 배율 `s` 에 곱한다 — 입자 그림과 퍼지는 거리가 함께 커진다. 1배 화면에서 서류(`paper`)가 흰 점으로 보이던 것을 키우려고 넣었다. 컷신 `particles` 비트도 같은 이름으로 받는다(`CUTSCENE_BEAT_SCHEMA`).
  - Sprite look = new modern command **m2-225 Sprite Look** (`target`, `eventId`, `reset`, `pose keep|normal|fallen|fallenLeft|crouch|float`, `tint keep|none|<name>`, `tintHex`, `tintFill/flip/afterimage keep|on|off`, `angle`, `opacity %`) → step `spriteLook` → the scene merges into `m2Runtime.screen.spriteLooks` (saved, normalized on load). Applied every frame because map sync recreates sprites and resets origin/scale; pose offsets use **origin**, never `y` (walk tweens own `y`): fallen = angle 90 + origin (1, 0.5), fallenLeft = −90 + (0, 0.5), crouch = scaleY ×0.75, float = originY > 1 bob. Removing a look restores origin (0.5,1), uniform scale, angle 0 and the pre-look alpha. Afterimage = tinted image copies every 50 ms while moving, fading in 300 ms.
  - Cutscene beats: `letterbox{show,size,durationMs,wait,keep}` (auto-closed at cleanup unless `keep`), `particles{preset,target|x,y,…}`, `look{target,pose,tint,…}` (cleanup re-emits every look command in order so a skip lands on the same end state), `emote{target,emote}` → `showEmote`, `weather{weather,intensity}` → `setWeather` (cleanup re-applies with 0 ms), `shake.axis`. Unknown preset/pose/tint/emote/weather/axis are **rejected** by `validateCutscene`, not silently defaulted. `#rrggbb` tint goes to the `tintHex` field because the `tint` select only accepts names (`validateM2CommandShape` enforces option membership).
  - Evidence: `npx tsx scripts/qa/runtime/field-staging.capture.ts --out <dir>` builds the cutscene through `runTool("script_cutscene")` (the assistant path) and captures player.html. tsx-run captures must pass `page.evaluate` a **string** (tsx injects `__name`).
- **Blend modes for event sprites and pictures (2026-10-02).** `src/project/blendMode.ts` owns the names (`normal|add|screen|multiply`, omitted = normal; `normalizeBlendMode` drops normal so old JSON bytes stay). Event pages: `EventPage.graphic.blendMode` → `playSceneMapRuntime` calls `setBlendMode(phaserBlendMode(...))` on the event sprite (Phaser ADD 1 · MULTIPLY 2 · SCREEN 3; the blend value is part of the sprite reuse signature). Editor: event page 「겹치기」 select in `pageFootprint.ts` (shares one `latestGraphic` with the scale controls so neither commit overwrites the other). Pictures: native `showPicture.blendMode`, M2 `Move Picture` field `blendMode` (default `keep` = previous picture's blend, so a move never resets a light beam), persisted on `PictureState.blendMode`. DOM: `.picture-layer` is a positioned stacking context (z-index 26), so `mix-blend-mode` on a picture inside it only blends with sibling pictures, never with the canvas. `runtimeDom.pictureLayerFor` therefore puts each non-normal picture in its own sibling layer (`data-blend`, `mix-blend-mode` on the layer itself; add → `plus-lighter`). Cutscene `picture` beat accepts `blendMode`. Validation: `shapeEventFields` rejects unknown `graphic.blendMode`. Evidence capture: `scripts/qa/runtime/blend-modes.capture.mjs`.
- **First show with a transition time is a command-scoped fade-in (2026-08-29 fix).** `showPictureState` records transient transition intent for an executed Show/Move Picture command; `runtimeDom.syncPictureSlot` consumes that intent on every synchronization, using it both for a new-slot fade and for a mounted-slot retarget. Per-frame `syncPictureLayer` calls compare a requested target with `slot.to`, not the in-progress `displayed` value, so they do not reset `startedAt`; a genuinely changed target starts a new tween from the current displayed transform. A duration-bearing state without fresh command intent (save/load, map/session remount, or erase + restore) applies the persisted target immediately. The intent is held outside serialized `PictureState`, so saves and projects need no migration.
- **Standalone-player stacking band:** `picture 26 < letterbox 28 < timer/time 29 < minimap/hand-slot/zone-feedback 30 < dialogue 39 < action HUD 40`. `.picture-layer` is owned once by the unlayered rule in `src/styles/database/tabs-b-status-menu-main.css` (unlayered rules outrank `@layer runtime`, so a duplicate in `runtime/pictures.css` would be dead code); its stacking context keeps slot z-indices below `.dialogue-overlay` (39). When dialogue is open, minimap, hand slot, and action HUD hide (`display: none`) and zone feedback unmounts (`src/player/playSceneZoneFeedback.ts`).
- Modern `Spawn Event` creates `PlaySession.spawnedEvents` entries keyed by runtime instance id. Each entry stores the template map/event reference plus the owning map and spawn tile, while `eventLocations` tracks live movement. Runtime event view materialization clones the template event under the spawned id, so rendering, collision, action/touch triggers, page resolution, self switches, and page move routes use the same pipeline as authored events. Spawned events are map-owned: leaving a map hides them, and returning to that map restores them from the session/save snapshot.
- Modern `Remove Event` deletes spawned runtime instances from `spawnedEvents`; authored events use persistent `PlaySession.removedEventIds` keyed by source map. This is separate from `Erase Event` and does not clear on normal map re-entry. Save/load preserves both spawned instances and persistent removals.
- A blank, omitted, or `this-event` removal target resolves to the executing instance. A spawned instance removes itself from the session. An authored instance that moved maps records its removal against its source map.
- Set Event Location and either side of Swap Event Location accept `this-event` to refer to the executing instance, including a spawned copy.
- `src/testing/sceneTestRunner.ts` is the headless scene validation harness behind the read tool `run_scene_test`. It creates a fresh `PlaySession`, drives the real interpreter, advances a deterministic 16ms clock, and models camera tween completion plus session-backed spawn/remove, field-spawn contact battles/respawn counts, follower trail, chase movement, lighting transitions/sources, weather, calendar time, NPC schedule placement/activity, friendship gifts, seasonal shop stock, farm plot interactions/growth, transient map animations, picture, audio, cutscene lock, switch, variable, event-position, map, game-over, checkpoint retry, and ending expectations without mutating the authored project. Use `gift` steps for deterministic NPC gifts, `retryCheckpoint` to restore after game over, `set` only for headless debug setup/fallbacks, `endingReached` to assert `triggerEnding`, `fieldSpawnCount` for Phase 8b hunting spawns, `followerCount`/`followerAt` for party followers, `eventAt`/`eventOnMap` for scheduled or transferred NPCs, `eventDistanceToPlayerLessThan` for chase approach checks, `lightingAmbient`/`lightAt`/`lightCount` for lighting assertions, `weatherKind`/`animationPlaying` for Phase 6b atmosphere timing, `advanceDays` plus `gameTimeAt`/`timePhase` for calendar assertions, `friendshipAtLeast`/`shopStock` for life-loop assertions, and `cropStageAt`/`inventoryCount` for farming assertions.

- Authoring: event preset wires action + .


## Storage chest authoring


- Tool place_storage_chest places an action event with openChest.
- Distinct from place_chest treasure reward preset.

## Page 3 location/vehicle compatibility (2026-07-30)
- `m2Runtime` reads canonical editor fields first: variable location uses `mapVariableId` / `xVariableId` / `yVariableId`; boarding uses `boarded`; vehicle location uses `vehicle`; event swapping uses `eventA` / `eventB`.
- Legacy aliases (`mapId`/`x`/`y` for variable ids, `enabled`, `target`, and swap `target`/`value`/`mapId`) remain read-only fallbacks for already-saved projects. New editor writes must use only canonical keys.

## 저장된 M2 명령 실행 연결 복구 (2026-09-05)

- `Wait Until`은 `InterpreterState.waitUntil`에 경과 시간을 보관하며 50ms 이하의 기존 wait 단계를 통해 조건을 다시 검사한다. `timeoutMs=0`은 무기한, 양수는 제한 시간이다. 재검사로 명령 예산을 소모하거나 runtime.waits를 계속 늘리지 않는다. 스위치/변수 외에 지역(`layoutPlan.regions` ID)과 현재 이동 종료도 판정한다. 전경 조건 대기 중 `runtimeConditionWait.conditionWaitScenes`가 병렬 생산자만 허용하고 플레이어 입력 잠금은 유지한다.
- `Pathfind Move`는 좌표를 즉시 쓰지 않는다. `playScenePathfinding`이 A* + 지형 통행 사각 + 현재 고체 NPC/플레이어 + 공간 배치 충돌로 경로를 계획하고 실제 보행 루트에 전달한다. `player`/`@player`, `this-event`, 이벤트 ID를 지원한다. `wait`와 속도를 적용하며 경로 도중 차단되면 `stopOnBlocked`로 나머지 방향을 버리고 `pathfindSucceeded=false`를 남긴다. 동적 재탐색은 하지 않는다. 명령 소유 루트의 교체·취소·씬 종료를 관찰한다.
- 메뉴/불러오기 명령은 `openMenuScreen`/`openLoadMenu` 단계를 사용한다. `player.ts`의 registry 콜백은 각각 상태 메뉴/불러오기 패널을 열고 `playerEventMenus.openEventMenu`로 닫힘까지 기다린다. 인게임 불러오기 패널은 `src/styles/runtime/title.css`에서 논리 플레이 영역 전체를 덮고 내부 창만 스크롤한다. 로드 시 `PlayScene.applySession`이 이전 실행 잠금을 해제하고, 이전 `runCommands`의 finally가 새 세션을 변경하지 않는다.
- 지형 조회는 `terrainTagAt`과 세션 `mapOverrides`를 사용한다. 이벤트 조회는 `runtimeEventViewsForMap`과 인터프리터에 전달한 실제 `eventPositions`를 getter로 사용하여 필드 스폰 등으로 위치 맵 객체가 교체돼도 최신 좌표를 읽는다. 반환값은 현재 맵의 1-based 저작 이벤트 순번(없으면 0); 원격 이동/동적 이벤트는 저작 슬롯 뒤에 배정하며 런타임 제거로 기존 순번을 당기지 않는다.
- 저장된 M2 동영상은 `resourceId`(legacy `value`)를 읽어 네이티브 `playMovie` 재생기와 대기/스킵 설정을 사용한다. 상태 기록만으로 실행되었다고 판정하지 않는다.
- `m2-002-display-text-settings`의 생략 가능한 필드는 기본값을 먼저 채워 missing-field 경고 없이 실행한다. 출하 플레이어 QA: `npx tsx scripts/prepare-event-runtime-qa.mts` → `node scripts/qa-event-runtime.mjs`. 회귀: `test/runtimeMovementStability.test.ts`.

## 좌표 목적지 이동의 실패 계약 (OPRN-OUT-013, 2026-09-10)

`Pathfind Move` 는 이제 목적지를 「고정 정수 또는 스튜디오 변수」에서 읽고, 실패를 저작자가
고른 정책으로 처리한다. 경로 계획은 기존 A*(`playScenePathfinding` → `findChasePath`) 그대로다.

- **좌표 해석은 순수 모듈 하나가 갖는다**: `project/eventCommands/coordinateDestination.ts`.
  저장 형태·기본값은 `openwiki/editor-event-commands.md` 의 같은 날짜 항목을 따른다.
  없는 키는 전부 옛 고정 좌표로 읽히므로 마이그레이션이 없다.
- **변수 조회는 원시 조회여야 한다.** `commandCatalog` 는 `state.session.variables[id]` 를
  직접 읽는다. `getVariable` 의 `?? 0` 은 「변수 없음」과 「값 0」을 지워, 이 이슈의 원래
  결함(나쁜 데이터가 (0,0) 이라는 그럴듯한 목적지가 되는 것)을 그대로 되살린다.
  값 0 은 유효한 좌표이고 키 부재는 실패다 — 이 구분이 계약이다.
- **해석 실패는 이동 단계를 아예 내지 않는다.** 없음·비수치·비유한·소수·음수는
  `invalidInput` 으로 기록되고, `onFailure` 에 따라 `resumeNext`(기본) 또는 `{kind:"done"}` 이다.
  그래서 **대기 설정이어도 기다릴 것이 없다** — 무효한 목적지로 영원히 멈추는 경로가 없다.
- **씬 재생은 결과를 돌려준다.** `playPathfindMove` 의 반환형은 `Promise<MovementResult>` 다
  (기존 `void` 소비 호출부는 그대로 동작한다). 분류:
  `arrived`(0) · `invalidInput`(1) · `missingTarget`(2) · `outOfBounds`(3) · `blocked`(4) ·
  `unreachable`(5) · `interrupted`(6). **정수 코드는 계약이다** — 저작자가 조건 분기에서
  그 숫자를 쓰므로 순서를 바꾸거나 재사용하지 마라.
  · `outOfBounds` 는 계획 **전에** `inBounds` 로 가른다.
  · `blocked` vs `unreachable` 은 목적지 네 이웃 칸으로의 계획을 같은 planner 로 다시 세워
    가른다(두 번째 통행 규칙을 만들지 않는다). 이웃까지는 갈 수 있으면 칸 자체가 막힌 것이다.
  · `interrupted` 는 abort·씬/세션 교체와 **다른 명령의 교체**를 포함한다. 교체 판정은
    `latestPathfind` 소유권 비교다 — 위치 비교만 하면 「내 명령이 도착했다」와
    「내 명령이 쓸려나갔다」가 같은 결과가 된다.
- **결과는 명령별이다.** `resultVariableId`(코드) / `resultSwitchId`(도착 여부)에 기록한다
  (`player/movementResult.ts`). 기존 `session.flags.pathfindSucceeded` 는 **호환을 위해 유지**
  하지만 세션 전역 한 칸이라 병렬 이벤트 둘이 각자 이동 명령을 내면 나중 것이 앞 것을 덮는다.
  그 플래그로 분기하면 자기 것이 아닌 결과로 분기한다 — 그래서 명령별 기록처가 필요하다.
  스위치는 참/거짓 둘뿐이라 실패 **종류**는 변수만 구분한다.
- **`fallback: "nearest"` 는 저작자가 켜야만 동작한다.** 기존 `nearestPassableTile`
  (`playSceneMapCommands`)을 그대로 쓴다. 기본은 `none` — 맵 밖 좌표를 조용히 클램프해
  「그럴듯한 다른 곳」으로 보내지 않는다.
- **`onFailure: "stop"` 은 전경과 병렬 양쪽에서 지켜진다.** 전경은
  `playSceneInterpreter` 가 `{kind:"done"}` 을 돌리고, 병렬은 `playSceneSchedulers` 가
  큐를 지우고 cutscene 소유 잠금을 놓는다. 한쪽만 고치면 같은 저작이 실행 문맥에 따라
  다른 결말이 된다.
- **`MoveRoute.skippable` 은 재사용하지 않았다** (감사 결과). 그 옵션은 이동 루트의 **개별
  단계**가 막혔을 때 그 단계를 버리는 것이고, 이 이슈가 요구하는 것은 **목적지 전체**에 대한
  성공/실패 판정 + 분기다. 게다가 `moveEvent` 인터프리터 단계가 그 값을 아예 싣지 않는다
  (런타임 단계 타입에 필드가 없다) — 고쳐서 쓰려면 별 작업이며 의미도 이 계약을 덮지 못한다.
- **m2Runtime 상태 기록은 해석된 목적지를 남긴다.** 변수 소스면 `x`/`y` 필드가 아예
  없을 수 있고, 그걸 `fieldNumber` 로 읽으면 실행마다 `[m2] missing field: x/y` 가
  콘솔을 도배한다(출하 플레이어 QA 실측). `m2ModernRuntime` 은 `resolveDestination` 으로
  기록하며, 고정 좌표 명령의 기록은 바이트 단위로 이전과 같다.
- **기본값이 있는 칸은 빠졌다고 경고하지 않는다 (2026-11-21).** `fieldNumber(fields, "durationMs", fieldNumber(fields, "duration", 300))` 처럼
  폴백을 인자로 넣으면, `durationMs` 가 있어도 `duration` 읽기가 먼저 실행되어 경고가 난다. 카메라(`zoom`/`x`/`y`/`duration`/`return`)와
  화면 효과의 `value`(색조·섬광·흔들림·날씨·Screen Effect)는 키가 없을 때 문서에 적힌 기본값을 쓰고 경고하지 않는다.
  키가 있는데 값이 깨진 경우와, 기본값이 없는 필수 칸은 예전처럼 경고한다.
- 회귀: `test/coordinateDestinationMove.test.ts` (38건 — 순수 해석기·인터프리터·씬 재생·
  병렬 이벤트·지속성). 기존 `runtimeMovementStability` 의 재지정/큐 사례와
  `commandContracts/m2Command`·`interpreter` 의 단계/기록 모양 계약은 그대로 초록이다.
- **출하 플레이어 QA(도착 증거):**
  `npx tsx scripts/prepare-coordinate-move-qa.mts && node scripts/qa-coordinate-move.mjs`.
  키보드만 조작하고 `__oprnDebug.readState` 는 관찰에만 쓴다. 네 단계(변수 좌표 도착 ·
  맵 밖 · 길 없음 · 없는 변수 + 중단)를 한 이벤트로 실행하고 좌표 표본으로 걸어갔는지 검증한다.
  실패를 일부러 만드는 계약이므로 `[player] pathfind …` / `[m2] Pathfind Move …` 경고는 증거로 집계한다.

### 이동 중 경로 재지정 — 2026-09-05 브라우저 적대적 QA

- `Pathfind Move`를 걷는 중 재호출하면 플레이어의 이미 허용된 착지 좌표(`movingTo`)에서 다음 경로를 계산한다. 현재 걸음의 속도는 유지하고 새 속도는 `PlayerRouteState.nextMoveDurationMs`를 통해 다음 걸음부터 적용한다.
- 새 목적지가 현재 착지 칸이면 빈 경로도 현재 보행/체공 종료까지 기다린다. NPC는 기존 `activeMove`의 위치·경과 시간·지속 시간을 이어 받아 화면에서 튀지 않는다.
- 첫 걸음 전 현재 칸을 목적지로 다시 지정하면 이전 예약 루트를 취소한다. `pathfindSucceeded`는 세션의 **가장 최근 경로 명령** 결과이며, 교체된 작업의 완료 콜백이 덮어쓰지 않는다.
- 회귀: `test/runtimeMovementStability.test.ts`, 브라우저: `scripts/qa-event-runtime-adversarial.mjs`.

## 신규 네이티브 이벤트 커맨드 19종 (`#5557`, 2026-11-30)

이벤트 커맨드 확장(`68b13af10`)으로 플로팅 텍스트 1종, 2차 확장 8종, 3차 확장 10종의 네이티브 런타임 실행 경로가 추가되었다(`src/player/interpreter/commandCatalog.ts`, `playSceneInterpreter.ts`, `playSceneSchedulers.ts`).

- **머리 위 문구 (`src/player/playSceneFloatingText.ts`, `src/project/floatingText.ts`):** `floatingText` — 대사창을 열지 않고 인물·타일 위에 짧은 팝업 문구(`info|reward|damage|heal`, 200~10000ms)를 띄운다.
- **2차 확장 8종 (`src/player/playSceneExpansionRuntime.ts`, `src/project/expansionCommands.ts`):**
  `setStringVariable`, `inputText`, `readDocument`(`parchment|letter|stone|terminal`), `actionGauge`, `locationBanner`, `speechBubble`, `pushPullObject`, `impactFrame`.
- **3차 확장 10종 (`src/player/playSceneExpansionRuntimeV3.ts`, `src/project/expansionCommandsV3.ts`):**
  `inspectHotspot`, `combinationLock`(`digits|runes|gems`), `characterLeap`, `throwProjectile`, `toastNotification`, `bossIntroCard`, `radialChoiceWheel`, `scrollingText`, `visionCone`, `crisisCountdown`.

### 맵 위를 흐르는 구름 그림자 (2026-09-21 현행)

- **저작 표면:** `GameMap.cloudShadows?: MapCloudShadowSetting` (`src/project/types/project.ts` — `enabled`, `amount` 0..6 기본 3, `opacity` 0.05..0.6 기본 0.26, `speed` 0..160 기본 8px/s, `angleDeg` 0..359, `scale` 0.5..2.5). `setMapCloudShadows` / `set_map_properties.cloudShadows`. 0은 레이어를 숨기며 꺼 두면 필드를 지운다.
- **렌더러 (`playSceneCloudShadows.ts` + `weather/cloudShadowTexture.ts`):** 2026-09-21부터 안개 노이즈·12개 스프라이트 대신 8개의 256² 위상 텍스처를 한 번 생성해 동일 위치 두 TileSprite로 96초 주기 윤곽 변화를 교차 보간한다(512px 반복 영역, 경계 8px 소프트, 내부 고른 그늘, 양별 캐시 최대 6×8). UV는 월드 좌표/타일 배율 기반이라 카메라 이동·줌에도 지면에 붙는다. `depth = 700_000`, 속도 0은 이동과 윤곽 변화 모두 정지.
- 검증: `scripts/qa/cloud-amount-editor.mjs`, `WEATHER_QA_KIND=cloud node scripts/qa/runtime/weather-motion.capture.mjs`, `node scripts/qa/runtime/cloud-shadows.probe.mjs`.

### Weather sound (2026-09-21)

`playSceneWeather.syncWeatherLayer` passes displayed weather intensity and the same visual clock to
`AudioEngine.weather` (`audio/weatherAudio.ts`). Rain/storm automatically play stereo filtered noise;
storm adds one low-frequency thunder envelope at phase 460ms of each 2400ms lightning cycle (after the
120/290ms paired flashes). Clock jumps do not replay missed thunder. Snow/fog/cloud remain silent.
The procedural WebAudio bus needs no downloaded asset, does not occupy BGM/BGS/ambient channels,
follows the SE mixer, and starts only after input unlock. Clearing, scene shutdown, and `stopAll`
dispose sources and close the context. Probe: `WEATHER_QA_KIND=rain|storm node scripts/qa/runtime/weather-audio.capture.mjs`.

### Map-wide atmosphere presets & genre ambience (2026-09-21)

- `GameMap.atmosphereEffects` (`src/project/atmosphere.ts`): 19 effect IDs (`leaves`, `petals`, `dust`, `sand`, `fireflies`, `magic`, `spirits`, `poison`, `ash`, `embers`, `smog`, `steam`, `leaks`, `sparks`, `sunrays`, `underwater`, `runes`, `shades`, `frost`), optional `sound`, `volume` (0..1, default 0.35), `tint` (`#RRGGBB`), `amount`/`opacity` (0..1), `speed` (0..3), `size` (0.3..3).
- `ATMOSPHERE_SCENES` provides 30 editable audiovisual presets (5 each across 6 genres in `ATMOSPHERE_GENRES`); applying a preset copies layer settings into the map without touching weather, cloud shadows, or BGM.
- `playSceneAtmosphere.ts` renders on an 800010-depth screen-space container; `AudioEngine.atmosphere` synthesizes quiet stereo procedural ambience loops (`breeze`/`rustle`/`insects`/`chimes`/`whisper`/`rumble`/`fire`/`steam`/`drips`/`electric`/`bubbles`, `dust` and `sunrays` silent) scaled by `amount × layer.volume × SE mixer`.
- Probes: `scripts/qa/atmosphere-editor.mjs`, `scripts/qa/runtime/atmosphere-gallery.capture.mjs`, `scripts/qa/runtime/atmosphere-audio.capture.mjs`, `scripts/qa/runtime/atmosphere-presets.capture.mjs`.

### 그림 컷 준비와 direction (2026-10-04)

이미지 시네마틱은 선택 direction(초점 카메라·장면 전환·좌표 효과·효과음·자막 지연)을 가진다.
원화 decode 이전에 장면 시간을 소비하지 않는다. 다음 그림 준비 중 이전 컷을 유지하고 취소된 컷의
늦은 decode는 표시/진행하지 않는다. 기존 영상 최대 시간은 재생 실패에도 진행하는 계약을 유지한다.
플레이어 셸의 `cinematicAssets`와 `warmPlayGameRuntime`이 타이틀 뒤에서 미리 준비하지만
오프닝 이전에 게임 세션/Phaser를 생성하지 않는다. 상세 계약은 [title-opening-effects.md](title-opening-effects.md).

## 글자·장면 오프닝 연출 (2026-10-04)

모든 text/image/video 장면에 선택 `presentation`을 저장한다. 기존 필드가 없으면 기존
재생을 유지한다. 기본형 subtitle/prologue/chapter/memory/credits, 글자 등장 6종,
장면 등장 6종, 독립적인 글자·장면 퇴장 시간·색·글꼴·위치·상하 띠를 지원한다.
`cinematicPresentation.ts`의 엄격 파서를 프로젝트 로드와 AI 도구가 공유하며
DB 오프닝/게임오버 폼과 미리보기는 같은 레코드/재생기를 쓴다. 꺼진 시퀀스도 보존한다.
전체 계약·시간·우선순위·reduced-motion·저장/출하 증거는
[title-opening-effects.md](title-opening-effects.md#글자장면-오프닝-연출-2026-10-04)를 따른다.
