// editor/panels/combatStudio/combatStudioState.ts
// 단일 「전투 스튜디오」 프레임의 고정 3축 + 주 엔진 전용 모듈 + 하이브리드 보조 모듈 상태 해석기.

import { battleMethodOf, BATTLE_METHOD_LABELS, type BattleMethod } from "@/project/battleMethod";
import { resolveFactionTable } from "@/project/factions";
import type { Command, Project } from "@/project/types";
import { REALTIME_ACTION_STUDIO_ENABLED } from "../../../../electron/shared/realtimeAction";

export type CombatStudioSectionId =
  | "arch"
  | "actionFeel"
  | "troops"
  | "battleCommands"
  | "choreo"
  | "monsterSpecies"
  | "battleLook"
  | "fieldTactics"
  | "enemies"
  | "rts"
  | "srpg"
  | "rules";

export type CombatStudioAxis = "fixed" | "primary" | "addon";

export interface CombatStudioSectionSpec {
  readonly id: CombatStudioSectionId;
  readonly label: string;
  readonly groupLabel?: string;
  readonly axis: CombatStudioAxis;
  readonly tag: string;
}

export interface CombatStudioOpenRequest {
  readonly section?: CombatStudioSectionId;
  readonly weaponId?: string;
  readonly skillId?: string;
  readonly enemyId?: string;
  readonly actionFeelMode?: "weapons" | "skills";
  readonly rulesMode?: "elements" | "states";
}

const ADDON_STORAGE_KEY = "oprn:combat-studio-addons:v1";

type AddonOverrides = {
  rts?: boolean;
  srpg?: boolean;
};

let memoryAddons: AddonOverrides = {};
let activeSection: CombatStudioSectionId = "arch";
let selectedWeaponId: string | undefined;
let selectedSkillId: string | undefined;
let selectedEnemyId: string | undefined;
let actionFeelRosterMode: "weapons" | "skills" = "weapons";
let rulesSubMode: "elements" | "states" = "elements";

function readStoredAddons(): AddonOverrides {
  if (typeof window === "undefined") return memoryAddons;
  try {
    const raw = window.localStorage.getItem(ADDON_STORAGE_KEY);
    if (!raw) return memoryAddons;
    const parsed = JSON.parse(raw) as AddonOverrides;
    if (parsed && typeof parsed === "object") {
      memoryAddons = {
        ...(typeof parsed.rts === "boolean" ? { rts: parsed.rts } : {}),
        ...(typeof parsed.srpg === "boolean" ? { srpg: parsed.srpg } : {}),
      };
    }
  } catch {
    // localStorage 차단 환경에서는 메모리 값 유지.
  }
  return memoryAddons;
}

function writeStoredAddons(next: AddonOverrides): void {
  memoryAddons = next;
  if (typeof window === "undefined") return;
  try {
    window.localStorage.setItem(ADDON_STORAGE_KEY, JSON.stringify(next));
  } catch {
    // 무시
  }
}

export function countProjectTacticsEvents(project: Project): {
  readonly count: number;
  readonly entries: readonly { readonly mapId: string; readonly mapName: string; readonly eventId: string; readonly eventName: string; readonly x: number; readonly y: number }[];
} {
  const entries: { mapId: string; mapName: string; eventId: string; eventName: string; x: number; y: number }[] = [];
  const hasTactics = (cmds: readonly Command[]): boolean => {
    for (const cmd of cmds) {
      if ((cmd as { readonly kind?: string }).kind === "tacticsBattle") return true;
    }
    return false;
  };
  for (const map of Object.values(project.maps)) {
    for (const ev of map.events) {
      const pages = ev.pages ?? [];
      const hit = hasTactics(ev.commands ?? []) || pages.some((p) => hasTactics(p.commands));
      if (hit) {
        entries.push({
          mapId: map.id,
          mapName: map.name || map.id,
          eventId: ev.id,
          eventName: ev.name || pages[0]?.name || ev.id,
          x: ev.x,
          y: ev.y,
        });
      }
    }
  }
  return { count: entries.length, entries };
}

export function isRtsAddonEnabled(project: Project): boolean {
  const stored = readStoredAddons();
  if (typeof stored.rts === "boolean") return stored.rts;
  const table = resolveFactionTable(project.factions);
  const method = battleMethodOf(project);
  return (method === "fieldCommand" || (REALTIME_ACTION_STUDIO_ENABLED && method === "action")) && table.size >= 2;
}

export function isSrpgAddonEnabled(project: Project): boolean {
  const stored = readStoredAddons();
  if (typeof stored.srpg === "boolean") return stored.srpg;
  return countProjectTacticsEvents(project).count > 0;
}

export function setCombatStudioAddonEnabled(addon: "rts" | "srpg", enabled: boolean): void {
  const cur = readStoredAddons();
  writeStoredAddons({ ...cur, [addon]: enabled });
}

