## 이식 아틀라스 워커 굽기(#3963)는 되돌렸다 — 텍스처 등록만 `addImage` (2026-10-30)

#3963 은 버들항처럼 큰 이식 타일셋을 워커(OffscreenCanvas)에서 굽고 GPU 에 띠씩 올렸다. 머지 뒤 폴른 스타 체크포인트에서
**타일이 하나도 안 그려졌다**(act2-b5-dogs 숲 맵이 캐릭터만 검은 바탕에, 요새 감방도 같음). 띠 올리기(`addGLTexture`)로 등록한 텍스처는 비어 있었고,
그보다 앞선 판(워커 비트맵을 `addImage`)은 엉뚱한 칸 그림이 들어갔다. 워커는 그림판을 **파일 주소로 다시 받아** 합성했는데,
Phaser 에 실린 텍스처와 파일이 같다는 가정이 맞는지 확인하지 않았다. 측정 때 검은 화면 길이만 재고 착지 화면을 눈으로 보지 않아 놓쳤다.

- 지금: 굽기는 예전처럼 메인 스레드 `bakeTilesetTextureCanvas`, 등록만 `addCanvas` → `addImage`(캔버스 전체 `getImageData` 읽기 제거, 소프트웨어 GL 에서 0.3~0.9초 줄어듦).
  원본은 캔버스 그대로라 `getPixel`·`drawImage` 읽기는 같다. `src/player/playSceneMapSkirt.ts` 는 칸 화소를 프레임 한 번 그려 읽는 `pixelAt` 을 쓴다.
- 다시 시도하려면: 워커에는 **실린 텍스처에서 만든 비트맵**만 넘기고(파일 주소 금지), 착지 화면을 원본 경로와 픽셀 비교하는 검사를 먼저 둔다.
  검은 화면 길이만으로 합격시키지 않는다.

## 필드 HUD 예산 · 비키기 · 목표 창 제자리 (2026-11-12 ~ 2026-11-13)

논리 화면 320×240 은 좁다. 상시 HUD·목표 줄·알림 띠는 아래 예산과 비키기 계약을 지킨다 (`src/project/fieldHud.ts` `HUD_BUDGET`).

| 무엇 | 한도 | 어디서 지키나 |
|---|---|---|
| 늘 떠 있는 것(HUD 칸 + 목표 줄 한 줄) 넓이 합 | 화면의 6% | 테마 프리셋 크기(`hudPreset`) · 목표 줄 CSS |
| 화면 가운데 60%×60% | 늘 떠 있는 것도, 잠깐 뜨는 알림도 없다 | 프리셋 자리 · 알림 띠·지역 알림·체크포인트 알림이 위쪽 끝 |
| 목표 줄 | 폭 45% 까지, 두 줄까지(말줄임), 두 줄 높이 19px = 7.9% | `src/styles/runtime/zoneFeedback.css` `.zone-feedback-objective` |
| 조작 안내(「Z 조사」) | 한 줄, 4% 이하, 아래 끝 | `.zone-feedback-prompt` · `choosePromptPlacement` (아래 줄 세 자리) |

- **알림은 가운데를 덮지 않는다 (`src/player/objectiveCard.ts`):** 「새 목표」·첫 조작 알림은 오른쪽 위 모서리 폭 72% 이내 띠(6~7px, 높이 약 22px)로 뜨고 2.2~2.8초 뒤 또는 아무 키에 닫힌 뒤 목표 줄이 남는다. 지역 알림은 위 4px, 체크포인트 알림은 그 밑 18px.
- **목표 줄·조작 안내는 작은 글 한 줄:** 지역·체크포인트·목표·조작 안내 모두 7px · 줄높이 8.5px · 여백 1×4px · 테두리 없음이며 `--play-ui-scale` 로 고해상도 무대에서 같은 비율이다. 에메랄드 룩(`src/styles/runtime/emeraldSurfaces.css`)은 Galmuri9 10px/12px 계약을 지키되 두 줄 26px(480×320 의 8%)로 제한한다.
- **필드에서 안 바뀌는 것은 올리지 않는다 (`fieldHudWidgets(project, config)`):** 프리셋 구성(`widgets` 생략)에서 체력/동료 체력 판은 `projectFieldHpChanges`(실시간 액션 전투 또는 이벤트의 `changeActorHp -=`)일 때만, 마력·스태미나는 실시간 액션 전투일 때만 올린다. 저자가 `widgets` 를 직접 짰으면 그대로 유지한다. 조수 기본(`fillFieldHud`)은 턴제 전용 게임에서 목표 줄만 남긴다.
- **한 줄 컴팩트 프리셋 & 저장 모양 하한:** 높이 16 미만은 `data-compact`(가로 한 줄), 폭 16 미만 세로 막대는 `data-slim`(`src/styles/runtime/fieldHud.css`). 칸 크기 하한은 정규화와 `src/project/io/shapeFieldHud.ts` 모두 **폭·높이 8px** 로 맞춘다(옛 20×14 하한이면 줄인 프리셋이 저장 후 재로드에 실패했다).
- **껍질 분리:** `fieldHud.font` 와 `fieldHud.panel`(`dark|paper`)은 `src/project/uiLook.ts` 가 정하며, 무대의 `data-hud-panel` 이 목표 줄·알림 띠·조작 안내에 같은 껍질을 입힌다. 껍질 규칙에는 크기를 넣지 않는다.
- **내용 높이 · 비키기 · 제자리 (2026-11-12):**
  1. `LIST_KINDS`(party·timers)는 `fitHeight` 로 보이는 줄만큼만 차지하며 저작 높이는 상한이다.
  2. `src/player/hudYield.ts`(`playSceneZoneFeedback` 90ms 주기): 주인공 3×3 칸과 겹치는 이벤트 그림을 덮은 상시 창은 `data-yield="fade"`(투명도 0.16), 잠깐 뜨는 알림(`.objective-card`·지역 알림·토스트)과 겹친 창은 `"hide"`(목표 카드 중 목표 줄도 숨김). 새 상시 창을 추가하면 `PANEL_SELECTOR` 에 등록한다.
  3. **목표 창은 제자리 (`objectivePlacement.objectiveHome`):** 오른쪽 위(고정 HUD 밑으로 쌓음). 예전 후보 점수제(`chooseObjectivePlacement`, 맵 바깥 여백 띠)는 2026-11-12 에 제거했다. `autoAvoid` 칸은 `HudRuntimeContext.fixed` 로 목표 창을 피하고, `choosePromptPlacement` 도 목표 창을 피한다.
