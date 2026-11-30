> 저장소 전환 안내(2026-09-21): 아래 옛 원격 DB·설정·명령은 과거 기록이다. 현재 저장·이관 지침은 [프로젝트 저장 전환](storage-retirement.md)과 AGENTS를 따른다.

## 여러 게임 오버의 실행과 미리보기 (2026-09-23)

`showGameOverScreen(message?,gameOverId?)`는 `resolveGameOverSettings`로 선택한 설정을 고정하고,
`playGameOverPresentation`에 재시도/회복/타이틀 콜백을 전달한다. 화면 연출과 결과는 별개다.
`menu`는 체크포인트 재시도/타이틀, `recover`는 진행 유지·전원 회복·지점 귀환,
`title`은 메시지 유지 시간 이후 타이틀 자동 복귀다. 각 정의의 시퀀스·배경·음악·시간을 사용한다.
전경/병렬 인터프리터 모두 ID를 전달한다. 회복은 선택한 정의의 좌표를 사용한다.

트룹 이벤트가 명시한 `gameOverId`는 `BattleEventStateSnapshot.gameOverRequest`로 필드 호스트에 전달한다.
명시적 항목 실행은 canLose 전투에서도 해당 종단 흐름을 실행하고 호출자의 뒷 명령을 재개하지 않는다.
ID 없는 기존 트룹 명령의 canLose 규칙은 유지한다. 일반 전멸은 프로젝트 기본 정의를 사용하며,
기본 정의에 메시지가 있으면 일반 패배 문구로 덮어쓰지 않는다.

`createTerminalSurface`는 DOM 입력·타이머·detach·부모 abort를 소유한다. 게임에서는
`createTerminalScene`이 Phaser shutdown/destroy 및 기존 오디오 정리를 덧씌운다.
에디터 미리보기는 DOM 소유자만 사용하며 게임 세션이나 전역 오디오를 종료하지 않는다.


## 장르별 패배와 엔딩 흐름 (2026-09-22)

`system.gameOver.presentation`은 `classic`(생략 시 기본), `horror`, `blackout` 중 하나다.
장르 이름으로 추측하거나 전체 프로젝트를 자동 변경하지 않는다. DB → 게임 오버의
「연출과 결과」 또는 `set_game_over`로 명시한다.

- `classic`: 필드 암전 → 결과 그림 → 선택지. 기존 배경/문구/시퀀스를 보존한다.
- `horror`: 900ms 암전 → 750ms 정적 → 글자 등장 → 1500ms 뒤 재시도/타이틀.
  저작 배경이 없으면 검은 화면과 절제된 글자만 쓴다. 클래식 묘비 그림을 강제하지 않는다.
- `blackout`: 암전 → 패배 문장(2200ms) → 회복 장소에서 800ms 밝아짐.
  `gameOver.recovery?: {mapId,x,y}`를 지정하며, 생략 시 체크포인트 **좌표**, 그것도 없으면
  시작 좌표를 쓴다. `defeatRecovery.ts`는 현재 세션을 복제해 파티 HP/MP·몬스터 HP/상태/PP를
  회복하고 위치와 음악만 교체한다. 현재 변수·스위치·인벤토리·돈·경험치를 롤백하지 않는다.
  체크포인트 재시도는 기존 스냅숏 복원이며 별개다. 존재하지 않거나 통행 불가능한 귀환 위치는
  무한 암전 대신 재시도/타이틀 메뉴로 복구한다. 마지막 병원 기록이나 금전 패널티를 자동 추측하지 않는다.

`terminalScene.ts`가 세 흐름과 엔딩의 입력·타이머·DOM 수명을 소유한다. 결과를 읽는 동안
확정키를 차단하고, 선택지가 나타난 뒤 새 입력을 받는다. 교체·shutdown·destroy·DOM 분리 시
타이머, 메뉴, 음악을 해제한다. `game-over-screen`/`ending-screen` 경계는 전환 중에도 유지해서
맵 시뮬레이션이 먼저 재개되지 않게 한다. 모션 감소 설정은 이동/페이드를 없애되 읽는 시간을 보존한다.

`EndingDef.presentation` 및 `ending` 명령의 `presentation`은 선택적
`{tone?: "warm"|"dark", credits?: string, backgroundResourceId?: string, musicResourceId?: string}`이다.
`triggerEnding`은 기존 조건/우선순위/에필로그를 그대로 실행하고 선택된 엔딩의 presentation을
마지막 핸드오프로 넘긴다. 엔딩별 설정은 `define_ending`, 직접 명령의 분위기/크레딧은 이벤트
편집기에서 저작한다. 엔딩은 암전 → 제목/본문(최소 1800ms, 확인으로 진행) → 저작 크레딧 →
THE END → 타이틀 순서다. 크레딧은 자동 스크롤/완주 또는 새 확인 입력으로 끝나며,
모션 감소에서는 PgUp/PgDn으로 읽는다. 전용 음악은 에필로그 화면부터 최종 화면까지 유지된다.
크레딧이 없으면 해당 단계만 생략한다. 엔딩도 전체 인터프리터 스택과 병렬 후속 명령을 종료한다.

재현: `scripts/qa/runtime/terminal-flows.probe.mjs`. 메모리 fixture이며 프로젝트 콘텐츠 배포가 아니다.

## Opening and game-over cinematics (2026-09-06)

- Persisted opt-in fields are `system.opening?: CinematicSequence` and `system.gameOver?: GameOverSettings`; see `runtime-project-schema.md`.
- `src/player/cinematicSequence.ts` exports `playCinematicSequence({ host, project, sequence, signal })` → `{ done: Promise<"completed" | "skipped" | "aborted">, teardown() }`. DOM-only; editor preview shares it without Phaser/store/session. Disabled/empty sequences leave the host untouched; detached hosts abort via MutationObserver.
- Confirm is Z/Enter/Space; Escape skips only when `skippable`. Window capture consumes keys before title/menu/Phaser and ignores repeats/IME. ArrowUp/Down scroll narration 24px, PageUp/Down 90%, Home/End ends; ResizeObserver toggles the overflow hint.
- Image/text duration `0` waits for confirm; positive duration advances once. Video `ended` advances naturally (positive duration = max). Blocked autoplay / unbuffered `stalled` / `waiting` expose R retry and confirm continuation with a 10s load deadline; `playing` restores normal lock.
- `player.ts` runs opening before preflight/map boot for New Game, `autoStartRun`, and fresh restart (bypassed by load, `startOverride`/test-here, and selected-event tests).
- `playSceneOverlays.ts` mounts `game-over-screen` around both sequence and terminal menu (`runtime/gameOver.css`, bundled `easyrpg-game-over-game-over` art as implicit web-export dependency). `interpreter/resume.ts` terminates the full stack on `gameOver` and stops parallel scheduling.
- Shared styling lives in `runtime/playSurface.css`. Player QA: `npm run qa:runtime -- --scenario cinematic-sequences` and `scripts/qa/runtime/game-over-scene.probe.mjs`.

## Recovery ledger and scheduled failure ownership (2026-09-09)

The player record menu exposes the recovery tab while `session.lifeRecovery.claims` remain, even when authored life packages are disabled. Activation calls `collectLifeRecoveryClaim`; unknown items and inventory-cap refusals retain the complete claim and inventory. Date-transition failures retain stage, source/problem ID, and recovery entry; `observeScheduledTimeTransition` acknowledges only after presenting the failure so structured errors survive across scheduled sleep/advance and forced-sleep callers.

## Task10 field input, forage, and QA-only observation (2026-09-06)

- `src/player/playSceneMovement.ts` resolves ordinary action input **per coordinate**: action event → storage chest → generated forage → authored fishing spot → farming (front coordinate exhausted before underfoot). `src/player/lifeFieldInteraction.ts:interactWithLifeField` is shared with `sceneTestRunner.ts`; explicit forage/fishing owners consume input on success or refusal so refused input never falls through to action-combat swings.
- `src/project/fishing.ts` checks bounds and species/season/time/weather/skill conditions, using the tool resolver only when a `fish` action row exists.
- `src/player/playScenePlaceables.ts` renders generated forage with EasyRPG Object2 index 6 (`resolveForageAt` hides expired/disabled forage; `syncForageWarnings` preserves missing-resource warnings).
- `src/project/seasonalForage.ts` converts `(year, season, day)` to a BigInt ordinal per component so age/cadence stay exact without arbitrary year caps.
- **QA-only life/audio observation (`qaInstrumentation === true`):** `buildLifeRuntimeSnapshot` (`src/player/runtimeDom.ts`) copies live life-sim owners for `__oprnDebug.readState()` without advancing deadlines; `handleAction` emits `oprn:action` with `actionReceipt`. `renderPlayer` configures `__oprnAudioState` / `__oprnAudioObserved` before title audio and revokes them on shell teardown. Normal exported-player boots keep QA hooks disabled.

## Save5 session boundary & lossless life recovery (2026-09-06)

- The shared writer produces Save5 (`v5:` after `save-slot:` in storage keys); the reader accepts Save4 and Save5 and upgrades in memory. Missing v5 keys fall back to legacy keys; corrupt v5 keys fail closed without silently resuming older data.
- `src/player/checkpoints.ts` keeps checkpoints in a `WeakMap<PlaySession, SaveSnapshot>` (not browser storage). `performAutosave` catches typed life-reconciliation/storage failures without consuming the 5s debounce window.
- `PlaySession.lifeRecovery` (`src/project/lifeRecovery.ts`) owns deterministic `recovery:N` IDs, draft-atomic claim creation, and explicit `collectLifeRecoveryClaim` payout (limits: 4096 claims, 64 items/claim, 64 KiB unresolved JSON, 8 MiB total).
- `src/project/lifeStateReconciliation.ts` (`parseLifeState` / `reconcileLifeState`) quarantines incompatible/unknown records as unresolved JSON without guessing payouts, partitions paid-gold building receipts from payable item batches, freezes decoration `recoveryItem`, and uses own-key dictionaries so reserved keys (`__proto__`, `constructor`, `toString`) and finite-use cursors survive save/load. Duplicate JSON keys are rejected before parsing.

## Esc 메뉴 작업 프레임 (2026-09-05)

이 절이 아래의 edge-dock / 상단 파티 고정 / 하위 창 숨김 설명을 대체한다.

- `playerStatusMenu.ts` 는 320×240 논리 스테이지 안에 단일 프레임을 그린다. 가장자리에서 맵은
  계속 보이고, 헤더(위치·소지금·시간), 좌측 여섯 메뉴, 우측 작업 본문, 하단 조작 안내를 분리한다.
  파티 개요는 파티 그룹에만 나온다. 아이템 대상은 해당 행 안에 얼굴·현재 HP/MP·예상 회복량을
  표시하고, 장비 능력치 비교는 후보 옆 설명 영역에 둔다.
- 메인 단계에서도 본문 미리보기는 보인다(`inert`로 입력만 막는다). ↑↓/WS는 목록,
  →/D는 본문 진입, ←/A는 메뉴로 포커스 복귀, Enter/Z는 결정, Esc/X는 기존 한 단계 취소다.
  좌우키가 목록의 위아래 이동을 대신하지 않는다. 영역 간 이동·다시 열기에서 커서를 유지한다.
- `playerStatusMenuDetailRenderer.updateStatusMenuDetailSelection` 이 커서 이동 때 설명 영역만
  갱신한다. 목록 DOM·스크롤·포커스를 보존한다. 페이지 이동 때도 명령 레일 DOM은 보존한다.
- `playerItemUse.menuItemUnavailableReason` / `previewMenuItemTarget` 는 실제 실행의
  `activeItemEffects`, 사용 장소, 대상 제한, 회복·상태 효과 판정을 공유한다. 미리보기는 세션과
  난수 상태를 바꾸지 않는다. 사용 불가 항목도 커서로 설명을 읽을 수 있고 결정 시 이유를 보여준다.
  회복약 사용 후 수량이 남으면 대상과 커서를 유지하며, 마지막 한 개를 쓰면 목록으로 돌아간다.
