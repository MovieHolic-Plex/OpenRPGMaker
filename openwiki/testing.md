# Testing

## CI-only local runner policy & local iteration (2026-11-20)

Vitest, Playwright, and `npm run gates` run in GitHub CI. Running `npm test`, `npm run test:parity`, `npm run test:e2e`, or `npm run gates` locally exits 1 before the suite starts via `scripts/lib/ciOnlyTests.mjs` (`vitest.config.ts`, `playwright.config.ts`, `scripts/verify-gates.mjs`). Only pass `OPRN_LOCAL_TESTS=1` when the user explicitly requests a local test run in the current session.

- `npm run typecheck:app` — runs locally and reuses `.cache/typecheck-app.tsbuildinfo`. Full `npm run typecheck` checks `test/` too and has pre-existing baseline failures, so use `typecheck:app` as the source gate.
- `npm run test:node` — runs `node:test` locally by discovering `test/**/*.test.mjs` through `scripts/run-node-tests.mjs` (never hardcode the file list).
- When explicitly asked to run a focused unit test locally:

```sh
npm run typecheck:app
OPRN_LOCAL_TESTS=1 npm run test:unit -- test/smallTaskHistory.test.ts
```

`test:unit` runs the specified file with the default Vitest suite config and 1 worker, caching under `.cache/vitest/`.

## PR 판정 = ci-fast(pull_request), 머지 = scripts/merge-pr.mjs, ci-full = 밤 1회 cron + 릴리스 전 (2026-11-24)

- `ci-fast` runs on `push` (main/release) and `pull_request` (→ main) with three independent jobs: `fast` (AI worker bundle, character harness, `typecheck:app`, app build), `fast-parity` (2 shards via `vitest --shard`, 60s per-test timeout), and `fast-static` (jp_city pin, `typecheck:electron-store`, barrels, runner policy contract, runtime assets, CSS ratchet, openwiki index).
- **Runner placement (2026-11-24):** All heavy CI jobs (`ci-fast`, `ci-full` static+tests, `ci-vitest-files`, manual parity) run on GitHub hosted `ubuntu-latest`. Self-hosted `mdc2` only runs `desktop-release` (30GB disk check + Electron/demo caches). Hosted concurrency cap is 20 (`ci-full` uses 24 shards / `max-parallel: 12`, leaving headroom for PR `ci-fast`).
- **Owner Mac runner (2026-12-16):** `macbookair-ci` (labels `self-hosted, macOS, ARM64, mac-owner`) is the owner's MacBook Air. The runner runs as the hidden standard user `ci` (own group `ci`, not admin, no access to the owner's home) via `/Library/LaunchDaemons/com.openrpgmaker.actions-runner.plist`; Node 24 lives in `/Users/ci/.local/node`. A job may target it only with a static `runs-on` list of those labels **and** a job `if:` that starts with `contains(fromJSON('[...]'), github.event_name)` listing only `push`/`workflow_dispatch`/`schedule` (no `||`); `scripts/check-self-hosted-workflows.mjs` enforces this, so fork PRs, `pull_request_target` and `issue_comment` never reach it. `mac-onboarding.yml` uses hosted `macos-latest` for PRs and the owner Mac for `main` pushes and manual runs; shared steps live in `.github/actions/mac-onboarding`.
- **Merge helper:** Merge only via `node scripts/merge-pr.mjs <PR#>` — requires `fast`, `fast-static`, and all `fast-parity` shards green on the head commit (`--match-head-commit`).
- **`main` concurrency:** `cancel-in-progress: false` on `main` pushes so rapid merges do not cancel in-flight `ci-fast` checks; PR branches still cancel superseded runs.
- **`ci-full`:** Runs nightly on `main` (`17 17 * * *`, KST 02:17) and on manual dispatch, judging regressions against `.omo/gates-baseline.json` (a baseline file that now passes is also a regression — «기준선에서 빼라»). Refresh the tests axis from one finished run's shard reports with `node scripts/update-gates-baseline-tests.mjs <ci-full-run-id>` and commit it in a PR; it refuses if any test file is uncovered (a shard whose runner died); `--fill <other-run-id>` takes only the uncovered files (and their pass/fail) from a second run, and `--allow-missing <file,…>` names files that never start in any run (2026-12-14: the four `@vitest-environment jsdom` files fail with «Failed to start forks worker — Cannot find package 'jsdom'»), kept in `testFiles` but not recorded as failed. Solo-passing flakes are dropped. Other axes stay as they are. Manual branch runs: `gh workflow run ci-full.yml --ref <branch>` (uses per-branch concurrency group `ci-full-<branch>`).
- **Pinned Bun (`1.4.2`):** Installed from npm (not `bun.sh/install`) in both `ci-fast` and `desktop-release`; bump `BUN_VERSION` in both together.
- **CSS ratchet & sharded `css-winners`:** `verify-gates.mjs --only css` prints the exact baseline refresh command per failed sub-gate (`gates:css:save` only saves budget). `scripts/css-winners/<entry>/<source>.json` shards prevent cross-PR merge conflicts; resolve same-shard conflicts via `npm run css-baseline:rebase` (`scripts/css-baseline-rebase.mjs`).

