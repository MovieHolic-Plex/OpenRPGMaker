# Editor Pre-edit Routing & Cautions

## 편집기 화면 — 방향 C 한 줄 크롬 (2026-11-30)

오너가 고른 시안 C(`mock-C.png`)에 맞춘 화면 정리다. **기능은 지우지 않고 집만 옮겼다** — 아래 표가 옛 자리 → 새 자리다.

| 기능 | 옛 자리 | 새 자리 (코드) |
|---|---|---|
| 왼쪽 열 접기 | 미니맵 머리 ◧ | 톱바 왼쪽 끝 `topbar-sidebar-toggle` (`menu.ts renderSidebarToggle` → `toggleLeftColumn`). 미니맵 ◧ 는 DOM 에만 |
| 맵 설정 · 분위기 · 월드 보드 · 맵 바꾸기 | 미니맵 머리 ⚙ ☀ ◈ · 맵 이름 | 톱바 맵 이름 메뉴 `menu-map-crumb` → `menu-map-settings` · `menu-map-mood` · `menu-map-world-board`(M) · `menu-map-switch` · `menu-map-minimap` (`mapMenuCommands`). 분위기·맵 바꾸기는 미니맵을 먼저 띄운다 |
| 미니맵 | 늘 떠 있음(접기 −/+) | 평소 숨김(`oprn:floating-minimap-shown`). 오른쪽 아래 배율 알약 지도 단추 `canvas-zoom-minimap`, 맵 메뉴, ⌘K 「화면: 미니맵 보기/숨기기」가 `FLOATING_MINIMAP_TOGGLE_EVENT` 로 띄운다. 머리 × 는 닫기. 숨은 동안 썸네일·오버레이를 그리지 않는다 |
| 배율 | 가운데 위 도구 알약의 `editor-zoom-group` | 오른쪽 아래 `canvas-zoom-pill` (`canvasToolPill.ts renderCanvasZoomPill`, 호스트는 `editorZoomToolbar.setCanvasZoomPillHost`): [지도 \| `canvas-zoom-out` · `editor-zoom-group`(목록은 위로) · `canvas-zoom-in`] |
| 저장 상태 | 톱바 오른쪽 | 경로 바로 뒤 옅은 글자(`toolbar-save`, 같은 testid). 평소 「저장됨」 한 낱말 — 시각은 title(「저장됨 HH:MM — 프로젝트 저장 (Ctrl+S)」). 예제(?demo=)는 「예제」 — 「예제 · 저장 안 됨」은 title·aria-label, 「이 탭에만 있어요」는 상태 줄(`toolbar-save-autosave`) — 캔버스 위 예제 띠(`save-skip-banner`)는 띄우지 않는다 |
| 경로의 프로젝트 이름 | 전체 이름(말줄임) | 부제(`:` · ` — ` 뒤)를 뗀 앞 이름(`projectCrumbLabel`). 전체 이름은 title·프로젝트 메뉴 |
| 기물 · NPC·이벤트 떠 있는 창 | 좌하단 독 `canvas-bottom-dock` | 독 막대는 hidden(DOM 유지). 창은 O·D / U 단축키와 ⌘K 「플로팅 오브젝트 팔레트」, 톱바 레이어 기물·이벤트가 같은 일을 한다 |
| 팔레트 종류 | 팔레트 맨 위 「기물 \| 타일」 | 없음 — 팔레트는 톱바 레이어를 따른다(`paletteKindToggle.ts` 는 남김) |
| 자주 쓰는 타일 | 팔레트 머리 줄 | 팔레트 ⋯ 메뉴 맨 위 「자주 쓰는 타일」(`palette-recent-*` testid 그대로). 머리 줄은 `palette-head-title`(「바닥 타일」/「상위 타일」) + 검색 · ⋯ |
| 브러시 카드 | 이름 붙은 2열 카드 | 이름 없는 56px 견본 4열(이름은 title·aria-label). 칩은 한 줄 가로 스크롤(「이 맵」 · 「전체」, 원래 이름은 title) |

- 톱바는 52px, 가운데 레이어 분절은 회색 트랙 + 흰 띄운 칸(13px). 상품 점 「O OPRN Studio」 은 DOM 에만(aria-hidden).
- 남은 단계(다음 PR): 사이드바 스레드 접기.

### 아래 한 줄 바 · 진행 줄 (방향 C 2/3, 2026-11-30)

조수의 입구는 **캔버스 아래 바 하나**다(`panels/canvasCommandBar.ts`, `canvas-command-bar`): [도구 \| 되돌리기 · 다시 실행 \| ✦ 입력 · 보내기].
진행은 **바 바로 위 한 줄**(`panels/canvasLiveLine.ts`, `canvas-live-line`)이 말한다. 원천은 `aiPresence` 하나다.

