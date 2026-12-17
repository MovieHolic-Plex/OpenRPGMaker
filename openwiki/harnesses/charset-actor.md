# RM2000 캐릭터 GIF 공방 (`charset-actor`)

GPT 6.1 sol high가 정지 4장·걷기 8장, 24×32 캐릭터의 12프레임 전부를 직접 찍는다. 사용자는 걷는 GIF를 보고 남기기/폐기만 결정한다.
머리/몸체 결손·색 키·프레임 구조와 명백한 걷기 결함을 자동 차단하며 별도 모델의 미감 점수를 선택 관문으로 사용하지 않는다.
화면: **http://mdc-server:18314/** · 명령·저장 상세: [실행 지침](../../src/harnesses/charset-actor/README.md).

```bash
npm run harness -- charset-actor produce --count 100 --reference /absolute/reference.png
npm run harness -- charset-actor produce --creatures --count 100 --par 2 --max-review-pending 12
npm run harness -- charset-actor produce --all-sources --distinct-sources --count 100 --par 2 --max-review-pending 12
npm run harness -- charset-actor recipe --source-run RUN
npm run harness -- charset-actor produce --seed-run RUN --count 100 --par 2 --max-review-pending 12
npm run harness -- charset-actor serve --port 18314
npm run harness -- charset-actor export RUN
python3 src/harnesses/charset-actor/harness.py publish-shared
npm run harness -- charset-actor audit --run RUN --refresh-previews
npm run harness -- charset-actor walk-qa --run RUN --out /absolute/evidence-outside-repo
```

## 핵심 계약 · 저장 구조 · 검토 서버

- **진입점과 저장 경로**: `src/harnesses/charset-actor/harness.py`(입력·작업자·설명·공용 등록), `chr.py`(텍스트 격자·기계 검사·PNG/GIF 렌더), `review_server.py`(포트 **18314**, 봉인 도트 도구와 분리된 검토·선택 서버), `web/index.html`(단일 카드 검토 화면).
- **데이터 격리 (`CHR_HARNESS_DATA`)**: 산출물·업로드 원본·파생 칩·결정 journal은 저장소 밖 `~/.local/share/oprn/charset-actor-harness/`(`CHR_HARNESS_DATA`로 재지정)에 보존한다. 격리 테스트/API 실행 시 **`CHR_HARNESS_DATA`와 `OPRN_SHARED_CONTENT_SQLITE`를 모두** 격리한다.
- **자유 저작·12프레임 모델 직접 저작 (`animationMode: model-12`)**: `reviewMode: human`, `strength: free`. `bulk` 기본은 원본 ASCII 격자(`grid`)를 바탕으로 12장을 직접 변형하며 초기 PNG 첨부·추가 조형 지시를 기본에 넣지 않는다(`visualReferences`를 명시한 실험만 첨부). 좌표 부분 수정은 `authoringMode: "pixel-patches-v1"`(`pixel_ops.py`, 명령 기록 `pixel-edits.json` · `model-frames.json.pixelEdits`) + `--batch-size 1`로 실행한다.
- **기계 검사·납품 봉인**:
  - `chr.gate(free)` + `ALPHA_POLICY_VERSION=2`: 구조·빈 프레임·키 색 ±8·원본 불투명 면 삭제·새로 닫힌 내부 투명 구멍(`enclosed(candidate) - enclosed(base)`)·머리 내부 삭제·경계 잘림을 차단한다. 정책 캐시만 무효화하고 같은 그림의 `GATE_VERSION=3` 사용자 선택 binding은 유지한다.
  - `motionPolicy: 1`(`motion.py`): 정지 발끝 기준 사람형 몸통 중앙·다리/발 ROI의 RGBA·공간 경계 변화(각 4px·2줄·2열)와 정지 전체 이동·색 치환·1px 깜빡임을 차단한다.
  - `animalPolicy: 1`(`animal_motion.py`): `--creatures`(번들 Animal 8종 원본) 전용 몸통·발 교대 검사.
  - `delivery.py`: 12장 저작 기록(`model-frames.json`)·좌표 재적용·투명·PNG/RGBA·네 배경 GIF(검정/흰색/체커/잔디)·필수 외형 설명·중복을 대조해 `delivery.json`에 봉인해야 `human_ready`가 참이다.
