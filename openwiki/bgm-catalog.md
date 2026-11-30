> 저장소 전환 안내(2026-09-21): 아래 옛 원격 DB·설정·명령은 과거 기록이다. 현재 저장·이관 지침은 [프로젝트 저장 전환](storage-retirement.md)과 AGENTS를 따른다.

# CC0 BGM Catalog (281 tracks)

The editor's **default BGM set**. Read this before touching audio defaults, the music resource
picker, or anything that resolves a `cc0-bgm-*` resource id.

## Why this exists

Before 2026-08-21 the project had exactly five browser-playable BGM tracks
(`public/assets/cc0/audio/bgm/*`, OpenGameArt CC0). Everything else registered as "music" was
EasyRPG RTP `.mid`, which `HTMLAudioElement` cannot play — so those 30 entries were silent
placeholders. Five tracks across dozens of scene types forces the author to reuse the same cue
everywhere.

This catalog is 281 instrumental CC0 tracks (11h 32m) organised by *scene category*, so a
map/battle/menu can each get a fitting cue without the author sourcing music themselves.

## Facts an agent needs

- **License: CC0-1.0.** All tracks are vocal-free original compositions. Attribution is not
  required; it is recorded in `public/assets/ATTRIBUTION.md` so provenance stays re-verifiable.
- **The complete audio is distributed as a GitHub Release pack**, not in ordinary Git.
  The 281 files total 1,303,934,164 bytes (1.304 GB / 1.214 GiB). The public `bgm-v1`
  release and committed `assets/bgm-release-v1.json` pin the exact bytes. DigitalOcean
  remains the producer's source and an optional explicit streaming override.
- **Exception — three starter tracks are committed** (`public/assets/cc0/audio/catalog/`, ~10MB).
  The default map/battle BGM and a **new project's** title BGM (`cc0-bgm-rtp-ttl-001`) point at
  starter tracks (owner decision 2026-11-24 — a silent title read as "the default BGM doesn't play").
  Saved projects keep whatever they stored, including a title the author deliberately left empty.
  `.gitignore` ignores the catalog directory except those three files.
- 273 MP3 (962,377,084 bytes) + 8 WAV (341,557,080 bytes). Original audio bytes and codecs
  are preserved in the release; there is no transcoding.
- 266 tracks are seamless loop masters; 15 have fade-in/out and will show a seam when looped.
  `isSeamlessLoopTrack(resourceId)` answers this.

## Files and ownership

| File | Role |
| --- | --- |
| `src/assets/bgmCatalogRuntime.ts` | **Generated.** id → file name + loop flag. Runtime-only, so editor metadata does not leak into the player bundle. |
| `src/assets/bgmCatalog.ts` | **Generated.** Editor metadata: title, category, BPM, musical key, sha256, creative brief, search tags. |
| `src/assets/bgmCdn.ts` | Builds the playback URL. `VITE_BGM_CDN_BASE` + `rpg-zzu/bgm/v1/` prefix, else same-origin local fallback. |
| `src/assets/bgmCatalogResolver.ts` | id → URL glue used by the shared resource resolver. |
| `src/assets/bgmStarterTracks.ts` | Hand-written. The three ids whose files are committed. |
| `scripts/fetch-bgm-catalog.mjs` | Downloads the catalog + audio into a staging directory, verifies sha256. |
| `scripts/build-bgm-catalog.mjs` | Staging raw catalog JSON → the two generated TS files. |
| `scripts/upload-bgm-to-spaces.mjs` | Uploads staging audio to DigitalOcean Spaces (SigV4, no SDK). |
| `scripts/build-bgm-release.mts` | Maintainer command: verified CDN cache → deterministic tar, manifest and checksums. |
| `scripts/install-bgm.mjs` | Node 24 CLI: public-release/manual install and offline verification. |
| `scripts/lib/bgm-release.mjs` | Strict manifest, streaming hashes, safe archive installation and cancellation. |
| `assets/bgm-release-v1.json` | Committed installer trust manifest: archive identity and all 281 actual file hashes. |
| `test/bgmReleasePack.test.mjs` | Real tar/filesystem/HTTP tests: roundtrip, corruption, links, locks, cancellation and final verification. |

