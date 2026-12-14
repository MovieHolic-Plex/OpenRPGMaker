# Editor Database

## 전투 스튜디오 상단 분리 및 단일 프레임 착탈식 모듈 아키텍처 (2026-12-09)

- **배경:** 6종 전투 패러다임(측면 턴제·ATB / 몬스터 대치·포획 / 심리스 현장 전술 / 실시간 2D 액션 / RTS 다진영 자율 교전 / 8×6 격자 SRPG)이 단일 평면 `자료집` 안에 공존하면서 유령 입력칸(실시간 액션 보스에 턴제 공격패턴 표·턴제 승률 시뮬 노출)과 4중 스위치 파편화가 발생했다.
- **상단 진입점 및 단일 프레임 착탈식 구조(`src/editor/panels/combatStudioModal.ts`, `src/editor/panels/combatStudio/`):**
  - 톱바(`toolbar-combat-studio`, `Alt+B`)와 명령 팔레트(`combat-studio-open`)에 독립 **`⚔ 전투 스튜디오`** 입구를 추가했다.
  - 6개의 별개 창 대신 **단일 워크벤치 프레임 1개** 안에 **고정 공통 3축**(`1. 엔진 & 맵 배정표` · `몬스터·보스 패턴` · `속성 상성·상태이상`)을 유지하고, 선택한 **주 전투 엔진 모듈**(예: 실시간 액션의 `무기·스킬 & F8 손맛 공방`, 측면 턴제의 `적 그룹·전투 명령·도트 연출`, 포획의 `종족 도감`, 현장 전술의 `반경·지형 연쇄`)과 **하이브리드 보조 모듈**(`🚩 RTS 다진영 외교` · `♟ 8×6 격자 SRPG`)만 좌측 레일에 착탈식으로 조립한다.
- **`자료집` 경량화 및 양방향 레코드 공유(`databaseModal.ts`):**
  - SQLite 정본(`store`)을 복제 없이 1:1 공유한다. `자료집` 헤더에 `[전투 분리(슬림)]`(`database-slim-combat-toggle`)과 `[⚔ 전투 스튜디오]`(`database-open-combat-studio`) 전환 단추를 두고, 무기(`databaseEquipmentRecordView.ts`)·스킬(`databaseSkillRecordView.ts`)·몬스터(`databaseEnemyRecordView.ts`)·전투 화면(`databaseBattleScreenTab.ts`)에서 해당 레코드를 유지한 채 원클릭으로 오간다.
