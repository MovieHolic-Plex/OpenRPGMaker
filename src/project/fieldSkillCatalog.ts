// project/fieldSkillCatalog.ts
// 현장 커맨드 전투(Field Command Battle) 표준 전술 스킬 & 2·3인 연계 합체기 카탈로그(16종).
// 에디터 「자료집 › 기술」 탭의 1클릭 프리셋 로더와 AI 조수(`list_field_skill_catalog` / `upsert_field_skill` / `author_field_command_scene`)가 같은 정본을 공유한다.

import { normalizeSkillRecord } from "@/project/databaseRecordModel";
import { normalizeFieldSkillProfile } from "@/project/fieldCommandCombat";
import type { FieldSkillProfile, SkillRecord } from "@/project/types";

export type FieldSkillCatalogCategory = "solo-ray" | "solo-aoe" | "solo-control" | "dual-combo" | "triple-combo";

export type FieldSkillArchetypeHint = "blade" | "shadow" | "brawler" | "archer" | "caster" | "any";

export interface FieldSkillTemplate {
  readonly templateId: string;
  readonly category: FieldSkillCatalogCategory;
  readonly name: string;
  readonly description: string;
  readonly archetype: FieldSkillArchetypeHint;
  readonly mpCost: number;
  readonly power: number;
  readonly statistic: "attack" | "mind";
  readonly isHeal?: boolean;
  readonly comboCount?: 2 | 3;
  readonly tacticalSummary: string;
  readonly fieldSkill: FieldSkillProfile;
}

export const FIELD_SKILL_CATEGORY_LABELS: Readonly<Record<FieldSkillCatalogCategory, string>> = {
  "solo-ray": "직선·돌진 관통기",
  "solo-aoe": "원형·상공 범위기",
  "solo-control": "넉백·몰이·지원기",
  "dual-combo": "2인 연계 합체기",
  "triple-combo": "3인 삼각 합체기",
};

