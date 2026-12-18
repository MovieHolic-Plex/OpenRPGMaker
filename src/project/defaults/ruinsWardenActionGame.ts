// project/defaults/ruinsWardenActionGame.ts
// 가벼운 3맵 완결형 2D 액션 RPG 예제 게임: 「고대 유적의 파수꾼: 세 개의 무기」
// - Map 1 (유적 입구 야영지): 대장장이 안내 · 보급 상자(4종 무기 즉시 장착) · 연습 슬라임 · 동료 합류(V 교대)
// - Map 2 (봉인된 석조 회랑): 실제 3/4 지하묘지 던전 시공 + 망자 기사·해골 마도사·늑대 교전 + 석문(iprop:door-stone-gate) 해금
// - Map 3 (심층 제단): 실제 3/4 신전 보스방 시공 + 3×3 골룡 아바돈(해골 드래곤 슬롯 #1) 2페이즈·체간 BREAK + 태고의 성배 제단(iprop:sky-seal-altar) 엔딩

import { charsetFrameIndex } from "@/assets/easyrpgRtp";
import {
  GIANT_BOSS_FOOTPRINT,
  GIANT_BOSS_PASS_ROWS,
  giantBossPageGraphic,
} from "@/assets/giantBossCharsets";
import { composeDungeon } from "@/editor/dungeonKit/beodeul/compose";
import { ACTOR_LEVEL_MAX } from "../actorModel";
import { applyActionRuleset, normalizeActionCombatConfig } from "../actionCombat";
import { propFxId } from "../containerFx";
import { normalizeEnemyRecord } from "../databaseEnemyTroopRecordModel";
import { autotileVariantForMask } from "./autotileEngine";
import type {
  ActionCombatRuleset,
  ActionSkillProfile,
  ActionWeaponProfile,
  ActorParameterCurves,
  ActorParameterKey,
  ActorRecord,
  EquipmentRecord,
  EventPage,
  GameEvent,
  GameMap,
  Project,
  SkillRecord,
  TilesetDef,
} from "../types";
import { createBlankProject } from "./blankProject";
import { DEFAULT_SKILL_ID, DEFAULT_TILESET_ID } from "./constants";

function phaseTile(tileset: TilesetDef | undefined, groupId: string, x: number, y: number, fallback: number): number {
  const group = (tileset?.autotileGroups ?? []).find((g) => g.id === groupId);
  const block = group?.interiorVariants?.[0];
  if (block && block.length >= 16) return block[(y % 4) * 4 + (x % 4)] ?? fallback;
  return group?.variantMap?.[255] ?? group?.memberTileIds?.[0] ?? fallback;
}

function stampKit(map: GameMap, tileset: TilesetDef | undefined, kitId: string, ox: number, oy: number): void {
  const kit = (tileset?.structureKits ?? []).find((k) => k.id === kitId);
  if (!kit) return;
  kit.rows.forEach((row, dy) => {
    const ty = oy + dy;
    if (ty < 0 || ty >= map.height) return;
    row.tiles.forEach((lo, dx) => {
      const tx = ox + dx;
      if (tx < 0 || tx >= map.width) return;
      if (typeof lo === "number" && lo >= 0) map.lowerTiles[ty * map.width + tx] = lo;
    });
    (row.upperTiles ?? []).forEach((up, dx) => {
      const tx = ox + dx;
      if (tx < 0 || tx >= map.width) return;
      if (typeof up === "number" && up >= 0) map.upperTiles[ty * map.width + tx] = up;
    });
  });
}

