> 저장소 전환 안내(2026-09-21): 아래 옛 원격 DB·설정·명령은 과거 기록이다. 현재 저장·이관 지침은 [프로젝트 저장 전환](storage-retirement.md)과 AGENTS를 따른다.

# Autotiles (지형 자동 성형)

## World 지형과 공통 구조물

World 칩셋의 해안·설원 해안은 `worldCoastMapping.ts`, 연결 지형 11종은
`worldTerrainAutotiles.ts`가 소유한다. 다른 칩셋의 같은 번호 문법으로 내려가지 않는다.
렌더러와 캔버스 미리보기·미니맵은 같은 쿼터 합성/투명키 처리를 사용한다.
사용자 그룹·이식·잠금은 원본 전용 규칙보다 우선한다.

재사용 가능한 석교와 다층 산 시공은
[world-structure-authoring.md](world-structure-authoring.md)를 따른다.
`get_world_structure_rules`, `author_world_bridge`, `author_world_mountain`이
`worldStructureRules.ts`의 공통 규칙을 사용한다. 교량 412·442를 긴 세로 다리 양끝에
붙이지 않는다. 통행 가능한 upper 바닥/다리는 캐릭터 아래에 그린다.

World 설명은 원본의 유효 슬롯 478개를 제공한다.
빈 설명만 채우고, 정확히 알려진 옛 다리 설명만 교정한다. 사용자 잠금/문구/이식은 보존한다.
관련 회귀: `worldCoastMapping`, `worldTerrainAutotiles`, `worldTileDescriptions`,
`mapCanvasTexture`, `characterDepthYSort`, `worldStructureTools`.

combined_town 칩셋의 지형 오토타일 정본 가이드. 붓·`fill_region`·`lay_path`·마을 하네스(`src/editor/tools/village/`)·DB 타일셋 위저드가 전부 이 체계 위에서 동작한다. **기계 정본은 코드다** — 이 문서는 개념·카탈로그·포인터를 제공하고, 수치가 갈리면 코드와 `test/editorPfx40.test.ts` (`builtinAutotileGroups`) 가 이긴다.

## 1. RM2K식 3×4 템플릿 블록 문법

지형 하나 = 시트 위 **3열×4행 블록**. 앵커(블록 좌상단 인덱스) `T` 와 행폭 `R=30` 으로 11개 역할이 결정된다:

```
T열:    [외딴 점 T]   [(미사용 변형)]  [오목 코너 T+2]
T+R:    [NW T+30]     [N T+31]        [NE T+32]
T+2R:   [W T+60]      [몸통 T+61]     [E T+62]
T+3R:   [SW T+90]     [S T+91]        [SE T+92]
```

- **외딴 점**: 사방이 비연결일 때. **오목 코너**: 4방향 직교가 모두 연결인데 대각이 빠질 때(정본 RM2K는 8×8 쿼터 4장 합성 — 우리 엔진은 통짜 근사, `RESOURCE_SLICING` 의 subcell 8×8 이 그 흔적).
- 공식 구현: `templateBlockFromAnchor()` (`src/project/defaults/autotileGroups.ts`) ↔ 위저드 `buildTemplateGroup("rm2k-3x4")` (`src/editor/panels/tilesetAutotileTemplates.ts`) — 두 구현은 테스트로 상호 대조된다.
- **얇은 런(폭/높이 1칸)은 12칸에 전용 타일이 없다** — 렌더 시 8×8 쿼터 합성으로 해결: 가로 런 = N변 윗절반+S변 아랫절반, 세로 런 = W변 왼절반+E변 오른절반, 끝 캡 = 코너 열 절반+변 열 절반. `terrainQuarterAutotile.ts` 의 킷이 내장 그룹 11종 전체를 커버한다(2026-07-17 확장, 원래 모래·흙길 전용이었음). 저장 타일은 변/코너 그대로고 합성은 렌더 전용. 외딴 아트는 통짜 렌더 유지.
- 변형 출력은 `AutotileGroup.variantMap` (8비트 이웃 비트마스크 N=1·E=2·S=4·W=8·NE=16·SE=32·SW=64·NW=128 → 256키, `buildEdgeCornerInnerVariantMap`).

## 2. 지형 앵커 카탈로그 — 4행 밴드 × 열 0/3/6/9 격자

시트(480칩, 30열×16행)의 지형 블록은 규칙적인 격자다. 정본 상수: `TERRAIN_TEMPLATE_ANCHORS` (`autotileGroups.ts`).

