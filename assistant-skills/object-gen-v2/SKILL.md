---
name: object-gen-v2
description: "Batch-produce authentic 16px-grid 3/4 top-down RPG objects, furniture, props, vehicles, railings, and terrains in pure 1-pass Carbon Medium (gemini-4-carbon, medium) batches via OpenRPGMaker's harness/object-gen-v2 subrepo (`npm run harness -- object-gen-v2`). 건물·선루·옥탑·노점 등 건축 구조물은 단품으로 찍지 말고 `building-gen` 조립식으로 제작한다. 권장 LLM: Carbon (gemini-4-carbon, medium) 전용."
---

# object-gen-v2 (v5 아키텍처 / object-gen-v5) — Carbon Medium · Astra Medium 비건물 오브젝트·지형 스킬

> **아키텍처 버전 안내:** 저장소·CLI 슬러그는 하위 호환을 위해 `object-gen-v2`를 유지하지만, 내부 규격(`oprn-object-gen-v5-task/1`, `references/index.json`)은 **v5 아키텍처(`object-gen-v5`)** 다.
> **적용 범위 경고 (필수, `2026-12-07` 오너 확정):** 건물·소형 상점·선루·옥탑·노점·키오스크 등 **모든 건축 구조물은 `object-gen-v2` 단품 PNG 로 찍지 않고 반드시 `building-gen` 조립식 부품 키트로 제작한다.** `object-gen-v2` 는 가구·소품·기계·차량·가로수·난간/펜스·간판·지형(비건물) 전용이다.
> **모델 권장 (2026-12-15 실증 업데이트):**
> - **비건물 3/4 오브젝트·가구·차량:** **`gemini-4-carbon` (`thought_level: "medium"`)** 전용 튜닝 유지.
> - **지형(47-블롭 길/수계/바이옴 · 16-마스크 울타리/선로 · 48×32 3-변주 3/4 절벽):** **`gpt-6.3-astra` (`medium`) + v3 유기적 무반복 레시피** 공식 지원 (`modern_city` 64종 전면 개편 + 타 세계관 확장 실증 완료 — 상세: `references/terrain.md`). 하위 모델이나 낮은 추론 단계에서 실행하면 평면 `fillRect` 직사각형과 단색 검은 테두리로 퇴행한다.

## v5 2축 분리 아키텍처 (화풍 통일 × 칩셋별 팔레트 자유)

기존 v2/v3 의 화풍 불일치를 없애기 위해 **글로벌 픽셀아트 문법(고정)** 과 **칩셋별 색감·분위기(가변)** 를 분리하고, 모든 워커에게 정확히 **3장 레퍼런스 팩**을 공급한다:

- **축 1 · 글로벌 고정 (전 칩셋 100% 동일, `--craft-spine` 선택):**
  - **IMG 1 (기하·3/4 시점):** `harness-data/object-gate/view34-pairs.png` (실제 픽셀아트 WRONG/RIGHT 8쌍)
  - **IMG 2 (OPRN 화풍 기준 — 기본 `oprn-beodeul`):** `harness/object-gen-v2/references/guides/house-craft-sheet.png` — ① 재질 sel-out(`#000000` 0px) ② 좌상단 45° 광원 + 1px 앞베벨 + 1px 처마 그림자 ③ 2~4px 픽셀 클러스터(평면 `fillRect` 금지) ④ 2px 불투명 접지 그림자 ⑤ `24×32` 캐릭터 스케일 앵커 + 비건물 골드 6종.
  - **IMG 2 (GBA/DS 포켓몬 라이크 — `--craft-spine gba-pokemon`):** 밝은 맑은 날 파스텔·셀셰이딩 포켓몬 타운/야생/실내 칩셋(Scarloxy 등)은 `house-craft-sheet.png` 대신 `harness/object-gen-v2/references/guides/pokemon-craft-sheet.png` + `palettes/gba-pokemon.json` (`hk>=0.58`, `dc<=0.10`)과 전용 스킬 `assistant-skills/pokemon-tile-gen/SKILL.md` 를 사용한다.