- `src/player/playerStatusMenuMotion.ts` 가 Esc 전용 모션과 시간을 소유한다. 열기 180ms, 닫기 120ms,
  본문 전환 120ms, 커서 80ms, 수치 220ms. 일반 title/shop juice의 루트 변형을 적용하지 않는다.
  닫기는 최종 opacity 0을 유지하고 Animation.finished 뒤 해당 요소만 제거한다. 이전 메뉴의
  완료 콜백이 다시 연 메뉴를 지우면 안 된다. closing 표시는 필드 입력 소유권을 즉시 반환한다.
  모션 감소에서는 이동 없이 40ms 페이드만 쓴다.
- 검증: `npm run qa:runtime -- --scenario esc-menu`,
  `npx playwright test --config playwright.runtime.config.ts test/runtime/esc-menu.spec.ts`.
  전용 시나리오는 과거 QA 프로젝트의 사본에서 회복약 종류를 medicine으로 명시한다.
  과거 item-runtime-qa-v3.json의 normalGoods 회복약은 저장된 회복 필드가 있어도 사용할 수 없다.
  이것은 테스트 입력 보정이며 저작 게임이나 원격 프로젝트를 변경하지 않는다.

# Runtime Sessions & State

## 아이템 종류 전환과 실행 효과 (2026-09-05)

`src/project/itemUsage.ts`는 보관된 ItemRecord와 현재 종류의 활성 효과를 구분한다. `playerItemUse`와 `battle/runtime`은 활성 투영만 사용하며, `itemAllowsMenu`/`itemAllowsBattle`은 사용 시점과 지원 종류를 함께 검사한다. 이전 책의 learnedSkillId가 약으로 바꾼 뒤 학습을 실행하거나, 일반 물품이 이전 회복 효과를 실행하면 회귀다. 부활은 필드 전용이며 포획은 특수 아이템의 전투 사용 조건을 따른다. 특수 아이템의 스킬 없는 상태 부여는 유지한다. 저장 스키마는 그대로라 이전 종류로 돌아가면 보관된 설정을 다시 편집할 수 있다. UI는 미지원 특수 아이템의 배우·직업 제한을 제공하지 않는다.

장비 상태 방어는 resist 행만 집계한다. 기존 inflict 행 하나가 다른 장비의 저항을 끄지 않으며, 편집기에서 명시적으로 저항으로 전환할 수 있다. 테스트: `itemEquipmentAuthoringTrust`, `itemRuntimeUsability`, `equipmentCatalogRuntimeAxes`.

필드 메뉴 대상 판정은 `playerItemUse.canUseMenuItemOnActor`를 사용한다. HP/MP 회복뿐 아니라 상태 해제·부여, 책·씨앗, 배우·현재 직업 제한을 실제 사용 경로와 같이 판정하며, 미리보기는 RNG나 소지품을 바꾸지 않는다. `playerStatusMenuDetails`는 `activeItemEffects`를 적용한 뒤 대상 화면을 선택한다. 책·씨앗은 저장된 scope가 `none`이어도 파티원을 고르고, 일반 물품은 보관된 회복/돌봄 설정으로 대상 화면을 열지 않는다. 스위치 아이템은 이전 종류의 아군 scope가 남아 있어도 대상 선택 없이 바로 장치를 작동한다. 과거 HP/MP 전용 판정은 체력이 가득 찬 파티원의 해독·강화까지 모두 막았다. 회귀: `test/runtime/status-menu-adversarial.spec.ts`.


Session state, save slots, farming, friendship, calendar, lighting, weather, field spawns, and NPC schedules.

## 저장 칸은 현재 목표 줄을 같이 남긴다 (2026-10-29)

- 목표 줄(`zoneFeedback` 의 objectiveChip)은 `m2Runtime.ui` 에만 있어 저장 스냅숏에 빠졌다. 불러오면 목표가 비거나, 맵 진입마다 다시 도는 자동 페이지가 시작 목표를 다시 걸었다(vm2-1029 deepseek 방탈출 판정 공격 A6: 열쇠를 얻고 저장 → 불러오기 → 목표가 「일지를 읽자」로 되돌아감).
- `saveSlots.ts`: 스냅숏 `session.objective`(선택, 200자 자름) = `currentObjectiveText(m2Runtime.ui)`. 적용 시 objectiveChip 하나로 되올린다. 옛 저장본은 필드가 없어 그대로 읽힌다(스키마 판 그대로).
- 시작 목표를 반복 자동 페이지에 싣지 않는 쪽은 빌더 몫(`openwiki/assistant-v2.md` 「시작 목표는 한 번만 도는 페이지에」). 둘 다 있어야 한다 — 런타임만 고치면 반복 페이지가 덮어쓰고, 빌더만 고치면 목표가 사라진다.
- 재현: `node scripts/runtime-qa.mjs --scenario save-load-objective --project <prepareWebExport 한 web.json> --netns` (원본 83MB 프로젝트는 브라우저가 죽으니 먼저 `prepareWebExport`). 단계별 목표·스위치·소지품 JSON 을 `QA_OBJ_OUT` 에 남긴다.
- **불러오기를 확정한 키가 필드 조사로 새지 않는다**(2026-10-29 vm3 terra 방탈출 A6): 메뉴에서 불러오기 칸을 Enter 로 고르면 그 keydown 안에서 `applySession`·메뉴 닫기가 끝나고, 같은 Enter 가 필드 입력(`RuntimeKeyHoldTracker` 의 document 리스너)에도 조사 엣지로 남았다. 다음 프레임엔 메뉴가 없어 저장 때 바라보던 정면 이벤트(번호 쪽지)를 다시 조사했다. `applySession` 이 `input_.dropPendingEdgesOnNextUpdate()` 로 다음 `update` 에서 그때까지 쌓인 조사·공격·스킬 엣지와 방향 탭을 버린다(눌림 상태는 그대로). 재현 `load-confirm-key` 시나리오(`QA_STAND=x,y,dir QA_WALK=x,y`, 키보드 Enter 로 불러오기·묶음 메뉴 「시스템 ▸」 도 연다): 옛 코드 불러온 뒤 대사 「번호 쪽지를 살펴보았다」, 고친 뒤 없음. 같은 시나리오로 flash 방탈출 「현재 목표」 빈칸(저장 칸 목표 없음)도 76b96e4a11 이전 saveSlots 에서 재현·현재 머리에서 해소를 본다.
  - 같은 뿌리(vm3 추리): flash 「불러오기 선택 때 누른 Enter 가 새서 『더는 볼 것이 없다』」, terra 「불러온 직후 무관한 한스 대사창」 — 같은 시나리오로 옛 코드에서 둘 다 재현(책 받침대·한스 대사), 고친 뒤 없음.
- **메뉴 시계는 저장 칸과 같은 꼴**(2026-10-29 vm3 terra 추리 「메뉴 0:00 인데 슬롯 0:38」): 상태 메뉴 시계(`formatPlayClock`)가 h:mm, 저장·불러오기 칸이 m:ss 라 같은 38초가 「0:00」·「0:38」로 읽혔다. 메뉴도 한 시간 안은 m:ss, 넘으면 h:mm:ss. 값의 정본은 그대로 `session.playTimeSeconds`.

## 목표가 가리키는 이벤트 — 명령 → 세션 → 저장 칸 → 체크포인트 (2026-11-12)

- **왜.** 표시(빛무리·화살표)는 목표 **글**의 이름으로 대상을 찾았다. 이름이 같은 다른 이벤트, 이름 있는 말 이벤트 뒤의 이름 없는 보스, 글에 이름이 없는 단계에서
  표시가 엉뚱한 곳에 서거나 없었다(따라 걷는 자 16판 1칸 누르기 148/162 가운데 «엉뚱한 대상» 8 · «표시 없음» 6 — `openwiki/assistant-v2.md` 「목표가 대상을 들고 다닌다」).
- **데이터 모양(전부 선택 · 스키마 판 그대로 · 이주 없음).**
  - 명령: 목표 명령(`m2Command` `m2-214-ui-command`, `surface: "objectiveChip"`)의 `fields.targetMapId` · `fields.targetEventId`(글자열 둘).
    **객체 하나(`fields.target = {…}`)로 싣지 않는다** — `shapeCommandFields.validateM2CommandShape` 가 `fields` 값으로 글자열·숫자·불리언만 받아 프로젝트 읽기가 실패한다.
  - 세션: `M2UiCommandState.target?: { mapId, eventId }`(`sessionRuntimeTypes.ObjectiveTargetRef`). `m2ModernRuntime.recordUiCommand` 가 두 칸이 다 있을 때만 싣는다
    (선택 칸이라 `fieldString` 의 «missing field» 경고를 내지 않는다). 대상 없는 새 목표가 걸리면 대상도 사라진다(마지막 objectiveChip 이 지금 목표).
  - 읽기: `zoneFeedback.currentObjective(ui)` → `{ text, target? }`. `currentObjectiveText` 는 그 `text`.
  - 저장 칸: 스냅숏 `session.objectiveTarget?: { mapId, eventId }`(`session.objective` 옆). 적용 때 되올리는 objectiveChip 에 같이 싣는다.
    모양이 틀리면(`parseObjectiveTarget`) 버리고 글만 읽는다. **옛 저장본(글만)은 그대로 읽힌다** — 표시는 글로 찾는다.
  - QA 체크포인트: `QaCheckpoint.objectiveTarget?`(`objective` 옆).
- **표시.** `playSceneFieldStaging.syncObjectiveMarkers` 가 `objectiveTargetViews(project, map, views, text, { target, session })` 로 부른다.
  대상이 이 맵에 있고 눌러서 일이 나는 페이지가 열려 있으면 그 이벤트, 다른 맵이면 그 맵으로 가는 첫 출구. 대상 이벤트가 없거나(지워짐) 열린 페이지가 비었으면 글 찾기로 내려간다.
  손으로 만든 게임·편집기에서 고친 목표(명령 폼에는 이 두 칸이 없다)는 전과 같이 글로 찾는다.
- **잠긴 길목.** 가는 길(맵 경로)의 어느 출구가 아직 안 채워진 스위치·아이템 조건에 잠겨 있으면, 표시는 닫힌 출구 대신 **그 조건을 지금 채워 줄 수 있는 이벤트**에 선다
  (이 맵에 있으면 그 이벤트, 다른 맵이면 그리로 가는 문; 채워 주는 페이지가 또 잠겨 있으면 네 겹까지 거슬러 간다; 채워 주는 이벤트가 없으면 닫힌 출구 — 다가가면 그 문의 잠김 글이 말한다).
  `objectiveTarget.routeUnlockers` · 색인 `lockIndex`(프로젝트의 `maps` 객체마다 한 번, 맵·이벤트 수가 달라지면 다시). 판(`options.session` 의 `switches`·`inventory`)을 안 주면(편집기·빌더 검사) 잠금을 읽지 않는다.
  전에는 닫힌 길목에 표시가 안 붙어 화살표도 빛무리도 없었다(r1-fun 3순간 · jrpg-x1 3순간).
- 목표 명령·세션·저장 칸·체크포인트·잠긴 길목 왕복 계약은 통합 테스트로 검증.

## Roguelike run kernel and field rooms (Phase 0–3, 2026-08-24)

