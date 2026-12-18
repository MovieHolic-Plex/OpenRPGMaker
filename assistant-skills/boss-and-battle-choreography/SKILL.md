---
name: boss-and-battle-choreography
description: Use when authoring or tuning boss fights, battle pages, phases, telegraphed attacks, weaknesses, battle backdrops, boss BGM, combo techs, choreographies, pixel FX, or battle balance. 보스전·페이즈·전조 강공격·약점·배경·보스곡·합체기·안무·밸런스 지침.
---

# 보스전과 전투 연출

체력 돼지 보스·미발동 페이즈·배경 불일치·손대중 스탯(1턴 전멸·4타 순삭) 방지(`read_assistant_skill({id:"boss-and-battle-choreography"})`).

## 1. 기억에 남는 보스 설계 (체력 돼지 금지)

1. **페이즈·전투 페이지·손님**
   - `author_boss_phases({troopId,enemyId?,phases})`: `atHpPercent`(**내림차순 필수** `65`→`30`)마다 `message`·`animationId`·`enrageStateId`·`healPercent`·`summonEnemyId`(`upsert_troop.members` `hidden:true` 선행)·`switchId`(2페이즈 조건) 생성.
   - 정밀 조건: `upsert_troop_battle_page({troopId,page:{id,span:"battle"|"turn"|"moment",runOnce?,conditions,commands}})`(삭제 `delete_troop_battle_page`). 전투 `kind`: `turn{start,interval}` | `onRound{round}` | `everyRound{start?,interval?}` | `enemyHp{enemyId,minPercent,maxPercent}` | `enemyHpBelow{enemyId?,percent}` | `actorHp{actorId,minPercent,maxPercent}` | `enemyTurn{enemyId,turn}` | `actorTurn{actorId,turn}` | `actorCommand{actorId,commandId,skillId?}` | `enemyState{enemyId?,stateId,present?}` | `enemiesAlive{enemyId?,atMost}`. 1회 `span:"battle"` · 주기 `span:"turn"` · 적 이동 `m2Command` `"m2-218-move-enemy"` `{target,x,y,durationMs}`.
   - 전투 한정 조력자: `add_battle_guest({troopId,actorId,atEnemyHpPercent?,atRound?,requireSwitchId?,tactic:"attackAll"|"healFirst"|"conserveMp",message?})`.
2. **전조 → 강공격·차단**: 무예고 즉사기 대신 `upsert_skill` `chargeTurns`(1~3, `power` ×1.6~1.8) + `chargeBreak:{damage?,elementIds?,stateIds?,message?,stagger?:true}` 사용(하나 충족 시 취소+기절).
3. **약점·다부위·상태 공략**: `upsert_enemy` `elementRates`(`A`~`E`)·`damageTypeRates`(`{physical,magic,elements}`)·`reactions`(`physical|magic|onDeath|<속성id>`), 다부위 `upsert_troop.members` `{enemyId,x,y,partOf:0,partTag:"core"}`+본체 `requiresPart:"core"`, 상태 추격 `exploitStates:{stateIds,bonusPercent,consume?}`.

## 2. 전투 화면과 청각 연출

1. **배경·공기**: 맵과 어긋나는 곳은 `generate_battle_backdrop({troopId,mapId?,target:"troop",note?})` 생성(`battleBackdrop:"field"` 미표시; 바이옴은 `previewBackgroundResourceId`·`set_map_properties.battleBackground`). 공기는 `upsert_troop.backdropLayers`(최대 4겹, `preset`: `fog|clouds|mist|rain|snow|embers|stars|lightRays|glow|night|smoke`, `blendMode`: `normal|add|screen|multiply`, `front:true` 는 `opacity`≤50).
2. **격파·오라**: `upsert_enemy.collapseEffect` **보스 `"bossSink"`**·**잡몹 `"pixelBreak"`/`"flash"`**·**소환수 `"instant"`**(기본 `"dissolve"`); 결투 `walkChip`+`duel`, 승리 띠 `victoryBanner`. `upsert_state` 신규 상태: `clearOnBattleEnd:true`+`battleAura`(`berserk-pulse|shield-shimmer|burn-ember|paralyze-spark|freeze-grey|dark-fog|poison-bubble|regen-sparkle|sleep-zzz|silence-mute|confuse-stars|charm-heart|wet-drip|petrify-still|none`).
3. **BGM·SE**: `recommend_bgm({scene:"boss",query})`(`store_find_music`→`store_install`) 후 `set_game_audio({role:"boss",troopIds,resourceId})` 연결(지역 전투 `role:"map-battle",mapIds`; SE `role:"se",cue:"bossCollapse"|"damage"|"critical"` 또는 `role:"sfx-style",style:"retro"|"modern"`, `store_find_sound`).
4. **합체기·안무·픽셀 효과**: `read_retro_skill_guide({})` 열람, 새 스킬 `retroChoreographyId` 는 `list_retro_choreographies` 조회. 전용 안무(`chor_*`): `list_fx_sheets`→`duplicate_choreography`/`upsert_choreography`(`screen:{shake,flash,dim,cutIn}`)→`preview_choreography`. 코드 효과: `list_pixel_fx`→`preview_pixel_fx`→`attach_pixel_fx`(`loop:false`), 빛·불 `upsert_battle_animation` `blendMode:"add"`(어둠 `"multiply"`). 합체기: `list_combo_techs({})` 후 `upsert_combo_tech`(`combinedStats:true` 3인 `power` 40~70, 4인 30~55).

## 3. 밸런스 검증 루프 (손대중 금지)

