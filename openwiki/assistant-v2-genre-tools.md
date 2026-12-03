# 조수 v2 — JRPG 가 아닌 게임의 장치: 재고 · 셋째 묶음 · 고리 설계 (2026-11-11)

오너 2026-11-11: 「이제 필요한 도구들을 공격적으로 늘려야하는 거 아님? JRPG 만 만들게 아니잖아.」
이 쪽은 **무엇이 비었는지**를 장치(플레이어가 하는 것) 단위로 적는다. 재는 묶음은 `harness-data/assistant-capability/small-jobs-3.json`
(`--set 3`, 36가지 — 문서 `openwiki/harnesses/assistant-capability.md` 「셋째 묶음」). 도구를 늘리는 PR 은 이 표의 줄을 지우고, 그 줄의 일로 전/후를 잰다.

## 출발점 (모델 없음, main `7c5f3b7b62`)

- 편집기 도구 레지스트리 527개(`allTools`) 가운데 v2 풀(`request/toolGroups.ts v2ToolPool`)은 134개, 영어 사본(`tools/toolTextEn.ts`)은 132개.
- 청사진의 단계 종류는 다섯(`src/project/gameBlueprint.ts STEP_KINDS` — talk · find · battle · puzzle · choice)이고 경로 빌더(`story/blueprintPath.ts`)는
  단계를 한 줄 사슬(pickup · code · clue · ending)로 짓는다. 엔딩은 하나다.
- 장르를 아는 곳은 요청 낱말 넷(`request/genre.ts` — 공포 · 퍼즐 · 연애 · 몬스터)이다. 낱말을 늘리지 않는다(리팩토링 규칙 1) — 아래 「고리 설계」가 대안이다.
- 셋째 묶음 36건을 v2 에 넣어 본 값(`classifyRequest` + `exposeV2Tools`, 하네스 픽스처 그대로):

| | 값 |
|---|---|
| 손 정답이 부르는 도구가 모두 처음부터 실린 일 | 8 / 36 |
| 일부는 나중에(`load_tools` · 이름 호출) 닿는 일 | 14 |
| **v2 어디에도 없는 도구가 든 일** | **14** |
| 작은 일(`edit`)로 갈린 일 | 33 — 나머지 셋은 `life-petals-starter`(「…게임으로 만들어 줘」 → 게임 하나, 도구 58개 · 14.5만 자) · `farm-plot-starter`(「밭을 … 만들어 줘」 → 장소 짓기, 26개) · `action-slimes-starter`(「…맵으로 만들고」 → 장소 짓기, 50개) |

  닿지 않는 도구 열넷: `set_deadline_ending` `place_trap` `create_farm_plot` `define_crop` `upsert_fish_species` `configure_fishing` `place_storage_chest`
  `configure_monster_system` `give_starter_monsters` `place_trainer` `lock_door` `set_action_combat` `make_action_enemy` `set_dialogue_system` `manage_flag_slot`(열다섯 이름, 일 열넷).

## 빈틈의 네 갈래

| 표지 | 뜻 | 고치는 자리 |
|---|---|---|
| **U** | 도구는 있는데 v2 에 내놓지 않았다 | `toolGroups.ts` 풀 + `topics.ts` 주제 줄 + `toolTextEn.ts` 영어 글 |
| **W** | 내놓았지만(또는 내놓아도) 계약이 싼 모델에게 넓거나 깨지기 쉽다 — 큰 스키마 · 두 걸음 · 앞선 호출이 없으면 거절 · 한국어 거절 글 | 도구 자신(리팩토링 규칙 3) + `toolTextEn.ts` 의 `hide` |
| **N** | 런타임은 하는데 그 일을 하는 도구가 없다 — 이벤트 명령 JSON 을 손으로 써야 한다 | 새 도구(좁은 것) |
| **R** | 런타임에 없다 | 엔진 — 이 줄기의 PR 에서 짓지 않는다. 가장 작은 변경만 적는다 |

## 재고 — 장치마다

「v2」 칸: 처음 = 작은 일에 처음부터 실린다 · 나중 = `load_tools`/이름 호출로 닿는다 · 없음 = 풀에 없다. 「일」 칸은 셋째 묶음의 id 와 판정 종류(없으면 —).
런타임 파일은 그 장치를 실제로 돌리는 곳이다.

### 추리 · 추론

| 장치 | 런타임 | 편집기 도구 | v2 | 일 · 판정 | 빈틈 |
|---|---|---|---|---|---|
| 가진 물건 가운데 골라 **내민다**(증거 제시) | `presentItem` — `src/player/playScenePresentItem.ts` | 좁은 도구 없음(이벤트 명령) · 사건 통째는 `author_mystery_case` | `patch_event_page` 처음 — 명령 모양은 게임 카드 `gates` 한 줄뿐 | `evidence-present-starter` · `presentReacts` | **N** |
| 범인 지목 → 맞으면 엔딩, 틀리면 말 | 선택지 + `triggerEnding` — `src/player/interpreter/commandCatalog.ts` | `define_ending`(25,330자) + 이벤트 명령 | `define_ending` 나중 | `accuse-ending-starter` · `choiceEndings` | — |
| 단서를 **다 모아야** 열리는 말 | 조건 `all`/`item` — `src/project/session.ts evalCondition` | `upsert_item` + `add_event_page` | 처음 | `clues-all-gate-starter` · `itemsGatedText` | — |
| 사건 통째(용의자 · 알리바이 · 거짓말 반박 · 지목) | 위와 같다 | `author_mystery_case`(44,386자) · `check_mystery_case` | 없음 — 청사진 경로에서만 `story/mysteryCase.ts` 가 스스로 세운다 | — (게임 하나) | **U · W** |

### 연애 · 읽는 게임 · 여러 엔딩

