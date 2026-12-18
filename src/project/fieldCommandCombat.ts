// project/fieldCommandCombat.ts
// 현장 커맨드 전투(Field Command Battle) — 심리스 필드 ATB/턴제 3단 프리셋(① 정통 합체기 · ② 반경 이동 · ③ 지형 전술)
// 및 전용 현장 기술(FieldSkillProfile) 스키마 정규화·해석.

import type {
  EnemyFieldBossPart,
  EnemyFieldBossProfile,
  EnemyRecord,
  FieldBossBreakEffect,
  FieldCommandCommandLayout,
  FieldCommandDamageStyle,
  FieldCommandEnemyHudMode,
  FieldCommandFieldGuides,
  FieldCommandHudSkin,
  FieldCommandHudWindow,
  FieldCommandMapMode,
  FieldCommandPartyLayout,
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
export const FIELD_COMMAND_HUD_SKINS: readonly FieldCommandHudSkin[] = [
  "splitSlot",
  "classicDock",
  "actorRing",
  "topArcade",
  "portraitCards",
  "grimoireLedger",
  "minimalStrip",
  "cinemaBare",
];
export const FIELD_COMMAND_PARTY_LAYOUTS: readonly FieldCommandPartyLayout[] = [
  "splitTube",
  "bottomTable",
  "portraitCards",
  "topBoxes",
  "compactPills",
  "angledStrip",
];
export const FIELD_COMMAND_COMMAND_LAYOUTS: readonly FieldCommandCommandLayout[] = [
  "slotPopup",
  "classic3Line",
  "classic2Col",
  "actorKeys",
  "bottomIcons",
  "slashFan",
];
export const FIELD_COMMAND_HUD_WINDOWS: readonly FieldCommandHudWindow[] = [
  "auto",
  "darkSteel",
  "slate",
  "royalBlue",
  "goldBevel",
  "parchment",
  "obsidian",
  "popSlash",
  "bare",
];
export const FIELD_COMMAND_ENEMY_HUD_MODES: readonly FieldCommandEnemyHudMode[] = [
  "bottomList",
  "bossOnly",
  "always",
  "minimal",
];
export const FIELD_COMMAND_FIELD_GUIDES: readonly FieldCommandFieldGuides[] = [
  "purePixel",
  "aimOnly",
  "fullTactical",
];
export const FIELD_COMMAND_DAMAGE_STYLES: readonly FieldCommandDamageStyle[] = [
  "pixelBounce",
  "modernPop",
];

export const DEFAULT_FIELD_COMMAND_HUD_SKIN: FieldCommandHudSkin = "splitSlot";
export const DEFAULT_FIELD_COMMAND_HUD_WINDOW: FieldCommandHudWindow = "auto";
export const DEFAULT_FIELD_COMMAND_ENEMY_HUD: FieldCommandEnemyHudMode = "bottomList";

export interface FieldCommandHudAxes {
  readonly partyLayout: FieldCommandPartyLayout;
  readonly commandLayout: FieldCommandCommandLayout;
  readonly enemyPlate: FieldCommandEnemyHudMode;
  readonly fieldGuides: FieldCommandFieldGuides;
  readonly window: Exclude<FieldCommandHudWindow, "auto">;
  readonly turnOrder: boolean;
  readonly damageStyle: FieldCommandDamageStyle;
  readonly qteRing: boolean;
}

export interface FieldCommandHudSkinSpec {
  readonly id: FieldCommandHudSkin;
  readonly label: string;
  readonly summary: string;
  readonly description: string;
  readonly defaultWindow: Exclude<FieldCommandHudWindow, "auto">;
  readonly axes: FieldCommandHudAxes;
}

export const FIELD_COMMAND_HUD_SKIN_SPECS: Readonly<Record<FieldCommandHudSkin, FieldCommandHudSkinSpec>> = {
  splitSlot: {
    id: "splitSlot",
    label: "다크스틸 2창 · 슬롯 팝업 (기본)",
    summary: "2창 밀착 · 1~3열 팝업 · Y 상하반전",
    description: "석재 다크스틸 입체 베벨의 [좌 39% 적 이름 | 우 61% HP : MP 캡슐 튜브] 2창 밀착 밴드 위에 턴이 찬 파티원의 전용 열(1·2·3열)마다 3줄 소형 팝업이 솟아오르고, 하위 기술창은 하단 전면 2분할(기술 목록 | 3인 잔여 MP 차감표)로 변신하며 Y 키로 상·하단을 즉시 반전합니다.",
    defaultWindow: "darkSteel",
    axes: {
      partyLayout: "splitTube",
      commandLayout: "slotPopup",
      enemyPlate: "bottomList",
      fieldGuides: "purePixel",
      window: "darkSteel",
      turnOrder: false,
      damageStyle: "pixelBounce",
      qteRing: false,
    },
  },
  classicDock: {
    id: "classicDock",
    label: "감청색 고전 3창 도크",
    summary: "적 목록 · 고정 3줄 명령 · TIME 표",
    description: "감청색 은테 도트 창 3개([적 이름·수량 | 중앙 고정 3줄 명령 | 3인 NAME·HP/최대·MP·TIME])를 나란히 둔 고전 3창 분리 도크 배치입니다.",
    defaultWindow: "royalBlue",
    axes: {
      partyLayout: "bottomTable",
      commandLayout: "classic3Line",
      enemyPlate: "bottomList",
      fieldGuides: "purePixel",
      window: "royalBlue",
      turnOrder: false,
      damageStyle: "pixelBounce",
      qteRing: false,
    },
  },
  actorRing: {
    id: "actorRing",
    label: "캐릭터 옆 키 링 & 턴 바",
    summary: "영웅 인접 [1~5] · 상단 턴 순서",
    description: "행동 차례인 영웅 캐릭터 옆에 단축키 팔레트가 뜨고 상단 턴 순서 타임라인과 저스트 타이밍 링, 슬림 미니 초상 바를 제공하는 모던 전술 배치입니다.",
    defaultWindow: "obsidian",
    axes: {
      partyLayout: "compactPills",
      commandLayout: "actorKeys",
      enemyPlate: "bossOnly",
      fieldGuides: "aimOnly",
      window: "obsidian",
      turnOrder: true,
      damageStyle: "modernPop",
      qteRing: true,
    },
  },
  topArcade: {
    id: "topArcade",
    label: "상단 파티 박스 & 아이콘 독",
    summary: "상단 3인 상자 · 하단 아이콘 바",
    description: "파티 상태 상자 3개를 화면 상단에 배치하고 하단 중앙에 컴팩트 아이콘 커맨드 독만 두어 캐릭터 발밑과 남쪽 전장 시야를 활짝 여는 아케이드 배치입니다.",
    defaultWindow: "slate",
    axes: {
      partyLayout: "topBoxes",
      commandLayout: "bottomIcons",
      enemyPlate: "bossOnly",
      fieldGuides: "aimOnly",
      window: "slate",
      turnOrder: false,
      damageStyle: "pixelBounce",
      qteRing: false,
    },
  },
  portraitCards: {
    id: "portraitCards",
    label: "왕국 초상 카드 & 보스 바",
    summary: "42px 얼굴 카드 · 상단 레이드 바",
    description: "영웅 도트 얼굴 초상화가 박힌 3인 부양 카드, 상단 적/보스 크레스트와 턴 타임라인, 사거리·합체기 전술 가이드를 완비한 하이판타지 배치입니다.",
    defaultWindow: "goldBevel",
    axes: {
      partyLayout: "portraitCards",
      commandLayout: "classic2Col",
      enemyPlate: "always",
      fieldGuides: "fullTactical",
      window: "goldBevel",
      turnOrder: true,
      damageStyle: "modernPop",
      qteRing: false,
    },
  },
  grimoireLedger: {
    id: "grimoireLedger",
    label: "양피지 전술 서책 & 턴 표",
    summary: "상단 양피지 패 · 2열 전술서 · 턴표",
    description: "따뜻한 양피지 잉크 질감 위에 상단 3인 명패와 행동 순서 두루마리, 좌하단 2열 전술 교범 도크와 공간 사거리 가이드를 펼치는 고전 전술 서책 배치입니다.",
    defaultWindow: "parchment",
    axes: {
      partyLayout: "topBoxes",
      commandLayout: "classic2Col",
      enemyPlate: "bossOnly",
      fieldGuides: "fullTactical",
      window: "parchment",
      turnOrder: true,
      damageStyle: "modernPop",
      qteRing: false,
    },
  },
  minimalStrip: {
    id: "minimalStrip",
    label: "어반 사선 블레이드",
    summary: "사선 컬러 블록 · 네온 수치 바",
    description: "기울어진 고대비 사선 커맨드 블레이드와 우하단 무테 타이포 스트립, 상단 턴 오더 칩과 저스트 패링으로 속도감을 극대화한 스타일리시 배치입니다.",
    defaultWindow: "popSlash",
    axes: {
      partyLayout: "angledStrip",
      commandLayout: "slashFan",
      enemyPlate: "bossOnly",
      fieldGuides: "aimOnly",
      window: "popSlash",
      turnOrder: true,
      damageStyle: "modernPop",
      qteRing: true,
    },
  },
  cinemaBare: {
    id: "cinemaBare",
    label: "시네마틱 무테 레터박스",
    summary: "상하 영화 띠 · 테두리 없는 HUD",
    description: "상하단 얇은 시네마틱 레터박스와 모든 창 테두리를 걷어낸 순수 타이포그래피로 타일맵 아트워크와 연출 몰입감을 90% 이상 살립니다.",
    defaultWindow: "bare",
    axes: {
      partyLayout: "angledStrip",
      commandLayout: "actorKeys",
      enemyPlate: "minimal",
      fieldGuides: "purePixel",
      window: "bare",
      turnOrder: false,
      damageStyle: "pixelBounce",
      qteRing: false,
    },
  },
};

export const FIELD_COMMAND_PARTY_LAYOUT_LABELS: Readonly<Record<FieldCommandPartyLayout, string>> = {
  splitTube: "하단 2분할 캡슐 튜브 표 (HP : MP)",
  bottomTable: "하단 3창 도트 표 (HP/최대 · TIME)",
  portraitCards: "우하단 42px 얼굴 초상 카드",
  topBoxes: "상단 가로 3인 상자",
  compactPills: "우하단 슬림 미니 초상 바",
  angledStrip: "우하단 무테 사선 스트립",
};

export const FIELD_COMMAND_COMMAND_LAYOUT_LABELS: Readonly<Record<FieldCommandCommandLayout, string>> = {
  slotPopup: "1·2·3열 슬롯별 팝업 & 전면 하위창",
  classic3Line: "고전 중앙 고정 3줄 창 (◄기술/합체►)",
  classic2Col: "하단 2열 전술 도크",
  actorKeys: "캐릭터 옆 키 버튼 팔레트",
  bottomIcons: "하단 중앙 아이콘 독",
  slashFan: "스타일리시 사선 블레이드",
};

export const FIELD_COMMAND_HUD_WINDOW_LABELS: Readonly<Record<FieldCommandHudWindow, string>> = {
  auto: "프리셋 기본 창",
  darkSteel: "석재 다크스틸 입체 베벨",
  slate: "청회색 은테 도트",
  royalBlue: "감청색 은테 고전 창",
  goldBevel: "왕국 금테 베벨",
  parchment: "따뜻한 양피지",
  obsidian: "칠흑 다크 글래스",
  popSlash: "크림슨·블랙 사선 팝",
  bare: "테두리 없음 (레터박스)",
};

export const FIELD_COMMAND_ENEMY_HUD_LABELS: Readonly<Record<FieldCommandEnemyHudMode, string>> = {
  bottomList: "좌하단 고전 적 이름·마릿수 창",
  bossOnly: "거대보스·차징만 상단 표시",
  always: "상단 적 상태판 + 머리 위 바 상시",
  minimal: "적 상태판 숨김 (현장 커서만)",
};

export const FIELD_COMMAND_FIELD_GUIDES_LABELS: Readonly<Record<FieldCommandFieldGuides, string>> = {
  purePixel: "순수 도트 전장 ([ ] 브래킷 + 손가락 커서)",
  aimOnly: "조준 중에만 범위 도형 표시",
  fullTactical: "전체 전술 가이드 (조준선·오브·범위)",
};

export const FIELD_COMMAND_DAMAGE_STYLE_LABELS: Readonly<Record<FieldCommandDamageStyle, string>> = {
  pixelBounce: "고전 순백 도트 바운스 (274)",
  modernPop: "외곽선 팝아웃 & 전술 배지 (-274!)",
};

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
  classic: "수동 이동 커맨드 없이 실시간 배회하는 적들이 뭉치는 순간 직선·원형·2~3인 합체기로 쓸어 담는 정통 ATB입니다.",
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
  readonly hudSkin: FieldCommandHudSkin;
  readonly hudPartyLayout: FieldCommandPartyLayout;
  readonly hudCommandLayout: FieldCommandCommandLayout;
  readonly hudWindow: FieldCommandHudWindow;
  readonly effectiveHudWindow: Exclude<FieldCommandHudWindow, "auto">;
  readonly hudEnemyPlate: FieldCommandEnemyHudMode;
  readonly hudFieldGuides: FieldCommandFieldGuides;
  readonly hudTurnOrder: boolean;
  readonly hudDamageStyle: FieldCommandDamageStyle;
  readonly hudQteRing: boolean;
  readonly hudPresetGear: boolean;
  readonly hudCustomized: boolean;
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

export function isFieldCommandHudSkin(value: unknown): value is FieldCommandHudSkin {
  return typeof value === "string" && (FIELD_COMMAND_HUD_SKINS as readonly string[]).includes(value);
}

export function isFieldCommandPartyLayout(value: unknown): value is FieldCommandPartyLayout {
  return typeof value === "string" && (FIELD_COMMAND_PARTY_LAYOUTS as readonly string[]).includes(value);
}

export function isFieldCommandCommandLayout(value: unknown): value is FieldCommandCommandLayout {
  return typeof value === "string" && (FIELD_COMMAND_COMMAND_LAYOUTS as readonly string[]).includes(value);
}

export function isFieldCommandHudWindow(value: unknown): value is FieldCommandHudWindow {
  return typeof value === "string" && (FIELD_COMMAND_HUD_WINDOWS as readonly string[]).includes(value);
}

export function isFieldCommandEnemyHudMode(value: unknown): value is FieldCommandEnemyHudMode {
  return typeof value === "string" && (FIELD_COMMAND_ENEMY_HUD_MODES as readonly string[]).includes(value);
}

export function isFieldCommandFieldGuides(value: unknown): value is FieldCommandFieldGuides {
  return typeof value === "string" && (FIELD_COMMAND_FIELD_GUIDES as readonly string[]).includes(value);
}

export function isFieldCommandDamageStyle(value: unknown): value is FieldCommandDamageStyle {
  return typeof value === "string" && (FIELD_COMMAND_DAMAGE_STYLES as readonly string[]).includes(value);
}

export function effectiveFieldCommandHudWindow(
  skin: FieldCommandHudSkin,
  hudWindow: FieldCommandHudWindow,
): Exclude<FieldCommandHudWindow, "auto"> {
  if (hudWindow !== "auto") return hudWindow;
  return FIELD_COMMAND_HUD_SKIN_SPECS[skin].defaultWindow;
}

type PresetRuleDefaults = Pick<
  ResolvedFieldCommandConfig,
  "preset" | "moveRadiusTiles" | "terrainPhysics" | "wallSlamBonusPercent" | "waterChainLightning" | "lavaHazardPercent" | "enemyRoamRadius"
>;

export function presetDefaults(preset: FieldCommandPreset): PresetRuleDefaults {
  switch (preset) {
    case "classic":
      return {
        preset: "classic",
        moveRadiusTiles: 0,
        terrainPhysics: false,
        wallSlamBonusPercent: 50,
        waterChainLightning: false,
        lavaHazardPercent: 0,
        enemyRoamRadius: 2.2,
      };
    case "tacticalMove":
      return {
        preset: "tacticalMove",
        moveRadiusTiles: 3,
        terrainPhysics: false,
        wallSlamBonusPercent: 50,
        waterChainLightning: false,
        lavaHazardPercent: 0,
        enemyRoamRadius: 1.8,
      };
    case "terrainPhysics":
      return {
        preset: "terrainPhysics",
        moveRadiusTiles: 3,
        terrainPhysics: true,
        wallSlamBonusPercent: 50,
        waterChainLightning: true,
        lavaHazardPercent: 20,
        enemyRoamRadius: 1.8,
      };
  }
}

function copyHudOverrides(prev?: Partial<SystemFieldCommandCombat>): Partial<SystemFieldCommandCombat> {
  if (!prev) return {};
  return {
    ...(prev.hudSkin ? { hudSkin: prev.hudSkin } : {}),
    ...(prev.hudPartyLayout ? { hudPartyLayout: prev.hudPartyLayout } : {}),
    ...(prev.hudCommandLayout ? { hudCommandLayout: prev.hudCommandLayout } : {}),
    ...(prev.hudWindow ? { hudWindow: prev.hudWindow } : {}),
    ...(prev.hudEnemyPlate ? { hudEnemyPlate: prev.hudEnemyPlate } : {}),
    ...(prev.hudFieldGuides ? { hudFieldGuides: prev.hudFieldGuides } : {}),
    ...(prev.hudTurnOrder !== undefined ? { hudTurnOrder: prev.hudTurnOrder } : {}),
    ...(prev.hudDamageStyle ? { hudDamageStyle: prev.hudDamageStyle } : {}),
    ...(prev.hudQteRing !== undefined ? { hudQteRing: prev.hudQteRing } : {}),
    ...(prev.hudPresetGear !== undefined ? { hudPresetGear: prev.hudPresetGear } : {}),
  };
}

export function applyFieldCommandPreset(
  preset: FieldCommandPreset,
  prev?: Partial<SystemFieldCommandCombat>,
): SystemFieldCommandCombat {
  const base = presetDefaults(preset);
  return normalizeFieldCommandConfig({
    enabled: true,
    preset,
    moveRadiusTiles: base.moveRadiusTiles,
    terrainPhysics: base.terrainPhysics,
    wallSlamBonusPercent: base.wallSlamBonusPercent,
    waterChainLightning: base.waterChainLightning,
    lavaHazardPercent: base.lavaHazardPercent,
    enemyRoamRadius: base.enemyRoamRadius,
    ...copyHudOverrides(prev),
  })!;
}

/** HUD 프리셋 카드를 선택할 때: 전술 물리 규칙은 보존하고, 세부 HUD 축 오버라이드만 선택한 스킨 기본값으로 초기화한다. */
export function selectFieldCommandHudSkin(
  prev: Partial<SystemFieldCommandCombat> | undefined,
  skin: FieldCommandHudSkin,
): SystemFieldCommandCombat {
  const base = prev ?? applyFieldCommandPreset("classic");
  return normalizeFieldCommandConfig({
    enabled: true,
    preset: base.preset ?? "classic",
    moveRadiusTiles: base.moveRadiusTiles,
    terrainPhysics: base.terrainPhysics,
    wallSlamBonusPercent: base.wallSlamBonusPercent,
    waterChainLightning: base.waterChainLightning,
    lavaHazardPercent: base.lavaHazardPercent,
    enemyRoamRadius: base.enemyRoamRadius,
    hudSkin: skin,
    ...(base.hudPresetGear ? { hudPresetGear: true } : {}),
  })!;
}

export function normalizeFieldCommandConfig(
  raw: Partial<SystemFieldCommandCombat> | undefined,
): SystemFieldCommandCombat | undefined {
  if (!raw || typeof raw !== "object") return undefined;
  const preset: FieldCommandPreset = isFieldCommandPreset(raw.preset) ? raw.preset : "classic";
  const defaults = presetDefaults(preset);
  const skin: FieldCommandHudSkin = isFieldCommandHudSkin(raw.hudSkin) ? raw.hudSkin : DEFAULT_FIELD_COMMAND_HUD_SKIN;
  const skinAxes = FIELD_COMMAND_HUD_SKIN_SPECS[skin].axes;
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

  if (skin !== DEFAULT_FIELD_COMMAND_HUD_SKIN) out.hudSkin = skin;
  if (isFieldCommandPartyLayout(raw.hudPartyLayout) && raw.hudPartyLayout !== skinAxes.partyLayout) {
    out.hudPartyLayout = raw.hudPartyLayout;
  }
  if (isFieldCommandCommandLayout(raw.hudCommandLayout) && raw.hudCommandLayout !== skinAxes.commandLayout) {
    out.hudCommandLayout = raw.hudCommandLayout;
  }
  if (isFieldCommandHudWindow(raw.hudWindow) && raw.hudWindow !== DEFAULT_FIELD_COMMAND_HUD_WINDOW && raw.hudWindow !== skinAxes.window) {
    out.hudWindow = raw.hudWindow;
  }
  if (isFieldCommandEnemyHudMode(raw.hudEnemyPlate) && raw.hudEnemyPlate !== skinAxes.enemyPlate) {
    out.hudEnemyPlate = raw.hudEnemyPlate;
  }
  if (isFieldCommandFieldGuides(raw.hudFieldGuides) && raw.hudFieldGuides !== skinAxes.fieldGuides) {
    out.hudFieldGuides = raw.hudFieldGuides;
  }
  if (typeof raw.hudTurnOrder === "boolean" && raw.hudTurnOrder !== skinAxes.turnOrder) {
    out.hudTurnOrder = raw.hudTurnOrder;
  }
  if (isFieldCommandDamageStyle(raw.hudDamageStyle) && raw.hudDamageStyle !== skinAxes.damageStyle) {
    out.hudDamageStyle = raw.hudDamageStyle;
  }
  if (typeof raw.hudQteRing === "boolean" && raw.hudQteRing !== skinAxes.qteRing) {
    out.hudQteRing = raw.hudQteRing;
  }
  if (raw.hudPresetGear === true) {
    out.hudPresetGear = true;
  }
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
 * 현재 맵·세션 변수(`fc_preset` = 1|2|3, `fc_hud_skin` = 1..6)를 반영한 최종 현장 커맨드 전투 규칙과 8축 HUD 구성을 해석한다.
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
  const hudVar = variables?.["fc_hud_skin"];
  const varHudSkin: FieldCommandHudSkin | undefined =
    typeof hudVar === "number" && hudVar >= 1 && hudVar <= FIELD_COMMAND_HUD_SKINS.length
      ? FIELD_COMMAND_HUD_SKINS[Math.round(hudVar) - 1]
      : undefined;
  const mapPreset: FieldCommandPreset | undefined =
    map?.fieldCommandPreset && isFieldCommandPreset(map.fieldCommandPreset) ? map.fieldCommandPreset : undefined;
  const preset: FieldCommandPreset = varPreset ?? mapPreset ?? (isFieldCommandPreset(sys?.preset) ? sys.preset : "classic");
  const base = presetDefaults(preset);
  const explicitPresetOverride = Boolean(varPreset || mapPreset);

  const hudSkin: FieldCommandHudSkin = varHudSkin ?? (isFieldCommandHudSkin(sys?.hudSkin) ? sys.hudSkin : DEFAULT_FIELD_COMMAND_HUD_SKIN);
  const skinAxes = FIELD_COMMAND_HUD_SKIN_SPECS[hudSkin].axes;
  // 세션 변수로 스킨을 런타임 오버라이드 중이면 해당 프리셋 고유 8축을 그대로 보여준다.
  const useSavedAxes = !varHudSkin;

  const hudPartyLayout: FieldCommandPartyLayout =
    useSavedAxes && isFieldCommandPartyLayout(sys?.hudPartyLayout) ? sys.hudPartyLayout : skinAxes.partyLayout;
  const hudCommandLayout: FieldCommandCommandLayout =
    useSavedAxes && isFieldCommandCommandLayout(sys?.hudCommandLayout) ? sys.hudCommandLayout : skinAxes.commandLayout;
  const hudWindow: FieldCommandHudWindow =
    useSavedAxes && isFieldCommandHudWindow(sys?.hudWindow) ? sys.hudWindow : DEFAULT_FIELD_COMMAND_HUD_WINDOW;
  const effectiveHudWindow = effectiveFieldCommandHudWindow(hudSkin, hudWindow);
  const hudEnemyPlate: FieldCommandEnemyHudMode =
    useSavedAxes && isFieldCommandEnemyHudMode(sys?.hudEnemyPlate) ? sys.hudEnemyPlate : skinAxes.enemyPlate;
  const hudFieldGuides: FieldCommandFieldGuides =
    useSavedAxes && isFieldCommandFieldGuides(sys?.hudFieldGuides) ? sys.hudFieldGuides : skinAxes.fieldGuides;
  const hudTurnOrder: boolean =
    useSavedAxes && typeof sys?.hudTurnOrder === "boolean" ? sys.hudTurnOrder : skinAxes.turnOrder;
  const hudDamageStyle: FieldCommandDamageStyle =
    useSavedAxes && isFieldCommandDamageStyle(sys?.hudDamageStyle) ? sys.hudDamageStyle : skinAxes.damageStyle;
  const hudQteRing: boolean =
    useSavedAxes && typeof sys?.hudQteRing === "boolean" ? sys.hudQteRing : skinAxes.qteRing;
  const hudPresetGear = sys?.hudPresetGear === true;

  const hudCustomized =
    hudPartyLayout !== skinAxes.partyLayout
    || hudCommandLayout !== skinAxes.commandLayout
    || effectiveHudWindow !== skinAxes.window
    || hudEnemyPlate !== skinAxes.enemyPlate
    || hudFieldGuides !== skinAxes.fieldGuides
    || hudTurnOrder !== skinAxes.turnOrder
    || hudDamageStyle !== skinAxes.damageStyle
    || hudQteRing !== skinAxes.qteRing;

  return {
    enabled: isFieldCommandEnabled(project, map),
    preset,
    moveRadiusTiles: explicitPresetOverride ? base.moveRadiusTiles : (sys?.moveRadiusTiles ?? base.moveRadiusTiles),
    terrainPhysics: explicitPresetOverride ? base.terrainPhysics : (sys?.terrainPhysics ?? base.terrainPhysics),
    wallSlamBonusPercent: sys?.wallSlamBonusPercent ?? base.wallSlamBonusPercent,
    waterChainLightning: explicitPresetOverride ? base.waterChainLightning : (sys?.waterChainLightning ?? base.waterChainLightning),
    lavaHazardPercent: explicitPresetOverride ? base.lavaHazardPercent : (sys?.lavaHazardPercent ?? base.lavaHazardPercent),
    enemyRoamRadius: sys?.enemyRoamRadius ?? base.enemyRoamRadius,
    hudSkin,
    hudPartyLayout,
    hudCommandLayout,
    hudWindow,
    effectiveHudWindow,
    hudEnemyPlate,
    hudFieldGuides,
    hudTurnOrder,
    hudDamageStyle,
    hudQteRing,
    hudPresetGear,
    hudCustomized,
  };
}