1. **안전망 (`bossThreatScaling`·`troopBalanceCheck`)**: `upsert_enemy` `role:"boss"` 는 생략 스탯만 시작 파티 Lv1 하한을 채우고, 3판 모의전이 손실 `<10%`·레벨 여유(+4/+9) 전멸(`0%`)을 경고한다. 중후반 보스는 대면 파티로 맞추고 몬스터 파티(`battleParty:"monsters"`)는 적 `level` 로 조절.
2. **역산→시뮬**: `get_database_records({collection:"actors",include:"full"})` → `tune_enemy`(8~14타 처치, 1타=HP 10~20%, 마법 보스는 `mind`·`agility` 병행) → `simulate_battle`(`useSkills:true`,`n:50`)로 승률 70~95%(최종전 55~85%)·5~10타·HP 손실 30~70%·레벨 띠(`heroLevel-1` 승률>0%,`+2`)·`phaseCoverage`·`chargeBreaks` 검증.

## 4. 도구 호출 레시피

### 레시피 A — 2페이즈 보스·전조 차단·배경·보스곡·모의전
```ts
upsert_skill({skill:{id:"sk_blast",name:"붕괴파",scope:"allEnemies",power:90,elementId:"fire",chargeTurns:1,chargeBreak:{damage:200,elementIds:["ice"],stagger:true},retroChoreographyId:"skill_mon_fire_breath"}})
upsert_enemy({role:"boss",enemy:{id:"en_boss",name:"수문장",collapseEffect:"bossSink",elementRates:{ice:"A"},actions:[{skillId:"",priority:1,condition:{kind:"always"}},{skillId:"sk_blast",priority:8,condition:{kind:"switch",switchId:"sw_p2",value:true}}]}})
upsert_troop({troop:{id:"tr_boss",name:"수문장",members:[{enemyId:"en_boss",x:110,y:150},{enemyId:"en_wisp",x:165,y:125,hidden:true}],backdropLayers:[{preset:"embers",opacity:75,blendMode:"add"}],victoryBanner:"봉인 해제!"}})
author_boss_phases({troopId:"tr_boss",enemyId:"en_boss",phases:[{atHpPercent:65,message:"과열!",enrageStateId:"state_rage",switchId:"sw_p2"},{atHpPercent:30,healPercent:15,summonEnemyId:"en_wisp"}]})
generate_battle_backdrop({troopId:"tr_boss",mapId:"map_furnace",target:"troop"})
set_game_audio({role:"boss",troopIds:["tr_boss"],resourceId:"bgm_boss_1"})
tune_enemy({enemyId:"en_boss",heroLevel:7,targetHitsToKill:11,targetDamageToHeroPerHit:75})
simulate_battle({troopId:"tr_boss",heroLevel:7,partyActorIds:["actor_hero","actor_mage"],useSkills:true,n:50,seed:1})
```

### 레시피 B — 커스텀 안무·합체기·조력자 난입
```ts
duplicate_choreography({sourceId:"skill_hero_brave_blade",id:"chor_frost",name:"빙결참"})
upsert_choreography({id:"chor_frost",tint:"ice",weight:"heavy",screen:{dim:true,cutIn:true,shake:8}})
upsert_combo_tech({id:"sk_combo_frost",name:"빙결참",actorIds:["actor_hero","actor_mage"],requires:[{actorId:"actor_hero",skillId:"skill_hero_cross_slash"}],mp:8,scope:"enemy",power:65,elementId:"ice",hits:2,combinedStats:true,exploitStates:{stateIds:["state_rage"],bonusPercent:50},choreographyId:"chor_frost",staging:{shake:"heavy"}})
add_battle_guest({troopId:"tr_boss",actorId:"actor_guardian",atEnemyHpPercent:50,tactic:"healFirst"})
```

### 레시피 C — 크로노식 심리스 현장 커맨드 전투 & 다부위 필드 보스전
```ts
author_field_command_scene({mapId:"map_ruins",preset:"terrainPhysics",boss:{enemyId:"enemy_lich_frost",name:"리치 대군주",giant3x3:true,chargeTitle:"심연 냉기 파동",chargeLocks:["fire","lightning","arcane"],counterBreakerElement:"fire"},waterTrench:true,coverPillars:true,equipPartyKit:true})
list_field_skill_catalog({category:"dual-combo"})
upsert_field_skill({templateId:"dual_x_strike",comboActorIds:["actor_hero","actor_ninja"],learnActorId:"actor_hero"})
```

## 5. 하지 말 것

- `upsert_troop` `battleEventPages` 직접 입력(`use-battle-page-tool`)·`author_boss_phases` `atHpPercent` 오름차순/중복 금지.
- `chargeTurns` 없는 `chargeBreak`·없는 `chor_*` id `upsert_choreography` 금지(신규 `id` 생략, `skill_*` 은 `duplicate_choreography` 선행).
- 보스곡 `role:"battle-default"` 금지(`role:"boss",troopIds`), 측면 전투 `backdropAnimation` 금지(`backdropLayers`, `front:true` `opacity` ≤50).
- 임시 조력자 `changeParty` 금지(`add_battle_guest`), 곡선 미확인 손대중 스탯(`maxHp:40`) 금지.

## 6. 완료 전 확인

1. `simulate_battle`(`useSkills:true`,`n:50`) 승률 70~95%(최종전 55~85%)·5~10타·HP 손실 30~70%, `heroLevel-1` 승률 >0%.
2. `phaseCoverage`(`battle-guest:*`·`switchesOn` 포함) `firedRuns>=1`·`unsupported===0`, `chargeBreaks.started>0`.
3. 보스 `"bossSink"` vs 잡몹 `"pixelBreak"`, 신규 상태 `battleAura`, 스킬·합체기 `retroChoreographyId`(`preview_choreography` 확인).
4. `run_lint({})` `audio-boss-uses-default`·`audio-battle-bgm-uniform`·`audio-battle-se-empty` 및 참조 경고 0건.
