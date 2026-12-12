# 높이 지형(relief) — 편집기·런타임 지도 (2026-10-01 통합)

태양 방향·고도에 따른 지형/집 그림자(기본 off)는 [sunlight-shadows.md](sunlight-shadows.md).
높이/통행 데이터와 별도의 수신 마스크를 editor/player/AI 이미지에 적용한다.

2026-10-04 조수 재편집: 기존 feature의 ID로 부분 설정을 바꾸면 높이·시드·점·수위·평탄화 등 생략한 설정을 유지한다. 높이 ops는 잠금 칸과 집터/문 앞의 평탄성을 보호하며, 일반 지형 계획기도 구조물 전체 사각형을 피한다. 조립 집의 지붕 변경은 동일 roof 계획의 재실행과 네 층 화소 일치로 검증한다. 실제 조수 수정·SQLite 재로드·에디터 근거는 `verify-shots/terrain-ai-edit/SUMMARY.md`.

`map.relief`(단·경사로·벽면 장식·양식)를 **한 렌더러**(`src/project/relief/render.ts`)가 그리고, 편집기(`EditScene`)와 게임(`PlayScene`)이
같은 들림 표(`screen.ts`)로 타일·캐릭터를 올린다. 저장 필드 모양과 렌더러 r2/r3 변경 이력은 [runtime-project-schema.md](runtime-project-schema.md) 「높이 지형」,
편집기 붓 경로는 [editor-pre-edit-routing.md](editor-pre-edit-routing.md) 「지형 도구」, 조수 도구는 [editor-ai-tools.md](editor-ai-tools.md) 「절벽 지형 도구」.

## 파일 지도

| 층 | 파일 | 하는 일 |
|---|---|---|
| 데이터 | `relief/types.ts` | `ReliefData{levels, ramps?, wallDecor?, style?}`, 격자 변환 |
| 편집 | `relief/edit.ts` | `normalizeRelief`(불러오기·0~9 경사로), `resizeRelief`, `brushRelief`(main 의 8방식), `carryReliefExtras`(조수 도구가 경사로·장식·양식을 잇는다) |
| 걷기 | `relief/walk.ts` | `reliefAllowsStep`(단 차·유효 층계참·옆구리), `reliefSlopes`(완전한 축 방향 통로만 병합), `invalidateReliefSlopes`, `reliefBridgeMask`, `hasRelief` |
| 들림 | `relief/screen.ts` | `reliefLiftField`/`cellLift`/`pointLift`(타일 중심), `footLift`(물리 발 좌표), `reliefPickPoint`(보이는 윗면/벽 화소), `reliefRenderOptions`, `reliefSignature`, `reliefRowStrips`, `reliefTileSlotChangedCells` |
| 원본 바닥 | `editor/reliefGroundSurface.ts` · `mapTileDrawCore.ts` | 현재 칩셋의 하층·겹침·2층·그림자·autotile을 16px 셀로 합성해 윗면/경사로에 투영. 작은 셀 캐시와 셀 서명으로 부분 갱신 |
| 그림 | `relief/render.ts` · `styles.ts` · `rampArt.json` | 절벽·경사로·계단·다리 판 그리기, 양식(`RELIEF_STYLES`, 칩셋 id → 양식 `reliefStyleForTileset`), 경사로 도트. `window` 옵션(잘라 낸 격자를 절대 좌표 무늬로 굽기), `reliefPadPx`(굽지 않고 pad 계산) |
| 부분 굽기 | `relief/window.ts` | `reliefGrids`(다듬은·깎은 높이, relief·단 서명마다 한 번), `planReliefPatch`(바뀐 칸 → 창·덮어쓸 사각형, pad 가 바뀌면 버퍼 밀기 + 맨 위 띠), `applyReliefPatch`. 전체 굽기와 화소 일치를 `scripts/check-relief-window.mts` 가 확인한다(페이지판은 `scripts/check-relief-pages.mts`) |
| 띠 텍스처 | `player/reliefStrips.ts` | 그림을 줄마다 윗면(under)·벽(over) 띠로 잘라 페이지 텍스처 몇 장에 쌓는다(런타임). `reliefFieldOf` 는 「높이가 있는가」를 relief 객체마다 한 번만 잰다 |
| 편집기 띠 | `editor/reliefLiveStrips.ts` · `relief/paged.ts` | 화면 주변 땅 좌표 페이지를 보존하고 붓질/팬에 필요한 페이지만 굽는다. (줄, 윗면/벽, 256px 열 묶음) 텍스처의 바뀐 상자만 올린다 |
| 런타임 | `player/playSceneRelief.ts` | 띠·벽면 장식 배치, depth 규칙, 캐릭터 들림(`installReliefSpriteLift`), 카메라 위 확장(`reliefTopOverhangPx`) |
| 런타임 연결 | `playSceneMapRuntime.ts` | `renderTiles` 가 `renderReliefLayer` 를 먼저 부르고, `placeMapTileImage`·`renderShadow` 가 들린 칸 타일을 올린다. 타일 서명(`reliefSignature`)에 relief 가 들어간다 |
| 편집기 연결 | `EditScene.ts` · `editSceneRender.ts` · `editSceneEventMarkers.ts` | 절벽 컨테이너(`reliefLayer`)에 띠와 들린 하층 타일을 줄 depth 로 섞는다. 이벤트 그림은 이벤트 레이어에서만, 들림만큼 올린다 |
| 통행 | `project/collision.ts` | `canMove` 마지막 조건 `reliefAllowsStep` (→ `canMoveFootprint`·도달성·NPC 길찾기가 모두 이걸 지난다) |
| 크기 변경 | `project/mapLayers.ts` | 복제·`remapExtraLayers` 가 `ramps`·`wallDecor`·`style` 을 같이 옮긴다 |

## depth 규칙(런타임, `playSceneRelief.ts` 머리말)

맵 줄 Y 의 모든 것은 그 줄에 발을 둔 same 캐릭터 바로 밑에 모인다:
윗면 띠(-0.5) < 들린 하층 타일(-0.4) < 들린 그림자(-0.38) < 들린 ○ 상층(-0.35) < 벽 띠(-0.3) < 벽면 장식(-0.29) < 캐릭터(0).
그래서 줄 Y 의 절벽은 북쪽 줄 캐릭터를 가리고 남쪽 줄 캐릭터에게는 가려진다. ★ 수관(`alwaysAbove`)과 솔리드 × 상층은 제자리(컨테이너·원래 depth).
편집기는 같은 순서를 `Y × EDIT_RELIEF_ROW_DEPTH(10) + 줄 안 순서(윗면 0 < 타일 1~3 < 벽 7 < 장식 8)` 로 쓴다.

캐릭터 들림은 **그리는 프레임에만** 얹는다(`postupdate` 에서 올리고 `render` 에서 되돌림). `sprite.y` 는 접지선이라 depth·`Math.floor(y/칸)` 역산·트윈이 그대로 맞는다.
말풍선·이모트·위치 칩은 `spriteReliefLiftPx` 만큼 올려 머리 위에 붙인다.

