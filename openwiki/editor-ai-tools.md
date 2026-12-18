# Editor AI Tools & Vocabulary

## 생활(농사·낚시·동물) 조수 경로 닫힘 — `LIFE_SIM_ENABLED` (2026-11-24, qa1124 항목 12 L3)

- 깃발 하나(`electron/shared/lifeSim.ts`)를 편집기(L2)와 조수가 같이 읽는다. false 이면 도구 16개 — `upsert_life_skill` · `upsert_life_system` · `upsert_tool_action` · `configure_life_economy` · `upsert_fish_species` · `delete_fish_species` · `configure_fishing` · `configure_seasonal_forage` · `configure_museum` · `configure_collections` · `upsert_farm_building_type` · `upsert_home_decoration_type` · `upsert_farm_animal_building` · `set_session_farm_state` · `create_farm_plot` · `define_crop` — 가 `TOOL_REGISTRY`(`allTools()`·`activeTools()`·`getTool`·`find_tools`·헤드리스/MCP 목록)에서 빠진다. 남기는 5개: `upsert_craft_recipe` · `delete_craft_recipe` · `upsert_item_upgrade` · `set_sell_prices`(JRPG 상점·가방 「조합」·폴른 스타 공방) · `set_life_flower`(공포 장르 목숨 꽃). 이름 집합·거절 판정은 `src/editor/tools/lifeSimClosure.ts` 한 곳이다.
- v2: `toolGroups.ts` 의 `V2_GENRE_TOOLS`·`V2_DATABASE_TOOLS` 와 `topics.ts` 의 `farm`·`fishing` 작은 일 도구 목록에서 그 이름을 뺀다(「밭 만들어 줘」 분류에 닫힌 도구 0개). 농사·낚시를 말한 요청에는 `conditionalCards` 가 닫힘 안내 한 장(`lifeSimClosedCard`)을 붙여, 조수가 손으로 흉내 내지 않고 한 문장으로 「다음 버전에서 열려요」를 알리게 한다. 능력 색인(`toolCapabilityIndex.ts`)의 `life`·`monster-field-items` 레시피 쓰기 목록에서도 뺀다.
- 범용 기록 도구(`delete_database_record` · `duplicate_database_record` · `reorder_database_records` · `bulk_edit_database` · `prune_unused` apply …)는 이름이 아니라 **결과**로 막는다: `toolRunner.ts` 의 쓰기 경로에서 조수 실행(`ctx.assistantRun`)이 `database.crops`·`lifeSkills`·`farmAnimalSpecies`·`fishSpecies`·`farmBuildingTypes`·`homeDecorationTypes` 중 하나라도 바꾸면 `life-sim-closed` 로 거절하고 draft 를 버린다. 읽기(`get_database_records` 등)는 이 줄을 지나지 않아 그대로 허용된다.
- 코드는 지우지 않았고 사용자 프로젝트의 생활 데이터·런타임도 그대로다. 시험이 켠 상태를 보려면 `vi.mock("../electron/shared/lifeSim", …)`(teamCollab 선례). 계약 시험: lifeSimToolClosure 계약(allTools() 에 16개 0개, 5개 전부 있음). 작은 일 30가지의 농사 과제는 **의도적 거절**이라 기준선에서 달라진다. 플레이 프리셋 `life-economy` 5종(작물·낚시·채집·가공·꾸러미)은 아직 닫힌 도구 이름을 지침에 적고 있다 — 후속.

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
  `role:"boss"` 는 적 레코드에도 `role` 로 남는다(2026-11-30, `normal` 이면 지움) — 조수 판정(적 개성 검사)은 이름 낱말 대신 이 칸·`bossSink`·`hideHp` 로 보스를 가른다.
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
- **크기 결정(footprint, 2026-10-22)** — 칸 수는 도구가 정한다(`src/harnesses/_core/workshop/footprint.ts` `decideFootprint`, 정본 object-gen 외부 object-gen 저장소 footprint.py 의 `decide()` 를 gen-kits 상수로 그대로 옮김). 크기 사전 = 종류 26개(분수·우물·노점·천막·짐마차·수레·배·나무·석상·가로등·깃발·이정표·침대·옷장·카운터·화덕·벤치·탁자·의자·구유·상자·통·항아리·화분·더미·걸대)마다 흔한 크기(폭×발밑+위)·폭/키 범위·자라는 쪽(foot|over)·윗면 낱말. 숫자 출처는 `scripts/content/measure-object-footprints.py`(손 도트 실내 v5 + 버들항 소품 킷 칸 통행 실측). 사람 1칸 폭·2칸 키가 기준.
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

## 조수 스킬 읽기 `read_assistant_skill` · 장면 다듬기 `game-scene-polish` (2026-10-21)

데모 세 편(「첫사랑」·Fallen Star·Astra Horizon)을 사람이 손으로 고친 결함을 조수가 같은 실수로 되풀이했다(사용자: 「생각보다 멍청하다」). 교훈을 조수가 실제로 읽는 스킬과 자동 경고 둘로 만들었다.