| 밴드(행) | 열 0 | 열 3 | 열 6 | 열 9 |
|---|---|---|---|---|
| 0~3 | 0 호수 물가 (물·쿼터) | 3 석축 수로 (애니 스트립) | 6 눈 `builtin_snow` | 9 짙은 수풀 `builtin_undergrowth` |
| 4~7 | 120 물 몸통 (물·쿼터) | 123 폭포 (물·애니) | 126 경작지 `builtin_farmland` | 129 포석 `builtin_cobble` |
| 8~11 | 240 잔디 — **기본 바닥, 승격 금지** | 243 키큰 풀 `builtin_tall_grass` | 246 석축 단(석판) `builtin_stone_court` | 249 석축 단(자갈) `builtin_gravel_court` |
| 12~15 | 360 흙길 `builtin_dirt_road` | 363 모래 `builtin_sand` | 366 어둠(석축 테) `builtin_darkness` | 369 어둠(짙은 테) `builtin_darkness_deep` |

주의 사항:

- **240 잔디는 절대 오토타일 그룹으로 승격하지 말 것.** `TILE.GRASS = 240` — 맵 기본 바닥 그 자체라 그룹 멤버로 만들면 전 맵이 성형 대상이 된다. 잔디는 `grass-autotile` 문법 그룹(`src/project/tilesetHarness/combinedTownGroups.ts`) 전담.
- **채우기는 멤버 칸을 한 재료로 잇는다** (`fillTile`, 2026-10-27). 흙길처럼 몸통·변·모서리가 다른 번호로 저장된 그룹은, 그 중 한 칸을 누르면 사방으로 이어진 같은 그룹 `memberTileIds` 전체가 바뀐다. `connectTileIds` 만 겹치는 이웃(모래 옆 물)은 넘어가지 않는다. 누른 칸이 이미 칠할 번호이면 맵을 다시 쓰지 않는다.
- 273/333 은 잔디가 아니라 **키큰 풀(243 블록)의 NW/SW 모서리**다 (2026-07-17 오분류 교정).
- 246/249(석축 단)·366/369(어둠)는 **통행 불가** — 각각 `stoneWall`·`darkWallBody` 분류(chipsetMapping.ts `isSolidChipsetTile`)를 유지한다. 성곽 성벽 밴드·던전 어둠 둘레 그리기용.
- 밴드 윗줄 가운데 칸(T+1: 361·364·244 등)은 그룹 비소속 낱개 변형 타일.
- **밴 타일**: 411·412·413·443 (용도 미확정, `BANNED_STONE_TILES`).

## 3. 물 계열 — 오토타일 그룹이 아닌 별도 시스템

| 대상 | 시스템 | 코드 |
|---|---|---|
| 호수(0~2열 전체) | 8×8 쿼터 합성 + 3fps 애니 | `lakeAutotile.ts`, `chipsetAnimation.ts` |
| 폭포(3~5열 4~7행, 기준 93·123·153·183·213) | 통타일 3프레임 애니 | `chipsetAnimation.ts` |
| 석축 수로(3~5열 0~2행, 기준 3·33·63) | 통타일 3프레임 애니 (2026-07-17 배선) | `chipsetAnimation.ts` |

- 애니 규약: 기준 타일 `T` 부터 가로 3프레임(T, T+1, T+2), FPS 3. `ANIMATED_WATER_BASE_TILES` 에 기준 타일을 추가하면 프레임 타일들이 자동으로 물 분류(통행 불가·모래 connect 대상)에 편입된다.
- 타일셋이 직접 적은 애니메이션은 `TilesetDef.animationStrips`(baseTile부터 가로 연속 frames칸, fps). 업로드·번들 시트 모두 재생한다 — `tilesetAnimationKeyForTile`(`editor/tilesetImage.ts`)이 이름을 고르고, `registerTilesetStripAnimations`(`assets/uploadedTilesets.ts`)가 부팅(`registerUploadedTilesets`)·늦은 번들 로드(`ensureBundledProjectTextures`)·이식/투명색 베이크(`ensureTilesetTexture`) 세 경로에서 `${텍스처키}:${이름}` 애니를 만든다. 기본 칩셋의 내장 물 스트립(`CHIPSET_ANIMATION_STRIPS`)은 별개 규칙이다(2026-09-28).

## 4. 오토타일 등록 경로 3가지

