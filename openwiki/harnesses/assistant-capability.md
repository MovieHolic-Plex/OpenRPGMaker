# 조수 기능별 수행 검증 (`assistant-capability`)

목적은 자연어 요청의 실제 충족, 기존 콘텐츠 보존, 플레이 가능성, 저장 내구성과 완료 보고의 사실성을 기능별로 확인하는 것이다. core 묶음은 골렘·왕 칩 선택·조회·계획·NPC 첫 대사·이동·삭제·아이템 가격·맵 이름·숙박 요금·선택지·일회성 보상 12개다. seed의 `coverageGaps`는 미측정 기능이며 통과로 집계하지 않는다.

`npc-golem`/`npc-king`는 기존 NPC의 첫 페이지 외형만 바꾼다(골렘 `monster2#4=73`, 왕 `people3#0=25`). 선택 후보 PNG를 포함한 실제 제공자 응답 완료 영수증, 그 외 전체 콘텐츠 보존, 기존 대사/재대화, SQLite 저장·새 context 재로드와 실제 그림을 별도로 검사한다. `self-check`는 틀린 시트·칸 번호를 프레임으로 쓴 반례를 거절한다. 로딩 관문은 공유 머신 경합을 고려해 최대 6분 기다리며 준비 상태를 우회하지 않는다.

## 단계

```bash
npm run build:packaged
npm run build:electron
npm run harness -- assistant-capability list
npm run harness -- assistant-capability prepare --out qa-runs/harnesses/assistant-capability/<새 실행>
npm run harness -- assistant-capability self-check --out qa-runs/harnesses/assistant-capability/<새 실행>
npm run harness -- assistant-capability self-check-runtime --out qa-runs/harnesses/assistant-capability/<새 실행>
npm run harness -- assistant-capability run --out qa-runs/harnesses/assistant-capability/<새 실행>
# 또는 run --case npc-line (이미 실행한 시도 덮어쓰기 금지)
# 남은 과제만: run --skip-completed
# 관측 장애 교정 후 같은 저장 결과만: recheck --case npc-line
# 렌더 준비 조기 관측 보정: recapture --case npc-line [--refresh-after]
npm run harness -- assistant-capability report --out qa-runs/harnesses/assistant-capability/<실행>
npm run harness -- assistant-capability aggregate --sources <실행1>,<실행2> --out <집계>
```

모델은 제품의 인증된 기본 선택을 사용한다. provider/model/runId는 실제 POST에서 읽어 기록하며 키·쿠키·접속 코드·private reasoning은 보고서에 넣지 않는다. 환경/인증 문제는 수행 실패와 구분해 근거를 남긴다. 턴 deadline 후 취소하고 해당 실행의 호스트·워커 process group을 종료한다. `recheck`는 이전 결과/플레이 증거를 `verification-history`에 보존하고 같은 SQLite SHA의 결과만 다시 관측한다.

## 판정

- **execution**: 실제 입력창 POST와 Pi done, 편집기·모델 오류 여부. done 앞에 error가 나왔으면 완료 신호만으로 통과하지 않는다.
- **requirements**: 사전에 정한 정확한 결과(같은 ID 수정, 두 분기, 요금과 안내 일치 등).
- **adversarial**: 허용된 필드만 원래대로 되돌린 뒤 전체 프로젝트 기준본과 비교한다. 다른 맵/이벤트/페이지/조건/그림/레코드/시작 상태를 바꾸면 실패다. 실제 플레이는 재대화·양쪽 선택·취소·거절/수락·맵 재진입의 반례를 추가로 확인한다.
- **runtime**: 전용 `startPlayerQaServer`/`runRuntimeQa`로 `player.html`과 export shim을 사용한다. SQLite 실제 타일 blob을 SHA 검사 후 복원하고 `prepareWebExport` 투영을 그대로 거친다. 실제 방향·대화·키 입력으로 검증하며, 여관은 `inn-scene`/`inn-wake`를 쓴다.
- **persistence**: 같은 project ID·SQLite SHA와 새 context가 호스트에서 실제 load한 응답의 맵/DB를 비교한다. 메모리 결과나 JSON export만으로는 합격하지 않는다.
- **visual**: 변경 화면·재로드 화면·필수 플레이 화면을 실제로 읽은 독립 검수 영수증. 캡처 성공이 시각 합격을 뜻하지 않는다.