- **원본은 하나**: `assistant-skills/<id>/SKILL.md`(Claude 스킬과 같은 글). `npm run assistant-skills:bundle` 이 `src/assets/assistantSkills.json` 으로 굽고,
  `src/editor/tools/assistantSkillTools.ts` 의 `list_assistant_skills`·`read_assistant_skill`(6000자 쪽 읽기, domain event)이 그 번들을 돌려준다. assistantSkillTools 계약 가 번들 어긋남을 막는다.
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
- **잠금 중 허용 도구**: 숨기는 것은 버들항·캠퍼스·jp_city 등 비허용 계열 전용 파이프라인뿐이다. `build_monster_*`·`configure_monster_*`·`define_monster_*`·`place_trainer`·`place_field_obstacle`·`set_type_chart`·`set_encounter_table`·`set_shop_stock`·`upsert_skill/state/item`·`author_dungeon`·`create_map`(monster_* 7종) 등 포켓몬 라이크 제작 도구는 어느 것도 숨겨지거나 거부되지 않는다(monsterLockDefault 계약). 시스템 프롬프트의 잠금 덩어리 끝(`GENRE_LOCK_PRESETS['monster-collect'].promptExtra`)에 새 전투 기능(능력 단계 `statStageEffects` · 상태이상 `gen1MajorStatus` · 날씨 `weather` · 특성 `species.ability` · 지닌 물건 `heldEffect` · 조건부 포획볼 `captureProfile.condition`)과 HM 필드 기술(`place_field_obstacle`)이 설정되는 곳, 인자 모양을 읽는 레시피 이름이 한 줄로 실린다.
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
- 테스트(미실행): genreLockCharsets 계약. 헤드리스 증거(SQLite 저장·재로드 포함 26항목): `bun scripts/qa/monster-lock-charset-evidence.mts <out.json>`.

### 얼굴·전투 그림(faceset·battler·트레이너·배경)도 같은 잠금 (2026-10-16)

맵 칩셋·걷기 칩과 같은 구조(`표 → 켤 때 복사 → 조수 경로 diff 판정 → 가장 가까운 허용 대안`)로 얼굴·전투 그림·트레이너·전투 배경·전투 UI 스킨을 잠근다.

- **계열 분류(`src/project/visualFamily.ts`)**: 리소스 id 모양으로 분류한다 — 얼굴(`fantasy-people-face`·`fantasy-creature-face`·`scarloxy-face`·`oprn-creature-face`), 전투 그림(`scarloxy-monster`·`harness-monster`·`generic-enemy`), 트레이너(`oprn-trainer`, `public/assets/battle-trainers/index.json`), 배경(`scarloxy-backdrop`·`emerald-terrain`·`oprn-scenery`·`pokemon-backdrop`·`rtp-backdrop`·`retired-backdrop`), 업로드(`uploaded`), 기타(`other`), 스킨(`skin:<id>`).
- **표·저장 필드**: `GENRE_LOCK_PRESETS[...].visuals?`(`GenreLockVisualDef`)는 `monster-collect` 만 채우며 `romance` 는 비어 있어 기존 동작 그대로다. 저장 필드는 `system.genreLock.allowedFaceFamilies`·`allowedBattleFamilies`(`battler:`/`trainer:`/`backdrop:`/`skin:`)이며 `shapeDatabaseFields` 에 등록됐다. 기본 주인공(미편집)은 짝 얼굴(`generated-faceset-missing-scarloxy-00`)을 받는다.
- **판정(`src/project/genreLockVisuals.ts`)**: `toolRunner` 가 걷기 칩 판정 뒤에 `enforceGenreLockVisuals` 를 호출한다(`ctx.assistantRun` 에서 **새로 생기거나 바뀐** 얼굴·적/종 전투 그림·`TroopRecord.trainerSprite`·전투 배경·`battleUiStyle` 만 검사; 손 편집은 무제한, 통째 도구는 `lenient`). 가까운 허용 그림이 있으면 `GenreLockVisualError`(code `genre-lock`)로 거부하고 대안을 제시하며, 허용 그림이 없으면 칸을 비우고 「생성 대기」 경고를 남긴다(얼굴 → `generate_character_appearance`, 전투·트레이너 → `monster-collect-species`/`battle-trainer-sprites` 하네스). `ensureMonsterGraphic` 도 잠금 시 허용 계열에서 고르고 없으면 비운다(`pendingWhenLocked`).
- **트레이너·카탈로그·검사**: `upsert_troop`·`place_trainer` 가 `trainerSprite` 를 받으며, 생략 시 이름·걷기 칩 역할로 번들 `front` 를 자동 배정(`back=hero_m`)하거나 연출 없음 경고를 낸다. 조수 실행 동안 `withCharsetCatalog` 가 `list_resources`·`monsterGraphicAssignment` 를 허용 계열로 제한하고, `check_genre_lock` 이 `visuals{faceFamilies, battleFamilies, outsiders, pending}` 를 보고하며 프롬프트(`genreLockPromptNote`·`genreLockShortNote`)에 1줄 요약이 실린다.
- **빈틈·검증**: `ActorRecord.battleCharacterResourceId`·`species.graphic.fieldGraphic` 은 미잠금. 헤드리스 증거: `bun scripts/qa/monster-lock-visuals-evidence.mts <out.json>`.

## 몬스터 자산 역방향 잠금 (2026-10-17)

정방향 잠금(`genreLock`)의 반대 방향으로, 몬스터 수집 게임이 아닌 프로젝트(JRPG·연애 등)에서는 포켓몬식 도구·자산이 노출되거나 쓰이지 않게 막는다(새 저장 필드 없음).

