# `video-vqa` 하네스 — 10초 분할 MP4 직접 시청 게임플레이 VQA

## 목적
정지 스크린샷이나 1fps 콘택트 시트(`strip-*.png`)만으로는 프레임 깜박임, 컷신 레터박스 잔존, 급격한 줌 점프, 전투 타겟 전환 겹침, 애니메이션 끊김을 놓친다.
`video-vqa` 하네스는 실제 패키지 플레이어 실행을 Chromium으로 녹화해 **10초 단위 MP4 클립(`clip-01-00s-10s.mp4`, …)** 과 **SHA-256 매니페스트**를 만들고, 멀티모달 에이전트가 **모든 10초 MP4 클립을 직접 시청(`watchedMode: "direct-mp4"`)** 한 뒤 해시 결박 채점표(`verdict.json`)와 HTML 리포트를 남기는 표준 QA·VQA 파이프라인이다.

## 명령

```bash
# 1. 규격·채점 기준 조회
npm run harness -- video-vqa list

# 2. 실제 플레이 10초 MP4 녹화·분할 + SHA-256 매니페스트 생성
npm run harness -- video-vqa record \
  --project-dir <projectDir> \
  --live <live.json> \
  --out <qa/video> \
  [--segment-sec 10] [--no-unlock-battle] [--with-strips]

# 3. 모든 10초 MP4 클립을 직접 시청(read_file)한 뒤 해시 결박 판정 저장
npm run harness -- video-vqa verdict --out <qa/video> --file <input.json>

# 4. 라운드 현황 표 출력
npm run harness -- video-vqa status --dir <qa-runs/round-dir>

# 5. 이미지 리치 HTML 리포트 생성 (html_render 용)
npm run harness -- video-vqa report --dir <qa-runs/round-dir> [--compare <prev-dir>] --out <report.html>
```

## 강제 규칙 (Hard Rules)
1. **직접 MP4 시청 필수**: `verdict` 단계는 `watchedMode === "direct-mp4"` 이고 `video-manifest.json`의 **모든 10초 MP4 클립**이 정확한 `sha256`과 15자 이상의 타임스탬프 소견(`observations`)과 함께 기록되지 않으면 즉시 거부한다.
2. **콘택트 시트 단독 채점 금지**: `strip-*.png`만 보고 채점하거나 클립 일부를 생략하는 것을 금지한다.
3. **전투 스위치가 잠긴 JRPG 자동 해금**: `record`는 기본값(`unlockBattle=true`)으로 퀘스트 스위치에 잠긴 전투 페이지를 QA 세션에서 임시 해금해 100% 실제 턴제 전투 동영상을 녹화한다.
4. **시드·스킬 연동**: 시드는 `harness-data/video-vqa/seed.json`, 에이전트 워크플로 스킬은 `assistant-skills/video-vqa/SKILL.md` 를 따른다.