필수 gate 실패는 전체 실패다. 하나라도 pending이면 미검증이고, 미실행/환경 차단을 분모에서 숨기지 않는다. 공용 라이브러리 판본만 바뀌어 `meta.bootNormalization.lib`만 달라졌다면 저장 게이트는 환경 차단으로 둔다(새 `prepare`는 과제별 공용 SQLite 사본으로 판본 고정). `aggregate`는 입력 전 기동 장애와 최초 실제 모델 시도를 구분해 각 기능의 첫 native POST 시도를 선택한다. `self-check`·`self-check-runtime`은 검증기 교정 결과이며 실모델 성공률이 아니다.

## 작은 명령 50개 및 명령 가족 500개 매트릭스

- **50개 매트릭스** (`harness-data/assistant-capability/command-matrix.json`):
  - `matrix`: contract-only 계약 검증(실모델·재로드·플레이·시각 0건).
  - `matrix-tools`: 격리 fixture에서 실제 `runTool` 호출 계약 검증.
  - `matrix-live` / `matrix-ui-all`: 실제 `ai-input` 제출 + scripted `/v1/agent/run` 적용 + SQLite 저장/재로드 검증.
  - `matrix-native`: 50개 명령을 명령마다 새 SQLite fixture(`matrixNativeSpec.ts`)와 새 호스트에서 실제 provider 응답으로 실행한다. `judge()`가 계약 + 보존을 저장 문서 전/후로 비교한다.
    - 이벤트 선택 setup은 `__oprnRegionTaskHarness.selectEvent`, 편집 이력·되돌리기는 `list_edit_history` / `revert_last_edit`(`data.clientUndo` → `undoMapEdit()`).
    - 모델 고정: `MATRIX_NATIVE_MODEL` + `MATRIX_NATIVE_EFFORT`(`off|low|medium|high|xhigh|max`, 미지원 값은 실패). 필터: `MATRIX_NATIVE_ONLY`, `MATRIX_NATIVE_START/LIMIT`, `MATRIX_NATIVE_TIMEOUT_MS`, `HARNESS_DIST_DIR`.
    - 오프라인 재판정: `npx vite-node --script src/harnesses/assistant-capability/node/matrixNativeRescore.ts -- <결과 폴더…>`.
  - `matrix-score`: 텍스트·비전 모델로 50개 명령의 자연어 이해·판단·시각 품질을 별도 채점(`qualityGate: pass|fail`).
- **명령 가족 500개 (가족 100 × 변형 5)**:
  - 등록: `src/harnesses/assistant-capability/node/families/{types.ts,index.ts,GROUPS.md}`.
  - 명세 생성: `npm run harness -- assistant-capability matrix500-spec` → `harness-data/assistant-capability/command-matrix-500.json`.
  - 자기검사: `matrix500-selfcheck --out <새 폴더>` (가족별 정답 통과 · 오답 실패 · 쓰기 무변경 실패 확인).
  - 실행: `MATRIX_NATIVE_SPEC=500 npm run harness -- assistant-capability matrix-native --out <새 폴더>` (`dist-electron/browser-bridge.js` 필요).
- **OpenAI-Compat 모델 고정 (`matrixNative.ts` `COMPAT_PINS`)**:
  - InferHub: `MATRIX_NATIVE_PROVIDER=openai-compat:inferhub MATRIX_NATIVE_MODEL=deepseek-v4.1-flash` (`INFERHUB_API_KEY`, `low|high|max`, `off` 거절).
  - 무료 oc: `MATRIX_NATIVE_PROVIDER=openai-compat:oc MATRIX_NATIVE_MODEL=deepseek-v4.1-flash-free` (`OC_API_KEY`, `low|high|max`).
  - 유료 deploy: `MATRIX_NATIVE_PROVIDER=openai-compat:deploy MATRIX_NATIVE_MODEL=deepseek-ai/deepseek-v4.1-flash-1017` (`DEPLOY_API_KEY`, `contextWindow: 600000`).