- **한국어 줄바꿈 · 숫자 입력 · 메뉴/타이틀/컷신 가독성:**
  - `.play-stage` 에 `word-break: keep-all; overflow-wrap: anywhere` 를 걸어 무대 안 모든 창이 어절 단위로 줄바꿈한다.
  - 숫자 입력(`src/player/dialogueNumberInput.ts`)은 자리 칸+커서 방식, 색은 `currentColor`, 표시 중 목표 안내를 숨긴다(`SUPPRESSING_TEST_IDS`).
  - ESC 메뉴 첫 화면은 `playerStatusMenu.withObjectiveCard` 로 현재 목표를 표시한다. 타이틀 복귀는 2단계 확인 카드 필수.
  - 컷신 건너뛰기 안내(「Esc 두 번」 / 터치 「B 두 번」)는 대사창이 떠 있어도 2번째 Esc 에서 즉시 건너뛰며(`showText` 와 `skipController.waitForSkip()` 경주), `SCREEN_UI_STEPS`(전투·메뉴·상점·입력·QTE 등) 동안에는 숨긴다.
  - 전투 중 이벤트 대사·선택지(`playSceneBattle.battleMessageSettings`)는 아래 자리를 위로 올리고 필드 가림 피하기를 끈다(흉상·전신 초상은 아래 유지).
  - 정면 조사(`performAction`): 정면 칸이 이벤트 없는 막힌 물체 그림이면 `objectClusterAt` → `findEventOnFacedObject` 로 같은 가구 덩어리(최대 24칸)의 조사 이벤트를 찾는다. 안내 문구는 `namedPrompt` → `objectiveTarget.promptTargetName` 으로 대상 이름을 붙인다.
  - **목표 대상 표시 & 필드 안내 끄기:** `syncObjectiveMarkers` 는 `currentObjective(ui).target`(`targetMapId`·`targetEventId`, 잠긴 출구면 해금 이벤트 우선)을 글 이름 찾기보다 먼저 본다. 화면 밖/직선 불가 대상은 `syncObjectiveArrow` + `objectiveRoute.routeLeg` 가 다음 곧은 길목을 가리키고, 목표 창 글은 `objectiveTextOnMap` 으로 현재 맵의 입구 꼬리를 정리한다. `system.fieldGuides: "off"`(`fieldGuidesOn(project)`)면 빛무리·화살표·조사 ▼ 를 끄고 목표 문장 꼬리도 뺀다(`objectiveSentence` / `objectiveShown`).
  - **출구 목적지 글자·화살표는 삭제됨(2026-11-01):** `syncExitLabels`·`exitLabelPlacement`·`exitArrowGlyph` 는 사용자 요청으로 영구 삭제했다(옛 `"arrows"` 값은 런타임에서 `"off"` 와 동일). 조사 ▼ 표식(`syncExamineMarkers`)은 `scene.running` 동안 숨기며 `test/examineMarkersHideDuringScenes.test.ts` 가 잠근다.
  - 오프닝 애니메틱 내레이션 띠는 `animaticBandClearance` 로 인물을 피한다. 높이/240 ≥ 1.5 고해상도 무대는 `playSurface.hiresUiZoom` (`--hires-ui-zoom`, `data-hires-ui`)으로 px 글자를 키우며 `src/styles/vnLook.css` 도 이 변수를 곱한다. 타이틀 메뉴 창은 `--runtime-window-fill-fallback` 아래 `rgb(8 10 20 / 88%)` 받침을 깔아 뒤 맵 비침을 막는다.

## 카메라 · 작은 방 맞춤 · 어둠 막 · 화면 배율

- **카메라 스크롤 픽셀 스냅 (2026-10-23):** `src/player/playSceneCamera.ts` `snapCameraScrollToCanvasPixels` 가 `clampX/clampY` 를 감싸 `1/zoom` 세계 픽셀 단위로 반올림한다. 경계를 끄면 스냅도 빠지므로 `syncRuntimeCameraBounds` 를 유지한다.
- **지상 위 돌출 구조 (`GameMap.visualTopOverhangPx`):** `src/project/mapVisualBounds.ts` 가 양수 정수(최대 4096)로 정규화하고, `playSceneCamera.ts` 가 relief 돌출과 최댓값으로 북쪽 카메라 경계를 넓힌다(타일·통행·좌표 불변).
- **태양 지형 그림자:** 선택적 `map.sunlight`(기본 off)는 `src/project/sunlight.ts` 를 공유한다. 상세는 [sunlight-shadows.md](sunlight-shadows.md).
- **★ 기물 뒤 주인공 실루엣 (2026-10-29):** `src/player/playerOcclusionGhost.ts`(`syncPlayerOcclusionGhost`)가 몸 칸 ★ 불투명 ≥ 0.35 또는 몸·머리 6:4 가중 ≥ 0.45 일 때 반투명(0.5) `player-occlusion-ghost` 를 ★ 그릇(250k) 위에 그린다. 충돌은 바꾸지 않는다.
- **도트 게임 정수 배율 (2026-10-30):** `cameraZoom.pixelSnappedCameraZoom` 이 저작 배율 ≥ 1 을 가장 가까운 정수(최소 1)로 반올림해 표시한다(저장값 불변). 예외: 1 미만, `dialogueStyle: "dual-fullbody-veil" | "cinematic-bust-veil"`, 논리 높이 > `PIXEL_ZOOM_SNAP_MAX_HEIGHT`(540). 도구에서는 `pixelZoomWarning` / `openingCameraZoomWarning` 으로 안내한다.
- **작은 방 화면 맞춤 & 맵 밖 여백 (2026-10-28 ~ 2026-10-29):**
  - `smallMapFillZoom` / `mapViewScale.smallMapFitScale`: 두 축 모두 화면 안이면 작은 쪽, 한 축만 넘치면 좁은 축 채움(기본 시야 1.5배 상한)으로 확대한다. 단일 타일 크기 프로젝트는 `smallMapFillDensity` 로 캔버스 밀도를 2·3 까지 올려 정수 배율 확대를 확보한다.
  - `src/player/playSceneMapSkirt.ts`: 배경 그림 없는 여백 맵은 둘레 평균색(밝기 ≤ 0.32)과 4칸 이하 출구 토막을 바깥 8칸 연장하고, 어두운 둘레의 균일 천장 패턴(`ceilingFillFrame` + `coverEdgeOutlines`)으로 여백 계단 경계를 덮는다.
  - `src/player/lighting.ts`: ambient 는 맵 사각 안에만 `clip`. 밝은 덮기 막(상대 밝기 > 0.3)은 `lightingRules.effectiveDarkness` 로 어둡게 낮추며, `blend: "multiply"` 는 Phaser `MULTIPLY` 로 얹고 `effectiveDarkness` 로 묶지 않는다. `vignette`(0~1)는 광원 걷어내기 전에 타원 가장자리를 덧칠한다. ambient ≥ 0.6 에 따라오는 빛이 없으면 `PLAYER_PRESENCE_LIGHT`(1.6칸)를 걷어 낸다. `playPreflight` 는 시작 칸이 늘 막는 보이는 물체면 가장 가까운 빈 칸으로 옮긴다.
- **내보낸 게임 화면 배율 (2026-10-20 개정):** `resolvePlaySurfaceScaleMode`(`src/project/playSurfaceScaleMode.ts`)가 프로젝트별로 결정한다 — 해상도 저장(480×270)은 `integer`, 옛 320×240 미저장은 `fit`, 에메랄드 몬스터(`isEmeraldMonsterStyle`)는 `integer` 고정, `system.playSurfaceScale` 이 있으면 우선. `src/player/exportEntry.ts`·`testPlayModal` 은 `surfaceScaleMode` 를 덮어쓰지 않는다. 생성 원화 타이틀 효과 캔버스는 `backgroundRendering: smooth` 를 상속해 표시 부모 크기(1920px 상한)로 그린다.

## 조사 아이콘 · 도트 대화창 · 도트 글꼴

- **그림 아이콘 조사 물체 (2026-10-04):** `CC0_ICON_ASSETS` id 를 이벤트 `graphic.sprite` 로 쓸 수 있다. `eventSpriteResources` 가 `__BASE` 전체를 16px 상자에 맞추며, `src/assets/bundled.ts` 와 `ensureBundledProjectTextures` 는 실제 참조된 아이콘만 로드한다(도감 1,000개 일괄 로드 금지).
- **도트 대화창 (`pixel-cinematic`):** `src/project/dialogueStyles.ts`, `src/styles/dialogueStyles.css`. Galmuri11 Regular 12px·25% 높이. 선택지 창은 모든 스타일에서 내용 높이로 자라며(`--runtime-choice-panel-height` 최소, 화면 높이 − 8px 상한), 넘칠 때만 목록이 스크롤된다.
- **도트 글꼴 격자 계약 (2026-10-24):** Galmuri9 = 10px 정수배, Galmuri11 / Galmuri11 Bold = 12px 정수배(`Galmuri11 Regular` 는 별도 폰트 패밀리). 정수 배율 무대는 `playSurfaceScale.calculatePlaySurfacePlacement` 로 화면 정수 px 에 배치하고, Phaser 월드 글자(`playSceneFieldFx.playLootPopup`)는 해상도=카메라 배율·정수 좌표·origin 0 을 쓴다.

## 런타임 프레임 예산과 길찾기 불변식

매 프레임·주기 경로에서 아래 성능 불변식을 깨지 않는다 (`test/runtimeLagFixes.test.ts`, `test/runtimeLag8.test.ts`).