Do **not** hand-edit the two generated files. Re-run the scripts.

## Release pack installation (2026-09-07)

After `npm ci`, run `npm run bgm:install`, then `npm run bgm:verify`. The repository
`MovieHolic-Plex/OpenRPGMaker` and the `bgm-v1` release are public. Installation downloads
`rpg-zzu-bgm-v1.tar` over HTTPS and checks the committed size and SHA-256. It tries
`https://github.com/MovieHolic-Plex/OpenRPGMaker/releases/download/bgm-v1/rpg-zzu-bgm-v1.tar`
first. That browser URL can return 404 even though the release page lists the file; the
installer then requests the public API asset (`Accept: application/octet-stream`) and follows
the redirect only to GitHub release hosts. `gh release download` runs only if both anonymous
channels refuse. No token is passed in arguments or exposed to the browser. To install from a
file saved out of band, download `rpg-zzu-bgm-v1.tar` from
<https://github.com/MovieHolic-Plex/OpenRPGMaker/releases/tag/bgm-v1> and run:

```sh
npm run bgm:install -- --archive "/path/rpg-zzu-bgm-v1.tar"
```

The manual path needs no network after dependencies/archive are available. Optional
`--root "/path/checkout"` selects the destination; trust always comes from the installer's
own committed manifest, not the destination or an arbitrary CLI manifest. No install hook,
launcher download, credential setup change or runtime resolver change is involved.
Allow at least 5 GB free space. Node 24 is required; no system tar or Bun is needed by users.

All archive/file hashes are checked; only allowlisted regular files are accepted. Staging and
an exclusive lock sit next to `catalog/`; destination symlinks are refused. Existing matching
files and unrelated files are preserved. All staged files are checked before promotion, and
the complete destination is checked before success. Promotion is atomic **per file**, not a
whole-directory transaction: rerun after a late I/O failure to finish/repair the installation.
Ctrl-C/termination clean owned staging and locks. After forced termination, remove a stale
`.bgm-install.lock` only after confirming no installation is active.

An already verified complete installation returns without a download. To use the installed
audio, leave `VITE_BGM_CDN_BASE` unset: an explicit CDN still wins. Restart dev after env
changes. Install before `npm run build` or web export so portable/static output contains the
pack. Vite dev/preview can also discover and serve a later install without rebuilding (below).
Offline audio does not imply offline AI.

## In-editor installation and live inventory (2026-09-09)

The shared music resource picker (`databaseResourcePickerDialog.ts`) mounts
`bgmInstallBanner.ts`. Sound/graphics pickers do not install this music-only pack. The banner
fetches `/api/bgm/status`; static hosts returning HTML/404 omit it. `bgmInstallPlugin`, wired
in `vite.config.ts`, mounts the same endpoint in dev and preview:

- `POST /api/bgm/install` reserves one job synchronously, before loading the trusted manifest,
  and returns 202. Concurrent POSTs return 409, including during that first manifest read.
  Every accepted job goes through the existing `installRelease` digest checks; a file count
  is never a reason to report a verified complete install or bypass repair. A verified rerun
  remains offline through the installer itself. Errors appear in status; DELETE aborts the
  reserved/running job without reporting cancellation as an install failure.
- Loopback addresses are allowed by default. Remote use requires server-only
  `OPRN_BGM_INSTALL_REMOTE=1` and a restart. The plugin uses Vite `loadEnv` with resolved
  mode/envDir, including preview; `.env.local` values are not automatically in `process.env`.
  Forwarded request headers cannot opt a client in. This is a host-wide permission, not user
  authentication; enable it only on a trusted editor network. The anonymous download sends no
  token. The gh fallback, if it runs, keeps credentials in the server's own gh store.
- Status is lightweight nonempty-file inventory plus job/progress/error facts, not an offline
  digest audit (`npm run bgm:verify` owns that). The build-time installed filenames only seed
  `installedBgm.ts`. Both installation polling and the initial fetch on every picker opening
  apply live inventory. The initial fetch rebuilds the picker rows before removing a completed
  banner, so installation while the dialog was closed does not strand the old catalog.