- **단일 판정 입구(`src/project/genreLockMonsterAssets.ts` `monsterAssetsAllowed(project, turn)`)**: 몬스터 게임 증거(`projectHasMonsterGameEvidence`: 선언된 `genre`/`genreLock.preset`/기획 프리셋/`monsterCollection`/몬스터 파티 전투/`monsterCampaign`/몬스터 칩셋 맵; 기본 종·칩셋 정의 자체는 증거 아님, 도구 실행 **전** 프로젝트 기준)가 있거나 이번 요청이 몬스터 수집 턴(`ToolContext.monsterTurn` ← `isMonsterRequestTurn(task)`, `monsterGameRequest.ts`)일 때만 참. `CLASSIC_RPG_MARK` 만 있고 수집 고유 낱말이 없으면 차단한다.
- **거부 표**: `MONSTER_ONLY_TOOLS` 18종(`build_monster_game`/`tournament`/`expedition`, `configure_monster_style`/`campaign`/`system`, `read`/`review_monster_game`, `define_monster_species`/`families`, `rename_monster_species`, `give_starter_monsters`, `set_type_chart`, `place_trainer`/`monster_center`/`monster_pc`/`badge_gate`/`field_obstacle`)과 일반 도구의 몬스터 전용 인자(`ARG_RULES`: `set_project_genre monster-collect`, `reset_project genrePreset`, `author_dungeon genre:pokemon`, `configure_game_systems battleModel:gen1`/`monsterCare`). 일반 RPG 공용 도구(`place_npc`·`upsert_enemy`·`upsert_troop`·`set_encounter_table`·`make_hunting_ground`·`place_field_enemy`·`author_dungeon`·`author_wild_route`)는 열어 둔다.
- **강제 지점**: ① `toolRunner.runToolDefinition` 선행 거부 ② 실행 뒤 `assertMonsterAssetLock`(`genreLockMonsterAssetsDiff.ts`) diff 거부(몬스터 칩셋·시스템 필드·그림; 통째 도구는 경고) ③ `withCharsetCatalog` + `monsterAssetCatalogFilters` · 공간/타일셋 참고문서 필터 ④ 노출(`createPiToolset`·`find_tools`·`buildSessionRegistryTools`·워커 `allowedDefinitions`) ⑤ 프롬프트(`TASK_RECIPES`·`intentSystemPrompt`·`buildIntentFacts`·`GAME_SYSTEM_PROMPT_GENERIC`) ⑥ `gameCheck/monster.ts`(`isDeclaredMonsterGame`) ⑦ `check_genre_lock`(`data.monsterAssets`). `set_encounter_table` 의 몬스터 표지 자동 점화도 `markerAllowed` 일 때만 동작한다.
- **거부 응답·예외·검증**: 거부 시 일반 RPG 대체 도구와 해제 경로(「몬스터 수집 게임 만들어 줘」 요청)를 안내하며, `ctx.assistantRun` 에만 적용(손 편집·이미 들어 있던 몬스터 그림 유지). 전후 확인: `npm run qa:game -- toollist [--json out]`.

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

**구성기 맵 · 트인 땅 배치 기준 (`src/project/mapNamedLocations.ts` · `src/ai/piAgent/layoutQuality.ts`):**
- `compose_*`·`layout` 방 짓기는 `COMPOSED_LAYOUT_TAG`(`composed-layout`)를 달아 `inspectPiLayoutQuality` 가 `isComposedLayoutMap(map)` 으로 건너뛴다.
- 통행 바닥 절반 이상이 모래·눈 재질이면 `OPEN_LAND_LAYOUT_LIMITS`(빈 바닥 ≤45%·빈 정사각형 ≤9·대칭 ≤2.2)를 적용하고, 수리 뒤에도 미달이면 `piLayoutShortfallPrompt` 로 거짓 «이상 없음» 보고를 막는다.

**요청 특징 확인표 · 독립 비평가 · 다듬기 모드 (`src/ai/piAgent/featureReview.ts` · `src/editor/handInterior/bareFloor.ts`):**
- 공간 짓기 턴(`spatialWork`)에서 `set_feature_checklist`(3~6항목, 최대 8) → 턴 끝 1배 `show_map_region` 렌더 + 별도 판정 호출(`imagesSeen` 검증) → 실패 시 최대 3바퀴(`featureRepairPrompt`)·12분 상한. 빈 바닥은 `bareFloor.ts`(2×2 빈 덩이 ÷ 방 바닥+벽 2줄, 한도 15%)로 기계 측정한다.
- 독립 비평가(`featureCriticPrompt`, 끄기 `OPRN_FEATURE_CRITIC=0`)가 원문과 1배 전체 그림만으로 `critic:<mapId>` major 목록을 낸다. 미해결 항목이 남으면 「다듬기 (최대 30분)」(`request.polish`, 최대 8바퀴, `FEATURE_POLISH_TOOLS`)로 이어 고친다.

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

