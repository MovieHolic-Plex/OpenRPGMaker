# Editor Event Authoring

## 보기 셋·장면 카드 (2026-11-24, 목업 v2)

이벤트 편집기에는 보기 셋(쉬움·보통·고급)이 있다. 바꾸는 곳은 머리줄 ⋯ 메뉴 맨 위 한 줄(`event-editor-view-level-*`)뿐이고, 사람마다 `localStorage` 키 `oprn.event-editor.view` 에 하나만 남는다(이벤트·프로젝트마다 아님). 키가 없으면 쉬움, 옛 `oprn.event-editor.advanced=1` 이면 고급, 자동화 브라우저와 단위 시험(vitest)은 고급으로 시작한다(기존 스펙·표면 기준선이 명령 목록을 찾는다). 구현 `beginnerChrome.ts` · `modal.ts` `renderViewLevelRow`.

- **쉬움·보통**은 명령 목록 대신 **장면 카드**(`sceneCards.ts` 모델, `sceneCardsView.ts` 그리기)를 그린다. 저장 형식은 그대로다 — 카드는 명령 경로를 들고 있는 보기일 뿐이다. 묶기 규칙: 주석 명령(m2 `m2-088-comment`)은 카드 경계이자 이름, 없으면 화자 있는 문장·표정·말풍선은 대화, 소리·화면·컷신은 연출, 이벤트 움직임은 등장, 상점·전투·갈림·선택은 명령 하나가 카드 하나. 얼굴·라벨·기다리기·스위치 같은 조용한 명령은 앞 카드에 붙는다. 「전투 → 전투 결과 갈림」은 전투 카드 하나와 이기면·지면 갈래다. 대사는 게임 대화창 그림, 상점은 상점 창 그림으로 보인다. 카드를 두 번 누르면 첫 명령 설정 창이 열린다. 스크립트처럼 카드가 못 그리는 명령은 「세부 명령 n개」로 그 카드만 줄을 펼친다.
- 페이지 탭 줄 앞 머리말은 쉬움 「때」, 보통 「상태」(`event-scene-page-label`)이고, 초보 머리말 「무엇을(명령 목록)」은 두 보기에서 숨는다. 페이지가 많아도 목업처럼 탭을 그대로 둔다(고르기 상자로 접지 않는다). 탭은 이름만 보이는 알약이다(번호·조건 줄 숨김).
- 쉬움·보통은 왼쪽 설정 칸을 그리지 않는다. 그 칸에서 보이던 「모습」·「시작 방식」 필드셋은 페이지 줄 앞 칩 줄(`event-scene-who-when`)로 **노드를 옮겨** 그대로 쓴다. 조건·우선순위·통행 같은 나머지 설정은 고급 보기에 있다. 넓은 창(901px~)에서 카드는 → 로 이어진 격자, 좁은 창은 한 줄이다(`scene-cards.css`).
- **쉬움**은 줄 수·카드 추가·명령 도구줄·이벤트 이름 칸을 숨기고(이름은 글자로), **보통**은 카드마다 「n줄」과 「+ 카드」를 더한다. **고급**은 지금의 명령 목록 화면 그대로이고 아래 절의 「고급 설정 펼치기」는 고급에서만 보인다.
- 실측(폴른 스타 오든 상점, 실제 앱 1440): 처음 보이는 조작 쉬움 9 · 보통 11 · 고급 12. 시험.
- **맨 아래 한 줄 고치기**(`eventEditLine.ts`): 조수 창(도크)과 도구줄 조수 단추는 편집기에서 빠졌다. 한 줄에 적고 Enter 하면 공용 조수 경로(`sendAiAssistantMessage` `deferApply`)의 초안에서 **이 맵 이벤트들의 명령 변경만** 골라(`eventCommandChanges`). 먼저 지금 페이지 범위(`eventCommandScope`)의 빠른 길로 보낸다(위키·의도 분류·플래너 없음, 범위 없이 보내면 조수 v2 플래너가 15분을 넘겼다: 실측 2026-11-25). 바뀐 것이 없고 이어진 이벤트가 있을 때만 같은 맵 전체 길로 한 번 더 보낸다. 페이지 명령 기록(`replaceAll`)으로 바로 적용한다. 퍼즐 정답처럼 이벤트 여럿에 걸친 요청을 위해 같은 스위치·변수·물건을 쓰는 같은 맵 이벤트(`linkedMapEvents`)를 지시문에 알려 주고, 그런 한 번은 되돌리기 한 단계다. 연 이벤트만 Ctrl+Z 로 되돌리면 같은 단계의 다른 이벤트도 되돌린다(`pruneUndoneSteps`). 다른 맵·자료집, 이벤트 모습·조건·페이지 수, 이벤트 더하기·빼기는 통째로 거절한다. 바뀜 맨 위 줄은 2.5초 노란 테두리(`.is-line-changed`, 카드는 `.is-changed`), 입력칸 위에 「무엇이 바뀌었나」 한 줄, 옆에 남은 단계 수가 보이는 되돌리기(한 단계씩, Ctrl+Z 와 같은 기록). 초안이 그 범위 밖을 건드리거나 조수가 실패하면 아무것도 바꾸지 않고 「못 고쳤어요: …」 한 줄이다. 우클릭 「AI 로 이벤트 …」 같은 조수 입구는 이 입력칸에 초점을 준다(`focusEventEditLine`). 도크 모듈 `aiAssist.ts` 는 되돌릴 수 있게 남겨 두었다. 명령을 빼도 되는지는 사용자 문장의 낱말이 아니라 생성기가 적은 `intent`(append·replace·delete)와 `remove`(기존 목록의 인덱스)가 실제 차이와 같은지로 본다(`commandLossIntent.ts`). 아이템은 자료집 목록에서 생성기가 고른다. 선언과 차이가 다르면 안에서 한 번만 다시 만들고, 그래도 빠지면 모드 이름 없이 짧은 한국어로만 알린다.
- **막히는 신호의 보기 제안**(`viewLevelHint.ts`): 쉬움에서 같은 이벤트를 말로 두 번 되돌리면 보통을, 「세부 명령 n개」를 펼치거나 카드에서 Ctrl+C·Delete 를 누르면 고급을 한 줄 제안한다(맨 아래 요약줄 자리, `data-kind="hint"`). 보기는 스스로 바꾸지 않는다. 같은 제안은 보인 뒤 14일 동안 다시 안 뜨고(`localStorage` `oprn.event-editor.level-hint`), 이미 그 보기 이상이면 말하지 않는다.

## 이벤트 UX 2차 감사 후속: 선택·검색·목록·복제 (2026-10-04)

- **선택·검색·검사 배지:** 선택은 인코딩된 경로 Set 과 표시면 경로→행 사전 차이만 갱신한다(부모 복사 시 자식 중복 제외, 선택 알림 시 검색 재실행 금지). 검색은 명령 판본/검색어 변경 시에만 일치 집합을 계산하고 보이는 List/Story 만 갱신한다. 검사 배지는 결과마다 `commandPath → 문제 배열` 맵을 1회 생성한다.
- **목록 증분 마운트·제자리 이동:** 첫 List 생성은 프레임당 최대 80항목/약 8ms 로 나누며 완성 전 `.cmd-list[aria-busy="true"]` 를 단다(`finishCommandListMount` 로 검사/포커스 복원 전 완결). 배열 이동(`eventCommandMove.pageId`)은 영향 자리만 제자리 교체한다.
- **이벤트 쓰기·페이지 히스토리·Tab 트랩:** `store.updateEvent` / `replaceEventCommands` / `reorderEventCommands` 는 대상 이벤트·명령 트리만 깊게 격리해 다른 맵/타일/이벤트 정체성을 보존한다. store 소유 페이지는 `immutableSnapshots:true` 로 구조 비교 no-op 을 판정한다. Tab 트랩은 첫/마지막 포커스 후보를 캐시하되 DOM/속성 변경 시 observer 기록을 즉시 비워 무효화한다(`test/ux2EventFocusBoundaries.test.ts`).

## 이벤트 보기의 지연 생성 (2026-10-04)

`content.ts`는 현재 목록·스토리·플로우 보기만 처음에 만든다. 목록은 `ensureCommandList`에서 한 번 생성하며,
스토리와 플로우는 같은 보기에 머무는 재적용에서 중복 생성하지 않는다. 다른 보기로 나가면 스토리/플로우 본문을
비우고 다음 진입 때 최신 미리보기 위치로 다시 만든다. 기존 목록이 이미 생성됐으면 보기 전환에서 재사용한다.
검색은 전체 명령을 대상으로 유지한다. 2차 감사 후속에서는 플로우의 검색 결과 수도 모델에서 계산해 숨은 목록을 생성하지 않는다.

선택 권위는 `commandInspector.selectedCommandPath`다. AI 삽입 대상도 이 값을 읽도록 `aiAssist`의 선택 콜백을
연결했다. 숨은 목록의 `.selected` DOM 유무로 스토리/플로우의 선택을 잃어서는 안 된다.
명령 본문 변경은 기존 modal 재렌더·command history 계약을 따르며 실제 LLM 호출이나 명령 저장은 바꾸지 않았다.
네이티브 화면의 긴 목록, 보기 전환, 검색·선택 및 스토리부터 연 경우의 지연 생성 근거는
`verify-shots/editor-ux-improvements-20261004/README.md`와 `scripts/qa/editor-ux-forms-audit.mjs`를 본다.

## 명령 드래그 소유권과 레거시 페이지 붙여넣기 (2026-10-02)

- `commandListDragDrop.ts`는 같은 렌더의 `CommandListActions`가 시작한 전용 MIME 드래그만 받는다. 일반 `text/plain`의 `[0]`, 다른 이벤트 편집면의 드래그, 페이지 전환 전 드래그, 원본과 다른 경로 payload는 명령 이동이 아니다. 분기 경로의 음수 sentinel은 유지한다.
- 목록 host를 재사용하면 `ensureListDropHandlers`의 WeakMap을 최신 actions로 갱신한다. 첫 바인딩의 콜백을 영구 캡처하면 페이지를 바꾼 뒤 빈 목록 영역에 드롭할 때 이전 페이지를 수정한다. 비어 있는 목록도 바인딩을 갱신한다.
- 페이지가 없는 옛 이벤트에 `pasteEventPage`를 호출하면 기존 루트 명령·트리거·조건을 기본 페이지로 승격하고 복사본을 그 앞(낮은 우선순위)에 넣는다. 복사본 하나만 만들면 런타임이 원래 루트 명령을 더 이상 실행하지 않는다.
- 회귀 소스: `test/eventEditorCommandBoard.test.ts`, `test/eventPages.test.ts`. 이번 세션은 테스트 실행 명시가 없어 스위트를 실행하지 않았다. 격리 브라우저 컴포넌트 관측 범위는 `verify-shots/event-drag-audit/README.md` 참조.

## 감사 후속: 조건 순서와 생활 경로 보존 (2026-09-20)

`pageConditions.ts`의 스위치 슬롯 편집은 기존 조건의 위치에서 교체한다. 첫 조건을 삭제 후 append하면 두 스위치 행이 서로 바뀌어 다음 편집 대상을 오인한다.
`pageNpcLiving.ts`는 첫 목적지의 좌표/방향만 바꾸고 기존 switchId 및 뒤 목적지를 보존한다. 이 폼이 전체 생활 경로를 다시 정의하는 것은 아니다.
실제 컴포넌트의 브라우저 관측값과 범위는 `docs/reviews/2026-09-20-data-integrity-fixes.md`에 있다.

## AI 이벤트 작업함 — 여러 칸을 동시에 (2026-09-28)

빈 칸 우클릭의 첫 항목은 「AI로 여기에 이벤트...」(단축키 A)다. 편집기를 열지 않고 칸 옆에 한 줄 입력창을 띄우며,
Enter 로 맡기면 곧바로 닫혀 다음 칸을 누를 수 있다. 맡긴 일은 캔버스 오른쪽 아래 「AI 작업함」에 쌓이고 칸 위에 번호 핀이 선다.

- 코드: `src/ai/eventDraftAuthoring.ts`(문장 → 이벤트 한 개 전체: 이름·모습·트리거·페이지·조건),
  `src/editor/eventAiQueue/eventAiQueue.ts`(큐·동시 실행·배치), `eventAiQueueView.ts`(핀·입력창·작업함), `styles/map/event-ai-queue.css`.
- 채팅 조수 세션을 빌리지 않는다. 그 세션은 한 턴·초안 하나라 여러 개를 동시에 돌릴 수 없었다. 작업마다 자기 호출을 갖고,
  동시 실행 수만 전역 상한(기본 4, 최대 8)으로 제한한다.
- 명령 사전과 검증은 페이지 작성기와 공유한다: `eventCommandCatalogSections` · `validateAssistCommandValue`(eventCommandAssist.ts).
  이벤트 겉모양(모습 id·트리거·우선순위·조건)만 이 생성기가 따로 검증한다. 상태는 셀프 스위치만 쓰게 해 전역 스위치 번호가 겹치지 않는다.
- 결과는 이벤트 한 개 조각이다. 배치 직전에 칸이 비었는지 다시 보고, 찼으면 「막힘」으로 돌린다. 배치 한 번 = 맵 스냅샷 한 칸(되돌리기 한 번에 그 이벤트만).
- 이벤트가 **있는** 칸은 기존대로 「이 이벤트를 AI 로 고치기...」 → 편집기 명령 도크다.
- 이벤트 추가(`scope:"map"` + `eventId`, 칸 목록 없음)는 EditScene 이 번들 캐릭셋을 뒤늦게 싣는다 — 없으면 처음 쓰는 상자·주민 그림이 빈 칸 표식으로 보였다.
- 브라우저 증거: → `verify-shots/event-ai-queue/` (8칸, 최대 동시 호출 4, 7개 배치·1개 막힘, 되돌리기 1회 = 이벤트 1개).