- **500 실측 재채점 규칙**:
  - `prompt_inspection` 누락은 보고 플래그(`effort: "unverified"`)이며 정답을 실패시키지 않는다.
  - `done` 이벤트 + 오류·취소 없음이 턴 종료 조건이다(되묻기 턴은 도구 0회 허용).
  - 동반 편집 경계: 편집한 문 옆 1~2칸 통행 열기(`gateUnsealCells`), 전이 사이 `wait` 1회, 두 맵 사이 `mapConnections` 1건, 왕복용 새 상대 문·`troops`/`enemies`/`switches` 추가만 허용.
  - 도달성 판정은 문 명령 존재가 아니라 걸어서 닿는지(`reachableMaps`) 기준이며, 읽기 답변은 부정문(「막힌 칸은 없습니다」)을 걷어낸 뒤 판정한다.

## 작은 일 30가지 (`small-jobs`, v2 일 단위 측정)

조수 v2의 도구·분류·완료 판정을 고칠 때 전/후를 재는 핵심 벤치마크다. **일마다 기계 판정(통과/까닭) · 도구 호출 · 시간 · 토큰 · 지시문 글자 수 · 처음 실린 도구 수 · 턴 «완료» 여부**를 남긴다.

- **코드**: `src/harnesses/assistant-capability/node/smallJobs/` — `fixtures.ts` · `checks.ts` · `checkSupport.ts` · `checksData.ts` · `checksPlay.ts` · `checksGenre.ts` · `checksGenrePlay.ts` · `checksDb.ts` · `checksStart.ts` · `suite.ts` · `selfcheck.ts` · `run.ts` · `report.ts` · `freezeFixture.ts` · 입구 `smallJobsEntry.ts`.
- **묶음 5종**:
  - `--set 1`(기본): `harness-data/assistant-capability/small-jobs.json` (30가지 — 이동·NPC·상점·상자·표지판·문·대사·이름·BGM·전투·퀘스트·채우기).
  - `--set 2`: `small-jobs-2.json` (35가지 — 세이브·아이템·적·파티·대화 조건·선택지·NPC 이동·시작 위치·타이틀/게임오버·맵 속성·정리·음악·컷신·의뢰·상점 재고).
  - `--set 3`: `small-jobs-3.json` (36가지 — 비-JRPG 장르 장치: 추리·연애·달력·공포·농장·경제·몬스터 수집·퍼즐·액션·다중 엔딩·생존).
  - `--set 4`: `small-jobs-4.json` (8가지 — 자료집 일괄 수정·미사용 정리·배수 조정·직업/스킬·자동 전투 끄기, 픽스처 `dbsmall`).
  - `--set 5`: `small-jobs-5.json` (6가지 — 새 게임 첫 생성 MVP 3~5맵 및 다음 지역 확장).
- **모델 지정**:
  - **조수 출하 기본(2026-11-28 오너 결정, GPT-6.2 Sol · high)**: `--model local-codex-sol-6-2-high` (`harness-data/assistant-capability/ai-configs/local-codex-sol-6-2-high.json`, 로컬 Codex CLI 단일 모델).
  - 비교용: `--model local-claude-sonnet-5-5-high` · `--model local-claude-opus-medium` · `--model terra-high`(생략 시 기본값 — 구 기준선 비교용). **모델이 다른 판의 숫자를 한 표에 섞지 않는다.**

```bash
npm run -s build:fast && node scripts/build-electron.mjs
npm run harness -- assistant-capability small-jobs-selfcheck [--set 2|3|4] [--out <폴더>] [--only id,가족]
npm run harness -- assistant-capability small-jobs [--set 2|3|4|5] --model local-codex-sol-6-2-high --v2 --out <새 폴더> [--only id,가족] [--skip-completed] [--timeout-min 10]
npm run harness -- assistant-capability small-jobs-report --run <그 폴더> [--before <앞 실행 폴더>] [--html <출력.html>]
npm run harness -- assistant-capability small-jobs-rescore --run <그 폴더>
```

