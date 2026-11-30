# CC0 SE Catalog (258 sounds + 41 monster chiptune cues)

The editor's **default sound-effect set**. Read this before touching SE defaults, the sound resource
picker, or anything that resolves a `cc0-se-*` or `cc0-sound-monster-*` resource id.

## Why this exists

Before 2026-08-21 the only sound effects were the 96 EasyRPG RTP wavs
(`public/assets/easyrpg/sound/*.wav`). Unlike the BGM situation, those play directly, but EasyRPG
RTP is CC-BY 4.0 (`public/assets/easyrpg/COPYING`), lacks general UI/foley coverage, and had bare
English labels.

This catalog provides **258 CC0-1.0 sounds** across 9 slot categories with Korean titles and search
tags (Kenney's 5 packs were removed on 2026-10-07 during copyright cleanup per
`src/assets/seCatalog.ts`; the current set consists of 3 OpenGameArt CC0-1.0 packs:
`oga-rpg-pack`, `oga-rpg-sfx`, and `oga-sfx`). For monster-collection projects, an additional
**41-cue original chiptune SFX set** (`cc0-sound-monster-*`) ships as the genre default (see below).

## Facts an agent needs

- **License: CC0-1.0** for all 258 catalog sounds and all 41 monster SFX cues. Attribution is not
  required; provenance is recorded in `public/assets/ATTRIBUTION.md`.
- **The files ARE in this repo** (`public/assets/se/`, ~19.5 MB across `oga-rpg-pack`, `oga-rpg-sfx`,
  and `oga-sfx`; plus `public/assets/monster-sfx/` for the 41 monster cues). There is no CDN module
  or starter-track subset.
- **Files sit in per-pack subdirectories, not flat**, preventing filename collisions across packs.
  `test/seCatalog.test.ts` guards count, id/path uniqueness, file existence, resolver output, id
  registration, category order, and Korean search.
- **EasyRPG RTP SE stays.** The picker lists the catalog first, RTP after (same ordering as BGM), so
  existing `easyrpg-sound-*` references keep resolving without migration.

## Files and ownership

| File | Role |
| --- | --- |
| `src/assets/seCatalogRuntime.ts` | **Generated.** id → `assets/se/...` path. Runtime-only, so editor metadata does not leak into the player bundle. |
| `src/assets/seCatalog.ts` | **Generated (~140 KB).** Editor metadata: Korean title, category, base name, variant, duration, sha256, source, search tags. |
| `src/assets/seCatalogResolver.ts` | Hand-written. id → URL glue for the shared resource resolver. Always a same-origin path. |
| `scripts/se/fetch-se-packs.py` | Downloads source zips, extracts, and records staging inventory (duration/channels/peak/RMS/sha256). |
| `scripts/se/place-se-assets.py` | Copies staging assets into `public/assets/se/` and applies exclusion rules. |
| `scripts/se/build-se-labels.py` | Generates `labels.json` and the local staging audition page. |
| `scripts/se/build-se-catalog.py` | `labels.json` → the two generated TS files. |
| `scripts/se/decode-se-pcm.mjs` | Chromium `decodeAudioData` → staging PCM WAVs (mono 22050 PCM16). |
| `scripts/se/analyze-se-audio.py` | PCM → spectrogram contact sheets and acoustic features (`--blind` hides labels). |
| `scripts/se/cross-check-se.py` | Compares signal-processing readings vs reviewer sheet readings for audition priority. |
| `scripts/se/run-reviewers.sh` + `reviewer-prompt.txt` | Sends blind spectrogram sheets to reviewers under `dist/se-staging/review/`. |
| `scripts/se/accepted-contours.json` | **Generated and tracked.** Pitch contour directions (`상승`/`하강`) that survived cross-check. |
| `test/seCatalog.test.ts` | Guards count, id/path uniqueness, file existence, resolver output, id registration, category order, Korean search. |

Do **not** hand-edit the two generated TS files. Re-run the scripts:

```sh
python scripts/se/fetch-se-packs.py     # --staging defaults to dist/se-staging
python scripts/se/place-se-assets.py
python scripts/se/build-se-labels.py
python scripts/se/build-se-catalog.py
```

These pipeline scripts are Python (rather than Node ES modules) because zip extraction and WAV header
parsing are in the Python standard library with no ffmpeg or extra npm dependencies (note `audioop`
was removed in Python 3.13, so peak/RMS is computed directly in `fetch-se-packs.py`).

## Categories (258 sounds)