1. **내장 승격** — `DEFAULT_AUTOTILE_GROUPS` (`autotileGroups.ts`) 에 `templateBlockGroup(id, name, anchor)` 한 줄. 마을 하네스 등 코드가 의존할 지형은 이 경로. 의미 라벨(`tileSemanticsCombinedTown.ts`)과 통행성(`chipsetMapping.ts`)도 함께 배선할 것.
2. **DB 오토타일 설정** — DB→타일셋→오토타일 설정(구성 탭과 같은 면). 사람은 **9칸 / 11칸 / 커스텀** 카드를 고르고 칩셋에서 블록 왼쪽 위를 누르거나, 격자 칸마다 타일을 지정한다. 엔진 쪽은 그대로 `buildTemplateGroup("oprn-3x4"|"grid-3x3"|"grid-3x2")` (`tilesetAutotileTemplates.ts`).
3. **API** — `addAutotileGroupFromTemplate` (`tilesetActions.ts`). 첫 커스텀 그룹 추가 시 내장 그룹 전체가 tileset 에 승계된다(내장 흙길/모래가 죽는 회귀 방지 규약 — 절대 생략 금지).

등록만 하면 붓(`shapeTerrainAfterLowerEdit`)·`fill_region`(vocab 겹침 최대 그룹)·`lay_path` 가 자동으로 성형한다. 추가 배선 불필요.

## 지형·네임스페이스 불변 계약

- **네임스페이스 격리:** `isCombinedTownTileset` 과 텍스처 신원이 숫자 기반 나무 밑동(290~293)·오버레이·쿼터 합성(`terrainQuarterAutotile`)을 가른다. 커스텀·실내·던전·월드 타일셋은 번호가 겹쳐도 합본 마을 의미를 물려받지 않는다. `repairTreePairsOnMap(map, tileset, options)` 도 소유 칩셋을 확인하며, World/실내 애니메이션은 `supportsChipsetTileAnimation` / `isWorldAnimatedTile` 로 분리한다.
- **수동 페인트·지우개·산개(scatter):** 합본 마을 수관 위를 수동 페인트하면 동반 밑동 정리·바닥 복원이 먼저 돌아 수관이 되살아나지 않는다. 팔레트 산개는 후보 좌표를 먼저 예약해 중복 배치를 막고, 0건이면 `ToolError("placement-zero")` 를 던진다. 빽빽한 숲 가장자리 다듬기(feathering)는 장식용이며 영역의 30% 이상을 열지 않는다.
- **메타데이터 재시드:** 겹치는 타일의 최종 소유자만 한 번 적용하고, World 설명은 `chipsetLabelCorrections` 우선순위를 유지하며 사용자 잠금·문구·이식을 덮어쓰지 않는다.

## 5. 검증

- `test/editorPfx40.test.ts` (`builtinAutotileGroups`·`autotileTemplates`) — 앵커 카탈로그↔그룹 등록 대조, 내장 그룹 멤버 상호 배타, 위저드 순수 계산·상호 대조, 내장 폴백 승계, 수로 애니·물 분류.
- 실물 확인은 Playwright(`.claude/skills/verify` 레시피): 물/지형을 깔고 캔버스 스크린샷.
- 저장된 합본 마을 맵의 변형 정합: `src/project/combinedTownAutotileAudit.ts` + `npm run audit:combined-town-autotiles`. 기본 명령은 읽기 전용이며, 멤버 셀마다 `autotileNeighborMask`/`autotileVariantForMask` 로 기대 변형을 계산한다. 호수 쿼터와 잔디 240은 제외. 회귀는 `test/projectDefaultsSuite2.test.ts` (`combinedTownAutotileAudit`).

## 실내 천장 기본 등록과 쿼터 합성 (2026-09-18)

- `interiorCeilingAutotile.ts`가 369 앵커·430 몸통 천장의 기본 등록과 렌더 킷을 소유한다. 일반 `applyEasyRpgThemeMetadataPacks`와 `ensureInteriorRoomHarness`가 같은 등록 함수를 사용한다. 방 생성기를 먼저 실행할 필요가 없다.
- 저장은 기존 11종 변형/8방 마스크를 유지한다. `chipsetQuarterComposition`이 실내 원본 텍스처와 천장 그룹의 문법을 확인한 뒤 8×8 조각을 합성한다. 한 칸 가로·세로 띠는 양쪽 변을, 오목 코너는 해당 방향 조각만 표시한다. 단독 369의 원본 그림은 유지한다.
- 타 칩셋·이식된 소스·수정된 그룹 문법에는 고정 천장 쿼터를 적용하지 않는다. 기본 등록은 기존 ID/겹치는 사용자 그룹·사용자 메타/잠금·이식을 덮어쓰지 않는다.
- 편집기·런타임·캔버스 미리보기·보고서 PNG는 공통 쿼터 진입점을 사용한다. `renderInteriorMapPng`도 천장을 무조건 통짜 픽셀로 기대해서는 안 된다.
- 회귀 계약: `test/projectDefaultsSuite14.test.ts` (`interiorCeilingAutotile`).