- Preview's `audioDeliveryPlugin` serves catalog files missing from dist directly from public.
  The fallback is catalog-only, preserves GET/HEAD and byte/suffix ranges (206), emits 416 with
  `Content-Range: bytes */<size>` for unsatisfiable ranges, and keeps missing media out of SPA
  fallback. Other assets and normal dist delivery still use Vite's existing static handling.
  Pure static deployments/exports still need installation before build/export.

Focused regressions: `bgmInstallEndpoint`, `bgmInstallBanner`, `bgmInstallClient`,
`bgmCatalogDir`, `installedBgmRuntime`, `audioDeliveryHttp`, and `bgmReleasePack`. Endpoint
completion tests await the injected install promise's settlement; cold-manifest contention
uses explicit request/manifest gates, and picker refresh awaits a DOM mutation signal.
No fixed settling sleeps are needed. This workflow does not change project defaults,
resource IDs, saved references, Image2 routing, new-project allocation, or review contracts.

## Producing and publishing the pinned pack

```sh
npm run bgm:pack
```

The producer downloads at most four tracks concurrently to `artifacts/bgm-release/cache/`,
verifies catalog sizes and the 221 known upstream digests, and computes actual digests for
the 60 tracks without upstream hashes. These 60 are pinned observed bytes, not independently
upstream-verified content. It emits:

- `artifacts/bgm-release/rpg-zzu-bgm-v1.tar` (uncompressed, sorted entries, fixed metadata)
- release manifest JSON (identical to `assets/bgm-release-v1.json`)
- `artifacts/bgm-release/SHA256SUMS`

The committed manifest makes a different v1 rebuild fail. Keep original codecs/filenames and
do not overwrite a published v1. A changed catalog requires a new version and corresponding
installer manifest contract. The tar dependency is for cross-platform Node extraction, not
the browser bundle. `vite-node` runs the maintainer's TypeScript catalog imports.

After tests, real installation/playback and production build pass, commit source/manifest/docs,
push the verified commit, then create a **non-latest draft** release targeting that commit.
Upload all three assets, verify GitHub's uploaded asset digest/size, and publish the draft.
Download the published pack through the public HTTPS path and verify all 281 installed
files. Do not put the tar or downloaded audio in ordinary Git. CC0 provenance remains in
`public/assets/ATTRIBUTION.md` and the manifest.

## Regenerating

```sh
node scripts/fetch-bgm-catalog.mjs  --password <approval password> --out <staging>
node scripts/build-bgm-catalog.mjs  --staging <staging>
node scripts/upload-bgm-to-spaces.mjs --staging <staging>      # needs DO_SPACES_* credentials
```

`fetch` is re-runnable: existing files with a matching sha256 are skipped.

### sha256 caveat

221 tracks carry a real hash and were verified byte-for-byte. The other 60
(`expansion-eighty-five` / `completion-one-fifteen` releases) have the literal string
`"release-manifest"` in the upstream `sha256` field instead of a hash. `expectedSha256()` in the
fetch script treats any non-64-hex value as "no hash available" and records the locally computed
hash instead — otherwise 60 perfectly good files report as corrupt and the script exits 1.

## CDN wiring

```
VITE_BGM_CDN_BASE=https://cheapcdn.sgp1.cdn.digitaloceanspaces.com
```

- Live configuration: Space `cheapcdn`, region `sgp1`. Credentials live in the team Notion page
  「각종 환경 변수들 (DO, IP 등)」 and are mirrored into the gitignored `.env.local`. The script
  accepts either `DO_SPACES_KEY`/`DO_SPACES_SECRET` or the org's
  `DO_SPACES_ACCESS_KEY`/`DO_SPACES_SECRET_KEY` names.
- Object keys are `rpg-zzu/bgm/v1/<original file name>`. **The Space is shared** — the tiot image
  CDN uses `tiot/images/`, so the `rpg-zzu/` prefix is what keeps this project from writing over
  someone else's keys. `BGM_CDN_PREFIX` in `bgmCdn.ts` and `KEY_PREFIX` in the upload script must
  stay in sync — a mismatch 404s all 281 tracks.
