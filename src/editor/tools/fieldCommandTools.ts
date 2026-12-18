// editor/tools/fieldCommandTools.ts
// AI 조수 전용 현장 커맨드 전투(Field Command Battle) 저작 도구 5종:
// - list_field_skill_catalog: 16종 표준 공간·합체기 전술 스킬 카탈로그 조회
// - set_field_command_combat: 시스템 전역 및 특정 맵의 현장 커맨드 전투 프리셋 설정
// - upsert_field_skill: 카탈로그 템플릿(templateId) 또는 커스텀 도형 기반 현장 기술·합체기 생성/갱신
// - configure_field_boss: 거대 보스 다부위 파괴·필살 차징 속성 락·반격 약점·폭뢰석 규격 저작
// - author_field_command_scene: 자연어 1회 호출로 전술 지형(수면 해자·엄폐 기둥)·파티 전술키트/합체기·정규 필드칩 심볼 인카운트·다부위 보스전을 원자적으로 조립

import { isGeneratedMonsterSprite } from "@/assets/generatedMonsterSprites";
import { giantBossPageGraphic, matchGiantBossCharset } from "@/assets/giantBossCharsets";
import { buildFieldGrid } from "@/battle/fieldCommandPhysics";
import { isPassable } from "@/project/collision";
import { normalizeEnemyRecord, normalizeTroopRecord } from "@/project/databaseEnemyTroopRecordModel";
import { normalizeSkillRecord } from "@/project/databaseRecordModel";
import { standInOriginalArt } from "@/project/defaults/currentMonsterStandIns";
import {
  FIELD_BOSS_BREAK_EFFECTS,
  FIELD_COMMAND_COMMAND_LAYOUTS,
  FIELD_COMMAND_DAMAGE_STYLES,
  FIELD_COMMAND_ENEMY_HUD_MODES,
  FIELD_COMMAND_FIELD_GUIDES,
  FIELD_COMMAND_HUD_SKINS,
  FIELD_COMMAND_HUD_WINDOWS,
  FIELD_COMMAND_PARTY_LAYOUTS,
  FIELD_COMMAND_PRESETS,
  FIELD_SKILL_COMBO_ZONES,
  FIELD_SKILL_DISPLACES,
  FIELD_SKILL_ELEMENTS,
  FIELD_SKILL_LOS,
  FIELD_SKILL_MOVES,
  FIELD_SKILL_SHAPES,
  applyFieldCommandPreset,
  defaultFieldBossParts,
  isFieldCommandCommandLayout,
  isFieldCommandDamageStyle,
  isFieldCommandEnemyHudMode,
  isFieldCommandFieldGuides,
  isFieldCommandHudSkin,
  isFieldCommandHudWindow,
  isFieldCommandMapMode,
  isFieldCommandPartyLayout,
  isFieldCommandPreset,
  normalizeEnemyFieldBossProfile,
  normalizeFieldCommandConfig,
  normalizeFieldSkillProfile,
  selectFieldCommandHudSkin,
} from "@/project/fieldCommandCombat";
import { buildFieldMonsterEvent } from "@/project/fieldMonsterTemplate";
import {
  FIELD_SKILL_CATALOG,
  FIELD_SKILL_CATEGORY_LABELS,
  buildSkillFromFieldTemplate,
  findFieldSkillTemplate,
  type FieldSkillCatalogCategory,
} from "@/project/fieldSkillCatalog";
import type {
  ActorRecord,
  EnemyFieldBossPart,
  EnemyRecord,
  EventPageGraphic,
  FieldCommandPreset,
  FieldSkillElement,
  FieldSkillProfile,
  GameMap,
  Project,
  SkillRecord,
} from "@/project/types";
import { charsetGraphic } from "./eventCompile";
import { assertEventShape, upsertEventIntoMap } from "./eventTools";
import { fieldGraphicForBattler } from "./fieldEnemyGraphics";
import { ensureNamedSwitch } from "./flagHelpers";
import { requireMap } from "./mapHelpers";
import { ToolError, type ToolDefinition, type ToolExecResult } from "./types";

const listFieldSkillCatalog: ToolDefinition = {
  name: "list_field_skill_catalog",
  description:
    "현장 커맨드 전투용 표준 전술 스킬 및 2·3인 합체기 카탈로그(16종)를 조회한다. 반환된 templateId를 upsert_field_skill에 바로 넘길 수 있다.",
  mode: "read",
  domains: ["database"],
  parameters: {
    type: "object",
    properties: {
      category: {
        type: "string",
        enum: ["solo-ray", "solo-aoe", "solo-control", "dual-combo", "triple-combo"],
        description: "필터링할 전술 분류(생략 시 전체 16종 반환)",
      },
    },
  },
  run(_draft, args): ToolExecResult {
    const cat = typeof args.category === "string" ? (args.category as FieldSkillCatalogCategory) : undefined;
    const items = cat ? FIELD_SKILL_CATALOG.filter((t) => t.category === cat) : FIELD_SKILL_CATALOG;
    return {
      summary: `현장 전술 스킬 카탈로그 ${items.length}종 조회`,
      data: {
        count: items.length,
        templates: items.map((t) => ({
          templateId: t.templateId,
          category: t.category,
          categoryLabel: FIELD_SKILL_CATEGORY_LABELS[t.category],
          name: t.name,
          archetype: t.archetype,
          mpCost: t.mpCost,
          power: t.power,
          comboCount: t.comboCount ?? 1,
          tacticalSummary: t.tacticalSummary,
          fieldSkill: t.fieldSkill,
        })),
      },
    };
  },
};

