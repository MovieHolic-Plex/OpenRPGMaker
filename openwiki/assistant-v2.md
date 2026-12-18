# 조수 v2 — AI 는 정하고, 함수가 짓고, 다른 눈이 본다 (2026-10-23, 2026-11-24 부터 기본 켜짐 — 스위치·팀 기본은 editor-ai-panel.md 맨 위)

v1 조수는 모델이 칸 좌표·타일 번호·평면 문자열을 직접 쓰고 도구 400여 개 중에서 고른다. 실패의 대부분이
「모델이 좌표를 지어냄」(벽 속 NPC, 벽으로 걸어가는 컷신, 휑한 방)과 「다 됐다는 거짓 보고」였다.
v2 는 같은 실행기 위에서 역할을 나눈다.

| 단계 | 누가 | 무엇 |
|---|---|---|
| 1 해석 | 모델 | 요청 → 타입 있는 명세 하나(`src/ai/v2/shared/types.ts` PlaceSpec·PersonSpec·EventSpec·ObjectSpec). 좌표 없음, 자리는 낱말. |
| 2 짓기 | 결정론 빌더 | 명세 → v1 결정론 도구 호출(`src/ai/v2/place/builders/*`, `people.ts`, `events.ts`, `drawObject.ts`). |
| 3 보기 | 코드 | 1배 그림 + 기계 검사(`checks.ts`: 도달·출입 착지·계단·NPC 도달·맨바닥·빈 칸). |
| 4 비평 | 다른 호출 | 요청 원문 + 1배 그림만 보는 독립 비평가(`critic.ts`, v1 `featureCriticPrompt` 루브릭 축 1·2·6). major 를 칸 좌표로. |
| 5 고치기 | 모델 → 빌더 | `edit_place` 패치(구역·주인공 물건 near·크기·variant·dressing)로 같은 빌더를 다시. 맵당 3바퀴(`V2_MAX_REPAIR_ROUNDS` — 2026-10-30 할 일 고리에서 1→3, 항목 시도 상한 3·진척 규칙과 같은 값; 그 전 6차는 속도로 1바퀴). 비평·검사·화면 검수 결함은 할 일 항목으로 돌아온다(아래 «할 일 고리»). |
| 6 보고 | 모델 + 함수 | 「완료」는 할 일 열림 0·막힘 0·기계 확인 전부 ✓ 일 때만 — 아니면 함수가 기계 확인 표로 최종 보고를 쓴다. `missingArt` 는 그대로 보고. |

## 자동 짓기는 종류를 아는 사실에서 읽는다 (2026-11-16)

**무엇이 문제였나.** 끝맺음 자동 짓기(`session.buildPlaces`)는 모델이 짓지 못한 청사진 장소의 종류를 이름 낱말과 장르로만 추측했고,
낱말이 맞지 않으면 모험 장르는 마을 한 장으로 떨어졌다. 확인 빌드 r6 의 `r5a-river` 재생에서 모델이 실내로 청했다 칸 배치가 거절된 「방앗간 안」 이
42×45 강마을로 섰다. 「바닷가 등대」 · 「물때 어물전」 · 「포구 회관」 · 「말순네 농가」 도 같은 추측이었다. 모델은 이미 답을 말했는데 버려졌다 —
`make_place` 로 보낸 명세는 거절되면 남지 않았고, 세계 없는 게임의 `write_blueprint` 는 `places`(종류 `kind` · 앞 장소 `from`)를 통째로 떼어 냈다.

**무엇이 바뀌었나.** 종류는 아는 사실에서 먼저 온다(`place/placeGuess.ts` `placeSpecFor`, 사실은 `V2Session.placeFacts` — 턴 안에서만 산다).

| 차례 | 사실 | 어디서 적나 |
|---|---|---|
| ① | 모델이 그 장소로 보낸 `make_place` 명세(종류·화풍·방 목록) — 거절됐어도 | `verbs/place.ts` (관문 앞에서 종류, 명세를 다듬은 뒤 명세 전체) |
| ② | 청사진 `places` 의 `kind` · `from`, 할 일 목록 장소 항목의 `placeKind` | `verbs/blueprint.ts`, `sessionHooks.ts` `factsOf` |
| ~~③~~ | ~~이름이 말하는 종류~~ — 2026-12-01 지움(아래) | ~~`placeTypeFromName`~~ |
| ~~④~~ | ~~건물 안이 기본인 장르면 실내~~ — 2026-12-01 지움 | — |

둘 다 없으면 **짓지 않는다**. 틀렸을 때 가장 비싼 쪽(마을 한 장)으로 조용히 떨어지지 않고, 모델에게 한 줄을 돌려준다(자동 짓기 글의 맨 앞, 영어):
`NOT built, place type unknown: "물때 어물전", "포구 회관". Build each with make_place and a type (interior, village, dungeon, cave).`
맵이 없다는 출하 막힘(`blueprint-place-missing`)은 그대로 남는다.

- 거절된 칸 배치는 쓰지 않는다 — 방은 종전대로 설계를 따로 받는다(`designMissingRooms`). 걸리는 기물을 빼고 그 배치를 깔아 보니 방이 휑했다(r5a 재생 선술집: 기물 26개짜리 배치에 문제 15건).
- 모델이 보낸 명세가 지어지지 않으면 같은 종류의 기본 명세로 짓는다 — 종류는 그대로다.
- `from` 이 적힌 실내는 그 장소(마을)의 집 문에 달린다.
- 이미 선 맵을 잇기만 할 때는 맵이 사실이다(`isIndoorMap`) — 실내 맵은 실내로, 바깥 맵은 바깥으로 잇는다.
- 낱말 목록은 늘리지 않았다. `guessPlaceType` · `guessPlaceSpec` 는 없어졌다.
- **이름·장르 추측도 지웠다 (2026-12-01, 하네스 걷기 §10 6번 · AUDIT 6.14).** ③ 이름 낱말(`placeTypeFromName` 과 실내·동굴·던전·마을·거리·들판 정규식)과 ④ 장르 낱말(방탈출·추리… = 실내, 모험 = 모름, 현대 낱말이 없으면 거리 → 마을)을 지웠다.
  `placeSpecFor(name, project, facts)` 는 ①②만 읽는다 — 장르와 요청 글을 받지 않는다. 세계 없는 게임의 청사진 `places[].kind` 는 스키마에서 이미 필수이고, 단계에만 나온 장소는 make_place 나 할 일 `placeKind` 로 종류가 온다.
  끝맺음이 지어 둔 맵을 청사진 장소에 이을 때(`finish/stages/adopt-model-places.ts`)도 실내/바깥을 이름이 아니라 그 장소의 사실로 맞춘다(사실이 없으면 어느 쪽이든 맞는다).
  시험 `test/aiPfx9.test.ts` «aiV2PlaceTypeKnown»: 「물레강 마을」 「방앗간 안」 도 사실이 없으면 짓지 않고 한 줄에 실린다.

모델 없는 탐침(세계 없는 JRPG 청사진, 단계 장소 여섯): 종전은 여섯 장소가 모두 마을 한 장씩(38×48 ~ 92×44), 지금은 마을 하나와 실내 「방앗간 안」 뿐이고 넷은 위 한 줄로 돌아간다.
청사진에 종류를 적고 한 곳을 `make_place` 로 청한 판은 실내 셋(9×9 ~ 9×10)과 마을 하나, 모르는 둘만 남는다. 시험 aiV2PlaceTypeKnown 계약.

## 벽을 기본값으로 — 확인 빌드 r6 의 플레이 결함 (2026-11-16)

오너 2026-11-16: 조수 기본 모델이 Opus 5.5 medium 이 되고 «에셋을 자유롭게 쓰는» 쪽으로 간다. 원칙은 셋이다 — 모델이 고른 것이 실제로 있으면 쓴다 ·
없으면 가장 가까운 것으로 넣고 무엇으로 넣었는지 알린다 · 거절은 게임이 깨질 때(엔딩에 못 닿는다 · 문이 안 닿는다 · 시작할 수 없다)만 한다.
증거는 `~/z-project/assistant-fable-runs/r6/DEFECTS.md`(포구 마을 «갈매나루» · 역 앞 상점가, 실모델 두 편과 그 브라우저 플레이). 시험 aiV2PlayFixes4 계약.

| 결함 | 원인 | 지금 |
|---|---|---|
| «길목을 막고 선 해골 병사» 가 폭 8칸 홀에 서서 옆으로 지나갔다 | `add_boss_encounter` 가 선 칸이 길을 끊는지 보지 않았다 | `boss.blocks:true` 면 가장 가까운 길목(3칸 이하, 막으면 보스 · 다른 맵으로 가는 길 · 엔딩이 끊기는 자리)으로 옮겨 세우고 몸(`footprint`)으로 폭을 덮는다 — `place/barSpot.ts`. 결과 글에 어디로 옮겼는지 적는다. `blocks` 를 안 준 적이 길목 곁에 비켜 서 있으면 옮기지 않고 그것만 알린다. 이기면 비켜서는 적은 걸어 닿는 칸을 셀 때 막지 않는 것으로 본다(`judge/eventReach.eventBlocks`) — 그 너머는 이긴 뒤에 가는 곳이다 |
| 이야기 사슬이 어물전 주인에서 끝났다 — 신부도 병사도 건너뛰고 2분 만에 엔딩(P2). 고르기 단계가 고르기 없이 지어졌다(P4) | 싸움 명령이 든 단계가 하나라도 있으면 `build_blueprint_path` 가 호출을 통째로 거절했다. 끝맺음의 단계 잠그기는 싸움 이벤트를 건드리지 않았다 | 경로 빌더는 그 단계를 그대로 두고 나머지를 짓는다. `story/fightStepChain.ts` 가 싸우는 단계를 앞 단계 뒤에만 열리게 하고(앞에는 «아직» 페이지), 마지막 싸움을 이기면 엔딩을 부르게 한다 — 경로 빌더와 끝맺음 `gate-open-steps` 가 같이 부른다 |
| 모델이 HP 700 으로 올리고 모의전한 보스 기록은 쓰이지 않고 싸움은 길 사본(HP 406)으로 했다(P5) | 길 사본(`troop_path_*`)은 한 번 만들면 원본을 다시 읽지 않는다. 도구는 «수정» 이라고만 답했다. 사본에 `role:"boss"` 로 기술만 고치면 «보스 위협 하한» 이 HP 를 올렸다 | `story/foughtCopy.ts`: 원본 적 · 무리를 고치면 사본을 걷고 싸움을 원본으로 되돌린다(끝맺음이 고친 원본에서 다시 맞춘다). 원본을 모의전하면 어느 무리가 실제로 싸우는지 알린다. 길 사본에는 보스 하한을 걸지 않는다(`editor/tools/dbTools`) |
| 보스가 푸른 용으로 서고 싸우는데 `missingArt` 가 비었다 · 병사가 필드에서는 붉은 머리 기사, 전투에서는 유령(P6) | 던전의 보스전을 물려받을 때 바란 모습을 견주지 않았다 · 맵에 선 사람 칩과 전투 그림을 따로 골랐다 | 이름 · 생김새가 짚은 적 그림이 어느 묶음에든 있으면(현행 세트가 아닌 옛 묶음이어도) 그 적으로 싸우고 선다 — `story/currentFoes.namedFoeArt`(적 이름과 그림 설계 글 `retroMonsterPlan` 의 낱말이 둘 이상 겹치는 적 하나) · `namedFoe`. 물려받은 보스도 같다(`troopId` 를 주면 그대로). 그런 그림이 없을 때만 가장 가까운 현행 종 + «없는 그림» 줄. 새로 세운 보스는 전투 그림 그대로 맵에 선다(`stepFoes.foeGraphic`) — 그 사람 칩의 얼굴은 붙이지 않는다 |
| 순경이 «여학생 · 양갈래», 젊은 어부가 «젊은 여성», 중년 여인 상인이 남자 «여관 주인» | 현대 맵에서 RTP 가 아닌 계열을 모두 «맞는 화풍» 으로 쳤다 · 성별 · 나이가 안 적힌 칩을 «맞는 칩» 으로 쳤다 · 역할 낱말의 칩을 못 쓸 때 이름으로 돌려 고른 아무 사람이 섰다 · 저절로 정해진 사람 칩 계열이 다른 계열의 꼭 맞는 칩을 가렸다 | `place/people.pickPersonGraphic`: 글의 낱말이 가리키는 칩의 성별 · 나이를 읽는다(그 칩을 못 써도). 글이 말한 칩이 다른 화풍에 있고 쓸 수 있으면 그 칩이 선다. 못 쓰는 칩(몬스터 수집 전용)이면 가까운 칩을 세우고 «없는 그림» 줄을 남긴다. 저절로 정해진 계열(`peopleChipLock` by auto)은 기본값이다 — 검색어는 그 계열에서 나오고, 이름으로 고른 다른 계열 칩은 그대로 쓰고 알린다. 사용자가 고른 계열(by user)만 거부한다 |
| «짧은 이야기 게임, 전투는 없어도 돼» 에 청사진 검사가 전투 단계를 요구했고 출하 관문이 맵 6장 · 퀘스트 3개를 요구했다 | 하한이 요청의 크기를 읽지 않았다 | 청사진에 모델이 적는 `scale:"small"` · `battles:false`(요청 낱말 목록이 아니다) — `judge/blueprintScale.ts` 가 그 청사진의 장소 수 · 단계 수로 하한을 잡는다. `write_blueprint` 는 얇은 초안 · 종류가 안 섞인 초안을 돌려보내지 않고 건 뒤 알린다 — 돌려보내는 것은 지을 수 없는 장소(세계에 없는 종류 · 장소 목록에 없는 단계 장소)뿐이다. **(2026-11-30) 크기 알림(sizeNotice.ts)도 지웠다 — 남은 하한은 청사진 자체 검사뿐이다.** |
| `create_quest` 가 «심부름: 목표 구조가 프리셋과 다릅니다 (talk).» 로 여섯 번 거절됐다 | 글이 프리셋의 단계와 보낸 단계를 말하지 않았다 | 둘을 나란히 적고 고치는 인자를 적는다(`presetId:"custom"` 과 `blueprint:[…]`). 의뢰인에게 돌아가는 단계는 어느 단계인지와 까닭을 적는다 |
| 요청 뼈대의 «마지막 보스 두기» 가 보스가 서고 엔딩이 돼도 ✗ | «마지막 보스» 를 사람 이름으로 읽었다 | 끝 낱말이 «보스» 인 상대는 이름을 찾지 않는 보스 전투 하나다(`todo/names.bossRoleOnly`). «전투는 없어도 돼» 는 전투를 청한 것이 아니다 |
| 강지기 뒤의 목표 줄이 수녀 단계를 건너뛰고 석문을 가리켰다(r7a N2) | 번호 숨기기(`story/codeLeaks.hideLockCodes`)가 번호 든 목표 줄을 모두 자물쇠 단계의 줄로 바꿨다 — 번호를 알려 주는 사람이 다음 사람을 가리키며 건 줄까지 | 그 줄이 가리키는 단계(대상 이벤트 `targetEventId` 의 단계, 없으면 줄을 건 이벤트의 다음 단계)의 이름으로 지은 줄로 바꾼다 |
| 쉼터 결정이 같은 맵에 있는데 병사를 이긴 HP 302/514 로 곧장 보스에게 가서 졌다(r7a N3) | 길 전투 맞추기는 보스를 쉬고 온 파티로 잰다 | 그 맵에 전원 회복이 있는 보스는 싸움 앞에 서술 한 줄 + 전원 회복(`story/healingAccess.restBeforeBoss`, 끝맺음 boss-rest). 잰 난이도 그대로 — 곧장 간 플레이어만 구한다 |
| 사람 칩 고르기를 넓힌 뒤 촌장이 노파로 · 경비병이 기사로 섰다(같은 PR 안의 회귀) | 생김새 낱말의 나이(«노인»)를 역할에도 덮어썼다 | 생김새 글(`looks`)이 짚은 칩만 «바란 칩» 이다. 역할은 계열 밖 칩을 찾을 때만 · 나이 «노인» 은 제 계열에 노인 칩이 없을 때만 밖에서 찾는다 |
| 명세 은행: r5a-river 의 «강변 들판» 맵이 사라졌다 · 쉼터 결정이 사라졌다 · 보스 앞 회복 줄이 «반복» 관문 항목 · 길 맞춤 적 사본이 «묻지 않은 변경» · 농부가 rtp 맵에 doll 칩으로 섰다 | 경로 짓기(`build_blueprint_path`)가 맵 없는 장소 단계를 앞 단계 맵으로 옮겨 끝맺음의 장소 짓기가 못 봤다 · `restBeforeBoss` 가 넣은 회복을 쉼터로 셌다 · 같은 글(`story/restLine.REST_LINE`)이 보스마다 들어간다 · `enemy_path_*` 는 끝맺음이 다시 만든다 · 생김새로 바꾸는 마지막 단계가 계열을 보지 않았다 | 경로 짓기 앞에 청사진의 맵 없는 장소를 먼저 짓는다(`session.buildPlaces`) · `mapHasFullRecovery` 는 REST_LINE 페이지를 빼고 센다 · 장면 반복 검사는 REST_LINE 을 건너뛴다 · 묻지 않은 변경은 `enemy_path_*`/`skill_path_*` 를 건너뛴다 · 생김새 대체도 이 맵 계열이거나 글이 이름으로 부른 칩만 |

남은 벽(이번에 건드리지 않았다): 몬스터 수집 전용 칩 묶음(Scarloxy 주민 · 트레이너 — 경찰관 칩이 여기 있다)은 몬스터 수집 게임 밖에서 못 쓴다. 보스끼리의 세기 순서(마지막 보스가 앞 보스보다 가볍지 않게)는 길 전투 맞추기가 보지 않는다.

## 가구 뒤의 바닥과 포구 지형을 결과에 알린다 (확인 빌드 r8)

- `stamp_object` 는 찍기 전후에 기물 둘레의 접근 경로를 타일 통행 규칙으로 비교한다. 작은 바닥 구역이 더 넓은 바닥과 끊어지면 찍기는 성공하고, 결과에 고립된 칸 좌표가 실린다. r8 에서는 여관 짐과 묘지 관으로 이 문제가 생겼다.
- `make_place` 의 포구 지형 미리보기와 완성 결과에는 하구 제한이 실린다. 해안 빌더는 바닷가와 만을 그리고, 바다로 흘러드는 강이나 완성된 마을의 해안 재시공은 지원하지 않는다.

## 요청 의도 — 모델이 선언하고, 낱말로 가르지 않는다 (2026-11-30, 하네스 걷기 §10 1번)

2026-11-11(리팩토링 B1)부터 요청 한 줄은 `src/ai/v2/request/intent.ts` 가 **한 번** 분류해 기록 하나로 남기고, 다른 곳은 그 기록만 읽는다.
2026-11-30 사용자 결정으로 그 분류를 요청 낱말 표(201개 넘는 정규식)로 내리지 않는다 — **모델이 첫 호출 `declare_turn` 으로 선언**하고, 의도는 그 선언과 프로젝트 상태만 읽는다.
낱말 판정으로 돌아가는 길(fallback)은 없다. 선언이 없으면 고정된 결정적 기본이다: `scope edit`, 나머지 false, 작은 공통 도구 + `load_tools`.

| 무엇 | 어디 |
|---|---|
| 선언 `TurnDeclaration` | `request/declaration.ts` — `scope`(question · audio · wholeGame · continue · place · edit, 필수) · `oneRoom` · `manyMaps` · `audio`(music·sound·both) · `encounters` · `foes` · `boss` · `topics`(게임 카드 줄 주제, `GAME_TOPICS`) · `kits`(도구 묶음 id, `TOOL_KITS`) · `jobs`(people·logic·move·sell). 글마다 한 턴의 선언을 적어 두고(`declareTurn`) 턴 시작에 지운다(`clearTurnDeclaration`, `turn/context.ts`) |
| 선언만 본 분류 `readRequest(task)` → `RequestText` | 범위·`write`(question 이 아니면)·`continuation`·`placeBuild`·`makeGame`·`oneRoom`·`audio`·`combat`·`puzzle`(codeLock·lockDoor·gates·hidePush 주제)·`ending`·`tools`(`declaredToolGroups`)·`topics`·`job`·`smallTools`. `why` 는 «declared by the model» 또는 «not declared — fixed default (edit)» |
| 프로젝트까지 본 분류 `classifyRequest(task, project)` → `RequestIntent` | 위 + `wholeGame`(wholeGame 이거나, continue 가 청사진 있는 프로젝트를 잇는다) · `fresh` · `editOnly` |
| 옛 이름으로 읽기 `request/readers.ts` | `wantsWholeGame` `buildsWholeGame` `leanPromptFor` `isWriteRequest` `audioOnly` `musicOnly` … — 모두 선언을 읽는다 |
| 선언 도구 `declare_turn` | `turn/declare.ts`. 늘 처음부터 실리고 첫 호출로 강제된다(`beforeFirstPrompt`; 선택 영역 직행 턴은 기본으로 바로 시공). 받으면 ① 선언을 적고 ② 그 선언으로 처음 목록을 다시 재 빠진 도구를 `load_tools` 와 같은 길로 싣고 ③ 선언으로 새로 든 지식 카드(`knowledgeCards` 전후 차이)를 결과로 돌려주고(하네스 걷기 3.5) ④ continue 면 앞 실행의 열린 할 일을 되살리고 ⑤ 게임 하나면 할 일 고리(todo init)로 넘어가라고 이른다 |
| 실행 기록 | 턴 시작 `v2.request.intent`(선언 전 — `undeclared`), 선언 뒤 `v2.request.declared`(선언·카드 수·되살림) |

상태가 정하는 것(낱말이 아니다):

1. **빈 프로젝트는 첫 장소를 짓는 차림으로 시작한다(하네스 걷기 §11).** `fresh`(이벤트·엔딩 없음)에서 선언 전에는 `editOnly` 가 false — 장소 카드와 `make_place` 등 짓기 동사가 턴 시작의 지시문·처음 목록에 실린다. 모델이 edit·question·audio 를 선언하면 그 선언을 따른다(빈 시작 맵에 세이브 포인트 하나는 고치기).
2. **이어 하기는 선언이다.** 「계속」을 낱말로 알아보지 않는다. 앞 실행이 열린 할 일을 남겼으면 지시문에 «[Unfinished list from the previous run] … declare scope continue» 한 줄이 실리고, 모델이 continue 를 선언하면 그 목록이 돌아온다(`turn/context.ts restorePrior`).
3. **도구는 선언 전에 다 지어진다.** 턴 시작에 v2 동사 전부와 v2 도구 묶음 전부(`v2ToolPool`)를 같은 감싸개로 짓고(`tools/verbs.ts`), 처음 싣는 것만 노출 단계가 고른다(`exposeV2Tools`). 선언이 바랄 때만 처음부터 싣는 동사: `make_game` `add_boss_encounter` `add_ending_scene` `author_puzzle_chain` `generate_art` `read_specs`(`DECLARED_VERBS`). 할 일 도구도 늘 지어지고, 직행으로 시작하는 턴에는 처음 목록에서 빠졌다가 게임 하나 선언에 실린다.
4. **쓰기 요청·직행 턴은 부를 때마다 읽는다** — `turn.writeRequest()`·`direct()` 가 선언 뒤 바뀐다(질문 선언이면 «아무것도 안 바뀜» 재촉이 없다).
5. **검토자의 소리만 문구(6.11)** 는 선언의 `scope audio` 를 읽는다.

**요청 낱말 표를 지웠다 (2026-12-01, 하네스 걷기 §10 1번 3부).** 선언이 들어선 뒤 아무도 읽지 않던 `request/` 의 낱말 상수와 판정 함수 약 70개를 지웠다 — `audio.ts`(음악·효과음 낱말과 `audioAsk` — 이제 `AudioAsk` 모양만 남고 값은 선언의 `audio` 에서 온다), `topics.ts TOPIC_WORDS`·`gameTopics`, `toolGroups.ts` 묶음마다의 `words`, `scope.ts`·`asks.ts`·`combat.ts`·`place.ts`·`genre.ts` 의 쓰이지 않던 단어 상수(`LINK_MAPS_WORDS` `ENDING_WORK_WORDS` `QUEST_WORDS` `STATE_WORDS` `HORROR_WORDS` `BATTLE_TOOL_WORDS` …), `text.ts maskNames`·`clauses`. 아래 옛 절에 나오는 이 이름들은 그때의 기록이다. 아직 남은 낱말(다음 PR — §10 5–7·9번): 장르·세계 표(`genre.ts` `world.ts`, 청사진 칸으로), `place.ts` 던전 쪽·작은 방, `scope.ts asksToContinue`·`isEscapeBlueprint`, 요청 뼈대(`loop/requestSkeleton.ts`).

증거(모델 없음): 시험 aiV2TurnDeclaration 계약 — 선언 없음 → edit 기본, 선언별 범위·도구 묶음·카드, 빈 프로젝트 → 장소 짓기, continue → 할 일 되살림.

**판정의 낱말 표를 데이터로 (2026-11-30, 하네스 걷기 §10 4번 2부 — AUDIT 6.6–6.10).** 끝맺음·게임 검사가 요청·이름 글을 정규식으로 읽던 다섯 자리를 데이터 칸으로 바꿨다(낱말로 돌아가는 길은 없다).

| 자리 | 전 | 지금 |
|---|---|---|
| `judge/shipArtChecks` 타이틀·엔딩 그림 | `SETTING_WORDS`(눈·사막·바다 낱말)로 그림 설명 ↔ 요청 글 대조 | 지움 — 그림 ↔ 이야기는 화면 검수가 본다. 남은 것은 `endingsOnDefaultTitleArt`(그림 없는 엔딩 × 편집기 기본 타이틀 그림) |
| `judge/shipArtChecks.titleMismatch` | `request/title.ts` 가 요청의 「」 제목을 캤다 | 청사진 `title` 이 있는데 타이틀이 아직 자리표시(`isPlaceholderTitle`)일 때만. `request/title.ts` 지움 |
| `judge/lookChecks.pristineFantasyHero` | 요청·제목의 현대·연애·공포/용사·모험 낱말 | 현대 칩셋 맵(칩셋 family·id)이 있을 때만 |
| `judge/enemyChecks` 보스 | `BOSS_WORDS`(보스·마왕·드래곤… 이름) | 적 레코드 `role:"boss"`(`upsert_enemy{role:"boss"}` 가 남기고 `normal` 이 지운다) · `collapseEffect:"bossSink"` · `hideHp` |
| `judge/puzzleChecks.lockOf` 잠긴 문 | 첫 페이지 대사의 «잠겨…» 낱말 | 조건 없는 페이지에 이동이 없고, 뒤의 아이템·스위치 조건 페이지가 이동하거나(priority same → 아님) 지나가게 한다 — `lock_door` 가 짓는 모양 |
| `judge/todoCheckFacts.mapKinds` 장소 종류 | 맵 이름 낱말(`KIND_WORDS`) | 칩셋 id(cave·dungeon·interior 계열)와 기후 `indoor` 만. 종류는 모델이 `check.placeKind` 로 적는다 |

검토자 문구(`judge/advisor.scopeAdviceToRequest` 의 `audioOnly`/`musicOnly`, AUDIT 6.11)는 낱말 정규식이 아니라 요청 분류 기록(`readRequest`)을 읽는다 — 분류 자체를 모델 선언으로 바꾸는 §10 1번(2.1)과 함께 옮긴다.

## 지시문·도구 예산 — 작은 일에는 그 일의 카드와 도구만 (2026-11-11, 리팩토링 B1 뒤)

구조 재점검(2026-11-11) 실측: 빈 프로젝트에서 「이 맵에 상점 주인 한 명 세워 줘」 한 줄에 지시문 63,679자와 도구 43개(97,272자)가 실렸고 첫 도구가 `write_blueprint` 였다.
「상점」이 실내 낱말이라 실내 칩셋 목록 1.6만 자가, 「게임 낱말」이 하나라도 걸리면 게임 카드 전부와 「Fallen-Star-style jobs」 16줄이 실렸다.
이제 지시문과 처음 싣는 도구는 요청 의도(`request/intent.ts`)에서 나온다.

| 요청 | 지시문 | 처음 싣는 도구 |
|---|---|---|
| 게임 하나(`wholeGame`) | 전과 같다 — 장소 카드 전부 + 게임 카드 전부 + 청사진 카드 | 전과 같다(+ `furnish_outdoor_area`) |
| 장소 하나(`place`) | 장소 카드 전부 + 게임 카드는 **늘 싣는 줄과 요청이 말한 주제의 줄만** | 전과 같다 |
| 작은 일(고치기·질문·소리·게임 하나를 잇지 않는 이어 하기) | 핵심 지시 + 그 일의 카드만: 사람을 세우면 People, 사건·대사를 짜면 Events, 옮기기·지우기·질문이면 둘 다 없음. 장소 카드는 색인 한 줄(`read_specs`) | `request/topics.ts` `smallJobTools` — 늘 싣는 13개(놓기·옮기기·지우기·읽기·`ask_user`·`read_specs`) → 사건 쓰기(`upsert_event`) → 주제가 부른 것 → 사람 2개 → 나머지 사건 3개 순. **19개 + `load_tools`** 와 글자 상한(`toolExposure.ts` `SMALL_TOOL_CHARS` 34,000자 + `load_tools`)을 넘기면 뒤가 필요할 때로 밀린다 |

- **주제**(`request/topics.ts` `TOPIC_WORDS` + 전투 판정, 31개): 게임 카드(`prompt/gameCard.ts` `GAME_LINES`)의 줄마다 주제 표지가 붙었다 — `core`(늘) · `items` · `equipment` · `battle` · `gates` · `weather` · `snow` · `forest` … 작은 일과 장소 하나에는 `core` 와 걸린 주제의 줄만 싣는다. 「Fallen-Star-style jobs」 머리줄은 그 아래 줄이 하나라도 실릴 때만 붙는다.
- **작은 일은 빈 프로젝트에서도 작은 일이다.** 전에는 빈 프로젝트의 모든 요청이 장소 카드 전부를 받았다. 이제 시킨 일이 분명하면(`…세워 줘`·`옮겨 줘`) 작은 일이고, 시킨 일 없이 묘사만 온 글(「폐업 직전 태엽 장난감 가게」 — `scope.bareDescription`)과 빈 프로젝트의 「계속」만 첫 장소를 짓는 시작으로 본다.
- **필요할 때 싣는 것**: `write_blueprint` `build_blueprint_path` `make_place` `edit_place` `review_layout` 와 오프닝 도구는(`set_project_settings` 는 제목을 말한 요청에만 싣는다 — 아래 「작은 일의 처음 싣는 도구」) 작은 일에 처음부터 싣지 않는다. 이름은 `load_tools` 설명에 뜨고, 이름으로 부르면 그 자리에서 실린다(있는 도구는 그대로다 — 싣는 때만 바뀌었다). 엔딩·전투·상자·이어 주기처럼 요청이 주제를 말하면 그 도구(`define_ending`·`upsert_troop`·`place_chest`·`create_transfer_pair`…)는 처음부터 실린다.
- **실내 칩셋 목록**(약 1.6만 자)은 지금 맵(없으면 시작 맵)이 손 도트 실내일 때만 지시문에 실린다(2026-11-30, 하네스 걷기 §10 3번 — 전에는 `INTERIOR_WORDS` 실내 낱말로 실었다). 그 밖에는 모델이 `read_specs{names:["interior"]}` 로 읽거나, 배치 없이 부른 실내 `make_place` 가 돌려보낼 때 한 번 준다(`verbs/place.ts`). 모델이 읽은 목록의 칩셋(지시문 또는 read_specs)은 `tools/context.ts` `shownCardTileset` 이 기억하고, 다른 칩셋의 마을을 지으면 그 마을의 실내 목록을 마을 결과에 붙인다.
- **낱말로 싣던 카드는 없다**(2026-11-30, `prompt/systemPrompt.ts conditionalCards`): 몬스터 마을 카드는 지금 맵이 몬스터 칩셋일 때만 싣고, 아니면 `make_place style:"monster"` 첫 호출에 화풍 관문(`styleGate`)이 준다. 두 선택 대화 장면 카드는 연애 계약이 있을 때만 싣고, 아니면 `read_specs{names:["scene"]}`. 월드맵 개념 전체는 월드맵이 있는 프로젝트에만 싣고, 아니면 한 줄(`WORLD_MAP_LINE`)이 `read_specs{names:["world_map"]}` 을 가리킨다. `read_specs` 는 이제 작은 일뿐 아니라 모든 턴에 실린다(전에는 lean 지시문에서만). `MONSTER_WORDS`(세계 고르기용, §10 3.6 남음)를 뺀 `CHOICE_SCENE_WORDS`·`WORLD_MAP_WORDS`·`INTERIOR_WORDS` 는 지웠다.
- **장소에 문을 내는 말은 장소 짓기가 아니다**(`place.ts` `NOT_THE_PLACE`): 「족장의 긴 집에 뒷문을 하나 만들어 줘」는 고치기다 — 전에는 장소 짓기로 갈려 도구 44개·10만 자가 실렸다.
- **휑한 야외 채우기**: 「빈 곳에」「빈 눈밭에 나무랑 바위를 놓아 줘」「허전해」「꾸며 줘」(`toolGroups.DRESS_WORDS`)면 `find_empty_ground` · `furnish_outdoor_area` · `list_spatial_designs` · `stamp_object` 와 `DRESS_CARD` 한 줄을 싣는다. `furnish_outdoor_area` 는 게임 도구 묶음과 처음 싣는 목록(`V2_UP_FRONT`)에도 들었다.

서로 어긋나던 지시를 맞췄다:

| 전 | 지금 |
|---|---|
| 핵심 «좌표를 지어내지 말고 비평가가 준 좌표만» ↔ 지형 카드 «rect·x,y 를 넘겨라» | 핵심: «x,y 나 rect 가 필요한 도구에는 도구 결과나 비평가가 준 칸만». 지형 카드: «rect·x,y 는 읽은 것에서만» |
| 핵심 «비슷한 물건으로 몰래 바꾸지 말고 draw_object» ↔ 게임 카드 «가장 비슷한 물건을 써라, draw_object 카드에서 멈추지 마라» | 게임 카드: «draw_object 먼저(핵심 규칙), 아이템·대사·스위치는 그대로 짓는다. 그리기가 실패했을 때만 가장 가까운 물건에 조사 이벤트를 붙이고 보고에 적는다» |
| 게임 카드가 숨긴 도구 `place_npc` 로 사람을 세우라고 함 | `add_people (a new NPC)` |
| 게임 카드 «좌표가 꼭 필요하면 find_empty_ground» (옮길 때도 좌표를 찾음) | «옮기기는 `move_event{eventId, dx,dy \| where}`(칸을 돌려준다). x,y 가 필요한 도구(상자·레버)만 find_empty_ground» |

증거(모델 없음):