- Unset (or a non-`http(s)` value) uses `/assets/cc0/audio/catalog/<file>`, including the
  installed release pack. `audioDeliveryPlugin` returns real missing-media 404s in Vite
  dev and preview before SPA fallback. A path that is in `assets/bgm-release-v1.json` and is
  not on disk is fetched once from the public per-track CDN, checked (size and SHA-256), and
  served from the OS temp catalog cache — the same check as the desktop app. Files that are
  not in the manifest still 404 and do not touch the network. Other deployment hosts must keep the same rule.
- Vite snapshots installed, nonempty pack filenames at startup/build into the existing
  shared editor catalog. Without a CDN, only installed pack entries are advertised in
  pickers/search; the three starters remain available on a normal checkout. Install the
  existing Release pack and reopen the music picker to refresh the live catalog in dev/preview;
  static deployments need a rebuild. No runtime IDs, saved references, generated catalogs,
  or project descriptions are deleted. Headless metadata
  tools without a deployment snapshot still enumerate the complete catalog. Legacy MIDI
  remains explicitly non-playable inspection metadata, not advertised playable audio.
- Upload sets `x-amz-acl: public-read` and `Cache-Control: immutable` (file names carry a content
  hash, so they are never rewritten in place).
- Credentials (`DO_SPACES_KEY/SECRET/BUCKET/REGION`) are non-`VITE` — they are never inlined into
  the client bundle. Keep them in `.env.local`.

## Desktop app and baked demos (2026-10-27)

The desktop app ships without the pack. Before this, Fallen Star played 3 of its 27 tracks there, Shitamachi 5 of 8 and First Love 6 of 12.

- `bake:demos` (`scripts/content/bake-flagship-demos.mts`) copies every catalog track the baked demos reference into `<out>/assets/cc0/audio/catalog/`. It takes the file from `public/` when it is installed and the SHA-256 matches. Otherwise it downloads that one file from the per-track public CDN (`RELEASE.cdn`) and checks the hash. The demos therefore play offline.
- Desktop `app://` requests for a catalog file that is not in the app go to `electron/main/bgmOnDemand.ts`. It downloads the file once from the same CDN, checks the size and SHA-256 against `assets/bgm-release-v1.json`, and caches it in `<userData>/bgm-catalog/`. The renderer always uses the local path. Browser dev and preview use that same download from `scripts/lib/audioDelivery.ts`, cached under the OS temp directory instead of the repo.
- Desktop renderer builds set `OPRN_ASSUME_ALL_BGM_INSTALLED=1`, so the editor and the assistant treat all 281 tracks as usable (`desktop-release.yml`, `release-desktop.mjs`).

## How authors reach the tracks

- **Map properties → BGM tab → 지정 곡.** This used to be a bare resource-id text field; with 281
  tracks that is unusable, so it now opens the shared resource picker through
  `map-bgm-resource-set`; `map-bgm-resource` displays the current resource name.
- **Resource picker (`kind: "music"`)** lists the catalog first, then the older CC0 five, then
  EasyRPG, registered generated resources, project profiles and uploads. Search uses the effective
  project description alongside names, IDs and independent tags. The selected resource displays
  its description and source; preview playback remains available.