export const FIELD_SKILL_CATALOG: readonly FieldSkillTemplate[] = [
  // ── 1. 직선·돌진 관통기 (solo-ray) ──
  {
    templateId: "ray_slash",
    category: "solo-ray",
    name: "일섬 직선베기",
    description: "시전자에서 표적까지 일직선 상의 적과 보스 부위를 한 번에 꿰뚫어 베어냅니다.",
    archetype: "blade",
    mpCost: 6,
    power: 30,
    statistic: "attack",
    tacticalSummary: "직선 관통(6.5칸) · 기둥 차폐 적용 · 다부위 동시 타격",
    fieldSkill: {
      shape: "ray",
      rangeTiles: 6.5,
      radiusTiles: 1.3,
      lineOfSight: "wallBlocks",
      element: "physical",
    },
  },
  {
    templateId: "ray_dash",
    category: "solo-ray",
    name: "질풍 관통참",
    description: "일직선 적들을 가르며 표적 너머로 돌진 착지해 배후(Back Attack) 각도를 선점합니다.",
    archetype: "blade",
    mpCost: 8,
    power: 33,
    statistic: "attack",
    tacticalSummary: "관통 돌진 이동(dashThrough) · 배후 기습 포지셔닝",
    fieldSkill: {
      shape: "ray",
      rangeTiles: 6.0,
      radiusTiles: 1.3,
      moveUser: "dashThrough",
      lineOfSight: "wallBlocks",
      element: "physical",
    },
  },
  {
    templateId: "ray_lightning",
    category: "solo-ray",
    name: "뇌전 관통창",
    description: "직선 전격 창으로 다수를 관통하고, 물 타일 위의 적 전체에 수면 감전 연쇄를 일으킵니다.",
    archetype: "archer",
    mpCost: 8,
    power: 32,
    statistic: "attack",
    tacticalSummary: "⚡번개 직선(8칸) · 수면 감전 연쇄 · 차징 락 파훼",
    fieldSkill: {
      shape: "ray",
      rangeTiles: 8.0,
      radiusTiles: 1.3,
      lineOfSight: "wallBlocks",
      element: "lightning",
      breaksCharge: true,
    },
  },
  {
    templateId: "ray_ice_lance",
    category: "solo-ray",
    name: "서리 결계창",
    description: "직선 냉기 창으로 적들을 꿰뚫고 보스의 화염 차징 및 반격 태세를 즉시 해제합니다.",
    archetype: "caster",
    mpCost: 8,
    power: 31,
    statistic: "mind",
    tacticalSummary: "❄빙결 직선(7칸) · 차징 브레이크 · 화염 반격 파훼",
    fieldSkill: {
      shape: "ray",
      rangeTiles: 7.0,
      radiusTiles: 1.25,
      lineOfSight: "wallBlocks",
      element: "ice",
      breaksCharge: true,
    },
  },

  // ── 2. 원형·상공 범위기 (solo-aoe) ──
  {
    templateId: "aoe_cyclone",
    category: "solo-aoe",
    name: "선풍 회전베기",
    description: "표적 옆으로 도약 착지한 뒤 주변 원형 반경의 적들을 동시에 휩씁니다.",
    archetype: "blade",
    mpCost: 8,
    power: 32,
    statistic: "attack",
    tacticalSummary: "도약 착지(leapAdjacent) + 자신 주변 원형(2.3칸)",
    fieldSkill: {
      shape: "selfCircle",
      rangeTiles: 4.5,
      radiusTiles: 2.3,
      moveUser: "leapAdjacent",
      lineOfSight: "ignoreWalls",
      element: "physical",
    },
  },
  {
    templateId: "aoe_frost_blast",
    category: "solo-aoe",
    name: "빙결 제압탄",
    description: "표적 중심에 냉기 폭발을 일으켜 범위 내 적의 차징 락과 화염 반격을 분쇄합니다.",
    archetype: "archer",
    mpCost: 9,
    power: 30,
    statistic: "attack",
    tacticalSummary: "❄빙결 원형 폭발(2.1칸) · 보스 부위 저격 & 차징 파훼",
    fieldSkill: {
      shape: "targetCircle",
      rangeTiles: 7.5,
      radiusTiles: 2.1,
      lineOfSight: "wallBlocks",
      element: "ice",
      breaksCharge: true,
    },
  },
  {
    templateId: "aoe_sky_judgment",
    category: "solo-aoe",
    name: "성광 심판진",
    description: "기둥·벽 차폐를 무시하고 상공에서 비전 성광을 낙하시켜 원형 범위를 정화합니다.",
    archetype: "caster",
    mpCost: 10,
    power: 35,
    statistic: "mind",
    tacticalSummary: "✦비전 상공 낙하(ignoreWalls) · 엄폐물 너머 타격",
    fieldSkill: {
      shape: "targetCircle",
      rangeTiles: 7.5,
      radiusTiles: 2.3,
      lineOfSight: "ignoreWalls",
      element: "arcane",
      breaksCharge: true,
    },
  },
  {
    templateId: "aoe_fire_meteor",
    category: "solo-aoe",
    name: "홍련 화구진",
    description: "작열 화염구를 투하해 원형 범위의 적과 주변 화염 폭뢰석을 연쇄 유폭시킵니다.",
    archetype: "caster",
    mpCost: 9,
    power: 34,
    statistic: "mind",
    tacticalSummary: "🔥화염 원형 폭발(2.2칸) · 폭뢰석 유폭 특화",
    fieldSkill: {
      shape: "targetCircle",
      rangeTiles: 7.0,
      radiusTiles: 2.2,
      lineOfSight: "wallBlocks",
      element: "fire",
    },
  },

  // ── 3. 넉백·몰이·지원기 (solo-control) ──
  {
    templateId: "ctrl_cone_slam",
    category: "solo-control",
    name: "파암 충격파",
    description: "전방 원뿔 충격파로 적들을 2칸 밀쳐내 기둥·벽 격돌(+50%) 및 당구 충돌을 유발합니다.",
    archetype: "brawler",
    mpCost: 7,
    power: 31,
    statistic: "attack",
    tacticalSummary: "전방 원뿔(cone) + 2칸 넉백(벽 격돌·용암 추락·당구 충돌)",
    fieldSkill: {
      shape: "cone",
      rangeTiles: 5.0,
      radiusTiles: 2.1,
      displace: "knockback",
      displaceTiles: 2,
      lineOfSight: "wallBlocks",
      element: "physical",
      breaksCharge: true,
    },
  },
  {
    templateId: "ctrl_shadow_vortex",
    category: "solo-control",
    name: "그림자 회오리",
    description: "회오리 인력으로 흩어진 적들을 표적 중앙으로 끌어모아 아군 범위기·합체기 각을 만듭니다.",
    archetype: "shadow",
    mpCost: 7,
    power: 26,
    statistic: "attack",
    tacticalSummary: "중앙 인력 몰이(pullCenter 2칸) · 합체기 셋업",
    fieldSkill: {
      shape: "targetCircle",
      rangeTiles: 6.5,
      radiusTiles: 2.5,
      displace: "pullCenter",
      displaceTiles: 2,
      lineOfSight: "ignoreWalls",
      element: "physical",
    },
  },
  {
    templateId: "ctrl_monk_spin",
    category: "solo-control",
    name: "기공 선풍각",
    description: "표적 옆으로 도약해 회전 발차기로 주변 적들을 바깥으로 튕겨냅니다.",
    archetype: "brawler",
    mpCost: 8,
    power: 32,
    statistic: "attack",
    tacticalSummary: "도약 착지 + 자신 원형 1칸 넉백 · 포위망 돌파",
    fieldSkill: {
      shape: "selfCircle",
      rangeTiles: 4.5,
      radiusTiles: 2.2,
      moveUser: "leapAdjacent",
      displace: "knockback",
      displaceTiles: 1,
      lineOfSight: "ignoreWalls",
      element: "physical",
      breaksCharge: true,
    },
  },
  {
    templateId: "support_resonance_heal",
    category: "solo-control",
    name: "공명 치유의 바람",
    description: "파티 전원의 체력을 회복하고 행동 게이지(ATB)를 가속해 합체기 타이밍을 앞당깁니다.",
    archetype: "caster",
    mpCost: 10,
    power: 34,
    statistic: "mind",
    isHeal: true,
    tacticalSummary: "아군 전체 HP 회복 + 파티 ATB 가속",
    fieldSkill: {
      shape: "selfCircle",
      rangeTiles: 6.0,
      radiusTiles: 4.0,
      lineOfSight: "ignoreWalls",
      element: "arcane",
    },
  },

  // ── 4. 2인 연계 합체기 (dual-combo) ──
  {
    templateId: "dual_x_strike",
    category: "dual-combo",
    name: "십자 질풍참",
    description: "[2인 X-Strike] 두 영웅이 대각선 X자 양날로 교차 돌진해 범위 내 적과 보스 부위를 동시 절단합니다.",
    archetype: "blade",
    mpCost: 10,
    power: 46,
    statistic: "attack",
    comboCount: 2,
    tacticalSummary: "2인 X-교차 돌진(cross) · 보스 락 2중 파훼",
    fieldSkill: {
      shape: "targetCircle",
      rangeTiles: 7.0,
      radiusTiles: 2.3,
      moveUser: "leapAdjacent",
      lineOfSight: "ignoreWalls",
      comboZone: "cross",
      element: "fire",
      breaksCharge: true,
    },
  },
  {
    templateId: "dual_holy_cross",
    category: "dual-combo",
    name: "성염 십자검",
    description: "[2인 마검 합체기] 검격에 성광 마력을 실어 십자 결계 안의 모든 적과 반격 태세를 분쇄합니다.",
    archetype: "caster",
    mpCost: 11,
    power: 48,
    statistic: "mind",
    comboCount: 2,
    tacticalSummary: "✦비전 2인 십자 결계(cross) · 지형 무시 & 반격 파훼",
    fieldSkill: {
      shape: "targetCircle",
      rangeTiles: 7.5,
      radiusTiles: 2.4,
      moveUser: "leapAdjacent",
      lineOfSight: "ignoreWalls",
      comboZone: "cross",
      element: "arcane",
      breaksCharge: true,
    },
  },
  {
    templateId: "dual_falcon_line",
    category: "dual-combo",
    name: "매의 교차탄",
    description: "[2인 교차선 합체기] 두 영웅과 표적을 잇는 전격 사슬 탄막으로 일직선 적들을 꿰뚫습니다.",
    archetype: "archer",
    mpCost: 10,
    power: 45,
    statistic: "attack",
    comboCount: 2,
    tacticalSummary: "⚡번개 2인 직선 사슬(betweenLine) · 수면 감전 연쇄",
    fieldSkill: {
      shape: "ray",
      rangeTiles: 8.5,
      radiusTiles: 1.5,
      lineOfSight: "ignoreWalls",
      comboZone: "betweenLine",
      element: "lightning",
      breaksCharge: true,
    },
  },

  // ── 5. 3인 삼각 합체기 (triple-combo) ──
  {
    templateId: "triple_delta_triad",
    category: "triple-combo",
    name: "델타 트라이어드",
    description: "[3인 삼각 결계] 세 영웅이 서 있는 실좌표 삼각형 내부의 모든 적과 거대 보스 전 부위를 동시 초토화합니다.",
    archetype: "any",
    mpCost: 14,
    power: 62,
    statistic: "mind",
    comboCount: 3,
    tacticalSummary: "★3인 실좌표 삼각 결계(triangle) · 전 부위 동시 관통",
    fieldSkill: {
      shape: "targetCircle",
      rangeTiles: 9.0,
      radiusTiles: 3.4,
      lineOfSight: "ignoreWalls",
      comboZone: "triangle",
      element: "arcane",
      breaksCharge: true,
    },
  },
];

