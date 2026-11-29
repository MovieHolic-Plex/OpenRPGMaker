---
name: horror-and-chase-directing
description: Use for horror games, chase scenes, stealth/hiding, flashlight lighting, eerie audio, omen props, clues, traps, or horror endings. 공포 게임·추격전·은신·손전등·전조 기믹·단서 조사·트랩·탈출 엔딩 지침.
---

# 공포·추격 연출 지침 (`horror-and-chase-directing`)

**빛·정적(전조) → 단서·불안 → 공정한 추격·은신 → 탈출 분기**의 4단 호흡으로 설계한다(`read_assistant_skill({id:"horror-and-chase-directing"})`, 연계: `interactive-props`·`game-scene-polish`).

## 1. 긴장감 완급 — 어둠만 까는 공포 금지

1. **조명·손전등 (`set_scene_mood`, `set_lighting_volume`)**
   - 무광원 암전(`0.95`)·밝은 추격(`0.28`) 금지. 추격 `ambient:0.65~0.85`(`"#1a1020"`, `vignette:0.5`), 조사 방 `0.40~0.55`(`"#2a2438"`) + 광원 배치(밝은 바닥 밤은 `blend:"multiply"`).
   - `set_scene_mood`: `combo:"flashlight-horror"` 또는 `postFx`(`"gothic-horror"|"dungeon-torch"`, `horrorReactive:true`, `wallOcclusion:true`) + `weather`(`fog`·`rain`·`storm`).
   - `sources`: 손전등(`at:{kind:"player"}`, `radius`, `cone:{degrees:20~180}`, `edge:"hard"`), 벽등(`at:{x,y}|{eventId}`, `flicker:true`), 조건 광원(`when:{switchId}`, `applyMode:"map"`·스위치 선등록). 밤 승계 `set_lighting_volume({mapId,inherit:true})`, 구간 암전 `applyMode:"event"`+`area`.

2. **환경음·공포 SE (`generate_original_se`, `generate_original_bgm`, `set_map_properties`)**
   - 내장 공포 합성 9종(`scream`·`heartbeat`·`creak`·`drip`·`drone`·`whisper`·`bang`·`footsteps`·`step`) 또는 `generate_original_se`·`generate_original_bgm`(`score.loop:true`, `get_soundtrack`) WAV를 맵 `bgm`·컷신 `music`(`bgm`·`se`·`bgs`·`fade`·`stop`)에 연결(정적 `bgm:{mode:"none"}`).
   - `make_chase_scene`: 위치음 `footsteps`(`horror-chase`는 `step` 자동, 무음 유령 `{off:true}`), 은신음 `hidingSound:{heartbeat:true}`.

3. **시야 밖 전조 (`list_interactive_props` → `place_interactive_props`)**
   - `list_interactive_props({genre:"horror"})` 5프레임 기믹 선배치: 점멸(`horror-worklamp-flicker`·`horror-gothic-lamp`·`horror-gothic-chandelier`), 놀람(`horror-standing-mirror`·`horror-mansion-portrait`·`horror-clinic-wheelchair`), 비밀문·제단(`horror-tomb-slab`·`beodeul-bookshelf`+`switchId`, `horror-crypt-altar`).
   - `zone`(`indoor`·`outdoor`)·`mount`(`wall` 북벽 윗줄, `doorway` 앞뒤 1칸 비움) 엄수, 없는 소품은 `author_interactive_prop`(`motionRecipe:"horror-flicker"|"rattle-scare"`).

## 2. 공정하고 무서운 추격전

1. **추격자 AI (`make_chase_scene`, `set_field_detection`, `configure_npc_patrol`)**
   - `chaser.speed`(`1~8`, 기본 `6`≈115ms/칸; 주인공 160ms 대비 `3`≈182ms·`4`≈145ms, 빠르면 12칸마다 숨 고름), 유령 `blendMode:"add"`, `emotes:"none"`.
   - 방 너머 `pursuit`: 필수 `scope`(`"map"|"connected"`)·`doorDelayMs`·`searchMs`·`onLost`(`"wait"|"return"`), 선택 `tracking`(`"lastSeen"|"persistent"`)·`lostSwitchId`·`followSwitchId`. `activateSwitch` 추격자는 순찰 없으면 기본 `persistent`라 시야 추격은 `patrol`(`mode:"auto"` 또는 `waypoints`+`pauseBeats`+`lookAround`) 병행(수정: 같은 `id` 재호출·`configure_npc_patrol`).
   - `set_field_detection`: `brain`(`smart`·`beast`·`knight`·`ghost`·`classic`)·시야 등불 `visionLight`(`set_scene_mood` 후 호출). 접촉(`killOnTouch`/`caughtPenalty`/`onTouch`) 택일.

2. **소음 유인 · 은신 · 안전 동선 (`configure_object_behavior`, `place_trap`, `place_savepoint`)**
   - **소음 유인**: 추격자(`classic` 제외)는 발소리(걷기 3·달리기 8칸)·물체 소음(스위치 8칸, `configure_object_behavior` `kind:"pushable"` 6칸, SE 5칸)으로 유인된다(`pushable`은 빈 바닥 `graphic`·막힌 타일 제거, 감시 수납 `place_search_containers` `ownerId`).
   - **은신처**: `role:"hide"`(`beodeul-wardrobe`·`door-push-confessional`·`modern-lockers`·`modern-phone-booth`)·가구 좌표를 `hidingSpots:[{x,y,mapId?}]` 또는 `configure_object_behavior` `kind:"hiding"` 연결.
   - **안전 동선**: ≥2칸 복도·우회 고리(`create_transfer_pair`), **1칸 막다른 길 즉사 금지.** `place_trap`·`make_horror_loop`는 `respawnCheckpoint:true` 필수, `safeZone`(`place_savepoint` `mode:"both"|"checkpoint"`) <30%, 스폰(`set_start_position`)·체크포인트는 시야/6걸음 밖·벽 너머.