| 기능 | 옛 자리 | 새 자리 (코드) |
|---|---|---|
| 그리기 · 영역 · WFC · 되돌리기 | 가운데 위 알약 `.canvas-toolbar` | 같은 노드를 바 왼쪽 칸으로 옮겼다(`editor-zoom-controls`·`tool-*` testid 그대로). 다시 실행 `canvas-tool-redo` 를 더했다. 고른 도구는 파란 판 |
| 작은 일 맡기기 | 알약 `small-task-open` | ⌘K 「조수: 작은 일 맡기기」(`commandRegistry` `small-task-open` → `smallTask/capsule.openCanvasSmallTask`, 바 위로 열린다) |
| 조수 열기 | 톱바 「조수」 `topbar-assistant` · 우하단 ✦ 알약 `floating-ai-pill` | 바의 ✦ `canvas-command-open-assistant`. 두 옛 단추는 DOM 에만(hidden) |
| 조수에게 한 줄 시키기 | 조수 도크 입력만 | 바 입력 `canvas-command-input`(Enter) → `sendCommandBarText` → 지금 대화(`sendAiBootIntent`, 도크가 없으면 예약 후 연다) |
| 영역 드래그 지시 막대 | 영역 옆에 떠 있는 `selection-action-chips`(#5572 입력 먼저) | 같은 막대가 바의 입력 자리 `canvas-command-selection-slot` 에 꽂힌다(`EditScene.layoutDomOverlays` → `commandBarSelectionSlot()`, `.is-docked`, 위치 계산 없음). 앞에 「선택한 W×H」 조각 `selection-chip-size` — 누르면 빠른 동작·구역 태그·더 보기·해제 줄이 바 위로 펼친다. 바는 초점 고리를 두른다(`.has-selection`). 바가 없는 화면(AI 스튜디오 등)은 예전처럼 떠 있다 |
| 조수 실시간 작업 카드 | 왼쪽 위 어두운 `ai-canvas-activity` | 진행 줄. 카드는 아래 바가 있을 때 `display:none`(DOM·상태 유지) |
| 팀 날개 | 오른쪽 `ai-team-wing` · 도크 안 `ai-team-wing-inline` | 진행 줄 + 항목을 누르면 뜨는 작업 팝오버(`aiPresencePopover`). 날개는 아래 바가 있을 때 그리지 않는다 |
| 진행 줄 | — | 「◌ 동작 · 맵 · N단계 \| ● 다른 맵 … +N ■」. 항목 → 작업 팝오버, +N → 작업 목록, ■ → 모두 멈춤. 끝난 일만 남으면 6초 뒤 숨는다 |
| 지도 위 작업 표시 | 「#1 이름 · 동작 ▾」 머리띠 | 「◌ 동작」 한 조각이 점선 상자 위에 뜬다(번호·이름·▾ 는 DOM 에만, 누르면 같은 팝오버) |
| 이벤트 표시(칠하는 레이어) | Ⓔ 원 배지 | 작은 호박색 점(`editSceneEventMarkers.createEventBadgeMarker`). 무엇인지는 마우스 말풍선, 그림은 이벤트 레이어 |
| 포털 「⇢ 목적지」 배지 | 모든 레이어 | 이벤트 레이어에서만(`canvasPortalBadges` `data-edit-layer`). 팬·줌 시 DOM 재생성 없이 같은 프레임에 `translate3d` 동기 갱신(화면 픽셀 정밀도). 끄기/켜기(`editorState.showPortalBadges` · `oprn:canvas-portal-badges-shown`): 이벤트 패널 머리줄 `event-portal-badges-toggle`, 맵 이름 메뉴 `menu-map-portal-badges`, ⌘K `canvas-portal-badges-toggle` |

- 계약: `test/canvasCommandBar.test.ts`(바 순서·보내기·꽂힘·「선택한 W×H」·진행 줄), `test/editorPanelsSuite22.test.ts`(알약: 되돌리기·다시 실행),
  `test/studioBarActions.test.ts`(톱바 조수는 DOM 에만). e2e 는 조수 입구를 `canvas-command-open-assistant` 로 연다.
- 계약: `test/studioBarActions.test.ts`(왼쪽 묶음 순서·맵 메뉴 항목), `test/floatingMinimapHud.test.ts`(숨김 기본·이벤트로 띄움),
  `test/editorPanelsSuite22.test.ts`(배율 알약 구성).

## 기물 단위 편집 — 바닥 / 상위 / 기물 / 이벤트 (2026-11-29)

레이어 줄은 [지형 | 바닥 | 상위 | 기물 | 이벤트] 다. 바닥·상위는 예전 그대로 칸마다 칠하는 타일 층이고 각자 팔레트를 가진다.
「기물」은 저장 레이어가 아니라 **바닥·상위 타일의 묶음(찍힌 배치 하나)을 단위로** 고르는 보기다. 편집기 `Layer` 는
`"upper"` 그대로 두고 `upperEditUnit`(기본 `"tile"` = 상위, `"object"` = 기물)이 둘을 가른다
(`objectEditMode.ts` `editSurfaceOf`/`editSurfacePatch`, 단축키 Shift+2 상위 · Shift+4 기물, 명령 「레이어: 기물」).

- **팔레트 맨 위 「기물 | 타일」**(`panels/paletteKindToggle.ts`, `palette-kind-toggle`) — 2026-11-30 방향 C 부터 달지 않는다(팔레트는 톱바 레이어를 따른다). 옛 설명: 따로 기억하는 상태가 없고 위 레이어 줄과 같은
  `editSurfaceOf` 를 읽는다. 「타일」은 마지막으로 쓴 타일 층(바닥/상위, 기본 바닥)으로, 「기물」은 기물 보기로 간다. 이벤트·지형 붓에서는 숨는다.
  `tilePalette.ts` 의 보조 자식(`isAuxiliaryPaletteChild`)이라 제자리 팔레트 재사용을 깨지 않는다.
- **기물 보기**(`isObjectEditMode` = upper + object + 지형 붓·스포이트 아님): 팔레트는 기물 패널(`createLeftPropsPane`,
  `palette-work-pane-objects`) — 검색 칸 하나와 종류 묶음뿐이다(칩셋 이름·탭·거르개·설명 글 없음). 접힌 묶음 머리에 앞 기물 세 개를
  작은 그림으로 단다. 상호작용 프롭(멀티프레임)은 탭 대신 「상호작용」 묶음 하나로 같은 목록 끝에 있고 같은 검색을 쓴다. 기물을 무장하지 않은 클릭은 칠하지 않고
  `structurePlacementAt` 으로 배치를 고른다(`selectedStructureId`). 끌면 통째로 옮기고(`structureMove`), 선택에는 경계 상자·
  **구성 표시**(바닥 타일 칸 호박색·상위 타일 칸 보라 둘레선, 수는 이름 툴팁 「바닥 n칸 · 상위 n칸」)·막힌 칸 옅은 빗금
  (실제 `collision.isPassable`)·작업 막대(짧은 이름 + 아이콘 단추: 복제·뒤집기·앞/뒤·타일로 풀기·삭제, 이름은 툴팁·aria-label)가 붙는다.
  막대 자리는 `structureBarPosition`: 위·아래(가로로 캔버스를 훑는 자리 포함)와 좌우 후보 중 자기 상자·다른 기물을 하나도 안 덮는
  자리를 「위 가운데」에 가장 가깝게 고르고, 그런 자리가 없으면 덮는 넓이가 가장 작은 곳에 선다. Delete/Backspace 삭제, Ctrl/⌘+D 복제, Esc 해제(끄는 중이면 이동 취소).
- **바닥+상위 섞인 기물**: 킷 행렬이 `rows[].tiles`(바닥)와 `rows[].upperTiles`(상위)를 함께 실으므로 데이터 변경은 필요 없다.
  예: `bd-garden-gate`(정원 정문, 바닥 6·상위 14) — 놓기·고르기·끌어 옮기기·복제·삭제 모두 두 층이 같이 움직이고, 옛 자리 바닥은 `before` 로 돌아온다.
  캔버스 독의 「오브젝트」 단추는 「기물」로 부르고, 단추 안 단축키 글자(O)는 개수로 읽혀 뺐다(title·`aria-keyshortcuts` 에 남는다).
- 기물 보기에서는 바닥 층을 흐리지 않는다(`applyEditTileLayerPresentation(..., objectsView)`) — 기물은 두 층의 묶음이다.
- **데이터**: 새 표가 없다. 모든 작업은 `map.structurePlacements`(배열 순서 = 겹침 순서)와 킷 정의만 쓴다
  (`structureObjectEdit.ts` 순수 계산, `structureObjectActions.ts` store 작업, 각각 Undo 한 번). 옮기기·앞/뒤는 기물이 칠한 칸·층만
  `before` 로 되돌린 뒤(나중 배치가 실제로 칠한 칸·층 제외) 같은 페인트 경로로 다시 찍으므로, 찍은 뒤 둘레에 칠한 바닥은 남는다.
  「타일로 풀기」는 기록만 지워 타일은 남기고, 이후로는 바닥·상위에서 칸 단위로 고친다.
- **한계**: 배치 기록이 있는 기물(킷 스탬프)만 고를 수 있다. 타일 뒤집기 데이터가 없어 「뒤집기」는 비활성(툴팁으로 이유 표시).
  찍은 뒤 킷 정의가 바뀌면 옮길 때 현재 킷 칸 기준이다. 삭제는 기존 `eraseStructurePlacement`(상자 전체 복원)를 쓴다.
- **텍스처 교체 크래시·이식 소스 재요청**: 지연 칩셋 로드가 끝나 `bundled.ts` 가 `__grafts_`/`__look_` 텍스처를 지우면
  `BAKED_TILE_TEXTURES_REMOVED_EVENT` 로 `EditScene` 이 같은 틱에 원본 없는 표시 객체를 치우고 다시 그린다. 이식 소스 싣기 요청은
  타일셋이 아니라 소스 키(`unloadedGraftSourcesForMap`) 단위로 기억해, 두 번째로 찍은 기물의 소스도 싣는다.
- 계약: `test/structureObjectEdit.test.ts`.

## 태양과 그림자 (2026-10-04)

지형 막대 태양 아이콘 → 맵 설정. 선택적 `map.sunlight`는 기본 off다.
방향/고도/진하기/부드러움/집·나무 높이 배율, 저장·조수 계약은 [sunlight-shadows.md](sunlight-shadows.md).
`setMapSunlight`의 map lock/store 계측을 사용하며 타일·통행·시야를 바꾸지 않는다.

## 공식 맵 상한 1024×1024 (2026-10-01)

`src/project/mapSizeLimits.ts`의 `MAX_TOOL_MAP_DIMENSION = 1024`가 유일한 상한이다.
새 맵 창·맵 설정 크기·맵 가장자리 확장·편집기 맵 선택·조수 생성/크기변경·lint는 이 계약을 함께 쓴다.
공간 설계의 `SPATIAL_SIZE_MAX`, 조수 공간 스키마, 공간 캔버스 입력과 마을 오브젝트
`previewSize`도 같은 상수를 따른다. 1024까지 받아들이고 1025 이상은 기존 경로처럼
거부한다(가장자리 드래그 확장은 상한에서 멈춘다). 새 크기 제한 숫자를 하드코딩하지 않는다.

상한을 올리기 전에 런타임 타일을 카메라 주변만 유지하도록 수정했다. 전체 타일 배열·저장 크기와
NPC/길찾기 비용은 여전히 맵 내용에 따라 늘어난다. 성능 증거와 공식 경계/저장 왕복 검사는
`verify-shots/official-map-1024-20261001/SUMMARY.md`,
`verify-shots/map-size-1024-20261001/SUMMARY.md` 및 `openwiki/testing.md`의 같은 날짜 절을 본다.

1024 실측은 높이 없는 바닥과 NPC 0명 조건이다. 높이 붓의 비평탄 relief는
`EditScene.renderReliefLayer`에서 전체 맵 CanvasTexture를 만들므로 별도 비용이 남는다.
16px 기준 1024 맵의 relief 래스터 폭은 16,384px이며 이 경로는 이번 실측에 포함하지 않았다.

## 지형 설치 막대 확장 (2026-10-03)

현재 막대는 높낮이·표면·강·군집 선택을 제공한다. 경사로 네 방향/폭 2·4·6, 다리 두 둑 클릭,
군집 밀도·이동·삭제·복원, 실제 canMove 기반 통행 표시는 [terrain-placement-tools.md](terrain-placement-tools.md)를 먼저 읽는다.
절벽 윤곽·길·능선·계곡·호수·재질 혼합·혼합 군집·지형 도장·영역 잠금·경로 검사와 공통 대칭은
[terrain-design-suite.md](terrain-design-suite.md)를 읽는다. 설계 패널은 기존 지형 막대의 「지형 설계」에서 연다.
아래 초기 지형지물 기록의 북쪽 전용·고정 폭·다리 단일 클릭은 대체됐다. 타일+군집 변경은 `relief:true`와 실제 변경 `cells`를 함께 보내야 한다.

## 「지형」 도구 — 절벽 높이 지형 (2026-09-26, UI 명칭 2026-10-11)

머리줄 레이어 줄 **맨 왼쪽** 「지형」(`layer-relief`, [지형 | 바닥 | 상위 | 기물 | 이벤트])가 `tool: "relief"` 로 바꿔 `map.relief` 를 칠한다.
높이는 레이어가 아니라 붓이므로 `leftLayerSwitcher.ts` 의 `LayerSwitcherKey = Layer | "relief"` 와 `layerSwitcherKey(state)`(tool 이 relief 면 "relief")로
활성 표시를 가른다. 바닥·상위를 누르면 relief/event 도구에서 칠하기로 돌아온다.

옛 타일 도구 줄의 「도구」 메뉴(`sidebar-tools-menu`: 복사·붙여넣기·집기·밀기·통행·높이)는 **삭제됐다**(2026-09-26, 사용자 결정 — 거의 안 보고 쓸모가 없었다).
복사·붙여넣기는 Ctrl+C/V 와 선택 칩, 집기·밀기·통행은 단축키(I·4·6)로 남는다. 영역을 드래그로 잡으면 선택 바의 입력창이 먼저 뜨고 초점이 간다(아래 보조 줄의 더보기·단축키로 복사·붙여넣기·지우기). 자세한 바 동작은 [editor-ai-panel.md](editor-ai-panel.md) 「영역 드래그 지시 바」. 경로:

| 층 | 파일 |
|---|---|
| 진입 버튼 | `leftLayerSwitcher.ts` `LAYER_ROWS[0]` · `selectSwitcherKey` → `selectMapModeTool("relief")`, `menu.ts` 구독이 활성 표시 |
| 도구 상태 | `editorState.ts` — `tool: "relief"`, `reliefMode: raise\|lower\|flatten\|set\|mountain\|canyon\|smooth\|rough`, `reliefLevel`(**상한** 단 — 러프 올리기·산은 이 단까지, 단 지정은 이 단으로, 기본 4), `reliefRoughSize`(S·M·L·XL = 반지름 2·4·6·9, 기본 M), `reliefTopGrass`(기본 켬), `reliefDoodad`·`reliefDoodadOpen`(지형지물 팝업) |
| 캔버스 포인터 소유 | `canvasPointerOwnership.ts` (relief 는 페인트 도구처럼 드래그를 가진다). **오른쪽 버튼도** relief 에서는 영역 제스처가 아니라 칠하기다 — `EditScene` pointerdown 의 우클릭 분기가 `tool !== "relief"` 일 때만 영역을 잡는다 |
| 보이는 칸 집기 | `relief/screen.ts` `reliefPickCell` — 들린 언덕은 북쪽으로 올라가 그려지므로 땅 좌표 대신 화면에 보이는 칸(윗면/남쪽 벽)을 남쪽부터 거슬러 고른다. 붓·지형지물·호버가 같이 쓴다 |
| 스트로크 | `TilePaintEngine.applyRelief`. **기본은 러프 붓**(2026-10-03, 「1차 그리기」): `relief/roughBrush.ts` `roughReliefStroke` — 노이즈 덩이, 비탈은 3칸 폭 단, 노이즈 큰 쪽은 2단 절벽. 올리기·내리기는 누르고 있으면 350ms 마다 봉우리가 한 단씩 자란다(상한·0단에서 멈춤, 상한은 「누른 칸 +1」보다 낮아지지 않는다). 붓을 떼면 `EditScene.endPointerGesture` → `endStroke()` → `tidyReliefRegion`(지나간 사각형 안 1칸 폭 돌기·8칸 미만 섬·구멍 정리, 경사로 칸은 안 건드림)이 **같은 되돌리기 한 번**에 묶인다. 되돌리기로 버린 스트로크(`abandonOpenPaintGesture`)는 `endStroke(false)` — 정리 없음. **Shift 로 시작하면 예전 정밀 붓**: 붓 크기 N = 반지름 max(1, N-1) 원, 올리기/내리기는 첫 칸 ±1단, 평탄은 첫 칸 높이. 오른쪽 버튼은 `reliefInverseMode`(`reliefBrushMode.ts`) 반대 방식: 올리기↔내리기, 산↔골짜기, 다듬기↔거칠게, 평탄·단 지정 → 0단 지우기 |
| 붓 수식 | 정밀: `src/project/relief/edit.ts` `brushRelief`(산·골짜기는 `ops.ts` mountain/canyon 덧칠). 러프: `roughBrush.ts`(값 노이즈 `reliefValueNoise`, 상수 `TIER_WIDTH 3`·`CLIFF_NOISE 0.6`·`RELIEF_TIDY_MIN_AREA 8`) |
| 액션 | `reliefActions.ts` `commitReliefEdit` — relief 와 「윗면 풀」을 **한 번의** `store.updateMapTiles(..., {relief:true, cells})` 로 쓴다. 0단→올라온 칸의 1층을 `reliefTopGrassTile`(= 타일셋별 `plainGrassTileFor`, 버들항은 737)로 덮고 2층 덧그림을 걷는다. 덮기 전 타일은 **세션 메모리**(`coveredGround`)에 두고 0단으로 내려오면 돌린다(저장 안 함 — 새로고침 뒤에는 내리기로 원래 바닥을 복원하지 못함). `tileActions.ts paintRelief`(정밀)·`paintRoughRelief`·`tidyReliefStroke`·`setReliefStyle` 이 모두 이 길을 탄다. 바뀐 칸 없으면 store 를 안 건드린다 |
| 옵션 UI | **왼쪽 「지형」 패널** `panels/reliefToolbar.ts`(`mountReliefToolbar`, `editor.ts` 가 왼쪽 도크에 붙인다, CSS `styles/editor/relief-toolbar.css`): 맨 위 기본 도구 6개(땅 올리기·땅 내리기·물·길·숲·지우개, `terrain-main-*`, 용어는 `relief-terrain.md` 「기본 도구 6개와 용어」), 방식 아이콘 8개(`relief-mode-*`), 호버 예시 애니메이션, 크기 S~XL(`relief-size-*`), 상한 −/+(`relief-level-*`), 윗면 풀(`relief-top-grass`), 절벽 양식 select(`relief-style-select`, 지형이 올라와야 켜짐 → `relief.style`), 경사로 바로 붙이기와 기물 선택, 안내 한 줄(`relief-brush-hint`). `tool==="relief"` 일 때만 보인다. 타일 팔레트는 가리고 지형 패널을 보여 준다. 숫자 단축키는 일부러 안 붙였다(4·6 이 밀기·통행) |
| 지형지물 | `reliefDoodads.ts` — 팝업 탭 경사로·계단 / 벽면 / 나무 / 바위·덤불 / 다리. 다리는 바닥 deck 키트가 있는 칩셋에서 같은 높이의 두 둑 사이 낮은 틈에 폭 2칸으로 `levels`·`ramps=9`·널판 타일을 함께 쓴다. 경사로·계단은 `relief.ramps`(북쪽 오르막, 경사로 폭 4·계단 폭 2, 길이 = 절벽 단차와 같은 칸 수, 벽 아래가 평평해야 함; 같은 절벽에 붙은 기존 북쪽 계단은 새 경사로 영역에 전부 들어올 때 교체 가능), 벽면은 칩셋 키트(덩굴·담쟁이 덧그림)를 `relief.wallDecor` 로, 나무·바위는 키트를 3층 스탬프(`paintTilesBulk preservePattern`, 같은 단 위에만). 카탈로그는 `tileset.structureKits` 중 덧그림만 있는 키트를 태그·이름으로 고른다(탭당 24개) — 키트 없는 칩셋은 경사로만. 판정 `planReliefDoodad` 하나를 고스트(`editSceneHoverPreview.ts renderReliefHover`, 초록/빨강)와 놓기가 같이 쓴다. 고스트 판정은 `oprn:relief-doodad-hover` 이벤트로 막대 안내에 뜬다. 오른쪽 버튼·Esc = 그만 놓기 |
| 렌더 | `EditScene.ts` — `relief: true` 변경은 `editSceneRenderPlan` 이 `kind:"relief"` 로 가른다(칸이 같이 오면 그 칸도 다시 그린다). 맵 전체 타일 재렌더 없이 `scheduleReliefRender`(굽기 비용 2배 간격 스로틀)가 ① `syncReliefLiftedTiles` 로 **들림이 바뀐 칸의 타일만** 다시 올리고 ② `renderReliefLayer` 로 절벽 띠를 굽는다(`buildReliefStripTextures` 의 `reuseKeys` 로 같은 크기 캔버스 텍스처 재사용). 들린 하층 타일은 절벽 컨테이너(`reliefLayer`)에서 띠와 줄 depth 로 섞인다 — 지도는 [relief-terrain.md](relief-terrain.md) |

**드래그 렉 (2026-09-26 수정):** 예전 `paintRelief` 는 셀 정보 없는 `store.updateMap` 이라 포인터 표본마다 맵 전체 `structuredClone` →
`EditScene.redraw()`(전 타일) + 절벽 전체 재굽기 + 새 텍스처, 그리고 `editor.ts refreshPanels` 가 좌측 팔레트를 통째로 다시 지었다
(20×15 빈 맵, 표본 40개 드래그 9.9초 · long task 7.2초 실측). 이제 `relief: true` 는 `isTileCellChange` 가 참이라 패널·검사 캐시·이벤트 편집기가
타일 붓과 같이 가볍게 넘기고, 씬은 절벽 그림 한 번과 들림이 바뀐 칸의 타일만 다시 그린다(통합 2026-10-01). **relief 만 바꾸는 새 쓰기 경로는 `relief: true` 를 달아라.**

**타일 굽기는 없앴다 (2026-10-01, 사용자 결정):** 2026-09-27 에 숲마을·합본 마을+레트로 월드맵 칩셋에서만 높이를 하위 층 절벽 타일로 굽는 경로(`reliefBake.ts`, `relief.baked`)를 넣었으나 걷어냈다. 그 칩셋들은 2026-09-29 EasyRPG 계열 폐기로 쓰지 않고, 굽기 자체도 망가져 있었다 — 남향 벽만 서서 윗면·북·동·서 가장자리가 안 보였고, 벽이 붓 자리보다 1~2칸 남쪽에 섰고, 2단을 쌓으면 벽끼리 덮어써 조각났다. 이제 모든 칩셋이 같은 덧그림이다. 절벽을 하위·상위 붓으로 고칠 수 없다는 옛 한계는 다시 남는다.

주의: 높이는 「윗면 풀」(기본 켬)일 때 0단에서 올라온 칸의 1·2층만 바꾼다 — 그 밖의 타일 층은 그대로다. 대신 화면에서는 들린 칸의 하층·상층 타일과 이벤트 그림이 윗면으로 올라가 그려지고(편집기·게임 같은 `screen.ts` 들림 표), 게임에서는 `canMove` 가 단 차이를 막는다(2026-10-01 통합, `runtime-project-schema.md` 「높이 지형」·[relief-terrain.md](relief-terrain.md)). 높이 쓰기 경로를 새로 만들 때는 `relief: true` 를 달고, 들림이 바뀌는 칸은 `reliefTileSlotChangedCells` 로 부분 갱신한다. 조수 도구는 `editor-ai-tools.md` 「절벽 지형 도구」.

## 맵별 16/32/48px 좌표

타일 크기 관련 수정은 [tile-geometry.md](tile-geometry.md)를 먼저 읽는다. 원본 아틀라스 슬라이싱과 맵 월드 좌표, 미리보기 표시 크기를 구분한다.

> **Encoding note:** Some Korean descriptive text has EUC-KR→UTF-8 mojibake from the original source commit. English terms, file paths, and code references are intact. For accurate Korean, consult the referenced source files. Partial automated restoration applied; remaining garbled CJK is irreversibly corrupted.

Read this before editing editor-facing behavior. Identifies which workflow owns a request and lists agent cautions.

## 맵 칸 층은 `mapLayers.ts` 로만 읽고 쓴다 (MZ식 4층, 2026-09-24)

맵 칸은 1층(`lowerTiles`)·2층(`lowerOverlayTiles?`)·3층(`upperTiles`)·4층(`upperOverlayTiles?`)·그림자(`shadowBits?`)다.
스키마는 [runtime-project-schema.md](runtime-project-schema.md) 맨 앞 절.

- **새 코드와 고치는 코드는 층 필드를 직접 인덱싱하지 않는다.** `layerTileAt`/`setLayerTileAt`/`shadowAt`/`setShadowAt`/
  `cellLayerTiles` 를 쓴다. 선택 필드는 쓸 때만 생기고, 없는 맵이 옛 맵이다.
- **맵을 새 크기로 다시 만드는 코드는 1층·3층을 새로 만들기 전에 반드시** `cropExtraLayers(map, oldW, oldH, x, y, w, h)`
  (좌상단 크기 바꾸기는 `x=y=0`) 또는 `remapExtraLayers(map, w, h, sourceIndex)` 를 부른다. 안 부르면 선택 층이
  옛 길이로 남아 칸이 비껴 그려지고, 불러올 때 그 층이 버려진다(경고). 실측: `resize_map` 도구·마을 넓히기
  (`authorVillageToolDef.growExistingVillageMap`)·Pi 고스트 증분(`ai/piAgent/mapDelta.ts`)·장소/프리셋 잘라내기
  (`regionReferenceSnapshots.ts`, 옛 `referencePresetSnapshot.ts` — 2026-09-25 `regionReferenceImport.ts` 로 통합)가 빠져 있었다. 찾는 법:
  `git grep -nE "\.(width|height) *= [^=]"` 과 `{ ...map, width, height, lowerTiles… }` 스프레드.
- `{ ...map, lowerTiles: [...] }` 처럼 **같은 크기** 사본은 선택 배열을 공유한다. 그 사본의 선택 층을 제자리에서
  바꾸면 원본도 바뀐다 — 바꿀 거면 `cloneExtraLayers` 를 같이 펼친다(`updateMapTiles` 선례).
- 칸을 비울 수 있는 변형기(지우개·조수 지우기 도구 등)를 새로 만들면 끝에서 `compactMapLayers` 를 부르고
  `mapLayers.ts` 머리말 목록에 더한다.
- 통행 표시·검사는 `cellPassability(tileset, map, i)` / `isPassable` 로 네 층을 본다. 1층+3층만 읽어
  `tilePassability(l, u)` 를 부르는 옛 패턴은 2·4층을 놓친다.
- 2·4층은 합성·호수 자동타일·받침 없이 칩 그대로 그린다. 캔버스 그리기(`mapTileDraw.drawMapTileLayers`)와
  에디터 Phaser(`renderTileCellLayer`) 순서는 1 → 1층 스택 → 2 → 그림자 → 3 → 3층 스택 → 4.
  **알려진 차이:** 캔버스·에디터는 순서대로 겹쳐 4층이 언제나 3층 위지만, 게임은 깊이 규칙이라 3층 ★ + 4층 ×/○ 칸에서
  3층 ★ 가 위다([runtime-pre-edit-routing.md](runtime-pre-edit-routing.md) 같은 날 절).
- 붙여넣기 미리보기(`EditScene.renderPastePreviewGhost`, 조각 순서 `pastePreviewGhost.ts`)는 확정 붙여넣기와 같이
  1층·1층 스택·2층·그림자·3층·3층 스택·4층을 그린다. 2·4층은 합성 없는 칩이다(2026-10-26).
  아직 1·3층만 보는 곳: `houseInteriors.ts`, `eventTools` 의 빈 칸 판정.
  (`changeset.tileBuffersDiffer`·`countTileChanges`·Pi 고스트 증분은 2026-09-25 에 네 층을 알게 됐다.) 조수 쓰기 도구(`paint_tiles`·`fill_region`·`tile_erase`·
  `clear_region`·`clear_map`·`mirror_region`·`copy_map_region`·`stamp_layer_block`·`paint_shadow`)는 네 층을 안다 —
  계약은 [editor-ai-tools.md](editor-ai-tools.md) 「조수 쓰기 도구의 네 층」 절(2026-09-25).
- `mapHelpers.setLower` 는 그 칸의 2·3·4층·그림자를 함께 비운다. 선택 칸이 모두 빈 맵의 키 정리는
  `toolRunner.runToolDefinition` 이 쓰기 도구 실행 직후 한 번 한다(`compactTouchedMapLayers` — 선택 칸이 있고 이 도구가 건드린 맵만:
  새 맵·`tileBuffersDiffer`·키가 새로 생긴 맵. 손대지 않은 맵의 빈 배열은 남긴다).
- **toolRunner 의 업로드 타일셋 바꿔치기 거부(2026-09-25):** 쓰기 도구가 업로드 타일셋(`image.type === "uploaded"`)을 쓰던 기존 맵의
  `tilesetId` 를 바꾸고 인자 `tilesetId` 가 그 새 값이 아니면 `uploaded-tileset-replaced` 로 거부하고 draft 를 버린다
  (`rejectUploadedTilesetSwap`). 이유는 Rasak 얼음 동굴 시험에서 `run_dungeon_room_pipeline` 이 사용자 타일셋을 `easyrpg_chipset_dungeon`
  으로 말없이 바꾼 일. 프로젝트를 통째로 되돌리거나 갈아 끼우는 도구만 `ToolDefinition.allowsTilesetChange: true` 로 빠진다
  (`revert_last_edit`·`reset_project`). 새 쓰기 도구가 업로드 타일셋 맵의 칩셋을 바꿔야 하면 플래그가 아니라 `tilesetId` 인자를 받게 하라.
  계약·회귀는 [editor-ai-tools.md](editor-ai-tools.md) 「실행기 계약 — 업로드 타일셋 칩셋 바꿔치기 거부」.
- **toolRunner 의 칩셋 계열 검사(2026-09-25):** `ctx.currentMapId` 가 있으면 새 맵·칩셋이 바뀐 맵이 지금 보는 맵과 다른 계열
  (`src/project/tilesetFamily.ts`)일 때 `tileset-family-change` 로 거부한다(사용자 승인 계열 `ctx.approvedTilesetFamilies` 는 통과).
  새 시공 도구가 칩셋을 스스로 고르면 이 검사에 걸린다 — tilesetId 인자를 받게 하라. 흐름은 [teaching-assistant-tilesets.md](teaching-assistant-tilesets.md) 「칩셋 계열 규칙」.

## 맵 목록 클릭은 즉시 선택한다 (2026-09-18 후속)

물 타일 시계 공유만으로 실제 목록 클릭 지연은 해결되지 않았다. 실제 13맵 프로젝트
복사본의 목록 클릭 프로파일에서 `ruleAuditViolationCount → projectLint → checkRoundtrip`
전체 직렬화·정규화와 숨은 `project-export-json` 전체 복사가 전환마다 반복됐다.

- `mapList.applyTreeSelection`은 `clearMapDissolveVeil` 후 동기로 선택한다. 목록 클릭에
  조수의 cover → paint wait → reveal을 다시 붙이지 않는다. 기존 조수의 예약된 swap도
  취소해야 클릭한 맵을 나중에 덮어쓰지 않는다. 조수 이동 연출은 별도로 유지된다.
- `ruleAuditPanel`의 검사 결과는 프로젝트 참조와 `store.getVersionToken()`의
  lineage/generation으로 캐시한다. 맵 선택·줌은 재검사를 하지 않고, 편집·undo·교체는
  새 버전에서 검사한다. 진단 자체의 규칙은 바꾸지 않는다.
- `ProjectExportMirror`는 동일 내용 버전의 draft 제거 JSON을 재사용한다.
  editor/history는 계속 최신 상태로 갱신하고, 편집기 종료 시 캐시와 타이머를 버린다.
- 맵 잠금 상태의 패널 갱신은 기존 microtask 큐를 공유해 선택 갱신과 합친다.

실제 맵 목록 DOM 클릭 → 전환 완료 관측: 0.85~1.03초 → 0.12~0.20초(격리 복사본,
Chromium/SwiftShader). 운영 서버 자체의 응답 시간과는 구분한다.
측정·회귀 범위: `reports/2026-09-18-map-list-navigation.md`.

AI 타일 도구도 같은 왕복을 호출마다 돌리지 않는다(2026-09-22). `runTool`의 커밋은
`skipRoundtrip`으로 직렬화 왕복을 건너뛰고, 클러스터 규칙은 타일 버퍼가 바뀐 맵만
검사한다. 초안을 스토어에 넣는 `applyProposedProject`는 왕복과 전체 클러스터 검사를
그대로 한다. 고스트 미리보기는 이미 만든 칸의 스프라이트를 유지하고 새로 깔린 칸만 추가한다.

맵 목록의 추가 비용도 프로젝트 단위로 캐시한다. `collectMapLinkStats`는 같은 프로젝트
객체에 대해 transfer 명령과 map connection을 한 번만 인덱싱하고, store가 새 프로젝트
객체를 만들면 `WeakMap` identity로 자동 무효화한다. 썸네일의 타일 배열 해시도 맵 객체
identity별로 재사용한다. 따라서 목록을 다시 그릴 때 맵 수가 많거나 큰 맵이 섞여 있어도
연결 통계와 타일 배열 전수 순회가 행마다 반복되지 않는다. 맵 데이터 객체를 직접 mutate하는
새 경로를 추가하면 이 캐시 계약을 깨므로, 편집은 store의 `updateMap`/`update`를 통과시킨다.

툴바의 규칙 감사 배지는 차가운 캐시에서 동기 `projectLint`를 실행하지 않는다. 첫 화면은
배지를 비워 두고 한 프레임 뒤 계산한 결과로 갱신하며, 감사 패널을 직접 열거나 캐시가 있으면
기존 동기 진단 계약을 사용한다. 그래서 대형 프로젝트의 로드와 첫 캔버스 페인트가 전체
직렬화 왕복 검사에 막히지 않는다.

100×100처럼 큰 맵은 `EditScene`이 처음부터 전체 타일 GameObject를 만들지 않는다. 현재 카메라
주변 창(여유 2칸)만 먼저 materialize하고, 카메라가 다른 타일 창으로 이동할 때 새 창을 추가한다.
기존 화면 밖 컬링은 이미 만들어진 객체를 숨기는 후처리라 초기 진입 렉을 줄이지 못했기 때문에,
대형 맵 경로에서는 생성 자체를 지연한다. 캡처 모드와 작은 맵은 전체 렌더 계약을 유지한다.

호스트 프로젝트 부팅도 같은 대용량 문서를 중복해서 읽지 않는다. `initializeTeamAccess()`가
받은 팀 revision을 `startTeamSession()`의 첫 기준점으로 재사용해야 한다. 첫 폴링을 `-1`에서
시작하면 변경이 없는데도 `store.refreshFromHost()`가 5~8MiB 프로젝트 JSON을 다시 전송하고
파싱한다. 데이터베이스 모달은 초기 편집기 경로에 정적으로 포함하지 않고,
`databaseModalLazy.ts`를 통해 사용자가 데이터 편집을 열 때만 청크를 가져온다.
대형 커스텀 칩셋 팔레트도 첫 96칸만 동기로 만들고 나머지는 짧은 배치로 빠르게 채운다.
전체 순서와 선택 계약은 유지하면서 수천 개 버튼 생성이 첫 캔버스 페인트를 막지 않게 한다.
물 애니메이션은 스트립마다 하나의 드라이버만 두며, 대형 맵 컬링으로 숨겨진 부모 컨테이너의
쿼터 이미지는 프레임 변경 때 건너뛴다. 자식 이미지의 `visible`만 보지 말고 부모 체인까지
확인해야 화면 밖 호수 쿼터 갱신이 다시 살아나지 않는다.

## 자동저장이 프로젝트 문서를 여섯 번 지나가지 않는다 (2026-09-25)

실제 프로젝트에서 편집기 렉의 지배 요인은 맵 크기가 아니라 **프로젝트 문서 크기**였다.
실측(rasak town-host 사본: 맵 8개·최대 68×44·타일셋 322개): `tilesets` 91.6MB 중
`referenceDocuments`(AI 학습 MD·그림) 42MB, `maps` 는 0.1MB. 타일 1칸 칠하기는 2.8ms 로 이미 싸다.
그런데 자동저장 한 번(`saveMapPatch` 본문)이 메인 스레드를 **5,135ms** 잡았고, 저장 영수증이
추가로 2,943ms 를 썼다. 즉 편집을 멈춘 4초 뒤마다 약 8초가 얼었다.

원인은 한 번의 저장이 프로젝트 전체를 여섯 번 지나간 것이다: `projectWithoutEventDrafts` ×2(딥클론,
각 590ms) + `serialize` ×2(각 723ms) + `JSON.parse` ×2(각 356ms), 그리고 그 위에
`diffProjectDocuments` 가 타일셋 322칸을 **문서 본문까지** `JSON.stringify` 로 비교(1,535ms).

### 계약

- **`MapPatchInput` 은 이미 투영된 문서를 들고 온다.** 어댑터(`electronRepository.saveMapPatch`)는
  `projectWithoutEventDrafts` 를 다시 부르지 않는다. 한 번 더 부르면 저장 한 번에 전역 딥클로이가 두 번 더 돈다.
- **비교는 `projectWireView` 로 한다.** 예전의 `JSON.parse(serialize(x))` 왕복이 「보기」로 사 주던 것은
  버려진 `terrainTemplates` 제거뿐이고, 그건 얕은 보기로 공짜로 얻는다. 복사가 사라져 배열 실체가 살아남는다.
- **참고문서는 비교에서만 건너뛴다.** `projectPatch.sameTilesetValue` 는 문서 부분을 배열 실체(`===`)로 보고,
  다르면 노드별 기억을 가진 요약(`jsonContentDigest`)으로 한 번만 본다. 문서 밖 필드는 기존 `sameValue` 그대로다.
  요약의 동일성은 `canonicalJsonOf` 와 같으므로(`contentDigest.ts` 머리말) 변경 판정이 달라지지 않는다.
  **문서가 실제로 바뀌면 패치는 문서 전체를 싣는다** — 거짓 「그대로」는 데이터 손실이고 거짓 「바뀠다」는 전송량만 늘린다.
- **기준본은 참고문서 배열을 공유한다.** `persistedBaseline`·`acceptedBaseline` 에서 바깥 `structuredClone` 을 없앴다
  (복제는 `projectWithoutEventDrafts` → `cloneProjectSharingReferenceDocuments` 가 한다).
  이게 없으면 기준본의 문서가 언제나 「다른 배열」이라 위 요약이 저장마다 cold(실측 2,434ms)로 떨어져 이득이 사라진다.
- **패치 값만 와이어 JSON 으로 맞춘다.** `withWirePatchValues` 가 실제로 실려 나가는 항목만 왕복시킨다.
  호스트는 패치를 기준 문서에 얹어 저장문을 만들므로(`applyProjectDocumentPatch`) 값이 `serialize` 바이트와 동등해야 한다.
  비용은 프로젝트가 아니라 변경량(칠하기 한 번 = 맵 하나)에 붙는다.
- **빈 Electron 문서 패치는 호스트 쓰기를 건너뛴다.** 자동저장 표시는 직전 저장 시각을 유지하고, 수동 저장은 「이미 최신 상태입니다」를 표시한다.
  테스트 플레이는 부팅 정규화를 기다린 뒤 미저장 변경이 있을 때만 `flush()`를 호출한다.
- **3초 팀 폴링의 동일성 비교는 `jsonEqual` 이다.** `store.refreshFromHost` 가 쓰던
  `serializeForComparison` ×2(각 2,486ms)를 값 비교로 바꿨다. 같은 객체를 만나면 지나가고 첫 차이에서 멈춘다.
- **저장 영수증(`receipt.contentIdentity`)과 `verifyPersistedRevision` 은 건드리지 않았다.** 그 둘은 반드시
  같은 정규화를 써야 하고, `serializeForComparison` 은 `deserialize` 로 기본값을 채운다 —
  한쪽만 요약으로 바꾸면 호스트에서 읽어 온 값과 비교가 어긋나 통과하던 증명이 깨진다.


삭제 방향 · 문서 밖 필드 보존 · 패치를 얹으면 `serialize` 와 동등)와 기존 `test/persistence/` 저장 계약.