| 장치 | 런타임 | 편집기 도구 | v2 | 일 · 판정 | 빈틈 |
|---|---|---|---|---|---|
| 말을 걸 때마다 **호감이 쌓이고** 문턱에서 말이 바뀐다 | `changeFriendship` · `friendshipAtLeast`(`session.ts`), 또는 변수 | 좁은 도구 없음 — `make_villager`(52,510자, `dialogue.when`)는 없음 | 이벤트 명령. 호감 키는 이벤트의 `characterId` 나 적은 `npcKey` 라야 한다(없으면 조용히 0) | `affection-grows-starter` · `affection-two-pages-built` · `affectionLine` | **N** |
| **선물**(건네면 하나 줄고 호감이 오른다) | `presentItem.consume` · `system.giftSystem` | `configure_game_systems`(선물 시스템) | 없음 | `gift-affection-starter` · `giftReacts` | **N · U** |
| 호감이 차야 되는 **고백 → 엔딩** | 엔딩 조건 `friendshipAtLeast` | `define_ending` | 나중 | `confess-ending-starter` · `affectionEnding` | — (호감 쌓기는 위 N) |
| **N일 기한** 엔딩 | `timeSystem.onDayEnd` — `src/player/playSceneTime.ts` | `set_deadline_ending` | 없음 | `deadline-ending-starter` · `deadlineEnding` | **U · W**(시간 시스템이 꺼져 있으면 거절한다 — 스스로 켜야 한다) |
| 연애 기본값(호감 하트 HUD · 관계 메뉴 · 하루 루프) | `system.socialLoop` | `apply_romance_preset` | 없음 — 이 턴의 선언이 `genre:"romance"` 이고 게임 시작(빈 프로젝트의 첫 장소 또는 scope wholeGame)일 때만 `genreDefaults.ts` 가 깐다 | — | **U** |
| 선택으로 갈리는 **여러 엔딩** | `triggerEnding` | `define_ending` | 나중 | `two-endings-starter` · `choiceEndings` | — |
| 쌓인 깃발(누구와 얘기했나)로 갈리는 엔딩 | 조건 `all`/`switch`/`variable` | 이벤트 명령 | 처음 | `ending-by-talks-starter` · `flagsEnding` | — |
| 대사 기록(백로그) · 오토 · 스킵 | `src/project/dialogueSystem.ts` | `set_dialogue_system` | 없음 | `backlog-on-built` · `projectField` | **U** |
| 갤러리 · 엔딩 목록 | `system.gallery` | `set_vn_extras` | 없음 | — | **U** |
| 주간 일정 고르기(planSchedule · runSchedule) | `interpreter/commandCatalog.ts` | `upsert_schedule` · `list_schedules` | 없음 | — | **U** |
| 대사창 스킨 · 초상 | `set_vn_look` | `set_vn_look` | 나중 | — | — |

### 공포 — 숨기 · 추격 · 함정 · 체력

| 장치 | 런타임 | 편집기 도구 | v2 | 일 · 판정 | 빈틈 |
|---|---|---|---|---|---|
| **쫓아오는 것**, 닿으면 게임 오버 | `src/player/horrorRuntime.ts` · `src/project/chaseBrain.ts` | `make_chase_scene`(26,513자 — `onTouch` 하위 스키마 19,506자) | 나중 | `chaser-starter` · `chaser` | **W**(큰 하위 스키마를 `hide` 해야 한다) |
| 무엇을 한 **뒤에 깨어나는** 추격자 | 페이지 조건(스위치) | `make_chase_scene.activateSwitch` | 나중 | `chase-after-key-starter` · `chaser`(`armedBy`) | **W** |
| **숨는 곳**(옷장 · 통) | `interaction.kind:"hiding"` — `src/player/nearbyActionTarget.ts` | `configure_object_behavior`(있는 이벤트 + `pageId` 가 있어야 한다) · `make_chase_scene.hidingSpots` | 나중 | `hiding-spot-starter` · `hidingSpot` | **W**(두 걸음: 물건 이벤트를 만들고 그 `pageId` 로 다시 부른다) · 그림 없음(야외 칩셋에 옷장 — `[art-gap]`) |
| 밟으면 죽는 **함정** + 그 맵 입구에서 다시 | `killPlayer` · `checkpointSave` — `src/player/checkpoints.ts` | `place_trap` | 없음(`make_horror_loop` 은 나중) | `trap-checkpoint-starter` · `deathTrap` | **U** |
| 전투 없는 **체력**(꽃잎) | 변수 + HUD — `src/player/fieldHud.ts` | `set_life_flower` | 나중 | `life-petals-starter` · `lifeGauge` | — (요청이 게임 하나로 갈린다) |
| 시야에 들키면(집주인 · 경비) | 조건 `eventSeesPlayer` — `src/player/npcPerception.ts` | `place_search_containers` · `set_field_detection` · `set_field_approach_style` | 첫째만 나중, 나머지 없음 | — | **U** |

### 농장 · 생활

| 장치 | 런타임 | 편집기 도구 | v2 | 일 · 판정 | 빈틈 |
|---|---|---|---|---|---|
| **밭**(괭이로 가는 칸) | `map.farmableArea` — `src/player/farming.ts` | `create_farm_plot` | 없음 | `farm-plot-starter` · `farmPlot` | **U**(요청이 장소 짓기로 갈린다) |
| **작물**(씨앗 → N일 → 수확) | `database.crops` | `define_crop` | 없음 | `crop-turnip-starter` · `cropDefined` | **U · W**(`seasons` 를 안 주면 새 작물을 거절한다 — 기본은 사계절이어야 한다) |
| **낚시** | `system.fishing` — `src/player/lifeFieldInteraction.ts` | `upsert_fish_species` · `configure_fishing` | 없음 | `fishing-built` · `fishingSpot` | **U**(세 호출: 아이템 → 어종 → 낚시터) |
| **제작법 + 제작대** | `craftRecipe` · `openCraftShop` — `interpreter/commandCatalog.ts` | `upsert_craft_recipe` · 제작 창을 여는 사람은 이벤트 명령 | 제작법 나중 | `craft-station-starter` · `craftStation` | **N**(제작 창을 여는 것을 놓는 도구 없음) |
| 시간 · 달력 | `src/player/playSceneTime.ts` | `configure_time_system` | 나중 | (아래 일들) | — |
| NPC **시간표**(밤에는 저기 가 있다) | `event.schedule` — `src/player/playSceneMapRuntime.ts` | `set_npc_schedule` | 나중 | `npc-night-schedule-starter` · `npcSchedule` | — |
| **시간대마다 다른 말** | 페이지 조건 `timePhase` | `add_event_page` | 처음 | `night-line-starter` · `timePhaseLine` | **W** — 영어 조건 글(`toolTextEn.ts COND`)이 `timePhase` · `friendshipAtLeast` · `gold` · `timer` 를 말하지 않는다 |
| **자면 다음 날** | `inn.advanceToMorning` · `sleepUntilMorning` | 이벤트 명령 | 처음 | `sleep-next-day-starter` · `sleepNextDay` | **N** |
| **보관 상자**(넣고 꺼낸다) | `openChest` | `place_storage_chest` | 없음 | `storage-chest-starter` · `storageChest` | **U** |
| 괭이 · 물뿌리개 규칙 · 가축 · 건물 · 집 장식 | `system.toolActions` · `farmAnimalBuildings` … | `upsert_tool_action` · `upsert_farm_animal_building` · `upsert_farm_building_type` · `set_session_farm_state` · `upsert_home_decoration_type` | 없음 | — | **U** |
| 기력 · 출하 · 꾸러미 · 가공 설비 | `system.energy` · `shipping` · `bundles` · `makers` — `src/player/dayTransition.ts` | `configure_life_economy` | 없음 | — | **U**(출하 상자를 맵에 놓는 명령은 찾지 못했다 — 정산만 있다) |
| 계절 채집 · 박물관 · 수집 도감 · 생활 스킬 | `seasonalForage` · `museum` · `collections` | `configure_seasonal_forage` · `configure_museum` · `configure_collections` · `upsert_life_skill` | 없음 | — | **U** |

