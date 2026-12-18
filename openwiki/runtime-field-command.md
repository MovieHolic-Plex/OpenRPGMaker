# Runtime Field Command Combat (현장 커맨드 전투)

> **심리스 현장 커맨드 전투 정식 엔진 (2026-12-02).** 화면 전환이나 정적 배틀 배경 암전 없이, 라이브 Phaser 타일맵 위에서 파티 3인이 즉시 전술 산개해 싸우는 크로노 트리거 계보(① 정통 합체기 · ② 반경 이동·각도 · ③ 지형 전술·연쇄) 전투 엔진이다.

## 1. 활성 조건 및 우선순위 계약

`PlayScene.playBattle` (`src/player/PlayScene.ts`) 진입 시 다음 규칙으로 라우팅한다:

```ts
// src/project/fieldCommandCombat.ts
export function isFieldCommandEnabled(project: Pick<Project, "system">, map?: GameMap): boolean {
  if (map?.fieldCommandPreset === "off") return false;
  if (map?.fieldCommandPreset && isFieldCommandPreset(map.fieldCommandPreset)) return true;
  return project.system.fieldCommand?.enabled === true;
}
```

- **맵 오버라이드 우선**: `map.fieldCommandPreset`이 `"classic" | "tacticalMove" | "terrainPhysics"`이면 전역 스위치와 무관하게 해당 맵에서 현장 커맨드 전투가 켜지며, `"off"`이면 전역이 켜져 있어도 해당 맵만 표준 전투(`playSceneBattle.ts`)로 강제된다.
- **몬스터 파티 예외**: `system.battleParty === "monsters"`(몬스터 대치 캠페인)는 항상 몬스터 배틀 경로를 유지한다.
- **런타임 프리셋 변수**: 세션 변수 `fc_preset`(`1 | 2 | 3`) 또는 전투 우상단 프리셋 스위처로 실시간 전환이 가능하다.

## 2. 모듈 구조 및 소유 경계

```
src/project/fieldCommandCombat.ts              # 스키마 정규화·3단 프리셋·보스 부위 기본값
src/battle/fieldCommandPhysics.ts              # 순수 공간 기하(반경 BFS·직선 관통·기둥 차폐·넉백·수면 감전·다부위 판정)
src/player/playSceneFieldCommand.ts            # 라이브 맵 산개·4방향 필드 칩셋 보행·ATB 루프·합체기 연출·저스트 패링/히트·HUD
src/player/fieldCommand/fieldCommandOrdinaryKit.ts # 정규 필드용 걷기 칩셋(Monster1~8·Undead1~2·UndeadBoss1·FantasyBoss1 3×3·Animal·fieldFoeSprite) 매퍼·로더 및 순정 스킬 합성
src/player/fieldCommand/fieldCommandSettlement.ts # 장비 스탯·아이템 소모·EXP/레벨업/드롭/도감·게임오버 표준 정산
src/styles/runtime/fieldCommand.css            # 글래스 토큰 기반 런타임 HUD & 모바일 터치 패드 스타일
src/editor/panels/databaseBattleScreenTab.ts   # 자료집 › 전투 화면 탭 프리셋 카드
src/editor/panels/databaseFieldSkillForm.ts    # 자료집 › 기술 탭 11×7 도형 시뮬레이터 폼
src/editor/panels/databaseFieldBossForm.ts     # 자료집 › 적 탭 거대보스 부위·속성 락 편집 폼
src/editor/panels/mapProps.ts                  # 맵 설정 › 전투 탭 맵별 프리셋 선택기
src/editor/tools/fieldCommandTools.ts          # AI 조수 v2 전용 도구 3종
```

## 3. 스키마 정의

- **시스템 (`SystemRecords.fieldCommand`)**: `enabled`, `preset` (`classic | tacticalMove | terrainPhysics`, 기본 `classic`), `moveRadiusTiles`, `terrainPhysics`, `wallSlamBonusPercent`, `waterChainLightning`, `lavaHazardPercent`, `enemyRoamRadius`, `hudSkin` (`splitSlot | classicDock | actorRing | topArcade | portraitCards | grimoireLedger | minimalStrip | cinemaBare`, 기본 `splitSlot`), 8축 조립 오버라이드(`hudPartyLayout`, `hudCommandLayout`, `hudWindow`, `hudEnemyPlate`, `hudFieldGuides`, `hudTurnOrder`, `hudDamageStyle`, `hudQteRing`), `hudPresetGear` (기본 `false`).
- **맵 (`GameMap.fieldCommandPreset`)**: `"classic" | "tacticalMove" | "terrainPhysics" | "off"`.
- **기술 (`SkillRecord.fieldSkill`)**: `shape` (`single | selfCircle | targetCircle | ray | cone`), `rangeTiles`, `radiusTiles`, `moveUser` (`none | leapAdjacent | dashThrough`), `displace` (`none | pullCenter | knockback`), `lineOfSight` (`wallBlocks | ignoreWalls`), `comboZone` (`none | cross | betweenLine | triangle`), `element`, `breaksCharge`.
- **거대보스 (`EnemyRecord.fieldBoss`)**: `widthTiles`, `heightTiles`, `chargeTitle`, `chargeKind` (`cone | slam`), `chargeLocks`, `magmaCrystals`, `parts` (`partId`, `label`, `offsetX`, `offsetY`, `hpPercent`, `isCore`, `breakEffect`).

