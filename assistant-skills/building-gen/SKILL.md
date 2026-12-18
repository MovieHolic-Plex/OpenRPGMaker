---
name: building-gen
description: "Author modular ('조립식') 16px-grid 3/4 architectural part kits (roof/wall/door/window/overlay modular parts + monumental portals + skybridges/piloti/terraces) and assemble diverse S/M/L/XL RPG buildings via OpenRPGMaker's harness/building-gen (`npm run harness -- building-gen`). 모든 건물·건축 구조물(소형 선루·옥탑·포장마차부터 L/XL 랜드마크까지)은 단일 통짜 PNG가 아니라 반드시 조립식 부품 키트로 제작한다. 권장 LLM: Carbon (gemini-4-carbon, medium)."
---

# building-gen — 조립식 3/4 건축 타일셋 & 다중 시공 하네스 스킬

> **핵심 조립식 원칙 (`2026-12-07` 오너 확정, 필수):**
> - **모든 건물·건축 구조물(`S`·`M`·`L`·`XL` 전 체급):** 선장실 선루·옥상 계단실·포장마차·민가·상점부터 대형 랜드마크까지 **절대 통짜 단일 PNG 오브젝트로 그리지 않고 `building-gen` 조립식 부품(`roof_l/mA/mB/r`, `wall_l/mA/mB/r`, `bay_door/window/overlay`)으로 제작**해, 개별 조립 부품(`mod-*`)과 16px 타일 중복 제거 조합본을 함께 굽고 컴포저도 부품 조합으로 시공한다.
> - **`object-gen-v2` 는 소품·가구·차량·수목·난간·지형 전용:** 건물이 아닌 독립 기물·지형에만 사용한다.

## 진입점 & 명령

- **모노레포 서브레포:** `harness/building-gen/` (`MovieHolic-Plex/building-gen` ↔ `npm run building-gen:sync`)
- **잠금 팔레트 (12종):** `harness/building-gen/palettes/{fable-city,farm-valley,gothic-manor,hunter-gate,murim-wuxia,occult-zombie,pirate-isles,prehistoric,sengoku-edo,sky-island,snow-north,wasteland-ruins}.json`
- **골드 앵커:** `harness/building-gen/references/{manor,thouse,gatehouse,great-hall}.png`
- **하네스 CLI:**
  - `npm run harness -- building-gen status`
  - `npm run harness -- building-gen topologies`
  - `npm run harness -- building-gen init-kit <폴더>`
  - `npm run harness -- building-gen verify <kit.json>` (`P1~P6` 부품 관문 + `C1~C4` 단지 조립 관문)
  - `npm run harness -- building-gen assemble <kit.json>` (모듈 조합 PNG 및 보행 격자 생성)
  - `npm run harness -- building-gen sheet <kit.json> [--out <qa폴더>]` (3× 부품 도감 + 2× 인월드 스케일 검수판)
  - `npm run harness -- building-gen pack <kit.json> [--out <pack폴더>]` (Track 1: 16×16 타일 해시 중복 제거 `oprn-store-pack/1` 컴파일)
  - `npm run harness -- building-gen bake [--no-retire]` (Track 1 `oprn-store-pack/1` + Track 2 `public/assets/...` 번들 칩셋·간판·다이제스트 일괄 굽기 및 미참조 구형 건물 공격적 퇴역; 구형 에디터 '공방' 경로는 폐기됨)
  - `npm run harness -- building-gen ledger` (`harness-data/building-gen/ledger.json` 해시 원장 갱신)
  - `npm run harness -- building-gen test`

## 6대 조립 건축 규칙 (기계 관문 `P1~P6` · `C1~C4` 강제)

1. **소형 고밀도 부품만 Carbon 1-Pass 로 작화 (`1×1 ~ 6×3`칸):**
   - 지붕(`roof_left/mid/right`), 남북 박공 날개(`gable_front`, `gable_slope`, **`gable_valley ^`**), 층별 외벽(`wall_left/mid/right`), 층간 코니스/눈썹처마(`band_*`), 창문(`window`), 옥상 상징 크라운(`crown`, `tower_top`)을 모두 `16×16 ~ 96×48`px 안의 선명한 소형 도트로 그린다.
2. **무먹테 재질 명암 (`P2_NO_INK_WALLPAPER`):**
   - 지붕 기와·벽돌·석축 내부에 `ink[0]`/`kuro[0]` 검은 격자선을 긋지 않는다(`interior_dark0_ratio <= 0.28`). 불규칙한 석재 길이(`6, 10, 8, 12px`)와 재질 램프 고유 단차(`ramp[1..5]`)로 조형하고, 반복 조각은 반드시 `mA`·`mB` 2종 이상 변주한다(`P3_SEAM_16`).