### 시작 상태(픽스처)

| id | 무엇 |
|---|---|
| `blank` | `createBlankProject()` 그대로 — 빈 맵 한 장 |
| `starter` | 「잿불 마을 이야기」: 풀밭 마을(24×18, 주민 3명: 꼬마 미루·여관 주인 마사·파수꾼 데릭) + 미연결 「동쪽 들판」 |
| `built` | 조수 v2가 실제 제작한 6맵 게임 《얼음 아래의 노래》 얼린 스냅숏(`small-jobs/built-game.json.gz`, 생성 그림 6장·공용 도장 제거) |
| `dbsmall` | `--set 4` 전용: 빈 프로젝트의 기본 자료집을 소형화(끊긴 참조 0, 미사용 스킬 8·아이템 6 포함) |
| `startScreen` | `--set 5` 전용: `createProjectStartSeed(choiceId, …, 'ai')` + `startScreenPrompt` |

### 판정 · 자기검사 · 실행기 계약

- **저장 문서 전/후 기계 판정 (`runCheck`)**: 모델 판정자·도구 이름 없이 저장 문서 전/후만 본다.
  - `outcome`: 요청 결과 충족. 엔진의 `resolveEventPage`·`evalCondition`으로 말 걸기(`interact`)·선택지 갈림(`playPaths`)·맵 진입(`entryRuns`)·장르 명령(`presentItem`·`changeFriendship`·`giveMonster`·`inputNumber`·`timer`·`triggerEnding`·`gameOver`·`gotoLabel`)을 따라간다.
  - `damage`: 시키지 않은 파괴(맵·이벤트 삭제, 다른 이벤트 이동, 맵·게임 이름 변경, 시작 위치 변경, 허락 없는 새 맵)는 결과가 맞아도 불합격(`allow.startPos` · `allow.firstBuild` 등 명시 예외만 허용).
  - `sideEdits`: 요청 밖 변경 기록(공용 라이브러리 `shared_*` 제외).
- **자기검사 (`small-jobs-selfcheck`)**: 일마다 ① 무변경 불합격 ② `reference`(및 `accept`) 합격 ③ `wrong` 전부 불합격 ④ 정답+파괴 불합격. CI: `test/smallPfx65.test.ts`(묶음 1·2·4) · `test/smallJobsThirdSet.test.ts`(묶음 3).
- **실행기 (`small-jobs`)**:
  - 일마다 새 SQLite 프로젝트 → `wholeGameSession.mjs`(실제 `ai-input` · `--v2` · `--ai-config`, 동시 최대 2, 일당 상한 10분, 되물으면 「좋아, 네가 판단해서 진행해 줘.」 1회 응답) → 저장·새 컨텍스트 재로드(`rendererEqual`) → 판정.
  - `timeline`/`handoffs`에 `render_request`·`checkpoint`·`client_status`를 기록해 정지 지점을 추적한다. `--host-log`는 0600으로 저장(공개 금지).
  - 상태: `pass`(판정 합격 + 재로드 일치 + 시간 안) · `fail` · `timeout`(통과 불가) · `infra`(도구 0 + 오류 또는 `neverStarted` — 모델 호출 0·도구 0·done 없음; 판정이 통과여도 조수 결과로 세지 않음).
  - `small-jobs-rescore`는 모델 없이 `before/after.json.gz`를 재판정하고, `small-jobs-report --before <앞 실행>`은 회귀·개선·거절 수를 전/후 대조한다.

### 묶음별 가족·판정 요약