- **상태 미러·DOM·렌더 캐시:**
  - QA 상태 미러(`runtime-state-json`)는 **읽을 때만** 생성(`RuntimeDomOverlay.syncRuntimeStateSource`). 매 프레임 소수 값은 `data-live-flags` / `readLive` 만 읽고, 디버그 패널 전체 JSON 은 상위 패널과 덤프가 둘 다 열렸을 때만 갱신한다.
  - 자연 시계는 같은 날 안이면 `reconcileLifeState`(세션 structuredClone)를 건너뛴다(`advanceClockWithinDay`).
  - 병렬 이벤트는 1틱에 `refreshRuntimeSurfaces` 를 한 번만 호출한다. 16단계 상한에 걸리면 미처리 결과를 `ParallelProcess.pendingResult` 로 남겨 다음 프레임에 이어서 처리한다.
  - `runtimeEventViewById` 는 단건만 생성하며, 자율 NPC 패스는 `withEventIdIndexPass` 로 id→첫 이벤트 Map 을 공유한다(이벤트 배열 변경 시 `invalidateEventIdIndexPass()` 필수). 사각 질의는 `anchorMayOverlap`, 병렬/발견 조우는 `eventMayMatchTrigger`·`eventMayHaveDetectionEncounter` 로 사전 필터한다. `fork` 는 `conditionReadsSocialHost` 가 참일 때만 프로젝트 전체에서 소셜 호스트를 찾는다.
  - `m2Runtime` 명령 이력 배열은 `pushM2History`(상한 `M2_HISTORY_LIMIT = 64`)로만 적재한다(`ui`·`regions` 제외). `gotoLabel` 은 WeakMap + 동기 연속 구간 검증으로 선형 스캔을 줄인다.
  - 조명(어둠 0 스킵, 화면 밖 광원 제외)·날씨(`weatherDrawSignature`, 비/폭풍 `src/player/weather/rainBuffer.ts` 타입 배열 재사용)·시간 틴트(`timeTintPainted`)·필드 HUD·미니맵·구역 안내(`feedbackSuppressedByOverlay` 단일 선택자)는 값이 바뀔 때만 DOM/Graphics 를 갱신한다.
  - 첫 사용 생성물(구름 1장/프레임, 안개 64줄/프레임, 분위기 소리 10만 표본/update)은 분할 굽기한다. 빗소리 8초 잡음 버퍼는 표본율별 1회 합성.
  - `tileGraftsTextureSuffix` 는 배열 정체성+길이 캐시(이식 배열 제자리 수정 금지), `worldCoastAutotileGroup` 은 내용 사본 비교 + `withWorldCoastRenderPass` 로 타일셋당 1회 비교.
  - 빈칸 농사 조사는 후보(경작지·나무·돌·도구 행동)가 하나도 없으면 세션 복제 전에 즉시 반환한다. 필드 스폰 1초 틱은 점유 집합·맵 크기·`terrainRevision` 이 같으면 실패 영역 재탐색을 생략한다.
  - 상점·상태 메뉴 첫 개방(`freshDom: true`)은 첫 행 `scrollIntoView` 를 생략한다.
- **이벤트 층 스프라이트 재사용 (`playSceneMapRuntime.renderEvents`):**
  - 이벤트별 생성 입력 배열을 스프라이트 WeakMap 에 보관해 타일 변경 시 이벤트를 전량 파괴하지 않는다. 단 alpha/visible/blend/tint/flip/rotation/활성 애니메이션/외부 텍스처 변경·트윈 대상은 보수적으로 교체한다.
  - 동일 depth 순서는 root DisplayList 1회 선형 압축으로 보존한다(이벤트별 `bringToTop` O(N²) 금지). 그림자는 재사용 후 숨김 초기화(`applyHopFrame` 이 복원).
- **첫 전투 마운트 · 타이틀 WebGL 복구:**
  - 인트로 전투는 마운트 시 명령 `syncView`/`focus()` 를 생략해 `startIntro` 가 처음 그리게 한다. 전투 CSS 예열(`warmBattleStyles`, `src/player/battleStyleWarmup.ts`)은 `left:-100000px` 대신 `transform` 으로 화면 밖에 붙여 폭 폭발을 막고, 포커스·rAF 흔적을 남기지 않는다.
  - `src/player/titleEffects/renderer.ts` 는 `webglcontextlost`/`webglcontextrestored` 에서 rAF 정지·자원 재생성을 처리하고, `WEBGL_debug_renderer_info` 가 SwiftShader/llvmpipe 일 때만 컨텍스트 생성 시 1회 절반 해상도로 낮춘다.
- **NPC 길찾기 계약 (생활 · 추격 · 명령 · 시간표):**
  - 지형 성분 색인 지문은 해시가 아닌 **통행 입력 Int32Array 정확 사본**과 `terrainRevision(map)` 을 쓴다(한 방향 턱 `ledgeDirections` 포함). `createBlockingEventQuery` 는 탐색당 1회 정수 격자 버킷으로 구축한다.
  - **생활 NPC:** 최초 BFS 는 `canMoveFootprint`/passRows/설치 가구를 따른다. 같은 목표+`terrainRevision` 이면 경로를 재사용하고, 목적지 변경 시 남은 걸음만 교체한다. 8회 연속 막힘 시 1초 per-NPC 쿨다운·프레임당 2명(오래 기다린 순) 예산 안에서 이벤트 점유 우회 BFS 또는 양보(최대 32명 순환/사슬, 초과 시 쌍 양보; 6걸음/85앵커 대피 BFS)를 수행한다. 플레이어만 막으면 탐색 생략.
  - **추격·진영 (`pursuitPass`):** 주기 재탐색(500ms)은 프레임당 최대 2명 FIFO 예산. A* 는 무버 `chaseExpansionCap`(기본 2048)에서 중단 후 2배 확장(`chaseWidenPending`)해 맵 면적까지 넓힌 뒤 실패 시에만 500ms 대기한다(`findChasePath` 기본 상한은 무한이라 일과/명령 이동은 끝까지 탐색). `pathfind=false` 는 직전 칸 즉시 왕복을 막고 최대 16걸음 벽 따라가기를 쓴다.
  - **명령·시간표 이동 (`playScenePathfinding`):** 대상별 요청 소유권으로 중단 판정(다른 NPC 병렬 도착이 서로 중단하지 않음). 목적지 자체 점유는 `blocked`, 열린 고립 칸은 `unreachable`. NPC 걸음은 플레이어 현재·이동 예약 `playerPassageRect` 와 겹치면 막는다. 시간표 갱신은 소유 무버의 보간·속도를 보존하며 남은 걸음만 교체한다.

## 프리로드 · 호스트 전송 · 이동/구역 트리거

- **플레이 프리로드 선택 (2026-09-22):** `loadBundledAssets` / `collectPlayReferencedStrings` 는 `resourceProfiles` 나 미사용 `tilesets` 전체를 훑지 않고 맵 `tilesetId`·이벤트·액터·명령·`fieldSpawns` 가 실제 참조하는 그림만 싣는다(대사창·이모트·배치 오버레이는 상시 로드; 내보내기 ZIP 은 `webExportAssets` 별도 계약).
- **호스트 초기 연결 & 정적 전송:** `electron/main/sessions.ts` 는 인라인 `dataUrl` 이 있을 때만 전체 역직렬화하고, `electron/main/dispatch.ts` `project.load` 는 저장 wire 문자열을 그대로 전달한다. 창 닫힘 경합은 세대 번호 + `SessionConsumerClosed` 로 정리한다. `electron/serve/runtime.ts` 는 해시 `assets/` 에 immutable 캐시, `electron/serve/httpBody.ts` 는 1KiB+ JSON/JS/CSS/SVG 에 gzip 을 적용하며 HTML·브리지 응답은 no-store 유지.
- **좌표 목적지 이동 (`playPathfindMove`):** `Promise<MovementResult>`(도착 + 실패 6종) 반환. 변수 좌표는 `session.variables[id]` 원시 조회(`getVariable` 의 `?? 0` 금지). 결과는 명령 지정 변수/스위치에 기록하며 `onFailure: "stop"` 은 전경·병렬 양쪽에서 처리한다. `speed` 는 1–8 스케일. 상세는 [runtime-m2-flow-controls.md](runtime-m2-flow-controls.md).
- **구역 드나듦 트리거 (`locationTransition`):** 판정은 `src/project/locationTransitions.ts`, 배선은 `src/player/playSceneLocationTransitions.ts` — ① 걸음 완료(`advancePlayerStepFrame` 접촉 앞), ② 순간이동 완료(`transferTo` 자동 앞), ③ 이벤트 종료 재개(`refreshRuntimeSurfaces`, 문 이벤트 안 `transferTo` 의 밀린 트리거 실행용). 큐는 이벤트 id 로 상한 8, `session.occupiedLocationIds` 는 즉시 갱신. 스키마 상세는 [runtime-project-schema.md](runtime-project-schema.md).
- **장소 이동 검은 화면 최소화 (2026-10-30):** `transferTo`(`src/player/playSceneMapCommands.ts`)는 페이드아웃과 동시에 `prefetchMapAssets` 를 걸고, 화면 효과 층이 이미 덮었으면(`screenCoverRemainingMs`) 카메라 페이드아웃을 중복 대기하지 않는다. 착지 후 카메라 페이드인은 `fadeEffect.reset` 으로 걷는다.
- **대화 중 명령 루트 & 실내 화로 불:** `updateAutonomousNPCs` 는 대화(`scene.running`) 중에도 **명령 루트만** 허용한다(`test/runtimeMovementStability.test.ts`). 실내 화로 불 애니메이션은 `src/editor/tilesetImage.ts` `supportsChipsetTileAnimation` 이 스트립 124/154/184/214 만 허용한다(`stone_hearth_unlit` 463 정지, `stone_hearth_lit` 124 4fps).