`exits[].x,y`는 이동 이벤트를 놓을 실제 출구 칸이다. 왕복 연결을 주문받으면 조수는 이 좌표에 playerTouch 이동을 설치한다. 바닥 그림이나 start 선언만으로 이동 이벤트가 생기지는 않는다. 구 verify-shots 출구 검증 기록은 실제 조수가 출구 (4,6)/(5,6)와 동일한 칸에 이벤트를 쓴 기록, SQLite 저장 칸과 플레이 귀환을 대조한다.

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
- 스키마 계약 테스트(`generateMap`·`connectedDungeonGeneration`)는 숨김을 풀어 확인한다. 대체 칩셋이 생기면 이 차단을 해당 계열로 풀거나 생성기를 옮긴다.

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
- 연출 미리보기 도구 `preview_choreography`(`tools/retroChoreographyTools.ts`, A2): 연출 id 하나를 받아 층별 프레임 스트립을 한 장 그림(`src/assets/retroChoreographyPreviewImage.ts`, 700×224 수준 스티치)으로 만든다. 그림은 도구 이름으로 결과에 붙는다 — `src/ai/piAgent/toolAdapter.ts` 와 `src/ai/assistantSession.ts` 두 곳에 같은 분기가 있으니 도구를 더하면 둘 다 본다. 조립(`upsert_choreography`) 뒤 시트가 맞는지 눈으로 보는 용도. 증거: 구 연출 미리보기 캡처.
- pixelfx 코드 효과 도구(2026-10-31, `src/editor/tools/pixelFxTools.ts`): `list_pixel_fx`(낱말·분류·loopOnly) → `preview_pixel_fx`(시간순 8칸 그림, `src/pixelfx/previewSheet.ts`, 두 이미지 배선 `toolAdapter.ts`·`assistantSession.ts`) → `attach_pixel_fx`(기술·아이템·직업 공격, `target:"animation"` 은 `showAnimation` 용 id 만) · `set_event_pixel_fx`(이벤트 페이지 상시 효과) · `place_pixel_fx`(빈 칸에 효과만 있는 투명 이벤트 `ev_pfx_x_y`). 인자는 고정 키, 색은 `color` 한 색 또는 `palette`, 없는 id 는 가까운 효과를 붙여 거절한다. 능력 색인 `pixel-fx`. 계약은 `openwiki/pixelfx-effects.md`.
- 읽기 도구 `read_directing_guide`(2026-10-02): 컷신 연출 레시피의 정본은 `src/editor/tools/directingGuideTools.ts` 의 `DIRECTING_GUIDE` 하나다(놀람·폭발·지진·기절·유령·순간이동·마법·회상·수중·빛기둥 장면을 어떤 비트로 겹치는지, 오래 남는 효과를 되돌리는 법, 컷신 밖 명령 id). `script_cutscene` 설명과 능력 색인 `cutscene-directing`, 컨텍스트 「고수준 툴 우선」 줄이 이 도구를 가리킨다. `CUTSCENE_BEAT_SCHEMA` 는 비트가 실제로 읽는 칸을 **전부** 선언한다 — 미선언 칸은 Gemini 가 보내지 않는다(2026-10-02 전: `shake.intensity`·`flash.color`·`picture.resourceId`·`parallel.beats` 가 빠져 있었다). parallel 안쪽은 순환 $ref 대신 한 단계만 같은 모양으로 펼친다. 같은 지침의 「전투 연출」 절(2026-10-02)이 적 쓰러짐(collapseEffect)·전투 배경 겹(backdropLayers)·상태 오라(battleAura)·이펙트 겹치기·화면 필터(displayFilter)를 안내하고, 능력 색인 `battle-presentation` 이 그 도구 칸을 묶는다(openwiki/runtime-battle.md).
- 읽기 도구 `read_retro_skill_guide`: 지침의 정본은 `src/assets/retroSkillMechanics.ts` 의 `RETRO_SKILL_DESIGN_GUIDE` **하나**이고 묶음 작성자와 조수가 같은 문자열을 읽는다(기믹 어휘·`upsert_skill` 필드 대응·새 스킬이 연출을 빌리는 절차·크로노 트리거/FF 풍 예시). 지침을 고칠 땐 이 파일만 고친다.
- 흐름 증거(모델 없이 도구 레지스트리만): `scripts/qa/runtime/retro-assistant-build-project.mts` — 새 직업 「화염 검투사」 + 상태 + 스킬 8개를 만들고 `retro2003-skills-gif.mjs --set custom` 으로 8/8 재생을 확인.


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

- `repair_fence` (구 fenceRepairTools.ts, 로직 구 village/fenceRepair.ts): 「담장이 엉망, 새로 만들지 말고 손봐줘」.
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
- 자동 생성 도구 카탈로그 는 손으로 세 줄을 넣었다(생성 스크립트가 vitest 를 돌려 실행하지 않음) — 다음 재생성 때 확인.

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

`sculpt_relief`는 잠긴 높이 변경과 집 전체/문 앞을 비평탄하게 만드는 변경을 원자적으로 거부한다. 집터 전체와 문 앞을 같은 높이로 옮기는 작업은 허용한다. 일반 contour/ridge/lake/road 계획기는 구조 배치의 전체 사각형을 보호한다. 사각형 밖에 있는 문 앞도 높이·물·소품 변경에서 보호하고 길의 바닥 칠하기는 허용한다. 자동 경사 접합이 문 앞 높이를 바꾸면 계획 전체를 거부한다. 근거·실제 모델 수정/SQLite 재로드: 구 지형 AI 편집 캡처.
버들항 지도에 기존 `author_house`의 다른 칩셋 번호를 쓰는 경로는 거부하고 새 집 도구를 안내한다.
`place_terrain_house` 필수 인자는 `mapId,anchor`다. 원본은 `houseKits`에서 고른 `kitId`만 지정하고 width/stories를 생략한다. 명시적 kitId가 없으면 기본 width=7/stories=1의 조립 스타일 경로이며 모르는 kit/style은 거부한다. 시스템 프롬프트는 원본 탑/박공/날개 등 형태를 섞도록 안내하고, 크기·지붕 조절 요청에만 조립 스타일을 사용한다. 버들항 원본 집 목록 128종에는 도시 구역과 세션 생성 집이 포함되지 않는다.
`read_tileset_reference` 이미지의 offset=0은 첫 페이지로 허용한다(엄격한 공급자 스키마가 기본 숫자 0을 채우는 경우).
0이 아닌 이미지 offset은 여전히 거부한다.

