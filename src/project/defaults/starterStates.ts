// 새 빈 프로젝트가 들고 태어나는 상태. 전체 기본 DB(createBlankProject)의 레코드를 골라 아이콘만 얹는다.
// 이미 상태가 있는 프로젝트는 건드리지 않는다 — seedStarterStatesIfEmpty 는 목록이 비었을 때만 채운다.
import type { Project, StateRecord } from "@/project/types";
import { defaultStateRecords } from "./defaultDatabaseStarterRecords";

export const STARTER_STATE_IDS = [
  "state_poison",
  "state_blind",
  "state_silence",
  "state_confusion",
  "state_sleep",
  "state_paralysis",
  "state_stun",
  "state_attack_up",
  "state_defense_up",
  "state_regen",
] as const;

const STARTER_STATE_ICONS: Partial<Record<(typeof STARTER_STATE_IDS)[number], string>> = {
  state_poison: "cc0-jetrel-poison-vial",
  state_blind: "cc0-jetrel-smoke-bomb",
  state_silence: "cc0-jetrel-scroll",
  state_confusion: "cc0-jetrel-mushroom",
  state_sleep: "cc0-jetrel-sleeping-powder",
  state_paralysis: "cc0-jetrel-thunder-stone",
  state_stun: "cc0-jetrel-bomb",
  state_attack_up: "cc0-jetrel-iron-sword",
  state_defense_up: "cc0-jetrel-iron-shield",
  state_regen: "cc0-jetrel-herb-green",
};

export function starterStateRecords(): StateRecord[] {
  const byId = new Map(defaultStateRecords().map((record) => [record.id, record]));
  return STARTER_STATE_IDS.map((id) => {
    const source = byId.get(id);
    if (!source) throw new Error(`starter state missing: ${id}`);
    const icon = STARTER_STATE_ICONS[id];
    return icon && !source.iconResourceId ? { ...source, iconResourceId: icon } : { ...source };
  });
}

/** 상태 목록이 비어 있을 때만 기본 상태를 넣는다. 이미 있는 레코드는 그대로 둔다. */
export function seedStarterStatesIfEmpty(project: Pick<Project, "database">): boolean {
  if (project.database.states.length > 0) return false;
  project.database.states = starterStateRecords();
  return true;
}
