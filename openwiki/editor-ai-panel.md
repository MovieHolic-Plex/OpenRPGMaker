# Editor AI Panel & Tools

## 스레드 (2026-11-28)

스레드 하나는 기존 대화(`ConversationRecord`, `ai_conversations` / `oprn-ai-records`) 한 건이며 새 SQLite 열·테이블을 만들지 않는다.

- **집 맵(`homeMapId`) 규칙 (`src/ai/threadHome.ts`)**: 첫 사용자 발화의 `context.mapId` 가 그 스레드의 집 맵으로 굳는다(`decidedThreadHomeMapId`). `startThreadFor(null)`(「게임 전체」에서 시작)은 `homeMapId: null, homeDecided: true` 로 만들어 첫 발화 뒤에도 「게임 전체」에 남고, 부팅 직후 아직 확정되지 않은 빈 스레드는 첫 발화 순간의 현재 맵을 집으로 삼는다. 한 스레드가 다른 맵까지 함께 건드리면 그 맵 밑에는 흐린 꼬리표 줄 `↗ 〈제목〉`(`ai-thread-echo-<id>`)만 달리고, 누르면 원래 스레드가 열린다.
- **여러 스레드 동시 실행 (`src/editor/panels/aiThread.ts`, `aiChatPanel.ts`)**: `AiThread` 가 로그 DOM·세션 제어기·진행 카드·중단 신호·선택 영역·대기열 표를 스레드마다 따로 쥔다. 다른 맵 스레드끼리는 `aiMapRunQueue` + `mapRunLocks` 위에서 동시에 돌고, **같은 맵에서도 영역 드래그 지시(`handleRegionHandoff`·선택 영역이 있는 `send`)는 작업·대기 중이거나 다른 영역의 기존 스레드를 재사용하지 않고 새 스레드로 분기**한다(같은 영역 재시도·고치기만 이어 쓰고, 겹치지 않는 영역이면 즉시 동시 실행, 겹치면 독립 스레드로 FIFO 대기). 드래그 영역 잠금(`ctx.lockRegion`) 중에는 `toolRunner.ts` 가 공유 타일셋 겉모습(`settleProjectLook`)을 바꾸지 않으며, 완료 뒤 되돌리기는 영역 전용 `revertRegionChanges` 로 다른 동시 영역 결과를 보존한다. 결과 카드(`regionResultCard.ts`)는 열린 우측 도크 좌측 한계 안으로 클램프되고 새 영역을 드래그하면 즉시 닫혀 선택 바를 가리지 않는다. 스레드 사이를 오가도 돌던 턴을 끊지 않는다. 프로젝트 전환이나 패널 해제 때만 모든 스레드의 턴을 중단한다.
- **왼쪽 열 스레드 목록 (`aiThreadList.ts`, `aiThreadSeen.ts`, `threadRows.ts`, `aiSidebarWorkspace.ts`, `mapList.ts`, `mapTreeAiBadges.ts`)**: 맨 위 `＋ 새로 시키기`(`ai-thread-new`) 아래 `게임 전체` 묶음(`ai-thread-gamewide`, 최신 3개 + `더 보기`)과 각 맵 줄 밑 자식 스레드 묶음(`ai-thread-group-<mapId>`, 최신 5개 + `더 보기`)을 그린다. 검색칸(`map-tree-filter`)은 맵 이름뿐 아니라 스레드 제목도 걸러 일치한 맵을 자동 펼친다. 왼쪽 열은 새 저장 키 `oprn:left-column-collapsed:v2` 로 첫 실행부터 펼쳐 시작한다.
  - **맵 이름 왼쪽 LLM 숫자 아이콘 (`mapTreeAiBadges.ts`, `mapList.ts`)**: 한 맵에서 여러 LLM 이 동시에 돌 수 있으므로 맵 이름(`.map-tree-name`) 바로 왼쪽에 원형 숫자 아이콘(`.map-tree-ai-badge`, `data-count`)으로 실행 중인 LLM 개수(실행 중이 0이고 대기만 있으면 대기 개수)를 표시하고, 세부 작업 목록과 대기 건수는 툴팁(`title`/`aria-label`)에 담는다. 왼쪽 숫자 아이콘이 떠 있을 때는 오른쪽에 중복 `작업 중`/`기다림` 배지를 붙이지 않고 `확인 필요`만 남긴다. `refreshAiBadgesInPlace` 도 `mapFreshness` 와 `aiBadges` 를 함께 넘겨 `새로`/`바뀜` 배지를 보존하고 왼쪽 배치를 유지한다.
  - **배지와 마지막 봄 기록 (`src/editor/aiThreadSeen.ts`, IndexedDB `oprn-ai-records` v5 `threadSeen`)**: 사용자 기기 로컬에만 열람 시각을 남긴다(`project.sqlite` 에는 넣지 않는다). 결과가 있는 스레드나 조수가 만든 맵을 아직 한 번도 열지 않았으면 `새로`, 마지막으로 연 뒤 조수가 다시 고쳤으면 `바뀜`을 붙이고 열람 즉시 지운다. 개별 스레드는 활성 실행 상태(`확인 필요` > `작업 중` > `기다림`)가 신선도(`바뀜` > `새로`)보다 앞선다.
  - **우클릭 메뉴·원격 복구 이관·옛 창 제거**: 스레드 줄 우클릭(및 `F2` / `Delete`)으로 `이름 바꾸기`(`renameConversationForScope`, `mapIndex.customTitle` 로 뒤이은 턴 저장에서도 유지)와 `삭제`(`deleteConversationForScope` + 보이는 스레드면 실행 정리 후 새 스레드 전환)를 제공한다. 명시적 원격 복구(`hydrateConversationArchive`)는 조수 `⋯` → `고급·진단` 의 `서버에서 대화 기록 가져오기`(`ai-command-menu-recover-conversations`)로 옮기고, 예전 `이전 대화` 모달(구 aiConversationHistoryModal.ts, `ai-open-conversations`)은 걷었다.
- **가운데 화면 연동 (`aiThreadChangeTargets.ts`, `aiChatPanel.ts`)**: 맵 스레드를 누르면 집 맵으로 이동하며, 전/후 타일·이벤트 diff(`computeChangeSites`)나 구조화된 쓰기 도구 좌표(`mapIndex.changedRegions`)가 있을 때만 `focusEditorRegion(..., { highlight: true })` 로 바꾼 자리를 비춘다(근거가 없으면 임의 사각형을 그리지 않는다). `게임 전체` 스레드를 눌렀을 때 바뀐 자료집 대상(`mapIndex.databaseTarget`)이 있으면 `setSelectedRecordId(..., { reveal: true })` + `openDatabaseModalLazy` 로 해당 탭과 줄을 가운데에 바로 연다.
- **오른쪽 조수 창과 트레이·인스펙터 정리**: 예전 「다른 스레드」 트레이(`aiSideThreads`)와 오른쪽 인스펙터(`rightInspector`)를 걷었다. 조수 레일 머리(`ai-thread-head`)는 `〈제목|새 스레드〉 · 〈집 맵|게임 전체〉`를 보여 주고, 입력창 안내는 빈 스레드면 `〈집 맵|게임 전체〉에 시키기…`, 말이 있으면 `이 스레드에 이어서 시키기…`가 된다. 집이 맵인 스레드를 보면서 다른 맵으로 이동하면 컴포저 바로 위에 불일치 줄(`ai-thread-elsewhere`, `〈집 맵〉 스레드에 보냄 · 지금 보는 곳: 〈현재 맵〉` + `〈현재 맵〉에서 새로 시키기`)이 뜬다. 오른쪽 아래 `✦ 조수` 알약(`aiSelectionContextStrip.ts`)은 그대로 유지한다. 좁은 창(`MIN_CANVAS_WIDTH_FOR_LEFT_COLUMN = 580`)에서는 조수 창보다 왼쪽 열을 먼저 12px 손잡이로 자동 접으며 사용자의 저장 선호는 덮어쓰지 않는다.
- **되돌리기 보호 (`aiChangeSummaryCard.ts`)**: 다른 스레드가 지금 그 맵(또는 전체 배타 슬롯)에서 일하는 중이면 변경 카드의 항목 되돌리기(`undoChangeItem`)를 막고 어떤 스레드가 작업 중인지 알린다. 확인 대화창을 띄운 사이 다른 스레드가 시작됐을 때도 적용 직전에 다시 검사하며, 이후 변경 덮어쓰기 경고 문구는 직접 수정뿐 아니라 다른 스레드 변경까지 함께 안내한다.

### 왼쪽 열 — 순수 맵 트리 + 스레드 팝오버 (방향 B, 2026-11-30)

스레드가 많아져도 맵 트리와 하단 이벤트·타일 영역 높이가 흔들리지 않도록, 평소에는 맵 트리에 대화 줄을 끼워 넣지 않는다(`src/editor/panels/threadPopover.ts`, `mapList.ts`, `aiSidebarWorkspace.ts`, `src/styles/map/left-column.css`).

- **순수 맵 트리**: 맵 줄 갈매기는 하위 맵이 있을 때만 보이며, 대화 개수는 각 맵 줄 오른쪽의 클릭 가능한 숫자 알약(`map-thread-count-<id>`)으로 표시한다. 행 메뉴 `⋮` 는 별도 끝 칸을 차지해 호버해도 숫자 알약이 숨거나 밀리지 않는다. (2026-12-02: 트리 맨 위의 가상 「게임 전체」 줄 `ai-thread-gamewide` 는 우하단 리드 도크와 역할이 중복되어 맵 트리에서 제거했다.)
- **스레드 팝오버(`ai-thread-popover`)**: 숫자 알약을 누르면 사이드바 오른쪽에 떠서 `전체 N` / `진행 M` 필터, 5건 이상일 때 `대화 찾기` 검색칸, `＋ 새 작업`, 다른 맵에서 수정한 꼬리표(`↗`)와 우클릭 메뉴(`이름 바꾸기`·`삭제`)를 제공한다. `진행` 필터는 실제 실행·대기·확인 필요(`state`)만 세며 미열람 완료(`freshness`)는 제외한다. `전체` 보기에서 진행 중인 대화가 있으면 상단 `진행 중 (N)`(`working` > `needs-answer` > `waiting`)과 하단 `완료 (M)` 섹션으로 나누고, 진행 중 행은 왼쪽 아이콘·오른쪽 상태 알약(`작업 중`·`확인 필요`·`기다림`), 미열람 완료 행은 초록(`새로`)/파랑(`바뀜`) 점, 열람 완료 행은 흐린 회색 점으로 구분한다. 대화를 고르면 해당 맵·스레드로 이동하고 팝오버가 닫힌다.
- **전역 검색 유지**: 상단 `맵·이벤트 찾기`(`map-tree-filter`)에 검색어를 입력하면 일치한 스레드 줄이 해당 맵 아래에 바로 표시된다.

### 왼쪽 열 — 맵마다 접힌 대화 (방향 C 3/3, 2026-11-30)

시안 `mock-C.png` / `mock-C-working.png` 에 맞춰 왼쪽 열 대화 목록을 맵 트리 안으로 접었다. 기능은 하나도 빼지 않고 자리만 옮겼다.

| 옛 자리 | 새 자리 |
| --- | --- |
| 맨 위 `＋ 새로 시키기`(`ai-thread-new`) | DOM 에만(hidden). 새 대화는 ⌘K `조수: 이 맵에 새로 시키기`(`assistant-new-thread`) · 조수 도크의 새 대화 · 아래 바 입력 |
| 늘 보이던 `맵·이벤트 찾기` 검색칸 | 「맵」 머리의 검색 단추(`map-tree-search`)가 연다(`LEFT_MAP_SEARCH_TOGGLE_EVENT`). 글자가 있으면 열린 채, 빈 칸에서 Esc 는 닫는다 |
| 트리 위 별도 「게임 전체」 칸(3줄 + 더 보기) | 트리 맨 위 접힌 줄 `› 게임 전체  N`(`ai-thread-gamewide-toggle` · `-count`). 펴면 3줄 + `N개 더 보기`. `mapList.setMapListLead` 가 다시 그려도 같은 노드를 트리 첫 칸에 단다 |
| 모든 맵 밑에 대화 5줄 + 「더 보기」 | 맵 줄 끝에 개수(`map-thread-count-<id>`)만. **지금 맵만** 펼쳐 3줄 + `N개 더 보기`. 하위 맵 없이 대화만 있는 맵은 갈매기가 대화를 여닫는다(`대화 펼치기/접기`, ←/→ 키 포함). 연 것·닫은 것은 세션 동안 기억 |
| 맵 이름 왼쪽 LLM 숫자 아이콘 · 오른쪽 상태 알약 | 이름 오른쪽 7px 점: 작업 중 파랑 · 확인 필요 호박 · 대기 옅은 호박. 새로/바뀜은 점 없이 대화 줄 글자가 진하다. 숫자·글자는 DOM(`dataset.count`, textContent)에 그대로 — CSS `order` 로 자리만 옮긴다 |
| 대화 줄 알약 | 제목 앞 6px 점(상태 없으면 옅은 회색) + 끝에 짧은 때(`threadWhenText`: 지금 · N분 전 · 어제 · N일 전). 작업 중이면 도는 고리 + 파란 `작업 중` |
| 맵 줄 누르면 조수 도크가 펼쳐짐 | 맵만 바꾼다(`startAiThread(mapId, { reveal: false })`). 대화 줄을 누르면 예전처럼 도크가 열린다 |
| 맵 트리 최대 42% · 팔레트가 나머지 | 맵 트리가 남는 높이, 팔레트는 아래 22% 띠(최소 148px). 드래그로 나눈 비율(`data-share=fixed`)은 그대로 이긴다 |

머리 단추: [검색 · +(새 맵)] 둘만 늘 보이고 분류 폴더 · 시작 맵 · 전체 접기는 머리에 올리거나 초점이 들어오면 보인다. 줄 메뉴 ⋮ 는 개수 자리에 겹쳐 올렸을 때 보인다. CSS 는 `src/styles/map/left-column.css` 끝(방향 C 절), 높이 배분은 database 층 `18-assistant-deck.css`.

## 조수 창 머리 (2026-11-29)

오른쪽 조수 창 머리는 제목, 작업 점검표(숫자 배지), ⋯, 접기 네 칸이다. 「작업 N개」 알약과 로그 단추는 머리에 두지 않는다. ⋯ 는 새 대화, 설정, AI가 기억한 취향, 로그만 보이고, 저장한 기획은 기획이 하나라도 있을 때만 붙는다. 설정 시트 맨 위는 모델 이름(예: GPT 6.2 Sol · 균형)이고, 그 아래 감독 지침·완료 기준·퀘스트/플레이 프리셋·프롬프트 라이브러리, 맨 아래 접힌 고급·진단이다. 대화가 길면 입력창 위에 「맥락 압축」 칩만 뜬다. 실패한 턴은 같은 문장을 본문과 「오류:」로 두 번 찍지 않고, 첫 문장 카드와 「다시」 하나, 원문·복사·설정은 그 카드의 ⋯ 에 둔다. 오류를 만드는 로직은 그대로다.

## 영역 드래그 지시 바 (2026-11-30)

맵에서 영역을 드래그로 잡으면(`selectionActionChips.ts`) **입력창이 먼저 뜨고 초점이 간다**. 우클릭 드래그와 선택 도구 왼쪽 드래그 모두 같다. 바는 선택 영역을 가리지 않고 바로 아래(자리 없으면 위·옆)에 붙는다. 입력창 아래 보조 줄에 NPC 추가·맵 디렉팅·몹 조우·구역 태그·더보기(복사·붙여넣기·마을 등)·해제가 있으며, 아무것도 고르지 않았을 때는 모두 같은 중립 색이다. 영역을 잡았다는 안내 토스트는 띄우지 않는다. 빈 입력에서 Ctrl+C/V·Del 은 선택 복사·붙여넣기·지우기로 통하고, Esc 는 열린 서랍을 접은 뒤 선택을 해제한다. 전송은 `aiRegionHandoff` → `handleRegionHandoff` 로 조수 턴이 된다.

2026-11-28 #5350 은 캔버스 단축키를 지키려고 드래그 직후 입력창을 접고 4버튼 HUD만 보이게 바꿨다. 2026-11-30 오너 반박(「프롬프트 입력이 먼저 떠야 하는데 버튼들만 뜬다」)으로 입력 우선으로 되돌렸다. 「조수 지시」 토글(4번)은 입력이 항상 보이므로 없다.

## 조수 v2 스위치 (2026-10-23, 2026-11-24 부터 기본 켜짐)