- **축 2 · 칩셋별 가변 (색 팔레트를 단일 마스터에 묶지 않음):**
  - **IMG 3 (칩셋 스타일시트):** `harness/object-gen-v2/chipsets/<chipset>/style-sheet.png` (해당 칩셋 비건물 골드 앵커 4~6개 + 색상 스와치 바) + `chipsets/<chipset>/palette.json` (또는 장르별 `palettes/<genre>.json`).
  - **Phase 0 (자유색 시드):** 신규 칩셋은 `--phase 0` + `verify --free-palette --check-craft` 로 IMG 1+2 만 보고 자유색 골드 앵커 4~6개를 먼저 제작 → 사람/검수 OK 후 `chipset-sheet <chipset> <anchors...> --extract-palette` 로 해당 칩셋의 `style-sheet.png` 와 `palette.json` 을 동결한다.
  - **Phase 1+ (대량 양산):** `init-task <dir> --chipset <id> --items ...` 로 3장 레퍼런스 팩(`brief.json`) + `objectgen_v2.primitives`의 `(material, tone)` 상태머신 **`MaterialCanvas`**(`box3`, `cyl3`, `blob`, `window`, `tex_cluster`, `tex_plank`, `tex_brick`, 자동 재질 sel-out `outline()`, `foot_shadow` — `modern_city` 골드 엔진 `px.py` 계승) 기반 `gen.py` 를 스캐폴드해 모든 병렬 워커가 한 작가처럼 일관되게 그린다.

## 모노레포 서브레포 위치 & 진입점

- **서브레포 사본:** `harness/object-gen-v2/` (원격 정본 `MovieHolic-Plex/object-gen-v2` 와 `npm run object-gen-v2:sync` 로 바이트 동기화)
- **글로벌 가이드:** `harness/object-gen-v2/references/guides/house-craft-sheet.png` · `harness-data/object-gate/view34-pairs.png`
- **칩셋 스타일시트:** `harness/object-gen-v2/chipsets/<chipset>/style-sheet.png` (`modern_city`, `cyberpunk_city`, `desert_east` 등)
- **공식 하네스 명령:**
  - `npm run harness -- object-gen-v2 status`
  - `npm run harness -- object-gen-v2 build-craft-sheet` (글로벌 IMG 2 `house-craft-sheet.png` 재생성)
  - `npm run harness -- object-gen-v2 chipset-sheet <chipset> <anchor_pngs...> [--palette ...] [--extract-palette]` (칩셋 IMG 3 `style-sheet.png` + 선택적 `palette.json` 생성)
  - `npm run harness -- object-gen-v2 init-task <task폴더> --chipset <id> --items id:WxH[:이름]... [--phase 0|1]` (v5 컨텍스트 하드캡 ≤4표준/≤2대형 + 비건물 가드 + 3장 레퍼런스 팩 + `primitives.py` 스캐폴드)
  - `npm run harness -- object-gen-v2 init-batch <배치폴더> [--palette <장르팔레트JSON경로>]` (`--palette` 생략 시 기본 `fable-city.json` 기록 — 비-Fable 배치는 반드시 `--palette` 로 해당 장르 팔레트를 명시)
  - `npm run harness -- object-gen-v2 verify <pieces폴더> [--chipset <id> | --palette <json> | --free-palette] [--check-craft] [--forbid-building-footprint]` (이진 알파 `av=0` + `#000000` 금지 + v5 화풍 관문 `dk<=0.85, fl<=0.45`)
  - `npm run harness -- object-gen-v2 verify <pieces폴더> --terrain [--palette <json>]` (바닥·지형 전용: 저대비 `ΔL <= 20.0`, `adj <= 3.2`, 순흑 금지 강제)
  - `npm run harness -- object-gen-v2 verify-terrain <지면마스터폴더> --manifest <manifest.json> --require-vqa <vqa.json>` (64×64 공유 이음매 정밀 테두리·래핑 경사도 + 지면 저대비 상한 + 액체 시퀀스 루프 닫힘·호안/중심 광류 동기화(`SEQ-PASS`, `flowD <= 1`) + `--require-vqa` 해시 결박 `gemini-4-carbon (medium)` 적대적 VQA 1-Cycle 영수증 검증; 발광 용암·물 등 액체 마스터 단독 검증 시 `--liquid` 추가)
  - `npm run harness -- object-gen-v2 terrain list|build|verify|sheet` (키워드 8방 47-블롭 길/수계/바이옴 · 4방 16-마스크 울타리/선로 · 3/4 고저차 단차 팩 생성·저대비 검증(`m_255 std<=12.5, grad<=10.5`, `outer std<=9.5`)·24×32 캐릭터 전경 분리 VQA 시트 출력 — 상세 규격: `references/terrain.md`)
  - `npm run harness -- object-gen-v2 sheet <pieces폴더> --out <qa폴더> [--html] [--before-dir <구형폴더>]`
  - `npm run harness -- object-gen-v2 pack <spec.json> --out <pack폴더> [--palette <장르팔레트JSON경로>]`
  - `npm run harness -- object-gen-v2 sync status|export|import`