## 이벤트 레이어에 겹쳐 넣지 않는다 (2026-10-25, 드래그 2026-10-26)

우클릭 「붙여넣기」와 이벤트 레이어 Ctrl+V(`pasteEventAt`)는 붙이는 이벤트의 **몸 사각**이
이미 있는 이벤트의 몸과 겹치면 넣지 않고 「이미 다른 이벤트가 있는 칸입니다.」를 알린다.
몸 사각이 맵 밖으로 나가도 넣지 않고 「이벤트 몸이 맵 밖으로 나갑니다.」를 알린다.
앵커만 맵 안인 넓은·키 큰 이벤트도 포함한다. 판정은 끌어 옮기기와 같은 `eventBodyFitsMap` 이다.
되돌리기 스냅샷도 남기지 않는다.

끌어 옮기기(`planEventDragMove`)는 잡은 칸이 커서 아래에 남도록 앵커를 포인터가 움직인
칸 수만큼만 옮긴다. 1칸 이벤트는 커서가 곧 앵커라 드롭 칸이 새 위치다. 2칸 이상에서
머리·옆 칸을 잡고 끌어도 그 칸이 커서 아래에 남는다. 놓은 뒤 몸 사각이 다른 이벤트와
겹치면 붙여넣기와 같은 「이미 다른 이벤트가 있는 칸입니다.」를 알리고, 맵 밖으로 나가면
「이벤트 몸이 맵 밖으로 나갑니다.」를 알린다. 거절은 되돌리기 스냅샷을 남기지 않는다.
앵커만 보던 붙이기·옮기기는 2칸 이상 이벤트의 머리·옆 칸 위에 몸을 숨겼다. 클릭은 배열에서
먼저 깔린 이벤트를 집으므로 나중에 놓은 쪽은 없는 것처럼 보인다.

「이벤트 생성」「장소 이동 이벤트 생성」「탈것 시작 위치」도 그 칸을 이미 덮는 이벤트가 있으면 새로 만들지 않는다.

우클릭 「잘라내기」·「삭제」는 `deleteEditorEvent` 가 남기는 맵 스냅샷 **한 칸**만 쓴다.
그 앞에 프로젝트 스냅샷을 더 쌓으면 종류가 달라 합쳐지지 않아, 이벤트가 돌아온 뒤에도
라벨 「편집」인 빈 단계가 남고 그 다음 되돌리기가 앞선 작업을 건드리지 못한다.

계약: `test/eventLayerContextMenu.test.ts`.

## 조수에서도 이벤트 명령 생성기 사용 (2026-09-20)

「AI로 명령 만들기」 버튼은 공용 조수 브리지·세션·턴 실행기로 들어간다. 오른쪽 대화창과
대화 기록에는 입력한 요청 문장이 표시된다. 호스트는 현재 이벤트·페이지·선택 명령과
페이지 명령 요약을 모델 요청의 시스템 메시지로 전달한다. 도크 요청은 대상 조회와 의도
분류를 건너뛰고 `event_command_assist`만 호출할 수 있다. 이 도구가 기존 생성/검증을 맡으며 모달 안에서 명령 diff를
검토하고 줄을 제외·수정한 뒤 기존 일괄 적용과 한 번 되돌리기를 사용한다.
대상 페이지·추가 전용 모드·취소/오래된 결과 거부 계약은 `editor-ai-tools.md`의
「이벤트 명령 AI 공용 도구」 절을 따른다.

## 적대적 리뷰 고위험 항목 보정 (2026-09-19)

- 이벤트 삭제 전 확인 문구가 저장하지 않은 초안을 알려 주고, 맵 히스토리 스냅샷이 초안까지 보존하므로 토스트 복구/Ctrl+Z가 새 이벤트와 편집 중인 이벤트를 되살린다. 새 이벤트 모달 재진입은 `draft.kind === "new"`도 계속 편집한다. 원격/교체 스냅샷이 같은 이벤트를 바꾸거나 지우면 로컬 초안을 유지하면서 `draft.conflict`를 표시하고 푸터에 충돌 상태를 알린다.
- 새 페이지는 현재 승자(선택 페이지가 없으면 마지막 페이지) 앞에 삽입되어 빈 페이지를 만드는 순간 런타임 우선순위가 바뀌지 않는다. 페이지 탭의 추가 안내와 도움말도 이 계약을 설명한다.
- 명령 피커는 맵·공통·전투 이벤트 컨텍스트에 맞춰 M2 항목을 필터링한다. Tint Screen은 `durationMs`를 정본으로 사용하고(레거시 `duration`만 작은 값을 초로 환산), 폼·요약·미리보기·런타임이 같은 변환을 공유한다. 상점 편집기/미리보기는 현재 계절의 `priceBySeason`을 계산해 표시한다.
- AI 초안은 생성 시점의 명령 목록 서명을 저장하고 적용 직전에 다시 비교한다. append 응답은 기존 명령과 같은 자기 필드 서명이면 검증 실패로 되돌려 자가 수정한다.
- 가져오기는 프로젝트 교체 확인을 거치며, 이벤트 모달·서브다이얼로그의 포커스 트랩은 문서 캡처 단계에서 포커스가 바깥으로 빠진 경우에도 첫/마지막 컨트롤로 되돌린다. 상태 텍스트에는 `role=status`/`aria-live`가 있다.
- M2 명령은 저장·AI 경계에서 카탈로그 ID, 필드 원시 타입, 선택지 값을 검증한다. 명령 목록 컨텍스트 메뉴는 현재 포커스한 menuitem을 활성화하고 방향키로 이동한다.

## 등장 조건은 조건 그룹을 기본으로 펼친다 (2026-09-19)

페이지에 `conditions`가 하나라도 있으면 이벤트 편집기 설정 레일의 첫 활성 그룹은
「언제 보이나요」(`when`)다. 조건이 없는 페이지는 기존처럼 「모습과 대화」에서 시작한다.
사용자가 다른 그룹을 선택한 뒤에는 `activeEventRailGroup` 상태를 존중한다. 조건을
작성했는데도 조건 편집면이 접힌 채 시작해 등장 조건이 안 보이던 UX 회귀를 막는 계약이다.

## 명령 중심 배치 (`command-workbench.css`, 2026-11-20)

- 워크벤치는 좌측 설정 열(240px 기본) + 넓은 중앙 명령 열 + 선택 시 우측 인스펙터 배치다. (당시 함께 있던 AI 작성 패널 도크는 2026-11-24 맨 아래 한 줄 입력 `eventEditLine.ts` 로 대체됨.)

## 배우·파티·시점·회차·요일·문자열 조건 (명작 공백 G1, 2026-09-27)

쯔꾸르·JRPG 명작 20편 대조에서 가장 많은 우회의 뿌리는 **이벤트가 배우 레벨·HP·상태를 못 읽는 것**이었다.
13개 조건을 한 해석기(`src/project/conditionActorQueries.ts` `evalActorQueryCondition`)에 모으고
세 평가기(맵 fork `session.evalCondition`, 페이지 `io/pageResolution.ts`, 트룹 `battle/battleEvents.ts`)가 같은 함수를 부른다.
`test/conditionEvaluatorParity.test.ts` 가 세 표면의 판정 일치를 kind 마다 고정한다.

| kind | 읽는 것 | 해석 불가일 때 |
|---|---|---|
| `actorStat` | 배우(또는 `leader`)의 level·hp·mp·hpPercent·mpPercent | 파티에 없으면 거짓 |
| `actorState` | 배우(`anyone`·`leader`·id)의 상태 보유 | — |
| `partyLeader` · `partySize` | 선두 배우 · 인원 | 빈 파티면 선두 거짓 |
| `facing` | 주인공(`session.playerFacing`) 또는 이 이벤트의 실시간 방향 | 이동 기록과 현재 위치에 방향이 없으면 이벤트 방향 조건은 거짓 |
| `relativeFacing` | 주인공이 이벤트를 봄 / 이벤트 등 뒤 / 이벤트가 주인공 등 뒤 | 같은 칸과 옆줄은 거짓 |
| `hiding` · `pursuitActive` | 숨는 중 · 추격 중(`session.horror`) | — |
| `eventSeesPlayer` | 이벤트 `eventId` 가 지금 주인공을 보는가. `range`(기본 5칸, 체비셰프) · 같은 방(`GameMap.locations`; 방 밖 문틀 칸은 맞닿은 방 모두에 속함, 맵에 방이 없으면 방 판정 생략) · **벽 시선 광선**(`src/project/sightBlockers.ts` — 하층 벽면·천장·빈 칸, 방 사이 못 걷는 칸; 가구는 안 막음) · 바라보는 90° 부채꼴(바로 옆 칸은 방향 무관). `sameRoom:false` = 방·벽 무관 가까움(옆방 기척). `hearRange` = 소리로 알아차리는 거리(벽 칸마다 +3) — 시끄러운 행동에만, `range:0` 과 함께 쓰면 「들음」만. `value:false` 면 못 볼 때. 실시간 위치는 `state.eventPositions`. 순수 함수 `src/project/conditionEventSight.ts`, 판정기는 `commandCatalog.locationEvalContext` 가 `cachedSightBlocker` 로 넘긴다. 수납 패턴 `src/project/containerSearchPattern.ts` | — **선택 칸(2026-11-07, 생략=위와 같음):** `watchers{characterId?,name?,locationId?}` — `eventId` 가 비었을 때 이 맵에서 맞는 이벤트 누구든(못 봄은 아무도 못 볼 때), `doorsBlock:true` — 문 이벤트(transfer·callMapEvent 를 가진 이벤트) 칸도 막음, `darkness{night?,dark?,darkAmbient?}` — 밤 시간대·조명 어둠(ambient≥0.6)에서 시야 거리, 듣기는 안 줄임. 판정 `src/project/sightWatchers.ts`·`conditionEventSight.effectiveSightRange`. lint `eventSeesPlayer.watchers-empty`·`eventSeesPlayer.watcher-missing`(warning). |
| `clearCount` · `endingSeen` · `newGamePlus` | **기기** 회차 기록(`session.clearHistory`, 부팅 때 clearRecord 에서 채움) | 기록 없으면 0회 |
| `weekday` | 게임 달력 요일(0=일…6=토, `system.timeSystem.startWeekday` 기본 월) | 시계 꺼짐이면 거짓 |
| `stringVariable` | 문자열 변수 ==·!=·포함·비어 있음 | 없는 변수는 빈 문자열 |