2026-11-24 오너 결정(레인 fix1124-ai-gen)으로 기본이 v2 다. v1 기본이라 v2 다양화 수정(#4955·#4960~#4962)이 사용자 화면에 닿지 않았다.
되돌리는 길: `?assistant=v1` 또는 `localStorage['oprn:assistant-v2']='0'`(하네스 v1 비교 판은 `'0'` 을 적는다).

**첫 MVP 생성은 회상·모험 변주 판만 팀 실행이다 — 나머지는 v2 단일**(2026-11-26 team-mvp-revive-r3, 2026-11-29 장르 나누기; 2026-11-30 코드 대조로 고침).
`src/ai/piAgent/firstMvpRoute.ts` 는 빈 프로젝트의 게임 하나 요청(또는 장르 프리셋 첫 요청)을 `firstMvp`(작업 카드 «MVP까지 만들었어요»)로 표시한다. 팀으로 보내는 것은 변주 판(`deckFor`)이 `recall`·`adventure` 일 때뿐이고(장르 프리셋 요청은 adventure-jrpg 이거나 «모험·JRPG» 를 말할 때만 adventure 판), 다른 장르·판 없음은 v2 단일이다(팀 경로를 그 장르로 아직 재지 않았다).
몬스터 수집(`system.genre === "monster-collect"` 또는 `isMonsterRequestTurn`)은 자기 캠페인 경로라 단일이다. `/goal` 은 자기 경로다.
첫 MVP 팀의 흐름(`scripts/lib/piTeamRuntime.ts` `firstMvpTeam`):
1. 팀장이 `build_world` 로 장소 3~5장과 문을 선언한다(노드 5개 초과·맵 5장 초과는 거절). 그 직후 런타임이 `src/ai/piAgent/teamMvpPrebuild.ts` 로
   장소 맵마다 결정적 생성기를 한 번 돌린다 — 마을 `author_beodeul_town`, 던전·들판 `author_dungeon`(장치 없음), 실내 `build_hand_interior_room`.
   세계 문을 떼었다 걸어 닿는 칸에 다시 놓고, 다른 맵에서 들어오는 문의 도착 칸을 같은 커밋에서 맞춘다(`repairWorldTransfers`).
2. 맵 담당은 지어진 맵에 사람·이벤트·끝 지점만 놓는다(`FIRST_MVP_PREBUILT_TOOLS` — 생성기·지역 장소가 없어 새 맵을 못 만든다).
   반납 전 자기 맵 검사(`mvpBuilderProblems`)가 걸리면 같은 담당에게 바로 한 번 더 맡긴다. 처음 finish 전에는 끝난 맵에 보강 배정을 받지 않는다.
3. finish 의 첫 MVP 관문(`checkTeamMvp`)은 못 닿는 끝 지점 이벤트를 걸어 닿는 칸으로 옮기고, 맵에 묶인 문제는 팀장을 거치지 않고 그 맵 담당에게 바로 맡긴다(한 번).
   통과하면 읽기 전용 최종 검토는 건너뛰고, 답 끝에 첫 판 안내와 «다음에 해 볼 것»(`src/ai/nextSteps.ts`)을 붙인다. 제목은 팀장이 `set_title_screen` 으로 짓는다.
측정·간트: http://mdc2:18301/team-mvp-revive-r3.html

이 패널의 평범한 요청 턴(`plainPiTurn` → `runPiCommand`)이
의도 분류·계획 턴·조화 검수를 건너뛰고 워커의 `runAssistantV2` 로 간다(동사 8개, 결정론 빌더, 독립 비평가).
맵 소유권·맵별 대기열·체크포인트·되돌리기·정본 저장·시공 재생은 v1 과 같은 실행기를 지난다. 팀·목표·다듬기 모드는 v1 그대로.
설계·한계·v1 비교: `openwiki/assistant-v2.md`.

## 로컬 에이전트 CLI 엔진 — `local-cli:claude|codex|gemini` (2026-10-20, opt-in)

방향: 조수 LLM 루프를 우리가 구독 OAuth 로 중계하지 않는다. 사용자가 직접 로그인한 순정 `claude -p` · `codex exec` · `gemini` 가 돈다.
키·토큰은 읽지도 옮기지도 않는다(로그인 여부만 각 CLI 의 상태 명령으로). 설계 그림: `http://mdc-server:18301/assistant-local-agent-1.html`.
기본 엔진은 아직 기존 Pi 엔진이다(D1: 동등성 입증 뒤 기본 전환, D2: 그때 Google 로그인 Argon 경로 제거).

- **한 런타임, 두 운전기.** `runPiAgent`(scripts/lib/piAgentRuntime.ts)가 `PiLoopDriver{subscribe,prompt,steer,abort}` 하나로 Pi `Agent` 또는
  `createLocalCliLoop`(scripts/lib/localCliAgent/localCliLoop.ts)를 끼운다. 그래서 도구 표면·실시간 체크포인트·참고문서/칩셋 관문·spatialProof·
  map_delta·반복 차단·완료 검사·팀 모드(runPiTeam→runPiAgent)·맵 소유권 잠금·병합이 **같은 코드**다. 따로 옮긴 사본이 없다.
- CLI 루프는 코어 사건 모양을 흉내 낸다(turn_start · tool_execution_start/end · message_end · thinking_delta). 도구는 실행마다 뜨는
  루프백 MCP 서버(mcpHttpServer.ts: 127.0.0.1, 실행별 Bearer, Origin 거절, `tools/list_changed` 를 GET SSE 로 알림)로만 노출한다.
- 잠금(D3): claude `--tools "" --strict-mcp-config --allowedTools mcp__oprn --permission-mode dontAsk --no-session-persistence
  --disable-slash-commands --settings {"disableAllHooks":true} --system-prompt-file`; codex `exec --json --ignore-user-config --ignore-rules
  -s read-only approval never` + 셸·웹·플러그인·하위 에이전트 등 `--disable`(`code_mode_host` 는 끄면 MCP 가 죽는다); gemini 는 시스템 설정
  덮기(`GEMINI_CLI_SYSTEM_SETTINGS_PATH`)로 내장 도구·훅을 빼고 `GEMINI_SYSTEM_MD` 로 지시문을 바꾼다. 셋 다 빈 임시 cwd.
- **관문은 «CLI 가 모델에 넘겼다고 말한 것»만 인정한다.** claude·codex 는 stream 의 도구 결과 원문(delivered)을, gemini 는 원문을 안 주므로
  `acknowledged` 를 우리가 돌려준 결과와 짝짓는다. 함정(실측): Claude Code 는 긴 변 2000px 초과 그림을 스스로 줄여 다시 인코딩한다 —
  2304×288 농장 아틀라스가 바이트 불일치로 영영 「이미지 전달 필요」였다. 글이 같고 그림 수가 같은 결과면 우리 원본으로 되돌려 인정한다.
- 보조 호출(의도 선언·이벤트 도우미·시각 검토)도 CLI 로 간다(`completeProvider` local-cli 분기). 그림은 실제 그림으로 싣는다(claude stream-json
  image 블록, codex `-i`). gemini 비대화 모드는 그림을 못 실어 그림 검토를 거절한다(그림 없이 「봤다」 금지). 고치기 전엔 검토자가 「이미지 생략」을 받았다.
- codex 함정: `Reconnecting... n/5 (high demand)` error 줄은 알림이지 실패가 아니다. 「model is at capacity」는 같은 대화를 이어 다시 보낸다(도구를
  이미 불렀으면 처음부터 다시 시키지 않는다).
- **`local-cli:agy` — Google 구독(Gemini 4 Argon/Neon) 공식 ACP 브리지 (2026-11-28, 멀티 모델 구독 2단계).** 구현 `scripts/lib/localCliAgent/agy.ts`.
  `agy acp --stdio --include-default-customizations=false --process-per-session` 를 JSON-RPC 2.0 으로 구동한다(토큰 추출·직접 호출 없음, 사용자가
  `agy acp --login` 으로 로그인한 상태만 쓴다). **`--dangerously-skip-permissions` 는 쓰지 않는다** — `session/request_permission` 은 **실패 시 닫힘**: agy 가 알려 준 서버 식별(`serverName`)이 `oprn` 이거나 도구 이름이 `oprn`/`mcp__oprn__` 으로 «시작» 할 때만 허용한다(`kind:"mcp"`·이름 중간의 `oprn` 은 불허). 도구를 연결하지 않은 보조 `complete` 는 어떤 도구 권한도 허용하지 않는다. `--process-per-session` 은 클라이언트가 넘긴 HTTP MCP 서버가 세션마다 격리되게 하는 공식 요구 플래그.
  - 한도 소진은 `stopReason:"end_turn"` + 단독 경고 배너(`⚠ Individual quota reached. Resets in …`)로 온다 → `parseAgyQuotaWarning` 이 짧은 단독 배너만
    잡아 429 로 바꿔 다중 구독 자동 전환이 다음 구독으로 넘어가게 한다. 답변 본문 속 같은 문구는 오탐하지 않는다. `end_turn` 이 아닌 stopReason(cancelled·refusal)은 실패다.
  - 모든 제어 호출에 25초, `session/prompt` 에 900초 타임아웃(초과 시 자식 종료). stdout/stderr/stdin 은 UTF-8 고정·EPIPE 리스너(한글이 청크 경계에서 깨지지 않게).
    재시도 때는 이전 시도 부분 출력을 지운다. 도구는 «시작한 때» 센다(`createAgyUpdateHandler`) — 한 번이라도 시작했으면 일시 오류 재시도를 하지 않는다(쓰기 중복 방지). resume/load 시간 초과로 프로세스가 죽었으면 새 프로세스로 `session/new` 를 보낸다. Windows `.cmd` 셔임은 `killProcessTree`(process.ts, `taskkill /T /F`)로 나무째 끝낸다. ACP 줄이 객체가 아니면(`null` 등) 건너뛴다. 이어가기는 `initialize` 가 `resume` 능력을 알리면 `session/resume`, 아니면 `session/load`(재전송되는 과거 대화는 억제).
  - 감지(`detect`)는 `runShortAsync`(process.ts, 이벤트 루프를 막지 않음)로 `--version`·`models` 를 본다. 모델 목록이 있고 **조회가 정상 종료(`ok`)했을 때만** «연결됨», 한 줄만 찍고 시간 초과·비정상 종료하면 «확인 실패»(자동 설정이 멀쩡한 다른 CLI 대신 agy 를 고르지 않게). 모델 계열은 접두 일치가 아니라 «알려진 강도 접미사만 뗀 ID» 로 맞춘다(`…-preview-high` 는 Argon 이 아니다). 목록이 없으면 «확인 실패»(로그인 필요 문구가
    있을 때만 «로그인 필요»). 청구 구분은 `inferAgyBilling`(API 키 환경 변수가 있으면 api, 구독 전용 카탈로그면 subscription, 애매하면 unknown). 역할 기본값은 감지된 목록에서 고른다.
  - 자동 추천 순서 `LOCAL_CLI_DEFAULT_ORDER` = codex → claude → **agy** → gemini. 에디터의 세 제공자 UI(`aiThreeProviders.ts`)는 local-cli 경로에서 `xhigh` 강도 칸을 숨긴다(agy 변형은 low~high).
  - 시험 `test/agyAcpAdapter.test.ts`(가짜 `agy` 바이너리로 핸드셰이크·모델 선택·권한 허용/거절·refusal) · `test/localCli.test.ts`.
- 비용(D8): 차례마다 「이번 차례 · …」, 대화창 하단에 「N턴 · M토큰 · 구독 한도 사용(청구 아님) · 환산 $x」. claude 만 환산 $ 를 준다.
- 토큰: 도구는 전체 목록(404개·스키마 약 79만 자)을 싣지 않는다 — 기존 의도 라우팅이 고른 첫 묶음(실측 11~38개·1.3만~5.7만 자)에
  `find_tools` 수확 → `tools/list_changed`. 참고 그림은 한 실행에 한 번만(이미 인정된 그림은 다시 안 싣는다), 1568px 초과는 «손실 없을 때만» 정수
  배율로 줄인다(번들 953장 중 3장). 비용의 대부분은 관문이 요구하는 참고문서 글(버들항 한 용도 약 15만 자)이고 캐시 읽기다 — 관문은 줄이지 않는다.
- 설정 API(첫 화면 설정 화면이 그린다): 동반 `GET /v1/local-agents[?fresh=1]` → `{clis, recommended}`(상태 «연결됨/로그인 필요/설치 필요/확인 실패»,
  설치·로그인 안내 문구, 모델 목록, 역할별 기본 모델), `POST /v1/local-agents/health {cli}`(워커는 `{cli}`·옛 `{id}` 둘 다 읽는다 —
  2026-10-21 까지 `{id}` 만 읽어 「연결 시험」이 Codex(ChatGPT) 포함 모든 CLI 에서 매번 400 이었다. 재현 `node scripts/qa/chatgpt-connection-repro.mjs`). 선택 저장은 localStorage `oprn:assistant-engine`
  (`src/ai/localCliEngine.ts`), `loadAiConfig` 가 `applyAssistantEngine` 으로 덮는다. 개발 중 강제 선택: 그 키에 `{"kind":"local-cli","cli":"claude"}`.
- 첫 화면 설정의 Codex 카드·현재 모델·로그인 상태와 편집기 설정의 ChatGPT 계정은 상단 칩의
  `getAiConnectionStatus()`를 읽는다. ChatGPT OAuth로 연결하면 CLI 설치 없이 Codex 카드에 연결 상태와
  현재 모델이 표시된다. 응답 본문을 포함해 `/auth/status`는 동반 서비스 공통 한도인 6초, CLI 감지는 8초까지 기다린다.
  확인에 실패하면 「다시 시도」로 같은 요청을 보낸다. 설정을 닫으면 그 창의 상태 조회와 로그인 폴링을 정리한다.
- 검증: 헤드리스 `bun scripts/spike/claude-cli-turn.mts --cli claude|codex`(SQLite 저장·재로드, `verify-shots/assistant-claude-p/<cli>/`),
  gemini 는 미로그인이라 녹화 스트림 재생 `scripts/spike/gemini-replay.mts`. 실제 입력창 경로는 하네스에 엔진 설정 파일을 준다:
  `--ai-config harness-data/assistant-capability/ai-configs/local-claude.json`(space-craft·assistant-capability 공용, editorDriver 가 엔진 칸을 심는다).
- 실제 입력창 결과(2026-10-20, `verify-shots/assistant-claude-p/editor-e2e/summary.json`): claude CLI(sonnet) 농장 마을 2회·서재 2회 모두 저장·재로드 일치,
  45~122초·$0.22~0.53(구독 환산), 첫 도구 목록 38~50개·4.9만~5.7만 자(전체 목록 79만 자의 6~7%). 이벤트(reward-once) 실행·요구·보존·저장 통과,
  플레이에서 보상 1회·재대화·재입장 무보상 통과(맵 나가기 두 항목 실패는 기존 하네스 경합이다: `dir:null` 뒤에도 한 걸음 더 가 x=1 에서 조사한다. 조수가 아무것도 안 바꾼 Pi 실행 저장본도 같은 x=1 로 실패, 같은 사건 정답본은 통과 — 엔진·이번 변경 무관).
  같은 날 Pi 기준선은 Argon 이 응답하지 않아 막혔고(의도 선언 실패), gpt-6.1-sol Pi 는 서재 212초·98만 토큰, 농장은 서버 과부하로 끝, 이벤트는 240초 초과.
  codex CLI 는 차례 자체는 끝냈으나(서재 완성·배치 품질 통과) 뒤이은 시각 검토가 느려 하네스 900초 안에 한가해지지 않았다 — codex 는 오늘 용량 거절이 잦았다.

## 조수 「턴 사이 기록」 (2026-10-05)

사용자 요청: 「각 턴 사이의 로그만 읽고 싶다」. 조수 툴바인 「표시·실행 기록」 안에 접이식 「턴 사이 기록」을
둔다(툴바 행 자체는 flex 한 줄이라 행 **밖**에 — 안에 넣으면 한 글자 폭으로 눌린다).
**턴 «안» 기록과 턴 «밖» 기록을 가른다** — 앞은 실행 기록(activityTrace, 도구·단계)이며 작업 창 레일
「로그」(`aiWorkspaceLogs.ts`)의 추출 대상이고, 뒤는 사람이 조수 표면에서 누른 프론트 동작(`uiEventLog`,
이 브라우저 링 최대 300건)이다.

- `src/editor/panels/aiBetweenTurnLogRows.ts`(순수) — 표면·동작 이름을 한국어로 옮기고, 최신순 정렬,
  검색(사람이 읽는 이름 + 원문 testid), `detail` 한 줄화(200자에서 자르고 자른 사실을 적는다),
  클립보드 내보내기 문장을 만든다. 이 모듈은 `src/i18n` 스캔 밖이라 문구를 코드 리터럴로 두고
  카탈로그(en/ja/zh)에 같은 변경에서 함께 넣었다.
- `src/editor/panels/aiBetweenTurnLog.ts`(표면) — 열 때 목록을 그리고, 검색·복사·새로 고침·지우기·더 보기.
  「지우기」는 `clearAiUiEvents()`를 부르므로 **이 브라우저의 기록만** 비운다. 스타일은 `26-activity-levels.css`의
  기존 클래스(`ai-activity-history`·`ai-activity-view`·`ai-activity-filters`·`ai-activity-entry`)만 재사용해
  CSS 게이트에 새 클래스를 늘리지 않았다.
- 왜 별도 표면인가: uiEventLog 는 2026-08-30 부터 모든 프론트 액션을 남기고 있었지만, 꺼내 볼 화면이 없었다 —
  보이는 곳은 턴 구간으로 잘려 턴 활동 행에 실린 사본(`takeAiUiEventsSince`)뿐이었다.
- 계약: betweenTurnLog 계약(문장·행·표면) · 브라우저 `scripts/qa/ai-between-turn-log.mjs`(실제 편집기,
  시드 링 + 실제 클릭) — 근거는 `verify-shots/ai-between-turn-log/`. 라이브 모델 호출·원격 쓰기는 하지 않는다.
- 이 QA 는 호스트 네트워크에서 Chromium 이 `ERR_NETWORK_CHANGED` 로 빈 화면만 그리는 실측이 있어(2026-10-05),
  사설 네트워크 네임스페이스에서 돌렸다 — 편집기 부팅 34%에서 멈추던 것이 정상 부팅(약 35초)으로 바뀌었고
  검사 15/15 가 통과했다. 「표시·실행 기록」 행은 유휴·빈 패널에서 `is-assistant-idle` 로 숨으므로(형제
  「실행 기록」과 같은 기존 규칙), QA 는 그 클래스만 걷어내고 `open` 을 세운 뒤 확인한다.



## 조수 출하 기본 (2026-11-28, GPT-6.2 Sol · high)

**조수 출하 기본 = ChatGPT · GPT-6.2 Sol · high (오너 결정 2026-11-28: 「기본 출하 모델을 GPT Sol 6.2 high 로 바꿔라」).** 새 설치(저장된 설정 없음)와 첫 실행 마법사의 첫 순위가 모두 ChatGPT 다. ChatGPT 로 도는 모든 길(Codex CLI 구독 · 편집기 안 ChatGPT 로그인)에서 계획·실행(deep)·시각·작문·시공(build)·감독(ultrabrain)과 곁 호출(화면 검수·검토자)이 **`gpt-6.2-sol` · `high` 한 모델**이다(`src/ai/chatgptDefault.ts`). 단, 사용자가 자율성 다이얼을 「빠르게」(`low`)로 내렸거나 선택 영역 직행(`fastApplyTurn`)·소규모 편집/오디오(`smallEdit`)인 경우 `resolveChatGptRunEffort` 가 직접 고르지 않은 강도를 레시피 `low` · 일반 영역/소규모 편집 `medium` 으로 낮춰 불필요한 장고를 줄인다(전체 게임·장소 신설은 `high` 그대로). 또한 조수 v2 에서 게임 전체 제작(`buildsWholeGame`)이 아닌 일반 요청(`directV2Turn`)은 `todo` 직렬 루프와 `v2.advisor` 별도 감리 왕복을 생략하고 결정론적 관문(`v2GateProblems`) 실패 시에만 최대 1회 보정한다(`OPRN_V2_ADVISOR=1` 로만 별도 검토자 활성). 제공자 목록의 첫 항목(= `RECOMMENDED_OH_MY_PI_PROVIDER`)도 ChatGPT(`openai-codex`), 둘째가 Claude 다. Claude·Google·그 밖의 제공자는 그대로 고를 수 있고, 이미 저장된 설정은 옮기지 않는다. 그림 만들기도 ChatGPT 뿐이다(오너 결정 2026-11-19).

**모델 목록은 서버에서 받는다 — GPT·Claude 만 (2026-11-28, Google 은 제외).** 코드에 박힌 목록(`aiThreeProviders.ts` `FAMILY_META.models`, `modelCatalog.ts` `PROVIDER_MODELS`)은 «권장 프리셋» 이고, 설정 화면의 모델 선택은 그 뒤에 **제공자가 지금 내주는 새 모델**을 덧붙인다(프리셋 순서·기본값·첫 실행 선택은 그대로). 흐름: 동반 서비스 `GET /v1/models?family=gpt|claude[&fresh=1]`(`ohMyPiHttp.mjs` → 어댑터 `listModels` → `scripts/lib/liveModelList.ts`) → 편집기 `src/ai/liveModelCatalog.ts`(메모리 + localStorage `oprn:ai:live-models:v1`, 6시간 안이면 다시 받지 않음, 실패 뒤 자동 재시도 60초 백오프, 실패해도 마지막 성공 목록 유지) → `modelCatalog.registerLiveModelIds`(둘째 그룹 «서버에서 받은 새 모델» · 직접 입력 검증 통과, `latestModelsFor`·기본 모델은 프리셋 첫 그룹만). 해석기는 `src/ai/liveModels.ts`.
- GPT: ChatGPT 로그인 토큰으로 Codex 백엔드 `GET chatgpt.com/backend-api/codex/models?client_version=<OPRN_CODEX_CLIENT_VERSION>`. `visibility:"hide"`(gpt-reserve·codex-auto-review)·`supported_in_api:false` 는 빼고 서버 `priority` 순. client_version 이 낮으면 새 모델이 목록에 없다(`codexClientVersion.ts`) — 목록에 있으면 그 버전으로 부를 수 있다.
- Claude: Anthropic `GET /v1/models?limit=1000`(기본 쪽수가 20 이라 limit 필수, `has_more` 는 이어 받음). 자격은 ① 사용자가 연결한 `api.anthropic.com` API 키 엔드포인트 ② `anthropic` 제공자 키(환경 변수는 «환경 변수 읽기» 에 동의한 경우만). **Claude Code 구독 로그인만 있는 PC 는 목록을 읽을 수 없다**(그 CLI 의 토큰은 보지 않는다) — 그때는 프리셋 그대로이고 화면에 이유를 적는다.
- 못 받아도 HTTP 200 + `{ok:false, reason}` 이다(설정 화면이 프리셋으로 물러남). 성공 목록은 호스트에서 10분 캐시.
- 서버 목록으로 고른 새 모델은 번들 카탈로그에 없어도 `resolveOhMyPiModel` 이 같은 계열 기준 모델(`gpt-6.2-sol`·`claude-sonnet-5-5`…)에 **ID 만 덮어** 부른다(`gpt-*`/`claude-*` 만, 다른 모델로 바꿔 부르지 않는다 — 서버가 거절하면 그 거절이 그대로 간다).
- 계약 시험: `test/liveModels.test.ts`, `test/aiThreeProviders.test.ts`, `test/ohMyPiHttp.node.test.mjs`, `test/ohMyPiComplete.bun.test.ts`.
**지난 출하 기본(이력) = Claude · Sonnet 5.5 · high (오너 결정 2026-11-23, 2026-11-28 에 GPT-6.2 Sol · high 로 바뀜).** Claude 로 도는 길의 기본은 지금도 `claude-sonnet-5-5` · `high` 한 모델이다(`src/ai/claudeDefault.ts`). 그 전 출하 기본은 ChatGPT · GPT-6.2 Sol · medium(2026-11-19), Claude · Opus 5.5 · medium(2026-11-16), Google · Gemini 4 Argon · medium(2026-10-14)이었다. Terra 로는 게임을 못 만든다는 결정에 따라, 저장된 Terra 제작 역할과 Codex 엔진 선택도 읽을 때 Sol 로 올린다. medium 이상의 저장 강도는 유지한다.

| 들어가는 길 | 기본이 풀리는 값 | 정하는 곳 |
|---|---|---|
| 새 설치(저장 없음) | `openai-codex` / `gpt-6.2-sol` / high — 모든 역할·감독. 도트 칸은 계획 모델을 따른다. 그림 만들기(`imageProviderId`)도 ChatGPT | `defaultAiConfig()` · `RECOMMENDED_OH_MY_PI_PROVIDER` = openai-codex(제공자 목록 첫 항목) |
| 새 설치 + ChatGPT 구독(Codex CLI) 또는 로그인 | 엔진 `local-cli:codex` 또는 `openai-codex` · `gpt-6.2-sol` 하나 · high, 팀장 없음 | 첫 실행 마법사 `teamPlan.ts buildTeamPlan`(ChatGPT 구독·로그인을 Claude 보다 먼저 Sol 혼자) · 후보 카드 순서 `planDefaults.ts planCandidates` = ChatGPT → Claude 구독 → Gemini/Google · 자동 추천 `registry.ts LOCAL_CLI_DEFAULT_ORDER` = codex → claude → agy → gemini → `applyTeamPlan` · `configForPlanAccount`(강도 = `ASSISTANT_CHATGPT_EFFORT`) |
| 새 설치 + Claude Code CLI 구독(ChatGPT 없을 때, 또는 설정에서 Claude 고름) | 엔진 `local-cli:claude` · `claude-sonnet-5-5` 하나 · high, 팀장 없음 | `planDefaults.ts` · `applyTeamPlan`(Claude CLI 강도 = `ASSISTANT_CLAUDE_EFFORT`) · `LOCAL_CLI_DEFAULT_MODELS.claude` |
| Anthropic 키(`ANTHROPIC_API_KEY`) | 입양한 엔드포인트 `openai-compat:…` / `claude-sonnet-5-5` — 모든 역할·감독 | `keyRouteAdoptModel("claude")` = sonnet, `providerSelection.ts`. 이 길은 추론 강도를 보내지 않는다(`KEY_ROUTES.claude.reasoningMode = none`) |
| 편집기 안 Claude 계정(설정에서 Claude 를 고름) | `anthropic` / `claude-sonnet-5-5` / high — 모든 역할·감독 | `modelPresets.ts`(anthropic 두 티어 모두 Sonnet) + `providerSelection.ts`(조수 기본 모델 칸은 역할·감독 모두 `CLAUDE_DEFAULT_EFFORT`) |
| Google 만 | 지난 기본 그대로: `gemini-4-argon` medium · 감독 high | 마법사 → `configForProviderSelection` |
| 저장된 설정이 있음 | Terra 제작 역할은 Sol 로 읽는다 | `loadAiConfig` · `loadAssistantEngine` |

**소급(PR #2535 와 같은 규칙 — 저장값이 옛 기본과 똑같을 때만, 읽을 때 올리고 디스크에는 쓰지 않는다):** ① 엔진 선택이 표식 버전보다 새로 바뀐 옛 Claude 구독 기본과 똑같으면 Sonnet 5.5 · high 하나로 읽는다 — 표식 없음(1)은 Haiku 워커 + Opus 팀장 · medium · `teamLead`, 표식 2 는 Opus 5.5 하나 · medium
(`localCliEngine.ts promoteLegacyEngineDefault`. 저장은 `policyVersion: 3` 을 찍으므로 그 뒤에 사람이 다시 고른 Opus·나누기는 그대로다) ② Claude 계정을 골랐을 때 제품이 채운 Haiku 칸(직접 고른 표시가 없는 칸)은 조수 기본(Sonnet 5.5)으로 읽는다
(`llmClient.ts promoteLegacyClaudeWorker`). 강도는 저장된 대로 둔다. 사람이 고른 Haiku·Sonnet, 한 칸이라도 고친 엔진 선택, Google·ChatGPT 설정은 건드리지 않는다. 계약 aiDefaultClaudeSonnetHigh 계약 · aiDefaultModelForced 계약.
옛 저장값(제공자 없는 blob)을 읽는 기본 제공자는 여전히 Google 이다(`DEFAULT_OH_MY_PI_PROVIDER`, `DEFAULT_MODEL = gemini-4-argon`) — 제공자 목록 순서가 아니라 이 상수가 정한다.
저장된 설정이 없는 Google·ChatGPT 사용자(Claude 를 쓸 수 없는 사람)는 공장 기본(Claude)이 연결돼 있지 않으므로 첫 실행 마법사를 한 번 거쳐 그 계정의 기본으로 맞춰진다. 연결된 계정이나 남은 한도를 보고 기본을 고르는 로직은 두지 않는다 — 공장 기본은 늘 Claude 한 값이다.

**지난 기본(이력) = Google · Gemini 4 Argon · medium (사용자 결정 2026-10-14, PR #2535).** 그때 새로 설정하는 사용자의 `defaultAiConfig()` 는 계획·실행(deep)·시각·작문·시공(build) 다섯 슬롯을
전부 `google-antigravity` / `gemini-4-argon` / `medium` 으로 두었다(감독 ultrabrain 검수만 `high`). `RECOMMENDED_OH_MY_PI_PROVIDER` 는 Google 이었고 제공자 목록도 Google 이 맨 앞이었다.
설정 모달 「역할별 모델 직접 지정」에서 모델과 추론 강도를 슬롯마다 바꿀 수 있다. **이미 저장된 설정은 그대로 읽는다** — Google 계정의 옛 공장 기본(3.7/3.8-flash)만 Argon 으로 소급되고,
사용자가 고른 ChatGPT(gpt-6.1-sol)와 직접 지정한 슬롯은 건드리지 않는다. ChatGPT 로 바꾸면 시공·작문은 여전히 Argon medium 이다. Argon 을 직접 심는 실조수 시험 스크립트(`scripts/qa/*live*`·`assistant-*`)는 그대로 Argon 으로 돈다.

## 리치 문서(`present_doc`) · 완성도 검사 · 타일셋 검토 위저드

- **AI 리치 문서 (`present_doc`, core 도메인):** AI가 시각 자료가 필요한 설명(스토리 구조·타일 문법·비교 등)을 하이브리드 블록 문서(`markdown`, `table`, `sheetMap`, `tileBlockCard`, `paintDemo`, sandbox `html`)로 생성한다. 구조화 블록은 로드된 타일셋(`tilesetImageUrl`)에서 직접 그려 base64 비용을 없앤다. 채팅 말풍선 인라인 렌더(`aiChatPanel.ts` → `aiConversationLog.ts` → `src/editor/panels/aiDocRenderers.ts`)와 `project.aiDocuments[]` 영속(`list_ai_docs`)을 지원한다. 구현: `src/editor/tools/aiDocTools.ts`, `src/editor/panels/aiDocRenderers.ts`.
- **제안 완성도 검사 (`src/ai/proposalCompleteness.ts`):** `proposalCompletenessWarnings` 가 선택된 BuildSpec 및 호출 결과의 배치·보존 계약을 검증해 미달 시 자동 완료·적용 전 경고를 낸다.
- **타일셋 검토 위저드 (`src/editor/panels/tilesetReviewWizard.ts`):** `tilesetReaudit.ts` · `palettePresetEditor.ts` 와 함께 신뢰도 < 1 타일을 정렬하고 통행/역할/그룹 오버레이와 3단계 위저드(`analyze → questions → summary`) 확인·승인을 제공한다.
- **핵심 패널 경계:** `src/editor/panels/aiChatPanel.ts` (대화·스레드·도구 상태), `src/editor/panels/aiComposer.ts` (입력창·작업 설정 팝오버), `src/editor/panels/aiStudioShell.ts` (스튜디오 셸), `src/ai/assistantSession.ts` (세션 계약 및 영역/보조 경로).


## AI 존재감 — 지도 이름표 · 상태 줄 · 받은함 (2026-10-07)

문제: 조수가 「실행 중」이어도 지도(개발자의 눈이 있는 곳)엔 흔적이 없고, 진행·결과·검토가 오른쪽 패널 한 곳에 층층이 쌓여
「지금 뭐 하나 / 어디를 봐야 하나 / 내가 뭘 해야 하나」가 안 보였다. 원칙: **눈은 지도 하나에, 사람이 필요하면 지도 쪽에서 신호가 먼저 튄다.**

- **단일 원천** `src/editor/panels/aiPresence.ts` — 팀 보드(`publishTeamActivity`)와 영역 작업(`REGION_TASK_STATUS_EVENT`)을
  `Presence[]` 로 합친다. 새 관측을 만들지 않고 기존 `teamObservation` 을 사람 말로만 바꾼다. 상태 6종:
  대기 · 일하는 중 · 내 차례(검토 대기) · 초안 완료 · 적용됨 · 실패. 「모델 응답 대기」는 「생각 중」으로(`aiTeamObservation.ts` 원문도 바꿨다).
  `source: "chat" | "region"` — 드래그로 시킨 영역 일은 대화 일과 **다른 스레드**로 돌고 상태 줄에도 별도 칩이다.
- **지도 위 이름표** `src/editor/aiMapPresence.ts` — `.phaser-container` 위 DOM 오버레이. 영역은 영역 작업이면 사용자가 드래그한 사각형,
  대화 일이면 그 맵의 고스트 초안 바운딩 박스(맵당 조수 한 명 규칙 → 그 맵에 **쓰는** 조수 한 명에게만, 검수는 이름표만).
  좌표는 `resolveRegionClientRect`. 팬·줌은 EditScene 의 `repositionAiMapPresence()`, 도크 열림 같은 레이아웃 변화는 이름표가 떠 있는 동안
  rAF 대조(`writeIfChanged`)로 따라간다(실측: 훅만으로는 도크를 열 때 상자가 옛 자리에 남았다).
  이름표(`.ai-map-region-tag`, `<button>`)는 클릭할 수 있으며 `aiPresencePopover.ts` 의 공용 `.ai-status-pop`(임무·지금 하는 일과 실행 도구/인자·조수 메모·턴/도구/오류/최근 활동 요약·단계별 펼침 및 「자세히」 전환·다음 예정 할 일·작업 그림·조수 상세/멈춤)을
  지도 위 그 자리에 열어 준다(2026-11-28: 오른쪽 도크가 열려 상태 줄이 접힌 상태에서도 드래그 「#N 시공 · …」 배지를 눌러 진행 과정을 본다).
- **상태 줄** `src/editor/panels/aiStatusBar.ts` — 2026-11-28(#5328 우측 팀 날개 통합 + 지도 위 시공 배지 클릭 팝오버)부터 하단 상태 줄을 화면에 노출하지 않고 DOM(`ai-status-bar`·`ai-status-stop`, i18n/e2e 계약)만 `hidden` 상태로 유지한다. 작업 상세는 지도 위 `#N 시공 · …` 배지와 우측 도크·작업 목록이 맡는다.
  적용됨만 남으면 6초 뒤 물러난다. 색 번호(`data-tone`)는 이름표·칩이 같다.
- **받은함** `src/editor/panels/aiInbox.ts` — 도크 맨 위. 검토 대기(적용/변경 보기/버리기 = `currentTeamReviewActions` 와 **같은 클로저**)와 실패만. 비면 숨는다.
  `aiWorkspace.ts` 가 마운트하고, 대화 화면에서는 「조수 N / 대화」 탭을 숨긴다(조수 상세는 팝오버의 「조수 상세」 → `oprn:ai-open-team`).
- **여러 맵 · 여러 조수 (2026-10-07 후속)**: 다른 맵에서 같이 도는 실행(`background: true`, 맵별 대기열)은 팀 활동 버스에 게시하지 않아
  처음 구현에서는 존재감에 안 잡혔다. 이제 `aiChatPanel` 이 `onActivity` 보드를 `reportBackgroundBoard(ticketId, board)` 로 올리고,
  `aiPresence` 가 `mapRunQueue().tickets()` + 그 보드를 `source: "background"` Presence 로 합친다(앞 턴 표 `foreground` 는 중복이라 뺀다).
  대기 중이면 「같은 맵 N번째로 기다리는 중 / 팀 작업이 끝나길 / 동시에 도는 작업이 많아」 를 보여 준다. 색은 표면 전체에서 겹치지 않게 순번(`tone`).
  상태 줄은 칩 4개까지(필요한 것 먼저), 나머지는 「+N 더 보기」 → 맵별로 묶은 목록 팝오버(내 차례 맵 → 지금 보는 맵 → 나머지). 맵이 둘 이상이면 칩에 맵 이름이 붙고,
  지금 보는 맵이 아닌 칩은 점선. 「멈춤」은 전체(`stopAllPresences`), 팝오버의 멈춤은 그 실행만(`stopPresence`). 받은함은 다른 맵 검토를
  「검토하기」로 해당 실행 카드(`.ai-map-run-card[data-ticket-id]`)에 데려가고, 실패는 「확인했어요」로 치운다(`dismissPresence`).
  증거: `scripts/qa/ai-presence-multimap.mjs`(6맵·7실행, 실제 대기열에 표를 올려 재생). 부하 높은 박스에서는 `unshare -rn` 로 dev 서버와 크로미움을 같이 띄운다.
- **옵션 정리 1차 (2026-10-08)**: 전수 조사(조작 약 235개·중복 묶음 11)에서 가장 가벼운 것부터. 「⋯」 메뉴(컴포저)는 자주 쓰는 `감독 지침 · 설정 · 완료 기준 다시 보기`만 펴 두고
  나머지(맥락 압축·저작 모달 5·설정집 정리·진단 보고서·사용 로그·전체 기록·도구 목록)는 「고급·진단」 `<details>` 한 칸으로 접는다(`createAiActionMenuItems` 가 `primary`/`advanced` 를 따로 돌려준다.
  숨은 헤더 메뉴는 옛 순서 `items` 유지). 저작 모달 5줄에 똑같이 붙던 「도구 350」 메타를 뺐다. 컴포저 「작업 설정」의 행 제목 「빠른 배치」를 「바로 깔기」로 통일.
  **코드와 위키가 다르던 곳(조사 결과)**: 모델 칩은 만들기만 하고 어디에도 붙지 않는다(`aiComposer.ts` 401-415), 「추천」 팝오버는 여는 곳이 없다, `aiStartScreenCards.ts` 카드 빌더 4종은 소비처가 없다,
  헤더 `moreWrap` 메뉴는 `hidden`+`inert` 툴바 안이라 안 보인다. 이 죽은 것들은 아직 지우지 않았다(다음 단계). 증거 `scripts/qa/ai-options-menu.mjs` → `verify-shots/ai-presence/11·12*.png`.
- 걷어낸 것: 조수 상세 안의 두 번째 「작업 표시」 컨트롤(위쪽 것과 같은 개인 설정이라 중복).
- 스타일 `tabs-b-assistant-panel/34-ai-presence.css`, 번역 `catalogs/{en,ja,zh}.json`(새 문구만).
- 증거: `scripts/qa/ai-presence-states.mjs` → `verify-shots/ai-presence/`. 실제 편집기에 **실제 팀 보드 상태·고스트 diff 를 먹이는 재생**이며
  모델 호출·SQLite 저장 검수가 아니다. 이 세션에서 gates·vitest·전체 typecheck 는 돌리지 않았다(aiTeamObservation 계약 문자열만 맞춤).
- 아직 안 한 것: 질문(ask) 카드를 받은함으로 옮기기, 팀 레일·크게 보기·스튜디오 보드 정리, 「작업 표시」 4단계 설정 제거, 카메라 따라가기 토글.

## B안 1단계 — 진행·확인·실패는 대화 속 카드 하나 (2026-10-15)

설계서: 「AI 조수 UI 복잡도 적대적 QA 1차」(추천 B 중 1단계). 같은 일을 8곳이 알리던 것을 줄였다. 측정은 같은 모의 서버 harness 로 전/후 같은 시나리오·크기에서 했다
(모델 호출 없음, 상태 재현). 계약은 바뀌지 않았다 — 맵당 조수 한 명·대기열·체크포인트·묶음별 확정은 손대지 않았고 표시 층만 접었다.

- **「대화 카드가 맡는가」 판정 = `aiPresence.conversationCardCovers(presences)`**: 오른쪽 도크가 열려 있고(`body.ai-dock-collapsed` 없음, `body.ai-studio-open` 없음) 일이 **정확히 하나**이고 `source: "chat"` 이면 true(2단계 보정, 아래 「B안 1단계 보정」 참고: 처음엔 「전부 chat」이었다).
  `aiChatPanel.applyCollapsed` 가 body 클래스 `ai-dock-collapsed` 를 알림(`oprn:ai-panel-collapse`) 직전에 맞춘다. 영역 작업·다른 맵 작업이 섞이거나 도크가 접히면 false → 아래 표면이 그대로 나온다.
  - 지도 아래 상태 줄(`aiStatusBar`): true 면 접힘. 접힌 도크의 유일한 창구는 그대로다.
  - 받은함(`aiInbox`): 대화창 앞 턴(`chat`)의 검토·실패 카드는 더 만들지 않는다(대화 안 변경안 카드·오류 카드가 같은 버튼·원인을 갖는다). 다른 맵·영역 작업만 받은함에 남는다.
  - 지도 이름표(`aiMapPresence`): 실패는 이름표를 달지 않는다(covered 일 때). 검토·초안 상자와 이름표 글자는 **도크 상태와 무관하게 늘 보인다** — 영역을 모르는 구석 이름표만 `data-covered="1"` 일 때 접는다.
- **접힘(지우지 않음)**: 좌하단 `ai-canvas-progress`·어두운 `ai-canvas-activity`·`ai-ghost-phase-chip` 은 「작업 표시」가 「자세히/매우 자세히」일 때만 보인다
  (`html[data-ai-activity-level]` 를 `aiActivityPreference` 가 발행, CSS `34-ai-presence.css`). 헤더 상태 칩은 작업 중일 때 눈에서만 걷는다(`aria` 용 텍스트는 남음). 진행 카드의 「중지」 버튼이 작업 중에도 보인다.
- **문구**: 적용 방식 라벨 `YOLO/AUTO MODE/DEFAULT` → 「바로 반영 · 확인 없이/자동 검수/큰 삭제만 확인」(id 는 그대로), 「AI가 할 일/자율성」 → 「일하는 방식」,
  `Ultrabrain · 계획`·`Ultrabrain` 역할 이름 → 「계획」·「전체 검수」, 적용 거절 화면 문장은 `friendlyApplyFailure`(사유 코드·도구 이름 없음, 원문은 실행 기록 `finishLog.error` 에만).
- **간단히 보기**: 같은 문장이 연달아 나오면 한 줄, 원인 줄(error)이 있으면 같은 실패의 「실패」 종료 줄을 뺀다. 「이 작업 되돌리기」를 누르면 카드가 「되돌렸어요」로 바뀐다. 패널을 열면 포커스가 입력창으로 간다.
- 이 단계에서 하지 않은 것(2단계 이후): 전/후 썸네일이 든 결과 카드, 접힌 도크에서 적용 버튼(레일 배지에서 같은 카드 열기), 로그 입구 이름 통합, 팀·스튜디오·작업함 고급화.
- 증거: 로컬 캡처 스크립트(gitignore) 기반 전/후 계량표는 PR 본문 · `~/claude-viz/ai-ui-b1-1.html`.

## B안 1단계 보정 — 드래그·팀·접힘에서 사라지던 입구 (2026-10-16)

사용자 반박(「세션 1개처럼 보인다 · 팀이 주력 · 드래그가 제일 중요」)을 같은 harness 로 적대 검증해 1단계가 만든 회귀를 고쳤다.
**드래그 AI 는 Pi 채팅 턴**(`aiRegionHandoff` → `handleRegionHandoff`)이라 `source: "chat"` 이다 — 「전부 chat」 판정이 드래그 일·팀 레인까지 「대화 카드가 맡는다」고 읽었다.

- `conversationCardCovers` = 일이 **하나**일 때만 true. 레인이 둘 이상(팀·검수 조수)이거나 영역·다른 맵 일이 섞이면 줄·받은함·이름표가 그대로 나온다.
  팀 4명이 대화 카드에서는 시간순 한 줄(「시공 3」)로만 보였고 실패한 레인이 안 읽혔다.
- 검토·초안 상자·이름표는 도크 상태와 무관하게 늘 보인다(`34-ai-presence.css` 의 body 클래스 규칙 삭제 → `.ai-map-region[data-covered="1"].is-cornered` 만 접음). 드래그한 영역의 「확인 입구」다.
- 접힌 도크 + 일 하나라도 상태 줄은 이미 나온다(1단계부터). 여기에 **상태 줄 팝오버에서 「적용·변경 보기·버리기」**(검토 대기, 대화 카드·받은함과 같은 `currentTeamReviewActions` 클로저)와 background 검토의 「검토하기」를 달았다 — 접은 채로 적용하러 도크를 열 필요가 없다.
- **개수·급한 상태**: `aiPresence.summarizeJobs(presences, extraRunning)`·`urgencyRank`. 상태 줄 맨 앞 「작업 N개 · 확인 필요 K · 실패 F」(일이 둘 이상일 때), 칩은 급한 순(확인 > 실패 > 진행 > 대기 > 초안), 폭이 좁으면 칩 수를 줄여 「+N」(`chipBudget`, 칩이 잘려 읽히지 않게). 줄 색은 확인(앰버) > 실패(빨강).
  접힌 레일(`ai-collapsed-restore`)에 같은 요약 배지(`ai-collapsed-restore-jobs`: 둘 이상이면 개수, 확인·실패가 있으면 그 수, 색은 앰버/빨강).
- **바로 깔기 주문(`stampOrderQueue`)은 aiPresence 와 별개 파이프라인**이다 — 상태 줄이 그 개수(「바로 깔기 N개 진행 · M개 대기」)를 함께 센다(요약 총수·「멈춤」 포함). 주문 위치는 지도 위 번호 상자(`stampOrderRenderer`)가 그대로 말한다.
- 증거: 드래그 전 흐름 harness 로컬 캡처 스크립트(드래그 → 칩 → 작업 → 초안 → 적용, 도크 열림/접힘/스튜디오 × 1440×900·1100×700), 팀 4명 `cap3.mjs team4`, 대화 1+영역 1+대기 1 `cap3.mjs multi` — gitignore `.playwright-mcp/`. 보고 `~/claude-viz/ai-ui-b1-2.html`.

## 작업 목록 (안 A) — 다섯 줄기를 한 목록으로, 렉 없이 (2026-10-16)

B안 2단계. 드래그·팀·바로 깔기·이벤트·대화가 제각기 있던 입구를 **「작업 목록」 하나**로 모았다. 행 = 번호 · 종류 · 한 줄 요약 · 맵 좌표 · 상태(글자) · 그 자리 버튼(확인·열기·멈춤).

- **입구 셋, 목록 하나**: 지도 아래 상태 줄의 「작업 N개」(`aiStatusBar`), 접힌 레일의 개수 배지, 열린 도크 위쪽의 「작업 N」 버튼. 레일·도크 입구는 `aiJobEntry.createJobEntry("rail"|"dock")`. 예전 `ai-collapsed-restore-jobs` 배지와 상태 줄 팝오버의 그룹 행(`ai-status-row*`)은 삭제 — 같은 목록으로 통합.
- **파일**: 모델 `panels/aiJobList.ts`(줄기 → `JobRow`), 화면 `panels/aiJobListView.ts`, 그 자리 동작 `panels/aiJobActions.ts`(`locateRow`·`stopRow`·`reviewButtons`), 번호 `editor/aiJobNumbers.ts`.
- **번호 = 지도 상자 번호**: `aiJobNumbers.jobNumber(key)` 하나가 열쇠(`p:<presence id>` · `stamp:<주문 id>` · `event:<작업 id>`)마다 번호를 준다. 지도 위 영역 상자(`aiMapPresence` 의 `#N` 알약)·이벤트 핀·바로 깔기 주문 사각형·목록 행이 같은 번호·같은 색(`jobTone` = 번호에서 나옴, 4색 순환)을 쓴다. 살아 있는 열쇠가 하나도 없을 때만 1 부터 다시 센다.
- **드래그 일 표시**: 드래그 AI 는 Pi 채팅 턴이라 `source: "chat"` 이다. `aiChatPanel.handleRegionHandoff` 가 `send()` 전에 `markDragOrigin` 으로 표시하고 `aiPresence` 가 `Presence.drag` 로 싣는다 → 행 종류 「드래그」.
- **이벤트 내 AI 는 오른쪽 조수와 완전 분리(`eventAiStatus.ts`, `eventEditLine.ts`, `eventAiQueueView.ts`, `modal.ts`)**: 한 줄 고치기·경고 빠른 수리·⋯ 조수에게 맡기기·우클릭「AI로 여기에 이벤트」(`eventAiQueue`, 공용 큐 기본 `autoPlace: true`)는 오른쪽 조수 채팅/작업 목록에 뜨지 않고, 맵 위 이벤트(또는 생성 칸) 왼쪽 위와 열린 이벤트 편집기 헤더 왼쪽 위의 작은 숫자 아이콘(`.map-event-ai-badge`, `.event-editor-ai-badge`)으로만 표시된다. 서로 다른 이벤트는 같은 맵에서도 병렬 실행되고, 같은 이벤트의 연속 요청은 FIFO 로 차례대로 반영된다.

### 렉 방지 계약 (깨지 말 것)

1. **프레임당 한 번**: `util/frameBatch.createFrameBatch`(rAF + 120ms 타이머 폴백, rAF 없는 환경은 동기). 줄기 구독은 「바뀌었다」만 표시하고 계산·DOM 은 다음 프레임에 한 번.
2. **닫히면 비용 0**: 상태 줄·레일은 **요약**(`computeJobSummary`)만 읽는다. **행**(`buildJobRows`)은 목록이 열려 있을 때만 만들고 구독도 그때만(`subscribeJobRows`). 닫으면 행 DOM 을 버린다.
3. **키 단위 diff**: 행 시그니처(`JobRow.sig`)가 같으면 직전 객체를 재사용 → 보는 쪽이 `===` 로 바뀐 행만 `textContent`/`dataset` 비교로 고친다. 순서가 바뀔 때만 `insertBefore`. 열 때 위치 한 번만 읽고 이후 강제 레이아웃 없음.
4. **`aiPresence.publish` 중복 제거**(`samePresence`): 같은 내용이면 구독자를 부르지 않는다. 기존 병목은 이벤트마다 상태 줄이 `chipBudget()`(강제 레이아웃)을 렌더 중에 읽던 것 + 구독자 전부 재렌더였다.
5. **제스처 양보**: `editor/mapGestureState` — 드래그·패닝 중에는 지도 핀·영역 상자·바로 깔기 사각형 갱신을 미룬다(`yieldWhileGesture`, 최대 1초). `EditScene.syncMapGestureFlag()` 가 `update()` 와 포인터 끝에서 플래그를 맞춘다. Phaser 쪽은 바뀐 영역만 다시 그린다(`stampOrderRenderer` 키 단위).
6. 팀 사이드바·받은함·워크스페이스(`aiTeamSidebar`·`aiInbox`·`aiWorkspace`)는 아직 팀 이벤트마다 재렌더한다(미해결, 아래 측정 참고).

### 접근성
목록 `role="list"` · 행 `listitem`, 본 버튼은 ↑↓ Home End 로 이동(로빙 tabindex), Esc 로 닫고 입구 버튼에 초점을 돌려준다. 상태는 색이 아니라 글자(「일하는 중」「내 차례」…)와 `aria-label`. 지워지는 행에 초점이 있으면 이웃 행으로 옮긴다. 새 문구는 ko/en/ja/zh 카탈로그에 등록.

### 측정 harness
`scripts/qa/ai-job-list/`(`lib.mjs`·`mock.mjs`·`bench-stress.mjs`). 모델 호출 없이 합성 이벤트를 **실제 보드 리듀서(`reduceTeamBoard`) → `publishTeamActivity`/`reportBackgroundBoard`** 경로로 넣는다. 격리 netns 크로미움 필요(`playwright-err-network-changed` 메모). 지표: longtask 합·최대, 이벤트→DOM 지연(토큰을 화면 글에 박고 MutationObserver), 프레임 p95, 드래그 pointermove→rAF(근사), DOM 수. 사용법은 파일 머리 주석. 한계: 합성 이벤트(실 스트림 아님), 드래그 지표는 근사, 하나의 머신 부하(load 20~35)에서 전/후 시각이 다르다.

CSS: 새 클래스는 `ai-status-jobs*` · `ai-status-job*` · `ai-status-no`(DB 면이 `ai-status-` 접두를 허용). 지도 위 `ai-map-*`·`event-ai-*` 는 기존 R2 부채 그대로.

## 지도에 집중하는 AI 작업 창과 로그 추출 (2026-10-05)

일반 편집기는 오른쪽 복원 레일 44px만 예약한다. AI 창은 지도 위에 380px(좁은 화면은
뷰포트 안)로 펼쳐져 지도의 배치 폭을 바꾸지 않는다. 저장된 접힘 선택이 없으면 처음에는
접혀 있다. `oprn:ai-panel-collapsed`는 명시적 접힘 선택을, `oprn:ai-workspace-tab`은
**조수 / 대화** 탭을 보존한다. 스트림 갱신은 창을 펼치거나 탭을 바꾸지 않는다.

- `aiWorkspace.ts`가 기존 대화·팀 DOM을 한 데크에 마운트한다. 탭을 바꿔도 세션과 입력
  노드를 교체하지 않는다. 선택한 조수의 후속 입력이 보일 때는 전체 대화 입력을 숨긴다.
  조수 상세가 없으면 전체 입력을 제공하며, 팀 설정에서는 설정 컨트롤만 보여 준다.
- 조수 목록은 이름·상태·맵·현재 작업을 보여 주는 짧은 행이다. 상세의 **지금 / 결과 / 다음**은
  실제 관측·영수증·전송 가능 여부에서 나온다. 긴 보고서는 접힌 **보고서**에 보존한다.
  실행 중 후속 요청은 기존 제한을 따른다. 입력 초안은 보존하지만 예약 전송은 만들지 않는다.
- **맵 보기**는 기존 `selectEditorMap`으로 해당 맵을 선택한 뒤 작업 창을 접는다.
  큰 창에서도 모달을 닫고 같은 동작을 한다. `checkoutForEditing: false`로 조회만 하여
  공유·읽기 전용 프로젝트를 편집 사본으로 바꾸지 않는다. 맵 콘텐츠를 변경하지 않는다.
- 크게 보기와 스튜디오는 기존 노드를 이동한다. 큰 창에서 돌아오면 마지막 탭과 조수 초안이
  복원된다. 글로벌 요청을 명시적으로 시작하면 대화 탭을 보여 준다.
- `aiWorkspaceLogs.ts`의 레일 **로그**에서 현재/최근 실행, 선택한 조수, 프로젝트별 보관 실행을
  고르고 **복사 / TXT 내려받기 / JSON 내려받기**를 사용한다. 현재/최근은 같은 프로젝트의
  팀·선택한 후속 실행·보관 기록 중 최신 `updatedAt`을 선택한다. 조수 범위는 actor로 필터한다.
  클립보드 복사가 실패하면 선택된 읽기 전용 텍스트를 유지해 수동 복사를 지원한다.
- `activityTraceExport.ts`는 표시 수준과 무관한 실행 영수증을 행별로 정제한다. trace 전체에
  payload 정제기를 씌워 120행 이후를 자르지 않는다. 프로젝트 identity·actor·시각·실패·생략
  건수는 보존하고 인증 정보를 가린다. 그림은 참조만 포함하며 비공개 thinking은 기록하지 않는다.
  대용량·보관 상한은 기존 `activityTrace` / archive 계약을 그대로 따른다.

스타일은 시작 시 로드되는 `tabs-b-assistant-panel/32-ai-workspace.css`가 소유한다.
화면 증거 경로는 `scripts/qa/ai-workspace-comfort.mjs` → `verify-shots/ai-workspace-comfort-20261005/`다.
실제 편집기에 제어된 영수증을 재생하는 UI 검수이며 새 모델 실행·게임 저작·SQLite 저장 검수가 아니다.

## 첫 요청의 단계적 노출 (2026-10-05)

빈 대화는 요청 입력과 **현재 맵 살펴보기 / 만들고 싶은 장면 설명하기** 예시로 시작한다.
예시는 현재 언어의 초안만 넣으며 실행하지 않는다. 입력이 이미 있으면 예시를 비활성하여
초안을 덮어쓰지 않는다. 시작 안내는 로그 밖에 있어 대화·실행 중 판정을 바꾸지 않는다.
실행·승인·질문·대기 요청·기록이 있으면 기존 본문과 결정을 그대로 표시한다.

- 조수 목록이 없는 초기 화면에서는 탭을 숨긴다. 실제 조수가 생기면 탭을 제공하며,
  사용자가 설정에서 조수 보기로 이동하면 빈 목록에서도 대화로 돌아갈 탭을 유지한다.
  스트림이 사용자의 탭 선택을 바꾸지 않는다.
- 표시 수준과 실행 기록은 접힌 **표시·실행 기록**, 조수 상세 기록은 접힌 **작업 기록**으로
  모은다. **지금 / 결과 / 다음**, 오류·승인·중단·후속 입력은 계속 직접 제공한다.
- **바로 깔기**는 **작업 설정 → 빠른 배치**에 기존 버튼 그대로 둔다. 기본 적용 모드는
  `작업 설정`으로 표시하고, 다른 적용 모드는 요약을 표시해 사용 중인 방식을 알린다.
- 레일의 **로그**는 첫 화면에서도 유지한다. 복사/TXT/JSON과 보관·조수 범위 계약은 같다.
  새 사용자용 모드나 별도의 실행 경로는 만들지 않는다.

UI 증거: `scripts/qa/ai-first-user.mjs` → `verify-shots/ai-first-user-20261005/`.
실제 편집기의 초기 화면·초안 보존·기존 조수/로그 기능을 검사하는 제어된 영수증 재생이다.
자연어 모델 실행, 게임 콘텐츠 제작, SQLite 저장·재로드 검증으로 해석하지 않는다.

## 플레이 프리셋 선택 (2026-10-05)

조수 작업 메뉴와 AI 저작 도구 탭의 **플레이 프리셋**에서 공용 12개 분야·96종을 분류·검색한다.
유형별 요청 초안을 유지하고 작성 흐름·확인할 결과를 보여 준다. 요청 확인은 최신 선택 맵의
ID를 포함해 조수 입력창에 붙인다. 공용 조회 도구와 같은 원본을 사용하며 프로젝트 콘텐츠를
직접 변경하지 않는다. 소유·노출·실제 기능 한계는 [공용 플레이 프리셋](authoring-play-presets.md).

## UX 추가 조사 2 — 공간 체크포인트·사람 칸 비교 (2026-10-04)

`sharedDictionaryJson.serializeForRoundtripCheck`는 `spatialAuthoring`이 있어도 항목별로
왕복을 통과한 불변 타일셋을 재사용한다. 독립 검증을 이미 통과한 참고문서 본문만 빼며,
`kind`, `count`, `tileSize`, `tilesPerRow`, `structureKits`의 모든 비문서 필드,
`tileGrafts`, 실제 통행·레이어·지형 규칙 등 나머지 필드는 보존한다. 소유 문서의 wire view도
통과한 뒤에만 기억한다. 새/교체 항목은 전체 형태로 검사하고, 공간 참조·정규화·린트·적용
권위 게이트는 매번 기존 경로를 지난다. 자료를 뺀 투영본은 저장/ACK가 아니라 린트 입력 전용이다.

`assistantHumanEdits`의 descriptor 없는 복원·높이 비교는 같은 dense 배열을 건너뛰고,
바뀐 배열만 숫자로 비교한다. 벽 장식·잠금·군집·feature patch는 비교 한 번당 칸별로 색인한다.
전 맵의 칸마다 JSON/멤버십 검색을 반복하지 않는다. 실제 바뀐 칸만 보존하며, descriptor가
있는 같은 값 붓질 의도와 ACK 뒤 실행 수명 동안의 보호, 최신 live 값 검사, 프로젝트 전환
무효화는 유지한다. relief 액션 자체의 descriptor 변경은 relief 담당 작업 범위다.

추가 회귀 계약: assistantUx2SpatialRoundtrip 계약,
assistantUx2HumanFallback 계약. 이번 작업은 실행 금지 지시에 따라 Vitest/게이트/
typecheck/브라우저를 실행하지 않는다. 소스 검토와 esbuild 구문 검사만 사용하며 성능 실측값은 없다.

## UX 추가 조사 2 — 활동 그림 캡처·그림판·보관 정리 (2026-10-04)

`activityVisual.captureActivityVisuals`는 최대 32×24 crop 좌표를 먼저 계산하고 원본 보조 층에서
그 칸만 복사한다. 전체 relief/overlay/shadow 배열을 clone한 뒤 자르지 않는다. 벽 장식·잠금·
그룹 소속은 기존 remapper로 필터/좌표 변환하며 원본은 바꾸지 않는다. 불변 타일셋 항목은
문서/kit을 제외한 캡처 메타데이터를 한 번 크기 검사·복제·freeze하여 공유한다. 110만 글자
예산을 넘는 메타데이터는 grid crop/clone 전 거절한다. 업로드 graft 소스도 실행 시점의
바이트 또는 content ref를 보존하며 새 업로드 항목은 별도 스냅샷이다.

`toolImageCanvas.loadActivityTilesetAtlas`는 활동 그림 전용 LRU를 사용한다. 정확한 source URL/
바이트, transparency key, 그림판 크기와 graft 내용/캡처 소스가 key다. 서로 다른 visual id도
같은 불변 그림판은 decode/keying Promise를 공유한다. 보유 상한은 8항목·64MiB이며 key 문자열과
추정 decoded pixel 메모리를 함께 계수한다. 실패/큰 항목은 보유하지 않는다. 이것은 브라우저
전체/작업 중 임시 할당의 엄격한 메모리 상한이 아니다. 예전 graft 기록에 업로드 소스가 없으면
누락 그림으로 처리하고 현재 편집기 그림으로 대체하지 않는다. 기존 유휴 예약·raster 3 lane·
저장 Blob 재사용·표시 숨김 중 기록·ACK/백그라운드 양보는 유지한다.

`oprn-ai-activity-media` v2는 payload와 `id/orderAt/bytes` 메타데이터를 같은 트랜잭션으로 쓴다.
v1 자료는 스키마 업그레이드 때 한 번만 cursor로 읽어 메타데이터를 만든다. 일반 prune은
`metadata.newest.openKeyCursor`의 key만 순회하고 payload/Blob을 조회하지 않는다. 기존 7일/
64,000,000 byte·동시간 id 순서·메모리 256개/16MB 정책을 유지한다. 조용한 600ms 뒤 정리,
연속 쓰기는 최초 예약부터 최대 5초 내 정리를 예약한다(저장 큐 완료 시간 보장은 아니다).

추가 회귀 계약: assistantUx2ActivityVisual 계약, assistantUx2ActivityAtlas 계약,
`test/assistantUx2MediaPrune.test.ts`. 테스트/브라우저는 실행하지 않았고 esbuild 구문 검사만 한다.

## UX 추가 조사 2 — 대화 요약 색인·범위 검색 (2026-10-04)

`oprn-ai-records` v4는 대화 payload와 `conversationSummaries`/준비 표식을 함께 보존한다.
`aiRecordDb`가 트랜잭션 소유 helper인 이유는 저장·복구·삭제/tombstone과 요약을 원자적으로
갱신하기 위해서다. `conversationStore`는 순수 projector를 등록한다. 오래된 v1~v3 대화는 첫
조회 때 cursor로 한 번 검증/요약하며 payload는 다시 쓰거나 버리지 않는다. 잘못된 옛 행은
원본 그대로 남고 목록에서 제외한다. projector 없이 raw seed한 쓰기는 준비 표식을 무효화한다.

일반 페이지는 scope/저장시각·map multi-entry·unknown attribution 색인에서 count와 cursor
advance를 사용한다. 같은 시각의 id는 기존 `localeCompare` 순서로 묶어 정렬하여 페이지 경계도
보존한다(같은 시각에 몰린 행은 그 묶음의 compact 요약만 더 읽는다). 검색은 해당 범위의 작은
요약만 순회하며 기존 제목+80자 미리보기 부분일치를 유지한다. 키 입력마다 전체 transcript
getAll/검증/전체 아카이브 정렬을 하지 않는다. 최근 50개 목록·최신 대화 복원도 요약 색인을 쓰고
선택된 payload만 읽는다. 원문 전체 읽기는 명시적 복구/전체 삭제 등 기존 경로에 남는다.

기록 모달은 현재 맵의 첫 페이지와 별도 map catalog key cursor를 동시에 한 번씩 요청한다.
검색은 180ms debounce하며 새 입력 즉시 이전 조회를 abort/세대 무효화한다. 닫기/필터 변경은
예약을 취소하고 pending-work Promise도 정착시킨다. catalog는 독립 세대이므로 검색 입력으로
초기 맵 목록이 버려지지 않는다. scope·legacy 읽기 전용·복구 admission·프로젝트/modal 소유권·
compaction/맵 provenance/삭제 억제 계약은 유지한다.

회귀 계약은 assistantUx2HistoryIndex 계약와 갱신된
aiConversationHistoryStartup 계약이다. 기존 저장/복구/압축 회귀 계약도 유지한다.
실행하지 않았으며 source-level 검토와 esbuild parse만 완료한다.

통합 뒤 감독자 브라우저/native QA 재현(이 작업에서 실행하지 않음):

1. 폐기 가능한 profile/project에서 v3 DB에 100/1000/5000개의 가짜 대화를 두 scope+legacy로
   심는다. 일부는 압축 표시·viewed A/target B·unknown·동시간 대소문자/한글 id를 포함한다.
   v4를 열어 원본 payload/압축 provenance를 비교한다. 최초 migration 뒤 transcript store의
   `getAll/openCursor`와 summary index 요청을 계수한다. 현재 맵으로 모달을 열면 scoped page 1회+
   key catalog 1회, 180ms 안에 10글자를 입력하면 마지막 검색 1회여야 한다. page 2·unknown·legacy·
   제목/미리보기 검색을 확인하고 검색/복구 중 닫기·프로젝트 전환 시 늦은 결과/원격 쓰기가 없어야 한다.
2. 자료가 많은 유효 spatial fixture의 동일 immutable 항목을 먼저 roundtrip lint로 warm한 뒤
   한 칸 checkpoint 10개를 적용한다. 새 kit의 width/rows, `interiorMetadata`, graft target/count,
   새 참고문서를 각각 망가뜨려 기존 deserialize/lint/권위 거절 경로를 확인한다. projection은 모든
   비문서 교차 참조 필드를 보존하고 새 참고문서 본문은 전체 검증해야 한다. 숨김/blur 상태에서도
   실제 apply→ACK가 이어지고 돌아온 뒤 과거 연출을 재생하지 않아야 한다.
3. 조수 실행 중 128×128/512×512 맵에서 descriptor 없는 높이/복원 편집과 같은 값 붓질을 한다.
   overlay의 missing↔-1, shadow의 missing↔0은 보호 칸을 늘리지 않고 실제 층/높이/경사로/벽·잠금·
   그룹 변경 칸만 보존해야 한다. 두 ACK 뒤 최신 사람 값은 남고 이웃 조수 칸은 적용되어야 한다.
   차원/tileset 변경은 fallback 전에 구조 변경으로 처리한다.
4. 동일 keyed 2048×2048 업로드 그림판으로 서로 다른 작은 활동 crop 20개를 만든다. 원본 보조
   층의 전체 clone이 없고 캐시 보유 동안 whole-atlas key scan 1회인지 계수한다. key/graft 소스
   바이트/ref를 바꾸면 새 그림, 옛 기록은 옛 pixels여야 한다. 자료 누락은 누락 표면으로 처리한다.
   표시 수준 none에서도 기록을 보존한다. 9개 이상의 다른 그림판을 써서 eviction을 확인한다.
5. 작은 실제 Blob이 있는 v1 media archive를 v2로 올려 재로드한다. synthetic bytes metadata로
   8/32/64MB와 7일 경계를 만들고 600ms 이상 간격 burst와 5초 연속 쓰기를 비교한다. 일반 prune은
   metadata key만 읽고 payload/Blob getAll/sort가 없어야 한다. 삭제 대상과 retained Blob을 재로드하고,
   image 부재/저장 quota 실패가 tool/apply/ACK를 막지 않는지 확인한다. 이 fixture는 실제 기록과 분리한다.

## 조수 실행 중 읽기·손편집·승인 보존 (2026-10-04)

- `aiConversationScroll.ts`는 로그별로 따라가기 상태를 소유한다. 맨 아래(24px 이내)에서만 새 출력·이미지 크기 변화를 따라간다. 위로 읽으면 현재 위치를 유지하고 로그 밖의 「새 응답 보기」를 보여 준다. 버튼을 누르거나 맨 아래로 돌아오면 따라가기를 재개한다. 스트리밍·영역 실행·첨부·카드도 이 정책을 공유한다. 위를 읽는 중 사용자 발화가 추가돼도 지난 대화를 자동으로 접지 않는다. 패널 폐기 때 관찰자·프레임·리스너를 정리한다.
- 조수 강조는 사용자 선택을 소유하지 않는다. `aiTurnRunner`의 옛 `highlightedRegionThisTurn`에 따른 선택 해제를 제거했다. 강조 도구가 끝나거나 실행이 중단돼도 뒤늦게 사람이 고른 영역을 지우지 않는다.
- Pi 단계 승인은 기존 펼친 적용 카드에서 「답변 필요」로 표시한다. 맵 소실 확인은 `aiDecisionPrompt.ts`의 작업 소유 카드로 표시한다(Pi 발행·최종 적용·레거시 제안 표면). 모달·자동 포커스·화면 잠금 없이 해당 Promise만 기다린다. 기존 승인 정책(auto/yolo 예외 포함)은 유지한다. 중단 신호가 오면 카드를 걷고 기다리던 소유자를 중단한다. 질문 카드는 기존 인라인 표면을 사용한다.
- Pi 실행은 `assistantHumanEdits.ts`의 스토어 구독을 작업 시작부터 종료까지 유지하고 `finally`로 해제한다. `human`(생략 포함)·직접 `tool` 편집 좌표를 기억하며 `ai`·`system`은 보호 좌표를 만들지 않는다. 명시적 칸 descriptor는 같은 값으로 칠한 의도도 남긴다. descriptor 없는 되돌리기·높이 편집은 변경 칸을 비교한다.
- `applyProposedProject`는 기존 3-way 병합 뒤에도 이 좌표의 최신 스토어 값을 보존한다. ACK가 그 값을 다음 기준으로 받아간 뒤의 체크포인트도 계속 보호한다. 네 타일 층·그림자·스택·높이·경사로·벽 장식·물 깊이·칸 잠금·그룹/지형 패치 소속을 함께 보존하고 이웃 칸은 적용한다. 보호 칸이 있는 맵의 삭제·크기·타일셋 변경은 그 적용을 반려한다. 보호는 저장 데이터나 영구 잠금이 아니며 다음 사용자 작업은 새 범위다.
- 원래 공간 도구 증명을 확인한 뒤 보호 결과를 병합 증명으로 검증한다. 커밋 게이트·권위 검사는 그대로 사용한다. 실제 보존한 칸 수를 작업 과정에 기록하고 diff는 실제 적용 결과로 계산한다. 레거시 세션의 기존 stale-base 거절 정책은 유지한다.
- 수동 브라우저 재현: `scripts/qa/assistant-human-work.mjs`, 증거: `verify-shots/assistant-human-work/`. 실제 편집기·포인터 입력·도구·체크포인트 적용과 대본 세션 이벤트를 사용한다. 라이브 모델·호스트 SQLite 저장을 검증하지 않는다. 회귀 계약은 `test/assistantHumanEdits.test.ts`와 `test/aiAssistantTurnCleanup.test.ts`; 사용자 지시에 따라 전체 게이트/Vitest/typecheck는 실행하지 않았다.

## 사용자가 요청한 위치 안내만 화면을 옮긴다 (2026-10-04)

사용자: 「'찾아달라'는 식의 요청이 아니면 화면이 움직이지 않았으면 좋겠음」,
「포커스를 두지 않아도 조수가 백그라운드에서 작업하게」.

- 자동 적용(`src/editor/agentFocus.ts`, `src/editor/tools/applyChangesetToStore.ts`)은 기본 `visible-only`다. 현재 맵의 변경만 강조·시공 표시하고 맵·카메라·줌을 따라가지 않는다. Pi 도구 시작의 카메라 따라가기도 제거했다. 직접 누른 미리보기 버튼만 `follow:true`를 쓴다.
- 기존 의도 선언의 `viewNavigation:true`는 사용자가 특정 장소의 위치를 찾아 보여달라고 요청한 경우에만 생긴다. 생성·수정·검수·목록 조회·화면 이동 금지는 권한이 아니다. 누락·잘못된 타입·되묻기·폴백·계속 요청은 허용하지 않는다. 계획 전용과 장르 프리셋은 권한이 없고, 일반 읽기 전용 요청도 선언을 거쳐 위치 안내를 지원한다.
- `src/editor/assistantViewNavigation.ts`가 Pi와 옛 세션의 `focus_editor_view`/`highlight_map_region`을 함께 처리한다. 요청당 위치 안내 한 번만 허용하며 자동 적용의 따라가기를 켜지 않는다. 권한이 없으면 현재 맵에 강조만 할 수 있고 사용자 선택 영역은 바꾸지 않는다. 취소·백그라운드 실행·숨김·포커스 상실 중 도착한 요청은 이동하지 않고, 포커스 복귀 때 재생하지 않는다. 다른 실행·다음 요청에 권한을 저장하지 않는다.
- 만든 것 카드(2026-11-05, 오너 「조수가 하는 것들이 구체적으로 보여야 만드는 게 '재밌거든'」): `src/editor/panels/aiCreationCards.ts`. Pi 턴마다 입력창 위 한 줄 상태 바로 위에 카드 줄을 두고, 실행 중 체크포인트가 스토어에 들어올 때마다(`store.subscribe`) 새로 생긴 아이템·장비·캐릭터·몬스터·스킬·상태·이벤트와 바뀐 프로젝트 곡(전투·기본·승리)을 카드로 쌓는다. 그림은 도구가 쓴 그 리소스(아이콘·얼굴·걷기 칩·전투 그림), 이벤트는 첫 대사를 말풍선에 타자로, 곡은 재생 단추. 카드를 누르면 자료집 그 탭의 그 기록(`setSelectedRecordId` reveal)·이벤트 편집기가 열리고, 「되돌리기」는 「바뀐 것」 카드와 같은 `undoChangeItem`(실행 취소 스택 한 칸). 맵에 놓인 이벤트는 보고 있는 맵일 때 `src/editor/aiPlacementPop.ts` 가 그 칸에 걷기 칩과 이름표를 2.6초 띄운다(따라가기 카메라가 먼저 그 맵을 연다). 끝의 「바뀐 것」 줄에는 `aiChangeThumbnails.ts` 의 작은 그림(아이콘·얼굴·맵 조각)이 붙는다. 움직임은 400ms 이하, `prefers-reduced-motion` 이면 멈춘 그림·한 번에 나오는 글이다.
- 결과 카드의 기존 이동 버튼은 「변경된 곳 보기」다. 답변 링크·맵 목록·이벤트 목록처럼 직접 누른 이동은 기존 경로를 쓴다. 위치 계산 도구의 성공 요약은 「위치: …」이며 실제 화면 이동 성공을 주장하지 않는다.
- Pi 체크포인트와 전송 직후 캔버스 피드백은 `defaultYieldToUi`를 공유한다. 보이는 포커스 문서는 프레임에 양보하고, 숨김·포커스 상실이면 `MessageChannel` 태스크로 넘어간다. 프레임 대기 중 창을 떠난 경우도 즉시 전환하며 프레임·타이머·리스너를 정리한다. 변경 적용·커밋·ACK는 장식 연출 완료를 기다리지 않는다.
- 재현 중 첫 적용은 끝났는데 ACK가 멈춘 추가 원인은 `src/ai/piAgent/requestBody.ts`의 gzip 입력 조각에서 쓰던 `setTimeout(0)` 양보였다. gzip 입력 조각과 Electron/HTTP 저장의 문서 diff 양보는 공통 `src/util/yieldToTask.ts`의 `MessageChannel`을 쓴다. 타이머를 0/50ms에서 정지시킨 상태로도 큰 체크포인트 응답이 다음 도구로 이어져야 한다.
- Electron 로컬/팀 편집 창은 `backgroundThrottling:false`로 타이머·응답 처리를 유지한다. 백그라운드에서 받은 시공 로그는 버리고, 재생 중 창을 떠나면 연출을 종료한다. 돌아왔을 때 과거 시공을 늦게 재생하지 않는다.
- 범위는 실행 중인 앱의 포커스 상실·숨김·최소화다. 브라우저의 문서 freeze/discard·앱 종료·기기 절전에도 계속 실행하는 호스트 저장 작업 큐는 이 변경에 포함되지 않는다. Pi 호스트는 여전히 편집기의 실제 적용 응답과 이미지 응답을 받는다.
- 회귀 계약: `test/agentFocus*.test.ts`, assistantViewNavigation 계약, intentDeclaration 계약, plainTurnViewNavigation 계약, piAgentBackgroundCheckpoint 계약. 에이전트는 gates/vitest/typecheck를 실행하지 않는다. 브라우저 재현은 `scripts/qa/assistant-view-background.mjs`와 `verify-shots/assistant-view-background/`다. 대본 NDJSON+실제 도구/적용을 사용하며 라이브 모델·SQLite 정본 저장 근거가 아니다.

## 핵심 플레이를 먼저 작성하는 첫 제작 (2026-10-04)

`piTeamRuntime`의 프리셋 첫 생성 중 기존 첫 구간 뼈대가 있는 세 장르(몬스터 수집·JRPG·스토리)는
팀장이 장식 작업을 배정하기 전에 핵심 플레이 담당을 직렬 실행한다. 별도 authoring 하네스는
자기 계약을 사용한다. 이 단계는 `src/ai/piAgent/firstPlay.ts`의 고정 도구 목록으로 실행한다.
`initialToolNames`나 도메인 선별만 바꾸는 것이 아니라 `RunPiAgentOptions.toolNames`로
발견·미노출 호출 폴백까지 제한하므로 stamp/copy/마을 생성/그림 생성으로 우회할 수 없다.
기존 맵의 이벤트·필수 DB·주인공 이름을 먼저 쓰고 모든 쓰기는 호스트 ACK 체크포인트를 거친다.

`report_first_play`는 interaction/resolution 이벤트 ID를 제출한다. 실행 명령이 기본 샘플 그대로인
보고, 빈 선택 결과, 서로 같은 선택 결과는 거부한다. 종료 후 반환 프로젝트에도 같은 검사를 한다.
기존 첫 구간 자동 플레이도 통과해야 한다. 그 뒤 읽기 전용 담당이 원문 기획과 실제 이벤트를
대조하여 요청한 선택/결과 누락을 검사한다. 구조 검사는 의미 판단을 대신하지 않는다.
`first_play.core_ready`와 `first_play.review_passed` 상태가 이 순서를 기록한다.

### 첫 장소와 도입을 반드시 구성한다 (2026-10-04)

핵심 이벤트 완료 후 `firstScene.ts`의 첫 장소 단계가 직렬로 실행된다. 실제 자동 제작본의
오프닝 전체를 다시 본 결과 검은 화면의 내레이션 4장 뒤에 빈 잔디 맵과 보이지 않는 시계가
나왔다(구 verify-shots/first-core-opening). 이전 14/14는 ESC로 오프닝을 넘긴 기능
검사이며 시각 완성도 합격 근거가 아니다. 장소와 물체 식별은 다음 요청으로 넘길 장식이 아니다.

v5에서는 실제 clock 검색이 성공해도 마무리 소품 검색만 45회(수리 39회) 반복하며 쓰기 없이 끝났다.
첫 대상/도입에는 기본 공용 사물 134종·사물 차셋 16칸의 실제 이름·nativeGraphic 목록을 제공하고
검색·발견 도구를 제외한다. 사용자가 확정하지 않은 소품의 정확한 그림이 없으면 목록의 물체에
맞게 묘사를 정정하되 요청한 선택·결과·진행·마무리는 보존한다.

장소 구조 담당은 48턴(수리 1회 24턴), 첫 대상/도입 담당은 24턴(수리 1회 16턴),
필수 이미지 검수는 16턴이다. 장소와 도입은 직렬로 실행하며 각 단계의 관련 도구만 제공한다.
실측으로 합쳐 맡긴 48+24턴 실행은 가구 검색/공간 시공에 예산을 모두 써 도입을 끝내지 못했다.
첫 상호작용과 마무리 맵의
실제 구성이 기본 빈 맵에서 달라야 하고 핵심 대상의 sprite 또는 같은 칸의 물체 타일이 있어야 한다.
구조 검사는 최소 근거이며 미술 합격을 대신하지 않는다. 검수에는 핵심 이벤트의 실제 자산 라벨도
전달한다(예: Object2 frame79는 보석이다). 보석을 회중시계라고 부르는 대체를 합격시키지 않는다.
선택 결과·결말을 포함한 첫 구간 전체 대사의 JSON 이스케이프 문자와 내부 타일 좌표 안내도 거부한다. 이미 있는 그림 아이콘은
`list_resources(kind:picture)`로 조회하여 정적 이벤트 물체로 쓸 수 있다. 실제 v4 실행에서 clock 검색이 0건이어서 중단됐다. `resourceOptions`의 picture 목록에도 공용 사물을 연결하여 DB 피커·AI 검색이 같은 원본을 찾는다(영어 이름/ID 검색). 읽기 전용 검수는 각 맵 전체
`show_map_region` 이미지가 모델에 전달된 정확한 mapId/x/y/w/h를 확인한 뒤 장소·대상·동선·
오프닝 일치 4축을 보고한다. 이미지를 안 본 성공 보고는 거부한다. 검수 후 맵/이벤트/설정/주인공/
엔딩을 바꾸면 검수 서명이 만료되어 finish에서 다시 검사한다. 실패한 장면은 finish로 우회하지 않는다.

스토리의 기본 도입은 실제 시작 맵에서 한 번만 실행하는 auto 이벤트와 짧은 첫 행동 안내다.
종료 selfSwitch와 비-auto 후속 페이지가 있어야 한다. 별도 시네마틱을 켜면 글만 있는 구성과
12초를 넘는 자동 재생을 거부한다. 실내는 공용 손 도트 v5 참고문서/예제 그림을 읽고
`build_hand_interior_room`으로 구성한다. 기존 빈 맵은 `set_map_properties`로 해당 칩셋을
명시한 뒤 `replace:true`로 짓되 핵심 이벤트와 문/구간 종료 동선을 함께 맞춘다.

핵심 담당은 32턴, 요구 확인은 12턴, 장면 이후 배정은 최대 3회·각 24턴, 팀장은 32턴이다.
요구 대조에서 실패하면 같은 제한 도구로 남은 문제만 한 번(16턴) 자동 수정하고 다시 검사한다.
검사 도구의 `blockers`는 누락/실패, `evidence`는 확인 근거다. 성공 근거를 남은 오류로 취급하지 않는다.
기존 사용자 상한이 더 작으면 보존한다. 실패한 배정 호출은 후속 배정 예산을 쓰지 않는다.
팀장은 이미 만든 핵심 플레이의 보고를 받고 남은 장면 마무리만 맡긴다. finish에서 핵심 명령을
다시 검사하며 이벤트가 바뀌면 요구 대조를 다시 한다. 검증된 finish가 없으면 첫 제작 완료를
반환하지 않는다. 실패해도 이미 정본에 ACK된 쓰기는 보존한다.

실제 자동 제작 검증은 `scripts/qa/live-first-game.mjs`를 사용한다. 요청 task 원문을 따로 보존하고,
SQLite 재로드와 요청한 두 선택의 다른 결과까지 검사한다. 전용 플레이어 하네스는 실제 다운로드한
ZIP의 player.html에서 두 선택을 각각 완주한다. `LIVE_GAME_OUT`, `LIVE_GAME_ROOT`,
`LIVE_GAME_HOST`, `LIVE_GAME_PACKAGE_OUT`으로 이전 미완료 실험과 증거를 분리한다.
회귀 테스트 `test/piFirstPlay.test.ts`는 추가했으며 세션 규칙에 따라 Vitest/전체 게이트는 실행하지 않았다.

2026-10-04 실제 샘플은 구 verify-shots/first-scene-v7에 있다. 단일 실제 요청으로
장소·보이는 회중시계·일회성 도입·두 선택·첫 엔딩을 만들었고, SQLite 재로드 후 최신 main의
출하 ZIP에서 정상 키보드 14/14 비트를 확인했다. 최초 Firefox 관측 실패는 그대로 보존했다.
이 결과를 연출/베타 전체 합격으로 읽지 않는다. 첫 정본 변경 230초·129턴/159호출,
기본 타이틀 문구/배경·비전투 HP 표시·341MB ZIP·배치 대칭 경고가 남아 있다.

실제 내보내기는 기본 뼈대의 `create_map` BGM 자동 추천 결함도 드러냈다. `기억의 길`이 파일이
없는 `cc0-bgm-rtp-emo-002`를 고르고, 전체 제작이 끝난 뒤 ZIP 의존 파일 검사에서 실패했다.
`bgmThemeRecommendation`의 모든 후보/폴백 경로가 `isCatalogBgmAvailable`을 확인한다.
팩이 하나도 없으면 코어 배포에 포함된 `easyrpg-music-field-1`을 사용한다. 명시적 맵 BGM 쓰기도
미설치 카탈로그 곡을 거부하고 `recommend_bgm`으로 다음 행동을 안내한다. 기존 기획이나 파일을
수동으로 고쳐 자동 생성 성공으로 주장하지 않는다. 회귀는 installedBgmRuntime 계약에 추가했다.

## 실제 첫 제작의 워커 준비와 사본 (2026-10-03)

`scripts/lib/piWorkerSharedContent.ts`가 공용 SQLite 카탈로그 설치를 판본별로 재사용한다.
`content_libraries`의 id·revision만 먼저 읽고, 변경된 판본일 때만 전체 자료를 읽는다.
동시 팀원은 설치 Promise에 합류하며 실패한 설치는 재시도한다. 실제 워커의 `/agent/run`은
최초 설치를 스트림을 열기 전에 마친다. 예전에는 팀원마다 전체 카탈로그를 다시 파싱해
실제 모델 실행에서 heartbeat 공백 75초 → 브라우저의 30초 워치독 실패가 발생했다.

Pi 단독·팀 작업 사본은 `cloneProjectSharingSharedDictionaries`를 사용한다.
타일셋·업로드 자산 항목은 읽기 전용으로 공유하고, 사전과 맵·DB·세션은 분리한다.
쓰기는 기존 `runTool`의 `createDraft`와 타일셋 복제 경계를 거친다. 팀원이 공유된 타일셋이나
업로드 자산 항목을 직접 수정하는 코드를 추가하지 않는다.
준비 비용과 첫 사용자 지연이 사라졌다는 뜻은 아니다. 실제 첫 생성 기록은
`verify-shots/live-first-game/`과 `scripts/qa/live-first-game.mjs`를 본다.

`piWorkerAudio`는 매 실행 전에 호스트의 `public/assets/cc0/audio/catalog/` 파일 목록을
`setInstalledBgmFiles`에 넣는다. Vite define이 없는 헤드리스 워커가 모든 BGM을 설치된 것으로
보던 차이를 없애 `list_opening_media` 등 기존 가용성 필터가 실제 설치를 반영하게 한다.
CDN 설정이 있으면 기존 카탈로그 규칙을 따른다. 사용자가 직접 지정한 미설치 곡은 자동 대체하지 않는다.

첫 생성 팀원 턴 상한은 `enabledMembers`가 공통 `workBudget`을 적용한 **뒤** 다시 제한한다.
예전에는 120턴으로 줄인 멤버 값이 이 함수에서 300/600턴으로 덮였다. 더 작은 멤버 상한도 보존한다.
상한 준수와 기획의 핵심 플레이를 먼저 만드는 것은 별개다. 후자는 실제 자동 생성에서 미완료였다.

## 도구 사용량 (2026-09-25)

AI 설정의 고급 시트 「도구 사용량」은 이 브라우저의 실행 영수증, 대화 기록, 활동 로그에서 조수가 부른 도구를 센다.
같은 호출이 여러 기록에 있으면 한 번만 센다. `pi:시공` 같은 역할 이름은 도구가 아니라서 빼며, 개별 도구
(예: `web_search`)는 영수증과 대화 항목에 있을 때만 보인다. 「JSON으로 보내기」는 그 표를
ai-tool-usage-YYYY-MM-DD.json 으로 내려받는다. 집계는 `src/ai/toolUsageReport.ts`, 화면은
`src/editor/panels/aiToolUsagePanel.ts`.
## 새 프로젝트 게임 기획 전달 (2026-09-22)

프리셋별 최대 5문항 인터뷰의 확정 기획은 `Project.gameDesignBrief`에 저장한다.
초기 생성 프롬프트와 이후 `contextBuilder`, Pi builder/team/reviewer 시스템 프롬프트가
같은 `gameDesignBriefContext`를 사용한다. 수정한 최종 요약이 원래 답변·프리셋 톤보다
우선하고 추천 출처는 유지한다. 메뉴 생성은 새 SQLite 폴더의 부팅 뒤에만 전송을 예약한다.
미연결이면 초안으로 남기며 기획 수정 메뉴는 자동 전송하지 않는다. 상세 계약은
[장르 프리셋 인터뷰](editor-genre-packs.md)의 저장·handoff 절을 따른다.

2026-10-03 상세 프리셋 보강: `gameAuthoringPresets/*.md`의 공통·선택 장르 제작 매뉴얼
전문을 같은 경로에 내장한다. 60개 선택의 적용 규칙, 절별 입력·실행·산출물·검증과
의존관계가 추가됐다. 단일 장르는 내부 작업 57개, 혼합은 두 전문과 73개를 받는다.
`documents.json`은 원문 SHA-256과 절 목록을 포함하며 전송의 begin/end 표시로 대조한다.
사용자는 기존 짧은 요약만 보며, 작업 수는 목표나 실행 완료 증거가 아니다.

2026-09-28 보강: 실제 팀 실행의 검수 프롬프트는 `PI_TEAM_ROLES.reviewer` 가 아니라
`teamSpec.memberSystemPrompt` 가 만든다 — 여기에 기획이 빠져 있어 검수가 인터뷰 답을 몰랐다. 지금은
검수와 Writer(`consult_writer`, `scripts/lib/piWriterTool.ts` 의 시스템 메시지)도 같은 기획을 받는다.
첫 생성 말풍선·입력창에 보이는 문장(`welcomeGenrePresetDisplayText`)은 확정 요약 전체(600자 상한)를
줄 단위로 보인다. 예전 「장르 · 첫 답 24자 · 범위 24자」 한 줄은 모델이 기획을 다 받는데도
사용자에게 인터뷰가 안 넘어간 것처럼 보였다.


## 이미지 중심 작업 피드 (2026-09-21)

`activityVisual.ts`는 도구 실행 직전/직후의 **작업 초안**에서 맵 영역·NPC 그래픽·DB 레코드·검색 소재를
잘라 불변 사본으로 만든다. Pi `toolAdapter → tool_end.visuals`와 일반/영역 `AssistantSession →
tool_call.visuals → AiRunSurface`가 같은 수집기를 쓴다. 팀/후속 레인도 Pi 이벤트 계약을 그대로 받는다.
전체 프로젝트나 NPC 커맨드 본문을 이미지 기록에 복사하지 않는다. 최대 32×24 맵 크롭, 40개 이벤트 위치,
6개 검색 결과, 6개 수치 필드로 제한한다. 업로드 이미지는 당시 data URL(1MB 이하) 또는 내용 주소 ref를
보존한다. 리소스 ID를 나중의 현재 프로젝트에 다시 조회하지 않는다.

- 기본 보기에는 최근 이미지 작업 3개와 마지막 상태를 남긴다. 같은 도구의 반복은 같은 대상일 때만 묶는다.
  이미지 없는 기존 워커 이벤트는 기존 최대 네 줄 정책을 유지한다. 자세히/매우 자세히에서도 그림은 바로
  보이고, 도구 입력·결과만 별도 details로 펼친다. 오른쪽 팀 목록에도 최근 대상 썸네일이 붙는다.
- 맵 쓰기는 `변경 전 / 초안`, 실패는 `실패 시점`, 읽기는 `확인한 모습`으로 구분한다. 초안 그림을 실제
  적용/저장 성공 증거로 취급하지 않는다. 실제 적용 상태는 기존 실행/저장 receipt에서 확인한다.
- 맵은 편집기 타일 렌더러를 공유한다. **NPC는 맵 위 위치 마커**이며 별도 카드에서 실제 charset 한 칸을
  보여 준다. 게임 플레이 캡처라고 부르지 않는다. 아이템/장비/몬스터는 실제 소재와 해당 시점 수치를 표시한다.
  등록된 이미지가 없으면 수치 카드, 로드/캡처 실패 또는 보존 기간 만료면 누락 안내를 표시한다.
- 클릭하면 같은 작업의 그림들이 네이티브 dialog에 크게 열린다. `modalStack`을 등록하여 Escape는 이미지
  창만 닫고, 조수 큰 창은 유지한다. 키보드 초점은 원래 이미지 버튼으로 복귀한다.
- `activityMediaArchive.ts`의 별도 IndexedDB `oprn-ai-activity-media`에 불변 렌더 재료와 PNG Blob을 저장한다.
  텍스트 실행 기록에는 작은 참조만 들어간다. 7일/약 64MB, 메모리 256건/약 16MB 제한이며 배치 후 정리한다.
  `aiActivityMedia.ts`는 표시 수준이 생략이어도 들어온 재료를 3개 렌더 작업으로 나눠 PNG로 고정한다.
  이미지가 없는 옛 실행 기록은 복원하지 않는다. 텍스트 JSON 내려받기에 이미지 바이너리를 넣지 않는다.
- `regionSnapshot`의 선택적 `image` 인자는 업로드/이식 타일셋의 당시 아틀라스를 전달하기 위한 것이다.
  업로드 원본은 보존한 ref/data에서 읽고, 이식은 정확한 타일셋 사본으로 완전 베이크를 기다린다.
  실패한 이식 캡처를 원본 타일셋으로 대체하지 않는다.

브라우저 근거: `scripts/qa/ai-visual-feed.mjs`. 실제 편집기와 실제 도구 어댑터로 읽기·도로 쓰기·NPC·소재
검색·몬스터 실패/재시도·아이템 변경을 재생한다. 모델 전송만 결정적 스트림이며 원격 프로젝트 쓰기를 차단한다.
수정 이후 기존 이미지 불변, Blob 보관/새로고침, 큰 창/팀/확대/trace 입력과 결과, 1024px 넘침을 확인한다.

## 조수와 팀 크게 보기 (2026-09-21)

조수 `작업 표시` 행의 `ai-wide-open`(아이콘 + **크게 보기** 글자 버튼)은 현재 대화와 오른쪽 팀 패널을 하나의 큰 창으로 옮긴다.
확대 아이콘만 레일에 두면 발견하기 어려워 표시 수준 버튼 바로 위에 항상 보이도록 배치한다.
`aiAssistantWide.ts`가 원래 자리의 comment marker를 보관하고 **같은 DOM**을 이동·복원한다.
세션·실행·입력창·적용 버튼을 두 벌 만들지 않는다. 입력 초안, 실행 중 중지, 검색, 열린 로그,
선택한 팀원이 유지된다. 팀원이 아직 선택되지 않았으면 첫 팀원을 연다.

- 왼쪽은 대화·실행 기록·입력, 오른쪽은 팀 목록·팀원 상세·후속 대화다. 팀원 상세는 대화를 덮지 않는다.
- 큰 창은 기본 70:30이며 가운데 경계선을 드래그하거나 초점 후 좌우 방향키로 조절한다. Home/더블클릭은
  기본 비율로 돌아간다. 대화와 팀 상세는 각자 스크롤한다. 좁은 화면에서는 위아래로 배치한다.
- 표시 수준 버튼은 기존 노드를 큰 창 상단으로 이동하고 닫을 때 원래 위치에 복원한다. 오른쪽 중복 설정은
  큰 창에서 숨긴다. 팀 목록은 이름·상태·최근 작업을 행으로 표시하며 선택한 팀원 상세는 목록 아래에 둔다.
- 기록 카드를 중첩하지 않는다. Pi 보드를 붙인 요청은 중복 `작업 과정` details를 숨기고 결과·검토 결정은 유지한다.
  별도 경고나 설명이 전달되면 `추가 안내`에서 그대로 읽을 수 있다.
  입력은 기본 두 줄 높이에서 내용에 따라 늘어난다. 큰 창은 대화 가독성을 위해 카드 테두리를 줄인다.
- 창 버튼은 사용자 운영체제를 따른다(2026-09-27, `detectWindowControlStyle`). macOS·iOS는 제목 왼쪽에
  신호등(닫기·최소화·확대), 그 외(Windows·Linux)는 머리줄 오른쪽 끝에 Windows 캡션 버튼(최소화·최대화·닫기,
  닫기 호버 빨강)을 둔다. 최소화(`ai-wide-close`, `작은 패널로 돌아가기`)는 옛 `작게 보기 ↙`를 대신하고,
  닫기(`ai-wide-dismiss`)와 같은 `close()`를 부른다. 최대화(`ai-wide-maximize`)는 배경 여백·둥근 모서리를
  없애 화면을 채우고 `aria-pressed`로 상태를 알린다. Windows에서는 최대화 중 기호가 복원 모양으로 바뀐다.
- 최소화·닫기 버튼, 배경 클릭, Escape는 창만 닫는다. 작업 취소가 아니다. 원래 컨트롤로 초점을 돌린다.
- `modalStack`에 등록하여 위에 열린 설정 모달과 Escape 소유권을 공유한다. 창 내 Tab 순환을 제공한다.
- `27-assistant-wide.css`가 별도 레이아웃을 소유한다. 760px 이하는 한 창 안에서 위아래로 배치한다.
  열기 자체는 작업 표시 수준을 변경하지 않는다. 표시는 양쪽의 동일한 개인 설정을 따른다.
- 패널 dispose 시 큰 창을 먼저 복원한 후 팀 패널과 기존 구독을 정리한다.

브라우저 근거: `scripts/qa/ai-activity-levels.mjs`, 구 증거 캡처,
07-wide-compact.png(1440px/1024px, 같은 DOM·초안·검색 유지 및 Escape 초점 복귀).

## 작업 표시 네 단계와 별도 실행 기록 (2026-09-21)

- 조수 레일 아래 `작업 표시`는 `생략 / 간단히 보기(기본) / 자세히 보기 / 매우 자세히 보기` 네 버튼이다.
  드롭다운으로 숨기지 않는다. 현재 선택은 `aria-pressed`와 강조 테두리로 표시하고 팀원 상세에도 같은 버튼을 쓴다.
  `aiActivityPreference.ts`의 개인 키 `oprn:ai-activity-level`만 바꾼다. 실행 권한·모델·답변 예산은 바꾸지 않는다.
  신규·설정 없는 기존 사용자 모두 brief로 시작한다. 실행 중 전환은 같은 기록을 다시 그리며 재실행하지 않는다.
- `aiActivityView.ts`는 기본으로 최근 주요 단계 최대 네 줄과 현재 대기 상태를 표시한다. 반복 성공 도구는 묶고
  조회도 남긴다. detail은 개별 작업·담당·결과·시간, trace는 호출 ID·입력·구조화 결과·오류·모델/연결·단계 적용을
  보여 준다. 담당자/도구/오류 필터·내용 검색·최신 이동·JSON 내려받기를 제공한다. 50행씩 불러오고 payload는
  펼칠 때만 DOM으로 만든다. 새 이벤트는 변경 없는 행·열린 상세를 보존하며 강제 스크롤하지 않는다.
  brief는 짧은 타임라인, trace는 시간·담당·작업·상태·소요 열을 맞춘 목록이다. 좁은 패널은 시간·작업·상태만
  먼저 표시한다. 실행 ID와 정확한 시각은 행 상세로 옮긴다. 입력/구조화 결과는 해당 행을 펼쳐 읽는다.
- 단독/팀 Pi는 `TeamBoardState.trace`, 후속 레인은 `LaneState.trace`, 영역/기존 세션은 `AiWorkCard.recordActivity`를
  같은 렌더러로 보낸다. 팀원 상세와 작업 탭은 해당 actor만 투영한다. 기존 200행 보드 요약은 원본 기록이 아니다.
  패널에 별도 검토 안내가 있으면 보드의 적용/버리기 버튼을 중복 노출하지 않는다. 질문·오류·중지·검토 안내·변경 보기·
  되돌리기는 표시 수준 바깥이다. 과거 `작업 과정 기본 접힘` 설명은 이 정책으로 대체한다.
- `src/ai/activityTrace.ts`는 표시와 무관하게 실행별 최대 2,000행/약 2백만 문자(먼저 닿는 상한)를 보존한다.
  도구 시작/끝은 actor + call ID로 연결한다. 워커 어댑터도 이름별 FIFO 대신 호출 ID를 쓴다.
  `tool_end.result/durationMs`와 이벤트 시각은 선택적 전송 필드다. 구 워커의 요약만 있는 결과는 그 한계를 명시한다.
  모델 비공개 thinking 본문·프로젝트 사본은 보존하지 않는다. 인증 필드와 토큰을 가리고, payload의 크기/깊이/배열
  제한은 생략 표시로 알린다. heartbeat/stream은 actor별 최신 신호와 누적 횟수로 합친다.
- `activityTraceArchive.ts`는 별도 IndexedDB `oprn-ai-execution-records`에 기기 내 기록만 보관한다.
  최근 7일/20개 실행/약 10MB 상한이며, 프로젝트 identity로 조회를 격리한다. 페이지 새로고침 뒤 원격 프로젝트의
  같은 identity로 다시 열 수 있다. 일회성 dev/local session은 다른 identity로 시작하면 이전 실행이 섞이지 않는다.
  기록 쓰기 실패는 편집을 중단하지 않는다. 수집 전 과거 데이터는 복원하지 않는다. 기존 opt-in 진단 수집과 무관하다.
  실행별 serial을 비교하여 오래된 화면의 재렌더가 최종 상태를 덮어쓰지 못하게 한다.
- 초안 종료·실제 적용·저장은 구별한다. `aiActivitySave.ts`는 적용 직후 세대의 자동저장 상태만 관찰하고 저장을 유발하지
  않는다. 후속 수정·프로젝트 교체·오류·응답 미확인은 성공으로 표시하지 않는다. 저장 로그 실패가 작업을 막지 않는다.
- 화면 근거: `scripts/qa/ai-activity-levels.mjs` → `output/evidence/ai-activity-levels/`.
  실제 편집기에 결정적 Pi 스트림을 재생하여 220개 조회 이후 입력 복원, 실패/재시도 결과, 네 수준과 팀원 동기화,
  1024px 검토 버튼, 내보내기·IndexedDB 재로드를 확인한다. 라이브 모델 품질이나 원격 콘텐츠 저장을 검증한 것이 아니다.
  단위 계약: aiActivityTrace 계약, aiActivityView 계약 (이번 세션에서 Vitest 실행하지 않음).


## 첫 페인트 스타일 소유권 (2026-09-19)

에디터 부트 때 `aiSidebarWorkspace`(왼쪽 활동 막대)와 오른쪽 AI 도크·팀 사이드바를 먼저
마운트한다. 따라서 이 표면의 스타일은 데이터베이스 모달을 열 때 지연 로드하면 안 된다.
`src/styles/database/editor-startup-ai.css`가 기존 기능별 시트
(`assistant-*`, `tabs-b-assistant-panel/01–12`, `18–25` 및 각 `part-*`)를 원래 순서대로
`database` 레이어에 정적으로 가져온다. `src/styles/database/index.css`에는 이 묶음을
다시 가져오지 않는다. DB 레코드·모달 전용 시트는 계속 지연 로드한다.

첫 화면을 바꿀 때는 이 정적 매니페스트의 기하와 시각 규칙을 함께 확인하고,
데이터베이스 모달을 먼저 열지 않은 새로고침에서도
`.ai-chat-panel`, `.ai-composer`, `[data-testid="ai-team-sidebar"]`의 버튼·입력 컨트롤이
기본 브라우저 모양으로 보이지 않는지 캡처한다.

## 채팅 입력창 작업 설정 묶음 (2026-09-18)

`aiComposer.ts`는 입력창의 팀·적용 모드·자율성 선택기를 `작업 설정` 팝오버에 묶는다.
기존 컨트롤과 저장 콜백을 그대로 옮기며 실행 정책·기본값은 바꾸지 않는다.
닫힌 버튼에는 현재 적용 방식(기본/YOLO/자동/검토 후 적용/단계별 적용)을 표시한다.
팝오버는 AI가 할 일·변경 적용 방식·작업 인원의 이름과 설명을 제공한다.
팀 버튼은 기존 팀 메뉴로 전환한다. 설정/팀 메뉴에서 Escape는 보이는 작업 설정 버튼으로
초점을 돌린다. 다른 컴포저 팝오버와 배타적으로 열리고 기존 뷰포트 보정을 사용한다.
스타일은 `18-assistant-deck.css`의 `ai-chat-settings`가 소유한다.

브라우저 증거: `output/evidence/chat-composer-ux/`의 before/after/settings/team/compact PNG.
1440×1000 및 1024×768 실제 편집기에서 확인. 작은 화면 설정 상자는
x=8, y=278, 300×383으로 화면 안에 놓인다. 설정 변경·팀 메뉴 진입·Escape 초점 복귀와
입력 초안 유지를 확인했다. 기존 로컬 showcase에서 UI만 확인했으며 모델 실행·원격 쓰기는
하지 않았다. 세션 규칙에 따라 Vitest/전체 게이트는 실행하지 않았다.

## 검토 대기 액션은 작업 과정 밖에 둔다 (2026-09-18)

`aiPiAgentCommand`가 `검토 대기`로 끝나도 시공/검수는 이미 종료한 상태다.
`aiInlineWorkCard`의 접힌 details 안에만 적용 버튼이 있으면 사용자는 종료되지
않은 실행으로 오해한다. `aiPendingReview.ts`의 안내와 적용·변경 내용 보기·버리기
버튼은 `PiCommandSurface.appendReviewPrompt`를 통해 대화 로그에 직접 붙인다.
실행 기록은 계속 접어 둘 수 있다. 적용/버리기는 기존 보드·팀 액션과 같은
클로저를 사용하며, 적용 중 중복 호출을 막고 적용 실패 시 액션을 유지한다.

수동 적용 후 영수증은 원래 요청의 카드에 붙이고 `적용 완료`로 갱신한다.
새 `작업 중` 카드를 만들지 않는다. 버리면 같은 카드에 `버림`을 표시한다.
적용된 결과의 `hasPendingDraft`는 false다. 다음 요청은 이전의 별도 안내를 제거한다.

브라우저 증거: `scripts/qa/visible-team-review.mjs` →
`output/evidence/visible-team-review/`. 실제 편집기에서 팀 응답을 결정적으로 재생하여
접힌 과정 밖 버튼, 1024px 가시성, 적용 전/후 정본, 버리기, stale 적용 실패 후
재시도·버리기 노출을 확인한다. 맵 이름 변경을 쓰는 최소 QA 픽스처이며
라이브 모델의 집 생성 품질이나 원격 저장을 검증하는 스크립트는 아니다.


## 팀 초기 생성의 맵 사이 연결 계약 (2026-09-28)

새 프로젝트 마법사는 팀 모드로 돈다. 팀 모드는 맵마다 다른 담당이 자기 사본에서 짓고 도착 순서대로 병합하므로,
맵과 맵을 잇는 출입구는 한쪽 담당만 안다. 이음새는 메시지 문장이 아니라 프로젝트 데이터(`worldGraph` + 실제 transfer 이벤트)로 든다.

- 레시피: `teamWorkflows.ts` 첫 항목 `new-project`. 첫 project 작업이 `build_world` 로 노드·edge·빈 맵·출입구를 한 번에 만들고,
  그다음 맵별 `assign_map_agent` 를 병렬 배정한다.
- 담당 프롬프트: `src/ai/piAgent/worldSeams.ts` `describeMapSeams` 가 그 맵의 출입구와 다른 맵에서 오는 도착 칸을
  **병합본의 실제 이벤트**에서 읽어 시공·검수 담당 시스템 프롬프트에 붙인다. 이음새가 없으면 아무것도 붙이지 않는다.
- finish 게이트: `inspectWorldSeams` = `lintWorldGraph` + «계획한 맵이 시작 맵에서 문으로 닿는가». error 가 있으면 finish 를
  **한 번** 거절한다. 같은 오류 묶음으로 다시 부르면 받고 최종 보고에 `남은 맵 연결 오류 N건` 을 남긴다 — 고칠 수 없는 연결로
  팀이 영원히 못 끝나지 않게. `worldGraph` 가 없는 팀 작업은 검사하지 않는다.
- 병합 3방향화(`mapBundle.ts`): 시작 맵은 트리 루트라 그 묶음이 곧 모든 맵이다. 예전 병합은 묶음의 모든 행과 부분 트리를
  결과로 갈아 끼워, 시작 맵 담당이 늦게 끝나면 먼저 병합된 다른 담당의 맵·트리 노드를 출발 사본으로 덮었다(충돌 보고 없음).
  이제 출발 사본(`base`)에서 **바꾼 맵만** 옮기고 트리 자식도 3방향으로 합친다. 바꾼 맵이 그 사이 남에게도 바뀌었으면 뒤의 것이
  이기고 `conflicts` 로 알린다. 팀 런타임의 `conflicts` 는 묶음 전체가 아니라 실제로 바꾼 맵 기준이다.
- 검증: piAgentWorldSeams 계약, `test/piAgentMapBundle.test.ts`(루트 늦은 병합 2건),
  `test/piAgentTeamRuntime.test.ts` 「팀 초기 생성 — 맵 사이 연결 계약」 4건. 라이브 모델 실행으로 효과를 잰 증거는 아직 없다.


## 팀 분업 유즈케이스와 맵 밖 작업 배정 (2026-09-18)

> **팀이 조용히 혼자가 되던 길 (2026-09-28).** 활동 기록 실측: 2026-09-18 12:04 이후 일반 채팅 Pi 실행 67회 중
> 팀 실행 0회. 원인 후보와 조치: ① 마을 요청이면 `resolveVillageContract` 가 계약을 걸고 `runPiCommand` 가 계약이
> 있으면 팀을 껐다 → 이제 `classifyPlainPiTurn` 이 팀 설정일 때 계약을 걸지 않고, 팀 런타임도 실려 온 계약을 벗긴다.
> 그래도 팀이 단독으로 내려가면 채팅에 한 줄로 알린다. ② 검수 담당을 끄면 메뉴는 「완료 후 검토: 생략」인데 런타임은
> 400 으로 실행 전체를 거절했다 → 생략하고 최종 보고에 적는다. ③ Ultrabrain 계획 턴이 팀장 자리를 빌려 활동 기록에
> `pi:팀장` 으로 남아 단독 실행이 팀처럼 보였다 → `pi:계획` 으로 남긴다. 읽기 전용·질문 판정은 여전히 단독이다(의도).

`src/ai/piAgent/teamWorkflows.ts`의 레시피(현재 8가지 — 2026-09-28 new-project 추가)를 팀장 시스템 프롬프트에
실제로 삽입한다: 던전, 퀘스트, 게임 도입부, 전투 콘텐츠, 마을 생활감,
기존 게임 오류 수정, 게임 전체 번역. 각 레시피는 분업·선행 조건·A2A 협의·
통합 검수 기준을 포함한다. 키워드 분류기로 자동 모드를 바꾸는 기능은 아니다.

- `assign_task_agent(mode=read)`: 설계·대사안·용어집·검사 등을 배정.
  읽기 도구만 제공하고 반환 데이터에 변경이 있으면 병합 단계에서도 거절한다.
  2026-10-04부터 맵 소유권 규칙을 조회에도 적용한다. 맵 범위가 없으면 전체를 예약하므로 하나씩 실행한다.
  `report_task`의 산출물을 `check_agents`/`wait_agents`의 summary로 전달한다.
  읽기 사본은 시작 시점 기준이므로 후속 제작/최종 검수는 최신 사본으로 재배정한다.
- `assign_task_agent(mode=project)`: 공통 DB·오프닝·공통 번역문·빈 맵 준비를
  실제 작업 사본에 적용한다. 맵 묶음 병합으로 버려지던 최상위 변경도 보존한다.
  프로젝트 쓰기는 다른 맵/프로젝트 조회·시공·검수와 상호 배제한다.
  레코드별 병렬 병합은 제공하지 않는다. 기존 커밋/적용 게이트는 유지한다.
- 명시된 맵 범위나 읽기 전용 요청을 project 쓰기로 승격하지 않는다.
  맵 작업은 기존 `assign_map_agent`, 맵 검수는 `review_map`을 사용한다.
  read 배정에는 검수 프로필도 사용할 수 있다. 기본 제작 프로필의 소개를
  맵뿐 아니라 이벤트·DB·텍스트로 확장하며 저장된 사용자 프로필은 덮어쓰지 않는다.
- 비맵 배정도 진행 보드·A2A 주소·wait/check·최종 수거에 참여한다.
  `report_task` 누락과 읽기 작업의 변경 반환은 실패이며 결과를 적용하지 않는다.
  진행 중인 비맵 작업은 finish를 막고, 실패 결과는 최종 보고에 명시한다.
  실행당 비맵 배정 최대 64건, 산출물 보고 최대 16,000자. 긴 번역 등은 장별로 나눈다.
- 테스트: `piAgentTeamWorkflows` (실제 프롬프트 연결), `piAgentTeamRuntime`
  (직렬 설계→보고서→공통 텍스트 적용, 쓰기 잠금 양방향, 결과 보존, 권한 범위,
  보고서 누락/읽기 변경 거부). 라이브 모델의 7가지 완성품을 만든 증거는 아니다.


## 팀 내 A2A 메시징 (2026-09-18)

팀 런타임은 작업 중 팀장↔팀원·팀원↔팀원 직접 메시징을 제공한다.
외부 A2A 프로토콜 서버가 아니라 **한 Pi 팀 실행 안의 통신**이다.

- `scripts/lib/piTeamMessaging.ts`: 실행별 메시지함. `list_team_agents`,
  `send_team_message`, `read_team_messages`, `wait_team_messages`,
  `acknowledge_team_message`를 팀장·시공·읽기 전용 검수에게 제공한다.
  발신 주소는 도구 바인딩으로 결정하고, 수신 주소는 실행별 agentId다.
  종료된 담당자·다른 실행·자기 자신에게 보내는 메시지는 거절한다.
- 질문은 `kind: question`, 답은 `kind: reply` + 원본 `replyTo`로 연결한다.
  읽음과 반영 확인은 별개이며, `sent`에서 발신 메시지의 확인 상태를 조회한다.
  반영 확인도 발신자에게 알린다. 질문은 확인만 눌러서는 해결되지 않는다.
- `piAgentRuntime.ts`의 구독이 코어 `steer()` 큐에 수신 알림을 넣는다.
  현재 도구 경계 뒤 다음 판단에서 메시지함을 읽는다. 코어 steering은 아직
  실행하지 않은 도구 호출을 건너뛸 수 있으므로 모델은 남은 작업을 다시 판단한다.
  구독은 실행 종료·오류·중단 때 해제한다. 메시지는 편집 권한을 넓히지 않는다.
- `wait_agents`는 최대 10초만 기다리며 팀장 메시지/확인이 오면 조기 반환한다.
  팀장은 상태를 다시 확인하고 질문에 답해야 한다. `wait_team_messages`는
  최대 30초, 취소 가능하며 timeout을 응답이나 합의로 취급하지 않는다.
- 종료한 팀원을 메시지로 자동 재실행하지 않는다. 현재 담당자를 조회하거나
  팀장에게 후속 배정을 요청한다. 맵 in-flight 락·사본 병합은 그대로 유지한다.
- 미열람 팀장 메시지는 `finish`를 막는다. 남은 미확인 협의는 최종 보고에
  명시하며, 메시지와 반영 확인은 기존 팀장 활동 스트림에 `[A2A]`로 남는다.
  실행당 최대 256건, 본문 최대 4,000자. 초과는 조용한 잘림 대신 오류다.
- 검증: piTeamMessaging 계약, `test/piAgentTeamRuntime.test.ts`의
  외부↔실내 좌표 협의/팀장 질문 응답, 실제 Agent 루프의
  piAgentTeamMessaging 계약. 네트워크 없는 결정적 모델 스트림을
  사용하므로 라이브 모델의 자발적 분업·협의 품질을 증명하는 테스트는 아니다.


## 왼쪽 한 칸 — 검색 · 맵 · 타일 · 하단 링크 (2026-11-03, 아래 활동 막대 절을 대체)

사용자 결정(「화면 배치까지 공격적으로 바꿔야… 기능을 좀 없애도 상관없음」, 「초보자에게 어울리지 않는 것들은 공격적으로 빼도 좋아」):
승인 목업(`~/claude-viz/oprn-ui-redesign/mock-editor-*.png`)대로 세로 활동 막대를 없애고 왼쪽을 한 칸(기본 260px, 220~340)으로 쌓는다.

- 순서(`aiSidebarWorkspace.ts`): 검색칸 「맵·이벤트 찾기」(`map-tree-filter`, 입력 = 맵 트리 이름 필터 `setMapFilterQuery`,
  Enter = 맵·이벤트 찾기 창, 오른쪽 `⌘K` 글자 단추 = 명령 팔레트) → 「맵」 트리(`mapSidebarSection.ts`, 늘 보임,
  머리 단추·개수는 올렸을 때만) → 「타일 · 타일셋」 팔레트(`tilePalette.ts`) → 하단 링크 「진행」(`sidebar-progress`)·「기물」(`sidebar-props`).
- 하단 링크는 **서랍**을 연다: 맵·타일 자리를 잠시 덮고 「← 맵·타일」(`left-drawer-back`)로 돌아온다. 같은 링크를 다시 눌러도 닫힌다.
- ⌘K 에만 남은 것(`commandRegistry.ts`): 「화면: 맵 연결 보기」(`left-drawer-links`) · 「화면: 공방 열기」(`left-drawer-workshop`) ·
  「화면: 에셋 스토어 열기」(`left-drawer-store`) — 같은 서랍을 연다(`leftColumnDrawer.ts` 신호) — 와 「검사: 규칙 위반 보기」
  (`inspect-rule-violations`), 「화면: 왼쪽 열 접기/펴기」. 검사 칩(`sidebar-inspect`)은 위반이 1건 이상일 때만 검색칸 옆에 뜬다.
- 타일 섹션: 머리 「타일 · <타일셋>」(타일셋 이름 = 맵 설정 열기, `palette-tileset-name`)과 접힌 「붓 설정」(`palette-brush-settings-toggle`).
  도구 줄(`oprn-tile-toolbar`)·크기·모양·이웃 연결·구조 보조·선택 타일 칩·붓 보조/내 구조물은 모두 「붓 설정」 안에 있다(DOM 에는 늘 있고
  `hidden` 만 바뀐다 — 단축키·⌘K·제자리 갱신이 그대로 닿는다). 펼침은 `oprn:brush-settings-open` 에 저장(`brushSettingsDisclosure.ts`).
  검사 메뉴를 열면(`openSidebarInspection`) 먼저 편다. 맵 트리가 같은 열에 있으면 팔레트 머리의 맵 스위처(`sidebar-map-header`)는 그리지 않는다.
- 접힘(2026-11-28 갱신): 새 저장 키 `oprn:left-column-collapsed:v2` 로 첫 실행부터 펼쳐 시작하며(`＋ 새로 시키기` · `게임 전체` · 맵 밑 스레드 목록 노출), 지도 유효 폭이 `MIN_CANVAS_WIDTH_FOR_LEFT_COLUMN`(580px) 아래로 좁아지면 조수 창보다 왼쪽 열을 먼저 12px 손잡이(`left-column-restore`)로 자동 접는다(사용자 저장 선호는 보존). 「보기 ▾」 메뉴의 패널 항목은
  열의 `[data-left-pane]` 단추(왼쪽 열·진행·기물)를 비춘다(`workspaceBar.syncPanelItems`).
- 공방·스토어 큰 화면의 왼쪽 여백은 열의 실제 폭을 잰다(예전 고정 48px).
- 스타일: 열 겉은 `18-assistant-deck.css` 「왼쪽 한 칸」 절(`left-column-*`), 두 섹션과 스레드 줄은 `map/left-column.css`.
  높이(2026-11-29): 기본은 맵 트리가 내용 높이(최대 42%)이고 타일 팔레트가 나머지를 채운다. 경계(`left-palette-split`)를 드래그하면 팔레트 비율이 28–78%로 고정되고, 더블클릭하면 기본으로 돌아온다. 카드 칸은 그 높이를 얇은 스크롤로 쓴다. 맵 밑 스레드 줄은 들여쓴 제목과 상태 점이다.
- 회귀: `test/leftActivityBar.test.ts` · `test/leftDockPanels.test.ts`(배치·서랍·⌘K·접힘·스레드 목록·좁은 창 자동 접기), e2e 는 붓 도구를 누르는 스펙이 `oprn:brush-settings-open=1` 로 시작한다.


## 조수 중심 팀 활동 화면 (2026-10-04)

사용자 승인: 조수 중심 화면안으로 팀 모드 전체를 바꾸고 실제 편집기 증거를 MP4로 제공한다.
이 절이 아래 2026-09-18의 84px 원형 아바타 레일·외부 상세 패널 배치를 대체한다.

- `aiTeamSidebar.ts`와 `25-team-sidebar.css`는 오른쪽 팀 공간을 기본 300px, 1200px 이하에서
  260px로 사용한다. 작업이 없으면 기존 44px 설정 레일이다. 팀 요청·팀장 현재 행동·활동/대기/완료
  인원과 조수별 담당 맵·배정·현재 행동·최근 처리 결과·최근 활동 시각을 함께 표시한다.
- 실제 배정되지 않은 참여 설정 팀원은 「배정 전 / 팀장의 작업 배정을 기다리는 중」으로 표시한다.
  가짜 worker나 맵 예약을 만들지 않는다. 배정된 팀원의 `memberId`를 받으면 대기 카드를 실행 카드로
  대체하고 선택도 이어받는다. 종료 시 미배정 카드는 제거한다. 맵 소유권 대기를 추측하지 않는다.
- 조수 선택은 카드 아래의 같은 패널에서 배정·현재 행동·최근 영수증 세 건을 보여 준다.
  이 기본 관측 정보는 작업 표시 수준과 별개다. 기존 상세 기록 필터, 후속 초안·검토·중지·실패 재시도,
  Escape의 카드 포커스 복귀는 유지한다. 카드는 키로 재사용하며 시계만 매초 갱신한다.
- `aiTeamObservation.ts`는 기존 actor별 `ActivityTrace` 색인을 사용한다. 진행 도구·상태·모델 응답
  수신을 구분하고 모델의 비공개 thinking은 표시하지 않는다. heartbeat를 최근 작업으로 세지 않는다.
  같은 call ID도 actor별로 분리한다. 도구 종료는 처리 결과이며 적용·저장 성공으로 바꾸지 않는다.
- 크게 보기는 같은 DOM을 이동하며 초기 팀 공간을 60%로 배정한다. 대화/팀 비율은 기존 분리자로
  조절한다. 충분한 폭에서 카드 세 열을 사용한다. `aiTeamWorkPane.ts`의 명시적 스튜디오 작업 화면도
  같은 관측 함수를 사용해 현재 행동·최근 결과·활동 시각·배정을 보여 준다. 560px 이하 작업 공간은
  container query로 조수 카드를 위에, 활동 본문을 아래에 둔다. 상세 화면의 열 지정보다 우선한다.
- 새 공통 문구는 en/ja/zh 카탈로그에 포함한다. 맵 이름·배정 본문은 사용자 데이터로 번역하지 않는다.
- 실제 브라우저 관찰: `QA_BASE_URL=http://127.0.0.1:9861 node scripts/qa/ai-team-agent-centered.mjs`.
  구 verify-shots/ai-team-agent-centered, 원시 모델 이벤트, PNG와 MP4를 남긴다.
  실측: 실제 모델 팀 실행 17항목 확인. 최종 스튜디오 배치는 같은 실행의 수신 도구 기록을 재생해
  확인한다(`ai-team-agent-centered-layout.mjs`, 398px 본문 확보). 요약 MP4는 두 구간 출처를 표시한다.
  메모리 관찰 fixture의 조회 결과는 콘텐츠 제작·SQLite 정본 저장 증거와 구별한다.
  전체 gates/Vitest/typecheck는 사용자의 명시적 실행 지시 없이 돌리지 않는다.

### 팀 실행 명령 간소화 (2026-10-05)

AI 대화 창 자체도 상단 `ai-collapse`로 접는다. 왼쪽 도구 패널 열기로 위임하던 연결을
제거했고, `oprn:ai-panel-collapsed`를 첫 마운트부터 복원한다. `ai-collapsed-restore`는
44px 오른쪽 대화 레일에 남으며 상태·확인 필요 수와 적용 되돌리기를 보존한다.
접기/펼치기는 같은 데크·입력 노드를 유지하고 숨긴 대화 영역은 inert 처리한다.
`oprn:ai-panel-collapse`로 실제 도크 폭과 캔버스 폭 예산을 갱신한다. 팀 창의 접힘과는
독립적이며 명시적 조수 열기·사용자의 새 작업 진입은 기존 복원 경로를 사용한다.

오른쪽 팀 레일의 헤더 셰브론은 팀 창을 44px로 접고 펼친다. 명시적인 선택만
`oprn:ai-team-sidebar-collapsed`에 저장하며, 스트림 업데이트·새 작업은 자동으로 펼치지 않는다.
같은 조수 상세 노드·선택·지시 초안을 유지하고 접힌 본문에는 `inert`를 적용한다.
접힌 레일에도 펼치기 버튼과 활동 중 인원이 남는다. 팀 설정을 명시적으로 열면 펼친다.
큰 조수 창에서도 동일한 레일을 접을 수 있으며 분할선은 접힌 동안 사라지고 대화가 넓어진다.
편집기 레일의 크기 변경은 `oprn:ai-team-sidebar-collapse`로 캔버스 레이아웃·맞춤을 갱신한다.

실제 SQLite 팀 사용 실측에서 두 조수가 실패했는데 변경이 없다는 이유로 마지막 캡션이
「확인을 마쳤어요」로 끝나는 문제가 확인됐다. 변경 0인 종료도 최종 보드의 실패 상태를
캡션·실행 기록·실행 결과·반환값에 반영한다. 최상위 `team_report`는 대화의 최종 답변으로
보존하고, 런타임 finish 보고에는 프로젝트 작업과 맵 배정 양쪽의 실패 기록을 덧붙인다.

일반 지시는 Pi로 바로 실행한다. 팀으로 명시하려면 `team <지시>`를 입력한다. `/team`과
`/pi team`은 기존 기록·입력 호환용으로 지원한다. 별도 단어 경계를 확인하므로 `teamwork` 같은
일반 단어는 팀 명령으로 취급하지 않는다. 줄바꿈·탭으로 지시를 구분해도 같은 명령이다.
맵 범위는 `team 맵id,맵id <지시>`로 제한할 수 있다. 전송의 대기열 전체 예약과 실제 실행이
`parsePiCommand`의 같은 팀 판정을 사용한다. 지시 없는 `team`은 입력 방법을 안내한다.
팀 토글을 켜면 접두사 없이도 일반 지시를 팀으로 실행하는 기존 동작을 유지한다.
실제 `team` 입력의 브라우저 증거는 `verify-shots/ai-team-direct-command/`에 둔다.

`/goal <목표>`는 장기 캠페인 제작 명령이다. 저장된 팀 예산이나 짧은 프리셋 범위를 따르지 않고
최대 600턴·45분 런으로 전체 프로젝트를 예약한다. 실행 계약이 최소 10개 맵, 맵 간 실제 이동,
맵별 지형·랜드마크·상호작용 콘텐츠를 완료 조건으로 주입하며, 첫 실행이 10개보다 적게 만들거나
콘텐츠가 없는 맵을 남기면 현재 초안을 이어 받아 최대 두 번 추가 제작한다. 그래도 부족하면 완료로 보고하지 않고 미완료로
멈춘다. 시작 거점·외곽 경로·자연 지형·랜드마크·실내 시설·위험 지역·사회 공간·이동 지형·비밀 구역·결전 지역의
10개 역할 슬롯을 장르에 맞게 나눠 배정해 반복 생성을 줄인다. 새 게임 생성 프리셋도 내부적으로
`/goal 장르 프리셋: ...` 형식으로 시작한다. 직접 입력할 때는 `/goal 항구 지방을 탐험하는 RPG를 처음부터 만들어줘`처럼 목표 내용을 뒤에 쓴다.


## 빈 대화의 읽기 전용 프로젝트 제안 (2026-09-18)

- `aiProjectSuggestions.ts`가 왼쪽 빈 대화 안내를 대체한다. 현재 맵·프로젝트 상태를 1.5초 간격으로 확인하며, 접힘/다른 탭/브라우저 숨김/입력 중/대화 중에는 탐색하지 않는다. 사용자가 잠시 멈출 수 있다.
- `projectSuggestions.ts`는 현재 맵 이벤트(페이지·중첩 명령 포함)와 DB를 읽어 빈 판매 목록, 없는 이동 목적지, 적 만나기가 켜진 맵의 빈 적 그룹 목록 후보를 만든다. 의도적인 빈 설정을 오류로 단정하지 않는다. 재료나 후보가 없으면 제안을 억지로 생성하지 않는다.
- 후보가 달라질 때 기존 Pi companion에 단독 읽기 전용 요청을 보낸다. 최대 4턴/45초, 도메인은 core/map/event/database, 최소 재호출 간격은 60초다. 같은 후보 상태에 반복 호출하지 않는다. 현재 맵·프로젝트가 바뀌면 취소하고 늦은 응답을 무시한다.
- AI는 근거가 있는 후보 ID만 최대 3개 고른다. 출력의 임의 문장을 카드로 채택하지 않으며 반환된 프로젝트도 절대 적용하지 않는다. 연결 실패 시 명확하게 기본 검사 결과라고 표시한다.
- 위치 보기는 맵의 해당 위치로 이동한다. AI와 이어가기는 정확한 맵/이벤트를 담은 요청 초안을 입력창에 넣는다. 자동 전송하거나 수정하지 않는다.
- 넘긴 제안은 패널 수명 동안 프로젝트·맵·후보별로 기억하고, 관련 근거가 달라질 때만 다시 제안한다. 타일만 바꾸면 상점/이동 제안을 재호출하지 않는다. 기록을 영구 저장하는 기능은 아니다.
- 검증: projectSuggestions 계약, `scripts/qa/ai-project-suggestions.mjs`. 브라우저 검증은 기존 로컬 showcase에 테스트용 이동 이벤트만 메모리로 추가하고 원격 쓰기를 차단한다. `LIVE=1`은 실제 모델의 읽기 전용 응답을 사용한다. 증거는 `output/evidence/ai-project-suggestions/`와 `output/evidence/ai-project-suggestions-live/`.


## 진단 카드를 캔버스 오른쪽 아래 느낌표 버튼으로 옮긴다 (2026-09-21)

감독 지시: 「AI 추천이 여기 있으면 좀 어색한거같은데 … 차라리 오른쪽 아래에다가 뭔가
느낌표 버튼으로 만들고 거기에 뜨게 할까」.

**무엇이 어색했나.** 진단 카드가 왼쪽 AI 패널의 **빈 대화 첫 화면**을 차지하고 있었다. 그
자리는 「대화를 시작하는」 곳인데 대화와 무관한 진단 목록이 첫인상을 정했고, 대화를 시작하면
사라져서 「어디 있더라」가 됐다. 게다가 2026-09-20 에 「추천 함께 보기」 설정을 그 첫 화면에
묶어 두었으므로, 위치가 바뀌면 그 축도 함께 옮겨야 했다.

**지금 구조.** 표면은 하나다 — 캔버스 오른쪽 아래 `ai-suggestion-peek` 버튼 → 팝오버
(`aiSuggestionPeek.ts`). 카드는 그 팝오버 안(`ai-project-suggestions`)에만 산다. 왼쪽 패널
빈 화면 규칙(`.ai-chat-sidebar-welcome` 전용 5줄)은 그 자리를 쓰는 표면이 하나도 없어져 걷었다.

**위치가 캔버스 영역 안인 이유.** 오른쪽 아래는 팀 레일(84px, 「팀 작업 없음 / 팀 설정」)이 이미
쓰고 있다. `position: absolute` 로 `canvas-area` 안에 두면 레일이 시작하는 곳에서 자동으로
끝나 겹침 계산이 필요 없다(실측 1440×1000: 레일 왼쪽 1357px, 버튼 오른쪽 1340px).

**닫혀 있으면 살펴보지 않는다.** snapshot 의 `active` 가 `peek.isOpen()` 을 포함한다 —
보이지 않는 표면을 위해 1.5초마다 프로젝트를 훑고 모델까지 부르는 것은 낭비다. 버튼을 누르면
`suggestions.refresh()` 가 즉시 한 번 돈다(실측: 닫힘 상태 agent 호출 0회, 연 직후 1회).

**배지.** 카드 수를 `onCountChange` 로 알려 버튼이 「살펴볼 것 N개」를 말한다. 「넘기기」로
줄어드는 것도 즉시 반영되고, 마지막 카드를 넘기면 배지가 사라진다. 살펴볼 것이 있을 때만
버튼이 강조된다(늘 켜져 있으면 「비었다」와 구분되지 않는다).

**설정과의 관계.** 대기 화면 3분기(`quiet-gold` / `ink-only` / `map-first`)는 2026-09-23에 걷었다.
빈 대화 화면이 없어진 뒤 라디오가 정하던 것은 이 버튼을 숨길지뿐이었고, 「조수만 보기」와
「입력창만 보기」는 같은 일이었다. 버튼은 항상 보인다. `.ai-suggestion-peek[hidden] { display: none }`
한 줄은 그대로 둔다 — `display:flex` 가 `hidden` 을 이겨, 닫기 이외의 숨김이 생겨도 화면에 남던
실측이 있었다.

계약: projectSuggestions 계약 19건, `scripts/qa/ai-project-suggestions.mjs` 12검사
(팀 레일 비겹침·배지·위치 보기가 팝오버를 닫는지·마지막 카드에서 배지 소거 포함).

## 팀 설정 목록과 편집 화면 (2026-09-18)

- `aiTeamPanel.ts`의 설정은 원형 아이콘·이름·두 줄 소개·참여 스위치 목록으로 시작한다.
- 설정 행은 `ai-team-roster-member`를 사용해 오른쪽 74px 아바타 행 스타일과 분리한다. 기본 팀 이름/소개는 쉬운 말로 제공하며 저장된 사용자 명세는 덮어쓰지 않는다.
- 팀원을 선택하면 목록 대신 해당 팀원 편집 화면을 표시한다. 이름/역할/소개만 기본 노출하고 세부 지시·기능 범위·작업 횟수는 접힌 고급 설정에 둔다.
- 팀 운영 지침과 기본 팀 복원은 목록 아래 접힌 팀 운영 설정에 둔다. 최근 작업도 별도로 접는다.
- 편집 중 활동 버스 갱신으로 입력 DOM을 재생성하지 않는다. 이름 변경은 현재 초안에 병합하므로 다른 필드 수정이 유실되지 않는다.
- 브라우저 재현: `scripts/qa/ai-team-settings.mjs`, 증거 `output/evidence/ai-team-settings/`.

## 팀 초안 격리와 최종 보정 (2026-09-18)

`aiPiGhostBridge`는 실행별 소유권으로 전역 미리보기를 보호한다. 새 실행은 이전 표시를
비우고, 이전 실행의 늦은 이벤트·타이머·dispose는 새 표시를 변경하지 못한다.
팀원별 증분 출처를 기록해 실패한 팀원의 변경을 철회한다. 최상위 done 및 검토 진입 시
`reconcile(merged.project)`로 최종 수용 결과를 표시한다. 하위 done의 전체 프로젝트는
다른 팀원의 변경을 덮어쓸 수 있으므로 최종 결과로 취급하지 않는다.

## 실행별 변경 장부 — «이번 실행이 바꾼 것» 은 남의 변경을 빼고 잰다 (2026-11-30)

실시간 적용 체크포인트의 ACK 는 편집기가 지금 스토어 위에 3-way 로 얹은 결과(`aiPiPublication.ts` → `applyProposedProject` 의
`rebase`)라, 그 사이 사람이 고친 기물·타일이나 다른 실행이 놓은 사람이 섞여 워커의 `ctx.project` 로 돌아온다. 워커가 그 병합본을
받는 것은 **그대로 둔다** — 다음 체크포인트의 계보(`rebase.lineage`)가 그 병합본이라, 워커가 제 사본만 들고 있으면 다음 체크포인트가
남의 변경을 «되돌림» 으로 보내 3-way 가 그것을 지운다. 틀렸던 것은 그 뒤 «이번 실행이 바꾼 것» 을 실행 시작 사본(`request.project`)과
비교해 잰 쪽이다(t87u 로그: 남의 NPC 에 칩·얼굴을 만들고, 사람 편집이 `map_delta` 로 AI 시공처럼 다시 흘렀다).

| 조각 | 자리 | 계약 |
| --- | --- | --- |
| 장부 | `src/ai/piAgent/runLedger.ts` | `absorbForeignChanges(runBase, sent, ack)` 가 ACK 가 보낸 사본과 다른 맵 자리만 기준선에도 옮긴다 — 기준선↔`ctx.project` 비교에 이 실행의 몫만 남는다. 칸 배열은 칸 단위(이 실행이 맵 크기를 바꿨으면 좌상단 기준 좌표로 잇는다), 이벤트는 id 단위, 사전(스택·relief)은 열쇠마다 같은 규칙이다 — 전송용 `map_delta` 의 «층 통째» 증분을 쓰면 이 실행이 고친 칸까지 묻힌다. 남이 새로 만든 맵(보낸 사본에도 없던 맵)은 통째로(복제) 들어가고, 이 실행이 만든 맵은 건드리지 않으며, 남이 크기를 바꾼 맵은 ACK 쪽이 이긴다. 받은 맵 사전은 고치지 않는다(첫 기준선은 `request.project.maps` 자체). **맵 밖 키는 옮기지 않는다**(키 통째로 옮기면 같은 키 안의 이 실행 몫까지 묻힌다). |
| 워커 | `scripts/lib/piAgentRuntime.ts` | 체크포인트마다 `runBase` 를 굴리고 시공 섀도우(`ghostShadow`)에도 같은 증분을 조용히 옮긴다 — 남의 변경은 `map_delta` 에 다시 실리지 않는다. 사람 만들기(`misfitCharacters`·`facelessNewAppearances`·`facelessFitCharacters`)·배치 품질·실내 완성 검사가 `runBase` 와 비교한다. 최종 `done`(`changedKeys`·적용)은 그대로 `request.project` 기준이다. |
| v2 | `src/ai/v2/shared/env.ts` `runBaseOf(env)` | 끝맺음 관문(`gameFindings`·`variationStructureProblems`·«하나도 안 바뀜»)과 이미 있던 문제 열쇠(`afterMain.refreshBaselineKeys`, 기준선이 바뀌면 다시 잰다)가 이 기준선을 쓴다. |

같은 맵 겹치는 실행은 이미 `mapRunLocks`(맵·영역 잠금)가 거절하고, 발행은 `aiPiPublication` 의 줄(queue) 하나로 차례대로 적용된다 —
섞여 오는 남의 변경은 주로 사람 편집과 겹치지 않는 영역 실행이라 줄 세우기를 더하지 않았다. 검은 화면 깜빡임(캔버스 resize)과는 무관하다.


## 조수 채팅은 Pi 하나다 — 세션 경로를 걷어냈다 (2026-09-11)

첫 프로젝트 기획 핸드오프(2026-10-03)는 입력창 요약과 모델 지시문 전체를 분리해 보내며,
연결 캐시의 `checking` 결과로 자동 실행을 포기하지 않는다. `projectInterviewStartup`이 인증 조회를
기다리고 연결 복구를 구독한다. 실행 대기 표시는 `projectInterviewExecutionClaim`이 Pi 캡처 전에
저장하고, 워커 시작 전 전송 실패에는 복구한다. 패널 boot target은 기록 복원과 유휴 턴을 기다린 뒤
분류 전에 슬롯을 잡는다. 장르 기획은 집/마을 그래픽 선택을 다시 요구하지 않는다.
상세와 브라우저 증거 범위는 `editor-genre-packs.md`의 «Confirmed brief automatic execution»을 따른다.

조수 세션이 deprecated 되면서 «어느 루프로 가는가» 를 답하던 경로 enum(`session` · `pi-agent`)이
사라졌다. 남은 축은 둘뿐이다: **무엇을 해도 되는가**(자율성 다이얼 → Pi 노브)와 **몇 명이 도는가**
(`AiConfig.piTeam`).

| 표면 | 값 | 소유 |
|---|---|---|
| 실행 계획 | `readOnly` · `planOnly` · `maxTurns` · `thinkingLevel` | `resolvePiRunPlan`(`src/ai/piAgent/executionRoute.ts`) ← 자율성 다이얼 |
| 팀 | boolean | `AiConfig.piTeam` — 실행 계약은 유지하되, 2026-10-12부터 컴포저 팀 토글(`ai-composer-team`)과 설정 `ai-config-pi-team`은 사용자 UI에서 숨긴다 |
| 명시 입력 | `/pi …` · `/team …`(= `/pi team …`) | `parsePiCommand` — 언제나 최우선. 다이얼의 읽기 전용·계획보다 **세다** |

- 팀 모드는 일반 동작 항목에서 숨기며 고급 시트에서 고른다. 예전에 저장된 `piTeam` 값과
  명시적인 `/team` 입력은 실행 호환성을 위해 유지한다. 실표면 회귀는 `test/e2e/ai-route-team.spec.ts`에서
  UI 부재와 `mode: "team"`·`mode: "single"` 요청을 함께 확인한다.
- 질문(다이얼 「읽기 전용」)·계획(「확인」)은 세션이 아니라 Pi 가 맡는다: `readOnly` 는 요청에 실려
  워커가 쓰기 툴을 주지 않고(`readOnlyTools` + 시스템 프롬프트 한 줄), 계획 턴은 지시문 머리에 계획
  지시가 붙는다(`PLAN_ONLY_PREFIX`). 바뀐 것이 없으면 그 턴의 **답·계획 본문**을 assistant 말풍선으로
  남긴다 — 보드의 220자 한 줄이 답이 되면 질문 모드가 쓸 수 없다.
- **계획 → 실행 이음매 (2026-10-02, `src/ai/piAgent/planExecution.ts`):** 계획 턴은 자기 답 첫 줄에 「이번 실행은 읽기 전용
  단계이므로 프로젝트를 수정하지 않으며…」를 자주 적고(실측 22판 중 15판), 그 답이 `withUltrabrainPlan` 으로 실행 턴 지시문에 그대로 붙는다.
  실행 모델이 그 말을 지금 턴 얘기로 읽고 읽기만 한 뒤 계획을 다시 써서 끝낸 판이 있었다(qa:game 복수극 6판 중 2판, 쓰기 0건).
  ① `withUltrabrainPlan` 이 계획 앞에 `PLAN_EXECUTION_PREAMBLE`(「지금은 실행 턴, 계획 속 읽기 전용은 앞선 턴 기록」)을 못 박고
  제목을 「Ultrabrain 실행 계획(앞선 계획 턴의 기록):」으로 바꿨다. ② 동반 런타임(`scripts/lib/piAgentRuntime.ts`)은 지시문에 그 제목이 있는데
  첫 프롬프트가 바뀐 것 0으로 끝나면 `PLAN_EXECUTION_REKICK` 로 **한 번만** 되민다(`execution_status` `plan_execution_rekick`).
  계획 없는 턴(질문·짧은 수정)은 건드리지 않는다. 회귀: `test/piPlanExecutionRekick.bun.test.ts`. 세션 경로의 `zero-change-rekick` 과 같은 자리다.
- **do 레벨의 질문 발화는 의도 선언이 읽기 전용으로 승격한다 (2026-09-12 복원):** `plainPiTurn` 이
  다이얼이 쓰기를 허용할 때만 `declareIntentCached(createLlmIntentDeclarer())` 를 부르고
  `intent.mode === "question"` 이면 `plan.readOnly = true` 로 덮어 Pi 를 단독·읽기 전용으로 돌린다.
  세션 경로의 `mode=question → ask` 승격이 Pi 이관(2026-09-11)에서 빠져 「균형」 질문 턴에 쓰기 툴이
  달려 갔던 구멍을 메운다 — 툴 목록 수준 강제라 모델 선의에 의존하지 않는다. 분류는 **원문 발화**만
  본다(컨텍스트 footer·도구 지시 제외), 실패·지연은 폴백 `mode:"other"` 이라 작성 요청이 읽기 전용으로
  새지 않는다(6초 타임아웃, 캐시 TTL 90초). 승격 시 시스템 줄로 사용자에게 알린다. 명시 `/pi` 는 이
  분류를 거치지 않는다 — `runPiTurn` 진입 전에 `plainPiTurn` 에서만 부른다.
- **초기 노출은 의도 기반 툴 이름 목록이다 (2026-09-19):** `plainPiTurn`이 공유 후보 조립기의
  core/조회/선언/adventure/자연어 후보를 `initialToolNames`로 보내고, `runPiCommand`가
  동반 서비스 요청에 보존한다. 큐·프로젝트 시작·브리지 입력도 같은 경로다. 워커는 검색 결과를
  다음 라운드에 추가하고 빈 검색이면 허용된 전체 카탈로그로 복귀한다. 읽기 전용과 역할별
  `toolNames`는 이 확장으로 넘을 수 없다. 이전의 도메인 단위 노출은 팀 역할·명시 호출에
  남아 있다. 실패한 의도 선언은 전체 후보로 시작한다. 상세·검증 근거는 `editor-ai-tools.md`
  「Hybrid native tool exposure」를 따른다. `AssistantSession`만 수정하고 일반 채팅을
  검증했다고 보고하지 마라 — 기본 채팅은 그 세션을 실행하지 않는다.
- 변경-0 종료의 보드 phase 는 **「완료」**(`markTeamBoardDone`)다 — 「적용됨」은 `applyProposedProject` 가
  실제 커밋한 실행에만 쓴다(2026-09-12 실측: 질문 턴이 「적용됨」 배지 + 실패 톤 캡션으로 끝났다).
  답이 남은 턴은 본문 말풍선을 시스템 줄(「프로젝트는 바뀌지 않았습니다」) **앞에** 붙인다. 보드 행의
  지시가 보드 지시와 같으면 echo(`ai-team-task`)를 그리지 않는다 — 단일 실행에서 같은 문장이
  카드 제목·행·말풍선에 세 번 나오던 것을 막는다.
- 옛 blob 의 `executionRoute: "pi-team"` 은 **팀 비트**로 승격된다(`loadAiConfig`,
  `LEGACY_PI_TEAM_ROUTE`). `session`·`pi-agent` 는 둘 다 «Pi» 이므로 버린다. 이 승격이 이 변경의
  유일한 데이터 위험이고 piAgentExecutionRoute 계약 가 세 값을 전부 고정한다.
- Pi 적용은 조수 세션과 같은 **영수증 카드**(`ai-change-card`, 지금 → 적용 후 두 장)를 남긴다: Pi 명령이
  재료(`PiChangeReceipt`)를 넘기고 패널이 그린다(`showChangeReceipt` → 로그 + 스튜디오 「변경」 탭 +
  되돌리기). 검토 카드에서 적용해도 같은 경로다.
- **결정 자리에 비교가 먼저 선다 (2026-09-14):** 기본값 `piApply: "review"` 에서 검토 카드는 문장·칩·버튼만
  그렸고, 비교는 「적용」 을 누른 **뒤에야** 나왔다 — "부탁했는데 before/after 가 안 보인다" 의 첫 자리다.
  이제 `runPiCommand` 가 검토 단계에서도 같은 카드를 «적용 전» 상태로 만들어 `board.setReview({preview})`
  로 넘기고, 보드의 검토 카드가 그 자리에 그대로 세운다(칩 줄은 카드가 대신하므로 따로 그리지 않는다).
- **순수 Node ESM AI 워커 (2026-11-28):** `@oh-my-pi/*` 및 Bun 단일 바이너리(`Bun.serve`)를 제거하고 공식 `@earendil-works/pi-ai` · `@earendil-works/pi-agent-core` 기반 단일 ESM 번들(dist-electron/ai-worker.mjs)을 Electron 자체(`ELECTRON_RUN_AS_NODE=1`) 또는 Node로 실행한다. 실행 상한은 `piAgentRuntime.ts` 의 `timeoutMs`(기본 10분)가 맡는다([release-and-version.md](release-and-version.md)).
- **침묵을 없애고, 남은 침묵은 고장으로 읽는다 (2026-09-14):** 유휴 타임아웃을 끄는 것은 10초짜리 컷을 다음 층의
  300초짜리로 뮸 것뿐이고(Node `fetch` → undici `bodyTimeout`), 「5분 넘게 침묵했는지」를 **알 방법이 없다**는 것이
  더 큰 문제다. 세 겹으로 나눠 닫았다.
  - **내용 — 델타 중계(`src/ai/piAgent/deltaRelay.ts`).** pi-agent-core 는 모델을 **스트리밍으로** 부르고(`streamSimple`)
    델타마다 `message_update` 를 내며, Antigravity 제공자는 `includeThoughts` 로 **생각 델타까지** 흘린다. 그런데
    `piAgentRuntime` 은 `turn_start`·`tool_execution_*`·`message_end` 네 가지만 중계하고 이 이벤트를 버렸다 —
    즉 데이터는 워커 문 앞까지 초 단위로 닿고 있는데 문을 안 열어준 것이었다. 이제 `delta` 이벤트로 1초씩
    합쳐 보내고(보드가 이미 1초 티커로 다시 그리므로 그보다 잔 간격은 보이지 않는 렌더만 늘린다), 보드는
    「생각 중 · …」 한 줄로 그린다. 순서 계약: 턴·툴·응답 끝 직전에 `flush()` — 안 하면 조각이 완성문 뒤에 도착한다.
  - **맥박 — 워커 heartbeat(`scripts/lib/piAgentStream.ts`).** `/agent/run` 응답 본문을 이 모듈이 만들고,
    줄 사이가 비면 `PI_AGENT_HEARTBEAT_MS`(5초)마다 `{type:"heartbeat"}` 를 끼운다. 델타가 안 나오는 구간
    (첫 토큰 전 대기, 긴 툴 실행, 팀장의 `wait_agents`, 생각 요약을 숨기는 모델)에서도 와이어는 안 비운다.
  - **판정 — 브라우저 워치독(`client.ts`).** `PI_AGENT_STALE_MS`(30초, heartbeat 의 6배) 동안 줄이 하나도 안 오면
    리더를 취소하고 「워커가 응답하지 않습니다」로 끝낌다. 이제 **침묵은 정상이 아니다** — 생각하는 중이면
    heartbeat 가 오기 때문이다. 이게 없으면 죽은 워커를 10분 상한까지 「실행 중」으로 띄우게 된다.
    단, **타이머가 제때보다 늦게 울렸으면 침묵은 페이지 쪽이다**(주 스레드가 막혀 줄을 못 읽었다). 그때는 heartbeat 두 번만큼
    더 듣고 판정하며, 줄 처리 시간은 침묵에 넣지 않는다(2026-10-05: 편집기 86초 멈춤 뒤 워치독이 먼저 울려 살아 있는 팀 실행을 끊었다).
  - **실행 도중 키 갱신 — `scripts/lib/piWorkerKeys.ts`.** 호스트는 실행 시작 때 키를 한 번 풀어(남은 수명 ≥15분) 워커에 넘긴다.
    15분보다 긴 실행(팀 첫 생성은 흔하다)은 중간에 pi-ai 의 「OAuth token expired before request」로 에이전트가 죽었다.
    이제 호스트(`ohMyPiPiAi.mjs` `keepWorkerKeysFresh`)가 실행 중 5분마다 키를 다시 풀어 워커 `POST /agent/keys` 로 밀고,
    `piAgentRuntime` 의 `getApiKey` 는 요청마다 `providerApiKeys` 를 다시 읽는다. 워커에는 여전히 인증이 없다.
  - **체크포인트 거절 중 실행을 잇는 것 — 두 가지뿐.** 적용 검증 거부(`적용 실패(commit-rejected)`)와 맵 소실 확인의 「그만두기」
    (`PI_MAP_LOSS_DECLINED_PREFIX`)는 그 쓰기만 되돌리고 도구 실패로 모델에게 돌려준다. 같은 맵 소실은 두 번 묻지 않는다(`aiPiPublication`).
    권위·기준선·단계 중단은 그대로 실행을 멈춘다. 워커가 거절을 받아 넘기고 `done` 을 보냈으면 `client.ts` 는 첫 거절로 실행을 실패 처리하지 않는다.
    팀 발행 줄(`piTeamRuntime` `publication`)은 거부된 발행 뒤에도 다음 팀원을 받는다 — 2026-10-05 스트레스 g-ashen-chase 에서는
    builder-1 의 빈 맵 삭제를 거절하자 builder-2~8 이 확인 창 없이 첫 쓰기마다 같은 거절로 죽었다. 계약: `test/piApplyModes.bun.test.ts`.
    팀장은 `wait_agents`·`check_agents` 결과의 `userDeclined` 로 거절을 안다 — 모르면 「요청 일부가 안 됐다」고 보고 같은 요청을 다시 배정했다
    (p-team-delete-declined: 「작은 숲」 맵을 한 벌 더 짓고 35분 시간 초과). 계약: `test/piAgentTeamRuntime.test.ts`.
  - **팀장은 살아 있는 작업 사본을 읽는다(`liveProject`).** 팀장 읽기 도구(`get_map_region`·`get_database_records`·`run_lint`)는
    예전엔 시작 사본만 봤다 — 팀원이 맵을 만들어도 「maps 1건」·「맵을 찾을 수 없습니다」라서 같은 일을 다시 배정했다(2026-10-05 r8: 「작은 숲」 세 벌).
    `runPiAgent({ liveProject })` 는 도구가 도는 동안만 최신 사본 복제본으로 바꾸고 끝나면 제 사본으로 되돌린다 — 실행 끝 배치 품질·마을 검사가
    팀원 변경을 팀장 변경으로 읽지 않게. 쓰기 도구가 있는 실행에는 주지 않는다.
  - **워커 안의 `event_command_assist`.** 이 도구는 안에서 LLM 을 한 번 더 부른다. 워커(순수 Node ESM ai-worker.mjs)에는 편집기 동반 서비스 주소가 없어
    기본 주소(상대 `/v1`)로 매번 「fetch() URL is invalid」였다. `piAgentRuntime` 이 실행의 제공자·키로 부르는 `eventAssistChat` 을 넘긴다.
  `heartbeat` 는 보드 앞에서 버려진다(`aiPiAgentCommand` 의 `wrap` · Ultrabrain 계획 핸들러) — 5초마다 행 전체를
  다시 그릴 이유가 없다. 커버리지: `test/piAgentStreamLiveness.test.ts`(델타 합침·순서·상한, heartbeat 흐름,
  워치독 두 방향, 보드의 delta/heartbeat 처리). 대조 실측: heartbeat 를 빼면 그 테스트가 15초 타임아웃으로,
  `onStale` 을 비우면 워치독 테스트가 같은 모양으로 죽는다.
- **남은 세션 호출자**(deprecated 재고): 선택 영역 작업·영역 생성기(`runRegionTask`/`runOperatorTask`),
  클러스터 AI 모달, 조수 QA 브리지(`aiAssistantBridge` — DB AI 바가 이걸 쓴다), 벤치마크/QA 스크립트.
  각자 표면의 엔진이라 조수 창 경로와 무관하고, Pi 이관은 별도 작업이다.

## 단독 작업은 결과 중심으로 표시한다 (2026-09-14)

`aiTeamBoard.ts`의 단독 실행은 기본적으로 접힌 네이티브 `details` 「작업 기록」이다.
사용자 지시 제목·Pi 배지·시공 행·툴/시간 합계를 기본 화면에서 반복하지 않는다.
팀 모드는 기존 보드를 유지한다. 기록 요소는 상태 갱신에도 같은 DOM을 유지하므로
사용자가 연/닫은 상태가 보존된다. 1초 ticker는 시간 합계만 갱신하고 행을 재생성하지 않는다.

- 적용 전 비교와 적용/버리기 버튼은 `details` **밖**에 있다. 오류 본문도 접지 않는다.
  도구 오류 수·검토 지적은 접힌 요약에 남는다. 검토 해제 시 버튼 DOM도 제거한다.
- 단독 적용 결과는 영수증 하나로 전달한다(영수증을 표시할 수 없는 호출자는 시스템 문장).
  보드 footer와 채팅에 같은 완료 문장을 중복하지 않는다. 단독 결과 제목은 「변경 내용」이며
  기술 수치·내부 맵 ID로 만든 제목은 생략한다. 실제 실행 로그/보드 상태 데이터는 유지한다.
- `aiTeamPanel.setEnabled`는 컴포저 팀 토글·설정 모달과 동기화된다. 팀이 꺼져 있고
  실제 팀 작업이 없으면 레일 아래 팀 패널을 숨긴다. 명시 `/pi team`은 설정과 무관하게 표시한다.
  다음 단독 작업에서 이전 팀 상태를 지운다. 채팅 패널 해제 시 팀 패널 구독도 해제한다.
- 브라우저 재현은 `scripts/qa/ai-routine-edit.mjs`: 네이티브 summary의 Enter 열기/닫기,
  팀 토글, 적용·되돌리기·버리기, 1024×768·1280×800·1440×900 비교·버튼 가시성을 검증한다(편집 모드는 2026-09-27 삭제).
  증거 `output/evidence/ai-routine-edit/compact-<width>-<mode>.png`. 모델 전송은 모킹한다.
  단위 회귀는 `test/piAgentTeamBoardRender.test.ts`와 기존 Pi 실행/컴포저 테스트.


## 단순 생성·수정은 계획 필요 여부로 실행한다 (2026-09-18 갱신)

평문 채팅은 기존 `declareIntentCached` 결과를 재사용한다. 오류 없이 `source: llm`,
`mode: create 또는 modify`, `needsPlan: false`, `clarify: null`이면 `PiRunPlan.routineEdit`를 넘긴다.
생성이라는 이유만으로 계획 불필요 판정을 뒤집지 않는다. 분류 지침은 「이 맵에 집을 만들어라」를
현재 맵의 단일 시공으로 명시하고, 생성에도 기존 대상 맵 ID를 선언하도록 한다.
집 한 채의 도구가 부속 실내·출입구까지 만드는 것은 별도 계획의 근거가 아니다.
새 분류 호출·설정·키워드 판정은 없다. 기존 의도 선언 내부의 요청 범위 감사 호출은 유지한다.

## 모호한 새로 짓기는 묻지 않고 넓힌다 (2026-11-03)

「마을 만들어줘」「던전 만들어줘」「숲」「집」「성」처럼 대상만 말한 요청은 의도 선언이 `widenSubject`(village·dungeon·forest·house·castle)를 적고 `clarify:null` 로 둔다.
`classifyPlainPiTurn` 은 `src/ai/vagueWidenCatalog.ts` 의 장면 수식어 중 **이 프로젝트에 그림이 있는 것**만 남기고(필요한 타일셋·구조 키트·버들항 던전 어댑터 종류 — `feasibleModifiers`),
같은 프로젝트에서 쓴 장면(저장된 맵 이름에 장면 이름이 남는다 + 이 세션에서 고른 것)을 피해 무작위로 하나를 고른다.
고른 장면의 짓는 법은 의도 노트 맨 앞에 가고, 입력창은 「언덕 위 풍차 마을로 만들게요. 다른 느낌이면 말해 주세요.」 한 줄을 띄우고 기다리지 않고 실행한다.
고를 장면이 없으면 넓히지 않고 원래 경로로 간다. `widenSubject` 가 없는 되묻기(실내/야외가 갈리는 「방 만들어줘」 등)는 그대로 묻는다. 활동 로그 첫 줄에 `widen=<주제>` 와 ` · 넓힘 <장면 id>` 가 남는다.

**그림 도안 먼저 (AI 설정, 기본 켬 — 설정에서 끌 수 있다, 2026-11-04).** `AiConfig.imagePlanBuild` 가 `false` 가 아니고(저장은 `false` 만 한다) 이 턴이 넓힌 장면이면, 입력창(앞 턴 `send` 와 맵별 대기열 실행 둘 다)이 짓기 전에
`src/editor/imagePlanMockup.ts` 로 **ChatGPT 이미지 모델(codex-image-default)** 에 맵 도안 한 장을 청한다 — 이 기능의 도안은 설정의 그림 경로와 무관하게 ChatGPT 로 고정이고 Google(Antigravity)은 대체 경로로도 쓰지 않는다(한도 소진으로 도안이 조용히 빠진 일이 있었다, 오너 지시 2026-11-04). 프롬프트는 `src/ai/imagePlan.ts imagePlanPrompt` — 집은 실내 평면도, 던전·성은 방 평면도, 그 밖은 바깥 탑뷰.
받은 그림은 긴 변 768px JPEG 로 줄여 첫 요청 참고 그림(`userImages`)으로 싣는다. 그림만 붙이면 조수가 빌더를 기본 인자로 불러 도안이 사라졌으므로(실측), 도안 위에 칸 번호 격자를 그려 비전 모델이 배치를 JSON 으로 읽게 하고(`imagePlanReadPrompt`), 그 값을 빌더가 이미 받는 인자로 바꿔 노트로 싣는다: 마을 `author_beodeul_town`(layout 자리·landform·tiers·water·exits), 숲 `author_forest_route`(designs[0]), 던전·성 `author_dungeon`(rooms[]{id,kind,x,y,w,h} + links — 방 자리를 주면 `dungeonKit/layoutPositioned.ts` 가 그 자리에 놓고, 겹침은 가까운 빈자리로 밀며 「고침:」 줄을 남기고, 통로는 곧게·ㄴ자로 잇는다). 조수는 이 인자를 그대로 보낸다.
그림 계정이 없으면 「그림 도안은 건너뛰었어요 — …」, 요청이 실패하면 「…도안 없이 지어요」, 배치를 못 읽으면 「도안 그림만 보여 주고 지어요」 한 줄을 채팅에 남기고 그대로 짓는다. 그림을 못 읽는 엔진(로컬 CLI)은 `firstPromptImages` 가 글만 보낸다.
기본 켬: 도안 일치도(눈가림 「이 맵이 도안을 따랐나」 1~5, 도안이 조수에게 닿은 10판)가 켬 2.8 · 끔 1.9(켬 우세 7 · 같음 3 · 열세 0), 마을 지형 단 일치 0.72/0.38·0.89/0.62, 물 IoU 0.49/0.00·0.41/0.01 라서 켠다. 도안을 그리는 동안 상태 줄에 「그림 도안 그리는 중(약 1분)…」 이 보이고, 계정이 없거나 실패하면 채팅에 알리고 도안 없이 짓는다.
한계(빌더 입력이 없다): 마을 폭포는 강으로 그려지고 한옥 지붕·장터 가판·큰 나무는 칩셋에 없으며, 숲 빌더에는 절벽 단·정자 입력이 없고, 던전은 방 위치를 따르지만 이웃한 방이 붙고 링 모양 재현은 불완전하다. 측정과 그림은 http://mdc-server:18301/assistant-ramps-imageplan.html .
**도안 장 수 (`AiConfig.imagePlanCandidates`, 기본 1, 2026-11-05).** 설정 「도안 장 수」에서 2~3장을 고를 수 있다 — `imagePlanMockup.ts` 가 도안을 동시에 그리고 비전 판정자가 요소·시점·글자/잘림·읽기 성공도(`src/ai/imagePlanPick.ts readYield`)로 고르고, 둘 다 기준 미달이면 한 장 더(최대 3장), 고른 이유 한 줄을 채팅에 남긴다. 기본이 1인 이유: 같은 10쌍에서 눈가림 도안 일치가 1장 2.89 · 2장 선택 2.56(우세 1 · 같음 4 · 열세 4)였고 판정자가 9쌍 중 4번 더 나쁜 쪽을 골랐다 = 판정 기준이 도안 품질을 못 가린다. 집은 세 장 모두 요소 점수가 낮아 기준 미달로 3장을 다 그렸다.

의도 판정 모델은 `AiConfig.intentModel`(제공자·모델·강도) 칸으로 따로 줄 수 있다. 있으면 먼저 그 모델을 부르고, 실패·스키마 밖 답이면 같은 벽시계 안에서 옛 경로(`configForLiteModel`)로 한 번 더 부른다.
실측 비교표는 http://mdc-server:18301/assistant-widen.html.
`runPiCommand`는 쓰기가 허용된 단독 실행이며 기존 맵 하나가 지정된 경우만 이 힌트를 사용한다.

- 이 경우 Deep이 바로 실행한다. 별도 Ultrabrain 계획을 만들지 않는다.
- 병합 결과가 해당 맵 이외의 프로젝트 키도 바꾸면 기존 시각 검토를 복원한다.
  해당 맵만 바뀌면 Vision/Ultrabrain 검토를 생략한다. 생략을 검토 통과로 기록하지 않는다.
- 사용자 검토/자동 적용 설정, 적용 전 비교 카드, 커밋 게이트, 범위 밖 변경 제거,
  stale-base 검사, 적용 영수증과 되돌리기는 같은 경로를 쓴다.
- 다단계·불명확한 요청·분류 오류·팀·다중 맵·명시 `/pi`는 기존 절차를 유지한다.
  집 생성으로 부속 실내 맵이 추가되면 별도 계획은 생략하지만, 실제 변경 키가 대상 맵을
  넘으므로 사후 시각 검토는 복원한다. 분류/감사 호출을 없애거나 검수 통과로 간주하지 않는다.
  계획 전용은 항상 쓰기 없이 Ultrabrain으로 실행한다. 자연어 판정의 정확도를 보장하는
  변경은 아니며, 이 첫 축소는 구형 세션 제거나 팀 UI 재설계를 포함하지 않는다.

검증: `test/aiChatPanelComposerMode.test.ts`, `test/piAgentRunOutcome.test.ts`,
piAgentExecutionRoute 계약. 실제 편집기 재현은
`QA_BASE_URL=http://127.0.0.1:<port> node scripts/qa/ai-routine-edit.mjs`.
모델 전송을 모킹하고 원격 저장이 꺼진 blankProject에서 맵 이름 수정→비교→적용→되돌리기와
바닥 한 칸 수정→전후 이미지→버리기를 검증한다.
증거는 `output/evidence/ai-routine-edit/`이며 실제 모델의 응답 품질·지연 측정은 아니다.


## Five model roles and whole-map harmony review (2026-09-14)

The main Pi chat route uses **Ultrabrain** for planning and final map judgement,
**Deep** for implementation/tool work, **Writer** for narrative prose, **Vision** for
image observations, and the existing **Image** selection for image generation.
`modelRoles.ts` resolves `roleModels.{vision,writer,deep}` independently; missing roles
migrate from legacy `model` (writer/vision) and `liteModel` (deep). Explicit ids are preserved.
The legacy fields remain compatibility aliases. Once explicit role settings are saved,
retained region sessions select Ultrabrain for their supervisor and Deep via
the Deep role; provider and effort travel with each role. `resolveSurfaceAiConfig`
selects Vision for tileset analysis, Deep for region/cluster/event-command, and
Ultrabrain for supervisor surfaces. Cast-sheet prose uses Writer. The small intent
classifier remains a non-reasoning, 4096-token routing call; it must not inherit
Deep's expensive effort or the editor's 200000 output budget. Legacy/test configs
without role selections retain their prior behavior.

## 제공자 · OAuth · 동반 서비스

### 사용자 상태로 고르는 조수 연결 (2026-11-23, ai-setup-adaptive)

공장 기본 제공자(지금 ChatGPT)는 처음 한 번만 쓰인다. 편집기·시작 화면이 뜨면 `editor/panels/aiAutoProvider.runAutoProviderPick` 이
연결된 길을 모아 `ai/autoProviderPick.pickAutoProvider` 로 고르고 설정에 입힌다. 예전에는 Claude 만 연결한 사용자도
칩이 「ChatGPT 로그인 필요」이고 조수가 잠겼다.
계정 상태 조회는 `src/ai/authStatusCache.fetchCachedAuthStatus` 로 계정당 30초 동안 한 번만 나간다(동시 호출도 한 요청). 자동 고르기와 역할 표(`fetchConnectedRoutes`)가 쓴다 — 전에는 설정을 열 때마다 `/auth/status` 가 44번 나갔다(2026-11-23 실측, 부팅 9번). 로그인·로그아웃·키 저장·갱신은 `COMPANION_AUTH_CHANGED_EVENT` 로 캐시를 비우고, 로그인 폴링과 칩의 연결 확인은 늘 새로 묻는다.

- 모으는 상태: 계정 길(Claude · ChatGPT · Google · xAI · OpenRouter · Gemini CLI)은 `/auth/status`, 내 PC 의 CLI 는
  `/v1/local-agents`(state `ready`), 사용자 지정 엔드포인트(DeepSeek 등)는 키 유무(`hasKey`). 연결된 길마다
  `/auth/usage` 로 남은 한도를 묻는다. 숫자를 주는 길은 ChatGPT · Google 뿐이고(`scripts/lib/providerUsageRuntime.ts`)
  나머지는 「모름」이다. 모름은 쓸 수 있는 것으로 본다.
- 고르는 순서(`AUTO_PROVIDER_PRIORITY`): Claude 계정·키 → Claude Code(내 PC) → ChatGPT → Codex(내 PC) → Google → 나머지 레지스트리 순서 →
  사용자 지정 엔드포인트. 한도 소진(남은 비율 0 또는 최근 429 의 쉬는 시각 전)과 도구 호출 불가로 알려진 길은 건너뛴다.
  모두 한도면 가장 빨리 풀리는 길을 고르고 `reason: "all-limited"` 로 알린다.
- 입히기: 계정 길은 `configForProviderSelection`(직접 고친 역할 칸은 그대로), 내 PC CLI 는 엔진 선택(`oprn:assistant-engine`).
- 고정: AI 설정에서 사람이 연결을 고르면(`aiAuthSettings` 의 `emit`) `ai/providerPin` 이 그 id 를 적고, 그 뒤로는 자동으로
  바꾸지 않는다(한도라도). 프로그램 경로(`selectProvider(…, { notify: false })`)는 고정하지 않는다.
- 단위 표: autoProviderPick 계약(Claude만 · ChatGPT만 · 둘 다 · Claude 한도 · 429 만료 · 모름 · 도구 불가 · 없음 · 고정).
- 한도 전환(b): 요청이 429 로 막히면(`AI_TRANSPORT_HEALTH_EVENT`, status 429) `installAutoProviderSwitching` 이 지금 길에
  `ai/providerLimits.noteProviderLimited` 로 풀리는 시각을 적고(Retry-After·「resets in」·「try again in」, 못 읽으면 15분) 다시 고른다.
  `companionConnection` 은 429 응답의 `retry-after` 헤더를 전송 상태 문장에 싣는다. 쉬는 길이 있으면 1분마다 다시 골라
  풀리면 우선순위 길로 돌아간다. 요청이 다시 성공하면 그 길의 기록을 지운다.
- 칩(`aiQuotaChip`): 모델 이름 뒤에 추론 강도(「Claude Sonnet 5.5 · 높음」). 자동 선택이 한도 때문에 다른 길을 골랐으면
  꼬리가 「Claude 한도 · 자동 전환」, 지금 길이 한도(고정이거나 모두 한도)면 「한도 초과 · 15:02 풀림」(`autoPickNote`).

### 첫 연결과 실제 작업 계정 (2026-10-01)

- 계정 카드 선택은 `providerSelection.configForProviderSelection`으로 아직 직접 지정하지 않은
  Ultrabrain·Vision·Writer·Deep와 이미지 기본 모델을 함께 맞춘다. 품질(fast/strong)은 유지한다.
  `AiConfig.modelSelectionOverrides`는 직접 편집한 슬롯만 기록한다. 구형 저장값은 의도를 구분할 수
  없어 저장된 슬롯을 보존한다. 「이 계정으로 작업 모델 맞추기」를 눌렀을 때만 텍스트 작업 슬롯을
  일괄 교체하며, 직접 지정한 이미지 모델은 유지한다. 역할 직접 지정 표는 기본적으로 접힌다.
- `aiConnectionStatus` 캐시·진행 중 조회의 키는 선택 계정과 실제 작업 계정 집합이다.
  선택 계정이 연결되어도 Ultrabrain·Vision·Writer·Deep가 요구하는 다른 계정이 없으면 준비됨으로
  보지 않는다. 이미지 생성은 선택 기능이므로 텍스트 작업을 잠그지 않는다.
  모델 지원 확인과 필요한 자격 확인이 끝나면 헤더가 「사용 준비됨」이고 「연결하고 계속」이 활성화된다.
  계속 버튼은 기존 설정 닫힘 이벤트를 통해 프리셋 생성 게이트의 보류 작업을 이어간다.
  버튼 강조는 구 from-editor-ai-settings-modal.css에 둔다. shell 레이어에서는
  database의 범용 버튼 배경이 이겨 흰 버튼으로 남는다.
- `saveAiConfig`의 `oprn:ai-config-changed`, 공유 인증 상태 이벤트, 전송 건강 이벤트를 톱바 칩이
  구독한다. 칩과 모달은 dispose 때 구독을 제거한다. 인증 상태와 작업 준비 상태가 서로 다르면
  연결 패널에는 계정의 인증 상태를, 헤더와 칩에는 실제 작업에 필요한 연결을 표시한다.
- `/auth/status`는 실패한 시도의 `lastLoginError`와 진행 중인 시도의 `pendingLogin`
  (인가 URL·코드·시작/만료 시각)을 반환한다. 이 정보는 서버 메모리에만 있고 브라우저에 영속 저장하지 않는다.
  원격 상태 조회도 `/auth/login`과 같은 `publishLoopbackLaunch` 변환을 적용한다.
  설정을 다시 열면 기존 시도를 복원하고 폴링만 재개한다. 새 로그인이나 팝업을 자동 생성하지 않는다.
- 명시적 취소는 보호된 `POST /auth/login-cancel` → `cancelProviderLogin`이다. 시작 중인 요청과
  승인 대기를 모두 abort하며 저장된 자격을 로그아웃하지 않는다. 취소되거나 다른 시도로 대체된
  로그인에서 늦게 오는 토큰·오류는 저장하지 않는다. 모달 닫기는 서버 시도를 취소하지 않는다.
- 승인 거부는 다음 폴링에서 즉시 실패 안내로 전환하고 폴링을 멈춘다. 전송 실패도 복구 동작을
  표시한다. 환경 변수 탐색은 지원하는 계정에서만 고급 링크 → 동의 버튼 순으로 실행한다.
  Google에는 지원 환경 변수가 없으므로 이 질문을 표시하지 않는다.
- 원격 Google 로그인은 등록된 데스크톱 클라이언트의 localhost 리다이렉트 제약이 있다.
  마지막 탭이 열리지 않으면 주소 전체를 가져와 연결을 마치도록 안내한다. 코드 전달 전에는
  인증 완료라고 표시하지 않는다. 실제 OAuth 교환·외부 계정 승인은 브라우저 모의 확인으로 증명하지 않는다.
- 화면 증거: `verify-shots/ai-connection-flow/`. 새 회귀 스펙은 계정 선택/저장 후 재로드,
  혼합 계정의 준비 판정, 서버 실패·복원·취소와 원격 HTTP 상태 계약을 다룬다.
  이번 세션은 AGENTS의 실행 제한에 따라 로컬 테스트·게이트를 실행하지 않았다.


- **Antigravity tool-result replay (2026-08-24):** `scripts/lib/ohMyPiPiAiRuntime.ts` must parse OpenAI-compatible `assistant.tool_calls[].function.arguments` JSON strings back into object values before handing the conversation to pi-ai. Gemini Cloud Code Assist requires `functionCall.args` to be a protobuf `Struct`; replaying the JSON string verbatim makes the second request fail with HTTP 400 after the first tool call succeeds. `test/ohMyPiComplete.bun.test.ts` covers the serialized follow-up request, and live verification must include both the structured tool-call round and the post-tool final-answer round.

- **Same-origin companion (2026-08-27):** 브라우저 LLM 엔드포인트는 항상 페이지 오리진의 `/v1` 이다. `127.0.0.1:17832` 은 oh-my-pi 단독 동반 서비스(`npm run ai:oauth`)가 **그 머신 루프백**에서 듣는 주소이지, 원격 preview 탭이 치면 안 된다. `vite.config.ts` `codexOAuthPlugin` 이 `configureServer` 와 `configurePreviewServer` 둘 다에 `/auth`·`/v1` 을 붙인다. `npm start`(mdc-server:9888 Tailscale) 는 같은 오리진으로 Gemini 완결을 보낸다.

- **원격 OAuth launch (2026-08-27):** Google Antigravity 는 데스크톱 클라라 `redirect_uri` 가 `http://127.0.0.1:PORT/oauth-callback` 만 통과한다. mdc-server 호스트를 callback 으로 넣으면 Google 이 `invalid_request` 로 거절한다. 그래서 `OPRN_PUBLIC_ORIGIN`(없으면 `Origin`/`Host`) 으로 **로그인 시작 URL만** `http://mdc-server:9888/oauth/launch?port=` 로 바꾸고, 돌아온 localhost 콜백 URL 은 `POST /auth/oauth-paste` 로 서버가 대신 GET 한다. Antigravity·Codex 브라우저 로그인은 `/launch` 가 아니라 Google/OpenAI 인가 URL을 바로 연다. 그 URL의 `redirect_uri`가 루프백 콜백이면 원격 origin에서 `pasteCallback`을 켠다. 편집기는 이 화면으로 돌아오면 클립보드의 localhost 주소를 읽어 버튼 없이 연결하고, 붙여넣기만 해도 바로 넘긴다. env 키는 `.env.local` 의 `OPRN_PUBLIC_ORIGIN`. `npm start` 는 값이 없으면 `http://mdc-server:9888` 로 고정한다.

- **OpenAI 호환 API 직접 입력 (2026-11-21).** 「계정 추가」 안 「고급: 직접 입력」의 「OpenAI 호환 API (직접 입력)」(`ai-openai-direct`, `src/editor/panels/aiOpenAiDirectSettings.ts`)에 프리셋·기본 주소·API 키(password)·모델을 둔다. OpenDesign 프리셋은 `https://amr-link.open-design.ai/v1` 과 모델 예 `deepseek-v4.1-flash-eco` 를 채운다. 「모델 불러오기」는 동반 서비스 `POST /auth/openai-compat/test` 에 모델 없이 보내 GET `{base}/models` 만 하게 하고, 「연결 시험」은 그 모델로 도구 호출까지 본다. 「이 연결로 조수 사용」은 `POST /auth/openai-compat/connect` 가 도구 시험을 통과할 때만 `~/.oprn/openai-compat-endpoints.json`(0600)에 키를 넣고, 계획·실행·시각·작문·시공 칸을 그 모델로 맞춘다. 브라우저는 사용자 주소를 직접 부르지 않는다(OpenDesign 은 브라우저 CORS 사전 요청을 405 로 거절한다). 키는 상태 문장에서 지우고, 성공하면 입력칸을 비운다. localStorage `oprn:ai-config` 의 `apiKey`·`baseUrl` 은 빈 값이다. 응답의 `reasoning_details` 는 빈 답으로 보지 않고 원문 그대로 조수 파서에 넘긴다. 추론 방식 기본은 「보내지 않음」이다. 목록·시험·저장이 진행되는 동안 프리셋·주소·키·모델 칸을 잠근다. 프리셋에 허용·차단 패턴이나 그림 입력이 있으면 그 값을 시험과 저장에 함께 보내고, 요청에 그 칸이 없으면 이미 저장된 값을 유지한다. 다시 연결하는 시험도 그 저장된 패턴으로 차단 모델을 부르지 않는다. 빈 배열을 보내면 그 목록을 비운다. 이 연결을 조수에 꽂을 때는 저장돼 있던 로컬 CLI 엔진을 먼저 끈다.

- **AI 설정 첫 화면 단순화와 CSS 체계 (2026-11-23, ai-setup-adaptive c — 아래 11-19 레일 설명을 대체).**
  - 탭(연결·동작)은 없다. 본문(`ai-settings-pane-main`)은 `aiSettingsOverview.ts` 의 「지금 쓰는 모델」(자동 고르기 스위치 `ai-settings-auto`)·「연결된 계정」(`ai-settings-accounts`,
    자동 선택이 모은 길마다 사용 중·남음 N%·한도 모름·한도 초과), 접힌 「계정 추가」(`ai-settings-add-account`, 연결이 없으면 펼침 — 빠른 연결·ChatGPT 로그인·직접 입력·다른 방법),
    「고급…」 넷뿐이다. 스위치를 끄면 지금 길을 고정(`ai/providerPin`)하고, 켜면 고정을 풀고 다시 고른다.
  - 예전 「동작」의 스위치 셋과 「품질」(균형·최고 품질)은 고급 시트 맨 위(`ai-settings-section-behavior`, `ai-settings-section-presets`)로 옮겼다.
  - 모양은 `styles/shell/dialogs/ai-settings-modal.css` 한 파일이 정한다. 버튼 세 종류 `.ai-settings-button`(보조)·`.is-primary`(주)·`.ai-settings-link`(글자),
    고르기 칸은 분절 컨트롤 한 모양, 카드는 섹션 본문 한 모양(카드 안에 카드를 두지 않는다), 간격·모서리는 `--ais-*` 토큰.
    모달 안 컴포넌트(인증·사용자 지정·직접 입력·내 PC 프로그램·역할 표·도구 사용량)는 조수 패널의 `.ai-assistant-action` 을 쓰지 않는다 —
    그 클래스는 database 레이어라 셸 CSS 를 레이어 순서로 이겨 버튼 모양이 제각각이 됐다(전 버튼 4종·고르기 2디자인 → 후 3종·1). 새 버튼은 이 세 클래스만 쓴다.
  - 목록에서 모델을 고르면 같은 값의 ID 입력칸은 숨는다(`:has`), 「목록에서 모델 고르기」(빈 값)일 때만 보인다.
- **(대체됨) AI 설정은 연결·동작 레일과 고급 시트를 쓴다 (2026-11-19).** 연결 첫 화면은 ChatGPT 로그인이나 계정 행을 보여 준다. 로그인·해제·대기 안내는 `aiAuthSettings.ts`의 기존 OAuth 경로를 공유한다. 「다른 방법으로 연결」(`ai-settings-other-ways`)에는 제공자 선택, 빠른 키 연결, 사용자 지정 서버, 상태 재확인을 모았다.
  - 로그인 후 「품질」의 균형과 최고 품질은 계획·실행·시공·작문·시각 역할을 GPT-6.2 Sol의 medium 또는 high로 맞춘다. 역할별 조합이 다르면 선택 표시를 해제한다. 명시한 실행·시공 강도는 자율성 다이얼의 강도보다 우선하며, Sol 제작 요청은 medium 이상을 쓴다.
  - 「동작」의 스위치는 기존 `piApply`, `dialoguePolishAfterBuild`, `imagePlanBuild`에 바로 저장한다. 고급 시트의 적용 모드 선택기에는 다섯 모드가 모두 있다. 스위치를 켜고 끌 때는 같은 창에서 마지막으로 고른 즉시·검토 모드를 기억한다.
  - 「고급…」(`ai-settings-open-advanced`)에는 역할 모델과 ChatGPT 그림 제공자, 작업 방식, 역할 배정, 표시, 도구 사용량, 호출자가 넣은 추가 섹션이 있다.
  - 닫기는 바깥 창의 첫 탭 정지다. 고급 시트는 완료에 초점을 두고 독립 계층으로 등록한다. 완료나 Escape는 동작으로 돌아가고 「고급…」에 초점을 복원한다. 셀렉트 목록이 열려 있으면 첫 Escape는 목록을 닫는다. 편집기와 시작 화면은 같은 폼을 열고 시작 화면의 셀렉트는 브라우저 기본 컨트롤을 쓴다.

- **OAuth 빠른 선택 (2026-08-24 / 기본 2026-08-25):** `aiAuthSettings.ts` 는 OAuth 모드에서 **ChatGPT(`openai-codex`) ↔ Google Gemini(`google-antigravity`) 두 카드**를 `role="radiogroup"` 퀵 선택으로 노출한다(테스트 `test/aiAuthSettingsSeparation.test.ts`). 공장 기본 제공자는 **`google-antigravity` + `gemini-3.7-flash`** 다(`DEFAULT_OH_MY_PI_PROVIDER`, `DEFAULT_MODEL`). 저장된 providerId·모델은 덮어쓰지 않는다. providerId 가 없는 옛 blob 은 Codex 시절 암시 기본이므로 `openai-codex` 로 남긴다. Gemini 퀵 카드는 Antigravity 로그인으로 라우팅한다(`google-gemini-cli` 는 레지스트리에서 사라졌다). 모델 목록에는 제공자와 무관한 GPT/Claude 항목을 섞지 않고 `gemini-3.7-flash`(빠른 기본)와 `gemini-3.1-pro`(품질 우선)만 먼저 보여준다. 이미 저장된 제공자·모델은 설정을 다시 열 때 덮어쓰지 않는다. 선택하면 providerId·select 값·aria 체크·onChange·상태 조회·기존 로그인 라우팅(`startChatGptLogin`) 을 전부 동기화한다. Gemini 카드는 구독·CLI를 암시하지 않고 `Google 계정으로 로그인합니다. 빠른 Gemini를 기본으로 사용합니다.`라고 안내한다. 드롭다운으로 다른 OAuth 제공자를 고르면 어느 카드도 체크되지 않되 첫 카드는 `tabindex=0` 을 유지해 키보드 사용자가 돌아올 수 있다. 제공자/종류 변경·취소는 내부 인증 연산 세대 카운터를 올려, 늦게 도착한 버전·상태·로그인 결과가 새 선택의 화면(연결 해제 크롬 포함)을 덮어쓰지 못하게 한다. API 키 제공자, 키 저장·연결 해제·폴링 최대 시도·오류(A/B) 의미는 그대로다. OAuth 는 언제나 로컬 oh-my-pi pi-ai 워커(`startChatGptLogin`)가 처리한다 — 비밀은 브라우저에 남지 않는다.

- **Google OAuth 자격 완전성 (2026-08-24):** Antigravity/Gemini CLI 자격은 access/refresh 토큰뿐 아니라 Cloud Code Assist `projectId`까지 있어야 실제 요청이 가능하다. `publicProviderStatus`(`scripts/lib/aiAuthRuntime.ts`)는 이 두 제공자의 오래된 불완전 자격을 `connected:false`로 내려 UI가 `연결됨`/`다시 확인`을 거짓 표시하지 않고 새 로그인을 시작하게 한다. 요청용 자격을 만들 때도 `projectId`와 OAuth 계정 메타데이터를 보존해야 한다. 토큰 세 필드만 복사한 뒤 갱신 결과를 저장본 위에 병합하지 않고 통째로 덮어쓰면 첫 completion이 방금 로그인한 `projectId`를 지워 다음 호출까지 망가뜨린다. 회귀 테스트: `test/ohMyPiComplete.bun.test.ts`의 projectId 없음/있음 상태 경계와 completion 후 보존 경계.

- **환경 변수 키는 동의 후에만 (2026-09-24):** 동반 서비스는 `envScan` 이 `allow` 일 때만 제공자 `envVars` 를 읽고 요청에도 그 키를 쓴다. 기본은 `ask`. AI 연결 패널이 찾아볼지 묻고, `POST /auth/env-scan` 이 `allow`/`deny` 를 `~/.oprn/oh-my-pi-auth.json` 에 남긴다. 환경 변수로 연결된 상태에는 연결 해제 버튼을 붙이지 않는다.
- **영역 작업 인증 게이트:** 영역 작업(`runRegionTask`)·AI 채팅은 LLM 호출을 하므로 OAuth/apiKey 가 미연동이면 401 `LlmError` 로 실패한다. 일상적인 설정 진입점은 하단 상태바가 아니라 편집기 헤더의 **AI 설정**(`topbar-ai-settings`)이다. `getAiConnectionStatus`와 `aiConnectionStatus.ts`는 상태 평가/단위 계약을 위해 남아 있다. `defaultAiConfig()`는 env `VITE_LLM_API_URL`이 있으면 apiKey 모드를 유지하고, env가 없으면 chatgpt OAuth가 기본이다. 단위 테스트: `test/aiConnectionStatus.test.ts`, `test/aiLlmClient.test.ts`, `test/aiChatPanelSettings.test.ts`.

- **제공자는 둘뿐이다 (자체 OAuth, 2026-08-27):** `src/ai/ohMyPiProviders.ts` 에는 `google-antigravity`(Gemini/agy, 기본) 와 `openai-codex` **두 행만** 있다 — 예전에는 omp 카탈로그의 69종을 베껴 뒀지만 로그인 경로가 붙은 것은 이 둘뿐이라 나머지는 고를 수 없는 죽은 UI 였다. id 문자열은 `src/ai/oauth/credentials.ts` 에서 가져오므로 전송과 UI 가 같은 상수를 본다. 설정은 `AiConfig.providerId` 로 저장되고 두 제공자 사이를 실제로 오갈 수 있다(`editorHasProviderChoice()` = true).

- **인증은 Node, 완성만 Bun (2026-08-27):** 동반 서비스(`vite.config.ts` 플러그인 + `scripts/chatgpt-oauth-companion.mjs`)가 `/auth/providers`, `/auth/status?provider=`, `/auth/login`, `/auth/refresh`, `/auth/logout`, `/v1/chat/completions`(헤더 `X-Oprn-Provider`) 를 노출한다. **로그인·갱신·상태·요청 자격은 `scripts/lib/aiAuthRuntime.ts` 가 순수 Node 에서 처리한다** — pi-ai 의 `getOAuthApiKey`/`getProviderDefinition`/`refreshOAuthToken` 의존은 없다. Bun 워커(`scripts/oh-my-pi-worker.ts`)는 `/complete` **하나만** 남았고 이미 해결된 `apiKey` 를 본문으로 받는다(자격을 들지 않는다). 실측: bun 이 PATH 에 없을 때 `/auth/providers` 와 `/auth/status` 가 **HTTP 200** 이다 — 예전에는 둘 다 HTTP 500 `bun 이 필요합니다` 였다. 모델 호출(completion)은 pi-ai 가 bun:sqlite 를 싣기 때문에 여전히 Bun 이 필요하다. 모르는 제공자 id 는 400 으로 닫는다. 비밀은 `~/.oprn/oh-my-pi-auth.json`(`OPRN_OH_MY_PI_AUTH_PATH`; 2026-09 개명 전 `~/.rpg-zzu` 파일은 첫 읽기에 한 번 복사되고 옛 파일은 남는다)에만 남고 브라우저로 가지 않는다. `/auth/key` 는 두 제공자가 모두 구독 로그인이라 400 으로 거절한다.

- **Codex 로그인은 브라우저 우선, device 는 대체 (2026-08-27):** `src/ai/oauth/codexBrowserOAuth.ts` 의 `beginCodexLogin` 이 경로를 고른다. **1455 를 잡으면** 루프백 PKCE 원클릭(`auth.openai.com/oauth/authorize`, `code_challenge_method=S256`, `id_token_add_organizations=true`, `codex_cli_simplified_flow=true`, `originator=codex_cli_rs`)으로 가고, **EADDRINUSE 면** device 코드 흐름으로 내려가며 그 이유를 `instructions` 로 사용자에게 말한다. 포트 점유가 아닌 실패(EACCES 등)는 device 로 숨기지 않고 그대로 올린다. `CODEX_BROWSER_REDIRECT_URI` = `http://localhost:1455/auth/callback` 은 **상수여야 한다** — OpenAI 허용목록에 이 값만 있어 임의 포트로 옮기면 인가는 통과하고 토큰 교환이 403 이 된다(omp 의 `loginOpenAICodex` 주석과 동일한 근거). 실측: 이 개발 머신은 1455 도 docker-proxy 가 잡고 있어 device 경로로 내려간다. 회귀 테스트 codexBrowserOAuthFlow 계약(9케이스: 인가 파라미터 전량, PKCE SHA-256/base64url, 경로 선택 3분기).

- **OAuth 와이어는 우리 코드다 (2026-08-27):** `src/ai/oauth/codexDeviceOAuth.ts` = ChatGPT device 흐름(`.../deviceauth/usercode` → 403/404 는 승인 대기 → `.../deviceauth/token` → `oauth/token`, 폴링 상한 120). `src/ai/oauth/antigravityOAuth.ts` = Google 인가 코드 흐름 + cloudcode-pa `v1internal:loadCodeAssist` 프로젝트 발견(daily → production 폴백) + `v1internal:onboardUser` 프로비저닝(최대 5회). `src/ai/oauth/credentials.ts` 의 `packRequestApiKey` 가 요청 시점 자격을 만든다: Antigravity 는 `token`+`projectId`+`refreshToken`+`expiresAt` JSON, Codex 는 access 토큰 문자열. **만료 자격과 projectId 없는 Antigravity 자격은 던진다** — 갱신 책임을 호출부로 되돌리는 안전핀이다. 라이브 확인: `npx vite-node --script scripts/verify-ported-oauth-live.mts`(기본은 부작용 없음, `--login`/`--refresh` 선택).

- **콜백 포트 정책은 제공자마다 다르다 (2026-08-27):** `scripts/lib/oauth/loopbackCallbackServer.mjs` 가 `node:http` 를 import 하는 유일한 파일이다. `startOAuthCallbackServer` 는 **먼저 바인드하고** 그 포트로 `redirectUri` 를 만든다. **Antigravity(Google)** 는 51121 을 선호하되 점유되면 임의 포트로 붙는다 — Google 은 루프백 포트를 고정하지 않는다(RFC 8252 §7.3). 실측: 이 개발 머신은 51121 을 docker-proxy 가 잡고 있어서, 포트를 고정하면 로그인이 백그라운드에서 EADDRINUSE 로 죽는데 화면에는 계속 "브라우저에서 로그인하세요"만 떠 있었다. **Codex** 는 반대로 `allowPortFallback:false` 로 열어 EADDRINUSE 를 그대로 올린다(허용목록 고정 포트라 대체 포트는 곧 403). 붙여넣기 경로(`/auth/oauth-paste`)는 두 콜백 경로 `/oauth-callback`(Antigravity)·`/auth/callback`(Codex)을 모두 받는다 — 하나만 받으면 원격 preview 에서 Codex 브라우저 로그인을 끝낼 수 없다. **루프백은 두 주소를 함께 듣는다**: `redirect_uri` 의 호스트명은 `localhost` 인데 실측 이 머신의 `getent hosts localhost` 는 `::1` 을 먼저 준다 — IPv4 만 듣고 있으면 브라우저가 `[::1]:PORT` 로 붙어 콜백이 영원히 도착하지 않는다. 그래서 127.0.0.1 과 ::1 을 같은 포트로 함께 바인드한다(`handle.hosts` 로 확인 가능). `0.0.0.0`/`::` 로 넓히지는 않는다 — LAN 의 아무나 인가 코드를 밀어넣을 수 있다. 회귀 테스트 `test/oauthLoopbackCallback.node.test.mjs`(11케이스: 폴백·폴백금지·IPv6 실연결·redirectUri 이름 연결) + `test/ohMyPiHttp.node.test.mjs`(붙여넣기 두 경로).

- **AI 그림 생성은 종류별 공용 필드 하나다 (2026-09-03, 2026-09-04 확장):** `aiImageGenerateField()`(`src/editor/panels/aiImageGenerateField.ts`)가 프롬프트 + 생성 버튼 한 쌍을 그리고, 종류별 접두사(faceset 초상 / title·backdrop 풍경 / monster 전신)를 붙여 같은 Antigravity 경로(`generateAiImage`)로 보낸 뒤 `insertGeneratedPictureAsset()`의 `kind` 파라미터로 저장한다. 붙는 자리: 「그림 표시」 폼(`showPictureAiField`, kind picture), 「얼굴 바꾸기」 폼 + 배우자 얼굴 행 + M2 주인공 얼굴(kind faceset), title 로고·배경 + backdrop 3곳(troop/terrain/parallax)은 `resourcePickerControl` 내장 AI 칸(kind title/backdrop), 적 그래픽 행(kind monster). 저장 kind 가 피커 매칭(`uploadedMatchesKind`)과 일치하므로 생성 그림이 해당 피커 목록에 바로 나온다. faceset 생성 id 에는 `-bust` 접미사가 붙어 `faceDisplayModeOf` 가 통짜 초상으로 본다. charset/battleCharset/chipset/parallax 타일링은 제외 — 시트 규격·타일 문법이 별개 과제다. 계약: aiImageGenerateField 계약, generatedPictureAsset 계약, `test/databaseResourcePickerDialog.test.ts`(AI 칸 유무), eventEditorPresentation 계약(얼굴 폼 칸).

- **AI 그림 생성은 큐 단위다 (2026-09-04):** 같은 필드가 내부에 `createImageGenerationQueue()`(`src/ai/imageGenerationQueue.ts`, FIFO·직렬 기본·취소/재시도/끝난 항목 지우기)를 들고, 버튼은 단발 요청 대신 작업을 쌓는다. 만드는 동안에도 프롬프트를 계속 추가할 수 있고, 실패한 작업은 에러 메시지와 함께 목록에 남으며 `다시 시도` 로 살린다. 완료 작업은 큐가 돌려준 dataUrl 을 `insertGeneratedPictureAsset()` 으로 등록한 뒤 기존 `onInserted` 로 넘기므로 호출부(적 그래픽 행·얼굴 폼·리소스 피커)는 그대로다. 스타일은 기존 폼 시트(구 06-page-modern-forms.css 의 `ai-image-queue-*`)에 얹는다 — 새 시트는 CSS 파일 수 래칫에 걸린다. 계약: imageGenerationQueue 계약(상태 기계 8건), aiImageGenerateQueue 계약(UI 6건).

- **AI 그림 생성은 showPicture 폼에서 끝난다 (2026-09-03, 위 공용 필드로 통합):** 「그림 표시」 폼의 `AI로 만들기`(`src/editor/panels/eventEditor/showPictureAiField.ts`)가 `generateAiImage()`(`src/ai/imageGenerationClient.ts`, 요청 모델 `gemini-3.8-flash` — 대화 제공자와 무관한 Antigravity 고정 경로, 상세는 `editor-ai-tools.md` 「이미지 생성은 Antigravity 한 경로뿐이다」)로 그림을 만들고 `insertGeneratedPictureAsset()`(`src/editor/generatedPictureAsset.ts`)으로 `project.assets.uploaded`(`kind: "picture"` + resourceProfile)에 심은 뒤 그 id 를 커맨드 `resourceId` 에 넣는다. 빈 프롬프트는 요청하지 않고, 401 은 인증 안내를 그대로 올린다. 계약: showPictureForm 계약, generatedPictureAsset 계약, imageGenerationClient 계약.

## 맵 실행 예약과 대기열 대기 (2026-11-30)

- `src/ai/piAgent/mapRunLocks.mjs`: 브라우저·companion·팀이 공유하는 예약 정책. 같은 프로젝트의 맵 집합이 겹치면 두 번째 호출을 거절하며, 맵 범위가 없거나 제한 없는 작업/팀 요청은 프로젝트 전체를 예약한다. 단, **같은 맵이라도 선택 영역이 겹치지 않는 드래그 영역 지시**는 해당 선택 영역만 예약하므로 동시에 실행할 수 있다(선택 영역이 겹치면 기존과 같이 충돌로 처리한다).
- 편집기 대기열과 예약 범위는 다르다(2026-11-30): 대기열(`aiMapRunQueue`)은 스레드의 집 맵 id 하나로 줄 세우고, 비영역 요청의 예약은 그 맵의 하위 트리 전체(시작 맵은 맵 트리의 뿌리라 모든 맵)나 프로젝트 전체를 잡는다(드래그 영역 지시는 해당 선택 영역만 예약). 그래서 대기열을 통과한 턴도 예약에서 막힐 수 있다. `runPiCommand` 는 이때 거절하지 않고 `acquireWhenFree` 로 예약이 풀릴 때까지 기다린다(상태 「앞 작업 끝나는 중…」, 안내 한 줄, 중단 신호가 오면 예약 없이 끝). 회귀: `test/piAgentMapBundle.test.ts`.


## 빠른 연결 — OpenRouter 키 하나로 시작 (2026-11-03)

처음 쓰는 사람이 「AI 를 먼저 연결해 주세요」 에서 막히지 않게, 키 한 줄을 붙여 넣는 길을 맨 앞에 둔다. 저장·전송은 아래 「사용자 지정 연결」 과 같은 엔드포인트다.

| 층 | 파일 | 하는 일 |
|---|---|---|
| 기본값 | `src/ai/openAiCompat.ts` | `OPENROUTER_BASE_URL`, `OPENROUTER_DEFAULT_MODEL = deepseek/deepseek-v4.1-flash`(싸고 tools 지원), `OPENROUTER_KEYS_URL` |
| 동반 서비스 | `scripts/lib/openAiCompatRuntime.ts` `connectOpenAiCompat` | `POST /auth/openai-compat/connect`. `testOpenAiCompat({ model, probeTools: true })` 로 **도구 달린 채팅 한 번**을 보내 통과(채팅 2xx + toolsOk)할 때만 저장한다. 같은 주소가 있으면 그 행을 고친다 |
| 클라이언트 | `src/ai/chatgptOAuthClient.ts` `connectOpenAiCompatEndpoint` | 키는 요청 본문으로만 한 번 간다. 실패도 200 + `ok:false` + 사람 말 |
| 카드 | `src/editor/panels/aiQuickConnect.ts` | OpenRouter 키 / 다른 OpenAI 호환(주소·키·모델) 두 가지. 성공하면 키 칸을 비운다 |
| 설정 창 | `aiSettingsModal.ts` | 「계정 추가」 안 「빠른 연결」. 성공 시 `authSettings.selectProvider(id)` 로 기본 연결이 된다 |
| 관문 | `src/editor/ui/aiConnectGate.ts` | 첫 실행 설정 마법사(`aiSetupWizard.ts`)를 띄운다. 무엇이 감지됐는지 보여 주고, 없는 것은 OS 별 설치 안내·로그인·「다시 확인」·키 붙여 넣기로 한 단계씩 안내한다. 모델 선택 표는 `src/ai/teamScoreboard.ts`(점수판 출처 주석), 감지→팀 계산은 `src/ai/teamPlan.ts`, 화면 문구는 `src/ai/setupWizardModel.ts` |

**첫 실행 화면 훅:** `ensureAiConnected(options?)`(`@/editor/ui/aiConnectGate`) — 연결돼 있으면 곧바로 `true`, 아니면 설정 마법사가 든 관문을 띄우고 연결되면 `true`, 「나중에」 면 `false`. 환경 변수 키(OPENAI/ANTHROPIC/GEMINI·GOOGLE/DEEPSEEK `_API_KEY`)는 `GET /auth/key-sources` 가 이름만 알려 주고 값은 화면·로그에 나오지 않는다 — 한 번 확인한 뒤에만 `POST /auth/key-adopt` 로 서버 안에서 쓴다. 윈도에서는 `scripts/lib/localCliAgent/resolveBinary.ts` 가 `.cmd` 래퍼·PATHEXT·`%APPDATA%\npm` 을 해석하고, 앱이 Claude/Codex 를 대신 설치하는 길은 `POST /v1/local-agents/install`(허용 목록만)이다. 화면 안에 카드만 끼우려면 `renderAiQuickConnect({ onConnected })`(`@/editor/panels/aiQuickConnect`). OpenRouter 의 `/models` 는 키 없이 열리므로 키 검증은 채팅 시험만 한다.

### 자동 감지 — 이미 로그인된 구독으로 한 번에 시작 (2026-11-03, Claude 기본은 2026-11-16 에 바뀜)

관문이 열리면 `findSignedInPlans()` 가 `GET /v1/local-agents?fresh=1` 과 `/auth/status`(openai-codex·google-antigravity)를 동시에 묻는다(관문은 기다리지 않는다 — 열리자마자 OpenRouter 카드가 보이고, 찾으면 그때 카드가 올라온다. 기다림 상한 `PLAN_DETECT_TIMEOUT_MS` 10초: 앱을 켜고 첫 감지는 동반 워커를 띄우느라 3.1초가 걸렸다).
찾으면 `연결됨: <이름> · 이걸로 시작` 버튼 하나와 구성 한 줄을 위에 두고 키 카드는 「API 키로 연결」 뒤로 접는다. 여럿이면 Claude → ChatGPT → 나머지 순, 「다른 로그인으로」 로 바꾼다.
후보와 기본값은 순수 모듈 `src/ai/planDefaults.ts` 가 정한다.

| 로그인 | 고르면 | 비고 |
|---|---|---|
| Claude Code CLI 구독(`authMethod oauth_token`) | 엔진 `claude` · `claude-sonnet-5-5` 하나 · high(팀장 없음) | 오너 결정 2026-11-23(2026-11-16 은 Opus 5.5 · medium). 그 전에는 워커 `claude-haiku-5-5` + 팀장 `claude-opus-5-5`(`teamLead: true`)였다 — 지금은 설정에서 모델을 나눈 사람만 `request.lead` 가 실린다 |
| Codex CLI ChatGPT 로그인 | 엔진 `codex` · `gpt-6.2-sol` · medium | 2026-11-19 오너 결정 |
| 편집기 안 ChatGPT 로그인(OAuth) | 그 계정을 기본 연결로 + 제작 역할·계획을 `gpt-6.2-sol` · medium 으로(`configForPlanAccount`) | 앱 경로 확장(`scripts/lib/ohMyPiModel.ts`)에 Sol·Astra 6.2 를 등록했다 |
| Gemini CLI 구글 로그인 / 편집기 안 Google 로그인 | 그 엔진·계정의 지금 기본값 | |

API 키 로그인, 환경 변수 키(`env: true`), 이미 엔진을 고른 사용자(`oprn:assistant-engine` 있음)는 후보가 아니다. 환경 변수 키 동의 규칙은 동반 서비스 그대로다.
시작을 누르면 `startWithPlan` 이 저장한 뒤 재판정하고, 실패하면 엔진 선택을 되돌린다. 바꾸기는 첫 화면 「설정 → AI 설정」 또는 편집기 「AI 설정」에서 한다. 두 화면은 `renderAiSettingsForm`을 공유한다. 로컬 프로그램 선택·모델·연결 시험은 「다른 방법으로 연결 → 이 PC에 설치한 AI 프로그램」에 있다. 계정 행은 톱바 연결 상태를 읽고, 조회 시간 초과에는 다시 시도할 수 있다.

편집기 「에이전트」 탭은 톱바에서 ChatGPT OAuth가 준비되면 조수와 같은 동반 서비스 Pi 입력창을 사용한다. 「이 PC의 에이전트 사용」을 고르면 로컬 ACP 패널을 열고, 그 화면에서만 실행 프로그램의 설치·로그인 상태를 확인한다. 톱바의 「프로젝트 저장 연결 끊김」은 저장 호스트의 상태 요청에서 판정한다.
첫 실행 화면이 같은 카드를 직접 그리려면 `findSignedInPlans`·`planSummaryLine`·`startWithPlan` 을 쓴다.

## 사용자 지정(OpenAI 호환) 연결 (2026-10-14)

내부 AI 가 OpenAI 호환 Chat Completions 서버(CLIProxyAPI·LiteLLM·Ollama·LM Studio·vLLM·OpenRouter·OpenAI)를 일급 제공자로 쓴다. 기본 연결(Google/ChatGPT)은 **바뀌지 않는다** — 사용자가 설정 → 연결 → 「사용자 지정 연결」에서 직접 골라야 쓴다. PR #2453(apiKey authKind·`/auth/key`)과는 별개 경로다: 거기는 정적 제공자에 키를 얹는 길이고, 여기는 사용자가 주소를 정하는 **동적 제공자 id `openai-compat:<slug>`** 이며 정적 레지스트리(`OH_MY_PI_PROVIDERS`)는 건드리지 않는다. 겹치는 파일은 `aiAuthRuntime.ts`·`ohMyPiHttp.mjs`·`aiAuthSettings.ts` 뿐이므로 두 PR 을 합칠 때 그 셋만 본다.

### 구성

| 층 | 파일 | 하는 일 |
|---|---|---|
| 순수 규칙 | `src/ai/openAiCompat.ts` | URL 검증(`checkOpenAiCompatBaseUrl`), 허용/차단 패턴 판정(`openAiCompatModelVerdict` — **모든 층이 같은 함수**), 프리셋, 오류 문장화, 알려진 엔드포인트 레지스트리 |
| 저장 | `scripts/lib/openAiCompatStore.ts` | `~/.oprn/openai-compat-endpoints.json`(`OPRN_OPENAI_COMPAT_PATH`), 디렉터리 0700·파일 0600, 임시 파일+rename 원자 쓰기 |
| 동반 서비스 | `scripts/lib/openAiCompatRuntime.ts` | 목록·저장·삭제·「연결 시험」, 요청 자격 해석, 호스트 사전 검사(`assertOpenAiCompatModelsAllowed`) |
| 워커 | `scripts/lib/openAiCompatModel.ts` | `buildModel({api:"openai-completions"})` 로 pi-ai 기존 전송 재사용, 추론 강도 모양 잡기, 안전 fetch |
| 화면 | `src/editor/panels/aiCompatSettings.ts` | 엔드포인트 카드·폼·역할별 모델 지정 |

전송을 새로 짜지 않았다. oh-my-pi 의 `openai-completions` 전송이 이미 SSE·스트리밍 도구 호출·이미지 content part·`reasoning_effort` 를 처리한다. Responses API 변형은 oh-my-pi 가 이 경로에서 쓰지 않아 넣지 않았다.

### 비밀 처리

- API 키·헤더 **값**은 동반 서비스 파일에만 있다. 브라우저에는 공개 보기(`hasKey`, `headerNames`)만 가고, 입력칸은 password 형이며 카드에는 마스크(`••••••••`)만 보인다. localStorage(`oprn:ai-config`)의 `apiKey` 는 비어 있다(실측 길이 0). 내보내기·로그·모의 서버 로그에도 키 값은 없다(오류 문자열은 키를 `***` 로 가린다).
- 키 없는 서버(Ollama·LM Studio)는 빈 키로 저장되고, 요청에는 자리표시 키 `oprn-no-key` 가 간다(pi-ai 가 `$OPENAI_API_KEY` 로 새지 않게).
- 공유 호스트에서는 기존 `OPRN_HOST_OWNER_AI` 게이트가 이 경로에도 적용된다.

### 주소 안전

- http 는 localhost·사설망(LAN)·Tailscale 이름이면 그대로 되고, **공개 호스트에 http** 면 저장이 거절된다 — 폼의 「그래도 사용」 확인이 있어야 한다.
- 클라우드 메타데이터(169.254.169.254 등)·링크로컬은 항상 거절. 이름이 그쪽으로 풀리는지도 요청 직전 한 번 더 본다(DNS 재바인딩은 **완전히 막지 못한다** — 검사와 연결 사이 TOCTOU 한계가 있다).
- 리다이렉트는 따라가지 않는다(`redirect:"manual"`, 3xx 는 오류) — 검증한 주소 밖으로 자격이 새지 않게.
- 워커에는 호스트 저장소 값만 온다. 브라우저가 보낸 주소는 워커에 닿지 않는다.

### 모델 허용/차단 패턴 (비싼 모델 실수 호출 방지)

엔드포인트마다 허용 패턴(`allowModels`)과 차단 패턴(`blockModels`)을 둔다. `*`·`?` 와일드카드, 대소문자 무시, **차단이 허용을 이긴다**, 허용이 비어 있으면 차단만 아니면 전부 허용. 같은 판정이 아래 여섯 곳에서 쓰인다 — 폴백 없이 거절한다.

1. 목록 숨김(연결 시험 응답과 카드·선택 상자) — 막힌 모델은 사용자에게 아예 보이지 않고 「N개 숨김」만 알린다.
2. 폼의 직접 입력 — 이유를 바로 보여 주고 시험·저장을 막는다.
3. 역할별 지정(계획·실행·시각·작문·시공) — 「적용하지 않았어요」 + 이유.
4. 호스트 사전 검사 — 모델 호출 전 403.
5. 워커 모델 구성(`resolveOpenAiCompatModel`) — 403.
6. 호출 직전 모양 잡기(`shapeOpenAiCompatCall`) — 접미사가 붙은 최종 ID 도 같은 패턴을 지켜야 한다. `completeProvider`(작문 등)와 `piAgentRuntime`(조수) 둘 다 이 함수를 지난다.

프리셋 「CLIProxyAPI · mdc-server (Argon 만)」은 `http://mdc-server:8318/v1`, 허용 `gemini-4-argon*`, 차단 `claude-*` 를 채운다(프리셋은 출발값일 뿐 바꿀 수 있다). **이미지 입력도 켠다**(2026-10-16): 꺼 두면 `read_tileset_reference` 의 참고 그림이 모델에 가지 않아 선행 읽기 게이트가 영영 안 풀리고 `paint_tiles`·`stamp_tileset_object` 가 계속 거절된다(실제 Argon 연애 시험에서 도구 실패의 절반). 다른 서버도 모델이 그림을 받으면 「이미지 입력」을 켜야 한다. 다른 프리셋: CLIProxyAPI(로컬 8317)·LiteLLM(4000)·Ollama(11434)·LM Studio(1234)·vLLM(8000)·OpenRouter·OpenAI.

### 추론 강도 세 방식 (엔드포인트별 `reasoningMode`)

| 값 | 동작 | 언제 |
|---|---|---|
| `none`(기본) | 역할의 추론 강도를 보내지 않는다 | 모르는 인자를 400 으로 거절하는 서버, 강도가 이름에 박힌 모델 |
| `field` | `reasoning_effort` 필드로 보낸다(역할 강도가 「끔」이면 생략) | OpenAI·LiteLLM·OpenRouter |
| `suffix` | 모델 ID 뒤에 `-low/-medium/-high` 를 붙인다(이미 붙어 있으면 그대로) | `gemini-4-argon-high` 처럼 강도가 ID 에 있는 CLIProxyAPI 별칭 |

서버가 어느 방식을 받는지는 `scripts/qa/openai-compat-live.mjs --items effort` 가 세 방식 모두 실측한다.

### 연결 시험과 오류

「연결 시험」은 동반 서비스가 `GET {base}/models` 를 부른다(30초, 모델을 골랐으면 짧은 채팅+도구 시험 130초). 401(인증 거절)·404(경로/모델 없음)·429·연결 거부·DNS·시간 초과·5xx·도구 미지원·이미지 미지원을 「무엇을 고치면 되는지」 문장으로 바꾸고 원문을 뒤에 붙인다. `/models` 가 없는 서버(404)도 모델 ID 를 직접 입력해 쓸 수 있다. 출력 상한(`maxOutputTokens`, 기본 16384)·컨텍스트 창·첫 응답 시간 제한은 카드의 「고급」에서 바꾼다.

### 초기 설정 메모

- **CLIProxyAPI**(mdc-server:8318 또는 로컬 8317): 프리셋을 고르고 서버 설정의 access 키를 넣는다. 허용 `gemini-4-argon*` 를 유지하면 `claude-*` 는 목록·호출 모두에서 막힌다. 강도를 쓰려면 추론 방식 「모델 ID 접미사」 또는 `gemini-4-argon-high` 를 직접 고른다.
- **LiteLLM**: `http://127.0.0.1:4000/v1`, 마스터 키가 있으면 API 키에. `field` 방식이 보통 맞다.
- **Ollama**: 키 없음, `http://127.0.0.1:11434/v1`. 도구 호출을 지원하는 모델이어야 조수가 돈다(미지원이면 연결 시험에서 「도구 호출 불가」).
- **LM Studio**: 키 없음, `http://127.0.0.1:1234/v1`. **vLLM**: `--enable-auto-tool-choice` 로 띄워야 도구 호출이 된다.

### 검증 (2026-10-14)

- 모의 서버 `scripts/qa/openai-compat-mock-server.mjs`(401·404·429·도구 미지원·강도 인자 거절·`--models`) + 실제 설정 화면 Playwright: 카드·프리셋·401/404·모델 목록·마스킹된 키·역할 지정 거절·차단 모델 숨김·4개 언어. 실제 프로젝트 저장소 호스트(`scripts/oprn-serve.mjs`)에서 조수 한 턴(분류 호출 → 도구 25개 → `set_map_properties` 도구 호출 → 결과 왕복)으로 맵 이름을 바꾸고 `project.sqlite` 저장·새 브라우저 재로드로 확인.
- 모델별 그림 시험(`probeOpenAiCompatImageModels`): 8×8 빨강 한 장을 보내 글로 답하면 «본다», 빈 답·400 이면 «못 본다»로 `imageProbe` 에 적고, 못 보는 모델에는 그림 자리를 글 한 줄로 바꿔 보낸다.
  시험 대상은 기본 모델·모델 목록에 더해 **허용 목록에 이름 그대로 적힌 모델**이다(2026-10-30 — proxy8318 은 모델 목록이 비어 gemini-3.8-flash 만 시험됐다).
  실측(2026-10-30, 8318): `gemini-3.8-flash`·`gemini-4-argon` 은 요청 어디에든(첫 메시지·도구 결과) 그림이 있으면 글도 도구 호출도 없는 빈 답을 준다(같은 요청에서 그림만 빼면 도구를 부른다, 3/3).
  `gemini-3.8-flash-high`·`gemini-4-argon-high` 는 그림을 보고 도구도 부른다. 맨 이름 모델에게 그림을 보이려면 `-high` 이름을 써야 한다(강도도 high 가 된다).
- 실서버 시험: `OPRN_LIVE_KEY=*** bun scripts/qa/openai-compat-live.mjs --base http://mdc-server:8318/v1 --models gemini-4-argon-high --items models,turn,effort,image --allow 'gemini-4-argon*' --block 'claude-*'` — 키는 환경변수로만 받고 출력은 마스킹되며, 패턴에 막힌 모델(claude-*)은 호출하지 않는다.
- 안 돌린 것: vitest·게이트·typecheck(번들 확인은 esbuild·bun 으로 함). 이 PR 에 새 단위 테스트는 없다.

### Windows 앱에서 「mdc-server:8318 이 안 된다」 (2026-10-25)

- **CSP 문제가 아니다.** 렌더러는 호환 주소에 직접 fetch 하지 않는다 — 시험·모델 목록·채팅 모두 같은 출처 동반 서비스(`/auth/openai-compat/*`, `/v1/agent/run`; Electron 은 `app://` → 루프백 동반 서버)를 거치고 Node 쪽이 8318 을 부른다. Windows 의 Electron Node 도 `mdc-server` 를 100.73.251.77 로 풀고 연결된다(실측).
- 실제 원인: 사용자 PC 의 `~/.oprn/openai-compat-endpoints.json` 에 Argon 프리셋이 **키 없이** 저장돼 있었다(모델 0, 시험 기록 없음). CLIProxyAPI 는 키 없으면 `401 Missing API key`. 그런데 시험 실패는 카드에 기록되지 않아(성공만 `recordTest`) 카드는 「아직 시험 안 함」, 모델이 없으니 「기본 연결로 사용」도 막혀 있었다.
- 고친 것: 저장된 설정 그대로 한 시험은 실패도 `lastTest` 에 남기고 카드에 이유를 보인다(`ai-compat-last-error-<id>`). 오류 앞에 단계(「모델 목록 받기(GET /models)」)를 붙이고, 키가 비었으면 그 사실을 덧붙인다. Argon 프리셋 안내에 「API 키가 필요해요」. DNS 실패에는 「100.x 주소나 전체 이름(*.ts.net)」 대안.
- **빈 답 지키기**(`guardedOpenAiCompatFetch`): 8318 은 이미지가 든 요청에 200 + 빈 내용(`content:null`, 도구 호출 없음, `stop`)을 준다. 그대로 두면 조수가 말없이 턴을 끝낸다. 이제 채팅 응답은 내용(글·도구 호출·추론)이 담긴 첫 조각까지만 모아 보고(스트림 전체를 붙잡지 않는다), 비었고 요청에 이미지가 있었으면 이미지 자리를 「못 봤다」 글(`OPENAI_COMPAT_IMAGE_OMITTED_NOTE`)로 바꿔 한 번 더 보낸다. 그래도 비거나 이미지가 없었으면 422 `empty reply` 로 바꿔 「빈 답을 돌려줬어요」 문장이 뜬다(422 는 전송 계층이 자동 재시도하지 않는다). 테스트 openAiCompatEmptyReply 계약.

## 조수·팀 모드 렉 (2026-10-15)

증상: 조수 패널을 열거나 팀 모드로 들어가면 편집기에서 사실상 아무것도 못 한다. 가설 「Phaser 렌더가 범인」은 **측정으로 기각**됐다 — Phaser step 비용 p50 0.3ms, 렌더하는 프레임 비율 11~16%, 팀 스트림 중에도 렌더 비용 p95 6ms. 범인은 메인 스레드의 JS·스타일 재계산이다.

### 측정법

- 하네스: `scripts/qa/perf-ai-lag.mjs`(결과 `verify-shots/perf-ai-lag/<LABEL>.json`), 전/후 표는 `node scripts/qa/perf-ai-report.mjs <전> <후>`.
- 실제 편집기(Phaser 포함)·실제 스토어·실제 입력창(`ai-input`→`ai-send`) 경로이고 **모델 서버만 대본 NDJSON** 이다. 같은 96×80 마을 위에서 idle → panel → stream(조수 1명, 생각·도구·map_delta·체크포인트) → team(팀장+시공 2+검수) 순으로 돌고, 각 시나리오 안에서 칠하기 드래그·가운데 버튼 팬·Ctrl+휠 줌 «입력 구간» 을 같이 잰다.
- 지표: Phaser step 간격/비용, Long Task, Long Animation Frame 스크립트 귀속, 입력 큐 지연, 체크포인트 ACK ms, CDP 프로파일(`PROFILE=1`, self/inclusive/호출 경로).
- 옵션: `SCENARIOS` `STREAM_SEC` `VILLAGE` `PROFILE=1` `NOINPUT=1`(스트림 비용만 분리) `ATTR=1`(rAF/타이머 등록자) `GBCR=1`(강제 레이아웃 호출자·DOM 변경 수) `TRACEGC=1`(V8 GC 일시정지).
- 실행: 이 박스는 크로미움이 ERR_NETWORK_CHANGED 로 백지가 나므로 `unshare -rn bash -c 'ip link set lo up; npm run dev:worktree -- --port 99NN & …; QA_BASE_URL=… LABEL=… node scripts/qa/perf-ai-lag.mjs'`. dev 서버는 `npm run dev:worktree` 로만(vite 직접 호출 금지). 전/후 비교는 origin/main 을 별도 워크트리에 두고 같은 스크립트로 돌린다 — 결과 파일이 그 워크트리의 `verify-shots` 에 생기니 복사할 것.

### 기준선(같은 머신·같은 대본, 전→후)

| 지표 | 수정 전 | 수정 후 |
|---|---|---|
| team 프레임 gap p95 / 최대 | 209 / 4153 ms | 65 / 2345 ms |
| team 100ms 넘는 프레임 | 65 | 20 |
| team Long Task 합 | 27.9 s | 14.0 s |
| team 칠하기 중 Long Task 합 | 11.4 s | 1.1 s |
| stream gap p95 | 107 ms | 46 ms |
| 체크포인트 ACK 중앙값 (stream / team) | 1039 / 957 ms | 534 / 547 ms |
| idle 칠하기 Long Task 합 | 3.6 s | 0.15 s |

### 고친 병목 (한 커밋씩)

1. **체크포인트 저장 왕복 검사 직렬화** — `checkRoundtrip` 이 매 적용마다 프로젝트 전체를 문자열로 만들었다. 이미 검증된 타일셋 항목의 타일별 배열(tileMeta·passability·priority·terrain)을 같은 길이의 placeholder 로 바꿔 왕복 텍스트를 49.7→15.0 MB 로 줄였다(`sharedDictionaryJson.roundtripTilesetPiece`; 근거: `validateTileset` 만 이 네 필드를 읽는다는 Proxy 추적). dev-showcase 경로의 쓸모없는 저장 복제도 건너뛴다(`canSaveDevProjectOverride`).
2. **스트림 이벤트마다 강제 레이아웃** — 존재 표시·상태바·대화 스크롤·작업 탭이 DOM 을 쓴 직후 `getBoundingClientRect` 를 불러 동기 레이아웃을 유발했다. rAF 한 번으로 합치고, 바뀐 것만 제자리에서 쓰고, 값이 같으면 쓰지 않는다(스타일 재계산 3062→1441). 연출(고스트·시공 막)은 그대로.
3. **붓 한 번마다 라벨 점수 재탐색(약 140ms)** — `resolveForestCanopyReplacementExemptTileIds` 가 칠할 때마다 타일셋 전 라벨을 다시 훑었다. 스토어 타일셋 객체(제자리 수정 금지 계약)를 열쇠로 한 WeakMap 으로 기억한다.

### 못 고친 것 · 불확실한 것

- 팀 스트림에서 1.7~2.3 s 짜리 단발 정지가 남아 있다(setTimeout 콜백·`import.then`, GC, 릴리프 굽기 `ground` 전체 재굽기, `databaseModal.ts` rAF `run` 130~160 ms). 원인을 하나로 못 박지 못했다.
- 체크포인트 한 번의 동기 구간이 아직 ~0.5 s 다. 남은 큰 몫은 `eventDraftVault.cloneKeepingDigests` + `shareContentDigests`(팀 11회 체크포인트에서 합 ~3.7 s). 이 복제는 detached draft(도구가 제자리에서 계속 고친다)와 스토어를 분리하는 격리라 생략할 수 없다 — 줄이려면 바뀐 맵만 복제하는 구조 공유가 필요하고 이번에는 위험이 커서 하지 않았다.
- 이 하네스는 dev-showcase 경로다. 실제 Electron/호스트 저장 경로(`viewSubmit`, `saveMapPatch`)는 재지 않았다. 병목 1의 «저장 복제 건너뛰기» 는 하네스 환경 한정 효과다.
- 하네스 한 번의 편차가 크다(팀 최대 정지 2~4 s 는 실행마다 다르다). 판정은 p95·Long Task 합·ACK 중앙값 같은 합계로 하고, 한 번의 최댓값으로 회귀를 선언하지 마라.

### 2차 렉 개선 (2026-11-30 실측, 같은 96×80 마을 · `STREAM_SEC=16`)

| 지표 | 수정 전(`before`) | 수정 후(`after3`) | 변화 |
|---|---|---|---|
| stream 체크포인트 ACK 중앙값 | 4,560 ms | 425 ms | -90.7% |
| team 체크포인트 ACK 중앙값 | 1,600 ms | 347 ms | -78.3% |
| stream Long Task 합 / 최대 | 32,361 / 4,638 ms | 14,338 / 2,366 ms | -55.7% / -49.0% |
| team Long Task 합 / 최대 | 26,025 / 2,666 ms | 12,804 / 853 ms | -50.8% / -68.0% |
| stream 프레임 gap 최대 / renderCost p95 | 5,518.2 / 349 ms | 2,398.3 / 42.7 ms | -56.5% / -87.8% |
| team 프레임 gap p95 / 최대 / renderCost p95 | 466.2 / 2,712.9 / 435.8 ms | 189.3 / 904.2 / 33.2 ms | -59.4% / -66.7% / -92.4% |

고친 핵심 병목:
1. **인라인 미니맵 `structuredClone`·아틀라스 재구이 + 중복 썸네일 래스터화 제거** — `aiActivityTelemetry.createInlineMinimap` 이 도구 이벤트마다 수 MB 타일셋을 `structuredClone` 하고 빈 캐시로 아틀라스를 다시 구워 6~7초+GC를 태웠다. `mapThumbnail.renderSharedMapStage` 로 4개 소비자(맵 목록·플로팅 미니맵·팀 날개·활동 미니맵)가 단일 512px 스테이지를 공유하고, 큰 맵은 16행 단위로 `yieldToTask` 분할 렌더한다.
2. **체크포인트 릴리프 전체 재굽기(`fullReasons.ground`) 차단** — `reliefGroundSurface.ts` 가 비-맵 스코프 변경에 `grounds.clear()` 하던 것을 `projectSwitch` 로 한정하고, 같은 타일셋·크기의 새 맵 스냅숏은 `old.cells` 제자리 diff 로 `old.surface` 정체성을 유지해 증분 창 패스로 전환했다.
3. **체크포인트 왕복 검사(`checkRoundtrip`) 및 피-체크포인트 복제·커밋 diff 슬라이싱** — `sharedDictionaryJson.runFastRoundtripCheck` 가 이미 검증된 불변 타일셋·미수정 번들 타일셋의 15~67MB 재직렬화·재파싱과 `referenceDocumentsOwner` 11.3MB 재복제를 건너뛰고 얕은 사본으로 참조·공간 검증만 유지한다. `aiPiPublication` 체크포인트처럼 소유권이 완전히 넘어오는 경로는 `ownedProposal: true` 로 생 초안이 없을 때 `cloneKeepingDigests` 를 생략하고, `projectCommitLog.settlePendingManualDigestSliced` 는 `primeBundledTilesetDiffViews` 를 먼저 슬라이싱한다.
4. **숨겨진 DB 모달 · 비활성 상태바 · 스트리밍 강제 레이아웃 및 DOM 재구축 제거** — 닫힌 `databaseModal`(체크포인트당 ~200ms + `scrollTop` 1만 회), 비활성 `aiStatusBar`, 오버레이 없는 `editorMoodPreview`, `aiConversationScroll`·`agentPreviewRenderers` 강제 레이아웃을 rAF/지연 갱신으로 전환하고, `aiTeamSidebar`·`aiRunStream`·`aiCanvasActivity`·`aiTeamBoard`·`aiActivityView`·`aiTeamWing` 에 시그니처 가드와 `characterData` 갱신을 넣었다. `tilePaletteCatalog.catalogToken` 은 불변·번들 타일셋을 `WeakMap` 메모이즈한다.
5. **추가 최적화 패스(`after5`, 스택 PR #5594)** — `contentDigest` 의 `isFreshObject`/`isFreshArray` 무할당 순회, `ReliefPagedImage` 오프스크린 LRU 페이지 보존(`MAX_RETAINED_PAGES=48`) + `syncView()` 24ms 프레임 분할 굽기, `mapThumbnail` 220ms 디바운스·구 스냅숏 청크 중단, `bundled.collectPlayStrings` 숫자 키 스킵 및 타일셋 문자열 캐싱, `aiPiAgentCommand` 최종 병합 `ownedProposal: true`, `agentPreviewRenderers.refreshDomMarkers` rAF 배치, `removeLegacySpriteReferences` 원시값/relief 스킵으로 `stream` Long Task 합 **12,801ms(-60.4%)**, `stepCostMax` **142.3ms(-90.8%)**, `renderCostP95` **22.7ms(-93.5%)**, `team` 최대 프레임 갭 **586.2ms(-78.4%)**, `team` Long Task 최대 **543ms(-79.6%)** 까지 추가 단축.
6. **백그라운드 체감 + 사용자 제스처 최우선 패스(`after7`/`after8`, 스택 PR #5596)** — `commitChangeset`→`projectLint`→`runFastRoundtripCheck` 에 `unchangedBaseline` 을 전달해 체크포인트 #1 의 미변경 스토어 타일셋 67MB 재직렬화·재파싱(2,351ms 프리징)과 미변경 `battleAnimations` 왕복 재직렬화 제거, `applyChangesetToStore`→`store.replace` 의 `onApplied` 구간까지 `ContentDigestEpoch` 공유, `removeLegacySpriteReferences` `for..in`+원시값 즉시 스킵, AI 실행 중 `store.baselineFrom`/`projectCommitLog`/`aiChatPanel` 추측성 예열 보류 + `sha256HexPiecesSliced`/`PRIME_SLICE_MS` 5ms 분할, 전역 `body:has()` 정리(`has-team-session-bar`/`has-assistant-open`/직계 자식 `>`) 및 실시간 상태 표면 `contain: style`, `waitForMapGestureIdle` + `shouldDeferReliefRender`(팬·드래그 포함) + `aiActivityView`/`aiCanvasActivity`/`aiRunStream` 제스처 중 DOM 갱신 양보, `CameraScrollbars` 팬 시 박스/레이아웃 스타일 재기록 제거(`onPanMove` 193ms→36ms), `agentPreviewRenderers` 고스트 DOM 마커 제자리 재배치 및 캔버스 지오메트리 캐시, `aiConversationScroll` 자동스크롤 강제 `scrollHeight` 차단, `EditScene` `OVERLAY_GEOMETRY_TTL_MS` 1000ms 확장. 실측(`after8` vs `before`): `stream` Long Task 최대 **568ms(-87.8%, 1초 이상 프리징 0건)** · 프레임 gap 최대 **671.7ms(-87.8%)** · 칠하기 중 Long Task 합 **1,313ms(-85.5%)** · 힙 **1,211MB(-52.4%)**, `team` 칠하기 입력 지연 p95/최대 **17.0 / 22.5ms**(60fps 수준) · 칠하기/팬 Long Task 합 **958 / 588ms**(after5 대비 -75.8% / -78.5%) · 팬 입력 지연 p95 **64.4ms**(after7 대비 -72.8%) · 체크포인트 ACK 중앙값 **334ms(-79.1%)** · 총 소요 시간 **21.6s(-42.6%)**.
7. **루트 스타일 무효화·강제 레이아웃 0화·체크포인트 CPU/GC 절감 패스(`after9`/`after10`, 2026-11-30)** — `fontTheme.ts`(`:root` `--font-*`)·`mode.ts`(`body[data-battle-model]`)·`menu.ts`(`toolbar-save`)·`aiChatPanel.ts`/`aiDirectorChrome.ts`(`data-ai-state`)에 값 변화 가드를 넣어 스토어 구독마다 2.3만 노드 전역 스타일 무효화와 250+ 중복 DOM 변이를 차단했다. `agentPreviewRenderers.positionPhaseChip` 을 수동 `ResizeObserver` 캐시로, `aiConversationScroll.scroll` 을 브라우저 `scrollTop = 0x3fffffff` 네이티브 클램프로, `mapList.ts` 를 `activeId` 변경 시로 한정해 3대 강제 레이아웃(`237ms` / `200~222ms` / `93ms`)을 모두 **0ms** 로 없앴다. `CameraScrollbars` 에 `contain: layout style` 과 읽기→쓰기 분리, `EditScene.cachedOverlayGeometry` 제스처 중 재측정 생략·AI 중 5s TTL, `mapSidebarSection`/`aiConversationScroll`/`mapThumbnail` 제스처 양보 및 4ms 시간 분할을 적용했다. 데이터 경로에서는 `references.ts`(`stateIds`/`elementIds` 루프 밖 호이스팅), `resourceReferenceValidation.ts`(정적 내장 ID 메모이즈), `defaultAssets.removeLegacySpriteReferences`(기준 프로젝트 동일 참조 스킵), `sharedDictionaryJson.runFastRoundtripCheck`(미변경 `resourceProfiles` 재사용), `aiLaneManager`(`ownedProposal: true`), `contentDigest`/`projectClone`/`mapEditHistory`/`eventDraftVault`(스토어 소유 `database.battleAnimations` 불변 공유·신뢰), `aiPiAgentCommand`(`seedBundledTilesetDigestsSliced` 선행 심기로 62만 NodeMemo 할당 방지)을 적용했다. 실측(`main-base` 대비 `after9`/`after10`): `stream` 스타일 재계산 **1,360→851(-37.4%)** · 레이아웃 **201→165(-17.9%)** · 메인 스레드 GC **9,426→3,702ms(-60.7%)**, `team` 스타일 재계산 **630→480(-23.8%)** · 레이아웃 **181→149(-17.7%)** · `scriptMs` **5,195→3,289ms(-36.7%)** · 칠하기 입력 p95 **129.4→58.4ms(-54.9%)** · 팬 입력 최대 **1,072.1→224.8ms(-79.0%)** · `stepCostMax` **311.9→101.4ms(-67.5%)** · `renderCostP95` **81.3→29.0ms(-64.3%)**.

## 이미지 용도 분리 — 배경·대형은 이미지 모델, 도트는 텍스트 모델 (2026-10-16, 미결 5건 결정 2026-10-16)

사용자 요청: 「AI 설정에서 이미지 생성 모델을 용도별로 분리. 배경·대형 이미지(타이틀·오프닝·컷신 스틸 등)는 GPT 생성형 이미지, 도트를 찍어야 하는 것(타일셋·캐릭터셋 등)은 Argon 또는 Claude(코드 손 도트).」

- **라우터 하나**: `src/ai/imageRoute.ts` 의 `IMAGE_PURPOSES` 표가 정본이다(`generative` / `dot-text` / `upload-only`).
  `resolveImageRoute(purpose, config)` 는 순수 함수. 새 그림 경로는 이 표에 한 줄을 먼저 넣고 `generateAiImage({ purpose })` 로 넘긴다.
- **막기**: `generateAiImage` 와 Bun 워커 `createWorkerImageGenerator`(`scripts/lib/piPresentationTools.ts`)는 purpose 가 `dot-text`·`upload-only` 면
  네트워크 호출 전에 `ImageGenerationError` 로 거절한다. purpose 는 서버로 보내지 않는다. purpose 가 없는 호출은 종전 그대로(설정의 이미지 모델 칸).
  모든 앱 안 호출처가 purpose 를 넘기는지는 `test/imageRoute.test.ts` 의 소스 스캔이 본다(**작성만 했고 이 작업에서는 실행하지 않았다**).
- **도트 저작 모델**: `AiConfig.pixelModel`(`{provider, model, thinkingLevel}`) + `modelSelectionOverrides.pixel`. 이미지 모델이 아니라 **텍스트 모델**이
  격자 문자열·좌표로 픽셀을 쓴다(`src/ai/pixelModel.ts`). 지금 이 칸을 읽는 곳은 `resolveSurfaceAiConfig` 의 두 표면이다
  (`src/ai/assistantEndpoint.ts`) — `workshop-draw`(공방 그리기)와 `pixel-draw`(낱장 도트 찍기, 2026-10-16 추가, 아래 「결정」). 검수(`workshop-review`)는 그림을 읽는 일이라 시각(vision) 역할 그대로다.
  **조수 채팅 본체(`chat` 표면)는 이 칸을 읽지 않는다** — 채팅이 부르는 «도트 찍는 도구» 가 `pixel-draw` 로 이 칸을 읽는다.
- **옛 설정 호환**: 저장값에 `pixelModel` 이 없으면 만들지 않는다(`loadAiConfig` 가 비워 둠) → 공방 그리기는 예전처럼 계획·최종 판단(ultrabrain) 모델.
  모달은 「계획·최종 판단 모델을 따라가기」로 보여 주고, 도트 칸을 만지지 않은 채 다른 칸을 바꿔 저장해도 `pixelModel` 이 몰래 생기지 않는다(`scripts/qa/image-model-split.mjs` 의 legacy 시나리오).
  새 설정(`defaultAiConfig`)도 이 칸을 비워 둔다(2026-11-16) — 계획 모델(공장 기본에서는 Claude Sonnet 5.5 · high, 2026-11-23 — 그 전 2026-11-16 은 Opus 5.5 · medium)을 따른다. 그 전에는 새 설정만 Google Gemini 4 Argon · 보통으로 채웠는데,
  이 칸은 계정 선택(맞추기 포함)을 따라 바뀌지 않아서(`providerSelection.ts`) Google 연결이 없는 사용자의 도트 저작이 막혔다.
- **선택지**: `PIXEL_MODEL_CHOICES` — Argon, Claude(Opus/Sonnet 4.5·4.6 = Antigravity 카탈로그에 실제 있는 id), GPT-6.1 Sol. 계정에서 실제로 쓸 수 있는지는 요청 때 오류로 알려 주며 자동 대체하지 않는다.
- **화면**: 모델 탭의 「이미지」 절이 두 묶음이다 — 「배경·대형 이미지 — 생성형 이미지 모델」(기존 제공자·모델·추천·상태 그대로, 추천 문구에서 «픽셀 타일·캐릭터가 안정적» 문장을 뺐다) /
  「도트 저작 — 텍스트 모델이 격자로 찍기」(모델·추론 강도·상태). 문구는 4개 언어 카탈로그(en/ja/zh 각 +16). `aiChatPanel.ts` 는 건드리지 않았다.
- **증거 스크립트**: `bun scripts/qa/image-route-table.ts`(모델 호출 없이 용도별 라우터 출력표·입구 거절·공방 표면 모델), `scripts/qa/image-model-split.mjs`(격리 netns 에서 모달 캡처·저장 확인).

### 용도 분류표 (근거 = 파일:줄, 2026-10-16 origin/main 15f8ce5 기준)

| 용도 id | 갈래 | 근거 | 비고 |
|---|---|---|---|
| title-art | 생성형 | `src/editor/titleArtGeneration.ts:47`, 워커 `scripts/lib/piPresentationTools.ts` | 타이틀 키아트 |
| title-logo | 생성형 | `src/editor/titleLogoGeneration.ts:45` | 흰 바탕 로고 → 투명 잘라내기 |
| title-depth | 생성형 | `src/editor/titleDepthGeneration.ts:84` | 흑백 깊이 지도(흐려도 됨) |
| opening-still | 생성형 | `src/editor/openingImageGeneration.ts:110` | 오프닝·게임오버 스틸, 전경 레이어 |
| cutscene-backdrop | 생성형 | `src/editor/tools/cutsceneArtTools.ts` | 컷신 배경(도로 띠 빈 무대). style:game 이어도 이미지 모델 → 320×240 도트화 |
| cutscene-illustration-sprite | 생성형 | 같은 파일 | style:illustration(회상·환영·꿈) 소품 컷아웃 |
| **cutscene-sprite** | **도트(낱장)** | 같은 파일 `drawsGameSpriteAsDots` | **결정 1**: style:game 소품은 도트 저작 모델이 격자로 찍는다(`src/ai/dotTextImage.ts`) |
| backdrop · title-picture · picture | 생성형 | `src/editor/imageAssetGeneration.ts:33`, `src/ai/imageGenerationQueue.ts:101`(필드 kind) | generate_image_asset · 「그림 표시」·피커 AI 칸 |
| faceset | 생성형 | `src/ai/imageGenerationQueue.ts:101`(kind faceset) | 얼굴 바꾸기·배우 얼굴 칸 |
| character-appearance | 생성형 | `src/editor/characterAppearanceGeneration.ts:105` | «hand-drawn 2D portrait, 도트 아님» 프롬프트 |
| **item-icon** | **도트(낱장)** | `src/editor/aiDatabaseGeneration.ts`(DB 「AI 로 만들기」 아이템 그림) | **결정 3**: 32px 투명 도트 아이콘을 도트 저작 모델이 찍는다 |
| **chat-pixel-art** | **도트(낱장)** | `src/editor/imageAssetGeneration.ts`(`generate_image_asset kind:picture pixel:true`) | **결정 4**: 조수 채팅이 도트로 달라고 한 아이콘·소품 |
| interview-scene | 생성형 | `src/editor/interviewSceneGeneration.ts:45` | **결정 2 확정**: 도트 격자 검수까지 하지만 이미지 모델로 생성한다(유지) |
| concept-thumb | 생성형 | `src/concepts/draft.ts:96`, 프롬프트 `src/concepts/art.ts:24` | **결정 2 확정**: «SNES 도트 썸네일» 이어도 이미지 모델로 생성한다(유지) |
| tileset · map-object · interior-prop | 도트(텍스트) | 공방 `src/harnesses/_core/workshop/engine.ts:142`(`workshop-draw`), 표 `src/ai/assistantEndpoint.ts:107` | 지금 `pixelModel` 을 읽는 유일한 소비자 |
| object-form-reference | 생성형 | `src/editor/workshop/pixels.ts` `referenceImage`(공방 엔진 참고 단계 `engine.ts` `makeReference`) | 2026-10-21: 공방 새 기물의 **모양 참고 그림**. 그리는 모델만 보고 화소가 되지 않는다(판 임시 기록, 설치·저장·스토어 없음). 그림 계정이 없으면 참고 없이 그린다 — `openwiki/editor-workshop.md` 「참고 그림 단계」 |
| charset | 도트(텍스트) — 앱 안 소비자 없음(가드 전용) | `src/editor/tools/mechCharsetTools.ts:1-4`(`author_actor_charset` = 결정적 코드 도트, 모델 호출 없음) | RM2000 캐릭터 대량 저작은 외부 하네스 `charset-actor`(이 설정과 무관) |
| user-upload | 업로드만 | `src/editor/panels/databaseResourcePickerDialog.ts:240`(AI 칸은 title·backdrop·still 만), 본문 위 「charset/battleCharset/chipset/parallax 타일링은 제외」 | 생성 경로 없음 |
| (제외) 몬스터·트레이너 | 별도 하네스 | `src/harnesses/monster-collect-species/node/imageSource.ts`, `src/harnesses/battle-trainer-sprites` | 생성→격자 도트화+사람 pick. **라우터를 거치지 않고 건드리지 않았다** |
| (제외) 컨셉 하네스 | 별도 경로 | `src/harnesses/game-concepts/node/draw.ts:12-13` | 노드 쪽이 `openai-codex`/`codex-image-default` 를 직접 고정 |

### 결정 (2026-10-16)

사용자가 「내 추천대로」 하라고 위임해 아래 다섯을 정했다. 코드·표·QA 출력은 이 결정을 따른다.

1. **컷신 `style:game` 스프라이트 → 도트 텍스트 경로.** 용도 id `cutscene-sprite`(dot-text, 표면 `pixel-draw`). `generate_cutscene_art role:sprite style:game` 은 이미지 모델을 부르지 않고
   도트 저작 모델이 `tiles×16`px 긴 변의 투명 PNG 를 격자로 찍는다. 긴 변 64 이하는 1배, 넘으면 칸이 64 이하가 되는 가장 작은 정수 배로 확대한다(타일 5칸 이상은 도트가 2~4배 굵어진다).
   **컷신 배경(backdrop)은 생성형 그대로**이고, `style:illustration` 소품은 생성형(`cutscene-illustration-sprite`)이다.
   이미지 생성기만 꽂힌 헤드리스 QA 하네스(`setCutsceneArtGenerator`, 도트 호출 없음)는 «준비된 그림을 그대로 쓰는 대역» 이라 옛 경로를 유지한다 — 앱·Bun 워커는 항상 도트 경로다
   (워커는 시작 때 `setDotTextChat` 으로 요청에 실린 `pixelModel` 을 꽂는다).
2. **인터뷰 장면 배경·컨셉 썸네일 = 생성형 유지(변경 없음, 확정).** `interview-scene`·`concept-thumb` 는 표에서 생성형 그대로다.
3. **아이템 아이콘 → 도트 텍스트 경로로 전환했다.** DB 「AI 로 만들기」 의 아이템 그림은 `item-icon`(dot-text)이다. 32px 투명 PNG 라 흰 배경 지우기(`flattenGeneratedArtwork`)를 건너뛴다.
   프롬프트(`artworkPromptFor`)는 흰 배경이 아니라 투명 배경을 요구한다. 구조상 막히는 부분은 없었다 — 한 장 한 번 호출이라 공방(후보·검수)을 거치지 않는다.
4. **조수 채팅의 도트 찍기는 `pixelModel` 을 쓴다.** 새 용도 `chat-pixel-art`(dot-text, `pixel-draw`) + 도구 `generate_image_asset` 의 선택 인자 `pixel:true`(kind=picture 만): 32px 도트 아이콘·소품을
   도트 저작 모델이 찍는다(생략하면 종전처럼 이미지 모델). 컷신 도트 소품(1)도 조수 채팅 도구라 같은 경로다. 채팅 본체(`chat` 표면, 감독 모델)는 그대로이고 도구 안에서만 도트 저작 모델을 부른다.
   코드 손 도트 도구(`author_actor_charset`·`build_hand_interior_room` 등)는 모델 호출이 없는 결정적 도구라 이 설정과 무관하다.
5. **레거시 설정은 일괄 변환하지 않는다.** `pixelModel` 이 저장돼 있지 않으면(옛 설정) 새 라우팅도 `follows`(계획·최종 판단 모델)로 간다 — `loadAiConfig` 는 칸을 만들지 않는다.
   2026-11-16 부터 `defaultAiConfig()`(새 설정)도 칸을 비워 `follows` 로 간다 — Argon 보통은 사용자가 모델 탭에서 명시 선택한 값(과 그 전에 저장된 설정)에만 남는다. 워커 요청에는 클라이언트가 **해석한 값**(`resolvePixelModel`)을 싣는다(저장은 하지 않는다).

#### 낱장 도트 입구 (`src/ai/dotTextImage.ts` · `dotTextArt.ts` · `dotTextBrowserChat.ts`)

- `AiSurface "pixel-draw"` = 공방 `workshop-draw` 와 같은 예산(16384)·같은 «도트 저작 모델» 칸. 용도 표의 `surface` 필드(`workshop-draw` | `pixel-draw`)로 가른다(`isPixelDrawPurpose`).
- `generateDotTextImage(request, chat)` 는 순수(llmClient·캔버스 없음): 시스템 프롬프트(정사각 칸·legend `#rrggbb` ≤24색·`.`=투명) → JSON 해석 → 줄 수·폭·legend 검사(틀리면 오류 글로 최대 2번 고치기) →
  여백 자르기 → 정수 배 확대 → 무압축 deflate PNG. 끝까지 깨지면 `DotTextImageError` — 이미지 모델이나 다른 모델로 몰래 대체하지 않는다.
- `generateDotArt({prompt, longSidePx, purpose})` 가 앱 입구다. 낱장 도트가 아닌 용도(생성형·공방·업로드)는 거절한다. 브라우저는 `dotTextBrowserChat`(동적 import)이 `resolveSurfaceAiConfig("pixel-draw")` 로 부르고,
  Bun 워커는 `PiAgentRequest.pixelModel`(protocol.ts, 없으면 `roleModels.deep` → 실행 모델)을 `createWorkerDotTextChat`(piPresentationTools.ts)으로 꽂는다.
- 이것은 «한 번에 한 장» 이라 정본 칩셋 그림이 아니다. 새 타일셋·기물은 공방(후보·검수·3/4 관문)을 쓴다. 낱장 도트는 `object-gate` 영수증 대상이 아니라 컷신 소품·아이콘 같은 프로젝트 리소스다.
- 알려진 한계: 한 변 64 초과 소품은 확대라 도트가 굵다 / 모델이 한 변을 틀리게 세면 고치기 2번 뒤 실패(사용자에게 오류를 그대로 보인다) / 3/4 시점은 프롬프트 계약일 뿐 검수 관문이 없다.
- 검증: `bun scripts/qa/image-route-table.ts`(용도별 표·입구 거절·표면 모델) — `pixel-draw` 줄과 새 용도 5개 포함. 단위 테스트는 `test/dotTextImage.test.ts`·`test/imageRoute.test.ts` 에 썼지만 **이 변경에서는 실행하지 않았다**.

## 왼쪽 사이드바(그리기·지형·활동 막대) 탭 전환 계약 (2026-10-17)

- `renderTilePalette`(`src/editor/panels/tilePalette.ts`)는 `[data-testid="left-palette-root"]` 안의 보조 형제 패널(`[data-testid="relief-side-panel"]`, `[data-testid="rule-audit-panel"]`, `[data-testid="map-history-panel"]`)을 지우지 않고 `mountPaletteShell`로 `.palette-work-shell`만 교체한 뒤 항상 `ensureReliefSidePanel`을 호출한다. `syncMountedPaletteToolPick`도 도구 전환 고속 경로에서 `ensureReliefSidePanel`을 불러 `tool: "relief"` 전환 시 좌측 패널이 지형 편집(`relief-side-panel`)으로 즉시 바뀌게 한다.
- 지형 편집 패널(`src/editor/panels/reliefToolbar.ts`) 상단에는 「타일 그리기」(`data-testid="relief-back-to-paint"`) 복귀 버튼을 두고, 지형 편집 중 왼쪽 활동 막대의 「그리기」(`data-testid="sidebar-tools"`)를 누르면 사이드바를 접지 않고 `selectSidebarLayer("lower")`로 타일 그리기 팔레트로 돌아온다(`src/editor/panels/aiSidebarWorkspace.ts`).
- 스마트 팔레트 탭(`지형 | 프리팹 | 최근 | 개별 타일`, `src/editor/panels/tilePaletteSmart.ts`)을 누를 때 `라벨·태그 검색`(`catalogQuery`)이 남아 있으면 검색어와 디바운스 타이머를 함께 비워, 검색 결과 화면에 갇히지 않고 고른 탭의 카드 목록으로 바로 전환한다.
- 왼쪽 활동 막대의 「스토어」(`data-testid="sidebar-store"`)는 다른 활동 탭과 마찬가지로 좌측 `left-store-pane`만 열고, 전체 화면 스토어 모달(`.store-host`)은 패널 안의 「인기 에셋 둘러보기」(`data-testid="left-store-open"`)를 눌렀을 때만 연다.
  - 2026-10-20: 패널 아래에 「내 에셋 나누기」(`data-testid="left-store-share"`)가 더해져 스토어를 `upload` 탭(3걸음 나누기 마법사)으로 바로 연다. 창 안 계약은 `openwiki/asset-store.md` 「스토어 창 UX」.

## UX 2차 — 도크 배치·서버 AI 꺼짐 문구 (2026-10-21, F24)

- 오른쪽 AI 도크가 열려 있으면 폭 1100px 이상에서는 **레이아웃 폭을 차지**한다(지도 위를 덮지 않는다). 1100px 미만에서는 예전처럼 덮는 오버레이이고 툴바만 비켜 준다(`32-ai-workspace.css`).
- 서버가 AI 를 껐을 때(`hostAiDisabled`) 잠금 막(`aiLockScrim`)과 칩은 같은 「AI 서버에서 꺼짐」 문구를 쓰고, 소용없는 로그인 버튼은 숨긴다. AI 입구 4곳은 그대로 둔다. 대화/조수 탭에는 설명 title 이 붙는다.
- (UI 감사 2026-10-21) 같은 판정을 더 따른다: AI 설정 「계정 추가」 → 「다른 방법으로 연결」의 계정 카드 배지는 503(`OPRN_HOST_OWNER_AI`)이면 「확인 실패」 대신 「AI 서버에서 꺼짐」(`cardAuth` 의 `"hostDisabled"`), 스튜디오 「내 요청」 유휴 줄은 「AI 꺼짐」 / 평소 「요청 없음」(예전 「대기 중」). 잠금 막이 덮는 동안 막 뒤 본문(스타터·대화 기록, `.ai-chat-body` 의 막 아닌 자식)은 `inert` 라 Tab 이 그리로 들어가지 않는다 — 컴포저는 body 밖이라 살아 있다.

## 생성형 그림은 ChatGPT 한 경로 (2026-11-19 오너 결정)

- 에디터의 그림 모델은 `openai-codex / codex-image-default` 다. 저장된 옛 그림 모델·제공자는 설정을 읽을 때 맞추고 다음 저장에 반영한다. 설정의 그림 선택지와 역할표도 같은 모델을 표시한다.
- 브라우저의 `generateAiImage`, 동반 서비스의 `/v1/images/generations`, Pi 워커의 `createWorkerImageGenerator` 가 같은 경로를 쓴다. 걷기 칩의 char-gen 사진·설명 모드는 그림 단계만 이 경로에 연결한다. 도트 격자 저작과 그림을 읽는 역할은 텍스트 모델 계약을 따른다.
- ChatGPT 자격이 없으면 401 과 「그림은 ChatGPT 로만 그려요. AI 설정에서 ChatGPT 로그인을 연결해 주세요.」를 올린다. 다른 이미지 제공자로 다시 요청하는 분기는 없다.
- **Codex 는 모델을 보내지 않는다**: `scripts/lib/codexImageRuntime.ts` 는 `image_generation.model` 을 **생략**하고,
  응답이 `tools[{type:"image_generation", model}]` 로 되돌려 준 값을 `GeneratedImage.model` 로 기록한다.
  실측(2026-11-07 19:49): 모델을 빼자 백엔드가 `gpt-image-2-codex` 를 골랐다(PNG 1,071,169 B). 고정값은
  god-tibo-imagen 기본 `gpt-image-2.5-sunburst` 였고, 그 값이 라우트가 실제로 쓰는 모델보다 낡았다.
- **거짓 성공 제거**: read 모드 그림 도구 5종(`generate_title_art` · `generate_image_asset` ·
  `generate_battle_backdrop` · `generate_game_over_image` · `generate_character_appearance`)이
  `{status:"ui-required"}` 를 `ok:true` 로 돌려주던 것을 `image-generation-unavailable` 하드 오류로 바꿨다
  (`imageGenerationHandoffRefusedError`). 세션 v1·Pi 는 run 전에 가로채므로, 여기까지 오는 호출은 생성기가 없는 경로뿐이다.
- 계약 검사는 `test/imageRoute.test.ts`, aiImageSettings 계약, imageGenerationClient 계약, `test/ohMyPiHttp.node.test.mjs` 에 둔다.
- **매트릭스**: 인증 × 런타임 실측표는 `~/claude-viz/terra-fun-game.html` 절 5 (http://mdc-server:18301/terra-fun-game.html).



## 제공자 사용 한도 — 레일 한도 칩과 멈춤 문장 (2026-11-10, ai-quota-aware)

배경: 점수 측정 중 terra 제공자 한도가 떨어졌는데(중계 `~/.opencodex/usage.jsonl`: 55초 안에 429 8건) 조수 화면은 「AI 사용 한도에 도달했어요. 잠시 후 다시 시도해 주세요.」를 두 번 겹쳐 말했을 뿐 **어느 연결인지·무엇을 하면 되는지**가 없었고, 톱바 연결 칩은 #4206 개편 뒤 화면에서 빠져 있었다. 조수 실행(`/v1/agent/run`)은 HTTP 200 NDJSON 이라 429 가 상태 코드로 오지 않으므로 `companionConnection` 의 429 경로(칩 「사용 한도 초과」)는 실행 중에 한 번도 타지 않았다.

- 판정: `src/ai/providerQuota.ts isQuotaOrRateLimitError` 한 곳. 429·`insufficient_quota`·`RESOURCE_EXHAUSTED`·rate limit·usage limit·우리 한국어 문구. 502·소켓 끊김·인증 오류는 한도가 아니다.
- 멈춤: `aiPiAgentCommand.ts reportQuotaStop` — 실패 두 경로(던짐·스트림 오류)에서 한도면 상태 줄 「<제공자> 사용 한도 — 멈춤」, 말풍선 「<제공자> 사용 한도(쿼터·속도 제한)에 걸려 작업을 멈췄어요…」 + 「다른 AI 연결로 바꾸기」(AI 설정), `reportTransportHealth(false, 429)` 로 칩을 「사용 한도 초과」로. 성공 문장은 쓰지 않는다. 의도 해석 단계 실패(`appendIntentFailure`)도 제공자 이름을 넣는다.
- 한도 칩: `src/editor/panels/aiQuotaChip.ts` 가 조수 레일 상태 문장 앞에 선다. 「<제공자> · 남음 63%」(가장 적게 남은 창) 또는 「<제공자> · 한도 알 수 없음」. 숫자를 지어내지 않는다. 누르면 AI 설정.
- 사용량 조회: 동반 서비스 `GET /auth/usage?provider=` → Node 어댑터 `usage`(키는 `resolveRequestApiKey`) → `scripts/lib/providerUsageRuntime.ts` 가 순수 Node `fetch` 로 직접 조회한다(`@oh-my-pi` 의존 제거; Codex ChatGPT 백엔드 `https://chatgpt.com/backend-api/wham/usage`, Google Antigravity 직접 OAuth 는 비활성). 응답은 `{provider, readable, fetchedAt, windows:[{label, remainingFraction?, resetsAt?, exhausted?}], reason?}` 이고 토큰은 싣지 않는다. 사용자 지정(OpenAI 호환)·로컬 CLI 는 `readable:false`. 칩은 60초마다·설정 변경·전송 상태 변화 때 다시 읽는다.
- 제공자별로 읽을 수 있는 것(공식 문서·응답 헤더 기준)은 레인 보고 http://mdc-server:18301/ai-quota-aware.html 표에 있다. Codex·Antigravity 사용량 경로는 각 CLI 가 쓰는 계정 경로라 공개 문서가 없다(비공식).
- Tests: providerQuota 계약, `test/ohMyPiHttp.node.test.mjs` 「GET /auth/usage」.