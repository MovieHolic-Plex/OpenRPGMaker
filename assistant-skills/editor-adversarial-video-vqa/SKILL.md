---
name: editor-adversarial-video-vqa
description: Author diverse playable RPGs using OpenRPGMaker's REAL in-editor assistant (gpt-6.3-astra medium), inspect 1:1 lossless full-map renders for building placement & tile integrity, record BOTH Editor (Track A) and Packaged Player multi-turn gameplay + telemetry (Track B) as 1280x720 H.264 10-second MP4 clips, directly watch every clip as a ruthless FF6/Octopath critic scoring both craft AND actual gameplay/fun, aggressively fix root-cause Editor & Engine bugs, and deliver embedded MP4 videos + SHA-256 bound verdicts.
---

# `editor-adversarial-video-vqa` (v2.0) — 실제 에디터 조수 제작 · 10초 분할 MP4 적대 VQA · 실전 게임성 채점 스킬

## 절대 규칙 (Non-Negotiable)
0. **🚫 동영상 없음 = 검토 불가 (UNREVIEWABLE · 자동 FAIL / 0점 하드 베토)**:
   - 실제 1280×720 H.264 MP4 동영상(`full.mp4` + 10초 분할 `clip-*.mp4` 전 구간)이 **존재하지 않거나**, 보스전/엔딩 등 핵심 게임플레이가 영상에 녹화되지 않았거나, 모든 10초 클립을 `read_file`로 직접 시청하지 않았거나, 최종 보고에 **실제 MP4를 직접 임베드(`![...](/abs/path/full.mp4)`)하지 않으면 검토 자체가 불가능(UNREVIEWABLE)**하다.
   - 정지 스크린샷·JSON 로그·텍스트 요약만으로 점수 부여나 PASS 판정을 내리는 행위를 절대 금지한다.
1. **실제 에디터 내 조수(`gpt-6.3-astra` medium) 단독 제작**:
   - 헤드리스 더미 스크립트(`build-simple-games.mts` 등)로 가짜 게임을 찍지 않는다.
   - 반드시 실제 로컬 편집기 입력 경로(`wholeGameSession.mjs --v2 --engine codex:gpt-6.3-astra:medium --ai-config harness-data/assistant-capability/ai-configs/local-codex-astra-6-3-medium.json`)로 빈 프로젝트(`createBlankProject`)에서 게임을 제작한다.
   - 라운드마다 **서로 다른 세계관·테마·맵 크기·종횡비**(예: `92×68` 왕도, `104×44` 가로 해안 대가도, `56×88` 세로 협곡)를 강제하고, 비슷한 게임·48×34 소형 박스 맵 반복 시 즉시 감점한다.
2. **원커맨드 풀 QA + 1280×720 H.264 10초 분할 MP4 이중 트랙 녹화**:
   ```bash
   node scripts/qa/adversarial-game-vqa/run-skill-qa.mjs \
     --project-dir qa-runs/<round>/project \
     --live qa-runs/<round>/session/live.json \
     --out qa-runs/<round>/qa-v2 \
     --segment-sec 10
   ```
   - `qa-game/check.mts` (정적 결함 + 자동 플레이 엔딩 도달 검증)
   - `qa-game/render.mts` (전체 맵 무손실 PNG 렌더링 → 건물 배치·그림자·타일 깨짐 1:1 육안 검수)
   - **Track A (에디터)**: 1280×720 H.264 10초 분할 MP4 (`editor-video/full.mp4` + `clip-*.mp4`)
   - **Track B (패키지 플레이어)**: 다중 턴 실전 전투·상점·대화·오프닝 + `gameplayTelemetry` 1280×720 H.264 10초 분할 MP4 (`player-video/full.mp4` + `clip-*.mp4`)
3. **모든 10초 MP4 클립 + 1:1 맵 렌더링 직접 시청 필수**:
   - `player-video/video-manifest.json`과 `editor-video/video-manifest.json`의 **모든 `clip-XX-*.mp4`를 `read_file`로 빠짐없이 직접 시청**한다.
   - `map-renders/render/*.png` 풀맵 원본을 `read_file`로 직접 열어 건물 중복·문 연결·접지 그림자·타일 깨짐·직선 바둑판/기둥 슬롭을 육안 검수한다.