- **원본 배정·반복 차단·연속 제작**:
  - `--all-sources`: `catalog_sources.py`가 `charsetCatalog.ts` 공급자에서 걷기 호환 21시트 141칸(일반 92 + Animal 8)을 봉인한다(공방/번들 산출물인 `WIZARDING`/`HEROES`/`MODERN`/`SCARLOXY_PEOPLE`/`FANTASY_PEOPLE`은 순환 입력 제외). `--distinct-sources`(`distinct_sources.py`)는 같은 12프레임 픽셀 원본의 재배정을 거절한다.
  - `recipes.py`: 현재 그림 binding의 남긴 12프레임을 봉인해 `--recipe ID` / `--seed-run RUN`으로 변주한다. 도구·모델·원본 해시가 바뀌면 재개를 거부한다.
  - `noveltyPolicy`(`novelty.py` + `body_diversity.py` + `original_monsters.py`): 새 몸 구조 주문에서 12프레임 alpha IoU(≥0.94 또는 ≥0.84 & 구조 변화 ≤0.18)와 4방향 정지 외곽 IoU ≥0.90을 자동 입고 제외하고, 실패 slot을 최대 2회 재저작한다(`novelty-transfers.json`으로 주문 수 중복 방지).
  - `continuous.py`: 검토 대기(`maxReviewPending`, 기본 12) 병목 시 미완성 행만 최대 40종 묶음(`--cohort-size`, `--par 2..6`)으로 연속 제작한다. 전체 동시 예약 상한은 작업당 2명·전체 최대 6명(`studio` 잠금).
- **즉시 응답 검토 UI와 공용 SQLite 자동 등록 (`charset-actor-kept`)**:
  - 한 화면에 한 캐릭터의 4방향 걷기 GIF와 게임 속 이동 GIF를 상시 표시한다(검정 배경 기본, 흰색·체커·잔디 전환). 선택마다 `mutationId`를 localStorage 개별 키에 보관하고 IndexedDB 전송자 잠금으로 직렬 전송해 클릭 즉시 다음 카드로 넘어간다.
  - `review_server.py`는 결정 잠금 안에서 journal을 fsync한 뒤 바로 응답하고, accepted 사본 복구와 `~/.local/share/oprn/shared-content.sqlite`의 `charset-actor-kept` CAS 게시(`publish-shared.mjs`)를 백그라운드 단일 워커로 분리한다.
  - 각 남김 캐릭터는 고정 자산 ID `shared_charset_actor_<24자리 해시>`(RM2000 288×256 시트의 0번 칸 72×128에만 배치, 나머지 7칸 투명, 정지 `pattern:25`, `sprite.type:uploaded`)로 저장되며 `desc.json`(라벨·속성·외형·역할·검색어)과 원본 계보·라이선스를 함께 보존한다.
  - **`sharedCharacters.ts`** 가 공용 캐릭터·얼굴 화면, NPC 그림 선택, `list_npc_graphics`, `list_resources(kind:"charset")`, 고수준 이벤트/동료 컴파일에 같은 설명과 uploaded ID를 공급한다. 폐기·되돌리기는 공용 검색에서 제외하되 이미 프로젝트에 복사된 그림과 이벤트는 보존한다.
  - 그림 해시가 바뀌면 사람의 선택 binding(`effective_decision`)은 무효화된다. `export_kept`는 최신 남김만 RTP 라이선스와 함께 ZIP으로 패킹한다.

## 검증된 걷기 인물의 행동 포즈 (2026-10-06)

`npm run harness -- charset-actor actions produce REQUEST --out DIR`는 같은 하네스의 현재 `human_ready` 걷기 원본에 행동을 추가한다(`CHR_HARNESS_DATA` 격리).
REQUEST는 source(path/sha256), palette, canvas, origin과 poses(id/direction/frames/durationMs/description)를 가진다.
원본 24×32의 접지는 (12,31)이며 출력 origin에 정렬한다. 머리와 발을 보존하고 팔/도구를 직접 저작한다. 원본 걷기·사람의 선택·기존 게시를 변경하지 않으며 넓어진 행동 캔버스를 걷기 CharSet으로 설치하지 않는다.