const setFieldCommandCombat: ToolDefinition = {
  name: "set_field_command_combat",
  description:
    "크로노식 심리스 현장 커맨드 전투(system.fieldCommand)를 설정한다. mapId를 주면 해당 맵의 현장 전투 모드(classic/tacticalMove/terrainPhysics/off)도 함께 지정한다.",
  mode: "write",
  domains: ["map", "database"],
  parameters: {
    type: "object",
    properties: {
      enabled: { type: "boolean", description: "시스템 전역 현장 커맨드 전투 활성 여부" },
      preset: {
        type: "string",
        enum: [...FIELD_COMMAND_PRESETS],
        description: "classic(정통 합체기) | tacticalMove(반경 이동·각도) | terrainPhysics(기둥 엄폐·넉백·수면감전)",
      },
      mapId: { type: "string", description: "함께 설정할 대상 맵 ID(생략 가능)" },
      mapMode: {
        type: "string",
        enum: [...FIELD_COMMAND_PRESETS, "off"],
        description: "해당 맵 전용 프리셋 또는 off(표준 전투 강제)",
      },
      moveRadiusTiles: { type: "number" },
      terrainPhysics: { type: "boolean" },
      wallSlamBonusPercent: { type: "integer" },
      waterChainLightning: { type: "boolean" },
      lavaHazardPercent: { type: "integer" },
      enemyRoamRadius: { type: "number" },
      hudSkin: {
        type: "string",
        enum: [...FIELD_COMMAND_HUD_SKINS],
        description:
          "HUD 프리셋(8종): splitSlot(다크스틸 2창·슬롯 팝업·기본) | classicDock(감청색 고전 3창 도크) | actorRing(캐릭터 옆 키 링 & 턴 바) | topArcade(상단 파티 박스 & 아이콘 독) | portraitCards(왕국 초상 카드 & 보스 바) | grimoireLedger(양피지 전술 서책 & 턴 표) | minimalStrip(어반 사선 블레이드) | cinemaBare(시네마틱 무테 레터박스)",
      },
      hudPartyLayout: {
        type: "string",
        enum: [...FIELD_COMMAND_PARTY_LAYOUTS],
        description: "파티 상태창 배치 축 오버라이드 (splitTube | bottomTable | portraitCards | topBoxes | compactPills | angledStrip)",
      },
      hudCommandLayout: {
        type: "string",
        enum: [...FIELD_COMMAND_COMMAND_LAYOUTS],
        description: "명령창 배치 축 오버라이드 (slotPopup | classic3Line | classic2Col | actorKeys | bottomIcons | slashFan)",
      },
      hudWindow: {
        type: "string",
        enum: [...FIELD_COMMAND_HUD_WINDOWS],
        description: "창 질감 오버라이드: auto | darkSteel | slate | royalBlue | goldBevel | parchment | obsidian | popSlash | bare",
      },
      hudEnemyPlate: {
        type: "string",
        enum: [...FIELD_COMMAND_ENEMY_HUD_MODES],
        description: "적 정보 표시 축: bottomList(좌하단 적 목록·마릿수) | bossOnly(거대보스·차징만) | always(상시) | minimal(숨김)",
      },
      hudFieldGuides: {
        type: "string",
        enum: [...FIELD_COMMAND_FIELD_GUIDES],
        description: "전장 가이드 축: purePixel(순수 도트 전장·손가락 커서만) | aimOnly(조준 중에만 도형) | fullTactical(전체 가이드)",
      },
      hudTurnOrder: { type: "boolean", description: "상단 턴 순서 타임라인 표시 여부" },
      hudDamageStyle: {
        type: "string",
        enum: [...FIELD_COMMAND_DAMAGE_STYLES],
        description: "데미지 숫자 연출: pixelBounce(고전 순백 도트 바운스) | modernPop(외곽선 팝아웃 & 배지)",
      },
      hudQteRing: { type: "boolean", description: "공격·방어 저스트 타이밍 링(QTE) 활성 여부" },
      hudPresetGear: { type: "boolean", description: "전투 중 우상단 규칙·HUD 빠른 전환 기어 표시 여부" },
    },
    required: ["enabled"],
  },
  run(draft, args): ToolExecResult {
    const map = typeof args.mapId === "string" && args.mapId.trim() ? requireMap(draft, args.mapId.trim()) : undefined;
    const preset: FieldCommandPreset = isFieldCommandPreset(args.preset)
      ? args.preset
      : draft.system.fieldCommand?.preset ?? "classic";
    const skinSwitched = isFieldCommandHudSkin(args.hudSkin) && args.hudSkin !== draft.system.fieldCommand?.hudSkin;
    const baseCfg = skinSwitched
      ? selectFieldCommandHudSkin(draft.system.fieldCommand, args.hudSkin as typeof FIELD_COMMAND_HUD_SKINS[number])
      : draft.system.fieldCommand;
    const seeded = applyFieldCommandPreset(preset, baseCfg);
    const normalized = normalizeFieldCommandConfig({
      ...seeded,
      ...(baseCfg ?? {}),
      enabled: args.enabled === true,
      preset,
      ...(typeof args.moveRadiusTiles === "number" ? { moveRadiusTiles: args.moveRadiusTiles } : {}),
      ...(typeof args.terrainPhysics === "boolean" ? { terrainPhysics: args.terrainPhysics } : {}),
      ...(typeof args.wallSlamBonusPercent === "number" ? { wallSlamBonusPercent: args.wallSlamBonusPercent } : {}),
      ...(typeof args.waterChainLightning === "boolean" ? { waterChainLightning: args.waterChainLightning } : {}),
      ...(typeof args.lavaHazardPercent === "number" ? { lavaHazardPercent: args.lavaHazardPercent } : {}),
      ...(typeof args.enemyRoamRadius === "number" ? { enemyRoamRadius: args.enemyRoamRadius } : {}),
      ...(isFieldCommandHudSkin(args.hudSkin) ? { hudSkin: args.hudSkin } : {}),
      ...(isFieldCommandPartyLayout(args.hudPartyLayout) ? { hudPartyLayout: args.hudPartyLayout } : {}),
      ...(isFieldCommandCommandLayout(args.hudCommandLayout) ? { hudCommandLayout: args.hudCommandLayout } : {}),
      ...(isFieldCommandHudWindow(args.hudWindow) ? { hudWindow: args.hudWindow } : {}),
      ...(isFieldCommandEnemyHudMode(args.hudEnemyPlate) ? { hudEnemyPlate: args.hudEnemyPlate } : {}),
      ...(isFieldCommandFieldGuides(args.hudFieldGuides) ? { hudFieldGuides: args.hudFieldGuides } : {}),
      ...(typeof args.hudTurnOrder === "boolean" ? { hudTurnOrder: args.hudTurnOrder } : {}),
      ...(isFieldCommandDamageStyle(args.hudDamageStyle) ? { hudDamageStyle: args.hudDamageStyle } : {}),
      ...(typeof args.hudQteRing === "boolean" ? { hudQteRing: args.hudQteRing } : {}),
      ...(typeof args.hudPresetGear === "boolean" ? { hudPresetGear: args.hudPresetGear } : {}),
    });
    draft.system.fieldCommand = normalized;

    // 3인 파티 필드 동행이 자연스럽게 이어지도록 companions.fromParty 기본 보강
    if (args.enabled === true) {
      draft.system.companions = { ...(draft.system.companions ?? {}), fromParty: true };
    }

    let mapNote = "";
    if (map) {
      const requestedMapMode = isFieldCommandMapMode(args.mapMode)
        ? args.mapMode
        : args.enabled === true
          ? preset
          : "off";
      map.fieldCommandPreset = requestedMapMode;
      mapNote = `, 맵 '${map.name}' 모드=${requestedMapMode}`;
    }
    return {
      summary: `현장 커맨드 전투 ${normalized?.enabled ? `활성(${preset})` : "비활성"}${mapNote}`,
      data: { fieldCommand: normalized ?? null, mapId: map?.id ?? null },
    };
  },
};