3. **박공 정면 & 골(`^`) 물리 결합 (`P4_VALLEY_GEOMETRY`):**
   - 앞으로 돌출된 날개 지붕은 세로 용마루 기준 **왼쪽 사면이 오른쪽 사면보다 밝아야 하며(`top-left light`)**, 본채 지붕과 만나는 `gable_valley` 조각은 `^` 접힘선 위 좌·우 귀퉁이를 투명하게 비워 본채 지붕 결 위에 빈틈없이 물리게 한다.
4. **캐릭터를 압도하는 2층고 대형 문·특수 연결체 (`P5_PORTAL_SCALE`, `P6_BREEZEWAY_CLEAR`):**
   - `L`·`XL` 건물에 오두막용 작은 문(`1×2`)만 달지 않는다. 반드시 `4×3 ~ 6×3`칸(`64~96×48`px — `24×32` 캐릭터 키의 1.5~2배!) 규모의 **`grand_portal` / `canopy_portal`**(주칠 삼문, 2층 통유리 아트리움, 응급실/호텔 돌출 차량 캐노피, 방폭 벙커 대문, 성문 아치)을 포함한다.
   - `skybridge`(2층 구름다리/유리 연결통로)와 `piloti_bay`(1층 기둥 회랑)는 하단 보행/차도 영역을 투명하게 뚫어 실제 맵 바닥 타일 위로 지나다닐 수 있게 한다.
5. **8종 이질 시공 토폴로지 강제 (`C2_NON_BOXY_MASSING`, `C4_TOPOLOGY_DIVERSITY`):**
   - 한 키트에 3채 이상 `L`·`XL` 건물을 정의할 때는 반드시 **서로 다른 3종 이상의 시공 토폴로지**를 섞어야 하며, 발자국 내 열린 중정·하늘·통로 비율이 `>= 10%`여야 한다(네모 상자 통짜 건물 자동 차단):
     - `courtyard_u`: `ㄷ`자 개방 중정 + 월대/계단 + 대형 삼문
     - `skybridge_twin`: 1층 관통 골목/도로 + 2층 구름다리/유리 브리지 쌍둥이 동
     - `asymmetric_tower_l`: 비대칭 `ㄱ`자 전진 날개 + 4~5층 고층 종루/천수각/시계탑
     - `cruciform_portico`: `凸`자 중앙 돌출 박공 대현관 + 측면 필로티
     - `terrace_acropolis`: 석축/화강암 옹벽 + 광폭 중앙 대계단 고저차 단지
     - `canopy_annex`: 고층 본관 + 남향 돌출 대형 차량/마차 캐노피 별관
     - `arcade_hall`: 1층 개방 주막/시장 기둥 아케이드 + 상층 대회당
     - `cloister_quad`: `ㅁ`자 사합원/수도원/캠퍼스 중정 회랑
6. **3/4 오블리크 지붕·망루·첨탑 3대 투영 관문 (`P7`: `radial_34` · `pavilion_34` · `hip_34`):**
   - **정면 입면도(`0°`) 착시 3종 금지:** (1) `／───＼` 꼴로 양옆 세로 처마 없이 끝나는 우진각 지붕(옆면 지붕 실종), (2) 좌·우 세로 처마 없이 1px 꼭짓점으로 끝나는 `△` 사모지붕·큐폴라, (3) 타원비가 얕거나(`ry/rx < 0.42`) 탑신과 폭이 같아 오버행이 없는 연필심 원뿔 첨탑·상판 잘린 원통 망루를 모두 금지한다.
   - **`radial_34` (원통 성가퀴 망루·원뿔 첨탑·돔):** 수평 원은 `ry/rx ≈ 0.48~0.75` 의 깊은 3/4 타원으로 투영하며, 오픈 성가퀴 망루는 `360°` 방사형 쐐기 성가퀴(윗면+북쪽 남향 내벽+남쪽 앞벽) + 움푹 파인 가로 벽돌 바닥과 북서 내벽 그림자 + 코벨 돌림띠를 갖추고, 첨탑·성가퀴 외경이 원통 탑신보다 `>=8px` 넓게 오버행해야 한다.
   - **`pavilion_34` & `hip_34` (사모지붕 망루·큐폴라·우진각 본채 지붕):** 좌·우 바깥 윤곽에 긴 수직 옆처마(`pavilion_34 >= 8px`, `hip_34 >= 20px`)와 안쪽 대각 추녀마루(`／`·`＼`)를 세워 동·서 옆면 지붕(가로 기와 결 `════` vs 정면 세로 골기와 `║║║║`)을 노출하고, 1층 개방 아케이드 내부 소품도 반드시 윗면(테이블 상판·상자 개구부·오크통 타원 뚜껑)과 후퇴하는 실내 바닥면을 그린다.