## PR 관련 시험 · ci-full 원인 알림 · 타이밍 의존 시험 (2026-11-24~25)

- **PR related tests (`ci-related-tests.yml`, informational):** `scripts/vitest-related.mjs` traverses the runtime import graph (`scripts/lib/testImportGraph.mjs`, excluding type-only imports) from changed files, packs closest/cheapest tests into 1–4 shards (380s budget / 450s timeout, or `MODE: wide` 12 shards when >1200 tests or >80 changed files), and compares failures against `.omo/gates-baseline.json` (`VERDICT: CLEAN` vs `NEW-FAIL`). Since 2026-12-14 it runs only when a non-draft PR opens, a draft becomes ready, the `ci-wide` label is added, or a PR carrying `ci-wide` is pushed — not on every push (recent 10 runs: 9 of 22 chunks red, mostly files already red on main missing from a stale baseline). Re-run on demand with the label or `gh workflow run ci-related-tests --ref <branch> -f base=<sha>`. Preview locally (no execution): `node scripts/vitest-related.mjs --base origin/main --head HEAD --out /dev/null`. Unit test: `node --test scripts/vitest-related.test.mjs`.
- **ci-full blame (`ci-full-blame.yml`):** When `main` `ci-full` fails, `scripts/ci-full-blame.mjs` compares against the prior `main` run, comments on up to 3 PRs whose changed files are runtime dependencies of each newly failing test, and opens a tracking issue. Manual: `gh workflow run ci-full-blame.yml -f run=<id>`.
- **Timing-dependent test rules:**
  1. Reproduce standalone first: `gh workflow run ci-vitest-files.yml --ref main -f files="<file>"`.
  2. If >15s standalone, trim fixture setup or set a justified per-case timeout (`it(..., { timeout: 60_000 })`), not a file-wide bump.
  3. If fast standalone and slow in `ci-full`, replace fixed sleeps (`setTimeout`/`sleep`/`waitForTimeout`) with event/state waits (`vi.waitFor`) or `vi.useFakeTimers`.
  4. If unfixed within a day, tag `"timeout"` in `.omo/gates-baseline.json` rather than deleting or `.skip`-ing the test.

## Vitest heap, sharding, quarantine, and browser stage