### 몬스터 수집

| 장치 | 런타임 | 편집기 도구 | v2 | 일 · 판정 | 빈틈 |
|---|---|---|---|---|---|
| **포획** 켜기 | `system.monsterCollection` | `configure_monster_system` | 없음 | `capture-on-blank` · `projectField` | **U · W**(켜면 장르 잠금과 배우 73명의 그림이 같이 바뀐다 — 결과 글이 그것을 알려야 한다) |
| **첫 몬스터 고르기**(셋 중 하나, 한 번) | `giveMonster` | `give_starter_monsters` | 없음 | `starter-pick-blank` · `starterPick` | **U** |
| **눈이 마주치면** 다가와 싸우는 트레이너 | `detectionEncounter` — `src/player/npcDetectionEncounter.ts` | `place_trainer` | 없음 | `trainer-sight-blank` · `sightBattle` | **U** |
| 종 · 진화 · 상성 | `database.monsterSpecies` · `typeChart` | `define_monster_species`(5,183자) · `set_type_chart` | 없음 | — | **U** |
| 회복 센터 · 보관함 · 배지 문지기 · 풀숲 길 | `badgeCount` 조건 등 | `place_monster_center` · `place_monster_pc` · `place_badge_gate` · `author_wild_route` | 없음 | — | **U** |
| 필드 기술 장애물(바위깨기 · 서핑) | `partyKnowsSkill` | `place_field_obstacle` | 나중 — 영어 사본 없음 | — | **W** |
| 캠페인 통째 | — | `build_monster_game` | 도구로는 없음(게임 하나 경로가 스스로 부른다) | — | — |

### 퍼즐 · 탈출

| 장치 | 런타임 | 편집기 도구 | v2 | 일 · 판정 | 빈틈 |
|---|---|---|---|---|---|
| **암호 자물쇠** | `inputNumber` · 선택지 | `compile_puzzle kind:"password"`(21,525자) | 나중 | `password-safe-starter` · `passwordLock` | **W** — 지은 이벤트가 투명하다(그 칸에 물건 타일이 있어야 보인다), 숫자 선택지의 **맞는 숫자가 언제나 첫 칸**이다(첫 칸만 누르면 열린다 — 2026-11-11 실측), 스키마가 크다 |
| **밀 수 있는 것** | `interaction.kind:"pushable"` — `src/player/playSceneMovement.ts` | `configure_object_behavior` | 나중 | `push-rock-starter` · `pushable` | **W**(은신처와 같은 두 걸음) |
| **잠긴 문**(조건이 맞아야 지나간다) | 페이지 조건 | `lock_door` | 없음 | `lock-door-key-built` · `lockedTransfer` | **U** |
| **제한 시간** | `timer` 명령 · 조건 | `make_timed_escape`(무너지는 바닥 `area` 가 없으면 거절) | 없음 | `time-limit-starter` · `timeLimit` | **N**(「N초 안에 못 하면 게임 오버」만 하는 도구 없음) · **U** |
| 퍼즐 프리셋 20종 · 승강기 · 시간의 문 | — | `author_map_puzzle` · `list_puzzle_presets` · `place_lift` · `create_time_gate` | 없음 | — | **U** |

### 액션 전투

| 장치 | 런타임 | 편집기 도구 | v2 | 일 · 판정 | 빈틈 |
|---|---|---|---|---|---|
| 그 맵은 **실시간 전투** | `system.actionCombat` · `map.actionCombat` — `src/player/actionHud.ts` | `set_action_combat` | 없음 | `action-map-starter` · `actionMap` | **U** |
| **덤벼드는 적**(스폰) | `map.fieldSpawns` · `enemy.actionProfile` | `make_action_enemy`(3,947자) · `make_hunting_ground` | 없음 | `action-slimes-starter` · `actionSpawn` | **U · W**(부대의 첫 적이 그 적이어야 한다 — 틀리면 거절, 한국어 글) |
| 액션 전투를 실제로 돌려 보기 | 브라우저 | `run_action_combat_test` | 없음 | — | **U** |

### 상점 · 경제

| 장치 | 런타임 | 편집기 도구 | v2 | 일 · 판정 | 빈틈 |
|---|---|---|---|---|---|
| **판매가** | `system.sellPrices` | `set_sell_prices` | 나중 | `sell-price-built` · `sellPrice` | — |
| **통행료**(돈이 있으면 내고, 한 번만) | 조건 `gold` · `changeGold` | 이벤트 명령 | 처음 | `toll-gate-starter` · `paidGate` | — |
| 물건마다 **재고 한정** | `ShopStockEntry` 에 수량 칸이 없다 | — | — | — | **R** — 가장 작은 변경: `ShopStockEntry.quantity?` + 세션의 남은 수량 표(`session.shopStock[eventId][itemId]`) |
| 플레이어가 **가게를 운영**(손님이 와서 산다) | 없음 | — | — | — | **R** — 손님 NPC 스폰 + 진열대 판매 판정이 필요하다(작지 않다) |
| 상점 표현 · 업그레이드 | `shop.economy` · `system.itemUpgrades` | `configure_shop_presentation` · `upsert_item_upgrade` | 없음 | — | **U** |

### 생존 · 수치