- `actions.px.json`은 공통 pixelgrid 행 문자열이다. 모델 종료 후 `actions check`가 팔레트·원점·시간·모든 행동 프레임·머리/발 화소 보존·행동 변경·잘림을 검사하고 PNG/GIF를 굽는다. 최대 2회 기술 수정 이력을 보존한다.
- 슈퍼하네스 `theme_actors.py`는 현재 걷기 binding과 행동 receipt의 해시가 모두 일치할 때만 전용 재료 coverage에 연결한다.
- 기존 실행의 manifest는 내용이 같아도 재직렬화하지 않는다(끝 개행 변경도 파일 SHA binding을 끊는다).

## CT·FF6풍 직업 인물 칩 Heroes1 — pick-6 채택 8종의 공용 번들 설치 (2026-10-16)

`argon_part.py`(RTP Actor/People 베이스 칩의 머리·옷·장비만 마스크 안에서 고치는 Argon high 편집)로 만든 후보 중 pick-6에서
사용자가 감독에게 위임해 채택한 8종(양서 기사·원시 전사 소녀·마법사 소녀·고철 로봇·도적 정찰병·연보라 마법사·노장군·무대 가수)을
`Wizarding` 시트와 같은 경로로 번들에 설치했다. 사람 캐릭터 칩이라 3/4 관문(object-gate) 대상이 아니다.

- 입력(재생성 금지): `harness-data/charset-actor/ct-ff6-pick6/<key>/{chip.chr.txt,edit.json,meta.json}`, 명단·순서(덧붙이기 전용): `harness-data/charset-actor/ct-ff6-install.json`.
- 굽기: `python3 src/harnesses/charset-actor/install_ct_ff6.py` (`--check` 화소 동일 확인, 이미 설치된 칸 변경은 `--force` 없이 거절) → `public/assets/generated/charsets/Heroes1.png`(288×256 RGBA, 8명) + `src/assets/heroesCharsets.json`.
- 배선: `src/assets/heroesCharsets.ts` → `charsetCatalog.ts` · `charsetSemantics.ts` · `generatedAssetResourceResolver.ts` · `project/io/resourceReferenceValidation.ts` · `catalog_sources.py`(순환 입력 제외). id `oprn-charset-heroes1`, textureKey `tex_oprn_charset_heroes1`, 그룹 `Heroes`.
- 태그에 원작 상표를 쓰지 않는다. 베이스 칩이 RTP(CC BY 4.0)라 `public/assets/ATTRIBUTION.md` 「Heroes1」 절에 출처·크레딧을 둔다.

## 현대 연애물 인물 칩 Modern1~3 — 24종의 공용 번들 설치 (2026-10-16)

`argon_part.py`와 같은 부분 편집 규칙(상의·하의·신발·머리만 마스크 안에서 고침, 얼굴·피부·손 고정, 소품 없음, Argon high)으로 제작한 현대 연애물 인물 24종(교복 남·여 9 · 캐주얼 남·여 7 · 정장 3 · 카페 점원 3 · 선생·교수 2)을 번들에 설치했다(3/4 관문 대상 아님).

- 드라이버: `romance_draw.py` · `romance_specs.py` · `romance_apply.py` · `romance_reapply.py` · `romance_colorvar.py`(색 변형) · `romance_sheet.py` · `romance_base_sheet.py` · `romance_batch_review.py`.
- 입력: `harness-data/charset-actor/romance-pick1/<key>/{chip.chr.txt,edit.json,meta.json}`, 명단(덧붙이기 전용): `harness-data/charset-actor/romance-install.json`.
- 굽기: `python3 src/harnesses/charset-actor/install_modern_romance.py` (`--check` 화소 동일 확인) → `public/assets/generated/charsets/Modern{1,2,3}.png` + `src/assets/modernCharsets.json`.
- 배선: `src/assets/modernCharsets.ts` → `charsetCatalog.ts` · `charsetSemantics.ts` · `generatedAssetResourceResolver.ts` · `project/io/resourceReferenceValidation.ts` · `project/charsetFamily.ts`(`modern` 계열) · `genreLockCharsets.ts` · `catalog_sources.py`(순환 입력 제외). id `oprn-charset-modern<n>`, 그룹 `Modern`. 출처: `public/assets/ATTRIBUTION.md` 「Modern1-3」.