## 입력 소유권 · 모바일 터치 · UI 스케일 · 컷신 건너뛰기

- **출하 포인터 배제 계약 (2026-08-28):** 데스크톱 `.player-layout[data-play-input-owner="keyboard-only"]` 는 `navigator.webdriver` 여부와 무관하게 캡처 차단기가 마우스·포인터·터치·휠·컨텍스트메뉴·드래그를 막고 Phaser 마우스/터치 매니저를 끈다. 포인터 소유자는 `[data-play-input-owner="touch-controls"]` 와 `[data-play-input-owner="host-fullscreen"]` 둘뿐이며, 정적 가드 두 층(`scripts/lib/playerInputCss.mjs` CSS + `scripts/lib/runtimeDomTitleGuard.mjs` JS `title` 툴팁 금지, `test/runtimeDomTitleGuard.test.ts`)을 모두 유지한다.
- **모바일 터치 플레이 v2/v3 (2026-10-24 ~ 2026-11-11):**
  - `src/player/exportEntry.ts` 가 `touchInput: isTouchDevice()` 를 전달한다(`coarse` 포인터, 터치 포인트+모바일/iPadOS UA, `any-pointer: coarse`+no-hover, 또는 `localStorage oprn-touch-input` 기억; `installTouchUpgrade` 가 첫 실터치 시 1회 터치 모드로 전환). 터치 모드에서는 `data-play-input-owner="play-ui"` 로 전환해 타이틀·대화·선택지·상점·ESC 메뉴·전투 탭을 허용한다. `src/player/audio/audioEngine.ts` 는 `touchend`/`pointerup`/`click` 에서도 iOS 오디오를 잠금 해제한다.
  - **레이아웃 (`calculateTouchLayout`, `playSurface.ts`):** 세로는 상단 무대 + 하단 조작 띠(메뉴 행 52px + 112–136px 스틱 + A/B), 가로는 양옆 `LANDSCAPE_GUTTER`(128px + safe inset 60%)에 스틱(좌)과 A/B·메뉴(우)를 두어 무대를 가리지 않는다.
  - **패드·스틱·게임패드 (`src/player/touchPad.ts`, `heldDirectionRepeat.ts`, `desktopShellBridge.ts`):** 패드는 모든 화면(타이틀·오프닝·불러오기·게임)에 상시 마운트되며 `document.activeElement` 로 키를 보낸다. 스틱 8방향(기본 56°·대각 34°·히스테리시스 8°, `stickDeadzone` 반지름의 12%/8%, `auto|fixed|floating`). 길게 누른 방향은 500ms 후 33ms 간격 `repeat: true`(필드 이동은 repeat 무시). 게임패드 왼쪽 스틱은 원형 데드존(진입 0.45 / 유지 0.30, `gamepadStickSector`)을 쓰며 창 blur/hidden 시 방향을 해제한다.
  - **터치 달리기 = A 길게 누르기 (2026-11-11 확정):** A 버튼을 누르고 있는 동안 Shift(대시)를 함께 유지한다(`padRuns(aHeld, alwaysRun)` → `syncRun()`, A 누름 엣지는 여전히 확인/조사, `.touch-action-sub` 「꾹: 달리기」). 옛 스틱 70% 가장자리 달리기 규칙은 폐기했다. `alwaysRun` 이 켜져 있으면 A 는 확인 전용. 5칸 이상 탭 이동(`TAP_RUN_MIN_STEPS`)도 달린다.
  - **탭 · 두 손가락 취소 · 목록 탭 (`src/player/touchTap.ts`, `touchListTap.ts`, `playScenePointerMove.ts`):**
    - 대사 중 배경 탭은 `pointerdown` 에서 즉시 Enter(숨김·스냅 행 제외). 일반 탭은 `pointerup`(≤700ms, ≤20px). 두 손가락 탭(300ms 내) = Escape(대화/선택지 제외).
    - 필드 탭 이동(`system.touchControls.tapToMove`): 탭한 칸에 이벤트가 없으면 `TOUCH_REACH_PX`(22 화면 px, ≤1.5칸) 안의 가장 가까운 보이는 인물에 접근해 `consumePendingTapAction`(`input.update()` 앞 주입)으로 대화한다.
    - 목록 행(`touchListTap`): 첫 탭 = 커서 이동, 선택된 행 재탭 = 결정. 22px 투명 히트 스냅(`snapRowAt`) 적용. ESC 명령 레일(`.status-menu-command-rail`)과 대화 선택지(`.choice-list`)는 1탭 즉시 결정.
  - **기기 독립 UI · 정수 행 · 세로 도크/패널:** 모든 게임 창은 논리 해상도 안에 배치해 무대와 함께 스케일한다(`mobileUi.css` 는 패드·도크만 배치; 게임 창에 뷰포트 `@media`/`vw`/`vh` 금지). `keepWholeRows`(`src/player/runtimeTextFit.ts`)가 도트 상점·ESC 상세 목록의 반쪽 행 잘림을 막고, 상점 compact/tiny 는 `viewport.dataset.shopFit` + `@scope` 로 분기한다. `integer` 배율은 1x 여백이 35% 초과면 1.5x 를 허용한다. 세로 폰(`scale < 1`)은 대사를 하단 1x 도크(`data-dialogue-dock`)로, ESC 메뉴·상점을 320×300~400 고정 패널(`data-window-panel`)로 뺀다. 가로는 PC 와 동일 메뉴.
  - **설정 & QA:** `system.touchControls`(`src/project/touchControls.ts`) + 기기 `playerPreferences` → `currentTouchControls()`(기기 > 저작 > 기본). QA 드라이버 `scripts/qa/mobile-play2.flow.mjs`, `scripts/qa/runtime/mobile-feel.probe.mjs`, `scripts/qa/runtime/landscape-touch.probe.mjs`, `scripts/qa/runtime/mobile-leftovers.probe.mjs`.
- **컷신 건너뛰기 = 빨리 감기 (`cutsceneFastForward`, 2026-11-04 ~ 2026-11-26):**
  - `interpreter.beginFastForward("cutscene_end")` 로 표시하고 `label` 에서 해제한다. 실행 중 `src/player/cutsceneFastForward.ts` 가 명령을 4분류한다: `skip`(대사·대기·카메라·흔들림·이모트·일회 SE 즉시 통과), `apply`(조명·날씨 0ms·타일·재배치·BGM·그림·문 애니 없는 장소 이동 실행), `place`(일회 `moveEvent`·`pathfindMove` 를 `src/player/cutsceneInstantMove.ts` 로 도착 칸 배치), `stop`(선택지·직전 질문·전투·상점·메뉴·입력·게임오버에서 빨리 감기 종료 후 정상 진행).
  - `stop` 명령 중에는 Esc 건너뛰기 무장 자체를 무시한다. 컷신 입력 잠금은 소유자별(`endCutsceneControl(session, ownerId)`)로 관리한다.
  - 카메라(2026-11-26 D3): Esc×2 시 `interruptCameraForCutsceneSkip` 이 진행 중 팬/줌/흔들림을 마무리하고 연출 카메라·레터박스를 유지한다. `cutscene_end` 도달(`onFastForwardEnd`) 또는 빨리 감기 중 이벤트 종료 시 `restoreCameraAfterCutsceneSkip` 이 카메라·레터박스를 복원한다. 막 전환 엔딩의 `continue-next`(`EndingDef.continueTo`)도 레터박스·연출 카메라를 정리한다. 회귀: `test/playSceneInterpreterCutsceneSkip.test.ts`.