## 3. 단서 조사 → 반전/추격 → 엔딩 루프

- **조사 (`place_examine_hotspots`, `make_gallery_room`)**: 방당 3~8개 핫스팟(원큐 `make_gallery_room`), 일지·편지는 `readable:true`, 가구 위는 `on:"물건 이름"`.
- **퍼즐·점화 (`compile_puzzle`, `make_horror_loop`, `script_cutscene`)**: `kind:"password"|"item-gate"|"switch-sequence"|"push-switches"`. 숫자 1~6자리 `answer`는 자동 `inputNumber`, 막는 문은 `item-gate`+`blocking:true`+`requiredItemId`(`upsert_item` 선등록), 발판은 `push-switches`+`all:true`. `onSolve.setSwitch`로 `activateSwitch` 추격을 점화한다(복수 단서 반전은 `script_cutscene` `trigger:"auto"`, `once:true`, `requiresSwitches`).
- **엔딩 (`define_ending`, `script_cutscene_preset`, `list_endings`)**: `define_ending`(`tone:"dark"|"warm"`) 후 `triggerEnding`, `script_cutscene` `ending` 비트, 또는 `script_cutscene_preset`(`"ending_fade"`)로 실행 연결.

## 4. 실전 도구 호출 레시피

### 레시피 1: 손전등 탐색 + 전조 기믹 + 숫자 금고 추격 점화
```ts
upsert_item({item:{id:"k1",name:"열쇠",type:"normalGoods",occasion:"never",price:0,pocket:"key"}})
set_scene_mood({mapId:"w1",combo:"flashlight-horror",weather:{kind:"fog",intensity:0.35}})
place_interactive_props({mapId:"w1",props:[{x:8,y:3,propId:"horror-worklamp-flicker"},{x:5,y:4,propId:"modern-lockers",toggleable:true}]})
place_examine_hotspots({mapId:"w1",hotspots:[{on:"책상",name:"일지",readable:true,lines:["4월 27일, 열쇠는 금고에."]}]})
compile_puzzle({mapId:"w1",puzzleId:"safe",kind:"password",at:{x:14,y:4},name:"금고",answer:"0427",onSolve:{setSwitch:"sw_c",giveItems:["k1"],message:"발소리가 다가온다!"}})
make_chase_scene({mapId:"w1",activateSwitch:"sw_c",chaser:{at:{x:19,y:9},graphic:{query:"monster"},speed:5,sightRange:7},hidingSpots:[{x:5,y:4}],killOnTouch:true,emotes:"none",checkpointOnEntry:true})
```

### 레시피 2: 다중 방 추격 + 가구 소음 유인 + 탈출 엔딩
```ts
configure_object_behavior({mapId:"h1",eventId:"ev_cart",kind:"pushable"})
make_chase_scene({mapId:"h1",id:"ev_g",chaser:{at:{x:14,y:8},graphic:{query:"ghost"},speed:5,sightRange:6,blendMode:"add"},patrol:{waypoints:[{x:14,y:14},{x:6,y:14}],pauseBeats:2,lookAround:true},pursuit:{scope:"connected",doorDelayMs:1500,searchMs:4500,onLost:"return"},hidingSpots:[{x:4,y:3,mapId:"h2"}],safeZone:{x:1,y:1,w:3,h:3},footsteps:{off:true},killOnTouch:true,emotes:"none"})
set_field_detection({mapIds:["h1"],eventIds:["ev_g"],brain:"smart",visionLight:{color:"#9ec5ff",intensity:0.8}})
script_cutscene_preset({mapId:"h1",preset:"ending_fade",x:10,y:18,trigger:"auto",requiresSwitches:["sw_c"],endingId:"end_1",endingName:"생환",speaker:"나",lines:["새벽 안개 속으로 빠져나왔다."]})
```

## 5. 하지 말 것

- 무광원 암전, `set_field_detection` `visionLight` 뒤 `set_scene_mood` 덮어쓰기 금지.
- 대사·`activateSwitch:false` 가짜 은신 금지, `lostSwitchId`·`followSwitchId`에 `activateSwitch` 재사용 금지.
- 1칸 막다른 길 즉사·무체크포인트 `place_trap` 금지, 추격자 시야/6걸음 내 스폰 금지, `safeZone` 30% 이상 금지.
- 암호 선택지 노출 금지, 맨바닥 `password`·핫스팟·은신처 금지, `propId` 칸 `stamp_object` 중복 금지.
- `script_cutscene` 호흡 비트(`wait`≥100ms·`camera`≥200ms·`tint`·`flash`) 없는 연속 `say` 금지, `define_ending` 후 호출 누락 금지.

## 6. 완료 전 확인

- [ ] `run_lint`: `authoring:*`(`persistent-id`·`object-graphic`·`object-floor`·`object-contract`·`object-commands`·`shared-object-graphic`·`interior-door`·`interior-plan`) 및 `scene-*`(`puzzle-single-state`·`npc-vanish`·`transfer-off-door`·`transfer-pair`·`map-no-bgm`) 0건.
- [ ] `check_reachability`: `from`→핫스팟·퍼즐·은신처 인접 칸·안전 구역·출구(`targets`) 도달 가능.
- [ ] `get_map_region` & `show_map_region`: 복도 폭(≥2칸·우회로), `mount:"wall"` 북벽 부착, 스폰 차폐 확인.
- [ ] `list_endings` & `get_soundtrack`: 엔딩 호출 연결 및 맵별 BGM·정적(`bgm.mode:"none"`) 확인.