const upsertFieldSkill: ToolDefinition = {
  name: "upsert_field_skill",
  description:
    "현장 커맨드 전투용 공간 기술(직선 관통·원형 범위·도약·넉백·인력 몰이·수면 감전·2~3인 합체기)을 생성하거나 갱신한다. templateId(예: ray_lightning, ctrl_cone_slam, dual_x_strike, triple_delta_triad)를 주면 16종 표준 카탈로그에서 즉시 생성한다.",
  mode: "write",
  domains: ["database"],
  parameters: {
    type: "object",
    properties: {
      skillId: { type: "string", description: "생성·갱신할 스킬 ID (templateId 사용 시 생략 가능)" },
      templateId: {
        type: "string",
        enum: FIELD_SKILL_CATALOG.map((t) => t.templateId),
        description: "표준 전술 스킬 카탈로그 템플릿 ID (지정 시 도형·위력·설명 기본값 자동 채움)",
      },
      name: { type: "string" },
      description: { type: "string" },
      mpCost: { type: "integer" },
      power: { type: "integer" },
      statistic: { type: "string", enum: ["attack", "mind"] },
      isHeal: { type: "boolean" },
      comboActorIds: { type: "array", items: { type: "string" }, maxItems: 4 },
      shape: { type: "string", enum: [...FIELD_SKILL_SHAPES] },
      rangeTiles: { type: "number" },
      radiusTiles: { type: "number" },
      moveUser: { type: "string", enum: [...FIELD_SKILL_MOVES] },
      displace: { type: "string", enum: [...FIELD_SKILL_DISPLACES] },
      displaceTiles: { type: "integer" },
      lineOfSight: { type: "string", enum: [...FIELD_SKILL_LOS] },
      comboZone: { type: "string", enum: [...FIELD_SKILL_COMBO_ZONES] },
      element: { type: "string", enum: [...FIELD_SKILL_ELEMENTS] },
      breaksCharge: { type: "boolean" },
      learnActorId: { type: "string", description: "지정 시 해당 액터의 초기 습득 스킬에 자동 등록" },
    },
  },
  run(draft, args): ToolExecResult {
    const tpl = typeof args.templateId === "string" ? findFieldSkillTemplate(args.templateId) : undefined;
    if (typeof args.templateId === "string" && args.templateId.trim() && !tpl) {
      throw new ToolError(
        `알 수 없는 templateId '${args.templateId}' — 가능한 값: ${FIELD_SKILL_CATALOG.map((t) => t.templateId).join(", ")}`,
        { code: "INVALID_ARGS" },
      );
    }

    const rawId = typeof args.skillId === "string" && args.skillId.trim()
      ? args.skillId.trim()
      : tpl
        ? `skill_fc_${tpl.templateId}`
        : "";
    if (!rawId) {
      throw new ToolError("skillId 또는 templateId 중 하나는 반드시 지정해야 합니다.", { code: "INVALID_ARGS" });
    }

    const existingIdx = draft.database.skills.findIndex((s) => s.id === rawId);
    const existing = existingIdx >= 0 ? draft.database.skills[existingIdx] : undefined;

    const baseProfile = tpl?.fieldSkill ?? existing?.fieldSkill;
    const chosenShape = (typeof args.shape === "string" ? args.shape : baseProfile?.shape) as FieldSkillProfile["shape"] | undefined;
    if (!chosenShape) {
      throw new ToolError("신규 커스텀 현장 기술에는 shape 또는 templateId 가 필요합니다.", { code: "INVALID_ARGS" });
    }

    const fieldSkill = normalizeFieldSkillProfile({
      ...(baseProfile ?? {}),
      shape: chosenShape,
      rangeTiles: typeof args.rangeTiles === "number" ? args.rangeTiles : baseProfile?.rangeTiles ?? 6,
      radiusTiles: typeof args.radiusTiles === "number" ? args.radiusTiles : baseProfile?.radiusTiles ?? 1.8,
      ...(typeof args.moveUser === "string" ? { moveUser: args.moveUser as FieldSkillProfile["moveUser"] } : {}),
      ...(typeof args.displace === "string" ? { displace: args.displace as FieldSkillProfile["displace"] } : {}),
      ...(typeof args.displaceTiles === "number" ? { displaceTiles: args.displaceTiles } : {}),
      ...(typeof args.lineOfSight === "string" ? { lineOfSight: args.lineOfSight as FieldSkillProfile["lineOfSight"] } : {}),
      ...(typeof args.comboZone === "string" ? { comboZone: args.comboZone as FieldSkillProfile["comboZone"] } : {}),
      ...(typeof args.element === "string" ? { element: args.element as FieldSkillElement } : {}),
      ...(typeof args.breaksCharge === "boolean" ? { breaksCharge: args.breaksCharge } : {}),
    });

    const isHeal = typeof args.isHeal === "boolean" ? args.isHeal : Boolean(tpl?.isHeal);
    const stat = args.statistic === "mind" || (!args.statistic && tpl?.statistic === "mind") ? "mind" : "attack";
    const comboIds = Array.isArray(args.comboActorIds)
      ? args.comboActorIds.map((x) => String(x).trim()).filter(Boolean)
      : existing?.comboActorIds;

    const nextSkill: SkillRecord = normalizeSkillRecord({
      ...(existing ?? {
        id: rawId,
        name: (typeof args.name === "string" && args.name.trim()) ? args.name.trim() : (tpl?.name ?? rawId),
        description: tpl?.description ?? "",
        type: "normal",
        scope: isHeal ? "allAllies" : "enemy",
        mpCost: { flat: tpl?.mpCost ?? 8, percentMax: 0 },
        power: tpl?.power ?? 32,
        hitRate: 100,
        successRate: 100,
        variance: 10,
        effect: isHeal
          ? { kind: "healing" as const, statistic: "mind" as const, affects: "hp" as const }
          : { kind: "damage" as const, statistic: stat, affects: "hp" as const },
        stateEffects: [],
      }),
      id: rawId,
      ...(typeof args.name === "string" && args.name.trim() ? { name: args.name.trim() } : {}),
      ...(typeof args.description === "string" && args.description.trim() ? { description: args.description.trim() } : {}),
      ...(typeof args.mpCost === "number" ? { mpCost: { flat: Math.max(0, Math.round(args.mpCost)), percentMax: 0 } } : {}),
      ...(typeof args.power === "number" ? { power: Math.max(1, Math.round(args.power)) } : {}),
      ...(comboIds && comboIds.length >= 2 ? { comboActorIds: comboIds } : {}),
      fieldSkill,
    });

    if (existingIdx >= 0) draft.database.skills[existingIdx] = nextSkill;
    else draft.database.skills.push(nextSkill);

    const learnerIds = new Set<string>();
    if (typeof args.learnActorId === "string" && args.learnActorId.trim()) learnerIds.add(args.learnActorId.trim());
    if (comboIds && comboIds.length >= 2 && comboIds[0]) learnerIds.add(comboIds[0]);
    for (const aid of learnerIds) {
      const actor = draft.database.actors.find((a) => a.id === aid);
      if (actor && !actor.learnedSkills.some((l) => l.skillId === rawId)) {
        actor.learnedSkills.push({ level: 1, skillId: rawId });
      }
    }

    return {
      summary: `현장 기술 '${nextSkill.name}'(${rawId})${tpl ? ` [카탈로그:${tpl.templateId}]` : ""} ${existingIdx >= 0 ? "갱신" : "추가"} 완료`,
      data: { skillId: rawId, templateId: tpl?.templateId ?? null, fieldSkill },
    };
  },
};