조수 그림은 `src/editor/reliefMapView.ts`의 엔진 renderRelief/줄 띠/들림을 browser `toolImageRenderer`와 headless
`scripts/qa-game/render.mts`가 함께 쓴다. 높이만 바뀌어도 mapVisualContent가 변경을 잡는다.
65,536칸을 넘는 relief 그림은 작은 영역 요청을 명시적으로 요구한다. 배경/스크롤 미지원 거부는 유지한다.
실제 모델 생성 전후·SQLite 재로드·출하 플레이어의 세 집 문 앞 실제 이동 근거는
구 지형 조수 라이브 캡처와 `scripts/qa/terrain-assistant-live.mts`를 본다.
CLI는 UI 의도 분류 요청을 대신하지 않는다. 에디터 채팅과 출하 플레이어 확인은 별도 capture 스크립트에 있다.
원본 집 3종의 실제 모델 배치·현재 칩셋 바닥 접합·네 방향 경사로의 키/마우스 왕복 근거는 구 지형 접합 캡처에 있다. 조수 그림도 `reliefGroundSurface`로 같은 원본 바닥 투영을 사용한다.


## 조수 4층 타일 계약 · 칩셋 계열 검사 · 그림 연출 (MZ식 4층)

- **쓰기 도구의 4층 (`layers[0..3]` + 그림자):** 맵 타일 쓰기 도구(`paint_tiles`, `fill_region`, `stamp_object`, `paint_road` 등)는 1층(바닥)·2층(바닥 장식)·3층(물체 하단)·4층(물체 상단)과 그림자 레이어를 직접 다루며, 읽기 도구(`get_map_region`, `show_map_region`)와 도구 이미지 렌더러도 4층 전체를 반영한다.
- **칩셋 계열 검사 (`tileset-family-change` · `ask_tileset_change`):** 맵의 기존 칩셋 계열과 다른 계열로 바꾸는 쓰기는 실행기에서 `tileset-family-change` 로 차단하고, 사용자가 명시적으로 허용할 때만 `ask_tileset_change` 를 거쳐 전환한다.
- **그림 연출 (`script_cutscene_staged` · `generate_cutscene_art`):** 무대 컷신과 대화창 위치·그림 표시를 한 번에 저작하며, 생성형 그림은 ChatGPT 경로(`editor-ai-panel.md` 「생성형 그림은 ChatGPT 한 경로」)를 따른다.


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
- 회귀 계약: aiOutdoorTilesetDefaults 계약. 기존 합본 마을 팔레트/파사드 검사는
  타일셋을 명시해 본래 검사 대상을 유지한다. 이번 세션에서는 vitest/gates/typecheck 미실행.
  브라우저 관측: 2026-09-21 AI 야외 기본값 리포트.



## 조수 웹 검색 도구 (2026-09-21 · 2026-12-06 로컬 CLI 내장 검색 전환)

- **로컬 CLI 경로(`local-cli:claude|codex|agy|gemini`)는 각 CLI 자신의 내장 웹 검색만 선별 허용한다(2026-12-06).**
  Claude·Gemini·Agy 단독 사용자가 Codex(ChatGPT) 로그인 없이도 자기 구독으로 검색할 수 있게, 셸·파일·브라우저·`WebFetch`는
  계속 차단한 채 웹 검색 도구 하나만 연다(`claude`: `--tools WebSearch` + `--allowedTools WebSearch,mcp__oprn`,
  `codex`: `web_search="live"`, `gemini`: `EXCLUDED_BUILTINS`에서 `google_web_search`만 해제,
  `agy`: `search_web` 허용 및 `native_tool_start/end` 브리지). 리드 오케스트레이터·`smallTask`·보조 `complete()`에서는 끄고,
  로컬 CLI 세션에는 Codex OAuth에 묶인 MCP `web_search`를 중복 선언하지 않는다. 각 CLI의 네이티브 웹 검색 이벤트는
  `LocalCliEvent`의 `native_tool_start` / `native_tool_end` → `tool_execution_start/end (name:"web_search")`로 브리지돼
  편집기 상태바·활동 로그·웹 검색 통계와 동일하게 연동된다.
- **비-CLI(직접 API) 경로는 기존 `web_search({query})`를 유지한다.** 레지스트리 등록은 `src/editor/tools/webSearchTool.ts`,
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
- 자세한 범위와 남은 rename/repair 문제: 2026-09-20 데이터 무결성 리뷰. 테스트 작성만 했으며 gates/vitest 미실행.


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
- eventCommandAssistTool 계약: 페이지/기존 데이터 보존, dryRun, 누락 대상,
  긴 페이지, 명시 추가, 취소/오래된 결과, 실제 공용 생성기의 검증 재시도 계약.
  실행 결과와 브라우저 근거는 2026-09-20 이벤트 명령 리포트에 기록한다.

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
검토를 검증한다. event-ai-shared-assistant 계약는 LLM 응답만 고정하고 실제
브리지·세션·도구·모달에서 검토 전 미변경, 다른 페이지 보존, 적용과 한 번 되돌리기를 확인한다.


