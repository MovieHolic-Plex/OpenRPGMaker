# object-gen-v2 Terrain Pack 제작·검증 가이드 (`object-gen-v2 terrain`)

`object-gen-v2 terrain`은 16px 격자 기반의 **8방 47-블롭 길/수계/바이옴 오토타일**, **4방 16-마스크 울타리/바리케이드/선로 오토타일**, **3/4 고저차 절벽·옹벽·계단 세트**를 `fable-city.json` 잠금 팔레트와 **전경-배경 저대비 관문** 아래 일관되게 생성·검증·시각 검수하는 공식 하위 체계다.

## 공식 명령어

```bash
# 등록된 지형 팩 및 저대비 상한 목록 확인
npm run harness -- object-gen-v2 terrain list

# 특정 팩 생성 + 잠금 팔레트·저대비 기계 검증 + 3× VQA 시트(+24×32 캐릭터 전경 분리) 출력
npm run harness -- object-gen-v2 terrain build --pack roads \
  --vqa-dir <qa폴더> \
  --charset public/assets/generated/charsets/FantasyPeople1.png

# 임의 타일 폴더 기계 검증 (road | biome | water | fence | track | cliff | prop)
npm run harness -- object-gen-v2 terrain verify <폴더> --kind road

# 3× 라이브 오토타일 테스트 맵 + 24×32 캐릭터 전경 검수 시트 생성
npm run harness -- object-gen-v2 terrain sheet <폴더> --out <out.png> \
  --topology 47-blob \
  --charset public/assets/generated/charsets/FantasyPeople1.png
```

## 전경-배경 분리(Figure-Ground Calmness) 필수 규격

RPG 맵에서 캐릭터(`24×32`)·NPC·기물이 바닥에 묻히지 않으려면 보행 바닥과 외곽 지면이 전경보다 **낮은 대비**를 유지해야 한다.

| 종류 (`--kind`) | 토폴로지 | 내부 `m_255` 상한 | 외곽 `outer` 상한 | 경계선 규칙 |
|---|---|---|---|---|
| `road` · `biome` | `47-blob` (8방, 47 + 4×4 변주 + `outer`) | `luma_std <= 12.5` · `mean_grad <= 10.5` | `luma_std <= 9.5` · `mean_grad <= 8.5` | **검정·최암부 박스 외곽선 금지** — 외곽 바닥보다 1스텝 어두운 지면 틴트 그림자(`outer_shadow_color`) 사용 |
| `water` | `47-blob` (8방, 3/4 북쪽 호안 단면 포함) | `luma_std <= 20.0` · `mean_grad <= 14.0` | `luma_std <= 9.5` · `mean_grad <= 8.5` | 북쪽 3~4px 석축·호안 단면, `inset=0`, 잔디 후광 금지 |
| `fence` · `track` | `16-mask` (4방 `N=1,E=2,S=4,W=8`, `m_00..m_15`) | 구조물 3/4 대비 허용 (`#000000` 금지) | — | 투명 배경(`alpha 0|255`) 상층(`upper`) 오버레이, 재질 최암부 윤곽선 |
| `cliff` | `cliff-34` (3/4 단차 + 계단 세트) | 구조물 3/4 대비 허용 (`#000000` 금지) | — | 윗면 림 + 2칸(32px) 수직 암벽/옹벽 정면 + 남향 계단(통행 가능) |
| `prop` | `prop-kit` (다타일 기물 키트) | `object-gen-v2 verify` 표준 | — | 좌상단 광원, 우하단 불투명 접지 그림자, `pv=0, av=0, #000000=0px` |

### 3대 실수 금지 체크리스트

1. **판자·자갈·석판 줄눈에 최암부(`wood[0]`, `kuro[0]`, `flagstone[0]`) 금지:** 내부 줄눈은 면 본체보다 **±1 팔레트 스텝(`Δluma 15~26`)**만 어둡게 잡아 얼룩말 무늬를 방지한다.
2. **외곽 바닥(`outer.png`) 랜덤 모래알 노이즈 금지:** 전체 면적의 `88~92%`를 차분한 기본 톤으로 두고 `2px` 가로 미세 다발(`±1` 스텝)을 `6~10%`만 배치해 16px 타일링 와플 노이즈를 없앤다.
3. **24×32 캐릭터 전경 VQA 필수:** `terrain sheet --charset public/assets/generated/charsets/FantasyPeople1.png`로 실제 캐릭터를 바닥 위에 올린 3× 시트를 육안 검수한 뒤에만 번들에 굽는다.

## v3 유기적 손도트 & 무반복 제작 레시피 (`GPT-6.3 Astra Medium` 권장, `2026-12-15` 실증)