function linearCurves(
  starts: Record<ActorParameterKey, number>,
  ends: Record<ActorParameterKey, number>,
): ActorParameterCurves {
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

function buildOutdoorCampMap(template: GameMap, tileset: TilesetDef | undefined): GameMap {
  const width = 20;
  const height = 15;
  const total = width * height;
  const baseGrass = template.lowerTiles[0] ?? 737;
  const lowerTiles = new Array<number>(total).fill(baseGrass);
  const upperTiles = new Array<number>(total).fill(-1);
  const stoneGroup = (tileset?.autotileGroups ?? []).find((g) => g.id === "beodeul_plaza_autotile")
    ?? (tileset?.autotileGroups ?? []).find((g) => g.id === "beodeul_farm_lane");
  const isStone = (x: number, y: number): boolean => {
    if (x < 0 || x >= width || y < 0 || y >= height) return y < 0 && x >= 7 && x <= 11;
    const inPlaza = x >= 4 && x <= 15 && y >= 5 && y <= 11;
    const inNorthApproach = x >= 7 && x <= 11 && y >= 1 && y <= 5;
    return inPlaza || inNorthApproach;
  };
  const n8Bits: readonly [number, number, number][] = [
    [0, -1, 1], [1, 0, 2], [0, 1, 4], [-1, 0, 8],
    [1, -1, 16], [1, 1, 32], [-1, 1, 64], [-1, -1, 128],
  ];

  for (let y = 0; y < height; y += 1) {
    for (let x = 0; x < width; x += 1) {
      const idx = y * width + x;
      const grass = phaseTile(tileset, "beodeul_meadow_4x4", x, y, baseGrass);
      if (!isStone(x, y)) {
        lowerTiles[idx] = grass;
        continue;
      }
      if (stoneGroup) {
        let mask = 0;
        for (const [dx, dy, bit] of n8Bits) {
          if (isStone(x + dx, y + dy)) mask |= bit;
        }
        // 대각선 비트는 양옆 직교 이웃이 모두 이어질 때만 유효(표준 47-타일 오토타일 마스크)
        if ((mask & 3) !== 3) mask &= ~16;
        if ((mask & 6) !== 6) mask &= ~32;
        if ((mask & 12) !== 12) mask &= ~64;
        if ((mask & 9) !== 9) mask &= ~128;
        const auto = autotileVariantForMask(stoneGroup, mask, x, y)
          ?? stoneGroup.variantMap?.[String(mask)]
          ?? phaseTile(tileset, stoneGroup.id, x, y, grass);
        lowerTiles[idx] = auto;
      } else {
        lowerTiles[idx] = phaseTile(tileset, "beodeul_plaza_autotile", x, y, grass);
      }
    }
  }

  const map: GameMap = {
    ...structuredClone(template),
    id: "map_warden_camp",
    name: "1. 유적 입구 야영지",
    width,
    height,
    lowerTiles,
    upperTiles,
    actionCombat: true,
    encounterRate: 0,
    encounterTable: [],
    troopIds: [],
    safeZones: [],
    fieldSpawns: [],
    events: [],
  };

  // 북쪽 유적 입구 돌계단(5×2) + 좌우 고대 원주(1×4) + 야영지 모닥불·보급 상자·칼 꽂은 통(상자와 2칸 띄워 겹침 0!)
  stampKit(map, tileset, "bd-mpart-stairs", 7, 1);
  stampKit(map, tileset, "bd-prop-column_monument", 5, 0);
  stampKit(map, tileset, "bd-prop-column_monument", 13, 0);
  stampKit(map, tileset, "bd-pick-mining-valley-crates", 4, 5);
  stampKit(map, tileset, "bd-prop-sword_barrel", 10, 5);
  stampKit(map, tileset, "bd-out-hay-barrels", 12, 4);
  stampKit(map, tileset, "bd-pick-snowfield-bonfire", 11, 9);
  stampKit(map, tileset, "bd-pick-aqueduct-sewer-brazier", 6, 3);
  stampKit(map, tileset, "bd-pick-aqueduct-sewer-brazier", 12, 3);

  return map;
}

function buildCorridorDungeonMap(template: GameMap, tileset: TilesetDef | undefined): GameMap {
  if (!tileset) {
    return { ...structuredClone(template), id: "map_warden_corridor", name: "2. 봉인된 석조 회랑", actionCombat: true };
  }
  const composed = composeDungeon(tileset, {
    type: "catacomb",
    seed: 11,
    rooms: [
      { id: "entry", kind: "entrance", x: 6, y: 13, w: 8, h: 5 },
      { id: "hall", kind: "hall", x: 4, y: 4, w: 12, h: 6 },
    ],
    links: [["entry", "hall"]],
  });

  const lowerTiles = composed.lower.slice();
  const upperTiles = composed.upper.slice();
  // 시공기가 자동 배치한 내려가는 계단(stairsDown)은 우리는 북쪽 봉인 석문(iprop:door-stone-gate)을 쓰므로 일반 바닥 타일로 덮는다.
  if (composed.stairsDown) {
    const floorSample = lowerTiles[9 * composed.width + 7]!;
    lowerTiles[composed.stairsDown.y * composed.width + composed.stairsDown.x] = floorSample;
    upperTiles[composed.stairsDown.y * composed.width + composed.stairsDown.x] = -1;
  }
  // 상단 제압 배너 및 북쪽 석문 전방(y=6..11, x=2..14)의 소품을 깔끔히 비워 배너·석문 시인성을 확보한다.
  for (let y = 6; y <= 11; y += 1) {
    for (let x = 2; x <= 14; x += 1) {
      if (y <= 7 || (x >= 5 && x <= 10)) {
        upperTiles[y * composed.width + x] = -1;
      }
    }
  }
  for (let y = 16; y <= 18; y += 1) {
    for (let x = 6; x <= 10; x += 1) {
      upperTiles[y * composed.width + x] = -1;
    }
  }

  const map: GameMap = {
    ...structuredClone(template),
    id: "map_warden_corridor",
    name: "2. 봉인된 석조 회랑",
    mapRole: "dungeon",
    width: composed.width,
    height: composed.height,
    lowerTiles,
    upperTiles,
    actionCombat: true,
    encounterRate: 0,
    encounterTable: [],
    troopIds: [],
    safeZones: [],
    fieldSpawns: [],
    events: [],
  };
  // 북쪽 뒷벽 중앙(x=7..8, y=4..5)의 상층 벽 타일과 인접 횃불(x=9)을 비우고 하층 바닥을 깔아,
  // 2×3 고대 유적 봉인 석문(iprop:door-ruin-sealed)이 횃불 간섭 없이 벽면 안에 밀착 매립되고 개방 시 실제로 걸어 들어갈 수 있게 한다.
  const corridorFloorSample = lowerTiles[7 * composed.width + 8]!;
  lowerTiles[5 * composed.width + 7] = corridorFloorSample;
  lowerTiles[5 * composed.width + 8] = corridorFloorSample;
  upperTiles[4 * composed.width + 7] = -1;
  upperTiles[4 * composed.width + 8] = -1;
  upperTiles[4 * composed.width + 9] = -1;
  upperTiles[5 * composed.width + 7] = -1;
  upperTiles[5 * composed.width + 8] = -1;
  upperTiles[5 * composed.width + 9] = -1;
  // 하단 입구 방 벽면의 자동 계단 홈(stairsUp)도 옆 벽돌 타일로 매끈하게 마감한다(귀환은 바닥 해치 iprop:interior-cellar-hatch 담당).
  if (composed.stairsUp) {
    const sx = composed.stairsUp.x;
    const sy = composed.stairsUp.y;
    const refX = Math.max(6, sx - 2);
    for (const row of [sy - 2, sy - 1, sy]) {
      if (row >= 0 && row < composed.height) {
        lowerTiles[row * composed.width + sx] = lowerTiles[row * composed.width + refX]!;
        upperTiles[row * composed.width + sx] = upperTiles[row * composed.width + refX]!;
      }
    }
  }
  return map;
}

function buildSanctumBossDungeonMap(template: GameMap, tileset: TilesetDef | undefined): GameMap {
  if (!tileset) {
    return { ...structuredClone(template), id: "map_warden_sanctum", name: "3. 심층 제단: 골룡 아바돈", actionCombat: true };
  }
  const composed = composeDungeon(tileset, {
    type: "temple",
    seed: 23,
    rooms: [{ id: "boss", kind: "boss", x: 3, y: 4, w: 14, h: 11 }],
  });

  const lowerTiles = composed.lower.slice();
  const upperTiles = composed.upper.slice();
  const floorSample = lowerTiles[10 * composed.width + 4]!;
  if (composed.stairsDown) {
    lowerTiles[composed.stairsDown.y * composed.width + composed.stairsDown.x] = floorSample;
    upperTiles[composed.stairsDown.y * composed.width + composed.stairsDown.x] = -1;
  }
  // 중앙 교전장 전체(x=2..15, y=6..16)의 파란 모자이크·구형 제단·HUD 아래에 걸리는 좌상단 뼈 조각/좌하단 기둥/하단 단색 패치를 모두 사암 바닥으로 정돈한다.
  for (let y = 6; y <= 16; y += 1) {
    for (let x = 2; x <= 15; x += 1) {
      lowerTiles[y * composed.width + x] = floorSample;
      upperTiles[y * composed.width + x] = -1;
    }
  }

  const map: GameMap = {
    ...structuredClone(template),
    id: "map_warden_sanctum",
    name: "3. 심층 제단: 골룡 아바돈",
    mapRole: "dungeon",
    width: composed.width,
    height: composed.height,
    lowerTiles,
    upperTiles,
    actionCombat: true,
    encounterRate: 0,
    encounterTable: [],
    troopIds: [],
    safeZones: [],
    fieldSpawns: [],
    events: [],
  };
  // 보스 HUD(상단)·액션 HUD(좌하단) 및 중앙 성배 제단(9,8)과 전혀 겹치지 않는 중상단 좌우(6,9 · 12,9)에 대칭 화로를 놓는다.
  stampKit(map, tileset, "bd-pick-aqueduct-sewer-brazier", 6, 9);
  stampKit(map, tileset, "bd-pick-aqueduct-sewer-brazier", 12, 9);
  return map;
}

function makeDirectEnemyEvent(spec: {
  readonly id: string;
  readonly name: string;
  readonly x: number;
  readonly y: number;
  readonly enemyId: string;
  readonly spriteId: string;
  readonly characterIndex: number;
  readonly speed?: 1 | 2 | 3 | 4 | 5 | 6;
  readonly stationary?: boolean;
  readonly onDefeatSwitchId?: string;
}): GameEvent {
  const fightPage: EventPage = {
    id: `${spec.id}_p1`,
    name: "실시간 교전",
    conditions: [],
    graphic: {
      sprite: { type: "bundled", id: spec.spriteId },
      direction: "down",
      pattern: charsetFrameIndex({ characterIndex: spec.characterIndex, direction: "down", pattern: 1 }),
    },
    trigger: { kind: "action" },
    priority: "same",
    actionEnemy: {
      enemyId: spec.enemyId,
      onDefeatSelfSwitch: "A",
      ...(spec.onDefeatSwitchId ? { onDefeatSwitchId: spec.onDefeatSwitchId } : {}),
    },
    movement: spec.stationary
      ? { type: "fixed", speed: 3, frequency: 3 }
      : { type: "approach", speed: spec.speed ?? 4, frequency: 5, sightRange: 8 },
    commands: [],
  };
  const deadPage: EventPage = {
    id: `${spec.id}_p2`,
    name: "처치됨",
    conditions: [{ kind: "selfSwitch", key: "A", value: true }],
    graphic: { transparent: true },
    trigger: { kind: "action" },
    priority: "below",
    overlapForbidden: false,
    movement: { type: "fixed", speed: 3, frequency: 3 },
    commands: [],
  };
  return {
    id: spec.id,
    name: spec.name,
    x: spec.x,
    y: spec.y,
    trigger: { kind: "action" },
    commands: [],
    pages: [fightPage, deadPage],
  };
}

export function createRuinsWardenActionGameProject(options?: { readonly ruleset?: ActionCombatRuleset }): Project {
  const isSouls = options?.ruleset === "soulslike";
  const project = createBlankProject({ tilesetIds: [DEFAULT_TILESET_ID] });
  delete project.system.opening;
  project.meta.title = isSouls
    ? "고대 유적의 파수꾼 — 소울라이크 하드코어"
    : "고대 유적의 파수꾼: 세 개의 무기";
  if (project.system.titleScreen) {
    project.system.titleScreen.title = isSouls ? "고대 유적의 파수꾼: 심연의 불씨" : "고대 유적의 파수꾼";
  }
  project.system.genre = "action-rpg";
  project.system.companions = isSouls ? { fromParty: false } : { fromParty: true, gap: 2, formation: "line" };
  project.system.actionCombat = isSouls
    ? applyActionRuleset({ enabled: true, allies: false }, "soulslike")
    : normalizeActionCombatConfig({
        enabled: true,
        allies: true,
        playerIframesMs: 550,
        swingCooldownMs: 280,
        dodgeStaminaCost: 20,
        dodgeIframesMs: 320,
        guardDamageReductionPercent: 60,
        guardStaminaDrainPerSec: 16,
        hitstopMs: 70,
        hurtHitstopMs: 110,
        cameraShakePercent: 105,
        parryWindowMs: 170,
        counterMultiplier: 1.55,
        knockbackScale: 1.1,
        staminaRegenPerSec: 24,
        swingStaminaCost: 8,
        hud: { hearts: true, stamina: true, enemyHpBars: "always" },
      });

  while (project.switches.length < 2) {
    const idx = project.switches.length + 1;
    project.switches.push({ id: `sw_000${idx}`, name: "" });
  }
  const corridorClearSwitchId = project.switches[0]!.id;
  project.switches[0]!.name = "회랑 전멸 봉인 해제";
  const bossDefeatedSwitchId = project.switches[1]!.id;
  project.switches[1]!.name = "심층 보스 아바돈 격파";

  // 액터 2인 구성: 선두 아렌(Actor1 전투 시트) + 동료 리나(Scarloxy 2.5등신 분리형 무기 피벗)
  const lead = project.database.actors[0]!;
  lead.name = "아렌";
  lead.parameterCurves = linearCurves(
    { maxHp: 280, maxMp: 75, attack: 26, defense: 11, mind: 20, agility: 18 },
    { maxHp: 990, maxMp: 240, attack: 115, defense: 62, mind: 88, agility: 86 },
  );

  const companion: ActorRecord = {
    ...structuredClone(lead),
    id: "actor_lina_spear",
    name: "리나",
    characterResourceId: "oprn-charset-scarloxy-people1",
    characterIndex: 1,
    parameterCurves: linearCurves(
      { maxHp: 250, maxMp: 80, attack: 24, defense: 9, mind: 22, agility: 22 },
      { maxHp: 880, maxMp: 250, attack: 108, defense: 54, mind: 92, agility: 95 },
    ),
  };
  project.database.actors = [lead, companion, ...project.database.actors.slice(1)];
  project.system.startActorIds = [lead.id, companion.id];

  const cls = project.database.classes.find((c) => c.id === lead.classId);
  const weaponTemplate = project.database.equipment.find((e) => e.slot === "weapon") ?? project.database.equipment[0]!;
  const shieldTemplate = project.database.equipment.find((e) => e.slot === "shield") ?? project.database.equipment[0]!;

  const addWeapon = (
    id: string,
    name: string,
    description: string,
    iconId: string,
    attack: number,
    price: number,
    twoHanded: boolean,
    actionWeapon: ActionWeaponProfile,
  ): void => {
    const rec: EquipmentRecord = {
      ...structuredClone(weaponTemplate),
      id,
      name,
      description,
      price,
      twoHanded,
      slot: "weapon",
      imageResourceId: iconId,
      iconResourceId: iconId,
      statBonuses: { ...weaponTemplate.statBonuses, attack },
      equippableActorIds: [lead.id, companion.id],
      equippableClassIds: [lead.classId],
      actionWeapon,
    };
    const idx = project.database.equipment.findIndex((e) => e.id === id);
    if (idx >= 0) project.database.equipment[idx] = rec;
    else project.database.equipment.push(rec);
    if (cls && !cls.equipmentPermissions.equipmentIds.includes(id)) {
      cls.equipmentPermissions.equipmentIds.push(id);
    }
    project.session.inventory[id] = 2;
  };

  addWeapon(
    "eq_warden_sword",
    "화염 룬검",
    "붉은 화염 룬이 새겨진 한손 도검입니다. 빠른 3연타 베기와 안정적인 패링 반격에 특화되어 있습니다.",
    "cc0-jetrel-gen-sword-flame",
    22,
    380,
    false,
    {
      archetype: "sword",
      swingRange: 1,
      swingCooldownMs: 250,
      swingDamageBonus: 4,
      finisherMultiplier: 1.45,
      knockbackScale: 1.15,
      poiseDamage: 14,
    },
  );
  addWeapon(
    "eq_warden_spear",
    "강철 장창",
    "2칸 전방을 직선으로 꿰뚫는 장병기입니다. 근접 적의 사거리 밖에서 안전하게 찌를 수 있습니다.",
    "cc0-jetrel-gen-spear-iron",
    21,
    420,
    true,
    {
      archetype: "spear",
      swingRange: 2,
      swingCooldownMs: 270,
      swingDamageBonus: 3,
      finisherMultiplier: 1.5,
      knockbackScale: 1.05,
      poiseDamage: 15,
      visualScale: 1.15,
    },
  );
  addWeapon(
    "eq_warden_axe",
    "파쇄 대형도끼",
    "두 손으로 크게 휘둘러 거대 보스의 체간(Poise)을 단숨에 무너뜨리고 강하게 밀쳐내는 중량 양손 도끼입니다.",
    "cc0-jetrel-gen-axe-great",
    30,
    560,
    true,
    {
      archetype: "heavy",
      swingRange: 1,
      swingCooldownMs: 360,
      swingDamageBonus: 9,
      finisherMultiplier: 1.75,
      knockbackScale: 1.6,
      poiseDamage: 28,
      visualScale: 1.2,
    },
  );
  addWeapon(
    "eq_warden_bow",
    "사냥꾼 장궁",
    "6칸 밖의 표적을 원거리 화살 투사체로 연속 타격하는 유적 파수꾼의 양손 장궁입니다.",
    "cc0-jetrel-gen-bow-long",
    19,
    440,
    true,
    {
      archetype: "ranged",
      swingRange: 6,
      swingCooldownMs: 270,
      swingDamageBonus: 3,
      finisherMultiplier: 1.35,
      knockbackScale: 0.7,
      poiseDamage: 10,
    },
  );

  const shieldRec: EquipmentRecord = {
    ...structuredClone(shieldTemplate),
    id: "eq_warden_shield",
    name: "수호자의 방패",
    description: "적의 강타를 막아내고 저스트 패링으로 반격 기회를 여는 파수꾼의 철제 방패입니다.",
    price: 320,
    slot: "shield",
    imageResourceId: "cc0-jetrel-gen-shield-iron",
    iconResourceId: "cc0-jetrel-gen-shield-iron",
    statBonuses: { ...shieldTemplate.statBonuses, defense: 10 },
    equippableActorIds: [lead.id, companion.id],
    equippableClassIds: [lead.classId],
  };
  project.database.equipment.push(shieldRec);
  if (cls && !cls.equipmentPermissions.equipmentIds.includes(shieldRec.id)) {
    cls.equipmentPermissions.equipmentIds.push(shieldRec.id);
  }
  project.session.inventory[shieldRec.id] = 2;

  lead.initialEquipment = { ...lead.initialEquipment, weapon: "eq_warden_sword", shield: "eq_warden_shield" };
  companion.initialEquipment = { ...companion.initialEquipment, weapon: "eq_warden_spear", shield: "eq_warden_shield" };

  // 액션 스킬 3종(1: 화염탄 홀드 차지 지원 · 2: 섬광돌진 · 3: 빙결덫)
  const skillTemplate = project.database.skills[0]!;
  const addSkill = (id: string, name: string, mpFlat: number, actionSkill: ActionSkillProfile): void => {
    const rec: SkillRecord = {
      ...structuredClone(skillTemplate),
      id,
      name,
      mpCost: { flat: mpFlat, percentMax: 0 },
      actionSkill,
    };
    const idx = project.database.skills.findIndex((s) => s.id === id);
    if (idx >= 0) project.database.skills[idx] = rec;
    else project.database.skills.push(rec);
  };
  addSkill("sk_warden_firebolt", "화염탄", 3, {
    kind: "projectile",
    damage: 28,
    range: 8,
    speedTilesPerSec: 11,
    cooldownMs: 420,
    chargeTiers: [
      { holdMs: 350, multiplier: 1.6 },
      { holdMs: 800, multiplier: 2.3 },
    ],
  });
  addSkill("sk_warden_dash", "섬광돌진", 4, {
    kind: "dash",
    damage: 34,
    range: 3,
    speedTilesPerSec: 14,
    cooldownMs: 680,
  });
  addSkill("sk_warden_trap", "빙결덫", 4, {
    kind: "trap",
    damage: 24,
    range: 2,
    durationMs: 7000,
    cooldownMs: 800,
    fieldStatus: { kind: "slow", durationMs: 4000 },
  });

  // 보스 전용 고위력 스킬 2종(플레이어 스킬명과 중복되지 않고, 자료집 전투 몬스터 난이도 시뮬레이터에서도 진짜 보스 위협도가 나오도록 설계)
  const addBossTurnSkill = (id: string, name: string, power: number): void => {
    const rec: SkillRecord = {
      ...structuredClone(skillTemplate),
      id,
      name,
      power,
      variance: 10,
      hitRate: 100,
      mpCost: { flat: 0, percentMax: 0 },
      scope: "allEnemies",
      effect: {
        kind: "damage",
        statistic: "attack",
        affects: "hp",
      },
    };
    const idx = project.database.skills.findIndex((s) => s.id === id);
    if (idx >= 0) project.database.skills[idx] = rec;
    else project.database.skills.push(rec);
  };
  addBossTurnSkill("sk_boss_soulbreath", "심연 영혼포", 42);
  addBossTurnSkill("sk_boss_boneshatter", "골룡 파쇄격", 58);

  const starterSkills = [
    { level: 1, skillId: "sk_warden_firebolt" },
    { level: 1, skillId: "sk_warden_dash" },
    { level: 1, skillId: "sk_warden_trap" },
  ];
  lead.learnedSkills = starterSkills;
  companion.learnedSkills = starterSkills;

  const enemyAction = (
    skillId: string,
    priority: number,
    condition: import("../types").EnemyActionCondition = { kind: "always" },
  ): import("../types").EnemyActionPattern => ({
    skillId,
    priority,
    condition,
    switchOnAfterAction: { enabled: false },
    switchOffAfterAction: { enabled: false },
  });

  // 몬스터 5종 — 모든 몬스터에 정규 walkChip + 행동 패턴(actions) + 실시간 actionProfile 을 함께 저작하여
  // 에디터 자료집 미리보기·난이도 게이지·런타임 필드 보행 칩이 100% 일치한다.
  const campSlime = normalizeEnemyRecord({
    id: "enemy_camp_slime",
    name: "연습용 허수아비 슬라임",
    level: 1,
    walkChip: { characterResourceId: "tex_easyrpg_charset_monster1", characterIndex: 0 },
    stats: { maxHp: 180, maxMp: 0, attack: 10, defense: 3, mind: 6, agility: 8 },
    rewards: { exp: 12, gold: 10, dropRatePercent: 0 },
    actions: [enemyAction(DEFAULT_SKILL_ID, 50)],
    actionProfile: {
      aggroRange: 1,
      moveIntervalMs: 800,
      knockbackResist: 1,
      attack: { kind: "melee", shape: "arc", windupMs: 650, recoverMs: 520, damage: 8, range: 1, cooldownMs: 1600 },
    },
  });
  const ruinSentry = normalizeEnemyRecord({
    id: "enemy_ruin_sentry",
    name: "유적 망자 기사",
    level: 4,
    walkChip: { characterResourceId: "tex_oprn_charset_undead2", characterIndex: 1 },
    stats: { maxHp: 76, maxMp: 0, attack: 26, defense: 8, mind: 8, agility: 13 },
    rewards: { exp: 25, gold: 20, dropRatePercent: 0 },
    actions: [enemyAction(DEFAULT_SKILL_ID, 50)],
    actionProfile: {
      aggroRange: 7,
      moveIntervalMs: 430,
      attack: { kind: "melee", shape: "arc", windupMs: 520, recoverMs: 420, damage: 14, range: 1, cooldownMs: 1050 },
    },
  });
  const ruinCaster = normalizeEnemyRecord({
    id: "enemy_ruin_caster",
    name: "고대 해골 마도사",
    level: 5,
    walkChip: { characterResourceId: "tex_easyrpg_charset_monster1", characterIndex: 6 },
    stats: { maxHp: 60, maxMp: 30, attack: 22, defense: 5, mind: 28, agility: 12 },
    rewards: { exp: 28, gold: 24, dropRatePercent: 0 },
    skillIds: ["sk_warden_firebolt"],
    actions: [
      enemyAction("sk_warden_firebolt", 65),
      enemyAction(DEFAULT_SKILL_ID, 45),
    ],
    actionProfile: {
      aggroRange: 9,
      moveIntervalMs: 500,
      attack: { kind: "projectile", windupMs: 500, recoverMs: 420, damage: 13, range: 7, cooldownMs: 1200, projectileSpeedTilesPerSec: 7 },
    },
  });
  const frostWolf = normalizeEnemyRecord({
    id: "enemy_frost_wolf",
    name: "서리 송곳니 늑대",
    level: 2,
    walkChip: { characterResourceId: "tex_easyrpg_charset_monster10", characterIndex: 1 },
    stats: { maxHp: 68, maxMp: 0, attack: 32, defense: 6, mind: 10, agility: 22 },
    rewards: { exp: 30, gold: 25, dropRatePercent: 0 },
    skillIds: ["sk_warden_dash"],
    actions: [
      enemyAction("sk_warden_dash", 65),
      enemyAction(DEFAULT_SKILL_ID, 50),
    ],
    actionProfile: {
      aggroRange: 8,
      moveIntervalMs: 340,
      attack: { kind: "melee", shape: "arc", windupMs: 430, recoverMs: 360, damage: 13, range: 1, cooldownMs: 920 },
      extraAttacks: [
        { kind: "dash", windupMs: 520, recoverMs: 440, damage: 16, range: 3, cooldownMs: 1450 },
      ],
    },
  });
  const bossAbaddon = normalizeEnemyRecord({
    id: "enemy_boss_abaddon",
    name: "골룡 아바돈",
    level: 3,
    stats: { maxHp: 420, maxMp: 160, attack: 68, defense: 18, mind: 64, agility: 26 },
    rewards: { exp: 260, gold: 350, dropRatePercent: 0 },
    skillIds: ["sk_boss_soulbreath", "sk_boss_boneshatter"],
    actions: [
      enemyAction("sk_boss_soulbreath", 65),
      enemyAction(DEFAULT_SKILL_ID, 45),
      enemyAction("sk_boss_boneshatter", 85, { kind: "hp", minPercent: 0, maxPercent: 55 }),
    ],
    actionProfile: isSouls
      ? {
          boss: true,
          bossTitle: "심층 제단의 불멸 골룡",
          maxPoise: 96,
          phaseThresholds: [60, 28],
          knockbackResist: 1,
          aggroRange: 12,
          moveIntervalMs: 350,
          attack: {
            kind: "melee",
            shape: "arc",
            windupMs: 520,
            recoverMs: 480,
            damage: 38,
            range: 1,
            cooldownMs: 920,
            lungeTiles: 1,
            turnTrackingRatio: 0.6,
            comboNextIndex: 1,
          },
          extraAttacks: [
            {
              kind: "melee",
              shape: "circle",
              windupMs: 680,
              recoverMs: 680,
              damage: 52,
              range: 2,
              cooldownMs: 1320,
              lungeTiles: 1,
              delayFeint: true,
            },
            {
              kind: "projectile",
              windupMs: 400,
              recoverMs: 460,
              damage: 42,
              range: 9,
              cooldownMs: 1080,
              projectileSpeedTilesPerSec: 10,
              healPunish: true,
            },
            {
              kind: "dash",
              hpBelowPercent: 60,
              windupMs: 470,
              recoverMs: 580,
              damage: 48,
              range: 4,
              cooldownMs: 1220,
              healPunish: true,
            },
          ],
        }
      : {
          boss: true,
          bossTitle: "심층 제단의 불멸 골룡",
          maxPoise: 44,
          phaseThresholds: [55],
          knockbackResist: 0.95,
          aggroRange: 11,
          moveIntervalMs: 410,
          attack: { kind: "melee", shape: "arc", windupMs: 560, recoverMs: 460, damage: 18, range: 1, cooldownMs: 1020 },
          extraAttacks: [
            { kind: "melee", shape: "circle", windupMs: 680, recoverMs: 520, damage: 22, range: 2, cooldownMs: 1380, hpBelowPercent: 55 },
            { kind: "projectile", windupMs: 480, recoverMs: 380, damage: 15, range: 8, cooldownMs: 1120, projectileSpeedTilesPerSec: 8 },
          ],
        },
  });
  project.database.enemies.push(campSlime, ruinSentry, ruinCaster, frostWolf, bossAbaddon);

  // 맵 3장 구성 (1. 유적 입구 야영지 · 2. 3/4 지하묘지 회랑 · 3. 3/4 심층 신전 제단)
  const baseMap = project.maps[project.startMapId]!;
  const tileset = project.tilesets[baseMap.tilesetId];

  const campMap = buildOutdoorCampMap(baseMap, tileset);
  const corridorMap = buildCorridorDungeonMap(baseMap, tileset);
  corridorMap.actionArena = {
    onClearSwitchId: corridorClearSwitchId,
    clearBannerText: "회랑 제압 완료 — 북쪽 심층 제단 석문이 열렸다!",
  };
  const sanctumMap = buildSanctumBossDungeonMap(baseMap, tileset);
  sanctumMap.actionArena = {
    onClearSwitchId: bossDefeatedSwitchId,
    clearBannerText: "불멸 골룡 아바돈 토벌 — 심층 제단 봉인 해제!",
    ...(isSouls ? { fogGate: true, bonfire: { x: 9, y: 15 } } : {}),
  };

  // Map 1 이벤트: 대장장이 안내 · 무기 보급 상자(iprop:treasure-chest) · 연습 슬라임 · 북쪽 유적 계단 진입
  campMap.events = [
    {
      id: "ev_camp_blacksmith",
      name: "노련한 대장장이",
      x: 11,
      y: 6,
      trigger: { kind: "action" },
      commands: [],
      pages: [
        {
          id: "ev_camp_blacksmith_p1",
          name: "안내",
          conditions: [],
          graphic: {
            sprite: { type: "bundled", id: "tex_oprn_charset_fantasy_people1" },
            direction: "down",
            pattern: charsetFrameIndex({ characterIndex: 2, direction: "down", pattern: 1 }),
          },
          trigger: { kind: "action" },
          priority: "same",
          movement: { type: "fixed", speed: 3, frequency: 3 },
          commands: [
            {
              kind: "text",
              speaker: "대장장이 하츠",
              body: "파수꾼이여! 북쪽 돌계단 아래 석조 회랑의 마물을 소탕하면 심층 제단의 석문이 열리네.\n[Z/Space] 공격 · [Shift] 회피 · [C] 패링/가드 · [1·2·3] 스킬 · [V] 리나 교대!",
            },
            {
              kind: "text",
              speaker: "대장장이 하츠",
              body: "옆 무기 보급 상자를 열면 검·장창·대형도끼·장궁으로 즉시 바꿔 낄 수 있고, 테스트 중 [F8]을 누르면 역경직·패링 허용창·판정칸을 실시간 조절할 수 있다네!",
            },
          ],
        },
      ],
    },
    {
      id: "ev_camp_weapon_rack",
      name: "무기 보급 상자",
      x: 8,
      y: 5,
      trigger: { kind: "action" },
      commands: [],
      pages: [
        {
          id: "ev_camp_weapon_rack_p1",
          name: "무기 선택",
          conditions: [],
          graphic: {
            sprite: { type: "bundled", id: "iprop:treasure-chest" },
            direction: "down",
            pattern: 0,
          },
          trigger: { kind: "action" },
          priority: "same",
          movement: { type: "fixed", speed: 3, frequency: 3 },
          commands: [
            { kind: "showAnimation", target: { eventId: "ev_camp_weapon_rack" }, animationId: propFxId("treasure-chest"), wait: false },
            { kind: "text", body: "원정대 무기 보급 상자다. 장비할 주무기를 골라 손맛을 비교해 보자!" },
            {
              kind: "choices",
              prompt: "장착할 무기를 고르세요",
              cancelBehavior: "branch",
              cancelBranch: [],
              options: [
                {
                  text: "화염 룬검 (균형 3연타 베기)",
                  branch: [
                    { kind: "changeEquipment", actorId: lead.id, slot: "weapon", equipmentId: "eq_warden_sword" },
                    { kind: "text", body: "화염 룬검을 장착했다! 빠른 3연타 콤보와 안정적인 패링 반격이 가능하다." },
                  ],
                },
                {
                  text: "강철 장창 (2칸 관통 + 끝거리 치명타)",
                  branch: [
                    { kind: "changeEquipment", actorId: lead.id, slot: "weapon", equipmentId: "eq_warden_spear" },
                    { kind: "text", body: "강철 장창을 장착했다! 2칸 밖 안전한 거리에서 치명타 찌르기가 들어간다." },
                  ],
                },
                {
                  text: "파쇄 대형도끼 (고중량 벽격돌 + 보스 체간 분쇄)",
                  branch: [
                    { kind: "changeEquipment", actorId: lead.id, slot: "weapon", equipmentId: "eq_warden_axe" },
                    { kind: "text", body: "파쇄 대형도끼를 장착했다! 강한 넉백 벽격돌과 보스 체간(Poise) 감쇄에 특화되어 있다." },
                  ],
                },
                {
                  text: "사냥꾼 장궁 (6칸 원거리 화살 연사)",
                  branch: [
                    { kind: "changeEquipment", actorId: lead.id, slot: "weapon", equipmentId: "eq_warden_bow" },
                    { kind: "text", body: "사냥꾼 장궁을 장착했다! 거리를 벌리고 원거리 화살로 견제할 수 있다." },
                  ],
                },
              ],
            },
          ],
        },
      ],
    },
    makeDirectEnemyEvent({
      id: "ev_camp_slime",
      name: campSlime.name,
      x: 13,
      y: 8,
      enemyId: campSlime.id,
      spriteId: "tex_easyrpg_charset_monster1",
      characterIndex: 0,
      speed: 3,
      stationary: true,
    }),
    {
      id: "ev_camp_to_corridor_ll",
      name: "회랑 진입 계단(좌)",
      x: 8,
      y: 2,
      trigger: { kind: "playerTouch" },
      commands: [],
      pages: [
        {
          id: "ev_camp_to_corridor_ll_p1",
          name: "회랑으로",
          conditions: [],
          graphic: { transparent: true },
          trigger: { kind: "playerTouch" },
          priority: "below",
          overlapForbidden: false,
          movement: { type: "fixed", speed: 3, frequency: 3 },
          commands: [{ kind: "transfer", mapId: corridorMap.id, x: 7, y: 17, direction: "up" }],
        },
      ],
    },
    {
      id: "ev_camp_to_corridor_l",
      name: "회랑 진입 계단",
      x: 9,
      y: 2,
      trigger: { kind: "playerTouch" },
      commands: [],
      pages: [
        {
          id: "ev_camp_to_corridor_l_p1",
          name: "회랑으로",
          conditions: [],
          graphic: { transparent: true },
          trigger: { kind: "playerTouch" },
          priority: "below",
          overlapForbidden: false,
          movement: { type: "fixed", speed: 3, frequency: 3 },
          commands: [{ kind: "transfer", mapId: corridorMap.id, x: 7, y: 17, direction: "up" }],
        },
      ],
    },
    {
      id: "ev_camp_to_corridor_r",
      name: "회랑 진입 계단(우)",
      x: 10,
      y: 2,
      trigger: { kind: "playerTouch" },
      commands: [],
      pages: [
        {
          id: "ev_camp_to_corridor_r_p1",
          name: "회랑으로",
          conditions: [],
          graphic: { transparent: true },
          trigger: { kind: "playerTouch" },
          priority: "below",
          overlapForbidden: false,
          movement: { type: "fixed", speed: 3, frequency: 3 },
          commands: [{ kind: "transfer", mapId: corridorMap.id, x: 7, y: 17, direction: "up" }],
        },
      ],
    },
  ];

  // Map 2 이벤트: 망자 기사·해골 마도사·서리 늑대 3종 + 북쪽 봉인 석문(iprop:door-ruin-sealed: 닫힘 pattern 0 -> 열림 pattern 4!)
  corridorMap.events = [
    makeDirectEnemyEvent({
      id: "ev_corridor_sentry",
      name: ruinSentry.name,
      x: 5,
      y: 7,
      enemyId: ruinSentry.id,
      spriteId: "tex_oprn_charset_undead2",
      characterIndex: 1,
      speed: 4,
    }),
    makeDirectEnemyEvent({
      id: "ev_corridor_caster",
      name: ruinCaster.name,
      x: 10,
      y: 8,
      enemyId: ruinCaster.id,
      spriteId: "tex_easyrpg_charset_monster1",
      characterIndex: 6,
      speed: 3,
    }),
    makeDirectEnemyEvent({
      id: "ev_corridor_wolf",
      name: frostWolf.name,
      x: 7,
      y: 8,
      enemyId: frostWolf.id,
      spriteId: "tex_easyrpg_charset_monster10",
      characterIndex: 1,
      speed: 5,
    }),
    {
      id: "ev_corridor_sealed_gate",
      name: "심층 봉인 석문",
      x: 8,
      y: 5,
      trigger: { kind: "action" },
      commands: [],
      pages: [
        {
          id: "ev_corridor_gate_locked",
          name: "봉인된 유적 석문",
          conditions: [],
          graphic: {
            sprite: { type: "bundled", id: "iprop:door-ruin-sealed" },
            direction: "down",
            pattern: 0,
          },
          trigger: { kind: "action" },
          priority: "same",
          movement: { type: "fixed", speed: 3, frequency: 3 },
          commands: [
            { kind: "text", body: "고대 황금 인장이 새겨진 육중한 석문이 심층 제단 통로를 가로막고 있다. 회랑 안의 수호 마물들을 모두 쓰러뜨려야 열린다!" },
          ],
        },
        {
          id: "ev_corridor_gate_open",
          name: "열린 심층 석문 통로",
          conditions: [{ kind: "switch", switchId: corridorClearSwitchId, value: true }],
          graphic: {
            sprite: { type: "bundled", id: "iprop:door-ruin-sealed" },
            direction: "down",
            pattern: 4,
          },
          trigger: { kind: "playerTouch" },
          priority: "below",
          overlapForbidden: false,
          movement: { type: "fixed", speed: 3, frequency: 3 },
          commands: [{ kind: "transfer", mapId: sanctumMap.id, x: 9, y: 15, direction: "up" }],
        },
      ],
    },
    {
      id: "ev_corridor_to_camp",
      name: "야영지 귀환 해치",
      x: 10,
      y: 16,
      trigger: { kind: "playerTouch" },
      commands: [],
      pages: [
        {
          id: "ev_corridor_to_camp_p1",
          name: "귀환",
          conditions: [],
          graphic: {
            sprite: { type: "bundled", id: "iprop:interior-cellar-hatch" },
            direction: "down",
            pattern: 4,
          },
          trigger: { kind: "playerTouch" },
          priority: "below",
          overlapForbidden: false,
          movement: { type: "fixed", speed: 3, frequency: 3 },
          commands: [{ kind: "transfer", mapId: campMap.id, x: 9, y: 3, direction: "down" }],
        },
      ],
    },
  ];

  // Map 3 이벤트: 3×3 거대 보스 골룡 아바돈(해골 드래곤 슬롯 #1!) + 격파 후 제단 위에 강림하는 태고의 성배 제단(iprop:sky-seal-altar) + 남쪽 귀환
  sanctumMap.events = [
    {
      id: "ev_sanctum_boss_abaddon",
      name: bossAbaddon.name,
      x: 8,
      y: 10,
      trigger: { kind: "action" },
      commands: [],
      pages: [
        {
          id: "ev_sanctum_boss_fight",
          name: "보스 교전",
          conditions: [],
          graphic: giantBossPageGraphic(1, "down", "tex_oprn_boss_charset_undead1"),
          footprint: GIANT_BOSS_FOOTPRINT,
          passRows: GIANT_BOSS_PASS_ROWS,
          trigger: { kind: "action" },
          priority: "same",
          actionEnemy: {
            enemyId: bossAbaddon.id,
            boss: true,
            onDefeatSelfSwitch: "A",
            onDefeatSwitchId: bossDefeatedSwitchId,
          },
          movement: { type: "approach", speed: 3, frequency: 5, sightRange: 11 },
          commands: [],
        },
        {
          id: "ev_sanctum_boss_dead",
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
    {
      id: "ev_sanctum_chalice",
      name: "태고의 봉인 제단",
      x: 9,
      y: 8,
      trigger: { kind: "action" },
      commands: [],
      pages: [
        {
          id: "ev_sanctum_chalice_sealed",
          name: "봉인 중",
          conditions: [],
          graphic: { transparent: true },
          trigger: { kind: "action" },
          priority: "below",
          overlapForbidden: false,
          movement: { type: "fixed", speed: 3, frequency: 3 },
          commands: [],
        },
        {
          id: "ev_sanctum_chalice_appear",
          name: "각성한 봉인 제단",
          conditions: [{ kind: "switch", switchId: bossDefeatedSwitchId, value: true }],
          graphic: {
            sprite: { type: "bundled", id: "iprop:sky-seal-altar" },
            direction: "down",
            pattern: 4,
          },
          trigger: { kind: "action" },
          priority: "same",
          movement: { type: "fixed", speed: 3, frequency: 3 },
          commands: [
            { kind: "showAnimation", target: { eventId: "ev_sanctum_chalice" }, animationId: propFxId("sky-seal-altar"), wait: false },
            { kind: "recoverAll" },
            {
              kind: "text",
              speaker: "리나",
              body: "해냈어, 아렌! 불멸의 골룡 아바돈이 쓰러지고 제단 위에 태고의 봉인 빛이 깨어났어!",
            },
            {
              kind: "text",
              body: "★ 『고대 유적의 파수꾼: 세 개의 무기』 클리어! ★\n에디터의 [전투 화면] · [아이템·장비] · [전투 몬스터] 탭이나 실시간 [손맛 튜너 · F8]로 나만의 액션 감각을 자유롭게 개조해 보세요!",
            },
            {
              kind: "ending",
              title: "고대 유적의 파수꾼 — 태고의 빛 귀환",
              message: "불멸의 골룡 아바돈을 물리치고 심층 제단의 태고의 봉인 빛을 되찾았습니다!",
            },
          ],
        },
      ],
    },
    {
      id: "ev_sanctum_to_corridor",
      name: "회랑 귀환 해치",
      x: 9,
      y: 16,
      trigger: { kind: "playerTouch" },
      commands: [],
      pages: [
        {
          id: "ev_sanctum_to_corridor_p1",
          name: "귀환",
          conditions: [],
          graphic: {
            sprite: { type: "bundled", id: "iprop:interior-cellar-hatch" },
            direction: "down",
            pattern: 4,
          },
          trigger: { kind: "playerTouch" },
          priority: "below",
          overlapForbidden: false,
          movement: { type: "fixed", speed: 3, frequency: 3 },
          commands: [{ kind: "transfer", mapId: corridorMap.id, x: 8, y: 7, direction: "down" }],
        },
      ],
    },
  ];

  project.maps = {
    [campMap.id]: campMap,
    [corridorMap.id]: corridorMap,
    [sanctumMap.id]: sanctumMap,
  };
  project.mapTree = {
    mapId: campMap.id,
    children: [
      { mapId: corridorMap.id, children: [{ mapId: sanctumMap.id, children: [] }] },
    ],
  };
  project.startMapId = campMap.id;
  project.startPos = { x: 9, y: 10 };
  const activeParty = isSouls ? [lead.id] : [lead.id, companion.id];
  project.system.startActorIds = activeParty;
  project.session.partyActorIds = activeParty;

  return project;
}