## NPC 공용 얼굴 매핑 연결 (2026-09-18)

`place_npc` / `make_villager`와 `eventCompile`은 `sharedCharacterFaceResolver`의 공용 자료를 사용한다.
브라우저 조수는 턴 시작 시 `/__oprn/shared-character-graphics`를 no-store로 다시 읽고,
실패하면 오래된 매핑으로 저작하지 않고 턴 오류로 처리한다. DB 탭의 읽기·저장 성공도 같은 캐시를 갱신한다.
헤드리스 동기 도구의 초기 자료는 서버 초기값과 같은 `defaultSharedCharacterGraphics()`다.
자동 얼굴은 각 페이지의 실제 charset/frame으로 찾는다. `mapped`만 changeFace를 생성하고,
`pending` / `no-face` / 없는 항목은 시트 번호나 나이로 추정하지 않는다.
명시한 최상위 face > 페이지 face > 공용 매핑 순서를 유지한다. 명시 textureKey도 공용 매핑으로 해석한다.
기존 저장 이벤트를 소급 변경하지 않는다. 회귀 계약: npcSharedFaceMapping 계약.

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
- 회귀: fullCharacterReferenceAudit 계약(자동 얼굴 해제 목록·호스트 이전). 대조 시트는 칩/얼굴/흉상 전후 192칸.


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
  대화·원본 매니페스트의 전부다. 이번 툴 2개(+약 470토큰)만으로 aiWorkItemOutcomeGateSmoke 계약 가
  `original-context-window-exceeded: no room for the original context manifest` 로 **턴 자체가 죽는** 상태가 됐다
  (`contextBuilder.buildGroundedRequest` → `originalContext.message`). 그 픽스처는 임의 모델 id 를 쓰고 있어
  실제 카탈로그 모델로 바꿨 복구했고, 천장은 `test/aiToolCatalogBudget.test.ts` 래칧(99,000토큰)으로 드러냈다.
  좀은 창에서 툴을 줄이거나(도메인 스코핑) 매니페스트를 줄이는 결정은 **아직 없다 — 다음 툴 추가 전에 필요하다**.
- 계약: openingStillCatalog 계약(스틸 순서·호환 꼬리·기존 카탈로그 불변),
  `test/openingEditTools.test.ts`(부분 편집 5종 op · 경계 14가지 거부 · 음악 저장·참조 검증·내보내기 수집),
  openingMusicRuntime 계약(반복 재생·장면 전환 유지·종료/건너뛰기 정지·재생 불가 시 진행 보장),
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
  aiEditorReachParity 계약 REQUIRED_FACADES 에 `set_opening → system.opening`,
  `test/aiToolCapabilityIndex.test.ts` 색인 상한 4,800 → 4,900(실측 4,811자/활성 226툴 — 조용한 상향 금지 규칙에 따라 함께 기록).