## 5대 제작 원칙

1. **형태 3분류 물리 깊이 기반 3/4 탑다운 정사영 원근 (`harness-data/object-gate/view34-pairs.png` · `harness/object-gen-v2/references/` 골드 앵커 필독, `2026-12-07` v2):**
   - 생성 전 반드시 실제 픽셀아트 비교표(`view34-pairs.png`)와 해당 카테고리 골드 앵커(`references/`)를 먼저 읽어 초록(RIGHT) vs 빨강(WRONG) 3/4 계약과 실제 도트 밀도를 함께 확인한다.
   - **절대 금지 투시 오류:** 직육면체 가구·책상·캐비닛·기계·노점의 **1점 투시 사다리꼴(위가 좁아짐)** 및 **아이소메트릭 측면 노출(`side_face_visible`)** 은 영구 금지하며 좌우 외곽은 수직 직선을 유지한다.
   - **물체 형태 3분류(Form-Class Physical-Depth) — 얇은 부품에 5px 벽돌 지붕 강제 금지:**
     - **Class A (두꺼운 박스·가구·카운터·자판기·CRT TV):** 주 몸체 상단에 **최소 5~8px(1×1 소형 ≥4px) 평행 직사각형 윗면** + **1px 앞모서리선** + **1~2px 처마 그림자** + **정면 수직면**을 뚜렷이 분리한다. 원통/기둥/그릇은 타원 캡(≥4px)을 그린다.
     - **Class B (복합형 — 두꺼운 하부 본체 + 얇은 상부 패널·모니터·유리·적층 PA):** 하부 책상/카트/최상단 캡에는 **5~7px 깊은 3/4 윗면**을 주되, **평면 OLED/LCD 모니터·유리 칸막이·간판·스피커 중간 적층부 등 물리적으로 얇은 상부 부품은 1~2px 슬림 베젤·비례 단차를 유지**한다(평면 모니터 위에 5px 회색 브라운관 이마 생성 금지!).
     - **Class C (프레임·원형 파이프·개방형 구조 — 그네·전봇대·철망·가드레일·거울·비계):** 둥근 쇠파이프(`3~4px` 원통 음영)·얇은 좌판(`3px` 윗면+`1px` 앞턱)을 콘크리트 블록처럼 부풀리지 않고, **앞·뒤 다리 깊이 오프셋(뒷다리 상향·암화, 앞다리 하향·명화) + 바닥 접지 투영 그림자**로 3/4 깊이를 표현한다.
   - 좌상단 광원 기준 우하단 접지 그림자(불투명 어두운 바닥 톤)를 둔다.
