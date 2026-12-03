// project/fieldCommandCombat.ts
// 현장 커맨드 전투(Field Command Battle) — 심리스 필드 ATB/턴제 3단 프리셋(① 정통 합체기 · ② 반경 이동 · ③ 지형 전술)
// 및 전용 현장 기술(FieldSkillProfile) 스키마 정규화·해석.

import type {
  EnemyFieldBossPart,
  EnemyFieldBossProfile,
  EnemyRecord,
  FieldBossBreakEffect,
  FieldCommandMapMode,
  FieldCommandPreset,
  FieldSkillComboZone,
  FieldSkillDisplace,
  FieldSkillElement,
  FieldSkillLineOfSight,
  FieldSkillMoveUser,
  FieldSkillProfile,
  FieldSkillShape,
  GameMap,
  Project,
  SkillRecord,
  SystemFieldCommandCombat,
} from "@/project/types";

export const FIELD_COMMAND_PRESETS: readonly FieldCommandPreset[] = ["classic", "tacticalMove", "terrainPhysics"];
export const FIELD_BOSS_BREAK_EFFECTS: readonly FieldBossBreakEffect[] = [
  "atkDown",
  "breathNarrow",
  "groggyShock",
  "stopRepair",
  "shatterShield",
];

export const FIELD_COMMAND_PRESET_LABELS: Readonly<Record<FieldCommandPreset, string>> = {
  classic: "① 정통 합체기형",
  tacticalMove: "② 반경 이동·각도형",
  terrainPhysics: "③ 지형 전술·연쇄형",
};

export const FIELD_COMMAND_PRESET_DESCRIPTIONS: Readonly<Record<FieldCommandPreset, string>> = {
  classic: "턴당 직접 이동 없이 도약·몰이 기술과 차징 브레이크·합체기로 템포 있게 싸웁니다.",
  tacticalMove: "내 차례마다 원형 반경 안을 걸어 직선 관통·합체기 각도를 직접 맞추고 장판을 피합니다.",
  terrainPhysics: "반경 이동에 더해 기둥 시야 엄폐, 넉백 벽 격돌(+50%), 수면 감전 연쇄·용암 반응이 작동합니다.",
};

export const FIELD_SKILL_SHAPES: readonly FieldSkillShape[] = ["single", "selfCircle", "targetCircle", "ray", "cone"];
export const FIELD_SKILL_MOVES: readonly FieldSkillMoveUser[] = ["none", "leapAdjacent", "dashThrough"];
export const FIELD_SKILL_DISPLACES: readonly FieldSkillDisplace[] = ["none", "pullCenter", "knockback"];
export const FIELD_SKILL_LOS: readonly FieldSkillLineOfSight[] = ["wallBlocks", "ignoreWalls"];
export const FIELD_SKILL_COMBO_ZONES: readonly FieldSkillComboZone[] = ["none", "cross", "betweenLine", "triangle"];
export const FIELD_SKILL_ELEMENTS: readonly FieldSkillElement[] = ["physical", "fire", "ice", "lightning", "arcane"];

export interface ResolvedFieldCommandConfig {
  readonly enabled: boolean;
  readonly preset: FieldCommandPreset;
  readonly moveRadiusTiles: number;
  readonly terrainPhysics: boolean;
  readonly wallSlamBonusPercent: number;
  readonly waterChainLightning: boolean;
  readonly lavaHazardPercent: number;
  readonly enemyRoamRadius: number;
}

function clampNum(value: unknown, min: number, max: number, fallback: number): number {
  const n = typeof value === "number" && Number.isFinite(value) ? value : fallback;
  return Math.min(max, Math.max(min, Number(n.toFixed(2))));
}

function clampInt(value: unknown, min: number, max: number, fallback: number): number {
  const n = typeof value === "number" && Number.isFinite(value) ? Math.round(value) : fallback;
  return Math.min(max, Math.max(min, n));
}

export function isFieldCommandPreset(value: unknown): value is FieldCommandPreset {
  return typeof value === "string" && (FIELD_COMMAND_PRESETS as readonly string[]).includes(value);
}