- `PlaySession.roguelikeRun` is optional runtime-only state, not authored project data. Version 1 stores `{ version, runId, seed, floor, status, flags, roomResetCounts, roomEventGenerationKeys, currentRoomId? }`; status is `active | completed | failed | abandoned`. `roomEventGenerationKeys` is saved so loading in the same room generation does not resurrect consumed one-shot events; old v1 saves without it normalize to `{}`. The pure authority is `src/project/roguelikeRun.ts`.
- `runControl` event commands own the lifecycle: `start`, `advance`, `end`, `setFlag`, and `resetRoom`. Start normalizes the seed to uint32 and the floor to 1–9999; advance is forward-only (minimum +1) and clamps at 9999. When start omits `seed`, the interpreter consumes the session `misc` RNG stream, so save/load still controls the random sequence. Mutating commands are no-ops once no active run exists.
- `resetRoom` increments `roomResetCounts[roomId]`; an omitted id uses `GameMap.roguelikeRoom.roomId` when configured and otherwise the current map id. Play mode and `run_scene_test` consume the generation key `{ runId, seed, floor, roomId, resetCount }` and rebuild field-spawn runtime whenever it changes. Start, floor advance, run end, and room reset therefore refresh field encounters, action-combat enemy HP/projectiles, and eligible authored event runtime surfaces at the same boundary.
- Optional `GameMap.roguelikeRoom` assigns deterministic encounter slots to existing `fieldSpawns`. Each slot chooses one floor-eligible choice by seeded weighted selection; spawns not named by any slot remain always active. Identical run seed/floor/room/reset inputs produce the same selection. During an active run, field-spawn kills are room-generation state and do not write permanent `killedFieldSpawns` survival progress.
- Phase 3 resets each `roguelikeRoom` map's authored event self switches and `Erase Event` membership when its room generation changes, then rebuilds event positions, auto/parallel/page-route state, graphics overrides, and autonomous movers in both play mode and `run_scene_test`. `resetEventState:false` preserves those event states. It deliberately does **not** reset global switches, inventory, storage-chest contents, map tiles, or other session systems; use self-switch/`Erase Event` one-shot pages for conventional regenerating room loot.
- `run` conditions support active/inactive, floor comparison, boolean run flags, and terminal result. The evaluator is shared by interpreter forks, page resolution, story explanation, and troop-condition evaluation.
- Save snapshots preserve and normalize the optional run state. Legacy saves omit it safely; malformed or unknown versions are dropped instead of entering live session state.

## P1 daily-weather transition authority (2026-08-25)

- `startSession` resolves the initial calendar day's deterministic weather after the session RNG seed exists and mirrors it to `m2Runtime.screen.weather`, so the first playable frame and the weather render layer agree.
- `transitionToNextDay` runs `shipping → calendar → dailyWeather → rainWatering → farm → energy → makers → animals` on its cloned draft. `applyDailyWeatherForDate` resolves the destination day, `waterFarmPlotsForDailyWeather` waters rain/storm plots for that exact day key, and only then may `syncFarmPlotsToDate` grow crops. Disabling the package clears both `PlaySession.dailyWeather` and the Phaser screen target (`none`).
- The receipt includes `weather` and `wateredPlots`. Any later stage failure discards the whole draft, including weather, visual state, watering, and growth.
- Forecast calls remain pure and never populate a save field or consume `session.rng.streams`; current-day weather alone is saved.
- Save5 persistence validates and restores `dailyWeather` cleanly across day transitions.
- `lifeCalendarHudLines` derives compact runtime HUD lines from the same session/project authority: year/season/day/time, current weather, the authored number of future forecast days, and the nearest reachable character/event birthday. Birthdays beyond a custom `daysPerSeason` are omitted. `playSceneMapRuntime.syncRuntimeState` publishes these lines and `RuntimeDomOverlay` renders them as a bounded multiline glass panel.

## Event audio state (U14)

- `playAudioCommand` forwards optional channel, normalized per-track `volume` and `fadeInMs` through the engine's unlock queue. Gain remains independent of user group-volume changes and survives loop-channel save parsing/resume. Omitted gain means 1, including same-track ordinary play and map entry; the engine resets an earlier layer gain without restarting the element, matching the omitted gain saved in session state. Explicit gains retain their prior meaning. Map entry (`startMapBgm`) also forwards the resolved `fadeInMs`, including an explicit 0, onto the session BGM and the play request. An omitted map fade stays omitted so the engine default still applies. Battle exit restores that saved fade with the rest of the field track.
- `BattleAudioSession.fieldBgm` retains the complete immutable `AudioTrackState`, including loop and volume. Battle exit restores that same track to both the engine and session, including volume 0 and same-track battles. Engine restore explicitly targets BGM, so a saved loop flag cannot redirect the request to SE.
- Blocking and parallel scene consumers preserve the channel; native battle callbacks also carry playback options and the optional stop channel. A BGM-only stop leaves BGS/ME/SE session state and playback untouched.
- System-audio overrides belong to `session.m2Runtime.system`, with only `system_audio:field`, `:battle`, `:defeat` and `:escape` persisted in the optional save `systemAudio` record. No project record is mutated, and old saves may omit it. The battle DOM/juice path receives its owning audio session explicitly; there is no module-global result override or enter/exit cleanup dependency.
- Field overrides replace only the project fallback, never an explicit map/ancestor custom track or silence. Battle entry and result cues resolve their corresponding session override at consumption time. This repair does not expand unsupported M2 troop-command execution or unrelated battle result lifecycles.

## NPC schedules, relationships, and social economy

- **NPC schedules (`src/player/npcSchedules.ts`):** Authored on `GameEvent.schedule`; live state on `PlaySession.npcActivities` and `npcScheduleStates`. Throttle carries excess time (`min(elapsed - TICK, TICK - 1)`); erased/removed events (`runtimeEventGone` in `src/project/runtimeEventState.ts`) are skipped; `retryBlockedSteps` (`MAX_BLOCKED_STEP_RETRIES = 8`) applies only to `movement.type === "living"` A* paths. Matches by `timePhase`, `hourRange`, `season`, `dayRange`, and `weather` (no weekdays).
- **Discrete relationship state (`src/project/relationshipState.ts`):** Ordered enum `single | dating | engaged | married` on `PlaySession.relationships`, keyed by `resolveSocialKey` (absent key = `single`). Mutated only via `setRelationship` (interpreter + `battleEvents.ts`); condition `relationshipAtLeast`. Battle write-back carries only keys touched in battle (`state.relationshipWrites`) and routes through `setRelationshipState` so clearing to `single` deletes the key. `normalizeRelationships` drops out-of-enum entries on load.
- **Friendship, gifts, birthdays, and social shops (`src/project/socialKey.ts`, `friendship.ts`, `characterProfiles.ts`):** `PlaySession.friendship` (0..1000), `dailyGifts`, and `dailyTalks` are keyed by `resolveSocialKey(event, explicitNpcKey)` (explicit `npcKey` → `event.characterId` → `null`, never raw `event.id`). `system.giftSystem === true` enables Talk/Gift/Cancel (+80/+45/+20/−20, ×2 on birthday when `gameTime` is enabled); `GameEvent.talkFriendship` (+10 default) runs once per day on talk. Optional `project.characters[characterId]` supplies default `displayName`/`birthday`/`giftPrefs`/`giftResponses`. `GameEvent.socialShop { minFriendship, priceMultiplier }` discounts buy prices when bond qualifies.
- **Shop stock, haggling, shopkeeper, and merchant gold (`src/project/shopStock.ts`, `haggle.ts`, `src/player/playSceneShop.ts`):** Seasonal `stock[]` (`priceBySeason` → `priceOverride`) falls back to legacy `itemIds`. `ShopEconomyConfig.haggleEnabled` / `shopkeeperEnabled` store daily state in `shopHaggleState`, `shopShelf`, `shopReputation`, `shopLastRestockDayKey`, `shopMerchantGold`, and `shopPawnTickets`. Optional `shop.merchantGold` defaults to **100** (except Emerald/monster-collect shops when unauthored: `EMERALD_SHOP_OPEN_PURSE = GOLD_MAX` without storing purse state).

## Life-sim runtime (P0–P2: energy, shipping, bundles, makers, animals, farming)

- **Pure P0–P2 authorities:** `src/project/energy.ts`, `shipping.ts`, `bundles.ts`, `lifeSkillProgress.ts`, `makers.ts`, `dailyWeather.ts`, `farmAnimals.ts`, `fishing.ts`, `seasonalForage.ts`, `collections.ts`, `museum.ts`, and `src/player/farmingWeather.ts`. All packages are opt-in and no-op when omitted.
- **Atomic day transition (`src/player/dayTransition.ts`):** Fixed order: prior-day shipping settlement → calendar advance → daily weather & rain watering → farm growth → new-day energy restoration → maker advancement → animals care advance. `PlaySession.dayTransitionLastDayKey` prevents duplicate source-day settlement. Failures discard the draft and show `day-transition-error` without advancing live state.
- **Daily weather (`src/project/dailyWeather.ts`):** `resolveDailyWeatherForDate` hashes session seed + `calendarDayKey` with a local PRNG (never touching `session.rng.streams`) and writes one day to `PlaySession.dailyWeather`. `waterFarmPlotsForDailyWeather` waters eligible tilled plots on positive rain/storm.
- **Farm animals (`src/project/farmAnimals.ts`):** Validates species/building/item refs and herd capacity before mutating; daily advance requires both same-day feed and pet receipts.
- **Farming & tools (`src/project/toolActions.ts`, `farmModel.ts`, `src/player/farming.ts`, `playSceneFarming.ts`):**
  - `system.toolActions` maps tools to till/water/chop/mine/fish (fallback to legacy hoe/wateringCan when absent). `heldToolItemId` counts `equippedToolItemId` only while `inventory[id] > 0`.
  - `PlaySession.farmPlots` stores per-tile `{ tilled, watered, cropId, plantedDay, stage, dead, growthDays }` (never mutates map tiles). `renderFarmOverlays` draws `farmland` / `farmland_watered` autotile groups from the map's tileset (`src/project/defaults/farmlandGroup.ts`), skipping out-of-bounds plots.
  - `cropGraphicStages(crop)` derives bundled crop sprites at read time without persisting them (`normalizeCropRecord` must not bake inferred stages); `cropGraphicIndexForStage` reserves the last frame for the harvest-ready stage.
  - `interactWithIntent` resolves dead/missing crops first (hoe clears), then harvests ready crops regardless of held item, then runs the tool/seed intent. `canOccupySpatialFootprint` (`spatialOccupancy.ts`) includes `session.farmPlots`.
  - Life Ledger (`생활 장부`) shows `출하`/`꾸러미`/`생활 기술`/`가공 설비`/`동물 돌봄` plus `수집 도감`/`박물관`/`공간` tabs when authored.

## Calendar, rest menu, encounters, and field spawns

- **Optional clock (`system.timeSystem`):** When omitted or `enabled: false`, no wall clock ticks and time HUD/conditions stay inert. When enabled, `PlaySession.gameTime` (`{ minute, hour, day, season, year }`) drives `resolveTimeSystem`, `advanceGameTime`, `sleepGameTimeUntilMorning`, optional `forceSleep`, and `onDayEnd`.
- **Rest menu 「쉬기」 (`src/project/restMenu.ts`, `src/player/restMenuRuntime.ts`, 2026-10-30):** Opt-in `system.timeSystem.restMenu { enabled, allowOnMaps?, targets?, recoverHp? }` adds ESC `rest` command; refuses during active pursuit or on unsafe maps when `allowOnMaps: "safe"`. Runs fade → `applyAdvanceTimeStep` → optional HP refill → surface refresh.
- **Bestiary 「도감」 (`src/project/bestiary.ts`, 2026-10-31):** `session.bestiary { seen[], defeated{}, noted[] }` persisted via `saveSlots`, updated by `recordBestiaryBattle`.
- **Session RNG (`src/util/rng.ts`):** `PlaySession.rng` keeps one seed + independent `encounter`, `battle`, `movement`, `misc` streams consumed via `nextSessionRandom(session, stream)`.
- **Encounters & field spawns:** `GameMap.encounterTable` overrides legacy `troopIds` (supports weight, switch, variable, level, rect, `timePhase`, `season`, `terrainId`). `GameMap.fieldSpawns` (`src/player/fieldSpawns.ts`) spawns runtime-only map events (not saved), supporting `timePhases` filtering.
- **Action combat:** Opt-in dual gate (`system.actionCombat.enabled && map.actionCombat`); see [runtime-action-combat.md](runtime-action-combat.md).
- **Timer condition pages (`src/player/playSceneSchedulers.ts`, 2026-10-31):** `updateRuntimeTimers` triggers a once-per-second `refreshRuntimeEntities` when visible timer seconds change on maps with `timerConditionPages`, and clears `autoStartedKeys` while a timer-gated auto page is inactive so re-arming the timer retriggers it.

