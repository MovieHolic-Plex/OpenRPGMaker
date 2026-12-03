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

- **시스템 (`SystemRecords.fieldCommand`)**: `enabled`, `preset` (`classic | tacticalMove | terrainPhysics`), `moveRadiusTiles`, `terrainPhysics`, `wallSlamBonusPercent`, `waterChainLightning`, `lavaHazardPercent`, `enemyRoamRadius`.
- **맵 (`GameMap.fieldCommandPreset`)**: `"classic" | "tacticalMove" | "terrainPhysics" | "off"`.
- **기술 (`SkillRecord.fieldSkill`)**: `shape` (`single | selfCircle | targetCircle | ray | cone`), `rangeTiles`, `radiusTiles`, `moveUser` (`none | leapAdjacent | dashThrough`), `displace` (`none | pullCenter | knockback`), `lineOfSight` (`wallBlocks | ignoreWalls`), `comboZone` (`none | cross | betweenLine | triangle`), `element`, `breaksCharge`.
- **거대보스 (`EnemyRecord.fieldBoss`)**: `widthTiles`, `heightTiles`, `chargeTitle`, `chargeKind` (`cone | slam`), `chargeLocks`, `magmaCrystals`, `parts` (`partId`, `label`, `offsetX`, `offsetY`, `hpPercent`, `isCore`, `breakEffect`).

## 4. RPG 표준 계약 및 모바일 대응

- **전투 커맨드**: `공격`, `현장 기술`, `연계 합체기`(2~3인 ATB≥85 동기화), `위치 이동`(턴당 1회 반경 이동), `아이템`(실제 인벤토리 조회·소모·부활·회복), `방어·대기`(+6MP 및 아군 합체 ATB 가속), `도주`(`canEscape`).
- **정산 계약**: 승리 시 `applyBattleRewardsToSession`을 통해 경험치·레벨업·신규 기술 습득·확률 드롭 아이템·골드·TP·마석 AP·도감(`recordBestiaryBattle`)·오토세이브가 표준 전투와 동일하게 반영된다. `canLose=false` 전멸 시 `applyBattleDefeat` 게임오버로 분기한다.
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
