---
name: object-gen-v2
description: "Batch-produce authentic 16px-grid 3/4 top-down RPG objects, furniture, props, vehicles, and buildings in pure 1-pass Carbon Medium (gemini-4-carbon, medium) batches via OpenRPGMaker's harness/object-gen-v2 subrepo (`npm run harness -- object-gen-v2`). 권장 LLM: Carbon (gemini-4-carbon, medium) 전용."
---

# object-gen-v2 — Carbon Medium 1-Pass 오브젝트 서브레포 스킬

> **모델 경고 (필수):** 이 파이프라인은 **`gemini-4-carbon` (`thought_level: "medium"`)** 전용으로 튜닝되었다. 하위 모델이나 낮은 추론 단계에서 실행하면 평면 `fillRect` 직사각형과 단색 검은 테두리로 퇴행한다.

## 모노레포 서브레포 위치 & 진입점

- **서브레포 사본:** `harness/object-gen-v2/` (원격 정본 `MovieHolic-Plex/object-gen-v2` 와 `npm run object-gen-v2:sync` 로 바이트 동기화)
- **잠금 팔레트:** `harness/object-gen-v2/palettes/fable-city.json`
- **골드 1× 레퍼런스:** `harness/object-gen-v2/references/` (`index.json` 참고)
- **공식 하네스 명령:**
  - `npm run harness -- object-gen-v2 status`
  - `npm run harness -- object-gen-v2 init-batch <배치폴더>`
  - `npm run harness -- object-gen-v2 verify <pieces폴더>` (기본 `fable-city.json` + `--no-pure-black` 강제)
  - `npm run harness -- object-gen-v2 sheet <pieces폴더> --out <qa폴더> [--html] [--before-dir <구형폴더>]`
  - `npm run harness -- object-gen-v2 pack <spec.json> --out <pack폴더>`
  - `npm run harness -- object-gen-v2 sync status|export|import`

## 4대 제작 원칙

1. **엄격한 3/4 탑다운 원근:** 윗면이 높이의 25~45% 면적으로 분명히 보이고, 정면 수직면에 재질 디테일·음영이 들어가며, 좌상단 광원 기준 우하단 접지 그림자(불투명 어두운 바닥 톤)를 둔다.
2. **재질 고유색 외곽선 (`#000000` 박스 금지):** 모든 재질은 자기 램프의 최암부(`kuro[0]`, `steel[0]`, `navy[0]`, `wood[0]`, `ink[0]`)로 부드럽게 윤곽을 잡고, 사각형 전체를 `#000000`으로 두르지 않는다.
3. **팔레트 100% 잠금 & 이진 알파:** 모든 불투명 픽셀은 `fable-city.json` 허용 RGB 안(`palette_violations == 0`), 알파는 오직 `0` 또는 `255`(`alpha_violations == 0`, 반투명 그림자 금지), `#000000` 화소 `0`개여야 한다.
4. **순수 1-Pass 병렬 배치:** 워커 1명당 관련 기물 5~6개씩 묶어 `harness/object-gen-v2/references/` 앵커 2~3장을 먼저 읽은 뒤 단일 Python(Pillow) 스크립트로 생성·검증하고 즉시 종료한다(개별 기물마다 다회차 이미지 재검수 루프 금지). 이후 코디네이터가 `sheet` 4배율 검수판으로 한눈에 확인해 결함 기물만 선별 재실행한다.

## 지형·실내 바닥(Terrain & Floor) 저대비·버들항 문법 규칙 (필수)

`object-gen-v2`로 **야외 지형(`64×64` 심리스)·47모양 블롭 오토타일·실내 바닥(`"place": "ground"`)**을 제작할 때는 아래 저대비 규칙을 반드시 지킨다:

1. **기물용 고대비 전 구간 램프(`steel[1..6]`, `wood[0..5]`, `ibushi[1..7]`) 바닥 사용 금지:**
   - 단차 `10~14 ΔL`(총 `55~80 ΔL`) 램프를 바닥에 쓰면 검은 줄눈과 하얀 하이라이트가 번쩍거려 가구·건물·캐릭터 시인성을 해친다.
2. **저대비 수치 상한 강제 (`--max-oklab-dl 20.0 --max-adj-dl 3.2`):**
   - 인접 단차 `2.5~4.5 ΔL`, 타일 전체 `oklab_dl_span ≤ 18~20`, 인접 화소 평균 `adj_oklab_dl ≤ 3.2` 안의 바닥 전용 구간만 쓴다:
     - **석재 광장·성채 판석·도로:** `lane` (`#6f6a7c` `L=53.5` ~ `#a09ba1` `L=69.6`, 총 `16.1 ΔL`)
     - **지하 점판암·어두운 돌·아스팔트:** `tarmac` (`#3a3848` `L=34.9` ~ `#615f6e` `L=49.3`, 총 `14.4 ΔL`)
     - **숲 흙길·온실 다진 흙:** `earth` (`#7e5c44` `L=50.4` ~ `#a98866` `L=64.9`, 총 `14.5 ΔL`)
     - **초지·잔디:** `lawn[2..4]` + `moss[3]` (`#3d7b39`, `#4b8c3c`, `#768644`, `#5c9c3d` — 총 `10.3 ΔL`, 버들항 잔디 `737`의 `2~4px` 클러스터 구조로 `adj_oklab_dl ≈ 1.4` 유지; 1px 모래알 노이즈나 거대 구름 얼룩 금지)
     - **설원·대리석:** `coolwhite`/`white` 상단 인접 톤 (`#c4cad6` `83.8` ~ `#eef2f2` `95.8`, `≤ 12.0 ΔL`)
     - **참나무 널·쪽마루:** `darkwood` + `wood` 인접 교차 단 (`#462a28`, `#4a2e2c`, `#5c3a30`, `#633f2e`, `#744e3c`, `#7e5536` — 총 `16.8 ΔL`)
