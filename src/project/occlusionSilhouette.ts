import type { SystemRecords } from "@/project/types";

/**
 * 오브젝트(나무 수관·지붕·기둥 등 ★ 상층 타일) 뒤로 캐릭터가 지나갈 때 반투명 실루엣 표시 정책.
 * - "auto"(기본·생략): 호러·추격·은신 계열(`genre: "horror-chase"` 또는 `fieldHud.theme` 이 `"horror"`/`"chase"`)은
 *   완전 은폐를 위해 끄고, 일반 탐험·JRPG·수집·액션·생활 게임은 가시성을 위해 켠다.
 * - "on": 장르와 무관하게 항상 반투명 실루엣 표시.
 * - "off": 장르와 무관하게 항상 표시 안 함(완전 가림).
 */
export const OCCLUSION_SILHOUETTE_MODES = ["auto", "on", "off"] as const;
export type OcclusionSilhouetteMode = (typeof OCCLUSION_SILHOUETTE_MODES)[number];

export function isOcclusionSilhouetteMode(value: unknown): value is OcclusionSilhouetteMode {
  return value === "auto" || value === "on" || value === "off";
}

/** 저장용 정규화 — 기본값("auto")과 미등록 값은 생략한다. */
export function normalizeOcclusionSilhouetteMode(value: unknown): "on" | "off" | undefined {
  return value === "on" || value === "off" ? value : undefined;
}

export function resolveOcclusionSilhouetteMode(
  system: Pick<SystemRecords, "occlusionSilhouette"> | undefined,
): OcclusionSilhouetteMode {
  return isOcclusionSilhouetteMode(system?.occlusionSilhouette) ? system.occlusionSilhouette : "auto";
}

export function resolveOcclusionSilhouetteEnabled(
  system: Pick<SystemRecords, "occlusionSilhouette" | "genre" | "fieldHud"> | undefined,
): boolean {
  const mode = resolveOcclusionSilhouetteMode(system);
  if (mode === "on") return true;
  if (mode === "off") return false;
  if (system?.genre === "horror-chase") return false;
  const hudTheme = system?.fieldHud?.theme;
  if (hudTheme === "horror" || hudTheme === "chase") return false;
  return true;
}