지형 팩 신규 제작·리마스터에서는 **`gpt-6.3-astra` (`reasoningEffort: "medium"`)** 또는 `gemini-4-carbon (medium)`에서 아래 3대 규칙을 강제한다:

1. **48×32 연속 3변주 절벽 (`cliff-34` 26타일 표준):**
   - `face_top_m`/`face_bot_m` 1종만 그리면 16px마다 암반 균열이 도장처럼 반복된다. **48×32px 연속 래핑 절벽 캔버스**에 비대칭 암괴·균열·이끼·낙석을 조각한 뒤 `face_top_m0..m2.png`, `face_bot_m0..m2.png`(및 호환 복사본 `face_top_m.png`, `face_bot_m.png`)로 슬라이스하고, 상·하단 림도 2변주(`rim_n0/n1`, `rim_s0/s1`)로 만든다.
   - `bake_modern_city_terrain_packs.py`가 6개 변주 타일(`face_top_m1/m2`, `face_bot_m1/m2`, `rim_n1`, `rim_s1`)을 자동 감지해 `mc-cliff-<slug>-facade-wide`(5×2 무반복 절벽 킷)과 `<cliffGroupId>-variants` 그룹으로 가산 베이킹한다(`pinDiffs=0`).
2. **비격자 손도트 문법 (인공 "코드 도트" 격자·삼각파 금지):**
   - 균일 `range(0, 64, 8)` 동일 직사각 벽돌·주기적 `sin/cos` 파형 금지. 돌길은 가변 크기 판석(`4×3~9×7`)과 온·냉 석재 톤 혼합, 원목 마루는 가변 널 길이·옹이·에이징, 밭고랑은 불규칙 흙덩이로 유기적 손도트 질감을 빚는다.
3. **`b00` 무방향 균일 + 수계 호안 명시 (`organic_pit_rim` vs `recessed_collar`):**
   - 1~2칸 직선 변두리(`m != 255`)가 1:1 재사용하는 `b00` 셀에는 **방향성 강한 사선 띠·밝은 점·이끼 뭉침·큰 균열을 절대 넣지 않는다**(포인트 장식은 `b01..b15`에만 배치).
   - 자연 강·바다·늪·빙하·용암은 반드시 `synthesize_basin_47(..., style="natural", organic_pit_rim=True)`를, 도시 운하·하수·사이버 수로는 `style="stone", recessed_collar=True`를 명시한다.

## 팩 로드맵 (`TERRAIN_PACK_REGISTRY`)

- **`roads`** (16종 · 8방 47-블롭): 현대·노면파손·아포칼립스·좀비랜드·배드랜드·눈길·네온야간·중세자갈·중세마차흙길·고대유적·동양박석·사막사암·사이버금속·목재판자·시골자갈·화산흑요석
- **`pack-a-water`** (10종 · 8방 47-블롭): 운하·강·바다·늪·독성폐수·용암·결빙호수·침수도로·하수·사이버수로
- **`pack-b-fences`** (12종 · 4방 16-마스크): 철조망·군용바리케이드·방호벽·철제펜스·벽돌담·한옥돌담·중세성벽·목재울타리·생울타리·대나무·SF방벽·안전난간
- **`pack-c-cliffs`** (8종 · 3/4 단차+계단): 도심옹벽·고가제방·초원바위절벽·배드랜드협곡·설원빙벽·화산현무암·중세석축·해안방파제
- **`pack-d-tracks`** (6종 · 4방 16-마스크): 현대선로·녹슨폐선로·광산레일·배수로·SF배관·목재관개수로
- **`pack-e-biomes`** (12종 · 8방 47-블롭): 야외 6종(가을낙엽·숲이끼·논밭·해변모래·화산재·설원잔디) + 실내 6종(원목마루·다다미·대리석·체크타일·레드카펫·공장바닥)
- **`pack-f-props`** (40종 · 조건별 거리 오버레이 기물 키트): 아포칼립스·좀비·배드랜드·겨울·야간네온·중세 거리 소품 및 `compose_modern_city_street({ condition })` 연동

## `modern_city` 가산 베이킹 (핀 무결성 `pinDiffs=0`)

```bash
# Packs A–D 또는 E–F 가산 베이킹 (2048px GPU 밴드 분할 로더 자동 대응)
PYTHONPATH=harness/object-gen-v2 python3 -m objectgen_v2.bake_modern_city_terrain_packs --packs all
```
- 핀 잠금 파일: `tiledata/modern-city/bgen-pins/pins-terrain-packs-{a-d,e-f}.json`
- 런타임 카탈로그·해석기: `src/project/modernCityTerrainPacks.ts` · 거리 구성기 연동: `src/project/modernCityStreetComposer.ts`

