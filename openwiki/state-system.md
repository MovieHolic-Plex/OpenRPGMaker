> 저장소 전환 안내(2026-09-21): 아래 옛 원격 DB·설정·명령은 과거 기록이다. 현재 저장·이관 지침은 [프로젝트 저장 전환](storage-retirement.md)과 AGENTS를 따른다.

# State System (상태)

End-to-end map of the state/status-effect system: authored definition, runtime application, engine defaults, and editor surface. Read this when a user asks “상태가 뭔가요?” / “정의와 적용의 차이?” / “독·수면은 어떻게 동작하나요?”, or before editing state records, state ontology, or the state DB view.

## TL;DR (use this when explaining to a user)

- **상태(State)** = 배틀 중 대상에게 적용되는 상태이상·강화 효과의 **정의**(레시피). 독·수면·공격상승 같은 것.
- 두 레이어가 같은 이름을 공유하므로 헷갈리기 쉽다:
  - **정의(`database.states`)** — “독이 뭔지, 턴당 얼마 깎이는지”를 프로젝트에 저작하는 데이터. 에디터 DB 탭 / `upsert_state` 도구로 편집. 프로젝트 SQLite(`project.sqlite`)에 저장.
  - **적용(`PlaySession.actorStateIds`)** — “지금 A배우자가 독에 걸려 있다”는 실시간 기록. 배틀 중 Change State 명령으로 부여/해제, 세이브 슬롯에 영속.
- 핵심 차이 한 줄: **정의는 “독이 어떤 효과인지”, 적용은 “누가 지금 독에 걸려있는지”.** 정의를 바꾸면 해당 상태가 걸린 모든 대상의 효과가 바뀐다.

## Layers and ownership

| Layer | Type | Location | Lifecycle |
|---|---|---|---|
| Authored definition | `StateRecord` | `ProjectDatabaseRecords.states[]` (`src/project/types/database.ts:562`) | Project data → `project.sqlite` |
| Engine default template | `StateOntology` | `STATE_ONTOLOGY` in `src/project/ontology/databaseStateOntology.ts` | Hardcoded; fallback when record fields are absent |
| Runtime application | `PlaySession.actorStateIds` | `src/project` session model | Save slot; Change State command mutates |

`StateRecord` fields are **optional (sparse)** — the record only stores user overrides; missing fields fall back to the ontology template. `normalizeStateRecord` (`src/project/databaseRecordModel.ts`) preserves values as-is without arbitrary clamping; `resolvedStateValues(id, name, record)` merges record-overrides onto `stateOntologyFor(id, name)` for view/runtime resolution.

- **전원 회복(`recoverAll`)은 남는 상태도 푼다**(2026-10-29 vm3 flash jrpg): RPG 만들기의 「완전 회복」처럼 대상 배우의 `actorStateIds` 를 비운다(`src/project/sessionActorCommands.ts`). 전에는 HP/MP 만 채워 동굴 잡몹의 독(「전투 종료 후 유지」)이 회복의 샘을 지나도 남아 보스전 내내 HP 를 깎았다. 회복의 샘·쓰러진 뒤 회복(`defeatRecovery`)·체크포인트 재시도가 같은 함수를 쓴다. 여관(`inn`)은 그대로 「휴식」 해제 조건 상태만 푼다.

## StateRecord fields (authored)

Defined at `src/project/types/database.ts:562`. All fields optional except `id`, `name`.

RM2K3-compatible editable fields:
- `removalCondition` — 해제 조건 (“전투 종료 후 유지” / “피격 또는 전투 종료” / “전투 종료” / “즉시 해제” / “턴 경과”)
- `restriction` — 행동 제한 (“없음” / “행동 불가” / “아군에게 공격 불가” / “스킬 사용 불가” / “물리 공격 불가”)
- `priority` — 우선순위(동시 상태 정렬)
- `accuracyModifier` — 명중률 보정
- `animationIndex` — 상태 적용 시 애니메이션
- `recoverNaturallyFromTurn` / `recoverNaturallyChance` — N턴째부터 자연 회복 확률
- `recoverWhenHitChance` — 피격 시 회복 확률
- `hpReleaseTurn` / `hpReleaseStep` — HP 감소(턴% / 걸음당)
- `mpReleaseTurn` / `mpReleaseStep` — MP 감소(턴% / 걸음당)
- `specialFlags` — 특수 플래그 (“100% 회피” / “마법 반사” / “장비 고정” / “회피 불가” / “장비 고정 영향 없음”)
- `lockedParameters` — 봉인 파라미터 (예: 수면 = 공격/정신/방어/민첩)