## 플레이 모드 깊이 · 점프 · 메뉴 · 패배 · 누락 리소스 공통 계약

- **씬 진입 · 지형 · 무대 (`PlayScene`):** `PlayScene` 은 맵 로드·입력·오버레이·전투 진입을 연결하되 게임 규칙을 직접 소유하지 않는다. 합본 마을 지형 쿼터 합성은 `src/project/defaults/terrainQuarterAutotile.ts` 를 편집기와 공유한다(`null` 반환 시 단일 원본 타일). 논리 무대(기본 320×240 또는 저작 해상도)는 검정 레터박스 중앙에 배치되며 무대 자식 DOM 은 `--play-crop-*` 을 따른다.
- **캐릭터 깊이 · 점프 · 그림자 (`characterDepth.ts`, `characterHop.ts`, `characterShadow.ts`, `characterLanding.ts`):**
  - 캐릭터 깊이는 `PRIORITY_DEPTH_BASE + worldY`(`same` = 200k). ★ 상층은 `upperTileLayer`(250k), × 솔리드 상층은 root 에서 캐릭터와 y-sort.
  - 점프/낙하는 `sprite.y` 가 아니라 **`originY = 1 + liftPx / (height × scaleY)` 만 들어 올린다**(`sprite.y` 는 깊이·카메라 추적·광원·타일 판정·넉백의 입력). `setFrame` 이 `updateDisplayOrigin()` 으로 lift 를 지우므로 `applyHopFrame` 은 반드시 프레임 갱신 **뒤**에 호출한다. `characterHopRuntime.ts` 가 플레이어·NPC 공통으로 `applyHopFrame`/`finishHop`/`abortHop` 을 묶는다.
  - 공중 그림자(`characterShadow.ts`, depth `50_000 + groundY`)는 **분리된 캔버스에 타원을 먼저 그린 뒤 `textures.addCanvas`** 로 등록한다(`textures.createCanvas` + 나중 그리기 + `refresh()` 는 GL 텍스처 미갱신으로 안 그려짐). 착지 연출(`characterLanding.ts`)은 `prefers-reduced-motion: reduce` 에서 흔들림·먼지를 빼고 SE 만 유지한다.
- **구역 피드백 (`src/player/zoneFeedback.ts`, `playSceneZoneFeedback.ts`):** 활성 씬/세션 커서 이후 추가된 `m2Runtime.ui` 항목만 소비하므로 저장본 이력이 로드 시 재재생되지 않는다. 대사·전투·타이틀·게임오버·메뉴·상점·여관·상자·엔딩 오버레이 동안 억제된다. CSS 는 `src/styles/runtime/playerRuntime.css` → `zoneFeedback.css` 단일 경로.
- **누락 리소스 알림 (2026-08-30):** `resolveEventSpriteTexture`(`src/player/eventSpriteResources.ts`)가 못 푼 스프라이트는 `DEFAULT_EASYRPG_CHARSET_ID` 로 대체하고 `scene.missingResources` 를 저작 경고로 표시한다(`clearEventSprites` 가 매 렌더마다 비움). 로드 게이트(`src/project/io/resourceReferenceValidation.ts`)는 타일셋·아이콘 ID 도 허용하지만 이벤트 렌더러는 스프라이트·업로드·charset·생성 몬스터만 풀므로 불일치 시 알림이 뜬다. `.runtime-missing-resource` 는 `src/styles/runtime/playSurface.css` 에 있으며 무대 배율 보정(`calc(<px> / var(--play-scale))`)으로 하단 좌측 칩에 고정한다(원본 ID 보존 필수, `test/runtimeDomMissingResource.test.ts`).
- **생성 몬스터 필드 외형 (2026-09-05):** `src/assets/generatedMonsterSprites.ts` 가 `builtinGeneratedResourceIds()` 의 실제 항목만 허용하며, `loadBundledAssets` 가 사전 로드하고 `__BASE` 프레임을 비율 유지 32×32 논리 px × `graphic.scale` 로 그린다(프로젝트 sprite/upload 소유권 우선).
- **QA 계측 경계 (2026-08-28):** `__OPENRPG_BOOT__.qaInstrumentation` 이 꺼진 일반 출하/커뮤니티 플레이어에서는 `__oprnDebug` 등 디버그 전역, `runtime-state-json`, `.runtime-debug-marker` 를 일절 설치하지 않는다. `scripts/lib/runtimeQaRun.mjs`, 편집기 플레이 모드, 테스트 플레이 모달만 opt-in 한다. QA `teleport` 는 목적지 맵을 정확히 한 번만 로드한다.
- **부팅 복구 & 동적 import 재시도:** `src/player/player.ts` 는 Phaser 기동 전 `preflightProjectForPlay` 를 실행하고, 차단·타임아웃·예외는 `playBootRecovery.describeBootFailure` → `playLoadingOverlay.showRecovery` 단일 출구로 보낸다. 안전 모드는 auto/parallel 을 action 으로 낮추고 자율 이동·일정을 뺀다. 청크 404/네트워크 오류는 `importWithRetry`(`src/util/dynamicImport.ts`)가 `?t=` 로 재시도하고 실패 시 `moduleLoadRecovery` 가 sessionStorage 가드로 1회 새로고침한다(`test/phaserRuntime.test.ts`, `test/playBootRecovery.test.ts`). 로딩 오버레이는 `PlayScene.create` ready 즉시 제거한다.
- **상태 메뉴 · 타이틀 · 저장 · 체크포인트 · 패배 공통 계약:**
  - 현재 상태 메뉴 기본 계약(단일 인셋 워크벤치·inert 미리보기·`playerStatusMenuMotion.ts`)은 [runtime-sessions.md](runtime-sessions.md) 첫 절을 따른다. 레거시 엣지 독 CSS 는 `src/styles/runtime/statusMenuEdgeDock.css` 를 기본 CSS 뒤에 유지한다.
  - 런타임 UI 크롬은 `--runtime-glass-*` 글래스 통일이며 저작 윈도스킨은 전투 창 5개에만 적용된다. 메뉴 모션은 열기/닫기(`juice-menu-open`/`close`)만 적용하고 커서 이동 시 루트를 파괴하지 않는다(`adoptStatusMenuPanel`).
  - 이벤트 저장 메뉴(`openSaveMenu`): `openEventMenu(layout, statusMenu.openSaveMenu)` 가 컨트롤러를 `mode="function"` 저장 슬롯으로 즉시 열고 포커스한다(`test/playerOpenSaveMenu.test.ts`).
  - 아이템 탭은 소지 장비도 보여 준다(`장착 중` 보기 전용 행 + 가방 장비 `N개` 행 → 장비 화면 이동). 몬스터 파티(`battleParty:"monsters"`)에서는 `src/project/monsterMedicine.ts` 가 필드·전투 회복약(HP/상태/PP) 자격을 공유한다.
  - 상태 메뉴 시계(`status-menu-time`)는 벽시계가 아니라 **`session.playTimeSeconds`** 를 `formatPlayClock`(h:mm)으로 표시한다.
  - 타이틀 새 진입(`emitEnterJuice !== false`) 시 `titleMenuIndex` 를 0(새 게임)으로 초기화한다(`test/playerRunControls.test.ts`).
  - 내보내기 웹 플레이어는 타이틀 표시 전 저장 네임스페이스를 `oprn-export:<projectId>` 로 설정한다(기존 `rpgzzu-export:` 최초 1회 복사, 기본 `oprn:save-slot:*` 호환, `src/player/saveSlots.ts`).
  - 세션 체크포인트(`src/player/checkpoints.ts`)는 활성 `PlaySession` 당 WeakMap 1칸이며 세이브 파일에 직렬화하지 않는다. 체크포인트가 있으면 게임 오버에 「다시 시도」 + 「타이틀로」 가 뜬다.
  - **전투 패배 단일 호스트 (`src/player/playSceneDefeat.ts` `applyBattleDefeat`):** 이벤트 전투·랜덤 인카운터·필드 스폰 접촉 모두 이 한 경로를 탄다. `canLose=false` 패배는 파티 HP=0·`state_death`·게임 오버 오버레이를 띄우고 이벤트를 즉시 종료(`{ kind: "done" }`)한다. `canLose=true` 패배는 `defeatBranch` 를 실행한다. 랜덤 인카운터도 `session.battleResult` 를 기록한다.
