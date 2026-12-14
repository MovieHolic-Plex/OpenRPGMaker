import {
  GIANT_BOSS_FOOTPRINT,
  GIANT_BOSS_PASS_ROWS,
  giantBossPageGraphic,
} from "@/assets/giantBossCharsets";
import { ACTOR_LEVEL_MAX } from "../actorModel";
import { createBlankProject } from "./blankProject";
import { DEFAULT_TILESET_ID } from "./constants";
import { applyActionRuleset, normalizeActionCombatConfig } from "../actionCombat";
import { normalizeEnemyRecord, normalizeTroopRecord } from "../databaseEnemyTroopRecordModel";
import type {
  ActionSkillProfile,
  ActionWeaponArchetypeId,
  ActorParameterCurves,
  ActorParameterKey,
  EquipmentRecord,
  GameMap,
  Project,
  SkillRecord,
  TilesetDef,
} from "../types";

export type ActionShowcaseVariant =
  | "default"
  | "sword-combo"
  | "parry-deflect"
  | "weapon-rig"
  | "boss-arena"
  | "soulslike-boss";

function phaseTileFromGroup(
  tileset: TilesetDef | undefined,
  groupId: string,
  x: number,
  y: number,
  fallback: number,
): number {
  const group = (tileset?.autotileGroups ?? []).find((g) => g.id === groupId);
  const block = group?.interiorVariants?.[0];
  if (block && block.length >= 16) {
    return block[(y % 4) * 4 + (x % 4)] ?? fallback;
  }
  return group?.variantMap?.[255] ?? group?.memberTileIds?.[0] ?? fallback;
}

function findSolidSingleUpperProp(tileset: TilesetDef | undefined, regex: RegExp, fallback: number): number {
  const kits = tileset?.structureKits ?? [];
  for (const kit of kits) {
    if (kit.width !== 1 || kit.height !== 1) continue;
    if (!regex.test(`${kit.id} ${kit.name}`)) continue;
    const upper = kit.rows?.[0]?.upperTiles?.[0];
    if (typeof upper === "number" && upper >= 0) return upper;
  }
  return fallback;
}

function paintArenaMap(
  map: GameMap,
  tileset: TilesetDef | undefined,
  options: { readonly withPillars?: boolean } = {},
): void {
  const baseGrass = map.lowerTiles[0] ?? 737;
  const lowStoneWall = findSolidSingleUpperProp(tileset, /낮은 정원 돌담|low-wall/iu, -1);
  const hedgeBlock = findSolidSingleUpperProp(tileset, /산울타리|hedge/iu, lowStoneWall);

  for (let y = 0; y < map.height; y += 1) {
    for (let x = 0; x < map.width; x += 1) {
      const idx = y * map.width + x;
      const border = x === 0 || y === 0 || x === map.width - 1 || y === map.height - 1;
      const innerPlaza = x >= 2 && x <= map.width - 3 && y >= 2 && y <= map.height - 3;
      const grassTile = phaseTileFromGroup(tileset, "beodeul_meadow_4x4", x, y, baseGrass);
      const plazaTile = phaseTileFromGroup(tileset, "beodeul_plaza_autotile", x, y, grassTile);
      map.lowerTiles[idx] = innerPlaza ? plazaTile : grassTile;
      if (border && lowStoneWall >= 0) {
        const corner = (x === 0 || x === map.width - 1) && (y === 0 || y === map.height - 1);
        map.upperTiles[idx] = corner && hedgeBlock >= 0 ? hedgeBlock : lowStoneWall;
      } else {
        map.upperTiles[idx] = -1;
      }
    }
  }

  // 중앙 교전 돌담 기둥(벽격돌 + 투사체 엄폐용). QA 스테이징 영역(y=2..4 좌상단)은 항상 비워 둔다.
  if (options.withPillars && lowStoneWall >= 0 && map.width >= 16 && map.height >= 13) {
    const pillars = [
      { x: 5, y: 9 },
      { x: map.width - 6, y: 9 },
    ];
    for (const p of pillars) {
      map.upperTiles[p.y * map.width + p.x] = lowStoneWall;
    }
  }
}

