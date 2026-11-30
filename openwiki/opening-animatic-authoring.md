# Opening animatic authoring

## Ownership and format

`system.opening.scenes` accepts `kind: animatic` alongside existing text/image/video. `composition` is a strict, additive 2D timeline in `src/project/openingAnimatic.ts`; unknown fields and invalid times are rejected before mutation. Nested image/audio references participate in save/load validation. Disabled authored timelines survive normalization.

Times are shot-local integer milliseconds. Stage geometry is pixels; anchors are 0..1, rotation is degrees. Layers draw back to front. Camera and actor tracks hold endpoint values; destination key owns easing. Sprite-sheet frame keys select existing poses; automatic fps loops existing frames. These tools do not invent skeletal poses or generate 3D/FMV.

## Assistant surface

`src/editor/tools/openingAnimaticTools.ts` registers capabilities, research/reference vision, entry configuration, shot/layer creation and removal, property tracks, motion presets, camera tracks/shake, transitions/letterbox, timed audio cues, retiming, inspection, real frame previews, and actual independent layer generation. `get_animatic_capabilities` returns the complete nested contract with an example rather than bloating every tool declaration.

The real Pi runtime exposes this family for opening production. Generated layers use the real configured image provider: environment-only backgrounds; isolated actors/props/foreground use edge-connected magenta removal to produce PNG alpha. Failed removal is an error, not success. Existing transparent assets and crop/sheet poses are valid image layers. `preview_opening_reference` only loads bundled researched frames; those are research illustrations, not game resources.

Production evidence requires a plan, current final configuration review, and actual rendered time samples for every animatic after its final changes. Editing assets or a timeline invalidates prior preview evidence. A model-supplied completed flag cannot satisfy this. Native playback and canonical save/reload remain separate checks.

Research responses distinguish `conceptualRequirements` (study labels, never callable names) from `actualAuthoringTools` (registered tool names and field contracts). State approximations explicitly: seamless scrolling exists as `region` loops (`scroll-x`/`scroll-y` with wrap, `palette-cycle`, `strip`) via `set_opening_region_loop`.

## Renderer and human editor

`src/player/openingAnimaticRenderer.ts` owns the shared absolute-time canvas draw function used in native sequence playback, model contact sheets, and the database scrubber. The editor supports silent play/pause, seek, layer selection, sampled property edits and key saving. Duration edits retime layer/camera/FX/audio times atomically; collapsed keys reject the change. Preview contact sheets preserve stage aspect and show actual timestamps.

Runtime starts its clock after images load. Sequence music remains outside shot DOM replacement. Shot cues use their own elements, synchronize metadata-delayed seeks against current elapsed time, and stop on next/Skip/abort/load error. Canvas state restores even when a crop fails. Reduced motion freezes positional/camera/particle/sprite motion and retains timing/opacity/narration. In the pixel-grid vocabulary it freezes region loops, dust drift, the glow pulse, the stride walk and the dither reveal, while caption/emote **visibility timing** still follows the clock. Cues and narration cannot be proved through a silent frame preview.

Entry transitions reveal from the stage background: cut/fade/wipe/iris/flash/dither. They are not a cross-dissolve of the previous shot. `dither` is an ordered 4×4 Bayer dissolve from the stage background (17 coverage steps, pixel-art vocabulary) — it still knocks the incoming shot out of the background, so it is *not* a blend with the previous shot; a true cross-dissolve remains unimplemented and is stated as such in `get_animatic_capabilities`. Particle presets are seeded rain/snow/sparks/dust/stars/petals/paper (petals = tumbling cherry-blossom flakes drifting sideways, paper = rotating paper sheets fluttering down). No live map-session mutation is used to author a montage.

## Pixel-grid stage and alive-viewport primitives (2026-10-15)

`pixelGrid: {width, height}` on the composition (tool `set_opening_pixel_grid`) rasterizes the whole shot into one low-resolution buffer and upscales it by the **largest integer factor**, letterboxed to the canvas. Layer `x/y`, camera x/y and the letterbox bars snap to that grid, and image/shape sizes are rounded to it, so sprites, backgrounds, particles and light share one pixel size. `nearest` sampling is forced inside grid mode. Omitting `pixelGrid` renders the classic smooth stage — pre-existing animatics are **byte-identical** (proved against recorded golden hashes in the probe). Particles and the glow halo also sit on the grid in this mode.