- **대화 입력 · 텍스트 이스케이프 · 연출 · 증분 렌더러:**
  - 같은 이벤트 연속 대사는 결정 키 유지 시 160ms 간격으로 진행하되, 장소 이동·페이드·새 이벤트에서는 `confirmMashGuard.ts` 가 키 해제를 기다린다.
  - `DialogueTextRequest.signal`, `hide()`(즉시 컷), `close()`(퇴장 연출 후 정리), 표면 교체는 진행 중 대사·타이머·리스너를 `AbortError` 로 취소한다. `eventInput.waitForEventKey(signal)` 는 필드·전투 키 매핑을 공유하고 수락 이벤트를 소비한다. 공개 `runEvent` 는 수명 주기 `AbortError` 만 삼킨다.
  - **내보내기 초상 URL 계약:** `safeResourceImageUrl` 은 HTTP(S) PNG/JPEG/WebP/GIF, 루트 경로, base64 data URL, 확장자 없는 업로드 주소(`oprn-asset://<project>/<sha256>`, `/__oprn/asset/.../<sha256>`)를 허용하고 `javascript:`/`file:`/`blob:`/SVG 를 거부한다.
  - **대화 이스케이프 (`src/player/dialogue.ts`, `dialoguePagination.ts`):** `\v[n]`, `\n[n]`, `\c[n]`, `\s[n]`(1–20 × 8ms), `\.`(250ms), `\|`(1000ms), `\!`, `\>`/`\<`, `\$`, `\^`, `\_`, `\\`. `dialogueBodyWidth` 차감치는 CSS 패딩·테두리·초상 예약폭과 동기화한다. `src/project/facePresentation.ts` 가 얼굴/흉상/전신 규약을 공유하며 `exportEntry.startPlayer` 도 `syncProjectFontTheme(project)` 를 호출한다.
  - **대화창 연출 (`src/player/dialoguePresentation.ts`):** 지속시간 SSOT 는 TS 뿐이며 CSS 는 `--dialogue-*-ms` 로 받는다. 연출 속성은 `.dialogue-box` 에 심고, `overlay.firstChild` 유무가 세션 경계다. 상자 keyframes 는 가로로 커지지 않는다(`scaleY` 만, `test/dialoguePresentationCss.test.ts`). 본문은 `src/player/dialogueTextRenderer.ts` 가 뒤에만 증분 추가하며(`opacity` 만 사용), `.dialogue-scrim` 은 `.dialogue-overlay` 의 형제로 z-index 38 에 붙고 디밍(`::before`)과 플래시(`::after`)를 분리한다. 분노 흔들림은 `[data-dialogue-shake="1"][data-dialogue-phase="shown"]` 게이트(좌우 3px).
- **자율 이동 · 60Hz 주인공 이동 · 접촉 · 애니메이션 · 액션 전투:**
  - `src/player/playScenePageMoveRoutes.ts` / `playSceneAutonomous.ts` 5대 함정: ① 재등록 시 키와 무버 생존을 함께 확인, ② 접근/도주/추격 위치 조회는 `eventPositions` → `session.eventLocations` → 원본 이벤트 순, ③ 시간표 무버는 `commandMoveRouteEventIds` 로 페이지 이동을 우선 차단, ④ `registerAutonomousMover` 는 페이지 `movement.speed/frequency` 계승(`test/runtimeEventPageMovement.test.ts`), ⑤ `configureScheduleMover` 는 페이지 속도를 유지하고 걸음 간격만 80ms 로 좁힘.
  - **60Hz 논리 틱 이동 (`src/player/playSceneMovement.ts`):** `takeLogicTicks` 로 60Hz 정량화, 정수 프레임 카운터(`moveElapsedFrames`, `PlayerHopState.elapsedFrames`)로 걸음·점프를 끝낸다(시간 이월·걸음 체이닝 없음). `src/player/input.ts` 는 프레임당 1회 `update()` 로 현재 눌림을 읽고 걷는 중 탭은 보관하지 않는다. 테스트 하네스는 `logicTickAccumulatorMs: 0` 필요. 회귀: `test/runtimeMovementStability.test.ts`.
  - 이벤트 접촉 트리거(`firesOnPlayerCollision`, `src/project/eventTouchRules.ts`)는 양방향 단일 SSOT 다.
  - `fixedGraphic` 프레임 고정, `fixedDirection*` 방향 고정, `step`/`fixedDirectionStep`/`fourFrame` 은 `updateStoppedStepAnimations` 로 정지 시에도 걸음 주기(이동 1칸 시간의 절반)를 재생한다.
  - 실시간 액션 전투 런타임은 [runtime-action-combat.md](runtime-action-combat.md) 참조.

## 게임 화면 4층 · 좌표 · 메뉴 입력 · 이모트 · 가구 밀기 · 업로드 타일셋

- **MZ식 4층 (`playSceneMapRuntime.renderTiles`, 2026-09-24):** 1층 → 1층 스택 → 2층(`y*2 + 0.01`) → 그림자(`y*2 + 0.02`) → 3층 → 3층 스택 → 4층(`mapUpperTileDepth + 0.01`). `tileLayer`(하층 컨테이너)는 Phaser 삽입 순서가 그리기 순서다. 3·4층은 ★ `upperTileLayer`(고정 위) · ○ 캐릭터 밑 · × root y-sort(같은 칸 3층 ★ + 4층 ×/○ 면 3층이 위).
  - **벽면 ★ 예외 (2026-10-22):** `isWallFaceCell` — 하층이 × 이고 바로 아래 하층이 통행 가능하면 root `y + 0.5` 로 y-sort.
  - **가구 위 ★ 예외 (2026-10-30):** `characterDepth.starRestsOnSolidFurniture` — ★ 아래 층(2~4층)에 × 타일이 있으면(계산대 단말 등) root `y + 0.5` 로 y-sort(건물 ★ 위 충돌 덮개 × 는 제외). `playerOcclusionGhost`·`approach` 도 덮개로 세지 않는다.
  - 통행 판정은 `src/project/collision.ts` `cellPassability`(4 → 1, ★ 스킵).