**이동 중 바닥 가림 수정(2026-10-04):** 바닥 띠의 depth는 칸 남쪽 끝이다. same 캐릭터의 연속 발 y를 그대로 depth로 쓰면
자기 바닥보다 뒤로 가서 하반신이 지워진다. 그리는 동안만 발이 속한 줄(`ceil(y/칸−epsilon)−1`)의 띠 위로 정렬하고
같은 줄 캐릭터 사이의 발 y 순서는 작은 소수로 유지한다. `above` 우선순위는 그대로다. below·체공 그림자도 같은 주인 줄에
맞추며, 들림 0인 아랫땅도 실제 바닥 띠가 있으므로 정렬한다. 렌더 후 y와 depth를 함께 되돌린다. 남쪽의 높은 지형은 계속 캐릭터를 가린다.

## UX2 페이지 보존 · 부분 굽기 · 컬링 (2026-10-04 · 10-07)

- **페이지 보존 (`reliefLiveStrips.ts` · `relief/paged.ts`):** 256×256 페이지를 화면과 한 페이지 여유 범위에 보존한다(페이지 y = `화면 raster y − pad`, 무늬 원점 `PATTERN_BIAS` 는 땅 기준). 최고 단 변경은 논리적 원점만 바꾸며 기존 페이지 배열을 밀거나 복사하지 않는다.
- **창 단위 부분 덮어쓰기 (2026-10-07):** 같은 `pad` 에서는 `planReliefPatch` 의 `ReliefWindowPlan` 을 창마다 한 번만 굽고 걸친 페이지에 정확한 사각형만 덮어쓴다(`patch`). `pad` 가 바뀐 표본만 같은 줄 띠끼리 `paintBand` 로 통째 굽는다. 바닥 표면(`reliefGroundSurface.ts`)은 제자리 수정되므로 `reliefLiveStrips` 가 직전 `cells` 사본을 들고 있어 바뀐 칸 둘레만 창으로 잡는다.
- **서명·캐시:** `reliefSignature` 는 내용 검사를 생략하지 않는다. 편집기 읽기는 `prepareReliefRead`·`reliefReadSignature` 로 `store.getVersionToken()` 세대당 한 번만 해시한다(얕은 초안이 공유한 relief 는 연결을 풀어 제자리 변경을 감지). 쓰기 도우미는 `invalidateReliefRevision`/`invalidateReliefSlopes` 를 호출한다. lower/2층/그림자 변경만 ground 서명을 갱신하며, relief/upper-only 변경은 ground 를 재사용한다.
- **컬링·변경 통지:** `playSceneTileCulling` 은 destroy 이벤트 시 즉시 dense swap-remove 하고 마지막 자식이 제거된 빈 청크를 파괴한다. 조수 구독용으로 `commitReliefEdit` 은 잠금 복원 뒤 원시 변경 칸을 `ReliefCellChange.reliefCells` 로 통지한다(`[]` = 변경 없음, 부재 = 전체 변경).
- **진단·회귀:** `__oprnEditReliefStats()` (mode·backing·culling·bakes), `__oprnEditReliefRebuild()` (96×96 이하 full 비교), `scripts/check-relief-pages.mts`, `test/reliefUx2Contracts.test.ts`, `test/reliefUx2Residents.test.ts`.

## 맵 위 여백 채움 · 매끈한 경사로 테두리 없음 (2026-10-11)

- **위 여백 채움 (`render.ts`):** 맵 북쪽 끝(0번 줄)에 대지가 있을 때 옆 낮은 열 위에 검은 띠(`reliefTopOverhangPx`)가 생기지 않도록, 0번 줄을 담은 굽기(`oy = 0`)는 첫 패스 뒤 빈 화소를 그 열의 0번 줄 바닥 **윗 절반(py 0..7) 거울 반복**으로 위로 잇는다(하단 그늘 조각이 올라오는 것을 방지; 그늘 판정은 `padFill` 로 py=0 사용). 부분 굽기(`planReliefPatch`)는 0번 줄에 닿으면 덮어쓸 사각형을 `y0 = 0` 부터 잡는다. 투명 바닥 모드(`transparentGround`)에서는 0단 열 채움이 투명 유지.
- **매끈한 경사로 테두리 없음:** 경사로(코드 1~4, `steps` 없음) 면 화소는 북·동·서 외곽선(OUT_G)·안쪽 밝은 턱·눈 처마를 받지 않는다(원본 바닥이 그대로 보이고 옆 절벽 띠만 제자리에서 끝남). 계단(코드 5~8)·판 계단(`carvedStairs`)·다리·절벽·둑은 불변. 남북 경사로 무늬는 세로로 늘인다.
- **검증:** `scripts/check-relief-window.mts` · `check-relief-pages.mts`, 출하 플레이어 시나리오 `scripts/qa/runtime/relief-village-fixture.mts` + `relief-village.scenario.mjs`.

## 뒤 비탈 — 언덕 뒤쪽을 면으로 (2026-11-14)

오너: 「근데 언덕의 위를 표시하지는 못하는거냐 ? 이게 좀 아쉬운데... 위쪽 경사는 잘 구현하질 않네」. 남쪽을 보는 절벽 면만 28px 로 그려지고
뒤(북쪽으로 내려가는 면)는 흙 둑 2~3줄이라, 언덕이 「앞만 잘린 판」으로 읽혔다. 코드 지형 「언덕 위 마을」(seed 11)은 가장자리 칸이
남향 69 · 북향 65 · 동서 67 — 셋 중 둘이 선이었다.

- **`ReliefRim.back`(`styles.ts`)**: 북쪽 가장자리 뒤 낮은 땅 `back` px 를 흙 둑 대신 **그 땅의 그늘 비탈**로 칠한다(`render.ts` 턱 패스).
  마루 바로 뒤 2줄은 짙게(윗면 램프 1), 다음 3줄은 한 단 옅게(램프 2, 넷에 하나 짙은 점), 다음 4줄은 바둑판, 마지막 3줄은 넷에 하나.
  원본 바닥이 있으면(`opt.ground`) 그 화소를 `NATIVE_EDGE_LIGHT` 로 어둡게 한 것이라 길·물가 위에서도 그 재질의 그늘로 보인다.
  값을 키운 흙 띠(`side: 12`)는 언덕을 두른 테두리로 읽혀 쓰지 않았다.
- **주인 칸은 낮은 땅 그대로다.** 턱 패스의 다른 화소는 주인 줄을 윗단으로 옮기지만(`owner`), 뒤 비탈은 옮기지 않는다 — 옮기면 언덕 뒤에 선
  캐릭터의 발 12px 가 윗단 줄 띠에 덮이고, 그 자리를 누르면 윗단 칸이 집힌다. `kind`·`lev` 도 낮은 땅 윗면 그대로다. 맵 밖 빈 화소에는 그리지 않는다.
- **켠 양식**: `grass-steps` 와 바닥 재질 변형 다섯(`grass-steps@ground-*`) — 버들항 강가·포구 마을. 나머지 32양식은 한 바이트도 안 바뀐다
  (양식마다 같은 지형의 rgba·src·kind·edge 해시 전/후 비교: 76 중 12만 다름). `snow-steps`·`sand-steps` 는 켜 봤으나 눈·모래 위에서
  회색 얼룩 띠로 읽혀 껐다 — 그 둘은 색을 따로 정해야 한다.
