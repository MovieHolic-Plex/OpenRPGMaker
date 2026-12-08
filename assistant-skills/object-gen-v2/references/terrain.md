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