- **맵별 16/32/48px 좌표:** [tile-geometry.md](tile-geometry.md) 먼저 확인.
- **ESC 스킬 썸네일 (2026-09-06):** `playerStatusMenuDetails.skillEntryIcon` 이 전투 애니메이션 시트의 패턴 0 셀만 잘라 표시한다(메타 없는 레거시는 96×96·5열).
- **머리 위 이모트 (2026-09-05):** `src/player/playSceneEmotes.ts` 가 대상 키별 일시 스프라이트·타이머를 소유한다. `showEmote` 후 인터프리터·병렬 스케줄러는 즉시 재개하며, 선물/호감도 연출도 같은 경로를 쓴다. 머리 기준점은 `displayHeight × originY`(점프 lift 포함), 교체·제거·맵 전환·씬 종료 시 타이머/트윈 동시 정리. `withInlineAsset` 으로 단일 HTML 인라인 지원, `__oprnEmotes` 는 QA 계측 경계 안에서만 설치. 검증: `npx tsx scripts/qa/emote-runtime.mts`.
- **메뉴·상점·전투 IME 키 복원 & 불러오기 배율 (2026-09-05):** `player.ts` 전역 키 핸들러는 IME 조합에 양보하고 결정/취소 OS 반복을 소비한다(방향키 반복은 허용). 상점(`shopDecisionInput`·`emeraldShopInput`)과 전투(`battleDom.ts`)는 모달로 양보하므로 자체 리스너에서 `keyboardEventKey` 로 한글 IME `Process` 물리 키를 복원한다. 하위 메뉴에서 바로 닫힌 뒤 재개방 시 `selectedCommand` 를 `statusMenuRailIdForCommand` 로 레일에 맞춘다. 타이틀 `renderLoad` 도 `createPlaySurface` 무대에 붙이며 `src/styles/runtime/title.css` 가 무대 안에서 슬롯 목록을 스크롤한다.
- **가구 밀기 애니메이션 (2026-09-05):** `src/player/furniturePushAnimation.ts` + `playSceneMovement.tryStartFurniturePush` 가 주인공·가구를 같은 곡선으로 1칸 이동한다. 가구 좌표 갱신 뒤 `refreshRuntimeEntities` 호출 금지(순간이동 회귀). 상세는 [horror-authoring.md](horror-authoring.md).
- **업로드 타일셋 실플레이 렌더 (2026-09-14):** `src/assets/uploadedTilesets.ts` 가 업로드 아틀라스 키(assetId + 타일 크기 + 열 수 + 개수), 프리로드, 프레임·애니메이션 등록을 소유한다. `tilesetImage.ts`·`chipsetTileRender.ts`·`playSceneMapRuntime.ts` 가 동일한 `tilesetAnimationKeyForTile` 을 사용한다(실행 중 GPU 텍스처 핫리로드 미지원; 프로젝트 부팅/재로드 기준).

## 맵 배경(패럴랙스) · OPRN 견본 · 생성 · `fromMap`