const configureFieldBoss: ToolDefinition = {
  name: "configure_field_boss",
  description:
    "적(EnemyRecord)에 현장 커맨드 전투용 거대 보스 다부위 파괴·차징 속성 락·반격 약점·화염 폭뢰석 프로필(fieldBoss)을 설정한다.",
  mode: "write",
  domains: ["database"],
  parameters: {
    type: "object",
    properties: {
      enemyId: { type: "string" },
      widthTiles: { type: "integer" },
      heightTiles: { type: "integer" },
      chargeTitle: { type: "string" },
      chargeKind: { type: "string", enum: ["cone", "slam"] },
      chargeLocks: { type: "array", items: { type: "string", enum: [...FIELD_SKILL_ELEMENTS] }, maxItems: 4 },
      counterBreakerElement: { type: "string", enum: [...FIELD_SKILL_ELEMENTS] },
      magmaCrystals: { type: "integer" },
      parts: {
        type: "array",
        maxItems: 5,
        items: {
          type: "object",
          properties: {
            partId: { type: "string" },
            label: { type: "string" },
            offsetX: { type: "number" },
            offsetY: { type: "number" },
            hpPercent: { type: "integer" },
            isCore: { type: "boolean" },
            breakEffect: { type: "string", enum: [...FIELD_BOSS_BREAK_EFFECTS] },
          },
          required: ["label", "offsetX", "offsetY", "breakEffect"],
        },
      },
    },
    required: ["enemyId", "widthTiles", "heightTiles"],
  },
  run(draft, args): ToolExecResult {
    const enemyId = String(args.enemyId ?? "").trim();
    const idx = draft.database.enemies.findIndex((e) => e.id === enemyId);
    if (idx < 0) throw new ToolError(`적 레코드 '${enemyId}' 를 찾을 수 없습니다.`, { code: "NOT_FOUND" });
    const enemy = draft.database.enemies[idx]!;
    const w = Math.max(1, Math.min(12, Math.round(Number(args.widthTiles) || 3)));
    const h = Math.max(1, Math.min(12, Math.round(Number(args.heightTiles) || 3)));

    const fieldBoss = normalizeEnemyFieldBossProfile({
      widthTiles: w,
      heightTiles: h,
      chargeTitle: typeof args.chargeTitle === "string" ? args.chargeTitle : undefined,
      chargeKind: args.chargeKind === "cone" || args.chargeKind === "slam" ? args.chargeKind : undefined,
      chargeLocks: Array.isArray(args.chargeLocks) ? (args.chargeLocks as FieldSkillElement[]) : undefined,
      counterBreakerElement: typeof args.counterBreakerElement === "string"
        ? (args.counterBreakerElement as FieldSkillElement)
        : undefined,
      magmaCrystals: typeof args.magmaCrystals === "number" ? args.magmaCrystals : 2,
      parts: Array.isArray(args.parts) ? (args.parts as EnemyFieldBossPart[]) : defaultFieldBossParts(w, h),
    });

    draft.database.enemies[idx] = normalizeEnemyRecord({
      ...enemy,
      role: "boss",
      fieldBoss,
    });

    return {
      summary: `거대 보스 '${enemy.name}'(${w}×${h}) 현장 다부위·차징 락 프로필 설정 완료`,
      data: { enemyId, fieldBoss },
    };
  },
};