## 안 바뀐 타일셋은 복제하지 않는다 — 타일셋 구조 공유 (2026-09-27)

**계약: 스토어가 들고 있는 타일셋 객체(`store.getCurrent().tilesets[id]` 와 그 안의 모든 것)는 제자리에서 고치지 않는다.**
바꾸려면 `store.update(draft => { draft.tilesets[id]... })` 의 draft 로만 바꾼다. 같은 타일셋 객체를 현재본·
이전 현재본(되돌리기·조수 기준선)이 함께 가리키므로, 제자리 수정은 저장 diff 에서 사라지고 여러 스냅샷을 동시에 바꾼다.

왜(Electron 앱 실측, 82MB 프로젝트·타일셋 354칸, `verify-shots/perf-app-save/SUMMARY.md`): 편집 하나마다 타일셋 80MB 를
깊은 복사했고, 복사본이 늘 새 객체라 다음 저장의 diff·커밋 요약이 타일셋 전부를 다시 봤다.

- `store.update` 는 `cloneProjectForMutation` (`projectClone.ts`)을 쓴다. `draft.tilesets` 는 **접근자 사전**이라
  변경기가 읽는 타일셋만 복제된다. 변경기가 끝나면 `finishProjectMutation` 이 보통 객체로 확정하고,
  읽기만 한(`Object.values` 로 훑은) 타일셋은 `jsonEqual` 로 대조해 원본 객체로 돌려 놓는다. 삭제·추가·사전 통째 교체도 된다.
  변경기가 던져도 `finally` 에서 확정하므로 접근자가 새지 않는다.
- 도구 경로(`runToolDefinition`)는 `createDraft` 를 그대로 쓰되, 커밋 직전 `shareUnchangedTilesets` 가 내용이 같은
  타일셋을 원본 객체로 되돌린다(354칸 대조 약 0.3s). `summarizeChanges` 의 타일셋 비교는 `JSON.stringify` ×2 대신 `jsonEqual`.
- `eventDraftVault.cloneKeepingDigests` (도구 뒤 `store.replace` ·로드의 초안 보존)는 맵 이벤트만 고치므로 타일셋을
  복제하지 않는다.
- 기준본(`baselineFrom`)·되돌리기 스냅샷(`projectWithoutEventDrafts`)은 여전히 깊은 복사다 — 로드 정규화가
  `this.current` 를 제자리에서 고치므로(`normalizeCurrentProject`), 그 앞에서 만든 사본은 떼 두어야 한다.

실측(Bun, 실제 `ProjectStore`+`electronRepository`, 브리지 스텁, 같은 스크립트를 main 과 비교):
`store.update` 1.0–1.1s → 0.19s, 도구 한 칸 칠하기 3.0s → 1.6–1.8s, 그 뒤 저장 7–14s → 3.2–3.7s.
남은 바닥은 문서 크기 자체다 — `docs/superpowers/specs/2026-09-27-shared-tilesets-by-reference-design.md`.

## DB 레코드 편집은 컬렉션만 복제한다 (2026-09-25)

`updateDatabaseRecord` 는 텍스트·숫자 필드에서 **키스트로크마다** 불리는데 `store.update` 를 타서
프로젝트 전체를 `structuredClone` 했다 — 실측 이름 한 글자당 778ms(최대 1,392ms).
`store.updateDatabase(collection, mutator, change)` 는 `database[collection]` 만 복제한다.

- 레코드 **객체까지** 복제한다. 호출부가 레코드에 필드를 직접 대입하므로, 배열만 슬라이스하면
  이전 리비전과 지속화 기준본이 들고 있는 객체를 같이 바꿔 버린다.
- `ensureSwitchVariableSlots` 는 돌린다 — 아이템 스위치 바인딩(`items[].switchId`)이 이 경로로 쓰이고
  `ensureItemSwitchDefs` 가 그 값을 읽는다.
- `removeLegacySpriteReferences` 는 돌리되 **`draft.database` 로 스코프**한다. DB 레코드 편집은 database 안에만
  참조를 만들 수 있고(배우 `characterResourceId`·적 `monsterResourceId` 등), 프로젝트 전역 재귀는
  42MB 참고문서 문자열까지 훑는다(실측 99ms).
- `ensureProjectMapConnections`·`ensureMapTreeCoversAllMaps` 는 O(맵)이라 사실상 공짜다 — 검증 안 된 skip 을 늘리지 않는다.

## 참고문서가 많은 프로젝트의 DB 되돌리기 스냅샷 (2026-09-25)

`databaseModalDirtySession`은 모달을 열거나 clean 상태를 갱신할 때와 되돌릴 때
`cloneProjectSharingReferenceDocuments`를 사용한다. `store.update`와 같은 계약이며
타일 참고문서 배열은 통째로 교체하는 불변 데이터로 공유한다. 기존 전체 structuredClone은
PAW380의 대용량 MD/그림을 추가 복사했다. 참고문서 원소를 직접 mutate하는 새 경로를 만들면 안 된다.
맵 제외 dirty 서명, 현재 맵/mapTree 보존, DB 편집 복원과 히스토리 절단 계약은 유지한다.
수정한 실제 빌드에서 PAW 프로젝트 DB→타일→외부 소재7카드→장소2개 AI 패널을 열고
브라우저 오류0을 관찰했다. DB 준비21,088ms는 성능 개선 완료를 의미하지 않는다.
증거는 `output/paw-380-corrections/editor-observations.json`이며 테스트/게이트는 실행하지 않았다.

## database 표면 CSS 지연 로드와 공용 다이얼로그 (2026-09-21)

database/index.css 진입 시트가 databaseModal.ts 청크에 묶여 늦게 로드된 뒤(2026-09-19
PR #997), 그 청크 밖에서 여는 공용 다이얼로그가 스타일 없이 렌더되는 회귀가 실측됐다
(맵 설정 → 배경 음악 → 곡 선택: backdrop이 fixed/1200이 아니라 static/투명, 피커 grid가
block, 검색창은 브라우저 기본 2px inset — 스타일시트에 규칙 자체가 없었다).
**계약:** database 어휘 클래스(db-enemy-dialog, db-resource-picker 등)로 화면을 만드는
모듈은 databaseModal 청크 안에 있거나, 청크 밖이라면 자기 진입점에서
`@/styles/database/index.css`를 import 해야 한다(모듈당 한 번 평가라 자료집 경로와
겹쳐도 무해). 회귀 감별법: computed style이 예상과 다르면 승자 게이트보다 먼저
`document.styleSheets`에 그 선택자가 존재하는지부터 확인하라 — 이 함정은 콘솔 에러를
남기지 않는다. 증거: output/evidence/map-bgm-picker-css/(03 깨짐 vs 10/11 복구).

## 맵 전환과 물 타일 애니메이션 공유 (2026-09-18)

`chipsetTileRender`의 애니메이션 타일·호수 쿼터는 `sharedTileAnimation`을 통해
**씬·애니메이션 키마다 숨겨진 Sprite 하나**를 공유한다. 각 타일은 Image이고,
`animationupdate` 때 프레임만 따라간다. 알파·틴트·컨테이너·컬링은 타일별로 유지한다.
마지막 Image가 파괴되면 공유 Sprite도 파괴한다. 새 타일은 현재 공유 프레임부터 시작한다.

9/16의 재생성 비용 설명은 불완전했다. 실제 CPU 프로파일에서 물 맵 전환의 주범은
`AnimationState.destroy → AnimationManager.off → EventEmitter.removeListener`였다.
타일마다 Sprite를 만들면 각 Sprite가 같은 전역 `remove` 이벤트에 구독하므로,
수만 개를 개별 해제할 때 리스너 배열을 매번 훑고 복사한다. **타일별 Sprite로 되돌리지 마라.**
NPC·캐릭터 Sprite와 런타임 렌더 경로는 이 변경의 대상이 아니다.

96×96 물 맵 왕복의 동기 선택 처리: 10.01~13.92초 → 0.32~0.46초.
브라우저에서 1,000개 Image의 두 프레임 재생, 공유 리스너 1개, 전량 파괴 후 0개를 확인했다.
실측 범위·근거: `reports/2026-09-18-map-switch-performance.md`.


## 편집기 CSS·목록 비용 (2026-09-25)

- **런타임 시트는 편집기 첫 화면에 없다.** `src/styles/index.css` 는 `runtime/index.css`(~570KB) 대신
  `runtime/fonts.css`(픽셀 글꼴 `@font-face` 넷)만 즉시 싣는다 — 저자가 UI 글꼴로 픽셀 글꼴을 고르면 편집기
  크롬과 맵 이름표도 그 글꼴을 쓴다. 나머지는 `src/app/runtimeStyles.ts` 의 `preloadRuntimeStyles()` 가
  `src/app/runtimeStylesheet.ts`(부수효과 import 하나 — CSS 게이트가 TS 의 `import "….css"` 로 엔트리를 찾는다)를
  동적 import 해 싣는다. 부르는 곳: 플레이 모드(`mode.ts`), 테스트 플레이·전투 테스트(`testPlayModal.ts`, 렌더 전 대기),
  퀵 전투, 자료집 열기(`databaseModal.ts`·`databaseModalLazy.ts`), 이벤트 편집기 열기, 명령 미리보기
  (`renderCommandPreview`·`renderDialogueLookSample`). **새 편집기 표면이 런타임 DOM(대사창·전투·상태 메뉴·
  `.play-viewport`)이나 `--runtime-*` 토큰을 쓰면 그 표면을 여는 곳에서 `preloadRuntimeStyles()` 를 불러라.**
  레이어 순서는 `index.css` 첫 줄이 먼저 선언하므로 늦게 들어와도 승자가 같다 — 승자 게이트 대조(HEAD 기준)에서
  편집기 엔트리의 변화는 런타임 출처 선언 10,287건이 빠진 것뿐이고 편집기 선언의 승자는 하나도 안 바뀌었다.
  출하 플레이어(`src/player/player.css` → `playerRuntime.css` → `runtime/index.css`)는 그대로 즉시 싣는다.
- **자료집 리소스 고르기**(`databaseResourcePickerDialog.ts`)의 한 줄 목록(BGM 281곡 등)은
  `createVirtualList`(`container` 옵션으로 기존 `-list` 요소를 스크롤러로 재사용, `setItems` 로 스크롤 보존 갱신,
  `measureRows`)로 창만 그린다. 목록은 대화상자가 문서에 붙은 뒤 채운다(떨어진 상태는 뷰포트 0 → 전량 렌더).
  열 때 현재 선택으로 스크롤하고, 행을 다시 그려도 목록 안 초점은 선택 행으로 돌아온다. 아이콘·이미지 격자는
  auto-fill 열과 줄바꿈 이름표라 행 높이가 균일하지 않아 가상화하지 않는다.
- **타일 팔레트 칸 입력은 판(grid) 하나가 받는다**(`tilePaletteGrid.ts` `installCellActivation`). 칸마다 리스너 셋을
  달던 비용이 커스텀 아틀라스 2,000칸에서 컸다. 스탬프 제스처가 grid 의 pointerdown 에서 전파를 멈추므로
  **제스처보다 먼저** 설치한다. 커스텀 팔레트는 칸 수가 512 를 넘으면 **2D 가상화**한다(`tilePaletteVirtual.ts`,
  `makeCustomPalette` 가 설치; 보이는 창 ± 18행·1열만 DOM, 칸은 `--vr`/`--vc` 절대 배치). 필터는 DOM 을 만들지
  않고 목록만 바꾼다(`refreshPaletteFilter` → `setCustomPaletteFilter` → `VirtualPalette.refreshFilter`). 이 경로에서는
  **`chipset-tile-N` 이 DOM 에 있다고 가정하지 마라** — 선택·스포이트 노출은 `setVirtualPaletteActive` /
  `revealVirtualPaletteTile`, 화살표·Home/End 는 가상 팔레트 자체 keydown 이 맡는다. 스탬프 미리보기는 렌더된
  칸만 돈다(스크롤하면 드래그 취소). 512 이하·rAF 없는 환경(vitest fake DOM)은 예전 전체 렌더.
- **이벤트 편집기는 줌·격자·선택 사각형·붓 고르기 같은 editorState 변화에 본문을 다시 짓지 않는다**
  (`editorStateNeedsEventEditorRefresh`). 본문이 실제로 읽는 필드(맵·이벤트·페이지·도구·레이어·좌표 대기)는 그대로 갱신한다.
  명령 행에 `content-visibility` 는 걸지 않았다 — 깊이 레일 `::before` 가 행 밖(음수 left)에 그려져 페인트 격리에 잘린다.
- **body 루트 `:has()` 대신 상태 클래스:** `body.is-test-play-open`(테스트 플레이 셸이 붙이고 `closeTestPlayModal` 이 뗀다),
  `body.has-ai-work-strip`(`aiWorkStrip.ts` `applyLayout`). `body:has([data-testid='resource-modal'])` 는 리소스 관리자 창도
  `.database-modal-backdrop` 이라 같은 규칙의 첫 선택자가 이미 덮어 지웠다. `body:has(.database-modal-backdrop:not(.is-parked))`
  는 남겼다 — 그 클래스를 쓰는 창이 10곳이라 한 소유자가 상태를 들 수 없다.
- 팀 보기 전용(`teamReadOnlyUi.ts`)의 body 변이 관찰은 프레임당 한 번으로 모으고, 자료집 대상이 하나도 없으면 조회 한 번으로 끝낸다.

## 편집기 재렌더 비용 — 줌은 카메라 경로다 (2026-09-16)

`EditScene` 의 전체 재렌더(`redraw`)는 타일 GameObject 를 전부 파괴하고 다시 만든다.
Phaser 3.90 에서 이 재생성은 **O(N²)** 다: `Container.add` 가 자식을 이전 display list 에서
떼는데(`removeFromDisplayList` → `DisplayList.remove` → `ArrayUtils.Remove` 의 `indexOf`),
`Container.remove`/`removeAll(true)` 의 destroy 경로도 같은 `indexOf` 를 탄다.

- **`renderStateKey` 에 `zoom` 을 다시 넣지 마라.** 타일 오브젝트의 모양·좌표는 줌에
  의존하지 않는다. 줌 변경은 `redrawWhenViewStateChanges` → `applyCameraZoomOnly`
  (`applyCameraView(preserveLookAt=true)` + 내비 기하 + 배경 레이아웃 + 뷰포트 게시)가
  처리하고, 화면 밖 타일 컬링은 다음 `update()` 가 `worldView` 변화를 보고 스스로 다시 계산한다.
  실측(48×48 / 96×96):  1단계가 723~862ms / 11.4~17.5초 → 41~100ms / 67~110ms.
- **`renderStateKey` 에 `selection` / `pastePreview` 도 넣지 마라 (2026-09-19).** 우클릭
  영역 드래그와 Ctrl+V 고스트는 pointermove 마다 그 두 필드만 바꾼다. 키에 넣으면 칸이
  커질 때마다 맵 타일 전체를 다시 만들고, 좌측 독·로케이션 DOM 까지 따라 재구축된다.
  선택 사각형은 `syncSelectionOverlay` 전용 레이어, 붙여넣기 고스트는 hover 레이어에서
  클립보드가 같으면 자식 좌표만 옮긴다. `editorStateChangedOnlyCanvasOverlay` 가 그
  통지를 패널 재구축에서 걸러 낸다.

  줌·페인트·정지 프레임). 수치와 원인은 `reports/2026-09-16-editor-zoom-rebuild-perf.md`.
- **대형 맵 페인트 hot path (2026-09-19):** `paintTilesBulk`·`eraseTilesBulk`·`fillTile`은
  일반 `updateMap` 대신 `store.updateMapTiles`를 사용한다. 기존 경로는 포인터 샘플마다
  `structuredClone(currentMap)`으로 이벤트와 선택적 맵 메타데이터까지 복사했지만, 새 경로는
  타일 배열과 레거시 스택만 복제해 같은 불변성·undo/감사/자동저장 계약을 유지한다.
  맵 셀 변경의 숨은 `project-export-json` 직렬화는 **읽을 때만** 한다(2026-09-26). `editor.ts`
  `projectExportNodeElement` 가 그 `<pre>` 의 `textContent` 를 게터로 바꿔 `ProjectExportMirror`(버전 토큰
  캐시)를 부른다. 예전에는 획을 뗄 때마다 전체를 미리 썼고, 타일셋이 큰 프로젝트(JSON 81~114MB)에서 809ms 긴
  작업이었다. e2e·스크립트는 `textContent` 로만 읽으므로 계약은 같다 — `innerText`·`toHaveText` 는 게터를 안
  거치므로 미러를 그렇게 읽지 마라. 획이 끝난 뒤 도구줄 배지·되돌리기 갱신은
  `TileToolbarModel.refreshChrome`(표준 팔레트: `syncMountedPaletteToolPick`)으로 도구줄만 간다.
- **우클릭 영역 드래그 (2026-09-19):** 드래그 중에는 선택 사각형·크기 배지만 갱신하고,
  `selection-action-chips` DOM은 pointerup의 최종 영역에서 한 번만 만든다. 이전에는
  pointermove마다 버튼을 만들고 `getBoundingClientRect`로 레이아웃을 강제했다.
- **우클릭 놓기 → 바는 `finishRightRegionGesture` 가 직접 그린다 (2026-09-25).** 드래그 중에 이미
  같은 사각형이 선택돼 있으므로 놓을 때의 `selectTileRegion` 은 무변경으로 통지를 건너뛴다.
  그래서 바가 다음 우연한 redraw(포인터 이동·팬)까지 안 뜨던 것이 "툴바가 느리게 뜬다"의 원인이었다.
  지금은 놓는 즉시 `renderBuildPaletteOverlay()` 를 부른다(실측: pointerup → DOM 삽입 38–63ms,
  나머지는 헤드리스 소프트웨어 렌더 프레임). 입력창 자동 포커스는 `focusSelectionPromptOnRender`
  1회 플래그로 우클릭 제스처에서만 — 다른 경로의 redraw 가 채팅 입력 포커스를 뺏지 않는다.
