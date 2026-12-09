import { normalizeEnemyRecord, normalizeTroopRecord } from "@/project/databaseEnemyTroopRecordModel";
import { normalizeActionCombatConfig, normalizeEnemyActionProfile } from "@/project/actionCombat";
import { normalizeProjectFactions, PLAYER_FACTION_ID } from "@/project/factions";
import { requireMap } from "./mapHelpers";
import { ensureMonsterGraphic } from "./monsterGraphicAssignment";
import { validateArgs } from "./jsonSchema";
import { ToolError, type JsonSchema, type ToolDefinition, type ToolExecResult } from "./types";
import type { EnemyActionProfile, EnemyRecord, FactionDef, FactionRelationDef, FieldSpawnDef, Project } from "@/project/types";
import { isTimePhase, TIME_PHASES, type TimePhase } from "@/project/gameTime";

const enemyHpBarsSchema: JsonSchema = { type: "string", enum: ["always", "damaged", "never"] };

const actionAttackSchema: JsonSchema = {
  type: "object",
  additionalProperties: false,
  properties: {
    hpBelowPercent: { type: "integer", description: "extraAttacks 전용. 남은 체력이 이 비율(%) 이하일 때만 이 공격을 쓴다(예: 50이면 반피 이하에서 새 패턴). 생략하면 늘 쓴다." },
    kind: { type: "string", enum: ["melee", "projectile", "dash"] },
    shape: { type: "string", enum: ["arc", "circle", "ring", "cross"], description: "melee 전용 범위 모양. 생략하면 앞쪽 부채꼴(arc). circle=몸 주변 전체, ring=바깥 한 겹(안쪽은 안전), cross=네 방향 직선. 선딜 동안 같은 칸이 점점 진하게 칠해진다." },
    windupMs: { type: "integer" },
    recoverMs: { type: "integer" },
    damage: { type: "integer" },
    range: { type: "integer" },
    cooldownMs: { type: "integer" },
    projectileSpeedTilesPerSec: { type: "integer" },
  },
  required: ["kind", "windupMs", "recoverMs", "damage", "range"],
};

const actionProfileSchema: JsonSchema = {
  type: "object",
  additionalProperties: false,
  properties: {
    contactDamage: { type: "integer" },
    moveIntervalMs: { type: "integer" },
    aggroRange: { type: "integer" },
    knockbackResist: { type: "number" },
    attack: actionAttackSchema,
    extraAttacks: { type: "array", maxItems: 3, items: actionAttackSchema, description: "attack에 더해 번갈아 쓰는 공격(최대 3개). 쓸 수 있는 공격이 여럿이면 직전 공격 다음 것부터 돈다. 한 몬스터가 근접+돌진+원거리를 섞거나, 반피 이하에서 패턴이 바뀌게 할 때 쓴다." },
    boss: { type: "boolean", description: "보스 여부(상단 보스 체력/강인도 바 및 페이즈 전환 활성)." },
    bossTitle: { type: "string", description: "상단 보스 바 칭호(예: 고대 유적의 수호자)." },
    maxPoise: { type: "integer", description: "보스 최대 강인도(10..9999). 0 도달 시 3.4초 BREAK 그로기(받는 피해 1.6배)." },
    phaseThresholds: { type: "array", items: { type: "integer" }, maxItems: 4, description: "페이즈 전환 체력 비율(%, 예: [65, 30])." },
  },
};