type MapTileset = Project["tilesets"][string];

function findWaterLowerTileIndex(tileset: MapTileset | undefined): number | undefined {
  if (!tileset) return undefined;
  // 1) Prefer curated interior water group (e.g. beodeul:water_clear_brook = 56704, pure interior fill without stone wall borders)
  for (const grp of tileset.tileGroups ?? []) {
    if (/water_clear_brook|맑은 여울물|비취 연못물|^beodeul:water$/i.test(`${grp.id} ${grp.name}`) && grp.tileIds.length > 0) {
      return grp.tileIds[0];
    }
  }
  // 2) Autotile interior variant (mask 255 = full interior water without border corners)
  for (const ag of tileset.autotileGroups ?? []) {
    if (/여울|연못|맑은 물|수면|water/i.test(`${ag.id} ${ag.name}`) && !/바다|용암|독/.test(`${ag.id} ${ag.name}`)) {
      const interior = ag.variantMap?.[255] ?? ag.phaseVariants?.maps?.[0]?.[255] ?? ag.memberTileIds?.[0];
      if (typeof interior === "number") return interior;
    }
  }
  // 3) Fallback to tileMeta scan
  if (!tileset.tileMeta) return undefined;
  for (let i = 0; i < tileset.tileMeta.length; i += 1) {
    const meta = tileset.tileMeta[i];
    if (!meta) continue;
    const text = `${meta.label ?? ""} ${(meta.tags ?? []).join(" ")}`.toLowerCase();
    if (/맑은 물|얕은 물|물웅덩이|연못|수면|강물|여울|^water\b/.test(text) && !/용암|독|깊은 바다/.test(text)) {
      return i;
    }
  }
  return undefined;
}

function findCoverPillarUpperTileIndex(tileset: MapTileset | undefined): number | undefined {
  if (!tileset?.tileMeta) return undefined;
  const pass = tileset.passability ?? [];
  for (let i = 0; i < tileset.tileMeta.length; i += 1) {
    const meta = tileset.tileMeta[i];
    if (!meta) continue;
    const flag = pass[i] as unknown;
    // Solid obstacle (impassable = 0 / blocked) with single-cell rock/pillar/crate/boulder semantics
    const isBlocked = flag === 0 || (typeof flag === "object" && flag !== null && !Object.values(flag as Record<string, unknown>).some(Boolean));
    if (!isBlocked) continue;
    const text = `${meta.label ?? ""} ${(meta.tags ?? []).join(" ")}`.toLowerCase();
    if (/바위|돌기둥|기둥|석상|나무통|상자|암석|boulder|rock|pillar|crate/.test(text) && !/지붕|벽면|절벽|나무 위/.test(text)) {
      return i;
    }
  }
  return undefined;
}

function resolveFieldSymbolGraphicForEnemy(enemy: EnemyRecord | undefined, forceGiant3x3?: boolean): EventPageGraphic {
  if (forceGiant3x3) {
    const m = matchGiantBossCharset(`${enemy?.name ?? ""} ${enemy?.id ?? ""}`, { bossContext: true });
    return giantBossPageGraphic(m?.characterIndex ?? 0, "down", m?.asset.textureKey);
  }
  const giant = matchGiantBossCharset(`${enemy?.name ?? ""} ${enemy?.id ?? ""}`, { bossContext: enemy?.role === "boss" });
  if (giant) {
    return giantBossPageGraphic(giant.characterIndex, "down", giant.asset.textureKey);
  }
  if (enemy?.walkChip?.characterResourceId) {
    return charsetGraphic(enemy.walkChip.characterResourceId, enemy.walkChip.characterIndex ?? 0);
  }
  const trueArt = standInOriginalArt(enemy) ?? enemy?.monsterResourceId;
  const nativeCell = fieldGraphicForBattler(trueArt) ?? fieldGraphicForBattler(enemy?.monsterResourceId);
  if (nativeCell) {
    return charsetGraphic(nativeCell.textureKey, nativeCell.characterIndex);
  }
  if (enemy?.monsterResourceId && isGeneratedMonsterSprite(enemy.monsterResourceId)) {
    return { sprite: { type: "bundled", id: enemy.monsterResourceId }, direction: "down", pattern: 0 };
  }
  return charsetGraphic("tex_easyrpg_charset_monster1", 0);
}

function findCleanArenaAnchor(project: Project, map: GameMap, reqX?: number, reqY?: number): { x: number; y: number } {
  const occupied = new Set<string>();
  for (const ev of map.events ?? []) {
    occupied.add(`${ev.x},${ev.y}`);
  }
  if (project.startMapId === map.id) {
    for (let dy = -2; dy <= 2; dy += 1) {
      for (let dx = -2; dx <= 2; dx += 1) {
        occupied.add(`${project.startPos.x + dx},${project.startPos.y + dy}`);
      }
    }
  }

  const fitsArena = (ax: number, ay: number): boolean => {
    if (ax < 3 || ax >= map.width - 3 || ay < 2 || ay >= map.height - 5) return false;
    if (occupied.has(`${ax},${ay}`)) return false;
    // Check enemy anchor + flanking guard tiles + hero fan-out row (ay + 3)
    const mustPass: Array<readonly [number, number]> = [
      [ax, ay],
      [ax - 2, ay],
      [ax + 2, ay],
      [ax, ay + 3],
      [ax - 1, ay + 3],
      [ax + 1, ay + 3],
    ];
    return mustPass.every(([cx, cy]) => isPassable(project, map, cx, cy));
  };

  if (typeof reqX === "number" && typeof reqY === "number") {
    const rx = Math.round(reqX), ry = Math.round(reqY);
    if (rx >= 1 && rx < map.width - 1 && ry >= 1 && ry < map.height - 2 && isPassable(project, map, rx, ry)) {
      return { x: rx, y: ry };
    }
  }

  const cx = Math.floor(map.width / 2);
  const cy = Math.max(3, Math.floor(map.height * 0.36));
  for (let r = 0; r <= Math.max(map.width, map.height); r += 1) {
    for (let dy = -r; dy <= r; dy += 1) {
      for (let dx = -r; dx <= r; dx += 1) {
        if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
        if (fitsArena(cx + dx, cy + dy)) return { x: cx + dx, y: cy + dy };
      }
    }
  }
  return { x: Math.min(map.width - 2, Math.max(1, cx)), y: Math.min(map.height - 3, Math.max(2, cy)) };
}