export function isFieldCommandMapMode(value: unknown): value is FieldCommandMapMode {
  return value === "off" || isFieldCommandPreset(value);
}

export function presetDefaults(preset: FieldCommandPreset): Omit<ResolvedFieldCommandConfig, "enabled"> {
  switch (preset) {
    case "classic":
      return {
        preset: "classic",
        moveRadiusTiles: 0,
        terrainPhysics: false,
        wallSlamBonusPercent: 50,
        waterChainLightning: false,
        lavaHazardPercent: 0,
        enemyRoamRadius: 1.5,
      };
    case "tacticalMove":
      return {
        preset: "tacticalMove",
        moveRadiusTiles: 3,
        terrainPhysics: false,
        wallSlamBonusPercent: 50,
        waterChainLightning: false,
        lavaHazardPercent: 0,
        enemyRoamRadius: 1.5,
      };
    case "terrainPhysics":
      return {
        preset: "terrainPhysics",
        moveRadiusTiles: 3,
        terrainPhysics: true,
        wallSlamBonusPercent: 50,
        waterChainLightning: true,
        lavaHazardPercent: 20,
        enemyRoamRadius: 1.5,
      };
  }
}

export function applyFieldCommandPreset(preset: FieldCommandPreset): SystemFieldCommandCombat {
  const base = presetDefaults(preset);
  return {
    enabled: true,
    preset,
    moveRadiusTiles: base.moveRadiusTiles,
    terrainPhysics: base.terrainPhysics,
    wallSlamBonusPercent: base.wallSlamBonusPercent,
    waterChainLightning: base.waterChainLightning,
    lavaHazardPercent: base.lavaHazardPercent,
    enemyRoamRadius: base.enemyRoamRadius,
  };
}

export function normalizeFieldCommandConfig(
  raw: Partial<SystemFieldCommandCombat> | undefined,
): SystemFieldCommandCombat | undefined {
  if (!raw || typeof raw !== "object") return undefined;
  const preset: FieldCommandPreset = isFieldCommandPreset(raw.preset) ? raw.preset : "tacticalMove";
  const defaults = presetDefaults(preset);
  const out: SystemFieldCommandCombat = {
    enabled: raw.enabled === true,
    preset,
  };
  if (raw.moveRadiusTiles !== undefined) out.moveRadiusTiles = clampNum(raw.moveRadiusTiles, 0, 8, defaults.moveRadiusTiles);
  if (raw.terrainPhysics !== undefined) out.terrainPhysics = raw.terrainPhysics === true;
  if (raw.wallSlamBonusPercent !== undefined) out.wallSlamBonusPercent = clampInt(raw.wallSlamBonusPercent, 0, 200, defaults.wallSlamBonusPercent);
  if (raw.waterChainLightning !== undefined) out.waterChainLightning = raw.waterChainLightning === true;
  if (raw.lavaHazardPercent !== undefined) out.lavaHazardPercent = clampInt(raw.lavaHazardPercent, 0, 90, defaults.lavaHazardPercent);
  if (raw.enemyRoamRadius !== undefined) out.enemyRoamRadius = clampNum(raw.enemyRoamRadius, 0, 4, defaults.enemyRoamRadius);
  return out;
}