Runtime effects (`runtimeEffects?: StateRuntimeEffects`):
- `restrictsAction` — 행동 봉쇄
- `blocksSkillUse` — 스킬만 봉쇄(기본 공격·아이템은 허용)
- `hpDamagePercentPerTurn` / `hpHealPercentPerTurn` — 턴당 최대 HP 비례 피해 / 회복
- `attackMultiplier` / `defenseMultiplier` / `agilityMultiplier` — 공격·방어·민첩 배율
- `removeOnBattleEnd` — 전투 종료 시 해제
- `invertHealing` — 좀비: HP 회복(회복 스킬·아이템·재생)이 같은 양의 피해가 된다(`invertsHealingForStates`). 기본 상태 `state_zombie`.
- `grantSkillIds` — 트랜스·변신: 이 상태인 동안만 전투 기술 목록에 더해지는 기술(최대 12). 리미트 기술로 이 상태를 걸면 FF6 트랜스.
- `attackElementId` — 칼 기름·속성 부여(2026-10-31): 이 상태인 동안 통상 공격이 이 속성으로 친다(무기 속성 대신, `stateAttackElementId` → `runtime.ts normalAttackElementId`). 대상의 속성 등급·피해 계열 예외·약점 표시가 그대로 먹는다. `upsert_state` 가 없는 속성 id 를 거절하고, 풀릴 조건이 없으면 경고한다.
- `forcedAction: "rage"` — 폭주: 폭주(rage) 기술이 몬스터를 정한 배틀러가 그 몬스터의 행동 표대로 자동 행동한다. 기본 상태 `state_rage`(`attackRandom` 은 버서크).

Battle-count release (`releaseAfterBattles?: number`, 2026-10-31): 전투를 N번(1~99) 치르면 풀린다 — 칼 기름 「다음 싸움 한 번」. 전투가 끝날 때마다
`applyBattleStatesToSession` → `releaseStatesAfterBattle`(`src/project/battleEndStates.ts`)이 `PlaySession.stateBattleCounts`(세이브에 들어감)를 올리고 N번째에 뺀다.
`system.clearStatesAfterBattle` 일반 규칙이 켜져 있어도 이 상태는 지우지 않는다(`clearOnBattleEnd:true` 를 직접 주면 첫 전투에 풀린다).
필드 가방에서 바르게 하려면 아이템 `type:"special"`·`occasion:"field"`·`stateEffects:[{stateId, operation:"add"}]` — 다른 종류면 `upsert_item` 이 경고한다.
검증: `scripts/qa/blade-oil-probe.mts`(실제 도구 + 실제 전투 런타임 + 저장 왕복).

Emotion (`emotion?: { family, tier }`, 2026-09-27): 감정 계열·단계. 배틀러는 감정 상태를 하나만 가지며, 같은 계열을 다시 걸면 한 단계 오르고
(최고 단계에서 멈춤) 다른 계열은 바꿔 끼운다. 계열 상성 배율은 `system.emotionCycle`. 규칙·파일은 `openwiki/runtime-battle.md` 「전투 자원 · 감정 · 장비 부여」.

회복은 음수 피해로 표현하지 않는다. `hpHealPercentPerTurn` 전용 필드가 직렬화·역직렬화되고 상태 편집기의 `턴당 HP 회복(%)`에 그대로 표시되므로 저작 데이터의 의미가 명확하다.

> Note: `hpReleaseTurn`/`mpReleaseTurn` (record) and `hpTurn`/`mpTurn` (ontology) have **different schemas** — the ontology stores a display string like “매 턴 최대 HP의 -6%”, the record stores a number. `resolvedStateValues` maps between them. Do not assume they are interchangeable.

## StateOntology (engine default template)

`StateOntology` in `src/project/ontology/databaseStateOntology.ts`. A complete template with every field filled, looked up by `stateOntologyFor(id, name)`. Unknown ids get a generic fallback template.

The built-in `STATE_ONTOLOGY` covers the twelve default states (2026-10-15: `state_zombie`·`state_rage` 는 온톨로지 없이 명시적 `runtimeEffects` 만 가진 기본 상태이고 `RETRO_GIMMICK_STATE_IDS` 로 기존 프로젝트에도 심는다):