const setActionCombat: ToolDefinition = {
  name: "set_action_combat",
  description: "실시간 액션 전투 패키지를 설정한다. system.actionCombat을 쓰고, mapId가 있으면 그 맵의 액션 전투 옵트인(actionCombat)을 함께 전환한다.",
  mode: "write",
  domains: ["map", "database"],
  parameters: {
    type: "object",
    properties: {
      enabled: { type: "boolean" },
      mapId: { type: "string" },
      playerIframesMs: { type: "integer" },
      swingCooldownMs: { type: "integer" },
      swingDamageBonus: { type: "integer" },
      dodgeStaminaCost: { type: "integer" },
      dodgeIframesMs: { type: "integer" },
      guardDamageReductionPercent: { type: "integer" },
      guardStaminaDrainPerSec: { type: "integer" },
      hearts: { type: "boolean" },
      stamina: { type: "boolean" },
      enemyHpBars: enemyHpBarsSchema,
      arenaClearSwitchId: { type: "string", description: "mapId 지정 시, 해당 맵의 액션 적이 전멸했을 때 자동으로 켤 스위치 ID." },
      arenaClearBannerText: { type: "string", description: "아레나 전멸 배너 문구." },
    },
    required: ["enabled"],
  },
  run(draft, args): ToolExecResult {
    const map = typeof args.mapId === "string" && args.mapId.length > 0 ? requireMap(draft, args.mapId) : undefined;
    const existing: Partial<import("@/project/types").SystemActionCombat> = draft.system.actionCombat ?? {};
    const hud = {
      ...(existing.hud ?? {}),
      ...(args.hearts !== undefined ? { hearts: args.hearts === true } : {}),
      ...(args.stamina !== undefined ? { stamina: args.stamina === true } : {}),
      ...(args.enemyHpBars !== undefined ? { enemyHpBars: args.enemyHpBars as "always" | "damaged" | "never" } : {}),
    };
    const normalized = normalizeActionCombatConfig({
      ...existing,
      enabled: args.enabled === true,
      ...(args.playerIframesMs !== undefined ? { playerIframesMs: args.playerIframesMs as number } : {}),
      ...(args.swingCooldownMs !== undefined ? { swingCooldownMs: args.swingCooldownMs as number } : {}),
      ...(args.swingDamageBonus !== undefined ? { swingDamageBonus: args.swingDamageBonus as number } : {}),
      ...(typeof args.dodgeStaminaCost === "number" ? { dodgeStaminaCost: args.dodgeStaminaCost } : {}),
      ...(typeof args.dodgeIframesMs === "number" ? { dodgeIframesMs: args.dodgeIframesMs } : {}),
      ...(typeof args.guardDamageReductionPercent === "number" ? { guardDamageReductionPercent: args.guardDamageReductionPercent } : {}),
      ...(typeof args.guardStaminaDrainPerSec === "number" ? { guardStaminaDrainPerSec: args.guardStaminaDrainPerSec } : {}),
      ...(Object.keys(hud).length > 0 ? { hud } : {}),
    });
    draft.system.actionCombat = normalized;
    let mapNote = "";
    if (map) {
      map.actionCombat = args.enabled === true;
      if (typeof args.arenaClearSwitchId === "string" && args.arenaClearSwitchId.trim().length > 0) {
        map.actionArena = {
          onClearSwitchId: args.arenaClearSwitchId.trim(),
          ...(typeof args.arenaClearBannerText === "string" && args.arenaClearBannerText.trim().length > 0
            ? { clearBannerText: args.arenaClearBannerText.trim() }
            : {}),
        };
      }
      mapNote = `, 맵 '${map.name}' 액션 전투 ${map.actionCombat ? "옵트인" : "옵트아웃"}`;
    }
    return {
      summary: `액션 전투 패키지 ${normalized?.enabled === true ? "활성" : "비활성"}${mapNote}`,
      data: { actionCombat: normalized ?? null },
    };
  },
};