## 몬스터 세계 사람 칩 ScarloxyPeople1~13 — 변형·재제작·갤러리 4 설치 (2026-10-16~17)

몬스터 수집 장르 잠금은 RTP 사람 칩을 막고 `scarloxy-people` 계열(원본 10명 + 번들 시트 13장)만 허용한다. 사람 칩이라 3/4 관문(object-gate) 대상이 아니다.

- **구성**:
  - **1차 (`ScarloxyPeople1~4`, 25종)**: 스크립트 합성 `scarloxy_compose.py`(레시피 `scarloxy-people/recipes.json`) + Argon 부분 편집 `scarloxy_draw.py` + 구멍 메움 `scarloxy_repair.py`.
  - **2차 (`ScarloxyPeople5~10`, 43종)**: 개선 드라이버 `scarloxy_argon2.py`(마스크 `sanitize()`, `drop_strays`/`fill_holes`, 12프레임 `recolor`, 가장 가까운 칩과 ≥30~45% 차이 `scarloxy_distinct.py`, `argon_http.py` 8318 스트리밍 + `OPRN_LIVE_KEY`) + `lock: true` 스크립트 9종.
  - **3차 (1차 스크립트 12종 중 11종 `redo` 교체)**: `scarloxy_redo.py` + `complete_recolor`(걷기 프레임 전용 베이스 글자 자동 보완) + `SPC_EXCLUDE`로 11종을 얼굴·피부·손 12프레임 고정 검사(`scarloxy_lock.py`) 통과본으로 교체(단원 남 1종만 유지).
  - **4차 (`ScarloxyPeople11~13`, 22종)**: char-gen 갤러리 4 합성 22종을 사용자 선택 그대로 `scarloxy_gallery4.py`로 설치(`lockExempt: "gallery4"` + `expectSlotRgbaSha256` 화소 해시 관문).
- **칸 번호·제거 규칙**: 칸 번호는 **덧붙이기 전용**이다. 칩을 뺄 때는 `harness-data/charset-actor/scarloxy-people-install.json` 행을 `{"vacant": true, key, id, name, reason}`로 표시해 빈 칸으로 두고 다른 칸 화소를 보존한다. 같은 칸을 교체할 때는 명단에 `redo` 표시가 있어야 한다.
- **굽기·배선·검증**:
  - `python3 src/harnesses/charset-actor/install_scarloxy_people.py` (`--check` 화소·명단 동일) → `public/assets/generated/charsets/ScarloxyPeople{1..13}.png` + `src/assets/scarloxyPeopleCharsets.json`.
  - 배선: `src/assets/scarloxyPeopleCharsets.ts` → `charsetCatalog.ts` · `charsetSemantics.ts` · `generatedAssetResourceResolver.ts` · `project/io/resourceReferenceValidation.ts` · `charsetQuery.ts` · `project/charsetFamily.ts`(`scarloxy-people`) · `genreLock.ts` · `catalog_sources.py`(순환 입력 제외). id `oprn-charset-scarloxy-people<n>`, 그룹 `ScarloxyPeople`.
  - 테스트: `test/systemPrompt.test.ts` · `test/genreLockLateRoster.test.ts`(장르 잠금·계열 허용/거절). 출하 QA: `scripts/qa/runtime/scarloxy-people-chips-fixture.mts` + `scarloxy-people-chips.scenario.mjs` · `scarloxy-people-chips-persist.mts`. 출처: `public/assets/ATTRIBUTION.md` 「ScarloxyPeople1-13」(Scarloxy MPWSP01 CC BY 4.0).

## 판타지 직업·마을 인물 칩 FantasyPeople1~25 — `char-gen-v2` 검증 200종 설치 및 RefmapDoll 전량 삭제 (2026-11-28)

독립 저장소 `MovieHolic-Plex/char-gen-v2` (`Carbon`·`Fable` 전용, 공식 RTP 2등신 12프레임 보행 뼈대 + 1단계 기계 관문 + 2단계 독립 12프레임 블라인드 시각 QA)로 양산·검증한 **200종(1차 101종 + 2차 신규 99종, `FantasyPeople1~25.png` 25시트×8칸 만석)** 을 에디터 기본 캐릭터셋으로 설치하고, 이질적 합성이 섞였던 `RefmapDoll1~321.png`(321장 2,567칸 + 옆모습 배틀러 26장)을 전량 제거했다.