| id | name | key runtime effect |
|---|---|---|
| `state_poison` | 독 | 매 턴 최대 HP -6%, 전투 종료 후 유지 |
| `state_sleep` | 수면 | 행동 불가, 피격 시 50% 해제 |
| `state_attack_up` | 공격 상승 | 공격 2배 |
| `state_defense_up` | 방어 상승 | 방어 2배 |
| `state_defense_down` | 방어 하락 | 방어 절반 |
| `state_attack_down` | 공격 하락 | 공격 절반 |
| `state_agility_up` | 민첩 상승 | 민첩 2배(엄격 턴 순서·게이지 충전) |
| `state_agility_down` | 민첩 하락 | 민첩 절반(엄격 턴 순서·게이지 충전) |
| `state_paralysis` | 마비 | 행동 불가, 2턴부터 35% 자연 회복 |
| `state_deep_poison` | 맹독 | 매 턴 최대 HP -12%, 전투 종료 후 유지 |
| `state_regen` | 재생 | 매 턴 최대 HP +8% |
| `state_silence` | 침묵 | 스킬 사용 불가, 기본 공격·아이템 허용 |
| `state_confusion` | 혼란 | 일반 전투: 3턴 무작위 통상 공격. gen1: `volatileStatus: confusion` 자해 |
| `state_stun` | 기절 | 행동 불가 1회(다음 차례에 풀림) |

알 수 없는 id는 `stateOntologyFor`의 중립 템플릿(행동 제한·지속 효과 없음, 전투 종료 해제, 3턴부터 20% 자연 회복)을 받는다. 실제 런타임 효과가 필요한 출하 기본 상태는 반드시 명시적 `runtimeEffects` 또는 검증된 온톨로지 폴백을 가져야 한다.

`StateOntology.summary` is a one-line Korean description intended for surfacing in the editor UI; the state DB view already renders it at the bottom of the form (`db-state-ontology-summary`).

## Default seed (new projects)

`defaultStateRecords()` in `src/project/defaults/defaultDatabaseStarterRecords.ts` seeds the catalog (ailments, buffs, and the retro gimmicks, plus `state_confusion`·`state_stun`) into `createBlankProject`. Per the DB-is-truth rule, load does not backfill missing records onto a project that already has states.

Each default state carries a bundled icon (`stateIcons.ts`) so the list thumbnail and the editor picker show the same picture. The user-facing empty project (`createStarterBlankProject` / `slimStarterProject`) keeps a short common set from that catalog: 독, 암흑, 침묵, 혼란, 수면, 마비, 기절, 공격 상승, 방어 상승, 재생. `seedStarterStatesIfEmpty` fills the same set only when `database.states` is empty. 전투불능(`state_death`) stays an engine state tied to HP 0 — it is not a database row, and the states list pins a card for it.

## Editor surface

`src/editor/panels/databaseStateRecordView.ts` renders the state DB record form (`renderStateRecordForm`). The list (`databaseRecordViews.ts`) is cards: icon, name, and short effect chips from `stateEffectChips` (`src/project/stateEffectChips.ts`) — the same numbers battle uses (`턴마다 HP -6%`, `행동 불가`, `3턴`). The open form leads with those chips plus icon, removal, restriction, priority, turn HP, and natural recovery. Gen1 labels (주요 상태·휘발 상태), rates, and the combat-rule knobs stay behind 「고급」.

- Do not add a paragraph explaining what a state is. The chips are the explanation.
- `resolvedStateValues` is the single merge point — both the view and runtime should go through it rather than reading `StateRecord` fields directly when a value may be inherited from ontology.
- `전투 규칙 (Gen1 knob)` 패널은 행동 불가, 스킬 봉쇄, 턴당 HP 피해·회복, 공격·방어·민첩 배율, 전투 종료 해제를 편집한다. 이름은 호환성을 위해 유지되지만 이 구조화 필드는 RM식 전투에서도 소비된다.
- References panel lists skills/items whose `stateEffects[].stateId` matches this state (switch-effect skills are excluded — they manipulate switches, not states).
- CSS for the cards and chips is `src/styles/database/states.css`. The workbench grid is `src/styles/database/desktop-record-shell/06-states.css`. Chips sit inside the base panel so they do not add a grid child.

## Runtime application