function prepareActionEnemy(
  draft: Project,
  args: Record<string, unknown>,
  warnings: string[],
): { enemy: EnemyRecord; outcome: "added" | "modified" } {
  const enemyId = args.enemyId as string;
  const suppliedProfile = args.actionProfile as Partial<EnemyActionProfile> | undefined;
  const errors = validateArgs(actionProfileSchema, suppliedProfile);
  if (suppliedProfile?.attack !== undefined) {
    errors.push(...validateArgs(actionAttackSchema, suppliedProfile.attack).map((message) => `attack: ${message}`));
  }
  suppliedProfile?.extraAttacks?.forEach((extra, index) => {
    errors.push(...validateArgs(actionAttackSchema, extra).map((message) => `extraAttacks[${index}]: ${message}`));
  });
  if (errors.length > 0) {
    throw new ToolError(`actionProfile: ${errors.join(" / ")}`, { code: "invalid-args" });
  }
  const existing = draft.database.enemies.find((entry) => entry.id === enemyId);
  const profile = normalizeEnemyActionProfile({ ...existing?.actionProfile, ...suppliedProfile });
  if (!profile) throw new ToolError("actionProfile이 비었거나 유효하지 않습니다. attack.kind는 melee/projectile/dash 중 하나여야 합니다.", { code: "invalid-action-profile" });
  const factionId = typeof args.factionId === "string" && args.factionId.length > 0 ? args.factionId : undefined;
  if (existing) {
    const enemy = structuredClone(existing);
    enemy.actionProfile = profile;
    if (factionId !== undefined) enemy.factionId = factionId;
    if (args.monsterResourceId !== undefined) enemy.monsterResourceId = args.monsterResourceId as string;
    if (args.transparent !== undefined) enemy.transparent = args.transparent as boolean;
    ensureMonsterGraphic(draft, enemy, enemy, "monsterResourceId", warnings, args.appearanceTags as unknown[] | undefined);
    return { enemy, outcome: "modified" };
  }
  if (typeof args.name !== "string" || args.name.length === 0) {
    throw new ToolError(`적 '${enemyId}'가 없습니다. 새로 만들려면 name이 필요합니다(기존 적 수정은 enemyId만).`, { code: "enemy-not-found" });
  }
  const stats = (args.stats ?? {}) as Partial<EnemyRecord["stats"]>;
  const enemy = normalizeEnemyRecord({
    id: enemyId,
    name: args.name,
    monsterResourceId: args.monsterResourceId as string | undefined,
    transparent: args.transparent as boolean | undefined,
    stats: {
      maxHp: stats.maxHp ?? 30,
      maxMp: stats.maxMp ?? 0,
      attack: stats.attack ?? 10,
      defense: stats.defense ?? 5,
      mind: stats.mind ?? 5,
      agility: stats.agility ?? 10,
    },
  });
  enemy.actionProfile = profile;
  if (factionId !== undefined) enemy.factionId = factionId;
  ensureMonsterGraphic(draft, enemy, enemy, "monsterResourceId", warnings, args.appearanceTags as unknown[] | undefined);
  return { enemy, outcome: "added" };
}