- **부분 굽기**: 무늬 주기 4 는 칸 폭 16 의 약수라 창 좌표로 읽어도 전체 그림과 같다. `back` 은 `window.ts` `REACH`(24) 안이어야 한다(20 이하).
- **같이 고친 것 — `planReliefPatch` 창 높이(`window.ts`)**: 가장 높은 땅을 낮추는 붓질(pad 가 줄어든다)에서 창 위 끝을 새 pad 로만 잘라,
  옛 그림에서 옛 최고 단까지 들려 있던 화소가 창 밖에 남았다(6단 둔덕 하나를 3단으로 → 960화소 불일치, 양식 무관, main 에서도 재현).
  `Math.max(pad, image.pad)` 로 자른다. `check-relief-window.mts` 는 양식을 39가지 중에서 뽑아 이 장면을 드물게만 만났다.
- **남은 것**: 동·서(옆) 가장자리는 여전히 선이다(2026-09-29 「동쪽이랑 서쪽은 없는 게 나은 것 같다」 결정 그대로). 마을 생성기는 땅을 북쪽으로만
  올려 꼭대기가 맵 안에 있는 언덕을 잘 내지 않는다(`beodeulTerrainGen.ts` `toward0`) — 뒤가 선으로만 그려지던 때의 회피라 다시 볼 수 있다.
- 다시 찍기(모델 없음): `bun scripts/qa/village-code-terrain-probe.mts --out <dir> --only 2,3,5`. 확인:
  `scripts/check-relief-window.mts`·`check-relief-pages.mts`, 시험 `test/projectReliefSuite.test.ts` (`reliefStyle`·`reliefWindow`).

## 절벽 모습 — 자연 면 · 단 높이 · 굽은 절벽 줄 · 뒤 비탈 둑 (2026-11-14 · 11-15)

- **자연 면 (`ReliefStyleSpec.natural`, `render.ts` `natural*`):** 절벽 면을 16px 반복 무늬 대신 절대 좌표의 `nmix` 해시·값 잡음으로 화소마다 생성한다(`boulders`·`strata`·`ledges`·`ribs`·`rock`). 풀 처마(3~6px, `rock` 은 갓돌), 처마 밑 2줄 그늘, 발치 3줄 짙음.
- **양식 여섯 (`RELIEF_STYLES`):** `cliff-earth` · `cliff-strata` · `cliff-rubble` · `cliff-ledge` · `cliff-crag` · `cliff-rock`. 모두 `rampArtOf: "grass-steps"`(버들항 돌계단 조각), `topTone`·`castShadow`·뒤 비탈 8~12px. 바닥 재질 변형(`cliff-rock@ground-sand`)은 `reliefStyleSpec` 이 동적 합성한다.
- **회색 벽돌 계단 제거:** `stoneStairs` 독립 돌 팔레트 경로를 제거했다. 기존 17양식은 `carvedStairs`(제 벽 재질로 판 계단)로, 양식 없는 맵은 비탈 + 칩셋 돌계단 조각으로 그린다.
- **게임 겉모습 (`assets/beodeulLooks.json` `parts.cliff` · `tiledata/beodeul-looks/spec.json`):** 각 게임이 `style`·`step`(2단일 때 단 차 2칸)·`lone`(외딴 단: `earth`/`rubble`/`ledge` 2칸, `strata`/`crag`/`rock` 3칸)·`straight`(4칸)을 갖는다(`tilesetLookReliefStyle`, `villageCliffHabit`). 겉모습이 없는 옛 게임/편집은 기존 동작 유지.
- **굽은 절벽 줄 (`scallopTierEdges`):** 마을을 다 지은 뒤(`beodeulVillage.ts` 문 앞 도달 직전) 길·광장·집 둘레·계단·울타리·물 둘레·산 숲을 잠그고, `straight` 칸보다 긴 직선 절벽을 2~4칸 폭 굽이로 끊는다(매 굽이마다 입구 BFS 도달을 확인해 끊기면 되돌림). 그림 도안(`given`) 땅에는 적용하지 않는다.
- **언덕 뒤 가려지는 칸 (`beodeulVillage.ts` `hiddenBehind`):** 남쪽 k줄째 칸이 D칸 높을 때 `D ≥ k + 1` 이면 주인공(24×32)이 온몸 가려진다. 게임 절벽 습관으로 만든 땅에서는 온몸 가려지는 칸을 `남쪽 높이 − k` 로 올려 계단 없는 층층 둑으로 막는다(길·광장·문 앞·집·물·계단 열 제외, 도달 끊기면 되돌림; 결과 `hillBehind { raised, open, road }`, 나무·덤불로 막는 방식은 폐기).
- **폭포·면 좌표 계약:** 절벽 면은 `kind = 1`, 단 차 n칸의 면 높이는 `n × 16px`(화면 y `py + pad − 윗단×16 + 1`), 주인 줄은 윗단 칸 줄이다. `beodeulWater.ts` `hangBeodeulWaterfalls` 가 단 차만큼 폭포를 건다.
- **확인:** `scripts/check-relief-window.mts`·`check-relief-pages.mts`, `scripts/qa/runtime/hill-behind.scenario.mjs`, `scripts/qa/village-code-terrain-probe.mts`, 시험 `test/projectReliefSuite.test.ts` (`reliefStyle`) · `test/editorToolsSuite2.test.ts` (`tilesetLook`·`beodeulTerrainCliffHabit`).

## 지형 설치 확장 (2026-10-03)

[지형 설치 도구](terrain-placement-tools.md)가 현재 계약이다. 네 방향 경사로 폭 2/4/6, 두 둑 클릭 다리,
밀도 군집·선택·이동·복원, 높이를 유지하는 표면 붓, 강 붓, 시작점 통행 미리보기를 실제 막대에 연결했다.

## 기본 도구 6개와 용어 (2026-11-22, terrain-ux)

처음 쓰는 사람이 설명 없이 고르도록 패널 맨 위에 일상어 도구 여섯을 둔다(`reliefToolbar.ts` `MAIN_TOOLS`, testid `terrain-main-*`).
이 낱말이 편집기·조수 도구 설명·위키의 표준 용어다.

| 도구 | 하는 일 | 내부 |
|---|---|---|
| 땅 올리기 | 끌면 처음 누른 칸보다 한 층 높게(물→낮은 땅→높은 땅→더 높은 땅). 한 획 안은 같은 높이라 윗면이 평평하다. 오른쪽 버튼 = 땅 내리기 | `terrainLandStep: "raise"`, `landStepTarget` |
| 땅 내리기 | 한 층 낮게(낮은 땅에서 멈춘다) | `terrainLandStep: "lower"` |
| 물 | 땅 칸 물과 같다 | `terrainLand: "water"` |
| 길 | 끌고 놓으면 길(설계 길 도구) | `terrainBrush: "road"` |
| 숲 | 누를 때마다 나무 무리(첫 나무 지형지물 + 군집) | `reliefDoodad` = 나무 탭 첫 항목 |
| 지우개 | 평평한 풀밭(낮은 땅, 물 마름) | `terrainLand: 0` |

이름은 하나다: 탭·패널 제목 모두 「지형」(옛 「지형 붓」「지형 편집」 폐기). 세부 도구 이름: 높이 붓(옛 높낮이), 바닥 칠(옛 표면),
나무 고르기(옛 군집 선택), 길(옛 도로), 경사로·다리(옛 기물 선택), 높이 붓의 올리기·내리기(옛 높이 올리기·내리기).