- **Worker heap & OOM protection:** `scripts/run-vitest.mjs` defaults worker heap to 8GB (`OPRN_VITEST_HEAP_MB`, respects explicit `--max-old-space-size`). On GitHub-hosted 16GB runners `scripts/lib/vitestBudget.mjs` gives `ci-full` shards 2 workers × 6656MB (log line `[run-vitest] cgroup 예산 4코어 / 11GiB → 워커 2개 × 힙 6656MB`); `OPRN_VITEST_WORKERS=1` switches to 1 worker × 12288MB (`--maxWorkers=1` alone keeps 6656MB). `test:parity` pins `--maxWorkers=2 --minWorkers=1` (`--maxWorkers=1` on <=12GB slices).
- **Timing-balanced shards:** `scripts/lib/vitestShardPlan.mjs` reads `.omo/test-timings.json` and uses LPT scheduling to pass explicit file lists per shard (falling back to Vitest hash sharding on missing/invalid timings or substring collisions; tested by `scripts/lib/vitestShardPlan.test.mjs`, which ci-fast `fast-static` runs with `node --test`). Refresh timings via `node scripts/update-test-timings.mjs --latest 10` (or explicit run ids) and commit it in a PR (`git add -f` since `.omo/` is gitignored); files with no report in those runs (a shard whose runner died) keep their previous value instead of falling back to the median. A stale table makes LPT predict equal shards while real ones spread (2026-12: 89 unknown files, predicted 1734s each, actual 16–56 min).
- **`ci-full` shards run 1 worker × 12288MB (2026-12-14):** the `tests` job sets `OPRN_VITEST_WORKERS=1` and the default shard count is 36 (`vars.CI_FULL_SHARDS` overrides). With 2 workers × 6656MB (13GB on an 11GiB budget) two growing workers took the whole runner down — every run lost one shard («hosted runner lost communication» / «The operation was canceled», no report) and 11–16 shards had worker SIGABRTs. Files whose worker exceeded 6656MB: `aiPfx7`, `editorPfx34`, `eventValidationRecoveryFields` (alone, ci-vitest-files 49240893341·49248991728·49282954975) and `generateMapPaletteReload` (in a 12-file batch, 49295232593); pinning them to one 1-worker shard only moved the loss to another shard. Lowering the heap to 5632MB made it worse (ci-full 49269169152: SIGABRT 18→42).
- **Unhandled errors:** Vitest exits 1 on teardown unhandled errors even with 0 failed assertions; `verify-gates.mjs` distinguishes `tests.unhandledErrors=true` when the JSON report shows `success:true` with passing counts.
- **No `--pool=threads` / `--no-isolate`:** Empirically measured slower or noisier on this suite. Always scope locally with `test:unit` or `--changed` (remember `--changed` fans out to >1,200 files if touching a hub like `src/project/store.ts`, and never combine `--changed` with `--save-baseline`).
- **AI session test model IDs:** Never invent fake model IDs (e.g. `"supervisor-model"`) in AI session fixtures — unknown IDs fall back to `DEFAULT_CONTEXT_WINDOW = 128_000` and fail `buildGroundedRequest` with `original-context-window-exceeded`. Use real catalog IDs (e.g. `gemini-4-argon`).
- **AI test 10s deadline:** `test/helpers/aiTestSignals.ts` uses real-time 10s deadlines; under heavy CPU contention, lower concurrency (`VITEST_MAX_FORKS`) rather than inflating timeouts.
- **Quarantine ledger (`test/QUARANTINE.md`):** Chronically failing files are renamed `*.quarantine.test.ts` (excluded by `vitest.config.ts`), runnable via `npm run test:quarantine` (`vitest.quarantine.config.ts`). Remove `.quarantine` only after fixing green.
- **Browser Vitest stage:** `test/**/*.browser.test.ts` (e.g. `test/spatialGeographyRaster.browser.test.ts`) runs in `vitest.browser.config.ts` (`verify-gates.mjs --only browser`, `--maxWorkers=2 --minWorkers=1`) with an ephemeral `cacheDir`.

## 그림 블라인드 검수의 Argon (`scripts/qa/argon-vqa.py`)

Claude Code's `argon` subagent cannot view images — never cite it for visual verdicts. For blind visual VQA, run:

```sh
python3 scripts/qa/argon-vqa.py <out.txt> <prompt.txt> <img...>
```

It sends images as data URIs to the local proxy (`ARGON_VQA_BASE`, default `http://127.0.0.1:8318`, model `ARGON_VQA_MODEL` = `gemini-4-argon-high`), reading `ANTHROPIC_AUTH_TOKEN` without printing it. Do not store work files in `/tmp`.

## 데이터베이스 UI/UX 계측 하네스

`scripts/qa/db-ux-probe.mjs` audits all 30 Database modal tabs (+ 49 subnavs with `PROBE_SUBNAV=1`) via computed styles, `getBoundingClientRect`, `appearance`, and `naturalWidth`:

```sh
PROBE_BASE=http://127.0.0.1:9873/ PROBE_OUT=/tmp/probe PROBE_SUBNAV=1 node scripts/qa/db-ux-probe.mjs
```

Key checks: `selectUnskinned`, `numberUnskinned`, `rangeUnskinned`, `detailsMarker`, `imgBroken`/`imgZero`/`imgHidden` (distinguishes collapsed `<details>`/`display:none` ancestors from broken images), `selfClipped`, `tinyFont` + `tinyPseudo` (including `::before`/`::after`, floor 11px), `lowLineHeight`, header cost, and modal window rect stability across tabs. Companion scripts: `scripts/qa/db-placeholder-proof.mjs`, `scripts/shoot-db-tabs.mjs`.