2. **재질 고유색 외곽선 & Derek Yu 선택적 외곽선(`Sel-Out`, `#000000` 박스 금지):** 모든 재질은 자기 램프의 최암부(`kuro[0]`, `steel[0]`, `navy[0]`, `wood[0]`, `ink[0]`)를 쓰되 사각형이나 수관 전체를 어두운 테두리로 감싸지 않는다. 좌상단 광원이 직접 닿는 수관·바위·결정 상단 윤곽은 밝은 중간톤/하이라이트로 열어 주고(`Selective Outlining`), 최암부 윤곽선은 우하단 그늘·바닥 접지·겹치는 덩어리 사이의 깊은 오클루전 틈새에만 쓴다.
3. **팔레트 100% 잠금(칩셋 `--chipset` / 장르별 `--palette` 지정 필수) & 이진 알파:** 모든 불투명 픽셀은 해당 세계관 전용 잠금 팔레트(`chipsets/<chipset>/palette.json` 또는 `palettes/{fable-city,hunter-gate,murim-wuxia,occult-zombie,wasteland-ruins,gothic-manor,farm-valley,pirate-isles,prehistoric,sengoku-edo,sky-island,snow-north}.json` — 비-Fable 배치에서는 `--chipset` 또는 `--palette` 를 명시해 `fable-city.json` 폴백 황변을 방지!) 허용 RGB 안(`palette_violations == 0`), 알파는 오직 `0` 또는 `255`(`alpha_violations == 0`, 외곽 반투명 AA 금지), `#000000` 화소 `0`개여야 한다.
4. **Derek Yu 도트 조형 5법칙 (`derekyu.com/makegames/pixelart.html` 기반 A/B 실증, `2026-12-13` v3.1):**
   - **① 3D 점토 덩어리 조형 & 실눈 테스트(Clay Volume & Squint Test — Pillow Shading·막대사탕 도형 금지):** 픽셀 선이 아니라 3D 점토 덩어리를 깎는다고 생각하고 좌상단 단일 광원으로 큰 명암 덩어리를 조각한다. 외곽선에서 안쪽으로 동심원 그라데이션을 넣는 **베개 음영(Pillow Shading)**, 평행 등고선 줄무늬(**Banding**), 기하학적 원/타원 막대사탕(`fillEllipse` 구체)·경직된 수직/수평 종이상자(**Cardboard Design**)를 영구 금지한다.
   - **② 뚜렷한 명암 단차 분리(Distinct Value Steps, 재질당 3~4단 핵심 톤):** 한 면에 인접한 7개 램프 색을 촘촘히 나열해 흐릿하게 뭉개지 말고, `양지 하이라이트 · 밝은 중간톤 · 코어 그림자 · 깊은 골/sel-out` **3~4개 뚜렷이 분리된 명도 단**으로 조형해 `1×` 실배율 가독성을 확보한다.
   - **③ Chunky Pixels 법칙(1px 실가지·실뿌리 금지):** 나뭇가지·뿌리·대나무 줄기·새끼줄/금줄·마석 결정·차량 필러 등 모든 돌출 부위는 **최소 `2~5px` 두께**로 그려 양지면과 음지면이 함께 잡히는 3D 입체가 되게 한다(음영을 넣을 수 없는 힘없는 `1px` 실선 돌출 금지).
   - **④ 클러스터 무결성 & `1px` 점묘 디더링 금지(Large Unbroken Clusters — Zero 1px Confetti):** 수관·바위·수피·녹슨 철판은 **`3~8px` 연속 픽셀 클러스터**로 빚고, `hash()` 난수 기반 `1px` 소금-후추 점묘 노이즈나 체커보드 `1px` 디더링을 수관/표면에 뿌리는 행위를 금지한다(내부 경계 코너의 `1~2px` 내부 AA만 허용).
   - **⑤ 계단 깨짐(Jaggies) 제거:** 곡선·사선의 픽셀 단 길이(`4-2-1-1-2-4`)가 단조롭게 증감하도록 다듬고, 의도치 않은 L자 겹픽셀(2px 뭉침)과 외곽 `1px` 여드름 돌기를 제거한다.