- **2026-12-11 범위 조정 — 실시간 2D 액션 보류, 전투 스튜디오 턴제·심리스 집중(`electron/shared/realtimeAction.ts`):**
  - `REALTIME_ACTION_STUDIO_ENABLED = false` 동안 사용자 저작 표면은 **턴제**(`측면 파티 턴제·ATB` · `몬스터 대치 포획 턴제` · `♟ 8×6 전술 격자 SRPG`)와 **심리스**(`현장 커맨드 합체기` · `🚩 RTS 다진영 외교`)만 노출한다.
  - 전투 스튜디오에서는 실시간 2D 액션 주 엔진 카드·소울라이크 규칙 카드·`무기·스킬 & F8 손맛 공방` 탭·점프 배너를 숨기되, 기존 `battleMethod: "action"` 저장 프로젝트를 열었을 때는 원클릭 전환 배너(`cs-action-shelved-banner`)를 표시한다. 시작 화면 전투 선택기(`src/start/combatModePicker.ts`)는 턴제 vs 심리스 2카드만 노출하며, 보존된 액션 런타임·물리 자산 목록과 재개 조건은 [runtime-action-combat.md](runtime-action-combat.md#2026-12-11-오너-결정-실시간-2d-액션-저작-표면-보류shelved-및-보존-자산-아카이브)에 기록했다.

## 파티 › 주인공 초상화 더블클릭·격자 피커·필터 및 미지정 폴백 (2026-11-28)

- **좌·우 더블클릭 즉시 선택**: 왼쪽 주인공 목록 썸네일(`db-actor-row-face-<id>`), 갤러리 카드, 오른쪽 히어로 초상화(`db-actor-hero-face-pick`)·걷기 슬롯(`db-actor-hero-walk-pick`), 외형 탭 미리보기에서 더블클릭하면 바로 `openActorResourceDialog`가 열린다(`allowClear: true`, 공유 외형 잠금 시 안내 토스트).
- **4열 격자 초상화 피커**: `databaseResourcePickerDialog.ts`의 `faceset` 모드를 다열 썸네일 격자(`.db-resource-picker-list-faces`)로 전환하고 `resourceOptions.ts`에서 시트 묶음(`Actor`·`People`·`Monster`·`생성 짝`·`표정·초상`·`내 이미지`) 칩을 붙였다. 피커 항목 더블클릭 시 즉시 선택 확정·닫기.
- **미지정 폴백 수리**: 초상화가 비어 있을 때 `actorRecordView.ts`가 `characterResourceId`를 `"faceset"`으로 넘겨 288×256 8인 시트를 통째 찌그러뜨리던 버그를 없애고, 좌측(`databaseRecordThumbnails.ts`)·우측(`actorFacePreview`) 모두 `resolveActorAppearance` 기반 걷기 1칸 크롭 + 「미지정」 배지로 통일했다.
- **주인공 목록·인스펙터 UX**: `databaseActorStudio.ts`에 빠른 필터 칩(`전체`·`시작 파티`·`초상화 없음`·`인간형`·`몬스터·탈것`)과 격자 전환 버튼을 추가하고, `18-party-simplify.css`에 `data-column-count="1"` 열 규칙을 보강했다. 인스펙터 내부 탭(`actorSectionTabForSession`)은 다른 주인공으로 이동해도 유지되며, 히어로에 직업 바로 열기(`db-actor-hero-open-class`) 칩을 붙였다.
- **Monster4~6 및 잔여 누락 43명 초상화 보완**: `sharedCharacterGraphics.json`에 `monster4/5/6` 24행을 등록하고(`sharedCharacterGraphicsSchema.ts` `BUNDLED_FORWARD_FILL` 확장), 신규 48×48 시트 4장(`missing-party-people` 9명·`missing-party-monster1` 16종·`missing-party-monster2` 10종·`missing-party-vehicles` 8종, `scripts/slice-faceset-sheets.mjs`로 낱장 분할)과 `faceLooks.ts`·`visualFamily.ts`·`assetLicenseAudit.ts`를 등록해 기본 파티 136명 전체가 중복·누락 없이 전용 초상화를 갖도록 했다. `retroRoster.ts`의 스프라이트와 불일치하던 이름 12건도 외형에 맞게 교정했다(`classId` 유지).

## 자료집 좌측 단일 통합 레일 (2026-11-28, 2단 그룹 띠·오버레이 폐지 및 4모드 CSS 수리)

- **원인 실측:** 기존 2단 구조(64px `.db-group-strip` + 196px `position: absolute` 오버레이 `.db-tabs`)는 (1) 서랍이 열릴 때 본문 레코드 목록을 43~100% 가렸고(`시스템`은 3단 세로 메뉴 충돌), (2) 닫힌 초기 상태에서 검색·개요·최근 탭과 펼침 단서가 모두 사라졌으며, (3) `setRailOpen`이 넣은 인라인 `style="left: 64px"`가 닫기·리사이즈·도크 전환 후에도 남아 768px·도크·390px에서 레일이 본문 위로 64px 밀려 충돌했다.
- **후속 CSS 충돌 수리(`sidebar.css`):** 초기 단일 레일 개편 직후 `:not([data-rail-collapsed="1"]) > .db-tabs > .db-tab`의 무범위 `!important`가 600~799px 아이콘 레일의 탭 폭을 25px로 찌그러뜨리고, 상단 `box-shadow` 확산 핵이 접힌 레일 검색 테두리·포커스 링을 잘라먹으며 포커스 스크롤 시 뒷글자가 비치고, `scrollbar-gutter: stable`이 52/56/48px 아이콘 레일을 좌측으로 치우치게 만들며, 와이드 도크(`>=2000px`)에서 `최근` 칩이 세로 1글자씩 터지고, 다크 바텀 시트 스크림(`--db-studio-text-1` 혼합)이 흰 안개로 반전되던 결함 7건을 수리했다.
- **현재 계약(`database.ts`·`sidebar.css`):**
  - `db-modal` 컨테이너 폭 기준 배타적 3구간(`min-width: 798px` 196px 단일 레일·수동 52px 아이콘 레일 / `600~797px` 56px 중앙 정렬 아이콘 레일 / `max-width: 599px` 상단 1줄 스위처 바 + 2열 바텀 시트)과 해상도 무관 `.is-docked` 48px 아이콘 레일로 분리해 규칙 간섭과 가로 넘침을 없앴다(`!important` 23건·hex 7건 감축).
  - 상단 고정 영역은 `box-shadow` 확산 대신 `.db-tabs::before` 불투명 고정 배경판(78px/84px/52px/50px)으로 가려 포커스 링 절단과 스크롤 비침을 모두 제거했다.
  - 599px 이하 바텀 시트는 `--bg-scrim`·`--db-studio-shadow-pop`으로 다크 테마를 정합화하고, `.db-sheet-head`를 시트 상단에 `sticky`로 고정하며 `개요` 카드를 2열 전폭(`1 / -1`)으로 배치했다.

## 이야기 › 대사 탭 「대본」 보기 — 이야기 순서 시나리오 (2026-10-25)

「대사」 탭은 보기가 둘이다. 위 단추 `db-dialogue-mode-script`(기본) / `db-dialogue-mode-list`(아래 절의 표 — 창 넘침을 한꺼번에 고칠 때).
렌더 `src/editor/panels/databaseStoryScriptView.ts`, 두 보기가 같이 쓰는 조각(실측기·맞춤 배지·이동·글자 차이·그 자리 편집기) `src/editor/panels/dialogueViewShared.ts`,
CSS 는 `dialogue-desk.css` 아래 「대본 보기」 묶음.

- **모델** `src/editor/dialogue/storyScript.ts` `buildStory(project)` — 조수 도구 `get_story_outline`·`read_story_script` 와 같은 것. 장면 = 이벤트 쪽 하나(공용 이벤트·적 그룹 전투 쪽도).
  - **순서**: 쪽 조건(스위치 켬·변수·아이템 가짐)과 쪽 본문을 통째로 감싼 조건 분기 → 그 값을 켜는 장면 뒤. 전투·공용 이벤트 → 부른 장면 뒤(부르면 바로).
    같은 이벤트의 앞 쪽 → 뒤 쪽. 본줄 장면은 그 맵에 «들어가는 길»(잠긴 문·대사 없는 출입구) 뒤. 시작 맵·제자리 이동·자식 맵 → 조상 맵(되돌아 나감)은 길이 아니다.
    맵 트리에 같은 맵이 두 번 있으면 첫 부모만 쓴다.
  - 순환(숲길 출입구끼리, 계산대 쌍둥이 퀘스트)은 강결합 덩이(Tarjan)로 묶어 덩이 안 간선을 버린다. 그다음 위상 정렬:
    본줄(과 본줄을 막는 곁 장면) 먼저 → 부른 전투·공용 이벤트 → **깊이**(시작에서 가장 긴 사슬)가 얕은 것 → 자동 시작 → 방금 꺼낸 장면에 이어지는 것 → 맵 순서. 엔딩은 맨 끝.
    깊이를 안 쓰면 한 실(숲 → 지하 → 용)을 끝까지 따라가 다른 갈래(숲의 발렌)가 통째로 뒤로 밀린다(실측).
  - **본줄** = 엔딩(`triggerEnding`·`ending`)까지 문 간선과 들어가는 길을 거꾸로 걸어 닿는 장면 + 그 맵들의 자동 시작/병렬 + 그것들이 부르는 전투·공용 이벤트. 나머지는 곁가지(B…) — 가장 늦은 본줄 조상 장면 뒤에 붙는다.
    엔딩이 없는 프로젝트는 자동 시작 + 다른 이벤트의 조건을 켜는 장면이 본줄.
  - **막** = 엔딩 장면에서 끊는다(제목 = 엔딩 이름). 장(section) = 장소가 바뀌는 곳(두 장면 미만은 앞 장에 붙임).
  - 대사가 똑같은 쌍둥이(같은 문을 칸마다 둔 것)는 원본 바로 뒤로 모으고 `sameAs` 로 «S5 와 같다» 를 단다.
  - 지문: 이동·전투·아이템·파티·감정·엔딩·진행(다른 장면의 조건이 되는 이름 있는 스위치를 켤 때)·흔들림/번쩍. 이어진 «누가 움직인다» 는 한 줄로 합치고,
    대사·전투·진행·엔딩이 없는 조건 갈래(바라보는 방향 맞추기 등)는 뺀다.
  - 실측 폴른 스타 1막(2026-10-25, 하넬 이후 막 재구성 전 사본): 오프닝 → 하넬 → 브람 → 추락지·열쇠 → 발렌+전투 → 천문대 문 → 렌즈 → 회랑 → 용 깨움+전투 → 패널 → 승강 장치 → 광장 포위(엔딩). 본줄 25·곁가지 287, 계산 약 110ms.
- **화면**: 왼쪽 개요(막 → 장 → `S12 제목`, 줄 수·제안 수, 검색 `db-script-search`), 오른쪽 대본 종이 — 장면 머리(번호·장소 — 제목, 발동·조건, 한 줄 요약 + 「요약 쓰기/고치기」, 「이벤트 열기」),
  화자 칸 + 대사(누르면 그 자리 편집, 넘치면 배지), `[지문]`, 선택지/조건 갈래(`details`, 펼쳐 둠). 본줄 장면 뒤에 그 무렵 들을 수 있는 곁가지가 접혀 붙는다(펼칠 때 그린다).
  조수 제안은 해당 줄 바로 아래에 「제안」 줄(바뀐 글자 밑색·이유·받기/버리기), 위에 붙어 다니는 막대(`db-script-proposal-bar`)에 「다음 제안으로」(읽는 순서, 접힌 곁가지는 그때 펼침)·모두 받기/버리기. 곁가지는 제안이 있어도 저절로 펼치지 않는다(본줄 대본이 밀려 내려가지 않게).
  받기·고치기로 다시 그려도 스크롤 자리를 지킨다. 장면 요약 쓰기는 `setSceneSummary`(라벨 `장면 요약: …`).
- 테스트 id: `db-script-outline-row`(`data-ref`), `db-script-scene`(`data-ref`), `db-script-line`(`data-ref` = S12.3), `db-script-proposal`, `db-script-accept`, `db-script-accept-all`, `db-script-summary-edit`.

## 대사 탭 화면 다듬기 (2026-10-27, 독립 검수 지적 4건)

- **제안 카드 스크롤:** `.db-dialogue-proposal-list` 의 따로 둔 `max-height: 46vh; overflow:auto` 를 없앴다. 상세 창 스크롤 안에 스크롤이 겹쳐 마지막 카드의 받기·버리기가 잘려 보였다. 이제 카드는 `PROPOSAL_PAGE`(8)개씩 그리고 「제안 더 보기」로 늘린다. 화자를 바꾸면 다시 8개부터.
- **숫자 두 개:** 레일 배지(`dialogueTabCount`)는 대사·선택지만(설명·퀘스트 글 제외) 센다. 목록 머리글은 「대사·선택지 N줄 · 설명·퀘스트 글 M줄」로 같은 N 을 먼저 보이고, 화자 칸 「모든 화자」는 「글 N+M줄」이다.
- **모두 받기 확인:** `showConfirm`(editor/ui/modal) 으로 받을 줄 수·장소 수, 원문이 바뀌어 남겨 둘 줄 수를 보이고 확인해야 받는다.
- **조수 도구 카드:** `aiActivityTelemetry.ts extractActionBreakdown` 이 대사 도구(list_dialogue·get_dialogue_context·rewrite_dialogue·set_speaker_voice·get_story_outline·read_story_script·set_scene_summaries)의 인자를 JSON 대신 한국어 한 줄로 쓴다(`dialogueToolBreakdown`). 원본은 「상세 파라미터 · 결과 JSON 보기」 서랍에 그대로 있다.

## 대사 색인에 퀘스트·엔딩 글 추가 (2026-10-27)

색인(`collectDialogueLines`)이 이벤트 명령 밖에 있는 플레이어 글을 놓치고 있었다. 실측(폴른 스타 1막 새 굽기): 색인 3,931줄 중 퀘스트·엔딩 0줄.
이제 함께 모은다(같은 해시·제어 코드·길이 관문, 같은 받기/되돌리기 경로):

- `qs/<퀘스트 key|graph id>#title|summary|step<i>|node<i>` — 퀘스트 일지(메뉴)에 뜨는 제목·요약·단계 이름(`step.label`)·그래프 단계 설명. 단계 대사(`lines`)는 컴파일된 이벤트 명령으로 이미 색인에 있다. 폴른 스타 22줄.
- `en/<엔딩 id>#name|kicker|credits` — 엔딩 화면 제목·머리말·크레딧. 폴른 스타 3줄.
- `ep/<엔딩 id>/<비트 경로>#text|line<i>` — 엔딩 에필로그의 `say` 비트(대화창에 뜬다, `parallel` 안도). 화자가 있어 화자 거르개·말투 메모·창 넘침 판정을 그대로 탄다. 폴른 스타 1막은 에필로그가 비어 있어 0줄(합성 에필로그로 쓰기·제어 코드 거절 확인).
- 종류 `quest`, 범위 `quest`·`ending`. 목록 보기 종류 거르개 「퀘스트·엔딩」, `list_dialogue` 의 `scope: quest|ending`·`kind: quest`.
- 에필로그 줄은 `includeDescriptions:false`(레일 배지·대본)에도 들어간다. 퀘스트·엔딩 화면 글은 설명과 같이 빠진다.
- 따로 여는 편집 화면이 없어 「이동」 단추를 달지 않는다(`lineHasJumpTarget`). 이 표에서 바로 고친다.

## 이야기 › 대사 탭 — 모든 대사 한 화면, 창 넘침, 말투 메모, 조수 윤문 받기 (2026-10-24)

자료집 「이야기」 그룹의 `dialogue` 탭(`db-tab-dialogue`, 렌더 `src/editor/panels/databaseDialogueView.ts`, CSS `src/styles/database/dialogue-desk.css`).
레일 배지 = 대사 명령·선택지 수(설명 제외, 프로젝트 판본마다 한 번 셈).

- **색인** `src/editor/dialogue/dialogueIndex.ts` `collectDialogueLines(project)` — 맵 이벤트(쪽마다, 쪽 없는 옛 `event.commands` 포함)·공용 이벤트·
  적 그룹 전투 쪽/전투 뒤·아이템/장비/스킬 설명. `eventCommandBranches` 로 모든 가지를 걷는다. 줄 id 는 자리 그대로라 안정적이다:
  `ev/<맵>/<이벤트>/<쪽|_>/<명령 경로 점>#<칸>` · `ce/…` · `tp/…` · `ta/…` · `db/<items|equipment|skills>/<id>#description`
  (칸 = `body` `prompt` `opt<i>` `title` `message` `description`). 각 줄은 내용 해시(12자)를 같이 갖는다 — 쓰기는 해시가 맞을 때만.
  이벤트 편집기에 초안(`event.draft`)이 열려 있으면 그 이벤트 줄은 잠긴다(`drafted`).
- **창 넘침** `src/editor/dialogue/dialogueWindowMeasure.ts` — 런타임 대화창과 같은 클래스(`.dialogue-overlay.position-bottom > .dialogue-box > .body`)를
  런타임 CSS(`preloadRuntimeStyles`)로 보이지 않게 붙여 **실제 글 폭·글꼴·한 장 줄 수**를 재고, 런타임과 같은 `paginateDialogueSegments` 로 장을 나눈다.
  화자 스타일·글꼴·얼굴 칸 조합마다 한 번 잰다. 판정 = 한 장을 넘어 다음 장으로 넘겨야 하는가. 측정 전에는 추정치(점선 배지).
  실측 폴른 스타: `글 폭 432px · Galmuri11 12px · 한 장 2줄 (480×270)`, 넘침 28줄.
- **고치기** 글을 누르면 그 자리 textarea(Ctrl+Enter 저장·Esc 취소, 입력하는 동안 맞춤 배지가 바뀐다). 「이동」은 맵 이벤트 편집기(그 쪽)·공용 이벤트·적 그룹·아이템/스킬 레코드로 연다.
- **말투 메모** 왼쪽 화자를 고르면 메모 칸. `project.dialogueDesk.voices` 에 남고 조수 도구가 문체 지침으로 읽는다.
- **윤문 제안 받기** 조수가 `rewrite_dialogue` (기본 propose)로 남긴 제안이 위에 뜬다: 전/후 글자 차이(`textDiff.ts`, 지운 글자 취소선·넣은 글자 밑색),
  전/후 창 맞춤, 이유, 요청 문장. 줄마다 받기/버리기, 모두 받기/버리기. 원문이 그 사이 바뀐 제안은 「받을 수 없음」으로 남는다.
- 쓰기는 전부 `src/editor/dialogue/dialogueActions.ts` — `recordProjectSnapshot` + `store.update` 한 번(라벨 `대사 고치기: …` · `대사 제안 N줄 받기` ·
  `말투 메모: <화자>`, `fields` 에 줄 id·전·후). 되돌리기와 편집 감사 로그에 그대로 잡힌다.
- 검사 공통(`dialogueEdits.ts`): 제어 코드(`\C[n]` `\N[n]` `\.` `\|` `[흔들]…[/]` `{name}` …) 개수가 원문과 같아야 하고, 2000자 한도, 빈 글 금지.
  사람 편집은 넘침을 허용(배지로만 알림), 조수는 원문보다 더 넘기면 거절(`allowOverflow` 로만 허용).

## 주인공 마법 5종 · 노출 시간과 앞뒤 층 (2026-10-05)

공용 화염/빙결/번개/심판의 빛은 직접 도트 시트, 용권 본체는 기존 히드라 원화 재사용을 사용한다.
직전 `snes-study-redraw-20261005` 그림은 사용자 반려이며 현재 패킹 원본은 `hero_magic_rework.py`다.
`retroSkillTimeline`이 셀별 노출 시간을 공유하고 `databaseSkillRetroStage`는 홀리 뒤 구슬을
world z9, 배경 물결을 z4로 배치한다. 앞 효과는 기존 z60 층이다.
배경 셀 사본 `*-f0/1.png`를 논리 128px로 반복하므로 전장에 늘리면서 도트가 커지지 않는다.
동일한 합성 규칙은 `createMonsterFxPainter`에도 적용한다.
이 메타데이터는 공용 시트 정의가 소유하며 복제 프리셋에도 전달한다. 새 프로젝트 스키마 필드는 없다.
실제 자료집 미리보기 5종의 현재 화면/DOM 근거는 `verify-shots/hero-magic-rework-20261005/editor/`.
그림 승인과 사용자 프로젝트 정본 저장을 의미하지 않는다. 상세는 [런타임 전투](runtime-battle.md)의 같은 날짜 절.

## 아이템·장비 카탈로그의 입력과 가상 스크롤 (2026-10-04)

`databaseInventoryCatalog.ts`는 이름·종류/장착 부위·종류 표시·유효 아이콘/이미지 ID·실제 이미지 URL의
값 투영이 바뀔 때만 목록을 갱신한다. 설명 등 상세 전용 입력은 목록을 건드리지 않는다. 기존 레코드 객체는
편집마다 복제되므로 객체 정체성만으로 변경 여부를 판정하지 않는다. 바뀐 표시값은 이미 붙은 행을 갱신한다.

목록은 기존 `createVirtualList`로 화면 주변만 만든다. 검색·개수·필터·선택은 전체 레코드 목록을 기준으로
계산하며 화면 밖으로 나간 선택은 유지한다. 약한 행 캐시는 붙어 있는 DOM의 투영만 보관한다.
선택 항목 노출·생성·복제 후 이동은 `scrollToIndex`를 사용한다. 원래 검색/상세 입력과 스크롤러는 유지한다.
행에서 Home/End·방향키·PageUp/Down·Tab은 필요한 창을 만들고 포커스를 옮기며 Enter/Space는 기존 버튼 선택이다.

카탈로그 CSS는 바깥 스크롤러를 block, 안쪽 행 호스트를 grid로 둔다. 목록 높이 36px와 내부 gap 1px,
갤러리 두 열·높이 140px와 gap 8px를 실측해 스페이서·창·노출의 공통 피치로 사용한다.
긴 갤러리 이름은 두 줄까지 표시하고 전체 이름은 기존 title로 남긴다. 탭 이동/상세 입력은 포커스를 빼앗지 않는다.
네이티브 입력·이름·종류·필터·보기 전환·맨 끝 스크롤·키보드 선택 근거는
`verify-shots/editor-ux-improvements-20261004/README.md`와 `scripts/qa/editor-ux-forms-audit.mjs`를 본다.

## 시스템(게임 설정) 탭 전수 점검 — 양쪽 전신 대화창이 해상도를 잠그던 버그 (2026-10-21)

신고 「해상도 변경이 안 되는 것 같다」. 원인: 대화창이 「양쪽 전신 · 반투명 베일」(`dual-fullbody-veil`, 연애 프리셋 `partner-raise` 기본)이면
`resolvePlayResolution`(`src/project/playResolution.ts`)·`resolveCameraZoom`(`src/project/cameraZoom.ts`)이 **저작값이 480×320 이하이면 무조건** 1024×768·3.2배를 돌려줬다(#2907).
그래서 「화면」에서 480×270(새 기본)·320×240·「보기 범위 → 기본」을 골라도 store 에는 들어가지만 칸은 1024로 되돌아가고, 시연 실행·출하 플레이어도 1024×768 이었다.

- 고친 규칙: 고해상도 승격은 **`playResolution` 이 아예 없는** 옛 프로젝트에만 한다. 작가가 고른 값이 이긴다.
- 양쪽 전신 프로젝트에서는 생략이 1024×768 을 뜻하므로, 작가가 고른 기본값(320×240·배율 1)도 생략하지 않고 값으로 남긴다:
  `normalizePlayResolution(v, { keepDefault })`·`normalizeCameraZoom(v, { keepDefault })`, 판정 `keepsExplicitDefaultResolution(system)`.
  `normalizeSystemRecords`(저장·재로드)·`storeCameraZoom`·자료집 `storePlayResolution` 이 이 규칙을 쓴다.
- 새 프로젝트가 양쪽 전신을 깔 때(인터뷰 시작 `projectInterviewStartup.ts`, 조수 `reset_project`)는 `ensureHighResFullbodyPlayResolution` 으로 1024×768 을 값으로 저장한다 — 예전 동작(1024×768)은 그대로이고, 자료집에서 바꿀 수 있게 됐다.
- 「화면」 구획: 해상도·배율을 바꾸면 「보기 범위」·「화면 맞춤」 선택도 다시 맞춘다(예전엔 빠른 선택 뒤 「가깝게」가 남았다). 양쪽 전신이면 안내 `db-system-resolution-veil-note`.
- 「시작 설정」 장르 칩셋 잠금: 설명 전체가 라벨(132px 칸)에 들어가 네 줄로 꺾이던 것을 짧은 라벨 + 화면용 안내 문장으로. 몬스터 자산 막힘 문장도 도구용(`monsterAssetStatus().reason`) 대신 화면용.
- 시스템 폼 라벨이 옛 `.db-detail-form label { text-transform: uppercase }` 에 걸려 「(PX)」「(%P)」로 보이던 것을 `studio-refresh.css` 에서 끔.
- 「초기 파티」: 같은 멤버를 두 칸에 고를 수 있었고 저장·재로드에서 말없이 하나로 줄었다 → 다른 칸에 있는 멤버는 선택지에서 잠근다.
- 「시작 설정 › 감정 상성」: 형식이 틀린 줄이 말없이 사라졌다 → 버린 줄 수와 예시를 `db-field-system-emotion-cycle-dropped` 로 알린다.
- 「팀 교대 전투 사용」(`databaseBattleTeamsSection.ts`)이 혼자 맨 체크박스였다 → 다른 칸과 같은 알약 스위치.
- 증거·도구: `scripts/qa/db-system-audit.mjs`(구획별 컨트롤 목록·넘침 1280×800/1920×1080, 컨트롤마다 바꿔 store·serialize→deserialize 재로드·런타임이 키를 읽는지),
  `scripts/qa/db-system-veil-resolution.mjs`(재현·시연 실행 캔버스), 출하 플레이어 `npm run qa:runtime -- --scenario db-system-res`(픽스처 `res480-fixture.mts` 의 `RES_DIALOGUE`).
  전후(로컬 `verify-shots/db-system-audit/`, gitignore): 출하 플레이어 캔버스 고치기 전 1024×768·3.2배 → 고친 뒤 480×270·1배, 시연 실행도 같음. 점검 표·전후 그림은 `~/claude-viz/db-system-audit-1.html`. 이 머신은 크로미움이 `ERR_NETWORK_CHANGED` 로 vite 모듈을 끊으므로 `unshare -rn` 격리 netns 에서 dev 서버와 같이 돌린다.
- 그대로 둔 것(이 탭 밖 공용 부품): 리소스 칸 이름이 원시 id(`windowskin-warm`)로 보임, 숨은 시험 호환 id 칸(`.db-authoring-id`, aria-hidden)에 임의 글자를 넣으면 재로드가 참조 검사로 실패 — 사람 경로가 아니라 고치지 않았다.

## 시스템(게임 설정) 「소리」 구획 — 기본 BGM 을 한 화면에 (2026-11-24, QA 1124 항목 13 S3)

기본 BGM 칸이 「시작 설정」(높이 약 10,760px) 안 「전투 오디오」 카드, 섹션 위에서 2,211px 아래에 숨어 있었고 타이틀 BGM·메뉴 SE 는 타이틀 작업대 맨 아래에 따로 있었다. 소리 설정을 `sound`(소리) 구획 하나로 모았다.

- **구획**: `db-system-nav-sound` / `data-system-section="sound"`, 순서는 `resources`(리소스) 다음·`title`(타이틀) 앞(소제목 `보이는 것` 묶음 끝). 구획은 14개다. 본문은 `soundSectionFieldsets`(`databaseSystemView.ts`): 「배경 음악」(기본 BGM `db-field-system-default-bgm` · 전투 BGM · 승리 팡파레) → 「전투 효과음」(패배 SE · 도주 SE) → 「타이틀 화면」(타이틀 BGM · 커서/결정/취소 SE, `titleScreenAudioControls`) → 「효과음 자리」(시작 설정의 효과음 자리 표로 가는 링크 `db-system-sound-open-startup`).
- **입력 칸은 옮겼을 뿐 새로 만들지 않았다**: testid·`updateSystem`/`updateTitleScreen` mutation·스냅샷 키(`system:default-bgm`, `system:title-screen:music` 등)가 옛 위치 그대로다. 각 testid 는 DOM 에 한 번만 있다().
- **옛 위치**: 시작 설정 「전투 오디오」 카드와 타이틀 작업대 「소리」 묶음(`db-title-workbench-audio`, 타이틀 바로가기 「소리」가 닿는 곳)에는 안내 한 줄과 「소리 섹션에서 편집」 링크(`db-system-startup-open-sound`, `db-title-open-sound`)만 남았다. 효과음 자리 표(`databaseSeCueTable.ts`)는 시작 설정에 그대로 있다.
- **개요**: 핵심 카드에 「소리」(`db-system-studio-card-sound`, 기본 BGM 이름 · 채운 칸 수/9, 기본 BGM 이 비면 경고 색)를 더했다. 누르면 소리 구획으로 간다 — 개요에서 1클릭에 기본 BGM 칸이 구획 첫 화면에 보인다(1440×900 실측: 칸 행 위끝 121px, 숨은 ID 입력 561px).
- **검색**: 자료집 탭 검색 `system-sound`(낱말 bgm·배경 음악·전투 오디오·기본 소리·팡파레·효과음·커서/결정/취소 se). 시작 설정 낱말에서 「전투 오디오」·「기본 소리」를 뺐다.

## 시스템(게임 설정) 탭 구획 목록·폼 격자·스위치 통일 (2026-10-17, 메뉴 감사 PR-5)

`system` 탭(`src/editor/panels/databaseSystemView.ts`, `src/styles/database/studio-refresh.css`)의 상단 13칩 가로 줄을 왼쪽 세로 구획 목록(`184px | minmax(0, 1fr)`)으로 옮기고 소제목 3개(`규칙` / `보이는 것` / `시작·끝`)로 묶었다. 구획 DOM·testid(`db-system-nav-<slug>`, `data-system-section`)와 `requestSystemSection`·`DATABASE_SEARCH_DESTINATIONS` 경로는 그대로다.

- **구획 순서와 소제목**: `overview`(개요) → **`규칙`**: `party`(초기 파티), `startup`(시작 설정), `optin`(기능 확장), `time`(시간), `typechart`(타입 상성) → **`보이는 것`**: `display`(화면), `menu`(게임 메뉴), `dialogue`(대화창), `hud`(인게임 HUD), `font`(폰트), `resources`(리소스), `sound`(소리, 2026-11-24 추가) → **`시작·끝`**: `title`(타이틀).
- **타이틀 4단계 바로가기 승격**: `title` 본문 오른쪽 위 가로 칩 5개(`db-title-workbench-jump`: 오프닝 효과·글자·배경·메뉴·연출·소리)를 본문에서 빼고 왼쪽 구획 목록의 `타이틀` 바로 아래 하위 묶음으로 올렸다(`title` 활성 시 표시, 클릭 시 해당 필드셋으로 스크롤하고 3단 크럼에 `타이틀 · <항목>` 표시).
- **시각 규칙 R2·R3 적용**: 시스템 폼 필드 격자를 `132px | minmax(0, 1fr)`로 맞추고, `checkboxField`/`lockedCheckboxField`를 34×18 알약 스위치(`.db-toggle-switch > input.db-toggle-input[role="switch"]`)로 통일해 시작 설정 등에서 체크박스가 1,000px 카드 오른쪽 끝으로 밀리던 문제를 함께 없앴다.

## 자료집 장르 프로필 접기 — 「숨긴 탭 N개 · 모두 보기」 (2026-10-17, 메뉴 감사 PR-4)

기본 DB 는 몬스터 106개·스킬 1,243개가 처음부터 들어 있어 기존 「빈 탭 접기」만으로는 연애·추리 프로젝트에서도 전투 9탭과 직업·스킬이 그대로 펼쳐져 있었다. `store.getCurrent().gameDesignBrief?.interview?.genre` 가 있는 프로젝트만 `GENRE_FOLD_PROFILE`(`databaseWayfinding.ts`)로 초기 접기를 더한다.

| 장르(`interview.genre`) | 처음부터 접히는 탭 (`GENRE_FOLD_PROFILE`) | 처음 보이는 탭 수 (36탭 기준) |
|---|---|---|
| `romance` · `mystery` (연애·추리) | 전투 9탭(`enemies`·`monsterSpecies`·`troops`·`factions`·`elements`·`states`·`retroChoreographies`·`battleScreen`·`battleCommands`) + 생활 6탭(`crops`·`lifeCrafting`·`dailyWeather`·`farmAnimals`·`farmSpatial`·`lifeCollections`) + 파티 2탭(`classes`·`skills`) = **17개** | **19개** |
| `adventure` (모험 JRPG) | 생활 6탭 + `monsterSpecies`(포획·성장 종족) = **7개** | **29개** |
| `monster` (몬스터 수집) | 생활 6탭 = **6개** (직업·스킬은 종족 학습에 쓰이므로 접지 않음) | **30개** |
| 없음 (`undefined`, 시드·옛 프로젝트) | 프로필 접기 **0개** (기존 빈 목록 탭 접기만 동작, 문구도 「빈 탭 N개」 유지) | 기존과 동일 |

- **문구와 펼침 상태**: 프로필로 접힌 탭이 섞인 그룹은 `.db-tab-fold-count` 문구를 **「숨긴 탭 N개 · 모두 보기」**로 표시한다(프로필 없이 빈 탭만 접힌 그룹은 기존 「빈 탭 N개」 그대로). 한 번 누르면 기존 `localStorage` `oprn:database.revealedEmptyTabGroups`(그룹 slug)에 기록되어 그 그룹의 탭과 소제목이 모두 펼쳐진다.
- **절대 막지 않는 경로**: 지금 보고 있는 활성 탭(`id !== active`), 탭 검색 결과(`applyTabFilter`), 딥링크·조수 점프(`switchDatabaseActiveTab`)는 프로필 접기 대상이어도 늘 보인다.

## 자료집 6그룹 재배치·소제목·「게임 설정」 라벨 (2026-10-17, 메뉴 감사 PR-3)

탭 id·testid·저장 데이터는 그대로다(마이그레이션 0). `TAB_GROUPS`(`src/editor/panels/database.ts`)를 7그룹에서 6그룹(이야기·파티·전투·맵·생활·시스템)으로 재배치하고, `system` 탭 라벨을 「시스템」→「게임 설정」으로 바꿨다(기존 검색어 「시스템」은 `LEGACY_TAB_SEARCH.system` 별칭으로 유지).

| 그룹 라벨 | slug | 설명 툴팁(`title`) | 소속 탭 (순서 · 소제목) | 이동 내역 |
|---|---|---|---|---|
| 이야기 | `lore` | 무슨 이야기를 쓰나요? | `worldCanon`, `worldCodex`, `characters`, `commonEvents`, `[진행 값 (고급)]` `switches`, `variables` | 라벨 세계관→이야기; `characters`(생활에서), `commonEvents`·`switches`·`variables`(시스템에서) 편입 |
| 파티 | `party` | 누가 나오고 무엇을 갖나요? | `actors`, `characterGraphics`, `classes`, `skills`, `items` | `characterGraphics`(시스템에서) 편입 |
| 전투 | `battle` | 어떻게 싸우나요? | `[적]` `enemies`, `monsterSpecies`, `troops`, `factions` / `[규칙]` `elements`, `states` / `[화면·연출]` `retroChoreographies`, `battleScreen`, `battleCommands` | 옛 `monster` 그룹과 `battle`(전투 규칙) 합침 |
| 맵 | `world` | 어디서 벌어지나요? | `spatialTiles`, `spatialObjects`, `spatialPlaces`, `spatialRegions`, `spatialWorlds` | 변경 없음 |
| 생활 | `life` | 농사·제작·경영이 있나요? | `crops`, `lifeCrafting`, `dailyWeather`, `farmAnimals`, `farmSpatial`, `lifeCollections` | `characters`가 이야기로 이동 |
| 시스템 | `system` | 게임 틀·화면·메뉴는? | `system`(라벨 「게임 설정」), `menuSystem`, `opening`, `gameOver`, `terms` | 이야기·파티로 4탭 이동, 그룹과 탭 이름 충돌(시스템 › 시스템) 해소 |

- **slug 유지 이유**: `lore`·`party`·`battle`·`world`·`life`·`system` 다섯 slug를 그대로 두어 기존 e2e(`db-tab-group-lore`, `db-tab-group-battle` 등)와 `localStorage` `oprn:database.revealedEmptyTabGroups` 호환성을 지켰다(사라진 `monster` slug는 `revealedEmptyGroupSlugs`가 조용히 무시).
- **레일 소제목(`.db-tab-subhead`)**: `.db-tab`이 아닌 평평한 직계 자식 행이다. `markViewedSection`(구획 표시), `applyTabFilter`(검색 중 숨김), `applyEmptyTabFold`(소제목 아래 탭이 전부 접히면 소제목도 함께 숨김), 좁은 56px/도크 아이콘 레일(`display: none`)과 맞물려 동작한다.
- **아이콘·조수 밸런스·번역**: `databaseTabIcons.ts`의 `GROUP_ICON_TAB`에서 `monster`를 지우고 `battle` 대표 아이콘을 `enemies`로 맞췄다. `databaseAiBar.ts`의 `GROUP_BALANCE`는 6그룹 키(`lore` 추가, `monster`+`battle` 통합)로 갱신했다. `{en,ja,zh}.json`에 새 문구 10개(「게임 설정」, 소제목 3개, 그룹 툴팁 질문 6개)를 정렬 위치에 추가했다.

## 자료집 시각 깨짐·잘림 9건 수리 (2026-10-17, 메뉴 감사 PR-2)

탭 id·그룹 구성·저장 데이터는 그대로다(`database.ts` 무변경). 메뉴 감사 부록 A의 시각 결함 9건(B1~B9)만 고쳤다.

- **B1 게임 메뉴 `field-list.png` 썸네일 누락**: `public/assets/ui/menu-skins/field-list.png`(960×720)를 실제 런타임 플레이어 캡처(`scripts/qa/runtime/menu-design.probe.mjs`)로 추가하고 `field-list` 스킨을 프로브 대상 및 복사 목록에 편입했다.
- **B2 토글 스위치(`.db-toggle-input`) 폭 16px 찌그러짐**: `studio-v2.part-3.css`의 `input[type="checkbox"] { width: 16px }`가 `.db-toggle-input`을 이겨 오프닝·게임 오버 등에서 파란 점과 빈 원 두 개로 갈라지던 문제를 `studio-refresh.css`의 스튜디오 공통 규칙(`34×18px`) 한 줄로 고정했다.
- **B3 전투 화면·전투 명령 상단 잘림 및 제목 5회 중복**: `.db-battle-studio-heading`에 상하 여백(`padding: 14px 18px 12px`)을 주고 `.db-battle-screen-stack`에 세로 스크롤(`min-height: 0; overflow-y: auto`)을 열었다. `renderBattleCommandsTab`의 `detailHero`에서는 중복 눈썹(`전투 명령`)을 지우고 제목을 「카탈로그와 직업 메뉴 배치」로 바꿨다.
- **B4 주민 관계 이름 앞 점·원시 id 노출·헤더/목록 이름 불일치**: `databaseCharacterView.ts`에서 목록과 상세 머리글·요약 카드가 같은 표시 이름(`주민 N`)을 쓰도록 통일하고, 히어로 썸네일(`32×32px`, 빈 슬롯은 생략)이 1×1 프로브 크기로 줄어 점(`.`)처럼 보이던 문제를 고쳤다. `[data-testid="db-character-id"]`는 텍스트 계약을 유지한 채 `hidden`으로 숨겼다.
- **B5 레일 「빈 탭 N개」 줄 2줄 잘림**: `sidebar.css`의 `.db-tab-fold`를 세로 쌓기(`flex-direction: column`)로 바꾸고 `.db-tab-fold-names` 줄 제한을 5줄(`-webkit-line-clamp: 5`, 전폭)로 넓혀 접힌 탭 이름이 잘리지 않게 했다.
- **B6 생활 기술·제작 빈 상태 안내 중복**: `databaseLifeCraftingView.ts`에서 검색어가 없을 때 왼쪽 목록 창의 중복 빈 상태 카드를 빼고 오른쪽 본문 안내 카드 한 곳만 남겼다.
- **B7 상태 탭 색상 줄 분리·「GEN1」 문구 평문화**: `studio-refresh.css`에서 `.db-state-color-control`을 3열(`라벨 | 22px 견본 | 색 이름`)로 복원하고, `databaseStateRecordView.ts`의 「Gen1 주요 상태」「휘발 상태 (gen1)」 라벨을 「주요 상태」「휘발 상태」로 평문화했다(`{en,ja,zh}.json` 반영).
- **B8 포획·성장 종족 「프로젝트 준비 N/4」 칩 부유**: `databaseMonsterSpeciesView.ts`에서 `monsterPipelineHeader`를 본문 위 별도 그리드 행에서 상세 인스펙터 하단으로 옮기고 왼쪽 정렬(`align-items: flex-start`)해 목록·상세 상단 정렬을 맞췄다.
- **B9 시스템 › 시작 설정 입력 폭 과신장**: `databaseSystemView.ts`의 로컬 `selectField`/`selectLiteral` 폭을 `max-width: 340px`, `numberField` 스테퍼 폭을 `max-width: 120px`로 상한을 두어 940~1,000px로 늘어나지 않게 했다.

## 자료집 길찾기 — 구획 낱말 검색·3단 크럼·최근 탭 (2026-10-17, 메뉴 감사 PR-1)

탭 id·그룹 구성·저장 데이터는 그대로다. 코드는 `databaseWayfinding.ts`(데이터와 작은 상태, DOM 없음) 한 곳과 `database.ts`·`databaseModal.ts`·`databaseSystemView.ts` 의 연결선이다.

- **구획 낱말 검색**: 레일 탭 검색이 탭 이름에 없는 낱말(「대사」「엔딩」「HUD」「타이틀」「호감」「저장」「시작 위치」…)을 `DATABASE_SEARCH_DESTINATIONS` 표에서도 찾는다. 결과는 「이 낱말이 있는 구획」 머리 아래 `.db-search-dest` 행(구획 이름 + `그룹 › 탭` 경로)이다. 시스템 구획은 `requestSystemSection` 으로, 메뉴·시스템 카드는 `scrollTestId` 로 착지한다. **낱말은 실제 화면에서 확인한 것만** 표에 둔다(영어는 기존 접두 검색 `act`·`retro`·`worldGen` 과 안 겹치게). 두 글자 미만은 찾지 않는다. 시작 위치는 자료집에서 고치는 값이 아니라(맵 속성) 개요의 「시작 지점」으로 보낸다.
- **`.db-tab` 이 아니다**: 구획 행·「최근」 줄은 탭 버튼 계약(라벨=aria-label=title, testid, 카운트 배지, 빈 탭 접기, 활성 표시)의 밖에 둔다. 검색 정리는 `data-search-secondary` 를 재사용한다. 접힌 56px 아이콘 레일(컨테이너 799px 이하)에서는 두 줄 다 숨는다.
- **3단 크럼**: `그룹 › 탭 › 구획`. 구획을 가진 탭은 지금 시스템 탭뿐이며, `renderSystemTab`·`activateSystemSection` 이 `setDatabaseSubLocation("system", 라벨)` 로 알린다. 다른 탭의 내부 탭(주인공 5·몬스터 4·종족 5·적 그룹 4·생활 10)은 각자 상태를 가져서 아직 크럼에 안 닿는다 — 후속.
- **최근 탭**: `setDatabaseActiveTab` 이 `recordRecentDatabaseTab` 으로 적는다(`localStorage` `oprn:database.recentTabs`, 4개 보관·3개 표시, 지금 보는 탭·개요 제외, 프로젝트 무관). 레일 맨 위 `.db-recent-tabs`.
- **키보드**: 검색 상자에서 ↓ 는 첫 결과로, Enter 는 첫 결과 열기, 결과 행 사이는 ↑↓, 맨 위에서 ↑ 는 검색 상자로. **Esc 는 검색어를 지우지 못한다** — `editor/ui/modalStack.ts` 가 document 캡처 단계에서 먼저 가져가 자료집을 닫는다(중첩 필드가 삼키지 못하게 한 의도된 설계). 결과 없음 안내는 `role="status"`.
- 번역: 새 문구 8개를 `{en,ja,zh}.json` 에 넣었다. 경로는 조각마다 span(번역기는 조각 단위로 찾는다).

## 자료집 「메뉴·시스템」 탭 — ESC 메뉴·대사창·갤러리/엔딩/저장 카드 한 화면 (2026-10-17, 미연시 3단계)

- 탭 id `menuSystem`, 라벨 「메뉴·시스템」, testid `db-tab-menu-system`, 그룹 「시스템」(`system` 바로 뒤). `databaseMenuSystemTab.ts` 의 `renderMenuSystemTab(host)`. 카드 셋:
  - **ESC 메뉴**(`db-menu-system-menu-card`): 저작이 없으면(일반 게임) 옛 동작 안내 + 시작점 셋(`…-starter-custom|romance|collector`). 있으면 줄마다 이름 입력(`…-label-<명령>`, change 로 확정, 1~12자)·▲▼(`…-up|down-<명령>`)·✕(`…-remove-<명령>`), 아래 「항목 추가」 선택+추가(`…-add-select`·`…-add`), 되돌리기(`…-menu-reset` = `meta.oprnFieldMenu` 삭제). 「타이틀로」는 항상 맨 끝·이동 불가. 연애 게임은 저작이 없어도 기본 메뉴가 보이고 첫 편집이 그 게임만의 저작이 된다.
  - **대사창**(`db-menu-system-dialogue-card`): 백로그·오토·스킵·숨기기 스위치, 백로그 줄 수(20~500, 백로그가 꺼지면 잠금+이유), 불투명도(0.4~1), 기본 대사 속도·오토 속도·스킵 범위(읽은 글만/전부)·글자 언어. 값은 `meta.oprnDialogueSystem`.
  - **갤러리 · 엔딩 목록 · 저장 카드**(`db-menu-system-extras-card`): 스위치 다섯(갤러리·잠김 보이기·엔딩 목록·못 본 엔딩 ???·저장 카드)·글자 언어(대사창 따름)·현재 그림 칸/엔딩 수. 값은 `meta.oprnVnExtras`.
  - **대사창 룩**(`db-menu-system-look-card`, #2816 `meta.oprnVnLook`): 프리셋 선택(`…-look-preset`, 8종·설명·어울리는 곳 `…-look-fit`)과 이름표·선택지·대기 표시(프리셋 기본 또는 직접), 글자 크기·줄 간격·글자 간격·초상 등장·ESC 메뉴 색(룩과 같은 색/예전 청색 창), 읽은 글 옅게. 연애 게임은 소재별 기본 룩이 처음부터 적용(안내띠 `…-look-default-note`), 다른 장르는 「옛 대사창」 기본에서 프리셋을 고르면 시작한다(`…-look-legacy`). 값은 `meta.oprnVnLook`, 저장은 같은 `applyMenuSystemEdit({look})` 경로(검증 `validateVnLook`)이고 지우면 소재별 기본/옛 대사창으로 돌아간다. 조수 `set_vn_look` 과 같은 `mergeVnLook` 을 쓴다.
  - 맨 위 `db-menu-system-issues`: 메뉴 항목과 기능이 어긋난 곳(`menuSystemIssues(project).ui`)을 경고띠로 보이고, 고칠 수 있으면 단추(「백로그 켜기」「메뉴에 추가」…)를 붙인다. 엔딩·그림이 아직 없다는 안내(`endings-none`·`gallery-no-cg`)는 경고색이 아니라 안내색.
- **검증·규칙은 조수 도구와 같은 함수** — `src/project/menuSystem.ts`(잎 모듈): `validateMenuSystemEdit`/`applyMenuSystemEdit`(검증 먼저, 실패하면 프로젝트를 건드리지 않는다), `syncMenuFeatures`(메뉴에 백로그·갤러리·엔딩을 넣으면 꺼진 기능을 같이 켠다 — 도구 `configure_field_menu` 와 같은 함수), `menuSystemIssues`(도구 `review_game_systems` 의 어긋남 목록과 같은 원천, 화면은 `ui` 문장·도구는 `tool` 문장), `syncMenuUiStyle`(메뉴를 처음 저작하면 `menuUiStyle=field-list`, 지우면 `pixel` — 도구와 같음), `describeMenuSystemError`(영문 검증 오류를 화면용 한국어로). 새 규칙은 여기 한 곳에만 쓴다. `gallery-on-no-entry`(갤러리가 켜졌는데 저작 메뉴에 갤러리 항목이 없음)는 3단계에서 목록에 새로 들어갔다 — 도구의 `review_game_systems` 에도 같이 나온다.
- 저장 경로: `recordProjectSnapshot()` + `store.update(…, {scope:"system", label})`. scope 가 `system` 이라 모달 전체 새로고침을 일으키지 않고 탭이 자기 자리에서 다시 그린다. 되돌리기(Ctrl+Z·모달 되돌리기)는 편집 하나씩 되감는다(브라우저에서 확인: 이름→백로그→메뉴 시작이 거꾸로 풀림). 거절·연동 안내(`db-menu-system-rejection`·`…-notices`)는 그 프로젝트 판에 묶여 되돌리기·다른 편집 뒤 저절로 사라진다.
- 함정: 토글 스위치는 `.db-toggle-input` 이 다른 탭 CSS 에 눌려 체크박스 크기로 보일 수 있어 이 탭 스코프(`.db-menu-system-studio`, `system-studio.css`)에서 34×18 로 고정했다. `field()` 는 컨트롤 하나일 때만 — 속도·범위는 `segmentedControl`(그룹 필드). 모드(uxLevel) 숨김은 쓰지 않는다 — 이 저장소에 `databaseUxLevel.ts` 가 없고, 초보도 연애 기본값을 보고 꺼야 하므로 모든 칸을 보인다.
- **기기 단위 기록 안내(2026-10-17 수리 PR #2819 정책).** 한 번 본 엔딩과 한 번 연 CG 는 저장 칸이 아니라 이 기기에 남는다(`deviceRecords.ts`). 「갤러리 · 엔딩 목록 · 저장 카드」 카드의 안내 문장이 이를 밝힌다. `menuSystemIssues`: 저작 없는 연애 기본 구성의 「CG 0」은 경고하지 않고(작가가 갤러리를 직접 켠 경우만), 저작 메뉴에 갤러리 항목이 없으면 열 내용(CG 칸·엔딩)이 있을 때만 짚는다. `syncMenuFeatures` 는 작가가 저작해 둔 `oprnVnExtras` 의 꺼짐을 되돌리지 않고 알린다(도구와 같은 규칙).
- 다국어: 화면 문구는 en/ja/zh 카탈로그에 95개 추가(기계 번역 초안). `menuSystem.ts` 는 추출기 `SCAN_ROOTS` 밖이다(도구용 문장이 섞여 있어) — 화면용 문구를 추가하면 카탈로그에 손으로 넣는다.
- 시각 QA: `scripts/capture-menu-system-tab.mjs`(`DEV_SERVER_PORT`, `--mode beginner|expert`, `VIEWPORT=1024x768`, `LOCALE=en`). `?freshProject=1` 의 비동기 로드가 끝나기 전에 모달을 열면 프로젝트 전환으로 닫히므로 스크립트가 5초 기다린다.
- 집중 테스트: `node scripts/run-vitest.mjs test/menuSystem.test.ts`(공용 규칙·거절 문구·탭 렌더/클릭·되돌리기/다시 하기·SQLite 저장 뒤 `deserialize` 재로드).

## 자료집 전투 정리 — 전투 방식 두 가지·전투 화면 탭·안 쓰는 칸 삭제 (2026-10-02)

사용자 결정: 전투는 도트 측면(RM2003식)이 주축, 포켓몬식만 예외. 자료집에서 그에 안 맞는 칸을 걷어냈다. **저장값은 하나도 지우지 않는다** — 화면에서만 뺐다.

- **전투 화면 탭**(`databaseBattleScreenTab.ts`, 옛 `databaseUtilityRecordViews.ts` `renderBattleScreenTab` 대체): 카드 셋.
  - 「전투 방식」(`db-battle-method-card`): `db-battle-method-side` 도트 측면 / `db-battle-method-monster` 몬스터 대치. 방식 하나가 화면(`system.battleUiStyle`)과 규칙(`system.battleModel`)을 같이 정한다 — `src/project/battleMethod.ts` `applyBattleMethod`(측면 = 두 키 삭제 → retro2003 + RM 규칙, 몬스터 = `pokemon` + `gen1`). 조수 `set_project_settings battle.uiStyle` 도 같은 함수를 탄다(`projectTools.ts`, 허용 값은 `listActiveBattleSkinIds()` = retro2003·pokemon).
  - 창 색만 다르던 옛 측면 스킨 여섯은 #1895 에서 지웠다(저장값은 retro2003 으로 풀리고 창 색은 `battleLook.window` 로 옮겨짐 — [runtime-battle.md](runtime-battle.md)). 화면·규칙이 어긋난 옛 저장(예: retro2003 + gen1)은 `db-battle-method-rules-mismatch` 안내가 뜬다. 조수 `configure_game_systems battleModel` 도 `applyBattleMethod` 를 타서 규칙만 따로 바꾸지 못한다.
  - 「타격감」(`db-battle-hit-feel-card`, `db-field-system-battle-hit-feel`)과 「전투 화면 꾸미기」(`db-battle-look-card`, `battleLookFields`)는 시스템 탭에서 옮겨 왔다. CSS 스코프도 `.db-system-form` → `.db-battle-screen-studio`(`system-studio.css`).
  - 지운 것: 적 그림을 사선으로 늘어놓던 가짜 무대 미리보기·적 그룹 띠·「시스템 › 시작 설정 열기」 링크(`db-battle-screen-*`), 「전투 시스템 리소스」(`db-field-battle-system-resource` — 런타임은 아무도 읽지 않는 CSS 변수 `--runtime-battle-system2` 만 썼다).
- **시스템 › 시작 설정**: 전투 UI 스타일(`db-field-system-battle-ui-style`)·규칙 모델(`db-field-system-battle-model`) 칸 삭제. 전투 흐름·참전 수는 여기 한 곳에만 남는다(전투 화면 탭에 겹쳐 있던 사본 삭제). 「전투 화면 탭으로」 이동 버튼은 `switchToBattleScreenTab`.
- **적·종족**: 투명(`db-field-enemy-transparent`)·비행(`-flying`)·색조(`db-monster-species-hue`, 적 그래픽 대화의 색조)·몬스터 리소스 ID 글칸(`db-field-enemy-monster-resource`)·적 미리보기 일시정지(`db-enemy-preview-pause`) 삭제. 런타임은 `transparent`/`flying`/`graphicHue` 를 읽지 않는다(authoringOnly 공시도 같이 지웠다 — 아래 잔여 정리). 그림은 「그래픽 바꾸기」 대화로만 고른다. 종족과의 「그래픽이 종족과 다름」 표시는 그림(`monsterResourceId`)만 비교한다 — 지운 칸 차이로 고칠 데 없는 경고가 뜨지 않게. 조수 `upsert` 스키마(`dbTools.ts`)와 `set_project_settings resources`(`battleSystemResourceId`)에서도 이 칸들을 뺐다(저장·변경 함수는 옛 데이터 호환으로 남김).
- **아이템**: 옛 장비 프로필·사용 메시지 UI 는 이미 없었고 남은 죽은 코드만 지웠다(`databaseItemRecordView.ts`).
- **전투 애니메이션**: 레일 칸 `db-tab-animations` 삭제 → 도트 연출(`retroChoreographies`)의 하위 보기 「옛 전투 애니메이션 (대체용)」(`PARTY_SUBVIEW_PARENT.animations`, 하위 내비 `db-subview-retro-choreographies`·`db-subview-animations`). 도트 측면 전투는 스킬에 도트 연출이 있으면 셀 애니메이션을 그리지 않으므로(`battleDom.ts`) 연출 없는 스킬의 대체용·몬스터 대치 전용이다. 탭 검색 「전투 애니메이션」「animations」는 도트 연출에 걸린다(`LEGACY_TAB_SEARCH`). 전투 스튜디오 내비의 애니메이션 칸도 도트 연출로 바뀌었다.
- **소재 고르기**: 은퇴한 전투 배경은 고르기 목록에서 숨긴다(`resourceOptions.ts`). 이미 고른 값은 그대로 보인다.
- 남긴 것: 런타임의 `battleSystemResourceId` 처리 코드(옛 저장 호환). 파티 정면 스프라이트 `bskin-party-*` 는 2026-10-03 `deprecated/` 로 옮겼다(폴백은 도트 배틀러 — [runtime-battle.md](runtime-battle.md) 「옛 전투 그림은 deprecated/」).
- **소재 고르기(2026-10-03)**: 은퇴 스킨 배경 전부(rm2003·pokemon 포함)·옛 숲 레퍼런스·AI 고치·씨앗·슬라임 미리보기·EasyRPG Hornet 을 고르기 목록(`resourceOptions.ts` `RETIRED_PICKER_IDS`)과 몬스터·조수 목록(`monsterResourceCatalog.ts` `RETIRED_MONSTER_IDS`)에서 뺐다. 배경 목록에 슬라임이 끼던 `troop-preview` 판정도 지웠다.
- 잔여 정리: 「전투 스킨」「전투 UI 스타일」 문구를 「전투 방식」으로(전투 꾸미기·명령 CSS 「기본 모양으로」·조수 도구 설명, en/ja/zh 카탈로그 포함). 조수 활동 카드·리소스 고르기 창의 적 색조(`allowHue` 슬라이더·`hue-rotate`)와 `--enemy-pixel-hue` 필터, `databaseFieldSupport.ts` 의 투명·비행·색조 공시, 적 대기 스트립·재생 단추·`.flying` CSS, 몬스터 AI 생성의 그림 단계(그림은 아이템 아이콘만)를 지웠다. `battleSystemResourceId` 는 더 이상 리소스 삭제를 막지 않고 삭제 때 비운다(`resourceManager.ts` — 남기면 참조 검증이 프로젝트를 못 연다). 장르 프리셋 monster-collect 는 `applyBattleMethod(project, "monster")` 를 탄다. 리소스 관리자 「시스템 2」 분류는 남겼다 — 이벤트 「시스템 그림 바꾸기」가 system2 를 고르므로.
- 시험(실행 안 함):·`databaseBattleStudio.test.ts`·`battleLook.test.ts`·`battleSkinRegistry.test.ts`. 화면 증거 `verify-shots/db-battle-cleanup/{before,after}/`(`capture.mjs`).

## 전투 배경은 종류로 고른다 — 도트 측면 (2026-10-03)

사용자 결정 「(가) 배경 종류로」. 도트 측면(retro2003)은 배경 그림을 그대로 깔지 않고 `resolveSceneryBiome`(`src/assets/battleSceneryCatalog.ts`)이 겹 배경 다섯 종류(풀밭·숲·동굴·설원·사막) 중 하나로 풀어 네 장 겹 배경을 깐다. 이스턴 RPG 기본 배경·옛 스킨 배경은 이름 규칙으로 **전부 풀밭**이 되어, 그림 목록에서 무엇을 골라도 풀밭이었다.

- `src/editor/panels/battleSceneryPicker.ts` `battleSceneryField`: 자동 + 종류 다섯 카드(`<testid>-auto`·`-plains`…, role radio). 저장값은 `battle-scenery-<종류>`, 자동은 키 삭제. 옛 그림이면 「…은 「풀밭」으로 보입니다」(`-legacy`, 기본 숲 레퍼런스는 안내 생략), 업로드 그림(종류로 안 풀리는 id)은 그대로 깔린다(`-custom`).
- 「직접 그림」: 기존 그림 고르기를 그 아래 둔다(업로드·AI 생성용). 종류·옛 그림일 때는 빈 칸으로 보인다(`customPickerResourceId`) — 입력칸 testid(`db-field-troop-backdrop`·`db-field-terrain-backdrop-N`)와 fill 계약은 그대로.
- 쓰는 곳: 적 그룹 설정 카드(`db-troop-scenery-*`, 「배경 변경」은 종류를 차례로 넘김 `nextBattleScenery`), 지형 효과 「전투 · 표시」(`db-terrain-scenery-N-*`). 몬스터 대치(pokemon)는 그림을 그대로 쓰므로 예전 그림 고르기가 그대로 나온다.
- 「배경 움직임」(스크롤·물결·색 순환)은 그림 한 장을 움직이는 효과라 몬스터 대치에서만 보인다 — 측면에서는 칸을 숨긴다.
- 미리보기·목록 썸네일은 `battleBackdropPreviewUrl` 로 실제 전투에 보이는 그림(종류의 `preview.png`)을 쓴다. `battle-scenery-*` id 의 단일 그림도 땅 겹 → 합친 미리보기(`BATTLE_SCENERY_CATALOG[].preview`)로 바꿨고 웹 내보내기에 다섯 장을 싣는다.
- 조수: 적 그룹·지형·맵 전투 배경 칸 설명이 `BATTLE_BACKDROP_ID_HINT`(종류 id 쓰라)를 공유한다. 천공의 계단 층 배경도 종류 id 로 바꿨다(층 일곱 → 종류 넷).
- 소재 고르기에서 지운 측면 스킨 다섯(ff·chrono·octopath·bravely·goldensun) 배경도 숨긴다(`RETIRED_PICKER_IDS`, rm2003 은 retro2003 기본 배경이라 남김).
- 시험(실행 안 함): `mgL5bvisBackdropMotion.test.ts`, `skyStairGame.test.ts`, e2e `qa-troops`·`sky-stair-multi-enemy-battle`. 증거 `verify-shots/battle-scenery-picker/{before,after}/`.

## 레트로 전투 기믹 편집 칸 (2026-09-30)

retro2003 전투 기믹이 JSON 에만 있던 것을 화면에서 고칠 수 있게 했다. 증거·캡처 목록은 `verify-shots/retro-editable/SHOTS.md`.

- **스킬** (`databaseCombatRuleFields.ts` `skillAreaAndComboFields`, 전투 규칙 카드 안): 범위(`skill-area-shape`: 없음|원|직선) · 반경(`skill-area-radius`, 1~640) · 연계 배우 1~3(`skill-combo-actor-1..3`). 저장은 `updateDatabaseRecord("skills", id, { area, comboActorIds })` (`updateSkillRecord` 화이트리스트). `normalizeSkillRecord` 가 `comboActorIds` 를 **2명 미만이면 지운다** — 한 명만 고르면 저장값이 비고 패널이 재렌더돼 선택이 사라지므로 `pendingComboSlots`(레코드 id 별 임시 슬롯)가 재렌더를 넘어 선택을 들고 있다가 2명이 되면 저장하고 비운다. `databaseSkillRecordView.ts` 는 `area`/`comboActorIds` 만 있는 스킬도 전투 규칙 카드를 연다.
- **상태** (`databaseStateRecordView.ts` `retroGimmickControls`, `state.runtimeEffects` 부분 병합): 게이지 정지(`db-state-rt-freezes-gauge`) · 버서크(`db-state-rt-forced-attack`, `forcedAction:"attackRandom"`) · 물리/마법 방어 배율(`db-state-rt-physical-defense`·`-magic-defense`) · 속성 등급 덮어쓰기(`db-state-rt-element-<id>`, 「덮어쓰지 않음」·A~E). 2026-10-01 반응·표적 7칸: 반격 %(`db-state-rt-counter`) · 회피 %(`-evasion`, 최대 95) · 도발(`-taunt`) · 감싸기(`-cover`) · 리플렉(`-reflect`) · 리레이즈 HP %(`-reraise`) · 선고 차례(`-doom`, 1~9). 변신 그림(`db-state-rt-transform`, 파티원 9칸 시트 목록 + 조수가 넣은 다른 id). 스킬 「전투 규칙」 카드: 게이지 밀기(`feature16-gauge-shift`, -100~100) · 힘 모으기 턴(`feature16-charge-turns`, 0~3) · 소환 그림(`feature16-summon`, 파티원 시트 목록 — `partyPixelChoices` 를 변신과 같이 쓴다). 0·끔은 칸을 지운다(undefined). 런타임 의미는 [runtime-battle.md](runtime-battle.md) 「반응·표적 상태 7종」.
- 이미 화면에 있던 것(타격별 배율·피해 공식·상태 변화·우선도·속성·재사용 대기·급소·HP 대가·흡수·입력 커맨드·명중 보정·행동 불가·행동 제한)은 새로 만들지 않았다.

## 도트 연출 탭 · 애니메이션 갤러리 (2026-09-30, A2)

2026-10-05 손 도트 24종은 사용자 반려로 기본 연출/시트 색인·기본 스킬·기존 프로젝트 자동 수렴에서
철회했다. `retroPixelAnimationRecords.ts`의 기본 `anim_px_*`는 기존 17종이다.
반려 그림/배선/기술 확인 기록은 `docs/experiments/shared-hand-fx-20261005/rejected-release/`와
`verify-shots/shared-hand-fx-20261005/SUMMARY.md`에 보존한다. 형식 확인을 그림 승인으로 보지 않는다.
사용자 프로젝트 정본에는 이 묶음을 쓰지 않았다. 저자가 직접 만든 기존 행을 삭제하는 마이그레이션도 없다.

- 탭 `retroChoreographies`(전투 규칙 그룹, 「도트 연출」, `database.ts`). 기본 연출 1130개는 「기본」 배지의 **읽기 전용**이고 「복제해서 고치기」로 `chor_<slug>` 사본을 만든다. 추가·복제·삭제(삭제는 「쓰는 곳」 스킬 수를 경고). 오른쪽 「쓰는 곳」은 그 연출을 부르는 스킬 목록.
- 편집기 `databaseRetroChoreographyView.ts`: 이름·설명·모션·층 행(시트·앵커·시작 ms·배율·반복·「타마다」)·위/아래/삭제/추가, 시간축 막대(층 시작~끝), 무대 미리보기(`databaseSkillRetroStage.ts` 재사용, 고칠 때마다 다시 재생). 층 행의 숫자칸은 `.db-field` 를 고정폭으로 둬야 한다 — `numberField` 스테퍼가 `width:100%` + `container-type:inline-size` 라 shrink-wrap flex 부모에서 16px 로 접힌다.
- 갤러리 `databaseRetroGallery.ts` + `styles/database/retro-gallery.css`: 시트 갤러리(910장, CSS `steps()` 로 프레임 순환 썸네일)와 연출 갤러리 둘 다. 한국어 낱말 검색은 `src/assets/retroSearchIndex.ts`(「번개」 = 시트 20·연출 28, 「번개 사슬」 = 시트 5·연출 10), 필터, 48개씩 쪽수. 선택하면 무대에서 미리 재생.
- 스킬 탭 `db-skill-retro-picker` 는 이 갤러리 위로 다시 쓰였다(testid `-status`·`-clear` 유지, 고르기 버튼 「이 연출을 이 스킬에 쓰기」).
- 캡처: `node scripts/capture-retro-choreo-a2.mjs`(dev:worktree 9807, `?freshProject=1` 메모리 세션) -> `verify-shots/retro-choreo-a2/`.

## 연출 손잡이 카드 · 상태 「몸에 남는 표시」 (2026-09-30, B)

- 도트 연출 편집기(`databaseRetroChoreographyView.ts`)에 카드 `db-retro-choreo-handles`: 속도 슬라이더(`-speed`, 0.5~2)·무게 칩 3개(`-weight`, `button[data-weight]`)·색조 칩 행(`-tint`, 「원래 색」 포함)·화면 효과(흔들림·번쩍임·어둡게·컷인)·층별 효과음. 값이 기본으로 돌아오면 필드를 지워 A1 과 같은 저장 모양을 지킨다. 필드 조각은 `databaseRetroHandleFields.ts`. 스킬 탭 연출 카드는 「자동 추천」 결과도 보여 준다.
- 상태 탭에 select `db-state-battle-aura`(「걸려 있는 동안 몸에 남는 표시」, 8종 + 기본): `updateDatabaseRecord("states", id, { battleAura })`, 비우면 필드 삭제.
- 캡처 증거: `verify-shots/retro-choreo-b/g0-handles-before.png`·`g1-handles-after.png`(`?freshProject=1` 메모리 세션 — 정본 저장 증거 아님).

## 스킬 탭 「도트 연출」 고르기 (2026-09-30)

스킬 탭 「연출」 카드의 `db-skill-retro-picker`(`src/editor/panels/databaseSkillRetroPicker.ts`): 낱말 검색·모션·속성·계열(직업/몬스터 계열 칩)로 계약 약 850개를 거르고 목록에서 고르면 `updateDatabaseRecord("skills", id, { retroChoreographyId })` 로 저장하며 무대(`db-skill-retro-stage`)가 그 연출로 다시 그려진다(「빌려 온 연출: 이름 (id)」 상태 줄, 「연출 지우기」). 색인·필터는 `retroSkillCatalog.ts` 의 `retroChoreographyEntries`/`filterRetroChoreographies` 를 조수 도구와 공유한다. 스킬 id 자체가 계약이면 고르기는 안내만 보인다. 캡처: `scripts/capture-retro-choreo-a2.mjs` -> `verify-shots/retro-choreo-a2/d*.png`(옛 capture-retro-picker.mjs 는 폐기).

## 적 그룹 「전투 뒤」 구획 (2026-09-28)

- 적 그룹 폼 구획 탭에 「전투 뒤」(`db-troop-section-after`)가 붙었다. `src/editor/panels/databaseTroopAfterBattlePanel.ts` — 결과 탭 셋(`db-troop-after-battle-tab-victory|defeat|escape`) + 명령 목록 하나(`db-troop-after-battle-command-list`, 피커 문맥 "map").
- 조건·빈도가 없다. 결과가 곧 조건이다. 저장은 `updateDatabaseRecord("troops", id, { afterBattle })` → `updateTroopRecord` 가 `normalizeTroopRecord` 로 빈 결과를 지운다.
- 참조 위치(`databaseCommandReferences`)에는 `troopBattleEvent` 종류에 페이지 이름 「전투 뒤 · 이겼을 때」 로 실린다. 런타임 계약은 [runtime-battle.md](runtime-battle.md) 같은 날짜 절.

## 자료집 헤더 저장 상태·발 줄·연결 칸 (2026-09-27)

- 헤더에 자동 저장 상태 칩(`db-header-autosave`)을 두고, 푸터는 얇은 발 줄로 압축했다. 레코드 상세의 연결 칸(`databaseRecordConnections.ts`)이 타 탭/맵 참조를 보여 준다. (1단계 2단 그룹 띠는 2026-11-28 단일 통합 레일로 대체됨.)

## 맵 그룹 목록 수리 — 출처·썸네일·레일 (2026-09-27)

- **공용 킷 판정에 성채를 넣었다.** `spatialCatalog.isBundledFurniturePackKit` 가 번들 `opengameart_castle`(`tex_opengameart_castle`) 의 `castle-measured-*` 14종(잔디 중심·분수 전체…)을 몰라 「내가 만든 항목」으로 내보냈다. 새 번들 킷 시드를 추가하면 이 함수에도 같은 변경에서 넣어라. `test/spatialCatalog.test.ts` 는 전에 이 타일셋을 필터로 빼고 검사해서 결함을 못 봤다 — 지금은 「내 설계」에 없고 기본에 있음을 직접 단언한다.
- **지역 목록 축소본 129장을 채웠다.** `catalogListImage` 는 `/assets/catalog-thumbs/…` 가 없으면 원본으로 넘어간다. `public/assets/region-references/*.png` 208장 중 129장이 축소본 없이 1216×960 원본으로 카드에 실렸다. 새 참고 사례 PNG 를 넣으면 `python3 scripts/content/build-catalog-thumbs.py` 로 축소본을 같이 커밋한다.
- **목록 썸네일(`renderSpatialListThumb`)** 은 기본 세계를 `renderWorldCatalogThumb`(지역 점 배치), 맵이 연결된 지역을 `regionMapPreview` 로 그린다. 전에는 둘 다 `tilesetListThumb`(시트 귀퉁이)로 떨어져 모든 세계 카드가 같은 그림이었다.
- **레일 탭 검색은 `position: sticky`** 이고 구획 머리는 그 아래(`top: 40px`)에 붙는다. `.db-tabs` 의 `scroll-padding-top: 72px` 가 `revealActiveTab`(`scrollIntoView nearest`)이 활성 행을 고정 머리 밑에 숨기지 않게 한다. 맵 그룹은 레일 맨 아래라 이 탭을 열면 레일이 스크롤되고, 전에는 검색 칸이 반쯤 잘린 채 사라졌다.
- 오브젝트 인스펙터의 `.spatial-object-field` 입력·선택은 `min-width: 0` + `max-width: 100%` 로 패널 폭 안에 머문다(긴 타일셋 이름이 밖으로 밀던 결함).

## 자료집 열기 (2026-09-24)

도구의 자료집은 `openDatabaseModalLazy`가 연다. 본문 묶음(실측 약 1.4MB)은 편집기 첫 화면 그래프에 넣지 않고, 메뉴 모듈이 잡힌 다음 프레임에 미리 읽은 뒤 창까지 만들어 숨겨 둔다. 탭을 지정하지 않은 클릭은 그 창을 보여 준다. 아직 읽는 중이면 「여는 중」 껍데기를 띄우고, 실패하면 다시 열기가 남는다. 특정 탭으로 점프하면 숨겨 둔 창은 버리고 그 탭을 새로 연다.

## 게임 오버 라이브러리 저작 (2026-09-23)

`시스템 → 게임 오버`는 `databaseGameOverLibrary.ts`가 소유하는 이름별 라이브러리다.
공통 설정(`system.gameOver`)을 유지하고 최대 64개 `system.gameOvers[]`를 생성·복제·이름 변경·삭제한다.
`defaultGameOverId`는 전투 전멸과 ID 없는 명령의 기본값이다. 기본값 또는 이벤트에서 참조하는 항목은 삭제할 수 없다.
`gameOverReferenceCounts`는 맵 페이지·공통 이벤트·트룹·엔딩 내부의 중첩 명령을 센다.

각 항목은 장면 시퀀스(텍스트/이미지/영상/음성/음악), 종료 화면 배경·음악·문구, 화면 연출과 패배 후 처리를 따로 갖는다.
연출 `classic/horror/blackout`과 결과 `menu/recover/title`은 독립적이다. 회복 장소와 암전·정적·메뉴 대기·메시지 시간을 편집한다.
`게임 오버`/`주인공 사망` 명령의 선택기는 `gameOverId`를 저장한다. 조건 분기의 각 가지에 다른 ID를 선택하여 멀티 게임 오버를 만든다.
명시한 ID가 없는 경우 에디터/프로젝트 참조 검증에서 오류가 난다.

전체 미리보기는 `createTerminalSurface` + `playGameOverPresentation`으로 출하 플레이어와 같은 연출을 사용한다.
재시도·귀환·타이틀 콜백만 시뮬레이션하며 프로젝트/세션을 바꾸지 않는다. Esc·항목 변경·탭 닫기·프로젝트 교체 때 입력/음악/타이머를 해제한다.
`CinematicTarget`은 기존 문자열 외에 `{gameOverId}`를 받아 항목별 변경/미디어 티켓을 격리한다. 복제는 깊은 복사다.

실제 에디터 저작 → serialize/deserialize → 독립 player.html 재생 증거: `docs/reviews/2026-09-23-game-over-library/`.
QA fixture는 메모리 전용이며 정본 프로젝트 저장 증거로 취급하지 않는다. `scripts/qa/runtime/game-over-library.probe.mjs`가 재현 스크립트다.

## 장소 탭 라이브러리 우선 배치 (2026-09-21)

- 장소 탭은 라이브러리 목록을 먼저 표시하고 「속성」 선택 시 스테이지/인스펙터를 연다. 상세 계약은 [spatial-catalog-ui.md](spatial-catalog-ui.md)를 참조한다.

## 몬스터 종족의 전투 뒷모습 (2026-09-20)

> **2026-09-21 타일 화면 개편:** 타일 탭은 `tilesetSettingsPanel.ts`의 전용 라이브러리이며
> 첫 내부 탭은 **AI 참고문서**다. 설정 폼은 별도 탭으로 이동했고, 장소용 설계/배치 셸,
> 별도 AI 분석 런처·JSON 붙여넣기·생성 감사 레일은 타일 UI에서 제거했다.
> 아래 과거의 "기본 통행 화면" / "생성 감사 레일" 설명보다
> [현행 구성과 제거 범위](tileset-reference-documents.md#타일-화면-구성-2026-09-21)를 우선한다.

종족 그래픽 영역의 `전투 뒷모습` 리소스 선택기는 `graphic.backResourceId`를 편집한다. monster 리소스를 선택하거나 지울 수 있으며 기존 `currentSpecies`/`updateSpecies` 경로를 사용한다. 별도 필드 그래픽이나 정면 그래픽을 덮어쓰지 않는다. QA 선택자는 `db-monster-species-back-resource`. 후면 전투 방향에서만 적용하며 없으면 기존 그래픽을 사용한다.

## 이벤트 초안 원본의 삭제 참조 (2026-10-02)

`databaseEventReferences.eventReferenceMatches`는 이벤트 작업본과 `edit` 초안의 저장 원본을 함께 검사한다. DB 레코드·스위치/변수·리소스·공통 이벤트 삭제 가드에 공통 적용하며, 페이지 조건·명령·그래픽 및 기존 메타데이터 검사 범위를 원본에도 그대로 적용한다. 작업본에서 참조를 지운 것만으로는 삭제할 수 없고 이벤트를 적용한 뒤 삭제한다. 같은 이벤트의 작업본과 원본이 둘 다 참조해도 위치는 한 건이다.

새 초안의 생성 기준본과 `remote-delete` 충돌의 원본은 정본 저장 대상이 아니므로 검사하지 않는다. 현재 작업본의 참조는 두 경우 모두 보호한다. `project/eventDrafts.discardEventDraft`도 `remote-delete` 취소 시 이벤트를 제거하여 오래된 원본을 부활시키지 않는다. 저장 투영·vault·취소가 같은 삭제 계약을 따른다. 회귀 소스는 `databaseDraftReferenceGuards.test.ts`, `eventDraftVault.test.ts`; 테스트 실행은 별도 승인 범위다.

## DB 삭제의 스킬·주인공 권한 참조 (2026-10-02)

- 스킬 삭제는 아이템의 `skillId` 외에 `learnedSkillId`(스킬북), `activateSkillId`(발동 효과), 직업 `battleCommands[].skillId`도 차단한다. 습득 목록에 없는 전투 명령 전용 스킬도 참조다.
- 주인공 삭제는 시작·현재 파티 외에 직업 `equipmentPermissions.actorIds`, 장비 `equippableActorIds`, 아이템 `usableActorIds`와 레거시 `equipmentProfile.equippableActorIds`를 검사한다.
- 이 필드들은 `io/references.ts`가 저장본 로드 시 검사하는 외래 키다. 현재 아이템 종류에서 숨겨진 필드도 저작값으로 보존되므로 삭제 가드에서 제외하지 않는다. 참조를 자동 삭제하지 않고 소유 레코드 이름을 안내한다.
- 공용 검사 `projectDatabaseReferenceMessage`를 UI와 AI 삭제가 함께 사용한다. 회귀 소스:. 이 변경 세션에서는 테스트/게이트를 실행하지 않았다.

## 감사 후속: 참조를 보존하는 삭제 경로 (2026-09-20)

- 기본 DB 9종의 삭제 검사는 `databaseRecordReferences.ts`의 `projectDatabaseReferenceMessage(project, collection, id)`가 소유한다. `databaseReferences.ts`는 현재 store를 전달하는 UI 어댑터다. AI 삭제는 자기 draft를 전달한다. store를 AI 도구에 import하지 않는다.
- 작물 씨앗/수확물, 몬스터 종족의 레벨 스킬, 맵 인카운터/필드 스폰, 직업 간 승급/장비 권한을 검사한다. 아이템은 기존 `collectProjectItemReferenceIds`를 보조 판정으로 재사용한다.
- 명령 스캐너는 상점 실패 및 전투 결과 3분기까지 검사한다. 생활 목적지 switchId도 삭제/미사용 판정의 참조다.
- 제작법 삭제와 ID 변경은 `databaseCraftReferences.ts`를 공유한다. 명령·생활 스킬·번들·박물관 보상을 모두 본다.
- 수정·검증 범위와 미해결 목록: `docs/reviews/2026-09-20-data-integrity-fixes.md`. 회귀 테스트 추가, 이 세션에서는 테스트/게이트 미실행.

## 장소 통합·복합 공간 편집 요약 (2026-09-13~15)

- 맵 레일에서 독립 `spatialSpaces` 항목을 제거하고 `spatialPlaces` 아래 단일 「장소」 목록으로 통합했다(실내·실외·건물·기존 방 규칙 모두 포함). `spatialNewPlaceDialog.ts` / `spatialNewPlace.ts` 가 새 장소 생성을, `spatialCompositionWorkspace.ts` 가 같은 타일셋 직접 구성(타일·오브젝트·장소 조합, 40단계 로컬 취소, 「건물로 묶기」, 방/층 추가·제거·연결 편집)을 소유한다. 상세 통합 계약과 갤러리·셸 UX는 [spatial-catalog-ui.md](spatial-catalog-ui.md)를 참조한다.

## Placed-place child proposal adapter (2026-09-08)

Association-based child lifecycle, frozen actual read models, clone/deletion data, and placed-member UI binding: [spatial-placed-space-edits.md](spatial-placed-space-edits.md).

## Monster resource metadata worksheet (2026-09-07, RM tab 2026-09-12)

- **공용 몬스터 미리보기 (2026-10-02):** 140종 native 시트의 `idle_a` 한 칸이다. 옛 painted starter/monsters 그림과 이름 추정 폴백은 폐기했다([공용 몬스터 폐기](native-enemy-retirement.md)).
- **진입·소유권:** Database > 전투 몬스터 > 몬스터 소재(`databaseMonsterResourceEditor.ts`, `monsterResourcePresentation.ts`, `styles/database/enemies.part-3.css`)는 전투 적 목록 툴바에서 열리므로 게임플레이 적이 비어 있어도 전체 소재 카탈로그에 접근할 수 있다. 카탈로그·정규화 권위는 `monsterResourceCatalog` / `monsterMetadata` 다.
- **상태·변이 계약:** 이름·줄바꿈 태그·설명은 Apply 전까지 로컬 초안이며, 표시 기준선 대비 변경 필드만 패치한다(빈 태그/설명은 명시 초기화, 무변경 Apply는 히스토리 미기록). 성공 시 `recordProjectSnapshot` + `scope: "assets"` 라벨 `store.update` 1회, Reset도 같은 경계를 쓴다. 게임플레이 스탯/스프라이트/종족은 수정하지 않는다. 검색은 효과 ID/이름/태그/설명 기준, 행 버튼은 roving-tabindex, 더티 초안은 선택·초기화·닫기·Escape 시 폐기 확인을 거친다. 프로젝트 교체 시 다이얼로그 쓰기 권한을 영구 회수하고 알림을 표시한다.
- **리소스 관리자 몬스터 탭 (2026-09-12):** 리소스 관리자 「몬스터」 카테고리(`resourceManagerViews.renderResourceWorkbench`)도 같은 `listMonsterResources` 카탈로그를 표시한다(업로드 > 번들 > 프로필 충돌 해소, 효과 이름·상태·태그·설명 읽기 전용 표시, 번들 항목은 삭제 불가). 메타데이터 편집은 DB 워크시트가 계속 소유한다.

## Shared database CSS ownership (2026-09-06)

`studio-v2.css` owns the shared numeric composite: one 32px border box and
28px side buttons, with the existing 120px container collapse. Its generic
input, focus, disabled and card-input rules exclude the composite interior.
The earlier duplicate stepper chrome in `modern-controls.css` is removed;
that sheet retains native checkbox/radio/range/select behavior. Animation's
vertical scroll belongs to `animation-editor.css`; `battle-studio.css` no
longer overrides it with visible overflow. No playback or mutation paths change.
Rendered regressions: `test/e2e/database-css-ownership.spec.ts`, run with
`playwright.db-css.config.ts` (Chromium and Firefox supported, zero retries).
A frozen dev server caches transforms: after an edit restart only the owned
worktree server before measuring, and bind evidence to its cwd/revision.

Shared section navigation now belongs to `workspace-modern.css`; equivalent
actor/enemy controls reuse its 34px grammar. CRUD chrome and 12.5px captions
belong to `studio-v2.css`, with document/System variants kept scoped. Bare Life
numeric inputs retain native spinners and their change-only commit semantics.
Modal-body overflow belongs to `sidebar.css`; cards, legends and list ordinals
to `studio-v2.css`; ordinary 24px DB rows to `record-list-modern.css`; 36px actor
portraits to `desktop-record-shell/13-actor-studio.css`. `record-thumbs.css` keeps
non-DB 32px defaults. Grid-card actions retain intrinsic width through the
workspace's direct-child `justify-self: start` constraint.
The shared danger token is #B91C1C after the earlier color failed contrast on
its actual hover tint. Database close restores the connected opener, or its
logical replacement after a topbar rerender, without stealing focus on tab reuse.

`npm run audit:db-css-ownership` records the import graph, scoped role owners,
retained-important reasons and removed-declaration mappings. Owner proof requires
the exact normalized selector, file, at-rule context and property (including
valid shorthand coverage); descendant/prefix matches are not replacements.
Narrowed rules split retained and excluded consumers rather than assigning an
unrelated intrinsic default. Required DB surface execution consumes per-file
Vitest results and rejects missing, zero-assertion, skipped or failed coverage.
The audit defaults to the merge-base with `origin/main`, so unrelated upstream
style changes are not attributed to this branch. An explicit positional revision
replays a historical comparison. A valid baseline missing a newly added sheet
contributes zero declarations; invalid revisions and unreadable existing blobs
remain errors. Historical comparisons spanning unrelated removals fail closed
until those removals have real ownership evidence.

## 전투 몬스터 표시 크기 (2026-09-06)

- 전투 몬스터 → 외형 → 그래픽의 `전투 표시 크기 (%)`는 기존 `sliderStepperField`를 사용한다. 숫자/슬라이더 testid는 `db-field-enemy-battle-scale-stepper` / `-slider`; 10~300%, 1% 단위, 기본 100%다.
- `EnemyRecord.battleScalePercent?`를 기존 `updateDatabaseRecord` → `updateEnemyRecord` 경로로 편집하므로 저장·감사 로그·병합 실행 취소를 공유한다. `upsert_enemy`의 동일 이름 정수 필드도 같은 정규화를 거친다. 기본값 100%는 정규화 시 필드를 생략한다. 다른 적·종족·능력치·이미지 매핑은 바꾸지 않는다.
- 이 값은 전투 이미지 크기만 바꾼다. 100%를 초과해 전투 화면을 넘는 요청은 종횡비를 유지하며 화면 안에 맞춰 표시하고, 저장된 요청 백분율은 바꾸지 않는다. 안내에도 이 상한을 명시한다. 작업실 미리보기는 소재 확인용 고정 크기를 유지하고, 그래픽 카드 안내대로 `시험 전투`에서 실제 크기를 확인한다. 맵 스프라이트 크기는 별도다.
- 회귀:의 실제 폼 입력/포커스/독립 레코드 보존/프로젝트 저장→로드→저장 및 RM·몬스터 대치 렌더 계약. 브라우저에서는 1024/1280/1440 폭에서 외형 탭 숫자·슬라이더를 조작하고 시험 전투 진입·복귀·재열기를 확인한다.

## 전투 명령 배치 스튜디오 (2026-09-05)

- Custom CSS는 `databaseBattleCommandCss.ts`가 소유한다. 직업 배치 아래의 프로젝트 공통 편집기로 유효한 입력만 스타일 샘플에 즉시 반영하며 적용 시 history + store 변경을 남긴다. 잘못된 입력은 적용을 막고 마지막 유효 미리보기를 유지한다. 저장된 CSS 복원·다크 프리셋·기본 스킨 복귀를 제공한다.
- 미적용 초안과 마지막 유효 미리보기는 프로젝트 식별자·저장된 CSS가 같은 동안 재렌더링에 보존한다. 직업 배치 직후 예약된 DB 렌더나 미리보기 토글이 입력을 지우면 안 된다. 프로젝트 또는 저장된 CSS가 바뀌면 초안을 새 기준으로 초기화한다. 기본 스킨 복귀는 아직 적용하지 않은 프리셋도 지우며 이 경우 불필요한 history를 만들지 않는다.
- 공용 `restoreFocusAfterRerender`는 두 번의 DOM 교체를 계속 지원하되, 사용자가 다른 살아 있는 컨트롤로 포커스를 옮기면 남은 복귀 프레임을 중단한다. 새 복귀 요청은 이전 요청을 대체한다. 이전의 무조건 8프레임 복귀는 빠른 다음 클릭과 CSS 타이핑을 빼앗았다.는 프레임 큐를 직접 진행해 타이밍 운에 기대지 않고 검증한다.
- 저장 필드는 `system.battleCommandCss`이며 `battleCommandCss.ts`의 제한된 선택자·시각 속성 문법을 편집기/출하 플레이어가 공유한다. 임의 선택자, URL, CSS 변수, at-rule은 허용하지 않는다. `test/e2e/battle-command-css.spec.ts`는 패키지 내보내기/재가져오기, `scripts/qa-battle-command-css.mjs`는 편집한 데이터를 별도 player.html 하네스로 넘겨 실제 메뉴·키보드 실행을 검증한다.
- `databaseUtilityRecordViews.ts`는 기존 카탈로그 CRUD/필드/testid와 지형·전투 화면을 유지한다. 새 `databaseBattleCommandStudio.ts`가 직업 선택, 네이티브 드래그 배치/재정렬, 버튼 대안, 상태 안내와 실제 메뉴 해석을 소유한다.
- 카탈로그 팔레트와 선택한 직업의 저장된 `battleCommands` 보드가 나란히 온다. 카탈로그 편집은 그 아래의 기존 입력 필드이며 카드의 `원본 편집`으로 바로 이동한다. 카탈로그 순서는 직업 메뉴 순서가 아니다. 배치는 id를 유지한 값 복사이며 기존 직업 덮어쓰기를 전역 편집으로 동기화하지 않는다.
- 직업 선택과 교체 가능 상황 체크는 편집기 상태뿐이다. `insertCatalogClassCommand` / `reorderEditableClassCommand`의 검증 모델을 사용하고 성공 때만 snapshot + labeled `store.update`를 남긴다. 제거는 남은 배열(기존 초과 행 포함)을 보존한다. 고정 `cmd_change`는 이동/제거 불가, 편집 가능한 행은 최대 6개다.
- 드래그는 인메모리 세션 토큰과 DataTransfer 값, 시작 당시 직업 배열/카탈로그를 현재 store와 비교한다. malformed/stale/cross-class/duplicate/full은 데이터·history 무변경이다. 삽입 위치에 텍스트와 indigo 선을 표시하며 추가/위/아래/제거 버튼, 포커스 복귀, polite live 상태가 같은 편집 경로를 제공한다.
- 리뷰 후 안전성 계약: 삭제된 선택 직업의 남은 버튼은 다른 직업으로 대체하지 않고 편집을 거부한 뒤 화면만 갱신한다. 기존 중복 ID 행은 직업 ID·메뉴 스냅샷·편집 행 인덱스로 구분하여 한 행만 삭제/이동하며, 모호한 ID 전용 이동은 거부한다. 카탈로그 새 ID는 모든 직업의 잔존 참조까지 예약한다. 포커스 복귀는 `data-testid` 문자열을 정확히 비교하므로 따옴표·역슬래시가 있는 저작 ID도 바꾸지 않는다.
- 미리보기는 `battleCommandsForActor`를 선택 직업으로 호출한다. 주인공이 없는 프로젝트는 저장되지 않는 임시 주인공으로 해석한다. 빈 배열 기본 행동, 포획 gate, 교체 상황을 그대로 반영하며 실행 버튼처럼 보이지 않는다. 몬스터 전용 메뉴/스킨 및 실제 동료 상태는 이 편집기 미리보기와 별도다. 스키마/전투 런타임은 변경하지 않는다.
- 집중 계약: `test/databaseBattleCommandsTab.test.ts`, `test/databaseBattleStudio.test.ts`, `test/e2e/battle-command-studio.spec.ts`. 브라우저는 실제 편집기, dragTo, 키보드, 제거/undo, 프로젝트 패키지 다운로드/재가져오기를 사용한다. evidence: `output/evidence/battle-command-studio-p1`.
- 리뷰 회귀: `databaseBattleCommandStaleClass.test.ts`, `databaseBattleCommandDuplicateRows.test.ts`, `databaseBattleCommandCatalogIds.test.ts`, `test/e2e/battle-command-focus.spec.ts`. 미리보기 표시 이름은 `battleCommandKindLabel`과 프로젝트 용어를 사용한다.

## 캐릭터·얼굴 메타데이터 (2026-09-06)

- 2026-10-04: GIF 공방에서 사람이 남긴 캐릭터와 `desc.json`도 같은 공용 화면에 표시한다. `sharedCharacters.ts`가 기존 호스트 공용 SQLite `charset-actor-kept`에서 그림·라벨·의상/역할 속성을 공급한다. 새/기존 프로젝트는 기존 공용 기본 자산 설치 경로를 사용하며 열린 에디터는 새로고침한다. `shared_charset_actor_` 그림은 실제 0번 칸만 표시하고 빈 7칸을 후보로 만들지 않는다. 폐기하면 공용 검색에서 빠지며 기존 프로젝트의 그림과 수동 얼굴 연결은 보존한다. 상세 저장/복구 계약은 [harnesses/charset-actor.md](harnesses/charset-actor.md)의 「남김 → 공용 캐릭터와 설명」.
- System 그룹의 `characterGraphics` (`db-tab-character-graphics`)는 `databaseCharacterGraphicsView.ts`가 기존 workspace/list/detail 빌더로 렌더한다. 주민 관계(`characters`)와 다른 면이며, 새로운 자산 목록이나 자동 이벤트 변경 경로를 만들지 않는다.
- `project/characterGraphics.ts`가 기존 `resourceProfiles`의 얼굴 `graphicAttributes`/`graphicNote`, charset `characterSlots`를 읽고 쓴다. 이름은 sprite의 경우 기존 `charsetLabels`, 얼굴은 profile.name이다. 두 그림의 종류·나이·성별·피부·머리·의상·역할은 독립이며 명확한 글자 특징만 기본 표시한다. 모호함은 빈칸이다.
- 상태는 pending/mapped/no-face, 품질은 unspecified/exact/approximate다. pending 이름 편집은 검토 완료가 아니며, no-face는 명시적인 값이다. 그림으로 얼굴을 지정해도 속성을 복사하지 않고 기존 맵·이벤트 명령을 바꾸지 않는다.
- `oprn-npc-face-mapping`(2026-09 개명 전 id `rpg-zzu-npc-face-mapping` 도 가져오기에서 받는다) v1 `mappings`를 가져올 때 label/note/status/faceResourceId를 보존하며 품질 생략은 unspecified다. v2는 같은 mappings에 attributes/quality를 더하고 `faces: [{resourceId,label,note,attributes}]`를 갖는다. 전체 검증 후 history + labeled store.update 한 번으로 적용한다. 중복·잘못된 칸·알 수 없는 얼굴은 전체 가져오기를 거부한다.
- QA 진입: 기존 데이터베이스 → 시스템 → 캐릭터·얼굴. `db-cg-view-sprites`/`db-cg-view-faces`, `db-cg-import-file`, `db-cg-import-json`/`db-cg-import-apply`, `db-cg-export`가 공개 표면이다. 이름·속성 필터와 얼굴 후보 필터는 독립된 editor-only 상태다. 테스트: `characterGraphics.test.ts`, `databaseCharacterGraphics.test.ts`; 브라우저/원격 저장 검증은 별도다.
## Character appearance catalog v1 (2026-09-06)

Database > Party > `캐릭터 외형` (`characterAppearances`,
`db-tab-character-appearances`) is a reusable visual catalog, separate from
resident relationships. `databaseAppearanceView.ts` and
`databaseAppearanceSlots.ts` reuse the Database Studio list/detail primitives.
Authors create partial records, edit name/appearance description, search without
replacing the input, duplicate independently, and see actor/page/portrait-command
usage before deletion. Deletion is blocked while referenced and never deletes
the underlying images.

Each set has a manually chosen walking charset/cell, a standalone face and an
optional bust. Slot upload opens the existing resource manager with the correct
kind; the author then selects the imported resource. Actor and event-page
selectors retain direct graphics and store only an appearance link. The existing
portrait command can select a shared set and explicit face/bust presentation.

Event-page selectors are upgraded to custom dropdown buttons. Before committing
an appearance change, focus that logical trigger so the event modal's existing
interaction snapshot can restore it after rerender. Keyboard QA must target
`data-custom-select-for`, not the hidden native select's testid. Choosing an
option through the actual popup is distinct from programmatic `selectOption`.

Event previews accept both canonical charset resource IDs and legacy texture
keys through the shared charset catalog lookup. Editor map markers also project
the appearance before resolving their texture/frame; reading only the stored
direct sprite would leave a linked NPC invisible in the event layer.
`characterAppearancePreview` and `editSceneRender` tests cover both boundaries;
`xvfb-run -a node scripts/qa/appearance-preview-proof.mjs` exercises the real UI.

AI generation is limited to face/bust candidates. Walking charsets are reference
inputs only, never generation outputs. The DB shows generated artwork before
explicit Apply; an occupied slot has an explicit replacement action. Existing
art remains until application, and a candidate image must load successfully
before Apply is enabled. The shared generation controller owns stale-target and
project-switch checks. World/lore coupling, expression variants and automatic
cutscene insertion are not part of v1.

Shared-catalog read line (2026-09-19): charset/face slots show one read-only line from the shared catalog (`sharedCharsetRow`/`sharedFaceRow` in `src/project/sharedCharacterFaceResolver.ts`) — label · status · quality · attributes. Bust has no shared concept and is excluded; uploaded/generated pictures state "no shared classification". Since 2026-10-01 the bust slot offers 「이 얼굴의 공용 흉상 연결」 when the face is a common expression cell — it writes `shared-<stem>-expressions-bust-base`, and dialogue emotions then swap to the matching expression bust (`src/assets/sharedPortraitAssets.ts`). A fourth slot, **full** (`CharacterAppearanceRecord.full`, kind `picture`), was added the same day with the same shared-link button; `resolveAppearancePortrait(…, "full")` falls back full → bust → face and changeFace accepts `presentation: "full"`. AI candidate generation stays face/bust only. No value sync, no writes, no schema change.

Tests: `characterAppearanceEditor`, `characterAppearanceLifecycle`,
`databaseTabIcons` and `databaseSidebarNav`. The supported viewport matrix is
1024x768, 1280x800 and 1440x900; list and detail have independent bounded scrolls.

## Concept navigation integration (2026-09-06)

PR617's concept-first Map rail is integrated with the current unified inventory
catalog: 34 primary destinations including Opening and Game Over, only
`scratchConcepts` and `tilesets` under Map,
catalog: 33 primary destinations after adding Character appearance v1, only `scratchConcepts` and `tilesets` under Map,
and `commonEvents` under System. Legacy Map destinations remain contextual/search
routes. `equipment` search finds the single `items` destination; programmatic
`equipment` navigation retains the catalog's equipment-filter/selection behavior.
The navigation setter applies tileset facets once without bypassing that alias.
The current multi-floor inn template remains authoritative (`dorm_bed_a`,
`upper_stair`); snapshot tests use those IDs, not the retired bedroom/stairs IDs.
Validation and replay boundaries are in `reports/pr617-621-integration.md`.

## Opening still media, sequence music and AI generation (2026-09-14)

### 새 프로젝트 기본 오프닝 (2026-09-21)

새 프로젝트는 createBlankProject에서 «왕국의 서막»(kingdom-day, dark-citadel,
hero-dawn과 스타터 타이틀 곡)을 받는다. createNewProjectSeed(packId, title)는
인터뷰의 제목을 meta와 마지막 타이틀 카드에 함께 넣는다. **store 로드 정규화에서
오프닝을 채우지 않는다.** undefined는 기존/삭제된 오프닝 없음이므로 저장·로드에 걸쳐
유지해야 한다. enabled:false도 그대로 유지한다. 9/21의 자동 채택 정규화기는
remove_opening 후 재로드 시 삭제를 되돌리는 결함으로 제거했다.

**새 프로젝트 타이틀 소리 (2026-11-24):** 같은 경로(`defaultSystem(true)`)가 타이틀 BGM
(`cc0-bgm-rtp-ttl-001`)과 커서·결정·취소 SE(`cc0-se-orp-interface-interface1/2/6`)를 채운다.
타이틀부터 시작해도 무음이 아니다. 옛 문서 기준인 `defaultTitleScreenSettings()` 는 계속 비어 있어
이미 저장된 프로젝트(저작자가 일부러 비운 칸 포함)는 바뀌지 않는다. 계약 테스트.

이미지 팩 생성·설치·검색·내보내기 계약과 실제 분량은 [opening-still-pack.md](opening-still-pack.md).
AI 컨텍스트는 intro 25번 줄에 이 사실을 명시한다.

오프닝·게임오버 탭의 그림 슬롯은 picker kind `image`(아이템 아이콘 457개) 대신 신설 kind **`still`** 을 쓴다:
배경화 → 타이틀 아트 → 생성·업로드 그림 순서가 앞에 오고, 기존 `image` 목록은 뒤에 통째로 남아 **아이콘으로
저작해 둔 저장본이 그대로 유효하다**. 버튼 배선은 그대로고 `databaseCinematicMediaFields`(표시)와
`databaseCinematicMediaActions`(검증·커밋)가 같은 kind 를 본다.

- `AI_GENERATABLE_PICKER_KINDS` 에 `still: "backdrop"` 을 넣어 그림 슬롯 피커에 기존 "AI로 만들기"(`aiImageGenerateField`)가
  그대로 붙는다. 생성물은 `kind:"backdrop"` 업로드 자산으로 등록되고 `still` 카탈로그에 바로 잡힐다.
- 「시퀀스 설정」 카드에 **배경음악**(`db-cinematic-music`, picker kind `music`, 비우기·파일 가져오기 허용)이 생겼다.
  슬롯 `{ kind: "music" }` 은 장면이 없어도 설정된다 — 시퀀스가 없으면 빈 시퀀스를 만들고 `musicResourceId` 를 쓴다.
- 업로드 경로: 음악 슬롯은 음성과 같은 `audio` 준비기를 타고, `still` 업로드는 종전처럼 `picture` 프로필로 등록된다.
- 브라우저 계약: `test/e2e/database-opening-still-media.spec.ts` — 배경화 후보 노출·선택 반영, AI 생성 필드 노출,
  배경음악 선택이 `system.opening.musicResourceId` 로 저장됨.

## Opening and game-over authoring (2026-09-06)

The System group contains dedicated `opening` / `gameOver` tabs, labelled
`오프닝` / `게임 오버` (`db-tab-opening` / `db-tab-game-over`). Their source of
truth is `project.system.opening` and `project.system.gameOver`, never
`project.database.system`. Existing System title controls retain their owner.

- `databaseCinematicView.ts` coordinates list/selection/revision and disposal.
  `databaseCinematicForms.ts`, `databaseCinematicMediaFields.ts` and
  `databaseCinematicControls.ts` build the focused form/picker primitives.
- `databaseCinematicActions.ts` owns ordinary scene edits and history;
  `databaseCinematicActionModel.ts` owns union/model helpers;
  `databaseCinematicMediaActions.ts` owns ticketed media selection/import.
  Reading an absent sequence does not materialize defaults. Settings are
  created only by edits; disabling does not delete authored scenes or media.
- New scenes are valid text records. Image/video intent remains view-local
  until a valid resource is ready. Kind conversion copies only common fields,
  so image motion cannot leak into a text/video record. The shared scene/time
  limits are enforced. Optional voice/background can be cleared; required
  media cannot become an empty or unknown reference.
- Every authored update has `scope: "system"` and a readable label. Typing uses
  coalesced history without replacing the active input; selection/navigation
  do not create history. A prepared upload adds asset, profile and consuming
  reference atomically, after project/scene/request freshness checks.
- The store emits over a live listener Set. An Actions controller mounted
  during a project-replacement notification tracks the project it already
  observes, rather than disposing itself on that same event. Later replacement,
  undo/import and explicit view disposal still invalidate old callbacks.
- `databaseCinematicPreview.ts` reuses `playCinematicSequence` and
  `createPlaySurface(resolvePlayResolution(project.system), "fit")`. Its Escape
  handler is installed before runtime keyboard capture, so Escape stops even
  an authored unskippable preview without also closing Database. Start reveals
  the stage; stop removes media, player surface and subscriptions and restores
  the active opener. Preview does not enable disabled settings in the project.
- `database.ts` and `databaseModal.ts` call `disposeDatabaseCinematicsIn` before
  leaving/evicting/closing cinematic views. These views are not reused from
  detached cache. Other Database caching stays unchanged.
- The same authored record is writable through the AI assistant since 2026-09-14:
  `get_opening` / `set_opening` / `remove_opening` / `list_opening_media`
  (`cinematicTools.ts`, system domain). `set_opening` replaces the whole scene list,
  so an AI edit and a tab edit land on one source of truth — `project.system.opening`.
  Media candidates come from the same catalog the tab's picker uses
  (`src/editor/resourceOptions.ts`). See `editor-ai-tools.md` (2026-09-14).
- Scoped editor presentation lives in `src/styles/database/system-studio.css`;
  runtime stage presentation still belongs to the existing runtime CSS closure.

Tests: `databaseCinematics.test.ts`, `cinematicMediaImport.test.ts`,
`databaseCinematicResources.test.ts`, and
`test/e2e/database-cinematics.spec.ts`. Real editor QA uses a fresh unique port,
`?blankProject=1&aiBridge=0`, and local-only fixtures. Serialization/reload is
tested through the real project codec and restored UI, not described as a
remote LegacyDb save. The blank-project `session-not-persisted` warning remains
an explicit fixture condition; other browser errors and remote write attempts
are failures. Optional disk mirroring can be disabled for QA with
`VITE_EDIT_ACTIVITY_DISK_MIRROR=0`, without disabling in-memory edit annotations.

## Cinematic media preparation boundary (2026-09-06)

`prepareCinematicUpload(file, kind, signal)` in `src/editor/cinematicMediaImport.ts`
prepares an `UploadedAsset` without accessing or mutating the current project.
Input image/video/audio maps to picture/movie/sound. Image limits and formats
come from the existing image decision helper; audio/movie rules come from
`mediaImportRuleFor`. GIF/WebP payloads are preserved, not canvas-flattened.
Native readers and decoders are abortable and have one bounded preparation
deadline. Audio/video must expose decodable first data; video also needs valid
dimensions but may report an as-yet-unknown positive duration. Preparation
never starts playback.

The authoring action owns cancellation, stale-project/scene/request checks after
await, and one labelled history transaction adding asset, resource profile and
scene reference. Do not call `importMediaResource` for this atomic workflow.
The shared picker adds `movie` beside existing `image`/`sound`: movie profiles
and uploads are deduplicated, and movie visuals are static labels, not images
or another video player. Shared cinematic preview remains the playback owner.

## 시스템 설정 작업대 · 그래픽 칩 (2026-09-05~06)

- `databaseSystemView.ts` 의 섹션 네비게이션·시작 설정·전투 규칙·시간·상성표·타이틀 워크벤치는 2026-10-17(구획 목록·폼 격자 통일) / 2026-10-21(해상도 점검) / 2026-11-24(소리 구획) 절이 최신 계약이다.
- 기본 그래픽 칩 속성 교정(29건)은 번들 타일/소품 메타데이터에 반영 완료됐다.

## 아이템·장비·몬스터·적 그룹 저작 계약 (2026-09-05)

- **장비 슬롯·통합 카탈로그:** 커스텀 장비 슬롯은 `system.equipmentSlots` 와 `EquipmentRecord.slot` 을 공유한다. 아이템·장비 카탈로그는 통합 목록·필터·가상 스크롤(상단 2026-10-04 절)을 쓰며 장비 행은 장비 탭이 소유한다.
- **전투 몬스터·포획 종족 작업실:** 전투 몬스터(`enemies`)와 수집 종족(`monsterSpecies`)은 `speciesId` 로 연결하되 스탯을 이중 저장하지 않는다. 종족 검색·관련 레코드(적·적 그룹·필드 스폰·드롭) 링크는 `switchDatabaseActiveTab`(G006)으로 모달 내 이동한다.
- **몬스터·적 그룹 입력 신뢰성:** 행동 패턴·수치 캡션·중첩 다이얼로그 포커스 복귀·진형 좌표(`classicEnemyFormation`)·전투 이벤트 조건 보존(`setFreshCondition`)은 실제 store/normalize 경계와 일치시킨다.

## 액터 데이터 테이블 슬라이스 (2026-08-25)

- `databaseActorStudio.ts` 가 액터 성장 곡선·장비·스킬·초상화 워크벤치를 소유한다. (2026-08-24 초기 크롬·레일 계약은 2026-11-28 단일 통합 레일로 대체됨.)

## 프로젝트 위키 출처와 수동 편집 (2026-09-07)

설정집의 위키 문서는 `world-wiki-provenance`에 선언/지식/진행 기록과
명시/추론/실제 적용 근거를 표시한다. 출처 원문은 접힌 `world-wiki-sources`에서
읽으며 HTML로 실행하지 않는다. 대체된 문서는 이력을 남기고 현재 지침에서 제외한다.
수동 편집은 출처를 추가하며 제목/요약/본문 변경 시 낡은 자동 combatMode를 해제한다.
실제 적용 기록의 수동 수정은 원본 증거를 바꾸지 않고 별도 지식 메모를 만든다.
대체 이력에 연결된 문서는 삭제를 거부해 이전 지침이 되살아나지 않게 한다.
열린 초안은 문서 지문으로 경합을 검사하며 충돌 시 사용자 입력을 보존한다.
테스트: `projectWikiCodex.test.ts`, `projectWikiManualEdit.test.ts`.
전체 AI 연결과 지속성은 [프로젝트 위키](project-wiki.md)를 따른다.

## 세계관 그룹 — 세계 개요 · 설정집 (2026-09-05~18, 최신 UI는 2026-10-16 절)

- `세계관` 그룹은 `worldCanon`(세계 개요)과 `worldCodex`(설정집, `renderWorldPanel({ embedded: true })`) 두 탭으로 구성된다.
- 입력 보존·저장 계약: 설정집 미적용 초안은 DB 모달 닫기/Escape 시 폐기 확인을 거치며, `openWorldPanel()` 은 별도 모달 대신 `openDatabaseModal("worldCanon")` 으로 이동한다. 최신 노션식 통합·AI 공개 범위 계약은 아래 「세계관 노션식 통합 1단계 (2026-10-16)」 참조.

## 생성 규칙 · 생활 시스템 데이터 불변식

- **생성 규칙:** `databaseWorldGenView.ts` 탭은 삭제됐으며 `project.system.worldGen` 은 저장·로드 호환 필드로만 보존된다.
- **생활 데이터 불변식 (`LIFE_SIM_ENABLED = false`):** UI 탭은 닫혀 있지만(아래 절 참조), `database.crops`·`database.farmAnimalSpecies`·`database.farmBuildingTypes`·`database.homeDecorationTypes`·`system.dailyWeather`·`system.farmAnimalBuildings`·`session.farmAnimals`·`project.characters` 및 낚시·채집·박물관 데이터와 참조 삭제 가드(`src/project/io/references.ts`, `src/project/mapDeletion.ts`)는 그대로 살아 있다.
  - 주민 생일 상한은 `daysPerSeasonOf(timeSystem)`; 자동 선물/대화 화자는 연결된 `characters[characterId].displayName` 우선(명시 `speaker` 유지).
  - 계절당 날씨 규칙 최대 128개, 생활 기술 최대 레벨 10(레벨업 보상 2..maxLevel), 생략 날씨 예보는 1일/강도 0.5.
  - 축사 연결(`databaseFarmAnimalsView.ts`): `buildingId`(레거시)와 `housingPlacementId`(배치)는 상호 배타적이며, 동물 수용량(`animalCapacity`)과 일반 건물 `capacity`는 분리된다.

## 제작법·강화·판매가는 아이템의 하위 보기 (2026-11-24, qa1124 항목 12 L1·L4)

- 제작법(`system.craftRecipes`)과 도구 강화(`system.itemUpgrades`) 저작 화면은 생활이 아니라 **아이템·장비 → 「제작법·강화」** 하위 보기(`itemCrafting`, `db-subview-item-crafting`, `PARTY_SUBVIEW_PARENT.itemCrafting = "items"`)에 있다. 데이터 위치·스키마는 그대로라 폴른 스타 공방 제작법(`flagship/fallen/worldPass/workshop.ts`), 가방 「조합」, 이벤트 명령 「제작」이 같은 값을 쓴다. 레일에는 칸이 없고 탭 검색 「제작」「레시피」「강화」「공방」과 시스템 개요의 「제작법·강화 편집 (아이템)」 버튼(`data-database-subview`)으로도 간다.
- 같은 작업대를 `renderLifeCraftingTab(host, rerender, scope)` 가 두 자리에서 쓴다: `item` = 제작법·도구 강화·판매 가격 3구획, `life` = 생활 기술·도구 행동·에너지·출하·지역 해금·꾸러미·가공 설비 7구획, `all`(기본) = 열 구획 전부. 구획별 선택·검색 상태는 scope 마다 따로다. 생활 탭 count 는 이 셋을 더하지 않고 `itemCrafting` count 가 셋을 센다.
- 판매 가격(`system.sellPrices`, 2026-11-24 L4)도 아이템 쪽으로 옮겼다. 생활 그룹이 닫힌 동안(L2) JRPG 상점·폴른 스타가 쓰는 판매가를 고칠 곳이 없어졌기 때문이다. 하위 보기 이름은 「제작·강화·판매가」, 탭 검색 「판매가」「판매 가격」으로도 간다. 조수 도구 `set_sell_prices` 는 L3 에서도 닫지 않았다(생활 컬렉션 쓰기 거절은 `database.*` 생활 컬렉션만 본다).

## 생활 그룹 닫힘 — `LIFE_SIM_ENABLED` (2026-11-24, qa1124 항목 12 L2)

- 깃발 하나: `electron/shared/lifeSim.ts` 의 `LIFE_SIM_ENABLED = false`(선례 `teamCollab.ts` 의 `TEAM_COLLAB_ENABLED`). false 이면 자료집 「생활」 그룹 띠 버튼(`db-group-strip-life`)은 남지만 본문은 안내 한 장(`db-life-closed-notice`)뿐이고 편집 컨트롤은 0개다: 「생활(농사·낚시·동물)은 다음 버전에서 열려요 — 이 프로젝트의 생활 데이터는 지워지지 않고 게임에서는 그대로 동작합니다」. 닫는 지점은 `database.ts` 의 `lifeTabClosed(tab)` 하나다 — 레일 행·「빈 탭」 줄·최근 탭·탭 검색(「작물」「낚시」는 0건)에서 생활 탭을 빼고, 딥링크·저장된 활성 탭·조수 점프로 어느 생활 탭에 닿아도 `renderActiveTabUnguarded` 가 `renderLifeClosedNotice`(`databaseLifeClosedView.ts`)를 그린다. 머리 크럼은 그룹 이름만 쓴다. `TAB_GROUPS`·탭 id·렌더러 코드는 그대로다(되살릴 때 깃발만 true).
- 시스템 개요의 「생활 기술·제작에서 편집」 버튼은 깃발이 꺼지면 빠지고(「제작법·강화 편집 (아이템)」만 남는다), 새 프로젝트 쪽은 `UNBUILDABLE_CONCEPT_PRESETS` 에 `farm-life` 가 더해져 컨셉 피드·AI 초안이 농장 컨셉을 내지 않고, 첫 실행 프롬프트의 「농장」 낱말 추천(`pickFirstRunPreset`)은 기본 JRPG 로 떨어진다. `NEW_PROJECT_CHOICES` 의 `farm-life` 항목·장르 팩·인터뷰 질문은 기존 프로젝트·도구 계약이라 그대로 두었다(시작 화면 포스터·「새 프로젝트」 다이얼로그에는 원래 올라오지 않는다).
- 데이터·런타임은 건드리지 않는다: `database.crops` 등 생활 필드는 저장·재로드에서 바이트 그대로이고 플레이도 그대로다. 시험은 켠 상태를 `vi.mock("../electron/shared/lifeSim", …)` 로 대체한다(`teamCollab` 선례). 생활 탭 e2e 는 `LIFE_SIM_ENABLED` 로 묶어 건너뛴다.

### 생활 기술·제작·판매가 데이터 경계

- `databaseLifeCraftingView.ts` 가 `item` 스코프(제작법·도구 강화·판매 가격, 아이템 하위 보기 노출)와 `life` 스코프(생활 기술·도구 행동·에너지·출하·지역 해금·꾸러미·가공 설비)를 공유한다. 도구 capability 축은 `1..9`(총 81칸 이하)로 clamp.
- 상점은 `resolveShopSellUnitPrice(project, itemId, buyPrice)`, 출하 정산은 `resolveSellPrice` 를 사용한다. `shipping.enabled=false` 등 optional 설정 해제는 하위 필드를 조용히 삭제하지 않고 보존한다.
- `databaseCommandReferences.ts` 는 `changeLifeSkillExp`·`craftRecipe`·`applyItemUpgrade` 를 맵/공통/트룹 중첩 분기까지 스캔해 참조 중인 레코드의 삭제와 ID 변경을 차단한다. `sellPrices.itemId` 및 각 ID 컬렉션은 중복을 허용하지 않는다.

## Database Editor

Database tabs, record views, battle database records, utility records, references, common-event command editing, and record mutation.

### 리소스·아이템·전투 이펙트 기본 계약

- **얼굴 낱장 모델 (2026-08-27):** 얼굴 한 칸 = 파일 한 장 모델을 피커·리소스 관리자·이벤트 미리보기·런타임 모두 공유한다. `defaultResourceProfiles()` 는 `AUTHORABLE_FACESET_FACE_ASSETS` 80장을 48×48 `kind: "faceset"` 으로 등록하고 레거시 4×4 시트 프로필은 `ensureBundledResourceProfiles()` 가 걷어낸다. 시트 업로드(192×192 / 96×96)는 `planFacesetSheetSplit` → `sliceFacesetSheetDataUrls` 가 자동 분할하며, 저장된 구 업로드 시트는 `migrateV3toV4` + 로드 직후 `repairUploadedFacesetSheets`(`hasPendingFacesetSheetRepair` 사전 점검)로 마무리한다.
- **공용 표정 16종 · 생성 얼굴 숨김 (2026-09-12~15):** `shared-blue-traveler-expressions-00..15` 는 `src/assets/faceExpressionSets.ts` / `resourceExpressionSection.ts` 로 「얼굴 그래픽 → 표정 관리」에 4×4 묶음으로 노출된다. `generated-actor-hero-01/02-face-NN` 32장은 `GENERATED_FACESET_FACE_IDS` 로 저작 목록에서 숨기되 기존 저장본 호환을 위해 해석·검증 등록은 유지한다.
- **리소스 관리자 프로필 중복 접기 (2026-09-12):** `resourceManagerUtils.dedupeListedProfiles` 가 표시 단계에서 업로드 자산과 겹치는 프로필 및 정본 ID 별칭(`canonicalResourceProfileId`)을 하나로 접는다(데이터 행은 호환상 유지).
- **기본 아이템·장비 계약 (2026-08-29~09-05):** `EquipmentRecord.accuracy`(0~100% 보정)·`criticalRate`(+0~100%p)·첫 `attackElementIds`·`stateInflictIds`·`elementalDefenseIds`(50% 감소)·`stateDefenseIds`·`twoHanded`·`effectFlags.doubleAttack/attackAll` 이 실제 전투 축이다. 착용 장비는 `database.equipment` 에만 두고 `database.items` 에 장비 모양 행을 남기지 않는다(`weapon|shield|body|head|accessory` 타입 선택 시 장비 탭 점프 안내). 로드 정규화(`ensureDefaultDatabaseIconResources`)는 기존 행의 아이콘 연결만 보정하고 삭제된 기본 레코드를 재주입하지 않는다.
- **기능 확장 아이템·스위치 참조 (2026-08-29~09):** `defaultFeatureItemRecords.ts` 가 상태 추가·아군 전체·`careProfile`·영구 성장 씨앗·`switchId`·속성 스킬·유한 충전(`transitionItemState`)을 연결한다. `ensureItemSwitchDefs`(`src/project/itemSwitchDefs.ts`)가 아이템 스위치 정의를 보장하며 `deleteSwitch` 가드가 아이템·스킬 참조를 막는다.
- **아이템 인스펙터·필터 칩·지원 공시:** `databaseItemRecordView.ts` 는 요약 → 정의 → 효과(종류별 패널·상태 변화·전투 연출 `animationId`·연결 스킬) → 제한(사용 가능·포획·몬스터 돌봄 `careProfile`) 순서를 유지한다. 종류당 `scope` 컨트롤은 하나만 마운트한다. 필터 칩(`ITEM_CHIP_CLUSTERS`)은 미필터 원본 기준 개수를 세며 0건 칩도 레이아웃 점프 방지를 위해 유지한다. `src/editor/databaseFieldSupport.ts` 가 아이템/장비 필드별 런타임 지원 공시의 단일 권위자다.
- **Characters ≠ Actors:** `project.characters`(`db-tab-characters`, `databaseCharacterView.ts`)는 파티 액터(`database.actors`)와 별개인 소셜 식별자 패키지다. 목록 썸네일은 호스트 맵 이벤트의 캐릭셋 크롭(`characterListThumbnail.ts`)만 쓴다.
- **절차적 전투 이펙트 시트 34종:** `src/assets/generatedEffectSheets.json` / `generatedEffectSheets.ts` 가 단일 카탈로그이고 `scripts/gen-effect-sheets.mjs`(`npm run generate:effect-sheets`)가 96×96 8/10/12프레임 PNG(`public/assets/generated/effects/effect-<slug>.png`)를 생성한다(75ms 프레임 간격, `--check`로 드리프트 검증). 신규 프로젝트는 `generatedBattleEffectBindings.ts` 로 연결하고, 기존 프로젝트는 전투 애니메이션 탭의 `이펙트 34종 적용`(`installGeneratedBattleEffectPack()`)으로 명시 업그레이드한다.
- **공용 DB 모달·자원 피커·공통 이벤트:** `databaseModal.ts` 는 `editorModalDirtyState.ts`(Escape/백드롭 3방향 가드; 닫기/X는 이미 적용된 store 편집 유지)와 `renderActiveTab` 재진입 가드를 소유한다. 모달 내부 탭 이동(G006)은 반드시 `switchDatabaseActiveTab` 을 쓰며 `openDatabaseModal` 재호출 금지. AI 채팅 도크는 DB 모달이 열린 동안에도 유지한다. 자원 피커는 `databaseResourcePickerDialog.ts`, 공통 이벤트·트룹 전투 이벤트 명령 편집은 `databaseCommandListAdapter.ts` 를 공유한다.

### 시스템·폰트·해상도·타이틀·속성 계약

- **System 탭 (`databaseSystemView.ts`):** `startActorIds`(최대 4인, 단일 슬롯 편집 시 다인 파티 붕괴 금지), 타이틀/시스템/전투 리소스, `battleFlow`(`턴 전투`/`게이지 전투`), `activeSlots`, `monsterCollection`, `giftSystem`, `rewardPolicy`, `timeSystem`(`onDayEnd` 공통 이벤트 삭제 가드 포함), `typeChart`(빈 목록 시 `window.confirm` 후 삭제)를 편집한다. 섹션 전환은 DOM 가시성만 토글하며 `store.update` 를 호출하지 않고, 숨겨지거나 모달이 닫히면 미리듣기 BGM/SE를 정지한다.
- **프로젝트 폰트 (System → 폰트, 2026-08-27):** `system.fonts?: { ui?, pixel?, mono? }` 은 `src/project/fontRegistry.ts` 레지스트리만 허용하며 기본값과 같으면 저장 생략한다. `normalizeSystemRecords` 화이트리스트 동기화 필수. `applyProjectFontTheme`(`src/app/fontTheme.ts`)가 `--font-ui`/`--font-pixel`/`--font-mono` 를 적용하고 웹 내보내기도 `syncProjectFontTheme` 를 호출한다. Phaser 캔버스 텍스트(`editSceneEventMarkers.ts`, `playSceneActionCombat.ts`)는 `projectFontStack` 으로 라이브 설정을 읽는다.
- **플레이 해상도 (System → 화면):** `system.playResolution`(320–1920 × 240–1080, 새 프로젝트 기본 480×270), 보기 범위 프리셋(`db-field-system-view-preset`), 화면 맞춤(`system.playSurfaceScale`)을 편집하며 `createPlaySurface`·Phaser·대사 페이지네이션·조명 마스크가 같은 값을 읽는다.
- **타이틀 / 시작화면 워크벤치 (`db-title-workbench`):** 「게임 시작화면」은 좌측 폼(표시/오디오/메뉴) + 우측 고정 라이브 미리보기 구조다. 표시(제목·`text|graphic|both` 로고·배경 `titleScreen.backgroundResourceId`·좌표·`showInputHint`), 오디오(BGM·커서/결정/취소 SE), 메뉴(라벨·표시 여부, 새 게임은 항상 표시)를 편집한다. `set_title_screen` 도구와 `normalizeTitleScreenSettings` 가 스키마를 공유한다.
- **속성·상성·전투 명령·애니메이션:**
  - 속성 탭 「최대 개수」는 `resizeElementRecords`(1~99)로 크기를 바꾸며, `databaseElementsClassic.ts` 와 `repairProjectReferences`(`pruneDanglingElementRates`)가 잘린 속성의 잔여 `elementRates` 키를 정리한다. `DatabaseElementRecord.kind`(`physical|magical`)는 Gen1 모델에서 방어력/정신력을 선택한다(`runtime.ts`·`battleDamage.ts`·`battlePredict.ts` 동기화 유지). `rateLabels` 는 호환용 예약 필드.
  - **속성 배율 중첩:** 단일 `SkillRecord.elementId` 는 (1) RM2k3 등급(`elementRates` A–E), (2) 포켓몬 상성표(`system.typeChart` × STAB 1.5), (3) 장비 `elementalDefenseIds`(×0.5)가 곱연산으로 중첩된다. `battlePredict.ts` 의 `predictSkillDamage` 는 반드시 `battlerTypes`(speciesId 우선)를 사용해 런타임과 일치시킨다.
  - 직업 전투 명령은 인라인 워크벤치(`battleCommandsForActor`/`finalizeClassBattleCommands`, 최대 6행 + 고정 교체, `commonEvent` 지원), 배우별 명령은 `ActorRecord.battleCommandIds`(`actor-panel-actor-battle-commands`)에서 편집한다.
  - 적 행동 대화상자는 기본 행동 vs 스킬 모드(`applyEnemyActionBehaviourMode`)를 지원하며, 애니메이션 스테이지 「셀 일괄...」/「보간」은 `batchApplyCells`/`interpolateCells` 로 선택 프레임 셀을 기록한다.
  - 스킬 대상(`self|ally|allAllies|enemy|allEnemies`), `maxPp`(1..99), `gen1CriticalRate`, `elementId` 는 효과 종류와 독립적으로 저작한다.
- **타일셋 통행 붓·카운터 스위치 (2026-09-01, 2026-10-22):** 타일 규칙 면은 통과/막힘/위 ★ 붓 클릭·드래그로 칠하며, 방향별 통행 아래 「카운터 (너머로 말 걸기)」 스위치(`tileset-counter-toggle`, `src/project/counterTiles.ts`)로 `counterTiles` 를 저작한다. 칩셋 그래픽 피커는 `tileset-rm2k3-graphic-browse`(`test/databaseTilesetGraphicPicker.test.ts`).

### 몬스터·종족·장비·스위치·용어 계약

- **Enemy vs Species 역할 분리 (G006):** 적(`database.enemies`, 몬스터 탭)은 전투 스탯·행동 패턴·보상·선택적 `speciesId` 를 소유하고, 종족(`database.monsterSpecies[]`, 종족 탭)은 수집 정체성(`baseStats`·타입 최대 2개·`captureRate` 0~1·`skillsByLevel`·`evolutions`·그래픽)을 소유한다. 스탯 이중 쓰기 금지(그래픽 복사만 명시적 `db-enemy-species-copy-graphic` 허용).
- **종족 타입 멤버십:** `system.typeChart.types` 가 있으면 종족 탭은 체크박스 칩(최대 2개)으로 표시하고, 상성표에 없는 저장 타입은 삭제하지 않고 경고(`db-monster-species-type-warn`, 「현재 상성표에 없는 타입: …」)로 표시한다. 상성표가 비어 있으면 자유 입력(`db-monster-species-types-free`)을 유지한다.
- **몬스터·적 그룹 강화 계약:**
  - 전투 진형 좌표 단일 권위자는 `classicEnemyFormation(index)`(`src/battle/battleBattlers.ts`); 미리보기는 320×240 좌표와 `x=150` 안내선을 그린다.
  - 전투 이벤트 조건 편집은 첫 조건만 교체(`setFreshCondition`)해 나머지 AND 조건을 보존한다. 공격 패턴 행 버튼 라벨은 레코드 툴바와 충돌하지 않도록 「행 복사」/「행 제거」를 쓴다.
  - 진화 순환/자기 진화는 하드 에러(`validateMonsterSpeciesRecords`); 경험치 곡선 편집기(`renderExperienceCurvePanel`)는 직업과 종족이 공유한다.
  - 기본 DB 몬스터 로스터는 손저작 6종 + `generatedEnemyRecords()` 100종 = **106종**, `monsterSpecies` 5종이다(등차 더미 115종 제거 완료). 검수 아트 매핑은 `public/assets/generated/monsters/corrected/` 와 `generatedAssetResourceResolver.ts` 가 관리한다.
  - 몬스터 쓰기 도구(`define_monster_species`, `upsert_enemy`, `make_action_enemy`)는 `ensureMonsterGraphic` 을 공유해 미해결/누락 그래픽을 `monster-graphic-required` 로 원자 거절한다(`transparent:true` 제외).
- **장비 효과 요약 칩 (`databaseEquipmentRecordView.ts`):** `equipmentEffectSummaryChips(record)` 가 `db-equipment-summary-chips` 행에 효과 플래그(선제/2회 공격/전체 공격/…), 배지(양손 장비, 저주), 개수(공격 속성 N / 속성 방어 N / 상태 부여 N / 상태 방어 N)를 표시하며 비어 있으면 「효과 없음」을 보여 준다. 장비 효과 필드 추가 시 정규화·도구·검증·전투 집계·메뉴 표시·요약 칩을 함께 갱신한다.
- **이벤트 명령 런타임 배지·스위치/변수·용어·삭제 가드:**
  - 명령 지원 배지는 `src/project/eventCommands/runtimeSupport.ts` + `commandRuntimeBadge.ts`(`runtime-full | runtime-partial | editor-only`).
  - 유틸리티 밖 스위치/변수 픽커는 스토리 플래그 ID(예: `0003: 시장과 만남 · met-mayor`)를 포함하며, 유틸리티 탭에서는 읽기 전용 「스토리 플래그 (읽기 전용)」 섹션으로 분리한다. 스위치/변수는 상한이 없으며 새 프로젝트는 20행 블록만 시드하고 `+ 추가`로 온디맨드 확장한다.
  - 용어 탭은 `Project.meta.terms` 를 편집하며 빈 입력은 오버라이드를 제거해 `defaultTerms()` 로 폴백한다.
  - `databaseCommandReferences.ts` / `databaseReferences.ts` 가 공통 이벤트·트룹 전투 페이지를 포함한 삭제 차단을 소유한다.

## 맵 그룹 — 개념 우선 탐색 · 오브젝트 브라우저 (2026-09-05~13)

- 맵 그룹은 타일·오브젝트·장소·지역·세계 및 개념 꾸러미·타일셋을 공유 셸로 연결하며 `commonEvents` 는 시스템 그룹이 소유한다. 오브젝트 브라우저·공간 배치 작업대·복구 계약 정본은 [spatial-catalog-ui.md](spatial-catalog-ui.md)다.

## 맵 그룹 — 공간 저작 셸 · 타일 작업대 요약 (2026-09-12~13)

- 타일·오브젝트·장소·지역·세계 탭은 `spatialShell.ts` / `spatialStage.ts` / `spatialGallery.ts` 공유 셸을 사용한다. 기본 설계 읽기 전용 규칙, `humanizeSpatialError`, `installSpatialEscapeLayer`, 썸네일/1024px 필름스트립 계약은 [spatial-catalog-ui.md](spatial-catalog-ui.md)와 [spatial-geography-ui.md](spatial-geography-ui.md)를 정본으로 한다.
- **타일 작업대(`spatial-shell-tiles`):** `spatial-collections.css` 스코프 규칙으로 `.spatial-body` 의 행·열을 복원하고, `.oprn-tileset-main` 은 grid 를 유지하며 비페인트 모드에서도 시트를 왼쪽 넓은 열(`minmax(0,1fr) minmax(260px,340px)`, `min-height: 0`, 줌 1x 포함)에 배치한다.

## 오토타일 설정 — 9칸/11칸/커스텀 카드 (2026-09-01)

옛 `tilesetAutotile` 경로와 내부 자동 연결 탭은 같은 면이다. 예전의 멤버 번호 나열·16칸
비트마스크·「템플릿에서 만들기」숫자 위저드는 기본 표면이 아니다.

- **형식 카드:** 워크벤치 맨 위 전폭. 9칸(3×3) · 11칸(3×4, 외딴 점·오목 코너) · 커스텀.
  카드를 고른 뒤 칩셋에서 블록 **왼쪽 위**를 누르면 그룹이 생긴다(`addAutotileGroupFromTemplate`).
- **격자:** 오른쪽 사이드바는 오토타일 전용이다(선택 타일 인스펙터 없음). 선택된 그룹의
  역할 격자가 **먼저** 보이고, 그룹 칩 목록은 그 아래 짧은 스크롤 띠다. 「기본 그룹 불러오기」는
  그 띠 오른쪽에 있다. 칸을 누른 뒤 시트를 누르면 그 역할만 바뀐다. 내장 그룹은 보기만
  되고 칸 클릭 또는 「이 그룹 편집」으로 복사한다.
- **시트 클릭:** `editMode === "autotile"` 에서 `applyAutotileSheetPick`. 9칸/11칸이 선택된 뒤에는
  블록 왼쪽 위로 그룹을 만들고, 아니면 **이미 있는 그룹 멤버를 누르면 그 그룹을 고른다**.
  호버 시 블록 칸에 `.autotile-hover`. 멤버 칸은 `.autotile-member`.
- **통행:** 오토타일 격자 아래 「이 블록 통행」으로 멤버 칸 전부를 통과/막힘/위 ★로 칠한다.
  지금 블록의 다수 통행이 버튼에 `.active` 로 보인다.
- 비트마스크·연결 타일 숫자는 `<details>` 「고급」 안에만 남긴다. 6칸·물 애니메이션은
  처음부터 보이며 「다른 형식 접기」로 숨긴다. 순수 계산은 `tilesetAutotileLayout.ts` /
  `tilesetAutotileTemplates.ts`. 

## 공간 종류와 구조물은 다른 면이다 (2026-09-01)

`공간 종류`(`tilesetSpaces`, `src/editor/panels/tilesetSpacesTab.ts`) 는 장소 문법이고,
`구조물` 은 찍을 타일 덩어리다. 예전에는 공간 종류 탭이 `setStructureKitFolderView("spaces")`
로 구조물 앨범을 열어 실내 오브젝트 표·[+ 새 구조물]·방 카드가 한 화면에 섞였다.

| | 공간 종류 | 구조물 |
|---|---|---|
| 무엇인가 | 침실·주방·광장처럼 **장소의 문법** | 집·우물·침대처럼 **찍는 모양** |
| 데이터 | `tileset.interiorRoomKinds` | `tileset.structureKits` + 내장 킷 + 실내 가구 |
| 화면 | 카드 + 이름·필수 역할·분위기·복도 | 앨범·원본 칩·래스터 표·편집기 |
| 하지 않는 일 | 타일을 찍거나 킷을 복제 | 방 문법을 정의 |

실내 칩셋만 기본 7종을 시드한다. 마을 칩셋에 침실을 기본으로 얹지 않는다.
공간 카드의 역할 썸네일은 그 역할을 채우는 가구의 **미리보기**일 뿐이고, 가구를
고치는 자리는 구조물 탭이다. 계약: `test/tilesetSpacesTab.test.ts`, `test/structureKitDbTab.test.ts` 의
「구조물 탭은 공간 종류를 그리지 않는다」.

## 맵 → 개념 꾸러미 (`scratchConcepts`)

- 진입: `src/editor/panels/scratchConceptTab.ts`, 초안 데이터: `src/project/defaults/conceptFacilityTemplates.ts` (실내 칩셋 전용 시설 초안 19종·51장소, `tileset.scratchConceptBundles`; `undefined`는 시드 전, `[]`는 사용자 삭제 상태 — 자동 재시드 금지).
- `get_concept_facility` / `place_concept` 의 출발점이며, 모델은 요청에 맞춘 `plan` 으로 방 수·크기·내용물을 조정한다(`required` 누락 시 경고). 물건 그림은 같은 타일셋 가구 킷/`INTERIOR_OBJECT_CATALOG` ID 를 참조하며, 바로 칠하기(`ensureThingKitForEdit`)는 카탈로그/시드 사본을 만들어 `openStructureKitEditor` 로 연다.
- 칩은 내장 8종(`pass/block/event/transfer/loot/sleep/floor/wall`) + 자유 칩(`CONCEPT_FREE_CHIP_PATTERN` / `validateConceptChipId`, 32자 이하). 장소 도면 필드는 `role`(`entrance/walkway/room`), `size`(`s/m/l`), `count`(1..4), `floor`, `level`(1..3), `zone`(`north/south`), 시설은 `wall`·`layout`(`row/double-row`)를 지원한다.

## '구조물' 탭 — 두 출처 앨범 + 방 종류 문법 (2026-08-28)

`src/editor/panels/structureKitDbTab.ts` + 데이터 계층 `src/editor/panels/structureKitDbSources.ts`.

- **목록 규약은 등록 킷**: `tileset.structureKits`. 집 외장은 `author_house` 정본이 담당하므로 내장 파라메트릭 집 선반은 없다.
- **파라메트릭 집 킷(`kind:"house"`)은 완전히 제거됐다 (2026-09-13):** `StructureKitDef` 런타임 유니온은 `SectionStructureKitDef` 하나뿐이고 `HouseStructureKitDef` 타입·`builtinHouseStructureKits.ts`·`houseKitTools.ts`(빈 배열 스텁)는 삭제됐다. 옛 저장 데이터에 `kind:"house"` 레코드가 남아 있으면 **비활성(inert) 레거시**다 — `legacyImportValidation` 은 기록으로서 받아들이되, `legacyImport` 는 활성 카탈로그에 싣지 않고 `snapshotRaster`·인스턴스화는 `SpatialOperationError` 로 거부한다. 빌트인 지오메트리 폴백도 없다. `houseKit.ts` 의 `HOUSE_KITS`(재료 킷)는 다른 개념 — `author_house` 의 살아있는 실행 어휘다. Tests: 「inert legacy 포함」·`test/spatialInstances.test.ts`·`test/spatialAssetResolver.test.ts`.
- **타일셋 레일이 앨범 축, 원본 칩이 그 안의 필터**: `structure-kit-source-all` / `-interior` / `-user` (라벨 전체 · 실내 오브젝트 · 내가 저장한 구조물). 각 칩의 숫자는 그 원본이 지금 나열하는 행 수와 같다.
- **실내 오브젝트는 타일셋 데이터**: `interiorObjectsForTileset` 은 그 타일셋의 실내 가구 킷(`ai.snap` / `ai.interiorRole` / `learnedFrom: interior-catalog`)을 돌려준다. 실내 칩셋은 코드 카탈로그를 시드·폴백한다. **방·공간 종류는 이 탭이 아니다** — `tileset.interiorRoomKinds` 는 형제 탭 `tilesetSpaces` 가 저작한다. "한 타일셋의 구조물은 다른 타일셋에 섞이지 않는다"는 기존 IA 규약을 그대로 지킨다.
- **행은 실제 래스터**: 오브젝트 행 `structure-kit-object-<id>` 은 `INTERIOR_OBJECT_CATALOG` 의 셀을 `renderTileCellsToCanvas` 로 그린다(받침 타일 `VR.FLOOR`). 킷 행 `structure-kit-db-<kitId>` 은 기존대로 `assembledKitCells`.
- **가상 항목은 실내 카탈로그 오브젝트뿐이다**: 실내 카탈로그 오브젝트는 프로젝트 데이터가 아니라 코드다 — 이름 변경·삭제를 노출하지 않고 인스펙터가 그 이유를 적는다. 등록 킷의 액션은 이름 변경, 부위 삭제, 문에서 입구 추정, 팔레트에서 쓰기, 복제, 편집, 낱개 내보내기, 삭제다.
- **빈 상태 카피는 불변**: 앨범에 아무것도 없을 때 `structure-kit-db-empty` + `이 타일셋에는 아직 구조물이 없습니다.`. 원본·검색·테마 필터 때문에 행만 없는 경우는 `structure-kit-source-empty` 로 구분해 안내한다.
- 커버리지: `test/structureKitDbTab.test.ts` (앨범 기본 선택, 내장 킷 노출, 레일 카운트, 빈 카피, rows 없는 malformed 킷 무크래시, 내장 킷 삭제 버튼 부재, 세 원본 칩 카운트 일치, 오브젝트 인스펙터, 공간 종류 카드 부재). 스타일은 `src/styles/map/harness-suggestion.css`.

## '구조물' 편집기와 파일 입출력 (2026-08-29)

읽기 전용 진열대였던 탭이 **직접 만들고 고치고 파일로 주고받는 어휘집**이 됐다.
설계는 `docs/superpowers/specs/2026-08-28-db-structures-editor-design.md`.

- **편집 잠금은 계보가 아니라 소유로 판정한다.** 예전에는 `learnedFrom` 을 보고 잠갔는데, 그러면 사람이 만든 킷도 계보 값에 따라 잠긴다. 이제 앨범 엔트리의 `source` 가 `"user"` 인지(= `tileset.structureKits` 에 실제로 들어 있는 프로젝트 데이터인지)로 판정한다. 내장 파라메트릭 킷과 실내 카탈로그 오브젝트는 코드라서 잠긴 채로 남는다. 같은 이유로 `toast()` 만 부르고 아무것도 저장하지 않던 가짜 `[지금 저장]` 버튼은 사라졌다 — 저장은 `store.update()` 즉시 반영이고 취소는 DB 모달의 세션 롤백이 담당한다.
- **아무 원본이든 편집은 `section` 으로 굽는다(bake).** 실내 카탈로그 오브젝트 등을 래스터 `rows` 로 전개한 뒤 편집한다(`structureKitRasterModel.ts`). 즉 복제는 사진을 찍는 행위다 — 원본 코드가 나중에 바뀌어도 구운 사본은 그대로다. 계보는 `learnedFrom: "db-authored"` 로 남는다. (예전에는 house 파라미터도 여기서 구웠으나, `kind:"house"` 는 제거돼 굽기 대상이 아니다.)
- **편집기는 DB 모달 위에 뜨는 전용 다이얼로그**(`structureKitEditorDialog.ts`, testid `structure-kit-editor`)다. 인스펙터 열이 352px 고정이라 9×8 킷이 들어가지 않는다는 치수 실측 때문이며, 인스펙터(`structureKitInspector.ts`)는 요약과 액션만 담당하도록 물러났다.
- 진입점: 도구줄 `structure-kit-new` → 빈 킷으로 직행. 표 행 더블클릭과 인스펙터의 복제·편집 버튼도 같은 편집기를 연다. 편집기 안은 `structure-kit-editor-canvas`, 타일 팔레트 `structure-kit-editor-tile-<tileId>`, 부위 도구 `structure-kit-editor-tool-part`, 부위 목록 `structure-kit-editor-parts`.
- **칸 계산 함수는 `rect`·`scale` 을 인자로 받는다.** 유닛 테스트 환경이 `environment: "node"` + `FakeElement` 라 `getBoundingClientRect()` 가 전부 0 이고 `getContext()` 는 `null` 이다. 내부에서 `event.clientX - rect.left` 를 읽으면 테스트가 항상 (0,0) 을 보게 되므로 순수 함수 경계를 이렇게 그었다 — 클릭 좌표 → 칸 매핑의 실제 증명은 e2e 몫이다.
- **크기 조절은 부위 손실을 숨기지 않는다.** `resizeKit` 은 새 크기 밖으로 나가는 부위를 보고서로 돌려주고, 편집기가 그 사실을 사람에게 알린 뒤 반영한다.
- **AI 메타는 초안과 승인이 분리된다.** `StructureKitAiMeta`(`description`·`placementRules`·`tags`·`role`·`repeatability`)에서 AI 초안(`structure-kit-editor-ai-draft`)은 폼을 채우기만 하고, `structure-kit-editor-ai-accept` 를 눌러야 `store.update()` 가 일어난다. **어떤 자동 경로도 `origin` 을 `"user"` 로 만들지 않는다**(제로 부트스트랩). 미승인 메타는 인스펙터가 `structure-kit-ai-unapproved` 로 구분해 적는다.
- **구조물 스탬프는 사람 팔레트 전용이다 (2026-08-31).** 집 시공은 `author_house`.
- **`repeatability` 가 시공 반복을 지배한다.** 이 값이 없으면 우물·간판처럼 한 채로 완결인 구조물도 이어 찍힌다. `ai.repeatability === "fixed"` 면 1회로 고정하고 `undefined` 는 기존 동작을 유지한다 — 하위 호환. 이 반복 규칙은 사람 팔레트/`applyStampStructureKit` 경로의 계약이다.
- **AI 가 받는 것이 넓어졌다.** `src/ai/contextBuilder.ts` 가 구조물마다 설명·배치규칙·반복 여부를 함께 출력하고(설명은 100자로 자른다), `structureKitTools.ts` 의 도구 응답도 `ai` 를 싣는다. 이름만 보고 추측하던 상태를 끝낸 것이다.
- **파일 포맷은 `oprn-structure-kits` v1**(`structureKitFile.ts`; 파일 접미사 `.oprn-kit.json`. 2026-09 개명 전 판별자 `rpgzzu-structure-kits` 파일도 읽어 새 판별자로 정규화한다). 파일에 들어가는 순간 사진이 된다 — 받는 쪽에 같은 코드가 없어도 열린다. 가져오기는 `planImport` 가 3단으로 판정한다: 포맷·버전 검증(미래 버전 거부) → 칩셋 경계 확인(`structure-kit-import-mismatch`) → 서명 기준 중복 판정. 같은 파일을 두 번 넣어도 사본이 쌓이지 않는다.
- 내보내기·가져오기 진입점: 도구줄 `structure-kit-export`(체크된 행이 있으면 **지금 보이는 그 선택**만, 없으면 앨범 전체) / `structure-kit-import`, 확인창은 `structure-kit-import-list` + `structure-kit-import-confirm`. 다운로드는 `src/util/downloadBlob.ts` 한 곳을 지난다 — anchor 를 DOM 에 붙였다 떼고 `revokeObjectURL` 을 동기 호출하지 않는, `menu.ts` 에서 겪은 3-버그 회피 패턴이다.
- 커버리지: `test/structureKitFile.test.ts`(직렬화·검증·`planImport`·origin 보존), `test/structureKitEditorDialog.test.ts`, `test/structureKitTools.test.ts`(repeatability), 그리고 브라우저 왕복은 `test/e2e/db-structure-editor.spec.ts` 3케이스.

## 삭제 가드는 묶음 조건(all/any/not) 안까지 본다 (2026-08-29 실측 결함 수정)

`Condition` 이 `all`/`any`/`not` 을 갖게 된 뒤 런타임 평가기와 일부 검증기는 갱신됐지만
**참조 스캐너는 갱신되지 않았다.** `src/editor/databaseCommandReferences.ts` 의 두 함수가
leaf 조건에서 멈추고 `default: return false` 했다:

- `conditionReferencesSwitchVariable` — `switchVariableReferencedInProject` →
  `databaseReferences.ts:298` `switchVariableReferenceMessage` → `actions.ts:425/457`
  `deleteSwitch`/`deleteVariable` 는 메시지가 `null` 이면 **삭제한다.**
- `conditionReferencesDatabase` — 아이템·주인공·적 삭제 가드가 같은 방식으로 눈이 멀었다.

결과: AND/OR/NOT 그룹 안에서만 쓰이는 스위치·변수·아이템이 **경고 없이 삭제되고**, 남은 조건은
`(session.switches[condition.switchId] ?? false)` (`src/project/io/pageResolution.ts:34`) 로
판정돼 페이지가 조용히 안 켜진다(값이 `false` 면 반대로 늘 켜진다). 아무것도 던지지 않는다.

두 함수 모두 `all`/`any` 는 `condition.conditions` 로, `not` 은 `condition.condition` 으로
재귀한다. 형태는 이미 올바르게 재귀하던 형제
`src/project/io/commandReferenceValidation.ts:116` `collectConditionItemReferenceIds` 에서 가져왔다.
계약 테스트: (all 안 스위치 / not 안 변수 / any 안 아이템 +
참조 없는 스위치는 여전히 삭제되는 회귀 케이스).
## '진영' 탭과 몬스터 소속 진영 (2026-08-29)

전투 태도표(`project.factions`)를 사람이 저작하는 화면. 데이터 규약은 `openwiki/runtime-project-schema.md`, 전투 판정은 `openwiki/runtime-action-combat.md` 가 소유한다.

- **탭 등록**: `factions`(`db-tab-factions`, 라벨 `진영`)는 `몬스터` 그룹의 `enemies` · `monsterSpecies` · `troops` 뒤에 온다. 카운트는 `2 + 예약 id 를 뺀 저작 진영 수`라서 아무것도 만들지 않은 프로젝트도 `2`(예약 `player`/`enemy`)로 나온다. 화면은 `databaseFactionView.ts`(공용 `workspaceShell`/`listPane`/`detailPane` 빌더), 순수 변경 모델은 `databaseFactionModel.ts`.
- **기본값과 대칭 판정을 UI 가 다시 구현하지 않는다.** 표시값은 전부 `resolveFactionTable` → `factionStance` 를 거쳐 나오고(`authoredFactionStance`), 관계가 없을 때의 값도 관계를 비운 테이블에서 구한다(`defaultFactionStance`). 편집기가 자체 기본값을 세우면 "우호로 바꿨는데 계속 적대"처럼 전투와 어긋나는 화면이 생긴다. 목록 순서도 `table.ids` 라 예약 진영이 항상 앞자리(번호표 `예약`)이고, 삭제 버튼은 예약 id 에서 disabled 다.
- **관계 편집의 정면은 선택 진영 목록이다(2026-09-04).** 카드 `db-faction-relations` 는 선택 진영을 제외한 모든 상대를 나열하고, 각 행에 현재값 칩(`바꿈` / `기본`), 실제 전투 결과(`willAttackOnSight` 양방향 평가: `이쪽이 먼저 공격` / `상대가 먼저 공격` / `서로 먼저 공격하지 않음`)를 함께 보여 준다. 버튼 다섯 개가 `setSparseFactionStance` 로 바로 저장한다. 태도는 허가일 뿐이라 선공 설명은 전투 결과 한 줄로만 둔다 — 우호(1 이상)의 아군 오사격 면제는 `isHittableByFaction` 규칙이며 버튼 툴팁에 적는다.
- **행렬 셀도 한 쌍을 대칭으로 쓴다.** 카드 `db-faction-matrix-card`(`전체 관계표 (고급)`)는 기본 접힘(`collapsible`, `collapsed`)이고 목록과 같은 값을 보여 준다. `db-faction-matrix` 의 셀 `db-faction-stance-<rowId>-<columnId>` 은 누를 때 -2 → -1 → 0 → 1 → 2 로 순환하고 `data-authored` 로 바뀜/기본을 구분한다. `setSparseFactionStance` 는 (1) 값이 기본값과 같아지면 관계 항목을 아예 쓰지 않고 (2) 순서가 뒤집힌 중복 관계를 걷어 한 쌍으로 합친다 — N² 화면이 프로젝트 JSON 을 N² 데이터로 부풀리지 않게 막는 유일한 장치다. 안내문 `db-faction-hostility-notice` 는 외부 JSON 의 양방향 값이 다를 때 전투와 같이 더 적대적인 쪽이 이긴다는 사실을 적는다.
- **셀 색은 런타임 `stanceBarColor` 를 그대로 쓴다** — 의도적인 비토큰 값이다. 같은 관계가 편집기와 플레이 화면에서 다른 색으로 읽히면 안 되기 때문이고, 색만 신호로 두지 않고 숫자·라벨·바꿈 표식(`● 바꿈` / `○ 기본`)을 함께 둔다.
- **ID 변경은 참조를 함께 옮긴다.** `renameFaction` 이 관계의 양 끝, `EnemyRecord.factionId`, 모든 맵의 `FieldSpawnDef.factionId`, 그리고 `changeFactionStance` 명령의 두 피연산자(`visitProjectCommands` 로 맵 이벤트·페이지·커먼 이벤트·트룹 전투 페이지까지)를 다시 쓴다. 삭제(`deleteFaction`)는 같은 참조를 사람이 읽는 목록(`몬스터 '…'`, `맵 '…'의 필드 스폰 '…'`, 이벤트 위치)으로 만들어 막고, 예약 id 는 아예 거부한다. 복제는 정체성만 복사하고 관계는 물려주지 않는다 — 원본의 동맹·적을 조용히 상속하는 쪽이 더 위험하다.
- 세계관에서 구체화된 진영은 `FactionDef.worldEntityId` 에 출처(`WorldEntity.id`)를 들고 있어서, 이 탭에서 전투 ID 를 바꿔도 세계관 재반영이 같은 세력의 진영을 하나 더 만들지 않는다.
- **플레이어 처치 평판은 진영 속성이 아니라 프로젝트 전체 규칙**이라 별도 카드 `db-faction-reputation` 에 있다: 켜면 `factions.playerKillReputation { weight }`(기본 0.25, 음수는 0 으로 조인다), 끄면 키를 지운다(`setPlayerKillReputation`). 실제 적용은 런타임 `applyPlayerKillReputation` 이 세션 오버레이에만 쓴다.
- 구조 변경(추가·복제·삭제·ID·선공 성향·보호·평판)은 `recordProjectSnapshot`, 이름·색처럼 연속으로 들어오는 입력은 `recordCoalescedSnapshot` 이라 DB 모달의 dirty/undo 계약을 그대로 따른다. 필드·행렬·평판 쓰기는 `replaceFactions` 를 지나 `normalizeProjectFactions` 로 정규화되고, ID 변경·삭제는 모델이 만든 프로젝트를 `store.replace` 로 반영한다. 어느 경로든 남는 값이 없으면 `project.factions` 키 자체를 지운다.
- 커버리지:.

### 몬스터 폼의 소속 진영 (`databaseEnemyRecordView.ts`)

- 드롭다운(`db-picker-enemy-faction`)은 `enemy` 를 "진영 없음"이 아니라 **런타임 기본 진영**으로 보여 준다(`… · 기본값`). 기본값을 고르면 레코드에서 `factionId` 키를 지워 희소하게 유지하고, 힌트 `db-enemy-faction-default-clears` 가 그 동작을 적는다.
- 결과 카드 `db-enemy-faction-effective` 는 유효 진영·식별 색(`db-enemy-faction-color`)·출처(`레코드에 저장됨` / `미저장 · enemy로 전투`)와 플레이어 기준 태도를 함께 보여 준다. 저장값이 없는 진영을 가리키면 렌더가 조용히 고치지 않고 결손 항목을 선택된 채로 남기며, 경고 `db-enemy-faction-missing` 과 `저장값 지우기`(`db-enemy-faction-clear-missing`)로 명시적 복구만 제공한다.
- **실제로 서로 선공하는 관계는 미리보기 제한으로 접지 않는다.** 관계 목록은 `willAttackOnSight(stance, aggression)`를 양쪽 방향으로 평가해 이 몬스터 진영이 상대를 공격하거나 상대 진영이 이쪽을 공격하면 **전부** `db-enemy-faction-relationships-primary` 에 먼저 놓는다. 따라서 매우 공격적(2)의 중립 대상과 광폭(3) 진영도 숨지 않는다. 제한(`FACTION_RELATION_PREVIEW_LIMIT = 6`)은 양쪽 모두 선공하지 않는 관계에만 적용하고, 접히는 카드 `db-enemy-faction-relationships-more`의 제목도 `서로 선공하지 않는 관계 N개`로 판정 범위를 정확히 적는다.
- 예약 진영만 있는 프로젝트에는 `db-enemy-faction-guide` 안내와 `진영 탭 열기`(`db-enemy-open-factions`)가 붙고, 점프는 모달을 다시 열지 않고 `switchDatabaseActiveTab`(G006)을 쓴다.
- 커버리지:.

### 구조물 어휘 · 전용 편집기 계약 (2026-08-29~30)

- **레이아웃:** `.db-body.db-shared-workspace:has(.structure-kit-album-workspace)` 는 세로 flex(`height:100%` 금지)를 써서 인스펙터 액션 줄이 하단 밖으로 밀리지 않게 한다. 내장 킷 복제 시 `session.source`·`searchQuery`·`selectedKitId` 를 함께 갱신해 사본으로 이동한다.
- **어휘·증분 축·칸 힌트:** `StructureKitAiMeta` 는 `growthAxis`(`horizontal|vertical|both`)·`layerHome`(`lower|upper|perCell`)·`themes[]`·`tags[]`·`placement` 를 지원하고, `SectionStructureKitDef.cellHints`(`{dx,dy,growth?,note?}`)가 칸별 증분 축과 AI 설명을 보관한다. 증분 우선순위는 `ai.growthAxis` → `ai.repeatability` → `kind`(`structureKitGrowthAxes()`), 세로 증분은 명시할 때만 열린다. `oprn-structure-kits` v1 파일 포맷은 모든 새 필드를 옵션으로 유지한다.
- **전용 타일 편집기 (`structure-kit-editor`):** DB 모달 위 `--z-popover-high` 층에 `width: min(1424px, calc(100vw - 16px))` 로 뜨며, 드래그 페인트·사각형/원/채우기/스포이트·킷 단위 80단 Undo/Redo·`tilePaletteFilter.ts` 공용 검색/분류·DOM 오버레이 격자선·`fitScale`(1..8)·`safe center` 스크롤을 제공한다. 빈 칸은 배경 타일로 메우지 않는다.

## Battle-animation editor autoplay (2026-09-05)

- `databaseAnimationRecordView.ts` owns playback intent in a WeakMap keyed by the retained record host passed from `databaseRecordViews.ts` (standalone forms default to owning themselves), not project data. This survives the real modal's 450ms interaction-grace flush and replacement form. Entry/new record starts looping at frame zero after a usable graphic loads; reduced motion starts stopped with manual Play available. The existing editor 67ms cadence, `assetScale` geometry and runtime contracts are unchanged.
- Stop restores the selected editing frame using current store cells. Frame row/previous/next selection stops playback before the form rerender; field rerenders keep that stopped intent. Empty/missing/failed graphics and frames without usable visible cells disable Play and render no substitute effect.
- `databaseAnimationPreview.ts` disposes the prior binding on rerender, ignores obsolete image completions, pauses genuinely cached detached tabs, and resumes only their retained playback intent. `database.ts` explicitly calls `disposeAnimationPreviewsIn` on cache eviction, project invalidation, force-fresh rendering and whole-panel replacement; detached DOM ancestry alone is not proof of cache membership. Record replacement and modal close release intervals and the DOM lifecycle observer. No mutation, schema change or remote persistence is added by preview playback.
- Regression coverage: `test/databaseAnimationPreview.test.ts`, `test/databaseAnimationAutoplay.test.ts`, `test/databaseAnimationModalIntent.test.ts`, `test/databaseAnimationCacheLifecycle.test.ts`, existing frame-select/stale-cell/sheet-scale tests, and the autoplay/modal-intent browser specs. The modal regressions subscribe before the actual parent refresh and deliver its grace timer plus scheduled frame; the old 402ms-only advance missed that path. Cache tests count observers across repeated real invalidations, cached-tab resume and close. Evidence and RED/GREEN output: `output/evidence/battle-animation-ux/p1-implementation.md`.

## 스킬 탭 `연출` 카드 = 살아 있는 애니메이션 스테이지 (2026-08-30)

- 스킬을 고르면 `연출` 카드가 시트 첫 칸을 자른 정지 이미지 1장이 아니라 **자동 반복 재생 스테이지**다. `renderSkillAnimationStage`(`src/editor/panels/databaseSkillAnimationStage.ts`)가 `db-skill-animation-preview` 안에 인셋 스테이지 웰 `db-skill-animation-stage`(픽셀 그리드 + 중심 십자선), 셀 레이어 `db-skill-animation-cells`(`data-frame-index`), 프레임 카운터 `db-skill-animation-frame-counter`(`3 / 12`), 시트 메타 칩 `db-skill-animation-sheet-meta`(`96×96 · 5열 · 15fps`), 재생/정지 토글 `db-skill-animation-toggle`(`aria-pressed`)을 렌더한다. 기존 `db-skill-animation-preview` testid 와 `.db-skill-animation-preview-frame` 클래스는 그대로 유지된다.
- 프레임 전진의 정본은 `src/editor/panels/eventEditor/showAnimationPlayback.ts` **하나**다. `playShowAnimation(stage, layer, source, { loop, onFrame, onStop })` 이 15fps(`SHOW_ANIMATION_FRAME_MS = 1000/15`)·시트 좌표·크로마키 규약을 소유하고 이벤트 편집기 표시면과 스킬 스테이지가 그걸 공유한다. `playShowAnimationOnce` 는 그 위의 얇은 래퍼다.
- **스킬·이벤트 표시면에 새 `setInterval` 재생 루프를 만들면 결함이다.** 애니메이션 탭의 기존 재생기(`databaseAnimationPreview.ts`)는 별개 편집 화면이며, 2026-09-05부터 아래 폼 수명 계약으로 자동 반복한다. 스킬·이벤트 재생기를 여기서 더 늘리지 않는다.
- 타이머 수명은 하드룰이다. `renderPreviewPanel` 은 표시면을 `replaceChildren` 하기 **전에** 이전 핸들의 `stop()` 을 부르고, `renderSkillRecordForm` 은 폼 단위 `WeakMap`(`activeAnimationStages`)으로 레코드 폼이 교체될 때 이전 스테이지를 죽인다. 픽커 변경도 `bindAnimationPreviewRefresh` → `renderPreviewPanel` 로 같은 경로를 탄다.
- 왜 이렇게 엄한가: 분리된 DOM 에 인터벌이 살아남는 것은 이미 한 번 출하된 실측 결함이다(커밋 `2ed96476`, 미부착 유예가 무한이어서 버려진 표시면에 프레임을 계속 그렸다. 2틱 상한으로 고쳤다). `test/e2e/zz-qa-dbmodal-attacks.spec.ts:168` 은 모달을 10회 열고 닫은 뒤 stray timer 0 을 단정한다.
- 정지 상태도 1급이다. `animationId` 가 없으면 기존 `(애니메이션 없음)` 빈 상태를 유지하고, 프레임이 1장이면 첫 프레임 정지 렌더 + 토글 `disabled`, `prefers-reduced-motion: reduce`(또는 `window.setInterval` 이 없는 헤드리스 호스트)면 자동재생하지 않고 첫 프레임에 서서 토글로만 재생한다.
- 스타일은 `src/styles/database/skill-item-visuals.css` 안에서만 늘린다. 색은 `.database-modal-backdrop` 아래 `--db-studio-*` 토큰만 쓰고(하드코딩 hex/rgba 금지), **새 CSS 파일을 만들지 않는다**(`scripts/check-css-budget.mjs` 파일 수 래칫).
- 커버리지: `test/databaseSkillAnimationStage.test.ts`(자동 반복 + 카운터 추적, 1프레임 정지, reduced-motion 정지, 토글 왕복, 표시면 교체 후 분리된 스테이지의 인터벌 정리), `test/databaseSkillItemForms.test.ts`(스테이지·셀·시트 메타·토글 계약).

### retro2003 도트 전투 미리보기 (2026-09-28)

- `연출` 카드 맨 위에 **도트 전투 무대** `db-skill-retro-stage`(`databaseSkillRetroStage.ts`)가 붙는다. 조건: `retroClassSkill(record.id)`(계약 48종) 또는 `retroSkillRecipe(record)`(런타임 레시피 17종 + 속성·이름·효과 추정). 둘 다 없으면 그리지 않는다.
- 무대: 논리 240×136, CSS `scale` 로 카드 폭(최대 480px = 2배)에 맞추고 pixelated. 배경 plains 네 장 겹 배경, 오른쪽 파티 셋(가운데 = 계약 `actorId` 의 전투 도트, `resolvePartyBattleCharset` → 시트 3×8 + `cast/<id>.png`), 왼쪽 적 셋(슬라임·박쥐·늑대 48px 3×3). 회복·아군 버프는 레이어가 파티 위에 올라간다.
- **순서의 정본은 순수 함수** `src/battle/retroSkillTimeline.ts`: `retroClassSkillTimeline(contract)` / `retroRecipeTimeline(RETRO_SKILL_RECIPES 항목)` → `[ms, pose|move|hide|fx|projectile|screen|hit|sound]` 사건 목록, `retroTimelineStateAt(timeline, t)` → 그 시각의 무대 상태. 런타임(`retroSkillChoreography`)은 아직 이 함수를 쓰지 않는다 — 계약 48종의 런타임 연출을 붙일 때 같은 함수를 쓰면 두 화면이 같은 순서가 된다.
  레이어 규칙: user 는 준비 순간, projectile 은 방출(투사체보다 앞의 target 은 조준), 나머지는 착탄부터 목록 순서로 55% 겹쳐 이어 재생. 칸 폭은 계약 `frame`(32·64·128) 그대로이고 screen 은 1.25배로 무대 가운데. 필살기 = 어둡게 → 컷인(띠 + 초상 + 스킬 이름) → 대형 레이어 + 번쩍임·흔들림.
- 조작: `▶ 재생`(`db-skill-retro-play`, 처음부터 + 효과음), `반복`(`db-skill-retro-repeat`), 속도 `0.5×/1×`, 경과 시간 칩, 레이어 칩(키·anchor·규격, 404 면 `그림 없음`). 자동 반복은 **무음**이고 소리는 버튼을 누른 회차에만 난다. 피해·회복 숫자는 표시용(위력 기반)이며 지원 스킬에는 없다.
- 타이머: rAF 루프 하나, 스테이지 루트별 WeakMap 컨트롤러. `stopSkillAnimationStagesIn` / `resumeSkillAnimationStagesIn` 이 `stopRetroSkillStagesIn` / `resumeRetroSkillStagesIn` 을 함께 부르므로 탭 전환·레코드 전환·모달 닫기가 기존 경로 그대로 멈춘다. 떨어진 루트는 2틱 뒤 스스로 멈춘다. reduced-motion·rAF 없음 → 대표 시각 정지 화면. 없는 시트는 그 레이어만 빠진다.
- 목록: 도트 연출이 있는 스킬 썸네일 모서리에 이펙트 한 칸 배지(`db-skill-retro-badge`, 행 `data-retro-fx`). 스킬 탭에는 직업 필터 칩(전체·전사·수호자·마도사·정찰병·성직자·궁수 — 계약 classId 또는 직업 습득표·skillIds)이 뜬다. 이 필터는 세션 메모리만 쓰고 `oprn:database.categoryFilter` 에 저장하지 않는다(아이템·장비 전용 계약 유지).
- 시각 확인: 세션 로컬 `.omo/editor-skill-stage/capture.mjs`(가짜 시계로 16ms 씩 전진, 계약 스킬이 없는 새 프로젝트면 메모리 스토어에만 레코드를 넣는다).

#### 확장 6직업·몬스터 도트 (2026-09-28 mx-ed)

- 직업 칩에 사무라이·닌자·무도가·음유시인·드루이드·마녀(`class_samurai` … `class_witch`)를 더했다. 배우 기록이 없으면 `FALLBACK_BATTLERS` 로 그린다: 사무라이 `charset-battler-actor3-0-samurai`(마도사 actor3-0 의 변형), 닌자 actor3-2, 무도가 actor3-5, 음유시인 actor3-6, 드루이드 actor3-4, 마녀 actor4-7. `CHARSET_BATTLERS` 에 아직 없는 변형 id 는 `battlerPaths` 가 `charset-battlers/<id>.png`·`cast/<id>.png` 로 조립하고, 그 그림이 404 면 밑바탕 칩(actor3-0)으로 물러난다. 양옆 두 배우는 계약 순서에서 시전자 다음 둘(같은 세대끼리 선다).
- 적 편은 `retroStageEnemyLineup`(레이어 키 낱말 → 테마 줄 셋)으로 스킬마다 다르다. 성·저주는 언데드, 불은 불 정령·오크, 얼음·물은 물 정령·리치, 번개는 철 골렘·부유하는 눈, 자연은 벌·식충 식물·독사, 음악은 하피·미믹, 투척은 산적·고블린, 대지·무술은 멧돼지·고블린, 베기는 사마귀·리자드맨. 필살기 과녁은 96px(암흑=마왕, 검·대지·무술=트롤, 그 밖=드래곤), 내려찍기는 골렘. 앞자리만 큰 셀을 쓰고 `enemyHomes` 가 뒤 둘을 밀어 둔다(x ≥ 28). 발은 시트 계약의 바닥 y = cell−4, 대기 칸 길이는 시트의 `idleFrameMs`. 없는 시트는 그 적만 숨는다. 128px target 시트(파산장·용권 멸살 착탄)는 발 아래 24px 기준이다.
- `pixelEnemySheets.ts` 에 확장 30종을 등록했다(총 40). 대기 칸 길이는 각 README 권장값, 권장값이 없는 짐승 10종은 이동 방식 기본값이다.

### 적 탭 도트 미리보기 카드 (2026-09-28 mx-ed)

- `databaseEnemyPixelPreview.ts`: `pixelEnemySheet(monsterResourceId)` 가 있는 몬스터만 기존 「미리보기」 아래 `db-enemy-pixel-preview` 카드를 둔다(`databaseEnemyStudio` 의 `enemyPixelSlot`, 리소스·색조·투명·이름이 바뀔 때만 다시 그린다). 무대는 논리 240×128(plains 겹 배경, 과녁 아군 actor1-0)이고 CSS scale 로 늘리며 pixelated 다.
- 버튼은 `대기`·`공격`·`피격`·`쓰러짐`(`db-enemy-pixel-{idle,attack,hit,dead}`)이다. 공격은 windup 360 → move 320 → attack 300 → recover 360ms(`enemyPixelBeats`, 순수 함수)이고 근접형은 move 칸에서 아군 쪽으로 파고든다. shoot·breath·식충 식물(`IN_PLACE`)은 제자리다. 착탄 칸에서 과녁 아군이 hit 칸이 된다. 9칸 표(`db-enemy-pixel-cells`)는 칸 하나를 눌러 정지 보기, 다시 누르면 대기로 돌아간다.
- 타이머: rAF 하나, 스테이지별 WeakMap 컨트롤러. `stopSkillAnimationStagesIn` / `resumeSkillAnimationStagesIn` 이 `stopEnemyPixelPreviewsIn` / `resumeEnemyPixelPreviewsIn` 을 함께 부르고, 떨어진 루트는 2틱 뒤 멈춘다. 감속 모드에서는 대기 a 에 서 있고 버튼은 대표 칸 하나만 보인다. 시트가 404 면 카드를 조용히 걷는다.
- 목록: 도트 시트가 있는 몬스터 썸네일 모서리에 대기 칸 배지(`db-enemy-pixel-badge`, 행 `data-pixel-sheet`). CSS 는 `database/modern/enemies.css` 에만 더했다(새 파일 없음).
- 시각 확인: 세션 로컬 `.omo/editor-mx/capture.mjs [skills|enemies|all]`(새 프로젝트 메모리 스토어, 계약 스킬이 없으면 메모리에만 넣고 저장하지 않는다). 모달을 닫은 뒤 도는 루프 0, pageerror·시트 404 0 이다.

### 몬스터 스킬 미리보기 (2026-09-28 med)

- 계약은 `src/assets/retroMonsterSkills.ts`(스킬 42 · slug → 스킬 목록, 레벨대마다 1~5개). 편집기 쪽 전부가 `databaseMonsterSkillStage.ts` 에 있다: 순수 타임라인 `monsterSkillTimeline`(사건 형식·상태 계산은 `retroSkillTimeline.ts` 것을 그대로 쓴다), 레이어 그리기 `createMonsterFxPainter`, 스킬 탭 반전 무대 `renderMonsterSkillStage`, 레코드가 없을 때의 계약 둘러보기.
- 몬스터 시트 9칸은 pose 사건에 싣는다: windup=`attack_windup` · move=`walk_b` · skill=`attack`/`attack_strike`/`cast_release` · recover=`attack_follow`(`monsterCellForPose`). 칸 자리는 `pixelEnemyFrame` — `skillCell` 시트는 skill 이 (0,2) 스킬 자세, 아니면 attack 칸. 적 탭 칸 표의 (0,2) 라벨은 skillCell 시트에서 「스킬」. lunge 는 직업 파고들기와 같은 박자(질주 130ms · 복귀 190ms · 여운 260ms), 나머지는 여운 520ms.
- 레이어 크기(논리 px, 무대가 2배로 그린다): 32·64 칸 그대로, 대상·전원 위 128 칸은 절반(화면 1배), screen 128 은 무대 높이 × 1.25. **screen 층은 배우 뒤**(`db-*-screen-layer`)에 둔다 — 앞에 두면 심판의 하늘·눈보라가 시전 몬스터를 통째로 덮었다(1차 캡처). 투사체는 몬스터 몸 앞에서 왼→오로 난다(계약상 첫 칸이 오른쪽을 본다). 404 시트는 그 레이어만 생략한다.
- 적 탭 카드: slug(`pixelEnemySlug` = 시트 파일 이름)의 스킬마다 `db-enemy-pixel-skill-<id>` 버튼, 머리에 「스킬 N개」(`db-enemy-pixel-skill-count`)와 모션 칩, 아래 설명(`aria-live`). 대기·공격 버튼이나 칸 정지로 바꾸면 스킬 층·어둡게·흔들림을 지운다. 감속 모드에서는 착탄 한가운데 한 장면.
- 스킬 탭: 직업 칩 뒤 `db-filter-chip-monster`(「몬스터」, `RETRO_MONSTER_FILTER_ID`, 판정 `isMonsterSkillId` = 계약 id 또는 `skill_mon_`). `renderSkillRetroStage` 는 계약 몬스터 스킬이면 반전 무대(`db-skill-mon-stage`, 몬스터 왼쪽 시전 → 아군 셋 오른쪽 대상, 시전 몬스터 = `monsterCasterFor` 의 첫 slug)를 돌려준다. skill_mon_* 레코드가 아직 없으면 몬스터 칩 목록 자리에 계약 42개 선택 상자(`db-skill-mon-browser`)가 뜬다. 타이머는 `stopRetroSkillStagesIn` / `resumeRetroSkillStagesIn` 이 `stop/resumeMonsterSkillStagesIn` 을 함께 부른다.
- 시각 확인: 세션 로컬 `.omo/editor-mon/capture.mjs <회차>`(기본 프로젝트 `/`, Playwright 가짜 시계로 정확한 시각에 찍는다). 마왕 5개 · 서릿 리치 3개 · 슬라임 1개, 「암흑의 심판」「화염 브레스」 모두 pageerror 0.

## 데이터베이스 폼·마을·2층 지붕 기본 불변식 (2026-08-30~09-11)

- **공통 UI 불변식:** DB 워크스페이스 헤더는 설명문 대신 아이콘 칩 한 줄, 숫자 입력은 스테퍼(`28px | 1fr | 28px`, `≤120px` 에서 단추 접힘), 한글 제목 줄상자 최소 `line-height: 1.35`, 이미지 로드 실패 시 빈 상자 대신 라벨 자리표시자를 쓴다.
- **마을 탭·계단식 2층 지붕 (2026-08-30~09-11):** 마을 하네스 값 편집은 DOM 재부모 없이 인플레이스 갱신해 스크롤·포커스를 보존한다. 집 날개(`wing`)별 층수 지정 시 지붕 가장자리 판정은 「이웃이 다른 지붕면인가」를 기준으로 처리한다.

### AI로 몬스터·아이템 생성 (2026-08-30)

아이템/적 탭 툴바에 `AI로 생성`(`db-ai-generate-open`) 이 있다. 모달
(`databaseAiGenerateDialog.ts`, testid `db-ai-generate-dialog-<kind>`)에 설명을 넣으면
**레코드 + 그림**이 한 번에 등록된다. 오케스트레이션은 `src/editor/aiDatabaseGeneration.ts`:

1. `chatCompletion` 으로 레코드 JSON 을 받는다. 응답은 `parseGeneratedRecord` 가
   **필드 allowlist**(item 9개 / enemy 6개)로 걸러낸다 — `upsert_item`/`upsert_enemy` 의
   `rejectUnknownFields` 가 모르는 필드에 하드 실패하므로, 모델을 믿지 않고 미리 자른다.
2. 그림은 `generateAiImage` (아래 이미지 경로) → `flattenGeneratedArtwork` 로 배경을 투명화.
3. 적용은 **기존 툴만** 쓴다: `upsert_resource` → `upsert_item`/`upsert_enemy` 를
   `applyToolSequenceToStore` 로 한 undo 체크포인트에 묶는다. 새 쓰기 경로를 만들지 마라.

**2026-10-02 개정 — 적은 그림을 만들지 않는다.** 전투가 전부 도트 측면이 되면서 적의 그림 옵션을 뺐다(아이템만 남음).
enemy allowlist 에 `monsterResourceId` 를 더해 LLM 이 도트 몬스터 140종(`PIXEL_ENEMY_PORTRAIT_URLS`) 중에서 고르고,
목록 밖이면 `pickPixelMonsterId` 가 이름 조각 → 슬라임으로 맞춘다. 결과 미리보기는 그 도트 몬스터의 정지 그림이다.
적 그래픽 칸의 「AI로 만들기」와 소재 고르기의 몬스터 생성도 지웠다 — `runtime-battle.md` 「전투는 전부 도트 측면」.

**2026-11-24: 9칸 도트 공방은 접힌 「고급」 안.** 적 상세 무대 칸의 「+ 9칸 도트 시트 생성·편집」(`databaseEnemyPixelStudio.ts`)은 기본으로 접힌 `<details class="db-enemy-advanced">` 「고급」 뒤로 옮겼다(오너: 사용자는 많은 버튼을 원하지 않는다). 펼치면 토글과 공방 몸통이 그대로 있고, 조수 도구 `author_enemy_pixel_sheet` 등 5종(`enemyPixelSheetTools.ts`)은 바뀌지 않았다.

리소스 kind 는 종류마다 다르다 — 적은 `monster`, 아이템은 `picture`. 아이템 아이콘 피커
(`kind:"icon"`)가 업로드 자산 중 `picture`/`monster`/`system` 만 목록에 올리기 때문이다
(`databaseResourcePickerDialog.ts` `uploadedMatchesKind`). 그림은 `assets.uploaded[id].dataUrl`
로 들어가고 `resolveAssetResourceUrl` 이 업로드를 먼저 보므로 썸네일·전투 화면이 그대로 집는다.

### AI 검토 오버레이 — 레코드 카드로 before → after 를 보고 적용한다 (2026-09-15)

헤더 `AI 어시스턴트`(`database-ai-toggle`) 가 여는 것은 **DB 창 안을 덮는 검토 오버레이**다.
`src/editor/panels/databaseAiBar.ts` 가 소유하고, `databaseModal.ts` 는 `createDatabaseAiBar` 를 부르고
`element`/`toggle` 을 놓으며 `navigate` 만 주입한다. 목업·결정 근거는
`docs/2026-09-15-db-ai-review-overlay-mockup.html`.

- **검토 게이트는 `deferApply` 한 줄로 생긴다.** 오버레이가
  `sendAiAssistantMessage(text, { deferApply: true })` 로 보내면 `aiTurnRunner` 의 apply-now 분기가
  `deps.holdProposal` 로 갈라져 **스토어를 건드리지 않고** 초안을 패널이 든다. 결과의
  `pendingProposal{ before, after, callCount }` 가 카드의 재료이고, 적용·폐기는
  `applyAiAssistantProposal()` / `discardAiAssistantProposal()` 다. 적용은 데크와 **같은** 커밋 게이트
  (`applyProposal` → `applyProposedProject`)를 지나므로 내역·스냅샷·되돌리기가 그대로 붙는다. 그 사이에
  기준 프로젝트가 바뀌었으면 `stale-base` 로 반려되고 사유가 상태줄에 남는다. `deferApply` 턴은
  마일스톤 자동 적용도 끈다(`autonomous=false`) — 안 그러면 「적용 전」이라는 화면의 말이 거짓이 된다.
  초안을 돌려주지 않는 호출자(MCP·외부 전송)에겐 종전대로 즉시 적용 + 「바꾼 것 N개」 + 되돌리기다.
- **Pi 이관은 아니다.** Pi 병합기는 DB 의 **신규 레코드만** 얹는다
  (`mapBundle.ts createdDatabaseEntries` → `createdById`) — 기존 레코드 수정(HP 튜닝)은 병합에서 사라진다.
  DB 표면을 Pi 로 옮기려면 DB 스코프 병합 경로를 먼저 만들어야 한다.
- **카드 한 장 = 레코드 하나.** `diffDatabaseRecords`(`src/project/databaseRecordDiff.ts`)가 두 프로젝트의
  `database` 와 `system.opening`(설정 `__settings__` + 장면별 `scenes[]`)을 컬렉션·레코드·필드 경로로 비교하고(중첩 2단까지 폄 — `stats.maxHp` 같은 점 경로),
  `projectWithRecordStates`(`src/project/databaseRecordRestore.ts`)가 개별 카드 빼기·되돌리기를 `database` 와 `system.opening` 모두에서 지원하며, `databaseModal.ts` `navigate` 도 `opening` 탭 이동을 처리한다. `databaseAiChangeCards.ts` 가 그린다: 썸네일(적=`monsterResourceId` · 액터=`faceResourceId` ·
  아이템=`iconResourceId`→`imageResourceId`) + 이름·id·동사 배지(변경/추가/삭제) + 필드별 `before → after`
  + 수치 델타 칩. 참조 id(드롭 아이템 등)는 `databaseRecordNameById` 로 사람 말이 된다
  (실측: 「드롭 아이템 없음 → 회복약」). changeLedger 를 안 쓰는 이유: 그쪽은 `이름: 이전 → 이후`
  **문장**이라 썸네일 해석·델타 계산·레코드 점프에 필요한 신원과 원값이 없다. 영역 라벨은
  `DATABASE_AREA_LABELS` 를 공유한다(changeLedger 에서 export).
- **추가 레코드는 필드를 6개만 보이고 「이동」이 없다.** 새 레코드는 모든 필드가 「바뀐 것」이라 다 쓰면
  아이템 하나가 21줄을 먹었고(실측), 이름은 카드 머리가 이미 말한다. 이동을 뺀 이유도 실측이다:
  아직 적용되지 않은 id 는 현재 프로젝트에 없어서 선택이 첫 레코드로 미끄러졌다(「동검」 → 「회복약」).
- **그림이 바뀔 때만 두 장.** `*ResourceId`·`*CharsetId` 필드가 바뀐 레코드는 「지금 / 적용 후」를
  그리고(`database-ai-card-gfx`), 스탯만 바뀌면 썸네일 한 장이다. 삭제 카드는 그림 없이 슬림(`is-slim`).
- **비모달 우상단 팝오버 + AI 조수 방식 FIFO 대기열(2026-12-08):** 어두운 전체 가림막 없이 `말로 고치기` 단추 아래 우상단 비모달 팝오버(`background: transparent; pointer-events: none` 배경, 패널만 `pointer-events: auto`)로 떠서 작업·대기 중에도 뒤의 자료집 탭과 레코드를 바로 클릭·편집할 수 있다(바깥 `pointerdown` 시 팝오버만 접히고 클릭은 그대로 통과, 백그라운드 완료 시 토스트 알림). 작업 중(`busy`)이거나 검토 대기(`review`) 중에도 입력줄과 보내기 단추를 잠그지 않고 `대기열 추가`(`is-queueing`)로 전환해 요청을 FIFO 큐(`database-ai-queue`)에 쌓는다. 각 대기 항목은 제출 시점의 탭·선택 레코드 컨텍스트를 스냅샷해 보관하며, 개별 `빼기`·전체 `비우기`를 지원한다.
  - 답변 전용 턴이 끝나거나 검토 중인 초안을 `적용`/`버리기`하면 직전 결과를 접이식 `이전 처리 N건`(`database-ai-history`)에 남기고 대기열의 다음 요청을 자동으로 실행한다(검토 중 초안은 덮어쓰지 않는다).
  - 오류(`error`)로 끝나면 자동 진행을 일시 멈추고 `다음 실행` 단추를 띄운다. `중단`은 AI 조수(`abortThreadTurn`)와 마찬가지로 현재 턴과 대기열을 함께 비운다.
  - 오버레이를 닫아도 백그라운드에서 큐가 이어지며, 헤더 `말로 고치기` 버튼에 라이브 상태 배지(`작업 중 · 대기 N` / `검토 대기 · 대기 N`)를 표시한다.
- **상태줄 단계**(`data-phase`): thinking → working → **review** → done/error. review 에서는 제안 칩·되돌리기를 숨기고 적용·버리기 결정 단추를 노출하며, 입력줄은 대기열 예약을 위해 열어 둔다(검토 중에는 되돌릴 것이 없다). 적용 뒤에야 되돌리기가 나온다.
- **「바꾼 것 N개」는 이 턴이 *실행한* 쓰기 툴 수이지 적용된 수가 아니다.** 적용 여부의 유일한 근거는
  `DatabaseAiTurnSummary.applied` 이고 되돌리기 단추도 그 값으로만 붙는다. 검토 게이트 턴이 초안을 돌려주지
  않으면(`pendingProposal` 없음) 쓰기 툴이 돌았어도 적용된 것이 없다 — `deferApply` 는 스토어를 건드리지
  않으므로 그때의 사실은 「프로젝트는 그대로」다. 사유는 `runOutcome.execution` 을 사람 말로 옮긴다
  (`budget-exhausted`·`awaiting-user`·`cancelled`, `failed`/`blocked` 는 세션의 마지막 상태 문장).
  **실측 2026-09-15 라이브:** 슬라임 maxHp 300·exp 40 요청에서 쓰기 툴이 성공 3건 · 실패 6건으로 찍히고 턴이
  예산 소진으로 끝나 초안이 버려졌다 — 저장소는 그대로(`STORE_CHANGED {maxHp:false,exp:false}`, maxHp 78)
  였는데 예전 판정은 「완료 · 바꾼 것 3개 — 화면에 바로 반영됐어요」라고 말했다. 지금은 빨간 상태 +
  되돌리기가 숨겨진다. 증거 `.omo/evidence/db-ai-review/live-03-error.png`(사유 문구의 오타는 그 뒤 교정 — 문장 내용은 같다).

#### AI 바 유지 계약 (오버레이 전환 후에도 유지)

- 같은 AI 채팅 세션(`aiAssistantBridge`)과 컨텍스트 풋터(`databaseAiContextFooter`, `window.__oprnDbAiLastRequest`), 탭/레코드별 제안 칩(`databaseAiSuggestions`)을 공유한다.
- 오버레이(`ai-bar.css`)는 `.database-modal-window` 안에서 `--database-ai-top`/`--database-ai-bottom` 을 실측해 푸터(닫기/저장)를 덮지 않으며, 카드 목록만 스크롤하고 결정 단추 줄을 항상 노출한다. 입력에서 Escape는 오버레이만 닫는다(`stopPropagation`).

### AI로 몬스터·아이템 생성 — 대화상자 재작성 (2026-09-03)

`databaseAiGenerateDialog.ts` 는 더 이상 `db-enemy-dialog` 껍데기를 빌리지 않는다(Win98 식 파란 헤더·
MS PGothic·420px 창이 30탭 스튜디오 안에서 유일하게 다른 시대였다). 자체 클래스 `db-ai-generate-*`
(`ai-bar.css` — 파일 수 래칫 때문에 같은 시트)로 흰 면·12px 라운딩·14px 읽는 글자.

- **단계가 보인다:** `aiDatabaseGeneration.ts` 의 `deps.onPhase("text"|"artwork"|"apply")` 를 상태줄
  `data-phase` 로 노출. 그림 76초 동안 「그리는 중… 30초 이상」이 읽힌다.
- **완료 카드**(`db-ai-generate-result`): 이름·id·핵심 수치(몬스터 HP/공격/방어/민첩/경험치/골드, 아이템
  가격/종류/사용/HP 회복 — `recordFacts`) + 그림. 주 단추는 「하나 더 만들기」로 바뀐다(설명을 비우고
  같은 대화상자에서 이어 만든다).
- 예시 칩 3개(입력만 채움), 실행 중엔 입력·옵션·예시 잠금 + 닫기가 「취소」(AbortSignal), 바깥 클릭은
  실행 중 무시, 닫으면 「AI로 생성」 단추로 포커스 복귀. 상태 접두어 「완료」/「실패」 와 testid 는
  `scripts/capture-ai-db-generate.mts` 가 읽으므로 유지. 테스트 주입: `deps.generate`/`loadConfig`/`readRecord`.
- Tests: `test/databaseAiGenerateLazyImport.test.ts`(동적 import 유지).

## Database Studio v2 — 공용 폼 문법 · CSS 소유권 (2026-09-03~06)

- `src/styles/database/studio-v2.css` 가 `database/modern/*` 뒤에서 공용 폼 문법(`.db-field`·`fieldset/legend`·`.db-ws-*`·`.oprn-record-*`·`.db-list-row`, `!important`·hex·글꼴 리터럴 0)을 통일한다. 앞선 시트에 같은 속성을 중복 선언하지 않는다(상세 소유권 감사는 `npm run audit:db-css-ownership`).
- 헤더 크럼은 `ol.database-modal-crumb-list > li`(`›` 는 `aria-hidden`), 활성 탭 변경은 `subscribeDatabaseActiveTab` 경유. `.db-ws-detail-body > * { flex-shrink: 0 }` 으로 세로 flex 압축을 막고, 상태 탭은 `repeat(auto-fit, minmax(300px, 1fr))` 카드 흐름을 쓴다. 목록 행 보조 칩은 `flex-wrap: wrap` 으로 이름 잘림을 방지한다.

## 직업 승급 트리 · 스킬 트리 (2026-09-05)

파티 그룹에 별도 그래프 저작 탭 두 개가 있다. 승급 간선은 기존 `ClassRecord.promotions`,
스킬 트리는 선택적 `Project.growth`를 쓴다. 소유권·저장·미리보기·런타임 계약은
[성장 트리](growth-trees.md)를 먼저 읽는다.

## 미회수 편집 후속 통합 (2026-09-05)

- 구조물 삭제 토스트는 개념 물건 참조가 있어도 카탈로그 id가 남으면 원본 그림으로 돌아갔다고 안내한다. UUID 사본처럼 폴백이 없을 때만 그림 부재 오류를 표시한다. 기존 가져오기·가구 분류 경로는 유지한다. 계약: `test/structureKitDbTab.test.ts`.
- 구형 전투 명령 안내는 실제 동작인 `방어(구형)`·`교체(구형)`으로 표기한다. 설명 글꼴은 DB 모달 규칙보다 우선하며 안내 열은 88px로 긴 이름을 담는다.
## 구조물 증분 메타 정정 (2026-09-05)

- AI 초안은 growthAxis가 있으면 모순되는 repeatability를 버린다. 사람 저작값은 보존하고 축이 설정된 동안 반복 셀렉트만 비활성화한다. 축을 비우면 원래 반복값으로 돌아간다. 축을 바꿀 때 즉시 다시 그린다.
- 칸 힌트가 없으면 힌트 도구를 고르기 전까지 빈 목록을 접고, 도구 설명과 실제 아이콘(grid/rectangle)을 쓴다.
- 목록·인스펙터는 `structureKitGrowthText`로 같은 축 문구를 쓴다. 사람 스탬프 `applyStampStructureKit`의 조인 안내는 실제로 보낸 repeat/repeatY에만 붙인다(undefined도 생략이다). AI stamp 툴을 부활시키지 않는다.
- 계약: `test/structureKitEditorDialog.test.ts`, `test/structureKitTools.test.ts`.

## 전투 애니메이션 프리뷰 · 게임 메뉴 · 캐릭터·얼굴 공용 자료 (2026-09-05~18)

- **전투 애니메이션 프리뷰 우선 배치 (2026-09-05):** 애니메이션 편집기는 그래픽·다크 스테이지를 최상단에 두고 재생 컨트롤과 타이밍/셀 섹션을 아래에 배치한다.
- **게임 메뉴 디자인 옵션 (2026-09-18):** `system.menuUiStyle` 등 메뉴 스킨·레이아웃 선택은 시스템/메뉴·시스템 탭에서 편집한다.
- **캐릭터·얼굴 공용 자료 (2026-09-18):** 기본 캐릭터·얼굴 대응표(`src/assets/sharedCharacterGraphics.json`)는 프로젝트 밖 공용 자료이며 프로젝트 JSON에 불필요한 복사를 만들지 않는다. 저작자 오버라이드만 프로젝트 `resourceProfiles` 에 저장한다.
- **공용 기본 장소(배·항구·숲·마을·동굴 13+7종):** `PLACE_REFERENCES`(`forestPlaceReferences.ts`, `curatedVillagePlaceReferences.ts`)와 공용 소품 번들(`shared_forest_village_objects`)은 불변 참조 스냅샷으로 제공된다.

## Feature16 climate and action forms (2026-09-21)

Map settings (palette tileset-name chip) → 기후 authors inherit/fixed/indoor mode,
fixed weather and intensity via `setMapClimate` (map permission + scoped store
mutation). Selectors: `map-props-tab-climate`, `map-climate-mode`,
`map-climate-weather`, `map-climate-intensity`.
Database → 파티 → 스킬 → 액션 스킬 uses the separate
`databaseActionSkillForm.ts`. `db-field-skill-action-enabled` remains compatible;
new selectors end in `kind`, `cooldown`, `duration`, `status`, `status-duration`.
Kinds are projectile/melee/dash/trap. Each callback edits the latest stored profile
so changing one field cannot restore an older value from another control.

Parent-owned real editor capture (already running editor server):
`FEATURE16_EDITOR_URL=http://127.0.0.1:<port> node scripts/capture-feature16-world-editor.mjs`.
It opens real map/database dialogs, operates visible controls, reads the actual
serializer's result, and writes screenshots/receipt under
`verify-shots/feature16-world-editor`. No synthetic component mounts or DB writes.
These scripts and tests were authored without running servers, tests or typecheck
in the implementation agent's session; centralized validation is still required.
## Combat authoring studio (feature16, 2026-09-21)

Skills → **전투 규칙 · 피해 수식** (`feature16-combat-studio`) adds a bounded arithmetic formula, editable preview power/attacker ATK/defender DEF, ordered hit multipliers, per-skill critical chance/multiplier and cooldown. Existing effect-card hit rate remains authoritative. Preview displays base damage before model modifiers; other preview variables default to 20, level to 1. Invalid input displays **저장하지 않음**, marks the field invalid and never calls `updateDatabaseRecord`; last valid data remains saved. Blank formula restores model defaults; critical chance -1 restores battler defaults. All persisted edits use existing database mutation labels/history.

Enemies → **보상** adds conditional drop rows (`feature16-drops`); first add preserves a legacy single drop as the first row. Each row has item/quantity/rate and always/turn/HP/MP/status/allies/switch condition controls. Explicit “기존 단일 드롭 사용” removes the array and restores legacy fields. The existing attack-pattern dialog uses the same condition editor, including session switch equality. Unknown/dangling item references are not silently created.

Browser proof: `npx playwright test test/e2e/feature16-combat.spec.ts --project=chromium --workers=1`. Parent owns server and execution. This spec opens the **real editor** at `?freshProject=1`, uses visible database controls, verifies invalid edits do not alter exported data, switches tabs and rechecks persistence. Screenshots are emitted to Playwright's per-test output folder as `feature16-combat-{skills,invalid-formula,drops,enemy-condition}.png`. No remote content mutation; no screenshot claimed until the supervisor runs it.
## Troop intent and weakness authoring (2026-09-21)

The troop placement preview contains `databaseTroopIntentPanel`: hypothetical turn/MP/target/row, eligible action candidates with shared damage predictions, and actual element multipliers. Existing actions and elementRates are edited through `updateDatabaseRecord`; no new enemy schema. It does not claim exact AI choice or add predictions to the runtime HUD.

## 인게임 HUD 구성 편집기 (2026-09-21)

자료집 → 시스템 → 인게임 HUD(`databaseFieldHud.ts`)에서 생활·농장, 생존·탐험, 파티 RPG, 액션·모험, 고요한 탐험, 기존 HUD를 고른다. 프리셋 선택은 구성 전체를 교체하며 기존 시스템 편집 스냅샷으로 실행 취소할 수 있다. 구성 요소는 최대 24개, 추가·복제·삭제·순서 변경이 가능하다.

- 왼쪽은 요소 목록, 가운데는 시작 맵의 `renderRegionSnapshot` 배경과 실제 `FieldHud`, 오른쪽은 선택 요소의 데이터/표현/앵커/여백/치수/색/패널/표시 조건이다. 이미지 요소는 기존 picture 리소스 선택기를 사용한다.
- 드래그는 화면 배율을 논리 좌표로 환산하여 좌상단 앵커로 바꾸고 pointerup에 한 번 저장한다. 방향키 1px, Shift+방향키 8px 이동도 같은 편집 경로다. 단순 선택/취소/미리보기 전환은 프로젝트 이력을 만들지 않는다.
- 체력/마력은 선두 또는 지정 배우, 생활 에너지/액션 스태미나/소지금/변수/타이머/아이템 보유량은 실제 데이터에 연결한다. 상태 요소는 배우 상태와 선택 타이머를 읽는다. 음식 효과를 새로 만들지 않으며 생존형의 음식 슬롯은 휴대 식량의 보유 수량이다.
- 시작 상태·저체력·전투·화면 아래 접근·대화 상태 미리보기는 프로젝트와 별도의 세션이다. 지원 시스템이 꺼져 있으면 설명을 표시하며, 현재 조건에서 숨겨진 요소는 편집할 수 있도록 흐리게 보인다.
- 편집은 `databaseSystemView.updateSystem`의 스냅샷/감사/저장 경로를 공유한다. 운영 게임 콘텐츠를 생성하거나 원격 DB를 직접 쓰는 기능이 아니다.

### 장르별 HUD와 글꼴 (2026-09-21 후속)

프리셋은 수집·여행, 고전 JRPG, 상징·호러, 추격·HUD 없음, 하트·모험까지 포함한다.
수집형은 필드의 지역명과 별도의 `field-list` 세로 명령 메뉴를 사용한다. 고전형/추격형의
빈 요소 목록은 정상적인 구성이다. 프리셋을 고르면 권장 메뉴와 목표 표시 설정도 함께
바뀐다. `함께 사용할 메뉴 → 기존 메뉴 설정`으로 시스템의 기존 `menuUiStyle`을 따른다.
HUD 글꼴은 스타일 권장/갈무리9/Neo둥근모/기본 UI 중 선택한다. 글꼴 선택은 HUD에만
적용되고 메뉴 스킨은 자체 글꼴을 사용한다. 게이지의 `수치 함께 표시`를 끄면 하트/꽃만
남길 수 있다. 꽃잎은 실제 연결 데이터 비율을 5단계로 읽으며 임의 그림 상태 교체는 아니다.
별도 메뉴 편집기의 새 `여행 · 세로 명령창`도 같은 스킨 레지스트리를 사용한다.

## 타일셋 참고문서 (2026-09-21)

[타일셋 참고문서](tileset-reference-documents.md): 프로젝트 소유의 용도별 MD·이미지, 파생 타일셋의 원본 공유, Pi/레거시 AI 전달 확인, 저장·내보내기 계약.

### 세계 개요 AI 인터뷰·본문 초안 (2026-09-22, UI 통합은 아래 2026-10-16 절 참조)

- **법칙 질문 카드·대화상자:** `lawCard`(`db-world-canon-law-{kind}`) 클릭 시 `.database-modal-backdrop` 안에 대화상자(`db-world-canon-law-dialog`, `present: undefined|false|true` + 160자 비고)를 마운트해 `--db-studio-*` 토큰 스코프를 유지한다.
- **AI 문답 인터뷰 (`world-canon-interview`) & 본문 초안 (`world-canon-body`):** `src/ai/worldCanonInterview.ts` 가 supervisor 티어(`SURFACE_POLICIES`)로 `{recap, question, choices, patch, done}`(4096 tok)와 `{body, notes}`(8192 tok)를 처리한다. `sanitizePatch` 로 스키마 외 키·범위 초과를 클램프하고 `mergeInterviewPatch`(톤·없는 것 합집합, 본문 이어 붙이기, 법칙 필드 갱신) 후 `writeCanon` 으로 저장한다. 본문 초안/이어쓰기는 자동 저장 대신 textarea 제안 후 저자 확인을 거친다.

## 공용 아이템 1,000종과 통일 도트 작업 (2026-10-01)

- 모든 새 프로젝트 기본 데이터는 기존 228종 + `sharedItemCatalog.json` 772종 = **아이템 1,000종**(장비 86종 별도)을 `defaultItemRecords` 로 공급한다. 기존 저장본 로드 시 삭제한 행을 재주입하지 않는다.
- 그림 규격: 32×32 투명 배경·이진 알파·최대 32색·중앙 정렬(긴 변 ≤26px), 등록 1,054종 완료(`assets/item-catalog/completion-report.json`). 신규 `oprn-item-*` ID도 `collectWebExportAssets` 내보내기에 자동 포함된다.
- 성장 씨앗 영구 성장은 공격·방어·정신·민첩 4종만 지원(HP/MP 영구 성장 미지원). 기본 부활 깃털 16종은 `occasion: "field"`(`onlyEffectiveOnDeadActors`)이며, 2026-11-04 이후 엔진은 `battle/always` 로 저작된 부활약의 전투 사용도 지원한다.

### 공용 아이템 효과·경제 기준 (2026-10-02)

- **적용 범위·소유 경로:** 모든 **새 프로젝트 기본 데이터** 아이템 1,000종(장비 86종 별도)에만 적용하며, 기존 저장 프로젝트 로드 시 저자 값을 덮지 않는다. 소유 파일: `scripts/content/prepare-shared-item-catalog.mjs` + `lib/shared-item-effects.mjs` + `prepare-shared-item-prices.mts`, `src/project/defaults/defaultItemBalance.ts`(`defaultItemRecords` 전용, 정규화/로드 미호출), `src/project/defaults/defaultSharedItemSkills.ts`(투척물 전용 스킬 48종 — 단일 30·전체 12·약화 6). 예제는 `npm run fixture:sync` 로 동기화한다.
- **효과 역할:** 효과 조합 404→627, 사용 가능 레코드 660→708, 파티 약 4→50, 비율 약 21→45, 상태 약 84→156, 직업 한정 비전서 48종. 투척물 아이템의 `scope: "none"` 은 연결 스킬의 `enemy/allEnemies` 범위를 따르므로 덮어쓰지 않는다. 새 포획구에는 확정 포획을 넣지 않고, 농사 도구는 동일 작업이면 가격도 같다.
- **가격 기준:** 기본 배우 성장(HP 514→5,140, MP 43→430) 기준, HP 회복 1당 0.9G · MP 회복 1당 4G + 치료·강화·소생·대상 범위 가중치(필드 전용 ×0.65, 파티 약 ×3.5, HP+MP 복합 ×1.12). 영구 성장 씨앗은 능력치 합계^1.2 × 900G, 유한 충전품은 사용 횟수 × 0.94(6% 묶음 할인), 최종 엘릭서 7,275G. 동일 실행 효과의 가격 불일치 0건, 순수 HP 약 우위 역전 0건(`assets/item-catalog/balance-report.json`).
- **큰 JSON 타입 경계:** 공용 아이템·아이콘·예제 JSON 옆의 `*.d.json.ts` 선언 파일이 Bundler 모듈 해석에서 시드 배열/Project 계약을 제공해 TypeScript 추론 메모리 폭증을 막는다(런타임 바이트 무변경).
- **검증 명령:** `vite-node --script scripts/content/inspect-shared-item-balance.mts`, `inspect-shared-item-defaults.mts`, `inspect-shared-item-export.mts`, `node scripts/content/capture-shared-item-defaults.mjs`.

### 도트 연출의 이동·가속도·배우 경로 (2026-10-02)

기존 「도트 연출」 복제/수정 흐름에 32종 공용 이동 프로그램과 배우별 직접 경로를 붙였다.
스킬 「전투 규칙」의 실제 기믹과 조수 도구의 movement/battleGimmick 필드는 [battle-motion-programs.md](battle-motion-programs.md)를 따른다.

## 저장 결과를 구분하는 적용 피드백 (2026-10-02)

`databaseModalPersistence.applyDatabaseChanges`는 `saved-local`이라도 `written: false`이면 성공으로 처리하지 않는다. 임시 세션에서 기록하지 않았음을 알리고 `false`를 반환하므로 모달의 `markClean`/저장 후 닫기 경로가 실행되지 않는다. 실제 브라우저 저장은 기존 성공 경로를 유지한다. `saved`는 SQLite 폴더·호스트도 사용하는 결과이므로 「온라인」이라고 단정하지 않는 저장 완료 문구를 쓴다. 회귀 소스는 `test/databaseModalPersistence.test.ts`이며 이번 세션에서 실행하지 않았다.

## 연결 칸의 참조 데이터 캐시 (UX round 2, 2026-10-04)

`databaseConnectionsPanel.ts`는 패널 세션마다 `createRecordConnectionsReader()`를 소유한다.
프로젝트 루트 정체성으로 무효화하지 않고 직접 사용처·삭제 차단 보조 검사·아이템 참조 수집기가
읽는 데이터 소스로 판단한다. DB 소스 레코드의 설명과 선택한 레코드 이름을 표시용으로 제외한다.
적 그룹 이름은 자신의 전투 이벤트 위치 라벨일 수 있어 제외하지 않는다. 그 외 필드는 보수적으로
비교한다. 맵 비교에는 이름·이벤트·인카운터·필드 스폰만 넣고 타일 격자·relief·에셋/참고문서를
순회하지 않는다. source 목록은 `REFERENCE_DATABASE_COLLECTIONS`; 참조 검사가 읽는 소스를
늘리면 이 목록과 system/session/growth/characters/testPresets 입력, 회귀 계약도 함께 늘려야 한다.

`createCommandReferenceLocationsReader()`는 명령/조건/giftPrefs/페이지와 정본이 보존하는
편집 초안 원본에 대한 판단 결과를 재사용한다. 이름만 바뀌면 현재 맵·이벤트·페이지·적 그룹 이름으로
위치 라벨을 다시 만든다. 명령·복합 조건·원본 소유권 변경 및 출처 추가/삭제는 무효화한다.
`remote-delete` 원본과 새 초안의 baseline은 기존 `eventReferenceMatches`와 같이 제외한다.
순수 `recordConnections`/`commandsReferenceLocations`는 캐시 없이 유지하므로 가변 툴 초안과
삭제 가드의 계약은 그대로다. 판단 입력은 지연 생성하므로 순수 삭제 검사에 캐시용 배열 생성 비용을
추가하지 않는다. 캐시 reader는 불변 store 스냅샷에만 사용한다.

확인 문구는 매번 현재 레코드로 계산한다(설명 비움·그래픽 누락·직업 존재 등). 직접 사용처가 없을
때의 「다른 곳」 보조 문구도 소스로 무효화한다. 명령 위치가 없으면 적 그룹 이름은 보조 문구에
등장하지 않으므로 그 이름만 바뀐 경우 삭제 검사 전체 스캔을 반복하지 않는다. 시스템 시작 파티,
기본 전투, 성장 트리, 시작 인벤토리, 제작법·생활·기부·도감 참조도 계속 읽는다. 40건 표시 상한과
종류별 3건 미리보기는 그대로다.

‘더 보기/접기’는 이미 계산한 사용처로 그 묶음 표시만 갱신하고 새 단추에 키보드 포커스를 유지한다.
내용·확인 문구가 같으면 패널 DOM도 그대로 둔다. 기존 testid와 레코드 이동/reveal 동작은 유지한다.
레코드 전환은 펼침을 비우며, 프로젝트 lineage 교체는 reader와 펼침 상태를 함께 새로 만든다.
본문이 바뀌면 기존 패널을 다시 붙인다. 지원하지 않는 탭/빈 레코드는 hidden이며 계산하지 않는다.
CSS로 접힌 작은 창·도크 상태에서는 참조 변경을 계속 반영하므로 창을 넓히거나 도크를 풀 때 최신
데이터가 보인다. CSS visibility 스킵/resize observer는 넣지 않았다. 숨은 패널에서 이름·설명을
입력해도 같은 참조를 다시 검사하지 않지만, 실제 참조 변경은 숨은 상태에서도 계산한다.

회귀 계약: (Vitest 실행하지 않음). 명령 배열 순회 횟수,
8개 컬렉션의 이름/설명 편집, 최신 확인 문구, 출처·라벨·초안·전투 뒤 변경, 보조 참조, More 포커스,
이동·재부착·숨김·프로젝트 전환을 검사한다. esbuild 구문 변환만 확인했으며 타입/단위/브라우저
합격이나 CPU 절감률을 주장하지 않는다. 새 참조/선택에는 최초 스캔이 필요하고, 복제된 참조 트리는
구조 비교한다. 변경한 컬렉션이 아주 크면 그 비교 비용은 남는다.

## 세계관 노션식 통합 1단계 — 문서 용어·AI 공개 범위·「AI가 읽는 것」 (2026-10-16)

원본 의견서 `~/claude-viz/world-ui-review-1.html` 의 B안(페이지+속성+연결, **저장 형태 불변**)을 따른 1단계. C안(저장소 이주)은 하지 않았다.

- **A 정리.** (1) 세계관 그룹의 두 탭(세계 개요·설정집)은 내용이 비어도 「빈 탭 N개」 로 접히지 않는다 — `database.ts` 의 `NEVER_FOLDED_TABS`. (2) 설정집의 사용자 낱말은 **「문서」** 하나다(「카드」「낱장」 폐기: `+ 새 문서`, `N개 문서`, 지우기 확인문·되돌리기 라벨까지). 자료집 최상위 그룹 「세계관」과 월드맵 계층 탭 「세계」(`spatialWorlds`)는 서로 다른 개념이라 그대로 둔다. (3) 속성 레일은 **1366px 이상에서 처음부터 펼친다**(`WORLD_PROPERTIES_AUTO_OPEN_MIN_VIEWPORT`, `worldPropertiesOpen`); 사용자가 한 번 접거나 펴면 그 선택이 이긴다(`propertiesOpen: boolean | undefined`). e2e 는 닫혀 있을 때만 토글을 누른다. (4) 문서 단위 lint 의 「게임 개체와 연결되지 않음」 은 안내 수준이라 문서마다 배지로 쌓지 않고, 원시 id 대신 이름을 보여 준다(`ADVISORY_LINT_CODES`, `lintMessageForDisplay`).
- **카드 공개 범위.** `WorldEntity.visibility?: "public" | "ai-hidden"`(`types.ts` `WORLD_VISIBILITIES`). 생략 = 공개이며 **`ai-hidden` 만 저장**한다(guards 가 `public` 을 떼어 낸다) — 기존 프로젝트의 저장 바이트는 변하지 않는다. UI 라벨은 「공개 — AI가 읽을 수 있음 / 비밀 — AI에게 보내지 않음」. **`worldCanon.visibility: "secret"` 과는 다른 개념이다**: 세계 개요의 비밀은 AI 가 읽되 플레이어 대사에 직접 쓰지 않게 하는 *지시*이고, 카드의 `ai-hidden` 은 *전송 차단*이다. 두 이름을 합치지 마라(세계 개요 탭의 문구가 차이를 설명한다). 편집기 화면·게임 런타임·내보내기 JSON 에는 필터가 없다 — 작가는 늘 본다. 낡은 빌드는 모르는 `visibility` 를 로드에서 버린다.
- **모델로 가는 경로는 필터 한 곳을 거친다.** `src/project/world/visibility.ts` 의 `isAiHiddenEntity` / `aiVisibleEntities` / `aiVisibleWorld`(숨긴 카드에 닿는 관계도 뺀다; 숨긴 카드가 없으면 같은 객체 반환). 지나는 곳: 조수 시스템 프롬프트 위키 블록·의도 선언·맵 배치 문맥(`projectWikiContext`), `read_project_wiki`(ids 직접 지목 포함), `get_original_context` 의 `/world`, `read_authoring_preset` 의 `world`, 독립 검수 `reviewChanges`, NPC 대사 작성기 다이제스트·이름 목록(`buildWorldDigest`/`worldEntityNames`), 위키 추출기 입력(`wikiExtractorDocuments`), 위키 패치 peers. **새 모델 경로를 만들면 같은 함수를 부르고 `test/helpers/worldAiPaths.ts` 의 `modelPathOutputs` 에 한 줄을 더한다**(`test/worldCardVisibility.test.ts` 가 전수로 단언). 일부러 필터하지 않은 곳: 전투 방식 해석기 `resolveWikiCombatMode`(결정적 라우팅, 모델에 안 감), lint(화면 전용), 변경 목록의 개수 diff.
- **「AI가 읽는 것」 패널.** `src/ai/worldAiReach.ts` 가 위 경로들의 **같은 함수**로 계산하고(화면용 근사식 금지), `worldAiReachPanel.ts` 가 그린다: 세계 개요(매 턴 고정·토큰), 채팅 조수(질문과 낱말이 겹치는 문서 최대 8개·6,000자), NPC 대사 작성기(600토큰 예산·생략 수), 대화로 설정 기록(참고 문서 수·상한 64), 「질문 시험」 입력(`world-ai-reach-probe`: 입력한 질문에 실제로 가는 문서 이름·토큰), 숨긴·미작성 문서 목록. 속성 레일에서는 한 줄 요약만 접어 두고(`aiReachOpen` 기본 접힘), 빈 설정집·세계 개요의 「조수에게 보내기」 탭에서는 펼친다. 처음부터 `open` 인 `<details>` 는 브라우저가 토글 이벤트를 한 번 쏘므로 **초기 이벤트는 상태에 기록하지 않는다**(기록하면 레일 기본값이 펼침으로 오염된다).
- **연결 속성.** 관계 편집은 `<select>` 대신 이름 입력+`datalist` 자동 완성이다(`worldRelationEditor.ts`). 해석은 순수 모듈 `worldRelationTarget.ts`(`resolveRelationTarget`: id → 표시 이름 → 이름 대소문자 무시 → 유일한 부분 일치, 여럿이면 거절 문구, 같은 이름은 「이름 · id」로 구분). 저장되는 값은 기존과 같은 `relations[].b`(문서 id)다 — 저장 형태 불변.
- 검증(2026-10-16, 에이전트 세션 규칙에 따라 vitest·gates·전체 typecheck 미실행): 범위 `tsc -p tsconfig.app.json --noEmit` 0, 헤드리스 11개 경로 누출 0(vite-node), 새 프로젝트·기존 프로젝트 ko/en 캡처, 임시 SQLite 폴더(`serve:project`) 저장→재로드에서 `visibility` 유지. 손으로 고친 기존 테스트(실행 안 함): `worldPanel.test.ts`·`worldviewCopy.test.ts`·`databaseWorldCodexStructure.test.ts`·`workshopSurfaces.test.ts`.

### 세계관 화면 컴팩트화 2차 (2026-10-16) — 속성 레일 폐지, 칩 줄

위 1단계의 「속성 레일」(`world-document-properties`, `propertiesOpen`, `aiReachOpen`, 1366px 자동 펼침)은 **2차에서 사라졌다**. 기능·저장·AI 공개 판정(`visibility.ts`, `computeWorldAiReach`)은 그대로이고 화면 구조만 바꿨다. 근거 그림: `~/claude-viz/world-ui-2.html`.

- **구조.** 설정집은 CSS 그리드(`.world-panel-embedded`, 컨테이너 ≥800px)로 「목록 열 232px | 본문」. `.world-panel-main` 은 `display: contents` 라 갱신(refresh)이 `main` 만 갈아 끼워도 헤더의 검색 입력은 유지된다(포커스 보존) — **DOM 을 옮기지 말고 그리드 영역으로 배치할 것**. 툴바는 제목 + 통계 한 줄(`summaryLine`) + 「AI 공개 N개 · 숨김 N개」 칩(`world-ai-slot`, 구독 갱신은 `store.getCurrent()` 동일성으로 메모).
- **칩 줄.** 본문 위 한 줄(`worldPropertyBar`): 유형·태그·AI 공개(읽기: 클릭 토글 `world-visibility-toggle`, 편집: 공개 범위 셀렉트)·연결·출처. 길거나 드문 것은 `worldPopoverChip`(`<details>`) 팝오버, 열림은 `state.openPopover`(한 번에 하나). **Esc 는 window 캡처로 받는다** — 자료집 창은 `modalStack` 이 document 캡처에서 Esc 를 가져가 창째 닫기 때문에(`wirePopoverDismiss`), 팝오버가 열려 있는 동안만 그보다 앞에서 팝오버 하나만 닫는다.
- **분류 탭**은 칩 「분류 {label}」 팝오버(`world-category`) 안에 있다. 사용자 태그는 `data-i18n-skip`. 새 문구는 한국어가 키이며 en/ja/zh 는 기계 초안이다.
- **세계 개요**는 레일 대신 한 줄 바(작성 상태·공개 범위·「AI 미리보기」 칩).
- **측정(1440×900 / 1100×700, 문서 40개):** 한 화면 문서 6→17 / 3→11, 본문 칸 면적 31.5%→64% / 22.4%→52.3%.
- 검증: 범위 tsc 0, 임시 SQLite 호스트 프로젝트에서 AI 숨김·공개 범위·연결·태그·세계 개요 비밀 저장→새 브라우저 재로드 일치. vitest·gates·e2e 미실행(`world-authoring-regression.spec.ts` 는 절차만 고쳐 두었고 실행하지 않음).

## 스킬 → 「연계기」 하위 보기 · 약점 공략 칸 · 결과 연출 카드 (2026-10-24, fs-battle-2)

- **연계기** 탭 id `comboTechs`(testid `db-tab-combo-techs`, 레일에는 없고 스킬 탭 보기 전환 줄의 세 번째 — 스킬 편집 · 성장 트리 · 연계기). `src/editor/panels/databaseComboTechView.ts`.
  연계기(`comboActorIds` 2명 이상)마다 카드: 미리보기 줄(참가자 · 몫 · 전투 도움말 꼬리표), 참가자 칸 셋(시전자·동료 1·동료 2(없음=듀얼)) 각각 MP 몫과 「배워야 하는 기술」(그 배우·직업 습득표), 이름·설명·대상·속성·위력·타수·합체 능력치, 접힌 「도트 연출」 고르기(`retroChoreographyPicker`). 「새 연계기」(`db-combo-add`)는 시작 파티 앞 둘로 만든다.
  저장은 `updateDatabaseRecord("skills", …)` — `updateSkillRecord` 화이트리스트에 `comboMpCosts`·`exploitStates` 추가.
  같은 목록에 `gaugeShift`·`chargeTurns`·`summonResourceId`·`learnable`·`inputSequence`·`battleGimmick` 이 있어야 스킬 폼의 게이지 밀기·힘 모으기·소환·청마법·입력 커맨드·전투 기믹이 남는다. 적 `stealItems` 도 `updateEnemyRecord` 에 있어야 훔치기 표가 남는다.
- 스킬 「전투 규칙」 카드에 **약점 공략** 셋(`feature16-exploit-state`·`-bonus`·`-consume`). 상태 하나 고르기 UI 이고, 여러 상태는 조수 도구로(카드가 「외 N개」를 보인다).
- 「전투 화면」 탭에 **레벨 업 · 기술 습득 연출** 카드(`db-battle-fanfare-card`): 세기·LEVEL UP 배너·새 기술 카드·새 연계기 카드·소리 → `system.battleFanfare`.
- (2026-10-25, fs-battle-3) 「전투 화면」 탭 **전투 연출** 카드(`db-battle-staging-card`): `db-battle-staging-lunge`·`-cutin`·`-fx`·`-hint` → `system.battleStaging`. 적 탭 「달려드는 속도 (%)」 슬라이더(`db-field-enemy-lunge-speed`, 25~300, 100 이면 필드 삭제). 연계기 카드 안 접힌 「컷인 · 착탄 연출」(`db-combo-tint-<id>` 색, 흔들림, 느린 화면, 작은 글) → `SkillRecord.comboStaging`(`updateSkillRecord` 화이트리스트).
- (2026-10-25) 「전투 연출」 카드에 **적 약점 표시** 고르기(`db-battle-staging-reveal-weakness`: 안 보임 · 알아낸 뒤에만(기본) · 처음부터) → `system.battleStaging.revealWeakness`.
- (2026-11-03) 같은 카드에 **전투 흐름** 고르기(`db-battle-staging-pace`: 빠르게(기본) · 차분하게) → `system.battleStaging.pace`. 동작 규칙은 `runtime-battle.md` 「폴른 스타 전투 체감」.
- (2026-11-10) 같은 카드에 **맞힌 뒤 상성 알림** 고르기(`db-battle-staging-effectiveness-feedback`: 보임(기본) · 안 보임(피해 숫자만)) → `system.battleStaging.effectivenessFeedback`. 동작 규칙은 `runtime-battle.md` 「약점 발견」 절.
- (2026-11-07) 같은 카드에 **적 그림 움직임** 고르기(`db-battle-enemy-still-motion`: 모든 적 그림에(기본) · 정지 그림 하나뿐인 적만 · 끄기) → `system.enemyStillMotion`. 동작 규칙은 `runtime-battle.md` 「적 몸짓 엔진」.

## 속성 이름 한국어 · 배율 낱말 (2026-11-24, qa1124 항목 8-1)

- 새 프로젝트 기본 속성 18개 이름이 한국어다(`defaultDatabaseUtilityRecords.defaultElementRecords`: 검·창·타격·활·화염·빙결·번개·물·대지·바람·신성·암흑·공격력·방어력·지력·민첩·흡수·풀). id 는 그대로다.
- 저장된 프로젝트의 영어 기본 이름(Sword·ATK…)은 데이터를 바꾸지 않고, 작가가 손대지 않은 그 이름일 때만 표시를 한국어로 한다(`battle/skillHelp.elementDisplayName` — 속성 탭 목록·제목·예시, 적 상성 표 행, 전투 기술 배지).
- 배율은 등급 문자(A~E) 대신 낱말로 보인다(`databaseElementPresentation.elementGradeWord`: 2배·1.5배·보통·절반·무효·흡수). 저장 값과 선택 값은 그대로 A~E 다.

## 「전투 화면」 탭 실시간 미리보기 (2026-11-24, qa1124 항목 6)

탭 오른쪽(좁은 화면 ≤900px 은 맨 위, 접이식)에 **진짜 전투 화면**(`mountBattleScene`)을 작게 띄운다. 설정을 바꾸면 그 설정이 보이는 장면을 처음부터 다시 돌린다.

- **파일:** `panels/battleScreenPreview.ts`(패널 UI·수명) · `panels/battleScreenPreviewDemo.ts`(데모 전투·장면 대본) · 탭 연결 `databaseBattleScreenTab.ts` · CSS `styles/database/battle-studio.css` 맨 끝.
- **데모:** 아군 1~2(시작 파티 앞 둘) 대 적 2(시작 적 그룹, 없으면 둘 이상인 첫 그룹)를 데모 프로젝트에 심는다(`prepareBattleScreenDemo`, `editor/enemyBattleTest.ts` 와 같은 발상). 부대(troops 배열 사본)·적 기록(결과 장면, `structuredClone`)·연계 기술(skills 배열 사본)은 데모 프로젝트에만 있고 **저장소에는 아무것도 쓰지 않는다**(직렬화 해시·되돌리기 기록 그대로 — `test/battleScreenPreview.test.ts`). 프로젝트 전체를 `structuredClone` 하지 않는다: 새 프로젝트도 2.07초(타일 칩셋만 1.91초)라 500ms 안에 다시 못 돈다 — **바꾸는 것만 복제하고 나머지는 읽기 전용으로 공유**한다(전투 런타임은 프로젝트를 읽기만 하며 전투 테스트도 저장소의 프로젝트를 그대로 넘긴다). 라운드제(strict)로 고정해 대기 장면에서 적이 알아서 때리지 않는다.
- **장면(`db-battle-preview-scene-*`):** 대기 · 공격(아군이 때림) · 피격(아군 방어 → 적이 달려들어 맞음) · 연계기(복제본에만 있는 「합체 공격」) · 결과(적 체력 1·경험치 500 → 레벨 업 연출). 장면은 사람이 누르는 것과 같은 길(명령 단추·대상 클릭)로 한 번만 보낸다. 몬스터 대치(포켓몬식)는 「공격」 단추가 없어 「스킬」 목록의 첫 단일 적 피해 기술을 쓴다.
- **설정 → 장면:** 타격감·적 달려드는 속도 → 피격 · 맞힌 뒤 상성 알림·전투 흐름 → 공격 · 연계기 컷인·화려함 → 연계기 · 레벨 업 연출 카드 전부 → 결과 · 전투 방식·꾸미기·적 약점 표시·기술 도움말·적 그림 움직임 → 대기. `updateSystem(mutator, scene)` 가 저장 직후 `preview.replay(scene)` 를 부른다. 탭이 다시 그려져도 같은 미리보기 객체를 새 틀에 다시 붙인다(`previewFor(host)`).
- **수명:** `registerDatabasePreview`(databasePreviewLifecycle.ts)에 묶인다 — 탭을 떠나거나 모달을 닫으면 `.battle-scene`·`setInterval`·창 리스너·소리 잠금을 모두 푼다. 「접기」도 같다. 「전투 테스트」를 누르면(진짜 전투가 위에 열림) 미리보기를 멈추고 「다시 재생」으로 돌아온다.
- **격리:** 무대 상자는 `.db-battle-screen-preview-box`(4:3, `contain: layout paint; overflow: hidden`)이고 `inert` 라 편집기 포커스·클릭이 안 들어간다. `mountBattleScene` 옵션 `isolateInput` 으로 **창 keydown/keyup 리스너를 달지 않는다** — 편집기의 타이핑·단축키가 보이지 않는 전투를 움직이지 못한다. 전투 규칙은 복제본으로 돌지만 전투 DOM 은 `store.getCurrent()` 로 설정을 읽는다(지금 저장된 값이라 같다). 명령 창만 복제본의 기술·연계기를 보도록 `mountBattleScene({ project })` → `BattleCommandPanelOptions.project`(`battleCommandDom.listingProject`, 한 번 그리는 동안만).
- **소리:** 기본 꺼짐. `player/battleAudioMute.ts` 의 `holdBattleAudioMute()` 를 쥐는 동안 합성음(`battleSfx.ensureContext`)·샘플·몬스터 세트·저작 슬롯(`battleJuice`)·이펙트 프레임(`battleAnimationDom`)·팡파레(`battleFanfareDom`)가 모두 침묵한다. 「소리」 체크로 켜면 다시 마운트한다. 실제 플레이·전투 테스트는 잠금을 쥐지 않아 그대로다.
- **testid:** `db-battle-screen-preview`(`data-preview-state`=mounted|idle|collapsed|paused|unavailable|error · `data-preview-scene` · `data-preview-mounts`) · `db-battle-preview-stage` · `db-battle-preview-scene-<장면>` · `db-battle-preview-replay` · `db-battle-preview-sound` · `db-battle-preview-collapse` · `db-battle-preview-status`.

## 속성 상성표 · 기본 적 예시 상성 (2026-11-24, qa1124 항목 8-2·8-3)

- 속성 상세 맨 위 「상성표」 카드(`databaseElementAffinity.ts`, testid `db-elements-affinity-card`): 「타격(전쟁 망치)은 돌 골렘에게 2배」 같은 문장 카드(배율 100% 초과 칸, 선택 속성 먼저)와 속성(가로) × 적(세로) 표. 능력치·흡수 칸(atk·def·int·agi·absorb)은 뺀다.
- 칸을 한 번 누르면 보통 → 2배 → 1.5배 → 절반 → 무효 → 보통(`nextAffinityGrade`). 저장은 적 편집기와 같은 `updateDatabaseRecord("enemies", id, { elementRates })` 라 undo 한 칸이다. 데이터는 그대로 적의 `elementRates`(A~E)다.
- 표는 자기 상자 안에서만 넘친다(최대 높이 320px, 머리 줄 고정) — 390 에서 페이지 가로 넘침 0.
- 새 게임의 기본 적에 예시 상성을 싣는다(`defaults/defaultElementAffinities.applyDefaultElementAffinities`, 적 id 낱말 규칙: 골렘·돌 ← 타격 2배, 슬라임 ← 화염 2배, 망령·해골 ← 신성 2배 …). 사용자 「새 프로젝트」 경로(`createStarterBlankProject`, `genrePacks.createNewProjectSeed`)에서만 부르고 `createBlankProject` 자체는 그대로다 — 데모·테스트·헤드리스 균형은 바뀌지 않는다. 작가가 정한 등급(C 가 아닌 값)은 덮지 않는다. 기본 적 106종 중 70종에 상성이 생긴다.

## 「전투 화면」 탭 컴팩트·보편화 및 외부 브랜드명 제거 (2026-11-29)

- **외부 제품·프랜차이즈명 제거**: `BATTLE_METHOD_LABELS`(`src/project/battleMethod.ts`)를 「측면 파티」 / 「몬스터 대치」로 바꾸고(`RM2003식`·`포켓몬식`·`RM식`·`Gen1` 문구 제거), `test/detsukuruBrandStrings.test.ts` 에 회귀 검사를 추가했다. 인접 자료집 패널(`databaseTroopIntentPanel.ts`·`databaseSkillRecordView.ts`·`databaseSystemView.ts`)의 `포켓몬식`/`RM식`/`Gen1` 표시 문구도 보편 용어로 정리했다.
- **단일 게임 전용 항목 정리**: 현재 `ENEMY_MOTION_RECORD_IDS`(숲늑대·엄니멧돼지)에만 활성화된 「적 그림 움직임」 칸(`db-battle-enemy-still-motion`)을 보편 전투 화면 탭 UI에서 뺐다(기존 저장값·기본값 `all`과 조수 도구 `set_project_settings battle.enemyStillMotion` 경로는 그대로 유지). `battleStaging.ts`·`battleFanfare.ts` 의 장황한 개발 메모형 선택지 라벨도 짧은 보편 라벨로 정리했다.
- **컴팩트 1스크린 3카드(안 A 다이어트) + 몬스터 대치 전용 4종 분위기**: 5개의 긴 세로 카드와 26개 세부 옵션을 본질 3카드로 정리했다 — ① **1. 전투 방식** ② **2. 화면 분위기**(측면 파티: 카테고리 탭 `db-battle-look-tabs` 별 1줄 4종 썸네일 + 카드 안 접이식 「배치 · 창 · 색 직접 조절」 6축·HUD 3토글 / 몬스터 대치: `system.battleLook.monsterTheme` 4종 `dark`·`classic`·`glass`·`gold` 썸네일 + 접이식 「글꼴 · 강조색 직접 조절」, 런타임 `applyMonsterBattleLook` · `20-pokemon-skin.css` `[data-monster-look]`) ③ **3. 전투 감각**(타격감·전투 속도·승리 연출 3항목). 「전투 테스트」 버튼(`db-battle-look-test`)은 우측 실시간 미리보기 하단으로 옮겼고, 연계기 전용 연출(컷인·효과·해금 알림)은 「스킬 › 연계기」(`databaseComboTechView.ts`)의 접이식 카드로 옮겨 연계기가 있는 게임에서만 보인다. 단일 게임성 미세 항목과 영화 후처리 6축은 UI에서 빼고 기존 저장 데이터·AI 도구 호환은 유지한다.