## Save slots (20 manual + autosave), runtime overrides, and followers

- **Manual save slots & autosave (`src/player/saveSlots.ts`, `autosave.ts`, `#5558`):**
  - **`SAVE_SLOT_COUNT = 20`** (`SaveSlotIndex = 1..20`, `SAVE_SLOT_INDICES`). Cloud save bridge (`src/player/storeCloudBridge.ts`) mirrors `"1".."20"`, `"auto"`, and `"clear"`.
  - A dedicated read-only autosave slot lives under `"{ns}:save-slot:v5:auto"` (`savedBy: "manual"|"auto"`, `autosaveTrigger: "transfer"|"battleVictory"`). Triggers: map transfer completion (`transferTo`) and idle post-battle frame (`requestAutosaveWhenIdle` → `flushPendingAutosave` after the launching event finishes its post-battle commands). Skips when `m2Runtime.access.save === false` or cutscene-locked, debounced 5s (`AUTOSAVE_DEBOUNCE_MS`).
  - Persistence is a four-boundary codec: `createSaveSnapshot` → JSON storage → `parseSessionRecord` → `applySaveSnapshot`. Optional fields (`messageWindowSettings`, `m2Runtime.screen.freeze`, `memorizedBgm`/`memorizedBgmVolume`/`memorizedBgmFadeInMs`, `erasedEventIds`, `actorCharacterResourceIds`, `actorNicknames`, `actorFaceResourceIds`, `actorBattleCommands`, `actorParamBonuses`, `actorStateIds`, `monsterInstances`/`monsterParty`/`monsterBox`/`actorSkillPp`/`monsterFieldPoisonSteps`/`monsterCareSteps`/`monsterCareDaily`, `mapBackground`) cross all four boundaries cleanly without bumping schema version.
  - **Event menu lock (`src/player/eventMenuLock.ts`, 2026-10-30):** ESC menu is locked while a foreground event runs (unless `messageWindowSettings.allowEventMovementDuringWait`) and for `EVENT_MENU_SETTLE_MS` (350ms) after completion.
- **Monster collection & out-of-battle care:** `monsterParty` (max 6) overflows to `monsterBox`; instances store IVs, level/EXP/friendship, live HP/status/moves/PP, and `pendingSkillIds`. `applyGen1FieldPoisonStep` ticks every 4 steps down to 1 HP. `applyCareItem` / `applyWalkCareTicks` implement `ItemRecord.careProfile` and `system.monsterCare`.
- **Field followers & companions (`src/project/followers.ts`, `src/player/playSceneFollowers.ts`):**
  - `PlaySession.followers` + `followerTrail` (`MAX_FOLLOWER_TRAIL_POINTS = 64`). `system.companions` configures `gap`, `maxCompanions`, `overflow` (`reject`|`replaceOldest`), `formation` (`line`|`beside`), `sceneFormation` (`nearest`|`abreast`, anchored to `sceneAxisFacing`), `clearOnTransfer`, `fromParty` (`syncPartyFollowers`), and `monsterFollowers` (default true, HGSS 1-tile follow locked to hero `moveProgress`).
  - Follower visual coordinates interpolate smoothly per frame (`updateFollowerSpriteMotion`); use `charsetFollowerGraphic(textureKey, characterIndex)` (never raw `pattern` numbers — Animal sheet index 0 is dog, index 1 is cat).
  - `changeParty { action: "lead" }` moves an actor to `partyActorIds[0]` (ignored inside battle events).
- **Field movement, ledges, counters, nearby targets, and town life:**
  - **Ledges:** `TilesetDef.ledgeDirections` hops 2 tiles via `tryStartLedgeHop` (`jumpHop`).
  - **Counter talk (`src/player/counterActionTarget.ts`, `src/project/counterTiles.ts`):** Action button, zone prompt, pointer move, and `sceneTestRunner` reach up to 2 tiles across `TilesetDef.counterTiles` (or default furniture counter heuristics) to trigger visible `action` events without crossing walls/ceilings/relief mismatches.
  - **Nearby action/foe fallback (`src/player/nearbyActionTarget.ts`, 2026-10-31):** When front/counter/underfoot finds nothing, picks adjacent/diagonal `action` events or contact battle events (`isFieldFoeView`), prioritizing current objective markers.
  - **Number input cancel:** Esc/X cancels `inputNumber` (`NUMBER_INPUT_CANCELLED = -1`) without modifying the variable or taking the wrong-answer branch.
  - **NPC walk tempo & ambient life (`src/project/characterMotion.ts`, `src/player/npcStroll.ts`, `playSceneAmbientFlyers.ts`):** Speed 1..8 = 640/480/320/240/200/160/80/80ms (hero 160ms); command routes chain steps without frequency waits; `custom`/`random` pages use natural stroll rhythms; `movement.type: "fly"` drives pixel-space birds that perch on roofs/ground and take off when approached.
  - **Input capture (`src/player/keyBindings.ts`):** `isInputCapturingSurfaceActive` lists `dialogue-box`, `runtime-choices`, `runtime-input-number`, and `runtime-name-entry`.

## Lighting, day/night tint, weather, and map animations

- **Lighting (`PlaySession.lighting`, `src/player/playSceneLighting.ts`):** `{ ambient, color?, sources }` persists in save slots; map `defaultLighting` applies on transfer. Sources support fixed tile, `"player"`, `{ eventId }`, `cone: { degrees, facing? }`, and `edge: "hard"` (`LIGHT_FALLOFF_HARD` lantern pool matching circular `withinSightRange`). Event-anchored lights follow sprite alpha (`eventOpacityOverrides` persists route `changeOpacity` until page change/map reset). Single `CanvasTexture` darkness mask recomposes only when lighting signature changes.
- **Day/night tint (`src/player/playSceneTime.ts`):** Layered below darkness mask; pauses during menus, turn/tactics battles, and cutscene lock (`isGameTimePausedForRuntime`).
- **Weather & parallax (`src/player/playSceneWeather.ts`, `weather/weatherModel.ts`, `weather/fogTexture.ts`):** `PlaySession.m2Runtime.screen.weather` (`none|rain|storm|snow|fog`) persists in saves; fog uses 3 seamless 256² noise layers. `session.mapBackground` persists non-default parallax overrides.
- **Map battle animations (`src/player/playSceneMapAnimations.ts`):** Transient `showAnimation` overlays above events and below darkness (not serialized).

## Native event expansion runtime (`#5557`, 2026-11-30)

Native execution for the 19 expansion commands added in `68b13af10` lives alongside `playSceneInterpreter.ts`:
- `src/player/playSceneFloatingText.ts` — non-blocking overhead floating text (`floatingText`).
- `src/player/playSceneExpansionRuntime.ts` — 2nd-wave 8 commands (`setStringVariable`, `inputText`, `readDocument`, `actionGauge`, `locationBanner`, `speechBubble`, `pushPullObject`, `impactFrame`).
- `src/player/playSceneExpansionRuntimeV3.ts` — 3rd-wave 10 commands (`inspectHotspot`, `combinationLock`, `characterLeap`, `throwProjectile`, `toastNotification`, `bossIntroCard`, `radialChoiceWheel`, `scrollingText`, `visionCone`, `crisisCountdown`).

## Editorial title screen (2026-08-26)