- **붓 크기 한 체계:** 1·3·5·7칸(+사각형) 하나가 땅 붓(`terrainLandSize`), 길·강·바닥 칠 폭(`terrainWidth`), 높이 붓·나무 반지름(`reliefRoughSize` 1·3→S, 5→M, 7→L)을 함께 정한다(`brushSizePatch`). 기본 3칸. `[` `]` 는 어느 도구에서나 이 값을 바꾼다. 옛 S/M/L/XL 줄과 폭 select(`relief-size-*`, `terrain-width`)는 없었다.
- **커서 미리보기:** 땅 붓 칸을 놓일 땅 색(물 파랑·낮은 땅 풀·높은 땅 흙…)으로 칠한다. 땅 올리기·내리기는 커서 칸 기준 목표. 길은 끌기 전에도 폭 사각형을 보인다(`editSceneHoverPreview.ts`).
- **패널 배치:** 도구 6개 → 붓 크기 → 경사로 붙이기 → 통행 보기(범례 상시: 걸어서 닿음 / 못 닿음) → 「고급」 접힘(`terrain-advanced`: 땅 높이 고르기, 높이 붓 8종, 바닥 칠, 절벽 모양, 집·설계·광원, 땅 모양 잠금). 바닥 칠의 재질은 「옵션」 뒤가 아니라 도구를 고르면 바로 보인다.
- **한 번에(프리셋 붓):** 「언덕 하나」(누른 곳 7×5 높은 땅 + 남쪽 발치 폭 2 경사로, 맵 끝이면 북쪽), 「강 하나」(누른 칸을 지나 위→아래 폭 2 물, 다리 폭과 같다), 「오솔길」(누른 줄을 따라 왼→오른 폭 1 흙길, 물 칸은 건너뜀). 고르고 맵을 한 번 누른다. 되돌리기 한 번, Esc 로 그만. 칸 계산은 `src/editor/terrainPresets.ts` 순수 함수라 커서 미리보기와 같은 칸을 쓴다. 상태 `terrainPreset`.
- **처음 쓰기 안내:** 패널 맨 위 작은 카드(`terrain-first-guide`) — 1 땅 올리기 고르기 2 맵에서 끌기 3 경사로 붙이기, 틀리면 Ctrl+Z. 「알겠어요」로 닫으면 `localStorage oprn.terrainGuide.v1` 에 기록해 다시 안 뜬다. 화면을 덮는 코치 마크가 아니라 패널 안 글이다(편집기 자동 코치 마크 제외 결정과 어긋나지 않게). 지형 도움말·조수 도구 설명(`sculpt_relief`, `place_terrain_ramp`)도 같은 용어를 쓴다.
- **땅 모양 잠금 (조수만):** 문구가 실제 범위를 말한다. 조수(AI) 쓰기만 막고 사람 붓·타일은 열려 있다(아래 「틀 고정」).
- 지형 도구를 쥐고 있을 때는 맵 테두리 띠 끌기(맵 크기 늘리기)가 획을 가로채지 않는다(`EditScene.mapEdgeAxesAt`). 크기는 타일 그리기에서 늘린다.

## 땅 칸 팔레트 (2026-11-06, 스타크래프트식)

- 지형 패널 맨 위 「땅 칸」: 물(1)·낮은 땅 0단(2)·높은 땅 2단(3)·더 높은 땅 4단(4). 붓 1·3·5 정사각, 「사각형」(또는 Shift+끌기)은 두 모서리 사각형을 뗄 때 한 번에 쓴다. `[` `]` 크기, 오른쪽 버튼 = 낮은 땅. 지형 탭을 열면 이 붓(`terrainBrush: "land"`)이 기본이다.
- 코드 `src/editor/terrainLandBrush.ts` (`paintLandCells`). 높이는 `commitReliefEdit` 로 정확히 그 단으로 쓴다(노이즈·자라기·정리 없음). 절벽면·윗면 풀은 기존 렌더러·윗면 풀 규칙이 만든다.
- 물 칸은 물 타일·바닥 0단과 함께 `terrainDesign.waterDepth` 를 **늘** 기록한다(마른 땅까지 거리: 물가 1 = 얕은 물, 안쪽 2.. = 깊은 물). 물 위를 땅으로 칠하면 물 깊이가 0 이 되고 풀로 돌아온다. 잠긴 칸·경사로 칸은 건너뛴다.
- 실측(2026-11-06, 20×15 빈 맵): 10×8 고원+절벽 6조작 → 2, 호수 6 → 2. 테스트 `test/editorSuite8.test.ts` (`terrainLandBrush`).

## 물가·경사로 (2026-11-06)

- 땅 칸 「물」: 물 타일은 물 그룹 모양 다듬기를 하지 않아 돌 둑(운하) 대신 민 물로 남고, 둘레 한 칸(낮은 땅·빈 칸)을 칩셋의 모래 오토타일로 깔아 물가를 만든다(`terrainLandBrush.ts` `paintWaterCells`). 운하 둑은 「설계 → 호수」·「강」 붓에 남아 있다. 「강」 붓도 이제 물 깊이를 늘 기록한다(`terrainBrush.ts`).
- 경사로: 「경사로 붙이기」 뒤 절벽 발치를 눌러 끌면 끌린 길이(2~8)가 폭이고, 놓고 나면 경사로 도구가 풀린다(Esc 불필요, `TilePaintEngine.placeDraggedRamp`).
- 양식 없는 맵(기본 흙벽)은 `grass-steps` 경사로 그림을 쓴다(`screen.ts` `DEFAULT_RAMP_ART_STYLE`). 폭 4~8 조각은 폭 2·3 조각을 옆으로 잇는다(`cutPieces.ts` `widenedPiece`, 새 화소 없음).

## 틀 고정 (2026-11-06)

- 맵 단위 `terrainDesign.frameLock: true`. 땅 칸 팔레트 아래 「틀 고정」 버튼으로 켜고 끈다(되돌리기 한 번).
- 강제는 도구 실행기 확정 단계 한 곳(`toolRunner.ts` `runToolDefinition`, `terrainFrameViolations` in `src/project/terrainFrame.ts`). 조수(assistantRun)와 코딩 에이전트 호스트(`oprn-agent-host.mjs` → `runHeadlessToolWithProject`, assistantRun 없음) 모두 이 길을 지난다.
  - 틀 고정: 높이·경사로·물 깊이가 바뀐 칸이 하나라도 있으면 거부. 타일은 열려 있다.
  - 칸 잠금(`lockedCells`): 그 칸의 타일 4층·그림자·높이·경사로·물 무엇이든 바뀌면 거부. 예전에는 사람 붓 경로(`updateMapTiles`)에서만 되돌렸고 AI `fill_region` 은 60/60칸을 덮었다.
  - 틀이 있는 맵 지우기·크기 변경·잠금 풀기도 AI 쓰기에서는 거부. 사람 붓·되돌리기는 막지 않는다.
  - 거부는 조용한 되돌림이 아니다: `ok:false`, 이슈 코드 `terrain-frame-locked`, 메시지에 칸 좌표(최대 40곳).