7. **암색 화강암 접지 기단(`P8 grounded`) · Z/Y 전진 위계 · 내부 무인셋(`0px`) 결합:**
   - **지면 접지 기단(`grounded: true`, 하단 2px 평균 휘도 `botLum <= 95`):** 밝은 회백색·석회암 벽체·대문·회랑 기둥·원통 탑신이 밝은 광장 돌바닥과 같은 톤으로 씻겨 공중에 떠 보이면 불합격이다. 모든 1층 접지 부품(`wall_plinth_*`, `tower_base`, `grand_portal`, `canopy_portal`, `arcade_bay`, `piloti_bay`, `terrace_*`)은 하단 `3~4px`에 암회색 다듬돌 주초석(`r6-05` 기준 확개형 곡면 기단 `B_sag >= 7px`)과 최하단 `1px` 접지 그림자선을 강제하며, 원통 탑신 위의 창문·꽃상자도 반드시 원통 곡률을 따라 휘어져야 한다.
   - **Z/Y 공간 전진 위계 & 내부 이음새(`0`-inset):** 방어 망루·종루·성문 쌍보루·중앙 포티코는 본채 커튼월(`y_keep`)보다 `1~2`타일 남쪽(`+Y`)으로 물리적으로 전진 배치해 위에서 내려다본 입체 전후 관계를 만들고, 날개동과 본채가 맞닿는 **내부 결합선에는 `2px` 여백이 있는 외곽 모서리 타일(`*_l`, `*_r`) 사용을 절대 금지**한다(반드시 `0`-inset `*_m` 조각으로 밀착해 세로 잔디 균열 `0px` 보장).
8. **타일 해시 중복 제거 패킹 & 방식 1 다국어 간판:**
   - `pack`은 모든 조립 단지(`L`·`XL`)와 개별 부품(`mod-*`)에서 동일한 `(16×16 화소, 통행성, 레이어)` 타일을 단일 ID 로 합쳐 시트 용량을 60~80% 절감하고, 무문자 픽토그램 현판 위에 `parts.sign` + 4개 국어(`ko/en/ja/zh`) 라벨을 배선한다.
9. **평옥상 맨사드 9-Slice(`deck_9slice`) · `╱╲` 사선 가변 박공(`P3b`) · 깊은 마루(`porch_span`) · 윗구멍 굴뚝(`P9`):**
   - **평옥상 맨사드(`deck_9slice` + `mansard_left/mid/right`):** 3/4 탑뷰에서 맨사드 지붕은 절대 80px 절벽 치마로 그리지 않는다. 반드시 `1×1` 9-Slice 평옥상 상판(`□` 석재 난간 턱 + 슬래브 줄눈 + 동측 후퇴 치마)이 지붕 면적의 65~75%를 차지하고 남쪽 치마는 `1.5`칸(`~22px`)으로 짧게 끊는다.
   - **`╱╲` 사선 결 가변 길이 박공(`gable_wing`: `gable_valley` + `gable_slope × N` + `gable_front`):** 박공 정면 날개는 얇은 띠가 아니라 박공 빗변과 나란한 `╱`(좌측 양지)·`╲`(우측 음지) 4px 주기 사선 기와결로 그리며(`16px = 4×4px` 수직 무봉합 `P3b`), `slopeRows = 0, 1, 2...` 만 바꿔 돌출 깊이를 자유롭게 늘린다.
   - **깊은 마루·옆계단 테라스(`porch_span`, `terrace_stair`) & 윗구멍 굴뚝(`P9 chimney_topdown`):** 베란다 데크(`porch_left/mid/right`)는 보행 가능(`'B'`)한 세로 널빤지 상판과 기둥 낙하 그림자를 노출하고, 모든 굴뚝(`chimney_topdown`)은 상단 12px 안에 밝은 네모 테두리(`□`, `maxL >= 95`)와 어두운 연기 구멍(`■`, `minL <= 50`)을 함께 드러내야 한다.
10. **전경 통기둥 무결성(`P10 porch_column`, `C5`) & 계단 오버바이트 연속성(`C6`):**
    - **잘린 그루터기 기둥 금지(`P10` & `C5`):** 포치·회랑·차량 캐노피·아케이드 기둥은 절대 1층 바닥에 덩그러니 솟은 `1×2` 말뚝으로 그리지 않는다. 반드시 `porch_column`(`th >= 3`칸, 연속 불투명 수직 기둥줄기 `>= 38px`) 전경 오버레이로 작화해 상단 화소(`gy_top - 1`)가 처마·대들보에 직결되고 하단 화소(`gy_bot + 1`)가 데크·주초석(`┴`)에 안착하도록 조립한다(`C5`).
    - **그림자에 의한 계단 단절 금지(`C6` Stair Overbite):** 포치·대문 아래 어두운 그림자 띠(`P8` 접지 그림자 또는 마루 하부 암흑 공간)가 전면 계단 상단을 가로막아 계단이 끊겨 보이는 현상을 엄격히 금지한다. 계단(`terrace_stair` / 포치 계단)은 반드시 **Overbite(`stairDy=1` 2칸 계단 상단이 마루 코 턱이나 밝은 현관 디딤판에 직결)** 되도록 설계하며, `C6` 관문이 현관-계단 경계의 암흑 단절 띠(`L < 24`)를 기계적으로 차단한다.