export function findFieldSkillTemplate(templateId: string | undefined): FieldSkillTemplate | undefined {
  if (!templateId) return undefined;
  const key = templateId.trim();
  return FIELD_SKILL_CATALOG.find((t) => t.templateId === key);
}

export function buildSkillFromFieldTemplate(
  template: FieldSkillTemplate,
  options?: {
    readonly skillId?: string;
    readonly name?: string;
    readonly description?: string;
    readonly mpCost?: number;
    readonly power?: number;
    readonly comboActorIds?: readonly string[];
    readonly fieldOverrides?: Partial<FieldSkillProfile>;
  },
): SkillRecord {
  const id = options?.skillId?.trim() || `skill_fc_${template.templateId}`;
  const comboIds = options?.comboActorIds?.filter(Boolean);
  const fieldSkill = normalizeFieldSkillProfile({
    ...template.fieldSkill,
    ...(options?.fieldOverrides ?? {}),
  });
  return normalizeSkillRecord({
    id,
    name: options?.name?.trim() || template.name,
    description: options?.description?.trim() || template.description,
    type: "normal",
    scope: template.isHeal ? "allAllies" : "enemy",
    mpCost: { flat: Math.max(0, Math.round(options?.mpCost ?? template.mpCost)), percentMax: 0 },
    power: Math.max(1, Math.round(options?.power ?? template.power)),
    hitRate: 100,
    successRate: 100,
    variance: 10,
    effect: template.isHeal
      ? { kind: "healing", statistic: "mind", affects: "hp" }
      : { kind: "damage", statistic: template.statistic, affects: "hp" },
    stateEffects: [],
    ...(comboIds && comboIds.length >= 2 ? { comboActorIds: [...comboIds] } : {}),
    fieldSkill,
  });
}