const makeActionEnemy: ToolDefinition = {
  name: "make_action_enemy",
  description: "실시간 액션 전투용 적을 만든다. 기존 actionProfile은 보낸 필드만 수정하고 생략한 공격·속성은 유지한다. 없는 enemyId 는 name 으로 새로 만들고 spawn 으로 맵에 푼다 — spawn.troopId 를 생략하면 이 적 하나짜리 트룹을 만들어 쓰고, 그 맵이 액션 전투 맵이 아니면 옵트인한다. 새 저작은 spawnMode:add로 추가, 교정은 spawnMode:update와 기존 spawn.id로 수정한다. add의 ID 충돌과 update의 없는 ID는 무변경 오류다. spawnMode 생략은 기존 ID 갱신/새 ID 추가의 레거시 동작이다. 삭제는 remove_field_spawn을 쓴다. 리소스·맵·트룹 검증 실패 시 아무것도 바꾸지 않는다.",
  mode: "write",
  domains: ["database", "map"],
  parameters: {
    type: "object",
    properties: {
      enemyId: { type: "string" },
      name: { type: "string" },
      monsterResourceId: { type: "string", description: "명시할 몬스터 리소스 ID. 이름으로 확실히 매칭되지 않으면 필수(list_resources로 조회)." },
      transparent: { type: "boolean", description: "의도적으로 외형을 숨길 때만 true." },
      stats: {
        type: "object",
        properties: {
          maxHp: { type: "integer" }, maxMp: { type: "integer" }, attack: { type: "integer" },
          defense: { type: "integer" }, mind: { type: "integer" }, agility: { type: "integer" },
        },
      },
      actionProfile: actionProfileSchema,
      factionId: { type: "string" },
      spawnMode: { type: "string", enum: ["add", "update"], description: "add는 새 스폰만 추가하고, update는 해당 맵의 기존 spawn.id만 수정한다. 새 저작·교정에서는 의도를 명시한다." },
      spawn: {
        type: "object",
        properties: {
          id: { type: "string", minLength: 1, description: "같은 맵에서 재시도할 때 갱신할 스폰 ID. 생략하면 새 스폰을 추가한다." },
          mapId: { type: "string" },
          troopId: { type: "string", description: "생략하면 이 적 하나짜리 트룹(troop_<enemyId>_field)을 만들어 쓴다." },
          area: {
            type: "object",
            properties: { x: { type: "integer" }, y: { type: "integer" }, w: { type: "integer" }, h: { type: "integer" } },
            required: ["x", "y", "w", "h"],
          },
          maxAlive: { type: "integer" },
          respawnSec: { type: "integer" },
          chase: { type: "boolean" },
          factionId: { type: "string" },
          graphic: { type: "object", additionalProperties: true },
          timePhases: { type: "array", items: { type: "string", enum: ["morning", "day", "evening", "night"] }, description: "이 시간대에만 나온다(시간 시스템이 켜졌을 때). 생략하면 늘" },
        },
        required: ["mapId", "area"],
      },
      eventPlacement: {
        type: "object",
        description: "FieldSpawn 우회 없이 고정 좌표에 일반 맵 이벤트 적/보스(EventPage.actionEnemy)를 직접 배치한다.",
        properties: {
          mapId: { type: "string" },
          x: { type: "integer" },
          y: { type: "integer" },
          eventId: { type: "string" },
          boss: { type: "boolean" },
          onDefeatSwitchId: { type: "string" },
          onDefeatSelfSwitch: { type: "string", enum: ["A", "B", "C", "D"] },
        },
        required: ["mapId", "x", "y"],
      },
    },
    required: ["enemyId", "actionProfile"],
  },
  run(draft, args): ToolExecResult {
    const spawnMode = args.spawnMode;
    const spawn = args.spawn as Record<string, unknown> | undefined;
    if (spawnMode !== undefined) {
      if (spawnMode !== "add" && spawnMode !== "update") {
        throw new ToolError("spawnMode는 add 또는 update여야 합니다.", { code: "invalid-args" });
      }
      if (!spawn || typeof spawn !== "object" || Array.isArray(spawn)) {
        throw new ToolError("spawnMode를 지정하면 spawn도 필요합니다.", { code: "invalid-args" });
      }
      if ((spawnMode === "update" || spawn.id !== undefined) && (typeof spawn.id !== "string" || spawn.id.trim().length === 0)) {
        throw new ToolError("명시적 스폰 수정에는 비어 있지 않은 spawn.id가 필요합니다.", { code: "invalid-args" });
      }
    }
    const warnings: string[] = [];
    const { enemy, outcome } = prepareActionEnemy(draft, args, warnings);
    const notes: string[] = [`적 '${enemy.name}' ${outcome === "added" ? "추가" : "수정"}(actionProfile)`];
    let spawnChange: { mapId: string; spawnId: string; spawnOutcome: "added" | "modified" } | undefined;
    if (spawn) {
      const map = requireMap(draft, spawn.mapId as string);
      // 트룹을 안 적으면 이 적 하나짜리 트룹을 만들어 쓴다 — 「덤벼드는 슬라임 두 마리」가 적 → 트룹 → 스폰 → 맵 옵트인 네 호출이었다(2026-11-11 작은 일 셋째 묶음).
      const ownTroopId = `troop_${enemy.id}_field`;
      const troopId = typeof spawn.troopId === "string" && spawn.troopId.length > 0 ? spawn.troopId : ownTroopId;
      // 검사가 다 지난 뒤에 넣는다(실패한 호출은 아무것도 바꾸지 않는다).
      const newTroop = troopId === ownTroopId && !draft.database.troops.some((entry) => entry.id === ownTroopId)
        ? normalizeTroopRecord({ id: ownTroopId, name: enemy.name, enemyIds: [enemy.id] }) : undefined;
      const troop = newTroop ?? draft.database.troops.find((entry) => entry.id === troopId);
      if (!troop) {
        throw new ToolError(`존재하지 않는 troopId: ${troopId} — 먼저 upsert_troop으로 트룹을 만드세요.`, { code: "troop-not-found" });
      }
      const troopEnemyIds = new Set([...(troop.enemyIds ?? []), ...(troop.members ?? []).map((member) => member.enemyId)]);
      if (!troopEnemyIds.has(enemy.id)) {
        throw new ToolError(`트룹 '${troopId}'에 적 '${enemy.id}'가 포함되어 있지 않습니다. 스폰은 트룹의 첫 적으로 생성되므로, 트룹에 이 적을 추가하거나 맞는 트룹을 지정하세요.`, { code: "enemy-not-in-troop" });
      }
      const area = spawn.area as { x: number; y: number; w: number; h: number };
      if (area.x < 0 || area.y < 0 || area.w < 1 || area.h < 1 || area.x + area.w > map.width || area.y + area.h > map.height) {
        throw new ToolError(`area가 맵 범위를 벗어납니다 (맵 ${map.width}x${map.height}).`, { code: "area-out-of-bounds" });
      }
      const existingSpawn = typeof spawn.id === "string" ? map.fieldSpawns?.find((entry) => entry.id === spawn.id) : undefined;
      if (spawnMode === "update" && !existingSpawn) {
        throw new ToolError(`맵 '${map.id}'에 스폰 '${spawn.id}'가 없습니다. 기존 ID를 조회하거나 새 배치에는 spawnMode:add를 사용하세요.`, { code: "spawn-not-found", mapId: map.id });
      }
      if (spawnMode === "add" && existingSpawn) {
        throw new ToolError(`맵 '${map.id}'에 스폰 '${existingSpawn.id}'가 이미 있습니다. 수정에는 spawnMode:update를 사용하세요.`, { code: "spawn-already-exists", mapId: map.id });
      }
      let spawnId = typeof spawn.id === "string" ? spawn.id : `spawn_${enemy.id}_${map.fieldSpawns?.length ?? 0}`;
      if (spawn.id === undefined) {
        let suffix = map.fieldSpawns?.length ?? 0;
        while (map.fieldSpawns?.some((entry) => entry.id === spawnId)) spawnId = `spawn_${enemy.id}_${++suffix}`;
      }
      const def: FieldSpawnDef = {
        ...existingSpawn,
        id: spawnId,
        troopId,
        area: { x: area.x, y: area.y, w: area.w, h: area.h },
        ...(spawn.maxAlive !== undefined ? { maxAlive: Math.max(1, Math.trunc(spawn.maxAlive as number)) } : {}),
        ...(spawn.respawnSec !== undefined ? { respawnSec: Math.max(1, Math.trunc(spawn.respawnSec as number)) } : {}),
        chase: spawn.chase !== undefined ? spawn.chase !== false : existingSpawn?.chase ?? true,
        ...(typeof spawn.factionId === "string" && spawn.factionId.length > 0 ? { factionId: spawn.factionId } : {}),
        ...(spawn.graphic !== undefined ? { graphic: structuredClone(spawn.graphic) as FieldSpawnDef["graphic"] } : {}),
        ...(spawn.timePhases !== undefined ? { timePhases: parseSpawnTimePhases(spawn.timePhases) } : {}),
      };
      if (newTroop) { draft.database.troops.push(newTroop); notes.push(`트룹 ${newTroop.id} 추가`); }
      map.fieldSpawns = existingSpawn
        ? (map.fieldSpawns ?? []).map((entry) => entry.id === def.id ? def : entry)
        : [...(map.fieldSpawns ?? []), def];
      spawnChange = { mapId: map.id, spawnId: def.id, spawnOutcome: existingSpawn ? "modified" : "added" };
      notes.push(`맵 '${map.name}'에 스폰 ${def.id} ${existingSpawn ? "수정" : "추가"}`);
      // 액션 전투가 꺼진 맵의 스폰은 싸우지 않는다 — 그 맵을 스스로 옵트인하고 알린다(전에는 «set_action_combat 필요» 주의만 남겼다).
      if (map.actionCombat !== true) {
        map.actionCombat = true;
        if (draft.system.actionCombat?.enabled !== true) draft.system.actionCombat = normalizeActionCombatConfig({ ...(draft.system.actionCombat ?? {}), enabled: true });
        warnings.push(`Map '${map.name}' was not an action-combat map — turned real-time action combat on for it (set_action_combat{enabled:false, mapId:'${map.id}'} turns it back off).`);
      }
    }
    const enemyIndex = draft.database.enemies.findIndex((entry) => entry.id === enemy.id);
    if (enemyIndex >= 0) draft.database.enemies[enemyIndex] = enemy;
    else draft.database.enemies.push(enemy);

    const placement = args.eventPlacement as Record<string, unknown> | undefined;
    let placedEventId: string | undefined;
    if (placement && typeof placement === "object" && !Array.isArray(placement)) {
      const map = requireMap(draft, placement.mapId as string);
      const px = Math.trunc(placement.x as number);
      const py = Math.trunc(placement.y as number);
      if (px < 0 || py < 0 || px >= map.width || py >= map.height) {
        throw new ToolError(`eventPlacement 좌표(${px},${py})가 맵 범위를 벗어납니다.`, { code: "out-of-bounds" });
      }
      const evId = typeof placement.eventId === "string" && placement.eventId.trim().length > 0
        ? placement.eventId.trim()
        : `ev_action_${enemy.id}_${px}_${py}`;
      const selfSw = (placement.onDefeatSelfSwitch as "A" | "B" | "C" | "D" | undefined) ?? "A";
      const isBoss = placement.boss === true || enemy.actionProfile?.boss === true;
      const graphicSprite = { type: "bundled" as const, id: "tex_easyrpg_charset_monster1" };
      const combatPage: import("@/project/types").EventPage = {
        id: `${evId}_p1`,
        name: isBoss ? "보스 교전" : "액션 적 교전",
        conditions: [],
        graphic: { sprite: graphicSprite, direction: "down", pattern: 1, ...(isBoss ? { scale: 1.35, scaleMode: "manual" as const } : {}) },
        trigger: { kind: "action" },
        priority: "same",
        ...(isBoss ? { footprint: { width: 2, height: 2 }, passRows: 1 } : {}),
        actionEnemy: {
          enemyId: enemy.id,
          ...(isBoss ? { boss: true } : {}),
          onDefeatSelfSwitch: selfSw,
          ...(typeof placement.onDefeatSwitchId === "string" && placement.onDefeatSwitchId.length > 0
            ? { onDefeatSwitchId: placement.onDefeatSwitchId }
            : {}),
        },
        movement: { type: "approach", speed: isBoss ? 3 : 4, frequency: 5, sightRange: enemy.actionProfile?.aggroRange ?? 7 },
        commands: [],
      };
      const defeatedPage: import("@/project/types").EventPage = {
        id: `${evId}_p2`,
        name: "처치됨",
        conditions: [{ kind: "selfSwitch", key: selfSw, value: true }],
        graphic: { transparent: true },
        trigger: { kind: "action" },
        priority: "below",
        overlapForbidden: false,
        movement: { type: "fixed", speed: 3, frequency: 3 },
        commands: [],
      };
      const newEvent: import("@/project/types").GameEvent = {
        id: evId,
        name: enemy.name,
        x: px,
        y: py,
        trigger: { kind: "action" },
        commands: [],
        pages: [combatPage, defeatedPage],
      };
      const existingEvIdx = map.events.findIndex((entry) => entry.id === evId);
      if (existingEvIdx >= 0) map.events[existingEvIdx] = newEvent;
      else map.events.push(newEvent);
      placedEventId = evId;
      notes.push(`맵 '${map.name}' (${px},${py})에 직접 이벤트 ${isBoss ? "보스" : "적"} '${evId}' 배치`);
      if (map.actionCombat !== true) {
        map.actionCombat = true;
      }
      if (draft.system.actionCombat?.enabled !== true) {
        draft.system.actionCombat = normalizeActionCombatConfig({
          ...(draft.system.actionCombat ?? {}),
          enabled: true,
          hud: { stamina: true, ...(draft.system.actionCombat?.hud ?? {}) },
        });
      }
    }

    return {
      summary: notes.join(" / "),
      data: { enemyId: enemy.id, actionProfile: enemy.actionProfile ?? null, ...spawnChange, ...(placedEventId ? { placedEventId } : {}) },
      ...(warnings.length > 0 ? { warnings } : {}),
    };
  },
};