- **선택 액션 바 = 컴포저 (2026-09-25).** 한 줄 AI 입력(`selection-chip-prompt`, 6줄까지 자람)이
  주인공이고, 다듬기·복사·붙여넣기·지우기·걷기 전투·구조물 저장·해제는 같은 상자 안 30px 아이콘이다.
  Enter 실행(한글 조합 중 Enter 는 무시), Shift+Enter 줄바꿈, 입력이 있으면 `initialInstruction`+`autoRun`,
  비어 있으면 전체 AI 작업 창. 입력창이 비어 있는 동안 Ctrl+C·Ctrl+V·Del 은 캔버스 동작으로 넘기고,
  캔버스에 포커스가 있을 때도 Delete 는 지금 맵의 선택 영역을 지운다(붙여넣기 미리보기 중에는 지우지 않는다.
  이벤트 레이어에서 이벤트가 선택된 경우는 그 이벤트를 지운다).
  Esc 는 글을 지우거나(있으면) 선택을 해제한다. 아이콘 이름은 `delayedTooltipRollout` 에 등록돼 있다.
  `selection-chip-ai` 는 DOM 상 첫 버튼(Tab 순서·e2e 계약)이고 화면에서는 CSS `order` 로 맨 끝이다.
- **lazy 창은 들어온 칸만 더하지 말고 나간 칸을 지운다 (2026-09-22).** `renderVisibleEditSceneTiles` 가
  추가만 하면 팬할수록 컨테이너가 맵 전체로 다시 자란다. 화면 밖 페인트도 객체를 만들지 않는다.
  맵 배열이 정본이고, 그 칸이 창에 들어올 때 만든다.
  타일은 16×16 청크의 자식이다. 창 밖으로 나간 객체는 그 청크에서 `remove` 한다.
  `tileLayer.remove` 는 직계 자식만 지우므로 스프라이트는 남고 인덱스만 사라져 다시 들어오면 겹친다.
- **유휴 렌더 생략 (2026-09-25).** 편집기 게임은 `installEditRenderGate`(`src/editor/editRenderGate.ts`,
  `startEditGame` 이 설치)가 `Game.step` 을 감싸 **렌더 단계만** 건너뛴다 — update·트윈·애니메이션 시계·입력 폴링은
  매 프레임 돈다. 렌더 조건: 최근 500ms 안의 활동(`markEditRenderActive`: 캔버스 포인터·키·창 리사이즈·store/editorState
  구독·`EditScene.update` 가 본 카메라 변화) 또는 한 프레임 요청(`requestEditRenderFrame`: 씬의 ADDED/REMOVED_FROM_SCENE,
  진행 중 트윈, 보이는 물 칸의 애니메이션 프레임) 또는 1초 하트비트. **새 캔버스 변화가 사용자 입력 없이 객체의 속성만
  바꾼다면**(객체 생성·파괴 없이 setTint/setPosition 등) 그 경로에서 `requestEditRenderFrame(scene.game)` 을 불러라 —
  안 부르면 최대 1초 늦게 보인다. `loop.sleep()` 으로 바꾸지 마라: 트윈·물 애니메이션·키보드 큐가 같이 멈추고
  테스트 플레이 잠재우기(`editorGameSuspension`)와 같은 스위치를 두고 다툰다. 관측: `editRenderGateStats(game)`.
  테스트 플레이 잠재우기(`editorGameSuspension`)와 같은 스위치를 두고 다투다. 관측: `editRenderGateStats(game)`.
  **입력 깨우기는 캠버스 기원만 (2026-09-26).** 눌린 포인터는 캠버스에서 `pointerdown` 한 획일 때만 깨운다(획이
  캠버스 밖으로 나가도 유지). 사이드바 클릭·스크롤바 드래그와 `INPUT`/`TEXTAREA`/`SELECT`/contenteditable 안의 키는
  깨우지 않는다 — 예전에는 사이드바 클릭마다 맵 전체를 500ms 매 프레임 다시 그렸다. 그 클릭이 상태를 바꾸면
  EditScene 의 store/editorState 구독이 깨운다. 검증: `test/editRenderGate.test.ts` 「window input wake」.
  **평범한 pointermove 는 500ms 창이 아니라 2프레임 예산만 예약한다 (2026-09-30).** `pendingFrames = 2`(입력 반영 1 +
  여유 1). 누르기·떼기·휠·키만 창을 연다. 칠하기가 바꾼 타일은 store 구독의 `requestEditRenderFrame` 이 따로 그린다.
  드래그 41번 이동에서 렌더 126 -> 48회. **느린 GL 적응 스로틀:** 렌더 직후 프레임 간격의 이동평균이 30ms 를 넘으면
  (소프트웨어 GL) 렌더 사이 최소 100ms 를 둔다. 보류된 렌더는 플래그·예산이 남아 나중에 반드시 그린다. 실 GPU 는 문턱 아래라 무영향.
  **느린 GL 에서는 루프 구동을 rAF 에서 setTimeout 으로 바꾼다 (2026-09-30).** rAF 콜백이 하나라도 상시 돌면 Chromium 이 마우스
  이동 디스패치를 프레임에 맞춰 늦춰 이동당 지연 중앙값이 ~22ms 밑으로 안 내려간다(Phaser 루프를 재우면 ~11ms, 빈 rAF 루프만 돌려도
  ~21ms). 이동평균 > 30ms 면 `game.loop.raf` 를 `stop()`+`start(cb, true, delay)` 로 타이머 구동으로, < 20ms 면 rAF 로 되돌린다
  (`EDIT_RENDER_TIMER_RESUME_FRAME_MS`). **콜백 안에서 바로 바꾸면 루프가 둘이 되므로 `queueMicrotask` 로 미룬다**
  (`RequestAnimationFrame.step` 은 콜백 뒤에 rAF 를 재예약하고 `stepTimeout` 은 앞에 예약한다). 실 GPU(프레임 간격 ~16.7ms)에서는
  이동평균이 문턱 아래라 스로틀도 타이머 구동도 켜지지 않는다. 누르기·떼기·취소는 `flushNext` 로 다음 렌더 1회의 스로틀을 건너뛰어
  드래그 마지막 칸이 100ms 늦지 않는다. 실측(소프트웨어 GL, 40회 이동): 이동 지연 합 1326~1580 -> 775~920ms, 중앙값 29~37 -> 11~13ms.
  캔버스 픽셀·장면 객체·편집 감사 로그 해시가 수정 전과 동일함을 확인했다(픽셀 해시는 물 애니메이션 때문에 실행마다 다를 수 있어
  장면 객체·감사 로그 해시가 판정 기준). **주의:** 이 동작 변경에 맞춰
  `test/editRenderGate.test.ts` 의 pointermove 케이스(194~218행 부근)는 갱신이 필요할 수 있다(이번 작업에서 미실행).
  **소프트웨어 GL 에서 프레임 비용의 정체:** `scene.render` JS 는 프레임당 약 3ms 뿐이다. 나머지는 GPU 프로세스 flush 와
  Commit 의 동기 `ReadPixels`(픽셀 면적 x 제출 프레임 수)로 렌더 1회당 약 30ms — 그래서 「렌더 횟수」가 곧 비용이다.
- **pointermove 마다 `:has()` 전체 무효화를 만들지 마라 (2026-09-30).** 텍스트 노드가 아니라 `span.textContent =` 는
  childList 변경이라 `:has()` 앵커를 무효화해 문서 전체(약 5,500 노드) 스타일 재계산(약 32ms)을 일으킨다.
  `EditScene.setTileToolStatus` 는 노드를 캐시하고 `Text.data`(characterData)로 갱신한다. 같은 이유로 칠하기 경로의
  `store.updateMapTiles` 는 이미 pending 인 자동저장 상태를 다시 방송하지 않는다(`scheduleAutoSave(false)`) —
  방송마다 상단 상태 글자·DB 하단 상태 구독자가 텍스트를 다시 쓴다.
- **지연 창 문턱 2_048칸 (2026-09-25).** `LAZY_EDIT_MAP_CELL_THRESHOLD` 가 8_192 였을 때는 90×90 까지 모든 칸을
  만들었다. 창이 맵 전체를 덮으면(축소·카메라 없는 테스트) lazy 경로도 전부 그리므로 작은 맵 결과는 같다.
- **격자는 카메라 근처 청크만 긋는다 (2026-09-25).** `repaintEditGrid(…, bounds)` + `editGridTileWindow` 가 카메라 창을
  청크 경계로 넓힌 범위만 긋고, `EditScene.update` 의 `syncGridWindow` 가 창이 청크를 넘을 때 다시 긋는다.
- **리사이즈는 전체 redraw 가 아니다 (2026-09-25).** `handleResize` 는 내비 기하 + `afterCameraMoved` 만 한다.
  새로 보이는 칸·격자는 다음 `update()` 가 창 변화를 보고 채운다. 아직 그린 적 없는 맵일 때만 redraw 한다.
- AI 패널의 class/style/높이 변화로 `overlayGeometryReadAtMs` 를 0으로 돌리지 마라.
  스트리밍이 매 프레임 `getBoundingClientRect` 를 호출해 편집 입력이 멈춘다.
  캔버스 크기만 즉시 무효화하고, 조수 카드 가림은 250ms TTL 로 다시 잰다.
- **타일 레이어 컨테이너 분리 (2026-09-22):** 페인트 증분 렌더의 전체 `sort("depth")` 는
  제거됐다. `EditSceneRenderContext` 는 이제 `tileLayer`(하위)와 `upperTileLayer`(상위)
  두 컨테이너를 받는다 — 부모 list 순서가 곧 lower→upper 드로 순서라 컨테이너 간 정렬이
  필요 없고, 셀 내부 순서는 remove + add(끝 삽입)가 지켜준다. `EditScene` 은
  `upperTileLayer` 를 `tileLayer` 바로 뒤에 add 하고(둘 다 기본 depth 0, 등록 순서 = 드로
  순서), hover(8)·selection(8.5)·overlay(9)·grid(10) 이 그 위에 온다. **단일 타일
  컨테이너로 되돌리지 마라** — 되돌리는 순간 증분 렌더가 다시 전체 StableSort(O(N log N),
  페인트 샘플마다)를 요구한다. 테스트 컨텍스트에 `upperTileLayer` 를 채우지 않으면
  `renderEditScene*` 계열이 전부 실패한다(test/editSceneRender.test.ts 참고).
- `src/project/io/references.ts` 의 참조 검증은 **이슈 수집 계약**이다 — 검증기가 던진
  예외도 `check()` 가 이슈 문자열로 남긴다. 새 검증기를 추가할 때도 이 계약을 깨지 마라
  (비정규 프로젝트에서 예외가 새면 에디터 부팅이 통째로 죽는다. 실측 2026-09-16).

### 커스텀 칩 팔레트의 빈틈 없는 표시 (2026-09-21)

왼쪽 커스텀 팔레트는 원본 행·열을 보존하면서 `gap/padding/border/radius = 0`으로
붙여 그린다. 16px 칩 30열은 480px이며, 이전의 2px 간격·3px 패딩을 합친 544px가 아니다.
선택·hover·키보드 focus는 안쪽 윤곽선으로 표시한다. 칸 좌표/크기를 바꾸는 border나
둥근 모서리를 다시 넣으면 나뭇잎·나무의 연결부가 잘린다. 최소 폭과 컨테이너 폭 계산에도
별도 여백을 더하지 않는다. 표준 6열 팔레트는 기존 표시를 사용한다.
소유: `styles/map/left-sidebar.modern.part-6.css`, `styles/map/from-shell-editor-ui-modes.css`.
실제 브라우저의 선택·방향키·사각 드래그와 전후 캡처: `scripts/qa/capture-custom-palette-density.mjs`.
커스텀 팔레트는 `tilesPerRow` 열을 유지하며, 표준 팔레트의 6열 리플로우를 적용하지 않는다.
초보 레일은 동일 칩셋·이미지·검색 조건에서 팔레트 DOM을 재사용한다. 선택 시 2,000개 이상의
셀을 다시 만들면 지연 생성 중인 뒷부분이 사라지거나 키보드/드래그 상태가 끊긴다.
표준 팔레트도 같다. `selectedTile` 만 바뀐 에디터 통지는 `syncMountedPaletteSelection` 이
활성 칸과 선택 칩만 옮긴다. **도구·붓 모양·붓 크기만 바뀐 통지**(`editorStateChangedOnlyToolPick`)는
`syncMountedPaletteToolPick` 이 도구줄·붓 옵션 줄만 갈고 시트·필터 줄은 건드리지 않는다(2026-09-26 실측: 전체
재생성은 클릭당 약 120ms, 그중 60% 가 붙이기 직후 focus 복원과 옛 트리 떼기). 도구줄 단추·모양 선택은
`editorState` 만 바꾸고 스스로 `rerender()` 하지 않는다 — 부르면 클릭 한 번에 팔레트가 두 번 지어진다.
타일 검색은 입력이 120ms 멈춘 뒤 한 번 다시 그린다. 도장만 바뀌면 시트 노드는 `retainKey`가
같을 때 그대로 두고 크롬만 다시 그린다. **키 구성 (2026-09-30):** 커스텀 아틀라스는 `[타일셋 id·칸 수·열 수]` 뿐이라
레이어·분류·검색·타일셋 그림이 바뀌어도 시트를 유지하고 `setCustomPaletteFilter`(is-filtered-out 토글, 늦게 붙는 배치는
같은 `view` 를 읽는다)로 제자리 동기화한다. 기본(RM2K 격자) 팔레트는 안 맞는 칸을 그리지 않으므로 `[…레이어·분류·검색]` 이
키에 남고, 필터가 켜져 있으면 유지하지 않는다(`canRetainPalette`). 타일셋 그림(그래프트 굽기 후 dataURL/blob)은 키에서 빠졌다 —
`.chipset-grid` 의 `--custom-palette-image` 변수 하나를 `applyPaletteSheetImage` 가 바꿔 그림만 교체한다(칸은 변수를 참조).
보조 창이 열려 선택 동기화가 실패하면 시트를 다시 그린다. `mapTileDraw.loadTilesetImage` 는 색 키 변형이 URL 당 디코드 1회를 공유한다
(`loadDecodedImage`). 실측(town 1140칸): 타일셋 교체 동기 71ms(전 246), 분류 전환 뒤 셀 1140 유지·시트 노드 유지,
content-visibility 를 셀에 걸면 필터·분류가 오히려 느려져(분류 150→216ms) 채택하지 않았다. 초보 레일의 되돌리기 기록은 단추만 갱신한다.
**스크롤 복원은 읽지 않고 쓴다 (2026-09-27).** `applyPaletteScroll` 은 0 이 아닌 축만 쓴다 — 막 붙인 시트의
`scrollLeft/Top` 을 읽으면 레이아웃이 강제된다(레이어 전환 재생성 89ms 중 46ms). 결과: 89 → 67ms/전환, 스크롤 300·0 보존.
**좌패널 최소 크기:** 글자 11px, 누르는 것 24px(`--space-5`). 되돌리기·다시실행 펼쳐보기 폭도 24px 이다
(`test/tileToolbarHistoryMenus.test.ts` 캐스케이드 승자가 이 값을 잡는다).
**도크 갱신은 입력이 같으면 팔레트를 다시 짓지 않는다 (2026-09-27).** 도크(`panelRegistry`)는
`renderTilePalette` 가 아니라 `refreshTilePalette` 를 부른다. 마지막으로 그린 입력(모드·맵 id·맵 이름·타일셋
객체·그림 주소·레이어·붓 필드·필터)과 같고 그 셸이 붙어 있으면 건너뛴다. 셀 없는 맵 변경(이벤트 편집)·assets·
project·database 통지·이벤트 선택은 더 이상 팔레트를 재생성하지 않는다(실측 전: 각 1회 → 후: 0회).
타일셋은 안 바뀌면 같은 객체라서(`cloneProjectForMutation`) 객체 비교로 충분하다 — 타일셋을 제자리에서
고치면 이 비교가 놓친다. 이벤트 레이어·초보 레일·보조 창이 열린 상태는 늘 그린다. 팔레트 안 컨트롤은 계속
`renderTilePalette` 를 직접 부른다. 타일 이식 베이크가 끝나면(`TILE_GRAFT_IMAGE_BAKED_EVENT`) 그림 주소가 바뀌어
한 번 다시 그린다 — 예전에는 무관한 재생성이 우연히 이 일을 했다.
제자리 동기화(`syncMountedPalette*`)가 성공하면 입력 기록도 갱신한다 — 안 하면 타일·도구·붓을 바꾼 직후
무관한 통지 하나가 전체 재생성을 1회 부른다.
**살아 있는 판은 DOM 에서 떼지 않는다 (실측 2026-09-30, 1140칸).** 맵을 바꾸거나 층·분류를 바꿀 때 판(`retainKey` 일치)을
떼었다 다시 붙이면 `.chipset-tile` 1140개의 스타일·레이아웃이 버려진다. `renderTilePalette` 는 마운트된 판 둘레(`swapPaneAroundSheet`)만
바꾸고 판은 그 자리에 둔다. 이 페이지에서 **자식 목록을 바꾸는 연산**(insert/remove/replaceWith/append/`textContent=`)은 한 번에
~45~50ms 의 전체 트리 스타일 재계산(BODY 「Invalidation set invalidates subtree」)을 부른다 — 속성·클래스·`Text.data` 변경은 ~0.3ms 다.
그래서 동기화 경로는 자식 목록을 건드리지 않는다: 선택 타일 칩은 `updateSelectedTileStatus`(구조 키 `statusKey` 가 같으면 썸네일 style·
`title`·라벨 `Text.data` 만 바꿈, 다르면 통째 교체), 붓 컨트롤은 `patchBrushControlsInPlace`(`data-layer` 외 `outerHTML` 이 같을 때만 속성 이동).
칩 클릭 핸들러는 캡처 대신 `dataset.selectedTile` 을 읽는다(칩이 재사용되므로). 남은 비용은 팔레트 밖이다 — `panels/menu.ts` `renderTopbar`,
`panels/editor.ts` `refreshAuthoringJourney`/`paintPersistenceBanner` 의 `clearChildren`, `aiChatPanel` 의 `syncCommandBarClearance`·
`aiChatResizeChrome.effectiveWidth` 강제 레이아웃. 증거: `verify-shots/editor-lag-fix/E/profile-round2.md`.
DOM 미리보기는 이식 PNG의 공유 Blob URL을 쓰고 증거·내보내기는 data URL을 유지한다.
같은 맵에서 도구·선택만 바뀌면 프로젝트 전체 참조 감사와 JSON 내보내기를 다시 하지 않는다.

## Exterior door backing

AI house and village authoring places lower-layer tile 359 at `(x, y-1)` and
`(x, y)` before creating the exterior door event at `(x, y)`. The shared
`stampHouseDoorBackground` clears upper tiles and tile stacks in those two cells;
neighboring walls and the approach/return cell `(x, y+1)` remain separate.
Village door restoration must retain the captured 359/359 pair. Interior exits
and explicitly event-free decorative tile doors keep their existing behavior.


## Tile brush reliability (2026-09-06)

- `TilePaintEngine.brushStrokePoints` is shared with hover rendering and produces
  exactly N by N cells. Even sizes retain the negative-side anchor: 2 uses
  offsets -1..0 and 4 uses -2..1. Erase and upper-layer empty brushes show the
  same clipped footprint without a tile preview.
- Freehand paint and erase interpolate between pointer samples. Fill, collision,
  event and stamp gestures remain discrete; one undo restores a whole stroke.
- Multi-cell source stamps set `preservePattern` to bypass terrain shaping and
  tree-pair repair, and disable hard cluster expansion. `autoConnect: false`
  alone is insufficient: ordinary autotile brushes still shape in Manual.
  Single-cell stamps keep ordinary terrain/tree brush behavior.
- `mapEditHistory.recordMapEditIfChanged` retains the immutable before-map and
  records history only after an actual synchronous change. Brush strokes use it
  until their first mutation, then bypass comparison. No-op paint/fill/erase,
  rejected stamps and no-op rectangle/ellipse edits preserve redo.
- History labels (2026-10-21): `recordMapEditIfChanged` takes `options.label`.
  `TilePaintEngine` passes 칠하기·지우기·채우기·도장 찍기·통행 표시, and `endStroke`
  calls `appendCellCountToLatestMapEdit(mapId, marker)` so the undo menu shows
  「칠하기 · 12칸」 instead of 「편집」. The marker (taken at stroke start) keeps a
  no-op stroke from relabelling an older entry. Rectangle/ellipse drags and
  `mapClipboard` paste/clear label themselves the same way.
- Toolbar picking and short right-click share the visible-tile policy on lower,
  and current-layer policy on upper, including EMPTY. Explicit `pickTileAt`
  remains layer-specific. Sampling and structure-kit selection reset shape to
  pen; B/1 clears an active stamp like the normal Paint button.
- **Cluster assistance is a second, independent toggle (2026-09-10, OPRN-OUT-017).**
  `autoConnectMode` owns terrain autotile shaping; `clusterAssistMode` (default **on**) owns
  hard-cluster companion placement. Do not route a new "manual" label through `autoConnect`
  alone — that is exactly what made trunks 290-292 look unpaintable. Freehand paint uses
  `freehandPaintOptions`; rejection flows to `clusterAssistRecovery.ts`, which offers a
  one-undo `exactPlacement` write. `exactPlacement` still refuses protected cells and foreign
  upper objects and skips tree-pair repair. Stamps, AI tools and structure kits are untouched.
  Cluster expansion accepts the alternatives (`bAlt`/`aAlt`) the validator accepts: it never
  overwrites or rejects a companion cell that already holds a legal alternative, so dry-tree
  stacks and tables longer than their closed form are paintable by hand.
  Details, the protected-cell cache trap and the `bAlt` parity verdict:
  `openwiki/editor-validation.md`.