- **Data Query**(m2-217)에 같은 조회 14종을 더했다 — `actorLevel/actorHp/actorMp/actorMaxHp/actorHpPercent/actorHasState/partyLeaderIndex/partySize/playerFacing/playtimeSeconds/steps/clearCount/weekday/stringLength`. 식(m2-216)은 `leaderLevel·leaderHp·leaderMp·leaderHpPercent·partySize·playtime·steps·clearCount` 를 식별자로 읽는다.
- **문자 입력**: `enterHeroName.stringVariableId` 를 주면 배우 이름 대신 문자열 변수에 저장한다(`prompt` 가 창 제목). 대사에서 `\T[id]` 로 찍는다(`\S[n]` 은 이미 속도 제어라 `T`).
- 세션 새 칸 `playerFacing`·`stringVariables`·`stepCount` 는 세이브에 들어가고, `clearHistory` 는 **세이브에 넣지 않는다**(회차는 슬롯이 아니라 기기에 속한다).
- 편집기: 조건 종류 선택기·고급 조건 목록 모두 `actorQueryConditionForm.ts` 하나가 그린다. 없는 배우·상태·엔딩 참조는 초안 검증이 `condition.<kind>.reference` 경고로 잡는다. 요일 칸은 조건 분기 창이 폼을 다시 그리지 않아도 앞서 켠·끈 요일을 누적해 저장하고, 아래 문장도 그 배열을 따른다.
- **추격 훅(#28)**: 추격자 `movement.pursuit.lostSwitchId` 는 수색 끝에 포기하는 순간 켜고 다시 발견하면 끈다. `followSwitchId` 는 문을 따라 다른 맵으로 넘어오기 시작하면 켠다(`horrorRuntime.ts` / `pursuitDoors.ts`). 페이지 조건으로 「따돌렸다」·「문이 열린다」 연출을 건다. 페이지 추격 패널과 `configure_object_behavior` 의 `pursuit` 에 노출, `test/mgPursuitHooks.test.ts`.
- **파티 스킬 조건(`partyKnowsSkill{skillId,present?}`, 2026-10-15)**: 「이 스킬을 아는 구성원이 파티에 있다」 — 바위깨기·물 건너기 같은 필드 스킬 게이트의 페이지 조건·분기 조건. `partySkills.ts` 가 배우(습득표·직업·성장 트리·장비)와 몬스터 파티를 한꺼번에 푼다. 평가기는 둘(session·pageResolution)과 전투 이벤트라 한 군데만 고치면 어긋난다.
- **배지 수 조건(`badgeCount{op,value}`, 2026-10-16)**: 「배지를 N개 이상 받았다」 — 몬스터 캠페인 `badges[].switchId` 가 켜진 개수(정의가 없으면 `mx_badge_N` 규약 스위치)를 비교한다. 해석기는 `project/badgeProgress.ts` 하나이고 `partySkillContext` 가 캠페인 배지 목록을 실어 모든 페이지 해석 호출처에 퍼진다(전투 이벤트는 `badgeContext`). 도구: `place_badge_gate`. 자세한 규칙은 [monster-expedition.md](monster-expedition.md).
- 난이도·아이템 사용 조건(`difficulty`·`itemUsed`)은 간단 행이 없어 고급 조건 목록에 나온다(`pageConditionLayout.ts`). 검토 종은 그 행의 `event-page-advanced-condition-difficulty-<순번>`·`event-page-advanced-condition-item-used-<순번>` 으로 간다(`pageConditionField`).

## 구역(로케이션) 조건분기 (OPRN-OUT-020, 2026-09-10)

`Condition` 에 `{ kind: "insideLocation", locationId, inside }` 가 있다. 「조건 종류」 선택기의
**구역(로케이션)** 이고, fork(조건분기)와 페이지 출현 조건 양쪽에서 저작한다. 좌표를 적지 않는다 —
`GameMap.locations` 의 사각형을 가리키므로 구역을 옮기거나 넓히면 조건도 함께 따라온다.

- 선택기는 **현재 맵의 로케이션만** 담는다(`renderInsideLocationCondition` in `conditionForm.ts`).
  조건은 맵 경계를 넘지 않으므로 다른 맵 목록을 섞으면 절대 참이 되지 않는 조건이 만들어진다.
- **끊긴 참조는 목록에서 사라지지 않고 「(삭제된 로케이션 …)」 항목으로 남는다.** 조용히 다른 구역으로
  갈아치우면 사고가 데이터에 굳는다. 같은 상태를 `eventDraftValidator` 가
  `condition.insideLocation.missing`(error, field `event-condition-inside-location`)로 막고,
  `projectLint` 가 `map-location-missing-ref` 로 올린다.
- 요약 문장은 `src/editor/mapLocationLabels.ts` 한 곳이 만든다(`insideLocationSentence`) — 명령 요약·
  페이지 조건 문장·배지가 같은 낱말을 쓴다. 배지는 이름 10자 절단 + 「안/밖」.
- 미리보기(`conditionEvalPreview`)는 이 조건을 **판정 불가(undefined)** 로 둔다 — 미리보기 세션에는
  주인공 좌표가 없으므로 참/거짓을 지어내지 않는다.
- 구역을 그리는 곳은 맵 캔버스 툴바의 **로케이션** 토글이다. 계약은
  `openwiki/runtime-project-schema.md` 의 「명명 로케이션 레이어」 절이 소유한다.
- 회귀: `test/mapNamedLocations.test.ts`(조건 의미·이름 변경 후 참조 생존·페이지 조건),
  `test/conditionEvaluatorParity.test.ts`(페이지·맵 fork·전투 세 표면 일치).

## 구역 드나듦 트리거 (2026-09-10)

「시작 방식」 선택기의 **「구역에 드나들면」**(`{ kind:"locationTransition", locationId, transition }`).
OPRN-OUT-020 이 미뤄 둔 enter/leave 이고, 제품 책임자 승인 후 **기존 트리거 유니온과 기존
디스패치**를 확장했다(새 스케줄러 없음). 런타임 계약·경계 사례는
`openwiki/runtime-project-schema.md` 의 「구역 드나듦 트리거」 절이 소유한다.

- 고르면 그 아래에 구역·시점 선택기가 붙는다(`event-page-trigger-location`,
  `event-page-trigger-location-transition`). **구역은 이름으로 고른다 — 좌표 입력칸이 없다.**
  사각형은 로케이션 레이어가 소유하고 트리거는 ID 만 저장하므로 이름을 바꿔도 참조가 살아 있다.
- 표면의 집은 `src/editor/locationTriggerAuthoring.ts` 하나다. 끊긴 참조 문구는 이미 있던
  `mapLocationLabels`(`insideLocationSentence` 와 같은 규칙)를 재사용한다 — 같은 사실을 두 낱말로
  말하지 않는다. 호버 카드 라벨도 구역 이름을 담은 문장을 쓴다(「구역」만 적으면 어느 구역인지
  안 보인다).
- **끊긴 참조는 조건과 같은 통로다.** 선택기에서 사라지지 않고 「(삭제된 로케이션 …)」 항목으로
  남고(조용히 다른 구역으로 갈아치우면 사고가 데이터에 굳는다), `eventDraftValidator` 가
  `page.trigger.location-missing`(error, field `event-page-trigger-location`)으로 적용/테스트를
  막고, `projectLint` 가 `map-location-missing-ref` 로 올린다. 복구
  (`repairMapLocationReferences`)의 `detach` 는 시작 방식을 **`action` 으로 강등**한다 —
  `auto` 로 강등하면 맵 진입마다 멋대로 돌고, 명령을 지우면 저작이 사라진다.
- `triggerFromKind` 는 이제 `SimpleTriggerKind`(매개변수 없는 종류)만 받는다. 이 트리거를
  `{ kind }` 만으로 지으면 서란된 데이터가 되므로 타입으로 막았고, 생산기는
  `locationTransitionTrigger`(이전 값 보존 + 첫 구역 기본값) 하나다.
- 회귀:
  `test/locationTransitions.test.ts`(진단·복구), 브라우저 증거 `verify-shots/loc-transition/`.

## Native battle confirmation admission (2026-09-08)

`commandEditDialog.ts` validates native battle commands before its button-based
Confirm. `commandBodyDatabase.ts` rechecks the current project records, shows the
existing `battle-processing-warning` as a focusable alert, and retains the mounted
staged draft when the fixed troop is empty/missing, its effective composition is
empty, or variable mode has no existing variable selected. Rule/preset and branch
edits survive rejection and correction; changing the troop source still swaps one
picker slot rather than mounting two. An unused fixed reference is not required
in variable mode; the runtime variable value is validated when the battle starts.

The aggregate event validator also blocks Apply/Test for empty fixed composition,
using `battle.troop.empty` and the troop picker locator. Existing missing-reference
rules remain. Nonempty legacy enemyIds and hidden members are legitimate runtime
composition, not empty battles. No command draft is committed or discarded by a
failed Confirm. Tests: `eventBattleAdmission` and `battleProcessingCommandBody`.
Lead browser checks should use the real picker/Confirm controls, verify that the
same dialog remains open with its prior rule edits, then correct and save/reopen.

## Character graphic no-match recovery (OUT-007, 2026-09-08)

- Reproduced surface: Event editor > graphic picker > advanced direct ID. An
  unavailable ID formerly closed the picker and entered a dangling sprite ID
  into the event draft. `npcGraphicPicker.ts` now checks the current shared
  `projectCharsetAssets` catalog at confirmation, returning a local typed
  `no-match` instead of a graphic. The request stays editable and the live
  status names the searched bundled/uploaded sources and recovery choices.
- Manual catalog selection retries normally. Cancel writes nothing. Explicit
  `그림 없이 계속` removes only the sprite reference, preserving the separate
  authored `transparent` flag. No sprite already means no map image; setting
  transparency here would leave later manual selections invisibly hidden.
  Reopening and confirming restores visible graphics without unhiding an
  intentionally hidden page. Commands, identity and conditions remain intact.
  An empty catalog uses those same actions rather than throwing during render.
  Lookup does not catch or reclassify image, transport, generation or save errors.
- The shared AI query boundary already uses `ToolError(graphic-not-found)` with
  candidates; `place_npc` rejection is atomic and explicit manual/transparent
  retries work. No broad AI data-loss defect or new resolver abstraction is claimed.
- Regressions:; real-browser driver:
  `node scripts/qa/character-asset-recovery.mjs` (`BASE_URL`, `QA_WIDTH`, `QA_OUTPUT`).
  It uses a local-only editor draft, never remote project writes or mocked assets.

## Page preview state follows the current script (2026-09-08)

- `previewSimulation.ts` carries the active face (resource, side, flip) in each
  transient state snapshot. A face-clear command removes it. Skipped branches
  do not apply it, and choice-local state does not leak into sibling/outer steps.
- `eventScriptModernViews.ts` reads the step snapshot instead of scanning prior
  commands or keeping a page-keyed face cache. Editing a face while a later
  dialogue step is selected therefore updates immediately, including clear.
- `commandPreview.ts` uses those face options and simulated variable values for
  dialogue rendering. List-to-inspector/edit-dialog face context uses the same
  `ActiveFace` shape so right-side and flipped faces are not lost.
- Authoring views reserve the inspector track before selection. Otherwise the
  first click opens the inspector, wraps the toolbar and moves the command row
  under a view tab before the second click. Preview/flow and staged proposals
  can still expand when no inspector is open; closing an inspector in a list
  must not move the row. The browser regression checks cold and reopened cases.
- Regression:; real UI edit/clear/side/flip,
  variable interpolation, skipped branches and view/transport transitions:
  `test/e2e/event-preview-state.spec.ts`. A worktree-only pass is not deployment:
  confirm the actual served bundle and repeat edits on the production preview.

## Event editor window controls (2026-09-06)

- `eventEditor/modal.ts` retains one mounted editor while minimized, rather than
  closing or creating another draft. The top-right group uses native SVG buttons:
  `event-editor-window-minimize`, `event-editor-window-fullscreen`, and the
  existing `event-editor-modal-close`. Full-view rendering/geometry is still
  owned by `modalFullscreen.ts`; drag/resize keep their existing owners.
- The final `event-editor.balanced.css` rules override the old full-viewport
  default with an inset, bounded normal window and right-aligned 32px controls.
  Full view uses the existing 6px viewport inset and restores prior inline size
  and translation. Double-click ignores button SVG/summary targets; Alt+Enter
  and Escape retain their previous maximize/restore behavior.
- Minimize suspends refresh **before blur**, preserving native pending fields,
  dynamic DOM, selection and caret through background map/selection updates.
  It removes the modal stack entry, focus trap and body-open class and hides the
  whole backdrop. `hotkeys.ts` ignores hidden retained event modals for both
  general map shortcuts and history ownership. `event-editor-window-restore` is a named keyboard-reachable
  chip, not a modal. Restore reinstates the saved event/page selection while
  refresh is still suspended, then returns keyboard focus to the retained field.
  Same-event map reopening dispatches restore, including new unsaved drafts.
- Store subscriptions remain only to preserve draft validity while dormant:
  deletion with an empty vault closes; `projectSwitch` or project identity change
  tears down without discarding/writing the incoming project's same-ID draft.
  Ordinary undo/AI replace continues to honor the existing draft vault contract.
- Close cleanup is shared by normal close, switch, project replacement and the
  existing `oprn:event-editor-close` event. A body detach observer also disposes
  externally removed modals. All subscriptions, checkpoints, custom-select and
  fullscreen listeners, restore chip and focus ownership end there. Pending
  discard confirms are bound to their owning editor and canceled on teardown;
  stale asynchronous approvals cannot reopen an editor in a new project.
- Switching to a different event restores a dormant window before flushing and
  asking to discard; declining keeps the original draft's map and page. After
  a successful existing/new draft open, the shared modal-open boundary reapplies
  the requested map through `selectEditorMap` with `clearEventSelection: false`.
  Otherwise restoring the old window leaves the canvas/map tree on map A while
  the new modal edits map B. Two-map tests cover clean/approved opens, cancellation,
  and restoring a nondefault page. Minimize/restore does not steal
  focus from a higher modal. Save/Apply/Cancel and local command history remain
  unchanged; no app-wide window manager or persistence schema was introduced.
- Deterministic happy-dom coverage:.
  Browser surface scenario: `test/e2e/event-editor-window-controls.spec.ts`, using
  a local-only blank session and real native pointer/keyboard controls at
  1024x768, 1280x800, 1440x900. Run with
  `DEV_SERVER_PORT=<worktree-port> E2E_RETRIES=0 npx playwright test test/e2e/event-editor-window-controls.spec.ts`.
  It has no fixed sleeps or polling loop; output includes normal/minimized/
  maximized/saved screenshots. Lead owns full gates and independent visual QA.

## 이벤트 편집기 타이포그래피·문법·P0 계약 (2026-09-03~20)

- **가독성·문법 (`src/styles/event/editor-chrome.css`):** 읽는 글자(요약 본문·값·선택지·인스펙터 제목) 14px/20px `--text-1`, 꾸미는 글자(번호·종류 라벨·마커·힌트) 12px `--text-2`, 행/마커는 `flex: 0 0 auto`, 들여쓰기 28px. 아이콘은 `editorIcons.ts`(`renderEditorIcon`, 글리프 문자 금지). 끝 마커 행(`branchGroupEndLabel`)은 두지 않는다. 툴바 팝오버는 `makePopoverEscapable` 로 Escape·바깥 클릭 닫힘을 등록한다(`test/eventEditorModalClose.test.ts`).
- **이벤트 이름·페이지 이름:** `eventDisplayName()`(`@/project/eventDisplayName`) 우선순위는 `GameEvent.name` → 자동 이름(`페이지 N`) 제외 마지막 페이지 이름 → ID. 헤더 입력(`event-editor-name`)은 `GameEvent.name` 을 편집하고, 페이지 이름은 탭 더블클릭/F2/우클릭 및 설정 열 `event-page-name-input` 에서 편집한다. 입력 `change` 는 `commitAfterPointerGesture.ts` 로 포인터 제스처 뒤에 커밋해 클릭 유실을 막는다.
- **참조 조건·삽입 자리·닫힘 상태:** 새 참조 조건은 빈 값(`""`)으로 시작하며, 칩 실제 클릭(`isTrusted`) 시 피커가 열린다. 「+ 명령」·Enter·Ctrl+V·우클릭 삽입은 선택 행 바로 아래 같은 깊이(`commandInspector.defaultInsertionPath`), 선택 없으면 루트 끝이다. 모달 닫힘 시 `selectedEventPageId = null` + `oprn:event-editor-closed` 발행; 닫힌 맵 마커는 `eventPageAtGameStart` 를 그린다.
- **좁은 화면·컨테이너 쿼리 (`narrow.css`, `pages-4.part-2.css`):** 모달 그리드 열은 `minmax(0, 1fr)`, `≤1100px` 에서 인스펙터는 오른쪽 덮개. 설정 레일의 마스터-디테일 분리는 `.event-page-props` 의 `@container evt-settings-rail (min-width: 430px)` 가 결정한다(아코디언 자신에 컨테이너 선언 금지).

## NPC 일정 구조화 편집 (2026-08-24)

- `src/editor/panels/eventEditor/eventScheduleEditor.ts`는 `event.schedule`이 비어 있어도 항상 `event-schedule-editor`를 렌더한다. `event-schedule-add`로 현재 이벤트 위치를 기본 목적지로 한 행을 만들고, 각 행은 삭제할 수 있다.
- 조건 편집은 `NpcScheduleWhen`의 기존 필드만 사용한다: `timePhase`, 정확 시각 범위인 `hourRange`, `season`, `dayRange`, 날씨 `weather`(none/rain/storm/snow/fog, 전역 날씨 기준이며 날씨를 모르는 게임 시작 미리보기에서는 맞지 않는다). 목적지는 `at.mapId/x/y`, 선택 방향은 `facing`, 활동 분기는 `activity`다. 새 시작 계절/요일 같은 schema 필드를 만들지 않는다.
- `hourRange`와 `dayRange`는 각각 사용 체크박스를 가진다. 체크를 끄면 필드 자체를 제거해 다시 “항상” 조건으로 돌아가며, 단순히 화면 숫자만 비활성화한 채 stale 범위를 남기지 않는다.
- UI change handler는 HTML `min`/`max` 우회를 신뢰하지 않는다. hour는 0..47/48, day는 1..99, x/y는 선택한 target map bounds로 clamp한다. `when:{}`인 무조건 행이 뒤 행보다 앞에 있으면 `event-schedule-shadow-warning-N`을 표시해 first-match ordering shadow를 드러낸다.
- 기존 aggregate draft validator가 찾는 `event-schedule-map-N`, `event-schedule-x-N`, `event-schedule-y-N` testid를 유지하므로 존재하지 않는 map, bounds 밖 좌표, 통과 불가능 좌표의 Apply/Test 차단과 포커스 이동 계약은 그대로다.
- 표면 CSS는 `src/styles/event/shell.css`의 schedule block이 소유한다. 행 CRUD 계약은, 기존 bounds/passability 및 focus 계약은와가 소유한다.
- 프로젝트 전역 참조 검증도 모든 맵(맵 트리에 연결되지 않은 orphan host 포함)의 `event.schedule[].at`을 검사한다. blank/missing/unknown `mapId`, 정수가 아닌 좌표, 맵 bounds 밖 좌표는 `hostMapId + eventId + eventIndex + scheduleIndex`로 보고하며 load repair는 해당 행만 제거한다. 유효한 중복 행은 first-match authoring 순서이므로 deduplicate하지 않는다.
- 런타임 일정 상태는 `event.id`를 전역 key로 사용한다. 따라서 프로젝트 내 같은 이벤트 ID가 둘 이상이고 그중 하나라도 일정 행을 가지면 hard reference error다. 기존 프로젝트 호환을 위해 모두 unscheduled인 중복 이벤트 ID는 이 규칙이 차단하지 않는다.
- 맵 삭제 영향(`MapDeletionImpact.incomingScheduleRows`)은 삭제되는 맵 자신이 아니라 살아남는 attached/orphan host의 정확한 일정 행을 열거한다. cascade는 대상 맵을 가리키는 일정 행만 제거하고 이벤트 page/command와 다른 일정 행을 보존한다.

## AI 가 이벤트 페이지를 이해하지 못했다 (2026-08-30 실측 · 수정)

**신고:** "랜덤하게 대사 치는 NPC" 를 요청했더니 AI 가 대사 후보를 **페이지 여러 장**에 나눠 담았고
플레이하면 한 장만 나왔다. 근본 원인은 셋이고 전부 고쳤다.

1. **프롬프트에 페이지 의미론이 아예 없었다.** 24개 작업 수칙 어디에도 "동시에 활성인 페이지는 1장"
   이라는 말이 없었고, 8번 수칙은 오히려 "분기 대사로 **페이지를** 풍부하게 구성하세요" 라고 적혀 있어
   다중 페이지 저작을 **권장**했다. `src/ai/eventPageSemantics.ts` 의 `EVENT_PAGE_SEMANTICS_BLOCK` 이
   툴 능력 색인과 **같은 예산 밖 고정 자리**에 붙는다(소형 예산에서 잘리면 모델이 죽는 페이지를
   저작하므로 잘려서는 안 된다). 8번 수칙은 "한 페이지 안을 풍부하게" 로 고쳤다.
2. **조건 스키마가 커맨드 스키마였다.** `SIMPLE_PAGE_SCHEMA.conditions` 의 `items` 가
   `COMMAND_SCHEMA` 였다 — 옆에 `CONDITION_SCHEMA` 가 있는데도. 그래서 모델에게 노출된
   `conditions[].kind` enum 은 커맨드 kind 까지 포함한 잡탕이었다. 게다가 `CONDITION_SCHEMA` 의
   enum 은 손으로 복사한 16종이라 `run`(로그라이크 런)이 빠져 있었다 — 이제
   `commandKindRegistry.CONDITION_KINDS` 를 그대로 쓴다(SSOT, 테스트가 고정).
3. **죽은 페이지를 아무도 경고하지 않았다.** `src/project/eventPageShadow.ts` 가 판정한다:
   뒤 페이지 조건 집합이 앞 페이지 조건 집합의 **부분집합**이면 앞 페이지는 절대 발동하지 않는다
   (조건 0개 페이지는 앞 전부를 가린다). `all:[a,b]` 중첩과 키 순서에 속지 않게 정규화한다.
   판정을 **세 곳**이 공유한다 — `compileSimplePages`(place_npc/make_villager 가 같은 턴에 경고를 받는다),
   `assertEventShape`(upsert_event), `projectLint`(`event-page-shadowed` warning),
   `explainEvent`(`shadowedByPageNumber` + summary).

### 우선순위는 1페이지가 아니다 (바꾸지 않았다)

`io/pageResolution.resolveEventPage` 는 **마지막 페이지부터 거꾸로** 훑어 조건이 맞는 첫 페이지를
쓴다 = **뒤 페이지가 앞 페이지를 덮는다.** 이것이 RM2K3 규칙이고 표준 저작 관용구
("페이지 1 = 기본, 뒤에 조건 페이지를 덧붙여 덮는다")가 여기 의존한다. 1페이지 우선으로 뒤집으면
기존 프로젝트의 모든 진행 상태 페이지가 죽는다. 따라서 엔진은 그대로 두고 **모델이 이 규칙을 알도록**
고쳤다. 증상("1페이지만 나온다")은 규칙이 아니라 조건 없는 페이지를 여러 장 만든 저작의 결과다.

### 랜덤 대사는 페이지가 아니다

엔진에 랜덤 변수 연산은 없다(`VariableOperand = number | {kind:"var"}`). 랜덤은
`m2Command` `m2-211-weighted-branch`(runtime full, `m2ModernRuntime.selectWeightedIndex`)가
`fields.table` 가중치로 결과 변수를 뽑는 것이고, 그 변수를 `fork` 로 갈라 대사를 나눈다 —
**전부 한 페이지 안에서**. 이 패턴이 프롬프트 블록과 경고 힌트 양쪽에 박혀 있다.

### 새 린트가 출하 콘텐츠에서 실제로 잡은 것 (skyStair autoEvent)

`gate()`()는 규칙을 알고 주석까지 달아 뒀다 —
"막힌 쪽을 **먼저**, 열린 쪽을 나중에 — 마지막 매칭이 이기므로 순서를 뒤집으면 영구 차단이다".
그런데 200줄 아래 `autoEvent()` 는 정반대로 걸쇠 페이지(`selfSwitch A`)를 먼저, 무조건 실행
페이지를 나중에 놓았다. 마지막 매칭이 이기므로 **무조건 페이지가 영원히 이기고 걸쇠가 걸리지
않는다** — 자동 이벤트가 맵에 들어올 때마다 커맨드를 다시 실행했다. 새 `event-page-shadowed`
린트가 4건으로 지목해서 발견했고, 순서를 뒤집어 고쳤다. 출하 기본 프로젝트 30종 전수 감사
결과 이제 죽은 페이지 0건이다(수정 전 4건).

### 조건만 걸고 켜지 않으면 그것도 죽은 페이지다 (가려짐의 거울상)

라이브 검증에서 나온 잔여 결함이다. 프롬프트를 고친 뒤 모델은 "말 걸 때마다 다음 대사"를
페이지 1(무조건)/2(`selfSwitch A`)/3(`selfSwitch B`)로 **옳게** 나눴는데 `setSelfSwitch` 를
하나도 넣지 않았다 — 조건은 맞고 가려짐도 없는데 2·3 페이지가 영원히 잠겼다. 결과가 같으므로
같이 잡는다: `findUnwrittenSelfSwitchGates` 는 페이지 조건이 요구하는 `selfSwitch`(value:true) 를
알려진 커맨드 트리의 어디에서도 켜지 않으면 지목한다. 이 순회는 커맨드 union의 중첩 shape에
묶이지 않고 모든 배열·객체를 내려가므로 `choices.options[].branch`, `cancelBranch`, `fork`, `loop`,
전투·상점 등의 분기까지 포함한다. 단 `callCommonEvent`, `callMapEvent`, `battleProcessing` 은 호출한
이벤트의 self switch를 외부 커맨드가 쓸 수 있어 write set을 알 수 없으므로, false positive를 피하려고
그 이벤트의 gate 판정을 생략한다. 전역 `switch` 는 기존 `story-flag:read-without-write` 가 이미 보므로
중복하지 않는다.
린트 코드는 `event-selfswitch-gate-unwritten`, explain_event 는 `unwrittenSelfSwitchKeys`.

계약 테스트: 예산 고정은
`test/aiToolCapabilityIndex.test.ts`.

## 복잡한 NPC 는 조회 후 상태별 다중 페이지로 저작한다 (2026-09-01)

2026-08-30 수정은 죽은 페이지(조건 없는 페이지 여러 장)를 막았지만, 8번 수칙이
"한 페이지 안을 풍부하게"로만 기울어 **상태별 다중 페이지 NPC 자체를 모델이 피했다.**
실제 증상: 한 줄 인사 NPC만 놓고 `find_events`/`get_event`/`get_story_state` 를 부르지 않음.

고친 계약:

1. `EVENT_PAGE_SEMANTICS_BLOCK` 에 「복잡한 NPC 저작(단편 금지)」 절. 쓰기 전
   `find_events` → `get_event`(풍부한 예) → `get_story_state` → `get_database_records` →
   `list_npc_graphics` → `place_npc`. 상태 패턴: 재방문 selfSwitch / 퀘스트 switch /
   호감 `characterId`+`friendshipAtLeast` / 시간·계절. 한 만남 안의 분기는 여전히 그 페이지의
   `choices`(페이지를 늘리지 않음).
2. 작업 수칙 8은 두 층을 구분한다. 영역 가이드·`place_npc` description 도 같은 조회 순서를 말한다.
3. `place_npc` 에 `characterId`, 페이지별 `name`/`graphic`. 호감 조건/커맨드만 있고
   `characterId` 가 없으면 이름에서 할당한다.
4. `make_villager` `dialogue.when` 이 switch/selfSwitch/variable/item/friendship 을 받고,
   복잡한 분기는 `pages: SimplePage[]` 로 우회한다.
5. `find_events` / `get_map_region` 이벤트가 이름·페이지 수·조건 kind·characterId 를 돌려
   템플릿을 고른 뒤 `get_event` 로 읽을 수 있다.
6. `find_events`/`get_event` 는 기존 event 핀. `explain_event`/`get_story_state`/`declare_story_flag` 는
   프롬프트가 이름을 말해 능력 색인·find_tools 경로로 잡는다(핀을 늘리면 tile+event 복합 턴에서
   실내 하네스 핀이 밀린다).

죽은 페이지 금지(조건 없는 페이지 여러 장, selfSwitch 조건만 걸고 안 켜기)는 그대로다.

> **Encoding note:** Some Korean descriptive text has EUC-KR→UTF-8 mojibake from the original source commit. English terms, file paths, and code references are intact. For accurate Korean, consult the referenced source files. Partial automated restoration applied; remaining garbled CJK is irreversibly corrupted.

Event authoring, event pages, event commands, move routes, command dialogs, and cutscene/horror/puzzle tools.

## Roguelike run authoring (2026-08-24)

- The native command picker exposes **로그라이크 런 제어**. Its rich body switches among start, next-floor, end, run-flag, and room-reset fields; changing the action rerenders because each action has a different command shape.
- Fork condition forms expose **로그라이크 런** with active, floor, flag, and result modes. Page conditions expose the same control under the advanced-condition list, and page badges/summaries use `R` and run-specific text.
- Multi-field handlers keep staged values so consecutive edits do not restore an older field. protects floor condition editing, consecutive flag edits, and action-shape rerendering.
- AI-assisted room authoring uses the existing field-spawn builder first (`make_hunting_ground` or equivalent), then `configure_roguelike_room` to group those spawn ids into weighted/floor-gated slots, and finally `runControl` events for start, advance, reset, and end. Conventional regenerating loot uses self-switch/`Erase Event` pages; room generations reset those by default, while `resetEventState:false` protects persistent story events. The room tool does not invent missing field-spawn references.

## Event Authoring — 핵심 경로·도구·페이지 계약

### 이벤트 편집기 진입점·런타임 지원 등급·사냥터/농사 도구

- **진입점:** 이벤트 편집 흐름은 `src/editor/eventActions.ts`, `src/editor/eventPages.ts`, `src/editor/eventDraftActions.ts`, `src/editor/eventDeletion.ts`, `src/editor/eventCommandFactory.ts`, `src/editor/eventCommands/`, `src/editor/panels/eventEditor/` 에 나뉘어 있다. 스타일은 `src/styles/event/`(`editor-chrome.css`, `shell.css`, `command-list.css`, `pages.css`, `settings-rail.css`, `scene-cards.css`, `command-forms/`, `previews/`, `subdialogs/`)가 소유한다(`#5557`).
- **명령 런타임 지원 등급 (`COMMAND_GUARANTEES`):** `commandRuntimeSupport(command, context)` 는 `map`/`common`/`troop` 소유 컨텍스트를 명시해야 하며, 모든 명령 버튼에 `data-runtime-support`(`runtime-full`/`runtime-partial`/`editor-only`)와 `data-runtime-owner`(`interpreter`/`player`/`battle`)를 발행한다.
- **경제 명령 폼 (`commandBodyDatabase.ts`):** `craftRecipeBody` / `applyItemUpgradeBody` 에서 `resultVariableId` 를 비우면 빈 문자열 대신 속성을 생략한다.
- **사냥터·농사 AI 도구 (`src/editor/tools/mapTools.ts`):** `set_encounter_table` / `make_hunting_ground` 는 `factionId`·`footprint`·`passRows`·`persistKill`·`onKillSwitchId`(실존 스위치 검증)를 모두 보존한다. `create_farm_plot` 은 `GameMap.farmableArea` 만 선언하며 타일을 칠하지 않는다; `define_crop` 에서 `seasons` 생략 시 사계절로 정규화한다. 스키마 변경 시 도구 카탈로그를 재생성한다.

### 분기 정본·페이지 관리·보기 전환·미리보기 계약

- **분기 열거 정본 (`src/editor/eventCommandBranches.ts`):** `eventCommandBranches(command)` 가 모든 뷰(`commandList.ts`, `storyboardView.ts`, `previewSimulation.ts`)·순회(`commandTraversal.ts`)·검증(`eventDraftValidator.ts`)의 단일 출처다. 라벨은 「언제 실행되나」(`~때`) 규약을 따르며, 빈 분기 문구는 읽기 전용 `branchEmptyLabel`(「비어 있음」)과 클릭 삽입용 `branchEmptyActionLabel`(「비어 있음 — 여기에 명령 추가」)로 분리한다.
- **페이지 관리·우선순위·드래그 (`pageProps.ts`, `pageTabContextMenu.ts`, `pageTabDragDrop.ts`):**
  - 런타임 `resolveEventPage` 는 조건을 만족하는 **마지막 페이지**를 선택한다. 따라서 복제·붙여넣기는 기준 페이지 **바로 앞(낮은 우선순위)**에 삽입해 기존 해석 결과를 보존한다(기지 ID 부재 시 index 0).
  - 탭 바는 `role="tab"`(`aria-selected`, roving `tabindex`, `ArrowLeft/Right/Home/End`, `Ctrl/Cmd+화살표` 순서 변경)과 드래그 순서 변경(`moveEventPageTo` 1회 `store.update`, 모듈 변수 `draggingPageId` 사용)을 지원한다.
  - 복사는 읽기 전용이며 클립보드 갱신은 `subscribeCopiedEventPage`(`eventPageClipboard.ts`) 단일 경로로 버튼·우클릭 메뉴를 동기화한다. 페이지 삭제·이벤트 삭제·「그 외 분기」 삭제는 네이티브 `window.confirm` 대신 앱 `showConfirm` 을 쓴다.
- **보기 방식·인스펙터·창 제어:**
  - 보기 레벨(쉬움·보통·고급)은 상단 「보기 셋·장면 카드 (2026-11-24)」가, AI 명령 작성은 맨 아래 한 줄 입력(`eventEditLine.ts`)이 최신 정본이다(구 Option A 셸·인플로우 AI 명령 도크는 대체됨).
  - 고급 보기 명령 목록은 한 번 클릭 = 선택 + 우측 인스펙터, 더블클릭/Enter/우클릭 편집 = 편집 모달이다. 명령 줄 번호(`.cmd-step`)는 컨테이너별 1부터 시작하며 장식(`aria-hidden="true"`)이다.
  - 페이지 미리보기(`renderEventPagePreview`)와 플로우(`renderEventPageFlow`)는 보기 세그먼트(`event-view-toggle-list|storyboard|preview|flow`)에서 배타 전환되며 `stepByPage` 와 `SimulatedStep.path` 로 현재 단계를 공유한다.
  - Page Preview UX (2026-09-06): 구 `58vh` 높이 상한은 제거됐고, `event-script-live-prev|next|play|restart` 는 경계에서 네이티브 비활성화·포커스 폴백·1200ms 자동 재생을 제공한다. 프리뷰 이름표 배경은 `--runtime-dialogue-glass-surface-strong` 이미지 레이어를 쓴다(`test/eventPreviewPaintCssom.test.ts`).
  - 전체 보기(`Alt+Enter`, 타이틀바 더블클릭)에서 Escape는 모달을 닫기 전에 먼저 창 크기를 복원한다. 중첩 다이얼로그는 배경 스크림을 유지한다.
- **셀프 스위치·호감도 조건·검증 앵커:**
  - `selfSwitch` 첫 행은 간단 행(A/B/C/D 세그먼트 + ON/OFF)으로 표시한다.
  - `friendshipAtLeast` 는 이벤트에 `characterId` 가 없고 NPC 키도 비어 있으면 런타임에서 항상 거짓이므로, 숨기지 않고 힌트(`event-condition-friendship-requires-character-id`)와 `condition.friendship.no-character-id` 경고를 표시한다.
  - 검증 이슈 이동 시 닫힌 좌측 레일 그룹은 `openEventRailGroupFor(target)`(`pageProps.ts`)로 먼저 연 뒤 포커스한다.

## Condition / Loop / Variable command trust fixes (2026-08-07)
- `conditionForm.ts`: 빈 스위치/변수/배우/아이템 인라인 에러, all/any 빈 그룹 경고, 종류 전환 시 값 캐시 복원(되돌리기 유실 방지), 변수 비교값 정수 절삭 일관화.
- `commandBodyVariable.ts`: 소스 전환 값 캐시 보존, 숫자 입력 소수 절삭 방지(정수 표시), 0 나누기/오버플로 경고 배지, 대상·소스 변수 빈 ID 에러. 렌더 중 상태변경 제거.
- `commandBodyLoop.ts`: 빈 본문/무한루프(탈출 없음) 경고, breakLoop 탈출 배지, 작업 중 staged 동기화, 삭제 후 포커스 복원.
- `session.ts` / `previewSimulation.ts`: 변수 나눗셈을 `Math.trunc` + `+/-9,999,999` 클램프, 0 나누기는 유지+경고(로그), `clampVariableValue`/`VARIABLE_MIN|MAX` 노출.
- `stack.ts`: `breakLoop`가 루프 밖에서 스택을 증발시키지 않도록 가드 — 루프 없으면 경고만, `hasLoopFrame` 추가. 최대 반복 100,000 가드는 유지.
- `eventDraftValidator.ts`: `loop.break-outside-loop` / `loop.empty-body` / `loop.no-break` / `variable.divide-by-zero` / `condition.all|any.empty` 경고/에러, 기존 레퍼런스 검증과 함께 커밋 게이트에서 노출.
- `conditionEvalPreview.ts`: 프리뷰 평가를 `startSession` 고정에서 `previewSimulation` 시뮬 상태 기준으로 승격(작가-플레이어 괴리 완화).
- 스타일: `event-editor.part-3/08-inline-validation-badges.css` 인라인 에러/경고 배지.

## Event draft trust loop (2026-07-30)

- 이벤트 편집은 프로젝트 내 작업 초안(`draft`)과 로컬 보관함(vault)으로 편집 중 소실을 막고, 명시적 「적용」/「저장하고 닫기」 시점에만 정본 확정 + 1회 Undo 스냅샷을 남긴다. 취소/폐기는 `draft.original` 로 복원하며 새 미확정 이벤트는 `projectWithoutEventDrafts` 가 저장본에서 제외한다. 프로젝트 전환 시 `store.replaceProject` 로 보관함을 격리한다.

## 회상 오프닝 저작 — beat 컴파일러다 (2026-09-03)

- `script_cutscene_preset` `memory_opening` 은 `src/editor/recollectionBeats.ts` 의 `recollectionBeats()` 가 만든다: 페이드 아웃 → 회상 BGM(`cc0-bgm-rtp-emo-001`) → 틴트(`#c4a070`) → `showPicture`(`pic_memory`) → 대사 → 그림 지우기 → 틴트/페이드 복원 → BGM 정지. 새 `Command.kind` 는 없다 — 기존 showPicture/playAudio/fade/tint 조합이므로 인터프리터를 손대지 않는다.
- `pictureResourceId`·`bgmResourceId` 인자로 스틸/BGM 을 바꿀 수 있고, 비우면 기본값(구름 스틸 + CC0 BGM)이 들어간다.
- 빈 이벤트의 「회상 오프닝」 CTA(`memoryOpeningTemplate.ts`)는 별도 「컷신」 페이지를 만들지 않고 보고 있던 빈 페이지에 그 프리셋을 심는다.
- 

- 맵 기반 회상 예제 **「철수의 기억」** (2026-09-05): LegacyDb `rpg-zzu-cheolsu-memory-20260905-df12`. 현재 강변의 상자 조사 → 별도 여름 맵 자동 컷신 → 현재 귀환과 후일담. `memory_seen`/`memory_closed`로 완료 상태를 분리하고, 맵 전이는 각 이벤트의 마지막 명령으로 둔다. 재현 저작: `npx tsx ` (이 ID만 저장 후 재로드 대조). 출하 플레이어 검증: `node scripts/qa-cheolsu-memory.mjs`; 결과 `verify-shots/runtime-qa/cheolsu-keyboard-fixed/SUMMARY.md`. 후속 검토에서 NPC 방향 전환의 30초 정지를 발견했다. 해당 구간의 이벤트 이동 허용/복원 명령을 원격 프로젝트에 추가했고, 검증은 일반 키보드 입력과 침묵 시간 상한을 사용한다(`docs/reviews/2026-09-05-event-runtime-audit.md`). 대사창은 장면 중간에도 닫히므로 창 부재만으로 컷신 종료를 단정하지 않고, 대사 내용·진행 스위치·입력 복구를 함께 확인한다.

## Guided story arc facade

`author_story_arc` is the deterministic high-level path for bounded tutorial objectives, executable choice branches, and an optional twist reveal. It compiles only to existing event text/choices/fork/setSwitch/setVariable commands plus quest graphs and story-flag metadata, reports the created identifiers, and rejects empty objectives or branch bodies. It is a structural authoring aid, not an automatic prose-quality or story-quality judge.

## 지도·화면 효과 탭 초보자 UX (2026-08-27)
- **전수 감사:** 명령 피커 3탭 45항목을 playwright로 전부 열어 스크린샷(`.omo/evidence/event-map-items/before|after/`)과 항목별 감사(이력 메모)로 남겼다. 고유 다이얼로그 44개가 A형(설명카드+요약+미리보기)과 B형 레거시(기타 명령 껍데기)로 갈라진다.
- **B형 껍데기 통일 완료 (2026-09-15).** 당시 적은 9건 목록(m2-026/030/066/078/201/202/205/207/212)은 **틀렸다** — 실제 렌더를 떠서 세어 보니 7건이다. m2-202(화면 연출)는 이미 설명카드를 달고 있었고, m2-205(길찾기 이동)는 이미 전용 폼(설명카드+미리보기, 컨트롤 30개)이었다. 눈으로 목록을 만들지 말고 `captureM2Surface` 로 떠서 셀 것.
- 남은 7건(m2-026/030/066/078/201/207/212)에 설명카드를 붙였다(`commandBodyM2.ts`의 `M2_INTENT_BY_TITLE`). 키는 카탈로그의 **영어 `title`** — 전문 렌더러들이 쓰는 분기 축과 같다(id 는 별칭이 갈린다). 카드 본문 둘째 문장은 **부정문**이다: 한국어 머리글이 이미 "무엇을 하는지"는 말하므로, 카드의 값은 "무엇을 하지 **않는지**"(헷갈리는 짝 배제)에 있다. 첫 문장만 쓸 거면 붙이지 마라.
- 판정 축은 `m2-command-intent-card` 클래스 하나로 모았다. 전에는 화면 연출·이벤트 지우기가 제각각의 마커를 쓰고 있었다. 계약 테스트.
- **남은 결함 (2026-11-29 해소):** m2 다이얼로그의 `event-command-edit-summary` 가 명령 이름 대신 종류 딱지 "기타 명령"을 보여 주던 결함은 `overrides.css` 및 `editor-chrome.css` 의 명령 편집 모달 정돈(모달 안 중복 `.cream-command-form-head`·의도 카드 중복 소제목·자리채움 안내·중복 선택명 상자 숨김, 리소스/레코드 피커 1열 축 통일, 우측 메인 프리뷰 활성 시 좌측 내장 2열 폼 전폭 전개, 단일 열 단순 명령 580px 폭 조율, 피커 2열 그리드화)으로 해소됐다. 사이드 인스펙터(`.event-inspector-body`)는 모달 헤더가 없으므로 기존 제목 노드를 유지한다.
- **적용된 픽스:** (1) `isM2CatalogEntrySelectableInMap`이 m2-055(Show Animation 중복 등재)를 맵 피커에서 제외 — 카탈로그 엔트리는 저장 프로젝트 호환을 위해 유지. (2) 조명 설정(setLighting) 입력을 0~1 → 밝기(%)/100 스케일로 통일하고 암전/AMB/주변광 3중 용어를 "밝기"로 정리(`commandBodyPage3Native.ts`, `commandPreview.ts` lightingStage/caption). (3) 카메라 프리뷰의 내부 토큰(panTo 등)은 `CAMERA_MODE_LABELS`로 한국어화. (4) 타일 변경(changeTile)에 실맵 캔버스 미리보기 추가(`change-tile-map-canvas`, drawTransferMapPreview 재사용). (5) 프리셋 칩 세로 쪼개짐 방지 CSS(`05-force-modern-actor-page3.css`: nowrap+min-width fit-content). (6) parallax 병기 문구 정리.
- **계약 테스트:**. e2e 증거: `_event-map-items-after.spec.ts`.

## 은퇴한 명령(deprecated) 레지스트리 (2026-08-28)

- 정본은 `src/project/eventCommands/m2CatalogData.ts` 의 **`DEPRECATED_M2_COMMAND_IDS`** 다: `카탈로그 id → { supersededBy, reason }`. 엔트리는 `entry.deprecated` 로 굽혀 나오고, `isM2CatalogEntrySelectableInMap` · `isM2CatalogEntrySelectableInBattleEvent` · `commandPicker` 의 `COMMAND_PAGES` 세 곳이 모든 피커(탭 그리드 + 전교 검색)에서 그 행을 배제한다. 카탈로그 엔트리와 런타임 실행 경로는 남는다 — **저장된 프로젝트는 계속 열리고 돌아간다**. 새로 저작하는 경로만 사라진다.
- 현재 등록: `m2-055-show-animation` → `m2-054-show-animation` (중복 등재, 종전 `entry.index === 55` 하드코딩을 대체), `m2-209-advanced-dialogue` → `m2-001-show-text` (「고급 대화」를 「문장 표시」로 통합).
- **라벨 문자열로 걸지 말 것.** 종전 `commandPicker` 는 `entry.pickerLabel !== "고급 대화"` 로 걸렀는데, `pickerLabelFor` 가 말줄임을 붙여 실제 라벨은 `"고급 대화..."` 이다 — 필터가 한 번도 맞지 않아 "통합했다"고 적어둔 명령이 탭 1 「말하기」에 그대로 살아있었다(실측 2026-08-28).
- 레지스트리 무결성은 카탈로그 모듈을 로드하는 자리에서 즉시 터리는 방식으로 강제한다(없는 id · 없는 `supersededBy` · `supersededBy` 가 다시 은퇴 행). 계약 테스트는, e2e 는 `test/e2e/oprn-modern-event-commands.spec.ts` 의 `DEPRECATED_COMMAND_TEST_IDS` 전 탭 부재 단언이다(라벨이 아니라 버튼 testid 로 건다 — 라벨로 걸면 말줄임 드리파트에 단언이 공허하게 통과한다).
- 고급 대화가 남긴 것: 감정·자동 넘김은 문장 표시 폼의 고급 옵션(`event-command-text-advanced`)이고 얼굴은 「얼굴 바꾸기」 명령이다. 저장된 m2-209 행은 로드 시 `rewriteLegacyAdvancedDialogueInProject` (`src/project/io/rewriteLegacyDialogue.ts`) 가 맵 이벤트·페이지·공통 이벤트·전투 이벤트의 최상위 명령 배열과 `commandBranches` 가 열거하는 모든 중첩 분기 배열을 네이티브 `text` 로 1회 정규화하고, 그전에 남은 행은 `m2ModernRuntime` · `commandPreview` 가 그대로 받아 연산한다. 는 중첩 위치를 `commandBranches` 에서 파생하므로 새 분기 종류가 추가되면 정규화 누락을 분기 이름과 함께 실패시킨다.

## Companion roster in the command picker (2026-08-27)

- The 명령 피커 탭 2 (`동료 · 전투`) opens with a `companion-roster` section rendered by `src/editor/panels/eventEditor/companionRoster.ts`. It lists every `project.database.actors` record with a portrait crop (standalone `faceset` face file first, `charset` idle-front fallback; charset frames are the only single-cell crops left) and inserting through the standard addFollower edit dialog. Cards carry `companion-card-<actorId>` / thumb testids `companion-thumb-<actorId>`.
- `buildFollowerPresets()` exposes ALL database actors as follower preset chips (the legacy first-two-only truncation is gone). The first actor's chip keeps the contract id `preset:companion-hero`; its label embeds the actor name (`동료 주인공 (이름)`). Chip buttons use testid prefix `follower-preset-chip-*`, and actor chips render `follower-preset-thumb-*` portraits via the shared renderer.
- Do not reimplement local actor pickers in companion surfaces — reuse `companionPortraitElement` / existing `actorSheetIcon`. Coverage: and the exhaustive click-through spec `test/e2e/event-companion-command-sweep.spec.ts` (sweeps every tab-2 entry, then asserts DB roster + preset chips with evidence under `.omo/evidence/companion-sweep/`).

## Presentation and system M2 command bodies

- Rich Page-3 presentation and system command bodies live in `src/editor/panels/eventEditor/commandBodyM2Page3.ts`. They render dedicated two-column intent layouts (`page3-command-body actor-m2-command-body`) for screen tint, flash, shake, weather overlays, parallax background, tile swap, picture controls, vehicles, and coordinate queries.
- Visual preview panels mount on the right column via `previewPanel(testId)`. Commands publish specific preview testids such as `tint-screen-preview`, `flash-screen-preview`, `set-weather-effects-preview`, `change-parallax-back-preview`, `show-picture-m2-preview`, and `move-to-variable-location-preview`.
- Screen and weather forms expose interactive color chips and swatch/overlay preview elements (`.actor-m2-chip-grid`, `.actor-m2-preview-actor`, `.actor-m2-preview-copy`). When authors adjust color values, weather intensity, or resource targets, previews update their line and note descriptors immediately.
- TDD behavior contracts live in (with interpreter execution coverage in). Each contract test exercises DOM inputs, verifies staged command replacement via `replaceFields`, and confirms that `executeM2RuntimeCommand` mutates session state as expected.

## 좌측 설정 레일 그룹 소속 (2026-08-27)

- 레일 그룹은 `pageProps.ts` 의 `wrapPageSettingsAsAccordion` 이 렌더된 DOM 을 재부모화해서 만든다.
  각 그룹은 **명시 셀렉터로 claim** 하며, claim 대상은 `source` 의 **직속 자식**으로 승격돼야 한다.
  실측 사고: memory("기억과 정리") 그룹이 겨눈 `event-classic-overlap` 이 `event-page-behavior-sections`
  안에 있었고 그 부모를 when 그룹이 먼저 claim 해서 memory claim 이 0개가 됐다. 그리고 미claim 자식이
  `rail.lastElementChild` 로 흘러들어가 그 그룹은 읽기 전용 칩 3개만 담은 쓰레받이가 됐다(편집 컨트롤 0개).
  그룹 순서만 바꿔도 쓰레받이 위치가 이동하는 위치 의존 버그였다.
- 지금은 미claim 자식이 남으면 조용히 섞지 않고 `evt-rail-group-other`("기타") 로 드러낸다. 새 컨트롤을
  추가하면 그룹 셀렉터에도 등록하라 — 등록을 잊으면 "기타" 그룹이 나타나
  가 실패한다.
- memory 그룹의 실제 내용은 겹침(통행 차단)이므로 제목은 "겹침과 통행" 이다. `page.overlapForbidden` 은
  **실행 억제가 아니라 같은 칸 통행 차단**이다(런타임 소비는 통행 판정 4곳). 라벨을 "중복 실행 방지" 로
  되돌리지 말 것.
- 기본값 규칙은 한 곳으로 통일한다: `overlapForbidden !== false` (헤더 요약·칩·체크박스 전부 동일).
- 접힌 그룹의 요약은 사용자가 패널을 펼치기 전에 읽는 유일한 정보다. 원시 enum 을 그대로 쓰지 말라 —
  움직임 그룹은 `movementSummaryText` 로 "정지" / "무작위 · x2 빠름" 을 보여준다.

## 설정 레일 한 열 정돈 (2026-09-27, 적대적 시각 QA 후속)

실측(1280·1440·1920): 설정 열이 205px 로 고정돼 「레일 + 넓은 시트」 두 면 배치
(`pages-4.part-2.css` 의 `@container evt-settings-rail (min-width: 430px)`)가 **한 번도 켜지지 않았다**.
명령 중심 배치(`command-workbench.css`)가 설정 트랙을 240px 로 줄인 뒤부터다. 모든 그룹이 세로 폴백이었고,
그 폴백에서 그룹 본문 → 필드셋 테두리 → 안쪽 상자가 겹쳐 컨트롤 폭이 155px 남았다.

- **세로 한 열이 정식 배치다.** 정돈 규칙은 event 레이어 마지막 시트 `src/styles/event/settings-rail.css` 가 소유한다:
  본문 테두리 상자 제거 → 섹션 제목(legend, float 로 흐름에 넣어 윗테두리에 겹치지 않게) + 구분선 한 겹,
  라벨은 컨트롤 **위** 한 줄, 컨트롤 32px 한 높이, 사용자 지정 select 값은 자르지 않고 줄바꿈.
  두 면 배치는 리사이저로 430px 이상 넓힐 때만 켜진다(규칙은 남겨 뒀다).
- **설정 트랙 기본값은 288px** — `layoutResize.ts` 의 `columnWidthBounds` 최소값과 같다. 240px 는 그 하한
  밑이라 리사이저를 처음 잡는 순간 48px 튀었다.
- **「시작 방식」은 「모습과 대화」 가 claim 한다.** 2026-09-19 조건 모달 재설계가
  `event-page-trigger-priority-stack` 을 when 에서 뺀 뒤 아무도 claim 하지 않아, 새 이벤트마다
  「기타 · 분류 없음 1개」 가 생겼다. 단위 테스트 픽스처에서는 재현되지 않았는데 브라우저에서는 항상 보였다 —
  그룹 소속은 가 실제 렌더로 고정한다.
- **「움직임과 속도」 안의 두 번째 접이식을 걷었다.** `collapsibleSection("움직임")` 은 details→div 후처리로
  눌러도 안 열리는 ▸ 만 남았고 제목이 네 겹이었다. 이제 `event-classic-movement-section` 은 평범한 div 스택이고
  (testid 유지), 요약 칩 `event-movement-summary-chips` 는 그룹 헤더 요약 칸(`evt-rail-meta-move`)으로 올라갔다.
- **그룹 화살표는 `is-open` 을 본다.** 옛 규칙은 `<details>` 의 `[open]` 을 봐서 열린 그룹도 ▾ 였다.
  닫힘 ▸ · 열림 ▾ · 창을 여는 「언제 보이나요」 는 … (`aria-haspopup="dialog"`).
- **아래쪽 그룹을 열면 그 헤더를 보이는 곳에 둔다**(`scrollIntoNearestScroller(header, "nearest")`).
  위 그룹이 접히며 레일이 짧아져 방금 누른 헤더가 화면 위로 밀려나던 결함(레일 윗단 -116px).

### 등장 조건 창 (`openConditionsModal`)

- 창은 레일의 when 본문을 **빌려** 보여 준다. 편집기는 store 가 바뀔 때마다 레일을 새로 그리므로,
  창은 `store.subscribe` → microtask 뒤 `liveRailGroup(openKey, "when")` 의 새 본문으로 갈아 끼운다.
  예전에는 처음 옮긴 본문(떨어져 나간 사본)을 계속 보여 줘서, 칩을 눌러도 창의 칩은 꺼진 채였다.
- 창은 편집기 backdrop 안에 붙는다(`document.body` 아님). body 에 붙이면 사용자 지정 select 설치 범위 밖이라
  맨 select 가 나왔다. backdrop 은 본문 재렌더에도 살아남는다. 편집기 창(`.event-editor-modal-window`)
  안에 붙이면 끌기 transform 이 fixed 기준을 바꾸므로 그 바깥이다.
  그 결과 창은 `.event-editor-modal-body` 밖이라 옛 select 모양 규칙이 닿지 않는다 — 창 안 컨트롤 문법은
  `settings-rail.css` 의 `.event-condition-modal-body …` 블록이 따로 준다. select 목록 팝오버도 같은 backdrop 에
  붙으므로 `--z-popover-top` 으로 창 위에 둔다.
- when 은 레일에서 펼치지 않는다(CSS 가 본문을 감춘다) → 기본 활성 그룹이 될 수 없다. 조건이 있어도 처음 열림은
  「모습과 대화」 이고, 조건은 헤더 요약 「조건 N개」 + 점이 알린다. 창이 떠 있는 동안에만 when 이 활성이고,
  닫으면 직전 그룹으로 돌아간다. 검증 이슈 이동(`openEventRailGroupFor`)이 when 안 칸을 가리키면 같은 창이 뜬다.
- 푸터는 「완료」 하나다. 조건은 누르는 즉시 반영되는데 「조건 저장」 과 「닫기」 가 같은 함수를 불렀다.
- 창은 Tab 을 창 안에서 돌린다(`aria-modal`). Esc 는 modalStack 이 창만 닫는다.

시각 QA: 이 세션의 임시 Playwright 프로브(1280 표준 · 1440/1920 전문가, 그룹 넷 × 이동 유형 넷 + 조건 창 왕복)로
잘림·겹침·legend 위치·작은 누름 영역을 쟀고 세 폭 모두 0건이다. 전후 캡처는 `verify-shots/event-settings-rail/`.

## 페이지 조건 극성(켜짐/꺼짐) 저작 (2026-08-27)

- 런타임(`src/project/io/pageResolution.ts`)은 `switch.value:false`, `item.present:false`,
  `actor.present:false` 를 정상 평가한다. 그런데 편집기는 항상 `true` 로만 써서 false 방향을 만들 수도,
  데이터에 있는 false 를 볼 수도 없었고, id 를 한 번 바꾸면 조용히 true 로 뒤집혔다.
- 세 조건 행은 각각 극성 select 를 가진다: `event-page-switch-condition-value`(on/off),
  `event-page-item-condition-present`, `event-page-actor-condition-present`(present/absent).
  체크박스 재활성 경로는 기존 `condition.value` 를 보존한다. 계약은.
- 이동 속도 select 는 런타임 `clampSetting` 과 같은 1~8 범위를 제시해야 한다(이전에는 1~6 이라 7·8 저작 불가).

## 「움직임과 속도」 부피 정리 (2026-08-29)

- **생활 이동은 두 행이다.** 예전에는 233px 레일에 컨트롤 13개(목적지 5 + 맵 연결 8)를
  `auto-fit minmax(148px, 1fr)` 로 깔았고, 그 폭에서 그리드는 1열이 되므로 실측 13행 세로 스택이었다.
  지금은 「목적지」 행(맵 select + 「맵에서 찍기」)과 X/Y/방향/반복 4칸 행으로 조인다.
  실측(1440 뷰포트, 편집면 529px): 같은 맵 목적지 **10행**, 연결이 있는 다른 맵 목적지 **11행**.
- **맵 연결은 조건부다.** 목적지가 같은 맵이면 `renderMapLinkBlock` 이 빈 블록을 낸다
  (`.event-page-map-link-block:empty { display: none }`) — 같은 맵에서 맵 연결은 뜻이 없다.
  다른 맵인데 연결이 없으면 한 줄로 「‘X’로 나가는 연결이 없습니다」(`--danger`) 만 알리고 폼을 펼친다.
  연결이 이미 있으면 폼을 접고 `event-page-map-link-toggle`(연결 편집/연결 접기) 로만 연다.
  **연결이 없을 때 토글을 같이 내지 말 것** — 할 일이 「연결 추가」 하나인데 버튼 두 개는 어느 쪽이
  본 행동인지 흐린다. 펼침 상태는 `openEventMapLink`(`eventEditorOpenState.ts`) 가 들고 있다.
  패널은 `<details>` 가 아니라 `hidden` 이다 — 레일 그룹이 `<details>` 를 `<div>` 로 갈아치우므로.
- **좌표는 찍는다.** `mapPointDialog.ts` 의 `openMapPointDialog()` 가 「장소 이동」 과 같은
  `drawTransferMapPreview` 미리보기를 띄우고 클릭한 칸을 돌려준다(testid 접두사 방식:
  `<prefix>-dialog|-canvas|-status|-map|-ok|-cancel`). 「맵에서 찍기」 는 숨은 필드가 아니라
  **보이는 select/X/Y 를 갱신**한다 — 검증기 앵커(`event-page-living-target-map`/`-x`)와 손입력
  e2e 경로가 둘 다 살아야 한다.
- **선택 칸 표시는 십자선이다.** 캔버스는 맵 해상도로 그린 뒤 CSS 로 축소되므로, 100×100 맵을 상자에
  맞추면 배율이 0.4 밑으로 내려가 타일 한 칸 테두리(2px)가 1px 미만이 되어 사실상 보이지 않았다.
  `drawMarker()` 는 맵 전체를 가로지르는 십자 안내선(어두운 밑선 + 흰 선) 뒤에 반투명 채움과 2겹
  테두리를 **마지막에** 올린다. 「장소 이동」 미리보기도 같은 함수를 쓴다.
- **사용자 지정 경로는 궤적으로 읽는다.** `previewMoveRoute.ts` 의 `tracePath`/`renderTrajectory`/
  `renderTape`/`svgSupported` 를 내보내 레일에서 재사용한다 — 궤적 썸네일(`event-page-route-thumb`,
  누르면 경로 편집) + 화살표 칩 테이프 + 전체 라벨 한 줄이 가로로 나란히 선다.
  전체 라벨(`event-page-movement-route-summary`) 의 한국어 텍스트는 그대로 둘 것 —
  `test/e2e/oprn-event-pages.spec.ts` 가 "오른쪽 이동" 을 이 요소에서 찾는다.
- **`.event-page-movement-label` 은 `.event-editor` 를 앞에 붙여야 산다.** `core.part-2.css` 의
  `.event-editor label { display: block }` 은 특이도 (0,1,1) 이라 (0,1,0) 짜리 `display: grid` 를
  이기고 있었고, 그래서 이동 그룹의 모든 라벨 행이 세로로 쌓여 높이를 두 배로 먹었다.
- **시각 QA:** `node scripts/qa-event-movement-ux.mjs --label <tag>` 가 정지 → 사용자 지정 →
  생활 이동(같은 맵) → 맵 찍기 → 다른 맵 → 연결 생성 8단계를 실제 브라우저에서 캡처하고
  섹션 높이·행 수·`overflowX` 를 잰다. 증거는 `.omo/evidence/event-movement-ux/<tag>/`.
  기준선(main)에서도 돌아가야 하므로 새 testid 는 optional 로만 본다.

## 조건은 평가기가 셋이다 — 판정 일치를 테스트로 고정한다 (2026-08-29)

같은 19종 `Condition` 유니온(`src/project/types/events.ts:59-89`, 정본 목록
- `relationshipAtLeast` 는 `friendshipAtLeast` 와 같은 소셜 키 규칙을 쓰지만 수치가 아니라 순서 있는 열거(`single | dating | engaged | married`)를 비교한다. 저작 표면 세 곳(간단 행/칩, 고급 목록, fork 조건 폼)에 모두 등록돼 있고, 상태를 바꾸는 명령은 `setRelationship` 뿐이다. 조건만 넣고 명령을 두지 않으면 항상 거짓이다. 연결된 인물이 없으면 `friendshipAtLeast` 와 동일하게 닫힌 채로 거짓이며 검증기가 `condition.relationship.no-character-id` 로 경고한다.
`src/project/commandKindRegistry.ts:105-124`)을 **세 곳**이 각자 평가한다:

| 평가기 | 위치 | 쓰는 곳 |
|---|---|---|
| `evalPageCondition` | `src/project/io/pageResolution.ts:45` | 이벤트 페이지 출현 판정 |
| `evalCondition` | `src/project/session.ts:828` | 맵 조건 분기(`interpreter/commandCatalog.ts` fork) |
| `evaluateCondition` | `src/battle/battleEvents.ts:926` (내부 함수) | 전투 분기 + 트룹 페이지 |

**활동 조건은 프로젝트의 실제 일정에서 후보를 받는다 (2026-08-29).** `activity` 는 자유 문자열이고
매칭은 완전 일치다. 저작자가 유효한 값을 추측해야 했던 문제를 `collectNpcActivitySuggestions`
(`panels/eventEditor/options.ts`) 로 없앴다 — 모든 맵 이벤트의 `schedule[].activity` 를 모아
`<datalist>` 로 건다. 페이지 간단 행은 `event-page-npc-activity-condition-options`, 분기 폼과 고급
목록은 `${activityTestId}-options` 를 쓴다(고급 목록은 행마다 id 가 달라야 하므로 testId 에서 파생).
**기본값 `work` 는 그대로 둔다** — `editor/tools/eventTools.ts` 의 `dailyRoutine` 이 생성하는 일정이
`activity: "home" | "work"` 를 쓰고 `defaultActivityLine` 이 그 키를 한국어 대사로 번역한다. 즉 `work`
는 이 레포가 인정하는 어휘이지 자리표시자가 아니다. 저작된 기본 콘텐츠는 한국어(`저녁 장터`, `귀가`)를
쓰므로 두 어휘가 공존한다 — 그래서 "영어 기본값" 을 결함으로 보고 빈 값으로 바꾸면 도구가 만든 NPC 를
가리키는 가장 흔한 경우가 깨진다.

작은 일의 페이지 활동 조건은 선택한 이벤트의 일정에서 활동 키를 확인한다. 페이지 시야 조건은 플레이의
맵 이벤트 조회, 맵 이벤트 호출, 아이템 사용에서 실시간 위치, 관찰자 후보, 벽·문 차단 정보를 받는다.
시야 판정에는 관찰자의 런타임 방향을 우선 쓰고, 방향 기록이 없으면 활성 페이지의 그래픽 방향을 쓴다.
활성 페이지의 방향은 거리·방·벽 판정을 통과하고 정면 판정이 필요한 관찰자만 조회한다.
완료된 방향 조회는 결과가 비어 있어도 같은 페이지 평가 컨텍스트에서 재사용한다. 순환 중인 조회는 기본 방향을 쓴다.
같은 방 제한을 끈 상태에서 문으로 시야를 막으려는 입력은 작은 일에서 거부한다. 구역 관찰자는 플레이 중
들어오거나 나갈 수 있으며, 다른 맵에서 옮겨 왔거나 플레이 중 소환된 이벤트도 관찰자가 된다. 이름 필터는
편집기 이벤트 이름 칸에 적은 이름을 읽는다. 문 차단은 페이지와 무관하게 장소 이동 또는 맵 이벤트 호출이
저작된 이벤트 칸을 막는다. 지워진 이벤트는 ID로 지정해도 시야 판정에서 빠진다. 관찰자가 없을 때
「아무도 발견하지 못함」은 참이다.

**셋이 갈라져 있었다(실측).** `npcActivity` 는 전투에서 하드코딩 `false` 였고,
`friendshipAtLeast` 는 빈 `npcKey` 를 소유 이벤트 `characterId` 로 해석하지 않아 항상 거짓이었다.
둘 다 `src/editor/tools/troopBattlePageTools.ts` 가 모든 `CONDITION_KINDS` 를 받으므로
**저작은 되는데 절대 참이 될 수 없는** 상태였다. 지금은 전투도 소유 이벤트의 활동을 보고,
`resolveSocialKey` 를 **재사용**한다(두 번째 해석 규칙을 만들지 않는다).

**정본 계약은 `test/conditionEvaluatorParity.test.ts` 다.** 19종 × (만족/불만족) 을 세 평가기에
동일 입력으로 먹여 판정 일치를 단언하고, `Object.keys(CASES)` 를 `CONDITION_KINDS` 와 순서까지
비교하므로 **종류를 빠뜨리면 실패한다**. 허용 예외 목록(`ALLOWLISTED_DIVERGENCES`)은 현재 **비어 있다** —
지우거나 채우기 전에 왜 갈라져야 하는지 근거를 남겨라. `battleResult` 의 표면별 시간 의미 차이(맵=방금 끝난 전투,
전투 중=직전 전투)는 상태-패리티가 아니라 별도 계약으로, fork 폼 힌트가 설명한다.

### 함정: 부재 타이머는 0초로 읽혀 조건이 참이 된다

세 평가기 모두 꺼진 타이머를 `0`으로 읽고 `condition.op ?? "<="` 로 비교한다. 연산자를 적지 않은
`N초 이하`(N ≥ 0)는 **타이머가 한 번도 켜지지 않아도** 참이다. 이것은 이 엔진의 **의도된 계약**이며, `test/commandContracts/fork.contract.test.ts` 가 고정하고 있다. `>` · `>=` 에 양수 임계값을 주면 0초는 거짓이다.

RM2K3/EasyRPG 와는 다르다(그쪽은 타이머가 **작동 중**이어야 한다). `PlaySession.timers` 에 running
비트가 없고 `timer stop` 이 값을 지우지 않으므로, RM 정합은 스키마 변경이다. **"고치지" 말고**
저작 시점 경고(`condition.timer.always-true`)로 보이게 두라. 경고는 0초가 비교를 통과할 때만 낸다.
`<= 60` 도 해당하고, `> 0` 은 해당하지 않는다. 분·초 칸을 고쳐도 저장된 `op` 는 유지한다.
**음수는 폼에서 못 적는다.** 분기 폼과 페이지 조건 행의 비교 칸(`event-condition-timer-op`, `event-page-timer1-condition-op`)이 `op` 를 고친다. `<=` 는 기본값이라 필드를 빼 저장한다. fork 폼은 `event-fork-timer-warning` 으로 같은 문장을 보여 준다. 임계값이나 연산자가 바뀌면 그 문장을 다시 그린다(`shouldRerenderCommandForm`).

### 고급 조건 목록에서 극성을 벗기지 마라 (D08 재발 방지)

`pageAdvancedConditions.ts` 의 오버플로 행(3번째 스위치, 2번째 아이템/주인공)은 한때
`showValue: false` + `forceTrueOnSwitchChange: true` 로 극성을 **강제**했다. 그래서 그 행은
꺼짐/보유 안 함/파티에 없음을 저작할 수 없었고, 대상 id 를 바꾸면 저장된 `false` 가 조용히 `true` 로
뒤집혔다. 이것은 `ab8f9714` 가 단순 행에서 이미 고친 **P0 결함 D08 이 다른 목록에 남아 있던** 것이다.
계약: (오버플로 조건까지 왕복 단언).

### 참조를 비워도 조건을 삭제하지 않는다

대상 id 가 비면 조건을 지우는 대신 **인라인 오류**를 띄운다(분기 폼과 같은 규약).
DB 에서 지워진 유령 참조는 `<id> (없음)` 라벨로 **계속 보인다** — 안 보이게 하면 저작자가 설정한
극성이 조용히 유실된다. 

### 조건 미리보기는 모르면 모른다고 말한다

`conditionEvalPreview` 의 판정값은 `boolean | undefined` **3상태**다. 편집기 상태로 판정할 수 없는
조건은 「판정 불가」(`event-condition-eval-undetermined`)를 띄우고, `all`/`any`/`not` 은 3값 논리로
전파한다. 리프는 **값이 아니라 존재**로 게이트한다 — `timer` 는 `Object.hasOwn(timers, timerId)` 일
때만 판정한다. 종전에는 빈 세션으로 평가해서 16종 중 **7종**(timer/timePhase/season/npcActivity/
friendshipAtLeast/battleResult/run)을 틀리게 확신했고, 특히 거의 모든 타이머 조건이 「충족」으로
보였다. 

**뱃지와 시뮬레이션은 같은 맵 입력으로 평가한다 (2026-09-18).** `insideLocation` 은 뱃지가
무조건 「판정 불가」였는데 시뮬레이션은 map context 없이 `else` 단정이던 갈라짐을 고치면서,
둘 다 편집 중 맵(`editorState.currentMapId`)의 로케이션 기하로 평가한다. 맵을 모르면
둘 다 판정 불가다. fork 시뮬레이션의 taken 값도 3상태(`then|else|unknown`)이며 unknown이면
양쪽 분기를 전부 skipped 로 둔다. 

### 조건 문구에 내부 토큰을 넣지 마라

`ON`/`OFF`, `AND()`/`OR()`/`NOT`, 생 비교 연산자, `timer1`/`timer2`, `run`,
`completed`/`failed`/`abandoned` 는 사용자에게 보이면 안 된다. 통일 어휘는 켜짐/꺼짐,
보유 중/보유 안 함, 파티에 있음/파티에 없음, 타이머 1/타이머 2,
모두 맞을 때/하나라도 맞을 때/아닐 때, 완료/실패/포기 다. 문장·배지·탭 요약·명령 요약이 전부
대상이며(`pageConditionSentence.ts`, `pageProps.ts`, `commandSummary.ts`) 게이트는 다.

**조건 행을 접거나 숨기지 마라.** 접기 안은 D09(battleResult·all·any·not 이 화면에서 통째로
사라진 P1 결함)로 되돌아가는 일이라며 명시적으로 거부됐다
(`docs/proposals/2026-08-28-event-editor-ui-improvement.html`). `all`/`any`/`not` 은 페이지 표면에서
읽기 전용 요약 + 삭제로 유지되며, 중첩 저작은 분기(fork) 폼이 담당한다.

## 공포 게임 제작 기능 (2026-09-05)

이벤트 「움직임과 속도」에 연결 방 추격, 밀 수 있는 가구, 은신처 설정을 추가했다. 데이터·런타임·저작·검증 계약은 [horror-authoring.md](horror-authoring.md) 참조.

### NPC 발견·추격 저작 (2026-09-06)

`pageNpcBehavior.ts`는 정지 페이지에도 발견 이벤트를 제공하고, 추격에는 명시적 시야를 제공한다.
`pageHorror.ts`의 tracking은 마지막 목격 수색/현재 위치 추적이며 생략값은 마지막 목격이다.
새 chase 선택만 기본 정책을 저작한다. 기존 chase를 열기/취소하거나 빈도를 수정하는 것으로
숨은 기본 정책을 추가하지 않는다. `normalizeEventPage`는 선택 sight를 보존한다.
모든 입력은 기존 `updateEventPage` 드래프트/감사 경로를 사용한다. 발견 대기는 ms, 문 대기는 초다.
필드·런타임·저장 계약과 테스트는 [horror-authoring.md](horror-authoring.md)의 NPC 발견 절을 따른다.

## 명령 툴바는 한 줄이다 — wrap 금지와 폭 흡수 순서 (2026-09-21)

사용자 화면에서 이벤트 편집기 명령 툴바가 두 줄로 접히고 그 위에 빈 밴드가 생겼다.
`+ 명령`·검색은 첫 줄, 보기 전환(목록/스토리/플로우)과 `AI로 명령 만들기`는 둘째 줄로
떨어졌다. 원인은 두 겹이다.

1. **흡수 규칙이 죽어 있었다.** 검색 입력은 2026-08-29 에 「입력 + 지우기 + 일치 개수」
   한 벌로 감싸이면서 `.event-editor-command-search-field` 래퍼가 생겼는데,
   `command-list.css` 의 «남는 폭은 검색이 흡수한다» 규칙은 여전히
   `.event-editor-command-toolbar > .event-editor-command-search`(직계 자식)를 본다.
   래퍼가 끼는 순간 그 선택자는 아무것도 매칭하지 않고, 검색은 `min-width: 96px` 로
   짜부라진 채 툴바의 남는 폭을 아무도 흡수하지 않았다.
2. **`flex-wrap: wrap` 이 켜져 있었다.** `command-list.css` 와
   `command-workbench.css` 가 각각 `flex-wrap: wrap` 을 선언한다.

지금 계약은 **한 줄**이다. 넘침은 순서대로 흡수한다.

- 검색 래퍼(`.event-editor-command-search-field`)가 `flex: 1 1 140px` /
  `max-width: 320px` / `min-width: 96px` 로 먼저 줄어든다.
- 그다음 아이콘 툴 버튼(`편집`·`도구`)과 되돌리기/다시 실행이 줄어든다.
- 보기 전환 세그먼트(`.event-view-toggle`)는 `flex-shrink: 0` 이다 — 낱말이 곧 정보다.
- `AI로 명령 만들기`(aux 그룹)는 `flex-shrink: 0` 이고 라벨을 항상 유지한다.
  그 그룹의 유일한 표면이고, 별 글리프만으로는 무엇을 하는 버튼인지 알 수 없다.

좁은 칼럼에서 낱말을 접는 규칙은 `.event-contents-fieldset` 의 컨테이너 쿼리
`evt-command-column` 하나가 소유한다. **800px 미만이면 보조 도구(aux 제외)가 아이콘만
남고, 800px 이상이면 낱말이 돌아온다.** 실측(2026-09-21, 인스펙터가 열린 4트랙):
명령 칼럼은 1440 에서 718px, 1920·2560 에서 764px 이 상한이다. 764px 에 낱말 8개를
세우면 검색이 102px 로 눌려 검색 구실을 못 하므로 임계값은 800px 이다. 사용자가
리사이저로 설정 칼럼을 줄이면 낱말이 돌아온다.

같은 변경에 딸린 수정 하나: 검색 지우기 버튼(`event-command-search-clear`)은
`content.ts` 가 `hidden` 을 켜는데도 화면에 남아 있었다. `dialogs-5.css` 의
`.event-editor-modal-window .event-editor .event-editor-command-search-clear`(0,3,0)가
`display: inline-flex` 로 `hidden` 을 이기고 있었고, 그 시트가 `command-list-4.css` 보다
나중이라 같은 특이도로는 못 이긴다. 창 접두를 붙인 `[hidden]` 규칙으로 잠근다.

소유: `src/styles/event/command-list-4.css`(흡수·접힘·컨테이너 쿼리),
`src/styles/event/command-list.css`(툴바 한 줄 선언),
`src/styles/event/command-workbench.css`(툴바 한 줄 + 컨테이너 정의).
전후 캡처와 실측은 이 세션의 `1440/1920/2560` 프로브(툴바 높이 44px, 자식 y 단일 행).

## 공통 이벤트 호출 그래프 경고 (2026-10-02)

`eventDraftValidator.checkCallDepth`는 공통 이벤트의 실제 `commands`를 읽는다. 공통 이벤트에 없는 `pages`를 캐스트해 순회하던 경로는 순환·깊이 경고를 전혀 만들지 못했다. 현재 편집 페이지가 호출하는 그래프만 검사하고, 순환 또는 8단계 초과 경고를 호출 명령의 `pageId`/`commandPath`에 붙인다. 다른 이벤트의 무관한 순환은 이 초안의 경고로 표시하지 않는다.

중첩 명령은 기존 `eventCommandBranches` 기반 순회를 쓰며, 호출 인접 목록의 중복 제거와 루트별 `(depth, id)` 완료 캐시로 반복 호출 경로의 지수적 확장을 막는다. 경고는 커밋을 금지하지 않는다.에 간접·중첩 순환, 깊이 경계, 무관한 순환, 반복 호출 사례를 추가했으며 이번 세션에서는 실행하지 않았다.

## Independent opening timelines

See [opening-animatic-authoring.md](opening-animatic-authoring.md) for assistant tools, shared renderer, poses, audio, preview evidence, and entry timing.

## Safe ambient patrol authoring (2026-10-04)

`read_npc_layout` reads actual graphics/positions/movement and pure eventsCutOffBy;
never call passageBlockWarning in a read tool (it can relocate the event).
`configure_npc_patrol` accepts mapId/eventId, optional x/y,2..12 directions closing
at the origin and800..5000ms interval. It protects nested transfer source/landings,
start and guide/sign areas by Manhattan radius2, map borders, real bidirectional
terrain, other solid NPC cells and event access; every cell needs at least3 exits.
Only one unconditional text-only1×1 NPC page is allowed: story/commerce/battle pages
are rejected atomically. The same source tools serve browser and headless assistants.
A fresh read_npc_layout is required before and after patrol writes by Pi production.

Authored custom route.skippable:false, and a moveEvent command whose route.skippable is false,
retry a blocked absolute step indefinitely. Page patrols and command-route NPCs set
preserveBlockedSteps; a player moveEvent rewinds that step. They cannot consume a blocked
right step and later take its unmatched left step.
Two such patrols blocking each other head-on used to stand forever (첫사랑 street walkers 1·3 face to face 20s+).
Now a preserveBlockedSteps patrol blocked twice by another event (or a standing player) takes a one-off detour (`playSceneAutonomous §routeDetour`,
`commandRouteDetour.detourSegment`/`shortestPathAvoiding`) to the end of the blocked straight run, without rewriting `moves`;
it waits instead if the blocker is already detouring. A 1×1 NPC standing inside a blocked tile (vanished into a door/stair with
through on, then through off) may now walk out of it (`canNpcMove` leg `leavingWall`) — before, add_street_walkers walkers froze on the door cell and piled up.
Default/skippable custom routes, a moveEvent that omits skippable, living replans and
schedule retry limits keep their rules.
Dialogues still pause autonomous movement. Entering a map applies its authored route.
These checks do not replace native walking/collision evidence. Reviewed expedition
layouts add27 ambient patrols in9 towns, retaining key story/vendor positions and
using inspected People1 roles. No terrain is repainted for NPC repairs.

Patrol authoring also reserves all cells of other authored repeating patrols rather
than only their initial positions, preventing intersecting resident loops.

## 일기·사물 이벤트의 그래픽 미리보기 (2026-10-04)

실제 조수에 일기 배치를 요청하면 `upsert_event`로 `ev_diary`를 만들고
`graphic.sprite.id = cc0-jetrel-notebook`을 지정한다. 맵의 `resolveEventSpriteTexture`는
이 아이템 그림을 지원하지만, 이벤트 편집기의 옛 `eventGraphicPreview`는 charset
카탈로그만 조회해 `data-unsupported=true`인 빈 칸을 그렸다. 그림이 저장에서 사라진 문제가 아니다.

`eventGraphicPreviewResource.ts`는 맵과 같은 리소스 조회를 거쳐 캐릭터 시트, 프로젝트
스프라이트 참조, 업로드 일반 시트, 공용 아이템 그림을 구분한다. 일반 시트는
`uploadedSpriteGeometry`/`uploadedSpriteFrame`의 행 우선 좌표와 `uploadedAssetUrl`을
사용하며 알파를 유지한다. 아이템 그림은 전체 이미지를 쓰고 charset의 pattern/방향으로
자르거나 걷기 애니메이션을 넣지 않는다. 캐릭터 시트만 투명색 처리와 걷기 프레임을 쓴다.
작은 미리보기는 기존 캐릭터 칸 안에 맞추고, 크기·통행 미리보기는 실제 프레임 크기와
맵의 아이템 맞춤 배율을 적용한다. 페이지 그림·명령 데이터는 변경하지 않는다.

실제 조수 요청·SQLite 저장, 편집기 화면과 재로드 근거:
`verify-shots/event-diary-graphic/README.md`. 브라우저 형식 비교는
`scripts/qa/event-graphic-preview.mjs`, 실제 조수 실행과 재로드는
`scripts/qa/event-diary-graphic.mjs`/`event-diary-reload.mjs`다.