- aiV2PromptBudget 계약 — 작은 일 10개 × (빈 프로젝트, 이벤트 하나)의 지시문 상한(상점 주인 ≤ 15,000자 · 옮기기 ≤ 12,000자 …), 처음 싣는 도구 ≤ 20개·≤ 40,000자, 무거운 도구가 처음 목록에 없음, 게임 하나 지시문이 main 보다 늘지 않음(#4556 뒤 main 35,491 · 67,349자, 이 조각 35,369 · 67,227자), 지시가 서로 어긋나지 않음.
- 실측(빈 프로젝트, 전 → 지금): 상점 주인 63,679자·43개 → 14,114자·18개(16,836자) · NPC 옮기기 47,151자·43개 → 7,093자·14개(14,776자) · 대사 고치기 47,151 → 11,924자·18개 · 전투 하나 47,151자·48개 → 12,837자·20개 · 「뭐가 부족한지 알려 줘」 47,151 → 7,093자.
- 작은 일 하네스 30건(`harness-data/assistant-capability/small-jobs.json`)을 모델 없이 분류·노출해 본 값: 작은 일로 간 29건 모두 도구 ≤ 20개·≤ 38,380자, 지시문 6,449~15,199자. 만든 게임 픽스처 16건 가운데 게임 하나로 본 것 0건(출하 검사 항목 0). 「게임 제목을 '별의 노래'로 바꿔 줘」에 `set_title_screen`, 「마을 빈 곳에 나무를 몇 그루 심어 줘」에 `place_object`·`stamp_object`·`find_empty_ground`·`furnish_outdoor_area` 가 처음부터 실린다. 남은 것: 「…들판에서 마을로 돌아오는 길도 만들어 줘」(두 맵 잇기)는 장소 짓기로 간다(없는 들판을 지어야 할 수 있어 그대로 뒀다).
- `golden.mts --diff`(B1 기준): 게임 하나 요청은 지시문 −122자(핵심 지시 −2 · 게임 카드 −120), 도구 +1(`furnish_outdoor_area`). 장소 하나는 게임 카드가 줄었다(「여관 1층」 63,598 → 48,908). 늘어난 지시문은 「광장 빈 곳에 나무랑 벤치」 하나(+366자, `DRESS_CARD`).

남은 것(다른 줄기 파일): `tools/context.ts` 의 `specShown("people")` 은 지시문에 People 카드가 이미 실린 턴(`classifyRequest(…).job.people`)에도 거짓이라 첫 `add_people` 이 카드를 한 번 더 돌려준다. `tools/verbs/place.ts` 의 실내 목록 판정은 지시문과 다른 식(낱말 또는 지금 맵의 칩셋)을 쓴다 — 한 읽기로 모으면 실내 맵에서 마을·숲을 짓는 요청의 목록 1.6만 자도 뺄 수 있다.

## 작은 일의 처음 싣는 도구 — 불린 것만 남긴다 (2026-11-11, Terra 작은 일 30건 실측)

Terra 다시 재기(main 84a7fa331a, `assistant-fable-runs/smalljobs/after-84a7fa331a`)에서 작은 일 열 건이 도구 21개를 처음부터 받았다 — 고른 19개 + `load_tools` + 실행기가 더하는 `todo`.
30건의 부른 기록(`trace[].name`)과 처음 실린 목록(`toolsOfferedNames`)을 견주니 고른 것이 어긋나 있었다.

| 처음 실렸지만 한 번도 안 불림 (실린 일 수) | 안 실려서 `load_tools` 로 불러 씀 (쓴 일 수 / 실린 일 수) |
|---|---|
| `ask_user` 30 · `place_object` 28 · `restore_event` 28 · `remove_event` 27 · `declare_story_flag` 13 · `list_endings` 4 · `upsert_actor` 3 | `run_scene_test` 14/10 · `find_empty_ground` 8/3 · `get_database_records` 10/10(넷은 나중에) · `upsert_item` 2/0 · `set_project_settings` · `set_map_properties` · `replace_text_in_project` · `list_map_locations` 3/0 |

그래서 (`request/topics.ts` `smallJobTools`):

- **상한 18개** — `load_tools` 와 `todo` 를 더해 20개.
- **늘 싣는 것 9개**: `inspect` `find_events` `get_event` `patch_event_page` `move_event` `add_event` `add_people` `read_specs` `ask_user`.
- **옮기기·지우기 낱말이 있을 때만**: `move_object` `remove_event` `restore_event` `place_object`.
- **사건을 짤 때**: `upsert_event` `run_scene_test` 가 주제 도구보다 먼저, `add_event_page` 는 자리가 남을 때. `declare_story_flag` 는 필요할 때.
- **주제 도구를 쓴 대로**: 아이템·열쇠 → `get_database_records` `upsert_item` · 상자 → `place_chest` `find_empty_ground` · 조사 → `place_examine_hotspots` `list_spatial_designs` `stamp_object` `find_empty_ground` · 맵 잇기 → `create_transfer_pair` `list_map_locations` · 전투 → `upsert_troop` `simulate_battle` `get_database_records` · 이름 → `set_map_properties` `replace_text_in_project` `upsert_actor` · 제목 → `set_title_screen` `set_project_settings`.
- **`set_shop_stock` 은 사고팔기를 말할 때만**(`JobFacets.sells`) — 「100골드를 얻게」「주워 가게 해 줘」는 상점이 아니다(「가게 하나」는 상점이다).
- **말한 소리의 도구는 주제 도구보다 먼저.** 「엔딩 크레딧 음악 넣고 크레딧에 내 이름도 넣어 줘」에서 곡 찾기·걸기(`store_find_music` `set_game_audio`)가 글자 상한에 밀리지 않는다.
- **`ask_user` 는 늘 싣는다.** 30건에서 한 번도 불리지 않았지만 「크레딧에 내 이름도 넣어 줘」처럼 물어야 풀리는 일에서 글자 상한에 밀리지 않게 늘 싣는 묶음에 둔다.

증거(모델 없음 — Terra 30건의 요청을 이 트리에 넣어 처음 싣는 목록을 뽑고 그 실행이 부른 도구와 견줌, 픽스처는 하네스의 `buildFixture` 그대로):

| | 전 | 후 |
|---|---|---|
| 처음 실린 도구 합(30건, `todo` 포함) | 573 | 498 |
| 20개를 넘는 작은 일 | 10 | 0 (가장 많은 것 20) |
| 부른 도구 159개 가운데 처음부터 실려 있던 것 | 128 | 147 |
| 실렸지만 안 불린 것 | 387 | 293 |

`golden.mts --diff`: 153줄 가운데 92줄(작은 일 줄 전부)의 처음 싣는 목록이 바뀌었고 지시문은 한 줄도 안 바뀌었다. 처음 싣는 도구는 `load_tools` 포함 최대 20 → 18개. aiV2PromptBudget 계약 가 19개(＋`todo` = 20) 상한과 위 규칙을 못박는다.

## 게임 낱말이 없는 작은 일도 이벤트를 찾고 옮긴다 (2026-11-11)

v1 도구 묶음(`find_events` `get_event` `patch_event_page` `move_event` …)은 요청 글에 게임 낱말이 있을 때만 만들어졌다(`tools/verbs.ts` 가 `intent.tools.game` 을 본다).
그래서 낱말이 안 맞은 작은 일 — 「촌장이 "배경 음악이 참 좋지?"라고 말하게 해 줘」(대사는 가려진다), 「썸네일 그림 하나 골라 줘」, 게임 하나를 잇지 않는 «계속» —
은 처음 싣는 도구가 6개(`inspect` `add_event` `add_people` `read_specs` `ask_user` `load_tools`)였고, 이벤트를 찾거나 옮기는 도구는 이름으로 불러도 없었다.
꾸미기 요청(「광장 빈 곳에 나무랑 벤치 좀 놓아 줘」)도 채우기 도구만 받고 `move_event` 는 없었다.

이제 **지은 것을 고치는 작은 일**(`editOnly` 이고 소리만 바라는 요청이 아닌 것)은 게임 낱말이 없어도 게임 도구 묶음을 받는다 — `request/intent.ts` `classifyRequest` 가
프로젝트를 보고 정하고 `matchToolGroups(…, { editsBuilt: true })` 로 묶음을 다시 읽는다. 처음 싣는 것은 `smallJobTools` 가 고른 것뿐이고(늘 싣는 9개 + 그 일의 도구),
나머지는 `load_tools` 로 닿는다. 지시문에는 게임 카드의 늘 싣는 줄(2,617자)이 붙는다.

그대로인 것: 장소를 짓는 요청(「작은 마을 하나 만들어 줘」 — 동사 20개), 빈 프로젝트의 «계속»(짓는 길), 소리만 바라는 요청(소리 묶음 8개).
글만 보는 읽기 함수(`wantsGameTools(task)` · `v2ExtraToolNames(task)`)의 답도 그대로다 — 프로젝트를 같이 본 기록(`classifyRequest`)만 넓어진다.

남은 것: 장소를 짓는 요청에 게임 낱말이 없으면 여전히 `move_event`·`find_events` 가 만들어지지 않는다. 그 길에는 `load_tools` 도 없다 — 풀려면 `tools/verbs.ts` 의
도구 만들기 조건(`gameTools || wantsMusicTools || wantsTerrainTools || wantsStoreTools`)과 `tools/toolExposure.ts` 의 «게임 요청만 나중에 싣기» 를 같이 고쳐야 한다(요청 줄기 밖).

## 이미 있는 맵 둘을 잇기만 하는 요청은 작은 일이다 (2026-11-11)

Terra 작은 일 `door-roundtrip-starter` — 「잿불 마을 동쪽 끝에서 동쪽 들판으로 넘어갈 수 있게 해 줘. 들판에서 마을로 돌아오는 길도 만들어 줘」 — 는 장소 짓기로 갈려
도구 47개(+`todo`)·장소 카드가 실렸다. 까닭: 「**마을**로 돌아오는 길도 **만들어**」 가 장소 짓기 낱말(`PLACE_BUILD_WORDS` — 장소 이름 뒤 열두 글자 안의 짓기 동사)에 맞는다.
글만으로는 「마을을 만들어 줘」와 가를 수 없다 — 두 맵이 이미 있다는 것은 프로젝트가 안다.

그래서 `classifyRequest` 가 장소 짓기로 읽힌 글을 프로젝트와 한 번 더 본다(`request/scope.ts` `linkedExistingMaps`):

- 글에 **있는 맵 이름이 둘 이상** 나오고(띄어쓰기 무시, 두 글자 이상, 긴 이름부터 맞춘다),
- **잇는 낱말**이 있고(`LINK_MAPS_WORDS` — 넘어갈·오갈·드나들·돌아오는 길·이어 줘·연결·통하게),
- **새 장소·다시 짓기를 말하지 않고**(새·새로운·다시 지어·넓혀·키워·하나 더),
- 그 맵들을 가리키는 낱말(이름의 조각 — 「마을」「들판」)을 빼면 **장소 짓기 낱말이 남지 않으면**(「… 사이에 숲길 맵을 하나 만들어서 이어 줘」는 «맵 … 만들어» 가 남아 장소 짓기 그대로)

범위는 `edit` 이다(까닭 글 `links maps that already exist (2 named) — nothing to build`). 같은 글이라도 들판이 없는 프로젝트에서는 그대로 `place` 다 — 기억 열쇠에 맞은 맵 이름을 넣는다.

같이 고친 낱말(이 일의 도구 목록을 흐리던 것):

- 맵 잇기 주제(`topics.ts` `maps`)가 `LINK_MAPS_WORDS` 를 같이 본다 — `create_transfer_pair` `list_map_locations` 가 처음부터 실린다.
- 「동쪽 **끝에**서」「맨 끝에」의 끝은 자리다 — 엔딩 낱말(`ENDING_WORK_WORDS`)에서 뺀다(「끝에 가서 …」는 그대로 엔딩).
- 「시장으로 **가게** 해 줘」「동굴로 가게 이어 줘」의 가게는 상점이 아니다(`SHOP_NOUN`) — 아이템 주제와 `upsert_item` 을 끌어오지 않는다. 「가게 하나」는 상점이다.

증거(모델 없음, 하네스의 진짜 starter 픽스처): `scope=place · 도구 47개 · 115,849자 · 지시문 34,733자` → `scope=edit · 도구 12개 · 16,181자 · 지시문 13,790자`,
처음 싣는 목록에 `create_transfer_pair` `list_map_locations`. `golden.mts` 는 두 맵짜리 상태의 요청 둘(잇기 / 「새 마을을 만들고 … 이어 줘」)을 더 찍는다(153 → 155줄).

## 게임 하나 요청의 처음 목록 — 짓는 턴과 고치는 턴 (2026-11-12, Haiku 게임 다섯 판 실측)

작은 일의 상한(20개·4만 자)은 게임 하나 요청에는 걸리지 않는다. Haiku 게임 r1v-fun(Claude Code 고리)의 중계 기록: **도구 정의 56개·12.3만 자가 모델 요청 272건에 매번** 실렸다(시스템 글 5.5만 자와 함께 고정 접두부). 잇는 턴은 58개·12.6만 자.
같은 기록과 r1h 네 판(합 15턴 — 짓는 턴 5 · 잇는 턴 10)의 호출을 세니: 12개(2.3만 자)는 한 번도 안 불렸고, 큰 넷(`edit_place` 1.7만 · `make_place` 1.1만 · `upsert_event` 1.0만 · `set_opening` 0.5만)은 판의 절반 이하에서만 불렸다. 잇는 턴에서는 실린 글자의 81~92% 가 그 턴에 한 번도 안 불린 도구였다.

그래서 `toolExposure.ts` 가 게임 하나 요청(`intent.wholeGame`)을 **프로젝트 상태로** 둘로 가른다(요청 글의 낱말이 아니다):

| 턴 | 가르는 것 | 처음부터 | 뒤로(`load_tools`) |
|---|---|---|---|
| 짓는 턴 | 청사진이 없거나, 단계 가운데 지은 이벤트(`GameBlueprintStep.built`)가 안 적힌 것이 있다 | 지금 규칙 그대로 + `list_endings` | `WHOLE_GAME_LATER` 16개 — 안 불린 12 + `edit_place` `make_place` `upsert_event` `set_opening` |
| 고치는 턴 | 청사진의 단계가 다 `built` | `WHOLE_GAME_REPAIR` 24개만 — 읽기 · 돌려 보기 · 이벤트와 목표 고치기 · 엔딩 · 소품 | 나머지 전부(청사진 · 장소 · 사람 · 사건을 짓는 동사 포함) |

- 같은 저장본으로 다시 만든 목록(모델 없음, genre-tools/cliListFinal.mts — 두 체크아웃의 실제 노출 코드): 짓는 턴 56개·12.4만 자 → **41개·6.2만 자**(구성기 세계 48개·9.0만 → 37개·5.4만), 고치는 턴 58개·12.7만 자 → **26개·4.0만 자**.
- 기록된 호출 순서를 얹어 잰 «도구 정의 글자 × 호출»(뒤로 돌린 도구는 실은 순간부터 기록에 남아 매 호출 다시 읽힌다고 센다): 짓는 턴 5개 −33%, 잇는 턴 10개 −51%. 한 턴에 `load_tools` 로 싣는 도구는 가운데값 4 → 5(짓는 턴) · 4 → 6(잇는 턴).
- 뒤로 돌린 v2 동사는 `load_tools` 설명의 앞쪽 목록(이름 — 한 줄 뜻)에 든다. 장소 하나를 짓는 요청(게임 하나가 아닌 것)은 그대로 `make_place` · `edit_place` 를 처음부터 받는다.
- **모르는 것:** 기록은 그 도구들이 보이는 채로 찍혔다. 숨기면 고치는 동사를 덜 부를 수 있다 — 모델 판(같은 요청의 Haiku 게임 하나)으로만 알 수 있고 이 변경은 그것을 재지 않았다.

**`call_tool` 로 부른 도구의 인자 모양 거절은 그 도구의 매개변수를 싣는다.** 같은 15턴에서 목록 밖 쓰기 도구의 실패는 41/141(29%)로 목록 안(34/431, 7.9%)의 네 배였다. 41건을 가르면:

| 까닭 | 건수 | 이 변경 |
|---|---|---|
| 인자 모양(`set_map_properties` 15 — `bgm` 에 낱말 · `create_quest` 2 · `place_door` 1) | 18 | 17건은 실행기의 검증 거절이다 — 이제 거절 글이 매개변수를 싣는다. 8건은 그 턴에 그 도구를 `load_tools` 로 실은 적도 없었다(같은 인자로 8번 연달아 실패). 1건은 도구 안의 검사(`create_quest` 목표 칸)라 그대로다 |
| `place_door` — 참고문서 선행 읽기 규칙 14 · 재료 이름표 1 | 15 | 다른 일(읽기 관문) — 고치지 않았다 |
| `create_quest` — 퀘스트 내용 규칙(의뢰인과 목표 인물이 같음 3 · 프리셋과 다른 목표 구조 3) | 6 | 다른 일 — 고치지 않았다 |
| `place_examine_hotspots` 물건 이름을 못 찾음 1 · `rewrite_dialogue` 윤문 지침 먼저 읽기 1 | 2 | 다른 일 |

- 거절이 전에 준 것: 검증기의 오류 줄(「bgm: expected object or null, received string」, 허용 값은 안 적힌다)과 받은 인자, 두 번째부터 필수 칸만 채운 최소 예시(`{mapId:"…"}` — `bgm` 의 모양은 없다).
- 이제: 실행기가 인자 모양 거절을 형(`ArgShapeError`, `argRepair.ts`)으로 던지고, 로컬 CLI 고리가 `call_tool` 로 온 호출이면 그 도구의 매개변수(`V2ToolExposure.callSchema` — 검증하는 스키마와 같은 모양, 깊은 칸 설명과 한국어 칸 설명은 걷는다)를 거절 글 끝에 붙인다(`cliToolFreeze.ts callToolFailureText`). 연달아 틀리면 첫 번째와 세 번째에만 붙인다.
- `load_tools` 가 돌려주는 매개변수 글과 거절에 붙는 글은 검증하는 스키마와 모양이 같다 — 게임 하나 요청의 뒤로 돌린 도구 132개(짓는 턴) · 148개(고치는 턴)에서 다른 것 0개(genre-tools/loadSchemaCheck.mts, 제품의 `load_tools` 를 직접 불러 견준다). 고치기 전에도 0개였다. 다만 전에는 CLI 목록용 가볍게 하기(`compactCliToolList`)를 한 도구에 불러 만들었고 그 함수는 큰 반복 칸을 한국어 한 줄로 바꿀 수 있어서, 깊은 설명 걷기(`stripDeep`)만 쓰게 해 그 길을 없앴다.
- 기록된 18건을 지금 코드로 다시 넣으면(genre-tools/lazyFailReplay.mts): 17건이 같은 오류로 거절되고 18건 모두 거절에 붙을 매개변수 글이 있다(`set_map_properties` 5.4천 자 — `bgm:{mode: parent|none|custom, resourceId, fadeInMs}` 가 그 안에 있다).

테스트 aiV2WholeGameFirstList 계약. 측정 자료 `~/z-project/assistant-fable-runs/genre-tools/clilist/`.

## 작은 일은 그 일을 하는 도구에 늘 닿는다 — 풀·주제 줄·기록 이름 (2026-11-11, 작은 일 둘째 묶음)

둘째 묶음 35건(`harness-data/assistant-capability/small-jobs-2.json`)을 모델 없이 분류해 보니 다섯 문장이 게임 도구 묶음을 받지 못했다(`tools.game=false`, `extra=0`):
「이 맵에 세이브 포인트 하나 놓아 줘」「철 검의 공격력을 12로 낮춰 줘」「얼음의 파수꾼의 HP를 지금의 두 배로 늘려 줘」「얼음 동굴을 어둡게 해 줘」「… 해독초는 더 이상 팔지 않게 해 줘」.
게임 낱말 표에 문장을 하나씩 더하지 않고 세 겹으로 고쳤다(모두 `request/` 안).

1. **풀** — 지은 것을 고치는 작은 일은 낱말과 상관없이 게임 도구 풀 전부에 `load_tools` 로 닿는다(위 「게임 낱말이 없는 작은 일도 …」). 손 풀이가 부르는데 v2 어디에도 없던 넷을 풀에 넣었다
   (`toolGroups.ts` `V2_POOL_ONLY`): `set_session_start` · `duplicate_event` · `script_cutscene` · `place_battle_blocker`.
2. **주제 줄** — `topics.ts` `SMALL_BY_TOPIC` 에 그 일을 하는 도구를 한 줄씩: 저장(`place_savepoint` · `set_map_properties`) · 날씨/어둡기(`set_scene_mood`) · 시작(`set_start_position` · `set_session_start`) ·
   게임 오버(`set_game_over`) · 의뢰(`create_quest`) · 복제(`duplicate_event`) · 보스(`place_battle_blocker`) · 장비(`upsert_equipment`) · 적(`upsert_enemy`). 「팔지 않게」도 사고팔기다(`set_shop_stock`).
3. **기록 이름** — 낱말로는 무슨 기록인지 알 수 없는 글을 프로젝트의 기록 이름으로 안다(`recordTopicsNamed`): 글에 **아이템·장비·적 기록의 이름**이 나오면 그 주제를 더한다
   (띄어쓰기 무시 · 두 글자 이상 · 작은 일에서만). 「얼음의 파수꾼」은 적 기록이라 `upsert_enemy`, 「해독초」는 아이템이라 `upsert_item`. 기록을 고치는 주제면 `get_database_records` 를 주제 도구보다 먼저 싣는다.

싣는 차례는 `SMALL_BY_TOPIC` 의 줄 차례다: 작은 놓기·맵 도구(수백~2천 자) → 이름을 댄 기록을 고치는 도구(4천~8천 자) → 넓은 낱말로 맞는 무거운 도구.
글자 상한에서 큰 도구 하나가 작은 도구 여럿을 밀어내지 않게 한다(실측: 「'눈꽃 차'라는 새 아이템 … 가격은 30G」에서 `author_script` 가 `upsert_item` 을 밀어냈다).

증거(모델 없음, 하네스 `buildFixture` 그대로 — 35건 × 그 픽스처):

| | main (178f70ffa7) | 「있는 맵 둘 잇기」까지 | 후 |
|---|---|---|---|
| 손 풀이 도구 37개 — 처음부터 | 16 | 19 | 34 |
| 나중에(`load_tools`) | 11 | 13 | 3 |
| 닿지 않음 | 10 | 5 | 0 |
| 처음 싣는 수가 20을 넘는 일(`todo` 포함) | 3 | 0 | 0 (최대 19) |

아직 나중에 싣는 셋은 v2 에 다른 길이 처음부터 실려 있다: `random-encounter-starter` 의 `set_map_properties`(→ `set_encounter_table`), `enter-once-text-built`·`walk-up-greet-starter` 의 `script_cutscene`(→ `add_event`).
시험 `test/aiV2SmallJobReach.test.ts` 가 35건의 «닿는다 · 20개 안» 과 열다섯 건의 «처음부터» 를 못박는다.

## JRPG 가 아닌 게임의 장치 — 재고와 셋째 묶음 (2026-11-11)

추리·연애·공포·농장·몬스터 수집·퍼즐·액션·경제·여러 엔딩·생존 게임이 쓰는 장치마다 「런타임이 하는가 · 편집기 도구가 있는가 · v2 가 내놓는가 · 작은 일로 재는가」를
한 표로 적었다: **`openwiki/assistant-v2-genre-tools.md`**. 장치 56줄 가운데 내놓지 않은 도구(U) 29 · 싼 모델에게 넓거나 깨지기 쉬운 계약(W) 13 · 도구가 없는 것(N) 7 · 런타임에 없는 것(R) 3.
재는 묶음은 `small-jobs-3.json`(`--set 3`, 36가지 — `openwiki/harnesses/assistant-capability.md` 「셋째 묶음」). 모델 없이 본 출발점: 손 정답의 도구가 처음부터 다 실린 일 8 ·
나중에 닿는 일 14 · **v2 어디에도 없는 도구가 든 일 14**. 도구를 내놓거나 고치는 PR 은 그 표의 줄을 지우고 그 줄의 일로 전/후를 잰다.
같은 쪽 끝에 **고리 설계(제안 · 구현 전)** 가 있다 — 청사진이 한 줄 경로가 아닌 게임(쌓기 · 모으기 · 버티기 · 기르기 · 추리하기)을 장르 낱말 없이 말하는 법.

**둘째 수리(2026-11-12)** — 좁은 도구 넷 `set_npc_affection` · `set_present_reactions` · `set_time_limit` · `add_hud_gauge`(`src/editor/tools/genreDeviceTools.ts`): 기준선에서 27~36호출로 손 조립하던 호감 · 선물 · 고백 · 증거 내밀기 · 제한 시간 · 게이지를 한 호출로. 있던 대사는 그대로 두고 끼운다.
**첫 수리(2026-11-11)** — 그 쪽 「첫 수리」 절: 장치 도구 열다섯을 풀에 내놓고(`toolGroups.ts V2_GENRE_TOOLS`) 장치 주제(`topics.ts DEVICE_TOPICS`)가 맞으면 사건 쓰기(`upsert_event`)보다 먼저 싣는다.
셋째 묶음의 닿기: 처음부터 다 실린 일 8 → 27 · 없는 도구가 든 일 14 → 1(몬스터 잠금) · 작은 일로 갈린 일 33 → 36. 큰 하위 스키마 넷을 걷었다(`hide`: `make_chase_scene.onTouch` · `compile_puzzle.onSolve.beats` ·
`make_action_enemy` 의 둘 · `upsert_item.item.equipmentProfile` — 마지막 것이 main 에서 실패하던 `item-new-built` 닿기를 되돌린다, 상한 3.4만 자는 그대로).
장치 하나를 있는 맵에 더하는 요청(「마을 빈 땅에 밭을」「들판을 액션 전투 맵으로」)과 지은 프로젝트의 「…게임으로 만들어 줘」는 작은 일이다 — 장소 낱말이 «어디에»·«무엇이 되는지» 자리에만 오고 장치 주제가 맞을 때,
그리고 이벤트가 있는 프로젝트일 때만(`request/place.ts buildsPlaceBeyondWhere` · `scope.ts INTO_A_GAME` · `intent.ts`). 청사진 관문과 세계 고르기는 프로젝트를 같이 본 판정(`buildsWholeGame`)을 읽는다.

## 다양성 — 같은 요청이 같은 맵이 되지 않게 (2026-10-23)

`make_place` 가 처음 지을 때 명세에 무작위 `salt` 를 넣고, 고치기(`edit_place`)는 기록된 명세의 salt 를 물려받는다(모델은 쓰지 않는다).
빌더는 요청이 정하지 않은 결정만 salt 로 고른다: 마을(씨앗·땅 모양 terraces·숲 종류·맵 크기), 일본 거리·집(씨앗), 실내(배치 variant·씨앗 — 견본·장소 견본 고르기는 2026-10-29 부터 모델 설계로 대체, 아래 「방은 모델이 설계한다」),
던전(종류가 없는 「던전」은 종류도). 던전 짓기 도구 쪽은 덩이 배치에 퍼짐 세 갈래(뭉침·구불·넓게)와 1층 입구 계단/문을 씨앗으로 고른다(`layouts.ts` `layoutBlobOnce`, `dungeonTools.ts`).
여전히 고정인 것: 역전 상점가(지역 문법 station_plaza 가 씨앗을 안 탄다)·일본 집 예제 구성·컷신 무대 자리. 눈가림 「같아 보임」 점수와 빌더 표본은 보고서(`~/claude-viz/assistant-v2-report.html`) 다양성 절.
빌더 증명에서 같은 명세를 다른 salt 로: `SALT=<n> CHECKS=1 bun scripts/qa/assistant-v2/builders.mts <out> <case>`.

### 구성 문법 — 계획과 시공을 나눈다 (2026-11-23 map-variety)

오너: «결정론 빌더가 너무 뻔하게 똑같은 것만 짓는다». 설계 없이 지은 버들항 마을·숲·동굴(청사진 `build_places`, 설계를 안 쓴 `make_place`)은 요청이 달라도 한 꼴이었다:
마을은 사용자 글을 안 읽어 20개 요청 중 18개가 `river street 집 3채`(북쪽 단 띠·옆 강·탑집, 하나는 성벽), 둘만 `plaza`, 동굴·숲은 `layouts.ts` `layoutBlobOnce` 가 늘 남쪽 가운데 입구에 방 셋을 상자 면적이 가장 작게 뭉치고 32개 씨앗 중 허공이 가장 적은 판을 골라 같은 모양으로 모였다.

- `src/ai/v2/place/placeGrammar.ts`: 종류마다 문법 여럿 — 동굴 `lake`·`branch`·`corridor`·`descent`·`den`, 숲 `creek`·`clearing`·`cliff`·`trail`·`thicket`, 마을 `riverline`·`terraced`(낱말로만)·`plaza`·`crossroads`·`scatter`·`glade`.
  고르는 차례: `hints.grammar`(모델 계획) → 장소 이름 낱말 → 사용자 글 낱말(`spec.variety` 의 요청문, 의도 메모 뒤는 뺀다 — #4956) → 게임 열쇠·이름 해시. 매개변수(입구 쪽·좌우 뒤집기·자리 흔들기·마을 높은 자리)는 씨앗.
- 시공은 이미 있는 입력이다: 동굴·숲은 `dungeonDesign`(`designLayout.ts` 가 설계대로 판다, 1층·설계 없음·소굴 아님일 때만), 마을은 `author_beodeul_town` 손잡이(form·landform·water·woods·layout.exits, 명세 낱말이 정한 값이 이긴다). 모델이 `dungeonDesign`·`hints.layout` 을 주면 문법은 안 끈다.
- 생성물끼리 관문: 던전·마을 빌더의 씨앗 시험 루프가 시험판을 이 게임의 다른 맵과 `structureSimilarity`(카파)로 재서 `VARIETY_GATE`(0.6, 전 측정에서 한 꼴로 찍은 동굴 쌍의 가운데 값 근처) 이상이면 그 씨앗을 미루고, 모두 걸리면 코드가 고른 문법을 해 본 것을 빼고 두 번까지 바꾼다(모델이 준 계획·문법은 안 바꾼다). 바꾼 일은 요약 줄에 «구조가 «…» 와 너무 같아 문법을 a → b 로 바꿔 지었다». 판: `mapVariety.mts <out> --tag g --gate same`(이름 낱말이 같은 동굴 셋이 lake · lake→corridor · lake→corridor→descent 로 갈려 서로 0.40~0.45).
- 측정: `bun scripts/qa/assistant-v2/mapVariety.mts <out> --tag <t> [--only 0,1] | --merge <t> | --gate 1` — 요청 20개 × 마을·숲·동굴, 품질(빈 칸·소품/100칸·도달)과 종류별 20×20 행렬. 전/후 페이지 `~/claude-viz/map-variety.html`.
- 구조 유사도는 `structureSimilarity.ts`(칸을 길·물·막힘·땅으로 나눈 24×24 의 카파, 뒤집기 넷 중 최대). 전/후(요청 20개): 숲 0.606 → 0.331 · 동굴 0.644 → 0.419. 마을은 이 지표가 원래 낮다(0.121): 집·나무가 막힘 칸을 흩뜨려 구성(단 띠·강 자리·같은 집 그림)의 반복을 못 잰다 — 마을은 꼴 수와 그림으로 본다(전 20개 중 18개 `river street`).
- 마을의 코드 지형(기본)은 form·water·woods 를 거의 안 보고, 띠 지형(`terrainGen: "bands"`)은 남쪽 가로 강에 다리가 없으면 강 건너에 못 간다(도달 77%) — 그래서 띠 지형은 흩어진 마을(`scatter`)에만 쓴다.

## 첫 게임 변주 카드 — 같은 장르 요청이 같은 게임이 되지 않게 (2026-11-24, qa1124-ai-gen 항목 2)

**문제(오너 «회상 형 게임… 다 똑같은 것만 나온다 — 프롬프트에 injection 을 넣는 방법으로 다양화»).** 지시문 안에서 씨앗(프로젝트 열쇠)으로 바뀌는 것이 세계 카드 하나뿐이었고,
세계 고르기는 모험 낱말에만 열려 회상·추리·감동이 열쇠 100개 모두 «세계 없음»(마을 + 숨길)이었다.

**하는 일.** 순수 모듈 `src/ai/variation/` — `decks.ts`(장르 데크 6장: 회상·추리·감동·일상·공포·연애·모험(낱말 없는 모험 요청만)),
`pick.ts`(씨앗 = 프로젝트 열쇠 + 다시 만든 횟수 → 장소 3 · 사건 1 · 분위기 1 · 구조 1), `card.ts`(«[이 게임의 변주]» 카드 600자 안).

| 규칙 | 내용 |
|---|---|
| 사용자 말이 이긴다 | 사용자 글이 말한 축은 뽑지 않는다(분위기 = 계절·시간·날씨 낱말, 사건·구조 = 그 선택지의 낱말). 장소 낱말(«마을»·«학교»)이 후보와 맞으면 그 장소를 첫 장소로 고정한다. 사용자가 세계를 말했거나 열쇠 풀이 세계를 골랐으면(v2) 장소 축은 뽑지 않는다 — 장소는 그 세계 카드가 정한다 |
| 짓는 길 | 장소 후보는 전부 짓는 길이 있다 — `world`(세계 종류) · `interior`(방 낱말) · `house`(kr-modern 실내) · `street`(kr-modern 지구 id · jp-modern 지구 낱말) · `village`(테마) · `dungeon`(테마). `test/variationDecks.test.ts` 가 낱말마다 실제 코드의 표(WORLDS · INTERIOR_CARD · 시설 표 · `KR_DISTRICT_KINDS` · `DUNGEON_TYPES` · 마을 카드)에 있는지 본다 |
| 한 게임 = 한 세계 | 첫 장소가 세계에 묶인 후보면 나머지 둘도 같은 세계의 후보에서 뽑는다. 첫 장소는 바깥이어야 한다(실내는 건물 문에 달린다). 세계 후보는 몫 1, 그 밖 후보는 몫 2 |
| 세계 흐수 | v2: `request/world.ts gameVariation` — 사용자·열쇠 풀이 세계를 고르지 않았고 첫 장소가 세계에 묶여 있으면 `worldForRequest` 가 그 세계를 고른다(카드와 세계 카드가 같은 답) |
| 어디에 싣나 | v2: `prompt/systemPrompt.ts` — 게임 하나를 짓는 첫 턴(청사진 없음 · 빈 프로젝트 · 프로젝트 열쇠 있음)에 세계 카드 뒤에 영어 문장으로. v1: `piAgent/systemPrompt.ts` — `options.variation`(요청·열쇠)가 있고 카드가 있으면 카드 줄 + «새 야외·마을의 기본 칩셋…» 줄의 머리가 «이 게임은 카드의 첫 장소에서 시작» 로 바뀐다(없으면 지시문이 글자까지 같다). 팀장: `piAgent/team.ts variationLines` — 사용자 지시 바로 앞의 시스템 메모, 장르 프리셋 첫 생성도 포함. 팀원은 배정 task 로 받는다 |
| 카드가 없는 것(글자까지 같다) | 열쇠 없음 · 작은 일 · 청사진이 있는 프로젝트 · 빈 프로젝트가 아님 · 몬스터 수집·장르 잠금 · v1 단일의 장르 프리셋 첫 요청(정해진 길) · 데크가 없는 장르(카페 경영 등) |

측정: `scripts/qa/assistant-v2/firstGameVariety.mts <outDir>` — 회상 스토리 열쇠 0..99 첫 장소 종류 ≥ 8 · 한 종류 ≤ 25% · «마을» 첫 장소 ≤ 30% · 장소 셋 조합 ≥ 60, «회상 형 게임 만들어 줘» 10번의 쌍별 중복률, v1 diff 0 확인, 지시문 덤프.
직접 고칠 때: 데크에 후보를 더할 때는 짓는 길을 반드시 적는다(짓지 못하는 후보는 넣지 않는다). 청사진 장소 목록 검사(변주 후보와 2곣 이상 안 맞으면 돌려보내기)는 아직 없다.

## 게임 세계 — 게임마다 다른 칩셋 한 벌, 장소마다 다른 종류 (2026-11-10)

**문제(오너 2026-11-10 「자꾸 '비슷한' 맵을 만들어내는 조수도 문제」).** 같은 날 Terra high 두 판(«판타지 RPG 게임 하나»·«재밌는 게임»)이
모두 버들항 마을 + 버들항 동굴 + `author_forest_route{count:4}` 였다. 숲길 4장은 세는 맵 6장을 채우는 가장 싼 길이었고 서로도 닮았다.
v2 장소 낱말이 village·dungeon·cave·interior 넷뿐이었고, 테마 구성기 아홉 벌(`compose_*_map`)은 v2 에서 닿지 않았다. 마을 한 장만 다른 칩셋으로
고르는 풀(`villageChipsetPool.ts`)은 「마을」 요청에만 걸려 동굴·숲은 버들항에 남았다(사막 마을 옆 초록 숲).

**하는 일.** 게임 하나를 만드는 요청은 세계 하나를 받는다(`src/ai/v2/place/world.ts`).

| 무엇 | 어디 | 규칙 |
|---|---|---|
| 세계 표 `WORLDS` | `world.ts` | 세계 = 칩셋 하나 + 장소 종류 목록. 종류 하나 = 이미 있는 구성기 호출 하나(새 그림·새 시공기 없음). 버들항 세계만 종전 빌더(마을·던전)로 짓는다 |
아직 이 기록을 읽지 않는 자리: `src/ai/v2/tools/context.ts` 의 청사진 재촉 두 곳(`buildsWholeGame(project, task)` — `src/ai/v2/request/readers.ts`, 요청 글과 프로젝트 상태를 본다. 2026-11-30 코드 대조: 예전 이름 `wantsWholeGame`)과 v1 실행기(`scripts/lib/piAgentRuntime.ts`, v2 가 아닐 때만).
| 청사진 `places[{name, kind, from?}]`·`setting` | `gameBlueprint.ts` | 모델은 장소 이름과 종류만 정한다. `worldPlaceProblems` 가 종류·장소 수(6~8)·서로 다른 종류 5개·한 종류 2번까지·단계가 장소 4곳 이상을 지나는지 본다. 두 번 돌려보낸 뒤에는 `repairWorldPlaces` 가 메워서 건다 |
| 짓기 `build_places` | `verbs.ts` `session.buildPlaces` | 끝맺음 자동 짓기와 같은 함수다. 바깥 장소를 먼저 짓고 가장자리로 잇는다(막힌 변이면 다른 변). 실내는 그 종류의 집 문(`WorldKind.door` — 얼음 동굴 방 ↔ 얼음 동굴 입구, 묘실 ↔ 피라미드 입구)에 단다. `add:[{name, kind}]` 로 장소를 더한다 |
| 빌더 | `builders/worldPlace.ts` | style `world:<세계>:<종류>`. 구성기가 씨앗에 따라 못 짜면 씨앗을 바꿔 4번까지. 결과에 들어오는 칸·집 문 앞 칸을 싣는다. 다시 짓기(edit_place)는 거절한다 |
| 지시문 | `src/ai/v2/prompt/systemPrompt.ts` | 세계 카드(`worldCard`)를 청사진 카드 뒤에 싣는다. 구성기 세계면 실내·마을·던전·거리 카드를 싣지 않는다(«판타지 RPG 게임 하나» 지시문 50,950자 → 34,109자) |
| 도구 목록 | `toolExposure.ts` | 구성기 세계면 `make_place`·`edit_place` 등 짓기 동사는 필요할 때 싣고(이름으로 부르면 `make_place` 는 세계 짓기로 넘긴다), 버들항 전용 `author_forest_route` 는 싣지 않는다 |
| 세는 맵 관문 | (2026-11-30 지움) | 세는 맵·퀘스트·진행 깊이 최소치 알림(`mapsMinBlocker`·`questsMinBlocker`·`actDepthMinBlocker`·`sizeNotices`·`judge/sizeNotice.ts`)을 지웠다 — 게임 크기는 모델이 청사진에 적는다. 도달성·빈 자리표시 같은 «게임이 깨지는» 검사는 그대로다 |

**재는 법(모델 없음).** `bun scripts/qa/assistant-v2/worldProbe.mts <outDir> [세계…]` — 세계마다 청사진 → `build_places` → `build_blueprint_path` 를 실제 동사로 돌려
지어진 맵·세는 맵·걸어 닿는지를 표로 내고 PNG 를 남긴다. 2026-11-10 측정: 열 세계 모두 장소 6~8장 전부 지어지고·세어지고·시작에서 왕복으로 닿았고 칩셋은 세계마다 하나였다.
낱말 없는 요청 200개의 고르기 분포: «재밌는 게임» 아홉 세계에 17~31개씩, «판타지 RPG» 다섯 세계에 36~48개씩.

**알려진 한계.** 가장자리가 막힌 맵(하늘섬·해변·난파선)끼리는 문 그림 없는 이동 칸으로 이어진다. 사막 찻집은 13×9 에서만 짜진다. 황무지(3종)·SF(4종)는 종류가 적어 같은 종류를 두 번 쓴다.
에도 실내·버들항 실내 종류는 아직 표에 없다.

**해적 군도 — 들판 종류와 나가는 길 (2026-11-12, `world.ts` · `builders/villagePool.ts` · `verbs/place.ts`).**
2026-11-11 map-vqa 깔기 village-to-field(«마을 맵이랑 그 동쪽에 붙은 들판 맵, 마을 동쪽 길로 나가면 들판»): 풀이 고른 해적 군도에서 마을은 섬(`beach` — 가장자리에 땅이 없다)으로,
들판은 항구(`harbor` — 들판 종류가 없어 남는 종류)로 지어졌다. 모델이 두 장에 적은 `exits`(east·west)는 둘 다 버려졌다.
- 세계 표에 `field`(해안 들판 48×34, 구성기 종류 — 새 그림 없음, `openwiki/pirate-isles.md`)를 더했다. 이름·테마가 «들판» 이면 그 종류로 선다.
- 해적 군도 구성기가 `exits` 를 받는다(`composer.exits`) — `build_places` 가 정한 변, 모델이 `make_place` 에 적은 변까지 길을 낸다. 손댄 맵이 구성기 세계인 프로젝트의 `make_place` 는 모델이 적은 `exits` 를 명세에 싣는다(전에는 버렸다).
- 칩셋 풀 마을은 `spec.exits` 를 구성기에 넘긴다(북방·사막·해적 — 에도 구성기는 인자가 없다). 해적 군도는 나가는 변이 있으면 섬 대신 항구 마을(56×40, 큰길이 동서 가장자리에 닿는다)로 짓는다. 변이 없으면 예전처럼 섬 마을(48×36)이다.
- 짓기 결과 요약에 길이 가장자리에 닿은 칸을 싣는다(`road leaves the map at east (55,13)`) — 잇기(`create_transfer_pair`)가 쓸 좌표다. 못 낸 변은 `no road to the south edge (sea)`.
- 다른 세계의 열린 땅 종류(없는 것 — 2026-11-12 조사, 짓지 않았다): 아래 표.

| 세계 | 열린 땅(들판·황야) 종류 | 구성기 조각으로 지을 수 있나 |
|---|---|---|
| 해적 군도 | `field` (이 변경) | — |
| 북방 설원 | 없음 — 마을·장터·호수·얼음 절벽 | 구성기로 가능: 툰드라·서리·다진 눈길 오토타일, 소나무 넷·덤불·바위·눈더미·갈대·울타리 조각이 있다 |
| 사막 동방 | 없음 — 오아시스·바자르·대상 숙소·궁전·피라미드 | 구성기로 가능: 모래·흙길 바닥, 아카시아·갈대·바위·바위 턱·돌무더기·마른 풀·덤불 조각이 있다(피라미드 유적의 바깥 땅이 같은 재료) |
| 선사 시대 | 화석 계곡·늪·화산 기슭이 열린 땅 노릇을 한다(마을 밖 종류 셋) | 필요 없음 |
| 하늘섬 | 없음 — 마을·부두·섬 사슬·신전 섬 | 구성기로 가능(풀밭 섬): 나무 다섯·덤불·꽃·키 큰 풀·밭 작물 조각이 있다. 다만 섬이라 가장자리로 나가는 길은 없다 |
| 증기 도시 | 없음 — 거리·공장 지대·운하 부두 | **새 그림 필요**: 도시 밖 땅 조각이 없다(자연물은 가로수 `sp-plane-tree` 하나와 울타리뿐 — 풀·흙 바닥, 덤불·바위·들나무가 없다) |
| 전국·에도 | 농촌 마을(논밭)이 가장 가깝다. 들길·고갯길 종류는 없다 | 구성기로 가능: 흙길·논밭 바닥, 소나무 둘·벚나무·단풍·삼나무·버드나무·대나무·바위·볏가리 조각이 있다 |
| 우주 정거장 | 달 기지(바깥 표면) | 필요 없음 |
| 황무지 | 폐허 도시·판잣집 촌 — 마을 밖 황야 종류는 없다 | 구성기로 가능: 갈라진 도로 셋·잔해 넷·녹슨 차 둘·마른 나무·들덤불·모닥불 조각이 있다 |
| 버들항 | `author_forest_route{terrain:"field"}`(숲길·들길) | 이미 있다(세계 표 밖 — 청사진 경로가 부른다) |

**Terra high 실측(2026-11-10, 위 코드로 두 판).** «판타지 RPG 게임 하나» → 북방 설원 6장(마을·장터·긴집·호수·절벽·얼음 동굴), «재밌는 게임» → 증기 도시 6장(거리·공방·선착장·공장지대·보일러실·기관실).
둘 다 `write_blueprint` 1 → `build_places` 1 → `build_blueprint_path` 1 로 지었고 버들항 맵은 0장이었다(앞 판: 두 요청 모두 버들항 마을 + 동굴 + 숲길 4장). 첫 턴 도구 196·195회, 32~33분.
이 두 판에서 나온 결함 둘은 같은 변경에서 고쳤다: ① 독립 검토자가 자리표시 시작 맵 은퇴를 «시키지 않은 삭제» 로 막아 조수가 「빈 맵」을 다시 만들었다(`advisor.ts` `PLACEHOLDER_MAP` — 막음이 아니라 참고)
② 화면 검수의 «방이 휑하다» 결함이 손 도트 실내가 아닌 맵에도 `dress_room` 을 권했고 할 일 글이 220자에서 잘려 동사가 안 보였다(`vqaDefectLine(d, i, project)`·실행기 `clipDefectLine`).
③ 그 판들의 동사 이름은 `build_world` 였다 — v1 월드 그래프 도구와 같은 이름이라 노출 규칙(`toolExposure` 의 `getTool(name)` 판정)이 레지스트리 도구로 보고 «필요할 때 싣는 도구» 로 밀었고,
네 판 모두 `load_tools{names:["build_world"]}` 를 먼저 불렀다. `build_places` 로 바꿨다(동작 같음). **새 v2 동사는 레지스트리 도구와 이름이 겹치면 안 된다** — 노출·실패 글(`todoTools`)·인자 지키개(`argGuard isRegistryTool`)가 이름으로 가른다.

**장소 화풍·판은 모델이 고른다 — `spec.style` · `spec.preset` (2026-11-30, #5563).** 오너: «똑똑한 모델만 쓸 거라 정규식으로 고르지 않는다». 전에는 장소 이름·테마 낱말(「한양」「궁궐」「호그와트」「역 앞」「라멘」…)로 빌더·화풍·하위 배치를 골랐다(`builders/*` 의 `matches`·`namedVillageSpec`·지구 낱말 표).
- `make_place`·`edit_place` 의 `spec.style` 은 enum(`place/placeStyles.ts` `PLACE_STYLES`): `fantasy`(기본 — 안 적으면 이것) · `joseon` · `kr-modern` · `jp-modern` · `wizarding` · `sengoku` · `modern` · `monster`, 그리고 구조값 `world:<세계>:<종류>`·`pool:<칩셋>`. 모르는 값은 거절 글로 목록을 돌려준다(`unknownPlaceStyle`).
- `spec.preset` 은 화풍마다의 배치 id(`presetOf`, 모르는 id 는 `unknownPreset` 거절). 안 적으면 정해진 기본: joseon 은 종류에 따라 집·동굴·마을(이름 해시)/궁내, wizarding 은 대강당·안뜰, kr-modern 은 지구 `auto`·집 프로그램 apartment, jp-modern 은 상점가·집 1층.
- kr-modern 거리의 가게는 `spec.features` 에 가게 이름을 그대로 쓴다(`KR_STREET_SHOPS` — 이름·목적 글을 낱말로 읽지 않는다, 2026-12-01; [modern-city](modern-city.md)).
- 빌더는 이름을 읽지 않는다 — 화풍이 없으면 화풍 빌더(조선·마법 학교·한국 현대·몬스터 마을)는 받지 않는다. 거리·집의 기본 빌더는 일본 도시 그대로다.
- 지시문: 늘 싣는 카드는 짧은 화풍 카드(`placeStyleCard` — id 만)다. 판 id 목록은 그 화풍을 처음 쓸 때 화풍 관문(`tools/context.ts` `styleGate`, 실패 아님)이 카드로 돌려준다. 한국·일본 현대 판 목록(`MODERN_KR_PRESETS_CARD`·`JP_CITY_PRESETS_CARD`)은 `read_specs{names:["street"]}` 에도 든다. `read_specs` 의 이름 목록에는 화풍 판 카드를 넣지 않는다(작은 일 도구 글 상한).
- 마을 칩셋 풀(`villageChipsetPool.ts` `localizeVillagePoolSpec`)은 style·theme·`hints.theme`·`hints.kind` 가 모두 비었을 때만 건다 — 모델이 «해안 마을» 을 고르면 그대로 짓는다.

## 바깥 맵 사이 출구는 길 끝에 선다 — 칩셋 표면 계약 · 길 입구 잇기 (2026-11-11)

**문제(오너 2026-11-11 「조수가 깐 맵들을 적대적 VQA 하는 게 핵심이다. 결국 조수가 맵을 잘 깔게 개선시켜야한다」).** Terra 사막 판(fun-x1)의 플레이 판정:
«숙영지 서쪽 열(x=0)을 밟으면 바로 시장으로 되돌아간다», «궁전에서 피라미드로 가는 출구가 길도 문도 없는 모래 한 칸». 원인은 셋이 겹쳐 있었다.

1. **구성기는 제 길을 남쪽으로만 내고, 잇기는 맵을 동→서로 가장자리 한가운데에 이었다.** 열 세계를 모델 없이 지은 판(main `0636b72004`)에서 바깥 맵 사이 출구 70개 가운데 길 위에 선 것은 13개, 길 폭을 다 덮은 것은 0개였다.
2. **길 판정이 네 군데에서 이름표 낱말로 따로 돌았다**(`edgeExitRoads` 의 «오토타일» 이 든 이름표, 같은 파일의 `길|포석|road…`, `cells.ts`, `deadEndRoads.ts`). «오토타일» 은 버들항 이름표에만 있어 출구까지 길 잇기(`edge-exit-roads`)와 길 폭 출구(`widen-road-exits`)가 구성기 칩셋에서는 말없이 아무 일도 안 했다.
3. **넘어온 사람이 가장자리 줄에 섰다.** `link_maps` 의 도착 칸이 출구 아래 칸(가장자리 줄)이라, 길 폭으로 넓힌 돌아가는 칸과 겹쳤다.

**하는 일.**

| 무엇 | 어디 | 규칙 |
|---|---|---|
| 칩셋 표면 계약 | `src/project/tilesetSurface.ts` `SURFACES` | 번들 칩셋 열다섯이 «내 칸 가운데 어느 것이 길인가»(제 굽기가 쓴 꼬리표·역할 말 그대로)와 «새 길은 무엇으로 까는가»(오토타일 묶음 + `fill_region` 재료)를 선언한다. 읽는 쪽은 칸 번호 집합만 본다. 선언 없는 칩셋(올린 것·몬스터 시트)은 그 파일의 `FALLBACK` 낱말로 읽는다. 찻길(아스팔트)은 길이 아니다 — 사람이 걷는 줄만 |
| 맵 칸의 표면 | `src/ai/v2/place/surface.ts` | `isRoadCell`·`isRoadGround`·`roadCells`·`roadMaterial`·`surfaceKind`(gate·road·water·wall·ground — 출구는 이동 이벤트가 선 칸, 물은 `tileGroups` 역할 water, 이름표를 읽지 않는다). 길은 네 층 어디에 놓여도 길이다(허공·물 위 다리와 잔교는 위층 칸) |
| 읽는 곳 | `edgeExitRoads.ts`(출구까지 길 잇기·길 폭 출구·남는 길 걷기) · `deadEndRoads.ts` · `roadMouths.ts` · `where.ts` · `eventWalks.ts` · `dungeonGates.ts` · `builders/village.ts` · `stepPeopleRoadside.ts` · `editor/tools/roadCutGuard.ts` | 모두 `surface.ts` 를 읽는다. 따로 맞추던 정규식 넷은 지웠다(`cells.ts` 의 `roadCellSet` 은 `transferSpot.ts` 가 부르는 옛 이름으로만 남아 `roadCells` 를 가리킨다) |
| 나가는 변을 짓기 전에 정한다 | `tools/sessionHooks.ts` `buildPlaces` | 바깥 장소 사이의 변을 짓기 전에 정해 `spec.exits`(나가는 쪽)로 준다. 들어오는 변을 뺀 `east→west→north→south` 차례 |
| 구성기가 그 변까지 길을 낸다 | `src/project/composerExitRoads.ts` + 사막·설원·선사 구성기 `Board.exitRoad` | 구성 도구의 새 인자 `exits`. 길 그물에서 그 변까지 길 폭 발자국이 지나는 띠를 찾아(꺾임이 적은 쪽, 다른 변에서 3칸 안쪽) 구성기 자신의 길 그리기로 칠한다. 길과 길섶의 흩어 둔 덤불·바위는 걷는다. 선사는 한 칸 폭 오솔길, 길이 없는 늪은 들어오는 칸에서 낸다 |
| 길 재료가 선언된 칩셋은 잇는 쪽이 낸다 | `place/roadMouths.ts` `layExitRoad` | 그 변에 길 입구가 없으면 길 그물에서 그 변까지 두 칸 폭 길을 선언된 재료로 깐다(해적 요새·달 기지·버들항 등). 못 내면 아무것도 바꾸지 않는다 |
| 출구 자리 | `roadMouths.ts` `linkAtRoadMouths` → `pickMouth` | ① 바라는 변의 길 입구(가장자리 칸과 안쪽 칸이 길 그물인 줄, 가장 넓은 것) ② 길을 내서 생긴 입구 ③ 다른 변의 입구 ④ 가장자리에 길이 없는 맵(떠 있는 섬)은 그 변 쪽 **길 끝**, 없으면 다른 쪽 길 끝(`roadEndToward` — 지나가는 길 한가운데·집 문 앞 두 칸 안은 안 된다). 넷 다 없으면 예전 길(가장자리 한가운데) |
| 출구는 길 폭 전체 | `edgeExitRoads.widenRoadExits` | 잇는 자리에서 바로 넓힌다. 한 칸이 막혀도 나머지 칸은 넓히고(전에는 전부 포기), 상한 3 → 12칸(그보다 넓으면 가장자리에 닿은 광장이라 가운데 12칸) |
| 도착 칸 | `editor/tools/eventTools.ts` `transferEndpoint` · `worldGraphTools.ts` `gateArrivalFacing` | 가장자리 출구(네 변 모두)는 맵 안쪽 칸이 먼저, 길 위 출구는 길 칸이 먼저다. 가장자리나 길 위 출구로 들어와 곁 칸에 서면 출구를 등진다(뒤로 한 걸음이 돌아가는 칸). `link_maps` 끝점의 `exact:true` 는 x,y 를 벽 쪽으로 당기지 않고 그대로 쓴다(길 끝 출구) |
| 막다른 골목 | `src/project/composerDeadAlleys.ts` + 사막 구성기 `closeDeadAlleys` | 길·광장·문 앞으로 이어지지 않는 한 칸 폭 골목(집 사이 틈과 그 뒤 성벽 밑 띠)의 어귀를 항아리·상자로 막는다 — 궁전 성벽 밑 띠가 지붕 모서리에 잘려 막다른 토막이 되던 일 |

**재는 법(모델 없음).** `bun scripts/qa/assistant-v2/exitProbe.mts <project.json|판 폴더>… [--maps]` — 바깥 맵 사이 출구마다 길 위인가·길 그물에 이어지는가·가장자리 출구가 길 폭을 다 덮는가·도착 칸이 길 위 안쪽이고 안쪽을 보는가·연결 하나에 출구가 하나인가.
세계 열은 `worldProbe.mts`, 세계표 밖 주제 넷(조선·일본 도시·마법 학교·현대 한국)은 `themeChainProbe.mts <outDir>` 가 맵 세 장 사슬을 짓는다. 구성기의 `exits` 성공률은 `exitRoadCheck.mts [씨앗 수] [세계…]`.

**전/후(모델 없음, 같은 요청·같은 씨앗 — main `0636b72004` 대 이 변경).** 세계표의 열 세계와 세계표 밖 주제 넷. «길 위» 의 분모는 길이 있는 맵의 출구다.

| 주제 | 출구(길 없는 맵) | 길 위 전 → 후 | 가장자리 출구 길 폭 전체 전 → 후 | 도착 칸 길 위 전 → 후 | 가장자리 줄 안쪽 전 → 후 | 안쪽을 봄 전 → 후 |
|---|---|---|---|---|---|---|
| 버들항 | 4(0) | 2/4 → 4/4 | 0/4 → 4/4 | 2 → 4 / 4 | 0 → 4 | 0 → 4 |
| 사막 동방 | 8(0) | 2/8 → 8/8 | 0/8 → 8/8 | 2 → 8 / 8 | 0 → 8 | 0 → 8 |
| 북방 설원 | 6(0) | 0/6 → 6/6 | 0/6 → 6/6 | 0 → 6 / 6 | 0 → 6 | 0 → 6 |
| 해적 군도 | 6(0) | 0/6 → 6/6 | 0/5 → 4/4 | 0 → 6 / 6 | 1 → 6 | 0 → 6 |
| 하늘섬 | 6(0) | 1/6 → 6/6 | 0/0 → 0/0 | 1 → 6 / 6 | 6 → 6 | 4 → 6 |
| 증기 도시 | 4(0) | 4/4 → 4/4 | 0/4 → 2/4 | 4 → 4 / 4 | 0 → 3 | 0 → 4 |
| 선사 시대 | 6(0) | 0/4 → 6/6 | 0/6 → 4/6 | 0 → 5 / 6 | 0 → 5 | 0 → 6 |
| 전국·에도 | 10(0) | 0/10 → 10/10 | 0/10 → 10/10 | 0 → 10 / 10 | 0 → 10 | 0 → 10 |
| 우주 정거장 | 10(5) | 3/5 → 5/5 | 0/5 → 5/5 | 3 → 5 / 10 | 5 → 10 | 0 → 5 |
| 황무지 | 10(0) | 1/10 → 10/10 | 0/10 → 10/10 | 1 → 10 / 10 | 0 → 10 | 0 → 10 |
| 조선 | 4(0) | 2/4 → 4/4 | 0/3 → 4/4 | 2 → 4 / 4 | 1 → 4 | 0 → 4 |
| 일본 도시 | 4(0) | 0/4 → 4/4 | 0/4 → 4/4 | 1 → 4 / 4 | 2 → 4 | 0 → 4 |
| 마법 학교 | 4(0) | 2/4 → 4/4 | 0/4 → 4/4 | 2 → 4 / 4 | 2 → 4 | 0 → 4 |
| 현대 한국 | 4(0) | 0/4 → 4/4 | 0/4 → 3/4 | 0 → 4 / 4 | 2 → 4 | 0 → 4 |
| 합계 | 86(5) | 17/79 → 81/81 | 0/73 → 68/73 | 18 → 80 / 86 | 19 → 84 | 4 → 81 |

**알려진 한계.**

- **길이 없는 맵**: 우주 정거장의 «정거장»·«연구 기지»(출구 다섯)는 길 칸이 한 칸도 없는 바닥이라 출구가 예전처럼 가장자리 가운데 한 칸에 서고 도착 방향이 없다. 구성기가 통로 바닥을 길로 선언할 그림을 갖고 있지 않다.
- **한 칸 폭으로 남은 출구 다섯**: 선사 «늪» 둘(오솔길이 아래 가장자리 줄을 따라 나가 모서리 곁에 선다 — 도착 하나가 가장자리 줄), 증기 도시 «공장 지대» 동쪽·«운하 부두» 남쪽(곁 칸이 막혀 넓히기를 거절, 부두 도착이 가장자리 줄), 현대 한국 «주택가 → 시장» 하나.
- **섬**: 하늘섬과 해적 군도 일부는 가장자리에 길이 없어 섬 안 길 끝(부두·잔교 끝)에 출구가 선다. 길 위이긴 하지만 그 자리에 문·표지 그림은 없다(새 그림은 그리지 않았다).
- **바라는 변이 아닌 변**: 그 변에 길을 낼 수 없으면 다른 변의 길 입구로 나간다(조선 «나루터 → 산골» 은 남쪽 대신 북쪽 길). 잇기 결과 글은 실제 변을 적는다.
- **구성기의 `exits`** 는 사막·설원·선사 셋만 받는다. 나머지 주제는 이미 있는 길 입구나 잇는 쪽 길 깔기(재료를 선언한 칩셋)로 간다. **막다른 골목 막기**는 사막 구성기만 한다.
- **버들항 전/후 그림은 배치가 다르다** — 마을 빌더에 `exits` 가 들어가 씨앗 소비가 달라졌다(다른 주제는 아래층 칸 차이 6% 이하).
- **Terra 판의 «후»는 재지 않았다** — 모델을 다시 돌려야 한다(리드 몫). 기준선: fun-x1 출구 8 가운데 길 위 2·길 폭 전체 0·도착 안쪽 0, fun-w3 6 가운데 0, jrpg-w3 8 가운데 2.
- `transferSpot.ts` 의 가장자리 갈래(`roadEndSpot`)와 `edgeCell` 은 길 자리가 양쪽 다 없을 때의 마지막 길로 남아 있다.

## 맵 위의 적·전투 배경·상자는 그 장소의 테마에서 — 없는 그림은 줄로 남긴다 (2026-11-11 눈가림 플레이 fun-x1-gatefix · fun-w3)

눈가림 판정자가 적은 것: 사막 피라미드에서 숲 전투 배경, 적 «광산 해골 궁수», 상자 «슬라임 젤리»; 매장실의 해골이 «조사하는 순간 전투로 바뀐다»;
이긴 보스가 맵에 그대로 서 있고, 서 있던 붉은 드래곤이 전투에서는 황토색 드래곤.

만든 호출(fun-x1 턴 001 #2): `build_places{}` → 「잠든 태양의 피라미드 보이는 적 3 · 보물상자 1 / 별의 매장실 보이는 적 1 · 보물상자 1」. `place/worldPopulate.ts` 가 기본 DB 무리 일곱 중 약한 셋(슬라임·초원 슬라임·광산 해골 궁수)과 가장 싼 물건(슬라임 젤리·기록용 깃펜)을 어느 세계에나 놓았고, 전투 배경은 맵 이름 규칙에서 떨어져 기본값 숲이었다. 보스는 #8 `build_blueprint_path` 의 s5 — `story/puzzle.ts` 의 «한 뒤» 페이지가 같은 그림을 다시 썼고, `foeGraphic` 이 전투 그림 `generated-enemy-dragon-01`(황토빛 드래곤)을 «같은 종류» 걷기 칩(붉은 드래곤)으로 바꿨다.

- **장소 테마 표**(`place/placeTheme.ts`): 구성기 세계 아홉(snow_north · desert_east · pirate_isles · sky_island · steampunk_city · prehistoric · sengoku_edo · sf_station · wasteland)마다 바탕 + 실내 + 종류별(묘실·얼음 동굴·난파선·화산…)로 전투 배경 · 길 적 · 보스를 적는다. 맵의 테마 = 청사진 세계 + 청사진 장소 목록의 종류(`placeThemeOf`). 버들항(표에 없는 세계)은 종전 길.
- **길 적**(`themeFieldTroops`): 테마의 적 하나짜리 무리(`troop_theme_<적>`)를 시작 파티에 맞춘 사본으로 세운다. **보스**(`themeBossTroop`): 상대 이름과 낱말이 겹치는 테마 적, 없으면 단계마다 돌려 고른다 — `blueprintPath.foeTroop` 이 먼저 묻는다.
- **전투 배경**(`applyThemeBackdrop`): 그 종류의 겹 배경(숲·평원·동굴·눈·사막)이나 번들 장소 그림(`still`)이 있으면 적고, 없으면 **다른 지형 대역을 깔지 않고** `battle-scenery-field`(그 맵 그대로 — 필드 화면 위에서 싸운다)를 적으며 없는 그림 줄을 남긴다(2026-11-12, 아래 「전투가 장소·파티에 맞는다」 — 그 전에는 묘실 = 동굴, 공장 거리 = 평원 같은 대역이었다). 저작한 배경은 그대로(기본값 숲만 저작으로 치지 않는다). `shipLookDefaults.fillBattleBackgrounds` 도 테마를 먼저 묻는다.
- **없는 그림 줄**: 모양은 하나다 — `src/project/artGap.ts`(아래 「없는 그림 기록은 하나」). 테마 쪽은 `[art-gap] theme=desert_east/teahouse want=backdrop wanted=«adobe room interior» where=«찻집» stand-in=«battle-scenery-field»`, `want` 는 backdrop·foe·boss. 새 그림은 `battle-backdrop` 하네스로만 싣는다.
- **상자**(`usableLoot`): 전투 중에도 쓰는 회복약(값 40~400)이나 돈. 제작 재료는 주지 않는다.
- **보이는 적은 걷고, 곁을 지나면 알아챈다**(`populateWorldPlace`): 두 칸 왕복이 안 되면 다른 축, 그다음 한 칸 왕복을 해 본 뒤에만 서 있는 적으로 둔다 — 좁은 방에서 «조사하니 전투» 가 되던 자리. 2026-11-12 부터 걷는 적은 `behavior:"chase"`·시야 세 칸·느린 걸음(순찰 + 알아채면 다가옴)으로 먼저 놓는다 — 순찰만 하던 적은 주인공 바로 옆을 스쳐 지나가고도 싸움을 걸지 않았다.
- **싸우는 단계의 상대**(`story/stepFoes.ts`): 서 있는 그림 = 전투 그림(생성 도트가 있으면 그대로, 없을 때만 걷기 칩). 몬스터 그림으로 선 상대는 이긴 뒤 페이지가 투명·아래 통행·명령 없음(`puzzle.ts` `battle.leaves`). 사람 칩으로 선 상대는 남아 뒷말을 한다.
- **옛 판 고치기**(끝맺음 `finish/stages/step-foes.ts`, 조립 order 135 — 길 위 전투 맞추기 앞): `settleStepFoesIn`(그림·걷힘) → `restockOffThemePlaces`(앞장선 적 그림이 테마 밖인 보이는 적·제작 재료 상자를 걷고 다시 놓는다) → `themeBattleBackdropsIn`.

재기(모델 없음, `storyCoherenceProbe.mts facts`):

| | 이기고도 남는 상대 | 필드≠전투 그림 | 테마 밖 숲 배경 | 제작 재료 상자 |
|---|---|---|---|---|
| fun-x1 저장본 → 끝맺음 재생 | 1 → 0 | 1 → 0 | 2/2 → 0 | 2 → 0 |
| fun-w3 저장본 → 끝맺음 재생 | 1 → 0 | 1 → 0 | 0 → 0 | 1 → 0 |
| fun-x1 첫 턴을 빈 프로젝트에 다시 지음(main → 지금) | 1 → 0 | 1 → 0 | 2 → 0 | 2 → 0 |

재생 뒤 fun-x1: 피라미드 사막 배경 · 모래 지렁이·독사·뿔 딱정벌레 / 매장실 동굴 배경(대역, 없는 그림 줄 1) · 미라. fun-w3: 서리 절벽 눈 배경 · 산양·다이어 울프 / 얼음 동굴 · 수정 골렘.
다시 지은 판의 «모래 수호자» 는 미라 그림으로 서고 싸운다(옛 저장본의 수호자는 드래곤 사본 그대로 — 그림만 전투 그림과 같아진다). 자동 플레이 엔딩·다시 읽기 성공. **화면 미검증** — 그림은 사람·판정자가 본다.
남은 것: 테마 표의 적은 기본 DB 106종에서 고른 것이라 SF·전국 일본·선사는 전부 대역이다(없는 그림 줄이 남는다). 시험 aiV2PlaceTheme 계약.

## 전투가 장소·파티에 맞는다 — 배경은 그 장소의 것 · 길 적은 무언가를 치르게 · 보스는 «공격» 만으로는 못 이긴다 (2026-11-12, 오너 r1s-fun «증기의 심장»)

오너가 해 본 판에서 나온 것: 공장 거리 전투가 햇살 풀밭에서, 보일러실·기관실 전투가 동굴에서 벌어졌다. 길 적은 두 대에 쓰러지며 한 번도 못 쳤고,
보스는 «공격» 만 눌러 회복약 없이 이겼고, 레벨이 1→2 로 올라도 최대 HP 가 514 그대로였고, 불의 정령이 «산성 침» 을 썼고, 적 체력이 안 보였고,
순찰하던 적이 주인공 바로 옆을 스쳐 지나갔다. 게임을 고치지 않고 **그 게임을 만든 빌더·기본값**을 고쳤다(같은 명세를 모델 없이 다시 지어 전/후를 쟀다).

### 만든 곳 → 지금

| 결함 | 만든 곳 | 지금 |
|---|---|---|
| 거리 = 풀밭, 보일러실 = 동굴 | `place/placeTheme.ts` 표의 대역(`standIn`) — 그림이 없는 종류에 다른 지형을 깔았다. 표 밖 맵은 `shipLookDefaults.fillBattleBackgrounds` 가 런타임 짐작(실내 칩셋 = 동굴 · 마을 이름 = 평원 · 모르면 숲)을 맵 값으로 적었다 | 대역이 없다. 그 종류의 겹 배경·장소 그림이 있으면 그것, 없으면 `battle-scenery-field`(그 맵 그대로 — 필드 화면 위에서 싸운다) + 없는 그림 줄. 표 밖 맵은 `sameKindBackground`(눈 기후 · 던전/동굴 이름·칩셋 · 숲/사막 이름 · 버들항 들판)가 말할 수 있을 때만 겹 배경, 그다음 가장 가까운 던전 조상, 아니면 그 맵 그대로. 출하 검사가 다섯 장씩 이르던 것은 다 채울 때까지 돈다 |
| 길 적이 두 대에 쓰러지고 못 친다 | `bossThreatScaling.FIT_TARGETS.field` = 평타 2대·한 대 5%·한 판 손실 상한 35% | 혼자 선 적은 3대·7%, 한 판 손실 8~15%. 여러 마리 무리는 한 마리 2대·5%·기술 한 방 상한을 마릿수로 나눈다(`FIELD_GROUP`). 상한 15% = 길 위 예산 60% 를 상징 적 넷이 나눈 몫 — 한 맵의 적 셋을 이어 싸워도 «전투 세기» 검사의 60% 안이다. 공격을 내려도 손실이 안 줄면(독·기술) HP 를 내린다 |
| 불의 정령의 «산성 침» | `swapOverpoweredSkills` — 상한을 넘는 기술을 **다른 생물의** 약한 기술로 바꿨다 | `tameOverpoweredSkills` — 그 적 자신의 기술을 약하게 한 사본(`skill_fit_<역할>_<적>_<기술>`, 이름·속성 그대로 위력만 상한에 맞춤). 원본 기술은 그대로 |
| 레벨이 올라도 능력치가 그대로 | 기본 능력치 곡선이 99레벨까지의 2차 곡선(Lv1~5 HP 514·514·516·518·522) | `pathBattleTension.growStartPartyCurves` — 시작 파티 배우의 `parameterCurves` 에 레벨마다 바닥(HP 6% · MP 5% · 공·방·마 4% · 민 3%, 시작 레벨 값 대비). 원래 더 가파른 구간은 그대로, 되풀이 안전 |
| 보스를 «공격» 만으로 이긴다 | `pathBattleBudget` 가 보스를 맨몸 모의로 **내리기만** 했고(손실 ≤ 70%), 회복약은 보스 앞 전투 수만큼만 줬다 | 시작 회복약 = 보스 앞 전투 수 + 보스전 몫 2(`BOSS_POTIONS`). 보스는 그 약과 기술을 쓰는 플레이(가장 낮게·가장 높게 도착하는 두 판)로 재고(승률 ≥ 95% · 12턴 안), `raiseBossTension` 이 길 사본을 «공격만·회복 없음»(가장 높게 도착하는 레벨) 승률 ≤ 10% 를 향해 올린다 — 평타 한 대는 영웅 최대 HP 의 40% 까지, 약·기술 플레이의 기준을 깨는 걸음은 되돌린다(그래서 10% 에 못 닿고 멈추는 보스가 있다 — 아래 수치) |
| 적 체력이 안 보인다 | 도트 측면 스킨의 기본(원작처럼 숨김), `system.battleLook` 미설정 | `shipLookDefaults.fillEnemyHpLook` — 측면 전투가 있는 게임은 `battleLook.enemyHp·enemyNames` 를 켠다(『폴른 스타』와 같은 기본, 저작자가 고른 칸은 그대로, 몬스터 대치 게임 제외) |
| 순찰 적이 곁을 스쳐 지나간다 | `worldPopulate` 가 `behavior:"patrol"`(정해진 왕복만)로 놓았다 | `behavior:"chase"` · 시야 3칸 · 느린 걸음 · 같은 순찰 길(시야 밖에서는 순찰, 알아채면 다가오고 놓치면 돌아간다). 안 놓이면 종전대로 순찰 → 제자리 |

같이 고친 것(위 변경이 드러낸 것):

- **은신처 검사**(`project/chaserHiding.chaserEvents`): «숨어서 피할 추격자» 는 닿으면 여느 전투(져도 되는 벌 전투가 아닌 것)가 열리는 보이는 적을 세지 않는다. 안 그러면 알아채는 적이 선 맵마다 `chaser-no-hiding` 출하 막힘이 섰다.
- **못 이기는 전투 맞추기**(`blueprintPathBattles.fitUnwinnableStepBattlesIn`): 길 맞춤 사본(`troop_path_*`)은 다시 재지 않는다 — 맨몸 모의로는 «약을 써야 이기는 보스» 가 승률 50% 아래라 턴마다 사본이 쌓였다(`troop_fit_boss_path_fit_boss_…`).
- **«못 이기는 전투» 관문**(`judge/gameAskedChecks.battleChecks`): 새로 저작한 «지면 안 되는 전투» 를 시작 파티로 모의할 때 들고 시작한 회복약을 쓴다 — 맨몸으로만 재면 약·기술로 이기게 맞춘 보스가 «한 번도 못 이긴다» 로 읽혔다(은행 네 판).
- **길 적은 그 맵의 단계 상대와 같은 종이 아니다**(`placeTheme.themeFieldTroops` · `otherFoeSkills`): 제 기술을 든 길 적은 같은 종의 단계 상대(「늪의 송곳니」 = 멧돼지)와 기술이 같아 «적 개성» 관문이 섰다(은행 두 판). 길 적을 고를 때 그 맵에서 이미 싸우는 다른 적의 기술과도 견주고, 끝맺음의 다시 놓기(`restockOffThemePlaces`)가 같은 목록으로 걷어 낸다.
- **헤드리스 플레이어**(`testing/sceneTestRunner.actHeadless` — 자동 플레이·장면 시험): 체력이 30% 아래면 가방의 회복약을 쓴다. 몬스터 게임만 그러던 것을 모든 전투로. «공격» 만 누르던 자동 플레이가 올린 보스에게 져 엔딩 도달이 1/1 → 0/1 로 떨어졌었다.

### 장소 종류마다의 배경 (세계 10 · 종류 83)

재는 법: 세계마다 종류 하나짜리 청사진을 세워 `applyThemeBackdrop` 을 부른다(모델 없음).

| 세계 | 그 장소의 그림 | 그 맵 그대로(`battle-scenery-field`) + 없는 그림 줄 |
|---|---|---|
| beodeul | 평원: village·port · 동굴: cave·mine · 숲: deep-forest | swamp-village · catacomb · temple · tower · house · inn · shop |
| snow_north | 눈: village·market·lake·ice-cliff · **ice-cave** | cabin · longhall · tavern |
| desert_east | 사막: oasis·bazaar·caravanserai·palace·pyramid · **tomb** | teahouse · inn · hammam · throne-hall |
| pirate_isles | **beach** · 평원: field · **shipwreck**: wreck · 동굴: cave | harbor · fort · ship · tavern · hut |
| sky_island | **cloud-sea**: village·dock·archipelago·shrine · **sky-shrine**: shrine-hall | cottage · cabin · observatory |
| steampunk_city | **brick-street**: street·industrial·dock · **boiler-room**: boiler-room·engine-room | inn · tavern · workshop · lab |
| prehistoric | **swamp** · **volcano** · 동굴: cave-dwelling·cave-gallery | village · fossil · chieftain-hut · shaman-hut |
| sengoku_edo | 평원: village · **edo-town**: castle-town·inn-street·samurai·castle | temple · farmhouse · townhouse · inn · samurai-house · dojo · castle-hall |
| sf_station | **station**: station·lab | street · moonbase |
| wasteland | — | settlement · shanty · ruined-city |

굵은 것은 2026-11-12 에 `battle-backdrop` 하네스로 실은 장소 그림 열둘이다(Opus 검수 4.0~4.5, `openwiki/harnesses/battle-backdrop.md` 「실린 열둘」). 그 맵 그대로인 종류는 42 — 그릴 목록이다.
같은 세계의 다른 종류에 한 그림을 나눠 쓰는 자리(증기 도시 부두 = 벽돌 거리, 하늘섬 신전 섬 바깥 = 구름 바다, SF 연구 기지 = 정거장 복도)는 같은 종류의 장소라 그대로 뒀다.

### 재기 및 보스·적 현행 세트 계약 (2026-11-12, 2026-11-26 번들 승격)

- **전투 모의 검증:** `bun scripts/qa/assistant-v2/battleFitProbe.mts <재생 결과 폴더>` (전투 런타임 24판, 시드 고정; 출하 플레이어 캡처는 `--shots <dir>` + `npm run qa:runtime -- --netns --scenario battle-fit`). 보스는 최소 도착 레벨(길 전투 회피 + 시작 회복약)과 최대 도착 레벨(길 전투 돌파 + 보스전 약 2개) 양쪽에서 기술+약 승률 95% 이상, 턴 상한 12, «공격만» 승률 억제를 목표로 맞춘다.
- **정식 번들 승격·구형 3×3 삭제 (2026-11-26):** 『폴른 스타』 40종(괴물 34 + 인간형 적 6)과 `battle-gen gif20` 통과분 4종(갈색 곰·새끼 용·화염 지네·트리케라톱스) = **총 44종 5×4(20칸) 시트·초상**을 `public/assets/generated/pixel-enemies/`·`pixel-enemy-portraits/` 정식 번들(`PIXEL_ENEMY_SHEETS`)로 승격하고, 구형 3×3 PNG 106종과 base64 TS 모듈을 삭제했다.
  - 고르기 목록(`monsterResourceCatalog.ts`)에는 현행 44종만 노출되며, 폐기된 구형 106종 ID는 `RETIRED_PIXEL_ENEMY_ALIASES` 로 가장 가까운 현행 5×4 번들로 호환 해석된다.
  - 로드 정규화(`ensureCurrentMonsterArt`)는 기존 저장 프로젝트의 중복 업로드 복사본만 번들로 정리하고 사용자 업로드는 보존한다.
- **현행 세트 선택 (`src/assets/currentMonsterArt.ts` · `story/currentFoes.ts`):**
  - 조수 v2·기본 적 대역은 괴물 38종(`CURRENT_MONSTER_ART_IDS`, 폴른 스타 인간형 6종 제외)을 기준으로 고른다. `createBlankProject` 는 `defaults/currentMonsterStandIns.applyCurrentMonsterStandIns` 로 기본 적 106종 모두 현행 그림을 가리키게 한다.
  - `currentFoe(project, 적 id)` 가 현행 그림 또는 대역 + 바란 그림(`standInOriginalArt`)을 반환한다. 테마 표에 현행 그림이 없는 종은 `[art-gap] theme=… want=foe wanted=«…»` 로 기록한다.
  - 같은 맵 길 적은 `placeTheme.withOwnSkills` 로 종마다 고유 기술이 겹치지 않게 추리고, `dungeonFoes.ensureFoeTroop` 은 예산 초과 시 마릿수를 줄인다.
  - 맵 위 적(`place_field_enemy` · `stepFoes.foeGraphic`)은 업로드·번들 monster 전투 그림을 그대로 쓰고, 게임 밖 렌더러(`src/ai/toolImageEventSprites.ts`, `scripts/qa-game/render.mts`)도 초상 한 장을 32px 상자로 동일하게 그린다.
  - 끝맺음 `step-foes` 는 옛 판의 구형 그림·걷기 칩도 현행 전투 그림으로 정리한다. 시험: `test/aiV2CurrentFoes.test.ts`, `test/qaGameRender.test.ts`.
  - **그릴 목록(현행 그림 부재 종):** 선사(공룡·lizardman-spear·tiger-saber·behemoth-horn·salamander-flame), 설원(goat-mountain·lich-frost·slime-blue), 사막(scorpion-sand·worm-sand·mummy-bandage·totem-cursed·skeleton-bone·bonepile-crawler), 해적(lizardman-spear·squid-deep·shark-land·skeleton-knight·skeleton-bone), 하늘섬(harpy-cliff·sylph-air·spirit-wind·spirit-light·griffin-sky·roc-giant·gargoyle-stone), 증기 도시(rat-giant·puppet-string·sword-flying·armor-living), 전국·에도(사무라이·닌자·요괴·cat-shadow·armor-living·ogre-club·knight-fallen), 우주 정거장(로봇·드론·외계 생물·slime-metal·sword-flying), 황무지(zombie-rot·ghoul-grave·rat-giant·behemoth-horn·ogre-club). 트리케라톱스는 그림이 있으나 기본 DB 적 기록은 아직 없다.

## 맵은 목적으로 깐다 — 목적표(역할 건물 · 채움 집 · 건물 수에서 나오는 크기), 사막 번들부터 (2026-11-11)

**문제(오너 2026-11-11 «초록 네모가 전부 문이 맞기는 한데 ..», 「맵은 목적으로 깐다 — 공간이 남으면 너무 큰 것」).** 세계 장소는 종류마다 고정 크기로 지어져 집 줄을 끝까지 채웠다.
Terra 사막 판(fun-x1)의 청사진을 빌더로 다시 지으면 바깥 다섯 장에 건물 57채, 들어갈 수 있는 건물 1채, 문 앞에 그 집 사람이 선 건물 0채였다 — 문은 전부 진짜 문이었지만 그 뒤에 아무것도 없었다.
이야기 쪽 실측(`storyCoherenceProbe.mts pacing`)으로는 맵마다 걷는 칸 842~1530 에 꼭 들를 곳이 하나, 단계를 차례로 걷는 길이 밟는 칸은 5% 였다.

**하는 일.** 장소를 깔기 전에 «이 장소가 게임에서 무엇을 위해 있는가»를 청사진에서 정해(목적표) 구성기에 건넨다. 구성기는 그 역할 건물과 채움 집 몇 채만 놓고, 맵 크기도 그 수에서 나온다.

| 무엇 | 어디 | 규칙 |
|---|---|---|
| 계약 | `src/project/settlementProgram.ts` | `SettlementProgram{roles:[{id, role, label?}], filler?}` 와 번들의 선언 `SettlementDecl`(역할 → 건물 키트·방 종류, 장소 종류 → 놓을 수 있는 역할·채움 수·얼굴 건물). `BuildingBudget` 이 구성기가 건물을 놓을 때마다 «다음은 무엇»을 준다: 역할이 차례대로 먼저, 채움은 선언한 수만큼, 그 뒤는 없음. 채움 기본 2 는 상수가 아니라 종류가 선언하는 값이다(대상 숙소 3, 궁전 1, 피라미드 0 — 큰 도시는 더 선언할 수 있다). 공통 역할 이름 `home`·`inn`·`shop` |
| 사막 선언·목적표 판 | `src/project/desertEastComposer.ts` `DESERT_SETTLEMENT`·`desertProgramSize`·`composeOasisProgram`·`composeBazaarProgram` | 가게는 가게 키트, 여관은 2층 집, 목욕탕은 돔 집, 찻집은 회당 — 역할이 생김새로 읽히고 채움 집은 살림집 키트만 쓴다. 집 줄은 광장 양옆에서 바깥으로(역할 먼저), 건물이 다섯을 넘으면 남쪽 골목에 둘째 줄. 집은 길에서 한 줄 물러 서고(앞마당) 문에서 길까지 샛길을 낸다. 못 북쪽 언덕 줄·야영지·과수원·정자 천막(남는 땅을 메우던 것)은 없다. 성벽·피라미드 종류는 같은 판에서 예산만 읽는다(성벽 안쪽 폭 = 방 수) |
| 구성 도구 | `compose_desert_east_map` 의 새 인자 `program` | 주면 최소 크기가 고정값이 아니라 `desertProgramSize` 다. 역할 건물은 맵 로케이션 꼬리표(`program-role`·`role:<역할>`·`need:<id>`)와 `data.buildings[].need` 로 돌아온다 — 읽는 쪽이 키트 이름에서 짐작하지 않는다. 인자가 없으면 예전 그대로 |
| 계획 | `src/ai/v2/place/program.ts` `planPrograms` | 장소마다 역할: ① 얼굴 건물(궁전·피라미드 입구 — 그 종류의 방을 청사진이 적었으면 여기에 달리고, 그 장소의 첫 사람이 이 문 옆에 선다) ② 쉴 곳·가게 ③ 청사진이 적은 방의 건물(찻집 → 바자르 회당) ④ 사람들의 집 — 그 장소에 talk·choice 단계가 있는 **서로 다른 사람마다** 한 채, 한 장소 `HOME_CAP` 3채까지(넘으면 빈칸으로 적는다) |
| 쉴 곳·가게의 결정은 하나 | `program.ts` `serviceNeeds(project, "plan"|"built")` | 짓기 전에는 청사진(battle 단계 · ★ 장소)으로, 지은 뒤에는 지어진 전투·벌 수 있는 돈·이미 있는 회복 길로 본다. `ensureHealingAccess`·`ensureSupplyShop`(story/healingAccess.ts)은 이 함수만 읽는다: 목적표의 여관·가게 방이 있으면 그 안에 주인을 세우고(여관 주인 = 전원 회복, 값 없음), 그런 건물이 없는 게임(선언이 없는 세계·예전 길)만 시작 맵에 샘·떠돌이 상인. 자리: 첫 위험한 장소보다 앞선 장소 가운데 그 역할이 본업인 종류(선언 roles 의 첫 역할 — 바자르는 가게, 대상 숙소는 여관), 없으면 둘 수 있는 첫 장소 |
| 짓기 | `tools/sessionHooks.ts` `buildPlaces` · `builders/worldPlace.ts` | `spec.program` 을 넣어 짓는다(맵 크기 = `world.program.size`). 청사진이 적은 방은 제 역할 건물에 달리고, 다른 방은 역할 건물의 문을 가져가지 못한다 |
| 빌더가 짓는 방 | `place/programRooms.ts` `layProgramRooms` | 역할에 실내 종류가 있는데 청사진이 방을 적지 않았으면(가게·여관·알현실…) 방을 지어 그 문에 잇는다(`linkChild` 와 같은 길). 표시는 그때 한 번: 방 맵의 로케이션 꼬리표 `program-room`·`room:<종류>` |
| 표시를 읽는 곳 | `place/programMark.ts` `isProgramRoom`·`programRoomKind` | 세는 맵(`judge/mapCount.ts` — 이유 `program-room`, 세지 않는다)과 검수 그림(`judge/vqa.ts` `vqaShotPlan` — 청사진의 맵 뒤에, 방 종류마다 한 장, 예산이 남을 때만)만 읽는다. 닿는지·문·양쪽 이음 같은 모델 없는 검사는 다른 맵과 똑같이 받는다 |
| 사람 자리 | `program.ts` `programAnchor` → `story/blueprintPath.ts` `spotFor` 한 줄 | 단계의 사람은 제 역할 건물 문 옆 칸(문 앞 칸 자체는 비운다 · 세우면 길이 끊기는 칸은 쓰지 않는다)에 선다. `resolveWhere` 의 `roadOk` 는 이 자리에만 쓴다(길 위 사람 금지 규칙의 예외 — 문 옆은 부른 쪽이 정한 자리) |
| 빈칸 | `program.ts` `programGaps` | 실내 종류가 없는 역할(사막의 살림집)은 덮지 않는다 — 사람이 문 옆에 서고 없는 그림 기록(`src/project/artGap.ts` `recordArtGaps` — `want=room-kind` · `wanted=«집 실내»` · `stand-in=«none»` · `by=program-rooms`)으로 실린다. 못 놓은 역할·집 상한은 턴 기록 `v2.program-gap` |

**재는 법(모델 없음).** `bun scripts/qa/assistant-v2/purposeBuild.mts <out> --from <project.json> | --world <id> [--talk]` 가 청사진 하나를 실제 동사로 지어 저장하고,
`purposeProbe.mts <[이름=]project.json>… [--json] [--mark dir]` 가 저장본에서 잰다. 맵의 꼬리표를 읽지 않고 보이는 사실로 잰다(main 에서 지은 판과 같은 자):
건물 = 칩셋이 선언한 입구를 가진 건물, 들어감 = 문이나 문 앞에 이동이 있다, 문 앞 사람 = 문 앞 칸 둘레에 사람이 선다, 채움 = 나머지,
길 몫 = 들어온 칸에서 할 일(이동 칸·사람·단계 이벤트·역할 건물 문 앞)까지의 가장 짧은 길을 합친 칸 ÷ 걷는 칸. `--mark` 는 그것을 맵 그림 위에 그린다.

**전/후(같은 청사진·같은 씨앗 — main `d643c9b7b6`(그 뒤 `03a604e917` 까지 빌더는 그대로) 대 이 변경).** 그림 `~/claude-viz/av2-purpose.html`.

| 청사진 | 바깥 넓이 | 걷는 칸 | 건물 | 들어감 | 문 앞 사람 | 채움 | 길 몫 | 이야기 쪽 자(밟는 칸 · 단계 하나당 걸음) |
|---|---|---|---|---|---|---|---|---|
| fun-x1(Terra 청사진) | 8252 → 4662 | 5801 → 3365 | 57 → 14 | 1 → 4 | 0 → 2 | 56 → 8 | 7% → 8% | 5% → 6% · 44 → 29 |
| jrpg-w3(Terra 청사진) | 8252 → 4962 | 5801 → 3596 | 57 → 16 | 2 → 5 | 0 → 3 | 55 → 8 | 6% → 8% | 5% → 6% · 39 → 27 |
| 모델 없는 청사진 ① | 8252 → 4847 | 5801 → 3508 | 57 → 15 | 2 → 5 | 0 → 2 | 55 → 8 | 7% → 8% | 6% → 8% · 62 → 46 |
| 모델 없는 청사진 ②(사람 더) | 8252 → 5034 | 5801 → 3641 | 57 → 18 | 2 → 5 | 0 → 5 | 55 → 8 | 8% → 10% | 8% → 7% · 51 → 31 |

장소 크기: 오아시스 44×36 → 32×24(건물 3)·35×24(건물 4), 바자르 46×34 → 37×18·42×23(회당이 서면), 대상 숙소 40×34 → 36×27, 궁전 48×40 → 40×33(담 밖 집 줄이 서면 40×38), 피라미드 48×38 → 36×26.

**나가는 길(같은 PR 의 둘째 판).** 첫 판의 36×29 궁전에서는 나가는 길이 어느 변에도 서지 못해(담 밑 네 줄 · 오벨리스크) 궁전↔피라미드 출구가 맨 가장자리 칸으로 떨어졌다(`exitProbe.mts` 길 위 8/8 → 6/8).
길 띠가 다른 변의 가장자리 줄에서 세 칸 안에 붙으면 길섶 칸이 그 변의 넓은 «길 입구»로 읽히는 것도 같은 뿌리다(`composerExitRoads.ts` `EDGE_MARGINS`). 그래서 목적표 판의 성벽 종류는 담 밑에 여덟 줄(궁전)·양옆에 다섯 칸을 남기고,
피라미드의 무너진 신전 터는 가장자리에서 세 칸 물린다. 네 판 모두 출구 8/8 이 길 위 · 길 폭 전체다(전 32/32 → 후 32/32). 시험이 다섯 종류 × 동·서·북에서 «주문받은 변에 길 입구가 있고 어느 입구도 6칸을 넘지 않는다»를 본다.

**피라미드 남쪽 탑문(셋째 판 — 명세 은행이 잡은 것).** 탑문을 마지막 줄에서 한 줄 띄워 세워, 남쪽으로 이은 출구 네 칸이 문 그림 바로 밑 맨바닥에 놓였다 — 출하 검사 `entrance-off-art` 4건
(은행 fun-x1 출하 차단 0 → 5 · jrpg-w3 3 → 5). main 의 은행 판에서 안 보였던 것은 야영지의 다진 땅이 서쪽 가장자리에 닿아 출구가 우연히 그리로 갔기 때문이고(목적표 판에는 야영지가 없다),
main 에서도 남쪽으로 이으면 같은 결함이 났다. 목적표 판의 탑문은 맵의 마지막 줄에 선다 — 문 구멍 두 칸이 곧 나가는 칸이고(문 그림 칸), 넘어온 사람은 문 안 한 칸 위에 선다.

**정직한 한계.**
- **이야기 쪽 자로는 길 몫이 거의 그대로다(5~8% → 6~8%).** 맵이 40%쯤 줄면서 길도 같이 짧아졌다(단계 하나당 44 → 29걸음). 맵마다 꼭 들를 곳이 하나쯤인 것은 그대로라 걷는 칸은 단계 하나당 834 → 481칸이다(가게·여관·알현실까지 세면 337칸). 더 올리려면 장소마다 할 일이 늘어야 한다(곁가지의 상자·적, 역할 없는 지나가는 장소 없애기 — 이야기 쪽 제안).
- **종류를 이루는 것은 줄지 않는다.** 오아시스의 못과 둘레 모래(길 곁 3칸 안 25%), 성벽 사각, 대피라미드·무너진 신전 터. 이 아래로 줄이려면 배치를 새로 짜야 한다.
- 대상 숙소 방 줄은 한 건물이라 채움 방 셋이 잠긴 채 남는다. 빌더가 지은 알현실에는 사람이 없다. 청사진이 묘실을 적지 않으면 피라미드 입구에 빈 묘실이 달린다.
- 찻집은 바자르에만 선다(얼굴 키트가 6칸 폭 회당). 한 바자르에 찻집이 둘이면 둘째 회당이 집 줄 자리를 넘겨 못 놓일 수 있다(`unplaced` 로 돌아온다).
- **다른 세계는 그대로다.** `WorldSetting.program` 이 없는 세계는 예전 크기로 짓는다. 다음 차례: 북방 설원·선사 시대. 조선·마법 학교는 건물 입구 선언(0개)부터, 추격 게임의 숨을 가구는 역할 `hide` 로(방마다 덧대지 않는다).

시험: settlementProgram 계약(예산) · `test/desertProgramCompose.test.ts`(구성기·도구) · aiV2Program 계약(계획 · 실제 동사로 지어 방·세는 맵·검수 그림·사람 자리·가게/여관 주인).

## 단계 종류 — 사람·싸움·퍼즐·고르기를 청사진이 정하고 함수가 짓는다 (2026-11-10)

**문제(오너 2026-11-10 「재미도 재민데」).** Terra 38판 눈가림 판정(Opus) 재미 2.79/10 — 선택 0.26/3 · 다시 하기 0.16 · 보상 0.88 · 성장 1.03 · 인물 1.08 · 퍼즐 1.14.
청사진 단계가 전부 «X 를 살펴보았다 → 『Y』를 알아냈다» 였다. `build_blueprint_path` 가 단계마다 같은 줍기 고리(pickup)를 지었고, 사람·싸움·고르기는 모델이 `upsert_event` 로 손수 짜야만 생겼다(값싼 모델은 안 짠다).
세계 장소(구성기 맵)에는 적도 상자도 없었다 — 버들항 던전 빌더만 뒤에서 채웠다.

| 무엇 | 어디 | 규칙 |
|---|---|---|
| 단계 종류 `steps[].kind`·`who` | `gameBlueprint.ts` `STEP_KINDS` | talk(사람이 제 말로 다음 실마리를 준다) · find(조사·줍기) · battle(이겨야 넘어간다) · puzzle(번호 자물쇠) · choice(고른 것이 뒤에 보인다). 안 적으면 종전대로 낱말로 추정한다 |
| 섞임 검사 `stepMixProblems` | `blueprint.ts` → `write_blueprint` | 사람 단계(talk·choice) 2개 이상·서로 다른 사람 2명 · 싸움 1개(추리·연애·퍼즐·공포·방탈출 장르는 빼고) · 퍼즐이나 고르기 1개 · find 3연속 금지 · talk/choice/battle 에 `who`. 세계 게임은 장소 검사와 같은 두 번, 그 밖은 얇은 청사진 거절과 같은 한 번만 돌려보낸다(다시 쓰는 청사진·한 방 게임은 안 본다) |
| 대사 `build_blueprint_path{steps:[{id, lines, winLines, choices}]}` | `blueprintPath.ts` `pathTextProblems` | 사람 단계에 대사가 없거나 고르기에 `choices` 가 없으면 한 번 돌려보낸다(이미 명령이 있는 단계 이벤트는 안 묻는다). 두 번째는 받은 글로 짓고 빈 대사는 «(○○와 이야기를 나누었다.)» 서술 한 줄로 채운다(`playerLines.ts` `wordlessLine` — `action` 을 읽히지 않는다, 2026-11-12) |
| 사람 고리 | `puzzle.ts` `ChainLink.person·speaker` | 캐릭터 칩(`personGraphicFor`)으로 서고 그 이름으로 말한다(«(» 로 시작하는 줄은 서술). 대사를 받았으면 «『…』을 알아냈다» 토큰 줄을 붙이지 않는다. 다시 말 걸면 마지막 대사 |
| 고르기 | `ChainLink.choice`·`variants` | 고른 것마다 스위치. 길은 어느 것을 골라도 이어지고, 엔딩 직전에 고른 것의 `later` 한 줄이 갈린다 |
| 싸움 | `ChainLink.battle`·`foeTroop` | 대사 → 전투(도망·패배 불가) → 이긴 갈래에서만 `winLines`·보상·엔딩. 상대는 시작 파티에 맞춘 사본 무리(마지막 싸움 = 보스, 앞 싸움 = 중간 보스)이고 앞장선 적 이름이 `who` 다(원본 DB 적은 그대로) |
| 사물 고리 | `ChainLink.thing` | find·puzzle 단계는 그림 없는 칸을 기본 주민 칩으로 세우지 않는다(`upsert_event` 의 «머리 명사가 사물 목록에 없으면 사람» 기본값을 피한다) |
| 자리 `spotFor` | `blueprintPath.ts` | 낱말이 그 맵의 물건을 가리키면 그 앞. 종류를 적은 청사진에서 낱말이 없거나(사람) 못 찾으면 들어온 칸에서 먼 정도(싸움 0.92 · 사람 0.45 · 사물은 단계마다 다르게)로 길을 막지 않는 칸 — 못 찾은 낱말의 기본 자리는 맵 구석이었다 |
| 세계 장소 채우기 | `worldPopulate.ts` | ★(위험한) 종류의 구성기 맵에 보이는 적 1~3(맵 넓이)과 보물상자 하나를 들어온 칸에서 먼 쪽에. 잇기가 끝난 뒤 `session.buildPlaces` 끝에서 돈다. 되풀이 안전(이벤트 id). 빌더가 ★ 맵에 `mapRole` field/dungeon 을 적는다 — 이름에 «도시»·«마을» 이 들면 `place_field_enemy` 가 마을로 보고 거절했다 |
| 사람 칩 고르기 | `people.ts` `pickPersonGraphic` | 몬스터 수집 전용 칩(Scarloxy)은 몬스터 수집 게임이 아니면 고르지 않는다 — 도구 실행 구간 밖에서는 카탈로그 필터가 없어 그 칩이 뽑혔고 뒤이은 `upsert_event` 가 «몬스터 수집 잠금» 으로 거절돼 경로 전체가 안 지어졌다 |
| 사람이 서로 달라 보이게 | `people.ts` `pickPersonGraphic` · `personName.ts` `personGraphicFor` | 역할 낱말을 못 알아들은 이름(«족장 바라»·«무당 누리»)은 순위 1등 고정이 아니라 사람 칩 전체(«마을 사람» 60)에서 이름 해시로 돌려 고른다 — Terra fun-w2 에서 사람 다섯이 모두 「중년 남성 주민」이었다. 다른 맵에서 이미 쓴 칩은 뒤로 밀고(+8), 아이 칩은 아이라고 했을 때만. 같은 이름의 사람이 게임 어디엔가 이미 서 있으면 그 모습을 그대로 쓴다 |
| 싸우는 상대의 맵 그림 | `blueprintPath.ts` `foeGraphic` → `ChainLink.graphic` | 그 무리 앞장선 적의 전투 그림에 대응하는 필드 그림(보이는 적 `place_field_enemy` 와 같은 규칙: 걷기 칩, 없으면 전투 도트 그대로). 그런 그림이 없을 때만 사람 칩 — «늪의 송곳니»(짐승)가 주민 칩으로 서 있었다 |
| 할 일의 장소 검사 | `judge/todoChecks.ts` `checkPlace` | 세계 청사진 `places` 에 적힌 맵은 그 종류로 지은 장소다 — 이름 낱말로 추정한 종류(「속삭임 숲」 = 들판)가 할 일의 종류(던전)와 달라도 통과. Terra jrpg-w2 에서 지은 deep-forest 를 «looks like field — not a dungeon place» 로 거절해 끝내기가 막혔다 |

| 단계 글은 청사진에 남는다 | `GameBlueprintStep.text`·`keepStepText` | `build_blueprint_path{steps}` 가 받은 대사·고를 것·승리 대사를 청사진 단계에 남긴다. 한 단계만 고쳐 다시 불러도, 다음 턴에 불러도, 끝맺음이 자동으로 다시 지어도 나머지 단계의 글이 남는다. `write_blueprint` 다시 쓰기는 같은 단계(id·종류·사람)의 글을 물려받는다 |
| 마지막 단계 | `puzzle.ts` ending 고리 | 마지막이 고르기면 엔딩 이벤트에서 고르고(고른 것의 스위치 → 결말 줄 → 엔딩), 마지막이 사람·싸움인데 대사가 없으면 «살펴보았다»·엔딩 글을 그 사람 입으로 말하지 않는다(서술로 열고 엔딩 글은 이긴 뒤 서술 `closeLines`) |

**재는 법.** `DUMP_STEPS=1 bun scripts/qa/assistant-v2/worldProbe.mts <outDir> [세계…]` 가 종류를 섞은 청사진(talk·find·choice·puzzle·battle·find)으로 열 세계를 짓고 단계 이벤트의 명령을 찍는다.
2026-11-10: 열 세계 모두 경로가 엔딩까지 이어졌고(막힘 0) 대사 없는 첫 호출은 돌려보내졌다. 재미 점수(눈가림 판정) 재측정은 아직 하지 않았다.

**알려진 한계.** 고르기는 결말 한 줄만 바꾼다(엔딩 자체는 하나). 싸움 상대의 맵 그림은 전투 그림에 대응하는 필드 그림이 있을 때만 그 그림이고 없으면 사람 칩이다. 종류를 두 번 돌려보낸 뒤에도 안 섞은 청사진은 종전대로 짓는다(함수가 종류를 지어내지 않는다).
싸움은 장르·요청이 모험·RPG·액션 쪽일 때만 요구한다(`wantsBattle`). 몬스터 수집 요청의 첫 턴(아직 몬스터 게임 증거가 없는 프로젝트)에 v2 빌더가 세우는 사람은 Scarloxy 트레이너 칩을 못 받는다(`pickPersonGraphic` 은 요청 글을 모른다).

## 잠김 글·목표 대상은 실제 조건에서 나온다 (2026-11-11 눈가림 플레이 fun-x1-gatefix · fun-w3)

눈가림 판정자가 적은 것: 수호자를 이긴 뒤 봉인이 «수호자의 시험을 먼저 통과해야 한다» 고 했고(실제로는 같은 방의 4826 쪽지를 한 번 더 읽어야 했다),
목표가 «번호 쪽지를 살펴보자» 인데 화살표는 «별의 봉인» 을 가리켰고, 곁 퀘스트의 도착 칸(`ev_q_*_reach*`)을 밟으면 본편 목표 줄이 «「하산」을 찾아가자» 로 바뀌었다.

만든 호출(fun-x1 턴 001 #8): `build_blueprint_path{steps:[… {id:"s3", lines:["(낡은 기록에 적혀 있다. 별의 봉인을 여는 숫자는 4826.)"]} … {id:"s6", lockedLines:["(수호자의 시험을 먼저 통과해야 한다.)"], code:"4826"}]}`
→ 「… s5 모래 수호자 → (단서) 번호 쪽지(clue ← 수호자 격파) → s6 별의 봉인(code 번호 4826 ← 별의 봉인 번호)」.

- **번호를 앞선 단계 어디서든 알려 줬으면 쪽지를 끼우지 않는다**(`story/blueprintPath.ts` `told`): 바로 앞 고리만 보던 것을 앞선 고리 전부(고르기 답 포함)로 넓혔다. 사슬은 순서대로만 열리므로 그 단계에 닿은 플레이어는 그 대사를 지났다. 모델이 code 를 안 준 판의 번호 찾기(`told0`)도 앞선 단계 전부의 대사를 읽는다.
- **함수가 조건을 바꿨으면 모델의 잠김 글을 쓰지 않는다**(`modelLocked`): 모델의 `lockedLines` 는 청사진의 needs 를 보고 쓴 글이다. 단서 고리를 끼워 그 단계의 조건이 단서가 되면 조건에서 지은 글(«번호를 알아야 열 수 있을 것 같다»)만 쓴다. 스키마 글도 «this step's own needs (never another step)», 번호는 «an earlier step's lines» 로 고쳤다.
- **옛 판 고치기**(`story/blueprintPathGates.ts` `dropWrongPrerequisiteLinesIn`, 끝맺음 `point-locked-pages` 앞): 잠김 페이지의 줄이 다른 청사진 단계의 머리 낱말을 대면서 실제로 그 조건을 켜는 이벤트는 대지 않으면 그 줄을 뺀다(다 빠지면 «아직은 손댈 수 없다.»). 남은 안내는 `pointLockedPagesIn` 이 실제 조건에서 덧붙인다.
- **목표 꼬리의 대상은 글이 부른 것이다**(`judge/objectiveRoutes.ts` `boundTarget`): 꼬리를 다시 쓸 때 «다음 청사진 단계» 로 바꾸던 것을, 글이 조사(을/를/에게/한테/께)를 붙여 부른 이벤트가 하나면 그 이벤트, 아니면 꼬리에 적혀 있던 이름의 이벤트로 묶는다. 둘 다 없을 때만 종전 규칙.
- **곁 퀘스트 페이지는 본편 이정표가 아니다**(`judge/discoverability.ts` `sideQuests`): 퀘스트의 스위치·변수를 그 퀘스트의 이벤트(의뢰인 · `ev_<key>_*` · 단계 대상)만 읽으면 본편이 아니다. `storyEvents`·`staleMilestoneTargets` 가 건너뛰어 목표를 걸지 않고, 걸려 있던 «「…」을 찾아가자» 는 `shipObjectiveDefaults.dropSideQuestObjectives` 가 뗀다(퀘스트 안내는 퀘스트 기록이 한다).

재기(모델 없음, `bun scripts/qa/assistant-v2/storyCoherenceProbe.mts facts|fixture|pacing`):

| | 틀린 선행 조건 | 글≠꼬리 대상 | 곁 퀘스트가 건 목표 |
|---|---|---|---|
| fun-x1 저장본 | 1/15 | 1 | 12 |
| fun-x1 끝맺음 재생(지금 코드) | 0 | 0 | 0 |
| fun-w3 저장본 → 재생 | 0 → 0 | 0 → 0 | 3 → 0 |
| fun-x1 첫 턴 청사진을 빈 프로젝트에 다시 지음(main → 지금) | 1 → 0 | 1 → 0 | — |

다시 지은 판은 고리가 8 → 7(«(단서) 번호 쪽지» 없음, `s6 별의 봉인(code 번호 4826 ← 수호자 격파)`). 재생 뒤에도 자동 플레이 엔딩·다시 읽기 성공. 화면 미검증(그림은 바뀌지 않는다 — 대사·목표 줄).
시험 aiV2StoryCoherence 계약.

## 함수가 지은 것을 검사가 모델에게 돌려보내지 않는다 (2026-11-10 Terra 두 판 + 독립 검토)

첫 턴 도구 195회 가운데 `get_event` 29·`patch_event_page` 30·`todo` 58 은 대부분 **함수가 지은 글을 다른 검사가 «고쳐라» 로 돌려보낸** 일감이었다(끝맺음 관문 항목 31~35개 중 `[scene repeat]` 가 20개 안팎).
같은 층의 두 규칙이 서로 반대로 당기면 모델이 그 사이에서 호출을 쓴다 — 함수가 일부러 지은 것은 그 검사가 알아보게 한다.

| 무엇이 돌았나 | 고친 곳 |
|---|---|
| 단서 다시 읽기 쪽(«다시 살펴본다.» + 원래 글 — 2026-10-30 판정 major 로 넣은 것)이 `[scene repeat]` | `rereadPage.ts` 표식 줄 · `sceneCraft.ts` 가 그 쪽을 세지 않는다. 사람은 «(다시 묻는다.)» + 했던 말 |
| 길목·잠긴 집 문·막힌 길 표지(같은 관문의 여러 칸), 남은 단서 줄(«· 아직 …»), 길 안내 줄(«「X」은 … 에 있다.»)이 `[scene repeat]` | `sceneCraft.ts` `BUILT_SIGN_EVENT`·`BUILT_HINT_LINE` |
| `set_objective` 의 「시작 목표」(빈 action 쪽)가 `[게임 검사 보임]` «맨땅» → 조수가 그 위에 물건을 찍음 | `gameChecks.ts` — 명령이 있는 action 쪽만 조사 쪽 |
| 퀘스트 도구의 진행 변수 `var_<key>_progress` 가 `[게임 검사 깃발]` «아무도 읽지 않는 변수» | `gameChecks.ts` — 등록된 퀘스트의 진행 변수는 뺀다 |
| 모델이 장르를 「증기 도시 미스터리」로 적자 추리 사건 세우기가 돌아 기관실에 여관 용의자 셋과 알리바이가 섬 | `mysteryCase.ts` `isMysteryBlueprint` — 요청이 미스터리라 했거나 청사진에 범인·추리·탐정·용의자가 있을 때만 |
| 독립 검토자가 자리표시 시작 맵 은퇴를 «시키지 않은 삭제» 로 막아 조수가 「빈 맵」을 다시 만듦 | `advisor.ts` `isPlaceholderRemoval` — 그 맵만 말하는 삭제는 참고(그 맵 안의 것을 지운 삭제는 그대로 막음) |
| 화면 검수 «방이 휑하다» 가 방 짓기 역할표 없는 칩셋 맵에도 `dress_room` 을 권함, 할 일 글이 잘려 동사가 안 보임 | `vqa.ts` `vqaDefectLine(d, i, project)`(roomSpecOf 로 판정) · 실행기 `clipDefectLine` |

독립 검토(Opus 5.5 high, 읽기 전용)가 짚어 같은 변경에서 고친 것: 버들항 세계에 실내 종류가 없어 «촌장의 집» 이 포구 마을로 메워짐(실내 종류 house·inn·shop, 메우기의 실내 이름 힌트) ·
«저택 탈출»·«탐정»·«카페 경영» 요청이 열쇠 해시로 선사 시대 세계를 받음(`fitsAnyWorld` — 무엇이든 좋다는 요청과 모험·RPG 요청만) · 갇힌 방 게임은 세계를 쓰지 않음 ·
세계 없는 게임의 청사진에 `places` 가 남아 끝맺음이 같은 장소를 한 번 더 지음 · 설계자 청사진(`OPRN_V2_BLUEPRINT_DESIGNER`)에서 세계 카드만 실리던 반쪽 상태 · 세계 시험이 vitest 15초 상한을 넘음(느린 시험에 상한을 주고 경로 시험은 세계를 짓지 않게).

## 짧은 게임에서도 레벨이 오른다 — 곡선 바닥은 길 위 경험치로 (2026-11-11 눈가림 플레이 fun-x1-gatefix)

판정자: «EXP 677 을 얻어도 L1». 기본 곡선(extra 677)은 Lv2 까지 678 이다. 곡선 맞추기 `pathBattleBudget.fitFirstLevelUp` 은 첫 길 전투 경험치가 108 이라
(108/678 = 0.159 < 고정 바닥 1/5) 손을 뗐고, 전투 이벤트를 다 이겨도 Lv1~2 였다.

- 줄이는 바닥을 고정 비율에서 **«길 위 전투를 다 이겨도 8레벨까지»**(`MAX_PATH_LEVELS`)로 바꿨다 — 길 위 경험치 합(`pathExp`)을 넘겨받는다. 넘기지 않는 호출은 그 전투 하나를 길로 본다(고정 바닥 `MIN_CURVE_FACTOR` 는 없앴다 — `aiV2StageWrites` 의 「fitFirstLevelUp touches only the starting party」 가 이 바닥 때문에 실패하고 있었다).
- 맞추는 전투는 «첫 이벤트» 가 아니라 **길 위에서 경험치가 가장 작은 전투**다. 맵의 이벤트 순서는 만나는 순서가 아니라서(다시 놓은 적은 목록 끝) 보스가 «첫 전투» 로 잡히면 곡선이 덜 줄었다.

재기(저장본을 끝맺음에 다시 통과시킨 뒤 길 위 전투 경험치로 오르는 레벨): fun-x1 저장본 곡선 extra 677 · 단계 전투만 Lv1 · 전부 Lv2 → 끝맺음 재생 extra 79 · Lv3 · Lv5. fun-w3 저장본 Lv1 · Lv1 → extra 79 · Lv3 · Lv4. 자동 플레이 엔딩·다시 읽기 성공.
레벨이 빨리 오르는 쪽이라 길 위 전투 예산(시작 레벨로 잰다)은 그대로 성립한다. 시험 aiV2PathLevels 계약.

## 완료 판정 — 화면 검수는 «건넨 막음»만 완료를 막는다 (2026-11-11 리팩토링 B2)

근거: Terra 최종 두 판 여섯 턴(`jrpg-w3`·`fun-w3`, 2026-11-10) 끝의 막힘 51건 가운데 50건이 화면 검수 항목이고 43건이 «다듬기» 급이었다. 2~3턴은 도구 200회를 쓰고 막힘 수가 그대로였다.
구조 재점검 2절(`http://mdc-server:18301/assistant-structure-review.html`). 아래 규칙이 `vqaActionable`·`vqaRepeated`·`vqaShouldContinue`(위 «화면 검수 결함 나누기» 줄의 옛 이름)를 대신한다.

**규칙.** 완료 = 열린 항목 0 · 기계 확인 ✗ 0 · 남은 문제 0 · **완료를 막는 막힘 0**(`TodoStore.holds`).

| 화면 검수 결함 | 어디로 | 완료를 막나 |
|---|---|---|
| 모델 밖(런타임·빌더 몫 — `vqaClassify`) | 장부(`v2.vqa.outside` + 최종 보고 «화면 검수 장부») | 아니오 |
| 막음 급, 모델이 고칠 것 | 할 일 항목. 한 번 건넨 뒤 다음 판에도 그대로면 그 항목 자신의 글로 막힘 | **예** — 모델이 받아 본 뒤 남았을 때만 |
| 다듬기 급, 고치는 호출이 있음(`vqaFixCall`: 빈 방·빈 맵·타이틀 그림·모델이 지은 오프닝) | 할 일 항목(`severity: "polish"`)으로 한 번 | 아니오 — 남으면 표에 «다듬기 남음», 다시 열지 않는다(다음 턴 «계속»에서도) |
| 다듬기 급, 고치는 호출이 없음 | 장부 | 아니오 |
| 다시 찍어 볼 판이 남지 않은 판(다듬기 3판·막음 5판)의 새 다듬기 | 장부 | 아니오 |
| 다시 찍어 볼 판이 남지 않은 판의 새 막음(모델이 고칠 것) | 최종 보고 «건네지 못한 화면 검수 막음»(`vqaUnofferedBlockers`) — 할 일 항목은 아니다 | **예** — 알려진 막음이다. 다음 턴의 화면 검수가 할 일로 건넨다 |

모델이 받아 보기 전에 코드가 닫은 화면 검수 항목(`closedBy: auto` 이고 재주입에 실린 적 없음)도 막힘으로 세지 않는다(표에 «건네지 못함»). 검수자가 틀렸으면 조수는 그 항목을 `drop`(이유) 한다.
조수 항목·함수 검사·비평 항목의 막힘은 종전대로 완료를 막는다.

**같이 고친 것.**

| 무엇이 틀렸나 | 고친 곳 |
|---|---|
| «두 판 연속 그대로» 가 위치 글+결함 글의 낱말 3개 겹침이라, 같은 그림의 서로 다른 결함이 위치 접두어(맵 이름·시작 칸 주석)만으로 모두 «그대로» → 모델이 손대기 전에 옆 항목의 이유로 막힘 | `vqa.ts` `vqaSameDefect` — 같은 대상(종류+ref)이고 **결함 글끼리** 글자 두 개 조각 겹침(Dice) 0.5 이상. 판 기록의 다시 쓴 같은 결함은 0.57 이상, 같은 맵의 다른 결함은 0.36 이하 |
| 오프닝 애니메틱 그림에 대상 ref 가 없어 오프닝 1/4 와 4/4 가 같은 대상 | `vqaShotPlan` — 애니메틱 그림의 ref = 장면 id |
| 항목 열쇠가 `vqa:판:순번` 이고 턴마다 1판부터라, 이어 받은 항목 내용이 다른 결함으로 덮임(1턴 v16 «오프닝 빈 블록» → 2턴 v16 «시작 칸이 맵 밖») | `turn/vqaItems.ts` — 열쇠 = 대상 + 결함 글 해시. 화면 검수 항목의 내용은 바꾸지 않는다(`TodoStore.append`) |
| 같은 맵 조각 오프닝을 검수자가 한 판은 «모델 밖», 다른 판은 «막음»으로 올림 | `vqaClassify` — 장면 id 가 `bp-open-`(끝맺음 단계 `applyBlueprintOpening` 이 지은 것)이면 글·급에 상관없이 `builder-opening`(모델 밖). 그 그림들은 그림 수 상한에서 맨 뒤로 민다 |
| 모델이 `author_opening_stage` 로 무대를 지어도 검수자는 옛 맵 조각만 봄 | `vqaShotPlan` — `opening.stage` 가 있으면 그 칸 둘레 24×14칸을 찍는다(ref `stage:<mapId>:<eventId>`) |
| 화면 검수는 맵 조각 오프닝을 막고 → 조수가 오프닝을 끔 → 출하 관문이 «오프닝 없음», 검토자가 «보고와 반대» | 오프닝 결함의 고치는 호출은 무대(`author_opening_stage`)이고 «끄지 마라»를 적는다. 출하 검사 `opening` 줄에서 «끈다»를, `opening-no-place` 줄에서 맵 조각 깔기 권고를 뺐다 |
| 독립 검토자가 출하 차단을 다시 막음으로 붙여(`withShipBlockers`), 관문이 기존 결함으로 면제한 것까지 비평 항목이 됨 | 출하 차단은 끝맺음 관문만 본다(면제 규칙도 `splitPreexisting` 하나). `withShipBlockers` 삭제 |
| 검수자가 줄인 맵 그림에서 크기를 어림해 «시작 칸 19,35 가 약 30×25칸 맵 밖»(실제 44×36) | 맵 그림 이름표에 칸 수(「맵 «별샘 오아시스» (44×36칸 · …)」) + 지시문 «칸 수를 그림에서 어림하지 마라» |
| 고치라고 건넨 뒤 프로젝트가 안 바뀌었는데 조수가 «끝»으로 표시한 항목이 ✓ 로 남음 | `closeVqaUnchanged` — 다시 찍지 않고 건넨 항목을 그대로로 닫는다 |
| 사라진 결함의 항목이 막힘으로 남음 / 그림 수 상한으로 안 찍힌 맵의 결함이 «사라짐» | `noteVqaRound` — 그 대상을 이번 판이 찍었을 때만 사라졌다고 본다. 사라졌으면 막힌 항목도 닫는다 |

코드: `src/ai/v2/turn/vqaItems.ts`(장부 `VqaFinding` · `noteVqaRound` · `closeVqaUnchanged` · `vqaLedgerLines` · `vqaUnofferedBlockers`), `src/ai/v2/judge/vqa.ts`, `src/ai/v2/judge/finalReport.ts`, `src/ai/v2/loop/todoStore.ts`(`holds` · `markOffered` · `byKey`).
시험: aiV2VqaJudge 계약 · aiV2FinalReport 계약(결함 글은 판 기록 그대로).
아직 아닌 것: 화면 검수 분류의 나머지는 여전히 검수자 글의 낱말로 가른다. (턴 사이 기억은 아래 절.)

## 앱 재시작 뒤 이어 하기 — 적용 호출 키를 프로젝트와 같이 싣는다 (2026-11-26, #5239 B안)

앞 단계(#5238): 실행 도중 앱이 꺼지면 다시 켰을 때 요청과 «중단됨 · 다시 보내기»만 남았다. 다시 보내기는 처음부터 다시 해서 이미 적용된 단계를 두 번 할 수 있었다.

**무엇을 언제 저장하나** (`src/ai/piAgent/runResume.ts`):

| 때 | 어디에 | 무엇을 |
|---|---|---|
| 실행 시작 | 대화 기록 끝 «실행 중» 표지 `agent_run:in-flight {json}` (화면에 안 보인다) | 이어 하기 열쇠·요청 글·모드·맵·시작 시각 |
| 쓰기 도구가 프로젝트를 바꿔 체크포인트를 보낼 때마다 | 그 체크포인트의 `project.assistantTodo.memory.resume` | 그 호출의 멱등 키(도구 + 키를 정렬한 인자 해시, `todoId` 빼고) — 할 일 목록도 같이 실린다(`stamp`) |
| 끝(성공·실패·중지) | 대화 기록 | 표지 없는 기록으로 덮는다 |

왜 프로젝트에 싣나: 편집기는 ACK 된 체크포인트를 저장본으로 남긴다. 적용 기록이 그 프로젝트 안에 있으면 «저장된 프로젝트»와 «적용된 단계»가 항상
같은 순간의 것이다(원자적). 따로 두면 자동 저장 전에 꺼졌을 때 «적용했다»는 기록만 남아 그 단계를 잃는다. 크기는 호출 300개 상한(넘으면 오래된 것부터 버리고
`v2.resume.trimmed` 경고), 표지의 요청 글은 4000자까지 — 체크포인트 줄에는 수 KB 만 더해진다. 싣지 못하면 `v2.resume.record_failed`.

**다시 켰을 때.** 표지가 남아 있고 단일 실행이면 «이어 하기»(`ai-run-resume`)·«다시 보내기»(`ai-run-resend`)를 보인다. 알림의
`data-applied` = 프로젝트 기억의 열쇠가 표지 열쇠와 같을 때의 적용 수(다르면 0 — 그 기억은 앞서 끝난 실행 것이다).
«이어 하기»는 평소 전송 경로(맵 소유권·분류 그대로)로 `«원래 요청» … 이어서 해 줘.` 를 보내고 요청에 `resume: { key: 새 열쇠, from: 옛 열쇠 }` 를 싣는다.
마지막 문장이 «계속» 판정을 켜 할 일 목록이 아래 규칙대로 되살아난다.

**중복 적용 막기.** 워커는 `from` 이 프로젝트 기억의 열쇠와 같으면 그 적용 키를 건너뛸 집합으로 두고(`v2.resume.restore`), 같은 키의 호출을
**한 번** 실행하지 않고 «Already applied» 글을 돌려준다(`v2.resume.skip`, 실행기 `wrapTool`). 앞 실행의 적용 키는 새 기록에 이어 붙는다 — 두 번 꺼져도 유지.
한계: 모델이 같은 일을 다른 인자로 부르면 키가 달라 막지 못한다 — 그건 되살아난 할 일 목록(끝난 항목은 끝난 채)과 기계 확인이 막는다.

**팀 실행(배정 단위).** 담당이 ok 로 끝낸 맵 배정(`agent_spawn` 의 맵 + `agent_done` ok, `noteTeamProgress`)을 표지 기록 `doneMaps` 에 남기고
배정이 끝날 때마다 표지를 다시 쓴다. 다시 켜면 지금 프로젝트에 있는 맵만 끝난 배정으로 센다(표지가 자동 저장보다 먼저 남을 수 있다). «이어 하기»는 요청 글에 끝난 맵 이름을 적고
`resume.doneMapIds` 를 싣는다. 팀 런타임 `startAssign` 은 팀장이 그 맵을 다시 맡기면 **한 번** 돌려보낸다(고칠 것이 있어 다시 맡기면 받는다, 검수 수리·자기 수리는 막지 않는다).
한계: 첫 MVP 팀(JRPG 모험·회상)은 다시 켜면 프로젝트가 비어 있지 않아 평소 경로상 v2 단일로 이어 간다 — 그때는 요청 글의 끝난 맵 목록이 중복을 막는다.
실행 단계가 워커 여럿(맵 묶음 병렬)이면 열쇠를 싣지 않는다.

## 턴 사이 기억 — 막힌 항목은 막힌 채로 이어 받는다 (2026-11-11 리팩토링 B4)

근거: Terra 두 판의 2~3턴은 도구 200회(그중 `todo` 69회·읽기 40회)를 쓰고 막힘이 9→8→7, 10→8→9 였다. 이어 받을 때 막힌 항목을 모두 «대기»로 돌리고
시도 수·실패 기록·막힌 이유를 지워, 턴마다 같은 항목을 처음부터 다시 다퉜다(구조 재점검 2-4절).

**규칙.** «계속» 요청이 앞 턴의 목록을 이어 받을 때(`TodoStore.restore(state, decide)`, 결정은 `turn/carryOver.ts`):

| 항목 | 이어 받는 모양 |
|---|---|
| 열린 항목 | 그대로 열림 |
| 막힌 항목 | **막힌 채로** — 시도 수·마지막 실패 글·부른 동사(`meta.tried`, 8개까지)·막힌 이유가 같이 온다 |
| 막힌 항목인데 대상(묶인 맵·이벤트, 장소 열쇠의 맵, 항목 글의 맵·이벤트 id)이 막힌 뒤로 바뀜(`meta.targetFp`) | 다시 연다(시도 수는 새로 세고, 마지막 실패와 부른 동사는 재주입 글에 «already tried in an earlier turn: …» 으로 실린다) |
| 막힌 항목인데 이번 요청 글이 그 이름을 말함 | 다시 열지 않는다(2026-12-01, §10 5번 — 요청 글에서 이름을 찾던 `namedByRequest` 를 지웠다). 조수가 `todo(op:"start")` 로 다시 연다 — 지시문의 «[Unfinished list from the previous run]» 줄이 그렇게 알린다 |
| 화면 검수 항목 | 대상이 바뀌어도 열지 않는다 — 이번 턴 화면 검수가 장부로 다시 본다(요청이 짚으면 연다) |
| 검토자·리드 항목(앞 턴의 보고를 두고 한 지적) | 뺀다 — 그 보고는 이제 없고 이번 턴 보고는 다시 검토한다 |

조수는 막힌 채 온 항목을 `todo(op:"start")` 로 스스로 다시 잡을 수 있다(새 방법이 있을 때). 새 목록(`init`)을 적어도 이어 받은 막힘은 지워지지 않는다.
기계 확인이 달린 막힌 항목은 종전대로 매 멈춤마다 다시 재서 ✓ 면 닫힌다.

**끝맺음 관문.** 이어 받은 막힌 관문 항목과 같은 문제가 이번 턴에도 나오면 새 항목을 만들지 않고 막힌 채 둔다(다시 다투지 않는다).
이번 턴 검사에 안 나오면 «기존 결함»으로 뺀다 — 관문의 기준(시작 저장본·이 실행이 지은 장소)이 옮겨 가 다시 나올 길이 없는데 막힌 채 두면 그 뒤 모든 턴이 미완료가 된다(`syncGateItems`).

**화면 검수 장부.** `assistantTodo.memory.vqa` 에 장부(결함·급·건넸는지·항목 연결, 40건까지)와 마지막으로 검수한 프로젝트 지문을 싣는다(`saveVqaBook`·`loadVqaBook`). 목록을 이어 받지 않는 턴에도 읽는다.

- 새 턴 1판에서 앞 턴에 건넨 결함이 다시 보이면 새 항목이 되지 않는다(이어 받은 항목이 그 결함이다). 검수자에게는 장부의 남은 결함을 «지난번에 짚은 것»으로 준다.
- 다듬기는 한 번 건넨 것으로 끝이다. 막음은 그 항목이 목록에 없을 때(목록을 이어 받지 않은 턴)만 다시 건넨다.
- 앞 턴이 판이 남지 않아 건네지 못한 막음은 새 턴이 건넨다 — 프로젝트가 앞 턴 검수 뒤로 그대로면 다시 찍지 않고 바로(`handCarriedBlockers`, 실행 상태 `v2.vqa.carried`).
- 프로젝트가 앞 턴의 마지막 검수 뒤로 그대로이고 건넬 것도 없으면 화면 검수를 돌리지 않는다(같은 그림이다).

**열쇠.** 검토자·리드 항목의 열쇠도 지적 글에서 만든다(`reviewKey`). 옛 `adv:차례:순번` 은 다음 검토의 다른 지적이 같은 열쇠를 받아 내용을 덮었다.

코드: `src/ai/v2/turn/carryOver.ts`, `src/ai/v2/turn/vqaItems.ts`, `src/ai/v2/loop/todoStore.ts`(`restore` · `loadMemory` · `noteTried` · `memory`), `src/ai/v2/judge/gates.ts`. 시험: `test/aiV2TurnMemory.test.ts`.
저장 크기(탐침): 막힌 항목 6개의 목록 1.4KB, 장부 4건 1.1KB.
아직 아닌 것: 세션 상태(지은 장소 설계 `session.places` · 그림 시도 `artAttempts` · 장소 고치기 판 수)는 여전히 턴마다 새로 만든다 — `edit_place` 가 다음 턴에 거절하는 것은 도구 줄기의 일이다.

## 옮기기는 좌표 없이도 된다 — `move_event` 의 dx,dy · where (2026-11-11, B3a)

구조 재점검 3-3: 화면 검수 결함에는 칸 좌표가 없는데 `move_event` 는 `x,y` 가 필수였다. Terra 는 「옮길 검증된 빈 바닥 좌표를 확인하지 못했습니다」로 막혔다.

- `move_event` 의 목적지는 셋 중 하나다: `x,y`(칸) · `dx,dy`(지금 칸 기준, 「두 칸 왼쪽」 = `dx:-2`) · `where`(자리 낱말). 답에 고른 칸(`x,y`)과 떠난 칸(`from`), 낱말을 어떻게 풀었는지(`how`)가 온다.
- `where` 는 `add_people` · `add_event` · `place_object` 와 같은 자리 규칙(`src/ai/v2/place/where.ts` `resolveWhere`)으로 푼다 — 걸어 닿고, 길·출구를 막지 않고, 가구·다른 이벤트·도착 칸이 아닌 칸. 옮기는 이벤트 자신의 칸은 빈 칸으로 본다(`exceptId`).
- 「촌장 옆」처럼 **다른 이벤트 이름**도 기준이 된다(`findEventBox`). 전에는 칩셋 이름표에 있는 물건만 기준이 됐다. 새 사람·사건을 놓을 때도 같다.
- 그 맵에 없는 낱말이면 옮기지 않고 거절한다(시작 근처로 보내지 않는다). 부르는 쪽은 글이 아니라 `WhereResolution.fallback` 으로 가른다.
- `x,y` 를 준 호출의 착지 규칙(`resolveEventPlacement`, 반경 3 자동 조정)은 그대로다.
- 자리 고르기는 `people.ts` 에서 `place/cells.ts`(칸 읽기) · `place/personSpot.ts`(실내 사람 자리 비용) · `place/where.ts`(낱말 → 칸)로 옮겼다.
- 증거: moveEventWhere 계약. 모델 없는 실행 — `dx:-2` (5,5)→(3,5) · `where:"촌장 옆"` → (8,4) · `where:"용의 둥지 옆"` 거절.

## 빈 야외 땅은 어느 칩셋에서나 읽고 채운다 — `find_empty_ground` · `furnish_outdoor_area` (2026-11-11, B3b)

구조 재점검 3-1: 빈 터 찾기는 바닥 이름표 다섯 가지(눈밭·사막 모래·재 덮인 풀·풀밭·모래 — 몬스터 수집 시트)만 땅으로 셌다. 설원·사막·스팀펑크 세계의 야외 맵 13장이 전부 「맨땅 0% · 빈 터 없음」(성공 표시)이었고, 같은 맵을 화면 검수는 「대부분 빈 모래 바닥」으로 막았다.

- 이름표를 모르는 칩셋(지역 바닥이 1/4 미만)은 **칸 정보**로 읽는다(`src/project/openGround.ts`): `tileMeta.role === "terrain"` 이고 걸을 수 있고, 실내 바닥·걷는 줄(길·보도·선로·다리·부두)·포장 바닥(포석·광장)·물·얼음이 아닌 칸이 빈 야외 땅(`open ground`)이다. 꼬리표는 칩셋 `tileMeta.tags` 의 낱말 그대로 맞춘다.
- 채울 것은 그 칩셋의 구조 키트 가운데 야외 소품(`ai.role === "prop"`, 실내·출입 가능한 것 제외, 3×4 이하)이다. 기본은 자연 소품(나무·덤불·바위)만 — 가로등·노점처럼 자리에 뜻이 있는 것은 모델이 `props:[이름…]` 으로 고를 때만 쓴다. `find_empty_ground` 가 그 칩셋의 소품 이름을 같이 준다.
- 구획 나누기·덩이·걷는 띠·문 앞 비우기·닿던 이벤트가 막히면 되돌리기는 몬스터 시트와 같은 코드(`kitAreaFurnish.ts`)다. 쓰임은 셋: 나무 덩이 · 소품 자리 · 덤불·바위 밭.
- 칸 정보(`role`)가 없는 시트(버들항·조선)는 옛 이름표 판독 그대로다 — 버들항은 `dress_beodeul_ground` 를 쓴다.
- 실측(모델 없음, 세계 셋의 야외 맵 12장): 전 `맨땅 0% · 빈 터 없음` 12/12 → 후 빈 터 4곳씩 찾고 한 번 호출로 맨땅 34~59% → 8~40%(구획 상한 12). 실내 12장은 그대로 빈 터 없음.
- 증거: `test/openGroundFill.test.ts`.
- 남은 것: `furnish_outdoor_area` 는 아직 v2 가 처음부터 싣는 도구가 아니다(`find_empty_ground` 만) — 요청 줄기의 도구 목록 작업에서 넣는다.

## 무대 오프닝이 기본 맵 조각 장면을 대신한다 — `author_opening_stage` (2026-11-11, B3c)

구조 재점검 3-2: 끝맺음 단계(`blueprint-opening`)가 맵 조각 장면(`bp-open-*`)을 스스로 깔고, 모델이 `author_opening_stage` 로 무대를 지어도 그 장면이 앞에 남았다. 화면 검수는 그 장면만 봤고(막힘 26건 중 10건), 모델이 그림 장면을 지우면 끝맺음이 「오프닝이 없었다」며 다시 깔았다.

- `author_opening_stage` 는 `bp-open-*` 장면을 걷는다(무대가 대신한다). 모델이 지은 그림 장면(제목 카드·CG)은 앞에 남는다. 답의 `replacedDefaultScenes` 가 걷은 수다.
- 무대가 있으면 `blueprintOpeningReplaceable` 은 다시 깔지 않는다 — 그림 장면이 0개여도.
- `x,y` 는 필수가 아니다. 생략하면 시작 맵은 시작 위치, 다른 맵은 가운데에서 가장 가까운 걸을 수 있는 빈 칸(자리 규칙 `resolveWhere`)을 도구가 고르고 답에 적는다.
- 판정 쪽(무대를 찍기, `bp-open-*` 결함을 모델 밖으로 빼기)은 B2(#4549)에 있다.
- 증거: openingStageReplacesDefault 계약. 모델 없는 실행(설원 세계): 기본 장면 4개 → 무대 호출 뒤 0개 + 무대, 끝맺음을 다시 돌려도 그대로.

## 기본 오프닝 · 화자 흉상 · 청사진 이어받기 · 화면 검수 안정화 (2026-11-11~16)

- **기본 오프닝 (`src/editor/tools/blueprintOpening.ts` · `openingAnimaticPreview.ts`):**
  - 새 게임부터 서 있는 사람(`standingPeople` · `castOf`, 장면당 8명)과 마지막 장면 주인공을 세우고, 배경은 자막 띠 사이(384×150)에 깐다. 자막은 `fadeOutMs: 0` 으로 장면 끝까지 유지하고 도트 무대 기본 전환은 `cut`.
  - 카메라 흐름(2026-11-29): 맵 화면 장면은 `set_opening_transition` 뒤에 `animate_opening_camera` 로 줌 1↔1.05 를 건다(`test/blueprintOpeningCast.test.ts`).
  - 검수 표본(`openingAnimaticPreview.ts`): 프레임 수 × 칸 높이 ≤ `PREVIEW_MAX`(512)로 맞추며, 클라이언트(`src/ai/piAgent/client.ts`)는 전송 전 PNG 크기를 검사하고 그리기(40s/290s)·응답 POST(30s/120s) 시한과 409 `render.dropped` 비차단 처리를 둔다.
  - 재는 법: `bun scripts/qa/assistant-v2/openingShots.mts <project|판 폴더> <outPrefix> [--rebuild]`.
- **청사진 이어받기 & 사슬 고리 (`story/blueprintCarry.ts` · `story/puzzle.ts` · `judge/shipChecks.ts`):**
  - `GameBlueprintStep.built {mapId, eventId, switchId?, itemId?}` 로 함수가 지은 이벤트를 추적해, 청사진을 다시 쓸 때(`write_blueprint` → `carryBuilt` → `settleCarriedSteps`) 같은 이벤트·스위치 ID 를 물려받고 빠진 단계는 정리한다. 사슬 스위치/변수 번호는 미사용 번호를 할당하고, `act-depth-min` 은 이미 `MIN_ACT_DEPTH+1` 이상이고 `walkBlueprint` 막힘이 없으면 재작성을 강요하지 않는다.
  - 엔딩 맺음 글은 설계 메모(`ending.how`)가 아니라 플레이어용 `ending.closing` 만 출력한다(`src/project/gameBlueprint.ts`, `story/shipDefaults.ts`).
- **화면 검수자 순서 & 할 일 요약 (`judge/vqa.ts` · `loop/todoStore.ts`):**
  - `vqaReviewerCandidates` 는 다른 계열 → 같은 계열 다른 모델 → 주 모델 순으로 시도한다(`LOCAL_CLI_REVIEWERS` Claude 검수자는 `claude-opus-5-5` medium).
  - 항목 단위 `todo` 조작(`start`/`done`/`block`/`drop`/`bind`)은 전체 목록 대신 세는 줄 + 대상 항목 + 열린 항목 8개만 반환해 컨텍스트 팽창을 막는다(`viewFocusEn`).
- **대사 화자 공용 흉상 (`story/speakerBust.ts` · `place/people.ts`):**
  - `bustOfChip` 이 칩 → 검토된 짝 얼굴 → 표정 세트(`shared-<줄기>-expressions-bust-base`)로 결정적으로 매핑하며, `settleSpeakerBustsIn` 이 `tools/context.ts finishContent` 와 끝맺음 `speaker-busts`(310)에서 화자별 흉상과 감정 표정(`angry` 등)을 건다. 내보내기 시 대사 표정 5장을 함께 싣는다(`webExportAssets`).
  - 사람 칩 선택(`pickPersonGraphic`): 성별·나이 맞음(`MISFIT` 600)이 흉상 가점(250)보다 우선하고, 이름 fallback(`plainPeople`)은 주민 칩 위주로 고르며 말하지 않은 특이 차림(`UNASKED` 1100)을 뒤로 민다. 주인공 칩(`story/shipLookDefaults.ts pickChip`)은 흉상+전투 그림이 모두 있는 칩을 우선한다.

## 상점 주인은 `add_people` 한 번 — `sells` (2026-11-11, B5a)

구조 재점검 5-1: 상점 주인 한 명에 호출 4~6번이 들었다(아이템 조회 → 사람 → 이벤트 조회 → `set_shop_stock`). `add_people` 에 상점 칸이 없었다.

- 사람 명세에 `sells:[{item, price?}]`. `item` 은 아이템·장비의 이름이나 id 다. 대사 뒤에 사고파는 상점(`allowSell`)이 열린다 — 안에서 `set_shop_stock` 을 부른다.
- 없는 이름은 값만 있는 잡화로 만들고 답에 그 사실을 적는다(효과는 `upsert_item` 으로).
- 이미 있는 같은 이름의 NPC 에도 단다(그림·자리는 그대로).
- 증거: aiV2PeopleShop 계약. 모델 없는 실행: 한 번 호출로 (10,6)에 상인 + `text → shop[회복약, 해독초@30, 마을 지도@15]`.

## 도구가 빈 칸·막힌 문앞을 스스로 읽는다 — 감싸개 걷기 1차 (2026-11-11, B5a)

구조 재점검 5-2: `game.ts` 의 감싸개 여섯 개가 한 도구씩 나쁜 기본값·거절을 밖에서 고쳤고, 대부분 한국어 거절 글을 정규식으로 읽어 다시 불렀다 — 도구의 오류 글 한 줄을 바꾸면 재시도가 조용히 멈춘다.

도구로 옮긴 것(감싸개에서 지웠다):
- `upsert_troop`: 빈 `members:[]` 는 안 준 것이다(전: 「최소 1마리의 적이 필요」 거절).
- `place_field_enemy`: 서 있는 적의 `patrol`·추격 적의 내용 없는 `patrol`(directions 없음 + length ≤ 1)은 무시하고 알린다(전: 거절). 전투 그림과 다른 `graphic` 은 거절하지 않고 전투 그림으로 놓고 알린다(전: 거절 → 감싸개가 graphic 을 빼고 재호출).
- `create_transfer_pair`: `doorAt` 이 `x,y` 와 같은 칸이면 문앞만 준 것으로 읽는다. 문앞이 막혀 그 자리에 못 이으면 `doorAt` 없이 가장 가까운 닿는 칸으로 옮겨 잇고, 옮긴 칸을 답에 적는다(전: 거절 → 감싸개가 거절 글에서 끝·좌표를 긁어 재호출).

아직 감싸개로 남은 것(작은 일 측정 뒤에 정한다):
- `withItemUtilityCleanup`: 회복약에 딸려 온 `escapeTo`·`repelSteps` 를 이름·설명 낱말로 가려 뺀다(모델 버릇 보정 — 도구 계약으로 옮길 근거가 아직 없다).
- `withTransferRelocation`: 두 끝을 놓은 뒤의 거절(기존 문 봉쇄·도착 칸 겹침)에 `doorAt` 을 빼고 다시 부른다. 문앞 막힘은 이제 도구가 먼저 처리한다.
- `withActorLookRetry`(칩 관문), `withPictureSearchBudget`(그림 찾기 3번 상한).
- (2026-11-30 지움) `withEncountersOnlyWhenAsked` — 요청에 조우 낱말이 없으면 `encounterRate:0` 으로 덮어썼다. 지금은 `withEncounterRateRequired`(`src/ai/v2/game.ts`)가 `set_encounter_table`·`make_hunting_ground` 의 `encounterRate` 를 **필수 칸**으로 내놓을 뿐이다 — 켤지·얼마나는 모델이 호출마다 적는다(0 = 끔). 요청 글을 읽지 않는다.

증거: toolsReadEmptyAndBlocked 계약.

## 필드 HUD 는 게임이 쓰는 것에서 정한다 — 혼자 남은 「마력」 막대 (2026-11-11)

**본 것(오너: 「HUD 를 조수가 제대로 설정을 못하는거같다」).** Terra 게임 `fun-x1` 의 필드에는 왼쪽 위에 「마력 43 / 43」 막대 하나만 떠 있었다(체력은 없음, 이름표는 모래 위에서 안 읽힘).
저장값은 `{theme:"adventure", vitals:false}`. `fun-w3` 도 `adventure`(체력·마력 막대 + 도구 5칸 + 스태미나) — 둘 다 턴제 JRPG 인데 실시간 액션용 테마다.

**어떻게 그렇게 됐나.**
1. 템플릿이 이야기 기본 HUD 를 깔고, «HUD 선택» 관문이 「템플릿 그대로다 — set_field_hud{theme} 로 고르라」 고 모델에게 시켰다. 도구 글은 테마를 이름으로만 일렀고
   (`adventure=hearts` 같은 틀린 줄도 있었다) 답에는 필드에 무엇이 뜨는지가 없었다. Terra 는 모험 게임이니 `adventure` 를 골랐다.
2. `vitals:false` 는 체력 게이지만 걸렀다(`resolvedHudWidgets` 가 `source === "hp"` 만 봄) — 마력·스태미나는 남는다.
3. 검수는 맵 그림만 봐서 필드 HUD 를 본 눈이 없었다.

**고친 것.**
- `project/fieldHud.ts`: `vitals` 는 몸 게이지 넷(체력·마력·기력·스태미나)을 같이 끈다. `projectHudUse`(체력이 줄 일·마력 드는 기술·액션 전투가 있는가),
  `unusedHudGauges`, `hudOnScreen`(필드에 실제로 뜨는 것), `asPresetHud`(프리셋에서 몇 칸 뺀 구성을 프리셋으로 되돌림).
- `set_field_hud`: 고른 테마의 게이지 가운데 이 게임이 쓰지 않는 것은 빼고 저장하고, 답에 `onScreen`·`unused` 를 싣는다(명시한 `vitals:true` 는 그대로).
  테마 설명은 «무엇이 뜨는가» 로 다시 썼다(`toolTextEn.ts` 도).
- 끝맺음 `reconcileFieldHud`(story/shipLookDefaults.ts, `applyLookDefaults` 가 늘 부른다): 안 골랐거나 템플릿 그대로면 함수가 고르고(체력이 줄 일이 없으면 목표 줄만,
  공포는 꽃잎, 싸우는 판타지는 classic, 그 밖은 hearts — 2026-11-13 부터는 낱말이 아니라 사실로: 고딕 칩셋 꽃잎 · 턴제 + 동료 둘 이상 동료 줄 · 그 밖 하트, 아래 «UI 모습 한 벌»), 턴제 게임에 고른 `adventure`(실시간 액션용)는 그 값으로 바꾸고, 고른 테마에서 안 쓰는 게이지를 뺀다. 전투·기술이 뒤에 생기면 뺀 게이지가 돌아온다. 저자가 짠 widgets 는 안 건드린다.
- «HUD 선택» 관문은 지웠다(관문 하나 줄임) — 모델에게 고르라고 시키는 대신 함수가 게임에서 읽는다. 타이틀 모양 관문은 그대로.
- **2026-11-13 — «쓰는 게이지» 가 아니라 «필드에서 바뀌는 칸».** `projectHudUse` 의 `hp` 는 이제 «필드에서 체력이 깎인다»(`projectFieldHpChanges`: 실시간 액션 전투·피해 명령)이고 `mp`·`stamina` 는 액션 전투일 때만 참이다.
  턴제 전투만 있는 게임에서는 체력·마력 게이지와 **동료 체력 판**이 `unused` 로 빠지고(`set_field_hud` 의 답 · 끝맺음), `fillFieldHud` 는 그런 게임을 «목표 줄만» 으로 끈다(전에는 classic/hearts).
  런타임도 프리셋 구성에서 같은 칸을 올리지 않는다(`fieldHudWidgets`) — 이미 지어 둔 게임도 같다. 프리셋 크기·알림 띠·목표 줄 예산은 `runtime-pre-edit-routing.md` «필드 HUD 예산».
  모델에게 가는 글: `set_field_hud` 설명 +126자(«party = party HP rows (only where HP drops on the field)» · «…cannot change on the field are left out — in a turn-based game HP lives in the battle screen and the menu»).
- 런타임 CSS: 판 없는 위젯의 이름표에도 숫자와 같은 어두운 판(밝은 땅 위에서 안 읽혔다).

**확인(모델 없음).** `fun-x1` 저장본: 필드에 뜨는 것 「마력 막대 + 목표 줄」 → 「목표 줄」. `fun-w3`: 체력·마력·(다쳤을 때) 스태미나 고리 → 체력·마력.
빈 프로젝트에서 `set_field_hud{theme:"adventure"}` → 「쓰지 않는 게이지는 뺐다: 체력, 마력, 기력」. 시험 aiV2HudTitleChecks 계약.
**남은 것.** 화면 검수가 필드 화면(HUD 포함)을 보게 하는 것 — 게임 하나 화면 감사에 플레이어 캡처를 넣는다. `classic` 을 고르면 목표 줄 기본값이 꺼진다(목표 글이 있으면 끝맺음이 켠다).

## 성문 기둥은 집 문이 아니다 — 눈가림 플레이가 궁전에 못 들어간 까닭 (2026-11-11)

**본 것.** Terra 게임 하나 판 `fun-x1` 은 첫 턴이 «완료» 24/24 였는데, 눈가림 Opus 플레이어(`fun-judge.sh`)는 셋째 지역 「초승달 궁전」 에서
「정원이 네 면 모두 벽이고 들어가는 문을 못 찾음」 으로 멈췄다(진행 불가 · 부품 평균 1.4 · 재미 3; 전날 `fun-w3` 은 엔딩까지 1.7 · 5).
맵을 그려 보면 남쪽 성벽 한가운데에 성문이 있고 통행도 한 덩어리다. 막은 것은 그림이 아니라 이벤트였다 — 성문 기둥 여덟 칸(x 22·25, y 28~31)에
투명 접촉 이벤트 「굳게 닫힌 집 문」 이 서서, 4칸 폭 길의 바깥 두 줄로 걸어온 플레이어에게 「문이 굳게 잠겨 있다. 들어갈 수 없는 집이다.」 를 띄웠다.

**원인.** 끝맺음 단계 `locked-house-doors`(`place/lockedDoors.ts`)는 문 그림 칸(`doorArtCells`)에 이벤트가 없으면 잠김 한 줄을 세운다.
여러 칸짜리 성문은 기둥까지 이름표가 「성문(아치 통로) (c,r)」 라 전부 문 그림으로 잡힌다. 두 판(`fun-x1`·`fun-w3`)의 이 이벤트 **27개가 모두**
성문·무너진 아치·목책 문 기둥이었고 집 문은 하나도 없었다(구성기 칩셋의 집은 건물 한 덩이라 문 이름표가 따로 없다).

**고친 것.** `isWalkThroughDoorArt`(judge/eventReach.ts) — 이어진 문 그림 덩어리의 테두리 상자 안에 걸을 수 있는 칸이 있으면 걸어서 지나는 문이다.
그런 칸에는 세우지 않고, 앞 판이 세워 둔 것은 그 단계가 다시 돌 때 걷어 낸다(이어 하는 턴이 옛 판을 고친다). 버들항 마을의 집 문(벽에 박힌 문)은 그대로 잠근다.
모델 없는 확인: 두 판의 저장본 8·15·4개 → 0, 새로 지어도 0 · 버들항 마을 넷은 집 문 2~6곳 그대로. 시험 aiV2GateNotHouseDoor 계약.

**남은 것(같은 판에서 본 맵 결함, 빌더 몫).** 맵 출입구가 길 없는 맨땅 가장자리에 있다 — 궁전의 길과 성문은 남쪽 가장자리로 가는데 출입 이벤트는
서·동쪽 가운데(0,20)·(47,20), 피라미드도 참배 길은 남쪽인데 들어오는 곳은 서쪽. 안내 화살표는 벽 쪽을 가리킨다. 구성기 칩셋의 집 문은 눌러도 반응이 없다.
이 줄들은 «조수가 깐 맵의 적대적 화면 검수»(오너 2026-11-11: 핵심은 조수가 맵을 잘 깔게 하는 것) 의 결함 분류로 센다.

## 끝맺음 단계 × 칩셋 계약 — 선언 기반 입구·자리·문 폭·없는 그림 기록 (2026-11-11~12, B8)

마감 단계 32개(`finish/lanes/stages/`)와 자리/문 도구는 이름표 부분문자열 정규식 대신 **칩셋·키트가 선언한 메타데이터**를 읽는다.
모델 없는 매트릭스 검증 도구: `bun scripts/qa/assistant-v2/stageMatrix.mts <outDir>`, `whereMatrix.mts`, `doorArtMatrix.mts`, `doorWidthKits.mts`.

- **선언된 입구·문·계단 (`place/entrances.ts`):**
  - `buildingEntrances`: `structureKits[].parts` 의 `kind:"entrance"` 타일(바로 아래가 걸을 수 있는 칸)만 건물 입구로 본다.
  - `declaredDoorCells` / `declaredStairCells` / `entranceArtCells` / `isEntranceArt`: 건물 키트 입구 부품 + 방 키트(`roomSpecOf`) 문·계단 기물 + 표면 계약(`src/project/tilesetSurface.ts`)의 `stairs`·`doors` 를 단일 정본으로 읽는다.
  - `interior-exits`·`door-floor-transfers` 는 방으로 깔린 맵(`place/laid.ts laidOf` · `climate.mode === "indoor"`)에서만 돌며, `pickTransferSpot` 은 문 그림을 새로 깔지 않고 바깥 맵끼리는 집 문으로 잇지 않는다(`buildingDoor`).
  - **문 폭 (`src/project/mapDoorKinds.ts inferMapDoor`):** 입구 부품이 막힌 그림인 건물 키트에서는 입구 칸과 바로 윗줄 밖의 벽 타일을 문으로 넓히지 않는다(`kitWallTiles`).
- **잠긴 건물 입구 (`place/lockedDoors.ts`):** 바깥 맵의 미연결 `buildingEntrances` 칸마다 조사(action) 이벤트(「여기로는 들어갈 수 없다.」)를 두어, 부딪힘 오발동 없이 조사 키에 답한다(`npm run qa:runtime -- --scenario locked-entrance`).
- **낱말 매칭 (`src/project/labelWords.ts`):** 이미 있는 물건 찾기(`labelHasWord`, 자리 낱말 뒤따름 제외)와 새로 깔 그림 고르기(`labelNames`, 끝 낱말 일치)를 분리해 「책 ⊂ 목책」「침대 ⊂ 받침대」 오매칭을 막는다. 이벤트 재배치(`reachRepairs.repairEventReach`)는 지붕·수관 등 덮인 칸을 맨 뒤로 민다.
- **자리 낱말 (`place/where.ts` · `place/cells.ts`):** 벽(`groundBlocks` + 건물/벽/지붕)·계단·앉는 가구·창(`placeMarks`)을 구조와 키트 선언으로 판정한다. 창 없는 맵의 「창가」는 fallback + 영어 알림을 돌려준다.
- **없는 그림 통합 기록 (`src/project/artGap.ts`):** `ArtGap` (`theme?`, `chipset?`, `want`, `wanted`, `where`, `standIn`, `by?`, `note?`)을 `artGapLine` (`[art-gap] …`) 단일 형식으로 기록하고, `turn/finishTurn.ts` 가 `v2.summary` 의 `data.artGaps` 로 모아 하네스 장부로 전달한다. `want` 키: `backdrop`·`foe`·`boss`·`altar-seal`·`cave-mouth`·`hiding-furniture`·`door-piece`·`prop`·`room-kind`.


## 필드 안내는 끈 채로 출하한다 · 길을 따라갈 수 없는 경로 (2026-11-12, B11)

- **필드 안내 기본 끔:** v2 가 지은 게임은 곁 화살표·대상 빛무리·머리 위 표식·목표 글의 「어디」 꼬리를 끈 채로 출하한다(`story/shipObjectiveDefaults.ts` `quietFieldGuides`, 런타임 `objectiveTarget.ts` `objectiveSentence`). 켜기는 `set_project_settings` 에서 값 `"on"` 으로 명시한다.
- **목표 대상 추적:** 목표는 대상 이벤트·맵을 함께 들고 다니며, 잠긴 길목이면 통과 조건을 여는 이벤트를 가리킨다.
- **따라갈 수 있는 경로:** 자물쇠 번호를 알려 주는 단계는 번호를 직접 말하고(자물쇠는 `kind:"puzzle"` 단계에만 — `story/blueprintPath.ts`), 경로의 그림 없는 조사 칸에는 반짝임 표지를 둔다(`story/examineSpot.ts` `lightUnseenThing`). 단계 이벤트에 얹은 페이지는 그 단계의 연 페이지를 가리지 못한다(`src/project/blueprintStepPages.ts`). 끝맺음 관문(`judge/playCheck.ts`)과 명세 은행은 정직한 자동 플레이(`src/qa/gameCheck/honestPlay.ts`)로 도달 가능성을 확인한다.

## 깔린 뒤의 «완료» · 이어 하기 턴 · 관문 열쇠와 영어 글 (2026-11-11~12, B4b · B7 · B9 · B10 · F1–F4)

- **장소 설계는 턴을 넘어 남는다 (B4b):** `tools/placeMemory.ts` 가 장소 설계를 `assistantTodo.memory.places` 에 저장하고, 다음 턴에서 맵 지문이 그대로일 때만 `session.pastPlaces` 로 복원해 `edit_place`·`move_object`·`review_layout` 이 기존 설계 위에서 수정한다.
- **깔기 도구·완료 판정 (B9·B10):** 거절 시 다음 호출 하나를 실제 값으로 안내하고 빈 껍데기 패치는 무시한다. 깔린 뒤에는 낡은 비평을 다시 보고(`turn/relook.ts`), 관문이 이른 도구를 고치기 차례에 싣고(`judge/gates.ts` · `turn/afterMain.ts`), 풀 마을 뒤 실내를 집 문에 잇는다(`tools/worldRoomLink.ts`). 구성기 방의 방 검사는 빌더 사실로 닫고(`judge/todoRoomChecks.ts` · `loop/builderCover.ts`), 고치기 상한은 `repairCapOf` 하나로 통일한다.
- **이어 하기 턴의 판정 (B7):** 게임 하나 청사진을 잇는 「계속」 턴도 `buildsWholeGame(project, task)` 로 판정해 검사·화면 검수에서 게임 하나로 취급한다.
- **관문 열쇠는 규칙·대상에서 (F1–F3):** `judge/finding.ts` 의 `Finding` 과 `findingKey` 가 규칙 id·갈래(`variant`)·대상(`target`)으로 항목을 묶어, 문구가 바뀌어도 같은 문제를 같은 항목으로 유지한다.
- **관문 글은 모델에게 영어로 (F4):** `judge/findingEn.ts` 가 규칙별 영어 한 줄을 `TodoItem.en` 으로 모델에 전달하고, 보고·UI·기록의 한국어 원문(`content`)은 그대로 보존한다.

## 시각 변주 · UI 모습 한 벌 · 워커 차례 주기 · 끝맺음 단계 (2026-11-12~13)

- **게임마다 한 가지 모습:** 게임 열쇠로 바닥·길·광장 재질, 나무 수종, 집 벌, 숲 구성·얼룩을 결정적으로 골라 같은 종류 맵이 매번 똑같아지지 않게 한다.
- **게임마다 UI 모습 한 벌:** 대사창·메뉴·전투 창·타이틀·HUD 스킨을 테마 세트로 맞춰 적용한다.
- **워커 루프 차례 주기:** 긴 빌드/검수 루프에서 30초 넘는 침묵 없이 진행 이벤트를 흘려 호스트·UI 타임아웃과 응답 없음 느낌을 막는다.
- **끝맺음 단계 추가:** 모든 결정적 마감 단계는 `src/ai/v2/finish/stages/` 와 `finish/lanes/stages/` 에 등록하며(`finish/stageOrder.ts`), R6b 이후 공통 `FinishStage` · `FinishCtx` 계약을 따른다.

## 장소 화풍·판은 모델이 고른다 — `spec.style` · `spec.preset` (2026-11-30, #5563 · #5568)

- **정규식 고르기 폐기 (#5563):** 전에는 장소 이름·테마 낱말로 빌더·화풍·하위 배치를 골랐으나, 이제 모델이 `make_place`·`edit_place` 의 `spec.style`·`spec.preset` 으로 직접 고른다.
  - `spec.style` (`src/ai/v2/place/placeStyles.ts` `PLACE_STYLES`): `fantasy`(기본) · `joseon` · `kr-modern` · `jp-modern` · `wizarding` · `sengoku` · `modern` · `monster`, 그리고 구조값 `world:<세계>:<종류>`·`pool:<칩셋>`. 모르는 값은 `unknownPlaceStyle` 로 목록을 돌려준다.
  - `spec.preset`: 화풍별 배치 id(`presetOf`, 모르는 id 는 `unknownPreset` 거절). 안 적으면 화풍별 기본(joseon 집/동굴/마을/궁내, wizarding 대강당/안뜰, kr-modern 지구 `auto`/apartment, jp-modern 상점가/집 1층).
  - 빌더는 이름을 읽지 않는다 — 화풍이 없으면 화풍 빌더는 받지 않으며 거리·집 기본 빌더는 일본 도시 그대로다. 늘 싣는 카드는 짧은 화풍 카드(`placeStyleCard`), 판 id 목록은 첫 사용 시 `src/ai/v2/tools/context.ts` `styleGate`(실패 아님) 또는 `read_specs{names:["street"]}` 가 돌려준다.
  - 마을 칩셋 풀(`src/ai/villageChipsetPool.ts` `localizeVillagePoolSpec`)은 style·theme·`hints.theme`·`hints.kind` 가 모두 비었을 때만 건다.
- **하네스 걷기 2차 (#5568):**
  - 세는 맵·퀘스트·진행 깊이 크기 알림(`mapsMinBlocker`·`questsMinBlocker`·`actDepthMinBlocker`·`sizeNotices`)과 `whole_game_rekick`·`whole_game_widen` 강제 루프를 지웠다 — 게임 크기와 끝냄은 모델이 청사진에 적는다(도달성·빈 자리표시 같은 깨짐 검사는 유지).
  - `withEncountersOnlyWhenAsked` 덮어쓰기를 지우고 `withEncounterRateRequired`(`src/ai/v2/game.ts`)가 `set_encounter_table`·`make_hunting_ground` 의 `encounterRate` 를 필수 칸으로 내놓는다(0 = 끔).
  - 빈 시작 맵 치환 시 요청·제목의 장소 낱말 정규식(`PLACE_NOUN`) 고르기를 지우고 정해진 이름 「방」(겹치면 「방 2」…)으로 바꾼다.


## 어느 맵에 어떤 크기로 짓나 — `spec.target` · `spec.mapSize` (2026-12-01, AUDIT §11)

- 빈 프로젝트는 작은 자리표시 맵(`map_blank_start` 20×15)으로 열린다. 첫 장소는 그 맵을 키워 짓거나 새 맵에 짓고 빈 시작 맵을 치운다(`retireSeedStart`, 상태 규칙 그대로).
- **한 규칙 (`src/ai/v2/place/placeTarget.ts`):** 빌더마다 따로 있던 «지금 맵이 빈 맵이면 그 맵» 고르기를 `blankCurrentMap` 하나로 모았다(village · dungeon · 칸 배치 · kr-modern · jp-city · 깎은 지형). joseon · wizarding · interior 는 `askedPlaceTarget` 으로 같은 칸을 읽는다.
  - `spec.target`: `current`(지금 보는 빈 맵을 크기에 맞춰 그 위에) · `new`(새 맵). 안 적으면 상태 규칙 — 지금 맵이 빈 맵이면 current, 아니면 new(`defaultPlaceTarget`). `hints.newMap:true` 는 new 와 같다. 다시 짓기(이전 기록)·`spec.mapId` 가 먼저다.
  - `spec.mapSize {w,h}`(10–200칸): make_place 공통 단계(`withPlaceTarget`)가 크기를 스스로 정하는 빌더(village · kr-modern · jp-city · sheer-terrain)에 `hints.width·height` 로 건넨다. 모델이 hints 에 직접 적은 크기가 먼저다. 실내·던전·조선·마법 학교·칩셋 풀 마을은 배치·판·구성기가 크기를 정해 쓰지 않고, 결과에 그렇다고 한 줄 알린다.
  - 낱말로 고르지 않는다. 짓기 경로에 들어갈지는 §10-1 의 턴 선언(`declare_turn`) 몫이다.
- 실측(모델 없음, 빈 프로젝트): fantasy 마을 기본 → 시작 맵을 42×42 로 키움 · `mapSize 60×46` → 60×46 · `target:"new"` → 새 맵 50×40, 빈 시작 맵 0 · kr-modern 거리 `mapSize 50×36` → 시작 맵 50×36 · 실내 `mapSize` → 배치 크기(16×11)와 알림 · 던전 `target:"new"` → 새 맵 39×57. 시험 `test/aiV2PlaceTarget.test.ts`.

## 마을·던전 빌더는 이름을 읽지 않는다 — `spec.theme` · `spec.features` id (2026-12-01, AUDIT §7 · §10-9)

- `villageArgs`(`src/ai/v2/place/builders/village.ts`)가 장소 이름·특징·구역 글에서 테마·꼴·숲·성벽·포구·어촌·밭·헛간 낱말을 찾던 것을 지웠다.
  - 테마: `spec.theme`(또는 `hints.theme`)이 `VILLAGE_THEMES`(river · coast · desert · snow · swamp) id 일 때만. 모르는 값은 알리고 버린다.
  - 특징: `spec.features` 의 `VILLAGE_FEATURES` id(plaza · riverbank · scatter · harbour · walls · forest · dense forest · conifer · broadleaf · fishing · fields · barn)만. `harbor`·`dense` 는 같은 id 로 읽는다. 모르는 값은 알린다. 밭·헛간 덧붙이기(`farmAddons`)도 이 id 를 본다.
  - 이름에 땅 모양 낱말이 없으면 모델이 적은 `landform`·`terrain`·`tiers`·`high`·`settle` 힌트를 버리던 덮어쓰기와, 무협·여관 낱말 알림을 지웠다.
- 마을 카드(`VILLAGE_CARD`)가 두 id 목록을 싣는다.
- 던전(`dungeonArgs`): 여러 층의 방향은 이름의 «탑·지하» 낱말이 아니라 종류(tower = 위, 나머지 = 아래)와 `hints.direction`, 적 없는 던전은 이름의 «빈 던전» 이 아니라 `features:["empty"]`(또는 `hints.populate:false`). 문·횃불 낱말 알림은 지웠다. 적·보스 종은 전처럼 features 에서 읽는다.
- 시험 `test/builderSpecFields.test.ts`.


## 켜는 법

- **2026-11-24 부터 기본 켜짐**(`src/ai/v2/shared/switch.ts`). 끄려면 편집기 주소 `?assistant=v1` 또는 `localStorage['oprn:assistant-v2'] = '0'`, 다시 켜려면 `?assistant=v2` 또는 `'1'`.
- 켜면 `aiPiAgentCommand.runPiCommand` 가 요청에 `assistantVersion:"v2"` 를 싣고 계획 턴을 건너뛴다. `aiChatPanel.plainPiTurn` 은 의도 분류 LLM 호출을 건너뛴다(v2 모델이 직접 해석).
  팀·목표·다듬기 모드는 v1 그대로 간다. 끝의 조화 검수(harmony review)도 v2 에선 끈다 — 비평가가 대신한다.
- 워커(`scripts/oh-my-pi-worker.ts`)는 `assistantVersion === "v2"` 면 `scripts/lib/assistantV2Runtime.ts runAssistantV2` 로 보낸다.

## 구조 — v1 실행기를 그대로 쓴다

`runAssistantV2` 는 v1 `runPiAgent` 를 부르되 `options.v2` 갈고리(`src/ai/v2/shared/env.ts`)를 준다:

- `toolNames: ["__assistant_v2__"]` + `initialToolNames: []` → 레지스트리 도구 0개 노출. 대신 v2 동사 8개(`verbs.ts`):
  `make_place · edit_place · add_people · add_event · draw_object · place_object · inspect · ask_user`.
  맨 앞에 `todo`(할 일 목록, 아래 «할 일 고리»)가 붙고, 나머지 동사는 `withTodoLoop` 감싸개(첫 쓰기 되돌림·같은 호출 막기·실패 세기)를 거친다.
- 동사 인자 중 감싸는 칸 하나(`make_place` 의 spec, `add_people` 의 people 등)는 `src/ai/v2/tools/flatWrapper.ts` 가 최상위로 펴 보여 주고 실행 직전에 다시 감싼다. 예전에 감싸 보낸 호출도 통과한다. 목록과 최상위 칸이 같이 오면, 필수 칸이 찬 최상위는 한 명 더로 붙이고, 한 명짜리 목록의 빈 칸은 채우며, 필수 칸이 빈 찌꺼기는 목록 전체를 거절하지 않고 버린다. 객체 칸은 최상위 값으로 빈 자리를 채우고, 이미 감싼 값이 있으면 그 값을 남긴다.
- 동사는 `wrapTool` 을 거친다 → 체크포인트·실시간 시공 재생(constructionLogs)·맵 소유권·맵별 대기열·사용량 집계·로컬 CLI 엔진이 v1 과 같다.
  동사 안에서 `env.checkpoint` 로 **첫 짓기를 비평 전에** 편집기에 싣는다(사용자는 비평을 기다리지 않는다).
- `options.v2` 가 있으면 v1 의 낱말별 지시(regex system prompt)·몬스터/오프닝 제작·완료 검사·배치 품질 권고·특징 확인표가 꺼진다. 없으면 v1 은 한 줄도 달라지지 않는다.
- 시스템 지시(`src/ai/v2/prompt/systemPrompt.ts`) = 역할·고리·규칙 + 지식 카드 7장(실내·마을·던전·일본 도시·사람·사건·없는 물건, 각 ≤900자) + 지금 프로젝트 맵 목록. 약 5천 자.
- 비평가는 `env.sideChat`(= v1 `eventAssistChat`, 같은 모델) — 사용량은 `stats.review` 로 따로 모인다.
- 빈 자리표시 시작 맵(`isPlaceholderMap`)을 `edit_place` 로 「고치려」 하면서 구역(`addZones`)을 주면, 고칠 장소가 없으니 그 패치로 그 맵 자리에 실내를 `make_place` 로 짓는다(2026-10-29 방 과제: 10개 중 4개가 edit_place(map_blank_start) 실패 한 번으로 빈 맵인 채 끝났다).
- 고치기가 더 나쁘면 되돌린다: `edit_place` 뒤 (기계 실패 + 비평 major) 수가 앞보다 늘면 앞 프로젝트로 되돌리고 `reverted:true` 를 돌려준다(바퀴는 쓴 것으로 센다).
- 마을·던전·거리 빌더는 소품 하나하나·`dressing` 을 받지 않는다 — 그런 패치는 바퀴를 쓰지 않고 거절한다(같은 맵이 또 나와 바퀴만 쓰던 것).
- 실패한 동사·예외도 `guard` 가 tool_end 에 ok:false·이유로 싣는다.

### 할 일 고리 (2026-10-30, omo 방식 — `src/ai/v2/loop/`)

옛 고리는 끝날 때마다 «한 바퀴 더» 글(끝맺음 관문·검토자 막음·화면 검수 고치기 지시)을 따로 넣었고, 모델은 거절 한 번이면 «못 했다»로 끝냈다
(sc-1031-b2 terra boss-room r1: edit_place 거절 + stamp_object 실패 뒤 1.6분 만에 끝). 지금은 omo(senpi todotools·goal·loop-guard)를 본뜬 할 일 목록 하나가 고리다.

```
요청 ─▶ [첫 호출 todo init 강제] ─▶ 항목 start → 동사 → done(기계 확인) ─┐
          (Agent: tool_choice 이름 지정, 로컬 CLI: 목록 없이 쓰기 동사 → 되돌리지 않고 요청 한 줄로 대신 init — 2026-12-01 §10 5번)
                                                                          │ 모델이 멈춤(afterMain)
   ┌──────────────────────────────────────────────────────────────────────┘
   ▼
 ① 기계 확인 다시: 끝난 항목이 지금 ✗ → 다시 엶 / 막힌 항목이 지금 ✓ → 닫음
 ② 열린 항목 있음 → 숨은 재주입 «남은 항목 N/M — 지금 할 것: … — 도구로 진행하거나 block(이유)» (TodoLoop 규칙)
 ③ 끝맺음 자동 짓기 한 번(finish/stages — 결정적, 고리가 멈췄어도 돈다) → ① 다시
 ③b 이번 턴에 지은 설계 실내 맵마다 room_zones 항목(조수가 안 달았으면 덧붙임, ✗ 면 → ②)
 ④ v2GateProblems(게임 검사·출하 차단·고칠 수 있는 장소 문제) → gate·critic 항목 덧붙임 → ②
 ⑤ 독립 검토자 막음 → critic 항목(처음 한 번 + 그 항목을 닫은 뒤 한 번) → ②
 ⑥ 화면 검수(게임 전체 요청만) 결함 → 장부·vqa 항목(위 «완료 판정» 절 — 건넨 뒤에도 그대로면 그 항목이 막힘) → ②
 ⑦ 끝: 최종 보고 = 기계 확인 표(todoReport)
```

- **todo 동사**(`loop/todoTools.ts`): `init/start/done/drop/block/append/bind/view`. 항목 = `src/ai/v2/todo/types.ts` `TodoItem`(id·phase·content·status·check·dependsOn·blockedReason·attempts·source model|gate|critic|vqa).
  `check` 는 `TodoCheck`(place·person·talk·battle·link·ending·item·present_evidence·objective·reachable·party_join·none), 판정은 `judge/todoChecks.ts runTodoCheck`(순수, 프로젝트만 읽음).
- **바란 장치 선언 `check:{kind:"asked", what}`**(2026-11-30, 하네스 걷기 §10 4번): 요청 대조 게임 검사(날씨·흔들림·번쩍·추격 음악·상점·때에 따른 자리·들판·무작위 조우·적·엔딩·상태 이상·치료·연계기·단서 자물쇠·추격자 행동·앞 일 뒤·회상·막 끝·레터박스·오프닝·날마다·추격자/어둠/숨을 곳)는
  요청 글 낱말이 아니라 모델이 할 일에 적은 `asked` 항목만 읽는다(`todo/types.ts` `TODO_ASKS` · `askedFeatures`, `judge/gameAskedChecks` · `gameStoryChecks` · `storyFlowChecks.flatPerDayPeople` · `requestedFeatures` · `combatChecks`).
  선언하지 않은 장치는 검사하지 않는다(낱말 판정으로 돌아가지 않는다). `look_change`·`removal`·`random_encounters` 는 허락이다 — 선언 없이 기존 그림을 바꾸거나 이야기 이벤트를 지우거나 조우를 켜면 부작용으로 짚는다(`sideEffectChecks.unaskedChanges`·`combatProblems`).
  `asked` 항목 자체는 선언으로 통과한다. `request/readers.ts` 의 원문 정규식 22개(`asksWorkingShop` … `requestedFeatureWord`)는 지웠다.
- **«하나도 안 바뀜» 관문**(`judge/finishGate.ts`): 설정·스토어·질문 낱말(`asksSettingOnly`·`asksStoreOnly`·`asksToBeTold`)로 가르지 않는다. 이 턴이 부른 쓰기 도구(`loop.writeTools`) 중 설정·스토어 밖 도구가 있거나,
  모델이 할 일에 기계 확인 항목(none·asked 밖)을 적었는데 프로젝트가 그대로면 짚는다. 설정·스토어 도구만 부른 턴은 자동 플레이 검사도 걸지 않는다.
  `call_tool`(로컬 CLI 목록 고정)·이름 직접 호출로 부른 도구도 실제 이름으로 남는다: v2 사본은 `loop.wrapLate` 로 싸여 있고, 옛(v1) 도구로만 풀린 이름은 실행기 `resolveFallbackTool` 이 `hooks.wrapFallback`(= `wrapLate`)으로 한 번 싸서 싣는다.
  `done` 은 확인을 다시 돌려 ✗ 면 끝내지 않는다(실패 1회). 진행 중은 하나, `block` 은 기대는(dependsOn) 열린 항목도 막힘으로 닫는다.
  `block` 이유가 도구 거절이고 그 거절 글이 아직 안 쓴 다른 동사 이름을 일렀으면 한 번 되돌린다(terra boss-room: edit_place 거절 글의 make_place).
- **id 묶기**(`loop/refs.ts`, 이름 오인 대책): 실행 시작 때 `indexProject`(맵(이벤트 뺀)·이벤트·아이템·적 그룹 지문)를 `store.baseline` 에 뜨고, 판정마다 기준선 대비 새로 생기거나 바뀐 것(`changed`)을 넘긴다 — `fresh`(기본) 항목은 원래 있던 것으로 ✓ 가 안 난다.
  쓰기 동사가 성공하면 전후 차이를 진행 중 항목(또는 동사 인자 `todoId` 의 항목 — 감싸개가 모든 쓰기 동사 스키마에 더하고 동사에는 넘기지 않는다)의 `refs` 에 붙인다: 주 대상만(장소=맵, 인물·대사·엔딩·목표·증거 내밀기·합류=이벤트, 전투=이벤트·적 그룹, 아이템=아이템, link·reachable 은 안 묶음).
  이벤트 항목에는 맵 짓는 동사(make_place·edit_place·stamp_object…)가 만든 이벤트와 이동만 든 이벤트를 묶지 않는다. 같은 종류에서 사라진 id 는 새로 붙일 때 뺀다(다시 짓기가 새 id).
  판정이 「모호함」이면 todo 결과·재주입 글에 `todo(op:"bind", task, mapId|eventId|itemId|troopId)` 를 이른다(모델이 묶으면 그 종류의 자동 묶음을 바꾼다). 앞 실행에서 이어 받은 refs 없는 항목은 changed 없이 본다. view·done 결과에 묶인 id 를 보인다.
- **실패 세기**(`TodoStore.recordFailure`): 진행 중 항목에서 쓰기 동사가 거절·예외, 또는 done 확인 ✗ → 시도 +1. 3번째(`TODO_MAX_ATTEMPTS`)이거나 같은 실패 서명(도구+거절 글, 수 가림)이 2번 이어지면 함수가 막힘으로 닫는다.
- **같은 호출**: 같은 도구·같은 인자 연속 3번째에 결과 끝에 경고, 4번째부터 실행하지 않는다(omo loop-guard). 실행기의 `PiRepeatBreaker`(12번 멈춤)는 그대로 뒤에 있다.
- **재주입 규칙**(`loop/continuation.ts TodoLoop`): 묶음(조수 목록, 또는 ④~⑥ 이 덧붙인 묶음)마다 연속 8번, 진척 없는 재주입 2번 연속이면 멈춤 —
  진척 = 성공한 쓰기 도구의 **새** 결과 지문(이름+인자+결과 글, 시각·긴 수·id 가림, 창 256) 또는 열린 항목 수 감소. 서명(열린 수/전체·프로젝트 지문(할 일 제외)·보고 해시)이 앞과 같으면 멈춤. ask_user 로 물은 실행은 다시 돌리지 않는다.
  멈추면 열린 항목은 «고리 멈춤 — 이유» 막힘으로 닫고 ④~⑥ 은 건너뛴다(③ 은 돈다). 재주입마다 Agent 경로는 tool_choice required.
- **관문 항목 맞추기**(`judge/gates.ts`): 열쇠(2026-11-11 부터 규칙·갈래·대상 — `findingKey`, 위 「관문 열쇠는 규칙·대상에서」. 그 전에는 수를 가린 문제 글)가 같은 문제는 새 항목을 만들지 않고 닫힌 항목이면 다시 연다(시도 +1, 상한이면 막힘).
  문제가 사라진 항목은 함수가 닫고, 고치기 상한(`repairCapOf` — 맵당 3바퀴, 칸 배치 장소 12)에 닿은 장소 항목은 «상한» 막힘. 장소·컷신 문제의 열쇠는 맵마다 하나(`place:<mapId>:place|stage`)라 고칠 때마다 글이 바뀌어도 같은 항목이 다시 열려 시도 3에서 막힌다(글은 지금 것으로 바뀐다). 옛 `v2GateProblems` 글은 `v2GateProblems` 위의 얇은 포장으로 남았다.
- **기존 결함**(`gates.ts splitPreexisting`): 시작 저장본에서 같은 게임 검사를 돌린 열쇠(`v2BaselineGameKeys`)에 있는 문제, 또는 문제 글이 짚는 이벤트가 모두 시작 저장본 그대로이거나 함수 마감(autoBuild)만 건드린 것이면 항목으로 만들지 않고 최종 보고 「기존 결함」 칸에만 싣는다 — 완료를 막지 않는다(omo-loop-1030: 버들마을 출입구 그림 없음이 세 장면 모두 할 일이 됐다).
- **도구 없는 관문**: 관문 글이 이르는 도구가 이 요청의 묶음에 없으면 고치기 차례에 싣는다(2026-11-12, 위 「깔린 뒤의 «완료»」 — 조수 v2 에 없는 도구면 항목을 빼고 요약에 적는다. 전에는 막힘으로 닫았다). 결정적으로 고칠 수 있는 것은 끝맺음이 먼저 고친다 — `finish/stages/combat-menu.ts`(reload 묶음, 늘 돈다): 전투를 넣었는데 ESC 메뉴가 이야기용이면 소지품 뒤에 스킬·장비·상태 칸을 되돌린다.
- **문 잇기 자리 옮기기**(`game.ts withTransferRelocation`): v2 의 `create_transfer_pair` 가 doorAt 모양 어긋남·문앞 막힘·도착 칸 겹침으로 거절되면 거절된 끝(그래도 안 되면 두 끝)의 doorAt 을 빼고 다시 불러 걸어 닿는 가장 가까운 칸에 잇는다(편집기 도구의 «문을 옆 칸으로 대신 잇지 않는다» 계약은 그대로, v2 감싸개만). terra boss-room r1~r3 저장본 셋 모두 link ✓ 로 재현.
- **미완료 원인 수리**(2026-10-30 omo-loop-1030b 미완료 7판 분류 — `~/claude-viz/omo-unfinished-1030.html`):
  - 맵 **가장자리 출구는 door-bare 가 아니다**(`placementRules.ts` — caveGates 와 같은 규칙: 맵 밖으로 이어지는 길이 곧 입구). 버들마을 (0,23)·(21,0) 기존 출구가 마감의 길 포석으로 «바뀐 맵»이 되어 다섯 판에서 관문 항목이 됐고, 가장자리 칸 위 갱구 찍기는 «transfer 목적지 통행 불가»·«완성된 집 보호»로 늘 거절됐다.
  - **던전 안쪽 새 장소**(`dungeonGates.ts innerDungeonParent·innerGateSpot`): 요청이 이미 있는 던전 이름 뒤에 «가장 안쪽·깊은 곳·끝·안에·아래층»을 말하면 make_place 던전의 바깥 문(spec.gate)을 그 던전에서 걸어서 가장 먼 칸으로 — 짓기 기본 출구가 보는 맵(마을)에 이어 보스 방이 마을 가장자리에서도 들어가지던 것.
  - **던전 다시 짓기는 거절하지 않는다**(`builders/dungeonRebuildCarry.ts`): 여러 맵·아래층에서 들어오는 문이 있어도 1층 문 하나는 다시 잇고 나머지는 남겨 다시 지은 층의 가까운 걸어 닿는 칸으로 다시 가리킨다. 짓기 도구 밖에서 붙은 이벤트(사람·컷신·상자 — id 가 `ev_<층>_` 가 아닌 것)는 같은 칸(막히면 가까운 칸)으로 옮겨 싣는다(rebuild:true 가 층 이벤트를 비워 해골 기사가 사라졌다).
  - **연출 비평의 «싸움이 안 보인다»**: 비평가는 지도 틀만 본다 — 컷신(또는 그 사람) 명령에 전투가 있으면 비평 글에 «전투 화면은 틀에 없다»를 싣고, 관문(`v2GateProblems`)은 지금 전투를 여는 컷신의 싸움 지적을 지난 일로 뺀다(전투를 patch_event_page 로 붙인 뒤에도 옛 비평이 항목으로 남았다).
  - **스키마 기본값 채움 정리**(`game.ts withSchemaFillCleanup`, v2 감싸개): upsert_troop 빈 members, place_field_enemy 의 patrol(patrol·chase 아닐 때)·빈 directions, upsert_item 회복약의 escapeTo·repelSteps(이름·설명에 탈출·퇴치 낱말이 없을 때, repelSteps 0), create_transfer_pair 의 x,y 와 같은 doorAt 을 «안 줬다»로 읽는다.
  - 확인 판(omo-unfinished-1030 r1)에서 더 나온 것: place_field_enemy 의 기본값 graphic(빈 selectionId·query·textureKey)은 빼고, 그래도 «graphic 이 전투 그림과 다릅니다»면 graphic 을 빼고 한 번 다시 부른다. 사람·컷신 자리(`people.ts resolveWhere`)는 다른 맵에서 오는 이동의 도착 칸을 피한다(커밋 «transfer 목적지에 이벤트가 겹칩니다»). 관문 항목의 «고치는 도구» 낱말 찾기(`judge/gates.ts namedTools`)는 sw_·ev_·map_ 같은 id 를 도구 이름으로 읽지 않는다(깃발 항목이 «도구 없음»으로 막혔다).
  - **숲길 갈림길**: `author_forest_route` 결과 글이 샛길(nooks) 갈림길·막다른 끝 좌표와 빈터를 이른다(갈림길이 있는데 «빌더가 못 한다»며 막힘으로 닫았다).
- **대사 판정**(`judge/todoChecks.ts checkTalk`): refs 로 묶인 이벤트 하나는 이름이 안 맞아도 골라지지만, 그때는 그 이벤트 대사에 그 인물이 말하는 줄(speaker·「이름: …」 머리)이 있어야 ✓.
- **갈고리(2026-10-30, 싼 모델 terra 기준 — `loop/hookStats.ts`, 발화마다 `v2.hook.<이름>` 상태, 끝 `v2.summary` data.hooks 에 수)**:
    | 갈고리 | 언제 | 무엇 | 발화 기록(`v2.hook.<이름>`) |
    |---|---|---|---|
    | H1 요청 뼈대 | **지웠다**(2026-12-01, 하네스 걷기 §10 5번) | — | — |
    | H2 인자 검사 | 모든 동사 실행 전 / 거절 직후 | 빈 기본값 걷기·규칙 표 보정 또는 돌려보냄 / 같은 id 로 고쳐 다시 | `arg_fix` · `arg_reject` · `retry_fix` |
    | H3 다음 호출 | 고쳐도 거절된 쓰기 뒤 | «[다음 호출] 동사(뼈대)» + 다음 차례 그 동사 우선(SoftToolRequirement) | `next_call` · `prefer` |
    | H4 쓰기 직후 확인 | 쓰기 동사 성공 직후 | 묶인 항목 기계 확인 — ✓ 자동 닫음+다음 호출, ✗ 이유 | `auto_check` · `auto_done` |
    | H5 동사 범위 | 항목의 상위 동사 전에 하위 도구 쓰기 | 항목마다 한 번 돌려보내고 상위 동사 우선 / 상위 동사 없는 종류는 기록만 | `scope` |
    | H6 문맥 정리 | 매 모델 호출 직전(transformContext) | 오래된 도구 결과 줄이기(8개 단위) + 상태 카드 | `context` |
    | H7 재주입 구체화 | 모델이 멈춰 할 일을 다시 줄 때 | «지금 할 것» 뒤 «다음 호출: 동사(뼈대)» | `reinject` |
    | H8 전략 바꾸기 | 같은 항목 같은 거절 두 번째 | 막지 않고 전략 글 한 번(그다음은 막힘) | `strategy` |

    모두 `options.v2` 가 있을 때만 걸린다 — 실행기 `getToolChoice` 우선은 v2 환경의 `preferToolNextTurn` 로만 서고, 문맥 정리는 `options.v2.stateCard` 가 있을 때만 돈다. v1·편집기 조수(옵션 v2 없음)는 그대로다.
  - H1 요청 뼈대는 **지웠다**(2026-12-01, 하네스 걷기 §10 5번): 요청 글에서 낱말 규칙(「X가 말을 걸」·「X와 싸우」·싸우·전투·엔딩…)으로 필수 요소를 뽑아 목록 전 상태 카드로 보이고, init 뒤 모델 목록이 덮지 못한 요소를 «요청 뼈대» gate 항목으로 덧붙이던 것이다. 리드 계획(`turn/split.ts leadPlanMessages`)에 싣던 «Required elements extracted by the editor» 도 뺐다. 목록은 모델이 쓰고 판정자는 모델 목록만 본다. `loop/requestSkeleton.ts` 에는 장르 쪽이 쓰는 `withoutDeclinedFights` 하나만 남았다(§10 6·7번에서 지운다).
  - 첫 쓰기 되돌림(`firstWriteBounces`)도 지웠다: 목록 없이 쓰기 동사를 부르면 되돌리지 않고 요청 한 줄 목록을 대신 적은 뒤 그대로 실행한다(`v2.todo.auto_init`). 첫 호출을 todo 로 이끄는 tool_choice(선언 뒤 게임 하나)는 그대로다.
  - H2 인자 검사·보정(`loop/argGuard.ts`, 감싸개가 모든 동사 실행 전에): 레지스트리 도구의 선택 칸 중 빈 글·빈 배열·null·잎이 다 기본값인 객체를 걷어 낸다(terra 는 스키마의 모든 칸을 기본값으로 채웠다 — patrol.directions:[]·graphic{…""}·members:[]·referencePurpose:"").
    규칙 표 `PRE_RULES`(도구 거절 글에서 뽑음): create_transfer_pair doorAt=출입구 칸 → 걸을 수 있는 쪽으로 doorAt=(x,y-1) 또는 출입구=(doorAt.x,doorAt.y+1), 둘 다 안 되면 doorAt 뺌 ·
    place_field_enemy 보초에 patrol 뺌 · upsert_troop 적이 비면 이름 맞는 적 하나(하나뿐일 때, 아니면 돌려보냄+후보) · 이벤트 id 가 그 맵에 없으면 다른 맵에 하나뿐일 때 맵을, 이벤트 이름이면 id 로(아니면 돌려보냄+그 맵 이벤트 목록) ·
    stamp_object 입구 하나짜리 기물을 출입구 이벤트 2칸 안에 찍으면 입구 칸을 그 이벤트에 맞춤 · 맵 밖이면 맵 안 가장 가까운 자리 · 완성된 집·이동 도착 칸을 덮으면 4칸 안 가장 가까운(맵 안에 다 들어가는) 자리.
    답이 하나면 고쳐 실행하고 결과에 «고침: …»(arg_fix), 아니면 실행하지 않고 «[인자 검사 — 실행 안 함]»+고친 호출 예시(arg_reject, 항목 실패로 셈).
    거절 뒤(`RETRY_RULES`=retryCandidates, 같은 호출 id 로 다시 — 기록이 성공을 싣는다): «<칸> 은/는 …» 검증 거절의 칸이 선택 칸이고 기본값처럼 보이거나 «…에서만»류면 빼고 · «존재하지 않는 이벤트 'X'» 가 이름이면 id 로 · stamp_object 무결성·집 거절이면 가까운 자리로(retry_fix).
    «(실패 아님)» 결과(마을 땅 미리보기·굴 입구 되돌림)는 항목 실패로 세지 않는다. 재생: `bun scripts/qa/assistant-v2/argGuardReplay.mts <판 폴더…>` — omo-loop-1030b terra 실패 28건 중 22건을 실행 전에 고친다.
    `withTransferRelocation` 도 같은 호출 id 로 다시 부른다(옮겨 이었는데 tool_end 가 FAIL 로 남던 것).
  - **거절 글(`loop/failureText.ts formatV2Failure`, 2026-10-30)**: 편집기 도구가 거절하면 v2 감싸개가 모델에게 가는 글을 바꿔 싣는다(v1·편집기 글은 그대로).
    예전 글은 `formatPiToolFailure` JSON — 200자에서 잘린 요약 + issues(같은 문장 되풀이, 규칙만, 보낸 값·고칠 방법 없음).
    지금은 영어로(사용자 결정 — 싼 모델은 영어 되먹임을 더 잘 쓴다): `Rejected: <도구> — <이유>` · `Blocking issues (N)` 최대 8(코드·맵·칸, 같은 칸 «xN») · `You sent: <거절 글이 말한 인자>=<보낸 값>` · `Already tried:` (같은 id 로 다시 불러 또 거절된 고침) ·
    `Fixed call: <도구>({…})`(420자 넘으면 «같은 인자 + 아래 고친 곳») + `Changes: remove patrol · a.doorAt.y 7→6 · drop N empty/default optional fields — 이유`. 고친 호출은 `correctionFor`(argGuard preCheck → retryCandidates → nextAfterFailure 같은 도구) 가 결정적으로 고른다.
    도구 오류 문장(한국어)은 고치지 않는다 — 자주 나는 것만(doorAt·적 그룹 비었음·patrol·patrol.directions·repelSteps·이동 도착 칸 막힘·완성된 집·이벤트 없음·graphic·edit_place 다시 짓기 안 함·출입구 봉쇄·인자 누락/모르는 인자) `EN_RULES` 로 옮기고 나머지는 `Tool said (Korean): …`.
    명령 모양 거절(`patch_event_page`·`upsert_event` 의 «커맨드 형식 오류 … event_command_assist 를 써라»)은 따로 옮긴다(`commandShapeEn`) — 조수 v2 에는 `event_command_assist` 가 없어 그 글대로 부르면 «there is no tool named» 가 돌아왔다(2026-11-12 Haiku prison). v2 사본은 지금 명령을 읽는 `get_event` 와 `add_event` 를 이르고 예시 한 줄은 그대로 준다. 맵·인물 이름·대사는 그대로.
    H2 고침·돌려보냄, H3 `[Next call]`, H8 `[Change strategy]`, H7 재주입(`Do now: … Next call: …`)·상태 카드, `[Relocated and linked]`·`[Graphic matched]` 도 영어다. 기록·실패 세기(state.failures·서명)는 원래 글 그대로다.
    할 일 고리 글도 모델 몫은 영어다: todo 도구 설명·스키마·op 결과(init/done ✓✗/block/bind…), `TODO_CHECK_SCHEMA`·`parseTodoCheck` 오류, H4 `[Auto-check ✓]`, H5 `[Verb scope — not run (not a failure)]`, `[Todo first]`·`[Repeated call blocked]`·`[Repeat warning]`·`[Todo auto-blocked]`, 요청 뼈대 카드, 재주입 머리말(관문·검토자·화면 검수·함수 마감), 화면 검수 고치기 차례 글(`vqaFixBrief`), 이어 받은 목록, 문맥 줄임 표시, 조우 꺼짐·그림 찾기 상한.
    기계 확인은 두 언어로 돈다: `runTodoItemCheck` 가 `CheckResult.detail`(한국어 — 장부·최종 보고) 과 `.en`(모델) 을 함께 낸다(`checks.ts` 의 `t(ko,en)`). 목록은 `store.view(n, true)`, 실패 기록은 `lastFailEn`. 항목 내용·막힘 이유·상태 줄(emit)·최종 보고·v2 시스템 프롬프트 본문(`src/ai/v2/prompt/systemPrompt.ts`·동사 카드)은 한국어 그대로다.
    재생: `bun scripts/qa/assistant-v2/failureTextReplay.mts <판 폴더 …>` — 판 저장본에서 실패 호출을 다시 돌려 예전 글/지금 글을 나란히 찍는다.
    tool_end 표시: «아직 짓지 않았다(실패 아님)»(make_place 설계 받기·땅 미리보기)와 H5 «실행 안 함(실패 아님)»은 ok:true(+notFailure)로 기록한다.
  - H3 거절 뒤 다음 호출(`loop/nextCall.ts nextAfterFailure`): 고쳐 다시 불러도 거절이면 분류해 «[다음 호출] 동사(채운 인자 뼈대) — 이유»를 결과에 싣는다 — create_transfer_pair 문앞 막힘 → 양끝 doorAt 뺀 같은 호출 ·
    upsert_troop 적 없음 → enemyIds 뼈대+후보 · 이벤트 없음 → 그 맵 이벤트 목록 · 거절 글이 이른 다른 동사 중 거절 뒤로 아직 안 쓴 것(비평 칸 «(3,10)» 을 뼈대에) · 찍을 자리 없음 → inspect.
    그리고 다음 차례 그 동사를 코어 `SoftToolRequirement` 로 우선한다(`env.preferToolNextTurn` — 알림 한 번, 그래도 다른 도구면 실행하지 않고 그 도구를 강제, todo 는 같이 불러도 됨).
    코어는 강제 3번째에 실행을 던지므로 실행기 `getToolChoice` 가 3번 내준 뒤 내린다(강제 최대 2). 그 동사가 불리거나 todo done·block·drop·start 면 내린다. Anthropic 확장 생각·로컬 CLI 는 걸지 않는다.
  - H8 같은 거절 두 번(`strategyAfterRepeat`): 같은 항목에서 같은 실패 서명이 두 번이면 옛 규칙은 바로 막힘이었다 — 시도 상한(3) 전이면 한 번은 막지 않고 전략 글을 준다(그다음 같은 거절은 막힘).
    edit_place 다시 짓기 거절: 고치기 항목(gate·critic·vqa)이면 «stamp_object 꾸밈 한두 번 뒤 block», 새로 만들기 항목이면 «make_place 새 맵 + create_transfer_pair» · stamp_object 자리 거절 → inspect 또는 block · 그 밖은 «같은 동사·모양을 버린다». 전략의 동사도 우선한다.
  - H4 쓰기 직후 확인: 쓰기 동사가 성공하면 묶인 항목(todoId, 없으면 진행 중)의 기계 확인을 바로 돌린다 — ✓ 면 그 자리에서 닫고(closedBy auto, `v2.todo.auto_done`) 결과에 «[자동 확인 ✓] … 다음: <항목> — 다음 호출: 동사(뼈대)», ✗ 면 «[자동 확인] 아직 ✗ — 이유»를 싣는다(실패로 세지 않음). 확인 없는(눈 확인) 항목은 건너뛴다.
  - H7 재주입 구체화(`continuationPrompt` opts.nextCallFor): 「지금 할 것: <항목>」 다음 줄에 «다음 호출: 동사(채운 인자 뼈대)» — 그 항목에서 거절 뒤 남긴 다음 호출(meta.nextCall, 그 동사가 성공하면 지움), 없으면 항목 확인 종류에서(`nextForItem`: 장소→make_place, 인물→add_people …, 눈 확인 항목은 글이 이른 동사). 발화 `reinject`.
  - H5 동사 범위(`loop/nextCall.ts VERB_SCOPE·scopeRedirect`): 항목 확인 종류마다 상위 동사(장소 make_place·author_forest_route·edit_place, 인물 add_people, 대사 add_people·add_event, 이동 create_transfer_pair)와 하위 도구(upsert_event·place_npc·patch_event_page·add_event_page·stamp_object)를 둔다.
    그 항목에서 상위 동사를 아직 안 불렀고 묶인 대상이 없고 이미 있는 맵·이벤트 이름을 가리키지 않는데 하위 도구를 부르면 항목마다 한 번 실행하지 않고 «다음 호출: 상위 동사(뼈대)»를 주고 그 동사를 우선한다(실패로 세지 않음, 같은 호출을 다시 하면 실행). 발화 `scope`.
    상위 동사가 없는 종류는 돌려보내지 않고 기록만 한다(`scope` data.missingHighVerb): **전투**(말 걸기 → 보스전을 한 번에 짓는 동사 없음 — upsert_enemy·upsert_troop·patch_event_page 조립), **엔딩**(축하 대사 → 엔딩 호출 — add_event + define_ending·patch_event_page 조립).
  - 상위 동사 둘(`sceneVerbs.ts`, 요청에 보스·싸우·마왕 / 엔딩·결말 낱말이 있을 때만 싣는다): `add_boss_encounter{mapId, boss{name, where, at, looks, enemy, troopId}, lines, afterWin, laterTalk}` — buildPeople 로 보스를 세우고(있으면 대사만), 적 그룹은 troopId → 이름이 맞는 DB 적 → 이름·외형 낱말 그림(`dungeon.ts enemyArtFor`, 해골 기사→enemy_skeleton_knight)으로 `ensureFoeTroop` 보스 그룹(시작 파티에 맞춤), 말 거는 페이지 끝에 보스전(도망·패배 불가, branchOnResult, 이기면 `sw_<이벤트>_beaten`)+격파 뒤 페이지(사라짐 또는 laterTalk). 지면 끝맺음 bossDefeatReturns.
    `add_ending_scene{mapId, title, lines(「이름: 대사」), epilogue, talkTo, afterSwitchId, after}` — define_ending(조건 없음, 에필로그·finalTitle) + 대사 줄 뒤 triggerEnding 이벤트: talkTo 면 그 인물 새 맨 끝 페이지, 아니면 스위치 조건 자동 실행(투명). 스위치는 afterSwitchId → after 낱말이 맞는 격파 스위치(스위치가 가리키는 이벤트·맵 이름, 보스 우선) → 격파 스위치가 하나뿐이면 그것. 언제가 없으면 거절한다(시작하자마자 끝나는 엔딩 방지).
    **beats**(2026-10-31): add_ending_scene 에 add_event 비트(appear·walk·emote·music·say)를 주면 `buildEvent(when:'enter', hostId:ev_ending_<slug>)` 로 무대 장면을 짓고 그 컷신 페이지에 격파 스위치 조건과 triggerEnding 을 붙인다(talkTo 없을 때). lines 중 비트에 이미 쓴 대사는 빼고 뒤에 붙인다. 씬 벤치 terra 엔딩 판정 「마을 사람들이 모여 축하하는 모습이 화면에 없다 — 대사창만 나열」 대응.
  - **장면 손질 검사**(`sceneCraft.ts sceneCraftProblems`, gameProblemTexts 에서 관문 항목으로): 이번 실행이 바꾼 페이지의 대사·연출을 영어 글과 Fix 호출로 짚는다 — `[scene repeat]` 같은 대사 두 번, `[scene name]` 본문 머리 「이름:」, `[scene thin]` 장면 요청인데 컷신 대사 <3, `[scene static]` 대사 ≥3 인데 걷기·돌기·감정·소리·효과 0, `[scene one-voice]` 대화 요청인데 한 사람만, `[scene off-post]` 원래 서 있던 말 거는 사람을 걸려 놓고 안 돌려놓음. 함수는 대사를 대신 쓰지 않는다. 컷신으로 보는 것은 장면 동사가 지은 이벤트(ev_v2cut·ev_cutscene·ev_ending_, 그 장면이 세운 사람 `_a_N` 제외)와 cutsceneControl·레터박스 페이지뿐이다 — 함수가 만든 막힌 길 안내(ev_world_gate_*)를 «얇은 장면»으로 짚었더니 terra 가 안내 글에 힌트를 덧붙였다(sc-narr-a1). 반복·이름표는 이번 실행에 새로 쓴 대사만, 한 페이지 안 반복은 한 플레이 경로(서로 다른 선택 갈래가 아님)일 때만 센다.
  - **add_event 다시 쓰기·들어오면**: `redo:<장면 이벤트 id>` 는 그 자리·그 트리거로 장면을 다시 쓴다(새 이벤트를 만들지 않음). redo·after 없이 같은 맵·같은 when(touch·talk)·3칸 안(또는 같은 where)으로 다시 부르면 실행기가 앞 장면을 자동 redo 한다 — 고치려고 다시 부를 때마다 장면이 겹쳐 같은 대사가 두 번 돌았다(씬 벤치 terra 배신·회상·마왕 등장). `when:'enter'` 는 그 맵에 들어오면 한 번(주인공은 도착 칸 = 가장 흔한 이동 도착 칸, 시작 맵은 시작 위치). 밟기 장면의 무대 모의는 그 장면 칸에서 시작하고(전에는 맵 왼쪽 위에서 모의해 거짓 「주인공과 N칸(안 보임)」 무대 문제 → 모델이 장면을 지웠다), 대사 거리 검사는 그 대사 순간의 자리로 잰다. after 장면을 다시 붙이면 앞에 붙인 장면(`v2-after-scene` 표지 뒤)과 「(장면 뒤)」 페이지를 바꿔 쓴다. 상점 NPC 의 첫 대화는 상점 창(`shop`)을 빼고 곧장 장면으로 가고, 상점은 「(장면 뒤)」 대화에 남는다(다시 이을 때 그 페이지에서 상점 명령을 되살린다). 「주인공 옆/앞」 자리 낱말, 마왕·유령류 등장은 연기 입자 뒤에 나타난다. **choose 비트**: `{do:'choose', who, text?, options:[{label, lines, gold?, item?, count?}]}` — script_cutscene 에 선택 비트가 없어 자리 표지(label `v2-choose-N`)로 짓고 컷신 뒤 그 자리를 choices 명령으로 바꾼다(취소 막음). gold 음수는 `fork gold>=` 로 감싸 모자라면 거절 대사, item 은 DB 이름으로 changeItem. after:'<NPC>' 와 쓰면 한 번만이라 되풀이 이득이 없다(씬 벤치 terra 흥정 — 손으로 쓴 중첩 선택지가 changeGold 형식으로 거절돼 막힘).
    H5 는 보스 전투(check.boss)·엔딩 항목의 하위 도구를 이 둘로 돌려보내고, 동사가 실리지 않은 실행에서만 «상위 동사 없음»을 기록한다. fantasy 바탕 저장본 확인: 보스 인물·대사·보스전 ✓, 엔딩 ✓(after:「마왕」 → 마왕의 동굴 보스 처치 스위치).
  - H6 문맥 정리(`loop/contextTrim.ts trimContext`, 실행기 transformContext 에서 `options.v2.stateCard` 가 있을 때만): 마지막 도구 결과 10개는 그대로, 그보다 앞은 글 700자만 남기고 그림은 뺀다 — 줄이는 경계는 8개 단위로만 옮겨 프롬프트 캐시 접두부를 지킨다.
    그리고 그 호출의 마지막 메시지 끝에만 상태 카드(진척 줄·지금 할 것+다음 호출·그 항목 마지막 ✗·남은 항목 6개)를 붙인다. 사본만 바꾸고 기록에는 남지 않는다. 줄인 수가 늘 때 `v2.hook.context`.
- 화면 검수 고치기 차례 상한(구 vqaFixBudget.ts)·도구 0회 고치기 재시도는 이 고리의 항목 시도·재주입 규칙이 대신한다(파일은 2026-11-11 리팩토링 R1 에서 지웠다).
- **최종 보고**(`finalReport.ts todoReport`): 「완료」는 열림 0·막힘 0·확인이 달린 항목 전부 ✓·고치기 상한 남은 문제 0 일 때만 — 조수 보고 뒤에 `[할 일 N/N ✓]` 표.
  아니면 「최종 보고(기계 확인 — 아직 완료 아님 …)」 + ✓/✗/막힘/뺌 표 + **보고와 다른 것**(조수 문장이 ✗ 항목의 이름과 «만들었다»류 낱말을 같이 쓰면 기계 결과로 고침) + 남은 문제·그림 없음·자동으로 지음 + 조수 보고(참고). 기록 `v2.todo.final`.
- **저장·이어 하기**: 상태는 `project.assistantTodo`(AssistantTodoState)로 afterMain 마다 프로젝트에 실려 체크포인트·끝 저장에 같이 간다. 다음 요청이 «계속·이어서·마저·남은 것·끝까지»면 열린(막혔던 것 포함) 항목을 되살리고 시스템 지시에 목록을 싣는다(init 하지 말 것).
- 기록 이름: `v2.todo.init|done|false_done|block|block_bounce|auto_block|reopen|auto_done|first|auto_init|final|restore`, `v2.loop.continue|stop`, `v2.loop_guard.warn|block`, `v2.gate.items|sync`.
- 확인 판: `/tmp` 같은 휘발 경로 말고 장면 벤치 `suite/scenes` 판으로(아래 «시험»). 결과 그림 `~/claude-viz/omo-loop-1030.html`.

## 빌더가 하는 것 / 못 하는 것

- 실내(`builders/interior.ts`, 손 도트 v5 및 테마 칩셋 실내): **2026-12-02부터 자동 견본 복사·자동 가구 채우기(`buildTierAroundLayout`·`buildTier`·`buildVenue`·`pickTemplate`·`vignettes`·`fillBare`·`dressEmptyRooms`·`dress_room`)가 완전히 배제되었다.** 모든 실내는 LLM 이 `find_pieces` 로 실제 칩셋 부품 id 를 확인한 뒤 `spec.layout` 으로 직접 셀 단위 설계해 짓고 `review_layout` / `edit_place(layoutPatch)` 로 보완한다(`!hasLayout(spec)` 은 즉시 거절). (역사 기록: 2026-10-29~11월 구경로의 `zones[].design`·자동 빈 바닥 채우기·3회 바운스 폴백은 아래 2026-12-02 절에서 제거됨.)
  북쪽 출구(`exits:["north"]`·「북쪽 뒷문」): 맨 북쪽 방 북벽 발치에 `locked door`(쇠띠 나무문, 서 있는 문 그림)를 놓고 벽면에 `round arch` 문틀을 함께 걸어(문만 두면 벽장처럼 읽혔다) 작은 뒷방을 지어 양방향으로 잇는다. 동·서 출구는 못 함(보고됨).
  요청한 주인공 물건이 최종 맵에 없으면 `anchor-missing` 실패 검사로 센다(되돌리기·완료 관문에 걸린다).
- 마을(`village.ts` → `author_beodeul_town`), 던전·동굴(`dungeon.ts` → `author_dungeon`), 일본 도시 거리·집(`jpCity.ts` → `compose_jp_city_street`·`compose_jp_region`·jp 실내).
  주택가·골목 요청(상가 낱말 없음)은 소품이 다 안 들어가도 상가 짜임으로 넘어가지 않는다. 씨앗 고르기에서 공원은 소품 셋 무게.
  시작 맵 위에 마을을 지을 때 `author_beodeul_town` 은 시작 칸을 통행 보장 칸으로 두지 않고 짓는다(칠하기 도구가 그 칸만 물을 건너뛰어 강 속 풀밭 네모가 남았다),
  다 지은 뒤 시작 칸이 막혔으면 `openStartCell`(`startOnBuiltMap.ts`)로 옮긴다. 시작 칸이 큰 땅 밖이면 `fixPlayerStart` 도 같은 함수로 옮긴다 —
  옛 시작 칸에 가까운, 맵 끝 두 줄 밖의 사방 트인 칸(이벤트 바로 위·아래 칸 피함). 예전 「아래 가운데」 끌기는 맵 맨 아랫줄에 세워 주인공 발이 화면 끝에 걸렸다(2026-10-29 야외 VQA).
  사람 자리(`resolveWhere`)는 시작 칸 바로 위·아래 칸을 쓰지 않는다(3/4 에서 몸이 겹친다).
  마을은 집이 서면 「완성된 집 보호」로 AI 가 다시 지을 수 없다 — 그래서 집 수(houseCount)는 짓기 전에 사본 위에서 씨앗 다섯 개를 시험해 고른다.
  **다시 지어도 맵 id 는 그대로다 (2026-11-12, `place/keepMapId.ts`).** 이벤트가 없고 다른 맵이 잇지 않은 마을은 `edit_place` 가 다시 짓는데, 집 보호 때문에 같은 id 로는 덮을 수 없어
  새 id `<id>_r2` 로 짓고 옛 맵을 지웠다. 그 id 가 그대로 남아 할 일 묶음이 없는 맵을 가리켰고(모델이 `todo bind` 로 다시 묶어야 했다) 독립 검수자는 «시작 맵이 지워졌다» 로 읽었다
  (2026-11-11 lay-tools 농장·항구). 이제 두 번에 나눠 싣는다: ① 새 id 로 짓고 옛 맵을 지운 상태를 체크포인트로 싣고(빌더 결과의 `relaidFrom` = 옛 id) ② `finishPlace` 가
  `keepRelaidMapId` 로 새 맵의 id 를 옛 id 로 바꿔(`renameMapId` — 맵 사전의 키·맵 id·시작 맵·그 맵을 가리키는 이동·맵 트리·청사진) `<동사>-keep-id` 체크포인트를 한 번 더 싣는다.
  집 보호는 «같은 id 의 맵이 남아 있을 때» 만 보므로 ②는 «`_r2` 맵이 통째로 사라지고 옛 id 의 맵이 새로 생김» 으로 읽혀 걸리지 않는다 — 관문을 건너뛰지 않는다.
  ②가 거절되면 워커가 그 변경만 되돌리고 새 id 그대로 간다(예전 동작). 고친 결과가 더 나빠 되돌릴 때는 ②를 하지 않는다(옛 맵이 그 id 로 돌아온다).
  확인: `layReplay.mts --apply-check`(편집기 적용 단계의 집 보호·맵 소실 물음을 흉내 낸다) 로 농장·항구 기록을 다시 돌리면 끝의 맵 id 가 `map_blank_start_r2` → `map_blank_start`,
  적용 거절 0 · 맵 소실 물음 0, 맵 그림은 전/후 화소가 같다. 시험 `test/aiV2KeepMapId.test.ts`.
  던전 다시 짓기는 사본 위에서 통째로(위층 지우기 → 1층 `rebuild:true` → 성공할 때만 반영). `variant` 는 씨앗을 민다. 요청한 적 낱말은 적 그룹 이름과 맞춰 `troops.field` 로,
  도구가 보이는 적을 0 마리 놓았으면(작은 동굴) 입구에서 먼 칸에 `place_field_enemy` 로 서너 마리를 세운다.
  테마 낱말(숲·독늪·화산·얼음·피라미드·마법사의 탑·이세계/마계 …)은 도구의 던전 `type` 14가지로, 함정→`gimmick:sandpit`·늪/화산→`bridge`·얼음→`iceslide`. 탑은 위로, 나머지는 아래로 내려간다(피라미드 보스는 맨 아래층).
  요청한 적·보스 낱말은 같은 그림 복제 적(`upsert_enemy`/`upsert_troop`, 도구가 쓸 세기로 맞춤)으로, 보스는 필드 적·층 수문장과 다른 그림만. 지은 뒤 층마다 보이는 적 3마리(탑 2), 마지막 층 가장 깊은 곳(보스 방)에 상자.
  레버 장치는 레버를 요청할 때만(통로 가운데 쇠창살 조각의 원인). 씨앗 4개(여러 층 3개)를 사본에서 지어 다리·장치·적·상자 수가 가장 맞는 것을 고른다.
  보스는 그림 배율 2.5배(`graphic.scale`, `scaleMode:auto`)에 몸 3×2(`footprint`, `passRows:1` — 발밑 한 줄만 막음)로 크게 그린다. 몸 여섯 칸이 빈 바닥이고 발밑 줄을 막아도 전에 닿던 칸이 다 닿는 자리여야 하며,
  안 되면 보스방 안 가장 가까운 자리로 `move_event`. 장치로만 이어지는 보스방은 보스 덩이 안 가장 먼 칸에서 잰다. 층 수문장은 길목을 지키므로 옮기지 않고 그 자리에 맞을 때만 2배.
- 몬스터 수집 첫 마을(`builders/monsterTown.ts`, `style:'monster'`): v1 `build_monster_game`(빈 프로젝트 전용, 지연 재료는 `PlaceBuilder.prepare` 로 기다림)을 `gymCount` 기본 1(맵 19개)로 부르고,
  첫 마을 묶음(마을·북쪽 1번길·연구소·센터·집·도구점·2층)만 결과·비평 대상으로 돌려준다. 맵 이름을 「주인공의 집」「몬스터 센터」로, 첫 길 이름을 마을 이름에 맞추고, 생성기 기본 주민 넷을 뺀다(마을 사람은 `add_people`).
  뒤 캠페인도 함께 생기는 것은 경고로 보고한다. 다시 짓기·고치기는 못 한다. 연구소 겉모습은 일반 집 키트(지붕 색만 다름) — 칩셋에 연구소 건물 키트가 없다.
- 조선(`builders/joseon.ts`, `style:'joseon'`, 빌더 목록 맨 앞, 2026-10-28): 「조선 시대 한양 사극」 요청에 모델이 `style:"joseon"` 을 줬는데 마을 빌더가 style 을 안 보고 버들항 유럽식 목조 마을을, 주막·포도청은 판타지 실내 v5 를 지었다.
  이제 `make_place`·`make_game` 이 원문 요청·명세에 조선 낱말(조선·한양·사극·고려·한옥·양반·저잣거리·포도청·관아·동헌·사또·주막·암행어사·바람의나라)이 있으면 style 을 `joseon` 으로 바꾼다(`localizeCultureSpec` — style 이 fantasy 여도. 마법 학교·센고쿠·일본·현대·몬스터·무협 style 은 그대로).
  조선 칩셋으로 한 장을 짓는 결정론 경로는 등록 장소뿐이라 낱말로 하나를 골라 `import_region_reference` 한다: village/street → 이름이 성·도성이면 국내성(96×96), 촌·시골이면 마을 20호(64×56), 아니면 요청 원문 해시(`hints.requestKey`)로 둘 중 하나 — 게임마다 다르고 같은 요청은 같다(이름·테마에 저잣거리·장터·시장이면 `dress_joseon_market` 좌판), interior → 주막·관아(포도청·동헌)·대장간·약방·서당·궁 어좌전·침전·회랑·서고·민가(이름 낱말 먼저), cave/dungeon → 동굴, 이름에 사냥터·들판 → 사냥터.
  빈 시작 맵은 같은 id 로 다시 쓴다(시작 위치는 남쪽 가운데 걸을 수 있는 칸). 방 여러 개(주막 + 뒷방)는 둘째 구역부터 등록 방을 새 맵으로 가져와 첫 방의 북벽 밑 걸을 수 있는 칸(들어오는 칸에서 먼 순)과 그 방의 들어오는 칸을 `create_transfer_pair` 로 잇는다. 등록 방은 종류마다 한 장뿐이라 방 그림은 판마다 같다. 주인공 물건은 등록 방 가구 그대로다(경고). 조선 지식 카드는 조선 낱말이 있거나 지금 맵이 joseon_baram 일 때만 싣는다.
  같은 함수가 일본 현대 낱말(일본·도쿄·오사카·교토…, 센고쿠·에도 낱말이 없을 때)이 있는 village 를 `jp-modern` 으로 보내 일본 빌더가 짓게 한다. 무협(무림·강호·객잔·문파)은 전용 칩셋이 번들에 없어 마을·실내가 버들항·v5 로 지어지고 missingArt 로 알린다.
- 한국 현대 실내(`make_place`의 `type:"house"`, `style:"kr-modern"`)는 `hints.program`이 없으면 시설 카탈로그에서 장소 이름과 테마를 찾는다. 오래된 아파트는 복도·계단이 있는 기존 `mc_old_apartment`, 만화 카페는 부스와 책장이 있는 `mc_manga_cafe`로 짓는다. 일반 카페·편의점은 기존 구성을 쓰고, 장소의 쓰임이 그대로인 편집은 저장된 프로그램과 씨앗을 이어받는다.
- 마법 학교(`builders/wizarding.ts`, `style:'wizarding'`): 야외(`type:"village"|"street"`)만 `WIZARDING_BUILDER` 프리셋(`courtyard`·`hogsmeade`·`quidditch`)으로 짓는다. **2026-12-02부터 실내(`type:"interior"|"house"`)는 `steampunk`·`cyberpunk` 와 동일하게 `interiorBuilder` 로 라우팅되어 `find_pieces({style:"wizarding"})` + `spec.layout` 직접 설계를 요구한다.** (역사 기록: 2026-10-28 구경로의 `build_wizarding_space` 프리셋 실내 자동 복사는 2026-12-02 배제됨.)
- 두 선택 대화 장면(`scene.ts`, 동사 `add_scene`): 확정 연애 기획(romance-scene 계약)이 있으면 `author_romance_scene` → 상대 그림을 짝 얼굴 칩으로 바꾸고 상대 줄 앞에만 얼굴(`withSpeakerFaces`, 주인공 줄은 얼굴 지움) → `inspect_romance_scene`.
  현대 무대(일본 도시·학교 칩셋)인데 주인공이 판타지 기본 걷기 그림이면 `upsert_actor` 로 남학생 칩(짝 얼굴 포함)으로 갈아입힌다(외형 프리셋을 쓰는 배우는 그대로).
  계약이 없으면 `place_npc` 한 번(첫 대화 + 선택별 반응·자기 스위치 A/B + 선택별 재대화 쪽)을 세우고 `runSceneTest` 로 두 선택·재대화를 돌린다. 출하 플레이어 확인 `scripts/qa/runtime/v2-romance-scene.scenario.mjs`.
- 조건 카드: 몬스터 마을 카드는 보는 맵이 몬스터 계열일 때(아니면 `make_place style:"monster"` 첫 호출에 화풍 관문이 준다), 대화 장면 카드는 연애 계약이 있을 때만 싣는다 — 요청 낱말로는 싣지 않는다(2026-11-30). 그 밖에는 `read_specs{names:["scene"]}`(`src/ai/v2/prompt/systemPrompt.ts conditionalCards`, 각 ≈420자).
- 사람 그림: 장르 잠금이 강제 중이면 허용 칩만 고른다. 「몬스터 수집」 꼬리표는 적 낱말로 보지 않는다(Scarloxy 주민 칩이 통째로 빠져 할아버지가 소년 그림이 됐다). 바깥 맵에서는 같은 부름의 사람끼리 바로 옆에 세우지 않는다.
- 사람(`people.ts` → `place_npc` 두 쪽: 첫 대화 → 자기 스위치 → 다음 대화), 자리 낱말(입구·광장·문 앞)을 걸어 닿고 길을 막지 않는 칸으로.
  바깥 맵 사람은 길(칸 이름표·태그로 판정한 길 칸) 위보다 길가를 고른다(점수 +8).
- 사건(`events.ts` → `script_cutscene`, 게임 시작 자동 1회), `probeCutscene` 문제를 경고로.
- 없는 물건(`drawObject.ts` → `generate_missing_object`): 그리기 카드만 띄운다(`draw_object` tool_end 가 카드를 연다 — `aiStoreCard.ts STORE_CARD_TOOLS`). 그린 뒤 후속 지시는 `place_object` 로 놓는다.
- 이미 있는 실내를 고칠 때(v2 기록 없음): ① 방 종류만 / 종류+크기로 다시 지어 네 층 타일이 원래와 **똑같으면** 그 인자에서 고친다(`adoptExactInterior` → `interiorEditFromArgs` — 견본 가구 비키기·뒷문 자리가 된다).
  ② 다르면 다시 짓지 않고 덧찍는다(`builders/interiorEdit.ts` — 빈 바닥 덩이에 쓰임 한 벌 `stamp_object`, 길 막으면 되돌림). 어느 쪽이든 바닥·벽 재질은 원래 것.
- 컷신 걷기는 실제 통행 격자에서 런타임 길찾기(`planApproach`)로 따라가 본다 — 3걸음 미만·못 닿음이면 목표를 고치고 `cutscene-walk` 검사로 남긴다. 비평은 걷는 길의 프레임(최대 5장)을 본다(`critiqueStaging`).
- 자리 낱말(`resolveWhere`): 방 이름(홀·부엌…), 「X 옆/앞/뒤」(칸 이름표로 물건 찾기), 한쪽·벽 쪽·북/남/동/서쪽 벽·구석·창가·가운데.
- 실내 사람 자리 비용(`people.ts personSpotCost`, 2026-10-29 room-vig6 tavern 88 — 주인·선원·일꾼이 양탄자 윗머리에 위아래로 붙어 섰다): 문 곁 2칸 안 6 · 가구의 하나뿐인 접근 칸 6(벽 그림·창 제외) · 다른 사람 바로 위·아래 4(옆 1) · 큰 양탄자(이어진 칸 6 이상) 위 4. `resolveWhere` 가 실내 사람 후보 점수에 더한다(금지가 아니라 비용). 끝맺음의 `eventReach spreadCrowdedPeople`(붙어 선 사람 둘레 비우기)에 같은 비용을 «막는 칸» 조건으로 더했다 — 실내 사람이 비용 4 이상이면 둘레가 열려 있어도 옮기고, 옮길 자리도 비용 4 미만만 고른다. 방 하나만 짓는 판은 끝맺음이 없어 `finishPlace`(다시 짓기로 바닥이 바뀐 뒤)에서도 부른다(탈출·추리 인물 포함).
- 실제 게임 판(vm4·vm5-1029) 실내 major 로 더한 것(2026-10-29):
  - 사람 자리 비용에 가구 그림 칸 위 4(바 의자 줄·의자에 파묻힘)·벽 사이 한 칸 문틈 6(양옆이 가구 아닌 벽, 앞뒤가 열림 — 두 방을 가르는 틈에 낀 NPC)을 더했다. 카운터 뒤 주인 줄은 가구라 문틈이 아니다.
  - `eventReach.reachFrom` 은 앵커 칸(시작 칸)을 막는 이벤트가 있어도 연다 — 시작 칸이 층 이동 출입구 위면 맵 전체가 「닿지 못함」이 되어 `spreadCrowdedPeople` 이 후보 0 으로 아무도 못 옮겼다(vm4 argon mystery: 여관 주인·악사가 카펫 통로에 위아래로 붙음).
  - `personName` 의 사람 낱말에서 「여관」을 뺐다(여관 주인·여관지기만 사람), 장부·기록·수첩·명부·금고·열쇠·발자국은 사람이 아니다 — 「여관 장부」가 손님 칩으로 지어져 시작 문 바로 위에 섰다(vm4 terra mystery).
  - `examineArt.showExaminedThing` 은 바닥 소품(받침대·상자)을 세울 칸이 큰 양탄자·문 곁·가구의 하나뿐인 접근 칸이면(사람 자리 비용 4 이상) 3칸 안의 괜찮은 맨바닥으로 이벤트를 옮긴 뒤 세우고, 그런 칸이 없으면 세우지 않는다(카펫 한가운데 단서 받침대가 통로를 막음 — vm4 argon·flash mystery).
  - `exitDress` 는 바닥에 선 칩 그림 문(벽면 아래도 남쪽 틈 줄도 아닌 철창·문 칩)을 보이지 않는 문으로 본다 — 방탈출이면 북벽 발치 문 그림(이벤트 그림은 투명으로)이나 남쪽 틈으로 옮긴다(vm5 flash escape: 철창 문이 방 한가운데 양탄자 위에 섬).
  - `eventReach` 의 사람 판정에서 사물 시트(`charset_object*`) 칩은 뺀다 — 시계 속·책상 위 상자 이벤트를 「가구 칸 위에 선 사람」으로 보고 바닥으로 끌어냈다(vm4 terra·vm5 argon escape 재생).
- `add_people` 의 `at {x:0,y:0}` 은 모델이 채운 자리표시로 보고 버린다(셋 다 (0,0) 이라 왼쪽 위에 몰렸다). 펴진 도구 최상위에 빈 문자열 role 로 온 찌꺼기는 목록이 있으면 사람으로 붙이지 않는다(`flatWrapper` — 이름 없는 인물이 한 명 더 섰다).
- 빈 바닥 줄이기(`interior.ts`, 0.85·0.72·0.62 배)는 기물 부딪힘이 늘면 그 배율을 받지 않는다(`crashesOf`: 같은 칸 조각 버림·겹침 1, 「옆에 닿는 칸이 없다」 1/3, 1 이상 늘면 거절) — room-vig6 horror-ward 76~78: modern_city 병동 견본을 10×11 로 줄여 침대 넷·모니터 셋이 겹쳤다. 같은 명세에서 이제 13×15(맨바닥 31%), 0.62 배(부딪힘 15)는 버린다.

## 게임마다 다른 기본값 — 같은 뼈대가 같은 방이 되지 않게 (2026-11-16)

감독·오너 «조수가 짓는 게임이 매번 비슷하다 — 집·소품이 매번 같은 것, 방이 통째로 같은 것 둘 다 문제». 같은 인자에 씨앗만 바꿔 여섯 판씩 잰 결과
(`~/z-project/assistant-fable-runs/av2-variety`, 모델 없음):

- 실내 칸 배치는 받은 그대로 깐다 → 같은 뼈대 여섯 판이 화소까지 같았다(대성당). r6·r7a·r7 의 대성당 뼈대(24칸 폭 · x=17 칸막이 · 붉은 융단 · 긴 의자 줄)는 지시문의 예가 아니라 모델의 습관이었다(지시문에 예배당 예 없음).
- 마을 카드의 종류 예 첫째(fishing-cove)를 세 판 모두 그대로 보냈다. 땅 그림 답의 목록도 표의 차례라 바닷가 마을마다 fishing-cove 가 맨 앞.
- 실내 목록 카드의 «이 요청에 맞는 기물» 이 늘 같은 차례 — r7 대성당은 앞 스물셋 가운데 열하나를 옮겼다. 방 구성 그림도 용도마다 늘 같은 두셋.
- 포구 마을의 일터는 여섯 판 모두 회벽 화물 창고, 작은 집은 늘 4×6 두 채(고리 거리마다 후보를 다 시험해 같은 킷이 먼저 맞았다).
- r6·r7a·r7 의 집 벌·광장·숲이 같았던 것은 하네스가 같은 프로젝트 id(950ee989…)를 박아 겉모습 열쇠가 같았기 때문이다 — 실사용자는 게임마다 열쇠가 다르다(열쇠 여섯이면 집 벌·광장·숲·바닥이 갈린다).

고친 것(모두 조수 실행 — 게임 열쇠가 있을 때만, 같은 열쇠·같은 소금이면 늘 같다):

- 실내 게임 색(`place/interiorPalette.ts`): 칩셋 표에서 색 한 벌(끝 낱말만 색 낱말인 같은 칸 모양의 기물 — 깃발·침대·꽃병, 깔개 줄)을 찾고, 게임마다 천 색 하나를 고른다(`gameColour`).
  그 색은 목록 카드로만 건넨다 — «이 게임의 평면» 줄 끝의 `This game's cloth colour: <색> (<그 색 id들>)`, «이 요청에 맞는 기물» 에서 한 벌마다 이 게임 색 식구가 앞, 깔개 목록도 이 게임 색이 앞.
  **짓기는 모델이 적은 id 를 그대로 깐다**(감독 2026-11-16 — 이야기가 붉은 깃발을 말해 모델이 banner red 를 적었으면 붉은 깃발이다; 처음엔 짓기가 색을 바꿨다가 뺐다).
  모델이 쓰지 않는 칸인 천장만 짓기가 고르고(`interiorCeiling`, 게임 열쇠 + 장소 이름), 칸 배치 선언에 `ceiling:<id>` 로 적어 다시 깔 때 그대로 쓴다. 적힌 것이 없는 옛 방·열쇠 없는 실행은 기본 천장.
- 마을 카드의 종류 예 넷(`villageKindExamples`): 요청에 가까운 종류(nearestVillageKind)가 앞, 나머지는 열쇠로 섞은 차례, 글자 수는 고정 예 넷 안. 땅 그림 답의 «이 물에 맞는 종류» 무리도 열쇠로 섞는다.
- 실내 목록 카드의 «이 요청에 맞는 기물» 차례 · 방 구성 그림(room_parts · 설계 받기)을 열쇠로 섞는다 — 실리는 무리는 같다.
- 마을 시공기: 일터 건물과 집 자리마다 씨앗이 앞에 세운 킷을 한 채씩 가까운 자리에서 먼저 본다(안 맞으면 예전 차례). 게임 열쇠가 없는 마을은 예전 그대로(houseSets 의 열쇠 없는 판).
- 종류의 일터는 늘 선다 — 어느 킷인지만 씨앗이 고른다. 은행 lay-base-harbor 는 씨앗이 먼저 앉힌 창고(mk-warehouse) 문 앞에 길이 닿지 않아 길 단계가 일터를 통째로 뺐다(7채 → 5채, 역할 있는 건물 0). 이제 길 단계에서 일터 문에 길이 닿지 않으면 같은 킷 먼저, 그다음 그 종류의 다른 일터 킷으로 9칸 안에서 «문 앞 길이 닿는 자리» 를 찾아 다시 앉힌다(`beodeulVillage.ts` 문 앞 길 단계, `report.moved` 에 적는다). 종류 일터 킷이 없는 마을(열쇠 없는 판 포함)은 예전 그대로.

실제 모델 탐침(Opus 5.5 medium, 판마다 새 프로젝트 id, 첫 턴만 — `~/z-project/assistant-fable-runs/av2-variety/live`) 뒤에 더 고친 것:

- 예를 섞어도 «바닷가 마을» 이면 모델이 fishing-cove 를 직접 적었다(main 4/4). 땅 그림 답의 문장을 «요청이 종류를 말할 때만 적어라 — 비우면 게임이 땅에 맞게 고른다» 로 바꿨다 → 가지 넷 중 넷이 비우고 saltern·shipwrights 가 섰다.
- 성당 뼈대는 모델의 습관이다(room_parts 를 부르지 않고 목록 카드만 읽는다). 목록 카드에 «이 게임의 평면» 한 줄(`interiorCatalog.ts planLine`) — 제단 쪽(그 예제 방에 같은 쪽을 보는 기물이 둘 이상일 때만 동·서 끝: 예배당은 pew E2·altar E) · 곁방 쓰임(같은 예제 건물의 다른 방, 길목 빼고) · 입구 자리. 낱말은 칩셋 예제 표에서 오고, 열쇠가 없으면(전체 게임 지시문·사람 편집) 싣지 않는다. 뼈대 2/4 → 3/4.
- 확인 빌드 하네스: r2–r7 의 실행 사본 `r*/vm/prepare-pinned.ts` 가 요청마다 같은 저장소 id 를 박았다. `wholeGamePrepare` 는 늘 새 id, 고정은 `--project-id <uuid>` 로만(`initLocalProjectStore({projectId})` — 새 저장소에만), `baseline.json` 에 `pinnedProjectId`.
- 그림이 더 필요하다: 버들항 실내 바닥·벽은 재질마다 한 벌(같은 재질의 다른 색 없음), 예배당 기물도 쓰임마다 한 벌(기둥만 여섯).

은행 재생: 새 난수를 뽑지 않는다(씨앗은 이미 있는 variety·salt·projectKey·nonce 에서). 은행은 기록된 소금과 projectKey 를 돌려주므로 재생은 결정적이다 —
다만 같은 기록의 맵이 그때와 다른 색·다른 집으로 깔릴 수 있다(«저장본과 타일이 같은 맵» 칸은 better: none 이라 나빠짐으로 치지 않는다).
지시문 상한: 방탈출 66,686(상한 66,700) · 판타지 35,328(상한 35,328, 마을 카드가 실리지 않는다).
그림이 모자란 것: 버들항 실내는 바닥·벽 재질에 «같은 재질의 다른 색» 표가 없어 바닥·벽은 모델이 적은 그대로다. 던전 기물·바닥 무늬는 #4736(던전 겉가죽)이 게임 겉모습으로 맡는다.

## 명세 은행 — 모델 없이 빌더만 다시 돌려 전/후를 잰다 (2026-11-11)

**왜.** v2 는 모델(값싼 Terra)이 명세(청사진·장소·경로 단계)만 쓰고 함수가 맵·문·출구·적·HUD·끝맺음을 짓는다. 이번 주 눈가림 플레이가 짚은 결함은 거의 그 함수 쪽이었는데,
고친 것은 저장본 두세 판을 손으로 보거나 90분짜리 Terra 판을 다시 돌려 확인했다. 은행은 그 사이를 메운다 — 저장된 Terra 판에서 «모델이 보낸 도구 호출»만 남겨 두고,
빌더를 고칠 때마다 그 명세 전부를 지금 코드로 다시 지어 수치와 1배 그림을 전/후로 견준다. 모델 호출은 0번이다.

**한 줄(빌더·끝맺음을 고친 사람이 PR 앞에 돈다).**

```bash
bun scripts/qa/assistant-v2/specBank.mts ab --out /tmp/bank            # 기준(origin/main)의 빌더 → /tmp/bank/a, 지금 작업 폴더의 빌더 → /tmp/bank/b, 대조 표
bun scripts/qa/assistant-v2/specBank.mts run --at origin/main --out A  # 나눠서 돌릴 때 (일부만: --only fun-x1,lay-main-village)
bun scripts/qa/assistant-v2/specBank.mts run --out B && bun scripts/qa/assistant-v2/specBank.mts --diff A B
```

**재생은 진짜 모델을 부르지 않는다 — 첫 `[pi-usage]` 줄을 보고 자리를 뜬다(hard rule, 2026-11-12).** 재생은 모델 자리에 대본(`streamFn`)을 앉히는데, 로컬 CLI 제공자(`local-cli:*` — Haiku 판이 찍힌 길)는 대본을 무시하고 진짜 CLI 를 띄운다.
2026-11-12 Haiku 판 여섯을 임시 은행에 뽑아 재생했더니 실제 게임 여섯 판이 돌았다(CLI 호출 약 1,180번 · 캐시 읽기 약 3.6억 토큰 — 로그는 처음부터 «호출 0/N 재생»과 0 이 아닌 사용량을 찍고 있었다).
- `specBank/spec.mts replayEngine` — 대본을 받는다고 확인된 제공자(`openai-compat:*`)만 그대로 넘기고 나머지는 대본용 기본값(`openai-compat:opencodex` · `gpt-6.1-terra`)으로 바꿔 재생한다. 명세의 `source` 는 그대로 두고 replay.json 의 `engine` 에 넘긴 것을 적는다.
- `realModelSign` — 실행기가 찍는 `[pi-usage] input=N cacheRead=M` 이 0 이 아니거나, 턴이 끝났는데 대본이 한 번도 안 불렸거나(«모델 자리 0») 기록된 호출을 하나도 못 냈으면(«호출 0/N 재생») 재생을 끊고 **exit 3** 으로 크게 알린다. `specBank.mts run|ab` 는 exit 3 을 받으면 남은 게임을 띄우지 않고 멈춘다.
- 사람 쪽 규칙: **재생의 첫 `[pi-usage]` 줄은 `input=0 cacheRead=0` 이다. 그 줄을 보고 나서 자리를 뜬다.** 0 이 아니면 바로 죽인다.

**한 번에 4개까지(hard rule, 2026-11-11).** `--jobs` 기본은 4 다(`run` 은 4개, `ab` 는 전·후를 합쳐 4개 — 한 번에 2개씩). 재생 하나가 코어 하나와 3~4GB 를 쓰고, 같은 기계에서 모델 판(Terra 측정 묶음·작업자의 로컬 Terra 요청)이 돌 때 은행을 넓게 띄우면 그 판의 턴이 시간 제한에 걸린다 — 이 은행을 처음 만든 날 한 번에 12~14개로 돌려 부하 평균 50~110 을 만들었고, 그 사이 로컬 Terra 판 하나(`r1-fun`)가 멈췄다(멈춤 자체는 편집기↔워커의 끝없는 기다림이라는 제품 결함이었고 #4627 이 고쳤지만, 부하가 그 결함을 더 잘 밟게 한다). **모델 판이 도는 동안에는 4개보다 넓게 돌리지 않고, 로컬 Terra 판이 도는 중이면 리드에게 묻는다.** 기계가 비었을 때만 `--jobs` 로 올린다.

잰 시간(32코어, 2026-11-11 — 모두 다른 작업자들이 기계를 쓰던 때): 은행 전체(게임 하나 10판 + 장소 하나 39판)를 전·후 같이, 한 번에 6~7개씩(합쳐 12~14개) 돌려 **18분 31초 ~ 21분 35초**(1,111초 · 1,295초 — 재생 920~1,136초 + 재기). 가장 긴 판은 `jrpg-x1` 870~920초, 게임 판 하나 4~16분, 장소 판 하나 15~60초, 장소 둘만 `ab` 로 91초. **기본 4개로는 아직 재지 않았다** — 재생 시간의 합이 한 번에 약 5,700초이니 `run` 한 번이 30분 안팎, `ab` 한 줄이 한 시간 안팎일 것이다(추정). 급하면 `--only` 로 고친 것이 닿는 판만 돈다(사막 세계면 `fun-x1,jrpg-w3,jrpg-v2`). `ab` 의 진행 줄은 `<결과>/a.log`·`b.log` 에, 대조는 `<결과>/diff.json` 에도 남는다.
`--at <커밋>` 은 그 커밋의 작업 폴더를 `/tmp/spec-bank-<커밋>-<pid>` 에 만들어(패키지는 이 폴더의 것을 잇는다) 그 빌더로 재생하고 끝나면 지운다 — 작업 폴더를 건드리지 않는다.
재는 자(탐침)는 늘 지금 폴더의 것이라 옛 빌더로 지은 게임도 같은 자로 잰다. 결과 폴더: `<게임>/project.json · replay.json · metrics.json · maps/*.png`, `bank.txt`(게임마다 표 하나 + 은행 합계), `bank.json`. 결과 폴더는 은행 한 번에 약 4.3GB 다(판마다 project.json 92MB — 칩셋이 든 프로젝트 전체) — `ab` 한 번이 8.6GB 이니 `/tmp` 에 두고 보고 나면 지운다.

**은행에 든 것** — `harness-data/assistant-capability/spec-bank/*.json`(54개 · 2.7MB — 2026-11-13 직접 플레이 두 판 r2s-fun · r2t-fun, 둘째 판 r3s-fun · r3b-fun 을 더했다). `specBank.mts list` 가 표로 보인다.

| 갈래 | 판 | 어디서 |
|---|---|---|
| 게임 하나(여러 턴) | 11 — `fun-v2`(세계 없음) · `fun-w1`(증기 도시) · `fun-w2`(선사) · `fun-w3`(설원) · `fun-x1`(사막) · `jrpg-v2`(세계 없음) · `jrpg-w1`(설원) · `jrpg-w2`(버들항) · `jrpg-w3`(사막) · `jrpg-x1`(버들항) · `r1s-fun`(증기 도시, Sonnet 5.5 — 2026-11-12 「증기의 심장」 눈가림 증거 판) | `assistant-fable-runs/<판>` — 「재밌는 게임 만들어 줘」·「판타지 RPG 게임 하나 만들어 줘」 + 후속 두 번 |
| 장소 하나(한 턴) | 39 — `lay-main-*` 24 · `lay-base-*` 15 | 맵 깔기 24가지(`map-vqa` 의 두 묶음) |

새 판 더하기: `bun scripts/qa/assistant-v2/specBank.mts extract <판 폴더>…`(게임 하나를 지은 판 폴더 `RUN.txt`·`session/`·`project/`, 또는 `map-vqa` 의 과제 폴더. 지금 도는 측정 묶음 `r1-*` 은 같은 하네스가 만드는 폴더다 — 끝나면 뽑아 넣는다, 아직 안 넣었다). v1 판은 받지 않는다. 명세에 열쇠·토큰 꼴이나 이 기계의 절대 경로가 있으면 뽑기가 거절한다.

**뽑기(`specBank/extract.mts`).** session/turns/NNN.json 의 `toolArgs`(시작 차례)와 `toolCalls`(끝 차례)를 이름별 k번째끼리 맞춘다.

- 남기는 것: 사용자 글 · 실행기에 간 글(앞 요청 메모 포함) · 호출 이름·인자 · 그때의 성공 여부와 결과 요약 160자 · 모델이 멈춘 자리 · 완성 뒤 윤문 차례의 시작 · 그때 판정.
  저장본에서는 장소 소금(`assistantTodo.memory.places` 의 `spec.salt`) · 맵 id 의 이름 · 인자에 나온 이벤트 id 의 자리 · 함수·판정자가 덧붙인 할 일 항목의 글 · 턴 뒤 저장본 요약(맵 타일 지문, 이벤트의 갈래·이름·칸·내용 지문).
- 버리는 것: 모델의 글 · 결과 본문 · 그림 · 지시문·토큰 수 · 상태 줄(재생이 다시 만든다), 글이 아닌 턴(중단), 끝 기록이 없는 호출(은행 전체에 1개).
- 읽기 호출(get_·list_·find_·inspect…, 은행 호출의 약 30%)은 **버리지 않는다** — 읽기가 뒤 쓰기의 관문을 여는 도구가 있고(참고문서·윤문 스킬·`load_tools`) 값이 싸다. `read` 표시만 한다.
- 모델이 멈춘 자리: 시간표(`timeline`)가 있는 판은 재주입이 낀 자리, 없는 판(지금 은행 전부)은 할 일이 «No open items» 로 끝난 `todo` 뒤.

**재생(`specBank/replayGame.mts`).** 하네스와 같은 빈 프로젝트(공용 자료를 올린 뒤의 `createBlankProject` + 제목)에서 턴마다 **제품 실행기 그대로** 돈다 — `runPiAgent` + v2 턴 갈고리(`createV2Turn`), 모델 자리에만 대본을 앉힌다(`RunPiAgentOptions.streamFn`).
그래서 도구 감싸개·할 일 고리·끝맺음 자동 짓기·끝맺음 관문·`finishTurn` 의 «완료» 판정이 출하 코드로 돈다. 대본은 호출마다 다음 도구 호출을 내고, 그때 모델이 멈춘 자리에서 멈춘다.

| 무엇 | 어떻게 |
|---|---|
| 같은 명세 = 같은 결과 | `Math.random`·`crypto.randomUUID` 를 호출 자리마다 다시 심은 난수로 바꾼다. 네트워크(`fetch`)는 막는다 |
| 장소 소금 | 빌더의 `salt: Math.floor(Math.random()…)` 줄에서 온 난수에는 그때의 소금을 돌려준다(호출 스택의 줄을 읽어 가린다). 이름은 `make_place` 인자, 아니면 빌더가 방금 견준 장소 이름. 기록이 없는 판은 장소 이름에서 정한 값 |
| 그때의 id | 맵 = 이름으로, 이벤트 = 같은 맵의 갈래+이름(같은 칸 먼저), 도중에 생겼다 지워진 이벤트 = 그 id 가 처음 나온 결과 글의 차례, 생성 그림 = `generate_art` 결과 글의 id. 못 찾으면 그대로 부르고 센다 |
| 할 일 항목 번호 | 함수·판정자가 덧붙인 항목(`g…`·`c…`·`v…`)은 번호가 밀리므로 글 앞머리로 같은 항목을 찾는다 |
| 모델 쪽 판정자 | 독립 검토자·화면 검수는 끈다(`OPRN_V2_ADVISOR=0`·`OPRN_V2_VQA=0`), 장소 비평가·방 설계 같은 보조 호출은 네트워크가 막혀 실패한다. 그때 그 판정자가 다시 연 자리에서는 남은 대본을 이어 붙이고 그 수를 적는다 |
| 그림 생성 | `generate_art` 는 자리표시 그림을 받는다(그 그림을 가리키는 뒤 호출이 그때처럼 이어지게) |
| 공용 자료 | 편집기처럼 공용 DB(이 기계의 `shared-content.sqlite` — 공용 캐릭터 칩·타일셋)를 올린 **뒤에** 빈 프로젝트를 만든다. 빠지면 빌더가 고른 공용 캐릭터 칩이 프로젝트에 없어 그 이벤트의 저장이 거절된다(`jrpg-x1` 이 그랬다 — 경로 짓기가 첫 이벤트에서 멈췄다) |
| 이름이 바뀐 도구 | `build_world` ↔ `build_places`(인자는 같다)는 그 작업 폴더에 있는 쪽 이름으로 부르고 센다(`replayGame.mts` 의 `RENAMES` — 도구 이름을 바꾸는 PR 이 한 줄 더한다) |
| 지금 규칙이 돌려보내는 청사진 | 그때는 받았는데 지금 `write_blueprint` 가 «Blueprint not saved yet» 로 돌려보내면 같은 것을 다시 보낸다(세 번까지). 제품이 두 번 돌려보낸 뒤에는 함수가 메워서 건다(`WORLD_BOUNCES`). 센다 — 그런 판은 그때와 다른 게임이 된다 |
| 옛 커밋 | 실행기 입구 둘과 빈 프로젝트·맵 그림만 고정으로 끌어온다. `turn/turn.ts` 가 없는 커밋(2026-11-10 이전)은 `runAssistantV2` 를 그대로 부른다(이어 붙이기 없음) |

**재기(`specBank/measureGame.mts`).** 탐침을 새로 쓰지 않는다 — 있는 것을 부르고 수를 읽는다. 칸 이름·좋은 쪽은 `specBank/metrics.mts` 한 표다.

| 칸 | 어디서 |
|---|---|
| 기계 «완료» · 할 일 끝/전체·막힘 · 끝맺음 관문이 짚은 문제 · 없는 그림 줄(art-gap) | 재생의 `v2.todo.final` · `v2.gate.items` · `v2.summary` |
| 게임 검사 막힘 · 자동 플레이 엔딩 도달 · 청사진 걷기 막힘 · 출하 차단 | `runGameCheck` · `walkBlueprint` · `shipBlockers`(`finishReplay.mts` 와 같은 함수) |
| 출구가 길 위 · 길 폭 전체 · 도착 칸(길 위·안쪽·방향) | `exitProbe.mts --json` |
| 선언된 건물 입구 가운데 들어가지는 것 · 반응 없는 입구 · 잠김 한 줄(입구/입구 아닌 칸) | `place/entrances.ts` `buildingEntrances`(끝맺음 단계 표와 같은 셈) |
| 틀린 선행 조건의 잠김 글 · 목표 글 ≠ 대상 · 곁 퀘스트 목표 · 이긴 뒤 남는 적 · 필드≠전투 그림 · 주제 밖 배경 · 재료 상자 · 길 몫 · 들를 곳 하나당 걷는 칸 | `storyCoherenceProbe.mts facts`·`pacing` |
| 화살표 첫 걸음·벽·가로지름·걸어서 못 닿음 | `objectiveArrowProbe.mts after` — 못 닿음은 화살표를 칸마다 다시 읽는 이(`arrowFollowWalk.mts`, 2026-11-15). 못 닿은 출발의 줄은 `bank.json` 의 `arrowWalk` |
| HUD 의 안 쓰는 게이지 · 필드에 뜨는 것 | `project/fieldHud.ts` |
| 바깥 맵의 건물 · 들어가지는 건물 · 역할 있는 건물(들어감·문 앞 사람) · 채움 건물 · 바깥 맵의 사람 · 길 몫(길 칸/걷는 칸) · 바깥 맵 넓이 | 빌더 쪽 `purposeProbe.mts --json`(PR #4617 이 들인다 — 그 파일이 없는 작업 폴더에서는 이 일곱 칸을 건너뛴다). 맵마다의 줄은 `metrics.json` 의 `lines.purpose` |

모든 맵의 1배 그림은 `<결과>/<게임>/maps/` 에 남는다(그 커밋의 칩셋 그림으로 찍는다) — 적대적 검수자에게 그 폴더를 준다. **표의 수는 그림을 보지 않은 것이다(화면 미검증).**

**대조(`--diff A B [--json 파일]`).** 칸마다 은행 합계의 전/후와 좋아짐/나빠짐, 그 칸이 나빠진 게임을 `게임(전→후)` 로 적는다. 비율 칸은 **수와 비율을 같이** 적고(`108/263(41.1%)`) 비율로 견주되, **분모만 줄거나 늘어서 비율이 움직인 줄은 나빠짐·좋아짐이 아니다** — 나빠짐 = 비율이 나빠졌고 나쁜 쪽의 수(작을수록 좋은 칸은 분자, 클수록 좋은 칸은 분모−분자)가 늘었다 · 좋아짐 = 비율이 좋아졌고 나쁜 쪽의 수가 줄었거나 좋은 쪽의 수가 늘었다 · 0.1%p 안의 움직임은 같은 것. 그런 줄은 `(분모만 바뀜)` 으로 찍는다(#4617 대조에서 건물이 346 → 232 로 줄자 «눌러도 반응 없는 입구 110/379 → 108/263» 이 수는 줄었는데 나빠짐으로 찍혔었다). 한쪽에 분모가 없으면 수로만 견준다. `출하 차단` 줄은 `metrics.json` 의 `lines.shipBlockers` 에 검사 글과 근거(맵·이벤트·칸)까지 남는다. 판정 규칙의 CI: aiV2SpecBankDiff 계약.


**알려진 한계.**

- **명세는 그때 빌더가 낸 결과에 대한 모델의 반응이다.** 빌더가 바뀌면 뒤쪽 고치기 호출(그때 생긴 이벤트 id 를 짚는 `patch_event_page`, 그때의 관문 항목을 닫는 `todo`)은 과녁을 잃는다. 표의 «그때와 같은 결과의 호출»·«못 찾은 id»가 그 수다. 은행이 재는 것은 «같은 명세에서 빌더가 무엇을 짓는가» 이지 «모델이 새 빌더와 무엇을 만드는가» 가 아니다 — 뒤쪽은 Terra 판이 잰다.
- **기계 «완료» 판정은 그때 판정을 되살리지 못한다.** 재생에는 편집기의 적용 검증·정규화(`applyProposedProject`)와 모델 쪽 판정자가 없어 끝맺음 관문이 짚는 항목이 한두 개 다르고(fun-x1 첫 턴: 그때 9건, 재생 11건 — «같은 줄이 두 번» 둘이 더 나온다), 대본에는 그 항목을 고치는 호출이 없어 고리가 멈춘다. 전/후를 견주는 수로만 쓴다.
- **코드 지형 마을·동굴·던전의 배치는 저장본과 같지 않다.** 땅 미리보기에 쓴 첫 소금과 동굴·던전의 세션 덧값(`session.nonce`)은 저장본에 남지 않는다. 구성기 세계(사막·설원…)와 칸 배치로 깐 실내는 타일까지 같다. 전/후 두 재생끼리는 같은 값으로 짓는다.
- **명세는 낡는다.** 청사진 규칙·도구가 바뀌면 옛 명세의 뒤쪽 호출이 줄줄이 빗나간다. 표의 «그때와 같은 결과의 쓰기 호출»이 판마다의 나이다 — 낮은 판의 수는 «그 명세로 지금 빌더가 지은 다른 게임»의 수로 읽는다. 은행은 새 판을 뽑아 넣어 젊게 유지한다(측정 묶음을 돌릴 때마다 `extract`).
- **공용 DB 는 은행에 없다.** 재생은 이 기계의 `shared-content.sqlite` 를 읽는다(하네스가 판마다 복사해 쓰는 그 파일). 다른 기계·다른 판본의 DB 에서는 사람 그림 고르기가 달라질 수 있다. replay.json 의 `sharedContent` 가 올린 수를 적는다.
- 소금 기록이 없는 옛 판(2026-11-10 의 여덟 판 — 장소 설계 기억 B4b 이전)은 장소 이름에서 정한 소금으로 짓는다.
- 재생한 호출 가운데 모델·그림·네트워크가 있어야 하는 것(`generate_art`·`draw_object`·`store_*`·`recommend_bgm`)은 부르되 결과를 믿지 않는다. 시간 예산으로 멈추는 단계(필수 전투 레벨 맞춤)는 기계가 바쁘면 결과가 달라질 수 있다.
- 은행의 게임 열 판은 요청 두 가지(「재밌는 게임」·「판타지 RPG」)뿐이다 — 장르 폭은 측정 묶음 `r1-*` 을 뽑아 넣어야 넓어진다.


**보고 쪽.** `bun scripts/qa/assistant-v2/specBank/page.mts --out <html> --before <결과A> --after <결과B> [--trust <지은 커밋 재생 결과>…] [--pairs "판:맵 이름,…"]` 가 은행에 든 것 · 신뢰 수치 · 전/후 표 · 나빠진 판 · 1배 맵 짝을 한 장(자체 완결 HTML)으로 만든다.

## 시험

- **빌더·끝맺음을 고치기 전/후: 명세 은행** `bun scripts/qa/assistant-v2/specBank.mts ab --out <폴더>` — 저장된 Terra 판 49개의 명세를 두 빌더로 다시 지어 견준다(위 「명세 은행」).
- 모델 없이 빌더: `bun scripts/qa/assistant-v2/builders.mts <out> [caseId]` (사례 `builderCases.ts`).
- 모델 없이 동사: `bun scripts/qa/assistant-v2/verbs.mts <out> [--critic]`.
- 사람·사건·물건: `bun scripts/qa/assistant-v2/content.mts`.
- 할 일 기계 검사 재생: `bun scripts/qa/assistant-v2/todoChecksReplay.mts [--replayed <dir>] [--only <라벨>]`.
- v1/v2 비교: `space-craft` 하네스의 `compare` 분류(cmp-monster-town·cmp-romance-scene 포함 — 연애 사례는 `startBrief` 로 확정 기획·계약 씨앗까지 심는다)(`harness-data/space-craft/seed.json`, `startBuild` 로 「이미 있는 맵」 시작 상태),
  ai-config `local-claude-sonnet-high.json`(v1) / `local-claude-sonnet-high-v2.json`(v2, `assistantVersion:"v2"` → 하네스가 스위치를 켠다).

## 토큰 비용 재기 (2026-11-01)

- 근거는 로컬 CLI 루프가 이미 남기는 호출별 기록이다: turns/*.json `done[].stats.exposure.requests[]`(호출마다 cacheRead·cacheWrite·input·부른 도구).
  `python3 scripts/qa/assistant-cost/breakdown.py '<…>/session/turns/*.json'` 가 Opus 5.5 정가(입력 $4·출력 $20·캐시 읽기 $0.20·캐시 쓰기 5분 $5, 100만 토큰당)로
  «고정 앞부분 다시 읽기·쌓인 기록 다시 읽기·앞부분 처음 쓰기·도구 목록이 바뀌어 통째 다시 쓰기·새 기록 쓰기·출력»으로 나눈다.
- **2026-11-01 전 기록의 `stats.costUsd` 는 믿지 않는다.** Claude Code 의 `result.total_cost_usd` 는 프로세스 누적값인데 차례마다 그대로 더해 2~9배 부풀었다
  (스크립트 A/B PoC 「판당 $21~47」→ 정가 계산 $5~14). 이제 `claudeTurnCost` 가 이 차례 몫만 낸다(`scripts/lib/localCliAgent/claude.ts`).
- **로컬 CLI 도구 목록 고정(2026-11-01, `src/ai/piAgent/cliToolFreeze.ts`)**: Claude Code 는 도구 목록을 요청 맨 앞에 싣는다. 대화 중에 도구가 «더해지면»
  (load_tools·할 일 고리의 선언·이름 구제) 더 이상 MCP list_changed 를 보내지 않는다 — 보내면 다음 호출이 지시문·도구·기록 전부를 다시 썼다.
  대신 CLI 목록에 `call_tool{name, args}` 하나가 있고, load_tools 결과가 실은 도구의 매개변수(가벼운 스키마)를 기록으로 준다(env.lazyToolsVia).
  목록에 있던 도구가 «빠질» 때(윤문 차례처럼 통째로 바꿀 때)만 알린다. CLI 시스템 지시에 영어 한 줄(`CLI_LAZY_TOOLS_LINE`). 끄기 `OPRN_CLI_TOOL_FREEZE=0`.
  Pi 코어 엔진(API 경로)은 그대로다(in-place 선언).
  실측(cost1, 체크포인트 로직 요청 탈출·던전·마을 ×2): 비용이 모두 잡힌 5판 합계 $17.11 → $11.67(−32%), 모델 호출 233 → 207,
  대본 플레이 68/70 → 69/70, Opus 짝 판정 12승 0패(정확성 중앙값 9 대 6.5). «도구 목록이 바뀌어 통째 다시 쓰기» 몫이 사라졌다.
- **측정 틀(`scripts/qa/assistant-cost/`)**: 스크립트 A/B 2 의 무대 체크포인트(로직 요청만, Opus 5.5 medium, 15분 상한)를 그대로 쓴다.
  `vm-queue.sh <out-root> <팔>=<VM 사본>[=ENV,…]` — 같은 빌드로 기능 스위치만 다른 팔을 나란히 돌린다(기본 동시 3판, 스위트 관문 통과).
  `collect.sh <batch> <기준 팔> <팔>…` — 당겨 와서 출하 플레이어로 대본 플레이(walk.mjs), 기준 팔과 Opus 짝 판정(ab2/judge.py, 앞뒤 두 번), `measure.py` 표.
  15분 상한에 걸린 판은 done 통계가 없어 비용이 0 으로 보인다 — `measure.py` 는 그 판을 no-stats 로 빼고, 모든 팔에 비용이 있는 판끼리의 합(paired$)을 따로 낸다.
  `vm-queue.sh` 는 `~/.oprn-suite/vm-env.sh` 를 스스로 읽는다 — 비대화 ssh 로 띄우면 python3·Playwright 브라우저가 없어 판이 즉시 죽고도 finished= 를 남겼다.
- **로직만 넣는 요청의 가벼운 지시문(2026-11-01, `src/ai/v2/prompt/systemPrompt.ts` editOnlyRequest·leanPromptFor, 끄기 `OPRN_V2_LEAN_PROMPT=0`)**: 지은 맵에 로직만 넣는 요청(게임 하나·빈 프로젝트·장소 짓기 낱말 PLACE_BUILD_WORDS 가 아님)에서 장소 카드·실내 칩셋 목록·짓기 동사(make_place·edit_place 등 8개)를
  빼고 load_tools·read_specs 로 돌리면 고정 앞부분이 약 7.8만 → 4.4~4.9만 토큰, 호출당 비용이 약 23% 줄었다. 그러나 모델이 호출을 더 많이 했다(중앙값 47 → 57회).
  cost1 탈출·던전·마을 ×4(비용이 잡힌 10판 합): 도구 목록 고정만 $23.48 vs 줄인 지시문 $24.05(+2%), 대본 플레이 134/140 → 139/140, 짝 판정 12승 2패 10무.
  비용은 그대로지만 품질이 나아서 넣었다(감독 결정). 게임 하나·장소 짓기 요청은 예전 그대로 다 싣는다. 다음 비용 고리는 앞부분보다 «호출 수»다.
- 측정 결과(스크립트 A/B 기록): 호출마다 지시문+도구 설명 7.5만~9만 토큰을 다시 보내는 것이 처리 토큰의 약 70%이고, load_tools·도구 선언으로
  MCP 도구 목록이 바뀌면 다음 호출에서 캐시를 통째로 다시 쓴다(로직 요청 비용의 약 29%). 도구 결과 본문은 약 9%뿐이다. 페이지 `~/claude-viz/assistant-cost.html`.

## 리드·워커 나누기 (2026-11-01, 기본 꺼짐 — `OPRN_V2_SPLIT`)

- **무엇:** 비싼 모델(리드)은 요청을 할 일과 구체 사양(TODO·SPECS·TRAPS, 영어)으로 바꾸고, 단계 끝에서 검토만 한다. 값싼 모델(워커 = 이 실행의 주 모델)이
  그 사양으로 도구를 부르고, 도구 오류는 스스로 고친다. 할 일 고리·TodoChecks·완료 관문은 그대로다 — 워커는 기계 확인 없이 할 일을 닫지 못한다.
  리드는 도구 호출을 하나도 보지 않는다: 프로젝트 요약(`projectDigest`), 도구 이름 목록, 할 일 표(기계 확인 결과), 변경 요약(safeDiff), 짧은 도구 기록, 워커 보고만 받는다.
- **켜기:** `OPRN_V2_SPLIT="lead:<엔진>[,worker:<기록용>]"`. `<엔진>` = 로컬 CLI `claude:claude-opus-5-5:medium` 또는 계정 모델 `openai-compat:proxy8318/gemini-4-argon@medium`.
  계정 모델 리드의 키·주소는 호스트가 푼다(`scripts/lib/ohMyPiPiAi.mjs` `splitLeadProvider`). 키가 없으면 `v2.split.no_key` 를 내고 혼자 돈다.
- **편집기에서 켜기(2026-11-03):** 환경 변수가 없으면 요청의 `lead`(`PiAgentRequest.lead`)를 쓴다 — `resolveSplitConfig(env, request.lead)`, 로컬 CLI 리드만.
  클라이언트(`src/ai/piAgent/client.ts`)는 v2 실행이고 엔진 선택이 `teamLead: true`(deepModel ≠ routineModel)일 때만 싣는다(`assistantEngineLead`).
  2026-11-16 부터 기본으로는 켜지지 않는다 — 조수 출하 기본이 Claude 한 모델이라(2026-11-23 Sonnet 5.5 · high, 그 전 Opus 5.5 · medium)(오너 결정, editor-ai-panel 「조수 출하 기본」) 첫 실행 관문이 Claude 구독에 팀장을 두지 않는다.
  설정에서 모델을 나눈 사람만 `request.lead` 가 실린다. 그 전(2026-11-03~)에는 관문이 Claude 구독에 Haiku 5.5 워커 + Opus 5.5 팀장으로 켰다(`src/ai/planDefaults.ts`). `OPRN_V2_SPLIT=off` 는 둘 다 끈다.
- **리드 실패(2026-11-03):** `guardLeadChat` 이 감싼다 — 호출이 던지거나 답이 Claude Code 의 `API Error: 400 …`·«model not available on your plan» 같은 한 줄 오류면 실패로 보고, 그 실행 동안 리드를 끈다. 호출부는 계획 실패를 «워커 혼자», 검토 실패를 «승인»으로 받는다(최저 요금제에서 Opus 가 막혀도 워커가 이어 간다).
- **코드:** 순수 함수 `src/ai/v2/turn/split.ts`(설정 읽기·요약·리드 지시·검토 답 읽기), 리드 호출은 `scripts/lib/piAgentRuntime.ts`(`env.leadChat`, 비용은 `done.stats.lead` 따로,
  `OPRN_CALL_LOG` 에 role:"lead"), 흐름은 `scripts/lib/assistantV2Runtime.ts`: 쓰기 요청이면 첫 지시 뒤에 리드 계획을 붙이고(`firstPromptSuffix`, 실패하면 혼자),
  afterMain ⑤a 에서 리드가 검토 — 고칠 것(최대 5개)은 critic 할 일로 더해 재주입한다. 검토는 최대 2바퀴, 답을 못 읽으면 승인으로 본다(막지 않는다). 나누기가 켜지면 조언자(⑤)는 건너뛴다.
- **측정 틀:** `scripts/qa/split-ab/` — 과제 11개(`prompts.json`: 퍼즐 lock·shop·plates, RPG quest·inn·floor·party, 연애 days·date·endings·confess)를 얼린 무대 체크포인트에서
  15분 상한으로 돌린다(`vm-queue.sh` 는 큐가 여럿이어도 슬롯 잠금으로 동시 3판). `collect.sh` = 당기기 → 출하 플레이어 대본 플레이(퍼즐) → Opus 판정(`judge.py`: 체크리스트·정확도·대사·연출·구조 결함·거짓 완료)
  → 이벤트 목록 그림 가독성(`readability.py`) → `measure.py` → `page.py`(점수표 `~/claude-viz/lead-worker-split.html`). 비용 = 공개 정가 × 실제 토큰(Claude CLI 는 차례별 usage, 누적값 modelUsage 금지),
  사용량을 안 주는 중계기(Flash·Argon)는 글자 수 추정(«추정»).
  - 함정: 큐 스크립트는 `. ~/.oprn-suite/vm-env.sh` 뒤에 띄운다(없으면 python3 가 없어 모든 판이 no-checkpoint). 큐를 죽일 때 xargs 자식(`bash -c one …`)과 판 서버(oprn-serve)가 남는다 — 같은 판을 두 큐가 돌리지 않게.
    가독성 캡처용 run.json 에서 resourceProfiles·charsetLabels 는 빼지 말고 빈 배열로(편집기가 «not iterable» 로 죽는다).
- **결과(split1, 52판, Opus 판정 + 출하 플레이어):** 같은 6과제에서 Opus 혼자 완성도 95%·정확도 8.0·요청당 $2.05, **Opus 리드 + Haiku 워커 90%·7.9·$0.28**(리드 $0.20),
  Haiku 혼자 88%·7.4·$0.11. 나누기는 가장 어려운 발판 퍼즐에서 Haiku 6/10 → 10/10, 거짓 완료 3 → 1 이었지만 던전 층은 5/7 로 졌다.
  Argon 리드 + Haiku 는 리드 $0.03 로 싸고 괜찮다(완성도 91%). DeepSeek 워커는 품질은 좋지만 15분 상한에 자주 걸린다. Flash 는 혼자·워커 모두 도구를 몇 번 부르고 멈춰 탈락.
  **기본값 꺼짐 유지** — Opus 대비 비용은 1/7 이지만 Haiku 혼자 대비 이득이 칸마다 n=1~2 로 일관되지 않다.


## 첫 판 초안 데이터 — 세계관·주인공·동료·직업·기술·물건·적 (2026-11-24 ideal-flow-draft)

**왜.** 오너 이상 흐름 1·2: 첫 프롬프트(「이세계에 떨어진 마왕 살아남기」) 하나로 AI 가 세계·주인공·데이터와 맵 3~5장을 초안으로 잡아야 한다. 실측(첫 판 저장본 4판): 맵 3장은 나오지만 세계관 0·새 동료 0·새 직업 0, 첫 판 도구 39번 중 자료집 쓰기는 보스 1번. 도구를 실어도 모델은 자료집 도구를 거의 부르지 않는다.

**어떻게.** 모델은 청사진에 이름과 한 줄만 적고, 레코드는 결정적 함수가 짓는다.
- 청사진 칸(`src/project/gameBlueprint.ts`): `cast{hero, companions[≤3], boss}`(name·role·looks·bio·skill) · `world{name, premise, rules[≤4], tones}` · `items[≤8]`. 다시 쓰기가 칸을 빼면 앞 청사진 것을 물려받는다(`tools/verbs/blueprint.ts`).
- 빌더 `story/draftCast.ts` `applyDraftCast(project, request)`: 세계 허리가 비었으면 world(없으면 오프닝·목표·요청 글)로 채우고, 주인공 이름·이 게임 직업(주인공 직업이 프리셋일 때), 청사진에 명시된 동료(배우·직업·대표 기술, 싸우는 게임만 시작 파티), 인물 소개 `project.characters[<배우 id>]`·보스는 `characters.boss`, 프리셋이 아닌 아이템이 셋이 될 때까지 청사진 물건, 싸우는 게임에 이 게임 적이 0이면 보스 적. id 는 `*_cast_*` 고정이라 두 번 돌아도 같다. **2026-12-02부터 고정 대체 동료(`리안·세라·카이·유나`) 자동 주입은 제거되어, 청사진 cast·기존 파티에 없는 동료는 임의로 끼워 넣지 않는다.**
- 끝맺음 단계 `finish/stages/draft-cast.ts`(assembly 128 — 출하 기본값 130 앞, 주인공 이름을 먼저 정한다). 팀 실행 첫 MVP 는 맵 담당만 돌아 이 단계가 안 타므로 `scripts/lib/piTeamRuntime.ts` 의 finish 가 병합본에 같은 함수를 부른다(`firstMvpRoute(base, task).team`).
- 팀장 지시문 `FIRST_MVP_DATA_RULE`(`piAgent/team.ts`): 맵 배정 뒤 assign_task_agent mode=project 로 자료 한 번.
- 게임 하나 요청은 `set_world_canon` · `upsert_character_profile` 을 처음부터 싣는다(`tools/toolExposure.ts` `WHOLE_GAME_ALWAYS`).
- 재는 법: `npx vite-node --script scripts/qa/draft-cast-replay.mts -- <out.json> <이름=after.json.gz|blank:<청사진 json>|count:<after.json.gz>>`(모델 없음, 장르 하나씩 — 저장본 여럿을 한 프로세스에 실으면 힙이 넘친다). 실제 조수 판은 작은 일 다섯째 묶음 `start-maou` 를 더했다.

## 맵 깔기·편집 뒤 사진 촬영 적대적 VQA (2026-12-02)

- **배경:** 기존 `afterMain` 은 전체 게임(`buildsWholeGame`)에서만 ⑥ 화면 검수(`vqaStep`)를 돌렸고, `createTurnContext` 가 `declare_turn` 이전에 `vqaDone: !vqaEnabled(request)` 를 고정해 `declare_turn(wholeGame)` 턴에서도 VQA 가 조기 닫히는 버그가 있었다. 또한 단일 장소(`scope: "place"`)·맵 편집(`scope: "edit"`)·선택 영역 지시(`fastRegion`)는 `build_region_place`·`stamp_object`·`tile_paint` 등으로 맵을 깐 뒤 실제 렌더 사진을 찍어 적대적 VQA 를 하지 않고 종료했다.
- **변경:**
  - `src/ai/v2/judge/vqa.ts`: `changedVisualMapIds(before, after)` 로 타일·지형·조명·NPC/이벤트 자리·외형 등 실제 화면 변경 맵만 구조 비교로 판별(BGM·대사·DB 수정은 제외). `vqaShotPlan(..., { scope: "mapsOnly", focusRegion })` 는 바뀐 맵(+선택 영역 여유 3칸 클로즈업)과 **큰 맵(`>26`칸)의 4칸 오버랩 N등분**(`vqaOverlapGrid`, 512px 상한 내 ≥18px/칸 확보)을 촬영한다(≤26칸 소형·실내 맵은 1장 유지). `reviewVqaRound(..., { scope: "mapsOnly" })` 는 타이틀·오프닝 누락 오탐을 막고 깨진 지붕·반쪽 나무·지붕/벽 속 NPC·뜬 조각·끊긴 다리·문 길막을 무조건 `blocker` 로 분류하는 엄격 루브릭을 쓴다.
  - **20판 블라인드 실측(`gpt-6.2-sol`, 24×11 실내 · 52×40 표준 마을 · 72×54 초대형 마을 + 정상 대조군):** 512px 전체 1장은 대형 맵 재현율 33%(2/6)였으나 26칸 기준 4칸 오버랩 분할(`≥17px/칸`)에서 100%(6/6 + 빌더 실제 버그 추가 적발), 정상 맵 `blocker` 오탐 0건. `medium` 강도가 `high` 와 정확도 동점이면서 소요 시간 ~40% 단축 → `mapsOnly` 검수자(Argon 제외)에 `medium` 강도 적용.
  - `src/editor/handInterior/furnish.ts` · `layout.ts` · `rooms.ts`: 2실 이상 실내 조합 시 바깥 출구가 없는 보조 방(`kitchen` 등)의 `door mat` 를 제거하고, `beodeul_city` 에서는 상자 장애물처럼 보이는 `door mat`(49619) 생략 + 세로 칸막이(좌우 통로)에 정면 닫힌 문처럼 보이는 `sidedoor oak` 대신 `door:"none"` + `passages` 트인 벽돌 통로를 쓴다.
  - `src/ai/v2/turn/context.ts` · `support.ts`: `vqaDone` 초기값을 `!vqaGloballyEnabled(request)`(`OPRN_V2_VQA !== "0" && !readOnly`)로 고쳐 `declare_turn(wholeGame)` 뒤에도 전체 VQA 가 정상 실행되게 했다.
  - `src/ai/v2/turn/vqaRound.ts` · `afterMain.ts` · `finishTurn.ts`: `mapVqaStep` 을 추가해 `fastRegion` · `direct` · 비-전체게임 할 일 턴에서 맵 화면이 바뀌었을 때 1배 PNG 를 촬영해 적대적 VQA 를 실행하고, 고칠 수 있는 `blocker` 가 있으면 1회 직행 시각 보정 후 재촬영으로 검증한다. 남은 결함은 `v2.fast.warnings`·`v2.vqa`·최종 보고에 정직하게 싣는다.
  - **자동 견본 복사·구시대 프리셋 크러치 배제 (Phase 1 + Phase 2, 2026-12-02):**
    - `interior.ts` · `place.ts` · `sessionHooks.ts`: `interiorBuilder` 에서 `buildTierAroundLayout`·`buildTier`·`buildVenue`·`pickTemplate`·`vignettes`·`fillBare`·`dressEmptyRooms`·`personal` 을 제거하고 `!hasLayout(spec)` 을 즉시 거절한다. `make_place` 3회 바운스 탈출구(`LAYOUT_BOUNCES`)·`hints.door` 우회·`designMissingRooms`·턴 끝 블루프린트 자동 실내 짓기·bbox 3회 거절 시 자동 빌더 폴백을 모두 차단했다.
    - `interiorLayoutBuild.ts` · `handInteriorTools.ts`: `spec.layout` 직접 배치에 `noAutoDoormat: true` 를 넘겨 `withDoormat` 자동 발깔개 삽입을 차단했다.
    - `objects.ts` · `prompt/core.ts` · `prompt/mapEditCards.ts`: `dress_room` 자동 방 채우기를 비활성화하고 프롬프트에서 `dress_room`·견본 유도를 제거했다.
    - `wizarding.ts` · `steampunk.ts` · `cyberpunk.ts` · `modernCity.ts`: `type: "interior"` 를 프리셋 복사 대신 `interiorBuilder`(`spec.layout`) 로 라우팅하고 카드를 직접 설계 기준으로 갱신했다.
    - `request/toolGroups.ts`: `author_map_puzzle` · `list_puzzle_presets` · `make_gallery_room` · `make_horror_loop` 을 v2 도구 풀에서 제거했다.
    - `finish/lanes/stages/index.ts` · `story/draftCast.ts` · `genreDefaults.ts` · `romancePreset.ts`: 고정 용의자 3명 자동 주입(`mysteryCase`), 고정 대체 동료(`리안·세라·카이·유나`), 연애 고정 주인공 이름(`한결`)·타이틀 부제 자동 주입(`skipCannedCopy: true`)을 배제했다.
  - 계약 테스트: `test/v2MapVqa.test.ts` · `test/aiPfx1.test.ts` · `test/aiV2PlaceStyles.test.ts` · `test/beodeulInteriorTiers.test.ts` · `test/beodeulTierAroundLayout.test.ts`.