function equipPartyWithCatalogKit(draft: Project): string[] {
  const activeIds = draft.system.startActorIds.length > 0
    ? draft.system.startActorIds.slice(0, 3)
    : draft.database.actors.slice(0, 3).map((a) => a.id);
  const actors = activeIds
    .map((id) => draft.database.actors.find((a) => a.id === id))
    .filter((a): a is ActorRecord => Boolean(a));
  const equippedSkillIds: string[] = [];

  const ensureSkillAndLearn = (tplId: string, actor: ActorRecord, comboActorIds?: readonly string[]): void => {
    const tpl = findFieldSkillTemplate(tplId);
    if (!tpl) return;
    const skillId = comboActorIds && comboActorIds.length >= 2
      ? `skill_fc_${tpl.templateId}_${comboActorIds.join("_")}`
      : `skill_fc_${tpl.templateId}`;
    if (!draft.database.skills.some((s) => s.id === skillId)) {
      draft.database.skills.push(buildSkillFromFieldTemplate(tpl, { skillId, comboActorIds }));
    }
    if (!actor.learnedSkills.some((l) => l.skillId === skillId)) {
      actor.learnedSkills.push({ level: 1, skillId });
    }
    equippedSkillIds.push(skillId);
  };

  actors.forEach((actor, idx) => {
    const cls = draft.database.classes.find((c) => c.id === actor.classId);
    const hay = `${actor.id} ${actor.name} ${cls?.id ?? ""} ${cls?.name ?? ""}`.toLowerCase();
    if (/cleric|healer|mage|wizard|witch|chrono|priest|성직|사제|마도|마법|마녀|현자/.test(hay)) {
      ensureSkillAndLearn("aoe_sky_judgment", actor);
      ensureSkillAndLearn("ray_ice_lance", actor);
      ensureSkillAndLearn("support_resonance_heal", actor);
    } else if (/ranger|archer|gunner|sniper|궁수|사수|총사/.test(hay)) {
      ensureSkillAndLearn("ray_lightning", actor);
      ensureSkillAndLearn("aoe_frost_blast", actor);
    } else if (/ninja|scout|rogue|thief|닌자|정찰|도적|암살/.test(hay)) {
      ensureSkillAndLearn("ctrl_shadow_vortex", actor);
      ensureSkillAndLearn("ray_lightning", actor);
    } else if (/monk|brawler|guardian|무도|격투|수호/.test(hay)) {
      ensureSkillAndLearn("ctrl_cone_slam", actor);
      ensureSkillAndLearn("ctrl_monk_spin", actor);
    } else if (idx === 1) {
      ensureSkillAndLearn("ray_lightning", actor);
      ensureSkillAndLearn("ctrl_shadow_vortex", actor);
    } else if (idx === 2) {
      ensureSkillAndLearn("aoe_sky_judgment", actor);
      ensureSkillAndLearn("support_resonance_heal", actor);
    } else {
      ensureSkillAndLearn("ray_slash", actor);
      ensureSkillAndLearn("ctrl_cone_slam", actor);
    }
  });

  if (actors.length >= 2) {
    ensureSkillAndLearn("dual_x_strike", actors[0]!, [actors[0]!.id, actors[1]!.id]);
  }
  if (actors.length >= 3) {
    ensureSkillAndLearn("dual_falcon_line", actors[1]!, [actors[1]!.id, actors[2]!.id]);
    ensureSkillAndLearn("triple_delta_triad", actors[0]!, [actors[0]!.id, actors[1]!.id, actors[2]!.id]);
  }

  return equippedSkillIds;
}