| 장치 | 런타임 | 편집기 도구 | v2 | 일 · 판정 | 빈틈 |
|---|---|---|---|---|---|
| 화면의 **수치 게이지**(배고픔) | `fieldHud.widgets`(변수) — `src/player/fieldHud.ts` | `set_project_settings.fieldHud.widgets`(도구 19,707자) + 시작 값 `manage_flag_slot` | 앞 도구 나중 · 뒤 도구 없음(`set_session_start` 는 변수를 못 적는다) | `hunger-hud-starter` · `hudGauge` | **W · U** |
| 시간이 지나면 **수치가 준다** | 병렬 이벤트 + `wait` 로만 | — | — | — | **N** |
| **먹으면 수치가 찬다**(아이템 사용 → 변수) | 아이템은 HP · MP · 상태만 바꾼다. `type:"switch"` 아이템 + 병렬 공통 이벤트로 돌아가야 한다 | — | — | — | **R** — 가장 작은 변경: `ItemRecord.commonEventId?`(쓰면 그 공통 이벤트를 부른다, `src/player/playerItemUse.ts`) |

### 갈래별 합계

장치 56줄 가운데 **U 29 · W 13 · N 7 · R 3**(한 줄에 둘이 겹치면 둘 다 센다 · 빈틈 없음 12줄).
셋째 묶음의 일 36가지 가운데 빈틈이 있는 줄을 재는 것이 27가지, 지금도 닿는 길을 재는 것이 9가지다.

## 셋째 묶음 실모델 측정 요약 (2026-11-11~12)

`harness-data/assistant-capability/small-jobs-3.json` (36건, 기계 판정 기준 · 화면 미검증) 전/후 요약:

| 회차 / 모델 | 통과 | 주요 변화 및 원인 |
|---|---|---|
| Terra high 기준선 (`03a604e917`) | 25/36 | 도구 미노출(U) 8건 · 분류 오인 3건 실패. 모델 없는 닿기 표(처음 8→8/8, 나중 14→13/14, 없음 14→4/14)가 실모델 결과를 그대로 예측. |
| Terra high 1차 수리 후 (`63fc86119c`) | **32/36** | 호출 741→653 · 입력 토큰 16.4M→13.7M. 미통과 11건 중 9건 해소(꽃잎 체력 68→16호출). 남은 4건(기한 엔딩 · 포획 · 은신처 · 시야 트레이너)은 조수 경로(`createPiToolset` + 칩 관문) 거절로 드러남. |
| Haiku 5.5 high (`local-cli:claude`, #4630 전→후) | 21/36 → **29/36** | 호출 921→778 · 환산 비용 $1.52→$0.93. 첫째 묶음 지킴이 12건은 11/12 유지. |
| Haiku 5.5 high 3차 수리 후 (#4643, 부분 10건) | **8/10** (전 6/10) | 기한 엔딩 · 시야 트레이너 · 포획 모두 통과. 남은 실패는 은신처(한 호출 배치 도구 부재)와 빈 시작 맵 삭제 이슈(#4648 대상). |

## 첫 수리 — 내놓기 · 계약 다섯 · 분류 셋 (2026-11-11, 재고 표는 그 전 상태다)

재고 표의 U·W 가운데 작은 것부터 고쳤다. 모델 없는 닿기(36건): 처음부터 다 실림 8 → **27**, 나중에(`load_tools`) 14 → 8, v2 어디에도 없음 14 → **1**(`starter-pick-blank`, 몬스터 잠금), 작은 일(`edit`) 분류 33 → **36**, 처음 도구 20개 초과 3 → 0.

- **내놓은 도구 열다섯**(`request/toolGroups.ts V2_GENRE_TOOLS`, 영어 글 `tools/toolTextEn.ts`):
  `place_trap` · `lock_door` · `place_storage_chest` · `create_farm_plot` · `define_crop` · `upsert_fish_species` · `configure_fishing` · `set_deadline_ending` · `set_dialogue_system` · `set_action_combat` · `make_action_enemy` · `configure_monster_system` · `give_starter_monsters` · `place_trainer` · `manage_flag_slot`.
- **장치 주제**(`request/topics.ts DEVICE_TOPICS`, `upsert_event` 보다 먼저 실림):
  `trap` · `lockDoor` · `storage` · `farm` · `fishing` · `deadline` · `readingAids` · `actionCombat` · `monsters` · `starter` · `trainer` · `codeLock` · `gauge` · `hidePush` · `chase` · `lifePetals` · `craft` · `sellPrice`, `time`(`configure_time_system` · `set_npc_schedule`).
- **큰 하위 스키마 걷기**(`hide`): `make_chase_scene.onTouch`, `compile_puzzle.onSolve.beats`, `make_action_enemy` 의 `actionProfile.extraAttacks` · `spawn.graphic`, `upsert_item.item.equipmentProfile`. `compile_puzzle` 영어 글도 실제 4종(`switch-sequence` · `password` · `item-gate` · `push-switches`)으로 재작성.
- **계약 다섯**(도구 자신 수정):
  - `define_crop`: `seasons` 생략 시 기본 사계절.
  - `set_deadline_ending`: 시간 시스템 미활성 시 기본 시계(6시~새벽 2시, 강제 취침) 자동 활성 + 영어 알림.
  - `make_action_enemy`: `spawn.troopId` 생략 시 단일 적 트룹 생성 + 맵 액션 전투 자동 활성.
  - `compile_puzzle` `password`: 1~6자리 숫자는 숫자 입력, 정답 위치 고정 금지, 무그림 칸 반짝임 + 영어 알림.
  - `configure_object_behavior`: `pageId` 생략 시 첫 페이지 대상.
- **분류 셋**: 장치 주제가 맞을 때 `BECOMES_A_MAP`(「…맵으로 만들고/바꿔」)·`AS_LOCATION`(「마을 빈 땅에 밭을」)을 장소 짓기에서 내리고, 기존 프로젝트의 `INTO_A_GAME`(「…게임으로 만들어 줘」)은 고치기(`edit`)로 분류(`request/place.ts`, `request/scope.ts`, `request/intent.ts`).
- **몬스터 잠금 유지**: `configure_monster_system` · `give_starter_monsters` · `place_trainer` 는 역방향 장르 잠금(`src/project/genreLockMonsterAssets.ts`)을 유지한다.

## 셋째 수리 — 조수 경로(`createPiToolset` + 칩 관문) 보정 (2026-11-12)

칩 관문(`src/ai/piAgent/charsetSelectionGate.ts`)과 장르 잠금은 유지한 채, 도구 자체가 고른 칩과 계약 경계만 보정했다:

| 대상 | 보정 내용 |
|---|---|
| `set_deadline_ending` (`endingTools.ts`) | 0 이하 문턱은 기본 결말로 해석하고 중복 기본 결말 정리. |
| `configure_monster_system` / `place_storage_chest` | 칩 인자가 없으므로 `choosesOwnGraphic: true` 표시. |
| `place_trainer` (`toolRunner.ts` · `trainerTools.ts`) | 잠금·기본 선택 칩을 `noteToolChosenGraphic`(`toolChosenGraphics.ts`)으로 관문에 통지. |
| `stamp_object` (`sharedObjectTools.ts`) | `onOverlap:"nearest"` 가 사람이 선 칸을 비켜 찍도록 보정. |
| `configure_time_system` (`timeTools.ts`) | 이미 켜진 시계에서는 전달한 필드만 갱신(`onDayEnd` 보존). |

## 둘째 수리 — 좁은 도구 넷 (2026-11-12)

기준선에서 통과는 했지만 이벤트 명령을 손으로 조립하던 장치(선물 36호출 · 고백 32 · 증거 내밀기 27 · 제한 시간 25)를 **한 호출**로. 런타임은 그대로다 — 조립만 도구가 맡는다.
`src/editor/tools/genreDeviceTools.ts`(등록 `toolRegistry.ts GENRE_DEVICE_TOOLS`, v2 풀 `V2_GENRE_TOOLS`, 영어 글 `toolTextEn.ts`). 실패 · 알림 글은 영어다.

| 도구 | 한 호출 | 짓는 것 | 지키는 것 |
|---|---|---|---|
| `set_npc_affection` | `{mapId, eventId, talkGain?, gifts?, milestones?, confess?}` | `changeFriendship` · 가진 아이템일 때만 뜨는 「선물한다 / 그만둔다」 · 문턱 대사(`friendshipAtLeast`, 넘은 것 가운데 가장 높은 하나) · 「이야기를 나눈다 / 고백한다」(문턱 전 거절, 넘으면 대사 · 스위치 · 엔딩) | 있던 대사 · 숙박 · 상점은 뒤에 그대로. **말을 걸어 도는 페이지 전부**에 끼운다(진행으로 페이지가 바뀌는 사람도 같다 — `affection-two-pages-built` 의 오답이 «첫 페이지만»이었다). 아이템은 id 나 이름. 호감 열쇠(`npcKey`)를 돌려준다 |
| `set_present_reactions` | `{mapId, eventId, reactions:[{itemId, lines, switchId?, consume?}], otherLines}` | 평소 말 뒤의 `presentItem` — 맞는 물건이면 그 대사(와 스위치), 다른 물건이면 `otherLines`, 없거나 닫으면 아무 일 없음 | 있던 대사 그대로 · 스위치는 등록한다 |
| `set_time_limit` | `{mapId, seconds, endingId?, stopSwitchId?}` | 보이지 않는 이벤트 둘: 들어서면 타이머를 맞추고 시작(한 번) · 남은 시간 0 이면 게임 오버나 엔딩 · 멈춤 스위치가 켜지면 타이머 정지 | 같은 맵에 다시 부르면 새로 짓는다 · 두 이벤트는 빈 칸에 따로 선다. 무너지는 바닥 탈출은 `make_timed_escape`, 날짜 기한은 `set_deadline_ending` |
| `add_hud_gauge` | `{label, initial, max}` | 변수(시작 값) + 변수에 묶인 HUD 위젯 하나 | **지금 화면에 뜨는 HUD 는 그대로**(프리셋 위젯을 풀어 적고 그 뒤에 더한다 — `widgets:[게이지]` 로만 쓰면 체력 · 시계 · 도구가 사라진다) · 같은 모서리의 것 아래에 놓는다 · 같은 이름/변수로 다시 부르면 그 게이지를 고친다 |

**다시 부르기**: 호감 · 내밀기는 끼운 토막의 앞뒤에 `label`(`affection:begin`/`end` · `present:begin`/`end` — 런타임에서 아무 일도 하지 않는다)을 두고, 다시 부르면 그 사이만 갈아 끼운다. 표시가 없으면 두 번째 호출이 토막을 하나 더 쌓아 말을 걸 때마다 호감이 두 번 오른다.

**주제**(`request/topics.ts`): `affection`(낱말에 「선물을/할/하」 · 「고백」 추가) → `set_npc_affection` · 새 주제 `present`(내밀 · 들이밀 · 제시 · 증거 · 보여 주면) → `set_present_reactions` · 새 주제 `timeLimit`(제한 시간 · N초/분 안에 · 카운트다운) → `set_time_limit` · `gauge` → `add_hud_gauge`(+ `manage_flag_slot`). 셋 다 장치 주제(`DEVICE_TOPICS`)다.
게임 카드(`prompt/gameCard.ts`)의 호감 · 타이머 · 내밀기 줄이 손 조립 대신 이 도구를 먼저 가리킨다(세 줄을 줄여 써서 게임 하나의 지시문은 늘지 않는다(−7자, 열쇠·건네기 요청은 +25자) — 상한 테스트 `aiV2PromptBudget` 그대로).

**잰 것(모델 없음)**: 셋째 묶음의 일곱 일(`evidence-present` · `affection-grows` · `gift-affection` · `confess-ending` · `affection-two-pages` · `time-limit` · `hunger-hud`)에 «좁은 도구 한 호출» 풀이를 다른 모양의 정답으로 더했고(21 → 28개),
그 한 호출(고백은 엔딩 정의 + 한 호출)이 일마다의 판정을 통과한다(자기검사 36/36). 일곱 일 모두 그 도구가 처음부터 실린다. 닿기 합계(27 · 8 · 1)는 그대로다 — 손 정답은 여전히 `patch_event_page` 라서다.
실모델로는 아직 재지 않았다 — 호출 수가 주는지는 다음 Terra 실행이 말한다.

## 남은 것(차례)

1. **물건 하나를 은신처 / 밀 수 있는 것 / 제작대 / 침대로 놓기** — 지금은 물건 이벤트를 먼저 세우고 `configure_object_behavior`(기준선에서 은신처 11호출 · 밀기 15 · 제작대 13으로 통과).
2. **얘기한 사람 수 · 고른 것으로 갈리는 엔딩**(기준선 42 · 32호출) — 고리 설계의 `endings[]` 가 맡는다. 좁은 도구로 먼저 낼지는 `endings[]` PR 에서 정한다.
3. **영어 조건 글**(`toolTextEn.ts COND`)에 `timePhase` · `friendshipAtLeast` · `gold` · `timer` — 게임 하나 경로의 지시문과 같이 본다.
4. 내놓지 않은 큰 묶음: 사건 통째(`author_mystery_case`) · 연애 기본값(`apply_romance_preset`) · 생활 경제(`configure_life_economy`) · 몬스터 종 · 센터 · 배지 — 고리 설계의 종류가 정해지면 그 빌더가 부른다(모델에게 4만 자 도구를 싣지 않는다).
5. **「박사 … 몬스터 세 마리 중에 한 마리」**(`starter-pick-blank`) — 몬스터 잠금이 `give_starter_monsters` 를 가린다. 기준선에서는 손 조립으로 통과했다(14호출).

## 런타임 빈틈 — 엔진 PR 제안 둘 (제안 · 구현 전)

재고의 **R** 셋 가운데 작은 둘. 하나에 PR 하나, 스키마 칸 하나씩이다. 가게 운영(손님이 와서 산다)은 작지 않아 여기 넣지 않는다.

**① 재고가 한정된 상점 물건 — `ShopStockEntry.quantity?`**

- 지금: `ShopStockEntry { itemId, seasons?, priceOverride?, displayTileId?, priceBySeason? }`(`src/project/types/events.ts`) — 수량 칸이 없어 「회복약은 3개까지만 판다」를 적을 수 없다.
- 스키마: `quantity?: number`(이 상점이 파는 총 개수, 없으면 무한) · `restock?: "never" | "daily"`(없으면 never — daily 는 시간 시스템의 하루 끝에 되찬다).
- 세션: `PlaySession.shopSold?: Record<string /* mapId:eventId */, Record<ItemId, number>>` — 세이브에 든다. `src/project/shopStock.ts` 의 진열 해석이 남은 수(`quantity − sold`)를 같이 돌려준다.
- 런타임: 사는 길에서 남은 수를 넘겨 살 수 없고(수량 고르기의 상한), 상점 창이 「남은 N」을 보이고 0 이면 흐리게. 하루 끝(`dayTransition.ts`)에 `daily` 를 비운다.
- 읽기 · 검증: `io/shapeCommandFields.ts`(1 이상의 정수) · 저장 · 재로드 왕복. 도구: `set_shop_stock` 의 항목에 `quantity`.
- 검사(작은 일): 상점을 따라가 그 물건을 `quantity` 번 사면 그다음은 못 산다 · 다른 물건은 그대로.

**② 쓰면 사건이 도는 아이템 — `ItemRecord.commonEventId?`**

- 지금: 아이템 사용(`src/player/playerItemUse.ts useItemFromMenu`)은 HP · MP · 상태 · 기술 · 스위치(`type:"switch"` + `switchId`)만 바꾼다. 「빵을 먹으면 배고픔 +30」은 스위치 아이템 + 그 스위치를 보는 병렬 공통 이벤트로 돌아가야 한다(한 번 켜진 스위치는 다시 못 쓴다 — 소모품이 안 된다).
- 스키마: `commonEventId?: string` — 메뉴에서 쓰면(다른 효과를 적용한 뒤) 메뉴가 닫히고 그 공통 이벤트가 한 번 돈다. 다른 효과가 없는 아이템도 이 칸이 있으면 쓸 수 있다.
- 런타임: `useItemFromMenu` 가 `{ kind: "used", runCommonEventId }` 를 돌려주고 필드 장면이 메뉴를 닫은 뒤 인터프리터에 넣는다(스위치 아이템이 메뉴를 닫는 길과 같다). 전투 중 사용은 첫 판에서 뺀다(필드 · 메뉴만).
- 읽기 · 검증: 없는 공통 이벤트 id 는 저장 검증에서 거절(`orphan FK` 권한표에 한 줄) · 도구: `upsert_item` 의 `item.commonEventId`.
- 검사(작은 일): 그 아이템을 쓰면 수가 하나 줄고 공통 이벤트의 명령(변수 +30)이 돈다 · 안 쓰면 그대로.

## 고리 설계 — 청사진이 한 줄 경로가 아닌 게임을 말하는 법 (제안 · 구현 전)

지금 청사진은 「시작 → 엔딩」 한 줄이다: 단계마다 앞 단계가 켠 것을 읽고, 엔딩은 하나, 되풀이하는 행동도 쌓이는 값도 없다.
연애(호감을 쌓는다) · 수집(N개를 모은다) · 생존(쫓기며 버틴다) · 농장(기르고 판다) · 추리(모아서 지목한다)는 **고리**가 있는 게임이다.
장르 낱말을 늘리는 대신 **모델이 청사진에 고리를 적고**, 경로 빌더가 그 고리를 이벤트로 짓고, 걷기 검사가 그 고리를 돌려 본다.

**청사진에 더하는 칸 셋**(`src/project/gameBlueprint.ts` — 모두 선택 칸, 옛 청사진은 그대로 읽힌다):

```ts
interface GameBlueprint {
  // … 지금 칸 …
  /** 쌓이거나 줄어드는 값 — 호감 · 모은 수 · 꽃잎 · 번 돈. 이름은 플레이어가 읽는 말. */
  meters?: { id: string; name: string; start: number; show?: "hud" | "menu" | "none" }[];
  /** 고리 — 등뼈(steps)의 두 단계 사이에 걸린다: after 가 끝나면 열리고, 목표에 닿으면 opens 단계가 열린다. */
  loops?: GameBlueprintLoop[];
  /** 엔딩 여럿 — 위에서부터 처음 맞는 것. 마지막은 조건 없는 기본. 없으면 지금의 ending 하나. */
  endings?: { name: string; how: string; when?: { meter: string; atLeast: number } | { choice: string } }[];
}
interface GameBlueprintLoop {
  id: string;                                    // l1, l2 …
  kind: "raise" | "collect" | "survive" | "grow" | "deduce";
  after?: string;                                // 이 단계 뒤에 시작(없으면 처음부터)
  opens?: string;                                // 목표에 닿으면 열리는 단계(그 단계의 needs 가 된다)
  meter?: string;                                // 이 고리가 움직이는 값
  goal?: number;                                 // 목표 값(기본 3)
  place: string; who?: string;                   // 어디서 · 누구와
  // 종류마다 한두 칸만 더 — 아래 표
}
```

**종류마다 — 모델이 적는 것 · 빌더가 짓는 것 · 걷기 검사가 보는 것:**

| kind | 모델이 더 적는 칸 | 빌더가 짓는 것(있는 함수 · 도구) | 검사(모델 없음) |
|---|---|---|---|
| `raise` — 관계를 쌓는다 | `who` · `ways: ("talk" \| "gift")[]` · `gift?`(아이템 이름) · 문턱 대사 `lines` | 그 사람 이벤트에 말 걸기 +1 · 선물 +2(하나 줄어든다) · 문턱 페이지. 값은 호감도(`changeFriendship`, `characterId` 를 단다) · 표시(`show`)는 HUD/관계 메뉴 | `goal` 번 말을 걸면 `opens` 가 열리고 그 전에는 잠긴 말(`affectionLine` · `affectionEnding` · `giftReacts` 와 같은 따라가기) |
| `collect` — N개를 모은다 | `thing`(이름) · `count` · `places: string[]`(흩어 둘 장소) | 장소마다 한 번만 주는 줍기(`place_chest look:"item"` · 조사 지점) + 모은 수 변수 + HUD 「n/N」. 그림이 없으면 `[art-gap]` | 시작에서 걸어서 N개에 모두 닿고(잠긴 단계를 지나지 않고), N개째에 `opens` 가 열리며 N−1개로는 안 열린다(`itemsGatedText` · `flagsEnding`) |
| `survive` — 쫓기며 · 시간 안에 · 체력이 남아 있게 | `threat: "chaser" \| "timer" \| "hazard"` · `seconds?` · `life?`(meter) · `safe?: ("hide" \| "checkpoint")[]` | `after` 단계가 켠 스위치로 깨어나는 추격자(`make_chase_scene.activateSwitch`) · 은신처 · 들어설 때 체크포인트 · 타이머 시작/시간 초과 · 체력 값(`set_life_flower`) — `opens` 단계가 위협을 끈다 | `after` 전에는 위협이 없다 · 뒤에는 닿으면/0초면/0장이면 끝난다 · `opens` 뒤에는 꺼진다 · 체크포인트 · 은신처에 닿는다(`chaser armedBy` · `timeLimit` · `lifeGauge` · `deathTrap`) |
| `grow` — 기르고 판다 | `product`(작물·물고기·제작물 이름) · `days` · `sellTo`(상점 사람) · `goal`(번 돈) | 시간 시스템 · 밭+작물+씨앗 상점(또는 낚시터 · 제작법) · 판매가 · 번 돈 값 | 시작 돈으로 씨앗을 살 수 있다 · `days` ≤ 기한 · 판매가 × 거둘 수 있는 수 ≥ `goal` · `goal` 에서 `opens` 가 열린다(`cropDefined` · `farmPlot` · `sellPrice` + 셈) |
| `deduce` — 모아서 지목한다 | `suspects: string[]` · `culprit` · `clues: {name, place, points: string}[]` · `accuse`(누구 앞에서) | 단서 줍기 · 용의자마다 증거 내밀기 반응 · 지목 선택지(맞으면 `opens` 또는 엔딩, 틀리면 말·나쁜 엔딩) — 지금의 `story/mysteryCase.ts` 가 이 선언을 받아 짓는다 | `check_mystery_case` 의 특정 가능성 + 지목을 길마다 따라가기(`presentReacts` · `choiceEndings`) |

**기한**은 고리가 아니라 청사진의 한 칸이다: `clock?: { days: number; onEnd: string }`(`onEnd` = endings 의 이름) → 시간 시스템 + `set_deadline_ending`. 검사는 `deadlineEnding`.

**왜 이 모양인가.**

- **등뼈는 그대로다.** 고리는 두 단계 사이에 걸리고 고리의 목표가 다음 단계의 `needs` 다 — 그래서 지금의 사슬 깊이 · 닿기 · 잠김 글 검사가 그대로 돈다. 걷기 검사(`walkBlueprint`)는 잠긴 단계에서 「그 고리를 `goal` 번 돈다」 한 걸음만 더한다.
- **장르 낱말이 필요 없다.** 「연애 게임」을 낱말로 알지 않는다 — 청사진에 `raise` 고리가 있으면 관계 메뉴와 호감 표시를 깔고, `survive` 가 있으면 공포 HUD · 어둠을, `grow` 가 있으면 시계를 깐다.
  `request/genre.ts` 의 공포 · 퍼즐 · 몬스터 낱말은 고리 종류를 읽는 것으로 하나씩 바꿀 수 있다.
- **싼 모델의 몫은 작다.** 고리 하나에 칸 여섯 안팎, 고르는 값은 enum, 숫자는 기본값이 있다. 대사는 지금처럼 `build_blueprint_path` 의 단계 글로 따로 준다.
- **엔딩 여럿**은 `endings[]` 의 `when` 으로 — 빌더가 엔딩마다 정의하고 마지막 단계의 이벤트가 위에서부터 조건을 보아 부른다. 선택으로 갈리는 엔딩은 지금의 `choice` 단계가 `{choice}` 로 가리킨다.

**넣는 차례(승인되면).** ① 칸 · 읽기 · 걷기 검사 뼈대 + `collect`(지금의 줍기 고리를 그대로 쓴다) → ② `raise` + `endings[]` → ③ `survive` → ④ `deduce`(`mysteryCase.ts` 의 낱말 추정을 선언 읽기로) → ⑤ `grow` + `clock`.
걸음마다 셋째 묶음의 그 가족으로 작은 일 전/후를 재고, `genre-seed.json` 의 그 장르 한 판을 Terra 로 돌린다.

**위험.** 청사진이 길어진다(쓰는 글자 상한을 종류별 칸 수로 묶는다) · 엔딩이 여럿이면 «엔딩 하나»를 가정한 끝맺음 검사(`judge/storyFlowChecks` · `shipChecks`)를 같이 고쳐야 한다 ·
`grow` 는 밭 · 호수 같은 장소 종류와 그림이 세계마다 있어야 한다(없으면 `[art-gap]`) · `survive` 의 은신처는 칩셋에 숨을 가구가 있을 때만 보인다.

### 넓은 측정 r1 의 장르 게임과 고리 종류 (2026-11-12 — 저장본과 눈가림 판정을 읽기만 했다)

`~/z-project/assistant-fable-runs/r1-{mystery,romance,escape,horror}` (main `03a604e917`, Terra high). 농장 · 몬스터 판은 아직 없다 — 여섯이 다 들어오기 전에는 고리를 짓지 않는다.
네 판 모두 청사진이 `talk` · `find` · `choice` · `puzzle` 의 한 줄 사슬이다. **장르가 말하는 되풀이가 저장본에 없다**(명령 수를 셌다):

| 판 | 요청 | 청사진 | 저장본 | 눈가림 판정 |
|---|---|---|---|---|
| mystery | 범인을 찾는 추리 | talk · talk · find · find · talk · choice | `presentItem` 0 — 지목은 선택지, 단서는 스위치 다섯 | **막힘**(22분, 재미 3/10) — 최후의 지목이 열리지 않는다 |
| romance | 친구와 가까워지는 연애 | talk · talk · find · choice · talk · choice | `changeFriendship` 0 — 쌓이는 값이 없다. 서윤 셋 · 민지 둘이 저마다 다른 이벤트 | 엔딩 11분(3/10) — «화살표 따라 말 걸기», 같은 사람이 둘씩 한 줄에 겹쳐 선다 |
| escape | 단서를 찾아 탈출 | find · find · puzzle · find · find · find | 숫자 입력 1 · 사람 0 | 엔딩 6분(3/10) — 금고 번호가 책상 기록에 그대로 |
| horror | 쫓기며 탈출 | talk · find · puzzle · talk · choice · find · find | 추격자 0 · 타이머 0 · 게임 오버 0 | 아직 판정 없음 |

**`deduce` · `raise` 가 막았을 것과 못 막았을 것:**

- **mystery 의 막힘 — `deduce` 가 막는다.** 저장본의 「최후의 지목」은 페이지 일곱이다. 지목이 열리는 두 페이지는 단서 스위치 + 아이템 「사건 의뢰」 + «용의자 이야기 들음» 스위치 셋(다른 층이 얹은 조건)을 보는데,
  «남은 단서는 …» 글(앞 다섯 페이지)은 사슬의 단서 스위치 다섯만 안다 — 어느 조건이 빠져도 플레이어는 「남은 단서 1개는 서진의 해명」만 본다(어느 조건이 빠졌는지는 다시 플레이하지 않아 모른다).
  `deduce` 는 단서를 한 목록으로 받고 **한 빌더가** 적는 곳 · 지목의 관문 · «무엇이 남았나» 글을 같이 짓는다. 걷기 검사가 단서를 차례로 다 듣고 지목 선택지가 뜨는지 본다 — 열리지 않는 관문은 저장 전에 걸린다.
  **못 막는다**: 이름표와 대사가 어긋난 사람(미란 / 미라) · 모델이 따로 만든 의뢰(`create_quest`)가 끝나지 않는 것 · 보이지 않는 반짝임을 가리키는 힌트 · 전투 0.
- **romance — `raise` 가 반쯤 막는다.** 막는 것: 쌓이는 값이 생기고(`set_npc_affection` — 지금은 0), 고백이 그 값에 걸려 선택이 결과를 바꾸며, 되풀이가 **그 사람의 이벤트 하나**에 산다.
  **못 막는다**: 사슬의 단계마다 같은 사람을 새 이벤트로 세우는 것(「서윤의 제안」 · 「창가의 약속」 — 단계는 여전히 단계다. 사람 하나에 페이지를 더하는 일은 사슬 빌더의 몫) · 그 이벤트들이 한 칸 폭에 겹쳐 서는 자리 잡기 ·
  목표 글의 틀린 방향 · 쓸 데 없는 보상. 판정의 «필수 부품 전투 · 퍼즐 없음»도 못 막는다 — `raise` 는 전투도 퍼즐도 더하지 않는다(연애 게임에 그 부품을 요구할지는 판정 기준의 문제다).
- **escape — 둘 다 해당 없다.** 번호가 그대로 적힌 것은 `find`(「숫자 4826 을 발견한다」)가 `puzzle` 에 답을 넘기는 사슬의 모양이다. `collect` 가 답을 조각으로 나눠 흩어 두려면 칸 하나가 더 든다(모은 것이 **무엇을 드러내는가** — 지금 설계에는 없다. `collect` PR 에서 정한다). 6분 · 사람 0 · 전투 0 은 고리로 풀리지 않는다.
- **horror — `survive` 의 자리다**(판정 전). «쫓기며»가 청사진 어디에도 없고 저장본에 위협이 하나도 없다. 넣는 차례에서 `survive` 가 셋째인 것을 판정이 나오면 다시 본다.

**설계에 돌려줄 것 셋.** ① 고리의 목표가 다음 단계의 관문이면 «무엇이 남았나» 글도 같은 선언에서 나와야 한다(관문과 글이 다른 층에서 나오면 mystery 처럼 어긋난다). ② `raise` 를 넣을 때 같은 사람의 단계들이 그 사람의 이벤트 하나에 모이는지 사슬 빌더와 같이 본다 — 고리만 넣으면 겹친 사람은 그대로다.
③ 고리가 있어도 판정의 필수 부품(전투 · 퍼즐 · 인물 · 보상)은 채워지지 않는다 — 고리 종류마다 무엇이 그 부품을 대신하는지(연애의 «도전» = 호감 문턱 · 추리의 «퍼즐» = 지목)를 판정 기준과 맞춰야 재미 점수가 움직인다.

## 장르 기본값은 선언만 읽는다 (2026-12-01, 하네스 걷기 §10 6번 · AUDIT 4.6)

`genreDefaults.ts` 는 요청 글의 「게임」「연애」「전투」「용사」「소녀」 낱말(`GAME_SETUP_WORDS` · `ROMANCE_SETUP_WORDS` · `BATTLE_WORDS` · `SWORD_HERO_WORDS` · `HEROINE_WORDS`)을 읽지 않는다. 낱말 표는 지웠다.
`declare_turn` 에 `hero` 칸(주인공 성별 female·male · 나이 child·young·old)과 `genre` 칸(adventure · romance · horror · mystery · recall · warm · puzzle · monster, 모르는 값은 버린다)을 더했다.

| 기본값 | 예전 (낱말) | 지금 (선언) |
|---|---|---|
| 게임 시작인가 | 「게임」 낱말 또는 빈 프로젝트 | 빈 프로젝트의 첫 장소 또는 `scope:"wholeGame"` |
| 연애 기본값 | 연애 낱말 | `genre:"romance"` |
| 이야기 HUD · 이야기 ESC 메뉴를 건너뛰는 전투 | 전투 낱말 | `foes` · `boss` · `encounters` 또는 주제 battle · boss · fieldEnemy |
| 검사 주인공 그대로 | 용사 · 모험 낱말 | `genre:"adventure"`(주인공 모습을 선언하지 않았을 때) |
| 주인공 차림 | 소녀 · 여자 낱말이면 젊은 여성 | 선언의 `hero: {gender, age}` — female: child 소녀 · young 젊은 여성 · old 할머니, male: 소년 · 청년 남성 · 할아버지(`heroQuery`). 없으면 청년 남성. 현대 게임도 선언한 모습이 현대 기본 칩(남성)보다 먼저다 |

선언이 없는 턴은 기본값(scope edit)이라 빈 프로젝트가 아니면 아무것도 깔지 않는다. 시험 `test/aiV2GenreDefaultsDeclared.test.ts`.