## 4. RPG 표준 계약 · 16비트 정통 루프 · 8종×8축 조립형 HUD

- **전투 커맨드 & Active/Wait ATB 계약**:
  - 루트 커맨드(`rootCommand`) 대기 중에는 `Wait` 모드에서도 적들이 자유롭게 배회·집결하고 ATB 100에 도달하면 실제 공격을 실행한 뒤 루트 커맨드를 즉시 복원한다(`skillMenu`·`itemMenu`·`targetSelect`·`moveSelect` 서브 메뉴 진입 시에만 `Wait` 일시정지, `Active` 모드는 계속 진행).
  - 진입 방향 벡터(`scene.tileX - baseEnemyTileX`, `scene.tileY - baseEnemyTileY`)를 따라 파티가 자연스럽게 비대칭 산개한다.
- **정산 계약**: 승리 시 `applyBattleRewardsToSession`을 통해 경험치·레벨업·신규 기술 습득·확률 드롭 아이템·골드·TP·마석 AP·도감(`recordBestiaryBattle`)·오토세이브가 표준 전투와 동일하게 반영된다. `canLose=false` 전멸 시 `applyBattleDefeat` 게임오버로 분기한다.
- **다크스틸 2창 슬롯 팝업 기본값 & 8종 프리셋 × 8축 조립형 전술 HUD (2026-12-14, `fieldCommand.css` · `playSceneFieldCommand.ts` · `databaseBattleScreenTab.ts` · `combatStudioModules.ts`)**:
  - **기본 프리셋 (`splitSlot` · 「다크스틸 2창 · 슬롯 팝업」)**: 석재 다크스틸 입체 베벨(`darkSteel`)의 `[좌 38.5% 적 이름 | 우 61.5% 미니 HP·MP 라벨 + 현재HP : MP + 캡슐 ATB 튜브]` 2창 무간격 밀착 밴드(`splitTube`) 위에, 턴이 찬 파티원의 전용 가로 열(`1·2·3열`, `slotPopup`)마다 3줄 소형 팝업(`공격 / 기술↔합체기 / 아이템`, 최대 3개 동시 병렬 표시)이 솟아오른다. 하위 기술·아이템 메뉴 진입 시 부유 창 중첩 없이 하단 밴드 전체가 `[좌 66% ◄단독/합체 기술► 목록 | 우 34% 3인 줄별 현재MP - 소모MP 차감표]` 2분할 창으로 통째 변신하고 반대편 화면 끝에는 1줄 설명 배너가 뜨며, 전장 위에서는 능동 영웅의 `[ ]` 4모서리 순백 브래킷과 합체 참여 영웅 전원을 동시에 가리키는 손가락 커서, `Y` 키 상·하단 즉시 플립이 작동한다.
  - **에디터 교체형 8종 프리셋**: `자료집 › 전투 화면` 및 `전투 스튜디오 › 전술 HUD · 화면`에서 ① `다크스틸 2창 · 슬롯 팝업`(`splitSlot`), ② `감청색 고전 3창 도크`(`classicDock`, `[적 목록 | 중앙 고정 3줄 명령 | NAME·HP/최대·MP·TIME]`), ③ `캐릭터 옆 키 링 & 턴 바`(`actorRing`, 영웅 인접 `[1~5]` 팔레트 + 상단 턴 타임라인 + QTE), ④ `상단 파티 박스 & 아이콘 독`(`topArcade`, 상단 가로 3인 상자 + 하단 중앙 가로 아이콘 바), ⑤ `왕국 초상 카드 & 보스 바`(`portraitCards`, 42×42 얼굴 부양 카드 + 상단 적 크레스트 + 전체 전술 가이드), ⑥ `양피지 전술 서책 & 턴 표`(`grimoireLedger`, 양피지 명패·턴 두루마리·2열 전술 교범), ⑦ `어반 사선 블레이드`(`minimalStrip`, `popSlash` 고대비 사선 블레이드 + 네온 스트립), ⑧ `시네마틱 무테 레터박스`(`cinemaBare`, 상하 영화 레터박스 + 무테 타이포)로 즉시 교체한다.
  - **세부 8축 직접 조립 (`hudCustomized` & `되돌리기`)**: 프리셋 선택 후 접이식 패널에서 `파티 배치(6종)` × `명령 배치(6종)` × `적 정보 표시(4종)` × `전장 가이드(3종)` × `창 질감(9종: auto+8스킨)` × `데미지 숫자(2종)` × `상단 턴 순서 타임라인` × `저스트 타이밍 링(QTE)`을 독립 오버라이드할 수 있으며, 프리셋과 달라지면 `사용자 설정` 배지와 `되돌리기` 버튼이 활성화된다.