**2026-11-29 — grid is a style choice, not a requirement.** Completion checks (`jrpgCompletion`, `romance`, `openingProduction`) use `src/project/openingQuality.ts`: an opening passes with ≥2 moving picture shots (an image layer plus camera/keyframe/walk/particle/shaft/pulsing-glow motion; an engine `stage` counts as one), ≥8 s of moving shots and some subtitle/narration — resolution and `pixelGrid` are not judged, so `compose_opening` 480×270 and Fallen Star pass. Prompts offer four styles (high-res illustration via `compose_opening`, parallax panorama, engine stage, retro pixel grid only for clearly 8/16-bit games); `create_opening_animatic_shot` 384×216 no longer turns the grid on by itself. Grid-mode playback now sizes the canvas to an integer multiple of the grid with `image-rendering: pixelated` (was a stage-size canvas stretched bilinear), fills the canvas when the grid is smaller than the stage (`gridFitScale`, was a 1× island with ~20% borders), builds the 64-colour palette from six samples across the shot (`gridPaletteSampleTimes`, was one frame after the transition), keeps full-stage backgrounds locked only when the camera is static (they follow a moving camera now), and caches shaft/glow cell bodies per 1/32 intensity step (Fallen Star forced to a 384×216 grid: 7.9 → 1.3 ms/frame median in headless software rendering).

**2026-11-29 — adversarial VQA fixes.** (1) Upscaled shots (`upscale:"nearest"` or `pixelGrid`) render at the integer factor `k = ceil(fit)` and let the browser smooth-downscale (`sharpCanvasScale`); `image-rendering: pixelated` is kept only when the fit is an integer within 2%. Before, a `floor(fit)` canvas was stretched pixelated by a non-integer factor (1366 px wide = 2.85×), so stage pixels alternated 2/3 px wide and dither and checker patterns turned into moiré. (2) Dither transitions and the grid flash pattern tile per device-pixel cell (`fillDitherCells`) instead of in stage space under a fractional transform. (3) Grid text is sized by `gridTextSize`: at most 1.25× the stage size, with a 9-grid-px floor. A 384 grid is unchanged; on a 160×90 grid a 16 px caption is 27 stage px, not 48. (4) The grid palette uses median cut (`medianCutPalette`) instead of the 44 most frequent exact colours, so dark nebula gradients keep their shades. (5) Text layers and captions wrap and shrink to fit (`fitTextLines`). Captions keep 4% side margins, use at most 2 lines in the bar or 3 lines above the frame bottom at the minimum size, and end with `…` only as a last resort; nothing is dropped silently. (6) In a `skippable:false` sequence, the advance key (Enter/Space/Z) no longer advances timed scenes (`durationMs>0`, e.g. animatic shots). Before, Esc was blocked while Enter skipped shot by shot. It still reveals the typewriter text, and manual pages (`durationMs:0`) still advance with Enter. (7) `exportProjectStoreShim` gained the store exports the dev player ESM graph imports (`hasChangedWorkingEventDraft`, `isTileCellChange`, …), so `qa:runtime` / the dev player boots again.

The primitives added alongside it (all seeded, all pure functions of absolute time, all drawn by the shared renderer for playback/preview/scrubber):

| primitive | layer/field | contract |
|---|---|---|
| masked region loop | `kind:"image"` + `region:{x,y,width,height,mode}` | `scroll-x`/`scroll-y` move `pixels` (1..64) every `everyTicks` at `tickMs` (so "1 px every 4 frames at 60 fps" = `pixels:1, everyTicks:4, tickMs:16`), `palette-cycle` remaps listed `colors` one step at a time, `strip` replays a `frames` band. Only that window changes; region coords are layer-local, so with no crop they are source-image pixels. |
| light shaft + dust | `kind:"shaft"` + `shaft:{spread, softness, dust, pulse}` | Angled beam drawn as dithered cell columns with a solid core; dust motes exist **only inside the beam silhouette**; `pulse.pattern:"pulse"` breathes on a sine, `"flicker"` steps on hashed noise (torch, failing light). |
| glow | `kind:"glow"` + `glow:{inner, pulse}` | Radial light in the layer box; dithered cell field inside a `pixelGrid` shot, smooth gradient otherwise. |
| emote bubble | `kind:"emote"` + `emote:{preset, tail, popMs, outMs}` | Procedural pixel bubble (exclaim/question/ellipsis/heart/sweat) with pop-in → hold → pop-out; no external image, so no text-in-art problem. Position it above an actor with `targetLayerId`. |
| typed caption track | `kind:"caption"` + `caption:{cues, safeArea, fadeOutMs}` | Bottom bar caption: per-cue `text`/`color`/`typewriterMs`, cue holds until the next cue, only the last cue fades out at the layer/shot end. With `letterbox` set the line sits **inside the band** (reference framing) and is composed above the letterbox board; without a band it sits `safeArea` above the bottom edge. Cue text counts toward reading time. |
| walk preset | `walk:{stride, frames, holdFrame?, phase?}` | Sprite-sheet actor whose pose advances with **travelled distance** (the larger of the x/y travel, scaled), so the feet never slide; `apply_opening_walk` can author the travel track (`fromX`/`toX`/`fromY`/`toY`) in the same call. |
| charset actor | tool `place_opening_charset_actor` | Places a bundled 24×32 RM2000 chip (288×256 sheet, 4×2 characters × 4 directions × 3 patterns) at an integer scale and wires the stride-matched walk in one call, so no frame indices are counted by hand. The shared renderer keys the sheet's top-left colour for any 288×256 sheet before drawing (the map path always did; the animatic path did not until 2026-10-16). |
| full-stage background | tool `place_opening_background` | Writes `x:0, y:0, width/height = stage, anchorX/Y:0` so the picture covers the whole shot. Necessary because `x,y` positions the **anchor point**, whose default is the layer centre. |

