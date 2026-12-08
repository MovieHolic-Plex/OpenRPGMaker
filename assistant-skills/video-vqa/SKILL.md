---
name: video-vqa
description: Record real gameplay as 10-second H.264 MP4 clips via the `video-vqa` harness, watch EVERY MP4 clip directly with multimodal video reading (never contact-sheet-only), save SHA-256 hash-bound 100-point adversarial verdicts, and generate Before/After HTML reports.
---

# `video-vqa` — 10초 분할 MP4 직접 시청 적대적 QA · VQA 스킬

## 언제 쓰는가
- 에디터·엔진·조수가 만든 게임(JRPG, 연애, 공포, 추리, 모험 등)을 **실제 플레이 동영상으로 검증·채점**할 때
- 여러 게임을 병렬 라운드로 돌리고, **적대적 동영상 VQA → 엔진/조수 수정 → 머지 → 재검증(Before→After)** 루프를 반복할 때

## 절대 규칙 (Non-Negotiable)
1. **모든 10초 MP4 클립 직접 시청 필수**: `video-manifest.json`의 `clip-01-00s-10s.mp4` ~ 마지막 클립까지 **빠짐없이 `read_file`로 `.mp4` 원본을 직접 열어** 시청한다.
2. **콘택트 시트 단독 채점 금지**: `strip-*.png`나 스틸 몇 장만 보고 점수를 매기지 않는다. 반드시 동영상에서 보이는 **시간축 결함**(깜박임, 컷신 레터박스 잔존, 급격한 줌/카메라 점프, 전환 끊김, 전투 타겟 창 겹침, 대화/선택지 흐름 막힘, 걷기/스프라이트 어긋남)을 타임스탬프(`00:03` 등)와 함께 기록한다.
3. **해시 결박 판정 저장**: 채점은 반드시 `npm run harness -- video-vqa verdict --out <qa/video> --file <verdict-input.json>` 을 통과해 `verdict.json`으로 저장한다. 누락된 클립이나 SHA-256 불일치 시 하네스가 거부한다.

## 표준 실행 절차

### 1단계: 녹화 (이미 `qa/video/clip-*.mp4`가 있으면 생략 가능)
```bash
npm run harness -- video-vqa record \
  --project-dir <projectDir> \
  --live <live.json> \
  --out <qa/video> \
  --segment-sec 10
```
- 자동으로 타이틀 → 오프닝 → 맵1 필드(자동 컷신 종료 대기) → 맵1 NPC 대화 → 맵2 필드 → ESC 메뉴 → 맵2 대화 → 실제 전투(스위치 잠금 자동 해금 + 1턴 공격 연출)를 녹화하고 `full.mp4` + 10초 `clip-XX-YYs-ZZs.mp4` + SHA-256 `video-manifest.json`을 생성한다.

### 2단계: 모든 10초 MP4 클립 직접 시청 (`read_file`)
1. `<qa/video>/video-manifest.json`을 읽어 전체 `clips[]` 목록(`mp4`, `sha256`)을 확인한다.
2. 각 `clip.mp4`를 순서대로 `read_file({ Path: clip.mp4 })`로 직접 시청한다.
3. 필요 시 고해상도 텍스트 판독용으로 `still-1-title.png` ~ `still-7-menu.png`를 보조 확인한다.

