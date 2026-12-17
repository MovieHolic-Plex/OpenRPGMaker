---
name: editor-adversarial-video-vqa
description: Build diverse simple games using OpenRPGMaker's real editor and tools, record BOTH Editor authoring/Test-Play and Packaged Player gameplay as 10-second H.264 MP4 clips, directly watch every 10-second clip for adversarial QA/VQA, aggressively fix root-cause Editor & Engine bugs, and prove measurable Before→After improvements with SHA-256 bound verdicts and visual HTML reports.
---

# `editor-adversarial-video-vqa` — 에디터 실제작 · 10초 분할 MP4 적대적 VQA · 에디터/엔진 공격적 개선 스킬

## 언제 쓰는가
- OpenRPGMaker 에디터와 플레이어 엔진의 실제 결함·성능 병목·UI/시각 버그를 **간단한 실전 게임 여러 종을 직접 만들며** 끝까지 파헤쳐 고칠 때
- 정지 스크린샷으로 안 잡히는 **시간축 결함**(FOUC 거대 SVG 플래시, 30초 캔버스 스피너 정체, 227MB 미사용 타일셋 프리로드, ESC 메뉴 1프레임 반투명 고스트, 전투 배너 말줄임 잘림, 단축키 힌트 가장자리 잘림, 리소스 404 배지)을 **10초 분할 MP4 직접 시청**으로 잡아내고 공격적으로 수정·재검증할 때

## 절대 규칙 (Non-Negotiable)
1. **실제작 + SQLite 정본**: 최소 3종 이상의 서로 다른 세계관·UI 룩 간단한 게임을 실제 에디터 내 조수(`wholeGameSession.mjs --v2 --engine codex:gpt-6.3-astra:medium`) 또는 도구로 짓고 `qa:game check`로 막힘 0 · 자동 플레이 엔딩 도달을 확인한다.
2. **이중 트랙 10초 MP4 녹화**:
   - **Track A (에디터 저작·DB·저장·재로드·테스트 실행)**: 실제 `scripts/oprn-serve.mjs` 위에서 Chromium 녹화 → 10초 분할 MP4 + SHA-256 매니페스트
   - **Track B (패키지 플레이어 게임플레이)**: 모든 게임에 대해 `npm run harness -- video-vqa record --segment-sec 10` 실행 → 10초 분할 MP4 + SHA-256 매니페스트
3. **모든 10초 MP4 클립 직접 시청 필수**: `video-manifest.json`의 첫 클립(`clip-01-00s-10s.mp4`)부터 마지막 클립까지 **빠짐없이 `read_file`로 `.mp4` 원본을 직접 시청**한다. 콘택트 시트 단독 채점 금지.
4. **월드·건축·타일셋·스케일 Veto 상한 (점수 인플레 엄금)**:
   - 전투/UI/타이틀이 아무리 좋아도 **맵·건물 배치·타일셋 외형이 슬롭(문 도달 실패, 동일 건물 3회+ 복붙, 건물 1~2채 빈 들판, 테두리 일렬 복붙 나무, 부유/벽 뚫린 소품, 건물 접지 그림자 없는 스티커 배치, 42~48×34 획일 우표 크기 반복)**이면 **총점은 최대 55/100 하드캡**한다.
   - 라운드마다 **대형 맵(예: 84×62~108×74 다구역 도시, 100×44 횡축 대가도, 54×88 종축 등반)**과 종횡비 다양성을 반드시 검증하고, 46×34 복제 패턴이 나오면 즉시 감점·수정한다.
5. **공격적 루트코즈 수정**: 결함을 발견하면 게임 데이터 땜질로 덮지 말고 **에디터(`src/editor/`) · 엔진(`src/player/`, `src/battle/`, `src/styles/`) · 인프라(`vite.config.ts`)의 근본 원인**을 고친다.
6. **Before → After 재녹화·재시청 증명**: 수정 후 반드시 재빌드(`npm run typecheck:app && npm run build:fast && node scripts/build-electron.mjs && npm run build:player`) → 새 라운드 폴더에 재녹화 → 새 10초 MP4 전수 직접 시청 → SHA-256 결박 `verdict.json` 저장 → 무손실 640×360 PNG 기반 Before/After HTML 리포트를 `html_render`로 보고한다.

## 표준 6단계 실행 루프

### 1단계: 번들 빌드 & 다양한 간단한 게임 3종 이상 제작 + 정적/자동플레이 QA
```bash
npm run typecheck:app && npm run build:electron && npm run build:fast && npm run build:player

# 3종 간단한 게임(설원 JRPG · 고딕 추리 · 해적 모험) SQLite + live.json 생성
bun scripts/qa/adversarial-game-vqa/build-simple-games.mts --out qa-runs/<round-before>

# 막힘·기본값 누출·시각 공백·자동 플레이 엔딩 완주 검증
for g in 01-snow-jrpg 02-gothic-mystery 03-pirate-adventure; do
  bun scripts/qa-game/check.mts qa-runs/<round-before>/$g
done
```
- `check.mts`에서 도구 실패(`map-too-small` 등), 로더 거부, `visual-void`, `default-leak-*`가 나오면 **즉시 에디터/엔진 결함 목록에 기록**한다.