The assistant surface is `place_opening_background`, `set_opening_pixel_grid`, `set_opening_region_loop`, `upsert_opening_light_fx` (kind `shaft`|`glow`), `upsert_opening_emote`, `set_opening_caption`, `apply_opening_walk` and `place_opening_charset_actor`; `get_animatic_capabilities` carries the full contract plus one compact example per primitive, and `review_opening` now checks caption reading time, a walk that ends mid-stride, and fractional sizes under a `pixelGrid`. Raw `upsert_opening_layer` still accepts the same fields directly — except that a `role:"background"` layer must be placed with `place_opening_background` (or `anchorX/Y:0`), because `x,y` is the anchor point's position, not the top-left corner.

Focused executable probe: `node scripts/qa/opening-animatic/probe.mjs <out-dir>` (`golden.mjs` records the legacy byte-identity baseline, `fixtures.ts` holds the synthetic compositions). Read `SUMMARY.md` first. It asserts integer-scaled grid output, region-local change, dust-inside-beam, same-time byte determinism, reduced-motion freeze, per-primitive schema rejection and legacy byte-identity, and writes PNG stills, a contact sheet and an mp4.

## New Game handoff to the start map (verified 2026-10-15)

The New Game path in `src/player/player.ts` already hands off correctly; the flow was not rewritten. Verified by reading the shell plus a boundary probe over the real `playCinematicSequence`:

- The real engine boots **during** the opening (`bootPlayGame(..., true)`), so the map is usually ready when the sequence ends.
- The sequence keeps playing with `holdMusicOnComplete: true` and its music element mounted on the shell host (`musicHost: main`), outside the shot DOM — it therefore survives every shot cut and the sequence's own teardown.
- On completion the shell paints a cover from the last published frame (`onFrame(url, fadeMs)`, `fadeMs` = the last scene's presentation `transition.exitMs`, 500 ms default), awaits the prepared map, then `releaseMusic(600)`, fades the cover out by `fadeMs`, and calls `scene.activateInitialPresentation()`. Skip and reduced motion use `fadeMs = 0`, i.e. a **hard cut**.
- So: hard cut = skip/reduced motion/`exitMs:0`; fade-to-map = `exitMs > 0`; the opening music continues **through** the handoff and then fades over 600 ms rather than being handed to the map's BGM. Dither at the *map* boundary is not expressed (the cover is an `<img>` fade) — a shot's own `transition.dither` covers the shot-entry reveal.
- Probe coverage: the shot canvas and music are present while playing, music survives the cut and completion with `holdMusicOnComplete`, `onFrame` publishes a finite fade, `releaseMusic` clears the track, and Escape yields `skipped` with the sequence DOM gone.

## Assistant authoring of a pixel opening (2026-10-15, phase 2)

`get_animatic_capabilities.data.pixelOpening` and `get_opening_direction.recipes[style:"pixel-animatic-opening"]`
are the two contracts the assistant reads before authoring this class of opening. They state the stage
(`create_opening_animatic_shot(width:384,height:216)` + `set_opening_pixel_grid(384,216)`), 7–8 shots over
~52–64 s, letterbox **0.15** (32 of 216 px — measured on the reference capture, `key_fullres_4x` top bar = 128/4 = 32 px)
with the caption inside the bar, which primitive does what (region scroll for water/cloud/road stripes, glow pulse for a
breathing crystal, shaft+dust for cathedral light, particles for stars, `place_opening_charset_actor` for bundled
24×32 walkers, `upsert_opening_emote` for crowd reactions), dither(600 ms) between places and flash(240 ms) on an
impact, one sequence music via `set_opening` that survives every cut and the handoff, and the rule that the logo shot
ends the sequence — no shot is authored for the start map. `OPENING_PRODUCTION_PROMPT` carries the same recipe as prose
and now states explicitly that a “새로하기 오프닝” request (without an explicit storybook/still-panel ask) must be a
grid **animatic** shot list, not a montage of still plates with a camera push.

### Pixel-opening invariants & completion gates (2026-10-16)

- **Charset transparency & anchor rules:** `keyedCharset()` in `openingAnimaticRenderer.ts` strips the top-left key colour once per 288×256 sheet before drawing sprites or region loops (alpha sheets pass through). Layer `x,y` positions the **anchor point** (default 0.5/0.5), so full-stage backgrounds must use `place_opening_background` (or `anchorX/Y: 0`).
- **Pixelize & colour lock:** `pixelizeOpeningImage` decodes by magic bytes (including mislabelled JPEGs) and always outputs a 384×216 / 40-colour median-cut backdrop (192 px / 24 colours for isolated layers), throwing `ImageGenerationError` on failure instead of returning raw bytes.
- **Pixel-mode text sizing:** Under `pixelGrid`, `typography.fontSize` and `caption` sizes are measured in **grid pixels** (`drawText`/`drawCaption` divide by raster scale). Author a shot with `width/height == pixelGrid` so coordinates are already in grid pixels.
- **Tool & completion guards:** `prepareOpeningImageRequest` treats empty-string `referenceResourceId` as unset; `list_opening_media` falls back to the first page with `queryMatchedNothing: true` on zero matches; `configure_opening_entry` validates `idleMs` only for `attract`; `direction.transition.kind` accepts `dither`; `requestsInGameOpening` requires on-map actor/scene context so normal handoff phrasing does not misroute to `script_cutscene_staged`. `PiOpeningProduction.inspect` flags fractional grid geometry, unreadable caption sizes (outside 7..24 grid px), non-integer 24 px sprite scales, static grid shots, and story-driven pixel openings with zero animatic shots.
- **Executable probes:** `scripts/qa/opening-pixel-assistant-run.mts`, `opening-pixel-measure.mjs`, `opening-pixel-record.mjs`, `opening-pixel-viewer.mjs`, `opening-pixel-fixture.mts`, `opening-pixel-regress.mts`, `opening-pixelize-probe.mts`, `opening-pixel-compare.mjs`.

## Game map as the opening background (2026-10-25, Shitamachi)

When there is no matching still, an image layer may use `resourceId: "map-view:<mapId>"` — the player draws that map's tile layers once at 1 map pixel = 1 stage pixel (`src/player/mapBackgroundMapView.ts` `renderMapViewCanvas`, cached per project in `openingAnimaticRenderer.ts`) and the layer `crop` (map pixels) chooses the part shown. Events are not drawn; put people on top with `place_opening_charset_actor` (stage px = map px − crop origin).
The tool surface is `place_opening_background({shotId, layerId, mapId, focus:{x,y}, zoom})` — it computes the stage-ratio crop around the focus cell (`src/project/openingMapView.ts` `openingMapViewCrop`). The «one backdrop per shot» rule counts a map-view background as reused only when the crop origin is the same (two different streets corners of one map are different shots). Resource validation lists `map-view:<id>` for every map (`openingMapViewResourceIds`).
Captions: when an animatic shot has a caption layer with cues, the DOM narration line is hidden (`data-captioned-on-canvas`), so a tool-made shot that also kept `narration` no longer shows the same sentence twice; the narration still becomes the canvas aria-label.

## Entry timing

`configure_opening_entry` sets one sequence location: `new-game` (default), `before-title` (first cold title visit after resume/test precedence), or `attract` (idle title demo with configurable initial/repeat wait). This is one authored sequence; it does not hold three independently authored tracks simultaneously. Non-New-Game modes do not replay on New Game. Any non-repeated key dismisses before-title/attract without activating the underlying title menu. Mouse input continues to follow the player's keyboard ownership contract.

Attract owns its timer/listeners through shell teardown, resets on title input, and waits while title confirmation/menus/document visibility prevent playback. Same requested title track keeps the existing audio identity/playhead. A different authored track stops title music and restarts it on handoff; no opaque pause/resume token currently exists, so different-track playhead preservation is not claimed.

## Functional verification

Use focused browser renderer probes, real Pi production and native exported `player.html` evidence. Do not run Vitest/gates/full typecheck without this session's explicit authorization. Inspect saved project via the existing host API, CAS save and fresh connection reload; never modify a live host SQLite directly.

## Older host storage compatibility

`projectWireView` encodes full timelines and entry settings in the versioned `meta.oprnCinematicTimelines` extension (`src/project/cinematicWire.ts`). The legacy scene field contains real first-layer image/text fallbacks, so an older host can validate and preserve the document. Current deserialization restores authored timelines before normal shape/resource validation. Restoration requires that the legacy sequence still equals the recorded fallback; intentional edits by an older client win. Unsupported metadata versions reject the load. The capsule also preserves authored monster campaign metadata through older normalizers.

This is a storage compatibility contract, not an older player's animatic renderer. Newly built player/editor bundles are required for motion. Raw API save helpers must encode first; raw API reload evidence must decode and compare the restored timeline as well as verify the persisted bytes. The campaign exporter prunes unused tileset catalogs and uploaded resources in the exported copy only, retaining dependencies transitively; canonical SQLite keeps the full editor catalogs.

## Narrative storybook recipe (2026-10-04)

`get_opening_direction` exposes storybook/cinematic/duel recipes without forcing
all games into a moving creature montage. A storybook uses an original world,
rupture, stakes, invitation and concrete handoff. Intentional still panels and
short narration are valid. Undertale is a reference for hierarchy, negative space
and memorable motifs; its text/art/melody are not game assets or quality proof.

`make_opening_storybook` validates4..8 uniquely named panels, actual images,
first-world/last-handoff roles and at least world/rupture/stakes/handoff. Lines are
at most80 characters/3rows. **Default progression is confirm:** image/text scenes
have durationMs:0 and motion:none; Enter advances one page, held repeats do not.
`meta.oprnOpeningBook` stores version1, exact ordered scene IDs and amber/ivory ink.
The shipping renderer uses it only for a matching all-confirm image/text sequence,
keeps the same illustration DOM node mounted across dialogue pages, and shows
Enter/Esc hints. Ordinary videos and other cinematic sequences keep their rules.

Explicit progression:auto retains timed960×720 animatics and minimum reading time
(nonspace characters/5 seconds +700ms,2.2..15seconds); it clears stale book metadata.
Repeated panel fades are not the narrative default. Existing entry/music persist.
Opening production fingerprints include book metadata, so editing pacing/presentation
invalidates old review evidence. Playback is verified separately in the exported player.
Music: [bgm-catalog.md](bgm-catalog.md).

## Drawn professor poses inside confirm pages (2026-10-04)

The Emerald professor introduction can author
`meta.oprnOpeningBook.portraitMotion` alongside its `portraitResourceId` still
fallback. This keeps the existing `durationMs:0` image/text storybook and Enter
pacing. It does not convert pages into timed animatics.

```
portraitMotion: {
  resourceId: "registered-horizontal-pose-strip",
  frameWidth: 64, frameHeight: 96, frameCount: 6,
  frames: [0,0,1,0,2,2,0,3,3,0,4,0], fps: 6,
  sceneFrames: { "existing-page-id": [0,4,4,0,5,5,0] }
}
```

This is a **single horizontal strip of actual drawn poses**, zero-based frame
indices. Width/height are integer1..256, count2..32, fps1..12, each order1..128
indices within count. Optional scene orders must name existing book pages.
Frame0 is the neutral reduced-motion pose. `openingPortraitMotion.ts` in project
owns strict shape validation; malformed authored metadata rejects load. Existing
project serialization preserves the nested record, including the older-host
cinematic wire metadata path. No schema/save-slot version change is needed.

`configure_opening_portrait_motion` validates the current Emerald confirm book,
registered still portrait and strip, then writes the same contract. It does not
generate artwork or change music, page durations, maps, or session. Updating the
book invalidates the existing opening review fingerprint. Export explicitly
retains the motion resource even when no scene directly references it.

`src/player/openingPortraitMotion.ts` decodes the actual image and requires exactly
`frameWidth*frameCount` by `frameHeight` before showing a native-resolution canvas.
The stationary canvas and one active-time clock survive Enter pages. Scene frame
orders change on the existing global phase; pages do not reset the clock or audio.
Legacy whole-portrait CSS bob is suppressed while drawn poses are active. The
still remains visible during load and on missing resource, unsafe runtime input,
decode failure, or dimension mismatch. No implicit fallback image generation.

Hidden document and OS reduced motion cancel the animation frame loop. Returning
to a visible document resumes without including hidden time. Reduced motion shows
neutral frame0. Completion, Skip, abort, shell removal and late decode all release
the canvas, RAF and visibility/media-query listeners. The module owns no keys,
timers for page advances, BGM or SFX. Continue still bypasses the whole opening.

Focused executable fixture probe:
`node scripts/qa/runtime/opening-portrait-motion.mjs /tmp/portrait-motion-probe`.
Read its `SUMMARY.md` first. It tests distinct actual canvas pixels, controller
and music-element identity across Enter, held keys/WASD, bounds/fallback, pause,
Skip/completion/abort and disposal. Synthetic colour poses and stubbed audio
methods verify mechanics only. Actual generated art, native shipping playback,
canonical save/reload and listening remain separate required evidence.

### Actual standalone export motion probe

After the final art and runtime are exported, the supervisor can run:

```bash
node scripts/qa/runtime/pokemon-native-motion.mjs \
  --export /absolute/path/to/standalone-game --port 19842 \
  --out /tmp/pokemon-native-motion \
  --canonical /absolute/path/to/canonical-reloaded.json
```

This is an actual compiled `player.html` probe. It serves only the supplied export
on its explicit private localhost port and fails if that port is occupied. It
never starts/restarts a public service, changes project/assets, or writes a save.
`--url` can instead target an existing private standalone player. The probe adds
only the existing `qaInstrumentation` boot flag in the served HTML; original
project, JS and HTML hashes are recorded. A supplied canonical snapshot is compared
read-only; this comparison does not replace a fresh canonical SQLite reload.

Normal New Game waits for the title sequence, then native Enter traverses all
eight confirm pages. Actual pose canvas pixels must yield at least four distinct
frames and a native-resolution WebM clip. Controller, still portrait and BGM
object/track/clock persist across pages. WASD and repeated held Enter must not
restart BGM/current voice. Real media events and playheads are observed without
stubbing playback. A separate browser context checks OS reduced motion, neutral
frame0 and Skip cleanup. Completion must stop the detached pose clock and reach
the original authored start map. Browser/resource errors fail the probe. Audio
listening and artistic approval remain human checks; absent authored narration
is explicitly reported instead of claiming voice playback was verified.

Walking uses clearly reported preparation: after native opening/startup dialogue,
private QA hooks teleport within original authored maps to event-free three-tile
lanes, inject direction into actual Input, and advance normal Phaser updates at
17ms. Collision, movement speed, gait state, sprite selection and project data
are not patched. Actual gait must contain `[0,1,2,1]`, idle must use pattern1, and
all four direction rows must have three distinct native pose pixel frames. Pose
geometry comes from the actual selected Phaser frame, including opaque bounds and
display scale; no 24px/16px sprite width is assumed. This measures runtime gait,
not Emerald source scale fidelity or natural campaign progress. The separately
registered art harness owns source-reference and palette/anchor quality gates.

Default lanes are chosen with the repository's pure collision authority and avoid
authored events. Dynamic NPCs can still block a lane; failures retain frame traces
and a screenshot. `--walk-map`, `--walk-x` and `--walk-y` select explicit original
map corridors. `--opening-only` skips walking and records that reduced scope.
Read `SUMMARY.md` first, then the named screenshots/WebM and output JSON.

## Review includes authored layers

`review_opening` counts real illustration IDs in animatic layers, includes displayed text layers in reading-time hints, and validates their illustration/audio cue references. A six-panel book with four source paintings reports four paintings rather than zero. Native playback and listening remain separate evidence.

The real Pi dogfood runner decodes cinematicWire metadata before constructing its
model baseline, matching editor deserialization. A raw older-host document otherwise
hides the campaign and causes unrelated repair attempts in system tasks.

## Save-path, sprite-state & colour guards (2026-10-16)

- **CSS colour parity:** `parseCssColor` in the shared renderer accepts every CSS colour accepted by the validator (hex 3/4/6/8, rgb[a], hsl[a], black/white/transparent) for `withAlpha`, palette cycling, and caption contrast.
- **Backdrop uniqueness & `set_opening` safety:** Backdrop uniqueness is checked on background writes (so editing other layers cannot deadlock); `set_opening` accepts `composition: { shotId }` and clears stale zero-duration storybook scenes when saving an animatic sequence; `create_opening_animatic_shot` preserves existing layers unless `clearLayers: true`.
- **Sprite states:** `set_opening_sprite_states` wires named states (`normal`/`cracked`, `closed`/`open`, `sheathed`/`drawn`) to sprite-sheet/strip `keys.frame` transitions. `place_opening_charset_actor` accepts bundled `easyrpg|wizarding/charset/*.png` or uploaded `kind: charset`.
- **Build secret boundary:** `scripts/build-electron.mjs` injects OAuth client values only into the Electron main bundle (never preload or browser-bridge) and fails the build if leaked.

## Fallen Star cinematic cold open (2026-10-24)

`src/project/flagship/fallenStarOpening.ts` is the reference for a movie-like opening built only from animatic primitives: six shots, 39 s, cut on the opening theme's bars (`cc0-bgm-rtp-flt-002`, measured 80 BPM — beat 750 ms, first beat 0.05 s; the catalog says 84). Hits (crack, impact, bell) sit on beats; SFX are shot-local `audioCues`, so they stay locked to the picture even when a shot's image load delays its clock. When a non-looping cue starts, the renderer fires `ANIMATIC_CUE_EVENT` (`oprn-animatic-cue`) on the canvas and `cinematicSequence` ducks the sequence music to 0.5 for the cue (held at most 900 ms, 350 ms release, `duckGainAt` from `src/player/audio/fade.ts`). This is the same idea as the battle SE duck (#3923). Measured 2026-10-30 on 마왕 편의점 at true 30 fps timing: gag cues at volume 0.9–1.0 sat −6 to +1.5 dB against the opening theme without it.

- **Parallax sky.** The OPRN night panorama layers (`oprn-pano-night`, `-stars-far`, `-stars-near`) are seamless tiles; `tiled()` lays just enough copies for the camera's whole travel at each depth (`x ∈ [(cmin−240)·p, 480+(cmax−240)·p]`). Ground layers are the existing opening art with only the sky cut out (`town-ground`, `fall-ground`, `scripts/content/fallen-star-opening-cutouts.py` — flood the navy sky from the top edge, keep what connects to the bottom edge; no new pixels).
- **Camera coordinates.** A camera axis is a centre-relative offset only when its value at 0 ms sits inside ±25% of the stage (`|x| ≤ width/4` or `|y| ≤ height/4`); that offset then applies for the whole shot, so a pan that leaves the band does not jump. An axis that starts outside the band is a world coordinate for the whole shot, including while it passes through the centre. The falling-star tilt (y 230→500) is a world pan and stays continuous.
- **Follow cam.** `follow()` converts a desired screen path into world keys by sampling the camera track at 125 ms, so the fireball stays framed while the camera tilts 270 px; trail glows are the same path delayed.
- **Hide the boot stall.** On New Game the real engine boots during the first shot; in the shipped player under swiftshader the first ~2.3 s of the opening freeze. The fall lands in the forest **north** of the town (top treeline of the fall art). The first shot holds black (screen-space fill) until 2.6 s and is three bars long.
- **Crisp pixels per sequence.** Composition field `upscale: 'nearest'` sizes the playback canvas to the largest integer multiple of the stage that fits the displayed box (× devicePixelRatio) and sets `image-rendering: pixelated`, so nearest-sampled art keeps square pixels while text and glows render at that resolution. Default (`smooth`/absent) is unchanged: stage-sized canvas, browser upscale.
- **Skip by tap.** The sequence's skip hint is now a `button` (`data-testid="cinematic-skip"`, `data-play-input-owner="play-ui"` so `installPlayPointerBlocker` lets it through); `pointerup` finishes the sequence as `skipped`, same as Esc. It is visible from the first frame (no delayed fade-in: the hint is re-created every shot, so the old 3 s delay hid it for 3 s of each shot).
- **No black ground at handoff.** `PlayScene.update` returned early while `initialPresentationPending`, so the tile window (`syncRuntimeTileWindow` / `syncTileCulling`) was first built after the cover faded — sprites appeared over a black ground for ~0.6 s. The pending branch now builds the visible tile window (visual only; no time, events or input advance). The first movement after the handoff is the proclamation's authored pan to Valen (`chronoBell.ts`); at 0.7 s it read as a jump, now 1.4 s.
- **Evidence.** `node scripts/qa/runtime/fallen-opening.capture.mjs <play.json> <out> --skip-test` boots the shipped `player.html`, starts a new game and writes `opening.webm`/`opening.mp4` (1x, trimmed to the opening), a timeline JSON, and frames; `--skip-test` taps the skip button in a second boot and checks the map is reached. Playwright video has no audio.

## Title-intro track, silhouettes, meteors (2026-10-25)

- `system.titleIntro` is a second `CinematicSequence` that plays before the title on boot (entry before-title/attract only). Tools take `track: "title-intro"` on `create_opening_animatic_shot`, `configure_opening_entry` and `inspect_opening_timeline`; `configure_title_intro` sets music/enabled/remove. Every other shot tool resolves the shot id across both tracks, so ids must be unique across tracks. Slot `title-intro` in `cinematicWire.ts`.
- Image layers accept `tint: { color, amount? }` (source-atop fill, amount 1 = flat silhouette).
- Particle preset `meteors` draws diagonal streaks as a pure function of time.
- Reference build: `src/project/flagship/astraTitleIntro.ts` (27 s, five beat-aligned shots). Details in `title-opening-effects.md` 「타이틀 앞 인트로 트랙」.

## Assistant v2 opening model tier & zero-generation policy (2026-11-26)

- Single source of truth: `src/ai/v2/request/openingPolicy.ts`.
- **Two-tier model split (`resolveOpeningModelTier`)**:
  - `high`: strictly limited to `Sonnet`, `Opus`, `Fable`, `Astra`, `Neon`, `Carbon`, `Argon` (case-insensitive family match on model ID). Gets full engine-stage (`author_opening_stage`) + multi-layer 2D animatic directing (`create_opening_animatic_shot`, `upsert_opening_layer`, `animate_opening_camera`, `animate_opening_layer`, `set_opening_transition`, `upsert_opening_audio_cue`).
  - `medium`: every other model (Flash, Haiku, Terra, Sol, Luna, DeepSeek, unknown/empty). Excludes `HIGH_ONLY_OPENING_TOOLS` from up-front/offered exposure in `src/ai/v2/tools/toolExposure.ts` and steers to high-reliability routes: 1-scene engine stage (`author_opening_stage`), simple `map-view` / text / backdrop scenes (`set_opening`), or confirm storybook (`make_opening_storybook`).
- **Generative images are optional, never required**:
  - `hasCodexImageAuth` (`scripts/lib/codexImageRuntime.ts`) checks image-provider auth upfront without network calls and passes `canGenerateImages` into `buildV2SystemPrompt` and `PiAssistantV2Env`.
  - When `canGenerateImages === false`, v2 omits `generateImage` on `v2Env`, hides `generate_art` on opening-only runs, and directs the assistant to finish 100% with engine stage (`author_opening_stage`), live `map-view:<mapId>`, bundled seamless panoramas (`oprn-pano-*`) + built-in FX (`shaft`/`glow`/`particles`/`tint`), and typography/storybook.
  - When `canGenerateImages === true`, `generate_art` (`src/ai/v2/tools/verbs/art.ts`) now also supports `target: "opening"` to register 1–2 optional key close-up CG stills (`kind: "backdrop"`) and returns the `resourceId` for `set_opening` or `place_opening_background` without ever blocking finish gates on failure.

## High-level director composer (`compose_opening`) & tool bug fixes (2026-11-27)

- **Why**: Forensic replay of real v2 opening runs showed five tool/renderer traps when models hand-assembled 15–20 low-level pixel-grid calls:
  1. `384×216` + `pixelGrid` shrank the 960×540 viewport to `768×432` (36% wasted black border), quantized full-color CGs to a 64-color (4×4×4) RGB cube, and triggered `lockGridBg` (`openingAnimaticRenderer.ts`), freezing camera motion on full-stage backgrounds.
  2. `animate_opening_camera` emitted an integer-zoom warning even when `pixelGrid` was absent, pushing models toward ugly `zoom: 2` jumps instead of smooth Ken Burns motion (`1.03 → 1.15`).
  3. `argCoerce.ts` wrongly rewrote `author_opening_stage` `beats[i].kind: "say"` into `{ kind: "text", body }`, and unwalkable `startPos` rejected the stage commit repeatedly.
- **Fixes**:
  - **`compose_opening` (`src/editor/tools/openingDirectorTools.ts`)**: Single-call declarative director tool wired to both `high` and `medium` v2 tiers (`V2_UP_FRONT`). Builds Fallen-Star-grade **480×270 full-bleed (`upscale: "smooth"`, NO `pixelGrid`)** animatic sequences from 9 verified templates (`night-sky`, `sunset-sky`, `day-sky`, `cloud-sea`, `mountains`, `sea`, `key-cg`, `map-tour`, `title-card`), 14 FX presets, 6 beat-synced bundled CC0 SFX cues (with automatic BGM ducking), auto-timed bottom-bar captions, and preserves `system.opening.stage`. Works with **zero** generative images and upgrades cleanly when `key-cg` uses a `resourceId` from `generate_art{target:'opening'}`.
  - **`openingAnimaticTools.ts`**: `openingCameraZoomWarning` now only fires when `composition.pixelGrid` is set.
  - **`argCoerce.ts`**: `forkBranches` no longer rewrites `kind: "say"` inside `beats[...]` arrays.
  - **`openingStageTools.ts`**: `author_opening_stage` auto-snaps an unwalkable `draft.startPos` to the nearest walkable tile via `resolveWhere`.
  - **`openingAnimaticRenderer.ts` (crisp native-res canvas + pre-scaled backdrop cache)**: Non-`pixelGrid` playback now sizes the backing canvas to exact display resolution × `dpr` (capped at `1920×1080`) whenever `upscale !== "nearest"` or the integer factor `k < 2` (fixing the `480×270` → `720×405` 1.5× CSS stretch that made captions and CG muddy on 4:3 viewports; `upscale: "nearest"` at `k >= 2` stays byte-identical). Oversized full-frame linear backdrops (e.g. 2.3 MB `1536×1024` generated PNGs) are pre-downscaled once into a cached offscreen canvas (`prescaledBackdrop`) to eliminate per-frame 60 fps CPU downsampling stutter, and non-grid captions/titles add crisp dark outline strokes. `compose_opening` now defaults to `upscale: "smooth"`.
  - **`openingPolicy.ts` & `art.ts` (active CG + style continuity)**: When `canGenerateImages === true`, both `high` and `medium` tiers actively generate 2–4 genre-matching key CGs via `generate_art{target:'opening', prompt, style, referenceResourceId}` (passing shot 1's `resourceId` as `referenceResourceId` forwards `referenceImages` to `codexImageRuntime` so subsequent shots lock the same art style and palette). When `canGenerateImages === false`, v2 finishes 100% without generation. `compose_opening`'s `title-card` without `resourceId` now uses a genre-neutral `mood` (`dark|noir|warm|dusk|bright`) backdrop instead of hardcoding `night-sky` + stars.
