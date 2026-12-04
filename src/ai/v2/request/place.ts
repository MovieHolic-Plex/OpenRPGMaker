// 장소 요청 판정 — PlaceSpec·declare_turn 명시 필드만 읽는다(키워드 정규식 제거).
import type { PlaceSpec, Side } from "../shared/types";
import { declaredTurn } from "./declaration";

const EXTERIOR_ONLY_MARKERS = [
  "외관만",
  "겉만",
  "실내 없이",
  "실내는 없",
  "실내 없",
  "안은 없",
  "내부 없",
  "내부는 없",
  "exterior only",
  "outside only",
  "facade only",
  "no interior",
  "without interior",
] as const;

export const EXTERIOR_ONLY_WORDS = {
  test: (task: string): boolean => {
    const low = task.toLowerCase();
    return EXTERIOR_ONLY_MARKERS.some((marker) => low.includes(marker));
  },
} as const;

export const HOUSE_BUILD_WORDS = { test: (_task: string): boolean => false } as const;

/** 단일 집·건물 시공 키워드 추측 제거 — LLM이 make_place/declare_turn으로 직접 선언한다. */
export function asksSingleHouseBuild(_topic: string): boolean {
  return false;
}

export const TERRAIN_WORDS = {
  test: (task: string): boolean => !!declaredTurn(task)?.kits?.includes("terrain"),
} as const;

export const SMALL_ROOM_WORDS = {
  test: (task: string): boolean => !!declaredTurn(task)?.oneRoom,
} as const;

/** 작은 방 여부는 PlaceSpec.size === "small" 로만 판정한다. */
export function wantsSmallRoom(spec: PlaceSpec, _task: string): boolean {
  return spec.size === "small";
}

export const DUNGEON_PLACE_WORD = { test: (_task: string): boolean => false } as const;

/** 방향 키워드 추측 제거 — LLM이 make_place 의 gate/entrance/side 를 직접 지정한다. */
export function requestedDungeonSide(_task: string): Side | undefined {
  return undefined;
}