### 2단계: Track A(에디터) + Track B(게임플레이) 10초 MP4 병렬 녹화
```bash
# Track A: 실제 에디터(oprn-serve.mjs) 저작 · DB · 맵 전환 · 저장/재로드 · 테스트 실행 10초 MP4
node scripts/qa/adversarial-game-vqa/record-editor-vqa.mjs \
  --project-dir qa-runs/<round-before>/01-snow-jrpg/project \
  --out qa-runs/<round-before>/00-editor-authoring/qa/video \
  --segment-sec 10

# Track B: 각 게임 패키지 플레이어(타이틀→오프닝→맵1→대화→맵2→ESC메뉴→전투) 10초 MP4
for g in 01-snow-jrpg 02-gothic-mystery 03-pirate-adventure; do
  npm run harness -- video-vqa record \
    --project-dir qa-runs/<round-before>/$g/project \
    --live qa-runs/<round-before>/$g/live.json \
    --out qa-runs/<round-before>/$g/qa/video \
    --segment-sec 10
done
```

### 3단계: 모든 10초 MP4 클립 직접 시청 & 적대적 채점 (SHA-256 해시 결박)
1. `00-editor-authoring` 및 모든 게임의 `qa/video/video-manifest.json`을 읽고 전체 `clips[]`를 확인한다.
2. **모든 `clip-XX-YYs-ZZs.mp4`를 `read_file`로 직접 시청**하면서 타임스탬프(`00:03`, `01:06` 등)별 결함을 적대적으로 기록한다.
   - **에디터 점검 초점**: 부팅·캔버스 첫 페인트 지연, 모달 오픈 시 미스타일 SVG/FOUC 플래시, DB 미리보기 공백, 워터마크·레이아웃 겹침, 저장/재로드 복원, 테스트 실행 진입/동작.
   - **엔진/플레이어 점검 초점**: 미사용 타일셋 과다 프리로드(부팅 지연), 404/누락 리소스 배지, 게임 간 타이틀 화면 중복, HUD·조작 힌트 겹침, ESC 메뉴 1프레임 반투명/초상 지연, 전투 단축키 힌트 잘림, 전투 상단 배너 말줄임 잘림, 주인공 필드/초상/전투 스프라이트 불일치.
3. 각 트랙마다 `watchedMode: "direct-mp4"` + 모든 클립의 정확한 `sha256`과 15자 이상 타임스탬프 소견을 담은 JSON으로 해시 결박 판정을 저장한다:
```bash
npm run harness -- video-vqa verdict --out qa-runs/<round-before>/<id>/qa/video --file <verdict-input.json>
```

### 4단계: 에디터 · 엔진 · 인프라 공격적 수정
- P0(부팅/프리로드/크래시/FOUC/404/하네스 마비) → P1(UI 잘림/겹침/스프라이트 불일치/기본값 누출) 순으로 근본 코드를 수정한다.
- 수정 원칙 및 상세 체크리스트는 `references/rubric-and-fixes.md`를 참고한다.
- 코드 수정 후 반드시 타입체크와 번들 재빌드를 통과한다:
```bash
npm run typecheck:app && npm run build:fast && npm run build:player
```
- `npm run gates` / `vitest` / `git stash`는 로컬 에이전트에서 실행하지 않는다(CI 전용 — `openwiki/quickstart.md`).

### 5단계: After 라운드 재빌드 · 재녹화 · 전 클립 직접 재시청
- 새 폴더 `qa-runs/<round-after>`에 1~3단계를 **동일한 규격(10초 분할 MP4 + 전 클립 직접 시청 + SHA-256 해시 결박 `verdict.json`)**으로 다시 수행한다.
- P0 결함이 남았거나 Before 대비 점수가 정체되었으면 4~5단계를 한 라운드 더 반복한다.

### 6단계: Before → After 이미지 리치 HTML 리포트 생성 및 인라인 보고
```bash
npm run harness -- video-vqa status --dir qa-runs/<round-after>
npm run harness -- video-vqa report \
  --dir qa-runs/<round-after> \
  --compare qa-runs/<round-before> \
  --out qa-runs/<round-after>/before-after-report.html \
  --title "Editor & Engine Adversarial Video VQA (Before → After)"
```
- 생성된 HTML 리포트(또는 커스텀 이미지 리치 비교 카드)를 `html_preview`로 높이 검증 후 `html_render`로 인라인 출력한다.

## B급 게임 5분 고속 생산 & 선박·맵 다양성 게이트 (STEP 1~3)
- **선박 7종 아키타입 + 5종 기후 자동 변주**: `compose_pirate_isles_map({ kind: "deck" | "ship", shipStyle, weather, seed })`
  - `shipStyle`: `pirate`(해적 갤리온) · `merchant`(대형 상선) · `navy`(해군 전함) · `ghost`(유령선) · `passenger`(여객·연회선) · `sloop`(소형 슬루프/어선) · `boarding`(쌍선 접현 전투 갑판). 생략 시 맵 이름 추론 또는 프로젝트 내 미사용 스타일 자동 분산 + FNV-1a 자동 시드(`src/editor/tools/composerSeed.ts`).
- **원클릭 B급 게임 스캐폴드**: `scaffold_quick_game({ genre, title, seed, world, shipStyle, weather, uiLook })`
  - 5대 장르(`voyage` · `village-dungeon` · `mystery` · `survival` · `expedition`) × 12+ 세계관 × 7종 선박을 1회 호출로 `qa-game check` 막힘 0 · 경고 0 · 엔딩 도달 가능 상태로 조립한다.
- **자동 다양성 + B급 공장 QA 게이트**:
```bash
bun scripts/qa/adversarial-game-vqa/diversity-gate.mts --out qa-runs/step3-diversity
```
  - 7연속 기본 선박 생성 시 고유 스타일 7/7, `unreachable=0`, 쌍별 타일 차이 ≥ 20%, 렌더 픽셀 차이 ≥ 15%, 6종 B급 게임 전부 `blocker=0 · warning=0 · endingReached=true`를 기계 검증한다.