export function resolveCombatStudioSections(project: Project): readonly CombatStudioSectionSpec[] {
  const method: BattleMethod = battleMethodOf(project);
  const sections: CombatStudioSectionSpec[] = [
    {
      id: "arch",
      groupLabel: "구조",
      label: "엔진 · 맵 배정",
      axis: "fixed",
      tag: String(Object.keys(project.maps).length),
    },
  ];

  if (method === "action" && REALTIME_ACTION_STUDIO_ENABLED) {
    sections.push({
      id: "actionFeel",
      groupLabel: "실시간 액션",
      label: "무기·스킬 · 손맛",
      axis: "primary",
      tag: "F8",
    });
  } else if (method === "side") {
    sections.push(
      {
        id: "troops",
        groupLabel: "측면 턴제",
        label: "적 그룹",
        axis: "primary",
        tag: String(project.database.troops.length),
      },
      {
        id: "battleCommands",
        label: "전투 명령",
        axis: "primary",
        tag: "",
      },
      {
        id: "choreo",
        label: "도트 연출",
        axis: "primary",
        tag: "",
      },
    );
  } else if (method === "monster") {
    sections.push(
      {
        id: "monsterSpecies",
        groupLabel: "몬스터 포획",
        label: "포획 종족",
        axis: "primary",
        tag: String(project.database.monsterSpecies?.length ?? 0),
      },
      {
        id: "battleLook",
        label: "대치 화면",
        axis: "primary",
        tag: "",
      },
    );
  } else if (method === "fieldCommand") {
    sections.push(
      {
        id: "fieldTactics",
        groupLabel: "현장 전술",
        label: "반경 · 지형",
        axis: "primary",
        tag: "",
      },
      {
        id: "battleLook",
        label: "전술 HUD · 화면",
        axis: "primary",
        tag: "8종",
      },
    );
  }

  sections.push({
    id: "enemies",
    groupLabel: "적",
    label: "전투 몬스터",
    axis: "fixed",
    tag: String(project.database.enemies.length),
  });

  const rtsOn = isRtsAddonEnabled(project);
  const srpgOn = isSrpgAddonEnabled(project);
  if (rtsOn || srpgOn) {
    let labelled = false;
    if (rtsOn) {
      const fCount = resolveFactionTable(project.factions).size;
      sections.push({
        id: "rts",
        groupLabel: "보조 모듈",
        label: "진영 · 외교",
        axis: "addon",
        tag: String(fCount),
      });
      labelled = true;
    }
    if (srpgOn) {
      const tCount = countProjectTacticsEvents(project).count;
      sections.push({
        id: "srpg",
        ...(labelled ? {} : { groupLabel: "보조 모듈" }),
        label: "전술 격자",
        axis: "addon",
        tag: tCount > 0 ? String(tCount) : "8×6",
      });
    }
  }

  sections.push({
    id: "rules",
    groupLabel: "규칙",
    label: "속성 · 상태",
    axis: "fixed",
    tag: String(project.database.states.length),
  });

  return sections;
}

export function combatStudioSummaryLabel(project: Project): string {
  const method = battleMethodOf(project);
  const soulsSuffix = method === "action" && project.system.actionCombat?.ruleset === "soulslike" ? " (소울라이크)" : "";
  const base = `${BATTLE_METHOD_LABELS[method]}${soulsSuffix}`;
  const extras: string[] = [];
  if (isRtsAddonEnabled(project)) extras.push("RTS");
  if (isSrpgAddonEnabled(project)) extras.push("격자");
  return extras.length > 0 ? `${base} + ${extras.join("·")}` : base;
}

export function getCombatStudioState() {
  return {
    activeSection,
    selectedWeaponId,
    selectedSkillId,
    selectedEnemyId,
    actionFeelRosterMode,
    rulesSubMode,
  };
}

export function applyCombatStudioRequest(project: Project, req?: CombatStudioOpenRequest): CombatStudioSectionId {
  if (req?.weaponId) {
    selectedWeaponId = req.weaponId;
    actionFeelRosterMode = "weapons";
  }
  if (req?.skillId) {
    selectedSkillId = req.skillId;
    actionFeelRosterMode = "skills";
  }
  if (req?.enemyId) selectedEnemyId = req.enemyId;
  if (req?.actionFeelMode) actionFeelRosterMode = req.actionFeelMode;
  if (req?.rulesMode) rulesSubMode = req.rulesMode;

  const valid = resolveCombatStudioSections(project).map((s) => s.id);
  if (req?.section) {
    if (req.section === "rts" && !valid.includes("rts")) setCombatStudioAddonEnabled("rts", true);
    if (req.section === "srpg" && !valid.includes("srpg")) setCombatStudioAddonEnabled("srpg", true);
    const refreshed = resolveCombatStudioSections(project).map((s) => s.id);
    if (refreshed.includes(req.section)) {
      activeSection = req.section;
      return activeSection;
    }
  }
  if (!valid.includes(activeSection)) {
    activeSection = valid[0] ?? "arch";
  }
  return activeSection;
}

export function setCombatStudioSection(section: CombatStudioSectionId): void {
  activeSection = section;
}

export function setCombatStudioSelection(patch: {
  weaponId?: string;
  skillId?: string;
  enemyId?: string;
  actionFeelMode?: "weapons" | "skills";
  rulesMode?: "elements" | "states";
}): void {
  if (patch.weaponId !== undefined) selectedWeaponId = patch.weaponId;
  if (patch.skillId !== undefined) selectedSkillId = patch.skillId;
  if (patch.enemyId !== undefined) selectedEnemyId = patch.enemyId;
  if (patch.actionFeelMode !== undefined) actionFeelRosterMode = patch.actionFeelMode;
  if (patch.rulesMode !== undefined) rulesSubMode = patch.rulesMode;
}