- Regression seams: `test/tileBrushState.test.ts`, `test/structureKitBrushConditions.test.ts`,
  
  Real browser proof is `scripts/qa/sidebar-brush.mjs`; its fixture is local-only
  and requires disabled remote persistence.

## Combo Brush (2026-09-10, OPRN-OUT-022)

**붓이 «몇 칸을 덮는가» 를 둘이 아니라 하나로 대답하게 한 라운드다.** 물음이 둘로 갈리면
미리보기와 결과가 어긋난다 — 예전에는 호버와 페인트가 각자 `x < map.width` 를 세었다.

### 용어 (코드와 UI 가 같은 말을 쓴다)

| 말 | 뜻 | 어디서 정해지나 |
|---|---|---|
| **Combo Brush (조합 붓)** | 서로 **다른** 칸 2개 이상이 모인 합성 붓. 원본 배열이 정보다. | `isComboBrush(stamp)` = `cells.length > 1` |
| **브러시 크기** | 같은 타일 하나를 N×N 으로 되풀이하는 것. 배열 정보가 없다. | `EDITOR_BRUSH_SIZES`, `brushStrokePoints` |
| **발자국(footprint)** | 원점에 대고 풀어난 칸 목록. 맵 밖 칸도 `inBounds:false` 로 남는다. | `comboBrushPlacement` |

이 둘을 UI 에서 반드시 다르게 보여야 한다. 그 문구의 **유일한 집은 `comboBrushBadge`** 이고,
사이드바 상태칩은 `data-brush-kind` 로 `combo` / `stamp` / `repeat` 를 노출한다. 문구를 두 번째
장소에서 지어내지 마라.

### 소유 경계

- `src/editor/comboBrush.ts` — 순수 모델(store·DOM 없음). 발자국 해석, 경계 판정, 레이어 요약, 배지 문구.
  호버 미리보기(`editSceneHoverPreview`)와 페인트(`TilePaintEngine.applyPaletteStamp`)가 **둘 다** 이걸 태야 한다.
  새 경계 계산을 또 쓰지 마라.
- `src/editor/comboBrushCatalog.ts` — **큐레이션 조합 메타데이터의 정보이자 유일한 집.**
  목록을 다른 파일에 복사하지 말고, 사용하는 쪽은 `curatedComboBrushesForTileset` 를 불러 끔어다 쓴다.
- `src/editor/panels/comboBrushShelf.ts` — 지형 도구 표면의 「조합」 선반. 목록을 **만들지 않고** 그릴 뿐이다.
- `src/editor/panels/tilePaletteCustomGesture.ts` — 팔레트 사각 드래그 제스처 하나. 두 팔레트의 차이는
  «좌표를 무엇으로 읽는가» 뿐이라 `PaletteStampFactory` 하나로 갈라 넣는다:
  커스텀 아틀라스 = 원본 시트 좌표, 기본 팔레트 = **화면 표시 순서**(6열 리플로우, 오토타일 대표 칸 앞).

### 근거 규칙 — 번호 인접으로 추론하지 않는다

타일 번호가 이어져 있다는 사실은 «나무 한 그루» 나 «집 한 채» 의 근거가 아니다 — 칩셋 열이 행을 넘어가면
이웃 번호는 전혀 다른 그림이다. 모든 셀은 `CHIPSET_TILE_GROUPS` 의 실측 멤버십을 `sourceGroups` 로
**인용해서** 짜고, 그 인용을 가 기계적으로 검사한다:

1. 모든 셀 타일이 그 조합이 인용한 가방 안에 있는가.
2. 선언한 레이어가 `defaultPaintLayerForTile` 의 실제 판정과 같은가.
   (실제 사고: 성 지붕 면을 upper 로 적었다가 이 검사에 걸려 lower 로 바로잡았다.)
3. `dx`/`dy` 가 선언한 `width`×`height` 를 구멍 없이 정확히 채우는가.

### 검토 책임

새 조합은 **타일 콘텐츠 검토 담당(감독)의 승인**을 받고 들어온다. 코드 안의 같은 말은
`COMBO_BRUSH_REVIEW_OWNER` 이고, 그 상수는 이 문서를 가리킨다. 제출할 때 같이 낸다:

- 무엇이 **완결**되는가 (조각을 따로 찍으면 무엇이 망가지는가) — `note` 에 한 줄.
- 셀 타일의 출시(`sourceGroups`)와 그 근거가 된 실측/사용자 확정 기록.
- 계약 테스트 통과 결과. «AI 가 제안했다» 는 근거가 아니다.

목록은 기본 칩셋(combined_town) 전용이다. 다른 칩셋에서는 타일 번호의 뜻이 달라 그대로 쓰면
엉뚱한 그림이 찍히므로 `curatedComboBrushesForTileset` 가 빈 목록을 돌려준다.

### 경계와 진단

- 발자국이 **통째로** 맵 밖 → 거부. 한 칸도 쓰지 않으므로 패턴이 반쪽만 남지 않는다.
- 일부만 잘림 → 허용 + 경고. 경계에 붙여 찍는 것은 정상 저작이고, 맵 안 칸은 전부 원본 배열대로 들어간다.
  호버 미리보기는 잘리는 칸을 **붉게** 표시한다 — 누르기 전에 보여야 한다.
- 구조 킷의 `kit.ai.placement` hard 조건은 여전히 `checkKitStampConditions` 가 본다. 두 검사는 서로를
  확장하지 않는다(OPRN-OUT-017 과 같은 경계).
- 한 번 배치 = 되돌리기 한 단위. `paintTilesBulk` 한 번 + `recordMapEditIfChanged` 규약 그대로다.
- 붓은 해제하거나 다른 붓을 고를 때까지 **살아 있다** — 반복 배치의 전제다.

### 회귀 이음줌

`test/comboBrushPlacement.test.ts`(실제 페인트 경로 —
배열 보존·레이어 라우팅·경계·되돌리기·진단·호환), `test/comboBrushPaletteUi.test.ts`(제스처·선반·배지).
실브라우저 증거는 `scripts/qa/combo-brush.mjs` → `verify-shots/oprn-022/`. 그 픽스처는 지역 전용이고
원격 지속성이 꺼져 있어야 한다(sidebar-brush QA 와 같은 규약).

**2026-09-07 project wiki:** read [project-wiki.md](project-wiki.md) before changing
world-document AI integration. The former blanket exclusion is superseded by
awaited editor-owned wiki checkpoints, sourced relevant retrieval and combat
authoring. Generic world CRUD and blanket lint/digests remain excluded.

## Pre-edit routing

### 명명 로케이션 레이어 (2026-09-10)

맵에 **이름 붙은 구역**을 그리는 층이다. 캔버스 툴바의 `map-location-layer-toggle` 「로케이션」이
켜고 끄며, 꺼져 있으면 오버레이가 `pointer-events: none` 이라 타일 편집을 한 픽셀도 막지 않는다.

- 소유 파일: 순수 규칙 `src/project/mapNamedLocations.ts`, 드나듦(enter/leave) 판정
  `src/project/locationTransitions.ts`, 참조·복구 `src/project/mapLocationReferences.ts`,
  편집기 상태·store 편집 `src/editor/mapLocationLayerState.ts`, DOM 오버레이·인스펙터
  `src/editor/mapLocationLayer.ts`, 라벨 문장 `src/editor/mapLocationLabels.ts`,
  **쓰는 지점의 빈 상태 행동** `src/editor/locationDrawCta.ts`,
  조수 툴 `src/editor/tools/mapLocationTools.ts`, 스타일 `src/styles/map/map-location-layer.css`.
  켜진 동안의 도구 양보는 `src/editor/locationDrawMode.ts`.

- **켜진 동안은 구역 그리기 도구다 (2026-09-11, 같은 날 보강).** 브러시 `is-active` 를 끄고
  토글은 「구역 그리기」로 바뀐다. **도구 전이는 감시자 하나가 잡는다** —
  `installLocationDrawModeGuard()` 가 켠 순간의 도구를 기억하고, 다른 도구로 넘어가면 끈다.
  팔레트 칸·사이드바 레이어·구조 킷·건축 팔레트가 각자 끄지 않는다: 그렇게 한 줄씩 붙이던
  1차 구현은 팔레트와 `leftLayerSwitcher` 를 빠뜨려 「타일을 골랐는데 클릭이 구역을 만드는」
  상태를 남겼다. `editorState.set({ tool })` 를 직접 쓰는 진입점이 열 곳 남짓이라 목록으로는
  다음 진입점이 조용히 빠진다. **팬은 기준선을 바꾸지 않는다** — 지도를 보려고 밀었다가
  돌아온 사람에게서 그리기를 빼앗으면 안 된다. 도구 state 는 그대로 두므로 끄면 직전 브러시가
  바로 돌아온다.
- **같은 칸 클릭은 구역을 만들지 않는다**(`isLocationDrawClick`). 1칸짜리(문·단상)는
  **Shift+클릭**이 명시 통로다 — 없으면 8×6으로 그린 뒤 인스펙터 숫자를 1로 줄여야 했다.
- 0개일 때 맵 위 `map-location-empty-ghost` 「여기를 드래그」가 다음 행동을 그린다.
  **고스트도 카메라 계약을 따른다** — `repositionMapLocationLayer()` 가 상자·설계 고스트와
  함께 이것도 옮긴다. 빠뜨리면 팬 한 번에 점선 상자가 맵 밖으로 나간다(같은 날 실측).
- 인스펙터 참조 0건은 쓰는 법을 말하고, N건은 사이트 버튼으로 이벤트 편집기·맵 설정 인카운터·
  자료집(공통 이벤트·부대)을 연다. **참조 수와 목록은 현재 맵만 센다** — 로케이션 ID 는 맵마다
  다시 쓰이므로(`loc1`) 프로젝트 전량을 세면 「참조 3건」 옆에 버튼 하나만 서는 거짓말이 된다.
  같은 이유로 `repairMapLocationReferences(project, id, plan, mapId)` 의 네 번째 인자가
  편집기 복구 경로에 필수다 — 없으면 다른 맵의 **다른 장소**를 함께 고친다.
- **도구 켜짐은 localStorage 에 남는다.** 새로고침·다음 방문에 그대로 켜진 채 열리므로
  감시자는 설치 시점의 도구를 기준선으로 잡고 시작한다(첫 상태 변화에 곧바로 꺼지지 않는다).
- **그리는 동안 패널을 다시 짓지 마라.** `subscribeLocationLayer` 는 선택·드래그 미리보기까지
  받으므로, 그 안에서 `scheduleFullPanelRefresh()` 를 부르면 pointermove 마다 좌측 팔레트·맵
  트리가 재조립된다. `editor.ts` 는 마지막으로 반영한 `enabled` 와 다를 때만 툴바·패널을 다시
  짓는다(2026-09-11 실측).
- **`layoutPlan.regions` 를 사람이 편집하는 층으로 쓰지 마라.** `setMapLayoutPlan` 이 통째로
  갈아치우므로 사람 편집이 재시공에서 사라진다. 관계·승격 계약은
  `openwiki/runtime-project-schema.md` 의 「명명 로케이션 레이어」 절이 소유한다.
- **오버레이 기하는 카메라를 통해 변환한다.** 오버레이는 `.phaser-container` 전체를 덮고 그 안의
  캔버스는 스크롤·중앙정렬·`worldView` 만큼 어긋나 있다. `x * TILE * zoom` 만 쓰면 상자가 맵과
  어긋난다(실측: 드래그 미리보기가 커서에서 500px 떨어졌다). `regionClientRect` 등록소의
  `resolveRegionClientRect`(타일→화면)와 `resolveClientPointTile`(화면→타일)를 쓰고, 둘 다
  `EditScene.create` 가 꽂는다. 등록 전(부팅 중)에는 null 이므로 제스처를 시작하지 않는다 —
  브라우저 QA 는 `__oprnEditWorldToClient` 를 기다린 뒤 시작해야 한다.
- **캔버스·카메라 제스처는 오버레이가 아니라 캔버스의 것이다 (2026-09-11).** 오버레이는 포인터의
  **표적**이라 그 아래 캔버스는 `pointerdown` 을 아예 받지 못한다. 그래서 켜 둔 동안 「화면 밀기」
  도구·스페이스 팬·가운데 버튼·우클릭 영역 제스처(AI 영역 채우기)·선택 도구 맵 밖 드래그·붙여넣기
  미리보기 클릭이 동작하지 않고 오버레이의 «빈 곳 그리기» 로 흘러들어 구역을 만들거나 옮겼다.
  순수 판정기 `src/editor/canvasPointerOwnership.ts` 의 `resolveCanvasGestureOwner` 와
  `src/editor/canvasPointerBridge.ts` 의 `claimCanvasPointer` 가 제스처 소유권을 중재한다.
  여기에는 두 가지 실측 트랩이 있다: (1) `pointerdown` 을 `preventDefault()` 하면 브라우저가
  그 포인터의 호환 마우스 이벤트(mousedown/mousemove/mouseup)를 통째로 삼켜 Phaser 가 드래그를
  잇지 못한다 — 그래서 `"region"` 제스처는 `preventDefault` 하지 않는다; (2) 영역 제스처 동안
  오버레이는 `.is-yielding`(`pointer-events: none`)으로 물러나 캔버스가 드래그 추종을 이어받고,
  `mouseup`(capture)·`pointercancel`·`blur` 및 동기 복원에 따른 mouseup 유실을 막기 위해
  한 매크로태스크 지연된 `pointerup` 에서 복원한다. 휠은 캔버스로 그대로 전달한다.
- **상자는 카메라를 따라간다 — 다시 그리지 않고 좌표만 다시 쓴다.** 손 팬·휠·스크롤바·프로그램
  팬이 모두 `EditScene.afterCameraMoved` 를 지나고, 거기서 `repositionMapLocationLayer()` 가
  상자·설계 고스트의 `left/top/width/height` 만 갱신한다. 인스펙터는 그대로 둔다 — 팬 중에 이름을
  입력하고 있을 수 있다. 이 호출이 없으면 상자는 화면에 남고 타일만 미끄러진다.
- **Escape/Delete 는 모달이 열려 있으면 물러난다**(`hasOpenModalLayer`). 이 층은 캔버스 위의 비모달
  표면이라 위쪽 창의 취소 키를 훔치면 안 된다. 오버레이는 `document.body` 가 아니라
  `.phaser-container` 자식이므로 `modalEscapeLayerGate` 대상이 아니다.
- 모든 편집은 `store.update(..., { scope:"map", mapId, label:"로케이션 …" })` + 저작 단위
  `recordProjectSnapshot` 을 지난다(editor-observability 라벨 계약).
- **구역에 드나들 때 이벤트를 돌리는 트리거**(`{ kind:"locationTransition" … }`, 2026-09-10)는
  이 층 위에 얹혀 있다. 저작 표면은 이벤트 편집기의 「시작 방식」이고 소유 파일은
  `src/editor/locationTriggerAuthoring.ts` 다 — 계약은 `openwiki/editor-event-authoring.md`
  의 「구역 드나듦 트리거」 절과 `openwiki/runtime-project-schema.md` 의 같은 이름 절.
  **삭제된 구역의 진단·복구는 조건과 같은 통로를 쓴다**(끊긴 참조 패널·`map-location-missing-ref`).
- 브라우저 QA: `npm run dev:worktree` 뒤
  `MAP_LOCATION_QA_URL=http://127.0.0.1:<포트> node scripts/qa/map-location-layer.mjs`
  → `verify-shots/oprn-020/SUMMARY.md`. 우클릭 영역 선택·붙여넣기 확정·선택 도구 맵 밖 팬·제스처 중 레이어 끄기 등 실측 엣지 단계를 포함한 16개 단계가 실 브라우저 이벤트 경로로 검증된다.
- **어포던스 계약(2026-09-11):** 구역 빈 상태의 그리기 유도는 `src/editor/locationDrawCta.ts` 한 모듈이 소유하며 조건 폼·트리거·인카운터가 이를 공유한다 — 새 표면이 생기면 문구를 중복 작성하지 말고 이 모듈을 불러라.

### 로케이션 역할과 겹침 클릭 (2026-09-12)

로케이션이 **맵 시스템의 저작 표면**이 된다. `safeZones`(추격자 안전지대)와 `farmableArea`
(경작지)는 런타임에서 오래 동작했지만 사람이 그릴 표면이 없었다 — 조수 툴과 코드가 좌표를
찍어 넣고 검사기는 개수만 보여 줬다. 이제 구역에 역할을 주면 그 사각형이 그 배열로 투영된다.

- 소유 파일: 순수 규칙 `src/project/locationRoles.ts`, 스키마 `GameMap.locationRoleProjection`,
  검증 `shapeEventFields.validateLocationRoleProjection`, 상태 `setLocationRole`,
  인스펙터 역할 선택기(`map-location-role-<role>`), 스타일 `map-location-layer.css`.
- **정본은 로케이션 한 방향이다.** `safeZones`/`farmableArea` 는 투영이고, 기록에 없는 항목은
  손 저작·조수 툴의 것이라 **절대 지우지 않는다**. 추격자 툴(`make_chase_scene`)과 경작 툴이
  이미 그 배열을 직접 쓰므로 그 툴들을 로케이션 생성으로 바꾸지 마라.
- **투영 기록은 맵에 둔다(`locationRoleProjection`).** 로케이션 쪽(`origin`)에 두면 구역을
  지웠을 때 표시도 함께 사라져 옛 사각형을 식별할 수 없고, `safeZones` 에 **유령이 남는다**
  (2026-09-12 브라우저 QA 가 실측으로 잡았다). 기록은 로케이션 ID → 마지막 투영 사각형이다.
- **재투영은 `editMap` 한 곳에서 부른다.** 구역 만들기·옮기기·크기·삭제·역할 토글이 모두
  그 함수를 지난다. 이동 경로에만 붙이면 삭제가 유령을 남기고, 삭제에만 붙이면 이동이 남는다.
  이동 뒤 재투영을 빠뜨려 QA 가 «옛 자리에 그대로» 를 잡은 것이 이 조항의 근거다.
- 역할은 **하나만** 갖는다(`tags` 의 전용 낱말). 둘을 겹치면 어느 배열의 정본인지 흐려진다.

#### 맵 테두리 드래그로 크기 늘리기 (2026-09-25)

`src/editor/mapEdgeGrow.ts`(순수 판정·적용) + `EditScene` 의 `syncMapEdgeHint`·`beginMapEdgeDrag`·`updateMapEdgeDrag`.

- **호버는 안내만 한다.** 맵 밖 56 화면픽셀 띠에 포인터가 있으면 그 변을 주황으로 칠하고 캔버스 커서를
  `ew-resize`/`ns-resize`/`nwse-resize`/`nesw-resize` 로 바꾼다. 크기는 바꾸지 않는다 — 첫 구현(28a3c0397)은
  머물기만 해도 170ms 마다 한 칸씩 키워 「가장자리에 호버하면 맵이 커진다」 신고가 나왔다.
- **크기는 띠에서 시작한 좌클릭 드래그만 바꾼다.** `pointerdown` 에서 우클릭 다음, `shouldPan` **앞**에 본다 —
  선택 도구는 맵 밖 좌클릭을 팬으로 가져가므로 순서가 바뀌면 띠를 잡아도 카메라만 움직인다. 띠는 맵 밖이라
  가로채도 칠할 칸을 잃지 않는다. 드래그 중 `pointerGestureState().dragging` 은 참이다(조수 초점 양보).
- 칸 수는 원래 테두리를 넘은 거리의 반올림이고, 잡은 축의 변만 늘린다. 되돌아 끌면 이 드래그에서 늘린 칸까지만
  줄인다(원래 크기 아래 금지). 왼쪽·위는 내용을 밀고 카메라를 같은 칸만큼 옮긴다.
- 드래그 한 번 = 되돌리기 한 단계. 히스토리 키에 드래그 일련번호를 넣는다 — 같은 키면 바로 앞 드래그와 묶인다.
- 상한(`MAX_TOOL_MAP_DIMENSION`)은 깎고 토스트는 드래그당 한 번, 잠긴 맵은 누를 때 `mapEditLockNotice` 토스트 후 누름을 삼킨다.
- **새로 생기는 칸은 이어지는 바탕만 채운다(검은 빈칸 금지, 2026-09-30 · 출입구는 2026-11-29).** `src/project/mapGroundFill.ts` 의
  `extendMapLower` 가 아래층만 채운다. 잔디·공허처럼 안쪽으로도 같은 바탕인 칸은 가장자리를 잇는다. `TILE.EMPTY`·호수 물·길이면
  그 지형이 맵 밖으로 번지지 않도록 **맵의 바탕 타일**(EMPTY·물·길을 뺀 아래층 최빈값, 없으면 `TILE.GRASS`)로 채운다.
  벽면·이미 구워 둔 천장 테두리, 그리고 변 전체가 아닌 짧은 바닥 틈(출입구, 최대 4칸)은 복제하지 않는다. 복제하면 출입구 바닥이
  맵 끝 공허까지 복도가 되고, 옆의 가로 몰딩이 한 줄마다 되풀이된다. 그 칸은 그 변의 바깥 바탕(실내는 공허)으로 채운다.
  위층·확장 레이어·그림자·이벤트·통행은 복사하지 않는다. 키울 때 출입 이벤트 좌표는 그대로다(줄일 때만 안쪽으로 붙인다).
  채운 뒤 `refitExtendedMapEdges` 가 새 칸과 맞닿은 손 도트 천장 테두리와, 천장 그룹이 아닌 오토타일을 이웃으로 다시 고른다.
  같은 함수를 세 경로가 쓴다: `resizeMap`(테두리 드래그·맵 속성 창), `applyMapShift`(왼쪽·위 늘리기), 조수 `resize_map`(`resizeMapTool`).
  새 크기 변경 경로를 만들면 `TILE.EMPTY` 로 채우지 말고 이 함수를 쓰고 `cropExtraLayers`/`remapExtraLayers` 도 함께 맞춘다.