function linearCurves(starts: Record<ActorParameterKey, number>, ends: Record<ActorParameterKey, number>): ActorParameterCurves {
  const last = Math.max(1, ACTOR_LEVEL_MAX - 1);
  const curve = (s: number, e: number): number[] =>
    Array.from({ length: ACTOR_LEVEL_MAX }, (_, idx) => Math.round(s + (e - s) * (idx / last)));
  return {
    maxHp: curve(starts.maxHp, ends.maxHp),
    maxMp: curve(starts.maxMp, ends.maxMp),
    attack: curve(starts.attack, ends.attack),
    defense: curve(starts.defense, ends.defense),
    mind: curve(starts.mind, ends.mind),
    agility: curve(starts.agility, ends.agility),
  };
}

function registerEquippableForLead(project: Project, equipmentId: string): void {
  const lead = project.database.actors[0];
  if (!lead) return;
  const cls = project.database.classes.find((c) => c.id === lead.classId);
  if (cls && !cls.equipmentPermissions.equipmentIds.includes(equipmentId)) {
    cls.equipmentPermissions.equipmentIds.push(equipmentId);
  }
  project.session.inventory[equipmentId] = Math.max(1, project.session.inventory[equipmentId] ?? 0);
}

function upsertWeapon(
  project: Project,
  spec: {
    readonly id: string;
    readonly name: string;
    readonly iconId: string;
    readonly attack: number;
    readonly archetype: ActionWeaponArchetypeId;
    readonly range?: number;
    readonly cooldownMs: number;
    readonly bonus?: number;
  },
): EquipmentRecord {
  const lead = project.database.actors[0]!;
  const template = project.database.equipment.find((e) => e.slot === "weapon") ?? project.database.equipment[0]!;
  const record: EquipmentRecord = {
    ...structuredClone(template),
    id: spec.id,
    name: spec.name,
    slot: "weapon",
    imageResourceId: spec.iconId,
    iconResourceId: spec.iconId,
    statBonuses: { ...template.statBonuses, attack: spec.attack },
    equippableActorIds: [lead.id],
    equippableClassIds: [lead.classId],
    actionWeapon: {
      archetype: spec.archetype,
      ...(spec.range !== undefined ? { swingRange: spec.range } : {}),
      swingCooldownMs: spec.cooldownMs,
      ...(spec.bonus !== undefined ? { swingDamageBonus: spec.bonus } : {}),
    },
  };
  const idx = project.database.equipment.findIndex((e) => e.id === spec.id);
  if (idx >= 0) project.database.equipment[idx] = record;
  else project.database.equipment.push(record);
  registerEquippableForLead(project, spec.id);
  return record;
}

function upsertShield(project: Project, id: string, name: string, iconId: string, defense: number): void {
  const lead = project.database.actors[0]!;
  const template = project.database.equipment.find((e) => e.slot === "shield") ?? project.database.equipment[0]!;
  const record: EquipmentRecord = {
    ...structuredClone(template),
    id,
    name,
    slot: "shield",
    imageResourceId: iconId,
    iconResourceId: iconId,
    statBonuses: { ...template.statBonuses, defense },
    equippableActorIds: [lead.id],
    equippableClassIds: [lead.classId],
  };
  const idx = project.database.equipment.findIndex((e) => e.id === id);
  if (idx >= 0) project.database.equipment[idx] = record;
  else project.database.equipment.push(record);
  registerEquippableForLead(project, id);
}

function upsertActionSkill(
  project: Project,
  spec: {
    readonly id: string;
    readonly name: string;
    readonly mpFlat: number;
    readonly actionSkill: ActionSkillProfile;
  },
): void {
  const template = project.database.skills[0]!;
  const merged: SkillRecord = {
    ...structuredClone(template),
    id: spec.id,
    name: spec.name,
    mpCost: { flat: spec.mpFlat, percentMax: 0 },
    actionSkill: spec.actionSkill,
  };
  const idx = project.database.skills.findIndex((s) => s.id === spec.id);
  if (idx >= 0) project.database.skills[idx] = merged;
  else project.database.skills.push(merged);
}