3. **버들항(`beodeul`) 형태 문법 + 무후광 오토타일:**
   - 구름/얼룩(Camo Blob) 대신 **버들항 8px 단 높이(16px당 2단) 석재 마름질·널빤지·비정렬 둥근 포석** 형태를 그리되, 윗테 절반(`~6%`)에만 은은한 하이라이트를 두고 줄눈은 몸통보다 `1단(3~4 ΔL)`만 어둡게 잡는다.
   - `lowerTiles`에 놓이는 47-블롭 오토타일은 3D 연석·눈둑·풀잎 물가(`Depression`) 바깥 화소를 기본 지형의 **16×16 주기 바탕 직조(`grass_weave_16`/`snow_weave_16`)와 바이트 일치**시켜 사각 테두리 후광(Halo)이 생기지 않게 한다.
   - `spec.json`에서 모든 지형·바닥에 `"place": "ground"`(물 지형은 추가로 `"passage": "blocked"`)를 지정해 하층(`lower`)에 배치한다.
   - 검증 명령: `npm run harness -- object-gen-v2 verify <pieces폴더> --max-oklab-dl 20.0 --max-adj-dl 3.2`

## 지형·실내 바닥(Terrain & Floor) 저대비·버들항 문법 규칙 (필수)

`object-gen-v2`로 **야외 지형(`64×64` 심리스)·47모양 블롭 오토타일·실내 바닥(`"place": "ground"`)**을 제작할 때는 아래 저대비 규칙을 반드시 지킨다:

1. **기물용 고대비 전 구간 램프(`steel[1..6]`, `wood[0..5]`, `ibushi[1..7]`) 바닥 사용 금지:**
   - 단차 `10~14 ΔL`(총 `55~80 ΔL`) 램프를 바닥에 쓰면 검은 줄눈과 하얀 하이라이트가 번쩍거려 가구·건물·캐릭터 시인성을 해친다.
2. **저대비 수치 상한 강제 (`--max-oklab-dl 20.0 --max-adj-dl 3.2`):**
   - 인접 단차 `2.5~4.5 ΔL`, 타일 전체 `oklab_dl_span ≤ 18~20`, 인접 화소 평균 `adj_oklab_dl ≤ 3.2` 안의 바닥 전용 구간만 쓴다:
     - **석재 광장·성채 판석·도로:** `lane` (`#6f6a7c` `L=53.5` ~ `#a09ba1` `L=69.6`, 총 `16.1 ΔL`)
     - **지하 점판암·어두운 돌·아스팔트:** `tarmac` (`#3a3848` `L=34.9` ~ `#615f6e` `L=49.3`, 총 `14.4 ΔL`)
     - **숲 흙길·온실 다진 흙:** `earth` (`#7e5c44` `L=50.4` ~ `#a98866` `L=64.9`, 총 `14.5 ΔL`)
     - **초지·잔디:** `lawn[2..4]` + `moss[3]` (`#3d7b39`, `#4b8c3c`, `#768644`, `#5c9c3d` — 총 `10.3 ΔL`, 버들항 잔디 `737`의 `2~4px` 클러스터 구조로 `adj_oklab_dl ≈ 1.4` 유지; 1px 모래알 노이즈나 거대 구름 얼룩 금지)
     - **설원·대리석:** `coolwhite`/`white` 상단 인접 톤 (`#c4cad6` `83.8` ~ `#eef2f2` `95.8`, `≤ 12.0 ΔL`)
     - **참나무 널·쪽마루:** `darkwood` + `wood` 인접 교차 단 (`#462a28`, `#4a2e2c`, `#5c3a30`, `#633f2e`, `#744e3c`, `#7e5536` — 총 `16.8 ΔL`)
3. **버들항(`beodeul`) 형태 문법 + 무후광 오토타일:**
   - 구름/얼룩(Camo Blob) 대신 **버들항 8px 단 높이(16px당 2단) 석재 마름질·널빤지·비정렬 둥근 포석** 형태를 그리되, 윗테 절반(`~6%`)에만 은은한 하이라이트를 두고 줄눈은 몸통보다 `1단(3~4 ΔL)`만 어둡게 잡는다.
   - `lowerTiles`에 놓이는 47-블롭 오토타일은 3D 연석·눈둑·풀잎 물가(`Depression`) 바깥 화소를 기본 지형의 **16×16 주기 바탕 직조(`grass_weave_16`/`snow_weave_16`)와 바이트 일치**시켜 사각 테두리 후광(Halo)이 생기지 않게 한다.
   - `spec.json`에서 모든 지형·바닥에 `"place": "ground"`(물 지형은 추가로 `"passage": "blocked"`)를 지정해 하층(`lower`)에 배치한다.
   - 검증 명령: `npm run harness -- object-gen-v2 verify <pieces폴더> --max-oklab-dl 20.0 --max-adj-dl 3.2`

## 3/4 관문(`object-gate`) 및 번들·스토어 규칙

- `pack`이 만드는 `oprn-store-pack/1` 폴더는 에디터 공방에 로컬 에셋으로 바로 가져올 수 있다.
- 공식 번들 시트(`public/assets/...`) 굽기나 스토어 게시에는 여전히 `object-gate` 정책(`Opus 최종 판정` / `사람 허용` / 오너가 직접 지시한 경우 `owner-waive`)이 그대로 적용된다.