- 실측: 3틀×3채우기×(조수/코딩 에이전트) 전 12/18 → 후 18/18 틀 칸 불변. 테스트 `test/terrainFrameLock.test.ts`.
- 화면 이름은 「땅 모양 잠금」(툴팁 「높이·절벽·물은 그대로, 위에 짓기만」). 데이터 필드는 `frameLock` 그대로.
- 선택 바 「마을」은 조수를 거치지 않고 선택 사각형 안에만 집·길을 직접 짓는다(`selectionVillage.ts` `planSelectionVillage`, 빠른 집 조립 `planQuickHouse` 재사용). 높이·경사로·물은 쓰지 않으므로 잠금이 켜져도 지어진다. 못 짓면 한 줄 이유와 한 번 누르는 탈출구(「여기만 잠금 풀고 짓기」 또는 「조수에게 맡기기」)를 토스트에 둔다. 빠른 집 조각이 없는 칩셋은 예전처럼 조수에게 넘긴다.
- 남은 일: 조수 도구 `lay_village_layout`·`author_beodeul_town` 은 여전히 맵 전체를 다시 깔아 잠긴 맵에서는 거부된다(모델은 거부 사유와 칸 좌표를 받는다).

## 발 접지·클릭·바닥 접합 수정 (2026-10-04)

- 경사로 표기의 연결 덩어리를 큰 사각형으로 채우지 않는다. 낮은 층계참 → 같은 방향/낮은 높이의 연속 칸 → 높은 층계참을 가진 통로만 인정한다. 나란한 통로도 시작/끝/높이가 같은 경우만 병합한다. 옆구리 진입, 다른 경사로로 가로질러 이동, 끊긴 경사 표기는 막는다.
- 캐릭터는 타일 중심 들림을 보간하지 않고 `footLift`로 실제 `sprite.x/y` 발 좌표의 연속 기하를 읽는다(벽면에 판 계단 `s.steps`는 디딤판 단차 점프를 유지하고, 정적 타일/사물은 `cellLift` 중심 좌표를 쓴다). 경사로 걸음은 `reliefStepMotion`(플레이어 `playSceneMovement.ts` · NPC `playSceneAutonomous.ts` → `playSceneRelief.ts spriteReliefStepMotion`)으로 3/4 화면 이동 거리(arc length)에 비례해 걸음 시간과 구간 진행률을 보정해 북향(2~5배 가속)·남향(0.33~0.67배 감속)·동서 진입/탈출 경계에서의 속도 튐을 없앤다. 클릭은 `camera.worldView`를 사용해 줌 원점을 보정하고, 작은 렌더 창의 화소 소유권(`reliefPickPoint`)으로 보이는 윗면을 고른다. 절벽 벽 클릭은 목표 칸이 아니다.
- `ReliefRenderOptions.ground`가 있으면 실제 원본 칩셋 바닥을 윗면·비탈·대각선 접점과 풀 턱에 투영한다. 바닥 없는 헤드리스 호출은 기존 절차적 팔레트가 대체한다. 원본 바닥의 kind=0 띠는 전부 under로 배치하며 하층/2층/그림자를 별도로 중복해서 그리지 않는다. 계단/다리 밑면의 전용 그림은 유지한다.
- 북·동·서 외곽선과 안쪽 턱은 실제 바닥 무늬에 지형 명암을 곱한다. 바깥 흙 둑은 `kind=1` 벽으로 분리해서 바닥 재질 투영에 지워지지 않는다.
  기본 흙벽도 `RELIEF_DEFAULT_RIM`의 북쪽 뒤 둑을 가진다. 재질 없이 그리는 `reliefPickPoint`도 같은 둑/벽 경계를 쓴다.
  지도 밖 여백에 걸친 둑은 윗단 주인 `src`를 받아 띠에 남는다.
  최상단 외곽선은 전체 그림 `sy+oy=0` 경계에서만 그리며 부분 창의 상단에 가짜 선을 만들지 않는다.
- 바닥 변경도 relief 부분 굽기를 예약하며 autotile 이웃까지 변경 창을 넓힌다. 미리보기 계획은 `copyRelief`와 수심 배열을 복사해 Undo·캐시를 보호하고, 배열을 직접 수정하는 도로 연결은 `invalidateReliefSlopes`를 호출한다.
- 재현·증거: `scripts/capture/inspect-terrain-seams.mts` · `capture-terrain-seams-runtime.mjs` · `capture-terrain-body-rims.mjs` (`verify-shots/terrain-seams/`, `verify-shots/terrain-body-rims/`). WebGL 하반신 가림 검증은 카메라 postrender 시점 view 로 비교한다.


## 편집기 높이 지형 위 타일 칠하기·선택·호버 좌표 일치 (2026-10-20)

높이 지형(`map.relief`)이 있는 맵에서 바닥·상위 타일과 그림은 `cellLift(field, x, y) × tileSize`만큼 위로 들려(`screenY = y − lift`) 그려지지만, 편집기 `EditScene.worldToTile`은 들림을 역산하지 않고 `Math.floor(worldY / tileSize)`를 그대로 돌려주어 고지대 윗면을 클릭하면 `lift`칸 북쪽(`y − lift`)에 칠해지고 호버·도형·붙여넣기 고스트도 땅바닥 줄에 남던 문제를 바로잡았다.

- `EditScene.worldToTile`: `map.relief`에 높이가 있으면 `prepareReliefRead(map)` 뒤 `reliefPickCell(map.relief, groundX, groundY)`로 커서 아래에 보이는 윗면/절벽 칸 `{ x, y, groundY }`를 돌려준다.
- `TilePaintEngine`: 일반 타일·스탬프·지우개·충돌·스포이트·이벤트 배치는 들림이 역산된 논리 칸 `(x, y)`에 적용하고, 높이 붓(`tool === "relief"`)만은 올리는 동안 같은 화면 자리에 머물러도 칸이 북쪽으로 튀지 않도록 원래 땅바닥 줄 `groundY`를 그대로 쓴다.
- `editSceneHoverPreview` · `DragOperationHandler` · `EditScene.renderPastePreviewGhost` · `editSceneRender`: 호버 프리뷰, 선/직사각형/타원 드래그 프리뷰, 클립보드 붙여넣기 고스트, 시작 위치·충돌 오버레이 모두 각 칸의 `cellLift(lift, x, y) × tileSize`만큼 위로 올려 실제 그려질 화면 자리와 일치시킨다. 호버 캐시 키에 `reliefSignature`와 `groundY`를 포함해 높이가 바뀐 직후에도 고스트가 즉시 갱신되며, 포인터가 맵 밖으로 나가거나 `pointerout`이 오면 호버 레이어를 비우고 렌더 프레임을 요청한다.
- 영역 복사·붙여넣기(`mapClipboard`)는 타일과 함께 그 사각형의 높이·경사로·벽면 장식을 옮긴다. 평지를 붙이거나 선택 영역을 지우면 그 칸의 높이는 0이 되고, 맵이 통째로 평지가 되면 `relief` 를 뺀다. 붙여넣기 고스트는 목적지 언덕이 아니라 스탬프의 높이로 들린다. 높이가 없는 옛 클립보드는 목적지의 높이를 그대로 둔다.
- 검증: `scripts/capture/capture-relief-paint-offset.mjs`가 평지(줌 1·2·3), 고원(`h = 1..3`, 줌 1..3, 바닥/상위/3×3 붓/지우개/이벤트/카메라 스크롤), 실제 높이 러프 붓(`S/raise`, `M/mountain`) 위 칠하기까지 118개 지점을 실측해 모든 지점에서 `dx = 0`, `dy = 0`, `visualDy = 0`, `ghostVisualDy = 0`, `ghostDx = 0`, `errors = []`임을 확인했다.
## 알려진 한계 · 결정이 필요한 것