## 전 19개 필드 세계관 + 월드맵 오버월드 v2 통합 지형 카탈로그 (`object-gen-v5` / Astra 6.3 Medium v3)

- **전 18개 확장 세계관 (`beodeul-city` + 17개 장르 세계관)**: `src/project/worldTerrainPacks.ts` · 굽기 스크립트 `harness/object-gen-v2/objectgen_v2/bake_world_terrain_packs.py`
  - **48×32 3-변주 무반복 절벽 26종 (`WORLD_CLIFF_SETS`)**: 모든 절벽이 `3×2` (`-facade`) + **`5×2` 무반복 확장 (`-facade-wide`)** + `1×2` 통행 가능 계단(`-section`) 키트를 제공한다. 스팬 ≥ 5칸이면 `preferredWorldCliffFacadeKitId(def, span)` / `preferredModernCliffFacadeKitId(def, span)`로 5×2 무반복 킷을 우선 배치한다.
  - **4방 16-마스크 상위 레이어 울타리 21종 (`WORLD_FENCE_AUTOTILES`)**, **8방 47-블롭 수계 17종 (`WORLD_WATER_AUTOTILES`)**, **도로 17종 (`WORLD_ROAD_AUTOTILES`)**, **바이옴·실내 바닥 17종 (`WORLD_BIOME_AUTOTILES`)**.
  - **다장르 수상 통행 교량 6종 (`WORLD_BRIDGE_SETS`)**: `beodeul-city` 석조 아치교, `murim-wuxia` 비취·주칠 목교, `desert-east` 사암 아치교, `sengoku-edo` 주홍 타이코바시, `cyberpunk-city` 네온 강철 보도교, `steampunk-city` 황동 리벳 철교. 모두 투명 배경 `upperTiles` + `priority: "lower"` + `PASS`로 구워져 하위 통행 불가 수계 위를 그대로 걸어 건널 수 있다(`3×1` 가로 `-h`, `1×3` 세로 `-v` 킷).
- **월드맵 오버월드 지형 v2 전면 리메이크 (`worldmap-terrain-v2`, 29붓 + 교량 6종 + 거점 24종 + 해양 소품 6종)**: `src/project/worldmapTerrainV2.ts` · 굽기 `harness/object-gen-v2/objectgen_v2/bake_worldmap_terrain_v2.py`
  - `public/assets/worldmap-icons/worldmap-authoring.png` (`3,823 → 5,144`타일, `192×6864px <= 8192px`): 기존 레거시 슬롯 `0..3822` 전부를 슬롯 번호 변경 없이 Astra v3 손도트 화풍으로 인플레이스 리스킨해 `authorWorldMap()` 및 기존 저장 맵까지 일괄 화풍 통일.
  - **29종 연결 붓 (`WORLDMAP_TERRAIN_V2_BRUSHES`)**: 바다·수계(심해·산호초·운해·빙해·용암·독늪·청류강), 대륙 지면(에메랄드 평원·만년설원·밀밭·계단식 논·황금 모래언덕·붉은 황야·황무지 분화구 — 육지 바이옴 간 자동 소프트 연결로 가짜 해안선 제거), 숲·산맥·도시(고원 숲·침엽수 타이가·열대우림·리마스터 벚꽃숲·리마스터 가시숲·알파인·카르스트·메사·화산·수정 산맥·메가시티), 도로·철도(흙길·왕도 석판·증기 철도·고속도로망 — 모두 `upper` 투명 오버레이).
  - **오버월드 수상 교량 6종 (`WORLDMAP_V2_BRIDGES`)** + **다장르 거점 랜드마크 24종 (`WORLDMAP_V2_LANDMARKS`, 3×3 왕국 대성채 + 2×2 23종)** + **해양·대륙 소품 6종 (`WORLDMAP_V2_PROPS`)**: 에디터 `worldmapBrushShelf.ts` 카테고리별 최전면 노출.
- **AI 조수 도구 직접 연동 (`src/editor/tools/v3/constructionTools.ts`, `src/project/worldmapAutoBrush.ts`)**:
  - `fill_region` / `lay_path`에 자연어 별칭(예: `"청석길"`, `"에도가도"`, `"가레산스이"`, `"홀로그램방벽"`, `"보일러데크"`, `"벚꽃숲"`, `"고속도로망"`, `"운해"`)을 그대로 넘기면 현재 맵 타일셋에 구워진 해당 오토타일 그룹으로 직접 해석된다.
