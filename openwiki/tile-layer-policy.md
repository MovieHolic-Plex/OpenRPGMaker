> 저장소 전환 안내(2026-09-21): 아래 옛 원격 DB·설정·명령은 과거 기록이다. 현재 저장·이관 지침은 [프로젝트 저장 전환](storage-retirement.md)과 AGENTS를 따른다.

# 타일 레이어·배경 정책 (OPRN-OUT-026)

투명한지 여부(시각 사실), 어느 레이어에 사는지(논리 소속), 하위에 그릴 때 아래에 무엇을 깔지
(배경 합성), 그리고 다른 칸의 조각이 그 선택을 묶는지(다중 조각 제약)는 **서로 다른 축**이다.
이 네 축을 "배경이 없으면 상위" 한 규칙으로 합치면 기본 칩셋 나무 밑동에서 깨진다.

판정은 `src/editor/tileLayerPolicy.ts` 한 곳에서 계산하고, 편집기 미리보기
(`src/editor/chipsetTileRender.ts`), 런타임 렌더러(`src/player/playSceneMapRuntime.ts`),
DB 타일셋 편집기(`src/editor/panels/tilesetMetadataEditor.ts`), 테스트가 같은 답을 쓴다.

## 다섯 부류

| 부류 | 홈 레이어 | 받침 | 예 | 왜 |
|---|---|---|---|---|
| `opaqueFloor` | 하위 | 없음 | 잔디 240, 물 120, 직선 지붕면 404, 사선 지붕 몸체 374–377 | 불투명하므로 아래를 비출 일이 없다 |
| `transparentOverlay` | 상위 | 없음 | 벤치 357, 사선 지붕 캡 384–387, 텐트 448 | 상위에서 하위 지면을 **보존**해야 한다. 하위에 깔면 투명 픽셀 아래가 검다 |
| `backedLower` | 하위 | 있음(기본 잔디 240) | 나무 밑동 290~293 | 수관(상위)과 같은 칸에 공존해야 하므로 하위에 남고, 렌더러가 받침을 합성한다 |
| `transparentLower` | 하위 | 없음(사용자 선택) | 사용자가 받침을 "없음"으로 확정한 투명 칩 | 의도적으로 비어 보이게 두는 경우. 경고는 남지만 막지 않는다 |
| `multiPart` | 상위/하위 | 부류에 따름 | 수관 260~263, 2×2 활엽수 | 다른 칸의 조각이 레이어 선택을 제약한다 |

`tileLayerPolicy(tileset, tile)` 는 부류·홈 레이어·받침 타일·짝 조각·근거 문장을 함께 준다.
근거 문장은 편집기 규칙 탭과 검토 목록에 그대로 표시된다.

## 층 번호 ↔ 맵 칸 ↔ 도구 인자 (MZ 네 층, 2026-09-25)

