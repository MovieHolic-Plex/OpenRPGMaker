# 인터뷰 선택 배경 하네스 (`interview-scene-bank`)

> **현재 체크포인트 요약 (2026-10-09 R2 이관 기준):** 총 계획 **1,457개** 중 배치 275까지 **1,076개 배포 완료**(381개 남음, 목표 미완성). 빠른 인터뷰(깊이 3 이하 160장)는 `adventure--mission--battle--mystic` 1장(앞 장면 폴백)을 제외한 **159/160장**이 배포되어 있으며, 모든 배경 PNG·WebP·`edit-sources/`는 공개 R2(`https://cdn.openrpgmaker.com/interview-scene-bank/`)에서 서빙된다. 현재 정확한 합격·배포 수는 `npm run harness -- interview-scene-bank status`와 `src/editor/interviewSceneBank.json`이 정본이다.

새 게임 만들기 배경은 게임 저작물이 아니다. 인물 외형을 임의로 고정하지 않고, 실제 인터뷰 질문의 누적 선택을 장면 키로 삼는다. 장르 네 개 × (장르 소개 1 + 답변 접두 경로 363) + 첫 화면 1 = **1,457개**다. 혼합 장르·직접 입력·주인공 설정·추가 메모·수정 요약은 이 숫자에 포함되지 않는다.

## 제작과 검수

`harness-data/interview-scene-bank/seed.json`이 배치 크기 10과 도트·시각 관문을 소유한다. 실제 질문 원본은 `src/editor/projectInterviewScenes.json`, 계획과 스타일 프롬프트는 `src/editor/interviewScenePlan.ts`다. 그림은 기본 제공 image_gen으로 하나씩 독립 요청하며 열 개를 동시에 실행한다. CLI/API 이미지 생성으로 자동 전환하지 않는다.

```bash
npm run harness -- interview-scene-bank plan
npm run harness -- interview-scene-bank batch
npm run harness -- interview-scene-bank import --key romance --image /path/candidate.png --prompt /path/exact-request.txt
npm run harness -- interview-scene-bank import-batch --records /path/generated-records.json
npm run harness -- interview-scene-bank gate
npm run harness -- interview-scene-bank review --key romance --verdict /path/review.json
npm run harness -- interview-scene-bank review-batch --records /path/hash-bound-reviews.json
npm run harness -- interview-scene-bank build
npm run harness -- interview-scene-bank status
```

- `plan`/`batch`의 출력은 `qa-runs/harnesses/interview-scene-bank/`(gitignore)다. `import-batch`의 입력은 `{key,path,prompt,requestContract?}` 배열이다. 원본 PNG와 정확한 생성 요청을 복사하고 SHA-256을 ledger에 기록한다. 장면 키에는 옵션 ID를 쓰며 표시 문구나 배열 인덱스로 파일을 찾지 않는다.
- **같은 키 원본 편집 요청 계약 (`native-edit`, 2026-10-07)**: 고정 프롬프트의 「참고 이미지는 스타일만 / 매번 새 구도」를 빼고, 현재 계획의 정확한 장르·선택·최신 선택·장면 ID 블록과 함께 `Use case: precise-object-edit. Image 1 is the EXACT SAME KEY pixel-art scene to EDIT,` (또는 `Asset type: ONE game-maker interview background…` + `EDIT the attached EXACT SAME KEY native as the sole target.`) 머리말 및 `Target SHA256=<sourceSha256>.`를 기록한다. `requestContract: {version:1,kind:"native-edit",specPromptSha256,sourceSha256}`로 같은 키 이력의 실제 입력 PNG·원래 요청 해시를 검증하고, 입력 원본은 `edit-sources/<SHA>.png`에, 원래 요청은 `harness-data/interview-scene-bank/requests/`에 보존한다. 수정본은 새 원본·새 전체 요청·새 7항목 시각 검수·규격 관문을 모두 통과해야 한다.
- **스타일 v2 규격 (2026-10-04)**: 320×180 정수 확대·64색 파일 제한은 폐기했다. 원본 관문은 **16:9 비율(오차 0.02), 불투명 전체 배경, 원본 해시 불변, 다른 장면과 해시 중복 없음**이다. 도트 스타일 원본 참고는 `harness-data/interview-scene-bank/references/pixel-craft-v2.png`이며 픽셀 표현만 따르고 구도·팔레트는 복제하지 않는다. 보통 크기에서 사각 픽셀 덩어리·계단 윤곽·절제된 명암을 실제 이미지에서 검사하며, 자동 도트 필터로 합격시키지 않는다.
- **시각 검수 JSON**: `sourceSha256`, `promptSha256`, `reviewer`, `findings: []`, `checks` (`pixelArt`, `composition`, `allChoices`, `latestChoice`, `identityUnset`, `noText`, `distinctShot` 모두 `true`). 실제 그림을 열어 이전 장면과 비교해 판단한다. 불확실하면 `false`이며 규격 통과만으로 합격시키지 않는다.
- **재검수·부모 교체 규칙**:
  - 이미 합격한 그림도 결함이 발견되면 같은 원본 해시에 탈락 판정을 기록하고 다시 그린다.
  - 앞 단계 배경이 교체되면 이미 합격했던 뒤 단계도 **교체된 실제 부모 원본**과 다시 비교한다(구도 재탕 시 `distinctShot` 취소).
  - 한 장면은 한 배치 작업에서 최대 3회 시도한다(`status.exhausted` 기록 후 프롬프트 교정). 이 배경은 사용자가 위임한 AI 검수 대상이다.
  - 네 번째 진행 방식부터는 공간 구도를 실제로 바꾼다(예: 한 관계 = 한 쌍 빈 자리와 사적 통로, 여러 갈림길 = 세 만남 공간과 갈라지는 길, 같은 사건 다른 이해 = 맞은편 빈 자리와 다른 창/문 틀).