- **「높은 땅이 낮아 보인다」는 대개 생성기 탓이다(2026-10-29 마을 지형 먼저).** 렌더러는 한 단 = 절벽면 한 칸으로 여러 단을 그대로 쌓는다. 마을 시공기가 이웃 높이 차를 1 로 깎아 절벽이 늘 한 칸 띠였다 — 두 단 차이 + 계단 비행(코드 5~8)으로 고쳤다. `openwiki/beodeul-city.md` 「지형 먼저」 절.
- **걷기 규칙은 켜는 스위치가 없다.** `relief` 를 가진 맵(경사로 없이 높이만 칠한 옛 맵 포함)은 단 차이를 건너지 못한다. 편집기에서는 「지형」 패널의 경사로 바로 붙이기 또는 기물 선택 → 경사로·계단으로 절벽 아래에 `ramps` 를 깐다(네 방향 자동 접합). 다리 탭은 같은 높이의 두 둑을 잇는다.
- **전투 필드 배치(`battleOnField`)는 아직 들림을 모른다.** 일반 게임 클릭 이동은 위 화소 선택 경로를 쓴다.
- 붓의 산·골짜기·다듬기는 `levels` 만 바꾼다. 단이 바뀐 칸의 `ramps`·`wallDecor` 는 그대로 남는다(조수 `sculpt_relief` 는 `carryReliefExtras` 로 걸러 잇는다).
- 새 relief 를 칠할 때 `style` 은 자동으로 정해지지 않는다(`reliefStyleForTileset` 은 스크립트·테스트만 쓴다). 편집기 「지형」 패널의 절벽 양식 select 로 손으로 고른다(지형이 올라와야 켜진다).
- 러프 붓(기본)은 1차 스케치용이라 한 번 누르면 수십~수백 칸이 바뀐다. 「윗면 풀」의 원래 타일 기억은 세션 메모리다 — 새로고침 뒤 0단으로 내려도 길은 안 돌아온다. 세션 안의 Ctrl+Z는 맵 스냅샷으로 복원한다. 내리기를 되돌린 다음 다시 내릴 때도 원래 바닥 기록을 유지한다.
- 이벤트 위치 표시(마커·클릭 칸)는 들지 않는다. 그림만 들린다.

## 검증 도구 (이 브랜치에 들어온 것)

2026-10-04 실제 AI 고지 집 캡처에서 2,048칸을 넘는 지도만 상층 집이 절벽 아래로 사라지는 문제가 드러났다.
`editSceneRender.ts`의 lazy 청크 사전이 바닥/상층에 같은 x,y 키를 써서 상층을 바닥 부모에 넣고 있었다.
키를 lower/upper별로 나누고, 청크/타일 컬링은 들린 화면 행을 사용한다. 화면 창의 원본 행도 최대 들림만큼 더 읽는다.
증분 교체는 이전의 실제 부모에서 타일을 제거한다. `EditScene.ts` 청크 컬링도 층 접두사를 해석한다.
`test/editSceneRender.test.ts`에 같은 청크의 두 층이 서로 다른 부모를 쓰는 회귀를 추가했으며 로컬 Vitest는 실행하지 않는다.

- 조수의 실제 높이 그림: `src/editor/reliefMapView.ts`가 같은 renderRelief/줄 띠/들림 표를 제공한다.
  `src/ai/toolImageRenderer.ts`와 `scripts/qa-game/render.mts`가 하층·절벽·들린 상층을 합성하며
  `mapVisualEvidence.ts`는 relief 변경도 시각 검토 대상으로 잡는다. relief 그림 65,536칸 초과는 작은 영역을 요청한다.
- 조수 경사로/집 연결: `src/editor/tools/terrainTools.ts`, 계약은 `editor-ai-tools.md` 「지형 설계·고지 집·실제 통행」.
  실제 모델 결과와 출하 플레이어의 통행 근거: `verify-shots/terrain-assistant-live/SUMMARY.md`.

- 단위: `test/projectReliefSuite.test.ts` (`reliefLift`·`reliefStyle`·`reliefWindow`·`reliefPersistence`·`reliefSheer`·`reliefAllowsStep`).
- 구조 검사기: `scripts/content/lib/relief-check.mjs`(`checkRelief`) — 얇은 벽·계단 양옆·층계참·다리 판·도달 오류 코드(목록은 runtime-project-schema 의 r3 항목).
- 양식 견본: `vite-node scripts/content/relief-style-sheet.mts [out.png]`(작은 지형을 모든 양식으로).
- 경사로 도트 재생성: `node scripts/content/build-relief-ramp-art.mjs`(`tiledata/relief-art/*.png` → `rampArt.json`).
- **경사로·판 계단 도트 재작업 (2026-11-28, Gemini 4 Carbon Medium):**
  - `render.ts`: `carvedStairs` 돌계단(약 8px 시각 단 간격 · 엇갈린 다듬은 돌블록 · 윗면 베벨/챌면 그늘 · 자연 절벽 보강 테두리)·통나무 계단(원통 음영 통나무 + 양끝 말뚝 + 풀 포기)·`paintNaturalRamps` 자연 비탈을 재설계했다.
  - `scripts/experiments/long-ramp/pieces.py`(14모듈) · `scripts/experiments/bbox-village/ramps/pieces.py`(16조각): 인위적 V자 줄무늬·각진 옆벽을 없애고 잠긴 버들항 팔레트만으로 흙비탈·돌계단을 다시 찍어 `rampArt.json["grass-steps"].pieces` 에 구웠다(**3/4 관문 미통과 — 오너 면제**, 묶음 `beodeul-ramps-redraw-2026-11-28`).