- **묶음 1 (`--set 1`, 30가지)**: `move`(3, `eventMoved`) · `person`(3, `newNpc`) · `shop`(3, `shop`) · `chest`(3, `giveOnce`) · `sign`(3, `textSpot`) · `door`(2, `transferLink`) · `dialogue`(2, `lineChanged`/`innPrice`) · `rename`(3, `gameTitle`/`mapRenamed`/`eventRenamed`) · `bgm`(2, `mapBgm`) · `encounter`(2, `battleEvent`) · `quest`(2, `giveOnce`/`itemGatedText`) · `fill`(2, `dressed`). 오분류 실측 문장 4건(`rename-title-built`, `sign-ending-built`, `move-npc-left2`, `shopkeeper-blank`) 포함.
- **묶음 2 (`--set 2`, 35가지)**: `save`(`serviceSpot`) · `itemdata`(`recordFields`) · `enemy`(`recordFields`/`bossFight`) · `party`(`recordFields`/`startState`/`joinsParty`) · `gate`(`talkGated`) · `choice`(`paidHeal`/`choiceBranches`) · `behave`(`npcMovement`) · `start`(`startAt`) · `screens`(`projectField`) · `mapprop`(`mapWeather`/`mapDark`/`mapField`/`randomEncounter`) · `tidy`(`eventRemoved`/`giveOnce`/`textReplaced`) · `sound`(`projectField`/`battleMusic`) · `cutscene`(`onEnterOnce`) · `questlog`(`questFlow`) · `stock`(`shopStock`).
- **묶음 3 (`--set 3`, 36가지)**: `mystery`(3) · `romance`(4) · `calendar`(4) · `horror`(5) · `farm`(5) · `economy`(2) · `monster`(3) · `puzzle`(4) · `action`(2) · `endings`(3) · `survival`(1). 장르 도구 재고는 `openwiki/assistant-v2-genre-tools.md` 참조.
  - 실행 중인 체크아웃의 소스를 실행 도중 고치지 않는다(워커가 `scripts/oh-my-pi-worker.ts` 소스에서 실행되므로 기준선이 오염된다).
- **묶음 4 (`--set 4`, 8가지, `checksDb.ts`)**: `unusedRemoved` · `scaleAll` · `recordsEdited` · `classAndSkills` · `fieldsEqual` · `rewriteAll` (CI: `test/smallPfx65.test.ts`).
- **묶음 5 (`--set 5`, 6가지, `checksStart.ts`)**: `mvpStart`(3~5맵, 시작에서 전 맵 도달, 엔딩 없이 멈춤, `mvp_reached` 1회 완주, 다음 할 일 안내) · `regionAdded`(기존 맵 바닥 변경 ≤10%, `checkFrom: "lastTurn"`).

## 조수가 깐 맵의 적대적 그림 검수 (`map-vqa`)

조수가 깐 맵을 그림으로 보고 결함 종류·심각도·칸 영역별 순위표를 낸다. 코드: `src/harnesses/assistant-capability/node/mapVqa/` · 데이터: `harness-data/assistant-capability/map-vqa/` · CI: `test/mapVqa.test.ts`.

```bash
# 말뭉치 B: 맵 깔기 24가지 실행
npm run harness -- assistant-capability map-vqa-lay --out <새 폴더> --model local-codex-sol-6-2-high --v2 [--timeout-min 20] [--only id,종류] [--skip-completed] [--editor-root <체크아웃>]
# 검수 (말뭉치: 게임 통판 폴더 / 맵 깔기 폴더 / 프로젝트 JSON / whole-games:<상위 폴더>)
npm run harness -- assistant-capability map-vqa --corpus <폴더[,폴더…]> --out <결과 폴더> [--only 글자] [--no-review] [--no-art] [--html <출력.html>] [--before <앞 tally.json>]
# 검수자 보정
npm run harness -- assistant-capability map-vqa-calibrate --out <결과 폴더> [--only good|decoy|positive]
# HUD 화면 검수 (출하 플레이어)
npm run harness -- assistant-capability map-vqa-hud --corpus <말뭉치> --out <결과 폴더> --player-root <체크아웃> [--only 글자] [--no-review] [--html <출력.html>]
```