export function normalizeFieldSkillProfile(raw: Partial<FieldSkillProfile> | undefined): FieldSkillProfile | undefined {
  if (!raw || typeof raw !== "object") return undefined;
  const shape: FieldSkillShape = (FIELD_SKILL_SHAPES as readonly string[]).includes(String(raw.shape))
    ? (raw.shape as FieldSkillShape)
    : "single";
  const out: FieldSkillProfile = {
    shape,
    rangeTiles: clampNum(raw.rangeTiles, 1, 14, shape === "selfCircle" ? 1.5 : 5),
    radiusTiles: clampNum(raw.radiusTiles, 0.5, 6, shape === "ray" ? 1.2 : 2.0),
  };
  if (raw.moveUser && raw.moveUser !== "none" && (FIELD_SKILL_MOVES as readonly string[]).includes(raw.moveUser)) {
    out.moveUser = raw.moveUser;
  }
  if (raw.displace && raw.displace !== "none" && (FIELD_SKILL_DISPLACES as readonly string[]).includes(raw.displace)) {
    out.displace = raw.displace;
    out.displaceTiles = clampInt(raw.displaceTiles, 1, 5, 2);
  }
  if (raw.lineOfSight && (FIELD_SKILL_LOS as readonly string[]).includes(raw.lineOfSight)) {
    out.lineOfSight = raw.lineOfSight;
  }
  if (raw.comboZone && raw.comboZone !== "none" && (FIELD_SKILL_COMBO_ZONES as readonly string[]).includes(raw.comboZone)) {
    out.comboZone = raw.comboZone;
  }
  if (raw.element && (FIELD_SKILL_ELEMENTS as readonly string[]).includes(raw.element)) {
    out.element = raw.element;
  }
  if (raw.breaksCharge === true) out.breaksCharge = true;
  return out;
}

/**
 * 저작된 fieldSkill 이 있으면 우선 사용하고, 없는 기존 에디터 일반 스킬도 elementId·scope·area·이름에서
 * 크로노식 현장 도형(직선 관통·원뿔·자신 원형·상공 폭발·몰이·넉백)을 자동 추론한다.
 */
export function resolveFieldSkillProfile(skill: SkillRecord): FieldSkillProfile {
  if (skill.fieldSkill) return normalizeFieldSkillProfile(skill.fieldSkill)!;
  const hay = `${skill.id} ${skill.name} ${skill.elementId ?? ""}`.toLowerCase();
  const element: FieldSkillElement = /thunder|volt|lightning|낙뢰|뇌전|번개|전격|벼락/.test(hay)
    ? "lightning"
    : /ice|frost|blizzard|water|빙결|얼음|냉기|서리|물대포|수류/.test(hay)
      ? "ice"
      : /fire|flame|magma|화염|불꽃|폭염|화구/.test(hay)
        ? "fire"
        : /holy|dark|arcane|성광|암흑|비전|마법/.test(hay) || (skill.effect.kind === "damage" && skill.effect.statistic === "mind")
          ? "arcane"
          : "physical";
  const breaksCharge = element === "ice" || /파쇄|충격|제압/.test(hay) || (skill.comboActorIds?.length ?? 0) >= 2;

  if ((skill.comboActorIds?.length ?? 0) >= 3) {
    return { shape: "targetCircle", rangeTiles: 8, radiusTiles: 3.2, comboZone: "triangle", lineOfSight: "ignoreWalls", element, breaksCharge: true };
  }
  if ((skill.comboActorIds?.length ?? 0) === 2) {
    return { shape: "targetCircle", rangeTiles: 7, radiusTiles: 2.3, comboZone: "cross", moveUser: "leapAdjacent", lineOfSight: "ignoreWalls", element, breaksCharge: true };
  }
  if (/cyclone|spin|whirl|회전|선풍|태풍/.test(hay)) {
    return { shape: "selfCircle", rangeTiles: 3.5, radiusTiles: 2.3, moveUser: "leapAdjacent", lineOfSight: "ignoreWalls", element, breaksCharge };
  }
  if (/breath|spray|water|cone|물대포|브레스|산탄|충격파/.test(hay)) {
    return { shape: "cone", rangeTiles: 5.5, radiusTiles: 2.1, displace: "knockback", displaceTiles: 2, lineOfSight: "wallBlocks", element, breaksCharge };
  }
  if (skill.area?.shape === "line" || /ray|beam|pierce|slash|sting|wind|관통|질풍|일섬|검격|독침|화살|사격|마법탄|창/.test(hay)) {
    return {
      shape: "ray",
      rangeTiles: 6.5,
      radiusTiles: 1.25,
      ...(element === "physical" && /일섬|질풍|돌진/.test(hay) ? { moveUser: "leapAdjacent" as const } : {}),
      lineOfSight: "wallBlocks",
      element,
      breaksCharge,
    };
  }
  if (/dark|vortex|gravity|암흑|중력|회오리|흡인/.test(hay)) {
    return { shape: "targetCircle", rangeTiles: 6.5, radiusTiles: 2.4, displace: "pullCenter", displaceTiles: 2, lineOfSight: "ignoreWalls", element, breaksCharge };
  }
  if (/earth|quake|crush|smash|암석|파쇄|지진|강타/.test(hay)) {
    return { shape: "targetCircle", rangeTiles: 5.5, radiusTiles: 2.0, displace: "knockback", displaceTiles: 2, lineOfSight: "wallBlocks", element, breaksCharge: true };
  }
  if (skill.scope === "allEnemies" || skill.area?.shape === "circle" || element === "fire" || element === "lightning" || element === "ice" || /성광|폭발/.test(hay)) {
    return {
      shape: "targetCircle",
      rangeTiles: 6.5,
      radiusTiles: 2.1,
      lineOfSight: element === "lightning" || /성광|낙뢰/.test(hay) ? "ignoreWalls" : "wallBlocks",
      element,
      breaksCharge,
    };
  }
  return {
    shape: "single",
    rangeTiles: element === "physical" ? 3.5 : 6,
    radiusTiles: 1.0,
    moveUser: element === "physical" ? "leapAdjacent" : "none",
    lineOfSight: "wallBlocks",
    element,
    breaksCharge,
  };
}