5. **컨텍스트 하드캡 v3 · 1회용 소량 백지 워커 + 4개 격리 Hydrogen 4 VQA & Fresh Redraw (`2026-12-13` v3.1):**
   - **10개 1,500줄 괴물 스크립트 영구 금지:** 단일 워커·단일 스크립트에 8~10종을 몰아넣으면 후반부·복잡 소품에서 2px 평면 띠나 픽셀 뭉개짐으로 품질이 급락한다.
   - **워커 1회 컨텍스트 상한(Hard Cap):**
     - 일반 기물(`≤32×48`): **워커 1명당 최대 3~4개** (단일 Python 스크립트 ~400~600줄 이하).
     - 대형·복잡 히어로 기물(`≥48×48` 또는 다주 나무 군상·거목·복합 소품): **워커 1명당 최대 1~2개**.
   - **1회용 백지 세션(One-Shot Disposal):** 워커는 `view34-pairs.png`(8쌍) + 해당 카테고리 `references/` 골드 앵커 2~3개 + 형태 3분류·Derek Yu 조형 5법칙만 읽고 단일 Python(Pillow) 스크립트로 **백지 1-Pass** 생성·`verify`한 뒤 **즉시 종료**한다(같은 세션에서 다음 배치 연속 생성·반복 수정 금지).
   - **4개 격리 적대적 3/4 VQA:** 번들 굽기 전, 2×2 눈금자 시트(장당 최대 **4개 오브젝트**, `1×` 실배율 미리보기 + 확대 좌측 행 눈금자)를 만들어 **시트 1장당 독립된 백지 VQA 워커(`gemini-4-hydrogen` `medium` 등)**가 `view34-pairs.png` 8쌍(차량·폐차 포함 시 `mc-prop-kr-porter-blue-r.png` / `mc-prop-kr-porter-nose.png` Type-C 차량 앵커 동반 필수!)을 기준으로 **진짜 투시·조형 파탄**(사다리꼴·아이소 옆면·Class A 정면 입면도·막대사탕/베개 음영·심한 1px 노이즈/뭉개짐)을 FAIL 처리한다.
   - **FAIL 시 억지 패치 금지 → 백지 소량 Fresh Redraw + A/B 퇴행 가드:** FAIL 품목은 기존 코드를 절대 보지 않는 새 백지 워커가 **1~2개 단위**로 새로 생성하고, `[이전 vs 신규]` A/B 비교 + 독립 VQA 재검증을 모두 통과했을 때만 채택한다.

## 도시(Modern City) 차량·가로수 골드 스탠다드 (비건물 전용)

도시·현대 거리 **비건물** 에셋(차량·가로수·거리 기물)을 제작할 때는 `harness/object-gen-v2/references/`의 도시 표준 앵커(`index.json#urbanStandards`)를 기준으로 삼는다. **(모든 건물·상점·키오스크·노점은 `building-gen` 조립식으로 제작하며, `object-gen-v2` 단품 레퍼런스에서 영구 제거됨.)**

1. **도시 차량 크기 규격 통일 (`mc-prop-kr-porter-blue-r` `5×2` & `mc-prop-kr-porter-nose` `2×3` 기준, `--urban-class` 검증):**
   - 구형 들쭉날쭉한 차량 크기(`5×3` 비대 세단, `3×3` 뚱뚱한 정면 차, `5×2` 압축 버스)를 절대 섞지 않는다:
     - `bike-side`: **`2×2`** (`32×32`) · `bike-nose`: **`1×2`** (`16×32`)
     - `car-side` (승용·세단·택시·경찰차·SUV 가로 측면): **`4×2`** (`64×32` px, 차체 폭 `56~62px` — 1톤 트럭 `5×2`보다 정확히 한 체급 작게)
     - `car-nose` (승용·택시·SUV 세로 정면/후면 주차): **`2×3`** (`32×48` px, 차체 폭 `26~28px` — 구형 `3×3` 금지)
     - `truck-side` (1톤 화물트럭·봉고·승합밴·구급차 가로): **`5×2`** (`80×32` px, `mc-prop-kr-porter-blue-r.png` 기준: 캡 지붕+적재함/방수포 윗면 30~35%, 사선 유리 반사광, 휠하우스·림, 접지 그림자)
     - `truck-nose` (1톤 트럭·승합밴 세로 주차): **`2×3`** (`32×48` px, `mc-prop-kr-porter-nose.png` 기준)
     - `bus-side` (마을·시내버스·소방차 가로): **`6×2`** (`96×32`) 또는 대형 **`7×3`** (`112×48`) · `bus-nose`: **`2×4`** (`32×64`)