- **말뭉치**: A(v2 게임 통판 `project/project.sqlite`) · B(`requests.json` 24가지: 단맵 21 + 2맵 연결 3). 그림은 반드시 저장 정본 `project.sqlite`에서 렌더한다(`after.json.gz`는 동적 이식 타일이 빠짐). `ask_user` 종료 턴은 `endedOnQuestion: true`로 분리 집계한다.
- **검수 입력 (그림 4종 + 사실 글)**: ① 깨끗한 1배 그림(화소 해시 바인딩) ② 2~4배 확대 그림 ③ 사실 표시 그림(엔진 `isPassable` 기준 막힌 칸, 출구 `E#`·사람 `P#`·물건 `O#`·적 `F#`·안 보이는 글 `V#`·시작 `S`, 높이 지형 `relief`는 실제 그려진 줄 `lift` 기준 표시) ④ 사실 글.
- **검수자**: 로컬 Claude Opus 5.5 medium(`claude -p --model claude-opus-5-5 --effort medium`, 도구 없음, `modelUsage` 확인). 호출 실패·형식 오류는 «미검증»(깨끗한 맵으로 세지 않음).
- **결함 종류 14종**: `exit-off-road` · `road-to-nowhere` · `enclosure-unreadable` · `passage-mismatch` · `invisible-event-misplaced` · `empty-expanse` · `wrong-surface` · `cut-off-piece` · `repeated-stamp` · `doorless-building` · `people-placement` · `unpainted-or-seam` · `style-mix` · `other`. 심각도: `blocker` · `major` · `polish`.
- **보조 집계**:
  - `patterns` (`patterns.ts`): 큰 결함 >8건인 종류를 원인별로 묶음(보정 전 실마리).
  - `art-gaps.json` (`artGaps.ts`): (a) 이름만 있고 그림 없는 것 (b) 도구·빌더의 `artGaps` 기록(`src/project/artGap.ts`) (c) 다른 주제의 대역(전투 배경·적)을 모아 칩셋별 그릴 후보 장부 생성.
  - `map-vqa-hud`: 출하 플레이어(`wholeGamePlayer.mjs --serve`, 960×720)로 첫 필드 및 `__oprnDebug.teleport` 화면을 찍어 `unused-gauge` · `wrong-genre-hud` · `unreadable` · `covers-play` · `objective-text` 점검(보정 전).
- **보정 (`map-vqa-calibrate`)**: 좋은 견본 맵 15장(blocker 0) + 심은 결함 30개(`decoys.ts`) + 확인된 조수 결함 3장(`positives/`) = 33개 결함을 100% 잡아야 `calibrated`. 사실을 재는 코드가 바뀌면 지시문 판을 올려 재보정한다(`sameQuestionAs`로 화소·글이 동일한 물음 캐시 이어 쓰기, `map-vqa-v3` 기준).
- **깔기 기록 재생 (`layReplay.mts`)**:
  ```bash
  bun scripts/qa/assistant-v2/layReplay.mts <깔기 판 폴더> <결과 폴더> [--only a,b] [--render] [--verbose] [--apply-check]
  bun scripts/qa/assistant-v2/refusalNextCalls.mts <깔기 판 jobs/<id>> [--only 1,2,6]
  ```
  모델 없이 기록된 도구 호출을 현재 `createV2Tools` → `withTodoLoop`에 재생해 거절 변화·장소 착수·체크포인트 보호(`--apply-check`)를 비교한다.

## 명세 은행 (`specBank.mts`) — 모델 없이 빌더 전/후 대조

`harness-data/assistant-capability/spec-bank/<판>.json`에 모델 도구 호출만 뽑아 두고, 빌더·끝맺음 수정 전/후를 모델 없이 대조한다(실제 입력창·시각·SQLite 재로드 합격 대체 불가).

```bash
bun scripts/qa/assistant-v2/specBank.mts ab --out /tmp/bank   # origin/main(a) vs 작업 폴더(b)
bun scripts/qa/assistant-v2/specBank.mts extract <판 폴더>…
bun scripts/qa/assistant-v2/specBank.mts list
```

자세한 구조·한계는 `openwiki/assistant-v2.md` 「명세 은행」.

## 시각 검수 · 실행 스트림 연결 누수 · 산출물