- `PlaySession.actorStateIds` records which states are currently applied per actor; `Change State` event command adds/removes; persisted in save slots.
- Field-state overrides also live on `PlaySession` (`actorStateIds`), never on the project database record — runtime overrides must not mutate authored `StateRecord`.
- Battle state application, damage/healing-over-time, recovery rolls, and removal conditions are owned by `src/battle` (see `runtime-battle.md`).
- `runStateUpkeep`는 지속 피해와 지속 회복을 각각 계산한다. 재생 회복은 최대 HP를 넘지 않으며 `stateRecovery` 타임라인 사실로 기록된다.
- `battleSkillUseFailure`는 `blocksSkillUse` 상태를 `skillBlocked`로 반환한다. 배우 커맨드·자동 전투·적 행동 선택/실행이 같은 게이트를 사용하고 UI는 `침묵 상태라 스킬을 사용할 수 없습니다.`를 표시한다.
- `agilityMultiplierForStates`는 엄격 전투 행동 정렬과 게이지 전투의 충전/준비 시간 모두에 적용된다.
- Every resolved state transition is also an ordered presentation fact in the append-only `BattleSnapshot.timeline`: `stateUpkeep` records turn damage, `stateAdded` / `stateRemoved` record effect, natural, hit, and battle-end changes, and `incapacitated` records an action skipped by restriction. Strict rounds retain their exact timeline slice in `roundLogs[].timeline`; presentation consumes these facts once rather than reconstructing state changes from the final battler snapshot.
- State `removalCondition` / `restriction` / `runtimeEffects` are consumed by battle resolution; the editor only authors them.

## Common confusion points

1. **“상태” ambiguity** — could mean the authored definition, the ontology template, or the runtime applied state. Always disambiguate by layer when explaining.
2. **Record vs ontology** — a sparse `StateRecord` with only `{id, name, priority}` is valid; everything else comes from `stateOntologyFor`. Do not treat missing fields as zero/empty.
3. **`hpReleaseTurn` (number) vs `hpTurn` (string)** — different schemas; `resolvedStateValues` maps. Editors writing raw record values must use the numeric form.
   부호가 뜻이다: 음수 = 턴당 피해 %, 양수 = 턴당 회복 %(자료집 칸 「전투 중(턴당%)」과 같다). 2026-09-24 전에는 맨 숫자를
   절댓값으로 읽어 「+8% 재생」을 칸에 다시 저장하면 8% 피해가 됐다. `runtimeEffects` 가 있으면 그쪽이 이긴다.
   드롭다운의 한국어 값 「행동 불가」(restriction)와 「전투 종료 후 유지」(removalCondition)도 파서가 읽는다.
4. 기본 상태 중 `state_defense_up`, 공격/민첩 변화, 마비, 맹독, 재생, 침묵은 명시적 `runtimeEffects`를 가진다. 독·수면·공격 상승·방어 하락은 검증된 온톨로지/id 폴백도 지원한다.
5. **출하 기본 상태 무효과 금지** — 기본 DB의 모든 상태가 런타임에서 최소 하나의 효과를 갖는지 계약 테스트가 검사한다.
6. **SQLite-is-truth** — editing `StateRecord` fields in a running project must round-trip through SQLite (`project.sqlite`) save/reload; in-memory session overrides (`PlaySession.actorStateIds`) stay in save slots.

## Files to inspect before editing

- `src/project/types/database.ts` — `StateRecord`, `StateRuntimeEffects`, `DatabaseRecords.states`
- `src/project/ontology/databaseStateOntology.ts` — `StateOntology`, `STATE_ONTOLOGY`, `stateOntologyFor`, `resolvedStateValues`
- `src/project/databaseRecordModel.ts` — `normalizeStateRecord`
- `src/project/defaults/defaultDatabaseStarterRecords.ts` — `defaultStateRecords`
- `src/editor/panels/databaseStateRecordView.ts` — DB form view + inline help
- `src/styles/database/desktop-record-shell/06-states.css` — state workbench + help box styles
- `src/editor/tools/dbTools.ts` — `upsert_state` write tool (read-modify-write, allowed-field guidance)
- `src/battle/` — runtime application (see `runtime-battle.md`)
- `src/project/` session model — `PlaySession.actorStateIds` (see `runtime-sessions.md`)

## Related pages

- `openwiki/editor-database.md` — DB editor tabs and record mutation contracts.
- `openwiki/runtime-battle.md` — battle turn flow, damage, state application at runtime.
- `openwiki/runtime-sessions.md` — `PlaySession` shape, save slots, runtime overrides.
- `openwiki/runtime-project-schema.md` — DB-is-truth rule, persistence boundaries.