## Agent validation rule

**Authored game content** (maps, events, demos, sample adventures): incomplete until **local SQLite (`project.sqlite` + `assets/`) save + reload** succeeds via the real host path (`openwiki/storage-retirement.md`). In-memory drafts or repo JSON fixtures alone do not count.

Pick validation based on the touched boundary:

- **Type-only or helper changes:** run `npm run typecheck:app` (and `npm run typecheck` in CI) plus focused `vitest` unit coverage when explicitly requested.
- **Project schema, migration, persistence, defaults, or references:** run focused `vitest` tests for the changed path (e.g. `test/migration.test.ts`) and verify SQLite save + reload roundtrip.
- **Editor UI/workflow changes:** run focused unit tests and drive the real browser/editor surface via `playwright` (`test/e2e/`) or a dedicated `scripts/qa/` probe; inspect screenshots and DOM metrics, never rely solely on exit codes.
- **Database modal UI changes:** run `scripts/qa/db-ux-probe.mjs` across all 30 tabs and verify zero unskinned controls, broken images, clipping, or modal rect drift.
- **Desktop / responsive UI integration:** test at `1024×768`, `1280×800`, and `1440×900` with an isolated `DEV_SERVER_PORT` and `--workers=1` (`test/e2e/responsive-shell.spec.ts`, `test/e2e/desktop-editor-interactions.spec.ts`, `test/e2e/title-play-controls.spec.ts`).
- **Database permanent Playwright QA specs:** `test/e2e/qa-overview.spec.ts`, `test/e2e/qa-characters.spec.ts`, `test/e2e/qa-tilesets.spec.ts`, `test/e2e/qa-structure-kits.spec.ts`. Underscore-prefixed diagnostic specs (`test/e2e/_*.spec.ts`) are excluded by default (`playwright.config.ts`) unless named explicitly or `E2E_INCLUDE_DIAGNOSTICS=1`.
- **Play status menu keyboard tour:** `test/e2e/oprn-menu-keyboard-tour.spec.ts` (`test.setTimeout(120_000)`).
- **Runtime asset existence (`npm run check:runtime-assets`, first step of `build:player` and `ci-fast`):** verifies every path in `src/player/runtimeAssets.json`, `BUNDLED_IMAGE_ASSETS`, runtime CSS `url(/assets/...)`, runtime audio/FX tables, and web-export dependency lists exists under `public/` (skipping deliberately retired assets in `src/assets/retiredAssets.ts`).
- **Export gameplay acceptance:** start an isolated dev server and run `npm run qa:export -- --editor-url http://127.0.0.1:<port> --out <evidence-dir>` (`scripts/qa-export-playability.mts`, typecheck via `npm run typecheck:export-qa`, cold delivery check via `node --test test/devPlayerDelivery.test.mjs`). Tests ZIP at root + `/games/demo/` and standalone HTML via `file://` (HTTP blocked), verifying movement, NPC choice, battle victory, decoded sprites/BGM, map transfer, and manual save/reload. Use `--api-transport` on hosts with Chromium `ERR_NETWORK_CHANGED`.
- **Web export / player bundle contracts:** verify serialization roundtrip, `check_export_readiness`, `build:player` leakage guard (`scripts/lib/playerBundleGuard.mjs` — zero `src/ai/`, harness registry, or LegacyDb imports), manifest closure, and Unicode 15 full-casefold collision rejection.
- **Battle & runtime systems:** cover both `"gauge"` and `"strict"` modes, Gen1 golden vectors, active/reserve switching, save-slot codec roundtrip (`saveToSlot`/`writeAutosave` → `readSaveSlot`/`readAutosave` → `applySaveSnapshot`), monster collection/evolution, farming/weather/calendar/NPC schedules, checkpoints/traps/chasing/lighting/atmosphere, story flags/quest graphs, and `run_scene_test` tick-based scene verification.
- **Tileset knowledge & AI review wizard:** cover manual contracts (`test/tilesetKnowledgeContract.test.ts`) and wizard e2e (`test/e2e/tileset-ai-native-review.spec.ts`, `test/e2e/tileset-knowledge-authoring.spec.ts`).
- **OAuth & AI worker:** `npm run test:ai-oauth` (`test/oauthLoopbackCallback.node.test.mjs`, `test/ohMyPiWorker.node.test.mjs`, `test/ohMyPiHttp.node.test.mjs`). Set `OPRN_OH_MY_PI_AUTH_PATH` before dynamic import of `scripts/lib/aiAuthRuntime.ts`.
- **Performance budget:** `npm run perf:bench` (Node headless paint/diff/undo/load timings, not a CI gate).
- **Build & wiki:** `npm run build` before merge-ready handoff; `npm run openwiki:verify` for wiki changes.
- **Suite commands reference:**
  - `npm test` — Vitest unit suite (`test/**/*.test.ts`, CI-only unless `OPRN_LOCAL_TESTS=1`, 15s default timeout).
  - `npm run test:node` — `node:test` discovery suite (`test/**/*.test.mjs`, runs locally).
  - `npm run test:parity` — editor→player parity suite (`test/parity/`).
  - `npm run test:e2e` — Playwright browser suite (`test/e2e/`).
  - `npm run typecheck:app` / `npm run typecheck` — TypeScript checks.