const removeFieldSpawn: ToolDefinition = {
  name: "remove_field_spawn",
  description: "지정한 맵의 정확한 spawnId 하나만 삭제한다. 적·트룹·다른 스폰은 유지한다. 없는 스폰이나 로그라이크 encounterSlots에서 참조 중인 스폰은 무변경 오류다.",
  mode: "write",
  domains: ["map"],
  parameters: {
    type: "object",
    additionalProperties: false,
    properties: {
      mapId: { type: "string", minLength: 1 },
      spawnId: { type: "string", minLength: 1 },
    },
    required: ["mapId", "spawnId"],
  },
  run(draft, args): ToolExecResult {
    const errors = validateArgs(removeFieldSpawn.parameters, args);
    if (errors.length > 0) throw new ToolError(errors.join(" / "), { code: "invalid-args" });
    const map = requireMap(draft, args.mapId as string);
    const spawnId = args.spawnId as string;
    if (!map.fieldSpawns?.some((entry) => entry.id === spawnId)) {
      throw new ToolError(`맵 '${map.id}'에 스폰 '${spawnId}'가 없습니다.`, { code: "spawn-not-found", mapId: map.id });
    }
    if (map.roguelikeRoom?.encounterSlots?.some((slot) => slot.choices.some((choice) => choice.fieldSpawnId === spawnId))) {
      throw new ToolError(`스폰 '${spawnId}'는 로그라이크 encounterSlots에서 참조 중입니다. 먼저 해당 참조를 수정하세요.`, { code: "spawn-in-use", mapId: map.id });
    }
    map.fieldSpawns = map.fieldSpawns.filter((entry) => entry.id !== spawnId);
    return { summary: `맵 '${map.name}'에서 스폰 '${spawnId}' 삭제`, data: { mapId: map.id, spawnId } };
  },
};