4. **적대적 FF6 / 옥토패스 심사관 채점 — 5대 게임성 지표 + 슬롭 상한선 (`≤55` 하드캡)**:
   - **월드·건축·타일셋·스케일 Veto 상한**: 맵/건물/타일 품질이 슬롭(문 도달 실패, 동일 건물 3회+ 복붙, 빈 들판 1~2채, 46×34 반복, 타일 깨짐, 접지 그림자 누락)이면 **총점 최대 55/100 하드캡**한다.
   - **실전 게임성(재미) 필수 검증 (`gameplayTelemetry` 실측 기반)**:
     1. **전투 긴장감·밸런스**: 다중 턴 실전 전투에서 `partyHpLossPct` 5~70%의 실질적 긴장감이 있는지(`brainless-stomp` 즉각 감점 — 예: HP 514 vs 공격력 45 무긴장 연타).
     2. **전술·경제 체감**: 스킬/마법 선택(`battleUsedSkill`)과 시작 골드·상점 구매(`shopOpened`)가 실제 전투/성장에 의미 있는지.
     3. **탐험 동선·페이싱**: 대형 맵 이동 중 랜드마크·단서·보물상자 밀도가 충분한지(빈 공간 30칸 걷기 감점).
     4. **서사 완결·오프닝/엔딩 회수**: 타이틀·이중 초상화 오프닝·보스 대사·`triggerEnding` 자동 플레이 완주(`blockers === 0`).
     5. **장르·기믹 독창성**: 이전 라운드 복붙("대화→이동→보스" 단조 루프) 감점.
   - **전투 UI 원칙**: 적 HP바 아래에 약점 속성을 상시 스포일러 배지로 깔지 않는다(고전 FF6식 클린 HUD 유지 — 약점은 실제 플레이·타격으로 체감).
5. **실제 MP4 동영상 직접 임베드 & SHA-256 판정 저장 의무**:
   - 판정은 반드시 `validateAndSaveVerdict`로 모든 클립 `sha256`에 결박해 `verdict.json`으로 저장한다.
   - 최종 사용자 보고에는 **실제 녹화된 `full.mp4`를 마크다운 임베드(`![Round N 실기 녹화](/abs/path/full.mp4)`)로 직접 첨부**하고, 무손실 PNG + 텔레메트리 HTML 리포트를 `html_render`로 함께 제시한다.
6. **공격적 루트코즈 수정 & 전체 재빌드**:
   - 결함은 게임 데이터 땜질로 덮지 말고 `src/editor/`, `src/player/`, `src/ai/`, `scripts/`의 근본 코드를 고친다.
   - 수정 후 `npm run typecheck:app && npm run build:fast && node scripts/build-electron.mjs && npm run build:player`로 4대 타깃을 모두 재빌드하고 재검증한다 (`npm run gates`·`vitest`·`git stash`는 로컬 금지).

## 표준 실행 절차
```bash
# 1. 빈 SQLite 프로젝트 준비 후 실제 에디터 조수(gpt-6.3-astra medium)로 게임 제작
node src/harnesses/assistant-capability/node/wholeGameSession.mjs \
  --project-dir qa-runs/<round>/project \
  --out qa-runs/<round>/session \
  --v2 \
  --engine codex:gpt-6.3-astra:medium \
  --ai-config harness-data/assistant-capability/ai-configs/local-codex-astra-6-3-medium.json \
  --turn-timeout-ms 720000 \
  --host-log

# 2. 원커맨드 적대 QA · 풀맵 렌더 · Track A/B 1280x720 10초 MP4 + gameplayTelemetry 실행
node scripts/qa/adversarial-game-vqa/run-skill-qa.mjs \
  --project-dir qa-runs/<round>/project \
  --live qa-runs/<round>/session/live.json \
  --out qa-runs/<round>/qa-v2 \
  --segment-sec 10

# 3. 모든 10초 MP4 클립 및 풀맵 PNG 직접 시청 → SHA-256 verdict.json 저장 → 루트코즈 수정 → 재빌드 → 다음 라운드 반복
```