/**
 * 에디터 기본 몬스터(붉은 드래곤, 돌 골렘, 슬라임 왕, 아크데몬 등)에 수동 fieldBoss 설정이 없어도
 * 이름·리소스·체급·보유 스킬에서 크로노식 다부위·자가수리·외장실드·반격 태세를 자동 부여한다.
 */
export function inferOrdinaryMonsterBossProfile(record: EnemyRecord, isLeadAloneOrBoss: boolean): EnemyFieldBossProfile | undefined {
  if (record.fieldBoss) return normalizeEnemyFieldBossProfile(record.fieldBoss);
  const hay = `${record.id} ${record.name} ${record.monsterResourceId ?? ""} ${(record.skillIds ?? []).join(" ")}`.toLowerCase();
  const hp = record.stats?.maxHp ?? 200;

  // 1) 일반 에디터 드래곤·히드라·고룡 계통 (예: enemy_dragon '붉은 드래곤' HP 1176)
  if (/dragon|wyrm|hydra|드래곤|화룡|빙룡|고룡|히드라/.test(hay) && hp >= 500) {
    return {
      widthTiles: 3,
      heightTiles: 3,
      chargeTitle: "작열 화염 브레스",
      chargeKind: "cone",
      chargeLocks: ["ice", "lightning", "physical"],
      counterBreakerElement: "ice",
      magmaCrystals: 2,
      parts: [
        { partId: "flame_gland", label: "화염샘 두부", offsetX: 0, offsetY: -1.7, hpPercent: 16, breakEffect: "stopRepair" },
        { partId: "scale_wing", label: "역린 날개갑", offsetX: -1.2, offsetY: -0.9, hpPercent: 18, breakEffect: "shatterShield" },
        { partId: "dragon_heart", label: "용염 심장", offsetX: 1.1, offsetY: -0.7, isCore: true, breakEffect: "groggyShock" },
      ],
    };
  }

  // 2) 일반 에디터 골렘·석상·기갑·수호병 계통 (예: enemy_stone_golem '돌 골렘')
  if (/golem|clockwork|sentinel|guardian|골렘|석상|기갑|태엽/.test(hay) && (isLeadAloneOrBoss || hp >= 220)) {
    return {
      widthTiles: 2,
      heightTiles: 2,
      chargeTitle: "대지 지진 강타",
      chargeKind: "slam",
      chargeLocks: ["lightning", "arcane"],
      counterBreakerElement: "lightning",
      magmaCrystals: 1,
      parts: [
        { partId: "rock_shell", label: "암석 외장갑", offsetX: -0.8, offsetY: -0.9, hpPercent: 24, breakEffect: "shatterShield" },
        { partId: "golem_core", label: "마력 코어", offsetX: 0.7, offsetY: -0.8, isCore: true, breakEffect: "groggyShock" },
      ],
    };
  }

  // 3) 일반 에디터 왕·마왕·아크데몬·사령관 계통 (예: 슬라임 왕, 아크데몬, 타락한 사령관)
  if ((/king|archdemon|commander|lich|lord|슬라임 왕|마왕|군주|사령관|리치|아크데몬/.test(hay) && hp >= 300) || hp >= 950) {
    return {
      widthTiles: 3,
      heightTiles: 3,
      chargeTitle: "심연 마력 방출",
      chargeKind: "slam",
      chargeLocks: ["arcane", "lightning", "fire"],
      counterBreakerElement: "arcane",
      magmaCrystals: 2,
      parts: [
        { partId: "regen_crown", label: "재생 왕관핵", offsetX: 0, offsetY: -1.6, hpPercent: 18, breakEffect: "stopRepair" },
        { partId: "dark_aegis", label: "수호 외각", offsetX: -1.1, offsetY: -0.8, hpPercent: 20, breakEffect: "shatterShield" },
        { partId: "true_core", label: "본체 핵", offsetX: 1.0, offsetY: -0.8, isCore: true, breakEffect: "groggyShock" },
      ],
    };
  }

  return undefined;
}