- **모바일·패드 터치**: 포인터가 `coarse`이거나 좁은 뷰포트(또는 우상단 `패드` 토글 시) 하단 가상 패드(`.fc-touch-pad`)가 표시되며, 타일 직접 탭 이동·대상 탭 조준·화면 탭 저스트 패링을 지원한다.

## 5. 전술 스킬 카탈로그 및 AI 조수 v2 도구

- **전술 스킬 카탈로그 (`src/project/fieldSkillCatalog.ts`)**: 직선·돌진(`ray_slash`, `ray_dash`, `ray_lightning`, `ray_ice_lance`), 원형·상공(`aoe_cyclone`, `aoe_frost_blast`, `aoe_sky_judgment`, `aoe_fire_meteor`), 넉백·몰이·지원(`ctrl_cone_slam`, `ctrl_shadow_vortex`, `ctrl_monk_spin`, `support_resonance_heal`), 2인 합체기(`dual_x_strike`, `dual_holy_cross`, `dual_falcon_line`), 3인 삼각 결계(`triple_delta_triad`) 총 16종 템플릿을 에디터 폼과 조수가 공용으로 쓴다.
- `author_field_command_scene`: 자연어 1회 호출로 시스템/맵 프리셋 활성화, 전도성 얕은 물 해자·엄폐 기둥 배치, 파티 전술 키트·합체기 부여, 정규 필드 칩셋 심볼 인카운트 및 다부위 보스 배치를 원자적으로 수행하고 통행을 검증한다.
- `list_field_skill_catalog`: 16종 표준 공간·합체기 전술 카탈로그 조회.
- `set_field_command_combat`: 전역/맵별 현장 커맨드 전투 활성화 및 프리셋 설정.
- `upsert_field_skill`: `templateId` 또는 커스텀 기하 속성 기반 공간 기술·합체기 저작.
- `configure_field_boss`: 다부위 파괴·속성 차징 락·반격 약점 거대보스 저작.

## 6. 2축 전투 대개념 & 공용 필드 보행 칩셋 아키텍처 (`BattleStageKind` × `BattleMethod`)

- **2축 대개념 (`src/project/battleMethod.ts`)**:
  - **교전 공간 (`BattleStageKind = "stage" | "field"`)**: 무대 전환 전투(`stage`: `side` 측면 파티 / `monster` 몬스터 대치) vs 맵 현장 전투(`field`: `fieldCommand` 현장 커맨드 / `action` 실시간 액션 — 현재 UI에서는 추후 지원 예정 잠금).
  - **공용 필드 몬스터 외형 (`src/project/enemyFieldCharset.ts`)**: 기본 DB 적 106/106종 전원을 덮는 4방향 보행 칩셋(`walkChip` · `Monster1~8` · `Undead1~2` · `UndeadBoss1`·`FantasyBoss1` 3×3 거대보스 · `Animal` · 파생칩) 정본을 `playSceneFieldCommand.ts`(현장 커맨드)와 `fieldSpawns.ts`(심볼 조우 및 향후 실시간 액션)가 공통으로 사용한다.
- **이미지 리치 시각 선택기 (`databaseBattleVisualCards.ts` · `databaseBattleScreenTab.ts` · `src/start/combatModePicker.ts`)**: `전투 화면` 탭의 6종 시각 예시 캔버스 카드뿐 아니라, 새 게임 진입 흐름(`conceptFeed` 상세 · `quickInterview` 확인 · `promptHome` 5-블레이드 시트)에서도 픽셀아트 2종 전투 방식 선택기(`무대 전환 · 측면 파티 턴제` vs `맵 현장 · 현장 커맨드 합체기`)를 제공하며 선택 시 `briefRequestsFieldCommand`를 통해 시스템 스위치와 조수 초기 저작 지침(`author_field_command_scene`)을 자동 연결한다.
- **공식 플래그십 쇼케이스 데모 (`storm-bastion` · `src/project/flagship/stormBastion.ts`)**: 5분 완주형 3맵 전술 쇼케이스 **「폭풍의 수문 요새」**(`?demo=storm-bastion`)에서 전도성 얕은 물 해자 감전 연쇄, 수문 레버 `changeTile` 배수 기믹, 바위 기둥 차폐·벽 격돌, 2·3인 공간 합체기(`크로스 참격`·`팔콘 라인`·`델타 트라이어드`), `FantasyBoss1#1`(3×3 태고의 룬 거신병) 다부위 파괴·차징 브레이크를 시연한다.
- **자료집 공통 공간 축 (`isFieldBattleMode`)**: `현장 커맨드`와 `실시간 액션` 모두 `전투 몬스터`의 남·서·동·북 4방향 보행 칩셋 무대와 `적 그룹`의 현장 편대 미리보기를 공유하고, 세부 규칙 카드 1장(`공간 도형·거대보스` vs `액션 스킬·액션 전투 AI`)만 선택된 방식에 맞춰 최상단에 노출한다.