- `src/player/titleScreen.ts` renders the game-start surface with the stable editorial root `rm-title-screen-editorial`. With no authored `logoSubtitle` and no `logoStyle`, the kicker is `A NEW ADVENTURE` and the line under it is `이야기가 시작되는 곳`. An authored `logoSubtitle` replaces both lines and sits under the title, even when `logoStyle` is omitted (the editor's "기본" logo style). Keep the authored title/menu/resource behavior intact while preserving this calmer story-opening composition; do not restore the oversized crest, technical key-help copy, or saturated RM-style menu chrome.
- **오프닝 효과 층 (2026-09-25):** 키아트 위 WebGL 효과(빛내림·알갱이·칼날 반사·물결·안개)와 로고/메뉴 질감, AI 키아트 생성·비전 맞춤은 [title-opening-effects.md](title-opening-effects.md).
- Browser acceptance must open the actual test-play window and inspect the rendered title surface rather than relying on the System-tab preview alone.

## playerTouch trigger contract (2026-08-20)
- `playerTouch`(및 `touch`) 맵 이벤트는 세 경로로 발동한다: ① **밟기**(`playSceneMovement.ts` → `fireTouchTriggers`), ② **부딪힘**(`priority: "same"` 이벤트에 막힘 → `firePlayerTouchEvent`), ③ **transfer 연계**(착지 즉시 재발동 위험은 lint `transfer-retrigger` 경고). **밟기형(priority≠"same") 이벤트는 통행 가능 타일에 놓아야 한다**(lint `playerTouch-impassable`).
- **대각선 이동 (`src/player/input.ts` `resolveDiagonalStep`, `playSceneMovement.ts`):** 양쪽 직교 칸뿐 아니라 대각선 목적지와 모서리 칸 같은 층 인물까지 검사해, 모서리에 벽·인물이 있으면 열린 축으로 미끄러지고 양쪽이 막히면 제자리 회전 + 접촉 발동한다.

## Selected-event runtime sandbox (2026-07-30)
- `eventTestSandbox.ts` starts from `projectWithoutEventDrafts(liveProject)` and injects only the selected event's current working body. Spawn selection prefers passable, unoccupied cells in down/left/right/up order, then Chebyshev rings.
- `openSelectedEventTestModal` must not call `store.flush()`: it uses `beginReadOnlyProjectSnapshot`, copies `PlaySession`, and launches `renderPlayer` with `initialEventTestId` (`test/selectedEventTestModal.test.ts`).

## P2 spatial runtime and saves (2026-08-25)

- **Linked-home Life Ledger (`lifeLedger.ts:animalEntries`, `spatialPlacementTransactions.ts`):** Reassignment updates only the exclusive home reference while retaining care/production state. Occupied-building demolition requires a 4s second-activation arm bound to live `PlaySession` and menu lifetime (`invalidateLifeLedgerConfirmationContext`); voluntary demolition gives no refund. Coverage: `test/animalHousingAuthoringUi.test.ts`.
- `spatialPlacementTransactions.ts` preflights map permission, rotated footprint bounds/passability/collision (`spatialOccupancy.ts`), gold, item costs, and overflow before committing. Decoration placement consumes 1 item; removal returns 1.
- `saveSlotSpatialValidation.ts` + `spatialPlacementRestore.ts` validate and restore placements; explicit `{}` keeps a cleared layout empty, while legacy saves omit the field and keep `startSession` defaults.
- Farm building/decoration overlays resolve textures via `resolveSpatialGraphicTexture` and rebuild through `refreshRuntimeSurfaces`.


## 공포 게임 제작 기능 (2026-09-05)

선택적 `session.horror`와 `eventLocations`로 추격·가구·은신 상태를 세이브에 보존한다. 데이터·런타임·저작·검증 계약은 [horror-authoring.md](horror-authoring.md) 참조.

### 메뉴 PR 통합 검증 (2026-09-05)

Esc 메뉴의 대상 유지·회복량 미리보기와 메뉴 입력 회귀 수정을 함께 적용한다. 대상 버튼의 사용 가능 여부는 `canUseMenuItemOnActor`를 따르고, 스위치 아이템은 남은 ally scope와 무관하게 바로 사용한다. 메뉴를 다시 열 때는 표시되는 레일 명령과 내부 명령을 동기화한다. `status-menu-adversarial.spec.ts`는 사용 뒤 유지되는 대상 화면에서 HP·잔량을 확인한 후 취소로 목록에 돌아오며, OS 키 반복 차단과 효과의 저장→로드→재저장을 계속 검사한다.


#593 후속 커밋은 선택 행에 공통 규칙과 같은 `border-radius: 3px`, `margin: 0`, `min-height: 0` 및 `bottom: auto`를 명시한다. 따라서 CSS 실사용 기준선은 상점 PR의 원래 기준선을 유지하며 메뉴의 속성 누락 검사는 통과한다.

## Game menu designs and information ownership (2026-09-18)

`system.menuUiStyle` now accepts eight registry IDs: `workbench`, `party-first`,
`party-first-warm`, `hub`, `sheet`, `classic`, `journal`, `ribbon`. Missing/unknown
values still resolve to workbench; normalization omits the explicit default.
Classic uses separate blue windows; journal uses a paper palette with the landing
rail on the right; ribbon uses four party cards and a six-column bottom rail.
They share the existing detail controller and authored/runtime state boundaries.

- `playerStatusMenu.ts` omits the decorative side party on pages with item facts,
  equipment stat comparisons or tabs. Effect/eligibility/consumption information
  is machine-derived and must not be replaced by an authored description/footer.
- The legacy `status-menu-party` panel belongs to the party submenu (or workbench
  preview). It must not also mount on a skin's own landing overview/strip.
- `adoptStatusMenuPanel` preserves focused rail buttons while updating their label
  and summary text. Inventory kinds and party health must reflect the current
  session after item use. Hub system summaries receive the real wait-mode value.
- `focusMenuArea` passes the skin's column count when refreshing footer copy;
  returning with Left must not advertise Right-to-enter for a grid rail.
- Shared skin presentation is in `src/styles/runtime/statusMenuSkins.css`; new
  editor previews are actual player captures in `public/assets/ui/menu-skins/`.

Browser proof: `node scripts/qa/runtime/menu-design.probe.mjs` exercises the skins with real keyboard input and three viewport sizes.

### Four era-inspired menu windows (2026-09-18 follow-up)

The registry includes era skins (`retro-2000`, `retro-2003`, `classic-xp`, `classic-vx`) in `statusMenuLegacySkins.css` alongside `pixel` (default) and the other menu styles (`statusMenuSkins.css`). Optional `partyArt: "character"` resolves party walking sprites through `resolvePlayerSpriteResource` / `applyCharsetFrameCrop` with face fallback. Previews live under `public/assets/ui/menu-skins/<id>.png`.

## Player options, inventory views and honest shop services (feature16, 2026-09-21)

- ESC → 시스템 → 설정 opens `src/player/playerOptionsDetail.ts` through the existing keyboard-owned
  detail controller in every menu skin. Semantic buttons use `player-option-*` test IDs.
  BGM/SE ±10%, dialogue slow/normal/fast, and **ESC menu motion only** are device preferences;
  this is not a global flash-reduction promise. OS reduced-motion still takes precedence.
- `src/player/playerPreferences.ts` uses `oprn:player-preferences:v1`, independent of project namespaces,
  sessions and save slots. Invalid values default/clamp; failed Storage writes retain the
  in-memory setting and report that persistence failed. Audio singleton creation reads these
  values; options immediately call `AudioEngine.setVolume` for both groups. Menu cue volume
  also follows SE. Dialogue applies the speed multiplier to default and authored `\s[n]`
  delays, preserving explicit pauses and manual page advance.
- Inventory view state belongs to each menu controller, never `session.inventory`. At the
  end of the item list, `inventory-filter` cycles all / field-usable types / equipment / other;
  `inventory-sort` cycles authored / Korean name / descending quantity. From the first action,
  Up twice reaches filtering. Actor eligibility is still decided by actual item-use logic.
  Unknown positive stacks remain visible in all/other. Controls survive empty results;
  the controller clamps the cursor and retains the activated control across list rebuilds.
  All twelve skins share these buttons, item targeting and keyboard ownership.
- Key items in non-monster genres (2026-10-30, Joseon mystery demo 「해원」: ten evidence items sat in one list with
  mugwort tonics). `isKeyItem` (`src/player/playerBagPockets.ts`) = `pocket === "key"`, or no pocket, not equipment,
  `occasion: "never"` and price 0 (`author_mystery_case` evidence already matches). When the player holds any key
  item (`holdsKeyItems` — not "the database has one": every default project ships shared keys and letters),
  `inventory-filter` cycles all / 중요한 물건 / usable / equipment / other (default view stays all), and key items
  leave the 「기타」 filter. Otherwise the old four filters stay; a stored `key` view falls back to all.
  `presentItem` with `itemIds` omitted and every `options[].itemId` a key item (an evidence prompt) lists only held
  key items (`presentableItems(session, command, project)` — stop and resume pass the same `state.project`); a gift
  prompt with an ordinary item among its options, or no options, lists the whole inventory as before. Editor item basics card: toggle
  「중요한 물건」 (`db-field-item-key`, writes `pocket: "key"` / clears it). Assistant: `upsert_item.pocket`
  description and recipe `key-items`.
- The split shop no longer duplicates buy/sell navigation with fake upgrade/exchange actions.
  Existing real `shop-tab-buy` / `shop-tab-sell` handle supported modes; buy-only and sell-only
  shops cannot show the other service. No crafting, cart, transaction or save schema was added.
- Validation: `npm run qa:runtime -- --scenario feature16-player` (`test/fixtures/feature16Player.mjs`).

## 도트 비교 상점 — 상점 UI 기본값 (2026-09-27)

- 명령에 `shopUiPreset` 이 없으면 `"pixel"` 이다(`src/project/shopUiPresets.ts` 의 `DEFAULT_SHOP_UI_PRESET`).
  예전 암묵 기본값 `classic` 은 상세·파티 창을 숨겨 장비를 사도 무엇이 오르는지 안 보였다.
  `"classic"` 을 **명시적으로 저장한** 명령은 그대로 classic 이다. 프리셋 목록·로드 검증·편집기 선택지는
  모두 `SHOP_UI_PRESETS` 한 곳을 본다(예전에는 세 곳에 문자열 배열이 따로 있었다).
- 표현: 도트 글꼴(`--runtime-pixel-font`) + 여러 장의 창 + ▶ 커서. 스타일은 `shop.css` 끝의
  `.runtime-shop-preset-pixel` 블록이 소유한다. 320×240 급(≤460px 또는 ≤360px 높이)에서는 한 장의 표면으로 합친다.
- 배치는 RM2003 상점(EasyRPG `Window_ShopParty`)을 따른다: 왼쪽 목록, 오른쪽 위 **파티 창**, 그 아래 **비교 창**,
  아래 **설명 창**(설명 + 보유/장착 수)과 **소지금 창**. 격자는 `.runtime-shop-items-shell` 의 CSS grid 가 소유하고
  (`.runtime-shop-main` 은 `display: contents`), 글자·행 높이·간격은 `--play-scale` 배율을 따른다.
  상단 바와 프롬프트 창은 이 프리셋에서 **시각적으로만** 숨긴다(탭·결정·수량 입력·키 힌트는 포커스 링과 테스트 계약이라 DOM 에 남는다).
  목록 행에는 비교 표시를 두지 않는다(행마다 ▲▼ 네 칸을 달았던 첫 판은 읽기 어려워 걷어 냈다).
- 수치의 원천은 기존 `previewShopEquipment` 하나다. `src/player/shopPartyFit.ts` 가 그것을 표시로 바꾼다:
  - `partyFit` → 파티 카드의 동료별 판정과 두 줄(`lines`, 절댓값 큰 순 최대 두 능력치. 예: 방어 +7 / 민첩 −2).
    장착 불가·장비 고정은 한 줄 사유, 같은 장비는 「장착 중」.
  - `bestFitActorId` → 비교 창의 기준 동료. 파티 카드나 상세 창에서 동료를 직접 고르면(`comparisonPinned`) 그 선택을 유지한다.
  - `recoveryPreview` → 회복 아이템이면 파티원별 현재 HP/MP 와 사용 후 값(산식은 `playerItemUse` 와 같다).
- 파티 카드(`partyPreview(scene, { cards: true, onActor })`)는 필드와 같은 charset 을 정면으로 걷게 한다
  (`shopPartyWalker` → 공용 `partyWalker`, CSS 변수 `--party-walk-0..2` 순환, 타이머 없음). 장비할 수 없는 동료는 회색으로 멈춘다.
  카드는 버튼이며 Tab 포커스 링(`shopDecisionInput` STOCK_GROUPS)에 들어간다. 런타임은 포인터를 막으므로 결정키로 고른다.
- 비교 창(`shopComparisonSummary(..., { statement })`)은 고른 동료 한 명의 명세서다: 걷기 그림 · 이름 · Lv ·
  「부위 현재 장비 → 새 장비」, 능력치마다 「현재 → 변경 후 ▲▼ ±차이」(떨어지면 빨강), 얻고 잃는 특수 효과 태그.
- 크기별: 640×480 급은 같은 배치에서 명세서 초상만 뺀다. 320×240 급은 목록 · 한 줄 파티 창(걷는 그림 + 한 마디) ·
  설명/소지금만 두고 명세서는 「상세 / 장비 비교」 창에 맡긴다. 공용 압축 규칙이 파티 창을 숨기므로 프리셋이 되살린다.
- 세션·세이브·거래 규칙은 바뀌지 않았다. 「구매 후 장착」 같은 새 거래 경로는 없다.
- 시각 증거: `node scripts/qa/runtime/shop-surface-shots.mjs [--preset <id>] --out <dir>` 은 출하 플레이어로
  같은 픽스처를 띄워 입구·무기·갑옷·회복약과 640×480·320×240 을 찍는다. 이번 전후 비교는 `verify-shots/shop-modern/`.

## 도트 창 통일 — ESC 메뉴·장비·아이템·여관·전투 결과 (2026-09-28)

상점 기본 프리셋 `pixel` 과 같은 창 체계(청색 도트 창 · 이중 흰 테두리 · 손가락 커서 · 걷는 파티 ·
「현재 → 변경 후 ▲▼」)를 나머지 런타임 화면의 기본값으로 넓혔다.

- ESC 메뉴 기본 스킨이 `workbench` → **`pixel`**(`MENU_SKINS.pixel`, `DEFAULT_MENU_SKIN_ID`).
  `menuUiStyle` 을 저장하지 않은 프로젝트는 새 기본을 따르고, `"workbench"` 를 **명시적으로 저장한** 프로젝트는 그대로다
  (저장 정규화는 기본값 `pixel` 만 지운다). 스킨 플래그 `partyStats` 가 도트 창 계열 표시를 켠다.
  - 첫 화면(landing party): 파티 창 = 걷는 그림(`player/partyWalker.ts`, 상점 파티 카드와 같은 구현) · 이름 · 직업/Lv ·
    상태이상 줄(`PlayerStatusMenuPartyRow.stateNames`, 세션 `actorStateIds`) · HP/MP/EX 숫자와 막대
    (`nextLevel.remaining` = 다음 레벨까지 남은 EXP). 오른쪽에 명령 · 소지금 · 장소 · 시간 · 장 창.
  - 장비: 부위 목록에도 현재 능력치(증감 0 인 `statDelta`)가 서고, 끝에 **「최강 장비」** 행
    (`bestEquipmentPlan` — 부위마다 가진 후보 중 네 능력치 합이 최대인 것, 저주·고정 부위는 건너뜀.
    실행은 `optimizeStatusMenuEquipment` 가 부위별 `transitionActorEquipment` 로 원자적으로 적용). 후보 행 값은
    「공격+12 · 1개」처럼 가장 큰 변화 둘과 소지 수. 비교 행마다 `status-menu-delta`(▲n/▼n).
  - 아이템 대상: 카드에 상태 줄(「독 → 정상」, `previewMenuItemTarget` 의 `stateIds`/`curedStateIds`)과
    회복량 ▲n. 늘어날 막대 구간이 깜빡인다. 제목 문자열(「회복약 · 4개」)은 바꾸지 않았다(여러 테스트의 계약).
- 여관: 메뉴 스킨이 `partyStats` 면 `layoutPixelInn`(playSceneCommerce.ts)이 기존 노드(제목·인사·질문·예/아니오)를
  도트 창 격자로 옮기고 파티 창(`inn-party-row-<actorId>`, HP/MP 「60 → 514 ▲454」)과 요약 창
  (`inn-summary-gold` 「1,200 → 1,120 G」, 회복 합계)을 더한다. 상태 줄의 「→ 정상」은 글자 노드다
  (CSS `content` 가 아니다). 창은 `role=dialog` 이고 이름은 여관 제목, 질문·부족·휴식·기상은 `role=status` 다.
  휴식 암전은 `prefers-reduced-motion` 또는 플레이어 「메뉴 움직임 줄이기」면 페이드 없이 바로 어두워진다.
  거래·휴식 연출·분기 규칙은 그대로다.
- 전투 결과: 승리 + `partyStats` + 포켓몬 전투가 아니면 `syncPixelResultParty`(battleDirectorDom.ts)가 합계 창 ·
  파티 창(`battle-result-party-<actorId>`: 걷는 그림 · Lv 전후 · LEVEL UP · EXP 막대 · 다음 Lv까지) ·
  레벨 업 창(`battle-result-levelup-<actorId>`: HP·MP·공격·방어·정신·민첩 현재 → 오른 뒤 ▲, 새 스킬 MP)을 더한다.
  기존 보상 행(경험치·골드·아이템, 공개 단계·세기)은 전리품 창으로 그대로 남는다. 걷는 그림은
  `battleResultPanel(snapshot, stage, audioContext)` 로 받은 플레이 세션이 있을 때만 그린다(에디터 전투 테스트는 이름 첫 글자).
- 스타일은 `src/styles/runtime/pixelWindows.css` 한 장(색 변수 `--px-*`). 메뉴·여관은 320×240 논리 픽셀,
  전투 결과는 640×480 전투 무대라 두 배 값이다.
- 런타임 QA 하네스에 `systemPatch`(시나리오가 QA 사본의 `project.system` 만 덮는다)가 생겼다. workbench 배치를
  계약으로 보던 시나리오(esc-menu · item-menu · item-care · life-full · dream-explore)는 `menuUiStyle: "workbench"` 로 고정했다.
- 증거: `npm run qa:runtime -- --scenario esc-pixel`(첫 화면 · 대상 · 해독 · 장비 부위/후보 · 최강 장비),
  `--scenario inn-battle-pixel`(여관 · 레벨 업 결과). `verify-shots/runtime-qa/<시나리오>/SUMMARY.md` 를 먼저 읽는다.
## Persistent battle reports and formation (2026-09-21)

Existing `actorRows` and `partyActorIds` save/load paths remain authoritative. Optional `battleReports` is normalized at create/parse/restore and defaults empty for old saves (20 reports, 120 real timeline lines each). Esc → 기록 → 전투 기록 reads completed outcomes; Esc → 파티 → 진형 edits active order and front/back (see [runtime-battle.md](runtime-battle.md)).

Feature16 integration removed fabricated comparison numbers and cart/checkout claims,
stock urgency text and the redundant split heading. Story-mode shortcuts honor
buyOnly/sellOnly; real item comparison and purchase/sale handlers remain authoritative.

## 퀘스트 일지의 긴 문장과 키보드 읽기 (2026-09-24)

`questsDetail`의 요약·상태·단계 행은 `data-quest-row`로 표시한다. 런타임
`statusMenuEdgeDock.css`에서 해당 행만 한 열로 배치하여 긴 제목과 설명의 겹침을 막는다.
일지에는 실행 버튼이 없으므로 `moveSelectedDetailAction`은 quests에 한해 ↑↓ 입력을
목록 높이의60% 스크롤로 처리한다. 기존 선택 가능한 행의 커서/실행 동작은 유지한다.
사건 등록은 기존 상태를 읽는 `define_quest` 그래프 메타를 사용하며, 단순 일지 연결을 위해 `create_quest`로 기존 이벤트를 재컴파일하지 않는다.

## 갤러리와 줄 음성 (2026-09-25)

`system.gallery.enabled` 가 참일 때만 ESC 메뉴 기록에 항목이 생긴다. 표시 이름은
`system.gallery.label` 이고, 비우면 「갤러리」다. 꺼 두어도 커스텀 이름은 남는다.
`showPicture.recordInGallery` 가 참인 그림을 실행하면 `session.galleryUnlocks` 에
리소스 id 가 본 순서로 쌓이고 Save 스냅샷에 들어간다. 같은 그림은 한 번만 남는다.
목록에서 결정하면 `.play-stage` 안의 `gallery-viewer` 가 그 그림을 화면 크기로 연다.

`text.voiceResourceId` 는 그 줄이 열릴 때 음성 파일을 한 번 재생한다. 배경음·효과음 채널은
건드리지 않고, 설정 「대사 목소리」 음량을 쓴다. 파일이 있으면 글자 삑 소리는 내지 않는다.
줄이 바뀌거나 대사창이 닫히면 멈춘다.

## 강하게 다시 하기(New Game+)와 장 표시 (2026-09-26)

- **클리어 기록.** `triggerEnding` 이 엔딩을 실제로 열 때(이름 있는 호출의 조건이 거짓이면 기록하지 않는다)
  인터프리터는 `returnToTitle` 스텝에 `clear: { endingId }` 만 싣는다. 에필로그가 있으면 그 끝의 합성 `ending`
  명령이 같은 값을 싣는다(모듈 WeakMap 표식 — 저작된 `ending` 명령은 클리어가 아니다). 인터프리터는 저장소를 모른다.
  씬(`playSceneInterpreter`·`playSceneSchedulers`)은 `reportEndingClear` 로 레지스트리 콜백 `recordEndingClear` 를
  부르고, 플레이어가 `src/player/clearRecord.ts` 로 localStorage 에 `ClearRecord { endingIds, clearedAt, carry }` 를 쓴다.
- **키.** `clearRecordKey()`(saveSlots.ts) — 세이브와 같은 게임별 규칙: 발행 게임은 `…:lineage:<id>:clear-record:v1`,
  내보낸 게임은 `<saveNamespace>:clear-record:v1`, 편집기는 `oprn:clear-record:v1`. 내보낸 게임끼리 섞이지 않는다.
- **타이틀.** `system.newGamePlus.enabled` 이고 기록이 있으면 `title-new-game-plus` 가 「새 게임」 바로 뒤에 선다.
  이름은 `menuLabels.newGamePlus` > `newGamePlus.label` > 「강하게 다시 하기」. 고르면 `startGame({ newGamePlus: true })`
  → 새 세션에 `applyClearCarry`(project/newGamePlus.ts): carry 로 고른 레벨·경험치/스킬/장비/소지품/소지금만 입히고
  (삭제된 배우·아이템 id 는 버림, 레벨이 오르면 최대 HP/MP 재계산) `session.flags.ngplus = true`.
  스위치·변수·상자·맵 상태·위치는 새 게임 그대로다.
- **엔딩 조건** `{ kind: "newGamePlus", value }` 는 `EndingCondition` 전용(일반 `Condition`/`CONDITION_KINDS` 에는 없다)이고
  트리거 시점의 `flags.ngplus` 를 본다.
- **장 표시.** `system.chapter = { variableId, labels }` — 현재 변수 값의 이름이 ESC 메뉴 머리 `status-menu-chapter` 에 보이고,
  저장 스냅샷 메타 `chapterLabel`(선택, 스키마 버전 그대로 — 옛 세이브는 필드 없이 읽힌다)로 남아 불러오기 카드
  `save-slot-N-chapter` 에 보인다.
- 검증: `node scripts/runtime-qa.mjs --scenario ct-ngplus`(픽스처 `scripts/qa/runtime/ct-ngplus-fixture.mts` 는 runTool 만 쓴다).

## 탈것 — 소형선·대형선·비행선 (2026-09-26) + 초코보·광산 수레·뗏목 (2026-10-15)

- `VEHICLE_IDS` 는 boat·ship·airship·chocobo·cart·raft. `system.vehicles[].id` 가 넓어졌을 뿐 생략 = 탈것 없음(옛 프로젝트 동작 그대로). 통행 규칙·그림(`vehicleSheet`: 초코보만 Animal 시트)은 `vehicleCanEnter` 주석과 `openwiki/editor-ai-tools.md` 「걷는 탈것 셋」.

- **저작.** `system.vehicles?: { id: "boat"|"ship"|"airship"; characterIndex; mapId?; x?; y? }[]` (생략 = 탈것 없음, 기존 프로젝트 동작 그대로).
  정규화 `normalizeVehicleConfigs`(`src/project/vehicles.ts`)가 화이트리스트에 들어 있어 왕복에 살아남는다. 편집기 도구 `place_vehicle`.
- **세션.** `session.vehicle?: { boardedId?; positions?: { [id]: { mapId, x, y, direction? } } }`. 탄 탈것은 주인공과 한 몸이라 위치를
  적지 않고, 세운 자리는 positions → 저작 위치 순으로 푼다(`vehicleLocation`). 세이브 스냅숏 `session.vehicle` 은 있을 때만 쓰고,
  불러올 때 없으면 **지운다**(이전 세션의 탑승을 끌고 오지 않는다). 파서 `parseVehicleSessionState`.
- **타기·내리기** (`src/player/playSceneVehicles.ts`). 걷는 중 확인 키는 정면(없으면 발밑)의 세운 탈것이 조사보다 먼저다.
  타면 주인공이 그 칸으로 옮겨 가고 `resolvePlayerSpriteResource` 가 `tex_easyrpg_charset_vehicles` 의 칸을 돌려준다;
  `syncFollowerSprites` 는 탑승 중 동료를 그리지 않는다. 탄 채로 확인 키는 내리기뿐이다: 배는 정면의 걸을 수 있고 막는
  이벤트가 없는 칸으로 내리고 배는 그 칸에 남는다; 비행선은 통행 가능한 칸이면 그 자리에 내려앉는다 — 지형 기록이 있는 칸(태그 1..N)은 그 `airshipLand` 를 따르고, 태그 0 보통 땅은 기록이 없어 허용이다. 기본 지형 기록은 **순서 = 타일셋 태그 − 1** 로 [물(배 허용·착륙 불가), 모래, 눈, 돌] 이다(2026-09-27 이전 기본값은 [초원, 숲, "사막"=terrain_water] 이라 기본 물 위로 배가 못 다녔다; 저장된 프로젝트는 자기 기록을 그대로 쓴다).
  내리면 동료 궤적이 `placePlayerOnCurrentMap` 으로 새로 깔린다. 명령 `Get On/Off Vehicle` 은 인터프리터 스텝 `{kind:"vehicle", boarded}`
  로 같은 함수를 부른다(전경·병렬 양쪽). 조건이 안 맞으면 아무 일도 없다.
- **통행.** 탑승 중 `tryStartVehicleStep` 이 일반 걸음(턱·밀기·반복 맵 접기 포함)을 대신한다. 배는 지형 레코드 `vehiclePassage.boat/.ship`
  이 참인 칸만 가고 같은 층 이벤트에 막힌다(접촉 트리거는 발동하지 않는다). 비행선은 맵 안이면 어디든 간다. 대형선·비행선은 걸음 프레임이
  절반(2배속), 소형선은 걷기와 같다. 비행선 걸음은 지형 피해·접촉 트리거·인카운트를 건너뛴다(구역 드나듦은 판정한다).
- **그림.** 세운 탈것은 이 맵에 있을 때 `syncVehicleSprites` 가 캐릭터 깊이 규칙으로 그린다(`loadMap` 뒤, `refreshRuntimeSurfaces`).
  `Set Vehicle Location` 은 세운 자리를 옮긴다(맵 비우면 현재 맵; 탄 탈것은 옮기지 않는다). 프리로드는 `system.vehicles` 가 있으면
  탈것 시트를 싣는다 — id 만 저장하므로 문자열 수집에 안 걸린다.
- **남은 것.** `Change Vehicle Graphic` 은 여전히 플래그만 쓴다. 비행선 고도 그림자·탑승 BGM·맵 이동 중 탑승 유지 전환은 없다
  (다른 맵으로 옮겨도 boardedId 는 유지되고 주인공이 그 모습으로 도착한다).
- 검증: `node scripts/runtime-qa.mjs --scenario ct-vehicle` (픽스처 `scripts/qa/runtime/ct-vehicle-fixture.mts`). 관측 축
  `playerTextureKey`·`followerSpriteCount`·`vehicleBoarded`·`parkedVehicleSprites` 는 `scripts/lib/runtimeQa.mjs` 에 있다.

## 명작 공백 G3 — 난이도·타이틀 변형·파티 묶음·스킬 장착·조합·몬스터 교환 (2026-09-27)

쯔꾸르·JRPG 명작 20편 대조 공백(#12 #14 #17 #18 #19 #22)을 채웠다. 모두 옵트인이라 새 필드가 없는 옛 프로젝트는 그대로다.

- **난이도(#19)** — `system.difficulties: DifficultyRecord[]`(적 HP·공격·EXP·골드·인카운트 배율, 1 = 그대로, 0.1~10으로 자른다)와 `defaultDifficultyId`.
  두 줄 이상이면 새 게임이 선택 창(`title-screen[data-screen=difficulty]`, `difficulty-option-<id>`)을 연다. 세션은 `difficultyId`를 들고 다니며
  명령 `setDifficulty`로 바꾸고, 페이지·분기 조건 `difficulty`로 읽는다. 배율은 `src/project/difficulty.ts`에서 전투 개시·보상·인카운트에 곱한다.
- **타이틀 변형(#17)** — `system.titleScreen.variants: TitleScreenVariant[]`. `when`은 `endingSeen` / `clearCount(atLeast)` / `saveMapId`이고 **위에서부터 처음 맞는 줄**이
  배경·음악을 덮는다(`src/project/titleVariants.ts`). `titleScreen.resumeOnLaunch`면 가장 최근 저장(자동 저장 포함)으로 타이틀을 건너뛰고, 불러오지 못하면 타이틀로 떨어진다.
- **파티 묶음(#22)** — 명령 `storeParty` / `recallParty`(`partySetId`). 멤버와 맵 위치를 함께 저장하고, 지금 파티는 `activePartySetId`로 자동 저장된 뒤 바뀐다(FF6 3분할, 콥스파티 분기).
  2026-10-15: 순차 팀 전환(번갈아 조작)은 `scripts/qa/ff6-fix-a-party-probe.mts` 로 증명했다(3팀 저장 → A→B→C→A 전환 시 각자 자기 맵·자리에서 이어 감, 상한 8, 팀별 전투 파티, 세이브 왕복).
  조수 안내는 능력 색인 레시피 `party-split`. 전용 지휘 도구는 없다 — 이벤트 명령 조합이다. 여러 팀이 한 전투에서 동시에 싸우는 것은 아직 미지원(설계 메모 대기).
- **스킬 장착(#18)** — `ActorRecord.loadoutSlots`(1~12). 있으면 전투는 **장착한 스킬만** 쓰고(`applySkillLoadoutsToBattlers`), 메뉴 스킬 화면에서 장착을 바꾼다. 생략 = 배운 스킬 전부.
  이벤트에서 바로 여는 길: m2 「메뉴 화면 열기」(`m2-078-open-menu-screen`) `fields.screen:"skills"` + 선택 `fields.actorId`(파티 안 배우, 생략·파티 밖 = 파티장) → ESC 메뉴를 그 배우의 스킬 장착 화면으로 열고(`statusMenu.openSkillScreen`), 닫으면 이벤트가 이어진다(`screen:"monster-box"` 와 같은 일시정지 계약). 에디터 m2 폼은 「화면」 선택(ESC 메뉴/보관함/스킬 장착) + 배우 ID 칸. 조수는 `upsert_actor.loadoutSlots`(0~12, 0 = 제한 없음)로 칸 수를 정한다.
- **아이템 조합·대상 사용(#12)** — 메뉴 아이템 화면의 「조합」이 `craftRecipes`를 두 재료로 찾는다(`combineItems`). 「바라보는 대상에 사용」은 정면 이벤트를 실행하며
  세션 `itemUsedId`를 걸어 두고, 그 이벤트 페이지가 조건 `itemUsed`로 반응한다(`src/player/itemUseOnTarget.ts`).
- **몬스터 방출·교환·합체(#14)** — 명령 `removeMonster`(인스턴스 놓아주기), `tradeMonster`(종 A 한 마리 → 종 B), `fuseMonsters`(`system.monsterFusions` 규칙으로 둘을 하나로).
  세 명령 모두 저장 왕복을 고정하는 계약 테스트가 `test/commandContracts/`에 있다.

검증: `test/mgL7sys*.test.ts` 6개와 계약 테스트 6개. 출하 플레이어 화면 증거는 `scripts/qa/runtime/masterpiece-system.scenario.mjs`(난이도 선택 → 흑백 필터 → 롤링 HP·움직이는 배경 → 라이브라).


## 오프닝 fade 표시 시간과 장면 유지 시간 (2026-10-03)

`cinematicSequence.ts`는 pan/zoom에 전체 장면 유지 시간(`--cinematic-motion-ms`)을 쓰고,
fade에는 별도 `--cinematic-fade-ms`(최대 600ms, 더 짧은 장면은 해당 시간)를 쓴다.
기존 fade는 6초 장면의 끝에야 그림이 온전히 보였고 수동 장면은 8초 동안 어두웠다.
양의 타이머, durationMs:0 확인 대기, 키보드 소유권, 음악 수명, reduced-motion은 유지한다.
실제 출하 브라우저에서 수정 전 1.4초 투명도 0.25/0.20과 수정 후 0.7초 투명도 1을 확인했다.
증거와 재현: `verify-shots/monster-assistant-opening-2026-10-03/`,
한국어 시네마틱 자막은 `word-break: keep-all`로 단어 사이에서 줄을 바꾸고,
한 단어 자체가 무대보다 길 때는 기존 `overflow-wrap: anywhere`로 넘침을 피한다.

## Monster campaign menus, party model, and Emerald shop

- **Campaign journal & menus (`system.monsterCampaign`):** See [monster-campaign-menu.md](monster-campaign-menu.md) for dex/map/badge/box/save-summary contracts.
- **Monster party common UI (`playerMonsterPartyModel.ts`):** When `system.battleParty === "monsters"` or `monsterBattleParty === true`, common menu overview/status/skills, save `partyLevel`, and medicine shop previews (`previewMonsterMedicine`) read live `monsterParty` instances instead of field actors, hiding actor-only equipment/row controls and preventing boxing the last party monster.
- **Collector & Emerald shops (`src/player/playSceneEmeraldShop.ts`, `emeraldShopDom.ts`, `emeraldShopInput.ts`, `styles/runtime/emeraldShop.css`):** `effectiveShopUiPreset` resolves `meta.oprnShopPreset` → event preset → `pixel`. `meta.oprnMonsterStyle` opts standard shops into the 480×320 Emerald stage (`menu → items → quantity → confirm → receipt → items`) with opaque backdrop snapshotting and single pending-row confirmation; see [emerald-runtime-surfaces.md](emerald-runtime-surfaces.md).

## Default camera zoom during new game and Continue (2026-10-04)

`createInitialSession` always includes a follow-player camera without a `zoom`.
`centerRuntimeCamera` seeds its internal authored zoom to 1 on each map. Therefore
`applyStoredCameraState` must resolve missing saved zoom from `system.cameraZoom`;
otherwise the presence of the ordinary follow-player state silently suppresses
the project default. Explicit saved cinematic zoom still takes precedence.
The fix preserves session bytes and existing optional-zoom camera commands.
For Emerald profiles, 480×320 with cameraZoom2 must actually show 15×10 native
16px tiles; authored metadata alone is insufficient evidence. Verify the player
camera/world viewport in shipping-browser evidence after new game and transfer.

## Authored sliding floors restored in the current engine (2026-10-04)

`TilesetDef.slideTiles?: Record<string, SlideRule>` uses the original optional
`up | down | left | right | ice | stop` contract. `project/slideTiles.ts` reads
upper overlay → upper stack/base → lower overlay → lower stack/base. Arrows
redirect and continue across ordinary floor until wall/stop; ice preserves the
incoming direction only while on ice. An absent table preserves ordinary walking.
This engine feature applies to any authored project; it has no Emerald profile check.

`playSceneMovement` queues a transient `playerSlide` after an ordinary completed
step, then uses the existing footprint passage/event blocking and step animation
on the next logic tick. Each slide tile is a real completed field step, retaining
follower trail, step states, terrain damage, care, poison, location/touch triggers
and encounter bookkeeping. Rendering, life simulation, logic timing and tile-window
performance paths are unchanged. The map/coordinate stamp discards stale queued
steps after relocation. Dialogue/cutscene pauses at a tile boundary; menu already
pauses the scene. Forced routes own movement ahead of slides and clear pending
slide state on replacement. Transfer, placement, map reset and both movement-cancel
handlers clear slide/kind. Vehicles and side-view maps ignore slide tables.
Slide state is scene-local and is not added to persistent PlaySession/save bytes.

The exporter and canonical wire view already copy the complete tileset record.
Restoring type + `io/shapeResourceFields.validateTileset` is sufficient: table keys
must be integer tile indices in range, and values must be one of the six rules.
No schema/release version bump and no normalization/default table injection are
needed. `serialize`, `serializePretty`, `deserialize` and `prepareWebExport` retain
all authored tables; author reference stripping does not strip gameplay metadata.

Focused reproduction: `node scripts/qa/runtime/slide-tiles-native.probe.mjs` and `node scripts/qa/runtime/emerald-shop-backdrop.probe.mjs`.

## 몬스터 센터 회복 연출 (2026-10-16)

`src/project/monsterCenterRecipe.ts` 의 `monsterCenterCommands()` — 기존 이벤트 명령만(선택지·moveEvent dropIn·파티클 sparkle/heal·Flash Screen·ME/SE·recoverAll·checkpointSave). 「맡길까요 예/아니오 → 맡김 → 파티 수만큼 볼(partySize 분기) → 회복 ME + 섬광 3번 → recoverAll → 건강해졌어요 → 센터 기록」. 캠페인 센터(world.ts·tournament.ts)와 조수 `place_monster_center` 가 같은 레시피를 쓴다. `partySize` 조건은 `monsterParty` 가 비어 있지 않으면 몬스터 마릿수를 센다(`conditionActorQueries.partySizeOf`). 효과음은 번들 `easyrpg-sound-*`(.mid 음악 id 는 브라우저에서 안 울려 피한다). 시각 QA: `TOWN_STAGE=center|shop node scripts/qa/runtime/monster-town.mjs <project.json>`.

## 몬스터 필드 아이템 사용과 가방 포켓 (2026-10-16, poke-sys-items)

- 필드 메뉴(`playerItemUse.ts` `useItemFromMenu`): 회복약·상태약·PP 약은 기존 경로, 부활은 `onlyEffectiveOnDeadActors`, **이상한 사탕**(`careProfile.levelUp`)은 `applyCareItem` 이 필요한 경험치를 채워 레벨을 올리고 진화를 최대 5번 이어 간다(상한 레벨은 아이템을 쓰지 않고 `maxLevel` 거절). **진화의 돌**은 `evolveMonster({itemId, allowItemEvolution})` — 진화 못 하는 몬스터는 「효과가 없습니다」이고 돌은 남는다. 대상 줄 미리보기는 `previewCareItem`·`previewEvolutionStoneTarget` 이 사용 경로와 같은 판정이다(「Lv a → b」「→ 이름」「효과 없음」).
- 진화가 일어나면 `MenuItemUseResult.evolutions` → 상태 메뉴 컨트롤러가 `playEmeraldEvolutions`(에메랄드 스타일일 때)를 메뉴 위에 재생하고 끝나면 메뉴를 다시 그린다(그동안 입력 차단).
- 가방 화면: 몬스터 파티 게임은 분류 필터 대신 포켓 5개(도구·볼·기술머신·지닐 도구·중요한 물건)를 좌우 키(또는 ◀ ▶·점)로 넘긴다. 에메랄드 스킨은 포켓마다 가방 색이 다르다(CSS, `data-bag-pocket`). 시각 QA: `scripts/qa/runtime/monster-bag.scenario.mjs`(픽스처 `monster-bag-fixture.mts`).

## 체감 속도 — 대사 흘림·엔딩 크레딧·엔딩 뒤 「이어하기」 (2026-10-29)

vm3/vm4 판정 「대사 한 글자씩 느리게」「엔딩 뒤 크레딧 대기 김」「엔딩 뒤 새 게임이 초기화되지 않음」을 출하 플레이어로 계측해 고쳤다.
계측 시나리오: `scripts/qa/runtime/pacing-dialogue.scenario.mjs`, `pacing-ending.scenario.mjs`, `ending-newgame.scenario.mjs` (`QA_OUT=<폴더>`).

- **대사 흘림 따라잡기** (`src/player/dialogue.ts`): 글자마다 `setTimeout` 을 이어 붙이던 흘림은 기기가 바쁘면 늦은 만큼이 글자마다 쌓여
  명목 24ms 글자가 60~110ms 로 흘렀다. 다음 글자 예정 시각 `typeDue`(Date.now 기준)를 들고 늦은 만큼 다음 기다림을 줄인다 —
  명목 간격보다 오래 기다리지 않고, 긴 정지 뒤에는 `DIALOGUE_TYPE_CATCHUP_MAX_MS`(400ms)까지만 따라잡는다. 같은 부하에서 27자 창 1883 → 1242ms.
- **구두점 쉼** (`DIALOGUE_PUNCTUATION_PAUSE_MS`, `src/project/dialogueStyles.ts`): 쉼표 120 → 100ms, 마침표·물음표 300 → 200ms.
- 흘림 중 확인키 한 번은 이미 전문을 즉시 보인다(창은 닫지 않음) — 계측 `shownRatio 1`.
- **엔딩 크레딧** (`src/player/playSceneOverlays.ts`): 확인키는 누르고 있는 동안만 빨라져 톡톡 누르는 플레이어는 한 줄 크레딧도 8초를 기다렸다.
  이제 확인키 한 번 = 빨리 감기 유지(×4), 한 번 더 = 마지막 장, Esc = 건너뛰기. 롤 36px/s·최소 5초(옛 24px/s·8초), 에필로그 입력 막음 1.8 → 1.2초,
  크레딧 키 받기 전 0.8 → 0.4초. 안내 줄에 「끝나면 타이틀로」를 붙였다(terra 방탈출 「크레딧에서 타이틀로 가는 안내 없음」).
  크레딧이 임시 제목(「제목 없는 게임」 등 — 청사진을 지을 때 제목이 아직 없었다)이면 지금 타이틀 제목으로 보인다(`creditsCopy`).
  1초마다 톡 누르는 손으로 엔딩 화면 → 마지막 장 11.6 → 4.1초.
- **엔딩 뒤 「이어하기」** (`src/player/player.ts` `isAutosaveAvailable`): 새 게임 자체는 엔딩 뒤에도 진행을 비운다(ending-newgame: 시작 칸 3,9·스위치 0·가방 빔).
  판정의 「새 게임이 초기화되지 않음」은 새 게임 바로 밑 「이어하기」(가장 새 저장 = 엔딩 직전 수동 저장 5,4)를 고른 것이었다.
  가장 새 저장이 마지막 엔딩(clear-record `clearedAt`)보다 옛것이면 타이틀에서 「이어하기」를 숨긴다 — 그 저장은 「불러오기」에 그대로 있다.
  주의: 타이틀로 나간 뒤에도 옛 판의 `window.__oprnDebug` 가 남아 새 판이 훅을 갈아 끼우기 전까지 옛 상태를 읽는다(QA 는 훅 교체를 기다린다).
- **저장 직후 Esc** (`src/player/playerStatusMenuController.ts` `justSaved`): 저장 칸에 저장한 바로 다음 Esc 는 저장 화면 한 단계가 아니라 메뉴 전체를 닫는다
  (menu-save-escape: 필드까지 Esc 2 → 1번). 다른 키·마우스를 쓰면 풀리고, 덮어쓰기 확인 중 Esc·최상위 Esc 한 번 닫기는 그대로다.
- **새 게임 로딩 8~10초 (측정, 아래 게으른 등록으로 일부 수정)** — `pacing-boot.scenario.mjs`(`QA_SKIP_OPENING=1` 판정자처럼 오프닝을 넘김, `QA_PROFILE=1` CPU 표본 → 새 QA op `cpuProfileStart`/`cpuProfileStop`).
  vm3 flash jrpg(web json 11.7MB, 그중 `beodeul_city` 타일셋 정의 7.9MB·23,936칸), 머신 부하 50~60에서: Enter → 에셋 단계 시작 2.3~2.6s,
  에셋(그림 받기·디코드·텍스처 올리기) 15→85% 5~6.7s, `PlayScene.create` 2.6~5s(프레임 등록 0.7~1.4s, 높이 지형 `reliefGroundFromImage` 시트 픽셀 읽기 ~1s,
  `renderReliefLayer` ~0.8s; 칸 그리기는 60ms). 오프닝은 로딩 위를 덮어 돌고 넘겨도 총 시간은 같다(13.2 vs 13.3s) — 오프닝 렌더(`quantizePixelGrid`)는 병목이 아니다.
  원인은 버들항 공용 칩셋 한 장의 크기다. 고치려면 쓰는 칸만 프레임 등록·시트 픽셀 읽기 캐시(세션 간)·relief 지면 사전 계산 중 하나가 필요하고, 모두 런타임 타일 경로 변경이다.
- **첫 조작 목표 카드 (2026-10-29)** — `src/player/objectiveCard.ts`(호출 `playSceneZoneFeedback.syncPlaySceneZoneFeedback`). 판정자 셋이 「처음 목표 안내가 거의 없음」
  「도입 연출 뒤 안내가 한 줄뿐」「목표는 메뉴를 열어야만 보임」이라 했지만, 첫 화면에는 이미 구석 목표 줄이 있었다(onboarding-start 이전 판 3게임 모두) —
  오른쪽 위 작은 창이고 몇 초 뒤 가라앉으며 조작 안내는 어디에도 없었다. 이제 세션의 첫 조작 가능 순간(대사·메뉴·전투·로딩 막이 없고 이벤트가 안 돎)에
  화면 가운데 카드(「현재 목표」+목표+「방향키 이동 · Z 조사 · Esc 메뉴」)가 2.8초, 목표 글이 바뀌면 「새 목표」 카드가 1.8초 뜬다(벽시계 —
  게임 시간으로 세면 느린 기계에서 6초로 늘었다). 아무 키·클릭이 닫되 키를 삼키지 않는다(이동·조사 그대로). 같은 세션은 맵을 옮겨도 첫 카드를 되풀이하지 않는다(세션 WeakMap).
  첫 카드 중 목표가 한 프레임 늦게 정해지면 첫 카드에 합친다. 문구는 `vnExtrasStrings` 의 `onboard.*`(4개 언어). 시나리오 `onboarding-start`(판정자처럼 오프닝 Esc·도입 대사 Enter,
  `objectiveChip` 하나를 넣어 바뀜 카드, 방향키 한 번 닫힘).
  카드는 화면 위쪽(`top: 26%`)에 뜬다 — 카메라가 주인공을 가운데에 두므로 38% 에 걸린 세 줄 카드가 주인공 머리를 덮었다(폴른 스타 1막 VQA 2026-10-31). 목표 없이 조작 안내만 뜨면 그 위 가름줄을 긋지 않는다.
- **큰 칩셋 게으른 등록 (2026-10-29)** — 버들항(38,016칸·스트립 2,266)처럼 큰 칩셋은 맵이 쓰는 칸만 만든다.
  `src/assets/bundled.ts` `installLazyTileFrames`: 4,096칸 넘는 시트는 `tile_N`(+네 쿼터) 프레임을 미리 다 만들지 않고 텍스처의 `get`/`has` 가 처음 부를 때 만든다
  (`Texture.add` 가 안에서 `has` 를 부르므로 재진입 막기 필수 — 빠뜨리면 스택 넘침). 작은 시트는 그대로 미리 등록하고, 그 경로의 `includes` 는 `Set` 으로 바꿨다.
  `src/assets/uploadedTilesets.ts`: 스트립이 256개 넘으면 `registerTilesetStripAnimations` 가 만들지 않고, `ensureTilesetStripAnimation(scene, 이름)` 이
  애니메이션 이름(`텍스처:uploaded_tiles_첫칸_프레임수_fps`)만으로 처음 쓸 때 만든다 — 호출처는 `playTileAnimation`(플레이어)·`createSharedAnimatedTile`(편집기) 둘뿐이다.
  `src/editor/reliefGroundSurface.ts`: 높이 지면 픽셀은 시트 전체 `getImageData` 대신 16줄 띠(`GroundRaster.band`)를 처음 쓸 때 읽는다(띠 찾기는 줄마다 한 번).
  측정(pacing-boot `QA_PROFILE=1`, 같은 부하 연속, 출하 플레이어): `ensureTilesetTexture` 853→559ms, `registerBundledFrames` 739→334, `reliefGroundFromImage` 98→7,
  게으른 프레임 생성 합계 27ms, 부팅 로그 ready 8.4→5.8s(부하 요동 큼). 스트립 맵(`QA_STRIP_MAP`) 확인: 만든 스트립 애니 4,532→2, 도는 칸 2=2, 그림 같음.
  남은 비용은 그림판 굽기(`bakeTilesetTextureCanvas`·`texImage2D` ~0.5s)와 `renderReliefLayer`(~0.8s, relief 렌더 자체)다.
- **칩셋 GL 업로드는 2048px 띠 (2026-11-21)** — 지금 버들항 시트는 61,312칸 · 2048×7664 이다. 이 높이를 텍스처 한 장으로 올리면
  `MAX_TEXTURE_SIZE` 가 4096 인 기기에서는 업로드 전체가 실패하고(잔디가 시트 맨 위에 있어도), 소프트웨어 GL 은 그 업로드에서 멈춘다.
  팔레트는 CSS 가 PNG 를 직접 그리므로 멀쩡하다. `src/assets/chipsetTextureBands.ts` 가 표시된 칩셋만 2048 이하로, 그 타일셋의 칸 크기에 맞춰 자른다
  (16px 는 2048, 48px 는 2016 — 칸이 두 소스에 걸치지 않는다). data URL 로 실리는 단독 플레이어도 `onProcessImage` 에서 같은 띠를 쓴다.
  게으른 `tile_N` 프레임은 그 소스 인덱스를 쓴다. 이식 굽기(`ensureTilesetTexture`)와 높이 지면 샘플도 같은 띠를 본다.
  칸 번호는 바꾸지 않는다. 초상·그림 파일은 자르지 않는다.
- **HUD 목표 줄 길이 확인 (`hud-objective-long.scenario.mjs`):** 오른쪽 위 목표 상자(최대 폭 40%)는 긴 목표 문장을 세 줄로 감싸며 넘침 없이 표시한다.