## 런타임(게임) 전용 비전 QA 하네스

게임 화면 QA는 편집기 셸을 거치지 않고 `npm run qa:runtime` / `npm run qa:runtime:gate` 를 사용한다 (`player.html` 전용 Vite 서버, `exportProjectStoreShim` 출하 경로 검증). 예외는 편집기 테스트 플레이 복구 경로인 `scripts/qa/testplay-recovery-browser-qa.mts` 뿐이다.

- **결과 확인:** `verify-shots/runtime-qa/<시나리오>/SUMMARY.md` 를 먼저 읽고 지정 PNG 만 확인한다. 시나리오는 `scripts/qa/runtime/<name>.scenario.mjs`.
- **메뉴 적대적 회귀:** `npm run qa:runtime:gate -- test/runtime/status-menu-adversarial.spec.ts` (결정/취소·아이템·저장/로드·타이틀 복귀, 640×480·960×720·1280×800).
- **사람 손 연타 (`keyBurst`):** 부하 중 연타 간격 왜곡을 막기 위해 CDP `Input.dispatchKeyEvent` 타임스탬프를 직접 주입(`{ kind: "keyBurst", keys, intervalMs }`).
- **바라보는 방향 기록 (`recordUntilJs`):** 대사·이동 중 프레임과 `actors.jsonl` 을 기록해 `scripts/qa/runtime/facing-audit.mjs` 로 화자·주변 방향을 판정한다.

### 런타임 QA 체크포인트 (hard rule)

**보스·패배 카드·엔딩·후반 장면 VQA/런타임 QA 는 반드시 체크포인트로 바로 진입한다. 타이틀부터 다시 플레이해 도달하지 마라.**

```bash
npm run qa:runtime -- --scenario checkpoints --checkpoint-set fallen-star --checkpoint all --parallel 2
npm run qa:runtime -- --scenario checkpoints --checkpoint-set first-love --checkpoint ending-a,ending-b
npm run qa:runtime -- --scenario checkpoints --checkpoint-set astra-horizon --checkpoint 'gym*'
```

사람이 dev 서버에서 직접 확인할 때는 `/player.html?demo=fallen-star&qaCheckpoint=fallen-star:boss` URL 인자를 사용한다(`import.meta.env.DEV` 분기 전용, 출하 빌드 제외).

- **세트 파일:** `scripts/qa/runtime/checkpoints/<세트>.json` (`src/player/qaCheckpoint.ts` `QaCheckpoint`). `scripts/lib/runtimeQaDemo.mjs` 는 `dist/demos/<id>.play.json` 이 `src/` 보다 최신이면 구운 파일을 먼저 쓰고, 소스 수정 후에는 `npm run bake:demos -- --only <id>` 로 갱신한다(`QA_DEMO_SOURCE=build` 로 강제 빌드 가능).
- **실제 저장 우선:** 가능하면 `{ "kind": "captureCheckpoint", "id": "..." }` + `--save-checkpoints` (`__oprnDebug.captureSave()`)로 실제 `SaveSnapshot` 을 저장한다.
- **`--parallel`:** 기본 2, 최대 4. 1분 load가 코어 수를 넘으면 자동으로 1로 낮추고, 크래시/타임아웃 체크포인트는 끝에 단독 재시도한다.
- **`--netns`:** 공유 호스트에서 Chromium `net::ERR_NETWORK_CHANGED` 가 나면 `--netns` (`unshare -rn`)로 실행한다.
- **보이는 요소만 판정 (`visibleTestids`):** 시각 판정은 `testids` 가 아니라 `visibleTestids` 를 쓰고, 전투 진입 막(`.battle-scene[data-battle-entry="covering"]`) 구간은 결함에서 제외하고 `revealed` 이후만 판정한다.