## 앱 연결 · R2 동기화

**그림은 저장소 밖 공개 R2에 있다 (2026-10-09).** 배경 PNG와 `edit-sources/`는 `.gitignore` 처리하고 R2 버킷 `oprn-public` → `https://cdn.openrpgmaker.com/interview-scene-bank/`로 이관했다. 목록 `src/editor/interviewSceneBank.json`은 `/assets/...` 경로를 유지하며 `src/editor/interviewSceneBank.ts`의 `interviewSceneUrl`이 CDN 주소로 변환한다(Electron CSP `electron/main/protocols.ts` img-src 등록).

- **동기화**: `build` 뒤 `node scripts/content/sync-interview-scenes.mjs push`로 새 배경·미리보기(`full/<이름>.webp` q88 · `thumb/<이름>.webp` 640px q82)·편집 원본을 올린다(키: `.env` 또는 `~/.config/oprn-r2/env`의 `R2_*`). 새 체크아웃에서 `gate`/`build`를 다시 돌리려면 `pull`로 먼저 받는다(`check`는 CDN 존재 확인).
- **빠른 인터뷰 vs 전체 인터뷰**: 「골라서 만들기」는 장르 + 앞 세 질문(깊이 3 이하 160장)만 쓰며 없는 장면은 가장 가까운 앞 장면으로 폴백한다. 깊이 4·5는 「기획 수정」 5문항 창에서 쓴다.
- **배포 조건(접두 경로 무결성)**: `build`는 현재 원본·요청·검수·규격이 유효하고 장르 소개부터 해당 누적 키까지 **모든 앞 단계가 합격**한 키만 `src/editor/interviewSceneBank.json`에 싣는다. 앞 단계가 재검수에서 탈락하면 뒤 단계는 후보·판정을 보존한 채 배포 목록에서 빠진다.
- **요청 사본 보존**: 합격작의 정확한 생성 요청은 `harness-data/interview-scene-bank/requests/<SHA-256>.txt`에 보존하므로 `qa-runs`가 없는 새 체크아웃에서도 배포 PNG와 대조 검증할 수 있다.
- **런타임 조회·프리로드**: `interviewSceneBank.ts`는 답변 텍스트와 고정 옵션 ID가 둘 다 일치할 때만 키를 반환한다(직접 입력·혼합은 신규 생성 경로). 대화마다 현재 장면 + 다음 3선택지(첫 화면 최대 5장)만 미리 디코드하며, 늦은 응답은 토큰으로 차단한다.

## 무결성 및 회귀 검증

- **단위 테스트**: `npm test -- test/cinematicInterview.test.ts test/projectInterviewStartup.test.ts test/startScreenPresetInterview.test.ts --maxWorkers=2 --minWorkers=1`
- **독립 무결성 검사**: `scripts/qa/interview-scene-bank-integrity.py` — 현재 질문 원본의 고정 선택 접두 키를 독립 열거해 계획 수, 배포 키 소속, 앞 단계 누락, 원본/요청/검수 해시 일치를 확인한다.
- **실제 브라우저 전환 확인 시 주의**: DOM URL 교체나 디코드 완료가 아니라 CSS opacity 전환 완료(현재 그림 1, 이전 그림 0) 뒤 스크린샷을 찍어야 전환 중 겹침을 피한다.