- **긴 비탈(2026-11-07, 오너 승인):** 북향 2단 이상 경사로는 `ramp:n:<2|3>:long-<top|cut|out6|out5|out4|out3|toe>` 모듈을 쌓은 한 장(`cutPieces.ts` `longRampPiece`) — 꼭대기 · 절벽 면 × (단 차−1) · 낮은 땅 위 × (`LONG_RAMP_RUNOUT`=2 −1, 옆벽 6→3px) · 발치. 높이 제한 없음, 경사로 칸은 절벽 발치 아래 2줄. 1단과 돌계단은 아래 낱조각. 그림 `scripts/experiments/long-ramp/pieces.py`, 굽기 `scripts/content/beodeul-lakeshore/bake_lakeshore.py`.
- **자연 호숫가(2026-11-07):** 버들항 시트 꼬리 34,048~ 에 물↔풀·물↔모래 47장(8프레임) 오토타일 `beodeul_lakeshore_grass`/`_sand`. 「땅 칸 → 물」 붓이 기본으로 쓴다(운하 물 `beodeul_canal_lake_47` 은 돌 둑 가장자리). 땅 화소 = 편집기 바닥 풀 737. 물 깊이 덧칠(`src/player/terrainWater.ts`)은 깊이 3 이상에만 — 물가 칸을 네모로 덮지 않는다.
- **절벽 깎은 경사로·계단 통째 조각(2026-10-31, #4031·#4036 뒤 굽기):** `rampArt.json["grass-steps"].pieces` — 키 `<ramp|stairs>:n:<w>x1:<단 차>`(w 2·3, 단 차 1~4), 조각 = w×16 × (단 차+1)×16, 위 단 차 줄이 남향 절벽 면을 정확히 대신하고 마지막 줄은 그 길(흙길·포장길)이 곧게 이어지는 모습이다.
  그림 원본 `scripts/experiments/bbox-village/ramps/pieces.py`(코드 손 도트, 버들항 색 잠금, 발치 줄은 `sample_foot.py` 가 실제 렌더에서 뜬 길 조각).
  굽기는 `python3 scripts/content/bake-relief-cut-pieces.py` 하나 — 16장 모두 object-gate 를 통과(서명된 사람·위임 허용 포함)해야만 쓴다. `build-relief-ramp-art.mjs` 는 이 `pieces` 를 그대로 옮긴다.
  렌더러는 `screen.ts reliefRenderOptions` → `cutPieces.ts cutPieceFor` 로 고르고 `render.ts paintSlopePieces` 가 찍는다. 그 양식에서 남향(북쪽 오르막) 한 줄 경사로는 모두 이 조각으로 그린다.
  **겹친 계단(한 줄 띠 = 층계참):** 엔진에는 h=2 경사로 하나다(띠 칸이 아래 단으로 내려간다). 렌더러는 전체 단 차만 알므로 **정본 나눔**을 하나로 정했다 —
  아래 = floor(전체/2), 위 = 나머지(1+1·1+2·2+2·2+3·3+3·3+4·4+4). 그림은 낱조각 둘을 이어 붙여 그 자리에서 만든다(새 화소 없음, 관문은 낱조각 16장).
  그 밖의 나눔(3+1 등)과 세 단 이상 겹침은 깔 때 거절한다(`lay.mts`). 깎은 길 양옆 칸의 절벽은 같은 면(같은 아래·위 단)이어야 한다 — 절벽이 꺾이는 자리에 놓으면 옆벽이 풀밭에 선다.
- **양식별 조각 + 역방향(2026-10-31, `agent/stairs-per-tileset`):** grass·sand·snow·peat·cave 다섯 양식이 모두 정방향(`:n:`)과 역방향(`:s:`) 조각을 갖는다.
  정방향 그림은 `scripts/experiments/bbox-village/stairs/fwd/pieces.py`(grass 는 위 ramps 그대로), 역방향은 `stairs/rev/pieces.py` 에서 나온다. 둘 다 코드 손 도트다.
  **역방향 = 북향 절벽(낮은 땅이 북쪽):** 3/4 시점에서는 북향 절벽 면이 위 단 뒤에 가려 보이지 않는다. 그래서 깎은 길은 낮은 쪽으로 `reverseCutLength(rise) = rise + 2` 칸이 된다(`cutPieces.ts`).
  위 rise 줄은 들린 땅 그림에 가려지고, 턱 바로 북쪽 두 줄(32px)만 보인다. 조각 키는 `<kind>:s:<w>x<rise+2>:<rise>`, 크기는 w×16 × 32 이다.
  렌더러는 그 위치를 `s.y*T + pad − lo*U` 로 잡는다. 역방향은 겹치지 않는다.
  `lay.mts` 는 북향 면을 거절하지 않고 이 길이로 깔며, 몸통 칸이 모두 마른 아래 단이어야 한다.
  양식 고르기: 마을 bbox 와 버들항 강·해안은 grass, 사막은 sand, 설원·얼음은 snow, 늪은 peat, 던전 기본은 cave 다.
  jp_city·joseon_baram·modern·wizarding 등 relief 양식이 없는 칩셋은 기본 흙 절벽이며, 이 조각을 쓰지 않는다(계단 기물만 있다).
  동·서향 깎은 길은 아직 없다. 굽기는 같은 `bake-relief-cut-pieces.py` 로 하며, 160장 모두 관문을 지나야 한다(`--check --only=<라벨 앞부분>`).
- **조수 빌더가 같은 모양으로 깐다(2026-11-04):** 버들항 마을(`beodeulVillage.ts` 3b `placeCut`), 던전 높이 단(`dungeonKit/reliefPlan.ts`), bbox 마을(`bboxVillage.ts`)은 모두 **남북으로만** 계단을 놓는다.
  북쪽 오르막은 절벽 발치 낮은 단 한 줄이고, 남쪽 오르막은 절벽 북쪽 낮은 단 `rise + 2` 줄이다. 폭은 2~3, 단 차는 1~4 이며, 양옆은 같은 절벽 면이어야 한다. 예전에는 단 차 + 1 칸 계단이라 조각이 하나도 맞지 않았다(0/66).
  마을 코드 지형의 길 찾기는 이 자리에서만 단을 건넌다(`beodeulCodeLayout.ts` `crossOk`). 한 칸 길은 그 토막만 옆 빈 땅으로 넓힌다.
  던전은 동서로만 닿는 경계면 통로 안 곧은 남북 자리로 경계를 옮기고(`recut`), 그래도 없으면 높은 방 한쪽 띠를 한 단 낮춰 방 안 절벽을 만든다(`terrace`). 둘 다 안 되면 예전처럼 방을 낮추고 「고침:」으로 알린다.
  CI 검사: `test/editorToolsSuite6.test.ts` (`assistantReliefCutPieces`, 세 빌더의 모든 경사로가 `cutPieceFor` 에 맞고 걸어 오른다).
- 편집기 화면: `scripts/qa/relief-editor-capture.mjs <픽스처.json> <출력.png>`(vite 개발 서버를 직접 띄운다 — 워크트리에서는 `VITE_CACHE_DIR` 를 따로 준다).

## 조수 1:1 평지 격자 언덕 전환 (2026-11-30)

- **원인:** PR #5376 에서 편집기 지형 크레용은 `src/editor/flatGridTerrain.ts`(1:1 타일 격자 다중 언덕 1~3단, `map.relief` Y-오프셋 없음)로 전환됐으나, 조수 도구(`sculpt_relief`, `design_terrain`, `lay_terrain_road`, `place_terrain_ramp`, `read_relief`, `check_relief`, `inspect_terrain`)와 프롬프트는 여전히 구 `map.relief` 렌더링 들어올리기 경로를 써서 NPC·이벤트 마커와 화면 위치가 어긋나는 버그가 재발했다.
- **수정:** `flatGridTerrain.ts` 에 순수 초안(draft) 엔진(`applyFlatHillGridToDraft` · `applyFlatWaterToDraft` · `applyFlatRoadToDraft` · `planFlatStairOnDraft` · `flatHillStats`)을 노출하고, 조수 지형 도구 전체(`reliefTools.ts`, `terrainTools.ts`, `reliefAccess.ts`)가 신규 언덕·호수·길에서 `map.relief` 를 생성하지 않고 1:1 원본 타일 절벽·돌계단·나무다리를 직접 시공하도록 전환했다. 회귀 테스트: `test/aiFlatHillTerrain.test.ts`.
- **구 `map.relief` 호환 예외:** 이미 `map.relief` 가 있는 기존 맵에서는 `lay_terrain_road` 와 `place_terrain_ramp` 가 기존 경사로 플래너(`planTerrainFeature` · `planReliefRamp`)를 유지하며, 부분 `design_terrain` 편집도 편집 영역 바깥의 기존 `map.relief` 높이를 지우지 않는다. `sculpt_relief(reset:true)` 는 잠기지 않은 모든 구 `map.relief` 칸을 비우고 1:1 격자로 전환하되, `terrainDesign.lockedCells` 로 잠긴 구 `map.relief` 칸은 해제 전까지 보존된다. `read_relief` · `check_relief` · `reliefAccess` · `inspect_terrain` 은 모두 `hasRelief(map.relief)` 를 우선 판별해 구 들어올림이 남아 있는 동안 이를 숨기지 않는다.
- **조수 v2 노출 및 드래그 영역 클리핑 (2026-12-02):** PR #5626 이후에도 `sculpt_relief` · `design_terrain` · `place_terrain_ramp` · `lay_terrain_road` · `read_relief` · `check_relief` · `inspect_terrain` · `check_terrain_access` · `place_terrain_house` · `resize_terrain_house_roof` 가 조수 v2 도구 풀(`src/ai/v2/request/toolGroups.ts` `V2_TERRAIN_TOOLS` / `v2ToolPool`)·선언 묶음(`TOOL_KITS.terrain`)·작은 일(`topics.ts`)·선택 영역 상단 노출(`toolExposure.ts` `REGION_DIRECT_UP_FRONT`)·`TERRAIN_CARD`/`V2_FAST_REGION_CORE_PROMPT` 에서 통째로 빠져 있어 v2 조수가 언덕 요청을 전혀 시공하지 못했다. 10종 도구를 v2 풀·영어 스키마(`toolTextEn.ts`)·카드에 편입하고, `flatGridTerrain.ts` · `reliefTools.ts` · `terrainTools.ts` · `reliefAccess.ts` 가 `activeToolLockRegion`(`clipRegion`) 밖으로 다중 단 확장·오토타일·계단 쓰기를 흘리지 않도록 클리핑해 드래그 선택 영역에서도 `regionWriteGuard` 되돌림 없이 시공되게 고쳤다.

## 조수 기존 지형 감사·결정론 복구·v2 통합 (2026-12-02)

- **원인:** 출하 조수(v2)의 도구 풀(`src/ai/v2/request/toolGroups.ts`)에 1:1 지형·언덕 도구(`sculpt_relief`, `read_relief`, `check_relief`, `inspect_terrain`, `design_terrain`, `lay_terrain_road`, `place_terrain_ramp`, `check_terrain_access`)가 빠져 있었고, 기존 엉망인 지형(깨진 절벽·고아 테두리·평지 투명벽 557·직각 오토타일·물/절벽 위 나무/소품·1칸 톱니 물가·고립 고원·구 relief 혼재)을 좌표로 진단하거나 건물·이벤트·잠금칸을 보존하며 한 번에 복구하는 도구가 없었다.
- **추가 코어 & 도구:**
  - `src/editor/terrainAudit.ts` (`auditMapTerrain`) → AI 도구 `audit_terrain({ mapId, rect? })`: 13종 지형 결함(stray-solid-overlay, missing-rim-overlay, broken-cliff·공중 계단 덩어리 포함, autotile-seam, water-prop-conflict, cliff-prop-conflict, orphan-tree, jagged-water-spur, orphan-bridge 4방향 연결성분, stale-water-depth, unreachable-plateau, structure-foundation, legacy-relief)을 좌표·rect·권장 복구 호출과 함께 반환한다. 동/서/북 테두리 진입구(`rimStepTile`·도로 오토타일 변형)는 정상 경계로 인정한다.
  - `src/editor/terrainRepair.ts` (`repairMapTerrain`) → AI 도구 `repair_terrain({ mapId, rect?, fixes?, migrateLegacyRelief? })`: `smoothWater(수렴 12패스) → healCliffs(부분 rect 바깥·완성된 집 보호 영역 임시 잠금 격리 + 문앞 구멍 자동 복구) → cleanStrayOverlays → cleanConflicts → polishAutotiles(마른 땅 유령 waterDepth 정리 포함) → connectPlateaus(NPC·잠금·해자 회피 우회 계단 탐색 + 계단 뒤 오토타일 재다듬기)` 6단계 결정론 복구 + 전/후 감사 결과 반환. `frameLock:true` 에서는 지형·물 윤곽을 건드리지 않고 상층 충돌·비수역 오버레이만 안전 정리한다. `flatGridTerrain.ts` 의 `applyFlatHillGridToDraft` 에 `forceGroundCells` 옵션을 추가하고, `detectFlatTerrainMode` 가 던전 전용 절벽 타일·비잔디 던전 맵 이름을 인식하도록 보강했다.
  - `polish_terrain({ mapId, rect? })`: 기존 내부 함수 `polishMapTerrain`(`src/editor/tools/v3/terrainPolish.ts`)을 정식 AI 도구로 노출.
- **v2 통합:** `V2_TERRAIN_TOOLS`, `V2_UP_FRONT`, `REGION_DIRECT_UP_FRONT`, `V2_TOOL_EN`, `TERRAIN_CARD`, `runMachineChecks`(야외 `terrain-health`), `critic.ts`, `vqa.ts`(`vqaFixCall`)에 전면 연결했다. 회귀 테스트: `test/aiTerrainRepair.test.ts`.

## Fable-DNA 바이옴 sheer 절벽 12종 확장 및 EasyRPG 저휘도 암벽 리마스터 (2026-12-11~12, PR #5897 · #5933)

- **월드 8바이옴 sheer 절벽 (#5897):** `sheer-{gerudo,eldin,akkala,zora,faron,hebra,sky,depths}` 8종(`64×96` 대형 암반·계단·동굴 입구·폭포·다리 조각, `src/project/relief/sheerArt.json` `biomes[style]`)을 추가하고 에디터 지형 툴바(`reliefToolbar.ts`)와 AI v2 지형 설명(`sheerKindLines.ts`)에 연결했다.
- **버들항 전용 sheer 4종 & P1 단구 절벽 저휘도 보정 (#5933):** 버들항 표면(`beodeulLooks`)과 조화되는 `sheer-beodeul-{steppe,coast,mosswood,terra}` 4종을 추가하고(`resolveSheerStyle` 에서 `beodeul-*` 별칭 해석 지원), `cliff-{strata,rubble,ledge,crag,rock}` 및 기본 `sheer` 암벽을 EasyRPG RTP(`World.png` · `Dungeon.png`) 실측 명도 분포(`p50=38~54`, 짙은 암벽 바탕 위 짧은 바위 턱 하이라이트)로 보정해 얼룩(카모플라주·줄눈 구멍)을 제거했다(`sheerPaint.ts` `lobeAt` 세로 이음새 소거 및 `check-relief-window.mts` 부분 창 굽기 0px 오차 검증 완료). **3/4 관문 미통과 — 오너 면제**(`owner-fable-dna-beodeul-sheer-2026-12-11`).