export function defaultFieldBossParts(widthTiles: number, heightTiles: number): EnemyFieldBossPart[] {
  if (widthTiles >= 8 && heightTiles >= 8) {
    return [
      { partId: "left_wing", label: "좌익", offsetX: -3.1, offsetY: -3.0, hpPercent: 22, breakEffect: "breathNarrow" },
      { partId: "core", label: "용염핵", offsetX: 0, offsetY: -2.2, isCore: true, breakEffect: "groggyShock" },
      { partId: "right_wing", label: "우익", offsetX: 3.1, offsetY: -3.0, hpPercent: 22, breakEffect: "groggyShock" },
    ];
  }
  if (widthTiles >= 3 && heightTiles >= 6) {
    return [
      { partId: "mace_arm", label: "철퇴팔", offsetX: -1.3, offsetY: -2.5, hpPercent: 24, breakEffect: "atkDown" },
      { partId: "rune_core", label: "룬핵", offsetX: 0, offsetY: -4.2, isCore: true, breakEffect: "groggyShock" },
      { partId: "pillar_leg", label: "기둥각", offsetX: 1.3, offsetY: -0.9, hpPercent: 22, breakEffect: "groggyShock" },
    ];
  }
  if (widthTiles >= 3 && heightTiles >= 3) {
    return [
      { partId: "left_guard", label: "좌갑", offsetX: -1.1, offsetY: -1.2, hpPercent: 25, breakEffect: "atkDown" },
      { partId: "core", label: "핵심부", offsetX: 0, offsetY: -1.6, isCore: true, breakEffect: "groggyShock" },
    ];
  }
  return [];
}

