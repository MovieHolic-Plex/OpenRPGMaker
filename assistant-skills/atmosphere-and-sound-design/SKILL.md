---
name: atmosphere-and-sound-design
description: Use when designing map atmosphere, BGM, BGS ambience, SE, battle/boss music, original BGM, lighting, PostFX, time-of-day, weather, or screen tints in OPRN Studio. 맵 분위기·BGM·환경음(BGS)·효과음(SE)·전투곡/보스곡·원곡 합성·조명·시간대·날씨·색조(tint)·회상 전환을 연출할 때.
---

# 공간 분위기와 사운드 연출

**BGM · BGS(환경음) · SE · 조명/시간대 · 날씨/색조** 5겹을 한 감정에 맞춘다(`read_assistant_skill({id:"atmosphere-and-sound-design"})`).

## 1. 5겹 분위기 페어링 매트릭스

| 장면 / 감정 | ① BGM | ② BGS | ③ SE | ④ 조명 · 시간대 | ⑤ 날씨 · 색조 · 후처리 |
|---|---|---|---|---|---|
| **평온한 마을** | `"town"` 어쿠스틱 | 새소리·시냇물·무음 | `door`·`shop`·`footstep-grass` | `ambient:0`, `sunlight`(115°·45°) | `"none"`, `postFx:"ghibli-day"` |
| **해 질 녘 / 회상** | `"sad"`·원곡 피아노 | 풀벌레·잔바람 | 초침·기적·책장 | 긴 그림자 `sunlight`(262°·22°) | `"octopath-dusk"`, `mosaic`→`sepia` |
| **밤거리 / 긴장** | `"night"`·`"tense"`(호러 `"none"`) | 밤바람·네온·심장음 | `footstep-stone`·`key` | `ambient:0.7`, `#142040`, `multiply`, `#ffb060` | `fog(0.35)`·`"rainy-noir"` |
| **던전 / 폭풍** | `"dungeon"`, `map-battle` | 물방울·비바람(`ambient:true`) | `switch`·돌문·`explosion` | `ambient:0.82`, `vignette:0.55`, 횃불 `flicker` | `storm(0.75)`·`"dungeon-torch"` |
| **보스 / 절정** | `role:"boss"` (`"boss"`) | 불길·폭풍 저음 | `parallel` SE+`flash`+`shake`+`particles`, `bossCollapse` | `ambient:0.5`, `upsert_troop` `backdropLayers` | `"cataclysm-boss"`, `upsert_enemy` `bossSink` |
| **이별 / 엔딩** | `"sad"`·`"ending"`, `role:"ending"` | 빗소리·파도·역 소음 | 발걸음·문(`exitVia`) | 단일 따뜻한 광원, `zoom:2` | `rain(0.6)`·`"blossom-dawn"` |

## 2. 사운드 설계 규칙 (`game-scene-polish` 5절 일관)

1. **전맵 BGM:** `get_soundtrack({})` 후 모든 스토리 맵에 `set_map_properties({mapId,bgm:{mode:"custom",resourceId}})` 또는 `set_game_audio({role:"maps",mapIds,resourceId})` 지정(침묵은 `bgm:{mode:"none"}`, `scene-map-no-bgm` 0).
2. **설명 대조:** `recommend_bgm({scene,query})`·`get_audio_resource({kind:"music"|"sound",resourceId})` 확인(`set_audio_description`). `loopable:false` 는 `role:"victory"` 전용, 저질 MIDI·칩튠 배제.
3. **전투·보스 분리 (`audio-battle-bgm-uniform`·`audio-boss-uses-default`):** 지역별 `set_game_audio({role:"map-battle",mapIds,resourceId})`, 보스전 `set_game_audio({role:"boss",troopIds,resourceId})`. 마을 곡 대체 금지 — `store_find_music({scene:"battle"|"boss",query,mood})`→`store_install` 또는 `generate_original_bgm`.
4. **무음 충격·문 금지:** 폭발·충돌은 `parallel` 에 `{kind:"music",action:"se",resourceId}`+`flash`+`shake`+`particles`, `doorOpen`/`doorClose`·`exitVia`/`enterVia` 에 문 SE 동반.
5. **SE 돌려막기 금지 (`audio-se-overused`·`audio-battle-se-empty`):** 한 SE 를 4종 이상 행동에 10회 넘게 쓰지 않는다. 오해성 이름 대신 `list_resources({kind:"se",query})`·`get_audio_resource` 로 고르고, 빈 전투 SE 는 `set_game_audio({role:"sfx-style",style:"retro"|"modern"})` 또는 `store_find_sound`→`store_install`→`set_game_audio({role:"se",cue,resourceId})` 로 채움.
6. **BGS·추격:** `store_find_sound({ambient:true,query})`→`store_install`→`set_game_audio({role:"bgs",mapIds,resourceId})`. 추격 호러(`make_chase_scene`)는 `footsteps` 부각용 무음·낮은 BGS 유지(추격자 있을 때만 `role:"chase"`).
7. **원곡·SE 합성:** 후보 없으면 `generate_original_bgm`(`score.loop:true`, 4/4, `tempo` 40~160, `bars` 4~32, `piano`·`bell`·`strings`·`bass`·`flute`·`pluck`·`drum` ≤5트랙) 또는 `get_music_composer`·`compose_music`·`get_music_score`·`generate_original_se` 합성 후 즉시 연결.