const authorFieldCommandScene: ToolDefinition = {
  name: "author_field_command_scene",
  description:
    "크로노식 심리스 현장 커맨드 전투 장면을 1회 호출로 완성한다: (1) 시스템·맵 프리셋 활성화, (2) 선택적 전도성 얕은 물 해자·엄폐 바위 기둥 배치, (3) 파티 전술 스킬·2/3인 합체기 카탈로그 장착, (4) 적 무리/다부위 보스 및 정규 필드 걷기 칩셋 심볼 인카운트 배치 후 통행 가능성을 검증한다.",
  mode: "write",
  domains: ["map", "event", "database"],
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string", description: "대상 맵 ID (생략 시 시작 맵)" },
      preset: {
        type: "string",
        enum: [...FIELD_COMMAND_PRESETS],
        description: "classic | tacticalMove | terrainPhysics (기본값 terrainPhysics)",
      },
      anchorX: { type: "integer", description: "심볼 인카운트 배치 X 좌표 (생략 시 자동 탐색)" },
      anchorY: { type: "integer", description: "심볼 인카운트 배치 Y 좌표 (생략 시 자동 탐색)" },
      troopId: { type: "string", description: "기존 적 그룹 ID (생략 시 enemyIds 또는 기본 전술 편대로 생성)" },
      enemyIds: {
        type: "array",
        items: { type: "string" },
        maxItems: 5,
        description: "새 전투 편대에 넣을 적 ID 목록 (예: ['enemy_stone_golem', 'enemy_cave_bat', 'enemy_cave_bat'])",
      },
      boss: {
        type: "object",
        description: "지정 시 선두 적을 다부위·차징 락 현장 보스로 승격·구성",
        properties: {
          enemyId: { type: "string" },
          name: { type: "string" },
          giant3x3: { type: "boolean", description: "true 시 48×48px 3×3 거대 보스 걷기 칩(UndeadBoss1) 적용" },
          widthTiles: { type: "integer" },
          heightTiles: { type: "integer" },
          chargeTitle: { type: "string" },
          chargeKind: { type: "string", enum: ["cone", "slam"] },
          chargeLocks: { type: "array", items: { type: "string", enum: [...FIELD_SKILL_ELEMENTS] }, maxItems: 4 },
          counterBreakerElement: { type: "string", enum: [...FIELD_SKILL_ELEMENTS] },
        },
      },
      waterTrench: { type: "boolean", description: "적 전열 바닥에 전도성 얕은 물(수면 감전 연쇄용) 배치 여부" },
      coverPillars: { type: "boolean", description: "전장 좌우에 엄폐·벽 격돌용 바위/기둥 배치 여부" },
      equipPartyKit: { type: "boolean", description: "파티원에게 전술 카탈로그 기술·2/3인 합체기 자동 부여 여부 (기본 true)" },
      eventId: { type: "string" },
      eventName: { type: "string" },
      introLine: { type: "string", description: "전투 직전 대사 1줄" },
      victoryLine: { type: "string", description: "전투 승리 직후 대사 1줄" },
    },
  },
  run(draft, args): ToolExecResult {
    const targetMapId = typeof args.mapId === "string" && args.mapId.trim() ? args.mapId.trim() : draft.startMapId;
    const map = requireMap(draft, targetMapId);
    const preset: FieldCommandPreset = isFieldCommandPreset(args.preset) ? args.preset : "terrainPhysics";

    // 1) Enable Field Command Combat on system + target map + 3-hero party followers
    draft.system.fieldCommand = normalizeFieldCommandConfig({
      ...applyFieldCommandPreset(preset),
      enabled: true,
      preset,
    });
    draft.system.companions = { ...(draft.system.companions ?? {}), fromParty: true };
    map.fieldCommandPreset = preset;

    // Ensure at least 3 starting party actors (both system.startActorIds AND session.partyActorIds for Editor Test Play!) so Dual & Triple Techs shine!
    if (draft.system.startActorIds.length < 3 && draft.database.actors.length >= 3) {
      const nextParty = [...draft.system.startActorIds];
      for (const actor of draft.database.actors) {
        if (!nextParty.includes(actor.id)) nextParty.push(actor.id);
        if (nextParty.length >= 3) break;
      }
      draft.system.startActorIds = nextParty;
    }
    if (draft.session && draft.session.partyActorIds.length < draft.system.startActorIds.length) {
      draft.session.partyActorIds = [...draft.system.startActorIds];
    }

    // 2) Resolve or configure Enemy Troop & Optional Field Boss
    const bossArg = args.boss && typeof args.boss === "object" ? (args.boss as Record<string, unknown>) : undefined;
    let resolvedTroopId = typeof args.troopId === "string" && args.troopId.trim() ? args.troopId.trim() : "";
    let troop = resolvedTroopId ? draft.database.troops.find((t) => t.id === resolvedTroopId) : undefined;

    if (!troop) {
      const requestedEnemies = Array.isArray(args.enemyIds)
        ? args.enemyIds.map((x) => String(x).trim()).filter((id) => draft.database.enemies.some((e) => e.id === id))
        : [];
      const bossEnemyId = typeof bossArg?.enemyId === "string" && draft.database.enemies.some((e) => e.id === bossArg.enemyId)
        ? String(bossArg.enemyId)
        : undefined;
      const fallbackLead = bossEnemyId
        ?? requestedEnemies[0]
        ?? draft.database.enemies.find((e) => /dragon|golem|skeleton|slime/i.test(e.id))?.id
        ?? draft.database.enemies[0]?.id;
      if (!fallbackLead) {
        throw new ToolError("프로젝트에 적(EnemyRecord)이 하나도 없습니다.", { code: "NOT_FOUND" });
      }
      const fallbackGuard = draft.database.enemies.find((e) => e.id !== fallbackLead && /slime|bat|skeleton/i.test(e.id))?.id ?? fallbackLead;
      const memberEnemyIds = requestedEnemies.length > 0
        ? requestedEnemies
        : bossArg
          ? [fallbackLead, fallbackGuard, fallbackGuard]
          : [fallbackLead, fallbackGuard];
      resolvedTroopId = resolvedTroopId || `troop_fc_${map.id}_${(map.events?.length ?? 0) + 1}`;
      const leadRec = draft.database.enemies.find((e) => e.id === memberEnemyIds[0]);
      troop = normalizeTroopRecord({
        id: resolvedTroopId,
        name: `${leadRec?.name ?? "전술"} 정예 편대`,
        enemyIds: memberEnemyIds,
        members: memberEnemyIds.map((enemyId, idx) => ({
          enemyId,
          x: idx === 0 ? 160 : idx === 1 ? 96 : 224,
          y: idx === 0 ? 88 : 108,
        })),
      });
      const existingTroopIdx = draft.database.troops.findIndex((t) => t.id === resolvedTroopId);
      if (existingTroopIdx >= 0) draft.database.troops[existingTroopIdx] = troop;
      else draft.database.troops.push(troop);
    }

    const leadEnemyId = troop.members?.[0]?.enemyId ?? troop.enemyIds?.[0];
    const leadIdx = draft.database.enemies.findIndex((e) => e.id === leadEnemyId);
    let leadEnemy = leadIdx >= 0 ? draft.database.enemies[leadIdx] : undefined;

    if (bossArg && leadIdx >= 0 && leadEnemy) {
      const giant3x3 = bossArg.giant3x3 === true;
      const w = Math.max(2, Math.min(10, Math.round(Number(bossArg.widthTiles) || (giant3x3 ? 3 : 2))));
      const h = Math.max(2, Math.min(10, Math.round(Number(bossArg.heightTiles) || (giant3x3 ? 3 : 2))));
      const fieldBoss = normalizeEnemyFieldBossProfile({
        widthTiles: w,
        heightTiles: h,
        chargeTitle: typeof bossArg.chargeTitle === "string" ? bossArg.chargeTitle : "심연 파쇄포",
        chargeKind: bossArg.chargeKind === "cone" || bossArg.chargeKind === "slam" ? bossArg.chargeKind : "cone",
        chargeLocks: Array.isArray(bossArg.chargeLocks) ? (bossArg.chargeLocks as FieldSkillElement[]) : ["ice", "lightning", "physical"],
        counterBreakerElement: typeof bossArg.counterBreakerElement === "string"
          ? (bossArg.counterBreakerElement as FieldSkillElement)
          : "ice",
        magmaCrystals: 2,
        parts: defaultFieldBossParts(w, h),
      });
      leadEnemy = normalizeEnemyRecord({
        ...leadEnemy,
        ...(typeof bossArg.name === "string" && bossArg.name.trim() ? { name: bossArg.name.trim() } : {}),
        role: "boss",
        stats: {
          ...leadEnemy.stats,
          maxHp: Math.max(leadEnemy.stats.maxHp, 720),
        },
        fieldBoss,
      });
      draft.database.enemies[leadIdx] = leadEnemy;
    }

    // 3) Find clean walkable arena anchor & optionally stamp shallow water trench + cover pillars
    const anchor = findCleanArenaAnchor(
      draft,
      map,
      typeof args.anchorX === "number" ? args.anchorX : undefined,
      typeof args.anchorY === "number" ? args.anchorY : undefined,
    );

    const tileset = draft.tilesets[map.tilesetId];
    const wantWater = typeof args.waterTrench === "boolean" ? args.waterTrench : preset === "terrainPhysics";
    const wantPillars = typeof args.coverPillars === "boolean" ? args.coverPillars : preset === "terrainPhysics";
    let stampedWaterCells = 0;
    let stampedPillarCells = 0;

    if (wantWater) {
      const waterTile = findWaterLowerTileIndex(tileset);
      const total = map.width * map.height;
      map.terrainDesign ??= {};
      if (!map.terrainDesign.waterDepth || map.terrainDesign.waterDepth.length !== total) {
        map.terrainDesign.waterDepth = new Array(total).fill(0);
      }
      for (let dx = -2; dx <= 2; dx += 1) {
        const wx = anchor.x + dx;
        const wy = anchor.y;
        if (wx < 1 || wx >= map.width - 1 || wy < 1 || wy >= map.height - 1) continue;
        if (!isPassable(draft, map, wx, wy)) continue;
        const cellIdx = wy * map.width + wx;
        map.terrainDesign.waterDepth[cellIdx] = 1; // walkable shallow conductive water!
        if (waterTile !== undefined && (map.upperTiles[cellIdx] ?? -1) < 0) {
          map.lowerTiles[cellIdx] = waterTile;
        }
        stampedWaterCells += 1;
      }
    }

    if (wantPillars) {
      const pillarTile = findCoverPillarUpperTileIndex(tileset);
      if (pillarTile !== undefined) {
        for (const offsetX of [-2, 2] as const) {
          const px = anchor.x + offsetX;
          const py = anchor.y + 1;
          if (px < 1 || px >= map.width - 1 || py < 1 || py >= map.height - 2) continue;
          if (map.events.some((e) => e.x === px && e.y === py)) continue;
          if (draft.startMapId === map.id && draft.startPos.x === px && draft.startPos.y === py) continue;
          const cellIdx = py * map.width + px;
          map.upperTiles[cellIdx] = pillarTile;
          stampedPillarCells += 1;
        }
      }
    }

    // 4) Equip party actors with Field Skill Catalog + Dual/Triple Combo Techs
    const equippedSkills = args.equipPartyKit === false ? [] : equipPartyWithCatalogKit(draft);

    // 5) Build & validate canonical Field Walking Chipset Symbol Encounter Event
    const eventId = typeof args.eventId === "string" && args.eventId.trim()
      ? args.eventId.trim()
      : `ev_fc_${resolvedTroopId.replace(/^troop_/, "")}`;
    const clearSwitchId = `sw_${eventId}_clear`;
    ensureNamedSwitch(draft, clearSwitchId, `현장 전투 제압: ${leadEnemy?.name ?? resolvedTroopId}`);

    const symbolGraphic = resolveFieldSymbolGraphicForEnemy(leadEnemy, bossArg?.giant3x3 === true);
    const event = buildFieldMonsterEvent({
      eventId,
      x: anchor.x,
      y: anchor.y,
      troopId: resolvedTroopId,
      clearSwitchId,
      graphic: symbolGraphic,
      fightTrigger: { kind: "eventTouch" },
      rootTrigger: { kind: "eventTouch" },
      intro: [typeof args.introLine === "string" && args.introLine.trim() ? args.introLine.trim() : `${leadEnemy?.name ?? "적 무리"}와(과) 현장에서 격돌한다!`],
      victory: [typeof args.victoryLine === "string" && args.victoryLine.trim() ? args.victoryLine.trim() : "전장을 제압했다!"],
      canEscape: !bossArg,
      canLose: false,
    });
    event.name = typeof args.eventName === "string" && args.eventName.trim()
      ? args.eventName.trim()
      : (leadEnemy?.name ?? troop.name);

    const warnings: string[] = [];
    assertEventShape(event, warnings);
    upsertEventIntoMap(map, event);

    // 6) Post-build spatial physics grid verification
    const grid = buildFieldGrid(draft, map);
    const standableAnchor = grid.canStand(anchor.x, anchor.y);
    const standableParty = grid.canStand(anchor.x, Math.min(map.height - 2, anchor.y + 3));

    return {
      summary: `맵 '${map.name}' (${anchor.x}, ${anchor.y})에 현장 커맨드 전투 장면('${event.name}', 프리셋=${preset}, 수면=${stampedWaterCells}칸, 기둥=${stampedPillarCells}개, 스킬=${equippedSkills.length}종) 생성 완료`,
      data: {
        mapId: map.id,
        preset,
        eventId: event.id,
        clearSwitchId,
        troopId: resolvedTroopId,
        anchor,
        symbolGraphic,
        stampedWaterCells,
        stampedPillarCells,
        equippedSkillCount: equippedSkills.length,
        gridVerified: { standableAnchor, standableParty },
      },
      ...(warnings.length ? { warnings } : {}),
    };
  },
};

export const FIELD_COMMAND_TOOLS: readonly ToolDefinition[] = [
  listFieldSkillCatalog,
  setFieldCommandCombat,
  upsertFieldSkill,
  configureFieldBoss,
  authorFieldCommandScene,
];