const setFactions: ToolDefinition = {
  name: "set_factions",
  description: "진영(faction) 레지스트리와 진영 간 태도를 설정한다. 태도는 -2 최악의 적 / -1 적 / 0 중립 / 1 우호 / 2 동맹이며, 적지 않은 쌍은 중립이다. aggression 은 0 비공격 / 1 적에게만 선공 / 2 중립에게도 선공 / 3 광폭. 예약 id 'player'와 'enemy'는 자동으로 있고 서로 적이다. 적 레코드나 필드 스폰에 factionId 를 줘서 소속을 지정하면 NPC 들이 서로 싸운다. 보이는 필드 적(place_field_enemy)은 그 도구의 factionId(생략 = 선두 적의 factionId)로 진영을 달면, 적대(-1 이하) 진영끼리 2칸 안에서 마주칠 때 맵 위에서 짧게 부딪히고 약한 쪽이 사라진다(플레이어는 둘 다에게 덮쳐진다).",
  mode: "write",
  domains: ["database"],
  parameters: {
    type: "object",
    properties: {
      defs: {
        type: "array",
        items: {
          type: "object",
          properties: {
            id: { type: "string" },
            name: { type: "string" },
            color: { type: "string" },
            aggression: { type: "integer" },
            protectedFromNpcs: { type: "boolean" },
          },
          required: ["id", "name"],
        },
      },
      relations: {
        type: "array",
        items: {
          type: "object",
          properties: {
            a: { type: "string" },
            b: { type: "string" },
            stance: { type: "integer" },
          },
          required: ["a", "b", "stance"],
        },
      },
      replace: { type: "boolean" },
    },
  },
  run(draft, args): ToolExecResult {
    const incomingDefs = (args.defs ?? []) as FactionDef[];
    const incomingRelations = (args.relations ?? []) as FactionRelationDef[];
    const replace = args.replace === true;
    const baseDefs = replace ? [] : [...(draft.factions?.defs ?? [])];
    const baseRelations = replace ? [] : [...(draft.factions?.relations ?? [])];
    for (const def of incomingDefs) {
      const index = baseDefs.findIndex((entry) => entry.id === def.id);
      if (index >= 0) baseDefs[index] = { ...baseDefs[index], ...def };
      else baseDefs.push(def);
    }
    for (const relation of incomingRelations) {
      const index = baseRelations.findIndex((entry) => (
        (entry.a === relation.a && entry.b === relation.b) || (entry.a === relation.b && entry.b === relation.a)
      ));
      if (index >= 0) baseRelations[index] = relation;
      else baseRelations.push(relation);
    }
    const normalized = normalizeProjectFactions({ defs: baseDefs, relations: baseRelations });
    const declared = new Set([PLAYER_FACTION_ID, "enemy", ...(normalized?.defs ?? []).map((def) => def.id)]);
    const dropped = incomingRelations.filter((relation) => !declared.has(relation.a) || !declared.has(relation.b));
    if (dropped.length > 0) {
      throw new ToolError(
        `정의되지 않은 진영을 가리키는 관계가 있습니다: ${dropped.map((relation) => `${relation.a}↔${relation.b}`).join(", ")} — defs 에 먼저 추가하세요.`,
        { code: "unknown-faction" }
      );
    }
    if (normalized) draft.factions = normalized;
    else delete draft.factions;
    return {
      summary: `진영 ${normalized?.defs.length ?? 0}개 / 관계 ${normalized?.relations.length ?? 0}개 설정`,
      data: { factions: normalized ?? null },
    };
  },
};

export const ACTION_TOOLS: readonly ToolDefinition[] = [setActionCombat, makeActionEnemy, removeFieldSpawn, setFactions];

function parseSpawnTimePhases(value: unknown): TimePhase[] {
  if (!Array.isArray(value) || value.length === 0 || !value.every(isTimePhase)) {
    throw new ToolError("spawn.timePhases 는 morning|day|evening|night 중 하나 이상입니다.", { code: "invalid-args" });
  }
  return TIME_PHASES.filter((phase) => value.includes(phase));
}