## 3. 조명 · 시간대 · 날씨 · 색조 위생

1. **조명(`set_scene_mood`·`set_lighting_volume`·`setLighting`):** 밤은 `ambient`(0.65~0.85)+`#142040`~`#263a70`+`sources`(`#ffb060`, `flicker:true`, `when:{switchId}`). **흰 눈·밝은 바닥 밤**은 `blend:"multiply"`, `setLighting` 밤 연결 맵은 `set_lighting_volume({mapId,inherit:true})`.
2. **시간대(`configure_time_system`):** `{enabled:true,restMenu:{enabled:true,allowOnMaps:"safe"}}` 로 ESC 「쉬기」(`morning`·`noon`·`evening`·`midnight`) 개방(`configure_field_menu` 에 `rest` 추가, 해제는 `enabled:false`).
3. **`fadeOut` 검정 보호 (`scene-tint-clears-fade`):** `fadeOut` 뒤 `fadeIn` 전 `tint`(예: `"neutral"`)는 검정을 덮어 인물·맵을 노출한다. **새 장면 `fadeIn` 뒤**에 바꾸거나 덮인 동안 `value:"0,0,0,1"` 유지, 검은 화면 `transfer` 는 `fade:"none"`.
4. **지속 효과 해제 (`read_directing_guide`):** `setWeather`/`weather`·`tint`·`distort`·`look`·`bgs` 는 컷신 뒤에도 남는다. 끝에 `weather:{weather:"none"}`·`tint:{color:"neutral",durationMs:600}`·`distort:{effect:"clear"}`·`look:{target,reset:true}` 복원, 실내 맵은 `set_game_audio({role:"bgs",mapIds:[실내맵],resourceId:""})`. `mosaic` 은 대사 전 `clear`, 대사 중 `letterbox` 금지(`scene-letterbox-dialogue`).
5. **HD-2D 4겹 활성화 & 다중 밴드·이식 타일셋(`grafts`) 야외 빛:** 고급 JRPG 톤에서는 전 맵을 `postFx:none`·`atmosphereEffects:[]`·빈 광원으로 방치하지 말고 `uiLook`(예: `"gilded"`) + `postFx`(`ghibli-day`/`hd2d-warm`/`dawn-mist`, `preserveEmissive:true`, `spriteRimLight:true`, `waterReflections:true`) + `atmosphereEffects`(꽃잎·햇살·먼지·반딧불·낙엽) + `defaultLighting.sources`(가로등·촛불·화로·모닥불) 4겹을 조합한다. 다중 밴드·이식 타일셋(`*__grafts_*`) 맵에서도 `SunlightLayer` 는 타일 프레임 단위로 안전 조회하지만, 야외 HD-2D 깊이감은 `postFx.godRays` + `cloudShadows` 조합을 기본으로 두고 `map.sunlight` 는 실제 건물 그림자 방향이 필요한 야외 맵에만 선별 적용한다.

## 4. 검증된 도구 호출 레시피