export function createActionCombatShowcaseProject(variant: ActionShowcaseVariant = "default"): Project {
  const project = createBlankProject({ tilesetIds: [DEFAULT_TILESET_ID] });
  delete project.system.opening;
  const isSouls = variant === "soulslike-boss";
  project.meta.title = isSouls ? "고대 유적의 파수꾼 — 소울라이크 보스전" : "고대 유적의 파수꾼 — Action RPG";
  project.system.genre = "action-rpg";
  project.system.actionCombat = isSouls
    ? applyActionRuleset({ enabled: true }, "soulslike")
    : normalizeActionCombatConfig({
        enabled: true,
        playerIframesMs: 520,
        swingCooldownMs: 280,
        dodgeStaminaCost: 22,
        dodgeIframesMs: 320,
        guardDamageReductionPercent: 60,
        guardStaminaDrainPerSec: 16,
        hud: { hearts: true, stamina: true, enemyHpBars: "always" },
      });

  // 5대 무기 아키타입 + 방패 세팅
  upsertWeapon(project, {
    id: "eq_action_flame_sword",
    name: "화염 룬검",
    iconId: "cc0-jetrel-gen-sword-flame",
    attack: 22,
    archetype: "sword",
    range: 1,
    cooldownMs: 250,
    bonus: 4,
  });
  upsertWeapon(project, {
    id: "eq_action_iron_spear",
    name: "강철 장창",
    iconId: "cc0-jetrel-gen-spear-iron",
    attack: 20,
    archetype: "spear",
    range: 2,
    cooldownMs: 270,
    bonus: 3,
  });
  upsertWeapon(project, {
    id: "eq_action_scout_dagger",
    name: "그림자 단검",
    iconId: "cc0-jetrel-scout-dagger",
    attack: 16,
    archetype: "dagger",
    range: 1,
    cooldownMs: 200,
    bonus: 2,
  });
  upsertWeapon(project, {
    id: "eq_action_great_axe",
    name: "파쇄 대형도끼",
    iconId: "cc0-jetrel-gen-axe-great",
    attack: 28,
    archetype: "heavy",
    range: 1,
    cooldownMs: 340,
    bonus: 8,
  });
  upsertWeapon(project, {
    id: "eq_action_long_bow",
    name: "사냥꾼 장궁",
    iconId: "cc0-jetrel-gen-bow-long",
    attack: 19,
    archetype: "ranged",
    range: 6,
    cooldownMs: 280,
    bonus: 3,
  });
  upsertShield(project, "eq_action_iron_shield", "강철 방패", "cc0-jetrel-gen-shield-iron", 10);

  // 1·2·3 즉시 시전 액션 스킬 3종
  upsertActionSkill(project, {
    id: "sk_action_firebolt",
    name: "화염탄",
    mpFlat: 3,
    actionSkill: { kind: "projectile", damage: 28, range: 8, speedTilesPerSec: 11, cooldownMs: 450 },
  });
  upsertActionSkill(project, {
    id: "sk_action_flash_dash",
    name: "섬광돌진",
    mpFlat: 4,
    actionSkill: { kind: "dash", damage: 32, range: 3, speedTilesPerSec: 14, cooldownMs: 700 },
  });
  upsertActionSkill(project, {
    id: "sk_action_frost_trap",
    name: "빙결덫",
    mpFlat: 4,
    actionSkill: {
      kind: "trap",
      damage: 24,
      range: 2,
      durationMs: 7000,
      cooldownMs: 800,
      fieldStatus: { kind: "slow", durationMs: 4000 },
    },
  });

  const lead = project.database.actors[0]!;
  lead.name = variant === "weapon-rig" ? "카엘(무기피벗)" : "아렌";
  lead.parameterCurves = linearCurves(
    { maxHp: 260, maxMp: 60, attack: 24, defense: 10, mind: 18, agility: 18 },
    { maxHp: 980, maxMp: 220, attack: 110, defense: 60, mind: 85, agility: 85 },
  );
  if (variant === "weapon-rig") {
    // 비-Actor1 캐릭터칩(FantasyPeople1)으로 변경해 2번 하이브리드 분리형 무기·방패 피벗을 검증·시연한다.
    lead.characterResourceId = "oprn-charset-fantasy-people1";
    lead.characterIndex = 1;
  }
  lead.initialEquipment = {
    ...lead.initialEquipment,
    weapon: "eq_action_flame_sword",
    shield: "eq_action_iron_shield",
  };
  lead.learnedSkills = [
    { level: 1, skillId: "sk_action_firebolt" },
    { level: 1, skillId: "sk_action_flash_dash" },
    { level: 1, skillId: "sk_action_frost_trap" },
    ...lead.learnedSkills.filter(
      (entry) =>
        entry.skillId !== "sk_action_firebolt"
        && entry.skillId !== "sk_action_flash_dash"
        && entry.skillId !== "sk_action_frost_trap",
    ),
  ];

  // 적 레코드: 근접 검병 · 원거리 마도병 · 2페이즈 강인도 보스 거신
  const sentry = normalizeEnemyRecord({
    id: "enemy_ruin_sentry",
    name: "유적 검병",
    stats: { maxHp: 62, maxMp: 0, attack: 16, defense: 4, mind: 6, agility: 11 },
    rewards: { exp: 20, gold: 15, dropRatePercent: 0 },
    actionProfile: {
      aggroRange: 8,
      moveIntervalMs: 420,
      attack: { kind: "melee", shape: "arc", windupMs: 520, recoverMs: 420, damage: 16, range: 1, cooldownMs: 1050 },
    },
  });
  const caster = normalizeEnemyRecord({
    id: "enemy_ruin_caster",
    name: "유적 마도병",
    stats: { maxHp: 48, maxMp: 20, attack: 14, defense: 3, mind: 16, agility: 10 },
    rewards: { exp: 24, gold: 18, dropRatePercent: 0 },
    actionProfile: {
      aggroRange: 9,
      moveIntervalMs: 500,
      attack: { kind: "projectile", windupMs: 480, recoverMs: 400, damage: 15, range: 7, cooldownMs: 1150, projectileSpeedTilesPerSec: 7 },
    },
  });
  const colossus = normalizeEnemyRecord({
    id: "enemy_ruin_colossus",
    name: "고대 유적 거신",
    stats: { maxHp: isSouls ? 460 : 300, maxMp: 40, attack: isSouls ? 46 : 24, defense: isSouls ? 12 : 6, mind: 18, agility: 12 },
    rewards: { exp: 180, gold: 150, dropRatePercent: 0 },
    actionProfile: isSouls
      ? {
          boss: true,
          bossTitle: "심연의 서약 수호자",
          maxPoise: 108,
          phaseThresholds: [60, 28],
          knockbackResist: 1,
          aggroRange: 11,
          moveIntervalMs: 360,
          attack: {
            kind: "melee",
            shape: "arc",
            windupMs: 520,
            recoverMs: 420,
            damage: 44,
            range: 1,
            cooldownMs: 880,
            lungeTiles: 1,
            turnTrackingRatio: 0.6,
            comboNextIndex: 1,
          },
          extraAttacks: [
            {
              kind: "melee",
              shape: "circle",
              windupMs: 680,
              recoverMs: 600,
              damage: 58,
              range: 2,
              cooldownMs: 1250,
              lungeTiles: 1,
              delayFeint: true,
            },
            {
              kind: "projectile",
              windupMs: 380,
              recoverMs: 400,
              damage: 48,
              range: 9,
              cooldownMs: 1020,
              projectileSpeedTilesPerSec: 10,
              healPunish: true,
            },
          ],
        }
      : {
          boss: true,
          bossTitle: "봉인된 제단의 수호자",
          maxPoise: 40,
          phaseThresholds: [55],
          knockbackResist: 1,
          aggroRange: 10,
          moveIntervalMs: 400,
          attack: { kind: "melee", shape: "arc", windupMs: 560, recoverMs: 460, damage: 20, range: 1, cooldownMs: 980 },
          extraAttacks: [
            { kind: "melee", shape: "circle", windupMs: 650, recoverMs: 480, damage: 24, range: 2, cooldownMs: 1200, hpBelowPercent: 55 },
            { kind: "projectile", windupMs: 460, recoverMs: 360, damage: 16, range: 8, cooldownMs: 1050, projectileSpeedTilesPerSec: 8 },
          ],
        },
  });

  project.database.enemies.push(sentry, caster, colossus);
  project.database.troops.push(
    normalizeTroopRecord({ id: "troop_ruin_sentry", name: "유적 검병", enemyIds: [sentry.id] }),
    normalizeTroopRecord({ id: "troop_ruin_caster", name: "유적 마도병", enemyIds: [caster.id] }),
  );

  const map = project.maps[project.startMapId]!;
  const isBossArena = variant === "boss-arena" || isSouls;
  map.name = isBossArena ? "거신의 제단" : "고대 유적 광장";
  map.actionCombat = true;
  map.encounterRate = 0;
  map.safeZones = [];
  paintArenaMap(map, project.tilesets[map.tilesetId], { withPillars: variant !== "default" });

  // 스위치 슬롯 1번을 아레나 클리어 봉인 해제 스위치로 지정
  const clearSwitchId = project.switches[0]?.id ?? "sw_0001";
  map.actionArena = {
    onClearSwitchId: clearSwitchId,
    clearBannerText: isBossArena ? "고대 유적 거신 토벌 — 제단 봉인 해제!" : "유적 전초기지 제압 완료!",
    ...(isSouls ? { fogGate: true, bonfire: { x: 4, y: 7 } } : {}),
  };

  project.startPos = { x: 6, y: 7 };

  if (isBossArena) {
    map.fieldSpawns = [];
    map.events = [
      {
        id: "ev_boss_colossus",
        name: colossus.name,
        x: 12,
        y: 8,
        trigger: { kind: "action" },
        commands: [],
        pages: [
          {
            id: "p_boss_fight",
            name: "보스 교전",
            conditions: [],
            graphic: giantBossPageGraphic(1, "left", "tex_oprn_boss_charset_fantasy1"),
            footprint: GIANT_BOSS_FOOTPRINT,
            passRows: GIANT_BOSS_PASS_ROWS,
            trigger: { kind: "action" },
            priority: "same",
            actionEnemy: {
              enemyId: colossus.id,
              boss: true,
              onDefeatSelfSwitch: "A",
              onDefeatSwitchId: clearSwitchId,
            },
            movement: { type: "approach", speed: 3, frequency: 5, sightRange: 10 },
            commands: [],
          },
          {
            id: "p_boss_defeated",
            name: "격파됨",
            conditions: [{ kind: "selfSwitch", key: "A", value: true }],
            graphic: { transparent: true },
            trigger: { kind: "action" },
            priority: "below",
            overlapForbidden: false,
            movement: { type: "fixed", speed: 3, frequency: 3 },
            commands: [],
          },
        ],
      },
    ];
  } else {
    map.events = [];
    map.fieldSpawns = [
      {
        id: "spawn_ruin_sentry",
        troopId: "troop_ruin_sentry",
        area: { x: 9, y: 6, w: 3, h: 3 },
        maxAlive: variant === "sword-combo" ? 2 : 1,
        respawnSec: 45,
        chase: true,
        graphic: { sprite: { type: "bundled", id: "tex_easyrpg_charset_monster1" }, direction: "left", pattern: 1 },
      },
      {
        id: "spawn_ruin_caster",
        troopId: "troop_ruin_caster",
        area: { x: 13, y: 6, w: 3, h: 3 },
        maxAlive: 1,
        respawnSec: 45,
        chase: true,
        graphic: { sprite: { type: "bundled", id: "tex_easyrpg_charset_monster2" }, direction: "left", pattern: 1 },
      },
    ];
  }

  return project;
}

export function createActionCombatDemoProject(): Project {
  return createActionCombatShowcaseProject("default");
}