### 런타임 QA 핵심 규칙과 함정

- **오디오 검증:** `expect.audioObservedIncludes` (`window.__oprnAudioObserved`, `src/player/audio/audioEngine.ts`).
- **타자기 완료 대기:** 고정 sleep 대신 `waitFor: dialogue-box` 후 `key: Enter` 한 번으로 페이지를 즉시 완성시킨다.
- **이동·전이:** 접촉 즉시 `transfer` 되는 중간 칸은 관측되지 않으므로 도착 좌표에 `waitForPosition` 을 건다. 대사 소진은 고정 횟수 대신 `pressUntil`.
- **실질 단언:** `testidPresent` 만 쓰지 말고 수치/문구는 `expect.visibleText`(전투는 `battle-message-window`)로 단정한다. 텍스처 누락은 `expect.noMissingTextures` (`window.__oprnMissingTextures()`).
- **전투 레이아웃·플래시:** `battlerGeometry` (필드 담기 · 지평선 아래 · 0px 아님 · 적 겹침 금지)와 `test/runtime/battle-flash-map.spec.ts`.
- **스모크 픽스처:** `examples/saesol-red/project.json.gz` 사용(`editor-authored-demo-v3.json` 은 삭제된 EasyRPG 칩셋을 가리켜 `__MISSING`).
- **워크트리 주의:** `vite.player-qa.config.ts` 를 쓰고 전용 `cacheDir`/`VITE_CACHE_DIR` 를 분리한다(공유 `node_modules/.vite` 덮어쓰기 방지). 스위트 실행 중 `git stash` 금지.

## 에이전트 플레이 세션 · 재현 · 실물 게임 QA

대화형 플레이·버그 재현·회귀 시나리오 변환은 `scripts/qa/play/` (정본: `scripts/qa/play/README.md`)를 사용한다.

- `node scripts/qa/play/build-games.mjs --out tmp/qp/games` — 카탈로그 게임을 물질화하고 부팅 스모크 기록.
- `node scripts/qa/play/qp.mjs serve --game <id>` — 출하 플레이어 + Chromium 을 유지하며 HTTP 명령(`state`·`move`·`action`·`shot`·`errors`)을 받고 `actions.jsonl` 에 기록.
- `node scripts/qa/play/repro.mjs --game <id> --ops <file> --expect <file> --repeat 2` — 새 브라우저에서 2회 재현 확인.
- `node scripts/qa/play/to-scenario.mjs` — 재현 로그와 세이브 체크포인트를 `scripts/qa/runtime/<id>.scenario.mjs` + `scripts/qa/runtime/checkpoints/<id>.json` 으로 변환. `applyOp`/`readObserved` (`scripts/lib/runtimeQaRun.mjs`)를 공유한다.
- **실물 SQLite 게임 QA (`--whole-game`):** 조수가 만든 `project.sqlite` + `assets/` 폴더를 `prepareWebExport` + `dist/export-player` (`vite build --config vite.player.config.ts`)로 서빙해 시나리오(`whole-game-battle-{jrpg,dungeon,monster}`, `whole-game-horror`, `whole-game-magic`, `whole-game-joseon`, `whole-game-mystery`, `whole-game-objective-target`, `whole-game-monster-campaign`) 및 체크포인트를 검증한다:

```sh
node scripts/runtime-qa.mjs --scenario whole-game-battle-jrpg --browser firefox --netns \
  --whole-game <project-dir> --out /tmp/bq/jrpg
```

- **함정:** (1) 타이틀 입장 시퀀스가 있으면 첫 Enter 가 시퀀스 건너뛰기로 소비된다. (2) 순간이동 뒤에는 `fieldReady` 가 아니라 실행·입력 깃발까지 보는 `fieldIdle` 을 기다린다. (3) `__oprnDebug.setSwitch`/`setVariable`/`giveItem` 은 끝에 `refreshRuntimeEntities` 를 호출한다. (4) `scripts/qa/play/tsconfig.json` 을 써야 `@/` 경로가 `src/` 로 풀린다.