### 레시피 A — 설원 밤 성채 (`multiply` 조명 + BGS + 전투·보스 분리)
```ts
get_soundtrack({}); recommend_bgm({scene:"dungeon",query:"설원 성채"})
store_find_sound({ambient:true,query:"눈보라"}); store_install({slug:"<slug>",assetIds:["<id>"]})
set_game_audio({role:"maps",mapIds:["map_keep"],resourceId:"<keep_bgm>"})
set_game_audio({role:"bgs",mapIds:["map_keep"],resourceId:"<wind_bgs>"})
set_game_audio({role:"map-battle",mapIds:["map_keep"],resourceId:"<snow_battle>"})
set_game_audio({role:"boss",troopIds:["troop_frost_lord"],resourceId:"<boss_bgm>"})
set_scene_mood({mapId:"map_keep",applyMode:"map",weather:{kind:"snow",intensity:0.75,transitionMs:400},
  lighting:{ambient:0.82,color:"#24386b",blend:"multiply",vignette:0.45,sources:[
    {id:"lamp",at:{kind:"player"},radius:3.5,color:"#ffd29a"},{id:"fire",at:{x:12,y:8},radius:4,color:"#ff9944",flicker:true}
  ]},postFx:{preset:"arctic-blizzard",preserveEmissive:true}})
```

### 레시피 B — 원곡 합성 + 모자이크·비 회상 컷신과 복원
```ts
generate_original_bgm({name:"처마 오르골",brief:"비 오는 회상용 D단조 오르골 루프.",
  score:{tempo:76,bars:4,loop:true,tracks:[{instrument:"bell",gain:0.42,pan:-0.15,notes:[{pitch:74,beat:0,duration:2,velocity:0.75},{pitch:81,beat:2,duration:2,velocity:0.8},{pitch:77,beat:4,duration:2,velocity:0.74},{pitch:76,beat:6,duration:2,velocity:0.72},{pitch:74,beat:8,duration:2,velocity:0.76},{pitch:79,beat:10,duration:2,velocity:0.78},{pitch:77,beat:12,duration:2,velocity:0.74},{pitch:76,beat:14,duration:2,velocity:0.7}]}]}})
script_cutscene({mapId:"map_station",eventId:"ev_memory",trigger:"auto",once:true,skippable:true,beats:[
  {kind:"distort",effect:"mosaic",amount:12,durationMs:450,wait:true},{kind:"tint",color:"sepia",durationMs:0},{kind:"weather",weather:"rain",intensity:0.6,durationMs:400},
  {kind:"music",action:"bgm",resourceId:"<bgm>",loop:true},{kind:"distort",effect:"clear",durationMs:450,wait:true},
  {kind:"say",speaker:"지후",to:"player",text:"처마 밑에서 비 기다리던 거 기억나?"},
  {kind:"parallel",beats:[{kind:"music",action:"se",resourceId:"<se>"},{kind:"flash",color:"white",durationMs:180},{kind:"shake",intensity:3,axis:"vertical",durationMs:400},{kind:"particles",preset:"splash",target:"player",durationMs:600}]},
  {kind:"tint",color:"neutral",durationMs:400},{kind:"weather",weather:"none",durationMs:300},{kind:"music",action:"stop"}
]})
```

## 5. 하지 말 것

- `mapIds` 에 타일셋·이벤트 id 입력, `resourceId` 에 `bgm:`·`se:` 접두사 금지.
- 없는 추격자·엔딩을 음악 때문에 만들거나 추격곡을 `battle-default` 에 걸기 금지.
- `fadeOut` 뒤 `fadeIn` 전 `tint` 호출(`scene-tint-clears-fade`), 대사 중 `mosaic`·`letterbox` 금지(`scene-letterbox-dialogue`).
- `autoInstall:false` 시 `store_install` 금지, `generate_original_bgm` 미연결·청취 거짓 보고 금지.

## 6. 완료 전 확인

1. `get_soundtrack({})`: 스토리 맵 BGM(`custom`/`none`)·지역별 `battleBgm` 확인.
2. `run_lint({})`: `scene-map-no-bgm`·`audio-battle-bgm-uniform`·`audio-boss-uses-default`·`audio-se-overused`·`audio-battle-se-empty`·`audio-unplayable`·`scene-tint-clears-fade`·`scene-letterbox-dialogue` **0건**.
3. 밤·설원 `sources`·`blend:"multiply"`·`inherit:true`·실내 `bgs` 해제 및 컷신 끝 `weather:"none"`·`tint:"neutral"`·`distort:"clear"`·`look:{reset:true}` 확인.
