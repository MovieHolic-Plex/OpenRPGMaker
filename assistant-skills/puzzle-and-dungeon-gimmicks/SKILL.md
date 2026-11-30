---
name: puzzle-and-dungeon-gimmicks
description: Use when authoring or fixing puzzles, dungeon gimmicks, lever/bridge/portcullis gates, locked doors, Sokoban blocks, ice slides, timed escapes, HM field obstacles, tile-change effects, or hazard traps in OPRN Studio. 퍼즐·던전 기믹·레버/다리/쇠창살 관문·잠긴 문과 열쇠·바위 밀기·얼음 미끄럼·자물쇠·제한 시간 탈출·필드 기술 장애물·타일 변화 인과·생존/사망 함정 제작 시.
---

# 퍼즐 및 던전 기믹 (`puzzle-and-dungeon-gimmicks`)

퍼즐·던전 장치·관문·시간 탈출·위험 함정 지침(`read_assistant_skill({id:"puzzle-and-dungeon-gimmicks"})`).

## 1. 핵심 퍼즐 루프

1. **단서**: 같은 방·직전 동선에 추론 근거 배치(`place_examine_hotspots` `readable:true`, `author_map_puzzle` `hintText`, 방 안 촛대·책 수). 무힌트 찍기·선택지 정답 노출 금지.
2. **피드백**: 조작마다 SE(`playAudio`/`music` `se`) + 2상태 그래픽·`changeTile` + `particles`·`shake`. 오답은 경보·역류 후 초기화.
3. **해제 연출**: `changeTile` 개방 + `flash`·`particles`·`shake` + `solveSwitchId`. 먼 문은 `script_cutscene` `camera`(`mode:"pan"`, `easing:"easeOut"`, `wait:true` → `"return"`) 확인.
4. **소프트락 방지**: 바위 밀기·타일 반전·판자 다리는 **리셋** 필수, 레버·열쇠·비전서는 해제 전 입구에서 닿는 곳에 배치.

## 2. 정본 도구 분기

- **퍼즐 방 20종 (`list_puzzle_presets` → `author_map_puzzle`)**: **품질 16종**(`lever_secret_passage`·`brazier_ignition_order`·`statue_pressure_plates`·`ice_conveyor_slide` 등+호환 4종)은 **빈 20×15 창**(`atlas_biome_interior`)을 짓는다. 없으면 `create_map`+`create_transfer_pair` 연결(`hintText`·`messages`·`failPenalty`·`gateEventId`·`solveSwitchId`·`reward`).
- **소형 퍼즐·밀기 (`compile_puzzle` · `configure_object_behavior`)**: `kind`=`"switch-sequence"`(`nodes`·`order`·`reset:true`)|`"password"`(1~6자리 숫자=`inputNumber`)|`"item-gate"`(`requiredItemId`·`blocking:true`)|`"push-switches"`(`plates`·`all:true`). 밀기는 `configure_object_behavior`(`kind:"pushable"`, 은신 `"hiding"`).
- **던전 장치 (`author_dungeon`)**: `floors`·`direction`(`"down"|"up"`), `gimmick`(`"lever"`|`"bridge"`|`"teleporter"`|`"minecart"`|`"iceslide"`|`"sandpit"`|`"none"`, `floorGimmicks`), `gateStyle`(`"portcullis"`|`"bars"`|`"rock"`). 버들항은 `gimmick`/`puzzle:"lever"`(`entrance`·`link_world_entrance`).
- **문·열쇠·수문장 (`lock_door` · `create_time_gate` · `place_chest` · `place_battle_blocker`)**: `lock_door`(`unlockWhen`:`{switchId}`|`{storyFlagId}`|`{variableId,op,value}`|`{timePhase}`|`{itemId}`, OR=`unlockWhenAny`). 시대문 `create_time_gate`(`effect`:`"flash"`|`"swirl"`|`"pillar"`|`"warp"`|`"quake"`, `lockSide`). 열쇠 `place_chest`, 수문장 `place_battle_blocker`.
- **필드 장애물 (`place_field_obstacle`)**: `kind`=`"rock"`|`"tree"`|`"water"`|`"waterfall"`|`"dark"`|`"gap"`. `rock`·`tree` 는 `fullWidth:true`·`span` 으로 우회(`data.bypass:true`) 차단+`giverX`·`giverY` 비전서 선배치(`requiresBadge`·`openEffect`). 틈 도약 `"gap"`(`requiresActorId`·`requiresSkillId`).
- **시간 탈출 (`make_timed_escape`)**: `timer1`·`timer2`, `area`+`from`+`bands` 또는 `steps`, `warnSeconds`+`warnTiles`, `collapsedAutotile`, `collapseRestOnSuccess`(실패 시 `checkpoint`).
- **타일 인과 (`tile_change_effect`)**: `targetMapId` 1~4층 변경(`changes`, `trigger`, `doneSwitchId`, 명령 추출 `emitOnly:true`+`patch_event_page`).
- **`interactive-props` (`list_interactive_props` → `place_interactive_props` / `place_search_containers` / `author_interactive_prop`)**: `"toggle"` 책장 `switchId`, `"break"` 항아리 `loot`, `"loopAfterOpen"` 화로(`zone`·`mount:"wall"|"doorway"`).

## 3. 생존·사망 함정 (`read_directing_guide` · `hazard-*`)