- **시각 검수**: 검수 캡처는 편집기 시작 위치 표시를 기본 제거한다(`__oprnHideStartMarker`, `renderReviewMapPng`; 켜려면 `HARNESS_START_MARKER=1`). 실제 본 PNG와 결과 파일 해시에 묶어 기록한다:
  ```bash
  npm run harness -- assistant-capability review --out <실행> --case npc-line \
    --status pass --reviewer <독립 검수자> --images after.png,reloaded.png,runtime/<PNG> --notes '<구체 관측>'
  ```
- **실행 스트림 연결 수 점검 (`streams` / `sockets`)**: 구동기(`editorDriver.mjs`)가 `/v1/agent/run` 응답을 `response.clone()`으로 읽을 때, 30초 침묵 후 재연결(`?reader=`, `runId=…&after=…`)마다 앞 스트림을 `cancel()`(`stream_superseded`)해야 브라우저 호스트당 6연결 고갈(끝맺음 후 45분 멈춤)을 막는다. 턴 기록 `streams.superseded === streams.resumes`, `streams.livePeak ≤ 2`가 정상이다. 모델 없는 재현: `node scripts/qa/harness-stream-leak.mjs`.
- **산출물**: `qa-runs/harnesses/assistant-capability/<실행>/`(gitignore). 새 기능 추가 시 시드에 요구·보존·runtime·visual 선언 → `self-check` 교정 → 실모델 실행 → 독립 시각 검수 → `aggregate`.

## 장면 교훈 묶음 (`scene-lessons-seed.json`)

데모 게임(낙성·아스트라·첫사랑 등)을 손으로 고치며 얻은 교훈을 **조수가 혼자 하는지** 재는 20건 묶음이다(`harness-data/assistant-capability/scene-lessons-seed.json`). 각 건은 요구(`requirements`)와 0이어야 할 `scene-*` 경고(`lint0`)를 적는다.

```bash
R=qa-runs/harnesses/assistant-capability/<날짜>-scene-lessons-rN
mkdir -p $R && cp harness-data/assistant-capability/scene-lessons-seed.json $R/experiment.json
npm run harness -- assistant-capability genre-prepare --out $R
jq -r '.cases[].id' $R/experiment.json > $R/queue.txt
xargs -P 2 -I{} sh -c "npm run harness -- assistant-capability genre-run --out $R --case {} > $R/log-{}.txt 2>&1" < $R/queue.txt &
src/harnesses/assistant-capability/node/scenePostLoop.sh $R 1 &   # 채점 → 출하 player 영상 → 2초 프레임
```

- `scene-score` (`sceneLessons.mjs`): 도구 호출·실패·`scene-polish-lint`·`qa-game check` 막힘·저장 재로드·1배 렌더(`machinePass` ≠ 시각 합격).
- `scene-film` (`sceneFilm.mjs`): 저장본을 출하 `player.html`(`dist/export-player`, `build:player` 선행)에서 실제 방향키로 걷고 결정 키로 대화한다(짧게 톡 입력, 동시 브라우저 ≤2). `sceneDenseFrames.mjs <attempt>`로 상호작용마다 0.5초 근접 프레임(`film/dense`) 추출.
- `scene-judge-input` (`sceneJudgePrompt.mjs`): 새 Opus 판정자에게 조수 완료 보고 없이 그림 해시와 지시문 전달 → `sceneSaveVisual.py <attempt>`로 `visual.json`에 그림 sha256과 함께 기록.
- 판정 보정: 3/4 실내 벽 문·엘리베이터·계단 아래 문턱 칸 이벤트는 문 위 이벤트, 칸막이 출입구는 구멍 아님, 되묻기 건(`clarify-ambiguous-request`)은 `clarifyAsked` + 무변경. 합격 = `machinePass` + 판정 `pass`(MAJOR 0).
- **연속 규칙 (AGENTS.md hard rule)**: 데모 게임을 손으로 고칠 때마다 (a) 이 시드에 교훈 건을 1줄 더하고, (b) 조수가 혼자 못 한 원인을 도구·스키마·스킬(`game-scene-polish`)·`scene-*` 경고에서 함께 고친다.