Catalog order **is** picker group order; `build-se-labels.py` sorts by `CAT_ORDER` before writing.

| Category | Count |
| --- | --- |
| UI · 커서 · 선택 | 6 |
| UI · 창 · 토글 | 2 |
| UI · 경고 · 알림 | 5 |
| 전투 · 타격 | 21 |
| 전투 · 마법 | 11 |
| 몬스터 · 음성 | 76 |
| 아이템 · 인벤토리 | 39 |
| 문 · 자물쇠 · 상자 | 14 |
| 환경 · 폴리 | 84 |

## Provisional labels and triple cross-check

Labels are derived from **original file names, source-pack folder taxonomy, and measured values
(duration, peak, RMS)** without inventing unverified timbre adjectives. To prioritize human listening,
an optional triple cross-check (`analyze-se-audio.py --blind` + `run-reviewers.sh` + `cross-check-se.py`)
compares signal-processing f0/onset measurements against two blind spectrogram reviewers and flags
contested direction claims at the top of the local staging audition page (`dist/se-staging/`).
Direction requires `|drift| ≥ 3` semitones and voiced ratio `≥ 0.8`. Corrections go into `RULES` in
`build-se-labels.py`, then re-run `build-se-labels.py` and `build-se-catalog.py`.

## How authors reach the sounds

- **Resource picker (`kind: "sound"`)** lists the catalog first, then the old single CC0 tone,
  monster SFX cues, EasyRPG RTP, registered generated resources, project profiles, and uploads.
  Search includes names, raw IDs, independent tags, and the effective description.
- **Event `playAudio` form** consumes `listDatabaseResourceOptions()` directly, exposing all 258
  CC0 sounds plus generated/uploaded sound resources in the same order with tag search. Separate
  **BGM 재생** and **SE 재생** palette entries preserve the selected channel when opened.
- **Preview playback** in the picker uses the shared audio playback path (separate from exported
  player runtime proof; see `openwiki/testing.md`).
- **`searchResources("se", query)`** exposes the catalog to AI tools (`list_resources`), catalog
  before RTP.

## Project sound descriptions

`src/assets/audioResourceCatalog.ts` overlays accepted shared AI analysis drafts from the
editor-only static `audioAiDescriptions.json`, labeled **AI 분석 초안** (`ai-listening`). Missing,
failed, or withheld drafts fall back to title/category/duration/tag-derived defaults
(`descriptionSource: "metadata-derived"`). See `openwiki/bgm-catalog.md` for strict acceptance
criteria and provenance rules. Do not hand-edit `src/assets/seCatalog.ts` to author descriptions.

`Project.audioDescriptions.sound[rawId]` is the only project override store: missing key inherits
the AI draft or derived default; `""` explicitly clears it (`source: "project"`); reset removes the
key. Uploads without trusted description data start empty (`source: "missing"`). Neither upload
`meta` nor `ResourceProfile` stores a duplicate override.

`test/audioResourceCatalog.test.ts` and `test/audioResourceSearchContract.test.ts` cover catalog
identity and effective-description search. Player code uses `src/assets/seCatalogRuntime.ts`, never
the generated editor metadata file.

## Traps

- **Adding an id without registering it breaks project loading, not just audio.**
  `collectResourceIds()` in `src/project/io/resourceReferenceValidation.ts` must include every
  catalog id; `validateOptionalResource` asserts on unknown ids.
- **`matchesKind` needs the `cc0-se-` prefix.** Without it the picker treats a selected catalog
  sound as a kind mismatch and shows "(없음)" when reopened.
- **Do not put catalog metadata in the runtime module.** Merging `seCatalog.ts` (~140 KB) into the
  runtime module pulls editor metadata into the player bundle.
- **Do not add SE files to `src/player/runtimeAssets.json`.** That file is a release integrity
  contract for core runtime assets; audio has never been listed in it.

## Monster-collection default sound set (41 CC0 chiptune SFX cues, 2026-10-16)

A 41-cue set (15 batch 1 + 26 batch 2) of original 4-channel handheld chip-style sounds that serves
as the **default** sound set of a monster-collection project (`system.monsterCollection`,
`battleParty: "monsters"`, or `monsterBattleParty`). Other genres keep their RTP / silent defaults.

### Synthesis pipeline and automatic gate

Argon (`gemini-4-argon-high`) writes a JSON synthesizer patch (pulse 12.5/25/50/75%, triangle,
32-entry 4-bit wave, 7/15-bit LFSR noise, pitch curves, arpeggio, vibrato, echo); deterministic code
renders PCM (4× oversampled, 44.1 kHz).

