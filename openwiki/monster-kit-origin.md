# 타일셋 구현 하네스 (`tileset-authoring`) · 몬스터 키트 계약

버들항(`beodeul_city`) 제작 순서를 테마에 상관없이 재사용할 수 있도록 묶은 하네스와, 이를 통해 구운 7종 몬스터 키트(`monster_*`) 및 에메랄드 변형(`emerald_monster_*`)의 정본 계약이다. 생성 이미지는 쓰지 않고 모든 픽셀을 좌표로 찍는다.

## 위치와 단계

| 무엇 | 경로 |
|---|---|
| 매니페스트 | `src/harnesses/tileset-authoring/harness.ts` (레지스트리 `src/harnesses/_core/registry.ts`) |
| 단계 실행기 | `src/harnesses/tileset-authoring/harness.py` |
| 도트·오토타일·관문 도구 | `src/harnesses/tileset-authoring/lib/px.py`, `lib/study.py`, `lib/building.py`, `lib/bake.py`, `lib/wire.py`, `lib/refdocs.py` |
| 테마 레시피·지역 계약 | `src/harnesses/tileset-authoring/recipes/<테마>.py`, `src/harnesses/tileset-authoring/REGIONS.md` |
| 테마 계약(시드) | `harness-data/tileset-authoring/<테마>/seed.json` (`seed.extends` 로 지역 시드 상속) |
| 배선·통행 검증 | `src/harnesses/tileset-authoring/node/verify.mts`, `node/wire_check.mts`, `node/kitlib.mts` |
| 일괄 재실행·재배포 | `src/harnesses/tileset-authoring/cycle.sh`, `cycle_theme.sh`, `redeploy.sh` |

- **구현 완료된 단계:** `status` · `spec` · `study` · `draw`(+구조·건물 관문) · `compare` · `bake` · `wire` · `verify` 모두 구현되어 있으며, 7장 몬스터 키트 시트(`tileset-i6` 이후 GBA 결 재작화 포함)가 번들에 배선되어 있다.
- **후보 산출물(gitignore):** `qa-runs/harnesses/tileset-authoring/<테마>/<run>/` 아래에 후보 PNG·타일 목록·데모 렌더·bake 출력이 생성된다.

## 오토타일·통행·미끄럼 규약

- **8방향 오토타일:** 엔진 비트 N=1 E=2 S=4 W=8 NE=16 SE=32 SW=64 NW=128 (`src/project/defaults/autotileEngine.ts` `AUTOTILE_DIR`, `neighborhood: 8`). `px.canon` 의 47변형과 `px.variant_map256` 256엔트리 매핑을 사용하며, 물은 변형마다 4프레임 연속(`animationStrips`). 내부 변형(`<접두>in<단>_<v>`)은 `interiorVariants` 로 묶여 `shadeAutotileInterior` 가 선택한다.
- **굽기 규칙 (`lib/bake.py`, `seed.bake.rules`):** 정규식 우선순위로 통행·지형 태그·라벨·미끄럼·턱·층을 유도한다.
  - 바닥 = 통행, 키 큰 풀 = 지형 태그 5(`terrain_tall_grass`, 만남 조건 `conditions.terrainId` 는 `src/player/encounters.ts`·`playSceneMovement.ts`·`sceneTestRunner.ts`·`mapTools.ts` 가 소비), 물 = 막힘 + 태그 1 + 4프레임, 턱 = `tileset.ledgeDirections`(남/동/서), 건물 = 입구 중앙 최하단만 열림, 불투명 = 1층 / 투명 포함 = 3층(이름 있는 빈 칸도 위층).
  - `edgeConnects`(맵 밖을 이어진 이웃으로), `connectGroups`(다른 그룹과 이음), `connectTiles`(정규식 낱칸과 이음)로 해변·부두·옹벽·용암 경계를 정리한다.
  - **계단 통행 (`bake.object_kinds.stairs`):** `h_stairs`·`c_escalator` 접두는 발치 한 줄만 통행(라벨 「계단 발치(밟으면 층 이동)」), 벽 속 위 두 줄은 막힘.
- **엔진 미끄럼 바닥 (`src/project/slideTiles.ts`, `types/base.ts SlideRule`):** `tileset.slideTiles` 가 칸 번호 → `up|down|left|right|ice|stop` 을 매핑한다. `playSceneMovement` 가 걸음 끝마다 `slideAfterStep` 으로 자동 이동을 이어 가고(탈것·맵 이동·막힘 시 정지), `g2_spin_*`·`g2_spin_stop` 을 굽기가 채운다. 전기 문 스위치는 타일 기능이 아니라 `playerTouch` 이벤트로 A/B 아크 페이지를 전환한다.
- **구조·통행 자동 검사:** `npx tsx src/harnesses/tileset-authoring/node/verify.mts <bake 폴더>` 가 엔진의 `canMove`·`shapeAutotile`·`terrainTagAt` 로 입구·벽·턱·고원·물·동굴을 검증한다. `kitlib.mts` 는 물체 겹침, `noSpecks`, `onWater`, 도달 BFS 를 검사한다.