- **Unsupported MIDI authoring (issue 693 R2):** shared music/sound picker rows and confirmation,
  the shared hidden ID input, and native/M2 event audio dropdowns reject MIDI using the existing
  `audioPlayback` resolver. Legacy rows/selected descriptions remain visible; opening, searching,
  or cancelling does not replace the saved ID. The command dialog can retain an unchanged legacy
  command, but cannot newly select MIDI. Supported audio and explicit clearing remain available.
  Catalog enumeration, resource IDs, load repair and persistence are unchanged. Native proof:
  `scripts/qa/issue693-midi-authoring.mjs`.
  From the assigned worktree, use separate terminals (no remote content writes):

  ```sh
  mkdir -p /dev/shm/rpg-zzu-issue693-audio-r2/{tmp,vite}
  TMPDIR=/dev/shm/rpg-zzu-issue693-audio-r2/tmp DEV_SERVER_PORT=38422 DEV_SERVER_NO_TLS=1 VITE_BGM_CDN_BASE='' VITE_CACHE_DIR=/dev/shm/rpg-zzu-issue693-audio-r2/vite node node_modules/vite/bin/vite.js --configLoader runner --host 127.0.0.1 --port 38422 --strictPort
  # Second terminal: native Firefox; JSON and screenshots stay in owned /dev/shm.
  TMPDIR=/dev/shm/rpg-zzu-issue693-audio-r2/tmp VITE_CACHE_DIR=/dev/shm/rpg-zzu-issue693-audio-r2/vite node scripts/qa/issue693-midi-authoring.mjs
  ```

- **AI 곡 고르기 (`recommend_bgm`, 2026-09-17):** 분위기/장면 질의 → 후보 10개(기본, 최대 20) + 전체 설명 1호출 읽기 툴. 제목만 보고 1등을 집는 버릇을 끊기 위해 `list_resources`(240자 잘림)+`get_audio_resource` N번을 하나로 합쳤다. 검색 0건은 빈 목록(엉뚱한 1등 금지). 시스템 프롬프트 RESOURCE_HINT가 BGM은 이 툴로 고르게 안내.
- **전투곡 장면 (`scene:battle|boss`, 2026-11-26):** OPRN BGM 8곡은 이름에 「전투·보스」가 없어 이름 바늘로 못 찾았다(후보 2곡). `oprnBgmAssets.ts` 의 곡마다 `scenes`(battle|boss)와 `brief`(분위기·어울리는 지역)를 들고, `recommend_bgm` 의 장면 판정과 곡 목록 설명이 그것을 읽는다. 「전투 전 마지막 확인」 같은 이름 오탐(승리·종료·전투 전·준비)은 뺀다. 전투 장면은 다른 맵의 `battleBgmResourceId` 로 이미 쓰는 곡을 뒤로 민다. 회귀: `test/recommendBgmBattleScene.test.ts`.
- **지역·보스별 출하 전투곡 (2026-11-26):** `shipLookDefaults.fillBattleBgm` 이 프로젝트 전투곡(보스곡 제외, 같은 점수는 이야기 글 해시로 갈라 곡 하나로 쏠리지 않게)을 고른 뒤 `shipBattleMusic.fillRegionBattleBgm` 이 전투가 나는 맵이 둘 이상일 때 맵마다 `battleBgmResourceId` 를 건다(숲·눈·던전·사막은 `oprnBgmAssets` brief 에 맞는 곡, 모르는 지역은 맵 id 해시로 곡 목록을 돌려 씀). 이름·이벤트에 보스로 보이는 부대(`looksLikeBoss`)의 전투는 `set_game_audio role:boss` 와 같은 `setBossBattleMusic` 으로 보스곡(`마왕·최종` 이름은 최종 보스곡)을 감싼다. 저작자가 이미 건 맵 전투곡·보스 cue 는 건드리지 않고, 프로젝트 전투곡이 편집기 기본일 때 한 번만 돈다. 런타임은 원래 이벤트 덮어쓰기 > 맵 > 프로젝트 순으로 읽는다(`mapMusic.resolveBattleBgmResourceId`). 회귀: `test/shipBattleMusic.test.ts`.
- **`searchResources("bgm", query)`** exposes the same catalog to AI tools (`list_resources`).
- **Default project**: map and battle BGM point at starter catalog tracks. A **new project**
  (`defaultSystem(true)` → `newProjectTitleScreenSettings()`, reached by `createBlankProject` and
  `createEmptyToolProject`) also gets the starter title BGM plus title menu SE `cursor =
  cc0-se-orp-interface-interface1`, `confirm = ...interface2`, `cancel = ...interface6`
  (`STARTER_TITLE_SE_IDS`, committed under `public/assets/se/oga-rpg-pack/interface/`).
  `defaultSystem()` / `defaultTitleScreenSettings()` stay silent on purpose: they are the baseline
  for legacy-document migration and `normalizeSystemRecords`, so filling them would overwrite the
  blank slots of already-saved projects. Demo/bundled project data is not touched.
  `legacyAudioRepair.ts` also repairs
  unplayable `.mid` references to the starter tracks — it must only ever target starter ids,
  because a CDN-only replacement would leave CDN-less environments silent again.