| Piece | File |
| --- | --- |
| Briefs (role, length window, loudness target, comparison reference) | `scripts/content/monster-sfx/briefs.py` |
| Patch vocabulary + renderer | `scripts/content/monster-sfx/synth.py` |
| Argon authoring loop (stream-only 8318 proxy, validate → render → gate → up to 2 repairs) | `scripts/content/monster-sfx/argon_author.py` |
| Automatic gate and descriptors | `scripts/content/monster-sfx/qa.py` |
| Candidate ranking, OGG rendering, manifest writer (`select`, `render`) | `scripts/content/monster-sfx/build.py` |
| Listening pages (batch 1 / batch 2) | `scripts/content/monster-sfx/listen_page.py`, `listen_page2.py` |
| Optional listening helper / winning patches | `scripts/content/monster-sfx/ear.py`, `scripts/content/monster-sfx/final/` |
| Shipped OGGs + manifest (CC0-1.0) | `public/assets/monster-sfx/` |

Re-run with `OPRN_LIVE_KEY` in env: `argon_author.py --ids <id> --cands 4`, then
`[SFX_SET=2] build.py select` and `build.py render` (batch 2 merges into the existing manifest;
duration cap 6 s). Comparison references live outside the repo under `~/claude-viz/battle-sfx-gba/`
(`MONSTER_SFX_REF_DIR` override) and must never be copied into the repo.

**Automatic gate (re-run on decoded OGG):** mono 16-bit 44.1 kHz, zero clipped samples, peak ≤ −1 dBFS,
|DC| ≤ 0.003, leading silence ≤ 8 ms (12 ms decoded), no inner gap > 140 ms, click-free edges,
per-brief duration and active-RMS levelling (UI ~−24 dBFS, hits ~−17 dBFS), and normalized peak
cross-correlation < 0.55 against comparison references.

### Runtime wiring

All monster-SFX playback is a no-op outside monster projects (`playMonsterSfx` returns `false`).

- `src/assets/monsterSfxAssets.ts`: cue list, IDs `cc0-sound-monster-<cue>`, genre predicate
  `usesMonsterSfxSet`, UI event map. Registered in `CC0_AUDIO_ASSETS` (`license: CC0-1.0`).
- `src/player/monsterSfx.ts`: `playMonsterSfx(project, cue)`, `monsterBattleCue(event, tier)`, preload.
- `battleJuice.playBattleCue`: cursor / confirm / cancel, tiered hits (`BattleCueShape.tier`),
  critical → `hit-super` + `crit`, faint (runs after authored slots, before RTP default).
- `runtimeJuice.emitRuntimeJuice`: default menu / title sounds (`oprnMenuSounds`, title sounds, and
  system overrides still take precedence).
- `battleFieldDom.playCaptureCinematic`: ball throw, shake, capture success, break.
- `battleDom`: level-up cue after victory when `rewards.monsterLevelUps` is non-empty (skips legacy
  second super-effective hit because `hit-super` already strikes twice); `onTimelineEntry` →
  `monsterTimelineCue(entry, states)` handles status (`poison`/`burn`/`paralysis`/`sleep`/`confusion`),
  `stat-up`/`stat-down`, and weather start lines (`WEATHER_START_LINES`).
- `playSceneBattle`: encounter transition sound + `battle-start` 950 ms later.
- `emeraldEvolutionScene`: `evolve-before` / `evolve-during` / `evolve-after`.
- `interpreter/commandCatalog` & map/shop hooks: party-wide `recoverAll` → center-heal jingle;
  `changeItem` (`=`/`+=` > 0) → `item-get`; campaign badge switch → `badge-get`;
  `playSceneEmeraldShop` purchase → `shop-buy`; grass step (`maybeTriggerRandomEncounter`) →
  `walk-grass`; map `transfer` → `door-open` / `gym-door`; fallback dialogue voice → `dialogue-tick`.
- `cc0-sound-monster-hm-*` (`hm-rock-smash`, `hm-cut`, `hm-surf`): shipped as Play SE IDs for
  authored HM events (no dedicated field-move engine event).
- `webExportAssets.collectProjectStrings`: bundles all cue IDs into web exports for monster projects.

Open gaps: `hit-heal` / `miss` / `defend` / `escape` cues and per-character dialogue tick settings.
Human ear audition remains authoritative over automated listening helpers.