- **맵 속성 창의 크기 적용은 되돌리기 한 단계다 (2026-11-21).** `resizeMap` 은 바꾸기 직전 맵을 남긴다. 축소로 잘린 타일·레이어와, 안쪽으로 옮겨진 이벤트의 원래 위치가 Ctrl+Z 한 번에 돌아온다. 시작 좌표가 잘리면 그 좌표는 맵이 아니라 프로젝트에 있으므로 프로젝트 스냅샷을 쓴다. 시작 좌표가 그대로인 축소는 맵 스냅샷만 남기는데, 그 스냅샷을 되돌리거나 다시 실행할 때 시작 맵의 좌표가 복원된 크기 밖이면 안쪽 끝으로 붙인다. 붙이기 전 좌표는 그 반대 기록의 프로젝트 스냅샷에 남는다. 테두리 드래그는 드래그 시작에 이미 한 단계를 남기므로 `recordHistory: false` 로 이 기록을 건너뛴다 — 여기서 다시 남기면 드래그 절반만 되돌아간다.

#### 로케이션과 이벤트가 같은 칸에서 만날 때 (클릭 소유권)

순수 판정기는 `src/editor/locationPointerPriority.ts` 하나다. 같은 판정을 오버레이의
`pointerdown` 과 캔버스의 더블클릭 경로가 함께 쓰므로 if 를 복사하지 마라.

- **한 번 클릭은 구역의 것이다.** 그 칸에 NPC 가 서 있어도 마찬가지다 — 면을 칠하려는 사람이
  이벤트 하나 때문에 막히면 그리기 도구 자체가 못 쓰게 된다.
- **Alt+클릭 또는 더블클릭은 그 칸의 이벤트를 연다.** 도구를 끄고 레이어를 옮기고 다시 찾는
  3단계를 한 번의 클릭으로 줄인다. 오버레이는 `openEventFromCanvas` 로 손을 떼고 캔버스에 넘긴다.
- **클릭 수는 시각 기반이다.** `pointerdown` 의 `detail` 은 이 저장소 실측(2026-08-11)에서
  **항상 0** 이다. `locationClickCount` 가 500ms 같은-타일 규칙을 쓰고, 그 상수는 `EditScene`
  의 `EVENT_LAYER_DOUBLE_CLICK_MS` 와 같은 값이어야 한다(같은 손놀림에 같은 답).
- 이벤트 판정은 캔버스가 한다(`eventIdAt` → `eventIdCoveringClientPoint`). 편집 중 초안
  (`editorWorkingEvents`) 을 아는 쪽이 씬이라, 오버레이가 store 를 직접 읽으면 «보이는데
  안 잡히는» 칸이 생긴다.
- 브라우저 QA: `LOCATION_ROLES_QA_URL=http://127.0.0.1:<포트> node scripts/qa/location-roles.mjs`
  → `verify-shots/loc-roles/`.

### 설계 영역 이관 도구 (LOC-ADOPT, 2026-09-10)

### 로케이션 앵커 — 좌표 대신 이름으로 가리키기 (2026-09-12)

인카운터(`conditions.locationId`)가 이미 하던 일을 필드 스폰과 퀘스트로 넓힌다. 소유 파일은
순수 해석기 `src/project/locationAnchors.ts` 하나이고, 소비자는 각자 그걸 부른다.

- **추가 필드다. 좌표를 지우지 마라.** `FieldSpawnDef.locationId`,
  `PickupSpec`/`DropSpec`/`BlockerSpec`/`reach`/`QuestGate` 의 `locationId` 는 전부 optional 이고
  `x`/`y`(스폰은 `area`)가 그대로 남는다. 이유 셋: 옛 저장본이 그대로 돌고(마이그레이션 없음),
  구역이 지워지면 lint 가 끊김을 올리는 동안 옛 좌표로 계속 동작하며, 로케이션이 하나도 없는
  맵에서는 좌표가 유일한 길이다.
- **둘 다 있으면 `locationId` 가 이긴다** — 인카운터와 같은 규칙이다.
- **앵커는 구역의 중심 칸이다**(`locationCenter`). 목적지·블로커·게이트가 좌표 한 점을 요구하기
  때문이다. 통행 조정(`resolveEventPlacement`)이 한 칸 옮길 수 있고 그건 경고로 보고된다 —
  QA 단언도 «정확한 중심» 이 아니라 «구역 안» 을 계약으로 잡는다.
- **해석기는 맵을 명시로 받는다.** 로케이션 ID 는 맵 안에서만 유일하고(`loc1`), 퀘스트 목적지는
  다른 맵의 구역을 가리킬 수 있다. 맵을 안 좁히면 다른 장소를 집는다(참조 수 집계에서 같은
  함정을 이미 실측했다 — `countLocationReferences` 의 `mapId` 인자).
- **필드 스폰은 `normalizeFieldSpawn(project, map, spawn)` 에서 푼다.** 런타임 진입이 두 곳
  (`createFieldSpawnRuntime`, `addFieldSpawnEntry`)이라 정규화 한 곳에서 풀어야 갈라지지 않는다.
  저작 툴은 `parseFieldSpawn` 에서 이름을 같은 맵 로케이션으로 해석하고, 못 찾으면 오류다 —
  오타를 조용히 좌표로 되돌리면 «구역을 옮겼는데 스폰이 안 따라오는» 상태를 디버깅하게 된다.
- **퀘스트는 `placeQuestEvent` 한 곳에서 푼다.** 대화 NPC·전투 블로커·도달 지점·수집물·드롭·
  게이트가 모두 그 함수를 지난다. 호출부마다 붙이면 다음 단계 종류가 조용히 빠진다.
- 툴 스키마는 `questToolSchemas.ts` 의 `position` 하나를 넓혀 reach·pickup·drop·blocker·gate·기버
  NPC 가 한꺼번에 앵커를 받는다.
- 회귀: `test/locationAnchors.test.ts`(9건). 브라우저 QA:
  `LOCATION_ANCHOR_QA_URL=http://127.0.0.1:<포트> node scripts/qa/location-quest-anchor.mjs`
  → `verify-shots/loc-anchor/`.

빌더 `layoutPlan.regions` 를 명명 로케이션으로 **일괄** 옮기는 창. OPRN-OUT-020 이 미뤄 뒀던
항목이고, 자동 승격은 여전히 없다 — 사람이 보고 고르는 수단이 생겼을 뿐이다.

- 소유 파일: 순수 규칙 `src/project/mapLocationAdoption.ts`, 상태 `src/editor/mapLocationAdoptionState.ts`,
  창 `src/editor/panels/mapLocationAdoptionPanel.ts`, 조수 툴 `src/editor/tools/mapLocationTools.ts`
  (`survey_layout_adoption` → `adopt_layout_regions`). 계약 원본은
  `openwiki/runtime-project-schema.md` 의 「명명 로케이션 레이어」 절.
- **여기에 「전부 승격」 버튼을 다시 만들지 마라.** 로케이션 레이어 인스펙터에 있던 «이 맵 전부
  한 방에» 버튼은 무엇이 생기는지 보여 주지 않아 되돌리기 전에는 검토가 불가능했다. 그 자리에는
  이 맵의 조사 한 줄(`map-location-adopt-survey`)과 창을 여는 버튼만 남겼다
  (testid `map-location-adopt-regions` 는 유지 — 진입점의 자리는 같다).
- **기본 역할을 넓히려면 근거를 코드에서 가져와라.** `DEFAULT_ADOPTION_ROLES` 는 `plaza`/`market`
  이고, `house` 를 넣으면 한 마을에 사용자-가시 이름 20~40개가 한꺼번에 생긴다
  (`houseProtection.ts:53`, `villageEvaluate.ts:704` 가 그 낱말을 시공 사실로 읽는다).
- **되돌림 함정(실측):** 무변경 실행에서도 `recordProjectSnapshot` 을 부르면 두 번째로 누른
  사용자의 Ctrl+Z 가 **빈 스냅샷**으로 가서 승격이 남는다. `runAdoption` 은 복제본으로 먼저
  예행하고 no-op 이면 스냅샷을 밀지 않는다. 비슷한 «확인용 재실행» 이 있는 행위는 같은 걸 하라.
- 창은 `document.body` 에 붙으므로 반드시 `registerModal`/`unregisterModal` 을 짝지어 쓴다
 .
- 브라우저 QA: `DEV_SERVER_PORT=<포트> npm run dev:worktree` 뒤
  `ADOPTION_QA_URL=http://127.0.0.1:<포트> node scripts/qa/map-location-adoption.mjs`
  → `verify-shots/loc-adopt/SUMMARY.md`. **포트를 명시로 넘겨라** — dev 스크립트가
  node_modules 정션을 통해 본 저장소의 `.env.local` 을 읽을 수 있다.

### UI 표면·레이어·편집 모드 정리

- **편집 모드는 없다 (2026-09-27, 초보/표준/전문가 삭제):** 편집기 화면은 하나이고 옛 **표준** 화면이 기준이다. 초보/표준/전문가 모드 스위처·초보 아이콘 레일(`basicLeftRail`)·코치마크(`coachMarks`)·자료집 UX 레벨 숨김은 모두 삭제됐다. 옛 전문가 전용이던 자료집 칸(ID·좌표·가중치·수치 입력)은 이제 모두에게 보이고, 표준이 보던 안내(guide)는 그대로 남았다. 자료집·소재·조수·저장·테스트 실행은 톱바에, 나머지 도구는 ⋯ 또는 ⌘K에 둔다. `body.editor-ui-*` 클래스·`data-editor-ui-mode`·`window.__oprnEditorUiMode`·보기 메뉴의 모드 라디오도 없다. 보기 메뉴 이름은 「보기 — 패널과 언어」. 좌패널 표시 폭 상한은 `editor.ts` 의 `LEFT_PANEL_DISPLAY_MAX_WIDTH = 320`. 저장소의 `oprn:editor-ui-mode` 키는 더 읽지 않는다.
- **조수 답변의 이름 → 내부 이동 링크 (2026-08-30):** 답변 문장 속 맵·NPC 이름을 눌렀을 때 생기는 모든 일은 네 파일이 나눠 갖는다: 색인·탐색 `src/editor/aiAnswerLinks.ts`(순수), DOM 치환 `src/editor/panels/aiAnswerLinkRender.ts`, 이동 `src/editor/editorReferenceNavigation.ts`, 조수가 직접 화면을 여는 툴 `src/editor/tools/viewFocusTools.ts`(`focus_editor_view`). 상세·함정은 `openwiki/editor-ai-panel.md` — 링크를 마크다운 문법이나 `renderMarkdown` 자식으로 재구현하지 마라(정책이 내부 ID 노출을 금지하고, 문법 기반은 지나간 대화에 링크를 걸지 못한다).
- **편집 계측·감사 로그·오류 트랩 (2026-08-29):** 상세는 `openwiki/editor-observability.md`. 상태를 바꾸는 store 메서드 6개(`update`/`updateMap`/`updateMapTiles`/`replace`/`clearAll`/`restoreEventDraftFromVault`)가 전부 `markLocalMutation` 을 지나 자동 계측된다. **새 편집 기능은 `store.update(mutator, { scope, label, … })` 에 라벨을 넣어라** — 누락 시 `__oprnUnlabeledEditCount()` 에 잡히고 로그에 `(라벨 없음: …)` 로 남는다. AI·툴·시스템 경로는 `origin` 을 명시한다(생략 시 `"human"` 으로 오귀속). `fields` 는 호출자가 이미 계산한 diff 만 넘긴다(선례: `eventDraftActions.saveEventDraft` + `eventDiffLabel.ts`). 되돌리기 스택(`mapEditHistory`: before 스냅샷·dedup·50건·휘발)과 감사 로그(`editActivityLog`: after 포함·전량·500건·영속·불변)는 분리돼 있으니 겸업시키지 말고, 모달 드래프트 편집에 `recordProjectSnapshot` 을 넣지 마라(스냅샷 1건은 적용 시점에만). 조사 수단: 콘솔 `__oprnEditActivityText()` / `__oprnLogs({minLevel:"warn"})` / `__oprnErrors({excludeResource:true})`, 디스크 `npm run edit:log` + `output/edit-activity/edits.jsonl`.
- **Bottom statusbar retired (2026-08-25):** `renderEditor` does not mount `.editor-statusbar`; the canvas reserves `0px` at the bottom. Map-lock conflicts use the canvas-top `.map-lock-banner`, and zoom lives in the canvas tool pill.
- **Authoring journey chip (2026-08-25):** `authoringJourneyStrip.ts` mounts a 32px checklist icon (`authoring-journey-toggle`); the stage list opens as a popover.
- **캐릭터 그림(charset) 프레임 크롭 기하 (2026-08-28):** charset 프레임 크롭은 `applyCharsetFrameCrop()` (`src/assets/charsetFrameCrop.ts`) 만 쓴다. 전역 리셋 `* { box-sizing: border-box }` (`src/styles/database/core.part-1.css`) 때문에 인라인 크기를 직접 쓰면 테두리만큼 패딩 박스가 줄고 이웃 프레임 픽셀이 드러난다. 헬퍼가 `content-box` + `background-clip: padding-box` 를 고정한다(`test/e2e/charset-frame-crop-alignment.spec.ts`). Phaser 프레임 등록(`registerCharsetTextureFrames`)과 런타임 렌더는 건드리지 마라.
- **Left sidebar always visible:** `.left-panel` 은 절대 `display:none` 이 되지 않고 항상 패널을 최소 1개 담는다. 실제 목록은 `src/editor/workspace/leftDockPanels.ts` 의 `resolveLeftDockPanels()` 가 정한다(`docks.left` 존중, 비면 `preferredLeftDockPanels()` 복원). 도크 이동 칩은 `dockZoneHasHost(zone)` 인 zone 만 제시한다.
- **좌측 사이드바 모던 레이어 · 맵 도크 자동 높이 (2026-09-03, 2026-10 컴팩트 패스):** 좌패널(타일·맵 도크) 스타일은 `src/styles/map/left-sidebar.modern.css` 가 마지막 발언자다(토큰만 사용, hex·`!important` 0). 타일 그리드는 6열 계약을 유지하고 칸 크기는 `--chipset-cell: min(56px, calc((100cqi - 16px) / 6))` 로 계산한다. **맵 도크 높이**는 `editor.ts` 의 `mapTreeAuto`(기본 true, `oprn:editor-layout:v4` 저장)가 내용에 맞춘다(`measureMapTreeContentHeight`, `paletteSheetReserveCap` 로 시트 최소 280px 확보). 리사이저 드래그/키보드 → 수동(`mapTreeHeight`), 더블클릭 → 자동. 섹션 접기는 `src/editor/workspace/mapPanelSection.ts`(`oprn:map-panel-collapsed`) 소유, 헤더 버튼 `map-tree-section-toggle`(`aria-expanded`), `.map-tree-list` 가 실제 스크롤 컨테이너다. 계약: `test/mapPanelSection.test.ts`, `test/mapList.test.ts`, `test/editorLayoutPersist.test.ts`.
- **타일 팔레트 개수 정합 (2026-09-14):** 좌패널 필터 바·분류 셀렉트의 수는 **팔레트가 실제로 그리는 칸**을 세야 한다. 단일 출처는 `src/editor/panels/tilePaletteGrid.ts` 의 `gridPaletteVisibleCount(input)` = `gridPaletteDisplayOrder(input).length` 다. 커스텀 아틀라스는 6열 세로 리플로우(`makeCustomPalette`)하되 원본 셀을 숨기지 않고 흐리게 하므로 `tilePalette.ts` 의 `paletteMatchCount()` 가 분기를 진다. 표기는 「N칸 표시」, 분류 셀렉트는 「지형 (42)」 형식, 0칸 빈 상자 문구는 `makePaletteEmptyHint` 가 원인을 안내한다. 계약: `test/sidebarFocusModes.test.ts`.
- **팔레트 칩 진입점 (2026-09-03):** 톱바 `workspace-panels-button` 메뉴는 글리프 + 「보기」(uiCopy `viewMenu`). 팔레트 선택 칩(`selected-tile-status`)의 타일 이름(`selected-tile-reveal`)은 시트를 해당 타일로 스크롤하고, 타일셋 이름(`palette-tileset-name`)은 `openMapPropertiesDialog(mapId, name, { focus: "tileset" })` 로 「맵 설정」을 열고 커스텀 셀렉트 트리거에 초점을 준다. `src/editor/panels/mapPropertiesDialog.ts` 가 유일한 오프너다.
- **Left sidebar vs top menu — one canonical home per action:** the left docked column owns per-second canvas work (drawing tools, undo, tile/object palette, map tree); the topbar owns per-session project/system work (project menu, map crumb, layer switcher, database/resources/assistant, save status, play, `⋯` menu). **Header-owned layer switcher (`#5495`):** 5-layer group `[지형 | 바닥 | 상위 | 기물 | 이벤트]` (`layer-relief`, `layer-lower`, `layer-upper`, `layer-object`, `layer-event`) rendered via `makeLeftLayerSwitcher` (`src/styles/shell/header-layer-switcher.css`), using `aria-current` and roving keyboard navigation. Selecting a layer preserves camera zoom/position (no auto-fit) and dismisses location drawing through `selectSidebarLayer`. Off the event layer, every event draws only a full-strength 「E」 badge (`createEventBadgeMarker` in `editSceneEventMarkers.ts`); sprites are drawn only on the event layer.
- **`uiCopy` label collision fixed:** `resources.plain` is `소재` (never `자료`, which collides with `databaseShort.plain`).
- **Ctrl+K integrated palette:** `commandRegistry.ts` + `panels/commandPalette.ts` cover tool selection, layers, shared Map/Event/Data/Test tasks (`authoringTasks.ts`), World, Resources, Audio, Search, current-map PNG, Help, and current-project map navigation. Topbar, workspace launcher, palette, and authoring journey call the same `runAuthoringTask` boundary. The global handler is in `aiChatPanel.ts`; event-command insertion has its own Ctrl+K route in `eventEditor/modal.ts`.
- **Topbar team controls:** `src/editor/teamWorkflowUi.ts` + `menu.ts` own AI 설정, history, and identity popovers (outside-click dismiss, mutual exclusion). Random battle dispatches `oprn:test-play-window` with `{ kind: "random-battle" }`; fixed-troop tests use `{ kind: "troop-battle", troopId }`.

### AI 패널·영역 작업·팔레트 계약

- **AI panel collapsed restore & capsule chrome:** `ai-collapsed-restore` is a compact button (`aria-label`/`title` = `조수`) with status dot and label. The expanded panel has no header band; collapse is owned by `ai-collapse` in the composer action row (`oprn:ai-panel-collapsed`). Dock modes (glass/side/float) and `assistantTemperature` were retired — the assistant is a single input capsule (`panel.dataset.chatDock = "float"`). `ai-resize-handle` adjusts width only (`oprn:ai-panel-size`), `ai-log-resize-handle` adjusts log height (`oprn:ai-log-height`). Non-destructive proposals auto-apply via `resolveProposalApplyMode` (`src/ai/approvalPolicy.ts`) with an `ai-auto-applied-card` undo card; pending proposals mount inline in the dock. Assistant slash skills were removed (2026-08-27): the composer is plain free text + send, and a leading `/` is ordinary text. Details: `openwiki/editor-ai-panel.md`.
- **Map canvas, tile painting & layer routing:** start in `src/editor/EditScene.ts`, `src/editor/tileActions.ts`, and nearby `src/editor/tile*`, `src/editor/map*`, or `src/editor/structure*` modules.
  - **Paint hover flash:** while `isPainting` or a shape drag is active, map hover preview is suppressed (`shouldShowPaintHoverPreview` in `editSceneHoverPreview.ts` + `EditScene.suppressPaintHoverPreview`).
  - **상위 채우기는 같은 바닥으로만 번진다 (2026-10-27):** `fillTile` 은 상위일 때 시작 칸과 `lowerTiles` 가 같은 이웃만 잇는다(`mapHelpers.floodFillCells`). 바닥 채우기는 같은 바닥 타일만 잇는다. 계약: `test/tileActions.m1.test.ts`.
  - **Lower must not mutate upper:** pure lower-terrain paint/fill never writes `upperTiles` and skips tree-pair repair. Incremental map redraw co-renders upper cells for every dirty lower cell (`uniqueRenderableTileCells`) and sorts `tileLayer` by depth (`test/editSceneRender.test.ts`).
  - **빈 하위 칸 체커는 의도된 신호다 (2026-08-27):** `editSceneRender.ts` 의 `createEmptyTile` 이 `lowerTiles[i] < 0` 칸에 체커를 깐다(유지 필수). `tile_erase(kind:"all")` 는 `baseGroundTile(map, rect, tileset)` 으로 현재 타일셋의 관측 지면만 복원하며 후보가 없으면 `erase-ground-unresolved` 로 실패한다(잔디 폴백 없음). 진짜 구멍은 `clear_region(fill="empty")` 로만 만든다. 상세: `openwiki/editor-ai-tools.md`.
  - **상위 공백 스포이트·지우개 지면 복원 (2026-08-31):** 상위 레이어에서 빈 칸 집기는 `TILE.EMPTY`(-1)를 집어 그 레이어 지우개(`eraseVisibleTilesBulk`)로 동작하며 바닥을 건드리지 않는다. 소유: `tilePicking.layerTilePickAt` → `TilePaintEngine.pickVisibleTileAt`. 스프라이트 지우기는 주변 지면(`groundTileNear`)으로 복원한다. 계약: `test/upperLayerBlankPick.test.ts`, `test/tileActions.m1.test.ts`.