- 런타임 소비는 기존 그대로다: `player.ts` 가 New Game 직전에 시퀀스를 재생한다(`runtime-sessions.md`).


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
  받는다 — 스크립트·테스트·과거 대화 재생이 같은 결과를 내야 하기 때문(과거 도구 폐기 로드맵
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
- 회귀: mapLocationTools 계약(12건 — 등록 모드, 이름/부분일치/점 해석, 이름 변경 후 ID 불변,
  참조 있는 삭제 거부, detach/freezeRect/remap 복구, 승격 멱등 + layoutPlan 불변,
  `find_layout_regions` 가 사람 층을 보지 않음).


## 도구 레지스트리 노출 규칙 (`toolRegistry.ts`) · HM 필드 기술 게이트

- **하이브리드 네이티브 도구 노출 (`src/editor/tools/toolRegistry.ts` · `src/editor/assistantToolMode.ts`):** 모든 활성 도구는 `toolRegistry.ts` 에 도메인별(`core`, `map`, `tile`, `event`, `database`, `audio`, `quest` 등)로 등록한다. 일반 Pi 채팅은 의도 기반으로 초기 핵심 후보(`initialToolNames`)를 싣고, 워커가 `find_tools` / `load_tools` 검색 결과로 라운드 중 필요한 도구를 추가 마운트한다(읽기 전용 모드·역할별 `toolNames` 상한과 `system.genreLock`·몬스터 역방향 잠금은 유지). 조수 v2 에서는 `src/ai/v2/request/toolGroups.ts` 풀과 `tools/toolExposure.ts` 예산을 따른다([assistant-v2.md](assistant-v2.md)).
- **퀘스트·스킬·하네스 연동:** 퀘스트 프리셋과 등록 계약은 [quest-register.md](quest-register.md), 캐릭터 칩 하네스는 [harnesses/charset-actor.md](harnesses/charset-actor.md), 실내 기물 파생 하네스는 [harnesses/interior-props.md](harnesses/interior-props.md) 를 따른다.
- **`place_field_obstacle` (HM 필드 기술 게이트):** 바위깨기·풀베기·서핑 등 파티 기술 보유 조건(`partyKnowsSkill`)에 따라 통로를 여는 필드 장애물 이벤트를 배치한다.


## 마을 종류 표 — `find_village_type` · `dress_village_quarter` · `dress_joseon_market` (2026-10-22)

- `find_village_type` 로 세계·분위기에 맞는 마을 종류(어촌·시장·산촌·성하마을 등)를 고르고, `dress_village_quarter` · `dress_joseon_market` 으로 구역·장터 좌판 소품을 배치한다. 세부 목적표·칩셋 계약은 [assistant-v2.md](assistant-v2.md) 를 따른다.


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


## `list_puzzle_presets` · `author_map_puzzle` — 상태 공간 모형(BFS) 퍼즐 프리셋 카탈로그 20종 (2026-10-20, jrpg-puzzle-presets-r2)

- `list_puzzle_presets` 는 20종 JRPG 퍼즐 프리셋 카탈로그(품질 등급 `tier:"quality"` 16종 + 옛 호환 `tier:"legacy"` 4종 — `dynamite_rock_blast`·`rolling_boulder_chasm`·`mirror_beam_refraction`·`minecart_track_switch`)를 돌려준다. 품질 프리셋 항목은 `quality` 메타데이터(`family`, `difficulty`, `mechanic`, `eventShapes`, `reset`, `hint`, `reveal`, `roomSize`, `sentence`, `call`)를 함께 제공한다.
- `author_map_puzzle` 은 `{mapId, presetId, puzzleId?, origin?, cells?, gateCell?, rewardCell?, solveSwitchId?, rewardItemId?, rewardItemName?, rewardGold?, nextMapId?, nextX?, nextY?}` 한 번의 호출로 `atlas_biome_interior`(손 도트 실내 20×15 방) 위에 상태 공간 퍼즐 방·2상태 기물(`PuzzleRoom` prop states)·단서 석판·해제 물결 연출(`revealInWaves`, 과도한 화면 섬광 대신 타일 물결 개방 + 미세 흔들림·파티클)·보상 상자를 원자적으로 시공한다.
- 시공 시점 검증: `puzzleMechanicCore.ts` 의 `analysePuzzleModel` 이 상태 공간 모형을 BFS 로 전수 탐색해 ① 시작 상태에서 정답이 아닌 reachable 상태가 2개 이상 존재함(단순 「조사→0번 선택지」 차단), ② 최단 해 길이 $\ge 3$, ③ 모든 오답·막다른 상태에서 정답 또는 리셋으로 돌아가는 경로가 있음을 증명하고, 실제 플레이 절차(`playtest` / `mistakeDemo`)를 반환한다.
- 품질 16종(`PUZZLE_MECHANICS`): `statue_pressure_plates`(석상 밀기 발판 소코반, pushable 바위 2 + 병렬 감시 + 룬석 리셋), `boss_seal_monoliths`(3×3 봉인 수정 라이츠 아웃), `brazier_ignition_order`(관계 단서 4화로 점화 순서), `cathedral_organ_tuning`(오르간 메아리 기억 5단), `two_step_sequence`(4레버 마스터마인드 자물쇠), `riddle_mimic_chests`(3상자 진실/거짓 논리 추리), `elemental_pedestal_swap`(4원소 구슬 제단 배치 `presentItem`), `sluice_lava_bridge`(3L·5L 두 수조 물통 붓기 4L), `cracked_plank_bridge`(무너지는 판자 다리 해밀턴 경로), `number_code_lock`(3자리 산술 단서 자물쇠 `inputNumber`), `balance_scale_weights`(양팔 저울 분동 고르기), `flip_floor_tiles`(4×3 뒤집히는 색판 걸음 퍼즐), 그리고 r4 에서 방째로 다시 지은 옛 넷(`puzzleMechanicsClassic.ts`) — `lever_secret_passage`(경비실·감방 둘·보물고를 쇠창살 셋이 가르는 감옥 회랑, 레버가 창살을 둘씩 감아올리고 지나간 창살은 등 뒤에서 떨어진다), `ice_conveyor_slide`(빙판 동굴 — 바닥 `ice` 에 타일셋 `slideTiles` 규칙, 바위·결정 멈춤목, 북쪽 눈 디딤판), `time_gate_causality`(모래시계 둘로 신전 전체를 과거↔현재로 바꾸는 시대 기물 하나 — 다리는 과거에만, 문은 현재에만), `stealth_guard_patrol`(초소 막사, 경비 둘의 곧은 등불 시야 밟기 = 입구로 쫓겨남, 같은 색 깃발 종 줄로 경비를 돌려세움).
- **정적 도달성 예외 `stagedReach` (r4):** 처음 지도에서는 닫힌 창살·심연 너머라 걸어서 못 닿는 이벤트(회랑 안쪽 레버·창살, 과거에만 건너는 다리 너머 모래시계·문)는 시공기가 `MechanicResult.stagedReach` 에 적어 시작점 도달성 검사에서 뺀다 — 대신 상태 공간 모형이 그 칸을 실제로 밟는 수를 갖고 BFS 가 해·막다른 상태 0 을 증명한다. 모형은 지은 맵의 `isPassable`·`slideRuleAt` 에서 읽는다(시간 신전은 과거 그림을 잠깐 칠해 통행을 잰다).
- **심연·판자·추 그림 (r4):** 손 도트 실내 시트에 심연 가장자리 오토타일(`handInteriorSpec.json` `pits.abyss`, 8방향 마스크 47칸 — `puzzleRoomScenery.buildLayers` 가 `chasm` 칸마다 이웃을 보고 고른다), 심연 위 판자 프레임 넷(`plank bridge` → `cracked` → `falling 1` → `falling 2`, 2층 `overlays` — 판자 칸을 심연으로 파고 그 위에 얹으므로 판자를 떼면 저절로 막힌다), 저울 추 받침(`weight stand`, `weight stand 1..5` 무게 순 크기·재질·눈금)을 더했다. 칩셋에 그 조각이 없으면 옛 그림(마루 판자·투구 받침·검은 빈칸)으로 물러선다.
- 실기 검증 러너: `bun scripts/qa/jrpg-puzzle-play.mts` 가 정본 `project.sqlite` 저장·재로드 무결성(`initLocalProjectStore` → `saveProject` → `openLocalProjectStore` → `loadSnapshot`, `--sqlite-only` 옵션 지원)을 검증한 뒤, 출하 플레이어(`player.html`)에서 실제 방향키 걸음·조사·선택지·숫자 입력·아이템 제시로 오답/리셋과 정답 해제를 끝까지 수행하고 GIF·핵심 프레임을 생성한다.
- **소리·화면 적대 검수 r3 (2026-10-20):** 퍼즐 전용 원본 효과음 세트 `public/assets/puzzle-sfx/`(빌더 `scripts/content/puzzle-sfx/build.py`, 2026-10-20 부터 SNES 샘플 악기풍 합성 `snes.py` 변형 A — 32 kHz·BRR·가우스 보간·FIR 에코, 크기는 옛 칩튠판 게이트 RMS 에 맞춤, 비교 예제는 `python3 scripts/content/puzzle-sfx/snes.py`, id `cc0-sound-puzzle-<cue>`, 표 `src/assets/puzzleSfxAssets.ts`)를 `puzzleKit.sfx(cue)` 로 쓴다 — 해결 징글 `secret-solved`(`revealInWaves` 가 첫머리에 울리고 첫 물결에 낮은 굉음 `earth2`), 바위 밀기 `stone-push`, 발판 `plate-press`, 레버 `switch-clack`, 오답 `wrong`(옛 Buzzer1 대체), 수정·판 뒤집힘 `crystal-ping`, 오르간 발판 네 음 `organ-c/e/g/c2`(같은 음색·음높이만 다름). 밀기 소리는 엔진 계약 `EventObjectInteraction.sound`(pushable 전용, 밀기가 시작될 때 `playSoundEffect`)로 낸다. `revealInWaves` 와 옛 프리셋은 더 이상 Flash Screen(런타임이 800ms·85% 로 붙잡아 화면을 통째로 가림)을 쓰지 않고 색조 펄스를 쓴다. 화면 수정: 원소 제단은 원소마다 다른 기물(용암 화로·마나 결정·룬석·돌 구, 옛 판은 네 원소 모두 「포획 구슬 받침」), 두 수조는 쇠살 크기 = 수조 크기·빈 질항아리 ↔ 물동이, 판자 다리는 해제 연출에서 다리를 다시 놓는다(남쪽 출입문만 있는 방이라 옛 판은 북쪽 둑에 갇혔다), 미믹 오답은 주인공을 한 칸 뒤로 튕겨 미믹이 보이게 한다, 오르간 방은 회중석 줄을 채웠다.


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


## `build_blueprint_path` — 청사진 경로를 함수가 짓는다 (2026-10-28)

청사진의 단계(`place`·`event`·`needs`·`gives`)와 엔딩에서 맵 이벤트·조건·스위치·아이템·엔딩 호출을 결정적으로 짓는다(`src/ai/v2/story/blueprintPath.ts` → `story/puzzle.ts` `buildPuzzleChain`). 세부 끝맺음 단계와 칩셋 계약은 [assistant-v2.md](assistant-v2.md) 를 따른다.

- **단계·조건 사슬:** 같은 이름 이벤트를 고쳐 쓰거나 `resolveWhere` 빈 칸에 세운다. `gives` 가 열쇠·쪽지·카드류면 아이템, 그 밖은 스위치로 다음 단계 조건을 건다. 그림 없는 새 이벤트에는 `nearSparkle{radius:2}` 를 달고, `isCodeStep` 은 4자리 정답과 앞 단계 단서 고리를 자동 배선한다.
- **도달·자리·사람·실내 마감:** `judge/eventReach.ts`(`repairEventReach`, `clearTransferLanes`, `clearTargetFronts`)·`story/examineSpot.ts`(`settleExamineSpot`)·`story/personName.ts`(`isPersonName` → 공용 캐릭터 칩)·`place/transferSpot.ts`(`pickTransferSpot`)·`place/exitDress.ts`(`dressInteriorExits`)가 걸어 닿는 자리·가구 위 조사 지점·문 그림·출구 틈을 결정적으로 보정한다.
- **추리 사건 (`story/mysteryCase.ts` · `mysteryCaseTool.ts`):** 추리 청사진이면 용의자 셋·증거 제시(`presentItem`)·지목 선택지를 자동 세운다. `author_mystery_case` 의 `verdict.mode:"chapter"` 는 엔딩 대신 `sw_mystery_<caseId>_solved|wrong` 스위치를 켜 다장(chapter) 추리 구성을 지원한다.
- **결투 규칙:** `upsert_troop.duel` (`{yieldAtPercent, playerYieldAtPercent, forfeit, roundLimit, noItems}`)으로 결투 전투를 설정한다(`clearFields:["duel"]` 로 해제).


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
- 시험 regionPlaceTools 계약(외관·실내·왕복·품목·병합 무손실·되돌리기·거부), 능력 표 `scripts/qa/region-directives/`.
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