## Project audio descriptions

`src/assets/audioResourceCatalog.ts` owns the shared editor metadata view through
`listAudioResources(kind, project)`. Each entry has a raw `id`, `kind`, `name`, `tags`,
`description` and `descriptionSource`. Built-ins come first, followed by registered generated
resources, profiles and uploads. Entries are deduplicated by kind/raw ID; an upload's explicit
kind and name take precedence over its matching profile.

- Shared defaults first use the editor-only AI draft overlay described below. Without an
  accepted draft, BGM reuses `BGM_CATALOG[].brief` unchanged with source `catalog-brief`:
  creative briefs, not listening reports. Don't edit generated `src/assets/bgmCatalog.ts`.
- `Project.audioDescriptions.music[rawId]` overrides the effective default. No key means inherit; `""`
  means intentionally empty, with source `project`; reset removes the key. Even a value equal
  to the current default remains an explicit override. Reset returns the AI draft if present,
  otherwise the original metadata; clearing never exposes a hidden draft in search.
- Other source values are `metadata-derived` and `missing`. Generated/uploaded entries without
  trusted description data start empty; their filenames aren't invented listening evidence.
- Search uses the effective description, not a hidden copy of an overridden or cleared brief.
  Independent catalog tags remain searchable. Reading the catalog doesn't backfill projects,
  register orphan IDs or make legacy MIDI playable.

The Resource Manager, shared music picker, audio test dialog, normal/M2 event audio forms,
command previews, AI resource search and event prompt projection share this metadata contract.
See `openwiki/editor-workflows-misc.md` for surface ownership and
`openwiki/editor-ai-tools.md` for tool pagination and prompt limits.
`test/audioResourceCatalog.test.ts` and `test/audioResourceSearchContract.test.ts` cover the
shared catalog and effective-description search.

This feature doesn't change asset bytes, codecs, URLs, licenses, resource IDs or automatic
scene BGM selection. Keep metadata out of the player dependency graph; runtime playback
continues to use `src/assets/bgmCatalogRuntime.ts`.

### Shared AI analysis drafts (2026-09-08)

`src/assets/audioAiDescriptions.ts` statically imports `audioAiDescriptions.json` inside
the editor metadata graph. `listAudioResources` stays synchronous: project own value (including
empty) > accepted AI draft > original metadata. The overlay changes only description/source,
not IDs, kind partitions, labels, tags, ordering, playback or project storage. Do not import
this provider or JSON from runtime/player or persistence modules, or introduce a public fetch
and loading race. Character count is not a UTF-8 byte-size measurement.

The source token is `ai-listening`; every shared UI source label says **AI 분석 초안**.
These are unverified model outputs, not verified acoustic facts. Instrument, vocal, timing,
frequency and other numeric claims are AI assertions, not independent measurements.
JSON entries retain model, review state and evidence reference; most are
`gemini-3.8-flash-high`, not Pro. Acceptance requires `status === "ok"`,
`result.audio_available === true` and a nonblank description of at most 4,000 UTF-16 units.
Missing audio flags are never success. Invalid/no-audio/failed/missing drafts leave metadata
alone. The provider looks up only already-enumerated IDs; it cannot register orphan IDs.

- Three vocal-claim BGM drafts remain withheld: `cc0-bgm-rtp-lft-001`,
  `cc0-bgm-rtp-rad-001`, `cc0-bgm-rtp-prx-006`. They retain creative briefs.
- Vanguard (`cc0-bgm-rtp-btl-001`) replaces the rejected Flash analysis with the supplied
  Gemini 3.1 Pro draft after human correction removing its voice claim. The user preferred
  this sound description; that does not independently verify every instrument. The original
  independent command used `gemini-3.1-pro-high` (confirmed by lead); no timestamp is invented.
