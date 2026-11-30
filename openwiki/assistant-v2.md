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
| ③ | 이름이 말하는 종류 — 마을은 **끝 낱말** 이 마을 낱말일 때만(「갈매기 포구」 = 마을, 「포구 회관」 = 모름), 「○○ 안」 · 「○○ 내부」 = 실내 | `placeTypeFromName` |
| ④ | 건물 안이 기본인 장르(방탈출·추리·공포·연애·일상)면 실내 | `placeSpecFor` |

넷 다 없으면 **짓지 않는다**. 틀렸을 때 가장 비싼 쪽(마을 한 장)으로 조용히 떨어지지 않고, 모델에게 한 줄을 돌려준다(자동 짓기 글의 맨 앞, 영어):
`NOT built, place type unknown: "물때 어물전", "포구 회관". Build each with make_place and a type (interior, village, dungeon, cave).`
맵이 없다는 출하 막힘(`blueprint-place-missing`)은 그대로 남는다.

- 거절된 칸 배치는 쓰지 않는다 — 방은 종전대로 설계를 따로 받는다(`designMissingRooms`). 걸리는 기물을 빼고 그 배치를 깔아 보니 방이 휑했다(r5a 재생 선술집: 기물 26개짜리 배치에 문제 15건).
- 모델이 보낸 명세가 지어지지 않으면 같은 종류의 기본 명세로 짓는다 — 종류는 그대로다.
- `from` 이 적힌 실내는 그 장소(마을)의 집 문에 달린다.
- 이미 선 맵을 잇기만 할 때는 맵이 사실이다(`isIndoorMap`) — 실내 맵은 실내로, 바깥 맵은 바깥으로 잇는다.
- 낱말 목록은 늘리지 않았다. `guessPlaceType` · `guessPlaceSpec` 는 없어졌다.

모델 없는 탐침(세계 없는 JRPG 청사진, 단계 장소 여섯): 종전은 여섯 장소가 모두 마을 한 장씩(38×48 ~ 92×44), 지금은 마을 하나와 실내 「방앗간 안」 뿐이고 넷은 위 한 줄로 돌아간다.
청사진에 종류를 적고 한 곳을 `make_place` 로 청한 판은 실내 셋(9×9 ~ 9×10)과 마을 하나, 모르는 둘만 남는다. 시험 `test/aiV2PlaceTypeKnown.test.ts`.

## 벽을 기본값으로 — 확인 빌드 r6 의 플레이 결함 (2026-11-16)

오너 2026-11-16: 조수 기본 모델이 Opus 5.5 medium 이 되고 «에셋을 자유롭게 쓰는» 쪽으로 간다. 원칙은 셋이다 — 모델이 고른 것이 실제로 있으면 쓴다 ·
없으면 가장 가까운 것으로 넣고 무엇으로 넣었는지 알린다 · 거절은 게임이 깨질 때(엔딩에 못 닿는다 · 문이 안 닿는다 · 시작할 수 없다)만 한다.
증거는 `~/z-project/assistant-fable-runs/r6/DEFECTS.md`(포구 마을 «갈매나루» · 역 앞 상점가, 실모델 두 편과 그 브라우저 플레이). 시험 `test/aiV2PlayFixes4.test.ts`.

| 결함 | 원인 | 지금 |
|---|---|---|
| «길목을 막고 선 해골 병사» 가 폭 8칸 홀에 서서 옆으로 지나갔다 | `add_boss_encounter` 가 선 칸이 길을 끊는지 보지 않았다 | `boss.blocks:true` 면 가장 가까운 길목(3칸 이하, 막으면 보스 · 다른 맵으로 가는 길 · 엔딩이 끊기는 자리)으로 옮겨 세우고 몸(`footprint`)으로 폭을 덮는다 — `place/barSpot.ts`. 결과 글에 어디로 옮겼는지 적는다. `blocks` 를 안 준 적이 길목 곁에 비켜 서 있으면 옮기지 않고 그것만 알린다. 이기면 비켜서는 적은 걸어 닿는 칸을 셀 때 막지 않는 것으로 본다(`judge/eventReach.eventBlocks`) — 그 너머는 이긴 뒤에 가는 곳이다 |
| 이야기 사슬이 어물전 주인에서 끝났다 — 신부도 병사도 건너뛰고 2분 만에 엔딩(P2). 고르기 단계가 고르기 없이 지어졌다(P4) | 싸움 명령이 든 단계가 하나라도 있으면 `build_blueprint_path` 가 호출을 통째로 거절했다. 끝맺음의 단계 잠그기는 싸움 이벤트를 건드리지 않았다 | 경로 빌더는 그 단계를 그대로 두고 나머지를 짓는다. `story/fightStepChain.ts` 가 싸우는 단계를 앞 단계 뒤에만 열리게 하고(앞에는 «아직» 페이지), 마지막 싸움을 이기면 엔딩을 부르게 한다 — 경로 빌더와 끝맺음 `gate-open-steps` 가 같이 부른다 |
| 모델이 HP 700 으로 올리고 모의전한 보스 기록은 쓰이지 않고 싸움은 길 사본(HP 406)으로 했다(P5) | 길 사본(`troop_path_*`)은 한 번 만들면 원본을 다시 읽지 않는다. 도구는 «수정» 이라고만 답했다. 사본에 `role:"boss"` 로 기술만 고치면 «보스 위협 하한» 이 HP 를 올렸다 | `story/foughtCopy.ts`: 원본 적 · 무리를 고치면 사본을 걷고 싸움을 원본으로 되돌린다(끝맺음이 고친 원본에서 다시 맞춘다). 원본을 모의전하면 어느 무리가 실제로 싸우는지 알린다. 길 사본에는 보스 하한을 걸지 않는다(`editor/tools/dbTools`) |
| 보스가 푸른 용으로 서고 싸우는데 `missingArt` 가 비었다 · 병사가 필드에서는 붉은 머리 기사, 전투에서는 유령(P6) | 던전의 보스전을 물려받을 때 바란 모습을 견주지 않았다 · 맵에 선 사람 칩과 전투 그림을 따로 골랐다 | 이름 · 생김새가 짚은 적 그림이 어느 묶음에든 있으면(현행 세트가 아닌 옛 묶음이어도) 그 적으로 싸우고 선다 — `story/currentFoes.namedFoeArt`(적 이름과 그림 설계 글 `retroMonsterPlan` 의 낱말이 둘 이상 겹치는 적 하나) · `namedFoe`. 물려받은 보스도 같다(`troopId` 를 주면 그대로). 그런 그림이 없을 때만 가장 가까운 현행 종 + «없는 그림» 줄. 새로 세운 보스는 전투 그림 그대로 맵에 선다(`stepFoes.foeGraphic`) — 그 사람 칩의 얼굴은 붙이지 않는다 |
| 순경이 «여학생 · 양갈래», 젊은 어부가 «젊은 여성», 중년 여인 상인이 남자 «여관 주인» | 현대 맵에서 RTP 가 아닌 계열을 모두 «맞는 화풍» 으로 쳤다 · 성별 · 나이가 안 적힌 칩을 «맞는 칩» 으로 쳤다 · 역할 낱말의 칩을 못 쓸 때 이름으로 돌려 고른 아무 사람이 섰다 · 저절로 정해진 사람 칩 계열이 다른 계열의 꼭 맞는 칩을 가렸다 | `place/people.pickPersonGraphic`: 글의 낱말이 가리키는 칩의 성별 · 나이를 읽는다(그 칩을 못 써도). 글이 말한 칩이 다른 화풍에 있고 쓸 수 있으면 그 칩이 선다. 못 쓰는 칩(몬스터 수집 전용)이면 가까운 칩을 세우고 «없는 그림» 줄을 남긴다. 저절로 정해진 계열(`peopleChipLock` by auto)은 기본값이다 — 검색어는 그 계열에서 나오고, 이름으로 고른 다른 계열 칩은 그대로 쓰고 알린다. 사용자가 고른 계열(by user)만 거부한다 |
| «짧은 이야기 게임, 전투는 없어도 돼» 에 청사진 검사가 전투 단계를 요구했고 출하 관문이 맵 6장 · 퀘스트 3개를 요구했다 | 하한이 요청의 크기를 읽지 않았다 | 청사진에 모델이 적는 `scale:"small"` · `battles:false`(요청 낱말 목록이 아니다) — `judge/blueprintScale.ts` 가 그 청사진의 장소 수 · 단계 수로 하한을 잡는다. 그래도 모자란 것(세는 맵 · 퀘스트 · 진행 깊이)은 출하 차단이 아니라 **크기 알림**이다(`shipChecks.sizeNotices` · `judge/sizeNotice.ts`: 마지막 할 일을 닫을 때 또는 끝맺음 관문 묶음에 한 번). `write_blueprint` 는 얇은 초안 · 종류가 안 섞인 초안을 돌려보내지 않고 건 뒤 알린다 — 돌려보내는 것은 지을 수 없는 장소(세계에 없는 종류 · 장소 목록에 없는 단계 장소)뿐이다 **(2026-11-30) 크기 알림(`sizeNotice.ts`)도 지웠다 — 남은 하한은 청사진 자체 검사뿐이다.** |
| 새 프로젝트 첫 요청이 한 번에 큰 게임(관문 6맵·퀘스트 3, 몬스터는 19~90맵)을 지었다 — 오너 2026-11-23 «처음엔 맵 3~5개 MVP 만, 키우는 것은 요청 시» | 처음 쓰는 청사진의 크기 기본값이 «보통 크기» 였고 몬스터 생성기 기본이 체육관 1(19맵)·8(90맵)이었다 | 처음 쓰는 청사진이 크기를 안 적으면 `scale:"mvp"`(장소 3~5곳·단계 3~6, 관문은 그 청사진의 크기를 센다 — `judge/blueprintScale.ts` `MVP_PLACES`). 큰 게임은 모델이 `scale:"full"` 로 적는다. `build_monster_game` 은 scale·gymCount 를 안 주면 첫 판 5맵(`monsterExpedition/mvpTrim.ts`: 시작 마을·연구소·1번길·다음 마을·체육관, 첫 배지가 끝 지점). **첫 판은 엔딩·결말 이벤트를 만들지 않는다**(오너 2026-11-23 «3맵에 굳이 엔딩이 있어야하나?»): 마지막 단계(몬스터는 첫 배지)가 끝 지점 스위치 `mvp_reached` 를 켜고, 끝맺음이 경로가 지은 엔딩 호출을 그 스위치로 바꾸며 엔딩 정의를 걷는다(`story/shipDefaults.endMvpAtLastStep`). 엔딩을 묻는 출하 검사·게임 검사·요청 뼈대 항목은 첫 판에서 빠진다(`endsAtMvp`). 첫 판 턴의 최종 보고 끝에 «첫 판(MVP)까지 만들었습니다» 한 줄과 «다음에 해 볼 것» 2~3줄을 붙이고 조수 패널이 누르면 보내지는 칩으로 그린다(`src/ai/nextSteps.ts`). 잼은 작은 일 다섯째 묶음 |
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

## 요청 의도 — 요청을 한 번만 가른다 (2026-11-11, 리팩토링 B1)

구조 재점검(2026-11-11) 4절: 요청을 낱말 목록 201개로 가르고, 「게임 하나 만들기냐」를 13파일 34곳이 따로 물어 서로 어긋났다.
이제 요청 한 줄은 `src/ai/v2/request/intent.ts` 가 **한 번** 분류해 기록 하나로 남기고, 다른 곳은 그 기록만 읽는다.

| 무엇 | 어디 |
|---|---|
| 글만 본 분류 `readRequest(task)` → `RequestText` | 범위 `scope`(question · audio · wholeGame · continue · place · edit) · 까닭 `why`(영어 한 줄) · `write` · `continuation` · `placeBuild` · `oneRoom` · `audio` · `combat` · `horror` · `puzzle` · `ending` · `art` · `tools`(도구 묶음) |
| 프로젝트까지 본 분류 `classifyRequest(task, project)` → `RequestIntent` | 위 + `wholeGame`(이번 턴이 게임 하나를 짓는가) · `fresh` · `editOnly`. (요청 글, 프로젝트의 빈/청사진 상태)마다 한 번 계산해 기억한다 |
| 옛 이름으로 읽기 `request/readers.ts` | `wantsWholeGame` `buildsWholeGame` `oneProjectGame` `editOnlyRequest` `leanPromptFor` `isWriteRequest` `CONTINUE_WORDS.test` `audioOnly` `musicOnly` `wantsGameTools` `v2ExtraToolNames` `asksForEncounters` … — 낱말을 다시 맞추지 않고 기록을 읽는다 |
| 낱말·규칙 | `request/scope.ts` `audio.ts` `combat.ts` `place.ts` `genre.ts` `asks.ts` `toolGroups.ts` `text.ts`(이름 가리기·절 나누기·한 글자 낱말) |
| 실행 기록 | `exposeV2Tools` 가 턴마다 `v2.request.intent` 상태 한 줄(「요청 분류: scope … — why」)을 낸다 |

규칙(고칠 자리는 여기 한 곳):

1. **이름·제목·대사 속 낱말은 주제가 아니다.** 「게임 제목을 '별의 노래'로 바꿔 줘」의 「노래」, 「"보스를 조심해"라고 말하게」의 「보스」는 가리고(□) 본다(`text.maskNames`: 이름 낱말 뒤 따옴표 · 따옴표 뒤 「~(이)라고/로 바꿔」 · 따옴표 없는 「이름을 X로 바꿔」). 그 밖의 따옴표(「「여관」 하나 지어 줘」)는 그대로다.
2. **게임 하나 = 게임이 만들 대상일 때.** 「추리 게임 만들어 줘」「게임을 도트 그래픽으로 만들어 줘」「… 게임으로」「엔딩까지 이어지게 해 줘」「(회상 스토리)」 컨셉 카드. 「게임 속 상점 NPC」「게임에 쓸 서재」「게임 타이틀 화면 만들어 줘」「엔딩까지 가는 길에 표지판」「처음부터 끝까지 맞춤법 검토」는 아니다. 첫 화면에서 장르 포스터를 골라 보낸 «사용자 의도: … / 선택한 시작 장르: …» 꼴도 게임 하나다(만들라는 동사가 없어도 — `scope.START_GENRE_POSTER`, 2026-11-24 qa1124-ai-gen: 이 꼴 5요청이 0/5 였다). 「…게임으로 만들어」와 같이 지은 것이 있는 프로젝트에서는 고치기다(`intoGame`). 첫 게임 다양성은 `scripts/qa/assistant-v2/firstGameVariety.mts` 로 잰다(요청 10종 × 프로젝트 열쇠 100, 모델 없음).
3. **작은 요청은 게임 하나로 시작한 프로젝트에서도 작은 요청이다.** 청사진의 게임 하나 범위는 이어 하기만 물려받는다 — 「계속」「남은 거 마저 해 줘」「끝까지 만들어 줘」「다시 해 줘」처럼 이어 하라는 말뿐인 문장, 또는 「처음에 부탁한 대로」. 「이 대사 계속 나오게 해 줘」는 이어 하기가 아니다. 이어 하기 판정은 사용자 글만 본다(실행기가 붙이는 앞 요청 메모 안의 「계속」에 걸리지 않는다).
4. **소리만 = 소리 일만.** 소리 낱말이 없는 절이 다른 일을 시키면(「음악 넣고 크레딧에 내 이름도 넣어 줘」) 소리만이 아니다.
5. **한 글자 낱말은 낱말로만.** `text.kw`: 독·돈·적·칼·활·값·틈·잠·턴·썸·방·성·궁·집·층·섬·산·강. 「독서실」「썸네일」「방법」「성격」「건강을」「한 방에」는 걸리지 않는다. 붙여 쓰는 장소(다락방·마왕성·빵집·숲길)는 따로 든다.
6. **판정은 사용자 글만 읽는다 (2026-11-23, assistant-prompt-review F1~F3).** 첫 화면 지시문(`buildWelcomeGenrePresetPrompt`·`buildWelcomeFreeTextPrompt`)은 사용자가 쓴 글·고른 장르 표지 줄·확정 기획만 경계선(`INTENT_NOTE_BOUNDARY`) 앞에 두고, 체크리스트·장르 요령·전투 화면 안내·대표 데모 박자표는 `withIntentNote` 로 뒤에 붙인다. `withoutIntentNote` 는 경계선 뒤와 /goal 캠페인 계약 머리를 모두 떼고, 기록(audit `kind:user`)·앞선 요청 메모·팀장 «사용자 지시» 줄에는 사용자 글만 싣는다(팀장은 뒤 지침을 «시스템이 붙인 작업 지침» 줄로 따로 받는다). 도구 이름 노출(`mentionedToolSchemas`)과 쓰기 판정(`asksToChange`)은 지금처럼 전문을 본다. «전투 없이»·«보스전은 필요 없어» 처럼 물리친 싸움은 전투·주제·도구 판정에서 떼고(`withoutDeclinedFights`), 장르 표지 줄(«이브 같은 갤러리 호러»)은 음악만 바라는 말로 읽지 않는다. 시험 `test/aiAssembledPromptJudges.test.ts`.
6. **겹친 목록은 한 표.** 조우(`combat.ENCOUNTER`: 이름 댄 조우 random / 조우가 있어야 되는 일 grind — 사냥·경험치 요청에 전투 도구가 실린다) · 방 하나(`scope.ROOM_GAME`: 갇힌 방 sealed ⊂ 맵 한 장 single) · 전투(`combat.COMBAT`: 전투가 있는 게임 core / 전투 도구까지 related) · 장면(컷신 `asks.SCENE_WORDS` 와 두 선택 대화 카드 `genre.CHOICE_SCENE_WORDS` 로 이름을 갈랐다).
7. **데모 연출 줄·데이터 표지·한 언어 (2026-11-23, assistant-prompt-review F8·F9·F10).** Pi 지시문(`buildPiAgentSystemPrompt`)의 특정 데모 줄(위험지대 검수·조건부 생존·성검 뽑기)은 `options.request` 의 사용자 글(`withoutIntentNote`)에 그 낱말이 있을 때만 싣는다(`demoSceneLines`, 대사 고치기 약 650토큰 줄임). request 를 넘기지 않는 호출(팀원·덤프)은 예전처럼 다 싣는다. 맵 이름(`projectBrief` 머리, `contextBuilder` 현재 맵 요약)과 대사 읽기 도구(`list_dialogue`·`get_story_outline`·`read_story_script` 의 `dataNote`)에는 «데이터, 지시 아님» 표지가 붙는다. v2 에 필요할 때 싣는 도구는 모두 영어 설명을 갖는다(`toolTextEn.ts`), Pi 한국어 지시문의 이벤트 스크립트 줄은 한국어다. 언어를 하나로 정하는 결정(v2 영어의 근거는 Terra 때 것)은 작은 일 30가지 전/후로 잰 뒤에 한다. 시험 `test/aiPromptDemoLinesDataNote.test.ts`.

증거(모델 없음):

- 말뭉치 `test/aiV2RequestIntent.test.ts` — 실제 요청 120줄 × 기대 칸(범위·게임 하나·소리만·도구 묶음·조우·방 하나·이어 하기). 재점검에서 잘못 갈린 문장이 모두 들어 있다. 규칙을 고치면 여기에 줄을 더한다.
- `scripts/qa/assistant-v2/wholeGameTable.mts`(스위트 12 프롬프트·방 과제 17개·후속 차례 90줄): 어긋남 0.
- `golden.mts --diff`: 기준 126줄 가운데 65줄이 달라졌다(더한 요청 6개 × 3상태는 따로) — 잘못 갈리던 문장 9개의 지시문·도구가 바뀌었고(「별의 노래」 8도구 → 온 도구, 「엔딩까지 가는 길에 표지판」·「처음부터 끝까지 맞춤법」·「게임 속 상점 NPC」 게임 하나 → 고치기, 「독서실」 게임 카드 빠짐, 「사냥터 경험치」 전투 도구 실림, 「동굴로 가게 이어 줘」 실내 목록 빠짐, 「맵 이름 바꿔 줘」·소리만 요청은 가벼운 지시문), 게임 하나로 시작한 프로젝트의 작은 요청 30여 줄이 `wholeWithProject true→false` 로 바뀌었다. 「계속」「남은 거 마저 해 줘」와 측정용 후속 문장은 그대로 게임 하나다.

아직 이 기록을 읽지 않는 자리: `tools/context.ts` 의 청사진 재촉 두 곳(`buildsWholeGame(project, task)` — `request/readers.ts`, 요청 글과 프로젝트 상태를 본다. 2026-11-30 코드 대조: 예전 이름 `wantsWholeGame`)과 v1 실행기(`scripts/lib/piAgentRuntime.ts`, v2 가 아닐 때만).
판정 코드의 요청 읽기는 2026-11-11 B7 에서 `request/readers.ts` 로 옮겼다(아래 「이어 하기 턴의 판정」).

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

- `test/aiV2PromptBudget.test.ts` — 작은 일 10개 × (빈 프로젝트, 이벤트 하나)의 지시문 상한(상점 주인 ≤ 15,000자 · 옮기기 ≤ 12,000자 …), 처음 싣는 도구 ≤ 20개·≤ 40,000자, 무거운 도구가 처음 목록에 없음, 게임 하나 지시문이 main 보다 늘지 않음(#4556 뒤 main 35,491 · 67,349자, 이 조각 35,369 · 67,227자), 지시가 서로 어긋나지 않음.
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

`golden.mts --diff`: 153줄 가운데 92줄(작은 일 줄 전부)의 처음 싣는 목록이 바뀌었고 지시문은 한 줄도 안 바뀌었다. 처음 싣는 도구는 `load_tools` 포함 최대 20 → 18개. `test/aiV2PromptBudget.test.ts` 가 19개(＋`todo` = 20) 상한과 위 규칙을 못박는다.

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

- 같은 저장본으로 다시 만든 목록(모델 없음, `genre-tools/cliListFinal.mts` — 두 체크아웃의 실제 노출 코드): 짓는 턴 56개·12.4만 자 → **41개·6.2만 자**(구성기 세계 48개·9.0만 → 37개·5.4만), 고치는 턴 58개·12.7만 자 → **26개·4.0만 자**.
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
- `load_tools` 가 돌려주는 매개변수 글과 거절에 붙는 글은 검증하는 스키마와 모양이 같다 — 게임 하나 요청의 뒤로 돌린 도구 132개(짓는 턴) · 148개(고치는 턴)에서 다른 것 0개(`genre-tools/loadSchemaCheck.mts`, 제품의 `load_tools` 를 직접 불러 견준다). 고치기 전에도 0개였다. 다만 전에는 CLI 목록용 가볍게 하기(`compactCliToolList`)를 한 도구에 불러 만들었고 그 함수는 큰 반복 칸을 한국어 한 줄로 바꿀 수 있어서, 깊은 설명 걷기(`stripDeep`)만 쓰게 해 그 길을 없앴다.
- 기록된 18건을 지금 코드로 다시 넣으면(`genre-tools/lazyFailReplay.mts`): 17건이 같은 오류로 거절되고 18건 모두 거절에 붙을 매개변수 글이 있다(`set_map_properties` 5.4천 자 — `bgm:{mode: parent|none|custom, resourceId, fadeInMs}` 가 그 안에 있다).

테스트 `test/aiV2WholeGameFirstList.test.ts`. 측정 자료 `~/z-project/assistant-fable-runs/genre-tools/clilist/`.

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
| 고르기 `pickWorld` | `world.ts`·`worldRequest.ts` | (게임 하나의 세계 고르기 — 장소 하나의 화풍은 아래 «장소 화풍·판은 모델이 고른다») 요청이 세계를 말하면 그 세계(정책 파일의 `describes*` 를 그대로 쓴다) → 다른 테마·장르 낱말(`hasThemeWord`: 조선·현대·학교·연애·추리·숲…)이 있으면 고르지 않는다(종전 길) → 손댄 맵이 있으면 그 칩셋의 세계 → 낱말이 없으면 프로젝트 열쇠 해시로 풀에서 하나. 청사진이 생긴 뒤에는 `blueprint.setting` 이 정본이다(중간에 다시 고르지 않는다) |
| 청사진 `places[{name, kind, from?}]`·`setting` | `gameBlueprint.ts` | 모델은 장소 이름과 종류만 정한다. `worldPlaceProblems` 가 종류·장소 수(6~8)·서로 다른 종류 5개·한 종류 2번까지·단계가 장소 4곳 이상을 지나는지 본다. 두 번 돌려보낸 뒤에는 `repairWorldPlaces` 가 메워서 건다 |
| 짓기 `build_places` | `verbs.ts` `session.buildPlaces` | 끝맺음 자동 짓기와 같은 함수다. 바깥 장소를 먼저 짓고 가장자리로 잇는다(막힌 변이면 다른 변). 실내는 그 종류의 집 문(`WorldKind.door` — 얼음 동굴 방 ↔ 얼음 동굴 입구, 묘실 ↔ 피라미드 입구)에 단다. `add:[{name, kind}]` 로 장소를 더한다 |
| 빌더 | `builders/worldPlace.ts` | style `world:<세계>:<종류>`. 구성기가 씨앗에 따라 못 짜면 씨앗을 바꿔 4번까지. 결과에 들어오는 칸·집 문 앞 칸을 싣는다. 다시 짓기(edit_place)는 거절한다 |
| 지시문 | `prompt.ts` | 세계 카드(`worldCard`)를 청사진 카드 뒤에 싣는다. 구성기 세계면 실내·마을·던전·거리 카드를 싣지 않는다(«판타지 RPG 게임 하나» 지시문 50,950자 → 34,109자) |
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
남은 것: 테마 표의 적은 기본 DB 106종에서 고른 것이라 SF·전국 일본·선사는 전부 대역이다(없는 그림 줄이 남는다). 시험 `test/aiV2PlaceTheme.test.ts`.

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

### 재기 — 같은 명세(r1s-fun)를 모델 없이 다시 지어 같은 전투를 모의

`bun scripts/qa/assistant-v2/battleFitProbe.mts <재생 결과 폴더>`(전투 런타임 그대로, 24판, 시드 고정). 앞 = origin/main 빌더, 뒤 = 이 변경.

| 전투 | 적 HP·공 | 기술 | 공격만·회복 없음(Lv1) | 기술 + 가진 회복약(Lv1) | 배경 |
|---|---|---|---|---|---|
| 거리 지옥 사냥개 | 134·41 → 201·40 | 공격·**산성 침**·포효 → 공격·**지옥불 이빨**·포효 | 2.4턴 HP −4% → 3.5턴 −16% | 2.1턴 −1% → 3.2턴 −12% | 평원 → 벽돌 거리 |
| 거리 복면 산적 | 120·41 → 180·48 | 공격·맹독 이빨·연막탄 → 공격·기습·연막탄·맹독 이빨 | 2.5턴 −7% → 3.8턴 −19% | 2.0턴 −1% → 3.1턴 −8% | 평원 → 벽돌 거리 |
| 보일러실 | 불의 정령 132·41 → 점토 골렘 177·40 | 공격·**산성 침** → 공격·암석 파쇄·집중 | 2.5턴 −12% → 3.5턴 −16% | 2.2턴 −8% → 3.1턴 −11% | 동굴 → 보일러실 |
| 기관실 보스 폭주 자동인형 | 501·36 → 708·155 | 공격·대지 강타·단단해지기·몸통 박치기(그대로) | 승률 100% 12.6턴 −23% → **승률 0%**(6.7턴에 쓰러진다) | 승률 100% 8.6턴 약 0개 → 승률 96% 12.5턴 **약 3.1개**(받은 약 6개를 든 판) | 동굴 → 보일러실 |

- 보스에 도착하는 레벨별(뒤): 공격만 Lv1 0% · Lv2 8% · Lv3 21%(길 위 전투를 다 이기고 온 판 — 앞은 어느 레벨이든 100%) / 기술 + 약 2개 79·88·96%, Lv1 로 받은 약 6개를 다 들고 오면 96%. **Lv3 에서 «공격만» 이 21% 남는다** — 10% 아래로 내리는 걸음(공격·HP 를 더 올림)은 Lv1 의 약·기술 플레이를 95% 아래로 떨어뜨려 되돌려졌다. 거기서 멈추고 그 사실을 보고 줄에 적는다(«더 올리면 기술·약으로도 못 이겨 여기서 멈춤»).
- 보스를 재는 두 도착: 가장 낮게(피할 수 있는 전투를 다 피한 레벨 · 받은 시작 회복약을 다 든 채)와 가장 높게(길 위 전투를 다 이긴 레벨 · 보스전 몫 2개). 약·기술 플레이는 둘 다 95% 를 넘어야 하고, 턴 상한(12)은 높은 레벨 판에서 잰다.
- 레벨별 선두 능력치: HP 514·514·516·518·522 → 514·545·576·607·637, 공 53·53·53·53·54 → 53·55·57·58·60. 시작 회복약 4 → 6.
- 보일러실의 적이 불의 정령에서 점토 골렘으로 바뀐 것은 고른 것이 아니라 차례다. 증기 도시 실내 적 넷 가운데 현행 그림이 있는 것은 불의 정령·점토 골렘 둘이다(실 인형·살아있는 갑옷은 그릴 목록).
  앞에서는 두 사본이 다 «공격·산성 침» 이 돼 «제 기술이 겹치지 않는 무리»(`placeTheme.withOwnSkills`)에 첫째(불의 정령)만 남았고, 뒤에서는 둘이 제 기술(«화염 폭발·지옥불 이빨» / «암석 파쇄·집중»)을 들어 둘 다 남는다.
  채우기는 그 목록에서 `troops[(맵 소금 + n) % 길이]` 로 고르므로 길이가 1 → 2 가 되며 이 맵의 차례가 점토 골렘이 됐다. 보일러실에 불의 정령을 못 박으려면 테마 표의 그 종류에 적 목록을 따로 적으면 된다(하지 않았다).
- 기관실 보스전이 보일러실 그림인 것: 배경은 맵이 아니라 **세계 × 장소 종류**로 고르고(`placeTheme.ts`), 표가 `engine-room` 에 `boiler-room` 그림을 적는다 — 번들 그림은 종류마다 한 장이고 기관실 것은 그리지 않았다(이번 한도 열둘).
  그 맵 자체의 캡처로 만든 그림을 그 맵에만 거는 길은 있다(하네스 `build --project … --target map:<id>`, 조수 도구 `generate_battle_backdrop`) — 다만 맵마다 생성 한 번 + 검수가 들어 모델 없는 빌더 기본값으로는 못 쓴다.
- 은행 대조(같은 명세 하나): 나빠진 칸 없음 · 없는 그림 줄 13 → 10 · 자동 플레이·정직한 플레이 엔딩 도달 1/1 그대로.
- 은행 대조(49판 전부, 기준 `df0eb710c9` ↔ `73d2d90439`, 모델 호출 0): **나빠진 칸 없음** · 기계 «완료» 16 → 17 · 할 일 막힘 76 → 74 · 끝맺음 관문이 짚은 문제 156 → 153 · 주제 밖 전투 배경(숲) 1/32 → 0/32 · 출하 차단 10 · 자동/정직한 플레이 9/10 그대로.
  없는 그림 줄은 117 → 118 이다 — 새 장소 그림으로 줄어든 판(`fun-w1` 12 → 9 등)과, 전에는 말없이 다른 지형을 깔던 곳이 «그 맵 그대로 + 없는 그림 줄» 로 드러난 판(`jrpg-x1` 의 신전·마법탑 등)이 섞인 수다.
  첫 대조(위 세 관문을 고치기 전)는 네 칸이 나빠졌다 — 기계 «완료» 16 → 15 · 할 일 막힘 76 → 82 · 관문 문제 156 → 167. 원인은 위 「같이 고친 것」의 뒤 세 줄(«전투 세기» 에 맞춘 길 적 무리 · «못 이기는 전투» 관문의 회복약 · 단계 상대와 다른 종)이었다.
- 출하 플레이어 캡처(시나리오 `battle-fit`): `bun scripts/qa/assistant-v2/battleFitProbe.mts <폴더> --shots <dir>` → `BATTLE_FIT_SHOTS=<dir>/shots.json BATTLE_FIT_INDEX=<n> npm run qa:runtime -- --netns --scenario battle-fit --project <dir>/shots.project.json`. 그림은 `http://mdc-server:18301/av2-battle-fit.html`.

### 안 고친 것

- **영웅 크기**: v2 기본 파티는 이미 『폴른 스타』와 같은 표시다 — 전투 걷기 시트 `charset-battler-*`(48px 칸)를 2배로. 영웅 그림은 칸 안에서 25px 남짓이라 현행 적 시트(48~192px 칸 × 2배) 옆에서 작다. 『폴른 스타』의 출하 화면도 같은 크기다.
  빌더 기본값으로는 바꿀 것이 없고, 키우려면 측면 전투의 파티 배율(엔진)이나 영웅 전투 그림을 바꿔야 한다 — 『폴른 스타』까지 같이 바뀌므로 여기서 하지 않았다.
- 필드 적의 속성 상성·상태 이상의 재미, 여러 명 파티의 보스 긴장(재는 것은 시작 파티 그대로다)은 보지 않았다.
- **화면 미검증인 것**: 열두 장소 그림 가운데 출하 플레이어 전투 화면으로 본 것은 벽돌 거리·보일러실 둘이다. 나머지 열은 하네스의 무대 미리보기와 Opus 검수만 거쳤다. «그 맵 그대로» 는 거리 맵 하나에 표시를 걸어 출하 플레이어에서 한 번 봤다(배경 출처 `field`, 겹 배경 없음). 알아채는 적이 다가오는 움직임은 영상으로 보지 않았다(맵 데이터와 모의만).

시험 `test/aiV2BattleFitsPlace.test.ts` · `test/aiV2PlaceTheme.test.ts`.

## 적 그림은 현행 세트 — 『폴른 스타』가 쓰는 새 전투 시트에서만 고르고 그 그림을 프로젝트에 넣는다 (2026-11-12, 오너 r1w-fun)

오너(Haiku 가 지은 선사 시대 게임 r1w-fun 을 해 보고): «몬스터는 왜 star fallen 이랑 다르게 구형 몬스터를 배치해놨고».

무엇이 달랐나(파일 근거):

| | 전투에 서는 그림 | 맵에 서는 그림 |
|---|---|---|
| r1w-fun (v2) | 번들 3×3 시트 `public/assets/generated/pixel-enemies/<slug>.png`(64px 9칸, #1872 의 140종) — 리자드맨·송곳니 멧돼지·검치호·화염 지네·새끼 용·베히모스 | 그 번들 그림의 첫 칸에서 런타임이 뽑은 걷기 칩(5곳) + 같은 «종류» 의 옛 걷기 칩 `tex_easyrpg_charset_animal` 1곳(검치호) |
| 『폴른 스타』 | 같은 리소스 id 에 **업로드로 얹은** 새 시트 `src/project/flagship/fallen/monsterSheets16.ts`(34종, 5×4 20칸, 48~192px) — `monsterArt16.ts` 가 `project.assets.uploaded[<id>]`(초상) + `<id>-sheet16`(시트)로 넣는다 | 그 초상에서 런타임이 뽑은 걷기 칩(`fieldFoeSprite.ts`) |

고르던 함수와 원인: `place/placeTheme.ts` 의 테마 표(세계 × 종류 → 기본 DB 적 id) · `blueprintPath.foeTroop` · `place/builders/dungeonFoes.planTroops` · `story/sceneVerbs.bossTroop` 이 모두 **기본 DB 적 106종의 `monsterResourceId` 를 그대로** 썼다. 새 그림은 『폴른 스타』 굽기 안에서만 얹혔으므로(프로젝트 업로드) v2 가 짓는 게임은 늘 번들 3×3 그림이었다. 맵 위는 `place_field_enemy` 가 같은 «종류» 의 옛 charset 칸(`fieldEnemyGraphics.ts`)을 먼저 골랐다.

지금:

- **정식 번들 승격·구형 3×3 삭제 (2026-11-26):** 『폴른 스타』 40종(괴물 34 + 인간형 적 6)과 `battle-gen gif20` 순증 4종 = **총 44종 5×4(20칸) 시트·초상**을 `public/assets/generated/pixel-enemies/`·`pixel-enemy-portraits/` 정식 번들(`PIXEL_ENEMY_SHEETS`)로 승격하고, 구형 3×3 PNG 106종(212파일)과 base64 TS 모듈(`monsterSheets16.ts`·`currentMonsterSheets20.ts`·`currentMonsterArt20.ts`)을 삭제했다.
  - 『폴른 스타』(`chronoBell.ts`·`fallen/monsterArt16.ts`·`fallen/wellBeast.ts`)도 `project.assets.uploaded` 에 80개 base64를 복사하지 않고 정식 번들을 직접 쓴다.
  - 로드 정규화(`ensureCurrentMonsterArt`)는 기존 저장 프로젝트에 남아 있는 중복 `battle-gen:fallen-star`·`battle-gen:gif20` 업로드 복사본만 정리해 번들로 전환한다(사용자 업로드는 보존).
  - 고르기 목록(`monsterResourceCatalog.ts`)에는 현행 44종만 노출되고, 폐기된 구형 106종 ID 는 `RETIRED_PIXEL_ENEMY_ALIASES` 를 통해 가장 가까운 현행 5×4 번들로 호환 해석된다. `defaultBattleRecords().monsterSpecies` 10종도 현행 5×4 ID 로 갱신했다.
- **현행 세트**(`src/assets/currentMonsterArt.ts`): 조수 v2·기본 적 대역이 고르는 괴물 38종 목록(`CURRENT_MONSTER_ART_IDS`, 폴른 스타 이야기 인간형 6종 제외). 정식 번들로 승격되어 `preloadCurrentMonsterArt`·`installCurrentMonsterArt` 는 무비용 호환 래퍼로 유지한다.
- **새 프로젝트의 옛 그림 적은 대역 그림으로(2026-11-24, 리드 지시):** `createBlankProject` 가 `defaults/currentMonsterStandIns.applyCurrentMonsterStandIns` 로 현행 그림이 없던 기본 적 74종의 `monsterResourceId` 를 대역 표(`CURRENT_MONSTER_STAND_IN`, 이 문서 아래 대역 표와 같은 것 + 미믹 상자→철 골렘, 허수아비→식충 식물)의 현행 그림으로 바꿔 싣는다. 기본 적 106종 모두 현행 그림이다. 저장된 프로젝트는 바꾸지 않는다. 조수 v2 는 `standInOriginalArt` 로 그 적의 원래 그림을 읽어 «바란 그림» 줄을 예전처럼 쓰고, 옛 묶음 그림으로 세우던 `namedFoe` 경로(2026-11-16 «에셋을 자유롭게»)는 새 프로젝트에서 대역 현행 그림 + 그릴 목록이 된다.
- **고르는 한 곳**(`story/currentFoes.ts`): `currentFoe(project, 적 id)` → 그 적의 그림이 현행이면 그 적, 아니면 가장 가까운 현행 종(대역 표 — 해골·좀비·미라 → 창백한 유령, 리자드맨 → 독사, 검치호·곰 → 다이어 울프, 용류 → 청룡 …) + 바란 그림 이름. 대역도 없으면 undefined. 위 네 고르기가 모두 여기에 묻는다 — 구형 그림은 v2 가 세우는 적에 나오지 않는다.
- **테마 표**: 적 목록 = 그 장소가 바라는 종 + 현행 그림이 있는 그 장소의 종. 서는 것은 현행 그림이 있는 종뿐(`drawn`)이고, 없는 종은 종마다 없는 그림 줄 `[art-gap] theme=prehistoric/swamp want=foe wanted=«lizardman-spear» …` 로 남는다 — 그 종이 그려지면 표를 고치지 않아도 선다. 테마 표에 없는 세계(버들항)의 싸우는 단계는 흔한 판타지 목록(`COMMON`)과 이름의 적 낱말(`enemyArtFor` → `currentFoe`)에서.
- **같이 서는 길 적은 자기 기술이 있는 종만**(`placeTheme.withOwnSkills`): 시작 파티에 맞춘 사본은 센 기술이 「맹독 이빨」·「산성 침」으로 갈려(`bossThreatScaling.swapOverpoweredSkills`) 종이 달라도 기술이 같아진다. 현행 그림으로 좁히자 사막 길 적이 독사·복면 산적(둘 다 「맹독 이빨」)이 되어 끝맺음 «적 개성»이 울렸다(은행 jrpg-w3). 그래서 길 적 목록은 그 검사와 같은 값(`judge/enemyChecks.foeSkillNames`)으로 «종마다 다른 종에 없는 기술 하나»인 것만 순서대로 남긴다 — 선사 시대 늪은 독사·뿔 딱정벌레(멧돼지·사마귀는 사본 기술이 독사와 같다). 종 수를 늘리려면 고르기가 아니라 그 갈아 끼우기가 종마다 다른 기술을 주어야 한다(남은 일).
- **던전 빌더의 대역 무리**(`dungeonFoes.ensureFoeTroop`): 맞춤이 목표(승률·한 판 손실 상한 — `fitWithinTarget`)에 못 닿으면 마릿수를 줄인다. 코볼트 대역 고블린 정찰병 둘은 독 때문에 공격을 3까지 내려도 Lv1 혼자에게 한 판 38% 였고 그 맵 필드 적을 이어 싸우면 76%(예산 60%)였다(은행 lay-main-mine). 한 마리로 맞추면 한 판 1%.
- **그림 넣기**: 세울 적을 정한 자리에서 그 그림만 넣는다(`useCurrentArt`) — 전투 시트(`pixelEnemySheet` 가 프로젝트 저작 시트를 번들보다 먼저 찾는다)와 맵 위 그림(업로드 monster 가 먼저)이 같은 새 그림이 된다.
- **맵 위**: `place_field_enemy` 는 그 프로젝트에 업로드 monster 그림이 있으면 옛 charset 칸 대신 전투 그림 그대로 세운다(런타임이 걷기 칩을 뽑는다). `stepFoes.foeGraphic` 도 같다.
- **게임 밖 렌더러도 넣은 그림을 안다**(2026-11-12 r1s-fun — Sonnet 이 지은 판에서 화면 검수가 맵 7장 중 3장을 못 봤다: «map-event-rendering-unavailable: event …_wfoe1 graphic generated-enemy-hound-hell is not a supported charset/image»). 출하 플레이어는 그 적을 제대로 그렸다(런타임 `eventSpriteResources` 는 업로드 kind monster 를 초상 한 장 · 32px 상자로 안다) — 틀린 것은 게임 밖에서 맵 이벤트를 그리는 두 렌더러였다. ① 검수 그림(`src/ai/toolImageEventSprites.ts` — `show_map_region` · v2 화면 검수의 맵 그림 · 조수 맵 그림 전부)은 번들 그림만 알았고 프로젝트 업로드가 있으면 비켜서 «지원 안 함» 으로 맵 전체를 거절했다. ② 명세 은행·qa-game 의 맵 그림(`scripts/qa-game/render.mts`)은 96px 초상을 걷기 칩 칸(24×32)으로 잘라 투명 구석만 그렸다(적이 안 보임). 둘 다 런타임처럼 초상 한 장을 긴 변 32px(약 2칸) 상자에 발밑 가운데로 그린다. 편집기 맵 화면·이벤트 그림 미리보기는 런타임의 해석기(`resolveEventSpriteTexture`)를 같이 쓰므로 원래 맞았고, 변경 썸네일(`regionSnapshot`)은 이벤트를 점으로만 찍는다. 시험 `test/toolImageEventRender.test.ts` · `test/qaGameRender.test.ts`(시험용 캔버스 `toolImageRasterDom` 의 그림에 `decode()` 를 더했다 — 없어서 알파 그림을 그리는 시험이 빈 결과로 떨어졌다).
- **옛 판**(끝맺음 `step-foes`): `redrawStepFoesIn`(함수가 고른 단계 상대 `troop_fit_*` 의 그림이 현행이 아니면 같은 이름·같은 사본 id 로 다시 고름) → `settleStepFoesIn` → `restockOffThemePlaces`(테마 밖 = 이제 구형 그림도) → `settleCurrentArtIn`(맵에서 싸우는 적마다 그림 넣기 · 옛 걷기 칩 → 전투 그림 · 그림이 없는 종은 없는 그림 줄).

r1w-fun 저장본 → 끝맺음 재생(모델 없음, `finishReplay.mts`) 전/후:

| 자리 | 전(그림) | 후(그림) |
|---|---|---|
| 늪지 길 적 셋 | lizardman-spear · boar-tusk(구) · tiger-saber(옛 걷기 칩) | snake-viper · beetle-horn · snake-viper |
| 늪지 «늪 괴수»(s3) | dragon-whelp | wolf-dire |
| 화산 기슭 길 적 | centipede-fire | spirit-fire |
| 벽화 동굴 «불의 정령»(s7 보스) | behemoth-horn | spirit-fire |

자동 플레이 엔딩 성공 → 성공 · 다시 읽기 성공. 저장(SQLite) → 출하 플레이어(`wholeGamePlayer --serve`)로 띄워 전투·맵을 봤다: 전투의 뿔 딱정벌레와 맵의 딱정벌레가 같은 그림. 그림 `~/claude-viz/av2-look-defaults.html`.

명세 은행 ab(저장된 49 명세, 모델 없음, origin/main → 이 변경): 자동 플레이 엔딩 도달 9/10 → 9/10 · 나빠진 칸 없음 · 끝맺음 관문이 짚은 문제 166 → 157(«적 개성» 7 → 0, «전투 세기» 4 → 3) · 할 일 막힘 78 → 76 · 출하 차단 11 → 10 · 필드 그림 ≠ 전투 그림 0/10 → 0/10 · 없는 그림 줄 24 → 128(그릴 목록이 드러난 것) · 길 위 전투 뒤 레벨 82 → 75(종이 바뀌어 경험치가 달라졌다 — 나빠짐으로 치지 않는 칸). 첫 은행에서는 jrpg-w3(«적 개성» 독사)와 lay-main-mine(«전투 세기» 76%) 두 게임이 나빠졌고, 위 «자기 기술이 있는 종만»·«마릿수 줄이기» 가 그 원인을 고친 것이다. 수치는 화면 미검증 — 화면은 r1w-fun 한 판을 봤다.
렌더러 수리 뒤 다시(main 004cf1a10a → 이 변경, 2026-11-12): 자동 플레이 엔딩 도달 9/10 → 9/10 · 정직한 플레이 9/10 → 9/10 · 나빠진 칸 없음 · 끝맺음 관문이 짚은 문제 165 → 156 · 할 일 막힘 78 → 76 · 출하 차단 10 → 10 · 없는 그림 줄 24 → 128 · 길 위 전투 뒤 레벨 82 → 75. 은행의 맵 그림에서 현행 적이 보인다(jrpg-w1 서리 절벽의 회색 늑대·큰 늑대, 얼음 동굴의 박쥐 — 세 칸을 잘라 봤다; 고치기 전 렌더러는 그 칸에 아무것도 그리지 않았다).

**그릴 목록**(현행 그림이 없어 대역이 선 종 — 세계별, `[art-gap]` 줄의 `wanted`):

| 세계 | 없는 종 |
|---|---|
| 선사 시대 | 공룡(랩터·트리케라톱스 — 트리케라톱스는 그림이 생겼지만 적 기록이 없다, 아래) · lizardman-spear · tiger-saber · behemoth-horn · salamander-flame (~~dragon-whelp · centipede-fire · bear-brown~~ 2026-11-12 그림) |
| 북방 설원 | goat-mountain · lich-frost · slime-blue (~~bear-brown~~ 2026-11-12 그림) |
| 사막 동방 | scorpion-sand · worm-sand · mummy-bandage · totem-cursed · skeleton-bone · bonepile-crawler |
| 해적 군도 | lizardman-spear · squid-deep · shark-land · skeleton-knight · skeleton-bone |
| 하늘섬 | harpy-cliff · sylph-air · spirit-wind · spirit-light · griffin-sky · roc-giant · gargoyle-stone |
| 증기 도시 | rat-giant · puppet-string · sword-flying · armor-living |
| 전국·에도 | 사무라이·닌자·요괴 · cat-shadow · armor-living · ogre-club · knight-fallen |
| 우주 정거장 | 경비 로봇·드론·외계 생물 · slime-metal · sword-flying |
| 황무지 | zombie-rot · ghoul-grave · rat-giant · behemoth-horn · ogre-club |

대역 표에도 없는 종: 없음(2026-11-24 미믹 상자→철 골렘, 허수아비→식충 식물 추가). 현행 세트에 있지만 기본 DB 에 적 기록이 없어 v2 가 못 쓰는 그림: jelly-lantern · leafling-01 · snake-01 · well-olm · yeti-frost(『폴른 스타』 전용 적).
남은 것: 모델이 `upsert_enemy`·`upsert_troop` 으로 직접 고른 구형 그림 적은 그대로 선다(끝맺음이 없는 그림 줄만 남긴다) · `author_dungeon` 을 직접 부른 던전의 주제 적(`dungeonThemeTroops`)은 v2 빌더를 거치지 않는다 · 몬스터 수집 장르의 종 그림은 다른 세트다. 시험 `test/aiV2CurrentFoes.test.ts` · `test/aiV2PlaceTheme.test.ts`.

### 더 그린 종 — battle-gen gif20 단계의 통과분을 현행 세트에 더한다 (2026-11-12)

그릴 목록을 『폴른 스타』 몬스터를 다시 그린 그 방식(ChatGPT 웹 9포즈 GIF → 좌우 반전 → 격자 도트화(16색 이하) → 5×4 20칸)으로 그린다. 그 방식은 이제 battle-gen 의 단계다
(`cli.py gif` → `sheet20` → `check --kind motion20` → `review motion20`, 그 저장소 `docs/gif20.md`). 여기 들어오는 것은 **기계 관문(늑대 범위 지표 4개 · 16색 · 바닥선 · 대기 차이 등)을 통과하고,
`claude-opus-5-5` medium 이 숨긴 불량 표본을 모두 떨어뜨린 묶음에서 늑대급 4 이상을 준 시트뿐**이다. 사람이 고르지 않는다.

- 그림: `src/assets/currentMonsterSheets20.ts`(생성 파일 — `python3 scripts/content/foe-gif20/export.py --battle-gen <battle-gen 체크아웃>`; 통과가 아닌 종은 거절한다). 근거(원본 GIF · 첨부한 참고 그림 · 지시문 · 시트 · 관문 수치 · 판정)는 `tiledata/foe-gif20/<종>/`.
- 넣기: `src/assets/currentMonsterArt20.ts` 의 `installMonsterArt20For` — 『폴른 스타』 설치와 같은 업로드 둘(초상 kind monster + `<id>-sheet20`). `currentMonsterArt.ts` 가 두 설치를 같이 늦게 읽고, `CURRENT_MONSTER_ART_IDS` 에 새 id 를 더했다. 고르는 쪽(`currentFoes.ts` · `placeTheme.ts`)은 고치지 않았다 — 그림이 생긴 종은 표를 고치지 않아도 선다.
- 한 id 에 그림 하나: 같은 id 가 『폴른 스타』에도 있으면(`alsoInFlagship` — 잎새 정령) 그쪽 시트가 들어간다. 그 종의 새 시트는 엄격한 관문을 통과한 판본으로 실려만 있다(『폴른 스타』의 그림을 바꾸지 않는다).

이번에 들어온 것(선사 시대 9종을 종마다 GIF 3장까지 — 무효 묶음에 든 GIF 는 세지 않는다 — 그린 결과 4종 + 보정 1종):

| 종 | id | 칸 | 서는 곳(테마 표) | 판정 |
|---|---|---|---|---|
| 갈색 곰 | generated-enemy-bear-brown | 96 | 선사 시대 실내(동굴·움집) 길 적 · 북방 설원 바깥 길 적 | 늑대급 4.5 |
| 새끼 용 | generated-enemy-dragon-whelp | 96 | 선사 시대 우두머리 | 4 |
| 화염 지네 | generated-enemy-centipede-fire | 96 | 선사 시대 화산 기슭 길 적 | 4 |
| 트리케라톱스 | generated-enemy-triceratops | 128 | **아직 서지 않는다** — 기본 DB 에 적 기록이 없다 | 4 |
| 잎새 정령(보정) | generated-enemy-leafling-01 | 96 | 『폴른 스타』 전용 적 — 설치는 그쪽 시트 | 4 |

테마가 세우는 것의 전/후(탐침, 모델 없음): 선사 시대 실내 길 적 `bat-cave · spider-cave` → `bat-cave · bear-brown · spider-cave` · 화산 기슭 `spirit-fire`(+대역) → `centipede-fire · spirit-fire` · 우두머리 후보 `wolf-dire · spirit-fire` → `dragon-whelp · wolf-dire · spirit-fire` · 북방 설원 바깥 `wolf-grey · wolf-dire`(곰은 다이어 울프 대역) → `wolf-grey · bear-brown · wolf-dire`.
탈락해 그릴 목록에 남은 것: 랩터 · 리자드맨 · 검치호 · 베히모스 · 샐러맨더(늑대 범위 또는 Opus 반려 — 피격 칸이 뒤로 밀려나지 않음 등).

**트리케라톱스·랩터는 적 기록이 없다.** 선사 시대 테마는 공룡을 글(`wantedFoes: "dinosaurs (raptor, triceratops)"`)로만 바란다 — 기본 DB 적 106종에 공룡이 없어 그림만으로는 서지 않는다.
세우려면 기본 DB 에 적 기록(`enemy_triceratops`, 능력치 · 행동 묶음)을 더하고 테마 표의 `foes`/`bosses` 에 넣어야 한다. 번들 3×3 그림이 없는 종이라 적 기록보다 그림이 먼저 프로젝트에 있어야 한다(『폴른 스타』의 `installFallenMonsterArtWithoutBundle` 과 같은 순서). 이 변경에서는 하지 않았다.

**주인공과 나란히 선 크기(기록만 — 전투 배치는 고치지 않았다).** 출하 플레이어 실제 전투 화면 640×480(그림 정확히 2배, 적 배율 100%)에서 주인공 전투 그림의 몸 높이는 약 48px(원본 24px)이다.
새 종의 대기 자세 높이: 트리케라톱스 144px(원본 72 — 주인공의 3.0배) · 화염 지네 138px(69 — 2.9배) · 갈색 곰 118px(59 — 2.5배) · 새끼 용 110px(55 — 2.3배). 기준인 서리늑대는 104px(52 — 2.2배)다.
새 종은 『폴른 스타』의 같은 체급과 같은 크기로 그렸고, 주인공이 그 옆에서 작아 보이는 것은 주인공 전투 그림 쪽 일이다(다른 작업자가 고친다). 캡처 `~/claude-viz/battle-gif.html`.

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

시험: `test/settlementProgram.test.ts`(예산) · `test/desertProgramCompose.test.ts`(구성기·도구) · `test/aiV2Program.test.ts`(계획 · 실제 동사로 지어 방·세는 맵·검수 그림·사람 자리·가게/여관 주인).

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
시험 `test/aiV2StoryCoherence.test.ts`.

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
레벨이 빨리 오르는 쪽이라 길 위 전투 예산(시작 레벨로 잰다)은 그대로 성립한다. 시험 `test/aiV2PathLevels.test.ts`.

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
시험: `test/aiV2VqaJudge.test.ts` · `test/aiV2FinalReport.test.ts`(결함 글은 판 기록 그대로).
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
| 막힌 항목인데 이번 요청이 그 항목을 짚음(항목 id · 확인이 찾는 이름 · 묶인 맵 이름) | 다시 연다 |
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
- 증거: `test/moveEventWhere.test.ts`. 모델 없는 실행 — `dx:-2` (5,5)→(3,5) · `where:"촌장 옆"` → (8,4) · `where:"용의 둥지 옆"` 거절.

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
- 증거: `test/openingStageReplacesDefault.test.ts`. 모델 없는 실행(설원 세계): 기본 장면 4개 → 무대 호출 뒤 0개 + 무대, 끝맺음을 다시 돌려도 그대로.

## 기본 오프닝에 사람·끝까지 남는 자막 — 검수 그림은 무대 전체 (2026-11-11)

Terra 네 판의 화면 검수 장부 57줄 가운데 15줄이 끝맺음이 깐 기본 오프닝(`bp-open-*`)이었다: «인물이 한 명도 없고 대사 상자도 없이 맵 일부만 잘려 보인다», «첫 프레임이 붉은 점무늬», «남색 빈 블록». 원인은 둘로 갈린다.

| 무엇 | 어디 | 원인 → 고친 것 |
|---|---|---|
| 검수 그림이 무대 가운데만 | `src/editor/openingAnimaticPreview.ts` | 표본은 512 폭 2×2 틀(칸 256×144)인데 도트 무대(384×216)를 정수 배로만 그려 가운데만 남았다 — 자막 띠와 장면 가장자리가 그림 밖이었고, 세 순간 뒤의 넷째 칸이 빈 남색이었다. 무대 크기로 그린 뒤 칸에 맞춘다. 검수용은 한 줄에 한 순간, 도트 무대는 1배 |
| (회귀 2026-11-11) 검수 표본이 384×648 이 돼 모든 턴이 409 로 끝남 | `src/editor/openingAnimaticPreview.ts` · `src/ai/piAgent/client.ts` | 위 줄의 «한 줄에 한 프레임» 이 세 프레임에서 높이 648 을 냈다. 워커(`scripts/lib/piRenderBroker.ts resolvePiRender`)는 한 변 512 를 넘는 PNG 를 거절하고, 그 거절(409)은 턴 전체를 끊어 끝맺음·화면 검수·요약이 한 번도 돌지 않았다(측정 r1 의 12턴 전부). | 검수용 칸 폭을 «프레임 수 × 칸 높이 ≤ `PREVIEW_MAX`(512)» 로 줄인다(세 프레임 303×512). 그리고 클라이언트가 보내기 전에 PNG 머리(`pngLargerThan`)를 읽어 512 를 넘으면 그림 대신 `issue` 를 보낸다 — 그 도구만 실패하고 턴은 산다. `test/piRenderSizeGuard.test.ts`. |
| (2026-11-11) 조립 뒤 24분 멈춤 — 그림·응답 하나가 턴을 붙잡음 | `src/ai/piAgent/client.ts` | 그림 응답과 단계 적용 응답은 한 줄(`checkpoints`)로 차례를 선다. 끝나지 않는 그리기나 매달린 응답 POST 하나가 뒤의 체크포인트 응답을 전부 막았고, 응답 중(`acksInFlight`)이라 워치독도 울리지 않아 워커가 체크포인트 시한(30분)까지 기다렸다(측정 r1 로컬 판: `stream.resume` 직후 `v2.assembly` 뒤 무사건 24분, 워커·편집기 둘 다 한가). 또 워커가 45초 시한으로 이미 버린 그림에 늦게 답하면 409 가 돌아와 턴 전체가 끊겼다. | ① 편집기 쪽 그리기에 시한(검수 그림 40초 · 생성 290초) — 지나면 `issue` 로 답하고 줄을 비운다. ② 그림 응답의 409 는 `render.dropped` 한 줄로 남기고 턴은 계속. ③ 응답 POST 한 번마다 시한(그림 30초 · 적용 120초, `postAck` 가 다시 보낸다). 원인이 그림인지 적용인지는 운전기 기록에 render/checkpoint 사건이 없어 가르지 못했다 — 실제 판 확인 전. |
| (2026-11-12) 사슬 고리 번호는 고리의 것 · 깊이 관문은 이미 긴 경로에 서지 않는다 | `src/ai/v2/story/puzzle.ts` · `src/ai/v2/judge/shipChecks.ts` | Terra 측정 r1-fun(눈가림 재미 2, 첫 마을에서 막힘)의 원인 둘. ① `buildPuzzleChain` 의 고리 몫 스위치·변수(`taken_N` · `<번호>_solved_N` · `door_open_N` · `var_<사슬>_N[_wrong]`)는 호출 안의 순번으로 번호를 받았다 — 같은 이름의 사슬을 두 번에 나눠 지으면(청사진을 다시 쓰면 새 단계만 온다) 뒤 호출의 첫 고리가 앞 호출 첫 고리의 «집어 감» 을 같이 써, 앞 사람과 말하면 뒤 사람이 «받은 뒤» 대사로 넘어가 길을 여는 스위치를 켜지 않았다(저장된 판 13개 중 5개에 같은 꼴). 이제 번호는 «그 이벤트만 쓰던 번호가 있으면 그것, 없으면 게임 어디서도 안 쓰는 번호» 다 — 처음 짓는 사슬의 결과는 그대로. ② 그 다시 쓰기를 시킨 것은 `act-depth-min` 이었다: 깊이는 스위치·변수 사슬만 세어, 가운데 단계 하나가 물건으로 넘기면 7단계 경로가 3 으로 재어진다. 처방이 «청사진을 6~8단계로 다시 써라» 인 관문이므로, 청사진에 서로 다른 단계 이벤트가 `MIN_ACT_DEPTH`+1 개 이상이고 `walkBlueprint` 에 경로 막힘이 없으면 올리지 않는다(척도와 같은 값을 내는 `progressionDepth` 는 그대로). 남은 것: 청사진을 다시 쓰면 앞 경로의 사람이 고아로 남는다(13판 중 6판) — 단계가 지은 것을 단계 id 로 물려받게 하는 것은 다음 PR. 시험 `test/aiV2ChainSlots.test.ts`. |
| (2026-11-12) 화면 검수자: 자기 자신은 맨 마지막 | `src/ai/v2/judge/vqa.ts` (`vqaReviewerCandidates`) | 차례는 «다른 계열 모두 → 같은 계열» 인데, 같은 계열에서는 눈·검토자 칸이 비어 있으면 곧바로 주 모델 자신이었다. Haiku 5.5 실행 측정에서 Codex CLI(GPT 할당량 없음)·Gemini CLI(그림 못 봄)가 답하지 못하자 Haiku 가 제 화면을 검수했다 — 같은 계열의 Sonnet 은 후보에 없었다. 이제 로컬 CLI 검수용 모델(`LOCAL_CLI_REVIEWERS`: Sonnet · gpt-6.1-sol · Argon) 가운데 주 모델과 같은 계열이고 다른 모델인 것이 주 모델 앞에 선다(Haiku → Sonnet, Terra → Sol). 표시는 그대로 «같은 계열 검수»(약한 증거) — 독립 검수가 된 것은 아니다. 시험 `test/aiV2VqaReviewerOrder.test.ts`. |
| (2026-11-16) 화면 검수의 Claude 검수자 = Opus 5.5 · medium (N6) | `src/ai/v2/judge/vqa.ts` (`LOCAL_CLI_REVIEWERS`), `scripts/lib/piAgentRuntime.ts` (`roleChat` 이 강도를 CLI 에 넘김) | 실모델 확인 r7a(조수 Opus 5.5 medium)에서 Codex CLI(빈 답)·Gemini CLI(그림 못 봄, 호출 전에 로컬에서 501)가 답하지 못한 뒤 화면 검수 7번(게임당 3·4번)이 박혀 있던 `claude-sonnet-5-5` 로 갔다. 오너 결정 「조수는 Opus 5.5 medium」에 맞춰 Claude 검수자를 `claude-opus-5-5` · medium 으로 바꿨다. Opus 로 지은 실행은 검수용 Opus 와 주 모델이 한 후보로 합쳐진다 — **지은 모델과 검수 모델이 같다**(알고 하는 것, 표시 «같은 계열 검수» 그대로). 다른 계열을 먼저 두드리는 차례(2026-10-26 결정)는 그대로다: Gemini CLI 는 비용 0(즉시 거절), Codex CLI 는 로그인이 없으면 곧 실패하지만 로그인이 있으면 그림을 보지 못한 빈 답에 호출 한 번이 든다. 시험 `test/aiV2VqaReviewerOrder.test.ts`. |
| (2026-11-12) 청사진을 다시 쓰면 지어 둔 것을 물려받는다 | `src/ai/v2/story/blueprintCarry.ts` · `blueprintPath.ts` · `puzzle.ts` · `src/project/gameBlueprint.ts` · `tools/verbs/blueprint.ts` | 모델이 청사진을 다시 쓰면(단계 수·장소는 그대로, 사람 이름만 바뀜 — 저장된 Terra 판 13개 중 6개) 경로 빌더는 단계 이벤트를 «그 맵의 같은 이름» 으로 찾아 새 사람을 세웠고 앞 경로의 사람은 남았다: 이야기 줄이 두 벌, 문·길은 앞 사람의 스위치를 기다림(r1-fun). 이제 단계가 제가 지은 것을 적어 둔다 — `GameBlueprintStep.built {mapId, eventId, switchId?, itemId?}`(함수만 쓴다, 모델이 보낸 값은 버린다). `write_blueprint` → `carryBuilt`: 새 단계가 앞 단계의 built 를 물려받는다(같은 이름 먼저, 그다음 같은 id), 받을 단계가 없는 것은 `retired`. `build_blueprint_path` → `settleCarriedSteps`: 물려받은 이벤트를 새 이름으로(그 이름을 부르던 잠김 글·목표 꼬리도, 조사는 받침에 맞게), 장소를 옮긴 단계·빠진 단계의 이벤트는 걷고 아무도 안 켜게 된 스위치를 기다리던 조건을 푼다 → 빌더가 **같은 이벤트·같은 스위치 id** 로 다시 짓는다(`ChainLink.reward.switchId/itemId`, 그림은 새 이름으로 다시 `relook`). 넘기는 것의 종류가 바뀐 단계(물건 → 깃발)는 `remapGives` 가 옛 것을 기다리던 조건을 새 것으로 옮긴다. `ev_chain_*`(함수가 지은 것)만 이름을 바꾸고 걷는다. 저장 모양: `built` · `retired` 는 선택 칸이라 옛 저장본은 그대로 읽힌다(`normalizeStepBuilt` — 모양이 틀리면 없는 것으로). 실측(r1-fun 을 둘째 경로 짓기까지 모델 없이 재생): 사슬 이벤트 12(단계 아닌 것 5) → 7(0) · 같이 쓰는 «집어 감» 5 → 0 · 아무도 안 켜는 스위치를 기다리는 페이지 2 → 0. 시험 `test/aiV2BlueprintCarry.test.ts`. |
| (2026-11-12) 할 일 결과는 짧게 | `src/ai/v2/loop/todoStore.ts`(`viewFocusEn` · `SHORT_LIST`) · `loop/todoTools.ts` | Haiku 게임 하나(r1v-fun) 실측: `todo` 를 91번 불렀고 결과마다 목록 전체(평균 6.7천 자)가 돌아와, 대화에 쌓여 뒤 호출들이 다시 읽은 것이 그 판 입력의 8.7%(도구 결과 가운데 가장 큰 몫)였다. 이제 항목 하나를 고친 결과(start · done · block · drop · bind)는 세는 줄 + 그 항목 + 열린 항목 8개 + «나머지 N개» 한 줄만 싣는다. 목록을 쓰거나(init · append) 보자고 한(view) 때, 항목을 못 찾은 때, 목록이 10개 이하일 때는 전체다. 덤: 전체 보기는 40줄에서 끊겨 41번째 뒤의 새 관문·비평 항목이 결과에 안 보였는데(r1v-fun 은 46개), 짧은 목록은 자리와 상관없이 열린 항목을 보인다. 저장된 판의 목록으로 잰 크기(모델 없음): r1v-fun 9,449 → 중앙 382자 · r1h-mystery 11,235 → 396 · r1h-desert 6,897 → 307(끝난 판이라 열린 줄이 없다 — 열린 8줄이 다 차면 약 2천 자). 시험 `test/aiV2TodoBriefResult.test.ts`. 모델이 짧은 목록으로도 다음 일을 잘 고르는지는 미측정. |
| (2026-11-12) 이야기의 물건은 그 장소의 그림 · 단계는 차례로 · 문은 그려진 자리에 | `src/ai/v2/place/fixtures.ts` · `place/stairLinks.ts` · `story/stepThings.ts` · `story/examineSpot.ts`(`lightUnseenThing`) · `judge/eventReach.ts`(`isDoorEvent`) · `place/reachRepairs.ts` · `place/exitDress.ts` · `story/clueObjects.ts` · `story/blueprintPath.ts` · `story/blueprintPathBattles.ts` · `story/puzzle.ts` · `story/stepArt.ts` · `place/edgeExitRoads.ts` · `place/transferSpot.ts` · `place/entrances.ts` · `place/where.ts` · `place/worldPopulate.ts` · `tools/context.ts`(`linkChild`) · `tools/verbs/place.ts` · `src/project/steampunkCityComposer.ts` · `src/editor/tools/jrpgVolumeTools.ts`(`pickSpot` 의 `avoid`) | r1s-fun 「증기의 심장」: 단계 물건이 맨바닥 반짝임·아무 상자에 섰고, 번호를 맞혀도 글이 없고, 보스 승리가 마지막 단계를 대신 했고, 방→방 문이 맨바닥이었다. 조사·퍼즐 단계는 그려진 물건(이름표 + 키트 꼬리표)에 앉고 없으면 키트를 찍고, 그래도 없으면 가까운 물건(없으면 그 장소의 작은 물건을 곁에 하나 더) + 늘 빛나는 표지 + art-gap. 아래 「이야기의 물건은 그 장소의 그림이다」 절 |
| (2026-11-12) 엔딩 맺음 글 — 설계 메모는 화면에 내지 않는다 | `src/project/gameBlueprint.ts`(`ending.closing` · `endingClosing`) · `story/blueprint.ts`(스키마·카드) · `story/blueprintPath.ts` · `story/shipDefaults.ts`(`fillEndingClosure`) · `story/shipLookDefaults.ts`(`fillPartyNames`) · `tools/verbs/blueprint.ts` | 청사진 `ending.how` 는 «엔딩에 닿는 법»(다른 엔딩 설명 포함)을 적는 설계 메모인데, 경로 빌더·기본 맺음 글이 그 글을 엔딩 화면·마지막 단계 대사로 그대로 냈다. Haiku r1h-mystery · r1h-snow · r1h-fun 의 how 는 셋 다 조건문(«강수연 아내를 지목하면 … 진실 엔딩. 다른 지목은 미궁»)이었고 mystery · snow 엔딩 화면에 그 줄이 나왔다(눈가림 판정 «개발자 메모»). 이제 플레이어가 읽는 글은 `ending.closing`(2~4줄 · 스키마에서는 선택 칸이다 — 필수로 두면 인자 검증이 청사진을 통째로 거절해, closing 없는 옛 기록을 재생하는 명세 은행이 맵 80 → 13 으로 무너졌다 · 다시 쓴 청사진이 빼면 앞 것을 물려받는다 · 없으면 write_blueprint 결과가 그렇게 알린다) 뿐이다 — `define_ending` 의 처음 epilogue, 마지막 단계의 기본 대사·맺음 서술, 번호 자물쇠 엔딩의 보상 글, `fillEndingClosure` 가 모두 closing 을 쓰고 how 와 마지막 단계의 action 은 쓰지 않는다. closing 이 없고 남는 줄(주인공·느낌)로 모자라면 채우지 않는다 — 출하 검사 `ending-closure` 가 모델에게 쓰게 한다. 같이: 주인공 기본 이름(`fillPartyNames`)은 게임 속 인물 이름·청사진 who/event 에 «든» 이름도 피한다(용의자 「이도윤 (조카)」가 있는 게임의 주인공이 「도윤」이 됐다). 탐침(모델 없음, 저장된 r1h-mystery): 전 «how 줄 / 도윤은 … 걸어냈다 / 느낌» → 후 closing 없음 «하람은 … / 느낌 / 하람의 이야기는 …», closing 있음 «closing 두 줄 / 하람은 …». golden: 달라진 149/155 전부 `write_blueprint` 글·스키마. 시험 `test/aiV2EndingClosing.test.ts`. 실제 모델이 closing 을 쓰는지는 미측정. |
| (2026-11-12) 목표가 대상 이벤트를 들고 다닌다 · 잠긴 길목이면 여는 이벤트 | `src/ai/v2/judge/objectiveCommand.ts` · `objectiveRoutes.ts` · `objectivePlan.ts` · `story/shipObjectiveDefaults.ts` · `src/player/objectiveTarget.ts` · `zoneFeedback.ts` · `saveSlots.ts` · `qaCheckpoint.ts` · `interpreter/m2ModernRuntime.ts` | 표시가 목표 글의 이름으로 대상을 찾아 이름이 같은 다른 이벤트·잠긴 말 이벤트에 서거나(8순간), 닫힌 길목이라 아예 없었다(6순간). 끝맺음 「목표 길 안내」 가 단계 목표에 다음 단계를 넘기는 이벤트(`step.built` → 이름, 싸움에 잠겼으면 전투 이벤트)를 묶는다 — 명령의 **납작한 두 칸** `fields.targetMapId`·`targetEventId`(객체 하나는 명령 모양 검사에서 프로젝트 읽기가 실패한다), 세션·저장 칸·체크포인트에서는 `target { mapId, eventId }`. 런타임은 대상을 글보다 먼저 쓰고(글 찾기는 옛 저장본·손으로 만든 게임의 대비), 가는 길의 출구가 잠겨 있으면 지금 스위치·소지품으로 그 잠금을 푸는 이벤트에 선다(이름을 목표 글에 못 박지 않는다 — 순서가 자유인 잠금은 빌더가 누가 남았는지 모른다). 따라 걷는 자 16판 1칸 누르기 148/162 → 159/162. 아래 「목표가 대상을 들고 다닌다」. |
| 사람이 없다 | `src/editor/tools/blueprintOpening.ts` `standingPeople`·`castOf` | 맵 화면 배경(`map-view:`)은 타일만 그린다. 그 맵에 **새 게임부터 서 있는 사람**(`pageAtStart` 의 그림이 사람 캐릭터 칩인 이벤트 — 스위치 뒤에 나타나는 사람·몬스터·상자는 뺀다)을 제 칸에 선 한 칸으로 세운다(장면당 8명까지). 마지막 장면(시작 위치)에는 주인공. 걷는 연기는 붙이지 않는다 — 움직이는 오프닝은 `author_opening_stage` 몫이다(오너 2026-11-05) |
| 사람이 보이는 틀 | 같은 파일 `peopledFocus` | 전경의 가운데는 볼 것이 많은 창과 사람이 선 칸들 가운데 사람이 가장 많이 보이는 쪽. 그 창이 주인공 자리(마지막 장면)와 겹치면 볼 것이 많은 창 |
| 맨 아래 줄의 사람이 자막 띠에 가려진다 | 같은 파일 `BAND`·`shotCrop` | 배경을 무대 전체가 아니라 자막 띠 사이(384×150)에만 깐다. 띠 밑의 맵 줄은 어차피 안 보였고, 마을 맨 아래 줄에 선 사람·주인공이 띠 밑으로 들어갔다 |
| 끝 순간에 자막이 없다 · 자막 없는 장면 | 같은 파일 | 자막은 `fadeOutMs: 0` 으로 장면 끝까지. 글이 없던 장면은 그 장소에서 처음 할 일(청사진 단계의 action), 없으면 장소 이름 |
| 첫 순간이 점무늬·번쩍임 | 같은 파일 | 도트 무대의 기본 전환(차례대로 fade·dither·flash)을 `cut` 으로 바꾼다. 검수 표본의 첫 순간(0ms)이 늘 전환 한가운데였다 |

재는 법(모델 없음, dev 서버 필요): `bun scripts/qa/assistant-v2/openingShots.mts <project.json|판 폴더> <outPrefix> [--rebuild]` — 검수자가 받는 것과 같은 그림을 PNG 로 낸다. `--rebuild` 는 저장본의 오프닝을 지금 빌더로 다시 깐다.
- **카메라 흐름(2026-11-29)**: 맵 화면 장면은 `set_opening_transition` 뒤에 `animate_opening_camera` 로 장면 길이 동안 줌 1→1.05(홀수 장면은 1.05→1)를 건다. 정지 맵 샷만 있으면 `assessOpeningQuality` 의 「움직이는 그림 샷」 기준에 걸렸다. 줌은 1 밑으로 내려가지 않아 오린 창 밖이 보이지 않는다. 증거 `test/blueprintOpeningCast.test.ts`.

Terra 세 판의 저장본에서 다시 깐 결과: 사막 fun-x1 장면 4·자막 4·선 사람 6(전 0), 버들항 jrpg-x1 4·4·3, 설원 fun-w3 4·4·6. 증거 `test/blueprintOpeningCast.test.ts`.

**알려진 한계.** 사람은 맵에 선 자리 그대로라 맵에서 붙어 선 두 사람은 오프닝에서도 붙어 있다. 사람이 없는 맵의 장면은 빈 풍경이다. 무대보다 작은 맵(실내)은 1.2배로 늘어난다(전과 같다). 화면 검수는 표본의 첫 순간을 0ms 에서 찍는다(`judge/vqa.ts`) — 모델이 fade 로 여는 장면을 지으면 그 순간은 여전히 전환 한가운데다.

## 대사에는 화자의 공용 흉상 — 칩에서 결정적으로, 사람·주인공 칩은 흉상이 있는 것부터 (2026-11-12, 오너 r1w-fun)

오너(Haiku 가 지은 선사 시대 게임 r1w-fun 을 해 보고): «초상화나 이런 건 미리 만들어둔 거 써도 좋았겠다».
공용 흉상은 2,687장이다(표정 세트 76 × 흉상·전신 × 16표정 + 현대 24종 5표정 + 캐스트, `src/assets/sharedPortraitAssets.ts`, 그림 `public/assets/shared/portraits/<줄기>/bust-<표정>.png`).
r1w-fun 의 대화창에는 이름표만 떴다. 까닭 셋:

1. 사슬·경로 빌더(`author_puzzle_chain` · `build_blueprint_path`)가 지은 사람 페이지에는 얼굴 명령(`changeFace`)이 없다 — 대사 명령만 쓴다.
2. `add_people`(`place_npc`)은 칩의 검토된 짝 **얼굴 낱장**(48px)만 붙였다 — 흉상이 아니다.
3. 고른 칩에 얼굴이 없었다: «촌장»·«산의 노인» = 터번 노인(people4#6, 짝 얼굴 없음), «주술사» = 청년 병사(people5#0, 낱장뿐), 주인공 = 청년 전사(people5#2, 낱장뿐 · 전투 그림도 없어 전투에는 기본 검사가 섰다).

지금(`story/speakerBust.ts`):

- **칩 → 흉상**(`bustOfChip`): 칩 → 검토된 짝 얼굴(`reviewedFaceIdForCharset`) → 표정 세트(`sharedExpressionSetIdOf`) → `shared-<줄기>-expressions-bust-base`. 모델에게 묻지 않는다. EasyRPG 사람·주역 칩 72칸 가운데 52칸에 흉상이 있다(People4·People5 전부 · People2 0·4 · Actor3 5 · Actor4 5 는 없다).
- **대사에 걸기**(`settleSpeakerBustsIn`): 얼굴 명령이 없는 페이지는 화자 이름이 맵에 선 사람(이벤트 이름)·주인공이면 그 줄 바로 앞에 흉상을 걸고, 내레이션·모르는 화자 줄 앞에서는 지운다(갈래마다 따로). 얼굴 명령이 이미 있는 페이지는 낱장 얼굴만 같은 인물의 흉상으로 바꾼다(자리·직접 정한 `presentation`·외형 기록은 그대로). 되풀이 안전.
- **표정**: 줄의 `emotion` 이 같은 세트의 표정 그림을 고른다(런타임 `dialogueFaceForEmotion` — 기쁨·슬픔·분노·놀람). 함수가 기분을 아는 줄에만 적는다: 싸우기 직전(`battleProcessing` 앞)의 그 사람 말 = `angry`. 모델에게 칸을 더 묻지 않는다.
- **어디서 도나**: 내용 도구의 출구 하나(`tools/context.ts finishContent` — `add_people` · `add_event` · `add_scene` · `author_puzzle_chain` · `build_blueprint_path` · 보스·엔딩 장면이 지은 이벤트) + 끝맺음 `speaker-busts`(조립 맨 끝 310 — 주인공 칩이 정해진 뒤 게임 전체, 옛 판도).
- **사람 칩**(`place/people.pickPersonGraphic`): 흉상 없는 칩은 검색어 두 단 반(250, 낱장만 있으면 150) 밀린다 — 역할 검색어 어디든 흉상 있는 칩이 있으면 그 칩. 이 맵 화풍의 역할 칩이 하나라도 있으면 이름으로 돌려 고르는 마지막 단보다 늘 앞이다(흉상이 없다고 여관 주인이 아무 주민이 되지 않는다). 노인 역할 검색어에 «대머리» 를 더했다(흰 수염 노인 흉상이 그 칩의 짝이다).
- **흉상은 «맞는 칩» 안에서만 앞선다 · 못 알아들은 이름에는 그냥 주민**(2026-11-12 r1s-fun — Sonnet 이 지은 판에서 «오르텐 할멈» 대사창에 왕의 흉상 `people2-king` 이 떴다). 칩 → 흉상 짝은 맞았고 **칩이 틀렸다**: `pickPersonGraphic` 이 «할멈» 을 몰라 마지막 단(이름으로 돌려 고르기)으로 갔고, 그 단의 후보가 사람 칩 60칸 전체(왕·여왕·공주·메이드·기사·수녀·토끼 귀 차림 포함)였다. 이 고르기는 main 에서도 같은 칩을 냈다(«오르텐 할멈» → people3#0 왕, «마을 주민 다래» → 공주, «선원» → 갑옷 기사, «나디아» → 메이드 — 은행 이름 106개 가운데 15개) — 흉상이 뜨면서 눈에 보이게 된 것이다. 고친 것:
  - 칩 검색의 낱말 표(`src/assets/charsetQuery.ts` — 검색과 고르기가 같이 쓴다)에 «할멈·할매·할미·할배». `npcGraphicIntent(글)` = 그 글에서 하나로 읽힌 성별·나이, `npcGraphicPersonQuery(글)` = 성별·나이로 읽힌 낱말만 추린 질의(«오르텐 할멈» → «할멈» — 이름이 섞인 글은 통째로는 0건이다). 고르는 쪽은 낱말 표를 따로 갖지 않는다.
  - **맞음이 흉상보다 먼저**: 글이 말한 성별과 다른 칩 · 아이가 아닌데 아이 칩은 `MISFIT`(600 — 흉상 유무 250 + 검색어 단 차이보다 크고, 마지막 단 1000 보다 작다). 맞는 칩에 흉상이 없으면 흉상 없는 그 칩이 서고 대화창에는 이름표만 뜬다(다른 사람 얼굴을 띄우지 않는다). 역할 표의 기본 성별(촌장·문지기 = 남성)은 글이 말하지 않았을 때의 기울기(25)로 남는다 — 표의 낱말은 느슨해서(«왕» ⊂ «여왕») 꼭 지키면 여왕이 왕으로 선다.
  - **이름으로 돌려 고를 후보 = 그냥 주민**(`plainPeople`): 이 맵 화풍의 칩 가운데 칩 설명에 «주민» 이 붙고 맞는 것만(아이·특이한 차림은 돌리기 전에 뺀다 — 넣고 돌리면 그 자리에 걸린 이름이 전부 다음 칩 하나로 몰린다: 고치기 전 못 알아들은 이름 75개 가운데 56개가 «청년 남성»). 주민 꼬리표 칩이 셋이 안 되는 화풍은 그 화풍의 맞는 사람 칩 전부(현대 학생 칩에는 주민 꼬리표가 없다) · 맞는 주민이 둘뿐이면(여자 주민) 그 둘만 돈다. 왕·공주·메이드·기사·수녀 칩은 그 역할을 말했을 때 검색어 단에서만 나온다.
  - **말하지 않은 차림은 주민을 한 번 더 쓰는 것보다 뒤**(`UNASKED` 1100 — 마지막 단 1000 보다 크다; 2026-11-12 명세 은행 전/후에서 찾음): 검색어 단 안의 순위는 «성별만 맞은 칩» 까지 이어지고 같은 맵에서 쓴 칩은 뒤로 밀려서, 주민 둘을 세운 뒤의 «상인 여자» 가 토끼 귀 여성, «농부» 가 귀족 남성, «마을 주민 남자» 가 승려로 섰다(흉상이 있는 칩이 앞서면서 더 잦아졌다). 차림을 짚었는지는 칩 검색의 낱말 표로 읽는다 — `npcGraphicIsPlain(칩)`(«주민» 꼬리표가 있거나 성별·나이 말고는 꼬리표가 없다: 노파) · `npcGraphicNamedBy(글, 칩)`(낱말 표의 역할 줄 «사제» → 성직자, 또는 성별·나이 낱말이 아닌 낱말이 칩의 차림 꼬리표에 걸린다; 한 글자는 같을 때만 — «왕» ≠ «여왕»). 글 = 역할·외형 + 그 단의 검색어(`ROLE_LOOKS` 가 옮긴 낱말: 문지기 → 병사). 주민 꼬리표 칩이 셋이 안 되는 화풍(현대 칩)에는 걸지 않는다 — 순위 그대로.
  - **나이도 맞음이다**: 글이 말한 나이와 두 단 넘게 어긋난 칩(«할배» 에 청년 · «소녀» 에 중년)은 `MISFIT`. 이웃 나이는 맞는 것으로 친다(남자 노인 주민 칩이 없어 «할배» 는 흰 수염 중년 주민으로 선다 — 그 칩의 흉상이 노인 흉상이다).
  - **주민 칩을 다 쓴 맵은 고르게 다시 쓴다**: 같은 맵에서 쓴 칩은 쓴 만큼 뒤로(15씩 네 번까지), 특이한 차림(`ODD_LOOK`)은 그보다 크게(80) — 여자 주민 여섯이면 젊은 여성 · 중년 여성 · 노파가 번갈아 서고, 경비병 여섯은 여섯 다 경비병이다. 판타지 사람 칩의 그냥 어른 주민은 다섯뿐이라(남 3 · 여 2, 노파까지 여 3) 사람이 많은 맵에는 같은 칩이 다시 선다 — 그릴 것 목록의 «주민 남녀» 가 그 빈자리다.
  - 이름으로 돌려 고를 후보에서 이 게임이 못 쓰는 칩(장르 잠금 · 몬스터 수집 전용)도 돌리기 전에 뺀다.
  - 주인공(`pickChip`)도 같은 순서: 맞음+흉상 → 맞음(낱장) → 안 맞음+흉상 → 안 맞음.
  - 전/후(직접 호출): «오르텐 할멈» people3#0 «왕»(흉상 people2-king) → people1#7 «노파»(흉상 people1-old-woman). 은행 이름 106개: 역할을 알아들은 이름의 칩은 그대로(바뀐 것 0), 못 알아들은 이름은 주민 다섯(젊은 여성 20 · 중년 여성 16 · 대머리 남성 13 · 중년 남성 12 · 청년 남성 11)으로만 갈린다. 한 맵에 여섯: «상인 여자» 젊은 여성 → 중년 여성 → 토끼 귀 여성 → 여자 메이드 → 여성 마법사 둘 ⇒ 젊은 여성 → 중년 여성 → 젊은 여성 → 중년 여성 → 노파 → 젊은 여성.
- **주인공 칩**(`story/shipLookDefaults.pickChip` · `fillPartyLooks`): 흉상과 전투 그림이 둘 다 그 칩의 것인 칩이 먼저, 전투 그림(`battleCharacterResourceId`)도 그 칩의 것으로, 맵에 선 사람이 쓰는 칩은 피한다.

런타임이 흉상을 띄우는 조건: `changeFace.resourceId` 가 공용 초상 id(`…-bust-<표정>`)면 대화창이 흉상으로 그린다(id 의 `-bust` 가 모양을 정한다 — `sharedPortraitAssets.ts` 머리말). 내보내기는 쓰인 흉상과 그 세트의 대사 표정 5장을 같이 싣는다(`webExportAssets` `sharedPortraitExpressionSiblings`).
확인(모델 없음): r1w-fun 저장본의 사슬 사람·주인공 칩을 지금 고르기 함수로 다시 고른 뒤(`pickPersonGraphic` 직접 호출) 끝맺음 재생 → SQLite 에 저장 → 출하 플레이어(`wholeGamePlayer --serve`, 제품 내보내기 경로)로 띄워 촌장에게 말을 걸었다 — 흰 수염 노인 흉상이 대사창 왼쪽에 선다. 자동 플레이 엔딩 성공 → 성공 · 다시 읽기 성공. 그림 `~/claude-viz/av2-look-defaults.html`.

명세 은행 ab(저장된 49 명세, 모델 없음, origin/main → 이 변경): 자동 플레이 엔딩 도달 9/10 → 9/10 · 나빠진 칸 없음(할 일·관문·출하 차단 모두 같은 수) · 지어진 게임 속 흉상 참조 2곳(1게임) → 195곳(18게임). 수치는 화면 미검증 — 화면은 r1w-fun 한 판을 봤다.
고르기 수리 뒤 다시(main 4c290c40bd → 이 변경, 2026-11-12): 자동 플레이 엔딩 도달 9/10 → 9/10 · 정직한 플레이 9/10 → 9/10 · 나빠진 칸 없음(할 일 245/359 · 관문 165 · 출하 차단 10 모두 같은 수). 은행이 지은 게임의 사람 99명(27게임) 가운데 칩이 바뀐 사람 49명(12게임) · 칩에 흉상이 있는 사람 71 → 90 · 차림 칩(왕·공주·메이드·기사·승려·귀족·토끼 귀·터번·전통 의상·전사·병사)으로 선 사람 31 → 7 — 남은 7은 경비병 넷(문지기·왕궁 경비병·근위병·라시드)과 «왕» 낱말에 걸린 셋(«그림자 마왕»·«왕의 메아리»·«왕의 제단» — 역할 표의 느슨한 «왕» 은 main 과 같다, 고치지 않음). 흉상을 먼저 고르기만 했던 앞 판(d781e97ea6)은 같은 은행에서 토끼 귀 여성 2 · 승려 1 · 귀족 남성 2 가 남았다(«아미나» 상인 여자 → 토끼 귀, «농부 보리» → 귀족, «토르» 마을 주민 남자 → 승려).

재 본 것(고치지 않음) — **사람 칩은 세계를 모른다**: `pickPersonGraphic` 은 역할 낱말 → 검색어(`ROLE_LOOKS`) → 칩 설명 검색, 화풍은 현대/판타지 둘뿐이다(`familyFits`). 선사 시대 부족에 맞는 사람 세트는 없다 — 설명에 원시·가죽옷이 든 칩은 15칸(REFMAP 변형 14 · Heroes 1)이고 얼굴·흉상이 없다. 역할 낱말이 없는 이름(«주술사»·«부족 전사»)은 사람 칩 전체에서 이름으로 돌려 고른다(왕·메이드·토끼 귀 차림도 후보다). «촌장의 딸» 은 «촌장» 낱말에 걸려 노인이 된다. 남성 노인 흉상은 하나뿐이라 촌장·산의 노인·(끝맺음이 세운) 떠돌이 상인이 같은 얼굴이 된다.
그릴 것: 선사 부족 사람 세트(족장·주술사·사냥꾼·주민 남녀·아이)와 그 흉상 · People4·People5 20칸의 흉상. 떠돌이 상인의 얼굴은 인물 만들기(`piCharacterMaking`, 2026-11-05)가 생성한 낱장이라 화풍이 다르다 — 그 길은 건드리지 않았다.
시험 `test/aiV2SpeakerBusts.test.ts`.

## 상점 주인은 `add_people` 한 번 — `sells` (2026-11-11, B5a)

구조 재점검 5-1: 상점 주인 한 명에 호출 4~6번이 들었다(아이템 조회 → 사람 → 이벤트 조회 → `set_shop_stock`). `add_people` 에 상점 칸이 없었다.

- 사람 명세에 `sells:[{item, price?}]`. `item` 은 아이템·장비의 이름이나 id 다. 대사 뒤에 사고파는 상점(`allowSell`)이 열린다 — 안에서 `set_shop_stock` 을 부른다.
- 없는 이름은 값만 있는 잡화로 만들고 답에 그 사실을 적는다(효과는 `upsert_item` 으로).
- 이미 있는 같은 이름의 NPC 에도 단다(그림·자리는 그대로).
- 증거: `test/aiV2PeopleShop.test.ts`. 모델 없는 실행: 한 번 호출로 (10,6)에 상인 + `text → shop[회복약, 해독초@30, 마을 지도@15]`.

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

증거: `test/toolsReadEmptyAndBlocked.test.ts`.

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
빈 프로젝트에서 `set_field_hud{theme:"adventure"}` → 「쓰지 않는 게이지는 뺐다: 체력, 마력, 기력」. 시험 `test/aiV2HudTitleChecks.test.ts`.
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
모델 없는 확인: 두 판의 저장본 8·15·4개 → 0, 새로 지어도 0 · 버들항 마을 넷은 집 문 2~6곳 그대로. 시험 `test/aiV2GateNotHouseDoor.test.ts`.

**남은 것(같은 판에서 본 맵 결함, 빌더 몫).** 맵 출입구가 길 없는 맨땅 가장자리에 있다 — 궁전의 길과 성문은 남쪽 가장자리로 가는데 출입 이벤트는
서·동쪽 가운데(0,20)·(47,20), 피라미드도 참배 길은 남쪽인데 들어오는 곳은 서쪽. 안내 화살표는 벽 쪽을 가리킨다. 구성기 칩셋의 집 문은 눌러도 반응이 없다.
이 줄들은 «조수가 깐 맵의 적대적 화면 검수»(오너 2026-11-11: 핵심은 조수가 맵을 잘 깔게 하는 것) 의 결함 분류로 센다.

## 끝맺음 단계 × 칩셋 표 — 방 단계는 방에서만, 잇기 자리는 문을 지어내지 않는다 (2026-11-11)

**왜 쟀나.** 마감 단계 32개(`finish/lanes/stages/`)는 대부분 2026-10-29 에 버들항 맵의 판정 지적 하나씩에 답해 생겼고, 타일 이름표를 저마다의
정규식으로 읽는다. 구성기 칩셋(사막·설원…)에서 무엇을 하는지는 한 번도 재지 않았다 — `locked-house-doors` 가 성문 기둥을 잠근 일(위 절)이 그 첫 사례다.

**재는 법(모델 없음).** `bun scripts/qa/assistant-v2/stageMatrix.mts <outDir> [테마,…]` — 테마 맵 86장(세계 열 벌의 모든 종류 + 마법 학교·일본 도시·
한국 거리·조선·버들항 던전 주제)마다 그 단계가 고치려는 상황을 심고(투명 줍기 단계·봉인 단계·맨땅 동굴 출입구·바닥 한가운데 이동 칸·앞이 막힌 대상·
닿지 못하는 진행 이벤트·추격자…) 단계의 함수를 돌려 `ok · none · gap · wrong · eye · n/a` 를 적고, 한 일이 있는 칸은 앞·뒤 그림을 남긴다(1배로 열어 본다).
버들항 마을·던전은 맵 하나에 1~2분이라 테마를 나눠 돌린다. 저장된 게임에 단계를 순서대로 다시 돌려 보는 것은 같은 단계 목록(`finish/lanes/stages/index.ts`)을 프로젝트 JSON·SQLite 위에서 돈다.

**고치기 전(맵 칸 1,202).** 버들항 밖: 맞음 327 · 아무것도 안 함 309 · 잘못 49. 버들항: 맞음 72 · 안 함 22 · 잘못 18.

| 단계(밑 함수) | 버들항 밖에서 본 것 |
|---|---|
| `pickup-chests` · `buried-transfers` · `event-reach`(옮기기) · `ramps-near-goals` · `talk-boss-battles` · `puzzle-gates` · `leading-faces` · `starting-gold` | 통행·이벤트만 읽는다 — 어느 칩셋에서나 맞다 |
| `interior-exits` · `door-floor-transfers` | 방 키트가 있는 칩셋이면 **바깥 거리도 방으로 읽었다**: 에도·일본 도시·마법 학교·한국 거리 바깥 맵 9장 모두, «…문» 이름 이벤트(교문·성문·대문) 하나에 맵 남쪽 줄 전체(44~68칸)를 벽으로 바꾸고 시작 칸을 옮겼다 |
| `pickTransferSpot`(장소 잇기 자리, `place/transferSpot.ts`) | 이름표가 「…문」으로 끝나는 타일을 벽에 깔았다 — 버들항 던전 9장 모두 동굴 벽·숲 나무 줄에 마을 「집 문」, 일본 집에는 「신문(탁상)」. 이름표로 읽은 문 그림은 구성기 칩셋에서 걸어서 지나는 성문·목책 문·산문뿐이라 이동 칸이 성문 한가운데에 섰다(설원·사막·에도·조선 10장) |
| `locked-house-doors` | 구성기 칩셋 바깥 맵 36장 가운데 35장에서 집 문이 하나도 반응하지 않는다(사막 마을 16·20·10·7개 문 모두). 집은 키트 한 덩이라 문 이름표가 없다 |
| `event-reach` 의 «이름 → 1칸 그림» | 「책상 서랍의 쪽지」 밑에 설원 「목책」 말뚝을 깔았다(책 ⊂ 목책, 8장 중 7장), 에도는 풀밭에 가게 장부 책상 |
| `chaser-hiding` | 은신처가 「술통 받침대」·선반 기계·증기 기관(침대 ⊂ 받침대). 구성기 방 25곳 중 14곳은 0곳 |
| `seal-step-art` · `cave-gates` | 버들항 키트 id 를 쓴다 — 다른 칩셋에서는 아무것도 안 한다(66 · 41장) |

**문은 칩셋이 적어 둔 것으로 읽는다(`place/entrances.ts`).** 건물 키트는 어느 칸이 들어가는 문인지 스스로 적는다 — `structureKits[].parts` 의 `kind:"entrance"`
(문 칸은 막힌 그림, 바로 아래가 문 앞). `buildingEntrances(project, map)` 는 그 부품 칸의 그림 타일이 놓인 막힌 칸 가운데 아래가 걸을 수 있는 칸을 돌려준다.
이름표 낱말은 읽지 않는다. 구성기 맵 37장에서 빌더가 돌려준 집 문 243개 가운데 228개가 그대로 잡히고(빠진 15는 건물이 아닌 구역 — 안뜰·노점·야영지·정거장 방),
빌더 목록에 없던 진짜 문 32개(궁전·회당·풍차…)가 더 잡힌다. 이름표 문과는 한 칸도 겹치지 않는다(구성기 맵의 이름표 문 44칸은 전부 성문).

**이 변경에서 고친 것.**
- `interior-exits` · `door-floor-transfers` 는 **방으로 깔린 맵에만** 돈다(`exitDress.ts kitOf`): 이번 턴·앞 턴 장소 기록의 종류(`place/laid.ts laidOf` — 실내·집·세계의 실내 종류 = 방, 마을·거리·세계의 바깥 종류 = 바깥) →
  맵의 실내 기후(`climate.mode === "indoor"`) → 둘 다 없을 때만 그 키트의 천장 띠가 맵에 깔려 있는지. 남쪽 줄이 3칸 넘게 트인 맵은 틈으로 보지 않고 메우지 않는다(그렇게 적는다).
  방이라고 적히지 않은 맵(천장 띠만 보고 방으로 본 맵)에서는 시작 칸을 옮기면서까지 메우지 않는다.
- `pickTransferSpot` 은 ① 비어 있는 건물 입구(문 앞 칸 + `doorAt`) ② 위·아래층이면 계단 그림 ③ 바깥이면 가장자리 길 끝 — 못 찾으면 `undefined`(부르는 쪽이 걸어 닿는 칸에 둔다). **문 그림을 깔지 않는다.**

**고친 뒤(같은 표).** 잘못 67 → 20: `interior-exits` 9 → 0 · `pickTransferSpot` 38 → 0. 잇기 자리가 건물 입구를 고른 구성기 맵은 40 → 80칸(이름표로는 성문만 잡혔다).
남은 잘못 20 = 이름 → 그림 14 · 은신처 5 · 잠긴 문 1.

**2차 — 「들어갈 수 없다」 한 줄은 건물 입구에(`place/lockedDoors.ts`, `locked-house-doors` 단계).** 전에는 이름표가 「…문」으로 끝나는 막힌 칸에 「문이 굳게 잠겨 있다. 들어갈 수 없는 집이다.」 를 세웠다.
구성기 칩셋에서 그 칸은 성문 기둥뿐이었고(위 절에서 걷어 냈다) 진짜 집 문은 36장 가운데 35장에서 말이 없었다. 이제 `buildingEntrances` 의 칸마다 — 그 칸에 이벤트가 없고 문이나 문 앞에 이동 이벤트가 없으면 — 세운다.
입구가 아닌 칸에 전에 선 것(`ev_locked_door_*`)은 걷어 낸다. 방으로 깔린 맵(`laidOf` · 실내 기후)은 건너뛴다. 대사는 「여기로는 들어갈 수 없다.」 — 키트가 적는 것은 «입구»뿐이라 집 문·동굴 아가리·천막·승강기 어디에서나 맞는 말이어야 한다(「집」「잠겨」를 쓰지 않는다).
같은 표: 잠긴 문 맞음 3 · 말없음 36 · 잘못 1 → 맞음 41 · 0 · 0. 구성기 바깥 맵 40장의 건물 입구 277개 모두가 답하고(성문 기둥 0), 버들항 마을은 3 → 7 · 항구 4 → 7 · 늪 마을 0 → 5. 방 29장은 기록이 없어도 0(방 맵에는 건물 키트의 입구 타일이 없다).
이름표로 걸어서 지나는 문을 가리던 `isWalkThroughDoorArt` 는 쓰는 곳이 없어져 지웠다. 그림: `~/claude-viz/stage-audit-pr2.html`.

**3차 — 이름표는 낱말로 · 그림이 없어 못 한 것은 적는다 · 한 줄은 조사 키에.**
- **이름표 맞추기(`src/project/labelWords.ts`).** 글자 포함(`label.includes(word)`)이 「책」으로 설원 「목책」 말뚝을, 「침대」로 「술통 받침대」를 잡았다. 두 가지 물음에 두 함수다.
  - **맵에 이미 있는 물건 찾기 = `labelHasWord`** — 이름표(괄호 속 설명은 빼고)에 그 낱말이 **온전한 낱말**로 있다. 이름표 안의 자리는 따지지 않는다: 버들항 손 도트 실내는 갈래가 뒤에 붙는다(「침대 초록」「2인 침대 빨강」「화분 고사리」「책장 1w」).
    바로 뒤에 자리 낱말(옆·곁·앞·뒤·위·밑·아래·안·속·밖 — 닫힌 문법 낱말)이 오면 그 낱말은 물건이 아니라 어디인지를 말한다(「침대 곁 탁자」는 탁자, 「사물함 앞 긴 의자」는 의자). 「+」「·」로 이은 물건은 따로 본다(「책상 + 위 선반」의 책상은 책상).
    쓰는 곳: `objectCells`(`judge/eventReach.ts` — 이벤트를 그 물건 곁에 앉힘) · `hideRankForLabel`(`project/chaserHiding.ts` — 은신처).
  - **맵에 새로 깔 그림 고르기 = `labelNames`** — 더 엄하게, **물건 이름이 그 낱말로 끝나야** 한다. 온전한 낱말만 보면 「서류 캐비닛」이 서류로, 부엉이 「편지 비행」이 편지로 깔렸다(꾸미는 말이 앞, 물건이 뒤).
    괄호 속 설명 · 「묶음 · 」 앞머리 · 끝의 번호·갈래(「A」「0,1」) · 영어 뒷설명(`with …`, `seen from …`)을 떼고 본다. 쓰는 곳: `singleTileObject`.
  - 겹낱말(「보물상자」「서랍장」「벽시계」)은 어느 쪽으로도 안 잡힌다 — 아무것도 안 하는 쪽을 고른다. 번들 칩셋 전체의 물건 이름표를 가구 낱말 34개로 잰 것: 글자 포함 1516 → 온전한 낱말 1273 → 끝 낱말 873.
    끝 낱말 하나로 둘 다 하던 판은 버들항 실내에서 침대·화분·책장 75종을 못 찾았다(202 → 127, 온전한 낱말은 184) — 그래서 나눴다.
- **이름 쪽(`eventReach.ts nameHits`).** 이름의 낱말 가운데 더 긴 낱말 안에 든 것은 버린다(「책상 서랍의 쪽지」 의 「책」은 책이 아니다). 작은 물건이 여럿이면 맨 뒤 것이 그 이벤트다(쪽지).
  이름과 이름표가 같은 겹낱말을 쓰면 그대로 맞는다(이름 토막 「보물상자」 ↔ 이름표 「보물상자」). 1칸 그림을 깔 때는 칩셋이 칸 역할을 적었으면 놓는 물건(prop·furniture·decor·detail)만 고른다.
- **그림이 없어 못 한 것(`src/project/artGap.ts recordArtGaps`).** 단계가 «이 칩셋에는 그 그림이 없다»며 지나갈 때 없는 그림 기록 하나를 남긴다(모양·가는 길은 아래 「없는 그림 기록은 하나」). 끝내기를 막지 않고, 같은 자리는 한 번만 적는다.
  `want` 낱말: `altar-seal`(seal-step-art — 제단 조각은 버들항 것뿐) · `cave-mouth`(cave-gates — 갱구 조각은 버들항 것뿐) · `hiding-furniture`(chaser-hiding — 칩셋에 옷장·사물함·침대·커튼 그림이 하나도 없을 때만. 그림은 있는데 이 맵에 놓이지 않은 방은 없는 그림이 아니라 적지 않는다: 출하 검사 `chaserMapsWithoutHiding` 이 조수에게 돌려준다) · `door-piece`(door-floor-transfers — 방인데 칩셋이 벽 문을 적어 두지 않음: 방 키트가 없는 구성기 방, 문 조각이 없는 마법 학교·고딕 저택) · `prop`(event-reach — 이름의 물건 1칸 그림이 없음, `wanted` 가 「서류 1칸 그림」).
- **「들어갈 수 없다」 한 줄은 조사 키에(`place/lockedDoors.ts`).** 출하 플레이어에서 본 것(`npm run qa:runtime -- --scenario locked-entrance`, 픽스처 `scripts/qa/runtime/locked-entrance-fixture.mts`): 막힌 문 칸의 접촉(playerTouch) 이벤트는 문 쪽으로 밀 때마다 대사창을 띄우고 조사 키에는 답하지 않았다 — 처음 지적이 «Enter/z 를 눌러도 반응이 없다» 였다.
  이제 조사(action) 이벤트다: 밀어도 조용하고, 문을 보면 「Z 조사 · 들어갈 수 없는 입구」 안내가 뜨고, 누르면 한 줄이 나온다. 문 칸마다 하나(넓은 문은 한 칸에만 세우면 다른 칸 앞에서 답하지 않는다), 문 앞에 걸어 가 설 수 없는 칸에는 세우지 않는다.
  세울 칸의 목록이 정본이라 다시 돌리면 접촉으로 세운 옛 줄은 조사 키로 바뀌고, 이제 들어갈 수 있게 된 문(문 앞에 이동 칸이 생김)의 줄은 걷힌다. 조수·사람이 고친 줄(대사 한 줄이 아닌 것 — 열쇠가 있으면 열리는 문)은 그대로 둔다. 조사 검사(`judge/examineLint.ts`)는 이 줄을 조수가 지은 조사로 세지 않는다.
- 상점 주인의 대사에서 「동굴에서」를 뺐다(`story/healingAccess.ts ensureSupplyShop`) — 싸움터가 설원·정거장이어도 서는 상인이다.

같은 표(G = 그림이 없어 못 했고 그렇게 적음, 1288칸): 한 일을 그림·이름표로 열어 본 칸 가운데 틀린 것 19 → 1(「책상 서랍의 쪽지」 를 한국 거리 잔디에 심은 칸의 「책 더미(탁상)」 — 낱말 표의 마지막 대안).
이름 → 그림: 깐 맵 16장(틀린 그림 14) → 4장(틀린 그림 1) · 못 깐 64장은 `prop: 서류` 로 적힘.
은신처: 고른 방 11곳(틀린 가구 5 — 술통 받침대·선반 기계·증기 기관) → 8곳(0 — 침대·옷장·책상). 숨을 가구가 없어 말없이 지나가던 방은 둘로 갈린다: 칩셋에 그 그림이 없는 9곳(사막 5 · 선사 4)은 적히고,
그림은 있는데 방에 놓이지 않은 16곳(버들항 집·여관·가게, 일본 가정집, 스팀펑크 여관·선술집·공방 …)은 출하 검사가 돌려준다. 표가 추격자를 못 세우던 가구 찬 방 8곳도 이제 잰다(25 → 33곳).
봉인 제단 66장 · 굴 입구 41장 · 방의 벽 문 25장: 말없이 지나감 → 전부 적힘(G). 잠긴 문: 구성기 바깥 맵 40장의 입구 칸 277 가운데 문 앞에 설 수 있는 276칸 모두 조사 키에 답하고, 부딪힘에 답하는 줄 0.
그림: `~/claude-viz/stage-audit-pr3.html`.

**없는 그림 기록은 하나 (2026-11-11, 4차).** 같은 날 기록이 두 모양으로 생겼다 — 끝맺음 단계의 `v2.art-gap` 기록 + 한국어 줄, 장소 테마(#4612)의 `[art-gap]` 줄. 장부가 둘을 따로 읽어야 했고 턴 기록에는 글만 남았다.
이제 `src/project/artGap.ts` 하나다(조수와 하네스의 장부가 함께 읽는 약속이라 `src/ai/v2` 밖에 둔다 — 다른 것을 끌어오지 않는다).

| 무엇 | 모양 |
|---|---|
| 기록 `ArtGap` | `theme?`(장소 테마 — 전투 배경·적) · `chipset?`(맵 칩셋 — 타일·기물) · `want`(빈칸 없는 영어 열쇠) · `wanted`(바란 그림 이름, 같은 것은 늘 같은 이름) · `where`(「장소 이름 x,y」) · `standIn`(대신 쓴 것, 그대로 뒀으면 `none`) · `by?`(적은 단계·빌더) · `note?` |
| 줄 `artGapLine(gap)` | `[art-gap] theme=… chipset=… want=… wanted=«…» where=«…» stand-in=«…» by=… note=«…»` — 아는 것만 적는다. `parseArtGap(line)` 이 같은 기록으로 되읽는다(대역을 꺾쇠 없이 줄 끝까지 적던 #4612 의 줄도 읽는다) |
| 적기 | 세션이 손에 있으면 `recordArtGaps(session, gaps)`. 결과만 돌려주는 빌더·조립은 결과의 `missingArt` 에 `artGapLine(gap)` 을 싣는다(도구 층이 세션으로 옮긴다) — 어느 쪽이든 같은 줄이 `session.missingArt` 에 한 번 남는다 |
| 읽기 | 턴 끝 요약 `v2.summary` 의 `data.artGaps`(`artGapsIn(session.missingArt)` — `turn/finishTurn.ts`) → 하네스 턴 기록의 `artGaps`(`wholeGameSession.mjs`) → 없는 그림 장부(`mapVqa/artGaps.ts reportOfArtGap`: 이름 = `wanted`, 칩셋·테마·대역 그대로). 최종 보고의 「그림·부품이 없어 못 한 것」은 `artGapText` 로 풀어 쓴다(「굴 입구 그림(사막 12,10)」) |

`want` 열쇠(지금 쓰는 것): 테마 `backdrop` · `foe` · `boss`, 칩셋 `altar-seal` · `cave-mouth` · `hiding-furniture` · `door-piece` · `prop`, 번들 `room-kind`(목적표 — 그 역할의 실내 종류가 번들에 없다, 테마 `세계/역할` + 칩셋). 새 열쇠는 그 일을 하는 쪽이 빈칸 없는 영어로 짓는다(방 종류가 없는 역할 · 그림 없는 장치 …).
단계마다 내던 `v2.art-gap` 기록은 없앴다(요약 한 번이 정본). 기록 모양이 아닌 `missingArt` 글(빌더의 «놓을 빈 자리가 없다», 그리기 카드 대기)은 종전대로 글로 남고 장부도 종전대로 읽는다.
장부가 결과 글에서 `missingArt` 목록을 꺼내던 식은 첫 `]` 에서 끊겼다 — `[art-gap]` 줄이 든 목록은 통째로 빠졌다(#4612 의 줄이 장부에 안 잡히던 까닭). 따옴표째로 건너게 고쳤다.

**문·계단·굴 입구도 적힌 것으로 · 그림 밑에 세우지 않는다 (2026-11-11, 5차).** 이름표의 「…문」「계단」「굴 입구」 글자로 읽던 네 자리를 칩셋이 적어 둔 것으로 바꿨다(`place/entrances.ts`).

| 읽는 것 | 적힌 곳 | 쓰는 자리 |
|---|---|---|
| 문 칸 `declaredDoorCells` | 건물 키트의 입구 칸 + 방 키트(`roomSpecOf`)의 문 기물(`kind: door · sidedoor`, 또는 쓰임 `travel` 인데 계단이 아닌 것 — 둥근 문·승강기·통로)의 맨 아래 칸 | 문 이름 이벤트를 문에 앉히기(`reachRepairs.repairEventReach` 1단계 · `clueObjects` 의 문) |
| 계단 칸 `declaredStairCells` | 방 키트의 계단 기물(`stairs: up · down`) + 칩셋 표면 계약의 계단(`src/project/tilesetSurface.ts` `stairs` — 번들 공통: 역할 `stairs` · 꼬리표 「계단」「stairs」「stair」, 제 꼬리표를 쓰는 조선은 선언에 적음) | 위·아래층 장소 잇기 자리(`pickTransferSpot` 2차례) |
| 굴 입구 | 건물 키트의 입구 칸 가운데 그 문의 이동 이벤트가 던전 맵(`mapRole: dungeon`)으로 가는 것 — 그 문 앞 칸(막으면 옆 칸) | 「…입구」 단계 앉히기(`stepArt.seatEntranceSteps`). 그런 문이 없을 때만 종전의 굴 그림(거목 밑동 굴 문·갱구) 안 걸을 수 있는 칸 |

- 이름표로 읽던 때: 문 이름 이벤트가 걸어서 지나는 문 10곳에 앉았다(에도 성문·무가 대문·산문, 사막 성문, 설원 목책 문 — 잠긴 문 줄과 같은 뿌리). 「계단」은 「지구라트(계단 신전)」「비상계단 아파트」「스탠드(계단식 관람석)」「계단탑 옥상」도 맞았다(일본 거리의 잇기 자리가 옥상 지붕 칸).
  구성기 칩셋의 굴 입구(얼음 동굴·선사 동굴·보물 동굴·피라미드 입구)는 막힌 문 칸이라 「…입구」 단계가 들어갈 «걸을 수 있는 그림 칸»이 없었다(그림이 있는 22장 모두 그대로).
- `eventReach.ts` 의 `doorArtCells` · `isDoorArtLabel` 과 문 아닌 낱말 목록(`NOT_DOOR_ART`), `transferSpot.ts` 의 `STAIRS_ART` · `NOT_STAIRS_ART` 는 지웠다.
- 문 이름 이벤트인데 그 맵에 적힌 문 칸이 하나도 없으면 없는 그림 기록(`door-piece`, by `event-reach`)을 남기고 닿는 빈 바닥으로만 옮긴다 — 조선 실내의 「in exit door」 처럼 그림은 있는데 키트가 문으로 적지 않은 곳이 여기에 잡힌다.
- **그림 밑에 세우지 않는다**: 닿지 못하던 이벤트를 «가까운 닿는 빈 바닥»으로 옮길 때(`repairEventReach` 3단계) 위에 그림이 덮인 걸을 수 있는 칸(지붕 끝·차양·나무 수관·마차 밑)은 맨 뒤로 민다 — 거기 선 이벤트는 그림에 가려 안 보였다.

같은 표(1447칸 — 문 이름 이벤트 · 위·아래층 잇기 줄을 더함): 잘못 11 → 0. 문 이름 이벤트: 맞음 2 · 성문에 앉음 10 · 안 앉음 72 → 적힌 문에 앉음 40 · 안 앉음 44(적힌 문이 없는 맵).
위·아래층 잇기: 맞음 2 · 지붕 칸 1 → 맞음 3(해적선의 배 계단이 꼬리표로 잡힘) · 0. 「…입구」 단계: 앉음 2(버들항 거목 굴) · 그대로 22 → 던전으로 가는 문 앞 9 + 버들항 2 · 그대로 13.
같은 상황 앞/뒤(굴 입구 여섯 — 얼음 동굴 · 선사 동굴 셋 · 보물 동굴 · 피라미드 입구에 던전 이동 이벤트를 걸고 단계를 5~9걸음 밖에 심음): 앉음 0/6 → 6/6.
그림 밑 칸: 다섯 테마(폐허·마법 학교·일본 도시·설원·해적)에서 옮긴 자리가 덮인 칸이던 것 14 → 4(남은 4는 바닥 덧그림 — 웅덩이·줄눈).
그림: `~/claude-viz/stage-audit-pr5.html`.
알려진 한계: 계단인데 굽기가 꼬리표를 안 단 그림은 못 읽는다 — 버들항 「탑 12칸 계단 링」「흙집+바깥 계단」, 마법 학교 「남쪽 계단」(굽기 쪽 일). 한국 캠퍼스의 관람석 12칸은 꼬리표가 「계단」이라 계단으로 읽힌다.

**출하 검사 「입구 그림 옆 맨바닥」도 적힌 입구만 (2026-11-12, 6차).** 명세 은행(저장된 Terra 판을 모델 없이 다시 지음)에서 `entrance-off-art` 출하 차단 다섯 건이 모두 입구가 아닌 그림이었다:
fun-w3 · jrpg-w1 「얼어붙은 호수」의 이야기 이벤트와 길 끝 출구 옆 「어린 가문비(눈 덮임)」, jrpg-w3 「잠든 태양의 피라미드」 서쪽 길 끝 출구 세 칸 옆 「무너진 아치 문」 조각.
검사(`judge/discoverability.ts offArtEntrances`)가 입구 그림을 `src/project/staging/doorCells.ts isDoorArtCell` — 이름표·꼬리표에 「문」「구멍」「입구」「계단」「gate」 … 글자가 든 타일 — 로 읽었기 때문이다.
「가**문**비」, 「얼음 **구멍**·여울(열린 물)」, 「사암 성벽(가로, 활 **구멍**)」, 그리고 설명에 「양개문」「화물 문」이 든 건물의 **모든 칸**이 입구 그림이었다(열일곱 칩셋에서 글자로만 입구인 타일 6,798개 · 적힌 것과 겹치는 타일 988개).
같은 판정을 쓰는 출하 기본값(`story/shipObjectiveDefaults.ts moveEntrancesOntoArt`)은 그런 이벤트를 그 그림 칸으로 옮긴다 — 길 끝 출구가 나무 위로 간다.

- 이제 입구 그림은 `place/entrances.ts entranceArtCells(project, map)` 하나다: 건물 키트의 입구 그림 칸 · 방 키트의 문·계단 기물(`kind door · sidedoor`, 쓰임 `travel`, `stairs`) · 표면 계약의 계단. 검사와 출하 기본값이 같이 바뀐다(기본값은 검사 결과를 읽는다).
- 표의 새 줄 `entrance-off-art`: 맵마다 투명 출입 이벤트를 가) 적힌 입구 그림 곁, 나) 글자로만 입구인 그림 곁(적힌 입구에서 세 칸 넘게 떨어진 곳)에 심고 검사를 돌린다. `OFFART_IMPL=<옛 discoverability.ts>` 로 옛 검사를 같은 심기로 잰다.
  86장: 나) 짚음 153/153 → 0/153 · 가) 짚음 135/136 → 135/136(그대로). 줄 판정 잘못 44 · 맞음 12 → 잘못 0 · 맞음 55 · 안 함 1. 다른 줄 1458칸은 그대로.
- 은행 전/후(`specBank.mts ab`, 49판): 게임 열 판의 출하 차단 — 옛 검사·main 빌더 13(`entrance-off-art` 5: fun-w3 1 · jrpg-w1 1 · jrpg-w3 3) → 새 검사·이 빌더 8(그 세 판은 0).
  은행의 자는 늘 지금 폴더의 것이라 표의 「출하 차단」 칸은 8 → 8 로 찍힌다 — 옛 검사는 옛 `shipChecks` 사본으로 main 빌더 결과에 따로 쟀다.
  빌더 쪽에서 바뀐 칸: 출구가 길 위 40/43 → 42/43 · 가장자리 출구가 길 폭 전체 37/43 → 40/43 · 끝맺음 관문이 짚은 문제 192 → 184 — 옛 출하 기본값이 길 끝 출구를 나무 쪽으로 옮겨 길에서 벗어나게 하던 것이 없어졌다. 그림: `~/claude-viz/stage-audit-pr6.html`.
- 알려진 한계(짚지 않게 된 진짜 입구 — 칩셋이 적지 않은 것): 버들항 숲 던전의 「거목(밑동 굴 문)」, 조선 실내의 「in doorway · in exit door」와 성문·대문, 마법 학교·고딕 저택의 문 그림,
  한국 도시의 「스크린도어」(쓰임이 `block`)·「전동차 양문형 출입문」. 키트가 입구(구조 키트 `entrance` 부품)나 문(방 키트 `kind door` · 쓰임 `travel`)으로 적으면 이 검사가 읽는다(굽기·빌더 쪽 일).
- `isDoorArtCell`(글자 읽기)은 그대로 남아 있다 — 쓰는 곳: `create_transfer_pair` 의 문 칸 맞추기(`editor/tools/eventTools.ts`), `handInteriorTools` · `dungeonLinkTools`, 런타임 문 소리(`player/playSceneDoorway.ts`), 장면 검사(`scenePolishLint`), `place/placementRules.ts` 의 맨땅 던전 입구 판정. 같은 뿌리지만 이 PR 은 출하 검사만 바꿨다.

**자리 낱말도 칸의 구조와 적힌 것으로 (2026-11-12, 7차).** 자리 고르기(`place/where.ts resolveWhere` — 사람·사건·물건·옮기기가 같이 쓴다)가 벽·계단·앉는 가구·창을 이름표의 글자로 읽고 있었다
(`cells.ts` 의 `WALL_LABEL /벽|wall/` · `STAIR_LABEL` · `SEAT_LABEL` · `WINDOW_LABEL`), 「X 옆」의 X 는 이름표에 그 글자가 들었는지로 찾았다.

| 읽는 것 | 전 | 지금 |
|---|---|---|
| 벽(「한쪽」「구석」「북쪽 벽」) | 물건 없이 막힌 칸, 또는 물건이 있어도 바닥층 이름표에 「벽」 | 물건 없이 막힌 칸 · 바닥층만으로 막힌 칸(`cells.ts groundBlocks` — 벽면에 건 그림·창) · 건물 그림 칸(굽기가 건물·벽·지붕이라 적은 타일 + 입구를 적어 둔 구조 키트) |
| 계단 곁 피하기 | 윗층 이름표에 「계단」「사다리」 | `placeMarks().stairs` — 방 키트 계단 기물 + 표면 계약의 계단(어느 층이든) |
| 앉는 가구 곁 피하기 | 이름표에 「의자」「탁자」 … 글자 | `placeMarks().seats` — 방 키트가 앉는 것이라 적은 기물(쓰임 `sit`) + 이름이 의자·탁자인 것(온전한 낱말) |
| 창(「창가」) | 이름표에 「창문」「창틀」「유리창」 | `placeMarks().windows` — 방 키트의 창 기물(갈래 `window` · 벽걸이인데 id 가 window) + 이름이 「…창」으로 끝나는 것 + 굽기가 창이라 적은 벽 타일. 창 바로 밑이 가구면 옆 줄 |
| 「X 옆」의 X | 이름표에 그 글자 | 온전한 낱말(`labelHasWord`). 길·문·계단은 적힌 칸으로: 「길 옆」 = 표면 계약의 길 칸 곁(길가), 「문 옆」 = 건물 입구·방 키트 문과 그 앞 칸, 「계단 옆」 = 적힌 계단 |

- 글자로 읽던 때: 「벽돌 포장」 위의 분수·노점·벤치가 벽이어서 스팀펑크 거리·서울 골목의 「한쪽」「구석」이 광장 한가운데였고, 「… 바닥 · 벽 밑 그늘」 위의 사물함이 벽이어서 교실의 「구석」이 가구 사이였다.
  같은 글자 읽기로 실내 사람 자리 비용(`personSpot.ts`)은 벽 밑 그늘 바닥 위의 가구를 «벽에 건 그림»으로 보고 그 가구의 하나뿐인 앞 칸에 사람을 세웠다.
  「나무 옆」 = 「회칠 벽(나무 격자 창)」, 「문 옆」 = 걸어서 지나는 성문·문루, 「책 옆」 = 설원 목책, 「침대 옆」 = 「술통 받침대」, 「사다리꼴 지붕」 = 계단, 「정류장 지붕(기둥 + 벤치)」 = 의자.
  「창가」는 창을 못 찾으면 아무 벽 앞에 서고도 「창가」로 보고했다(창 없는 무덤 · 오아시스 물가).
- 창이 없는 맵의 「창가」는 벽 앞에 두되 `fallback` 과 영어 한 줄을 돌려준다 — `move_event` 는 그 낱말을 거절한다.
- 건물 벽 앞에 설 때 드나드는 문 앞 두 칸과 바깥 맵의 가장자리 칸은 피한다.
- 문이 길로 바로 열리는 거리의 「문 옆」은 건물 벽 바로 밑 길 칸(문 앞 칸의 옆)이다 — 바깥 사람의 길 값(8) 때문에 문에서 세 칸 떨어진 집 사이 틈에 섰다(사막 바자르). 벽 밑 길 칸만 그 값을 던다.
- 앞을 막는 의자 치우기(`reachRepairs.clearTargetFronts`)의 앉는 가구도 온전한 낱말로 — 「전차 정류장 지붕(기둥 + 벤치)」 은 치울 의자가 아니다.
- `cells.ts` 의 네 정규식은 지웠다.

자리 낱말 × 테마 표(`scripts/qa/assistant-v2/whereMatrix.mts`, 86장 × 낱말 30 = 2,580줄 — 조수가 실제로 쓴 꼴에서 고른 낱말, 판정은 칩셋이 적어 둔 것으로 따로):
말대로 769 · 다른 칸 241 · 있는데 못 찾음 62 · 기본 자리로 감 166 → 말대로 1,010 · 다른 칸 13 · 못 찾음 6 · 기본 자리 46. 「창가」 다른 칸 116 → 0, 「문 옆」 27 → 0, 「길 옆」 22 → 1, 「나무 옆」 20 → 0.
가구의 하나뿐인 앞 칸에 선 것 155 → 143. 옛 구현을 같은 판정으로 재려면 `WHERE_IMPL=<옛 where.ts>`.
알려진 한계: 겹낱말 이름(「느티나무」「벚나무」)은 「나무 옆」으로 못 찾는다(기본 자리 + 못 찾았다는 한 줄). 바깥에서 물·절벽도 벽으로 읽는다(전과 같다). `story/examineSpot.ts` 의 `WALL_LABEL` 과 `personSpot.ts` 의 양탄자 이름표는 그대로다.
저장된 판의 자리 낱말(`whereMatrix.mts <outDir> --bank <명세 은행 결과 폴더>`, 2026-11-12): 명세 은행 재생은 모델이 낱말과 같이 준 칸(`at`)을 그대로 써서 낱말 풀이를 거의 안 거친다
(자리 낱말이 든 놓기 호출 107건 가운데 62건 — 그래서 7차의 은행 전/후는 845 이벤트가 모두 같은 칸이었다). 이 모드는 저장된 판(Terra — 이력)의 놓기 호출 104건을 그 판의 다 지은 맵에서 **낱말만으로** 다시 푼다 —
고른 칸·기본 자리로 감·계단 곁·앉는 가구 곁을 적으니 두 구현을 `WHERE_IMPL` 로 대조한다. 7차 전 → 뒤: 맵에 닿은 93건 가운데 다른 칸 6건, 기본 자리로 감 29 → 26
(설원 마을·장터의 「한쪽」이 «시작 근처» → 건물 벽 앞, 「동쪽 길 옆」이 «시작 근처» → 길가). 말대로인지는 판정하지 않는다(낱말이 자유롭다).
그림: `~/claude-viz/stage-audit-pr7.html`.

**문 그림 읽기도 적힌 입구로 — 맵 잇기·층 이동·갱구 (2026-11-12, 8차).** 「이 칸이 문·계단 그림인가」를 묻는 도구 셋이 아직 이름표 낱말 읽기(`project/staging/doorCells.ts isDoorArtCell`)를 쓰고 있었다:
`create_transfer_pair`(문 그림 바로 아래의 걷는 칸을 주면 트리거를 그 그림 칸으로 올린다 · 그림 덩어리에서 착지 옆 칸을 문 칸으로 쓴다), 실내 층 이동 올리기·착지 당기기(`handInteriorTools`), 갱구 찍기(`dungeonLinkTools.caveMouth` — 이미 문 그림이 있으면 안 찍는다).

- 재 본 것(`scripts/qa/assistant-v2/doorArtMatrix.mts` — 문 그림 읽기 × 테마 표, 86장): 낱말로만 문인 그림(「가문비」「성벽(활 구멍)」「아치 문루」, 설명에 「양개문」이 든 건물의 벽 칸) 바로 밑의 걷는 칸이 663칸.
  그 칸에 출입구를 이으면(심은 99건) 90건은 트리거가 막힌 그림 칸으로 올라갔다 — 설원 마을·호수에서는 길 끝 출구가 가문비 위에 서서, 나무에 부딪혀야 맵을 나간다. 적힌 입구 밑은 135/136건이 문으로 올라갔다(그대로).
- 지금: 세 도구가 `place/entrances.ts isEntranceArt` 를 읽는다 — 건물 키트의 입구 부품 · 방 키트의 문·계단 기물 · 표면 계약의 계단, 그리고 **표면 계약의 낱장 문**(`tilesetSurface().doors`).
  낱장 문 = 굽기가 문이라 적은 타일(역할 `door` · 꼬리표 `door`/`문` — 버들항 「집 문」, 성채 「오크 문」, 고딕 「북벽 문」, 「전동차 출입문」). 건물 역할 타일과 입구를 적어 둔 키트의 나머지 그림은 꼬리표가 문이어도 뺀다(「목책 문」「에어록 모듈」은 통째로 문이 아니다 — 그 키트가 문 칸을 적는다).
  다른 꼬리표를 쓰는 번들만 `SURFACES` 에 `doors` 를 적는다(마법 학교: `출입구`·`입구` 포함 · jp_city: `door` 만 — 「오시이레」의 `문` 꼬리표는 벽장이다).
- 아무것도 적지 않은 칩셋(올린 시트 — 표면 선언·입구 키트·방 키트가 없다)만 이름표 낱말로 읽는다.
- 같은 읽기를 쓰는 출하 검사 「입구 그림 옆 맨바닥」(6차)도 이제 낱장 문을 본다.
- 표 전/후: 막힌 낱말 그림 위로 올라간 트리거 90/99 → 0/99 · 적힌 입구 135/136 → 135/136 · 줄 판정 wrong 37 · ok 14 · none 1 · n/a 34 → wrong 0 · ok 51 · none 1 · n/a 34.
  none 1 = jp_city 가정집의 「양실 문」 밑 칸 하나(끝점 풀이가 다른 칸으로 옮긴다 — 전에도 같았다).
- 손 도트 실내에서 낱말로만 문이던 타일 367칸(이름 101가지 — 「증기 구멍」「서고 사다리」「포문」「관중석 돌 계단」「심연」): 층 이동 올리기가 이제 이것들 위로 트리거를 올리지 않는다. 방 키트가 드나드는 것이라 적은 「순간이동 진」은 새로 읽힌다.
- 알려진 한계(키트가 적지 않은 진짜 입구 — 트리거가 문 앞 칸에 남는다): 버들항 숲 던전 「거목(밑동 굴 문)」, 조선 성문·궁문·대문, sf_station 「승강기 문」(건물 역할), 걸어서 지나는 문루·성문.
  `scenePolishLint` 와 `placementRules`(제 낱말 목록 `GATE_ART`·`LOOSE_PROP`)·런타임 `playSceneDoorway` 는 아직 낱말로 읽는다.
그림: `~/claude-viz/stage-audit-pr8.html`.

**문 폭은 키트가 적어 둔 입구 열까지 (2026-11-12, 9차 — `src/project/mapDoorKinds.ts`, 런타임과 같이 쓰는 추론).** 맵 잇기 도구는 이동 문을 놓은 뒤 문 그림을 `map.doors` 에 적고(`recordDoorForGate`)
문이 두 칸 이상이면 이동 발판을 문 폭만큼 복제한다(`widenDoorTriggers`). 그 폭을 정하는 `inferMapDoor` 가 **같은 이름표 줄기의 옆 칸**으로 문을 넓혔는데, 건물 한 채는 키트 한 덩이라
모든 칸의 이름표가 같다(「회관 선술집(폭 6, 두 층 높이, 양개문·걸이 간판·등) (c,r)」). 그래서 문이 벽·창까지 4칸으로 적혀 벽이 문짝처럼 열리고, 막힌 벽 칸마다 부딪힘 이동이 복제됐다
(명세 은행 fun-w3 「눈보라 마을」 선술집 · jrpg-w1 「서리울 마을」 긴집의 `ev_gate_…_r2`·`_r3`). 4×4 이하이고 이름에 「문」이 든 키트는 통째로 문 키트로 읽혀(`placedDoorKit`) 「통나무 집(폭 4, 푸른 덧문)」 한 채가 두 짝 문으로 열렸다.

- 규칙(낱말 목록 없음): **입구 부품이 막힌 그림(문 칸)인 건물 키트**에서는 입구 칸과 그 바로 윗줄 밖의 그림 타일을 문 그림으로 읽지 않는다(`kitWallTiles`). 그런 키트는 통째 문 키트로도 읽지 않는다.
  그대로 두는 것: 입구가 걷는 칸인 키트(몬스터 수집 실내의 문턱 · 조선의 걸어 지나는 대문 — 문 그림이 그 칸 둘레다), 문 그 자체인 키트(입구 열이 폭 전체인 「문 · 격자문」 2×3 · 두 줄짜리 「승강기 문」 2×2),
  입구 칸과 같은 그림(가로로 되풀이되는 셔터 한 장).
- 재 본 것(`scripts/qa/assistant-v2/doorWidthKits.mts` — 문 폭 × 건물 키트 표, 입구를 적어 둔 키트 부품 1,334개를 하나씩 빈 바닥에 찍는다): 문이 적힌 폭보다 넓게 읽힌 건물 키트 40 → 3 · 적힌 폭 그대로 200 → 237 · 문이 사라진 키트 0.
  입구 옆 막힌 벽 칸이 문으로 읽힌 수(버들항 블록 키트의 이웃집 「집 문」 낱장 빼고) 278 → 8. 바뀐 키트 41개: sf_station 13 · 전국·에도 9 · 설원 6 · jp_city 4 · 스팀펑크 4 · 해적 3 · 하늘섬 1 · 황무지 1.
  넓게 남는 셋은 sf_station 「화물 에어록」「화물 격납고」「드론 차고」 — 셔터를 같은 타일 한 장으로 세 칸에 그렸고 키트는 가운데 칸만 적었다(같은 그림 = 같은 문이라 3칸, 전에는 벽 한 칸을 더해 4칸).
- 런타임 닿는 범위(저장된 26판 — 은행 10 · r1 12 · r1h 4, 맵 143장, 다른 맵으로 가는 이동 이벤트 460개): `map.doors` 가 덮은 것 29, 안 덮은 것 431 — 그 431칸에서 런타임이 추론하는 문(`playSceneDoors.sceneMapDoors` · `doorEntries`)이 달라진 칸 0, 문 입구 36 → 36.
  이미 적힌 넓은 문 7개(6판, 벽 칸 복제 발판 17개)는 저장된 대로 남는다 — 이 변경은 새로 잇는 문에만 닿는다.
- 알려진 한계(키트가 문보다 좁게 적은 것 — 문 그림은 두 칸인데 입구 부품은 한 칸): 설원 「헛간」, 해적 「항구 창고」, sf_station 「대형 주거 모듈」「데이터 센터」「대형 거주 돔」「반응로 건물」. 문 종류는 여전히 이름표 낱말로 정한다(해적 「통나무 오두막(…shuttered windows)」의 널문이 셔터로 읽힌다).
그림: `~/claude-viz/stage-audit-pr9.html`.

**바깥 맵끼리는 집 문으로 잇지 않는다(`pickTransferSpot` 의 `buildingDoor`).** 가장자리가 모두 막힌 바깥 맵끼리(세계 열 벌 35개 연결 가운데 3개 — 요새 ↔ 난파선 암초, 비공정 부두 ↔ 섬 사슬, 섬 사슬 ↔ 신전 섬)는
`linkChild` 의 마지막 차례에서 `pickTransferSpot` 을 탄다. 건물 입구가 보이게 되자 그 자리가 집 문이 될 수 있었다 — 집에 들어갔는데 다른 바깥 맵으로 나오는 것은 맨바닥 이동 칸보다 나쁘다(감독 결정 2026-11-11).
그래서 건물 입구는 **건너편이 방일 때만** 준다: 부르는 쪽이 `buildingDoor: true | false` 로 말하고, 안 주면 건너편 맵(`otherName`)이 방이라고 적혀 있을 때만(실내 기후 · 방 키트의 천장 띠) — 모르면 주지 않는다.
구성기로 지은 방은 맵에 방이라고 적힌 것이 없어 기본값으로는 집 문을 못 받는다 — 부르는 쪽이 `buildingDoor: true` 를 줘야 한다(빌더가 집 문 목록을 돌려준 부모 맵은 이 함수를 타지 않는다).

**알려진 한계.** 마법 학교·고딕 저택 칩셋은 문을 키트로 적지 않아(구조 키트에 entrance 부품 없음, 방 키트 물건 0개) 잇기 자리가 그 실내의 문 그림을 고르지 못한다 — 이름표로 읽던 때는 골랐다(2장). 그 방의 바닥 한가운데 이동 칸은 `door piece` 로 적힌다(3차).
계단은 5차에서 적힌 것으로 바꿨다(위).

## 필드 안내는 끈 채로 출하한다 — 화살표·머리 위 표식·목표 꼬리 없이 목표 문장만 (2026-11-12)

**본 것.** Haiku 가 지은 `r1w-fun`(「불씨를 되찾아서」)을 오너가 직접 해 보고: 「이거는 게임으로서의 가치가 하나도 없다. 화살표로 방향 다 설명하는 것도 열받고 …」.
화면에는 목표 창 「주술사의 오두막에 가서 조상의 숫자를 받아 오자 (주술사의 오두막 입구: 서쪽 → 주술사)」, 주인공 곁 금빛 화살표, 대상 NPC·문 위의 ▼ 가 늘 떠 있었다.
「데모 과잉 친절 금지 — 화살표·뻔한 힌트 최소화」(2026-10-30)는 손으로 만든 데모에만 지켜졌고, v2 가 지은 게임은 안내를 한 번도 끄지 않았다.

**어디서 켜지나.** 켜는 코드는 없다 — 런타임이 `system.fieldGuides` 가 없으면 켠 것으로 본다(`playSceneFieldStaging.updateFieldStaging`). 꼬리는 `judge/objectiveWhere.withWhere` 가 목표 글 끝에 붙인다
(`planObjective` · 끝맺음 「목표 길 안내」 `refreshObjectiveRoutes` · `guideTexts`). 끄는 스위치는 이미 있었다: `system.fieldGuides: "off"`(마왕 편의점 2026-10-30, 자료집 「필드 안내 표시」 · `set_project_settings{fieldGuides}`).
v2 가 그 스위치를 쓰지 않았고, 스위치는 그림(빛무리·화살표·▼)만 끄고 목표 글의 꼬리는 그대로 두었다.

**고친 것.**
- **v2 출하 기본값(`story/shipObjectiveDefaults.quietFieldGuides` ← `applyShipDefaults`, 끝맺음 `ship-defaults`).** 게임 하나를 짓는 턴의 끝맺음에서 `system.fieldGuides` 가 비어 있으면 `"off"` 로 둔다. 이미 고른 값(`"on"` · `"off"`)은 두고, 다시 돌려도 같다.
- **끄면 목표 글도 문장만(런타임).** `player/objectiveTarget.objectiveSentence` — 맨 끝 괄호의 마디가 모두 길 안내 꼴(「<곳> 입구: 자리」 · 「→」 로 이은 길 · 이 게임의 맵·이벤트 이름 · 「무엇: 자리」 · 방위 한 낱말)일 때 그 괄호를 뗀다.
  저자가 쓴 괄호(「(0/3)」「(세 개)」)는 둔다. 목표 창 · 가운데 목표 카드(`playSceneZoneFeedback` → `objectiveShown`) · ESC 메뉴 첫 화면의 「현재 목표」(`playerStatusMenu`)가 같은 글을 보인다. 켜져 있으면 종전대로 지금 맵에서 읽는 꼬리(`objectiveTextOnMap`).
- **데이터는 그대로.** 목표 명령의 글(꼬리 포함)과 대상(`fields.targetMapId`·`targetEventId`)은 건드리지 않는다 — 끄는 것은 그리기뿐이다. 그래서 자동 플레이 · 따라 걷는 자(`objectiveFollowProbe`) · 출하 검사 `objective-missing`(꼬리가 있어야 통과)이 그대로 돌고,
  켜면(아래) 화살표·표식·꼬리가 그 자리에서 돌아온다. 꼬리를 쓰는 쪽(`withWhere`)을 끈 채로 안 쓰게 하면 켰을 때 붙일 꼬리가 없고, 대상이 없는 목표(추리 모듈)의 표시도 글에서 찾을 것이 없어진다.
- **켜는 스위치.** `"on"` 이 저장되는 값이 됐다(`SystemRecords.fieldGuides: "off" | "arrows" | "on"`) — 전에는 켜기가 «칸을 지운다» 였는데, 그러면 사용자가 켜 달라고 한 게임을 다음 끝맺음이 다시 끈다.
  `set_project_settings{fieldGuides:"on"}` 과 자료집 「필드 안내 표시 → 켜기」 가 `"on"` 을 적는다. 그리기는 생략과 같다(손으로 만든 게임은 종전 그대로 켜져 있다).
  도구 설명(한국어 원문 `projectTools.ts` · 모델이 읽는 영어 `toolTextEn.ts`): «조수가 지은 게임은 끄기로 출하된다 … on = 사용자가 길 안내 화살표·표식을 달라고 했을 때만».
- 런타임 기능은 지우지 않았다. 새 관문·검사·요청 낱말 목록 없음. QA 상태에 `examineMarkers`(머리 위 ▼ 가 뜬 이벤트 id)를 더했다(`playSceneTestHooks`).

**확인 — 같은 저장본, 같은 자리(출하 플레이어, 모델 없음).** `scripts/qa/runtime/whole-game-field-guides.scenario.mjs`(`--whole-game <project 폴더>`, 자리는 `GUIDE_SPOTS`): `r1w-fun` 저장본 그대로(전) / `system.fieldGuides` 만 `"off"` 로 바꾼 사본(후).

| 자리 | 전 — 목표 창 · 곁 화살표 · 빛무리 · ▼ | 후 |
|---|---|---|
| 시작 (부족 마을 19,35) | 「부족 마을 촌장의 오두막에서 촌장을 찾아가자 (촌장의 오두막 입구: 이 맵 가운데 · 남쪽에서 들어간다 → 촌장)」 · 화살표 · 문 1 · ▼ 1 | 「부족 마을 촌장의 오두막에서 촌장을 찾아가자」 · 없음 · 0 · 0 |
| 촌장과 이야기한 뒤 (촌장의 오두막) | 「… 받아 오자 (부족 마을 입구: 이 맵 남쪽 끝 가운데 → 부족 마을에서 서쪽 → 주술사의 오두막 · 주술사)」 · 문 1 · ▼ 2 | 「주술사의 오두막에 가서 조상의 숫자를 받아 오자」 · 0 · 0 |
| 부족 마을 (11,18) | 「… 받아 오자 (주술사의 오두막 입구: 서쪽 → 주술사)」 · 문 1 · ▼ 1 | 같은 문장만 · 0 · 0 |
| 주술사의 오두막 (5,8) | 「… 받아 오자 (주술사)」 · 주술사 1 · ▼ 1 | 같은 문장만 · 0 · 0 |

그림 `~/claude-viz/av2-guides-off.html`. 이 게임이 엔딩까지 못 가는 까닭(주술사 번호 자물쇠 · 곁 퀘스트 페이지)은 이 변경이 고치지 않는다 — 아래 「길을 따라갈 수 없는 경로」(다음 PR).

**알려 둘 것.** 안내를 끄면 이야기에 필요한 이벤트가 화면에서 보여야 한다 — 그림 없는 조사 이벤트는 가까이 갈 때 한 번 뜨는 반짝임(`nearSparkle`)만 남는다(끄기 전에는 ▼ 가 대신 알렸다).
은행의 Terra 판 `jrpg-x1` 은 모델이 묻지도 않은 `fieldGuides:"on"` 을 보냈다(저장된 판 60여 개 가운데 하나) — 그때는 «칸 지우기» 라 아무 일도 없었고, 그 명세를 재생하면 이제 켜진 채로 남는다. 도구 설명을 위처럼 고친 까닭이다.

시험 `test/aiV2FieldGuidesDefault.test.ts`(출하 기본값 · 켜기 지키기 · 저장→재로드 · 꼬리 꼴마다 · 저자 괄호).

## 목표가 대상을 들고 다닌다 · 잠긴 길목이면 여는 이벤트를 가리킨다 (2026-11-12)

**본 것(따라 걷는 자, 아래 절의 「남은 것」 2·3).** 1칸 누르기로도 못 닿는 14순간이 둘로 갈렸다.
- **엉뚱한 대상 8** — 표시가 목표 **글의 이름**으로 대상을 찾았다. r1-farm 「보리」 가 둘(말만 하는 쪽에 섰다), r1-fantasy 「광산 수호자」 는 잠긴 말 이벤트이고 싸움은 7칸 옆 이름 없는 보스,
  fun-x1 은 글에 이름이 없는 단계 둘.
- **표시 없음 6** — 목표는 「(황금 천막 시장 입구: …)」 인데 그 길목이 나디아·아말과 이야기해야 열렸다(r1-fun 3순간, jrpg-x1 3순간). 닫힌 길목(조건 없는 페이지 = 잠김 글)에는 표시가 안 붙는다.

**고친 것 ① — 목표 명령이 대상 이벤트를 든다.** `objectiveCommand(message, target?)` 가 `fields.targetMapId`·`targetEventId` 로 싣는다(객체 하나로는 못 싣는다 — 명령 `fields` 는 글자열·숫자·불리언만).
런타임 쪽 모양(세션 → 저장 칸 → 체크포인트 → 표시, 글 찾기는 대비)은 `runtime-sessions.md` 「목표가 가리키는 이벤트」.
- 묶는 곳은 끝맺음 「목표 길 안내」(`refreshObjectiveRoutes`) 한 군데다 — 문·맵·이벤트가 다 선 뒤라 id 가 바뀌지 않는다. 다시 돌려도 같다.
- **무엇에 묶나:** 단계 목표(글이 다음 청사진 단계의 목표 줄 `stepGoal` 인 것 — `stepObjectives` 가 건 것. 2026-11-12 전에 지은 게임은 `action` 그대로였고 그것도 알아본다. 시작 페이지면 첫 단계·`playerGoal`)에 **다음 단계를 넘기는 이벤트**.
  그 이벤트는 `step.built`(build_blueprint_path 가 적은 `{ mapId, eventId }`, #4639)가 있고 그 이벤트가 아직 있으면 그것, 없으면(옛 저장본·맵을 다시 지음) 이름·id.
  대상이 전투 승리 스위치에 잠겨 있으면 그 스위치를 켜는 **전투 이벤트**(이름이 없어도 — 글은 이름이 있어야 고쳐 쓰지만 대상은 id 다).
- **무엇에 안 묶나:** 다음 단계와 다른 것을 말하는 목표(용의자 목표, 곁 일) — 글과 표시가 갈린다. 같은 이벤트가 여러 단계를 맡으면 어느 페이지의 목표인지 몰라 안 묶는다.
  건 쪽이 이미 적어 둔 대상(`planObjective({ target })` — `fillStaleObjectives` 의 「찾아가자」)은 두고, 그 이벤트가 없어졌으면 뗀다.
- 낱말 목록·게임별 분기 없음. 새 관문 없음.

**고친 것 ② — 가는 길의 출구가 잠겨 있으면 표시는 잠금을 푸는 이벤트에 선다(런타임).** `objectiveTarget.routeUnlockers`: 맵 경로의 어느 출구가 아직 안 채워진 스위치·아이템을 조건으로 걸면,
그것을 **지금** 줄 수 있는 이벤트(이 맵이면 그 이벤트, 다른 맵이면 그리로 가는 문, 주는 페이지가 또 잠겼으면 네 겹까지 거슬러). 줄 이벤트가 없으면 닫힌 출구.
- 왜 목표 글(`stepObjectives`)에 이름을 못 박지 않았나: r1-fun 의 길목은 나디아와 아말 **둘 다** 필요하고 순서가 자유다 — 빌더는 그 판에서 누가 남았는지 모른다.
  런타임은 지금 스위치·소지품을 안다. 닫힌 길목에 다가가면 그 문의 잠김 글이 이미 누구를 만나야 하는지 말한다.

**수치 — 저장된 16판 · 순간 162 · 출발 4,081(모델 없음, `objectiveFollowProbe`, 그림은 안 본 수치).** «후» 는 저장본에 끝맺음 「목표 길 안내」 만 지금 코드로 다시 돌린 것(`--refresh`).

| 누르기 | 전(#4641) | 런타임만(잠긴 길목) | 후(대상 묶음까지) |
|---|---|---|---|
| 1칸 | 148/162 · 3,720/4,081 (91%) | 154/162 · 3,877/4,081 (95%) | **159/162 · 4,004/4,081 (98%)** |
| 4칸 | 80/162 · 2,204/4,081 (54%) | 85/162 · 2,331/4,081 (57%) | 85/162 · 2,370/4,081 (58%) |
| 8칸 | 56/162 · 1,723/4,081 (42%) | 59/162 · 1,830/4,081 (45%) | 59/162 · 1,854/4,081 (45%) |

1칸 누르기에서 못 닿은 순간: 엉뚱한 대상 8 → 3, 표시 없음 6 → 0. r1-farm 6/7 → 7/7, r1-fantasy 9/11 → 11/11, fun-x1 11/13 → 13/13, r1-fun 5/8 → 8/8, jrpg-x1 11/15 → 14/15.
**몫 나누기:** `--refresh` 는 저장본의 목표 꼬리도 다시 쓴다. 끝맺음 단계를 main 의 코드(대상 묶기 없음)로 돌리면(`--refresh-impl`) 1칸 156/162 · 3,927/4,081 — fun-x1 의 둘은 꼬리를 다시 쓴 몫이고
(그 판을 지은 뒤 main 에 들어간 규칙), 대상 묶기의 몫은 156 → 159(r1-fantasy 둘 · r1-farm 하나)다. 잠긴 길목 규칙의 몫은 148 → 154.
길게 누르는 쪽(4칸·8칸)은 거의 그대로다(아래 「남은 것」 1 — 오너 결정 대기, 바닥 길은 넣지 않는다).

**남은 3순간(이 변경 밖).** r1-mystery 순간 6·7 — 목표는 「…범인을 지목한다」 인데 그때 해야 할 일은 남은 용의자 신문(추리 모듈의 목표 글). jrpg-x1 순간 9 — 「수로의 파수꾼」(39,36)과
「광산의 수로 파수꾼」(38,35) 두 이벤트가 같은 싸움을 따로 들고 있다(쌍둥이 이벤트 — 빌더 쪽).

시험 `test/objectiveExplicitTarget.test.ts`(런타임: 읽기·실행·저장·옛 저장본·표시·잠긴 길목) · `test/aiV2ObjectiveTargetBinding.test.ts`(끝맺음 묶기: built · 이름 · 전투 이벤트 · 안 묶는 글).

## 길을 따라갈 수 없는 경로 — 번호는 말해 주는 사람이 말한다 · 단계의 연 페이지는 가려지지 않는다 · 정직한 자동 플레이 (2026-11-12)

**본 것.** Haiku 가 지은 `r1w-fun`(「불씨를 되찾아서」)을 눈가림 판정자가 20분 해 보고 청사진 7단계 가운데 2단계에서 막혔다(엔딩 없음, 재미 2/10).
같은 판의 자동 플레이는 «엔딩 도달», 출하 검사는 막음 0, 조수는 «완료» 였다. 저장된 판을 열어 보니 세 가지가 겹쳐 있었다.

| | 저장된 판에서 본 것 | 낸 곳 |
|---|---|---|
| (a) | 「주술사에게 숫자를 전해 듣는다」(`kind:"talk"`) 단계에 모델이 `text.code:"3862"` 를 적자 **주술사가 번호 자물쇠**가 됐고(말을 걸면 «번호 자물쇠가 걸려 있다»), 번호는 그림 없는 «번호 쪽지»(돌무더기 그림 위 투명 이벤트)에 적혔다 | 경로 빌더 `story/blueprintPath.ts` — `code` 가 있으면 어느 종류의 단계든 자물쇠로 지었다 |
| (b) | 출하 관문 «퀘스트 3개» 를 채우려고 모델이 `create_quest` 넷을 촌장·주술사·산의 노인(모두 단계의 사람)에게 얹었다. 의뢰 제안 페이지(«아직 안 받았다»)는 게임 시작부터 조건이 맞고 단계의 페이지보다 뒤에 서므로 **단계의 연 페이지를 가렸다** — 주술사는 «산의 노인의 대답을 기다려 보게» 만 되풀이했고, 늪 출구는 «먼저 주술사를 찾아보자» 로 되돌려 보냈다(말은 맞다 — 주술사가 넘길 수 없었을 뿐). 모델은 `patch_event_page` 24번 · `add_event_page` 로 땜질했다 | 의뢰 컴파일러 `project/quest/` — 그 사람의 페이지 뒤에 덧붙이기만 했다 |
| (c) | 자동 플레이는 계획표(엔딩 ← 스위치 ← 그 스위치를 켜는 이벤트)의 좌표로 걸어가 그림도 이름도 알려 준 적 없는 쪽지를 조사했고, 번호는 명령의 정답 갈래에서 읽어 넣었다 | `qa/gameCheck/autoPlay.ts` — 사람이 볼 수 없는 것을 썼다 |

**고친 것 — 짓는 쪽 둘.**

- **(a) 번호를 넣는 곳은 자물쇠 단계(`kind:"puzzle"`)뿐이다.** 종류를 적은 다른 단계(talk · find · choice · battle)가 `code` 를 주면 그 사람·물건이 번호를 **알려 주는** 단계다:
  자물쇠를 달지 않고, 그 대사에 번호가 없으면 한 줄을 덧붙이고(«(주술사가 알려 준 번호는 「3862」.)»), 뒤의 자물쇠 단계가 `code` 를 안 줬으면 가장 최근에 알려 준 번호가 정답이다.
  앞 단계 대사에 번호가 있으므로 «번호 쪽지» 고리는 끼어들지 않는다. 판정은 단계 종류로만 한다(낱말이 아니다) — 종류를 안 적은 옛 청사진은 전과 같다.
  도구 글도 그렇게 고쳤다(`build_blueprint_path` 의 `code`: «puzzle step: its lock's answer … Other steps: the number that person or thing tells»).
- **(a) 경로가 거쳐야 하는 조사 칸은 보여야 한다.** 사슬 빌더는 그림 없는 조사 칸을 옆 가구에 붙이거나 소품을 세우고(`examineSpot` · `examineArt`), 그래도 맨바닥이거나 건물·성벽 같은 큰 그림의 한 칸이면
  **늘 빛나는 표지**(`page.glow`, 반지름 1칸)를 단다(`examineSpot.lightUnseenThing`) — 넘긴 뒤의 페이지(«더는 볼 것이 없다»)에는 달지 않는다.
  가까이 가야 한 번 터지는 반짝임(`nearSparkle`)은 «보인다» 가 아니다. 무엇이 보이는가는 `project/eventSight.ts` 하나가 정한다(아래 정직한 플레이와 같은 눈).
  `page.glow` 는 `EventPage` 의 칸인데 페이지 키 목록(`eventPageKeys.ts`)에 빠져 있어 `patch_event_page` 가 거절했다 — 목록에 더했다.
- **(b) 단계의 이벤트에서 연 페이지 뒤에 선 페이지는 «그 단계를 넘긴 뒤» 에만 조건이 맞는다**(`project/blueprintStepPages.ts`).
  - 넘긴 뒤를 알리는 스위치(연 페이지가 켜고 넘긴 뒤 페이지가 기다리는 것 — 없으면 단계가 넘기는 깃발)를 그 페이지의 조건에 더한다.
  - 그런 스위치가 없는 단계(엔딩을 부르는 마지막 단계)는 연 페이지가 기다리는 조건 하나의 **반대**를 더한다 — 단계가 열리기 전에만 돈다.
  - 페이지 자리는 옮기지 않는다(조건만 더한다). 처음에는 엔딩 단계의 것을 연 페이지 앞으로 옮겼는데, 명세 은행 `fun-x1` 재생에서 그 뒤의 `patch_event_page{pageIndex:2}` 가 자리가 바뀐 엔딩 페이지의 명령을 덮어썼다 — 모델은 페이지를 번호로 부른다.
  - 맞추는 곳은 한 곳, **도구 실행기**(`editor/tools/toolRunner.ts` — 조수의 모든 쓰기 도구가 지난다: 의뢰 · `add_event_page` · 끝맺음 단계). 의뢰 컴파일러도 끝에서 같은 함수를 부른다(도구 밖에서 불러도 같게).
  - 의뢰 컴파일러는 얹을 페이지의 **바탕**을 «넘긴 뒤의 그 사람» 으로 고른다(`questHost`) — 전에는 시작 상태의 페이지(= 단계의 연 페이지)를 바탕으로 삼아 제안 페이지가 단계의 대사·스위치·목표 줄을 한 번 더 돌렸다.
  - 도구 결과에 바꾼 것이 한 줄씩 간다(«… page(s) added above this step's live page now wait for the step to be done»).

**고친 것 — 재는 쪽: 정직한 자동 플레이**(`qa/gameCheck/honestPlay.ts`, `runAutoPlay(project, { honest: true })` · `runGameCheck(…, { honestPlay: true })`).
기계 플레이어가 **사람이 볼 수 있는 것**만 쓴다. 어기면 그 목표에서 멈추고 까닭을 적는다.

| 규칙 | 멈추는 까닭(실패 글의 머리말) |
|---|---|
| 조사로 여는 이벤트는 보여야 한다 — 제 그림 · 늘 빛나는 표지 · 이름이 맞는 그려진 작은 물건(「낡은 책상」 ↔ 책상) | «보이지 않는 것» |
| 이름이 다른 물건 그림 위(돌무더기 위의 「번호 쪽지」)면 그 이름을 이미 읽은 글(대사·목표 줄)이 불러 줬어야 한다 | «다른 물건 그림 위» |
| 밟아서 여는 이벤트는 그림이 없어도 된다 — 다른 맵으로 옮기는 칸이거나, 보이는 것 둘 사이를 걷는 가장 짧은 길에서 두 걸음 안이면 | «밟을 까닭이 없는 칸» |
| 숫자 입력의 답은 이미 읽은 글에 있어야 한다(통째로 · 조각으로 · 「7 _ 9 _」 꼴로 · 그 자물쇠 페이지가 입력 앞에 띄우는 글) | «알려 주지 않은 번호» |

읽은 글 = 러너가 띄운 대사·물음(`finalState.messages`) + 목표 줄·알림(`session.m2Runtime.ui` — 필드 안내를 끈 게임은 목표 꼬리를 뺀다).
다른 맵으로 옮기는 이벤트가 그려진 것(문짝 · 건물 벽) 위에 있으면 이름을 묻지 않는다 — 문은 문이다.
기본값은 전과 같은 기계 플레이다(손으로 만든 데모의 `qa:game check` 는 그대로).

**끝맺음 관문의 «끝까지 플레이되는가» 는 정직한 플레이다**(`judge/playCheck.ts` — 새 관문이 아니라 있던 관문의 플레이어를 바꿨다). 멈춘 까닭이 갈래(`variant`)가 되어
모델이 받는 글이 갈린다(`findingEn.ts` `PLAY_HONEST`: `[play autoplay unseen]` 은 길이 아니라 그 이벤트의 그림을, `[play autoplay code]` 는 번호를 알려 주는 단계의 대사를 고치라고 한다).
바꾸기 전에 지금 빌더가 통과하는지 먼저 쟀다 — 아래 명세 은행 줄.

**잰 것 — 모델 없음.**

- `r1w-fun` 을 다시 짓는다(탐침: 저장된 판에서 사슬 이벤트·의뢰 페이지를 걷고 → `buildBlueprintPath` → 저장된 의뢰 정의 넷을 `compileQuest`):

  | | 전(origin/main) | 후 |
  |---|---|---|
  | 사슬 | 8고리 — (단서) 번호 쪽지 → 주술사 = `code` 자물쇠 | 7고리 — 주술사 = 대사(«… 3862다»), 자물쇠는 봉인 상자 하나 |
  | 단계가 열려 있을 때 연 페이지가 도는가 | 4/7 (촌장 · 주술사 · 산의 노인이 의뢰 제안에 가려짐) | **7/7** |
  | 그림 없는 조사 칸(거대 두개골 · 봉인 상자) | 반짝임뿐 | 늘 빛나는 표지 |
  | 기계 플레이 | 2단계에서 실패(«다른 페이지가 실행됐다» — 눈가림 판정자가 막힌 그 자리) | 엔딩 도달 |
  | 정직한 플레이 | (같은 자리에서 실패) | 엔딩 도달 |

- 저장된 판 47개(`~/z-project/assistant-fable-runs/*/project`, 읽기만 — 요청 기록에 `local-cli:claude` 가 있는 Haiku 판 7 · 나머지 40 은 Terra)를 두 플레이어로:

  | | 판 |
  |---|---|
  | 기계 플레이 엔딩 도달 | 36 / 47 |
  | **정직한 플레이 엔딩 도달** | **17 / 47** |
  | 멈춘 까닭 — 보이지 않는 것(find 단계의 그림 없는 조사 칸: 맨바닥 17 · 큰 그림의 한 칸 5) | 22 (그중 4판은 기계 플레이도 뒤에서 실패) |
  | 멈춘 까닭 — 다른 물건 그림 위 · 이름을 읽은 적 없음(`r1w-fun` 의 번호 쪽지) | 1 |
  | 멈춘 까닭 — 단계의 연 페이지가 의뢰 페이지에 가려짐(기계 플레이도 실패, 여섯 판 모두 가린 것이 `<사람>_q_…_offer` · `_talkN`) | 6 |
  | 멈춘 까닭 — 전투 패배(기계 플레이도 실패) | 1 |

  기계 플레이가 «엔딩 도달» 이라 한 36판 가운데 **19판**이 사람에게 보이지 않는 것을 거쳐야 했다.
  모델별: Haiku 7판은 기계 5 → 정직 3, Terra 40판은 기계 31 → 정직 14.

- 명세 은행 전/후(게임 명세 10개, 기준 origin/main → 이 변경, 모델 없음):

  | 칸 | 전 | 후 |
  |---|---|---|
  | 자동 플레이 엔딩 도달 | 9/10 | 9/10 |
  | **정직한 플레이 엔딩 도달(보이는 것·읽은 글만)** | **2/10** | **9/10** |

  남은 한 판(`fun-w1`)은 기계 플레이도 같은 자리에서 멈춘다(«중앙 기관실» 문 앞 칸으로 걸어 들어가지 못한다 — 이 변경과 무관한 길 문제).
  나빠진 칸은 `jrpg-x1` 하나였다(할 일 막힘 3→4 · 관문이 짚은 문제 9→10): 3턴째 관문이 맨바닥으로 옮겨진 「광산의 옛 물길 기록」을 «보이지 않는 것» 으로 짚어 모델 몫 항목이 하나 늘었다.
  짓고 난 뒤 옮겨진 칸은 빌더가 다시 보지 않았기 때문이라, 마감의 조사 자리 맞추기(`settleFurnitureSpots` — 끝맺음 단계 `furniture-spots` · `lanes`)가 경로의 안 보이는 칸을 다시 밝히게 했다.
  그 뒤 세 명세(`jrpg-x1` · `fun-x1` · `jrpg-w2`)를 다시 재니 나빠진 칸 없음 · 정직한 플레이 1/3 → 3/3.
  (수치는 그림을 보지 않은 것이다 — 화면은 위 `r1w-fun` 전/후 한 벌만 봤다.)

**기대는 것 · 남은 것.**

- 늘 빛나는 표지는 «거기 무언가 있다» 만 알린다 — 그 물건의 그림은 아니다. 출하 플레이어로 찍어 보니(`r1w-fun` 다시 짓기, 전/후 화면 `~/claude-viz/av2-path-followable.html`)
  「거대 두개골」의 표지는 맨땅에 섰고 세 칸 옆에 **그려진 공룡 머리뼈**가 있었다 — 단계 이름 «두개골» 과 이름표 «공룡 머리뼈 화석» 을 잇는 길이 없다(낱말 목록으로 잇지 않는다).
  「봉인 상자」도 상자 그림이 아니라 빛이다. 단계의 물건을 그 장소가 가진 그림에 앉히는 일(세계 구성기가 랜드마크 이름을 청사진에 건네기)은 남았다.
- 이름이 다른 작은 물건 그림 위의 조사 칸(책상 위의 「일기장」)은 빌더가 그대로 둔다 — 정직한 플레이는 그 이름을 읽은 글이 불러 줬을 때만 지나간다.
- 한 사람에게 의뢰 둘이 걸리면 뒤 의뢰의 제안·진행 페이지가 앞 의뢰의 것을 가린다(의뢰끼리의 순서 — 이번에 다루지 않았다).
- `judge/discoverability.ts` 의 «보이는 이야기 이벤트» 검사는 아직 반짝임을 «보인다» 로 친다(관문을 새로 세우지 않으려고 그대로 뒀다).
- 눈가림 판정이 함께 적은 것(고치지 않음): 의뢰 기록이 «산의 노인» 을 그가 나오기 네 단계 앞에서 부른다 · 불이 꺼졌다는 이야기인데 마을 모닥불이 타고 있다 · 오두막 셋과 동굴이 잠긴 장식이다 · 비석·토템이 반응하지 않는다 · 상점에서 Esc 가 메뉴를 그 위에 연다.

시험 `test/aiV2PathFollowable.test.ts`. 탐침(모델 없음): 최소 사슬 · `r1w-fun` 다시 짓기 · 저장된 판 47개 두 플레이어.

## 목표 화살표를 따라 걷는 자 · 목표 꼬리는 끝부터 읽는다 (2026-11-12)

**본 것.** r1 판 12개 눈가림 플레이에서 막힌 넷 가운데 둘이 길 안내였다(r1-snow «화살표가 서쪽·위쪽을 번갈아», r1-farm «화살표가 목표를 가리키지 않고 계속 바뀜»),
다른 판에서도 «전당 안에서 목표창이 이미 지나온 경로를 다시 보여 줬다». `objectiveArrowProbe` 의 A·B·C 는 모두 0 이었다 — 그 자는 «화살표가 길 위에 있나» 만 보고
«그 길 끝이 지금 해야 할 일인가» 는 보지 않는다. 눌러 걷기는 스위치를 모두 켠 세션이라 떠난 보스 칸을 지나갔다.

**새 자 `scripts/qa/assistant-v2/objectiveFollowProbe.mts <run-dir>…`(모델 없음).**
- 순간 = 자동 플레이(실제 헤드리스 런타임)가 다음 목표를 실행하기 직전의 판 — 그때의 세션(스위치·아이템·셀프 스위치)·맵·자리·떠 있는 목표 글(`runAutoPlay` 의 `onGoal`).
- 과녁 = 그 순간 불러서 게임이 나아가는 이벤트: 자동 플레이의 다음 목표(「맵 진입」은 그 뒤 첫 실제 목표) + 남은 목표 가운데 그 일을 하는 페이지가 지금 열린 이벤트.
- 걷는 사람 = 런타임과 같은 함수(`objectiveTargetViews`·`objectiveRoute`·`objectiveArrowAim`)로 화살표를 읽고 그 방향키를 N칸(1·4·8) 누른 뒤 다시 읽는다. 표시가 붙은 대상 옆에 서면
  멈춘다 — 과녁이면 닿음, 문이면 들어가 다음 맵에서 이어 걷고, 판을 바꾸는 다른 이벤트면 «다른 진행 이벤트»(닿음에 넣되 따로 센다), 말만 하는 이벤트면 «엉뚱한 대상».
- 출발 = 그 순간의 실제 자리 + 그 맵의 착지 칸·걸어 닿는 칸에서 고르게 24곳. `--trace <순간>[:x,y] --trace-out` 은 그 판의 QA 체크포인트와 자취를 적는다(출하 플레이어에서 같은 판을 띄울 때).
- 못 닿은 까닭: 맵을 맴돎 · 제자리를 맴돎 · 엉뚱한 대상 · 표시 없음 · 대상에 걸어 닿지 못함. 과녁에 걸어 닿는 길이 없는 순간은 화살표 탓이 아니라 따로 센다.

**저장된 16판(r1 12 + fun-x1·fun-w3·jrpg-x1·jrpg-w3), 순간 162 · 출발 4,243.**

| 누르기 | 닿음(전) | 닿음(후) | 못 닿은 까닭(전 → 후, 고른 자리) |
|---|---|---|---|
| 1칸 | 132/162 · 3,329/4,081 (82%) | 148/162 · 3,720/4,081 (91%) | 맵을 맴돎 434 → 0 · 엉뚱한 대상 185 → 212 · 표시 없음 163 → 163 |
| 4칸 | 75/162 · 2,026/4,081 (50%) | 80/162 · 2,204/4,081 (54%) | 제자리를 맴돎 1,615 → 1,681 · 맵을 맴돎 267 → 0 |
| 8칸 | 53/162 · 1,582/4,081 (39%) | 56/162 · 1,723/4,081 (42%) | 제자리를 맴돎 2,139 → 2,208 · 맵을 맴돎 230 → 0 |

(앞 수 = 그 순간의 실제 자리, 뒤 수 = 고른 자리. 엉뚱한 대상이 는 것은 맵을 맴돌던 출발이 끝 맵까지 가서 다음 흠을 만난 것이다.)

**원인과 고친 것 — 맵을 맴돎.** 꼬리 「(눈울타리 마을 입구: … → 눈울타리 마을에서 가운데 → 불씨의 전당 · 선조의 기록)」 은 목표가 걸린 맵(장터)에서 본 길이다.
`objectiveTargetViews` 는 꼬리 첫 마디(「<맵> 입구」)부터 보아, 끝 맵(전당) 안에서 «눈울타리 마을로 가는 문»을 짚었다 — 화살표가 온 길을 가리키고, 나가면 다시 전당을 가리킨다.
r1-snow 순간 12 가운데 4, pirate 4, mystery 3, fantasy 2, fun-w3 2, jrpg-x1 2 가 이것이었다.
- `objectiveTargetViews` 는 꼬리를 **끝부터** 읽는다: 끝 맵 = 꼬리에 이름이 그대로 나온 맵 가운데 맨 뒤 것(없으면 「입구」 맵). 지금 맵이 끝 맵이 아니면 끝 맵으로 가는 첫 출구
  (`firstExitsTo` — 맵 경로의 첫 문), 끝 맵이면 대상 이벤트. 길을 못 찾았을 때만 옛 순서(「입구」 맵의 문 → 이름 일부가 나온 맵의 문)로 간다.
  대상 이름이 맵 이름의 일부여도(「마왕」 ⊂ 「마왕의 방」) 맵으로 읽지 않는다.
- `objectiveTextOnMap` — 끝 맵에 들어섰으면 온 길 마디를 다 빼고 대상만 보인다(「기록을 읽는다 (선조의 기록)」).
- 시험 `test/objectiveTargetTailEnd.test.ts`. 전/후 그림 `~/claude-viz/av2-arrow.html`.

**남은 것(이 변경이 고치지 않는 것, 큰 순서로).**
1. **방향키를 길게 누르면 꺾을 자리를 지나친다(4칸 46% · 8칸 58% 가 못 닿음).** 화살표가 가리키는 쪽을 «누를 방향키 하나»(가장 긴 곧은 구간)로 바꾼 변형은 낫지 않았다
   (대상이 맞는 여섯 판 1,435 출발: 4칸 64% → 61%, 8칸 45% → 40%) — 방향만으로는 «어디까지»를 알 수 없다. 걸어갈 길 14걸음을 바닥에 점으로 그리고 그 점을 따라 걷는다고 보면 4칸·8칸도 1칸과 같아진다(91%).
   바닥 표시는 «문 앞 다음 위치 표시» 를 지운 오너 판정(2026-10)과 닿아 있어 넣지 않았다 — 결정 대기.
2. **엉뚱한 대상(이름으로 찾은 대상이 판을 바꾸는 이벤트가 아니다).** r1-farm 「보리에게 잔치 소식을 전한다 (… → 보리)」 — 표시는 보리(말만), 단계 이벤트는 4칸 옆 같은 그림의 「수확 이야기」.
   r1-fantasy 「수호자를 이긴다 (광산 수호자)」 — 표시는 잠긴 「광산 수호자」, 싸움은 7칸 옆 이름 없는 보스. 목표가 대상 이벤트(맵 id·이벤트 id)를 직접 들고 다니면 풀린다(런타임 데이터 모양 변경 — 따로).
   → 위 「목표가 대상을 들고 다닌다」 로 고쳤다.
3. **표시 없음(목표가 다음 맵을 말하는데 그 출구가 목표에 없는 단계로 잠겨 있다).** r1-fun 「옛 전설을 듣는다 (황금 천막 시장 입구 …)」 — 시장 문은 나디아와 이야기해야 열리는데 목표는 나디아를 말하지 않는다.
4. **멀리 돌아가는 길.** r1-snow 서리 절벽: 늑대는 4칸 앞에 보이는데 걸어갈 길은 동쪽 동굴 앞을 돌아 45걸음 — 화살표는 맞게 동쪽을 가리켰지만 판정자는 늑대 쪽 바위 줄에서 틈을 찾았다.
   전투 단계 자리(`blueprintPath.spotFor` 0.92 = 착지에서 가장 먼 칸)가 걸음 수가 아니라 직선 거리로 가까운 곳에 놓였다.

## 목표 화살표는 길목을 가리킨다 · 목표 꼬리는 지금 맵에서 읽는다 (2026-11-11)

**본 것.** `fun-x1` 눈가림 플레이(진행 불가)와 성문 이벤트만 걷어 낸 사본 `fun-x1-gatefix`(엔딩 도달, 32분)의 가장 큰 결함이 둘 다 길 안내였다:
«안내 화살표가 벽 쪽(숙영지 성벽, 궁전 정원 벽)을 가리킴», «같은 자리에서도 위·아래·왼쪽으로 자꾸 바뀜», «'입구: 동쪽 끝 가운데' 가 실제 출구와 다르다 —
매장실 '북쪽' 은 피라미드 남쪽 문». 출하 플레이어에 체크포인트로 같은 자리를 띄워 다시 보았다(1배 전/후 그림 `~/claude-viz/av2-guidance.html`).

**원인 넷(런타임 `src/player`, 맵은 한 덩어리로 걸을 수 있었다).**
1. 화살표는 «걸음 수가 줄어드는 첫 이웃(위·오른쪽·아래·왼쪽 순)으로 세 걸음 간 칸»을 가리켰다(`routeWaypoint`). 같은 길이의 길 가운데 늘 위·오른쪽부터 가는 길이라
   숙영지 남쪽 (13,29)에서는 성문이 오른쪽 위인데 곧장 위(성벽 면)를, 궁전 남쪽 길 (23,39)에서는 방금 나온 성문 쪽(위)을 가리켰다 — 걸으면 벽에서 90° 꺾인다.
2. 각도를 주인공 발끝(칸 아래 끝)에서 대상 칸 가운데로 재서 반 칸 위로 기울었다 — 「아래 두 칸·오른쪽 한 칸」 이 오른쪽 아래(성벽 탑 위)로 그려져
   오른쪽을 누르면 막혔다(숙영지 (2,23)).
3. 길이 타일 통행만 보았다 — 막는 이벤트(사람·잠긴 문) 칸을 지나는 길을 가리킬 수 있었다.
4. 대상이 화면 안이면 걸음 수가 직선×1.5+4 를 넘을 때만 화살표를 띄웠다 — 벽 너머로 보이는 대상에 화살표가 없는 자리가 있었다.
그리고 글: 꼬리 「(초승달 궁전 입구: 동쪽 끝 가운데 → 자라)」 는 목표가 걸린 숙영지에서 본 출구 자리인데 궁전에 들어선 뒤에도 그대로 떠 있었다 —
판정자는 궁전 동쪽 끝을 10분 걸었다. 「북쪽」 한 낱말은 맵 북쪽 3분의 1(피라미드가 선 곳)인데 문은 그 피라미드의 남쪽 면이었다.

**고친 것.**
- `objectiveRoute.ts` `routeLeg` — 주인공 칸에서 **곧게 걸어 닿는 칸 가운데 대상에 가장 가까운 칸**(길의 다음 곧은 구간 끝: 성문 앞·모퉁이·대상)을 가리킨다.
  «곧게» = 두 칸 가운데를 잇는 선이 지나는 칸을 차례로 밟을 수 있고(걸음마다 `canMove`·막는 이벤트 없음·대상에 한 걸음씩 가까워짐), 네 칸 모서리를 지날 때는 양옆 칸이 다 열려 있다.
  찾는 범위는 12칸. 각도는 주인공 칸 가운데에서 잰다. 칸마다 한 번 찾아 기억한다(`ObjectiveRoute.legs`).
- `objectiveRoute()` — 걸음 수 지도 둘: 막는 이벤트(같은 층·겹침 금지, 대상 제외)를 돌아가는 길과 타일만 본 길. 앞의 것으로 못 닿으면 뒤의 것(길목을 막고 선 사람 앞까지는 데려간다).
  사람이 걸어 자리를 옮기면 다시 잰다(400ms 점검의 열쇠에 막는 칸이 든다).
- 화면 안 대상은 **곧게 걸어 닿을 때만** 화살표를 숨긴다(`objectiveArrowAim`). `routeWaypoint`·`routeDetours` 는 없앴다.
- `objectiveTextOnMap`(objectiveTarget.ts) — 목표 창·목표 카드는 지금 맵에서 읽는 글을 보인다: 들어선 맵의 「<맵> 입구: <자리> →」 마디를 빼고 그 뒤(대상)만,
  거쳐 가는 맵이면 「<다음 맵> 입구: <자리> → <대상>」 으로. 대상 찾기와 저장 글은 원문 그대로다(`playSceneZoneFeedback.objectiveViewOnMap`).
- `judge/objectiveWhere.ts` `exitWord` — 출구 자리 말에 어느 맵의 자리인지 적는다(「이 맵 동쪽 끝 가운데」), 가장자리가 아닌 문은 들어서는 쪽도
  (「이 맵 북쪽 · 남쪽에서 들어간다」 — 건너편 맵에서 돌아올 때 내려서는 칸이 문 앞). 「바로 옆」·거쳐 가는 맵의 둘째 마디는 그대로.

**확인(모델 없음, `scripts/qa/assistant-v2/objectiveArrowProbe.mts <before|after> <run-dir>`).** 맵·목표마다 ~10자리, 실제 걷기 규칙(타일 + 막는 이벤트)과 견줌.

| 판 | 자리 | A 첫 걸음 불일치 | B 벽을 본다 | C 막힌 칸 가로지름 |
|---|---|---|---|---|
| fun-x1 (+판정자 자리 12) | 275 | 8 → 0 | 64 → 0 | 34 → 0 |
| fun-x1-gatefix | 237 | 5 → 0 | 54 → 0 | 23 → 0 |
| fun-w3 | 177 | 5 → 0 | 38 → 0 | 6 → 0 |

닿는 칸 전부(`--all`): fun-x1 19,980자리 A 536·B 5,383·C 1,680 → 0·0·0, fun-w3 11,588자리 409·2,597·1,071 → 0·0·0. B 는 «곧게 걸어 닿는 가장 먼 길목»과 45° 넘게
어긋난 수라 고친 규칙과 같은 정의다(탐침 쪽 구현은 따로 — 계단 걷기 + 선 위 표본) — A·C 가 독립 확인이다.
출하 플레이어 1배 화면 12자리(체크포인트 부팅, 0.7초 간격 세 장씩): 제자리 떨림은 전에도 없었다 — «자꾸 바뀜»은 칸마다 달라지던 세 걸음 앞 방향이다.
시험 `test/objectiveRouteLeg.test.ts` · `test/objectiveTextOnMap.test.ts` · `test/aiV2ObjectiveExitWords.test.ts`.

**남은 것.** 화살표는 방향만 준다 — 방향키를 길게 누르고 화면을 가끔 보는 플레이어(눈가림 판정자)는 꺾을 자리를 지나친다. 탐침의 «눌러 걷기»(4칸씩 누르고 다시 읽기)는
제자리 막힘이 3,806 → 18(gatefix)·1,532 → 4(w3)로 줄었지만 못 닿는 출발이 98 → 82 · 53 → 39 로 남는다. 구간 끝(성문·모퉁이)에 바닥 표시를 두면 풀리는데
(«문 앞 다음 위치 표시» 를 지운 오너 판정 2026-10 과 닿아 있어) 넣지 않았다. 맵 쪽: 궁전 담 밑 길(y 32)이 한 칸짜리 물건 넷(x 13·18·35·44)과 네 칸 덩이(x 29~32)에 끊겨 막다른 토막이 된다,
동쪽 띠는 (47,36)·(44,32) 에서 끊긴다, 맵 사이 이동 칸이 한 칸이다, 부가 퀘스트의 도착 칸(`ev_q_*_reach*`)이 본편 목표 줄을 덮어쓰게 돼 있다(이벤트 데이터로 봄 — 밟으면 「사미라」를 찾아가자 가 되어 화살표가 온 길을 가리킨다),
목표 글 「번호 쪽지를 살펴보자」 의 꼬리 대상이 「별의 봉인」 이다.

**은행의 «화살표대로 걸어 못 닿음» 은 칸마다 다시 읽는 이로 잰다 (2026-11-15).** 그 칸은 위의 «눌러 걷기»(4칸씩 누르고 다시 읽기)의 못 닿음이었다. 은행 `interior-tiers-merge` 에서
655/2850 → 701/2865 로 늘어 «실내가 나빠졌다» 로 읽혔는데, 화살표 사실 셋(A·B·C)은 0 이었고 못 닿은 출발은 모두 걷는 이가 한 칸 폭 문간·모퉁이를 지나쳤다 되돌아오기를
120번(상한) 되풀이한 것이었다 — 「강지기의 집」 `(18,7)→ (22,7)↖ (18,7)→ …`. 바깥 맵도 같다: main `5a2a130dc` 의 탐침으로 잰 저장본 여덟 게임 1,350 출발에서 못 닿음 347 이 모두
120번 상한이고 막혀서 멈춘 것은 0. 걷는 이가 지나친 것이지 안내가 끊긴 것이 아니다 — 그 수는 맵에 모퉁이가 몇 개인지를 쟀다.
- 지금 자(`scripts/qa/assistant-v2/arrowFollowWalk.mts` `followArrowWalk`): 화살표를 **칸마다** 다시 읽고 더 기운 축의 방향키로 한 칸. 그 칸이 막혔으면 다른 축. 밟은 칸에 되돌아오면
  대각선 화살표였던 칸만 다른 축을 한 번 더 눌러 보고, 아니면 끝. 걷는 이가 쓰는 것은 화살표(없으면 화면 안 대상 쪽)와 «막혔다» 뿐 — 길을 찾지 않는다.
- 판정은 그대로다: 닿음 = 대상 옆 칸에 섰다. 못 닿음 = 두 쪽 다 막힘(막힘) · 되돌아왔는데 더 눌러 볼 키가 없음(맴돎) · 대상에 못 가는 칸에 들어섬(길 없는 칸).
  느슨해지지 않았는지는 옛 화살표(`before` — 벽을 보던 2026-11-11 이전 안내)로 본다: 같은 여덟 게임에서 지금 화살표 0/1,350, 옛 화살표 226/1,350(화살표 없음 206 · 안내 틀림 20).
- 못 닿은 출발마다 «처음 어긋난 칸»(대상에 가까워지지 않은 첫 걸음)의 화살표로 까닭을 가른다: **안내 틀림**(화살표 쪽에 가까워지는 걸음이 없다 — 막힌 곳을 가리킴·끊김) ·
  **걷는 이 한계**(대각선 화살표의 한 축은 맞았다) · **화살표 없음**(대상이 화면 안이라 숨은 칸에서 곧장 걷다 어긋남). 줄은 `metrics.json` 의 `lines.arrowWalk` 와 `bank.json` 의 `arrowWalk`,
  수는 `bank.json` `perGame` 의 `arrowWalkGuideWrong` · `arrowWalkWalkerLimit` · `arrowWalkNoArrow`.
- 옛 자는 견줌용으로 남는다(`holdArrowWalk`, 탐침의 «눌러 걷기» 줄, `perGame` 의 `arrowWalkUnreachedHold4` — 표에는 없다). 방향키를 길게 누르고 화면을 가끔 보는 플레이어의 수로는 여전히 뜻이 있다.
  **2026-11-15 이전 은행의 이 칸 수치는 옛 자의 것이라 그 뒤 은행과 견주지 않는다.** 시험 `test/aiV2ArrowFollowWalk.test.ts`.

## 둘째 묶음 첫 측정에서 도구 쪽이 고친 둘 — 비울 수 없는 enum · 곁에 선 사람의 다가서기 (2026-11-11)

둘째 묶음 첫 측정(Terra, main e298f686e5): **28/35 · «완료» 25**. 불합격 일곱 가운데 다섯은 요청 분류가 게임 도구를 주지 않은 문장(처음 실린 도구 10개 — 요청 줄기가 고친다)이고, 둘이 도구 쪽이다.

**1. `item-new-built` — 회복 차가 탈출 로프로 저장됐다.** `upsert_item` 의 `escapeTo` 는 값이 `"entrance"` 하나뿐인 선택 enum 이다. 스키마의 칸을 다 채우는 모델은
그 칸을 비울 수 없어 `"entrance"` 를 넣었다. 같은 모양이 도구 526개 가운데 9곳이다(`upsert_event … graphic.pose` · `place_npc guide` · `make_chase_scene patrol.mode` ·
`set_lighting_volume sources[].at.kind` · `upsert_state volatileStatus` · `upsert_item_upgrade target` · `author_dungeon puzzle` 등).
- `tools/toolExposure.ts` `withNone`: 값 하나짜리 선택 enum 은 모델에게 `["none", 값]` 으로 보인다(설명 끝에 `"none" = leave unset.`).
- `loop/argGuard.ts` `pruneDefaults`: `"none"` 이 도구의 **진짜** enum 에 없으면 그 칸을 걷는다. 진짜 값이 none 인 칸(`scope` · 날씨)은 그대로다.
- 근거(탐침): `escapeTo:"none"` → 걷힘 → 저장된 아이템 `type medicine` · `escapeTo` 없음. golden 117/153, 전부 위 도구 여섯의 스키마.

**2. `walk-up-greet-starter` — «걸어와서 인사» 를 시켰더니 그 사람의 자리가 옮겨졌다.** 미루는 시작 칸 한 칸 옆에 서 있다. 한 걸음 다가서자
기계 검사가 `[cutscene-walk] 3걸음 미만이라 걷는 장면으로 안 읽힌다` 를, 끝맺음의 함수 검사가 `[scene off-post] 제자리로 돌려보내거나 move_event 로 자리를 옮겨라` 를 냈다.
모델은 미루를 두 칸 물리고(`move_event`) 돌아가는 걸음을 넣었고, 연출 비평은 «도착한 뒤 다시 걸어간다» 고 했다 — 서로 어긋나는 세 판정 사이에서 요청 밖 편집이 남았다.
- `story/events.ts`: 맵에 이미 서 있던 사람(이나 주인공)이 다른 사람 곁으로 다가서는 걷기는 짧아도 통과다(`WalkRecord.besideAlready`). 장면에만 나오는 사람은 전처럼 3걸음.
- `judge/sceneCraft.ts`: 장면 뒤 그 사람이 제자리에서 3칸 안이면 자리 이탈이 아니다(`strayAfterScene` — 걸음과 다가서기 대상의 칸으로 어림, 가늠 못 하면 전처럼 잡는다).
- 근거(탐침, starter 픽스처): 같은 `add_event` 한 번 → 전 `무대 검사 문제 1` + `off-post` 1건 → 후 둘 다 0, 미루의 저장 자리 (13,14) 그대로.

## 쓰기 결과에는 도구의 알림이 가고, 옛 검사 줄은 안 간다 (2026-11-11, 작은 일 둘째 묶음 첫 측정)

둘째 묶음 첫 측정(Terra, main e298f686e5 — 28/35)의 `item-new-built` 에서 모델은 `upsert_item` 을 같은 인자로 다섯 번 불렀다. 결과마다 실린 것은
다른 이벤트의 런타임 지원 경고 8줄뿐이었고, 도구가 남긴 「scope 가 ally 라 … 탈출 로프는 scope none 이 맞습니다」(차가 탈출 로프로 저장되고 있다는 알림)는 한 줄도 가지 않았다.

**원인(구조).** 편집기 도구 러너(`toolRunner.ts`)는 쓰기 도구의 알림을 `diff.warnings` 에 담고, `issues` 에는 **프로젝트 전체 검사**를 담는다.
모델에게 결과를 옮기는 층(`piAgent/toolAdapter.ts` `formatPiToolSuccess`)은 `result.warnings` 와 `issues` 앞 8건만 실었다. 그래서
- 편집기 도구(v2 동사가 아닌 것 — `upsert_item` · `move_event` · `patch_event_page` · `create_transfer_pair` · `set_shop_stock` …)가 쓴 알림은 모델에게 가지 않았고,
- 경고가 8줄 넘게 쌓인 프로젝트(지어진 게임이면 늘 그렇다)에서는 어떤 쓰기든 같은 8줄이 결과를 채웠다.

**고친 것(`writeResultForModel`, 모델에게 가는 글만 — 러너 결과·편집기 화면은 그대로).**
- `diff.warnings` 를 `warnings` 로 싣는다(12줄까지, 넘으면 남은 수).
- `issues` 는 이 변경 전에 없던 줄만. 전 상태의 검사는 프로젝트 객체마다 한 번 재고(`WeakMap`), 쓰기 결과가 다음 호출의 «전» 이 된다.
  글이 같은 줄의 수가 늘지 않았으면 자리만 바뀐 옛 줄로 본다(이벤트를 옮기면 그 이벤트의 경고가 좌표만 바뀌어 다시 나왔다).
- 알림과 글이 같은 줄(장면 다듬기 줄은 양쪽에 있었다)은 알림으로 한 번만.

**근거(모델 없는 탐침, 지어진 픽스처에서 네 번 쓰기).** 결과 글 11,600자 → 4,522자. `move_event` 2,040자 → 153자(옛 경고 8줄이 빠짐),
`upsert_item` 3,187자 → 1,379자에 「scope …」 알림이 처음으로 실림, `create_transfer_pair` 에 「출입구 A 위치 자동 조정: (10,1) → (11,3)」 이 처음으로 실림.

## 문 앞 칸은 길을 막지 않는다 — 집 문 여섯 가운데 하나가 맨바닥에 서던 일 (2026-11-11)

`test/villageSummaryListsDoors.test.ts` 가 CI 에서 실행마다 갈렸다(씨앗 없이 마을을 짓는다). 모델 없는 탐침으로 같은 순서를 되풀이하니
마을 요약의 «집 문 앞 칸» 을 그대로 준 `create_transfer_pair` 가 **문 71개 가운데 12개**(마을 50번 가운데 첫 문 5번)에서 출입구를 문 옆 맨바닥으로 옮겼다
(`scene-transfer-off-door`). 게임 하나를 짓는 길(`story/makeGame` `pickDoor`)도 같은 칸을 쓴다.

**원인.** 문 그림 아래의 걷는 칸을 주면 트리거는 문 그림 칸(막힌 칸, 부딪혀 열린다)으로 올라가고 문앞 칸은 반대쪽에서 온 착지가 된다.
그런데 자리 고르기(`transferEndpoint` 의 «유일한 통로» · `resolveTransferEndpoint` 의 봉쇄 판정)는 그 **올리기 전** 칸, 곧 문앞 칸을 트리거로 보고 쟀다.
집 앞이 한 칸 길이면 «두 구역을 잇는 유일한 통로라 문을 놓으면 한쪽이 막힌다» 며 옆 칸으로 옮겼고, 옮긴 칸은 문 아래가 아니라 올라가지 못했다.
`doorAt` 을 손으로 주어도 3개는 같은 판정에 걸려 옮겨졌다.

**고친 것(도구에서, `src/editor/tools/eventTools.ts`).**
- `create_transfer_pair` 는 문 그림 바로 아래의 걷는 칸을 받으면 그 칸을 문앞으로 읽는다(`doorAbove`) — `doorAt` 을 준 것과 같은 길로 간다.
- `resolveTransferEndpoint` 의 봉쇄 판정은 **트리거가 실제로 서는 칸**으로 잰다(`triggerOnDoor`): 막힌 문 칸이면 걷는 칸을 차지하지 않으니 문앞이 방 바닥에 붙어 있는지만,
  걸을 수 있는 문 칸이면 그 문 칸을 새 출입구로 놓고 잰다. `trigger:"front"` 와 문 그림이 없는 자리는 전과 같다.
- 같은 판정을 두 번 하던 `sealAccept`(과 `accept` 인자)는 지웠다 — 안쪽 판정과 입력이 같아 한 번도 다른 답을 내지 않았다.
- 마을 빌더(`place/builders/village.ts`)는 시작에서 걸어 닿지 않는 집(`reached:false`)의 문을 문 목록에서 빼고 그 수를 알린다.

**근거.** 고정 씨앗 8개 마을의 문 71개: 그냥 부를 때 맨바닥 12 → 0, `doorAt` 을 줄 때 3 → 0(닿지 않는 문 1개는 목록에서 빠짐). 씨앗 없는 마을 40번: 5 → 0.
시험은 씨앗을 고정했고(`salt`), 그때 다섯 문이 맨바닥에 섰던 씨앗 둘(99012 · 11630)의 모든 문을 잰다.

## 깔기 요청의 거절은 다음 호출 하나를 실제 값으로 이른다 — 빈 껍데기 고침 · 빈 `mapId` · 강제는 값이 찬 호출만 (2026-11-11, map-vqa 깔기 24판)

「이 장소를 깔아 줘」 한 줄 요청 24가지(Terra high, `lay-main-0636b72004`)에서 장소는 23곳 깔렸는데 «완료» 는 8곳이었다. 턴 기록의 거절 68번(장소 호출 55번)과
«pending action» 막힘 17번을 읽으면 원인은 모델이 아니라 도구 계약 넷이다.

| 원인 | 기록의 첫 사례 | 고친 곳 |
|---|---|---|
| 엄격 스키마가 채운 빈 `layoutPatch`(`replace:{map:{w:0,h:0}, landmark:{id:""}, walls:[], …}`)를 진짜 고침으로 읽었다 — `edit_place` 거절 26번 | village #5 `edit_place({patch:{mapId:"map_blank_start", addAnchors:[{what:"우물"…}], layoutPatch:{…빈 껍데기}}})` → «layoutPatch edits a place that was laid from a cell layout…» | `place/interiorLayout.ts` `replaceEntries`(껍데기는 안 보낸 것) · `tools/support.ts` `dropPatchFill`(빈 글·0·지금과 같은 값) |
| 빈 `mapId:""` 를 값으로 썼다 — 거절된 배치(`pendingLayouts`)를 못 찾고, 다음 호출 줄에 `mapId:""` 가 실렸다 | weapon-shop #2 → `[Next call] create_transfer_pair({"a":{"mapId":"",…` | `tools/verbs/place.ts`(`patch.mapId \|\| …`, make_place 의 없는 맵 id 는 안 준 것) · `loop/nextCall.ts` `mapOf` |
| 거절 글에서 동사 이름만 짚은 제안을 다음 차례에 강제했다 — 모델이 고쳐 보낸 맞는 호출이 실행되지 않았다(17번, 그중 `make_place` 7번) | village #6 `find_empty_ground` → «Not executed: call the `create_transfer_pair` tool to resolve the pending action» | `loop/nextCall.ts` `NextCall.exact` · `loop/todoTools.ts` `prefer`(값이 다 찬 호출만 강제) |
| 거절 글이 길을 막았다: 칸 배치 거절은 «3 problems» 중 첫 줄에서 잘리고 `Next: change the spec (another type or style)` 가 붙었다 · 받지 않는 고침은 «빌더는 소품 하나하나를 받지 않는다» 뿐 · `draw_object` 는 요청에 없는 `stamp_object` 를 일렀다 | weapon-shop #1 · market-town #4 · ruins #8 | `place/interiorLayout.ts` `rejectionText`(다시 보낼 것이 맨 앞) · `loop/failureText.ts`(머리글 상한 900자) · `tools/placeMemory.ts` `notRelaidRefusal` · `place/drawObject.ts`(`place_object` 를 실제 id·칸으로) |

규칙:

- **거절하는 도구는 가장 가까운 맞는 일을 스스로 하거나, 값이 찬 다음 호출 하나를 이른다.** `mapId:""` · 같은 관문이 다시 막을 호출 · 이 요청에 실리지 않은 도구를 이르지 않는다.
  거절 글이 `Next call: 동사({…})` 를 이미 적었으면 고리(`nextAfterFailure`)는 뼈대를 덧붙이지 않는다.
- **빈 값은 «안 보냈다» 다.** `edit_place` 패치의 빈 글·빈 배열·0·모든 잎이 기본값인 객체·지금 명세와 같은 값은 걷어 낸다(`false` 는 켜 둔 것을 끌 때만 고침이다).
  걷어 낸 뒤 남는 것이 없으면 «바뀌는 것이 없다» 와 `inspect` 를, 물건 하나(`addAnchors`)가 남으면 그 물건을 놓는 `draw_object` 호출을 맵 id·칸과 함께 이른다.
- **아직 서지 않은 장소에 온 `edit_place` 는 `make_place` 로 보낸다:** 거절된 배치에 `layoutPatch` 를 입혀서, 또는 `set.layout`·`replace` 로 온 배치 전체로. 빈 시작 맵이면 그 맵 위에 짓는다.
  같은 이름의 방을 `mapId:""` 로 다시 보내면 그 맵에서 다시 짓는다(맵이 늘지 않는다 — 재생에서 «무기 가게» 가 다섯 장이 됐었다).
- **강제(`preferToolNextTurn`)는 인자가 다 찬 호출에만.** 자리표시(`<…>`)가 남은 제안은 결과 글의 알림으로만 간다.

모델 없는 재생(`scripts/qa/assistant-v2/layReplay.mts` — 기록의 호출을 같은 순서로 지금 도구 층에 넣는다)으로 잰 전/후는 아래 「재생 수치」 표,
이른 호출을 실제로 불러 보는 탐침은 `scripts/qa/assistant-v2/refusalNextCalls.mts`(여섯 흐름 — 이 묶음만 있는 가지에서는 `--only 1,2,3,6`). 시험 `test/aiV2LayRefusals.test.ts` · `test/aiV2BackDoor.test.ts`.

재생 수치(같은 기록 24요청 · 같은 재생기 · 무작위 씨앗 고정). «네 묶음» = 이 절과 같은 날의 세 절(공간 검사 · 빈 시작 맵 · 세계 종류)까지 모두 넣은 가지.

| | 그 판의 기록 | 재생: main `d643c9b7b6` | 재생: 네 묶음 |
|---|---|---|---|
| 장소 호출 거절(`make_place`·`edit_place`·`review_layout`·`author_forest_route`·`create_map`) | 55 | 51 | **18** |
| 모든 거절(`todo` 제외) | 68 | 73 | **34** |
| «pending action» 에 막힌 호출 | 17 | 18 | **0** |
| 처음 세 번의 장소 호출 안에 깔리고 시작이 그 장소의 걷는 칸 | — | 20/24 | **23/24** |
| 끝에 깔리고 시작이 그 장소의 걷는 칸 | — | 21/24 | **24/24** |
| 빈 시작 맵이 남은 요청 | — | 6 | **0** |

세 번 안에 못 깔린 하나는 prison(첫 배치의 기물이 벽 칸에 걸친 진짜 오류 — 넷째 호출에 깔린다). 남은 장소 호출 거절 18: 진짜 배치 오류 5 · 고치기 상한 3 ·
받지 않는 고침(이제 다음 호출을 이른다) 3 · 한 번에 깐 장소·집이 선 마을을 다시 지으려던 호출 4 · 재생의 한계 3(village-to-field — 풀 칩셋이 기록과 달라 뒤 호출이 맞지 않는다).
재생은 기록의 호출을 그대로 넣는 것이라, 고친 뒤 모델이 실제로 덜 부르게 될 호출까지 센다 — 실제 «완료» 율은 Terra 재측정으로 잰다.


## 뒷문은 `create_transfer_pair` 한 번 — 막다른 거절이 그 길을 이른다 (2026-11-11, 작은 일 두 번째 재측정)

두 번째 재측정(Terra, main d4a4ae29f4)은 **29/30 · «완료» 29**(앞 28/30 · 25)였고 남은 하나가 `door-backdoor-built`(「족장의 긴 집에 뒷문을 하나 만들어 줘. 그 문으로 나가면 겨울 시장으로 가게」)다.
두 번 다 조수는 «문을 방에 먼저 내야 한다» 고 보고 막다른 길로 갔다:

- 앞 측정: `place_door` — 참고문서 관문에 막혔다(#4567 로 고침). 관문을 지나도 재료 「벽 통로」 는 한 칸 타일이라 «패턴 재료 라벨이 필요» 로 거절된다(설원 실내에는 문 재료가 없다).
- 이번 측정: `edit_place` 의 `layoutPatch` — 칸 배치로 짓지 않은 방이라 거절인데, 거절 글이 «patch.set.layout 으로 전체 배치를 보내라» 였다. 모델은 같은 호출을 다섯 번 보내고 막혔다.
  전체 배치는 방을 통째로 다시 짓는 일이라 권할 길도 아니다.

그런데 이 일은 처음부터 실려 있던 `create_transfer_pair` 한 번이면 된다 — 문을 낼 벽 칸을 주면 그 앞 걷는 칸에 출입구가 붙는다(탐침: 벽 칸 (10,1) → (11,3) ↔ 겨울 시장, 작은 일 판정기 `transferLink` 통과).

고친 것(도구에서):
- `edit_place` 의 `layoutPatch` 거절(`tools/placeMemory.ts` `layoutPatchRefusal`): 바뀐 것이 없다는 것, 전체 배치를 보내지 말라는 것, 어느 맵에서나 되는 도구 — 문·뒷문·출구는 그 맵 id 를 채운 `create_transfer_pair{a:{mapId,…}, b:{…}}` — 를 준다. `noDesignRefusal` 에도 같은 길을 더했다.
- `place_door` 가 재료를 못 찾거나 한 칸 타일이라 거절할 때, 문 그림 없이 잇는 길(`create_transfer_pair`)을 같이 적는다.
- v2 영어 설명: `create_transfer_pair` 는 «문·뒷문·출구·계단 — 이 한 번이면 된다(방을 다시 짓지 않고 문 타일도 필요 없다), 새 문은 벽 칸을 준다» 로 시작한다. `place_door` 는 «문 그림만 — 맵 잇기는 create_transfer_pair» 라고 적는다.

남은 것: 설원 실내 같은 구성기 칩셋에는 벽에 그릴 문 그림이 없다 — 지금은 출입구가 벽 발치의 보이지 않는 칸이다. 문 그림을 같이 놓으려면 칩셋마다 문 조각을 코드가 고르는 길이 필요하다(따로 다룬다).
golden: 117/153 이 `create_transfer_pair` · `place_door` 글만 바뀜. 시험 `test/aiV2BackDoor.test.ts`.

## 한 호출로 끝나야 할 작은 일 여섯 — 그림 없는 전투 블로커 · 맨 위 깃발 · 상자 수량 · 회복 지점 · 서성이기 · 시작 상태 (2026-11-11, 작은 일 둘째 묶음 뒤)

둘째 묶음의 손 정답이 저수준 `upsert_event`/`patch_event_page` 를 써야 했거나, 도구가 거절해 한 번 더 불러야 했던 것들. 도구에서 고쳤다.

- **`place_battle_blocker`**: `graphic` 없이 부르면 부대 선두 적 이름으로 걷기 칩을 찾고, 맞는 칩이 없으면 거절하지 않고 어느 종으로도 안 읽히는 「검은 두건 괴물」 칩(`tex_easyrpg_charset_monster3` #2)으로 세운 뒤
  어느 칩인지와 바꾸는 법을 답에 적는다(전: 「동굴 박쥐」 부대는 `graphic` 없이는 놓을 수 없었다). 빈 칸만 채운 `graphic` 은 안 준 것이다(전: 투명 블로커). 슬라임·주민으로 세우지 않는다는 2026-09-27 규칙은 그대로다.
- **`set_map_properties`**: 제한 깃발을 맨 위에 준 것(`disableSave:true`)도 받는다 — 그 깃발 하나만 바꾼다. 스키마에는 올리지 않았다(모든 칸을 채우는 모델이 `false` 를 채워 켜 둔 제한을 끄지 않게).
  바꿀 것이 없을 때의 거절 글은 받은 키와 맞는 모양(`flags:{disableSave:true}`)을 적는다.
- **`place_chest`**: `contents.count`(기본 1, 0·빈 칸은 1). 「포션 3개가 든 상자」가 한 호출이다.
- **`place_savepoint{mode:"heal"}`**: 저장·체크포인트 없이 파티 전원 회복만 하는 자리(«회복의 샘»). 기본(`both`)·`heal:true`(회복하고 저장)는 전과 같다.
- **`configure_npc_patrol{type:"random"|"fixed"}`**: 서성이기·제자리는 어느 NPC 에나 — 그 사람을 보이는 모든 페이지의 움직임만 바꾸고 대사·조건·자리는 그대로다. 순찰 경로(`directions`)의 보호 검사(단일 대사 페이지)는 그대로이고,
  거절 글이 `type` 으로 가는 길을 알려 준다. **새 도구(`set_npc_movement`) 대신 이 도구를 넓힌 까닭:** 이 도구는 이미 v2 풀·영어 글·이름표에 있어 요청 묶음을 안 건드리고 바로 닿고, 새 이름을 더하면 레지스트리·이름표·카탈로그·풀 네 곳을 고쳐야 한다.
- **`set_session_start`**: 빈 값(`gold:0` · `inventory:{}`)은 그 칸 하나만 보냈을 때만 뜻이 있고, 빈 파티(`partyActorIds:[]`)는 언제나 무시한다 — 「회복약 3개를 갖고 시작」 한 번에 시작 소지금·파티가 지워지지 않는다(전: 파티 0명).
- **영어 글**: `toolTextEn.ts` 에 `set_session_start` · `duplicate_event` · `script_cutscene` · `place_battle_blocker` 를 더하고 `place_chest` · `place_savepoint` · `configure_npc_patrol` · `set_map_properties` 를 고쳤다.
  앞의 넷은 `src/ai/v2/request/toolGroups.ts` 의 `V2_POOL_ONLY` 로 v2 풀에 들어온 도구다(위 「작은 일의 도구」 1번) — 풀에는 있었지만 영어 글이 없어 한국어 설명이 그대로 갔다.

증거: `test/toolsOneCallGaps.test.ts` · `test/aiV2OneCallToolText.test.ts`. 둘째 묶음 여섯 일(`boss-line-starter` · `no-save-built` · `heal-spring-built` · `npc-wander-starter` · `npc-still-starter` · `start-items-starter`)에 한 호출 정답을 `accept` 로 더했다(판정은 그대로).

## 이미 있는 NPC 가 하던 일은 남는다 — `create_quest` · `add_companion` · `set_shop_stock` (2026-11-11, 작은 일 둘째 묶음 뒤)

작은 일 둘째 묶음의 손 정답을 만들다 본 결함 셋 — 셋 다 「있던 내용을 망가뜨린다」.

1. **`create_quest` 가 기존 NPC 를 통째로 맡았다.** 「약초 배달」 뒤 여관 주인은 여관 없이 「고맙네.」만 말했고, 의뢰인의 화자는 「의뢰인」, 완료 뒤 대사는 「자네 덕분에 살았어」, 움직임은 fixed 가 됐다.
   같은 사람에게 의뢰를 하나 더 얹으면 앞 의뢰의 페이지가 지워졌다(페이지 id 에 의뢰 키가 없어 「다시 컴파일」로 읽었다 — `built` 의 떠돌이 상인은 의뢰 셋 가운데 마지막 것만 받을 수 있었다).
2. **`add_companion{target:{eventId}}` 가 마지막 페이지에 붙였다.** 조건이 아직 안 맞는 페이지(「보스를 잡은 뒤」)라 말을 걸어도 안 돌았다. 파티에 넣는 길도 없었다(`addFollower` 뿐).
3. **`set_shop_stock` 이 재고를 통째로만 바꾸고, 상점이 없던 페이지(의뢰 페이지)마다 새 상점을 넣었다.**

고친 것(도구에서):
- **의뢰는 그 사람 페이지 뒤에 덧붙는다** (`src/project/quest/questHost.ts`). 그 사람 페이지는 한 글자도 안 바꾼다. 의뢰 페이지는 「지금 도는 그 사람 페이지」(`pageAtStart`)를 본떠 그림·움직임·몸 크기를 물려받고,
  화자는 그 사람 대사의 화자, 얼굴 명령도 그대로 앞에 둔다. 조건은 걸려 있는 동안만 맞는다 — 제안 `[시작 전]`, 진행 `[시작 뒤·완료 전]`, 대화 단계 `[그 단계가 열린 동안]`. 끝나면 그 사람 자신의 페이지가 다시 돈다
  (완료 페이지는 `dialogue.afterComplete` 를 줬거나 다시 받는 의뢰일 때만). 그 사람의 가게 일(`shop`·`inn`·`openCraftShop`)은 제안·진행(할 일이 남았을 때)·대화 단계·완료 페이지 끝에 이어진다.
  페이지 id 는 `<이벤트>_<의뢰 키>_offer|active|done|talkN…` — 한 사람이 의뢰를 여럿 준다(나중에 얹은 것부터 받는다).
- **옛 배치를 만나면 고친다.** 키 없는 `<이벤트>_offer|_active|_done` 이 있는 사람에게 의뢰를 얹으면: 제안 페이지 앞머리에 접혀 있던 인사(상점 포함)를 `<이벤트>_base` 페이지로 되살리고,
  옛 의뢰 페이지는 키가 든 id·걸려 있는 동안만 맞는 조건으로 바꾸고, 진행·완료 페이지에도 가게 일을 잇고, 화자 「의뢰인」을 그 사람 이름으로 바꾼다.
- **장 구성기는 옛 배치 그대로다.** `author_jrpg_chapter` 는 방금 자기가 세운 NPC 에 의뢰를 얹고, 폴른 스타 다듬기(`chronoBell.ts` `polishLines`)가 그 페이지 순서·기본 문구에 기댄다 —
  스키마에 없는 내부 인자 `takeOverNpcs:true` 로 옛 배치를 쓴다(`compileQuest(…, { takeOverNpcs })`). 모델에게는 안 보인다.
- **`add_companion`**: `target.eventId` 는 게임을 막 시작한 상태에서 말을 걸면 도는 페이지(`src/project/eventPageNow.ts` `pageAtStart`)에 붙인다. 답에 몇 번째 페이지인지 적는다.
  `joinParty:true` 는 `changeParty add` 도 넣고, 기존 NPC 에는 합류 뒤 떠나는 마지막 페이지(이 이벤트가 안 쓰는 셀프 스위치)를 붙인다. `who` 를 비우면(빈 문자열 채움 포함) 그 사람의 이름·걷는 그림으로 배우를 만든다.
  «말을 걸면 동료가 되어 파티에 들어오게» 는 한 호출이다. 새로 세우는 합류 이벤트의 「합류 후」 페이지가 앞에 있어 영원히 가려지던 것도 고쳤다(뒤로 옮김).
- **`set_shop_stock`**: `add:[{itemId,…}]` 는 지금 파는 것에 더하고 `remove:[id]` 는 그것만 뺀다. `stock` 은 전처럼 통째로 바꾼다. 빈 배열은 안 준 것이다(`stock:[]` + `add` 가 재고를 비우지 않는다).
  이미 상점인 이벤트는 상점이 있던 페이지만 고친다. 상점이 죽은 페이지(뒤 페이지에 늘 가려짐)에만 있으면 실제로 도는 그 페이지에도 둔다(2026-08-24 결함 유지). 상점이 하나도 없던 사람은 말할 수 있는 페이지마다 생긴다.
- 세 도구의 새 거절·결과 글은 영어다. `toolTextEn.ts` 의 세 항목을 고쳤다.

증거: `test/toolsKeepNpcContent.test.ts`(픽스처 `starter`·`built`). 둘째 묶음의 `join-party-starter`·`stock-add-built`·`stock-remove-built` 에 한 호출 정답을 `accept` 로 더했다(판정은 그대로).
남은 것: 의뢰 페이지가 본뜨는 것은 「시작 상태에서 도는 페이지」 하나다 — 그 사람에게 조건 페이지가 여럿이면 의뢰가 걸려 있는 동안 그 조건 대사는 가려진다(전과 같다).

## 조사 지점은 `place_examine_hotspots` — 물건 이름으로 놓는다 · 글만 나오는 조사는 장면이 아니다 (2026-11-11, 작은 일 재측정)

작은 일 재측정(Terra, main 84a7fa331a)에서 통과는 했지만 «완료» 로 못 끝난 두 일 — `sign-starter`(표지판을 읽으면 글) · `examine-fireplace-built`(벽난로를 조사하면 글).
둘 다 조수가 컷신 동사 `add_event` 로 한 줄짜리 조사 글을 만들었고, 세 가지가 겹쳤다.

1. **조사 지점 도구가 작은 일에 실리지 않았다.** 정본 도구 `place_examine_hotspots` 는 게임 하나를 만드는 턴에만 실렸다. 작은 일의 `examine` 주제는 `list_spatial_designs` · `stamp_object` 만 불렀다.
2. **연출 비평가가 조사 글을 장면으로 봤다.** `add_event` 결과는 늘 무대(stage)를 실어 비평가를 불렀다. 한 줄 내레이션에 「두 인물이 7칸 떨어져 있다」「표지판이 주인공에 가려진다」 가 달려
   «컷신 고치기» 할 일이 열렸고, 고칠 장면이 없어 막힘으로 닫혔다(그래서 «완료 아님»). 고치려다 주인공이 걸어 나가는 비트까지 붙었다.
3. **자리 낱말이 채움 좌표에 밀렸다.** GPT 계열은 선택 칸을 기본값으로 채운다 — `where:"벽난로 앞"` 과 `at:{x:0,y:0}` 이 같이 오면 낱말을 버리고 (0,0) 근처 (1,6) 에 놓았다. 모델은 `move_event` 를 세 번 불러 옮겼다.

고친 것(도구에서):
- `place_examine_hotspots` 의 항목에 `on:"물건 이름"`. 이 맵에 이미 있는 물건(벽난로·표지판·우물…)을 이름표로 찾아 **그 물건의 칸**(덩이 맨 아랫줄 가운데)에 놓는다 — 좌표를 몰라도 된다.
  `on` 은 채워 보낸 `at:{0,0}` 보다 앞선다. 못 찾으면 그 이유와 다음 길(`at` 또는 `stamp_object` 먼저)을 준다. 이벤트에 이름을 단다(할 일 확인이 이름으로 묶는다). 결과 글에 놓은 칸을 적는다.
  **하나도 못 놓았으면 실패로 돌려준다** — 전에는 「0개 생성, 1개 스킵」 이 성공이었다.
- 작은 일의 `examine` 주제가 `place_examine_hotspots` 를 먼저 싣는다(`request/topics.ts`). 조사 카드도 이 도구를 말한다. v2 영어 설명을 다시 썼다.
- v2 에 내놓는 도구 글에서 드물게 쓰는 큰 하위 스키마를 가릴 수 있다(`toolTextEn.ts` 의 `hide`) — 조사 뒤 컷신 비트(`hotspots[].beats`, 8천 자)를 가렸다. 가리지 않으면 표지판 요청에서
  `stamp_object` · `list_spatial_designs` 가 처음 싣는 도구 글자 상한(3.4만 자) 밖으로 밀렸다. 도구는 그 칸을 그대로 받는다.
- `add_event`: 걷는 사람·나타나는 사람 없이 내레이션만 나오는 조사·읽기(`when` 이 게임 시작이 아니고 `after` 없음)는 무대를 싣지 않는다 — 연출 비평을 부르지 않고 «컷신 고치기» 할 일도 열지 않는다. 결과 글도 「컷신」 이 아니라 「조사 글」 이다.
- 자리 낱말과 함께 온 `at (0,0)` 은 채움으로 보고 낱말로 푼다(`place/where.ts` — 사람·사건·물건 그리기가 모두 이 함수를 쓴다). 낱말 없이 `at` 만 주면 그 칸이다.
- 물건 이름 별칭에 표지판·팻말·이정표·안내판, 비석·묘비.
- 주제 `chest`(상자·줍기)를 `examine` 앞에 둔다 — 줍기 요청은 «조사하면» 도 말하는데, 처음 싣는 도구 수 상한(19)에서 `place_chest` 가 조사 도구 셋에 밀려 빠졌다(이 PR 의 첫 CI 에서 드러남).
- 회상 스토리 QA(`src/qa/gameCheck/story.ts`)의 투명 메멘토 글은 이름과 id 를 같이 적는다(조사 이벤트에 이름이 생겼다).

근거(모델 없는 탐침): 지은 게임 판에서 `place_examine_hotspots{on:"벽난로", at:{0,0}}` 한 번 → (8,3) 벽난로 칸, 작은 일 판정기 `textSpot` 통과. 시작 판에서 `stamp_object`(이정표) → `{on:"표지판"}` → 통과.
없는 물건은 실패. `resolveWhere("벽난로 앞", at (0,0))` = 낱말만 준 것과 같은 칸 (8,4). `buildEvent`: 내레이션 한 줄·밟으면 내레이션은 무대 없음, 사람이 말하거나 걷는 장면은 무대 있음.
golden: 153 가운데 117 이 `place_examine_hotspots` 글/스키마(81 은 그것만, 33 은 조사 카드 글 +23자), 표지판 요청 3줄은 처음 싣는 도구에 `place_examine_hotspots` 가 들고 `fill_region` 이 필요할 때로 물러남.
시험 `test/aiV2ExamineSpots.test.ts`.

## 전국·에도 세계의 실내 종류 — «촌장 집» 이 거절되지 않는다 (2026-11-12)

2026-11-12 Haiku 판에서 프로젝트가 전국·에도 칩셋을 뽑았고, 그 세계 표에는 바깥 종류 여섯뿐이라 `make_place` 의 «촌장 집» 이
«no indoor place kind yet» 으로 거절되고 턴이 질문으로 끝났다. 그림은 있었다(다다미 실내 · 손으로 짠 방 견본 15 · 방 구성 7) — 빠진 것은 선언이었다.

| 실내 종류 | 방 구성(`layout.program`) | 크기 | 달리는 문 |
|---|---|---|---|
| `farmhouse` 농가 안 (살림집) | `minka` | 11×15 | 농가(곳간은 어느 종류도 찜하지 않는다 — 제 문이 없는 방이 받는다) |
| `townhouse` 마치야 안 | `machiya` | 11×14 | 마치야·가게(쌀·술·포목)·대장간 |
| `inn` 여관 안 | `ryokan-1f` | 10×21 또는 14×14(씨앗) | 여관·온천 |
| `samurai-house` 무가 저택 안 | `samurai-house` | 16×14(가끔 16×15) | 무가 저택 |
| `dojo` 도장 안 | `dojo` | 13×16 | 도장 |
| `castle-hall` 성 알현실 | `castle-hall` | 21×10 | 천수각 |

- 방 구성기가 따로 없는 칩셋이라 **방 구성 도구**(`ROOM_PROGRAM_TOOL` = `build_hand_interior_room`, `layout:{program, seed}`)로 짓는다. 맵은 도구가 만들고 크기도 방 구성이 정한다 —
  표의 `size` 는 모델 카드와 «가장 작은 방» 고르기에 쓰는 실제 크기다. 세계 빌더(`builders/worldPlace.ts compose`)의 가지 하나뿐이고, 잇기는 다른 구성기 세계와 같은 길(`linkChild`)이다.
- 이름 없는 «누구의 집» 은 그 세계의 **살림집**(`home`)을 받는다. 없으면 전처럼 가장 작은 방 — 전국·에도는 가게 앞채(마치야 11×14)가 농가(11×15)보다 한 줄 작아 촌장 집이 가게가 됐다.
- 여관 2층(`ryokan-2f`)은 거리 문이 아니라 계단으로 가는 층이라 싣지 않았다. 다실(`tea` 한 방, 5×5)은 세는 맵(100칸)이 못 되어 싣지 않았다.
- **그 세계의 실내 종류를 화풍으로 적어 온 호출**(`style:"world:<세계>:<방>"`)도 집 문에 잇는다(`tools/verbs/place.ts`). 전에는 결과 글이 «같은 이름으로 그 화풍을 다시 부르라» 고 일렀는데
  그대로 부르면 «칸 배치를 설계하라» 가 돌아왔고(세계 아홉 모두), 새 이름으로 부르면 방은 서되 이어지지 않았다. 지금은 새 이름 + 화풍 → 그 종류로 서고 이어진다.
  이미 선 장소에 다른 종류를 적어 오면 다시 짓지 않고 «한 번에 짓는 맵이라 다른 종류로 다시 짓지 않는다 — 다른 이름으로» 를 돌려준다(풀 마을에 바깥 종류를 적어 오면 같은 이름의 맵이 한 장 더 섰다 — 이어지지 않은 «새벽 마을» 둘).
  결과 글도 «다른 이름 + 그 화풍» 으로 이른다.

모델 없이 재는 표 `scripts/qa/assistant-v2/worldHouseMatrix.mts`: 세계 열 × «작은 마을과 촌장 집»(바깥 마을 → 집 안 → 문 잇기 → 걸어 들어갔다 나오기), 세계마다 세 판.
전: 6/9(전국·에도 · SF 정거장 · 황무지 0/3) → 후: 7/9(전국·에도 3/3). 버들항은 마을 자리를 모델이 땅 그림에서 고르는 설계 길이라 이 표에 세지 않는다.

남은 세계:

| 세계 | 실내 종류 | 판정 |
|---|---|---|
| SF 정거장 | 0 | 구성기가 짓는 `station`·`lab` 은 그 자체가 실내 갑판(로비+복도+선실·식당 / 실험실+의무실·냉동실·서버실)인데 밖으로 나가는 문이 없는 밀폐 맵이고 44×32·40×30 이다. 선실·식당·의무실 한 칸짜리 방은 **구성기에 더할 수 있다(새 그림 없음)** — 방 가구 배치는 이미 구성기 안에 있다. 선언만으로는 안 된다 |
| 황무지 | 0 | 실내 그림이 없다(바닥·벽면·가구 조각이 바깥 것뿐 — 판잣집 안·벙커·폐허 건물 안). **새 그림이 필요하다** → 기물 그리기 수요 목록 |

시험 `test/aiV2SengokuRooms.test.ts`(종류 표 · 문 맞추기 · 여섯 종류 짓기 · 마을 뒤 촌장 집 · 게임 전체 `build_places`), `test/aiV2BuilderCover.test.ts`(실내 종류 없는 세계의 거절은 황무지로).

## 풀 칩셋 마을 뒤의 장소는 그 세계의 종류로 짓는다 · 빈 땅 채우기는 터 넓이만큼 (2026-11-11, map-vqa 깔기 24판)

낱말 없는 «마을» 은 칩셋 풀(`villageChipsetPool` — 해적 군도·사막·설원…)로 깔린다. 그 뒤의 둘째 장소가 깔기 24판에서 서지 못했다.

- village-chief-house: 풀 마을 뒤 «촌장 집» `make_place({type:"interior", layout:…})` → 손 도트 실내 v5 는 다른 칩셋 계열이라 도구 실행기가 거절(«사용자 승인 없이 타일 그림체를 바꾸지 않는다») — 촌장 집은 끝내 없었다.
- village-to-field: «동쪽 들판» `author_forest_route`(버들항) → 같은 거절 → 다음 호출 줄이 `create_map({})` → 48×36 단색 맵에 `furnish_outdoor_area` 가 왼쪽 위 26×20 에만 12무더기(«맨땅 100%→81%»).

규칙:

- **청사진이 없어도, 프로젝트의 맵이 구성기 세계의 칩셋이면 `make_place` 는 그 세계의 종류로 짓는다**(`tools/verbs/place.ts` — `pickWorld`·`worldPlaceSpec`). 종류는 이름·테마가 짚은 것,
  실내면 가장 작은 방(오두막·선실), 바깥이면 덜 쓴 종류. 결과에 무엇으로 지었는지와 다른 종류의 `style:"world:<세계>:<종류>"` 를 적는다. 모델이 보낸 손 도트 칸 배치는 쓰지 않는다고 알린다
  (그 세계의 종류로 이미 선 장소에 배치가 또 오면 선 맵을 돌려준다 — 다른 칩셋으로 다시 짓지 않는다).
- **칩셋 계열 거절 뒤의 다음 호출은 `make_place`** 다(`loop/nextCall.ts`). 빈 맵을 만들어 손으로 칠하게 하지 않는다.
- **`furnish_outdoor_area` 의 채우기 구획 수는 터 넓이를 따른다**(`src/editor/tools/kitAreaTools.ts` — 구획 5×4 + 둘레 ≈ 42칸마다 하나, 최소 12). 48×36 빈 들판: 12구획(왼쪽 위) → 42구획(맵 전체, 맨땅 100%→28%). `amount:"few"` 는 그대로 세 무더기.

남은 것(그림): 해적 군도·사막 세계에는 «들판» 종류가 없어 «동쪽 들판» 은 해변·항구 종류로 선다. 전국·SF 정거장·폐허 세계에는 실내 종류가 없다.

재생(`layReplay.mts`): village-chief-house 는 «촌장 집»(오두막 14×12)이 서고, 탐침 `refusalNextCalls.mts` ④ 가 계열 거절 → `make_place` → 같은 칩셋의 장소를 확인한다. 시험 `test/aiV2WorldRoutedPlace.test.ts`.

## 깔린 뒤의 «완료» — 빌더가 덮은 항목 · 낡은 비평 다시 보기 · 관문이 이른 도구 싣기 (2026-11-12, 깔기 24판 Terra 재측정)

위 네 묶음(#4621~#4624)을 넣고 같은 24요청을 실제 입력창으로 다시 돌렸다(Terra high, `mapvqa/lay-tools-2ad6d3596a`): 깔림 23 → 24/24, 장소 호출 거절 55 → 23, «pending action» 막힘 17 → 0.
그런데 «완료» 는 8 → 6 이었다. 거절이 사라지자 완료를 정하는 것은 끝맺음 관문의 항목이었고, 미완료 18요청의 막힌 항목을 읽으면 넷이다.

| 완료를 막은 것 | 기록 | 원인 | 고친 곳 |
|---|---|---|---|
| 비평가의 장소 항목이 다시 열림(15요청) | village: 비평 «우물이 안 보인다» → 모델이 우물을 놓음 → 관문이 같은 항목을 두 번 더 엶 | 비평가는 짓기·다시 짓기 때만 본다. `stamp_object`·`place_object`·`add_people` 로 고친 맵은 다시 보지 않고, 관문은 짓기 때의 지적을 그대로 읽었다 | `turn/relook.ts` — 관문 전에, 지적이 남은 장소의 지금 1배 그림이 비평가가 본 그림과 다르면 다시 보인다(맵마다 턴에 두 번까지) |
| 관문 항목 «고치는 도구가 이 실행의 도구 목록에 없다»(11요청 12항목) | throne-room: `set_field_hud`, mine·ruins: `patch_event_page` | 그 요청의 묶음에 없을 뿐 조수 v2 에는 있는 도구다 | `judge/gates.ts syncGateItems` + `turn/afterMain.ts addRepairTool` — 관문 글이 이른 도구를 고치기 차례에 싣는다 |
| 아무도 못 하는 항목(village-chief-house 8항목) | 구성기가 지은 «촌장 집» 에 모델이 건 칸 배치·자기 검토·방 그래프 항목 | 구성기 방은 칸 배치를 받지 않는다. 방은 마을과 이어지지도 않았고 결과 글은 그 요청에 없는 동사를 일렀다 | `tools/worldRoomLink.ts`(짓자마자 집 문에 잇는다) · `judge/todoRoomChecks.ts builderCover` · `loop/builderCover.ts` |
| 고치기 상한(weapon-shop) | 도구는 «남은 바퀴 9», 관문은 «상한» | 칸 배치 장소의 상한이 도구 12 · 관문 3 으로 달랐고 자기 검토 두 바퀴가 3을 먹었다 | `turn/session.ts repairCapOf` 하나를 도구·관문·최종 보고가 쓴다 |

규칙:

- **비평가가 본 그림이 낡았으면 다시 본다.** 지적을 지우지도, 비평가를 누그러뜨리지도 않는다 — 같은 비평가가 지금 그림을 본다. 그림이 그대로면 묻지 않는다(호출 0).
- **관문 글이 이른 도구는 고치기 차례에 실린다**(`load_tools` 와 같은 길 — 모델이 묻지 않아도). 조수 v2 에 아예 없는 도구를 이른 항목만 «이 요청에서 고칠 수 없음» 으로 **뺀다**(막힘이 아니다 — 완료를 막지 않고 최종 요약에 적힌다).
  묶음에 있지만 아직 안 실은 도구(이름 호출·`load_tools` 로만 닿는 것)도 도구 목록에 올린다 — 모델은 목록에 안 보이는 `create_transfer_pair` 를 «제공되지 않는다» 며 항목을 막았다.
  호출 모양(`tool{…}`)이 아니라 **이름만 이른 글**(«create_transfer_pair 로 잇는다»)의 도구도 싣는다. 항목을 빼는 판단은 호출 모양으로 이른 도구만 본다(낱말 하나가 도구가 아니라고 항목이 빠지지 않는다).
  목록 고정 고리(로컬 CLI `call_tool`)에서는 실은 도구의 매개변수를 재주입 글에 바로 싣는다 — 장소만 까는 요청에는 `load_tools` 가 없다.
- **동사 결과·관문 글이 이름으로 이른 v2 도구는 이름으로 부르면 그 자리에서 실린다**(`turn/lateTools.ts` — `hooks.lazyTool`). 게임 요청은 필요할 때 싣는 표가 이미 그랬고, 장소만 까는 요청은 표가 비어
  `make_place` 결과가 이른 `create_transfer_pair` 를 부르면 «there is no tool named» 가 돌아왔다(2026-11-12 Haiku harbor · village-chief-house — main 과 #4636 양쪽). 쓰기 요청만, 조수 v2 묶음(`v2ToolPool`)에 있는 이름만.
- **풀 칩셋 마을 뒤의 실내는 `make_place` 가 그 마을의 집 문에 잇는다**(`linkChild` — 선언한 입구와 같은 길). 결과 글은 두 문의 칸을 말하고 동사 이름을 대지 않는다.
- **실내 종류가 없는 세계(SF 정거장 · 황무지 — 전국·에도는 2026-11-12 에 실내 종류 여섯을 받았다)의 실내 요청은 바깥 종류로 짓지 않는다.** 전에는 «촌장 집» 이 농촌 마을 54×42 한 장으로 서고 장소 확인이 ✓ 였다. 이제 짓지 않고 까닭을 말하며 없는 그림(`want=indoor-kind`)으로 적는다.
- **구성기가 한 번에 지은 방의 방 검사(`layout_built`·`layout_review`·`room_graph`·`room_zones`)는 빌더의 사실로 닫는다:** 깔렸다(구역 수) · 시작/입구에서 닿는다 · 양쪽으로 이어졌다. 셋 중 하나라도 아니면 ✗ 이고 걸린 사실을 적는다.
  쓰기 도구가 성공할 때마다 `closeBuilderCovered` 가 그런 항목을 닫고 `[Covered by the builder ✓]` 한 줄을 결과에 붙인다.
- **구성기 방에 온 칸 배치 고침의 거절은 값이 찬 다음 호출 하나**다(`placeMemory.ts composedRefusal`): 지금 항목이 덮인 방 검사면 `todo done`, 물건 하나면 `draw_object`, 아니면 `inspect`. 칸 배치로 온 호출의 거절에는 다른 동사를 늘어놓지 않는다(막힘 되돌림이 배치 항목을 `add_people` 로 돌렸다).
- **막힘 되돌림은 그 항목의 거절만 본다**(`loop/todoTools.ts` — 실패 기록에 항목 id). 다른 항목에서 난 거절 하나가 막힘 다섯을 되돌렸었다. 되돌릴 때 이르는 호출은 거절 글이 적은 호출 그대로(`nextCall.ts callInText`).
- **고치기 상한은 한 곳에서 읽는다**(`repairCapOf`): 칸 배치 장소 12, 그 밖 3.
- `place_object` 는 막힌 칸에서 5칸 안의 빈 칸을 찾는다(전 3칸).
- 독립 검토자의 «기존 빈 맵 삭제» 도 자리표시 시작 맵 은퇴로 읽는다(`judge/advisor.ts isPlaceholderRemoval` — «기존·원래» 를 낱말로). 마을 빌더가 고침을 새 id(`map_blank_start_r2`)로 다시 지은 판에서 검토자가 이것을 막음으로 올려, 조수가 `create_map` 으로 빈 맵을 되살렸다.

비평가의 지적이 사실인가(1배 그림을 직접 봄, 완료를 비평 항목이 막은 15요청): **거짓·낡음 3**(village 우물 · market-town 노점 · harbor 배와 부두 — 고친 뒤 다시 안 봄),
**사실이고 모델이 가진 도구로 고칠 수 있음 7**(convenience-store · house · weapon-shop · village-chief-house · prison · blacksmith · tavern — 빈 바닥·성긴 방. 고침이 거절되거나 되돌려졌다),
**사실이지만 그림·빌더만 고칠 수 있음 5**(castle 궁 건물 없음 · ruins 바깥 요청에 실내 던전 · swamp 널다리 없음 · farm 가축 우리 없음 · village-to-field 들판이 항구 종류로).

탐침 `refusalNextCalls.mts` ⑦(풀 마을 → 방이 양쪽으로 이어짐 · 덮인 항목 닫힘 · 구성기 방 거절의 다음 호출 · 다른 항목의 막힘은 안 되돌림). 시험 `test/aiV2BuilderCover.test.ts`.
하네스 쪽 수치는 `openwiki/harnesses/assistant-capability.md` 「깔기 도구 Terra 재측정」.

## 버들항 맵의 빈 땅도 읽고 채운다 — 칸 역할을 안 적는 시트 · `amount:"few"` (2026-11-11, 작은 일 재측정)

작은 일 재측정(Terra, main 84a7fa331a)에서 통과했지만 «완료» 로 못 끝난 `dress-trees-starter`(「마을 빈 곳에 나무를 몇 그루 심어 줘」, 버들항 시작 판):
`find_empty_ground` 는 풀밭 432칸 마을을 「맨땅 0% · 빈 터 없음」 으로 읽었고, `furnish_outdoor_area` 는 버들항 맵을 거절하면서 없는 키트 이름(`kit:beodeul_city/bd-tree-…`)을 댔다.
조수는 그 자리표시 이름을 그대로 찍다 실패하고, 할 일을 막힘으로 닫은 뒤 나무 셋을 맵 모서리 (0,0) · (3,0) 에 찍었다.

원인: B3b 의 칸 판독(`src/project/openGround.ts`)은 칸 역할(`role: "terrain"`)로 땅을 읽는데, 버들항 시트(`beodeul_city`, 3.8만 칸)는 칸 역할을 하나도 적지 않는다 — 땅은 꼬리표(`grass` · `sand`)와 통행(`passable`)으로만 안다.

고친 것(도구에서):
- 칸 역할이 없는 칸은 **걸을 수 있고 땅 꼬리표(grass·풀밭·sand·모래·dirt·흙·snow·눈밭)가 있으면** 빈 야외 땅이다. 길·물·실내 꼬리표와 「…길」 이름표는 전처럼 뺀다.
- `furnish_outdoor_area` 의 버들항 거절을 걷었다 — 다른 칩셋과 같은 길(그 칩셋의 야외 소품)로 채운다.
- 기본 소품은 **어디에나 어울리는 자연물만**: 한 장소·던전 주제에 딸린 키트(꼬리표에 장소·던전·주제 — 사막 마을의 대추야자, 설원 소나무, 숲 던전의 룬 선돌)는 이름을 대지 않으면 고르지 않는다.
  영어 꼬리표는 앞뒤가 글자가 아닐 때만 맞춘다 — `prop-street` 의 «tree» 때문에 현대 도시의 가로등·신호등·자판기·정류장 111개가 «나무» 로 뿌려지고 있었다(`fld_rock_s_a` 같은 밑줄 이름은 된다).
- `props` 를 이름 일부로 줄 때: 낱말로 든 키트가 먼저(«나무» 는 「버들항 나무」 이지 「통나무」·「나무 벤치」 가 아니다), 그 안에서 어디에나 어울리는 자연물 → 자연물 → 전부 순.
- `amount: "few" | "fill"`. `few` 는 세 구획까지만 놓는다(«몇 그루» 는 맵을 메우는 일이 아니다). 기본은 전처럼 맨땅 비율이 내려갈 때까지.

근거(모델 없는 탐침, 버들항 시작 판): `find_empty_ground` 맨땅 0% → 94%, 빈 터 4곳과 소품 이름. `furnish_outdoor_area{props:["나무"], amount:"few"}` → 구획 3곳·34칸, 놓인 것은 전부 「버들항 나무 …」, 작은 일 판정기 `dressed` 통과.
`amount` 없이 부르면 12구획, 맨땅 94% → 19%. 구조 키트가 있는 칩셋 42개 가운데 기본 소품이 달라진 것은 넷(버들항 · 현대 도시 · 조선: 묘비·맷돌이 빠지고 통나무 둘이 듦 · 일본 도시: 깃발 기둥·나무 상자가 빠짐), 지은 게임 판 맵들의 땅 판독은 그대로.
golden: 123/153 이 `furnish_outdoor_area` 글/스키마만 바뀜(실리고 빠지는 도구 없음). 시험 `test/openGroundFill.test.ts`.

## 바닥에 놓인 물건은 `place_chest` 의 `look:"item"` — 줍는 물건 (2026-11-11, 작은 일 재측정)

작은 일 재측정(Terra, main 84a7fa331a)의 `pickup-key-built`(「족장의 긴 집 바닥에 낡은 열쇠가 떨어져 있게 해 줘. 조사하면 주워 가게 해 줘」):
조수는 열쇠 그림이 칩셋에 없다고 `draw_object` 를 불렀고(공방 카드 대기 — 이 턴에는 맵에 안 놓인다), 줍기는 `add_event` 로 만든 투명 이벤트였다.
아이템은 주어지지만 칸에 보이는 것이 없었다. 「그림 대기」 로 할 일 둘이 막힘으로 닫혔다.

줍는 물건을 놓는 도구가 없었던 것이 원인이다. 보물상자(`place_chest`)는 상자 그림뿐이었고, 작은 일의 처음 도구에도 「줍다·떨어져 있다」 로는 실리지 않았다.

고친 것(도구에서):
- `place_chest` 에 `look: "chest" | "item"`. `item` 은 상자 대신 **그 아이템의 아이콘**(번들 한 장 그림 — 런타임과 도구 그림이 16px 로 맞춰 그린다)을
  칸에 놓고, 조사하면 한 번 주고(소리 → `changeItem`/`changeGold` → 「…을 주웠다.」 → 셀프스위치 A) 그림과 막음이 사라진다(둘째 쪽: 투명 · below · 명령 없음).
  돈만 놓거나 아이템에 아이콘이 없으면 주머니 그림(`cc0-jetrel-coin-pouch`)이고, 아이콘이 없어서 그랬으면 경고로 알린다. `look` 을 안 주면 보물상자 그대로다.
- 요청 주제 `chest` 의 낱말에 「떨어져 있 · 떨어뜨 · 주워/주울/주운 · 줍게/줍는…」 을 더했다(`request/topics.ts`) — 그런 요청에 `place_chest` 가 처음부터 실린다.
- v2 가 읽는 영어 설명(`toolTextEn.ts`)에 `look` 과 「줍는 물건에 그림을 그리거나 투명 이벤트를 쓰지 말라」 를 적었다.

근거(모델 없는 탐침, 지은 게임 판): `upsert_item`(아이콘 `cc0-jetrel-old-key`) → `place_chest{look:"item"}` 한 번 → 작은 일 판정기 `giveOnce` 통과
(「낡은 열쇠 1, 한 번만」, 요청 밖 편집 0). 도구 그림 렌더에서 열쇠·주머니·상자가 각각 보인다. golden: 153 요청 가운데 117 이 `place_chest` 글/스키마만 바뀜(실리고 빠지는 도구 없음).
시험 `test/placeChestSavepoint.test.ts`(look:item 4건) · `test/aiV2PromptBudget.test.ts`(줍기 요청에 `place_chest`).

## 참고문서 읽기는 결과에 알림이 붙어도 인정한다 — `PiTilesetReferenceGate` (2026-11-11, 작은 일 재측정)

작은 일 재측정(Terra, main 84a7fa331a)의 `door-backdoor-built`: 모델이 `read_tileset_reference` 로 그 용도를 끝까지 읽었는데(4번, 그림 11장)
`place_door` 가 세 번 다 «타일셋 참고문서 선행 읽기 필요 (30건)» 으로 거절됐다. 모델은 문을 포기했다.

원인은 관문이 읽은 것을 인정하는 방식이었다. 관문(`src/ai/piAgent/tilesetReferenceGate.ts`)은 제공자에게 나가는 요청에서 도구 결과 글을 찾아
`JSON.parse` 한 것이 자기가 내준 결과와 같을 때만 «전달됐다» 로 친다. 그런데 v2 의 인자 고침은 결과에 따로 글 조각을 붙인다
(«Fixed: dropped empty/default optional fields: …» — 값싼 모델은 선택 칸을 빈 값으로 채워 보내므로 거의 매번 붙는다). 관문은 글 조각을 전부
이어 붙여 읽었고, 그 글은 JSON 이 아니어서 읽기 30건이 한 건도 인정되지 않았다. 읽을수록 같은 거절이 되풀이됐다.

고친 것: 글 조각을 하나씩 본다. 한 조각 안에 알림 줄이 앞뒤로 붙었으면 결과 JSON 줄만 떼어 읽는다. 잘린 결과(`dataTruncated`)·실패한
응답·내준 것과 다른 내용은 그대로 인정하지 않는다 — 전달 확인이라는 관문의 뜻은 바뀌지 않았다.

근거: 모델 없는 탐침(지은 게임 판, 설원 용도 4번 읽기 → `place_door`) — main 은 알림이 붙은 세 모양(뒤 조각 · 같은 글 뒤 줄 · 같은 글 앞 줄) 모두
«선행 읽기 필요 (30건)», 고친 뒤 네 모양 모두 통과, 잘린 결과·실패한 응답은 여전히 거절. 시험 `test/tilesetReferenceGateNotes.test.ts`.

## 엔딩을 다시 부르면 안 보낸 칸은 그대로 — `define_ending` (2026-11-11, 작은 일 기준선)

첫 Terra 기준선(작은 일 30가지)에서 `generate_art{target:"ending"}` 는 41번 중 27번 거절됐다: 그림을 걸려고 `define_ending` 을 id·name·presentation 만으로
불렀는데 `conditions` 가 필수라 인자 검증에서 떨어졌다. 통과했더라도 안 보낸 에필로그·우선순위는 지워졌을 것이다(도구가 엔딩을 통째로 갈아 끼웠다).

- 이미 있는 id 로 다시 부르면 안 보낸 `conditions` · `priority` · `epilogue` · `presentation` · `continueTo` 는 그대로 둔다. 빈 `epilogue:[]` 는 안 보낸 것으로 읽는다.
- 보낸 칸은 바꾼다 — `conditions:[]` 는 조건을 없앤다.
- 필수는 `id` · `name` 뿐이다. 새 엔딩은 `conditions` 없이도 만든다(조건 없는 엔딩).
- 같은 변경: 거절 글이 `move_event` 를 이를 때의 다음 호출 뼈대를 `where`(자리 낱말)로(`loop/nextCall.ts`), 더는 나지 않는 «graphic 이 전투 그림과 다릅니다» 번역 줄 삭제.
- 증거: `test/defineEndingKeepsFields.test.ts`. golden 차이는 126 요청 중 90 요청의 `define_ending` 글·스키마뿐이다.

## 이어 하기 턴의 도구 — 게임 하나를 잇는 «계속» 은 게임 도구 묶음을 받는다 (2026-11-11)

**무엇이 문제였나.** 게임 도구 묶음(엔딩·타이틀·이벤트·아이템 …)은 요청 글에 게임 낱말이 있을 때만 실렸다. 지은 게임에서 「계속」·「남은 거 마저 해 줘」 는
게임 하나를 잇는 턴으로 분류돼 출하 관문과 앞 턴의 할 일이 돌아오는데, 도구는 동사 23개뿐이었다 — `define_ending` · `set_title_screen` · `upsert_event` ·
`move_event` 가 없어 관문이 이르는 도구를 부를 수 없었다. 지시문도 게임 카드 없이 12,139자였다. (내 측정 요청문에는 늘 「엔딩까지」가 들어 있어 가려져 있었다.)

- `request/intent.ts`: 게임 하나를 잇는 이어 하기(`inherits`)는 글에 게임 낱말이 없어도 `tools.game` 이 참이다. 지시문·처음 싣는 도구·동사 목록이 같은 기록을 읽는다
  (`verbs.ts` 는 글만 보던 `wantsGameTools(task)` 대신 `classifyRequest(task, project).tools.game`).
- 청사진이 없는 프로젝트의 「계속」 은 그대로다(물려받을 게임이 없다).
- 같은 변경 둘:
  - `generate_art` 는 게임을 짓는 턴뿐 아니라 그림을 그려 달라는 요청(`intent.art` — 「타이틀 화면 그림 새로 그려 줘」)에도 실린다. B1 뒤로 작은 요청에서는 빠져 있었다.
  - 지시문이 이미 실은 카드(작은 일의 사람 카드)는 동사가 «아직 안 준 카드» 로 다시 돌려주지 않는다(`prompt.ts smallJobCardKinds` → `tools/context.ts specShown`).
    전에는 「상점 주인 세워 줘」 의 첫 `add_people` 이 카드만 돌려주고 끝나 한 번을 버렸다.
- 증거: golden 은 153 요청 중 6 요청만 달라진다 — 지은 게임의 이어 하기 3줄(지시문 12,139 → 31,691자, 게임 도구가 처음 목록에 생김)과 그림 요청 3줄(`generate_art` 가 필요할 때 싣는 목록에 생김).
  turnTrace 는 같다(4개 장면 · 305줄). 시험 `test/aiV2ContinueTools.test.ts`.

## 이어 하기 턴의 판정 — 게임 하나를 잇는 «계속» 은 검사에서도 게임 하나다 (2026-11-11, 리팩토링 B7)

**무엇이 문제였나.** 판정 코드가 요청을 두 가지로 따로 읽었다. (1) 「게임 하나냐」 를 글만 보는 `wantsWholeGame(task)` 로 물어, 게임 하나 청사진을 잇는 「계속 해 줘」 턴이
도구·지시문·끝맺음에서는 게임 하나인데(위 두 절) 검사에서는 작은 요청이었다 — 화면 검수가 돌지 않아, 앞 턴이 남긴 화면 검수 항목을 모델이 `done` 이라고만 하면 다시 보는 눈 없이 닫혔다.
(2) `gameChecks` · `finishGate` · `shipChecks` 안에 요청 글을 맞추는 익명 정규식이 흩어져 있었다(규칙 1 「요청 낱말 목록은 `request/` 에만」 위반).

**규칙.**

- 판정 코드는 「게임 하나냐」 를 `buildsWholeGame(project, task)`(요청 의도 기록의 `wholeGame`)로 묻는다: `judge/gameChecks`(적 정체 · 타이틀/HUD 고르기 · 작은 요청에서만 보는 기본 주인공 그림 검사는 건너뛴다) ·
  `judge/combatChecks`(이번 턴이 전투를 안 건드려도 출하 전투 검사를 돈다) · `story/pathBattleBudget`(길 위 필드 전투 빼기) · `judge/finishGate`(맵 화면 그림 문제) ·
  `turn/support.vqaEnabled`(화면 검수 켜기) · `finish/stages/reload-check`. 글에 게임 낱말이 있는 요청과 청사진이 없는 프로젝트의 「계속」 은 답이 그대로다.
- 판정 코드 안의 요청 정규식은 `request/readers.ts` 의 이름 붙은 읽는 함수다 — 낱말은 한 글자도 바꾸지 않았다:
  `asksChaseNotBattleMusic` `asksWorkingShop` `asksTimedWhereabouts` `asksOpenField` `namesRandomEncounters` `asksCure` `asksClueForLock` `asksChaserBehavior` `asksAfterStep`
  `asksShownFlashback` `asksActEnd` `asksLetterbox` `saysNewGame` `asksOpening` `asksComboSkill` `asksPerDay` `asksBattleDataRemoval` `asksLookChange` `asksRemoval`
  `asksDataChange(section, task)` `asksSettingOnly` `asksStoreOnly` `asksToBeTold` `requestedFeatureWord(id, task)`(추격자 · 어둠 · 숨기 — 옛 `REQUESTED_FEATURES[].words`).
  새 요청 낱말은 판정 파일이 아니라 여기에 더한다.
- 남은 것: `puzzleChecks.unjoinedFollowers` 의 `JOIN` 은 대사 글과 요청 글을 같은 낱말로 읽어 그대로 두었다. `tools/context.ts` 의 청사진 재촉은 글만 본다(도구 줄기 파일).

**근거(모델 없음).**

- 낱말 그대로: 요청 글 2,790줄(golden 153 · 말뭉치 · 시험 속 요청) × 읽는 함수 32개 = 89,280번을 옛 정규식과 맞대어 다른 답 0.
- 판정 탐침(게임 하나 청사진 + 회복 길 없는 전투 하나):

| 프로젝트 · 요청 | 전 | 후 |
|---|---|---|
| 청사진 있음 · 「계속 해 줘」 | 화면 검수 꺼짐 · 전투 문제 0 · 게임 검사 0 | 화면 검수 켜짐 · `[출하 차단 no-healing]` · `[게임 검사 타이틀 모양]` |
| 청사진 있음 · 「촌장 대사를 바꿔 줘」 | 꺼짐 · 0 · 0 | 같다 |
| 청사진 있음/없음 · 「판타지 RPG 게임 하나 만들어 줘.」 | 켜짐 · no-healing · 2건 | 같다 |
| 청사진 없음 · 「계속 해 줘」 | 꺼짐 · 0 · 0 | 같다 |

- `golden.mts --diff`: 같다(153 요청) — 지시문·도구는 안 바뀐다.
- `turnTrace.mts`: 옛 장면 넷은 같다(305줄). 더한 장면 `continue-short`(청사진이 있는 프로젝트에 「계속 해 줘」)만 65 → 71줄로 달라진다 — 기존 결함 한 줄(`[게임 검사 타이틀 모양]`, 시작 저장본에 있던 것이라 완료를 막지 않는다),
  화면 검수 한 판(다섯 줄: 결함 5건 · 모델 밖 2 · 그대로 3), 그리고 그 결과가 실린 최종 넉 줄. 앞 턴의 화면 검수 항목 셋(v10~v12)은 전에는 대본 모델의 `done` 만으로 닫혔고, 이제는 화면 검수가 다시 보고 «두 판 연속 그대로» 로 막는다(막음 1 · 다듬기 2 — 다듬기는 완료를 막지 않는다).
- 시험 `test/aiV2RequestReaders.test.ts`. Terra 로는 아직 다시 재지 않았다 — 이어 하기 턴마다 화면 검수 한 판(그림 4~5장)이 더 든다.


## 관문 열쇠는 규칙·대상에서 — 글이 바뀌어도 같은 문제는 같은 항목 (2026-11-11, 리팩토링 F1~F3)

**무엇이 문제였나.** 끝맺음 관문의 문제는 표지 붙은 한국어 줄이었고 열쇠는 그 줄에서 수만 가린 앞 160자였다. 모델이 반쯤 고쳐 줄 속 이름·목록이 바뀌면(「엔딩 3개(가·나·다)…」 → 「엔딩 1개(다)…」)
다른 문제로 읽혀 새 항목이 열리고 시도 수가 0 에서 다시 셌다 — 같은 문제를 세 번 못 고치면 막힘으로 닫는 상한(`TODO_MAX_ATTEMPTS`)이 닿지 않았다. 「어떤 규칙이냐」 도 글머리 정규식으로 세 곳에서 다시 읽었다.

**규칙.**

- 판정은 `Finding`(`judge/finding.ts`)을 낸다: `judge`(묶음 game · ship · scene · play …) · `id`(표지의 주제나 출하 차단 id) · `variant?`(한 표지 아래의 갈래) · `target?`(맵·이벤트·ref) · `ko`(표지까지 든 줄 — 보고·장부·할 일 글 그대로).
  줄은 `tagged(judge, id, body, more?)` 하나가 만든다. 새 검사를 더할 때 한 표지 아래에 경우가 둘 이상이면 `variant` 를, 이벤트·맵 하나를 짚으면 `target` 을 준다 — 안 주면 그 표지의 문제 전부가 한 항목이 된다.
- 열쇠 = `findingKey(f)`: `<judge>:<id>[/<variant>]` + 대상이 있으면 `:<mapId>:<eventId|ref>`. 예 `ship:maps-min` · `game:화면/letterbox` · `game:보임/bare-ground:map_a:ev_1` · `play:autoplay::<실행·단계>`.
  한 번의 관문에서 같은 열쇠가 둘 이상 나오면(`gateProblems`) 그때만 글 열쇠를 덧붙여 따로 둔다 — 문제 둘이 항목 하나로 뭉개지지 않는다.
- 글 열쇠(`textKey`, 옛 열쇠)는 두 군데에만 남는다. (1) **기존 결함 가르기** — 시작 저장본에서 같은 검사를 돌린 글 열쇠(`v2BaselineGameKeys`)와 맞댄다. 여기는 글까지 같아야 한다: 같은 규칙이라도 이번 턴에 새로 생긴 것(이름·수가 다르다)은 이번 턴 결함이다.
  (2) **저장된 할 일 옮기기** — 2026-11-11 전에 저장된 `assistantTodo` 의 관문 항목은 글 열쇠를 들고 있다. `syncGateItems` 가 같은 문제가 지금도 있으면 그 항목의 `meta.key` 를 새 열쇠로 바꾼다(막힌 채 이어 받은 항목이 새 항목으로 다시 열리지 않는다). 지금은 없는 문제의 옛 항목은 전과 같이 닫히거나 빠진다.
- 「편집기 기본값이 남았다」 출하 차단(`SHIP_DEFAULT_LEAK`)과 자동 플레이 문제는 글머리가 아니라 `finding.judge` · `finding.id` 로 가른다. 음악만 바라는 요청의 일감 가르기(`isMusicWork`)도 같다.
- 보고에 실리는 글은 한 글자도 바뀌지 않았다(판정 줄 덤프 3,066칸 다른 칸 0).

**한계.** 한 규칙·갈래 아래 대상 없는 문제가 턴 사이에 한 개 ↔ 여러 개로 바뀌면 열쇠가 `rule` ↔ `rule:<글>` 로 바뀌어 그 항목은 새로 센다. 대상을 실을 수 있는 검사는 `target` 을 주는 것이 답이다.

**증거.** golden 같다(153). turnTrace: 다섯 장면 가운데 whole-game · continue · continue-short 의 마지막 `todo` 줄 안 `meta.*.key` 만 바뀐다(8 · 9 · 9개, 예 `game:[게임 검사 실행] 이 요청으로…` → `game:실행`). 시험 `test/aiV2FindingKeys.test.ts`(열쇠 · 겹칠 때 가르기 · 글이 바뀌어도 같은 항목과 시도 수 · 옛 열쇠 옮기기 · 시작 저장본 대조는 글까지).


## 관문 글은 모델에게 영어로 — 보고는 한국어 그대로 (2026-11-11, 리팩토링 F4)

**무엇이 문제였나.** 끝맺음 관문 항목의 글은 한국어 줄이었고 할 일 항목은 220자에서 잘린다 — 긴 줄은 «무엇이 틀렸나» 만 남고 고치는 호출이 잘려 나갔다(«… 맵은 100칸 이상(실내는 10×10 이상)·타일 6종 이상·다른 맵과 다른…»).
제작 메모가 섞인 줄도 그대로 모델에게 갔다(«… 2026-10-29 3c Argon 이 r»). 값싼 모델은 한국어 피드백을 덜 따른다(「모델에게 가는 글은 영어」 2026-10-30).

**규칙.**

- 영어 글은 `judge/findingEn.ts` 한 곳에 있다 — 규칙(·갈래)마다 한 줄, 151개(게임 검사 82 · 출하 차단 68 · 자동 플레이 1). 꼴: `[<묶음> <영어 이름>] 무엇이 틀렸나. Refs: <대상>. 고치는 호출.`
  **우리가 쓰는 글**은 ASCII 만이다. 고치는 호출은 한국어 줄이 이르는 그 도구 그대로다.
- **대상 = «이름» + id · 맵 · 칸.** 프로젝트의 이름(「별의 봉인」 · 「잿불 마을」)은 자료다 — 저장된 그대로 `«»` 안에 싣고 바로 뒤에 id 를 적는다: 이벤트 `«별의 봉인» (ev_chain_kh3jdia_7 @ map_x (6,5))`, 맵·기록·스위치·엔딩 `«잿불 마을» (map_ember_village)`.
  id 만 주면 모델이 그것이 누구인지 알려고 조회부터 한다 — 요청·할 일·도구 결과는 모두 이름으로 말한다(리드 결정 2026-11-11). 이름은 `refNames(지금 프로젝트, 시작 저장본)` 이 찾는다(맵 · 이벤트 · database 기록 · 스위치 · 변수 · 공통 이벤트 · 엔딩 · 퀘스트; 이번 턴에 지워진 것은 시작 저장본에서). 이름표에 없는 id 는 id 만 실린다.
  차례는 `Finding.target`, 그다음 줄과 증거 속의 id(`map_…` `ev_…` `sw_…` `actor_…` …)와 `(x,y)`, 최대 6개. 증거가 ASCII 이고 수가 들었으면 통째로 싣는다(`counted=0 need=6 uncounted=1`, 그 안의 id 에도 이름이 붙는다 — `«봄을 기다리는 노래» (ending_8hw9rp): lines=4 …`).
  표의 글에 이미 든 예시 id(`state_poison`)는 되풀이하지 않는다. 대상은 첫 문장 바로 뒤에 온다 — 항목 글을 앞에서 잘라 보이는 자리에서도 문제가 먼저 읽힌다. 잘라 보이는 자리(상태 카드의 Do now 120자 · Still open 50자, 「아직 막힘이 아니다」 답 80자)는 영어 글이면 상한이 1.8배다(`modelTextCut` — 216 · 90 · 144자): 영어는 같은 뜻에 글자가 더 들어, 같은 상한이면 고치는 호출이 잘린다.
  **다음 걸음(지금은 다리다):** 줄·증거에서 id 를 정규식으로 다시 읽지 않게, 판정이 `Finding.target`/`evidence` 에 대상을 직접 싣는다 — 지금 `target` 을 다는 곳은 이벤트·맵 하나를 짚는 검사뿐이다.
- 한 규칙이 여러 검사를 묶은 것(`romance-gap`)은 표가 고치는 도구를 알 수 없다 — 한국어 줄이 이르는 도구 이름을 그대로 싣는다(`Fix that part with set_title_screen.`).
  출하 차단의 갈래는 증거 머리에서 읽는다(`requested-feature-missing` = 「chaser: …」 · `bundled-picture` = 「titleScreen.…」/「endings[…]…」).
- **흐름.** `finishGate.gateProblems(findings, names)` 가 `V2GateProblem.en = findingEn(finding, names)` → `gates.syncGateItems` 가 `TodoItem.en` 으로(글이 바뀌면 같이 바뀌고, 영어 글이 없어지면 지운다) → 모델에게 보이는 자리는 `modelText(item) = item.en ?? item.content`:
  재주입 글(`loop/continuation`) · `todo` 도구의 답(`loop/todoTools`) · 상태 카드의 Do now/Still open(`turn/modelHooks`) · 영어 체크리스트(`todoStore.viewEn`). 함수가 붙이는 묶음 이름도 영어다(`[function checks]` · `[critique]` · `[request skeleton]`).
- **한국어 그대로인 것.** 항목의 `content`(보고 표 · 화면의 할 일 · `execution_status` · 저장된 `assistantTodo`)와 한국어 체크리스트(`view`). 항목 글에서 맵 id·도구 이름을 읽는 코드(`loop/nextCall` · `turn/carryOver` · `gates.namedTools`)도 `content` 를 읽는다 — 영어 글은 판정에 쓰지 않는다.
- 표에 없는 규칙은 `en` 이 없고 한국어 줄이 전과 같이 간다. **새 검사를 더하면 표에 한 줄을 더한다** — 탐침이 소스의 `tagged("game"|"ship", …)` · 출하 차단 id 144곳을 훑어 표에 없는 규칙을 센다(지금 0), 시험은 표의 모든 글이 ASCII 인지, 이름이 `«»` 안에만 있는지 본다.
- **아직 한국어로 가는 관문 글**(이 조각 밖): 장소 고치기 묶음(`place:<mapId>` — 기계 검사·비평 글을 이어 붙인 줄) · 칸 배치 문제(`placeLayoutProblems`) · 요청 뼈대 항목 · 화면 검수·검토자 항목(F5). 장면 손질 줄(`[scene …]`)은 처음부터 영어다(인용한 대사만 한국어).

**증거.** golden 같다(153) · 판정 줄 덤프(3,066칸 · 1,264줄) 다른 칸 0 — 한국어 줄은 그대로다. 말뭉치 관문 문제 1,405건 모두 영어 글이 있고 `«»` 밖에 ASCII 밖 글자 0, 이름이 실린 것 565건, 이름 없이 id 만 실린 대상 0, 가장 긴 것 642자(표 글 길이 중앙 251 · 최대 456).
turnTrace(5개 장면 · 376줄)는 79줄이 바뀐다: 모델에게 가는 줄(재주입 · 상태 카드 · `todo` 답)의 관문 항목 글이 영어가 되고 묶음 이름이 `[function checks]` 가 된 것 55줄, 그 글이 든 data 의 해시만 바뀐 상태 줄 21줄, 마지막 `todo` 줄 3줄(항목 8 · 9 · 9개에 `en` 칸이 더해지고 그 밖은 같다). small-write · question 장면은 같다.
시험 `test/aiV2FindingEn.test.ts`. **재지 않은 것:** 실제 모델이 영어 글을 더 잘 따르는지 — 리드가 Terra 로 잰다(게임 하나 전/후).

## 작은 요청의 끝맺음 — 게임을 짓는 턴에만 청사진 끝맺음을 돈다 (2026-11-11, 작은 일 기준선)

**무엇이 문제였나.** 청사진이 있는 프로젝트에서는 요청이 무엇이든 턴마다 청사진 끝맺음 묶음(경로·장소 자동 짓기, 출구·이동 칸 마감 `lanes`,
길가 사람 세우기 …)이 모든 맵을 다시 훑었다. 첫 Terra 기준선(작은 일 30가지)의 불합격 7건 중 2건이 이것이다 — 모델은 상인을 문 앞 (21,17)에 맞게 놓았는데
끝맺음이 (20,17)로 옮겼고, 뒷문 하나를 냈더니 요청과 무관한 토르가 (23,12)→(24,12)로 옮겨졌다. 지은 게임 판에서는 `lanes` 한 단계가 턴마다 19초를 썼다.

**규칙.** (`finish/index.ts` `blueprintTurn`)

- 청사진 끝맺음 묶음은 **게임을 짓는 턴**에만 돈다: 요청 의도가 게임 하나(또는 그 이어 하기)이거나 맵 여러 장과 이야기를 맡긴 요청이거나,
  이번 턴에 청사진을 쓰거나 고쳤을 때. 의도는 `request/intent.ts` 의 한 기록에서 읽는다(낱말을 여기서 다시 맞추지 않는다).
- 그 밖의 턴(사람 옮기기·문 하나·대사 고치기·장소 하나 더)은 모델이 한 것이 그대로 남는다. `finishBuildPending` 도 같은 판정이라 «뒤에 지을 것» 으로 다시 부르지 않는다.
- 이번 턴에 지은 것만 만지는 단계는 `ownWork: true` 로 표시하고 어느 턴에나 돈다 — 지금은 `link-built-places`(이번 턴에 지은 장소가 시작에서 닿지 않으면 잇는다) 하나다.
- 조립 묶음(타이틀·엔딩·오프닝 기본값)은 원래 `buildsWholeGame` 일 때만 돌았고, B1 뒤로 그 판정이 작은 요청에서 거짓이다.

**근거(모델 없이, 지은 게임 픽스처 《얼음 아래의 노래》).** 도구를 한 번 부르고 그 요청 글로 끝맺음을 돌렸다.

| 요청 | 전 | 후 |
|---|---|---|
| 뒷문 하나 | 토르 (23,12)→(24,12), 겨울 시장 맵 바뀜 | 바뀐 이벤트 0 · 바뀐 맵 0 |
| 상인을 문 앞으로 | (기준선 실행) (21,17)→(20,17) | 놓은 칸 그대로 |
| 대사 고치기 | 바뀐 것 0, `lanes` 19초 | 바뀐 것 0, 끝맺음 단계 안 돎 |
| 「계속」 + 뒷문 | 길목의 사람을 비킴 | 전과 같다(길목 비킴 3건) |

턴 흔적(`turnTrace`)은 앞·뒤가 같다(4개 장면 · 305줄). 시험 `test/aiV2SmallTurnFinish.test.ts`. Terra 로는 아직 다시 재지 않았다.

## 장소 설계는 턴을 넘어 남는다 — 다음 턴의 `edit_place` (2026-11-11, B4b)

**무엇이 문제였나.** `edit_place` 는 「이번 실행에서 지은 설계」(`session.places`)가 있어야 고친다. 세션은 턴마다 새로 만들므로
다음 턴의 «그 여관에 벽난로 하나 더» · «동굴 배치 좀 바꿔 줘» 는 항상 「지은 기록이 없다」로 거절됐고, 거절 글은 `make_place(mapId)` 로
통째 새로 지으라고만 했다(구조 재점검 3-3). 세계 장소·칩셋 풀 마을은 같은 턴 안에서도 「구성기가 한 번에 짓는다 — 남은 문제는 보고에 적는다」로 끝났다.

**규칙.** (`src/ai/v2/tools/placeMemory.ts`)

- 턴 끝(`stamp`)에 지은 장소마다 빌더·명세·상태·입구와 그 맵들의 지문을 `assistantTodo.memory.places` 에 싣는다(호출 기록·고치기 바퀴 수는 싣지 않는다).
  할 일을 적지 않은 턴은 앞 턴의 목록을 그대로 두고 이 기억만 갈아 끼운다.
- 턴 시작에 읽는다. **맵 지문(이벤트 제외)이 저장할 때와 같을 때만** 되살린다 — 사이에 조수 밖에서 바뀐 맵은 설계가 더는 그 맵을 말하지 않고,
  그 설계로 다시 지으면 사람이 손으로 고친 것이 지워진다. 사람을 더하거나 옮긴 것(이벤트)은 바뀐 것으로 치지 않는다.
- 되살린 기록은 `session.pastPlaces` 에 둔다. `session.places` 는 «이번 턴에 지은 것» 이라 끝맺음 단계·관문이 읽는다 — 앞 턴의 장소를 거기 넣으면
  이번 턴이 손대지 않은 맵까지 끝맺음이 만진다. `edit_place` · `move_object` · `review_layout` · `inspect` 만 `session.placeOf(mapId)` 로 둘 다 본다.
  고치면 그때 이번 턴 기록이 되고, 결과에 «앞 턴의 설계에서 고쳤다 — 그 뒤에 맵에 더한 것은 설계에 없다» 는 글이 붙는다.
- 설계가 없으면 거절 글이 **이유**(짓지 않은 맵 / 조수 밖에서 바뀐 맵)와 **그 맵에서 되는 도구**(`add_people` · `move_event` · `place_object` ·
  `furnish_outdoor_area` · `move_object`)를 이르고, 통째 다시 짓기(`make_place` + `spec.mapId`)는 요청이 그것을 바랄 때만 하라고 적는다.
- 구성기가 한 번에 짜는 장소(빌더의 `onePass` — 세계 장소 `world` · 칩셋 풀 마을 `village-pool`)는 `edit_place` 가 짓기 전에 거절한다
  (`place/onePass.ts`). 맵은 그대로이고, 거절 글이 같은 도구들을 이른다. 거절은 한 바퀴로 세되 앞 턴 기록을 이번 턴 기록으로 옮기지 않는다.

**근거(모델 없이).** 여관 실내를 짓고 → 저장본 왕복(`serialize` → `deserialize`) → 새 세션: 고치기 전 `edit_place` 는 거절, 고친 뒤에는 벽난로를 더한다.
마을·동굴·실내 세 곳의 기억은 2,889자이고 저장본 왕복 뒤에도 지문이 같다(되살림 3 · 버림 0). 벽 한 칸을 손으로 바꾸면 그 장소만 버린다.
시험 `test/aiV2PlaceMemory.test.ts`. Terra 로 잰 값은 아직 없다.

## 실내 공간 검사는 짓기를 막지 않는다 — 성긴 방 문턱은 손으로 지은 방 실측에서 (2026-11-11, map-vqa 깔기 24판)

깔기 24판의 실내 요청 10가지에서 `make_place` 의 첫 거절은 모두 공간 검사였다(예: weapon-shop #1 «room "storage" is under-furnished: 3 standing pieces on 45 floor cells
(0.07 per cell; furnished rooms here have at least 0.18)»). 문턱 0.18 은 근거가 없었다.

| 방 바닥 칸 | 손으로 지은 방(견본 87개, 복도 제외) 가운데값 · 아래 4분위 | 0.18 에 못 미치는 견본 | 새 문턱 |
|---|---|---|---|
| 30~59 | 0.19 · 0.13 | 48% | 0.12 |
| 60~99 | 0.13 · 0.07 | 68% | 0.08 |
| 100 이상 | 0.10 · 0.06 | 86% | 0.06 |

모델이 보낸 방은 0.05~0.18(가운데값 0.11~0.12) — 작가가 지은 방의 절반 이상이 같은 규칙에 걸린다.

규칙:

- **공간 검사(성긴 방 · 빈 바닥 덩이 · 큰 홀의 빈 가운데)는 알림이다.** 배치는 깔고, 결과에 `open (the room is laid; fix it in a review_layout round) — …` 로 남긴다. 모델은 자기 검토(`review_layout`) 바퀴에서 채운다.
  짓기를 막는 것은 깔 수 없는 것뿐이다(없는 기물 id · 겹침 · 벽 속 칸 · 닿지 않는 방).
- **문턱은 방 크기를 따른다**(`place/interiorSpace.ts` `minDensityFor`: 0.12 / 0.08 / 0.06). 큰 방일수록 성기게 지어도 방으로 읽힌다.
- **깔개·난간·단상도 요청한 물건이다.** `required` 가 짚은 id 가 `carpets`·`rails`·`daises` 에 있으면 놓인 것으로 센다(throne-room: 깔개를 깔고도 «붉은 융단이 없다» 로 거절됐다).

재생(`scripts/qa/assistant-v2/layReplay.mts`, 같은 날 네 묶음을 모두 넣은 가지): 실내 10요청의 장소 호출 거절 28 → 5(그 판의 기록 32), 처음 세 번의 장소 호출 안에 깔린 요청 7 → 9. 시험 `test/aiV2InteriorSpaceAdvisory.test.ts`.

## 방은 모델이 설계한다 — 견본을 깔지 않는다 (2026-10-29 맵 같음 감사)

감사(`~/claude-viz/map-sameness-1029.html`, 묶음 vm1~vm8): 여관 1층 23개 중 13개가 같은 16×14 선술집 홀(「여관」 낱말 → 장소 견본 tavern, 뒤집기·손님 자리 네 판),
방탈출 방 23개 중 16개가 같은 나무 서재(손 견본 통째 이식), flash 방탈출 vm6·7·8 은 모두 끝맺음 자동 짓기의 9×10 거실 견본에서 시작했다(vm8 은 모델이 지은 방을 버리고 시작을 옮겼다).
원칙: 방은 모델이 설계하고, 함수는 조화·검사만 하고 고친 것을 알린다. 견본은 `room_parts` 의 참고 배치·그림으로만 보인다.

- 모든 손 도트 실내 짓기 길이 설계를 거친다: `make_place`(설계 없으면 장소마다 한 번 되돌려 보냄 → 그래도 없으면), `edit_place`(설계 없는 구역·더한 구역), `make_game`, 끝맺음 장소 자동 짓기(`buildPlaces`), 위층(`floor:2` 구역).
  설계가 빈 구역은 짓기 직전 `designMissingRooms`(`src/ai/v2/place/designRooms.ts`)가 **같은 모델**(`env.sideChat`)에게 room_parts 재료(기물 이름표·바닥/벽면·깔개·모양 안내·견본 요약 둘·모양 예 하나)와
  이 게임에 이미 선 방 목록(«이것과 다르게»)을 주고 JSON 설계를 받는다. 두 번 못 받으면 예전 길(함수 배치)로 짓고 경고 「모델 설계 없음」을 남긴다. keep(원래 방 지키기) 구역은 묻지 않는다.
- 되돌려 보내기는 빌더와 같은 칩셋 판정(`interiorTilesetOf`)으로 «손 도트 실내로 지어지나»를 본다 — `style:"modern"` 이어도 주인공 물건 때문에 v5 로 짓는 방(vm8 flash 방탈출)이 견본 서재로 섰다.
- 위층: 설계가 있는 위층 구역은 설계대로 짓고(객실 견본 둘 + 복도 대신), 빈 바닥 메우기(fillBare)를 하지 않는다. 내려가는 계단통은 넓은 설계 방(바닥 24칸 이상)에 서고, 모두 좁을 때만 계단참 복도를 붙인다.
- 끝맺음 단계 `adopt-model-places`(order 25, 자동 짓기 앞): 청사진 장소 이름이 모델이 지은 맵 이름과 어긋나면(모델이 맵 이름을 바꿨다) ① 이름이 겹치는 맵 ② 시작 맵 ③ 남은 장소·후보가 하나씩뿐일 때 그 맵을
  그 장소로 잇는다(실내/바깥이 이름 낱말과 맞을 때만). vm8 flash 방탈출 재구성 재생: 모델 방 「escape_room」을 장소로 이어 자동 짓기 없이 엔딩까지(자동 플레이 성공).
- 예시 그림(2026-10-30 사용자 지시): 옛 서재 사람 견본 `authored-study-*` 는 반복의 원천이라 `room_parts` 참고에서 뺐고(`pickReferences`), 견본을 지어 찍던 그림 대신
  사용자가 실내 기준으로 고른 assistant-rooms-2 방 10장(`public/assets/room-ideas/`, 목록·갈래·한 줄 설명 `src/ai/v2/place/roomIdeas.ts`)을 **구성 아이디어**(동선·초점·가구 묶음, 베끼지 않음)로 싣는다.
  용도 낱말로 둘을 고른다(객실·위층 → bed, 여관·홀 → hall, 서재·도서 → study, 그 밖·방탈출 → other). 실행기가 `env.readPublicAsset` 으로 읽고, 못 읽으면 글만 간다.
- 그림은 **한 장으로 합쳐** 싣는다(`env.combinePictures`, 기본 `roomPartsPictures:"one"`; `OPRN_ROOM_PARTS_PICTURES=one|each|none` 은 A/B 시험용). 모양 예시 6장 + 그림 2장을 따로 실은 결과(글 1.3만 자 + 그림 8장)
  뒤 Gemini 계열이 짓지 못한 판이 늘었다(서재 3d, 인계 `suite/ledger/handoff-study.md`). 설계 따로 묻기(`designMissingRooms`)도 아이디어 그림을 한 장으로 싣는다.
- 글도 가볍게(`roomPartsText` 기본 slim): 기물 40줄·모양 예 하나(나머지는 그림), 더 필요하면 `query` 로 다시 묻는다(약 6.8천 자, 예전 1.2~1.3만 자). `OPRN_ROOM_PARTS_TEXT=full` 은 A/B 용.
  A/B(2026-10-30, 서재 요청 실제 입력창): gemini-3.8-flash 는 proxy8318 에서 그림을 못 보는 길이라(그림 자리가 글 한 줄로 바뀐다) 그림 수는 원인이 될 수 없었고,
  1.2만 자 글에서 8판 중 2판이 «I'm having a hard time…»으로 멈췄다(slim 3/3 지음). Opus 5.5 medium 은 글·그림 크기와 상관없이 6/6 지었다. 이후 실조수 시험 모델은 Opus 5.5 medium·gpt-6.1-terra 둘(사용자 지시, Argon·flash 제외).
- 씨앗은 모델에게 보이지 않는다: `hints.seed`·`edit_place.patch.seed` 를 스키마·카드에서 뺐고, 그래도 오면 `dropModelSeed`(`modelSeed.ts`)가 버린다. 처음 짓는 명세의 `hints.variant:0` 도 «안 정함»으로 읽는다
  (terra 가 스키마를 다 채워 seed 0/1 을 보내 빌더가 무작위 씨앗을 껐다). 씨앗은 salt·variety(프로젝트 열쇠 + 요청)에서 나온다.

## 게임 요소 — 퀘스트·아이템·전투·파티·스위치 (2026-10-24)

v2 동사는 장소·사람·연출만 다뤘다. 그래서 「심부름 퀘스트」「상점에 새 무기」「보스 전투 뒤 감사」를 옮길 길이 없었다.
`src/ai/v2/game.ts` 는 요청에 게임 낱말(`GAME_WORDS`: 퀘스트·아이템·상점·전투·파티·스위치·여관·낮/밤 …)이 있을 때만 v1 결정론 도구 30개를 그대로 싣는다.
도구는 `V2_GAME_TOOLS`: 읽기 → DB(upsert_item·enemy·troop·actor…) → 붙이기(place_npc·upsert_event·set_shop_stock·place_chest·set_encounter_table·create_quest·configure_time_system·set_npc_schedule).
그와 함께 `GAME_CARD` 를 지시에 싣는다. 맵 요청의 첫 턴은 가볍게 남는다.
연출 비트에는 `tint`(밤·저녁·새벽·세피아·clear — 컷신 뒤에도 남는다)·`camera`(자리·사람으로 옮겨 보여 주고 back 으로 복귀)·`look`(shadow·ghost·normal)·`vanish` 가 더해졌다.
v1 의 `script_cutscene` 비트로 옮긴다(`events.ts`).
비교 사례 40개는 `harness-data/space-craft/seed.json` 의 `game` 분류다(id `g-*`, 시작은 모두 같은 마을 + 촌장·대장장이).
출하 플레이어에서 이벤트마다 세 번 말 걸기·선택·전투·상점을 자동으로 해 본 뒤 상태 변화와 대사로 눈가림 채점한다. 결과는 보고서 「게임 요소 비교」 절에 있다.
못 하는 것: 이미 있는 마을에 강·다리 같은 지형 덧그리기(맵을 새로 짓지 않으면 못 한다).
음악 낱말(음악·배경음·브금·BGM·팡파르·사운드트랙·OST)이 있으면 `FALLEN_TIERS` 음악 단이 `recommend_bgm`·`store_find_music`·`store_install`·`set_game_audio`·`get_database_records` 를 싣는다.
맵·시스템 음악 연결이 바뀌었으면 마감 검사가 「playAudio 이벤트」를 더 요구하지 않는다(`gameChecks.ts` `audioBindingsChanged`). 기본은 조수가 묻지 않고 스토어 곡을 넣어 잇고, 걸지 않았으면 마감 검사가 `set_game_audio`(필요하면 `store_find_music` → `store_install`)를 요구한다. 사용자가 「먼저 묻기」를 켰을 때만 음악 카드가 질문으로 세져 관문이 재촉하지 않는다. 스토어 음악 길은 `openwiki/asset-store.md` 「조수가 스토어 음악을 찾아 넣는다」.

### 도구 노출 — 처음부터 싣는 도구·필요할 때 싣는 도구·영어 사본 (2026-10-30)

게임 요청 한 턴에 v2 모델이 받던 v1 도구 글이 91.8k 토큰(o200k)이었고 거의 다 한국어였다. 노출은 `src/ai/v2/tools/toolExposure.ts` `exposeV2Tools` 한 곳이 정한다(실행기 `scripts/lib/assistantV2Runtime.ts` 가 할 일 고리 뒤에 부른다).
- **처음부터 싣는 도구** = 이 요청 묶음(`v2ExtraToolNames`) ∩ `V2_UP_FRONT`. `V2_UP_FRONT` 는 기록된 실행(turns/*.json `toolArgs` = 모델이 직접 부른 호출)에서 세션 수 terra ≥10 또는 opus ≥20 인 도구다.
- **필요할 때 싣는 도구** = 묶음의 나머지 + `v2ToolPool()`(모든 v2 낱말 묶음의 합). `load_tools{names}` 가 다음 호출부터 선언하고(실행기 `env.declareTool` → in-place push), 이름으로 바로 부르면 실행기 `resolveFallbackTool` → `options.v2.lazyTool` 이 그 자리에서 싣고 실행한다. 할 일 고리가 강제·우선하는 도구도 먼저 싣는다. 없는 이름은 영어 거절 글(`unknownToolText`).
- **영어 사본**: `src/ai/v2/tools/toolTextEn.ts`(설명 d + 파라미터 경로 p). 처음부터 싣는 도구는 덮개 없는 한국어 파라미터 설명을 걷고, 필요할 때 싣는 도구는 한국어 파라미터 설명을 남긴다. v1 레지스트리 글은 그대로다.
- **같은 모양 걷기**: 설명 뺀 모양이 400자 이상인 하위 스키마가 앞(처음부터 싣는 도구)에 있으면 v1 도구는 느슨한 자리표시(«Same shape as 도구 경로»)로, v2 동사는 설명만 걷는다(동사는 광고 스키마가 곧 검증기라서). v1 도구의 실제 검증은 레지스트리 `validateArgs` 가 원래 스키마로 한다.
- 측정 `bun scripts/qa/assistant-v2/dumpPrompt.mts`(도구 글), 기록 재생 `bun scripts/qa/assistant-v2/toolExposureReplay.mts`(닿음·인자 검증 회귀 0 이어야 한다).
- **스크립트 묶음(`SCRIPT_TIER`, 2026-10-31 왕복 줄이기)**: 로직 낱말(레버·비밀번호·공식·할인·시간대…)이 맞으면 `author_script`·`edit_script` 둘만 처음부터 싣는다. 스크립트 켬/끔 A/B(`~/z-project/assistant-whole-game/reports/script-ab-poc.md`)에서 `get_script_api`·`check_script`·`dry_run_script` 를 처음부터 실으니 쓰기 앞뒤로 매번 불러 모델 호출 136 vs 102·비용 $41.9 vs $23.3 이었다. 이제 `author_script` 한 번이 컴파일·`explain` 저장·`examples` 실행 결과까지 돌려주고(여러 개는 `scripts:[…]`), API 요약(`scriptApiQuickRef()`, `src/project/script/dts.ts`)은 `SCRIPT_TIER` 카드에 붙는다. 나머지 일곱은 이름 호출·`load_tools`. `GAME_CARD` 스크립트 줄·v1 시스템 지시·능력 색인 정책은 같은 규칙이다(2026-11-01 강화) — 읽히는 것은 전부 이벤트 명령, 스크립트는 공식·목록 반복·순서 판정·타이머 같은 1~3줄 조각만이고 결과를 변수에 써 둘레 명령(`\V[var_id]`·분기)이 읽는다, 이벤트마다 한 번 정하고 되돌리지 않음, 기존 명령은 사용자가 시킬 때만. 정본 글은 `openwiki/script-sandbox.md` 「정책」. 확인 `bun scripts/qa/script-ab/exposure.mts`(끔: `OPRN_V2_SCRIPTS=0`).

## 화면에 나가는 글은 플레이어에게 쓴 문장만 — 설계 칸은 화면에 없다 (2026-11-12, r1s-fun «증기의 심장»)

**문제(오너 2026-11-12, Sonnet 5.5 high 가 «재밌는 게임 만들어 줘.» 로 지은 판).** 목표 창에 «공업지구로 가려면 어떻게 할지 선택한다(파업 노동자 편 / 공장주 편)» 이 떴고,
오프닝 자막은 «밤마다 멈추지 않는 도시의 대심장을 세우기 위해, 사람들의 단서를 모아 기관실의 폭주 기…» 처럼 잘린 문장과 «긴장과 호기심…» 이었다.
대사 끝에 «『자동인형 정지』를 알아냈다», 잠긴 곳에 «자동인형 정지가 있어야 할 것 같다. 먼저 「폭주 자동인형」을 마쳐야 한다», 이긴 뒤 «(폭주 자동인형을 쓰러뜨렸다.)» 가 나왔다.
할멈이 «황동 렌치» 를 쥐여 주는데 소지품에는 아무것도 없었고, 곁 퀘스트 «파업장의 맥주 한 통» 은 말만 전하는 talk 두 단계였다.

**원인 — 청사진의 설계 칸이 그대로 화면 글이 됐다.** 청사진 단계의 `action`·`needs`·`gives`·`feeling` 은 모델이 설계를 적는 칸이다(지시문도 그렇게 묻는다). 그런데 빌더 다섯 곳이 그 글을 플레이어에게 읽혔다.

| 화면 글 | 전에 지은 곳 | 지금 |
|---|---|---|
| 목표 줄 | `blueprintPathText.ts` `stepObjectives` — 다음 단계의 `action` 그대로 | `playerLines.ts` `stepGoal`: 모델이 플레이어에게 쓴 `text.goal` 이 있으면 그 줄, 없으면 단계의 사람·물건 **이름**으로 지은 줄(«○○에게 말을 걸자» · «○○를 쓰러뜨리자» · «○○의 번호를 맞히자» · «○○를 살펴보자»). 뒤에 붙는 «(어디: …)» 길 안내는 그대로다 — 같은 맵의 그림 없는 대상은 글이 이름을 이미 부르므로 `guideTexts.ts` 가 글 끝에 «(회복의 샘 서쪽)» 처럼 기댈 곳만 붙인다. `objectivePlan.ts` 의 늦은 시작 목표도 같은 함수 |
| 잠김 글 | `blueprintPath.ts` `lockedDefault`·`lockedPerson` — «`needs` 가 있어야 할 것 같다» | `lockedHint`: 앞 단계의 사람·물건을 이름으로 가리킨다(«먼저 [장소의 ]「○○」에게 말을 걸어 보자.»). 깃발 이름은 안 낸다. 모델이 쓴 `lockedLines` 가 있으면 그것 |
| 보상 줄 | 깃발 보상 «『`gives`』을 알아냈다» | 없다. 물건일 때만 «『물건』을 얻었다.» |
| 전투 뒤 | 기본 `winLines` «(○○을 쓰러뜨렸다.)» | 모델이 쓴 `winLines` 만 낸다 |
| 대사 없는 사람 단계 | `(${action})` 서술 | `wordlessLine` «(○○와 이야기를 나누었다.)» |
| 오프닝 자막 | `blueprintOpening.ts` `narrationLine` — `playerGoal` 을 46자에서 자르고 `…`, 다음 장면에 첫 단계 `action`·`feeling…` | `captionLines`: `playerGoal` 을 쉼표·문장 단위로 나눠 장면에 나눠 싣는다(자르지 않는다 — 한 줄보다 긴 구절은 이어 주는 어미 뒤나 가운데 어절 사이에서 고르게 나눈다). 남는 장면은 그 맵 이름, 없으면 게임 제목. `action`·`feeling` 은 싣지 않는다 |
| 추리 증거 설명 | `mysteryCase.ts` `[증거] ${action}` | «○○의 「이벤트 이름」에서 얻은 증거.» |

**건네는 물건은 실제 물건이다.** `build_blueprint_path{steps:[{id, item}]}` 로 그 단계에서 건네는 물건 이름을 주면(대사를 쓰는 바로 그 호출이다) 그 이름의 아이템이 소지품에 들어가고
다음 단계의 조건이 스위치가 아니라 **그 아이템**이 된다(설명 «○○에게서 받았다.»). 전에는 `gives` 가 물건 낱말(열쇠·쪽지…)일 때만 아이템이 됐다 — 그 옛 규칙은 그대로 두고 넓히지 않았다(낱말 목록을 늘리지 않는다).
`item` 이 없고 `gives` 도 물건이 아니면 종전처럼 스위치로 잇는다. 그때 대사가 물건을 건넨다고 말해도 빌더는 알 수 없다 — 그래서 지시문이 `item` 을 묻는다.

**새 칸은 둘뿐이다(둘 다 선택).** `GameBlueprintStepText.goal`(80자까지) · `item`(40자까지) — `gameBlueprint.ts` `normalizeStepText`. 청사진(`write_blueprint`)에는 칸을 더하지 않았다.
지시문은 `BLUEPRINT_CARD` +176자(게임 하나 요청의 시스템 지시문), `write_blueprint` 스키마 +41자(«design note … never shown»), `build_blueprint_path` 스키마 +323자(`goal`·`item` 설명).

2026-11-13 — 그 +176자로 판타지 게임 하나 지시문이 35,663자(상한 35,491)가 됐다. 상한은 올리지 않고 카드에서 **도구 스키마의 칸 설명과 같은 말**을 뺐다(−335자, 35,328자 · 방탈출 66,451자): 단계 줄의 «place (exact name of the map to build) · … · feeling (the scene's mood)» 풀이는 `write_blueprint` 의 칸 설명이, «goal (the objective line …) and item (…)» 풀이는 `build_blueprint_path` 의 칸 설명이 한다. 카드에는 칸 이름과 스키마에 없는 말(사람이면 이벤트 이름 = 그 사람 이름)만 남는다. 두 도구는 게임 하나 요청에 처음부터 실린다(`aiV2PromptBudget` 이 못박는다) — 카드에 칸 풀이를 다시 쓰지 말 것.
`quests-min` 돌려보내는 글(그 검사가 걸릴 때만 간다) +116자(영어 글은 480자 상한 안 — `test/aiV2FindingEn.test.ts`) — 물건을 나르는 의뢰는 `onAcceptItems` + `{kind:"deliver"}` 로 쓰라는 한 문장. 전의 예시는 talk 두 단계뿐이라 모델이 술통 의뢰도 talk 로 썼다.

**남은 것.** ① 모델이 `goal`·`item` 을 실제로 쓰는지는 모델을 돌려 봐야 안다(이 변경은 모델 없이 검증했다). 안 써도 화면에는 이름으로 지은 줄만 나온다. ② `stepSubjects.ts` `personLine` 은 `action` 에서 살펴볼 대상 낱말을 뽑아
«부탁하오. ○○를 좀 살펴봐 주시오.» 를 만든다 — 종류(`kind`) 없는 옛 청사진 경로라 손대지 않았다. ③ 건넨 물건은 다음 단계만 확인하고 쓰고 나서 없애지 않는다. ④ 번호 쪽지의 «(열쇠 이름)으로 열자 안에 쪽지가 있다» 는 물건 이름을 쓰므로 그대로다.

**확인(모델 없음).** r1s-fun 명세를 은행에 넣어 origin/main 과 나란히 다시 지었다(`specBank.mts ab`, 결과 표는 PR 본문). `test/aiV2PlayerLines.test.ts`(줄 짓는 함수·자막 나누기·`goal`/`item` 정규화) ·
`test/aiV2StoryCoherence.test.ts` «단계 이벤트의 글과 목표 줄에 설계 칸이 나오지 않는다»(도구 경로로 지어 대사·목표 줄 전부에서 `action`·깃발 이름·`feeling…` 을 찾는다, 물건은 소지품·다음 단계 조건까지).
필드 HUD(동료 패널 높이 · 주인공을 가리면 비키기 · 목표 창 제자리)는 런타임 쪽이다 — `runtime-pre-edit-routing.md` «필드 HUD 는 주인공을 가리지 않는다».

## 새 플레이어 길잡이 — 목표 줄·보이는 이야기 이벤트 (2026-10-26, J90~J96)

사람 판정자가 엔딩에 못 닿는 게임이 자동 플레이로는 통과했다(연애 j90: 투명 「집 현관」, 장난감 가게 j90: 오프닝이 옮긴 인형).
- `set_objective{text, at:'start' | eventId}` 동사(`src/ai/v2/judge/discoverability.ts` planObjective) — UI 명령 `objectiveChip`(m2-214)을 넣어
  「현재 목표」 줄을 바꾼다(자리는 런타임이 주인공·인물·HUD 를 피해 고른다 — `runtime-pre-edit-routing.md` 「목표 안내창 자리」). 목표 줄은 상태라 불러오기·장면 재생성 뒤에도 남는다(`zoneFeedback.lastObjective`).
  이야기·연애 기본 HUD 와 `set_field_hud{off:true}` 는 목표 줄을 켜 둔다.
- 출하 막음(`shipChecks.shipBlockers`): `critical-invisible`(엔딩·이정표 이벤트가 투명이고 반짝임·작은 물건이 없음 — 건물 벽면 한 칸은 안 셈),
  `objective-missing`(목표 줄 없음·시작 목표 없음·이정표 뒤 목표 안 바뀜), `romance-gap`(연애 완료 검사 = 호감 변수 미연결 등을 경고가 아니라 막음).
- 자동 플레이(`qa/gameCheck/autoPlay`)는 컷신 `moveEvent` 가 옮긴 인물 칸으로 걸어간다(`sceneTestRunner.applyMoveEventForRunner`, 결과 `movedEvents`,
  저장 지점에서 이어 도는 판도 `initialEventPositions` 로 같은 자리).
- 컨셉 카드 한 줄(「… (회상 스토리)」)도 `wantsWholeGame` — 1턴부터 출하 검사·화면 검수가 돈다.
- `wantsWholeGame` 판정표(2026-10-29): `bun scripts/qa/assistant-v2/wholeGameTable.mts` 가 스위트 12 프롬프트(첫 요청·「끝까지 만들어 줘」 후속)와 방 과제 17개(접미 「이 방 하나만 지어 줘」 있음/없음·카드 답 차례)를 돌려 어긋나면 exit 1. 게임 낱말에 RPG·알피지가 들고(「짧은 판타지 RPG 만들어 줘」 가 false 라 jrpg 첫 차례 끝맺음 조립이 안 돌았다), 「게임에 쓸/나오는/게임의/게임에서 …」 부분 요청과 「방·맵 하나만」 요청은 게임 자체가 만들 대상(「게임 만들어 줘」)이 아니면 false(방 과제 6개가 true 라 방 하나에 출하 검사가 걸렸다). 「…실내를/방을 만들어 줘」처럼 장소 하나를 짓는 말도 방·맵 하나만 요청으로 본다 — 청사진 관문이 make_place·edit_place 를 막아 healing-store·delivery-bakery 방이 0점이었다(room-base2x).
- 화면 검수 결함 나누기(2026-10-28 fix-gamepath, mt2 terra 1턴 575초 중 대부분이 고치기 반복 — 9→6→5→4→4, 남은 넷은 조명 막·타이틀 그림 잘림·화풍 차이인데 모델이 조명값만 바꾸며 돌았다): `vqa.ts` `vqaClassify` 가 결함마다 «동사로 고칠 수 있는가»를 낱말·대상으로 정한다. 모델 밖 = 검수 그림에 주인공 없음(`player-not-drawn`)·타이틀 그림에 제목/메뉴 없음(`shot-limit`)·오프닝 자막 크기(`runtime-text`)·화풍/시점 차이(`art-style`)·칩 배율(`sprite-scale`)·화면 배율/여백/잘림(`runtime-screen`)·HUD·맵 조명/분위기(`lighting`)·실내 출구 통로/문틀(`builder-exit`)·타일 짜임/빈 공백/격자(`builder-tiles`)·칩셋에 그림 없음(`missing-art`)·타이틀/오프닝 그림 자체의 잘림·구도·격자(`title-art`). 그 밖(가구 겹침·빈 방·물건·이벤트·대사·장르에 안 맞는 타이틀/오프닝 그림 고르기)은 고칠 수 있다. `vqaActionable(round, previous)` = fix(넘김) / ledger(모델 밖) / stuck(고칠 수 있는 종류인데 앞 판에도 그대로 — `vqaRepeated`). 고치기 지시·다시 시키기·고치기 머리글에는 fix 만 싣는다. fix 가 0 이면 `vqaShouldContinue` 가 멈추고 실행기가 남은 결함 보고 지시로 끝낸다(막음 연장 판도 fix 막음이 있을 때만). 모델 밖 결함은 실행 상태 `v2.vqa.outside` 「런타임/빌더 결함(모델 밖) [종류] …」로 한 번씩 남아 ai-activity 기록에 쌓인다(우리가 모아 고칠 목록). 남은 결함 수·출하 차단·최종 보고 목록은 장부로 뺀 것까지 그대로 센다(`vqaSummary` 는 「그중 모델 밖 N건」을 덧붙인다). 분류 표: 저장소 밖 `ledger/evidence/gamepath/06-vqa-classify.txt`(저장된 턴 기록의 실제 결함 52건: 고침 21·모델 밖 31). 빈 맵(맵 대상이고 «빈 맵»·기본 잔디·오브젝트 없음·플레이스홀더 낱말 — `EMPTY_MAP`)은 `missing-art` 보다 먼저 «고칠 수 있음»으로 본다(장소를 짓거나 쓰지 않는 맵을 지운다; 2026-10-28 mt3 flash 에서 빈 시작 맵이 모델 밖으로 빠져 남았다).
- 끝맺음 뒤 청사진(2026-10-28 mt3 flash 턴 1: 첫 끝맺음엔 청사진이 없었고 화면 검수 고치기 차례에 `write_blueprint` 만 부른 뒤 끝나 장소 0): 실행기 `autoBuild`(장소 → 경로 → 출구·이동 칸 마감 → 조립 기본값)를 끝맺음 ① 에서만이 아니라, 그 뒤 차례에서 청사진이 처음 생겼거나 다시 끊겼을 때(`lateBuildPending`)도 부른다 — 지었으면 `v2.blueprint.late` 를 남기고 화면 검수를 지은 뒤 그림으로 다시 돈다.
- 쓰지 않는 빈 시작 맵(`blankStart.ts` `retireBlankStart`): 청사진 장소 맵이 하나라도 있으면 바닥 한 가지·위층 없음·이벤트는 이동뿐인 맵을 지우고, 그 맵이 시작이었으면 시작을 청사진 첫 장소의 걸어 닿는 칸으로 옮긴다. 다른 맵에서 그 빈 맵으로 가던 이동 이벤트도 지운다(남은 막다른 틈은 `exitDress` 가 문 그림으로 닫는다 — 문 이름 이벤트가 없으면 맵의 그림 없는 엔딩 장치, 예: 방탈출 «비밀번호 입력»이 잠긴 문이 된다). 장소 자동 짓기는 빈 시작 맵과 잇지 않고 짓고 끝에 이걸 부른다. 끝맺음 `session.clearLanes`(`verbs.ts`)의 순서는 `retireBlankStart` → `sealEscapeExits` → 추격자 은신처 → 맵마다 `dressInteriorExits`·`clearTransferLanes` 다(`editor-ai-tools.md` 「갇힌 방에서 걸어 나가는 길」과 같은 순서).
- 최종 답의 제공자 오류 문장(`finalReport.ts`, 2026-10-28 mt3 flash 세 턴·mt2 argon 턴 3: 검토 뒤 마지막 호출이 «I seem to be encountering an error…»·«Sorry, something went wrong»·«I'm having a hard time…»를 돌려줘 그게 사용자 답이 됐다): 한글 없는 짧은 영어 사과·오류 문장은 `isProviderErrorReply` 로 걸러 대화창에 보내지 않는다(`v2.answer.provider_error` 상태만) — 앞의 정직한 보고가 마지막 답으로 남고, 검토자 재료(draft)도 그 보고 그대로다. 앞 보고가 없으면 `assembledReport`(맵 목록·청사진 경로 기계 확인 결과)를 보낸다.
- 화면 검수: 오프닝 프레임은 `bare:true`
  로 그려 「샷 id · ms」 글씨를 검수자에게 보이지 않는다(그 글씨를 세 판 내내 결함으로 짚었다).

### 2차 (2026-10-27, J98·J101~J106 — romance-j91·toy-j91 판정)

- **목표 줄 「어디」(J105)**: `set_objective` 가 글에 다른 장소 이름이 나오거나 `where`(이벤트·장소 id/이름)를 받으면 그 입구의 방위를 붙인다 — 「(지하철역 입구: 남동쪽)」(`discoverability.withWhere`, 맵 3×3 방위 `mapRegion`). 같은 맵의 대상은 이벤트 이름만 붙이고(글에 이미 있으면 아무것도 안 붙임), 자리는 조사 칸 반짝이·목표 화살표에 맡긴다 — 2026-10-29 VQA 트리아지 B: 「(책장: 잠긴 서재 가운데)」 꼬리가 개발 메모처럼 읽히고 목표 칩을 4~5줄로 접었다(12건). 재생 `scripts/qa/assistant-v2/objectiveTailCheck.mts`. 이름만 대고 방위가 없는 목표는 `objective-missing` 이 짚는다. **방위는 목표가 걸리는 자리에서 본 첫 출구(2026-10-29 vm2 jrpg)**: 맵 3×3 방위는 「서쪽」 띠의 문을 「서쪽」이라 했다.
그런데 플레이어는 이미 맵 서쪽 끝(1,4)이었고 문은 26칸 남쪽이었다(terra). 그래서 시작 목표는 시작 자리에서, 이벤트 목표는 그 이벤트 자리에서 본 8방(`bearingWord`, 2칸 안은 「바로 옆」)을 쓴다.
다른 맵은 `mapRoute` 의 첫 출구를 가리킨다. 바로 가는 문이 없으면 「(첫 맵 입구: 방위 → 목적지 · 대상)」, 있으면 「(맵 입구: 방위 → 대상 이벤트)」이고, 「→」 뒤는 그 맵에 들어선 뒤 런타임 목표 표시가 짚을 이름이다.
시작 목표의 「어디」는 `where` 가 없으면 청사진 첫 단계 이벤트다. flash 판에서는 시작 목표가 3칸 위 「마을 시작」을 건너뛰고 동굴 입구를 가리켰다.
끝맺음 조립(`applyShipDefaults` 뒤)의 `refreshObjectiveRoutes` 가 「(… 입구: …)」 꼬리를 마지막 연결로 다시 쓴다. 문·맵은 목표를 건 뒤에도 바뀌기 때문이다.
목표 명령 뒤 같은 목록에서 옮기기(transfer)가 오면 「어디」는 옮긴 뒤 맵·도착 칸에서 본다(`objectiveLandings` — 출하 검사 `objectiveGaps` 도 같은 맵을 쓴다). 꼬리 없는 목표는 `withWhere` 가 붙일 수 있으면 붙인다(출하 검사 objective-missing 과 같은 판정). 같은 맵 이벤트 이름만 있는 꼬리 「(마을 시작)」 는 「어디」로 받는다(같은 맵 대상엔 방위 대신 이름만 쓴다는 VQA 트리아지 B 결정과 맞춤). 글에 장소가 둘 나오고 하나가 다른 하나로 가는 길 위면(`mapRoute` 중간) 길 위의 곳만 꼬리를 단다 — 2026-10-29 standin monster 연구소: 「1번길 풀숲에서 잡고 새순 마을로 가자」 가 같은 첫 출구를 두 번 되풀이한 「(… → 새순 마을 / … → 1번길)」 로 여섯 줄 창이 됐다.
같은 함수는 전투 승리 스위치로 잠긴 대상도 고친다(`battleGateHolders`). `gateBattleSteps` 가 「마왕과의 결전」을 보스 승리 뒤로 잠그면, 그 앞에 걸린 목표(`stepObjectives` 는 잠그기 전에 돈다)는 여전히 결전 이벤트를 가리킨다. 그래서 그 목표의 꼬리·글을 보스로 돌린다. 이름 없는 보스 이벤트에는 부대 이름을 붙인다. 런타임 표시는 이름으로 대상을 짚기 때문이다. 실측 2026-10-29 vm2 terra jrpg: 표시가 1칸 옆 결전을 짚었고 보스는 표시 0이었다. 같은 판의 출하 검사 막힘 「동굴 (13,29)→보스 (27,9) 길 없음」은 끊긴 동굴이 아니었다. 레버로 치우는 바위 길을 옛 자동 플레이가 열지 못한 오탐이며, `8052e6c1aa` 에서 고쳤다.
`objectiveGaps` 는 `startObjectiveReachGap` 도 본다. 시작 자리에서 첫 목표 대상까지 걸어갈 수 없거나, 입구를 약속했는데 시작 맵에 그 출구가 없으면 짚는다.
재생은 `scripts/qa/assistant-v2/objectiveRouteReplay.mts <run-dir>... [--write <폴더>]` 로 한다. 전/후 목표 글, 맵마다 표시 대상, 첫 대상 도달, 자동 플레이를 나란히 적는다. `at:'start'` 는 시작 맵 자동 실행에 이미 있는 목표를 바꾼다(조건 달린 오프닝 페이지여도).
- **목표 줄 보강(2026-10-28 mt3 argon escape — 「조사할 위치를 잡는 데 헤맸다」)**: ① `where` 만 주고 `eventId`·`at` 없는 호출은 시작 목표가 이미 있고 `where` 이벤트에 이정표(스위치 켜기·아이템 얻기)가 있으며 글이 그 이벤트 이름을 담지 않으면 «그 이벤트 뒤의 다음 목표»로 건다(전에는 시작 목표를 덮어 게임 시작부터 마지막 목표가 떴다). ② 글에 이벤트 이름(두 글자 이상)만 나와도 그 자리 방위를 붙인다(`namedEvent`). ③ 「어디」가 끝내 없으면 청사진 단계로 채운다 — 시작 목표는 첫 단계 이벤트, 단계 이벤트 뒤 목표는 다음 단계 이벤트. ④ `build_blueprint_path` 는 목표 줄이 없는 단계 이벤트마다 이정표 뒤에 다음 단계 `action` + 그 이벤트 자리를, 시작 목표가 없으면 `playerGoal` 을 건다(`blueprintPath.stepObjectives`, 사슬 고리 순서대로 — 번호 단계 앞에 덧붙인 단서 고리면 「<단서>을 살펴보자」; 모델이 같은 이벤트에 `set_objective` 를 부르면 같은 자리를 바꾼다). 새 시작 목표 이벤트는 시작점에서 가까운 걷는 칸에 둔다(막힌 칸이면 upsert_event 가 거절해 시작 목표가 통째로 빠졌다). ⑤ 청사진 `needs`·`gives` 가 배열이나 배열 JSON 글(`"[]"`, `"[\"첫 번째 단서\"]"`)로 오면 「, 」로 이은 사람 말로 풀고 빈 배열은 없음으로 읽는다(`gameBlueprint.blueprintListText` — 화면에 「[]이(가) 있어야 할 것 같다」가 나왔다).
- **들어가기 단계(2026-10-29 vm1 argon jrpg)**: 청사진 단계 글(action·gives)이 다음 단계 장소 이름과 들어가는 말(들어가·진입·입장…)을 함께 담고 다음 단계가 다른 맵이면(`blueprintPath.gateEntrySteps`, 열쇠 문과 같은 틀): 그 단계 이벤트가 켜는 스위치(다음 단계 이벤트가 읽는 것 우선)로 다음 맵에 들어가는 다른 문들을 잠그고(첫 페이지 「아직 이 길은 닫혀 있다…」), 이 맵에 다음 맵으로 가는 문이 없으면 그 이벤트가 스위치를 켠 페이지 끝에서 다음 맵의 들어오는 칸으로 옮긴다. 실측: 동굴 「마왕의 문 열기」 는 스위치만 켰고 마왕의 방은 마을 문으로 잠금 없이 들어가졌다.
- **열쇠 문·회복 길(2026-10-29 vm1 flash jrpg — 「전투 못 이김」·「열쇠가 어디에도 쓰이지 않았다」)**: `build_blueprint_path` 는 경로를 짓거나(또는 이미 있어 그대로 두거나) 끝에 두 가지를 결정적으로 맞춘다. ① 청사진 단계의 `needs` 가 열쇠 낱말(열쇠·키·key)이고 그 단계 맵이 앞 단계 맵과 다르면, 앞 맵에서 그 맵으로 옮기는 문 이벤트를 잠근다 — 첫 페이지 「<열쇠>이 있어야 들어갈 수 있을 것 같다」, 원래 페이지들에 그 아이템 조건(`blueprintPath.gateKeyedEntrances`). 청사진에 `needs` 가 없으면 잠그지 않는다. ② 전투가 있는데 HP 를 되찾을 길(`combatChecks.healingSources`)이 0이면 시작 맵 시작점에서 3칸 이상 걷는 칸에 「회복의 샘」(`place_savepoint` heal·both, id `ev_heal_spring`)과 시작 소지품 회복약 3개(이름이 「…약」인 약 가운데 한 개로 선두 영웅 HP 4분의 1 이상 채우는 가장 싼 것)를 넣고, 전투 맵 이름이 나오는 목표 글 괄호에 「회복의 샘: <맵> <방위>」를 붙인다(`healingAccess.ensureHealingAccess`). 조수 v2 던전 빌더도 적을 둔 뒤 같은 함수를 부른다. 출하 검사 `combat-no-healing`(shipChecks)이 같은 결함을 고칠 수 있는 항목으로 짚는다(끝맺음 관문은 `combatProblems` no-healing 한 줄만 — 겹치지 않게 거른다).
- **전투 게임 보급 — 떠돌이 상인(2026-10-29 vm3 jrpg 판정 major 「206G 를 쓸 곳이 없다」)**: 끝맺음 출구 마감(`session.clearLanes`)과 `build_blueprint_path` 끝이 모델 없이 건다(결정적·되풀이 안전, 막힘 0 판도). 전투가 있고 돈을 벌 수 있는데(시작 돈·`changeGold`·싸우는 무리의 적 보상 돈) `shop` 명령이 하나도 없으면 시작 맵 시작점 가까이(회복의 샘과 같은 칸 고르기)에 「떠돌이 상인」(`ev_supply_shop`)을 세운다. 파는 것: 이름이 「…약」인 HP 약 가운데 선두 HP 10분의 1 이상 채우는 가장 싼 것 + 4분의 1 이상 채우는 것, 적 기술이 거는 「전투 종료 후 유지」 상태(독 등)를 푸는 가장 싼 약(`healingAccess.ensureSupplyShop`).
  - 보스 앞 회복은 하나뿐이다 — `ensureBossRest` 「쉼터 결정」. 그 칸은 이제 들어오는 쪽(보스 둘레 3×3 을 지나지 않고 닿는 칸, `puzzleChecks.reachWithout`)에서 먼저 고른다(보스 너머에 두면 회복하러 보스를 지나야 한다). 단서 전 보스 잠금도 하나뿐 — `orderStepBattlesIn`(앞 단계 전엔 보스가 나타나지 않고 단계 이벤트 잠김 대사가 앞 단계 이름을 말한다). 런타임 `recoverAll` 은 남는 상태(독)도 푼다(state-system.md).
- **싸워 이기는 단계(2026-10-29 vm1 flash jrpg — 보스를 지나쳐 「마왕과의 결전」 조사만으로 엔딩)**: 번호 단계와 같은 방식. 청사진 단계의 이벤트 이름이나 행동에 전투 낱말(결전·전투·처치·쓰러뜨·물리치·격파·토벌·대결·boss…, 행동은 대화·듣기 단계 제외)이 있으면 `blueprint.isBattleStep`. 넘어가는(엔딩·스위치·아이템·이동) 페이지마다 전투 승리 갈래(`fork battleResult victory`·`victoryBranch`) 안에만 넘어가는 명령이 있거나, 승리 갈래에서만 켜지는 스위치(`victoryGatedSwitches`)를 조건으로 걸어야 한다 — 아니면 출하 검사 `blueprint-battle-bypass`(`battleStepBypass`). `build_blueprint_path` 는 끝에 `gateBattleSteps` 로 고친다: 그 맵에 보스·수문장 전투(이름·적 그룹에 boss/보스, 또는 도망 불가)가 있으면 넘어가는 페이지에 그 승리 스위치 조건을 더하고 바로 앞에 「먼저 <보스>를 쓰러뜨려야 한다」 페이지를 두며, 보스 승리 뒤 목표 줄이 그 단계 이벤트를 가리키게 한다. 보스가 없으면 그 페이지 안에서 시작 파티에 맞춘 보스 그룹(`pickFittedTroops`)과 싸우고 원래 명령은 승리 갈래에서만 한다. 떠도는 잡몹은 이겨야 할 상대로 걸지 않는다.
- **목표 줄 글자 크기(J105)**: 논리 해상도 1024×768 무대에서 7px 그대로라 읽을 수 없었다. `fieldHud.ts` 가 무대에 `--play-ui-scale`(높이/240)을 걸고 목표 줄 `font-size`·`top` 이 그것을 곱한다.
- **set_objective 가 늘 실패하던 원인**: 조수 「통째 다시 보내기」 거부(`assistantRewriteGuard`)가 동사의 `upsert_event` 까지 막았다 — `replacePages:true` 로 보낸다.
- **차 간격(J102)**: 한국 거리 구성기 차 간격 6초 → 14초(버스 40초). 6초면 차선마다 줄이 서 횡단보도 밖에서는 못 건넜다.
- **그려진 입구(J103·J104)**: 출하 막힘 `entrance-off-art` — 투명 출입구·이야기 이벤트가 문·계단·스크린도어 그림 옆(대각 포함, 또는 바닥 한 칸 건너) 맨바닥에 있고 그 그림 칸에 이벤트가 없으면 막는다. 「도어」(스크린도어)를 문 낱말에 넣었다. `create_transfer_pair` 는 3×3 계단 그림 가운데를 받아도 착지점 옆 그림 칸에 문을 세운다.
- **이튿날 같은 대사(J106)**: 출하 막힘 `dialogue-repeat` — 하루 변수(`+=` 로 오르고 페이지 조건 `>=` 로 두 번 넘게 읽힘) 구간 페이지가 여러 날을 덮는데 그 안에서 날로 가르지 않으면 막는다.
- **짙은 화면 색(J98)**: 출하 막힘 `field-tint-heavy` — 페이지가 알파 0.4 이상 화면 색을 남긴 채 끝나면 막는다. v2 컷신 `tint:'night'` 기본값 0.5 → 0.3.
- **엔딩 제목 중복(J101)**: 엔딩 마지막 장에서 부제가 큰 글자와 같으면 부제를 뺀다(`playSceneOverlays`).
- **오프닝 「없음」은 오진이었다**: 저장본은 애니메틱을 `meta.oprnCinematicTimelines` 캡슐에 넣고 `system.opening` 에는 정지 그림 대체본을 둔다. 내보낸 JSON 을 `decodeCinematicWire` 없이 읽으면 오프닝이 한 장뿐으로 보인다.
- **자동 플레이 부딪힘 문(J97, #3740)**: 장면 실행기가 막힌 문 그림 칸의 same 층 접촉 이벤트를 부딪힘으로 연다(런타임과 같다).

## 게임 조립 기본값 — 타이틀·오프닝을 청사진에 맞춘다 (2026-10-28 스위트 조립 장부)

방탈출 세 판(flash·argon·terra)의 타이틀이 편집기 기본 눈 덮인 산촌 + 「A NEW ADVENTURE / 이야기가 시작되는 곳」, 오프닝은 기본 「강을 낀 왕국」이었다.
고르기를 모델에 맡기지 않는다 — `src/project/blueprintAssembly.ts` 의 `applyBlueprintAssembly` 가 청사진(`project.gameBlueprint`)으로 결정적으로 깐다.

- **부르는 곳**: `write_blueprint`(모델·설계자 청사진 둘 다) 직후, 그리고 게임 전체 요청의 끝맺음 관문 직전(`scripts/lib/assistantV2Runtime.ts` afterMain, 체크포인트 `blueprint_assembly`). 두 번 불러도 같다.
- **바꾸는 것(아무도 고르지 않은 값만)**: 기본 제목·프로젝트 id 슬러그(`isPlaceholderTitle` — 「suite-mt3-1028-flash-escape」 가 meta.title → 청사진 title 로 흘러 타이틀에 그대로 나왔다, 2026-10-29 VQA 트리아지 B blocker) → 청사진 제목, 청사진 제목도 슬러그면 첫 장소 이름(방탈출이면 「밀실 탈출」, `blueprintDisplayTitle`) · meta.title 이 슬러그면 같은 제목 · 타이틀 배경이 편집기 기본(`oprn-title-field`)·부적합 스틸·하늘만 있는 배경 층(`oprn-pano-night` 등)·이야기에 없는 풍토(눈·사막·바다)·공포가 아닌 게임의 공포 그림·지난번 자동 맵 화면이면 다시 고른다(`pickBlueprintTitleArt`) · 로고 질감·부제가 없으면 부제 「장르 · 장소」(기본 문구를 숨긴다) — 제목에 든 낱말은 빼고(「멈춘 시계의 방」 아래 「방탈출 · 멈춘 시계의 방」 반복), 장르 칸 기본값 「게임」 은 장르가 아니다(목표·엔딩 글에 탈출·밀실이 있으면 「방탈출」, `blueprintGenreWord`). 남는 것이 없으면 방탈출은 「단서를 모아 문을 열어라」, 그 밖은 부제를 안 깐다. 재생 `scripts/qa/assistant-v2/titleAssemblyCheck.mts` · 그림 장면이 기본 왕국 오프닝뿐이면 오프닝을 끈다(청사진이 있으면 아래 기본 오프닝이 그 자리를 채운다).
- **타이틀 그림 고르기 규칙(2026-10-28 2판)**: 번들 그림은 장르·장소 낱말이 **강하게**(점수 ≥6) 맞을 때만 쓴다 — 공포 그림(초상화 복도·핏자국 빈 방·기괴)은 공포 장르에만, 그 밖에는 병원·사막·바다·하늘섬·설원·농장처럼 장소가 분명한 것만. 강하게 맞는 것이 없으면 **그 게임의 시작 맵(청사진 첫 장소와 이름이 같은 맵이 있으면 그 맵)을 도트 그대로 렌더한 화면** `map-view:<mapId>` 를 쓴다(방탈출 세 판이 모두 같은 핏자국 빈 방이 되던 것 → 각자 자기 방). 조선·무협·마법 학교·몬스터 수집은 낱말 검사 없이 바로 맵 화면이다. 런타임 `src/player/systemGraphics.ts applyTitleMapView` 가 `renderMapViewCanvas`(오프닝 맵 화면 배경과 같은 길)로 원 크기·안개 없이 그리고, `src/player/titleMapFraming.ts` 가 틀을 잡는다: 배율은 정수 1~2배(작은 방을 3배 넘게 늘리지 않는다), 그 배율로 화면보다 크면 가구·소품·이벤트가 가장 많은 창(시작 위치가 들면 가산), 작으면 가운데·둘레 검정. 위에 어두운 판(전체 비네트 + 글자 쪽 왼쪽 그라데이션)을 겹쳐 제목·부제·메뉴가 지붕·길과 섞이지 않게 한다. 비동기라 처음엔 검은 바탕, 다 그리면 `data-title-map-view-state="ready"`(배율 `data-title-map-view-scale`). 맵을 지우면(`remove_map`·편집기 삭제, `applyMapDeletions`) 그 맵을 가리키던 맵 화면 타이틀을 비우고, `remove_map` 은 같은 규칙으로 다시 고른다(전에는 무결성 검사가 삭제를 통째로 거절했다). 아직 빈 맵(단색)은 고르지 않는다 — 타이틀이 빈 시작 맵을 가리키면 빌더가 그 맵을 지우고 다시 짓는 `remove_map` 이 무결성 검사에 막혔다. 끝맺음 조립이 다시 고른다.
- **그림·이야기 풍토 검사도 청사진 글을 본다**(2026-10-29, `shipChecks.ts offPremiseArt`): `title-off-premise`·`ending-off-premise` 는 요청·제목·맵 이름에 더해 타이틀 부제와 청사진 이야기(`blueprintStoryText`)를 이야기로 친다 — 조립이 같은 글로 그림을 고르기 때문이다. 긴 글에는 좁은 눈·겨울 낱말(눈보라·눈 덮·폭설·겨울…, 「눈을 떴다」 제외)만 쓴다. standin 추리 「눈보라에 갇힌 겨울밤 시골 여관」: 조립이 고른 눈 마을 타이틀을 요청 글에 눈이 없다고 막던 것.
- **출하 기본값: 전투 없는 게임의 전투 흔적**(2026-10-29, `shipDefaults.ts clearCombatLeftovers`, 출하 검사 `combat-leftovers` 와 같은 판정): ESC 메뉴를 이야기용(`storyFieldMenu` = configure_field_menu{preset:'story'})으로 — 저작한 메뉴가 있으면 스킬·장비·상태·진형·전투 기록 칸만 뺀다 — 하고, 파티의 공장 기본 무기·방어구(`FACTORY_HERO_ARMS`)만 뺀다. 이미 고른 메뉴 모양(journal·classic)은 두고 백로그·갤러리·엔딩 기능은 `syncMenuFeatures` 로 같이 켠다. standin 마법학교·vm2 flash 추리.
- **줄줄이 붙은 이름 붙은 엔딩 호출을 조건으로 가른다**(`shipDefaults.ts forkStackedEndingCalls`): `triggerEnding{endingId}` 는 엔딩 조건을 보지 않고 그 엔딩으로 끝낸다(`selectEnding`) — 「평범」 다음 「혼자」를 붙이면 「혼자」는 영영 안 열린다. 앞 엔딩에 조건이 있으면 그 조건(여럿이면 `all`)으로 가르는 fork 사슬로 바꾼다(조건 없는 엔딩에서 끝). standin 연애 「커피 한 잔의 거리」, 호감 갈림 2→3.
- **같은 맵 안 이동도 길이다**(`puzzleChecks.ts reachWithout(…, followHops)`, `critical-unreachable` 만): 닿는 칸 옆 이벤트의 같은 맵 이동 착지(체육관 덩굴 문·덤불 틈)를 출발점에 더한다. 우회 검사(잠긴 문 우회·장치 무용)는 따르지 않는다 — 문 자신의 이동이 「이미 건너편에 닿는다」로 보인다. standin 몬스터 새순 체육관 덤불(12,6) 거짓 막힘.
- **모델 몫 출하 막힘의 글**: `assembly-time-mismatch` 는 걸린 오프닝 장면 id 를 대고, 애니메틱이면 `edit_opening` update 가 장면을 통째로 바꾼다는 것(글만 주면 그림 층이 사라진다)과 부제를 대신 맞추는 길을 함께 준다. 연애 `romance-opening-title-card` 는 정지 그림 장면 id 를 댄다. 어느 쪽이 맞는지 청사진이 말하지 않거나(시간) 모델이 쓴 글을 버려야 하는(오프닝) 것은 끝맺음이 고치지 않는다.
- **안 바꾸는 것**: 생성·업로드 그림, 연애 키아트, 저작자가 쓴 부제·로고 질감·직접 고른 번들 그림.
- **청사진 기본 오프닝(2026-10-28 3판)**: 장부·턴 기록의 오프닝 결함(장르와 무관한 프리셋 스틸, 회화풍 스틸 vs 도트 게임, 오프닝 없음·꺼짐)을 결정적으로 메운다 — `src/editor/tools/blueprintOpening.ts applyBlueprintOpening`. 청사진 쓰기(`write_blueprint`)와 끝맺음 조립(`assistantV2Runtime`) 둘 다 부르며, 시작 맵이 아직 빈 맵이면 건너뛴다. **바꾸는 경우만**: 오프닝 없음·장면 0·꺼짐, 전에 이 함수가 지은 것(장면 id `bp-open-N`), 그림이 전부 «이야기에 강하게 맞지 않는 번들 스틸»이나 캐릭터 시트뿐(`blueprintOpeningReplaceable`). 생성·업로드 그림·맵 화면·글 장면 오프닝은 모델이 만든 것으로 보고 둔다. **장면**: 연출 샷(384×216, 4.2초) 2~4개를 `OPENING_ANIMATIC_TOOLS`(create_opening_animatic_shot·place_opening_background·set_opening_caption) 그대로 불러 같은 검사를 거친다 — 시작 맵 전경(볼 것이 가장 많은 창, 시작 위치 근처면 생략) → 청사진 단계 장소 맵 1~2곳(같은 장소의 층 「…지하 1층/2층」은 하나만) → 시작 맵의 주인공 시작 위치(줌 2, 작은 방은 오린 자리가 전경과 32px 칸까지 같으면 더 당기거나 전경을 반대쪽 끝으로 옮긴다 — 도구가 같은 배경 재사용을 거절한다). 마지막 장면이 끝나면 런타임이 시작 위치로 들어간다. 도중에 도구가 거절하면 원래 오프닝으로 되돌린다(반쯤 지은 오프닝 금지). **글(새 모델 호출 없음)**: 목표(playerGoal)는 첫 장면, 첫 단계 행동은 가운데, 첫 단계 느낌+「…」은 마지막 장면. `narrationLine` 이 괄호·영문 id 를 빼고 「4자리」「지하 2층」 같은 수량을 덜어 내며, 그래도 숫자가 남거나 숫자·힌트·정답·「암호는/비밀번호가」·컷신·스위치·이벤트·플레이어 낱말이 든 문장은 버리고, 「게임이 시작되면」 머리를 지운 뒤 46자로 자른다.
- **오프닝에 캐릭터 시트 금지**: `set_opening`/`edit_opening` 의 그림 장면과 연출 배경 층(`build_opening_animatic` 포함)에 걷기 칩(charset)·전투 칩·얼굴 시트(faceset)·전투 그림을 넣으면 거절한다(`characterSheetKind` — 업로드 kind, 번들 캐릭터 목록, id 의 charset/faceset 낱말). 시트 한 장 통째가 화면 가득 늘어나던 것을 막는다. 인물은 흉상·전신 그림이나 맵 장면으로.
- **격자선 스틸**: `oprn-still-manor-night`(저택 회랑) 그림에 약 78px 간격 격자선이 박혀 있어 `suitableForOpening:false` 로 뺐다(오프닝 프리셋 두 곳도 다른 스틸로). 고친 그림이 오면 되돌린다.
- **시간대 어긋남**: 출하 막힘 `assembly-time-mismatch` — 청사진(제목·목표·첫 단계), 타이틀 부제, 오프닝 첫 «지금» 장면(「…전」「그날」 같은 회상 장면은 뺀다)의 시간(아침·낮·저녁·밤)이 두 칸 이상 어긋나면 막는다(부제 「첫날 밤」 vs 오프닝 「입학식 날 아침」).
- **출하 기본값 채우기(2026-10-29 vm1)**: 싼 모델이 끝내 못 고친 출하 검사 열(`battle-bgm`·`battle-background`·`party-faces`·`hero-look`·`party-names`·`window-look`·`game-over`·`entrance-off-art`·`ending-closure`·`default-place-leak`)을 끝맺음 조립이 `src/ai/v2/story/shipDefaults.ts applyShipDefaults` 로 결정적으로 채운다(`applyBlueprintAssembly`·기본 오프닝 뒤, 같은 체크포인트 `blueprint_assembly`). 무엇이 남았는지는 출하 검사 함수(`editorDefaultsLeft`·`endingClosureProblems`·`defaultPlaceLeaks`·`offArtEntrances`) 자체로 판단한다 — 검사가 짚지 않으면 아무것도 안 바꾼다(모델이 고른 값은 그대로). **전투 곡**: 이 프로젝트에서 재생되는 음악 목록(`listAudioResources`)의 전투 곡 중 편집기 기본이 아닌 것, 마왕·공포 이야기는 어둡고 묵직한 곡 먼저, EasyRPG 곡은 마지막. **전투 배경**: 배경 없는 전투 맵에 런타임 `resolveBattleBackdrop` 의 맵 단계 순서(기후 → 던전·동굴 → 장소 이름 → 실내 칩셋)로 고른 값을 맵 `battleBackground` 로 적는다. 아무것도 못 고르면 들어오는 길(이동 명령 + 청사진 단계 순서)을 거꾸로 따라 가장 가까운 던전·동굴 조상의 배경(argon/jrpg 「마왕의 방」 → 「마왕의 동굴」 → 동굴), 없으면 바로 들어오는 맵의 배경, 그것도 없으면 숲. **파티**: 편집기 기본 칩이면 이름·청사진 이야기 낱말(마법·기사·마왕·소녀…, 여성 낱말이면 여성 칩)로 공용 칩을 고른다 — 짝 얼굴이 검토된 칩만, 그 짝 얼굴도 같이. 칩은 모델이 골랐고 얼굴만 기본이면 그 칩의 짝 얼굴, 짝이 없으면 얼굴을 비운다. **엔딩 맺음**: 부족한 것만 — 줄이 모자라면 청사진 `ending.how`·`feeling`·마지막 단계 행동, 인물 매듭이 없으면 「<주인공>은 <첫 장소>에서 시작한 이 여정을 끝까지 걸어냈다」, 그림이 없으면 이야기 종류별 맺음 스틸(강하게 맞는 번들 그림 → 설원·사막·공포·판타지·추리·학교/탈출·농장 → 농장). 엔딩 화면은 `map-view:` 를 못 그리므로 스틸만 쓴다. **기본 지명**: 제목·엔딩 이름·맺음 글의 「버들항」을 첫 장소에서 지명을 뺀 보통 이름(「마을」)으로 바꾼다. 제목이 보통 이름 하나만 남으면 고친 엔딩 이름으로. 맵 이름은 그대로 둔다. **파티 이름**: 편집기 기본 이름(「주인공」)이면 칩 이름표·이야기 낱말의 성별로 이름 목록(남 도윤·하람·이안·시온·태오·라온 / 여 서린·유하·아린·하은·소이·나래)에서 청사진 제목+인물 id 해시로 하나, 다른 인물·이벤트 이름과 겹치면 다음. 모습 뒤·엔딩 맺음 앞에 돈다. **창 모양**: 대사창 룩·창 스킨·메뉴 모양 어느 것도 안 골랐으면 ESC 메뉴 모양 `menuUiStyle` 만 고른다 — 추리·탈출·공포는 `journal`, 싸우는 판타지는 `classic`, 그 밖은 `field-list`. **게임 오버**: 공포는 `horror` 「붙잡혔다」, 그 밖은 `classic` 「쓰러졌다」, 본문은 주인공 이름으로 한 줄(`normalizeGameOverSettings`). 결과(`outcome`)를 정하지 않은 공포 아닌 게임 오버는 언제나 `recover`(귀환)로 바꾼다(`keepProgressOnDefeat`) — 메뉴 결과는 기록된 체크포인트가 없으면 「타이틀로 돌아가기」뿐이라 진 판정자가 새로 시작해 상자 보상·진행을 다 잃었다(vm5 flash; terra 는 동굴 세이브 지점 앞에서 전멸). 귀환은 진행·소지품을 두고 파티를 회복해 마지막 체크포인트 → `recoveryFallback` → 시작 지점으로 옮기고, 화면 글(「다시 일어나 도전하자」)을 그대로 보인다. **입구 그림**: `offArtEntrances`(출하 검사와 같은 판정)가 짚은 이벤트를 그림 칸으로 옮기고, 그 칸이 막힌 칸이면 모든 페이지를 `priority:'same'`·겹침 금지로(부딪혀 열림). 다른 맵에서 그 칸으로 도착하는 이동이나 시작 위치가 그 칸이면 옮기지 않는다(밟자마자 되돌아가는 왕복). 장소 이름이 칩셋 id 같은 영문 슬러그(`beodeul_city`)면 `blueprintPlaceName` 이 장소로 치지 않는다(타이틀 「beodeul_city 탈출」).
- **끝맺음 순서 한 곳(2026-10-29 vm1 재생)**: 마지막 차례의 자동 짓기는 `src/ai/v2/finish/index.ts` `runFinishAutoBuild` 하나다(본체는 `src/ai/v2/finish/` 단계 목록 — 아래 「끝맺음 단계 더하기」) — 런타임(`scripts/lib/assistantV2Runtime.ts` autoBuild)과 재생 스크립트 `scripts/qa/assistant-v2/finishReplay.mts` 가 같은 함수를 부른다(순서: 장소 짓기 → 청사진 경로(열쇠 문·단계 전투·**못 이기는 단계 전투 맞추기**·회복) → `clearLanes` → 온 게임 요청이면 `applyBlueprintAssembly` → 기본 오프닝 → `applyShipDefaults`). 재생의 첫 요청은 스위트 판이면 `suite/prompts.json` 원문, 아니면 세션 `done/001.txt` 다(steps.log 줄은 잘린다). `--followup "<후속 요청>"` 으로 첫 요청과 후속을 런타임처럼 합친 과제를 쓴다. `--snapshot <json>` 은 저장 프로젝트 대신 세션 스냅숏(`session/snapshots/*-before.json`, `{project}` 또는 프로젝트 그대로)에서 시작한다(빌드 간 이분 탐색용). 결과에 출하 막힘(`shipBlockers`) 열이 있다.
- **끝맺음 결정적 수리(2026-10-29 vm3 판정)**: 번호 입력 앞 「열렸다」 줄 옮기기는 `codeClues.alignCodeClues` 한 곳, 빈 바닥 조사 칸 옮기기는 `examineSpot.settleFurnitureSpots`(가구 칸이 없으면 4걸음 안 이름 맞는 가구) 한 곳뿐이다(야외 병합 뒤 겹치던 두 번째 경로를 뺐다). 가구 몸 넓히기는 문·관문(덩굴 문처럼 건너편으로 옮겨 주는 장치)과 싸움·이동 이벤트에는 하지 않고, 그림 입구로 옮기기(`offArtEntrances`)는 옮긴 칸 앞에 설 칸이 있을 때만 한다(벽 속 석문 그림 금지). 『스위치 «X»』처럼 감싼 토큰 이름은 아이템 이름·대사 모두 『X』로 보인다. `applyShipDefaults` 가 더 고치는 것 — 끝난 일 말투에 뒤 단계 gives 낱말을 담은 시작 목표(`lateStartObjective`, 「투숙객이 자백했다. 여관 주인에게 보고하자」)를 첫 단계 할 일로 되돌림, 같은 맵 1칸 안으로 되돌리는 이동(`transfer-self-loop`, 「꺼지는 바닥」처럼 멀리 옮기는 함정은 아님), 명령 없는 반짝임 페이지(`empty-sparkle`, 숨을 곳 제외), 다른 맵에 남은 단계 이벤트 사본이 싸우거나 엔딩을 부르는 지름길(`blueprint-stray-copy`, 청사진 장소의 정본만 남김), 조건부 출구인데 조건이 안 맞을 때 말이 없는 것(`locked-exit-silent` — 아이템 이름이나 그 스위치를 켜는 이벤트 이름으로 이유 한 줄). 그 뒤 온 게임 요청이면 `fitUnwinnableStepBattlesIn`(경로를 다시 짓지 않는 판에도 시작 파티 맞춤) → `ensureBossRest`(보스 맵에 전원 회복이 없으면 보스 4걸음 앞 「쉼터 결정」, 던전 빌더도 부른다 — 모의 전투는 만피로 시작하지만 플레이어는 잡몹에 깎이고 독에 걸린 채 온다) → `fillUnsetStepConditions`(어디서도 안 켜지는 단계 조건을 앞 단계 이벤트가 그 시점에 실제로 도는 페이지에서 켠다 — vm3 argon 추리 「사건 조사 시작」) → `orderStepBattlesIn`(단계를 여는 보스는 그 단계의 다른 선행 조건 뒤에만 나타나고, 잠김 대사가 앞 단계 이름·맵을 말한다) → `pointLockedPagesIn`(대사만 있는 잠김 페이지가 열림 조건을 켜는 유일한 이벤트를 말하지 않으면 「먼저 <바로 옆/맵>의 「그것」을 살펴보자·「말하는 이름」에게 말을 걸어 보자」 한 줄 — 인물의 진행별 잡담은 청사진 단계가 아니면 건드리지 않는다) → `refreshObjectiveRoutes`. 다른 맵 목표 꼬리는 거쳐 가는 맵 안의 다음 문 방위까지 적는다(「여관 로비 입구: 남쪽 → 여관 로비에서 서쪽 → 여관 뒤뜰 · 단서 발견」, 런타임 `objectiveTarget` 은 첫 「→」 뒤 마디를 모두 본다). 같은 줄에 다른 곳으로 가는 문이 나란하면 「· 문 셋 중 왼쪽」. 추리는 `stageMysteryCase` 가 경로 재빌드로 사라진 범인 고르기를 다시 세우고(우리 용의자 표식 「· 탐문」 페이지), 모델이 직접 지은 지목이 다른 범인을 말하면 모델 지목을 풀어 그 사람(맵에 서 있는 NPC)을 범인으로 다시 세우고, 지목 페이지는 증거 아이템을 조건으로 건다, 범인은 단서 글에 먼저 나온 이름(직함 없이도)(마지막 단계 글이 「여관 주인」처럼 가게 주인을 부르고 맵에 「주인」이 서 있지 않으면 그 주인 — `ownerSuspect`, 2026-10-31 meb2 terra: 단서는 주인을 가리키는데 풀에서 하녀를 범인으로 세워 고르기·엔딩이 모순), 마지막 단계 잠김 대사는 진행별로 「남은 단서 N개: 「…」(방위 + 실제로 놓인 물건, 의자 칸이면 옆 「탁자 위 책」)」 — 끝맺음이 단서 이벤트를 옮긴 뒤(물건 맞추기·가구 앉히기, 길목 비우기 앞뒤 두 번) `refreshRemainingClues` 가 지금 자리로 다시 쓴다(vm5 terra 추리: 「난로 옆 보관함(동쪽)」이 남았는데 이벤트는 가운데 안락의자). 2026-10-29 vm4·vm5 판정 뒤 추가: 끝맺음 첫머리 `stepSubjects.settleStepSubjects` 가 사람과 이야기하는 단계(「여관 주인의 이야기를 듣고」)의 투명 칸을 그 사람(Actor 칩, 길을 막으면 그림 없이 이름만)으로, 진행 낱말뿐인 칸(「증거 수집」)은 결과 물건·살펴보는 대상 이름으로 세우고 함수가 넣은 「X을 살펴보았다」 자리표시 줄만 바꾼다. 추리는 증거 물건을 주는 단계를 심문으로 잡지 않고(용의자 0명 방지), 범인 고르기를 거치지 않고 같은 엔딩을 부르는 지름길 이벤트를 닫고(마지막 단계를 지목 이벤트로), 지목 증거를 아무도 주지 않으면 단서 단계가 주게 하고, 「남은 단서 3」 페이지 이름이 이벤트 이름이 된 판과 대사 속 「ev_…」 id 를 이름으로 되돌린다. 진행 낱말(「수사 시작」「모든 단서」)은 증거 이름으로 쓰지 않는다. `pointLockedPagesIn` 은 말하는 사람 대사(speaker·「이름: …」·「· 탐문」)에 「먼저 …」를 붙이지 않는다. 이미 지어진 판의 진행 낱말 증거 아이템(『수사 시작』)은 `renameProgressEvidence` 가 작은 소지품 이름(「떨어진 은단추」…, gives 글 해시로 고정)으로 바꾸고 「『…』을 알아냈다」 줄을 뺀다. 남은 단서 안내는 우리 용의자 단계를 「용의자 「A」·「B」·「C」에게 증거 내밀기」로(범인 한 명 이름을 대지 않는다), 같은 맵에 선 사람에는 방위를 붙이지 않는다. `fillUnsetStepConditions` 는 증거 제시 페이지면 맞는 증거 갈래 안에서 켜고(말만 걸어도 켜지지 않게), 그 뒤 `fillStaleObjectives` 를 한 번 더 돈다. `dressInteriorExits` 는 남쪽 막다른 틈 위의 조용한 이벤트(시작 목표)·시작 칸을 한 칸 안으로 옮기고 틈을 메운다(빈 시작 맵 「여관 로비」 (8,13)). 지목 증거를 사람이 말 끝에 그냥 건네면 `evidenceOnThing` 이 그 물건을 사람 둘레 2~7걸음의 걸어 닿는 바닥(가구 곁 먼저)에 발밑 조사 칸 `<사람 id>_evidence`(반짝임 2칸)로 옮긴다 — 사람은 「남서쪽 의자 옆 바닥에서 뭔가 반짝이던데」라고 자리를 말하고, 그 칸은 사람의 단계 스위치가 켜진 뒤에만 증거를 준다. 남은 단서 안내는 「「여관 주인」이 말한 「떨어진 은단추」」로 쓰고 그 칸이 주는 것도 단계 결과로 센다. 추리 깊이는 `deepenCase`(우리 사건 틀에만, 다시 불리면 앞서 쓴 줄을 걷고 지금 자리로 다시 쓴다): 범인 진술 끝에 「<증거가 나온 맵>엔 간 적도 없소」(같은 맵에 서 있으면 「어젯밤 <자리>엔」), 범인에게 증거를 내밀면·지목을 증명하면 그 진술과 증거 자리가 맞지 않는다는 서술, 오답 지목은 그 사람의 머문 곳·증인·「처음 본다」로 반박, 증거 설명은 나온 자리. 끝맺음 첫머리 `stepSubjects` 는 『필요한 것』·『단서』처럼 스위치 토큰이 물건처럼 새어 나온 「알아냈다·받았다」 줄과 「필요한 것이 있어야 할 것 같다」(뒤에 「먼저 …」가 있을 때)를 빼고, 사람 대사 머리의 일반 역할 낱말(「투숙객:」)을 이벤트 이름으로 맞춘다. `fillUnsetStepConditions` 는 앞 단계에 증거 제시 페이지가 있으면 그 페이지를 고른다. 2026-10-29 vm4 argon 뒤: 고르기에 나오는 용의자가 맵 어디에도 없으면(유령 용의자) 모델 지목을 풀고 사건을 다시 세운다. `alignEvidenceToText` 는 증거를 주는 페이지의 「X을 발견했다」 물건 이름으로 증거 아이템 이름을 맞춘다(『진흙 묻은 조각』→『뜯어진 단추』, 대사 속 『옛 이름』도 함께). `polishCaseNames` 는 사람처럼 읽히는 투명 지목 칸 이름(「범인 투숙객」)을 「범인 지목」으로 바꾸고, 「범인을 밝히려면…」 안내만 든 투명 칸(「수상한 손님」)을 지우고, 「(남은 단서 N)」 꼬리 목표를 방위 꼬리 목표로 다시 쓴다. `requireInterrogation` 은 용의자마다 「들음」 스위치(`sw_case_heard_*`)를 탐문·증거 페이지 첫 줄에서 켜고 지목 페이지 조건에 모두 걸며, 그 앞에 같은 조건의 「탐문 남음」 페이지(「아직 「A」의 이야기를 듣지 못했다」를 스위치 fork 로 아직 안 들은 사람만)를 둔다 — 페이지 조건은 OR 가 없어 들은 사람을 빼는 일은 fork 가 한다. 남은 단서 안내 페이지에도 같은 fork 줄을 붙인다. 끝맺음 맨 끝(`refreshObjectiveRoutes` 뒤) `gateSuspectObjectives` 가 용의자 대화 페이지의 목표를 「들음」 스위치 fork 사슬로 감싼다 — 꺼진 용의자가 있으면 「아직 이야기 안 한 용의자 「A」에게 말을 걸어 보자.」, 모두 들었을 때만 원래 목표(지목 자리, 없으면 「용의자들의 이야기를 모두 들었다. 「범인 지목」에서…」). `fillUnsetStepConditions` 가 증거 제시 페이지를 고르는 것은 그 페이지 조건이 앞 단계 결과이거나 그 페이지가 내밀게 하는 증거일 때만이다(앞 단계와 지목 단계가 같은 사람이면 지목 페이지가 골라져 첫 단계 조건이 엔딩 갈래 안에서야 켜졌다 — vm3 argon 추리 회귀). 끝맺음 맨 끝: 계단 그림 한 칸에만 남은 층 이동을 `fitStairTransfers` 로 계단 폭 전체에(출하 `exit-hidden`), `alignObjectiveThings` 가 목표 글의 꾸민 물건 이름(「단서 정리 책상」처럼 꾸밈말+가구 낱말인데 이벤트 이름·그 맵 그림 이름표 어디에도 없는 것)을 실제 대상 이벤트(지목 목표면 지목 칸, 아니면 다음 청사진 단계)의 「이름」으로 바꾼다. 남은 단서·증거 자리 안내의 물건 이름은 이름표 꼬리(「책장 1w」「탁자 조각 LB」「상단」)를 뗀다(`thingWords`). 사건을 다시 세워 범인이 바뀌면 `alignCulpritLines` 가 모델의 옛 범인 지칭을 맞춘다 — 범인이 아닌 용의자 이름·역할 낱말(새 범인 이름에 없는 것)을 주어로 범인이라 부르는 줄(「저 투숙객이 범인이었어요」「범인은 X」「X가 훔쳤다」「X의 짓」, 부정 줄 제외)은 새 범인 이름으로, 범인이 아닌 사람의 자백 장면(「죄송합니다… 돌려드리겠습니다」)은 그 사람이 새 범인을 본 목격 증언 두 줄로(스위치·아이템 명령은 그대로) 바꾸고, 범인 갈래의 말하는 이 없는 자백 줄은 범인이 말하게 한다.
- **조건부 출구의 «막힘 한 줄» 은 걸어 들어가는 출구에만(2026-11-13)**: `silentLockedExits` 는 이동 명령을 가진 페이지가 모두 저절로 도는 페이지(auto·parallel)인 이벤트를 세지 않는다 — 엔진 무대 오프닝 컷신(`ev_opening_stage`, 자기 스위치 조건 + 끝에 시작 위치로 이동)을 «조건부 출구» 로 읽어, 끝맺음이 그 뒤에 한 번 더 돌면 조건 없는 자동 페이지 «아직 이쪽으로는 갈 수 없다.» 를 붙였고(그 맵에 들어올 때마다 저절로 뜬다) 안 돌면 출하 차단 `locked-exit-silent` 로 남았다(명세 은행 jrpg-w2 — 끝맺음 자동 짓기가 오프닝 저작 뒤에 다시 도느냐에 따라 갈렸다). 시험 `test/aiV2SilentLockedExitAuto.test.ts`.
- **단계 전투 맞추기**(`blueprintPath.ts` `fitUnwinnableStepBattles`): 청사진 단계 맵의 길막 전투(도망 불가·보스/마왕 이름)를 시작 파티(최고 초기 레벨)로 12번 모의 전투해 승률이 0.5 미만이면 `fitTroopCopy(...,"boss")` 사본으로 바꾼다. 몬스터 파티 게임은 건너뛴다(argon/flash jrpg: 맞추지 않은 마왕에게 승률 0%).
- **길 전투 예산**(`pathBattleBudget.ts fitPathBattlesIn`, 끝맺음에서 `fitUnwinnableStepBattlesIn` 바로 뒤, 2026-10-29 vm4 argon·flash jrpg: 촌장 자리 드래곤(보스 맞춤 사본, 모의 손실 64%) 뒤 HP 174/514 로 동굴 임프에 전멸 · 30분 안에 동굴 두 번째 거미전에서 시간 초과): 청사진 단계 맵의 전투(이벤트 `battleProcessing`·조우표)를 보스(마지막 단계 이벤트의 전투, 없으면 마지막 단계 맵의 가장 센 도망 불가 전투)·길목(그 밖의 도망 불가)·잡몹으로 나눈다. 닿으면 싸우는 이름 없는 상징 적은 4개까지(넘으면 뒤에서 지움). 보스 앞 전투의 모의 HP 손실 합 ≤ 60%(길목 무게 2·잡몹 1, 각 상한 35%·20%, 승률 100%), 보스는 쉼터 뒤 만피로 승률 ≥ 95%·손실 ≤ 70%, 평균 턴 상한 잡몹 4·길목 6·보스 10. 넘치면 `troop_path_*`/`enemy_path_*` 사본에서 공격·마력 15%, 턴이 넘치면 HP 15% 씩 내리기만 한다(시드 고정 24판). 시작 회복약이 보스 앞 전투 수보다 적으면 채운다(`startHealingItem`). argon 재생: 드래곤 손실 64%→14%·8.2→3.3턴, 임프 27%→9%, 마왕 12.2→8.8턴, 회복약 3→4. flash 는 이미 예산 안(거미 10%×3, 보스 8.5턴). **vm5 보강**(terra jrpg 「Lv1 동굴 박쥐 2마리가 매 턴 60~80+독 30, 전멸」): 예산은 그 전투를 이미 잡았지만(사본 공격·마력 1) 피해가 기술 위력(독침 53)에서 나와 능력치를 내려도 줄지 않았고, 독(「전투 종료 후 유지」)과 방어 하락이 다음 박쥐전으로 이어지는 것을 따로 잰 모의는 못 봤다. 이제 (1) 길 = 시작 맵 → 단계 맵, 단계 사이 통로 맵(`mapRoute`)까지, 전투 = 이벤트(공통 이벤트 호출 포함)·조우표·옛 조우 목록(`troopIds`, 조우율 > 0)·필드 스폰; (2) 보스 앞 전투는 앞 길 전투가 거는 남는 해로운 상태(`stateClearsOnBattleEnd` 가 아닌, 지속 피해·행동 제한·능력 하락)를 지고 잰다(`simulateBattle` 새 입력 `startStateIds`); (3) 강하면 사본 적의 피해 기술도 무리별 사본 `skill_path_*` 으로 바꿔 위력을 15%씩 함께 내린다. terra 재생: 박쥐전 손실 20%→7%(독 지고 32%→20%), 3.7→2.7턴. 독 지고 재도 남는 보스 손실 74% 는 쉼터(`ensureBossRest`) 뒤라 재지 않는다. **첫 레벨업**(vm5 argon jrpg 「첫 전투 보상 경험치 346 인데 메뉴에는 Lv 1 그대로」 — 기본 곡선 `{base 1, extra 677, acceleration 40}` 은 Lv2 까지 678): 예산 끝에 `fitFirstLevelUp` 이 첫 길 전투(보스 아님) 무리의 경험치 합으로 시작 레벨 → 다음 레벨이 되도록 시작 파티 맨 앞 배우의 곡선 세 값을 같은 비율로 줄이고, 그 곡선과 같은 곡선을 쓰는 배우 전부에 적는다(나중 합류도 같은 속도). 비율이 0.2 아래면(첫 전투 경험치가 너무 작으면) 손대지 않는다. 레벨이 빨라지는 쪽이라 시작 레벨로 잰 위 예산은 그대로 성립한다. argon 재생: extra 677→345(Lv2 필요 678→345, 첫 임프전 346). **사본은 자기 적 참조를 들고 간다**(2026-10-31 script-ab sab-1031 던전 1회차 A·B 둘 다 «보스 반피 대사 안 뜸»): `pathCopy` 가 무리·멤버만 사본 적으로 바꾸고 전투 이벤트 페이지 조건(`enemyHpBelow` 등)의 `enemyId` 는 원본에 남겨, 전투에 없는 적을 보는 반피 페이지가 영원히 거짓이었다. 이제 사본 무리의 `battleEventPages`·`battleGuests`·`afterBattle` 안 `enemyId`/`enemyIds` 를 사본 적으로 바꾸고(`remapEnemyRefs`), 예산 시작에 이미 있는 `troop_path_*` 도 `repairPathTroop` 으로 고친다(되풀이 안전). 시험 `test/aiV2PathBattleCopy.test.ts`.
- **지난 목표·죽은 엔딩 조건**(`shipDefaults.ts`): `staleMilestoneTargets`(목표를 안 바꾸는 이정표 이벤트, 엔딩 제외)가 짚은 이벤트에 다음 청사진 단계 이벤트 이름(없으면 그 이정표를 읽는 첫 이벤트 이름)으로 「…을/를 찾아가자」 목표를 붙인다(deepseek/jrpg `objective-missing`). 새 출하 검사 `ending-condition-unset`(`shipChecks.ts endingConditionsUnset`): `triggerEnding` 이 겨누는 엔딩의 스위치·변수 조건을 아무 명령도 안 켜면 막힘 — 고치기는 그 조건만 지운다(`dropDeadEndingConditions`, flash/escape `switch_escape_success`). 「켜는 곳」은 페이지 조건·fork 조건 밖의 명령과 시작 세션 값이다(`writtenStateIds`).
  - 2026-10-29 standin monster: 「아이템이 없으면」(`present:false`) 조건은 진행을 읽는 것이 아니다(다 쓴 포획구슬을 다시 채우는 주민) — `readers` 가 세지 않는다. 이전에는 엄마·보물 상자가 구슬을 주면 다른 집 주민을 다음 이정표로 보고 「「mx_map_grove_house_resident」를 찾아가자」(이름 없는 이벤트의 id)를 걸어 본 목표를 덮었다. 이름 없는 이벤트는 목표 대상 이름으로 쓰지 않는다.
- **체육관 마을 도착 목표**(`shipDefaults.ts fillGymArrivalObjectives`, 2026-10-29 standin monster: 박사의 「…새순 마을로 가자」가 마을에 와서도 그대로였고 체육관을 가리키는 목표는 말을 걸지 않아도 되는 길가 라이벌만 걸었다): `monsterCampaign.badges` 마다 그 마을(`cityMapId`)로 들어오는 다른 원정 장소(`locations`)의 이동 명령 앞에 «배지 목표의 앞 조건 켜짐 · 배지 꺼짐» fork 로 배지 목표 글(방위 붙임 — 「새순 마을의 새순 체육관에서 새잎 배지를 받아라 (새순 체육관 입구: 동쪽)」)을 건다. 마을 안 건물에서 나올 때는 걸지 않는다(라이벌·체육관 장치의 자세한 목표를 덮지 않게). 두 번 불러도 같다.
- **관문 레벨 곡선**(`monsterRouteLevels.ts fitGateLevelCurve`, 끝맺음 `applyShipDefaults` 에서 길 곡선 바로 앞, 2026-10-29 standin monster: 스타터 Lv8 인데 관장·관측탑 보스·챔피언이 모두 Lv7): 원정 목표(`monsterCampaign.objectives`) 순서대로 그 스위치를 켜는 이벤트의 트룹이 관문이다(전투 없는 목표는 건너뜀). 첫 관문 목표 = max(원래, 스타터+1), 다음 관문 = max(원래, 앞 관문 최종 레벨+1). 같은 맵에서 관문 레벨 이하로 싸우는 다른 트레이너(관원)도 같은 폭으로 올리고, 관문보다 높은 전투(전설 조우)는 둔다. 올린 관문은 기준 파티(`monsterBalanceParty`)가 도착 레벨(스타터 경험치 + 길 트레이너 전부 + 앞 관문·관원 경험치, 야생 제외)에서 시드 고정 모의전 40판 80% 이상 이겨야 하고, 못 이기면 한 레벨씩 덜 올린다. 경험치 나누기(`rewardPolicy.expShare`)가 꺼져 있으면 **고를 수 있는 스타터 각각 혼자서도**(첫 giveMonster 가 든 이벤트의 선택지 전부, 그 종의 곡선으로 잰 도착 레벨) 80% 를 넘겨야 한다 — 경험치는 싸운 몬스터만 받아 잡은 동료가 관문 레벨까지 크지 않기 때문이다. 스타터를 곡선 시작점으로 내리는 쪽은 버렸다 — 풀 스타터 Lv7 이 1번길 불꽃 트레이너 Lv4 를 3%, 같은 풀 종 관장 Lv7 을 30% 이겼다. standin: 동료 포함 파티로만 재던 판은 보스 7→8·챔피언 7→9 로 올렸는데 런타임 풀 스타터 판이 비행 보스에서 졌다(혼자 도착 Lv10 에서 보스 Lv8 25%·챔피언 Lv9 0%). 스타터별 혼자 검사 뒤에는 관장 7 · 보스 7 · 챔피언 7 그대로(풀이 비행을 못 넘어 못 올림) — 모델 원래 레벨이다. 물 스타터 혼자 풀 관장 Lv7 0%·풀 스타터 1번길 트레이너 33% 는 아래 「필수 전투 스타터 맞춤」이 막는다.
- **원정 지원 장치**(`monsterRouteLevels.ts equipMonsterCampaign`, 끝맺음에서 관문 곡선 바로 앞): ① `rewardPolicy.expShare` 가 정해지지 않았으면 켠다 ② 필수 트레이너가 둘 이상인 길에 회복이 없으면 처음 들어오는 칸(시작 맵에서 오는 도착 칸)에서 3~10걸음, 트인 칸에 「회복의 샘」(`place_savepoint` heal·checkpoint, id `<맵>_heal_spring`)을 둔다 ③ 관원 전투가 있는 관문 맵에 회복이 없으면 체육관 안내원(id 에 `gym_guide`)에게 「동료들을 회복할까요?」(`recoverAll`)를 붙인다. 실제 플레이어는 회복 장치가 없으면 회복하지 않는다 — 장치가 없는 구간은 남은 HP 를 이어 잰다.
- **필수 전투 스타터 맞춤**(`monsterRouteLevels.ts fitRequiredBattlesToStarters`, 끝맺음에서 곡선 뒤 — 곡선·길·맞춤을 바뀌는 것이 없을 때까지 최대 3바퀴 돌려 멱등): 필수 전투 = 원정 맵 이벤트 전투 중 도망칠 수 없고 고르기(`choices`) 가지 안이 아닌 것(라이벌 재대결·전설 조우·조우표 트룹 제외). 단계 순서(관문 i 앞 길 트레이너 → 관문 맵 관원 → 관문)대로 고를 수 있는 스타터 각각을 `starterOutcome` 으로 잰다: 파티 = 도착 레벨 스타터(앞) + 그 단계까지 **이벤트로 받은 동료**(`campaignGifts` — 원정 목표 setSwitch 뒤의 giveMonster, 받은 레벨 그대로). 잡을 수 있는 몬스터는 세지 않는다(포획은 실패할 수 있다). 시드 고정 모의전 40판 80%, 평균 남은 HP 가 min(파티 최대 × 0.35, 들어온 HP 절반) 미만이면 아슬아슬 — 진 것으로 친다(0.25 로는 런타임 물 스타터 관장전이 파티 23% 로 이겼다). 고를 수 있는 스타터에서 선물 동료(`campaignGifts`)는 뺀다 — 스타터 고르기 갈래에 끼운 선물이 「혼자 싸우는 스타터」로 잡혔다. 같은 (단계, 순번) 묶음은 남은 HP 를 이어 재되 맵에 회복 장치가 있으면 판마다 회복. `fitGateLevelCurve` 도 같은 `starterOutcome`. 못 넘기면 순서대로 ① 선물 동료: 그 단계 바로 앞 원정 목표를 켜는 모든 setSwitch 뒤에 「○○가 동료가 되었다!」+giveMonster(그림 있는 적 레코드가 있는 잡을 수 있는 종 중 그 레벨에서 **그 단계 관문 트룹**에게 ×2 기술을 아는 종, 점수 = min(막힌 스타터의 이 판 승률, 모든 스타터의 관문 승률) 최고, 레벨 = 가장 약한 스타터 도착 −2 — 길 트레이너 기준으로 고르면 풀 관장 앞에 바위 동료가 왔다) ② 막힌 스타터의 나중 ×2 피해 기술 하나를 스타터 레벨로 ③ 레벨 깎기(가장 약한 스타터 도착 −1 아래로는 안 됨) ④ 관문 아닌 트룹 몬스터를 길 풀숲 종으로. 띠 위쪽: ⑤ 어느 스타터든 평균 남은 HP 가 0.8 을 넘으면 가장 약한 스타터가 띠 안인 동안 상대를 한 레벨씩(원래 +3 까지) 올린다 ⑥ 종 다시 고르기(관문 아닌 트룹): 같은 맵(길·체육관)의 앞 필수 트룹이나 관장이 이미 쓴 종·트룹 안 겹침이면, 또는 그래도 쉬우면(0.05 이상 나아질 때만) 아직 안 쓴 종으로 바꾼다 — 후보는 그림 있는 종 중 스타터·선물·최종형/전설(포획률 < 0.4) 제외, 차례는 체육관이면 관문과 타입을 나누는 종 → 이 단계까지 잡히는 길 풀숲 종 → 첫 단계 종, 앞 차례에서 띠 안이면 그 차례, 후보는 차례 → 상성 치우침(모의전 없이 기술 타입 배율로 잰 「가장 쉬운 스타터 ÷ 가장 어려운 스타터」) 순, 칸마다 차례당 앞 2종·모두 6종까지만 모의전하고 띠 안 후보가 나오면 멈추며, 후보 시험은 가장 어려운 스타터부터 재다 띠 아래로 떨어지면 나머지를 안 잰다. 관문은 앞 관문과 구성이 똑같을 때만 같은 규칙. 그다음 ⑤ 를 다시. 「앞」 트룹만 보므로 두 번째 끝맺음이 바꾸지 않는다. 종을 바꿀 때는 레벨·기술을 비우고 옮긴다(같은 레벨이면 `speciesEnemyAtLevel` 이 아무것도 안 해 바꾼 종이 옛 종의 능력치·기술을 들고 있었다 — 그때 「다양성」은 이름만 바뀐 토리프였다). ⑦ 그래도 가장 쉬운 스타터가 0.8 을 넘으면 상대 하나에 「그 스타터에게 ×2 이상, 남은 HP 0.5 아래 스타터에게는 ×1 이하」인 피해 기술(어느 종이든 배우는 것, 위력 낮은 순 앞 4개)을 가르친다 — 레벨은 약한 스타터까지 세지고 이 기술은 쉬운 스타터만 아프게 한다. 가르친 기술(그 종이 배우지 않는 기술)은 `relevel` 이 레벨을 옮겨도 남긴다. 끝맺음 기록용 `requiredBattleReport`(바꾸지 않고 판마다 스타터별 승률·남은 HP). standin(최종): 1번길 회복의 샘(10,25), 체육관 안내원 회복, 스타터 고를 때 선물 솔라모스(벌레·불꽃) Lv6, 1번길 트레이너 피오르 Lv6·해마린 Lv6·루미링+몽환아 Lv5, 관원 해마린·마리오네·미르핀 Lv8(풀 종은 물 스타터에게 띠 밖)·관장 토리프 Lv8, 보스 피오르 Lv8·챔피언 해마린 Lv9(보스와 똑같던 피오르를 바꿈), 모의전 남은 HP 37~79%. 맞춤 모의전은 입력(트룹·적 레코드·영웅 레벨·파티)이 같으면 결과를 재사용한다(`fitSimulate` 캐시 — 바퀴 셋·후보 되돌리기가 같은 판을 다시 잰다). 끝맺음 전체(finishReplay, 부하 평균 30~40): 7분 00초 → 2분 33초, 맞춤만 416초 → 124초. 런타임 시나리오는 「가장 좋은 기술」(`skill:best`)로 싸우고 장치가 있는 곳(1번길 샘·체육관 안내원·센터)에서만 회복하며, 전투마다 남은 HP 를 `QA_MON_OUT/<tag>-before.json`·`<tag>-after.json`(라이브 세션 `__oprnDebug.monsterPartyHp()`, 결판 뒤는 전투가 세션에 HP 를 되쓴 뒤·승리 뒤 회복 명령 전)에 남긴다. 결과 창 DOM 의 「현재/최대」는 나와 있던 한 마리뿐이라 표로 쓰지 않는다. 승리 뒤 기술 배우기 질문은 확인키만 누르는 플레이어처럼(예 → 첫 기술 잊기) 넘긴다.
- **길 몬스터 레벨 곡선**(`monsterRouteLevels.ts fitRouteLevelsToGates`, 끝맺음 `applyShipDefaults`, 2026-10-29 standin monster: 스타터 Lv8 에 1번길 야생 Lv2~4·트레이너 Lv3~4라 길에서 레벨이 오르지 않았다): 원정 길(`locations` kind route)마다 다음 관문 = 이동으로 바로 이어진 배지 마을 중 가장 앞 배지(없으면 첫 배지), 관문 레벨 G = 배지를 켜는 이벤트가 싸우는 트룹의 가장 높은 적 레벨, 직전 레벨 P = 스타터(첫 배지) 또는 앞 관장. 곡선 [max(1, min(P,G)-2), max(lo, G-1)]. 길의 가장 높은 레벨이 lo 보다 낮을 때만 길(조우표 levelMin/levelMax·길 트레이너 적)을 가장 낮은 레벨에서 떨어진 만큼 lo 위로 올리고 hi 에서 자른다. 트룹마다 스타터 혼자(레벨 P, `monsterBalanceParty`)가 시드 고정 모의전 40판에서 80% 이상 이기는 데까지만 올리고, 못 이기면 한 레벨씩 덜 올린다 — 곡선대로 다 올리자 새로 배운 타입 기술 때문에 Lv6 비행 노멀 한 마리가 Lv8 풀 스타터를 94% 이겼다(런타임 QA 에서 1번길 트레이너에게 졌다). 종 적 레코드는 `speciesEnemyAtLevel`(야생 굴림과 같은 계산)로 능력치·기술을, 경험치는 레벨 비로 다시 쓴다. 다른 맵에서도 쓰는 적 레코드는 두고, 이미 곡선 위면 손대지 않는다(멱등). standin: 야생 2~3 → 3~4(한 항목 5~6), 트레이너 Lv3 → 4, 두 마리 트레이너는 그대로 — 스타터 Lv8 이 관장 Lv7 보다 높은 판이라 길이 오를 틈이 작다.
- **시작 칸 틈**(`exitDress.ts closeGaps`): 막다른 틈을 메울 때 시작 위치가 그 틈 위면 가장 가까운 지나갈 수 있는 빈 칸(이벤트·틈 아님)으로 시작을 옮긴다(terra/escape: 시작이 벽에 묻혀 `start-position-blocked`).
- **빈 껍데기 맵 치우기**(`blankStart.ts retireOrphanMaps`, 끝맺음 `clearLanes` 의 `sealEscapeExits` 바로 뒤): 이벤트도 들어오는 이동도 없는 맵(게임 점검 `orphan-empty-map`)을 지운다 — 같은 이름의 쓰는 맵이 따로 있거나(장소를 두 번 지은 빈 사본: vm1 argon/jrpg 「시작 마을」·「마왕의 방」, flash/mystery 「2층 객실」) 청사진 장소가 아닌 맵(탈출 봉인이 끊은 argon/escape 「밀실 뒷방」)만. 그 이름의 유일한 청사진 장소 맵은 남긴다. 이동만 든 맵(계단 링크뿐인 위층 사본)도 들어오는 길이 없으면 같은 규칙으로 지운다. 그 앞에 `dropShadowedStairLinks` 가 같은 칸에 모델 이동(다른 맵으로)과 겹친 빌더 계단 링크(`<맵>-link-N`)를 뗀다 — 모델이 그 계단을 다른 곳으로 이었다는 뜻이다. 실내 빌더 위층(`builders/interior.ts buildUpperFloor`)은 이전 차례 상태가 없어도 같은 이름이고 이 아래층으로 내려가는 링크가 있는 맵을 다시 쓴다. 2026-10-29 vm3 argon 추리: 「여관 1층」을 「올라가는 계단」과 함께 세 번 다시 지어 「여관 2층」 15×15 가 셋, 모델 「여관 2층」의 계단이 「여관 2층 2층」을 또 지어 고아 위층 셋이 unreachable-map 막힘 3 으로 남았고, 1층 계단 (7,3)은 피해자의 방 문과 빈 위층 링크가 겹쳤다. **요청 시작 때 있던 맵은 지우지 않는다**(2026-10-31, `orphan-maps` 단계가 `env.request.project.maps` 를 넘긴다) — 지우면 「맵 소실 확인」 카드가 뜨고, 거절되면 그 턴 변경이 통째로 버려진다. meb1 terra 추리: 고쳐 짓기가 「시골 여관 뒷방」 문을 지운 뒤 이 단계가 뒷방을 지우려 해 턴 3~7 이 모두 거절로 끝났다. 남긴 맵은 모델에게 「다시 잇거나, 사용자가 원할 때만 지운다」는 메모로 알린다.
- **번호 단계 판별 넓힘**(`blueprint.ts isCodeStep`): 이름·행동에 「비밀번호 입력」류 낱말이 없어도 `needs` 가 번호·암호 단서이고 행동이 여는(열·풀·번호) 단계면 번호 단계다(vm2 flash 「금고 열기 — 단서를 조합해 얻은 번호로 금고를 연다」 needs 「비밀번호 단서」 → 조사만으로 열쇠가 나왔다). 그러면 `blueprint-code-bypass` 로 경로 빌더가 금고를 번호 입력 고리로 다시 짓는다. 앞 단계 단서 이벤트를 그대로 두는 경우엔 따로 쪽지를 세우지 않고 그 이벤트의 얻는 페이지 대사에 「<단서>: 네 자리 숫자 「NNNN」가 적혀 있다」를 넣는다(`tellCode`). 그대로 둔 이벤트의 「X 조사를 살펴보았다」(이름 그대로)는 「X를 살펴보았다」로(`lookLine`·`fixLookLines`).
- **방탈출 출구를 남쪽 벽 틈으로**(`exitDress.ts southExitDoor`): 방탈출에서 문 노릇 이벤트가 그림 없는 칸이고 북벽 발치에 문 그림 자리가 없으면(가구로 꽉 참), 남쪽 벽 틈(없으면 바닥과 맞닿은 남쪽 띠 한 칸을 바닥으로 튼다 — 가운데에 가까운 칸)에 문 이벤트를 옮기고, 칩셋에 `doormat` 이 있으면 틈 앞 바닥에 깐다. 틈의 시작 칸은 틈 앞으로, 조용한 시작 목표 이벤트는 문이 있던 자리로. 옮겨서 다른 조사 칸이 닿지 않게 되면 하지 않는다. vm2 terra 「멈춘 시계의 방」: 잠긴 출구 (1,6) 구석 → 남쪽 틈 (3,7)(판정자가 출구로 본 통로), flash 「잠긴 방」: 방 한가운데 보이지 않던 문 (5,4) → 새로 튼 남쪽 틈 (4,8). 북벽 쪽은 gamepath 작업자 미완 변경을 얹었다 — 방탈출이면 남쪽 틈이 없어도 출구가 안 보일 때 북벽 문을 찾고, 바닥에 선 옛 문 그림을 걷고, 북벽 발치의 한 칸 소품을 출구가 있던 칸으로 옮겨 그 자리에 문을 세운다(조사 칸이 막히면 되돌림).
- **시작 목표는 한 번만 도는 페이지에**(`discoverability.ts planObjective` at:start · `runsOnce` · `repeatingStartObjectives`, 끝맺음 `shipDefaults.ts moveRepeatingStartObjective`): 자체 스위치·스위치로 스스로 꺼지지 않는 자동 페이지(예: `ev_scene_mood_*` 분위기 페이지)는 맵에 들어올 때마다, 불러오기 뒤에도 다시 돈다. 거기 실린 시작 목표는 걷어 내고 `ev_objective_start`(자동 → 자체 스위치 A, 이벤트 `trigger`/`commands` 와 페이지 `movement` 를 갖춘 정상 모양 — 없으면 `prepareWebExport` 가 「trigger가 객체가 아닙니다」로 거절)로 옮긴다. vm2 deepseek 「잠긴 서재」 A6.
- **미끼 문 그림 걷기**(`exitDress.ts clearDecoyDoorArt`, `dressInteriorExits`): 이동 없는 문 이름 이벤트가 하나뿐이고 그것이 문 그림 위에 서 있으면, 이벤트 없는 같은 이름 문 그림 칸과 그 위 문 조각·위 3줄 문틀/아치(x±1)를 3·4층에서 지운다. 문 이벤트가 옛 `tex_easyrpg_*` 그림을 쓰면 투명으로(문 그림이 보이게). deepseek 판: 판정자가 열쇠를 들고 조사한 (5,3) 나무문+아치는 이벤트 없는 장식이었고 진짜 문 (3,3)은 쇠창살 스프라이트로 가려져 있었다.
- **도구 인자 관대화**: `set_opening` 은 `scenes` 가 필수가 아니다 — `{enabled:false}` 는 지금 장면을 둔 채 끄고, 장면 하나를 객체로 보내도 받으며, 장면 없이 꺼져 있던 오프닝에 새 장면을 주면 켠다. `"false"` 글자도 받는다(argon 「같은 인자 모양 오류 7번」). `set_title_screen` 은 `bgm:`·`picture:` 머리를 떼고 대소문자를 맞추며, `backgroundResourceId:""` 는 청사진 그림으로 바꾼다(지우기만 하면 시스템 기본 눈 마을이 다시 나왔다). 없는 id·못 쓰는 그림 오류는 청사진 그림 id 를 한 줄로 알려 준다.

## 모델 호출 무응답 한도·고치기 차례 상한 (2026-10-29 vm1 argon)

- **호출 단위 무응답 한도**(`src/ai/piAgent/providerRetry.ts` `modelStallLimits`·`withModelStallLimits`, 적용은 `scripts/lib/piAgentRuntime.ts` 의 streamFn):
  첫 이벤트 `OPRN_MODEL_FIRST_EVENT_TIMEOUT_MS`(기본 180000) · 이벤트 사이 `OPRN_MODEL_IDLE_TIMEOUT_MS`(기본 90000) 를 호출 옵션으로 넘긴다(pi-ai 는 호출 옵션을 환경 변수·모델 compat 보다 먼저 본다).
  이미 정해진 값보다 짧을 때만 줄이고, 0 이면 우리 상한 없음. 사용자 지정(openai-compat:*) 엔드포인트는 늘 씌운다 — 엔드포인트 「첫 토큰 대기」 600초가 토큰 사이 감시까지 10분으로 늘려 호출 하나가 10분씩 잡혔다.
  다른 제공자는 OPRN_MODEL_* 를 명시했을 때만. 감시가 끊은 호출(「timed out while waiting for the first event」·「stalled while waiting for the next event」)은 같은 기록으로
  `OPRN_MODEL_STALL_RETRIES`(기본 2)번 다시 요청(`provider_stall_retry`)하고, 그래도 조용하면 차례를 실패 문장으로 끝낸다(`provider_stall_giveup` + error — 적용한 변경은 남는다). 확인: `bun scripts/qa/model-stall-probe.mts`(헤더만 보내고 침묵하는 가짜 끝점).
- **화면 검수 고치기 차례 상한**(옛 `vqaFixBudget.ts` — 2026-10-30 할 일 고리로 대체, 2026-11-11 리팩토링 R1 에서 파일 삭제): 고치기 지시를 낸 차례마다 쓰기 도구 `OPRN_V2_VQA_FIX_MAX_CALLS`(12)회 · `OPRN_V2_VQA_FIX_MAX_MS`(600000) ·
  같은 도구+같은 인자 실패 `OPRN_V2_VQA_FIX_SAME_FAILS`(2) · 같은 도구 실패 `OPRN_V2_VQA_FIX_TOOL_FAILS`(4). 넘으면 실행하지 않고 «남은 결함으로 보고하라» 거절을 돌려주며 `v2.vqa.fix_cap` 을 한 번 남긴다.
  읽기 도구(inspect·list_·find_·get_·read_)는 세지 않는다. 판 사이 반복은 기존 `vqaActionable`(두 판 연속 그대로 = stuck)·`VQA_MAX_ROUNDS` 가 막는다 — 이 상한은 **한 차례 안**의 반복이다
  (vm1 escape 001: 1판 결함 6건 뒤 고치기 차례 하나가 move_object 를 20번 넘게, 반은 같은 「길이 막혀 되돌림」 거절로 부르며 45분 상한까지 갔다).
- **결정 카드와 글 답**(`src/harnesses/assistant-capability/node/wholeGameSession.mjs`): 맵 소실 확인 같은 결정 카드는 글로 답할 수 없다. 카드가 열린 채 `.txt` 가 오면
  하네스가 먼저 「그만두기」(내용을 지우지 않는 쪽)를 누르고 보낸다. 그전에는 실행이 카드 단추를 기다리며 체크포인트 적용을 30분 잡고(`piCheckpointBroker`),
  보낸 글은 그 뒤에 갇혀 다음 턴이 0블록으로 45분 멈췄다(vm1 argon escape 003→004·jrpg 003→004 — 「모델 무응답」으로 보였던 턴의 실제 원인).

## 빈 시작 맵은 첫 장소를 지으면 사라진다 — 시작 칸은 들어오는 길 위 (2026-11-11, map-vqa 깔기 24판)

깔기 24판에서 야영지·알현실·숲→동굴 요청은 장소를 깐 뒤에도 빈 시드 맵(`map_blank_start`)이 게임에 남았다. `author_forest_route({fromMapId:"map_blank_start", linkFrom:true})` 는
숲을 빈 맵에 이어 시작이 빈 풀밭에 섰고, 동굴의 바깥 문도 빈 맵으로 났다. 마을 요청은 빈 맵 위에 지어져 시작 칸이 옛 (10,8) 에서 «가장 가까운 트인 칸» (10,5) — 집 지붕 뒤 — 로 옮겨졌다.

규칙:

- **쓰기 하나가 끝날 때마다 빈 시드 맵을 본다**(`blankStart.ts` `retireSeedStart`, `tools/verbs.ts` 가 v2 동사와 게임 도구 뒤에 부른다). 빈 맵이 아직 빈 채이고 실제 장소가 따로 생겼으면
  시작을 그 장소(시작 맵이 실제 장소면 그대로, 아니면 빈 맵이 이어진 맵, 그것도 없으면 첫 장소)의 걸어 닿는 칸으로 옮기고, 빈 맵으로 가는 이동 이벤트와 빈 맵을 지운다. 결과에 `[Start map] …` 한 줄이 붙는다.
  게임 청사진의 끝맺음 단계(`retireBlankStart`)는 그대로다 — 이것은 청사진 없는 한 줄 요청에도 닿는 같은 일이다.
- **자리표시 맵은 «이 요청이 시작될 때 게임이 시작하던 빈 맵» 뿐이다**(2026-11-12). id 가 `map_blank_start` 이고 비어 있다는 것만으로 지우지 않는다 —
  `retireSeedStart(run, seedWasStart)` 는 요청 시작 때 시작 맵이 그 맵이었을 때만 돌고, `retireBlankStart(run, before)` 는 요청 전부터 있던 빈 맵을
  그때의 시작 맵일 때만 치운다(이 요청이 만든 빈 맵은 전처럼 치운다). 왜: Haiku 작은 일 셋째 묶음 세 판(password-safe · life-petals · ending-by-talks)에서
  시작 맵이 「잿불 마을」 인 프로젝트의 둘째 맵 「동쪽 들판」(id `map_blank_start`, 풀밭 한 장)을 쓰기 도구가 끝날 때마다 지웠고, 모델이 `create_map` 으로 되살리면 또 지웠다
  (ending-by-talks 84 호출). 시작이 다른 맵에 있으면 그 빈 맵은 그 프로젝트의 것이다. 탐침(모델 없음): 시작 맵에 그림이 있는 starter 판에 `add_people` 한 번 —
  전 «seed removed · [Start map] 줄», 후 «「동쪽 들판」 그대로 · 줄 없음»; 새 프로젝트 `make_place` 마을은 전후 같다(빈 맵 지움·시작 옮김). 시험 `test/aiV2SeedStart.test.ts`.
- **치워진 맵 id 로 온 뒤따른 호출은 시작 맵으로 고쳐 받는다**(`loop/argGuard.ts` — `mapId`·`fromMapId`·`toMapId`, 결과에 그렇게 알린다). 모델은 앞 결과에서 본 id 를 계속 쓴다.
- **첫 바깥 장소의 시작 칸은 그 장소로 들어오는 길 입구에서 두세 칸 안쪽이다**(`place/startSpot.ts` `roadEntranceStart` — 길 입구는 `place/roadMouths.ts`): 남·서·동·북 순서, 걸어 닿는 가장 큰 덩이 안,
  이벤트가 없고 지붕·나무 그림 밑(`underRoof.ts` `coveredCell`)이 아닌 길 칸. 가장자리에 닿는 길이 없는 맵은 빌더가 정한 칸을 그대로 쓴다.
- 시작 방향(«안쪽을 본다»)은 넣지 못했다 — `project.startPos` 는 `{x, y}` 뿐이고 방향 칸이 없다(스키마·플레이어 쪽 일).

재생(`scripts/qa/assistant-v2/layReplay.mts`, 같은 날 네 묶음을 모두 넣은 가지): 빈 맵이 남은 요청 6 → 0(camp · field-route · throne-room · village-chief-house · village-to-field · weapon-shop), 끝에 시작이 깔린 장소의 걷는 칸(그 맵 걷는 칸의 절반 넘게 닿는다)인 요청 21 → 24/24. 마을 요청의 시작 칸 (10,5)(지붕 뒤) → (21,39)(남쪽 길). 시험 `test/aiV2SeedStart.test.ts`.

## 이벤트 자리·시작 칸 (2026-10-29 야외 자동 플레이)

- **큰 몸 아래 칸 금지**(`people.ts eventBodyCells`·`resolveWhere`): 청사진 조사 칸은 1×1 보다 큰 이벤트(키운 보스 3×2 등)의 몸이 덮은 칸에 놓지 않는다. vm1 deepseek 「동굴 입구의 봉인」(10,7)·vm2 terra 「동굴의 흔적」(25,8)이 보스 몸 밑이라 자동 플레이가 조사할 이벤트를 못 찾았다.
- **시작 칸은 가장 큰 걷는 덩이에**(`authorBeodeulTown.keepStartWalkable`, 이제 짓기 맨 끝): 지나갈 수 있어도 막힌 주머니(`largestWalkArea` 밖)면 옮긴다.

## 번호 자물쇠·빈 맵 탈출 (2026-10-29 vm3 flash escape 판정 «가짜 단서·자동 입력»·«단일 빈 맵»)

- **단서 번호 = 정답**(`blueprintPath.modelCode`, `codeClues.alignCodeClues`): 모델이 code 를 안 줘도 앞 단계·이 단계 대사(또는 그대로 둔 앞 이벤트)에 `alignCodeClues` 는 끝맺음(code-clues 단계, 한 번) 뒤에도 **모델이 멈출 때마다**(`assistantV2Runtime` afterMain 첫머리) 다시 돈다 — 그 뒤 모델이 대사·자물쇠를 고치면 어긋난 채 출하됐다(2026-10-31 meb1 terra 방탈출: 서랍 «긁힌 숫자 4816» · 탈출문 정답 5937 → 엔딩 불가). 자물쇠를 풀면 나오는 번호(그 자물쇠 정답 분기 글의 번호)는 그 자물쇠의 경쟁 번호로 세지 않는다 — 다음 자물쇠의 답이다.
- **증거 자리 말 = 지금 칸**(`mysteryCase.realignEvidencePlaces`): 바닥 증거 칸 `<사람 id>_evidence` 의 자리 말(「가운데 카운터 옆」)은 사람 귀띔·칸 대사·범인 진술·지목 증명·증거 설명에 같은 글로 들어간다. 모델이 칸을 옮기면 `alignCodeClues` 와 같이 **모델이 멈출 때마다** 칸 대사의 옛 말을 찾아 지금 칸의 말(`floorPhrase` — 곁 가구가 있으면 「방위 가구 옆」, 없으면 방위)로 그 틀(「… 바닥」「…엔 」「…에서 」「…에 떨어져」「… 근처」) 안에서만 바꾼다. 2026-10-31 mef3 terra 추리(32.3점, 엔딩 못 봄): 「게임 검사 보임」에 쫓겨 모델이 칸을 일곱 번 옮겼는데 대사는 처음 자리를 말했다. 같은 판 뒤로 `gameChecks` 의 「게임 검사 보임」(그림·물건 타일 없는 조사 칸)은 조사 페이지가 모두 `nearSparkle`(가까이 오면 반짝임)인 칸에는 내지 않는다.
  번호가 하나 적혀 있으면 그것을 정답으로 쓴다(함수가 새 번호·쪽지를 만들지 않는다). 끝맺음과 경로 짓기 끝에서 이미 지은 자물쇠도 맞춘다 —
  정답이 모델 대사에 없고 모델 «번호» 대사의 같은 자릿수 번호가 하나면 그 번호로 정답·함수 쪽지를 바꾸고, 정답이 있으면 다른 번호를 정답으로 고쳐 쓴다
  (다른 자물쇠의 정답은 건드리지 않는다). 입력창 앞의 «입력하자 열렸다» 같은 결과 대사는 정답 분기 맨 앞으로 옮긴다.
- **빈 값 결정 키로 입력창이 닫히지 않는다**(`src/player/dialogueNumberInput.ts`): 자리를 하나도 넣지 않은 Enter·누름 반복 Enter 는 무시 — 대사를 넘기던 Enter 가
  빈 칸(0)으로 확정해 «맞지 않는다»가 먼저 떴다. 빈 값 확정은 확인 단추를 직접 누를 때만.
- **청사진 영문 id 대사**(`codeClues.shownToken`·`humanizeBlueprintTokens`): gives/needs 가 `clue_number` 같은 영문 id 면 대사에는 뜻 낱말(단서·열쇠…)로.
- **청사진 장소가 빈 맵**(`blankStart.renameBareBlueprintPlaces`·`moveBareEvents`, `finishAutoBuild`·`verbs.buildPlaces`): 장소가 잔디 한 장뿐인 맵(「빈 맵」)이면
  정해진 이름 「방」(겹치면 「방 2」…)으로 바꿔 장소 자동 짓기가 실제 방을 짓고(2026-11-30: 요청·제목의 장소 낱말 정규식 `PLACE_NOUN` 으로 이름을 고르던 것은 지웠다 — 이름은 모델이 청사진에 적는다), 빈 맵의 이벤트를 그 방으로 옮긴 뒤 시작을 옮기고 빈 맵을 지운다.
  옮긴 이벤트는 시작을 옮긴 뒤 `repairEventReach` 로 이름이 가리키는 물건(책상…)·문 그림 칸에 앉힌다. 오프닝·타이틀이 빈 맵 화면(`map-view:<id>`)을 쓰면
  지우기 전에 첫 장소 화면으로 바꾼다(무결성 검사가 지우기를 막았다).

## 조사 자리·조사 표식 (2026-10-29 vm3 terra escape «책상 정면에서는 반응 없음·하이라이트가 흐림»)

- **이름의 그림으로 조사 칸 옮기기**(`examineSpot.moveToNamedArt`, `settleFurnitureSpots` 의 가구 몸 넓히기 앞): 조사 이름이 가리키는 그림(창문 → 벽 「창」, 시계 → 벽시계, 보관함 → 상자·궤, 책장)이 네 걸음 안 다른 자리에 있고 지금 칸은 다른 물건이면, 그 그림 바로 아래 앞 칸으로 옮긴다. 그림 앞 바닥이 가구(협탁)로 막혀 있으면 그 가구 칸에 두고 몸을 그림까지 늘린다(1×2) — 가구 아래 칸에서 위를 보고 누르면 그림을 조사한다. 쪽지·일기처럼 탁자에 놓는 물건은 빼고, 이벤트가 닿지 못하게 되면 되돌린다. 2026-10-29 vm3 argon 추리 판정 「창문까지 가는 길이 가구·상자에 막힘」: 창은 북벽 (2,1)~(2,2)인데 「열린 창문」 조사 칸은 세 칸 아래 상자 (3,6)였다 → 협탁 (2,3) 몸 1×2, (2,4)에서 위를 보고 누르면 「창문이 열려 있군…」.
- **가구 전체에서 조사**(`examineSpot.settleFurnitureSpots`, 끝맺음): 가구 칸 위의 투명 조사 이벤트는 그 가구(윗층·겹층 이름표가 같은
  이어진 직사각형, 4×4 까지 — 벽 걸이가 윗층을 차지한 칸도 겹층 이름으로 잇는다)를 몸 사각 `page.footprint` 로 삼는다. 런타임 조사 히트는 몸
  사각이라 2칸 책상의 어느 칸 앞에서 눌러도 반응한다. 사각 안에 다른 이벤트가 있으면 두지 않는다. 이동 명령이 든 이벤트(같은 맵 통로 — 퍼즐로 여는
  덩굴 문·덤불 틈 포함)는 문이라 넓히지 않는다(2026-10-29 standin monster: 덩굴 문이 「회전문」 3×1 몸이 되어 옆 칸을 막았다).
- **맨바닥 투명 조사 칸**: 높이(below 포함)와 상관없이 옆 가구로 붙이고, 그래도 맨바닥이면 칩셋의 맞는 소품을 세운다. 붙일 가구 판정은
  윗층 이름표만 본다 — 바닥층 「나무 바닥」 이름표 때문에 실내 가구가 모두 «가구 아님»이 되던 것(`attachToNeighbor`).
- **조사 표식**(`src/player/playSceneFieldStaging.ts` `syncExamineMarkers`): 가까이 반짝임(page.nearSparkle) 대상이 반경 안일 때와 지금 목표 대상 위에
  진한 테두리 꺾쇠(▼)를 보통 섞기로 띄운다(몸 사각 맨 윗줄 안쪽, 가볍게 흔들림). 더하기 섞기 빛무리·반짝임은 밝은 바닥에서 흰 번짐으로 사라졌다.
  주인공이 바로 위 칸에 서면 숨긴다(발을 덮음). 확인: `EXAMINE_AT='{"mapId":…,"x":…,"y":…,"face":"up"}' node scripts/runtime-qa.mjs --scenario examine-marker --netns --browser firefox --project <project.json>`.
- **누구에게 띄우나**(`src/player/examineTargets.ts`, vm3 flash 추리 «누가 조사 대상인지 표시 없음»): 다 본 페이지(조건 붙은 뒤쪽 페이지가 말만 하고
  앞 페이지가 상태를 바꿨다 — 「더는 볼 것이 없다」)면 목표가 가리켜도 숨긴다. 런타임 뷰 페이지는 사본이라 id·명령 배열로 원본을 찾는다.
  그림 있는 대화 이벤트 중 어느 페이지든 상태를 바꾸는(스위치·아이템·선택지·m2…) 사람은 반짝임이 없어도 반경 2 안이면 머리 위에 띄운다. 대사만 있는 행인은 안 띄운다.
  걷는 NPC 표식은 걸음 보간을 따라간다.
- **붙어 선 사람 떼기**(`eventReach.spreadCrowdedPeople`, 끝맺음 `clearLanes`): 사람(그림 있는 대화 이벤트)이 다른 막는 이벤트와 붙어 걸어 닿는 옆 칸이
  둘 미만이면 6칸 안의 옆 칸 둘 이상 열린, 다른 사람과 4방향으로 붙지 않는 빈 바닥으로 옮긴다(못 닿는 이벤트가 늘거나 남의 열린 면이 둘 밑으로 줄면 그 칸 제외).
  사람과 붙지 않고 한 면만 열린 자리(카운터 뒤 주인)는 그대로 둔다. 확인 시나리오 `npc-talk`(`NPC_QA` 환경 변수).
- **하나뿐인 목 비우기**(`eventReach.clearTransferLanes` 의 `chokes`, `anchorSplitter`; 2026-10-29 vm6): 이동 칸 둘레만 보던 길목 비우기가 비켜 세울 칸은 **걸음 수**(`walkSteps`)로 가장 가까운 칸이다 — 칸 거리로 고르면 벽 너머 옆방 칸이 같은 방 칸보다 가까워 단서가 다른 방으로 넘어갔다(2026-10-31 meb1 opus 추리: 「객실 발자국」이 로엘의 객실에서 부엌으로 옮겨져, 목표 글 「북동쪽 로엘의 객실」을 따라간 판정자가 못 찾았다).
  가구로 빽빽한 식당의 한 칸 통로에 선 사람을 못 봤다 — vm6 flash 추리 마부 한스(7,7)가 창고 출입구(8,3)로 가는 목을, argon 추리 상인 도윤(8,7)이
  뒷마당 출입구(4,3)로 오르는 목을 막아 자동 플레이·판정자 모두 막혔다. 모든 페이지가 막는 이벤트가 서 있어서 «어느 착지점에서» 닿던 다른 이벤트를
  잃으면 옮긴다(어느 페이지에서든 비켜나는 이벤트는 이야기로 길을 여는 문지기일 수 있어 둔다). 닿기는 **착지점마다 따로** 본다 — 앵커를 한데 모으면
  잠긴 문 너머에서 돌아오는 착지점(창고 → 식당 (8,5))이 막힌 쪽을 «닿음»으로 채워 목이 안 보였다. 옮길 자리와 `spreadCrowdedPeople` 의 옮길 자리도
  같은 검사로 목을 다시 막지 않게 한다(첫 수리 뒤 사람 떼기가 여행자 미라를 비운 목 (7,7)에, 요리사 베티를 (8,4)에 세웠다).
- **늦은 장소 다시 짓기 뒤 마감 다시 돌기**(`finishAutoBuild.lanesStamp`, `V2Session.lanesStamp`·`lanesReruns`): 출구·이동 칸 마감(`clearLanes`)은
  한 실행에 한 번인데, 그 뒤 화면 검수 고치기 차례에서 모델이 `make_place`·`edit_place` 로 장소를 다시 지으면 새 방은 마감을 못 받는다
  (vm6 argon 탈출: 밀실을 7×8 로 다시 지어 자물쇠 상자 (3,6)이 육중한 철문 (3,7) 앞을 막은 채 출하, 판정자 «열쇠를 얻었는데 문이 계속 막힘»).
  마감 뒤 맵 지문(맵 크기·`*Tiles` 층·이벤트 자리)을 기록하고, 다음 차례 `finishBuildPending` 이 지문이 달라졌으면 참을 돌려 마감을 다시 돈다(최대 2번).
  재생(`finishReplay`)은 세션이 새라 마감을 늘 돈다 — 이 차이를 재현하려면 `--snapshot <session/snapshots/*-before.json>` 으로 그 차례 직전 상태에서 돌린다.
- **사람이 길을 찾나 — 자동 플레이 성공은 근거가 아니다(2026-10-29 vm6 argon·flash·terra jrpg, 자동 플레이는 셋 다 성공했는데 판정자는 셋 다 길을 잃었다)**:
  - 무리와 이야기하는 단계(「마을 사람들과 대화하며 동굴 위치를 알아낸다」)의 투명 칸은 대표 한 사람으로 세운다(`stepSubjects.groupPerson` — 결과·행동의 직함, 없으면 「마을 주민」; 앞 글자가 붙은 「마왕」의 「왕」은 직함이 아니다). 그 칸이 집 벽 위면 3걸음 안 걸어 닿는 바닥으로 내린다(`standOffWall`). vm6 argon 「동굴 가는 길 열기」(6,7)는 집 벽 위 투명 칸, flash 「마을 광장」(5,6)은 맨바닥 투명 칸이었다.
  - 걸어 가 닿는 건물 입구(`place/entrances.ts` — 칩셋 건물 키트의 입구 부품 칸)에 이벤트가 없고 문 앞·곁에 출입 이벤트가 없으면 문마다 투명 조사 이벤트 「들어갈 수 없는 입구」(`lockedDoors.lockBareHouseDoors`, id `ev_locked_door_x_y` — 청사진 단계 이름 「잠긴 문」과 겹치면 단계 찾기가 이 칸을 잡는다)를 세워 조사 키에 「여기로는 들어갈 수 없다.」 한 줄을 보인다(바깥 맵만 — 「끝맺음 단계 × 칩셋 표」 2차·3차).
  - 이름이 봉인·제단·결계인 청사진 단계가 모든 페이지 투명이고 그 칸에 그림이 없으면 3걸음 안에 번들 「돌 제단」 2×2(`bd-pick-castle-catacombs-altar-stone`)를 세우고 이벤트를 제단 아랫줄로(`stepArt.dressBareSealSteps`).
  - 레버처럼 장애물을 치우는 이벤트의 다음 목표가 그 장애물(「「막힌 바위」를 찾아가자」 — 바위는 레버로 사라진다)이면 떼고(`shipDefaults.dropVanishedTargetObjectives`), 사라지는 대상은 찾아갈 대상에서 빼며, 청사진 밖 장치면 같은 맵의 청사진 단계 대상(「동굴의 봉인」)으로 건다. `fillStaleObjectives` 는 이제 출하 기본값에서 늘 돈다.
  - 시작 맵 상점이 있는데 시작 돈이 0 이면 가장 싼 약 둘 값(100~300G)을 시작 돈으로(`healingAccess.ensureStartingGold`).
  - 새 이벤트를 프로젝트에 직접 넣을 때는 이벤트 단의 `trigger`·`commands` 도 채운다 — 빠지면 플레이어가 「events[9].trigger가 객체가 아닙니다」로 열리지 않는데 출하 검사·자동 플레이는 통과한다. 재생 결과는 `deserialize` 로 한 번 읽어 본다.
  - **저장 → 다시 읽기 관문**(`reloadCheck.ts`): 끝맺음 마지막(`runFinishAutoBuild`, 청사진·온 게임 요청)이 프로젝트를 저장본 형식으로 내보내 `deserialize` 로 다시 읽는다. 이벤트 모양 구멍(이벤트 단 `trigger`·`commands`, 페이지 `id`·`name`·`conditions`·`graphic`·`trigger`·`priority`·`movement`·`commands`)은 뜻을 바꾸지 않는 기본값으로 메우고(`ensureReloadable`, 실행 상태 `v2.reload` 에 메운 필드 경로), 그래도 안 열리면(타일셋 `passability 길이 불일치` 등) 그 글을 조수 보고에 남긴다. 출하 검사 `shipBlockers` 는 온 게임 요청에서 같은 검사를 `project-reload-failed` 로 센다(같은 프로젝트 객체는 한 번만 잰다 — 7.9MB 판에서 2초 안팎). `finishReplay` 는 쓴 `*.project.json` 을 파일에서 다시 읽어 「다시 읽기 성공/실패 <필드>」 줄을 남긴다.
  - 출구 없이 맵 가장자리에서 끊긴 길(칩셋 표면 선언의 길 — 2026-11-11 「바깥 맵 사이 출구는 길 끝에 선다」, 4칸 이하 묶음, 2칸 안에 다른 맵 이동 없음)은 끝 칸에 투명 접촉 「막힌 길」(「길이 여기서 끊겼다…」)과 길 옆 3칸 안 풀밭에 번들 「외곽 이정표」(`bd-out-signpost`)를 세운다(`deadEndRoads.markDeadEndRoads`; vm6 flash jrpg 동쪽 (41,19) — 판정자는 그 길 끝에서 출구를 찾았다).
  - 확인은 실제 런타임 걸음으로: `WALKPATH='{…,"face":"up","action":true,"closeDialogue":true,"afterLegs":[["up",7]]}' node scripts/runtime-qa.mjs --scenario walkpath …` — `closeDialogue` 는 대화를 넘긴 뒤 바뀐 목표 줄·화살표 화면을 한 장 더, `afterLegs` 는 그 뒤 걸음(다음 맵 출구까지 따라가 보기). 전/후 그림: `suite/ledger/evidence/vm6-wayfind/`.
- **출입 칸 목적지 이름은 삭제됨**(2026-11-01 사용자 요청): 예전 `syncExitLabels` 가 출구 3칸 안에서 띄우던 「→ 목적지」 글자는 없다 — 출입구는 문·계단·틈 그림(아래 `exitDress`)과 길로 보여야 한다.
  반짝이는 장식 타일(모닥불 등)과 조사 대상의 구분은 ▼ 표식으로 한다 — 장식 타일에는 ▼ 가 없다(terra jrpg 모닥불 (25,30) 확인).
- **바닥 한가운데 이동 칸 → 벽에 난 문**(`exitDress.doorFloorTransfers`, 끝맺음 `clearLanes` 에서 `dressInteriorExits` 다음, vm3 deepseek 탈출 «희미한 빛 위를 걷는 방 이동»):
  실내 방 짓기 칩셋 맵에서 다른 맵으로 가는 투명 접촉 이동 칸이 문 그림·남쪽 틈 위가 아니면 — ① 층 이동(이름에 지하·층·다락…)이고 쓰이지 않은 계단 그림이 8칸 안에 있으면
  계단 칸, ② 4칸 안 북벽 발치면 칩셋 문 그림(+아치 문틀)을 세우고 문 앞 칸으로, ③ 4칸 안 남쪽 띠면 한 칸 틈을 트고(발깔개) 틈 칸으로 옮긴다. 같은 벽 문·틈은 한 칸 띄운다.
  도착 맵에서 돌아오는 이동(옛 칸 둘레 2칸 안에 내리던 것)은 새 문 앞 칸으로 맞춘다. 못 닿는 이벤트가 늘거나 새 칸·착지 칸에 못 닿으면 그 자리는 쓰지 않는다. 멀면 그대로 둔다(예전엔 목적지 글자에 맡겼으나 그 글자는 삭제됐다).
- **단계 순서 문 잠금 · 지름길 검사**(`blueprintPath.lockStepOrderDoorsIn`, 끝맺음 조립 단계; `stepSkip.stepSkipShortcuts`): 단계 k(맵 A) 다음 단계 k+1 이 다른 맵 B 면 B 로 옮기는 문을 단계 k 가 켜는·주는 조건 뒤에만 열리게(앞에 「닫힘」 대사 페이지). A 의 문뿐 아니라 **B 로 가는 모든 맵의 문**을 잠근다(2026-10-29 vm3 argon jrpg: 마을 서쪽 가장자리 (0,20)이 조건 없이 마왕의 옥좌로 옮겨 동굴·결계를 건너뛰었다). 단 B 가 시작 맵이거나 앞 단계 맵 가운데 B 를 거쳐야만 닿는 것이 있으면(허브 홀) A 의 문만 잠근다(vm3 deepseek 방탈출 현관 홀). 자동 플레이의 길 막힘 레버(`pathOpenerGoals`)는 지금 맵 진입 요구를 채워진 것으로 본다 — 동굴 문이 단계 뒤에만 열리자 레버를 «처음엔 못 함»으로 버려 vm4 terra jrpg 가 마왕에 못 갔다. 검사: 처음 상태(스위치·아이템 꺼짐)에서 도는 페이지만 따라 바로 앞 단계 맵을 거치지 않고 뒤 단계 맵에 닿는 출구 수 — `bun scripts/qa/assistant-v2/stepSkipCheck.mts <project.json…>`, `finishReplay` 의 「지름길 N」 줄. 2026-10-29 실측: 출하본 40판 중 5판(vm1 argon·vm2 flash·vm3 argon jrpg, vm3 deepseek 방탈출, vm3 flash 추리) → 다시 짓기 후 0.
- **같은 맵 단계 건너뛰기 검사 · 단계 잠금**(`stepSkip.stepSkipSetters`, `autoPlay.visitsRunnableWithout`; `blueprint.gateOpenSteps`): 맵 출구만 보면 같은 맵 안 건너뛰기를 못 본다. 단계 j 이벤트를 아예 건드리지 않고 처음 상태에서 실행할 수 있는 명령을 고정점으로 모은다(자동 플레이 `requirementsOf`·`setterMatches` 와 같은 선행 규칙 — 스위치·아이템·변수·자기 스위치·맵 진입·분기 조건; 페이지 덮어쓰기·변수 문턱 횟수는 넉넉히 근사). 그 안에 뒤 단계 k 이벤트의 «하는» 명령(켜기·주기·변수·엔딩·전투·이동, 처음 상태로는 못 하는 것만)이 있으면 지름길이다. 단계 j 의 «하는» 페이지와 같은 선행 조건에 묶인 쌍둥이(같은 열쇠로 열리는 두 번째 입구)는 단계 j 를 한 것으로 보고 뺀다(vm4 argon jrpg 마을 가장자리 동굴 입구). 같은 `stepSkipCheck.mts`·`finishReplay` 「지름길」 줄에 「단계j없이 단계k」로 나온다. 수리 `gateOpenSteps`(출하 기본값 앞): 경로 빌더가 그대로 둔 대화 단계가 자기 스위치만 켜고 청사진 gives 를 아무것도 안 켜면 그 단계 「마침」 스위치(`sw_bp_<단계>_done`)를 그 대화 페이지들이 켜게 하고, 앞 단계 결과 없이 도는 뒤 단계 이벤트(조건 없는 페이지가 무언가를 하거나, 켜는 것 없는 대화)는 앞 단계 결과를 조건으로 붙이고 맨 앞에 「아직」 페이지(「말순은 아직 할 이야기가 없는 듯하다」 — 먼저 할 일은 `pointLockedPagesIn`)를 둔다. 전투·이동·상점·선택지·번호·자동 실행 이벤트는 건드리지 않는다. 2026-10-29 vm3 deepseek 추리 다시 짓기: 덕수·말순이 아무것도 안 켜 짚 부스러기·곳간 짚더미가 조건 없이 지어져 덕수·수프 그릇·말순을 건너뛰고 지목까지 갔다. 실측: 출하본 64판(40판+mt3 등) 같은 맵 지름길 0, 다시 짓기 38판에서 1판(vm3 deepseek 추리, 2곳) → 수리 후 38판 모두 0, 자동 플레이는 원래 실패하던 vm4 argon 추리(청사진 단계 「남은 단서 3」)와 vm3 argon 추리(여관 2층 못 닿음, 이번 수리와 무관) 말고 성공.
- **맨땅 동굴 출입구에 갱구**(`caveGates.dressBareCaveGates`, 끝맺음 `clearLanes` 에서 길 잇기 앞, 2026-10-29 vm3 argon jrpg «마을 밖 동굴 길이 안 보임»): 버들항 바깥 맵의 던전행 출입구가 door-bare(문·계단·굴 그림 없음)이고 가장자리가 아니면 ① 그 칸 위에 갱구(`kit:beodeul_city/bd-pick-mining-valley-adit`)가 맞으면 찍고 ② 아니면 8걸음 안 갱구가 맞는 칸으로 옮겨 찍고 던전에서 돌아오는 이동을 새 출입구 아래 칸으로 맞추고 ③ 그래도 없으면 같은 던전으로 가는 다른 출입구(그림 있음·길 닿은 가장자리)가 있을 때 맨땅 출입구를 지우고 돌아오는 이동을 그 입구 앞으로. 못 닿는 이벤트가 늘면 되돌린다. `caveMouthSpotClear` 는 이제 출입구 칸과 갱구 3×4 가 같은 높이 단일 때만 참이다(stamp_object 가 두 단에 걸친 키트를 거절한다) — 모델이 출입구를 먼저 놓은 판은 출입구 이벤트를 뺀 맵으로 잰다.
- **목표 곁 절벽에 경사로**(`reliefShortcut.rampNearGoals`, 끝맺음 `clearLanes`, 2026-10-29 vm4 deepseek jrpg blocker «동굴 입구가 보이는데 못 닿음»): 높이 지형 맵에서 진행·이동 이벤트 앞 칸 2칸 안에 단이 하나 다른 이웃 칸(낮은 l·높은 h)이 둘 다 걸어 닿는데 l↔h 걸음이 12 를 넘으면, l(바깥 한 칸이 같은 단이면 두 칸)에 h 쪽 오르막 경사로를 놓는다(맵의 기존 경사로가 매끈하면 매끈하게, 없거나 계단이면 계단). 못 닿는 이벤트가 늘거나 닿는 칸이 줄면 되돌린다. 데이터 도달성(자동 플레이)은 17걸음 우회도 «닿음»이라 이 함정을 못 본다 — 언덕 끝에서 한 칸 아래 입구를 보고 내려갈 수 없던 판정자 막힘.
- **가장자리 출구까지 길 잇기**(`edgeExitRoads.roadToEdgeExits`, 끝맺음 `clearLanes`, vm3 argon jrpg blocker «마을 밖으로 나가는 길이 안 보임»): 길이
  6칸 넘게 깔리고 칩셋이 새 길 재료를 선언한 맵에서(`place/surface.ts roadMaterial` — 2026-11-11 전에는 이름표에 «오토타일» 이 든 버들항 길만 보았다) 다른 맵으로 가는 이동 이벤트가 가장자리 칸에 있고 길이 아니면, 걸을 수 있는 칸으로 가장 가까운 길 칸까지(꺾임 덤 0.5) 24칸 안이면
  그 맵에서 가장 많이 쓴 길 재료로 폭 1 을 칠한다(`fill_region` path, `_exactCells`).
- **영문 id 맵 이름 → 뜻 낱말**(`mapNames.humanizeMapNames`, 끝맺음 조립 단계에서 `refreshObjectiveRoutes` 직전, vm4 flash jrpg «길 안내 없음·내부 식별자 노출»):
  맵 이름이 `beodeul_city`·`dungeon_cave` 같은 소문자 영문 id 꼴이면 낱말 사전으로(뒤 낱말 우선: cave→동굴, city/town/village/beodeul→마을, castle→성 …) 바꾸고,
  겹치면 「동굴 2」. 청사진 `steps[].place` 와 이벤트 명령 글(키가 `…id` 인 칸 제외)의 같은 낱말도 함께 바꾼다 — 목표 꼬리 「(동굴 입구: 북쪽 → …)」·메뉴 위치·출구 글자가 그 이름을 쓴다.
- **목표 화살표는 걸어갈 길을 따라**(`src/player/objectiveRoute.ts`, `syncObjectiveArrow`, vm4 terra jrpg «동굴 안 (11,10) 위·오른쪽이 막혀 마왕 못 만남»):
  목표 대상 칸에서 거꾸로 잰 걸음 수 지도(타일 통행 `canMove`, 대상 칸은 옆에 서면 닿음)를 대상이 바뀔 때 한 번 만든다. 가리키는 칸과 숨기는 규칙은
  2026-11-11 에 바뀌었다(세 걸음 앞 칸 → 곧게 걸어 닿는 가장 먼 길목, 위 「목표 화살표는 길목을 가리킨다」). 지도에 없으면 예전처럼 직선. 확인 시나리오 `wayfind`(`WAYFIND` 환경 변수).
- **vm4 막힘 셋·길 안내(2026-10-29)**:
  - 엔딩이 정의만 있고 아무도 부르지 않으면(`no-ending-trigger`) 청사진 마지막 단계 이벤트의 승리 갈래 끝(전투가 없으면 첫 페이지 끝)에 조건 없는 엔딩을 붙인다(`shipDefaults.attachEndingToLastStep`, argon jrpg).
  - 목표 글이 있는데 필드 HUD 가 목표 줄을 숨기면 켠다(shipDefaults, argon 탈출 `objective-missing`).
  - 끝맺음 `clearLanes`: 걸어 닿지 못하는 진행 이벤트(전투·스위치·아이템·엔딩, 이동 아님)는 `repairEventReach` 로 닿는 바닥으로(argon jrpg 동굴 잡몹이 바위 속). 가구·벽 밑에 묻혀 들어설 수 없는 이동 칸은 같은 목적지로 가는 들어설 수 있는 이동 칸이 따로 있으면 지운다(`exitDress.dropBuriedTransfers`, argon 추리 객실 서랍장 밑 출구).
  - 막는 이벤트 칸은 앵커뿐 아니라 통행 줄 전부(`eventPassageRect`)로 센다 — `eventReach.blockersOf`·`unreachableEvents`(몸 사각 곁)·`puzzleChecks.unreachableCriticalEvents`(deepseek 탈출: 1×2 선반 윗칸이 유일한 목을 막았고 사람 떼기가 남은 목에 하녀를 세웠다).
  - 목표 꼬리가 「(북서쪽)」 처럼 방위 한 낱말뿐이면 꼬리가 없는 것으로 보고, 글에서 어디를 못 찾으면 다음 청사진 단계가 있는 맵 입구 꼬리로 다시 쓴다(`refreshObjectiveRoutes`, deepseek jrpg: 돌문은 동굴 맵 안, 판정자는 입구 옆 높은 언덕에서 막혔다 — 이제 ▼ 와 길 따라 화살표가 언덕 아래로).
  - 자동 플레이(검사기)도 런타임과 맞췄다: 켜진 페이지의 몸·통행 사각으로 길을 짜고 몸 사각 곁에서 조사(`autoPlay.pathMoves`), 배우 파티도 HP 60% 밑이면 이벤트 전투 전 닿는 회복에 들른다(몬스터 게임과 같은 규칙), 장면 실행기가 `openSaveMenu` 를 닫고 이어 간다(쉼터 회복이 무한루프 가드로 버려지던 것).
  - 목표 화살표·▼ 표식은 금빛을 텍스처에 직접 칠한다(캔버스 렌더러는 setTint 를 무시해 흰색이었다). 화살표는 ▼ 와 같은 굵은 진한 테두리, 칸의 0.95 크기.
- **단서 물건·번호 자리수(2026-10-29 vm4/vm5 방탈출)**:
  - 끝맺음 `clueObjects.alignClueObjects`(가구 앉히기 전, 길목 비우기 뒤 한 번 더): ① 진행 쪽 대사 한 문장이 «단서·번호…가 <물건> 속/위/뒤에 있다·숨겨져 있다·찾아보자»면 그 이벤트가 주는 것을 받는 다음 이벤트를 그 물건 칸으로(`repairEventReach` 의 물건 자리 고르기, `hostsFor` 덮어쓰기), 못 옮기면 대사의 물건 낱말을 다음 이벤트가 실제로 놓인 물건 이름으로 바꾼다. ② «<물건> 위에 놓인 일지를 발견했다» 같은 제자리 문장은 그 이벤트를 그 물건 위로(이름에 물건 낱말이 있으면 이름이 이긴다). ③ 문 이름 조사 칸은 문 그림 칸으로, 이름이 말하는 물건(「먼지 쌓인 책장」)이 맵에 있으면 그 위로 — 앞을 막는 이름 없는 투명 조사 칸은 잠시 빼고 다시 닿는 바닥으로 보낸다.
  - `clueObjects.dropStaleChainClues`: 경로 빌더 고리(`ev_chain_*`) 중 지금 청사진 단계가 아니고, 켜는 스위치·주는 아이템을 아무도 받지 않고, 엔딩·이동·전투가 없는 것은 걷는다(앞 판 청사진의 「번호 쪽지 38」이 틀린 번호를 주던 것).
  - `codeClues.fixDigitClaims`: 「네 자리 숫자 「38」」처럼 자릿수 말과 번호 길이가 다르면 자릿수 말을 고친다. 빌더 쪽지 문구도 `digitWord(code.length)`.
  - `blueprint.isCodeStep`: needs 가 단서·힌트·숫자이고 행동이 «조합해·맞춰 … 열/풀»이면 번호 단계(금고가 입력 없이 열리던 것). needs 가 단서 여럿(「일기장 단서, 그림 뒤 단서」)이고 모두 그대로 둔 앞 단계면 번호를 그 순서로 나눠 적는다(「번호의 첫 번째 조각 「65」」).
  - `examineSpot.staleBody`: 넓힌 몸 사각이 지금 자리 가구와 다르면 지우고 새 가구로 다시 넓힌다(길목 비우기가 옮긴 뒤 옛 2×3 이 창살 문 고패를 덮던 것). `settleFurnitureSpots` 는 길목 비우기 뒤 한 번 더 돈다.
  - 시작 목표 닿기 검사(`startObjectiveReachGap`)는 몸 사각 곁이면 닿은 것으로 본다(3×1 책상 가운데 앵커 앞이 의자).
- **걷는 NPC 말 걸기**(`playSceneMovement.findWalkerLeaving`): 걸음을 떼면 논리 칸이 도착 칸으로 먼저 넘어가므로, 정면 칸이 걸어 나가는 중인 출발 칸이거나
  `VACATED_GRACE_MS`(300ms) 안에 떠난 칸이어도 그 NPC 에게 말을 건다.

## 길 찾기 2차 (2026-10-29 vm7 판정 «동굴 가는 길·나무 구멍·용사의 검·안락의자 단서»)

- **목표 꼬리의 출구 자리는 맵 가장자리 낱말로**(`discoverability.placeWord`·`exitWord`): 꼬리 「(X 입구: 방위 → 대상)」의 방위가 주는 사람에게서 잰 방위라, 서쪽 가장자리 가운데 (0,21) 출구를 마을 동쪽 촌장 기준 「남서쪽」이라 적어 판정자가 남서 숲을 헤맸다(vm7 argon jrpg). 이제 출구 칸 자체의 자리로 쓴다 — 모서리 2칸 안이면 「남서쪽 구석」, 서·동 가장자리면 「서쪽 끝 가운데/북쪽 편/남쪽 편」, 남·북이면 「북쪽 끝 서쪽 편」, 안쪽이면 3×3 구역. 다음 맵 갈아타기(`nextLeg`)도 같은 낱말, 2칸 안이면 「바로 옆」.
- **맵 가장자리 길 끝 출구는 길 폭만큼**(`edgeExitRoads.widenRoadExits`, 끝맺음 조립 단계 `finish/stages/widen-road-exits.ts` + 2026-10-30부터 마감 `lanes/stages/widen-road-exits.ts` — 아래 「씬 벤치 1회차 수리」): 두 줄 길 끝 한 칸만 출구면 옆 줄로 걸어 출구를 지나친다. 사본(`<id>__road<dx>_<dy>`, 같은 페이지)은 ① 맵 가장자리 칸(맵 밖으로 나가는 칸, 모서리 제외)의 투명 접촉 이동 칸 옆에만, ② 그 가장자리 줄을 따라(길 폭 방향) 이어진 길 칸에만(출구 포함 12칸까지 — 2026-11-11 에 3 → 12, 한 칸이 막히면 거기까지만 넓힌다), ③ 각 칸과 안쪽 칸이 모두 길(길이 가장자리로 나가는 끝)이고 이벤트·착지 칸·못 들어서는 칸이 아닐 때, ④ 둔 뒤 이 맵의 착지점·시작점에서 이동 칸을 밟지 않고 닿던 칸이 하나도 줄지 않을 때만 둔다. 돌 때마다 옛 사본을 걷고 다시 잰다. **회귀(2026-10-29)**: 첫 판은 길 한가운데 이동 칸에도 «길을 가로지르는» 사본을 두어, 몬스터 게임 새순 마을의 정원·1번길 이동 칸 (12,4)·(12,2) 옆 (11,4)·(11,2)가 남북 통로를 막아 리그 출구 (12,0)에 못 갔다(자동 플레이 실패). 좁힌 뒤 리그 출구 (12,0) 옆 (11,0)에만 선다. vm7 flash jrpg 의 출구 (27,5)는 가장자리가 아니라 이제 사본이 없다 — 오른쪽 줄 끝 (29,0)은 「막힌 길」 표지(`deadEndRoads`)가 맡는다.
- **열린 문은 지나갈 수 있게**(`stepArt.openDoorSteps`, 조립 끝): 청사진 문 단계(이름 문·문짝·창살…, 이동 없음)에서 조건 붙은 첫 «여는» 페이지가 켠 스위치를 조건으로 하는 뒤 페이지가 그림을 가진 채 막고 있으면 투명·아래·통과로 바꾸고 「더는 볼 것이 없다」를 뺀다. vm7 argon jrpg 동굴 「잠긴 문」(21,27)은 열고 나서도 창살 그림이 길을 막았다.
- **입구 단계는 입구 그림에**(`stepArt.seatEntranceSteps`, 끝맺음 `clearLanes`): 이름이 입구·동굴·굴·구멍인 투명 단계 칸(이동 없음)을 14걸음 안 «굴 문·나무 구멍·갱구·동굴 입구» 이름표 그림의 들어설 수 있는 칸(양옆이 그림으로 막힌 틈 우선)으로 옮긴다. vm7 flash jrpg 「동굴 입구」는 풀밭 (6,8) 투명 칸이었고 판정자가 누른 큰 나무 구멍 (10,12)은 아무 반응이 없었다. 못 닿는 이벤트가 늘면 되돌린다.
- **얻는 단계는 상자로**(`stepArt.dressPickupSteps`, 끝맺음 `clearLanes`, 추리 청사진 제외): 행동이 «얻·손에 넣·줍·챙기·획득·찾아»이고 주는 것이 진행 낱말·엔딩이 아닌 투명 단계 칸(이동·전투·선택지·상점·화자 없음)을 보물상자로 세운다(`resolveGraphic("보물상자")`, 여는 페이지 앞에 `chestOpenCommands`, 뒤 페이지는 열린 상자). 제자리 또는 2칸 안, 닿는 칸이 2 이상 줄거나 못 닿는 이벤트가 늘면 그 자리는 버린다. vm7 terra jrpg 「용사의 검」은 촌장 옆 길 위 투명 칸이라 ▼ 만 보였다.
- **추리: 없는 증거 자리를 가리키는 대사 빼기**(`mysteryCase.dropDanglingEvidenceHints`, `stageMysteryCase` 앞뒤): `<주는 이 id>_evidence` 가 보이는 사람(용의자)이면 그 id 를 `<base>_person` 으로 바꾸고(`renameEventId` — 맵 이벤트와 청사진 `step.event` 의 정확한 따옴표 id 만), 실제 증거 자리가 없는 사람의 「소동 뒤에 … 바닥에서 뭔가 반짝이던데」·「… 바닥을 살펴보게」 줄을 갈래까지 지운다. vm7 argon 추리 「가운데 안락의자 옆 바닥」은 상인 도윤이 쥔 id 를 가리켜 눌러도 반응이 없었다.
- **추리: 용의자를 다 들어도 못 찾은 단서를 먼저**(`mysteryCase.pendingClueChain`, `gateSuspectObjectives` 의 맨 안쪽): 용의자 목표 갈래 끝이 바로 「「범인 지목」을 찾아가자」라 뒤뜰 덤불 (16,2)의 「현장 증거」를 아무도 가리키지 않았다. 이제 지목 앞에 단서 단계마다 «아직 못 찾았으면 「아직 못 찾은 단서가 있다. 「X」을 찾아보자. (여관 뒤뜰 입구: 남쪽 끝 가운데 → X)」» 갈래를 낀다(이미 감싼 페이지는 `PENDING_MARK` 로 알아보고 다시 감싼다). 마침 조건은 `clueDoneCond` — 앞 단계도 주는 아이템보다 이 단계만 주는 스위치·아이템을 먼저 고른다(현장 증거 단계가 앞 단계와 같은 아이템을 줘 갈래가 영영 안 서던 것).
- **추리: 「남은 단서」 다시 쓰기가 갈래 든 옛 페이지도 알아본다**(`explainRemainingClues` 의 `firstOld`): 글 갈래가 들어 있으면 옛 페이지로 못 알아봐 다시 쓰지 않았고, 없는 용의자(마부 한스·악사 리노)를 남은 단서로 읊었다.
- 확인: 재생 `finishReplay --snapshot <vm7 마지막 스냅숏>` 네 판 모두 자동 플레이 성공·지름길 0(terra jrpg 출하 막힘은 맵 BGM 1건, 이 변경과 무관). 런타임 걸음 `walkpath` 에 `items` 를 더했다(시작 전 가방에 넣기). 전/후 그림: `suite/ledger/evidence/vm7-wayfind/`.
- **추리 — 지목이 안 열리는 까닭을 말한다**(2026-11-12 r1-mystery, 눈가림 판정 «엔딩 못 봄»; `story/mysteryClues.ts` · `mysteryEvidencePlaces.ts` · `mysteryObjectives.ts`). 판정 글은 «「서진의 해명」 단서가 기록되지 않는다»였는데 기록은 됐다(스위치는 대화 직후 켜졌다). 없던 것은 지목 페이지가 요구하는 증거 아이템 『사건 의뢰』였고, 게임이 틀린 것을 가리켰다. 네 겹을 고쳤다.
  - **조건 전부로 말한다**(`explainRemainingClues` 의 `lackingLines`): 「남은 단서 n」 페이지는 사슬 스위치로만 나뉘어 있어, 사슬을 다 마치고 증거 아이템만 없는 상태에 맞는 페이지가 없었다 — 하나 앞 페이지 「남은 단서 1개는 「서진의 해명」」이 서른네 번 나왔다. 이제 사슬 완료 조건의 페이지 「남은 단서 · 증거」가 지목 페이지들의 조건 전부(아이템 · 스위치)에서 사슬이 보장하지 않는 것을 «없을 때만 나오는 줄»로 짚는다: 「· 증거 『X』가 아직 없다. 「서진」이 일러 준 <자리> 바닥을 살펴보자.」(주는 곳이 사람이면 그 사람). 페이지 순서는 남은 단서들 → 증거 → 지목이라 증거가 있으면 지목이 열린다.
  - **말로 건네는 증거는 바닥 칸이 아니다**(`evidenceOnThing` 의 `saidInTalk`): 청사진의 말하는 단계(kind `talk`)가 `gives` 에 적은 그대로의 이름(「사건 의뢰」「정전 증언」)이면 그 사람의 말이 증거를 건넨다. 바닥 조사 칸으로 옮기는 것은 세우기가 지어낸 물건(진행 낱말 대신 고른 「떨어진 은단추」, 괄호에서 뽑은 이름)뿐이다 — 낱말 목록이 아니라 청사진의 단계 종류와 이름 일치로 가른다. 이미 바닥 칸이 된 저장본은 되돌린다(`handBackToTalk`: 처음 귀띔 줄 자리에 증거를 다시 주고 칸 · 나머지 귀띔을 걷는다).
  - **바닥 증거는 다시 물어도 일러 준다 · 문 줄에 놓지 않는다**: 사람은 자리를 처음 한 번만 말했다. 다시 묻는 페이지(그 대화가 켠 스위치로 열리는 페이지)에 «증거가 아직 없을 때만» 자리 줄을 붙인다(`remindOnRepeat`, 이미 지어진 판도). 증거 칸 고르기(`evidenceCell`)는 조사 칸 · 문 표시가 가로로 늘어선 줄(건물 앞 「들어갈 수 없는 입구」 줄 — r1-mystery 의 (6,10))을 맨 뒤로 민다. 목표 사슬(`pendingClueChain`)도 그 사람과 말한 뒤 증거를 안 주웠으면 그 칸을 가리킨다(글은 감싼 갈래 표식 «아직 못 찾은 단서가 있다»로 시작해야 다시 감쌀 때 겹치지 않는다).
  - **단서를 다 마친 뒤의 목표는 어느 페이지에서든 지목이다**(`pendingClueChain` 의 맨 안쪽 · `gateSuspectObjectives` 의 마지막 훑기): 판정의 major «미란 의뢰가 「미란」을 찾아가자에서 끝나지 않는다»는 의뢰가 안 끝난 것이 아니었다(완료 스위치는 켜졌다). 단서를 다 모은 뒤 첫 단계 「서진」에게 다시 말을 걸자 그 페이지가 원래 걸던 «다음 단계» 목표 「「미란」을 찾아가자」가 되살아났고, 곁 퀘스트는 본편 목표 줄을 건드리지 않으므로 그대로 남았다. 맨 안쪽 목표를 지목으로 바꾸고, 지금은 용의자가 아닌 사람의 페이지에 남은 옛 갈래도 지금 사건으로 다시 감싼다.
  - 확인(모델 없음): 저장된 판을 판정자가 누른 차례로 눌러 보는 탐침(`~/z-project/assistant-fable-runs/genre-tools/mystery/judgePath.mts` — 끝맺음 재생 `finishReplay` 가 남긴 프로젝트에 `checkSupport.interact`). 전: 『사건 의뢰』 0개 · 「최후의 지목」 = «남은 단서 1개: 「서진의 해명」» · 서진에게 다시 말 건 뒤 목표 「미란」. 후: 1개 · 지목 고르기가 열림 · 목표 「최후의 지목」. **자동 플레이는 전에도 엔딩에 닿았다**(자동 플레이는 조사 칸을 다 눌러 본다) — 이 결함은 은행의 «자동 플레이 엔딩 도달» 칸에 안 보인다. 시험 `test/aiV2MysteryEvidence.test.ts`.
- **입구 앞을 덮는 큰 그림 비키기**(`stepArt.stepGuardsAside`, `seatEntranceSteps` 안 — 앉힐 때와 이미 앉은 때 모두): 입구 칸·앞 칸과 그 양옆을 다른 보이는 이벤트의 «그려지는 사각»(몸 사각을 그림 배율만큼 넓힌 어림 — 캐릭터 한 장 ≈ 가로 1.5칸·세로 2칸)이 덮으면, 덮지 않고 몸 사각이 걸을 수 있는 8걸음 안 칸으로 옮긴다(못 닿는 이벤트가 늘면 버림). vm7 flash jrpg 숲 보스 트롤(3×2, 2.5배)이 거목 구멍 바로 아래 (10,14)에 서서 구멍·▼·구멍 앞 주인공을 덮었다 → (13,14).
- **맡는 일 이름의 전투 낱말은 전투가 아니다**(`blueprint.isBattleStep` 의 `BATTLE_ERRAND`; `blueprintPath.ungateTalkStepBattlesIn`, 끝맺음 조립 `orderStepBattlesIn` 앞): 「마왕 토벌의 부탁과 동굴 열쇠를 받는다」의 「토벌」로 전투 단계가 되어 `gateBattleSteps` 가 촌장 페이지를 «용 보스와 싸워 이겨야 말함»으로 감쌌다(vm7 argon jrpg, 말 걸자마자 용 전투). 「(결전·전투·처치·토벌·대결·보스전·격파)(의|을|를)? (부탁·의뢰·요청·명령·임무·준비·약속·소식)」 구를 빼고 본다. 이미 감싼 저장본은 싸우는 단계가 아닌 단계 이벤트에서 `[troop_path_* 전투(도망·패배 불가), 승리 갈래 {…}]` 꼴을 원래 명령으로 푼다.
- **「_unbeaten_unbeaten」 글**: 플레이어 화면 글이 아니다. QA 계측 판에만 있는 이벤트 이름표(`runtimeDom` `.runtime-debug-marker`, 투명 1px 글 — 지금 페이지 id 「pages[1]_unbeaten」)를 판정자 도구(`assistant-whole-game/tools/hplay.mjs`)가 body 글로 읽고 `pages[n]` 만 지워 꼬리가 남았다. 도구가 이름표 글 줄을 통째로 빼게 고쳤다(저장소 밖). 확인: walkpath `dump`(끝 화면 DOM 글을 파일로).

- **가장자리 아닌 출구를 지나쳐 가는 길은 출구에서 끝낸다**(`edgeExitRoads.trimRoadStubs`, 끝맺음 조립 `finish/stages/trim-road-stubs.ts`, order 265 — `widen-road-exits` 앞): 맵 가장자리가 아닌 투명 접촉 이동 칸(굴·동굴 입구) 옆을 길이 지나가면, 출구 맞은편 길 줄(1~3칸)을 찾아 한쪽으로 이어지는 «남는 꼬리»(60칸 이하, 다른 쪽보다 작음, 착지 칸·이벤트 없음 — `ev_dead_end_*` 만 허용)와 출구에서 먼 줄을 둘레 바닥 타일(가장 흔한 오토타일 아닌 바닥 id)로 칠해 길이 출구 앞 한 칸으로 모여 끝나게 하고, 3칸 안 막힌 길 표지는 지운다. 길 판정은 바닥·덧바닥 이름표(`길|포석|road|path|보도|인도`) — `roadOf` 는 「오토타일」 이름표만 봐서 「버들항 · 길 포석」을 놓쳤다. vm7 flash jrpg 「오른쪽 줄 막다른 길」: 굴 입구 (27,5) 옆 두 줄 길이 (29,0)까지 이어졌다 → 길이 (28,5)에서 끝난다. 표지판만으로는 끝내지 않는다.
- **입구 단계는 그 문을 지나가면 끝난다**(`finish/stages/entry-steps-on-arrival.ts`, order 285, `arrivalCompletesEntrySteps`): 이름·행동이 입구·진입·들어가·입장인 청사진 단계가 투명·이동 없는 칸이고 «하는» 페이지가 조건+스위치를 켜는데, 다른 맵의 문(이동 페이지)이 그 단계 맵으로 가고 같은 조건(열쇠)을 이미 다 가지면, 문 페이지 명령을 `[갈래(단계 스위치 아직) → 단계 명령(이동 빼고)+원래 명령, 아니면 원래 명령]` 으로 감싼다(첫 명령이 그 갈래면 다시 감싸지 않는다). 왜(vm8 argon jrpg): 열쇠로 동굴 문 (32,5)을 열고 들어갔는데 동굴 안 투명 「동굴 입구」 칸을 안 밟아 단계가 안 끝났고, 마왕은 「먼저 동굴 입구를 마쳐야 한다」, 이겨도 엔딩이 없었다. 맵을 떠나는 페이지는 그림이 없어도 보이는 것으로 센다(`discoverability.storyEvents` 의 `leavesMap` — 아니면 출하 검사 critical-invisible). 건너뛰기 검사(`stepSkip.stepSkipSetters`)는 단계 j 의 스위치가 «아직 꺼졌으면» 갈래를 단계 j 를 한 것으로 보고 아니면 쪽으로 접는다(`withoutCompletionsOf`) — 접지 않으면 문이 단계 열쇠를 주니 vm6·vm7 flash jrpg 재생에서 「단계1없이 단계2」로 셌다.
- **진행 스위치의 유일한 켜는 이를 지우지 않는다**(`editor/tools/strandedSwitches.ts`, `remove_event`): 지울 이벤트가 켜는 스위치를 프로젝트 어디도 켜지 않는데 남는 이벤트의 페이지 조건이 그 스위치를 기다리면 `remove-strands-progress` 로 거절한다(영어 글: 기다리는 이벤트 이름·맵, 옮기거나 겉모습만 바꾸거나 기다리는 페이지를 먼저 고치라). 2026-10-31 ja2a argon jrpg: 다듬기 할 일에서 모델이 던전 보스를 지웠고, 마지막 단계 「마왕」의 엔딩 페이지가 기다리던 보스 클리어 스위치가 영영 안 켜져 엔딩을 못 봤다.
- **잠긴 곳은 열쇠가 어디 있는지 말한다**(`discoverability.landmarkWord`, `blueprintPath.pointLockedPagesIn`): 잠긴 문 대사가 줄 것 이름만 있고 자리 말(에 있다·근처·옆·쪽 — 「먼저」는 자리가 아니다)이 없으면, 주는 것이 사람이 아닐 때 「「X」는 <자리>에 있다.」를 붙인다. 자리 = 6칸 안 가장 가까운 눈에 띄는 것(그림 있는 이름 이벤트, 회복의 샘·떠돌이 상인, 처음 선 자리; 막힌 길·잠긴 집 문·목표·월드 출입구 제외)에 기댄 말 — 2칸 안이면 「X 옆」, 아니면 「X 서쪽」, 없으면 `placeWord`. vm8 flash jrpg: 동굴 문은 「동굴 열쇠가 있어야 한다」뿐이었다 → 「「동굴 열쇠」는 회복의 샘 서쪽에 있다.」 기댈 것에서 잠긴 이벤트 자신도 빼고, 보스 앞 「쉼터 결정」(`ev_<맵>_rest`)도 기댈 것이다 — 2026-10-31 jb3b terra jrpg: 「새벽의 귀환」은 「먼저 동굴의 흔적을 살피자.」만 말했고(「먼저」가 자리 말로 잡혀 건너뜀) 흔적은 그 바로 서쪽 칸이었는데 판정자는 30분 동안 동굴을 돌았다 → 「「동굴의 흔적」은 쉼터 결정 서쪽에 있다.」 바로 옆 방향(「서쪽 바로 옆」)처럼 짚어 주는 말은 쓰지 않는다(과잉 친절 금지).
- **주는 것 이름의 칸은 상자**(`stepArt.dressPickupSteps`): 이벤트 이름이 단계가 주는 것과 같으면(「동굴 열쇠」) 행동 낱말과 상관없이 줍는 단계로 보고, 「동굴」 같은 비줍기 낱말 거르기를 하지 않는다. 제자리 지붕 검사(`upperAt`)는 자리마다 도는 검사에 맡긴다(제자리를 통째 건너뛰었다).
- **시작 목표의 낡은 꼬리는 첫 단계로**(`refreshObjectiveRoutes` 꼬리 갈래): 시작 목표 꼬리 첫 조각이 어느 맵·이벤트 이름도 아니면(지운 옛 단계 「동굴 입구 도착」) 첫 단계 대상과 그 자리(`landmarkWord`)로, 첫 단계 대상 이름만 있고 자리가 없으면(「(마을 주민)」) 자리를 붙인다. vm8 flash: 「(동굴 열쇠: 회복의 샘 서쪽 / …)」, terra: 「(마을 주민: 떠돌이 상인 옆)」.
- **마을에서 듣는 경고·소문·소식은 사람이 전한다**(`stepSubjects.groupPerson` 의 `NEWS`·`SETTLED`): 행동이 「경고·소문·소식·전갈·당부·이야기 + 확인·듣·알아」이고 장소·행동·이름에 마을·광장·거리·항구·시장이 있으면 투명 단계 칸을 「마을 주민」(사람 그림)으로 세운다(단서·증거 확인은 사람 아님). vm8 terra jrpg: 「마을의 경고」가 회복의 샘 옆 투명 칸이라 판정자는 경고를 전할 사람을 못 찾았고 목표가 「(마을의 경고)」에 멈췄다.
- **단계 사람은 길가에**(`stepPeopleRoadside.standStepPeopleByRoads`, 끝맺음 `finish/stages/step-people-roadside.ts`, 청사진 묶음 order 95): 마지막이 아닌 단계 이벤트가 사람인데 3칸 안에 길 칸도 눈에 띄는 것(그림 있는 이름 이벤트·처음 선 자리)도 없으면, 6칸 안 길과 맞닿은 걸어 닿는 빈 칸(길 칸 자신은 아님)으로 옮긴다. 못 닿는 이벤트가 늘거나 닿는 칸이 줄면 그 자리는 버린다.
- 확인(vm8 세 판, 저장본 그대로 `finishReplay`): argon·flash·terra 모두 자동 플레이 엔딩까지·출하 0·다시 읽기 성공. 런타임 걸음 `walkpath` 에 `nextLines`(대화를 한 줄씩 넘기며 한 장씩)를 더했다.

## 던전·동굴은 조수가 설계한다 (2026-10-29 맵 똑같음 조사 «동굴 28장 중 26장이 한 공식»)

벤치 68판의 동굴 26/28 이 「덩이 + 가운데 호수 + 아래 가운데 입구」 한 공식이었다(19장은 방 구성까지 입구·호수·보물·보스 4방). 모델은 type·theme·size 낱말만 넘기고 `layoutBlob` 이 방 수(small=3)·입구 자리(아래 가운데)·역할(가장 깊은 = 보스, 막다른 = 보물, small 이면 호수 1)을 정했고, terra 는 `hints.seed` 를 0·1·2 로 채워 씨앗 고르기까지 꺼졌다. 사용자 원칙: **맵·방은 모델이 설계하고 함수는 조화·검사만**(방 설계 `zones[].design` 과 같은 길).

- 형식: `make_place` 의 `spec.dungeonDesign`(여러 층은 `spec.floorDesigns`) — `src/editor/dungeonKit/designLayout.ts` `DungeonDesign`. `entrance`(north·east·south·west — 들어오는 길 쪽, 기본 없음), `rooms[{id, role(entrance·boss·treasure·lake·camp·shrine·forge·hall·grotto), size(small~huge 또는 w·h), shape(blob·cavern·long·shaft·ring·twin), dir, at(n·se·center… 또는 "x,y" 0~1), water(none·pool·lake·stream), features(stalagmites·crystals·mushrooms·bones·pillars·boulders·camp)}]`, `links[{from,to,kind(winding·straight·narrow·wide)}]` 또는 `connections`(linear·branch·loop·hub, 적은 순서로). 스키마에 enum·범위 없음, `normalize*` 가 한·영 낱말을 너그럽게 읽는다. `author_dungeon` 도 같은 `design`·`floorDesigns` 인자를 받는다(설계 하나 + 여러 층이면 마지막 층에만, 「고침:」으로 알림).
- 누가 정하나: **모델** = 방 수·역할·크기·모양·자리·물·특징·길·입구 쪽. **함수**(`layoutDesignedBlob`) = 겹치는 방 밀기(4칸 넘게 민 방만 알림), 이은 방 사이가 8칸 넘게 비면 판을 당기기(자리 순서 유지), 이어지지 않은 방을 가장 가까운 방과 잇기, 입구·보스 없음·여럿 고치기, 보스 방·고리·입구 최소 크기, 작은 방 호수 → 웅덩이, 테마에 없는 액체(용암↔물·액체 없는 테마) 바꾸기, 모르는 모양·특징 빼기. 고친 것은 모두 warnings 「고침: …」 줄. 방을 더하거나 고르지 않는다. 벽 두께·다리·도달은 원래대로 마스크 `settle` 이 맞춘다.
- 불규칙 문법(cave·volcano·ice·forest·swamp·otherworld)은 설계 자리 그대로 판다(`layouts.ts` `layoutBlob` 첫 줄에서 갈린다). 입구 방은 계단 걸 평평한 북벽 심(7×)을 지키고 다른 방으로 가는 길은 옆구리로 나간다. 숲·늪은 설계한 입구 쪽 맵 끝으로 출구 길(`compose.ts` trailExit, `layout.entranceSide`). 방+통로 문법(catacomb·castle·temple·mine·sewer·pyramid·tower)은 `designToRooms` 가 rooms(kind·크기·from = 입구 쪽 이웃·dir = 두 방 at 비교)로 옮기고, 나무 밖 길이 있으면 `layout:"loop"`. 미궁은 설계를 쓰지 않는다(알림).
- 특징은 방 꾸미기 뒤 `dress.ts` `dressDesignFeatures` 가 덩이로만 더한다(낱개 흩기 없음 — 트인 바닥 외톨이 기물 규칙). 놓을 자리·그림이 없으면 「고침: 방 X 의 특징 … 빠졌다」.
- 재료: v2 동사 `dungeon_parts({theme})`(`src/ai/v2/place/dungeonParts.ts`) — 모양·역할·물·특징·연결 어휘, 뼈대가 서로 다른 예시 넷(`DUNGEON_DESIGN_EXAMPLES`: 남쪽 입구 갈래·서쪽 입구 물줄기 사슬·동쪽 입구 호수 고리·북쪽 입구 허브 — **게임(projectKey/제목)마다 순서를 돌린다** `rotatedExamples`, 모델이 모두 첫 예시에 기대어 «남쪽 입구·북쪽 보스»로 짰다)와 첫 예시를 사본에서 `author_dungeon` 으로 지은 1배 그림 하나(테마별 캐시).
- 참고 그림(2026-10-30 사용자 지시): `DUNGEON_REFERENCE_PICTURES` = 사람이 조각을 고른 버들항 던전 렌더 다섯(`tiledata/beodeul-variants/{sea-cave,volcano-cave,castle-catacombs,aqueduct-sewer,temple-ruins}/render-1x.png`, mapvqa `refs/anchors.json` 의 던전 기준과 같은 그림). 테마에 맞는 것 먼저 둘을 그림으로, 다섯 모두 구성 한 줄(구역 순서·볼거리·가지·고리)로 준다. 「그대로 베끼지 말고 구성 아이디어만 — 검수는 이 그림과 거의 같은 맵을 반복으로 친다」고 적는다. 그림 파일은 저장소에만 있어 없으면 글만. 지문(`suite/dungeon-design-fp.py`)은 맵마다 참고 그림과의 축소 그림 상관을 재고 ≥0.92 면 반복에 더한다.
- 그림·글 크기: Gemini(argon·flash)가 큰 전맵 그림 넷을 받은 바로 다음 차례에 제공자 오류·글로 적은 tool_call 을 자주 냈다(2026-10-29 6판 중 4판; 실내 안내 동사도 글 1.3만 자+그림 8장에서 같은 회귀). 그래서 **그림 한 장**(참고 둘 + 첫 예시를 지은 그림을 반 크기 280px 높이로 나란히, `sideBySide` pngjs)과 **짧은 글**(어휘 한 덩이 `vocab`, 예시 설계 둘 + 나머지 한 줄, 참고 그림 구성 한 줄씩 — 약 3.3천 자).
- 설계 없이 온 던전·동굴 `make_place`(이번 실행에서 지은 맵 `mapId` 다시 짓기 제외)는 장소 이름마다 한 번 되돌려 보낸다(`session.dungeonBounced`, 「아직 짓지 않았다(실패 아님)」 + parts). 다시 없이 오면 예전 함수 배치. 설계한 층의 `next` 는 `edit_place({patch:{mapId, set:{dungeonDesign: 고친 설계 전체}}})` 를 이른다.
- 되돌려 보내기 앞 손질 `screenDungeonSpec`(`dungeonParts.ts`): ① 프로젝트에 없는 `mapId` 는 버리고 새 맵(2026-10-29 실조수 첫 판: argon «map_cave_1»·flash «cave_dungeon» 을 지어내 `author_dungeon` 이 «맵이 없습니다»로 실패) ② 방 둘 미만 설계(`{rooms:[]}` 빈 껍데기)는 설계 없음 ③ 예시를 그대로 옮긴 설계(방 id 절반 이상, 또는 역할@자리 70% 이상 같음 — flash 가 branch-north 를 그대로 옮겼다)는 장소마다 한 번 되돌려 보내고, 두 번째는 그대로 짓고 「설계가 예시 … 와 거의 같다」를 알린다.
- 씨앗: `hints.seed`·`edit_place` 의 `seed` 를 모델 스키마에서 뺐고, `make_place`·`applyPatch` 가 들어온 `hints.seed` 를 버린다. 던전 씨앗은 `spec.variety`(프로젝트 열쇠 + 요청문)와 이름의 해시 — 같은 게임·같은 요청이면 같은 층, 다른 게임이면 다르다.
- **입구 쪽은 들어오는 길에서(2026-10-30, 맨 요청 남쪽 입구 13/16)**: `dungeonParts.arrivalEntrance` — `make_game` 은 자식 던전의 `place.side`(부모에서 본 방향)의 반대 쪽을 입구로 정하고, `make_place` 는 설계가 입구 쪽·입구 방 자리를 모두 비웠을 때만 `spec.exits` 하나를 쓴다(terra 는 스키마 칸을 다 채우며 exits 에 습관으로 south 를 넣는다). 설계가 다른 쪽을 적었으면 세계 배치가 이기고 「고침: 입구를 X 대신 Y」로 알린다(입구 방 `at` 은 지워 쪽을 따르게). 정보가 없으면 모델이 정하되, 쏠림 원인을 뺐다: 어휘의 입구 낱말 순서를 게임마다 돌리고(`sideOrder`, 늘 south 가 먼저 적혀 있었다), 스키마의 「south(기본)」, 참고 그림 구성 줄의 「남쪽 입구 계단실」「서남 입구」「남동 해변」 같은 절대 방위를 뺐다. `dungeon_parts`·되돌려 보내기는 `context` 로 이 게임의 바깥 장소 출구(「그 출구로 오는 굴이면 입구는 …」)를 준다.
- **바깥 문은 하나, 세계 방향 가장자리 길 칸(2026-10-30 dd1030 opus 「마을+동굴 둘」: 동쪽 동굴 문이 마을 북쪽 끝 (19,0)·가운데 굴 입구 (30,19) 둘, 북쪽 동굴 문은 북동쪽 높은 단)**: 원인은 둘 — `author_dungeon` 기본 출구(`attachDefaultExit`)가 시작점 가까운 갱구 자리를 골랐고, 다시 짓기(edit_place)는 옛 문 자리에 `create_transfer_pair` 로 다시 이으면서 짓기 자체도 기본 출구를 또 달았다. 이제 `make_place`(지금 맵이 이번에 지은 마을·거리)·`make_game`(부모가 마을·거리)은 짓기 전에 `dungeonGates.gateFor` 로 던전이 놓인 쪽(`place.side`, 없으면 설계 입구 쪽의 반대 — 입구 서 → 던전은 동쪽)의 바깥 맵 가장자리 길 칸(없으면 길에 가장 가까운 걸어 닿는 칸, 같으면 가장자리 가운데)을 `spec.gate` 로 정하고 빌더가 `author_dungeon entrance` 로 바로 잇는다(가장자리 길 칸엔 갱구를 찍지 않는다). 다시 짓기는 옛 문 칸을 `entrance` 로 넘겨 짓기가 한 번만 잇는다. 그 뒤 `finishPlace`·make_game 이 `settleDungeonGates` 로 바깥 마을·거리 → 던전 문을 맵마다 하나, 그 가장자리로 정리한다(옛 문 양쪽·월드 그래프 연결을 걷고 `link_world_entrance` 하나, 「고침:」 한 줄). 그 쪽 맨 끝에 걸어 닿는 칸이 없으면(dd1030g terra 강가 마을: 서쪽이 강, 마을 빌더가 서쪽 길을 안 냄) 그 쪽에 가장 가까운 줄의 닿는 칸을 쓴다(「끝에서 N칸 — 길이 끝까지 닿지 않는다」). 월드맵 장소 입구·실내는 건드리지 않는다. 남은 것: 정리로 걷힌 옛 문 자리에 앞서 찍힌 갱구 그림은 그대로 남는다(짓기 전에 자리를 정하는 새 경로에선 생기지 않는다).
- terra 맨 요청 남쪽 입구 쏠림(dd1030 남 9/10)은 안내 문구로 바뀌지 않았다 — 그대로 두고 기록만 한다(세계 배치가 있으면 위 규칙이 입구 쪽을 정한다).
- **같은 게임 안 「다르게」·십자 공식(2026-10-30 terra 같은 요청 3판이 모두 s·center·e·w·n 5방)**: 예시 순서 돌리기(`rotatedExamples`)는 terra 에 효과가 없었다(projectKey 는 판마다 달랐는데 같은 십자). 그래서 ① `screenDungeonSpec` 이 `crossFormula`(방 넷 이상, 자리가 모두 나침반 낱말, 가운데 + 네 끝 중 셋 이상)를 장소마다 한 번 되돌려 보내며 "x,y" 자리·치우친 긴 굴·갈래·높이를 요구하고(`cross:<이름>`), 두 번째는 짓고 알린다. ② `dungeon_parts`·되돌려 보내기 `context` 에 이 게임에서 이미 지은 굴의 설계 한 줄(`designLine`: 입구·방 수·역할@자리/모양/단)을 보여 「방 수·입구 쪽·자리·모양을 다르게」를 요구한다.
- **높이(단·계단)**: 방마다 `level` 0·1·2(옛 `levels` 맵도 읽음). 입구 방이 0 이 아니면 모두 그만큼 내린다(고침). `compose.ts` 가 방 칸에서 다중 출발 BFS 로 바닥 단을 정하고 `reliefPlan.planDungeonRelief` 가 단이 다른 경계마다 절벽을 깎은 계단 자리(남북만, 폭 2~3 — 북쪽 오르막은 발치 한 줄, 남쪽 오르막은 단 차 + 2줄, 양옆은 같은 절벽 면; 없으면 통로 안 경계 옮기기·방 안 턱 만들기, `relief-terrain.md` 「조수 빌더」)를 찾는다. 못 잇는 방은 한 단 내리고 알린다. 계단 칸은 꾸미기 전에 막아 두었다가 도달 검사 2 앞에서 푼다. 결과는 `map.relief`(스타일 `dungeonReliefStyle`: 숲 grass-steps·늪 peat-steps·얼음 snow-steps·피라미드 sand-steps·나머지 새 `cave-steps` — 칩셋 동굴 바위 색, `rampArt.json` 은 `build-village-stair-art.mts`). 남북 계단 칸의 아래 층 타일은 마을과 같은 버들항 돌계단 조각(`bd-capital-quay-steps-*` 폭 1~2, `bd-mpart-stairs` 폭 3+)으로 칠한다(`dungeonTools.paintReliefStairTiles`) — 동서 계단 조각은 칩셋에 없어 비탈로 그리고 「고침:」으로 알린다(그림 없음). 공허 액체·탑 고리 던전은 높이를 쓰지 않는다.
- **미궁도 설계를 따른다**: `designMaze.layoutDesignedMaze` — 노드 격자 안에 설계한 방을 자리·크기대로 블록으로 두고(겹치면 가까운 빈 자리로 옮기고 알림) 입구 쪽 바깥에 입구 방, 그 사이를 무작위 DFS 갈림길로 잇는다. 보스·보물은 막다른 끝, 지나가는 방은 이은 수만큼 문. 못 닿는 방은 문을 더하거나 빼고 알린다. 예전 `layoutMaze` 는 설계를 버렸다.
- **세션마다 다르게**(2026-10-31 씬 벤치 opus 「보스 방」 3판이 모두 입구·뼈의 회랑·보스 세 방 남북 일자): 예시 순서·입구 낱말 순서·참고 그림이 게임 열쇠(프로젝트 열쇠)로만 돌아 같은 시작 저장본의 같은 요청이면 늘 같은 안내였고, 던전 씨앗도 요청·게임 열쇠(variety)라 같은 설계면 같은 맵이었다. `V2Session.nonce`(세션마다 무작위)를 안내 열쇠와 던전·동굴 variety 에 섞고, `dungeon_parts`·설계 되돌림이 `angle`(설계 실마리 열 개 중 둘 — 높은 단 보스·물로 가른 굴·고리·바퀴살·큰 방 둘·옆 끝 보스·보스 뒤 보물·쉬는 곳·내려가는 굴·숨은 곁굴)을 함께 준다. 쓰거나 버리는 것은 모델이다. 실내 빌더(같은 게임·같은 요청 → 같은 방)는 그대로.
- 빌더 hints: 스키마 칸을 0·빈 값으로 다 채우는 terra 의 `hints.layout`(마을 자리 객체)이 author_dungeon `layout`(배치 가족 낱말)으로 넘어가 인자 검증에 걸렸다(dd1030 terra 같은 요청 3판 모두 실패) — 빈 값·객체 hints 는 안 준 것으로 읽는다.
- 빌더 경고: `builders/dungeon.ts` 가 `author_dungeon` 결과의 `diff.warnings` 를 읽지 않아 「고침:」 줄이 모델에게 한 번도 가지 않았다(지문의 고침 수 늘 0) — 고쳤다.
- 시험: `bun scripts/qa/assistant-v2/dungeonDesign.mts <out> [theme…]`(예시 넷 + 설계 없음, 모델 없음). 실조수 판 검사 `bun scripts/qa/assistant-v2/dungeonLiveCheck.mts <판>…`(막힘·자동 플레이·던전 맵 도달(시작/이동 칸에서 이벤트 모두 닿는가)·열린 바닥 한가운데 외톨이 막힌 칸 수, `DLC_NOPLAY=1` 이면 자동 플레이 생략). 실조수 `suite/dungeon-live.sh <arm> <prompt> <batch>`(같은 요청 same1~3 + demon·crystal·goblin·volcano·forest), 지문은 `suite/dungeon-design-fp.py <batch> <out>` — mapvqa 렌더·거의 같음 규칙 + 구조 사인(방 수·방 종류·입구 쪽, 방 이름과 무관해서 mapvqa 「방 구성」 표지가 모델이 지은 이름으로 다양해 보이는 착시를 막는다). 결과 페이지 `~/claude-viz/dungeon-design-1029.html`.

## 던전 층·코드 지형 마을은 칸 배치(bbox)로 — 모델이 칸을 쓰고 함수는 검사·실행만 (2026-10-31)

실험(브랜치 agent/bbox-dungeon·agent/bbox-village·agent/bbox-better)에서 모델이 칸 단위 배치 JSON 을 쓰고 함수가 검사·실행만 한 판이 Opus 판정에서 v2 빌더를 이겼다(던전 10승 2무 0패, 마을 8승 6무 2패, 실내 자기 비평 2바퀴 0.61→0.71). 그것을 v2 경로로 옮겼다. **기본은 꺼짐 — `OPRN_V2_BBOX_PLACES=1` 일 때만 탄다.** 실제 v2 경로 측정(2026-10-31, terra-high·sol-high, Opus 판정)에서는 실험과 달리 칸 배치 던전이 지금 빌더에 직접 비교 0승 4패, 기준 그림 대비 8%(지금 빌더 59%)였다 — 판정자는 「빈 회색 상자 방의 나열」로 읽었다. 그래서 방마다 채움(걷는 칸 24마다 조각 하나)·한 줄 그래프 거절, 마을 빈 풀밭 55% 상한 검사를 더했다. 보강 뒤 2차(요청 4개 × terra-high 3 + sol-high 1, 32판)는 직접 비교 41%, 기준 대비 34%(지금 빌더 57%)였다. 언덕 농촌(62%)·잠긴 신전(75%)은 이기고 지하 묘지·포구(각 12%)는 졌다. 장면 벤치의 강가 마을 장면은 45.1 대 29.8(80점, 4판씩)이었다. 이기는 측정이 나오기 전에는 옵트인이다. 결과 쪽: http://mdc-server:18301/v2-bbox-places.html

- **던전(type dungeon)**: 설계·배치 없이 온 `make_place` 는 장소마다 한 번 영어 카드로 되돌린다(`placeLayout.dungeonLayoutCard`) — 칩셋 메타에서 뽑은 조각 목록(`bboxFloor.bboxDungeonCatalog`: 던전 테마 role prop·벽걸이/바닥/무늬, 이름 = 키트 id 의 낱말)·견본 그림(사본 맵에 조각을 실제 벽·바닥 위에 찍어 1배 렌더, 목록에 sheet 좌표)·격자 규칙·형식. 모델이 `spec.dungeonLayout` 을 주면 `BBOX_DUNGEON_BUILDER`(id dungeon, 빌더 목록 맨 앞)가 받는다. 동굴(type cave)은 옛 경로.
  - 깔기: 쓰기 도구 `lay_dungeon_layout`(`editor/tools/bboxPlaceTools.ts`) → `layBboxDungeon`(검사) → `composeExactFloor`(compose.ts `spec.exact` — 배치·자리·장식 단계를 건너뛰고 칸 그대로 바닥·벽·물/용암/구덩이). 방 이름표(dungeon-room·bbox-room)·입구(gate:/land: 태그)·잠긴 문(쇠창살 이벤트)·배치 선언(이름표 태그 `bbox-layout`, note 에 조각·보스·적·상자 JSON).
  - 적·보스·상자: 모델이 적은 칸 그대로 `place_field_enemy`·`place_chest`. 적 그룹은 옛 빌더와 같은 고르기(`planTroops`·`themedTroops`). 보스 칸을 안 적으면 보스방 가운데에 가장 가까운 빈 칸. 회복 길(`ensureHealingAccess`·`ensureBossRest`)은 옛 경로와 같다.
  - 다시 깔기(edit_place)는 같은 맵 자리에서: 바깥에서 들어오는 문은 새 입구 착지로, 이 층의 바깥 문은 새 입구 계단 칸으로, 손으로 붙인 이벤트는 가까운 걷는 칸으로 옮긴다(`carryEvents`).
- **마을(코드 지형을 쓰는 마을)**: 첫 `make_place` 는 코드가 땅(높이맵·강·단)을 만들고 영어 카드를 준다(`villageLayoutCard`) — 지형 그림(좌표 눈금)·한 칸 한 글자 격자·요약(단·물·평지 덩이·다리 자리)·조각 목록(`bboxVillage.bboxVillageCatalog`: role building 중 «검수 통과»·원본 집, 아래 줄 문 칸만 · 마을 묶음 소품 · bd-tree 나무)·견본 그림. 모델이 `spec.villageLayout` 을 주면 `BBOX_VILLAGE_BUILDER` 가 같은 땅(세션에 둔 씨앗·크기) 위에 `lay_village_layout` 으로 칠한다. hints.layout(옛 자리 고르기)을 주면 옛 빌더.
  - 검사(`checkBboxVillage`, 실험 lay.mts 이식): 칸 하나에 주인 하나(길끼리·광장 위 소품만 겹침), 한 단 위에만, 물 위엔 배·잔교만, 계단은 남북·낮은 단에서 절벽에 붙여 높이 차+1, 길·광장·계단이 실제 걷기 규칙으로 한 덩이 + 마른 맵 끝 하나, 집 문앞 칸은 같은 단의 이어진 길, 울타리 문 밖은 길.
- **거절**: 검사 문제는 칸 좌표가 붙은 영어 목록 + Fixed call 로 돌려준다(짓지 않음). 장소마다 `LAYOUT_REPAIRS`(2)번까지 — 넘으면 배치를 버리고 옛 빌더로 짓고 경고에 적는다.
- **자기 비평 두 바퀴**(`attachLayoutCritique`): 지은 결과(1배 그림·기계 검사·독립 비평) 뒤에 배치 상자 그림(8px/칸, 방 색 = 목적, 문·상자·적·보스 / 마을은 지형 위 길·집·밭·숲)과 영어 비평 지시를 붙인다. 모델은 `edit_place {patch:{mapId, set:{dungeonLayout|villageLayout: 전체}}}` 로 다시 깔거나 `layoutReview` 로 «고칠 것 없음»을 적는다 — 둘 다 한 바퀴. 던전 방 그래프가 일자(고리·곁가지 0)면 비평 글이 짚는다.
- **할 일 고리**: `v2GateProblems` 가 `placeLayoutProblems` 를 더한다 — 열쇠 `place:<맵>:layout-{items,connected,boss_gate,doors_roads,critique}`(배치 항목이 맵에 있나·입구에서 방에 걸어 닿나·보스방이 앞방을 거쳐야만 닿나·집 문앞이 마을 입구에서 닿나·비평 두 바퀴). 지금 맵에서 다시 재므로 뒤의 편집이 길을 막으면 다시 열린다.
- **확장 자리**(다음 실험이 끼울 곳): `bboxFloor.BBOX_ROOM_SHAPES`(방 모양 → 칸 목록; 지금 rects) · `BBOX_ROOM_CHECKS`(방마다 검사) · `bboxVillage.BBOX_VILLAGE_CLIMBS`(단 오르기 종류; 지금 stairs). 검사·그리기는 칸 집합만 보므로 새 모양은 함수 하나로 들어온다.
- 진행 상황은 `execution_status` `v2.bbox`(data: mapId·kind·graph{rooms,links,loops,branches,longestChain}·critiqueRounds·rejects)로 남는다 — 측정이 읽는다.

## 숲길도 조수가 설계한다 (2026-10-30 씬 벤치 «opus 숲길 3판이 거의 같은 맵»)

씬 「숲길 탐색 구간」(버들마을↔마왕의 동굴, 갈림길·상자·약한 몬스터)은 v2 숲·들판 낱말 경로(`game.ts` words → `author_forest_route`, `editor/tools/forestRouteTool.ts`)를 탄다 — 던전 빌더가 아니다.
opus 3판(sc-1030s-b3 r1~r3)이 인자까지 똑같이(`side:north, count:1, names, moods, hiddenPerMap:1`) 불렀고, 씨앗 기본값이 「7 + 맵 수×13」이라 같은 바탕 프로젝트면 늘 같은 숲이었다. 틀도 굽이 4·빈터 자리 고정, 갈림길 없음(요청의 「갈림길·막다른 곳 보상」을 지을 수단이 없었다).

- **씨앗 숨김**: `seed` 를 스키마에서 뺐다(대본 `act2Opening` 은 seed 211 을 그대로 넘기고 같은 그림 — 설계 없음·고정 씨앗 틀은 바뀌지 않았다). 기본 씨앗은 인자 해시 + 무작위 덧값, 쓴 값은 요약 「seed N」으로 남긴다(다시 짓기용).
- **모델 설계** `designs[i]`: 굽이 수 1~6·휘는 폭(gentle·normal·wide)·들어오고 나가는 자리 0~1·길 폭·갈림길 `branches[{at, toward, length, end: chest|clearing|nothing}]`·빈터 `clearings[{at, size, toward}]`. 함수는 칸으로 옮기고 맵 안에 가둘 뿐이다(`designedForestSpec`). 갈림길 끝은 본길·앞선 갈래에서 5칸 넘게 떨어진 자리만 쓴다 — 정한 쪽이 본길 굽이와 겹치면 반대쪽·짧게, 고친 것은 「고침:」 경고(sc-1030fr opus: 「서쪽 갈래」가 본길의 서쪽 큰 굽이와 겹쳐 상자가 본길 굽이에 놓였다). 갈림길은 `WoodSpec.paths` 의 곁 곡선 + 끝 작은 빈터, 끝 칸은 `data.maps[i].deadEnds` 로 돌려준다(상자·적 자리). 설계 없이 부르면 옛 틀 그대로 짓고 경고로 designs 를 쓰라고 알린다.
- **앞서 지은 것과 다르게**: 설계 한 줄을 맵 위치(`tags:["forest-route"]`, note)로 남기고, 새 설계가 이 프로젝트의 앞선 숲길과 굽이 수·갈림 자리(¼ 단위)·방향이 같으면 경고한다. 도구 설명·v2 안내(`game.ts` 숲·들판 줄)가 「사연에 맞게, 앞서 지은 숲길과 다르게」를 요구한다.
- **세션마다 다른 설계 지시서 + 짓기 전 검사**(sc-1030fr·fr2: designs 를 받자 opus 는 세 세션 모두 「굽이 3·wide·갈림 0.30왼·0.65오」, terra 는 「굽이 4·갈림 0.48왼」; 실마리를 설명에 붙이기만 한 판(omo-fr-t)도 terra 3판 모두 무시): `forestBrief.ts withForestRouteBrief` 가 세션마다 숫자로 확인되는 지시서 둘(입구 가까운 갈림·곧은 길+큰 빈터·좁고 굽은 숲·비스듬히 가로지르기·한쪽으로 몰린 갈래·빈터 끝 갈래·트인 숲·나란한 긴 갈래·갈림 셋·늦은 상자 갈래)을 **영어로** `author_forest_route` 설명 끝에 싣는다. 첫 짓기 전에 `briefProblems` 가 designs 를 지시서·이 프로젝트의 앞선 숲길(위치 메모 forest-route 줄)·측정된 모델 버릇(`ROUTE_HABITS`)과 대조해(`designDistance` ≤1 = 거의 같음) 걸리면 짓지 않고 ok:false «Rejected: … You sent: … Change at least: …»로 되돌린다. 되돌림은 2번까지, 그 뒤엔 받아 짓고 결과 글에 «[Route brief not met]»을 붙여 보고에 넣게 한다. **함수는 설계를 고치지 않는다**(각도를 설계에 직접 넣던 929c37054f 는 사용자 규칙 「설계는 모델 몫」 위반으로 되돌림). 지시서는 감싸개가 `descriptionTail` 로도 들고 있어 `toolExposure.englishToolCopy` 가 영어 설명(`toolTextEn.ts`)으로 바꿀 때 뒤에 다시 붙는다(designs 칸 뜻도 영어 p 로 싣는다). 깊은 칸 설명은 CLI 도구 목록에서 걷히므로(`cliContextBudget.stripDeep`) 필드 뜻은 도구 설명 본문에 둔다.
- **몬스터·조우는 비었다고 알린다**(2026-10-31 sc-1031-b4 terra 숲길 3판 «몬스터·조우 없음»): terra 가 돌려받은 `clearing` 한 칸에 동굴 문·상자·필드 적을 모두 겹쳐 두다 자리 충돌로 적이 다 빠졌다. 이 도구는 전투 방식이 프로젝트마다 달라 조우를 깔지 않는다 — 대신 `data.maps[i].encounters:'none'`·요약 「몬스터·조우 없음」과 `enemySpots`(입구에서 걸음 수 30·50·70·88% 지점, 이벤트·입구·출구·빈터·갈림 끝과 3칸 넘게·서로 4칸 넘게 떨어진 트인 길 칸)를 돌려준다. v2 안내도 clearing·deadEnds·enemySpots 를 나눠 쓰라고 적는다. 요청을 지키게 하는 것은 경고가 아니라 게임 검사 `gameChecks` 1i «[게임 검사 전투]»다(`FOE_ASK` — «약한 몬스터가 있게»·«고블린과 싸우는»; 이번에 바뀐 이벤트에 battleProcessing 이 없고 켠 조우표도 안 바뀌었으면) — 할 일 고리 ④ 가 gate 항목으로 단다. 모델이 battle 항목을 적지 않아도 걸리고, 적었으면 같은 일을 두 번 시키지 않도록 도구 경고는 뺐다(omo-forest 1030). **세기**: «[게임 검사 전투 세기]»(`pathBattleBudget.fieldBattleStrain`, 맵마다 한 문제) — 이번에 새로 두었거나 무리가 바뀐 보이는 적(닿으면 싸움·도망 가능)을 시작 파티 맨몸으로 모의(24판, 시드 고정)해 승률 100% 미만, 한 판 손실 > 35%(«약한» 요청)·50%, 한 맵 이어 싸운 손실 합 > 60% 이면 관문 항목. 통과하는 기존 무리를 예로 이른다. 끝맺음 path-battles(청사진 길 맞춤)는 게임 전체 요청에서만 돌아 장면 요청의 숲은 재지 않았다(omo-fr-o opus: 숲 말벌 무리 손실 73%·네 무리 합 169% → 판정자 패배). 게임 전체 요청이면 길 위 전투는 path-battles 몫이라 뺀다.
- 시험(모델 없음): `node --max-old-space-size=8000 node_modules/vite-node/dist/cli.mjs --script scripts/qa/assistant-v2/forestRouteDesign.mts <out>` — 같은 인자 3번·설계 3개·같은 설계 두 번(경고)·대본 seed 211(전후 통행 격자 같음). 막다른 끝이 입구에서 닿는지 찍는다.

## 씬 벤치 1회차 수리 (2026-10-30 sc-1030a terra · sc-1030s-b1~b4 opus)

장면 하나 요청(보스 방·엔딩·강가 마을 잇기)을 판정자가 플레이한 결과에서 빌더·런타임 결함을 고쳤다. 판 저장본(project.sqlite)이 지워져 있어
`scripts/qa/assistant-v2/sceneToolReplay.mts <판> --base <bases/fantasy/project> --out <json>` 으로 세션 도구 호출(turns/NNN.json 의 toolArgs)을
시작 저장본 위에 모델 없이 다시 불러 판을 재구성했다. 새 맵·이벤트 uuid 는 기록 속 id 로 바꾸고, 마을 `make_place` 는 기록 요약의 「seed N」·크기가 나올
salt 를 찾아(무작위 salt 를 고정해 몇 번 지어 본다) 같은 마을을 짓는다 — 옛 코드(판이 돈 커밋)에서 돌려야 기록과 같은 결과가 나온다(새 코드는 두 단계 코드 지형 흐름이라
갈린다). 재구성 JSON 을 `finishReplay --snapshot <json> --task "<장면 요청>" [--built <지은 맵 id,…>]` 에 넣어 끝맺음 전/후를 본다(`--task` 는 요청 글 그대로,
`--built` 는 세션 `session.places` 대신 — 「지은 장소 잇기」가 읽는다).

- **말을 거는 보스가 싸운다**(`bossTalkBattles.talkBossBattles`, 마감 `lanes/stages/talk-boss-battles.ts` order 105): terra boss-room r2·r3 — 해골 기사를 `add_people`(「…내 검을 받아라!」/「결판을 내자.」)로 세우고 전투는 입구 칸 닿기 컷신에만 넣었다. 장면은 방 안에서 시작해 판정자가 말을 걸면 「결판을 내자.」만 되풀이됐다. 같은 맵 다른 이벤트의 전투 상대(부대 적 이름)나 그 페이지 화자가 사람 이름과 같으면 그 사람의 말 거는 페이지 끝에 같은 전투를 붙이고(없으면 그 이름 적 하나뿐인 부대 + 싸움 거는 말), 이기면 `sw_<id>_beaten` 으로 사람·원래 컷신 모두 끝난다(「격파 뒤」 페이지). 출하 검사 **「보스 대사 뒤 전투 없음」**(`shipChecks` `boss-talk-no-battle`, `bossTalkWithoutBattle`): 적 이름과 같은 사람이 싸움 거는 말을 하는데 어느 페이지에도 전투가 없다.
- **보스에게 지면 그 맵 입구에서 다시**(`bossTalkBattles.bossDefeatReturns`, 끝맺음 `finish/stages/boss-defeat-returns.ts` 청사진 order 97): 기본 게임 오버가 돌아오기(recover)인데 돌아올 자리가 시작 마을이라, 던전 깊은 보스에게 지면 마을 다리 위로 보내졌다. 시작 맵이 아닌 맵의 지면 안 되는 이벤트 전투마다 그 맵으로 들어오는 문의 착지 칸(없으면 전투 이벤트에서 3칸 이상 떨어진 걸어 닿는 칸 — 문도 시작점도 없는 방은 전투 이벤트 곁에서 잰다)을 돌아올 자리로 한 게임 오버 정의 `go_back_<맵 id>`(기본 설정 사본)를 만들고 전투를 `canLose:true` + 패배 갈래 `gameOver{gameOverId}` 로 바꾼다. 전투 뒤에 이어지던 명령은 이긴(·도망친) 갈래로 옮긴다(gameOver 명령은 돌아오기 뒤 사건을 이어 돌린다).
  - 도망칠 수 있는 전투(`canEscape: true` — 필드 적·잡몹)는 보스가 아니라 그대로 둔다(2026-10-31 sc-1031-b4 opus party-join r1~r3: 장면 요청은 검사 합류뿐이었는데 끝맺음이 손대지 않은 시작 저장본의 지하 던전·마왕의 동굴 필드 적 …_foe1·v2foe1·v2foe2 여섯 개까지 지는 갈래로 다시 써 장면 판정이 그 적을 «바뀐 이벤트»로 골랐다). 조수 호출에는 그 적을 고치는 것이 없었다 — 재구성 판에 끝맺음만 다시 돌려 이 단계가 다시 쓰는 것을 확인했다(전 전투 4개, 후 보스 1개). 시작 저장본의 보스도 이 단계가 다시 쓰므로 장면 시작 도구는 같은 변환을 시작 저장본에도 해 보고 같으면 후보에서 뺀다(저장소 밖 scene_start).
- **지은 장소를 요청 속 맵과 잇는다**(`session.linkBuiltPlaces`, 끝맺음 `finish/stages/link-built-places.ts` 청사진 order 32): terra river-village r2·r3 — 「…새로 만들어서 지금 마을과 이어 줘」에 어촌을 짓고 `create_transfer_pair` 를 버들마을 (35,14)·(20,29)에 불렀다가 「안전한 출입구를 만들 수 없다」로 거절된 채 끝냈다(판정 blocker «출입구 없음»). 이번 실행에 지은 장소 맵이 시작에서 걸어 닿지 않으면 요청 글에 이름이 나온 맵(없으면 요청 때 보던 맵, 그것도 지은 맵이면 시작 맵)과 make_game 잇기(`linkChild` — 문 그림·길 끝·칩셋 문, 없으면 그림 없는 이동 칸)로 잇는다. 길 끝 「막힌 길」 표지(`ev_dead_end_*`)는 잇기 전에 걷는다(표지가 길 끝 칸을 차지해 자리 고르기가 길 끝을 못 썼다 — 남은 막힌 길은 마감이 다시 세운다). boss-room r2 의 새 방(입구 없음, unreachable-map)도 같은 단계로 지하 던전과 이어진다.
- **두 칸 폭 길 끝 출구는 장면 판에도 길 폭 전체로**(마감 `lanes/stages/widen-road-exits.ts` order 165, 같은 `widenRoadExits`): opus river-village r1·r3 — 새 어촌의 「→ 버들마을」 출구가 두 칸 길의 왼쪽 칸 (27,0)·(22,0)에만 있어 오른쪽 줄로 올라간 판정자가 (28,0)·(23,0)에서 막혔다(«표지판은 있는데 전환이 안 된다»). 길 폭 사본은 조립 묶음(게임 전체 요청)에서만 돌았다. 또 «잃는 칸» 규칙을 좁혔다: 사본 때문에 못 닿게 되는 칸이 출구와 같은 가장자리 줄의 빈 칸 6개 이하(이벤트·착지 없음)면 둔다 — 그 칸들은 길 너머 맵 끝 풀밭이라 아무 데도 못 간다. 맵 안쪽 통로(몬스터 새순 마을)는 여전히 막지 않는다.
- **목표 표시가 가리키는 대상 검사**(`objectiveTargets.checkObjectiveTargets`, 마감 `lanes/stages/objective-targets.ts` order 155; 보기용 `objectiveTargetGaps`): terra ending r1~r3 판정 «화살표가 가리키는 「동굴의 흔적」 칸이 Enter 에 반응 없음». 재구성해 보니 세 판은 `define_ending` 만 고쳤고, 「동굴의 흔적」(마왕의 동굴 (10,6), 해골 무더기 위 투명 조사 칸)은 (10,7)에서 마주 보고 누르면 「동굴의 흔적을 살펴보았다.」가 나온다 — 판정자는 주인공 곁 1.7칸에 뜨는 방향 화살표를 «그 칸»으로 읽고 모닥불 칸에서 눌렀다(고장 아님). 같은 증상의 진짜 고장을 막으려고, 목표 글(objectiveChip)마다 런타임과 같은 `objectiveTargetViews` 로 이 맵의 대상을 골라 걸어 닿지 않으면 `repairEventReach` 로 옮기고, 조사·접촉 페이지에 명령이 없으면 적는다. 확인: 그 판 0건, 대상을 벽 속으로 옮긴 고장 판 → (7,6)으로 옮김, 명령을 비운 판 → 「아무 명령이 없다」.
- **퍼즐 문이 실제로 열리는가**(`puzzleGates`, 마감 `lanes/stages/puzzle-gates.ts` order 154): sc-1030r2 terra gym-leader r1~r3 판정 «스타터를 받고도 「아래쪽 새싹 돌 받침을 살펴보자」 안내를 따라갈 수 없다·덤불 조사 뒤 「위/아래」를 골라도 이동이 없다». 「새순 체육관」(시작 저장본 bases/monster 의 내용 — 모델이 짓지 않았다) 관장(14,3)은 받침(8,17)→덩굴 문(8,14)·가위→덤불(12,6) 두 장치 너머다. 원인 둘: (1) 장면 입구(`scene_start.mts`)가 관장 곁(14,4)에 퍼즐 스위치 없이 세워 받침이 닫힌 덩굴 문 남쪽에 갇혔다 — 관장은 「먼저 이곳의 장치와 이전 약속을 마쳐야」만 말한다. (2) 통로 선택지가 고정 칸으로 옮겨 이미 서 있는 쪽을 고르면 제자리다. 고침: 같은 맵 이동이 스위치 조건(페이지 조건·감싼 갈래) 아래면 퍼즐 문으로 보고, 앵커에서 걷기 + 열린 문 지나기로 닿는 장치를 켜고 그 `changeTile` 을 맵 사본에 반영하며 다시 걷는 고정점(`puzzleFlow`)을 돈다. 끝까지 안 켜지는 이 맵 스위치가 문·전투 갈래를 막으면 적는다(`puzzleGateGaps` — 다른 맵·공통 이벤트가 켜는 스위치는 판단 밖). 두 갈래 통로 선택지(옵션마다 이벤트 양옆 마주 보는 칸으로 이동)는 `facing` 갈래로 바꿔 보는 쪽 건너편으로 옮긴다(옆에서 누르면 원래 선택지, `directPassageChoices`). 장면 입구는 `progressSwitchesBefore`(맵 입구에서 대상 자신을 빼고 퍼즐을 풀며 온 이 맵 스위치)를 체크포인트에 얹는다(`scene.json` 의 `puzzleProgress`). 확인(재구성 r1, 실제 걸음): 입구 (14,4) 조사 → 전 「장치와 이전 약속을 마쳐야」 / 후 「어서 와, 도전자!…」(walkpath 는 몬스터를 못 얹어 그 뒤 「몬스터가 한 마리도 없어서」 — 체크포인트는 `sessionPatch` 로 스타터를 준다), 덤불 위 (12,5) 아래 보고 → 전 (12,5) 제자리 / 후 (12,7), 덩굴 문 위 (8,13) 아래 보고 → 전 (8,13) / 후 (8,15)(끝맺음 다시 돌린 저장본, 다시 읽기 성공). 다른 재구성 판 4개 0건.
- **장면 입구의 「현재 목표」**(`puzzleGates.objectiveForSwitches`, 플레이어 `QaCheckpoint.objective`): 목표 줄은 목표 명령이 실행될 때만 바뀐다(진행 상태에서 다시 계산하지 않는다 — 저장본 불러오기도 `session.objective` 글을 넣는 방식). 그래서 명령들을 건너뛴 체크포인트는 줄이 비었다(gym-leader 관장 앞; 처음부터 걸으면 「연구소에서 첫 몬스터를 받자」). 장면 시작 도구가 켜진 스위치로 «지나온» 목표 글 — 같은 명령 목록에서 켜는 스위치와 그 목록의 조건이 모두 켜진 것 — 중 가장 뒤(켜는 스위치의 조건 사슬이 가장 깊은 것, 같으면 뒤에 놓인 것)를 `checkpoint.objective` 로 넣고, 플레이어는 그 글을 마지막 objectiveChip 으로 넣는다. 확인(재구성 r1 체크포인트 실제 부팅): 전 목표 줄 없음 / 후 「덤불 틈을 지나 새순 체육관 관장에게 도전하자」, 관장 조사 → 도전 대사.
- **착지 칸이 주머니면 옮긴다**(`landingPockets.fixLandingPockets`, 마감 `lanes/stages/landing-pockets.ts` order 118): 회귀 ebfe-sl sl1 opus jrpg — 동굴 지하 1층 계단 → 버들 마을 (0,21). 마을 서쪽 가장자리 출구 (0,20) 바로 밑 칸인데 오른쪽·아래가 벽이라 위(출구)로만 나가져 동굴로 되돌아갔다(판정자는 새 게임). 착지 칸에서 걷기(같은 높이 이벤트·밟는 이동 칸은 못 지남)로 닿는 칸이 6칸 이하이고 맵에 더 큰 덩어리가 있으면, 돌아가는 문 곁의 덩어리 칸(없으면 가장 가까운 덩어리 칸)으로 그 칸에 오던 이동을 모두 옮기고 문을 등지게 세운다. 확인: 재구성 판 끝맺음 → (1,20), 실제 걸음 동굴 계단 → 마을 → 오른쪽·아래로 마을 안까지. 다른 판 8개 0건.
- **안내 글을 실제 자리에 맞춘다**(`guideTexts.fixGuideTexts`, 마감 `lanes/stages/guide-texts.ts` order 157): sl1 terra 「용사의 보급품을 어디서 얻는지 안내 없음」 — 목표 「…보급품을 챙긴다 (용사의 보급품)」의 대상은 그림 없는 조사 칸이라 같은 맵 «이름만» 규칙으로는 찾을 수 없었다 → 목표 끝 「(이름)」이 그 맵의 그림 없는 이벤트면 `landmarkWord` 로 「(용사의 보급품: 회복의 샘 남서쪽)」. sl3 opus 「촌장 위치 안내가 실제와 다름」 — 대장장이 대사 「촌장님이 광장에서 널 찾던데」, 촌장은 대장간 남쪽 (19,29) → 대사 속 「<같은 맵 사람>(님)이 <곳 낱말>에서/에」의 곳 낱말이 그 사람 둘레 3칸의 칸 이름표·이벤트 이름에 없으면 말하는 이에서 본 방위(「바로 남쪽에서」)로 바꾼다. 다른 판 7개 0건.
- **재검증(회귀 ebfe-sl 세 판, 저장본 그대로 `finishReplay --followup`)**: `bossDefeatReturns` 만 떼어 같은 입력에 돌리면 sl1 opus 필드 적(도망 가능) 6개가 고치기 전 6개 바뀜 → 뒤 0개(보스 2개만 패배 복귀). 끝맺음 전체에서 필드 적이 바뀌는 것은 `pathBattleBudget`(무리 사본 `troop_path_*`·상징 적 상한 4)의 의도된 조정이고, 끝맺음을 한 번 더 돌리면 전투 이벤트·타일·이벤트 자리가 첫 번째와 바이트 그대로다(넓힌 출구 사본 (0,21)을 `objective-targets` 가 옮겼다 `widen-road-exits` 가 되살리는 알림만 남는다). 실제 걸음(`walkpath`, 출하 플레이어): sl1 opus 동굴 계단 → 전 (0,21)에서 네 방향 제자리 / 후 (1,20) 착지 → (7,20)·(7,22)·(3,22); sl3 opus 대장장이 → 「촌장님이 바로 남쪽에서」, 한 칸 아래 조사 → 촌장 대사; sl1 terra 촌장 → 목표 「(용사의 보급품: 회복의 샘 남서쪽)」, 따라가 (8,6) 조사 → 「보급품을 챙겼다」. `walkpath` 에 `afterFace`/`afterAction`(afterLegs 뒤 보고 조사)을 더했다.
- **조사 안내에 내부 이름을 띄우지 않는다**(`player/objectiveTarget.promptTargetName`): 같은 판 관장(이벤트 이름 없음) 앞 안내가 단상 칸 이름 「Z 조사 · gyd_dais_gr…」였다. 영문·숫자·밑줄 식별자(밑줄 포함)는 이름으로 안 쓰고, 그 페이지 첫 대사 화자(「유림」, 장치면 「새싹 돌 받침」)를 먼저 쓴다.
- **대사의 「▼ 기록」「■ 기록」**: 게임 글이 아니다. 판정 도구(`assistant-whole-game/tools/hplay.mjs` ui())가 대사창 `.dialogue-box` 의 innerText 를 읽어 쪽 표시(`.dialogue-page-cursor` ▼ 다음 쪽 · ■ 끝)와 「기록」 단추(`.dialogue-log-button`) 글이 대사 끝에 붙었다. 도구가 조작 칸을 뺀 사본에서 글을 읽게 고쳤다(저장소 밖, `hplay.mjs.bak-1030` 옛 판). 확인: walkpath `dialogueDump`(창 전체 글과 뺀 글을 같이 파일로).
- **잠기지 않은 출구에 자물쇠 문을 세우지 않는다**(`exitDress.doorPiece`): 손 도트 실내 칩셋(`atlas_biome_interior`)에는 사람이 드나드는 1칸 나무 문 조각이 없어 boss-room r2 새 방의 「→ 지하 던전」 출구가 `locked door`(큰 자물쇠 나무 문)로 섰다. 잠기지 않은 출구는 낱말 「door」 조각(「indoor well」·「trapdoor」·「doormat」 제외) → 같은 1×2 모양의 `iron gate open`(열린 쇠창살 문, 6423·6424) → `locked door` 순으로 고른다. 칩셋에 있는 다른 문 조각: 「둥근 문」(호빗 굴 2×2 장식 걸이)·「둥근 아치 문틀」(칸막이 틈에 거는 3×2) — 벽 발치 출구 모양이 아니다. 새 방 쪽 지하 던전 착지 칸은 문 그림 없는 이동 칸이다(잇기 `linkChild` 의 마지막 갈래).
- 런타임 걸음 `walkpath` 에 `dialogueDump`·`vitals`(파티 HP, `e2eVitals=1` 쿼리를 단다)·`untilField`(Enter 로 넘겨 필드로 돌아올 때까지 + `stateDump` 위치 파일)를 더했다. 전/후 그림: `suite/ledger/evidence/vm7-wayfind/1030-*`.

## 조수 대조 1회차 — 마왕 편의점 거리 (2026-10-30 asst-parity p1-maou-opus·terra)

`assistant-capability genre-run`(실제 입력창 Pi 경로, opus 5.5 medium · gpt-6.1-terra medium)으로 코딩 에이전트판(마왕 편의점 데모 브랜치의 maouKonbini 굽기)과 같은
「일본 상점가 + 편의점 + 원룸」 요청을 돌려 비교했다. 두 판 모두 저장·재로드·lint 0 은 통과했지만 아래 결함이 있었다.

- **「상점가」가 실내로 읽혔다**(`judge/todoChecks.ts` KIND_WORDS): `상점` 이 interior 낱말이라 거리 할 일의 기계 검사가 실내를 찾아 실패했다. interior 는 `상점(?!가)`·`가게(?!\s*거리)`, street 에 상점가·시장·아케이드.
- **문 잇기 도구가 v2 풀에 없었다**(`game.ts` FALLEN_TIERS 일본 거리 묶음): terra 가 `link_jp_city_interior` 를 불러 unknown tool, 둘 다 `create_transfer_pair` 로 손으로 이었다. 일본 거리 낱말이면 `link_jp_city_interior`·`list_map_locations`·`set_map_door`·`add_street_walkers` 를 싣고 카드에 「문마다 link_jp_city_interior」를 적는다.
- **차임을 문 이벤트에 또 넣었다**(`mapDoorTools.doorLine`): 편의점 문은 이미 `chimeSe` 가 켜졌는데 두 모델 모두 `patch_event_page` 로 소리 명령을 넣다가 transfer 를 지웠다. 문 목록 줄에 「입점 차임 이미 켜짐 — 소리 명령을 따로 넣지 않는다」를 붙인다.
- **「자전거 없이」를 빌더가 무시했다**(`builders/jpCity.ts` `jpAvoidProps`): 요청 낱말 중 부정형(없이·빼·말고·no/without)은 소품 낱말에서 빼고 `hints.avoidProps`(bike·vend·car·bench·planter·nobori·cone)를 `compose_jp_city_street` 의 avoidProps 로 넘긴다. opus 는 이걸 돌아가려고 15번쯤 불렀다.
- **행인 검색어 「회사원」「행인」이 0건**(`charsetQuery.ts` SYNONYMS): 회사원·직장인·점원·행인 동의어를 더했다(회사원 → modern3 정장 칩). REFMAP 칩 자동 선택 문제와는 무관하다.
- **`add_street_walkers` 의 {query} 칩이 칩 관문에 거절됐다**(`streetWalkersTool.ts`): query 로 도구가 고른 칩은 `noteToolChosenGraphic` 으로 적어 관문이 면제하고, 같은 맵에서 이미 쓴 칩을 피해(avoidKeys·seed) 행인끼리 같은 칩이 되지 않게 한다.
- 남은 것: 편의점 점원이 마법 상점 직원 칩(terra), 기본 타이틀·판타지 오프닝을 그대로 둠(둘 다), 요청 없이 주인공 외형·시작 장비를 바꿈(둘 다), `patch_event_page` 의 「transfer 빠짐」 경고가 door:true 추가에도 뜨는지 확인.
- 증거: http://mdc-server:18301/assistant-parity.html

## 조수 대조 2회차 — 밤 숲 어귀 들개 추격 (2026-10-31 asst-parity p2-chase-opus·terra)

폴른 스타 2막 B5(숲 어귀 굶은 들개, `place_field_enemy` chase·cone·checkpointOnEntry)와 같은 장면을 실제 입력창으로 요청했다.
두 모델 모두 `author_forest_route` → `upsert_enemy`/`upsert_troop` → `place_field_enemy{behavior:'chase', vision:'cone', checkpointOnEntry}` → `set_encounter_table{encounterRate:0}` 로 맞게 골랐다(opus 10분·호출 45·실패 2, terra 4.5분·호출 26·실패 2).

- **「무작위 조우는 없어」를 조우 요청으로 읽었다**(`combatChecks.asksForEncounters`·`withoutNegatedEncounters`): 끝맺음 검사가 「요청에 무작위 조우가 있는데 조우표가 안 바뀌었다」를 두 판 모두에 띄웠다. 같은 절에서 부정(없어·없이·빼·말고·끄·금지·no/without)이 뒤따르는 조우 낱말은 지우고 본다. `withEncountersOnlyWhenAsked`·조우 켬 검사·조우 요청 검사가 같은 함수를 쓴다.
- **「밤의 숲길」이 거의 대낮**(`forestRouteTool` MOODS): 두 모델 모두 `moods:['dark']` 를 줬는데 dark 가 ambient 0.3(dim 0.55 보다 밝음)이었다. dim 0.3 · dark 0.55 · 새 `night` 0.62 남색(폴른 스타 2막 밤 맵 값) · darkfog 0.55 로 고쳤다. 영어 도구 설명에 「밤 숲은 night」.
- **마을 비평가가 숲길 특징을 마을의 major 로 잡았다**(`verbs.see`·`critic.critique`): terra 판 마을 비평이 「어둡고 구불구불한 숲길이 안 보인다」를 세 번 내 고치기 항목이 막힘으로 끝났다. 비평가에게 프로젝트의 다른 맵 이름(최대 8)을 주고, 요청이 장소를 여럿 말하면 이 맵이 맡은 장소만 보라고 적는다.
- 남은 것: 밤 숲 전투 배경은 두 판 모두 적 그룹 `previewBackgroundResourceId` 숲 + 밤 겹으로 맞음. 회복 수단(여관 주인·쉼터)을 요청 없이 더함(끝맺음 no-healing 관문 때문 — 의도된 동작).

## 조수 대조 1회차 다시 재기 — 마왕 편의점 거리 (2026-10-31 asst-parity p1b-maou-opus, #4015·#4023 뒤)

Opus 다시 재기: 호출 68 → 31, 실패 11 → 4, 14분 → 6분. `link_jp_city_interior`·`hints.avoidProps`·`add_street_walkers{query}` 를 바로 썼다. 남은 결함과 고친 것:

- **「점장 NPC」 대사 검사 실패**(`todo/names.normName`): 할 일 이름 「점장 NPC」가 이벤트 「점장」과 맞지 않았다. NPC·엔피씨는 종류 표시라 이름 비교에서 뺀다.
- **현대 거리 첫 사람이 판타지 RTP 칩**(`people.pickPersonGraphic`): 점장이 얼굴 짝이 있는 RTP 주민 칩으로 뽑혔고(맵 화풍 벌점 45 < 얼굴 없음 벌점 70), 첫 사람 칩이라 사람 칩 잠금이 RTP 로 걸려 뒤이은 행인 「여학생」 검색이 0개가 됐다. 맵 화풍 벌점을 120 으로 올렸다. 오류 글의 「장르 잠금 중이라 … 몬스터 수집 캐릭터 칩」 문구는 사람 칩 잠금에도 같이 뜬다(문구는 아직 그대로).
- **「주부」 칩 0개**(`charsetQuery` SYNONYMS): 아주머니·주부·housewife 를 아줌마 줄에 더했다.
- **자전거가 슈퍼마켓 그림에 박혀 남았다**(`jpCityStreetComposer` LANDMARK_BAKED_PROPS): avoidProps 는 따로 찍는 소품만 뺀다. bike 를 빼 달라면 자전거 줄이 그려진 슈퍼마켓 완성 건물을 고르지 않는다(씨앗 40개: 기본 3번 → 0번).
- 촬영 도구(`sceneFilm.mjs`)가 오프닝 안내 「Esc · 탭 건너뛰기」를 못 알아봐 오프닝 중에 걸음을 보냈다 — 정규식을 넓혔다.

## 조수 대조 4회차 — 오류 글과 일본 실내 가구 빼기 (2026-10-31 asst-parity 4)

- **그림 검색 실패 글이 사람 칩 잠금을 장르 잠금으로만 설명했다**(`eventCompile.resolveGraphicQuery`): 처음 놓은 사람 칩 계열로 정해지는 사람 칩 잠금도 같은 거름이라 글이 둘을 같이 말한다.
- **일본 실내에서 `move_object` 가 「위층·딸린 맵」으로 거절했다**(`verbs.moveObject`): jp-city 빌더의 기록 인자는 예제 구성(program)이라 가구 목록이 없고 mapId 도 없어 엉뚱한 거절 글로 빠졌다. jp-city 기록은 인자로 다시 짓지 않고 그림 칸 그대로 옮기기·빼기(`tileMoveObjects`)로 간다. 마왕 편의점 Opus 판에서 dress_room 이 더 놓은 계산대 둘을 빼려다 막혔다.
- **`set_start_position` 이 막힌 칸만 알렸다**(`mapTools`): 4칸 안의 가장 가까운 걸을 수 있는 칸을 같이 알려 준다(모델이 칸을 짐작해 다시 부르던 왕복).

## 조수 대조 5회차 — 칩 관문 읽기와 장르 기본값 부작용 (2026-10-31 asst-parity p1d-maou-terra)

terra 마왕 편의점 다시 재기: 4 → 7점, 호출 46 → 43, 실패 3 → 1. 남은 실패 하나와 두 모델 공통의 거짓 「남은 문제」를 고쳤다.

- **방금 본 칩을 칩 관문이 「안 봤다」고 되돌렸다**(`piAgent/charsetSelectionGate.payload`): openai-completions 는 도구 결과의 글 조각을 줄바꿈으로 이어 한 tool 메시지로 보내고, v2 문맥 정리는 마지막 도구 결과 끝에 상태 카드를 붙인다. 관문은 tool 메시지 전체를 JSON 하나로 읽으려다 실패해 그 검색 결과와 칩 그림이 모델에 갔다는 것을 세지 못했다(list_npc_graphics 「회사원」 → add_street_walkers 가 그 칩으로 거절). `JSON.stringify` 결과에는 줄바꿈이 없으므로 `{` 로 시작하는 줄을 따로 읽는다. 옛 코드는 같은 시험 입력에서 받은 칩 0개, 새 코드는 1개.
- **장르 기본값을 「요청 없는 주인공 변경」으로 경고했다**(`gameChecks.unaskedChanges`): 현대 장소를 처음 지을 때 `genreDefaults` 가 주인공을 현대 칩·짝 얼굴로 갈아입히고, 전투 없는 게임이면 공장 기본 장비를 뺀다. 이 경고 줄의 면제가 `initialEquipment`·`battleCharacterResourceId` 를 몰라 「되돌려라」가 떴고, Opus·terra 둘 다 그 할 일을 「원래 값을 몰라 못 되돌린다」로 막고 사용자에게 문제라고 보고했다. 공장 기본 장비만 뺀 것(`onlyFactoryGearRemoved`, 전투 없음)과 배틀러 칩도 면제한다.

## 조수 대조 6회차 — 안 보이는 필드 적과 이른 막힘 (2026-10-31 asst-parity p2b-chase-terra·p3-hunter-terra)

- **GPT 계열이 graphic 의 모든 칸을 빈 값으로 채워 필드 적이 투명하게 저장됐다**(`eventCompile.compactGraphicSpec`·`graphicSpecArg`): terra 숲 추격의 `place_field_enemy` 가 `graphic:{selectionId:"", query:"wolf", textureKey:"", characterIndex:0, transparent:false}` 를 보냈다. 인자 정리 훅이 빈 문자열만 걷어 내 `transparent:false` 가 남았고, `resolveGraphic` 은 `"transparent" in spec` 만 보고 투명 이벤트를 만들었다(들개 무리가 숲에서 안 보였다). 이제 빈 칸·`transparent:false`·시트 없는 `characterIndex` 를 먼저 걷어 내고, 빈 칸뿐이면 「graphic 생략」과 같다. `place_field_enemy` 는 `query` 만 남은 그림이면 전투 그림(대응 걷기 칩 또는 생성 몬스터 도트)을 따르고, 그래도 투명이면 `field-enemy-invisible` 로 거절한다. terra 판의 정확한 인자를 그 판 저장본에 다시 돌리면 `generated-enemy-wolf-grey` 도트가 선다.
- **아무 거절도 없이 할 일을 막힘으로 닫았다**(`loop/todoTools` todo block): terra 사냥꾼 계약은 6.6분·호출 22번에 할 일 7개를 막힘으로 닫았다 — 시작 자리는 `set_start_position` 을 한 번도 부르지 않았고, 단서 집계·일지는 플래그 하나만 선언했다. 같은 장면을 Opus 는 `set_start_position`·`stamp_object`+조사 이벤트·조건 페이지·공통 이벤트로 다 지었다. 이제 그 항목에 거절된 호출이 없으면(`attempts 0`, 최근 쓰기 실패 없음) 첫 막힘을 한 번 되돌리고 그 항목의 다음 호출과 흔한 동사를 영어로 준다. 두 번째 막힘은 받는다(`blockBounced` 한 번).
- **따옴표로 준 대사를 「인물 있음」으로만 확인했다**(`loop/requestSkeleton`): 같은 판에서 terra 는 뱃사공·어부의 아내를 `person` 확인으로만 적어, 단서 대사 없이(「늪물은 믿을 게 못 되오.」) ✓ 로 닫혔다. 요청 뼈대가 `X는 "…"고 말해`·`X를 조사하면 "…"`·`X가 있고, 조사하면 「…」` 를 읽어 `talk{who, says:<앞 두 낱말>}` 요소로 덧붙이고, 모델 항목이 `says` 없는 `talk` 이면 덮은 것으로 치지 않는다. 제목·이름·문구 같은 낱말 뒤의 인용은 대사로 보지 않는다.

## 조수 대조 7회차 — Argon 2차 모델·지어낸 전투 배경 id (2026-10-31 asst-parity p2a-chase-argon)

GPT 할당량이 없어 2차 모델을 Gemini 4 Argon(`openai-compat:proxy8318` · `gemini-4-argon-high`, 그림을 받는 판)으로 바꿨다. 숲 추격 Argon 1회차 6점(Opus 8).

- **todo 를 op 없이 불렀다**(`loop/todoTools`): Argon 은 `{list:[…]}`·`{task:"forest_path"}` 만 보내 스키마 거절이 두 번 났다. op 는 이제 필수가 아니고 다른 칸에서 짐작한다(list → init, items → init/append, task+reason → block, task → done, 나머지 view). 결과 글 앞에 영어로 「op 가 없어 X 로 처리했다 — 매번 op 를 보내라」를 붙인다.
- **전투 배경 id 를 지어냈다**(`battleSceneryCatalog.unknownSceneryIdMessage`, upsert_troop·set_map_properties): 숲 추격 Opus 판은 `battle-scenery-forest-night` 을 찾느라 list_resources 를 8번 부르고 그 없는 id 를 저장했다. Argon 은 낮 숲 배경 그대로 두고 「밤 숲으로 했다」고 보고했다. 측면 전투 배경 id 는 바이옴 다섯뿐이고 밤·안개는 트룹의 `backdropLayers`(preset night·fog…)다. 도구 설명(`BATTLE_BACKDROP_ID_HINT`)에 그 말을 영어로 더하고, 목록에 없는 `battle-scenery-*` id 는 바이옴 id + `backdropLayers` 예시와 함께 거절한다.
- **한국어 물건 낱말 검색이 0건이면 그대로 0건이었다**(`spatialTools` list_spatial_designs): terra 는 「시체」 0건을 보고 공방 그리기 카드만 올린 뒤 막혔다(Opus 는 「관」으로 `coffin open` 을 찾아 그 안에 시체를 두었다). 0건이면 작은 대응표(`OBJECT_QUERY_ALIASES`: 시체→coffin·grave, 게시판→notice board·board·sign, 횃불→torch·brazier …)로 한 번 더 찾고, 그래도 0건이면 「키트 이름은 대개 영어 — 영어 낱말이나 대신 설 물건으로」를 영어로 붙인다.

## 조수 대조 8회차 — 빈 검토 바퀴·모양 오류 칸 설명·요청 대사 지키기 (2026-10-31 asst-parity p4-cell-opus)

폴른 스타 2막 B1(지하 감방의 납작빵 → 막사 순찰 → 밤 광장)을 Opus 로 다시 지었다. 132호출 중 18개 실패, 45분.

- **빈 패치 review_layout 도 다시 깔았다**(`verbs.ts reviewLayout`): 「고칠 것 없음」(빈 patch)인데 edit_place 로 다시 지어, 다시 지은 배치가 더 나쁘다며 되돌리고 ok:false 를 냈다(세 번). 빈 패치는 이제 다시 깔지 않고 칸 배치 선언 위치의 `reviews:N` 태그와 장소 기록의 `hints.layoutReviews` 만 올린다(할 일 `layout_review` 검사가 그 태그를 읽는다).
- **모양 오류에 그 칸의 모양을 첫 번부터 준다**(`argRepair.wrongTypeFieldHint`, 실행기 `withArgRepair`): set_scene_mood 에 `lighting:"night"` 를 세 번 보냈고, 세 번째에야 받은 최소 예시도 필수 칸(mapId)뿐이었다. 「expected object/array, received …」 오류면 그 칸의 스키마 설명(모양이 적혀 있다)을 영어 안내와 함께 붙인다. set_scene_mood 의 lighting 설명에도 「낱말이 아니라 객체 — 밤은 {ambient, color, sources}」 를 영어로 더했다.
- **윤문이 사용자가 따옴표로 준 대사를 바꿨다**(`dialoguePolishHook.runWrittenDialogueLines(…, request)`): 요청의 「카엘, 이 빵… 무게가 이상해.」 가 윤문 뒤 「들어 보니까 이상해」 가 됐다. 요청 글의 따옴표 대사(4글자 이상, 띄어쓰기·부호 무시)를 담은 줄은 윤문 대상에서 뺀다.
- **닫힌 감방을 「벽 틈 우회」로 막았다**(`puzzleChecks.lockBypasses`): 잠긴 쇠살문 양쪽이 «어느 앵커에서든» 닿으면 우회로 봤다. 시작 칸은 감방 안, 막사에서 돌계단으로 돌아오는 착지는 복도라 벽이 닫혔는데도 양쪽이 닿아 보였고, 조수는 없는 틈을 메우려 fill_region 참고문서 읽기 관문(158건)에 막혀 10분을 쓰고 「우회로가 남았다」고 보고했다. 이제 문 칸을 막고 한쪽 이웃에서 걸어 다른 쪽에 닿을 때만 우회다.

## 값싼 모델(Flash·DeepSeek·Argon) 자물쇠 대조 — 인자 모양·거짓 끝·호출 기록 (2026-11-01)

같은 서재 체크포인트에 자물쇠 요청 하나(단서 셋·4자리·3번째 오답 힌트)를 모델별로 보내 출하 플레이어로 끝까지 걸어 봤다(`scripts/qa/script-ab/walk.mjs`, 10검사).
수리 전 Opus·Haiku 10/10, DeepSeek 7/10, Flash 3/10. Flash 는 도구 23번 중 14번이 인자 검증 실패였고 할 일 5개를 저장 없이 done 했다.

- **인자 맞추기 `src/ai/piAgent/argCoerce.ts`**(실행기 `withArgRepair` 가 검증 전에 부른다): 스키마가 답을 하나로 정할 때만 고치고 고친 것을
  영어 `[Fixed call: …]` 로 결과 앞에 붙인다. 다른 이름(`text`→`content`·`action`→`kind`·`meaning`→`description`), 열거값 하나 → 객체(`check:"talk"`→`{kind:"talk"}`),
  낱값 → 목록, 숫자 글 ↔ 숫자, **RPG Maker MV 습관**(trigger 0~4·priority 0~2·direction 2/4/6/8·페이지 조건 `switch1Valid`·`list:[{code,…}]` 명령 코드)을
  우리 모양으로. MV `list` 는 아는 코드(101/401 글·121 스위치·122 변수·103 숫자 입력·111/411/412 분기·201 이동·230 대기·108 주석)만 바꾸고,
  모르는 코드(355 스크립트 등)가 있으면 실행하지 않고 영어로 commands 모양과 author_puzzle_chain 을 알려 준다 — 전에는 `list` 가 검증을 지나 조용히 버려져 명령 없는 이벤트가 저장됐다.
  도구별 이름표 채우기는 `declare_story_flag` 의 id·kind 하나뿐이다(이름표라 어떤 값이든 동작이 같다).
- **upsert_event id 없음**(`argGuard` `event-new-id`): 같은 이름 이벤트가 그 맵에 하나면 그 id, 없고 좌표가 있으면 새 id.
- **쓰기 요청 판정**(`isWriteRequest`): 「…「아직 아무 단서도 없다」고 **알려 줘**」를 질문으로 읽어 요청 뼈대·첫 쓰기 관문이 모든 모델에서 꺼져 있었다. 「넣어 줘·만들어…」가 있으면 쓰기다.
- **번호 자물쇠 확인 `code_lock`**(`judge/todoChecks.ts`): 살아 있는 이벤트가 숫자를 받고(inputNumber) 그 변수 == 정답 분기가 무엇을 열고(스위치·이동·엔딩),
  hintAfter 면 틀린 횟수(+1)와 그 횟수에 힌트 대사가 있어야 ✓. 요청 뼈대가 「비밀번호 NNNN」에서 뽑아 덧붙인다 — Flash 가 할 일을 «목표 줄» 확인으로 적어 자물쇠 없이 ✓ 로 닫던 구멍.
  다음 호출 제안은 `author_puzzle_chain` 한 번(단서 → `role:"ending"|"code"` + `needsAny`·`hintAfter`·`hintLines`).
- **author_puzzle_chain**: `needsAny`(단서 중 하나라도 봤으면 시도, 없으면 lockedLines), `hintAfter`+`hintLines`(틀린 횟수 변수를 세어 그 횟수부터 힌트), 스키마에 `ending` 역할·`endingId` 를 드러냈다.
- **저장 없는 done 거절**(`todoTools` done): 기계 확인 없는 항목은 지난 done 뒤로 성공한 쓰기가 없고 (그사이 쓰기가 거절됐거나 이 판 성공 쓰기가 0) 이면 받지 않는다.
- **사슬 고리가 기존 물건을 쓴다**(`puzzle.ts`): 찾는 차례 eventId → name → 단서 이름·첫 줄에 든 기존 이벤트 이름(하나뿐일 때) → at 칸.
  지어 낸 eventId(「desk_clue」)는 그 맵 이벤트 목록(id·이름·칸)을 영어로 돌려주고, at 칸이 같은 사슬 앞 고리가 쓴 이벤트면 거절한다 —
  Flash 가 이름 없이 칸만 짐작해 「책상」「액자」「화분」 옆 빈 칸에 새 이벤트를 세우고, 자물쇠 고리를 「액자」 위에 덮어 단서 글을 지웠다(r4).
- **`code_lock.on`**: 요청이 「「자물쇠」를 조사하면 … 입력」처럼 자리를 말하면 뼈대가 그 이름을 넣고, 번호 입력이 다른 이벤트에 붙으면 ✗.
  요청 뼈대는 낫표 이름 물건 글(「「액자」 뒤에서는 「_ 2 _ _」」)을 그 물건의 talk 확인으로 뽑고(전에는 화자 「뒤에서」·「밑에서」), 글자 없는 번호 조각은 통째로 확인한다.
- **도구 없이 끝난 쓰기 요청**(`assistantV2Runtime` afterMain): 할 일 목록이 끝내 안 생겼으면(첫 답에 todo 호출을 ```tool_call``` 글로 «써» 놓고 멈춘 Flash r5) 실제 todo 호출을 두 번까지 다시 요구한다.
- **정답이 정말 여나**(`code_lock`): 정답 갈래에 이동·엔딩이 있거나, 켠 스위치를 조건으로 읽는 페이지·분기가 이동·엔딩을 할 때만 «열림»(두 단계까지).
  DeepSeek r6 은 정답에 스위치만 켜고 그 스위치로 «문이 조금 열렸다» 글만 보여 문은 잠긴 채 ✓ 였다.
- **사슬 엔딩 id**: ending 고리에 endingId 가 없거나 아직 없는 id 면 사슬이 그 id(없으면 `ending_<사슬>`)로 엔딩을 만든다 — 전에는 사슬 전체가 거절되거나 무결성 검사에 걸렸다.
- **이름 있는 물건에 말 걸기 장면**(`events.ts`): `add_event({kind:"talk", where:"책상"})` 의 where 가 그 맵 이벤트 이름 하나와 같으면 그 이벤트에 붙인다(전에는 «자리 낱말을 몰라» 시작 근처 빈 칸).
- **fork 갈래 다른 이름**(`argCoerce` forkBranches): 명령 목록은 스키마가 느슨해 `otherwiseBranch`·`elseBranch` 같은 칸이 검증을 지나 실행기에서 말없이 버려졌다 — fork 면 then/else 로 옮기고 Fixed call 로 알린다. 안쪽 객체에만 있는 필수 칸(`event.mapId`)은 맨 위로 올린다.
- 요청 뼈대는 번호 자물쇠 항목을 맨 앞에, 엔딩을 자물쇠 뒤에 둔다(엔딩부터 지으면 add_ending_scene 이 «자물쇠에 말 걸면 엔딩»을 만들어 번호가 필요 없어졌다). 실내 닿기 검사는 못 닿는 칸 좌표를 적는다(DeepSeek 이 칸마다 run_scene_test 28번으로 찾았다). 호출 기록에 tool_choice 를 남긴다.
- **할 일이 열려 있는 동안 도구 강제**(`env.keepToolsOn` → 실행기 `getToolChoice` "required"): 재주입에 한 번만 강제하면 Flash 는 하나 부르고 바로 글로 멈춰
  «진척 없음 2번» 으로 고리가 멈췄다(r6). 쓰기 요청에서 열린 항목이 있고 **모델이 한 번이라도 글로 멈춘 뒤에만** 매 호출 강제하고, 항목이 하나도 닫히지 않은 채 12번이면 풀어 고리가 판정한다. Anthropic 확장 생각 호출에는 걸지 않는다.
  강제한 호출의 지연 중앙값이 강제 안 한 호출의 2.5배를 넘으면 그 실행에서는 강제를 끈다(`v2.keep_tools.off`) — inferhub DeepSeek 은 tool_choice 를 주면 호출당 5초 → 25~40초로 느려져 r8 에서 10분 안에 단서 하나만 지었다.
- **이름 이벤트를 안 바꾼 done 거절**(`todoTools` done): 확인 없는 항목의 글이 맵 이벤트 이름(「책상 단서」)을 말하는데 이번 실행에서 그 이벤트가 안 바뀌었으면 받지 않는다 —
  Argon 이 단서 쓰기 3번이 거절된 뒤 깃발 선언 하나로 t1·t2·t3 를 연달아 done 했다. todo 항목의 짧은 표기 `{talk:"책상"}` 은 `check:{kind:"talk", who}` 로, upsert_event 의 `eventId` 는 `id` 로, 대사 명령 `showText`/`message` 는 `text`+`body` 로 고친다.
- **사슬 인자 너그럽게**(`puzzle.ts`·`argCoerce` author_puzzle_chain, r8~r9): 고리 `role:"lock"`(keypad·password…)은 엔딩을 부르면 `ending`, 아니면 `code` 로 고친다.
  `reward.ending{id,name,epilogue}` 는 endingId·성공 대사로, `needsAll` 은 페이지 조건(전부)으로 받는다. 자리 없는 고리가 하나뿐이면 사슬 맨 위 `eventId`·`at`·`name` 을 그 자리로 쓰고,
  그것도 없으면 번호 고리는 이름에 자물쇠·금고·lock 이 든 이벤트(하나뿐일 때)에 붙인다 — Flash r8 은 자리를 맨 위에 세 번 바꿔 주고 다 거절돼 자물쇠가 끝내 없었다.
  단서 `learn` 이 없으면 고리·이벤트 이름으로 달고, 뒤 고리의 `needs` 는 앞 고리의 learn·이름·이벤트 이름, 또는 **앞서 따로 지은 사슬이 선언하고 실제로 켜는 깃발**(「…「이름」…」)·그 이름 이벤트가 켜는 스위치로도 찾는다(DeepSeek r9 은 단서를 사슬 하나씩 지어 자물쇠 사슬이 거절됐다).
  번호 고리의 `lines` 는 입력 전 안내다 — 성공 글(풀렸다·맞물린다·철컥)만 있고 reward.lines 가 비면 성공 대사로 옮긴다(r9 DeepSeek: 「다이얼이 맞물린다」가 번호 입력 전에 나왔다). `declare_story_flag` 의 description 이 없으면 id 로 채운다.
  r10 뒤: role 없는 고리는 칸으로 채우고(code → code/ending, learn·lines → clue, reward.item → pickup), `needAny`·`need` 오타와 `reward.endingId` 를 고친다.
  조건 없는 단서 고리는 앞으로 모으고(Flash 가 자물쇠를 첫 고리로 줬다), **조건이 하나도 없는 번호 고리는 같은 사슬 단서 중 하나를 본 뒤에만 시도**한다 —
  r10 Flash 는 `needAny` 오타로 조건이 빠져 단서 전에도 번호를 받았고 「아직 아무 단서도 없다」가 안 나왔으며 틀린 횟수가 하나 밀렸다.
  조각 단서(「7 _ 9 _」「_ 2 _ _」「_ _ _ 4」)를 자리별로 겹쳐 답이 되면 «답이 단서에 없다» 경고를 내지 않는다(맞는 단서를 고쳐 쓰게 만들었다).
  `patch_event_page` 에서 `set` 없이 맨 위에 둔 페이지 칸(commands·trigger…)은 set 으로 감싸고, todo done/block 의 `item`·`id` 는 `task` 로 고친다.
- **r11 에서 본 새 실패 모양**(r12 수리): MV 코드 `commands`(101/401…)는 스키마가 느슨한 자리(patch_event_page 의 `set`, upsert_event 의 `pages`)까지 어디서든 우리 명령으로 바꾼다.
  기존 이벤트에 **페이지 수가 같은** pages 를 통째로 다시 보낸 upsert_event 는 페이지마다 바뀐 `commands` 만 적용하고 나머지 칸(그림·조건·트리거)은 둔다(`assistantRewriteGuard`) —
  Flash 는 단서 대사 하나를 고치려고 MV 모양 페이지를 세 번 보냈고 세 번 다 거절돼(한국어 문구) 자물쇠가 끝내 없었다. 페이지 수가 다르면 영어로 거절한다.
  MV 명령 이름(`controlSelfSwitch`·`controlSwitches`·`controlVariables`·`showChoices`)은 `eventCompile` 별칭으로, todo 항목의 `machineCheck` 는 `check` 로, 사슬 `name` 이 없으면 마지막 고리 이름으로 채운다.
- **할 일은 기계 확인 있는 항목부터 올린다**(`todoStore.promote/next`): DeepSeek 이 스스로 적은 확인 없는 「서재 확인」「물건을 보이게 배치」가 맨 앞이라 10분 내내 가구만 찍고(82번 호출) 단서·자물쇠를 하나도 못 지었다. 확인 없는 항목은 확인 있는 항목이 다 끝난 뒤에 올라온다.
- **모델 호출 기록 `OPRN_CALL_LOG=<jsonl>`**(`piAgentRuntime` callLog): 호출마다 보낸 글자 수(지시문·도구 목록·대화)·받은 글자 수(글·생각·도구 인자)·걸린 시간·제공자 사용량.
  8318 중계기는 스트림에 사용량을 싣지 않고(비스트림은 prompt_tokens 1) — 토큰은 이 기록의 글자 수를 DeepSeek 실측(inferhub 는 사용량을 준다)으로 보정해 추정한다(입력 약 3.0자/토큰).
- 비용 주의: Claude Code 의 `total_cost_usd` 는 claude-haiku-5-5 를 Opus 단가로 매긴다(실측 $2.28 = 같은 토큰 × Opus 정가). Haiku 는 토큰 × 공개 정가($0.10/$0.50)로 센다.
- 결과 페이지 `~/claude-viz/cheap-model-check.html`.

## 게임마다 한 가지 모습 — 같은 종류의 다른 그림을 게임 열쇠로 고른다 (2026-11-12)

오너: «근데 보고있으면 모든 게임을 비슷하게 생성하니 동일 카테고리의 오브젝트들을 다양하게 생성하는 게 좀 필요할듯. 버들항부터 해봐».

**잰 것(모델 없음, `bun scripts/content/beodeul-variety/measure.mts --out <json> <판 폴더…>`)**: 맵의 칸에서 소품 킷의 칸 행렬을 찾아 «어느 그림이 몇 번 놓였나» 를 센다. 종류 = 킷 이름의 끝 낱말(이름 찾기 `existingMatches` 가 묶는 것과 같은 묶음 — 낱말 목록이 아니다).
저장된 조수 게임 11편: 마을·들 기물 46종류 · 놓임 2,483 · 놓임 가중 top-1 몫 51% · **게임 사이 같은 그림 90%**(던전 기물 97%). 우물·벤치·이정표·제단·모닥불·화로는 그림이 한 장이라 100%.
고르는 곳을 따라가 보면(`beodeulVillage.ts` THEMES 목록 · `authorBeodeulTown.ts` PARK_PROPS · v2 `deadEndRoads.ts` SIGN · `story/stepArt.ts` ALTAR · `draw_object` 의 첫 일치) 고정 id 이거나, 씨앗으로 고르더라도 **그 종류의 그림이 하나뿐**이었다. 같은 마을 요청을 게임 여섯으로 지으면 여섯 장이 화소까지 같았다.

**규칙**
- 킷은 `ai.variantOf`(원본 킷 id)로 «같은 종류의 다른 그림» 임을 밝힌다. 변형은 원본과 칸 크기·막힌 칸이 같고 원본이 비운 칸에 그림을 두지 않는다(버들항 굽기가 맞춰 본다, `openwiki/beodeul-city.md` 「기물 종류별 변형」).
- 고르는 자리는 **킷 칸을 맵에 쓰는 네 곳**이다 — `lookKit(tileset, kit)`(`src/project/kitLook.ts`): 놓기 도구 둘 `stamp_object`(`resolveObject`) · `stamp_tileset_object`(`findObject` 뒤), 버들항 던전 구성기의 기물 놓기 `put()`(`dungeonKit/beodeul/compose.ts`), 들길 실행기의 직접 찍기 `stampKitDirectSteps`(`stampPlaceRunner.ts`). 마을 구성기·v2 빌더·`place_object`·이름으로 찾은 기물(«우물»)은 앞의 둘을 지난다. 빌더 쪽 id 목록은 고치지 않았다.
  뒤의 둘은 명세 은행이 찾았다: 놓기 도구 둘만 걸었을 때 화로 19곳·모닥불 7곳·제단 4곳이 게임마다 여전히 같은 그림이었다(칸을 직접 쓰는 길). 킷을 직접 쓰는 길을 새로 만들면 `lookKit` 을 지나게 한다 — 안 그러면 그 길의 기물만 모든 게임이 같다.
- 열쇠 = 요청의 `projectKey`(v2 `placeVariety` 가 이미 쓰는 그 게임 열쇠). `piAgentRuntime` 이 `ToolContext.lookKey` 로 싣고, 실행기(`toolRunner.withCharsetCatalog`)가 도구 실행 구간 동안 `withKitLook` 으로 켠다(`withMonsterTurn` 과 같은 방식 — `run(draft,args)` 는 ctx 를 못 받는다). **조수 실행(`assistantRun`)만** 켠다: 사람 편집·열쇠 없는 스크립트는 고른 킷 그대로다.
- 고르기 = `lookHash("look|<열쇠>|<원본 id>") % [원본, …변형]`. 한 게임 안에서는 어느 맵에서나 같은 그림(그 게임의 우물), 게임이 다르면 갈린다. 종류마다 따로 갈린다(FNV 끝에 섞기를 더했다 — 없으면 변형 수가 같은 종류들이 같은 순번으로 묶였다).
- 변형 id 를 직접 댄 요청은 바꾸지 않는다. 변형이 없는 킷은 그대로다 — 변형을 구운 칩셋(버들항, 2026-11-13 부터 desert_east)에서만 달라진다.
- **테마 세계 구성기는 이 네 곳을 지나지 않는다**(키트 칸을 맵에 직접 쓴다). 그 세계에 변형을 구우면 구성기 사전에서 골라야 한다 — 사막은 `desertPaletteFromTileset(def, pieces, key = activeKitLook())` 가 원본 id 로 물은 키트·바닥 재질을 그 게임 것으로 돌려준다(`openwiki/desert-east.md` 「구성기가 게임 열쇠로 고른다」).
- 함께 바뀌어야 하는 가족(이어 붙는 벽면 ↔ 창 난 벽면)은 변형에 `ai.lookWith`(으뜸 원본 id)를 단다 — `lookKit` 이 으뜸의 이름으로 뽑아 한 게임에서 같은 순번이 된다(변형 수가 으뜸과 같아야 한다, 굽기가 맞춘다).
- 이름 찾기: `existingMatches` 는 원본이 같거나 더 잘 맞으면 그 변형 줄을 뺀다 — «우물» 은 원본 킷을 이르고(놓을 때 그 게임의 그림이 된다), 변형만의 낱말(«펌프», «돌 벤치»)은 그 변형을 이른다.
- **프롬프트·도구 설명은 바뀌지 않았다**(골든 같음, 프롬프트 예산 그대로). 모델은 여전히 원본 id 를 쓴다. `stamp_tileset_object` 결과의 `objectId` 가 실제로 찍힌 킷이다. 기물 목록 도구(`list_tileset_objects`)에는 변형 킷이 따로 보인다 — 특정 그림이 꼭 필요하면 그 id 를 직접 댄다.

**증거(모델 없음)**
- 여섯 게임: `bun scripts/content/beodeul-variety/sixSeeds.mts <폴더> --tag after --theme river|coast` — 같은 마을 요청(같은 장소 씨앗)을 프로젝트 열쇠 여섯으로 진짜 빌더(`builderFor(spec).build` → `author_beodeul_town`)로 짓는다.
  강가 42×42: 바닥 해시 1bb9da4a · 통행 격자 3110e0bc(걷는 칸 971) · 닿는 칸 926 이 **여섯 모두 같고** 위층 그림만 여섯이 다르다. 포구 84×38: 바닥 f7745e7e · 통행 353538b5(1,434) · 닿는 칸 1,334 같음 · 위층 여섯이 다름.
  `--no-look`(열쇠 없음)은 여섯 장이 같은 그림이고, 고치기 전 main 의 그림과 화소까지 같다.
  던전(`--theme temple|cave`)은 게임 열쇠로 이미 방 배치가 달라지므로 같은 게임을 끔/켬으로 견준다: 신전 여섯·동굴 여섯 모두 바닥·통행 격자·닿는 칸이 같고 제단·화로·모닥불 그림만 바뀐다(신전 보스 방의 흰 제단이 게임마다 나무 제사상·이끼 자연석·검은 돌).
- 시험 `test/kitLook.test.ts`(시험이 만든 원본·변형 킷으로: 같은 게임 같은 그림 · 게임마다 갈림 · 종류마다 따로 · 직접 댄 변형·사람 편집·열쇠 없는 실행은 그대로 · 두 놓기 도구 · 통행 같음).
- 명세 은행 `ab`(기준 origin/main): 게임 49(게임 10 + 장소 39), 두 번. ① 놓기 도구 둘만 건 나무(a@6bd64f8857 → b@f0640060df, 같은 기준): **«나빠진 칸 없음»** — 모든 칸이 전/후 같다. ② 네 곳을 다 건 나무(a@1991cb26d9 → b@4dd54d90d6): 도는 사이 main 이 여섯 커밋 앞서 가 a 쪽만 그것을 가졌다. 나빠진 줄 2개가 모두 fun-w1(할 일 끝 20/27 → 19/27 · 끝맺음 관문이 짚은 문제 30 → 31)인데, 게임별로 맞춰 보면 이 브랜치는 두 번 모두 19/27 · 31 로 옛 main 과 같고 **새 main 쪽만 20/27 · 30 으로 바뀌었다**(#4656 앞의 길 안내 수리가 b 에 없었다 — 이 변경 탓이 아니다). 이 변경으로 움직인 칸은 «저장본과 타일이 같은 맵» 20 → 16 하나: jrpg-w2·jrpg-x1 의 숲·동굴·신전이 이제 변형 기물을 찍는다(뜻한 바). 맵 그림 104장 가운데 버들항 22장이 1~61칸 다르다(소품 그림만 — 시장 마을·왕궁·신전 보스 방을 나란히 놓고 봤다), 나머지 다른 3장은 fun-w1 의 스팀펑크 지붕(main 의 변경). 은행의 버들항 맵 22장에서 마을·들 기물은 게임 사이 같은 그림 84% → 71%, 놓임 가중 top-1 49% → 46%(놓임 1,653 그대로) · 모닥불 7곳은 그림 1 → 3장, 제단 4곳은 1 → 2장. 수치는 화면 미검증 칸이다.
- 골든: «같다 (157 요청)»(기준 origin/main 6bd64f8857) · 범위 tsc `new 0`.

**하지 않은 것 / 남은 것**: v2 `place_object` 요약 글은 원본 id 를 말한다(그림은 변형). 마을 칸 배치 목록(`bboxVillageCatalog`)은 원본만 싣는다. 변형은 버들항 20종류뿐 — 다른 칩셋·던전 기물(벽 횃불·석순)은 그대로다. 킷 칸을 직접 쓰는 다른 길(데모 저작 스크립트 `flagship/*` 등)은 걸지 않았다 — 조수 실행이 아니다.
집·바닥·나무·마을 문법은 그대로라 **게임들은 여전히 많이 닮았다**(42×42 강가 마을에서 사람이 만든 소품은 열 개 남짓이다).

### 2차 — 바닥·길·광장 재질, 나무 수종, 숲 생김새 (2026-11-12)

오너: «새 구성이 들어온 건 좋은데, 결국 마을의 바닥 타일, 길의 타일 나무와 숲의 모양이 다 똑같으니 비슷비슷한 타일들로밖에 안 보인다. 그러니까 같은 마을의 반복 정도로밖엔 안 보이고».

- 1차는 «같은 종류의 다른 킷» 을 놓을 때 골랐다. 2차는 **타일셋의 겉모습 한 줄**(`tileset.look`)이다 — 맵의 칸 번호는 그대로 두고 그릴 때만 다른 그림을 겹친다. 그림·굽기·표는 `openwiki/beodeul-city.md` 「게임마다 다른 겉모습」.
- 열쇠는 1차와 같은 `ToolContext.lookKey`. 실행기(`toolRunner`)가 도구 하나를 마친 뒤 `settleProjectLook(before, draft, lookKey)` 를 부른다: **조수 실행이 그 칩셋의 첫 맵을 지었을 때만** 적는다. 옛 게임·사람 편집·열쇠 없는 실행은 적지 않는다.
- 빌더가 읽는 것은 둘뿐이다: 마을 시공기의 숲 생김새(`look.woods`)와 둑 색 양식(바닥 재질), v2 마을 빌더의 `forestType`(수종을 고른 게임은 잎나무 숲). 바닥·길·나무 그림은 빌더가 모른다 — 같은 칸 번호를 쓴다.
- **모델이 읽는 것은 바뀌지 않았다.** 프롬프트·도구 설명·기물 목록·칩셋 목록 그대로(골든 «같다 (157 요청)»). 그림판 `tex_beodeul_looks` 는 타일셋이 아니라 목록에 없다. 화면 검수가 보는 그림만 달라진다 — 모래 바닥 마을은 모래로 찍힌다.
- 요청 낱말은 보지 않는다. «사막 마을» 은 여전히 `theme` 이 정하고(다른 타일), 겉모습은 그 위에서 게임 열쇠만으로 갈린다. 지금 표는 버들항 풀밭 계열(`beodeul_city`) 하나다.
- 명세 은행 `ab`(a@432f878478 → b@204bf97237, 양쪽 같은 기준, heavy-run jobs 4, 게임 49): 할 일 끝 244/353 → 242/349 · 막힘 76 → 74 · 끝맺음 관문 문제 156 → 155 · 화살표대로 걸어 못 닿음 528 → 514 (좋아짐).
  «나빠짐» 은 «꼭 들를 곳 하나당 걷는 칸» 54,144 → 55,605 와 길 몫 비율(분모가 커짐)뿐이다 — 그 걷는 칸은 입구에서 닿는 칸이고, 이름이 나온 여덟 게임 모두 닿는 몫이 올랐다(포구 53% → 92%: 시공기의 걷기 판정 수정).
  닿는 칸 수가 준 게임 셋(jrpg-w2 · lay-main-castle · lay-main-farm)은 숲이 더 덮어 걷는 칸 자체가 줄었다(닿는 몫 92 → 92% · 99.6 → 99.3% · 89 → 98%).
  첫 돌림(기준 eb8b925854)은 jrpg-w2 가 나빠졌다(할 일 22/24 → 19/23): 숲이 비켜 난 자리에서 기본 던전 출구가 «갱구 곁» 길을 타며 갱구는 문 없이 남고 출입구는 옆 맨땅에 놓였다 — `linkEntranceInDraft` 를 고치고(갱구를 세웠으면 `exact`, 못 이으면 갱구를 걷는다) 처음부터 다시 돌렸다.
  **배울 것**: 숲·나무 자리를 움직이는 변경은 «빈 땅이 있어야 타는 길»(갱구 자리·막다른 길 표지·출구 길)을 새로 밟는다 — 은행에서 할 일·관문 줄이 움직이면 그 게임의 지도를 열어 본다.

### 3차 — 집 벌 · 광장 구성 (2026-11-13)

오너: «광장들이 다 비슷하고 … 집들도 싹 바뀌고 … 같은 마을을 계절만 바꾼 것이 아니라 다른 마을로 읽혀야 한다».

- 겉모습 한 줄에 칸 둘이 늘었다: `look.houses`(집 벌 — 흰 회벽 `white` · 막돌 초가 `stone` · 널벽 `timber` · 사암 벽돌 `brick`, 비면 원래 붉은 기와·목골)와 `look.plaza`(광장 구성 `round`·`market`·`green`·`statue`, 비면 원래 광장). 고르기·적기는 2차와 같다(`chooseTilesetLook` · `settleProjectLook`). 그림·굽기·표는 `openwiki/beodeul-city.md` 「게임마다 다른 집 벌·광장 구성」.
- **집 벌은 킷을 놓는 순간에 갈아 끼운다**(`project/kitLook.ts` `lookKit` → `houseSetKit`): 원본 킷과 같은 칸 크기·문 칸·막힌 칸의 그림이 이식 칸으로 붙고, 통행·위아래·이름표는 원본 킷의 같은 자리 칸에서 옮긴다. 벌 안의 변형 셋은 `lookHash("house|열쇠|킷|자리")` 로 집마다 갈린다.
  벌을 고른 게임의 마을은 지붕을 말하지 않으면 **붉은 기와 목록**으로 짓는다(씨앗이 청회색·이끼 지붕 무리를 고르던 판도 — 그 무리는 벌이 덮지 않는다). 지붕을 직접 말한 요청(`roofs`)은 말한 그림 그대로다.
- **칸 번호로 집을 찾는 곳은 `kitBaseTile(타일셋)` 으로 읽는다**(`project/houseSetTiles.ts` — 벌 이식 칸 → 원본 킷의 같은 자리 칸). v2 의 `buildingEntrances`·`placeMarks`·`isEntranceArt`, 낮 빛 맞춤, 집 보기, 문 낱말 판독, 채우기, 그림자, 지우기·옮기기의 칸 무늬 찾기가 그렇다. 킷 칸 번호를 맵 칸과 견주는 새 코드는 이 함수를 지나야 한다.
- **모델이 읽는 것의 차이는 둘이다.** 마을 도구 결과의 지붕 이름 자리(«붉은 기와» → 벌 이름, +6~17자 · 결과 `data` 는 같다)와, 벌 집 문에 문 열림 도구를 불렀을 때의 거절 글(`house-set-door`, 영어 한 문단). 프롬프트·도구 설명·기물 목록은 그대로(골든 «같다 (157 요청)»). 요청 낱말은 보지 않는다.
- 바깥 맵의 사람은 윗층 그림이 덮는 칸(지붕·나무 머리·기둥 머리 밑, `underRoof.coveredCell`)에 서지 않는다(`place/where.ts` `pick` 의 `coverCost`) — 아래 은행 둘째 돌림에서 나온 것이다.
- 명세 은행 `ab` 는 세 번 돌렸다(양쪽 같은 기준, heavy-run jobs 4, 게임 49 — 벌이나 광장 구성을 고른 게임 21, 수치가 하나라도 움직인 게임 11).
  **첫 돌림**: 벌 집이 v2 에게 «건물 0» 으로 읽혔다(선언된 입구 263 → 200, 건물 233 → 174) — 입구 찾기가 킷 칸 번호를 맵 칸과 견주는데 벌 칸은 다른 번호였다. `kitBaseTile` 로 고쳤다.
  **둘째 돌림**: jrpg-w2 가 나빠졌다(할 일 22/24 → 22/25 · 출하 차단 +1). 장터 광장 한가운데 기념 원주의 머리 밑 칸에 주민이 섰고, 끝맺음 `out-from-under-roofs` 가 한 칸 옮기자 출구 마감 지문이 낡아 마감이 한 번 더 돌았다(상한 2). 그 뒤에 지은 오프닝 무대는 마감을 못 받았다. 자리 고르기를 고쳤다(위 줄).
  **셋째 돌림**(a@4e3ab79686 → b@0e74a7eff6): 할 일 끝 242/349 → 244/352 · 관문 문제 155 = 155 · 출하 차단 10 = 10 · 건물 233 = 233 · 잠김 한 줄 123/123 = 123/123. 남은 «나빠짐» 은 넷이고 모두 다른 배치에서 온다:
  ① 할 일 막힘 74 → 75(jrpg-x1): 기준 쪽은 마을 출구가 걸어 닿지 않아 고리가 일찍 멈췄고, 벌 쪽은 그 결함이 없어 실내 자기 검토 항목까지 갔다 — 저장된 호출에는 `review_layout` 이 없어 그 항목이 막힘으로 닫힌다.
  ② 들어가지는 입구 24/263 → 23/265 · 들어가지는 건물 23 → 22(jrpg-w2 포구): 기준 쪽은 광산으로 가는 세계 출구가 집 문 칸에 놓여 «들어가지는 건물» 로 세졌고, 벌 쪽은 맵 가장자리에 놓였다.
  ③ 반응 없는 입구 107 → 109: 장소만 짓는 명세 둘(lay-base-harbor · lay-base-village-to-field)의 집 목록이 달라 문이 둘·하나 늘었다(끝맺음이 돌지 않는 명세라 문마다 한 줄이 서지 않는다).
  ④ 화살표대로 걸어 못 닿음 515 → 517(jrpg-x1 75 → 83, jrpg-w2 68 → 62): 늘어난 것은 모두 마을 맵의 집 문 하나를 향한 출발 자리다(3 → 12). 장터 광장의 좌판 줄을 돌아가는 길에서 걷는 이가 네 칸씩 지나쳐 오간다 — 화살표 안내의 알려진 약점이고 여기서는 고치지 않았다.
  **배울 것**: ⓐ 킷 그림을 갈아 끼우면 «칸 번호로 건물을 읽는 곳» 이 조용히 0 을 돌려준다 — 은행의 건물·입구 줄이 줄면 먼저 의심한다. ⓑ 끝맺음의 뒤 단계가 사람을 옮기면 출구 마감 지문이 스스로 낡는다(지문은 `lanes-stamp` 가 마감 직후에 찍는다) — 다시 돌 횟수 둘 가운데 하나를 쓴다. 이번에는 자리 고르기에서 막았고, 지문 찍는 자리는 그대로다.

### 4차 — 숲 구성 · 숲 바닥 · 풀밭 얼룩 (2026-11-13)

오너(3차 쪽을 보고): «이거 보는데, 나무랑 땅 타일도 좀 다양하게 해야할듯. 특히 숲쪽....».

- 겉모습 한 줄에 칸 둘이 **뒤에** 늘었다: `look.stand`(숲 구성 20 — 주 수종·곁 수종 둘·강조 나무·물가 나무·덤불·숲 바닥)와 `look.meadow`(풀밭 얼룩 6). 고른 게임은 `look.standKey`(둘째 그림판 열쇠)도 적는다.
  숲 생김새 `look.woods` 에 다섯(`deep`·`groves`·`riverside`·`orchards`·`windbreaks`), 바닥 `look.surface` 에 하나(`terra`)가 뒤에 붙었다. 고르기·적기는 2차와 같다. 그림·굽기·표는 `openwiki/beodeul-city.md` 「게임마다 다른 숲·바닥」.
- **선택지가 늘면 새 게임의 고르기가 통째로 움직인다**(갈래마다 `해시 % 선택지 수`). 이미 겉모습을 적은 게임은 적힌 값을 읽으니 그대로다. 명세 은행의 버들항 게임은 모두 새로 고르므로 전/후 표는 «같은 게임의 다른 겉모습» 을 견준다.
- **숲 구성을 고른 게임의 마을**: 나무 목록이 역할별 킷으로 바뀌고, 빈 칸을 모두 훑어 큰 나무를 세우고(아무 칸 찍기로는 세 칸 넘는 나무가 서지 못했다), 물가 나무·갈대, 과수원이나 방풍림, 숲 가장자리 밑풀을 둔다.
  요청이 숲 종류를 말하지 않은 강가·포구 마을은 숲 구성(또는 2차의 수종)을 고른 게임이면 활엽 자리로 짓는다(`builders/village.ts`). 침엽·혼효를 말한 요청, 사막·설원·늪 마을은 숲 구성을 쓰지 않는다.
- **바닥 덧그림은 2층이다**(`editor/tools/beodeulGroundCover.ts` — 숲 바닥·얼룩·닳은 땅·길가/물가 띠). ★ 칸이라 통행 판정에서 건너뛴다: 1층 칸 번호와 걷는 칸은 그대로다. v2 가 읽는 것 가운데 달라지는 것:
  ⓐ 자리 낱말 찾기(`place/where.ts`)는 2층 이름표(«숲 바닥 덧그림(…)» · «풀밭 바닥 덧그림(…)»)도 보므로 «숲» 은 숲 바닥 칸에 맞는다(걷는 칸이다).
  ⓑ 마당·장소 조각 도구(`villageQuarterTool`)는 덧그림 칸을 «걷어도 되는 칸» 으로 본다. ⓒ `dressBeodeulGround`(마을 뒤의 기초·장작·통·풀포기)는 덧그림 칸을 빈 칸으로 읽는다 — 얼룩만 고른 게임의 통행 격자가 열쇠 없는 판과 같다(처음에는 건너뛰어 장작 두 칸이 달랐다, `beodeulGroundTools.ts`).
  길·물·다리·횡단보도 판정(`surface.ts`·`placementRules.ts`)은 칩셋의 표면 선언과 낱말(길·물·다리)로 읽어 덧그림 이름표에 걸리지 않는다. 지붕 밑 판정(`coveredCell`)은 3·4층만 본다.
- **모델이 읽는 것은 달라지지 않는다.** 프롬프트·도구 설명·기물 목록·도구 결과 글 모두 그대로(골든 «같다 (157 요청)»). 요청 낱말은 보지 않는다.
- 옛 게임: 겉모습이 없는 게임과 숲 구성 없이 저장된 게임 23판(다섯 테마 × 세 씨앗 + 옛 겉모습 넷 × 두 테마)의 네 층·통행·타일셋 이식·1배 그림 해시가 3차 머리와 같다.
- **통행 격자.** 풀밭 얼룩만 고른 게임은 통행 격자·1층 칸이 열쇠 없는 판과 같다(다섯 게임 × 씨앗 셋). 숲 구성을 고른 게임은 같지 않다 — 큰 나무를 세우고 덤불을 줄이므로 나무 자리가 달라진다(숲 구성만 고른 게임 셋 × 씨앗 둘: 1,764칸 가운데 259~323칸).
- **명세 은행 전/후**(a = 3차 머리 db23c48815 · b = 67341e6993 · 49게임 · 모델 0): 53줄 가운데 41줄이 같다(기계 «완료» 16/49 · 할 일 244/352 · 관문 문제 155 · 출하 차단 10 · 엔딩 9/10 · 출구·도착 칸 줄 여섯 · 화살표 사실 셋 0/1856).
  나빠진 줄은 하나 — «화살표대로 걸어 못 닿음» 517 → 536/1856, 늘어난 21은 모두 jrpg-w2 의 버들항 마을 두 장이다(숲 생김새가 «둘레 숲» → «물가 숲» + 밤나무 숲 구성으로 바뀌어 사람·문 둘레 나무가 옮겨졌다. 화살표 사실 셋은 0, 걷기 흉내가 나무 사이에서 오락가락하는 알려진 약점 — 고치지 않았다).
  좋아진 줄: 들어가지는 입구 23/265 → 25/268 · 건물 233 → 236(세 맵에 집 한 채씩 — 까닭은 따라가 보지 않았다). «둘레 숲» 이던 세 게임(jrpg-w2 · lay-base-harbor · lay-main-farm)은 숲 벽이 풀밭이 되어 걷는 칸이 늘었고(길 몫·들를 곳당 걷는 칸에 이름이 찍힘), 은행 전체로는 걷는 칸이 줄었다(55377 → 54845).
  jrpg-x1 물안개 마을은 세계 지도 출구가 다른 자리에 놓여 이벤트가 하나 적다(672 → 671, 출구 줄 합계는 같다). 수치는 화면을 보지 않은 것이다.

#### 4차 뒤 — 숲 맵(숲 도로·숲길)에서 도장 없애기 (2026-11-13)

4차 표본은 모두 마을이었다. 숲이 맵의 대부분인 맵(숲 도로 `author_wild_route` · 숲길 `author_forest_route` · 깊은 숲 마을)을 여섯 게임으로 지어 보고 고쳤다 — 그림·표·까닭은 `openwiki/beodeul-city.md` 「숲 맵에서 도장 없애기」. v2 가 알아야 할 것:

- **숲길의 나무가 조각나 있었다** — 2차의 수종(`look.trees`)을 고른 게임부터(main 에 있던 결함). 나무 composer 가 겉모습이 바꾼 그림에 원래 활엽수의 덮개 값을 썼다. 지금은 그림판이 구운 값을 쓴다(`beodeulForest.ts` `withLookPictures`).
  겉모습을 이미 적은 게임이 **새로 짓는** 숲길은 고쳐진 그림으로 선다(저장된 맵은 그대로다).
- **숲 도로에 숲 바닥이 없었다**(풀 칸 번호를 다른 표에서 읽어 −1). 지금은 깔린다 — 2층 ★ 덧그림이라 걷는 칸은 그대로다.
- **숲 수관 위의 나무 머리·앞줄 나무(4층·3층)** 는 이미 막힌 숲 칸 위에만 선다 — 통행·출구·화살표가 읽는 격자는 그대로다. 숲 구성을 고른 게임만.
- **숲 도로의 통행이 달라지는 곳은 하나** — 숲 구성을 고른 게임은 길과 나란한 숲 끝을 두 칸 덩이로 덜어 낸다(맵 끝 두 칸은 그대로, 덜어 낸 자리에 막힌 덤불·걸어 넘는 풀). 전에 걷던 칸은 여전히 걷는다. 겉모습 없는 게임의 숲 도로는 네 층·통행·그림이 3차 머리와 같다.
- **다른 개체 그림**: 같은 나무 킷이 자리마다 다른 그림으로 선다(`project/standKit.ts`). 킷 id·통행·위아래·이름표는 원본 그대로이고 칸 번호만 숲 그림판 이식 칸이다 — 칸 번호로 킷을 되읽는 곳은 `kitBaseTile`(`project/houseSetTiles.ts`)을 거친다.
- **겉모습 퍼뜨려 고르기**: 요청에 `lookTaken`(이 기기의 다른 게임들이 이미 쓴 겉모습 — 편집기가 `src/ai/piAgent/gameLooks.ts` 의 기록에서 싣는다)이 오면 갈래마다 가장 덜 쓴 선택지 안에서, 숲 구성은 안 쓴 주 수종을 먼저 고른다
  (`chooseTilesetLook(table, key, taken)` → `ToolContext.lookTaken`). 없으면 열쇠 해시 그대로다. **모델은 이 값을 보지 않는다** — 프롬프트·도구 설명·도구 결과 글은 그대로다. 명세 은행·골든·헤드리스 재생은 `lookTaken` 을 싣지 않으니 전과 같은 겉모습을 고른다.
- **«깊은 숲»(던전 주제 forest)도 그 게임의 숲이다**: `author_dungeon` 의 숲 주제가 수관을 쓴 뒤 나무 머리(4층)와 숲 바닥·풀밭 얼룩(2층)을 깐다 — 전에는 숲 구성을 고른 게임도 숲 던전만은 옛 수관 그대로였다(명세 은행 「속삭임 숲」). 이 마감은 던전을 다 지은 뒤(층 잇기·장치·적·상자 뒤)에 돌고 변형 나무의 발자국은 원본 킷과 같다 — 그래서 던전 빌더의 씨앗 넷 고르기(`SEED_TRIALS`)가 숲 구성 게임에서도 열쇠 없는 게임과 같은 배치를 뽑는다(방·걷는 칸·이벤트 자리가 같다).
  `place/builders/dungeon.ts` 의 적·상자 자리 고르기(«바닥 덧칠 없는 칸 먼저»)는 숲 바닥 덧그림을 덧칠로 치지 않는다(`standGroundCoverTile`) — 걷는 칸과 이벤트 자리는 겉모습 없는 숲과 같다. 늪은 나무 머리만.
- 과수원은 주 수종이 과일나무인 숲 구성에만 선다 — 그 밖의 숲 구성은 숲 생김새가 `orchards` 여도 과수원 뙈기를 두지 않는다(숲 구성이 없는 2차·3차 겉모습 게임은 전과 같다).

## 게임마다 UI 모습 한 벌 — 대사창·메뉴·전투 창·타이틀·HUD 껍질을 세트로 (2026-11-13)

**왜.** 오너 «HUD 선택, 대사창 선택 이런 것들은 ???». 스타일은 축마다 있었다(대사창 17 · ESC 메뉴 14 · 전투 창 프리셋 12 · 타이틀 로고 5 · 타이틀 메뉴 2 · HUD 글꼴 3·판 2).
끝맺음은 그 가운데 ESC 메뉴 하나만, 요청 글의 낱말(«추리·마왕·판타지»)로 골랐다. 대사창은 모델이 따로 고르지 않으면 유리, 전투 창은 늘 청색 도트 창이었고,
고른 메뉴가 대사창과 어울리는지는 아무도 보지 않았다. 필드 HUD 테마도 낱말(«공포·용사»)로 골랐다. 두 낱말 목록은 지웠다(리팩토링 규칙: 요청 낱말 목록을 더하지 않는다).

**목록 = 엔진 데이터.** `src/project/uiLook.ts` 의 `UI_LOOKS` — 세트마다 id · 사람용 이름 · 모델이 읽는 영어 한 줄(`fit`, 8낱말 안) · 구성(대사창 · 메뉴 · 전투 창 프리셋(+ 겉판) ·
타이틀 로고/메뉴 · 윈도스킨 · HUD 글꼴/판) · 함수가 고를 때의 조건(`suits`: 시대 · 전투 방식 · 대사 중심). **이미 있는 스타일만** 쓴다(새 스타일 없음 — `test/uiLook.test.ts` 가 id 를 대조).
**한 벌은 한 가족이다**(같은 테스트): 밝은 대사창의 세트는 밝은 메뉴(journal · field-list) · 종이 전투 창 · 종이 HUD 판, 어두운 대사창의 세트는 어두운 메뉴 · 어두운 HUD 판.

| id | 대사창 | ESC 메뉴 | 전투 차림(프리셋 + 겉판) | 로고 / 타이틀 메뉴 | HUD 글꼴 · 판 | 맞는 시대(전투) |
|---|---|---|---|---|---|---|
| kingdom | retro-blue | classic | pixel | metal / window | round · dark | fantasy (싸움) |
| storybook | wood | journal | parch | gold / plain | pixel · paper | fantasy · primeval (싸움 없음·턴제) |
| gilded | gold | party-first-warm | gold | gold / plain | round · dark | fantasy · industrial · gothic (싸움) |
| rm2003 | classic(+windowskin-default) | retro-2003 | teal | metal / window | round · dark | fantasy · industrial |
| hanji | joseon | journal | ink + parch | stone / plain | round · paper | eastern |
| ink-night | float | party-first-warm | ink | stone / plain | round · dark | eastern · gothic (싸움) |
| handheld | handheld | field-list | teal + parch | plain / window | pixel · paper | monster · fantasy · modern |
| terminal | terminal | workbench | veil | glow / plain | clean · dark | future |
| haunted | float | sheet | cinema + ink | stone / plain | round · dark | gothic · industrial |
| soft | white-card | field-list | soft + parch | plain / plain | clean · paper | modern · fantasy (대사 중심, 싸움 없음·턴제) |
| cozy | cream | journal | icons + parch | plain / plain | pixel · paper | modern · fantasy · primeval · monster (싸움 없음·턴제) |
| cinematic | pixel-cinematic | sheet | cinema + veil | plain / plain | clean · dark | 어느 시대든 — 대사 중심일 때만 |
| glass | glass | workbench | veil | plain / plain | clean · dark | future · modern, 그리고 맞는 세트가 없을 때의 기본 |

**전투 화면은 «차림» 만 프리셋에서 가져오고 배치는 하나다 (2026-11-13 3차, `uiLookBattle`).** 세트가 입히는 `battleLook` = `{ preset, field: band, command: corner, party: rows (+ window) }`.
프리셋의 창 겉판 · 글꼴 · 무대 연출(빛 · 흐림 · 차례 줄 · 영화 띠)은 쓰고, 프리셋의 배치(화면 끝까지 · 캐릭터 옆 명령 창 · 작은 상태 창 · 초상 카드 · 아이콘 줄 …)는 쓰지 않는다.
왜: 확인 빌드 r3 의 실제 Sonnet 판(주인공 혼자)에서 rm2003(teal)의 전투 화면은 아래 1/3 이 빈 그러데이션이었고 명령 창이 한가운데 떠서 목록이 적을 가렸다. gilded(gold)는 맵 그대로인 배경에서 상태 창이 거의 안 보였다.
42가지 배치를 찍어 보고 아래 띠를 창이 다 덮는 것 하나만 남겼다(`battleLookFillsBand` — `openwiki/runtime-battle.md` ④). `test/uiLook.test.ts` 가 모든 세트에서 이 계약을 본다.
`battleWindow`(«+ parch» 등)는 창의 겉판(`battleLook.window`)만 바꾼다 — 밝은 세트 넷(hanji · handheld · soft · cozy)은 종이색으로, 영화식 둘(haunted · cinematic)은 «테 없음»(bare) 대신 먹빛 · 장막 판으로
(테 없는 창은 판이 없어 맵 그대로인 배경에서 안내 글 · 승리 창이 타일 위에 맨 글자로 뜬다 — 같은 테스트가 bare 를 막는다).
세트를 옮길 때는 «지금 보이는» 적 이름표 · 체력 막대를 지킨다(금테 프리셋이 기본으로 켜 둔 이름표가 다른 세트로 옮기며 꺼지지 않게).
같은 날 전투 CSS 둘을 고쳤다: 목록(아이템 · 스킬)이 덮는 동안 그 밑의 파티 창을 그리지 않는다(`_retro2003.css` — 비치는 창에서 파티 줄이 목록 위로 비쳤다), 결과 창의 글자색이 창 꾸밈을 따른다(`_battle-look.css` — 양피지 창에 흰 글자였다).
**상점 (2026-11-14)**: 상점 창은 세트에 따로 적지 않는다 — 그 세트의 메뉴 스킨이 판을 정한다(`shopSurfaceForMenu`: journal 은 종이 · field-list 는 크림 · party-first-warm 은 남색 · workbench · sheet 는 유리, 청색 창 계열과 윈도스킨 세트는 전과 같다). 배치·글꼴은 하나이고 색 변수만 바뀐다(`styles/runtime/shop.css` 끝). 아래 「직접 플레이 셋째 판」 8번.
**ESC 메뉴**: 세트의 메뉴 스킨이 무엇이든 기본 메뉴는 그 게임에 쓸 데가 있는 명령만 싣는다(`listStatusMenuCommandIds` — `openwiki/runtime-pre-edit-routing.md`). 같은 테스트가 세트 13개 × 혼자/셋 파티로 본다.
전투 창을 입혀도 적 이름표·체력 막대(`battleLook.enemyNames·enemyHp`, 끝맺음의 `fillEnemyHpLook`)는 그대로 남고, 그 두 칸은 «전투 창을 직접 골랐다» 로 치지 않는다.

**고르는 길.**
1. **함수가 기본이다** — 끝맺음(`applyLookDefaults` → `fillUiLook`)이 `pickUiLook` 으로 고른다. 읽는 것은 게임의 사실뿐이다(요청 글은 안 읽는다):
   - 시대 = 게임이 깐 맵들의 **칩셋 계열**(`UI_LOOK_ERA_BY_FAMILY`: 버들항·설원·사막·하늘섬·해적·마법 학교 = fantasy, 조선·전국 = eastern, 스팀펑크 = industrial,
     고딕 = gothic, 현대·일본 도시·캠퍼스 = modern, SF = future, 선사 = primeval, 몬스터 수집 = monster). 실내 공용 칩셋(버들항 계열)은 어느 세계에나 섞이므로 다른 시대의 맵이 하나라도 있으면 그쪽.
   - 전투 방식 = 포켓몬식 전투 화면 / 실시간 액션 / 턴제(`battleProcessing` · 조우표) / 없음.
   - 대사 중심 = 싸움이 없거나, 청사진 단계의 과반이 talk · choice.
   - 후보(`uiLookCandidates`) 가운데, 저자·모델이 **이미 직접 고른 축**과 가장 많이 겹치는 것들에서 **게임 열쇠**(조수 실행의 `projectKey`, 없으면 제목) 해시로 하나.
   - **이미 고른 대사창이 든 세트가 먼저다 — 시대 후보에 없어도.** 대사창은 가장 많이 보이는 축이라, 그것과 안 맞는 메뉴·전투 창을 입히면 한 벌이 아니다
     (명세 은행 실측: 선사 세계에서 금장 대사창을 고른 게임이 종이 수첩 메뉴 + 아이콘 전투 창을, 증기 도시에서 단말기 대사창을 고른 게임이 청록 입체 창을 받았다).
     메뉴·전투 창·로고만 고른 게임은 시대 후보 밖으로 나가지 않는다. 어느 세트에도 없는 대사창(흑창 넷 · 전신 대사창)은 그대로 두고 시대 후보에서 고른다.
2. **모델은 고를 수 있다** — 청사진의 `look` 한 칸(선택). 지시문 카드에는 목록이 없다(카드를 읽을 때 모델은 세계를 모른다). `write_blueprint` 의 답 끝에 그 세계의 후보 **셋까지** 한 줄
   (`uiLookHint`: « UI look (set look to choose, else code picks): id = fit · …»)이 붙고, 고르고 싶은 모델은 다음 청사진 고치기에 `look` 을 적는다 — 받은 즉시 입힌다
   (HUD 껍질은 끝맺음이 — 구성이 정해진 뒤). 목록에 없는 id 는 버린다. 다시 쓰는 청사진이 `look` 을 빼면 앞 것을 물려받는다.
3. 한 번 입힌 세트는 `system.uiLook` 에 적힌다 — 끝맺음을 다시 돌아도, 게임에 전투가 생겨도 같은 모습이다. 청사진의 `look` 이 바뀌면 전에 입힌 값 그대로인 축만 새 세트로 옮긴다.

**입히기(`applyUiLook`)는 축마다 «아무도 고르지 않았을 때» 만.** `set_project_settings` · `set_vn_look` · `set_battle_look` · 사람이 고른 대사창·메뉴·전투 창·로고는 그대로다.
편집기 기본(유리 대사창 · 도트 메뉴 · 도트 전투 창 · 창 타이틀 메뉴)은 저장 정규화가 지우므로 «일부러 기본을 골랐다» 와 구별되지 않는다 — 안 고른 것으로 본다.
윈도스킨은 편집기 기본(`windowskin-warm`)일 때만 바꾼다.

**HUD — 껍질과 내용은 다른 일이다.** 세트는 껍질(글꼴 `fieldHud.font` · 판 `fieldHud.panel` — 새 칸, `dark|paper`)만 정한다. 판은 프리셋 칸 가운데 판이 있는 칸과
목표 줄 · 알림 띠 · 조작 안내에 선다(`[data-hud-panel]` — 턴제 게임의 필드에는 이 띠들뿐이라, 여기가 그 게임의 HUD 다). 무엇을 띄우고 얼마나 크게 띄우는가는
필드 HUD 예산(`openwiki/runtime-pre-edit-routing.md`)의 일이고 세트가 건드리지 않는다(`test/uiLook.test.ts` 가 칸 id·크기·자리가 그대로임을 본다). 직접 짠 `widgets` 의 판은 그대로다.
`fillFieldHud` 의 테마(무엇을 띄울지)도 사실로 고른다: 필드에서 체력이 안 깎이면 목표 줄만, 깎이면 고딕 칩셋은 꽃잎(horror), 턴제 + 동료 둘 이상은 동료 체력 줄(party), 그 밖은 하트(hearts).

**그림 공백 — 세트로 짜지 못한 것(새 스타일을 그리지 않았다).**

| 공백 | 지금 |
|---|---|
| 흑창 대사창(retro-black · double-line · skew · mono-heavy)에 맞는 **검은 ESC 메뉴 스킨이 없다** | 세트 셋(oldschool · quirky · pop)을 뺐다 — 한 가족이 아니었다(남색·보라·어두운 유리 메뉴). 모델이 흑창 대사창을 직접 고른 게임은 대사창은 그대로, 나머지는 시대 후보에서 받는다 |
| 스팀펑크(industrial) 전용 황동·구리 스타일 | 가까운 세트로: gilded · rm2003 · haunted |
| 선사(primeval) 전용 스타일 | 가까운 세트로: storybook · cozy. 실시간 전투인 선사 게임은 맞는 세트가 없어 glass |
| 흰 휴대기 전투 창(측면 전투) | handheld 는 종이 겉판(parch) — 흰 창은 포켓몬식 전투 화면에만 있다 |
| 동양(eastern) 대사창은 joseon 하나, SF 대사창은 terminal 하나 | 그 시대의 후보가 둘뿐이다 |
| 황무지 칩셋의 계열이 `oprn-modern` | 현대와 구별하지 못한다 |
| 타이틀 | 로고 다섯은 글자 질감만 다르고 메뉴는 창/글자 둘 — 세트 사이의 차이가 가장 작은 축 |
| 전투 배치 | 아래 띠를 다 덮는 배치가 하나뿐이라 세트 13개의 전투 화면이 창 겉판 · 글꼴 · 연출로만 갈린다. 초상 카드 · 아이콘 줄 · 버튼 네 개 같은 배치는 주인공 혼자인 게임에서 띠가 비거나 배틀러를 가린다 |

안 쓴 스타일: 대사창 흑창 넷(위) · `dual-fullbody-veil`(연애 전신 대사창 — 해상도·전신 그림과 한 묶음이라 `set_vn_look` 이 정한다), 메뉴 `pixel` · `retro-2000` · `party-first` · `classic-vx` · `classic-xp` ·
`hub` · `ribbon`(뒤 둘은 긴 목표 글이 겹치거나 좁은 칸에 세로로 감긴다 — 스킨 쪽 결함), 전투 창 `line` · `pattern` · `pop`.

**모델에게 가는 글 — 259자.** `write_blueprint` 스키마의 `look` 칸 +74자(설명 한 줄, enum 없음) + 그 도구의 답 끝 한 줄(가장 길 때 185자 — 후보 셋). 지시문 카드는 +0자 —
`aiV2PromptBudget` 의 상한은 그대로다(게임 하나 요청 35,328 = 상한). `test/uiLook.test.ts` 가 «카드에 look 없음 · 스키마 증분 + 가장 긴 답 한 줄 ≤ 300» 을 잰다.

**재 본 것(모델 없음).**
- `bun scripts/qa/assistant-v2/uiLookSeeds.mts --project <풀린 프로젝트.json>`: «재밌는 게임 만들어 줘.» 를 열쇠 여섯으로 — 세계 6개, 그리고 지은 게임 하나(증거 판 «증기의 심장», 스팀펑크 · 턴제)를 같은 여섯 열쇠로 — 모습 3개(gilded · rm2003 · haunted). 수치는 `~/claude-viz/av2-ui-look.html` 의 표.
- 세트마다 같은 일곱 순간(필드 목표 알림 · 고르기 대사 · ESC 메뉴 혼자/셋 · 전투 고르기 장소 배경/맵 배경 · 타이틀)과 전투 상태 아홉 × 배경 둘을, 확인 빌드의 실제 Sonnet 판 «사라진 수호 종» 사본에 입혀 출하 플레이어 960×720 으로 찍었다 — 같은 페이지(3차).
- 데모 셋(폴른 스타 · 퍼스트 러브 · 시타마치)은 끝맺음을 거치지 않고 `panel` 도 없다 — 2차까지는 타이틀·필드·ESC 메뉴 아홉 장면의 전/후 화면이 같았다. 3차의 메뉴 명령 거르기 · 전투 CSS 뒤로는 다시 찍지 않았다.
- 골든(157 요청): 확인 묶음 가지 머리(95b4dfe04f) 대비, 그리고 묶음이 main 에 들어간 뒤 main(7c0866a0a2) 대비 두 번 — 둘 다 달라진 요청 151개가 전부 `write_blueprint` 스키마의 `look` 칸 하나이고, 지시문은 157개 모두 한 글자도 안 바뀌었다.
- 명세 은행 `ab`: 세트를 16개로 두었던 앞선 판에서 두 번(전체 49 · 게임 10) 모두 «나빠진 칸 없음». 세트를 13개로 줄인 뒤로는 **재생하지 않았다**(묶음의 마지막 돌림 몫으로 미뤘다).
  앞선 재생에서 읽은 것: 은행의 게임 10개는 모두 모델이 대사창을 `set_project_settings` 로 이미 골라 두었다(retro-black 3 · retro-blue 3 · gold 3 · terminal 1). 흑창 셋은 이제 맞는 세트가 없어 시대 후보에서 받는다.

## 워커 루프에 차례 주기 — 30초 넘는 침묵 없이 (2026-11-12)

**왜.** 워커는 실행 스트림에 5초마다 heartbeat 를 끼우고(`scripts/lib/piAgentStream.ts`), 편집기는 30초 동안 줄이 없으면 스트림을 끊고 이어 받는다
(`src/ai/piAgent/client.ts` `PI_AGENT_STALE_MS`). 그런데 장소 짓기와 출구 마감은 동기 작업을 내리 돌아 그동안 heartbeat 타이머가 못 돈다.
사막 게임(2026-11-11 `purpose-desert4`, 맵 8장)의 턴 1 호스트 로그: «event loop blocked» 69초(`build_places`) · 49초(`build_blueprint_path`) ·
31초와 35초(출구 마감 두 번). 네 번 모두 편집기가 스트림을 끊고 이어 받았다. 그 자체는 멀쩡한 동작이지만 쓸데없는 왕복이고,
시험 구동기에서는 이어 받기마다 연결이 하나씩 남아 턴이 멈췄다(`openwiki/harnesses/assistant-capability.md` 「실행 스트림과 연결 수」).
감시 시간(30초)은 그대로 둔다 — 침묵을 줄이는 쪽이 맞다.

**무엇.** `src/ai/v2/shared/yieldLoop.ts` `yieldToLoop()` — 타이머 한 번(밀린 heartbeat 가 먼저 돈다) + 즉시 큐 한 번(그 줄이 소켓으로 나가고,
들어온 적용·그림 응답이 읽힌다). 긴 동기 작업 **사이**에서만 부른다. 장소 하나·단계 하나는 그대로 동기라 순서와 결과는 같다.

| 부르는 곳 | 파일 |
|---|---|
| `build_places` 의 장소와 장소 사이, 빈 시작 맵 치우기 앞, 위험한 장소 채우기 사이 | `tools/sessionHooks.ts` `session.buildPlaces` |
| 목적표가 짓는 방과 방 사이 | `place/programRooms.ts` `layProgramRooms`(이제 약속을 돌려준다) |
| 출구·이동 칸 마감의 단계와 단계 사이(맵마다) | `finish/lanes/index.ts` `runLaneStages`(이제 약속을 돌려준다) |
| 끝맺음 단계 하나가 끝날 때마다 | `finish/index.ts` `recordedRun` |

출구 마감의 31~35초는 긴 단계 하나가 아니었다 — 맵마다 도는 단계 셋(`landing-pockets` · `puzzle-gates` · `guide-texts`)이 맵 8장에 각각 10초쯤(맵 한 장에 1.2~1.9초)이다.

**그 셋은 프로젝트를 통째로 복사하고 있었다.** CPU 프로파일(`bun --cpu-prof-md scripts/qa/assistant-v2/loopGaps.mts …`, 전체 145초): `structuredClone` 이 자기 시간의 69.5%,
출구 마감 48초 가운데 47초가 `checkLandingPockets` · `checkGuideTexts` · `checkPuzzleGates` 의 `structuredClone(run.ctx.project)` 한 줄씩이다 —
«사본에서 고쳐 보고 바뀌었으면 갈아 끼운다»를 타일셋·업로드 자산(프로젝트의 거의 전부)까지 복사해서 했다. 셋 다 맵의 이벤트만 고치므로
`cloneProjectSharingSharedDictionaries`(`src/project/projectClone.ts` — 타일셋·업로드 자산 항목은 원본을 가리킨다, 빌더의 시험 짓기가 이미 쓰는 사본)로 바꿨다.
같은 측정에서 끝맺음 전체가 61.9초 → 23.1초, 맵 8장·DB·단계 기록 해시는 같다.
**공유 항목에 아무도 쓰지 않는다는 확인.** `GUARD=1 bun scripts/qa/assistant-v2/loopGaps.mts …` 는 끝맺음 직전에 타일셋·업로드 자산 항목 49개(객체 약 60만 개)를
깊게 얼리고(쓰면 TypeError) 앞뒤 해시를 댄다. 사막 게임(`purpose-desert4`, 맵 8장)과 버들항 게임(`r1-fantasy`, 맵 8장 — 마을·항구·광산·신전·숲·동굴) 둘 다
끝맺음이 예외 없이 끝났고 해시가 같다. 얼린 판·안 얼린 판·옛 코드의 맵·DB 는 `structurePlacements[].stampedAt`(벽시계) 말고 같다.
새 단계에서 «사본에서 고쳐 보기»가 필요하면 `structuredClone(project)` 를 쓰지 않는다. 같은 모양이 아직 남은 곳(이번에 안 건드림):
`story/codeClues.ts`(세 곳, 1.6초) · `judge/reloadCheck.ts`(끝맺음마다 3초 — 저장을 왕복해 보는 검사라 일부러 통째로 복사한다) · `src/project/mapDeletion.ts planMapDeletions`(6초) ·
`place/reliefShortcut.ts` · `place/caveGates.ts`(두 곳). 뒤의 둘은 같은 바꾸기를 해 봤지만 **위 두 게임에서 그 줄이 한 번도 돌지 않아**(맨땅 동굴 입구·목표 곁 절벽이 없었다) 확인하지 못했다 —
그 줄이 도는 저장본으로 `GUARD=1` 을 본 뒤에 바꾼다.

**잰 것 (모델 없음).** `bun scripts/qa/assistant-v2/loopGaps.mts <project.json | live.json> [seed]` — 저장된 게임의 청사진을 실제 동사
(`write_blueprint` → `build_places` → `build_blueprint_path` → 끝맺음)로 다시 지으며 250ms 타이머가 늦게 돌아온 구간을 잰다.
`purpose-desert4` 의 청사진, 같은 씨앗, 전/후를 같은 때 나란히(기계 부하 35~49):

| | 전 (`d09366e18b`) | 후 |
|---|---|---|
| 가장 긴 막힘 | 42~47초 (`build_places`) | 12초 (`build_blueprint_path`) |
| 30초 이상 | 2번 (`build_places` · 출구 마감 33초) | 0번 |
| 10초 이상 | 3~4번 | 1번 |
| 맵 8장 타일·이벤트 해시 · DB 해시 · 단계 기록 15줄 해시 | — | 전과 같다 (청사진의 `updatedAt` 만 벽시계라 다르다) |

**남은 것.** `build_blueprint_path` 는 `story/blueprintPath.ts buildBlueprintPath` 동기 호출 하나다 — 위 측정에서 11~12초, 실제 판(다른 세션 여덟이 도는 기계)에서 49초였다.
나누려면 그 함수의 단계 고리 안에서 차례를 줘야 한다(함수가 약속을 돌려주게 된다).

**새 단계를 더할 때.** 단계 하나가 30초를 넘지 않게 한다. 맵마다 도는 단계는 맵 한 장에 몇 초 안이어야 한다 — `[v2-lane] <id> took Ns in total` 과
`[pi-agent-stream] event loop blocked Ns` 줄이 호스트 로그(`HARNESS_HOST_LOG`)에 남는다. 긴 고리를 가진 빌더는 고리 안에서 `await yieldToLoop()` 를 부른다.

## 이야기의 물건은 그 장소의 그림이다 · 단계는 차례로 · 문은 그려진 자리에 (2026-11-12)

**왜.** 눈가림 플레이 r1s-fun 「증기의 심장」(Sonnet 5.5 high 가 «재밌는 게임 만들어 줘.» 로 지은 게임, 세계 steampunk_city, 빌더 60d6ace46d — 증거 `~/claude-viz/r1s-vqa.html` 2·4절).
오너: «증기의 심장 게임을 고치는 게 아니라, 조수를 잘 고쳐야겠지 … 저런 식으로 못 만들게 해야하지않겠냐». 지은 게임은 손대지 않았고(증거), 같은 명세를 모델 없이 다시 지어 전/후를 쟀다.

| 본 것 | 그것을 만든 코드 | 이제 빌더가 지키는 것 |
|---|---|---|
| 「압력 밸브」(퍼즐)가 벽의 밸브 바퀴를 두고 나무 상자 칸에 | `blueprintPath.spotFor` 가 «압력 밸브 앞» 을 통째 낱말로 찾아 못 찾고 걸음 수로 빈 칸을 골랐고, `examineSpot.attachToNeighbor` 가 곁의 아무 가구(상자)에 붙였다 | 조사·퍼즐 단계의 이벤트는 그 맵에 **그려진 물건 칸**에 앉는다(`story/stepThings.ts hostStepThing`). 마주 보고 누르는 높이, 반짝임 없음 |
| 「대심장 정지 레버」가 맨바닥의 반짝임(밟는 칸) | 곁에 가구가 없으면 `lowerToFloor`(발밑) + `lightUnseenThing`(늘 빛남) | 이름의 물건 낱말이 맵의 그림에 없으면 그 칩셋의 키트를 찾아 **찍는다**(「레버」 → 「천공 카드 단말기(놋쇠 건반·레버·다이얼 조작대)」) |
| 「감시탑 일지」가 빈 마당의 반짝이는 상자 칩 | `stepArt.dressPickupSteps` 가 그림 없는 줍기 단계를 보물상자 칩으로 | 맞는 그림이 칩셋에 없으면 **가장 가까운 작은 물건**에 앉히고 «없는 그림» 한 줄(`want=step-thing`)을 남긴다. 물건에 앉은 단계는 상자 칩으로 바꾸지 않는다 |
| 번호를 맞혀도 `winLines` 가 안 나옴 | `blueprintPath.ts` 가 번호 단계에서 `t.winLines` 를 읽지 않았다(싸움 단계만) | 맞힌 갈래에 `winLines`(없으면 «철컥, 잠금이 풀렸다.») |
| 보스를 이기면 마지막 단계(레버)가 저절로 돌고 엔딩 | `blueprintPathBattles.finishStepOnBossVictoryIn` 이 «승리 스위치로 잠긴 단계» 를 승리 갈래 끝에서 불렀다 — 그 싸움이 **제 단계**(s6)인데도 다음 단계(s7)를 불렀다 | 싸움이 청사진 단계 이벤트면 그 승리는 그 단계만 끝낸다. 다음 단계는 플레이어가 한다(따로 선 보스가 잠근 단계는 전처럼 이어진다) |
| 보일러실 → 기관실이 동쪽 벽 곁 맨바닥 한 칸 | `linkChild` 의 방→방 길이 문 그림을 못 찾으면 `edgeCell`(걸어 닿는 가장자리 쪽 칸) | 방에서 방으로는 그 방의 쓰지 않은 계단 그림, 없으면 **칩셋의 계단 키트를 뒷벽 앞에 찍어** 그 칸으로(`place/stairLinks.ts`) |
| 공업지구 도착 칸 (30,20) 바로 위 (30,19) 가 부두로 돌아가는 칸(열린 길 한가운데) · 부두 동쪽 문 (47,14) 앞 (46,14) 에 계선주 | ① `edgeExitRoads.widenRoadExits` 가 길 띠 위 계선주 뒤 칸 (0,14) 에 길 폭 사본을 세웠다 — 닿지 못하는 문이라 그 맵의 뒤 `link_maps` 가 전부 «출입구 설치로 문이 봉쇄됩니다» 로 거절 ② 그래서 내려간 마지막 길이 `transferSpot.roadEndSpot`(문 앞을 안 봄)과 구성기의 시작 칸(`result.entrance` — 공업지구는 맵 한가운데) | 길 폭 사본·길 끝 문은 **안쪽 칸에서 걸어 들어올 수 있는 칸**만. 바깥 맵의 «들어서는 칸» 은 맵 가장자리에 닿을 때만 문으로 쓴다 — 전·후 같은 명세에서 부두↔공업지구가 길이 맵 끝에 닿는 자리끼리 이어진다 |
| 곁가지 의뢰인 (2,1)·보물상자 (5,1) 가 공장 지붕 뒤 띠에 | `where.resolveWhere` 의 기본 자리 «시작 근처» 가 시작 맵이 아니면 `walkStart`(가장 큰 걸음 덩이의 왼쪽 위 칸)에서 쟀고, `worldPopulate` 의 상자는 들어온 칸에서 가장 먼 칸 | 바깥 맵에서 사람의 기본 자리는 들어서는 칸에서 재고(방 안과 청사진 단계 이벤트의 기본 자리는 전과 같다 — 종류를 안 적은 옛 청사진의 단계가 전부 문 앞 한 줄에 모였다, 명세 은행 jrpg-v2: 길 60칸 → 13칸), 사람·적·상자는 **건물 뒤 띠**(`entrances.behindBuildingStrip`)를 피한다. 적·상자는 차도·선로 칸(`placementRules.laneCells`)에도 서지 않는다(r1s-fun 재생: 보물상자가 선로 칸). 적·상자는 구성기의 «들어서는 칸» 이 아니라 **실제 도착 칸**(이 맵으로 오는 이동의 도착 칸 전부)에서 재고 어느 도착 칸에서든 다섯 걸음 안에는 두지 않는다 — 문이 길 끝으로 옮겨지자 옛 기준으로 놓인 적이 도착 칸 세 칸 곁에 섰다 |
| 여관의 어디로도 가지 않는 계단 · 보도의 한 칸 주머니(통 둘·가로등·환기구) | 스팀펑크 구성기(`steampunkCityComposer.ts`)가 여관에 계단 소품을 놓았고, `Board.prop` 은 길이 끊기는지만 봤다 | 계단은 잇는 쪽이 찍는다(구성기는 놓지 않는다). 바깥 소품이 걷는 칸 하나를 세 면으로 가두면 놓지 않는다(`openAir`) |

**그려진 물건 읽기(`place/fixtures.ts`).** 낱말 표가 없다 — 칩셋이 적어 둔 것만 읽는다.

- `drawnThings(project, map)` — 맵의 위층 그림 한 점(`objectClusterAt`, 12칸까지, 타일 역할이 건물·벽·지붕·바닥·물·계단이 아닌 것). 그 그림을 찍는 구조 키트를 알면 키트 이름(괄호 속 부품 설명까지)과 **그 키트만의 꼬리표**(칩셋 키트 3개 이하에만 붙은 꼬리표 — 「밸브」「쪽지」「단말기」. 「실내」「거리」 같은 갈래 꼬리표는 뺀다)를 같이 든다. 칸마다 이름표 꼬리가 다른 움직이는 그림(증기 기관)은 같은 키트의 맞닿은 조각을 한 점으로 잇는다.
- `thingMatch(이름, 그림)` — 3 = 이름표가 이름을 통째로 담는다 · 2 = 이름의 물건 낱말(마지막 어절)이 이름표의 온전한 낱말(`labelHasWord`)이거나 그 키트만의 꼬리표 · 1 = 그 낱말이 키트 이름의 괄호 속 설명에 있다 · 0 = 아니다. 글자 포함으로 읽지 않는다.
- `thingSeat` — 이벤트가 앉는 그림 칸과 그 곁의 서는 칸(걸어 닿고, 다른 이벤트·계단·문 그림 위가 아닌 칸. 남쪽에서 마주 보는 자리 먼저). 다른 이벤트가 이미 앉은 그림은 쓰지 않는다 — 경로는 단계 자리를 다 고른 뒤 한 번에 지으므로, 아직 이벤트로 서지 않은 앞 단계의 자리(`claimed`)도 차지한 것으로 본다(같은 방의 밸브 바퀴 둘 가운데 같은 것을 두 단계가 고르지 않는다).
- `hangNamedThing` — 벽에 거는 그림(꼬리표 `벽걸이`: 밸브 바퀴·압력계)을 벽면 칸(타일 역할 wall, 위층이 빈 칸)에 건다. 바로 아래가 서서 쓸 빈 바닥인 자리만. 구성기가 건 벽 그림은 아래에 가구·계단이 놓여 설 자리가 없을 때가 있어(무작위 소금 네 판 가운데 두 판), 그때 같은 그림을 쓸 수 있는 벽에 하나 더 건다.
- `stampNamedThing` — 이름에 맞는 키트를 near 곁 빈 바닥에 `stamp_object` 로 찍는다. 발자국과 남쪽 한 줄이 빈 걷는 바닥이고 이벤트에서 한 칸 떨어진 자리, 찍은 뒤 걸어 닿는 칸이 발자국보다 더 줄면 되돌린다. 벽에 거는 그림(꼬리표 `벽걸이`·손 도트 실내 `hang`)과 문·계단·창 그림(`entrances.passageTiles`)은 바닥에 찍지 않는다. 차도·선로 칸(`laneCells`)과 지붕 뒤 띠(`behindBuildingStrip`)에는 찍지 않는다(2026-11-13 — 증기 도시에 기록부 책상 키트가 생기자 «감시탑 일지» 책상이 선로 침목 위에 놓였다).

**단계 물건의 차례(`story/stepThings.ts`).** `find`·`puzzle` 단계와 함수가 끼우는 «번호 쪽지»(칩셋에 「쪽지」 키트가 있으면 그것 — 증기 도시 `sp-note` · 버들항 `bd-obj-note` · 손 도트 실내 `floor note` · 사막 `de-note` · 설원 `sn-scroll` · 현대 `mc-prop-note` · 해적 `pi-note`).

1. 모델이 고른 그림 — `build_blueprint_path.steps[].on`(그 맵의 그림 → 없으면 그 이름의 키트를 찍는다). 고른 이름은 단계의 글과 함께 청사진에 남는다(`GameBlueprintStepText.on`) — 함수가 경로를 다시 지을 때도 읽는다.
2. 이벤트 이름의 물건 낱말이 맞는 그림(세기 2 이상) — 맵에 있는 것, 없으면 키트를 찍는다.
3. 괄호 속 부품 설명만 맞는 그림(세기 1) — 맵에 있는 것, 없으면 키트를 찍는다.
4. 그래도 없으면 예전처럼 걸음 수로 고른 칸에 세우고, 사슬을 지은 뒤 `settleStepThing` 이 **가까운 물건**(여덟 칸 안)에 앉힌다 — 여섯 칸까지의 작은 것 먼저, 그 가운데 통째로 막힌 낮은 물건(상자·통·화분)이 윗줄을 뒤로 지나가는 키 큰 것(나무·가로등)보다 먼저다.
5. 여덟 칸 안에 놓인 물건이 없으면 그 맵에 놓인 작은 물건(네 칸까지, 통째로 막힌 것)과 **같은 그림을 곁에 하나 더 찍고**(`fixtures.stampCopyNear`) 거기 앉힌다 — 걸음 수로 받은 자리를 지킨다. 멀리 있는 물건으로 끌고 가면 단계가 문 앞에 모여 걷는 길이 짧아진다(명세 은행 fun-v2 재생: 「메아리 제단」이 26칸 밖의 뿌리로 갔다). 다른 이벤트가 앉은 물건(다른 단계의 「봉인 상자」)은 본뜨지 않는다. 찍을 것도 없으면(그려진 물건이 하나도 없는 맵) 예전 표지(맨바닥 + 늘 빛남)로 남고 `stand-in=none` 으로 적는다.

가구 윗면에 탁상 물건이 얹혀 있으면(`examineArt.showExaminedThing` 이 책상에 그린 일기장·편지) 가구 이름과 이벤트 이름이 달라도 없는 그림으로 적지 않는다.

**이름이 다른 그림 위는 빛난다.** 짓는 쪽과 재는 쪽이 같은 눈(`project/eventSight`)을 쓴다: 이름표가 이벤트 이름의 물건 낱말을 담은 작은 그림(여섯 칸까지)은 그림이 곧 그 물건이라 반짝이지도 빛나지도 않는다(「압력 밸브」 ↔ 벽 밸브 바퀴, 「…레버」 ↔ 단말기 이름표의 레버). 4·5번으로 앉은 물건, 모델이 고른 이름 다른 그림, 일곱 칸 넘는 큰 그림의 한 칸은 그림만 봐서는 그 물건인 줄 모르므로 **늘 빛나는 표지**(`page.glow`)를 그 그림 칸에 단다(`examineSpot.lightUnseenThing` 의 `unnamedToo` — 단계가 쓰게 하는 물건에만). 맨바닥이 아니라 그 물건이 빛난다.
왜(명세 은행 연습 판 2026-11-12): 4번으로 등잔 기둥에 앉은 「대상의 기록」(fun-x1) · 별자리 지도 벽걸이에 앉은 「광산의 옛 물길 기록」(jrpg-x1)을 정직한 자동 플레이가 «다른 물건 그림 위 — 읽은 글 어디에도 그 이름이 없다» 로 멈췄다(전에는 벽 칸의 늘 빛나는 표지라 지나갔다).

**조사 단계는 문이 아니다 — 종류가 말한다.** 「태양의 비문」(jrpg-w3, find 단계)이 이름 끝의 「문」 때문에 «닿게 옮기기» 의 문 규칙에 걸려 궁전 문 칸으로 갔고, 표지 없는 큰 그림의 한 칸으로 남았다. 낱말 표(`NOT_DOOR_NAME`)에 낱말을 더하지 않는다 — 청사진의 조사(find) 단계가 세운 이벤트는 `eventReach.isDoorEvent` 가 문으로 읽지 않는다: 사슬을 짓는 중에는 고리가 종류를 들고 가고(`ChainLink.thing === "find"` → `repairEventReach` 의 `found`), 지은 뒤에는 청사진 단계의 `kind` 로 읽는다(`examineSpot` · `clueObjects` · `exitDress` · `stepArt`). 번호 자물쇠가 달린 문(puzzle 단계)과 청사진 밖 이벤트는 전처럼 이름으로 읽고, 그런 문은 문 그림 칸이 제자리라 `settleStepThing` 이 옮기지 않는다. 「태양의 비문」은 이제 사막 칩셋의 「비문 돌」 키트를 찍고 거기 앉는다.

이것은 빌더가 지키는 것이지 턴 끝 관문이 아니다 — 모델의 턴을 돌려보내지 않는다. 대사는 모델의 것이라 함수가 고쳐 쓰지 않는다: 4·5번(가까운 물건)에서는 대사가 그 그림과 어긋날 수 있다(「감시탑 안 … 책상에」 ↔ 석탄 상자). 그래서 모델에게 먼저 보인다 — `build_places` 결과에 조사·퍼즐 단계가 있는 장소마다 그려진 물건 이름 8개까지(`Things drawn where a find/puzzle step happens (name one as that step's «on»): «지하 보일러실»: 벽 구리 배관, 벽 밸브 바퀴, …`).

**지시문·스키마가 바뀐 것.** 지시문 블록은 그대로다(golden: 달라진 것은 `build_blueprint_path` 스키마 글뿐, 157 요청 가운데 그 도구가 실리는 151). 스키마 +251자(1,836 → 2,087): `steps[].on` 한 칸과 `winLines` 설명 앞머리(«puzzle step: 1–2 lines shown when the code is right.»). `build_places` 결과 글에 위 한 줄(증거 명세에서 517자).

**방과 방을 잇는 계단(`place/stairLinks.ts`).** 칩셋 표면 계약의 계단 타일(`tilesetSurface.stairs`)로만 된 구조 키트를 뒷벽에 등을 댄 빈 바닥(다른 이벤트·출구에서 먼 자리)에 찍고, 그 발치 칸을 이동 칸으로 `create_transfer_pair` 에 넘긴다(도구가 계단 폭만큼 스스로 넓힌다). 오르는 계단·내려가는 계단은 키트 id 끝(`-up`·`-down`)과 장소 이름(`transferSpot.stairWay` — 「지하」로 가면 내려가는 계단, 지하에서 나가면 오르는 계단)으로 맞춘다. 건너편은 그 방의 제 문(남쪽 틈)에 닿는다. 벽 문 조각이 있는 방 키트(손 도트 실내)의 같은 층 방끼리는 계단을 찍지 않는다 — 끝맺음 `door-floor-transfers` 가 전처럼 벽에 문을 낸다. 계단은 위·아래층 장소이거나 문 조각이 없는 방(구성기 방)에만.
계단은 빈 벽 앞을 먼저 고른다 — 벽에 걸린 그림(밸브 바퀴·압력계) 아래에 서면 그 그림 앞에 설 자리가 없어진다(빈 벽이 없을 때만 그 아래).
계단 키트가 없는 칩셋(사막 · 설원 · 선사 · 전국 · SF · 황무지 — 2026-11-12 조사)은 예전 자리(가장자리 쪽 걷는 칸)에 남고 끝맺음 `door-floor-transfers` 가 `want=door-piece` 로 적는다.

**방과 방을 잇는 벽 문(`place/wallDoors.ts`, 2026-11-13).** 구성기 방(방 키트의 문 조각이 없는 방)끼리는 칩셋에 «벽에 거는 문» 키트가 있으면 계단보다 먼저 그것을 쓴다: 뒷벽 벽면의 빈 칸(역할 `wall`, 위에 건 그림 없음, 바로 아래가 걸어 닿는 빈 바닥, 다른 이벤트·출구에서 먼 곳)에 걸고 문 칸을 `doorAt` 으로 `create_transfer_pair` 에 넘긴다. 차례: 그 방의 쓰지 않은 계단 그림(위·아래층일 때) → 벽 문 키트 → 계단 키트 → (둘 다 없는 칩셋만) 예전 자리.
벽 문 키트 = 6칸 이하 · 아래층 타일 없음(모든 칸이 위층 타일) · 모든 칸이 표면 계약의 문 타일(`tilesetSurface.doors`: 역할 `door` · 꼬리표 `door`·`문`) · 모든 칸이 막힌 그림(`passage: solid` — 벽면을 대신하는 문). 이름표는 읽지 않는다. 걸고 나서 그 칸이 문 그림(`isEntranceArt`)으로 읽히지 않으면 되돌린다. 증기 도시의 `sp-room-door`(1×2, 꼬리표 문·door, 입구 부품 없음)가 첫 예이고, 번들에서 이 조건에 드는 것은 그것과 마법 학교의 닫힌 문 넷(1×4)뿐이다(2026-11-13 조사).
받지 않는 것 둘: 입구 부품(`parts entrance`)만 적은 작은 키트 — 번들의 그런 키트는 모두 건물·천막이다(훈제막 · 낚시 오두막 · 피라미드 문 · 승강기). 바닥에 서는 문(아랫칸을 걸어 지나는 장지문 · 교실 문 · 전철 문) — 벽에 틈이 있어야 하는 다른 놓기다.

**땅 밑 방으로 내려가는 길(`stairLinks.stampWayDown`, 2026-11-13).** «지하» 는 장소 이름의 낱말이 아니라 **종류에 적은 사실**이다 — `place/world.ts` 의 방 종류에 `below: true`(지금은 증기 도시 `boiler-room`). 그런 방을 바깥 맵에서 이을 때(`linkChild`), 칩셋에 «땅에 얹는 내려가는 길» 키트가 있으면 그 방 건물의 문 곁 빈 땅에 얹고 아랫줄 칸을 이동 칸으로 쓴다. 없으면 전처럼 그 건물의 문.
그 키트 = 계단 타일뿐인 키트(`tilesetSurface.stairs`) · id 가 `…-down` · 키트 꼬리표에 «실내»(`indoor`·`interior`)가 없다 · 아래층 타일 없음(땅을 바꾸지 않고 덧그린다) · 모든 칸을 밟을 수 있다(난간·벽이 막는 계단통이 아니다). 방의 계단 고르기(`stampRoomStairs`)는 바꾸지 않았다 — 다른 칩셋의 실내 계단도 위층 타일뿐이라 이 조건으로 가를 수 없다(증기 도시에서는 실내 계단 둘이 키트 차례에서 해치보다 앞이다). 밟는 칸은 계단 계약(`src/assets/stairContracts.json` 의 `sp-hatch-down`: 아랫줄 두 칸)이 정하고 끝맺음 `stair-transfers` 가 그 폭 전체에 이동을 단다. 자리는 걸어 닿는 빈 땅 — 차도·선로, 문 앞 접근 줄, 지붕 뒤 띠, 맵 가장자리, 다른 이벤트 곁, 그리고 그림 칸을 막으면 나머지 땅이 끊기는 자리(골목 어귀)는 피하고, 건물 벽에 등을 댄 곳을 먼저 고른다.
새 세계에 땅 밑 방(지하실·납골당)을 더할 때는 그 종류에 `below: true` 를 적는다 — 이름의 «지하» 를 읽는 코드를 더하지 않는다. 방 ↔ 방 계단의 위·아래는 여전히 `transferSpot.stairWay`(옛 이름 규칙)가 정한다.

**칩셋에 맞는 그림이 없어 대신 쓴 것(증기 도시, 증거 명세 다시 짓기).**

| 바란 것 | 대신 | 왜 |
|---|---|---|
| 「감시탑 일지」(공업지구) — 일지·기록 물건, 감시탑 | 가까운 작은 물건(소금에 따라 석탄 상자·무쇠 화분·나무 통…) + 늘 빛나는 표지 + art-gap | 증기 도시 칩셋에 책상·일지·감시탑 그림이 없다(바깥 이야기 물건은 조절기·경보기·단말기·게시판·쪽지뿐) |
| 「대심장 정지 레버」 — 레버 한 점 | 천공 카드 단말기(조작대에 레버가 있다)를 기관실에 찍음 | 레버만 따로 그린 조각이 없다 |
| 방과 방 사이의 벽 문 | 계단 키트 | 증기 도시 방에는 벽 문 조각이 없다(방 출구는 남쪽 틈뿐) |
| 「지하 보일러실」로 내려가는 바깥 입구(해치·지하 계단) | 「보일러실」 건물 문 | 바깥 맵에 놓을 지하 입구 그림이 없다(계단 두 키트는 실내용) |

**재는 법(모델 없음).** `bun scripts/qa/assistant-v2/storyOnPlaceProbe.mts <명세.json> <결과 폴더>` — 명세 은행의 게임 명세에서 그때의 청사진 · 장소 소금 · 경로 대사 · 사람 놓기를 그대로 다시 짓고 끝맺음 자동 단계까지 돌린 뒤, 단계 물건마다(무엇 위에 섰나 · 밟는 칸인가 · 서는 칸 수 · 반짝임), 문마다(문 그림·가장자리·맨바닥 · 문 앞 · 도착 칸 곁의 되돌아가는 칸), 건물 뒤 띠의 사람·상자, 바깥 맵의 한 칸 주머니, 단계 흐름(다른 단계를 부르는가 · 엔딩)을 `facts.txt`·`facts.json` 과 1배 그림(`maps/*.png`, 표시 얹은 `*.marks.png`)으로 낸다. 증거 명세는 은행에 넣었다(`spec-bank/r1s-fun.json`).

증거 명세 전/후(기준 origin/main 85713af382 → 이 변경, 같은 소금):

| | 전 | 후 |
|---|---|---|
| 조사·퍼즐 단계 3개 가운데 그려진 물건 위 | 1(나무 상자 — 이름과 다른 그림) | 3(밸브 바퀴 · 단말기 · 가까운 작은 물건[빛남 · 없는 그림 기록]) |
| 밟는 칸(발밑) · 제 칩(보물상자) | 1 · 1 | 0 · 0 |
| 맨바닥 이동 칸 · 문 앞이 막힌 문 · 도착 칸 곁의 되돌아가는 칸 | 2 · 2 · 2 | 0 · 0 · 0 |
| 바깥 맵의 한 칸 주머니 | 8 | 0 |
| 보스 승리가 다음 단계를 부름 | 예(s6 → s7) | 아니오 |

## 직접 플레이 두 판에서 고친 일곱 가지 (2026-11-13, r2s-fun 증기 도시 · r2t-fun 설원)

**왜.** 감독이 갓 지은 두 게임(«재밌는 게임 만들어 줘.», 세계 steampunk_city · snow_north)을 타이틀에서 엔딩까지 해 보고 일곱 가지를 적었다. 두 게임은 증거로만 썼다(손대지 않음).
명세는 은행에 넣었다(`spec-bank/r2s-fun.json` · `r2t-fun.json`). 그림은 `~/claude-viz/av2-play-fixes.html`. 고친 규칙의 검사는 `test/aiV2PlayFixes.test.ts` · `test/fieldFoeSprite.test.ts`.

| 플레이어가 본 것 | 만든 코드 | 이제 빌더·런타임이 지키는 것 |
|---|---|---|
| 「고드름 절벽」의 자물쇠 «얼음문» 이 야영지 천막 문에 달렸다(동굴 입구는 다른 곳) | `place/reachRepairs.repairEventReach` 규칙 1 — 이름에 «문» 이 든 이벤트를 «칩셋이 적어 둔 문 칸» 가운데 제 자리(걸음 수로 고른 빈 칸)에서 가장 가까운 것으로 옮겼다. 어느 건물의 문인지 가리지 않았다 | **길을 여는 자물쇠는 그 입구에 달린다**(아래) |
| «『얼음문 열림』을 얻었다.» · «얼음문 열림이 있어야 이 길로 갈 수 있을 것 같다.» | `blueprintPath` 가 모델의 `item` 칸이 있으면 무조건 소지품을 만들었다 — 모델이 청사진 gives(진행 이름)를 그대로 적었다 | **소지품에 드는 것은 단계가 정한다**(아래) |
| 맵의 보스와 전투의 보스가 다르게 생겼다 · 보스 둘이 같은 그림 | 그림은 같은 적 기록의 것이었다. 런타임 `player/fieldFoeSprite` 가 128px 전투 그림을 1/4(24px)로 줄였다. `place/placeTheme.themeBossTroop` 은 다른 싸움이 세운 종을 보지 않았다 | 싸우는 단계의 상대는 scale 2·manual 로 서고, 런타임은 정수 배율의 적을 그 배수만큼 덜 줄인 칩으로 화소 그대로 놓는다(`ensureDerivedFieldFoe` detail — 전투 그림의 1/2). `themeBossTroop(taken)` — 이미 쓴 종이고 이름이 그 종을 가리킨 것이 아니면 테마 우두머리 → 같은 갈래(적 id 머리말) → 테마 길 적 가운데 안 쓴 종. 마지막 싸움이 제 종을 먼저 갖는다 |
| 「황동 거리」 건물 줄 뒤(0~1줄)를 걸어 다녔다 | `steampunkCityComposer` 가 건물 뒤를 «뒷골목·뒷마당» 으로 칠하고 골목을 맵 윗변까지 뚫었다 | `closeRowBack` — 지붕 뒤가 쓰임 없는 땅인 건물 줄은 좁은 틈(3칸까지)을 밑변 줄에서 `sp-fence` 로, 넓은 옆 마당은 지붕 뒤만 `sp-fence-v` 로 닫는다(openwiki/steampunk-city.md) |
| 쓰러진 보스의 이름표로 «인형이 무너지며 …» 가 나왔다 | `puzzle.afterBattle` 이 `winLines` 를 그 고리의 말하는 사람으로 통째로 말했다(괄호로 감싼 줄만 서술) | `playerLines.afterWinLines` — 이긴 뒤의 글은 서술이 기본, 큰따옴표·낫표로 감싼 줄만 그 상대의 말. `winLines` 설명도 같은 규칙 |
| 이긴 뒤 글이 번호 쪽지를 떨어뜨리는데 «번호 쪽지» 가 하나 더 섰다 | «이미 알려 준 번호인가» 가 앞 고리의 대사·고른 답만 읽었다(이긴 뒤 글·보상 글은 안 읽음) | 앞 고리에서 플레이어가 읽는 글 전부를 본다 |
| 보스 세기가 게임마다 크게 달랐다 · «맞추기 미완 … 되돌렸다(승률 100%)» | `pathBattleBudget` 가 «마지막 단계 이벤트의 전투» 만 보스로 쟀다 — 마지막 단계가 대화면 보스가 길목이 됐다. 도착 파티는 게임에 하나였다 | **보스 밴드**(아래) |

### 길을 여는 자물쇠는 그 입구에 달린다

- `story/stepWayOut.wayOutSpot(project, map, toMapId, avoid)` — 자물쇠(kind puzzle) 단계의 다음 단계가 다른 장소면, 이 맵에서 그 장소로 옮기는 이동 이벤트를 찾아
  `door`(그 입구의 남은 문 그림 칸 — 가로로 맞닿은 문 칸은 한 입구) · `near`(입구 앞 곁의 빈 칸)을 돌려준다. `blueprintPath` 는 걸음 수 자리 대신 이것을 쓴다.
  고르는 차례: 모델의 `on`(그 장소의 그림) → 제 입구의 문 칸 → 이름이 맞는 그림 → `near` 에 세우고 `stepThings.settleStepThing(byWayOut)` 이 곁의 작은 물건에 앉혀 없는 그림 줄.
- `place/entrances.stepDoorCells(project, map, leadsTo?)` — 문 이름 이벤트가 앉아도 되는 문 칸. `leadsTo` 가 있으면 그 맵으로 가는 입구의 남은 칸만,
  없으면 어디로도 이어지지 않는 입구의 칸만. **다른 곳으로 가는 입구의 옆 칸(남의 건물 문)은 내주지 않는다.** `repairEventReach` 규칙 1 이 이것을 쓴다
  (사슬을 짓는 중에는 고리의 `opens`, 다시 고칠 때는 청사진 `built` 로 여는 맵을 안다). 앉을 문 칸이 없으면 `door-piece` 없는 그림 줄.
- 뒤 자물쇠의 번호가 적힌 것을 조사하는 단계(find)에 그 이름의 그림이 없으면 칩셋의 쪽지 그림을 그 자리에 놓는다(`hostStepThing(…, "쪽지")`) — 없는 그림 줄은 그대로 남는다.
  r2t-fun «낚시꾼의 일지»: 침대 모서리의 반짝임 → 자작 껍질 두루마리(`[art-gap] … stand-in=«두루마리 쪽지»`). snow_north 에 일지·책 그림이 없다(그릴 목록).

### 소지품에 드는 것은 단계가 정한다

`story/stepHandover.stepHandover(step, text, { last, told, leaves })` — 모델의 `item` 칸을 아껴 쓰는지에 기대지 않는다.

| 단계 | 소지품에 드는 것 |
|---|---|
| 마지막 단계 | 없음(엔딩을 부른다) |
| 종류 없는 옛 청사진 | 전과 같다 — `item`, 없으면 `gives` 가 물건 낱말일 때 |
| 줍는 단계(find) | 적힌 물건 그대로 |
| 사람·상대·자물쇠(talk·choice·battle·puzzle) | 그 단계의 화면 글(대사·이긴 뒤 글·고른 답)이 그 물건 낱말(이름의 마지막 어절)을 부를 때만. 아니면 스위치 — «얻었다» 줄 없음 |
| 뒤 자물쇠의 번호를 알려 주는 단계(`told`) | 알려 준 것이 맵에 남으면(사람·물건 — 그 자리에서 다시 읽는다) 스위치. 쓰러져 사라지는 상대(`leaves`)면 그 글을 설명으로 실은 쪽지(청사진 이름이 글에 불리면 그 이름, 아니면 «번호 쪽지») |

잠긴 길의 글(`blueprintPathGates.lockStepOrderDoorsIn`)은 조건이 스위치면 «아직 <장소>로 갈 때가 아니다. 먼저 「<단계>」…» 가 된다 — 물건 이름이 없으니 깃발 이름을 말할 수 없다.

### 보스 밴드 — 싸우는 단계의 상대는 모두 한 기준에 선다

> **이 절은 첫 교정(2026-11-13 오전) 때의 규칙과 값이다 — 이력으로 둔다.** 재는 파티(«가장 낮게 도착해 깎인 채 온 판» → «쉬고 온 기준 파티»), 약 쓰는 문턱(30% → 45%),
> 마지막 보스를 올리는 법(한 대만 → 껍질), 길 위 전투(몫 → 길 위 전투 밴드)가 같은 날 둘째 교정에서 바뀌었다. **지금 규칙의 정본은 아래 「직접 플레이 둘째 판에서 고친 아홉 가지」의 «보스 밴드 — 둘째 교정» 이다.**
> 그대로 남은 것: 12턴 상한 · 바라는 길이 6~10턴 · 약 범위(앞 보스 1~3 · 마지막 2~4) · HP 를 올리는 걸음 없음 · 시작 회복약 그대로 · `pathBattles` 의 보스 정의 · 길 사본의 평타 · 보스 앞 쉼터.

**위협은 싸움의 길이가 아니라 보스가 차례마다 하는 일에서 온다.** 첫 판의 밴드(약을 쓰는 플레이 16턴 안 · «공격만» 승률 ≤ 10% 를 가장 높게 도착한 판으로)는 보스 셋을
15턴·약 4~5개의 싸움으로 만들고(수호자 HP 649 → 952) 시작 회복약을 두 배로 줬다(A 7 → 14 · B 4 → 9) — 부풀리기였다(2026-11-13 감독 교정). 지금 밴드:

`story/pathBattleTension.BOSS_BAND`

| 무엇 | 기준 | 어떻게 잰다 |
|---|---|---|
| 여느 플레이의 승률 | ≥ 95% | 세 판 가운데 낮은 쪽 — 가장 낮게 도착한 판의 기술+약 · 가장 낮게 도착한 판의 **공격+약**(자동 플레이·정직한 플레이·키보드 플레이가 이렇게 싸운다) · 가장 높게 도착한 판의 기술+약 |
| 길이 | **12턴이 상한**, 바라는 길이 6~10턴 | 세 판 가운데 긴 쪽(약 쓰는 차례 포함). 상한을 넘으면 HP 를 내린다. 6턴보다 짧으면 «짧다» 고 적되 **HP 는 올리지 않는다** |
| 약 | 앞 보스 1~3개 · 마지막 보스 2~4개 | 가장 낮게 도착한 판이 쓰는 수(기술을 쓰든 안 쓰든 많은 쪽). 위쪽 끝은 그 판이 **든** 약의 수라서 넘을 수 없다 — 더 필요하면 지고, 그러면 보스를 내린다 |
| «공격만·회복 없음» | 마지막 보스: 승률 ≤ 10% · 앞 보스: 이기되(승률 ≥ 50% — 벽이 아니다) 남는 HP 가 평균 50% 아래 | **가장 낮게 도착한 그 판이 약 없이 공격만**(같은 레벨 · 같은 남겨 온 HP — 이기고 지는 차이가 약이다) |

- **시작 회복약은 고치기 전 규칙 그대로다**(길 위 전투마다 하나 + 마지막 단계의 보스전 2). 보스를 밴드에 넣으려고 더 주지 않는다. A 7개 · B 4개(전과 같다).
- `pathBattles`: 싸우는 단계(kind battle)의 상대와 마지막 단계 이벤트의 전투는 모두 보스(`step` = 단계 번호 = 만나는 순서). 그 밖의 도망 못 치는 전투가 길목.
- `bossArrivals`: 보스마다 그 앞에 도착하는 파티를 **만나는 순서로** 낸다 — 가장 낮게는 그 맵까지의 길목과 앞 보스만 이기고, 가장 높게는 그 맵까지의 길 위 전투를 다 이기고.
  낮게 도착한 판은 시작 약에서 앞 보스들의 몫을 뺀 것을 밴드의 위쪽 끝까지 들고(`lowPotions`), 높게 도착한 판은 아래쪽 끝만 든다(`highPotions`).
  **낮게 도착한 판은 앞 보스전에서 남긴 HP 를 지고 온다**(`lowHp` ← `bossCarry`, 모의는 `simulateBattle({ startHpRatio })`). 보스 앞 쉼터는 있어도 쓰는 것이 강제가 아니고
  자동 플레이는 쓰지 않는다 — 풀 HP 로 잰 수호자에게 인형전에서 깎인 채 온 자동 플레이가 졌다(엔딩 1/2).
- **올리기는 한 대만**(`raiseBossTension`): 걸음 = 공격·마력과 길 사본 피해 기술의 위력 +12%·+25% · 기술의 위력만 +25% · 한 대 +12% 와 HP −10% · 한 대 +25% 와 HP −15%. **HP 를 올리는 걸음은 없다.**
  걸음은 여느 플레이의 승률(≥ 95%)을 지키고 싸움이 **11턴**(상한 − 1) 안일 때만 받는다 — 모의는 HP 30% 에서 약을 쓰지만 사람은 더 일찍 써서 약 쓰는 차례가 는다
  (키보드 플레이: 모의 11.9턴이던 수호자전이 13번의 명령이었다). 앞 보스는 «공격만» 이 이기지 못하게 되는 걸음도 받지 않는다.
- **가장 센 한 대의 상한**(`hardestHit` — 행동표의 피해 기술마다 (위력 + 능력/2 − 방어/2) × 타수, 평타는 공격력이 위력): 영웅 최대 HP 의 40% 와 회복약 하나의 몫 가운데 작은 쪽.
  약의 몫은 2/3 → 하나 → 없음(HP 의 40% 만)의 세 단인데 **앞 보스는 첫 단(2/3)을 넘지 않는다** — 한 대 112 의 인형에게 45% 에서 약을 쓰는 키보드 플레이가 약 4개·11번의 명령을 썼다(모의는 1.5개·8.1턴).
- `trimBossLength`: 밴드의 위협에 닿은 보스가 10턴보다 길면 위협을 잃지 않는 데까지 HP 를 내린다(걸음마다 −7%, 시작 값의 절반까지).
- **길 사본의 평타는 제 세기를 낸다**(`pathSkillCopies`): 기본 공격 기술(`skill_attack`)은 사본을 만들지 않는다. 런타임은 그 id 일 때만 위력을 공격력에서 꺼내므로(`battle/runtime` «기본 공격 스킬»), 사본(`skill_path_*_attack`)은 고정 위력 10 이 되어 평타가 `10 + 공/2 − 방/2` 로 떨어졌다(main 에 있던 결함).
- **보스 앞 쉼터**(`healingAccess.ensureBossRest`): 싸우는 단계의 상대와 마지막 단계의 이벤트는 이긴 뒤 스위치 대신 쪽지를 떨어뜨려도 보스다(번호 쪽지를 주게 된 인형 앞의 쉼터가 사라졌었다).
  그 맵에 다른 전원 회복(모델이 놓은 저장 지점)이 생기면 우리가 놓은 결정은 걷는다. 결정은 보스에서 가로든 세로든 세 칸은 떨어진다 — 두 배 크기로 선 상대의 그림이 두 칸 옆의 결정을 덮었다.
  놓은 뒤에 보스가 자리를 옮겨 그 안으로 들어오면 다시 놓는다. 결정의 글은 맵마다 같으므로 `judge/sceneCraft` 의 «같은 줄이 두 번» 은 `ev_<맵>_rest` 를 세지 않는다(함수가 지은 표지와 같은 규칙).
- 끝에 보스마다 한 줄: `보스 밴드 안|밖 — 「이름」(앞 보스|마지막 보스 · HP n) 도착 Lv a~b(낮게 온 판 HP h%)·약 x~y개: 여느 플레이 승률(기술 없이 공격+약 승률) · 기술+약 턴 · 공격+약 턴 · 약 · 공격만·회복 없음 승률·남는 HP(높게 도착해 쉬고 온 Lv b 의 공격만: 승률·남는 HP) (밖: 무엇이 밖인지)`.
  재는 도구 `battleFitProbe.mts` 가 같은 줄을 찍는다(`bossBandReport`).
- 못 맞춘 맞추기는 원래 값으로 두되(2026-11-10 하한 규칙 그대로) «맞추기 미완» 줄에 기준과 잰 값(하한에서의 값 · 원래 값), 앞 전투에서 남은 상태를 지고 잰 값이면 그것도 적는다.

**가장 높게 도착한 판의 «공격만» 은 밴드의 기준이 아니다 — 줄에 값만 적는다.** 두 레벨의 차이(HP +12%·공격·방어)가 약 넷(600)에서 약 쓰는 네 차례의 피해를 뺀 것보다 크다.
r2t-fun 서리 정령으로 HP 450·550·650 × 공격 90~150 × 숨결 위력 108~220 의 48칸을 훑었는데, Lv1 의 공격+약(4개)이 95% 이상 이기는 칸에서는 Lv3 의 공격만이 모두 100% 이겼다.
그 둘을 함께 채우려면 싸움이 길어져야 한다(첫 판의 15턴·HP 1271) — 그 길을 버렸다.

빌더의 모의(통째로 다시 지은 두 판 — 명세 은행 재생, `battleFitProbe.mts`, 24판)와 키보드 플레이(이 체크아웃의 플레이어, 공격 + HP 45% 아래에서 약, 타이틀에서 엔딩까지).
«전» 은 고치기 전 빌더(7c0866a0a2)가 지은 같은 명세를 지금의 잣대로 잰 것:

| 보스 | | 보스 HP | 한 대 | 여느 플레이 승률(공격+약) | 턴: 기술+약 · 공격+약 | 약(모의) | 공격만·회복 없음(낮게 도착) | 공격만(높게 도착·쉬고) | 키보드 플레이 |
|---|---|---|---|---|---|---|---|---|---|
| A 폭주 증기 인형 (앞 보스 · Lv1~3) | 전 | 354 | 공 48 · 발구르기 60 · 몸통박치기 70(수호자와 같은 종) | 100%(100%) | 6.3 · 8.9 | 0.0 | 승률 100% · 남는 HP 44% | 100% · 62% | 약 1개 |
| | 후 | **354** | 공 51 · 대지 94(원래 값 40 · 75) | 100%(100%) | 5.2 · 6.9 | 0.5 | 승률 96% · 남는 HP 28% | 100% · 43% | **명령 7~8번(공격 6 + 약 1~2)** |
| A 황동 심장의 수호자 (마지막 · Lv2~4) | 전 | 649 | 공 155(평타 사본이라 한 대 51) · 60 · 70 | 33%(33%) — 낮게 온 판이 HP 43% 로 서면 | 9.9 · 9.8 | 2.8 | 승률 0% | 67% · 6% | 약 5개 |
| | 후 | **324** | 공 46 · 발구르기 75 · 몸통박치기 87(원래 값 HP 590 · 36 · 60 · 70) | 100%(100%) | 5.5 · 9.8 | 2.1 | 승률 4% | 100% · 64% | **명령 8~9번(공격 6~7 + 약 2)** |
| B 서리 정령 (마지막 · Lv1~3) | 전 | 469 | 공 43 · 숨결 18 | 100%(100%) | 5.5 · 7.0 | 0.0 | 승률 100% · 남는 HP 93% | 100% · 94% | 약 0개 |
| | 후 | **585** | 공 127 · 숨결 121(원래 값 HP 650 · 43 · 18) | 100%(100%) | 6.7 · 10.6 | 2.3 | **승률 46%** · 남는 HP 7% | 100% · 31% | **명령 11번(공격 8 + 약 3)** |

- 시작 회복약: A 7개 · B 4개(전과 같다). 은행의 자동 플레이·정직한 플레이는 두 판 다 엔딩에 닿는다(2/2).
- **밴드 밖 둘 — 줄이 그렇게 말한다.** 인형 «약 0.5개 < 1개»(모의는 HP 30% 에서 약을 쓴다 — 45% 에서 쓰는 키보드 플레이는 2개를 썼다). 서리 정령 «공격만 승률 46% > 10%»(더 올리는 걸음은 여느 플레이의 기준 — 승률 95% · 11턴 — 을 깬다).
- 서리 정령의 HP 585 는 올린 값이 아니다 — 원래 값(싸우는 단계의 상대를 세운 값)이 650 이고, 고치기 전 빌더는 469 까지, 지금은 585 까지 내린다. 맞추기에는 HP 를 올리는 걸음이 없다(고치기 전 빌더는 수호자를 590 → 649 로 올렸었다).
- 수호자의 HP 가 인형보다 낮다(324 < 354) — 가장 낮게 도착한 판이 인형전에서 HP 35% 만 남겨 오기 때문이다. 쉼터에서 쉬고 온 Lv4 는 공격만으로 이긴다(HP 64% 남김).
- 키보드 플레이: A 는 같은 값의 보스로 두 판(범위로 적었다), B 는 한 판. «전» 은 약의 수만 있다(명령 수는 그때 세지 않았다). 거쳐 온 판의 키보드 플레이: 인형 공 58·대지 105 일 때 명령 11번·약 4개, 수호자 HP 425 일 때 명령 13번·약 3개 — 위의 두 규칙(앞 보스의 한 대 상한 · 11턴)이 거기서 나왔다.

탐침(`storyOnPlaceProbe`)으로만 재면 B 의 보스가 다른 행동표를 받는다 — 보스 밴드는 재생한 게임으로 잰다.

**남은 것.** ① 길 적 «맞추기 미완» 은 그대로다(A 의 셋) — 앞 전투에서 걸린 독을 지고 잰 손실 44~49% 는 적 능력치를 내려도 몫(15%)에 닿지 않는다. 독을 거는 기술을 길 사본에서 빼는 것이 다음 지렛대다.
② 보스 밴드에 못 닿는 것이 남는다: 마지막 보스의 «공격만» 기준은 가장 낮게 도착한 판으로만 재고(높게 도착해 쉬고 온 판은 세 보스 모두 공격만으로 이긴다),
그것도 12턴 안에서는 서리 정령처럼 못 닿는 보스가 있다. 모의의 약 쓰는 문턱(HP 30%)이 사람보다 늦어 모의의 약 수는 실제보다 적게 나온다. 자동 플레이가 보스 앞 쉼터를 쓰지 않아
둘째 보스는 «깎인 채 온 판» 에 맞춰 약해진다 — 자동 플레이가 쉼터를 쓰게 하는 것이 다음 지렛대다.
③ 건물 줄 뒤 닫기는 steampunk_city 뿐이다. 은행의 다른 세계(desert_east · sengoku_edo · snow_north · sky_island · 버들항)는 집이 트인 땅에 따로 서서 뒤가 열린 땅이다 — 바꾸지 않았다. sf_station · jp_city · modern · wasteland · pirate_isles · prehistoric 의 거리는 은행에 판이 없어 보지 못했다.
④ 대사(이기기 전)의 서술에 붙는 이름표(«쉬이이익── 증기 인형이 일어선다» 를 인형이 말한다)와 «(쓰러뜨린 뒤) …» 를 싸움 앞 대사에 적은 모델의 글은 그대로다 — 줄이 서술인지 대사인지 글만으로는 가를 수 없다.

## 직접 플레이 둘째 판에서 고친 아홉 가지 (2026-11-13, r3s-fun 증기 도시 · r3b-fun 버들항)

**왜.** 감독이 #4708 뒤의 빌더로 갓 지은 두 게임(«재밌는 게임 만들어 줘.», 세계 steampunk_city · beodeul_city)을 타이틀에서 엔딩까지 해 보고 아홉 가지를 적었다. 두 게임은 증거로만 썼다(손대지 않음).
명세는 은행에 넣었다(`spec-bank/r3s-fun.json` · `r3b-fun.json`). 그림은 `~/claude-viz/av2-play-fixes-2.html`. 고친 규칙의 검사는 `test/aiV2PlayFixes2.test.ts`(+ `aiV2PlayFixes` · `aiV2BattleFitsPlace` 의 보스 검사).

| 플레이어가 본 것 | 만든 코드 | 이제 빌더·런타임이 지키는 것 |
|---|---|---|
| 쉼터에서 쉬고 온 플레이어가 마지막 보스를 약 0개로 공격만 눌러 이겼다(A «폭주 중앙 기관» HP 382 · C «그림자 종지기» HP 473) | `pathBattleBudget` 가 보스를 «가장 낮게 도착해 앞 싸움에서 깎인 채 온 판» 으로 쟀다 — 자동 플레이가 보스 앞 쉼터를 쓰지 않아 지기 때문에 보스를 약하게 했다 | **보스 밴드 — 둘째 교정**(아래): 쉬고 온 기준 파티로 재고, 탐침이 쉼터와 기술을 쓴다 |
| 길 위의 적이 보스보다 무겁다(C «광산의 돌 골렘»·«베히모스» HP 580, 보스 390·473 — 28·33번을 주고받음) · A 의 «맞추기 미완» 줄 | 길목은 «보스 앞까지 잃는 몫» 만 재고 길이·HP 는 보지 않았다. 앞 싸움의 독을 지고 잰 손실은 적을 내려도 줄지 않았다 | **길 위 전투 밴드**(아래) |
| 같은 사람이 한 맵에 둘 서 있다(C: 1단계 «촌장» · 7단계 «촌장 귀환») | `blueprintPath` 가 단계마다 이벤트를 하나씩 세웠다 | **같은 장소의 같은 `who` 는 한 사람이다**(아래) |
| 단계·이벤트의 이름이 화면의 글로 샌다(«Z 대화 · 촌장 귀환» · «제어대: 제어대 앞에 섰다…») | 런타임 `player/objectiveTarget.promptTargetName` 이 이벤트 이름을 그대로 썼다. 빌더는 고르는 단계의 `who` 를 늘 말하는 사람으로 세웠다 | 말 걸기 안내(«Z 대화 · …»)는 그 페이지에서 말하는 사람(파티가 아닌 첫 화자)의 이름이다. `who` 가 물건인 고르기는 그 물건 위에 앉고 줄은 서술이다(`samePerson.choiceAtThing`, 아래) |
| 목표 줄이 자물쇠의 번호를 알려 준다(A «금고에 4271을 입력해 압력 코어를 얻는다» — 모델의 `goal`) | `blueprintPath` 가 모델의 `goal` 을 그대로 목표 줄로 썼다 | **답이 든 줄은 빌더의 중립 줄로 바꾼다**(아래) |
| NPC 가 주인공의 쌍둥이다(C «대장장이» = 주인공의 걷는 그림·흉상. r2 의 선술집도 같은 짝) | 사람을 놓을 때 주인공 칩을 피했지만 주인공의 모습은 출하 기본값에서 **맨 나중에** 정해진다. 그리고 «같은 칩» 만 봤다 — people1 «푸른 머리 청년» 과 actor4 «파란 머리 청년» 은 시트만 다른 같은 사람이다 | **주인공과 같은 사람으로 보이는 칩**(아래) |
| 보스가 같은 게임의 길 적과 같은 전투 그림이다(C 마지막 보스 = 길목의 돌 골렘) | `placeTheme.themeBossTroop(taken)` 의 «이미 쓴 종» 이 앞 보스만 셌다 | `stepFoeTroop.roadFoeSpecies(project)` — 길 위에 선 적(맵 이벤트·조우표의 무리)과 전투 그림이 같은 적 전부가 «이미 쓴 종» 에 든다(단계의 상대 사본은 뺀다). 종 이름으로 불리지 않은 보스는 제 이름도 없는 그림 줄에 적는다(`[art-gap] … want=boss wanted=«그림자 종지기» stand-in=«어둠 망령»`) |
| 두 배 크기의 보스 그림이 벽과 가구를 덮는다(A «보일러 수호기» (1,4)) | 싸우는 단계의 상대는 scale 2 로 서는데 자리는 한 칸짜리 사람처럼 골랐다 | `story/bigFigure.bigFigureCell(project, map, at, taken)` — 발밑 가로 세 칸과 그 위 두 줄이 걸을 수 있고 다른 이벤트가 없는 자리(없으면 아래 두 줄만), 여덟 걸음 안의 가장 가까운 곳. 트인 자리는 그대로 둔다. 쉼터 결정이 보스 그림에서 떨어지는 규칙(#4708)은 그대로 |
| «[끝까지 플레이 불가] 자동 플레이가 엔딩 도달에서 실패 … 촌장 귀환 페이지 2» — 키보드로는 그 이벤트로 엔딩에 닿았다 | 판정이 틀린 것이 아니라 **그 시점의 게임이 막혀 있었다**: `blueprintPathGates.lockStepOrderDoorsIn` 이 문의 조건으로 «앞 단계 이벤트가 켜는 스위치» 가운데 곁가지 퀘스트의 스위치(`sw_q_old_miner_tale_step0`)를 골랐다 — 그 퀘스트를 안 받으면 여관 문이 열리지 않았다. 뒤에 모델이 다른 일을 하다 풀렸다 | 문의 순서 잠금은 **그 단계가 넘기는 것**(청사진 `built.switchId` · `built.itemId`)만 조건으로 삼는다. 고치기 전 빌더로 다시 지으면 그 줄이 세 번, 지금 빌더로는 0번 |

### 보스 밴드 — 둘째 교정: 쉬고 온 기준 파티

**빌더는 보스마다 쉼터를 세운다 — 쉬고 온 풀 HP 가 여느 도착이다.** 첫 교정은 자동 플레이가 쉼터를 쓰지 않는다는 이유로 «깎인 채 온 판» 에 보스를 맞췄고, 쉬고 온 플레이어는 마지막 보스를 공격만으로 이겼다. 탐침을 고치고 보스는 쉬고 온 파티에 맞춘다.

`story/pathBattleTension.BOSS_BAND` — 재는 파티는 하나다: **쉬고 온 기준 파티**(`BossParty`: 풀 HP · `level` = 그 보스 앞에 가장 낮게 도착하는 레벨 · `potions` = 그때 든 약).

| 무엇 | 기준 | 어떻게 잰다 |
|---|---|---|
| 여느 플레이 | 승률 ≥ 95% · **12턴이 상한**(바라는 길이 6~10) · 약은 앞 보스 1~3개, 마지막 보스 2~4개 | `measureBossSensible` — 기술·공격을 쓰고 **HP 45% 아래에서 약**(`battle/simulate.SENSIBLE_POTION_HP_RATIO`, `simulateBattle({ potionHpRatio })`). 키보드 플레이어가 그렇게 싸운다 |
| «공격만·회복 없음» | 마지막 보스: 승률 ≤ 10% · 앞 보스: 이기되(≥ 50%) 남는 HP 가 절반 아래 | `measureBossAttackOnly` — 같은 파티가 약 없이 공격만 |

- **기준 레벨 = 가장 낮게 도착하는 레벨**(`bossArrivals`: 도망 못 치는 전투 — 그 맵까지의 길목과 앞 보스 — 만 이긴 판). 가장 높게 도착한 판(길 위 전투를 다 이긴 판)의 «공격만» 은 밴드 줄의 «기준 밖의 값» 에 적는다.
  키보드 플레이 다섯 보스의 도착 레벨: 넷이 이 값, 하나(C 마지막)는 하나 아래였다 — 닿으면 싸우는 길목 둘을 비켜 갔다. 낮게 도착한 판은 지기도 한다(쉼터 곁에서 다시 선다 — 받아들인 것).
- **약**: 시작 약에서 앞 보스전의 여느 플레이가 쓴 만큼(`bossPotionsSpent`)을 뺀 것. 시작 약은 전과 같다(길 위 전투마다 하나 + 마지막 단계의 보스전 2) — 늘리지 않는다.
- **앞 보스**는 전처럼 한 대만 올린다(`raiseBossTension` 의 걸음 — 공격·마력·길 사본 피해 기술의 위력. 가장 센 한 대는 약 하나의 2/3 까지). 걸음마다 여느 플레이의 기준을 지키는 것 가운데 위협을 가장 많이 올리는 것을 받는다.
- **마지막 보스는 껍질을 찾는다.** 한 대만 올려서는 «공격만 승률 ≤ 10%» 와 «여느 플레이 약 2~4개 · 10턴 안» 을 함께 채우는 값이 없다: 피해식이 `위력 + 능력/2 − 방어/2` 라서 주인공의 가장 센 기술이 평타의 1.3배뿐이고(방어 40 의 보스에게 십자베기 81 · 평타 62),
  평타로 못 이길 만큼 한 대를 올리면 기술로 싸워도 맞는 차례마다 약을 마신다(두 증거 보스로 한 대·HP 격자를 훑었다 — «공격만» 17~71% 가 바닥). 그래서 **방어를 올리고 그만큼 HP 를 내린다**: 평타가 덜 먹히는 만큼 평타와 기술의 차이가 벌어진다
  (방어 120 이면 평타 22 · 십자베기 41 — 1.9배). `SHELLS` = [평타가 먹히는 몫 1·0.75·0.55·0.38] × [HP 1·0.7·0.5] 를 덜 바꾸는 것부터, 가장 센 한 대의 상한(약 하나의 2/3 → 영웅 HP 의 40%)마다,
  «공격만» 을 막는 가장 작은 한 대(`HIT_LEVELS` 를 둘로 갈라 찾는다)를 찾아 여느 플레이의 굳은 기준(승률 · 12턴 · 약의 위쪽 끝)을 지키는 값을 모은다. 밴드 안의 값이 나오면 그것, 없으면 가장 가까운 값
  («공격만» 이 더 이기는 몫 → 10턴을 넘는 턴 → 모자란 약의 차례)이고 줄에 «밴드 안의 값이 없어 가장 가까운 값: …» 이라고 적는다. **늘 원본 값(`BossOrigin` — 원본 DB 의 적·기술)에서 찾는다** — 다시 돌려도 같은 값이고 고친 값 위에 또 쌓이지 않는다.
  **HP 는 원본보다 올리지 않는다.** 평타는 원래의 38% 아래로 내리지 않는다(평타가 0 인 벽은 세우지 않는다). 찾은 값은 원본 값·파티별로 기억한다(`shellFound` — 끝맺음이 여러 번 돌아도 한 번만 찾는다. 보스 하나에 20~30초).
- `trimBossLength` 는 그대로다(밴드의 위협에 닿은 보스가 10턴보다 길면 위협을 잃지 않는 데까지 HP 를 내린다).
- 끝에 보스마다 한 줄(`bossBandLine`): `보스 밴드 안|밖 — 「이름」(앞 보스|마지막 보스 · HP n) 쉬고 온 LvN(도착 Lva~b)·약 n개: 여느 플레이(기술·공격, HP 45% 아래에서 약) 승률·턴·약 · 공격만·회복 없음 승률·남는 HP [기준 밖의 값: 쉬고 온 Lva 의 여느 플레이 승률 · 쉬고 온 Lvb 의 공격만 승률·남는 HP] (밖: …)`.

**탐침이 쉼터와 기술을 쓴다**(보스를 약하게 하는 대신):
- `testing/sceneTestRunner.actHeadless` — 약은 HP 45% 아래에서(전 30%), 그다음 가장 센 피해 기술, 없으면 공격. 자동 플레이·정직한 플레이·게임 검사가 모두 이 수를 쓴다.
- `qa/gameCheck/autoPlay` — 이벤트 전투 앞에서 파티가 60% 아래면 쉰다(전과 같다) + **그 전투의 맵에 쉼터가 있으면 풀 HP 가 아닐 때도 쉰다**(`restSpotOn`). 진 뒤 게임 오버가 아니면(쉼터 곁에서 다시 선다) 쉬고 두 번까지 다시 싸운다(`ACTOR_BATTLE_RETRIES`).

### 길 위 전투 밴드

`story/pathBattleBudget.ROAD_BAND = { turns: 5, loss: 0.2, lossFloor: 0.1, hpFloor: 0.25 }` — 보스가 아닌 전투(닿으면 싸우는 잡몹 · 도망 못 치는 길목)는 모두 짧다.

- 시작 파티의 여느 플레이(기술 사용)로 **5턴 안**에 끝나고 한 판에 **HP 20%** 보다 덜 잃는다(이어 싸우는 몫이 더 작으면 그 몫 — 10% 아래로는 조이지 않는다).
- **무리의 HP 합은 그 장소의 보스를 넘지 않는다**(그 맵에 보스가 없으면 그 게임에서 가장 가벼운 보스). HP 는 원래 값의 25% 까지, 그래도 보스보다 무거우면 보스의 HP 까지 내린다. 공격·기술 위력은 다른 전투처럼 절반까지.
- **전투 뒤에도 남는 해로운 상태(독)는 길 사본에서 걸지 않는다**(`dropLingeringStates`) — 앞 전투의 독을 지고는 어느 값으로도 이 밴드에 못 든다(첫 판의 «남은 것 ①»).
- 보스를 먼저(만나는 순서로) 맞추고 길 위의 적을 그 뒤에 맞춘다. 기준에 못 들어도 재 보니 짧아졌거나 덜 잃으면 내린 값으로 두고 «맞추기 미완 … 가장 가까운 이 값으로 둔다» 를 적는다. 재 본 값이 그대로면 원래 값으로 되돌린다(2026-11-10 하한 규칙).
- 필드 전투의 부담 검사(`fieldBattleStrain`)는 `story/fieldBattleStrain.ts` 로 옮겼다(코드 이동뿐).

### 같은 장소의 같은 `who` 는 한 사람이다 · 물건 앞의 고르기

`story/samePerson.ts`

- `samePersonStep(steps, k, here)` — k 단계의 `who` 가 같은 장소의 앞 단계(사람 단계 — talk·choice)의 `who` 와 같으면 그 단계 번호. 싸우는 단계와 다른 장소의 단계는 아니다.
- `blueprintPath` 는 그런 단계에 새 이벤트를 세우지 않고 **앞 단계 이벤트에 페이지를 잇는다**(`puzzle.ChainLink.sameAs` → `joinPersonPages(hostPages, pages, locked)`): 뒤 단계의 «아직» 안내 페이지는 버리고(앞 단계의 대사가 그 자리다),
  조건이 차면 뒤 단계의 페이지가 이긴다(런타임은 조건이 맞는 마지막 페이지를 고른다). 서는 자리는 처음 선 자리. 옛 판에서 둘째 몸으로 서 있던 이벤트는 걷는다. 청사진 `built.eventId` 는 두 단계가 같은 이벤트를 가리킨다
  (`blueprintCarry.settleCarriedSteps` 는 함께 쓰는 이벤트를 뒤 단계의 이름으로 바꾸거나 걷지 않는다).
- 그 사람의 목표 줄은 제 단계의 것이다: `judge/objectiveRoutes` 가 «이 이벤트의 뒤 페이지는 보스를 이겨야 열린다» 를 보고 첫 단계의 목표를 보스로 돌리던 것을 막았다(다시 지은 C 에서 출하 차단 `objective-missing` 이 하나 났었다).
- `choiceAtThing(step, text)` — 고르는 단계의 `who` 가 **물건**인가: `on`(그 장소의 그림)이 적혔거나 단계의 글이 `who` 를 이름으로 부른다(«제어대 앞에 섰다»). 직함이 든 이름(`isPersonName`)은 늘 사람이다.
  물건이면 그 그림 위에 앉고(없으면 곁의 물건 + 없는 그림 줄) 줄은 화자 없는 서술로 나온다. 낱말 목록은 없다.
- `write_blueprint` 의 `who` 설명에 두 문장을 더했다(모델이 읽는 글 +145자): «Same who again in the same place = the same one character. A choice at a thing (console, altar): the thing's name — its lines show as narration».

### 답이 든 줄은 빌더의 중립 줄로 바꾼다

빌더는 자물쇠마다 답을 안다(`codeClues.locksOf`). **낱말 목록이 아니라 그 자물쇠의 실제 번호와 견준다.**

- `blueprintPath`: 모델의 `goal` 에 그 경로의 자물쇠 번호가 들었으면 그 단계의 목표 줄은 빌더가 짓는다(`stepGoal` 의 기본 — «압력 금고의 번호를 맞히자»). 도구 결과 끝에 한 문장(모델이 읽는 글):
  ` The goal of sN gave away a lock's code — the objective line was written without it (the player reads the code from the clue). Keep codes out of goal and lockedLines.`
- `story/codeLeaks.hideLockCodes(project)`(끝맺음 `code-clues` 단계에서) — 이미 지어진 게임의 목표 줄(`setObjective`) · 청사진 단계의 goal · 잠긴 길의 글에 번호가 들었으면 중립 줄로 바꾼다. 단서(번호를 알려 주는 글)와 길 안내는 그대로. 다시 돌려도 그대로. 바꾼 것은 끝맺음 보고의 «번호·단서 대사: …» 줄에 적힌다.

### 주인공과 같은 사람으로 보이는 칩

- `story/speakerBust.lookOfChip(textureKey, index)` — 그 칩의 모습(그림 설명의 성별·나이·머리). 시트가 달라도 이것이 같으면 같은 사람으로 읽힌다.
- `place/people.pickPersonGraphic` — 주인공과 같은 칩 · 같은 흉상 · 같은 모습의 칩은 맨 뒤다(`HERO_TWIN`). **이름 있는 사람**(`ownFace` — 단계의 `who` · 장면의 사람 · 이름을 준 `people`)을 고를 때는 이 게임에서 이미 쓴 얼굴이 흉상 없는 맞는 칩보다도 뒤다(`REUSED`) — 이름 있는 두 사람이 같은 얼굴로 서지 않게. 이름 없는 무리(«농부» 여섯)는 전처럼 주민 칩을 고르게 다시 쓴다(성별이 다른 칩으로 넘어가지 않는다).
- `story/heroTwins.redressHeroTwins(project)`(출하 기본값에서 `fillPartyLooks` 바로 뒤) — **주인공의 모습은 맨 나중에 정해지므로** 그 뒤에 한 번 더 본다: 주인공과 같은 칩·같은 모습으로 선 사람을 사람 고르기로 다시 입힌다
  (모습을 말한 글이 없으면 지금 칩의 성별·나이를 지킨다). 걷는 그림의 방향·걸음은 그대로, 대화창의 얼굴 명령도 새 칩의 흉상(없으면 낱장 얼굴 · 그것도 없으면 이름표만)으로 바꾼다. 다시 돌려도 그대로.
  r3b-fun 의 대장장이: «푸른 머리 청년» → «중년 남성 주민». r3s-fun 의 시계공 마그다도 같은 칩이었다(같이 바뀐다).

### 다섯 보스와 길 위의 적 — 모의와 키보드 플레이

«전» = 고치기 전 빌더(9ebf49760b)가 지은 같은 명세를 지금의 잣대로 잰 것 · «후» = 이 브랜치(main c4ac59c884 를 합친 f15e86b741)가 지은 것. 모의 = `battleFitProbe.mts`(24판).
키보드 = 이 체크아웃의 플레이어에서 타이틀부터 엔딩까지 — 가장 센 피해 기술, HP 45% 아래에서 가장 센 회복약, 보스 앞에서 쉼터. `명령 n번(기술 + 약)`. 여러 줄은 여러 판(같은 값의 보스).

| 보스 | | HP · 공 | 모의의 기준 파티 | 모의 · 여느 플레이 | 모의 · 공격만·회복 없음 | 밴드 | 키보드 · 여느 플레이(기술 + 약) | 키보드 · 쉬고 와서 공격만 |
|---|---|---|---|---|---|---|---|---|
| A 폭주 고철병 (앞 보스) | 전 | 354 · 51 | Lv1(도착 1~3) · 약 7개 | 승률 100% · 5.7턴 · 약 0.6개 | 승률 96% · 남는 HP 28% | 밖: 5.7턴 < 6턴(짧다 — HP 는 올리지 않는다) · 약 0.6개 < 1개 | Lv1·HP 514/514: 명령 6번(5+1) 승 | — |
| A 폭주 고철병 (앞 보스) | 후 | 354 · 63 | Lv1(도착 1~3) · 약 7개 | 승률 100% · 6.4턴 · 약 1.3개 | 승률 88% · 남는 HP 12% | 안 | Lv1·HP 514/514: 명령 8번(6+2) 승 / Lv1·HP 514/514: 명령 7번(5+2) 승 | — |
| A 보일러 수호기 (앞 보스) | 전 | 354 · 40 | Lv2(도착 2~4) · 약 6개 | 승률 100% · 5.0턴 · 약 0.0개 | 승률 100% · 남는 HP 56% | 밖: 5.0턴 < 6턴(짧다 — HP 는 올리지 않는다) · 공격만으로 남는 HP 56% ≥ 50% · 약 0.0개 < 1개 | Lv2·HP 545/545: 명령 5번(5+0) 승 | — |
| A 보일러 수호기 (앞 보스) | 후 | 354 · 63 | Lv2(도착 2~4) · 약 5개 | 승률 100% · 6.4턴 · 약 1.2개 | 승률 100% · 남는 HP 23% | 안 | Lv2·HP 545/545: 명령 9번(6+3) 승 / Lv2·HP 545/545: 명령 6번(5+1) 승 | — |
| A 폭주 중앙 기관 (마지막 보스) | 전 | 382 · 41 | Lv2(도착 2~4) · 약 6개 | 승률 100% · 6.7턴 · 약 0.0개 | 승률 100% · 남는 HP 52% | 밖: 공격만 승률 100% > 10% · 약 0.0개 < 2개 | Lv2·HP 545/545: 명령 8번(7+1) 승 | — |
| A 폭주 중앙 기관 (마지막 보스) | 후 | 413 · 68 | Lv2(도착 2~4) · 약 4개 | 승률 96% · 10.8턴 · 약 2.8개 | 승률 4% · 남는 HP 0% | 밖: 10.8턴 > 10턴 | Lv3·HP 576/576: 명령 13번(10+3)(약 가운데 2개는 50짜리) 승 / Lv3·HP 576/576: 명령 14번(9+5)(약 가운데 2개는 50짜리) 승 | Lv3·HP 576/576: 명령 10번(공격 10) 패 |
| C 광산 감독의 유령 (앞 보스) | 전 | 390 · 78 | Lv2(도착 2~4) · 약 9개 | 승률 100% · 6.1턴 · 약 1.0개 | 승률 100% · 남는 HP 25% | 안 | Lv2·HP 268/545: 명령 11번(6+5) 승 | — |
| C 광산 감독의 유령 (앞 보스) | 후 | 390 · 85 | Lv2(도착 2~4) · 약 9개 | 승률 100% · 6.5턴 · 약 1.3개 | 승률 100% · 남는 HP 19% | 안 | Lv2·HP 501/545: 명령 10번(6+4) 승 / Lv2·HP 500/545: 명령 8번(5+3) 승 / Lv2·HP 504/545: 명령 8번(5+3) 승 | — |
| C 그림자 종지기 (마지막 보스) | 전 | 473 · 36 | Lv4(도착 4~5) · 약 8개 | 승률 100% · 6.5턴 · 약 0.0개 | 승률 100% · 남는 HP 58% | 밖: 공격만 승률 100% > 10% · 약 0.0개 < 2개 | Lv3·HP 576/576: 명령 6번(6+0) 승 | — |
| C 그림자 종지기 (마지막 보스) | 후 | 302 · 81 | Lv4(도착 4~5) · 약 7개 | 승률 100% · 10.0턴 · 약 2.3개 | 승률 8% · 남는 HP 1% | 안 | Lv3·HP 576/576: 명령 10번(7+3) 승 / Lv3·HP 576/576: 명령 9번(7+2) 승 | Lv3·HP 576/576: 명령 9번(공격 9) 패 |

- **쉬고 와서 «공격» 만 누르면 마지막 보스 둘 다 진다**(A 공격 10번 · C 공격 9번 — 지면 그 방의 입구에서 다시 선다). 고치기 전에는 감독이 약 0개로 이겼다(HP 576 → 327 · 576 → 293).
- **A 의 마지막 보스는 밴드 밖이다(길이).** 모의 10.8턴, 키보드 13·14번의 명령. 이 보스의 행동표에 «단단해지기»(방어 ×2, 네 턴 넘게)가 있어 껍질이 올린 방어(40 → 70)가 두 배로 먹힌다 — 모의 120판의 길이가 7~21턴으로 퍼진다.
  키보드 플레이는 상자로 가는 길에 불의 정령과 싸워 Lv3 로 도착했고, 그 레벨의 모의도 13.2턴이다. 밴드 안의 값은 찾지 못했다(줄: «밖: 10.8턴 > 10턴»).
- **C 앞 보스의 키보드 약(3~4개)은 밴드(1~3)보다 많다.** 쉼터가 길목의 돌 골렘 앞에 있어 보스 앞에는 HP 92% 로 선다 — 그 HP 로 잰 모의 120판의 약은 평균 2.5개다. 고치기 전에는 HP 580 의 골렘을 치르고 HP 49% 로 서서 약 5개를 썼다.
- **약.** 시작 약은 전과 같다(A 7 · C 9). A 의 키보드 플레이는 마지막 보스 앞에 상급 회복약이 1~3개 남았고(모의는 4개로 본다) 상자에서 얻은 50짜리 회복약 두 개를 같이 썼다.
- **길 위의 적**(모의 — 시작 파티의 여느 플레이): C 의 길목 셋(돌 골렘·베히모스·수호룡) HP 580 → 302 · 8.2~8.5턴·손실 52~55% → 4.2~4.3턴·8%. 키보드: 돌 골렘 명령 8번 → 4~5번.
  C 의 창백한 유령 손실 31% → 8%. A 의 길 위 적 넷은 전·후 같다(3.1~3.2턴 · 손실 8~13%). 두 게임 다 «맞추기 미완» 줄이 없다(다시 지은 판 — 전에도 없었다).
- 두 게임 다시 짓기: 끝맺음 관문이 짚은 문제 32 → 29 · 출하 차단 0 → 0 · 자동 플레이 2/2 → 2/2 · 정직한 플레이 2/2 → 2/2 · 없는 그림 줄 31 → 36(보스의 제 이름 넷 + 제어대).

### 명세 은행 전/후 (54게임)

`specBank.mts ab --base origin/main --jobs 4`(`heavy-run.sh`) · a = main c4ac59c884 · b = 이 브랜치(5c88a0b4cc — 첫 대조는 f15e86b741 로 돌렸고, 탐침·사람 고르기를 고친 뒤 b 를 다시 돌렸다) · `[pi-usage] input=0 cacheRead=0`. 수치는 그림을 보지 않은 것이다(화면 미검증 — 두 증거 게임만 키보드로 했다).

합계: 끝맺음 관문이 짚은 문제 196 → 193(좋아짐) · 화살표대로 걸어 못 닿음 692/2860 → 680/2847(좋아짐) · 출하 차단 10 → 10 · 게임 검사 막힘 39 → 39 · 자동 플레이 15/15 → 15/15 · 정직한 플레이 15/15 → 15/15 ·
없는 그림 줄 181 → 198(보스의 제 이름) · 이벤트 1084 → 1082 · 바깥 맵의 사람 106 → 105(같은 사람 둘이 하나로 — r3b-fun · r2t-fun) · 저장본과 내용까지 같은 이벤트 273 → 246(보스·길 위 적의 값과 사람의 칩이 달라졌다).

«나빠짐» 으로 표시된 줄과 까닭:

| 칸 | 게임 | 까닭 |
|---|---|---|
| 길이 밟는 칸/걷는 칸 (합계 3608 → 3564) | (첫 대조의 r3b-fun 309 → 216) | **탐침의 것이었다.** `storyCoherenceProbe pacing` 이 단계의 이벤트를 이름으로만 찾아, 앞 단계의 이벤트를 같이 쓰는 뒤 단계(«촌장 귀환»)를 건너뛰었다 — 마을로 돌아가는 걸음이 빠졌다. 탐침이 `built.eventId` 를 먼저 보게 고쳤고, 다시 돌린 대조에서는 309 → 309 다(이 줄에서 빠졌다) |
| 〃 | fun-w2 290 → 283 · fun-w3 231 → 225 · r2t-fun 316 → 294 · r3s-fun 286 → 275 | 단계의 자리가 옮겨졌다 — 두 배 그림의 보스가 트인 자리로 서고(8번), 그 그림이 덮는 칸이 «쓴 자리» 가 되어 같은 맵의 뒤 단계가 다른 칸을 고르고, 물건 앞의 고르기가 그 물건 위에 앉고(4번), 같은 사람의 두 단계가 한 자리가 됐다(3번 — r2t-fun 의 촌장). 단계를 차례로 잇는 가장 짧은 길이 6~22칸 짧아졌다. 걷는 칸은 같다 |
| 길 몫 — 길 칸/걷는 칸 (목적 탐침) | fun-w2 304 → 282 · r3b-fun 237 → 226 | 같은 까닭(fun-w2: 마지막 단계의 찾을 것이 (27,10) → (3,29) · r3b-fun: 촌장이 한 자리 + 보스가 다섯 칸 옮겨 섰다). jrpg-w2 · jrpg-x1 은 같은 까닭으로 늘었다(417 → 434 · 350 → 358) |
| 화살표대로 걸어 못 닿음 (합계는 좋아짐) | jrpg-w2 63 → 67 · jrpg-w3 62 → 67 · jrpg-x1 88 → 92 · r3s-fun 29 → 34 | 옮겨진 대상 둘레에서 탐침의 걷는 사람(화살표를 읽고 네 칸까지 누르고 다시 읽는다)이 오가며 지나친다: jrpg-w2 «샘의 정령» 1 → 4 · jrpg-w3 «왕의 제단» 1 → 6(벽 쪽의 제단 그림 위) · jrpg-x1 «되살아나는 샘» 1 → 7 · r3s-fun «기관 제어대» 1 → 5(벽의 공구 판) · «보일러 수호기» 0 → 3. 같은 까닭으로 줄어든 게임이 더 많다(fun-w2 67 → 54 · r2t-fun 40 → 32 · fun-w3 47 → 45). 화살표의 첫 걸음·벽·막힌 칸은 전·후 0 이다. r3s-fun 의 세 곳은 키보드로 닿았다. 탐침의 걷는 사람이 지나치는 것 자체(전 692곳)는 이 PR 이 고치지 않았다 |


**남은 것.** ① **A 마지막 보스의 길이**(위). 방어를 올리는 껍질은 보스 스스로 방어를 올리는 기술과 겹치면 길이가 퍼진다 — 껍질의 방어를 그 기술이 걸린 뒤의 값으로 재는 것이 다음 지렛대다.
② **기준 레벨은 «가장 낮게 도착» 하나다.** 길 위의 적을 다 잡고 온 판에게는 마지막 보스의 «공격만» 이 다시 이긴다(A Lv4 29% · C Lv5 58% — 밴드 줄의 «기준 밖의 값»). 피해식이 덧셈이라 방어를 올린 보스일수록 레벨 하나의 차이가 크다.
기준보다 낮게 도착한 판(C 의 키보드 플레이 — 닿으면 싸우는 길목 둘을 비켜 갔다)은 약을 하나쯤 더 쓴다.
③ **모의와 키보드의 약 수.** 앞 보스에서 키보드가 1~2개 더 쓰는 판이 있다(모의 1.2~1.3개 · 키보드 1~4개) — 보스가 «집중» 을 먼저 쓴 판, 쉼터와 보스 사이에 길목이 선 맵.
④ **진 뒤의 글과 자리.** C 에서 지면 «정신을 차리니 버들마을 광장이다» 가 뜨는데 서는 곳은 신전 입구다(모델의 글 ↔ 빌더의 «방 입구로 되돌리기»). 고치지 않았다.
⑤ `choiceAtThing` 은 글이 who 를 이름으로 부르거나 `on` 이 있을 때만 물건으로 본다 — 둘 다 없으면 물건 이름의 who 도 사람으로 선다.
⑥ 자동 플레이의 «막힘» 글은 가장 깊은 막다른 곳이 아니라 맨 위의 못 푼 조건(엔딩 이벤트)을 말한다 — 9번에서 모델이 헤맨 한 까닭. 그대로다.
⑦ 사람을 다시 입힐 때 성별·나이는 지금 칩의 것을 지킨다 — «시계공 마그다» 는 전에도 남자 칩이었고 지금도 남자 칩이다(모델이 `looks` 를 적지 않았다).
⑧ 껍질 찾기는 마지막 보스 하나에 20~35초가 든다(같은 보스·같은 파티는 한 번만).
⑨ **화살표대로 걷는 탐침의 «못 닿음»**(은행 680곳)은 그대로다 — 대상이 화면 안에 들어온 뒤 네 칸씩 오가며 지나치는 걸음이고, 대상의 자리가 바뀌면 게임마다 몇 곳씩 오르내린다.

## 직접 플레이 셋째 판에서 찾은 결함 (2026-11-14, r4d-fun 사막 · r4c-fun 버들항)

**왜.** 네 번째 확인 빌드 두 편(«재밌는 게임 만들어 줘.», Claude Sonnet 5.5 high)을 키보드로 타이틀에서 엔딩까지 해 보고 열다섯 가지를 적었다. 두 게임은 증거로만 썼다(손대지 않음).
명세는 은행에 넣었다(`spec-bank/r4d-fun.json` · `r4c-fun.json` — 은행 56편). 그림은 `~/claude-viz/av2-play-fixes-3.html`. 고친 규칙의 검사는 `test/aiV2PlayFixes3.test.ts`.
«앞» = main 의 빌더로 같은 명세를 다시 지은 것 · «뒤» = 이 변경의 빌더로 다시 지은 것(둘 다 모델 호출 0). 작은 실내가 화면의 1/3 만 채우는 것은 결함이 아니다(2026-11-14 오너 결정 — 바꾸지 않았다).

| # | 플레이어가 본 것 | 만든 코드 | 이제 빌더·런타임이 지키는 것 | 탐침(앞의 값 «에서» 뒤의 값) |
|---|---|---|---|---|
| 1 | 묘실의 박쥐에게 지면 맵 넷을 거슬러 게임 시작점에서 깨어났다 | `bossTalkBattles.bossDefeatReturns` 가 «그 맵 입구에서 다시» 를 도망 못 치는 전투에만 걸었다 | **청사진으로 지은 게임의 이벤트 전투는 모두 그 맵의 들어온 칸에서 깨어난다**(도망칠 수 있어도). 게임 오버 글은 깨어나는 곳을 이름으로 말하고 다른 장소를 말하는 문장은 뺀다(실제 맵 이름과 견준다). 이긴 뒤의 글은 이긴 갈래로 옮긴다. 조립 뒤에 한 번 더 돈다(`finish/stages/defeat-returns-late`). 청사진 없는 일은 손대지 않는다. 지는 갈래가 게임 오버로 가는 전투는 추격자 읽기에서도 여느 싸움이다(`project/chaserHiding` — `canLose` 만 보면 쫓는 길 적이 «숨을 곳이 필요한 추격자» 로 읽혀 그 맵에 출하 차단이 섰다) | r4d: 이벤트 전투 4 · 지면 게임 시작점으로 3 · 글에 깨어나는 곳 없음 4 에서 3 · 0 · 0. r4c: 9 · 4 · 9 에서 9 · 0 · 0 |
| 2 | 가로 13칸 보스 방 안에 쫓는 박쥐 — 스무 판 모두 잡혔다 | 세계 채우기가 경로(단계·보스·쉼터)보다 먼저 돌아 그 자리를 몰랐다 | **보스 방에는 돌아다니는 적이 없다**(`place/storyWays.isBossRoom` — 실내 종류이거나 방 한 칸 넓이인 맵에 도망 못 치는 싸움이나 쉼터가 섰거나, 청사진의 싸우는 단계가 그 방을 쓴다). 사람·찾을 것·자물쇠 단계만 있는 방의 적은 그대로 서고 보스 밴드가 «피할 수 없는 전투» 로 센다(위험한 장소의 작은 동굴이 비지 않게 — `test/aiV2World` 가 지킨다). 넓은 맵에서는 들어오는 칸과 단계·보스·쉼터 사이의 가장 짧은 길을 알아채는 거리 안에서 지켜보는 적만 다른 자리로 옮긴다(`foeOnStoryWay` · `worldPopulate.clearFoesFromStoryWays`, 끝맺음 `step-foes`) | r4d: 돌아다니는 적 3 · 방 안 1 에서 2 · 0. r4c: 4 · 0 에서 4 · 0 |
| 3 | 쉬고 온 Lv2 가 마지막 보스를 약 0개로 «공격» 만 눌러 이겼다(7판 5승) | 밴드가 «공격만» 을 가장 낮게 도착하는 레벨 하나로만 막았다 | 아래 「보스 밴드 — 셋째 교정」 | 아래 표 |
| 4 | 곁 퀘스트 «누르의 물동이» 가 영영 «진행 중 (0/2)» (r4c «사라진 비둘기» 도) | 엔진은 조건이 맞는 마지막 페이지를 돌린다. 들를 곳인 사람이 제 의뢰의 주인이기도 하면 뒤에 붙은 제안·진행 페이지가 늘 이겼다 | **단계 페이지(시작됨 + 그 단계 아직)가 열려 있는 동안 그 뒤의 페이지는 돌지 않는다**(`project/quest/questHost.settleQuestStepPages` — 뒤 페이지에 «그 단계가 열려 있지 않다» 조건을 더한다. 페이지 자리는 그대로). 모델 없는 검사 `qa/gameCheck/questPlay.ts` 가 단계 의뢰마다 완료 스위치까지 걸어 본다 — 은행의 «곁 퀘스트를 걸어서 끝낼 수 있음» 칸 | r4d: 곁 퀘스트 3 · 끝낼 수 있음 2 에서 3 · 3. r4c: 3 · 2 에서 3 · 3 |
| 5 | 술탄 = 대신(같은 흉상), 라일라 = 사미르 = 오마르(같은 칩), 카림이 젊은 여성, 가게 주인이 장로의 얼굴 | 사람 고르기의 «이름으로 돌려 고르는 단»(+1000)이 «이미 쓴 칩»(+260)보다 무거웠다. 주인공 쌍둥이 다시 입히기가 다른 사람과 같은 칩을 입혔다. 가게·여관 주인은 낱말 질의의 첫 칩이었다 | 아래 「이름 있는 사람의 칩 — 단을 섞지 않는다」 | r4d: 같은 칩 묶음 3 · 같은 얼굴 묶음 2 에서 0 · 0. r4c: 1 · 1 에서 0 · 0 |
| 6 | 노래로 4-1-7-2 를 푸는 퍼즐 옆에 「4172」 를 적은 «번호 쪽지» | 빌더는 글에 번호가 글자 그대로 있어야 «알려 줬다» 로 봤다 | **읽는 법 한 곳**(`project/codeReading.codeReadable(code, groups)`): 통째로 · 조각을 이어서 · 자리별로 겹쳐서 · 한 사람의 말에 차례로 나오는 수 낱말. 경로 빌더(쪽지를 덧붙일지) · 사슬 빌더의 경고 · 번호 맞추기 · 정직한 플레이가 같은 잣대를 쓴다. 아무 글에서도 답이 안 나올 때의 쪽지는 그대로 | r4d: 답을 적은 빌더 쪽지 1 에서 0 |
| 7 | «상태» 쪽의 HP 줄이 거의 안 보인다 | 설명 줄의 글자색이 유리 창의 흰색으로 고정 | 설명 줄은 그 메뉴 스킨의 글자색(`--status-edge-ivory`)을 쓴다 — 규칙은 runtime 표면의 `statusMenuEdgeDock.css` 에 산다(database 표면의 시트는 그 토큰을 못 쓴다: `check-css-surfaces` R4. 같은 선택자 · 바로 뒤 차례). 의뢰 목록의 설명 줄은 main 의 #4718 이 지웠다 | UI 모습 13벌 × 화면 8(메뉴 · 스킬 · 상태/파티 · 임무 목록 · 임무 · 상점 첫 화면 · 상점 목록 · 못 사는 줄을 고른 목록) · 글자 칸 1529: 대비 3:1 아래 4(handheld · soft 의 HP 줄 1.06, rm2003 상점의 못 사는 값 2.9 두 화면) 에서 0 |
| 8 | 크림 메뉴 게임에서 가게만 청색 도트 창 · 시작 돈 100G 로 가장 싼 회복약(105G)을 못 산다 | 도트 비교 상점은 늘 청색 창. 시작 돈 채우기는 돈이 0 일 때만 돌고 «가장 싼 약»(해독초)으로 쟀다 | **상점은 메뉴와 같은 판이다**(`project/uiLook.shopSurfaceForMenu`: 수첩은 paper · 여행 창은 cream · 따뜻한 파티 창은 navy · 작업대·시트는 glass, 그 밖은 청색 그대로. 윈도스킨 게임은 윈도스킨 그대로). 배치는 같다(`styles/runtime/shop.css` 끝) — 처음에는 색 변수만 바꿨고, r5 뒤에 화면 글꼴 메뉴의 상점은 틀·글꼴·커서도 맞췄다(아래 «확인 빌드 r5»). **첫 상점의 가장 싼 HP 회복약 하나를 못 사는 시작 돈이면 그 약 둘 값으로 올린다**(10 단위 올림 · 100~300 · 약 하나 값보다는 늘 많게 — `healingAccess.ensureStartingGold`) | 상점 판: 13벌 모두 blue 에서 paper 3 · cream 2 · navy 2 · glass 4 · blue 1 · 윈도스킨 1. 시작 돈: r4d 100G 에서 210G · r4c 100G 에서 210G |
| 9 | 엔딩의 서술 줄이 술탄의 흉상 아래에 떴다 | 흉상 걸기가 갈래 하나를 지난 뒤의 «모름» 을 «얼굴 없음» 으로 넘겼다 | 갈래 뒤에는 얼굴을 모르는 채로 넘긴다 — 갈래 뒤의 첫 서술 줄 앞에서 얼굴을 지운다(`speakerBust` · `eventCompile.placeSpeakerFace` 같은 규칙) | r4d: 서술 줄이 얼굴 아래에 뜰 수 있는 자리 8 에서 0 |
| 10 | 잠긴 길의 안내가 아직 못 본 보스와 그 방의 이름을 말한다(«… 「미라 수호자」에게 말을 걸어 보자») | `blueprintPathGates` 가 앞 단계의 종류를 보지 않았다 | 앞 단계가 싸움이면 필요한 것만 말한다(«샘의 심장이 있어야 이 길로 갈 수 있을 것 같다.»). 말 단계 뒤의 문은 그 사람을 가리키게 두었다가 r5 뒤에 걷었다(아래 «확인 빌드 r5» — 지금은 어느 길목도 사람·물건을 가리키지 않는다). **잠긴 글에 «먼저 …» 를 붙이는 끝맺음(`pointLockedPagesIn`)도 싸워서 얻는 것이면 그 상대를 가리키지 않는다**(문 · 잠긴 장치 · 종) — 처음 고친 판에서는 이 단계가 뺀 줄을 둘째 줄로 다시 붙였다(은행의 다시 지은 판에서 찾았다) | 다시 지은 판의 잠긴 글에서 붙인 줄을 걷고 다시 붙이면, 싸움 상대를 가리키는 «먼저 …» 줄이 r4d 5 에서 0 · r4c 4 에서 0 · r3s 4 에서 1(같은 방의 보스 잠김 글) |
| 11 | 시작 목표가 게임의 목표 문장 통째(113자 — 목표 칸에서 잘림) | `stepObjectives` 가 시작 목표로 `playerGoal` 을 썼다 | 시작 목표는 첫 단계의 목표 줄이다. 목표 줄이 없을 때만 게임의 목표 문장 | r4d: 113자 에서 40자 |
| 12 | 메뉴 «스킬» 쪽의 주인공 설명이 «없음» | 자리표시 별명을 그대로 보였다 | 별명이 «없음» 이면 «스킬 목록을 봅니다» | r4d 를 띄운 «스킬» 화면(그림) |
| 13 | 같은 사람 앞의 안내가 «Z 대화» 였다가 «Z 조사» 로 바뀐다 | 페이지의 맨 위 명령만 봤다 — 조건 갈래로 시작하는 의뢰 페이지와 서술 한 줄만 남은 «끝난 뒤» 페이지는 «조사» | 보이는 인물이 **그 이벤트의 어느 페이지에서든**(갈래 안까지) 이름 붙은 대사로 말하면 «Z 대화»(`player/zoneFeedback.interactionPromptLabel(page, event)`). 말한 적 없는 물건은 «Z 조사» | 한 사람 안에서 두 낱말이 섞이는 사람 — r4d 3 에서 0 · r4c 4 에서 0(말 거는 사람 12 · 8) |
| 15 | (r4c) 레트로 메뉴의 명령이 여덟이라 «설정»·«타이틀로» 가 돈·시간 칸 위에 겹친다 | 명령 창의 높이가 128px 고정 | 높이를 명령 수로 잡는다(`--legacy-dock-h` — 일곱까지는 전과 같은 128px). 돈·시간 칸은 그 아래 | r4c 를 rm2003 모습으로 띄운 앞뒤 화면(그림) |

### 보스 밴드 — 셋째 교정: «공격만» 은 도착할 수 있는 높은 레벨까지 막는다

둘째 판의 «남은 것 ②» 가 그대로 났다: 밴드는 가장 낮게 도착하는 레벨로만 «공격만» 을 막았고, 막는 가장 작은 한 대를 고르므로 한 레벨 위에서 뒤집혔다(r4d «미라 수호자» — Lv1 6% · Lv2 38% · Lv3 99%).

- **기준 레벨**(가장 낮은 도착)은 피할 수 없는 전투를 센다: 도망 못 치는 길목·앞 보스에 더해 단계로 가는 길을 지켜보는 적(`storyWays`).
- **마지막 보스의 «공격만» 은 `BossParty.threatLevel` 로 잰다** — 가장 높게 도착하는 레벨(기준 + 2 까지)부터 껍질을 찾고, 여느 플레이가 밴드 안인 값이 없으면 한 레벨씩 내린다. **밴드가 먼저다.** 여느 플레이의 밴드는 전처럼 기준 레벨로 잰다.
- 기준 레벨 위를 막을 때 고른 값은 96판으로 다시 확인하고 통과할 때까지 한 단씩 올린다(24판으로 고른 값은 운 좋게 통과한 값이었다). **HP 는 올리지 않는다**(r4d 의 보스는 HP 454 · 공 90 · 방 28 에서 HP 325 · 공 81 · 방 86 — 방어를 올리고 HP 를 내리는 껍질 그대로. r4c 의 보스는 앞뒤 같은 값이다: HP 302 · 공 81 · 방 118).
- **껍질을 받기 전에 기준 파티의 여느 플레이도 96판으로 확인한다**(24판으로 먼저 거른다) — 떨어지면 다음 껍질 · 다음 레벨로 내려간다. 마지막 보스의 밴드 줄과 길이 다듬기도 같은 판 수로 잰다.
  왜(2026-11-15 은행 jrpg-w3 «갈증의 망령»): Lv3 의 «공격만» 까지 막는 껍질(방 28 에서 62)이 24판 100% 로 뽑혔는데 300판에서는 쉬고 온 Lv2 · 약 2개의 여느 플레이가 92% 였다(약 0개면 6%).
  자동 플레이가 기준 파티 그대로 서서 보스 HP 70 을 남기고 졌다(엔딩 도달 1/1 에서 0/1). 지금은 방 28 · Lv2 의 여느 플레이 99%(8.0턴) · «공격만» Lv2 5% · **Lv3 90%(못 막는다 — 줄의 «기준 밖의 값»)**. r4d · r4c 의 값은 그대로다.
- 밴드 줄: `… 공격만·회복 없음(쉬고 온 LvN 까지) 승률 …`. 못 막은 레벨의 값은 «기준 밖의 값» 에 적는다.

모의 300판(`seed 11`, 쉬고 온 풀 HP · 여느 플레이 = 기술·공격, HP 45% 아래에서 약):

| 보스 | | Lv | «공격만·회복 없음» 승률 | 여느 플레이 |
|---|---|---|---|---|
| r4d 미라 수호자(마지막 · HP 454 · 방 안의 박쥐까지 이기고 도착 Lv2~3) | 앞 | 1 · 2 · 3 | 6% · 38% · 99% | 100% · 9.6턴 · 약 3.5개 / 9.1턴 · 3.1개 / 7.6턴 · 1.6개 |
| 〃 (HP 325 · 약 3개 · 방 안의 적이 걷혀 도착 Lv1~2) | 뒤 | 1 | 0% | 100% · 9.1턴 · 약 2.7개 |
| 〃 | 뒤 | 2 | 8% | 100% · 8.9턴 · 약 2.5개 |
| 〃 | 뒤 | 3(도착 밖) | 81% | 100% · 7.6턴 · 약 1.4개 |
| r4c 종지기의 그림자(마지막 · 도착 Lv4~5 · HP 302) | 뒤 | 4 | 11% | 100% · 10.0턴 · 약 2.4개 |
| 〃 | 뒤 | 5 | **45%** | 100% · 5.8턴 · 약 0.4개 |

**r4c 의 Lv5 는 못 막았다.** Lv5 를 막는 껍질에서는 Lv4 의 여느 플레이가 밴드를 넘는다(11.6턴) — 밴드가 먼저라 Lv4 의 값으로 내려왔고, 줄에 «쉬고 온 Lv5 의 공격만 승률 44%» 가 «기준 밖의 값» 으로 남는다.
피해식이 덧셈(`위력 + 능력/2 − 방어/2`)이라 방어를 올린 보스일수록 레벨 하나의 차이가 크다. 도착 레벨의 폭이 한 레벨이고 높은 쪽이 Lv5 인 보스에서 두 조건이 함께 서는 값이 없었다.

### 이름 있는 사람의 칩 — 단을 섞지 않는다

`place/people.pickPersonGraphic(project, map, role, looks, ownFace)` 의 벌점은 두 벌이다. 이름 없는 무리(`CROWD`)는 전과 같다. **이름 있는 사람**(`NAMED` — 단계의 `who` · 장면의 사람 · 이름을 준 `people` · 빌더가 세우는 가게·여관 주인·떠돌이 상인)은 아래 차례가 서로 섞이지 않는 크기다(질의 차례 +100 · 이름으로 돌려 고르는 단 +1000 보다 모두 크다):

이 게임에 안 선 맞는 칩(나이가 가까운 쪽 1200 · 성별 쪽으로 기운 정도 1600) · 이미 선 칩(같은 흉상 포함, 6000) · 다른 화풍(12000) · 말하지 않은 차림(24000) · 말한 성별·나이와 어긋난 칩(48000) · 주인공과 같은 모습(96000).

- **나이는 칩과 그 칩이 데려오는 흉상 둘 다로 잰다**(두 단 넘게 어긋나면 어긋난 칩 — 게임 검사가 읽는 얼굴 표 `assets/faceLooks` 를 같이 읽는다). 칩은 «중년 여성 주민» 인데 흉상은 «젊은 여성» 인 칸이 있다.
  왜(2026-11-15 은행 r2t-fun): 노인 칩 둘이 이미 선 주점에서 «노인» 요른이 그 칩으로 섰고 게임 검사가 «나이 든 인물인데 젊은 얼굴» 을 짚었다(관문 줄 19 에서 20). 지금은 «대머리 남성 주민»(촌장과 나눠 쓴다 — 맞는 안 선 칩이 없다).

- **세계의 옷**(`place/world` `dress`): 사막 세계에서는 «이국적» 칩이 그냥 주민이다 — 차림 벌점을 받지 않고 주민 무리에도 든다.
- **역할 낱말**: 우두머리·대장 = 남성 아저씨, 대신·재상 = 귀족, 술탄·황제 = 왕, 찻집·주막 주인 = 주인, 청년 = 남성 쪽. «왕» 은 «여왕·왕비» 에 걸리지 않는다.
- **칩 낱말**(`assets/charsetQuery`): 머리 꼬리표(금발·파란 머리)와 시트 갈래 낱말(주인공)은 차림이 아니다 — «찻집 주인» 이 «청년 용사» 칩을 받던 까닭.
- **주인공의 모습은 청사진을 쓸 때 정한다**(`tools/verbs/blueprint` 가 `fillPartyLooks` 를 부른다 — 그 쪽지는 진행 줄에만 적고 도구 결과에는 싣지 않는다. 쓴 칸은 단계의 쓰기 장부 `stageWrites` 에 적어 출하 관문이 «요청에 없는 배우 변경» 으로 짚지 않는다) — 뒤에 서는 사람들이 주인공을 피한다. 끝맺음의 다시 입히기(`heroTwins.redressHeroTwins`)는 새 칩이 이 게임의 다른 사람과 같은 얼굴이면 입히지 않고 «… 그대로 둔다 — 이 게임에 안 선 맞는 칩이 없다» 를 적는다(쌍둥이를 지우려고 다른 쌍둥이를 만들지 않는다).
- **모델이 말할 자리**: `write_blueprint` `steps[].looks`(그 사람의 성별·나이 — «old woman · young man»). 사슬 빌더와 다시 입히기가 그것을 지킨다. 모델이 읽는 글은 이 칸의 설명 한 줄(+100자 — 지시문 카드는 그대로). 낱말 목록으로 이름에서 성별을 짐작하지 않는다.
- 기존 시험이 고정한 값 28줄 가운데 이름 있는 사람 3줄만 달라진다(모두 기존 단언을 지킨다).

### 두 증거 게임 다시 짓기 — 은행의 자로

`specBank.mts run --only r4d-fun,r4c-fun` 을 두 빌더로(앞 = main a342bfd293 · 뒤 = 이 브랜치) · 둘 다 `[pi-usage] input=0 cacheRead=0` · `--diff`. 수치는 그림을 보지 않은 것이다(화면 미검증).

끝맺음 관문이 짚은 문제 21 에서 20 · 출하 차단 0 에서 0 · 게임 검사 막힘 0 에서 0 · 자동 플레이 2/2 에서 2/2 · 정직한 플레이 2/2 에서 2/2 · 곁 퀘스트를 걸어서 끝낼 수 있음 4/6 에서 6/6 · 없는 그림 줄 27 에서 27 · 이벤트 124 에서 122(번호 쪽지 · 묘실의 박쥐).
저장본과 내용까지 같은 이벤트 76/126 에서 50/126(사람의 칩 · 지는 갈래 · 의뢰 페이지의 조건이 달라졌다) · 저장본과 타일이 같은 맵 13/16 에서 12/16(태양 피라미드의 장식 60칸 — 까닭은 좇지 않았다. 걷는 칸 731 에서 726).

«나빠짐» 표시는 한 줄이다: `화살표대로 걸어 못 닿음: r4d-fun(37/201(18.4%)→39/174(22%))`. 번호 쪽지가 없어져 그 대상의 두 곳이 빠졌고, 태양 피라미드에서 탐침이 고르는 출발 칸이 달라졌다(걷는 칸이 달라 «고르게 열 곳» 이 다른 칸이다).
못 닿은 아홉 곳 가운데 일곱 곳은 같은 출발 칸으로 main 판을 걸어도 못 닿는다(묘실 문 쪽 다섯 가운데 넷 · 모래문 쪽 넷 가운데 둘 — 나머지 하나는 main 판에서 쪽지가 서 있던 칸이다). 대상 앞에서 네 칸씩 오가며 지나치는 걸음이고(둘째 판의 «남은 것 ⑨»), 화살표의 첫 걸음 · 벽 · 막힌 칸은 앞뒤 0 이다.
재생에서만 나는 것: 기록된 모델 호출 넷(`read_story_script` S9 · `rewrite_dialogue` 둘 · `lint_dialogue`)이 지금 판에서는 실패한다 — 번호 쪽지 단계가 없어 장면 번호가 하나씩 당겨졌다. 같은 까닭으로 `sw_…_4172_solved_6` 깃발 줄이 하나 생긴다(기록된 `patch_event_page` 가 옛 번호의 스위치를 쓴다).

### 명세 은행 전/후 (56편 · 2026-11-14) — 나빠진 줄과 까닭

`specBank.mts ab --base origin/main`(a = main a342bfd293 · b = 이 브랜치) · 모델 호출 0(`[pi-usage] input=0 cacheRead=0`) · 수치는 그림을 보지 않은 것이다(화면 미검증).
좋아진 칸: 곁 퀘스트를 걸어서 끝낼 수 있음 20/41 에서 31/41 · 할 일 막힘 88 에서 86 · 없는 그림 줄 225 에서 218. 출하 차단 10 에서 10.
b 쪽의 처음 여섯 판(fun-v2 · jrpg-w1 · fun-w1 · jrpg-v2 · jrpg-w3 · r3b-fun)은 «보스 방» 으로 좁히기 전의 빌더로 재생돼, 그 여섯만 좁힌 빌더로 다시 재생했다(`bank-redo` — jrpg-w3 의 값은 같았다).

도구가 찍은 «나빠진» 줄과 읽은 까닭(넷은 이 브랜치의 탓이라 고쳤다 — 고친 뒤의 값은 지은 판을 메모리에서 다시 맞춘 탐침의 것이고, **은행을 다시 돌리지는 못했다**: 박스의 디스크가 모자라 재생을 멈췄다):

| 줄 | 까닭 | 한 일 |
|---|---|---|
| `끝맺음 관문이 짚은 문제: jrpg-w3(11→15)` · `게임 검사 막힘: jrpg-w3(0→1)` · `자동 플레이 엔딩 도달: jrpg-w3(1/1→0/1)` · `정직한 플레이 엔딩 도달: jrpg-w3(1/1→0/1)` · `할 일 끝/전체: jrpg-w3(20/24→20/25)` | 이 브랜치의 3번 — 마지막 보스의 껍질이 아슬아슬한 값으로 뽑혔다(위 「보스 밴드」) | 고쳤다. 탐침: 자동 플레이 엔딩 도달 |
| `끝맺음 관문이 짚은 문제: r2t-fun(19→20)` | 이 브랜치의 5번 — «노인» 이 젊은 얼굴의 칩으로 섰다(위 「이름 있는 사람의 칩」). 같은 판에서 시작 목표의 출하 줄 하나는 없어졌다(11번) | 고쳤다. 탐침: 노인 얼굴의 칩 |
| `잠김 글이 틀린 선행 조건을 말함: r3s-fun(0/36→1/36)` | 탐침의 오독 — «기관실 통행증이 있어야 …» 는 열림 조건인 물건을 말하는데 물건 이름 안의 «기관» 이 다음 단계의 낱말로 읽혔다 | 탐침을 고쳤다(`storyCoherenceProbe`). 0/36 |
| `화살표대로 걸어 못 닿음: jrpg-w2(65/201→67/201)` | 갈대항구가 다른 씨앗으로 지어졌다(map_beodeul_coast_13024 · 92×44 에서 59892 · 84×38). 마을 씨앗은 프로젝트에서 나오고, 주인공의 모습을 청사진 때 정하면서 그 시점의 프로젝트가 달라졌다(main 의 재생 셋은 값이 같다 — 잡음이 아니다) | 그대로 둔다. 같은 빌더의 다른 뽑기다 — 그 뽑기에서 들어가지는 건물이 1/14 에서 0/13 |
| `화살표대로 걸어 못 닿음: jrpg-w3(67/267→68/267)` · `r4d-fun(37/201→39/174)` | 묘실의 돌아다니는 적 · 번호 쪽지가 없어져 탐침이 고르는 출발 칸이 달라졌다(위 「두 증거 게임」) | 그대로 둔다 |

### 확인 빌드 r5 — 다시 나온 셋과 새 결함 (2026-11-15, r5a-river 강가 마을 · r5b-port 포구 읍)

**왜.** 다섯 번째 확인 빌드 두 편(Sonnet 5.5 high)을 VM 에서 엔딩까지 해 보니 위 표의 5 · 8 · 10 이 그대로 보였고 새 결함이 더 나왔다(`~/claude-viz/av2-confirm-r5-play.html` «플레이에서 찾은 조수 결함»).
세 수정은 빌드에 들어 있었다(그 빌드의 머리 49fe7883f 가 이 가지의 357c6c17e 까지를 품는다) — 코드가 안 돈 것이 아니라 **고친 범위가 좁았다**. 두 편의 명세는 은행에 넣었다(`spec-bank/r5a-river.json` · `r5b-port.json` — 은행 58편). 시험은 `test/aiV2PlayFixes3R5.test.ts`.

| 위 표의 줄 | r5 에서 본 것 | 까닭 | 이제 지키는 것 |
|---|---|---|---|
| 10 잠긴 글 | «아직 물레강 선술집으로 갈 때가 아니다. 먼저 남동쪽의 「어부 도윤」에게 말을 걸어 보자.» · «(생선장수는 아직 할 말이 없는 듯하다. 먼저 「촌장」에게 말을 걸어 보자.)» · «먼저 쉼터 결정 서쪽의 「창고 자물쇠」를 살펴보자.» | 10번은 **앞 단계가 싸움일 때만** 그 줄을 뺐다(«말 단계 뒤의 문은 전처럼 그 사람을 가리킨다» 고 적어 두었다). r5 의 길목은 모두 사람·물건 단계 뒤였다 | **잠긴 글은 «왜 아직인가» 만 말한다.** 단계의 기본 잠김 글에서 앞 단계 안내를 뺐다(`blueprintPath` — `playerLines.lockedHint` 는 지웠다): 사람은 «(○○은 아직 할 말이 없는 듯하다.)», 물건·자물쇠는 사슬 빌더의 기본 글. 순서 문(`lockStepOrderDoorsIn`)은 한 줄(«아직 ○○으로 갈 때가 아니다.» · «○○이 있어야 이 길로 갈 수 있을 것 같다.»). 끝맺음 `pointLockedPagesIn` 은 청사진으로 지은 게임에는 아무 줄도 붙이지 않는다(«쉼터 결정 서쪽의 …» 도 여기서 나왔다). 어디로 갈지는 「현재 목표」 줄의 일이다. 모델이 직접 쓴 잠김 글과 추리 게임의 단서 안내(`mysteryClues`)는 그대로 |
| 5 얼굴 | «젊은 여자 주모» 가 노파 · 밭의 «농부 말순» 과 집 안의 «농부 말순 (집)» 이 다른 얼굴 · 회관 서기와 등대지기가 한 얼굴 · «영감» 등대지기가 젊은 콧수염 | ① 칩 검색 낱말 표가 «젊은» 을 몰라 성별만 읽혔고, 젊은 여성 칩이 이미 선 뒤라 노파 칩이 «맞는 안 선 칩» 이었다. ② `add_people` 은 같은 **맵**의 같은 이름만 같은 사람으로 봤다 — 다른 맵의 같은 사람은 «이미 선 칩을 피하는 단» 에 걸렸다. ③ 역할을 못 알아들은 이름은 «주민» 꼬리표 칩만 돌려 고른다 — 주인공을 뺀 넷이 서면 같은 칩을 다시 썼다(안 선 노파 칩은 후보에 없었다). ④ 등대지기의 나이는 어느 호출에도 없었다(다른 사람의 대사 «등대지기 영감» 뿐). 두 편의 청사진 쓰기 7번 가운데 `steps[].looks` 를 채운 것은 0번이다 | ① 낱말 표에 «젊은»(청년) · «늙은»(노인). ② **게임 어디에든 같은 이름이 서 있으면 그 칩으로 세운다** — 이름 끝의 괄호는 선 자리일 뿐이다(`place/people.personKey` · `standingChipOf`; 단계의 사람 `story/personName` 도 같은 열쇠). ③ 이름 있는 사람은 주민 칩 뒤에 차림 꼬리표 없는 그냥 사람 칩(노파)을 잇는다 — 주민 칩이 다 선 뒤 같은 얼굴 둘이 되기 전에 선다. ④ 는 못 고쳤다(아래 «남은 것 ⑦») |
| 8 상점 | 판은 남색인데 도트 글꼴 · 굵은 테 · 손가락 커서 | 8번은 색 변수만 바꿨다(«배치·글꼴은 같고 색 변수만 바꾼다») | **화면 글꼴을 쓰는 메뉴(일지 · 남색과 금 · 유리)의 상점은 틀·글꼴·커서도 그 메뉴의 것**: 화면 글꼴(본문 9px · 작은 글 7px — 메뉴의 크기) · 테 1px · 모서리 5px · 고른 줄 강조(손가락 없음). 도트 글꼴 메뉴(field-list)의 상점과 청색 창 계열은 그대로(`styles/runtime/shop.css` 끝 — 플레이어 안의 게임 화소 틀 규칙이 도트 글꼴을 더 높은 순위로 박고 있어 같은 자리에서 바꾼다) |

새로 찾은 것:

| 본 것 | 까닭 | 이제 지키는 것 |
|---|---|---|
| «강의 주인 두꺼비» 와의 전투 이름이 «깊은 곳의 마왕» | `add_boss_encounter` 가 동굴 빌더의 보스전을 물려받을 때 이벤트 이름만 바꿨다 | 그 싸움만 쓰는 무리면 무리와 앞장선 적을 보스의 이름으로 부른다. 새로 세우는 보스가 다른 싸움과 무리를 나눠 쓰면 그 보스의 이름을 단 사본을 만들어 쓴다 — 나눠 쓰는 무리의 이름은 건드리지 않는다(`sceneVerbs.nameFightAfter`) |
| «밀수꾼 두목» 이 낫 든 망령 | 적 낱말 표(`dungeonFoes.FOE_WORDS`)에 사람인 적이 없어 돌려 고른 «어둠 망령» 이 섰다 | 산적·도적·밀수·해적… 은 복면 산적 그림을 가리킨다. 두꺼비는 그릴 그림이 없다(«남은 것 ⑧») |
| 메뉴의 «현재 목표» 가 맨 처음 글 · 같은 때 필드 줄은 다음 할 일 | 모델이 시작 목표와 같은 글을 그 사람의 이정표 뒤에 걸어, 그 사람의 곁 의뢰를 끝내자 목표가 처음으로 돌아갔다. 필드 줄은 한 번 뜬 글을 건너뛰고 메뉴·저장은 마지막 글을 읽어 두 화면이 달랐다 | `set_objective` 는 시작 목표와 같은 글을 이정표 뒤에 걸지 않고 돌려보낸다(`judge/objectivePlan`). 필드 줄도 마지막에 걸린 목표를 따른다(`player/zoneFeedback` — 목표는 사건이 아니라 상태다) |
| 레버로 치우는 «막힌 바위» 가 넓은 바닥 한 칸 — 레버 없이 상자·쉼터·보스에 닿는다 | 계획 자리의 관문(`dungeonTools.placeLeverGate`)은 통로 상자가 있을 때만 폭 전체를 막고 길이 끊기는지 보지 않았다 | 막이의 이웃 칸들이 서로 닿으면 그 자리를 접는다(`blockCutsPath`) — 좁은 목을 찾는 길(`placeChokeLever`)이 이어 받는다 |
| «정신을 차리니 「수로 동굴 입구」 입구다.» | 깨어나는 글이 지도 이름 뒤에 «입구» 를 붙였다 | 이름이 «입구» 로 끝나면 붙이지 않는다 |
| «의뢰 '멈춘 물레방아'을 완수했다!» 가 의뢰인의 이름표 밑에 | 의뢰의 기본 완료 글이 의뢰인의 말로 나가고 조사가 고정이었다(`project/quest/questCompiler`) | 기본 완료 글은 서술 줄, 조사는 제목의 받침을 따른다(수락 물음도). 작성자가 쓴 완료 글은 그 사람의 말 그대로 |
| 제목이 두 줄로 접혀 둘째 줄과 부제가 겹친다 | `textWrap: balance` 가 줄바꿈까지 켜는 단축 속성이라 한 줄로 어림한 제목의 `nowrap` 을 풀었다 | 한 줄이면 `nowrap`, 두 줄 이상일 때만 `balance`(`player/titleScreen`) |
| 사람을 그린 서술 줄이 그 사람의 이름표와 얼굴 밑에(«등대지기는 … 고개를 떨구고 있다.») | 괄호로 시작하는 줄만 서술로 봤다 | 그 사람을 이름으로 부르며 시작해 평서형으로 끝나는 줄은 서술이다(`playerLines.sayAs`). 고르기의 답 글 설명에 «(» 로 서술을 쓸 수 있음을 적었다(+23자) |
| 실내 이름 «물레강 주막» 이 조선 주막을 가져오려다 거절 | 장소 이름의 낱말이 문화권을 바꿨다 | 이미 지은 맵이 조선 칩셋이 아니면 이름의 낱말로는 바꾸지 않는다(요청 원문·style 이 말한 조선은 따른다 — `builders/joseon.localizeCultureSpec`) |

**두 편을 다시 지어 견준 값**(VM · `vm-qa` 의 은행 길 · 앞 = 그 확인 빌드의 머리 49fe7883f · 뒤 = 이 가지 · 모델 호출 0 · 수치는 그림을 보지 않은 것): 잠긴 글에서 다른 사람·물건을 가리키는 줄 (가) 4 · (나) 4 에서 0 · 0 · 주모 선이가 노파 칩(people1#7)에서 젊은 여성 칩(people1#3) · «농부 말순 (집)» 이 밭의 말순과 같은 칩(people1#5) · 회관 서기가 등대지기와 나눠 쓰던 콧수염 칩(people1#4)에서 노파 칩(people1#7) · «밀수꾼 두목» 의 그림이 어둠 망령에서 복면 산적 · 레버 관문이 넓은 바닥의 바위 (20,9)(길을 끊는가 false)에서 좁은 목의 바위 셋 (24~26,15)(true) · 깨어나는 글 «…「수로 동굴 입구」 입구다» 에서 «…「수로 동굴 입구」다.» · 의뢰 완료 글이 이름표에서 서술로(조사는 받침대로) · 그 사람을 그린 줄의 이름표 (나) 1 에서 0 · 시작 목표와 같은 글이 걸린 이벤트 (가) 1 에서 0. 은행 표: 끝맺음 관문이 짚은 문제 40 에서 39 · 청사진 걷기 막힘 3 에서 2 · 곁 퀘스트가 본편 목표를 바꿈 7 에서 3 · 화살표대로 걸어 못 닿음 103/282 에서 77/278.

**이 대조의 마을 쪽 값은 이 가지의 것이 아니다**(들어가지는 건물 5/16 에서 0/17 · 역할 있는 건물 5/16 에서 1/16). 그 확인 빌드(`agent/confirm-r5`)는 main 에 아직 없는 마을 가지 다섯(`beodeul-village-kinds` · `village-ground-by-rank` · `beodeul-grass-variety` · `village-plaza-not-default` …)을 품고 있어 «앞» 의 마을은 다른 빌더가 지었다(`hints.kind: mill-hamlet` · `harbour-town` 을 이 가지는 모른다). 두 편의 실내 문은 그 마을의 좌표로 기록돼 있어(`create_transfer_pair` — r5a (15,26) · (25,32) · (27,23)) main 의 마을 빌더로 지으면 건물 입구에서 벗어나고, 끝맺음이 입구 열일곱 곳에 「들어갈 수 없다」 를 세운다. **은행의 r5a · r5b 는 그 마을 가지들이 main 에 든 뒤에야 마을까지 그때처럼 지어진다.**

**main 과 견준 값**(같은 두 편 · VM · 앞 = main 88585fdea · 뒤 = 이 가지 e54870c08 · 모델 호출 0): 들어가지는 건물은 양쪽 다 0/17 · 0/16 으로 같다(위 문단이 재생으로 확인됐다). 좋아진 줄: 곁 퀘스트를 걸어서 끝낼 수 있음 3/6 에서 4/6(r5b «여관의 소문») · 곁 퀘스트가 본편 목표를 바꿈 7 에서 3 · art-gap 6 에서 5. 보스: «강의 주인 두꺼비» 의 무리가 «깊은 곳의 마왕» 에서 «강의 주인 두꺼비»(굴 빌더의 보스전과 나눠 쓰던 무리의 사본) · «밀수꾼 두목» 의 그림이 복면 산적. 나빠진 줄은 둘이다. ① 출하 차단 r5a 4 에서 5 — `objective-missing` 「방앗간 주인 한씨」. 기록된 호출이 시작 목표와 같은 글을 그 사람에게 걸려던 자리다. 이 가지는 그 호출을 돌려보내는데 재생에는 다시 답할 모델이 없다(재생의 것 — 모델이 있는 판에서는 그 답으로 다음 목표를 건다). ② 화살표대로 걸어 못 닿음 r5a 18/119 에서 19/119 — 레버 막이의 자리가 바뀐 굴이다. 어느 출발 칸인지는 좇지 않았다.
재생에서 하나 더 찾아 고쳤다: 세 칸으로 선 «막힌 바위» 의 같은 글을 끝맺음이 «같은 줄이 두 번» 으로 모델에게 돌려보냈다 — 길 폭만큼의 칸이 한 막이고 그 글은 함수가 짓는다(main 의 굴 여섯 — 동굴·화산 씨앗 1~3 — 도 모두 그 줄이 하나씩 섰다). 장면 반복 검사가 건너뛰는 함수 표지에 레버 막이를 더했다(`judge/sceneCraft.BUILT_SIGN_EVENT`).

**칩 고르기는 모든 낱말이 맞는 칸만 준다(2026-11-15).** `graphic:{query:"고양이 석상"}` 이 살아 있는 고양이로, 「나무 통」 이 나무 보물상자로 조용히 섰다 — 목록에 «가장 많은 낱말이 맞는 칸» 을 보이려던 길(#3522)을 `pickNpcGraphic` · `resolveNpcGraphic` 도 같이 탔다(`test/placementMatchingAudit` 이 그때부터 main 에서 빨갰다). 이제 고르기는 다 맞는 칸이 없으면 아무것도 주지 않고(`assets/charsetQuery.findNpcGraphicMatches` 의 `whole`), 부르는 쪽은 전처럼 거절하거나 제 기본 그림으로 선다. 거절 글은 가장 가까운 칸과 그 칸에 없는 낱말을 말한다(`npcGraphicMissNote` — 영어 한 문장). 목록·검색(`list_npc_graphics` · `queryNpcGraphics`)은 그대로 가까운 칸과 안 맞은 낱말을 보인다. 사람 고르기(`place/people.pickPersonGraphic`)는 목록을 받아 제 벌점으로 고르므로 손대지 않았다 — 역할을 못 알아들은 **사람**은 그냥 주민으로 서고, 석상·통은 이름만으로는 사람이 아니다(`story/personName.isPersonName`).
바뀌는 곳은 그림 없이 놓는 전투 블로커(`place_battle_blocker`)의 여러 낱말 적 이름이다: 전에는 가까운 칸이 섰고(«붉은 슬라임» 은 슬라임이었지만 «회색 늑대» 는 회색 블레이저 남학생, «거대 벌» 은 미노타우르스) 이제는 모두 «검은 두건 괴물» 로 서며 그 사실을 답에 적는다 — 종 낱말만으로 다시 찾는 단은 두지 않았다(«슬라임 왕» 의 머리말은 «왕» 이다). 은행 58편의 기록된 호출에는 `graphic:{query}` 도 `place_battle_blocker` 도 없다.

모델이 읽는 글: main 88585fdea 대비 +123자(`write_blueprint` +100 — 앞 판의 `steps[].looks` · `build_blueprint_path` +23) · golden «달라진 요청 151/157»(모두 그 두 도구의 스키마).

### 남은 것

① **14 — 마지막 보스가 한 가지만 되풀이한다(고치지 않았다 · 까닭은 찾았다).** 엔진(`battle/runtime.chooseEnemyAction`)은 행동마다 `max(1, 우선순위) × 10 + 쓸모` 를 매겨 가장 높은 것을 고른다(같으면 무작위).
상태만 거는 기술의 쓸모는 걸릴 확률(«통곡» 60), 피해 기술의 쓸모는 기대 피해다 — «흡혈» 의 MP 가 남아 있는 동안 «통곡» 은 한 번도 못 이기고, MP 가 떨어지면 «공격» 만 남는다.
고치는 길은 둘이고 고르는 것은 설계 결정이다: (가) 빌더가 보스의 행동표에 조건(턴 주기 · HP 구간)을 준다 — 그 보스만 바뀌고, 보스 밴드를 그 행동표로 다시 재야 한다.
(나) 엔진이 점수가 가까운 행동들 가운데 가중 무작위로 고른다 — 모든 게임(데모·저자 게임)의 전투가 바뀌고 전투 기준선을 다시 떠야 한다.
② **r4c 마지막 보스의 Lv5 «공격만» 45%**(위) · **jrpg-w3 마지막 보스의 Lv3 «공격만» 90%**(위 — 약 2개로 서는 기준 파티의 여느 플레이를 지키면 Lv3 을 막는 값이 없다). 마지막 보스에게 한 번 지면 쓴 약은 돌아오지 않는다(jrpg-w3: 약 0개의 Lv2 여느 플레이 58%).
③ **모델이 성별을 말하지 않은 사람**은 이름만으로는 알 수 없다 — r4d «라일라» · r4c «미라» 가 다시 지은 판에서 남자 칩(«여관 주인»)이다. `looks` 를 적으면 지킨다(다음 확인 빌드에서 모델이 그 칸을 채우는지 볼 것).
④ 흉상이 없는 칩을 받은 이름 있는 사람은 이름표만 뜬다(r4d 라일라 · 사미르).
⑤ 다시 지은 판의 일부 의뢰 페이지는 옛 칩의 얼굴 id 를 그대로 건다 — 기록된 모델 호출(`patch_event_page`)의 인자에 그 id 가 들어 있다(재생의 것. 새로 짓는 판에서는 모델이 그때의 칩을 읽는다).
⑥ 7번의 대비는 화면에 그린 픽셀로 잰 것이다(글자 칸의 가장 흔한 색 = 바탕, 칸의 1.5% 넘게 칠해진 색 가운데 바탕과 가장 먼 색 = 글자). 그림 위의 글자(타이틀 · 전투 화면)는 재지 않았다.
⑦ **모델이 나이·성별을 어디에도 말하지 않은 사람**(r5b 등대지기 — 다른 사람의 대사에만 «영감»)은 빌더가 알 길이 없다. `steps[].looks` 는 r5 두 편에서 한 번도 채워지지 않았다(같은 모델이 `add_people` 의 `looks` 는 11명 가운데 8명에 적었다). 고르는 길: (가) 스키마에서 `looks` 를 필수로 — 은행에 든 옛 명세(그 칸이 없다)의 재생이 인자 검증에서 막힌다 · (나) `write_blueprint` 의 답에 «looks 가 빈 사람» 을 적는다 — 청사진을 한 번 더 쓰게 된다 · (다) 칸을 지운다(−100자) — 단계의 사람은 같은 이름으로 먼저 세운 사람의 칩을 물려받는다(지금도 그렇다).
⑧ 판타지 사람 칩은 40칸이고 그냥 어른 주민은 여섯(청년 남 · 젊은 여 · 중년 남 · 중년 여 · 대머리 남 · 노파)이다 — 역할을 못 알아듣는 이름 있는 사람이 주인공을 빼고 다섯을 넘으면 같은 칩을 나눠 쓴다. 두꺼비 · 개구리의 전투 그림이 없다(r5a 의 보스는 모델이 «어둠 망령» 으로 적었다).
⑨ 사람 단계의 **고르기 답 글**이 서술이면(«장부를 광장 게시판에 붙이자, …») 여전히 그 사람의 이름표 밑에 뜬다 — 그 사람을 부르며 시작하지 않는 줄은 말과 가를 수 없다. 마지막 고르기의 선택지들은 한 엔딩으로 간다(선택마다 엔딩 직전 한 줄만 다르다 — 엔딩을 가르려면 엔딩 수를 세는 관문과 함께 봐야 한다).
⑩ «바닷가를 지나» 를 청한 r5b 에 바닷가 지도와 길 적이 없다 — 그 판은 세계 구성기(`build_places`)가 아니라 모델이 장소를 하나씩 짓는 길로 갔고(요청의 «포구» 가 테마 낱말이다) 모델이 읍 하나와 실내 다섯만 지었다. 요청 글에서 장소를 읽어 강제하는 것은 낱말 목록이라 하지 않았다. 들판의 표지판이 다른 세계(황무지)의 공용 설계인 것도 그대로다.
⑪ r5 뒤의 수정은 VM 에서 화면 셋(상점 · 메뉴 · 제목)과 두 편의 재생으로만 봤다 — 키보드로 엔딩까지 다시 하지 않았다.

## 끝맺음 단계 더하기 (2026-10-29 단계 목록화)

끝맺음 자동 단계와 출구·이동 칸 마감은 **단계 하나 = 파일 하나** 목록이다. 수리 작업자 여럿이 같은 파일(옛 `finishAutoBuild.ts`·`verbs.ts clearLanes`)을 고쳐 체리픽이 부딪히던 것을 없앤 구조 변경이며 동작은 같다(`finishReplay --trace` 로 vm5~vm7 판 대조).

- **끝맺음**: `src/ai/v2/finish/stages/<id>.ts` 가 `export const stage: FinishStage = { id, phase, order, run(ctx) }` 하나를 낸다. 목록은 `finish/stages/index.ts`(한 줄에 `export { stage as <이름> } from "./<id>"` 하나). 실행기 `finish/index.ts runFinishAutoBuild` 가 묶음 순서 `blueprint`(청사진이 있을 때 — 한 일은 `ctx.done`, 조수에게 줄 「[자동으로 지음]」 글) → `assembly`(게임 전체 요청일 때 — 한 일은 `ctx.assembled`, 묶음 끝에 `v2.assembly` 기록 + 체크포인트 `blueprint_assembly`) → `reload`(맨 끝 — 저장 → 다시 읽기 관문 `reload-check`, order 900) 로, 묶음 안은 `order` 오름차순으로 돈다. 옛 입구 `finishAutoBuild.ts` 는 다시 내보내기만 한다.
- **출구·이동 칸 마감**(`session.clearLanes`, 끝맺음 단계 `lanes`): `src/ai/v2/finish/lanes/stages/<id>.ts` 가 끝맺음과 **같은 형** `FinishStage = { id, phase, order, run(ctx, mapId) }` 를 낸다(2026-11-11 R6b — 옛 `LaneStage`·`LaneCtx`·`scope` 는 없다. 형 `finish/types.ts`, 순서 세우기 `finish/stageOrder.ts orderedStages` 하나). `phase:"lane-project"` 단계(빈 시작 맵 치우기·방탈출 봉인·추리 세우기·상점·시작 돈·고아 맵·은신처·얼굴 자리)를 먼저, 이어 맵마다 `phase:"lane-map"` 단계(실내 출구 → … → 막힌 길 표지 → 굴 입구 앉히기 → 보물상자 → 잠긴 집 문 → 이동 칸 비우기 → 대상 앞 → 사람 흩기 → 닿지 못하는 이벤트 → 이동 칸 기록)를 돈다. 한 일은 `ctx.notes`, 맵 이름은 `mapLabel(env, mapId)`, 맵 하나 안에서 단계끼리 넘길 값은 `ctx.map`(맵마다 새로). 마감 묶음은 동기로만 돈다(약속을 돌려주면 던진다). `ctx.run` 은 마감 묶음에서 도구들과 같은 빌드 실행이다.
- **더하는 법**: (1) 새 파일 `stages/<id>.ts` — 단계 하나, 실패가 끝맺음을 깨면 안 되면 그 안에서 `try/catch`; 기록 키가 필요하면 `env.emit({ type:"execution_status", name:"v2.…" })`. (2) `stages/index.ts` 에 한 줄. (3) `order` 는 앞뒤 단계 사이 빈 번호(10 간격, 꽉 차면 소수 `135` 도 된다). 같은 묶음 안 `order`·`id` 가 겹치면 모듈을 읽을 때 던진다 — 순서가 import 줄 순서에 기대지 않는다. 다른 단계 파일·실행기는 고치지 않는다.
- **제자리 수정과 체크포인트(2026-10-31 J107)**: 끝맺음 단계·청사진 경로·전투 맞춤은 도구 draft 없이 `env.ctx.project` 를 제자리에서 고친다(`database.troops.push` 등). 실행기 `scripts/lib/piAgentRuntime.ts` 는 v2 실행에서 수용·되돌림 때마다 `ctx.project` 에 자기 `database`·`assets` 사본을 준다(`ownHeavyForInPlaceEdits`). 그전에는 수용 스냅숏과 같은 객체라 바뀌어도 «그대로»로 보여 줄에서 빠졌고, 편집기가 옛 DB 를 다시 붙여 「troopId 없음」 직렬화 왕복 실패로 조립 체크포인트가 매 차례 통째 거부됐다(JRPG 출하 게임에 목표 이어 걸기·전투 맞춤·타이틀이 하나도 안 들어갔다). 새 단계도 DB 를 제자리에서 고쳐도 된다. `tilesets` 는 이 보호 밖이니 타일셋은 도구(`run.call`)로 바꾼다.
- **보스를 이기면 단계가 이어진다(`boss-win-finishes-step`, assembly 195, J108)**: 청사진 단계 이벤트의 넘어가는 페이지가 같은 맵 보스의 승리 스위치를 조건으로 걸면, 그 보스 승리 갈래 끝에 `callMapEvent(<단계 이벤트>)` 를 단다. 이기자마자 다음 목표·엔딩이 이어지고, 앞 단계가 안 됐으면 그 이벤트의 잠김 대사가 뜬다. 승리 뒤 보스 옆 칸을 다시 찾아 눌러야 엔딩이 나던 판(sl2 opus jrpg)을 막는다.
- **지붕 밑에서 꺼내기(`out-from-under-roofs`, assembly 245, src/ai/v2/place/underRoof.ts)**: 윗층 그림의 타일셋 우선순위가 upper(주인공 위로 그려짐)인 걸을 수 있는 칸을 «덮인 칸»으로 본다. 시작 자리가 덮인 칸이면 걸어 닿는 트인 칸(openStartCell)으로, 그림·반짝임이 있는 1×1 말 걸기·조사 이벤트가 덮인 칸이면 6칸 안 트인 칸으로 옮긴다(닿는 칸이 줄거나 못 닿는 이벤트가 늘거나 길이 끊기면 그 자리는 안 씀). 버들항 집 킷은 지붕 줄을 «뒤로 지나는» 칸으로 그려서, jb2a terra jrpg 는 시작 칸이 지붕 한가운데라 주인공이 가려진 채 시작했다.
- **동작이 같은지 보기**: `bun scripts/qa/assistant-v2/finishReplay.mts <판> --trace --followup "<후속>" [--snapshot <json>]` — `--trace` 는 `Math.random`·`Date.now` 를 고정하고 `rec.trace`(emit 이름·ok·요약, 체크포인트 이름)·`rec.projectHash` 를 남긴다. 구조만 바꾸는 변경은 두 커밋의 출력(`after`·`trace`·`notes`·`reload`·프로젝트 해시)이 같아야 한다.

## 할 일 기계 검사 — omo 고리의 「끝났나」 판정 (2026-10-30)

- 타입 `src/ai/v2/todo/types.ts`(`TodoItem`·`TodoCheck`·`CheckResult`, 모델 도구 인자 스키마 `TODO_CHECK_SCHEMA` = 평평한 객체 하나·oneOf·자유 키 없음, 인자 검사 `parseTodoCheck`).
- 대상 고르기(감독 검토 반영): 항목의 `refs`(고리가 쓰기 동사 전후 차이로 채우는 mapIds·eventIds·itemIds·troopIds)가 있으면 그 id 만 판정하고, 묶인 id 가 사라지면 실패. refs 가 없으면 이름으로 찾되 `fresh`(모델 인자 기본 true)면 `ctx.changed`(이번 턴에 새로 생기거나 바뀐 것)만 후보 — 시작 저장본에 원래 있던 엔딩·보스전으로 새 요청 항목이 통과하지 않는다. 가장 잘 맞는 후보가 이름이 다른 둘 이상이면 「모호함」 실패(같은 이름 무리는 하나로 본다). 부분 일치는 같음이 없을 때만, 짧은 쪽 ≥ 긴 쪽 절반. detail·evidence 에 잡은 id 를 싣는다. `runTodoItemCheck(project, item, ctx)` 는 item.refs 를 얹어 부른다.
- 판정 `src/ai/v2/judge/todoChecks.ts` `runTodoCheck(project, check, { startMapId?, changed?, refs? })` — 순수 함수, 프로젝트만 읽는다. 이름은 `todo/names.ts` 로 느슨히 맞추고(공백·괄호·부호 무시, 포함 일치, 영어 몇 낱말→한국어), 못 찾으면 detail 에 가까운 후보를 적는다.
- kind: place(빈 자리표시 맵이면 실패, placeKind 는 안/바깥 묶음으로 대략) · person(걷기 칩 이벤트, 이름·대사 화자·건 전투의 적 이름으로 찾는다) · talk(says 포함) · battle(boss = 이벤트/그룹 id 의 boss·보스, 도망 불가, 마왕·군주 같은 이름) · link(이동 이벤트에 들어오는 칸에서 걸어 닿고 도착 칸이 걸을 수 있다) · ending(map 을 주면 그 맵에서) · item(gives = 넣기 명령) · present_evidence(그 아이템을 받는 presentItem 갈래, 그 아이템을 얻는 길) · objective · reachable(시작 또는 from 맵에서 이동 이벤트를 타고 이벤트·맵까지) · party_join(changeParty add 가 살아 있는 이벤트에 있고 그 배우 이름이나 그 이벤트 이름이 맞고 시작에서 걸어 닿는다 — 배우 이름이 「강」이어도 「떠돌이 검사」 이벤트면 맞는다) · none(판정자 몫).
- 걷기는 `puzzleFlow`(장치를 켜면 열리는 같은 맵 퍼즐 문 포함) + `bodyReached`, 맵 사이는 닿는 이동 이벤트를 따라 넓힌다. **영영 안 도는 페이지의 명령은 세지 않는다**: 뒤 페이지에 가림(`findShadowedPages`·`findSetterShadowedPages`), 아무도 켜지 않는 스위치·아무도 주지 않는 아이템 조건.
- **실내 구역 room_zones**(2026-10-30, mapvqa ③ 기준 방 쌍 비교에서 진 이유 = «한 칸짜리 방이라 조사할 곳 없음»·«같은 서가·식탁 줄 반복», 이긴 방 = 서로 다른 구역을 오가는 방):
  설계 칸 `design.areas: [{name, purpose, focal(초점 기물 id), visit(오는 이유)}]` + 묶음 `area`(agent/fix-venues c863679d62 에서 가져옴)는 살리고, 그 커밋의 «칸이 비면 make_place·edit_place 가 되돌려 보냄»·설계 따로 묻기 재질문은 뺐다 —
  대신 빌더가 구역과 실제로 놓인 자리를 맵 이름표로 기록하고(`src/editor/handInterior/designAreaRecord.ts`: 구역마다 `design-area`·`focal:`·`focal-at:x,y,w,h`|`focal-missing`, 방 이름표에 `objs:<id>*n;…`·`same-groups:n`) 할 일 검사가 맵 데이터만 읽어 판정한다.
  `{kind:"room_zones", map, min?}` ✓ 조건: 겹침(작은 쪽 60%↑)·같은 초점을 하나로 센 구역이 min(기본 2) 이상 · 구역마다 초점 기물이 놓였고 둘레 칸에 걸어 닿음 · 구역마다 갈 이유(구역 상자에서 2칸 안, 가장 가까운 구역 하나에만 셈: 걸어 닿는 사람·살아 있는 조사(대사·선택지·아이템·증거·전투)·이동, 자동·병렬 실행 제외) · 반복 없음(앉는 기물 뺀 같은 기물 5개↑이 35% 초과, 같은 구성 묶음 3개↑이면 ✗).
  todo 동사 설명이 실내 방을 지으면 place 다음에 room_zones 를 달라고 이르고(도구 계약), 관문 ③b(`loop/roomZones.ts syncRoomZoneItems`, 끝맺음 자동 짓기 뒤·④ 앞)가 이번 턴에 바뀐 모델 설계 실내 맵 가운데 room_zones 항목이 없는 맵마다 항목(출처 gate, 열쇠 `zones:<mapId>`, refs=그 맵, min 은 작은 방 요청·위층이면 1)을 덧붙이고 바로 확인해 ✓ 면 함수가 닫는다.
  make_place·edit_place·add_event·add_people 결과에 같은 판정 줄 `zones: ["room_zones ✓|✗ …"]`(구역 상자 좌표·걸린 것)이 실린다. 함수는 가구를 고르거나 놓지 않는다(검사·보고만). 손 시험 `bun scripts/qa/assistant-v2/roomZonesProbe.mts <스냅숏> [out]`.
  측정(2026-10-30 VM, inn·study·shop·jail × terra 3 + opus 1, 전 e22463a47d / 후 43cbfed0b3, gpt-6.1-sol 쌍 비교, 결과 `suite/rooms/runs-omo/results.json`·`~/claude-viz/interior-omo-1030.html`): 기준 방 승 **전 0/52 · 후 0/52**(무 4 → 2). 이벤트는 판당 0.6 → 3.4 로 늘었으나 방은 9×9 안팎 한 칸 상자 그대로(넓이 102 → 92, 가구 칸 25 → 18) — 판정자는 매번 계단·곁방·랜드마크가 있는 여러 칸 기준 방을 골랐다. 구역 기록·검사만으로는 승률이 움직이지 않는다. 다음 손잡이는 방 수·크기(여러 방·계단·곁방)와 초점 기물의 크기다; bare-floor 기준이 방을 줄이게 밀어 구역이 한 상자로 겹치는 충돌도 있다.
- **실내 방 그래프 room_graph**(2026-10-30 2회차 — 1회차 0/52 → 0/52 의 답: 구조를 모델이 선언한다). 모델이 한 맵에 여러 방을 낼 때 zones 마다 `id·x·y(대략 왼쪽 위)·design·landmark(그 방이 서는 기물 id, 큰 여러 칸 기물 환영)·stairs(up|down)·role` 을 주고, place 에 `connections:[{a,b,type:"door"|"open"}]`·`entrance` 를 준다(edit_place 도 같은 칸 + `patch.zones` 로 그 층 구역 통째 교체).
  `src/editor/handInterior/roomGraph.ts harmonizeRoomGraph` 는 조화만 한다: 입구 방에서 연결을 따라 너비 우선으로 방을 칸막이 1칸 붙이고(붙는 쪽은 모델 자리에서 읽음, 어긋남은 모델 값에서 가까운 순·문 날 만큼만 겹치게), 다른 방과 부딪히면 그 쪽 안에서 민다. 못 붙이면·연결 없는 방·고리 연결이 안 붙음·입구가 남쪽 끝이 아님·52×44 초과면 영어 오류 + 고친 호출로 거절한다. 방 수·크기·쪽·연결·가구는 고르지 않는다. 결과는 `build_hand_interior_room` layout 의 `placed:{rooms,connect,exit}` 로 넘어가 `layoutCandidates` 를 건너뛴다.
  빌더가 맵 이름표로 선언을 남긴다(`designAreaRecord.ts roomGraphDrafts`: `room-graph|decl` 위치 note = 선언 JSON, 방마다 `room:<id>`·`role:`·`landmark:`·`landmark-at:x,y,w,h|landmark-missing`·`stairs:`·`stairs-at:…|stairs-missing`). 할 일 검사 `{kind:"room_graph", map}`(judge/todoChecks.ts) ✓ = 선언한 방이 다 지어짐 · 연결이 다 뚫림(두 방 상자+칸막이 띠 안 걷기) · 모든 방이 출입구에서 닿음 · 방마다 랜드마크가 놓이고 닿음 · 선언한 계단이 놓이고 닿음. 관문 ③b 는 방 그래프 맵이면 room_zones 대신 room_graph 항목(열쇠 `graph:<mapId>`)을 단다.
  빈 바닥은 방마다 잰다(v2/checks.ts — 설계 방이 둘 이상인 맵: 복도 빼고 방별 `roomBarePct` ≤ 실내 기준+5, 걸린 방만 고치라고 말함). 맵 전체 비율로 재면 방을 줄여 구역이 한 상자로 겹치던 충돌을 없앴다.
  기준 방(`roomIdeas.ts`, 판정자가 이긴 assistant-rooms-2 방 10개)은 구조 요약(영어)과 대략 평면을 갖고, room_parts 가 요약 3개 + 그림을 보인다. 지문 `copiedReference`(방 수 같고 평면 ±3 안, 정규화 사각형 짝 IoU 평균 ≥0.72)에 걸리면 make_place 가 거절한다(한 방 평면은 지문 아님). 손 시험 `bun scripts/qa/assistant-v2/roomGraphProbe.mts <스냅숏> [out]`(조화·거절·이름표·검사·지문).
  측정(2026-10-30 VM, 같은 4과제 × terra 3 + opus 1, 판정자·기준 방 같음, 6c95634b7d): 기준 방 승 **0/52**(무 3) — 전 0/52(무 4)·1회차 0/52(무 2)와 같다. 여러 방을 선언한 판은 16판 중 1판(opus 잡화점 2실, room_graph ✓); 나머지는 과제 문장 「이 방 하나만」을 «방 한 칸»으로 읽어 한 칸 방을 골랐다. terra 는 엄격 스키마로 한 방에도 x·y·stairs:"up" 을 채워 room_graph 가 거짓 ✗(«계단 선언·없음»)를 냈다 → 고침: stairs enum 에 none, 방이 하나면 그래프로 보지 않음, 빈·none 랜드마크 무시. 다음 손잡이는 여러 방을 고를 이유(요청 해석)이지 조화기가 아니다.
  3회차(0fc87e7253, 같은 판정자·기준 방): 감독 결정으로 과제 문구를 「이 방 하나만」→「이 장소 하나만 지어 줘」(suite `rooms/tasks.json` version 2, v1 은 `tasks.v1.json`)로 바꾸고, INTERIOR_CARD 에 설계 원칙을 넣었다 — «방/장소 하나 = 맵 하나, 방 구성은 그 장소가 필요한 만큼(여관: 홀·부엌·계단·객실, 감옥: 간수실·복도·감방), 한 칸은 정말 한 방인 곳(벽장·오두막)만; 플레이어와 판정자는 구조 있는 장소를 기대한다». 함수 쪽 최소 방 수는 없다. 결과 기준 방 승 **5/52**(전부 opus 5/13: 여관 3실·잡화점 3실·서재 3실), 여러 방 판 10/16, terra 0/39(2실 세로 붙임 평면), 감옥 0/16(던전 경로 dungeonDesign 으로 지어져 이 안내가 닿지 않음). v1·v2 문구가 다르므로 앞 회차와의 차이에는 문구 바꿈이 섞여 있다.
- **실내 칸 배치 경로 spec.layout**(2026-10-31 4회차 — bbox-room 실험(agent/bbox-room, 기준 방 대비 57%)을 v2 정본 경로로). 모델이 맵 크기·영역(rect·floor·wall·purpose·role·landmark·stairs)·문 틈 openings·entrance·깔개 carpets·단 daises·기물(id·x·y·repeat, 랜드마크 먼저)을 칸 단위 JSON 으로 낸다. 함수는 칸·가구·방 수를 고르지 않고 그대로 깐다.
  - 카탈로그: `interiorLayout.ts layoutCatalog(S)` 가 v5 칩셋 사양(HAND_INTERIOR_SPEC)에서 영어 목록(바닥·벽·크기 붙은 탁자·깔개·단·분류별 `id WxH 종류`)을 생성한다(약 14KB). 크기 표(dining·work·desk…)는 «sized tables» 한 줄이 놓는 법 글자(`f`·`w^1`)와 함께 말하고, 사양에 구워 둔 크기별 항목(`dining 2x1` 등 52개)은 분류 목록에 다시 싣지 않는다(2026-11-12 — 실내 이야기 기물 8종이 들어오며 방탈출 지시문이 상한 67,349자를 넘었고, 상한 대신 겹치는 줄을 뺐다: 67,493 → 66,610자). `prompt.ts interiorCatalogCard()` 가 실내 낱말(INTERIOR_WORDS)이나 v5 맵일 때 조건 카드로 붙고, 배치 없이 실내를 부르면 되돌려 보내는 답에도 붙는다.
  - 검증 `checkLayout`(없는 id·겹침·맵 밖·영역 높이 3 미만·아랫줄은 입구만·문 틈 못 닿음·닿는 바닥 0 인 영역·랜드마크 못 닿음 = 오류, 나머지 안 닿는 바닥 = 경고) → 영어 `Rejected / You sent / Fixed call`. 고치기 2번(세션 `layoutRejects`), 그 뒤엔 여전히 걸리는 기물만 빼고 깔고 무엇을 뺐는지 알린다.
  - 시공 `builders/interiorLayoutBuild.ts` → `build_hand_interior_room`(plan·zones·objects·lines·daises·start) → 맵 위치에 방 그래프 선언(source layout)·`interior-layout` 선언·영역마다 `hand-layout-room|room:<id>|landmark-at:` 를 남긴다(도구의 평면 가장자리 자르기만큼 좌표 이동).
  - 할 일 검사 `{kind:"layout_built", map}` ✓ = 영역마다 바닥 80% 이상이 막힌 칸이 아님 · 기물마다 발자국에 그림 있음 · 랜드마크 닿음. 관문 ③b 가 layout 맵이면 layout_built + room_graph 항목을 단다.
  - 감옥·여관·가게·서재 같은 실내형 장소를 모델이 type dungeon/cave 로 보내도(던전 설계 없고 요청이 분명한 던전이 아니면) make_place 가 interior 로 돌린다(INTERIOR_PLACE·CLEAR_DUNGEON).
  - 모델 없는 손 시험: `bun scripts/qa/assistant-v2/layoutProbe.mts <snapshot> <layout.json> [outDir]` — 좋은 배치·틀린 배치(거절 두 번 → 빼고 깔기)·감옥 돌리기.
  - **벽 우선 형식(정본, 2026-10-31 agent/bbox-walls 31승 10무 3패/44)**: `outer_wall`(닫힌 고리)·`walls`(벽에서 벽까지 칸막이, stub 허용)·`doors`(칸막이 위, 세로 벽은 3칸)·`rooms`(닫힌 공간마다 이름표 하나)·`wall_items`(벽에 묶인 걸이·벽붙이, 창은 바깥 벽만)·`objects`·`carpets`·`rails`. 검사 `interiorWalls.ts checkWallLayout`(실험 lay.mts 이식) — 고리 안 닫힘·칸막이 끝 안 닿음·이름표 없는 주머니·두 이름표 한 공간·문이 두 방을 안 이음·벽면 줄 규칙·방 못 닿음이 영어 거절. 사각형 영역 형식도 받는다(`outer_wall` 이 있으면 벽 우선).
  - 랜드마크를 objects/wall_items 에 같은 id·자리로 또 적으면 겹침 거절이 아니라 하나로 친다.
  - 목록 카드 `interiorCatalog.ts chipsetCatalog` — 칩셋 메타데이터만으로(roomKit 역할표 `effectiveSpec` = roomSpecOf + 가구 표가 비면 kitHandObjects, 예제 방 표 `rooms.examples`, 낱말 검색 `searchParts`): 요청 낱말이 맞는 방 종류의 예제 기물 → 검색 결과를 «suggested» 줄로 먼저, 그다음 칩셋 전체 목록. 손 목록 없음(agent/bbox-chipsets 이식).
  - 자기 검토 단계 `review_layout({mapId, problems, patch})`(agent/bbox-better critique.py, terra 0.61→0.71): 고침(remove/add objects·wall_items, replace 필드)을 지금 배치에 그대로 적용해 다시 짓고 바퀴를 센다(배치 선언 위치 태그 `reviews:N`). 할 일 `{kind:"layout_review", map}` ✓ = N ≥ `OPRN_V2_LAYOUT_REVIEW_ROUNDS`(기본 2, 0 = 끔). 관문 ③b 가 layout 맵마다 이 항목을 달고, 검토만 남으면 재주입 글이 «플레이어 눈으로 보고 review_layout» 이다. `edit_place({patch:{mapId, layoutPatch}})` 도 같은 고침을 받는다.
  - 칸 배치 장소의 다시 짓기 상한은 `LAYOUT_MAX_REBUILDS`(12) — 고침이 싸고 매번 검증되므로(3바퀴 상한이 자기 검토 고침을 막았다). 끝맺음 관문도 같은 수를 쓴다(`turn/session.ts repairCapOf`, 2026-11-12 — 전에는 관문만 3이라 자기 검토 두 바퀴 뒤 한 번 고치면 «상한» 이었다).
  - 손 도트 실내를 칸 배치 없이 보내면 장소마다 세 번까지 돌려보낸다(zones/design 을 들고 와도, mapId 를 채워 와도). 핵심 규칙 «좌표를 지어내지 마라»는 칸 배치·검토 고침·마을 hints.layout·던전 rooms[].at 을 예외로 적는다 — terra 가 이 규칙을 근거로 감옥을 막아 버렸다(5회차 첫 판).
  - 측정(같은 4과제, 판정자 gpt-6.1-sol 쌍 비교 + 공정성 재판정 Opus 5.5 medium, 기준 방 assistant-rooms-2): 4회차(칸 배치, 7bff4341a7·f301d3ea29) sol 5/52 · Opus 13/52, 5회차(벽 우선 + 자기 검토, 65a565414f) sol 5/52 · Opus **15/52**(무 14). 3회차는 sol 5/52 · Opus 7/52. opus 판은 Opus 판정 4/13 → 10/13 → 11/13 로 올랐고, terra-high 는 3/39 → 3/39 → 4/39(무 9→13)로 거의 그대로다 — 5회차 terra 12판 모두 칸 배치·대부분 검토 2바퀴였지만 기물 12~24개로 성기다(opus 49~85개). 4·5회차 terra 는 high, 3회차는 medium. 결과 쪽: `~/claude-viz/interior-omo-1030.html`.
  - **공간 검사(6회차, 3c3ddfe195 — `src/ai/v2/place/interiorSpace.ts`)**: terra 실내가 성겼다(기물 12~24개). bbox 실험(agent/bbox-walls `bbox-walls-3..5/lay.mts`, agent/bbox-chipsets `bbox-chipsets/space.mts`)의 검사를 옮겼다 — 함수는 재고 이름만 붙인다. 빈 칸 = 바닥인데 자기와 8 이웃에 벽·벽면·가구·난간이 없는 칸, 문·입구·계단 앞을 잇는 최단 길 3칸 폭은 빼고 센다. 방마다 빈 사각형 3x4 이상 · 빈 칸 25% 초과(바닥 30칸 이상) · 복도 30% 초과 · 바닥 80칸 이상 큰 방에서 통로 밖 가구 20% 미만이면 영어 고칠 말(벽 이름을 댄 «줄이기» 또는 방 쓰임에 맞는 묶음 예를 든 «채우기», 깔개는 안 친다). 문턱은 기준 방 실측 바로 위(기준 방 전체 7~20%, 방 ≤27%, 가장 큰 빈 사각형 ≤3x4). 깔개 상한 방마다 1개(바닥 150칸 이상 2개). 같은 크기·다른 쓰임 방 셋 이상은 위계 알림(경고). 공간 문제(soft)는 고치기가 남았으면 거절, 다 쓰면 «still open after the repairs» 경고로 깔고 자기 검토에서 고친다.
  - 기물 밀도(1028ae6d9d): 빈 칸 검사는 흩어 놓은 기물이 둘레 8칸을 «쓰는 칸»으로 만들어 성긴 방도 통과시켰다(6회차 첫 terra-high 여관 홀 15개/121칸 = 0.12, 빈 칸 5%). 바닥 30칸 이상 방(복도 빼고)은 서는 기물 0.18개/바닥 칸 이상 — 6회차 opus 방(Opus 판정 기준 방 대비 11/13 승)이 방마다 0.19~0.35, terra 0.09~0.12 였다. 고칠 말은 더할 개수와 묶음 예를 준다. 같은 맵의 끝맺음 기계 검사 bare-floor 는 칸 배치 맵이면 이 검사 결과(선언 위치 `space`)를 읽는다 — 통로 포함 20% 잣대로 다시 재면 두 검사가 엇갈려 opus 가 통로를 막는 채우기를 보내고 되돌려졌다.
  - 계단: 위로 가는 계단은 칩셋 계단 킷 그대로 3칸 폭 x 3줄(북벽 벽면 두 줄 + 첫 바닥 줄), 세 칸 모두 한 곧은 벽 아래, 남쪽 세 칸 빈 바닥. 내려가는 계단은 바닥 구멍, 아래 줄 빈 바닥. 어긋나면 가장 가까운 맞는 자리를 Fixed call 로 준다. 방이 `"stairs":"up|down"` 을 선언했는데 계단이 없으면 soft 문제.
  - 목록: 범주별 묶음에 개수를 붙이고, `find_pieces(category, tags)` 동사가 한 범주(또는 낱말에 맞는 것) 전부를 크기·놓는 자리·솟음·쓰인 예제 방·짝과 함께 영어로 준다(`interiorCatalog.findPieces`). 추천 조각만 쓰지 말라고 카드에 적었다.
  - 세로 칸막이 문 틈: 틈 위 두 칸을 벽면 대신 들어가는 방 바닥으로 그린다(빌더 입력 `passages`, 칸 배치 길만 쓴다 — bbox-walls-4 판정자가 벽면 틈을 «벽판»으로 읽었다). 통행은 그대로.
  - 방 검사 이식(2026-10-31, agent/bbox-port — bbox-walls-2·bbox-chipsets-2 실험의 검증된 것, `src/ai/v2/judge/interiorRoomChecks.ts`): ① 세로 벽 문에 문짝(piece) → 고칠 말, 고치기를 다 쓰면 열린 틈으로 깐다. ② 입구에서 못 닿는 바닥 8칸 이상 → 고칠 말(문짝·쇠창살 문은 지나가는 문으로 친다 — 감방 안을 못 닿는다고 하지 않게). ③ `daises`(벽 우선 형식에도), 구조 어휘 규칙 한 줄(stub 벽 알코브·기둥·fence/altar rail 반벽·단). ④ 바닥: 방마다 `floor`, 방 안 하위 바닥 `floor_zones`(한 방 안에만), 다다미 방은 `jo` — 빌더가 다다미를 무늬 대신 통짜 돗자리로 깐다(`src/editor/handInterior/tatami.ts`, 네 모서리 안 만남), 못 깔거나 장수가 안 맞으면 고칠 말(장수→칸 크기 표), 외톨이 한 칸 바닥은 고칠 말, 한 방 재질 셋 이상은 알림. 문 틈 바닥은 원래부터 들어가는 방 바닥(문턱). ⑤ `required`: 요청이 이름 댄 물건마다 {ask, ids|missing} — 놓지 않은 id, 발밑 없는 덧그림으로만 보이는 것(서 있는 조각 이름을 댄다), 맞는 조각이 있는데 missing 이면 고칠 말. 결과는 칸 배치 선언 `required` 에 남고 할 일 검사 `layout_built` 가 못 채운 것을 걸어 둔다. ⑥ 알림만: 한 방 같은 조각 5번 이상(의자·창처럼 되풀이가 자연스러운 것 제외)·같은 용도 방 셋 이상에 같은 조각(같은 범주 대안 이름), 문살 없는 감방. 측정 지표(섬·돗자리·방당 다른 조각·반복률·감방 앞)는 선언 `space` 에 남는다.
  - 거절된 배치 고침(4254302446): make_place 가 칸 배치를 거절하면 그 배치를 맵 id·장소 이름으로 기억한다(`V2Session.pendingLayouts`). 모델이 edit_place layoutPatch 를 보내면 그것에 적용해 make_place 를 다시 부른다(6회차 terra-high 여관 rep2 는 지어지지 않은 맵에 layoutPatch 를 네 번 보내 맵을 못 지었다). 칸 배치 거절 뒤 «다음 호출» 제안은 edit_place layoutPatch 다 — 거절 글에 든 find_pieces 를 고르던 일반 규칙이 find_pieces({}) 헛조회를 낳았다(`loop/nextCall.ts`).
  - 6회차 측정(2026-10-31, 신기루 VM, inn·study·shop·jail, terra-high 3판 + opus 1판): 판정자 gpt-6.1-sol 8/50(3~5회차 5/52), terra-high 2/37(첫 승). Opus 재판정 18/50(36%, 무 14; 5회차 15/52), opus 11/13, terra-high 7/37(5회차 4/39). terra 기물 13~41개(5회차 12~24). 판 버전이 섞였다 — opus inn·study·shop 은 밀도 검사 전(6b1ec2c78a). 그림 http://mdc-server:18301/interior-omo-1030.html
- 재생 표: `bun scripts/qa/assistant-v2/todoChecksReplay.mts` — 씬 벤치 판(성공·실패)에 손으로 적은 항목을 돌려 기대와 대조. 판 저장본이 지워진 판은 `sceneToolReplay.mts`(+`finishReplay.mts --snapshot`)로 재구성한 것을 쓰고, 재구성 차이는 표 메모에 적는다. 기계 검사로 못 보는 것(입구 그림과 이동 칸 자리 어긋남, 판정자가 선택지를 못 본 일)은 VQA·판정자 몫이다.

## 켜는 법

- 편집기 주소 `?assistant=v2`, 또는 `localStorage['oprn:assistant-v2'] = '1'`(`src/ai/v2/shared/switch.ts`). `?assistant=v1` 이나 `'0'` 이면 끈다. **기본은 v1** — 기본을 바꾸는 것은 사용자 결정이다.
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
- 시스템 지시(`prompt.ts`) = 역할·고리·규칙 + 지식 카드 7장(실내·마을·던전·일본 도시·사람·사건·없는 물건, 각 ≤900자) + 지금 프로젝트 맵 목록. 약 5천 자.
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
          (Agent: tool_choice 이름 지정, 로컬 CLI: 목록 없이 쓰기 동사 → 되돌림 2번 → 요청 한 줄로 대신 init)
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
    | H1 요청 뼈대 | 목록 전 첫 호출 / init·자동 init 직후 | 뼈대 카드 / 덮이지 않은 확인 요소를 «요청 뼈대» gate 항목으로 | `skeleton_card` · `skeleton` |
    | H2 인자 검사 | 모든 동사 실행 전 / 거절 직후 | 빈 기본값 걷기·규칙 표 보정 또는 돌려보냄 / 같은 id 로 고쳐 다시 | `arg_fix` · `arg_reject` · `retry_fix` |
    | H3 다음 호출 | 고쳐도 거절된 쓰기 뒤 | «[다음 호출] 동사(뼈대)» + 다음 차례 그 동사 우선(SoftToolRequirement) | `next_call` · `prefer` |
    | H4 쓰기 직후 확인 | 쓰기 동사 성공 직후 | 묶인 항목 기계 확인 — ✓ 자동 닫음+다음 호출, ✗ 이유 | `auto_check` · `auto_done` |
    | H5 동사 범위 | 항목의 상위 동사 전에 하위 도구 쓰기 | 항목마다 한 번 돌려보내고 상위 동사 우선 / 상위 동사 없는 종류는 기록만 | `scope` |
    | H6 문맥 정리 | 매 모델 호출 직전(transformContext) | 오래된 도구 결과 줄이기(8개 단위) + 상태 카드 | `context` |
    | H7 재주입 구체화 | 모델이 멈춰 할 일을 다시 줄 때 | «지금 할 것» 뒤 «다음 호출: 동사(뼈대)» | `reinject` |
    | H8 전략 바꾸기 | 같은 항목 같은 거절 두 번째 | 막지 않고 전략 글 한 번(그다음은 막힘) | `strategy` |

    모두 `options.v2` 가 있을 때만 걸린다 — 실행기 `getToolChoice` 우선은 v2 환경의 `preferToolNextTurn` 로만 서고, 문맥 정리는 `options.v2.stateCard` 가 있을 때만 돈다. v1·편집기 조수(옵션 v2 없음)는 그대로다.
  - H1 요청 뼈대(`loop/requestSkeleton.ts`): 요청 글에서 낱말 규칙으로 필수 요소를 뽑는다 — 「X가 말을 걸/나타나/경고/맞이」→인물+대사, 「X를 만나/심문」·「X와 흥정/대화」→인물+대사, 「X와 싸우/X를 쓰러뜨리」→인물, 싸우·전투·몬스터·관장전→전투(보스·관장전·마왕 상대면 boss, «쓰러뜨린 뒤»류 지난 일은 뺀다), 엔딩→엔딩(«X로 돌아와» 맵), 「X를 주는/받는」→지급.
    목록을 적기 전 호출에는 상태 카드로 뼈대를 보이고(`v2.hook.skeleton_card`), init(또는 자동 init) 뒤 모델 목록이 덮지 못한(같은 확인 종류+이름 맞음, 전투·엔딩은 종류만) 요소를 «요청 뼈대» 단계 gate 항목(열쇠 skeleton:…)으로 덧붙인다(`skeleton`). 다시 init 해 덮이면 그 항목은 뺀다.
    장소·이동·합류·증거·갈림길·상자·다리·흥정처럼 이름을 모델이 정하거나 확인 종류가 없는 요소는 덧붙이지 않고 카드의 «잊지 말 것» 줄에만 둔다— 동료 합류는 이름(만나는·말 거는 인물)이 있으면 party_join 항목으로 덧붙인다.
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
    기계 확인은 두 언어로 돈다: `runTodoItemCheck` 가 `CheckResult.detail`(한국어 — 장부·최종 보고) 과 `.en`(모델) 을 함께 낸다(`checks.ts` 의 `t(ko,en)`). 목록은 `store.view(n, true)`, 실패 기록은 `lastFailEn`. 항목 내용·막힘 이유·상태 줄(emit)·최종 보고·v2 시스템 프롬프트 본문(`prompt.ts`·동사 카드)은 한국어 그대로다.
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
- 화면 검수 고치기 차례 상한(`vqaFixBudget.ts`)·도구 0회 고치기 재시도는 이 고리의 항목 시도·재주입 규칙이 대신한다(파일은 2026-11-11 리팩토링 R1 에서 지웠다).
- **최종 보고**(`finalReport.ts todoReport`): 「완료」는 열림 0·막힘 0·확인이 달린 항목 전부 ✓·고치기 상한 남은 문제 0 일 때만 — 조수 보고 뒤에 `[할 일 N/N ✓]` 표.
  아니면 「최종 보고(기계 확인 — 아직 완료 아님 …)」 + ✓/✗/막힘/뺌 표 + **보고와 다른 것**(조수 문장이 ✗ 항목의 이름과 «만들었다»류 낱말을 같이 쓰면 기계 결과로 고침) + 남은 문제·그림 없음·자동으로 지음 + 조수 보고(참고). 기록 `v2.todo.final`.
- **저장·이어 하기**: 상태는 `project.assistantTodo`(AssistantTodoState)로 afterMain 마다 프로젝트에 실려 체크포인트·끝 저장에 같이 간다. 다음 요청이 «계속·이어서·마저·남은 것·끝까지»면 열린(막혔던 것 포함) 항목을 되살리고 시스템 지시에 목록을 싣는다(init 하지 말 것).
- 기록 이름: `v2.todo.init|done|false_done|block|block_bounce|auto_block|reopen|auto_done|first|auto_init|final|restore`, `v2.loop.continue|stop`, `v2.loop_guard.warn|block`, `v2.gate.items|sync`.
- 확인 판: `/tmp` 같은 휘발 경로 말고 장면 벤치 `suite/scenes` 판으로(아래 «시험»). 결과 그림 `~/claude-viz/omo-loop-1030.html`.

## 빌더가 하는 것 / 못 하는 것

- 실내(`builders/interior.ts`, 손 도트 v5 — 주인공 물건이 고른 칩셋보다 v5 에 더 많이 있으면 v5 로): 방 종류 낱말 → layout, 주인공 물건(부품 사전 낱말, 「큰」은 가장 큰 것) 자리 찾기·견본 가구 밀어내기·도달 재검사,
  빈 바닥 덩이를 방 쓰임 한 벌로 메우기(≤15%), 올라가는 계단 → 위층(남쪽 출구 없음)·양방향 이동, 계단은 맨 북쪽 바깥 벽 방에, `dressing` 아늑하게.
  장소 견본(`builders/interiorVenues.ts`, 천문대 관측 홀·선술집 통나무 홀)은 **새로 짓는 방에 깔지 않는다**(2026-10-29) — 이미 그 견본으로 지은 방을 설계 없이 고칠 때만 다시 쓴다.
  방은 모델 설계(`zones[].design`)로 선다 — 아래 「방은 모델이 설계한다」.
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
- 마법 학교(`builders/wizarding.ts`, `style:'wizarding'`, 조선 다음·실내 빌더 앞, 2026-10-28): 요청·명세에 마법학교·기숙사·호그와트·마법 수업·퀴디치 낱말이 있으면 실내·마을 명세의 style 을 `wizarding` 으로(`localizeCultureSpec`, 명세 낱말이 요청 낱말보다 먼저).
  구역(방)마다 `build_wizarding_space` 한 번 — 공간은 이름 낱말로: 휴게실·기숙사 침실·복도(shared 변형)·연회장/입학 홀·마법약 교실(교실·수업)·도서관(서재·연구실)·병동·온실·부엉이 탑·천문탑/시계탑(clocktower)·우체국·지팡이 가게·과자점 창고·퀴디치·호수·숲 마차, 일반 「홀」은 맨 뒤. 첫 방은 장소 이름이 먼저(「천문탑 관측실」).
  첫 방에 남문(정문) + 다른 방 셋까지 북·동·서 문을 내고 다른 방의 남문과 `create_transfer_pair` 로 잇는다(넷째 방부터는 경고). 시드는 요청 해시, density 는 size.
  주인공 물건은 세트 기물 이름으로 찾아 `furniture` 로 먼저 놓고, 없으면 가장 가까운 기물로 바꿔 경고한다(망원경 → 검사 열람대, 별자리표·지도 → 양피지 기록 탁자). 판타지 v5 로 도망가지 않는다 —
  예전에는 「주인공 물건이 v5 에 더 많으면 v5」로 학교가 통나무 여관풍이 됐고, wizarding_world 로 방 종류 견본을 지으면 가구 없는 빈 돌방 다섯이 섰다.
- 두 선택 대화 장면(`scene.ts`, 동사 `add_scene`): 확정 연애 기획(romance-scene 계약)이 있으면 `author_romance_scene` → 상대 그림을 짝 얼굴 칩으로 바꾸고 상대 줄 앞에만 얼굴(`withSpeakerFaces`, 주인공 줄은 얼굴 지움) → `inspect_romance_scene`.
  현대 무대(일본 도시·학교 칩셋)인데 주인공이 판타지 기본 걷기 그림이면 `upsert_actor` 로 남학생 칩(짝 얼굴 포함)으로 갈아입힌다(외형 프리셋을 쓰는 배우는 그대로).
  계약이 없으면 `place_npc` 한 번(첫 대화 + 선택별 반응·자기 스위치 A/B + 선택별 재대화 쪽)을 세우고 `runSceneTest` 로 두 선택·재대화를 돌린다. 출하 플레이어 확인 `scripts/qa/runtime/v2-romance-scene.scenario.mjs`.
- 조건 카드: 몬스터 마을 카드는 보는 맵이 몬스터 계열일 때(아니면 `make_place style:"monster"` 첫 호출에 화풍 관문이 준다), 대화 장면 카드는 연애 계약이 있을 때만 싣는다 — 요청 낱말로는 싣지 않는다(2026-11-30). 그 밖에는 `read_specs{names:["scene"]}`(`prompt/systemPrompt.ts conditionalCards`, 각 ≈420자).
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
# 나눠서: run --at origin/main --out A · run --out B · --diff A B   (몇 판만: --only fun-x1,lay-main-village)
```

**재생은 진짜 모델을 부르지 않는다 — 첫 `[pi-usage]` 줄을 보고 자리를 뜬다(hard rule, 2026-11-12).** 재생은 모델 자리에 대본(`streamFn`)을 앉히는데, 로컬 CLI 제공자(`local-cli:*` — Haiku 판이 찍힌 길)는 대본을 무시하고 진짜 CLI 를 띄운다.
2026-11-12 Haiku 판 여섯을 임시 은행에 뽑아 재생했더니 실제 게임 여섯 판이 돌았다(CLI 호출 약 1,180번 · 캐시 읽기 약 3.6억 토큰 — 로그는 처음부터 «호출 0/N 재생»과 0 이 아닌 사용량을 찍고 있었다).
- `specBank/spec.mts replayEngine` — 대본을 받는다고 확인된 제공자(`openai-compat:*`)만 그대로 넘기고 나머지는 대본용 기본값(`openai-compat:opencodex` · `gpt-6.1-terra`)으로 바꿔 재생한다. 명세의 `source` 는 그대로 두고 `replay.json` 의 `engine` 에 넘긴 것을 적는다.
- `realModelSign` — 실행기가 찍는 `[pi-usage] input=N cacheRead=M` 이 0 이 아니거나, 턴이 끝났는데 대본이 한 번도 안 불렸거나(«모델 자리 0») 기록된 호출을 하나도 못 냈으면(«호출 0/N 재생») 재생을 끊고 **exit 3** 으로 크게 알린다. `specBank.mts run|ab` 는 exit 3 을 받으면 남은 게임을 띄우지 않고 멈춘다.
- 사람 쪽 규칙: **재생의 첫 `[pi-usage]` 줄은 `input=0 cacheRead=0` 이다. 그 줄을 보고 나서 자리를 뜬다.** 0 이 아니면 바로 죽인다.

**한 번에 4개까지(hard rule, 2026-11-11).** `--jobs` 기본은 4 다(`run` 은 4개, `ab` 는 전·후를 합쳐 4개 — 한 번에 2개씩). 재생 하나가 코어 하나와 3~4GB 를 쓰고, 같은 기계에서 모델 판(Terra 측정 묶음·작업자의 로컬 Terra 요청)이 돌 때 은행을 넓게 띄우면 그 판의 턴이 시간 제한에 걸린다 — 이 은행을 처음 만든 날 한 번에 12~14개로 돌려 부하 평균 50~110 을 만들었고, 그 사이 로컬 Terra 판 하나(`r1-fun`)가 멈췄다(멈춤 자체는 편집기↔워커의 끝없는 기다림이라는 제품 결함이었고 #4627 이 고쳤지만, 부하가 그 결함을 더 잘 밟게 한다). **모델 판이 도는 동안에는 4개보다 넓게 돌리지 않고, 로컬 Terra 판이 도는 중이면 리드에게 묻는다.** 기계가 비었을 때만 `--jobs` 로 올린다.

잰 시간(32코어, 2026-11-11 — 모두 다른 작업자들이 기계를 쓰던 때): 은행 전체(게임 하나 10판 + 장소 하나 39판)를 전·후 같이, 한 번에 6~7개씩(합쳐 12~14개) 돌려 **18분 31초 ~ 21분 35초**(1,111초 · 1,295초 — 재생 920~1,136초 + 재기). 가장 긴 판은 `jrpg-x1` 870~920초, 게임 판 하나 4~16분, 장소 판 하나 15~60초, 장소 둘만 `ab` 로 91초. **기본 4개로는 아직 재지 않았다** — 재생 시간의 합이 한 번에 약 5,700초이니 `run` 한 번이 30분 안팎, `ab` 한 줄이 한 시간 안팎일 것이다(추정). 급하면 `--only` 로 고친 것이 닿는 판만 돈다(사막 세계면 `fun-x1,jrpg-w3,jrpg-v2`). `ab` 의 진행 줄은 `<결과>/a.log`·`b.log` 에, 대조는 `<결과>/diff.json` 에도 남는다.
`--at <커밋>` 은 그 커밋의 작업 폴더를 `/tmp/spec-bank-<커밋>-<pid>` 에 만들어(패키지는 이 폴더의 것을 잇는다) 그 빌더로 재생하고 끝나면 지운다 — 작업 폴더를 건드리지 않는다.
재는 자(탐침)는 늘 지금 폴더의 것이라 옛 빌더로 지은 게임도 같은 자로 잰다. 결과 폴더: `<게임>/project.json · replay.json · metrics.json · maps/*.png`, `bank.txt`(게임마다 표 하나 + 은행 합계), `bank.json`. 결과 폴더는 은행 한 번에 약 4.3GB 다(판마다 `project.json` 92MB — 칩셋이 든 프로젝트 전체) — `ab` 한 번이 8.6GB 이니 `/tmp` 에 두고 보고 나면 지운다.

**은행에 든 것** — `harness-data/assistant-capability/spec-bank/*.json`(54개 · 2.7MB — 2026-11-13 직접 플레이 두 판 r2s-fun · r2t-fun, 둘째 판 r3s-fun · r3b-fun 을 더했다). `specBank.mts list` 가 표로 보인다.

| 갈래 | 판 | 어디서 |
|---|---|---|
| 게임 하나(여러 턴) | 11 — `fun-v2`(세계 없음) · `fun-w1`(증기 도시) · `fun-w2`(선사) · `fun-w3`(설원) · `fun-x1`(사막) · `jrpg-v2`(세계 없음) · `jrpg-w1`(설원) · `jrpg-w2`(버들항) · `jrpg-w3`(사막) · `jrpg-x1`(버들항) · `r1s-fun`(증기 도시, Sonnet 5.5 — 2026-11-12 「증기의 심장」 눈가림 증거 판) | `assistant-fable-runs/<판>` — 「재밌는 게임 만들어 줘」·「판타지 RPG 게임 하나 만들어 줘」 + 후속 두 번 |
| 장소 하나(한 턴) | 39 — `lay-main-*` 24 · `lay-base-*` 15 | 맵 깔기 24가지(`map-vqa` 의 두 묶음) |

새 판 더하기: `bun scripts/qa/assistant-v2/specBank.mts extract <판 폴더>…`(게임 하나를 지은 판 폴더 `RUN.txt`·`session/`·`project/`, 또는 `map-vqa` 의 과제 폴더. 지금 도는 측정 묶음 `r1-*` 은 같은 하네스가 만드는 폴더다 — 끝나면 뽑아 넣는다, 아직 안 넣었다). v1 판은 받지 않는다. 명세에 열쇠·토큰 꼴이나 이 기계의 절대 경로가 있으면 뽑기가 거절한다.

**뽑기(`specBank/extract.mts`).** `session/turns/NNN.json` 의 `toolArgs`(시작 차례)와 `toolCalls`(끝 차례)를 이름별 k번째끼리 맞춘다.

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

**대조(`--diff A B [--json 파일]`).** 칸마다 은행 합계의 전/후와 좋아짐/나빠짐, 그 칸이 나빠진 게임을 `게임(전→후)` 로 적는다. 비율 칸은 **수와 비율을 같이** 적고(`108/263(41.1%)`) 비율로 견주되, **분모만 줄거나 늘어서 비율이 움직인 줄은 나빠짐·좋아짐이 아니다** — 나빠짐 = 비율이 나빠졌고 나쁜 쪽의 수(작을수록 좋은 칸은 분자, 클수록 좋은 칸은 분모−분자)가 늘었다 · 좋아짐 = 비율이 좋아졌고 나쁜 쪽의 수가 줄었거나 좋은 쪽의 수가 늘었다 · 0.1%p 안의 움직임은 같은 것. 그런 줄은 `(분모만 바뀜)` 으로 찍는다(#4617 대조에서 건물이 346 → 232 로 줄자 «눌러도 반응 없는 입구 110/379 → 108/263» 이 수는 줄었는데 나빠짐으로 찍혔었다). 한쪽에 분모가 없으면 수로만 견준다. `출하 차단` 줄은 `metrics.json` 의 `lines.shipBlockers` 에 검사 글과 근거(맵·이벤트·칸)까지 남는다. 판정 규칙의 CI: `test/aiV2SpecBankDiff.test.ts`.

**신뢰 수치 — 그때 그 커밋으로 재생하면 저장본이 되살아나는가.** 판마다 «그 판을 지은 커밋»으로 재생해 저장본과 견줬다(맵은 이름으로 짝지어 층 타일 지문, 이벤트는 갈래·이름·칸과 id 를 가린 내용 지문).

| 판 | 재생 커밋(= 지은 커밋) | 재생한 호출 | 그때와 같은 결과 | 쓰기 같은 결과 | 소금 | 타일까지 같은 맵 | 짝지은 이벤트 | 같은 칸 | 내용까지 같음 | «완료» 판정 일치(턴) |
|---|---|---|---|---|---|---|---|---|---|---|
| `fun-x1` | `cc9663b6be` | 142/142 | 138/142 | 49/49 | 6/6 | 6/6 | 60/60 | 60/60 | 59/60 | 2/3 |
| `jrpg-x1` | `cc9663b6be` | 202/202 | 174/202 | 75/76 | 6/6 | 6/8 | 75/75 | 66/75 | 62/75 | 1/1 |
| **소금 기록이 있는 게임 판 2 (x1)** |  | 344/344 | 312/344 | 124/125 | 12/12 | 12/14 | 135/135 | 126/135 | 121/135 | 3/4 |
| `fun-w3` | `b56d8b97b2` | 176/176 | 148/176 | 55/59 | 0/0 | 0/6 | 38/38 | 21/38 | 12/38 | (기록 없음) |
| `jrpg-w3` | `b56d8b97b2` | 248/248 | 203/248 | 69/76 | 0/0 | 1/7 | 56/67 | 33/67 | 26/67 | (기록 없음) |
| `fun-w2` | `4d64782851` | 128/128 | 103/128 | 52/62 | 0/0 | 0/7 | 41/41 | 13/41 | 7/41 | (기록 없음) |
| `jrpg-w2` | `4d64782851` | 155/157 | 88/155 | 30/50 | 0/0 | 3/6 | 40/65 | 32/65 | 30/65 | (기록 없음) |
| `fun-w1` | `373470806f` | 329/329 | 248/329 | 98/111 | 0/0 | 1/6 | 33/33 | 19/33 | 17/33 | (기록 없음) |
| `jrpg-w1` | `373470806f` | 334/334 | 263/334 | 105/108 | 0/0 | 0/6 | 37/37 | 25/37 | 23/37 | (기록 없음) |
| `fun-v2` | `2efec39daf` | 344/373 | 185/344 | 117/172 | 0/0 | 0/6 | 18/52 | 2/52 | 1/52 | (기록 없음) |
| `jrpg-v2` | `2efec39daf` | 227/299 | 114/227 | 55/93 | 0/0 | 1/6 | 22/52 | 8/52 | 3/52 | (기록 없음) |
| 소금 기록이 없는 게임 판 w1~w3 6 (세계 구성기 뒤) |  | 1370/1372 | 1053/1370 | 409/466 | 0/0 | 5/38 | 245/281 | 143/281 | 115/281 | (기록 없음) |
| 소금 기록이 없는 게임 판 v2 2 (세계 구성기 앞 · 옛 턴 구조) |  | 571/672 | 299/571 | 172/265 | 0/0 | 1/12 | 40/104 | 10/104 | 4/104 | (기록 없음) |
| 장소 판 `lay-main-*` 24 | `b1faf80a84` | 305/305 | 272/305 | 149/164 | 14/18 | 16/31 | 46/60 | 17/60 | 13/60 | 16/24 |
| 장소 판 `lay-base-*` 15 | `f978629cfc` | 178/178 | 149/178 | 82/95 | 10/12 | 9/21 | 23/35 | 4/35 | 4/35 | 11/15 |

- **소금이 기록된 게임 판(x1 둘)**: 맵 12/14 가 타일까지 같다. 다른 둘은 `jrpg-x1` 의 작은 실내 둘로, 그때는 모델 쪽 방 설계 호출이 크기를 정했다(9×9 → 재생 11×10). 이벤트는 135/135 가 짝지어지고 126 이 같은 칸, 121 이 내용까지 같다. 쓰기 호출 124/125 가 그때와 같은 결과다.
- **소금 기록이 없는 게임 판 w1~w3(여섯)**: 장소 배치가 다르다(타일까지 같은 맵 5/38 — 장소 이름에서 정한 소금으로 짓는다). 이벤트는 이름으로 245/281 이 짝지어지지만 같은 칸은 143 이다. 쓰기 호출은 409/466 이 그때와 같은 결과다. 이 판들은 «같은 게임을 되살린다»가 아니라 «같은 명세로 한 벌 더 짓는다»로 읽는다.
- **v2 두 판(2026-11-10 오전, 세계 구성기 앞)은 지은 커밋에서도 되살아나지 않는다**: 호출 571/672 만 재생된다(그 커밋에는 `turn/turn.ts` 가 없어 판정자가 다시 연 자리에서 대본을 이어 붙이지 못하고 턴이 먼저 끝난다). 쓰기 172/265. 은행에서는 «옛 명세로 지금 빌더가 짓는 게임 한 벌»로만 쓴다.
- **장소 판**: 칸 배치로 깐 실내와 구성기 세계는 타일까지 같고, 코드 지형 마을·동굴·던전·그 밖의 바깥 장소는 다르다(아래 한계).
- **같은 명세·같은 커밋 두 번**(장소 8판을 두 번): 지표 336칸이 전부 같다. `project.json` 은 시각 칸(`stampedAt`·`assistantTodo.at`)과 그것을 품은 지문만 다르다.
- 이 수는 `specBank.mts run --at <지은 커밋> --only <판>` 으로 다시 낸다(판의 지은 커밋은 `list` 의 «지은 커밋» 열).

**이력 증명 — PR #4609(바깥 맵 사이 출구는 길 끝에 선다) 앞 커밋 → main.** 같은 은행을 `3320982502`(#4609 바로 앞)와 `c2d6d02aff`(2026-11-11 밤의 main, #4609 뒤 아홉 커밋)의 빌더로 재생해 같은 자로 쟀다. 그 PR 이 모델 없는 표본에서 낸 수(길 위 17/79 → 81/81 ·
길 폭 전체 0/73 → 68/73 · 도착 안쪽 19 → 84/86)와 같은 방향이다 — 그 PR 이 «리드 몫»으로 남긴 Terra 판의 «후»가 이 표다.

| 칸 | 전 `3320982502` | 후 `c2d6d02aff` | 그 가운데 게임 판 10 | 장소 판 39 | PR 이 낸 수(모델 없는 표본) |
|---|---|---|---|---|---|
| 출구가 길 위(길 있는 맵) | 10/43 | 40/43 | 10/42 → 40/42 | 0/1 → 0/1 | 17/79 → 81/81 |
| 가장자리 출구가 길 폭 전체 | 0/39 | 37/43 | 0/38 → 37/42 | 0/1 → 0/1 | 0/73 → 68/73 |
| 도착 칸이 길 위 | 11/46 | 43/46 | 10/44 → 42/44 | 1/2 → 1/2 |  |
| 도착 칸이 가장자리 줄 안쪽 | 6/46 | 45/46 | 5/44 → 44/44 | 1/2 → 1/2 | 19 → 84/86 |
| 도착해 안쪽을 봄 | 4/46 | 46/46 | 2/44 → 44/44 | 2/2 → 2/2 |  |
| 이긴 적이 맵에 남음 | 11/12 | 0/12 | 11/12 → 0/12 | 0/0 → 0/0 | (#4612) |
| 필드 그림 ≠ 전투 그림 | 8/12 | 0/12 | 8/12 → 0/12 | 0/0 → 0/0 | (#4612) |
| 주제 밖 전투 배경(숲) | 6/31 | 1/31 | 6/23 → 1/23 | 0/8 → 0/8 | (#4612) |
| 상자에서 재료가 나옴 | 25 | 13 | 16 → 4 | 9 → 9 | (#4612) |
| 곁 퀘스트가 본편 목표를 바꿈 | 77 | 2 | 77 → 2 | 0 → 0 | (#4611) |
| 출하 차단 | 9 | 13 | 9 → 13 | 0 → 0 |  |
| 없는 그림 줄(art-gap) | 0 | 19 | 0 → 19 | 0 → 0 | (#4615 — 적기 시작) |

| 게임 판 | 그때와 같은 결과의 쓰기(전 → 후) | 출구가 길 위 | 길 폭 전체 | 도착 안쪽 |
|---|---|---|---|---|
| `fun-v2` | 137/183 → 137/183 | 0/2 → 2/2 | 0/0 → 0/0 | 2/2 → 2/2 |
| `fun-w1` | 89/111 → 89/111 | 4/4 → 4/4 | 0/3 → 4/4 | 1/4 → 4/4 |
| `fun-w2` | 49/62 → 47/62 | 0/4 → 4/4 | 0/6 → 4/6 | 0/6 → 6/6 |
| `fun-w3` | 56/58 → 54/58 | 0/6 → 4/6 | 0/6 → 4/6 | 0/6 → 6/6 |
| `fun-x1` | 47/49 → 39/49 | 2/8 → 8/8 | 0/8 → 8/8 | 0/8 → 8/8 |
| `jrpg-v2` | 58/110 → 58/110 | 1/2 → 2/2 | 0/2 → 2/2 | 0/2 → 2/2 |
| `jrpg-w1` | 100/108 → 100/108 | 0/6 → 6/6 | 0/5 → 5/6 | 0/6 → 6/6 |
| `jrpg-w2` | 28/50 → 27/50 | 1/2 → 2/2 | 0/0 → 2/2 | 2/2 → 2/2 |
| `jrpg-w3` | 65/76 → 62/76 | 2/8 → 8/8 | 0/8 → 8/8 | 0/8 → 8/8 |
| `jrpg-x1` | 75/76 → 75/76 | 0/0 → 0/0 | 0/0 → 0/0 | 0/0 → 0/0 |

- 출구·도착 다섯 칸이 그 PR 의 표본과 같은 방향·같은 크기로 움직인다. 은행의 출구 43개는 거의 전부 게임 판의 것이다(장소 판은 한 곳만 까는 과제라 맵 사이 출구가 1개뿐이다).
- 두 커밋 사이의 다른 PR(#4611 잠김 글·목표 대상, #4610 레벨, #4612 테마 적·배경·상자, #4613, #4615, #4618)도 같은 표에 잡힌다 — 이긴 적이 남음 11/12 → 0/12, 필드≠전투 그림 8/12 → 0/12, 주제 밖 배경 6/31 → 1/31.
- **대조가 «나빠짐»으로 짚은 것**(은행의 쓸모 — 화면 미검증, 빌더 쪽이 볼 것): 출하 차단 9 → 13 은 새로 생긴 `entrance-off-art` 다섯(`jrpg-w3` 3 · `fun-w3` 1 · `jrpg-w1` 1 — 설원·사막 세계)에서 사라진 `locked-exit-silent` 하나(`jrpg-w2`)를 뺀 것이고, `fun-w3` 는 main 에서도 출구 6개 가운데 2개가 길 밖이다(`눈보라 마을 →겨울 시장 45,3×1` · `얼어붙은 호수 →겨울 시장 20,31×1`). `fun-x1` 의 기계 «완료» 1 → 0 은 아래 한계(판정은 되살리지 못한다)에 든다.
- 그림 세 짝을 직접 봤다(`fun-x1` 초승달 궁전 · `jrpg-w1` 겨울 장터 · `jrpg-w3` 모래바람 대상단): 전에는 가장자리 한가운데의 맨땅 한 칸이 출구였고, 후에는 길이 가장자리까지 이어져 그 끝의 길 폭 전체가 출구다. 나머지 그림은 보지 않았다.

**알려진 한계.**

- **명세는 그때 빌더가 낸 결과에 대한 모델의 반응이다.** 빌더가 바뀌면 뒤쪽 고치기 호출(그때 생긴 이벤트 id 를 짚는 `patch_event_page`, 그때의 관문 항목을 닫는 `todo`)은 과녁을 잃는다. 표의 «그때와 같은 결과의 호출»·«못 찾은 id»가 그 수다. 은행이 재는 것은 «같은 명세에서 빌더가 무엇을 짓는가» 이지 «모델이 새 빌더와 무엇을 만드는가» 가 아니다 — 뒤쪽은 Terra 판이 잰다.
- **기계 «완료» 판정은 그때 판정을 되살리지 못한다.** 재생에는 편집기의 적용 검증·정규화(`applyProposedProject`)와 모델 쪽 판정자가 없어 끝맺음 관문이 짚는 항목이 한두 개 다르고(fun-x1 첫 턴: 그때 9건, 재생 11건 — «같은 줄이 두 번» 둘이 더 나온다), 대본에는 그 항목을 고치는 호출이 없어 고리가 멈춘다. 전/후를 견주는 수로만 쓴다.
- **코드 지형 마을·동굴·던전의 배치는 저장본과 같지 않다.** 땅 미리보기에 쓴 첫 소금과 동굴·던전의 세션 덧값(`session.nonce`)은 저장본에 남지 않는다. 구성기 세계(사막·설원…)와 칸 배치로 깐 실내는 타일까지 같다. 전/후 두 재생끼리는 같은 값으로 짓는다.
- **명세는 낡는다.** 청사진 규칙·도구가 바뀌면 옛 명세의 뒤쪽 호출이 줄줄이 빗나간다. 표의 «그때와 같은 결과의 쓰기 호출»이 판마다의 나이다 — 낮은 판의 수는 «그 명세로 지금 빌더가 지은 다른 게임»의 수로 읽는다. 은행은 새 판을 뽑아 넣어 젊게 유지한다(측정 묶음을 돌릴 때마다 `extract`).
- **공용 DB 는 은행에 없다.** 재생은 이 기계의 `shared-content.sqlite` 를 읽는다(하네스가 판마다 복사해 쓰는 그 파일). 다른 기계·다른 판본의 DB 에서는 사람 그림 고르기가 달라질 수 있다. `replay.json` 의 `sharedContent` 가 올린 수를 적는다.
- 소금 기록이 없는 옛 판(2026-11-10 의 여덟 판 — 장소 설계 기억 B4b 이전)은 장소 이름에서 정한 소금으로 짓는다.
- 재생한 호출 가운데 모델·그림·네트워크가 있어야 하는 것(`generate_art`·`draw_object`·`store_*`·`recommend_bgm`)은 부르되 결과를 믿지 않는다. 시간 예산으로 멈추는 단계(필수 전투 레벨 맞춤)는 기계가 바쁘면 결과가 달라질 수 있다.
- 은행의 게임 열 판은 요청 두 가지(「재밌는 게임」·「판타지 RPG」)뿐이다 — 장르 폭은 측정 묶음 `r1-*` 을 뽑아 넣어야 넓어진다.

**그대로 못 되살린 것의 수**(`c2d6d02aff` 재생, 호출 2,871개): 재생하지 못한 호출 8(`fun-w3` 4 · `jrpg-v2` 4 — 대본이 남았는데 턴이 끝났다) · 지금 재생본에서 못 찾은 id 를 쓴 호출 826(빌더가 달라져 그 이벤트가 없거나, 판정자가 덧붙였던 할 일 항목) · 모델·그림이 있어야 하는 호출 32(`generate_art` 21 · `draw_object` 9 · `recommend_bgm` 2) · 판정자가 다시 연 자리에서 대본을 이어 붙인 것 38 · 이름이 바뀐 도구 6 · 다시 보낸 청사진 4판(`fun-v2`·`fun-w1`·`jrpg-v2`·`jrpg-w1`). 판마다의 수는 결과 폴더 `bank.txt` 의 「그대로 못 되살린 호출」 절과 `<판>/replay.json` 의 `calls` 에 있다.

**PR 하나의 전/후 쪽 · 남은 사례 쪽**(Python + Pillow, 자체 완결 HTML — 그림은 data URI):

- `python3 scripts/qa/assistant-v2/specBank/prPage.py <ab 결과 폴더> <out.html> <제목> "판:맵,판:맵"  [메모.html]` — 바뀐 판과 그 판의 칸(목적 탐침의 맵마다 줄 포함) · 1배 맵 짝 · 은행 전체 대조. 맵 짝은 **직접 본 것만** 넣는다.
- `python3 scripts/qa/assistant-v2/specBank/cases.py <결과 폴더> <out.html> <라벨> [판,판…]` — 그 빌더로 지은 은행에서 `entrance-off-art` 출하 차단과 길 밖·폭 부족 출구를 판 · 맵 · 칸 · 검사 글 · 1배 자른 그림(빨강 = 이벤트·출구 칸, 하늘색 = 검사가 말한 입구 그림 칸)으로 낸다. 길이 아예 없는 맵의 출구는 따로 표시한다. 단계 주인에게 넘길 목록이다.

**첫 사용 — PR #4617 «맵은 목적으로 깐다»(사막 번들), 2026-11-11.** 전 = main `2c58c6f593`, 후 = 그 main 에 PR 머리 `2d752ca286` 을 합친 나무. 49판 가운데 **사막 세계 세 판만** 바뀌었다(나머지 46판은 모든 칸이 같다 — 다른 세계를 건드리지 않았다는 증거). `fun-x1`: 바깥 건물 58 → 14 · 들어가지는 건물 1/58 → 4/14 · 역할 있는 건물 1/58 → 6/14 · 길 몫 6.9% → 8.2% · 바깥 넓이 8,252 → 4,662칸. `jrpg-w3`: 55 → 16 · 2/55 → 5/16 · 2/55 → 8/16 · 7.1% → 9.0% · 8,252 → 4,962칸. 출구는 그대로 40/43.
대조가 짚은 것 가운데 빌더 몫은 하나였다 — 두 판의 「잠든 태양의 피라미드」 아래 성문 밑 출구 4칸이 `entrance-off-art`(출구는 맵 마지막 줄, 검사가 본 문 그림은 바로 위 줄). 나머지 나빠짐(`quests-min` · 관문 항목)은 **명세가 낡아서** 생긴 것이었다: 그때 모델이 큰 맵의 좌표로 보낸 호출(`create_quest` (45,26) · `author_opening_stage` (19,35) · `set_start_position` (19,34))이 작아진 맵 밖이라 거절됐다. **맵 크기를 바꾸는 빌더 변경에서는 은행의 «나빠짐» 가운데 좌표를 품은 호출의 실패를 먼저 가른다**(`replay.json` 의 `calls.okToFail` — 전에는 성공, 후에는 실패한 호출) — 그 부분은 실제 모델 판이 답한다.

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
- **로직만 넣는 요청의 가벼운 지시문(2026-11-01, `prompt.ts` editOnlyRequest·leanPromptFor, 끄기 `OPRN_V2_LEAN_PROMPT=0`)**: 지은 맵에 로직만 넣는 요청(게임 하나·빈 프로젝트·장소 짓기 낱말 PLACE_BUILD_WORDS 가 아님)에서 장소 카드·실내 칩셋 목록·짓기 동사(make_place·edit_place 등 8개)를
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

## v1 비교 결과 (2026-10-23, 코드 e06766bd8d)

같은 모델(로컬 CLI Sonnet 5.5 high, Argon 할당량 막힘 → 둘 다 «조수 대용»), 실제 입력창, 사례마다 새 프로젝트, 저장 재로드 10/10.
점수는 v1/v2 를 모르는 Opus 검수자 둘이 A/B 1배 그림으로(같은 사례는 같은 검수자). 보고서 `~/claude-viz/assistant-v2-report.html`.

| | v1 | v2 |
|---|---|---|
| 눈가림 평균(10점) | 6.7 | 5.5 (v1 6승·v2 3승·무 1) |
| 조수 시간 합 | 38분 | 20분 (큰 실내 9~11분 → 2~3분) |
| 토큰(본+비평, 캐시 포함) | 15.0M | 0.82M |

v2 가 이긴 것: 마을(광장), 동굴(보이는 적), 던전(근소). 크게 진 것: 천문대(큰 망원경이 작은 것으로 밀림), 컷신(목표 칸이 집에 막혀 1~2걸음 — 미리보기 검사가 못 잡음),
방 고치기(북쪽 문 불가 + 다시 짓기에서 바닥이 돌로 바뀜). 선술집도 바닥이 돌이라 짐. **기본은 v1 유지.**
다음 손볼 곳: 「큰 ○○」 주인공 물건 지키기, 테마별 바닥 재질 고정, 컷신 걷기 경로를 실제로 따라가는 검사, 실내 북벽 문 그림, 자리 낱말(«홀 한쪽»), 역할에 맞는 NPC 그림·얼굴.


## 첫 판 초안 데이터 — 세계관·주인공·동료·직업·기술·물건·적 (2026-11-24 ideal-flow-draft)

**왜.** 오너 이상 흐름 1·2: 첫 프롬프트(「이세계에 떨어진 마왕 살아남기」) 하나로 AI 가 세계·주인공·데이터와 맵 3~5장을 초안으로 잡아야 한다. 실측(첫 판 저장본 4판): 맵 3장은 나오지만 세계관 0·새 동료 0·새 직업 0, 첫 판 도구 39번 중 자료집 쓰기는 보스 1번. 도구를 실어도 모델은 자료집 도구를 거의 부르지 않는다.

**어떻게.** 모델은 청사진에 이름과 한 줄만 적고, 레코드는 결정적 함수가 짓는다.
- 청사진 칸(`src/project/gameBlueprint.ts`): `cast{hero, companions[≤3], boss}`(name·role·looks·bio·skill) · `world{name, premise, rules[≤4], tones}` · `items[≤8]`. 다시 쓰기가 칸을 빼면 앞 청사진 것을 물려받는다(`tools/verbs/blueprint.ts`).
- 빌더 `story/draftCast.ts` `applyDraftCast(project, request)`: 세계 허리가 비었으면 world(없으면 오프닝·목표·요청 글)로 채우고, 주인공 이름·이 게임 직업(주인공 직업이 프리셋일 때), 동료 2명 이상(배우·직업·대표 기술, 싸우는 게임만 시작 파티), 인물 소개 `project.characters[<배우 id>]`·보스는 `characters.boss`, 프리셋이 아닌 아이템이 셋이 될 때까지 청사진 물건, 싸우는 게임에 이 게임 적이 0이면 보스 적. id 는 `*_cast_*` 고정이라 두 번 돌아도 같다. cast 가 비면 파티·청사진에서 채운다(대체 이름 리안·세라·카이·유나).
- 끝맺음 단계 `finish/stages/draft-cast.ts`(assembly 128 — 출하 기본값 130 앞, 주인공 이름을 먼저 정한다). 팀 실행 첫 MVP 는 맵 담당만 돌아 이 단계가 안 타므로 `scripts/lib/piTeamRuntime.ts` 의 finish 가 병합본에 같은 함수를 부른다(`firstMvpRoute(base, task).team`).
- 팀장 지시문 `FIRST_MVP_DATA_RULE`(`piAgent/team.ts`): 맵 배정 뒤 assign_task_agent mode=project 로 자료 한 번.
- 게임 하나 요청은 `set_world_canon` · `upsert_character_profile` 을 처음부터 싣는다(`tools/toolExposure.ts` `WHOLE_GAME_ALWAYS`).
- 재는 법: `npx vite-node --script scripts/qa/draft-cast-replay.mts -- <out.json> <이름=after.json.gz|blank:<청사진 json>|count:<after.json.gz>>`(모델 없음, 장르 하나씩 — 저장본 여럿을 한 프로세스에 실으면 힙이 넘친다). 실제 조수 판은 작은 일 다섯째 묶음 `start-maou` 를 더했다.