- 정본 원본·굽기(`char-gen-v2` 분리 관리): 모노레포 비대화 방지를 위해 원본 `.chr.txt`·QA 영수증·명단(`catalog/fantasy-people-200/`)과 배치/원화 이미지 입력 생성기(`seed-image` · `ref-check`)는 `/home/main/char-gen-v2`에서 관리하며, `char-gen-v2 install-oprn --oprn <OpenRPGMaker> [--check]` 로 `public/assets/generated/charsets/FantasyPeople{1..25}.png` + `src/assets/fantasyPeopleCharsets.json` 화소·명단 일치를 검증·갱신한다.
- 배선: `src/assets/fantasyPeopleCharsets.ts` → `charsetCatalog.ts` · `charsetSemantics.ts` · `charsetQuery.ts`(`people` 분류 및 별칭) · `ai/v2/place/people.ts` · `generatedAssetResourceResolver.ts` · `project/io/resourceReferenceValidation.ts` · `project/charsetFamily.ts`(`fantasy-people` 계열) · `project/assetLicenseAudit.ts`(RTP CC BY 4.0 감사) · `catalog_sources.py`(공방 순환 입력 제외) · `public/assets/ATTRIBUTION.md`.
- **RefmapDoll 전량 삭제 완료(2026-11-28):** 구 `RefmapDoll` 시트·배틀러·설치 스크립트를 물리 삭제했고, 구 저장본 역직렬화 보호를 위해 `src/assets/retiredAssets.ts` 에 은퇴 접두사로만 등록했다. `my-games/starlight-vale/project.json` 의 NPC 4명은 `FantasyPeople` 슬롯으로 교체했다.

## 차세대 자율 파이프라인 `char-gen-v3` 업그레이드 (2026-12-14)

- **독립 레포 · CLI · 스킬**: `MovieHolic-Plex/char-gen-v3` (`/home/main/char-gen-v3`, 글로벌 바이너리 `char-gen-v3`, 스킬 `char-gen-v3`). 기존 `char-gen-v2`는 200종 정본과 함께 `/home/main/char-gen-v2`에 레거시 보존한다.
- **공식 권장 사양**: **`GPT-6.3 Astra` (`gpt-6.3-astra`, `reasoning effort = medium`) · 로컬 Codex CLI 자립 실행** (`gemini-4-carbon` · `fable` 계열 하위 호환).
- **원스톱 실행 및 핵심 관문**:
  - `char-gen-v3 generate --spec <spec.json> --out <dir> --model gpt-6.3-astra --effort medium --concurrency 8` 한 줄로 시드 → 병렬 도트 저작 → 기계 관문 자동 재시도 → EasyRPG·Scarloxy 통합 카나리 디코이 2종 적대적 블라인드 QA → FAIL 슬롯 자동 타겟 수리 → 포즈(`--poses`)·5표정 이중초상화(`--portraits`) → RM2000 시트/`oprn-store-pack/1` 컴파일까지 자립 완주한다.
  - **EasyRPG 앞·뒷모습 팔 스윙(`0b1fc45`)**: 공식 `Template:0`/`Actor` 정본대로 `step 0/2` 하완 폭(`y=22..25`)이 `idle 1` 대비 `2~3px` 안쪽으로 오므라들며 앞손(밝음·`y=24..25`)과 뒷손(`1px` 위·그늘)이 교대 스윙하도록 기계 관문·QA 루브릭을 교정했다.
  - **Scarloxy 중심축 잠금(`f7995d5`)**: `ScarloxyTemplate` 및 `check_scarloxy_gate_12f`에서 `D0/U0`를 `+1px` 정렬해 `x=12.5` 수평축 흔들림을 `0px`로 고정했다.
  - **선글라스/바이저 커스텀 지원(`262a734`)**: `eyewear: true` 또는 `선글라스`/`sunglasses`/`shades`/`visor` 컨셉에 대해 좌우 대칭 다크 렌즈·반사광·옆모습 안경다리 및 `+1px` 강체 바운스 전용 안면 관문을 적용한다.