- Slime8, carpet003 and ice9 replace original no-audio records with explicitly approved
  `gemini-3.1-pro-high` recovery drafts, still unverified.
- Interface1 restores the original successful Flash smoke description verbatim from the prior
  smoke transcript; two later Pro attempts reported no audio and are not treated as successful
  analyses.
- Thirty MIDI failures retain metadata; no MIDI playback capability was added.

The JSON records exclusions separately from accepted replacements (historical 2026-09-08 batch:
278 catalog BGM, catalog SE, and built-in audio drafts; 30 MIDI and the three withheld BGM keep
fallback metadata). Tests compare effective values with shipped data rather than pinning prose;
unmocked audio-description tests verify integration, search, source DOM, override/clear/reset,
kind isolation, strict acceptance, and absence from project serialization.

## Traps

- **Adding a track id without registering it breaks project loading, not just audio.**
  `collectResourceIds()` in `src/project/io/resourceReferenceValidation.ts` must include every
  catalog id; `validateOptionalResource` asserts on unknown ids, so a project referencing an
  unregistered track fails to deserialize entirely.
- **Do not put catalog metadata in the runtime module.** The 228KB metadata file reaches the player
  bundle through the resource resolver if the two are merged. The split exists for that reason.
- **Do not point defaults at non-starter tracks** without also committing the audio and updating
  `bgmStarterTracks.ts` — every default id must be a starter id whose file exists under `public/`.
- Tests must resolve local paths via `bgmTrackUrl(fileName, {})` (explicit empty env). Reading the
  ambient env makes the suite fail on any machine with `VITE_BGM_CDN_BASE` set.

OUT-002 playback/delivery regression (2026-09-08): Test Play unlocks the shared engine
synchronously in its shell-opening gesture, before persistence/paint awaits. Capture-phase
unlock listeners also work when runtime input stops bubbling. `NotAllowedError` retains
only live tracks for the next gesture; native media errors and other play rejections warn
with recovery guidance and release the failed track, permitting same-ID retries. Stopping
or replacing a track cannot resurrect it via an outstanding rejection. Supported saved
WAV MIME aliases (`x-wav`, `wave`, `vnd.wave`) and `audio/mp3` normalize at resolution,
without changing project data or payload bytes. The PWA v2 cache bypasses Range requests
entirely: the network owns 206/416 even after a full response is cached; partial responses
are never cached. Offline range playback is not promised.

Focused tests: `audioConnectivity`, `audioInventoryDelivery`, `audioDeliveryHttp`,
`testPlayRunControls`. Reproducible real-browser proof: with this worktree's strict-port
Vite running, `node scripts/qa/issue693-audio.mjs` (default origin `127.0.0.1:38422`,
`AUDIO_QA_URL`/`AUDIO_QA_OUT` overrides). Chromium tests cold/warm/suffix/416 SW ranges
and 404s; Firefox opens the actual local-only sample adventure, checks its first Test Play
click via native engine-owned `playing`, compares picker inventory, fetches and decodes
all advertised playable BGM, exercises native missing-media failure and a WAV MIME alias,
and captures 1440x900/1024x768. No media play/fetch mocking or remote content mutation.

## 후보가 없는 오프닝의 원곡 (2026-10-04)

`generate_original_bgm`은 카탈로그를 바꾸지 않는다. 조수가 후보 설명을 비교한 뒤 직접 악보를
작성하고 `src/assets/originalMusic.ts`로 stereo WAV를 합성하여 현재 프로젝트 music 리소스에 등록한다.
범위·정본 저장·재생 근거·음악 모델과의 구분은 [타이틀 오프닝 효과](title-opening-effects.md)의
「스토리보드·독립 그림 모션·원곡 BGM」 절을 따른다. 카탈로그를 들었다고 거짓 청취 증거를 쓰지 않는다.

## 맵 OST·키 입력 효과음의 직접 저작 (2026-10-05)