export function normalizeEnemyFieldBossProfile(raw: Partial<EnemyFieldBossProfile> | undefined): EnemyFieldBossProfile | undefined {
  if (!raw || typeof raw !== "object") return undefined;
  const widthTiles = clampInt(raw.widthTiles, 1, 12, 3);
  const heightTiles = clampInt(raw.heightTiles, 1, 12, 3);
  const out: EnemyFieldBossProfile = { widthTiles, heightTiles };
  if (typeof raw.chargeTitle === "string" && raw.chargeTitle.trim().length > 0) {
    out.chargeTitle = raw.chargeTitle.trim().slice(0, 40);
  }
  if (raw.chargeKind === "cone" || raw.chargeKind === "slam") {
    out.chargeKind = raw.chargeKind;
  }
  if (Array.isArray(raw.chargeLocks)) {
    const locks = raw.chargeLocks
      .filter((el): el is FieldSkillElement => (FIELD_SKILL_ELEMENTS as readonly string[]).includes(String(el)))
      .slice(0, 4);
    if (locks.length > 0) out.chargeLocks = locks;
  }
  if (raw.magmaCrystals !== undefined) {
    out.magmaCrystals = clampInt(raw.magmaCrystals, 0, 4, 2);
  }
  if (typeof raw.counterBreakerElement === "string" && (FIELD_SKILL_ELEMENTS as readonly string[]).includes(raw.counterBreakerElement)) {
    out.counterBreakerElement = raw.counterBreakerElement;
  }
  if (Array.isArray(raw.parts)) {
    const parts: EnemyFieldBossPart[] = [];
    for (const [idx, item] of raw.parts.slice(0, 5).entries()) {
      if (!item || typeof item !== "object") continue;
      const label = typeof item.label === "string" ? item.label.trim().slice(0, 20) : "";
      if (!label) continue;
      const partId = typeof item.partId === "string" && item.partId.trim() ? item.partId.trim().slice(0, 28) : `part_${idx + 1}`;
      const breakEffect: FieldBossBreakEffect = (FIELD_BOSS_BREAK_EFFECTS as readonly string[]).includes(String(item.breakEffect))
        ? item.breakEffect
        : "atkDown";
      const isCore = item.isCore === true;
      parts.push({
        partId,
        label,
        offsetX: clampNum(item.offsetX, -6, 6, 0),
        offsetY: clampNum(item.offsetY, -10, 2, -1.5),
        ...(isCore ? { isCore: true } : { hpPercent: clampInt(item.hpPercent, 5, 100, 22) }),
        breakEffect,
      });
    }
    if (parts.length > 0) out.parts = parts;
  }
  return out;
}

export function isFieldCommandEnabled(project: Pick<Project, "system">, map?: GameMap): boolean {
  if (map?.fieldCommandPreset === "off") return false;
  if (map?.fieldCommandPreset && isFieldCommandPreset(map.fieldCommandPreset)) return true;
  return project.system.fieldCommand?.enabled === true;
}

/**
 * 현재 맵·세션 변수(`fc_preset` = 1|2|3)를 반영한 최종 현장 커맨드 전투 규칙을 해석한다.
 */
export function resolveFieldCommandConfig(
  project: Pick<Project, "system">,
  map?: GameMap,
  variables?: Readonly<Record<string, number>>,
): ResolvedFieldCommandConfig {
  const sys = project.system.fieldCommand;
  const varOverride = variables?.["fc_preset"];
  const varPreset: FieldCommandPreset | undefined = varOverride === 1
    ? "classic"
    : varOverride === 2
      ? "tacticalMove"
      : varOverride === 3
        ? "terrainPhysics"
        : undefined;
  const mapPreset: FieldCommandPreset | undefined =
    map?.fieldCommandPreset && isFieldCommandPreset(map.fieldCommandPreset) ? map.fieldCommandPreset : undefined;
  const preset: FieldCommandPreset = varPreset ?? mapPreset ?? (isFieldCommandPreset(sys?.preset) ? sys.preset : "tacticalMove");
  const base = presetDefaults(preset);
  const explicitPresetOverride = Boolean(varPreset || mapPreset);
  return {
    enabled: isFieldCommandEnabled(project, map),
    preset,
    moveRadiusTiles: explicitPresetOverride ? base.moveRadiusTiles : (sys?.moveRadiusTiles ?? base.moveRadiusTiles),
    terrainPhysics: explicitPresetOverride ? base.terrainPhysics : (sys?.terrainPhysics ?? base.terrainPhysics),
    wallSlamBonusPercent: sys?.wallSlamBonusPercent ?? base.wallSlamBonusPercent,
    waterChainLightning: explicitPresetOverride ? base.waterChainLightning : (sys?.waterChainLightning ?? base.waterChainLightning),
    lavaHazardPercent: explicitPresetOverride ? base.lavaHazardPercent : (sys?.lavaHazardPercent ?? base.lavaHazardPercent),
    enemyRoamRadius: sys?.enemyRoamRadius ?? base.enemyRoamRadius,
  };
}