- **Right-button map UX & region task popover:** short right-click = eyedropper (`TilePaintEngine.pickTileAtPointer`); right-drag across 2+ tiles creates a selection and shows a hint toast (`W×H 영역 선택 — 복사·붙여넣기·AI 작업 가능`) without auto-opening the AI modal. Right-click inside an existing multi-tile selection opens the AI popover (`openRegionAiPopover`). Legacy menu "선택 영역에 AI 작업" remains available via selection context paths. `positionRegionTaskPopover(panel, anchor, avoid?)` clamps to the viewport and `placePopoverBesideRect` places the popover beside `EditScene.regionClientRect` so it does not cover the target tiles or ghost preview. Region tool guidance: "박스/나무상자" → `place_props` + `harness-combined-town-wood-box`; "보물상자/상자를 열" → `place_chest`.
- **이벤트 레이어 우클릭 「AI 로 이벤트 …」 (2026-09-20):** `eventLayerContextMenu.ts` 의 `event-ai-author` 항목이 이벤트 편집기 모달을 열고 AI 명령 도크를 펼친 채 입력창에 초점을 준다(자동 실행 없음). 재렌더로 도크가 닫히는 문제를 막기 위해 `aiDockOpenRequest.ts` 가 렌더 전 예약을 남기고 1회 소비한다; 이미 열린 편집기는 먼저 복원한 뒤 `liveDock.open()` 을 부른다. 계약: `test/eventAiAuthoringMenu.test.ts`, `test/e2e/event-layer-ai-author.spec.ts`.
- **영역 작업 검토 화면·단축키·부분 적용:** `regionTaskModal` 의 `compareHost` 순서는 미리보기(`region-task-compare`, A/B 토글) → 변경 목록 → 방별 제어 → 게이트(`region-task-gates`) → 결정 버튼 줄(sticky `region-task-compare-actions`) → 진단 접이식(`region-task-diagnostics`, 오류 시 자동 펼침)이다. 검토 단계는 `data-stage="review"` 일 때 960px 와이드(`region-task.part-8.css`). 단축키: `compose` 에서 Enter/R = 실행, `review` 에서 Enter = 적용 / R = 다시 만들기(`doApply`/`doRetry`/`doDiscard` 공유 + `pending.settled` 가드). 부분 적용은 `groupRegionChanges` (`src/editor/regionTask/regionChangeGroups.ts`) + `composePartialProject` (`src/editor/regionTask/partialApplyCompose.ts`)로 선택 청크만 병합하며, 대상 맵 타일셋에 결정론적 하네스 준비를 동일 적용해 승인 지문(`projectApprovalFingerprint`)을 정합시킨다. 컨텍스트 동적 추천(`regionContextSuggestions.ts`)과 타일셋 카테고리 필터(`TilesetCategory`)를 지원한다. 스타일: `src/styles/map/region-task.css` (토큰 전용, hex 0), 아이콘: `tileToolbarIcons.ts` (`makeSvgIcon`).
- **타일 팔레트 (브러시 / 낱장 타일):** 진입 `src/editor/panels/tilePalette.ts`, 카탈로그 `tilePaletteCatalog.ts`, 카드 DOM `tilePaletteSmart.ts`, 스타일 `src/styles/map/tile-palette-smart.css`, 격자·스탬프·집기 `tilePaletteGrid.ts` / `tilePaletteStamp.ts` / `chipsetTileRender.ts`. 16열 이하 커스텀 시트는 패널 폭에 맞춰 6열 세로 리플로우(`makeCustomPalette`)하며, 업로드 아틀라스는 `--custom-palette-image` CSS 변수로 공유해 셀별 data URL 복사를 피한다. 최근·즐겨찾기는 `oprn:tile-shortcuts:v1`. 캔버스 배율 팝오버(`editorZoomToolbar.ts`)는 Escape/바깥 누름으로 닫히고 바깥 누름은 캔버스로 전달되지 않는다.

### 이벤트·DB·세계관·저장·맵 트리 라우팅

- **고급 대화 통합 (2026-07-17):** 고급 대화는 네이티브 `showText` 로 통합됐다. 선택적 말풍선·표현 옵션은 `showText` 에 유지되며 레거시 m2 행은 프로젝트 정규화 시 재작성된다. 초상화는 기존 경로를 유지하며 폼은 「문장 표시 → 고급 옵션」에 있다.
- **좌표 목적지 이동 (OPRN-OUT-013, 2026-09-10):** `Pathfind Move` 의 X·Y 는 축마다 「숫자 또는 스튜디오 변수」다. 저장 형태·기본값·실패 정책 정본은 `src/project/eventCommands/coordinateDestination.ts`, 저작 폼은 `eventEditor/commandBodyM2Coordinate.ts`, 런타임은 `player/playScenePathfinding.ts` 다. 상세는 `openwiki/editor-event-commands.md` · `openwiki/runtime-m2-flow-controls.md`.
- **이벤트 편집기·중첩 명령·알림 종:** 진입은 `src/editor/panels/eventEditor/`, `src/editor/eventActions.ts`, `src/editor/eventPages.ts`, `src/editor/eventDraftActions.ts`, `src/editor/eventCommands/`, 중첩 경로 탐색은 `src/editor/eventCommandPaths.ts`. 검증 결과는 `src/editor/panels/eventEditor/validationBell.ts` 가 타이틀바 `.header-actions` 안 종 + 개수 배지(`event-draft-validation`)로 한 번 세우고 `refreshEventValidationBell` 로 내용만 갱신한다(스타일: `src/styles/event/editor-chrome.css`, 심각도 톤 `data-severity`).
- **Database tabs & worldview:** DB 진입은 `src/editor/panels/database*.ts`, `src/editor/databaseActions.ts`, `src/editor/databaseRecordMutators.ts`, `src/editor/databaseReferences.ts`, `src/editor/databaseCommandReferences.ts`. 세계관은 Database `세계관` 그룹에 있다(`worldCanon` = `databaseWorldCanonView.ts`, `worldCodex` = `renderWorldPanel({ embedded: true })`). `openWorldPanel()` 은 `openDatabaseModal("worldCanon")` 으로 이동하며, AI 세계관 도구 연결은 의도적으로 제외돼 있다(`project.world` 모델·패널·자체 `lintWorld` 만 유지).
- **Multi-map world graph tools:** `src/editor/tools/worldGraphTools.ts` (`plan_world` → `build_world` → `link_maps` → `lint_world` → 맵별 콘텐츠 도구).
- **Resource manager & tileset preview:** 진입 `src/editor/panels/resourceManager.ts`, `src/editor/tileset*`, `src/assets`. **타일 그림판 기본 보기는 정적(2026-11-24):** `tilesetChipsetPreview` 는 기본으로 시트 `<img>` + 통행 덮개 캔버스(`tileset-passage-overlay`) + 선택 테두리만 그리며, 칸 DOM 격자(`tileset-db-cell-N`)는 머리줄 「칸 편집」(`tileset-grid-edit`)을 켰을 때만 만든다. 미분류 큐는 `tilesetMetadataEditor` + `listUnlabeledTileIds` (`tilesetMetadataControls.ts`).
- **Save, persistence & performance:** 진입 `src/editor/saveActions.ts`, `src/project/store.ts`. **Paint must stay local-first:** autosave/map-patch merge must not overwrite live map bodies after save; newer local edits trigger a catch-up save. Autosave posts a document patch (`src/project/persistence/core/projectPatch.ts`, host bridge 64MB limit in `electron/serve/runtime.ts`) and retries once on `stale-base`; unchanged tileset reference images stay off the wire. Heavy-project load uses `deserializeStoredProjectJson` → `deserializeParsed` in place and `normalizationFingerprint` instead of double full-JSON stringify. Manual reload uses `reloadProjectFromDbNow` → `store.reloadFromRemote()`. Web-player export uses `src/project/webExport.ts`, `src/editor/panels/menu.ts`, and `src/editor/tools/exportTools.ts`. Cold boot / new project overlay uses the concept feed (`openConceptFeedOverlay("welcome")`).
- **맵 URL 동기화 + 뒤로가기 (2026-07-24, 문서 이탈 차단 2026-11-29):** `src/editor/mapUrlSync.ts` owns `?map=<mapId>` URL parameter sync (`pushState`/`popstate`), coexisting with `projectUrl.ts` (`?project=`). `src/editor/editorNavigationGuard.ts` guards against accidental back-navigation out of an open project (desktop `electron/main/main.ts` `app-command` included).
- **RM2003 맵 속성 (2026-09-25):** `src/editor/panels/mapProps.ts` (CSS `src/styles/map/map-props.css`) renders an item list where clicking an item opens that section in-place while preserving hidden section drafts. Fields: `background`, `bgm`, `battleBackground`, `disableSave`, `disableTeleport`, `disableEscape` (`src/editor/actions.ts`, `src/project/types/project.ts`). 「맵 배경」 탭은 견본 카드·올리기·게임 화면 미리보기(`map-bg-live-preview`) 순이며, 상세 계약은 `openwiki/runtime-pre-edit-routing.md`. 「필드 스폰」 탭(`map-props-tab-spawns`)은 스폰별 진영 셀렉트(`map-spawn-faction-<index>`, 빈 값 = 몬스터 진영 상속)와 접힌 JSON 해치를 제공한다.
- **맵 트리 UX·썸네일·삭제 되돌리기:** `moveMapInTree` (`src/project/mapTree.ts`) keeps subtrees on handle-only drag (`map-drag-*`, drop thirds before/child/after). Rows show 40×30 thumbnails (`src/editor/panels/mapThumbnail.ts`, `map-thumb-<mapId>`) and `--map-depth` indentation (`src/styles/map/map-props.css`). Collapse persists in `oprn:map-tree-collapsed`. `confirmAndDeleteMap` / `confirmAndDeleteMapRecursive` (`src/editor/mapDeleteConfirm.ts`) record one `recordProjectSnapshot` before `deleteMap` / `deleteMapsInOrder` (skipped when `maps.length <= 1`) so Ctrl+Z restores deleted maps and their events in one step.

## Agent cautions

- **마을 요청의 버들항 경로 (2026-10-01):** `src/ai/piAgent/beodeulTownRoute.ts`(노트), `executionRoute.ts`(노트 우선), `plainTurn.ts`/`villageContract.ts`(계약 생략), `sessionToolExposure.ts`(check_* 짝), `authorVillageToolDef.ts::rerouteToBeodeulTown`, `authorBeodeulTown.ts`. 마을 경로를 고칠 때 이 여섯 곳을 같이 본다 — 계약이 살아 있으면 `author_village` 숲 한 방으로 되돌아간다. `openwiki/beodeul-city.md` 「조수 마을 경로」.
- **기본 타일셋은 버들항이다 (2026-09-30):** `DEFAULT_TILESET_*` 는 `beodeul_city`. 합본 마을 칸 번호(`TILE.*`)에 의존하는 코드는 `COMBINED_TOWN_TILESET_*`/`combinedTownTileset()` 를 명시한다. `TILE.GRASS`(240)는 합본 마을 전용 번호라 타일셋 간 공용 기본값으로 쓰지 않는다 — 빈 맵은 `createBlankMap`/`blankFillTileFor`가 타일셋 메타데이터 또는 번들별 바닥 번호를 고른다(버들항 737). 팔레트는 23,936칸 무가상화라 DOM 2.4만 노드(필터 전환 0.7~2.3초) — 팔레트 코드를 만지면 `openwiki/beodeul-city.md` 「기본 타일셋」의 실측을 먼저 본다.

- **그림 워밍업 소유자 (2026-08-28):** 편집기 다이얼로그가 쓰는 그림 카탈로그 프리로드는 `src/assets/editorAssetWarmup.ts` 만 한다. `scheduleEditorAssetWarmup()` 은 `renderEditor` 끝에서 한 번 불리고 `requestIdleCallback` 로 미뤄지며(없으면 800ms 폴백), **부팅 배경 워밍은 캐릭셋 색키 21장뿐이다(2026-09-30, 렉 조사 G).** `picker` tier(캐릭셋 색키 + 낱장 얼굴 + 칩셋 13)와 `library`(CC0 아이콘)는 부팅에 걸지 않는다 — 실측(운영 빌드, 385 타일셋 프로젝트): 부팅 뒤 ~45초에 요청 1847건·18.9MB(얼굴 1216 / 7.3MB, 아이콘 282, 칩셋 ≈11MB)가 프로젝트 배경 작업(digest·clone·diff, ready 뒤 ~20초)과 겹쳐 네트워크·재검증(`/assets/*.png` 는 `no-cache`)·GC 를 경쟁했다. 이벤트 편집기 모달은 `warmEditorPickerAssets()` 로 `picker` tier 를 앞당긴다. 실제 요청은 공용 큐 `src/assets/imageWarmQueue.ts` 가 URL 단위 in-flight 공유 + 전체 동시 요청 상한 6(배경 호출 몫 4 / 요구 호출 몫 6)으로 낸다. 테스트 플레이 창이 열려 있는 동안은 `setImageWarmQueueSuspended(true)` 로 이 큐를 멈춘다. 색키 워밍이 플레이 프리로드의 HTTP 슬롯과 메인 스레드를 가져가지 않게 하고, 창을 닫으면 다시 흐른다. dev 서버가 HTTP/1.1 이라 상한 없이 수백 장을 걸면 사용자가 지금 보는 그림이 큐 뒤로 밀린다. 새 피커를 만들 때 `new Image()` 나 `<link rel=prefetch>` 를 손으로 뿌리지 말고 tier 목록에 경로를 추가하라. 몬스터/전투 스킨 아트(40MB+)와 업로드 `dataUrl` 은 의도적으로 제외다. `navigator.connection.saveData` 또는 2G 에서는 배경 워밍을 아예 걸지 않는다.
- **store 구독자는 칠하기 샘플을 거른다 (2026-09-25):** `store.subscribe` 알림은 동기이고 묶이지 않는다. 칠하기·채우기·지우기는 포인터 샘플마다 `scope: "map"` + `cells` 로 알린다. 이벤트·위치·대사·맵 이름처럼 타일 id 를 읽지 않는 표면은 `isTileCellChange(change)` 로 걸러라. 걸러 버리거나(`mapLocationLayer`, `aiAuthoring/dialogue`), 썸네일·경고처럼 결과가 필요하면 획이 멈춘 뒤 500ms 에 한 번 그린다(`mapSidebarSection`, 이벤트 편집기 모달). 되돌리기 중복 판정·변경 감지에는 `JSON.stringify(a) === JSON.stringify(b)` 대신 `jsonEqual` (`src/util/structuralJson.ts`)을 쓴다 — 프로젝트 전체를 문자열로 만들지 않고 첫 차이에서 멈춘다. 되돌리기 개수만 필요하면 `getMapEditHistoryDepth()` 를 쓴다(`getMapEditHistoryDebugEntries()` 는 스냅샷 전부를 직렬화한다). 손 팬은 카메라만 샘플마다 옮기고 오버레이 동기화(`onPanMove`)는 프레임당 한 번이다(`CameraPanController`).
- Editor code should mutate authored project data, not live play-session state.
- **raw `console.*` 를 새로 심지 말 것 (2026-08-29):** `createLogger(ns)` (`src/util/logger.ts`) 를 쓴다. raw 콘솔은 링버퍼에 남지 않아 사후 조사에서 존재하지 않는 것과 같다(감사 당시 `src/` 의 로그 103건이 전부 raw 콘솔이었다). 알려진 관측 공백 목록(되돌리기 스냅샷 없는 파일 21개, `resetMapEditHistory()` 프로덕션 호출 0건, AI 영역 작업의 라벨·origin 누락, `mapEditLocks` 거부 미기록 등)은 `openwiki/editor-observability.md` 하단 표에 있다 — 그 근처를 손대면 이어서 정리하라.
- If an editor change affects saved JSON, update `openwiki/runtime-project-schema.md` guidance and verify migration/serialization paths.
- For UI changes, drive the actual editor surface and keep screenshot or Playwright evidence.


## 헤더 용어 정본과 중복 감사 (2026-08-30)

에디터 헤더(메뉴바 · 톱바 트레일링 클러스터 · 클래식 툴바)의 사용자 가시 문구는 **`src/editor/uiCopy.ts`
한 곳**에서만 나온다. `menu.ts` 의 `headerLabel(key)` 가 현재 모드의 `jargonStyle` 로 그 표를 읽는
유일한 통로다. 한국어를 새로 하드코딩하지 말고 키를 추가하라.

규칙: **title 과 aria-label 은 언제나 정본**(긴 키), label 은 정본 또는 `*Short` 축약형.
설명 문구는 정본 뒤에 `—` 로 잇는다(`랜덤 전투 테스트 — 적 그룹을 뽑아 즉시 전투`) — 정본 자리에
설명문을 쓰면 같은 동작이 또 다른 이름을 얻는다.

| 개념 | uiCopy 키 | plain | technical |
|---|---|---|---|
| DB 편집기 | `database` / `databaseShort` | 자료집 / 자료집 | 데이터베이스 / DB |
| 보관함 | `resourceLibrary` (+ `resources`) | 소재 보관함 (+ 소재) | 리소스 보관함 (+ 리소스) |
| 세계관 | `world` | 세계관 | 세계관 |
| 음악·효과음 | `audio` / `audioShort` | 음악·효과음 / 음악 | 동일 |
| 맵·이벤트 찾기 | `mapEventSearch` / `mapEventSearchShort` | 맵·이벤트 찾기 / 찾기 | 동일 |
| 테스트 실행 | `testPlay` / `testPlayShort` | 테스트 실행 / 테스트 | 동일 |
| 랜덤 전투 테스트 | `battleTest` / `battleTestShort` | 랜덤 전투 테스트 / 전투 | 동일 |
| 레이어 | `layerLower` / `layerUpper` / `layerEvent` | 바닥 / 상위 / 이벤트 | 동일 |

**2026-09-19 레이어 이름:** 세 단추는 **바닥 / 상위 / 이벤트**. 예전 화면 이름 「덧그림」은 폐기.
바닥·상위 레이어에서는 이벤트 마커를 눌러도 선택·편집기가 열리지 않는다 — 타일 작업 중
같은 칸의 클릭이 이벤트로 가로채이던 결함(pointerdown 과 페인트가 clickCount 를 두 번 세던
경로 포함). 이벤트 편집은 이벤트 레이어에서만 한다.

**코드에 남으면 안 되는 폐기 문자열:** `자료 보관함`, `시연 실행`(및 `전체 프로젝트 시연 실행`,
`현재 프로젝트 시연 실행`), `음악/효과음`, `맵/이벤트 찾기`, 레이어 의미의 `하위`/`덧그림`,
`databaseShort` 의 `자료` 단독형, 이 검색 표면 명칭으로서의 `검색`.


`layerShortLabel` / `toolShortLabel` 의 정본은 **`src/editor/panels/aiAgentBrief.ts`** 다.
`menu.ts` 는 2026-08-30 까지 자기 사본을 들고 `"하위"`/`"상위"` 를 반환했고, 그 값이 visually-hidden
`layer-selector` 스팬으로 스크린리더에 읽혔다 — 사본을 만들지 말고 import 하라.

### 스튜디오 바 — 톱바 한 줄 (2026-09-03, 표준·전문가 대격변)

위 「사이드바 ↔ 톱바 소유권」 절이 *유지*로 판정했던 셋을 이번에 걷었다. 실측(1440×900): 톱바 한 줄에
같은 무게의 글자 버튼 18개, 전문가는 그 아래 67px 클래식 툴바 행 15개 중 14개가 메뉴 복제, 테스트 실행의
집이 넷(작업 칩·▶ 버튼·게임 메뉴·클래식 툴바), 「보기」 메뉴의 밀도(안내/보통/촘촘)와 편집 모드(초보/표준/전문가)가
같은 축을 두 번. 규칙은 그대로다 — **한 동작의 집은 하나, 자리는 빈도로.**