- `generate_original_bgm`은 맵/타이틀/오프닝/전투 공통이다. 원곡 요청은 검색 없이 직접 작곡한다. 악기는 piano/bell/strings/bass/flute/pluck/drum. 기존 생성물을 새 오디오 모델이 만들었다고 설명하지 않는다: 조수 악보+내장 합성 WAV다.
- 맵은 `score.loop:true`로 작성한다. 끝 음의 release와 유한 순환 room tap을 첫 주기로 접고 전체 fade를 생략한다. 기본 false는 기존 오프닝 시작/끝 fade를 보존한다. 4/4·90초·512음표 한계는 같다.
- `generate_original_se`는 20ms~5초, 1~8층 wave/sweep/envelope/pan 패치로 stereo WAV를 만든다. UI는 조용한 30~100ms 커서와 짧은 서로 다른 확정/취소를 권한다. `set_title_screen.sounds`와 image `direction.soundResourceId`/컷신 se에 실제 연결한다. 생성 성공은 청취 증거가 아니다.
- `get_soundtrack`은 맵 상속을 실제 `project/mapMusic.ts` 해석기로 계산해 유효 음악과 사용처를 돌려준다. `recommend_bgm`도 `usedOnMaps`를 보이고 동점에서 미사용 곡을 먼저 준다. 맵 생성 자동 선택은 임시값이며 조수 안내/모험 선노출 도구가 장소별 음악 변주·효과음 저작을 요청한다.
- 같은 곡 반복 원인: 이 작업의 실제 정본 서재는 BGM 미지정으로 system 기본 `cc0-bgm-rtp-fld-003`을 상속했고 기억의 길도 그 id를 명시했다. 기존 작곡 안내는 오프닝 전용이었다. 카탈로그 설치가 작은 환경에서는 자동 선택 후보도 제한된다. 무관한 맵에 같은 기본 곡을 반복하는 것은 완료 기준이 아니다.
- 원곡/효과음은 기존 uploaded music/sound+audioDescriptions 경로로 저장·내보낸다. 별도 음악 서버/계정은 필요 없다. 품질 범위는 합성 악기 연주이며 보컬/실제 오케스트라 녹음은 지원하지 않는다.

## Original symbolic music authoring (`compose_music`)

The assistant can compose PCM WAV directly rather than only selecting a catalog track.
`src/project/musicScore.ts` validates and renders an original score: quarter-note beat offsets,
note lengths, MIDI pitch, velocity, gain, and stereo pan across 10 voices (pulse, triangle, flute,
pad, bell, and synthetic percussion). This is local instrumental synthesis, not studio
orchestration or vocal synthesis.

- **Tools (`src/editor/tools/musicAuthoringTools.ts`):** `get_music_composer`, `compose_music`,
  `get_music_score`, `set_game_audio`.
- **Resource IDs & format:** IDs use the `composed_music_` prefix to avoid packaged resolver
  precedence; replacing an existing ID requires explicit `replace: true`. Output is stereo
  PCM16 / 22050 Hz WAV, peak-normalized to 0.78. Stored score metadata includes actual WAV SHA-256
  (reads reject stale bytes); generic resource replacement/deletion invalidates score provenance.
- **Bounds & loop behavior:** max 8 tracks, 2048 notes, 24 simultaneous voices (including release
  tails), 90 seconds, 32 scores, and 48 MB total generated WAV bytes. Silent tracks/notes are
  skipped; percussion uses onset/end envelopes. Loop release tails wrap; reported `joinStep` is a
  measurement, not a guarantee of seamless browser looping.
- **Audio bindings:** `set_game_audio` validates kind, resolver, supported audio MIME/header,
  targets, and role before mutation (MIDI, empty uploads, and orphan profiles are rejected).
  Supported roles: `title`, `opening`, `field-default`, `battle-default`, `victory`, `defeat`,
  `cursor`, `confirm`, `cancel`, `maps`. Menu cues live in `meta.oprnMenuSounds` and `runtimeJuice`
  resolves them with existing session override precedence; trainer-event/M2 battle cues still
  override the battle default until authored directly.
- **Evidence boundary:** Pi tool replies carry score data and numeric measurements, not audible
  model input. Never claim to have heard a score; humans audition registered WAVs in the editor
  picker or exported player.