### 3단계: 100점 4축 적대적 채점 & 해시 결박 저장
- `uiTypography` (0–25): 픽셀 격자 글꼴 통일(대형 흉상 제외), 창/버튼/타이머/말줄임 무잘림, HUD·목표·컷신 힌트 비겹침, **장르 맞춤 시작(타이틀) UI 차별화 및 비-기본 UI 테마 적용**
  - **필수 감점 — 기본/획일적 시작 UI (P1, -3~-5점)**: 단일 게임에서 미커스터마이징 공장 기본 시작 화면(좌상단 제목 + 좌하단 기본 남색 메뉴 박스)이 그대로 노출되거나, 다중 게임 라운드(4단계 교차 대조)에서 여러 게임이 동일한 타이틀 프레임/레이아웃을 재사용하면 반드시 감점하고 결함(`area: "ui"`)으로 기록한다.
  - **필수 감점 — 기본 UI 그대로 노출 (P1, -3~-5점)**: `menuUiStyle: null` / 기본 남색 유리창 / 기본 파란 RM2000 창을 조선·해적·스팀펑크·사이버펑크·설원 등 세계관에 맞추지 않고 그대로 쓴 경우(`still-1-title.png`, `still-6-battle.png`, `still-7-menu.png`) 반드시 감점하고 결함으로 기록한다.
- `visualsSprites` (0–25): 주인공·동료·NPC 성별/시대/흉상 일치, 타일/소품/맵 줌, 세계관 맞춤 측면 전투 배경(탑뷰 맵·무관 숲/동굴 폴백 감점), 깜박임·레터박스 잔존 여부
- `combatMenuMotion` (0–25): 전투 명령/대상 창 비겹침·무잘림(`명령 n/m` 배지·승리창 EXP 충돌 포함), 애니메이션·걷기·전환 부드러움, ESC 메뉴 테마·직업·장비 정합성
- `narrativeReliability` (0–25): 오프닝(자막/나레이션 공백·기본 템플릿 잔존 금지)→맵1→맵2→전투→엔딩 완결성, 블로커 0, Turn-1 조기 중단/타임아웃 없음, 콘솔 오류 0

아래 형식의 JSON을 임시 파일로 쓰고 `verdict` 명령으로 검증·저장한다:
```json
{
  "gameId": "jrpg2-02-pirate-treasure",
  "title": "황금 해적선과 저주받은 보물섬",
  "watchedMode": "direct-mp4",
  "auditor": "gemini-4-neon",
  "scores": {
    "uiTypography": 21,
    "visualsSprites": 19,
    "combatMenuMotion": 23,
    "narrativeReliability": 21
  },
  "clipAudits": [
    {
      "clip": "clip-01-00s-10s.mp4",
      "sha256": "<manifest의 정확한 sha256>",
      "observations": "00:00~00:01 로딩 후 00:02 타이틀 진입. 금장 픽셀 로고 선명하나 메뉴 버튼은 매끈한 고딕. 00:04 오프닝 진입.",
      "defects": ["00:02 타이틀 메뉴 폰트 불일치"]
    }
  ],
  "defects": [
    { "severity": "P1", "area": "visuals", "timestamp": "00:26", "summary": "맵2 해적 잔당이 주인공 마르코와 같은 칩을 재사용" }
  ],
  "notes": "한 줄 종합 소견"
}
```
```bash
npm run harness -- video-vqa verdict --out <qa/video> --file <verdict-input.json>
```

### 4단계: 다중 게임 병렬 라운드 & 리포트
- **라운드 교차 시작 UI 점검**: 여러 게임(예: 6종)을 병렬 채점하기 전·후에 모든 게임의 `still-1-title.png`를 나란히 대조해, 서로 다른 장르임에도 같은 타이틀 레이아웃/팔레트를 재사용한 게임 쌍이 있으면 해당 `verdict.json`의 `uiTypography`에서 반드시 감점(`-3~-5점`, P1)을 반영한다.
- 여러 게임(예: 6종)은 `invoke_subagent` (`TypeName: "self"`)로 병렬 실행하고, 각 서브에이전트가 1~3단계를 완료하게 한다.
- 집계 및 이미지 리치 HTML 리포트 생성:
```bash
npm run harness -- video-vqa status --dir <qa-runs/round-dir>
npm run harness -- video-vqa report --dir <qa-runs/round-dir> [--compare <prev-dir>] --out <report.html>
```
- 생성된 `<report.html>`은 `html_render`로 인라인 출력한다.