위 「홈 레이어」의 하위/상위는 1층/3층이다. MZ 식 네 층 + 그림자(PR ① #1447, 설계 `docs/superpowers/specs/2026-09-24-mz-four-layer-design.md`)에서는
2층·4층·그림자가 **선택 칸**으로 더해진다. 대응은 `src/project/mapLayers.ts` 한 곳에만 둔다.

| 층 | 맵 칸(`GameMap`) | 빈칸 값 | 도구 `layer` 값 | 무엇을 싣나 | 고스트 표시 묶음 | Pi 증분 `layer` |
|---|---|---|---|---|---|---|
| 1층 | `lowerTiles` (늘 있음) | -1 | `"1"` = `"lower"` | 바닥(물·흙·벽 자동타일) | lower | `lower` |
| 2층 | `lowerOverlayTiles` (선택) | -1 | `"2"` | 바닥 장식(풀·흙 자동타일, 캐릭터 아래) | lower (칸 테두리만) | `layer2` |
| 3층 | `upperTiles` (늘 있음) | -1 | `"3"` = `"upper"` | 물체(나무·바위·건물, ★ 은 캐릭터 위) | upper | `upper` |
| 4층 | `upperOverlayTiles` (선택) | -1 | `"4"` | 물체 위 물체(3층과 겹쳐 쌓기) | upper (칸 테두리만) | `layer4` |
| 그림자 | `shadowBits` (선택) | 0 | `tile_erase` `"shadow"`, 쓰기는 `paint_shadow`·`stamp_layer_block` `shadow` | 사분면 비트 tl=1 tr=2 bl=4 br=8 | lower (칸 테두리만) | `shadow` |

- 층 인자는 **문자열 enum**이다(`TOOL_LAYER_ENUM`, `src/editor/tools/mapHelpers.ts`). 정수 enum 은 Gemini 함수 선언에서 불안정하다.
- 홈 레이어 라우팅(이 문서의 부류 판정)은 1·3층 요청에만 적용한다. `"2"`·`"4"` 는 준 그대로 쓴다.
- 선택 칸은 비면 키를 지운다(`compactMapLayers`) — 옛 맵은 JSON 이 그대로다. 증분에서는 키가 사라지면 `absent: true`.
- 1층을 칠하면 그 칸 2층이 지워진다(설계 기본값). 도구별 세부 계약은 [editor-ai-tools.md](editor-ai-tools.md) 「조수 쓰기 도구의 네 층」,
  조수에게 가르치는 법은 [teaching-assistant-tilesets.md](teaching-assistant-tilesets.md) 「네 층 타일셋 가르치기」.

## 받침(backing) 메타

- 스키마: `TileAiMetadata.layerBacking?: "none" | number` (`src/project/types/base.ts`).
  숫자는 받침 타일 id, `"none"` 은 받침 없이. 필드가 없으면 정책 기본값(밑동=잔디)을 따른다.
- 쓰기 경로: `setTileBackingOverride(tileset, tile, "auto" | "none" | <타일 id>)`.
  `"auto"` 는 필드를 지워 하네스 판정으로 되돌린다.
- 읽기 경로: `userTileBackingOverride` (사용자 확정만), `tileBackingTile` (정책 기본값 포함).
- 커스텀(번들) 타일셋 홈 판정(`tileLayerHome`): 사용자 지정 → `layerBacking`+`defaultLayer`가 함께 적힌 칸은 그 층 →
  `source: bundled-default` 칸 중 자기 `structureKits`가 `upperTiles`로만 쓰는 칸은 upper → `priority`.
  몬스터 키트는 울타리·눈더미·침엽수·눈사람·표지판을 priority=lower 로 두어 조수 칠하기가 1층에 깔고 검게 뚫렸다(2026-10-06).
  `tile_erase`의 바닥 복원도 역할표가 없으면 받침으로 선언된 칸을 지면으로 본다.
- 받침은 **렌더 합성 전용**이다. `map.lowerTiles` 슬롯을 덮어쓰지 않고 통행 판정
  (`tilePassability`)도 바꾸지 않는다.

## 커스텀 칩셋 준비 — 검토 신호, 자동 변형 금지

`backgroundlessLowerReviews(tileset)` 는 **투명한데 하위에 살면서 받침이 없는** 타일을
검토 항목으로 모은다. 계약:

- 목록을 만드는 것만으로 타일셋이 바뀌지 않는다(테스트가 직렬화 비교로 고정).
- 가져오기·준비 단계에서 투명 타일을 일괄·되돌릴 수 없게 상위로 올리지 않는다.
- 적용은 항목마다 사용자가 고른다: **상위 오버레이 / 하위 + 받침 / 투명 하위 유지 / 자동**.
  DB 타일셋 편집기 규칙 탭의 `tileset-rule-review` 목록이 그 표면이다.

## 나무 밑동 290~293 을 상위로 옮기면 안 되는 이유

- `src/project/tilesetHarness/combinedTown.ts` 가 투명 칩 상위 승격에서 밑동만 제외한다.
- `src/editor/tools/forestComposition.ts` 는 밑동이 하위 solid, 수관이 상위 ★인 전제로
  숲 커버리지·통행 계약을 맞춘다. 밑동을 상위로 올리면 런타임 받침 합성을 우회하고
  숲 벤치마크 기대치가 깨진다.
- 따라서 이 이슈는 밑동 기본값 변경을 **승인하지 않는다**. 사용자별 override 는 가능하다.

## OPRN-OUT-017 과의 관계 (원인 공유는 미증명)

`test/tileLayerPolicyClusterRegression.test.ts` 가 하드클러스터 거부 네 경우(상단 경계,
위 칸 상위 점유, 보호 셀, 빈 공간)를 레이어·받침 선택을 바꿔가며 측정한다. 실측 결과:

- 받침을 "없음"으로 바꿔도 네 경우의 거부 결과는 **동일**하다.
- 밑동을 상위로 확정해도 거부 결과는 **동일**하다 — 거부는 동반 타일의 좌표 제약에서 나온다.

즉 레이어 분류는 OPRN-OUT-017 의 잠김 원인이 아니다. 두 이슈를 같은 원인으로 묶지 말고,
017 의 수동 복구 요구사항은 독립적으로 유지한다.

## 테스트

| 파일 | 고정하는 것 |
|---|---|
| `test/tileLayerPolicy.test.ts` | 다섯 부류 판정, 사용자 override, 자동 복귀, 검토 목록 비변형, **근거 문장이 실제 받침 결과와 일치** |
| `test/editorPfx39.test.ts` | 규칙 탭의 정책 근거·다중 조각 표시, 받침 버튼, 검토 목록 적용 (`tileLayerPolicyEditorSurface`) |
| `test/tileLayerPolicyClusterRegression.test.ts` | 레이어/받침 선택 대비 하드클러스터 거부 행렬, 통행 불변 |
| `test/customChipsetTransparencyDetection.test.ts` | 픽셀 스캔 판정·띄 경계, 감지 비변형(직렬화 바교), 캐시 히트/무효화/투명색, unknown 세 경로, 내장 칩셋 불변 |
| `test/emptyProject.test.ts`, `test/transparentTileLayerRouting.test.ts` | 기존 밑동 하위(`forestTrunkLayers`)·투명 상위 계약 회귀 |

## 브라우저 검증 요약

`scripts/qa/tile-layer-backing-policy.mjs`로 DB 「통행·지형」 탭의 정책 근거·받침 전환(자동→없음→잔디)·검토 목록 적용을 확인한다. `tileLayerPolicy.ts` 의 `trunkReason()` 은 실제 받침 결과를 반영해야 한다(받침 없음 시 모순 문구 금지).

## 커스텀 칩셋 픽셀 자동 감지 — 출하된 계약

명시 `투명` 태그가 없는 사용자 칩셋도 **알파를 직접 스캔**해 투명 여부를 안다.
순수 판정은 `src/project/tileAlphaScan.ts`, 브라우저 배선은 `src/editor/customChipsetTransparency.ts`.

계약 다섯 줄 — 이것이 전부다:

1. **감지는 검토 신호일 뿐, 메타를 스스로 바꾸지 않는다.** 가져오기·준비 단계에서의 일괄
   재분류는 금지다. 적용은 항목마다 사용자가 고른다(상위 오버레이 / 하위+받침 / 투명 하위 유지 / 자동).
2. **검토 목록에는 뚫린 투명만 올라간다** — `partial`·`mostlyEmpty` 만. 가장자리 안티에일리어싱
   (`softEdge`)과 빈 여백(`empty`)은 하위 배치가 안전하므로 목록을 오염시키지 않는다.
3. **캐시 키 = 이미지 신원 + 아틀라스 기하 + 투명색.** 그중 하나라도 바뀌면 자동
   무효화되어 재스캔한다. 동시 요청은 하나로 합친다(큰 아틀라스를 렌더마다 다시 읽지 않는다).
4. **읽지 못한 이미지는 '알 수 없음' 이다.** CORS 오염·로드 실패·2D 컨텍스트 부재는 전부
   `unknown` 이고 그 사실을 화면에 적는다. 절대 '불투명' 으로 낙관하지 않는다.
5. **내장 칩셋 경로는 불변이다.** 생성 투명 목록(`generatedChipsetTransparency.ts`)이 그대로
   정본이고 스캔조차 하지 않는다. 런타임 렌더러의 `tileBackingTile` 경로도 예전과 동일하다
   — 감지는 편집기 표면에만 **주입**된다.

투명색 키(color key)도 같은 알파를 본다: 런타임이 `transparentColor` 를 베이크 시점에
키아웃하므로 스캔도 동일한 키를 적용한다. 이걸 빼면 마젠타 배경 시트(알파는 전부 255)가
'전부 불투명' 으로 읽혀 검토 목록이 통째로 비는 거짓 음성이 난다.

### 임계값 — 실제 시트를 재서 얻은 수치다 (2026-09-10)

표본: 16×16 셀 **2,880칸** 실측(`node scripts/measureChipsetAlpha.mjs`).

| 상수 | 값 | 실제 관측 근거 |
|---|---|---|
| `OPAQUE_ALPHA` | **250** | 표본 전체에서 알파 249~254 픽셀이 **0개**. 경계가 관측값 없는 빈 구간에 농인다 |
| `EMPTY_ALPHA` | **8** | 알파 1~8 픽셀이 **0개**. 하드 픽셀은 정확히 0과 255만 쓴다 |
| `SOFT_EDGE_MAX_RATIO` | **16/256 = 6.25%** | 비불투명 픽셀 수가 2,4,5,6,7,8,11,12,16 에 초초하다가 그 위로 벌어진다. 16 이하는 전부 "실루에은 꽉 찬 칩의 가장자리" 였다 |
| `MOSTLY_EMPTY_MAX_COVERAGE` | **0.15** | 0이 아닌 최저 커버리지가 0.043 · 0.109 · 0.121 · 0.129 다음이 **0.156**. 그 빈 구간을 가른다 |

부류는 여섯: `opaque` · `softEdge` · `partial` · `mostlyEmpty` · `empty` · `unknown`.

## 캔버스 렌더러도 받침 계약을 진다 (2026-09-12)

맵 썸네일·스크린샷·미니맵이 쓰는 `src/editor/mapTileDraw.ts` 도 하위 타일을 그릴 때 `tileBackingTile(tileset, tile)` 을 먼저 호출한다(상위는 아래 지면이 이미 있으므로 생략). 정책 함수만 보는 테스트로는 렌더 누락을 못 잡으므로 회귀 테스트 `test/projectDefaultsSuite.test.ts` (`mapTileBacking`) 로 고정한다.

## 픽셀 크기 기록 계약 (2026-09-22)

타일셋·오브젝트·장소가 **한 칸의 픽셀 크기(`tileSize`)**를 자기 데이터(`SectionStructureKitDef.tileSize`, `SpatialKitSnapshot.tileSize`, `SpatialTerrain.tileSize`, `StructureKitFile.tileset.tileSize`)에 기록한다(optional, 구 저장본은 소유 타일셋에서 해석). 스냅샷은 동결 래스터이므로 크기가 어긋나면 `references.ts`, `geographyTerrain.assertTerrainTileSize`, `planImport` 가드에서 검증이 멈춘다.

## AI 하위 페인트의 상위 가구 보존 (2026-09-25)

`paint_tiles`의 `applyClusterAwarePaint`는 지정 레이어만 변경한다. 기존 `setLower`는 지형 생성기용으로 같은 칸 upper를 지우므로, 이 도구에서 호출하면 벽/바닥 보수 때 상위 가구 윗조각이 사라졌다. 수동 브러시와 같이 lower 배열만 쓰고, hard cluster가 명시한 upper 편집은 그대로 적용한다. 상위 지우기는 `layer:upper,tile:-1`로 별도 요청한다. 생성기용 `setLower`의 계약은 유지한다. 집의 구조 보수 후 가구가 벽 위에 남는 경우는 검사 결과로 교정하며 묵시적 삭제로 숨기지 않는다.