정지 프레임에서도 **위험 원천과 생존/사망이 구분**되어야 한다(`build_scene_setting` `theme:"volcano"|"lava_bridge"|"poison_swamp"|"ruins_shrine"`).

- **사망 분기**: 위험 `tint`+독기 `weather:{weather:"fog",intensity:0.8}`(`authoring:hazard-no-fog`)+2곳 `particles`(`"fire"`/`"smoke"`, `1500`ms+ — `hazard-no-particles`·`hazard-weak-particles`)+`shake`+SE `parallel`(다리 붕괴 `layer:"upper"` `changeTile` — `hazard-collapse-missing-tile-change`) → 비명 `say` → `look:{target:"player",pose:"fallen"}` → `gameOver`(`hazard-missing-gameover`).
- **생존 분기**: 제자리 대사·조기 해제는 `authoring:hazard-survival-static` 감점. 위험 `tint`·`weather:"fog"`·위험 입자(2곳, `4500`ms)·방어 입자(`"sparkle"`·`"magic"` `target:"player"`, `4500`ms) **유지 중** 버팀 `say` → 단독 `moveActor:{target:"player",moves:[3~5걸음],wait:true}`(`data.survivalWalk.moves` / `moveEvent` `"@player"`)로 **건넌 뒤** `tint` `"neutral"`·`weather` `"none"` 해제.

## 4. 실전 레시피

### A — 20×15 퍼즐 방 + 보스문 잠금 + 탈출 복도
```js
create_map({id:"m_puz",name:"시험방",width:20,height:15,tilesetId:"atlas_biome_interior"})
create_transfer_pair({a:{mapId:"m_hall",x:14,y:4},b:{mapId:"m_puz",x:10,y:14}})
author_map_puzzle({mapId:"m_puz",presetId:"brazier_ignition_order",solveSwitchId:"sw_seal",reward:{itemId:"item_crest",itemName:"문장",gold:250}})
lock_door({mapId:"m_hall",x:10,y:1,unlockWhen:{switchId:"sw_seal"},lockedText:"봉인을 먼저 풀어야 열린다."})
make_timed_escape({mapId:"m_lake",escapeId:"ice",seconds:45,start:{x:9,y:24,width:4,height:1},exit:{x:9,y:3,width:4,height:1},checkpoint:{x:10,y:26,direction:"up"},area:{x:5,y:4,width:12,height:20},from:"south",bands:5,warnSeconds:2,warnTiles:[142,143],collapseRestOnSuccess:true,successSwitchId:"sw_ok"})
```

### B — 비밀 책장 + 타일 개방 + 숫자 금고
```js
place_examine_hotspots({mapId:"m_study",hotspots:[{at:{x:5,y:4},name:"비망록",readable:true,lines:["초 넷, 해골 둘, 고서 일곱."]}]})
place_interactive_props({mapId:"m_study",props:[{x:8,y:3,propId:"beodeul-bookshelf",switchId:"sw_rack",message:"책장이 밀렸다!"}]})
tile_change_effect({targetMapId:"m_study",changes:[{layer:"lower",rect:{x:9,y:3,w:1,h:2},tile:24}],trigger:{mapId:"m_study",x:9,y:5,name:"당김쇠",requires:{switchId:"sw_rack"},lockedText:"막혀 있다.",text:"개방!"}})
compile_puzzle({mapId:"m_study",puzzleId:"safe",kind:"password",at:{x:12,y:4},answer:"427",prompt:"번호",onSolve:{setSwitch:"sw_safe",giveItems:["item_key"],message:"열쇠 획득!"}})
```

## 5. 하지 말 것

- **무힌트 암호·선택지 정답 금지**: 단서 없는 암호 금지, `choices` 에 정답 숫자를 적어 `inputNumber` 를 깨지 않는다.
- **무반응 스위치 금지**: SE·2상태 그래픽·`changeTile`·카메라 확인 없이 대사만 띄우지 않는다.
- **미등록 플래그 금지**: `upsert_event`·`patch_event_page` 새 플래그는 `manage_flag_slot({action:"add",kind:"switch"|"variable",id,name})` 선등록(`reference-validation`).
- **끼임·문 너머 레버·우회 금지**: `configure_object_behavior({kind:"pushable"})` 리셋 누락, 문 너머 레버(`lever-unreachable`), 우회로(`gate-opens-nothing`, `data.bypass:true`) 금지.
- **중복 스탬프·오타 키 금지**: `place_interactive_props` 칸에 `stamp_object` 중복 금지. `changeTile` 은 `{kind:"changeTile",mapId,layer:"lower"|"lower2"|"upper"|"upper2",x,y,tile}` 만 허용(`tileId` 금지).

## 6. 완료 전 확인

1. **`check_reachability`**: `from` 에서 해제 전 **단서·레버·열쇠/비전서**(`targets`), 해제 후 **출구·보스방** 도달 및 `data.bypass:false` 확인.
2. **`run_lint` (`lint_world`)**: `reference-validation`·`event-unreachable`·`playerTouch-impassable`·`event-page-shadowed`·`event-selfswitch-gate-unwritten`·`duplicate-event`·`ground-support`·`authoring:hazard-*`·`scene-transfer-*` 0건.
3. **시각·풀이 (`show_map_region` · `run_scene_test`)**: 벽걸이(`mount:"wall"`)·문 앞뒤 여유 칸 확인, `author_map_puzzle` `data.solvability.solvable:true`·`data.playtest` 및 `run_scene_test` 검증.