| 표면 | 지금 | 근거 |
|---|---|---|
| 톱바 | `.oprn-menu-bar.studio-bar` 48px 한 줄, 3열 그리드(파일·자료 \| 명령 팔레트 \| 실행·화면·세션). 소유 시트 `src/styles/shell/studio-bar.modern.css`(마지막 발언자, hex 0·!important 0) | 전문가 캔버스가 67px 되찾음(topbar 116→49) |
| 프로젝트 메뉴 | 얼굴이 **프로젝트 이름**(`menu-project`, `projectMenuLabel()`, 없으면 「제목 없는 프로젝트」). 항목에서 「저장」 삭제 | 톱바가 어느 프로젝트인지 말하는 유일한 자리. 저장은 버튼이 집 |
| 저장 | `toolbar-save` 아이콘 버튼 + 자동 저장 점(`data-autosave-kind`, 초록/호박/빨강). title 은 정확히 「프로젝트 저장 (Ctrl+S)」(e2e 계약). 구독은 저장 상태 칩의 하나에 얹음(`paintSaveDot`) | 평상시 저장 상태가 보이지 않던 결함. 점은 폭 고정이라 옆 버튼이 안 움직인다 |
| 자료집·소재 | `toolbar-database`·`toolbar-resource-manager` 버튼 — **표준·전문가 모두**(e2e 46개가 이 testid 를 DB 진입점으로 씀). 초보는 버튼 없이 도구 메뉴가 담음 | 표준에서 도구 메뉴 두 번 클릭이 유일한 길이었다 |
| 도구 자리 | 표준 = 「도구 ▾」 메뉴(세계관·음악·찾기), 전문가(`chrome.toolStrip`) = 같은 셋을 인라인 아이콘 버튼(`toolbar-world`/`-sound-test`/`-search`), 도구 메뉴 없음 | 같은 모드에 두 표면을 두지 않는다. 플래그 이름 `classicToolbar`→`toolStrip` |
| 명령 팔레트 | 가운데 `명령 · 맵 이동  Ctrl K`(VS Code 명령 센터 꼴). 1599px 이하에서는 32px 아이콘 칸으로 접고, 1600px부터 라벨·키캡을 함께 보여준다 | 전체 검색이라 한 집 규칙의 예외 |
| 실행 | `[▶ 테스트 \| ⚔]` 한 그룹(`studio-run-group`). 게임 메뉴 삭제 | 게임 메뉴 두 항목이 모두 이 버튼들의 복제 |
| 보기 ▾ | 패널 토글(체크) + 편집 모드 라디오 3줄(힌트 포함). **밀도 그룹 삭제**, aria-label 「보기 — 패널과 편집 모드」/(초보)「보기 — 편집 모드」 | `setWorkspaceDensity` 는 `setEditorUiMode` 의 두 번째 이름이었다 |
| 세션 묶음 | ? 도움말(`menu-help` 아이콘 메뉴) · 기록 · 신원 · ⚙ AI 설정(아이콘, testid 유지) · ⤢ 전체화면. 「툴바 접기(─)」 삭제 | 접을 두 번째 행이 없다 |
| 작업 칩 4개 | 삭제. `runAuthoringTask` 는 Ctrl+K 「작업: …」 용으로 남고 **도크 프리셋 결합을 풀었다**(`setWorkspacePreset` 삭제) | 「데이터 중심」이 모달 뒤에서 좌측 도크를 비워 모달을 닫으면 팔레트가 사라진 채 남는 함정 |
| 선택 이벤트 테스트 | 이벤트 편집기 「테스트」 + 이벤트 우클릭 「이 이벤트 테스트」(`event-layer-test-event`) | 클래식 툴바 `toolbar-event-test` 의 집 이전 |
| 캔버스 툴바 | 2026-11-04 가운데 위 알약 하나로 바뀜(아래 「개편안 4단계」) | — |

**넘침 맞춤 (2026-10-21, UI 감사 01-shell-01):** 3열 그리드의 왼쪽 칸이 내용보다 좁으면 넘친 버튼이 가운데·오른쪽
버튼 위에 그려져 클릭을 가로챘다(영어 1440 찾기→전투, 1024 레이어 전환→명령 팔레트). 폭 경계 미디어 쿼리 대신
`src/editor/panels/topbarFit.ts` 가 바·양쪽 묶음의 `scrollWidth > clientWidth` 를 재서 `data-fit-level` 을 0~3 으로 누적해
올린다 — 1 세계관·음악·찾기를 「도구 더 보기 ⋯」(`menu-more-tools`, 항목 `menu-more-tools-world|audio|search`)로 접기,
2 AI 연결 칩 점만, 3 레이어 전환·프로젝트 이름 여백 축소. 모양은 `studio-bar.modern.css` 「14. 넘침 맞춤」이 소유한다.
⋯ 메뉴는 인라인 버튼이 숨었을 때만 보이므로 「한 동작의 집은 하나」 규칙을 깨지 않는다. AI 연결 칩 상한은 320px
(220px 고정이던 때 1920 에서도 영어 경고가 잘렸다).

**보기 ▾ 의 「패널」 절 (2026-10-21, UI 감사 02-leftdock-02·03·09):** 도크 멤버십(타일·맵) 토글을 걷고 왼쪽 활동 막대의
패널 단추를 그대로 비춘다(`workspaceBar.ts` `syncPanelItems`). 체크 = 지금 펼쳐진 패널(막대 `aria-pressed`), 접힌 도크면
체크 없음, 항목을 누르면 막대 단추를 누른 것과 같다(같은 패널이면 접기). 예전 토글은 `tiles` 가 작업 호스트로 늘 다시
붙고 `maps` 는 막대로 옮겨 가 도크에 안 붙어 체크를 꺼도 화면이 그대로였다. Ctrl+K 의 「화면: 패널 — … 열기/닫기」
명령(`commandRegistry.ts`)은 아직 옛 도크 토글이다.

**개편안 2단계 — 앱 셸 (2026-11-04, 승인 개편안 http://mdc-server:18301/oprn-ui-redesign.html):** 톱바 높이 48→44px(컨트롤은
32px 그대로, `responsive-shell` e2e ≤49px). 브랜드는 글자색 사각형 점 「O」(강조색은 「테스트 실행」 하나만). 프로젝트 메뉴 뒤에
경로 둘째 칸 `topbar-crumb-map`(「/ 지금 맵」, `menu.ts` `renderMapCrumb`)을 두어 「프로젝트 / **맵**」으로 읽힌다 — 맵 이름은
저자 글이라 `data-i18n-skip`, 맵 전환·이름 변경 때 글자만 바꾼다. 레이어 전환기는 테두리 없는 움푹한 분절(켜진 칸만 떠 있는
바탕+그림자), AI 스튜디오는 고스트 단추. **DOM 자리·testid 는 바꾸지 않았다** — 개편안의 「컬트롤 20→8」 축소는
`editor-map-focused-shell`·`oprn-editor-fidelity-shell` e2e 가 1024 전문가에서 세계관·음악·찾기·도움말 등이 보이기를 요구해
따로 정한다(레이어를 가운데로 옮기면 `editorMenuSidebarIa` 277행 순서 단언도 바뀐다).

**개편안 3단계 — 톱바 배치 (2026-11-04, 시안 `mock-editor-light.png`, 사용자 「화면 배치까지 공격적으로… 기능을 좀 없애도 상관없음」·「'초보자'에게 어울리지 않는 것들은 공격적으로 빼도 좋아」):**
2단계가 미뤘던 배치를 바꿨다. 기준은 **처음 30분 쓰는 사람이 누를 것만 톱바에 둔다**, 나머지는 ⌘K(코드는 지우지 않는다 —
`menu.ts` `RETIRED_TOPBAR_CONTROLS` 에 단추 렌더러를 남겨 append 한 줄로 되살린다).

| 자리 | 컨트롤(testid) | 집 |
|---|---|---|
| 왼쪽 | 브랜드 점 `editor-product-brand` · 프로젝트 메뉴 `menu-project`(title 「프로젝트 메뉴 — 이름」) · `/ 맵` `topbar-crumb-map`(말줄임) | 그대로 |
| 가운데 | `studio-layer-segment` 한 분절 = `layer-relief`(지형) + `left-layer-switcher`(`layer-lower`·`layer-upper`·`layer-event`) | 옮김 |
| 오른쪽 | `toolbar-database` 자료집 · `toolbar-resource-manager` 소재 · **`topbar-assistant` 조수**(`openAiAssistantPanel()`) | 고스트 단추 |
| 오른쪽 | `toolbar-save` = 연한 글자 「저장됨 HH:MM / 저장 중 / 저장 실패 / 저장 안 됨 · 이 탭만」(`autosaveStripText`). 평소 누르면 저장하며 title 은 「프로젝트 저장 (Ctrl+S)」이다. 실패하면 경고 아이콘과 「저장 실패」를 표시하고, 누르면 오류 원문과 「다시 저장」 또는 「복구」를 연다. `?blankProject=1`·`?freshProject=1` 은 편집 전에도 `data-autosave-kind="unsaved-session"` 이고 빨간 실패가 아니다. 라이브 리전 `toolbar-save-autosave` 를 유지한다. | 저장 상태와 상세 |
| 오른쪽 | `topbar-test-play`/`mode-play` 「▷ 테스트 실행」 | 그대로 |
| 오른쪽 끝 | `menu-more-tools` ⋯ 32×32, 늘 보임(이름 「도움말 · 설정」). 한때 ⌘K 로만 옮겼다가 2026-11-23 되살렸다: 입구 이름이 「찾기」라 초보가 도움말·AI 설정을 못 찾았다(editor-main-ui-vqa 6번). 항목 = `menu-help` ▸ · `menu-language` ▸ · `topbar-ai-settings`(이름에 연결 상태: 「AI 설정 · … 로그인 필요」) | ⋯ |
| ⌘K 만 | 세계관 `open-world` · 음악 `open-audio` · 찾기 `open-map-event-search` · 랜덤 전투 `topbar-battle-test` · AI 스튜디오 `topbar-ai-studio` · 패널 보기 `workspace-panels-button-<pane>` · 저장 기록 `commit-history-toggle` · 편집 이름 `topbar-identity` · 전체화면 `window-fullscreen` · 명령 팔레트 칩(Ctrl+K 자체) | 팔레트 행 testid `command-palette-item-command-<id>` |
| 뺌 | `topbar-save-status` 실패 칩 · `studio-status-strip` 상태 줄 · `ai-connection-chip` | 저장 글자·캔버스·⋯ 항목 이름이 같은 정보를 말한다 |

그리드는 `1fr auto 1fr` — 가운데 분절이 바 한가운데에 서고, 한쪽이 길면 비켜 선다. 폭 경계 미디어 쿼리(1559/1439/1119px)는
걷었고 `topbarFit.ts` 단계가 바뀌었다: **1 맵 이름 → 2 자료집·소재·조수 글자 → 3 상품 이름 글자 → 4 가로 밀기.**
오른쪽 묶음은 `justify-content:flex-end` 대신 첫 자식 `margin-left:auto` 로 붙인다 — flex-end 는 넘친 내용을 왼쪽으로 흘려
`scrollWidth` 가 넘침을 못 봤다(영어 1024 에서 자료집이 레이어 분절 위에 그려짐 실측). `window-controls.css` 는 여백 사본만 둔다.
AI 설정 모달을 ⋯ 항목에서 열면 닫을 때 초점은 ⋯ 단추로 돌아간다(`aiModalFocus.ts`). e2e 는 `test/e2e/topbarNavigation.ts`
(`runPaletteCommand`·`clickMoreMenuItem`·`openTopbarAiSettings`·`openHelpMenu`)로 새 길을 지난다.

**개편안 4단계 — 캔버스 도구 알약 (2026-11-04, 시안 `mock-editor-*.png`, 3단계와 같은 사용자 결정):**
캔버스 위에 떠 있는 것은 **가운데 위 알약 하나**다 — `src/editor/panels/canvasToolPill.ts` `renderCanvasToolPill`.
컨테이너는 여전히 `.canvas-toolbar`(`editor-zoom-controls`)라 AI 스튜디오 머리띠가 같은 노드를 입양하고(배율만 보인다),
`editorZoomToolbar.ts` `renderCanvasToolbar` 는 알약에 위임한다. 옛 오른쪽 위 막대는 `renderRetiredCanvasToolbar` 로 남겨 두었다(마운트 안 함).
상태는 `editorState` 하나 — 도구 단추는 `selectTileTool`/`selectMapModeTool` 을 불러 단축키와 같은 전이를 탄다. `editor.ts` 의
editorState 구독은 제자리 동기화 분기보다 **먼저** 알약을 맞춘다(입력 키 `배율|도구|붓 모양|레이어|구역 그리기|되돌리기` 가 같으면 DOM 그대로).
되돌리기 가능 여부는 `MAP_EDIT_HISTORY_EVENT` 로 따로 맞춘다(스트로크 중에는 손을 뗄 때 한 번).

| 자리 | 컨트롤(testid) | 집 |
|---|---|---|
| 알약 | `tool-paint` 칠하기(B) · `tool-rect` 사각형으로 칠하기(paintShape rect) · `tool-fill` 채우기(G) · `tool-pan` 화면 밀기(Space) | 묶음 — 왼쪽 도구 줄에서 왔다. 왼쪽 줄의 같은 두 단추는 `palette-tool-paint`/`palette-tool-fill` 로 물러났다(한 화면 같은 testid 둘 금지). 왼쪽 줄 자체는 왼쪽 열 재구성 레인(`rpg-zzu-ui-leftcol`)이 접는다 |
| 알약 | 구분선 뒤 `canvas-tool-undo` 되돌리기(`runUndoWithFeedback`, 단축키와 같은 토스트). 다시실행은 Ctrl+Shift+Z | 묶음 |
| 알약 | 「200%」 `editor-zoom-stepper` → 팝오버 `editor-zoom-menu`(첫 줄 − `editor-zoom-prev` · + `editor-zoom-next`, 아래 `editor-zoom-<n>`). Escape·바깥 누름으로 닫히고 바깥 누름은 칠하지 않는다 | 그대로(모양만) |
| 캔버스 왼쪽 아래 | `canvas-status` 옛은 글자 「x 18 · y 12 · 바닥 레이어」. 좌표는 숨은 `cursor-position` 진단 노드를 MutationObserver 로 따라간다(좌표 조각 `translate=no`, 레이어 조각은 DOM 번역) | 새로 |
| ⌘K 만 | `walk-encounter-list-open` 걷기 전투 · `map-location-layer-toggle` 구역 그리기 · `map-background-preview-toggle` 맵 배경 미리보기 · `editor-grid-toggle` 격자 · `map-screenshot` 현재 맵 PNG · `canvas-ai-create/polish/inspect/ask` · `authoring-journey-toggle` 저작 진행(`OPEN_AUTHORING_JOURNEY_EVENT`) · `ai-suggestion-peek` 살펴볼 것(`OPEN_AI_SUGGESTIONS_EVENT`, 조수 패널 머리 단추도 같은 팝오버) · `tool-pan` | `commandRegistry.ts` `CANVAS_MOVED_COMMANDS`, 행 testid `command-palette-item-command-<id>` |
| 벌 | 캔버스 위 「더 보기 ⋯」(`editor-canvas-toolbar-expand`)와 넘침 판 | 알약에 넘칠 단추가 없다. 격자·PNG 는 ⌘K |

지우기·영역 선택·타일 집기는 알약에 없다 — 단축키 E·V·I 와 ⌘K 「도구: …」. 이벤트 레이어에서는 타일 도구 넷을 숨기고 되돌리기·배율만 남는다.
위치는 `map/from-shell-figma-editor-11-canvas-toolbar-uxc.css`(left 50% · top 16px · translateX), 모양은 `map/canvas-tool-pill.css`.
조수 도크가 오버레이로 캔버스를 덮으면(≤999px) 알약은 덮이지 않은 폭의 가운데로 옮긴다(`32-ai-workspace.css`).

Ctrl+K: `workspace-density-*`·`workspace-preset-*` 명령 삭제, `editor-ui-mode-*`(옛 밀도 낱말은 keywords)·`open-audio`·`open-map-event-search`·`save-project` 추가.

회귀 단정: `test/studioBarActions.test.ts`(집 하나·중복 testid 0·오른쪽 순서·⋯ 항목·가운데 분절·저장 글자·프로젝트 이름), `test/authoringTasks.test.ts`(프리셋 결합 해제). e2e 는 `toolbar-database`·`mode-play` 계약을 유지하고 삭제 표면을 쓰던 스펙 18개를 새 집으로 고쳤다. 보고서 `docs/2026-09-03-studio-bar.md`.

## 타일 칠하기 중 UI 구독자 (2026-09-30, 렉 수정 D)

타일 붓·높이 붓은 표본마다 `{scope:"map", cells}`/`{relief:true}` 를 emit 한다. 구독자는 이 통지를 **거르거나 붓을 뗄 때까지 미룬다**.

- 도구줄(`renderCanvasToolbar`)·저작 여정 띠·맵 잠금 배너: 상태 요약 키가 같고 DOM 자식이 그대로면 다시 만들지 않는다
  (`editorZoomToolbar.ts` 컨테이너별 WeakMap 메모, `editor.ts` `journeyRenderKey`·배너 메모). 여정 띠는 cells/relief 통지에서
  `runWhenPointerReleased` 로 붓을 뗀 뒤 한 번만 그린다(칸이 바뀌면 길·입구 판정이 달라지므로 버리지 않고 미룬다).
- `aiChatPanel.ts` 컨텍스트 store 구독: cells/relief 통지의 UI 갱신(제안 칩·스튜디오 셸 감시)을 붓을 뗀 뒤로 미룬다. 그 외 통지는 즉시.
- `mapHistoryPanel.ts`: 자동 마운트 store 구독이 cells/relief 를 거른다. 작업 기록 창의 `MAP_EDIT_HISTORY_EVENT` 리스너는
  접혀 있으면(`details.open===false`) 목록을 안 만들고 펼칠 때 한 번 맞추며, 한 번 문서에 붙었다가 떨어진 창은 첫 이벤트에서 스스로 뗀다
  (가짜 DOM 테스트는 `isConnected`/`open` 이 undefined 라 `=== true/false` 로만 판정한다).
- `aiActivityMedia.ts`: 전역 `document.body` MutationObserver 는 추적 이미지가 있을 때만 켜고 비면 끊는다(`disposeActivityImageObserver`).
- 실측(100×100 신규 프로젝트, 60표본 드래그, `verify-shots/editor-lag-fix/D/probe.mjs`): DOM 변이 1095 → 269, 도구줄 594 → 0, 배너 22 → 0, 여정 44 → 2.
  프레임·긴 태스크 합은 소프트웨어 렌더·다른 에이전트 부하 잡음 안에서 변화 없음(store 복제·저장 표시·팔레트가 남은 몫).
- `EditScene.update()` 는 이미 무변화 프레임 게이트(nav 키·뷰포트 서명·청크 키)가 있어 손대지 않았다.

## 맵·레이어 전환 UI 비용 (2026-09-30, 렉 수정 I)

- **DOM 변이 한 번 = 스타일 재계산 한 번이다. 같은 값을 다시 쓰는 것도 변이다.** 맵 전환마다 불리는 UI 갱신은 마지막으로 바른 값을 기억해
  같으면 손대지 않는다(속성·style·자식 목록 모두). 선례: `editor.ts` 저장 배너 메모·여정 띠 `fullKey`(store 버전 토큰 + 범위 키),
  `aiChatResizeChrome.ts` `appliedWidthVar`·`setAttrIfChanged`·`mountHandle`(이미 마지막 자식이면 remove/append 안 함),
  `aiChatPanel.ts` `refreshContextChips` 원소 비교·`syncRailContext` 맵 이름 메모. 가짜 DOM 테스트는 `lastChild` 가 없다 — `undefined !== handle` 이라 옛 경로로 떨어져 안전하다.
- **`aiChatPanel` 구독자는 `applyAssistantViewPolicy()` 를 `currentMapId` 가 바뀔 때만 부른다.** 이 함수가 `syncCommandBarClearance` 의 강제 레이아웃 읽기를 부른다.
- **레이어 전환은 탑바를 다시 짓지 않는다.** `menu.ts` 레이어 스위처 구독자는 `paintedKey` 로 `is-active`·`aria-current`·`tabIndex` 만 제자리에서 바꾼다.
  `app/mode.ts` 의 editorState 구독자는 편집 모드가 아니거나 좌측 레이어 스위처가 있으면 `renderTopbar()` 를 부르지 않는다.
- **`:has(.is-active)` 조상 규칙 금지.** 맵 목록 필터의 `:not(:has(.is-active))` 를 정적 클래스 `has-active-facet` 로 바꿨다(`mapList.ts`, `map-panel.modern.css`).
  자손의 클래스 토글이 조상 전체 스타일 무효화를 부르기 때문이다.
- **숨겨 둔 자료집 창은 `content-visibility: hidden`** (`02-chat-dock.css`, `.database-modal-backdrop.is-parked`). 이 창은 자손 3796개로 문서에 남아 있고,
  `:has` 규칙 318개(자료집·이벤트 편집기)가 걸려 있어 어떤 DOM 변이든 스타일 재계산을 33ms 까지 키웠다(→ 8ms). 이 창을 펼치는 코드는 `is-parked` 를 떼므로 화면은 같다.
- 실측(신규 프로젝트, 같은 타일셋 맵 왕복, 부하 7~12 잡음): 맵 전환 ≈220ms → 중앙 107ms, 레이어 전환 155ms → 90~95ms(72~121).
  레이어 전환의 남은 몫은 Phaser 다시 그리기·래스터다(스타일 재계산 0.4ms/회, JS ≈15ms/회). 증거: `verify-shots/editor-lag-fix/I/`.
- 남은 후보: 빈 자료집 창 자체를 지연 생성(자손 3796개 제거), 318개 `:has` 규칙의 범위 좁히기.
  `warmApplyCaches`/`warmRoundtripCheck` 는 이미 `requestIdleCallback` 뒤라 맵 전환 경로에 없다. `tileSimilarityContext` 는 팔레트 미리보기 패널(선택 시)에서만 불려 맵 전환 경로가 아니다.