- **단일 렌더러 (`src/player/playSceneMapBackground.ts`):** depth `-100_000`, `scrollFactor 0`, 스크롤 단위 = 60Hz 논리 px/프레임(`advanceMapBackgroundScroll`), `mapBackgroundLayout` 이 카메라 줌 < 1 보정을 적용한다. 텍스처는 `src/player/playSceneImageTexture.ts` 로 지연 로드(같은 키 1회).
- **다중 레이어 & `m2-069` 명령:** `map.background.layers`(최대 8장, `normalizeMapBackgroundLayers`, `src/project/mapBackground.ts`). `m2-069` 「먼 배경 변경」은 첫 장만 교체하며 현재 `mapId` 한정 오버라이드(`parallax_override`)와 `flowPercent`(0..400)·`flowDurationMs`(`parallax_flow`)를 기록한다(세이브 슬롯 `session.mapBackground` 에 저장). 형제 명령 `map.tileset_override`·`map.encounter_rate` 는 여전히 소비자 없음.
- **깊이(`cameraFollow`) · `fit:"cover"` · `pinY` · RM2K 창 규칙:**
  - 층별 `cameraFollow`(0..2)는 맵 진입 카메라 기준(`mapBackgroundCameraAnchor`)으로 `followupdate`(`realignMapBackgroundToCamera`)에서 맞추고, 반복 축에만 적용한다. 세로 한 장 추가 층(`loopY:false`)은 `pinY:true` 로 세로 1:1 고정 + `offsetY`(±2000)로 난간 높이에 앉힌다.
  - Phaser 3.60+ TileSprite 원본 크기는 `texture.key` 가 아니라 **`displayTextureKey()`** 로 읽어야 `fit:"cover"` 와 시그니처 비교가 깨지지 않는다. `mapBackgroundCoverCentre` 가 넘치는 축을 가운데 맞춘다.
  - RM2K 창 규칙(2026-09-22): `showInEmptyCells` 가 꺼져 있으면 `renderEmptyCellCover` 가 빈 칸을 카메라 배경색으로 가리고, 합본 마을 창 타일(`COMBINED_TOWN_PANORAMA_WINDOW_TILES`, #233·#258)에서만 비친다. `showInEmptyCells: true`(OPRN 견본 기본)면 빈 칸에도 비친다.
  - 고해상도 1:1 배경 해: 1920×1080 아트에 1440×1080 + `system.cameraZoom = 4.5` (`CAMERA_ZOOM_LIMITS` 0.25~6, `src/project/cameraZoom.ts`).
- **OPRN 자체 파노라마 견본 5종 (2026-10-21):** 저작권 정리로 CraftPix/EasyRPG 배경이 빠진 뒤 `src/assets/oprnPanoramas.ts` + `scripts/content/panoramas/bake_panoramas.py` → `public/assets/panoramas/` 에 5세트(맑은 하늘·노을 지평선 640×240 + 밤하늘·바다·구름 바다 사방 이음)를 추가했다. `mapBackgroundFromPanoramaSet` 은 `showInEmptyCells: true` 로 펴고, `MAP_BACKGROUND_MOTIONS` 로 움직임 프리셋을 고른다. 가시 칸 판정은 `src/project/mapBackgroundVisibility.ts` 가 편집기·런타임·조수 공유. 칸 비우기(`clearMapCellForBackground`)는 스택·그림자까지 지우고, 시작 칸이 비면 `startPosAfterBackgroundClear` 로 가장 가까운 통행·비이벤트 칸으로 옮긴다(불가 시 `start-buried` 롤백).
- **조수 생성 도구 `generate_map_background` (2026-10-22):** `src/editor/tools/mapBackgroundGenerationTool.ts` + `src/editor/mapPanoramaGeneration.ts` + `scripts/lib/piAgentRuntime.ts`. `panoramaVisibleTop` 으로 실제 보이는 윗줄 띠에 맞춰 먼 층(640×240·40색)+가까운 실루엣(`seatSilhouetteBand`, 평평한 윗선 거절)을 생성하고 `composeVisiblePanorama` 미리보기를 모델에 첨부한다. `decodeImage` 는 CSP `connect-src 'self'` 회피를 위해 `data:` 를 직접 Blob 으로 푼다. `show_map_region` 은 배경을 그리지 않으므로 설계상 거부 유지.
- **「다른 맵 보기」 층 `fromMap` (2026-10-24):** `MapBackgroundMapView` (`src/project/types/project.ts`, `src/player/mapBackgroundMapView.ts`). 대상 맵 타일을 `scale`(0.15~1)로 축소·`region` 크롭·`haze`/`desaturate`/`feather` 굽기한 정지 층을 `mapViewFocusOffset` 으로 배치한다(자기 자신·없는 맵은 `src/project/io/references.ts` 거부).

## 맵 진입 패스 · 화면 주변 타일 유지 · 발 기준점 · 몬스터 도그푸드

- **맵 진입 `TileRenderPass` (2026-09-28):** `playSceneMapRuntime.renderTiles` 의 동기 패스 지역값으로 텍스처 키·타일 크기·받침·애니메이션 키·호수·always-above 판정을 캐시한다(종료 시 폐기 — 전역/WeakMap 영구 보관 금지). 오라클: `test/tileLayerLegacyOracle.ts`. 측정 도구: `scripts/qa/runtime/map-entry-cost.mjs`.
- **화면 주변 타일 유지 (`RuntimeTileWindow`, 2026-10-01):** 카메라 주변 + 4칸 여유만 유지하고 겹치는 칸은 재사용·이탈 칸은 파괴한다(논리 맵·충돌·NPC·농지/설치물은 전역 유지). `scene.make.*({add:false})` + `Container.add(array)` 로 일괄 등록(`list.push` 금지) 후 행→칸→조각 순서를 복원한다. `runtimeCameraTileView` 가 최신 `scroll`/`zoom` 으로 뷰를 계산해 순간이동 첫 프레임 누락을 막고, 새 물 스프라이트는 동일 애니메이션 위상을 계승하며, 씬 종료 시 `releaseRuntimeTileWindow` 로 정리한다. QA: `scripts/qa/runtime-tile-window.mjs`, `scripts/qa/map-size-benchmark.mjs`.
- **자유 크기 프레임 발 기준점 (`SpriteDef.anchor`, 2026-10-06):** 프레임 내 원본 픽셀 `{x,y}`(생략 시 하단 중앙). `eventSpriteResources`·편집기·조수 지도 이미지·이동 경로 그래픽 교체·동료·업로드 charset(288×256)이 같은 원점을 쓰며, `characterOrigin` 위에 점프 lift 를 더한다(접지 `worldY`·depth·통행 불변).
- **독립 오프닝 타임라인:** [opening-animatic-authoring.md](opening-animatic-authoring.md) 참조.
- **몬스터 저작 도그푸드 안전장치 (2026-10-03):**
  - `src/project/terrainLandingRecovery.ts`: `session.mapOverrides` 로 원래 밟던 칸이 막혔을 때만 `changeTile` 이벤트 끝·세이브 복원 후 반경 8 안의 안전한 출구 있는 칸으로 복구한다(탈것·through·원래 벽 시작은 유지; 씬 시뮬레이터는 의도적으로 미적용해 저작 결함을 노출).
  - `showBattleAdmissionError`: `BATTLE_MONSTER_PARTY_EMPTY` 오버레이만 복구 가능으로 표시해 실제 파티 복구·새 세션 로드 시 자동 해제한다.

## 대사창 고정 틀 · 초상 대기 · 엔딩 카드 · 읽기 보조 · 미연시 UI · 인물 연출

- **흉상·전신 아래 고정 (2026-10-17):** `src/project/dialoguePortraitPosition.ts`(`portraitForcesBottom` / `positionWithPortrait`) — 흉상·전신 초상이 그려지는 줄은 저작 위치·가림 방지와 무관하게 항상 `position-bottom` 이다(작은 48px 얼굴·초상 없음·말풍선은 저작 위치 유지). 같은 세션에서 위↔아래 전환 시 `glideFromPreviousBox` 가 220ms 미끄러진다. `.position-top` 흉상 매달기 CSS(`src/styles/dialogue.css`)는 편집기 미리보기용으로만 남았다.
- **대사창 고정 틀 (`dialogue-stable-frame`, 2026-10-22):**
  - 가림 피하기는 주인공이 `DIALOGUE_OBSCURE_BAND`(0.36) 안에 실제로 덮일 때만 반전하며, 세션 첫 창에서 정한 `sessionPosition` 을 이어받는다. 화면 내 주인공 y 는 `cameraViewOrigin`(`src/player/cameraScreen.ts`) 기준(`camera.worldView` 사용 금지).
  - `showChoices` 는 앞 대사 상자 자리에 틀(`dialogue-choice-frame`)을 남기고 선택지 칸(`dialogue-box`, `runtime-choices`)을 틀 위(위쪽 창이면 아래)에 띄운다(최대 높이 틀의 230%, 양쪽 초상 `.has-portrait-listener` 면 가운데 정렬). 질문 없는 선택지 앞 글(`beforeChoices`, `commandCatalog.textLeadsIntoChoices`)은 ▼ 커서를 띄우고 자기 결정 키를 기다린 뒤 선택지를 연다(자동 닫힘 금지).
  - 위·아래 오버레이 전체에 `min-height: 63px` 을 주어 얼굴 유무로 높이가 튀지 않게 한다. 레터박스(`syncLetterboxInset`, `--runtime-letterbox-px`)는 애니메이션 없이 안쪽으로 밀어 겹침을 막는다.
- **초상 준비 후 개방 (2026-10-30):** `showText` 가 창을 만들기 전에 미완료 초상(`unsettledLinePortraits` → `waitForLinePortraits`, 흉상 `bustPixelate.preloadPixelBust`, 48px `imageWarmQueue.warmImageUrl`, 상한 1.5초)을 기다리고, 그 동안 앞 창 퇴장을 보류(`holdPendingExit`)해 이름표만 뜨는 빈 창을 막는다.
- **선택지 연타 가드 & 호감 알림:** `src/player/confirmMashGuard.ts` 가 선택지·숫자 입력에서 개방 직후 `OPEN_GRACE_MS`(300ms) 와 직전 결정 키 `MASH_GAP_MS`(450ms) 내 연타를 버린다(실제/패드 키만 대상, 대사 넘기기는 미적용). `changeFriendship` 은 관계 메뉴 게임에서 `src/player/playSceneRelationshipPulse.ts` 로 우상단 3.2초 알림을 띄운다.
- **엔딩 카드 언어 & 에필로그 중복 방지 (2026-10-22 ~ 2026-10-31):** `showEndingScreen`(`src/player/playSceneOverlays.ts`) 문구는 `src/player/vnExtrasStrings.ts` 게임 언어(`vnExtrasLanguage`)를 따른다. `EndingPresentation.badge`/`finalTitle`/`kicker` 각 40자 상한. 에필로그에 `text` 명령이 있어 이미 대사창으로 재생됐다면 `ENDING_AFTER_EPILOGUE` WeakSet → `epiloguePlayed` 로 카드의 요약 중복을 뺀다.
- **대사창 읽기 보조 (`meta.oprnDialogueSystem`, 2026-10-17):** 옵트인(또는 관계 중심 게임 기본). 단축키(오토 A·스킵 S·백로그 L/PageUp/휠 위·숨기기 H·Ctrl 스킵)와 `dialogueBacklogView` 를 붙이며, 대사창 안 단추 줄(`.dialogue-bar`)은 영구 삭제했다(멈춤 이유는 `overlay.dataset.readingStop` 만 기록). `dialogueBacklog`(기본 100, 20~500)과 `dialogueRead`(상한 4000)는 저장·로드·파싱 시 재정규화한다(전투·앰비언트 대사는 미기록). `skipVerdict`/`stopsReading`/`stepStopReason` 으로 선택지·전투·에필로그·미독 구간에서 안전 정지. 런타임 문구는 `src/player/dialogueUiStrings.ts`, 창 투명도는 `src/player/dialogueWindowOpacity.ts`(border-image classic 스킨 제외), CSS 는 `src/styles/dialogueReading.css`.
- **미연시 추가 화면 (`meta.oprnVnExtras`, 2026-10-17):** `src/project/vnExtras.ts` (`gallery`, `endings`, `saveCards`). 갤러리는 `showPicture recordInGallery` 를 훑어 잠금 칸을 표시(상한 200), 엔딩 목록(`endings`)은 `project.endings` 로 달성·인물별 체크리스트를 자동 구성, 세이브 카드(`SaveSnapshot.sceneLine`)는 마지막 대사 44자를 싣는다. **기기 기록 (`src/player/deviceRecords.ts`):** 엔딩(`{ns}:clear-record:v1`)과 CG(`{ns}:gallery-record:v1`, 상한 1000)는 저장 칸이 아니라 기기에 영구 누적되며 `syncSessionWithDeviceRecords` 가 부팅·`PlayScene.applySession` 에서 합집합 동기화한다(불러오기·새 게임으로 줄지 않음).
- **기본 ESC 메뉴 정리 · 행 높이 · 휠 스크롤:**
  - `listStatusMenuCommandIds`(`src/player/playerStatusMenuModel.ts`, 2026-11-13): 저작하지 않은 기본 메뉴에서 「열 바꾸기」·「진형」은 파티 ≥ 2일 때만, 「몬스터」는 몬스터 게임이거나 보유/보관 몬스터가 있을 때만 표시한다(`test/uiLook.test.ts`).
  - workbench 계열 레일은 `--status-menu-rail-count` → `--status-menu-rail-row = max(12px, min(23px, ...))` 로 240px 판에서도 10명령까지 넘치지 않게 줄인다.
  - 키보드 전용 플레이에서도 `.status-menu-detail-list`·`.dialogue-log-list`·`.dialogue-backlog-list` 위 휠 이벤트만 `src/player/playInputBlocker.ts` 가 통과시킨다.
- **인물 연출 런타임 (2026-10-22):** `approach`·`turnToward` 는 즉시 명령으로 `src/player/playSceneApproach.ts` `expandApproach` 가 경로에 `move`+`turnToward` 를 삽입한다. `exitVia`·`enterVia` 는 `src/player/playSceneDoorway.ts` 가 걸음+`doorCue`+`placeAt` 으로 펼치며 문 칸 판정은 `src/project/staging/doorCells.ts` 를 공유한다. 대사 자동 돌아보기는 `playSceneDialogueFacing.applyDialogueFacing` + `src/project/staging/dialogueActors.ts` 를 공유한다. `moveEvent` 대상 `"@this"`/`"this-event"` 는 `bindStageTargets` 로 묶인다.