## 관문과 시각 판단 경계

- `draw` 는 역할별·구조 관문(색 수, 1px 잡음, 경계 밀도, 처마 그림자, 문 층 구조, 창 대비, 양성/음성 대조 자기 검증)을 통과한 후보만 통과시키며 불합격 run 은 `bake` 할 수 없다.
- 2026-10-07 GBA 결 재작화 이후 방향이 반대인 옛 Scarloxy 화풍 관문은 `seed.retired_gates` 로 은퇴했으며 구조·통행·입구·바이트 대조 관문은 그대로 유지된다.
- **기계 관문 통과 ≠ 시각 합격:** 3/4 시점·화풍 통일은 사람이 비교판으로 확인하며, 새/재작화 3/4 기물은 `object-gate` 계약을 따른다.

## 번들 배선과 7장 몬스터 키트 (`oprn-monster`)

- **배선 명령:** `harness.py --theme <테마> --run <run> wire` (`lib/wire.py`). 재배포는 `src/harnesses/tileset-authoring/redeploy.sh <run> <테마…>` (draw → bake → 견본 맵 복사 → wire). 견본 맵을 옮기지 않으면 참고문서 견본이 비므로 주의.
- **산출물:** `public/assets/monster-kit/<테마>.png`, `src/assets/monsterKit/<테마>.json`(TilesetDef + 구조 킷 `mk-<테마>-<물체>` + 참고문서), `src/assets/monsterKit/index.json`, `src/project/defaults/monsterKitSheets.generated.ts`(자동 생성, 수동 편집 금지).
- **엔진 등록:** `src/assets/monsterKitAssets.ts` → `bundled.ts`, `src/project/defaults/monsterKit.ts` (`ensureMonsterKitTileset`). 계열은 `oprn-monster` (에메랄드 변형은 `oprn-monster-emerald`, 버들항 `oprn-atlas` 와 혼용 금지).
- **배선된 7장 시트:** `monster-overworld`, `monster-coast`, `monster-climate`, `monster-dungeon`, `monster-rooms`, `monster-gyms`, `monster-wild`.
  - 확인: `npx tsx src/harnesses/tileset-authoring/node/wire_check.mts` (번들 목록·칸 수·그림 크기·`validateTileset`·참고문서·새/옛 프로젝트 심기·저자 보존·재굽기 멱등성).
- **GBA 결 재작화 & 2층 실내 (2026-10-07 ~ 10-14):**
  - 본 시트(`monster_overworld`)·야외·해안·기후·실내(`recipes/interior2.py`)·체육관(`monster-gyms`)·지역 방(`monster-rooms`) 모두 **기존 칸 이름·번호·캔버스 크기를 유지**한 채 GBA 결(민트 풀 + 흙색 길, 4다발 키큰 풀, 7덩이 수관, 크림 벽 + 돌 기초, 나무 마루 + 징두리)로 재작화해 기존 90장 캠페인 맵을 깨지 않았다.
  - 본 시트 끝(2192~2215)에 내려가는 계단(`h_stairs_dn`·`c_escalator_dn`)과 2층 가구를 덧붙여 앞 번호를 밀지 않았다.
  - 방 템플릿 생성: `scripts/content/monster-interior-templates.py` 가 칸 이름으로 `room-house-b/c/2f/2f-b`, `room-center-2f` 를 짜 `mapTemplates.json` 에 기록한다(2층 내려가는 계단은 1층 올라가는 계단과 같은 자리, `attachStairs` 로 `playerTouch` 왕복).
  - 실내·체육관 재작화 조각 48개는 3/4 관문(`harness-data/object-gate/receipts/`)을 통과했다.

## 에메랄드 네이티브 변형 7종 (`oprn-monster-emerald`, 2026-10-04)

- 원본 `monster_*` 를 유지한 채 별도 변형 `emerald_monster_{overworld,wild,coast,climate,rooms,dungeon,gyms}` (합계 14,528칸)를 번들에 싣는다.
- 원본 번호·통행·priority·terrain·home layer·오토타일·animation slots·킷·턱·미끄럼을 깊은 복제로 보존하며, 소스는 `recipes/emerald_monster.py` 와 `harness-data/tileset-authoring/emerald-monster-*/seed.json`.
- 빌드: `python3 scripts/content/prepare-emerald-monster.py` → `public/assets/emerald-monster/{tiles,references}`, `src/assets/emeraldMonsterKitAssets.ts`, `src/project/defaults/emeraldMonsterKit.ts`, `tiledata/emerald-monster/`.
- 검증: `npx tsx scripts/qa/emerald-tile-preservation.mts` (7 PNG 경계·기하·12개 구조 필드·새/기존 프로젝트 보존).
- 2026-10-06 결정으로 신규 캠페인 기본값은 밝은 `monster_*` 키트(`oprn-monster`)이며, 에메랄드 변형은 수동 채택(`scripts/content/adopt-emerald-monster.mjs`)과 기존 프로젝트 호환용으로 유지한다(상세: [emerald-runtime-surfaces.md](emerald-runtime-surfaces.md)).
