> 저장소 전환 안내(2026-09-21): 아래 옛 원격 DB·설정·명령은 과거 기록이다. 현재 저장·이관 지침은 [프로젝트 저장 전환](storage-retirement.md)과 AGENTS를 따른다.

## 생활(농사·낚시·동물) 조수 경로 닫힘 — `LIFE_SIM_ENABLED` (2026-11-24, qa1124 항목 12 L3)

- 깃발 하나(`electron/shared/lifeSim.ts`)를 편집기(L2)와 조수가 같이 읽는다. false 이면 도구 16개 — `upsert_life_skill` · `upsert_life_system` · `upsert_tool_action` · `configure_life_economy` · `upsert_fish_species` · `delete_fish_species` · `configure_fishing` · `configure_seasonal_forage` · `configure_museum` · `configure_collections` · `upsert_farm_building_type` · `upsert_home_decoration_type` · `upsert_farm_animal_building` · `set_session_farm_state` · `create_farm_plot` · `define_crop` — 가 `TOOL_REGISTRY`(`allTools()`·`activeTools()`·`getTool`·`find_tools`·헤드리스/MCP 목록)에서 빠진다. 남기는 5개: `upsert_craft_recipe` · `delete_craft_recipe` · `upsert_item_upgrade` · `set_sell_prices`(JRPG 상점·가방 「조합」·폴른 스타 공방) · `set_life_flower`(공포 장르 목숨 꽃). 이름 집합·거절 판정은 `src/editor/tools/lifeSimClosure.ts` 한 곳이다.
- v2: `toolGroups.ts` 의 `V2_GENRE_TOOLS`·`V2_DATABASE_TOOLS` 와 `topics.ts` 의 `farm`·`fishing` 작은 일 도구 목록에서 그 이름을 뺀다(「밭 만들어 줘」 분류에 닫힌 도구 0개). 농사·낚시를 말한 요청에는 `conditionalCards` 가 닫힘 안내 한 장(`lifeSimClosedCard`)을 붙여, 조수가 손으로 흉내 내지 않고 한 문장으로 「다음 버전에서 열려요」를 알리게 한다. 능력 색인(`toolCapabilityIndex.ts`)의 `life`·`monster-field-items` 레시피 쓰기 목록에서도 뺀다.
- 범용 기록 도구(`delete_database_record` · `duplicate_database_record` · `reorder_database_records` · `bulk_edit_database` · `prune_unused` apply …)는 이름이 아니라 **결과**로 막는다: `toolRunner.ts` 의 쓰기 경로에서 조수 실행(`ctx.assistantRun`)이 `database.crops`·`lifeSkills`·`farmAnimalSpecies`·`fishSpecies`·`farmBuildingTypes`·`homeDecorationTypes` 중 하나라도 바꾸면 `life-sim-closed` 로 거절하고 draft 를 버린다. 읽기(`get_database_records` 등)는 이 줄을 지나지 않아 그대로 허용된다.
- 코드는 지우지 않았고 사용자 프로젝트의 생활 데이터·런타임도 그대로다. 시험이 켠 상태를 보려면 `vi.mock("../electron/shared/lifeSim", …)`(teamCollab 선례). 계약 시험: `test/lifeSimToolClosure.test.ts`(allTools() 에 16개 0개, 5개 전부 있음). 작은 일 30가지의 농사 과제는 **의도적 거절**이라 기준선에서 달라진다. 플레이 프리셋 `life-economy` 5종(작물·낚시·채집·가공·꾸러미)은 아직 닫힌 도구 이름을 지침에 적고 있다 — 후속.

## TypeScript 이벤트 스크립트 도구 `author_script` · `dry_run_script` 외 7개 (2026-10-31)

조건·계산·반복·여러 갈래가 얽힌 이벤트 로직(조합 자물쇠·레버 순서·가격 공식·시간대·소지품·확률)을 명령 수십 줄 대신
`script` 명령 하나(TypeScript, `game` API)로 쓰게 하는 도구 묶음 — `check_script`·`author_script`·`edit_script`·`dry_run_script`·
`get_script_api`·`upsert_script_module`·`list_script_modules`·`read_event_as_script`·`write_event_as_script`(`src/editor/tools/scriptTools.ts`).
쓰기는 먼저 컴파일하고 오류면 영어 진단으로 거부한다(모델이 고쳐 다시 부른다). 일반 이벤트 도구는 컴파일되지 않은(또는 소스와
해시가 다른) `{kind:"script"}` 를 `script-not-compiled` 로 거부한다(`commandArgs.ts` `validateLowLevelCommandArray`).
v2 는 로직 낱말(`SCRIPT_TIER`)이 맞으면 네 도구를 처음부터 싣는다. 스킬 `event-scripts`. 계약·표: `openwiki/script-sandbox.md` 「조수 도구」.

## 설정집 쓰기 `upsert_world_codex` · 인물 한 줄 소개 · 데모 「이야기」 탭 (2026-10-29)

전에는 설정집(`project.world`)에 쓰는 길이 대화 추출기와 화면 수동 편집뿐이어서, 코드로 짓는 대표 데모 넷은 자료집 「이야기」 탭(세계 개요·설정집·인물)이 모두 비어 있었다(구운 chrono-bell 실측: worldCanon 없음, 문서 0, 프로필 0).

- `upsert_world_codex`(`src/editor/tools/worldCodexTools.ts`): 문서 최대 32장, 관계 최대 64줄을 한 번에 넣는다. 같은 id 면 그 문서를 통째로 고치고, 잠긴 문서는 `locked` 로 거절한다. 출처는 `manual` 한 줄(kind knowledge, basis explicit)로 남겨 대화 추출기가 덮지 못하게 한다. `visibility:"ai-hidden"` 은 작가 전용 비밀(반전, 아직 게임에 없는 기획)이다. refs 가 없는 맵·이벤트·아이템·액터를 가리키면 `reference-not-found`, 관계 끝이 없는 문서여도 같은 코드로 거절한다. 출처 시각은 기존 최댓값 다음 순번이라 같은 입력이면 같은 결과다(굽기 재현).
- `upsert_character_profile` 에 `note`(한 줄 소개, 200자)를 더했다. 「인물」 탭에 「한 줄 소개」 칸이 생겼고, 목록 줄과 머리 부제에 보인다. 이전에는 이 탭에서 다른 칸을 고치면 note 가 지워졌다(`patchProfile` 이 note 를 안 옮김).
- 화자 색은 `displayName` 이 대사 화자 이름과 같을 때만 붙는다. 이벤트 `characterId` 는 그 이벤트의 모든 줄에 한 프로필을 입히므로 데모 lore 는 이벤트에 characterId 를 달지 않는다.
- 데모마다 lore 파일 하나(`src/project/flagship/*Lore.ts`, 데모 브랜치 `agent/demo-lore`)가 세 도구로 칸을 채우고 빌더 끝(`serialize` 직전)에서 한 줄로 부른다. 공용 도우미는 `src/project/flagship/loreKit.ts`(`loreExec`, `writeCodex` 는 없는 ref 만 빼고 쓴다, `demoLoreProblems`).
- 회귀 경보: `bake-flagship-demos.mts` 가 데모마다 `demoLoreProblems` 를 돌려 하한(문서 12, 프로필 3, 개요 본문 400자) 아래면 `[demo-lore] … 「이야기」 탭이 비었다` 를 찍는다. 전체 굽기 없이 lore 파일만 시험하려면 `scripts/content/check-demo-lore.mts --demo <id> --in <구운 project.json>`(멱등성도 본다).
- 원작 IP 고유명 경보: `bake-flagship-demos.mts` 가 `<id>.play.json` 을 쓴 직후 `validateShippedPlayJson(id, playJsonText)`(`src/project/flagship/ipCleanliness.ts`)를 돌려, 플레이어에게 보이는 글(맵 이름·이벤트 대사/선택지/화자·데이터베이스·엔딩·제목·저널·용어)에 원작 고유명이 있으면 경로(`[ip-clean] maps.<id>…: 「낱말」`)를 찍고 비0 종료한다. 낱말 = 데모 `styleLock.bannedProperNouns` + 전역 `BANNED_IP_PROPER_NOUNS` + `WIZARDING_ORIGINAL_NAMES`(스토어 `seedBundles.mts` 의 `WIZARDING_SCRUB_PAIRS` 왼쪽 낱말 + 대체 기숙사 이름 — 한 소스). 번들 타일셋 참고문서는 `bundledTilesetRef` 포인터라 걷지 않는다. 조수도 같은 검사를 `run_lint` 로 닿는다: `lintOriginalIpNames`(`src/project/lint/originalIpLint.ts`, 낱말은 `WIZARDING_ORIGINAL_NAMES` 만)가 경고 `original-ip-name` 을 낸다(`game-scene-polish` 스킬 §8·경고 코드 표, 능력 색인 `scene-polish`).

## 평면도대로 버들항 맵 칠하기 `paint_beodeul_plan` (2026-10-29)

참고 지도 그림(화산 지대 필드·폐허 마을·눈 덮인 산 요새)의 배치를 칸 단위로 옮기는 쓰기 도구다. 『폴른 스타』 2막 B5·B6 은
처음에 이 일을 데모 코드가 맵 배열을 직접 칠해서 했고, 그러면 「조수와 에디터로 만들 수 있다」는 증거가 되지 못했다(감독 규칙).
그래서 같은 칠하기를 도구로 올렸고, 데모(`src/project/flagship/fallen/act2Places.ts` 계획 → `act2Opening.ts` exec)는 이제 이 도구만 부른다.

- 파일 `src/editor/tools/beodeulPlanTool.ts`, 레지스트리 `toolRegistry.ts`(map·tile 도메인), 라벨 「평면도대로 맵 칠하기」.
- `plan` 은 같은 길이의 줄 배열이다.
  - `#`: 바위 능선(윗면 오토타일, 열린 칸 바로 북쪽 두 줄은 앞면). 던전 gap 바위와 같은 규칙이다.
  - `.`: 땅(`groundKit` 흩뿌림).
  - `:`: 길(`pathKit`). `pathStyle` 이 pattern 이면 무늬를 그대로, scatter 면 흩뿌린다. `pathBlend`% 가장자리를 해지게 한다.
  - `f`: 해진 돌바닥(`floorWear`%).
  - `W`: 깨끗한 돌바닥.
- `x`·`y` 를 주면 구역만 칠한다. 요새 북문 밖 눈길·벼랑 띠가 이렇게 칠해진다(`pathStyle: scatter`, 눈 키트).
- `props[{kit,x,y}]` 는 평면도 좌표로 찍는다.
- `burnt[{kit,x,y,collapse}]` 는 그 집 키트 자리를 불탄 집터로 바꾼다. 들어가는 것은 다음과 같다.
  - 돌 기단 테두리, 숯 바닥, 귀퉁이 숯 기둥, 선 서까래(난파선 늑골).
  - 숯더미·탄 판자·쓰러진 들보·불씨.
  - left·right 면 그 집 지붕 칸 3×2 를 내려앉은 판으로 떨어뜨린다.
  - 멀쩡한 통나무 벽과 덩굴을 남기면 불탄 집으로 읽히지 않았다(감독 검수 6/10).
- 일반 실행기를 그대로 탄다. 받침 규칙(던전 키트가 천장 위에 서면 거절)과 완성된 집 보호 영역이 데모에도 걸린다.
  직접 칠하기 시절에는 바위 윗면에 선 흑요석 뾰족돌 9개와 성벽 깃발이 이 검사를 피해 있었다.
- 받침 규칙 보정(`src/project/groundSupport.ts` `mountSurfaceAt`): 마을 성벽 앞면은 3층에 그려지고 1층은 바닥이다.
  그래서 벽에 거는 물건은 3층 성벽 앞면(태그 `town_wall` + `…:f`)도 벽으로 본다.

## 파티원 유대 `configure_party_bonds` · 「관계」에 유대 (2026-10-25)

- **한 콜:** `members [{actorId, talk, choiceText?, variableId?}]` → 동료마다 유대 변수(기본 `var_bond_<배우>`, 0~`max` 기본 5).
  공용 이벤트 `ce_party_bond_talk` = intro → 「누구와 이야기할까?」 선택지(동료당 하나) → 고른 동료가 파티에 있으면 대화 줄 + 상한 아래면 +1 → `ce_party_bond_check` 호출.
  없으면 「지금 곁에 없다」.
- **문턱 해금:** `unlocks [{actorId, atLeast(기본 3), comboTechId | learn | switchId, message?}]` → `ce_party_bond_check` 에 「유대 ≥ N 이고 해금 스위치 꺼짐」 fork 하나씩.
  `comboTechId` 는 그 연계기 `comboRequires` 중 **이 동료 줄의 기술을 learnSkill** 해 연계기를 연다(연계기에 그 줄이 없으면 거절 — upsert_combo_tech 로 requires 부터).
  시작할 때 이미 아는 기술이면 경고한다(해금이 아무것도 막지 않음). 스위치는 늘 켠다(생략하면 `sw_bond_<배우>_<N>`) — 대사 분기는 이 스위치나 변수 비교로.
- **모닥불:** `campfires [{mapId,x,y}]` → 칸마다 투명 조사 이벤트(셀프 스위치 A 로 한 번, 뒤로는 불씨 한 줄). 그림은 따로 찍는다.
- **다른 장면에서 올리기:** `setVariable += 1` 뒤 `callCommonEvent ce_party_bond_check`. 다시 부르면 두 공용 이벤트와 `system.partyBonds` 를 통째로 덮어쓴다.
- **엔진:** `system.partyBonds {max?, members[{actorId, variableId}]}` (`src/project/partyBonds.ts`) — 화이트리스트(`databaseRecordModel.ts`)·형태 검사(`shapeDatabaseFields.ts`)에 넣어 저장 왕복에 남는다.
  상태 메뉴 「관계」는 NPC 호감(friendship) 위에 유대 줄(「♥♥♥♡♡ 3/5」, 파티에 없으면 표시)을 먼저 보이고, 유대가 정의된 게임은 호감 기록이 없어도 「관계」 항목이 뜬다(`playerStatusMenuModel.ts`·`playerStatusMenuDetails.ts`).
- 시험 과제: `harness-data/space-craft/seed.json` `fs2-party-bonds`.

## 「드러났다」를 지도에 보이기 `stage_map_reveal` · 장면 대형 `sceneFormation` · 보스 HP 숨김 (2026-10-25)

사용자 지적(폴른 스타 1막): 「승강 장치가 드러났다」는 대사뿐이고 지도에는 아무것도 나타나지 않았다. 일반 도구로 푼다.

- `stage_map_reveal` (write, `src/editor/tools/revealTools.ts`, 도메인 event·map) `{mapId, eventId, pageId?, objectId+x+y | tiles[], afterText?, theme?(stone·machine·magic·fire), camera?(기본 true), switchId?}`.
  `objectId` 는 `stamp_object` 와 같은 공용 오브젝트 id 다. 초안에 한 번 찍어 보고 4층의 차이만 뽑은 뒤 맵을 되돌린다(이식된 그림 칸은 칩셋에 남는다).
  그 차이를 이벤트 페이지 안 `afterText` 가 든 첫 대사 바로 뒤(갈래·선택지 안까지 찾는다)에 끼운다:
  카메라 `panTo`(좌표, `target` 은 주지 않는다 — 카탈로그에 `position` 이 없어 굽기가 거절한다) → `revealInWaves`(세 물결 changeTile·먼지·흔들림·색조) → `switchId` 켬 → 카메라 `return`.
  changeTile 은 세션 칸 덮어쓰기라 저장·불러오기에 남는다. 드러난 것을 쓰게 하려면 그 칸에 같은 `switchId` 조건 페이지를 가진 이벤트를 따로 둔다.
  노출: 「드러나·나타나게·숨은 문/통로/계단·승강 장치·비밀 문·reveal」 낱말이면 `sessionToolExposure` 가 `stage_map_reveal`·`list_spatial_designs`·`find_events`·`get_event`·`show_map_region` 을 함께 연다.
- `configure_companion_rules {sceneFormation: "nearest"|"abreast"}` → `system.companions.sceneFormation`. `display:"scenesOnly"` 의 장면에서 동료가 서는 자리다.
  `abreast` = 주인공이 보는 방향에 수직으로 나란히(첫째 화면 왼쪽, 둘째 오른쪽, 그 바깥), 칸이 막히면 옛 `nearest` 로 떨어진다(`followers.ts abreastCell`).
  옛 `nearest` 는 빈 칸 중 가장 가까운 곳이라, 적이 걸어오는 쪽(주인공 앞)에 동료가 서는 일이 있었다.
- **보스 위협 하한은 기본값이다 (2026-10-30, 이세계 고딩 리뷰).** `upsert_enemy` 의 role boss(또는 id·이름의 boss/보스)는 `bossThreatScaling.scaleBossToStartParty(project, enemy, locked)` 로 시작 파티 기준 HP·공격·마력·민첩 하한을 건다. 이번 호출의 `enemy.stats` 에 직접 준 키(`explicitBossStats`)는 locked — 하한보다 낮아도 그대로 두고 경고에 「저자 값 유지 … maxHp 400(권장 600)」을 적는다(예전에는 저자가 짧은 보스전을 위해 준 400·430 을 590·560 으로 덮었다). 빠진 키만 올리고, 요약에 「보스 위협 하한을 기본값으로 적용: maxHp·attack…」처럼 **실제로 채운 키**를 밝힌다. 이미 있는 적을 고칠 때는 이번에 role:"boss" 를 다시 준 경우에만 하한을 건다(옛 호출의 명시값을 덮지 않음). `edit_enemy_pixel_sheet` 의 거신 칸 승격은 바닥값을 레코드에 직접 쓰고 stats 를 넘기지 않는다(명시값으로 잠기지 않게).
- **걷기 칩 적 (2026-10-30).** `upsert_enemy.enemy.walkChip {characterResourceId, characterIndex}` 는 몬스터 그림 대신 걷기 칩(오른쪽 보기)이 전투에 서게 한다 — 사람 적·결투 상대용. 풀리지 않는 id 는 후보 목록과 함께 거부(`enemy-reference-not-found`), 지우기는 `clearFields:["walkChip"]`. 상세 `openwiki/runtime-battle.md` 「걷기 칩으로 서는 적」.
- 보스 HP 숨김은 이미 있던 적 단위 `upsert_enemy {enemy:{id, hideHp:true}}` 를 쓴다(새 필드 없음). 「대형·횡대·보스 HP·체력 숨김」 낱말이면 `configure_companion_rules`·`upsert_enemy`·`upsert_troop`·`get_database_records` 를 연다.
- 「대형」은 뒤따르기(`display:"follow"`)에서도 컷신 동안 횡대로 선다(장면이 끝나 걸으면 궤적으로). 폴른 스타는 10-24 의 FF6 식 `scenesOnly`(필드에서 동료 숨김)를 걷어 다시 뒤따른다.
- 전투·저장·필드 규칙(같은 날, 사용자 7건):
  - `set_project_settings battle.enemyStillMotion:"all"|"stillOnly"|"off"` → `system.enemyStillMotion`(기본 all, 저장 안 함) — 엔진이 적 그림을 움직인다: 그림 한 장 적은 전체 몸짓, 칸 있는 도트 시트·걷기 칩은 정수 이동·기울기만 더한다. `runtime-battle.md` 「적 몸짓 엔진」.
  - `set_project_settings battle.allowAutoBattle:false` → `system.allowAutoBattle` — F 키 토글·「자동」 표시가 사라진다(`battleDom.ts`). 배우별 `ActorOptions.autoBattle` 과 별개.
  - `battle.clearStatesAfterBattle:true` → 전투가 끝나면 파티 상태 이상이 풀린다. 상태 하나는 `upsert_state clearOnBattleEnd:true|false` 가 이긴다.
    둘 다 없으면 `removalCondition` 글이 「전투 종료」일 때만 풀린다(「전투 종료 후 유지」는 남는다). 전투 불능은 풀지 않는다. 판정 `src/project/battleEndStates.ts`, 적용 `battleRewardsToSession.ts`.
  - `set_project_settings saveAccess:"savePoints"` → 메뉴 「저장」이 사라지고 자동 저장도 멈춘다. `place_savepoint`(openSaveMenu)는 그대로 저장한다. 눈에 띄게 하려면 `place_savepoint objectId:"kit:beodeul_city/bd-pick-dungeon-theme-crystal-pedestal"` — 오브젝트를 x,y(왼쪽 위)에 찍고 이벤트는 그림 맨 아래 줄 가운데에 투명하게 둔다(기본 크리스탈 칩은 회색 돌처럼 보여 눈에 안 띈다). `prompt:"기록하시겠습니까?"` 를 주면 예/아니오 뒤에만 저장 칸을 열고, `sparkleRadius`(objectId 를 주면 기본 2)는 페이지 `nearSparkle` 로 플레이어가 그 반경에 들어올 때 반짝임을 한 번 터뜨린다(런타임 `playSceneFieldStaging.syncNearSparkles` — 반짝임은 그 칸 줄의 인물 깊이+0.5 에 그려 앞줄에 선 주인공이 가린다, 2026-10-29).
  - `tune_field_enemies {mapIds?, sightRange, vision, pace, lungeSteps, lungeSpeed}` — 이미 놓인 보이는 적을 한꺼번에 추격형으로. 덮치기는 `movement.chaseLunge {steps, speed}`:
    놀람(`sightAlert`) 멈춤이 끝난 뒤 첫 steps 칸을 speed 랭크 걸음으로 쉬지 않고(`playSceneAutonomous.ts`). speed 는 7(80ms/칸)까지 받는다 — 주인공보다 빠른 추격자는 12칸마다 숨을 고르고, 피할 길은 시야 끊기·엄폐·숨는 곳(`openwiki/field-enemy.md` 「추격 박자와 전술」).
  - 랜덤 조우 끄기는 `set_encounter_table {entries:[], encounterRate:0}`. 보이는 적으로 레벨을 올리게 하려면 `place_field_enemy respawnSec` 로 다시 나타나는 적을 둔다.
  - 연계기 「얼굴 교차」 컷인의 흉상(결의 표정)은 런타임이 고르는 그림이라 데이터에 이름이 없어 스토어 판본에 빠졌다(폴른 스타 1.20). 고르는 순서를 `src/project/comboBust.ts` 하나로 모으고 `webExportAssets` 가 같은 그림을 싣는다.
  - 노출: 「자동 전투·상태 이상 풀림·세이브 포인트·메뉴 저장」 → set_project_settings·upsert_state·place_savepoint, 「랜덤 조우·보이는 적·덮치·멀리서」 → set_encounter_table·tune_field_enemies·place_field_enemy.
- 조수 트랙 과제: `harness-data/space-craft/seed.json` 의 `fs-boss-squad-first`·`fs-boss-hidehp`·`fs-reveal-lift`·`fs-battle-noauto`·`fs-battle-combo-faces`·`fs-state-clear-after`·`fs-foe-lunge`·`fs-foe-no-random`·`fs-save-points`·`fs-party-follow`.

## 이야기 흐름 읽기 `get_story_outline` · `read_story_script` · `set_scene_summaries` (2026-10-25)

같은 파일 `dialogueTools.ts`. 모델은 자료집 「대사 › 대본」 과 같은 `buildStory`([editor-database.md](editor-database.md) 「대본」 절). 별칭 「이야기 흐름·대본 읽기」(줄거리·전체 흐름·1막·대본…)와 「대사 관리·윤문」 양쪽에 걸린다.
윤문 순서(레시피 `dialogue-polish`·Pi 프롬프트): **개요 → 장면 본문 → 고치기 → 요약 남기기**.

- `get_story_outline` (read) `{chapter?, includeSide?}` — 막·장·장면(본줄 S…, 곁가지 B…)마다 장소·발동·조건·줄 수·한 줄 요약(저장된 것 또는 «(자동)»), `cast`(화자·줄 수·장면 수·말투 메모), `styleRules`.
- `read_story_script` (read) `{chapter?, from?, to?, scenes?[], speaker?, includeSide?, maxChars?(기본 14000, ≤40000)}` — 대본 글:
  `### S12. 장소 — 제목` · `(발동 · 조건)` · `요약` · `화자: 대사 ⟨S12.3·a1b2c3⟩` · `(내레이션): …` · `[지문]` · `[선택지]` + `> 갈래` · `{조건}`. 쌍둥이 장면은 한 줄로 줄인다. 넘치면 `nextFrom`.
  폴른 스타 1막 본줄 전체 ≈ 16.5k자.
- `rewrite_dialogue` 는 이제 `{ref:"S12.3", hash:"a1b2c3"}`(꼬리표 그대로)도 받는다 — `id` 대신 `ref`, 해시는 6자 이상 앞부분이면 원문 해시로 푼다(원문이 바뀌었으면 그대로 거절). 받은 줄 결과에 `ref` 를 붙인다.
- `set_scene_summaries` (write) `{items:[{scene:"S3", summary}]}`(≤60, 200자, 빈 글은 지움) → `project.dialogueDesk.sceneNotes`. 개요와 화면이 자동 요약 대신 이것을 보인다.
- 장면 번호는 프로젝트가 바뀌면 다시 매겨진다 — 저장 키는 장면 id(`ev/<맵>/<이벤트>/<쪽>`)이고 번호는 읽을 때마다 새로 받는다.

## 공식 윤문 스킬 `dialogue-polish` · 윤문 린터 `lint_dialogue` — general-good-writing(코드 연규) (2026-10-29)

사용자 결정: 「general-good-writing 을 이 에디터의 공식 윤문 스킬로 쓰고, 크레딧에 코드 연규를 넣는다.」 원본 https://github.com/code-yeongyu/general-good-writing (커밋 `eeb868e`).
**라이선스:** 원본 저장소에는 LICENSE 파일이 없다. 저작자가 크레딧 표기를 조건으로 사용을 허락했다(2026-10-30). 크레딧은 `ATTRIBUTION.md` 와 「설정 → 정보」.

- **스킬** `assistant-skills/dialogue-polish/SKILL.md`: 게임 글(대사·자막·선택지·아이템 설명·퀘스트·엔딩)에 원본 규칙을 적용하는 지침. fiction 프로필, 블로그·리포트 전용 규칙(레지스터·마크업·문단 길이·뼈대·리듬 지표)은 빼고 어휘·번역투·모델 틱·추상명사 주어·「A가 아니라 B」·서사체 종결·em dash·가운뎃점·설명조만 적용한다. 인물 말투가 먼저(남긴 적중은 이유를 적는다), 대화창 줄 수·검색 키 문자열·제어 코드는 그대로. 「폴른 스타」 1막 개고에서 쓴 방식이다.
- **원본 규칙 문서**는 `assistant-skills/dialogue-polish/references/{ko,en}/*.md` 에 바이트 그대로(ko: README·guide·lexical-tells·discourse-tells, en: README·lexical-tells·discourse-tells).
- **스킬 부분 문서(part)**: 번들러(`scripts/content/bundle-assistant-skills.mjs`)가 스킬 폴더의 `references/**/*.md` 를 `src/assets/assistantSkillParts.json` 으로 따로 굽고, 첫 번들 JSON 에는 목록(id·글자 수)만 남긴다. `read_assistant_skill({id, part:"ko/README"})` 의 `prepare` 가 그 JSON 을 동적 import 한다(편집기 첫 번들 밖, 약 140KB). part 없이 읽으면 결과 `parts` 에 목록이 온다. pixel-dot-authoring·pixel-fx-animation 의 references 도 같은 길로 읽힌다. `--check` 는 두 파일을 함께 본다.
- **린터** `src/vendor/general-good-writing/`: 원본 `scripts/src` 에서 로컬 규칙 경로가 import 하는 32개 파일(바이트 그대로) + 깎은 `jev/client.ts`(판정 서버 클라이언트·키·node:crypto 제거) + OPRN 진입점 `local.ts`(`lintLocal`, `scan(jev:null)`). 출처·수정 내역은 그 폴더 `README.md`. 판정 모델(Jev, TypeSafe API)은 쓰지 않는다: 키·네트워크 없음.
- **도구** `lint_dialogue`(`src/editor/tools/dialogueLintTool.ts`, read): `texts`(새로 쓴 글) 또는 `lineIds`·`mapId`·`eventId`·`speaker`(대사 색인 `collectDialogueLines`, 설명 포함)를 받아 대사마다 적중(가족·심각도·걸린 말·처방)을 돌려준다. 대사 안 `\n` 은 공백으로 펴서 한 대사 한 줄로 이어 한 번에 검사하고, 적중 문장을 담은 대사에 되돌려 붙인다. 리듬·문단 지표는 돌려주지 않는다.
  린터는 비동기라 `prepare` 가 동적 import + 검사를 해 두고 동기 `run` 이 같은 글의 결과(최근 8개 캐시)를 꺼낸다. `prepare` 없이 부르면 `lint-not-prepared`.
- **번들 경계**: 린터는 `prepare` 의 동적 import 로만 들어온다 → 편집기 첫 청크 밖, 내보낸 플레이어 그래프 밖(`openwiki/licensing.md` 「코드 경계」). 확인: `npm run build:player` 결과 `dist-player` 에 린터 문자열 0건(아래 시험).
- **읽게 하는 길**: Pi 시스템 프롬프트 「윤문」 한 줄(`systemPrompt.ts`), 작업 레시피 `dialogue-polish` 의 read·verify·policy(`toolCapabilityIndex.ts`), 대사 라우팅 카드(`ai/v2/game.ts`), find_tools 별칭 「윤문 검사·번역투·AI 티」(`toolAliases.ts`), 도구 라벨 「대사 윤문 검사」.
- **코딩 에이전트**: `node scripts/content/lint-game-text.mts <파일> [fiction] [--lang ko|en]` — 같은 린터, 원본 CLI 보고서 형식.
- **크레딧**: 루트 `ATTRIBUTION.md`, 「설정 → 정보」의 「크레딧」 절(이름은 `translate="no"`, 설명 문장은 en/ja/zh 카탈로그).
- **헤드리스 시험(2026-10-29)**: `node scripts/oprn-tools.mjs --assistant --new --project /tmp/p.json lint_dialogue '{"texts":["마왕은 그것이 아니라 품격이라고 생각했다 — 결국."]}'` → 적중 3건(부정재정의 「것이 아니라」·한줄요약 「결국」·기호 「—」). 게임 안 줄(`lineIds`)도 같은 결과 형식(id·hash 포함)으로 나온다.

## 완성 뒤 대사 윤문 고리 — 실행기 단계 (2026-10-30)

사용자: 「저 윤문을 ai 조수가, 게임을 완성한다고 판단한 이후의 hook 으로 넣어서 잘 윤문하게끔 했음 좋겠거든?」 지시문 한 줄이 아니라 **실행기 단계**다(모델이 안 불러도 돈다).

- **자리**: `scripts/lib/piAgentRuntime.ts` `runPiAgent` 의 본 시도(try) 맨 끝 — v2 끝맺음/화면 검수(`options.v2.afterMain`)·오프닝/게임 시스템 완료 검사·1배 특징 확인·배치 권고·실내 완료 검사가 **다 끝난 뒤**(그 단계들도 글을 쓴다). 클로저 `runDialoguePolishHook`, 판정·글은 `src/ai/piAgent/dialoguePolishHook.ts`, 린트는 `src/editor/dialogue/dialoguePolishLint.ts`(`lint_dialogue` 와 같은 린터·같은 줄 매기기).
- **언제 도나**: 설정 켬(기본) · 읽기 전용 아님 · 팀원 하위 실행 아님(`subscribeTeamMessages`) · 다듬기 모드(`request.polish`) 아님 · 앞에서 실행이 끊기지 않음. 그리고 «이번 실행이 쓴 줄» 이 있을 때 — 게임 전체 요청(`wantsWholeGame`)이면 1줄 이상, 아니면 `DIALOGUE_POLISH_MIN_NEW_LINES`(12) 이상(큰 덩어리). 팀 모드 팀장 마무리(`piTeamRuntime` finish)에는 아직 붙이지 않았다.
- **«이번 실행이 쓴 줄»**: 대사 색인 `collectDialogueLines(includeDescriptions)`(「대사」 탭·`list_dialogue` 와 같은 색인 — 대사·선택지·자막·퀘스트·엔딩·아이템/장비/스킬 설명)에서 **실행 시작 프로젝트의 어떤 줄과도 글이 다른 줄**. 줄 id 는 명령 경로라 명령을 끼우면 밀리므로 id 가 아니라 펼친 글로 가른다.
- **글 앞 「이름: 」 라벨은 실행기가 처리(2026-10-30 2차)**: 린트 전에 `src/editor/dialogue/dialogueSpeakerLabel.ts` 가 이번 실행이 쓴 줄 맨 앞의 「이름: 」(배우·이벤트 이름·이미 쓰인 화자, 또는 8자 이하 이름 — 「주의:」「힌트:」 같은 머리말 제외)을 찾아, 그 자리에 대화창 이름표 칸(`text` 명령 `speaker`, 에필로그 say `speaker`)이 비었거나 같은 이름이면 **이름을 화자 칸으로 옮기고 글에서 뗀다**. 내부 도구 `liftDialogueSpeakerLabelsTool` 을 `runToolDefinition` 으로 불러 다른 쓰기와 같은 초안·적용 검증을 지난다(레지스트리에 없음 — 모델에게 안 보인다). 화자 칸이 없는 자리(선택지·설명·퀘스트)나 다른 이름이 있는 줄은 그대로 두고, 그 콜론 적중(`typo-colon-line`)은 세지 않는다. 상태 `dialogue_polish.speaker_labels`, 쌍 `how:"label"`. 1차 실측에서 모델에게 맡기니 Opus 는 라벨을 지우기만 해 화자가 사라졌고 terra 는 「직원이 말한다. …」 서술로 바꿔 글이 나빠졌다. 윤문 차례 지시에도 «대사를 3인칭 서술·지문으로 바꾸지 않는다» 를 넣었다.
- **린트(모델 없음)**: 고칠 계열 `DIALOGUE_POLISH_FAMILIES` = 번역투·모델틱(서사체 종결 포함)·부정재정의·은유명사·기호(em dash·가운뎃점·콜론 라벨)·사물의인화(추상명사 주어). 그 밖의 계열(한줄요약·상투구 …)은 전체 적중(`beforeAll`/`afterAll`)으로만 센다. 적중 0 이면 차례 없이 숫자만 남긴다.
- **윤문 차례(최대 `DIALOGUE_POLISH_MAX_ROUNDS`=2)**: 도구 배열을 그 차례 동안 `DIALOGUE_POLISH_TOOLS`(read_assistant_skill·get_story_outline·read_story_script·get_dialogue_context·list_dialogue·lint_dialogue·rewrite_dialogue)로 갈아 끼우고(로컬 CLI 의 이름 폴백도 막는다), 적중 줄의 id·hash·꼬리표·화자 말투 메모·적중을 실은 지시(`dialoguePolishRoundPrompt`)로 한 차례 더 돈다.
  - `rewrite_dialogue` 는 실행기가 감싼다: **스킬(`read_assistant_skill{id:'dialogue-polish'}` — 실행 안에서 한 번)과 장면 문맥(그 차례의 `read_story_script`·`get_dialogue_context`)을 읽기 전에는 거절**한다. edits 를 줄마다 갈라 **이번 실행이 쓴 줄은 `mode:'apply'`(바로 반영), 사람이 쓴 줄은 `mode:'propose'`(「대사」 탭 제안)** 로 부른다 — 모델이 고른 mode 와 무관.
  - 예산: 한 차례 `DIALOGUE_POLISH_ROUND_TURNS`(10) 모델 차례·`DIALOGUE_POLISH_ROUND_TOKENS`(입력+출력 60만) — 넘으면 「멈추고 보고」 를 한 번 알리고 윤문 도구가 거절한다(실행을 끊지 않는다). 두 번째 차례는 첫 차례보다 적중이 줄었을 때만.
  - 차례마다 실행기가 다시 린트한다(`dialogue_polish.relint`). 숫자는 모델 보고가 아니라 실행기가 센 값이다.
  - **로컬 CLI 엔진(Claude Code 등)은 차례마다 새 대화로 연다**(`dialogue_polish.context_reset`, 스킬 관문도 다시 건다). CLI 는 MCP `tools/list` 를 대화 시작 때 받아 두므로 도구 배열만 바꾸면 옛 목록을 본다 — 고치기 전 opus 실측: 「대사를 고칠 수단이 주어지지 않았다」, 적중 21 → 21·호출 0. 같이 `localCliLoop.prompt` 가 요청 전에 바뀐 도구 목록을 알린다(`announceToolChanges`).
- **뜻 보존 관문(2026-11-04)**: 윤문 차례의 `rewrite_dialogue` 는 실행기가 편집마다 `src/editor/dialogue/dialogueMeaningGuard.ts` 로 원문과 고친 글의 닻을 견준다(모델 없음, HAWW 의 «앵커가 바뀌면 거절» 방식만 따름 — HAWW 는 라이선스가 없어 코드·낱말 목록은 가져오지 않았다). 닻: `number`(숫자 다중집합, 고유어 수량 포함 — 「세 개」↔「셋」은 같은 수) · `quote`(「」『』"" 안 글) · `name`(프로젝트 DB 배우·아이템·장비·스킬·적·상태·맵 이름과 퀘스트 제목, 편집기 기본 DB 이름은 뺀다 — `dialogueGuardNames`) · `hedge`(아마·어쩌면·혹시·~지도·~것 같다 수가 줄면) · `polarity`(안·못·않·없·아니·말고·지 마 수가 바뀌면). 어미·어순·감탄사·말줄임 정리는 통과한다. 걸린 편집은 도구에 넘기지 않고(적용·제안 모두 안 함) 도구 결과에 줄마다 한 줄 이유를 붙여 같은 차례 예산 안에서 다시 고치게 한다. 모델이 보낸 `allowMeaningChange` 는 윤문 차례에서 버린다. 집계는 `execution_status dialogue_polish.meaning_guard`(통과·거절·닻별·예시 12개)와 `DialoguePolishReport.meaningGuard`, 마지막 보고 한 줄. 근거·재측정: http://mdc-server:18301/polish-guard.html
- **보고**: 실행 기록 `execution_status` `dialogue_polish.lint` · `.round` · `.relint` · `.meaning_guard` · `dialogue_polish`(data = `DialoguePolishReport`: 전/후 적중·계열별·차례·바로 고친 줄·제안 수·전/후 줄 쌍 80개·토큰), `done.dialoguePolish`. 편집기는 마지막 보고 하나만 말풍선으로 보이므로, 짓기 보고를 지우지 않고 **짓기 보고 + 윤문 차례의 조수 보고 + 실행기 숫자 한 줄**을 합친 최종 보고를 다시 낸다.
- **끄기**: AI 설정 「고급…」 → 「자주 바꾸는 것」 → 「완성 후 대사 다듬기」(켬/끔, `AiConfig.dialoguePolishAfterBuild:false` → 요청 `dialoguePolish:false`). 시험용 `OPRN_DIALOGUE_POLISH_HOOK=0`.
- **맵 소유권**: 같은 실행 안의 단계라 그 실행이 쥔 맵 예약을 그대로 쓴다(새 실행·새 예약 없음). 묶음 실행의 범위 검사(`piMapScopeGuard`)도 윤문 도구에 그대로 걸린다.
- **하네스**: `wholeGameSession.mjs` 차례 기록에 `dialoguePolish`(이름·요약·data) 칸, `editorDriver.mjs` 가 `dialogue_polish*` 의 data 를 담는다.
- **실모델 시험(2026-10-30, 실제 입력창 경로 `wholeGameSession --v2`, 「이세계 전생 개그 RPG 짧게 만들어 줘」 → 「끝까지 만들어 줘」)**: 증거 http://mdc-server:18301/polish-hook.html
  - Opus 5.5 medium(로컬 Claude Code, CLI 새 대화 수정 뒤): 고칠 적중 14 → 0(새 글 28줄, 12줄 반영) · 5 → 0(7줄, 3줄). GPT 6.1-terra: 3 → 0(20줄) · 4 → 0(15줄). 모두 1차례, 「대사」 탭 제안 0(새 프로젝트라 사람 줄 없음 — 제안 갈래는 실모델 미확인).
  - 수정 전 Opus: 21 → 21, 1 → 1(윤문 도구 호출 0 — 위 로컬 CLI 항목).
  - 라벨 처리 뒤(최종, Opus 5.5 medium): 「이름:」 라벨 15줄을 실행기가 이름표로 옮김, 고칠 적중 6 → 0 · 2 → 0, 3인칭 서술 0줄. 출하 플레이어에서 여신 대화창 이름표 「여신」·본문 대사만 확인(증거 페이지 4절 그림). 1판 규칙에서 「상자에 쪽지:」를 이름표로 올리고 「여신(방송):」을 놓친 것을 고쳤다(모르는 여러 낱말 라벨 제외·괄호 꾸밈 허용·내레이션 자리표시는 빈 화자로).
  - 하네스: 부하가 높으면 부팅 직후 로컬 CLI 연결 확인이 시간 초과로 캐시돼 입력칸이 잠긴다 — `editorDriver.mjs` 가 잠겨 있으면 90초 기다린 뒤 최대 2번 다시 읽는다(실측 1번 다시 읽어 풀림).

## 대사 관리·윤문 `list_dialogue` · `get_dialogue_context` · `rewrite_dialogue` · `set_speaker_voice` (2026-10-24)

파일 `src/editor/tools/dialogueTools.ts`(도메인 event), 별칭 「대사 관리·윤문」, 레시피 `dialogue-polish`, Pi 시스템 프롬프트 한 줄.
색인·검사는 자료집 「대사」 탭과 같은 `src/editor/dialogue/*` 를 쓴다([editor-database.md](editor-database.md) 같은 날 절).

- `list_dialogue` (read) — 거르개 query·speaker·mapId·scope(all/map/common/troop/database/quest/ending)·kind(all/line/choice/description/quest)·overflowOnly·minChars, offset/limit(≤200).
  (2026-10-27) 퀘스트 일지 제목·요약·단계 이름(`qs/…`)과 엔딩 제목·머리말·크레딧(`en/…`)·에필로그 say 비트(`ep/…`)도 줄로 나온다 — [editor-database.md](editor-database.md) 같은 날 절.
  (2026-10-27) 조수가 «지금 보는 맵» 만 뒤지고 「없다」고 끝내지 않게: mapId 로 좁혀 0줄이면 같은 거르개로 다른 곳을 세어 `elsewhere`(맵 이름·id·줄 수, 많은 순 6곳)와 요약 한 줄로 알려 준다.
  query 가 게임 글 어디에도 그대로 없으면 같은 물건을 부르는 말 묶음(`QUERY_SYNONYMS`: 터미널→단말·패널·콘솔…, 표지판→팻말…, 편지→서신…, 일기→일지·기록…)으로 넓히고 `widenedQuery` 로 밝힌다.
  실측(폴른 스타, 조수 대용 claude CLI sonnet): 고치기 전 「터미널 대사 너무 길어, 절반으로 줄여」 3번 모두 왕도 맵에서 「터미널」·「단말」을 찾고 「없다」로 끝남 → 고친 뒤 같은 문장으로 천문대 지하 단말 글 26줄 제안(거절 0).
  줄마다 `{id, hash, speaker, text, where, lines "쓴줄/한장", overflow, locked, pendingProposal}`. 첫 쪽에는 화자 목록(수·말투 메모)·`styleRules`·걸린 제안 수.
  화자는 자유 문자열이라 정확히 같은 이름이 없으면 낱말 포함으로 넓히고 요약에 그 사실을 적는다(「발렌」→「심문관 발렌」).
- `get_dialogue_context` (read) — 같은 이벤트 쪽 안의 앞뒤 줄, 화자 말투 메모, 창 맞춤 추정, 걸린 제안.
- `rewrite_dialogue` (write) — `edits:[{id,hash,text,reason}]`(≤80), `mode: propose(기본)|apply`, `instruction`, `allowOverflow`, `allowMeaningChange`.
  propose 는 게임 대사를 바꾸지 않고 `project.dialogueDesk.proposals` 에 남긴다(같은 줄의 옛 제안은 대체) — 사람이 「대사」 탭에서 받는다.
  거절 사유: unknown-line · stale-hash · drafted · control-codes · meaning(뜻 닻, 위 「뜻 보존 관문」 — 사람이 뜻을 바꾸라고 했을 때만 `allowMeaningChange:true`) · too-long · overflow · empty · unchanged. 결과 `data.meaningGuard` = {on, accepted, rejected, byKind}. 사람 편집(「대사」 탭)은 뜻 관문을 쓰지 않는다. 한 줄도 못 받으면 `ToolError dialogue-rewrite-rejected`.
- `set_speaker_voice` (write) — `{speaker, note}`(빈 note 는 지움, 800자).
- 스키마: 자유 키 객체·빈 enum 없음, 배열은 `items` 를 단다(Gemini 400 규칙).
- 도구 창 넘침: 도구는 Pi 워커(bun, DOM 없음)에서 돈다. 그래서 편집기가 런타임 CSS 로 잰 대화창 기준(글 폭·글꼴 크기·한 장 줄 수, 얼굴×이름표 4가지)을
  `project.dialogueDesk.window` 에 남기고(`persistWindowMetrics`, 라벨 「대화창 실측 기록」, 되돌리기 없음), `estimateLineFit`·`checkDialogueEdit`·`read_story_script` 의 «창 넘침 3/2줄» 이
  키(해상도·글꼴·대화창 모양)가 맞을 때 그 기준으로 잰다(글자 폭은 가중 추정). 재는 때: 조수 입력창에 처음 들어갈 때, 「대사」 탭을 열 때. 편집기 안 화면은 캔버스 실측(`registerMeasuredDialogueFit`).
  기준이 없거나 키가 다르면 **추정**(9px·한 장 3줄). 도구 결과의 `windowNote`/`windowCheck` 가 어느 쪽인지 밝힌다.
  실측(2026-10-25 폴른 스타): 추정은 한 장 3줄, 실측은 2줄(Galmuri11 12px) — 조수가 추정만 보고 3줄로 줄인 기록 패널 26줄이 실제로는 넘쳤다. 그래서 실측을 워커까지 넘긴다.
  워커는 편집기 패널 모듈을 import 하지 못한다(동적 import 도 bun 컴파일이 런타임 CSS 를 끌어와 실패한다).

## 계단 입구 계약 — 조립기·stamp_object·create_transfer_pair (2026-10-22)

계단 키트는 앞 칸(approach)이 빈 바닥이어야 찍히고, 층 이동은 이동 칸(trigger)에, 도착은 앞 칸에 계단을 등지고 둔다. `list_hand_interior_parts`·`list_spatial_designs` 행의 `entrance`, 칩셋 참고문서 「계단 입구」. 상세 `openwiki/stair-entrance-contract.md`.

## 오브젝트 그림 보기 `show_spatial_design` (2026-11-24, qa1124-space PR9)

조수가 오브젝트를 이름·태그만으로 고르지 않고 **그림을 보고** 고르게 하는 읽기 도구(`src/editor/tools/spatialDesignViewTools.ts`).

- 인자: `id`(list_spatial_designs 의 내 오브젝트 id 또는 `shared-object:<id>`) 또는 `tilesetId`+`kitId`(타일셋 킷·내장 실내 오브젝트).
- 결과: 크기와 칸 배열(`kind:"cells"`) 또는 공용 카탈로그 미리보기 경로(`kind:"preview"`). 편집기 렌더러(`toolImageRenderer` `renderSpatialDesignImage`)가 PNG 한 장으로 그려 도구 응답에 붙인다(`VISION_TOOLS`, Pi 런타임 이미지 분기, 512px 상한).
- 그림은 공간 탭 오브젝트 카드와 같은 재료(`objectGraphicRecipe`)·같은 thumbCache 키(`objectRecipeCacheKey`, `src/editor/thumbCache`)로 굽는다 — 카드가 이미 구운 그림이면 다시 그리지 않는다. 새 그림을 만들지 않는다.

## 없는 기물 그리기 `generate_missing_object` (2026-10-21)

조수가 기물 하나를 놓아 달라는 요청을 받았는데 칩셋에 그 물건이 없을 때, 공방 object-gen 실행기를 사용자 자기 AI 계정으로 돌려 후보를 그리고 고른 것을 **그 맵 칩셋의 공방 칸**으로 구워 놓는다. 스킬 `assistant-skills/missing-object-generation/SKILL.md`, 정책 한 줄 `OBJECT_GEN_POLICY_LINE`(`src/ai/promptPolicies.ts`, Pi 시스템 프롬프트 공간 작업에 실린다).

- **순서(조수)**: 찾기 → 있으면 `stamp_object`/`build_hand_interior_room` → 사용자가 콕 집은 물건이 정말 없을 때만 `generate_missing_object` → 턴 끝 → 카드가 그림 → 후속 요청 `[공방에서 그려 넣음] … 물체 id workshop:…` → `stamp_tileset_object({mapId, objectId, base})`.
  `list_tileset_objects` 는 팩·공방·mc 킷만 본다 — 결과가 비면 요약이 `list_spatial_designs({kind:"object", query})`(칩셋 소품 킷 `kit:…`·공용 `obj:…`)를 가리킨다.
- **도구**(`src/editor/tools/objectGenTool.ts`, read 도구·`fillsCurrentMapId`): 인자 title·description·objectKind(`floor|wall|hang|flat`)·tilesW(1~6)·cellsTall(1~6, 그림 전체 키 = 발밑+위)·tilesH(선택, 발밑 줄)·rise(옛 방식, 선택)·gateKind(3/4 관문 종류 enum, 선택)·base `{x,y}`·need·notThese(string[]). 정의에 칩셋별 배경 `setting`(`objectSetting`)을 싣는다. 자유 키 객체·빈 enum 없음(CCA 400 함정).
  거절: 16px 아닌 칩셋 `unsupported-tileset` · 머리 낱말이 사람·동물 `people-not-generated`(→ `place_npc`) · 바닥·벽·물·길 `terrain-not-object`(→ `ask_missing_tiles`) · 건물(집·가게·탑…) `building-not-object`(손 도트 건물 킷 영역) · 이름이 맞는 킷/손 도트 부품이 이미 있음 `object-exists`(그 id 를 돌려준다. 실제로 다른 물건이면 `notThese` 로 다시) · 크기 한도(실내 4×발밑 3·위 32px·전체 5칸, 맵 6×발밑 4·위 64px·전체 6칸).
- **이미 있는 기물 검사(`existingMatches`, 2026-11-12 고침)** — 칩셋 킷(8×8 이하)과 손 도트 부품을 이름으로 찾아 `object-exists` 로 그 id 를 돌려준다. 맞는 정도 순으로 여덟 개까지:
  ① 킷 이름이 그 이름과 같거나 킷 **태그(`ai.tags`)가 그 이름과 같다** — 칩셋 데이터의 선언이다. 한 글자 이름(«샘»)도 여기서는 맞는다. ② 이름 전체(2글자 이상)가 킷 이름·id 에 들어 있다. ③ 끝 낱말(2글자 이상)만 들어 있다.
  전에는 킷 순서 그대로 여덟 개에서 잘라, 끝 낱말만 맞는 다른 킷이 앞을 채우면 이름이 꼭 맞는 킷이 잘려 나갔다(«무너진 기둥» → 정원 문).
  ①의 선언이 있으면 끝 낱말이 지형(길·바닥…)이어도 `terrain-not-object` 대신 그 킷을 이른다(«판자 길» → 널빤지 길 조각). 낱말 목록을 코드에 두지 않는다 — 킷에 이름·태그를 단다(선례 `bd-obj-*`, `openwiki/beodeul-city.md` 「이야기 기물 꼬리」).
- **크기 결정(footprint, 2026-10-22)** — 칸 수는 도구가 정한다(`src/harnesses/_core/workshop/footprint.ts` `decideFootprint`, 정본 object-gen `objectgen/footprint.py` 의 `decide()` 를 gen-kits 상수로 그대로 옮김). 크기 사전 = 종류 26개(분수·우물·노점·천막·짐마차·수레·배·나무·석상·가로등·깃발·이정표·침대·옷장·카운터·화덕·벤치·탁자·의자·구유·상자·통·항아리·화분·더미·걸대)마다 흔한 크기(폭×발밑+위)·폭/키 범위·자라는 쪽(foot|over)·윗면 낱말. 숫자 출처는 `scripts/content/measure-object-footprints.py`(손 도트 실내 v5 + 버들항 소품 킷 칸 통행 실측). 사람 1칸 폭·2칸 키가 기준.
  - 종류는 **머리 낱말(이름 끝 낱말) 먼저**, 그다음 이름 전체·설명(「나무 벌통」은 나무가 아니다). 범위를 벗어나면 고치고 `adjusted` 에 적는다. 깊은 물건(짐마차·노점·분수)은 발밑 줄을, 키 큰 물건(나무·가로등)은 위 줄을 늘린다.
  - 결과 `request.footprint`(cls·passage(위→아래, X 막힘 · * 캐릭터 위에 그려짐)·top·reason·adjusted) → 정의 `passage`·`refTop`·`footprintNote` → 참고 그림 지시문(윗면 낱말·칸 크기 문장)·그리기 지시문 Footprint 줄·카드 「칸 정하기」 줄. 굽기(`bakeWorkshopObject`)는 발밑 줄 막힘·위 줄 지나감·upper 우선이라 passage 와 같은 칸 통행이 된다. `base` 검사는 위 줄까지 맵 안인지 본다.
  - 요청한 발밑/위 나눔은 그 종류가 자라는 쪽을 지킬 때만 따른다(object-gen 7ec0660 — 3×3 건초 짐마차를 1+2 로 받으면 2+1 로 고친다). 가는 기둥(가로등·깃대·팻말)은 `reference:false` — 참고 그림을 건너뛴다(object-gen bcab2ed; 2026-10-22 실측 가로등 참고 그림 8장이 모두 시점 검사에서 front·윗면 2~8% 로 떨어졌고, 후보 둘은 참고 없이도 통과했다).
  - 사전 px(`rise_px`, object-gen 8979bbc): 위 줄이 1줄 이하인 종류는 사전값만큼만 솟는다(침대 6 · 카운터·벤치 등받이 8 · 옷장 16px). 위 줄 0 인데 px 가 있으면(벤치) 그 줄을 `*` 한 줄로 굽는다 — 2×1 등받이 벤치를 16px 한 줄에 넣었더니 후보 4개가 모두 판자 더미로 읽혀 시점 검사에서 떨어졌다(2026-10-22). 예전엔 실내에만 적용했다.
  성공하면 data = `ObjectGenRequest`(`src/editor/workshop/objectRequest.ts`) 이고 요약이 턴을 끝내라고 한다.
- **여러 개는 한 턴에 함께(2026-10-21 작업 줄)**: 없는 물건이 여럿이면 조수가 같은 턴에 물건마다 한 번씩 부른다(도구 설명·`promptPolicies.ts`). 채팅 패널(`aiChatPanel.ts` `showStoreCards`)이 그 턴의 요청을 **묶음 카드 하나**(`createObjectGenBatch`)로 받아 모두 공방 작업 줄(`openwiki/editor-workshop.md` 「작업 줄」)에 동시에 세운다. 묶음이 다 끝나면(넣음·그만둠) 후속 요청 **하나**로 물체 id·자리를 한꺼번에 보낸다(「넣은 것부터 놓게 하기」로 먼저 보낼 수 있다). 카드는 작업 줄의 작업을 비추기만 하고, 굽기·알아서 고르기는 작업 줄이 한다(카드가 닫혀도 계속). 아래 「카드」 줄의 `startObjectGenRound` 직접 시작은 이 길로 바뀌었다(`assistantObjectGen.ts` 는 고르기 규칙만 남음).
- **카드**(`src/editor/panels/aiObjectGenCard.ts`, 스토어 카드와 같은 길 — `STORE_CARD_TOOLS`·`createStoreCard`): 붙자마자 공방 작업 줄에 선다(`workshopQueue().enqueueAssistantRequest` — 공방 세션에 새 기물 정의를 넣고 차례가 오면 `engine.startRound`, 실내는 `interior-props`, 그 밖 16px 은 `map-objects` + `mapObjectPalette`. `assistantObjectGen.startObjectGenRound` 는 더 쓰지 않는다). 후보 그림·검수 결과·「이걸로 넣기」, 「알아서 고르기」(기본 꺼짐, `oprn:assistant-objectgen-autopick`, 검수 PASS 후보만 — 하나면 그것, 둘 이상이면 object-gen picker 를 옮긴 고르기 `src/harnesses/_core/workshop/picker.ts`(원본 PROMPT + 견본 그림, 숫자 꼬리표를 섞어 3번 묻고 다수결, 이유 한 문장 → 카드 상태·피드백 메모). 고르기 답을 못 받으면 통과 첫 장). 그리기·검수 자체도 object-gen 흐름 그대로다 — `openwiki/editor-workshop.md` 「새 기물은 object-gen 흐름 그대로 그린다」, 「다시 그리기」(실패·불통과만), 「공방에서 보기」, 「있는 것으로 해 줘」(판 취소 + 대안 후속 요청). AI 미연결이면 「AI 연결하기」.
  판은 공방 「물건·가구」 화면에도 그대로 보인다(같은 IndexedDB 세션).
- **놓기 검사**(2026-10-21, `src/project/objectFootprint.ts`): `stamp_tileset_object`(prop·tall·decal, overwrite 아님)와 `stamp_object`(서는 소품 킷 `isStandingPropKit` — 8×8 이하·입구 없음·아래층 그림 없음, 다리·벽 걸이·배·노면 표시는 뺀다)가 찍기 전에 발자국을 본다.
  발 칸(그림이 막는 칸, 없으면 맨 아래 줄)이 허공·벽·천장/지붕·막힌 칸 위거나, 그림 칸이 다른 물체(위층 그림)와 겹치면 거부하고 둘레 10칸 안 가장 가까운 놓을 자리(왼쪽 위·base)를 글과 오류 데이터로 돌려준다 — 조수는 그 자리로 다시 부른다.
  접지 그림자·노면 표시처럼 지나가는 바닥 덧그림(passage passable + 이름/태그 그림자·노면·횡단보도·중앙선)은 물체로 치지 않는다(시험 2 실측: jp_city 보도의 건물 밑 그림자 때문에 자판기 자리가 하나도 없다고 거부했고, 조수가 그림자를 지웠다). 위로 솟은 칸은 벽 앞면에 걸쳐도 된다.
- **굽기**: `bakeWorkshopPick(item, grid, palette, env, { autoPicked })` — 알아서 고른 것은 설명서 `review.pick`(사람 선택) 을 비우고 출처 도구 문자열 끝에 `/auto-pick` 을 붙인다. 시트 자르기는 순수 모듈 `src/harnesses/_core/workshop/bakeSheet.ts`(`workshopBakeSheet`·`workshopGridHash`).
- **관문**: 공방 칸은 이 게임에만 들어간다. 스토어 올리기·공용 DB 는 막힌다(`storePublishBlockReason`). object-gate 영수증은 공방 굽기에 아직 배선되지 않았다 — 「3/4 관문 미통과」 상태의 로컬 그림이다. 후보 카드의 「3/4 통과·애매·미달」 배지는 같은 지시문으로 판정자 1번을 부른 **조언**이고 넣기를 막지 않는다(`openwiki/editor-workshop.md` 「새 기물 그리기 품질」). 카드에 참고 그림 줄(「참고용, 설치 안 됨」 또는 「참고 그림 없이 그림」)도 보인다.
- **그리지 않는 것**: 「분위기 있는 거 하나」처럼 무엇인지 안 정한 요청(있는 것에서 고른다), 사람·동물(캐릭터 칩), 칸 타일(나중 tile-gen · 지금은 `ask_missing_tiles`), 16px 아닌 칩셋.
- **QA**: `scripts/qa/objectgen-assistant/` — `dump-system-prompt.mjs`(실제 Pi 시스템 프롬프트), `assistant-tool.sh`(헤드리스 `oprn-tools --assistant` 로 조수 도구 호출 기록), `driver.mjs`(dev 빌드 한 장에 실제 카드를 붙이고 공방 채팅을 `claude -p` 로 잇는다). 결과는 아래.
- **시험 결과(2026-10-21, 조수 대용: Sonnet 5.5 역할극 — Argon 쿼터 소진 · 공방 그리기·검수도 Sonnet 5.5 `claude -p` 중계)**: 8건 판단 8/8 맞음 — 없는 것 3건(버들항 벌통 · jp_city 빨간 공중전화 부스 · 손 도트 실내 금붕어 어항)만 그렸고, 있는 것 2건(벤치·자판기)·모호 1건(「분위기 있는 거」→ 있는 우물)·이름은 다르지만 있는 것 1건(혼천의)·사람 1건(→ 있는 NPC)은 그리지 않았다. 그린 판은 한 판 104~158초, 알아서 고르기 2건·사람 고르기 1건, 세 건 모두 SQLite 저장 → 다른 프로세스 재로드 뒤 킷·이식·자산·맵 칸이 남고 렌더가 화소까지 같다.
  독립 Opus 적대 VQA: 통과 2(벤치·자판기) · 약함 5 · 실패 1(혼천의 2×4 킷을 방 사이 벽 위에 찍음 — 여러 칸 킷의 바닥·벽 확인이 없다). 그린 기물은 앞면 위주라 윗면이 얇고(3/4 약함), 벌통은 「1×1」이라 해 놓고 두 칸 높이(rise 기본 16)로 그려져 읽히지 않았다 → 카드에 그림 높이를 함께 적고 스킬에 `rise: 0` 안내를 넣었다. 증거·그림: `~/claude-viz/objectgen-assistant-1.html`.

## 조수 스킬 읽기 `read_assistant_skill` · 장면 다듬기 `game-scene-polish` (2026-10-21)

데모 세 편(「첫사랑」·Fallen Star·Astra Horizon)을 사람이 손으로 고친 결함을 조수가 같은 실수로 되풀이했다(사용자: 「생각보다 멍청하다」). 교훈을 조수가 실제로 읽는 스킬과 자동 경고 둘로 만들었다.

- **원본은 하나**: `assistant-skills/<id>/SKILL.md`(Claude 스킬과 같은 글). `npm run assistant-skills:bundle` 이 `src/assets/assistantSkills.json` 으로 굽고,
  `src/editor/tools/assistantSkillTools.ts` 의 `list_assistant_skills`·`read_assistant_skill`(6000자 쪽 읽기, domain event)이 그 번들을 돌려준다. `test/assistantSkillTools.test.ts` 가 번들 어긋남을 막는다.
  (옛 위키의 「스킬 기능 제거(2026-08-27)」는 입력창 `/` 스킬 서랍 얘기다 — 이 도구는 읽기 전용 지침이다.)
- **읽게 하는 길**: Pi 시스템 프롬프트(`src/ai/piAgent/systemPrompt.ts`)의 「장면 다듬기」 한 줄, 작업 레시피 `scene-polish`(`toolCapabilityIndex.ts`), find_tools 별칭(「장면 다듬기」「조수 스킬」「교훈」).
- **경고**: 쓰기 도구 결과 issues 에 `scene-*` 가 이번 변경이 새로 만든 것만 앞쪽에 실린다(모델에는 issues 앞 8건만 간다). `run_lint` 는 전체 목록. 규칙은 `openwiki/editor-validation.md` 「장면 다듬기 경고」.
- **새 교훈**: SKILL.md 에 «실수 → 규칙 → 확인» 한 줄 → 기계로 잡히면 `src/project/lint/scenePolishLint.ts` 에 경고 → `npx tsx scripts/qa/scene-polish-lint.mts <project.json>` 로 데모에 돌려 거짓 경고를 본다 → 번들 다시 굽기.
- `build_hand_interior_room`: 맵 이름(승강장·백화점·병원…)이 준 `plan`·`layout.program` 을 더 이상 무작위 씨앗 청사진으로 갈아끼우지 않는다. 이름이 표준 구성과 맞으면 warnings 에 «표준 구성과 맞는다 — 원하면 layout:{program}» 만 남긴다.

## 장르 칩셋 잠금 `system.genreLock` — 조수·도구 경로 강제 (2026-10-15)

권고(`monsterGameRequest` 지시문 · `openBlankStartOnMonsterKit` · 「칩셋 계열 지키기」)만으로는 조수가 버들항·사막·jp_city 등 다른 계열이나 비몬스터 파이프라인으로
맵을 만드는 것을 못 막았다. 프로젝트 단위 잠금이 그 구멍을 막는다. 옵트인이며 `system.genreLock` 이 없으면 동작·저장 바이트가 그대로다.

- **데이터**: `Project.system.genreLock?: { preset: "monster-collect"; mode: "enforce" | "warn"; allowedFamilies: string[]; grandfatheredMapIds?: string[] }`.
  `allowedFamilies` 는 켤 때 `GENRE_LOCK_PRESETS`(표, `src/project/genreLock.ts`)에서 복사한다 — 정본은 프로젝트 쪽 목록이다. 표에는 `monster-collect` 만 있다(다른 장르는 별도 결정).
  shape 검증 `io/shapeDatabaseFields.ts` · normalize `databaseRecordModel.ts`(모르는 preset·깨진 값은 잠금 없음으로 본다).
- **판정 함수는 한 곳**: `genreLock.ts` 의 `assertGenreLock(before, draft, {toolName, approved})`(맵 위반) · `genreLockMapViolation` · `genreLockDefaultTileset` · `genreLockHidesTool` · `genreLockReport`.
  세계 지도 전용 칩셋(`worldmap_<mapId>`)과 `atlas_cartography` 는 장르와 무관해 통과한다.
- **강제 지점은 `toolRunner.runToolDefinition` 한 곳**(`ctx.assistantRun` 일 때만 — 편집기 직접 편집·예제·콘텐츠 스크립트는 안 막는다):
  1. 새 맵·`tilesetId` 가 바뀐 맵이 허용 계열 밖이면 오류 `genre-lock`(`ToolError`)으로 거부. 메시지에 허용 칩셋 id 목록·가장 가까운 대안(던전→monster_dungeon, 실내→monster_rooms, 항구→monster_coast, 기후→monster_climate, 체육관→monster_gyms, 기본→monster_overworld)·`ask_tileset_change` 경로를 싣는다. **무음 대체 없음**. `create_map`·`themeScene`·`import_region_reference`·`allowsTilesetChange` 도구(`build_concept_example` 등) 모두 이 한 곳을 지난다. 빠지는 도구는 `reset_project`·`revert_last_edit`(`GENRE_LOCK_EXEMPT_TOOLS`)뿐이다.
  2. `tilesetId` 를 생략한 `create_map` 의 기본 칩셋이 허용 밖이면 허용 칩셋(대안 표)으로 바꾸고 도구 결과 경고에 그 사실을 적는다(`genreLockedDefaultTileset`). 모델이 `tilesetId` 를 직접 적은 경우는 바꾸지 않고 1번으로 거부한다.
  3. 승인 카드로 사용자가 허용한 계열(`ctx.approvedTilesetFamilies`)은 그 계열 한정으로 통과한다 — 잠금 해제가 아니다(`ask_tileset_change` 결과에 그 문장이 붙는다). 계열 검사(`tileset-family-change`)는 잠금 중 허용 칩셋으로 가는 변경을 막지 않는다.
  4. `mode:"warn"` 은 거부 대신 경고만 낸다.
- **조수에게 보이는 것을 좁힌다**: `find_tools` 결과·Pi 도구 목록(`toolAdapter.createPiToolset`)에서 비허용 계열 전용 시공 도구(`hiddenToolPatterns` — `author_beodeul_*`·`compose_*_map`·`link_*_interior`·`build_jp_city_*` 등)를 뺀다. 이름으로 직접 부르면 실행기가 `genre-lock` 으로 거부한다.
  `list_tileset_references`(tilesetId 생략)는 허용 계열 칩셋만 나열한다(직접 묻는 비허용 칩셋은 읽기 가능 + 경고). 시스템 프롬프트(`buildSystemPrompt`·`buildPiAgentSystemPrompt`)에 「장르 잠금」 한 덩어리가 붙는다 — 잠금이 없으면 줄이 없다.
- **켜는 곳**: `applyGenrePreset("monster-collect")`(빈 시작 맵을 몬스터 키트로 옮긴 뒤) · `configure_monster_system(enabled:true)` · `build_monster_game/tournament/expedition` · 자료집 시스템 탭 「장르 칩셋 잠금」 체크박스(상태 배지: 잠금 이후 위반 맵 수·잠금 이전부터 있던 맵 수). 프로젝트에 허용 계열 칩셋이 하나도 없으면 켜지 않는다. **몬스터 수집 기본값(2026-10-16)**: 몬스터 수집으로 시작된 새 프로젝트는 위 경로 어디로 들어와도 잠금이 켜진 채 시작한다 — 시작 장르(`createNewProjectSeed`→`applyGenrePreset`), 채팅 한 줄·헤드리스 첫 요청의 몬스터 수집 의도(`classifyPlainPiTurn` 의 `monsterKit` — 전체 제작 경로 `build_monster_*` 분류도 모델이 도구를 부르기 전에 같은 신호를 낸다 → `aiChatPanel`·`scripts/qa-game/gen.mts` 가 `applyMonsterIntentStart`). `applyMonsterIntentStart`(`project/genrePresets.ts`)는 **손대지 않은 빈 시작 맵 하나뿐인 프로젝트**만 몬스터 키트로 열고 잠근다(키트로 옮긴 뒤에 잠그므로 그 맵이 「이전부터 있던 맵」으로 안 잡힌다). 이미 게임이 있는 프로젝트(맵 여럿·이벤트·다른 계열 맵)·다른 장르를 고른 프로젝트·사용자가 푼 프로젝트는 건드리지 않는다 — 소급 잠금 없음. 몬스터 시작 예제는 버들항 마을 위에 서므로 `grandfatherGenreLockViolations` 로 그 맵을 「이전부터 있던 맵」에 적는다. 해제 경로는 그대로(`configure_monster_system(enabled:false)`·자료집 체크박스).
- **잠금 중 허용 도구**: 숨기는 것은 버들항·캠퍼스·jp_city 등 비허용 계열 전용 파이프라인뿐이다. `build_monster_*`·`configure_monster_*`·`define_monster_*`·`place_trainer`·`place_field_obstacle`·`set_type_chart`·`set_encounter_table`·`set_shop_stock`·`upsert_skill/state/item`·`author_dungeon`·`create_map`(monster_* 7종) 등 포켓몬 라이크 제작 도구는 어느 것도 숨겨지거나 거부되지 않는다(`test/monsterLockDefault.test.ts`). 시스템 프롬프트의 잠금 덩어리 끝(`GENRE_LOCK_PRESETS['monster-collect'].promptExtra`)에 새 전투 기능(능력 단계 `statStageEffects` · 상태이상 `gen1MajorStatus` · 날씨 `weather` · 특성 `species.ability` · 지닌 물건 `heldEffect` · 조건부 포획볼 `captureProfile.condition`)과 HM 필드 기술(`place_field_obstacle`)이 설정되는 곳, 인자 모양을 읽는 레시피 이름이 한 줄로 실린다.
  켤 때 이미 허용 밖 칩셋이던 맵은 `grandfatheredMapIds` 에 기록해 막지 않고 따로 보고한다.
- **끄는 곳**: `configure_monster_system(enabled:false)` 는 잠금도 풀며 결과 경고 「장르 잠금 해제됨: …」(채팅에 보임)와 편집 감사 로그 필드 `system.genreLock before:"enforce" after:"released"`(`applyChangesetToStore.applyAnnotation`)를 남긴다. 체크박스는 라벨 「장르 잠금 끄기」로 기록된다.
- **검사**: `check_genre_lock`(읽기 도구, `genreLockTools.ts`) — 허용 칩셋·잠금 이후 위반 맵·**잠금 이전부터 있던 허용 밖 맵**을 나눠 보고한다. `projectLint` `opt-in:genre-lock-violation`(잠금 이후 위반만) · `qa:game` monster 검사의 `genre-lock-violation`(warning)/`genre-lock-preexisting`(info).
- **헤드리스 시험**: `node scripts/oprn-tools.mjs --assistant [--current-map <id>] [--approve-family <family>] --project p.json --write <tool> '<args>'` 가 `assistantRun` 문맥으로 실행기를 부른다(조수 대용 역할극용). SQLite 저장→재로드 증거는 `node scripts/qa/genre-lock-persist.mjs [--from project.json] [projectDir]`.

### 캐릭터 칩(걷기 그림)도 같은 잠금 + 장르 표지 `system.genre` (2026-10-16)

「한 번 포켓몬 라이크로 시작한 프로젝트는 플레이어·NPC 도 기본 Actor1/People1 이 아니라 그 장르 칩이어야 한다」는 요구로, 맵 칩셋 잠금과 **같은 구조**를 캐릭터 칩에 붙였다.

- **계열 분류** `src/project/charsetFamily.ts` — 리소스 id·텍스처 키의 모양만 보고(charsetCatalog 를 불러오지 않는다) `rtp-people`·`scarloxy-people`·`oprn-creature`·`rtp-creature`·`object`·`wizarding`·`shared-actor`·`uploaded`·`other` 로 가른다. 새 번들 시트가 생기면 이 표에 한 줄을 더한다(모르는 번들은 `other`).
- **표는 프리셋마다**: `GENRE_LOCK_PRESETS[...].charsets?`(`GenreLockCharsetDef`: 허용 `families`·`kitNoun`·`playerDefault`·`promptLine`·`enforceLine`). `monster-collect` 만 채워져 있다(Scarloxy 트레이너·OPRN/RTP 몬스터·기물·업로드·기타). **romance 는 `charsets` 가 없으므로 동작·저장 바이트가 그대로다.** 켤 때 허용 목록을 `system.genreLock.allowedCharsetFamilies` 로 복사한다(정본은 프로젝트). 이 필드가 없는 옛 잠금은 표를 따르고, 같은 잠금을 다시 켜면 필드가 채워진다.
- **켤 때 기본값**: `enableGenreLock` 이 **손대지 않은 기본 주인공(`actor_hero`=Actor1 #0)만** 프리셋 `playerDefault`(Scarloxy People1 #0)로 바꾼다. 저작자가 이미 바꾼 주인공·기존 NPC 는 그대로(기존 프로젝트 불변).
- **조수 경로 강제** `genreLockCharsets.ts`: 도구가 만든 draft 에서 **새로 생기거나 바뀐** 이벤트 페이지 `graphic.sprite`·배우 `characterResourceId`·공용 이벤트의 걷기 그림만 본다(이미 있던 그림은 위반이 아니다). 허용 밖이면 `genre-lock` 이슈로 거부하고 가장 가까운 허용 칩(`graphic:{textureKey,characterIndex}`)과 푸는 법을 메시지에 싣는다 — 무음 대체 없음. 캠페인 생성·`import_region_reference` 같은 통째 도구(`lenient`)는 막지 않고 경고만. 사용자 손 편집(`assistantRun` 아님)은 막지 않는다. 해제 경로는 맵 잠금과 같다(`configure_monster_system(enabled:false)`·자료집 체크박스).
- **기본·일반 질의는 허용 칩만**: 도구 실행 동안 `withNpcGraphicCatalogFilter`(`assets/charsetQuery.ts`)가 카탈로그를 허용 칩으로 좁힌다 → 그림을 생략한 `place_npc`·`place_trainer`·`graphic:{query:"villager"}` 와 `list_npc_graphics` 가 허용 칩만 본다. 허용 칩에 없는 구체 검색(「할머니」)은 다른 그림으로 대체하지 않고 잠금 힌트와 함께 거부한다(`eventCompile.ts`).
- **프롬프트**: 잠금 덩어리에 「캐릭터 그림(플레이어·NPC·트레이너 걷기 그림)도 이 장르 칩만 쓴다」 줄(+허용 계열·가까운 대안 안내)이 붙는다. 공간 시공 프롬프트는 전체 덩어리(`genreLockPromptNote`), 비공간 턴은 짧은 줄(`genreLockShortNote`)이라 **매 턴** 실린다.
- **장르 표지(얇은 표지) `system.genre="monster-collect"`**: 이미 맵이 있는 프로젝트를 소급 잠금하는 안과 표지+프롬프트 주입 안을 비교해 **후자를 골랐다** — `system.genre` 는 던전 「pokemon」 경로 기본값·공방 하네스 선택을 정하므로, 암묵적 도구 호출만으로 프로젝트를 잠그면 저작자 기존 맵·칩을 놀라게 한다(소급 잠금 금지). 몬스터 전용 도구(`MONSTER_MARKER_TOOLS` + `configure_monster_system(enabled!==false)`)가 성공하면 `genre` 가 비어 있을 때만 표지를 적고(다른 장르는 덮어쓰지 않는다), 잠금이 없는 표지 프로젝트의 조수 프롬프트에는 `genreMarkerNote` 안내가 **막지 않고 알리기만** 한다. 의도 시작(`applyMonsterIntentStart`)·프리셋은 잠금과 함께 표지를 남긴다. 부작용: `system.genre` 가 생기면 lint `opt-in:genre-monster-collect-no-collection` 후보와 던전 기본 경로가 바뀔 수 있다.
- **캠페인 생성본** `remapCharsetsToPreset`(`build_monster_expedition`·`tournament` 예제가 직렬화 전에 부른다): 방금 생성한 프로젝트의 허용 밖 사람 칩을 가장 비슷한 허용 칩으로 옮긴다(같은 원래 칩은 같은 새 칩, 관장·보스는 `보스` 태그 우선). 주인공은 Actor1 로 되돌리지 않고 Scarloxy 로 남긴다. 저작자가 그린 기존 프로젝트에는 쓰지 않는다.
- **스키마 영향**: 엄격 검증(`shapeDatabaseFields`)에 `allowedCharsetFamilies` 를 등록했다 — **이 필드를 저장한 프로젝트는 이전 빌드에서 열리지 않는다.**
- **알려진 빈틈**: 번들에 포켓몬/GBA풍 **사람 트레이너 걷기 칩이 없다**(Scarloxy 사람 칩 10개뿐이라 캠페인 NPC 는 돌려 쓴다). 닌텐도 원작 파생 후보(`pokemon-character-casting`)는 공개 저장소에 커밋할 수 없다. `emeraldMonsterCast.THEME_CASTS` 는 비어 있다.
- 테스트(미실행): `test/genreLockCharsets.test.ts`. 헤드리스 증거(SQLite 저장·재로드 포함 26항목): `bun scripts/qa/monster-lock-charset-evidence.mts <out.json>`.

### 얼굴·전투 그림(faceset·battler·트레이너·배경)도 같은 잠금 (2026-10-16)

「몬스터 칩은 charset·faceset·battle 전부 락」 결정의 나머지 둘. 맵 칩셋(#2675)·걷기 칩(#2683)과 **같은 구조**(표 → 켤 때 프로젝트로 복사 → 조수 경로 diff 판정 → 가장 가까운 허용 대안)다.

- **계열 분류** `src/project/visualFamily.ts` — 리소스 id 모양만 본다(무거운 번들 표를 끌어오지 않는다). 얼굴 `fantasy-people-face`·`fantasy-creature-face`·`scarloxy-face`·`oprn-creature-face`, 몬스터 전투 그림 `scarloxy-monster`·`harness-monster`·`generic-enemy`, 트레이너 `oprn-trainer`(`public/assets/battle-trainers/index.json` 14역할), 배경 `scarloxy-backdrop`·`emerald-terrain`·`oprn-scenery`·`pokemon-backdrop`·`rtp-backdrop`·`retired-backdrop`, 업로드·생성은 `uploaded`, 그 외 `other`. 전투 UI 스킨은 `skin:<id>`.
- **표** `GENRE_LOCK_PRESETS[...].visuals?`(`GenreLockVisualDef`) — `monster-collect` 만 채움. 허용: 얼굴(scarloxy·oprn-creature·fantasy-creature·uploaded·other), 전투 그림(scarloxy-monster·harness-monster·uploaded·other), 트레이너(oprn-trainer·uploaded), 배경(scarloxy·emerald·oprn-scenery·pokemon·uploaded·other), 스킨(pokemon·retro2003). RTP 몬스터·동물 얼굴은 허용 RTP 생물 칩의 **짝 얼굴**이라 허용. **romance 는 `visuals` 가 없어 동작·저장 바이트가 그대로다.**
- **저장 필드** `system.genreLock.allowedFaceFamilies`(목록)·`allowedBattleFamilies`(접두 `battler:`/`trainer:`/`backdrop:`/`skin:` 한 목록). 켤 때 표에서 복사, 필드 없는 옛 잠금은 표를 따르고 다시 켜면 채워진다. 기존 프로젝트·이미 칠한 그림은 안 건드린다. 기본 주인공(손대지 않은 것만)은 짝 얼굴(`generated-faceset-missing-scarloxy-00`)도 받는다.
- **판정** `src/project/genreLockVisuals.ts`: 도구가 만든 draft 에서 **새로 생기거나 바뀐** 얼굴(`actor.faceResourceId`·`changeFace`·이벤트/공용/전투 페이지 `face`·`characterAppearances[].face/bust/full`)·적/종 전투 그림(`enemy.monsterResourceId`·`species.graphic.monsterResourceId/backResourceId`)·`TroopRecord.trainerSprite`·전투 배경(`troop.previewBackgroundResourceId`·`map.battleBackground`·`terrain.battleBackgroundResourceId`·`backdropLayers`)·`battleUiStyle` 만 본다. toolRunner 가 걷기 칩 판정 다음에 `enforceGenreLockVisuals` 를 부른다(`ctx.assistantRun` 만, 손 편집은 안 막음, 통째 도구는 `lenient` 로 개수만 경고).
- **거부 vs 생성 대기**: 허용 밖 그림인데 **가까운 허용 그림이 있으면** `GenreLockVisualError`(code `genre-lock`)로 거부하고 대안을 알린다(예: `generated-enemy-slime-01` → `scarloxy-monster-finiette`). **허용 그림이 아예 없으면 거부하지 않고** 그 칸을 비운 채 「생성 대기」 경고를 남긴다(얼굴 → `generate_character_appearance` 생성형 초상, 전투 그림·트레이너 → 사람이 고르는 `monster-collect-species`/`battle-trainer-sprites` 하네스). 그림을 지어내거나 닌텐도 원작 그림으로 때우지 않는다. 그림 생략 시 `ensureMonsterGraphic` 이 허용 계열에서 고르고(`pendingWhenLocked`: dbTools 의 `upsert_enemy`·`define_monster_species`), 없으면 비운다.
- **트레이너 그림(2026-10-16 추가)**: `place_trainer` 는 `trainerSprite` 가 없어도 `name` 의 직업 말(소년·소녀·연구·낚시·등산·곤충·불량·노인)로 번들 `front` 를 자동 배정(back=hero_m)하고 경고를 낸다. 말이 없으면 연출 없이 시작한다는 경고만(지어내지 않음).
- **트레이너 그림**: `upsert_troop` 스키마에 `trainerSprite{front,back?,throw?,backThrow?}` 를 열었고(전엔 조수가 못 정했다) `place_trainer` 에 `trainerSprite{front,back?}` 선택 인자를 더했다. 새 트레이너 전투(`trainerBattle`)에 그림이 없고 이름·걷기 칩이 번들 역할과 분명히 맞으면(소녀→girl 등, back 기본 hero_m) 채우고, 아니면 생성 대기. `mx_troop_*`(캠페인)는 필드 이벤트 걷기 칩에서 읽는 기존 규칙이라 건드리지 않는다.
- **카탈로그**: 조수 실행 동안 `list_resources`(faceset·monster·backdrop)와 이름→그림 대응(`monsterGraphicAssignment`)이 허용 그림만 보인다(`withCharsetCatalog` 가 같이 설정). 사용자 손 경로는 전부 보인다.
- **검사·표시**: `check_genre_lock` 이 `visuals{faceFamilies, battleFamilies, outsiders, pending}` 를 보고한다. DB 시스템 탭 배지에 요약. 프롬프트에는 「얼굴·전투 그림도 이 장르 계열만」 한 줄(`genreLockPromptNote`·`genreLockShortNote`).
- **정책 충돌 없음**: 전투 UI 스킨은 지금 `pokemon`·`retro2003` 둘 다 허용이라 막을 게 없다(정면 스킨은 #1877 에서 삭제). 측면 전투 정책·gen1 스킨과 부딪히지 않는다.
- **스키마 영향**: 엄격 검증에 `allowedFaceFamilies`·`allowedBattleFamilies` 를 등록했다 — **이 필드를 저장한 프로젝트는 이전 빌드에서 열리지 않는다**(#2683 의 `allowedCharsetFamilies` 와 같다).
- **알려진 빈틈**: `ActorRecord.battleCharacterResourceId`·`species.graphic.fieldGraphic` 은 잠그지 않았다. Scarloxy 흉상·전신은 없어 흉상·전신은 생성 대기뿐이다. 허용 몬스터 그림은 Scarloxy 19 + 하네스 15종(앞·뒤)·트레이너 앞모습 10역할이라 대부분 종·트레이너는 대기로 간다. 기본 DB 풀(배우·적)의 RTP 얼굴·일반 적 그림은 그대로다.
- 테스트(미실행): `test/genreLockVisuals.test.ts`. 헤드리스 증거(SQLite 저장·재로드 포함 35항목): `bun scripts/qa/monster-lock-visuals-evidence.mts <out.json>`.
- 테스트(미실행 — 에이전트 세션 규칙): `test/genreLock.test.ts` 가 판정·표·직렬화 왕복을, `test/toolRunner*.test.ts` 계열이 실행기 거부를 덮도록 후속 추가가 필요하다.

## 몬스터 자산 역방향 잠금 — 몬스터 프로젝트가 아니면 포켓몬식 도구·자산이 보이지도 쓰이지도 않는다 (2026-10-17)

계기: jrpg-loop-1 D1 — 실제 Argon 이 「FF6 같은 게임」을 지으며 `place_monster_center`·에메랄드 프로필·스타터 몬스터를 불렀다. 위 정방향 잠금(`genreLock`)은 monster-collect·romance 프로젝트를 **자기 계열에 가두는** 허용 목록이라, JRPG·CT·연애 프로젝트 쪽 반대 방향이 비어 있었다. 이 절은 그 반대 방향이다. 새 저장 필드는 없다(판정은 프로젝트 데이터 + 요청 턴 신호).

- **판정의 유일한 입구** `src/project/genreLockMonsterAssets.ts` `monsterAssetsAllowed(project, turn)` — 몬스터 프로젝트(`projectHasMonsterGameEvidence`)이거나 이번 요청이 몬스터 수집 요청(`ToolContext.monsterTurn`)이면 참. 노출(createPiToolset·find_tools·세션 노출·프롬프트)·실행(toolRunner)·검사(check_genre_lock·gameCheck)가 모두 이 함수 하나를 쓴다.
  - **증거(기존 프로젝트 불변)**: 선언된 몬스터 게임(`genre`·`genreLock.preset`·기획 프리셋·`monsterCollection`·포획 없는 몬스터 파티 전투) · 몬스터 파티 전투/`monsterCampaign` · 몬스터 칩셋을 쓰는 맵. 기본 프로젝트가 싣는 종 10개·몬스터 칩셋 **정의**는 증거가 아니다. 증거는 도구 실행 **전**(`before`) 프로젝트로 본다 — 도구가 스스로 장르를 켜서 잠금을 풀 수 없다.
  - **요청 턴**: `isMonsterRequestTurn(task)`(`monsterGameRequest.ts`) = `hasMonsterCollectIntent ∪ classifyMonsterGameRequest ∪ requestsEmeraldMonsterGame`. 의도 메모(`[의도 메모 …]` 뒤)는 사용자 글이 아니라 뺀다. 워커 입구(`oh-my-pi-worker.ts`)가 `PiAgentRequest.monsterTurn` 을 한 번 채우고 팀 하위 실행도 같은 값을 쓴다. 세션 경로는 `AssistantSession.toolContext` 의 게터. 헤드리스 `oprn-tools --assistant --monster-turn`.
  - **분류 정밀도**: `CLASSIC_RPG_MARK`(JRPG·FF·드퀘·크로노·용사·마왕·비공정·시간여행·세계 붕괴)가 있고 몬스터 수집 고유 낱말(몬스터·도감·포획·체육관·트레이너·조련·진화 …)이 없으면 의도가 아니다. 모호하면 허용한다 — 막는 것은 「그냥 몬스터(적·사냥터·몬스터 헌터)」가 아니라 포켓몬식 수집·트레이너·센터·도감·포획 계열이다.
- **거부 표(명시)** `MONSTER_ONLY_TOOLS` 18행(build_monster_game·tournament·expedition, configure_monster_style·campaign·system, read/review_monster_game, define_monster_species·families, rename_monster_species, give_starter_monsters, set_type_chart, place_trainer·monster_center·monster_pc·badge_gate·field_obstacle). `place_npc`·`upsert_enemy`·`upsert_troop`·`set_encounter_table`·`make_hunting_ground`·`place_field_enemy`·`author_dungeon`·**`author_wild_route`(버들항 필드 themeScene 이 일반 프로젝트도 쓴다 — 표에서 뺌)** 는 일반 RPG 도 쓰므로 막지 않는다. 일반 도구의 몬스터 전용 **인자 값**은 `ARG_RULES`(set_project_genre `monster-collect`·reset_project `genrePreset`·author_dungeon `genre:pokemon`·configure_game_systems `battleModel:gen1`/`monsterCare`).
- **막는 곳(전부 같은 함수)**: ① `toolRunner.runToolDefinition` 맨 앞 거부(이름·인자) ② 실행 뒤 `assertMonsterAssetLock`(`genreLockMonsterAssetsDiff.ts`) — **새로 생기거나 바뀐** 몬스터 칩셋 맵·시스템 필드(genre·monsterCollection·battleModel gen1·battleUiStyle pokemon·monsterCampaign …)는 항상 거부, 캐릭터 칩·얼굴·전투 그림·트레이너 그림·전투 배경은 거부(통째로 들이는 도구 `placesCuratedCast`·`allowsTilesetChange`·장소 가져오기는 개수만 경고) ③ 목록·검색: `withCharsetCatalog` 가 정방향 필터와 **AND** 로 `monsterAssetCatalogFilters` 를 얹는다(list_npc_graphics·list_resources·이름→그림 대응) + `list_spatial_designs`·`read_region_reference`·`list_tileset_references` 가 몬스터 칩셋 장소·기물·참고문서를 뺀다 ④ 노출: `createPiToolset`·`find_tools`(이름으로 찾으면 이유와 다음 행동)·`buildSessionRegistryTools({hideTool})`·워커 `allowedDefinitions` ⑤ 프롬프트: 능력 색인에서 전용 도구 이름·`TASK_RECIPES` 의 `monster-*` 레시피(`withFixedBlocks`)·의도 선언 프롬프트의 몬스터 문장(`intentSystemPrompt`)·선언 후보 도구 목록(`buildIntentFacts`)·평문 턴 첫 노출 목록과 던전 메모의 몬스터 키트 문구·워커의 「게임 시스템 저작」 문장(`GAME_SYSTEM_PROMPT_GENERIC`) ⑥ 완료 검사 `gameCheck/monster.ts` 의 `isMonsterGame` = `isDeclaredMonsterGame`(같은 판정) ⑦ `check_genre_lock` 이 `data.monsterAssets{allowed,reason}` 를 보고하고 막힌 프로젝트에는 `configure_monster_system` 같은 몬스터 도구 이름을 광고하지 않는다.
- **부작용 차단**: `set_encounter_table`(일반 랜덤 조우)이 몬스터 표지·키트·잠금을 켜던 경로는 몬스터 프로젝트·요청 턴에서만 동작한다(`toolRunner` 의 `markerAllowed`).
- **거부 문장** 은 무엇이 막혔는지·일반 RPG 대체 도구(`upsert_enemy`·`upsert_troop`·`place_field_enemy`·`set_encounter_table`·`place_npc`)·사용자에게 한 문장으로 되묻고 턴을 끝내라 + 「몬스터 수집 게임 만들어 줘」라고 말하면 그 요청 턴부터 풀린다는 해제 경로를 싣는다. 조수가 임의로 풀지 않는다.
- **손 편집·기존 그림은 막지 않는다**: `ctx.assistantRun` 일 때만 강제. 이미 들어 있는 몬스터 그림은 건드리지 않고 **새로 고르는 것**만 거부한다(같은 id 그대로 다시 저장하는 것은 통과).
- **누수 표(L01~L17)와 시험**: `test/monsterReverseLock.test.ts`(136항목, 한 줄마다 「막힌 프로젝트: 숨김·거부 / 몬스터 프로젝트·요청 턴: 통과」) + 기존 프로젝트 불변(R1)·첫 턴 동작(R2)·일반 몬스터 도구 열림(R3)·손 편집(R4). 전후 증거 `npm run qa:game -- toollist [--json out]`(모델 없이 첫 요청의 도구 목록·프롬프트 몬스터 도구 수 — D1 FF6풍: 모델 도구 10→0·프롬프트 언급 18→0), `--live` 는 Argon 의도 선언 호출만(키는 `OPRN_LIVE_KEY` 환경변수, 조건당 1회).
- **알려진 빈틈**: `ActorRecord.battleCharacterResourceId`·`species.graphic.fieldGraphic`·이벤트 코드가 직접 쓰는 몬스터 그림 필드는 정방향 잠금과 같은 빈틈을 공유한다. 기존 테스트 중 몬스터 도구를 `assistantRun` 으로 부르던 4개 파일(`monsterToolFirstLock`·`monsterBadgeGating`·`monsterBadgeCeremony`·`monsterLockDefault`)는 `monsterTurn: true` 를 넣어 새 규칙에 맞췄다(실행하지 않음 — 에이전트 세션 규칙).

## find_tools 별칭 사전·인자 교정·조우표 거절 (2026-10-15 FF6 감사 #34)

- **find_tools 순위**(`src/editor/tools/discoveryTools.ts`): 낱말 희귀도(IDF) 가중 + 이름 조각 일치 + 첫 문장 우대 + **용어 별칭 사전**(`toolAliases.ts` — 「마석·에스퍼→upsert_equipment/upsert_skill」「시간문→create_time_gate」「필드 적→place_field_enemy」「월드맵→edit_world_terrain」 …).
  결과마다 `data.matches[].why` 와 요약의 `이름 [이유]` 로 왜 골랐는지 보인다. 아무것도 안 맞으면 글자 쌍 겹침이 가장 큰 3개(`data.nearest`)를 준다. `matchScore` 는 자연어 승격(`capabilityEscalation`)이 계속 쓴다.
  **별칭을 추가할 땐 도구 이름이 실제 레지스트리에 있어야 한다**(없으면 조용히 무시). 낱말이 너무 흔하면(「적」「배」「벽」) 다른 말에 끼어드니 두 글자 이상 구로 쓴다.
  짧은 낱말이 긴 질의에 끼면(「파티」가 「파티 분할」에) 두 별칭의 보너스가 같아지므로, 그 질의의 정본 도구만 긴 구 별칭에 둔다. 2026-10-25: 맵을 나눠 걷는 파티 분할은 `author_party_split`(전투 팀 교대 `set_party` 와 별개), 설원 고갯길은 `author_snow_route`(「설원」만으로는 마을 구성기 `compose_snow_north_map`), 이야기 일지는 `configure_story_journal`, 제한 시간 탈출은 `make_timed_escape`.
- **재생 코퍼스**: `scripts/qa/fixtures/find-tools-corpus.json`(감사 역할극 3판의 find_tools 질의 107건 + 이후 실제 호출 도구) → `bun scripts/qa/find-tools-replay.mts [--verbose]`.
  적중(hit@5) = 이후 실제로 호출된 도구가 상위 5개 안. 실측: 자연어 질의 62건 hit@5 **48.4% → 79.0%**, 정밀도@5 0.155 → 0.26.
- **인자 교정·거절 공통 헬퍼**: `argRepair.ts`(최상위 인자: `table→collection`·`actors→actorIds`·snake/kebab/대소문자 → 옮기고 「'X' 는 'Y' 입니다」 경고, 못 옮기면 가장 가까운 이름·허용 목록·예시 호출 JSON 을 붙여 거절), `dbRecordAliases.ts`(레코드 안쪽: `enemy.maxHp→stats.maxHp`·`exp/gold→rewards`·`role→도구 최상위 role`·`actor.class→classId`, 자유 서술 칸 `description` 은 「저장 안 했다」 경고). `toolRunner.runToolDefinition` 이 둘을 부르고, `upsert_actor`·`upsert_enemy` 가 레코드 교정을 쓴다. 새 별칭은 이 두 표에 한 줄씩.
- **스킬 장착 칸·화면(G5)**: `upsert_actor.loadoutSlots`(정수 0~12, 0 = 제한 없음 — 정규화가 값을 지운다). 이벤트에서 스킬 장착 화면을 여는 것은 m2Command `commandId:"m2-078-open-menu-screen"` + `fields:{screen:"skills", actorId:"<배우 id, 생략=파티장>"}`(`screen:"monster-box"` 는 보관함). 닫으면 이벤트가 이어진다. 런타임 계약은 `runtime-sessions.md` 스킬 장착(#18).
- `set_party` 는 `scope` 생략 시 `start`(경고). `script_cutscene` 의 `{say:"…"}` 줄임 비트는 `kind:"say"` 로 보강하고 kind 오류는 쓸 수 있는 kind 목록을 준다.
- **`set_encounter_table` 는 모르는 키를 거절한다**(`minLevel`·`maxLevel`·`level`·`weather`·`shiny`·`terrain`·`terrainTag`·`location`: 이유 문구와 올바른 이름을 함께 준다 — 예전엔 조용히 버려져 맵 전체 조우로 저장됐다). 지금 받는 칸은 항목 `troopId`·`weight`·`levelMin`/`levelMax`·`conditions`, 조건 `switchId`·`variableId`·`atLeast`·`minPartyLevel`/`maxPartyLevel`·`region`·`locationId`(맵 로케이션 id/이름)·`terrainId`(`'terrain_grass'`; `grass`/`tall_grass` 별칭)·`timePhase`·`season`이다. 야생 레벨 범위 `levelMin`/`levelMax`(1~99, 종 몬스터 적 트룹만 — 아니면 거절)는 항목 바로 아래이고 뽑힐 때마다 그 범위에서 굴린다; 고정 레벨은 둘에 같은 값. 날씨(`weather`)·이로치(`shiny`) 조건은 아직 없어 거절이 정상이다.

## 빈 잔디 맵 방지 — create_map themeScene · check_map_emptiness (2026-10-15 FF6 감사 #35)

실측: 역할극 필드 맵 7장이 전부 단색 잔디였다(create_map 만 부르고 칩셋 구성기를 못 찾았다). 세 겹으로 막는다.

- **`create_map({themeScene:"장면[:스타일]"})`** (`themeScenes.ts` 정본 표 16장면): 맵 생성과 그 칩셋 구성기 호출이 한 호출. `width/height` 를 생략하면 장면 권장 크기(`themeSceneDefaultSize`). 장면 → 구성기: snow_north→compose_snow_north_map · desert_east · steampunk_city · sky_island · prehistoric · pirate_isles · sengoku_edo · sf_station · modern_city · campus · jp_city 의 compose_*, wizarding→build_wizarding_space, gothic→build_gothic_place, beodeul_town→author_beodeul_town, beodeul_dungeon→author_dungeon, beodeul_field→author_wild_route(남쪽→북쪽 출구, 길·숲·풀숲). 구성기가 맵을 스스로 짓는 장면(wizarding·gothic·beodeul_town·beodeul_dungeon)은 미리 맵을 만들지 않고 이름만 넘긴다. 어느 단계든 던지면 호출 전체가 버려진다. 모르는 장면·스타일은 쓸 수 있는 목록과 예시로 거절, `tilesetId` 가 장면 칩셋과 다르면 거절. 러너(`argsWithCurrentMapTileset`)는 themeScene 이 있으면 보는 맵 칩셋을 덮어 넣지 않는다 — 계열이 다르면 기존 계열 검사가 사용자 승인을 요구한다. **새 테마 구성기를 만들면 `THEME_SCENES` 에 한 줄을 더한다**(도구 이름은 레지스트리에 있어야 한다). 순환을 피하려고 구성기는 `bindThemeToolLookup(getTool)` 로 조회한다.
- **themeScene 없이 만든 맵**의 `create_map` 요약은 「지금은 단색 … 바닥입니다. 다음: <그 칩셋의 구성기 구체 호출문>」 을 붙인다(`emptyMapNextStep` — 맵 이름 낱말로 장면을 줄 세운다. 실내 칩셋은 build_hand_interior_room, 구성기 없는 칩셋은 find_empty_ground→furnish_outdoor_area).
- **`check_map_emptiness({mapId?})`**(`mapEmptiness.ts`, 읽기): 가장 흔한 바닥 ≥ 80% 이고 장식 ≤ 10%(100칸 이상)면 flat. qa:game `visual-flat` 과 같은 기준. `run_lint` 와 `evaluate_game_quality` 에도 warning `map-flat-ground` 로 자동 들어가 완료 직전 검사(`LAYER_VERIFICATION_TOOLS`)에서 걸린다. 월드맵 키트 맵과 시작 때 남은 빈 시드 맵 `map_blank_start` 는 제외. evaluate_game_quality 는 이미 `empty-map`(error)인 맵을 중복으로 올리지 않는다.
- **쓰지 않는 면적 경고 `map-area-unused`**(`mapAreaUse.ts`, 2026-10-31 이세계 고딩 맵 VQA): 단색은 아니지만 지도의 큰 부분이 쓰이지 않는 맵. `run_lint`·`evaluate_game_quality` 의 warning(차단 아님). 허공(도달 칸에서 2칸 이상 떨어진, 3×3 이웃이 타일 2종 이하인 막힌 칸, 배경 그림 있는 맵은 0)이 30% 이상이거나, 관심 지점(들어오는 지점+투명 자동 실행이 아닌 이벤트) 4개 이상인 맵에서 그 상자를 반 화면씩 넓힌 「쓰는 범위」 밖이 33% 이상이고 그 밖의 45% 이상이 도달 칸·허공이면 건다. 메시지는 띠 이름(top rows y0-15 …)과 `shift_map`+`resize_map` 호출문을 준다. 보정: 130장(데모 2개+region-reference 전부) 중 마왕성 꼭대기·폐허·왕도만 걸리고 폴른 스타 마을·숲·천문대·탑과 region-reference 장소는 통과.
- **아무 데도 안 가는 출구 경고 `map-exit-leads-nowhere`**(`interiorExitLint.ts`, 2026-10-31 이세계 고딩 맵 VQA — school-class-wing 교실 (13,16)): 맨 아래 줄 통행 칸이 3 이하인 맵의 남쪽 출구 틈(`handInteriorMapExits`)에도, 그 바로 위 칸에도 이벤트(이동이든 「나갈 수 없다」 안내든)가 없고 mapConnections 끝점도 없으면 `run_lint`·`evaluate_game_quality` warning. 메시지는 `create_transfer_pair` 호출문과, 나가지 않는 방이면 틈+양옆 문틀 조각을 그 줄의 가장 흔한 벽 타일로 덮는 `paint_tiles` 호출문을 준다. 바깥(맨 아래 줄이 넓게 트인 맵)이 없는 프로젝트(region-reference 견본 장소)와 아무도 들어오지 않는 맵은 건너뛴다. 보정: 130장 중 이세계 교실만 걸림(폴른 스타 연금의 밤 천문대 정문은 안내 이벤트가 있어 통과).
- 능력 색인에 `theme-scenes` 레시피(`toolCapabilityIndex.ts`)와 find_tools 별칭(「맵 만들기」「빈 맵」)이 같은 길을 가리킨다.
- 시험: 새 프로젝트에 16장면을 `node scripts/oprn-tools.mjs --new --project … create_map '{"name":…,"themeScene":…}'` 로 전부 깔아 본다(전부 ok, `check_map_emptiness` 로 flat 은 시드 맵 1장만).
- **맵 성격 명시(2026-10-15 역할극 후속)**: themeScene 이 만든 맵은 분명한 스타일(cave·mine·labyrinth 등 → `dungeon`, village·market·street·harbor 등 → `town`)이면 `mapRole` 을 직접 적는다(`themeSceneMapRole`). 저작자가 고른 값은 덮지 않는다. 이름 추정(`guessMapRole`)의 INTERIOR_WORDS 는 「방어·방패·방향…」의 「방」을 실내로 읽지 않는다 — 「방어전 - 설원 광산 전선」 맵에 `place_field_enemy` 가 「실내라 필드 적 불가」로 거절되던 사례.

## stamp_object 높이 단 규칙 · 트인 땅 배치 기준 (2026-10-11)

왜: 실제 입력창 검수(`~/claude-viz/village-ai-report.md` 문제 2·3)에서 `author_beodeul_town` 이 깐 높이 마을(map.relief)에 조수가 품질 수리로
`stamp_object` 를 불러 대추 돗자리 3×2 를 0단·1단에 걸쳐 찍었다(절벽 띠가 그림을 갈랐다). 그 수리는 배치 품질 검사가 사막 마을의 의도된 빈 땅을
「미달」로 본 탓에 시작됐고, 수리 뒤에도 미달이었는데 조수는 「이상 없음」만 보고했다.

**`stamp_object` 높이 규칙** (`src/project/kitPlacementRules.ts` `checkReliefPlacement`, 놓기 규칙 `checkKitPlacement` 다음에 호출 — `kit:`·`group:`·`obj:` 모두,
`layers` 를 반영한 실제로 찍힐 칸 기준). 맵에 `relief` 가 없으면 아무것도 보지 않는다(기존 동작 그대로). 어기면 `ToolError(code "relief-placement-rule")`:

| 검사 | 거절 조건 | 문구 |
|---|---|---|
| 두 단 걸침 | 그림 있는 칸(발자국)의 단이 둘 이상 | 「키트는 한 단 위에만 놓는다 — 높은 단 1 n칸 (x,y)~(x,y) / 낮은 단 0 …」 + 단마다 가장 가까운 왼위 후보 |
| 경사로 | 발자국에 `ramps` 1~8(경사로·계단) 칸 | 「경사로·계단 칸에는 물체·집을 놓지 않는다(경사로는 단 사이 길)」 + 후보 |
| 3/4 가림 | 열마다 그림 맨 아랫칸에서 남쪽 k줄 칸의 단 > L + k − 1 (L = 키트 단) | 「바로 남쪽이 더 높아 그림 아랫줄이 덮인다」 + 후보 |

후보는 둘레 8칸 안에서 **높이만 본** 자리다(물·길·다른 놓기 규칙은 따로 — 문구에 적혀 있다). 가림 규칙은 마을 도구 `flatOn` 과 같은 식이다.
예외(높이와 무관): 1층만 칠하는 통행 o 바닥(땅은 원래 단을 따른다) · 그림자(id `shadow`/이름 「그림자」) · 다리(`BRIDGE` 규칙 키트·id `bridge`·이름 「다리」) —
셋은 검사하지 않는다. 한 줄 바닥 장식(높이 1·너비 ≤ 2·전부 통행 o — 풀꽃·뼈·헤더)은 걸침·가림을 보지 않고 경사로만 막는다.
마을 도구는 찍기를 다 끝낸 뒤 relief 를 싣기 때문에(beodeulVillage.ts 12c) 새 맵 시공에는 영향이 없다 — 형태 프로브 96건 fail 0·stampFailed 0.
**알려진 구멍:** 옛 relief 가 남은 맵에 `author_beodeul_town({mapId})` 로 다시 지으면 찍는 동안 옛 높이로 검사돼 일부 키트가 빠진다(합성 시험 stampFailed 5).
마을 도구가 시공 시작에서 `map.relief` 를 지우면 닫힌다(그 파일은 이 변경 범위 밖). 프로브: `bun scripts/qa/stamp-relief-probe.mts [--theme --terrain --seed]`.

**구성기 맵은 배치 품질 권고를 받지 않는다 — 표식 하나, 판정 하나 (2026-10-14).** `compose_*` 도구·`layout` 방 짓기는 자기 위치 이름표(구역·건물·방)에
`COMPOSED_LAYOUT_TAG`(`composed-layout`, `src/project/mapNamedLocations.ts`)를 같이 단다. `inspectPiLayoutQuality` 는 `isComposedLayoutMap(map)` 하나로 그 맵을 통째로 건너뛴다
(권고가 전부 «빈 땅 채우기·대칭 깨기»라서다. 문에 닿지 않는 길·겹침은 구성기 도구 자신의 검증이 따로 막는다). 새 구성기는 표식 한 줄만 달면 된다 — `layoutQuality.ts` 에 칩셋 분기를 더하지 않는다.
옛 `sf-area`·`pirate-area` 이름표만 있는 저장본은 `isComposedLayoutMap` 이 같이 인정한다. `composedLayoutMapIds` 는 없어졌다.

**트인 땅 배치 기준** (`src/ai/piAgent/layoutQuality.ts`). 바닥(통행 칸)의 절반 이상이 모래·눈 재질(칸 이름표·설명 `모래|사막|눈 바닥|고원 눈|눈밭|설원|sand|snow`,
`road` 태그 칸 제외)이면 `OPEN_LAND_LAYOUT_LIMITS`(빈 바닥 ≤45%·빈 정사각형 ≤9·대칭 ≤2.2)로 잰다. 근거: 마을 도구 `openLand` 가 사막·설원에 빈 덩이 90칸(≈9×9)·화면당
빈 바닥 74%까지 일부러 남긴다. 실측(시드 3·7·11 + 9개, 기본 크기·64×40): 사막·설원 54맵 중 옛 기준 54맵 미달 → 새 기준 2맵(사막 seed 12·42, 빈 정사각형 10),
풀밭(강가·포구) 0 → 0. 늪은 재질이 진흙이라 기존 기준 그대로(seed 3 의 6×6 은 여전히 권고). 통계에 `openGround`(%)·`openLand` 가 붙고 문제 문구에 「트인 땅 기준」을 밝힌다.
**수리 프롬프트**는 relief 가 있는 맵이면 「높이 단 경계를 지켜라: 키트는 한 단 위에만, 경사로·절벽 칸에 놓지 말 것, 높이 규칙 거절이면 대안 자리로」를,
트인 땅 맵이면 「드문드문함이 의도 — 큰 빈터에만 덩이 하나」를 덧붙이고, 끝에 「고친 곳·남긴 곳을 그대로 적고 기준 통과를 스스로 단정하지 마라」를 단다.
**수리 뒤에도 미달이면** `piAgentRuntime` 이 `piLayoutShortfallPrompt` 를 한 번 더 보낸다 — 더 고치지 말고 최종 보고에 미달 숫자와 남긴 이유를 적게 하며
「이상 없음·기준 통과·모두 고쳤다」를 금한다(권고는 여전히 한 번, 거부·되돌리기 없음). 다시 잰 숫자를 조수가 모른 채 보고하던 구멍을 막는다.

**요청 특징 확인표 + 1배 확인 루프 (2026-10-22, `src/ai/piAgent/featureReview.ts`).** 공간 짓기 턴(`spatialWork`, 팀 하위 실행·몬스터 캠페인·오프닝 제작 제외)에는
실행기 도구 `set_feature_checklist` 가 붙는다. 조수는 첫 쓰기 전에 사용자가 이름 붙인 특징을 「1배 그림에서 어떻게 읽혀야 하는지」 항목 3~6개로 적고(최대 8),
지은 뒤 같은 도구로 항목마다 `mapId`·칸 범위를 채운다. 문장은 처음 적은 것이 이긴다(같은 id 로 다시 불러도 조건을 낮추지 못한다).
패널에는 `execution_status feature_checklist`(data = 확인표 스냅숏)를 받아 `aiFeatureChecklist.ts` 가 메인 대화·맵별 실행 카드에 짧은 확인표(□/✓/✗/?, 바퀴별 이력)를 고쳐 쓴다.
턴 끝에서 실행기(`piAgentRuntime`)가 이번 턴에 바뀐 손 도트 실내 맵과 항목이 가리키는 맵(최대 3)을 `show_map_region` 결과로 약 1배 렌더하고,
좌표가 있는 항목은 둘레 1칸을 붙여 잘라 낸 그림(최대 4장)을 더해 **별도 판정 호출**(같은 엔진 — 로컬 CLI 면 `claude -p` 한 번짜리, 아니면 같은 제공자)에 보인다.
판정자는 항목마다 예/아니오·보이는 것·고칠 점 하나를 JSON 으로 낸다. 판정자가 센 그림 수(`imagesSeen`)가 보낸 수보다 적으면 그 바퀴는 「판정 불가」다(그림 없이 글만 보고 한 판정을 쓰지 않는다).
빈 바닥은 판정자 대신 보정된 자(`src/editor/handInterior/bareFloor.ts`, 아래)로 잰 항목 하나로 붙는다. 실패 항목이 있으면 이유·고칠 점을 붙여 고치게 하고(`featureRepairPrompt` — 실패 항목만,
읽히는 항목은 건드리지 말 것, 그 맵을 지은 짓기 도구를 한 번 다시 부르고 stamp_object 를 낱개로 쏟지 말 것), 최대 3바퀴를 쓰거나, 지난 고치기 바퀴 길이(처음 3분)를 더하면 턴 12분을 넘기거나,
같은 항목이 세 바퀴 연속 그대로 실패하면 `featureShortfallPrompt` 로 더 고치지 말고 남은 항목을 그대로 보고하게 한다.
조수가 「맨바닥 ≤15%」 같은 측정 항목을 적으면 받지 않는다(실행기가 잰다 — 판정자가 그림으로 맨바닥 비율을 맞히려다 세 바퀴를 태웠다).

**독립 비평가 (2026-10-22, `featureCriticPrompt`).** 같은 바퀴에 맵마다 별도 호출이 하나 더 돈다: 요청 원문과 1배 전체 그림 한 장만 받고(짓기 추론·확인표·앞 점수 없음),
`~/claude-viz/vqa-rubric.md` 축 1·2·6 의 점수와 **좌표 붙은 major 목록**(축·칸 사각형·보이는 것·고칠 점 하나)을 낸다. 확인표 한 줄 `critic:<mapId>` 로 붙고 major 가 0이어야 통과다.
점수는 참고로만 적는다 — 보정(같은 렌더러 1배 그림 한 장씩)에서 폴른 r28(앞 Opus 검수 8.1~8.2)과 #3242 3차(5~6)를 Sonnet·Opus 모두 가르지 못했다(6·6·7.6 대 6·7.6·7).
반면 major 목록은 r28 화로 방 단 앞 검은 띠처럼 실제 결함을 칸 좌표로 짚었다. 실내 관례(방 윤곽 밖 검정 = 바깥, 남쪽 가장자리 출구 = 문)는 지시문에 적어 오탐을 막는다.
`OPRN_FEATURE_CRITIC=0` 이면 끄고 옛 「방 전체가 요청한 장소로 읽힌다」 항목으로 돌아간다.

**다듬기 모드 (2026-10-22, `request.polish`).** 확인이 끝났는데 안 읽히는 항목이 남으면 확인표 상자에 「다듬기 (최대 30분)」 단추(`ai-feature-polish`)가 뜬다.
누르면 패널이 평소 Pi 턴을 하나 더 보낸다 — `polish: { maxRounds 8, budgetMs 30분, request: 처음 요청, mapIds: 확인표가 본 맵, lastBuilds: 맵마다 앞 턴이 마지막으로 성공시킨 짓기 호출(도구·인자) }`,
계획 턴 없음, 차례·시간 상한을 다듬기 한도에 맞춤, 처음 도구는 앞 턴 도구 + `FEATURE_POLISH_TOOLS`. 앞 턴이 지은 맵 묶음(홀·아래층)은 **조수 하나**가 함께 고친다(`groups` 를 나누지 않음).
워커는 첫 차례에 짓지 않고 확인표만 적게 한 뒤(`featurePolishSystemPrompt` — 마지막 짓기 인자에서 시작해 같은 mapId·replace:true 로), 바뀌지 않은 대상 맵도 1배 확인·독립 비평→고치기를 바퀴·시간 한도까지 돈다.
진행은 `feature_review.repair`(다듬기 n/N바퀴 · 경과/한도 분)로 상자에 보인다. 평소 턴이라 맵 소유권·대기열·중지 단추가 그대로 적용되고, 중지하면 그때까지 체크포인트로 적용된 고침은 남는다(`aiPiAgentCommand` 중단 경로).
실측 함정 셋(고친 것): ① 패널 「지금 맵」(빈 시작 맵)을 다듬었다 → 확인표가 본 맵으로. ② 맵마다 조수를 따로 띄워 서로의 맵을 고치려다 범위 밖 거절 → 묶음 하나. ③ 처음 도구를 안 실어 411개(스키마 83만 자)가 나가
로컬 CLI 세션이 「Autocompact is thrashing」으로 멈췄다 → 처음 도구 목록. 시험: `HARNESS_POLISH=1 npm run harness -- space-craft run …` 이 단추를 실제로 눌러 두 번째 턴까지 기다린다.
비평가는 여러 맵으로 지은 요청이면 다른 맵 그림을 맥락으로 함께 받는다 — 아래층만 보고 「망원경이 없다」 major 를 여덟 바퀴 반복했다.
이 루프를 거친 맵은 끝의 배치 품질 권고(`inspectPiLayoutQuality` skip)를 다시 받지 않는다.
렌더러는 좌표만이 아니라 `show_map_region` 결과(칸 배열)를 받아야 한다 — `{mapId,x,y,w,h}` 만 넘기면 `map-rendering-unavailable: invalid region` 으로 거절한다(첫 시험에서 그림 0장으로 돌았다).

**실내 빈 바닥 자 (2026-10-22, `bareFloor.ts`).** 빈 칸 = 1층이 통행 바닥이고 2·3·4층이 없는 칸, 빈 덩이 = 빈 칸으로만 된 2×2 에 드는 칸,
빈 바닥 % = 빈 덩이 ÷ (방 바닥 + 그 위 벽면 두 줄). 옛 자(3×3 이웃에 아무것도 없는 바닥)는 #3242 3차 조수 판을 9~21% 로 쟀고 검수자는 25~30% 로 봤다.
보정(`bun scripts/qa/interior-bare-floor-calibrate.mts <space-craft 실행 폴더>…`): 폴른 r28 세 방 15·7·12%, 3차 조수 판 32·32·15·27%. 한도 15%(vqa 축 1).
`build_hand_interior_room` 의 구성 경고(compositionLint ④)도 이 자를 쓴다.

## 방 루프 2차 — 천장 매달기·고친 곳만·속도 (2026-10-23)

**천장 매달기(`builder.ts` `ceilingHang`).** 돔 조각의 y 는 천장 줄이다(문서 그대로). 옛 규칙은 y 가 벽면 줄이길 요구해 `dome slit tall` 이
아홉 바퀴 내내 `hang-not-on-face` 로 거절됐다. 지금: `face-below`(dome slit tall·dome rib·rib west/east·dome cornice)는 칸 전부 비바닥·윗줄 막힘·바로 아래 줄이 벽면 1,
`ceiling`(dome shell·rib top·dome vault)은 천장 칸이면 된다. 오류 문장은 맞는 y 를 알려 준다. 틈이 맵 꼭대기(y<2)에 붙으면 경고 `dome-slit-no-roof` —
지붕 없이 벽의 창으로 읽혔다(판정자). 경고는 폴른 r28 의 짜임을 가리킨다 — plan 맨 위 `#` 4줄 + 3칸마다 한 줄씩 오르는 계단식 북벽, `dome vault`(30×8 한 장) @(왼벽 다음 칸, 0), 틈은 그 x+14, y=3.
칸 조각 dome cornice/shell 로 지붕 띠를 둘러도 판정자는 「벽 위 말뚝」「지붕 띠가 틈을 막는다」로 읽었다(2026-10-23 다듬기 9바퀴 내내 틈 항목 ✗, 틈 거절은 0건).
걸이 그림이 덮은 천장 칸은 compositionLint 의 「방 밖 허공」에 세지 않는다(dome vault 를 건 r28 관측 홀이 40% 로 「맵을 줄여라」를 받았다).

**고친 곳만(`edit.ts` `applyHandInteriorEdit`).** `build_hand_interior_room` 에 `edit:{remove, removeLines, add, set}` — 실행기(`withHandInteriorEdits`)가
이 대화의 마지막 인자(다듬기 판은 `polish.lastBuilds`)에 합쳐 통째 인자로 바꾼다. 도구까지 edit 가 오면 `edit-without-base` 오류. set 은 plan·ceiling·start·exitWidth·name 만(스키마 크기).

**속도.** 실내 만들기·고치기는 읽기 전용 계획 턴(Ultrabrain)을 건너뛴다(`skipPlanTurn`, 한 방에 10분을 쓰고 시공 도구 없이 끝났다).
계획 턴이 계획 글 없이 턴·시간 상한에 걸리면(`PLAN_CAP_PATTERNS`) 요청을 죽이지 않고 계획 없이 실행 턴으로 넘어간다 — 계획 단계 오류는 실패 판정에서 빠진다.
실측(2026-11-05 gpt-only-game 9차 고양이): codex 로컬 CLI 는 차례 중간에 `[턴 예산]` 알림을 못 받아 읽기 30번 뒤 상한에 걸렸고 빈 게임으로 끝났다.
점검표 프롬프트에 `FEATURE_BUILD_PACE_PROMPT`(조회는 두 턴 안에 묶고 첫 시공은 초안). 손 도트 실내 맵의 `show_map_region` 은 그림이 있으면
층 칸 배열을 빼고 막힌 칸 수만 준다(다듬기 한 판에 133K 자). 인게임 오프닝은 애니메틱 도구 40여 개 대신 12개(`IN_GAME_OPENING_TOOLS`).
`stats.exposure` 에 systemSections·listTop·requests(턴별 대기·캐시)·results 가, `stats.review` 에 판정자·비평 호출 수·시간·토큰이 붙는다 — 시간·토큰 합계에 이것도 센다.

**컷신 검토 그림.** 컷신 독립 판정의 시작 맵 그림도 `renderMapRegionImage`(show_map_region 칸 배열 → 렌더)로 얻는다. 맨 좌표를 넘기면 위 방 루프와 같은 `invalid region` 으로 판정 없이 끝났다.

## 출입구 도달·문앞 좌표 계약 (2026-10-07)

한 칸 외부 문은 실내 출구도 한 칸이다. `build_hand_interior_room.exitWidth` 기본 1과 남쪽 평면 틈 폭을 대조해 두 칸 틈을 거부한다. `start`는 BFS 출발점이며 폭 선언이 아니다. 넓은 대문은 그 실제 폭을 명시한다. 결과 `exits`에 위치·폭을 돌려준다. `doorAt`으로 한 칸 문을 연결할 때 `create_transfer_pair`와 `link_maps`는 상대 실내의 설치된 1층 남쪽 틈 폭도 검사한다. 가구로 틈 한쪽을 막아 폭을 숨길 수 없다. 공용 손 도트 실내 참고문서의 예제 두세 칸 출구는 `exitWidth`를 명시하며 한 칸 집 문에 복사하지 않는다.

`exits[].x,y`는 이동 이벤트를 놓을 실제 출구 칸이다. 왕복 연결을 주문받으면 조수는 이 좌표에 playerTouch 이동을 설치한다. 바닥 그림이나 start 선언만으로 이동 이벤트가 생기지는 않는다. [2026-10-08 저장본·이벤트 검증](../verify-shots/assistant-exit-event-20261008/REPORT.md)은 실제 조수가 출구 (4,6)/(5,6)와 동일한 칸에 이벤트를 쓴 기록, SQLite 저장 칸과 플레이 귀환을 대조한다.

`create_transfer_pair`와 `link_maps`는 `eventTools.resolveTransferEndpoint`를 함께 쓴다. 시작 위치·기존 입구에서 닿지 않거나 기존 문을 봉쇄하는 후보는 대체 가능한 안전한 칸을 찾고, 없으면 오류로 초안을 버린다. 경고만 남기고 죽은 출입구를 설치하지 않는다. 인접 착지는 `canMove` 양방향과 이벤트 점유를 확인하며, 출구의 방 바닥 접근도 실제 `canMove`로 확인한다(맵 끝의 이웃 인덱스 래핑 금지).

`place_door`의 `data.transferEndpoint = {mapId,x,y,doorAt}`는 그림 하단(`doorAt`) 바로 남쪽의 밟는 문앞(`x,y`)이다. 이 값을 연결 도구 a/b 또는 from/to로 넘기면 문앞을 다른 칸으로 자동 이동하지 않는다. 길·가구·착지를 먼저 고쳐야 한다. 이 계약은 남향 벽문용이며 계단·포탈·맵 끝은 doorAt 없이 연결한다. `link_maps` 재실행은 요청에 묶인 안정 ID를 유지하고 worldGraph에는 실제 설치된 출발 칸·착지를 기록한다. 시공 후 타일 변경까지 보장하는 영구 잠금은 아니다. 실제 입력·플레이·SQLite 증거는 [수행 하네스](harnesses/assistant-capability.md)의 `portals`/`portal-controls`로 확인한다.

## 조수 한 번 호출의 크기 줄이기 · 통째로 다시 쓰기 (2026-10-07)

조수 기능 시험(12과제 × gpt-6.1-sol·gemini-3.8-flash, `assistant-capability --ai-config`)에서 대사 한 줄 고치기에도
모델 호출 한 번마다 약 6만 토큰이 실렸다. 첫 대사 수정 실측: 도구 설명 14.7만 자 + 시스템 지시 1.9만 자, 요청은 208자.

- **낱말 일치 승격은 선언 모델이 도구를 고른 요청에서 끈다** (`sessionToolExposure.buildSessionRegistryTools`).
  승격은 요청 낱말과 설명 낱말의 겹침이라 설명이 긴 도구가 늘 이겼다 — 「아이템 가격만」에 `edit_world_terrain`·`author_village`,
  「NPC 이동」에 `make_villager`(73k자)·`upsert_event`(69k자). 선언이 없거나 도구가 비면 예전대로 승격한다.
  빠진 도구는 `find_tools` 와 이름 호출 구제로 잡힌다. 12과제 노출 도구 합계 1,002k자 → 287k자.
- **공간 시공 규칙은 공간 실행에만** (`buildPiAgentSystemPrompt(..., { spatialWork })`). 판정은 `piAgentRuntime` 이
  첫 노출 도구(`initialToolNames`)로 한다: tile·world 도메인, 또는 map 도메인 쓰기 도구가 하나라도 있으면 공간 실행.
  목록이 없으면 모른다고 보고 싣는다. 밑그림 도구 `set_build_spec` 과 그 지시도 같은 판정을 따른다.
  첫 대사 수정의 첫 호출: 166k자 → 27k자.
- **통째로 다시 보낸 레코드** (`assistantRewriteGuard.ts`, 조수 실행만). 이벤트 pages 전체 재전송은 거부하고 `patch_event_page`
  를 안내한다. DB 레코드 에코는 거부하지 않고 **기존에 있던 칸 중 같은 형으로 바뀐 칸만** 적용한다 — 거부했더니 gpt 가 같은 전체
  레코드를 다섯 번 다시 보내다 끝났다. 원래 없던 칸(`farmTool:"hoe"`)·저장값과 형이 다른 칸(`"noLimit"`→5)은 버리고 경고한다.
  `event` 안에 넣어 보낸 `replacePages` 는 저장 전에 뗀다.

## EasyRPG 계열 칩셋 차단 — 대체품이 생기기 전까지 (2026-10-06)

사용자 결정: 「대체품이 생기기 전까지 막고」, 등록 장소는 「조수 추천 목록에 넣어놔라」.

- **판정** `src/project/retiredEasyRpgTilesets.ts::isRetiredEasyRpgTileset` — `easyrpg_chipset_*`, `forest_harmony*`(설원·화산·사막·가을),
  `atlas_biome_*`(0~2729 가 숲마을 재칠, `atlas_biome_dungeon` 은 EasyRPG 배·던전 재묶음), `oprn_dungeon_*`, 그 밖에 `tilesetFamily==="easyrpg"`(Tibo·탈것 시트).
  사본 타일셋은 `referenceSourceTilesetId` 를 따라간다. 예외: 월드맵 셋(`easyrpg_chipset_world`·`easyrpg_chipset_retro_world`·`atlas_biome_world`)과 손 도트 실내 `atlas_biome_interior`.
- **집행** `toolRunner.rejectRetiredEasyRpgMaps` — 쓰기 도구가 끝난 뒤 **새 맵**이나 **칩셋이 바뀐 맵**이 폐기 칩셋이면 `retired-easyrpg-tileset` 으로 거부하고
  프로젝트를 되돌린다. `ToolContext.assistantRun` 이 켜진 실행(Pi 런타임 `piAgentRuntime`, `AssistantSession.toolContext`)에서만 돈다 —
  편집기 UI·명령 팔레트·콘텐츠 스크립트는 그대로다. 이미 깐 맵은 사람·조수 모두 계속 고친다.
  `import_region_reference`(`LIBRARY_IMPORT_TOOLS`)는 면제 — 숲마을·던전 등록 장소는 그대로 추천·가져오기 대상이다. 공용 오브젝트 찍기, `build_concept_example` 도 막지 않는다.
- **숨김** `run_dungeon_room_pipeline`·`start_dungeon_room_session`·`advance_dungeon_room_build`·`evaluate_dungeon_room`·`list_dungeon_room_themes`·`generate_map` 은
  `deprecated` + `supersededBy: import_region_reference`(`toolRegistry.retireEasyRpgGenerator`). 실행은 남는다(옛 테스트·스크립트).
  `author_village` 숲마을 모드와 `author_house` 연결 실내(EasyRPG 실내)는 숨기지 않았고 실행기가 막는다.
- **안내 문구** 모험 보완(`adventureCompletion.ts`)·맥락(`contextBuilder.ts`)·몬스터 장르 체육관(`welcomeGenrePresets.ts`, `qa/gameCheck/monster.ts`)·월드맵 마을 힌트(`worldTerrainTools.townArtHint`)는
  던전=등록 장소 가져오기, 체육관·등대 꼭대기 방=`build_hand_interior_room`, 맞는 장소가 없으면 「아직 만들 수 없다」 보고로 바꿨다.
- **기본 칩셋** `defaultOutdoorTilesetId` 는 버들항이 있으면 버들항이다. 버들항 맵이 하나도 없고 EasyRPG 계열 맵만 있는 옛 프로젝트만 숲마을을 유지한다.
  예전엔 버들항 아닌 맵(실내 v5·세계 지도) 하나만 있어도 숲마을로 새었다. `build_world` 의 모든 역할(던전·실내 포함) 자리 맵도 이 기본값을 쓰고, 채움 칸은 `blankFillTileFor` 다(합본 마을 잔디 번호를 버들항에 깔던 결함).
- 계약: `test/retiredEasyRpgTilesets.test.ts`. 스키마 계약 테스트 두 개(`generateMap`·`connectedDungeonGeneration`)는 숨김을 풀어 확인한다.
  남은 일: 몬스터 체육관·던전용 비 EasyRPG 생성 칩셋(대체품)이 생기면 이 차단을 그 계열로 풀거나 생성기를 옮긴다.

## 월드맵 자동 붓 자연어 경로 (2026-10-05)

직접 저작 연결 붓 지도(worldmap_authoring, worldmapSource 없음)의 강/길/숲/산/거점 요청은
`worldmapChoiceNote`가 생성 키트 조회와 현재 지도 편집을 구분하고, `sessionToolExposure`가
fill_region·lay_path·거점·참고문서·시각/통행 검사 도구를 처음부터 노출한다.
`fill_region(material:"길",path:[...],width:1)`은 초원/사막/설원과 강 횡단 다리를 칸마다 맞춘다.
숲·산은 layer 생략 시 upper, 명시한 바탕 재료 이름은 지정 바탕을 쓴다.
연결 붓의 원/경로 채우기는 요청 마스크 밖으로 확장하지 않는다.
참고문서 용도 조회/읽기에 tilesetId를 생략하고 categoryId를 주면 현재 맵의 칩셋으로 찾는다
(`fillsCurrentMapId`, 명시 mapId도 지원). 전체 타일셋 목록 조회는 기존과 같다.
그림·재로드·실제 모델 호출 근거와 제한은 [월드맵 지형 편집](worldmap-terrain-editing.md)의 자동 붓 UX 절.

## 캐릭터 칩 선택의 실제 이미지와 적용 관문 (2026-10-05)

Pi의 `list_npc_graphics` 및 `list_resources(kind:"charset")`는 응답 후보 순서의 번호를 붙인 실제 아래방향 정지 칩 이미지를 모델에 전달한다. 텍스트에는 시트·칸·외형과 `selectionId`/`nativeGraphic`을 유지한다. 고수준 `graphic:{selectionId,query?}`는 슬롯→프레임 계산을 도구가 맡으며, query를 함께 주면 해당 외형의 후보인지 검사한다. 저수준 페이지는 `nativeGraphic`을 그대로 쓴다.

`PiCharsetSelectionGate`는 결과 본문과 그 미리보기 PNG가 실제 제공자 요청에 함께 실리고 성공한 모델 응답이 끝났을 때만 후보를 본 것으로 기록한다. 새 이벤트·변경 외형·배우·동료의 실제 시트/칸을 그 기록과 비교하여 확인되지 않은 선택이면 쓰기를 원자적으로 되돌린다. 같은 이벤트·페이지 ID의 기존 외형을 유지하는 대사/위치 수정은 허용한다. 텍스트만 전달, 잘린 본문, 다른 이미지, 실패/중단 응답은 증거가 아니다. 검색 이후 같은 응답에서 함께 제출한 쓰기도 후보 이미지를 아직 읽지 않았으므로 거부한다.

그림은 브라우저의 실제 자산 브리지 또는 헤드리스 PNG 로더로 원본을 크롭하며 생성 그림을 쓰지 않는다. 업로드 시트는 `list_resources(kind:"charset",query:파일명/ID)`에서 실제 8칸을 보고 `nativeGraphic`을 쓴다. 전달 경로가 없거나 원본을 읽지 못하면 선택을 승인하지 않는다. `charset.image.delivered`는 도구 응답에 이미지가 포함된 기록이며 `charset.image.received`는 실제 제공자 입력을 포함한 성공 응답 기록이다. Gemini는 여러 텍스트 블록을 합치므로 번호 설명은 하나의 JSON 응답 안에 넣는다. 이 관문은 같은 그림을 보고 모델이 뜻을 잘 이해했다는 보증은 아니며, 원하는 외형 질의와 실제 후보 그림을 함께 비교해야 한다.

### 칩 이름·태그 전수 조사 (2026-10-05)

`verify-shots/charset-mapping-audit-20261005/SUMMARY.md`는 번들 24시트와 고정한 공용 판본 155시트의 실제 322칸, 접근 가능한 프로젝트 44개와 프로젝트 전용 17칸을 대조한 근거다. 이름/태그/외형 설명 오류 18칸을 교정하고 Monster3의 6칸·자체 Monster4~6의 24칸·농장 동물 2칸을 등록했다. Template의 3칸은 저작용 원형으로 남긴다. Monster3#6은 일반 걷기가 아니라 마법진→불꽃→마법사 변신 연출임을 설명한다.

Scarloxy 주민은 `people`, 농장 동물은 `animal`로 분류한다. `animal`은 범주 조회이며 RTP Animal.png 한 시트 조회는 전체 textureKey로 한다. 공용 저작 캐릭터의 `attributes.kind`가 긴 몬스터/마수 설명이면 검색용 `몬스터` 태그를 보충한다. 동물형 짐승은 kind와 저작 역할을 함께 확인하며 인간 사냥꾼의 역할/옷/장소에서 종을 추측하지 않는다. 영문 king/golem 별칭도 해당 한글 이름표로 검색한다.

공용 설명의 세미콜론/마침표로 분리된 `없음`·`제거했다` 절은 검색 외형과 태그에서 뺀다. `옷 없음`·`갈기 없음`·`깃털을 제거했다` 때문에 그 특징이 있는 후보로 검색되던 것을 막는다. 현재 자료의 `별도 갑피 없이`도 없는 갑피가 검색되지 않게 한다. 저자가 작성한 원문은 라이브러리와 자산 프로필에 남는다. 일반 자연어 부정 전체를 해석하는 파서는 아니다.

재조사는 `npx vite-node --script scripts/content/audit-charset-mappings.mts --out <새 폴더> --shared-db <SQLite 사본> [--projects-root <프로젝트 부모>]` → `python3 scripts/content/render-charset-mapping-audit.py --out <같은 폴더>`다. 원본 픽셀과 이름표를 따로 추출하며 시트 해시·공용 판본·모든 칸/프레임/좌표·실제 이름 검색 결과를 기록한다. 좌표 통과와 자기 이름 검색 통과만으로 의미 매핑을 승인하지 않는다. 출력 PNG 전부와 전체 태그/외형 문장을 별도로 대조한다. SQLite는 조회만 하며 앞선 inventory가 있는 출력 폴더를 덮어쓰지 않는다.

후속 경로 확인에서는 별도 `resourceSearch`가 왕의 영문 검색을 누락하고, 골렘 한 종과 농장 동물을 빠뜨리며,
흑발 여성 마법사에 다른 외형 32개를 반환했다. 이제 `findNpcGraphicMatches`를 NPC·리소스 조회가 함께 쓴다.
리소스는 전체 결과를 페이지로 나누고 NPC 조회만 상위 20개로 제한한다. 정확한 미등록 업로드 시트 ID/전체 이름은
그 시트의 8칸을 우선하며 ID의 `golem` 같은 낱말로 공용 후보를 섞지 않는다.
얼굴 검색의 짝 걷기 설명은 프로젝트 저자 이름 → 현재 걷기 이름표 → 대응표 원문 순서로 읽는다.
얼굴 그림 자체와 짝 관계의 정본은 기존 대응표다. 기본 데모의 옛 이름 조회 두 곳도 현재 이름으로 갱신했다.
`verify-shots/charset-reference-evidence-20261005/SUMMARY.md`는 고정 공용 판본의 319개 칩을 실제 두 조회 도구에서
이름·태그·외형·프레임까지 대조한 응답과 누락 발견·실패 이력을 담는다. 기존 Pi 실행과 이번 모델 없는 도구 검사를 구분한다.

## 공용 플레이 프리셋 조회 (2026-10-05)

탐험·장치 / NPC 생활 / 생활·경제 / 전투 / 파티 / 성장 / 던전 / 세계·사건 / 시대·인과 / 전리품·장비 / 반복·도전 / 엔딩·회차의 12개 분야·96종 작성 매뉴얼을
`list_authoring_presets` → `read_authoring_preset`으로 조회한다.
현재 Pi와 기존 세션의 발견 지침·초기 읽기 도구에 연결하며 선택한 전문만 읽는다.
단계별 실제 작성 도구·상태 변화·실패/재방문 확인과 조회/작성/완료의 구분은
[공용 플레이 프리셋](authoring-play-presets.md)을 따른다.

## 대화 초상 선택과 게임 글꼴 (2026-10-04)

초상을 잘 고르지 못한 경로: `FACE_SCHEMA`가 얼굴 낱장 48×48만 안내했고,
`make_villager`는 실행 코드에서 읽는 `face`를 도구 스키마에 노출하지 않았다.
`list_resources(kind:faceset,query:'*')`의 첫 20개도 작은 얼굴만 반환했다.
저수준 `upsert_event`에는 `place_npc`의 얼굴 자동 삽입이 적용되지 않는다.

`place_npc`·`make_villager`(`compileSimplePage`)의 자동 얼굴은 맨 앞 한 번이 아니라 **그 인물이 화자로 말하는 줄 바로 앞에만** 들어간다(`placeSpeakerFace`) —
내레이션(화자 없음)·주인공 줄 앞에서는 얼굴을 지우고(`changeFace resourceId:""`), 선택지 갈래는 갈래마다 따진다. 저자가 직접 넣은 `changeFace` 가 있으면 그 자리를 따른다.
조수 v2 끝맺음(`clearLanes`)은 맨 앞 얼굴 하나뿐인 NPC 쪽을 같은 규칙으로 다시 놓는다(`relocateLeadingFace`, 그 인물 이름 화자 줄이 있을 때만) — 모델이 `patch_event_page` 로 옛 순서를 되써도 고쳐진다.
실측(2026-10-29 standin 마법학교): 「망원경 곁에 파란 모자의 여인이 서 있다…」 내레이션과 사서의 「연구실 열쇠를 받았다.」에 그 인물 흉상이 이름표 없이 떴다.

- 얼굴 스키마는 낱장·흉상·전신을 안내한다. `make_villager.face`도 같은 스키마를 쓴다.
- `list_resources.portraitMode=face|bust|full`로 모양별 검색·페이지 이동한다. 전체 둘러보기는
  낱장과 공용 기본 표정 초상을 섞어 보여 주고 중복 id를 제거한다.
- `list_npc_graphics.portraitOptions`는 검토된 짝 얼굴과 **같은 표정 세트**의 큰 초상만 알려 준다.
  맞는 큰 초상이 없는 걷기 그림에는 임의로 비슷한 초상을 추천하지 않는다.
- 기존 주민에 `make_villager({mapId,id,name,home,face})`로 대사 없이 초상을 주면 첫 초상을 갱신하고 대사·조건·퀘스트 분기를 보존한다.
  페이지별 실제 걷기 그림과 번들 얼굴의 짝 검사는 유지한다.
- 조수 지침은 초상을 선택하고 저수준 대사 앞에 실제 `changeFace`를 넣도록 안내한다.
  `eventResourceCatalog`의 공용 흉상·전신 예시도 프롬프트 맨 앞에 둔다.
- 표시 모드의 공통 소유자는 `project/facePresentation.ts`다. 검색·편집기 미리보기·플레이어가
  같은 resource id를 얼굴/흉상/전신으로 해석한다. 명시한 `presentation`이 우선한다.

`set_project_settings.fonts`는 공통 ui/pixel/mono 글꼴을 지정한 역할만 갱신한다.
도구 스키마는 string과 허용 ID 설명을 사용한다. 빈 문자열을 enum에 넣으면 Gemini가
도구를 사용하기 전 요청 전체를 HTTP 400으로 거부한다(2026-10-05 실제 팀 조수 실행).
실행 경계의 역할별 ID 검사와 빈 문자열 초기화는 그대로 유지한다.
역할에 맞지 않는 글꼴은 거부하고 빈 문자열은 기본값으로 되돌린다. 개별 `dialogue.font`와
`battle.look.font`가 우선하며 `get_project_summary.data.appearance`에서 현재 설정을 읽는다.
대화창 `joseon`은 한지색·각진 나무틀·먹색 픽셀 글씨·주홍 선택 표시를 함께 쓴다.
내보낸 플레이어도 저장된 공통 글꼴을 문서 루트에 적용한다.

회귀 계약은 `test/dialoguePortraitDiscovery.test.ts`. 이 세션은 AGENTS에 따라 Vitest/전체 게이트를
실행하지 않았다. 직접 도구 실행·JSON 재로드·출하 플레이어의 브라우저 근거는
`docs/experiments/dialogue-portraits-20261004/`에 기록한다. 실제 모델이 항상 적절한 초상을 고른다는 보장은 아니다.

## 버들항 공용 접지·잔디 꾸밈 (2026-10-04)

`dress_beodeul_ground({mapId,style?:"natural"|"living",seed?})`: 원래 밝은 잔디·집·나무·문·길은 유지하고 공용 덧그림을 2/4층에 놓는다.
source 737의 빈 잔디와 검증된 집/나무만 대상. 이벤트·전이 착지·시작점·문 앞을 보호하고, 통/장작은 기존 출입 경로를 끊으면 취소한다.
기초 벽 줄 ★는 기존 벽의 통행을 보존한다. 반복 호출은 중복하지 않는다. 다른 잔디색이나 집 모양에 강제하지 않는다.
`tools/beodeulGroundTools.ts`, `defaults/beodeulGround.ts`, `tiledata/beodeul-ground/`가 소유한다.
`lay_beodeul_grass({mapId,kind,area?,mix?,seed?})`(2026-11-14): 풀밭(737)의 2층에 풀 결(우거진 풀·옅은 결·풀 포기·들꽃·토끼풀·잔돌 덩이, 또는 게임의 섞음 전체)을 깔거나 걷는다. 1층·통행 그대로. `tools/beodeulGrassGrain.ts` — `openwiki/beodeul-city.md` 「풀 결」.
채팅/Pi 공통 안내 `promptPolicies.ts`; 마을 생성기는 잔디 테마 완성 뒤 같은 함수를 부르고 재시공 시 이전 이 팩 덧그림만 제거한다.
실제 조수 읽기→배치→SQLite 저장·재로드→게임 왕복 근거: `verify-shots/beodeul-ground/README.md`.

후속 나무 보정: 3×3 수관의 마지막 줄 가운데에 `bdg-tree-neck`(source 41)을 ★로 겹쳐 밑동과 잇는다.
이미 꾸민 맵에서도 빠진 밑동·연결만 보충한다. 원래 수관과 기존 3×4 줄기 그림은 보존한다.

### 집 3~5채 작은 잔디 마을

2026-10-22 부터 `author_beodeul_town({houseCount})` 는 theme 마을의 살림집 상한이다(크기 생략 시 40×32 안팎, theme·form·terrain·`roofs` 와 함께).
옛 고정 배치 40×30(별채 박공 h101_0·이층 h104_0·돌벽 h112_0·ㄱ자 h109_1·낮은 집 h107_0, 집 좌표 고정)은 `church:true` 일 때만 —
모든 「작은 마을」이 같은 그림이 되던 원인이었다. 자세한 내용은 `openwiki/beodeul-city.md` 「마을마다 다르게」.
mapId 생략은 새 맵, 지정은 기존 맵 전체 재시공이다. 기존 마을을 꾸미기만 할 때는 `dress_beodeul_ground`를 쓴다.
작은 잔디 모드에는 기후 theme을 생략한다. 포구·사막·눈·늪은 기존 theme 생성기를 사용한다.
소유 파일 `tools/beodeulSmallVillage.ts`; 반환 `housePlacements`, `doors`, `start`를 실제 통행으로 확인한다.
외장 도구이므로 실내·문 이벤트는 별도로 저작한다. 공용 용도 `beodeul-ground-dressing`의 집 사전/전체 네 층 예시/그림을 먼저 읽는다.
실제 조수 생성·원래 나무 보정·SQLite 재로드·5채 문 앞 도보 확인: `verify-shots/beodeul-small-village/README.md`.

## 버들항 원본 유지 일광 보정 (2026-10-04)

`harmonize_beodeul_daylight({mapId})`는 같은 맵의 집·나무·기초/소품·이벤트를 보존하며 왼쪽 위 일광의 짧은 땅 그림자/접촉, 낮춘 연석, 집/나무 곁 큰 저대비 잔디/흙 변화를 적용한다. 원본 전체 키트 배열을 대조하며 기존 2층 그림과 높이는 건너뛴다. 길의 형태/통행과 오토타일 연결은 유지한다. source beodeul_ground 304칸, 기존 112칸 불변, translateTiles 이식.
작은 houseCount 마을은 시공 마지막에 적용한다. 조수의 읽기 선행 대상은 beodeul-ground-dressing의 DAYLIGHT/전체 사전/실제 픽셀이다. 소유 tools/beodeulLightTools.ts, source 하네스 node/lightground.py. 정본/전후 화면은 verify-shots/beodeul-light-ground.

## 버들항 기존 집 외장 보정 (2026-10-04)

`refine_beodeul_village({mapId,church?:boolean})`는 정확한 원본 h101_0/h104_0/h112_0/h109_1/h107_0 또는 이전 공용 보정 키트의 외장만
공용 원본 보존 민가로 국소 보정한다. 측면은 필수가 아니며 기존 지붕·윤곽·도트 질감을 다시 그리지 않는다. 좌표와 앞길은 유지하고 각 집에 문 1개·벽 재질/색 콘셉트 1개·개별 창문·원본 대응 접지 기초를 준다.
기존 출입 이벤트가 달린 집이나 새 지붕 자리의 기존 물체는 보호하며 거부한다.
church:true는 빈 오른쪽 띠에 석조 교회/마당을 추가하고 필요하면 폭 54칸까지 넓힌다. 기존 4층을 resize_map으로 옮긴다.
교회 문 앞 길은 첨탑 벽을 돌아 마당에 연결된다. 새 실내/이벤트는 저작하지 않는다.
등록은 toolRegistry/참고문서 쓰기 계약, 안내는 채팅/Pi 공통 promptPolicies다.

source `defaults/beodeulArchitecture.ts`, `beodeulArchitectureTools.ts`; `author_beodeul_town`의 houseCount 모드도 새 민가를 쓴다.
`look_at_houses`는 버들항에서 실제 source/graft/전체 키트 그림 배열로 민가와 교회를 집계한다.
생성 하네스는 `beodeul-architecture`, 원본 지붕 윗면을 유지하며 측면은 필수가 아니다. 원본/보정본/변경 픽셀을 검수한다.
기존 native 5채의 빠진 기초 보충, 새/기존 공용 자료 등록, 정본과 화면 근거는 `verify-shots/beodeul-building-refinement/README.md`.

## 버들항 공용 문 열림 적용 (2026-10-04)

`apply_beodeul_door_animation({mapId,eventId,frameMs?})`는 이미 연결된 `playerTouch` 출입 이벤트에
공용 문 8단계를 적용한다. 원본 그림 5743/2333을 쓰는 살림집 `bd-house-h101_0` 전용이며
도구는 문 앞 이벤트 위 2칸을 그림 상단으로 추론한다. 다른 문 모양·조건 페이지·다중 transfer는 거부한다.

- 소유 파일: `tools/beodeulDoorTools.ts`, 레지스트리 `toolRegistry.ts`, 조수 안내 `piAgent/systemPrompt.ts`.
- `translateTiles`로 16칸을 현 타일셋에 이식하고 재사용한다. 맵 전체 칩셋을 바꾸지 않는다.
- 입장: 열기 1→7(기본 100ms) → 복원 스위치 → 원래 transfer. 실내의 조건부 auto 이벤트가 야외 문을 닫힘으로 복원한다.
- 귀환 짝이 유일하면 목적 맵 문을 열린 상태로 놓고 닫기 스위치 → transfer. 야외의 조건부 auto 이벤트가 닫기 6→0을 실행한다.
- 일반 맵 이벤트는 transfer에서 종료되므로 뒤에 복원 명령을 붙이지 않는다. 보조 auto 이벤트는 먼저 자기 스위치를 내려 반복 실행을 막는다.
- 원래 대사/명령을 유지하고 반복 적용 시 중복 명령·이식을 만들지 않는다.
- 출처/공용 정의/참고문서: `tiledata/beodeul-door/README.md`, `defaults/beodeulDoor.ts`.
- SQLite 저장·재로드 근거: `verify-shots/beodeul-door/applied/canonical-proof.json`.
  실제 플레이 검사는 같은 폴더의 `runtime/SUMMARY.md`를 먼저 읽는다.

## FF6 마석 성장 도구 — upsert_equipment_slot · apGrants · levelUpBonus (2026-10-15)

- `upsert_equipment_slot` — 장비 부위(유물 2칸·마석 칸). `slots:[{id,label,equipsAs?}]` 순서대로 만들고(equipsAs 가 가리키는 부위를 앞에), `removeIds` 는 쓰는 칸을 거절한다. 모르는 키·기본 5칸의 equipsAs·없는 equipsAs 는 오류로 거절. `upsert_equipment` 가 모르는 slot 이면 「먼저 upsert_equipment_slot」을 안내한다(예전: `Unknown equipment slot: relic` 만).
- `upsert_equipment` 신규 필드: `apGrants [{skillId,ap}]`(없는 스킬은 거절 → upsert_skill 안내)·`apRate`·`levelUpBonus`. AP 를 줄 적이 하나도 없으면 경고(`upsert_enemy.rewards.ap`). `upsert_skill.oncePerBattle` 은 소환용.
- 능력 색인 레시피 `esper-growth`, 라벨 「장비 부위 수정」. 설명·규칙: `openwiki/runtime-battle.md` 「FF6 마석 성장」.

## FF6 전투 특수 효과 — 스케치 · 폭주 · 대열 섞기 · 강제 교대 · 좀비 · 트랜스 (2026-10-15)

- `upsert_skill.effect.kind` 에 `sketch`·`rage`(+`enemyIds`)·`shuffleParty`·`forceSwitch` 가 늘었다. 모르는 키는 거절(허용 필드 목록을 알려 준다). `rage.enemyIds` 에 없는 적 id 는 거절하고 `upsert_enemy` 를 안내한다.
  경고: 폭주에 scope 가 self 가 아님 / `state_rage` 상태가 프로젝트에 없음, 스케치에 scope 가 enemy 가 아님, 대열 섞기·강제 교대가 self 범위(적이 플레이어 파티를 흔드는 기술이라는 안내).
- `upsert_state.runtimeEffects` 에 `invertHealing`(좀비), `grantSkillIds`(트랜스·변신이 주는 기술, 없는 기술은 거절 → `upsert_skill` 안내), `forcedAction: "rage"`(폭주)가 늘었다.
- 능력 색인 레시피 `ff6-battle-effects`(스케치·폭주·교대·좀비·트랜스·블리츠·검기·룬 한 장 요약). 새 도구는 없다 — 라벨·활동 서술은 기존 `upsert_skill`/`upsert_state` 를 그대로 쓴다.
- 규칙·파일: `openwiki/runtime-battle.md` 「FF6 전투 특수 효과」, `openwiki/state-system.md`.

## 조수 스킬 저작 — 기믹·연출 빌리기 (2026-09-30)

- `upsert_skill`(`dbTools.ts`) 는 `hpCostPercent`·`drainPercent`·`retroChoreographyId` 도 받는다. 없는 연출 id 는 `nearbyRetroChoreographies` 후보와 함께 거부한다.
- 읽기 도구 `list_retro_choreographies`(`tools/retroChoreographyTools.ts`): motion·속성·앵커·계열·낱말로 계약 연출을 찾는다(편집기 선택기와 같은 색인).
- 연출 조립 도구(`tools/retroChoreographyTools.ts`, 2026-09-30): `upsert_choreography`(프로젝트 레코드 추가·수정, 층 배열은 자유 키 객체 금지 — Gemini 400)·`duplicate_choreography`(계약/레코드를 `chor_` 사본으로 복제, 반환 `data` 가 레코드 자체)·`list_fx_sheets`(이펙트 시트 이름·프레임 폭)·`list_retro_choreographies`(이제 프로젝트 레코드도 함께). 스킬에는 `upsert_skill.retroChoreographyId:"chor_..."` 로 붙인다. 지침 「연출 조립」 절은 `retroSkillMechanics.ts` 의 같은 가이드 문자열. 증거: `verify-shots/retro-choreo-a1/`.
- B 손잡이: `upsert_choreography` 는 `speed`(0.5~2)·`weight`·`tint`(#rrggbb)·`screen`({shake,flash,dim,cutIn}, `{}` 면 제거)·`tags` 와 층 `tint`·`se` 를 받는다. `upsert_skill` 은 연출을 안 붙인 스킬에 자동 추천(`recommendRetroChoreography`) 결과를 노트로 돌려주고, `upsert_state` 는 `battleAura`(프리셋 8종 id)를 검증해 받는다.
- 연출 미리보기 도구 `preview_choreography`(`tools/retroChoreographyTools.ts`, A2): 연출 id 하나를 받아 층별 프레임 스트립을 한 장 그림(`src/assets/retroChoreographyPreviewImage.ts`, 700×224 수준 스티치)으로 만든다. 그림은 도구 이름으로 결과에 붙는다 — `src/ai/piAgent/toolAdapter.ts` 와 `src/ai/assistantSession.ts` 두 곳에 같은 분기가 있으니 도구를 더하면 둘 다 본다. 조립(`upsert_choreography`) 뒤 시트가 맞는지 눈으로 보는 용도. 증거: `verify-shots/retro-choreo-a2/e-preview-choreography-0.png`.
- pixelfx 코드 효과 도구(2026-10-31, `src/editor/tools/pixelFxTools.ts`): `list_pixel_fx`(낱말·분류·loopOnly) → `preview_pixel_fx`(시간순 8칸 그림, `src/pixelfx/previewSheet.ts`, 두 이미지 배선 `toolAdapter.ts`·`assistantSession.ts`) → `attach_pixel_fx`(기술·아이템·직업 공격, `target:"animation"` 은 `showAnimation` 용 id 만) · `set_event_pixel_fx`(이벤트 페이지 상시 효과) · `place_pixel_fx`(빈 칸에 효과만 있는 투명 이벤트 `ev_pfx_x_y`). 인자는 고정 키, 색은 `color` 한 색 또는 `palette`, 없는 id 는 가까운 효과를 붙여 거절한다. 능력 색인 `pixel-fx`. 계약은 `openwiki/pixelfx-effects.md`.
- 읽기 도구 `read_directing_guide`(2026-10-02): 컷신 연출 레시피의 정본은 `src/editor/tools/directingGuideTools.ts` 의 `DIRECTING_GUIDE` 하나다(놀람·폭발·지진·기절·유령·순간이동·마법·회상·수중·빛기둥 장면을 어떤 비트로 겹치는지, 오래 남는 효과를 되돌리는 법, 컷신 밖 명령 id). `script_cutscene` 설명과 능력 색인 `cutscene-directing`, 컨텍스트 「고수준 툴 우선」 줄이 이 도구를 가리킨다. `CUTSCENE_BEAT_SCHEMA` 는 비트가 실제로 읽는 칸을 **전부** 선언한다 — 미선언 칸은 Gemini 가 보내지 않는다(2026-10-02 전: `shake.intensity`·`flash.color`·`picture.resourceId`·`parallel.beats` 가 빠져 있었다). parallel 안쪽은 순환 $ref 대신 한 단계만 같은 모양으로 펼친다. 같은 지침의 「전투 연출」 절(2026-10-02)이 적 쓰러짐(collapseEffect)·전투 배경 겹(backdropLayers)·상태 오라(battleAura)·이펙트 겹치기·화면 필터(displayFilter)를 안내하고, 능력 색인 `battle-presentation` 이 그 도구 칸을 묶는다(openwiki/runtime-battle.md).
- 읽기 도구 `read_retro_skill_guide`: 지침의 정본은 `src/assets/retroSkillMechanics.ts` 의 `RETRO_SKILL_DESIGN_GUIDE` **하나**이고 묶음 작성자와 조수가 같은 문자열을 읽는다(기믹 어휘·`upsert_skill` 필드 대응·새 스킬이 연출을 빌리는 절차·크로노 트리거/FF 풍 예시). 지침을 고칠 땐 이 파일만 고친다.
- 흐름 증거(모델 없이 도구 레지스트리만): `scripts/qa/runtime/retro-assistant-build-project.mts` — 새 직업 「화염 검투사」 + 상태 + 스킬 8개를 만들고 `retro2003-skills-gif.mjs --set custom` 으로 8/8 재생을 확인.

## 실내 설계는 검토된 실내 프리셋을 함께 본다 (2026-09-28)

사용자 지적: "AI 가 실내를 놓을 때 '버드나무 여관' 같은 미리 만들어진 프리셋을 전혀 참고하지 않는다". 실측이 맞았다.
실내 요청의 경로(`get_concept_facility` → `place_concept(plan)`)는 개념 꾸러미 템플릿·물건 어휘만 돌려줬고,
편집기 「장소」 탭의 검토 장소(`reviewedPlaceIndex` 중 태그 `공간형태:건물 내부` 36곳 — 버드나무 여관 3층, 어부의 집 등)는
`list_spatial_designs` 의 `data.shared` 에만 있었다. 실내 경로는 그 도구를 부르지 않으므로 모델은 프리셋을 한 번도 보지 못했다.

- `src/editor/tools/interiorPresetExamples.ts` — 요청어로 프리셋을 고른다(이름 일치 > `용도:` 태그(여관→숙박, 집·민가→주거·주택 등) > 이름 낱말).
  최대 3곳, 층마다 크기·출입구(포트)·재료·가구(그 칩셋의 타일 그룹이 전부 깔린 것, 여러 개면 `×N`)를 뽑는다.
  좌표 배열이나 자동 배치는 없다. 맞는 게 없으면 `presetCatalog` 에 이름만 준다.
- `get_concept_facility` 는 모든 분기(템플릿·sources·canonical)에서 `presetHint`/`presetExamples` 를 **data 맨 앞**에 싣는다.
  Pi 는 도구 data 를 12,000자에서 자르는데 여관 응답은 약 24,000자라, 뒤에 두면 잘려서 다시 안 보인다.
- 첫 예시의 층별 미리보기 PNG(`public/assets/reviewed-places/<id>.png`, 호스트 공용 장소는 `previews` 의 data URL)를
  Pi(`toolAdapter`)와 채팅 세션(`assistantSession` roundImages)이 모델 입력 이미지로 붙인다.
- 프리셋을 그대로 원하면 `import_region_reference({id:'reviewed:<id>'})`(`use` 필드). 새 설계를 복사로 대신하지 않는 기존 계약은 그대로다.

회귀: `test/interiorPresetExamples.test.ts`. 실제 모델이 프리셋을 보고 규모·밀도를 바꾸는지는 아직 관찰하지 않았다.

## 마을 시공도 완성 마을 사례를 본다 (2026-09-28)

같은 날 후속 지적: "마을도 미리 만들어진 프리셋을 거의 참고 안 하는 것 같다". 빈 새 프로젝트 실측:

- 데이터베이스 마을 설계서(`villagePresets`) 0개, 기본 설계서 없음 → `presetId` 경로는 비어 있다.
- 완성 마을 사례(`REGION_REFERENCES`+`PLACE_REFERENCES`+공유 중 정착지) 약 70곳은 옛 세션의 `buildSystemPrompt`
  (`regionReferenceContext`, 예산 밖 고정분)에만 있었고, Pi 시스템 프롬프트(3,827자)·의도 노트·`author_village` 결과에는 0곳이었다.
- 마을 계약(`resolveVillageContract`)은 코드 기본값(12채·강변촌)을 먼저 굳히고 `author_village` 외 쓰기를 막는다.
  「숲마을」「바닷가 어촌」「절벽 위 폭포 마을」 셋 다 88×56·집 12채·강변촌으로 같은 마을이 됐다.

변경:

- `src/ai/villageReferenceExamples.ts` — 요청 낱말(바다·포구·절벽·폭포·성곽·기후 …)을 사례 **이름과 앞 두 규칙**에서 찾는다.
  뒤쪽 규칙은 공용 문서 제목을 되풀이해 모든 사례가 같은 점수가 되므로 보지 않는다. 기후 사례는 기후를 말할 때만.
- Pi 의도 노트(`buildPiIntentNote`, `requestText`)에 `[참고 마을]` 세 곳을 붙인다.
- 마을 계약은 설계서가 없으면 첫 사례에서 사용자가 말하지 않은 **집 수·크기·배치**를 가져온다(`referenceId` 기록).
  배치 후보(호수→theme 호숫가, 바다→theme 포구, 교회·광장→green+hills, 절벽→cluster+hills, 강→river)를 **dryRun 으로 실제
  시공해 보고** 처음 성공한 것을 seed 7 과 함께 계약에 묶는다. 이유(시드 6개 실측): 같은 배치라도 크기·시드·theme 조합에 따라
  8채 중 4~7채만 지어 실패한다(절벽+theme 은 6/6 실패, 절벽 단독은 6/6 성공; 환산기 기본 크기 54×28 은 대부분 실패).
  빈 기존 맵은 새 target 필드 `minSize`(bounds 생략 전용, 넓히기만)로 사례 크기까지 넓힌다. 이미 내용이 있는 맵,
  사용자가 배치·테마를 말한 요청, 선택 영역 요청은 후보를 쓰지 않는다. 비용은 후보당 시공 1회(약 3.5초), 보통 한 번.
  요청에 강·폭포가 있으면 강을 언덕보다 먼저 둔다(시공기는 강과 언덕을 같이 못 깐다 — 언덕만 깔면 물 없는 둔덕 마을이 됐다).
  결과(빈 맵): 숲마을 78×44 강변 8채 · 바닷가 어촌 71×52 포구 8채 · 절벽 위 폭포 78×65 강변 8채 · 언덕 교회 57×54 광장+언덕 7채 ·
  호숫가 64×60 호수 13채 — 예전엔 다섯 다 88×56·12채 강변촌이었다. 사례 지형(폭포·2단 절벽·교회 건물)은 시공기에 없어 재현하지 못한다.
- `author_village` 는 결과 `data.referenceVillages` 와 요약 한 줄(사례 크기·집 수 대 지은 마을)을 돌려준다. 선택 인자
  `referenceId` 는 비교 대상만 정하고 파서·시공기에 가지 않는다. 계약 프롬프트(`piAgentRuntime`)가 그 id 를 넘기라고 한다.
- 첫 사례 그림은 Pi·채팅 어댑터가 모델 입력에 붙인다. 원본(976~2400px·0.3~1.4MB) 대신 긴 변 640px·64색 사본
  `public/assets/village-reference-previews/`(57장·4.5MB)을 쓴다 — 헤드리스 Pi 는 캔버스가 없어 실행 중에 못 줄인다.
  재생성: `node_modules/.bin/vite-node --script scripts/content/prepare-village-reference-previews.mjs`. 사본이 없는 사례(호스트 공유 전용)는 그림을 붙이지 않는다.

회귀: `test/villageReferenceExamples.test.ts`. 실제 모델 실행으로 결과가 사례에 가까워지는지는 아직 보지 않았다.

## 배치 매칭은 대체하지 않고 거절한다 (2026-09-27 전수 조사)

「고대 진실의 제단」이 보석 그림으로 저장된 일을 계기로 물건·NPC·타일 배치의 이름→그림 해석을 전수 조사했다. 같은 결함이 네 단계(캐릭터 그림 검색·재료 라벨→타일·조립 물건·자동 생성기)에 있었다. 공통 원인은 이름에 맞는 그림이 없거나 애매할 때 다른 그림으로 대체하고 경고만 남긴 것이다. 조수는 경고를 읽지 않는다.

- **캐릭터 그림(`charsetQuery.ts`, `eventCompile.resolveGraphicQuery`)**: 여러 낱말 질의는 낱말마다 그 칸에 맞아야 한다(「고양이 석상」≠ 고양이). 한 글자 질의는 부분 일치를 주지 않는다(「용」≠ 청년 용사). 라벨과 같은 칸은 의도 필터보다 먼저 답이 되고, 중복 회피가 라벨 일치 칸을 밀어내지 않는다(「왕」≠ 여왕). 못 찾으면 주민 그림으로 대체하지 않고 `graphic-not-found` 로 거절한다(2026-09-18 대체 정책 철회). textureKey 자리의 라벨은 칸까지 해석한다. `graphic.transparent` 는 값이 `true` 일 때만 투명이다(2026-10-31) — 다른 이벤트의 페이지 graphic(`{sprite:{id}, direction, pattern, transparent:false}`)을 베껴 넣으면 키만 보고 투명이 되어 `author_mystery_case` 용의자·지목 NPC 가 모두 보이지 않았다(해원 사건 1). 그 모양은 이제 `sprite.id` 를 칩으로, `pattern` 에서 칸을, `direction` 을 그대로 읽는다. `upsert_actor` 가 걷기 그림(`characterResourceId`·`characterIndex`)만 바꾸면 전투 시트도 따라간다(2026-10-31, `reconcileActorBattler`): 지금 시트가 다른 칩의 짝(`charset-battler-actor1-0` 등 기본 주인공이 물려받은 검사)이면 새 칩의 짝 시트로, 짝이 없으면 지워 걷기 칩 한 칸으로 세운다. `battleCharacterResourceId` 를 같이 보내거나 칩 짝이 아닌 시트(직업·스토어)면 두고, 경고로 알린다.
- **조사 이벤트(`investigationTools`, `upsert_event`)**: graphic 생략 시 보석 표식(object2#6)을 붙이던 규칙을 뺐다. 투명 + 「바닥에서 보이지 않는다」 경고. 그림은 그 칸의 물건 타일로 낸다.
- **재료 라벨(`tileVocabulary.resolveMaterialByLabel`)**: 질의가 라벨로 **시작**하는 경우(뒤 조건을 버림)는 약매칭 60, 역할 가산점은 강매칭(70↑)에만. 물건 동의어는 질의 전체가 그 낱말일 때만 넓힌다. 「황금 나무 상자」「우편함 없는 제단」은 자동 시공되지 않고 후보를 받는다.
- **타일 검색(`resourceSearch.bundledTileSemantics`, `tileMetadataTools.bundledTileLabels`)**: 표 없는 번들 시트에 합본 마을 라벨을 통째로 씌우지 않는다. 파생 시트는 합본 마을과 픽셀이 같은 칸만(`src/assets/combinedTownSharedCells.json`, 파생 시트를 다시 구우면 재생성) 그 라벨을 쓴다. tileMeta 빈 칸 때문에 숲마을·기후·바이옴 17종의 타일 검색이 TypeError 로 죽던 것을 고쳤다. `list_resources(kind:"tile")` 는 mapId/tilesetId 의 타일셋(생략 시 시작 맵)에서 찾는다.
- **고정 그림 도구**: `place_battle_blocker` 는 부대 선두 적 이름으로(맞는 걷기 칩이 없으면 2026-11-11 부터 거절 대신 「검은 두건 괴물」 칩으로 세우고 답에 적는다 — 슬라임·주민으로는 세우지 않는다), `place_storage_chest` 는 이름·템플릿(금고)으로 고른다. `add_companion` 은 그림 없는 액터를 거절한다. `scatter_object` 는 그룹 칸이 합본 마을 번호와 정확히 같을 때만 박힌 모양을 쓴다. `build_castle` 은 기존 맵의 타일셋을 바꾸지 않고 거절한다.
- **그림 대조로 고친 라벨**: 던전 시트 441~443·471~473·27~29 = 촛불 마법진(예전 「황금 새장」·「황금 아치」), 444·445·474·475 = 1×1 계단(하네스 stairs-single), 446·476 = 석주, 447~449·477~479 = 왕좌(447 = 왼쪽 위), 118 = 수정, 117 = 레일, 54~56·84~86 = 레일 고리. 사용자 확정(2026-09-28): 배 444·445 올라가는 계단·474·475 내려가는 계단(475 = 오른쪽으로 내려감), 배 262·289·293·319·322·323·349·410 = 선체 일부, 월드 282 = 큰 바위, 레트로 바깥/집 268·269(+298·299) = 올라가는 계단, 434·435·464(+465) = 성벽 조각, 레트로 월드 444·445 올라가는·474·475 내려가는 계단, 레트로 월드 293 = 판독 보류. 레트로 바깥 350 우체통·359 동굴 입구 하단·382 우물·실내 357 피아노 좌·447 왕좌 왼쪽 위는 원래 라벨이 맞다(감사 에이전트 오판 — 그림 대조만으로 계단을 오르간으로, 보완 작화 칸을 빈칸으로 읽었다). 던전 생성기의 `landmark:"altar"` 는 모든 테마에서 마법진 3×3을 찍고, 자리가 없을 때만 여신상(경고)으로 물러난다.
- 남은 과제(그림 대조가 애매해 코드에 반영하지 않은 칸)와 전체 대조표는 감사 산출물에 있다. 마을 생성기의 꽃 348·우물 382 는 사용자 확정(2026-07-16) 이력이 있어 이번에 바꾸지 않았다.

## 탈것 배치 도구 — place_vehicle (2026-09-26)

- `place_vehicle {vehicle: boat|ship|airship|chocobo|cart|raft, mapId, x, y, characterIndex?}` (2026-10-15: 초코보·광산 수레·뗏목 추가, 모르는 인자 거절) (`src/editor/tools/vehicleTools.ts`, 도메인 event,
  라벨 「탈것 세우기」): `system.vehicles` 에 종류당 한 항목을 쓰고 다시 부르면 옮긴다. characterIndex 는 EasyRPG
  `Vehicles.png` 의 칸이다(기본 boat 0 소형선, ship 1 대형선, airship 2 비행선; 288×256 은 일반 8칸 시트다).
- **걷는 탈것 셋 (2026-10-15, FF6급 감사 #28).** `vehicleCanEnter`(`src/project/vehicles.ts`) 규칙: 뗏목 = 지형 `vehiclePassage.raft` 참(강), 또는 raft 를 적지 않은 boat 참·ship 거짓(호수)·이름표 water. `raft: false` 는 그 호수 폴백을 끄며 불러오기와 `upsert_database_utility` 가 그 false 를 지우지 않는다 — 바다는 못 간다 /
  초코보 = 걸을 수 있는 칸 + `vehiclePassage.chocobo` 참 + 이름표 tree·forest(통행 불가 숲도 지난다), 물·산은 불가, 걸음 두 배 / 광산 수레 = `vehiclePassage.cart` 참 또는 칸 이름에 선로·레일·궤도·rail(가드레일 제외)이 든 칸만, 걸음 두 배.
  그림은 새 도트 없이 기존 칩: 초코보 = Animal 시트 말(칸 5, `vehicleSheet`), 수레 = Vehicles 5(임시 무한궤도 차), 뗏목 = Vehicles 0. 월드맵 키트 지도는 지형 태그(`terrain_world_*`)로 바다 boat·ship / 강 boat·raft / 숲 chocobo 가 이미 붙는다.
  레일 칸이 칩셋에 없으면(버들항) `set_tile_rules` terrainTag 로 `cart` 참인 지형 레코드를 붙인다. 이벤트 편집기 「탈것 위치 설정」·M2 카탈로그 선택지도 여섯 종이다. 시험: `ct-vehicle-walkers`.
- 통행은 이 도구가 아니라 **지형 레코드**(`database.terrains[태그-1].vehiclePassage`)가 정한다. 자리가 그 탈것에 맞지 않으면
  (배: 그 칸 지형이 boat/ship 불허, 비행선: airshipLand 불허) 쓰기는 하되 경고한다.
- 기본 DB 는 이미 태그 3 `terrain_water` 에 boat/ship=true·airshipLand=false, 태그 1·2 에 airshipLand=true 를 준다. 그래서
  기본값은 바꾸지 않았다. 다만 기본 `forest_harmony` 칩셋의 **물 오토타일(0~2·30~32…)은 태그 1** 이고 태그 3 은 6·7·8·36…98
  무리다 — 물을 배가 다니게 하려면 `set_tile_rules` 의 `terrainTag: 3` 을 오토타일 무리 전체에 준다(칠하면 이웃에 맞춰
  무리 안의 다른 번호로 재성형된다). 런타임 계약은 `openwiki/runtime-sessions.md` 「탈것」 절.
- 검증 픽스처: `scripts/qa/runtime/ct-vehicle-fixture.mts` (runTool 만 쓴다).

## 보수·단계 요청 전용 도구 — repair_fence, improve_title_screen (2026-09-26)

사용자 프롬프트 코퍼스에서 도구가 없던 두 문형을 메운다.

- `repair_fence` (`src/editor/tools/fenceRepairTools.ts`, 로직 `village/fenceRepair.ts`): 「담장이 엉망, 새로 만들지 말고 손봐줘」.
  울타리 칸 집합은 그대로 두고 이웃 연결(N/S/E/W)로 조각을 다시 고른다(`canonicalFenceTile`, fences.ts 둘레 세트 정본과 같은 번호).
  이웃 없는 외톨이만 걷는다. 칸을 늘리는 건 `fillGaps:true`(같은 줄 1칸 구멍만, 3칸 게이트 유지)뿐이다.
  합본 마을 호환 칩셋이 아니면 `fence-tileset-mismatch`. 실측: author_village 4채 마을 울타리 116칸을 반은 틀린 조각으로,
  외톨이 3개를 섞어 어긋난 이음 58 → 0, 추가 0칸, 제거 3칸(전부 주입한 외톨이) — `verify-shots/gap-fixes/c2-*`.
  **발견:** 시공기 자체가 남기는 비정본 이음 5개(세로만 있는 모서리 438/378/380, 한쪽 이웃뿐인 가로대 379)도 이 도구가 정규화한다.
- `improve_title_screen` (`src/editor/tools/titleImproveTools.ts`): 「타이틀을 N단계로 개선해줘」. stage 누적 —
  1=intro(riseIn/slideUp)·logoStyle·backgroundFit, 2=particles·타이틀 BGM(스타터 곡이 등록돼 있을 때만), 3=오프닝 프리셋 effects·menuStyle.
  비어 있는 칸만 채우고 유지한 항목을 요약에 적는다. 런타임 증거: `npm run qa:runtime -- --scenario title-improve`
  (`TITLE_STAGE=0|3`), stage 0 은 `title-effects` 부재, stage 3 은 WebGL 효과 레이어 동작.

## 절벽 높이 도구 — read_relief · sculpt_relief · check_relief (2026-09-26)

`src/editor/tools/reliefTools.ts`, 레지스트리에는 `withDomain(RELIEF_TOOLS, "map")`. 왜: 절벽을 타일 번호로 깔면 윗단·몸통·대각선 모서리를 칸마다
골라야 해서 조수가 거의 항상 틀렸다. 높이 칸만 정하면 렌더러가 벽·대각선·가림을 그린다 — 조수는 「어디가 몇 단인가」만 말한다.

| 도구 | 인자 | 동작 |
|---|---|---|
| `read_relief` (읽기) | `mapId` | `data.matrix` 36진수 행렬(한 줄=한 행, 0~9·a=10…e=14) + `data.check` 검사 글. relief 없는 맵은 전부 0 |
| `sculpt_relief` (쓰기) | `mapId`, `ops[]`, `seed?`, `reset?` | ops DSL(`src/project/relief/ops.ts` `RELIEF_OPS_SPEC` — fill·rect·plateau·mountain·ridge·canyon·terraces·rough·smooth)을 **지금 높이 위에** 차례로 적용(`reset:true` 면 0단에서). 모르는 op 은 `warnings`. 결과가 평지면 `relief` 삭제. 경사로(`ramps`)·벽면 장식·양식은 `carryReliefExtras` 로 이어 붙인다(단이 바뀐 칸의 경사로·장식은 버리고, `reset:true` 면 양식만 남긴다). 절벽은 칩셋과 무관하게 렌더러 그림이다(타일 층 불변). 검사 글을 `data.check` 로 돌려준다 |
| `check_relief` (읽기) | `mapId` | 규칙에 깎인 칸·남쪽 땅에 가려진 구역·12칸 이상 일직선 벽 + 고칠 방향 |

- `ops` 가 `{op:string}` 객체 배열이 아니면 `ToolError` `invalid-args`(예시 포함).
- `sculpt_relief` 는 `MAP_ONLY_WRITE_TOOLS`(`applyChangesetToStore.ts`·`editorToolHook.ts`)에 있어 맵 단위 체크포인트를 쓴다. 변경은 맵 속성 변경으로 잡혀 검토 대상이다.
- 타일을 고르지 않으므로 `tilesetReferenceTools` 의 WRITERS/TILE_CHOOSERS, 패널 `MAP_TILE_TOOLS` 에는 넣지 않았다.
- `docs/tool-catalog.md` 는 손으로 세 줄을 넣었다(생성 스크립트가 vitest 를 돌려 실행하지 않음) — 다음 재생성 때 확인.

## 지형 설계·고지 집·실제 통행 조수 연결 (2026-10-04)

`src/editor/tools/terrainTools.ts`는 에디터 아이콘 도크의 기존 계획기를 조수 레지스트리에 연결한다.
새 타일 번호나 별도 집 조립 규칙을 만들지 않는다. `find_tools`로 발견할 수 있다.

| 도구 | 같은 편집기 계획기 | 완료 근거 |
|---|---|---|
| `design_terrain` | `planTerrainFeature` / `planTerrainDesign` | 윤곽·능선·계곡·호수·혼합·군집·잠금. 높이 delta와 점을 사용하며 고지 1·2·3 프리셋 없음 |
| `place_terrain_house` | `planQuickHouse` | `kitId`로 현재 타일셋 원본 외관/크기 유지. `style,width,stories,roofWidth`는 크기 조절용 조립 집. 전체 집터+문 앞의 동일 높이·빈 땅 검사, 생성 kit도 등록 |
| `lay_terrain_road` | `planTerrainFeature(..., "road")` | 절벽 접합에 매끈한 경사로 자동 생성. 쓰기 성공과 실제 도달을 구분하여 reachable/warnings 반환 |
| `place_terrain_ramp` | `planReliefRamp` | 네 방향 자동 판정, 폭 2·4·6칸, 길이는 절벽 단차와 같은 칸 수(폭은 길이에 곱하지 않음), stairs=false |
| `resize_terrain_house_roof` | `planQuickHouseDrag`의 roof 경로 | 기존 버들항 조립 집의 지붕 폭만 수정. 벽·창·문·층수·배치 ID 유지. 원본 고정 외관은 거부 |
| `inspect_terrain` | 실제 relief / 구조 배치 읽기 | 집별 전체 footprint 높이·문 앞, 원본 `houseKits`와 조립 `houseStyles`, 경사로/계단 수, 시야 규칙 |
| `check_terrain_access` | `inspectTerrainRoute` | 실제 canMove/canMoveFootprint로 목적지 **칸 자체** 도달. 몸 크기·이벤트·물·높이·경사 옆벽 반영 |

지형 쓰기 도구는 참고문서 게이트의 WRITERS와 패널 MAP_TILE_TOOLS에 등록한다. 고정 조립기가 실제 타일을 고르므로
TILE_CHOOSERS는 아니다. `design_terrain`/도로/경사로는 맵 체크포인트, 집은 tileset.structureKits도 바꾸므로 프로젝트 체크포인트다.

2026-10-04 재편집 점검: `design_terrain({mapId,editId,width})`와 `lay_terrain_road({mapId,editId,width})`는 생략한 점·높이 delta·시드·수위·평탄화 설정을 기존 feature에서 이어받는다. 새 지형/도로에는 tool/points 또는 points가 필요하다. `inspect_terrain({mapId,includeCatalog:false})`은 집 카탈로그를 빼고 feature options, 잠금 칸, 집 parts의 절대 좌표와 roofResizable을 반환한다. 원본 집 목록은 기본 16개씩 `catalogOffset`/`catalogLimit`으로 읽으며 `catalog.nextOffset`이 null이면 끝이다. 128개를 한 응답에 담으면 Pi 도구 결과의 12,000자 상한에 걸려 뒤쪽 feature ID가 사라지던 문제를 막는다. 자연어 절벽·경사로·고지·지붕 요청에는 읽기→수정→통행/그림 검수 도구 묶음을 함께 노출한다.

`sculpt_relief`는 잠긴 높이 변경과 집 전체/문 앞을 비평탄하게 만드는 변경을 원자적으로 거부한다. 집터 전체와 문 앞을 같은 높이로 옮기는 작업은 허용한다. 일반 contour/ridge/lake/road 계획기는 구조 배치의 전체 사각형을 보호한다. 사각형 밖에 있는 문 앞도 높이·물·소품 변경에서 보호하고 길의 바닥 칠하기는 허용한다. 자동 경사 접합이 문 앞 높이를 바꾸면 계획 전체를 거부한다. 근거·실제 모델 수정/SQLite 재로드: `verify-shots/terrain-ai-edit/SUMMARY.md`.
버들항 지도에 기존 `author_house`의 다른 칩셋 번호를 쓰는 경로는 거부하고 새 집 도구를 안내한다.
`place_terrain_house` 필수 인자는 `mapId,anchor`다. 원본은 `houseKits`에서 고른 `kitId`만 지정하고 width/stories를 생략한다. 명시적 kitId가 없으면 기본 width=7/stories=1의 조립 스타일 경로이며 모르는 kit/style은 거부한다. 시스템 프롬프트는 원본 탑/박공/날개 등 형태를 섞도록 안내하고, 크기·지붕 조절 요청에만 조립 스타일을 사용한다. 버들항 원본 집 목록 128종에는 도시 구역과 세션 생성 집이 포함되지 않는다.
`read_tileset_reference` 이미지의 offset=0은 첫 페이지로 허용한다(엄격한 공급자 스키마가 기본 숫자 0을 채우는 경우).
0이 아닌 이미지 offset은 여전히 거부한다.

조수 그림은 `src/editor/reliefMapView.ts`의 엔진 renderRelief/줄 띠/들림을 browser `toolImageRenderer`와 headless
`scripts/qa-game/render.mts`가 함께 쓴다. 높이만 바뀌어도 mapVisualContent가 변경을 잡는다.
65,536칸을 넘는 relief 그림은 작은 영역 요청을 명시적으로 요구한다. 배경/스크롤 미지원 거부는 유지한다.
실제 모델 생성 전후·SQLite 재로드·출하 플레이어의 세 집 문 앞 실제 이동 근거는
`verify-shots/terrain-assistant-live/SUMMARY.md`와 `scripts/qa/terrain-assistant-live.mts`를 본다.
CLI는 UI 의도 분류 요청을 대신하지 않는다. 에디터 채팅과 출하 플레이어 확인은 별도 capture 스크립트에 있다.
원본 집 3종의 실제 모델 배치·현재 칩셋 바닥 접합·네 방향 경사로의 키/마우스 왕복 근거는 `verify-shots/terrain-seams/SUMMARY.md`에 있다. 조수 그림도 `reliefGroundSurface`로 같은 원본 바닥 투영을 사용한다.

## 조수 쓰기 도구의 네 층 — 1~4층·그림자 (MZ식 4층, 2026-09-25)

조수가 2층(바닥 장식)·4층(물체 위 물체)·그림자를 쓴다. 층 번호와 맵 칸 이름의 대응은 `src/project/mapLayers.ts` 가 정본이고,
층을 칠하는 본 도구(paint_tiles·stamp_layer_block) 설명은 `mapHelpers.FOUR_LAYER_GUIDANCE` 한 문장을,
층을 고르기만 하거나 층 설명이 곁가지인 도구(tile_erase·paint_shadow·fill_region·show_map_region)는 같은 뜻의 짧은
`FOUR_LAYER_GUIDANCE_SHORT` 를 쓴다 — 도구 설명은 MZ 가 아닌 프로젝트에도 매번 실리므로 긴 문장은 두 곳에만 둔다
(fill_region 은 「1층을 칠하면 그 칸의 2층 장식을 비운다」를 따로 말한다).
**1층 칠하기 규칙은 하나다:** 1층을 쓰면 그 칸 2층이 지워진다(paint_tiles·fill_region·stamp_layer_block·paint_road 흙길·마을 길
모두). paint_tiles 1층만 옛 동작대로 `setLower` 로 3·4층·그림자까지 비운다 — 안내 문장에 그대로 적혀 있다.
계획: `docs/superpowers/plans/2026-09-25-mz-layers-assistant.md` Task 2·3.

| 도구 | 층 인자 | 계약 |
|---|---|---|
| `paint_tiles` | `layer: "lower"\|"upper"\|"1"\|"2"\|"3"\|"4"` (lower=1, upper=3) | 홈 레이어 라우팅은 1/3층 요청에만 — 2·4층은 명시 선택 그대로. 2·4층은 클러스터 동반 규칙 없이 칸 그대로. `fill` 은 1·2층만 — 2층 fill 은 (1층, 2층) 쌍이 시작 칸과 같은 칸으로만 번진다(빈 2층이 맵 전체로 새지 않게). 3층을 -1 로 비우면 그 칸 4층도 비운다. 통행 경고는 어느 층을 칠해도 낸다. 1층 칠하기는 `setLower` 라 그 칸 2·3·4층·그림자를 비운다. 결과 `data.effectiveLayer` 는 `"1".."4"`(옛 영수증 `"lower"/"upper"` 는 `proposalCompleteness` 가 계속 읽는다). |
| `fill_region` | 같은 enum, 기본 1 | 2층에 채우면 1층은 그대로. 1층 채우기는 그 칸 2층을 비우고, `clearUpper` 는 3·4층을 함께 비운다. |
| `stamp_layer_block` (새) | `layers: {"1"?,"2"?,"3"?,"4"?,shadow?}` 행 배열 | -1 = 건드리지 않음, -2 = 그 층에서 비움. 범위 밖 번호·맵 밖 쓰기 칸이 하나라도 있으면 **아무것도 쓰지 않는다**(맵 밖 -1 칸은 괜찮다). 1층 칸은 그 칸 2층을 비우되 같은 블록의 2층 값이 이긴다. 3·4층은 준 칸만. `reshape:false` 면 1·2층 자동타일을 재성형하지 않는다(참고 예제 번호 그대로). 요약·`data.cells` 에 층별 칸 수. 기존 내용 보호 영역은 1~4층 격자에서 실제로 쓰는 칸(≠ -1)만 — `shadow` 격자는 세지 않는다(`buildSpec.layerBlockRegions`; 그림자만 찍는 블록은 보호할 칸 없음, paint_shadow 와 같다). |
| `paint_shadow` (새) | `cells[{x,y,quarters?,bits?}]`, `mode: set\|add\|clear` | bit0 좌상·bit1 우상·bit2 좌하·bit3 우하. 맵 밖 칸이 섞이면 아무것도 쓰지 않는다. `clear` 에서 quarters/bits 를 빼면 그 칸 그림자 전부. |
| `tile_erase` | `both\|all\|lower\|upper\|1\|2\|3\|4\|shadow` (1=lower, 3=upper) | both=all=칸 전체(1층 바닥 복원 + 2·3·4층·그림자). lower=1층 복원 + 2층, upper=3·4층, 2/4/shadow=그 층만. `kind:"market"` 은 both/lower/upper 만. |
| `clear_region` / `clear_map` | (그대로) | lower 쪽은 2층·그림자, upper 쪽은 4층까지 비운다. |
| `mirror_region` | (그대로) | 선택 층도 옮기고 그림자 사분면을 축에 맞춰 뒤집는다(좌우 tl↔tr·bl↔br). |
| `copy_map_region` | `layers: all\|lower\|upper` | all = 1~4층·그림자, lower = 1·2층, upper = 3·4층. 보호 칸 되돌리기도 다섯 값을 되돌린다. |
| `move_region` | `layers: all\|lower\|upper` + `fill: grass\|empty` | 잘라내기+붙여넣기. **옮기는 층과 비우는 층이 같다** — `layers:"upper"` 면 계단만 옮기고 1·2층·그림자는 보존한다. 같은 맵에서 겹치면 목적지에 쓴 칸은 비우지 않는다(전부 비우면 방금 옮긴 내용이 지워진다). 원본 비우기도 통행 보장 칸(시작 위치·transfer 목적지)의 두 번째 기록자라 목적지와 같은 스킵·되돌림 정책을 탄다. `withEvents` 는 id 를 보존해 **이동**(복제 아님)하고 같은 맵만 허용, 끄면 남은 이벤트를 경고로 알린다. |

- **오토타일 재성형은 칠한 층 배열에서, 바닥 층(1·2층)에서만** 한다(`autotileEngine.autotileLayerView(map, layer)`).
  2층 풀 장식은 2층 이웃 기준으로 가장자리가 잡히고 1층은 안 바뀐다. 1층을 칠한 칸은 2층도 비웠으므로 둘레 2층 장식도 다시 잡는다.
  3·4층은 적은 번호 그대로 둔다 — 옛 `upper` 칠하기와 같다(수관 같은 상위 그룹을 모델이 고른 칸째 보존).
- **오토타일 재성형은 붓과 한 규칙 (2026-11-07):** 조수의 길 깔기·재료 칠하기(`constructionTools.ts`), `polish_terrain`(`terrainPolish.ts`),
  공간 지형 컴파일(`compileTerrain.ts`·`geographyTerrain.ts`)은 `rmTypeExpander.resolveAutotile` 을, 붓·채우기·지형 붓은
  `autotileEngine.shapeAutotileGroupAround` 를 쓴다. 둘은 칸마다 **같은 규칙**으로 고른다 — 그룹의 `neighborhood`, 맵 밖 연결
  `edgeConnects || outsideConnects`, 칸 위치 위상 `phaseVariants`(x,y 를 넘긴다), 꽉 찬 칸의 깊이 변형 `interiorVariants` 보존.
  이전 `resolveAutotile` 은 8방 고정·`outsideConnects` 만·좌표 없음·깊이 보호 없음이라, 기본 프로젝트 370그룹 중 136그룹(타일셋 21개)에서
  조수가 깔 지형이 붓과 달랐다 — 맵 가장자리에 없어야 할 테두리 액자, 버들항 자갈·판석 마당·용암의 2×2 몸통 대신 한 칸 반복,
  다듬기 뒤 emerald_monster 깊이 음영 사라짐. 회귀: `test/rmTypeExpanderV3.test.ts` 의 붓=AI 비교 세 케이스.
  전수 비교 도구는 `scripts/autotile-audit/probe-ai-vs-brush.mts`(수정 후 남는 차이는 나무 composer 그룹 둘뿐 — 아래).
  **나무 composer 는 여기서 돌리지 않는다:** jp `jp-forest4-*` 숲 바닥을 붓으로 칠하면 엔진이 2~4층 나무와 그 그늘 바닥 칸을
  다시 짜지만, `resolveAutotile` 은 1층 칸 고르기만 한다. 다듬기는 상층을 안 건드리는 계약이고, jp 지역 시공은 집·소품을 다 찍은 뒤 나무를
  세운다(`jpRegionTool`). 숲은 `paint_jp_forest`(forestPainter) 로 칠한다.
- **전수 감사 하네스:** `npx vite-node --script scripts/autotile-audit/audit.mts -- <out>/audit.json <out>` 가 기본 프로젝트의 모든 오토타일 그룹을
  실제 엔진으로 10모양 칠하고 실제 렌더러(`mapTileDrawCore.drawMapTileLayer`)로 아틀라스에서 PNG 를 그린다. 보고서는
  `node scripts/autotile-audit/report.mjs <before> <html> [--after <dir>] [--aivb-before f] [--aivb-png dir]`. 분류 예외(나무 composer, 「가장자리를
  그리지 않는다」 문서화 평면, 366 저장 계약, 쿼터 합성 렌더, 16모양 그림의 안쪽 모서리 없음)는 코드에 이유와 함께 있다.
- **옛 맵(선택 칸 없음)은 어떤 도구를 거쳐도 새 키가 생기지 않는다.** 쓰기는 `setLayerTileAt`/`setShadowAt`(빈 값이면 배열을 만들지 않음),
  비운 뒤엔 도구마다 `compactMapLayers`, 그리고 공유 헬퍼(`setLower`)를 쓰는 다른 도구를 위해 `toolRunner.runToolDefinition` 이
  쓰기 실행 직후 한 번 정리한다(`compactTouchedMapLayers`). **정리는 이 도구가 건드린 맵만** — 새 맵, 칸이 바뀐 맵
  (`changeset.tileBuffersDiffer`, 2·4층·그림자 포함), 이번에 선택 칸 키가 새로 생긴 맵. 손대지 않은 맵에 원래 있던 빈 배열은 남긴다
  (지우면 `event_command_assist` 의 「명령 외의 변경」 비교와 맵 단위 되돌리기 스냅샷이 어긋난다).
- **옛 프로젝트에도 보이는 paint_tiles 변화(의도):** 3층(upper) 칠하기도 통행 경고를 낸다(나무·바위를 upper 에 칠하면
  「통행 불가가 되었습니다」), 요약 층 이름표가 `1층 lower` / `3층 upper`, 결과 `data.effectiveLayer` 가 `"1"`..`"4"`
  (옛 `"lower"`/`"upper"` 대신 — 지금 유일한 독자 `proposalCompleteness` 는 둘 다 읽는다). `classifyProposalSafety` 는 새 경고를
  unsafe 로 볼 수 있지만 생산 호출자가 없어 자동 적용에는 영향이 없다.
- 두 새 도구는 맵 단위 되돌리기 목록(`applyChangesetToStore`·`editorToolHook` 의 `MAP_ONLY_WRITE_TOOLS`)과 맵 타일 도구 목록
  (`aiChatPanelHelpers.MAP_TILE_TOOLS`)에 있고, `firstMapWithTileDiff` 는 2·4층·그림자만 바뀐 제안에도 미리보기 맵을 준다
  (없는 칸 = 빈칸).
- 두 새 도구는 참고문서 게이트 목록(`TILESET_REFERENCE_TILE_CHOOSERS`)에 있다. `stamp_layer_block` 은 1·3층을 덮으므로
  기존 내용 보호(`buildSpec.TILE_WRITE_TOOLS`, 영향 영역은 값 ≠ -1 인 칸의 가로 줄)를 받고, 그림자만 쓰는 `paint_shadow` 는 받지 않는다.
- Pi 고스트 증분(`mapDelta.ts`)·`agentGhostPreview`·`changeset.tileBuffersDiffer` 의 네 층 처리는 아래 「조수가 보는 네 층」 표.

### 실행기 계약 — 업로드 타일셋 칩셋 바꿔치기 거부 (2026-09-25)

`toolRunner.runToolDefinition` 은 쓰기 도구가 끝난 draft 를 보고, **사용자가 올린 타일셋(`image.type === "uploaded"`)을 쓰던 기존 맵의
`tilesetId` 가 바뀌었는데 인자 `tilesetId` 가 그 새 값이 아니면** `ToolError` `code: "uploaded-tileset-replaced"`(mapId 포함)로 거부한다
(`rejectUploadedTilesetSwap`). 거부는 draft 를 버리므로 프로젝트는 그대로다. 오류 문장은 모델에게 참고문서(list_tileset_references)를 읽고
paint_tiles·stamp_layer_block 으로 직접 깔라고, 정말 바꾸려면 tilesetId 를 명시하라고 말한다.

- 왜: 실측(2026-09-25 Rasak 얼음 동굴 시험) — 조수가 `run_dungeon_room_pipeline` 을 불러 업로드 타일셋 맵이 `easyrpg_chipset_dungeon` 으로
  바뀌었고, 사용자 타일셋과 그 참고문서는 한 번도 쓰이지 않았다. 번들 전용 시공기(castleBuilder·villageClimate·defaultTileset 등)는
  칩셋을 스스로 정하므로, 도구마다가 아니라 실행기 한 곳에서 막는다.
- 번들 타일셋 맵·새 맵은 검사 대상이 아니다. 칩셋을 일부러 바꾸는 호출(`set_map_properties{tilesetId}` 등)은 인자에 새 id 가 있어 통과한다.
- **빠지는 법(`ToolDefinition.allowsTilesetChange: true`):** 프로젝트를 통째로 되돌리거나 갈아 끼우는 도구만 켠다 — 지금은
  `revert_last_edit`(이전 스냅샷 복원)·`reset_project`(빈 프로젝트로 교체; 같은 맵 id `map_blank_start` 가 기본 칩셋으로 돌아간다) 둘.
  둘 다 tilesetId 인자를 받을 수 없어, 빠지지 않으면 「되돌려」·새 프로젝트가 막힌다(최종 리뷰 Important 1 probe).
  맵 하나를 시공하는 새 도구가 업로드 타일셋 맵의 칩셋을 바꿔야 하면 플래그 대신 `tilesetId` 인자를 받게 하라.
  공간 저작 도구(`apply_spatial_build`·`edit_spatial_occurrence`·`place_concept` canonical)도 프로젝트를 `Object.assign` 으로 바꾸지만
  설계에서 맵을 컴파일하는 도구라 빼지 않았다 — 거기서 칩셋이 바뀌면 역시 말없는 바꿔치기다.
- 회귀: `test/uploadedTilesetSwapGuard.test.ts` — 시험 도구(거부 / tilesetId 명시 통과 `ok:true` / 번들 맵), 실제 회귀
  `run_dungeon_room_pipeline{mapId, replaceExisting:true}` 거부 + 프로젝트 불변, `reset_project`·`revert_last_edit` 통과, 플래그 목록.

### 실행기 계약 — 칩셋 계열 검사 `tileset-family-change` 와 `ask_tileset_change` (2026-09-25)

- `ToolContext` 에 선택 `currentMapId`(사용자가 보고 있는 맵)·`approvedTilesetFamilies`(대화에서 승인한 목표 계열)가 있다.
  Pi 요청 같은 이름 필드 → 워커 ctx, 채팅 세션은 게터로 매 호출 최신 값. 둘 다 없으면 아래 동작이 꺼진다(옛 동작).
- 쓰기 도구 실행 뒤 `rejectTilesetFamilyChange`: 새 맵·`tilesetId` 가 바뀐 맵의 계열(`src/project/tilesetFamily.ts`)이 지금 보는 맵과 다르고
  승인 목록에 없으면 `ToolError{code:"tileset-family-change", mapId}`. 메시지 = 지금 칩셋(이름·계열) → 쓰려던 칩셋, 같은 계열 후보 ≤8,
  「후보로 다시 / 없으면 ask_tileset_change 로 묻고 턴 끝」. `allowsTilesetChange` 도구는 건너뛴다, 읽기 도구는 검사 없음, dryRun 도 검사.
- `ToolDefinition.defaultTilesetId(project)`(create_map 만): tilesetId 없이 불리고 이 기본값이 지금 보는 맵과 다른 계열이면 실행기가 인자에
  지금 보는 맵의 tilesetId 를 넣는다. 같은 계열이면 도구 기본값(숲마을) 그대로.
- 기준 맵은 `familyBaselineMap`(2026-10-04): 보는 맵이 세계 지도(`worldmapSource` + `worldmap_<mapId>` 칩셋)거나 **손대지 않은 빈 기본 시작 맵**
  (`DEFAULT_TILESET_ID` 한 가지 타일·이벤트 없음·2/3/4층·그림자·높이·기물 없음)이면 그 칩셋은 사용자가 고른 그림체가 아니다 — 프로젝트에서 칠한 맵 중 가장 많은 계열의 맵이 기준,
  그런 맵이 없으면 검사 안 함. 검사와 create_map 기본 칩셋 채우기 둘 다 이 기준을 쓴다. 세계 지도를 만들거나 다시 빌드하는 변경 자체도 검사하지 않는다.
  실측(2026-10-03 조선 시험): 빈 버들항 시작 맵 때문에 한양 고을을 로마풍 버들항으로 깔았다. 업로드 칩셋을 고른 빈 맵은 선택이므로 기준으로 남는다.
  그림체를 알려 주는 쪽은 `edit_world_terrain` 결과 `data.townArt`(테마 → 같은 문화권 야외 칩셋·완성 마을, `THEME_TOWN_TILESETS`)와 장소별 「입구 x,y」.
  실내는 테마별 야외 칩셋을 쓰지 않고 `build_hand_interior_room` + `atlas_biome_interior`(손 도트 v5), 배·던전은 `atlas_biome_dungeon` 안내를 함께 준다.
- **(2026-11-30 지움 — 하네스 걷기, AUDIT 5.6)** 아래 «게임 전체 이어 짓기»(`whole_game_rekick`)와 «넓혀 짓기»(`whole_game_widen`), 그 신호 파일 `src/ai/v2/judge/wholeGameRekick.ts`(`unbuiltGameSigns`·`thinGameSign`·`WHOLE_GAME_REKICKS`)를 지웠다. 모델이 턴을 끝낸 뒤 요청 낱말(`wantsWholeGame`·한 장소 낱말)과 «얇다» 신호로 최대 3+1번 다시 차던 v1 실행기 고리였다 — 게임 크기·끝냄은 모델이 정한다. 아래 두 항목은 기록으로 남긴다.
- 게임 전체 이어 짓기(`whole_game_rekick`, `src/ai/v2/judge/shipChecks.ts` `unbuiltGameSigns`): `wantsWholeGame` 요청이면 엔딩이 하나도 없거나(요청에 「엔딩」 낱말이 없어도)
  모든 맵이 손대지 않은 빈 시작 맵이면(「플레이할 맵이 없다」) 최대 3번 이어 짓게 한다(2026-11-05 gpt-only-game). 「… 모험 게임으로」처럼
  「<낱말> 게임으로」로 끝나는 요청도 게임 하나다(앞 낱말이 을/를로 끝나면 고치기 요청 — 「대사를 게임으로」 아님). 회귀 `test/wholeGameRekick.test.ts`.
  신호 셋째·넷째(2026-11-05 두 번째): 전투가 있는데 회복 수단이 0(`battleSites`·`healingSources`, v2 `combat-no-healing` 과 같은 정의 — 「마을부터」가 숲길 슬라임에 게임 오버),
  첫 화면이 편집기 기본(`editorDefaultsLeft` 의 `title-name`·`opening` 만 — 판타지·고양이가 「강을 낀 왕국…」으로 시작). v2 끝맺음은 이것을 채우지만 v2 는 기본 꺼짐이다.
  오프닝을 새로 지어도 기본 장면 뒤에 붙으면 소용없어서, `create_opening_animatic_shot` 은 첫 애니메틱 샷을 만들 때 손대지 않은 기본 오프닝 그림 장면도
  제목 카드처럼 치운다(`isFactoryOpeningScene` — 그림·글 둘 다 씨앗과 같을 때만). `animate_opening_camera` 는 `camera.keys` 를 시간별 칸 배열(`[{atMs,x,y,zoom}]`)로 보내도
  속성별 트랙으로 돌린다(전에는 「camera.keys.0: unsupported field」). 회귀 `test/openingCameraKeyArrays.test.ts`.
  `set_opening_caption`·`set_opening_transition` 의 `letterbox` 가 1 이상이면 막대 화소 높이로 보고 무대 격자(`pixelGrid.height`, 없으면 샷 높이) 비율로 바꾼다(상한 0.25, 결과에 환산을 적는다).
  실측(2026-11-05 고양이 4차): `letterbox:14` 로 다섯 번 거절돼 오프닝 자막이 전부 빠졌다.
  신호 다섯째·여섯째(2026-11-05 4차): 엔딩은 있는데 부르는 이벤트가 없다(스크립트가 부르면 제외), 무작위 조우(`encounterMaps`)가 있는데 되풀이되는 회복
  (`repeatableHealingSources` — 한 번 주는 회복약·시작 소지품 제외)이 없다. 이어 짓기는 1배 특징 확인 고치기 뒤에 신호를 한 번 더 본다(고치기가 지은 것을 되돌릴 수 있다).
  `author_dungeon{rebuild:true}` 는 그 맵에 엔딩을 부르는 이벤트(직접·공통 이벤트 호출)가 있으면 `rebuild-would-erase-ending` 으로 거절한다 — 다시 짓기는 이벤트를 모두 지운다.
  실측(좀비 생존 4차): 장면 시험 11/11 뒤 고치기에서 다시 지어 출구·열쇠 상자·보스 8개가 사라져 끝낼 수 없는 게임이 됐다. 회귀 `test/dungeonRebuildKeepsEnding.test.ts`.
  넓혀 짓기(`whole_game_widen`, 7차): 이어 짓기 신호가 다 풀린 뒤 `thinGameSign` — 플레이할 맵 2장 미만·말 거는 인물 2명 미만·이벤트 5개 미만이면 한 번만
  「짧은 요청도 구체 변형으로 넓혀 바로 짓는다(장소 2~3곳·인물 2명+·할 일 세 가지)」로 민다. 실측: 「학교 연애」·「좀비 생존」이 1~7차 내내 맵 1장·이벤트 1~4개.
  빈 캔버스에 놓인 사건(9차): 다른 맵을 지었는데 이벤트를 빼면 `isBlankCanvasMap` 인 맵이 있으면 `unbuiltGameSigns` 가 이어 짓기로 「그 맵에 장소를 까라」를 민다.
  실측: 「좀비 생존」 9차가 상자·전투·봉쇄문·탈출 엔딩을 풀밭뿐인 「빈 맵」에 두었다(5~9차 26판 중 이 한 판만 해당).
  v1 겉모습 기본값(`look_defaults`, 2026-11-05 5차): 이어 짓기·특징 확인 뒤 `src/ai/v2/story/shipDefaults.ts` `applyLookDefaults`(v2 `applyShipDefaults` 의 앞부분 —
  전투 곡·전투 배경·파티 모습/얼굴/이름·창 모양·게임 오버·전투 없는 게임의 전투 메뉴)를 결정적으로 채운다. 고른 값은 덮지 않는다. HUD 는 채우지 않는다.
  실측: 다섯 판 모두 엔딩까지 플레이됐지만 넷이 편집기 기본 전투 곡·배경·게임 오버·「주인공」을 그대로 냈다. 회귀 `test/lookDefaults.test.ts`.
  턴 상한(`maxTurns`)으로 멈춘 실행도 이 채움과 마지막 체크포인트를 돈다(`stoppedAtTurnCap` — 모델 호출이 없는 결정적 끝마무리). 다른 fatal(시간 상한·제공자 오류·끊김)은 그대로 건너뛴다.
  실측(6차 고양이): 200턴을 다 쓴 게임이 끝까지 플레이되는데 창 모양·전투 메뉴가 기본으로 남았다. 회귀 `test/piAgentAbortReason.bun.test.ts`.
  필드 HUD(`hud`, 6차): 아무도 안 고른 기본 HUD(하트 체력·숫자)도 채운다 — 체력이 줄 일(`projectCanLoseHp`)이 없으면 끈다(목표 줄만), 있으면 공포 horror·판타지 classic·그 밖 hearts.
  실측: 전투 없는 학교 연애가 하트와 「514 / 514」를 내내 띄웠다.
  타이틀 그림·엔딩 화면(`title-image`·`ending-screen`, 8차): 편집기 기본 타이틀 풀밭은 이야기 스틸(`storyStill` — 청사진 endingArt, 없으면 제목+요청 글로 좀비 줄 → 강한 타이틀 그림 → 표)로,
  연출 없는 엔딩 카드는 v1(청사진 없음)만 — 이미 고른 타이틀 그림(없으면 storyStill)과 분위기(공포·좀비 이야기나 bad·실패 엔딩만 dark)로. 청사진 게임은 출하 검사가 모델에게 엔딩 연출을 짓게 둔다.
  실측: 6~8차 다섯 판이 기본 엔딩 카드, 8차 마을이 기본 타이틀 풀밭.
- `ToolDefinition.fillsCurrentMapId`(ask_tileset_change 만): 비어 있는 `mapId` 인자를 `ctx.currentMapId` 로 채운다.
- `familyBaselineMap`·`isBlankCanvasMap`·`isWorldmapKitMap` 은 `src/project/tilesetBaseline.ts` 한 곳에 있다(실행기·`ask_tileset_change`·이어 짓기 신호가 같이 쓴다).
- `ask_tileset_change{toTilesetId, reason, purpose?, mapId?}` — 읽기·core. 오류 `tileset-not-found`·`tileset-same-family`·`map-not-found`·`tileset-no-baseline`.
  `tileset-no-baseline`(2026-11-05): 기준 맵이 없으면(손대지 않은 빈 시작 맵뿐) 묻지 않고 「그 칩셋으로 바로 지어라」로 거절한다 — 실행기 계열 검사도 이때는 막지 않으므로 물을 것이 없다.
  장르 잠금이 그 칩셋을 막으면 그대로 묻는다. 실측(gpt-only-game, ChatGPT 구독 Terra 혼자): 「학교 배경 연애 게임」·「좀비 생존 게임」이 새 프로젝트에서 칩셋을 묻고 턴을 끝내
  타이틀·오프닝만 있고 맵은 빈 풀밭인 게임이 됐다.
  data `{kind:"tileset-change-question", mapId, fromTilesetId, toTilesetId, fromFamily, toFamily, fromLabel, toLabel, reason, purpose}` — 패널
  `aiTilesetChangeCard.ts` 가 턴 끝에 견본 두 장 카드로 띄운다. 전체 흐름은 [teaching-assistant-tilesets.md](teaching-assistant-tilesets.md) 「칩셋 계열 규칙」.
- 회귀: `test/tilesetFamilyGuard.test.ts`(업로드 계열 맵 + 던전 파이프라인 거부 / 같은 계열 통과 / 승인 통과 / currentMapId 없음 / reset·revert /
  create_map 기본 칩셋 두 경우 / easyrpg 통과 / dryRun / ask_tileset_change(빈 시작 맵이면 `tileset-no-baseline`) / 빈 시작 맵 기준 아님·칠한 맵 기준(h, h')), `test/tilesetFamily.test.ts`, `test/aiTilesetChangeCard.test.ts`.

### 남은 일 (네 층)

- `scripts/qa-game/render.mts:92` 이식(graft) 원본은 늘 번들로 취급된다 — 업로드 타일셋이 이식 원본이면 기본 칩셋 그림으로 말없이 대신한다.
  옛 동작이지만 새 「기본 칩셋 대체 금지」 주석과 어긋난다(최종 리뷰 Minor 6, 보류).
- 헤드리스 도구 이미지 `renderToolRegionPngBase64` 상한이 1024px 이라 전체 맵 `show_map_region` 한 장이 base64 약 2MB 다. 시험 토큰 비용을
  줄이려면 브라우저와 같은 512 를 검토(최종 리뷰 Minor 9, 보류).
- `show_tile_grid` 는 아직 1·3층만 본다(아래 절).

회귀: `test/mzLayerWriteTools.test.ts`(도구별 + 옛 맵 11 호출 + 「고침 2차」 정리 범위·그림자 보호·목록), `test/uploadedTilesetSwapGuard.test.ts`, `test/autotileLayerView.test.ts`, `test/tilesetTeachingGuards.test.ts`.

## 일본 도시(jp_city) 조수 연결 (2026-10-04)

`build_jp_city_building` 이 있어도 조수가 칩셋을 모르면 못 쓴다. `src/ai/jpCityPolicy.ts` 가 ① `classifyPlainPiTurn` 의 jp 라우트(대상 맵 jp_city 이거나 생성 요청이 칩셋·일본 상가를 말함 → 마을 계약 건너뛰고 jp 노트, 첫 요청부터 `JP_CITY_EXPOSED_TOOLS` 노출) ② `buildPiAgentSystemPrompt` 한 줄(+jp_city 맵이면 상세 순서) ③ `requestsModernMap` 의 jp_city 직접 호출 예외 ④ `TASK_RECIPES` `jp-city`(레거시 채팅 경로만)를 맡는다. 노트·지시 문구에 현대·모던·modern 을 쓰지 않는다(노트는 task 에 실려 PAW 게이트를 켠다). 도구 오류 문장은 `NEXT_ACTION` 꼬리로 다음 행동을 알린다. 상세·실측·남은 일: `openwiki/jp-city.md` 「조수 연결」. 같은 시험이 **참고문서 게이트의 일반 결함**을 드러냈다 — Pi 도구 결과 12,000자 상한에서 잘린 쪽(`dataTruncated`)은 읽은 증거가 안 돼, 번들 참고문서 61쪽(12개 타일셋)은 몇 번을 읽어도 칠하기 도구가 통과하지 못했다. `toolAdapter` 가 `read_tileset_reference` 만 30,000자로 보낸다.

**compose 우선 지침 (2026-10-13).** 포인터·상세·노트(`jpCityPolicy.ts`)는 거리·마을·동네 한 장을 `compose_jp_city_street({seed, style:shopping|residential, shops})` 로 먼저 짜게 하고(맵 ≥40×28, 높이 46↑ 큰길 둘+하천, 52↑ 상가 고층 — 인자가 아니라 크기+seed 로 나온다), 손 시공(`build_jp_city_building`·`fill_region`)은 짠 뒤의 건물 한두 채 보정에만 둔다. 라우팅: 일본 낱말이 없어도 번화가·상점가·도심·시가지·주택가·downtown 등(`describesCityStreet`)은 **프로젝트에 jp_city 맵이 이미 있고** 미국풍·modern_city 낱말이 없을 때만 jp_city 로 간다. 회귀: `test/jpCityRouting.test.ts`(작성 시 미실행).

**빈터 쓰임 지침 (2026-10-14).** compose 가 끝에 빈 대지를 쓰임(코인 주차·놀이터·텃밭·공사장·광장·골목 틈)으로 채운다고 알리고, 건물을 손으로 더한 뒤엔 `compose_jp_city_street({lotsOnly:true})`, 쓰임이 0~1곳이면 seed 를 바꿔 다시 짜기, 소품 낱개 흩뿌리기 금지를 적었다. 실조수(gemini-3.8-flash high) 시험에서 손 건물 뒤 lotsOnly 를 스스로 불렀다. 세부 `openwiki/jp-city.md` 「빈터 쓰임 단계」.

## 조수가 보는 네 층 — 읽기 도구·도구 이미지 (MZ식 4층, 2026-09-25)

계획 `docs/superpowers/plans/2026-09-25-mz-layers-assistant.md` Task 1. 쓰기(위 절)와 짝이다.

| 표면 | 계약 |
|---|---|
| `show_map_region` 배열 | 맵에 그 칸이 **있을 때만** `layer2`·`layer4`·`shadow`(사분면 비트 0~15) 2D 배열을 더 싣는다. 없으면 키도 없다 — 옛 맵 출력은 바이트 단위로 같다. 설명에 짧은 `FOUR_LAYER_GUIDANCE_SHORT`. |
| 도구 이미지(브라우저·Pi 동반) | `src/ai/toolImageRenderer.ts` `renderTileGridPayload` 가 payload 의 선택 층을 받아 1 → 2 → 그림자(`mapTileDraw.drawShadowQuarters`) → 캐릭터 아래 이벤트 → 3 → 4 → 나머지 이벤트로 그린다. `renderToolImages`(get_map_region·preview_house·look_at_houses 등)는 payload 에 선택 층이 없으면 예전과 같다. |
| 헤드리스 이미지 | `scripts/pi-agent.mts` 도 `gen.mts` 처럼 `renderToolImage` → `scripts/qa-game/render.mts` `renderToolRegionPngBase64` 를 넘긴다(전에는 show_map_region 이 「맵 이미지 전달 경로가 없습니다」로 실패했다). 이 렌더러는 에디터 `drawMapTileLayer` 를 쓰므로 4층 + 그림자를 그리고, `PngContext` 가 그림자용 save/restore/fillRect(rgba)를 갖는다. |
| 업로드 타일셋(헤드리스) | `render.mts` 는 업로드 그림판을 **그리는 프로젝트의** `assets.uploaded[id]` 에서 찾는다. 전에는 `tilesetBaseImageUrl(tileset)` 가 전역 store 를 봐서, store 에 없는 그림판(Rasak 48px)이 기본 칩셋 조각으로 그려졌다. 자산이 없거나 ref 만 있고 해석기가 없으면 기본 칩셋으로 대신하지 않고 `note` → 도구 이미지는 `map-rendering-unavailable` 로 실패한다. PNG dataUrl 만 읽는다. |
| `get_map_region` 기호 | 2·4층이 있는 칸은 4 → 3 → 2 → 1 로 맨 위부터 첫 물(`~`)·나무(`T`) 칸이 기호를 정한다(4층 수관이 1층 늪물을 덮으면 T). 2·4층이 없는 칸(옛 맵 전부)은 옛 규칙(1·3층 어느 쪽이든 물이면 `~`)이다. |
| `analyze_map_tile_usage` | `tiles[].layers` 는 옛 이름 `lower`(1층)·`upper`(3층)에 `layer2`·`layer4` 를 더한다. 인접 통계의 합성 칸은 4 → 1 맨 위. 선택 층이 있는 맵만 `data.layerCells {1,2,3,4,shadow}`. |
| `mapVisualContent` | 선택 층이 있을 때만 투영에 넣는다 → 2·4층·그림자만 바뀌어도 `requiresVisualReview` 가 참. 옛 맵 투영 문자열은 그대로. |

| 턴 시작 뷰포트 이미지 | `mapRegionImagePayload`(`src/ai/mapViewportContext.ts`)가 show_map_region 과 같은 규칙으로 `layer2`·`layer4`·`shadow` 를 싣는다(있을 때만). |
| `get_map_region` `water.bounds` | 1~4층 어느 층이든 물이면 센다(없는 층은 -1 → 옛 맵은 그대로). |
| Pi 고스트 증분 | `src/ai/piAgent/mapDelta.ts` 층 유니온 `lower`·`upper`·`layer2`·`layer4`·`shadow`. 선택 층은 두 맵 어느 쪽에도 없으면 항목이 없고(옛 맵 증분 JSON 불변), 사라지면 `{layer, absent:true}` 로 키를 지운다. 크기가 바뀐 맵은 선택 층도 `full`. 생산 `scripts/lib/piAgentRuntime.ts` `emitMapDelta`, 소비 `aiPiGhostBridge`·`aiLaneGhost` 는 `applyMapDeltas` 만 부르므로 그대로 따라간다. |
| 고스트 칸 | `agentGhostPreview.collectTileDiffCells` 가 2층·그림자 변화는 lower, 4층 변화는 upper 칸으로 **표시만** 한다(tileId 없음 → 칸 테두리). 같은 칸의 1·3층 셀이 있으면 그 셀을 둔다. 2·4층 그림을 고스트에 그리는 일은 PR ②. 적용 전 `paint_tiles` 영역 고스트는 `layer` `"3"`·`"4"`·`"upper"` → upper, 그 밖 → lower. |
| 변경 집계 | `changeset.ts` `countTileChanges`(칸당 1, 2·4층·그림자 포함 — `src/headless/index.ts` 도 같은 규칙)·`tileBuffersDiffer`(→ `tileChangedMapIds` 재검사 대상). 선택 층은 `comparableMapProperties` 에서 뺐다 — 층 칠하기가 `mapPropertiesChanged` 로 잡혀 `proposalSafety` ZERO_COUNT_KEYS 에 걸리던 길을 막는다. |

남은 1·3층 전용 표면: `show_tile_grid`.
회귀: `test/mzLayerVision.test.ts`, `test/qaGameRender.test.ts`(업로드 그림판·층 순서·못 찾음), `test/mzLayerGhostAccounting.test.ts`(증분 왕복·옛 맵 불변·집계·고스트 칸·뷰포트 재료).

## 그림 연출 — script_cutscene_staged · generate_cutscene_art · 대화창 위치 (2026-10-02)

트럭에 치여 이세계로 가는 식의 «그림·인물이 화면에서 움직이는 연출»을 조수가 짜게 하는 경로. 헤드리스 시험은 `npm run qa:game -- gen --brief scripts/qa-game/briefs/truck-isekai-pokemon.json --seed-project <project.json>`(그림 생성이 Google 429 면 `QA_IMAGE_PROVIDER=codex`).

- **`script_cutscene_staged`**(`src/editor/tools/cutsceneStageTools.ts`, 컴파일러 `src/editor/cutsceneStage/compile.ts`): 배우 + 관계 + 타이밍을 선언하면 좌표를 도구가 계산해 `script_cutscene` beat 로 내린다. 배우 종류 — `character`(Actor1~4 걷기 프레임, `hero:true` 면 맵 위 주인공 그래픽도 같은 칸으로 맞춤) · `resourceId`(생성 그림 또는 번들 그림, 예 `scarloxy-monster-*`) · `ghost`+`tile`(맵 위 주인공) · `event`(맵 위 NPC·몬스터 이벤트). 단계 — show/hide/move/enter/exit/pose/fling/say/wait/flash(color)/shake/se/bgm/whiteout/dewhite/clear/transfer/fade/turn/animate/expect. `expect touching` 이 접촉을 못 박고 어긋나면 고칠 방법을 돌려준다. 충돌 전용 `script_cutscene_impact` 는 deprecated(→ staged) — 두 도구를 두면 모델이 전용 쪽만 쓰고 일반 도구를 외면했다.
- **소재 규칙**: 몬스터·동물은 게임에 이미 있는 도트, 사람은 Actor1, 공격 이펙트는 `animate`(게임 전투 애니메이션), 효과음·BGM 은 목록에서. 생성(`generate_cutscene_art`, `style:game|illustration`)은 게임에 없는 것(트럭·거리 배경·회상 일러스트)에만.
- **`script_cutscene` 방어**: 생성 그림·캐릭터 조각·몬스터 도트를 `picture move` 로 손수 움직이면 거부하고 staged 로 안내(`rejectHandMovedActorPictures`, 내부 호출은 `_composedByStageTool`). 암전(fade out)으로 끝나 화면이 검게 남는 컷신도 거부. 새 beat `animation`(게임 전투 애니메이션 재생).
- **대화창 위치(주인공을 가리는 문제)**: 대사 명령 `text.position`(`auto`·`top`·`center`·`bottom`, 비우면 «문장 표시 설정» displayTextSettings). 이벤트 편집기 대사 편집기에 «대화창 위치» 칸, 컷신 `say` beat·staged `say` 단계·AI 스키마에 같은 필드. `auto` = 화면 속 주인공을 가리지 않는 쪽. 런타임 가림 회피(`effectivePosition`)는 이제 **카메라를 거친 화면 속 높이**(`playerScreenY`)로 판정한다 — 타일 위치로 재던 때는 카메라가 맵 가장자리에 걸리면 어긋났다. staged 의 `say` 는 기본 auto 로 지금 화면의 배우와 덜 겹치는 위/아래를 고른다.
- **충돌 연출 자연화 (2026-11-29)**:
  - `Move Picture(wait:false)` 뒤 `wait`/`flashScreen`/`shakeScreen`/`text` 진입 시 `scene.syncRuntimeState()` 를 먼저 호출해 비대기 픽처 트윈이 한 박자 늦게 시작하던 지연 제거(`src/player/playSceneInterpreter.ts`).
  - `Flash Screen`/`Shake Screen` 에 `wait:false` 지원(`commandCatalog.ts`, `playSceneInterpreter.ts`, `src/editor/cutscene/index.ts`, `compile.ts`) — 충돌 순간 플래시(800ms) + 흔들림(900ms)이 순차 블로킹해 트럭과 인물이 1.7초 멈춰 서 있던 현상 제거. 비대기 플래시는 요청 시간(최소 120ms) 그대로 번쩍이고 걷힌다(`playSceneMapCommands.ts`).
  - `shakePictureLayers`(`src/player/playSceneScreenEffects.ts`)로 `.picture-layer` DOM 도 카메라와 함께 감쇠 흔들림을 적용해 배경 그림 컷신에서 0px 였던 흔들림 복구.
  - `.picture-layer-image` 중심 회전(`transform-origin: center`, `runtimeDom.ts`·`pictures.css`·`cutscenePreview/render.ts`) — 배율은 왼쪽 위 규약을 유지하면서 회전만 그림 중심으로 돌려 꼭짓점 빙글빙글 왜곡 제거.
  - `compile.ts` · `impactCutsceneTools.ts`: 탈것·가로형·빠른 이동(≥160px/s)의 자동 발걸음 출렁임(`bob`) 비활성화 및 단일 네이티브 이징 이동(`anim:"none"` 추가), 걷기/포즈 교체를 `erase→show` 대신 제자리 `Move Picture(resourceId)` 로 교체해 DOM 깜빡임 제거, 충돌 묶음에 60ms 짧은 히트스톱 + 5구간 포물선 탄도 `fling`(충돌 방향 자동 추론·물리 회전 부호·불투명 유지·원본 배율 유지).
- 미검증: vitest·게이트(이 세션 규칙상 미실행). typecheck:app 및 실제 브라우저 Test Play 캡처로 확인.

## 충격 연출 (2026-09-22)

이벤트 명령 조수(`buildEventAssistPrompt`)와 스튜디오 조수(시스템 프롬프트 고정 블록)는 같은 순서를 본다. 함정·피격·마법·폭발·사망은 대사로 시작하지 않는다. `playAudio`(효과음, `loop:false`)와 `showAnimation`(`wait:true`)이 먼저고, 그 다음 HP·스위치·이동·`killPlayer`, 마지막이 설명 대사다. 마법학교처럼 화면을 덮는 컨셉이면 단발 타격이 아니라 화면을 덮는 애니메이션 id(목록에 «화면을 덮음»)를 쓴다. 게임오버 그림·제목은 `get_game_over` / `set_game_over` / `generate_game_over_image` 다. `killPlayer.message` 는 그 순간의 한 줄이다.

계약: `test/eventCommandAssist.test.ts`, `test/aiToolCapabilityIndex.test.ts`.

## 단독 조수의 병렬 도구 실행 (2026-09-21)

기본 조수도 팀 없이 독립적인 조회·웹 검색·Writer 초안을 한 모델 응답의 여러 호출로
묶는다. `piAgent/systemPrompt.ts`가 이 규칙과 결과·생성 ID 의존성의 다음 턴 대기를 지시한다.
`toolAdapter.ts`는 레지스트리 `mode=read`를 Pi 코어 `concurrency=shared`, 쓰기를
`exclusive`로 매핑한다. 최초 노출·find_tools 승격·미노출 직접 호출이 모두 같은 매핑을 쓴다.
웹 검색과 Writer는 shared, `finish_stage`는 exclusive다. 팀 배정·메일함의 기존 실행 정책은 유지한다.

`scripts/lib/piAgentRuntime.ts`의 전체 도구용 `executionQueue`는 제거했다. 이 큐 때문에
DEFAULT/AUTO/YOLO/단계별 적용에서는 검색까지 직렬 실행됐다. 이제 코어가 연속된 읽기를
함께 실행하고, 쓰기는 앞선 호출의 종료를 기다려 실행·checkpoint 적용까지 단독 점유한다.
뒤의 조회/쓰기는 승인된 최신 프로젝트를 보며, 검토 후 적용에서도 쓰기는 순서를 지킨다.
승인 거절이나 중단은 후속 쓰기를 막는다. 초안 작성 후 checkpoint가 실패하면 이전의
성공 영수증보다 코어 실패를 우선하여 `tool_end.ok=false`로 보고한다.

병렬화는 비동기 대기 시간을 겹치는 것이며 동기 타일 연산을 여러 CPU에서 돌리는 기능은 아니다.
도구 결과가 필요한 후속 모델 판단은 다음 턴에 실행한다. 제공자별 다중 호출 제한은 변경하지 않는다.
증거·명령·제약: `reports/2026-09-21-ai-tool-parallel.md`, `.omo/evidence/ai-tool-parallel/`.
회귀: `test/piToolConcurrency.bun.test.ts`(실제 Pi 루프 + 제어된 모델/검색 전송),
`piApplyModes.bun.test.ts`, `piAgentToolAdapter.test.ts`.
실제 모델/실제 검색 재현: `bun scripts/qa/ai-tool-parallel-live.mts` (연결된 제공자 필요,
읽기 도구만 허용하고 프로젝트 적용이 발생하면 실패한다).

### 검색 중 사용자에게 보이는 것 (2026-09-21 실측)
## AI 새 야외·마을의 기본 칩셋 (2026-09-21, 2026-10-01 갱신)

> 2026-10-01: 버들항만 있는 프로젝트(새 프로젝트)는 `defaultOutdoorTilesetId` 가 **버들항**을 돌려주고, 「마을 만들어 줘」는 `author_beodeul_town` 으로 간다(`author_village` 는 버들항 대상이면 이 도구로 되돌림, 마을 계약 생략). 자세한 경로는 `openwiki/beodeul-city.md` 「조수 마을 경로」. 같은 날 오후부터 이 도구의 기본은 **마을 문법**(`theme` river·coast·desert·snow·swamp — 굽은 큰길·뒷길 고리·광장·길을 보는 집, `beodeulVillage.ts`)이고 블록 격자 도시는 `theme:"city"` 다(「마을 문법」 절). 2026-10-11: `form`(마을 형태)과 `terrain`(지형 먼저 — terraces·hillside·basin·flat, 길은 단을 매끈한 경사로로 오르고 집은 한 단 위에만)을 받는다(`beodeulTerrain.ts`, 「지형 먼저」 절). 아래 문단의 「forest_harmony 우선」은 합본·숲마을 맵이 섞인 기존 프로젝트에만 해당한다.

- `defaults/forestHarmony.ts::defaultOutdoorTilesetId`가 새 프로젝트·새 맵·AI 새 야외의 기본값을 소유한다.
  기본 제공 `forest_harmony`(숲마을 · 거리별 잔디)를 우선하며, 번들이 없는 축소된 옛 프로젝트만
  합본 마을로 폴백한다. `createBlankProject`의 시작 맵, 맵 만들기 대화의 빈 맵, `addMap`/`addChildMap`의
  생략 칩셋이 같은 값을 쓴다. 「부모와 같게」는 부모 칩셋을 유지한다.
  `DEFAULT_TILESET_ID`는 기존 데이터·번호 계약이므로 바꾸지 않는다.
- `create_map`, `generate_map`의 village/forest, `author_village`와 내부 마을 생성,
  `build_world`의 town/field가 같은 정책을 쓴다. 명시 칩셋은 우선한다.
  `generate_map` cave는 고정 입구/POI 유무와 관계없이 던전 칩셋을 기본으로 한다.
  기존 맵, 집에 연결되는 실내, 별도 공간/월드 컴파일러의 명시 재료 계약은 유지한다.
- `author_village.target.tilesetId`는 **new 전용**이다. 스키마·파서·생성·변이 전 호환성 검사에
  모두 전달한다. 기존 맵은 해당 맵 칩셋을 검사하며 자동 교체하지 않는다.
- 숲마을은 합본 마을 0~479의 집·길 번호와 레트로 절벽 구간을 보존하므로 호환 판정에 포함한다.
- **합본 마을은 사용 중단 (2026-09-26).** `tilesetKind.ts::isDeprecatedTileset`가 `easyrpg_chipset_combined_town`을
  표시하고, 맵 만들기·맵 속성의 타일 그림판 목록(`tilesetSelectOptions.ts`)은 이름 뒤에 「사용 중단 · 숲마을 칩 사용」을 붙이고
  묶음 끝으로 보낸다. 기존 맵은 그대로 동작하고 `DEFAULT_TILESET_ID`·성채 빌더·지리 컴파일·데모 맵은 이번 범위가 아니다.
  이유: 숲마을 칩은 합본 480칸 중 400칸을 픽셀 그대로(378칸은 같은 번호) 담고, 나머지 80칸(잔디·키큰 풀·흑길·모래 오토타일)은
  다시 칠한 변형이다. 합본에는 굽이숲 수관(`forest_harmony_grove_47`)이 없어 `place_props` density 숲이
  덮불 섬는 `plantForestComposition`으로 떨어진다.
- **도구의 tilesetId 생략 = 시작 맵 타일셋 (2026-09-26).** `forestHarmony.ts::defaultToolTilesetId`가
  시작 맵 타일셋을 고르고, 없으면 `defaultOutdoorTilesetId`(숲마을)로 간다. 합본 마을로 고정 폴백하던
  `set_tile_passability`, `set_tile_metadata`·`set_tile_rules`·`upsert_tile_group` 등 타일 메타 도구, `set_cluster_rule`,
  `set_group_layout`, `render_group_sample`, `upsert_palette_preset`, `suggest_group_from_range`,
  `propose_tile_vocabulary`, `query_tiles`가 이 규칙을 쓴다. 명시한 `tilesetId`는 그대로 우선한다.
  이유: 빈 프로젝트 시작 맵이 숲마을인데 생략 호출이 보이지 않는 합본 마을 메타를 고쳤다.
  `DEFAULT_TILESET_ID` 상수, 성채 빌더, 지리 정주지 컴파일, 표시용 폴백은 그대로다.
  `isCombinedTownTileset` 자체를 바꾸거나 합본 마을 하네스로 숲마을 저작 정의를 덮지 않는다.
  숲마을 언덕도 morphology + relief 경로를 사용한다.
- 나무는 `treeKitForTileset`이 숲마을 `tileGroups[].previewMap`의 완성 조립과 셀별 레이어를 읽는다.
  일반/compact/형태 마을·과수원·지형 패스와 그래픽 비교 화면이 같은 킷을 쓴다.
  옛 2×4 dark-tree와 직사각형 숲 벽 반복을 숲마을 킷에 넣지 않는다.
  개별 나무·과수원은 이 조립을 유지하고, 넓은 숲 군락은 아래 연결 수관 문법을 쓴다.
  길·물은 호환 번호의 기존 시공 알고리즘을 유지한다.
- 회귀 계약: `test/aiOutdoorTilesetDefaults.test.ts`. 기존 합본 마을 팔레트/파사드 검사는
  타일셋을 명시해 본래 검사 대상을 유지한다. 이번 세션에서는 vitest/gates/typecheck 미실행.
  브라우저 관측: `reports/2026-09-21-ai-forest-default.md`.


## 숲 나무 물체 산포 — 수관이 빠지던 문제 (2026-09-27)

「작은 숲속에 오두막 하나」 런에서 맵에 잎 없는 밑동 줄만 남았다. 원인과 계약:

- `forest-trees:*` 그룹의 `sourceRect` 는 **픽셀** 단위(숲 벽 160×96 = 10×6칸)다. `placementTools.ts`
  `sourceRectFootprint` 가 칸 단위로 읽어 실패했고, 표본 빌더가 타일 앞 6개를 가로 한 줄로 늘어놓았다.
  이제 `previewMap`(칸 단위 하위·상위 배열)이 있고 물체 타일을 전부 담으면 그 모양 그대로 찍는다.
  받침(잔디) 칸은 비워 기존 지면을 덮지 않는다.
- 숲 벽·숲 기둥은 첫 줄까지 줄기 그림이다(천장을 덮어야 숲이 되는 띠 시공 부품). `place_props` 낱개 산포는
  `material-trunk-only` 로 거절하고 굽이숲 수관 경로를 안내한다. 숲 나무 물체(덤불 제외)에 `density` 를 주면
  `forestTreeKindFromResolvedMaterial` 이 활엽수로 보고 굽이숲 수관을 깐다.
- Tests: `test/forestTreeObjectPlacement.test.ts`. 조수 실측: gemini-3.8-flash 헤드리스 `scripts/pi-agent.mts`,
  50×50 맵 수관 779칸(31%), 게이트 통과. 사각형 area 경계에서 수관이 곧게 끊기는 문제는 별개로 남아 있다.
- 숲 벽·숲 기둥은 `stamp_object`(`group:forest_harmony/forest-trees:forest-wall`)로도 거절하고 공용 오브젝트 목록에서 뺀다.
  같은 목록은 `src/project/defaults/forestTrunkOnlyParts.ts` 한 곳에 있다. 실측 2차: place_props 가 막히자 모델이
  stamp_object 로 숲 벽을 29번 찍어 풀밭 위 줄기 벽이 되었다.

## 나무 밑 그림자 (2026-09-27)

밑동(굽이숲 3행 조립·낱그루 밑동)이 받침 잔디 위에 그대로 앉아 수관 아래와 뿌리 둘레가 밝은 풀밭이었다.

- 그림은 `scripts/content/bake-forest-harmony-tree-shadows.py` → `public/assets/forest-harmony/tree-shadows.png`(51칸) +
  `src/assets/forestHarmonyTreeShadows.json`. 칸마다 원본 밑동 칸의 **투명 부분**에만 숲 그늘색 한 가지를 알파 3단 + 4×4
  순서 디더로 칠한다. 원본 칩셋 픽셀은 바꾸지 않는다. 굽이숲은 수관 그늘(위 행일수록 진함, 조립 양끝은 바깥으로 옅어짐),
  낱그루는 뿌리 아래 가로 타원. 밑동 바로 아래 바닥 칸용 발치 칸이 따로 있다.
- `src/project/defaults/forestHarmonyTreeShadows.ts` 의 `applyForestTreeShadows(map, tileset)` 가 밑동 칸과 발치 칸의
  **2층**(`lowerOverlayTiles`)에 그림자 칸을 맞춘다. 2층에 사람이 놓은 다른 타일이 있으면 건드리지 않고, 밑동이 사라진 칸의
  그림자는 지운다. 반복 호출해도 바뀌지 않는다.
- 칸 번호는 고정하지 않는다. 필요할 때 **마지막 이식 뒤 새 줄**에 이식하고(굽이숲 수관·지나가는 수관과 같은 방식),
  이식 원본(`tex_forest_harmony_tree_shadows`#n)으로 다시 찾는다. 고정 3611~ 은 지나가는 수관 쌍둥이·탈것 이식이 먼저 차지할 수 있다.
- 호출 지점: `toolRunner.runToolDefinition` 이 타일을 바꾼 맵마다(나무 짝 수리와 같은 조건 — `spatialAuthoring`·
  `preservesAuthoredRaster` 도구는 제외), 그리고 `stamp_object` 가 찍은 뒤 직접. 편집기 붓질 경로에는 아직 붙이지 않았다.
- **그림자 칸은 ★(통행 + 상위)다(2026-09-28).** 통행은 위층부터 ★·빈칸을 건너뛰고 처음 만난 타일이 정한다
  (`collision.passabilityOf`). 첫 판은 ○ 라서 2층 그림자가 1층 밑동의 × 를 덮었고, AI 조수 숲마을(40×28)에서 막혀야 할
  밑동 108칸이 뚫려 출하 플레이어에서 주인공이 밑동 줄 안으로 걸어 들어갔다(증거 `verify-shots/four-layer-ai/`,
  재현 시나리오 `scripts/qa/runtime/four-layer-trunk.scenario.mjs`). 2층은 캐릭터 밑 묶음이라 priority 가 그리는 순서를
  바꾸지 않는다. 이미 붙은 옛 칸은 `ensureBundledTilesets` → `repairForestTreeShadowPassage` 가 불러올 때 고친다.
  2층에 자동으로 까는 새 타일도 같은 규칙을 따라야 한다 — ○ 로 두면 그 칸의 1층 통행을 덮는다.
- Tests: `test/forestTreeShadows.test.ts`.

## 마을 군락 — 굽이숲 절벽마을 조립 (2026-09-21)

- 마을 외곽은 `forestGroves.ts` → `forestContour.ts`로 이어지는 **1칸 단위** 경계다.
  연속 함수로 만든 공터의 좌표를 fBm으로 휘고, 큰 굴곡과 작은 경계 변화를 별도로 합성한다.
  실제 길·집·마당·수역·이벤트와 기존 스택을 보호하고 집 주변 여백도 둥글게 제외한다.
  몸통은 `forestTrunkTiles.ts`의 **기존 굽이숲 3행 조립**만 사용한다. 경계를 굽히기 위해
  `forest-trees:tree` 같은 개별 나무로 교체하면 안 된다(사용자 반려). 공통 끝마감·반복부를
  온전히 놓고 수관이 가린다. 완성 몸통이 들어가지 않는 돌출부만 1행씩 후퇴시킨다.
  연구의 적용 범위·출처는 `village-layout-research.md`, 복구 화면은
  `reports/2026-09-21-restore-original-forest-trunks.md` 참조.
- 명시된 숲 띠·compact 마스크는 기존 2열×3행 조립을 유지한다. 이 경로는 남쪽 노출 경계
  **같은 행**에서 밑동을 시작한다. `forest-cabin`의 좌/우 끝마감과
  2열 반복부 `[[1425,1350],[1429,1428],[1433,1432]]`를 사용하며 항상 3행 전체를 놓는다.
  끝마감이 안 들어가는 돌출부는 수관 마스크에서 제거한다. 밑동·뿌리를 잘라 맞추지 않는다.
- 시공 draft의 `prepareVillageTreeKit`만 `defaults/forestGrove.ts`로 어휘를 확장한다.
  참조 칩셋의 47개 연결 조각은 기존 `tileGrafts` 경로로 현재 마지막 타일 뒤에 추가한다.
  `forest_harmony_grove_47`은 독립 그룹이다. 옛 1617·수관 그룹·잠긴 메타데이터·기존 graft는
  덮지 않으며, 사용자 확장 슬롯이 있어도 그 뒤에 추가한다. 조회/그래픽 미리보기는 변이하지 않는다.
  47칸 뒤 11칸은 수관 속의 깊이 변형(`interiorVariants`, 잎 채움)이다. 페인터가 끝에 `shadeForestCanopy` 로 고른다.
- 승인 원본은 `forest-cliff-village-atlas.png`; 새 그림 생성이나 참조 맵 수정은 없다.
  Phaser preload·공통 graft bake·내보내기가 같은 번들 소스를 사용한다.
  `authorVillageScope`는 이 결정론적 추가 결과만 허용하며 다른 칩셋 변경은 계속 거부한다.
- 일반·compact·형태별 마을과 지형 숲 패스가 같은 페인터를 쓴다. 과수원/집 주변의 개별 나무는
  완성 나무 스탬프를 유지한다. 합본 마을은 기존 산포 경로를 유지한다.
- 숲 실측은 실제 타일셋 그룹으로 수관 칸을 센다. 기존 `tree2x2Clusters`에 가짜 나무 개수를
  더하지 않으며, 필수 숲 검사는 3개 완성 활엽수 또는 36칸 연결 수관을 큰 군락으로 인정한다.
- 관측: `reports/2026-09-21-forest-groves.md`; 계약: `test/forestGroves.test.ts`(미실행).


검색은 실제로 길다 — 실측 31.18초. 그동안 사용자에게 보이는 것은 세 겹이다.

1. **작업 카드 상태 문구.** 검색이 시작되면 `웹에서 참고 작품을 찾는 중… (십 초 정도 걸릴 수 있어요)` 로 바뀐다.
   이전에는 `작업 중…` 만 보여 멈춘 것처럼 읽혔다. 실행 턴과 계획 턴 두 경로에 모두 걸었다 —
   「해리포터 같은 게임」 시나리오가 검색하는 자리가 바로 계획 턴이다.
2. **작업 과정 타임라인.** 툴마다 `◌ 웹 검색 · 실행 중` → `✓ 웹 검색 · 완료 · 31.18초` 행이 남고,
   행에는 `00:12 · 조수 · 31.18초` 처럼 트레이스 시작 기준 경과가 붙는다(`aiActivityView` 의 `clock`).
   기본 표시 수준은 「간단히 보기」(brief)이고, 설정에서 생략·자세히·매우 자세히로 바꾼다.
3. **중지 버튼.** 턴이 도는 동안 계속 보인다(`ai-run-stop`).

`web_search` 라벨이 사전에 없으면 타임라인이 `web search` 라는 영문을 그대로 보여 준다(2026-09-21 실측:
`label="web search" icon=wrench group=build`). 지금은 `웹 검색` · 돋보기 아이콘 · 조회 그룹이다.

## 참조 작품 비유 → 자율 웹 검색 (2026-09-21)

사용자가 실존 작품을 비유하면(「해리포터 같은 게임 만들고 싶다」) 조수가 **설계 전에 스스로 검색**하고
그 사실로 계획을 세운다. 이전에는 `mode=other` 로 분류되며 참조가 조용히 사라져 검색 계기가 없었다.

- **`referenceWork` 는 의도 선언의 사실이다.** `IntentDeclaration.referenceWork`(문자열|null)에 작품명이 남고,
  `formatIntentNote` 가 `[참조 작품]` 계약을 붙인다 — 검색하라, 암기로 추정하지 마라, 고유명사는 그대로 쓰지 마라.
- **authoring 게이트에 묶지 마라.** 파서가 `create|modify` 에만 실어 보내면 「만들고 싶다」(mode=other) 발화에서
  조용히 사라진다(2026-09-21 실측: referenceWork=null, tools=[]). 지금은 모든 모드에서 보존한다.
- 장르·스타일 설명(「중세 판타지 RPG」)은 작품명이 아니다 — 선언 프롬프트가 그 경계를 가르친다.
- 시스템 프롬프트(`piAgent/systemPrompt.ts`)도 같은 규칙을 말한다: 지식밖의 사실은 (a) 최신 사실,
  (b) 실존 작품 비유 두 갈래로 검색한다.

### 죽은 Codex 자격이 검색·완성을 영구히 막던 문제

편집기 저장본(`~/.oprn/oh-my-pi-auth.json`)의 Codex 자격이 만료되면 갱신을 시도하는데, `codex` CLI 같은
다른 도구가 먼저 갱신했으면 `refresh_token_reused` 로 실패한다. 그때 CLI 로그인은 더 신선할 수 있는데도
`resolveRequestApiKey` 가 저장본만 보고 던져서 **모든 검색·완성이 그 행에 묶여 죽었다**(2026-09-21 실측).
지금은 갱신 실패 시 `adoptCodexCliCredentials` 로 CLI 자격 채용을 한 번 시도하고, 그것도 못 쓰면 원래
오류를 올린다.

### 검증

`~/.bun/bin/bun run scripts/ai-reference-work-live-test.mts` — 의도 선언 → 참조 노트 → Pi 루프를
편집기와 같은 경로로 통과시킨다. 판정은 실제 실행된 툴 호출과 출처 URL 이다.
실측 2026-09-21: `referenceWork="해리포터"`, 실행 툴 `["web_search","get_project_summary","read_project_wiki"]`,
출처 `harrypotter.com/features/everything-a-first-year-should-know-about-hogwarts` 외 2건, 판정 PASS.
회귀: `test/intentDeclaration.test.ts` 의 「참조 작품 비유 — 검색을 부르는 계약」 6케이스.

## 조수 웹 검색 도구 (2026-09-21)

조수가 `web_search({query})` 로 인터넷을 검색한다. 레지스트리 등록은 `src/editor/tools/webSearchTool.ts`,
업스트림 계약은 `scripts/lib/codexWebSearchRuntime.ts`, Pi 배선은 `scripts/lib/piAgentRuntime.ts` 다.

- **검색 엔진은 Codex(ChatGPT) 백엔드다.** 조수 제공자가 Antigravity(Gemini) · Claude(공장 기본, 2026-11-16)여도 검색은
  ChatGPT 구독 자격으로 나간다 — `tools:[{type:"web_search"}]` + `stream:true` 계약을 실측으로 고정했다
  (`stream:false` 는 업스트림이 400 "Stream must be set to true" 로 거절한다. 비스트리밍은 존재하지 않는다).
- **자격은 서버 경계에만 있다.** `resolveRequestApiKey("openai-codex")` 가 동반 서비스에서 해결해
  워커로 넘기고(`codexApiKey`), 브라우저로는 나가지 않는다. Codex 미로그인이면 툴이 "Codex 로그인 필요"
  로 정직하게 실패한다 — 검색 때문에 다른 턴이 죽지 않는다.
- **레지스트리 `run` 은 순수 핸드오프다.** 툴 규약(`types.ts`)이 브라우저 전역 접근을 금지하므로
  레지스트리 쪽은 `status:"ui-required"` 만 만들고, 실제 네트워크 실행은 Pi 런타임이 같은 이름으로
  갈아 끼운다(`generate_image_asset` → `imageAssetGeneration` 과 같은 분업). 그래서 레지스트리 셰이프와
  실행 셰이프가 **둘 다 선언되면 안 된다** — Pi 런타임이 레지스트리 셰이프를 이름으로 걸러낸다.
- **노출은 도메인과 무관하다.** "최신 정보가 필요하다" 는 UI 상태로 예측할 수 없어서 `core` 도메인에
  상시 노출된다. `find_tools` 발견 경로도 같은 실행 셰이프로 간다(`shapeFor`).
- 팀 실행에서도 하위 에이전트가 검색을 쓴다(`piTeamRuntime.ts` 의 `child()` 가 `codexApiKey` 를 내려보낸다).
  빠뜨리면 팀장만 최신 사실을 보고 팀원은 추정하게 된다.

검증(2026-09-21, 실제 ChatGPT 구독 자격): 레지스트리 노출·인자 거절(빈 검색어·401자)·
`codex-required` 실패 경로, Pi 루프에서 `web_search` 선언과 실제 검색 실행(PostgREST v16.3 답변 +
GitHub 출처 6건), `find_tools` 발견 후 다음 턴 실행까지 실측했다.

## 감사 후속: 부분 갱신과 미사용 삭제 (2026-09-20)

- DB 공용 `mergeRecord`는 `mergeRecordPatch`로 중첩 객체의 생략된 필드를 보존한다. 전달한 배열은 교체하며, `kind` 변경은 이전 유니온 변형을 버린다. 빈 객체는 중첩 필드 전체 삭제가 아니다.
- 생활 스킬/가축 종 갱신은 기존 보상/그래픽/수치를 보존한다. 제작법은 기존 ID에서 미전달 필드를 보존하고, 신규 레시피의 outputItemId는 실행 시 검증한다. 날씨 패치는 계절 규칙을 병합 후 기존 정규화 경로를 탄다.
- 기본 DB 9종 삭제는 `projectDatabaseReferenceMessage(draft, ...)`, 제작법 삭제는 `craftRecipeReferenceMessage(draft, id)`를 거친다. 전역 UI store를 검사하면 다른 초안을 보호하게 되므로 반드시 draft를 전달한다.
- `prune_unused`는 로더 아이템 참조 수집기를 사용한다. 상점/전투/승급/진화/여관 분기와 동적 필드 스폰도 수집하고, 삭제 대상 트룹을 제외한 프로젝트에 남는 적 조건 참조를 보존한다. 미사용 슬롯 이름 삭제 역시 공용 스위치/변수 가드에 걸리면 생략한다.
- 자세한 범위와 남은 rename/repair 문제: `docs/reviews/2026-09-20-data-integrity-fixes.md`. 테스트 작성만 했으며 gates/vitest 미실행.

## 전투 저작 입력 수정 (2026-09-20)

## 이벤트 명령 한 줄 편집과 작은 일 범위 (2026-11-20)

- 기존 페이지의 한 줄에는 `insert_event_command`, `update_event_command`, `delete_event_command`를 쓴다. 먼저 `get_event({mapId,eventId,includeCommandHashes:true})`에서 페이지와 줄의 `index`, `branchPath`, `hash`를 읽는다. 수정과 삭제에는 읽은 해시를 `expectedHash`로 보낸다. 첫 줄의 번호는 0이고, 추가할 때는 목록 길이를 쓰면 맨 뒤에 붙는다.
- `update_event_command`의 `patch`는 한 명령의 필드를 덮어쓴다. 선택지 문구는 `optionLabels`에 현재 순서로 넣는다. 분기 안의 명령은 그 줄의 경로로 고친다. 안에 명령이 남은 분기 머리줄은 지울 수 없다.
- 호스트는 `checkSmallTaskScope(before, after, scope)`로 대사, 한 칸과 그 칸의 이벤트, 지정 자료집 항목, 이벤트 페이지 명령의 범위를 검증한다. 범위 밖 변경은 맵·이벤트·레코드 이름과 함께 돌려준다. 대사 줄에는 고유 ID가 없어 한 구간에서 문장과 화자를 동시에 바꾼 결과는 화자 수정으로 판정한다. 서로 다른 화자의 줄을 교체할 때는 삭제와 추가를 각각 검사할 수 있다.
- 기존 이벤트 명령 초안도 같은 범위 비교를 사용한다. 작은 일 화면 연결은 이후 변경에서 이 API를 호출한다.

## 이벤트 명령 AI 공용 도구 (2026-09-20)

`event_command_assist({mapId,eventId,pageId,prompt,mode?})`는 기존 이벤트의 한 페이지
명령을 자연어로 수정하는 `event` 도메인의 쓰기 도구다. 일반 조수에서는 페이지 ID를
모를 때 `get_event`로 조회하고, 장소나 맵의 실제 배치는 `get_map_region` 등 기존 조회 도구로 확인한다.
이벤트 편집기 도크는 ID와 페이지 요약을 이미 전달하므로
`event_command_assist`만 노출한다. 도크의 범위 거절은 사용할 대상 ID와 모드를 안내한다.
새 이벤트 생성·다른 페이지·페이지 조건/그래픽 변경은 하지 않는다.

- `eventCommandAssistTool.ts`가 스키마와 대상 조회를 소유한다. `asyncToolRunner.ts`가
  `runEventCommandAssist`로 생성한 후 `runToolDefinition`의 공용 draft/lint/commit 경계를 탄다.
  AssistantSession과 Pi toolAdapter가 이 비동기 경로를 호출한다. 동기 `runTool` 직접 호출은
  `async-tool-required`로 거부하며, 생성됐다고 보고하지 않는다.
- 이벤트 편집기 생성기의 리소스·참조·착지·세계관 검증 및 최대 3회 생성/수정을 재사용한다.
  세션에서는 기존 chat 함수·설정·프로젝트 성향 키를 전달한다. 조수의 도구 결과/감사/제안 흐름을
  그대로 통과하며, 생성기가 store를 직접 수정하지 않는다.
- 기본 `mode: edit`는 최종 명령 목록 전체를 교체한다. 명령 JSON이 기존 생성기의 12,000자
  상한을 넘으면 생성 전에 거부한다. `mode: append`를 명시하면 기존 목록 끝에 추가한다. 이벤트 편집기의 선택 경로가 있으면 선택 명령 바로 뒤에 추가한다.
  모호한 수정 요청을 자동으로 추가 요청으로 바꾸지 않는다.
- 생성 전 프로젝트 사본을 사용하고, 완료 시 프로젝트 identity와 내용을 재확인한다.
  취소 또는 프로젝트 변경 시 적용하지 않는다. `dryRun`은 ctx.project도 갱신하지 않는다.
- `test/eventCommandAssistTool.test.ts`: 페이지/기존 데이터 보존, dryRun, 누락 대상,
  긴 페이지, 명시 추가, 취소/오래된 결과, 실제 공용 생성기의 검증 재시도 계약.
  실행 결과와 브라우저 근거는 `reports/2026-09-20-event-command-assistant.md`에 기록한다.

이벤트 편집기의 생성 버튼도 `sendAiAssistantMessage` → `aiChatPanel.sendText` →
`aiTurnRunner` → `AssistantSession.sendUserMessage` 공용 경로를 사용한다.
호스트가 전달하는 `eventCommandScope`는 맵·이벤트·페이지와 선택 경로/라벨을 고정한다.
도크 요청에는 전용 시스템 지시, 현재 사용자 발화, 그 턴의 도구 호출과 응답만 담는다.
이전 공용 대화는 세션 기록에 보존한다.
`edit` 범위에선 전체 편집과 `append`가 가능하다. `append` 전용 범위에선 도구 스키마와
실행 경계 모두 명시적인 `append`만 받는다. 다른 대상은 호출 시 거부하고,
`checkEventCommandScope`로 생성 결과가 지정한 페이지의 명령에만 영향을 주는지 확인한다.
첫 도구 성공에서 작성 루프를 끝낸다. 변경이 있으면 공용 검토로 넘기고, 변경이 없으면
「변경 없음」으로 마친다. 같은 모델 응답의 남은 호출에는 보류 결과를 남긴다.
실패한 호출은 도크 요청당 최대 세 번까지 시도하며, 상한에 도달하면 실패 원인과 다시 요청하는 방법을 표시한다.
이 턴에서는 자율 적용·위키 저작·NPC 자동 보완이 금지된다.
계약은 `test/eventCommandScopedSession.test.ts`에서 확인한다.

공용 브리지는 바쁜 턴이나 대기 제안이 있으면 이벤트 요청을 거부한다. 생성 결과는
`deferApply`로 공용 검토를 거친 뒤 before/after 스냅샷을 이벤트 모달에 넘기고 공용 제안을
해제한다(채팅에 두 번째 적용 권한을 남기지 않는다). 모달은 해당 페이지 외 변경 여부와
생성 전 명령 목록을 재확인하고 기존 diff/줄 제외/직접 수정/replaceAll 한 번 적용을 유지한다.
진행 표시는 공용 상태를 읽으며 중단 및 편집기 닫기는 공용 턴을 취소한다.

검증: `test/eventCommandScopedSession.test.ts`는 실제 공용 세션의 도구 루프·범위 위반 거부·
검토를 검증한다. `test/e2e/event-ai-shared-assistant.spec.ts`는 LLM 응답만 고정하고 실제
브리지·세션·도구·모달에서 검토 전 미변경, 다른 페이지 보존, 적용과 한 번 되돌리기를 확인한다.

## 전투 저작 입력 수정 (2026-09-20)

`upsert_troop`의 기존 id에 `enemyIds`만 전달하면 로스터 교체다. 기존 `members`를
상속해 입력을 무시하지 않고 새 members를 합성한다. 이름 등 다른 필드만 바꾸면 기존
수동 배치·숨김·페이지를 보존한다. `members`를 명시하면 기존처럼 그것을 정본으로 삼는다.

M2 명령의 `commandId`와 객체 `fields`는 공통 command shape 검증에서 필수다.
중첩 분기에도 적용되며 저수준 툴은 기존 `invalid-args` 오류로 반환한다.
`COMMAND_SCHEMA`의 예시는 실제 전투 명령 `m2-098-change-enemy-hp`와 fields를 사용한다.
회귀 코드는 `dbToolsIntegrity`와 `battleReviewIntegrity`에 추가했으며 이번 세션에서는 미실행.

## NPC 공용 얼굴 매핑 연결 (2026-09-18)

`place_npc` / `make_villager`와 `eventCompile`은 `sharedCharacterFaceResolver`의 공용 자료를 사용한다.
브라우저 조수는 턴 시작 시 `/__oprn/shared-character-graphics`를 no-store로 다시 읽고,
실패하면 오래된 매핑으로 저작하지 않고 턴 오류로 처리한다. DB 탭의 읽기·저장 성공도 같은 캐시를 갱신한다.
헤드리스 동기 도구의 초기 자료는 서버 초기값과 같은 `defaultSharedCharacterGraphics()`다.
자동 얼굴은 각 페이지의 실제 charset/frame으로 찾는다. `mapped`만 changeFace를 생성하고,
`pending` / `no-face` / 없는 항목은 시트 번호나 나이로 추정하지 않는다.
명시한 최상위 face > 페이지 face > 공용 매핑 순서를 유지한다. 명시 textureKey도 공용 매핑으로 해석한다.
기존 저장 이벤트를 소급 변경하지 않는다. 회귀 계약: `test/npcSharedFaceMapping.test.ts`.

### 다른 시트 얼굴을 빌리던 근사 짝 8칸 해제 (2026-10-31)

흉상·전신은 칩 → 짝 얼굴 → 그 얼굴의 표정 세트(`sharedExpressionSetIdOf`) 순서로 정해진다. 그래서 칩이 **다른 시트의 다른 인물**
얼굴을 「근사」로 빌려 쓰면 대화 흉상이 엉뚱한 사람이 된다(폴른 스타: 사슬 참회자 People4 #0 → 소년 흉상, 심문 사제 People4 #7 → 할머니 흉상).
192칸 전체를 칩·얼굴·흉상 그림으로 대조해 8칸을 얼굴 없음으로 바꿨다: People4 #0·#6·#7, People5 #1·#5·#6·#7, People2 #0.
모두 그 얼굴이 이미 다른 칩(People1·People2·People3 의 제 짝)의 얼굴이었다. 틀린 얼굴보다 얼굴 없음이 낫다 — 필요하면 `generate_character_appearance`.

- 조수 경로(place_npc 자동 얼굴·`reconcileSharedFaceWithCharset`·`list_npc_graphics` portraitOptions·컷신)는 모두 같은 대응표를 읽으므로 따로 고칠 곳이 없다.
- 이미 저장된 호스트 파일(`~/.local/share/oprn/character-graphics.json`)은 `characterReferenceCorrections.json` 의 `revisions`(옛 행 → 새 행)로
  손대지 않은 행만 올라간다. 파서는 `mappings`·`revisions` 를 한 단계씩 따라간다(최대 4단계). 옛 `mappings` 의 해당 8행 `after` 도 새 행으로 바꿨다.
- 확인했지만 둔 것: People1 #4·#5(피부색 차이, 원본 같은 칸 짝), Actor2 #4(머리색), Modern1 #3(흉상 경로가 `MODERN_CLEAN_STEM_OVERRIDES`로
  Modern1 #1 그림을 쓴다 — 기존 결정), 폴른 스타 「방패병」 리본 흉상은 데모가 메이드 칩 People3 #5 를 방패병에 쓴 탓이다(대응표는 맞다).
- 회귀: `test/fullCharacterReferenceAudit.test.ts`(자동 얼굴 해제 목록·호스트 이전). 대조 시트는 칩/얼굴/흉상 전후 192칸.

### 캐릭터 참조 전수 교정 (2026-10-05)

현재 조수의 얼굴 검색·NPC 후보·명시 얼굴 대조는 `sharedCharacterFaceResolver.ts`의 승인된 호스트 대응표를 읽는다.
플레이어 기본값·저장본 교정은 배포된 `reviewedCharsetFaces.ts` 정본을 읽는다. 고정 JSON을 읽던 조수 검색 경로는 제거했다.
알려진 옛 공용 행 전체가 일치하는 경우만 `characterReferenceCorrections.json`으로 이전하고 저자 변경은 보존한다.
빈 얼굴 19칸은 생성 목록·DB 피커·이벤트 제안·조수 조회에서 제외한다. 업로드 대체 그림에는 이 제외와 공용 외형을 적용하지 않는다.
기존 기본 프로필 이름 33개는 `previousFaceReferenceNames.json`으로 교정한다.

걷기 321개·얼굴 1,344장·초상 2,432장·몬스터 160개·전투 대표 자세 73개와 로컬 SQLite 47개를 조사했다.
대응표 105행(이름 56·속성 81, 중복 포함), 얼굴 이름 3개, 몬스터 62항목을 고쳤다.
Monster3 #1/#4/#6·Actor4 #5의 자동 얼굴을 해제했고 18쌍을 근사로 낮췄다. Animal1 #1은 갈색 고양이다.
Animal1 #0 은 주황 코기 **강아지**다(2026-10-20 정정 — 「주황 고양이」·고양이 얼굴 `people2-09` 로 잘못 묶여 폴른 스타의 강아지 NPC 가 고양이 초상을 썼다). 얼굴은 `easyrpg-faceset-people2-08`(강아지)이다.
원본 얼굴→표정/흉상/전신은 출처 sheet/cell로 연결하며 각 그림의 장식 차이를 별도로 설명한다.
옛 generated-face-actor1-full은 실제 흉상 그림을 쓰는 배치 ID이며 공용 전신으로 설명하지 않는다.

원본 연락 시트 136쪽·변경 전후·도구 결과·범위 한계: `verify-shots/full-character-reference-audit-20261005/SUMMARY.md`.
재현 입구: `scripts/content/audit-character-reference-catalog.mts`, `render-character-reference-audit.py`,
`verify-character-reference-routes.mts`. 비공개 그림과 원본 프로젝트 정보는 git에 넣지 않는다.
브라우저 IndexedDB·외부 접근 불가 호스트·전투 전체 애니메이션은 이 판의 전수 검수 범위 밖이다.

### 얼굴 짝 전수 교정 (2026-09-28)

얼굴의 정본은 공용 대응표 하나다. 읽는 쪽은 `src/assets/reviewedCharsetFaces.ts`(zod 없이 JSON 직독 — 플레이어 번들도 쓴다).

- **조수가 넘긴 얼굴은 걷기 그림과 대조한다** (`reconcileFaceWithCharset`): place_npc·make_villager의 `face`, 페이지 `face`,
  컷신 `say.face`(화자가 이 맵 NPC·배우 이름과 하나로 맞을 때), `upsert_actor.faceResourceId`(그림만 바꿔도 따라간다).
  짝이 있으면 짝으로 바꾸고, 대응표가 "얼굴 없음"이면 뺀다. 경고를 남긴다. 대응표 밖 얼굴(업로드·생성·표정 세트)은 그대로 둔다.
  실측: 이전엔 노인 그림에 슬라임 얼굴을 넣어도 다섯 곳 모두 경고 없이 저장됐다.
- **얼굴 검색**: `list_resources(kind:"faceset")` 가 라벨·특징·짝 걷기 그림으로 찾는다. `list_npc_graphics` 결과에 `face`(짝, 없으면 null).
- **기본값**: 배우 기본 얼굴(`actorFaceDefaults.ts`)·기본 파티·시작 마을·하늘계단이 대응표를 따른다. "이름이 같은 시트가 짝"은 틀렸다
  (Actor2 ↔ FaceSet/Actor1 8~15). 옛 추정 함수(`faceGraphicForCharset`·`npcFaceGraphic`)는 지웠다.
- **억지 근사 7칸 해제**: People4 #1·#3·#5, People5 #2·#3, People2 #4, Actor3 #5 → no-face. 호스트 공용 파일에도 같은 7행을 적용했다.
- **저장본 교정**(사용자 결정: 불러올 때 짝과 다르면 전부): `src/project/faceMatchRepair.ts` 를 store 정규화(`faceMatches`)·헤드리스·
  내보낸 플레이어가 부른다. NPC는 페이지의 **첫** 얼굴만 본다(뒤 얼굴은 다른 화자일 수 있다). 닫힌 폴더에 미리 쓰려면
  `node scripts/content/repair-face-matches.mjs <projectDir> [--dry]`(저장 후 재로드·재교정 0건 확인).
- 실측(프로젝트 337곳, 읽기 전용 대조): 교정 전 배우 1,693·NPC 220건이 짝과 다름/없어야 함 → 교정 후 0건.
  회귀: `test/faceMatchAudit.test.ts`, 런타임 증거 `npm run qa:runtime -- --scenario face-match`.
- **없던 얼굴 생성(같은 날)**: 원본 얼굴 시트에 없는 사람·동물·몬스터·Scarloxy 29칸의 짝 얼굴을 AI 로 그려 넣었다
  (`generated-faceset-missing-people-00..15`, `-scarloxy-00..09`, `-monster-00..02`). 억지 근사로 해제했던 7칸도 여기에 짝이 있다.
  Animal #1 은 라벨이 "검은 고양이"지만 실제 그림은 짙은 귀의 갈색 고양이라 그림에 맞췄다.
  이제 얼굴이 없는 칸은 사물·탈것·Template·빈 칸뿐이다. 새 얼굴 추가 절차: 4x4 48px 시트를
  `public/assets/generated/faceset/` 에 두고 `scripts/slice-faceset-sheets.mjs` 의 SHEETS·MISSING_FACE_NAMES 에 등록 → 슬라이스 →
  공용 대응표에 짝 연결(번들 JSON + 호스트 파일). 출처는 `public/assets/ATTRIBUTION.md`.

# Editor AI Tools & Vocabulary

## 이식 타일 최초 검수 준비 대기 (2026-09-18)

집 시공 후 합성 아틀라스 캐시가 비어 있으면 검수가 즉시
`tileset-graft-rendering-unavailable`로 실패하던 경로를 수정했다.
`src/ai/toolImageCanvas.ts`의 `loadTilesetImage`는 기존
`awaitGraftedTilesetImageUrl`로 정확한 입력의 완전 합성을 최대 5초 기다린다.
원본 시트로 대체하지 않으며, 시간 초과와 소스 누락/합성 실패를 구분한다.
대기 종료 시 타이머·abort listener를 정리하고, 공유 베이크는 계속 진행하므로
뒤늦게 로드가 완료되면 다음 검수에서 캐시를 사용할 수 있다.
회귀 케이스: `test/toolImageGraftWait.test.ts` (최초 로드·실패·시간 초과 후 재시도).
테스트 실행은 사용자 지시에 따른다.

## paint_tiles 타일 인덱스 검증 — 유일하게 빠져 있던 가드 (2026-09-16)

실측 경로: 실제 모델(gemini-3.7-flash)에게 「타일 id 99999 를 (3,3) 에 칠해줘」를 시켰다.
모델은 먼저 `tile_query` 로 **`타일 인덱스 범위 밖: 99999 (0~479)`** 를 정직하게 받았는데,
이어서 호출한 `paint_tiles` 는 그 값을 **성공(초록 체크)** 으로 통과시켰고, 적용 후 그리드 실측에서
`map.lowerTiles[(3,3)] = 99999` 가 그대로 기록됐다(타일셋에 없는 칸이라 렌더되지 않고 «빈 칸» 이 된다).

원인: `tile` 범위 검사를 **`paint_tiles` 만** 하지 않았다. 형제 도구들은 모두 거부한다 —
`palettePresetTools` · `groupSampleTool` · `visionQueryTools` · `tileMetadataTools` ·
`v3/vocabularyTools` 가 `tile-out-of-range` 를 던진다.

계약(고정된 것): `paint_tiles` 의 합법 정의역은 **-1(비움) 과 0~count-1** 뿐이고, 그 밖은
`tile-out-of-range` 로 거부된다. 거부는 **지도를 그대로 둔다**(부분 적용 없음). `tileLayerHome()` 이
범위 밖 값에 대해 `priority[tile] ?? "lower"` 로 조용히 lower 를 돌려주던 폴백은 이제 검증을 통과한
값에만 적용된다.

회귀 고정: `test/tileToolsV2.test.ts` 의 «paint_tiles 타일 인덱스 계약» 4건
(범위 밖·음수 상한 밖 거부 / -1 허용 / 경계값 count-1 정상).

## 오프닝 미디어 배선 — 스틸 카탈로그·배경음악·부분 편집 (2026-09-14)

사용자 지적: "이미지 생성이야 codex cli 나 뭐 그런것들로 만들게 할 수 있잖아". 맞았다 — 생성 인프라는 이미 범용인데
**오프닝만 배선이 빠져** 그 산출물을 못 받고 있었다.

- 실측(빈 프로젝트): 오프닝 그림 슬롯이 보던 `image` 카탈로그는 **457개 전부 아이템 아이콘**(`cc0-jetrel-*`)이고,
  전체화면 아트인 `backdrop` 29 / `title` 13 은 탭과 툴 양쪽에서 **거부**됐다(런타임은 멀정히 렌더한다).
  생성 버튼(`AI_GENERATABLE_PICKER_KINDS`)도 title/backdrop/monster 에만 붙어 오프닝 슬롯엔 없었다.
- 시네마틱 전용 picker kind **`still`** 을 신설(`resourceOptions.ts`): 배경화 → 타이틀 아트 → 생성·업로드 그림 순으로 앞에 놓고,
  마지막에 기존 `image` 카탈로그를 통째로 이어 붙인다. 즉 `still ⊇ image` — **아이콘으로 저작해 둔 기존 오프닝·게임오버 배경이
  "종류 불일치"로 사라지지 않는다**(동일 함정을 `cc0-se-` 주석이 이미 경고하고 있었다). 탭(`databaseCinematicMediaFields/Actions`)과
  툴(`cinematicTools`)이 같은 kind 를 쓴다. 아이콘·이미지 슬롯 동작은 불변.
- `AI_GENERATABLE_PICKER_KINDS` 에 `still: "backdrop"` 추가 → 오프닝 그림 슬롯의 피커에 기존 "AI로 만들기"가 그대로 붙는다.
- 새 툴 2개:
  - `edit_opening`(write) — `op: append|insert|update|remove|move|settings`. 전체 재작성 없이 장면 하나·순서·
    시퀀스 설정만 고친다. **건드리지 않은 기존 장면은 재검증하지 않는다** — 삭제된 업로드를 참조하는 오래된 장면이
    새 편집을 통째로 막는 사도를 피한다.
  - `generate_opening_image`(세션 쓰기) — 프롬프트를 전체화면 지시로 감싸 이미지 모델을 호출하고,
    등록은 **기존 `upsert_resource` 쓰기 툴로** 한다(제안·diff 회계를 그대로 타고 dataUrl 은 전사에 남지 않는다).
    헤드리스에서는 `status:"ui-required"` 만 돌려준다(`generate_character_appearance` 과 같은 계약).
    세션 드래프트에 쓰는 이유: 세션은 `cloneDetachedDraft` 위에서 돌아서 **스토어에 직접 써다 넣으면
    뒤이어 호출되는 `set_opening` 이 그 id 를 못 찾는다**.
- `CinematicSequence.musicResourceId`(시퀀스 배경음악)을 툴·탭·런타임에 함께 배선. `list_opening_media` 에 `kind:"music"` 추가,
  그림 후보는 `group`(배경화/타이틀 아트/그림/아이콘)을 함께 돌려 모델이 전체화면에 아이콘을 고르지 않게 한다.
- **툴을 늘릴 때의 새 제약(2026-09-14 실측)**: 툴 카탈로그 228툴 = **98,357 토큰**이다. 모델 창이 128,000인 경우
  (카탈로그의 `gpt-5.3-codex-spark`, 그리고 **모르는 id 의 보수 폴백**) 예비분 16,384 를 뺀 약 13,000 토큰이
  대화·원본 매니페스트의 전부다. 이번 툴 2개(+약 470토큰)만으로 `test/aiWorkItemOutcomeGateSmoke.test.ts` 가
  `original-context-window-exceeded: no room for the original context manifest` 로 **턴 자체가 죽는** 상태가 됐다
  (`contextBuilder.buildGroundedRequest` → `originalContext.message`). 그 픽스처는 임의 모델 id 를 쓰고 있어
  실제 카탈로그 모델로 바꿨 복구했고, 천장은 `test/aiToolCatalogBudget.test.ts` 래칧(99,000토큰)으로 드러냈다.
  좀은 창에서 툴을 줄이거나(도메인 스코핑) 매니페스트를 줄이는 결정은 **아직 없다 — 다음 툴 추가 전에 필요하다**.
- 계약: `test/openingStillCatalog.test.ts`(스틸 순서·호환 꼬리·기존 카탈로그 불변),
  `test/openingEditTools.test.ts`(부분 편집 5종 op · 경계 14가지 거부 · 음악 저장·참조 검증·내보내기 수집),
  `test/openingMusicRuntime.test.ts`(반복 재생·장면 전환 유지·종료/건너뛰기 정지·재생 불가 시 진행 보장),
  `test/e2e/database-opening-still-media.spec.ts`(탭에서 배경화 선택·AI 생성 버튼·배경음악 저장),
  `scripts/qa/runtime/ai-opening.scenario.mjs`(출하 플레이어에서 배경화 스틸 + `cinematic-music` 존재·종료 후 소멸).

## 오프닝 시네마틱 AI 저작 — system.opening (2026-09-14)

2026-09-22: `list_opening_media(kind:"image")`는 반드시 `still` 피커를 조회한다.
일반 `image` 피커를 조회하던 누락을 수정했다. 검수된 스틸에는 실제 그림 설명
`description`, 분위기 `mood`, 서사 용도 `useCases`, 같은 세계관 `series`, 제약
`cautions`, 오프닝 적합 여부 `suitableForOpening`가 함께 반환된다. 공백으로 나눈
검색어를 모두 일치시키므로 `겨울 신전`, `해저 비밀`로 찾을 수 있다. 생성 계획과
미검수 이미지는 후보에 넣지 않는다. 상세: [opening-still-pack.md](opening-still-pack.md).

사용자 요청: "사용자가 커스텀한 오프닝을 에디터 내에 있는 ai 를 통해 할 수 있게 만들고싶음".

- 실측 공백: `system.opening` 은 DB 「오프닝」 탭(`db-tab-opening`, `databaseCinematic*`)으로만 저작됐고
  **어떤 AI 툴도 쓰지 못했다**. `script_cutscene_preset` 은 이벤트 커맨드 프리셋(회상/엔딩)이라
  New Game 재생 경로가 다르고, `set_title_screen` 은 타이틀 화면 전용이다. `list_resources` 는
  kind `tile/charset/monster/backdrop/bgm/se` 만 지원해 업로드 `picture`/`movie` 를 발견할 경로가 없었다.
- 새 툴(`src/editor/tools/cinematicTools.ts`, domain `system`):
  - `get_opening`(read) — 없으면 `opening:null` 이며 기본값을 만들지 않는다. 꺼진 시퀀스·미존재 참조를 warning 으로 보고.
  - `set_opening`(write) — 장면 목록 **전체 교체**. `kind`는 `text|image|video`,
    장면당 `id`(생략 시 `opening-scene-<순번>`)·`narration`·`durationMs`(0~120000 정수, 0=확인 입력/영상 끝)·
    `resourceId`(image/video 필수)·`motion`(image 전용 `none/fade/pan/zoom`)·`narrationAudioResourceId`.
    장면 100개 상한, 빈 id·중복 id·없는 리소스 id·종류에 맞지 않는 필드(`text`의 `resourceId`, `video`의 `motion`)를 거부한다.
    `enabled` 생략 시 기존 값 유지(없던 시퀀스면 true) — 꺼진 채 장면만 쌓이면 warning 으로 알린다.
    2026-10-28: `scenes` 는 필수가 아니다 — 생략하면 지금 장면을 두고 켜고 끄기·음악만 바꾼다(`{enabled:false}` = 끄기).
    장면이 없던(또는 비어 있던) 오프닝에 새 장면을 주며 `enabled` 를 빼면 켠다. `"true"/"false"` 글자도 받는다(`openwiki/assistant-v2.md` 「게임 조립 기본값」).
  - `remove_opening`(write) — 시퀀스 자체를 제거(장면 일부 삭제는 2026-09-14 이후 `edit_opening(op:"remove")`).
  - `list_opening_media`(read) — `kind:"image"|"movie"|"sound"` 후보. 이미지 장면은 DB 이미지 슬롯과 같은 목록을 쓴다
    (2026-09-14부터 그림은 `still` 카탈로그, `kind:"music"` 추가 — 위 절 참조).
- 리소스 후보 정본: `listDatabaseResourceOptions`(+kind 매칭)를 `src/editor/resourceOptions.ts` 로 옮겨
  DB 피커와 AI 툴이 **같은 목록**을 본다. 툴 레이어가 DOM/스토어를 무는 피커 모듈을 집어오지 않도록 순수 모듈로 분리했고,
  `databaseResourcePickerDialog` 는 그대로 re-export 하므로 기존 import 경로는 유지된다.
- 노출: 레지스트리(system) + 툴 능력 색인(`TASK_RECIPES` `opening-cinematic` 레시피) + 시스템 프롬프트 규칙 25.
  `remove_opening` 은 `ESCALATION_DENYLIST` 에 넣었다 — 이름이 스쳤다는 이유로 자동 승격되면 작성 장면이 통째로 사라진다.
- 계약: `test/cinematicTools.test.ts`(3장면 저작 + `serialize/deserialize` 왕복, 경계·오류, DB 피커 목록 패리티),
  `test/aiEditorReachParity.test.ts` REQUIRED_FACADES 에 `set_opening → system.opening`,
  `test/aiToolCapabilityIndex.test.ts` 색인 상한 4,800 → 4,900(실측 4,811자/활성 226툴 — 조용한 상향 금지 규칙에 따라 함께 기록).
- 런타임 소비는 기존 그대로다: `player.ts` 가 New Game 직전에 시퀀스를 재생한다(`runtime-sessions.md`).

## 도면 문법에 wing(세로 복도) 추가 — 실루엣 변주와 물건 대체군 (2026-09-11)

사용자 지적: "저 화톳불이랑 집의 구조 뭐 이런걸 좀 변주해야하는 게 아닌가". 실측이 맞았다.

- 도면 문법이 `row` / `double-row` 둘뿐이었고 **둘 다 "북쪽 방 줄 → 가로 복도 → 남쪽 홀"** 로 가로 밴드를
  쌓는다 → 어떤 시설을 지어도 같은 샌드위치 실루엣(`conceptLayoutDoubleRow.ts`).
- 물건은 카탈로그 55종인데 초안 19종이 쓰는 건 47종이고, 그마저 `window·box·crate·table_chairs·counter·
  cabinet·bookshelf·stove·barrel·bed_v·clock·plant` 12종에 쏠려 있다. **난방 계열(`hearth`,
  `stone_hearth_lit`, `stone_hearth_unlit`, `flue`)은 정의돼 있으나 어느 초안도 안 쓴다**(미사용 8종 중 4종).
  칩셋 실측: 그림 있는 타일 478칸 중 물건이 쓰는 건 129칸 → 349칸이 미사용(새 물건 재료).

변경:

1. **`layout: "wing"`** — `src/editor/conceptLayoutWing.ts`. 방이 **세로 복도** 좌우(동·서)에 남북으로
   늘어서고 홀이 맨 남쪽에 선다. 방마다 복도 쪽 열에 문(innerDoors)을 내고, 벽·천장은 파이프라인이
   바닥 마스크에서 파생하므로 기존 벽 문법이 그대로 성립한다(실측: 18×27 wing, 방 8개, 문에서 BFS 로
   전 방 도달). `CONCEPT_LAYOUT_KINDS` 에 추가 → plan 스키마 enum·DB UI 라벨·검증이 자동으로 따라온다.
2. **`get_concept_facility` 응답에 `vocabularyGroups`** — 같은 역할의 대체 물건군(잠자리/난방·조리/
   식사·작업대/수납/좌석/바닥깔개/벽장식/층계). designHint 에 "템플릿 물건을 그대로 베끼면 모든 실내가
   같은 구조물로 채워진다 — 같은 역할의 다른 물건을 최소 둘 이상 골라라" 를 명시. levers 에
   `shape rect|l|alcove`(ㄱ자·벽감)와 `layout wing` 도 실었다.

회귀: `test/conceptWingLayout.test.ts`(복도 동·서 배치, 세로 복도, 홀 남단, 문에서 전 방 도달, 미지 layout 거절).

아직: 새 물건 정의(미사용 349칸)와 배치 문법 변주(같은 물건의 벽·러그·구석 배치를 시드로 흔들기).
### 후속: 석조 화로는 복도 끝 알코브에 (2026-09-11)

사용자 지적: "석조 난로의 위치는 거실이나 복도의 끝 이런 데에 있어야하지 않겠냐".

- 3×3 석조 화로는 방 하나를 다 먹는 설비인데도 아무 자리에나(작은 객실 벽 등) 앉았다. 카탈로그 role 을
  손대는 대신 **id 계열**(`hearth`·`stone_hearth_lit`·`stone_hearth_unlit`)로 규칙을 세웠다 — 카탈로그
  role 은 타일 의미 계약(`test/interiorObjectCatalog.test.ts` 의 role↔타일 세트 검증)이라 임의 값을 넣으면 깨진다.
- composer: 복도(`walkway`)의 화로는 `north-end` 슬롯(= 복도 끝)으로 보낸다. 거실·홀에서는 종전대로
  `wall-north` 로 북벽에 앉는다.
- wing 도면에 **복도 끝 알코브**(`CORRIDOR_NOOK_H = 4`)를 미리 비워 둔다 — 3열 복도를 3칸 막으면 통행이
  끊기므로, 화로 자리를 방 구간 위에 따로 둔다. 화로가 없으면 넓은 복도 끝으로 남는다.
- 통행선(lane) 예외: 복도 lane 은 복도 전체를 덮어 막는 물건이 설 자리가 없다. 끝 알코브 전용
  `freeForEndNook` 이 lane 을 점유로 보지 않되, `preservesAccess` 는 그대로 돌려 **화로 뒤쪽에 남는
  상호작용(문·계단)이 있으면 후보에서 탈락**시킨다(통로를 끊는 배치는 안 된다).
- 회귀: `test/conceptWingLayout.test.ts` — 화로가 복도 북단(끝)에 서고, 자리 없음 경고 0, 문에서 모든 방 도달.


### 팔레트 확장 — 안 쓰던 칩셋 그림 16종을 물건으로 (2026-09-11)

실측: 실내 칩셋은 그림 있는 타일 **478칸**인데 물건 55종이 쓰던 건 **129칸**뿐이었다. 그래서 어떤 실내든
`window·box·crate·table_chairs·counter·cabinet·bookshelf·stove·barrel·bed_v·clock·plant` 12종이 돌아왔다.

`INTERIOR_TILE_SEMANTICS` 의 라벨로 미사용 타일을 골라 **16종을 새로 정의**했다:
`window_white`(54) · `window_lattice`(174) · `glass_pane`(81) · `curtain_red`(142,143,172,173 2×2) ·
`curtain_tail`(202) · `chair_back`(267) · `chair_red`(446,476) · `chair_fallen`(384) · `table_round`(236) ·
`altar_stone`(374) · `vase_flowers`(296) · `bottle_set`(237) · `glass_shards`(417) · `armor_leather`(292) ·
`ladder_tall`(473) · `stairs_plain`(475). 전부 role=null 로 선언한다 — role 은 타일 의미 계약
(`test/interiorObjectCatalog.test.ts`)이라 임의 값을 넣으면 그 테스트가 깨진다.

**함정(실측):** `INTERIOR_TILE_SEMANTICS` 는 라벨 묶음들을 이어 붙여 만든 **밀집 배열**이라
`forEach` 의 인덱스(배열 위치) ≠ 타일 id 다. 진짜 id 는 `entry.index` 다. 배열 위치로 고르면
창문 자리에 풀숲·돌이 나온다(카드 렌더로 16종을 한 장씩 뽑아 눈으로 잡았다 — 이 검증 단계를 건너뛰면
그림이 깨진 물건이 카탈로그에 들어간다).

`CONCEPT_VOCABULARY_GROUPS`(place_concept 응답)에 새 id 를 연결해 모델이 고를 수 있게 했고,
갤러리 렌더 16장(문법 3종 × 시설 15종 × 시드)으로 확인했다.

## 실내는 찍어내지 않는다 — place_concept 은 설계를 요구하고, author_house 는 interiorPlan 을 받는다 (2026-09-11)

사용자 지적: "왜 실내를 건설할라 하면 다 똑같이 나오냐 / 도면 기반으로 똑같은 것만 찍어내는 게 문제리라".
실측이 맞았다 — `oprn-f51b995ac9`(30채 마을)의 집 실내 12개는 전부 13×10 이고 **lower 레이어 해시가 12/12 동일**,
`oprn-b3ce25d38a`(집 6채)는 전부 16×16·문 (8,13) 에 셀 차이 0.8~7%(침실 러그 유무·침대/시계 자리)뿐이었다.

원인은 두 AI 경로 모두 "설계 없이 시공" 이 기본값이었던 것이다.

- `place_concept` 은 `plan` 을 생략하면 `facilityAsPlan(템플릿)` 을 그대로 지었고(`designNote` 경고만 남겼다),
  `author_house(interior:"linked-interior")` 는 실내 설계 인자 자체가 없어 `resolveHouseConcept` 이 고른
  시설 템플릿 1장(민가)을 매번 찍었다. 시드가 흔드는 것은 러그·침대 위치뿐이고, 실내 도면은 코드가
  `layoutConceptFacility` 로 결정론적으로 만든다(같은 장소 목록 ⇒ 항상 같은 방 배치).
- 코드에 이미 있던 절차 도면 21종(`buildHouseInteriorPlan`, scale 4 × program 6)은 프로젝트가 있으면
  전부 우회된다(`resolveHouseConcept` 이 코드 초안으로도 성공한다).

변경:

1. `place_concept` — `plan` 생략은 `concept-plan-required` 로 **거부**하고, 템플릿과 구조가 같은 plan 은
   `concept-plan-identical` 로 거부한다(`plansStructurallyEqual`). 설계를 요구하는 오류 문구가
   `get_concept_facility` 로 읽을 것(장소 수·크기·구역·층·물건)을 그대로 알려 준다.
   사용자가 "템플릿 그대로" 를 명시했을 때만 `template: true` 로 통과하며, 결과에
   `data.designSource: "template"` + `designNote` 가 실린다.
2. `author_house` — 집마다 `interiorPlan`(place_concept plan 과 같은 모양, 공용 스키마
   `schemaShapes.CONCEPT_PLAN_SCHEMA`)을 받아 그 도면을 짓는다(`resolveDesignedInterior` →
   `createHouseInteriorMap({interiorConcept})`).
3. 프롬프트(`contextBuilder` 규칙 11)도 같은 문장을 싣는다: 실내는 매번 설계한다.

회귀: `test/placeConceptTool.test.ts`(생략/복사 거부 + `template:true` 탈출구), `test/interiorConceptRoutes.test.ts`
(`interiorPlan` 이 템플릿 대신 서고, 생략은 경고). 초안 자체를 검사하는 테스트(시설 초안 묶음·타일 계약·inn
물리 계약 12개 파일)는 이제 `template: true` 로 의도를 명시한다. `docs/tool-catalog.md` 재생성 필요
(`node scripts/generateToolCatalog.mjs`).

## 초안은 씨앗이고 저작본만 도면 정본이다 — 절차 도면 되살리기 + 실내 다양성 리포트 (2026-09-12)

위 절의 두 미착수 항목을 끝냈다. `createHouseInteriorMap` 의 도면 정본은 이제 세 갈래다
(`InteriorMapResult.interiorSource`):

- **designed** — 호출자가 `interiorPlan` 을 넘겼다(`resolveDesignedInterior`). 최우선.
- **authored** — 프로젝트 꾸러미의 시설이 코드 초안과 **구조가 다르다**(`isCodeDraftFacility`:
  layout·wall·`plansStructurallyEqual` 비교. 라벨만 바꾼 초안은 여전히 초안). 저작본의 도면을 그대로 짓는다.
- **seed** — 꾸러미가 없거나 초안 그대로다(복제본이 scratch 에 얹혀 있어도 구조가 같으면 초안).
  절차 도면(`buildHouseInteriorPlan`, scale×program)으로 실루엣을 내고 초안의 장소·물건을 방 테마에
  묶는다(`bindInteriorConceptPlan` → concept 오버레이는 `facilityId:"composed"`). 씨앗 바인딩이
  `ToolError` 로 실패하면(테마에 맞는 장소 없음) 도면만 두고 어휘 문법으로 꾸민다.

`build_village` 의 연결 실내도 같은 경로를 탄다(`VillageHouseInteriorRef.designSource`).

실내 다양성 리포트(`src/editor/tools/interiorVariety.ts`)는 외장 `houseVariety` 와 같은 관찰 고리다:
시공 직후 각 층 맵의 `roomHarnessPlan` 을 되읽어 도면 서명(방 배치·문 — 가구 위치 흔들림은 제외)과
물건 세트(concept 오버레이 objectId 합집합)를 집계한다. 도면 기록이 없는 맵은 하부 레이어 자체가
서명이다(최초 실측이 lower 해시 비교였던 계보). `author_house` 는 `data.interiorVariety` + summary
한 줄(`실내 N채 · 도면 M종 → verdict`)에 싣고, `build_village` 는 `data.interiorVariety` + 경고에 싣는다.
verdict 는 `diverse`/`mixed`/`monotonous` — 도면 60% 미만이 고유하면 mixed, 1종이면 monotonous 다.
경고 문구는 반복 도면 라벨×횟수, 물건 세트 동일(`vocabularyGroups` 로 갈라라), seed 출처 채수를 짚는다.

회귀: `test/interiorSeedFallback.test.ts`(초안 판정·seed/authored/designed 출처·리포트 verdict·물건 세트).
저작본 경로를 검사하던 기존 테스트는 "구조를 고친 꾸러미" 를 쓰도록 고쳤다 — 초안 그대로면 이제
seed 경로이므로(여관 다층·저택 폴백·`facilityId:"composed"` 단언).

## 맵 생성 테두리 옵션은 모델에게 주지 않는다 (2026-09-11)

사용자 보고: "맵을 AI 조수에게 생성시키면 맵 외곽에 벽을 친다". 실측으로 원인은
`mapTools.ts` `create_map` / `generateMapTool.ts` `generate_map` 의 `border: "wall"` **옵션 자체**였다.

- 기본값은 두 툴 다 `none` 이고, 실제 세션 62건 중 `wall` 은 7건 — 전부 **동굴·던전·지하실** 맵이다.
  사용자가 벽을 요청한 적은 없다(같은 로그의 사용자 발화 128건에서 테두리 요청 0건). 모델이
  "동굴이면 막아야 한다"고 스스로 판단해 골랐다.
- 설명문을 "명시 요청 때만" 으로 바꾸는 것만으로는 멈추지 않는다. 같은 발화·같은 모델에서
  스키마에 enum 이 있으면 3/3 `wall`, 없으면 0/3 (동반 서비스 직접 호출 A/B, `gemini-3.7-flash`).
  **선택지를 주는 것 자체가 유인**이다.
- 그래서 `toOpenAiTools()` 가 내보내는 파라미터에서 `border` 를 뺐다. `run()` 은 인자를 계속
  받는다 — 스크립트·테스트·과거 대화 재생이 같은 결과를 내야 하기 때문(`ai-tools-deprecation-roadmap`
  1~2단계와 같은 형태). 오타 값은 스키마 검증 대신 `run()` 안에서 `invalid-args` 로 거부한다.
- 회귀: `test/toolsMapManagement.test.ts`("모델 노출 스키마에서 border 를 뺐다"),
  `test/generateMap.test.ts`(같은 이름). 런타임 케이스(`border:"wall"` 봉인, 오타 거부)는 그대로 남는다.
- 참고: `create_map` 의 테두리는 타일셋과 무관하게 `TILE.WALL`(306) 을 쓴다 — 다른 칩셋에서는
  다른 그림이므로 애초에 일반 옵션이 아니었다. 실내(place_concept / 실내 세션)의 벽은 설계상 정상이며
  이 변경과 무관하다.

## 맵 전체 청소 `clear_map` — 파괴적 한 콜 + 사용자 허가 모달 (2026-09-11)

`src/editor/tools/mapTools.ts`(MAP_TOOLS) · 승인 페이로드 `src/ai/mapDestructionConfirm.ts` ·
적용 게이트 `src/editor/tools/applyChangesetToStore.ts` · 표면 `src/editor/panels/aiProposalCard.ts`.

맵 전체를 한 번에 비우는 툴이 없어서, 모델이 `tile_erase`/`clear_region` 로 **맵 크기를 먼저
조회해 사각형을 계산**한 뒤 호출했다. `clear_map` 은 그 왕복을 없애고, 대신 "타일만 지운다"는
경계를 이름에 못박는다.

| 계약 | 값 |
|---|---|
| 인자 | `mapId`(필수), `fill`(`grass` 기본 / `empty`=허공), `events`(`keep` 기본 / `remove`), `confirmDestroy`(**true 여야 실행**) |
| `confirmDestroy` 없이 호출 | 커밋 없이 `invalid-args` + 예시 문구(맵 이름·칸 수를 함께 알려준다) |
| 지우는 것 | 하위·상위 타일 전량, 타일 스택 |
| 안 지우는 것 | 필드 스폰·명명 로케이션·`layoutPlan`·`structurePlacements`·맵 속성·맵 자체(= `remove_map`) |
| `fill:"empty"` + 시작/전송 칸 | 그 칸은 **남기고** 경고한다(`passageProtectedCells`, `tile_erase` 와 같은 정책). 시작 위치가 통행 불가면 `start-position` lint 가 커밋을 막기 때문이다 |
| 완성된 집 | 기록된 소유 영역이 있으면 `protected-house-write` 로 **거부**(선언·승인과 무관한 러너 불변식) |
| 되돌리기 범위 | `MAP_ONLY_WRITE_TOOLS` 에 등록 → undo 스냅샷 1개가 그 맵만 되돌린다 |

**왜 이 툴만 사용자 허가 모달인가.** 2026-09 정책은 "변경 확인 팝업 없음, 복구는 되돌리기"다
(`src/ai/approvalPolicy.ts` 머리말). 그 판단의 전제는 *무엇이 사라졌는지 사용자가 화면에서 봤다*이고,
맵 규모 파괴는 그 전제를 깬다 — 한 콜로 맵 전체가 바뀌므로 적용 전 화면과 결과가 다른 맵이다.
그래서 소실 규모가 승인 UX 를 가르고, 등록 지점은 하나다:

- `MAP_DESTRUCTION_TOOLS`(`approvalPolicy.ts`) — **이름 기반** 판정. 모달 문안을 만들 때 쓴다.
- `removedMapIds`·`emptiedEventMapIds`(같은 파일) — **내용 기반** 판정. base ↔ 제안의 실제 차이를
  본다. 툴 이름이 무엇이든, 아니 이름을 아예 안 넘겨도 맵·이벤트가 사라지면 걸린다.
- 채팅 표면: `aiProposalCard` 가 적용 **직전** `showConfirm` 을 띄운다. 취소는 적용도 되돌리기도
  아니다(무변경). 모달 요청은 `applyingCalls.add` **앞**에서 만들어 취소가 재시도를 막지 않는다.
- 자율 런: `AssistantSession.maybeAutoApplyMilestone` 이 이 배치를 **자동 적용하지 않는다**
  (모달을 띄울 사람이 없다). 초안은 남고 표면에서 확인 후 적용된다.
- 안전망: `applyProposedProject` 가 **(a)** base 대비 맵이 사라졌거나 이벤트가 전멸했거나
  **(b)** `toolNames` 에 맵 규모 파괴가 있으면, `mapDestructionApproved !== true` 일 때
  `map-destruction-unapproved` 로 거부한다.

  > **2026-09-17 정정.** 여기엔 원래 "`/pi` 처럼 자기 검토 카드를 가진 표면은 실제 툴 이름을
  > 넘기지 않아 스스로 빠진다"라고 적혀 있었다. 틀렸다 — Pi 에는 그 카드가 없었다. 실측에서
  > 「맵 전부 지워줘」 한 줄이 맵 16개를 4개로 줄였는데, `toolNames` 가 `["pi_agent"]` 라
  > 이름 게이트가 한 번도 울리지 않았고 확인 모달도 거부도 없이 곧장 「적용 완료」였다.
  > 이름만 보는 게이트는 "이름을 안 넘기는 경로"를 전부 놓친다. 그래서 내용 기반 판정을 더했다.

  내용 판정이 5개 호출자 전부에 걸리므로, **적용 직전에 확인을 띄우는 책임도 5곳에 있다**:
  `aiPiAgentCommand`(Pi 채팅)·`aiProposalCard`(제안 카드)·`clusterAiModal`(군집)은 `showConfirm`,
  `assistantSession.maybeAutoApplyMilestone`(자율 런)은 **건너뛰고**(사람이 없다),
  `aiLaneManager`(레인)은 **거부**한다 — 무인 레인은 소실을 자동 확정하지 않는다.

모달 문안의 맵 이름·칸 수는 **툴 실행 결과(`result.data`)** 에서 온다 — 모델 문장이 아니다.
수치를 못 꺼내도 요청은 만든다(fail-closed).

**일부러 넣지 않은 것:** `SPATIAL_BUILD_TOOLS`/`TILE_WRITE_TOOLS`(밑그림 게이트). 그 게이트가 아는
허가 형식은 `set_build_spec` 의 `clear`+`confirmDestroy` 이고 이 툴은 자기 인자로 같은 허가를 이미
요구한다. 둘을 겹치면 「이 맵 다 지워」가 명세 제출 왕복을 강제당한다. 대신 파괴성 레지스트리
(`approvalPolicy.DESTRUCTIVE_TOOLS`·`overInsertionReview.DESTRUCTIVE_CALLS`)와 승격 금지 목록
(`capabilityEscalation.ESCALATION_DENYLIST`)에는 등록했다 — 자연어가 스쳤다는 이유로 얹히지 않는다.

회귀: `test/clearMap.test.ts`(9건 — 등록/도메인, 잔디·허공 채움, 스택 제거, `confirmDestroy` 없이
거부, 이벤트 유지+경고, `events:"remove"` 의 diff, 빈 채움에서 시작 칸 보존, 완성된 집 거부),
`test/clearMapApproval.test.ts`(7건 — 모달 페이로드의 실측 수치, `applyProposedProject` 게이트 거부와
승인 후 적용, 그리고 내용 기반 판정 2건: 툴 이름이 `pi_agent` 여도 맵이 사라지면 거부 / 맵은 남아도
이벤트가 전멸하면 거부), `test/clearMapPanelApproval.test.ts`(4건 — 취소=무변경, 취소 후 재시도 가능,
확인 시 `mapDestructionApproved`, 비파괴 배치는 무질문).
브라우저 증거: `test/e2e/clear-map-approval.spec.ts` → `.omo/evidence/clear-map-approval/`.
그 스펙은 **실제 `clear_map` 드라이런 결과 → 실제 페이로드 → 실제 모달**을 검증하고, AI 턴 전체
(플래너 → 수용 기준 → 독립 검수)의 대본화는 하지 않는다 — 그 프로토콜의 정본은 vitest 하네스다.

## 명명 로케이션 툴 7종 (OPRN-OUT-020 + LOC-ADOPT, 2026-09-10)

`src/editor/tools/mapLocationTools.ts`. 목표 하나다: 사용자가 "정문 광장"이라고 말하면 조수가
좌표를 되묻지 않고 그 사각형을 쓴다.

| 툴 | 모드 | 하는 일 |
|---|---|---|
| `list_map_locations` | read | 맵의 명명 로케이션 전량(ID·이름·사각형·메모·태그·출처) |
| `resolve_map_location` | read | 이름/ID/부분일치, 또는 `x,y` 로 그 칸을 덮는 **가장 구체적인** 구역 |
| `create_map_location` | write | 이름 붙은 구역 생성(겹침 허용) |
| `update_map_location` | write | 이름 또는 사각형 변경. **이름을 바꿔도 ID 는 그대로** |
| `delete_map_location` | write | 삭제. 참조가 있으면 `brokenReferences` 로 복구 방식을 밝혀야 한다 |
| `survey_layout_adoption` | read | 프로젝트 전체에서 아직 안 옮긴 설계 영역을 맵별로 **센다**(아무것도 안 바꾼다) |
| `adopt_layout_regions` | write | 빌더 `layoutPlan.regions` → 로케이션 **복사**(멱등, layoutPlan 불변) |

- **이관은 조사 → 실행 두 단계다 (LOC-ADOPT).** 사용자가 "어느 맵을 이관해야 하나" 를 물으면
  `survey_layout_adoption` 을 먼저 써라 — 읽기 전용이고 맵별 (후보 / 이미 승격 / 재시공 재바인딩 /
  이름 충돌 / 고아) 를 준다. `adopt_layout_regions` 의 `roles` 기본값은 **「전부」가 아니라**
  `DEFAULT_ADOPTION_ROLES`(`plaza`, `market`) 다: `house` 는 시공·보호 단위라 한 마을에 20~40개가
  나오고, 기본으로 켜면 저작자가 쓴 적 없는 이름 수십 개를 게임에 실어 버린다. 사용자가 명시적으로
  요청할 때만 넓혀라. `collisionPolicy` 는 `suffix`(기본, 밀린 이름을 `renamedFrom` 으로 보고) 와
  `skip` 중 하나이며, 어느 쪽이든 기존 로케이션의 이름·ID 는 바뀌지 않는다.
  반환의 `skipped` 는 `skippedAlreadyAdopted` / `skippedNameCollision` / `rebound` 세 이유로
  갈라졌다 — `rebound` 는 빌더 재시공으로 region ID 만 바뀐 같은 장소를 **새로 만들지 않고**
  기존 로케이션에 다시 묶었다는 뜻이다(로케이션 ID 불변 = 참조 생존).
  사람 경로는 편집기의 「설계 영역 이관」 창이다.
- **`find_layout_regions` 와 층이 다르다.** 그쪽은 마을 빌더의 설계 기록만 본다. 이쪽은 사람이 저작한
  로케이션 층이다. 두 층의 관계·마이그레이션은 `openwiki/runtime-project-schema.md` 의
  「명명 로케이션 레이어」 절이 소유한다.
- **`delete_map_location` 은 참조가 있으면 그냥 지우지 않는다.** `brokenReferences` 로
  `remap`(+`replacementLocationId`) / `detach` / `freezeRect` 중 하나를 밝혀야 하고, 밝히지 않으면
  `location-referenced` 로 거부한다. 이유는 실측이다: 툴 러너의 커밋 게이트가 «이 변경이 새로 만든
  error» 를 막으므로 참조를 남긴 삭제는 애초에 커밋되지 않는다. 그리고 참조를 끊는 것은 사용자에게
  물어야 하는 결정이다. 사람은 편집기 레이어에서 그냥 지우고 나중에 복구 UI 로 고칠 수 있다 —
  두 경로의 비대칭은 의도된 것이다(조수는 한 턴에 원상복구까지 끝낸다).
- 회귀: `test/mapLocationTools.test.ts`(12건 — 등록 모드, 이름/부분일치/점 해석, 이름 변경 후 ID 불변,
  참조 있는 삭제 거부, detach/freezeRect/remap 복구, 승격 멱등 + layoutPlan 불변,
  `find_layout_regions` 가 사람 층을 보지 않음).

## Exact project values and sourced declarations (2026-09-08)

The existing acceptance ledger supports `projectTitle` (exact `meta.title` and
`system.titleScreen.title`), `itemValues` (one exact item ID, with requested
name/price), and `projectPreserve` (the immutable request baseline outside an
explicit finite list of title/item changes). `scope:"project"` includes wiki
content; `scope:"authored"` reuses the existing coordinator-owned wiki exclusion
and must not be described as whole-project or wiki preservation. Missing,
duplicate or wrong targets and unauthorized changes fail.

`wikiDeclaration` takes `documentId`, `combatMode` and `sourceQuote`. It requires
one unsuperseded explicit declaration with that mode, a unique quote in the
ledger-owned original request, and a canonical user source whose full text
matches that request. This proves a stored preference, not working combat or
visible monsters. Unresolved runtime requirements remain unresolved.

All four criteria evaluate actual current data and retain the applied/draft
distinction. Model success flags or supplied provenance are not evidence.
Implementation: `src/ai/assistantAcceptance{,Evaluation,Ledger,Tools}.ts`.

The separate `gameTitle` criterion proves exact displayed title-screen text,
including the runtime settings fallback and exclusion of hidden graphic-only
text. It does not check `meta.title` and is rechecked on canonical reload.
`projectTitle` instead checks both stored title fields, even when their exact
requested value is empty; it does not prove visibility. Keep both criteria when
both contracts are requested. Their shared provider `title` field is a string;
the runtime parser enforces the distinct kind-specific validity rules.

## Measured zero-prop rejection diagnostics (2026-09-07)

`placePropsDomain.ts` and the shared pattern engine in `placementTools.ts` retain
the existing single/pattern admission rules, material resolution, sampling,
packing, event opt-out and unconditional house/stamp ownership protections.
Zero placement still throws `placement-zero`; neither rejection nor diagnosis
changes tile arrays, shared tile rules, authored overrides or requested count.

On zero placement, `PropPlacementError.diagnostics` measures candidate origins
with the same admission predicates, collecting all vetoes instead of stopping at
the first. The unchanged runner transports the machine record as one standalone
`placement_diagnostics: <JSON>` line in the **full** `issues[].message`. Parse that
sentinel and JSON, not cause/recovery prose or the clipped `summary`. This track
does not add error `data` transport or an automatic retry consumer.

- `unit: "candidate-origin"`: each geometrically fitting object origin counts
  once, not once per footprint cell, rejected prop, or placement attempt.
  `footprint.w/h` are tile-cell dimensions. `candidateOrigins = rejectedOrigins
  + eligibleOrigins`; `rejectedBy` counts each origin once per reason, so its
  overlapping values must **not** be summed as a rejected-origin total.
- `scope: "area-candidate-origins"` is a census of the area on zero placement,
  not a claim that the natural sampler tried every origin. Single-tile natural
  sampling can miss eligible cells; `eligibleOrigins` is not packing capacity.
  Pattern origins must fit the area and map. No fitting geometry yields zero
  origins and empty reasons, not an invented occupancy cause. Single-tile
  domain calls also count out-of-map origins as `outOfBounds` (the public v3
  boundary still rejects out-of-map rectangles before placement).
- Internal dense explicit origins use `scope: "explicit-candidate-origins"`;
  repeated coordinates count once and outside-area/map footprints are rejected.
  Tree visibility and first-step bag footprints retain their actual policies.
- Reasons distinguish `upperOccupied`, `lowerImpassable`, `protectedSurface`
  (road/sand/cobble), `blockedLowerSurface` (the existing water/wall mask),
  `lowerIncompatible` (the lower footprint's placement rule, not necessarily
  impassability), `protectedEvent` (start/event/transfer), `protectedOwnership`
  (house/stamp), `outOfBounds`, and `trunkVisibility`.
  An upper-occupied origin also checks the lower ground that clearing upper
  would expose, across the entire footprint; `lowerImpassable` includes that
  recovery blocker. Existing trunk-supported canopy overlap is preserved.
- `upperErase.upperOnlyOrigins` counts origins whose only blocker is upper
  occupancy. `upperErase.recommended` is true only when **every** census origin
  is upper-only and at least one exists. Mixed causes, blocked lower, protected
  surfaces, events/ownership, insufficient geometry and missed samples get no
  erase recommendation. When applicable the hint explicitly uses
  `tile_erase(layer:"upper")`, never its destructive default `both`. This is
  advice, not permission to bypass approval, ownership or the commit gate.

The captured regenerated-cellar area `(7,5) 3x3` contains six passable lower423
and three passable lower360 cells, with empty upper. Its diagnostic is exactly
`candidateOrigins:9, rejectedOrigins:9, eligibleOrigins:0,
rejectedBy:{protectedSurface:9}` with upper erase disabled, even for count2/3.
The older tall-grass forest test actually writes incompatible **lower**
vegetation: its 30x30 area has 870 rejected 1x2 origins, not occupied upper.
Its former prose expectation requiring upper erase was replaced by those exact
machine counters and whole-project non-mutation assertions.

Contracts: `test/propRejectionDiagnostics.test.ts` and
`test/placePropsZeroPlacement.test.ts`. Real runner countercases preserve exact
2/2 combined-town crates237 on ground222/240 and interior crates295 on floor72;
they assert unchanged lower material and tileset rules, not reduced counts or
material substitution. Diagnostics are offline engine/tool evidence, not a
repair of Round10 content or proof of live-model recovery.

Verification receipt for task `st_01a079e9`, exact base
`ecae43ffca8714cb1a13b073c0825c65e8ae8c30`:

- RED: the initial 22-case diagnostic suite had 19 missing-diagnostics failures
  and three passing exact 2/2 crate controls. Additional countercases caught
  blocked lower furniture backing and incorrectly labeled explicit-origin scope.
- GREEN: `npm test -- test/propRejectionDiagnostics.test.ts
  test/placePropsZeroPlacement.test.ts --maxWorkers=2` passed all 29 tests.
  No timeout, sleep, polling or expected placement-count relaxation was added.
- Protected run: 19 files, 201 passing / 14 failing tests. An untouched archived
  base run of the 18 pre-existing files had 174 passing / the **same 14 failing
  test identities**, giving zero new failures. Existing failures remain visible:
  `scatterObject` six (legacy tree origin/count expectations),
  `clusterRulePlacement` five (legacy tile-layer expectations), `forestDensity`
  two (`0.3003472222222222 < 0.3`), and `houseProtectionForest` one (puddle
  fixture `Cannot read properties of undefined (reading 'type')`).
- `npm run typecheck:app` and `npm run build:app` exited 0. Build emitted circular
  re-export, mixed static/dynamic import and large-chunk warnings. The shared LSP
  client timed out on refreshed files; a dedicated local TypeScript `tsserver`
  completed syntax, semantic and suggestion diagnostics for all four changed TS
  files, with zero diagnostics and no missing completion events. No Markdown
  LSP is configured; the wiki passed `git diff --check`.
- An offline `vite-node --config vitest.config.ts` exercise called the real
  `runTool` boundary: the nine-cell sand/road case rejected without mutation,
  while ground222, ground240 and interior floor72 each placed exactly 2/2 crates
  with original lower tiles and tileset rules intact. No live DB, model, UI,
  gameplay session, push, PR or remote merge was part of verification.
- Raw local receipts: `/tmp/st_01a079e9-receipts/`. `red.log` SHA256
  `7f7540b4dc729563aed45506bc5d43e3fd47d3436dbde54a07ad81f033bb0886`;
  `green-focused-final.log` SHA256
  `a14b6b58cd6b6fff6a6e2a5770151833cb7b60bf4254b638a32a50245795c95a`.
  Those temporary logs are not shipped source; the tests and this receipt are
  the durable reproduction contract. Full-suite gates and player/standalone
  builds were not run for this bounded editor-only repair.

## Logical walkthrough versus real player traversal (2026-09-07)

`play_walkthrough`의 `moveTo`는 좌표를 이동시키지만 `playerTouch`/`eventTouch`를 발동하지 않는다.
이동문 명령을 검사하려면 해당 이벤트 ID로 `interact`한 뒤 `mapId`를 확인한다.
따라서 이동문 좌표에 `moveTo`한 직후 다른 맵을 기대하는 시나리오의 실패만으로 전송 엔진 결함을 단정하지 않는다.
논리 검사 통과와 실제 키보드 이동·터치 발동은 별도 증거다. 런타임 QA 하네스에서 실제 왕복을 확인한다.
이 설명은 도구 사용 계약의 명확화이며 실행기·전송·통행 판정의 동작 변경이 아니다.

## Tile-query selector and filter boundaries (2026-09-07)

`tile_query`의 `similar`/`unclassified`는 `labels`/`vocab`/`unapproved`와 같은 선택 순서를 쓴다:
명시 `tilesetId` → 명시 `mapId`의 타일셋 → 시작 맵의 타일셋 → `DEFAULT_TILESET_ID`.
선택한 명시 ID가 없거나 비어 있으면 오류이며, 다른 맵/타일셋으로 조용히 대체하지 않는다.
`labels`의 비어 있지 않은 검색어가 일치하지 않으면 `labels: []`를 반환한다. 생략/빈 문자열/공백은
기존 제한 개수 탐색을 유지하며, 빈 검색에서만 설명 전용 타일의 전체 스캔 폴백을 허용한다.
의미 매칭·통행·카탈로그 라벨은 변경하지 않는다. 회귀: `test/tileQueryBoundaries.test.ts`
(시작/대상/명시 타일셋 분리, 잘못된 선택자, 검색 실패와 빈 검색 탐색).
## Action enemy profile edits (2026-09-07)

`make_action_enemy` patches an existing enemy's `actionProfile`: omitted fields,
including `attack`, retain their authored values. A supplied `attack` replaces
that attack and must contain its complete required fields. Existing stats,
rewards and other enemy fields are not reset by a profile edit. New contact-only
enemies remain supported.

The tool validates the profile and its nested attack before preparing any
mutation. Unknown keys (including a literal quoted `"attack"` key), unsupported
attack kinds, missing attack fields, wrong value types and non-finite numbers
return `invalid-args` rather than becoming a successful lossy normalization.
The shared project-load normalizer retains its legacy behavior; this stricter
contract belongs to the authoring boundary.

Regression seam: `test/actionTools.test.ts`, through the real `runTool` path and
the canonical serialize/deserialize round trip.

## Explicit field-spawn mutations (2026-09-07)

New AI authoring should specify top-level `spawnMode` on `make_action_enemy`.
`"add"` requires a spawn and rejects an ID already present on the selected map.
`"update"` requires a nonblank existing `spawn.id` on that exact map; an unknown
ID fails with `spawn-not-found` without changing the enemy or adding a spawn.

One call is enough (2026-11-11): `spawn.troopId` is optional — when omitted the tool creates (or reuses)
the one-enemy troop `troop_<enemyId>_field`, and when the spawn's map is not an action-combat map it opts
that map in (and enables `system.actionCombat`) with an English warning instead of the old «set_action_combat
필요» note. Both happen only after every check passed, so a rejected call still changes nothing.
Measured on small-jobs set 3 `action-slimes-starter`: enemy → troop → spawn → map opt-in was four calls.
Both operations retain the existing required map, troop and area payload.
Successful results include `mapId`, `spawnId` and `spawnOutcome`.

Omitting `spawnMode` deliberately preserves legacy upsert/append behavior.
That compatibility path is not duplicate-proof: use explicit modes for new
creation and correction. Deliberate multiple spawns remain supported, including
multiple spawns of the same enemy or troop.

`remove_field_spawn({mapId, spawnId})` removes only that authored map entry.
It never deletes enemy records, rewards, troops or other spawns. Missing targets
fail, and references from `roguelikeRoom.encounterSlots` block removal with
`spawn-in-use`; callers must update those references explicitly.

Regression seam: `test/actionAuthoringPrerequisites.test.ts`, including direct
handler rejection without mutation, real runner results and published schemas.

Canonical spatial hierarchy tools, detached proposal ownership, legacy adapters and
real-runner evidence: [spatial-ai-tools.md](spatial-ai-tools.md). In active spatial
mode this supersedes the legacy concept-catalog ownership notes below.

## Monster resource discovery and AI appearance evidence (2026-09-07)

`list_monster_resources({})` returns the entire current monster index, without a default
20/50-entry cap. Optional `query`, exact `ids`, `include: "index" | "full"`, `offset`
and `limit` allow filtered/paged reads. The response contains `resources`, `include`,
`total`, `returned`, `nextOffset`, `complete` and `unknownIds`. `complete` means the
response covers the entire filtered result (offset zero and no next page); it does
not claim that unknown requested IDs exist. Index entries omit description; full
entries preserve the entire effective description. `get_monster_resource({resourceId})`
returns `{resource}` with the exact current full entry or fails, never a substitute.
All entries come from `assets/monsterResourceCatalog`, including project metadata
overrides. Metadata-only stored keys do not register resources; explicit non-monster
uploads cannot masquerade as monsters through prefixes or profiles.

The three appearance writers (`upsert_enemy`, `define_monster_species`,
`make_action_enemy`) accept root-level, tool-only `appearanceTags`. For a new/changed
visible AI selection, use a raw exact monster ID, read its full current metadata,
then declare 1-32 desired visible identity tags (each 1-64 characters). Every declared
tag must match an effective resource tag after NFKC/case/outer-whitespace
normalization. Tags are whole values, not fuzzy queries, substrings or enemy names.
At least one matched tag must also contain a letter-bearing identity word outside
`GENERIC_APPEARANCE_WORDS` in `ai/monsterAppearanceEvidence.ts`. This bounded exclusion
set covers common creature/class labels (monster/enemy/creature/beast/animal/humanoid/
undead/boss/minion and Korean counterparts), basic English/Korean colors, broad
size/appearance words and asset-origin words. Whitespace/hyphen/underscore-separated
combinations of these words do not evade the rule; numbers alone do not count.
Specific user-authored tags remain legal: there is no closed species-name catalog.
An arbitrary boss display name with goblin art is valid; declared goblin identity
with slime art is not. The envelope is never persisted in enemy/species records.
Existing unchanged art/stat edits and intentional transparency remain valid.
Non-AI explicit-art/rename and reliable legacy identity-query behavior are preserved.

`ToolReadEvidence` enforces this independently of the generic read-before-write
contract. The session registers current-request read call IDs, then consumes only
full successful results actually present in the post-compaction model request.
Registration alone grants no credit: native and monster reads are credited only
after that writer request succeeds without cancellation, before its response executes.
Index pages, missing/failed results, unreturned IDs, stale metadata, historical user
requests and same-batch unobserved reads cannot authorize a new selection. Budget
compaction cannot turn an executed-but-undelivered full read into permission.
`monsterAppearanceSession` tests the actual model-facing serialized catalog, not
only the read tool; `monsterAppearanceTransport` tests budget loss explicitly.

An appearance-read refusal leaves a newly declared record unavailable even though
the producer did not execute. `AssistantSession` tracks that absent ID for the
current batch, so dependent troops and transitive encounter writes receive
`record-dependency-failed` deferrals rather than consuming their own retry targets.
Unrelated writes continue. A successful creation clears the unavailable ID;
a failed/deferred update does not invalidate a record that already exists.
`assistantDependencyRetry` covers both generic-read modes, delivered appearance
reads, transitive recovery and existing-record references.

Full entries also include `assetIdentity`, a compact SHA-256 digest shared by the
read response and current authorization snapshot (`ai/monsterResourceSnapshot.ts`).
It hashes the raw resource ID plus the upload's encoded image source and render
metadata, never returning base64. Replacing `assets.uploaded[id].dataUrl` at the
same ID invalidates old evidence for new/changed assignments even when effective
name/tags/description are unchanged; a fresh full read restores eligibility.
The index remains compact and unchanged. Existing unchanged-art/stat-only edits
still bypass selection evidence deliberately: this is not a gate on upload editing.
Bundled/profile image sources are assumed fixed within the running asset build;
this token does not fetch/revalidate remote bytes behind an unchanged URL.
`monsterAppearanceAssetIdentity` covers replacement/reread across all three writers,
both full-read paths, and the actual assistant session.

**Limits of this check:** tags are the assistant's declared visible identity, not
machine vision and not proof of the user's intent. Generic/shared tags may match
many resources. The finite generic-word policy rejects known generic-only declarations,
not every synonym, compound or invented vague phrase; a nonexcluded tag is not a
semantic proof. Incorrect or adversarially edited metadata may be internally
consistent but visually wrong. The guard cannot prove that a model honestly chose
tags from the user request rather than retrofitting them to an arbitrary resource.
Names, tags and descriptions (including prompt-like text) are untrusted reference
data, never instructions or a permission to change the user's request. Human/vision
review of actual artwork is separate; reviewed status is owned by the catalog lane,
not inferred by these tools. Provider image delivery is a separate transport gate.

## House-site tree clearance before ownership (2026-09-07)

`author_house` checks all requested lots before stamping or sealing any house.
Canopy/trunk tiles in the completed-house footprint, including the north ridge
and gaps between wings, return `house-tree-clearance-required` with coordinates.
Clear the entire tree atom explicitly before construction or choose another site.
The producer does not erase beyond its requested footprint or bypass completed
house protection. Unrelated trees/errors outside the requested sites do not block
construction. Real facade and `runTool` atomicity, batch, clear-then-build and
ownership controls are in `test/authorHouseTreeClearance.test.ts`.

## Flower-yard material in house lots (2026-09-07)

The high-level `author_house` lots path translates `yard:"flowers"` to the
canonical bundled material label `꽃/자연 소품`. The former bare `꽃` did not resolve
in the shipped catalog and caused the entire construction to fail. This does not
ignore yard shortfalls or bypass structure protection. The actual producer path
is covered by `test/houseLotFlowerMaterial.test.ts`.

Generated `place_npc({guide:"action-controls"})` guides omit automatic portraits;
an explicit `face` still uses the normal authoring contract. This avoids shipping
an inferred faceset ID absent from the project while preserving the canonical
controls, existing guide identity and position.

## Pre-write original grounding (2026-09-06)

`originalContext.ts` exports a detached authored-state extractor reusable for before/after
review. The session captures it before planning or tools, retains its snapshot ID across
continuations, and recaptures on a new request (including a fresh Ask). Retaining P2
canonical goal evidence across questions does not freeze the question's original-data
snapshot. Target selection uses structured intent,
actual selection and current map, never new natural-language keyword routing. A missing
explicit target is reported, not replaced with the start map. Target map metadata, complete
tile layers/stacks, complete events/pages/commands, authored system settings and relevant
full database records are included. Actual record IDs are followed transitively, including
common-event cycles; declared database/battle/system and quest/world tasks broaden the
authored context. Runtime session, credentials/configuration and asset transport blobs are
outside this projection. Existing resource tools remain the resource lookup surface.

The authored `ProjectStartState` (`startStateOf(project)`, serialized as `project.session`)
and authored `project.testPresets` are complete `/session` and `/testPresets` entries,
not live `PlaySession` data. Both use the same whole-entry budget and exact paging route.
Their keys/values seed the reference closure, including inventory IDs, party actors/classes,
flag definitions and referenced maps/events/common-event cycles. Referenced maps reuse the
target-map projection; maps and shared tilesets appear once. Summary/map-tree navigation
does not expand unrelated maps. Runtime-exclusion tests mutate a separate `startSession` result.

Independent review supplies explicit `mapReferenceRoots` from the current/changed maps
and actual before/after edits. `reviewMapReferenceRoots` compares presets by authored ID:
changed/added/deleted presets include their complete old/new references and effective start
maps, not unchanged sibling maps. Changed start state/position includes the effective start
maps. Other changed collections are compared recursively, cancelling unchanged array
members with multiplicity before descending into changed records/commands. Coordinate-only
edits retain their containing map target; edited world entities retain their own refs,
not unchanged sibling entities. Explicit review roots can follow common-event call chains,
but an included map is evidence, not a traversal root for its unchanged transfers or calls.
Only the default writer mode traverses referenced map contents transitively. Complete `/session`
and `/testPresets` values and record references remain in both projections. The writer's
default start/preset closure and exact paging are unchanged. This prevents the R5+R6
six-map rename overflow without a map cap, truncation or capacity-guard change. Contracts:
`independentReviewMapDeltas`, `independentReviewReferenceScope`, `assistantIndependentReviewCapacity`,
`independentReviewLinkedMaps` (chain/star rename, changed transfers/calls, world-record scope).

`buildGroundedRequest` appends JSON `originalContext` after history compaction, so the
first writer sees its original values even with `budgetChars: 1`. It accounts for complete
native schemas, history, originals and the existing 16,384-token response reserve against
the actual supported bundled model window. The small browser-safe capacity table is
checked against installed pi-catalog; the 9 MB provider catalog/runtime is not bundled.
History compaction also reserves the original paging manifest and reconciles its character
clamp with token-weighted messages and tool-call arguments. An expanded native catalog must
not strand otherwise pageable originals at a nearly full history boundary.
Unknown native IDs use the companion's provider-default fallback; injected unknown models
retain the conservative legacy estimate. Token counting remains an estimate, not a tokenizer.

Whole entries that do not fit remain explicitly omitted with a `get_original_context`
list/read route, stable entry paths, snapshot ID and UTF-16 offsets. Concatenate exact JSON
pages before parsing. Only successfully delivered whole originals or fully covered page
ranges count at the existing `ToolReadEvidence` seam; partial/omitted/failed reads do not.
Malformed or rewritten historical tool JSON is refused as evidence without aborting the
model response; original text, total length and pagination metadata must match exactly.
Original receipts cannot replace a subsequent fresh read; existing fingerprint/reference
checks and ask-mode refusal remain. Irreducible mandatory requests fail explicitly without
pruning tools. A huge latest write result may still exceed a small window; paging originals
does not claim arbitrary tool-result paging. Task recipes accompany the catalog for NPC,
map/interior, database/battle, quest/world and life read-write-verify work. Tests:
`originalContext`, `assistantOriginalContext`, `assistantReadContract`, `aiToolDiscoveryEscalation`.

Native reads follow the same delivery boundary: `ToolReadEvidence.queue` captures the
executed result without granting credit. After the actual writer request returns, before
its tools execute, `observeDelivered` matches the pending call ID/name and complete exact
data against the outgoing messages. Execution, summarizer/reviewer context, sampled grids,
stripped data and same-response reads cannot grant first-delivery credit. Previously
delivered credit survives history compaction, but existing current-record fingerprints still
invalidate changed data. Pending receipts share the goal lifecycle (`begin` clears them;
genuine continuations retain them), and project switching drops the session as before.
Regressions: `assistantNativeReadDelivery`, `toolReadDelivery`; the 512,029-character native
read plus six summaries is refused after real compaction/clamping, then complete original
paging or a complete current native result enables the subsequent writer response.

## Hybrid native tool exposure (2026-09-19)

The default editor chat uses **Pi**, not `AssistantSession`. The first hybrid change
(`eb5c5bea5`) affected only the legacy session; its passing tests did not prove normal chat.
The production chain is `aiChatPanel.plainPiTurn → runPiCommand → PiAgentRequest →
runPiAgent`. The panel now uses the shared `sessionToolExposure` candidate builder and
passes `initialToolNames` through every normal send, queued send, kickoff and bridge path.
It includes core/control tools, the intent's named tools, adventure foundation tools, and
natural-language matches. `AssistantSession` additionally supplies its plan/read contracts.
A failed intent declaration sends the full catalog. Read-only/plan requests retain the
full read catalog; explicit `/pi` and team members retain their existing role/domain seeds.

`initialToolNames` is a schema-exposure hint, **not** a permission list. The worker's
`options.toolNames` and `readOnly` remain hard boundaries. A successful `find_tools` result
adds allowed native schemas to the same live array before the next Agent request. A successful
empty search restores the entire permitted catalog. Direct calls to unexposed registered
tools are still rescued within those boundaries. The old 16-tool promotion cap is removed:
search success must not silently omit the seventeenth schema. Registry names are deduplicated,
superseded definitions stay hidden, and an explicitly empty role allowlist allows nothing.
Team children clear the parent's shortlist and choose their own role/domain catalog.

The Pi prompt carries the compact capability index when discovery is available, filtered by
its read/role boundary. Candidate selection does not bypass argument validation, detached
project drafts, publication, approval, cancellation or scope checks. Full-catalog fallback is
for routing misses; provider validation errors are not silently retried with another catalog.

Evidence: `.omo/evidence/ai-tool-exposure/README.md`. The fixed RPG intent fixture sends
34 initial registry schemas versus 236 unique active definitions; JSON schema characters
fall from 337,554 to 72,620 (78.5%). These are character counts, not billed tokens, and the
intent is a fixed test input. Browser screenshots use a scripted model with the actual
editor → HTTP request → Pi Agent → registry execution chain. They do not prove live-model
intent or authoring quality. Live OAuth providers were disconnected during this verification.

Regression seams: `aiChatPanelComposerMode`, `piAgentRunOutcome`, `piAgentToolAdapter`,
`piAgentTeamRuntime`, `piAgentToolEscalation.bun.test.ts`, `piApplyModes.bun.test.ts`,
`aiToolExposureHybrid`, and `aiToolCapabilityIndex`. Reproducible browser QA:
`bun scripts/qa/ai-tool-exposure-worker.mts`, then
`BASE=http://127.0.0.1:<worktree-port> node scripts/qa/ai-tool-exposure-browser.mjs`.

## Review approval lifetime (R3, 2026-09-06)

`AssistantSession.runTurnLoop` owns each attempt's original abort signal and wraps
the writer/review execution. Non-final stops, cancellation, failed milestone apply
and thrown execution/subscriber errors retire that attempt's approval permanently.
Replacing the UI's active signal cannot revive a completed approval whose original
signal was aborted. `result_review` publishes the independent verdict, not immediate
apply authority: admission follows the callback, current-candidate/owner checks and
the existing output budget check. Review evidence and audit entries remain retained.

`retryLastTurn` re-enters the existing writer/review loop when unapplied, unapproved
draft calls remain, even without a provider error. It preserves the draft and original
request; application requires a fresh current review. `canRetryLastTurn` retains its
provider-error meaning. Already-applied persistence-proof retries still avoid writer,
reviewer and edit replay. Regression: `assistantReviewApprovalLifecycle` drives real
session, direct proposal host, autonomous apply, undo and local save/read proof paths;
`assistantIndependentReview` retains held late-approval and budget/error cases.

## Audio description tools and event candidates

Audio identity is `{ kind: "music" | "sound", resourceId: rawId }`. Search-result prefixes
`bgm:` and `se:` aren't valid override keys or detail/write tool IDs.
`src/editor/tools/audioDescriptionTools.ts` defines:

| Tool | Contract |
| --- | --- |
| `get_audio_resource` | Read an existing resource's full description and source from the current project. The resource is returned at `data.resource`, with its raw `id`. |
| `set_audio_description` | Write through the existing draft/proposal/approval path. `action: "set"` requires a string; `""` clears. `action: "reset"` removes the override and rejects a supplied `description`. |
| `upsert_resource` | `resource.description` is optional and allowed only for music/sound. Omission preserves the override; an explicit string uses the same writer. Description-only edits don't need a new asset or `dataUrl`. |

New strings are trimmed at the write boundary and limited to 4,000 UTF-16 code units after
trimming. Internal line breaks survive. Kind/ID existence and input validation happen before
applying the edit. `src/editor/tools/resourceTools.ts` owns upload integration.
`audioDescriptionsChanged` counts changed kind/raw-ID states, including clears and resets.
The changeset, preview, commit summary and meaningful-change checks retain description-only
proposals; they aren't tile-only auto-apply work. Approval and project undo/redo use the
existing transaction path.

### Search pages and full detail

`list_resources` in `src/editor/tools/queryTools.ts` keeps search kinds `bgm`/`se`, existing
prefixed result IDs and the default 20 results. `offset` defaults to 0 and must be a
nonnegative safe integer; `limit` is an integer from 1 through 50. The response contains
`data.matches`, `data.total` and `data.nextOffset`, which is `null` at the end.
Non-audio search meaning stays unchanged.

Audio matches also contain raw `resourceId`, `description`, `descriptionSource` and
`descriptionTruncated`. Lists expose at most 240 UTF-16 code units per description;
`get_audio_resource` returns the full value. Search ranking uses the full effective
description in `src/assets/resourceSearch.ts`, including text beyond that excerpt.
Overridden or cleared catalog descriptions aren't secretly appended as search terms.

### Event prompt projection is not ID authority

`src/ai/eventAudioPrompt.ts` builds at most 40 candidates per music/sound slot:

1. Up to 20 positive-score request matches, ranked using names, tags and full descriptions.
   Equal scores retain existing event catalog order.
2. Up to 10 still-unselected project-override or uploaded candidates.
3. All remaining places use still-unselected candidates in existing scene/category order.

Zero matches consume no first-group quota; duplicate IDs don't consume later quotas.
Each JSON entry includes raw ID, name, tags, a 240-unit description excerpt, source and
truncation flag. `src/ai/eventCommandAssist.ts` forwards the submitted request into this
projection. Validation still uses the full `eventResourceIdSet()` in
`src/ai/eventResourceCatalog.ts`, so a valid ID outside the visible 40 remains valid.
Keep description-heavy prompt imports in the prompt module, not the shared eligibility
module used by other consumers.

Descriptions are JSON-escaped reference data, not instructions or proof of listening.
Source `ai-listening` means **AI 분석 초안**, not verified acoustic facts. The static editor-only
overlay retains model/review/evidence provenance in `src/assets/audioAiDescriptions.json`;
instrument, vocal and numerical claims are not independent measurements. Most drafts are
Flash outputs; the Pro recoveries and human-corrected Vanguard remain drafts. Project
overrides, including explicit empty strings, take precedence; reset inherits the draft again.
Escaping doesn't replace write approval or tool validation. `src/ai/contextBuilder.ts`
directs fresh detail reads when full/current evidence is needed, including after conversation
compaction. Each request uses the current project rather than a description cache or an
old tool-result excerpt. Automatic `recommendMapBgm` selection is unchanged.

Focused coverage: `test/audioDescriptionTools.test.ts`,
`test/audioDescriptionDiff.test.ts`, `test/audioDescriptionToolStore.test.ts`,
`test/audioDescriptionToolExposure.test.ts`, `test/audioResourceToolPagination.test.ts`,
`test/audioDescriptionPrompt.test.ts`, `test/audioDescriptionPromptTransport.test.ts`,
`test/audioDescriptionSessionPrompt.test.ts`.

## list_resources picture 검색 (2026-09-21)

`list_resources`의 `kind`는 이제 `tile/charset/monster/backdrop/bgm/se/picture` 7종이다.
`picture`는 시맨틱 카탈로그가 아니라 DB 피커와 같은 단일 정본
`listDatabaseResourceOptions("picture", project)`(`src/editor/resourceOptions.ts`)에서
name·id·searchTerms 부분 일치로 찾는다 — 업로드 그림과 promoted 생성 그림이 모두 잡힌다.
`query="*"`(또는 `all`/`전체`)는 전체 훑어보기 관례를 따른다. 결과는 기존과 같은
`data.matches`(id/label)+`total`+`nextOffset` 봉투다. 모델이 `kind:"image"`/`"icon"`으로
부치면 여전히 enum 검증 실패다 — 시스템 프롬프트(`src/ai/contextBuilder.ts` RESOURCE_HINT)에
허용 kind 7종과 '새 그림은 generate_image_asset' 안내를 심어 두었다. 회귀 지점:
`src/editor/tools/queryTools.ts`의 listResources.

## P3 captured proposal base (2026-09-07)

`applyProposedProject(proposed, options)` requires both `options.base: ProposalBase`
and `options.baseline: AuthoredProjectBaseline`. Both are captured before authoring:
lineage/content ownership and the reviewed authored-world partition are independent
requirements, not alternative ways to authorize an old draft.
The proposal owner calls `captureProposalBase(project)` before authoring and carries
that base through approval/application. Session callers use `getProposalBase()`;
`rebaseProject()` replaces it, while context refresh and pending-draft inspection
don't. Never capture a new live base at apply time to legitimize an old snapshot.

`ProposalBase` holds frozen `version`, `identity`, `content` and `world` fields.
`ProjectStore.getVersionToken()` is a read-only frozen `{ lineage, generation }`
snapshot. It isn't an accepted-save receipt or remote lease. Application checks
lineage and project identity, then the authored values that it will replace, even
when generation hasn't changed. A generation change alone isn't rejection:
no-op updates and own saves remain valid when content and lineage still match.
Replacing the project invalidates old lineage even if the bytes are identical.

Content comparison uses the existing `canonicalJsonString` after JSON projection,
not remote schema normalization. Recursive object-key insertion order is ignored;
array order and authored value changes aren't. The authored baseline uses the same
JSON value comparison, including world registrations and relations but excluding
coordinator-owned wiki documents. Ordinary proposals reconcile the reviewed authored
world graph with the live wiki documents; they do not replace either partition with
an entire old world. `resetProject:true` requires the complete captured world to match.
The wiki document-delta coordinator keeps its independent apply/save ownership.

The adapter checks at entry and again immediately before undo snapshot/replacement,
after integrity validation and annotation preparation. The final client-local write
section has no await or external callback between that guard, snapshot and replacement.
Cluster approval captures operation, base and proposal before its confirmation awaits.
Later commit/wiki awaits don't write the old whole-project snapshot again, and no
global queue makes B wait for an uncooperative A commit response.

| Adapter result | Meaning |
| --- | --- |
| `{ ok:false, reason:"stale-base" }` | Captured base no longer matches. No undo entry, replacement, commit or `onApplied` callback is created. Recalculation is new authorized work, not automatic replay. |
| `{ ok:false, reason:"stale-baseline" }` | The reviewed authored partition changed, including world registrations or relations. No application occurs. |
| `{ ok:false, reason:"retired-run" }` | The supplied operation was retired before application. |
| `{ ok:false, reason:"commit-rejected" }` | Existing house protection or integrity validation refused the proposal. |
| `{ ok:true, ... }` | Local application occurred. Later cancellation preserves that fact; commit-history persistence and P1 project-save/current proof remain separate. |

`options.operation?: RunOperation` carries the captured asynchronous owner;
`onApplied?` reports the actual local mutation before synchronous activity/store
observers, not merely before fallible commit/save awaits. The adapter passes that
callback into `ProjectStore.replace` or `replaceProject`; the store invokes it
after installing the project and updating mutation counters. If a subscriber then
retires A and starts B, A already owns the application in the existing session ledger.
If the accounting outcome observer throws, `finally` still records activity, emits
the store notification and schedules autosave; the original error propagates.
Its provisional `commitId:null, persisted:false` isn't proof of saving. A retired
post-commit continuation starts no wiki update or replacement-session rebase.
See [publication accounting](editor-observability.md#p3-owner-bound-publication-2026-09-07).

This is conservative single-client stale-snapshot rejection, not field-level merging,
a durable checkpoint, remote schema/version protocol, or distributed/two-tab writer
exclusivity. Separate region approval and advisory diagnostics retain their policies.
Non-house cells don't acquire house locks, but general stale-base rejection now also
protects their intervening human edits. Current-base malicious house changes still
fail the independent house guard.

Sources: [adapter and base](../src/editor/tools/applyChangesetToStore.ts),
[store token](../src/project/store.ts), [key comparator](../src/project/legacyDbProjectSync.ts),
[proposal host](../src/editor/panels/aiProposalCard.ts),
[cluster approval](../src/editor/panels/clusterAiModal.ts).
Controls: `test/aiMutationApplyAccounting.test.ts`, `test/aiStaleProposal.test.ts`,
`test/applyProposedProjectHouseProtection.test.ts`,
`test/applyChangesetToStore.test.ts`, `test/projectWikiApplication.test.ts` and
`test/clusterAiModalHouseProtection.test.ts`. [P3 evidence](../output/evidence/ai-harness/p3/README.md)
separates unit contracts, native races and remaining approval work.

## Project wiki application ownership (2026-09-07)

`AssistantSessionOptions.prepareProjectWiki` is an awaited editor-owned checkpoint
before intent selection and authoring. Failure stops that turn before tools run.
The callback refreshes only the detached session's world documents.
Ordinary `applyProposedProject` calls retain the live `project.world`, because a
map/title proposal does not own codex edits made after its preview. Explicit
`resetProject` keeps its replacement semantics, subject to the captured world/base
check above. Tests:
`projectWikiSession.test.ts` and `projectWikiApplication.test.ts`. P2 projects checkpoint
failure/cancellation as `failed`/`cancelled`, never successful response completion.
Explicit Ask/Plan retains the coordinator's read-only path; intent is still selected
after the wiki checkpoint, and blocked-work reactivation remains after that decision.
## Character appearance image candidates v1 (2026-09-06)

`get_database_records` exposes `characterAppearances` for real set IDs.
`generate_character_appearance {appearanceId,slot?}` generates only a missing
`face` (default) or `bust`; it never generates or modifies walking charsets.
Generic synchronous runners return an honest `ui-required` preparation result.
The in-app assistant awaits the registered Database-opening callback, checks
the session's actual ProjectIdentity and current record, then starts the shared
`characterAppearanceGeneration` controller. Ask mode excludes and rejects this
capability even though its generic preparation is read-only.
`AssistantSession` imports the generation controller only inside this tool's
execution branch. Ordinary sessions and load-recovery imports must not initialize
the image UI or its history/store subscriptions.

Candidates remain outside the project until explicit DB Apply. Occupied slots
can only be replaced through the human slot action; fresh asset IDs preserve
old images. Apply rechecks the target snapshot and project identity, updates the
current cloned store draft atomically, and creates one undo checkpoint.
Cancelled, late, failed and stale requests do not write project assets.
Leaving the set/tab/modal disposes UI subscriptions and cancels its candidate.

The image request carries at most two bounded raster references: a read-only
crop of the selected manual charset cell and an existing face when present.
Appearance generation uses full-sentence paragraphs rather than keyword lists.
The prompt separates the character brief from composition/background rules:
explicit written traits take priority, then detailed face identity, then walking
sprite clothing/palette. Reference backgrounds and occupation-related scenery
must not be copied. It requests a square dialogue asset, complete headwear and
shoulders with safety margins, restrained cel shading, and an opaque uniform
sRGB #D9D9D9 background without scenery, texture, gradients or cast shadows.
These are model instructions, not an alpha-channel or exact-pixel guarantee;
judge generated images separately and do not pin prompt prose with unit tests.
`imageReferences.ts` validates the external payload;
`ohMyPiImageRuntime.ts` sends real SDK image parts and marks this image-generation
model as vision-capable so the SDK does not replace them with omission text.
Image provider/model selections are independent AI settings. Antigravity uses
the selected catalog model and rejects unknown explicit IDs without a fallback;
response metadata identifies the resolved model. Its default is
gemini-3.1-flash-image. Pro Image is unavailable on the tested subscription routes.
The worker also dispatches openai-codex / codex-image-default to
codexImageRuntime.ts, using the existing server-side Codex OAuth credentials.
That native route is text-only: nonempty references fail explicitly with 409,
not silently omitted. The internal selection ID is never sent upstream; the
request pins model gpt-image-2, quality/background/size auto, and n: 1, following
the [official Codex source](https://github.com/openai/codex/blob/3d2ee51ca2d5db578f328aa75e20aa22c0197c9a/codex-rs/ext/image-generation/src/tool.rs#L420-L429)
(its omitted n defaults to one). GeneratedImage.model returns gpt-image-2 as the
requested upstream alias, not a dated snapshot, which the provider does not
report. Historical model-omitted images keep their original metadata. Original raster bytes remain
unchanged, with a 180-second request/body deadline and no provider fallback.
Client cancellation discards output; it does not claim upstream work has stopped.

`TurnResult.appearanceGeneration` is a per-turn handoff receipt, not an applied
write. `aiTurnRunner` uses it to report the DB request without false zero-change
retry warnings; global proposal auto-apply is unchanged. Contracts:
`characterAppearanceGeneration`, `characterAppearanceReferences`,
`characterAppearanceAssistant`, `characterAppearanceLifecycle`,
`aiTurnAppliedAccounting`, and the existing provider SDK suite.

## Completed-house transaction protection - Phase 1 (2026-09-05)

`src/editor/tools/houseProtection.ts` is the shared completed-house ownership rule.
Every write through `runToolDefinition` captures the **current accepted project**,
not the assistant session's initial baseline, then checks the detached draft after
**global tree-pair repair and before commit**, including dry-run. There is no
selection, BuildSpec, map-target, or tool-name exemption. A rejected transaction
returns `protected-house-write` or `house-overlap` and commits none of its maps,
events, interiors, or map-tree additions. Human direct editing is unchanged.

2026-10-04: 버들항 조립 집의 지붕 폭 변경은 현재 승인된 집으로 동일한 에디터 roof 계획을 다시 실행해 결과가 정확히 일치할 때만 통과한다. 도구 이름으로 보호를 끄지 않는다. 벽/창/문과 네 타일 층, 원본 집, 직접 덧칠, 나중 사람 편집은 계속 보호한다. 줄어든 옛 지붕 여백까지 비교하며 직렬화된 제안의 최종 적용에서도 같은 검사를 쓴다.

Final application also checks the current live store before history or replacement.
`applyProposedProject` covers chat proposals, autonomous milestones, and cluster
AI acceptance. `applyRegionProjectWithHistory` covers full and partial region
approval after seam polishing. A safe detached tool result is not permission to
overwrite a later human house edit or to commit protected-cell changes introduced
by region postprocessing. Rejection leaves both the live project and undo history
untouched; see `applyProposedProjectHouseProtection`, `regionTaskHouseProtection`,
and `clusterAiModalHouseProtection` tests. Region tasks also retain newly completed
house snapshots from the full session proposal before clipping. Full, partial,
and immediate application check those snapshots after review polishing, so a
selection that excludes the north ridge cannot commit a damaged new house.
The selection is not expanded; unsafe candidates reject atomically.
`regionTaskCompletedHouse` covers clipping, approval-time re-polishing, and intact
house controls.

Completion is metadata-defined: `layoutPlan.regions` with `role:"house"` protect
the full bbox (including empty gaps between wings) plus its full-width north
ridge row `y-1`, clipped to the map. Human `structurePlacements` protect their
recorded rectangles, without an extra ridge. Both base layers and both persisted
sparse stack entries are compared exactly, including empty cells and absent
stacks. Stack rendering is deprecated, but that is not permission to erase saved
stack data. Non-house layout regions and raw wall/roof tiles do not acquire this
lock; existing fill role protections and incremental wall/door/window/roof
construction without completion metadata remain unchanged.

Roof-deck attachment protection requires recorded deck evidence (`shape:
"rooftop-deck"`, `shape:rooftop-deck` tag, or `roof-deck` tag), a recorded door,
and an existing upper ladder tile at the shared authored attachment coordinate.
Only that one ground attachment outside the bbox is added, not the whole yard;
an arbitrary nearby tile 322 is not evidence of a house attachment. The shared
ladder calculation is also used by `village/houses.ts` when authoring decks.

`houseKitDomain` preflights standalone/lots house footprints and records each
completed house after house-owned finishing, before subsequent yard work and
runner postprocessing. A draft-local seal retains those exact registration-time
values; it is never refreshed to accept later corruption. Legacy `build_house`
also preflights and registers. Durable ownership uses existing layout fields
and survives serialize/deserialize; no schema or lock UI was added. The next
transaction snapshots any accepted human edits, not original kit artwork.

Map deletion, changing the protected map's tileset ID/tile size, cropping, and
removing/shrinking/moving away/reclassifying recorded protection are rejected.
Descriptive labels, notes, and tags may change when protection is preserved.
New overlapping house geometry is rejected even when tile IDs are identical;
pre-existing overlaps are tolerated only while their overlap does not expand.
Village registration retains every earlier layout region and allocates unique
IDs. Phase 2 now seals village houses internally before environmental work;
see the construction contract below. The Phase 1 final guard remains unchanged.

Cluster approval (`clusterAiModal.ts`, including palette range classification) uses
`applyProposedProject` against the live store, not direct snapshot/replacement.
That common boundary owns house validation, undo, AI-attributed replacement,
focus and commit logging. A stale proposal that would overwrite human house
edits or remove a newly completed house leaves store/history and session draft
unchanged; the modal reports failure and keeps the proposal available. Safe
metadata-only proposals apply once and then rebase. Existing destructive/rule
confirmation hooks are unchanged. Regression: `test/clusterAiModalHouseProtection.test.ts`.

Focused contracts: `test/houseProtection.test.ts`, `test/toolHouseProtection.test.ts`,
`test/houseKitDomainSeam.test.ts`, `test/villageBuilderSeam.test.ts`,
`test/assistantMapPreservationGuard.test.ts`, `test/constructionToolsV3.test.ts`.
The session matrix covers accepted, same-turn, same-session, and newly created
maps against selection, `confirmDestroy`, and both `overExisting` values.

## Completed-house construction protection - Phase 2 (2026-09-06)

`village/builder.ts` finishes doors, ridge/roof/deck, banners, shop signs, and
linked interiors before publishing house regions. It captures exact layer/stack
snapshots once, locally to that builder invocation. Roads, yard fences, terrain,
environmental decor, landscape, placement cleanup, NPC placement, and snow ground
are checked against those same values after each stage. Road sub-stages also
check before retry rollback. No post-environment door/ridge restoration remains;
a damaged stage fails the whole tool with `protected-house-write`.

Village seals do not accumulate in the standalone producer's project WeakMap.
A discarded pipeline attempt discards its local snapshots; the accepted attempt
still passes the unchanged transaction guard after global tree repair. The
accepted start cell is excluded from new candidates so facade start restoration
cannot reopen a sealed house. Existing metadata houses and human stamp bounds
exclude new candidates and direct road/plaza/decor/landscape/snow writes, including
autotile neighbors. Roof-deck metadata also records custom deck templates through
the existing `roof-deck` tag. Only the existing bbox/ridge/recorded ladder geometry
is owned, not the whole yard. Exact counts, connected-road checks and explicit
capacity failure keep their existing contracts.

`fill_region` skips metadata-owned cells before passage previews, lower/upper
painting, `clearUpper`, and neighbor autotile writes. The fill-only structure-role
fallback checks both layers without creating ownership metadata. `filled` counts
permitted paint candidates; `mutatedCells` counts distinct final changed cells
(including unprotected reshaped neighbors); `skipped.structure` counts protected
requested candidates once. All-protected fills truthfully report zero change.

`forestComposition.ts` preflights floor tone/litter, bushes, gap closure, edge
feathering, undergrowth, full puddle candidates, and autotile neighbors. Tree
placement rejects the whole footprint. The supported ungrouped tree-base path
also excludes the repair canopy one row north before placing its trunk. Useful
work outside houses still succeeds. No force option, schema, lock UI, raw-wall
completion inference, human-brush restriction, or final-guard exemption was added.

Primary regressions: `houseProtectionFill`, `houseProtectionForest`,
`houseProtectionLifecycle`, and `villageHouseProtection`. Runnable integrated
50x50/100x100 evidence: `.omo/evidence/house-protection/p2/exercise.mts`.

## 퀘스트 입력과 완주 증거 계약 (2026-09-05)

프리셋 확장(2026-10-01): 공용 고정 구성 27종 + `custom` 직접 조합.
`questPresets.questPresetIssue`가 프리셋/blueprint와 실제 목표 순서를 대조한다.
`questValidation`은 맵·이벤트·아이템·부대·배우·제작법과 목표 수량을 적용 전에 검사한다.
목표는 9종(talk/collect/kill/reach/inspect/deliver/choice/escort/craft), 최대 12단계.
여러 단계 프리셋은 `order:sequence`; 수락·미완료·앞 단계·시간 조건으로 단계 건너뛰기와 재계수를 막는다.

물품은 실제 소지 수량을 네이티브 data-query로 확인한 후 소비하고, gather/lost_item/repeatable_contract는
보고할 때 납품한다. choice는 비용·전투·결과 플래그·오답 재시도를 지원. escort는 실제 follower,
craft는 실제 제작법의 성공 결과다. worldChanges는 보고 후 기존 이벤트 페이지,
requiresQuestKeys는 앞선 단계 퀘스트의 완료, repeatable은 회차별 목표와 수집원 초기화다.
`def.dialogue`는 의뢰인 대사, `step.label`은 플레이어 목표 문구.
컴파일러가 생성한 내부 진행 ID를 결과 effects로 덮을 수 없다.
같은 key의 재컴파일이나 목표 인물을 보고 의뢰인 이벤트와 겹치는 입력은 거절한다.

자세한 조사·구조·한계·재현은 [퀘스트 프리셋 조사](quest-preset-research.md).
단계형 자동 완주 검증의 기존 한계는 그대로이며, fixture 인터프리터 확인과 실제 플레이를 구분한다.

`create_quest`는 `QuestDef`의 단계 정의와 이벤트/플래그를 만들며 graph를 만들지 않는다. 기존 이벤트(`{mapId,eventId}`)를 의뢰인·대상으로 쓰면 그 사람의 페이지는 그대로 두고 의뢰 페이지(`<이벤트>_<키>_offer|active|talkN…`, 걸려 있는 동안만 조건이 맞는다)를 뒤에 덧붙인다 — 화자·얼굴·움직임·상점/여관이 남고 끝나면 그 사람 대사로 돌아간다(`src/project/quest/questHost.ts`, 2026-11-11; 장 구성기만 내부 인자 `takeOverNpcs` 로 옛 배치). `questToolSchemas.ts`가 giver/target의 `{mapId,eventId}` 또는 `{create:{mapId,x,y,name}}`, collect의 `itemId/count/sources`, kill의 `troopId/at`, reach의 `mapId/x/y`, inspect의 `at/lines`, deliver의 `target/itemId/count/gives`, choice의 `target/prompt/options`, escort의 `target/destination`, craft의 `recipeId/at`를 모델 스키마에 모두 노출한다. 공통 runner의 검사는 얕으므로 `parseQuestDef`가 실제 kind별 중첩 구조를 컴파일 전에 검증한다. 오류에는 `def.steps[0].at.mapId` 같은 경로와 올바른 형태를 싣는다. provider용 키 합집합 때문에 공통 좌표 정규화가 reach/talk에도 `at`를 합성할 수 있어, 단계 파서는 해당 kind의 필드만 검증한다.

`define_quest.completesWhen`은 이벤트용 `CONDITION_SCHEMA`와 다르다. **switch/variable/storyFlag 3종**과 `{all:[조건,...]}`만 모델에 노출한다. gold/item/selfSwitch 또는 `{kind:"all",conditions:[...]}`는 지원하지 않는다. 아이템 획득이나 전투 결과를 조건으로 쓰려면 이벤트가 switch/variable에 기록한 값을 참조한다. 같은 ID의 단계 정의를 graph로 교체하는 호출은 `quest-kind-conflict`로 거부한다. 성공을 만들기 위해 원래 단계 메타를 지울 수 없다.

`verify_quest`는 **선언된 graph 노드만** 검사한다. 미선언 목표의 완성도나 전체 게임 완주를 뜻하지 않는다. walkthrough에 `manualHints` 또는 debug `set` 단계가 있으면 read 도구 실행은 정상이어도 `data.ok=false`, `verificationStatus:"manual-required"`이며 요약은 `미검증`이다. `simulationOk`는 디버그 대체를 포함한 시뮬레이션 결과이고, `verifiedNodeIds`는 완주 증거가 있는 노드 목록이다. `workItemOutcome.verifyAuthoredQuestsPlayable`도 동일하게 수동/강제 세팅을 완료 근거에서 제외한다. 단계형 퀘스트의 자동 완주 검증은 아직 지원하지 않으며, 기존 정의를 보존한 실제 플레이 검증이 필요하다고 안내한다. 같은 ID의 `define_quest` 재등록을 권하지 않는다.

회귀: `test/questToolContract.test.ts`(중첩 입력·실제 예시·overwrite 거부), `test/questGraph.test.ts`(전투·맵 이동의 debug 대체는 미검증), `test/bossPhaseQuestOutcomeGate.test.ts`(직접 완료 게이트). Provider 계약은 `test/toolSchemaProviderCompat.test.ts`.

## DB 조회 페이지와 마을 전체 범위 (2026-09-05)

`get_database_records`는 collection/include 외에 `ids`, `limit`(1~500), `offset`을 받는다. 응답은 실제 `records`, 필터 후 `total`, 이어 읽을 `nextOffset`(없으면 null)이다. 대규모 DB에서 ID 목록을 먼저 읽고 기존 레코드 변경 직전 `ids:[실제 ID], include:"full"`로 필요한 원본만 조회할 수 있다. 페이지에 반환되지 않은 ID는 조회 증거로 인정하지 않는다.

`author_village`의 target.fullMap 또는 루트 fullMap이 true이면 세션이 뷰포트 20×20 bounds를 끼워 넣지 않는다. 전체 맵 요청과 부분 bounds를 함께 전달하면 `village-scope-conflict`로 거부해 둘 중 하나를 고르게 한다(사람 승인 단계가 아니라 모델의 인자 수정). bounds를 조용히 넓히거나 전체 요청을 부분 시공으로 완료하지 않는다. Tests: `authorVillageViewportBounds`, `authorVillageScopeGate`.



> **Encoding note:** Some Korean descriptive text has EUC-KR→UTF-8 mojibake from the original source commit. English terms, file paths, and code references are intact. For accurate Korean, consult the referenced source files. Partial automated restoration applied; remaining garbled CJK is irreversibly corrupted.

Soft-confirm vocabulary, region task routing, AI visual polish, dock modes, tool exposure caps, and MCP bridge.

- **루트 컨테이너의 게임 느낌은 `src/editor/lootFeedback.ts` 한 곳에서 낸다 (2026-09-04 실측 결함 수정):** `place_chest` 와 `place_concept` 의 `loot` 칩(나무 상자·잡화 상자·캨비닛·술통·진열대)이 「지급 + 텍스트」만 뻑어 상자를 열어도 소리 하나 없고 열림 페이지가 **닫힌 그림**을 그대로 썼고, 공지 문장은 raw `item_potion` id 를 노출했다. 이제 닫힘 페이지는 `chestOpenCommands`(개방 SE `cc0-se-osx-wooded-box-open` → `setEventGraphicPattern` right(반개방) → up(개방), 각 `wait`) → `lootGrantCommands`(아이템 징글 `…nes09` → `changeItem` → 사이 → 동전 `cc0-se-orp-inventory-coin` → `changeGold`) → DB 이름으로 쓴 `text` → `setSelfSwitch` 순이고, 열림 페이지 그래픽은 `chestOpenedGraphic`(같은 슬롯의 up 프레임)이다. 타일 가구인 개념 loot 는 `lootRummageCommands`(같은 나무 SE + wait) 다음 동전→금화→문장. RM2k3 Object 차셋의 상자 슬롯은 **방향 행**이 개방 단계다(down=닫힘, right=반개방, up=개방 — Object1.png 슬롯 6 실측). SE id 는 전부 CC0 카탈로그라 참조 검증을 통과하고 `test/lootFeedback.test.ts` 가 `isSeCatalogResourceId` 로 오타 회귀를 잡는다. 출하 플레이어 증명은 `npm run qa:runtime -- --scenario chest-open`(`openwiki/testing.md`).

- **의도 라우팅은 모델이 한 번 선언한다 (2026-09-03, 키워드 분류기 7종 삭제):** 턴 시작에 `intentDeclarationClient.createLlmIntentDeclarer` 가 lite 모델·`json_object` 로 사용자 원문을 읽어 `{mode, space, facility, targetMapId, useSelection, clarify, needsPlan, resetsContext, tools}` 를 선언하고(`src/ai/intentDeclaration.ts`, 1.7~2초), 세션은 그 선언만 소비한다 — 되묻기(chat 에서만, 모델이 낸 질문 그대로), 플래너 스킵(selection·question·single-step), 플래너 direct 존중, 볼륨 막대(플래너가 `new_plan.volume` 으로 선언한 것만), 하이브리드 툴 노출(코어·조회 제어면 + 선언/계획/자연어 후보, 검색 승격, 실패 시 전체 카탈로그 fallback), 수정 대상 맵, 완성도 린트. 본문 모델에는 **의도 노트**(「대장간 = place_concept(query:"대장간"), 야외/실내 다시 묻지 말 것」 등)와 **선택 영역 노트**가 오케스트레이션 메시지로 간다. 「도구 규칙」 가이드 17줄과 카테고리 가이드는 **툴 설명 40곳으로 옮겼고** 메시지는 사용자 발화 + `[컨텍스트]` 사실만 싣는다. 삭제: `modifyIntent`(→`contextFooter.ts`)·`intentClarify`·`plannerSkip`·`regionIntentRouter`·`INTENT_KEYWORDS` 문장 스캔·볼륨 정규식/강제 계획·`detectConstructionIntent`. 근거는 2026-09-03 감사(52문장 매트릭스·브라우저 17회): 가이드(기계 텍스트)를 분류기가 사용자 말로 읽어 chat 되묻기 22/52 오탐, 플래너 protocol-lock 오발, 「이 마을에 상인 하나 추가해줘」 93초·맵 3장 폭주. 설계 노트 `docs/superpowers/specs/2026-09-03-llm-intent-routing-design.md`, 진단 스펙 `test/e2e/_intent-router-cases.spec.ts`(CASES/AGENT_MODE/CASES_OUT). 아래 「도구 규칙 공유」「영역 라우터」「되묻기 정규식」「볼륨 계약 코드 강제」 서술은 이 날짜 이전 상태다.
- **시설은 모델이 설계하고 코드가 시공한다 — 「AI 는 소비만」 철회 (2026-09-03):** 「여관 지어줘」가 매번 픽셀 단위로 같은 맵을 냈다. `place_concept` 경로(도면 `layoutConceptFacility` → 구성 `composeConceptRoom` → 카탈로그 그림)에 난수가 한 곳도 없었고 `seed` 는 테마 가구 경로에서만 소비돼 죽어 있었으며, 모델은 시설명 외에 넣을 인자가 없었다. 이제 DB 「맵 → 타일셋 → 개념 꾸러미」의 시설은 **템플릿(출발점)**이다: 모델이 `get_concept_facility(query)` 로 템플릿(plan 모양)·물건 어휘·여관 `variants[]`(시골 단층 / 2층 / double-row)를 읽고, 수식어가 없어도 규모·layout 을 정한 `plan` 을 `place_concept({query, mapId, plan})` 에 넘긴다. 좌표·벽·문·이벤트는 여전히 코드 몫이다(모델이 bbox 를 찍던 옛 경로의 실패를 되풀이하지 않기 위해). 경계는 `src/editor/conceptPlan.ts` `parseConceptPlan` 이 한 번만 검증한다 — 어휘에 없는 objectId·모르는 칩·없는 장소 참조·범위 밖 count/level 은 `invalid-plan` 으로 거절하고 허용값을 문장에 담는다. 템플릿의 `required` 물건을 설계에서 빼면 **경고**(거부 아님). 템플릿에 없는 시설(「목욕탕」)도 plan 이 있으면 짓는다. `plan` 생략 시 종전과 같이 템플릿 그대로. `composeConceptRoom` 은 `seed` 를 받아 방마다(`deterministicRng(seed, "concept", roomId)`) 첫 가구의 좌우, 동률 후보, 구석·러그 자리를 흔든다 — 자리 채움을 깨지 않도록 「가장자리 시작」 규약은 유지하고 서↔동만 뒤집는다. `seed` 생략 시 mapId 해시에서 파생(같은 mapId 는 같은 배치). 의도 선언의 시설 `tools` 는 `[get_concept_facility, place_concept]`. 프롬프트 절 「개념 꾸러미 — 시설 템플릿」과 툴 설명이 같은 순서를 말한다. Tests: `test/placeConceptTool.test.ts` 「place_concept plan」 9건(3객실+주방 설계, 필수 누락 경고, invalid-plan 3종, 템플릿 없는 시설, 2층 설계, seed 변주·재현, 전 seed 자리 채움).
- **시설 실내는 place_concept 가 개념 꾸러미를 읽는다 (2026-09-02):** 사용자가 데이터베이스 「맵 → 타일셋 → 개념 꾸러미」에서 고친 시설→장소→물건→칩 나무가 정본이다. `place_concept({query, mapId})` 가 그 나무를 풀어 실내 맵을 시공하고, 테마 하드코딩 가구는 끈다. 빈 배열(`[]`)은 재시드하지 않는다. 「여관 지어줘」는 실내 시설로 라우팅하고 야외/실내 되묻기를 하지 않는다(「여관 주인」은 직업이라 빼다). 40툴 상한에는 핀하지 않고, 설명 낱말 승격·`find_tools` 로 손에 넣는다. **시공은 도면·구성·칩 집행까지 한다(2026-09-02 개편):** 장소 `role/size/count` 로 홀(정문)→복도→방 3단 도면(`layoutConceptFacility`), 슬롯 구성(`interiorConceptCompose.ts` — 벽걸이는 벽면, 계단은 복도 끝, 문 앞 통로 비움, 못 놓은 물건은 `concept: … 자리 없음` 경고), 칩 이벤트(`interiorConceptEvents.ts` — sleep=`inn`, transfer=계단 연결 지점, loot=1회 노획, event=조사). 툴 결과 `data.rooms`·`data.connections`(미연결 계단은 대상이 같은 맵 정문) 을 싣는다. 실제 조수 턴 증거 스펙: `test/e2e/_place-concept-inn-evidence.spec.ts`(진단), 보고서 `scripts/gen-place-concept-report.mts`. **두 턴 사이 DB 수정은 세션이 다시 읽는다 (2026-09-02 실측 수정):** 세션 draft 는 마지막 적용 시점 사본이라 사용자가 임시 탭에서 여관→주막으로 고친 뒤 「주막을 새 맵으로 지어줘」가 「찾지 못했다」로 실패했다. 패널 `sendText` 가 새 턴 직전 승인 대기 제안이 없으면 `AssistantSession.syncBaselineFromStoreIfClean(store.getCurrent())` 로 기준을 맞추고 시스템 프롬프트를 재조립한다(`rebaseProject` 는 이제 `turnProposals` 도 비운다). 실측 함정: 「주막 만들어줘」는 여관 맵이 이미 있으면 모델이 기존 맵 단장(`furnish_interior_space`)으로 읽는다 — 새 맵이면 문장에 「새 맵으로」. 영역 라우터(`regionIntentRouter`)는 여관 같은 실내 시설 낱말이 있으면 structure 가이드를 떼지만, 야외 자리 단서(공터·부지·마당·들판·야외)가 함께 오면 남긴다(「이 공터에 여관을 짓고…」는 야외 건물 + 실내). WorkPlan `complete_work_item` 이 직전 `place_concept` 성공을 「기록 없음」으로 거부하던 false negative 는 고쳤다(2026-09-03): 원인은 라운드 끝 successTools 자동 완료가 성공 툴 집합을 비운 뒤 모델이 같은 항목을 명시 완료한 것 — 이미 done/skipped 인 항목은 `completeWorkItemById` 가 `alreadyDone` 으로 idempotent 하게 받고 「다시 시공하지 마세요」라고 답한다(`test/workPlan.test.ts`). 거부 → 재시공으로 같은 맵을 두 번 짓던 실측이 `reports/place-concept-inn/e2e/receipt.json` 에 있다. Tests: `test/placeConceptTool.test.ts`, `test/placeConceptAssistant.test.ts`(스텁 LLM 첫 라운드 노출·호출), `test/placeConceptRender.test.ts`, `test/intentClarify.test.ts`. **시설 아홉 종 (2026-09-02 다양화):** 실내 칩셋 초안은 여관·민가·상점·술집·서재·대장간·교회·창고·길드(`CONCEPT_FACILITY_TEMPLATES`)다. 툴 설명에 그 시설명과 별칭(주막·도서관·성당)을 낱말로 박아 「상점 지어줘」「대장간 만들어줘」가 승격(matchScore ≥ 20)된다 — 설명의 낱말을 지우면 승격이 죽는다(`test/conceptFacilityTemplates.test.ts` 가 모든 초안 라벨로 잠근다). 시스템 프롬프트 개념 꾸러미 절은 **두 단계**다(2026-09-03): 초안 그대로(칩셋에 `scratchConceptBundles` 가 없음)면 시설명 한 줄(`query=시설명`), 사용자가 고친 나무(배열 있음)면 시설마다 한 줄(`query="…"`, 장소 `[역할·크기 ×개수·바닥]`, 물건 라벨 + 표식 `*필수 ⌂수면 $노획 ↔맵 연결`, 벽 재질은 기본값이 아닐 때만, 9시설 ≈ 1,500자). 빈 프로젝트 프롬프트는 20,000자 예산 중 약 19,250자를 이미 써서 초안에도 시설별 줄을 싣자 뒤의 「게임 스타일 문서(발췌)」가 밀려났다(`test/worldAiExclusion.test.ts`) — 프롬프트 절을 늘릴 때 이 테스트가 예산 카나리아다. 찾지 못한 시설명은 오류 문구에 지금 부를 수 있는 시설 목록을 싣는다. **층(2026-09-03):** 장소 `level`(1~3) 이 둘 이상이면 `place_concept` 이 층마다 맵(`<mapId>_2f`, 「<시설명> 2층」)을 짓고 코드가 잇는다 — 아래층 계단(transfer 칩) → 위층 문 자리 북쪽 착지, 위층 정문 이벤트 → 「계단(아래)」 → 아래층 계단 앞. 층마다 밴드 폭을 가장 넓은 층에 맞춘다(`minBandWidth`). 결과 `data.floors`. 아래층에 계단이 없으면 정문 앞으로 내려오고 경고. 초안 아홉 종은 한 층이다(`test/conceptFacilityLevels.test.ts`). **볼륨 계약 폭주의 근인(2026-09-03 수정):** 패널이 매 턴 붙이는 「도구 규칙」 가이드의 마을·상점·NPC 낱말이 의도 스캔에 섞여 모든 공간 요청이 마을 막대를 받았다 — `stripContextFooter` 가 가이드 블록(「도구 규칙:」/「(영역 작업: …)」 첫 줄부터)을 뗀다. `buildVolumeWorkPlan` 은 막대가 요구하는 축만 항목으로 둔다. 실측 「여관 지어줘」 66초·툴 19회 → 10초·툴 3회(`test/e2e/_concept-inn-audit.spec.ts`, 감사 로그 전체 덤프 진단 스펙). **의도 라우터·되묻기에는 여관 외 시설명을 넣지 않았다** — 「대장간 지어줘」는 야외 건물일 수 있어 기존대로 실내/야외를 되묻고, 실내로 답하면 place_concept 이 짓는다(코퍼스 `blacksmith-full` 은 structure+npc-shop 을 기대한다).

- **조수 예산은 후하다 (2026-09-01):** 채팅 기본 `maxTokens=200000` · `maxToolCalls=2000`. 영역 AI 천장도 2000 (`REGION_SURFACE_MAX_TOOL_CALLS`). 저장된 옛 공장 기본(토큰 32768/툴콜 200)은 로드 시 새 기본으로 승격. WorkPlan Ralph 자동 이어가기 256단계. 시스템 프롬프트 문자 예산 100000. 타일셋 분석의 `max_tokens` 8192 핀은 그대로다(동반 서비스/Antigravity 는 제한 없음). Tests: `test/aiLlmClient.test.ts`, `test/assistantEndpoint.test.ts`, `test/regionTaskRun.test.ts`.
- **볼륨 오케스트레이션은 코드가 강제한다 (2026-09-01):** 예산만 올려서는 모델이 한 줄 NPC 로 퇴장한다. `volumeContract.ts` 가 턴 시작 스냅샷 대비 델타 막대(RPG=맵3·상태별 NPC6·상점1·퀘스트1 / 마을=맵1·NPC3·상점1)를 재고, 플래너 `direct` 를 거부하며, 툴 없는 종료에 `HARNESS CONTINUE` 를 최대 8회 재주입한다. 사용자 「계속」은 안전 상한(Ralph 256 / 자율 런 48) 뒤에만 남는다. Tests: `test/volumeContract.test.ts`, `test/volumeContractSession.test.ts`.
- **런이 끝나면 토큰·시간을 남긴다 (2026-09-01):** `runRecap.ts` 가 호출 지점 토큰 델타와 경과, 플래너/Ralph/볼륨/툴 과정을 감사 `run-recap` JSON 과 활동 로그에 기록한다. 채팅에는 토큰 한 줄만 보인다. Tests: `test/runRecap.test.ts`.
- **AI 가 깐 NPC 는 기본으로 배회한다 — 정지는 이제 명시여야 한다 (2026-10-05):** 사용자 신고 "다 멈춤이 기본값이네" — `place_npc` 로 흔한 이름("농부"·"촌장 보좌"·"나그네")으로 NPC 를 깔면 `resolveNpcMovement` 가 아키타입 미매치를 `ambiguous → PASSIVE(fixed)` 로 되돌려 **경고도 없이** 전부 제자리에 얼어붙었다(실측: `place_npc` 9개 중 7개가 `fixed`). 이제 미매치는 `default → WANDER(random, speed 2, frequency 3)` 이고 추론 근거를 경고로 남긴다(`이동 추론 → random(배회)`). 확실히 고정인 역할(상점·주인·점주·여관·문지기·경비·간판·안내판·접수·동상·표지판)만 anchored 로 남고, 추격·매복은 그대로 approach 다. `eventCompile.compileSimplePage` 의 movement 미지정 폴백도 `PASSIVE_MOVEMENT`(fixed) → `DEFAULT_NPC_MOVEMENT`(random) 로 바뀌었다 — 제자리 페이지가 필요하면 호출자가 `movement: PASSIVE_MOVEMENT` 를 명시한다. **좌표 자동 착지·점유 판정(`priority==="same" && overlapForbidden`)은 손대지 않았다** — 그건 RM2K3 정상 동작이고(자기 몸은 `findBlockingEventOverlappingRect` 의 `excludeEventId` 로 제외, 형제 차단은 의도), 통로를 끊는 영구 차단은 `eventPassageBlock.ts` 가 옆 칸으로 옮긴다. 런타임은 `fixed` 면 무버를 아예 만들지 않으므로(`playScenePageMoveRoutes.ts` `case "fixed": return null`) 정지는 런타임 결함이 아니라 **저작 기본값** 결함이었다. Tests: `test/npcMovementInference.test.ts`, `test/npcMovementSelection.test.ts`.
- **복잡한 NPC 는 조회 후 상태별 다중 페이지 (2026-09-01):** 한 줄 인사 `place_npc` 만 부르는 단편 저작을 막는다. 프롬프트 블록 `EVENT_PAGE_SEMANTICS_BLOCK` + 수칙 8이 조회 순서(`find_events`/`get_event`/`get_story_state`/`get_database_records`)와 상태별 페이지 패턴을 고정하고, `place_npc.characterId`·페이지별 `name`/`graphic`, `make_villager` 의 `pages`/`dialogue.when`(switch·selfSwitch·friendship) 이 그 패턴을 실제로 받는다. `find_events` 매치는 pageCount/conditionKinds 를 포함한다. 상세는 `openwiki/editor-event-authoring.md`. Tests: `test/aiEventPageSemantics.test.ts`, `test/toolsMapManagement.test.ts`.

- **들어가서 걷는 집은 `author_house(interior:"linked-interior")` 한 번이 정답 (2026-09-04):** 외장만 짓고 `create_transfer_pair`/`start_interior_room_session` 으로 잇는 3단계는 가짜 출입구(같은 맵 teleport)와 점유된 문 칸에서 깨진다. `linked-interior` 는 실내맵+문/출구 양방향 전이를 원자적으로 만든다(`houseKitDomain` → `createHouseInteriorMap`). `interior` 생략도 이 모드가 기본. `space:"both"`·야외 집·영역 위 집은 이 경로, 외장 없는 독립 실내만 세션, 개념 시설은 `place_concept`. Tests: `test/intentDeclaration.test.ts`, `test/proposalCompleteness.test.ts`, `test/interiorRoomPipeline.test.ts`, `test/constructionContracts.test.ts`.
- **다층 linked-interior 의 상층에는 정문 이벤트가 없다 (2026-09-13 실측 수정):** 실내 파이프라인은 맵마다 `ev_entrance_<id>` 를 두는데, 상층 플랜엔 `returnMapId/X/Y` 가 없어 이 이벤트가 **자기 맵의 남벽 칸**을 가리키는 미연결 전이가 됐다 — `transfer-impassable` 로 시공이 통째로 거부됐다. 작사 계단(`authoredDescent`)이 없는 상층에서는 `ev_entrance_` 를 지우고, 상층→하층 하강은 `placeStairTransfer` 의 `ev_exit_f*` 가 소유한다. **하강 착지는 계단 칸이 아니라 그 옆 바닥이다**(`stairFootCell`): 상승 계단 칸에 내리면 playerTouch 위에 선 상태가 된다. 날개별 `stories` 가 선언된 계단식 집의 실내 층수는 가장 높은 날개 층수를 따른다 — 높이 휴리스틱이 선언을 덮어쓰지 않는다(`houseInteriorStories`). 회귀: `test/houseKit.test.ts` 「계단식 2층 linked-interior…」「날개 선언 층수…」.
- **집 문은 기본 개방 — 걸어 들어가면 열린다 (2026-09-05 갱신):** 실외 집 시공(`author_house`/`build_village`/`build_house_kit`)의 집 문은 문 스프라이트(벽 칸, below 장식) + 문 앞 통행 칸의 투명 발판(`<doorEventId>_step`, playerTouch+below) 두 이벤트다. 문 칸은 벽이라 밟히지 않으므로 playerTouch 발판은 문 앞에만 둔다 — 시작집 문(STARTER_HOUSE_DOOR_APPROACH)과 같은 배치. 발판은 `callMapEvent(doorEventId)`로 문 본체의 활성 페이지를 실행한다. 이전에는 발판이 `transfer`만 가져 문 본체의 열림 SE·프레임·대기를 전부 건너뛰었다. 본체 페이지를 복사하지 않아 이후 사용자가 바꾼 소리·조건·명령도 그대로 따른다. 기존 문을 고칠 때는 발판의 단일 transfer를 문 ID를 가리키는 callMapEvent로 바꾸고 문 그림·페이지·실내·출구는 보존한다. **귀환 착지가 발판과 같아도 즉시 재전이하지 않는다:** `transferTo`는 도착 후 auto만 실행하고 playerTouch는 걸음 완료 때 평가한다. 벽 위 문 그림의 통행 경고와 착지 발판 경고만으로 런타임 불량을 단정하지 말 것. Tests: `test/houseDoorOpen.test.ts`(실제 생성→호출→열림 순서·원본 편집 보존·귀환 시 접촉 미실행). **(2026-10-30) 발판은 밟아도 발동하지 않는다** — 런타임이 바로 윗칸 문 본체를 부르는 발판을 문 입구로 읽어(`project/doorEntries.ts`), 문 앞 칸에서 문 쪽으로 걸거나 확인·탭할 때 문 본체를 돌리고 문간으로 한 걸음 들어간 뒤 옮긴다(`runtime-m2-flow-controls.md` 「Walking into a door」).

- **죽은 callMapEvent 경고 — 조용한 무시 종결 (2026-09-20):** 웹 워크스페이스 프로젝트에서 AI 마을 시공으로 만든 집 문 본체 12개의 페이지 명령이 전부 비어 있고, 전이 대상 실내 맵도 사라진 상태가 발견됐다. 런타임은 이런 호출을 조용히 건너뛰므로 발판을 밟아도 아무 일 없이 지나갔다. 경고 노출은 네 곳: (1) 호출부 명령 행 — 대상 페이지가 비어 있으면 `callMapEvent.target-inert`, 대상의 transfer 목적 맵이 사라졌으면 `callMapEvent.transfer-target-missing` 경고(`validateEventDraft`). (2) 대상 이벤트 — 이 이벤트를 부르는 caller가 있는데 페이지 명령이 비어 있으면 `page.empty`가 `callMapEvent.target-page-empty` 경고로 격상(`validateEventDraft`). (3) 마커 툴팁과 좌측 이벤트 목록 호버 — 각 이벤트의 경고를 `⚠` 줄로 가져와 검사 없이도 보이게 한다(`collectCallTargetWarnings`). 판정 정본은 `src/editor/eventCallTargetStatus.ts`의 `callMapEventTargetStatus`. Tests: `test/callMapEventWarnings.test.ts`.
- **출입구·타일은 벽에 바짝 붙인다 (2026-08-31):** 모델이 벽·맵 끝에서 1칸 안쪽에 좌표를 잡는 버릇이 있다. `create_transfer_pair` 는 `snapFlushToWall`(`src/editor/tools/wallFlush.ts`)로 그 1칸을 당긴다 — 맵 가장자리(x=0 / width-1)와 벽 바로 앞 통행 칸. playerTouch+below 는 벽 칸 위에서 발동하지 않으므로(`openwiki/runtime-sessions.md`) 벽 위 요청도 바로 앞 통행 칸으로 옮긴다. 문 자리 자체가 이벤트에 점유됐으면(여관 문 이벤트 등) 1칸 안쪽을 gate로 쓰지 않는다 — 스냅이 밀려난 자리를 radius=0에서 제외하고 옆 flush 칸을 먼저 찾으며, 착지가 점유된 후보도 버린다(2026-09-04). `fill_region` / `paint_tiles` rect 는 맵 **안 벽** 과의 1칸 틈만 메운다(맵 가장자리까지 늘리면 원형 호수가 남쪽으로 샌다). 프롬프트 정책 「벽 밀착」과 도구 description 이 같은 말을 한다. Tests: `test/wallFlush.test.ts`, `test/transferGateOccupied.test.ts`, `test/agentUxPolicyPrompt.test.ts`.

- **구조물 스탬프는 사람 팔레트 전용 (2026-08-31):** 구조물 스탬프는 LLM 비노출이고 사람 팔레트에서만 쓴다. 프롬프트 수칙 11과 「구조물 스탬프는 사람 팔레트 전용」 절이 같은 금지를 말한다. 집=`author_house`, 마을=`author_village`, 벽=`build_wall`, 지형=`fill_region`, 소품=`place_props`. 사람 팔레트 선반·`applyPaletteStamp` 경로는 그대로다. Tests: `test/structureKitTools.test.ts` 「제거된 구조물 스탬프 호출은 미등록으로 거부된다」.
- **`author_house.templateId` 는 두 카탈로그를 가리킨다 — 날개 템플릿 + 저작 형태(셀 레시피) (2026-09-13):** 날개 문법(`stampFootprintHouseKit`, 열당 지붕+벽 밴드 하나)으로는 벽→지붕→벽이 세로로 쌓이는 형태를 못 만든다 — 계단 사선 지붕·발코니·2층 문이 있는 저택이 그 예다. 그래서 `src/project/defaults/authoredHouseFormCatalog.ts` 가 고정 셀 레시피(`rows` = 하위/상위 행렬, `-1`=불변, 문 칸은 벽으로 두고 `doorAt` 선언)를 들고, `parseHouseRequest` 가 날개 카탈로그 조회 실패 시 형태 카탈로그를 본다(형태면 wings[0]=앵커, wings 는 형태 bbox 단일 rect 로 전개). 실제 스탬프 선택은 `src/editor/authoredHouseFormStamp.ts` 의 `stampHouseExterior` — 도메인은 한 줄만 부르고 결과의 `formId` 로 요약을 갈라 「창문 레시피」를 적는다(도메인 파일은 220 LOC 상한 — `test/houseKitDomainSeam.test.ts`). 내부 맵·문 이벤트·보호 등록·diff 는 기존 `buildHouseKit` 경로 그대로 — 형태는 `stories` 를 스스로 선언해 실내 층수도 맞는다(manor-balcony=2). 새 형태 추가는 레시피를 카탈로그에 싣고 `test/authoredHouseForm.test.ts` 계약(치수·레이어 정책·JSON 왕복)을 통과시키면 된다. 마을 슬롯 카탈로그(`houseTemplateCatalog`, w≤8)와는 분리됐으므로 자동 배치에 섞이지 않는다.

- **"여기에 마을"은 보고 있는 화면에 지어진다 — 타일 사각형 규약은 좌상단 기준·칸 수·마지막 칸 x+w-1 (2026-08-30):** `author_village` 가 `kind:"existing"` 이면서 `target.bounds` 가 없으면, **호출 경계**가 라이브 뷰포트 스냅샷 중심에 `MIN_SIZE`(20, `tools/village/constants.ts`) 정방형을 만들어 맵 안쪽으로 밀어 넣은 뒤 구체적인 좌표로 인자에 박는다(`AssistantSession.resolveToolCallArgs` → `viewportVillageBounds`, `src/editor/tools/authorVillageSupport.ts`). **툴 자신은 `(draft, args)` 의 순수 함수로 남는다** — bounds 가 없으면 툴은 여전히 맵 전체를 재포장한다. 라이브 상태를 툴 안에서 읽으면 같은 인자가 카메라 위치에 따라 다른 영역을 시공해, `applyToolSequenceToStore` 재적용과 감사 재생이 사용자가 검토한 영역과 달라진다. 채팅 경로 전체로 보면 맵 전체 재포장은 **그 맵에 맞는 스냅샷이 없을 때만** 일어난다. 왜 필요했나: 라우팅 예시 문구가 모델에게 bounds 를 생략하라고 말하므로, 예전 기본값은 사용자가 한 화면만 가리킨 맵을 (0,0) 부터 다 덮었다. **함정:** 뷰포트 스냅샷은 한 변이 최대 16타일로 재단되고(`DEFAULT_VIEWPORT_MAX_SPAN`, `src/ai/mapViewportContext.ts:35`) rect 파서는 w/h 20 미만을 거부하므로(`MIN_SIZE`), 스냅샷 사각형을 **그대로 넘길 수가 없다** — 그 부정합이 헬퍼가 자기 정방형을 따로 만드는 이유다. 사각형 규약은 이제 `set_build_spec` 스키마 설명과 시스템 프롬프트의 뷰포트 블록에 명시된다: 좌상단 원점, w/h 는 타일 **칸 수**, 마지막 칸은 x+w-1 / y+h-1. `가시 영역` 줄은 그에 맞춰 마지막 칸을 **포함해** 찍는다 — 예전엔 반열림 끝값을 찍어, 그것을 그대로 베낀 모델이 한 칸 밀렸다. 스냅샷의 타일 크기는 `TILE_SIZE`(16) 고정이지 `map.tileSize` 가 아니다 — 그리기·`pointerToTile` 이 전부 16 단위라 여기서만 `map.tileSize` 를 쓰면 스냅샷과 나머지 사이에 좌표계가 쪼개진다. Tests: `test/authorVillageViewportBounds.test.ts`, `test/mapViewportContext.test.ts`.

- **AI reach: prompt capability index + natural-language escalation + authored-data facades (2026-08-27):** three separate walls kept the assistant out of editor areas that already existed, and all three are now closed.
  1. **The model could not see what exists.** The registry holds 148 LLM-reachable tools but only 40 schemas ride each round, and `buildSystemPrompt` listed none of them — an unexposed tool was indistinguishable from a missing feature, which is exactly how the 2026-08-23/24 "그 기능이 없습니다" incidents below happened. `src/ai/toolCapabilityIndex.ts` now builds a **names-only** index of `activeTools()` grouped by editor area (핵심/맵/타일·배치/이벤트/데이타버이스/퓠스트/월드 그래프/전통/시스템 + 기타 catch-all; a multi-domain tool appears under its first domain only, every live tool exactly once) and `buildSystemPrompt` emits it directly after `INTRO`, before the budget slicer's reach. **The index's own char cost is added to the effective budget** because the empty-project prompt already measured 11,978 chars against `DEFAULT_BUDGET_CHARS` 12,000 — without that, the index would have silently evicted the map-region tail. It also survives the smallest calibrated budget (`tokenBudget` clamps to 0.5x = 6,000). Its rule block states that every listed name exists, that a missing schema means `find_tools(query)` then call it next round, that reporting a listed capability as unsupported is a defect, and that the UX-policy engine limits (3D, real-time action battle, external API/plugins, real deployment) still stand. Contract: `test/aiToolCapabilityIndex.test.ts` — exact-once coverage against the LIVE registry (a newly registered tool cannot fall out silently), no deprecated name advertised, pre-existing sections still render, deterministic output, and a char ceiling that fails loudly when the index balloons.
  2. **Escalation only fired on exact tool names.** `mentionedToolSchemas` needs the user to type the registry name, so "타이틀 화면 바곶줘" (domains core|map|system, `set_title_screen` not in the 40) escalated nothing. `src/ai/capabilityEscalation.ts` scores the request against the whole active registry with **the same matcher `find_tools` uses** (`matchScore`, now exported from `discoveryTools.ts` — one matcher, so auto-escalation and model-driven discovery never disagree), requires score >= 20 so a single incidental word cannot drag a tool in, drops already-exposed names, and returns at most 6 schemas. Those join the required set outside the domain cap while the base slice shrinks by the same count, so the round's unreserved working set stays 40; `clampTurnToolSchemas` keeps the whole request inside the provider's 128 and **drops escalated guesses first** so a guess can never evict a mentioned/plan-required/core tool. Observable via `tools:escalated <names> (capability)` and the `| capability:<names>` suffix on `tools:exposed`. Contract: `test/aiCapabilityEscalation.test.ts` (asserts the premise — tool absent from both the domain slice and name-mention escalation — before asserting recovery).
  3. **Some editor areas had no tool at all.** A full audit of every top-level `Project` field, every `ProjectDatabaseRecords` collection and every `SystemRecords` field against the registry (`.omo/evidence/ai-editor-reach-20260827/coverage-audit.md`) found **32 authored-data surfaces the editor UI writes and no tool could touch** — the life-sim/economy half of `SystemRecords` was the largest hole. New typed facades: `upsert_craft_recipe`/`delete_craft_recipe`/`upsert_item_upgrade`/`set_sell_prices`/`upsert_tool_action`/`configure_life_economy` (`lifeEconomyTools.ts`); `upsert_fish_species`/`delete_fish_species`/`configure_fishing`/`configure_seasonal_forage`/`configure_museum`/`configure_collections` (`lifeCollectionTools.ts`); `upsert_farm_building_type`/`upsert_home_decoration_type`/`upsert_farm_animal_building`/`set_session_farm_state` (`farmSpatialTools.ts`); `configure_game_systems`/`set_project_genre` (`gameSystemToggleTools.ts` — genre on the EXISTING project, because `reset_project(genrePreset)` wipes it); `create_tileset`/`set_tileset_properties`/`upsert_autotile_group`/`delete_autotile_group`/`set_animation_strips`/`set_tile_grafts` (`tilesetAtlasTools.ts` — before this, no tool could create a tileset at all); `upsert_map_connection`/`delete_map_connection`/`upsert_village_document`/`delete_village_document`/`upsert_resource_profile`/`delete_resource_profile`/`upsert_character_profile`/`upsert_test_preset`/`delete_test_preset`/`manage_flag_slot` (`authoringMiscTools.ts`; `manage_flag_slot` is the first way to add a plain switch/variable slot or delete one with a reference check — `prune_unused` only blanked names). `delete_database_record`/`duplicate_database_record` now reach `monsterSpecies`/`crops`/`lifeSkills`/`farmAnimalSpecies`/`fishSpecies`/`farmBuildingTypes`/`homeDecorationTypes`, and `set_title_screen` reaches `backgroundLayers`/`particles`/`intro`. Every section in a `configure_*` facade is independent: passing one section must not clear its siblings. Contracts: `test/aiEditorReachParity.test.ts` (names + provider-compatible schemas + index/registry reachability for all of them) plus one behavioral test per facade file. **Sections deliberately left uncovered:** `session.placeables`, `assets.sprites`, `project.flags` — no editor UI writes them, so a tool there would be ahead of the editor.
  Runtime proof (not just unit tests): `test/e2e/ai-editor-reach.spec.ts` loads the real editor, imports the live modules in the page, and asserts the assembled prompt indexes every active tool and that the natural-language request escalates the tool the domain slice dropped. **Registration seam note:** the six facade modules were registered in `toolRegistry.ts` as empty arrays *before* implementation so parallel agents never had to edit the registry — that prevented git conflicts, but a broken intermediate module still breaks every sibling's test run through the shared import, so each module must stay compiling after every save.

- **AI 배치 툴은 통행 가능 칸에 자동 착지한다 (2026-08-27):** `place_battle_blocker`는 `inMapBounds` + `troopId` 만 검사해 몬스터를 벽 위에 그냥 세웠다. 이제 모든 이벤트 배치 툴은 `resolveEventPlacement`(`src/editor/tools/eventTools.ts`)를 지난다 — 캐릭터형(몬스터·추격자·NPC)과 밟아서 발동하는 트리거는 반경 3 자동 착지로 `isPassable` 칸을 강제하고 `위치 자동 조정: (a,b) → (c,d)` 경고와 `data.adjusted` 를 낸다. action 트리거 오브젝트(문·상자·간판)는 RM2K3 의미대로 벽 위를 허용하되, 인접 칸이 전부 막혔으면 착지시키거나 `*-impassable` `ToolError` 로 거부한다. 그래도 사면이 막힌 채 남은 이벤트는 `projectLint` 의 `event-unreachable` 경고가 잡는다. 실면 증거(배포 데모 맵 5개 × `runTool`): `npx vite-node scripts/prove-ai-placement-passability.mts`, 로그는 `.omo/evidence/ai-place-passable-20260827/`. 계약 테스트: `test/aiEventPlacementPassability.test.ts`, `test/projectLint.test.ts`.

- **사람은 입구에서 걸어 와 말을 걸 수 있는 칸에 선다 (2026-10-31):** 이세계 고딩 맵 VQA 에서 왕도 근위병 (57,25) 이 덤불 주머니 안 통행 칸에 서서 말을 걸 수 없었다(진행 막힘 위험). 착지 보정 `nearestPassableCell` 은 «5칸 미만 덩이»만 걸렀으므로 큰 고립 덩이·맵 끝 착지 칸 위에도 사람을 세웠다. 이제 `npcStandReach`(`src/editor/tools/npcStandReach.ts`)가 시작 위치·이 맵으로 오는 착지 칸에서 런타임 `canMove` BFS 를 돌려, **닿는 이웃(말 거는 앞칸)이 있는 칸**만 먼저 고른다(반경 10까지). 카운터 너머 1~2칸(`counterTiles`)도 앞칸으로 치고, 같은 맵 이동(`sameMapPassages`)·`changeTile` 로 여는 칸은 지나갈 수 있다고 본다(퍼즐 너머 관장을 입구 앞으로 끌어내지 않는다). 이벤트는 막힘으로 세지 않는다 — 줄 선 모험가까지 벽으로 보면 그 너머 여관 주인을 옮겼다. 입구가 없는 새 맵·월드맵은 판단 보류(예전 규칙). `resolveEventPlacement` 의 `kind:"character"`(트레이너·문지기·필드 적·센터 직원)는 요청 칸이 통행 칸이어도 말 걸 수 없으면 옮기고, `place_npc` 는 끝내 못 닿는 자리면 영어 경고(`cannot be reached on foot …`)를 단다. 실측: 바뀐 함수로 이세계 고딩 23명 중 말 못 거는 사람은 근위병·대본 감독관(퍼즐 문 너머 아님, 데모 콘텐츠 자리) 2명, 크로노벨 106명은 0명. 같은 요청 (57,25) 트레이너는 예전 (57,25) 그대로 → 지금 (55,26).
- **조사 지점은 물건 이름으로도 놓는다 (2026-11-11):** `place_examine_hotspots` 의 항목은 `at:{x,y}` 대신 `on:"물건 이름"` 을 받는다 — 이 맵의 타일 이름표에서 그 물건을 찾아 그 칸(덩이 맨 아랫줄 가운데)에 놓고, `on` 은 채워 보낸 `at:{0,0}` 보다 앞선다. 이벤트에 이름을 달고 결과 글에 놓은 칸을 적는다. 하나도 못 놓았으면 실패(`hotspot-none-placed`)다. 경위는 `openwiki/assistant-v2.md` 「조사 지점은 place_examine_hotspots」.
- **바닥에 놓인 물건은 `place_chest` 의 `look:"item"` (2026-11-11):** 상자 대신 아이템 아이콘(번들 한 장 그림)을 칸에 놓고, 조사하면 한 번 주고 그림·막음이 사라진다(둘째 쪽 투명·below). 돈만이거나 아이콘이 없으면 주머니 그림. 자리·물 판정·가구 조사 이벤트 대체는 상자와 같은 길이다. 경위는 `openwiki/assistant-v2.md` 「바닥에 놓인 물건은 place_chest 의 look:"item"」.
- **보물상자의 벽감 예외는 수면 허용이 아니다 (2026-09-05):** `place_chest`는 `assertChestDrySurface`로 요청 좌표와 자동 착지 결과를 검사한다. 현재 타일셋의 `tileMeta.role`/물 그룹으로 수면을 식별하고, 메타가 없는 기본 칩셋에만 기본 물 타일 번호를 적용한다. 다른 칩셋의 같은 번호를 물로 단정하지 않는다. 수면은 이웃 지면에서 조사 가능하거나 통행 설정을 열어도 `chest-on-water`로 거부하며, 오류는 지면·다리 좌표를 안내한다. O 상층 다리/발판은 지지면으로 허용하고 ★ 장식은 하층 물을 덮지 않는다. 기존 벽감 상자와 다른 action 이벤트의 접근 정책은 그대로다. 사전 `get_map_region` 호출 여부와 무관하게 검사한다. 회귀: `test/treasureChestPlacement.test.ts` — 숲 던전 (19,6) 물가 재현의 `runTool` 실패·무변경, 통행 가능한 물, 다리/★ 장식, 타일셋별 역할, 자동 착지 수면 거부.

- **배치 계약이 이제 정말 전수 적용된다 + 구조 게이트 (2026-08-30):** 위 2026-08-27 항목의 "이제 **모든** 이벤트 배치 툴은 `resolveEventPlacement`를 지난다"는 실측과 달랐다. 계약을 지나지 않고 `map.events` 에 직접 쓰던 경로가 7곳 남아 있었고, 그것이 "AI 가 물 위에 NPC 를 세운다"는 신고의 실제 원인이었다: `set_lighting_volume`/`set_scene_mood`(applyMode "event")가 area 전 칸에 playerTouch 이벤트를 무조건 생성, `author_story_arc`, 퀘스트 컴파일러 7개 생성 지점(대화 NPC·기버·드롭 전투·도달 마커·수집물·게이트), `copy_map_region`(withEvents)의 목적지 무검사 복제, 조사 퍼즐 4개 컴파일러(특히 push-switches **발판**은 playerTouch 라 물 위면 퍼즐이 풀리지 않는다), `give_starter_monsters`, 그리고 계약 자신의 파일에 있던 `ensureMapCheckpointEvent`(0,0 고정)·`script_cutscene`. 지금은 전부 계약을 지난다 — 캐릭터형·밟기형은 통행 가능 칸 강제, action 트리거는 인접 통행 가능 칸 필수.
  - **단일 대상 vs 영역/대량의 처리가 다르다.** 단일 대상은 기존대로 반경 3 자동 착지 + `위치 자동 조정` 경고, 실패 시 `*-impassable` ToolError. 영역/대량(조명 볼륨·분위기·퍼즐 발판·영역 복제)은 **전체를 실패시키지 않고** 통행 불가 칸을 건너뛰고 `통행 불가 칸 N개를 건너뛰었습니다: (x,y)...` 로 보고한다(죽은 이벤트를 만들지 않는 것이 목적이므로). `copy_map_region` 은 `data.eventsCopied`/`data.eventsSkipped` 로도 센다.
  - **auto 트리거는 throw 하지 않는다.** `ensureMapCheckpointEvent` 를 캐릭터형으로 걸었더니 좌상단 반경 3이 전부 막힌 맵(동굴·두꺼운 벽)에서 ToolError 가 `place_trap(respawnCheckpoint)`/`make_chase_scene(checkpointOnEntry)` **전체**를 죽였다 — auto 는 좌표와 무관하게 발동하므로 원래 (0,0) 배치는 기능 버그가 아니라 린트 경고였고, 고치려던 것보다 나쁜 회귀였다. `checkpointSpot` 은 착지 시도 → 실패 시 맵 전체 첫 통행 칸 → 그것도 없으면 (0,0) 이며 절대 throw 하지 않는다.
  - **지형 편집이 이벤트를 조용히 좌초시키지 않는다.** `mapHelpers.passabilityWarning` 은 칸 수만 세던 것에서 그 칸에 남은 이벤트 id·좌표(최대 5건 + "외 N건")를 함께 말하도록 바뀌었다. `paint_tiles` 로 NPC 위에 물을 칠하면 그 자리에서 알 수 있다.
  - **「오른쪽 위」는 화면 기준 좌표로 확정한다.** `src/ai/viewRelativeLocation.ts` — 가시 카메라 상자(`viewX/Y/W/H`)를 사분면으로 자르고, 턴 프롬프트와 암묵 명세와 마을 `forestAnchor`가 그 상자를 쓴다. 맵 전체 구석·강 반대편 숲 띠로 추측하지 않는다. Tests: `test/viewRelativeLocation.test.ts`.
  - **모델이 물을 먼저 본다.** `formatViewportContextBlock` 이 `pass:x,y` 머리 + 행마다 `#`(통행 불가)/`.` 한 글자 그리드를 붙인다(칸당 1자, 행당 1줄). 판정은 `isPassable` — `get_map_region` 의 `passable` 은 `passageMarkForTile(...) !== "x"` 라서 합성 레이어를 무시하는 **다른 출처**다. 함정: `project` 인자가 optional 이라 호출부가 안 넘기면 그리드가 조용히 사라진다. 실측으로 `contextBuilder.ts`·`assistantSession.ts` 두 호출부가 안 넘겨서 기능이 죽어 있었고, 단위 테스트는 인자를 직접 넘기므로 그 누락을 못 봤다. 회귀: `test/aiMapContextPassabilityWiring.test.ts` 가 `buildSystemPrompt` 와 세션 턴 블록 **양쪽**을 고정한다.
  - **회귀를 막는 건 게이트다.** `test/aiEventPlacementSurfaceGate.test.ts` 가 TypeScript 컴파일러 API 로 `src/editor/tools/**`·`src/project/quest/**` 를 AST 스캔해 `.events.push`/`events = [...]`/`events[i] =`, 별칭 push(`const queue = map.events` 와 구조 분해 `const { events: queue } = map` 둘 다), 그리고 래퍼 `upsertEventIntoMap(...)` 호출을 찾고, 같은 함수(중첩 콜백 포함) 또는 그 함수가 부르는 같은 파일 헬퍼에 계약 호출이 없으면 file:line 을 지목하며 실패한다. 허용목록 키는 `file#function` 이라 줄이 이동해도 살아남고, 항목마다 한국어 이유가 필수이며 쓰이지 않는 예외는 stale 로 실패한다. 주석·문자열에 계약 이름만 적어두는 위장은 통과하지 못한다. 변이 증명: `actionTools.ts` 에 무검사 push 를 넣으면 `actionTools.ts:268 (zzProbeUnguardedInsertion, events.push)` 로 RED.
  - 계약 테스트: `test/aiEventPlacementPassability.test.ts`(기존 11건) + 신규 `aiPlacementLighting`·`aiPlacementStoryArc`·`aiPlacementQuestCompiler`·`aiPlacementCopyRegion`·`aiPlacementInvestigationPuzzles`·`aiPlacementStarterMonsters`·`aiPlacementCutsceneCheckpoint`·`aiMapContextPassability`·`aiMapContextPassabilityWiring`·`aiEventPlacementSurfaceGate`.

- **Authored-data capability parity (2026-08-26):** remaining Database/resource/map mutations that the editor already persisted but the assistant could not name now have typed facades: `upsert_life_skill`, `upsert_life_system` (daily weather + farm animal species), `upsert_battle_animation`, `upsert_resource` / `delete_resource`, `register_structure_kit`, and `shift_map`. `get_database_records` accepts `include:"full"` and lists `lifeSkills` / `farmAnimalSpecies` / `crops`. Intent keywords `생활`/`레시피`/`가축`/`날씨` activate `database`; `포획`/`몬스터 시스템` activate `system`; `사냥터` activates `map`. Pins keep the new write tools inside the 40-tool cap. `delete_resource` is destructive. Isolated event-command assist and tileset vision remain specialized generators; authored mutations they need now exist on the shared registry. Contract: `test/aiEditorCapabilityParity.test.ts`.

- **Pi-path tool escalation (2026-09-13):** the Pi runtime now mounts tools mid-run instead of front-loading the whole registry. `runPiAgent` keeps `state.tools` as a live array (the core loop rebuilds each turn's request from it, so in-place `push` is next turn's declaration — `setTools` array replacement never reaches a running context). Two escalation paths share one resolver, `resolvePiToolShape` (`src/ai/piAgent/toolAdapter.ts`), which honors the run's hard boundaries (`readOnly` → read-mode only; `toolNames` → the role's list): (1) a successful `find_tools` result's `data.matches[].name` are harvested and pushed — declared from the next turn; (2) `resolveFallbackTool` rescues a direct call to an unexposed-but-registered name and also declares it. The original 16-tool declaration cap was removed on 2026-09-19; see Hybrid native tool exposure for initial candidates and empty-search recovery. `antigravityToolEnumPayload` re-walks the live tool list per request so late-escalated integer-enum tools still get the numeric-enum wire workaround, while capture-time validation still fails fast on a malformed initial set. Read-only escalation is impossible: a readOnly run's `find_tools` may *find* write tools but the resolver refuses to make their shapes. **Since 2026-10-05 the run filters what `find_tools` returns** (`findToolsCallable` → `scopeFindToolsResult`): names outside the run boundary leave `data.matches` and appear once in the summary as 「범위 밖」. Before, a team builder found `set_map_properties`, called it and burned turns on 「Tool … not found」. Discovery/fallback shapes now also receive `modernTilesetPolicy` (they used to skip it). Contract: `test/piFindToolsScope.test.ts`. Contracts: `test/piAgentToolEscalation.bun.test.ts` (real Agent loop with a scripted `streamFn` — harvest declares next turn, fallback rescues, readOnly boundary holds on both paths), `test/piAgentToolAdapter.test.ts` (resolver/harvest units), `test/aiChatPanelComposerMode.test.ts` (intent→`toolDomains` seeding).

- **Editor-wide tool discovery and authored-data facades (2026-08-25; hybrid exposure updated 2026-09-19):** the normal `AssistantSession` request starts with a small control plane plus intent/plan/read-contract and natural-language candidates. `find_tools` searches the complete active registry by name/description/domain and returns up to six strict schemas; the session remembers discovered names for the current user turn and recomputes schemas on every LLM round. A successful empty search or neutral intent fallback restores the full native catalog on the next round — **only when it fits the model's window** (2026-10-02). The full catalog measured about 189,000 tokens. With the 16,384 reserve that exceeds claude/glm (200,000) and unknown (128,000) windows, so the fallback turn died at request assembly. `buildSessionRegistryTools({ contextWindow })` now keeps the scoped core + discovery set when `fullCatalogFitsWindow` fails (it leaves about 13,000 tokens for conversation). `AssistantSession` passes `resolveContextWindow(config.model)`. The Pi path passes the deep model's window through `classifyPlainPiTurn({ contextWindow })`. The ratchet in `test/aiToolCatalogBudget.test.ts` now measures that real fallback payload. `find_tools` ranking: among tools whose description contains the whole query, a hit in the first sentence (what the tool is) and an earlier hit rank first. Before, all such tools tied at 60 and were cut at six in registry order, so searching 「엔딩」 returned cutscene tools and dropped `define_ending`. Discovery never bypasses registry mode, schema validation, approval classification, or deprecated-tool filtering. Canonical editor-wide mutations include `duplicate_map`, `manage_map_tree`, expanded `set_map_properties`, `duplicate_database_record`, destructive `delete_database_record`, `upsert_database_utility` for elements/terrains/battle commands, and `set_project_settings` for project identity, terms, resolution, system resources, initial party, and battle defaults. Keep broad editor concepts behind typed facades rather than adding one tool per form control. Contracts: `test/aiToolExposureHybrid.test.ts` and the existing editor reach/safety suites.

- **Canvas AI workbench (2026-08-25):** the expert canvas toolbar now exposes four real quick actions through `src/editor/panels/canvasAiWorkbench.ts`: `만들기` arms the existing deterministic build palette and selection tool, `다듬기` sends the current tile selection through the bounded `openRegionTaskModal` preview/apply flow with a constrained polish prompt, `검사` opens `canvasInspectionPanel.ts` over deterministic `projectLint` results with camera focus and bounded AI-repair handoff, and `AI 요청` opens the same region-task composer for the current selection or whole map. The toolbar wiring lives in `editorZoomToolbar.ts`; browser proof is `test/e2e/canvas-ai-workbench.spec.ts`.

- **Antigravity integer enums (2026-09-07):** keep local `type:"integer", enum:[1,2,3]` and sparse `[4,8]` numeric. Google CCA's legacy `parameters` protobuf encodes enum members as strings, not tool arguments. `scripts/lib/ohMyPiToolEnums.ts` retains source paths/membership and runs through `ohMyPiPiAiRuntime.ts`'s SDK **post-normalization `onPayload`** hook: Claude's numeric members are encoded; Gemini's stripped members are restored exactly. Only a fresh legacy payload copy changes. Unsupported numeric enums, lost fields, changed types or incompatible membership fail HTTP400 before fetch; Codex and `parametersJsonSchema` are not encoded. Never fix this by deleting constraints or stringifying local schemas/arguments. Regression: `ohMyPiNumericEnum.bun.test.ts` (full captured 48 tools and live corpus), `ohMyPiToolEnums.bun.test.ts` (real normalization/fail-closed seams), `ohMyPiNumericEnumLocal.test.ts` (shipped normalization and actual house/interior parsers). Earlier browser-aborted planner calls remain a separate unresolved observation, not a reason to change deadlines.

- **Tool JSON schemas must be strict-provider compatible (2026-08-14 실측):** array-typed tool params MUST carry `items`, and union-typed items must not use bare `oneOf` without a `type` — Gemini-backed gateways reject the whole request with 400 `upstream_request_rejected ... properties[yard].items: missing field`, killing every chat turn while OpenAI-style backends accept the same payload. Two such bugs shipped (`build_house_lots` yard items as `oneOf`, `author_house` yard array with no `items`); both fixed in `src/editor/tools/houseLotTools.ts` / `src/editor/tools/authorHouseToolDef.ts`. When adding tool params, run a catalog audit: every `{type:"array"}` node must have `items`, and validate the full exposed tool list through the real gateway (one gateway capped `tools` at 128; session exposure cap 40 stays within it).

- **객체 타입 파라미터는 `properties` 를 반드시 선언한다 (2026-08-23 실측):** `{ type: "object" }` 만 적고 실제 필드를 `description` 문자열에만 써 두면 400 은 안 나지만 strict function-calling 경로에서 모델이 그 객체의 필드를 **표현할 방법이 없어 `{}` 만 보낸다.** 실측 턴: `set_work_plan` 이 `layers:[{}]` 8회, `set_build_spec` 이 `assets:[{}]` 10회 연속 → 계획 폐기 → 스펙 게이트가 `fill_region`/`place_npc` 까지 차단 → 31콜 중 21콜 실패. 배열 길이만 1,2,3,6,5 로 바뀌고 내용은 늘 비어 있었다는 게 모델이 아니라 스키마가 벽이라는 증거다. 카탈로그 전역 109개 노드를 고쳤고(재사용 조각은 `src/editor/tools/schemaShapes.ts`: `COORD_SCHEMA`/`RECT_SCHEMA`/`COMMAND_SCHEMA`/`SIMPLE_PAGE_SCHEMA`/`CUTSCENE_BEAT_SCHEMA`/`CONDITION_SCHEMA`/`LIGHT_SOURCE_SCHEMA`/`VILLAGE_*_PLAN_SCHEMA`), 감사는 `test/toolSchemaProviderCompat.test.ts` 가 고정한다. 유니온 shape 은 `oneOf` 금지 → **키 합집합을 전부 선택 필드로**. 진짜 동적 키 맵(`elementRates`, `priceBySeason`, `inventory` 등)만 `additionalProperties: true` 로 명시 면제. 커맨드 `kind` 는 자유 문자열로 두지 말고 `COMMAND_KINDS`/`CONDITION_KINDS` enum 을 노출한다(자유 문자열이면 모델이 없는 kind 를 만들어 보낸다).
- **enum 에 빈 문자열을 넣지 않는다 (2026-10-05 실측):** `set_project_settings.fonts` 가 "기본값으로 되돌리기" 를 `enum:["", ...]` 로 열거했더니 CCA(Gemini) 가 `function_declarations[N].parameters...enum[0]: cannot be empty` 로 **요청 전체를 400** 으로 거부했다. 이 도구는 `system` 도메인이라 시공 담당 목록에만 실려, 팀장·검수는 멀쩡하고 시공만 매번 「3턴/0툴콜」로 죽어 "조수가 맵을 안 만든다" 로 보였다(글꼴 도구 자체 수정은 위 `set_project_settings.fonts` 문단). 빈 문자열·빈 `enum:[]`·중복 멤버는 카탈로그 전체에서 금지 — 계약은 `test/toolSchemaProviderCompat.test.ts` 의 `walkEnums`(additionalProperties 안까지). 전송 직전 방어 `stripEmptyEnumMembers`(`scripts/lib/ohMyPiToolEnums.ts`, antigravity onPayload)가 새어 나간 빈 멤버를 빼서 조수 전체가 멈추지는 않게 하지만, 이것은 계약이 아니라 안전망이다. 원 요청은 `~/.omp/logs/http-400-requests/` 에 남는다.
- **NPC command contract / repair (2026-09-06):** `COMMAND_SCHEMA.kind` exposes only `COMMAND_KINDS`; `CONDITION_SCHEMA.kind` exposes only `CONDITION_KINDS`. `item` and `selfSwitch` are page conditions, not executable commands. Item grants use `{kind:"changeItem",itemId,op:"+=",amount}`; switch writes use `setSelfSwitch` or `setSwitch`. Command `op` is declared explicitly. Command/condition `value` fields are declared without a single-type restriction so boolean, numeric, and supported variable operands are not falsely advertised as strings. This uses no `oneOf`, `anyOf`, or array-valued provider `type`; `jsonSchema.matchesType` treats an omitted type as unconstrained, while the existing command/condition shape validators remain responsible for variant validity. Existing internal type-array consumers remain supported. Rejected `item`/`changeItems`/`gainItem` commands return an `invalid-args` issue containing a standalone `repair: <JSON>` line with `{path,example}`. The example uses canonical `changeItem`, preserves a supplied string item ID and finite numeric amount (otherwise lookup placeholder / amount 1), and is guidance only: none of these names becomes an alias. Read the full issue message, not the 200-character summary. Replace only the command at `path` and use an ID obtained from `get_database_records`; do not remove the grant to make the call succeed. `test/npcCommandContract.test.ts` parses the repair JSON, checks schema/compiler/shape acceptance, and retries through the real `place_npc` runner. Evidence: `.omo/evidence/assistant-tool-reliability/schema`. Live Gemini acceptance is not established by the local provider-compatibility audit.
  - Audit NPC repairs (entries 170/174/196): the real runner keeps missing `pages` invalid. Only an otherwise recognized `place_npc` call with a sole nonempty `dialogue.text` receives `{path:"pages",example:[{lines:[originalText]}]}`; the hint distinguishes dialogue NPCs from object gimmicks. The optional `ToolDefinition.invalidArgsRepair` callback supplies input-specific schema-error guidance without running or mutating the project. Missing-kind `{commandId,fields:{lines}}` for Show Text (`m2-001-show-text`, or the audited invalid `m2-101-show-text`) remains rejected and suggests native `{kind:"text",body:lines.join("\n")}`. This is not an M2 ID alias, and no other ID or extra/conflicting field is guessed away. Sole `{selfSwitch:"A"}` condition shorthand receives canonical `{kind:"selfSwitch",key:"A",value:true}`; explicit boolean false/true is retained (the same omitted-value default as `make_villager.dialogue.when`). Singleton corrections target the actual `pages[i].conditions` field with an array; array corrections target only `pages[i].conditions[j]`, preserving siblings. Extra or malformed conditions get no lossy repair, including `kind:"none"` with additional fields (only bare `{kind:"none"}` still normalizes away). Apply the parsed `example` at `path`, retain other pages and dialogue, and retry through the runner. No story text is invented and canonical pages/condition arrays are unchanged. Focused contract: `test/npcAuditRepair.test.ts`; RED/GREEN and correction evidence: `.omo/evidence/assistant-audit-pr/npc/`.
- **`kind` 로 허용 키가 갈리는 툴은 스키마가 아니라 파서에서 정규화한다.** `oneOf` 를 못 쓰므로 모델은 두 모드 키를 섞어 보낸다 — 실측: `author_house` 에 `kind:"lots"` + 최상위 `kitId/wings` 를 한 턴에 33회 연속 전송. 에러 문구에 허용 키 전체를 실어도(`rejectUnknownKeys` 개선) 같은 턴에서 교정되지 않았다. `parseAuthorHouseRequest` 의 `normalizeRequestShape` 가 shape 로 모드를 추론하고 단일 모드 키를 `houses[0]` 로 접는다 — 같은 파일의 wings 클램프·`windows:true` 보정과 동일 방침. 실측 결과 33회 실패 → 성공 1회.
- **동료 저작 전용 툴 (`src/editor/tools/companionTools.ts`).** `add_companion` 은 `target.eventId` 면 그 이벤트의 **게임 시작 상태에서 말을 걸면 도는 페이지**(`pageAtStart` — 2026-11-11 전에는 마지막 페이지였고, 조건이 안 맞는 페이지에 박혀 안 돌았다)에 `addFollower` 를 붙이고(`joinParty:true` 면 `changeParty add` + 합류 뒤 떠나는 마지막 페이지, `who` 를 비우면 그 NPC 로 배우를 만든다), `target.mapId/x/y` 면 이벤트를 만든다(`trigger:"talk"` = 말 걸어 합류 + `setSelfSwitch A` 로 사라짐, `"autorun"` = `{kind:"auto"}` + 스위치 가드로 1회). `who` 는 `{actorId}` / `{query}` / `{textureKey, characterIndex}` 이고 그래픽은 항상 `charsetFollowerGraphic` 을 거친다. `configure_companion_rules` 는 `system.companions`(대형·간격·인원 상한·초과 정책·맵 이동 시 해제)를 쓰며 `domains: ["system"]` 로 선언해 event 도메인 자리를 잡아먹지 않는다. 동료는 DB 레코드가 아니라 세션 상태이므로 `DB_TOOLS`/database 도메인에는 넣지 않는다. 노출 경로 확보를 위해 `assistantToolMode` event 의도 키워드에 `동료/동행/펫/따라오/따라다니/companion/follower/pet` 을 추가했다 — 키워드가 없으면 40툴 트림에서 잘려 모델이 "그 기능이 없다"고 오보한다.
- **노출되지 않은 툴은 모델에게 "없는 기능"이다 (2026-08-23 실측).** "상성표/엔딩 조건" 요청에서 `set_type_chart`·`define_ending`·`get_database_records`·`script_cutscene` 가 도메인 스코핑·40툴 상한에 밀려 노출되지 않았고, 모델은 사용자에게 **"그 기능이 없습니다"** 라고 보고하며 작업 3건을 skip 했다. 툴콜 실패보다 나쁘다 — 사용자가 제품 한계로 오해한다. 수정: 참조 id 조회(`get_database_records`)를 `CORE_TOOL_NAMES` 로 승격(모든 쓰기의 전제), 의도 키워드에 `상성/상성표/속성`(battle+database) · `엔딩/ending/결말`(event+quest) · `컷신/cutscene/연출/선택지`(event) 추가, `PINNED_TOOLS_BY_DOMAIN` 에 `set_type_chart`/`define_ending`/`list_endings`/`script_cutscene(_preset)` 핀. **핀은 `tool.domains` 기준이다** — 엔딩 툴은 `withDomain(ENDING_TOOLS,"event")` 이므로 quest 에 핀해도 효과가 없다. 회귀 고정: `test/aiEndingToolExposure.test.ts`. 매 턴 노출 목록은 `tools:exposed <n> — <names>` 감사 라인으로 확인한다.
- **도메인 핀 맵에는 같은 키를 두 번 선언하지 않는다 (2026-08-24 실측).** `new Map([...])` 의 `system` 항목이 앞에서 `reset_project`/`configure_time_system`, 뒤에서 `evaluate_game_quality` 로 두 번 선언되어 뒤 항목이 앞 세트를 통째로 덮었다. 단일 도메인 요청에서는 우연히 시간 툴이 40개 안에 들지만, 길+NPC+상자+시간 복합 턴에서는 밀려 모델이 "시간 시스템 활성화 기능이 없다"고 오보했다. 시스템 핀은 한 `Set` 에 세 툴을 함께 둔다. 회귀 고정: `test/toolDomainScoping.test.ts`의 복합 요청 노출 계약.
- **플래너 응답이 잘리면 무관한 폴백 템플릿으로 갈아탄다 (2026-08-23 실측).** 6개 산출물 요청에서 플래너 JSON 이 출력 한도로 끊겨 `parseOrchestratorDecision` 이 `null` 을 돌려주자, 세션이 `buildDefaultWorkPlan` 의 장르 템플릿(moon-cutscene 1항목)으로 대체했고 모델이 "던전·적·물약·상성표·선택지는 추가되지 않았습니다"라고 말하면서도 턴은 성공으로 끝났다. 수정: 파서가 실패 **사유**를 반환하고(`OrchestratorParseResult`), 잘린 JSON 은 괄호를 닫아 도착한 layer 만이라도 복구하며, 폴백 진입 시 사용자에게 상태 메시지로 알린다. 플래너 프롬프트에 간결성(goal/instruction ≤200자)과 "모든 산출물은 항목으로 표현" 규칙을 넣었다.
- **완료 게이트는 읽기 툴도 세고, 없는 툴은 successTools 에서 버린다.** `successTools:["get_map_region"]`(읽기) 이나 `["configure_element_table"]`(존재하지 않음) 같은 항목은 쓰기만 세던 게이트에서 **영구 미완료**가 되어 skip 밖에 답이 없었다. `turnSuccessfulTools`(읽기 포함)로 판정하고, `sanitizeToolNames` 가 레지스트리에 없는 이름을 제거한다. `get_work_plan` 은 계획이 없어도 `ok:true`("활성 WorkPlan 없음") — 정상 상태를 실패로 세지 않는다.
- **거부 메시지는 유효값을 실어야 한다.** `speciesId does not exist.` / `elementRates key does not exist` / `알 수 없는 trigger.` 처럼 무엇이 유효한지 알려주지 않으면 모델이 같은 인자를 반복 전송하거나 "기능이 없다"며 포기한다. 이제 유효 id 표본(최대 12개)·허용 trigger 목록·허용 키 목록을 함께 반환한다(`references.ts` `knownIdsHint`, `shapeReferenceFields.ts` `TRIGGER_KINDS`, `boundary.ts` `rejectUnknownKeys`). `define_ending` 은 없는 스위치/변수를 거부하지 않고 `ensureNamed*` 로 만든다(엔딩 조건은 "앞으로 켜질" 플래그를 가리키므로 존재 검사가 순서 교착을 만든다).
- **린트·커밋 경로는 불완전한 저작 데이터에서 throw 하면 안 된다.** 모델이 이벤트 레벨 trigger 만 주고 페이지에는 `conditions/commands` 만 담아 `upsert_event` 를 호출하면 `projectLint` 의 `isSteppableTouch` 가 `page.trigger.kind` 를 읽다 TypeError → 커밋이 "후처리 실패: Cannot read properties of undefined" 로 끝나 원인이 가려졌다(3회 재전송). `fillRequiredPageFields` 가 `id/name/conditions/graphic/trigger/priority/movement` 를 보완하고(경고 표시), 린트 헬퍼는 `trigger?: undefined` 를 허용한다. 회귀 고정: `test/eventPageRequiredFields.test.ts`.
- **기존 이벤트 저수준 수정은 top-level patch 계약이다 (2026-08-24 실측).** `upsert_event` 가 입력 객체로 기존 레코드를 통째로 교체하면 스케줄을 붙이는 후속 턴이 NPC의 `pages`/그래픽/`characterId` 를 지우고, `place_chest` 뒤의 위치 보정이 50G 보상과 셀프스위치 페이지를 지울 수 있다. 기존 id에는 입력에 실제 포함한 최상위 키만 덮고 생략한 좌표·트리거·커맨드·페이지·인물 키는 보존한다. 새 id일 때만 `x/y` 가 필수다. `make_villager` 는 같은 맵의 정확한 event id 또는 `characterId` 를 우선 재사용하며, 스케줄-only 재호출은 기존 위치와 대사 페이지를 보존한다. 스케줄만 바꿀 때는 여전히 `set_npc_schedule` 이 우선 경로다. 회귀 고정: `test/toolsMapManagement.test.ts`, `test/stardewAuthoringTools.test.ts`.
- **부분 수용이 전체 거부보다 낫다 (2026-08-23 실측).** `elementRates:{fire:"C",water:"A",grass:"D"}` 에서 `grass` 만 DB 속성이 아니었는데 커밋 전체가 거부되고, 모델의 재시도는 `elementRates` 를 아예 빼버려 "불에 강하고 물에 약한" 의도가 조용히 사라졌다(전 속성 기본 C). `dropUnknownElementRates`(dbTools)가 무효 키만 버리고 유효 등급은 살린 뒤 사용 가능한 속성 id 와 함께 경고한다 — `fill_region` 이 보호 셀만 건너뛰는 방침과 같다. 회귀: `test/elementRatesPartialAccept.test.ts`. **`enemy.elementRates`(= `database.elements` id)와 `set_type_chart.types`(= `monsterSpecies.types`)는 다른 네임스페이스다** — 모델이 자주 혼동하므로 툴 description 에 명시했다.
- **실내 방 세션이 시작 맵을 교체하면 시작 좌표가 벽이 된다 (2026-08-23 실측).** `createEmptyRoomMap` 이 전면 VOID 였기 때문에 `start_interior_room_session` 직후 커밋이 `시작 위치가 통행 불가 타일입니다: (10, 8)` 로 거부됐고, 원인이 자기 인자가 아닌 줄 모르는 모델이 좌표만 바꿔 4회 재시도했다. 이제 계획된 바닥 footprint(rooms/wings)를 기본 바닥 타일로 선칠하고(바닥 레이어가 뒤에서 정식 재칠 — 최종 결과 불변), `reconcilePlayerStart`(roomHarness/engine)가 시작 좌표를 방 안 통행 가능 칸으로 옮기며 경고한다. 시작이 곧 실내인 게임(침실에서 깨어나기)을 막지 않기 위해 거부가 아니라 보정을 택했다.
- **`upsert_enemy` 는 이 호출이 새로 가리키는 참조를 먼저 검사하고, 커밋 거부 요약은 첫 사유를 싣는다 (2026-09-03).** DB AI 바 턴 실측: 모델이 조회 없이 `actions[].skillId: "skill_0001"` · `rewards.dropItemId: "item_0001"` 자리표시 id 를 넣자 일반 무결성 게이트(`commitChangeset` → reference-validation)가 쓰기 전체를 `'upsert_enemy' 커밋 거부(무결성 오류)` **한 줄로** 반려했다 — 함께 보낸 스탯·보상까지 버려지고 사유는 `issues` 에만 있어 모델·사용자 모두 이유를 못 봤다. 수정 둘: (1) `rejectUnknownEnemyReferences`(`dbTools.ts`)가 `skillIds`/`actions[].skillId`/`rewards.dropItemId`/`actions[].switch*AfterAction.switchId` 중 **이 호출의 args 가 넘긴 것만** 검사해 `enemy-reference-not-found` 로 위반 목록(먼저) + 허용 예시 5개 + `get_database_records` 안내(뒤)를 돌려준다(`upsert_troop` enemyIds · `define_monster_species` skillId 와 같은 패턴). 기존 레코드의 선재 깨진 참조는 보지 않는다 — 커밋 게이트가 기준선으로 용인하는 오류라 스탯 한 줄 고치기를 막으면 안 된다. (2) `toolRunner.commitRejectionSummary` 가 `'<tool>' 커밋 거부(무결성 오류) — <첫 위반 메시지> (+N건)` 을 만든다(접두어 유지 — 기존 `toContain("커밋 거부")` 계약). `activityLog.deriveAiActivityDiagnostics` 는 요약에 이미 든 이슈를 다시 붙이지 않는다. 회귀 고정: `test/dbToolsIntegrity.test.ts`(세 참조 거부·선재 오류 무시·정상 참조 통과·일반 게이트 요약).
- **NPC·몬스터는 이미지 없이 생산되지 않는다 (2026-08-30).** 모델은 `upsert_enemy` / `define_monster_species` 에서 `monsterResourceId` 를 상습적으로 생략했고, 통과된 레코드는 전투에서 `skinEnemySpriteUrl()` 공용 스프라이트로 대체되어 **모든 적이 같은 모습**이 됐다(`src/player/battleFieldDom.ts:547`). 원인은 둘이다: (1) 생략이 그대로 통과했고, (2) 리소스 id 는 전부 영어 어간이어서 `searchResources("monster","슬라임")` 가 0건 — 한국어로 넣으면 `invalid-args` 로 튕기니 모델은 필드를 아예 부치지 않는 것을 학습한다. 수정: `src/assets/monsterResourceSemantics.ts` 가 한국어 ↔ 어간 색인(종류·속성·재질·역할)을 들고 `monsterCandidates()` 태그에 주입되어 "해골 궁수" → `generated-enemy-skeleton-archer` 로 해석되고, `assignMonsterResourceId`(`src/editor/tools/monsterGraphicAssignment.ts`)가 생략 시 **정규화한 정확한 정체성 또는 모든 검색 낱말이 라벨/태그에 정확히 일치하는 경우에만** 이름으로 붙이고 경고한다. **2026-09-06: 해시 폴백을 제거했다.** `enemy_leaf_fox` / `풀잎여우`가 검색 0건 뒤 해골로 저장되던 결함이다. 부분 문자열·일부 낱말·`*`/`all`/`전체`·일반 카테고리만으로는 자동 지정하지 않는다. 넓은 `searchResources`는 조회용으로 유지한다. 세 쓰기 경로는 공용 `ensureMonsterGraphic`을 거쳐, 확실한 외형이 없으면 `monster-graphic-required`로 원자적으로 거부하고 `list_resources(kind:"monster", query:"*")` 조회 후 명시 ID를 넣도록 안내한다. 명시한 미등록 값/불확실한 검색어는 `invalid-args`이며, 확실한 검색어는 계속 해석한다. 등록된 명시 ID·기존 ID는 덮지 않고, `transparent:true`는 이미지 생략을 허용한다. 종족 `graphic` 부분 변경은 기존 ID와 투명 상태를 보존한다. `make_action_enemy`는 선택 `monsterResourceId`/`transparent` 인자를 받아 오류에서 복구할 수 있고 기존 적 수정에도 같은 검사를 적용한다. 회귀: `test/monsterGraphicReliability.test.ts`의 실제 `runTool` 생성·수정·거부 후 무변경 계약. 이 보장은 `make_action_enemy` 생성 경로에도 적용되어 이후 `make_hunting_ground` 필드 스폰이 같은 몬스터 외형을 쓰며, `place_battle_blocker` / `make_chase_scene` 는 그래픽 생략 시 `query:"monster"` charset 과 경고를 낸다. `add_companion` 의 actor 경로는 액터 `characterResourceId` 를 `charsetFollowerGraphic` 으로 해석하고, 값이 없으면 NPC 페이지와 같은 `resolveGraphicQuery("villager")` 주민 charset으로 폴백하므로 인간 동료가 몬스터 열차 charset으로 보이지 않는다. 같은 이유로 `upsert_event` 는 **대화가 있는 `action` 페이지가 그래픽 없이** 잡힐 때 먼저 그래픽이 있는 sibling page의 charset을 재사용하고, sibling이 없을 때만 주민 charset을 붙인다 — 셀프스위치 전환으로 NPC 정체성이 바뀌지 않는다. 말을 걸어야 하는데 안 보이는 이벤트는 플레이어가 찾을 수 없으므로 의도된 저작이 아니다. `priority:"below"`인 바닥 조사 마커는 보완하지 않으며, 투명 이벤트의 명시 경로는 `graphic:{transparent:true}` 이고 `auto`/`parallel` 컷신 이벤트도 그대로 둔다. 회귀 고정: `test/aiGraphicAutofill.test.ts`.
- **적대적 인자 스윕은 상시 게이트다.** `test/toolHostileArgs.test.ts` 가 전 쓰기 툴(100+)에 `empty`/`nulls`/`wrongTypes`/`deepHoles` 4종 인자를 먹이고, **거부는 허용하되 크래시·`후처리 실패`·`Cannot read properties` 는 금지**한다. 계약은 성공이 아니라 읽을 수 있는 실패다 — 모델이 고칠 수 없는 메시지는 그 자체로 버그다.

- **Soft-confirm (목록 확인) replaces hard unapproved-vocabulary blocks for construction.** `resolveVocabForBuild` in `src/project/tileVocabulary.ts` returns `approved | soft | missing`. Existing groups/tiles soft-allow and paint the map with `data.vocabSoftConfirm`; only missing ids hard-fail. Soft construction proposals set `requiresApproval` and show **cropped** map before/after thumbs (change bbox) plus 상세 재료·배치를 확인할 수 있는 UI; accept (`그대로 적용`) runs `applyVocabSoftConfirmApprovals` so `origin:user` is marked only on explicit accept (autoApprove still blocked). Card-level material warnings skip the second `confirmRuleApproval` modal. `place_props` identical args are deduped once per turn (`writeDedupeKey`). Login modal z-index stays below the proposal modal; proposal open forces guest identity if needed. Region AI (`runRegionTask`) shows no chat proposal card, but its default apply gate is `"approval"` (`runRegionTask.ts:831`) — the change lands only through the `pendingRegionApply` review modal (approve/discard); it auto-applies only via the legacy `gate:"immediate"` path (:850). Region runs also cap the session at `REGION_TASK_MAX_TOOL_CALLS = 24` tool calls (`runRegionTask.ts:50,:222`), and still mark soft vocab on apply and seed harness groups.
- AI activity/conversation persistence is not best-effort when LegacyDb is configured. Missing dedicated tables must surface `LegacyDbMigrationRequiredError`; apply and verify schema with `npm run db:migrate` / `npm run db:verify-ai`. Historical `ai_analysis_runs` fallback rows remain readable, but new activity logs only write `ai_activity_logs`, and remote log diagnostics are always scoped to the configured project id.
- Tile v3 includes `fill_region` in `src/editor/tools/v3/constructionTools.ts` for water/floor/ground surface fills with autotile or animated-terrain groups (soft-confirm when not yet origin:user). Use `fill_region` for lakes, rivers, floors, and terrain areas; keep `place_props` for scattered objects such as trees, rocks, and flowers. `build_wall` requires a supported expandable pattern with defined parts; fixed fence props without that pattern use `place_props`, not `build_wall` or `fill_region`. `fill_region` and `tile_erase` skip only protected start/transfer-destination cells that would become impassable and return a warning for the skipped coordinates instead of rejecting the whole edit.
- **Erase restoration ground (2026-09-07):** `tile_erase(kind:"all")` ranks only observed compatible lower ground, outside the rectangle first and inside second (row-major ties). Tileset role/group semantics, authored tile-role and layer overrides, metadata passage, and runtime passability must agree; floor/terrain/ground/path can qualify, not walls, roofs, props, water, upper homes, or blocked tiles. An explicit authored ground role can supersede inherited group vocabulary, but cannot bypass runtime layer/passage or completed-house protection. No candidate means `erase-ground-unresolved` before either layer changes, not a grass fallback or a fabricated atlas tile. Inspect the selected tileset and explicitly paint a valid ground surface before retrying. `layer:"upper"` needs no ground and reports `groundTile:null`; start/transfer support and transaction ownership guards still apply. `kind:"market"` retains its separate selective demolition contract. Regressions: `test/tileEraseGround.test.ts` (fresh 12x10 border, captured wall distribution, real crate placement on town222/240 and interior72, authored rules, atomic failure, ownership), plus `test/constructionToolsV3.test.ts` (upper-support passage protection and market behavior).
- Live MCP bridge for external agents: `src/editor/aiAssistantBridge.ts` registers from `aiChatPanel` and long-polls `http://127.0.0.1:17831` (see `npm run mcp:assistant` / `scripts/oprn-assistant-mcp.mjs`). Same chat session as the UI; tools are `assistant_send` / `status` / `audit` / `harness` / `abort`. Dev auto-connects; `?aiBridge=0` disables. `agy mcp add oprn-assistant node scripts/oprn-assistant-mcp.mjs` registers the bridge in AGY. AGY 1.1.x uses newline-delimited stdio JSON-RPC while older repo clients use `Content-Length`; `scripts/lib/mcpStdioFraming.mjs` detects the first inbound frame and replies in the same format. Keep both paths covered by `test/mcpStdioFraming.node.test.mjs`; a mere `agy mcp list` is not a health check—verify `assistant_ping` and `assistant_status` against an open editor.
- **상점 저작은 모든 활성 페이지에서 런타임이 열려야 한다 (2026-08-24 실측):** 런타임 `resolveEventPage`는 조건이 맞는 마지막 페이지를 선택한다. `make_villager`가 첫 페이지에만 `shop`을 넣고 뒤의 무조건 대사 페이지를 남기면 DB에는 상점 명령이 있어도 플레이에서는 상점이 열리지 않는다. `make_villager`와 `set_shop_stock`은 이제 이벤트의 모든 페이지에 동일 재고의 `shop` 명령을 추가/갱신한다. `runSceneTest(... expect.shopStock)`로 활성 페이지를 검증한다. **2026-11-11 갱신:** `set_shop_stock` 은 이미 상점인 이벤트에서는 상점이 있던 페이지만 고친다(의뢰 페이지마다 새 상점이 생기던 결함). 위 결함은 따로 막는다 — 상점이 죽은 페이지(`findShadowedPages`)에만 있으면 그것을 가리는 페이지에도 같은 상점을 둔다. 상점이 하나도 없던 이벤트는 말할 수 있는 페이지마다 넣는다. `add`/`remove` 로 한 품목만 넣고 뺀다(`stock` 은 통째로).
- **상점 의도와 명시 툴은 노출 상한 밖에서도 보존한다 (2026-08-24 실측):** `상점`/`상인`/`재고` 및 `shop`/`merchant`/`stock`은 event 도메인을 연다. `set_shop_stock`은 event 대표 pinned tool이다. 사용자가 `get_event`처럼 정확한 레지스트리 이름을 프롬프트에 썼다면 `mentionedToolSchemas`가 40-tool 도메인 trimming 뒤 다시 합쳐 준다. 그렇지 않으면 타일 UI + 복합 보존 문구가 핀을 채워, 모델이 실제로 존재하는 조회 툴을 “없다”고 오보하고 work item을 skip할 수 있다.
- **길 존재 판정은 autotile 패밀리 전체를 본다 (2026-08-24):** `aiAgentBrief.mapHasPath`와 원격 검증기는 단일 `TILE.PATH` id만 비교하지 않고 `isRoadTile`을 쓴다. 실제 dirt-road edge/corner id(예: 390/391/392/420/450)만 있는 맵을 “길 없음”으로 안내하면 안 된다.
- The AI chat panel owns user-visible turn controls and wires sibling modules: `src/editor/panels/aiChatPanel.ts` (turn pipeline, selection task, chrome/layout assembly), `aiChatPanelHelpers.ts` (pure helpers/audit export), `aiSettingsModal.ts` + `aiAuthSettings.ts` (config/auth surface), `aiProposalCard.ts` (proposal card + accept/reject/fusion), `aiConversationLog.ts` (bubbles/reasoning/tool activity/tile visuals), plus thinner shells `aiProposalSummary.ts` / `aiChatRenderers.ts` / `aiProposalFusion.ts`. (`aiCommandBar.ts` 는 커버이서 재구축으로, `aiProposalModal.ts` 는 승인 게이트 폐지로 삭제된 파일이다 — 찾지 마라.) Public test imports stay on `aiChatPanel` via re-export. Readiness is auth-mode-aware: ChatGPT mode requires a model and a reachable companion/login, while API-key mode preflights endpoint + key. The panel opens settings with focus, restores the latest same-project conversation asynchronously from IndexedDB `oprn-ai-records` (`src/ai/aiRecordDb.ts`; the old `oprn:ai-conversations` localStorage key is migrated on first access — see `editor-ai-panel.md` 「대화 기록의 로컬 정본은 IndexedDB 다」), shows elapsed time plus a visible tool counter during running turns, and wires the visible abort button to `AssistantSession`/`llmClient` AbortSignal. Keep browser UI in the panel layer; `src/ai/assistantSession.ts` should remain browser-independent and only accept the optional signal.
- **세션의 순수 표면은 `src/ai/session/` 이 소유한다 (2026-09-09 분할):** `src/ai/assistantSession.ts` 는 6,391줄이었고
  그중 클래스 밖 top-level 선언이 930줄이었다. 그 100개 선언을 책임별 14개 모듈로 옮겼다 —
  `session/types.ts`(공개 타입) · `sessionTools.ts`(세션 전용 툴 스키마·쓰기 툴 판정) · `assistantText.ts`(어시스턴트
  텍스트 위생) · `orchestration.ts`(주입 메시지 판별) · `proposalApproval.ts`(승인 필요 판정·경고) ·
  `buildSpecGate.ts`(밑그림 게이트 판정) · `toolResultWarnings.ts` · `eventTargets.ts`(이동 후 최종 좌표 접기) ·
  `toolPayload.ts`(툴콜 파싱·결과 축약) · `recordReference.ts` · `budgets.ts`(수치 상한) · `transientRetry.ts` ·
  `workItemLookup.ts` · `unknownValue.ts`. `estimateOutputTokens` 는 `sessionUsage.ts`, `npcRewardTargetSnapshot` 은
  `npcRewardWitness.ts` 로 갔다. **`assistantSession.ts` 는 기존 32개 export 를 전부 re-export 한다** — 61개 소비자의
  import 경로(`@/ai/assistantSession`)는 그대로다. 새 심볼을 추가할 때 이 파일에 top-level 선언을 다시 쌓지 말고
  해당 `session/*` 모듈에 넣고 필요하면 re-export 만 늘려라.
- **남은 5,072줄은 `class AssistantSession` 이고, 이건 파일 분할로 안 풀린다 (실측):** 필드 144개·메서드 173개이며
  `executeTurnLoop`(732줄)이 필드 46개를 읽고 메서드 57개를 부르고, `executeUserTurn`(358줄)은 필드 144개 중
  **73개**를 만진다. 상위 결합 필드는 `workPlan`(43개 메서드) · `ctx`(37) · `runOperation`(32) 로 클래스 전역이다.
  즉 이 클래스는 세션 쓰기 파이프라인(`recordToolResult`·`upsertProposal`·`pushAudit`·`pushOrchestrationMessage`)을
  공유하는 **코디네이터**라서, 도메인 클러스터(NPC 캐스트 저작 161줄 등)를 떼려 해도 협력자 15개를 실어야 한다.
  협력 객체로 뽑을 수 있는 것은 상태가 클러스터 안에 갇힌 것뿐이다. 후보와 그 비용:
  볼륨 계약(필드 3개·메서드 5개·약 40줄 — 단 `exportRuntime`/`restoreCheckpoint` 왕복을 건드린다),
  레이어 자문 검증(필드 4개·약 81줄), 압축(필드 6개·약 109줄 — `messages`·`config` 공유가 걸림돌).
  선례는 이미 있다: `ToolVerificationEvidence`·`AssistantAcceptanceLedger` 의 `exportRecovery`/`restoreRecovery` 쌍.
  **`executeTurnLoop`·`executeUserTurn` 재작성은 그 분기를 잠글 세밀한 테스트가 생긴 뒤에 해라** — 지금 하면
  리팩터가 아니라 회귀 도박이다.
- **AI visual polish (?쒖븞 6):** start cards use fixed 16px icons + uniform 48px row height and 2/3-column grids; start screen stays top-aligned (no vertical center abyss). Header has a thin accent gradient bar. Status badge uses `data-status-tone` (`idle`/`running`/`review`/`error`/`ok`) via `statusToneOf` ??same token colors as the collapsed FAB rail dots. Full history groups prior turns into collapsible `.ai-turn-group` with day dividers (`.ai-day-divider`); mini-stream still hides `.is-prior-turn`. Styles live mainly in `tabs-b-assistant-panel.css`; tests: `test/aiVisualPolish.test.ts`.
- **AI shared surface + dock modes:** Basic/expert editor chrome must not fork the AI panel. Start screen is the minimal empty-hint surface (`ai-start-screen` + `ai-start-empty-hint`, optional ?댁뼱媛湲? in both modes; there is no `ai-expert-board`. Chat layout is **side** (default full-height right column, accent border, header ?쒖궗?대뱶??chip) vs **float** (map-over command capsule, ?쒗뵆濡쒗똿??chip + ?쒗뵆濡쒗똿 諛?쨌 留????낅젰??label). Visible dock mode buttons: `ai-dock-mode-btn` / `ai-dock-mode-btn-header`; menu copy: ?쒗뵆濡쒗똿 바로 ?꾪솚??/ ?쒖궗?대뱶 ?⑤꼸濡?고정?? Tests: `test/aiSharedSurface.test.ts`.
- **툴콜 응답 파싱은 프로토콜 계약의 일부다 (2026-08-30):** 툴 실패로 보이던 신고 중 상당수는 공급자 응답 파싱 결함이었다 — `index` 없는 스트리밍 delta 가 병렬 툴콜을 한 호출로 이어붙이고, id 없는 응답이 중복/빈 `tool_call_id` 를 만들고, 잘린 인자 JSON 이 `필수 인자 누락` 으로 위장됐다. 세부·회귀는 `openwiki/editor-ai-panel.md` 의 «툴콜 프로토콜은 경계에서 보정한다» 항목과 `test/aiToolCallProtocol.test.ts` / `test/aiToolCallSessionProtocol.test.ts` 를 보라. 툴 스키마 계약(array items·oneOf 금지)과 달리 이 계층은 **모델이 아니라 전송/파싱**의 문제이므로, 툴 실패를 조사할 때 스키마보다 먼저 여기를 확인한다.
- AI chat streaming retry is split by layer: `src/ai/llmClient.ts` normalizes stream reader disconnects and early SSE termination into retryable `LlmError`s, while `src/ai/assistantSession.ts` owns LLM-round retries, disables the client's internal retry for those calls, clears partial stream UI with `assistant_stream_reset`, and emits Korean retry status text. User AbortSignal cancellation must still return `aborted` without retry.
- Failed tool rows in `src/editor/panels/aiChatRenderers.ts` must expose the real `ToolResult.summary` plus the first issue message before appending the internal retry count; do not mask actionable errors behind a retry-only label.
- Main chat model orchestration is owned by `src/ai/assistantSession.ts`, with UI status display in `src/editor/panels/aiChatPanel.ts`. Orchestration is enabled when `agentMode === "auto"` (planner always on, single model or not) or when `liteModel` differs from `model` (`orchestrationEnabled()`, assistantSession.ts:1508); only `chat` mode keeps the pure legacy `model !== liteModel` test. When active, `sendUserMessage` emits `phase` events for `plan`/`execute`/`review`: plan and review use the supervisor `model`, write-tool execution uses `configForLiteModel`, and review may send one `?ъ떎??` repair pass back to execution before final response. Phase-control prompts are transient `role:"user"` messages prefixed `[?ㅼ??ㅽ듃?덉씠??` and are removed from `messages` at turn end; review calls omit tools and `tool_choice`. If orchestration is active, `requestLikelyExpectsChange()` is true, no write tool was attempted, and the assistant is about to end with non-question text, `AssistantSession` injects one transient `[?ㅼ??ㅽ듃?덉씠?? ?ъ슜?먮뒗 蹂경을 湲곕??⑸땲??..` user message to re-kick planning; the second zero-change ending is allowed to finish. Assistant final text must suppress raw provider tool-call markup such as `<tool_call>`/`<invoke name=` and route review-time markup corruption through the one repair pass. The status ticker should fuse the phase label into elapsed/tool progress, e.g. "계획 以?m3) ??12珥?쨌 ?꾧뎄 3/200". `runRegionTask` creates sessions with an already-lite config and should remain a lite-only path. `configForLiteModel` (`src/ai/llmClient.ts`) falls back to `config.model` (supervisor) when `liteModel` is unset — this unifies region-task execution across authModes (ChatGPT OAuth routes via `/v1` codex proxy; apiKey routes via `config.baseUrl`). `loadAiConfig()` fills a missing `liteModel` with the stored `model`, not `DEFAULT_LITE_MODEL`, so changing the supervisor model alone propagates to region-task execution without a separate liteModel setting. Explicit `liteModel` is still respected when set.
- Assistant skills were removed (2026-08-27): there is no slash skill list, skill drawer, or skill pin bar. The chat header stays light (title, status/abort, font/settings/dock, collapse) and the composer takes free text only. Do not reintroduce skill surfaces or always-visible header mode badges.
- AI tool reachability is scoped by active domain union, not a single mode. `src/editor/assistantToolMode.ts` computes `core + uiDomain + deterministic intent keywords + recent successful tool domains`, with recent domains kept by a short TTL and reset by explicit task-switch wording. Tile intent keywords include placement words such as `?섎Т`/`?뚰뭹`/`吏?/`嫄대Ъ` so region construction stays on the tile domain. `src/editor/tools/toolRegistry.ts` accepts `{ domains }`, keeps deprecated tools hidden, caps exposed tools at 40 (`MAX_EXPOSED_TOOLS`, `toolRegistry.ts:219`) by domain priority, and preserves all database tools once the database domain is active.
- Tool exposure caps (default 40) drop only weak/recent domains wholesale; strong tile+event intent stays and is trimmed with pinned write tools (`place_props`, `place_npc`, `author_house`, `start_interior_room_session`, `run_interior_room_pipeline`, `advance_interior_room_build`, `evaluate_interior_room`, ??.
- Region AI (`src/editor/regionTask/runRegionTask.ts`) may still seed build-palette harness groups; soft-confirm means existing tree/prop group ids work without prior origin:user. Prompt lists available group ids. `place_npc`/`make_villager` default graphic to villager when omitted. Each run builds a `RegionTaskLogExport` (audit + toolCalls + uiEvents + harness) on `result.log`, publishes `window.__rpgzzuRegionTaskLog` / `__rpgzzuLastRegionTaskLog()`, and the region modal header has a small **로그** button (`region-task-copy-log`) next to ?뚯쁺???묒뾽??that copies the JSON to the clipboard after a run.
- AI tool argument normalization is centralized in `src/editor/tools/jsonSchema.ts` before schema validation. It accepts common coordinate shape drift by flattening `{rect|region|area|bounds|at|pos|point:{x,y,w,h}}` into flat `x/y/w/h` tools, wrapping flat `x/y[/w/h]` into the single coordinate object required by v3 tools, and mapping `width/height` aliases to `w/h` (and back) based only on the declared schema.
- **Reachability coordinate boundary (2026-09-07):** `check_reachability` in `queryTools.ts` applies the existing `validateArgs(COORD_SCHEMA, point)` to `from` and every `targets[i]` before BFS. The shared runner validates only outer object/array types; missing, fractional, nonfinite, or structurally invalid coordinate fields must return `ok:false` / `invalid-args` with no reachability data, not `ok:true, reachable:false`. Existing schema normalization (including numeric strings and coordinate wrappers), extra point metadata, and empty target arrays remain supported. Valid queries still return real reachable/unreachable verdicts with adjacent-or-on semantics. `test/reachabilityArguments.test.ts` covers recorded wire114, nested object/array countercases, real `runTool` -> `ToolVerificationEvidence` retry history, and genuine negative evidence surviving another passing query. This is a local query-boundary fix, not recursive validation for other tools (including `run_lint` specs), verification ownership/canonicalization repair, or retroactive reclassification of an old session ledger.
- W5 team workflow UI shows current editor identity in the topbar, can reopen the mock login modal, and reads recent `project_commits` through `listProjectCommitsFromLegacyDb`. The mock login only updates the local editor owner label and last-login-method localStorage marker; real Auth/RLS session handling belongs to the Phase 8 switchover.
- For quick navigation, grep within `src/editor` first, then follow the feature-specific file groups above: map, event, database, resource, tile palette, save/import/export.



- Room harness automation may use the low-level typed `src/editor/roomHarness/facade.ts` API for deterministic start/advance/evaluate, lock, and room-only reroll operations. The user-facing quota-independent route is `src/editor/regionTask/runDirectRoomDraft.ts`, exposed by the region modal as **AI 없이 실내 초안** with structural presets and composable modifiers. It selects a world-reachable doorway, connects both transfer directions, and enters the same `pendingRegionApply` review/approval surface as AI work; LLM tool wrappers remain compatible but are not the only route to harness behavior.
- Tileset knowledge analysis uses `requestTilesetMapping` as a real multimodal OpenAI-compatible request: the user message contains a JSON task plus an `image_url` data URL for the rendered full atlas. `tilesetAiNativeAnalysis.ts` validates proposal tile ranges and executable template geometry before any review card is shown. The review/apply boundary is `tilesetAiNativeReviewApply.ts`; do not move `store.update` into Analyze or card rendering. High-confidence means `>=0.85`, uncertain means `>=0.5`, and lower results always require an explicit per-card decision.
- The tileset client follows the shared AI proxy-auth contract: relative `baseUrl` values are same-origin server-authenticated routes, require no browser API key, and must not receive an `Authorization` header. Absolute provider URLs still require the configured key. Review apply rejects overlapping lower-confidence candidates after deterministic confidence/id sorting.
- `author_village` preserves unsupported landmark intent truthfully at the existing theme→decor seam: normalized themes containing `fountain` or `분수` place the supported combined_town well tile `382` at the plaza and return a visible construction warning that the fountain asset is unavailable and the well was substituted. Ordinary themes retain the default single-well behavior without this warning; no fountain tile or asset-generation capability is implied.
- `author_village` pipeline ends with a placement-conflict scrub (`scrubPlacementConflicts` in `src/project/lint/layoutPlacementValidate.ts`, called from `village/builder.ts` after landscape): later stages (decor scatter, waterway/lake carving) can paint water or walls under tree canopies already in `upperTiles`, which the approval gate (`validateLayoutPlacement`) correctly rejects as `layout-prop-on-water` / `layout-tree-on-impassable`. The scrub removes exactly those upper cells with the same rule set as the gate, so a fresh `author_village` village passes first-accept without AI fix turns (verified: luna run17, T1 accepted on attempt 1).
- `build_village` 간선은 4갈래 중 1갈래가 광장이 아니라 인접 축 간선에 T자로 붙는다 (2026-09-04): 예전엔 4갈래가 전부 광장 rect 변에 닿아 매번 같은 plus 위상(= 십자가로 보임)이 반복됐다. `villageArteryRoutes` 가 시드별 분기 갈래를 돌리고(4-cycle, [N,S,W,E]에서 +2라 정반대 축이 아님), N/S 앵커는 가장자리 1/5 폭으로 흩어 일직선 세로축을 깬다. 앵커·분기 갈래는 원본 시드에 묶고 흔들림만 재시도 시드에 맡겨 layoutPlan.roadAnchors와 exitRoads 게이트가 어긋나지 않는다. 4변 출구는 유지되므로 `exitRoads=4` 게이트는 그대로 통과한다. Tests: `test/villageCrossRoad.test.ts`.
- `build_village`는 집을 찍기 전에 스케치 프리패스를 먼저 돌린다 (2026-09-04): `build_village`가 `buildHouses` 전에 `sketchHouseSites`를 뽑고, 스케치 후보를 분수 슬롯·격자보다 먼저 시도한다. 사이트 간격은 8폭+마진(10). 격자는 폴백이다. `villageArteryRoutes`는 다리당 내부 경유점 하나를 더 넣되 `host[1]` T-join과 4변 출구는 그대로 둔다. Tests: `test/villageSketch.test.ts`.
- `build_village` 대형 맵 대로 골격은 이제 곡선이다 (2026-09-05): `villageBoulevardPath`가 시드 고정 경유점으로 동서·남북 곡선을 그리고, 예약과 시공은 `boulevardCells` 한 칸 함수를 같이 쓴다. Tests: `test/villageBoulevard.test.ts`.
- `build_village` 자연형 길은 더 이상 십자가 아니다 (2026-09-17): 위 2026-09-04·09-05 항목이 만든 "4변 출구 + 광장 중심 4갈래 + 동서·남북 두 축 대로"는 시드가 무엇이든 플러스 위상으로 수렴했고(`exitRoads=4` 게이트가 그 위상을 강제했다), "집을 먼저 깔고 길을 잇는다"는 스케치 프리패스 뒤에도 길은 여전히 광장에서 뻗어 나가는 별 모양이었다. 이제 (1) `villageExitAnchors` 가 시드로 2~3변만 고르고 `layoutPlan.roadAnchors` 는 `${side}-exit` id 로 실제 앵커를 기록한다, (2) 72칸 이상 대로는 `villageBoulevardAxis` 가 시드·가로세로비로 한 축만 고른다(`street-grid` 만 두 축), (3) 집이 찍힌 뒤 `villageStreetNetwork` 가 광장 결절 + 집 앞 결절로 Prim MST 를 만들고 축 평행 골목(`alleyRoute`)으로 잇는다 — 세 구간 전부를 모든 집 footprint 와 대조해 고르므로 길이 집 몸통을 가르지 않고 대각선은 만들지 않는다, (4) 출구는 가장 가까운 결절에 붙는다, (5) `villageEvaluate` 의 exitRoads 게이트는 `layoutPlan.roadAnchors.length` 를 목표로 삼는다. 명시적 `street-grid` 는 예전 두 축 밴드 + 4변을 유지한다. Tests: `test/villageCrossRoad.test.ts`(골격·집 관통·축 평행 단언), `test/villageBoulevard.test.ts`, `test/villageBuilder.test.ts`.

## P2 requirement and exact-verdict inputs (2026-09-06)

Planner output and native `set_work_plan` accept optional `requirements` using
`{ id, title, required?, criteria }` and item `requirementIds`. They feed the same
`AssistantAcceptanceLedger` as existing explicit `acceptance`; item scheduling
isn't satisfaction authority. Required defaults true. Malformed criteria or
required flags remain required repair obligations, even if the model claims
optionality or supplies evidence. `repair_acceptance` can't replace valid original
criteria. See [requirement lifecycle and user actions](editor-ai-panel.md#canonical-requirements-and-genuine-user-actions).

The additional structural criterion is:

```ts
{ kind: "toolVerdict", tool: "check_reachability", args: {
  mapId, from: { x: 0, y: 0 }, targets: [{ x: 1, y: 0 }]
} }
```

`tool` must belong to the existing verification family. `args` is the full native
invocation object, not a tool-name-only claim. For this native tool the field is
`targets`; the separate structural `reachability` criterion uses `to`.
[Acceptance parsing](../src/ai/assistantAcceptance.ts) reuses custom fail-closed
parsing, and [ToolVerificationEvidence.passedScope](../src/ai/toolVerificationEvidence.ts)
reads only previously adopted canonical scopes with exact native arguments and
`parseToolVerdict`. The acceptance ledger binds those scopes before execution;
a later declaration cannot borrow an earlier exploratory pass.

Canonical input now passes the registered tool schema AND native scenario/coordinate
validation before becoming immutable. Malformed arguments are actionable repair
obligations, even when declared optional; valid optional criteria remain optional.
For `toolVerdict/run_scene_test`, explicit `interact` steps also declare
`interactionTargets:[{stepIndex,mapId,eventId}]`. Arguments with unnamed interactions
are not an admissible canonical scope; repair their malformed specification first.
Valid fixed arguments with missing/partial ownership remain `pending-specification`.
`repair_acceptance` can complete only the missing ownership: it cannot change fixed
arguments, known targets, sibling criteria, source/owner or original baseline.
The host captures the same protected initial state as ordinary scene declarations,
including while scope is pending. Repair retains that state and requires fresh
post-resolution execution. A previous passing probe cannot fill ownership, and a
same-argument run through another map's same-ID NPC cannot satisfy the original.
Scenes without interactions have an empty ownership scope. No runtime state is
accepted from model-authored criteria. Regression: `canonicalAcceptanceOwnership`.

Only a current host-observed explicit pass satisfies that exact scope. Wrong targets, negative
verdicts, stale checks, model `passed` claims and advisory-only success don't.
A clean advisory check can retain an already-current explicit canonical pass,
but cannot renew it after a write. Writes stale passing required evidence; successful
unadopted probes do not become persistent obligations. Undo does not revive retired
proof. A passing verdict cannot verify an unapplied draft.

Scene finding correction preserves exact start, movement, debug state, ordered
assertions, choices, reward checkpoints and map-qualified host-observed ownership.
Only facing may change compatibly; never strip move/walk/position-only set or map
guards to equate scripts. `correct_verification` resolves a session-owned ID and
executes its original registered tool. A compatible passing rerun clears only its
own finding. Canonical `toolVerdict` still requires its exact invocation. Both `toolVerdict` and incoming `actionCombat`
are exposed in the flattened provider-safe criterion schema; runtime parsing still
requires each kind's exact fields and exclusive target.

Name-level scheduler queries and advisory reporting retain their existing roles.
Canonical acceptance also receives authoritative verification problems: adopted
requirements and genuine unresolved negatives remain blocking, except host-confirmed
unchanged pre-write default-lint findings seen only automatically outside adopted lint scope.
Those findings remain reported; see the provenance contract in `editor-ai-panel.md`.
Malformed/execution
failures are attempts, not artifact findings. Findings need not invent a goal item
to block false completion. Optional/host-withdrawn criteria retain their evidence
without becoming required scopes; item-declared verification remains independent.
Intent action obligations and current map-bound
runtime receipts remain independent of planner replacement and optional promises.
The ledger's existing evaluation receives the goal evidence store; absence of that
store fails tool-verdict criteria closed. No new verification ledger or dependency
was added. Withdrawal is a local user action, never a `withdraw_requirement` tool,
model note, `skip_work_item` effect or `resetsContext` permission.

## Project-wide quality evaluation

`evaluate_game_quality` is read-only. It combines project lint and tileset-palette findings with structural coverage across legacy event commands, event pages, common events, troop battle pages, and every nested command branch. It also reports quest/battle/ending/content counts, story-flag reads and writes, and optional caller-supplied walkthrough results. Objective project errors, unauthored secondary maps, and uninvoked ending definitions block its verdict; palette findings and caller-supplied walkthrough results remain explicit evidence. It never emits a numeric score and cannot measure fun, originality, emotional impact, pacing quality, or preferred difficulty.

**Ending invocation (2026-09-06):** `define_ending` stores a definition, not an automatic switch listener. An event must execute `triggerEnding`: a named `endingId` selects that definition directly, while an omitted id selects the highest-priority definition whose conditions match. Completion assessment reports `ending-uninvoked` errors and `coverage.endings.uninvokedIds` for definitions without a named or condition-selected invocation. It traverses nested branches/common events/troop pages but ignores obsolete root commands when event pages exist. Presence is only a structural lower bound: it does not establish branch reachability, satisfiable conditions, epilogue presentation or actual completion. Games without ending definitions (including native `ending` commands and open-ended games) acquire no new requirement.

This check lives in `qualityEvaluation.ts`, not `projectLint` or the write gate: defining an ending before wiring it remains valid. Never make `setSwitch` run endings automatically. The existing `define_ending` guidance calls for an explicit terminal command and, for item-consuming exits, a higher-priority completed-switch page that prevents same-run relock/repeated consumption. Regression: `test/aiEndingCompletionRegression.test.ts` exercises real tools, serialization, page selection, interpreter execution and the machine verdict consumer; historical broken content still does not end. Parent-owned real AI generation and exported-player walking remain required for game-completion proof.

**Verification evidence (2026-09-07):** `ToolResult.ok` means execution, not a passing artifact verdict. Existing `parseToolVerdict` semantics remain. `ToolVerificationEvidence` separates adopted requirements, unresolved findings and attempts; neither an explicit exploratory pass nor a malformed invocation invents an obligation. Accepted criteria and validated `WorkItem.verificationChecks` own requirements; absent scope remains pending specification. **Pending 은 사유로 갈린다 (`pendingReason`, 2026-09-11):** 선언 자체가 없는 계획의 공백은 `"omitted"` — 진단으로만 노출하고 완료를 막지 않는다(그렇지 않으면 통과한 `run_lint`·`check_reachability` 가 영구 미통과로 집계돼 완료 게이트가 교착한다). 선언은 했는데 스코프가 파싱되지 않은 것은 `"malformed"` — `passed()` 와 `problems("blocking")` 양쪽에서 **계속 차단한다**. 두 사건을 한 표현(`args === null`)으로 묶으면 malformed 스코프가 무관한 통과 기준에 얹혀 `verified` 로 집계된다(실측: `verificationPlanAtomicityReuse` 의 「a malformed new scope cannot silently reuse an unrelated accepted criterion」 2건이 `expected 'verified' to be 'blocked'` 로 실패). Session check IDs survive scheduling changes and appear in `data.verification` on plan/verification results. See [editor-ai-panel.md](editor-ai-panel.md), "Session-owned acceptance contract", for the small declaration and `correct_verification({checkId,args})` surfaces. Ordinary compatible reruns still resolve their own scope; unrelated maps/events and weaker assertions cannot. Writes retire passing adopted proof, while a successful unowned dummy probe can be removed without a recreation obligation. Genuine negative findings remain blocking until a compatible real pass. The sole report-only exception is an unchanged host-confirmed pre-write default-lint defect observed only automatically, with no active adopted lint requirement. Counts alone are never identity, and unknown provenance is blocking. Findings and failed verdicts remain intact; only terminal filtering distinguishes report-only baseline lint. Layer advisory scheduling remains unchanged.

`run_scene_test` battle event choices (2026-10-31): headless battles used to throw `BATTLE_EVENT_INPUT_REQUIRED` on a troop-page `choices`, so a "tell the ghost the culprit" fight could not be verified. A `{kind:"battleChoice",indices:[…]}` (or `index`) step queues answers consumed in order by the next battles' event choices (`battleSnapshotAnswering` in `src/testing/sceneTestRunner.ts`); missing/invalid answers fail with page id and option labels, battle `text` pauses are appended to `messages`. Recipe `battle-event-choices`; proof `scripts/qa/scene-test-battle-choice-proof.mts`.

`run_scene_test` returns host `interactions:[{stepIndex,mapId,eventId}]` (including movement-triggered transfers), structured `setupFailure`, and optional `failedSelection:{stepIndex,mapId,eventId}` for an explicitly intended event that could not be selected. Failed selection is separate from executed interactions, including wrong front/underfoot events, farm targets at either position, no target, game-over and missing-current-map returns. Finding deduplication and discharge include that intended map/event; a preceding transfer-door receipt cannot let a foreign-map pass clear it. Successful same-map target/facing repairs remain compatible. Only an unowned assertion-free interaction with no selected target receives the invalid-probe exception; explicitly missing targets and failed assertions do not. Facing corrections preserve all other steps and require matching map-owned trace. Movement/walk/set-position is never stripped from identity. No scene receipt is browser player, visual, persistence or action-combat proof. Tests: `assistantVerificationEvidence`, `assistantVerificationContinuation`, `sceneVerificationRepair`, `sceneTestRunner`, `verificationSelectionOwnership`, and the caller matrix in `aiAssistantSession`.

`play_walkthrough` exposes a single provider-safe scenario item object rather than JSON Schema unions. All runner fields are optional at the provider boundary because the valid required set depends on `do`/`expect`; the runner is the strict trust boundary and rejects unknown fields, mixed variants, bad types, and empty scenarios before executing any command. Provider-compat tests recursively reject both `oneOf` and `anyOf` anywhere in an exposed tool schema.

## prune_unused 의 참조 수집은 variableId 를 가진 명령 전부를 세야 한다 (2026-08-29 실측 결함 수정)

`src/editor/tools/refactorTools.ts` `addCommandRefs` 의 `switch` 가 다루던 kind 는
`setSwitch`/`setVariable`/`changeGold`/`changeExp`/`getFriendship`/`fork`/`changeItem`/
`battleProcessing`/`shop` **9종뿐**이었다. 스키마(`src/project/types/events.ts`)에서
`variableId` 를 지니는 kind 는 `wait`·`inputWait`·`inputNumber`·`setVariable`·`getFriendship` 이라
**앞의 세 개가 통째로 빠졌다.** `moveEvent` 경로 안의 `{ kind: "setSwitch" }` 무브도 누락됐다
(`databaseCommandReferences.ts:298` 은 그걸 센다).

왜 조용한가: 누락된 참조는 `findUnused` 를 지나 `prune_unused apply=true` 에서 **이름만 비우고
id 슬롯은 남긴다**(`def.name = ""`). id 가 지워지지 않으므로 `commandReferenceValidation.ts:205` 의
`inputNumber: variableId가 존재하지 않습니다` 단언은 **끝까지 안 뜬다.** 그리고 `actions.ts:438` 이
이름이 빈 슬롯을 다음 «변수 추가» 에 **재발급**한다 — 무관한 두 기능이 한 변수를 조용히 공유하게 된다.

계약 테스트: `test/refactorTools.test.ts` «prune_unused 참조 수집 누락» (inputNumber/inputWait/wait
각각 단독 참조 + moveEvent 경로 setSwitch + 진짜 미참조 변수는 여전히 보고되는 회귀 케이스).

- **이미지 생성은 Antigravity 한 경로뿐이다 (2026-08-30, 2026-09-03 갱신):** 동반 서비스에
  `POST /v1/images/generations` 가 붙었다(`ohMyPiHttp.mjs` → 어댑터 `generateImage` →
  Bun 워커 `/image` → `scripts/lib/ohMyPiImageRuntime.ts`). 브라우저 클라이언트는
  `src/ai/imageGenerationClient.ts` 이고 `/v1/chat/completions` 와 같은 같은-오리진 규약을 쓴다.
  요청 모델은 `gemini-3.8-flash`. 카탈로그에 없으면 워커가 `gemini-3.1-flash-image` 로 떨어진다.
  이벤트 「그림 표시」 폼의 `AI로 만들기`(`showPictureAiField`)가 같은 경로를 타고
  `insertGeneratedPictureAsset` 으로 업로드 그림 리소스를 심는다.
  실측 결과: `google-antigravity` + `gemini-3.1-flash-image` 에 `generationConfig.responseModalities`
  = `["TEXT","IMAGE"]` 를 pi-ai 의 `onPayload` 훅으로 주입하면 `v1internal:streamGenerateContent`
  가 `inlineData`(image/jpeg, 약 360KB base64) 를 200 으로 돌려준다.
  **Codex 는 못 한다** — 호스팅 `image_generation` 툴을 요청할 방법이 pi-ai 에 없다
  (`NativeToolMarker` 가 `{type:"computer"}` 하나뿐). 응답 쪽 `image_generation_call` 파서는
  있지만 요청을 만들 수 없으므로 살아 있는 경로가 아니다. 그래서 클라이언트는 대화 제공자가
  무엇이든 그림만 Antigravity 로 보내고, 모달이 그 사실을 안내한다.
  **함정 둘:** (1) pi-ai 의 Google 응답 파서는 `inlineData` 를 버린다(`type:"image"` 파트를
  만들지 않는다) — 그래서 이미지 바이트는 전송 계층에서 직접 줍는다. (2) 그때 재생하는
  `Response` 에 `url` 을 다시 심어야 한다. 없으면 pi-ai 가 `Missing request URL` 로 끊는다.


## Action controls guide (2026-09-07)

2D tile action combat is supported; 3D open worlds remain outside the engine.
`actionArenaAuthoring.ts` selects its recipe only for a structured creation
declaration with nonempty `actionCombat.targets` and no clarification. The
selector never parses user keywords. `buildActionArenaAuthoringGuide` is consumed
by the action welcome preset and the lead's context integration. It reads
existing maps/events/resources/party/enemies/troops before minimal terrain/start,
names the map and game, orders enemy before troop before spawn, and makes one
controls guide. Each target must pass `run_action_combat_test({mapId})` before
decorations; the async acceptance/runtime lane owns that tool's receipt.
`run_scene_test`, spawn counts and turn-based `simulate_battle` cannot substitute
for action proof. Unrequested quests, shops, bosses, rewards and multi-page
quotas are not part of this recipe. Existing arena modifications remain focused
repairs with retained acceptance targets, not a new-arena starter.
Free-text welcome handoff also preserves the requested scope rather than adding
the generic preset's NPC/item quotas before structured intent classification.

`make_action_enemy` prepares the enemy and validates its graphic, target map,
troop membership and spawn area before committing either record. `spawn.id`
upserts within the target map; omission appends a fresh ID. `set_action_combat`
validates its map before enabling the system and exposes the existing
`dodgeStaminaCost`, `dodgeIframesMs`, `guardDamageReductionPercent` and
`guardStaminaDrainPerSec` normalizers. Read resources first, create the enemy,
then `upsert_troop({troop:{id,name,enemyIds:[enemyId]}})`, then attach its spawn.
`test/actionAuthoringPrerequisites.test.ts` covers both direct-draft atomic
failure and the real runner's successful dependency order.

`place_npc` accepts `guide: "action-controls"` instead of authored `pages` for one
controls page only. `src/player/keyBindings.ts` exports `ACTION_CONTROL_BINDINGS`
(`id`, normalized `keys`, `label`) and `ACTION_CONTROLS_GUIDE`; the generated text
comes from those runtime predicates, not model-authored key descriptions.
The default identity is `ev_action_controls_<mapId>`. An explicit ID takes
precedence. Retries update that event's page without moving it, even when the
requested name or coordinates change. Nearby ordinary NPCs are not guide
identities, and distinct explicit ordinary NPC IDs still remain distinct.
Ordinary NPCs still require authored pages. The guide is the narrow exception to
the narrative multi-page recommendation, not a fallback for missing dialogue.

Regression: `test/actionControlsGuide.test.ts` exercises real tool dispatch,
repeat identity, explicit-ID priority, ordinary NPC separation, and shipped
command-body equality with the canonical guide.

## NPC 대사는 코드가 지어내지 않는다 — 캐스트 라이터 계약 (2026-09-03)

사용자 보고: "npc 대사가 생성할 때마다 비슷하다. 하드코딩이냐?" — 맞았다. `author_village` 는 인자에 대사 자리가 없어
(`npcCount` 만) 항상 `village/constants.ts DEFAULT_NPCS`(민재·소라·대길… 10명 고정 대사)를 돌려썼고, `make_villager`/`place_npc`
는 대사를 빼면 `"안녕하세요."`·`"일하는 중이야."`·호감 페이지 `"고마워…"` 를, 밑그림 npc 자동 배치는 `"${name}입니다."` 를,
`build_castle` 은 문지기·성주 고정 대사를 박았다. 그리고 `project.world`(세계관)는 AI 어디에도 실리지 않았다
(`buildWorldDigest` 호출자 0). 전부 제거했고 계약을 이렇게 바꿨다.

**계약**
- NPC 를 만드는 툴은 대사가 없으면 **text 커맨드 0 인 '대기' 페이지**를 만든다. 대체 문구 없음. `author_village`/`build_village`
  는 `대사 없는 NPC: N명` 경고를 그대로 낸다. 임시 이름은 `주민 N` 이며 캐스트 라이터가 이름까지 바꾼다(내부 맵 이름
  `주민 N의 집 내부` 도 함께 바뀐다). `make_villager` 의 활동 페이지·`friendshipUnlock` 페이지도 대사 없이 만들어지고
  `friendshipLines:{unlock, after}` 인자로만 채워진다.
- `author_village` 는 `residents:[{name, role?, lines?}]` 를 받는다(스키마·`parseAuthorVillageRequest`·`villageDomainArgs → npcs`).
  모델이 직접 쓰면 그대로 들어간다.
- 세션 훅 `AssistantSession.authorPendingNpcCast` — **턴 끝**(최종 응답·검수 종료·예산 종료 직전)에 기준선에 없던 대사 없는
  NPC 를 맵별로 모아 lite 모델(`configForLiteModel`, `response_format: json_object`)에게 **한 장의 캐스트 시트**를 받는다.
  프롬프트(`ai/npcCast.buildCastWriterMessages`)에는 테마(툴콜 `theme` 또는 밑그림 title)·요청문·세계관 다이제스트
  (`buildWorldDigest`, 600토큰)·같은 맵의 이미 대사 있는 주민·대기 페이지(pageId + 조건 라벨: 활동/시간대/호감도…)가 실린다.
- 검증은 코드가 한다(`parseCastSheet`): 대기 페이지 전원 ≥1줄, 주민 ≥2 이면 절반 이상이 **다른 주민 이름**을 언급, 세계관
  개체가 있으면 ≥1줄이 그 **이름**을 언급, placeholder 이름 금지, 모르는 eventId 거부. 실패 사유를 붙여 1회 재요청.
- 적용은 새 쓰기 툴 `author_npc_cast`(`tools/npcCastTools.ts`) — 페이지에 changeFace+text 를 앞에 넣고 **상점 등 비텍스트 커맨드는
  보존**, 페이지/이벤트 이름 변경, 주민을 `world` 의 `character` 개체(`w_npc_<eventId>`, refs event+map, origin ai) + 맵 `place`
  개체(`w_place_<mapId>`) + `locatedIn`/`knows` 관계로 등록(`castSheetToWorldPatch`, `normalizeWorld` 통과). 사용자(origin user)·
  잠긴 개체는 덮지 않는다. diff 에 `eventsModified`·`worldEntitiesAdded` 가 잡혀 제안·감사·되돌리기가 다른 쓰기와 같다.
- 실패(JSON 깨짐·검증 2회 실패·툴 거부)는 **재킥**: 감사 `npc-cast:failed`, 오케스트레이션 메시지 "HARNESS: 대사 없는 NPC N명…
  place_npc {id, dialogue} 로 직접 쓰라" 를 넣고 최종 응답 분기에서 라운드를 한 번 더 돈다(턴당 1회). 성공은 `npc-cast:applied`.
- 데모/샘플 콘텐츠(`src/editor/content/*`, `src/project/defaults/dewVillageDialogue.ts`)는 저작된 게임 데이터라 건드리지 않았다.
- 테스트: `test/npcCast.test.ts`(순수 검증·세계관 패치), `test/npcCastTools.test.ts`(대기 페이지·residents·friendshipLines·castle·
  author_npc_cast), `test/npcCastSession.test.ts`(훅 성공/재킥). `aiEventPageSemantics` 의 "still greets" 케이스는 새 계약으로 바꿨다.

## 「이 세계」 캐논은 문장 3채널에 강제된다 (2026-09-04)

`worldCanonContext.worldCanonPromptSection`(「이 세계(세계관 고정)」 블록)은 메인 어시스턴트 컨텍스트의 예산 밖 고정분
(`contextBuilder.withWorldCanon`)이었지만, 정작 문장을 쓰는 3채널에는 닿지 않았다. 공유 검사
`findWorldCanonAbsenceHits`(absences 부분일치, 빈 캐논→`[]`)로 세 채널에 주입+검증을 걸었다:
- NPC 캐스트 라이터(`ai/npcCast`): `CastContext.worldCanon`(`WorldCanon | undefined`, required)에 캐논 전문 + 시스템 금지줄,
  `parseCastSheet`가 이름·역할·요약·전 라인 금지어 검사 — 히트 시 재킥. 호출부(`assistantSession.authorPendingNpcCast`)는 `project.worldCanon` 전달.
- DB AI 생성(`editor/aiDatabaseGeneration`): `buildRecordPrompt(kind, brief, names, canon?)` 시스템 주입,
  `parseGeneratedRecord(kind, raw, canon?)`가 name+원시 description 검사 — 적 스키마에 description이 없어 필터 뒤가
  아니라 **원시 응답 기준**이다. `generateDatabaseRecordWithAi`는 `project.worldCanon` 전달.
- 이벤트 Assist(`ai/eventCommandAssist`): `buildEventAssistPrompt`에 캐논 섹션, `parseAndValidate`가 text body·화자·
  선택지 질문/문구·숫자 입력 안내·여관 인사/질문·killPlayer 메시지·엔딩 제목/본문 (중첩 fork/choices/loop 포함,
  `commandBranches` 순회) 금지어 검사 — 자가수정 루프가 고친다. 비노출 필드(label 이름 등)는 검사하지 않는다.
- 셋 다 빈 캐논이면 블록도 검증도 없이 기존과 동일. 테스트: 각 파일의 "worldCanon 강제" describe.

## 마을 설계서 (2026-09-05)

author_village와 buildVillageDomain이 DB 설계서의 고정값·집 수 범위·집 재료/층수 호환성을 시공 전에 검사한다. 기본 설계서가 있으면 ID·집 수 생략이 가능하다. 상세 계약과 경계는 [마을 설계서](village-design.md).

## 저수준 이벤트 입력은 명령 위치를 검증한다 (2026-09-05)

`upsert_event`의 `event.trigger.commands` 또는 `event.pages[n].trigger.commands`는 `invalid-args`로 거부한다.
명령은 trigger와 같은 객체의 `commands`에 둔다. 검사는 입력 patch를 병합·정규화하기 전에 수행한다.
실제 JRPG 재실행에서 잘못 중첩된 transfer를 도구가 무시하고 빈 commands로 저장해 던전 귀환이 사라졌기 때문이다.
`test/toolsMapManagement.test.ts`는 두 잘못된 위치를 모두 거부하고 기존 귀환 이벤트가 그대로 남는지 검증한다.

2026-09-06 R5: `schemaShapes.ts`의 실행 명령 enum은 `COMMAND_KINDS`만 노출한다.
아이템 차감은 `{kind:"changeItem",itemId,op:"-=",amount:1}`, 스위치 대입은
`{kind:"setSwitch",switchId,value:true}`, 아이템 조건은 `{kind:"item",itemId,present:true}`,
엔딩 호출은 `{kind:"triggerEnding",endingId}`(ID 생략 시 조건 선택)다. `op`/`endingId`/`present`를
선언하며 `find_tools`도 같은 등록 스키마를 반환한다. 다형 `value`는 거짓 `type:"string"` 대신
타입 제약 없이 필드를 노출하고 kind별 boolean/number/"toggle"/변수 피연산자를 설명한다.
이는 provider의 union type 및 oneOf/anyOf 금지를 유지하기 위한 경계 표현이며, 실제 타입·필수 값은
기존 컴파일러/shape 검증기가 검사한다. `test/aiCommandSchemaContract.test.ts`는 컴파일·직렬화 보존,
잘못된 명령/누락 조건 값의 원자적 거부, 참조 조회 선행을 검증한다. 실모델 복구·플레이 증명은 별도다.

2026-09-06 R10: `upsert_event.event.pages`는 `NATIVE_EVENT_PAGE_SCHEMA`이며 SimplePage 컴파일 경로가 아니다.
대사·선택·효과는 `page.commands`에 넣고, 선택 명령은
`{kind:"choices",options:[{text:"선택",branch:[{kind:"changeItem",itemId,op:"-=",amount:1},{kind:"triggerEnding",endingId}]}]}`다.
`page.choices/lines/showText/messages/text/face` 및 `graphic.query/textureKey/characterIndex`를 제출하면
병합 전에 `invalid-args`와 네이티브 수정 JSON 예시로 원자적 거부한다. 그래픽은 `graphic.sprite:{type,id}`를 사용한다.
기존 이벤트에서 생략한 최상위 필드는 정규화도 하지 않는다. `pages`를 제출하면 배열 전체 교체이며,
제출된 페이지의 필수 필드 보완과 R5 명령 검증은 유지한다. `place_npc`/`make_villager`의 SimplePage 컴파일은 그대로다.
회귀: `test/aiNativePageContract.test.ts`는 실제 round2 출구 입력 거부, 예시 재호출, 직렬화 후 선택·열쇠 1개 차감·
기록된 epilogue·`returnToTitle`, 취소 무효과, 생략 페이지 보존과 고수준 컴파일을 검증한다. 실브라우저 완주/원격 재로드는 별도 게이트다.

2026-09-07 R14: `list_resources(kind:"charset")`와 `list_npc_graphics`는 기존 필드·사용자 라벨/태그를
유지하면서 `nativeGraphic:{sprite:{type:"bundled",id},direction:"down",pattern}`을 추가한다.
이 객체를 `upsert_event.event.pages[n].graphic`에 그대로 넣는다. `pattern`은 characterIndex가 아니라
시트 프레임이며, 기존 `charsetFrameIndex`로 계산한 슬롯 0~7의 아래방향 정지 프레임은
25,28,31,34,73,76,79,82다. 작은 pattern 값도 슬롯으로 재해석하지 않는다. 고수준 SimplePage 컴파일과
카탈로그 라벨은 바꾸지 않는다. `test/nativeGraphicDiscovery.test.ts`는 두 조회 → 네이티브 업서트 →
직렬화/재로드 → 실제 `renderTiles`의 sprite 생성 인자를 독립 프레임 표와 대조한다(8슬롯·두 행·네 방향).

2026-09-22: 라벨이 있는 차셋 칸마다 `src/assets/charsetAppearances.ts` 의 아래 방향 정지 프레임 문장이 붙는다.
`list_npc_graphics` 는 `appearance`, `list_resources(kind:"charset")` 는 `description` 으로 그대로 돌려준다.
문장에 있는 두 글자 이상 낱말은 라벨·태그보다 낮은 점수로 검색에도 걸린다. 라벨 문자열 자체는 바꾸지 않는다.

2026-10-04: GIF 공방의 현재 사람 남김도 `sharedCharacters.ts`를 통해 두 검색에 포함한다. 작업자 설명의 이름·역할·의상·외형·태그를 검색하며 `nativeGraphic.sprite.type`은 이 그림에 한해 `uploaded`다. 고정 자산 ID와 0번 칸의 `pattern:25`를 사용한다. 고수준 NPC/동료 컴파일과 수동 그림 선택도 같은 uploaded 유형을 쓴다. 없는 나이를 추정하지 않는다. 폐기/되돌리면 다음 카탈로그 로드에서 검색 후보에서 제외하고 기존 프로젝트의 이벤트·그림은 유지한다. 상세 계약은 `charset-actor-harness.md`.

## 보물상자는 노출된 수면을 거부한다 (2026-09-05)

`place_chest`는 요청 좌표와 자동 착지 결과를 모두 검사한다. 물 판정은 현재 타일셋의
`roleCapabilities(...).terrainTag`를 사용하고, 메타가 없는 기본 칩셋에만 칩 번호 폴백을 적용한다.
통행 가능한 O 상층 다리는 허용하지만 ★ 장식은 하층 물을 가리지 않는다. 벽감의 인접 조사 예외는 유지한다.
`test/treasureChestPlacement.test.ts`가 물·다리·다른 타일셋·자동 착지를 검증한다.

## 모험 저작 완료와 재시도 (2026-09-05)

Final-artifact assessment (2026-09-06, R12): `agentVerification` adds
`evaluate_game_quality` for authored endings and repeats earlier quality checks at
completion. `AssistantSession` assesses the current draft independently of the
once-per-layer sweep, including tool/token-budget termination. Its
`completion_assessment` event and `TurnResult.completionAssessment` retain the
acceptance snapshot (including R7 field diagnostics), adventure structure/icon/
image gaps, current check results, and unresolved verification findings together.
The same combined state reaches the model before bounded repair selection and is
composed into one terminal report, never replacing one failure category with another.
Repairing one category does not reset promises/baselines or replay applied milestones.
Missing `triggerEnding` invocation requests content repair; general advisory lint
does not become a fatal gate. Static checks and persistence receipts remain distinct
from actual playthrough proof.

의도 선언의 선택적 `adventure`(village/dungeon/party/battle)는 전체 모험 저작 요청에만 붙인다. 단순 NPC 추가·질문·DB 시드 요청에 키워드로 덧붙이지 않는다. 세션은 선언을 자동 계속과 계획 교체 뒤에도 보존하고, 최종 경로 양쪽에서 `adventureCompletionProblems`를 실행한다. 구조 타일 없는 시작 마을, 도달 가능한 탐험 맵 전이·전투 연결 부재, 시작 파티/합류 부재를 보완 지시로 돌려주며 4회 뒤에도 미완성이면 완료 응답을 대체한다. 최종 쓰기 뒤 모든 맵 전체 show_map_region 조회와 저작 아이템 아이콘도 요구한다. 이것은 정적 최소 조건이며 페이지 조건·미술 완성도·재미를 증명하지 않는다. 출하 런타임과 직접 시각 검사는 별도로 한다.

place_npc는 NPC의 name을 페이지 제목과 분리해 저장한다. 이름 없는 재시도는 가까운 동명 이벤트를, 같은 명시 ID는 해당 이벤트를 재사용하며 위치·일정을 보존한다. 다른 명시 ID는 의도적 복수 배치다. 새 착용 장비는 upsert_equipment를 써야 하며 upsert_item의 레거시 장비 종류 신규 생성은 거절한다(기존 레거시 수정은 허용). 저수준 text.body의 문자형 역슬래시+n은 실제 줄바꿈으로 고치도록 거절하되 배우 이름 제어문자는 유지한다.

모험 보완 검사는 도달 가능한 보물/전투 이벤트 및 시작 맵 복귀 전이를 요구하고, 상호작용 이벤트의 타일 통행·접근을 검사한다. 던전 외형은 `list_dungeon_room_themes` → `run_dungeon_room_pipeline`로 저작하도록 안내하며 기존 맵 무단 교체는 금지한다. 이 검사는 동굴 미술을 자동 인증하지 않는다. 전체 맵 시각 조회는 반환 영역 기준으로 합산한다(1회 최대 24×24).

`set_project_settings({startActorIds})`는 system 메타데이터와 `project.session.partyActorIds` 시작 상태를 함께 갱신한다. 런타임 `startSession` 및 모험 완료 검사는 `startStateOf(project)`를 정본으로 읽는다. system만 4인으로 바꿔도 실제 플레이가 1인으로 남던 오류를 저장/재로드/새 세션 테스트로 보호한다.

NPC 고수준 commands의 `text.lines`는 실제 줄바꿈을 포함한 `text.body`로 정규화한다. 저수준 text 명령의 body 누락은 거절한다. 맵 충돌 검사는 스프라이트가 있는 NPC/상자의 막힌 바닥을 검사하며, 타일에 부착된 투명 조사 이벤트는 인접 접근을 허용한다.

선언된 adventure 계약의 도구는 `adventureToolNames`에서 실제 호출 스키마로 승격되어 첫 실행부터 노출된다. 안내문에서 언급만 하고 도메인 쿼터에 숨기는 것을 금지한다. 조건 kind 누락 오류는 실행 가능한 selfSwitch/switch 예시를 반환한다.

시각 재검증에서 장비 아이콘 누락이 발견돼 모험 완료 검사의 저작 레코드 추적을 items와 equipment로 확장했다. 두 컬렉션의 동일 ID도 따로 추적한다. 그림 없는 장비를 생성하고 완료라고 답하는 통합 회귀를 유지한다.

## 실제 이미지 입력 보존 (2026-09-07)

`scripts/lib/ohMyPiPiAiRuntime.ts`의 `openaiToContext`는 사용자 메시지의 텍스트와
`image_url` 순서를 보존한다. PNG/JPEG/WebP base64 data URL을 pi-ai의 이미지 블록으로
변환하며 바이트를 텍스트 요약으로 대체하지 않는다. 잘못된 base64, 지원하지 않는 MIME,
원격 이미지 URL과 잘못된 detail 값은 HTTP 400 입력 오류로 거부한다.

이전 구현은 `textOf`로 이미지 부분을 버렸다. HTTP 200과 그럴듯한 외형 설명만으로는
이미지를 실제로 전달했다는 증거가 아니다. `test/ohMyPiVision.bun.test.ts`가 바이트·순서,
실제 pi-ai 직렬화와 worker의 잘못된 입력 거부를 검증한다. 실제 제공자 검증에서는
서로 다른 단색 이미지가 구분되는지 먼저 확인한 뒤 원본 그림을 전달한다.
몬스터 카탈로그의 원본 해시와 관측 근거는 `src/assets/monsterCatalogReview.json` 및
`output/evidence/monster-catalog/README.md`를 참조한다.

## Physical tile passage exposure (2026-09-08)

`set_tile_passability({tilesetId?, tile, passable})` is an active native write tool
again. `V1_TILE_SUPERSEDED` no longer redirects this technical primitive to the
hidden `propose_tile_vocabulary`, whose semantic items cannot express passage.
The full `toOpenAiTools` catalog, capability index and ordinary `find_tools`
(exact name or `특정 타일 통행`) now reach the same registered setter.

This edits one tileset chip's four direction flags together, affecting every map
using that chip, not a selected map cell. It does not author vocabulary, names,
roles, groups, layers or generic metadata. Semantic teaching and superseded
painting tools remain hidden. The native setter and its existing persistent
passage metadata/provenance are unchanged: `markUserTileRuntimeMetadata` records
the passage override so reload/harness seeding cannot silently undo it. Those
native user-origin metadata flags are not a new approval or acceptance receipt.
Normal argument validation, detached dispatch, ask-mode refusal, transaction
ownership and acceptance/application checks are unchanged.

`test/tilePassabilityExposure.test.ts` covers real catalog/discovery schemas,
normal session dispatch in both directions on a three-chip fixture, unrelated
project/meta equality, native refusals and JSON/harness persistence. The offline
session fixture stops after dispatch; it neither applies to a live project nor
claims final acceptance. Real AI repair and final build/gates remain parent-owned.

## NPC 자율 이동 아키타입 추론 (2026-09-17)

`place_npc`/`make_villager`의 `movement` 생략 시 이름으로 추론한다(명시 우선).
구현: `src/editor/tools/eventTools.ts`의 `inferNpcMovementArchetype` + `resolveNpcMovement`.

- 추격/습격/매복/스토커 → `approach` (플레이어에게 다가옴)
- 상점 주인·문지기·간판·안내 + `isShopRoleNpcName` → `fixed` (대화 거점)
- 아이·행상·떠돌이·동물(개·새는 독립 단어일 때만) → `random` (배회)
- 그 외 모호 → `fixed` (오판 비용 비대칭: 통로 막힘 방지)
- 추론 결과는 `diff.warnings`에 기록 ("이동 추론 → random(배회)…") — 모델이 다음 호출에서 명시하도록 유도
- `movement` enum에 `approach` 추가 (`fixed|random|approach`)
- `place_battle_blocker`에 `fightMovement` (`fixed|random`, 생략 시 fixed) 추가 — "길을 지키는" 원형 유지 + 순찰 옵션
- **작은 일 한 호출 (2026-11-11):** `place_chest` `contents.count`(수량, 기본 1) · `place_savepoint` `mode:"heal"`(저장 없이 회복만) · `configure_npc_patrol` `type:"random"|"fixed"`(어느 NPC 에나 — 움직임만) · `set_map_properties` 는 맨 위 `disableSave`/`disableTeleport`/`disableEscape` 도 받는다(그 깃발 하나만) · `set_session_start` 는 채워 보낸 빈 값(`gold:0`·`inventory:{}`·`partyActorIds:[]`)에 시작 상태를 지우지 않는다. 근거·증거는 `openwiki/assistant-v2.md` 「한 호출로 끝나야 할 작은 일 여섯」.
- `make_hunting_ground`의 `chase` 생략 시 기본값 `true`로 변경 (명시 `false` 존중) — 보이는 몬스터는 추격이 자연스러움

Acceptance 게이트 완화 (`src/ai/assistantAcceptanceEvaluation.ts`):
이전에는 `movement ≠ fixed` 이벤트 하나라도 있으면 reachability 전체를 포기
(`conditional-movement-unsupported`)해 모델이 fixed만 고르는 인센티브가 됐다.
이제는 이동형을 정적 차단자에서 제외하고, 시작 셀에 from/to가 겹칠 때만
`cell-moving-event-start` 실패. 프롬프트(`src/ai/eventPageSemantics.ts`)도
"생략 시 fixed"에서 "생략 시 아키타입 추론"으로 갱신.

Tests: `test/npcMovementInference.test.ts` (8건).
런타임 증거: `scripts/qa/runtime/npc-movement.probe.mjs` + `verify-shots/runtime-qa/npc-movement/`
(배회 NPC 4명 전원 이동 확인, before/after PNG).

런타임 증거 디렉토리 분리 (2026-09-17):
`npc-movement` 시나리오 하네스 실행과 probe 직접 실행은 같은 `verify-shots/runtime-qa/npc-movement/`를
쓰면 서로 덮어쓴다(실측). probe는 `QA_OUT_DIR=verify-shots/runtime-qa/npc-movement-probe`로 분리 실행한다.
하네스 쪽은 플레이어 고정 + NPC 배치 차이 샷 2장, probe 쪽은 스프라이트 좌표 직접 판정(results.json) + before/after PNG.

## Full RPG first-turn foundation (2026-09-19)

A request such as “중세 게임 RPG를 만들어줘” is a cross-domain authoring request.
The intent declaration now opens the world, database, system, map and event domains
even when the model's short `tools` list omits one of them. The adventure preflight
catalog includes `read_project_wiki`, `set_world_canon`, `upsert_character_profile`,
`upsert_actor`, `list_resources`, `upsert_equipment`, and `set_project_settings`.
The expected order is world canon → named character profiles → protagonist actor
appearance/loadout → database → maps/events → playable verification. `upsert_actor`
must set real `faceResourceId`, `characterResourceId`/`characterIndex`, battle graphic,
and `initialEquipment`; creating a weapon record alone does not equip it.

`set_world_canon` stores the concise world backbone (premise, era, tone, technology
ceiling, absences, and power/gods/death/money laws) as a partial merge in
`Project.worldCanon`. Full adventure declarations may opt into `world`, `characters`,
and `appearance`; the completion report then calls out missing lore, profiles, or
starting-party appearance instead of silently accepting map-only output.

## Party, actor appearance, and event-linked inventory tools (2026-09-19)

`set_party({scope:"start",actorIds})` is the narrow party facade. It validates every
actor id, rejects duplicates, writes both the authoritative `system.startActorIds`
and the current session party, and permits an explicit empty list. `scope:"session"`
only changes `session.partyActorIds`; it does not rewrite a future New Game. The
older `set_project_settings({startActorIds})` and `set_session_start({partyActorIds})`
remain compatible routes for combined settings/test setup. Runtime join/leave still
uses an event `changeParty` command; `add_companion` is only a visual follower.

`upsert_actor` now exposes the actor's shared `appearanceId` and charset
`characterIndex` (0–7) in addition to face, charset, and battle resource ids. A
shared appearance id must exist in the character appearance catalog or the write is
rejected; normalization preserves the selected slot. `delete_character_profile`
removes only `Project.characters[characterId]` and never deletes the actor or event.

`adventureCompletionProblems` treats a referenced shared appearance's face and
charset as satisfying the start-party appearance contract; a direct face/charset
pair is not required when the shared record supplies both.

## Opening, game-over, and audio discovery tools (2026-09-19)

The opening route is live through `get_opening`, `set_opening`, `edit_opening`,
`list_opening_media`, and `generate_opening_image`. `recommend_bgm` and
`get_audio_resource` are registered system tools, so the assistant can search
music by scene or mood and then inspect the full description before assigning a
`musicResourceId`. The audio tool family was previously implemented but missing
from the central registry; registration is required for model tool calls.

`create_map` / `generate_map` automatic BGM uses those same descriptions.
`recommendMapBgm` matches the map name (and `generate_map`'s theme, when the name
has no hit) against each track's title, category, tags, catalog brief, and
listening draft. A project `audioDescriptions.music` override replaces that
draft for the track. Seamless loops are still preferred, and an unmatched name
falls back to the field category instead of scanning the whole catalog.

2026-10-04 실제 첫 제작의 ZIP 확인에서 기본 `기억의 길`이 미설치 곡을 고르는 실패를 발견했다.
자동 추천의 후보·루프 폴백·스타터 폴백은 설치/CDN 가용성도 확인한다. 팩이 비었으면 코어 RTP
`easyrpg-music-field-1`을 쓴다. `create_map`, `set_map_properties`, `set_project_settings`의
명시적 미설치 카탈로그 BGM 쓰기도 거부하고 `recommend_bgm`으로 재선택을 안내한다.

Game-over now has an AI route as well: `get_game_over` reads `system.gameOver`,
`set_game_over` writes its title/message/button labels and background resource,
and `generate_game_over_image` creates a clean 16:9 backdrop. Generation returns
a resource id; the assistant must connect it with `set_game_over` so the image is
actually used. Background validation shares the cinematic `still` catalog and
accepts existing game-over, backdrop, title, picture, and uploaded resources.

Items and event effects already have typed routes. `set_session_start` seeds the
new-game gold/inventory state, while `upsert_item` and
`upsert_equipment` author the records; `upsert_event` commands use canonical
`changeItem`/`changeGold`/`changeParty`/`setSwitch`/`choices` branches; `place_chest`
and `place_storage_chest` package one-time loot and inventory changes; `make_villager`
and `set_shop_stock` author shop interactions; `define_quest`/`verify_quest` connect
items, switches, maps, and rewards. New RPG authoring must read the real item,
actor, and event ids before writing references, then verify the interaction with a
walkthrough rather than treating a successful tool call as runtime proof.

## 범용 이미지 에셋 생성 (2026-09-19)

`generate_image_asset`는 특정 화면에 묶이지 않은 이미지 저작 경로다. `kind`는
`picture`(아이템·소품 아이콘), `title`(타이틀 아트), `backdrop`(맵·전투 배경),
`monster`(몬스터 스프라이트) 중 하나이며, 이미지 안의 글자·로고·UI·워터마크는
금지한다. `monster`에는 구체적 외형 `tags`가 필요하며 이름·태그·설명도 몬스터
메타데이터로 함께 저장한다. 생성 결과는 자동으로 `upsert_resource`에 등록되고 반환된 `resourceId`를
`upsert_item.iconResourceId`, `upsert_enemy.monsterResourceId`,
`set_title_screen`, `set_game_over` 또는 해당 이벤트 그래픽 필드에 연결한다.
오프닝과 게임오버의 전용 생성 툴은 각각의 화면 설정과 연결 검증을 유지하고,
일반 에셋 생성은 여러 데이터베이스 레코드에서 재사용할 수 있는 리소스를 만든다.

**`pixel:true` (2026-10-16, kind=picture 만):** 도트 아이콘·소품을 이미지 모델이 아니라 설정의 «도트 저작 모델»(텍스트)이 32px 격자로 찍어 투명 PNG 로 만든다
(용도 `chat-pixel-art`, `src/editor/imageAssetGeneration.ts` → `src/ai/dotTextArt.ts`). 생략·false 는 종전 그대로 이미지 모델이다. 다른 kind 와 쓰면 `invalid-args`.
같은 날 컷신 `generate_cutscene_art role:sprite style:game` 도 도트 저작 모델로 옮겼다 — 근거·결정 5건은 `openwiki/editor-ai-panel.md` 「이미지 용도 분리 → 결정 (2026-10-16)」.

## Feature16 combat and climate authoring tools (2026-09-21)

`upsert_skill` exposes formulas, crit, hit sequences, turn cooldowns and action profiles.
`upsert_enemy` exposes expanded conditions and conditional drops. New nested inputs
are validated before normalization: invalid formulas/condition kinds/array overflow
are rejected atomically. Partial action updates preserve omitted values; top-level
`clearActionSkill`, `clearActionFieldStatus`, `clearActionItemCost` explicitly clear.
`set_map_properties` accepts climate or clearClimate. Drop item and condition state/
switch references participate in load validation, deletion guards and switch rename.
Tests: `feature16AiToolIntegration.test.ts`; schemas: `combatAuthoringSchemas.ts`.
## 마을 시공 후 완료 계약 (2026-09-21)

`author_village`의 집 수는 기본 DB 설계서가 채울 수 있다. 고정 숲 없음 설계서에는
`forestDensity`를 넣지 않는다. `resolveVillageContract`가 평문 단일 마을 요청의 수량과
대상/bounds를 먼저 고정하고 facade와 같은 DB resolver를 쓴다.

빌더 결과의 `village.residentEventIds`는 NPC 배치 전후 이벤트 ID 차이,
`village.doorFronts`는 이번에 만든 집의 실제 문앞 좌표다. 계약 완료 검사는
이 증거로 대사와 통행을 검사하며 ID 접두사나 전체 맵의 미감 점수에 의존하지 않는다.
`residents[].lines`로 대사를 한 번에 넘기거나 같은 Agent가 `author_npc_cast`로 보충한다.
무언 주민 요청과 주민 0명은 대사를 강제하지 않는다.

`evaluate_village_look`는 미감 참고 도구로 남는다. 단일 마을 계약 경로에서는 그 점수를
필수 완료 조건으로 쓰지 않는다. 옛 explicit/team 경로의 `inspectPiVillageCompletion`과
혼동하지 않는다. 복합 작업까지 이 계약으로 전환한 것은 아니다.

공개 평가 안내는 `find_tools`로 실제 수정 도구를 찾도록 한다. `plant_tree_clusters`,
`revise_village_plan`, `run_village_pipeline`은 내부 호환용이며 Pi에서 노출·복구되지 않는다.
재시공이 필요해도 사용자 범위와 DB 설계서를 유지한 `author_village`를 사용한다.
평가를 통과하려고 고정 설정을 바꾸거나 전체 맵 재시공을 임의로 허가하지 않는다.


## 타일 참고문서 선행 조회 (2026-09-21)

[타일셋 참고문서](tileset-reference-documents.md): 프로젝트 소유의 용도별 MD·이미지, 파생 타일셋의 원본 공유, Pi/레거시 AI 전달 확인, 저장·내보내기 계약.
빈 시작 맵 전체 시공에서 예전 좌표가 고립되면 `restoreExistingTargetStart`가 검증된 새
시작점을 유지한다. 기존 콘텐츠 또는 bounds 요청은 이 예외가 아니다.


### 저장된 AI 계획 본문 조회 (2026-09-23)

present_doc로 저장한 aiDocuments를 list_ai_docs로 찾는다. 목록은 본문을 반환하지 않는다. read_ai_doc(documentId, blockIndex=0, offset=0)로 블록당 최대6000자를 읽고 nextOffset 및 blockCount까지 순회한다. markdown 원문/나머지 블록 JSON을 반환하며 실행하지 않는다. 조회는 프로젝트 불변이며 없는 ID와 잘못된 정수·범위는 오류다. 공용 타일 참고문서는 계속 read_tileset_reference를 쓴다.

### 호스트 공용 DB 참고문서 갱신 (2026-09-23)

브라우저 편집기 부팅 시 팀 인증 후 `/__oprn/shared-tile-references`를 조회한다. 서버는
호스트의 `OPRN_SHARED_CONTENT_SQLITE`(기본 XDG data/oprn/shared-content.sqlite)를 읽기 전용으로 열며
프로젝트 ID로 필터하지 않는다. GET 전용이며 팀 인증/동일 출처 검사를 기존 호스트와 공유한다.
`store.normalizeCurrentProject`의 `sharedTileReferences` 단계는 설치된 `shared_` 타일셋의
ID·타일 크기·열 수·개수·업로드 이미지 ID와 SHA256이 모두 맞을 때 참고문서 카테고리만 갱신한다.
맵·타일 픽셀·충돌·미설치 타일셋은 변경하지 않고 프로젝트 전용 카테고리는 유지한다.
외부 asset ref의 byte SHA와 인라인 dataURL의 SHA 경로를 각각 지원한다. 기하/그림이 다르면 건너뛴다.
갱신은 기존 정규화의 변경 계측·저장 경로를 따른다. 공용 DB 변경 후 프로젝트를 다시 열어야 반영되며,
진행 중인 조수 실행의 문서 판독 증거를 무효화하는 실시간 변경은 하지 않는다.
HTTP 경로가 없는 환경(현재 Electron 직접 실행 등)은 저장된 문서를 유지한다. 공유문서 자동 갱신은
현재 로컬/팀 웹 호스트 경로에서 제공하며 다른 실행 경로까지 지원했다고 보고하지 않는다.

부팅 경로 (2026-09-26): 부팅은 이 응답을 기다리지 않는다. 편집기가 뜬 뒤 `store.applySharedReferenceRefresh()` 가
보강할 타일셋이 있을 때만(`sharedTileReferencesTouch`) 시스템 변경으로 적용하고 자동저장한다. 팀 호스트 응답은
참고 이미지를 `/__oprn/shared-content/image/...`, 지역 미리보기를 미리보기 주소로 바꾸고 gzip 해서 카탈로그 판본마다
한 번 만든다(`encodedSharedTileReferences`). 워커(`piAgentRuntime`)는 인라인 원본 `readSharedTileReferences()` 를 쓴다.
실측: 원본 183MB 를 매번 4.7s 에 만들어 10s 제한을 넘겨 항상 실패했고 팀 호스트 부팅이 10s 늘었다.
지금은 19.6MB, 캐시 응답 1ms.


## 실제 타일 규칙 수정 도구 노출 (2026-09-23)

`set_tile_rules`는 활성 도구다. `propose_tile_vocabulary`는 어휘 승인 제안이며 기존 타일의 priority·통행·지면 규칙을 즉시 수정하는 대체재가 아니다. V1_TILE_SUPERSEDED에 넣으면 getTool에는 존재해도 LLM 스키마에서 사라져 공용 문서의 조립 절차를 실행할 수 없다. 레이어 수정의 confirmedByUser 검사와 잠긴 항목 보호는 유지한다. 실제 요청이 레이어 정정을 승인한 경우에만 사용한다. 수정 후 홈 레이어와 실제 lower/upper 배열을 재조회하고, 적용·저장 표시만으로 성공 판정하지 않는다.


### 타일셋별 맵 의미 조회 (2026-09-23)

`get_map_region`의 물·나무·벽 상수는 합본 마을과 호환된 번들 그림에만 적용한다. 커스텀 그림에서는 실제 타일셋의 category/role/팔레트/그룹 정보를 사용하고, 물 role이 없으면 타일 번호만으로 물이라고 추측하지 않는다. ASCII 격자와 water.bounds는 동일한 판별을 쓴다. LPC 실내의 침대·가구를 기본 칩셋 번호와 겹친다는 이유로 물로 반환하던 오류를 교정했다. `isMapWaterTile(number)`는 기존 합본 마을 저작기용 숫자 함수이며 새 커스텀 타일 조회에 단독 사용하지 않는다.

## Pi 완성 맵 이미지 반환 경로 (2026-09-23)

기존 `show_map_region`의 활동 썸네일은 사용자 UI용이었다. Pi 어댑터는 배열 텍스트만 반환하여
조수가 새 맵을 봤다는 근거가 되지 않았다. `read_tileset_reference` 이미지 전달과 별개다.

`piAgentRuntime`은 이제 현재 초안 사본을 `piRenderBroker` → `render_request`로 보내고,
브라우저 `piAgent/client`가 `renderPiMapImage`로 그린 PNG를 인증된 `/v1/agent/render`로 돌려준다.
PNG는 도구 결과의 image content에 붙어 다음 모델 호출로 전달된다. 검토/읽기 전용 실행도 같은 경로다.
적용·저장 승인과 무관하며 store의 현재 맵을 바꾸지 않는다. 변하지 않은 무거운 키는 최초 요청
프로젝트를 기준으로 생략·복원한다. 초안 atlas는 명시적인 프로젝트에서 읽으며, 읽을 수 없으면
기본 칩셋으로 대신하지 않는다. 일회성 요청 ID는 완료·취소·45초 시간 초과 후 폐기된다.

현재 PNG 경로는 기존 렌더러가 정확히 지원하는 타일/이벤트에 한정한다. 다중 타일 스택,
쿼터 합성은 정확한 렌더링을 보장할 때까지 명시적으로 오류를 반환한다.
초안 graft는 해당 프로젝트 사본의 atlas와 업로드 소스 URL을 먼저 고정한 뒤 전체 합성한다.
번들 소스는 번들 카탈로그에서 읽고, 현재 편집기 store나 미리보기 bake 캐시로 대체하지 않는다.
소스 누락·합성 실패·5초 시간 초과는 unavailable로 반환하며 부분 합성은 검수 근거로 인정하지 않는다.
`scripts/qa/tool-image-snapshot.mjs`는 같은 소스 id의 빨강→파랑 교체와 누락 반려를 실제 브라우저 픽셀로 확인한다(합성 fixture).
일반 네이티브 LPC 오토타일 변형은 완성 타일로 그린다. 오류를 시각 검토 완료로 보고하지 않는다.
`map.image.delivered`는 도구 응답에 PNG를 포함한 증거이며 모델의 미적 판단이 옳다는 증거는 아니다.

회귀: `test/piAgentMapImages.bun.test.ts`는 실제 Agent 루프의 다음 모델 호출에서 image content를
검사한다(스크립트 모델, 외부 LLM 아님). 실제 Gemini 호출과 브라우저 전달은 별도 확인한다.

실호출 증거(작업 전용 호스트): Gemini 3.8 Flash/high가 주택08을 조회한 응답에 PNG base64
49,472자가 포함됐고 이어 색·위치·가구 관계를 설명했다. 기존 맵 배열은 불변이었다.
단, 칸막이 끝의 정상 2행 벽면을 잘못 깔린 바닥으로 오인했다. 이미지 전달 성공은
설계 이해나 비평 정확도의 보장이 아니며, 단면 배열·통행 증거와 대조해야 한다.

`tile_query`의 `tile_info`와 `palette`도 동일 선택자 규약(명시 tilesetId → 명시 mapId → startMap)을
따른다. 이 두 분기만 기존 v1 기본값에 맡겨 실내 맵 ID를 줘도 combined-town 번호를 해석하던
누락을 실제 Gemini 수정 호출에서 발견했다. `test/tileQueryBoundaries.test.ts`의 선택자 우선순위와
없는 명시 맵 회귀가 이를 잠근다. LPC 138/139 조회의 직접 전후 재현으로 정정 확인.

## 공용 LPC 자료 정리와 지역·오브젝트 조회 (2026-09-23)

호스트 `shared-content.sqlite`의 `lpc-modified-native-interior`에 실전 지침, 전체 부품 사전,
하위/상위 예제 배열을 보관한다. 긴 제작 이력은 `interior-native-history`로 분리한다.
공용 `structureKits` 20종(native32 가구18·러그2)과 `regionReferences` 2종(소형주택·민박),
실제 원본 `maps`/`previews`를 함께 등록했다. 사례는 감독 보정이 포함된 정적 배치 참고이며
독립 설계·미적 정답·출입 이벤트를 보증하지 않는다.

`sharedTileReferencesSqlite`는 공용 문서와 함께 선택적으로 공간 카탈로그를 읽는다.
`sharedSpatialReferences`는 프로젝트와 무관한 지역 목록/원본 배열을 보유하며 브라우저와
Pi worker 모두 로드한다. `read_region_reference`의 목록/페이지 조회 및 지역 UI가 같은 자료를
쓴다. 신규 프로젝트에는 누락된 공유 타일/asset을 설치한다. 기존 프로젝트에는 atlas 신원 확인 뒤
공용 예약 ID의 문서/킷만 갱신하며 tile priority/passability와 맵을 덮어쓰지 않는다.

오브젝트 공용 카드의 복사는 일반 section-kit 복사를 사용하여 하위 받침과 상위 부품,
32px 기하를 유지한다. 사용자 사본은 새 ID로 만들어 공용 갱신과 분리한다. 속성의
「조립·배치 규칙」에서 설치 면·접근·반복/마감 계약을 읽는다.

증거: `output/lpc-shared-organized-20260923/shared-proof.json`, 격리 작업트리의
`output/shared-spatial-catalog/probe.mts`. 새 프로젝트 설치, 기존 규칙/맵 불변,
두 지역의 전체 페이지 배열 일치, 가구 복사 레이어/크기 보존을 직접 확인했다.
전체 테스트 게이트와 운영 배포 확인은 별도이며 이 기록으로 대체하지 않는다.

### 공용 저작 장면 → 명시적인 복사 요청 (2026-09-25)

새 설계/직접 배치를 이 경로로 대체하지 않는다. 시스템 프롬프트와 도구 설명 모두
사용자가 저장 장면 복사/동일 재현을 명시할 때만 이 도구를 쓰도록 한다.

`sharedSceneTools.ts`의 `list_shared_scenes`(20개 페이지), `inspect_shared_scene`,
`build_shared_scene`는 설치된 공용 장소를 실제 맵으로 복사한다. `sharedSceneAuthoring.ts`가
전체 두 레이어·독립 타일셋/그림·events를 유지하고 내부 mapId를 재연결한다.
필수 revision/namespace/links로 낡은 카탈로그와 덮어쓰기를 거절한다.
`include`는 전이 목적맵 폐쇄, `omit`은 외부 전이를 가진 이벤트 전체 제외와 목록 보고,
`reject`는 외부 연결이 있으면 실패다. 모든 의존성과 착지 이동 가능성을 확인한 뒤 한 번에 적용한다.
기존 runner의 draft/commit/공간 계층 검증을 통과한다. 사용자 원본을 내려받거나 원격에 쓰지 않는다.

Pi는 find_tools로 발견한 뒤 장소/지역 자체의 `read_spatial_reference` MD/그림을 읽고 실행한다.
임의 번호를 선택하는 paint가 아니라 저장 예제를 복제하므로 타일 선택 선행 게이트는 적용하지 않는다.
후속 타일 변경은 원래 타일 참고문서 읽기 게이트가 적용된다. 반환 `tilesetIdMapping`과
사본 참고문서 첫 문서의 번호 대응을 따른다. 시작점 변경은 `setStart:true`일 때만 한다.

PAW는 기존46장소 + 학교28실 = 74장소. 도시 include는12맵, 학교 omit은4맵/외부출구1개 제외.
[사용 절차·배치 규칙·범위](../tiledata/pixel-art-world/AI-SCENE-AUTHORING.md).
자료 존재/결정론 검사/실제 모델 재현/임의 새 평면 설계를 같은 주장으로 합치지 않는다.
실제 모델7종류/21맵 생성, 별도SQLite 저장·재오픈, 실제player 전이32건의 근거와
실패한 관측기 시도는 [SCENE-AI-VERIFICATION](../tiledata/pixel-art-world/SCENE-AI-VERIFICATION.md)에 기록한다.

### 실내 직접 배치와 읽기 전용 검사 (2026-09-25)

`interiorPlacementTools.ts`의 `inspect_interior_layout`은 `interiorPlacementAudit.ts`를 호출한다.
mapId/wallMaterial/entry, 선택 rooms[{id,seed,doorways}]를 받는 read 도구다. 설치된 타일셋의
`direct-authoring/dictionary`에서 재료·단일 가구 배열·지지칸·천장47변형을 읽는다.
완성 맵 정답이나 자동 배치 코드는 없다. 조수가 직접 paint_tiles로 고친다.

천장 남단 아래 벽 전체/맵 밖 벽/미칠한 바닥/가구 조립·접지/벽걸이/엔진 통행/가구 조작면을 검사한다.
독립방은 rooms에 선언한 것만 검사한다. 문턱을 닫은 바닥 연결성(가구 무시)으로 현관 및 다른 방과
분리되는지, 폭1~2칸의 각 문이 공용 공간으로 직접 열리는지 확인한다.
모델이 독립방 선언을 빼먹거나 방 이름만 바꿔 요구조건을 축소할 수 있으므로 요청 조건과 별도로 대조한다.
도구 ok:true는 조회 성공이며 data.valid:false면 구조 오류다. valid:true도 밀도/좌석 수/미적 품질/
이벤트 성공 판정은 아니다. 128×128 이하, 단일 벽 재료, 스택 없는 맵만 지원한다.

직접 배치 관찰기는 완성 맵/장면 배열/래스터 킷/복사 도구를 제거한 빈 프로젝트에서 실제 runPiAgent를
호출한다. 65개 가구의 전체 배열은 부품 조립용이며 완성 방 좌표는 제공하지 않는다.
실패·감독 피드백·재검사·SQLite 재오픈 근거는
[직접 배치 검증](../tiledata/pixel-art-world/DIRECT-AUTHORING-VERIFICATION.md)에 분리 기록한다.

### 현대 맵의 PAW 전용 소재 선택 (2026-09-25)

`ai/modernTilesetPolicy.ts`를 일반 조수 지침과 Pi 시스템 프롬프트가 함께 쓴다.
현대/모던/modern/contemporary 맵 요청은 설치된 Pixel Art World 원본 및 공용 파생 칩셋만 쓴다.
기본 야외/마을·일반 실내 자동 생성 경로가 다른 소재를 고르게 하는 규칙보다 우선한다.
원본을 추가 배포하거나 자동 다운로드하지 않는다. 미설치이면 기존 외부 타일셋 다운로드/가져오기 UI를 안내한다.
새 설계를 완성 장면 복사로 대신하지 않는 이전 계약도 유지한다.

Pi 실행은 요청의 현대 표지+맵 용도(또는 현재 맵 스타일 변경), 기존 PAW 맵의 후속 맵 작업으로
전용 제약을 정한다. 명시적인 중세/판타지 전환은 후속 PAW 추론을 하지 않는다.
임의 자연어의 시대/부정/복합 요청을 모두 이해하는 의미 분석기는 아니다.
팀 하위 작업은 `modernTilesetOnly`를 상속하여 작업 재서술로 제약이 사라지지 않는다.
기존 forest 기본 `villageContract`는 현대 요청에서 만들지 않으며, 런타임도 낡은 계약을 적용하지 않는다.

실행 시작 때 PAW 식별자(`paw-`, `shared_paw_`, 공용 사본 이름)의 실제 설치 자산과
타일 크기/열 수/칸 수를 고정한다. 이는 기존 설치 카탈로그의 소속 판정이며 라이선스·출처 해시 검증을
새로 수행하는 보안 경계는 아니다. 설치 자체의 원본 검증은 기존 importer 계약이다.
`toolAdapter`는 각 쓰기 도구 실행 뒤 변경된 맵의 이미지/격자 규격이 이 목록에 속하는지 확인한다.
다른 칩셋의 맵 생성/타일·스택 변경/이미지 교체면 전체 도구 초안을 되돌리고 오류로 응답한다.
ID만 PAW처럼 바꿔도 시작 시 승인된 그림/격자가 아니면 통과하지 않는다. 같은 그림·격자의 사본은 허용한다.
팀 checkpoint 및 최종 병합에도 최초 팀 기준을 적용한다. 미설치이면 허용 시트0이므로 기본 칩셋 대체가 거부된다.
기존 무관한 맵과 이벤트만 수정하는 작업은 타일 변경으로 판정하지 않는다.
새 혼합 아틀라스는 기존 승인 시트가 아니므로 별도 준비/설치 없이 자동 승인하지 않는다.

이번 변경은 소재 선택 경로와 적용 차단이다. 이전 직접 배치의 식당/의원 성공·주택 실패를
새 성공으로 바꾸지 않으며, 새로운 실제 LLM 배치 실험은 하지 않았다. 전체 테스트/게이트도 실행하지 않았다.
현대 제작 턴의 초기 도구도 설치 목록/참고문서 조회→create_map/paint_tiles/실제 이미지/실내 검사로
선택한다. 다른 도구는 find_tools로 발견할 수 있지만 소재 제한은 같은 적용 경계를 통과한다.

### 실내 요구조건과 같은 실행 안의 재검사 (2026-09-25 후속)

`inspect_interior_layout.requirements`에 objects[{ids,min,max?,roomId?,side?}], roomIds,
maxArea, maxEmptySquare, southExit를 선택적으로 선언한다. 완전체 인식 결과와 실제 문턱을 닫은
바닥 성분을 대조하므로 방 이름만 붙이거나 가구 일부만 놓아서 수량을 채울 수 없다.
욕조의 남쪽 조작면도 검사한다. largestEmptySquare는 가구 없는 연속 바닥의 최대 정사각형이며
복도 폭/미학의 대용물이 아니다. 기준이 없는 요청에 임의의 밀도 상한을 강제하지 않는다.

Pi의 `interiorCompletion.ts`는 PAW 현대 실행에서 수정된 direct-authoring 사전 보유 맵을
종료 시 다시 검사하고, 검사 누락/현재 전체 그림 누락/구조 및 선언 요구조건 오류를 최대2회
같은 Agent 대화로 돌려준다. 같은 오류 반복·턴/시간 상한이면 중단하고 미완료 error를 낸다.
이 과정은 좌표를 생성하거나 대신 칠하지 않는다. 기존 중간 checkpoint/초안 저장을
트랜잭션으로 취소하는 기능은 아니므로 미완료 결과를 승인본으로 게시하면 안 된다.

최초 선언 requirements를 유지한다. 헤드리스 관찰의 `RunPiAgentOptions.interiorRequirements`는
감독자가 원문에서 만든 고정 조건으로, 모델이 인자를 생략/완화해도 완료 검사에서 유지한다.
일반 조수에서는 모델의 최초 선언이며 자연어의 모든 조건을 자동 추출·검증하는 기능은 아니다.
모델이 방 구획을 고칠 수 있도록 rooms의 seed/문턱은 최신 선언으로 갱신한다.
이 경로는 직접 배치 사전이 없는 도시·학교에 실내 검사를 억지로 적용하지 않는다.

최종 프로토콜의 `done.interiorCompletion`에 남은 맵별 문제를 실어 보낸다. 브라우저 클라이언트는
이 값이 비어 있지 않으면 done이 있어도 성공 반환하지 않는다. 팀 런타임은 해당 자식의 ledger와
agent_done을 실패로 남기고 최종 결과에 문제를 전달한다. 이는 미완료 초안을 없애는 기능이 아니다.
`pixel-art-world-interior-contract-check.mts`는 실제 과거 실패/성공 출력으로 구조·요구조건·그림
신선도를 검사하고, `pixel-art-world-completion-client-check.mts`는 합성 NDJSON으로 실패 done의
클라이언트 거부를 확인한다. 후자는 실제 모델 실행 성적이 아니다.

이미지 렌더 경로가 연결된 Pi 실행은 `inspect_interior_layout` 결과에도 현재 전체 맵 PNG를
함께 전달한다. 숫자 좌표만 보고 막힌 문을 반복 수정하지 않도록 구조 오류와 실제 모습을 같이
본다. 이것은 실제 현재 배열의 렌더이며 모형 그림이 아니다. 후속 지시는 show_map_region도 요청하지만,
완료 검사 자체는 검사 도구에 붙인 최신 전체 PNG 역시 현재 그림으로 인정한다.
## Isaiah 물 태그 판정 보완 (2026-09-24)

기존 타일셋별 물 판정을 유지하며 `tileMeta.tags`의 정확한 `water`도 읽는다. Isaiah 공용 자료는 role 대신 tags를 쓰므로 이 경로가 필요하다. 기본 합본 마을 호환 그림의 숫자 판정과 category/role/팔레트/그룹 판정은 보존한다. 별도9897 구버전 워커에서 잔디0번을 물38칸으로 보고한 재현 및 갱신 여부는 `docs/qa/saesol-three-hour-ai-authoring.md`에 기록했다.

## 전투 결과 분기의 퀘스트 완료 플래그 (2026-09-24)

`storyFlagUsage.scanCommand`는 battleProcessing의 victoryBranch/defeatBranch/escapeBranch도
재귀 순회해 읽기·쓰기 위치를 기록한다. 이 분기를 빠뜨리면 실제 전투 승리로 설정되는 플래그가
「write site 없음」으로 오인되어 define_quest의 초안 커밋이 거부되고, AI가 정상 전투 이벤트를
불필요하게 수정하려 한다. 기존 이벤트를 평탄화해 이 검사 오류에 맞추지 않는다.
`questGraph.commandAtNestedPath`도 같은 세 경로를 해석한다. 전투 결과 분기 안의 위치는
`isBattleGatedWrite`가 수동 검증으로 분류한다. write site 발견은 실제 승리·탈출·패배 증거가 아니다.
정본532 사례와 수정 전후 위치 비교는 `docs/qa/saesol-three-hour-ai-authoring.md` 요청64 이후 기록 참조.

## Monster follower graphic authoring (2026-09-25)

`define_monster_species` accepts `graphic.fieldGraphic` (the persisted
`EventPageGraphic` shape) and the legacy `fieldCharsetId`. A partial
`{species:{id,graphic:{fieldGraphic:{scale:0.5}}}}` merges recursively, preserving
sprite ID/type, direction, pattern and other species data. Scale uses the shared
character scale bounds (0.25–8); `scaleMode` accepts auto/manual. These are field
settings, not front/back battle image settings. A new field graphic needs a sprite
ID to survive species normalization; a scale-only patch requires an existing
field graphic. Field sprite IDs come from registered resources, not texture keys.

Saesol authoring request75 exposed the missing tool schema: stored species and
runtime followers supported the setting, but the AI tool rejected `fieldGraphic`
and returned a prose draft with no project change. This schema change closes that
input gap; publishing it does not itself change any canonical game data.

## 기존 서사 플래그의 설명 수정 (2026-09-25)

`declare_story_flag`의 `action:"update"`는 기존 플래그의 `description`만 수정한다.
입력은 `action`, `id`, 비어 있지 않은 `description`뿐이며 추가 필드는 거부한다.
ID·kind·targetId·questId·tags·retired·스위치 이름과 값·세션·이벤트/퀘스트 참조를 유지한다.
retired된 플래그도 설명은 고칠 수 있으나 다시 활성화하지 않는다. 없는 ID는 생성하지 않는다.

사용 예: `{action:"update",id:"sr-camp-ridge-heard",description:"새솔마을 현장 조사 완료"}`.
설명을 바꾸기 위해 retire 후 재등록하거나 rename을 쓰지 않는다. 기존 declare/rename/retire
계약은 유지한다. 새솔 저작 요청80에서 설명 교정 대신 retired=true 초안이 생성되어 폐기된
사례 때문에 추가했다. 회귀 정의: `test/storyFlags.test.ts` (이번 세션에서 실행하지 않음).


## 타이틀 오프닝 효과 도구 (2026-09-25)

`set_title_screen` 의 `openingPreset`·`effects` 와 `generate_title_art`(키아트 생성 → 비전 맞춤)는
[title-opening-effects.md](title-opening-effects.md) 에 정리했다.

2026-10-04: 첫 플레이 제작은 장소/첫 입력 뒤 **작품 타이틀·오프닝 전용 단계**를 반드시 실행한다.
Pi의 `generate_title_art`·`generate_opening_image`는 UI 핸드오프를 실제 제공자 호출로 대체하고
그림을 등록한다(타이틀은 연결까지). `get_title_screen`은 설정 조회,
`show_title_opening`은 연결된 원화와 설정을 함께 전달한다. 기본 타이틀·꺼진 오프닝은 완료를 막으며,
첫 장면 검수는 전체 맵과 연결된 원화의 실제 이미지 전달을 각각 확인한다.
`show_title_opening`의 요약과 `data.images`는 inline 바이트 유무와 관계없이 연결된 원화를 센다.
파일 분리된 `ref` 그림은 Pi 래퍼가 브라우저 자산 브리지에서 읽어 모델에 전달하며,
실제로 보낸 id 목록은 `presentation.image.delivered`에 남긴다. 연결 수와 전달 성공을 혼동하지 않는다.


## 크로노 트리거식 필드 도구 인자 (2026-09-26)

- `configure_companion_rules {fromParty:true}`: 파티 선두 뒤 활성 멤버가 addFollower 없이 따라온다. `false` 면 필드를 지운다.
- `add_companion`: 이름이 이미 「… 합류」로 끝나면 이벤트 이름에 접미사를 다시 붙이지 않는다.
- `changeParty` 명령 `action`: `add`·`remove`·`lead`(선두 교대). 명령 스키마·편집기 폼·미리보기가 셋 다 받는다.
- `set_tile_rules` 항목 `ledge: up|down|left|right|none`: 한 방향 턱. `set_tile_passability` 스키마는 테스트가 고정하고 있어 건드리지 않았다.
- `set_tile_rules` 항목 `counter: boolean` (2026-10-22): RPG Maker 카운터 속성(`TilesetDef.counterTiles`). 켜진 칸을 마주 보고 조사하면 너머(연속 카운터 2칸까지) 칸의 조사 이벤트에 말이 걸린다. 이름표가 카운터·탁자·책상인 막힘 칸은 기본으로 켜져 있어(손 도트 실내 v5·버들항 등) 보통은 부를 필요가 없다. `get_tile_info` 는 켜진 칸에 `counter: true` 를 돌려준다. `place_npc` 설명이 상점·여관 주인을 카운터 뒤 칸(카운터 윗면)에 세우고 카운터 앞 칸이 설 수 있는 바닥인지 보라고 안내한다. 런타임 계약은 `runtime-sessions.md` 「카운터 너머 말 걸기」.
- `place_monster_center {mapId,x,y,name?,greeting?,checkpointLabel?,machineCells?[{x,y}≤6],graphic?,id?}`: 몬스터 수집용 센터 간호사. `monsterCenterRecipe` 레시피(맡길까요 → 볼 줄 → 회복 ME·섬광 → 전원 회복 → 센터 기록). 크리스탈 세이브 회복은 아래 `place_savepoint`. 모르는 칸·맵 밖 machineCells 는 거절. 몬스터 수집 잠금에서 보이고(`MONSTER_MARKER_TOOLS`·`MONSTER_GAME_INITIAL_TOOLS`) alias 는 센터·병원·간호사·회복소·포켓몬센터.
- `place_savepoint {heal?:boolean, mode?:both|slot|checkpoint}`: 기본 false(크로노 트리거 세이브 포인트는 회복하지 않음). true 면 `recoverAll` 을 앞에 넣는다. `mode` 기본 both = 체크포인트 + 저장 칸 선택 창(`openSaveMenu`), slot = 저장 창만, checkpoint = 체크포인트만.
- **수정·보석 그림은 걷기 칩에 없다 (2026-11-07):** 물건 2(`tex_easyrpg_charset_object2`) 원본 화소 재대조 — #0 돌 받침 레버 · #1 나무 받침 레버(옛 「밧줄 뭉치」) · #2 원형 바닥 판 · #3 누름 버튼 판(옛 「받침대」) · #4 바닥 스위치 · #5 갈색 바위 · #6 **회색 바위**(옛 「보석」) · #7 광산 수레(옛 「서랍장」). 「보석」「크리스탈」 검색이 바위를 골랐다(오너 지적). 수정이 필요한 그림(`place_savepoint` 기본, JRPG 장 세이브 결정, 퍼즐 발광 상태, 시간문, 채집 표식)은 번들 아이콘 `cc0-jetrel-crystal`(`eventCompile.crystalGraphic`, 런타임은 한 칸에 맞춤)을 쓴다. `resolveGraphic({textureKey:"cc0-jetrel-*"})` 는 칩 시트로 해석하지 않고 그대로 둔다. `place_storage_chest` 의 서랍장 대체는 빨간 상자(object1#6)다. 회귀 `test/charsetObjectSemantics.test.ts`.
- `create_time_gate {a:{mapId,x,y}, b:{mapId,x,y}, name?, effect?(flash|swirl|pillar|warp|quake), unlockWhen?, lockedMessage?, lockSide?, graphic?}` (`src/editor/tools/timeGateTools.ts`): `create_transfer_pair` 로 자리를 잡고, 전이 앞에 `effect` 연출(화면 왜곡·섬광·흔들림·파티클, 새 그림 없음)을 넣는다. `unlockWhen`({switchId}|{storyFlagId}|{variableId,op,value} 중 정확히 하나)을 주면 **잠긴 페이지를 앞에, 열린 페이지를 뒤에** 둔다(런타임은 조건이 모두 맞는 마지막 페이지를 쓴다). 모르는 키(`swich` 등)·`unlockWhen` 없는 `lockedMessage` 는 거절한다. 번들 캐릭터 시트에는 소용돌이·차원문 그림이 없어 기본 그래픽은 투명이다. 맵 이벤트는 `transfer` 뒤 명령을 실행하지 않아 왜곡은 전이 전에 스스로 풀린다.
  - **빛 표식(jrpg-loop-1)**: `graphic` 을 안 주면 투명 문이라 플레이어가 문을 찾을 수 없었다. 이제 문 칸마다 `addGateBeacon` 이 파티클(`magic`, target tile, 병렬 이벤트)을 단다(`data.beaconEventIds`). 그림을 주면 달지 않는다.
- `lock_door {mapId,x,y,unlockWhen|unlockWhenAny,lockedText,stepBack?,speaker?,unlock?}` (`src/editor/tools/lockDoorTools.ts`): 이미 있는 이동 문(`create_transfer_pair`·`build_*` 가 만든 transfer 이벤트)을 이야기 조건이 참일 때까지 잠근다. (x,y)는 문 칸 또는 그 앞 칸, 맞닿은 같은 줄 이동 이벤트(두 칸 폭 문)도 함께. 페이지 순서 [잠김(조건 없음), 열림1, 열림2…] — 런타임은 조건이 모두 맞는 마지막 페이지를 쓴다. `unlockWhen`=조건 하나, `unlockWhenAny`=[[AND 조건들],[AND 조건들]] 의 OR(열림 페이지 여러 장); 둘 중 하나만. 조건 키는 `switchId`·`storyFlagId`·`variableId`·`timePhase`·`itemId`(그 아이템을 가지고 있을 때, 2026-10-31 — 「열쇠+낱장 세 장」은 `unlockWhenAny:[[{itemId},…]]` 하나의 AND). 잠김 페이지는 `lockedText`(+`speaker`)와 `stepBack`(기본 true) 한 걸음 물러남. 다시 부르면 id `_locked`/`_open_N` 페이지를 바꿔 끼우고 `unlock:true` 는 조건 없는 이동 페이지 하나로 되돌린다. 이동 이벤트가 없으면 `no-door`. 레시피 `story-locked-door`, 스킬 game-scene-polish 54.
- **의도 메모는 몬스터 판정에서 뺀다(jrpg-loop-1)**: `composePiTask` 가 사용자 글과 의도 메모 사이에 `INTENT_NOTE_BOUNDARY`(monsterGameRequest.ts)를 끼우고, `hasMonsterCollectIntent`·`classifyMonsterGameRequest`·`requestsEmeraldMonsterGame` 은 경계 앞(사용자 글)만 본다. 메모(모험 지침·던전 노트의 「몬스터 키트」「포켓몬풍」「트레이너」)를 신호로 읽어 「FF6 같은 게임…동료들을 다시 모으는 이야기」가 포켓몬형 캠페인(build_monster_game 완료 검사)으로 납치되던 결함 수정.
- `derive_map_variant {sourceMapId, variants:[{id,name?,era?,tilesetId?,tileRemap?,tileOverrides?,removeEvents?}], timeGates?:drop|keep, relinkDoors?, gates?:[create_time_gate 인자], resync?}` (`src/editor/tools/mapVariantTools.ts`): 같은 지리의 시대 변형(중세·현대·미래)을 한 번에 파생한다. 복제는 `cloneMapIntoProject`(`src/project/mapClone.ts`)를 거치며 **이벤트 id 를 새로 매기고 명령 트리·조건·빛 앵커·M2 이벤트 참조의 맵 안 이벤트 참조를 함께 고친다**(예전 `duplicate_map` 은 깨진 참조를 남겼다). `resync` 는 이미 만든 변형의 영역을 원본 지리로 다시 맞춘다. 모르는 키(`tile_overrides` 등)는 거절하고 올바른 이름을 알려 준다.
  - **시대 강도(jrpg-loop-1 D8·D16)**: `mapVariantLook.ts` LOOKS — ruin 철거 75%·어둠 0.5, past 철거 60%·소품 2~4개·옅은 안개 0.25, future 철거 55%·소품 2~3개. 시대 변형이 색조뿐이라 같은 마을로 읽히던 문제를 새 그림 없이 철거·소품 킷 밀도로 완화한다(칩셋이 다른 건물 그림을 못 주는 한계는 그대로). 폐허 조각은 물 칸 위에 놓지 않는다(`isWaterCell`) — 해안 건물 자리에 놓으면 받침 없는 물체로 커밋이 거절돼 `derive_map_variant` 가 통째로 실패했다(ff1 원본 맵에 변형 id 7개를 시험하면 옛 코드는 5개 거절, 새 코드는 0개).
  - **철거 뒤 덧그림(jrpg-loop-1)**: 건물 철거는 1·3층만 `before` 로 되돌려 덧그림(2·4층)에 올라간 지붕 조각이 허공에 남았다. `clearDemolishedOverlays`(`mapVariantLook.ts`)가 철거 영역(4층은 오른쪽 한 칸 더)의 2·4층과, 마을 시공기가 얹은 건물 그림자 띠(`BEODEUL_NATURE.shadows[kitId]` 칸)를 지운다 — 그림자 띠는 원해상도 렌더에서 철거 자리에 남은 어두운 세로·가로 줄의 정체였다.
  - **땅·숲 시대 팔레트(jrpg-loop-4 R5.1)**: 철거·소품만으로는 맵 90%가 같은 초록 풀(737)·나무·포석 광장이라 「시대가 달라진 마을이 다 똑같다」로 반려됐다. `applyVariantTerrain`(`src/editor/tools/mapVariantTerrain.ts`)이 맵 전체를 바꾼다 — ruin·future 는 `wasteland`(풀 → 광재 땅·자갈·흙 얼룩, 길·광장 → 깨진 돌 부스러기, 나무 → 고사목·광재 더미·바위·뼈 더미), past 는 `primeval`(길·광장 → 흙길, 원시림 추가, 고사리·버섯·들꽃·돌). 버들항 칩셋 킷만 쓰고(그 외 칩셋은 손대지 않음), 새 나무는 둘레 한 칸이 모두 통행 가능할 때만 심어 연결을 끊지 않는다. LOOKS 는 ruin·past 철거 100%, past 는 철거 자리마다 통나무 오두막·헛간(`maxLandmarks`), ruin 조명 `#3a2016`·0.52 + 안개 0.35(0.9 는 `fogOpacity` 0.555 로 화면을 덮어 주인공이 안 보였다). `scripts/qa-game/render.mts` 는 `defaultLighting` 색조를 게임 오버레이 식(최대 0.55)으로 섞어 정적 그림에도 시대 색이 보인다.
  - **황무지 숲 덩어리(jrpg-loop-4 R6)**: 나무를 고사목 한두 개로만 바꾸면 덩어리가 통째로 빈 땅이 되어 가도의 숲 벽이 사라졌다. 남은 칸은 네 방향 모두 막힌 바위·광재·그루터기(`WASTELAND_WALLS`)로 메우되, 덩어리 속(네 이웃이 모두 숲) 칸의 4할은 잿빛 맨땅 웅덩이로 비워 바위 융단이 되지 않게 한다. 테두리가 그대로 막히므로 통행은 나무 때와 같다.
  - **시대 조명 새기(jrpg-loop-4 R6)**: 조명(`defaultLighting`) 없는 맵은 들어오기 전 맵의 조명을 이어 받는다(`applyMapDefaultLighting`). 폐허에서 시작하는 ff2 는 붕괴 전 왕도·여관·가도까지 폐허 조명(`#3a2016`·0.52)으로 덮여 두 시대가 같은 잿빛으로 보였고, ct1·ff1·ct2 도 폐허·고대를 다녀오면 원래 마을이 어두워졌다. `derive_map_variant` 는 변형 하나라도 시대 조명을 받으면 원본·변형과 그 문이 가는 맵 중 조명 없는 맵에 `{ambient:0}` 을 박는다(`pinNeutralLighting`, 결과 `data.pinnedLighting`). 나중에 붙인 맵은 qa-game 경고 `map-lighting-leak`(`mapGraph.ts` `checkLightingLeak`)이 잡는다 — 조명 없는 맵에 밝은 길과 어두운(ambient ≥ 0.3) 길이 함께 들어오면 `set_lighting_volume({mapId, ambient:0})` 을 안내한다. 어두운 맵에서만 들어오는 방은 늘 같은 조명이라 잡지 않는다. `jrpgCompletion` 의 붕괴 후 판정은 ambient 0 조명을 겉모습 변화로 세지 않는다.
  - **밤 장면이 문 하나에 풀린다(해원 2026-10-31)**: 기본 조명을 밝게 박은 맵에서 이벤트 `setLighting`(ambient ≥ 0.3)으로 「그날 밤」을 만들면, 주막에 들렀다 나오는 순간 `applyMapDefaultLighting` 이 박힌 값으로 되돌려 대낮이 된다 — 위 `map-lighting-leak` 처방(ambient 0 고정)을 따른 맵에서 특히 생긴다. qa-game 경고 `story-lighting-reset`(`checkStoryLightingReset`, 들어오는 문이 있는 맵만)이 잡고, 처방은 `set_lighting_volume({mapId, inherit:true})` — 기본 조명을 지워 들어올 때 지금 조명을 잇게 한다(ambient·sources 무시, `applyMode:"event"` 와 함께 쓰면 거부). 밤이 끝나면 이벤트에서 `setLighting(ambient 0)` 으로 되돌린다. `ambient` 는 이제 `inherit` 가 없을 때만 필수다. 같은 장면의 두 번째 원인은 광원 반경이었다 — `LightSource.radius` 는 **칸** 단위인데 72·40 을 넣어 손등불이 화면 전체를 밝혔다. 스키마에 단위를 적었고 qa-game 경고 `light-radius-huge`(24칸 초과, 기본 조명 광원과 `addLight`)가 잡는다.
  - **불탄 마을 look:"burned"·keepIntact(2026-10-25, 폴른 스타 2막 B5)**: ruin 은 신전 폐허 조각·잿빛 광재로 맵 전체를 덮어 「불탄 민가」가 아니라 「고대 유적」이 됐고 길도 사라졌다. burned(`mapVariantLook.ts` `BURNED_SITE`·`dressBurnedSite`)는 건물을 모두 철거하되 **발자국을 집터로 남긴다** — 안은 어두운 광재(+재 얼룩), 테두리는 주춧돌 자국(광산 rock 바닥), 앞면 두 귀퉁이(깊은 집은 뒤 한 귀퉁이 더)에 숯 기둥 그루터기, 가운데 내려앉은 서까래(난파선 늑골), 숯더미·탄 판자·탄 들보 1~2개, 불씨·자갈 1~3개. 집보다 작은 구조물도 배치 기록(structurePlacements)이 있으면 철거한다 — 기록 없이 타일로만 찍힌 노점 등은 남는다(알려진 한계). 땅은 `applyVariantTerrain(…, "scorched", seed, mask)` 로 **집터 둘레만**(1칸은 늘, 2칸 45%·3칸 15% 얼룩) 그을린 흙·재 바닥과 고사목·그루터기·쓰러진 통나무로 바꾸고 길·광장은 건드리지 않는다(`path` 빈 목록). 덤불 같은 16칸 이하 나무 덩이는 막는 조각으로 메우지 않는다(집 사이에 통나무 줄이 늘어섰다). 안개 없이 조명 0.4 `#2e2219`. era·name·id 의 「불탄·화재·잿더미·burn…」 낱말이면 자동으로 고른다(ruin 보다 먼저). `keepIntact`(변형 인자, 모든 look)는 north·south·east·west·center 또는 `"x,y"`(그 칸을 덮거나 가장 가까운 건물)로 한 채를 철거에서 빼고 결과 `look.keptIntact` 에 적는다 — 그 집 문 이벤트는 남는다. 스키마는 유니온 금지라 string 하나다. 새 그림은 없다(버들항 칩셋 기존 조각만). 계약 `test/mapVariantLook.test.ts`, 조수 과제 `harness-data/space-craft/seed.json` `fs2-burned`.
- `expand_jrpg_campaign_volume {hubMapId, prefix?, interiors?:[inn|shop|elder], route?, routeName?, dungeon?, dungeonName?, dungeonType?, look?:ruin|past|future, troops?:{field?,midBoss?,boss?}, shopItemIds?, seed?}` (`src/editor/tools/jrpgVolumeTools.ts`, jrpg-loop-4 R6 「게임 볼륨을 넓혀라」): 마을 하나에 한 고장 분량(맵 2~5장)을 덧붙인다. 새 규칙 없이 하위 도구를 순서대로 부른다 — ① 집 키트 문(parts entrance) ↔ `build_hand_interior_room` 실내(inn=숙박 `inn`, shop=`shop` 명령, elder=대화) + 실내마다 상자, ② 마을 가장자리 ↔ `author_wild_route` 40×30 가도(순찰·추격 보이는 적 3, 풀숲 조우, 길가 상자 2, `look` 이면 `applyVariantLook` 으로 시대 땅·숲·조명), ③ 가도 끝 ↔ `author_dungeon`(look 별 cave/temple/catacomb/castle, 계획된 자리의 보이는 적·상자, 보스 직전 방 중간 보스, 보스방 수호자 `canEscape:false`). 이벤트는 지워도 닿는 칸 수가 하나만 주는 칸(`pickSpot`)에만 놓아 길을 끊지 않는다. 씨앗은 생략하면 마을 id·이름에서 뽑고, 실내 화풍(styleVariant A~D)·배치 후보도 씨앗에서 고른다 — 고정값이면 네 게임의 여관·장로 집이 칸 하나까지 같았다. 잡몹은 DB 적 그룹 중 약한 3분의 1이되 맵들이 이미 쓰는 무작위 조우 그룹보다 약한 무리는 뺀다(Lv1 파티에 피해를 못 주는 `jrpg-encounters-harmless`). 도망 불가 적은 숨 고르기(셀프 스위치 B) 페이지를 만들지 않는다(`fieldEnemyTools.ts`).
- `author_wild_route` 덧인자(2026-10-20, 폴른 스타): `end:{x,y}` = 맵 안 막다른 끝(마지막 경유점으로 붙고 출구가 하나여도 된다), `clearings:[{x,y,w,h}]` = 나무를 심지 않고 풀밭으로 두는 공터(`wildRouteBeodeul` 의 reserved). 장 구성기(`jrpgChapterTools.ts`, 이제 `buildJrpgChapter` 로 내보낸다)의 씬 장소는 `gateSide`(마을 어느 가장자리에 출구), `entry`(도착 칸), `route`(이 인자들로 그 필드를 다시 짓는다)를 받는다.
- **타이틀·오프닝 배경 참고 스틸 금지(jrpg-loop-4 R5.1)**: `suitableForOpening:false` 스틸(분할 화면 `oprn-still-hero-dawn`·`quiet-room`, UI 막대 박힌 `rally`, 창 테두리 박힌 `dream`)은 목록 라벨뿐이라 r5-ff2 타이틀이 4분할 콜라주를 깔았다. `unsuitableOpeningStillMessage`(`src/assets/openingStillMoods.ts`)로 `set_title_screen`(배경·`backgroundLayers`), 애니메틱 샷 배경(`openingAnimaticTools.ts` `check`), 오프닝 장면 정규화(`cinematicTools.ts` `normalizeScene`)가 거절하고 깨끗한 스틸 id 를 대안으로 돌려준다.
- `tile_change_effect {targetMapId, changes:[{layer:1|2|3|4|lower|upper, rect|cells, tile}], trigger?:{mapId,x,y,id?,name?,kind?,graphic?,text?,doneText?,requires?,lockedText?}, doneSwitchId?, alsoSetSwitches?, emitOnly?}` (`src/editor/tools/tileChangeEffectTools.ts`): 「과거 행동 → 미래 타일 변화」. 원인 이벤트가 `changeTile` 을 실행하고 한 번만 일어나게 스위치로 막는다. 오토타일 가장자리는 저작 시점에 scratch 사본에 `paint_tiles` 규칙으로 칠해 얻은 차이를 `changeTile` 목록으로 굳힌다. 레이어 2(`lowerOverlayTiles`)·4(`upperOverlayTiles`)를 지원하며, 변경은 `session.mapOverrides` 에 저장돼 맵 로드마다 다시 입혀지고 세이브에 남는다. `changeTile` 에 `tileId`·없는 레이어를 주면 `upsert_event`·`patch_event_page` 가 거절한다(`src/project/changeTileValidation.ts`). 그림자 비트는 `changeTile` 로 못 바꾼다.
- 이벤트 쓰기 도구(`upsert_event`·`patch_event_page`)는 페이지의 모르는 키(예: `condition`→`conditions`)를 조용히 버리지 않고 거절·경고한다(`src/editor/tools/eventPageKeys.ts`).
- 카운트다운은 저장·불러오기에서 이어진다: 흐르는 타이머는 `session.timerActive` 로 저장되고 `restoreRuntimeTimers` 가 다시 흐르게 한다(인게임 `applySession` 과, 타이틀에서 새 장면을 여는 `PlayScene.create`). 헤드리스 `run_scene_test` 는 `timer` 명령(set/start/stop)과 `advanceTime` 흐름을 흉내 내며 `expect` 에 `timerRemaining`({timer1: 초})·`timerRunning`(id)을 쓸 수 있다.
- 강하게 다시 하기 `newGamePlus.carry` 에 `techPoints`(기술 포인트)·`party`(파티 구성)를 고를 수 있다. 파티 구성은 지금 프로젝트에 있는 배우만 복원한다.
- 명령 보장 표: `setEventGraphicPattern`·`cutsceneControl`·`checkpointSave`·`triggerEnding`·`setSelfSwitch` 는 맵/공통에서 `full` 이다(전투는 종전 유지). 저작 길은 그대로라 `indirectAuthoring` 로 선택창 행 요구를 면제한다. 도구 요약의 「미지원 커맨드 N건」은 「런타임 제한 커맨드 N건」이 되었다.


## Pi 오프닝 제작·그림 검토 계약 (2026-10-03)

`plan_opening({intent, shots:[{event,composition,continuity}], entry})`는 제작 계획이다.
샷 수·전체 시간을 고정하지 않는다. 텍스트만 있는 도입, 입력 대기, 같은 그림의 의도적 반복도
가능하다. 기존 인물/장소의 형태뿐 아니라 시간대·광원·사건 결과의 연속성을 유지한다.

`show_opening_image({resourceId})`는 실제 그림을 모델에 전달한다. 이름 목록 조회로 대체하지
않는다. `generate_opening_image`는 실제 실행기 연결이 있을 때만 성공하며, 연결 없는 순수
레지스트리 호출은 `image-generation-unavailable`로 실패한다. 이전의 성공처럼 보이는
`ui-required` 핸드오프를 제거했다. 일반 Pi 경로는 생성→등록→실제 그림 전달→검토를 연결한다.
세부 실행 경로와 팀/읽기 전용 경계는 `editor-ai-panel.md`의 같은 날짜 절을 따른다.

장면의 선택적 `narrationAudioResourceId`는 생략 또는 빈 문자열이면 음성 없음으로 정규화한다.
실제 그림/영상의 필수 `resourceId`는 빈 값을 허용하지 않는다. 실제 LLM이 음성 없음에 빈 값을
넣어 7번 연속 거부되던 도그푸딩 실패를 근거로 수정했다. 없는 음성을 생성했다고 보고하지 않는다.

모델 전용 오프닝 지침은 실제 Pi에 넣는다. `contextBuilder`/`TASK_RECIPES`의 지침만 바꿔
일반 채팅에서 적용됐다고 보고하지 않는다. 전체 도구 카탈로그를 초기 요청으로 보내지 않는다.
새 도구를 추가하며 반복 설명을 줄였고 오프닝 가족 예산 1,300을 올리지 않는다. 전체 카탈로그의
기존 99,000 초과 기준선은 별도 문제이며 이번 변경이 해결했다고 주장하지 않는다.


`get_opening.generatedStills`는 최근 프로젝트 생성 그림 최대 20개의 ID·이름·연결 여부를
반환한다. `list_opening_media`는 생성 그림 → 다른 프로젝트 자료 → 공용 자료 순서다.
원본 이미지 바이트는 이름 목록에 싣지 않는다. 계획 샷 수와 연결한 장면 수가 다르면 계획을
수정하거나 장면을 연결해야 한다. “그림으로 보여줘” 요청에 장문을 붙였으면 수리 대상으로
보고한다. 이 검사는 미적 품질 점수나 모델의 이해를 판정하지 않는다.

## Independent opening timelines

See [opening-animatic-authoring.md](opening-animatic-authoring.md) for the actual assistant tools, shared renderer, sprite poses, timed audio, preview evidence, and title/idle/New Game entry contracts; [opening-reference-study.md](opening-reference-study.md) holds source-qualified game research.

## Monster collector setup and verification (2026-10-03)

`configure_monster_system` keeps its omitted `battleParty` compatibility contract. Its optional `presentation: "collector"` uses `configureMonsterPresentation` to set pixel menus and collector HUD; omitted/`preserve` retains existing presentation. The genre preset and bundled monster example explicitly apply the same helper. Only the unchanged built-in four-scene kingdom opening is disabled; independently authored opening text is preserved. No schema field or migration is added.

The result declares `verificationScope: "configuration-only"`. Configuration success does not establish event execution, native combat, persistent saving, or campaign completion. After device interaction, call `run_scene_test` with `playerCanMove: true` and an exact `reachableTile` assertion before any `set`/`moveTo` injection. The runner now applies actual runtime tile overrides; its headless scope, starting position and injected steps are returned by both play tools. Actual exported-player input and canonical host save/fresh-load evidence remain separate requirements.

## Structured optional read arrays (2026-10-04)

Real opening dogfood exposed repeated actor-ID guesses: the provider emitted
`get_database_records(ids:[])`, which returned zero even with160 actors. Empty
optional IDs now mean no filter, matching omission; nonempty arrays still select
exact real IDs. `read_game_systems` exposes actual current actor ID/name/charset
index/map/coordinates and companion count, so artists need not infer these from
a generic catalog. Preset menu entries and non-map audio bindings similarly
accept empty optional arrays. Mutation/delete lists retain their explicit contract.

## NPC, shop and readable opening production (2026-10-04)

Use read_npc_layout/configure_npc_patrol for unconditional ambient residents; see
editor-event-authoring.md. See runtime-sessions.md for configure_shop_presentation,
explicit project shop override and effective counts. make_opening_storybook defaults
to Enter-confirm pages and persistent illustration; automatic timelines require
progression:auto. See opening-animatic-authoring.md. Successful tool output is authoring
evidence; shipping playback and canonical save/reload remain separate requirements.

## 에메랄드 참고 전체 몬스터 제작 (2026-10-04)

`monsterGameTools.ts`는 공용 `configure_monster_style(reference:emerald)`,
`build_monster_game(mode:create|repair)`, `read_monster_game`, `review_monster_game`를
등록한다. 전체 기본 요구는72맵·60종·8배지·리그·스토리·엔딩이며 작은 시작 예제로
대체하지 않는다. 새 프로젝트 생성은 `createMonsterExpedition()`의 검토된 공용 원작
캠페인을 재사용했다고 보고한다. 대형 아트/맵 데이터는 create의 `prepare`에서 지연
로드하므로 headless는 `runToolAsync` 또는 `prepareTool` 후 `runTool`을 사용한다.

create는 한 장의 미편집 `map_blank_start`만 자동 교체하고 기존 저작 게임은 거부한다.
전체 폐기가 명시된 경우만 `replace:true`를 받는다. 기존 캠페인은 repair로 보수하며
세션·시작·타일·DB 로스터를 재생성하지 않는다. 검토된 NPC/상점 수리는 원작
`starlight-islands` 캠페인에만 적용한다. 사용자 오프닝은 보존하고 기본 오프닝이나
명시 `replaceOpening:true`일 때만 공용 교수 소개를 연결한다. 모든 도구는 기존
runner의 draft/admission/audit 경로를 통과한다. 다른 요청의 preservation
`allowedChanges` 어휘를 전체 생성 예외로 넓히지 않는다.

create는 기획서 고유명을 `names`(지방·시작 마을·박사·첫 도로·첫 체육관·첫 관장·첫 배지)와 `title`로,
첫 체육관 타입을 `firstGymType`(rock·water…)으로 받는다(2026-10-06). 이름은 캠페인 문자열을 바꿀 뿐이고,
타입은 첫 관장 동료만 다시 고른다 — 맵·장치는 그대로다. 넘기지 않으면 「바위 체육관」이라는 이름 아래 풀 관장이 남는다.
시작 마을 풍경은 `startTheme`(desert·snow·coast, 생략=풀밭)로 받는다(2026-10-07, `townLayouts.ts` `START_TOWNS`·`START_ROUTES`).
테마마다 시작 마을 판(사막=오아시스·사암 벼랑, 눈=침엽수 둘레·얼어붙은 연못, 바닷가=모래사장·바다)을 깔고 집(북서)·연구소(북동)·마트(남서)·센터(남동)
자리를 같게 둬서 문 찾기와 「북동쪽 집이 연구소」 대사가 그대로 맞는다. 사막·눈은 첫 도로도 그 땅으로 깐다(눈 1번길의 눈 풀숲 덩이는 얼음 고개 템플릿 네모를 `stamp` 로 떠 온다 — 가장자리 술이 위층 낱칸이라 오토타일이 없다). 2026-10-07 부터는 1장 전체가 그 땅이다: 1번길 풀숲에 그 땅의 첫 단계 종이 섞이고,
사막·눈은 둘째 마을(1관)이 같은 기후의 뒤쪽 마을(모래종·서리꽃)과 판·이름·안내 문장을 맞바꾼다(`world.ts` `lookOf`; 바닷가는 항구 출구 좌표 때문에 그대로).
체육관 판은 관장 타입을 따른다(`GYM_KEY_BY_TYPE`: 땅·바위·격투·노말→모래 도장, 전기·페어리→신비 홀, 독·악→달등 등).
체육관 이름·배지·관장 끝 대사도 판과 마을을 따른다: 판을 맞바꾼 마을이나 타입을 바꾼 관은 「<마을 이름> 체육관/도장」, 배지는 타입 배지(`TYPE_BADGE`).
1관 타입이 다른 관의 본래 타입이면(눈 기획서 1관=얼음) 그 관이 1관의 본래 타입(풀)을 받는다 — 얼음 관장이 둘 나왔다.
`renameCampaign` 은 원본 표가 아니라 지금 체육관 맵 이름·배지에서 바꾼다. 주민 산책 경로(`residentPatrols.json`)는 판에 묶여 있어서
`repairExpeditionResidents` 가 맞바꾼 마을로 옮긴다(보수 경로는 새순 마을 시트가 풀밭이 아닌 걸로 맞바꿈을 알아챈다) — 서리꽃 주민이 체육관 문을 막았다.
1번길 이름도 테마를 따른다(모래바람 길·서리 들길·바닷바람 길, `START_ROUTE_NAMES`; `renameCampaign` 은 지금 맵 이름에서 바꾼다).
1장 주민·도로 조련사는 사용자가 캐스팅 하네스 `theme-cast-v1` 에서 Allow 한 테마 칩이 있으면 그것으로 입는다
(`scripts/content/pack-theme-cast.py` → `public/assets/emerald-monster/cast/theme-cast.json`, `configureEmeraldMonsterCast(project, {startTheme})`).
2026-10-07 판은 사용자 위임(「원본이랑 너무 유사하지 않으면 통과」)으로 Allow 했다: 팔레트 교체로 설명되지 않는 다시 그린 픽셀 15% 이상만 —
사막 남·조련사, 해안 셋. 사막 여자와 눈 셋은 원본 재채색에 가까워 보류(눈 시작은 아직 기본 주민). 슬롯이 비면 같은 테마의 다른 주민 칩을 쓴다.
완료 검사 지문(`monsterGameFingerprint`)은 키 순서와 무관하게 잰다 — SQLite 에서 다시 읽은 문서에 repair 를 하면 맵 키 순서가 바뀌어
실변경 없이 지문이 달라졌고 「마지막 변경 뒤 read」 검사가 끝나지 않았다(2026-10-07 사막 기획서 실편집기 녹화).
전체 몬스터 게임 요청은 실행 끝의 배치 품질 권고(`inspectPiLayoutQuality`)를 건너뛴다: 검수된 캠페인 맵 50장에
빈 바닥·대칭 수리를 요구하면 조수가 repair 를 한 번 더 부르고 「마지막 변경 뒤 read/review」 완료 검사에 걸려
실행 실패로 끝났다(실측). 맵 조화 검수(「더 다듬을 곳」)는 그대로 돈다 — 고칠 수 있는 지적은 캠페인 생성기에서 고친다.

`monsterGameReview.ts`는 실제 정의/그림/타입/기술PP/진화/생태·배지/목표 참조·스타터/
회복/상점/전투/조우/엔딩·전송 그래프·시작 통행·Enter 확인 도입·교수 초상·음악과
480×320/camera2를 검사한다. 최종 읽기/검토와 실제 이미지 전달 영수증은
`PiMonsterGameProduction`가 보유한다. 구조/리소스 검사이며 정상 난이도 플레이,
청취, 실제 상점 거래와 정본 SQLite 저장/재로드 증거를 대신하지 않는다.

기존 별빛섬 정본의 표현 이관은 `scripts/content/adopt-emerald-monster.mjs`로
분리된 문서를 준비한다. 세션·시작 위치·맵 ID와 레이어·이벤트 명령/경로·충돌표·
기술/종족/진행 데이터가 유지되는지 확인하며, 배우는 캐릭터 그림 두 필드만 허용한다.
정본 저장은 별도 `monster-expedition-store.mjs save`의 백업·SHA 비교·호스트 API·
새 연결 재로드 및 자산 바이트 비교를 통과해야 한다. 이관 준비만으로 저장을 보고하지 않는다.
공용 기존 몬스터 그림은 ID가 키인 객체이며 `Object.values`로 순회한다. repair의
`replaceCreatureArt:true`는 명시적 그림 교체 요청에만 쓰며 종족 데이터와 세이브를 유지한다.


## Emerald native sprite contract (2026-10-04 correction)

`monsterGameRequest.ts` and the shared style guide distinguish the16×32 source from the24×32 editor cell: x4 transparent padding, no resize,15opaque colors across12field poses. Owned trainer/professor images are64×64; `review_monster_game` rejects stale64×96 metadata. Metadata review does not inspect pixel bytes; source/final dimensions, palette, immutable provenance, animation review and stale/mutation rejection belong to `openwiki/harnesses/pokemon-character-motion.md`. The harness is a Node CLI, not a browser assistant tool. The actual browser tool `configure_opening_portrait_motion` connects reviewed pose strips without replacing Enter narration or music. Shared default introductions use one slow six-pose professor strip; repair preserves authored story pages.

Owned professor introductions without an authored `portraitMotion` are now repaired by the actual `build_monster_game(mode:repair)` tool: refresh the native64×64 owned still and add the reviewed six-pose strip, preserving all story pages and confirmation timings. A different authored portrait or existing custom motion is preserved. `scripts/qa/runtime/emerald-native-dependencies.mjs` exercises the actual tool on detached canonical clones and the real export collector; no canonical writes occur in that gate.

## 세계 지도 지형 도구 (2026-10-03)

2026-10-05: `list_worldmap_structures`·`read_worldmap_structure_reference`·`author_worldmap_structure`·
`inspect_worldmap_structure`로 지역/대륙/필드/스테이지/방/런의 실제 맵과 이동을 만든다.
`structure:"all"`은 57맵. UI·공용 PNG/문서·정본 계약은 [세계 지도 이동 구조](worldmap-navigation-structures.md).

`read_world_terrain`(읽기)·`edit_world_terrain`(쓰기, 도메인 world). 세계 지도는 타일을 찍지 않고 지형 작업(ops)을 월드맵 키트가 다시 그린다.
prepare 단계가 호스트 빌드(미리보기 1~3초, 실제 약 2분)를 기다리고 run 은 결과를 맵·타일셋·로케이션으로 쓴다. 도구 결과에 지도 그림(미리보기는 도식)을 붙인다.
흐름·계약·함정: `openwiki/worldmap-terrain-editing.md`.

## Bounded romance authoring tools

`author_romance_scene` and `inspect_romance_scene` are registered through `harnesses/_core/authoringRegistry.ts` in the event domain. The first authors fixed contract choices with model-written prose and validates native interpreter behavior before atomic commit. The second reports executable blockers; a read-tool transport success is not an `ok` scene verdict. Full contract and completion rules: [romance-scene](harnesses/romance-scene.md).

### 선택 정수 enum의 Antigravity 전달 (2026-10-04)

`nullableOptionalParameters`가 선택값에 null을 허용하는 도구(예: edit_world_terrain.level)는
정본 스키마에서 type:[integer,null], enum:[1,2,null]이다. `ohMyPiToolEnums`는 SDK 정규화 뒤
legacy Schema.enum에 ['1','2']를, nullable에 true를 전달한다. 숫자와 null을 문자열 enum 배열에
함께 넣지 않는다. 원본 스키마는 바꾸지 않으며 중복·소수·잘못된 타입/회원 변경은 계속 거부한다.
이 계약 불일치는 지형 도구를 직접 호출하지 않는 오프닝 제작 턴도 모델 요청 전에 중단시켰다.

## 글자·장면 오프닝 연출 (2026-10-04)

모든 text/image/video 장면에 선택 `presentation`을 저장한다. 기존 필드가 없으면 기존
재생을 유지한다. 기본형 subtitle/prologue/chapter/memory/credits, 글자 등장 6종,
장면 등장 6종, 독립적인 글자·장면 퇴장 시간·색·글꼴·위치·상하 띠를 지원한다.
`cinematicPresentation.ts`의 엄격 파서를 프로젝트 로드와 AI 도구가 공유하며
DB 오프닝/게임오버 폼과 미리보기는 같은 레코드/재생기를 쓴다. 꺼진 시퀀스도 보존한다.
전체 계약·시간·우선순위·reduced-motion·저장/출하 증거는
[title-opening-effects.md](title-opening-effects.md#글자장면-오프닝-연출-2026-10-04)를 따른다.

## 오프닝 스토리보드·그림 배우·원곡 BGM (2026-10-04)

`generate_opening_image`의 선택 role:foreground는 실제 알파 단일 대상을 생성하고 투명 픽셀을 검사한다.
`set_opening`/`edit_opening` image.direction.layers로 별도 그림의 위치·회전·크기·불투명도 시간표를 저장한다.
`generate_original_bgm` write 도구는 조수가 쓴 음표 악보를 실제 WAV로 합성·등록한다.
원곡 리소스는 기존 BGM 피커/조회·정본 저장·출하 플레이어로 이어진다. 실제 합성·등록 성공을 청취로
보고하지 않는다. 세부 계약은 [title-opening-effects.md](title-opening-effects.md)의 마지막 절.

## OST·효과음 직접 작곡 (2026-10-05)

`get_soundtrack`으로 유효 맵 음악/사용처를 읽고 `generate_original_bgm(score.loop:true)`을 맵 `set_map_properties.bgm` custom에 연결한다. 타이틀·오프닝·전투도 공통 도구를 쓴다. `generate_original_se`은 실제 음향 패치를 WAV로 등록해 타이틀 sounds나 image direction.soundResourceId/컷신 se에 연결한다. 범위·저장·오디오 모델과의 구분은 [BGM 카탈로그](bgm-catalog.md)의 2026-10-05 절. map 예약은 기존 실행기 계약을 따른다.

## 작은 편집의 래스터 보존과 선택지 취소 (2026-10-05)

`toolRunner`는 도구 실행 직후 실제 타일 배열이 바뀐 맵 ID를 먼저 잡는다. 나무 짝 보정과 숲 그림자는 그 집합만 처리하며 이벤트·DB·맵 이름 변경으로 기존 나무를 수선하지 않는다. 동결된 래스터와 dryRun 경계는 유지한다. 프로젝트 전체를 명시적으로 수리하는 `repairTreePairsOnProject` 유틸리티는 별도다.

choices의 `choice1`~`choice5`는 Esc가 해당 선택지를 실행하는 설정이다. 취소하면 아무 일 없이 종료하는 요청은 `cancelBehavior:"branch",cancelBranch:[]`다. 도구 스키마와 Pi 저작 지침에 이 의미를 함께 제공한다. `run_scene_test`도 실제 대화창과 같은 `choiceCancellation.cancelChoiceIndex`를 사용한다. 취소 불가·설정 생략·없는 선택지로 취소는 검사 실패로 알리며 강제로 종료하지 않는다.

## 슈퍼하네싱 사용자 선택 기물 우선 사용 (2026-10-05)

`publish_shared.mjs`가 실제 채택된 기본/크기 변경/함께 쓰기 변형 킷에만 `사용자 선택` 태그를 붙인다.
`list_spatial_designs`의 이름/id 일치 우선순위는 유지하고 동일 점수 안에서 이 태그를 우선한다.
Pi 시스템 지침과 `HAND_INTERIOR_POLICY_LINE`은 시대·장소·용도에 맞는 선택 기물을 먼저 검색하도록 한다.
실내 골조를 만든 뒤 `stamp_object`로 공용 킷을 놓는다. 고정 실내 도구에 동적 공용 id를 전달하지 않는다.
동일 호스트의 새/기존 프로젝트 설치·새로고침 경계와 제작 목록은
[마을 기물 300종](harnesses/town-props-300.md)을 따른다.

## 키트 시트 야외 빈 터 꾸미기 — `find_empty_ground` · `furnish_outdoor_area` (2026-10-07)

몬스터 수집 시트(`monster_*`)처럼 구조 키트가 있는 시트의 야외 맵에서 「빈 곳·공터 채워」 요청을 받으면 조수는 칸 번호를 하나씩 칠하지 않는다.
`find_empty_ground(mapId)`가 지역 바닥(눈밭·사막 모래·재 덮인 풀·풀밭·모래)이 위층·이벤트 없이 비어 있는 큰 사각형을 찾고,
`furnish_outdoor_area(mapId, area, style)`가 그 바닥의 재료(`kitAreaTools.ts` `PALETTES`)로 꾸민다 — grove(나무 덩이)·garden(나무+표식+소품+길, 기본)·plaza(작은 광장)·pond(연못·오아시스).
코드가 지키는 것: 나무는 맵 가장자리 쪽에 맞닿게, 소품은 나무·물가 밑동 둘레에 한두 개씩 서로 떨어뜨려(붙이면 한 줄 울타리처럼 읽혔다), 새 길은 가장 가까운 기존 길까지,
연못·광장은 둘레까지 빈 사각형에만(건물에 걸치면 T자로 찢겼다), 문·출구 앞 두 칸과 이벤트 둘레는 비움, 놓기 전에 닿던 이벤트가 막히면 그 조각은 되돌림.
대상 맵이 이런 맵이면 `plainTurn.ts`가 두 도구와 `show_map_region`을 처음부터 노출하고 노트(`kitAreaNote`)로 이름을 부른다 —
r8~r11 실편집기 녹화에서 조수는 도구를 찾지 않고 paint_tiles 로 소품 네댓 개만 흩었다.

2026-10-14 개정: 코드는 `src/project/kitAreaFurnish.ts` 로 옮겨 캠페인 생성기와 같이 쓴다. `furnish_outdoor_area` 의 기본 style 은 `auto` —
`region`(사용자가 말한 쪽, bottom-left 등) 또는 `area` 하나만 받아 그 안의 빈터를 구획으로 나누고 구획마다 쓰임(`LOT_USES`)을 고른다(숲 벽 곁 덩이, 건물 곁 마당 쓰임,
가까운 같은 쓰임 회피, 구획 사이 걷는 띠, 같은 바닥 위에만). 옛 스타일은 첫 덩이로 놓은 뒤 남은 터를 쓰임으로 채운다. 표식을 제자리에 못 놓으면 길도 깔지 않는다.
`find_empty_ground` 는 `region` 과 터마다 추천 쓰임(suggest)·맨땅 비율을 돌려준다. 결과 요약의 「맨땅 a%→b%」가 휑함의 수치다. 측정 탐침과 수치는 `openwiki/monster-expedition.md` 끝 절.

### naturalize_beodeul_hamlet (2026-10-04)

공용 버들항 작은 마을 템플릿의 지면 구성 변경. 원본 민가 전체 배열과 원점을 확인한 뒤 큰길/광장·흙 접근로·마당·텃밭·빨래 자리·군락을 공용 재료로 적용한다. 모든 집·지붕·문·기존 나무·이벤트·시작점 보존, 기존 포석 샛길과 작은 풀 장식 변경. 높이 맵/임의 마을 거부, 반복 완료는 no-op. 옛 맵을 author로 재시공하지 않는다. houseCount 신규 시공은 자동 적용. 출처 HAMLET.md와 작은 마을 전체 예제/정상오류 그림; 런타임은 전용 player.html 경로.


## compose_beodeul_courtyard_village (2026-10-04)

명시적으로 배치 변경을 요청한 기존 버들항 예제(집 5채+교회)의 공간 재구성. naturalize_beodeul_hamlet의 지면 보정과 별도 계약이다. 여섯 건물의 전체 원본 배열/기존 위치를 확인한 뒤 54×34에 같은 픽셀로 옮긴다. 공동 우물 마당·작업/텃밭 자리·숲 경계·교회 길을 연결하고 기초/밑동/짧은 투사 그림자를 다시 붙인다. 이벤트/높이/다른 맵의 전이 도착점/임의 배치 맵 거부, 새 위치에서 재호출은 no-op. 등록 toolRegistry 및 참고문서 허용 목록, 프롬프트 정책에 연결. 출입구 6곳의 canMove 경로와 실제 player.html 도보 이동은 verify-shots/beodeul-shared-village. 새 예제는 author_beodeul_town({id,houseCount:5,church:true}) 뒤 이 도구 호출. 게임 출입 이벤트는 별도다.


## refine_beodeul_courtyard_vegetation (2026-10-04)

알려진 버들항 54×34 공동마당 예제의 식생/울타리 교정 도구. 전체 집/나무 배열이 일치할 때만 제거·이식을 실행한다. 집 위치/하위 바닥 배열/길/마당은 그대로, 공용 숲의 수관 앞뒤 합성·★ 풀/줄기 X·텃밭 연결 울타리로 보정한다. stone 박공은 아래층과 같은 돌 재질. 이벤트/높이/별도 지형·기물/다른 전이 도착점은 거부. 출처 beodeul-ground-dressing의 WOODLAND 문서 및 normal/error·fresh 전체 조립 예제. 기존 공동마당만 보정할 때 이 도구만 호출하며 원본 맵을 author로 다시 만들지 않는다. 도구/참고문서 허용 목록/프롬프트 정책에 등록했다.


## 오프닝 그림 프롬프트 구조화 (2026-10-11)

`generate_opening_image`는 선택 필드 `focus`·`angle`·`light`·`palette`·`captionSide`를 받고 `artStyle` 한도가 400자다(작품 화풍 문장을 컷마다 재사용).
`buildCinematicStillPrompt`는 STORY MOMENT / FOCAL POINT / CAMERA / LIGHT AND COLOUR / STYLE / AVOID(범용 AI 벽지 징후) 구조로 조립한다. 필드를 생략하면 범용 문구로 대체되어 기존 호출은 그대로 동작한다.
전후 비교: `scripts/qa/opening-prompt-ab.mts`(실제 이미지 제공자 호출, 첫 결과 그대로 http://mdc-server:18301/opening-prompt-ab.html). 사람 눈 판정 전의 1회 표본이며 품질 합격 근거가 아니다.

### 그림 기본 경로 = ChatGPT(GPT Image) (2026-10-11)

`defaultAiConfig`와 `configForProviderSelection`(고정하지 않은 image 슬롯)은 `RECOMMENDED_IMAGE_PROVIDER_ID/MODEL`(openai-codex / codex-image-default)을 쓴다. 대화 계정을 따르지 않는다. 저장된 blob의 image 값은 고정으로 취급되어 그대로다(조용히 바꾸지 않는다).
`generateAiImage`는 image 슬롯이 고정이 아니고 호출이 제공자를 지정하지 않았으며 ChatGPT 연결이 없고 Google 연결이 있을 때만 Google로 대신한다. `deps.fetch`를 주입한 테스트 경로에서는 상태 조회를 하지 않는다.
같은 구조화 프롬프트 4컷 비교에서 GPT Image가 앵글·광원 지시를 더 잘 지켰지만 지시하지 않은 인물을 끼워 넣었다(http://mdc-server:18301/opening-prompt-ab-models.html). `OPENING_AB_PROVIDER`/`OPENING_AB_MODEL`로 `opening-prompt-ab.mts`를 다른 경로에 돌린다.

### 오프닝 바이블·cast·화풍 기법 (2026-10-11)

- `plan_opening`은 선택 `bible`(premise·question·motifs 1~4·palette·artStyle·voice·emotionArc)과 샷별 `angle`·`beat`를 받는다. `PiOpeningProduction`이 이를 기록하고, 오프닝 제작 요청에서 bible이 없거나 계획 앵글의 절반 넘게 같으면 `inspect()`가 수리 사유를 낸다. 워커(`piAgentRuntime.ts`)는 `generate_opening_image/layer` 호출에서 `artStyle`·`palette`를 생략하면 bible 값으로 채운다(직접 준 값이 우선). 시연: `scripts/qa/opening-bible-gate.mts`(모델 호출 없음).
- `generate_opening_image.cast`: 나와도 되는 인물·생물. 비우면 이야기 순간에 이름 난 대상만, 사람 없는 컷은 `nobody`. GPT Image가 지시 없는 망토 인물을 끼워 넣던 문제를 막는다.
- 화풍 문장은 기법으로 쓴다. 같은 컷 3화풍(`scripts/qa/opening-style-ab.mts`)에서 "visible square pixels, 32-colour, dithering" 같은 기법 문장만 실제로 화풍이 갈렸고, gouache·HD-2D 같은 이름은 기본 시네마틱 화면으로 수렴했다.
- 도구 선언 크기: 오프닝 가족은 `scripts/qa/measure-opening-tools.mts`로 쟀다(기준선 5,814 → 6,073). `test/aiToolCatalogBudget.test.ts`의 1,300 천장과 이 측정의 관계는 실행해 확인하지 않았다.

### 오프닝 후보 생성 + 독립 판정자 (2026-10-11)

`generate_opening_image.candidates`(1~3, 기본 1). 2~3이면 워커(`piAgentRuntime.ts`)가 `scripts/lib/openingStillCritic.ts`의 `generateBestStill`로 후보를 병렬 생성하고, 생성 모델과 다른 계열의 판정자(Gemini 3.8 Flash 우선, 없으면 gpt-6.1-sol)가 8항목(초점·이야기·cast·구도·빛·화풍·벽지 징후·결함, 합 80)으로 채점해 한 장만 `upsert_resource`로 등록한다. 응답 `data.critique`에 고른 이유·후보 점수·재생성 권고(`fix`)가 온다.
`PiOpeningProduction.critic()`이 resourceId별 판정을 기록하고, 마지막 오프닝이 `regenerate` 권고를 받은 그림을 계속 쓰면 `inspect()`가 수리 사유를 낸다. 판정자 호출이 실패하면 막지 않고 첫 후보를 쓰되 verdict는 `unjudged`다(합격으로 보고하지 않는다).
사전 검증 `scripts/qa/opening-critic-probe.mts`(지시 없는 인물 후보가 두 컷 모두 cast 3점 최하위), 실제 경로 시연 `scripts/qa/opening-critic-e2e.mts`(http://mdc-server:18301/opening-critic.html). 한계: 점수가 40~56에 몰려 순위는 쓸모 있으나 accept 기준은 약하다. 재생성 경로 자체는 시연하지 못했다.

### 시연 오프닝 6컷 mp4 (2026-10-12)

`scripts/qa/opening-showcase-gen.mts`(바이블 자동 적용·cast·후보 3장·판정자, `regenerate`면 fix를 넣어 1회 재생성 — 6컷 중 1·6컷에서 실제로 재생성 경로가 돌았다) → `scripts/qa/opening-showcase-build.mts`(실제 도구 `upsert_resource`·`generate_original_bgm`·`generate_original_se`·`set_opening`으로 프로젝트 구성, 직접 대입 없음) → `scripts/qa/runtime/opening-showcase-record.mjs`(player.html 재생 webm). 결과: http://mdc-server:18301/opening-showcase.mp4.
계획·글·악보는 조수가 아니라 감독자(사람 대신 쓴 스크립트)가 줬다 — 실조수 품질 증거가 아니라 도구 파이프라인이 낼 수 있는 상한의 시연이다. webm에는 소리가 없어 BGM·효과음은 ffmpeg로 얹었고(장면 시작 시각은 프레임 매칭으로 맞춤) 모델은 소리를 듣지 못했다.

### 조수가 도트를 직접 찍는다 — `author_pixel_art` · `author_actor_charset` · Argon 기본 (2026-10-14)

- **기본 모델 = `gemini-4-argon`**(Antigravity, 전송 ID `gemini-4-argon-{low,medium,high}`, minimal→low). 설치된 pi-catalog 에는 없어 `scripts/lib/ohMyPiModel.ts` 가 3.7 메타데이터를 덮어 쓴다. 모든 슬롯 기본값(llmClient·modelCatalog·modelPresets·modelRoles·ohMyPiProviders·ultrabrainConfig·providerSelection)이 Argon 이고 저장된 옛 기본 3.8 은 승격된다. 컷신 독립 심사자(`cutsceneCritic`)는 독립성을 위해 3.8 로 남겼다. 계약 테스트 기대값은 고쳤으나 돌리지 않았다.
- **`author_pixel_art`**(`src/editor/tools/pixelArtTools.ts`, 순수 변환 `src/editor/pixelArt/rowsImage.ts`): 행 문자열+팔레트로 object(16px 칩셋 끝에 `bakeWorkshopObject` 로 구워 `workshop:<이름>`, `stamp_tileset_object` 로 놓음) · charset(24×32, 방향별 stand+선택 stepA/stepB, 안 주면 다리 1px 자동 걷기, left 생략 시 right 뒤집기) · picture(컷신 소품, 배경으로 맵을 가리지 말 것). 확대 미리보기를 `toolAdapter.ts` 가 모델에 돌려준다. **3/4 object-gate 는 배선돼 있지 않다** — 결과 요약이 «관문 영수증 없음»을 말하며 공용·스토어 게시 금지. 한글 이름은 id 가 비면 해시로 대신한다.
- **`author_actor_charset`**: 파라미터 생성기(체형 4종), 자유 도트가 필요하면 `author_pixel_art` kind charset.
- 측정 검사(`cutscenePreview/probe.ts`): 색조 알파 <0.2, 주체가 가장자리에 걸려 잘리는 시간 ≥40% 를 조수에게 되돌린다. 잘림 검사는 2026-10-14 실행 2회에서 한 번도 걸리지 않았다(원인 미조사). 증거 보고서: `~/claude-viz/argon-report.html`.

### 대형 유닛 walker · smash — 세계가 반응하는 행군 (2026-10-14)

- `author_pixel_art kind:"walker"` — 전투기계·괴수·탈것처럼 큰 유닛은 24×32 칩셋을 키우지 않고 **원본 해상도**(32×32~160×192, 모든 프레임 같은 캔버스)로 찍는다. `directions:{right:{stand,stepA?,stepB?}, left?, down?, up?}` — 반대쪽은 뒤집고 없는 방향은 옆모습으로 채운다. 프레임은 `cutscene_char_<slug>_0_walk<Dir><0-2>` 로 등록돼 `script_cutscene_staged` 배우 `resourceId`(결과 값) 하나로 걷기 전체가 붙는다(scale 100). 걷기 자동 생성은 높이/32 px 만큼 다리 한쪽을 든다.
- `script_cutscene_staged` 새 단계 `smash` — `{tile:{x,y}, w?, h?, layer?, tileId?, effect?, intensity?, ms?, resourceId?}` 가 흔들림 + 파티클 + 효과음 + 맵 칸 교체(`changeTile` 비트 → 지형 변경 명령, 컷신 뒤에도 남음)를 한 번에 낸다. 비트 `changeTile`(`CutsceneChangeTileBeat`, 최대 64칸)이 `src/editor/cutscene/index.ts` 에 새로 생겼다.
- 프로브(`cutscenePreview/probe.ts`): 큰 유닛(화면 높이 20%↑)이 100px↑ 이동하는 8초↑ 컷신에 `changeTile` 이 하나도 없으면 「무게감 없음」 이슈.
- 도구 정책 문장은 `src/ai/toolCapabilityIndex.ts` cutscene-art 항목(대형 유닛은 walker, 행군은 화면 밖 진입→퇴장·멈추지 않기·smash).

### 사람 비율·지문·색조·자세 (2026-10-15, 오프닝 1라운드 장면 분석 뒤)

- **사람은 항상 영웅 크기(100%).** 예전 안내(「charset 걷기 200%·scale 250~300」)가 영웅 1배 옆에 3배 블록 인물을 만들었다 → 안내 삭제. `script_cutscene_staged` 는 charset 배우를 100% 로 고정하고, 큰 유닛은 `author_pixel_art kind:"walker"`(≥48px 네이티브)로만 만든다. 점프 `_pxw_` 그림은 배율 무시.
- **지문 금지.** 대사창의 «(불길이 …)» 같은 괄호 지문은 거절(속마음 context:"thought" 는 괄호만 벗겨 통과).
- **색조.** `tintPreset` night·moonlit·dusk·dawn·storm·ember·sickly. 손으로 준 어두운 색조가 흰 눈을 연보라로 씻기만 하면(밝은 블렌드 > 150) 거절. 요청에 밤이 있는데 오프닝 이벤트에 tint 가 없으면 관문이 막는다(`openingProduction.inspect`).
- **자세.** `look.angle` 90° 근처로 눕는 척 금지 → `pose fallen|fallenLeft|crouch|normal`. 스테이지 `pose` 단계는 맵 위 배우에게 스프라이트 자세 beat 를 낸다.
- **장면 연속성.** 시작 맵 오프닝이 `transfer` 로 옮긴 도착 맵에 `trigger:auto` 연출이 없으면 관문이 막는다(침실→마을 뒤 아무 일 없던 실측).
- 공급자 흔들림 재시도 패턴(upstream_server_error·socket closed·unknown provider·transient 400, 한도 4)과 로딩 문구 「n / 5」, 대사 한글 어절 줄바꿈(`word-break: keep-all`)도 같은 변경에 있다.

## 몬스터 자유 경로 도구 (monster-free-b, 2026-10-14)

`monsterTournamentTools.ts`: `build_monster_tournament`(포획 없는 대회형, rounds 2~8) · `build_monster_expedition`(체육관 없는 탐험형, rounds 2~5, 결과 `groundMapIds`).
`monsterBatchTools.ts`: `define_monster_families`(계통 최대 40, 계통별 원자적·부분 실패는 `data.failed`) · `rename_monster_species`(최대 60, 적·무리·대사·도감 설명까지 전파).
`configure_monster_system` 에 `capture:false`(포획 없는 파티 전투 모드), `build_monster_game.startTheme` 에 `volcano`.
요청 분류·키트 시작 맵 이동·한계는 `openwiki/monster-expedition.md` 「자유 경로 · 대회형/탐험형 · 계통 일괄 도구」 절.



## 몬스터 캠페인 규모 인자화 · 정의 일치 검사 (2026-10-14, monster-free-a)

2026-10-14 자유도 감사(`~/claude-viz/monster-free.html`)에서 `build_monster_game` 은 늘 72맵·60종·8체육관·142연결을 만들고
검수(`monsterGameReview.ts`)도 그 상수로 막았다 — 「체육관 3개」「체육관 없이」를 말해도 8관 캠페인이 나왔다.

- **몬스터 낚시 (2026-10-16, 깊이 감사 #9):** `configure_fishing` 의 `catches[]` 항에 `fishId` 대신 `speciesId`(+`levelMin/levelMax`·계절·시간대·날씨)를 쓰면 낚였을 때 아이템 대신 그 종의 야생 전투가 열린다. 저장 형태는 `FishingSpotDefinition.monsterCatches`(어종 `catches` 와 한 가중치 풀에서 함께 뽑힌다). 도구는 종 id 존재와 그 종 적이 든 비트레이너 troop(`src/project/wildTroops.ts` `wildTroopIdForSpecies`, `define_monster_families spawn` 이 만드는 `troop_wild_<종>` 포함)이 없으면 거절한다. 런타임은 `attemptFishingCatch` 가 `{kind:'encounter',troopId,level}` 를 돌려주고 `interactWithLifeField` 가 같은 모양으로 전달해 플레이 장면(`runRandomEncounterBattle`)·`run_scene_test`(`fishing encounter <종> … : victory`) 둘 다 야생 인카운터와 같은 전투 경로로 싸운다. 참조 검수·복구(`io/references.ts`)는 사라진 종·무리를 가리키는 `monsterCatches` 항을 버린다. 확인: `bun scripts/qa/poke-audit-fix/fishing-probe.mts`.

- **규모 인자:** `build_monster_game(create)` 의 `gymCount`(0..8, 기본 8)·`speciesCount`(6..60, 기본 60). 기본(인자 없음)은 이전과
  바이트 단위로 같다(여섯 옵션 변형 sha 비교로 확인). 만드는 쪽은 `src/project/examples/monsterExpedition/campaignPlan.ts`
  (`campaignShape`·`campaignLevels`·`retellForGymCount`) 한 곳이 정한다 — N관은 마을 1..N, 4관부터 박물관, 5관부터 밤막회사 지부,
  리그 방 7+→5·4+→3·1+→1·0관→없음(관측탑 보스가 엔딩), 0관은 체육관 없는 마을 둘에 「조련사 회관」. 레벨은 마지막 체육관에 맞춰 줄인다.
- **계획(`system.monsterCampaign.plan`):** `{gyms,species,maps,links}`. 검수 하한(맵·종·배지·연결)은 이 계획에서 읽고
  없으면 옛 상수(72/60/8/142). `shapeMonsterCampaign.ts` 가 모양을 검증한다.
- **요청 문장 → 인자:** `monsterGameRequest.ts` 의 `parseMonsterCampaignScale`(한글 수사·「없이」·「8개를 5개로」·「4 gyms」).
  `requestsEmeraldMonsterGame` 은 「포켓몬」 낱말이 없어도 「몬스터 수집/포획/육성 게임」 장르 낱말을 받는다(키워드 분기 제거).
  규모 한 줄(`monsterScaleNote`)이 시스템 프롬프트·의도 메모에 붙고, `PiMonsterGameProduction` 은 요청한 체육관·종 수와
  만든 캠페인이 다르면 완료를 막는다.
- **`configure_monster_campaign` 재작성:** `definition` 안쪽 스키마(`speciesNotes` 는 `{speciesId,note}` 배열 — Gemini 는 자유 키
  객체를 400 으로 거절), 병합 의미(준 칸만 바꿈), 항목 수를 줄이는 덮어쓰기는 `allowShrink:true` 가 없으면 거부,
  `badgeCount` 는 `resizeCampaignGyms`(`resizeGyms.ts`)로 정의·관장 이벤트·잠금·서사를 함께 줄인다(늘리지는 못함).
  새 blocker 를 만드는 변경은 거부(`monsterCampaignConsistency.ts`). 이 검사(`checkMonsterCampaignDefinition`)는
  `qa:game check` 의 monster 검사(`src/qa/gameCheck/monster.ts`)에서도 돈다.
- 남은 한계: 화산 같은 시작 풍경은 아직 meadow·desert·snow·coast 뿐(키트 적용·테마는 monster-free-b). 체육관 없는 마을의 회관은 체육관
  모양 건물이다. `resizeCampaignGyms` 가 줄인 체육관 맵은 건물·퍼즐이 남은 빈 시험장이다(관장 대사만 정리).

## 세계 변형판 · 장소 입구 · 지형 조우 (2026-10-15, worker B, FF6급 감사)

- `derive_world_variant {baseMapId, newMapId?, name?, preset?:"ruin"|"none", flood?, rifts?, fissures?, recolor?, forest?, zones?, palette?, ruinIcons?, icons?, journey?:"free"|"keep", variantOps?, copyEvents?, preview?}` —
  파멸 전/후 같은 대륙. 모르는 키는 거절(허용 목록을 메시지에 준다). `preview:true` 는 저장 없이 도식·통계만(몇 초). 결과 `data.diff`(구조·땅 변화 %, 구역별), `data.journeyCheck.notes`.
  기본 preset `ruin` = 침수 3칸·자동 균열·바닥 갈아엎기·고사목·ruin 색 표·폐허 아이콘 70%. 라벨 「세계 변형판 만들기」.
- `link_world_entrance {worldMapId, links:[{place|x,y, toMapId, toGate?}], autoMatch?, fade?}` — 월드맵 장소 입구 ↔ 던전·마을 양방향. 던전은 `던전 입구` 표식이 문 칸을 알려 준다.
  `autoMatch:true` 는 이름·id 가 같은 맵이 정확히 하나일 때만 잇는다. 결과 `data.unlinkedPlaces` = 입구 이벤트가 없는 장소. 라벨 「월드 입구 잇기」.
- `author_dungeon` 2026-10-22 인자 추가: `floors`·`direction`(여러 층 + 계단 잇기) · `populate`(rpg 기본 켜짐: 적·상자·보스·쉼터) · `troops` · `flooded` · `puzzle:"lever"` · `lair` · 2026-10-23 `rebuild`(이 도구가 지은 던전 맵을 같은 자리에서 다시 짓기). 채운 뒤 결과의 `data.placed` 가 실제로 놓인 수다. 자세한 규칙은 `openwiki/beodeul-city.md` 「조수 던전 시험 후 고친 것」.
  - 쉼터 세이브(2026-10-30): 맵 칩셋에 세이브 받침 키트(id 에 `crystal-pedestal`·`save-point` 등, 버들항 `bd-pick-dungeon-theme-crystal-pedestal`)가 있으면 `place_savepoint objectId:"kit:<칩셋>/<키트>"` 로 세운다(받침 윗칸이 빈 바닥인 자리만). 없으면 옛 크리스탈 걷기 칩 — 그 칩(보라 수정이 맥동)이 버들항 던전 층마다 「움직이는 바위」로 읽혔다. 층 계단·입구 문이 닫힘/열림 키트 문이면 문 열기 명령이 들어간다(`openwiki/editor-event-commands.md` 키트 문).
- `author_dungeon.entrance:{fromMapId, place|x,y, fade?}` — 짓는 즉시 야외 입구와 양방향(고아 맵 방지). 모르는 키·없는 장소는 거절하며 `link_world_entrance` 로 우회하는 문장을 준다.
  `author_dungeon` 최상위도 이제 모르는 인자를 거절한다(`style` 추가). 의도 선언·capability index·contextBuilder 24번 줄에 같은 안내.
- `set_encounter_table` 항목 조건: `terrainId`(지형 레코드 id)·`locationId`(구역 id·이름) 추가, 모르는 조건 키 거절. 세계 지도 `terrain_world_*` 레코드는 지도 빌드 때 생긴다.
- 실행 근거: `qa-runs/ff6b`(gitignore) — 변형 diff 46%·두 지도 렌더 비교, 던전 왕복 `run_scene_test`, 지형별 조우·배경·조우율 표.

## 필드 스킬 게이트 증명: `useFieldSkill` + `partyKnowsSkill` (2026-10-15, FF6 수정 C)

`run_scene_test` 스텝 `{kind:"useFieldSkill",skillId,target?,actorId?}` 는 메뉴의 필드 스킬(`skill.fieldCommonEventId`)을 바라보는 앞 칸에 쓴다(`sceneTestRunner.runUseFieldSkillStep`, 배우는 `prepareFieldAbility`, 몬스터 파티원은 `recordFieldAbilityTarget`). 파티가 스킬을 모르면 아는 파티원 목록·고칠 도구(`upsert_actor.learnedSkills`, 장비 `grantsSkillIds`, `learnSkill`)를 오류에 싣는다. 이벤트 조건 `partyKnowsSkill{skillId,present?}`(`event_command` 조건 스키마 `skillId`)로 길을 잠그고, 「알기 전엔 막힘 → 쓰면 열림」을 한 시나리오로 증명한다. `qa:game check` 자동 플레이도 같은 경로로 필드 스킬 게이트를 통과시킨다(상세·한계: `openwiki/testing.md` 「필드 스킬 게이트 시험」).

## 무대 공연 도구 — author_stage_performance (2026-10-15, FF6급 감사 #31)

- `author_stage_performance {mapId, eventId?, x?, y?, trigger?: action|auto, once?, skippable?, letterbox?, curtainRise?, leaveDark?, acts:[…]}` (`src/editor/tools/stagePerformanceTools.ts`, 도메인 event, 라벨 「무대 공연 짜기」).
  오페라·콘서트·연극 한 장면을 막(act) 목록으로 받아 시각표를 코드가 계산하고 `script_cutscene` 비트로 컴파일해 그 검증·커밋 경로를 그대로 지난다(새 그림·새 소리 없음).
- 막 종류: `backdrop`(먼 배경 리소스 전환·분위기 색 tint "R,G,B,알파") · `curtain`(close/open) · `spotlight`(주변 어둡게 + 인물 잔상·반짝임, on:false 로 끔) · `lyric`(가사 자막 — `container:"corner"` 비차단 자막을 줄마다 `ms` 만큼 기다림;
  자막 수명 = 코너 대사 공식 `min(7000, max(2200, 1600+글자×90))`, 더 길게 잡으면 빈 화면 경고) · `chorus`(2~3명 `voices` 가 `staggerMs` 간격으로 겹쳐 뜸 — 화면 구석 자막은 3줄까지만 쌓여 4명은 거절) ·
  `cue`(파티클 8종·flash·shake) · `music`(이미 있는 BGM/SE 리소스) · `pause`.
- 모르는 인자는 최상위·막·줄·목소리 모두 거절한다. 결과 `data.timeline` 에 막별 시작·끝 ms. 화면 색조는 컷신이 끝나도 남으므로 막을 닫거나 색을 입힌 채 끝나면 도구가 끝에 0.7초 페이드로 되돌린다(`leaveDark:true` 면 그대로 — 맵 이동으로 이어 붙일 때).
- 시험: `ct-stage-performance`(`scripts/qa/runtime/ct-stage-performance*`) — 시작하자마자 도는 공연, 합창 두 줄이 동시에 코너 자막으로 쌓이고 끝나면 어두운 화면이 남지 않는다.

## `place_field_obstacle` — 비전머신(HM) 필드 기술 게이트 (2026-10-15, poke-fix-p Phase 2)

포켓몬식 「절단·괴력·파도타기·플래시·폭포 오르기」 를 한 호출로(`fieldObstacleTools.ts`, 이벤트 도메인). 새 런타임 개념이 아니라 #2602 의 `partyKnowsSkill` 조건 + 스킬 `fieldCommonEventId` + `changeTile` 의 조립이다.
- 인자: `mapId,x,y,kind(rock|tree|water|waterfall|dark),requiresSkillId?,skillName?,machine?(hm|tm|none),tile?,passTile?,direction?,length?,hint?,blockedText?,id?`. 모르는 키는 가까운 이름을 알려 주고 거절.
- 만드는 것: ① 막는 지형 — rock·tree 는 칩셋(`monster_wild`)의 실제 타일(`깨지는 바위`·`자르기 나무`)을 길 칸에 깔고, water·waterfall 은 막힌 칸에서 시작해 `direction`·`length` 만큼 건널 다리(나무다리)·발판(디딤돌) 목록을 잡는다(타일은 기술을 쓸 때 `changeTile` 로 놓여 세이브에 남는다), dark 는 맵 `defaultLighting` 을 어둡게 한다. ② 투명 이벤트: 모름 → 안내(막힘), `partyKnowsSkill` → 「메뉴에서 쓰자」 안내, 열림 → 통과. ③ 필드 스킬(없으면 독자 이름: 덩굴 가르기·바위 밀치기·물길 열기·폭포 오르기·반딧불 소환, `unforgettable:true`) + 공통 이벤트(대상 이벤트 id 별 분기를 쌓음). ④ 기술머신 아이템 `item_hm_*`(book·사라지지 않음)/`item_tm_*`(한 번 쓰면 소모).
- 가르치는 법은 호출자가 잇는다: `data.itemId` 를 NPC·상자가 `changeItem += 1` 로 주게 한다. 몬스터 파티 게임에서 `learnedSkillId` 아이템은 **파티 몬스터에게** 쓴다(`machineSkillOf`·`teachMonsterSkill`) — 칸이 가득이면 `pendingSkillIds` 로 가서 메뉴에서 교체하되 `unforgettable` 기술은 후보에서 빠진다. 종별 제한은 `define_monster_species.machineSkillIds`(비면 모든 종).
- 플레이: 상태 메뉴 → 몬스터 기술 목록에서 필드 기술을 고르면 `PlayScene.useFieldAbility(instanceId, skillId)` — 몬스터는 MP·PP 없이 `partyMembersKnowingSkill` 로 아는지만 보고 쓰러진 몬스터는 못 쓴다(`prepareMonsterFieldAbility`, 러너와 같은 함수).
- 증명: `run_scene_test` `[walk adjacent, interact(막힘 대사), set inventory{TM:1}/useItem, useFieldSkill{skillId,target}, move through]`. `qa:game check` 자동 플레이는 `changeItem`(기술머신) → `useItem` → `useFieldSkill` 사슬을 스스로 밟고(`Goal.useItemAfter`), 대기 기술을 교체할 때 `unforgettable` 은 후보에서 빼며 필드 기술 대기는 위력과 상관없이 약한 기술과 바꾼다.
- 같은 `id` 로 다시 부르면(위치·종류를 바꿔 다시 놓기) 앞서 깐 막는 타일을 원래대로 되돌린 뒤 놓는다(옛 칸에 바위가 남지 않는다). 자동 플레이는 `worldFingerprint`(맵 덮어쓰기·스위치·셀프 스위치)가 바뀐 필드 스킬 사용만 확정하고, 아는 기술로 안 열리면 다음 비전서를 익히러 가서 줄지어 선 서로 다른 관문(물길→바위→덩굴)을 차례로 연다. 가방의 비전서 「사용」은 곧바로 가르칠 몬스터 선택 목록을 연다.
- 새 세이브 필드 없음(몬스터 인스턴스는 기존 `skillIds`·`pendingSkillIds`). 스킬 `unforgettable`·종 `machineSkillIds` 는 선택 필드(생략=기존 동작, 로드 보정 불필요).
- **우회로·폭 (2026-10-16 깊이 감사 #5)**: rock·tree 는 기본 한 칸이라 도로가 넓으면 옆으로 돌아 기술 없이 지나갔다(8칸 폭 도로에 한 칸 = 성공 응답). 이제 `span`(1..16, `direction` 방향 칸 수)·`fullWidth:true`(`(x,y)` 를 지나는 걸을 수 있는 칸 전체, 폭이 16 을 넘는 광장은 거절)를 받고, 막은 칸마다 이벤트 하나(`id`, `id_c2`…)가 같은 열림 스위치를 공유해 어느 칸 앞에서 기술을 써도 줄 전체가 열린다. 놓은 뒤 막은 칸 곁의 걸을 수 있는 덩이들이 장애물 없이도 이어지는지(3칸 이상 덩이 둘 이상으로 갈라지는지) 재서 `data.bypass`(true=우회 가능)·`data.roadWidth` 와 「우회로가 있습니다」 경고(필요한 `fullWidth`/`span` 안내)를 돌려준다. 같은 `id` 로 다시 부르면 보조 이벤트도 되돌려 치운다. water·waterfall·dark 는 종전과 같다. 검증: `scripts/qa/poke-audit-fix/obstacle-probe.mts`.
- **배지 게이팅·비전서 상자·「쓸까?」 (2026-10-16, poke-sys-field PR1)**: `requiresBadge`(1..16, 캠페인 `badges[N-1].switchId`, 없으면 `mx_badge_N`)·`requiresSwitchId` 를 주면 공통 이벤트의 열림 분기를 그 스위치 `fork` 로 감싼다 — **조사로 쓰든 메뉴로 쓰든** 배지가 없으면 「아직 ○○이(가) 없어 …말을 듣지 않는다」 안내만 나오고 열리지 않는다(기술은 아는 파티 전용 페이지 `기술은 알지만 조건 부족`). 조사 `know` 페이지는 안내 대사 뒤 `choices`(「○○!」/「그만둔다」)로 쓸까를 묻고 「예」는 메뉴 사용과 같은 열림 스위치를 켠다. `giverX`·`giverY`(+`giverMapId`) 를 주면 같은 호출이 `place_chest` 로 비전서 상자 `<id>_giver` 를 놓아 습득 경로까지 잇는다(안 주면 예전처럼 경고). 배지 스위치는 `mx_badge_N`(캠페인 `badges[].switchId`) — 체육관 승리 분기가 켠다. 증명: `scripts/qa/runtime/monster-hm.mjs`(픽스처 `monster-hm-fixture.mts`) — 스타터 → 상자 → 가방에서 가르치기 → 바위(배지 게이트: 모름/배지 없음 조사·메뉴 거절 → 배지 후 메뉴 사용) → 덩굴(조사 「쓸까?」 그만둔다/쓴다) → 길 열림 → 저장 → 새로고침·불러오기 → 열린 길 유지.
- `run_scene_test` 설명에 HM 체인 선행 조건(새 세션의 몬스터 파티는 비어 있음 → 스타터 이벤트를 먼저 지나기, 가방에 TM 넣기, useItem 대상 규칙, choose 는 대기 선택지가 있을 때만)을 적었다. `define_monster_families` 는 계통·단계별 `ability`(`define_monster_species` 와 같은 검증)·`machineSkillIds` 를 받고 응답 summary 와 `data.speciesIds`/`data.created[].species` 에 만든 id 를 돌려준다.

- **`kind:'gap'` 틈 건너뛰기·장대 도약 (2026-10-25, Fallen Star 2막 과제 3)**: 일반 RPG 필드 능력. `(x,y)` = 폭 1~2칸 막힌 틈(얼음 틈·구렁) 바로 앞의 걸을 수 있는 가장자리 칸, `direction`·`length(1..2)` 생략=자동 탐지(틈 너머 착지 칸이 걸을 수 있어야 함, 아니면 `gap-not-found`). 지형을 바꾸지 않고 다리도 놓지 않는다 — 양쪽 가장자리 칸에 발밑(`priority below`·조사) 투명 이벤트 `id`·`id_far` 를 두고, 능력 페이지(`actor present` = `requiresActorId` 배우가 파티에 있음, 그리고/또는 `partyKnowsSkill` = `requiresSkillId`; 둘 다 생략=`skill_field_vault` 「장대 도약」 생성)가 「뛰어넘을까?」 → `moveEvent @player` 이동 경로 `turn → jump(dx,dy = 방향×(폭+1)) → turn` 으로 건너편에 내려선다. 능력이 없으면 안내 대사. 돌아올 때도 건너편 이벤트로 같은 연출. `requiresSwitchId` 게이트·`machine:'hm'|'tm'`(gap 기본 `none`)·`giverX/Y` 도 받는다. 걸어서도 양쪽이 이어지면 `data.bypass:true` + 경고(지름길이지 게이트가 아님). `requiresActorId` 는 gap 전용(다른 kind 는 거절).
- **몬스터 잠금과의 관계**: `place_field_obstacle` 은 `MONSTER_ONLY_TOOLS` 에서 빠지고 `ARG_RULES` 로 옮겼다 — 몬스터 수집이 아닌 프로젝트(조수 실행)에서 `kind:'gap'` 만 통과하고 나머지 kind(HM 게이트)는 이전처럼 「몬스터 수집 잠금」으로 거부된다. 능력 색인 레시피 `field-ability-gap`(monster- 접두가 아니라 일반 프로젝트 프롬프트에도 실린다), 별칭 「장대 도약·틈 건너뛰기·얼음 틈」. 시험 과제 `harness-data/space-craft/seed.json` `fs2-gap-vault`.

## 포켓몬풍 필드·진행 규칙 도구 (2026-10-15, poke-fix-p)

- `place_trainer`(`trainerTools.ts`, 이벤트 도메인): 시야선 트레이너 한 명을 한 호출로 — `team:[{speciesId,level}]`(enemy·troop 자동, `trainerBattle`·포획 불가) 또는 `troopId`, `facing`·`sightRange`·`emote`·`approachSpeed`·`before/after/rematchLine/rematch`·`rewardGold/rewardItems`·`winSwitchId`. 모르는 키(`dialogue`·`reward` …)는 가까운 이름을 알려 주고 거절. `place_field_enemy` 는 야생 심볼 도구라 보상·재대결이 없어 트레이너를 그걸로 놓지 않는다.
- `set_type_chart {preset:'gen3'|'gen6'}`: 표준 17/18타입 표(preset 과 `multipliers` 를 같이 주면 그 칸만 덮어씀). 기본은 1세대 15타입이라 preset 이 없다. `define_monster_families` 는 기본(불·물·풀) 상성표면 요청 타입에 맞춰 표준 표를 자동으로 깔고 경고한다.
- `set_encounter_table` 항목: `levelMin/levelMax`(종 몬스터 트룹만 — 아니면 「다음 도구」를 알려 거절), `conditions.terrainId`(`'terrain_grass'`; `grass`/`tall_grass` 별칭). 옛 거절 안내(`minLevel`·`terrain`) 는 새 이름을 가리키도록 바꿨다.
- 패배·보상: `set_game_over {goldLossPercent}`(blackout 일 때만), `configure_game_systems {rewardPolicy:{expShare,trainerPrizePerLevel}}`, `configure_monster_system {captureShakesVariableId}`(변수 먼저 `create_variable`).
- 의도 선언(`intentDeclaration.ts` tools 설명)·능력 색인(`toolCapabilityIndex.ts` 레시피 `monster-field-rules`)·몬스터 프롬프트(`monsterGameRequest.ts`) 에 같은 안내를 넣었다. 도구 라벨은 `aiToolLabels.ts`.

## 팀 교대 전투 도구 (2026-10-15, FF6 수정 A)

- `set_project_settings` `battle.teams: [{id,name?,actorIds}]`(2~4팀, `[]` 해제) + `battle.teamSwapCost: free|gauge|turn`. 모르는 키(팀 객체 안 포함)·팀 id 중복·한 배우 두 팀·없는 배우(→ `upsert_actor` 안내)·팀 1개·빈 팀은 `ToolError`. 경고(`warnings`): 팀 없는 시작 파티원(첫 팀에 붙음)·시작 파티 배우가 없는 팀·strict 흐름(free/gauge/turn 동일)·팀 없이 비용만 저장.
  `[]` 로 해제하면 `teamSwapCost` 도 같이 지운다. 기본값 `gauge` 는 저장하지 않는다.
- `upsert_troop.teamSwapCost` — 그 적 그룹만 비용을 덮어쓴다(`null` 로 되돌림).
- 능력 색인 `battle-teams`(read → write → `simulate_battle`/`run_lint`). 동시 전투는 지원하지 않는다고 정책에 못 박았다 — 약속하지 말 것. 편집기: 시스템 탭 「팀 교대 전투」 카드, 적 그룹 「팀 교대 비용」.
- 계약 문서는 `runtime-battle.md` 「팀 교대 전투」. 새 도구는 없다(기존 도구 확장) — 라벨·의도 선언 변경 없음.

## 비행 시점 모드7 — place_vehicle flightView (2026-10-15, FF6급 감사 #31, 안 A)

- `place_vehicle {vehicle:"airship", …, flightView?: "mode7"|"flat"}` → `system.vehicles[비행선].flightView`(선택). **생략 = 기존 탑뷰와 바이트까지 같다**(필드가 저장되지 않는다). 비행선 외 탈것에 주면 무시하고 경고한다. 모르는 인자·값은 거절.
- 런타임 `src/player/playSceneMode7.ts` 한 파일(+ `PlayScene.update` 에서 `updateMode7(this, deltaMs)` 한 줄; `playSceneScreenDistortion.ts` 는 건드리지 않았다). 비행선을 타고 mode7 일 때만 카메라를 0.5배로 멀리 빼고
  WebGL 카메라 필터 `OprnMode7` 이 지평선(화면 위 20%) 아래 땅을 원근으로 눕히고 위는 하늘색으로 채운다(북쪽이 항상 위, 지도 회전 없음). 내리면 필터를 떼고 `applyStoredCameraState` 로 저작 배율을 되돌린다.
- 캔버스(비 WebGL) 렌더러: 멀리 보기만, 콘솔 경고 한 번. 비용 분기: 켠 뒤 90프레임 평균이 평소(지수 이동 평균)의 1.8배(최소 34ms)를 넘으면 필터를 끄고 멀리 보기만 남긴다.
- **알려진 한계**: 비행선·주인공 스프라이트도 필터를 지나 원근으로 납작해진다(스프라이트 스쿼시). DOM 층(대화창·그림·색조)은 왜곡되지 않는다. 카메라 연출 명령이 비행 중 배율을 바꾸면 이 파일이 다시 덮어쓴다.
- 시험: `ct-vehicle-mode7`(`scripts/qa/runtime/ct-vehicle-mode7*`; `QA_FLIGHT_VIEW=flat` 로 같은 비행의 기준 그림). 프레임 시간 비교는 헤드리스 스위프트셰이더에서 평소 16.7ms·비행 16.7ms(60fps 유지, 프레임 상한이 vsync 라 필터 비용은 이 호스트에서 검출 한계 아래).



## `upsert_item.heldEffect` — 지닌 도구 (2026-10-16, poke-depth PR4)

- 아이템 하나에 선언형 효과 하나: `item.heldEffect {kind, thresholdPercent?, healPercent?, healFlat?, status?, type?, percent?}`. `kind` enum = `healBelow|cureStatus|boostType|endureOnce|regen`, `status` enum = `poison|burn|sleep|freeze|paralysis|any`. **자유 키·자유 코드 없음.**
- 거절: 모르는 종류·필수 매개변수 누락(boostType 의 type)·상성표에 없는 type → `invalid-held-effect`(허용 값을 담음). `battleModel` 이 gen1 이 아니면 저장하되 경고. 레시피 `monster-held-items`.
- 플레이어가 지닐 수 있게 하려면 아이템이 가방에 들어와야 한다 — 상점·이벤트 `gain` 도 같이 만든다.



## `define_monster_species.ability` — 특성 (2026-10-16, poke-depth PR3)

- 종 하나에 선언형 특성 하나: `species.ability {name, description?, kind, type?, status?, stat?, percent?, healPercent?}`. `kind` enum = `immuneType|resistType|boostLowHp|immuneStatus|contactStatus|statMultiplier|endure`, `status` enum = `poison|burn|sleep|freeze|paralysis`, `stat` enum = `attack|defense|mind`. 종류별 필수 매개변수와 percent 범위는 스키마 설명과 `openwiki/runtime-battle.md` 「특성」에 있다. **자유 키·자유 코드 없음.**
- 거절: 필수 매개변수 누락·모르는 종류/값 → `invalid-species-ability`(허용 값을 담음), 타입 상성표에 없는 `type` → 같은 코드로 허용 타입 목록. `battleModel` 이 gen1 이 아니면 저장은 하되 경고.
- 원작 특성 이름을 그대로 쓰지 않는다(프로젝트 고유 이름). 레시피 `monster-abilities`.


## `upsert_state` 의 맹독·혼란 (2026-10-16, poke-depth PR2)

- `gen1MajorStatus` enum 에 `"toxic"`(맹독: 1/16 × 1,2,3…15) 추가, 새 enum `volatileStatus: "confusion"`(주요 상태와 겹치는 휘발 상태, 2~5 행동·절반 자해·교체/전투 종료로 풀림). 둘 다 **gen1 전투 모델에서만 작동** — 아니면 도구가 경고하고 일반 상태처럼 돈다. 자유 키 없음(enum 값만).
- 기술에 붙이기는 기존 `upsert_skill.stateEffects:[{stateId, chance, operation:"add"}]`. 독·강철 타입은 맹독에 안 걸린다.
- 이중 피해 금지: 맹독 레코드에 `runtimeEffects.hpDamagePercentPerTurn` 을 따로 주지 않는다(gen1 은 독 피해를 차례 말 잔여 피해로만 처리하므로 값이 쓰이지 않지만 의미를 오해하게 만든다).
- 레시피 `monster-status-conditions`. 규칙 정본은 `openwiki/runtime-battle.md` 「맹독·혼란」.


## `upsert_skill.statStageEffects` — 능력치 단계 (2026-10-16, poke-depth PR1)

- 울음(공격 −1)·칼춤(공격 +2, 자신)·연막(명중률 −1)·몸을 단단히(방어 +1) 같은 포켓몬식 능력 변화 기술. 상태(`state_attack_up`)로 흉내 내지 않는다 — 단계는 −6~+6 에서 쌓이고 교체하면 초기화되며 화면에 `ATK↑2` 알약이 뜬다. 규칙 정본은 `openwiki/runtime-battle.md` 「능력치 단계」.
- 인자: `statStageEffects:[{stat,stages,chance?,target?}]`(최대 4). `stat` enum = `attack|defense|spAttack|spDefense|speed|accuracy|evasion`, `stages` 는 0 이 아닌 −6~+6 정수, `chance` 0~100(생략 100), `target` = `target`(기술 대상, 기본)|`self`. **자유 키 객체 금지** — enum 값만 받으므로 Gemini 스키마 400 이 없다. 모르는 stat·0·범위 밖·모르는 키는 허용 값을 알려 주고 거절(`invalid-stat-stage-effects`). 빈 배열 = 해제.
- 쓰임: 보조 기술(`effect:{kind:"support"}`, `scope:"enemy"|"self"`) + 단계, 또는 피해 기술의 부가 효과(`chance:20`). 능력 색인 레시피 `monster-battle-depth`.
- 새 세이브 필드 없음(스킬 레코드의 선택 필드, 생략=기존 동작). 장르 잠금(monster-collect)은 칩셋 계열만 막으므로 이 도구와 상호작용이 없다.
- 증명: `simulate_battle`/`run_scene_test` 로 기술을 쓰고 대상의 `statStages`·문장을 읽는다(upsert 성공은 증명이 아니다).
- 참고: `docs/tool-catalog.md` 는 이 저장소에 없다(생성 스크립트가 낡았다는 메모의 그 파일) — 도구 행은 이 문서와 `toolCapabilityIndex.ts` 에 둔다.

## 세계 카드 AI 공개 범위가 걸리는 도구 (2026-10-16)

`read_project_wiki`(ids 포함)·`read_authoring_preset`(`world-story` 분야의 `world`)·`get_original_context`(`/world`)는 `project.world` 를 `aiVisibleWorld`/`aiVisibleEntities` 로 거른 뒤 돌려준다 — 카드에 `visibility: "ai-hidden"` 이면 이름·id·관계 메모까지 나가지 않는다. 새 읽기 도구가 `project.world` 를 모델에 돌려주면 같은 필터를 부르고 `test/helpers/worldAiPaths.ts` 에 경로를 등록한다.


## `upsert_skill.weather` — 날씨 기술 (2026-10-16, poke-depth PR5)

- 기술 하나에 선언형 날씨 하나: `skill.weather {kind, turns?}`. `kind` enum = `sun|rain|sandstorm|hail`, `turns` 3~8(기본 5). **자유 키·자유 코드 없음.**
- 거절: 모르는 kind·범위 밖 turns·모르는 키 → `invalid-skill-weather`(허용 값을 담음). `battleModel` 이 gen1 이 아니면 저장하되 경고. 레시피 `monster-weather`. 맵·트루프로 거는 날씨는 아직 없다.


## 연애 루프 도구 변경 (2026-10-16)

- `place_npc` `talkFriendship`(true | {delta}) — 그 NPC 와의 대화 한 번이 호감과 하루 칸(`system.socialLoop` 이 켜졌을 때)을 쓴다. 정의에 없는 키를 주면 **조수 실행(`ctx.assistantRun`)에서는 오류**로 거부한다(예전엔 말없이 버려 「호감 대화가 안 켜진다」). 예제·직접 실행은 그대로.
- `set_deadline_ending` — 시간 시스템이 꺼져 있으면 거절하지 않고 기본 시계로 켠다(2026-11-11: 6시~새벽 2시, `forceSleep:true` 라 하루가 저절로 넘어간다 — 결과에 영어 알림. 「7일이 지나면 끝나게」 한 줄이 `time-system-required` 로 거절되던 것). 「N일 뒤 결말 판정」(2026-10-16: `tiers[].characterId` 로 다인 문턱, 시간표는 요일 없음·페이지 `weekday` 조건 — `harnesses/romance-scene.md` 「2차 수리」): 공통 이벤트 `ce_deadline_ending`·변수 `var_days_elapsed`·`timeSystem.onDayEnd` 를 연결한다. 엔딩 조건에 `friendshipAtLeast`(npcKey, value) 사용 가능(`EndingCondition`, shape 검증 `io/shape.ts`).
- 장르 잠금 프리셋 `romance` 추가 — 위 「장르 칩셋 잠금」과 같은 구조(허용 칩셋 계열 oprn-campus·oprn-modern·oprn-jp, 비허용 계열 시공 도구 숨김). 정의·기본값은 `openwiki/harnesses/romance-scene.md` 「연애 인터뷰 기본값」.


## `upsert_item.captureProfile.condition` — 조건부 볼 (2026-10-16, poke-depth PR6)

- 포획 도구 하나에 선언형 조건 하나: `captureProfile.condition {kind, multiplier, types?, step?}`. `kind` enum = `type|firstTurn|turns|repeat`, `multiplier` 1.1~8, kind=type 은 `types`(system.typeChart.types 값 배열) 필수. **자유 키·자유 코드 없음.**
- 거절: 모르는 종류·필수 매개변수 누락·상성표에 없는 타입 → `invalid-capture-condition`(허용 값을 담음). 레시피 `monster-capture-balls`. 볼 그림은 만들지 않는다 — 기존 `iconResourceId` 를 재사용한다.

## `upsert_item` 몬스터 필드 아이템 — 부활·PP·이상한 사탕·진화의 돌·가방 포켓 (2026-10-16, poke-sys-items)

- 새 스키마 필드(전부 선택, 기본값이면 저장 바이트에 안 나온다): `careProfile.levelUp`(1~10, 이상한 사탕), `ppRecovery {flat, percentMax}`(에테르류), `pocket`(`items|balls|machines|held|key`). `careProfile` 은 `type:"special"`, `ppRecovery` 는 `type:"medicine"` 에서만 실행되므로 `coerceMonsterFieldItem` 이 종류를 바꾸고 경고를 돌려준다. `careProfile` 이 올바르지 않으면 `invalid-care-profile`.
- 부활 = `onlyEffectiveOnDeadActors:true` + `hpRecovery`(캠페인 기본 `mx_revive` 부활의 깃털). **진화의 돌은 별도 필드가 없다** — 아이템을 만들고 종의 `evolutions[].requires.itemId` 로 가리키면 `isEvolutionStone`(`monsterEvolutionItems.ts`)이 알아보고 필드 메뉴에서 쓴다.
- 가방 포켓(`playerBagPockets.ts` `bagPocketOf`): `item.pocket` 이 먼저, 없으면 포획 도구→볼, 기술머신→기술머신, `heldEffect`→지닐 도구, `occasion never`·스위치·장비→중요한 물건, 나머지→도구. ItemType 은 보지 않는다. 몬스터 파티 게임에서만 켜지고 다른 장르의 아이템 화면(분류 필터)은 그대로다.
- 조수 입구: `toolCapabilityIndex` 레시피 `monster-field-items`, `toolAliases`(부활약·진화의 돌·이상한 사탕·에테르·가방 포켓…), `monsterGameRequest` 지시문 한 줄. 자료집 아이템 카드에도 「레벨 올리기」 칸(`db-field-item-care-level-up`).

## `upsert_item.repelSteps` / `escapeTo` · `configure_monster_system.escapeGraceSteps` — 필드 도구 (2026-10-16, poke-sys ②)

- 벌레퇴치 = `item {repelSteps: 1~9999, repelBelowLead?: boolean, occasion:"field", scope:"none", consumable:true}`. 탈출 로프 = `item {escapeTo:"entrance", occasion:"field", scope:"none"}`(던전·동굴 맵 mapRole `dungeon` 에서만, 마지막 입구로). 거절: `repelSteps` 가 1 미만·정수 아님 → `invalid-repel-steps`, `escapeTo` 가 "entrance" 아님 → `invalid-escape-to`. occasion 이 field/always 가 아니거나 scope 가 none 이 아니면 저장하되 경고. 둘을 한 아이템에 쓰면 벌레퇴치가 먼저 적용된다는 경고.
- 도망 성공 뒤 무적 걸음은 `configure_monster_system {escapeGraceSteps: 0~99}`(생략 시 몬스터 파티 게임 4, 0 = 끔). 프로젝트 저장 정규화가 0을 포함해 남긴다.
- 낚싯대는 새 도구가 아니다: `configure_fishing` 의 몬스터 어획(`catches[] {speciesId,…}`) + `upsert_tool_action {action:"fish", itemId}` 로 잇고, NPC `changeItem` 으로 낚싯대를 준다. 기본 `build_monster_game` 캠페인에는 이미 들어 있다. 능력 색인 `monster-field-items`, 별칭 「벌레퇴치·탈출 로프·도망 무적·낚싯대」. 자세한 런타임 동작은 `openwiki/monster-expedition.md` 「야생 조우 보호·필드 도구·낚시」.

## 이야기형 연애 기본값 `apply_romance_preset` (2026-10-25, 시타마치)

인터뷰로 시작하지 않은 프로젝트(대표 데모·빈 프로젝트에서 조수가 연애 게임을 짓는 경우)에는 `applyRomanceDefaults` 가 아무 일도 하지 않아 체력 하트 「514/514」 HUD 가 그대로 남았다. `applyRomanceDefaults(project, {force, dayLoop})` 가 생겼다: `force:true` 면 인터뷰 장르가 아니어도 깔고, `dayLoop:false` 면 시간·소셜 루프(기한 결말)를 깔지 않으며 HUD 는 시계 없이 호감 위젯 하나(`storyRomanceHudConfig`)다. 조수 도구 `apply_romance_preset({dayLoop?})`(`gameSystemToggleTools.ts`, 이름표 「연애 기본값 깔기」). 엔딩 화면은 캡션·요약을 `.ending-final-meta` 세로 묶음에 넣어 긴 엔딩 이름이 두 줄이 되어도 「플레이 시간」 줄과 겹치지 않는다(`playSceneOverlays.ts`, `gameOver.css`).

### 대화 중 인물 보이기 `system.dialogueKeepActorsVisible` (2026-10-25)

시타마치 after VQA 두 검수자가 모두 1순위로 짚은 결함: 필드 대사창(아래)과 선택지 창(가운데)이 화면 아래 절반을 덮고 카메라는 주인공을 화면 가운데에 두므로, 마주 서서 말하는 두 사람이 창 뒤에 숨는다. 이 설정을 켜면 `src/player/dialogueCameraLift.ts` 가 프레임마다 덮개(`.dialogue-overlay .dialogue-box`·`runtime-choices`) 윗변을 재고, 주인공을 따르는 카메라의 추적 오프셋을 내려 주인공을 빈 띠의 55% 높이(최소 20%)에 둔다. 맵 아래 끝·화면보다 작은 방(전철 칸)에서는 그 동안만 카메라 경계 아래를 같은 만큼 늘리고(늘어난 곳은 창 밑), 창이 닫히면 오프셋과 경계를 되돌린다 — 경계는 그 사이 맵 이동이 바꾸지 않았을 때만 되돌린다. 카메라 고정·이동 연출 중에는 손대지 않는다.
- 조수: `set_project_settings({dialogue:{keepActorsVisible:true}})`. `apply_romance_preset` 도 값이 없을 때 켠다. false 도 저장한다(연애 기본값이 저작자가 끈 값을 다시 켜지 않게).
- 시험: `test/dialogueCameraLift.test.ts`, 하네스 과제 `dialogue-keeps-speakers-visible`(scene-lessons-seed, 19528).
헤드리스 러너(`sceneTestRunner`): 선택 → 장소 이동으로 끝나는 이벤트 뒤, 도착 맵 자동 실행이 선택지에서 기다리면 그 안쪽 해석기를 그대로 들고 간다(예전에는 «Nested interaction still waiting» 실패로 자동 플레이가 첫 장면에서 멈췄다).

### 장르 기본값 걷어 내기 — HUD·오프닝 그림·결말 그림 (2026-10-25, 시타마치 2차)

사용자가 시타마치를 보고 「오프닝이 에디터 기본 같다·기본 HUD·엔딩 약함·차도 위 NPC」를 짚었다. 조수가 직접 고칠 수 있게 한 것:
- **HUD 저작** `set_project_settings({fieldHud:{theme?, font?, menuStyle?, objective?, widgets:[…]}})` — `font` 는 `HUD_FONTS` 열거(auto·pixel·round·clean, 모르는 값은 거절)로 `system.fieldHud.font` 에 저장된다. 런타임 `src/player/fieldHud.ts` 가 위젯 판 `data-font` 로 읽고, auto 가 아니면 무대에 `data-hud-objective-font` 를 걸어 HUD 판 밖의 「현재 목표」 줄도 같은 글꼴로 바꾼다(`fieldHud.css`; 2026-10-30 전에는 스키마에 칸이 없어 조수가 준 글꼴이 버려졌다). 위젯 칸은 모두 열거된 이름 있는 속성(자유 키 없음). `widgets` 를 주면 통째로 바꾸고 테마 기본 위젯(체력·시계·도구)은 끈다. `widgets:[]` = HUD 끔. `source:"variable"` 은 없는 변수면 거절. 연애 기본값은 `widgets` 가 정해져 있으면 손대지 않는다. 시타마치: 「소원 등롱 n / 3」 하나(`condition:"nonzero"`, 왼쪽 위 종이 판).
- **붓 그림 오프닝** `place_opening_background({…, resourceId, sampling:"linear"})` — 기본 nearest 는 도트·맵용이고, 1672×941 일러스트를 480×270 무대에 줄이면 계단처럼 깨진다. `mapId` 배경은 항상 nearest. 시타마치 오프닝 = 이 이야기용으로 생성한 다섯 장(공용 전신 초상으로 만든 참조 시트로 인물 일치, 감독 선택, 출처 `public/assets/generated/title/shitamachi-keyart-provenance.json`) + `animate_opening_camera` 천천히 밀기 + 자막.
- **결말 순서**: 맵 위 마지막 대사 → `fadeOut` → `showPicture`(결말 그림, 480 무대에 29%) → `triggerEnding` → `define_ending.epilogue` 첫 비트 `{kind:"picture",action:"show"}` 위로 «그 뒤» 와 다른 인물 각자의 매듭 → 엔딩 카드. 첫사랑(`firstLove.ts endingOpen`)과 같은 모양.
- **장면 그림(CG)**: 고백 순간·옛 사진처럼 이야기 중간의 한 장면은 `showPicture`(opacity 0) → 같은 그림 opacity 255 `durationMs` 로 서서히 띄우고, 그동안의 대사는 흉상 없이 이름표만(`changeFace` 비움) — 그림 속 인물 위에 같은 사람 흉상이 겹친다. 끝나면 opacity 0 → `erasePicture`. 시타마치 `cgIn`·`overCg`·`cgOut`.
- **결말 카드 흉상 끄기** `define_ending.presentation.portraits:"none"` — 결말 그림에 이미 두 사람이 그려져 있으면 카드 위 커플 흉상을 그리지 않는다(`playSceneOverlays.buildEndingCg`). 기본 `auto`.
- **결말 글 판 자리** `define_ending.presentation.textSide:"left"|"right"|"center"`(2026-10-30) — 초상 없는 장면 엔딩(`data-ending-cg="scene"`)에서 에필로그 판·크레딧·끝 장·안내를 한쪽 44% 기둥으로 옮기고(`data-text-side`, `gameOver.css`), 비네트 중심을 반대편으로 민다. 결말 그림의 인물을 반대편 삼분선에 두라는 뜻 — 가운데 판(16%~84%)이 인물을 화면 끝으로 몰았다(첫사랑 r4). 기본 가운데.
- **결말 꽃잎 끄기** `define_ending.presentation.particles:"none"`(2026-10-30) — 엔딩 CG 위 분홍 꽃잎(`.ending-cg-petal` 14장)을 만들지 않는다. 비·밤 그림 위 꽃잎이 어긋났다(첫사랑 엔딩 C 폭우, r4 블라인드). 비우면 지금처럼 petals.
- **듣는 사람 흉상은 불투명**(`dialogue.css`·`dialogueStyles.css`) — 반투명(0.9·0.96)이면 뒤 배경이 비쳐 «유령»으로 읽혔다(VQA r1). 누가 말하는지는 밝기·크기로 가린다.
- **타이틀**: `set_title_screen({logoStyle:"gold", menuStyle:"plain"})` — 기본 창 메뉴·glow 글자는 차가운 파란 기본 스킨으로 읽혔다. 메뉴 글자 크기 `menuFontPx` 는 아직 도구 인자가 아니다(데이터 필드만 있음).
- 하네스 과제(scene-lessons-seed): `story-hud-replaces-genre-default`(19537) · `painted-opening-from-story-stills`(19538) · `ending-scene-then-final-image`(19539) · `npcs-stand-on-sidewalks`(19540) · `confession-cg-over-dialogue`(19541) · `lanterns-visibly-light`(19542).
- 조수가 스스로 못 한 것: 그림 생성 — 대표 데모 빌드는 헤드리스라 `generate_opening_image` 가 `image-generation-unavailable` 로 멈춘다. 감독이 같은 생성기(kaykai)를 직접 돌려 후보를 고르고 resolver 에 등록했다. 편집기 안 조수는 `generate_opening_image({referenceResourceIds:[인물 전신 초상…]})` 로 같은 일을 할 수 있다. NPC 를 «보도» 에 놓는 것 — `place_npc`·`add_street_walkers` 는 차도/보도를 가리지 않아, 칸 이름표(tileMeta label)를 읽어 자리를 감독이 골랐다. (2026-10-26 갱신: `add_street_walkers` 는 이제 보도·횡단보도로만 길을 찾고 차도 들를 곳을 거절한다 — `openwiki/modern-city.md`.)

## 연애 3차 수리 — 칩·ESC 메뉴·뼈대·완료 문 (2026-10-16, romance-fix-3)

- **인물 칩 = Modern1~3(24칸).** 장르 잠금 `romance` 에 `charsets`(families `modern`·`object`·`uploaded`, 주인공 기본 `oprn-charset-modern2` 칸 2)가 생겼고 `enableGenreLockSettled` 로 켠다(`romancePreset.ts`) — 켜는 순간 기본 로스터·주인공이 Modern 칩으로 옮겨진다. `charsetQuery.categoryOf()` 는 `tex_oprn_charset_modern*` 을 `people` 로 센다(이게 `object` 로 새서 「villager」「npc」 같은 일반 질의와 place_npc 기본값이 잠금 아래 0건이었다). `list_npc_graphics` 가 0건이면 `data.hint` 에 낱말 하나로 줄이라고 적는다(공백으로 이은 여러 낱말은 모두 맞아야 한다).
- **칩 겹침.** `place_npc` 는 잠긴 연애 게임에서 프로젝트 전체의 이미 쓰인 칩을 피하고(`usedCharsetGraphicKeysOnProject`), 다른 사람이 쓰는 칩을 명시하면 경고한다. `qa:game check` 의 `romance-npc-duplicate-chip` 은 이름이 다른 사람 둘이 같은 칩일 때만 센다.
- **뼈대 이름.** 연애용 뼈대(`ROMANCE_SKELETON`)는 「산책로 / 떨어진 수첩 / 산책로 끝 / 첫 만남의 끝」 — `ROMANCE_PLACEHOLDER_NAMES`. 팀 finish(`scripts/lib/piTeamRuntime.ts`)는 `romanceCompletionGaps()` 가 비어야 통과한다: 자리표시 이름이 그대로, 엔딩이 뼈대 하나뿐, 타이틀이 기본 문구면 거절(다른 거절과 횟수 공유, 최대 2회).
- **ESC 메뉴.** `usesRelationshipMenu()`(`relationshipMenu.ts`)가 참이면 `fieldMenu()` 가 `romanceFieldMenu()`(호감도·소지품·저장·불러오기·설정·타이틀로)를, 상태 메뉴 첫 화면이 HP/MP/EX 대신 호감 목록(`renderRelationshipOverview`)을 낸다. 저작자가 직접 정한 `meta.oprnFieldMenu` 의 항목은 그대로 따른다.
- **HUD.** 호감 판은 `panel: "dark"`, 이름은 `friendshipShortName`(「한서연 선배」→「한서연」, 2026-10-16: 괄호 설명과 앞 직함도 뗀다 — 「바리스타 선배 도윤」→「도윤」), `fieldHud.css` 가 호감 판 높이를 사람 수에 맞춘다. **기본 배치(2026-10-16 R06)**: 남은 시간·호감 목록은 `condition:"changed"`(값이 바뀐 뒤 3초, 대화·메뉴가 가리는 동안 바뀐 값은 다시 보일 때부터 센다 — `fieldHud.ts` `changedPending`), 시계는 모서리 작은 칩(`shape:"number"`, `autoAvoid`). 평소 지도·실내 위쪽을 덮지 않는다. 옛 기본 배치(조건 없는 세 판)는 `isLegacyRomanceHud` 로 알아보고 `applyRomanceDefaults` 가 새 배치로 바꾼다.
- **한계(미해결).** 상단 HUD 판이 맵 왼쪽 위를 덮는 것(구석 NPC 가림), 상태 메뉴의 긴 맵 이름 말줄임, Modern 칩 전용 얼굴 없음(얼굴 짝 없음 → 대사 얼굴 미표시), 실제 Argon 재측정(429 한도).

## `set_dialogue_system` — 대사창 읽기 보조 (2026-10-17, 미연시 시스템 UI 1단계)

- 정본 저작 데이터는 `project.meta.oprnDialogueSystem`(`src/project/dialogueSystem.ts`, v1). 도구는 부분 패치만 받는다: `language`(ko|en|ja|zh|auto), `backlog`/`auto`/`skip`/`hideButton`(boolean), `backlogLimit`(정수 20~500), `defaults{textSpeed·autoSpeed slow|normal|fast, skipScope read|all, windowOpacity 0.4~1}`. 자유 키 객체 없음(Gemini 400 방지), `additionalProperties:false`. 범위 밖 값은 고칠 방법을 담아 거절하고 저장 직전 `validateDialogueSystem` 이 한 번 더 막는다. 모르는 칸은 조용히 버리지 않는다.
- 저작이 없으면 옛 동작 그대로다. **관계 중심(연애) 게임만** 저작 없이도 기본 구성(네 기능 전부 켬)을 받는다(`resolveDialogueSystem`). 연애 프리셋(`romancePreset.ts`)은 저작본을 심고, `configure_field_menu` 의 romance/add/remove 와 `백로그` 명령이 같은 판정을 쓴다. 기능이 꺼진 게임의 ESC 메뉴에는 백로그 줄이 없다.
- 연결 지점: `aiToolLabels.ts` 라벨, `toolAliases.ts`, `gameSystemProduction.ts`(완료 가드: 연애 게임이면 백로그 꺼짐을 지적), `scripts/lib/piAgentRuntime.ts`, 안내 문서 `gameAuthoringPresets/romance.md` 한 문단.
- 사용자 기기 설정(텍스트 속도·오토 속도·스킵 범위·투명도)은 저작값이 아니라 `playerPreferences` 이고, 저작 `defaults` 는 기기 값이 없을 때의 시작값이다.


## 공용 규칙 모듈 `src/project/menuSystem.ts` — 자료집 「메뉴·시스템」 탭과 같은 검증 (2026-10-17, 미연시 3단계)

- `configure_field_menu`·`set_dialogue_system`·`set_vn_extras`·`review_game_systems` 가 쓰던 규칙 중 화면과 겹치는 것을 잎 모듈로 옮겼다: `menuSystemIssues`(어긋남 목록, `tool` 문장은 기존 그대로), `syncMenuFeatures`(메뉴 항목→기능 켜기), `syncMenuUiStyle`(메뉴 창 모양). 도구와 자료집 탭이 같은 함수를 부르므로 규칙을 바꾸면 한 곳만 고친다. 상세는 `openwiki/editor-database.md` 「자료집 「메뉴·시스템」 탭」.
- 동작 변화: `review_game_systems` 의 issues 에 `gallery-on-no-entry`(갤러리가 켜졌는데 저작 메뉴에 갤러리 항목이 없음)가 추가됐다.

## `set_vn_extras` — 갤러리·엔딩 목록·세이브 카드 (2026-10-17, 미연시 시스템 UI 2단계)

- 정본 저작 데이터는 `project.meta.oprnVnExtras`(`src/project/vnExtras.ts`, v1). 도구는 부분 패치만 받는다: `preset`(romance|default), `gallery`·`galleryShowLocked`·`endings`·`endingsHideUnseen`·`saveCards`(boolean), `language`(ko|en|ja|zh|auto|inherit). 자유 키 객체 없음, `additionalProperties:false`, 모르는 인자·잘못된 형식은 힌트가 붙은 `invalid-args` 로 거절한다. `preset:"default"` 단독은 저작을 지워 자동 판정으로 돌린다.
- 연애(관계 중심) 게임은 저작 없이 세 기능이 이미 켜져 있다 — `read_game_systems` 의 `vnExtras`(authored/effective/source/gallerySlots/endings)를 먼저 읽는다. 새 그림은 만들지 않는다: 갤러리 칸 = `showPicture recordInGallery` 그림, 엔딩 목록 = 저작된 엔딩 정의.
- `configure_field_menu` 로 갤러리·엔딩 항목을 넣으면 해당 기능도 같이 켠다(조용히 안 보이는 항목 방지). `review_game_systems`(issues)는 메뉴 항목과 기능 불일치, 엔딩 정의·CG 없음, 세이브 카드인데 백로그 꺼짐을 지적한다.
- 연결 지점: `aiToolLabels.ts`, `toolAliases.ts`(갤러리·엔딩 목록·세이브 카드 낱말), `gameSystemProduction.ts`, `scripts/lib/piAgentRuntime.ts`(선언 낱말·시스템 프롬프트 한 문단), 안내 문서 `gameAuthoringPresets/romance.md` 한 문단(+ `documents.json` 재생성: `node scripts/content/prepare-game-authoring-presets.mjs`), 연애 프리셋 `romancePreset.ts`.

## `set_vn_look` — 미연시 대사창 룩(프리셋·이름표·선택지·대기 표시·글자) (2026-10-17, vn-look-1)

- 정본 저작 데이터는 `project.meta.oprnVnLook`(`src/project/vnLook.ts`, v1, 저장 시 `validateVnLook`). 해석 함수 한 곳(`resolveVnLook` → `vnLookAttributes`)이 오버레이의 `data-vn-*` 속성과 `--vn-*` 변수를 만들고, 모양은 `src/styles/vnLook.css` 한 파일이 가진다. 새 그림·글꼴 파일은 없다(CSS 만, 종이 줄무늬도 그라데이션).
- 프리셋 8: `bar-tab`(반투명 바+이름 탭) `sakura-card`(파스텔 둥근 카드·하트) `paper-note`(따뜻한 종이) `office-bar`(깔끔한 그레이) `sea-glass`(청량한 바다 유리) `night-glass`(다크 글라스·금) `nvl-page`(풀스크린 글 페이지, 초상 숨김) `bubble`(말풍선). 소재 → 기본: campus→sakura-card, cafe→paper-note, office→office-bar, seaside→sea-glass, academy→night-glass.
- **옵트인**: 저작이 없으면 관계 중심(연애) 프로젝트만 소재별 기본 룩(`source:"setting-default"`, 소재는 기획서·제목·시작 맵 이름에서 `detectVnSetting`)을 받고, 그 밖의 프로젝트는 `undefined` = 옛 대사창 그대로(속성·변수 하나도 안 심음). 저작이 있으면 어떤 장르든 그대로 쓴다. 옛 프로젝트·옛 저장은 필드가 없을 뿐이라 로드·재생에 영향이 없다.
- 도구 인자는 enum 만(자유 키 객체 없음, `additionalProperties:false`): `preset`(+`default`=저작 삭제) `setting` `nameplate`(tab|pill|ribbon|preset) `choiceStyle`(bar|card|bubble|preset) `waitIcon`(arrow|heart|dot|preset) `fontScale`(small|normal|large) `lineSpacing` `letterSpacing` `readColor` `portraitEntrance`(none|fade|slide) `uiTheme`(match|legacy). 모르는 인자·범위 밖 값은 힌트가 붙은 `invalid-args`. preset/setting 을 주면 이름표·선택지·대기 표시 저작은 새 프리셋 기본으로 돌아가고, 글자 설정은 유지된다. 「카페 연애 게임인데 따뜻한 느낌」=`{setting:"cafe"}`, 「파스텔 카드」=`{preset:"sakura-card"}`, 「텍스트 크게」=`{fontScale:"large"}`.
- 흉상 배치 규칙(같은 날 PR #2814): 흉상·전신은 상자 위(위쪽 창이면 아래)에 서고 글 폭을 줄이지 않는다(`--runtime-dialogue-bust-text-reserve: 0`). 가운데 창은 흉상을 남는 높이(78px)에 맞춘다. 풀스크린 글 페이지는 초상을 숨긴다.
- ESC 메뉴(스킨 pixel)는 `uiTheme:"match"` 일 때 같은 `--vn-*` 색·모서리·그림자를 `--px-*` 토큰으로 받는다(`playerStatusMenu.ts` 가 루트에 `data-vn-theme`·변수를 심고 `vnLook.css` 하단이 매핑). 저장·불러오기 전용 패널과 설정 화면의 토큰 연결은 아직이다.
- 편집기 UI는 이 데이터·`validateVnLook`·순수 함수(`resolveVnLook`, `mergeVnLook`, `vnLookAttributes`, `VN_PRESETS` 표)만 가져다 쓴다 — 미리보기도 같은 해석 함수를 쓴다.
- 연결 지점: `aiToolLabels.ts`, `toolAliases.ts`(대사창 스킨·파스텔·글자 크게 낱말), `gameSystemProduction.ts`(요청 패턴·완료 가드), `scripts/lib/piAgentRuntime.ts`, `read_game_systems` 의 `vnLook`(authored/effective/source), 안내 문서 `gameAuthoringPresets/romance.md` 한 문단, 시험 `test/vnLook.test.ts`, 증거 QA `scripts/qa/runtime/vn-matrix*.scenario.mjs`(`vn-matrix-fixture.mts <dir> look '<oprnVnLook json>'`).
- 대사창 위치 규칙(2026-10-17, vn-bust-bottom-1): 흉상·전신 초상이 있는 대사는 위치 설정과 상관없이 항상 아래로 나온다(저장은 막지 않음). `set_vn_look`·`set_dialogue_system`·say/displayTextSettings `position` 설명과 `romance.md` 에 한 줄이 있다. 상세는 `runtime-pre-edit-routing.md` 「흉상·전신이 있는 대사는 대사창이 항상 아래」.

## 바로 깔기 `place_house` — 장식 정리 후 집 배치·`jp_city` 지원 (2026-10-17)

- `stampPlanner.ts` 의 `place_house` 보류 단계를 `stampPlaceRunner.ts` `expandStampHouses` 가 실행 시점 맵에서 `place_terrain_house`(또는 `jp_city` 에서 `quickHouseStyles` 가 비었을 때 `build_jp_city_building`)로 펼친다.
- 있는 그대로 `planQuickHouse` 가 통과하는 자리가 없으면 물·절벽·잠금·이벤트·보호된 집(`protectedHouseCells`)을 피하고 지울 수 있는 위층 장식·나무·풀만 걸리는 후보에 `tile_erase` 단계를 먼저 넣어 복제 맵에서 검증한 뒤 배치한다. 집 외관이 없는 타일셋이나 영역 크기 부족 사유는 수리·재시도에서 `깔 단계가 없습니다` 로 덮이지 않고 유지된다. 상세는 `openwiki/editor-ai-panel.md` 「바로 깔기」.

## `list_puzzle_presets` · `author_map_puzzle` — 상태 공간 모형(BFS) 퍼즐 프리셋 카탈로그 20종 (2026-10-20, jrpg-puzzle-presets-r2)

- `list_puzzle_presets` 는 20종 JRPG 퍼즐 프리셋 카탈로그(품질 등급 `tier:"quality"` 16종 + 옛 호환 `tier:"legacy"` 4종 — `dynamite_rock_blast`·`rolling_boulder_chasm`·`mirror_beam_refraction`·`minecart_track_switch`)를 돌려준다. 품질 프리셋 항목은 `quality` 메타데이터(`family`, `difficulty`, `mechanic`, `eventShapes`, `reset`, `hint`, `reveal`, `roomSize`, `sentence`, `call`)를 함께 제공한다.
- `author_map_puzzle` 은 `{mapId, presetId, puzzleId?, origin?, cells?, gateCell?, rewardCell?, solveSwitchId?, rewardItemId?, rewardItemName?, rewardGold?, nextMapId?, nextX?, nextY?}` 한 번의 호출로 `atlas_biome_interior`(손 도트 실내 20×15 방) 위에 상태 공간 퍼즐 방·2상태 기물(`PuzzleRoom` prop states)·단서 석판·해제 물결 연출(`revealInWaves`, 과도한 화면 섬광 대신 타일 물결 개방 + 미세 흔들림·파티클)·보상 상자를 원자적으로 시공한다.
- 시공 시점 검증: `puzzleMechanicCore.ts` 의 `analysePuzzleModel` 이 상태 공간 모형을 BFS 로 전수 탐색해 ① 시작 상태에서 정답이 아닌 reachable 상태가 2개 이상 존재함(단순 「조사→0번 선택지」 차단), ② 최단 해 길이 $\ge 3$, ③ 모든 오답·막다른 상태에서 정답 또는 리셋으로 돌아가는 경로가 있음을 증명하고, 실제 플레이 절차(`playtest` / `mistakeDemo`)를 반환한다.
- 품질 16종(`PUZZLE_MECHANICS`): `statue_pressure_plates`(석상 밀기 발판 소코반, pushable 바위 2 + 병렬 감시 + 룬석 리셋), `boss_seal_monoliths`(3×3 봉인 수정 라이츠 아웃), `brazier_ignition_order`(관계 단서 4화로 점화 순서), `cathedral_organ_tuning`(오르간 메아리 기억 5단), `two_step_sequence`(4레버 마스터마인드 자물쇠), `riddle_mimic_chests`(3상자 진실/거짓 논리 추리), `elemental_pedestal_swap`(4원소 구슬 제단 배치 `presentItem`), `sluice_lava_bridge`(3L·5L 두 수조 물통 붓기 4L), `cracked_plank_bridge`(무너지는 판자 다리 해밀턴 경로), `number_code_lock`(3자리 산술 단서 자물쇠 `inputNumber`), `balance_scale_weights`(양팔 저울 분동 고르기), `flip_floor_tiles`(4×3 뒤집히는 색판 걸음 퍼즐), 그리고 r4 에서 방째로 다시 지은 옛 넷(`puzzleMechanicsClassic.ts`) — `lever_secret_passage`(경비실·감방 둘·보물고를 쇠창살 셋이 가르는 감옥 회랑, 레버가 창살을 둘씩 감아올리고 지나간 창살은 등 뒤에서 떨어진다), `ice_conveyor_slide`(빙판 동굴 — 바닥 `ice` 에 타일셋 `slideTiles` 규칙, 바위·결정 멈춤목, 북쪽 눈 디딤판), `time_gate_causality`(모래시계 둘로 신전 전체를 과거↔현재로 바꾸는 시대 기물 하나 — 다리는 과거에만, 문은 현재에만), `stealth_guard_patrol`(초소 막사, 경비 둘의 곧은 등불 시야 밟기 = 입구로 쫓겨남, 같은 색 깃발 종 줄로 경비를 돌려세움).
- **정적 도달성 예외 `stagedReach` (r4):** 처음 지도에서는 닫힌 창살·심연 너머라 걸어서 못 닿는 이벤트(회랑 안쪽 레버·창살, 과거에만 건너는 다리 너머 모래시계·문)는 시공기가 `MechanicResult.stagedReach` 에 적어 시작점 도달성 검사에서 뺀다 — 대신 상태 공간 모형이 그 칸을 실제로 밟는 수를 갖고 BFS 가 해·막다른 상태 0 을 증명한다. 모형은 지은 맵의 `isPassable`·`slideRuleAt` 에서 읽는다(시간 신전은 과거 그림을 잠깐 칠해 통행을 잰다).
- **심연·판자·추 그림 (r4):** 손 도트 실내 시트에 심연 가장자리 오토타일(`handInteriorSpec.json` `pits.abyss`, 8방향 마스크 47칸 — `puzzleRoomScenery.buildLayers` 가 `chasm` 칸마다 이웃을 보고 고른다), 심연 위 판자 프레임 넷(`plank bridge` → `cracked` → `falling 1` → `falling 2`, 2층 `overlays` — 판자 칸을 심연으로 파고 그 위에 얹으므로 판자를 떼면 저절로 막힌다), 저울 추 받침(`weight stand`, `weight stand 1..5` 무게 순 크기·재질·눈금)을 더했다. 칩셋에 그 조각이 없으면 옛 그림(마루 판자·투구 받침·검은 빈칸)으로 물러선다.
- 실기 검증 러너: `bun scripts/qa/jrpg-puzzle-play.mts` 가 정본 `project.sqlite` 저장·재로드 무결성(`initLocalProjectStore` → `saveProject` → `openLocalProjectStore` → `loadSnapshot`, `--sqlite-only` 옵션 지원)을 검증한 뒤, 출하 플레이어(`player.html`)에서 실제 방향키 걸음·조사·선택지·숫자 입력·아이템 제시로 오답/리셋과 정답 해제를 끝까지 수행하고 GIF·핵심 프레임을 생성한다.
- **소리·화면 적대 검수 r3 (2026-10-20):** 퍼즐 전용 원본 효과음 세트 `public/assets/puzzle-sfx/`(빌더 `scripts/content/puzzle-sfx/build.py`, 2026-10-20 부터 SNES 샘플 악기풍 합성 `snes.py` 변형 A — 32 kHz·BRR·가우스 보간·FIR 에코, 크기는 옛 칩튠판 게이트 RMS 에 맞춤, 비교 예제는 `python3 scripts/content/puzzle-sfx/snes.py`, id `cc0-sound-puzzle-<cue>`, 표 `src/assets/puzzleSfxAssets.ts`)를 `puzzleKit.sfx(cue)` 로 쓴다 — 해결 징글 `secret-solved`(`revealInWaves` 가 첫머리에 울리고 첫 물결에 낮은 굉음 `earth2`), 바위 밀기 `stone-push`, 발판 `plate-press`, 레버 `switch-clack`, 오답 `wrong`(옛 Buzzer1 대체), 수정·판 뒤집힘 `crystal-ping`, 오르간 발판 네 음 `organ-c/e/g/c2`(같은 음색·음높이만 다름). 밀기 소리는 엔진 계약 `EventObjectInteraction.sound`(pushable 전용, 밀기가 시작될 때 `playSoundEffect`)로 낸다. `revealInWaves` 와 옛 프리셋은 더 이상 Flash Screen(런타임이 800ms·85% 로 붙잡아 화면을 통째로 가림)을 쓰지 않고 색조 펄스를 쓴다. 화면 수정: 원소 제단은 원소마다 다른 기물(용암 화로·마나 결정·룬석·돌 구, 옛 판은 네 원소 모두 「포획 구슬 받침」), 두 수조는 쇠살 크기 = 수조 크기·빈 질항아리 ↔ 물동이, 판자 다리는 해제 연출에서 다리를 다시 놓는다(남쪽 출입문만 있는 방이라 옛 판은 북쪽 둑에 갇혔다), 미믹 오답은 주인공을 한 칸 뒤로 튕겨 미믹이 보이게 한다, 오르간 방은 회중석 줄을 채웠다.

## 마을 종류 표 — `find_village_type` · `dress_village_quarter` · `dress_joseon_market` (2026-10-22, village-eras)

「조선 장터 마을」「사이버펑크 거리」「엘프 숲 마을」처럼 **시대·세계가 담긴 마을 요청**을 칩셋 하나와 시공 도구 하나로 옮기는 단일 표.

- **정본:** `src/ai/villageTypeCatalog.ts` — 65종, 시대 7(선사·고대 / 중세 서양 / 동아시아 옛날 / 근대·산업 / 오늘날 / 미래·SF / 판타지).
  각 종류 = `chipset` · `recipe`(어느 도구를 어떤 선택지로) · `status`(ready / partial / needs-art) · `words`(요청 낱말 정규식) · `gap`(빠진 그림) · `nearest`(대안 종류).
  `ART_GAPS` 가 빠진 그림 묶음(무림 키트·버들항 성벽·엘프 나무 키트·한국 현대 키트·폐허 키트…)이다. 그림이 생기면 그 묶음을 쓰는 종류의 status 를 올린다.
- **경로:** `src/ai/villageTypeRoute.ts` → `plainTurn.ts`. 조건은 llm 의도 선언 · mode create · 실내 아님 · 문장에 정착지 낱말(마을/도시/거리/정착지…).
  - `matchVillageType` 은 가장 긴 낱말 일치. 버들항이 아닌 칩셋에 +3을 주어 「조선 장터 마을」이 일반 「장터 마을」(버들항)을 이긴다.
  - needs-art 종류는 **모든 칩셋 노트를 끈다**. 버들항 노트가 붙으면 모델이 버들항 마을을 지어 「엘프 마을」이라 부른다.
    노트는 「그 종류로 흉내 내지 않는다 · 대안(nearest)을 **대안의 이름으로** 짓는다 · 답 첫 문장에 빠진 그림을 말한다」이다.
  - 버들항이 아닌 칩셋의 종류는 버들항 마을 노트를 끈다. 그 칩셋 도구(+ nearest 칩셋 도구)를 첫 요청부터 노출한다.
  - 칩셋 계열 규칙(`rejectTilesetFamilyChange`)은 그대로다. 빈 시작 맵은 기준이 아니다.
  - 알려진 한계: Pi 경로는 되묻지 않는다(`clarifyBypassed`). 그래서 «그림 없음»은 묻기 카드가 아니라 답 첫 문장 + 대안 시공으로 처리한다.
- **`find_village_type`**(읽기, `villageTypeTool.ts`): query 또는 era → 종류 행(recipe·missingArt·nearest). 짓지 않는다.
- **`dress_village_quarter`**(`villageQuarterTool.ts`): 지은 마을 위에 쓰임 덩이 하나를 앉힌다.
  덩이는 joseon-market(조선 좌판 8, 풀밭을 개간해 13×9 흙 마당 + 태그 `road16/yard16/yard` 길까지 BFS 샛길) · mining · vineyard · temple-ruins · walled-market(버들항 pick 키트) · viking(설원 룬석·방패 걸이·오로라 깃발)이다.
  - 「풀밭」은 가장 흔한 바닥과 tileMeta 태그 앞 네 개가 같은 변주까지 포함한다. 설원에서 눈밭 1번만 풀밭으로 치면 물결·발자국 변주가 길로 잡혀 자리가 없었다.
  - 설원 작곡기는 빈 눈밭을 마당 덩이로 채운다. 그래서 장옥(7×5)·통널 교회(5×8)는 지은 마을에 들어가지 않는다.
  - 앵커 탐색은 첫 조각 3배 가중, CLUSTER 10 이다. 놓을 때마다 BFS 로 주 연결 성분을 확인하고, 길을 끊으면 되돌린다.
  - 마당 개간은 고리 1칸 + 1단계 범람만 한다. 그보다 크면 숲을 지나치게 깎는다.
  - `dress_joseon_market` 은 joseon-market 덩이를 부르는 얇은 포장이다.
  - 한계: 버들항 덩이는 큰 조각이 들어갈 빈 땅이 부족해 성기다. 그래서 그 종류는 partial 로 둔다. 조선 마당에서 큰길로 가는 2칸 샛길은 자주 못 찾는다.
- **적대 검수(Opus, 이전 점수 없이)가 바꾼 판정:** 고대 로마 도시는 needs-art다. 블록 도시가 목골집·성당·깃발이 섞인 중세 도시로 읽혔고, 대안도 없어 짓지 않는다.
  - 대안 `nearest` 가 빈 needs-art 종류는 맵을 만들지 않는다. 답 첫 문장에 빠진 그림을 말하고, 같은 시대의 지을 수 있는 종류 2~3개만 알린다.
    해당 종류는 로마 도시와 폐허 셋(포스트아포칼립스·좀비 도시·황무지)이다.
    실측: 대안이 다른 종류 맵의 복사본(공장 도시 판박이)이거나 흩뿌린 소품 마을로 읽혔다.
  - ~~버들항 쓰임 덩이 종류는 needs-art~~ → **2026-10-23 ready (village-art).** 마당 바닥 오토타일 셋을 그렸다.
    - 그림: 버들항 시트 줄 259, 칸 33152~33222(2026-10-24 던전 꼬리 뒤로 옮김; 포도나무 줄 33223~, 판석→흙 33239~).
    - 오토타일: `beodeul_yard_cobble`(자갈) · `beodeul_yard_dirt`(다진 흙) · `beodeul_yard_flag`(판석).
    - 견본 킷: `bd-yard-*-sample`. `mergeShippedFarm`·`mergeShippedKits` 가 붙인다.
    - `dress_village_quarter` 가 마당을 개간해 깔고, 덩이를 그 안에 앉힌다.
    - recipe: 셋 다 `author_beodeul_town({quarter:"<종류>", ...})` 로 시작한다.
      - `quarter` 를 주면 빌더(`beodeulVillage.ts` 의 `yard` 옵션)가 집·밭을 놓기 전에 마당 자리(마당 가로+3 × 세로+3, 안 되면 3×2·6×3 줄여 재시도)를 단이 같은 빈 땅에 먼저 비워 둔다. 길에 붙은 자리를 우선한다.
      - 신전 폐허: `terrain flat, form scatter`
      - 광산촌: `terrain terraces, form scatter`, 60×48. woods 는 기본(가장자리)이다. dense 는 마당 자리를 없앴다.
      - 포도원: `terrain terraces, form scatter`
    - 마당 규칙(검수 r1~r4):
      - 개간 칸·위 1줄·아래 2줄·좌우 1열이 모두 같은 단이어야 한다.
      - 숲 덩이(`FOREST` = 90칸)보다 큰 덩이에는 마당이 들어가지 않는다. 테두리가 큰 덩이에 걸리면 그 칸은 베지 않고 건너뛴다. 90칸 이하 덩이는 통째로 걷는다. 줄기가 남지 않게 아래 겹 있는 칸 옆이 큰 숲이면 그 칸도 뺀다.
      - 마당 네 귀는 원래 바닥으로 둥글린다. 샛길은 2칸 폭이다. 마당이 이미 길에 닿으면 마당 가운데에 가까운 길 2칸을 마당 바닥으로 칠해 입구로 쓴다.
      - 귀 채우기가 아닌 마당(신전 폐허, 광산)은 맵마다 크기를 −2~+1 / −1~0 흔든다. 덩이 중심도 마당 안 아무 자리로 잡고, 조각 순서를 섞고, 되풀이 조각을 몇 개 뺀다. 두 맵이 한 도장으로 읽혔기 때문이다.
      - 포도원은 26×15 마당 북서·북동 귀부터 채운다(`packSlot`). 올리브는 마당 밖 반경 20에 둔다. 찍은 뒤 `varyVineRows` 가 포도 칸을 자리마다 같은 갈래(위 줄·속·아래 줄·좌우 끝) 안에서 바꾼다 — 같은 밭 넷이 도장으로 읽혔다(r4).
      - r5~r7 에서 더한 것 (검수 과반 major 대응):
        - **바뀌는 정면·덤:** 덩이마다 `faces`(정면 조각 대안, 40% 확률로 바꿈)와 `extras`(맵마다 2~4개 골라 더함)를 둔다. 크기 정렬에 0.4~1.6 무작위 곱을 섞고, 귀 채우기가 아닌 마당은 조각 1~3개를 더 뺀다. 두 seed 가 같은 배치로 읽혔다.
        - **마당 가장자리 깎기(`roughenYard`):** 변마다 폭 2~3, 깊이 1 홈을 낸다(신전 폐허는 1~3개·폭 4까지). 샛길이 닿는 칸은 깎지 않는다. 마당 속 구멍은 연석 두른 화단으로 읽혀 뺐다.
        - **무너진 판석 섬(`layFlagIsland`, 신전 폐허, r11):** 신전 폐허 마당은 다진 흙(`beodeul_yard_dirt`)이고, 그 안에 판석 섬을 `beodeul_yard_flag_dirt` 로 깐다. 이 그룹은 버들항 판석→흙 가장자리 129칸(29,655~, `flag_dirt_art.py` r7, 연석 없이 판 단위로 깨져 흙으로 무너짐, 몸통은 판석 몸통 칸)이다. 섬은 풀에서 두 칸 이상 안쪽 칸이고, 바깥 두세 줄은 값 잡음 덩이로 들쭉날쭉 깎은 뒤 외톨이 칸·한 칸 구멍을 메운다. 가장자리 칸 벌은 `fdTile` 이 `flag_dirt_art.phase_role`(fmix32 탐욕 수열)을 그대로 옮겨 고른다(파이썬과 4,368 경우 일치 확인). 흙 그룹의 connect 에 섬 칸이 들어 있어 흙 가장자리가 섬 쪽에 잔디 테를 그리지 않는다. 옛 판석 마당은 연석 테가 「갓 깐 광장」, 흙으로 바꾼 칸이 「네모 구멍」으로 읽혀(r8~r10) 이렇게 바꿨다. 그룹이 없는 옛 사본은 흙 마당만 깐다.
        - **풀 덮기(`overgrowYard`, 신전 폐허):** `crumbleFlag` 뒤에 돈다. 버들항 decal 칸(26956·26666·27542·27511~27513·27598)을 위 층에 깐다. 가장자리는 상자가 아니라 남은 판석의 실제 윤곽으로 잰다. 확률은 가장자리 0.7, 한 칸 안 0.3, 더 안 0.08이다. 덩이 씨앗 4~6개 둘레는 0.35를 더한다. 조각 자리와 그 앞 줄은 건너뛴다.
        - **갱도 둔덕(`planMound`·`wrapAdit`, 광산):** 갱구 뒤와 양 어깨를 높이 지형 2단 풀 언덕으로 감싼다.
          - 자리 찾기: 마당 안 빈 자리(최대 60곳, 섞어서)마다 둔덕을 4→3→2줄로 계획해 본다. 둔덕이 서는 자리를 먼저 시도한다. r9 에서 갱구가 마당 윗변에 붙어 둔덕을 못 올리고 평지에 홀로 섰다.
          - 모양: 뒤 줄은 갱구 x−2 ~ x+폭+1 에서 시작해 뒤로 갈수록 좌우를 −1~+1칸 흔든다. 첫 줄은 폭+2칸 이상이어야 한다. 어깨는 갱구 윗부분 두 줄 높이에서 좌우 1~2칸이다.
          - 칸 조건: 마당 또는 빈 바닥이고, 조각 상자 밖이고, 갱구 바닥과 같은 단.
          - 통행: 둔덕+갱구 상자를 막힌 칸으로 친 BFS 로 원래 통행 칸이 하나도 끊기지 않을 때만 쓴다.
          - 윗면: 맵에서 가장 흔한 바닥(풀)을 갱구 윗줄보다 뒤 칸에만 깐다. 어깨 칸까지 풀로 덮으면 렌더러가 매끈하게 내린 칸이 연한 풀 네모로 보였다(r9).
          - 발치 한쪽에만 작은 버력 하나를 둔다(광석·중간 바위·버력 돌 중). 양옆 같은 자리 바위 둘은 대칭 도장으로 읽혔다.
          - 둔덕을 못 올리면(relief 없음·자리 없음) 갱구에 맞붙인 서로 다른 큰 더미·작은 더미 둘로 대신한다. 더미는 GAP 여백 대신 실제 조각 상자로만 겹침을 본다.
          - 더미는 id 마다 맵에 한 번이다(`UNIQUE_SPOIL`). 둘레 흙 칸 돌 부스러기 덧칠(`screeAround`)은 30%이고 둔덕 칸은 건너뛴다.
          - 왜: 갱구가 평지에 선 돌 상자로 읽혔다(r5~r8). 바위 땅 칸은 회색 콘크리트 판, 한 칸 띄운 더미는 따로 놓인 돌, 둔덕 흙 윗면은 오각형 받침대로 읽혀 바꿨다.
        - **포도나무 줄(`fillVineRows`, 포도원, r10~r11):** 8×4 이랑 키트 대신 조각을 다 놓은 뒤 남은 마당을 두 칸 높이 포도나무 줄로 채운다. 위 칸은 잎 지붕 윗면(33,223~33,102, 걸음, 위층), 아래 칸은 앞면(+8, 막힘, 위층)이다. 줄마다 아래로 한 칸씩 훑어 둘 수 있는 곳에 두고, 바로 위 칸에 다른 줄이 없어야 한다(고랑 길 한 칸). 빈 구간은 12칸이 넘으면 고르게 나눠 나란한 줄로 만든다. 가운데 칸은 같은 것을 잇달아 두지 않고 기둥 칸은 2~3칸마다다. 줄 하나가 통행을 끊으면 걷는다. 포도원 조각은 창고(맵 열에 넷은 농장 헛간 `faces`) + 덤 2~4개(압착기·시렁·술통·바구니·짐수레·자루·장작 헛간·빨랫줄·닭장)다. 옛 이랑 키트는 16px 되풀이·죽은 칸·「맨흙 마당에 떨군 모듈 격자」로 읽혔다.
        - **광산 집·조각(r11):** 집은 제련 오두막·판자 광부집·돌 기초 창고·통나무 오두막 중 하나, 나머지 마당 조각은 맵마다 4~6개를 섞어 고른다. 갱구 둘레 자갈 덧칠은 갱구 발치 두세 무더기(맵당 여섯 칸까지)다. 두 seed 가 같은 오두막·둔덕 거울 도장이었고, 30% 로 흩은 같은 자갈이 열다섯 번 찍혔다. 덩이 난수는 fmix32 로 씨앗을 섞은 mulberry32 다(LCG 첫 값이 씨앗을 따라가 두 맵이 같은 것을 골랐다).
        - **둔덕 다듬기(r10):** 한 줄만 삐져나온 둔덕 칸은 「흙 위에 뜬 풀 네모」로 그려져 위·아래 또는 좌·우 이웃이 없는 칸을 두 번 깎는다(갱구는 이웃으로 친다). 둔덕에 셋 이상 둘린 풀 홈은 마당 흙으로 메우고 `shapeYard` 로 다시 맞춘다. 둔덕은 갱구 킷의 빈 윗줄이 아니라 보이는 윗변(갱구 y+1)에 맞춘다. 뒤 칸 윗면에는 고사리·헤더 덤불·자갈 덧칠을 45% 흩는다.
    - 장터 마을은 아직 walled-market 덩이 없이 광장 마을만 짓는다.
  - ~~폐허 셋(포스트아포칼립스·좀비 도시·황무지)은 needs-art~~ → **2026-10-23 ready.** 새 칩셋 `wasteland_ruins` + `compose_wasteland_map` 을 쓴다. `openwiki/wasteland-ruins.md` 참고.
  - 마당 꼬리 뒤 이식 칸 이동(증명 사본 28800→29696, 2560칸, `verify-shots/beodeul-yard-graft-relocation/proof.json`; 꼬리가 두 행으로 자란 뒤 29696→29824, `verify-shots/beodeul-yard-graft-relocation-2/proof.json`) 증명은 `scripts/qa/beodeul-graft-relocation-proof.mts` 에 있다. 기존 프로젝트 사본에서 맵 화소가 같은지를 본다.
  - 달 기지 작곡기(`sfStationComposer` composeMoonbase)를 다시 짰다. 지붕을 1줄에 붙인 건물 줄 → 큰길 → 세로 연결 둘 → 설비 길 순서다.
    설비 길 위·아래에 전력·연료·화물·통신 마당과 착륙장을 둔다. 크레이터·바위는 놓인 기물 둘레 1칸을 피한다.
    기본 크기는 38×22, 하한은 34×20 이다.
  - 바이킹은 partial이다. 롱십·용머리 회관 그림이 없다.
  - needs-art 대안은 seed를 1 이상으로 준다. 기본 seed 0이면 대안 맵이 그 종류를 직접 요청한 맵과 바이트까지 같았다.
- **시험 시드:** `harness-data/assistant-capability/village-eras-seed.json`(v2 23건, 조수 대용 Sonnet 5.5 high, 포트 19640~19662). era-ruins-village·era-mining·era-vineyard·era-ruined-city·era-wasteland·era-postapoc 가 village-art 로 새로 지을 수 있게 된 종류다.

## `make_timed_escape` — 제한 시간 탈출(무너지는 바닥·카운트다운·체크포인트) (2026-10-25, 폴른 2막 과제 10)

`src/editor/tools/timedEscapeTools.ts`. 일반 도구 — 갈라지는 호수 얼음·붕괴하는 탑·가라앉는 다리.

- **시작:** `start` 칸 묶음을 밟거나(밟기 이벤트) `startSwitchId` 가 켜지면(진행 이벤트 자동 페이지) 엔진 `timer start seconds` → 진행 스위치 `sw_escape_<map>_<id>_active` 켬. 타이머가 흐르는 동안 런타임 타이머 HUD(`runtime-timer-hud`)가 남은 시간을 띄운다.
- **붕괴:** `area`+`from`+`bands`(그쪽부터 띠로 나눠 시간에 고르게) 또는 `steps[{x,y,width,height,atSecond}]`. 묶음마다 대표 칸 이벤트의 병렬 페이지가 「진행 중 · 남은 시간 ≤ seconds−atSecond · 남은 시간 > 0 · 묶음 스위치 꺼짐」에서 먼지·`collapse1`·흔들림·`changeTile`(layer 기본 lower → `collapsedTile`, 기본 -1; 2층 장식도 비움) 후 묶음 스위치를 켠다. 모든 붕괴 칸 이벤트는 묶음 스위치가 켜지면 「주인공과 같은 층」 투명 페이지가 되어 길을 막는다(칩셋 통행값에 기대지 않는다).
- **빠짐:** `fallOnCollapse`(기본 true) — 묶음을 가로 줄 토막 로케이션(`loc_escape_<id>_c<i>_<j>`, 태그 `timed-escape`)으로 올려 두고, 무너지는 순간 `insideLocation` 이면 빠짐 스위치를 켜고 타이머를 0 으로 둔다 → 실패 경로로.
- **실패:** 진행 이벤트의 자동 페이지(진행 중 · 타이머 ≤ 0): 진행 끔 → 타이머 0 → `startSwitchId` 끔 → 대사(빠짐/시간 초과) → 묶음 스위치 끔 + 원래 칸 `changeTile` 복원 → `checkpoint` 로 transfer(검은 페이드). 다시 시작은 시작 칸을 다시 밟기.
- **성공:** 출구 칸 밟기(진행 중일 때만): 진행 스위치를 **먼저** 끄고 타이머 0(반대로 하면 그 사이 시간 초과 페이지가 실패로 받는다) → `_done`·`successSwitchId` 켬. 무너진 칸은 그대로 남는다.
- start·exit·같은 맵 checkpoint 칸은 무너지지 않는다. 붕괴 칸 최대 400. 같은 `escapeId` 로 다시 부르면 이전 이벤트·로케이션을 지우고 새로 짓는다.
- 시험 과제: `harness-data/space-craft/seed.json` 의 `fs2-timed-escape`.

## 연계기·기술 정체성·결과 팡파레 — `list_combo_techs` · `upsert_combo_tech` · `battle.fanfare` (2026-10-24, fs-battle-2)

- `list_combo_techs {actorId?}` (읽기): 연계기마다 참가자·비용 몫·꼬리표(전투 도움말과 같은 문장 `skillHelp`)·해금 조건·연출·지금 파티로 열렸는지(`unlockedAtStart`, 못 채운 조건 `missing`).
- `upsert_combo_tech` (쓰기, 도메인 database·battle): 듀얼·트리플 테크를 한 번에 — `actorIds`(첫째가 시전자)·`requires [{actorId, skillId}]`·`mpCosts [{actorId, mp}]`·scope·kind·statistic·power·elementId·hits·`combinedStats`·stateEffects·`exploitStates`·drainPercent·gaugeShift·`choreographyId`(→ retroChoreographyId)·switchId.
  저장은 `upsert_skill` 실행을 그대로 지난다(같은 검증·정규화). 연출이 없거나 참가자가 파티에 없으면 경고. 폴른 스타의 연계기 셋도 이 도구로 저작한다(`battleDepth.ts`).
- `upsert_skill` 스키마에 `comboMpCosts`·`exploitStates`(약점 공략: 대상이 그 상태면 +N%, consume 이면 지움) 추가. 없는 상태 id 는 `state-not-found`.
- `set_project_settings {battle: {fanfare: {levelUp, skillLearned, comboUnlocked, style: burst|classic|minimal, sound}}}` — 결과 화면 팡파레.
- 레시피 `combo-techs`(`toolCapabilityIndex`) 정책: 기술마다 「센 한 방」 말고 한 가지 쓰임(깔기→거두기·지키기·시간·지속 피해·정화)을 엔진 수단으로 주고 설명에 그 쓰임을 쓴다. 연계기는 해금 조건을 레벨 업 기술에 걸어 「새 연계기!」 카드가 뜨게 한다. 별칭: 연계기·합체기·듀얼 테크 → 이 도구들, 팡파레·레벨 업 연출 → set_project_settings.
- (2026-10-25, fs2-combo4) **참가자 2~4명.** 상한은 `COMBO_MAX_ACTORS = 4`(`src/project/databaseRecordModel.ts`) 하나 — 정규화(`normalizeSkillRecord` 의 `comboActorIds` slice)·`upsert_skill` 검증(`invalid-combo-actors`)·자료집 「연계기」 동료 칸(빈 칸은 하나만 더 보임, 최대 넷)·스킬 고급 칸 「연계 배우 1~4」가 이 값을 본다. 전투 판정(`battleActorSkillFailure` 동료 전원 생존·준비·MP 몫)·`combinedStats`(참가자 전원 합)·「새 연계기!」 카드·명령 줄 이름은 원래 인원수와 무관했다. 표시만 넷을 따로 맞췄다 — 얼굴 교차 컷인 네 줄(`data-members="4"`, 31-battle-depth.css)·제목 위 「쿼드 테크」/띠 「4인 연계!」, 달려드는 동료 자리는 `comboRushSlot`(`battleComboPartners.ts`: 안쪽 위·아래 ±16px, 셋째 동료는 바깥 위 줄 −38px·반 걸음 뒤). 시험 과업 `fs2-combo4`(space-craft seed).
- (2026-10-25, fs-battle-3) `set_project_settings {battle: {staging: {enemyLunge: fast|normal|classic, comboCutIn: faces|band|off, comboFx: spectacular|simple, skillHint: line|window}}}` — 전투 연출(모르는 값은 ToolError, 기본값은 저장 안 함). `upsert_enemy.lungeSpeedPercent`(25~300, 100 = 기본) — 그 적만 더 빠르게/느리게 달려든다. `upsert_skill.comboStaging` · `upsert_combo_tech.staging` `{tint:"#rrggbb", shake: none|light|heavy, slowMo, kicker}` — 연계기 하나의 색·착탄 흔들림·느린 화면·제목 위 작은 글. 런타임 의미는 [runtime-battle.md](runtime-battle.md) 「전투 연출 설정」.

## 폴른 스타 제작을 조수 도구로 (2026-10-25, 폴른 재현 트랙)

폴른 스타를 만들며 손으로(플래그십 코드로) 하던 일을 자연어 요청으로 할 수 있게 연 도구들. v2 조수는 요청 낱말이 맞을 때만 싣는다(`src/ai/v2/game.ts` `FALLEN_TIERS`).

- `author_forest_route{fromMapId, side, count 1~5, terrain:'forest'|'field', moods[], hiddenPerMap, designs[]}` — 숲길 모양(굽이·갈림길·빈터)은 모델이 `designs[i]` 로 설계하고 갈림길 끝은 `data.maps[i].deadEnds` (씨앗은 숨김, `openwiki/assistant-v2.md` 「숲길도 조수가 설계한다」). `flagship/fallen/woodland.ts` 화가(B1 활엽 composer)로 구불구불한 숲길(또는 트인 들판) 맵을 여러 장 짓고 시작 맵 가장자리 ↔ 숲1 ↔ 숲2 … 를 잇는다. 마지막 맵은 막다른 빈터. 나무 사이 틈에 숨은 물건. 새 맵은 시작 맵 밑으로 옮긴다(범위 체크포인트 보존).
- `author_snow_route{fromMapId, side, count 1~3, moods[clear|snow|blizzard|dusk], gapCount 0~6, gapWidth 1~2, ice, drifts, openEnd}` — `editor/tools/snowRouteTool.ts`. 설원 길(고갯길·서리 가도) 맵을 짓고 `author_forest_route` 와 같은 좌표·연결(export 한 `originEdge`·`link`)로 잇는다. 새 그림 없음: 바탕 = `bd-pick-snowfield-ground-snow` 칸 해시 섞기, 눈길 = 곡선 1칸 안만 `ground-road`(키트 윗줄·아랫줄은 눈 덮인 가장자리라 북·남 이웃이 눈길이 아닌 칸에만), 벽 = 수관 오토타일 `planBeodeulCanopy("snow")`, 빙판 = `beodeul_dungeon_ice` 오토타일(2×2 덩이 미만은 버림), 눈더미·바위·낱 소나무 = 설원 키트 stamp. 얼음 틈 자리는 칠하지 않고 `data.maps[i].gaps[{cells, from, to, width, axis, seals}]` 로만 돌려준다 — 진행 축으로 가장 곧은 곡선 표본에서 띠를 잡고 둘레 진행 −3..+w+2 줄의 길 아닌 칸을 숲으로 좁혀, 띠를 막으면 입구→출구가 끊기는지(`seals`)를 통행 BFS 로 잰다. 틈 위 건너뛰기 장치는 따로(과제 3). 미리보기 `scripts/content/snow-route-preview.mts`.
- `place_search_containers{mapId, containers[]}` — `project/containerSearchPattern.ts` 패턴. 여는 연출·전리품 떠오르기·한 번만·「이미 뒤짐」, `ownerId` 면 `eventSeesPlayer` 시선 분기(벽·방 경계), 시끄러운 수납은 「?」 들음. `caughtTakesLoot`(기본 false)·`caughtVariableId`(들킨 횟수). 칸이 비었으면 칩셋의 1칸 물건을 찍어 보이게 한다. `eventSeesPlayer` 는 **분기(fork) 조건 전용** — 페이지 조건으로 쓰면 직렬화가 거부한다.
- `replace_text_in_project{find, replace, scope?, mapIds?, dryRun?}` — 대사·화자·이벤트/맵 이름·퀘스트·공통 이벤트·DB 글의 일괄 바꾸기(폴른 `applyNorthForest` 일반화). id·그림·조건 제외, 뒤 조사(은/는·이/가·을/를·와/과·으로/로)를 받침에 맞춘다.
- 스키마가 막던 엔진 필드 개방: `upsert_equipment` `damageDealtPercent`/`damageTakenPercent`, `upsert_skill` `weaponAffinity`, `upsert_enemy` `damageTypeRates`, `upsert_state` `runtimeEffects.maxTurns`/`damageTypeRates`.
- `place_field_enemy` `vision:'cone'`(앞만 봄)·`giveUpRange`. `place_examine_hotspots` `readable:true`(양피지 「편지·책」 창, 한 줄 = 한 쪽).
- 몬스터 수집 잠금: 이벤트·배우가 **이미 쓰던** 칩은 페이지를 갈아 끼워도 유지된다(새로 고른 칩만 막는다).
- v2 마무리 검사(`gameChecks.ts`): 같은 두 맵 사이 떨어진 문 둘 이상(짓기 도구 자동 연결 + 다시 잇기), 숲·들판 요청인데 새 맵 없이 마을 맵에 둔 필드 적.
- (2026-10-25) `set_project_settings {battle: {revealWeakness: never|afterDiscovery|always}}`(= `battle.staging.revealWeakness`) — 적 약점·저항을 대상 고르기에서 보이는가. 기본 afterDiscovery: 처음 맞힌 타격의 「약점 발견!」 뒤로만. 도구 설명이 「기술 설명에 ○○ 약점처럼 적 이름을 쓰지 말 것」을 함께 말한다.
- (2026-10-25 데모 기능 묶음) v2 `FALLEN_TIERS` 에 데모 기능 묶음을 더했다 — 연계기(`upsert_combo_tech`)·전투 연출/팡파레/휴대폰 조작(`set_project_settings`)·대사 책상(`list_dialogue`·`rewrite_dialogue`·`set_speaker_voice`·`read_story_script`…)·거리 행인(`add_street_walkers`)·현대 거리(`compose_modern_city_street`)·옥상 배경(`set_map_properties` background.fromMap). 묶음마다 한 줄 사용법(`fallenTierCard`)이 게임 카드 뒤에 붙는다. 마무리 관문의 «아무것도 안 바뀜» 비교에 `system`·`dialogueDesk` 를 넣었고(설정·윤문 제안만 바꾼 요청이 거짓 「안 바뀜」으로 되돌아가지 않게), 기본값이 이미 켜진 설정 요청은 그 검사를 건너뛴다. 연계기 요청인데 연계 기록이 없으면 게임 검사가 돌려보낸다. 자연 기물은 `list_spatial_designs` query 「버들항 자연」(bd-org-*).

## 충전 끊기 — `upsert_skill chargeBreak` (2026-10-25, fs2 과제 9)

- 힘 모으기 기술(`chargeTurns` 1~3)에 `chargeBreak {damage?, elementIds?, stateIds?, message?, stagger?}` 를 단다. 모으는 동안
  받은 HP 피해 누계가 `damage` 이상이거나, `elementIds` 속성 기술에 맞거나, `stateIds` 상태가 걸리면(「또는」) 모으던 기술이 취소된다.
  `chargeTurns` 없이 주면 `invalid-charge-break`, 없는 상태·속성은 `state-not-found`·`element-not-found`.
- 런타임(`battle/runtime.ts` `noteChargeBreak`): `recordTimeline` 이 기록마다 장부 `pendingCharges` 의 `damageTaken` 을 올리고 판정한다.
  끊김 줄(`kind:"special", charge, chargeBroken, chargeSkillId, chargeBreakLine`)은 타격 묶음을 깨지 않게 다음 명령 시작·스냅숏 때 제 actionId 로 나온다.
  적은 기본으로 다음 자기 차례 하나를 「휘청거린다」로 쉰다(`stagger:false` 로 끔, 아군은 휘청거리지 않음). 속성은 맞힌 기술의 `elementId` 만 본다(통상 공격 무기 속성은 안 봄).
- 표시: 모으는 중엔 기존 머리 위 「기술 · 남은 차례」 표식, 끊기면 표식이 사라지고 대상 위 「끊김!」 글자 + 「X가 모으던 Y가 끊겼다!」 + `message` 한 줄(`battleSequencer`).
- `simulate_battle` 결과 `data.chargeBreaks {started, broken, bySkill}`, 요약에 「힘 모으기 N회 중 끊김 M회」. 시험 시드 `fs2-chargebreak`.

## `author_party_split` — FF6 식 파티 나누기·전환·레버 짝·합류 + 풀이 검사 (2026-10-25, 폴른 2막 과제 4)

- 파일 `src/editor/tools/partySplitTools.ts`. 인자 `{mapId, splitAt, groups:[{actorIds,x,y[,mapId,name,switchAt]}×2], levers:[{lever,door[,name]}], rejoin, id?, splitText?, rejoinText?}`. 알 수 없는 칸은 거절한다.
- 짓는 것(이벤트 id 머리 = `id`, 기본 `split`): `splitAt` 밟기 → 두 묶음 미리 저장(`storeParty` + `actorIds/mapId/x/y`) 뒤 첫 묶음 `recallParty`; 묶음마다 「전환」 구슬(조사 → 다른 묶음으로); 레버(object2#0) → 짝 철문(object1#3, 닫힘=막음·열림=below); 합류 칸 — 먼저 온 묶음은 기다리고 조작이 넘어가며, 둘 다 오면 `changeParty add`+`lead` 로 「첫 묶음 → 둘째 묶음」 순서로 합친다. 스위치 `<id>_split/_ctrl_b/_arrived_a/_arrived_b/_done/_lever_n`, 파티 묶음 `<id>_a/_b`.
- **풀이 검사가 쓰기 전 관문이다.** 두 묶음의 출발 칸에서 칸 단위로 걷고(타일 `canMove`, 이동 이벤트는 건너편으로, 늘 막는 이벤트·닫힌 문·레버·구슬은 못 지남), 닿는 레버를 당겨 문을 여는 것을 고정점까지 되풀이한다. 두 묶음이 모두 합류 칸에 닿지 못하면 `party-split-unsolvable` 로 거절한다. 경고: 문이 다 닫혀도 풀림(문이 길목이 아님), 문 하나가 아무것도 안 막음, 모든 레버를 자기 문 앞 묶음이 스스로 당김(짝이 아님), 두 길이 안 갈라짐, 전환 구슬 곁에 설 수 없음.
- 엔진 변경은 하나: `storeParty` 에 선택 칸 `actorIds·mapId·x·y`(`partySets.ts storePartySet(session, id, preset)`). 미리 만들기는 지금 파티·`activePartySetId` 를 건드리지 않는다 — 건드리면 다음 `recallParty` 가 지금 파티로 그 묶음을 덮는다.
- 못 하는 것: ESC 메뉴 단추로 묶음 바꾸기(메뉴에 공통 이벤트를 다는 길이 없어 조사 구슬만), 기다리는 묶음을 맵에 그려 두기, 지형 칠하기(길·벽은 먼저 있어야 한다). 하네스 사례 `fs2-party-split`.

## 이야기 일지 — `configure_story_journal` · m2 «Journal Line»(일지에 한 줄 쓰기) (2026-10-25, 폴른 2막 과제 7)

- **설정**은 `meta.oprnStoryJournal {version:1, title, writers:[{id,name}]}`(`src/project/storyJournal.ts`, 검증은 `shapeResourceFields`). **줄**은 세이브에 들어가는 `session.storyJournal`(`saveSlots` 직렬화·복원·파싱).
- 명령 `m2-227-journal-line` 필드: `action write|erase|reread`, `lineId`, `writer`, `date`, `text`, `learnActorId`, `learnSkillId`, `resultSwitchId`. 즉시 끝나는 기록 명령이다(해석 `player/interpreter/journalCommands.ts`, StepResult 없음).
  write 는 같은 lineId 를 고쳐 쓰고(보통 상태로) 없으면 덧붙인다. erase 는 「지워진 줄」(메뉴에서 흐리게, 본문은 점으로 가린다), reread 는 지워진 줄만 「다시 읽은 줄」로 되살리고 묶인 배우가 기술을 배운다.
- ESC 메뉴 항목 id `journal`(「기록」 묶음). 기본 메뉴는 설정이 있거나 줄이 하나라도 적혔을 때만 보인다. 저작된 메뉴(`oprnFieldMenu`)에는 도구가 저장 앞에 항목을 넣는다(12칸이 차 있으면 알리기만).
- 도구 `configure_story_journal {title, writers, lines:[{mapId,eventId|commonEventId, pageId?, afterText?, action, lineId, writer, date, text, learnActorId, learnSkillId, say?, resultSwitchId?}], remove?}` — 일지 설정과 이벤트 안 명령을 한 번에 넣는다. say 는 명령 앞 대사 한 줄(다시 읽어 주는 말).
- 시험 과제: `harness-data/space-craft/seed.json` `fs2-journal`.

## 괴물 도감 — `define_bestiary_entry` · `list_bestiary` (2026-10-31, 사냥꾼 계약 공백 B)

- **설정**은 `system.bestiary {enabled, title?, entries:[{id, name, enemyIds[], pictureResourceId?, sections:[{id, title, text, unlock?, unlockWhen?}]}]}`(`src/project/bestiary.ts`). 정규화 `normalizeBestiary`(databaseRecordModel 화이트리스트), 모양 검증 `shapeDatabaseFields.validateBestiaryShape`(칸 조건은 `validateConditionShape`).
- **칸이 열리는 때** `unlock`: `seen`(기본, 묶인 적 중 하나라도 전투에서 만남) · `defeated`(이긴 전투에서 HP 0) · `weakness`(`session.knownWeaknesses[적]` 에 한 칸이라도 — 전투의 「약점 발견」이 적는 장부를 그대로 읽는다, 그 칸 글 아래 「알아낸 것: 화염 약점 ×2」) · `condition`(`unlockWhen` 이 참, 페이지 조건과 같은 `evalCondition`).
- **플레이어 기록**은 세이브에 들어가는 `session.bestiary {seen[], defeated{적:수}, noted[]}`(`saveSlots` 직렬화·복원·`normalizeBestiarySession`). 만남·처치는 `playSceneBattle` 결산 자리의 `recordBestiaryBattle`(도감이 꺼진 게임은 적지 않는다).
- **알림**: `refreshRuntimeSurfaces` 끝(이벤트·전투가 끝나는 자리)의 `noteBestiaryUnlocks` 가 `takeBestiaryNotices` 로 새로 열린 칸을 찾아 m2 ui 토스트 「도감에 적었다 — 익사귀 · 약점」을 띄운다. `noted` 에 적어 칸마다 한 번.
- **ESC 메뉴** 항목 id `bestiary`(「기록」 묶음, `resolveBestiary` 일 때만). 목록 → 상세(`player/playerBestiaryDetail.ts`, 몬스터 도감과 같은 `campaign-dex` 틀: 전투 그림 크게·칸 글·잠긴 칸 「???」+여는 방법 한 줄). testid `status-menu-bestiary-<항목>`, `status-menu-bestiary-section-<칸>`(`data-bestiary-unlocked`). `menuSystemIssues` 가 `bestiary-entry-off`·`bestiary-on-no-entry` 를 짚는다.
- **도구** `define_bestiary_entry {id, name, enemyIds, pictureResourceId?, sections:[{id,title,text,unlock?,unlockWhen?,unlockSwitchId?}], title?, remove?}` — 항목 하나를 통째로 넣거나 바꾼다. `unlockSwitchId` 는 `unlock:condition` + `{kind:"switch",switchId,value:true}` 를 채우고 스위치가 없으면 만든다(증인 대사 끝 setSwitch 로 「이벤트로 칸 열기」). 도감을 켜고 저작된 ESC 메뉴에 `bestiary` 항목을 넣는다. 스키마는 닫힌 객체(`additionalProperties:false`), 조건은 `CONDITION_SCHEMA`. `list_bestiary` 는 항목·칸과 도감에 없는 적 목록.
- 이벤트 명령 «도감 칸 열기»는 따로 두지 않았다 — 같은 일을 스위치 조건 칸이 한다(m2 카탈로그를 늘리면 편집기 표면 기준선 다섯 개를 다시 구워야 한다).
- 편집기: 자료집 → 이야기 → 「괴물 도감」(`databaseBestiaryView.ts`, testid `db-bestiary-*`). 조건 칸은 이벤트 편집기의 `conditionForm`.
- 레시피 `bestiary`(`src/ai/toolCapabilityIndex.ts`), 스킬 `game-scene-polish` 7-11. QA `scripts/qa/runtime/bestiary{-fixture.mts,.scenario.mjs}`.



## 전투 중 손님 `add_battle_guest` · 보이는 적 진영 싸움 (2026-10-25, 폴른 스타 2막 과제 8·11)

- **`add_battle_guest`**(`troopBattlePageTools.ts`) `{troopId, actorId, atEnemyHpPercent?, enemyId?, atRound?, conditions?, requireSwitchId?, requireSwitchName?, tactic?, message?, remove?}` —
  트룹에 `battleGuests[]`(`TroopBattleGuest`: actorId·conditions·tactic·message) 한 줄을 넣는다. 조건은 트룹 페이지 조건과 같은 어휘(모두 참, 한 번).
  런타임: `battle/battleEvents.ts` 가 손님을 페이지 목록 뒤의 한 번짜리 가상 페이지 `battle-guest:<배우>` 로 돌려 같은 정지·재개 흐름을 타고,
  `battle/runtime.ts joinBattleGuest` 가 배틀러를 이 전투의 `actors`·전열에만 넣는다(세션 상처·상태는 물려받지 않음). 띠는 text 정지 「OO이(가) 합류했다!」.
  손님은 배우 DB 의 autoBattle 과 상관없이 `guestTactics` 작전으로 자동으로 싸운다. **파티 명단(partyActorIds)에 넣지 않으므로** 전투가 끝나면 빠지고
  경험치·전리품 몫이 없으며, 스냅샷 `guestActorIds` 로 `playSceneBattle` 이 HP·상태 되돌려 쓰기에서 뺀다. 몬스터 파티·gen1·팀 교대 전투는 합류하지 않는다(로그 unsupported).
  전투 페이지에 changeParty 를 넣는 옛 방식은 전투 뒤 파티에 남으므로 손님이 아니다.
- 몬스터 게임 밸런스 기준 파티(`troopBalanceCheck.ts` `monsterBalanceParty`, 2026-10-29 standin monster 「새싹 몬스터 모험」: `upsert_troop`/`upsert_enemy` 경고가 리그 챔피언·악당 보스까지 Lv8 스타터 한 마리로 재 «스타터로는 이길 수 없다»고 했고, 요약은 «레벨을 올리면 이긴다»여도 「파티가 레벨을 올려도 전멸함」이라 적었다 — 모델이 관장·보스·챔피언을 Lv7 한 마리로 깎아 엔딩 상대가 길의 라이벌(Lv10 네 마리)보다 약해졌다. `simulate_battle` 은 몬스터 게임에서도 영웅 배우로 재 승률 100% 를 보였다): 원정 목표(`monsterCampaign.objectives`)를 켜는 전투의 `requiresSwitchId` 사슬 깊이가 2 이상(첫 관장 다음)이면 스타터 + 길(`locations` kind route) 풀숲에서 잡는 종(야생 레벨 낮은 순, 이 싸움 레벨보다 높은 종 제외, 트룹 수-1 과 깊이-1 중 큰 수·최대 5)을 트룹의 가장 높은 적 레벨로 맞춘 파티로 잰다. 첫 관장·길 트레이너는 지금처럼 스타터 한 마리. 쓰기 요약은 올린 파티도 질 때만 「레벨을 올려도 전멸함」, 아니면 「지금 기준 파티로는 지고, 레벨을 올리면 이김」. `simulate_battle` 은 `partyActorIds` 를 주지 않으면 몬스터 게임에서 이 파티를 `heroLevel` 로 맞춰 잰다(요약에 종 이름). 실제로 이기는지는 자동 플레이(스타터 셋을 차례로 첫 선택지로 돌린 판)가 본다.
- 몬스터 게임 `tune_enemy`(`troopBalanceCheck.ts` `monsterTuningBaseline`, 2026-10-29 standin monster): 몬스터 파티 게임이면 영웅 배우 Lv1 평타가 아니라 스타터 종을 `heroLevel`(생략 시 그 적의 레벨)로 올린 몬스터(런타임과 같은 `monsterBattleStats`)로 역산한다. 「한 대」는 그 레벨에서 아는 가장 센 피해 기술(위력×상성·자속, `typeChartMultiplierForTypes`), 적이 주는 피해도 적의 가장 센 기술로 풀고, 그 기술이 특수(mind)면 `attack` 대신 `mind` 를 맞춘다(`data.solvedStat`). 왜: 같은 요청(4대·한 대 6)에 관장 토리프가 공격 52(스타터 척도의 다섯 배, 모의전 0%)가 됐다 — 고친 뒤 mind 18·HP 16, 모의전 30%. `computeEnemyTuning` 의 `hero`·`enemyMove*` 선택 입력은 생략하면 예전 액터 평타 계산 그대로.
- `simulate_battle` 에 `switchesOn`(켜 둔 채 시작할 스위치)을 더했다 — 시뮬은 스위치가 전부 꺼진 채 돌아 선택 결과에 걸린 페이지·손님을 못 쟀다. 손님은 `phaseCoverage` 에 `battle-guest:<배우>` 로 실린다.
- **보이는 적 진영 싸움(과제 11 확인 결과):** `set_factions` 는 액션 전투 구역 스폰(`FieldSpawnDef.factionId`)에만 먹었고 `place_field_enemy` 의 심볼 적(맵 이벤트)에는 진영이 없었다.
  이제 `GameEvent.fieldFactionId` 를 달 수 있다 — `place_field_enemy{factionId}`(생략 = 선두 적 레코드의 factionId 가 정의된 진영이면 그것). 정의 안 된 진영은 `unknown-faction` 으로 거절.
  런타임 `player/playSceneFieldEnemyClash.ts`(판정 `project/fieldEnemyClash.ts`): 적대(태도 -1 이하) 진영의 보이는 적이 맨해튼 2칸 안에 들면 둘 다 분노 말풍선 → 적 그룹 전력(HP+능력치×4 합)이 약한 쪽이 붉게 깜빡이다 지워진다(eraseEvent 와 같은 뜻, 맵 재진입 시 복귀). 대화·전투 중엔 멈춘다. 플레이어는 두 진영 모두에게 여전히 덮쳐진다. 진영을 안 단 옛 맵은 그대로다.

## `write_blueprint` — 게임 청사진 먼저 (2026-10-28, suite-blueprint)

게임 하나를 만드는 요청(`wantsWholeGame`)이면 v2 조수는 짓기 전에 청사진 한 장을 쓴다. 청사진에는 새 플레이어 목표 한 줄(`playerGoal`), 시작부터 엔딩까지의 핵심 경로 `steps`(장소·이벤트·할 일·조건·결과·느낌), 엔딩이 들어간다.
- 저장: `project.gameBlueprint`(`src/project/gameBlueprint.ts`, 로더 `io/shape.ts` 가 정규화). SQLite `current_json` 에 함께 저장되고 내보내기에도 실린다. 옛 프로젝트는 이 필드가 없고 동작도 그대로다.
- 강제: 청사진 없이 `make_place`·`make_game` 을 부르면 「먼저 write_blueprint」라며 거절한다(`src/ai/v2/tools/context.ts` `blueprintGate` — 2026-11-30 코드 대조: 예전 `verbs.ts` 에서 옮겨 갔다).
- 고정: `buildV2SystemPrompt` 가 핵심 지시 바로 뒤에 청사진 글(`gameBlueprintText`)을 박아 매 차례 대조한다. 카드 `BLUEPRINT_CARD` 는 게임 요청이거나 청사진이 있을 때만 싣는다.
- 출하 검사(`src/ai/v2/story/blueprint.ts` `walkBlueprint` → `shipBlockers`): 다섯 가지를 데이터로 걷는다.
  1. 단계마다 맵·이벤트가 있나(이름 또는 id, 한쪽이 다른 쪽을 품으면 같다고 본다)
  2. 시작에서 문·길로 걸어 닿나(`walkGame`)
  3. 페이지 조건(스위치·아이템·변수 ≥)을 켜는 곳이 그 단계 또는 앞 단계, 아니면 경로 밖 이벤트에 있나. 자기 자신이 켜는 카운터도 통과로 본다.
  4. 이벤트에 명령이 있나
  5. 마지막 단계가 엔딩을 부르나(직접, 공통 이벤트, 또는 그 단계가 켠 조건으로 열리는 다른 이벤트)

  청사진이 없는 게임 요청은 `blueprint-missing` 으로 막는다.
  6. 게임 어디에도 엔딩을 부르는 맵 이벤트가 없다(`blueprint-no-ending`, 맨 앞에 둔다) — 마지막 단계 이벤트가 없어 5번이 건너뛰어도 막는다(2026-10-28 mt2: Flash·Argon 이 `define_ending` 만 하고 엔딩 호출 없이 「완료」로 끝났다. 원인은 5번이 마지막 단계 이벤트가 있을 때만 걸어 본 것).
  7. 번호·암호 단계(`blueprint-code-bypass`, 2026-10-29 mt3 flash 방탈출: 청사진 s2 「비밀번호 입력 — 숫자 자물쇠를 풀고 탈출」이 조사만으로 엔딩을 불러 판정 「퍼즐을 풀었다는 느낌이 없다」): 단계의 이벤트 이름·행동에 비밀번호·암호·숫자 자물쇠·다이얼·키패드·번호를 맞히다 낱말이 있고 gives 가 번호·단서 자체가 아니면(`isCodeStep`), 그 이벤트의 넘어가는 페이지(엔딩·스위치·아이템·이동)마다 번호 입력(`inputNumber`)·고르기(`choices` 2개 이상) 뒤 갈래 안에서만 넘어가거나, 입력 갈래에서만 켜지는 스위치·변수를 조건으로 걸어야 한다(`codeStepBypass`). 경로 막힘 묶음(`BLUEPRINT_PATH_IDS`)이라 끝맺음 자동 경로·`build_blueprint_path` 가 다시 짓는다.
  명령 갈래 걷기는 `then`·`else`·`branch`·`commands`·`body`·`loop`·`beats` 와 이름이 `…Branch` 로 끝나는 모든 배열(전투 `victoryBranch`·`defeatBranch`·`escapeBranch`, 상점 `transactionBranch`…)을 걷는다 — `shipChecks.ts`·`puzzleChecks.ts` 도 같은 규칙(2026-10-29 standin monster: 챔피언 전투 승리 갈래의 `setSwitch mx_ending` 을 못 봐 `blueprint-condition-unset` 거짓 막힘).
  8. 갇힌 방에서 걸어 나가는 길(`blueprint-escape-leak`, 2026-10-29 mt3 flash 방탈출: 밀실 남쪽 틈의 이동 칸이 조건 없이 시작 «빈 맵»으로 나갔다): 청사진이 방탈출·밀실류(`isEscapeBlueprint` — playerGoal·ending·요청에 방탈출·탈출·밀실·갇힌·잠긴 방·escape)면, 청사진 장소 맵의 조건 없는 페이지에서 장소가 아닌 맵으로 가는 `transfer` 를 막는다(`escapeLeaks`). 고치기는 `blueprintPath.ts` `sealEscapeExits` — `build_blueprint_path` 가 맨 먼저, 끝맺음 `session.clearLanes` 가 `retireBlankStart` 다음에 부른다: 그 이동 이벤트를 지우고, 시작이 장소 밖이면 그 맵에서 첫 장소로 들어오던 착지 칸으로 시작을 옮기고, 시작이 장소 안이면 못 가게 된 바깥 맵에서 방으로 들어오던 이동도 지운다(남겨 두면 착지 칸 때문에 `exitDress` 가 남쪽 틈을 «쓰는 입구»로 보고 메우지 않았다). 남는 막다른 틈은 `dressInteriorExits` 가 벽·문 그림으로 마감한다. 조건 걸린 이동(잠긴 문이 열린 뒤의 이동)은 건드리지 않는다. 그 게임에서 `retireBlankStart` 가 빈 맵을 못 치운 까닭은 실행 배포본(bff4f5f3bb)이 은퇴 코드(2aa1f3c752)보다 먼저였기 때문이고, 자리표시가 아닌 바깥 맵(그림이 있는 맵)은 은퇴 대상이 아니라서 이 검사가 따로 필요하다. 증명 `scripts/qa/assistant-v2/escapeExitCheck.mts`.
  9. 싸워 이기는 단계(`blueprint-battle-bypass`, 2026-10-29 vm1 flash jrpg): 번호 단계와 같은 방식으로 넘어가는 페이지가 전투 승리 갈래 안이거나 승리 스위치 조건이어야 한다 — 낱말·판정·고치기(`isBattleStep`·`battleStepBypass`·`gateBattleSteps`)는 `assistant-v2.md` 「싸워 이기는 단계」 한 곳에 적는다.
  경로 막힘(이벤트 없음·빈 이벤트·조건·엔딩·번호 우회·바깥 출구)의 첫 메시지 끝에는 고칠 동사 한 줄 `BLUEPRINT_PATH_FIX`(「build_blueprint_path 를 한 번 부른다」)가 붙는다.
- `title`·`genre` 는 빠뜨려도 된다(앞 청사진·프로젝트 제목으로 채운다). 내용이 같은 다시 쓰기는 바꾸지 않고 「다시 쓰지 않았다 — build_blueprint_path 로」를 돌려준다(mt2 Flash: 한 턴에 열 번 가까이 다시 썼다).

## `build_blueprint_path` — 청사진 경로를 함수가 짓는다 (2026-10-28, fix-gamepath)

청사진의 단계(place·event·needs·gives)와 엔딩에서 맵 이벤트·조건·스위치·아이템·엔딩 호출을 결정적으로 짓는다(`src/ai/v2/story/blueprintPath.ts` → `puzzle.ts` `buildPuzzleChain`).
- 단계마다 그 맵의 같은 이름 이벤트를 고쳐 쓰거나, 없으면 `resolveWhere("<이벤트> 앞")` 빈 칸에 새로 둔다. 장소 맵이 없으면 앞 단계 맵(없으면 시작 맵)에 두고 청사진 place 를 그 맵 이름으로 맞춘다.
- 앞 단계의 gives 가 다음 단계의 조건: 열쇠·쪽지·카드 같은 낱말이면 아이템, 그 밖(단서·비밀번호·알게 된 것)은 스위치. 마지막 단계는 고리 종류 `ending`(조건이 차면 대사 뒤 `triggerEnding`). 엔딩은 청사진 ending 이름과 같은 엔딩 → 하나뿐인 엔딩 → 없으면 `define_ending` 으로 새로.
- 그림 없는 새 이벤트 페이지에는 `nearSparkle{radius:2}` 를 단다. 모델은 대사만 `steps[{id, lines, lockedLines, doneLines}]`, 숫자 자물쇠는 `code`(+ 앞 단계 lines 에 답).
- 번호·암호 단계(`isCodeStep`, 2026-10-29): 모델이 `code` 를 안 줘도 함수가 정답을 정한다(`stepCode` — 청사진 제목·단계 id 해시의 네 자리, 앞자리 0·흔한 번호 아님, 같은 청사진이면 늘 같은 번호). 앞 단계 대사에 답이 없으면 그 답을 적은 단서 고리(`clue`)를 바로 앞에 덧붙인다 — 앞 단계 결과(「책상 열쇠」면 이름 「잠긴 책상」, 「…열쇠로 열자 안에 쪽지」)로 열리고, 번호 단계는 그 단서를 읽어야 열린다. 마지막 단계면 `ending` 고리가 `code` 를 받아 번호를 맞힌 갈래에서만 `triggerEnding`(그 앞에 청사진 ending.how 한 줄), 아니면 `code` 고리. 대사 없이 다시 부를 때 번호 단계 이벤트가 입력 없이 넘어가면 그대로 두지 않고 다시 짓는다. 모델이 준 `code` 는 마지막 단계에서도 쓴다(전에는 무시됐다).
- 새 고리 이벤트 id(`ev_chain_<이름>_<n>`)는 게임 어디의 이벤트와도 겹치지 않게 n 을 올린다 — 다시 지을 때 덧붙인 고리가 그대로 둔 단계 이벤트(같은 n)를 덮어썼다.
- 다시 불러도 같은 이벤트를 고쳐 쓴다(이름으로 찾는다).
- 자동(끝맺음 단계 `scripts/lib/assistantV2Runtime.ts` afterMain ①, 각각 한 번):
  1. 장소(`session.buildPlaces`, 2026-10-28 standin: 장소 셋을 적고 하나만 지었다): 청사진 장소 맵이 없으면 `placeGuess.ts` 가 이름 낱말로 종류를 정하고(서재·여관·교실·주막 → interior, 동굴·광산 → cave, 던전·탑·유적 → dungeon, 마을·저잣거리 → village, 숲·들판 → dungeon forest, 모르면 장르 기본: 모험은 village, 그 밖은 interior) make_place 와 같은 빌더로 짓고 앞 단계 장소와 잇는다(`linkChild` — make_game 과 같은 잇기: 집 문·던전 입구·가장자리·못 하면 이동 칸). 화풍은 같은 종류(실내끼리·바깥끼리) 기존 맵의 칩셋에서 물려받는다 — 같은 종류 맵이 있으면 요청 낱말로 다른 계열을 고르지 않는다(칩셋 계열 검사에 걸린다). 있는데 시작에서 닿지 않는 장소는 잇기만 한다.
  2. 경로(`session.buildPath`, 한 번만): 남은 경로 막힘(`BLUEPRINT_PATH_IDS` — 이벤트 없음·빈 이벤트·도달 불가·조건 미설정·조건 순서·엔딩 없음·`blueprint-code-bypass`·`blueprint-battle-bypass`·`blueprint-escape-leak`)이 있거나, 전투가 있는데 회복 수단이 0(`combat-no-healing`, 청사진 막힘이 아니라 따로 센다)이면 `build_blueprint_path`. 결과가 거절이어도 끝의 맞춤이 프로젝트를 바꿨으면 체크포인트에 남긴다. 추격자 은신처(`chaser-no-hiding`)는 이 단계가 아니라 3번 길 비우기가 늘 고친다. 대사 없이 부르면 모델이 지은 단계 이벤트(명령이 있고, 마지막이면 엔딩을 부르는 것)는 그대로 두고 빠진 단계만 짓는다 — 그대로 둔 앞 단계 이벤트가 켜는 스위치(없으면 주는 아이템)가 다음 단계의 조건이다. 전투·상점·몬스터 명령이 있는 단계 이벤트가 있으면 다시 짓지 않고 거절한다. 거절하든 다시 짓지 않든 끝의 맞춤(청사진 열쇠로 문 잠그기·전투 단계 승리 관문·회복 길)은 늘 한다 — `assistant-v2.md` 「열쇠 문·회복 길」「싸워 이기는 단계」.
  관문 글은 「[자동으로 지음]」 목록으로 모델에게 알려 최종 보고에 「자동으로 지음:」으로 적게 한다.
- 하위 도구로 보내기: `upsert_event`·`patch_event_page`·`define_ending`·`declare_story_flag`·`upsert_item`·`place_npc`·`upsert_common_event` 는 청사진이 있을 때 `PiToolShape.escalateHint` 를 단다 — 실행기(`piAgentRuntime.ts` `withArgRepair`)가 같은 도구의 인자 모양 오류 두 번째·같은 거절 두 번째부터 오류 끝에 「build_blueprint_path 로」 한 줄을 붙인다.
- 걸어 닿는 자리(`src/ai/v2/judge/eventReach.ts`, 2026-10-28 mt2 deepseek: 모델이 준 칸의 「책상 서랍의 쪽지」가 한 칸 통로를 막아 「문 옆 자물쇠」에 못 갔다): `buildPuzzleChain` 은 고리를 다 쓴 뒤(문 막기 전) `repairEventReach` 로 고리마다 확인한다 — 시작 맵은 시작점, 그 밖의 맵은 착지점에서 BFS(같은 높이·겹침 금지·접촉 이벤트는 못 지난다)로 옆 칸에 닿아야 하고, 그 자리가 다른 이벤트를 못 닿게 만들면 안 된다(빈 막다른 구석을 막는 것은 괜찮다). 아니면 가까운 닿는 빈 바닥(물건 옆 우선)으로 `move_event`. 이름이 문(탈출 문·현관문, 자물쇠·금고문·창문 제외)이면 칩셋 이름표가 「문」인 그림 칸에 붙인다. `walkBlueprint` 는 `blueprint-event-unreachable` 로 막고, `build_blueprint_path`(대사 없이 부를 때)는 먼저 자리만 고쳐 경로가 이어지면 모델이 지은 고리(숫자 자물쇠)를 덮어쓰지 않는다. 그림 문이 없는 맵(mt2 flash 사무실)은 문 붙이기를 건너뛴다. 이름이 가리키는 물건(`HOSTS`: 책상·책장·벽난로·금고·그림·서랍·상자·탁자…, 작은 물건 `ITEMS`: 일기장·기록 → 책장·책상, 쪽지·메모 → 책상·탁자, 열쇠 → 서랍·상자)을 칩셋 이름표에서 찾아 그 물건 칸 «위»에 이벤트를 둔다(앞=아래 칸에 설 수 있는 칸 먼저, 이름에서 먼저 나온 명사가 이긴다 — 「벽난로 위의 그림」 → 벽난로). 맞는 물건이 맵에 없고 투명 이벤트면 그 명사의 1칸 물건 그림(이름표가 `(0,0)` 하나뿐인 칩셋 칸)을 이벤트 칸 윗층에 깐다(새 도트 없음). 앞 이벤트가 옮겨야 뒤 물건 앞이 열리기도 해서 두 바퀴 돈다.
- 같은 맵 안 이동은 길이다(`transferReachability.ts` `sameMapPassages`, 2026-10-29 standin monster 「새순 체육관」: 관장(14,3)은 받침→덩굴 문·가위→덤불 틈 두 장치 너머인데, 끝맺음 `repairBlueprintReach` 가 걸어 닿지 않는다며 관장을 입구 앞(14,15)으로 옮겨 체육관 퍼즐을 통째로 건너뛰게 했고 출하 검사 `critical-unreachable` 둘이 남았다): `eventReach.ts` 의 BFS 와 `puzzleChecks.ts` `unreachableCriticalEvents` 의 BFS 는 닿은 칸이 같은 맵 안으로 옮기는 이벤트(그 칸이나 이웃)에 닿으면 그 도착 칸에서 이어 걷는다 — 스위치가 걸린 문도 지나갈 수 있다고 낙관한다(장치를 켤 수 있는지는 자동 플레이가 본다).
- 그림 없는 조사 칸(`src/ai/v2/story/examineSpot.ts` `settleExamineSpot`, 2026-10-29 mt3 flash: 「조사 시작」「비밀번호 입력」이 빈 바닥의 투명 같은 높이 이벤트라 걸어 들어가면 막혀 돌아서기만 했다 — 판정자 「방향키가 가끔 안 먹힌다」): `buildPuzzleChain` 은 자리 고치기(`repairEventReach`) 뒤 고리마다(문 고리·`ev_chain_seal_`·문 이름 제외), 그 이벤트가 그림 없고 조사(액션)만 하며 막고 맨바닥(통행 칸·위층 물건 없음)에 서 있으면 ① 바로 옆(위→좌우→아래) 가구 칸으로 붙인다(이름·문맥 낱말 맞는 가구, 탁상 물건 이름은 책상 윗면 먼저; 가구가 없으면 북벽 칸) ② 맨바닥이 남으면 `showExaminedThing(run, mapId, id, hint)` 로 소품을 세운다 — 이름에 물건이 없으면 문맥 낱말(`examineHint`: code→금고·자물쇠, pickup→상자, clue→쪽지)로 고른다(금고·상자 줄 추가) ③ 그래도 맨바닥이면 페이지를 `below` 로 내린다(런타임 정면 조회는 높이를 가리지 않아 앞에서도 발밑에서도 조사된다). 각 단계는 `unreachableEvents` 전/후로 다른 이벤트를 잃으면 되돌린다. `repairBlueprintReach` 도 같은 처리를 한다. 증명 `scripts/qa/assistant-v2/examineSpotCheck.mts <run-dir> <mapId>`.
- 사람 이름 단계(2026-10-28 task 5, standin joseon 「포졸」「주모」「종사관」·magic 「엘라 교수」가 그림 없는 반짝이 칸이었다): `buildPuzzleChain` 은 그림 없는 고리(`transparent:true` 만 있는 그림 포함) 이름이 직함·호칭(`src/ai/v2/story/personName.ts` `isPersonName` — 교수·사서·촌장·주모·포졸·종사관·상인·소녀…, 석상·초상화·일지 같은 사물은 제외)이면 `pickPersonGraphic`(place_npc 와 같은 고르기, `people.ts` `ROLE_LOOKS` 에 포졸·종사관·주모·교수·사서·선생·의사 줄 추가)로 공용 캐릭터 칩을 골라 아래를 본 서 있는 그림으로 붙이고 반짝이를 달지 않는다. 요약에 「사람 그림: 이름 → 칩 이름표」. `isDoorName` 은 「문지기」를 문으로 보지 않는다.
- 자동 연결 이동 칸(`src/ai/v2/place/transferSpot.ts` `pickTransferSpot`, 2026-10-28 task 5: 별빛 마법학교 (29,4) 교실 바닥·한양 저잣거리 (21,0) 맵 위 가장자리에 그림 없는 이동 칸이 생겼다): `verbs.ts` `linkChild` 는 지은 결과의 집 문 목록이 없거나 잇기에 실패하면 ① 아직 이어지지 않은 문 그림 칸(이름표가 「…문」「…문 통로」「…문칸」으로 끝남 — `isDoorArtLabel`; 「천문대」「고문대」「포문」「뚜껑문」 제외, 못 걷는 문이면 문앞 + `doorAt`) ② 위·아래층 장소(…층·탑·지하·관측·다락)면 계단 그림 ③ 바깥 맵이면 가장자리에 닿는 길 끝 ④ 그 맵 칩셋의 문 그림(1칸 또는 `(0,-1)`·`(0,0)` 2칸, 감옥·성문·비밀·잠긴 문 제외)을 양옆이 벽인 벽 칸 윗층에 깔고 그 문앞 — 순서로 고른다. 모두 시작점·착지점에서 걸어 닿는 칸만. 못 찾을 때만 예전 가장자리 칸(「문 그림 없이 이동 칸으로 이었다」). 던전·동굴 입구는 바깥 부모의 가장자리 길 끝(`roadEndSpot`)을 먼저 쓴다. 손 도트 실내 칩셋(`atlas_biome_interior`)에는 사람이 드나드는 일반 문 칸이 없어(잠긴 나무 문·쇠창살 문뿐) ④는 거의 일어나지 않는다 — 실내는 ①②나 남쪽 벽 틈 입구를 쓴다.
- 추리 사건 세우기(`src/ai/v2/story/mysteryCase.ts` `stageMysteryCase`, 2026-10-29 vm1/vm2 mystery 판정 「투명한 조사 지점 네 곳을 순서대로 누르면 끝·NPC 없음·추리·선택 없음·일직선」): 청사진 경로는 단계마다 줍기 고리를 지을 뿐이고 추리 도구(`author_mystery_case`·`presentItem`·고발 선택)는 v2 청사진 경로에서 한 번도 불리지 않았다. 청사진 글(요청·목표·단계·엔딩)에 추리 낱말(`MYSTERY_WORDS`: 추리·범인·탐정·미스터리·용의자·진범)이 있으면 `buildBlueprintPath` 끝과 끝맺음 `clearLanes`(경로를 다시 짓지 않은 판도) 가 부른다. 결정적·되풀이 안전:
  - **모델이 지은 사건은 그대로** — `presentItem`, `ev_mystery_`/`ev_case_` 이벤트, 사람 이벤트의 범인 고르기(엔딩 갈래와 아닌 갈래가 섞인 선택지) 중 하나라도 있으면 사건은 건드리지 않고 단서 칸 소품만 본다(vm1 deepseek: 한스 지목 선택지).
  - **용의자 셋**(공용 사람 칩 `buildPeople`, 주인공 칩은 `pickPersonGraphic` 이 안 고른다): 범인은 마지막·심문 단계 글의 「부름 이름」(「심부름꾼 준」, 「수상한 상인」→상인 도윤), 없으면 이름 목록에서 청사진 해시로. 무죄 둘은 서로의 알리바이 증인, 범인은 알리바이가 비어 있다. 증거를 가지면 「증거를 내민다」(`presentItem`). 세운 사람이 다른 이벤트로 가는 길을 막으면 막지 않는 칸으로 옮긴다(`unreachableEvents` 전/후).
  - **증거**: 심문 단계 앞 단계들이 주는 아이템(열쇠는 빼고), 없으면 바로 앞 단계가 켜는 스위치 옆에서 같은 이름의 증거 아이템도 준다(「장화 자국 확인」→『장화 자국』, 「물증(천 조각) 아이템」→『천 조각』).
  - **심문 단계**(「용의자 심문」「수상한 투숙객 대화」「밤의 증언」 — `TALK_STEP`) 투명 칸은 지우고, 그 칸이 켜던 결과(스위치·다음 목표 줄)는 범인에게 맞는 증거를 내밀 때 켜진다. 청사진 단계 event 는 범인 이벤트 id 로, 앞 단계 목표 줄은 「용의자 셋에게 이야기를 듣고…(용의자: A·B·C)」로 바꾼다. 심문 칸이 이미 사람이면 그대로 둔다.
  - **마지막 단계**: 엔딩 페이지를 범인 고르기(이름만, 가나다순 + 「아직 모르겠다」)로 감싼다 — 범인 → 증거 제시 → 맞는 증거면 원래 명령(엔딩), 무죄 → 「…에게는 …의 증언이 있다. 다시 생각해 보자」(엔딩 없음).
  - **단서 칸 소품**: 사건을 세운 뒤 조사만 하는 그림 없는 단계 칸에 `settleExamineSpot` → `showExaminedThing`(문맥 낱말: 단계 event·gives·action, 마지막 칸은 「사건 수첩」). `examineArt` 에 추리 단서 낱말을 더했다 — 장화·발자국·자국 → 물방울 웅덩이, 천 조각·단추 → 옷감, 장물·주머니 → 자루, 증거·흔적 → 상자. 소품이 다른 이벤트 길을 막으면 되돌린다.
  - 자동 플레이(`qa:game check`)는 증거 제시 갈래를 따라간다(`autoPlay.choiceSequence` 가 `presentItem` 보기의 아이템을 낸다). VM mystery 6판 재생: flash·argon·terra(vm1)·argon·flash(vm2) 5판에 세웠고 자동 플레이가 범인 대면·고르기·증거 제시를 거쳐 원래 엔딩에 닿는다. deepseek(vm1)은 모델 사건이라 소품만.
- 장(chapter) 판정 `author_mystery_case` `verdict.mode:"chapter"`(`src/editor/tools/mysteryCaseTool.ts` `parseVerdict`·`verdictTail`, 2026-10-30 조선 데모 「해원」: 사건 셋을 잇는 이야기인데 지목이 늘 엔딩이라 1장 사건을 풀면 게임이 끝났다): 기본은 그대로 `ending`(정답·오답 엔딩 둘). `chapter` 면 엔딩을 만들지 않고 지목 선택지가 결과 스위치 `sw_mystery_<caseId>_solved`/`_wrong`(또는 `solvedSwitchId`·`wrongSwitchId`)를 켠 뒤 지목 NPC 셀프 스위치 D 로 「판정 뒤」 페이지(`after` 대사)를 열고 `onSolved`/`onWrong` 명령을 이어 붓는다 — 같은 사건을 다시 지목하지 않는다. 스위치 둘은 `project.switches` 에 「<제목> 해결/오판」 으로 올린다. 다음 장 이벤트는 그 스위치를 페이지 조건으로 건다(레시피 `mystery-chapters`).
  - 검사(⑤판정): 두 스위치가 같거나 `onSolved`/`onWrong` 에 `triggerEnding` 이 있으면 `mystery-verdict` 로 거부. 순서 검사는 사건 밖 이벤트가 결과 스위치를 켜는 것을 엔딩 우회처럼 거부하고, 사후 게이트(`assertEndingsGated`)는 결과 스위치를 켜는 사건 페이지도 필수 증거 전부를 조건으로 갖는지 본다.
  - 동봉 검증 시나리오는 `endingReached` 대신 `{expect, switchOn: solved, switchOff: wrong}`. 오프라인 검사 `src/qa/gameCheck/mystery.ts` 는 `sw_mystery_*_solved|wrong` 켜기를 엔딩과 같은 사건 결과로 보고 조건 없이 켜지면 `mystery-ending-unconditioned`(`autoPlay.switchOnGoal`).
  - 증거 `scripts/qa/mystery-verdict-chapter-proof.mts`: 정답 시나리오 → solved 켜짐·엔딩 0·onSolved 대사, 다시 말 걸기 → 판정 뒤 대사, 오답 → wrong 켜짐·엔딩 0, 거부 두 경우, 기본 모드는 solved 엔딩 그대로, SQLite 저장·다른 핸들 재로드 뒤 같은 시나리오 통과.
- 조사·대화 대상 앞 비우기(`eventReach.ts` `clearTargetFronts`, 2026-10-29 VM deepseek mystery 「은빛수레 여관」: 판정자 「의자 때문에 NPC 앞으로 못 간다(베른·도릭·창고)」): 닿는지 검사(`unreachableEvents`·`repairEventReach`)는 대상의 **어느 한 면**만 닿아도 통과시킨다 — 베른(12,7)은 아래 칸에 의자가 있어 옆·뒤로 돌아야 했다. 조사(action) 이벤트의 아래 칸(3/4 시점에서 기대하는 «앞»)에 못 닿는데 그 칸 둘레 한 칸 안의 앉는 가구(의자·걸상·벤치) 하나를 치우면 닿게 되면 그 가구의 윗층 칸을 비운다(탁자·장식장은 안 건드린다). 같은 이름표 의자가 줄지어 한 묶음으로 잡히므로 한 칸짜리 물건(칩셋 이름표가 `(0,0)` 하나뿐)은 칸마다 따로, 앞 칸에 가까운 것부터 시험한다 — 대상 하나에 의자 하나만. 끝맺음 `clearLanes` 가 맵마다 `clearTransferLanes` 뒤에 부른다. VM 판 5개에 돌린 결과: deepseek mystery 베른 앞 (12,8), terra mystery 숨겨진 장부 앞 (2,8) 의자 하나씩. 창고의 증거(13,9) 아래 칸은 의자 두 개에 갇힌 칸이라 그대로 둔다(위 칸에서 닿는다). 나머지 대상은 모두 아래 칸(또는 제 칸)에 닿는다.
- 이동 칸 앞 비우기(`eventReach.ts` `clearTransferLanes`, 2026-10-28 standin jrpg: 시작 컷신에서 주인공에게 다가온(`moveEvent approach @player`) 소녀가 동굴 입구 착지 칸 (9,7) 앞에 서서 자동 플레이가 막혔다): 이 맵으로 들어오는 착지 칸과 그 둘레 한 칸, 이 맵 이동 이벤트 둘레 한 칸(`transferLaneCells`)에 막는 이벤트가 서 있거나, 컷신에서 주인공(시작점)에게 다가간 끝 칸(BFS 최단 거리의 주인공 옆 칸들 — 런타임 `expandApproach` 를 흉내)이 그 칸이면 그 이벤트 자리를 가장 가까운, 위 칸이 아닌 닿는 빈 바닥으로 `move_event` 한다(다른 이벤트를 못 닿게 하는 자리는 고르지 않는다). 끝맺음 afterMain ① 에서 청사진이 있으면 모든 맵에 한 번(`session.clearLanes`), 옮긴 것은 「[자동으로 지음]」 목록의 「출구·이동 칸 마감:」 줄.
- 실내 출구·공허 마감(`exitDress.ts` `dressInteriorExits`, 2026-10-28 화면 검수 builder-exit·builder-tiles): 방 짓기 칩셋(roomSpec 있는 맵)만. ① 방들 범위(+1칸) 안의 «실내 공허» 칸을 천장 띠로 이어 칠한다(handInteriorStructure 와 같은 이웃 규칙 — 현대 칩셋 공허는 남색이라 구멍으로 보였다). ② 남쪽 바깥 줄 틈에 이동 칸도 착지 칸도 없고 이동 없는 문 이름 이벤트가 있으면, 북벽 발치(위 두 칸 벽면·아래 칸 닿는 바닥·그림 없음)에 문 자리를 먼저 찾고, 찾았을 때만 틈을 띠로 메운 뒤 칩셋 문 그림(손 도트 실내 = locked door + round arch, 그 밖 = `*-door*` 벽 문; 조건 페이지·여러 페이지면 잠긴 문 우선)을 세우고 `move_event` 한다. 문 노릇 이벤트가 없으면 맵의 그림 없는 엔딩 장치(방탈출 «비밀번호 입력»)를 쓴다 — 단 청사진이 방탈출·밀실류(`isEscapeBlueprint`)이거나 이름이 자물쇠·번호 장치일 때만(2026-10-29 standin memory: 할머니 집 «장롱 편지»가 잠긴 문 그림 위로 옮겨졌다). 문 노릇 이벤트가 없어도 틈이 좁은 목(붙은 3칸 이하)이고 틈 위에 이벤트·시작 칸이 없으면 벽으로 메운다 — 남쪽 줄 전체가 바닥인 바깥 거리는 틈이 아니다. 문 자리는 문이 서도 다른 이벤트에 계속 걸어 닿는 칸만(`unreachableEvents` 비교), 그 칸의 조용한 이벤트(그림 없고 자동·병렬·빈 페이지 — 시작 목표)는 문이 있던 자리로 비켜 둔다(문과 한 번에 자리 바꿈 — `move_event` 를 차례로 부르면 찬 칸에서 밀려 문이 가구 칸에 섰다). 북벽 발치가 차면(2026-10-29 mt3 flash 밀실: 책장·벽난로·괘종시계와 「조사 시작」뿐) 차례로 넓힌다: ① 깨끗한 칸 → ② 벽면 두 칸에만 걸린 걸이(창·액자 — 같은 이름 조각이 벽면 안에서만 이어진 6칸 이하, `wallDecorCells`)를 걷어 낸 칸 → ③ 그림 없는 조사 칸(반짝이 고리)이 서 있거나 문 때문에 막히는 칸 — 그 조사 칸은 문이 있던 자리로 비키고, 그래도 막힌 것은 `repairEventReach` 로 닿는 칸에 옮긴다. 증명 `scripts/qa/assistant-v2/exitDoorCheck.mts`. 문 자리가 없어도 틈 위에 이벤트·시작 칸이 없으면 틈을 벽으로 메운다(어둠으로 뻗은 막다른 통로보다 낫다), 있으면 그대로 두고 메모만 남긴다. 칸막이 방 사이 1칸 통로(벽면 두 줄을 뚫은 틈 — 2026-10-29 standin 판정자 「입구가 잘 안 보임」: magic 연구실·memory 부엌)는 입구를 표시한다(`archInnerDoorways`): 틈 위 여섯 칸 윗층이 비면 칩셋 `round arch` 문틀을 걸고(건 뒤 틈이 막히면 되돌림), 벽 옆에 책장·괘종시계·걸이가 붙어 문틀이 안 들어가면 통로 양쪽 입구 바닥(남쪽 발치, 북쪽 트인 칸)에 칩셋 `doormat` 발깔개를 빈 칸에만 깐다. 새 그림 없음, 통행·이벤트 불변. 증명 `scripts/qa/assistant-v2/doorwayArchCheck.mts`. 방 크기·가구는 건드리지 않는다. 그 앞에서 `retireBlankStart`(assistant-v2.md)가 쓰지 않는 빈 시작 맵과 그쪽 이동을 치운다. 호출: puzzle 도달 수리 앞, `session.clearLanes` 앞.
- 검증(2026-10-29, 번호 단계): `bun scripts/qa/assistant-v2/codeStepCheck.mts <run-dir>` — mt3 flash 방탈출 실제 결과에서 `blueprint-code-bypass` 가 잡히고, 대사 없는 재빌드·그 턴 인자 재현 모두 자동 플레이가 단서(번호 쪽지) → 번호 입력 → 엔딩 순으로만 간다.
- 검증(2026-10-28): mt2 flash·argon 방탈출 저장본 사본에 돌려 `scripts/qa-game/check.mts` 자동 플레이가 엔딩까지 갔다(증거 `~/z-project/assistant-whole-game/suite/ledger/evidence/gamepath/`).
- 측정: 고정 프롬프트 스위트(저장소 밖 `~/z-project/assistant-whole-game/suite/`)의 판정자는 `playerGoal` 한 줄만 받는다. 엔딩 여부는 판정자의 말이 아니라 플레이어 클리어 기록(`:clear-record:v1`)으로 센다.
- `upsert_troop.duel` — 결투 규칙 `{yieldAtPercent, playerYieldAtPercent, forfeit, roundLimit, noItems}`(고정 속성, 모두 선택). `clearFields:["duel"]` 로 지운다. 의미는 `runtime-battle.md` 「결투 규칙」.

## 장치 도구 넷 — 호감 · 내밀기 · 제한 시간 · 게이지 (2026-11-12)

`src/editor/tools/genreDeviceTools.ts`. 이벤트 명령을 손으로 조립하던 장치를 한 호출로 짓는다(런타임은 그대로 — `changeFriendship` · `friendshipAtLeast` · `presentItem` · `timer` · `fieldHud` 변수 위젯).
실패 · 알림 글은 영어다(조수 v2 가 읽는다). 자세한 계약 · 측정은 `openwiki/assistant-v2-genre-tools.md` 「둘째 수리」.

- `set_npc_affection{mapId, eventId, talkGain?, gifts?, milestones?, confess?, npcKey?, pageIndex?}` — 있는 NPC 의 말 거는 페이지 전부(또는 `pageIndex` 하나)의 **앞**에 호감 토막을 끼운다. 다시 부르면 그 토막만 갈아 끼운다(`label affection:begin/end`). 없는 아이템 · 엔딩은 거절(목록을 알려 준다).
- `set_present_reactions{mapId, eventId, reactions, otherLines?, onlyListed?, position?}` — 평소 말 **뒤**(기본)에 `presentItem` 하나. `label present:begin/end`.
- `set_time_limit{mapId, seconds, endingId?, expireLines?, startLines?, stopSwitchId?, timerId?}` — 이벤트 `ev_timelimit_<맵>_start`(자동, 한 번) · `_end`(병렬: 남은 시간 0 → 게임 오버/엔딩, 멈춤 스위치 → 타이머 정지), 스위치 `sw_timelimit_<맵>`.
- `add_hud_gauge{label, initial?, max?, variableId?, shape?, anchor?, color?}` — 변수 + 위젯 `gauge-<변수 id>`. 화면에 뜨던 HUD(`resolvedHudWidgets(effectiveFieldHud)`)를 풀어 적고 그 뒤에 더한다.

## 일정표 도구 (upsert_schedule)

`list_schedules`/`upsert_schedule`(`src/editor/tools/scheduleTools.ts`)이 주간 일정표(`database.schedules`)를 저작한다. 명령 `planSchedule`/`runSchedule` 은 조수 이벤트 스키마에 포함. 계약·한계는 `openwiki/schedule-planner.md`.


## 영역 지시 장소 레시피 `build_region_place` (2026-11-24)

오너: 「영역 지시를 통해 수백가지의 것들을 지시할 수 있어야… 상점 만들어달라 하면 건물에다가 실내까지 지어야」.

- 도구 `src/editor/tools/regionPlaceTools.ts` · 문장 분류 `src/ai/regionPlaceIntent.ts`(`regionPlaceRequest`).
- 한 번 호출 = 외관(버들항 살림집 원본 키트 `place_terrain_house`, 기본 마을은 `build_house`) + 실내 맵(`build_hand_interior_room` layout) + 문 왕복(`create_transfer_pair`) + 주인 `place_npc`(상점=이 게임 DB 의 가격 있는 품목으로 `shop`, 여관=`inn`, 교회=세이브 포인트). 던전·동굴 입구는 `author_dungeon` entrance.
- kind 11종: shop·weapon_shop·smithy·inn·tavern·house·chapel·bakery·pharmacy·dungeon_entrance·cave_entrance.
- 계약: 바깥 맵은 영역 사각형 안만 바뀐다(외관·문 앞 칸이 영역 안에 안 서면 거부, 프로젝트 무변경). 새 맵은 맵 트리에서 바깥 맵 **아래**에 매단다 —
  영역 턴은 `mergeMapBundles` 로 그 맵의 묶음(트리 하위)만 반영하므로, 트리 밖 새 맵은 「범위 밖」으로 버려져 문이 없는 맵을 가리켰다(실측).
  같은 이유로 조립 집(style)은 쓰지 않는다(타일셋 structureKits 추가가 버려진다). `mergeMapBundles` 는 `system.peopleChipLock` 과 새 `worldGraph` 노드·간선을 옮긴다.
- 노출: `formatScopeNote(scope, intent, requestText)` 가 장소 짓기 지시면 「build_region_place 한 번, 새 맵 허용」 노트를, `sessionToolExposure` 가 도구를 보인다.
- 되돌리기: Pi 적용은 프로젝트 스냅샷 한 칸이라 결과 카드의 되돌리기 한 번에 새 맵까지 사라진다. 카드 요약은 `새 맵 <이름>` 을 붙인다(`countRegionChanges.newMaps`).
- 시험 `test/regionPlaceTools.test.ts`(외관·실내·왕복·품목·병합 무손실·되돌리기·거부), 능력 표 `scripts/qa/region-directives/`.
- 빠른 적용 및 무-Todo 직행(2026-11-25, 오너 «우선 깔고, 그 후에 검증하고 경고… 적당히», 2026-11-28 Sol 6.2 직행 확장):
  - 선택 영역 노트(`REGION_PLACE_NOTE_MARK` · `V2_REGION_SELECTION_MARK`, 전체 게임 제작 제외)는 `fastApplyTurn` 으로, 게임 전체 제작(`buildsWholeGame`)이 아닌 모든 일반 편집·오디오·단일 장소·질문 요청은 `directV2Turn`(`src/ai/v2/turn/fastApply.ts`)으로 가린다.
  - `directV2Turn` 은 할 일(`todo`) 목록과 `todoId` 래핑·첫 쓰기 되돌림(`firstWriteBounces`)·`v2.no_todo`·리드 계획·독립 검토자(`v2.advisor`, 기본 비활성 · `OPRN_V2_ADVISOR=1` 선택)를 건너뛴다(`modelHooks.ts` · `afterMain.ts` · `finishTurn.ts` · `support.ts`). 선택 영역은 사소한 외형·장면 지적만 경고(`v2.fast.warnings`)로 넘기고 엔딩 미연결·0변경·전투 전멸·출구 길막 같은 치명적 플레이 불가 결함에만 최대 1회 보정(`v2.fast.repair`, 판정은 `fastApply.ts` `isFatalFastRegionProblem`)하며 — 회복 수단 없음(`no-healing`)은 경고다(2026-11-30: 영역 사냥터 지시에 요청 밖 회복의 샘을 짓게 했다), 일반 `directV2Turn` 은 결정론적 `v2GateProblems` 통과 시 추가 왕복 0회로 종료하고 결함 발견 시 최대 1회 보정(`v2.direct.repair`)한다(`v2BaselineGameKeys` 는 이번 턴 요청 낱말 미충족 결함을 기존 결함으로 면제하지 않음).
  - 선택 영역 턴은 전면 도구(`upFront`, 상한 58k자)에 권장 아키타입 도구(`building_place`·`start_point`·`boss`·`quest` 포함)·영역 시공 도구·참고문서 도구를 바로 싣는다(`toolExposure.ts`). 요청 낱말(숲·퀘스트·상자·몬스터·엔딩·레버…)로 도구를 더 고르던 `regionIntentTools` 는 2026-11-30 지웠다(그 밖의 도구는 `load_tools`). 별도 대사 윤문 후처리(`dialoguePolishHook`)도 명시 요청이 없으면 생략한다.
  - 드래그 영역 쓰기 가드(`regionWriteGuard.ts`)는 이번 턴에 생성된 실내·던전 자식 맵과 후속 호출 편집(`turnStartMapIds`), 기존 맵으로의 왕복 복귀 문 추가, 공유 타일셋의 비파괴 끝 슬롯/이식 확장을 허용하고, `ToolContext.lockRegion` 아래 `fill_region` 벽 틈 확장·오토타일 재계산과 이벤트 자동 착지는 잠금 사각형 안으로 클리핑된다(`constructionTools.ts` · `eventTools.ts`). 단일 사용자 드래그 병합(`mergeMapBundles(..., { allowRegionGlobals: true })`)은 `quests`·`storyFlags`·`endings`·`session`·`titleScreen` 및 충돌 없는 DB 레코드 수정을 3방향 병합한다.
  - `build_region_place` 보강: 시작 위치 매몰 시 문 앞으로 자동 이전, 영역 내 수풀·소품 장애물 자동 정리 재시도, `peopleChipLock` 안전 역할 대체 체인, 슬림 스타터 DB 무기점·빵집 자동 품목 시드, 예배당·집 파티 회복, 살림집 주인 출구 길목 회피, `joseon_baram` 동계열 내실 연결(`link_joseon_interior`).
  - `regionPlaceRequest` 는 `깔아/깔/배치/심어/채워` 동사를 포함하되 드래그 HUD 확장 프롬프트(`[대상 구역]`)와 미지원 칩셋(`regionPlaceSupportedOnTileset`)은 가로채지 않는다.
  - 시드 시작 맵(`map_blank_start`) 위에서 직접 영역을 잡은 턴은 `retireSeedStart` 가 그 맵을 자리표시로 지우지 않는다(`tools/verbs.ts`).
  - 관문이 본 문제는 `v2.fast.warnings`(카드 경고 최대 3)와 보고 «확인할 것» 으로만 남긴다. 결과 카드는 경고 한 줄 + «고치기» 칩 하나, 칩은 같은 영역에
    `[고치기]` 지시를 보낸다(`REGION_FIX_PREFIX` — 장소를 다시 짓지 않는다). 레시피가 고른 주인 칩은 `choosesOwnGraphic` 으로 칩 관문 면제.
  kind 에 forest(숲: 3×3 나무 엇갈림 + 가운데 남북 오솔길) 추가.