2. **도시 가로수 군집 수관 문법 (`mc-c-city-tree-keyaki.png` `3×4` 기준):**
   - 대로형(`tree-boulevard` = **`3×4`**, `48×64`)과 보도 소형(`tree-sidewalk` = **`2×3`**, `32×48`) 모두 매끈한 막대사탕 원형 구체(`fillEllipse`/방사형 그라데이션) 금지.
   - `mc-c-city-tree-keyaki.png`처럼 5~9개의 다층 잎사귀 덩어리(`2~5px` 클러스터, 좌상단 양지 수관·중간 잎주머니·깊은 골 음영), 나무껍질 결이 살아있는 줄기·뿌리(또는 화강석 연석·주철 보호판), 2단 불투명 접지 그림자로 조형한다.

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
3. **버들항(`beodeul`) 형태 문법 + 공유 이음매(`objectgen_v2.terrain`) + 무후광 + 적대적 VQA 1-Cycle 필수 (`2026-12-01`):**
   - 구름/얼룩(Camo Blob)이나 `sin/cos` 수식 등고선 그라데이션 대신 **버들항 8px 단 높이(16px당 2단) 석재 마름질·널빤지·비정렬 둥근 포석·수평 도트 윤슬·다각형 현무암 마그마 균열** 형태를 직접 도트로 조형한다.
   - **4× 축소 액자 단절(`_make_calm_16`) 영구 금지:** `64×64` 원판의 `16`개 부속 칸(`b00..b15`)은 칸 경계(`x∈{0,15}`, `y∈{0,15}`) 화소를 16px 주기로 일치시키고 안쪽 디테일만 변주하며, 46개 변·모서리 칸(`m!=255`)은 `b00`을 1:1 원본 배율로 써서 폭 1~2칸 강/길과 넓은 광장/호수 사이에 단절선이 없어야 한다(`objectgen_v2.terrain.verify_shared_seam_64`).
   - **초록 잔디 테두리 박제 금지:** 수역·용암·독액(`synthesize_basin_47`, 북쪽 3/4 수직 석축·암벽 단면 `4~5px` + `inset=0`) 및 석재·광장·벽돌·흙·모래·설원 바닥(`synthesize_curb_47`, `inset=0` 3/4 연석/베벨)에는 외곽 풀밭 화소를 절대 박지 않아 돌바닥·던전 위에서도 후광이 없어야 한다. 초지·들꽃·이끼 잔디 변종만 `synthesize_turf_47`(버들항 `737` 잔디 직조 일치)을 쓴다.
   - **Carbon 4 Medium 적대적 VQA 1-Cycle 필수:** 모든 지형·액체 배치는 `render_dual_context_qa_card`로 **풀밭 배경 + 석재 배경 이중 합성 시트(넓은 못/광장 + 2칸 좁은 수로/길 + L자 꺾임 + 프레임 스트립)**를 뽑은 뒤, 생성 코드를 보지 않는 독립 `gemini-4-carbon` (`thought_level: "medium"`) 적대적 VQA 에이전트가 5대 결함(① 액자 단절 ② 16px 도장 반복 ③ 잔디 박제 후광 ④ 수식 아메바 얼룩 ⑤ 3/4 단면 입체감 부족)을 검수해 8.0 미만·결함 항목을 1-Cycle 재작화하고 `verify-terrain --require-vqa`를 통과해야만 번들에 굽는다.
   - `spec.json`에서 모든 지형·바닥에 `"place": "ground"`(물 지형은 추가로 `"passage": "blocked"`)를 지정해 하층(`lower`)에 배치한다.

## 3/4 관문(`object-gate`) 및 번들·스토어 규칙

- `pack`이 만드는 `oprn-store-pack/1` 폴더는 에디터 공방에 로컬 에셋으로 바로 가져올 수 있다.
- 공식 번들 시트(`public/assets/...`) 굽기나 스토어 게시에는 여전히 `object-gate` 정책(`Opus 최종 판정` / `사람 허용` / 오너가 직접 지시한 경우 `owner-waive`)이 그대로 적용된다.
