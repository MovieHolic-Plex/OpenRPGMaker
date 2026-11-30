import type { GameMap, MapId, MapTreeNode, Project } from "./types";
import { WORLD_MAP_BGM_FADE_MS, WORLD_MAP_DEFAULT_BGM_ID } from "@/assets/worldmapBgmAssets";
import { isWorldPaceMap } from "./worldMapPace";

/** 맵 BGM 해석 결과. */
export type MapBgmResolution =
  | { readonly kind: "play"; readonly resourceId: string; readonly fadeInMs?: number }
  | { readonly kind: "silence" };

export type BgmProject = Pick<Project, "maps" | "mapTree" | "system">;

/**
 * system.defaultBgmResourceId 가 없는 프로젝트의 최종 폴백.
 *
 * 왜 필요한가(실측): 기존 프로젝트는 전부 동결된 JSON fixture/저장본이라 이 필드를 영원히 갖지 않는다.
 * 폴백이 없으면 "이 필드를 채운 새 프로젝트" 만 소리가 나고 기존 게임은 계속 무음이다.
 * 무음을 원하는 맵은 bgm.mode="none" 으로 명시할 수 있으므로 침묵의 탈출구는 남아 있다.
 */
export const FALLBACK_BGM_RESOURCE_ID = "cc0-bgm-field";

/**
 * mapTree 에서 mapId 의 조상 체인을 뿌리 방향으로 반환한다(가까운 부모부터).
 * 트리에 없는 맵(고아 맵)은 빈 배열 — 그러면 프로젝트 기본으로 떨어진다.
 */
export function mapAncestorIds(tree: MapTreeNode, mapId: MapId): readonly MapId[] {
  const path: MapId[] = [];
  const walk = (node: MapTreeNode): boolean => {
    if (node.mapId === mapId) return true;
    for (const child of node.children) {
      if (!walk(child)) continue;
      path.push(node.mapId);
      return true;
    }
    return false;
  };
  walk(tree);
  return path;
}

/** 한 맵의 bgm 설정이 "결정"인지(custom 유효 / none) 판단해 결과로 바꾼다. 미결정이면 null. */
function decide(map: GameMap | undefined): MapBgmResolution | null {
  const setting = map?.bgm;
  if (!setting) return null;
  if (setting.mode === "none") return { kind: "silence" };
  if (setting.mode !== "custom") return null;
  const resourceId = setting.resourceId?.trim();
  if (!resourceId) return null;
  return { kind: "play", resourceId, fadeInMs: setting.fadeInMs };
}

/** 맵 진입 시 어떤 BGM 이어야 하는지 결정한다. */
export function resolveMapBgm(
  project: BgmProject,
  mapId: MapId,
  overrides: { readonly defaultBgmResourceId?: string; readonly switches?: Readonly<Record<string, boolean>> } = {},
): MapBgmResolution {
  // 스위치가 켜진 동안의 곡(추격 곡 등)이 맵 기본보다 먼저다 — 세션 스위치를 넘긴 호출(런타임 맵 진입)만 본다.
  const switches = overrides.switches;
  if (switches) {
    for (const entry of project.maps[mapId]?.bgmWhileSwitch ?? []) {
      const resourceId = typeof entry?.resourceId === "string" ? entry.resourceId.trim() : "";
      if (resourceId && switches[entry.switchId] === true) return { kind: "play", resourceId };
    }
  }
  const here = project.maps[mapId];
  const own = decide(here);
  if (own) return own;
  // 곡을 안 정한 월드맵은 부모 마을 곡을 물려받지 않고 월드맵 기본곡을 튼다.
  // mode "parent" 는 저작자가 상속을 고른 것이라 그대로 올라간다. none 은 위에서 이미 무음.
  if (isWorldPaceMap(here) && here?.bgm?.mode !== "parent") {
    return { kind: "play", resourceId: WORLD_MAP_DEFAULT_BGM_ID, fadeInMs: WORLD_MAP_BGM_FADE_MS };
  }
  for (const ancestorId of mapAncestorIds(project.mapTree, mapId)) {
    const inherited = decide(project.maps[ancestorId]);
    if (inherited) return inherited;
  }
  const fallback =
    overrides.defaultBgmResourceId?.trim() || project.system.defaultBgmResourceId?.trim() || FALLBACK_BGM_RESOURCE_ID;
  return fallback ? { kind: "play", resourceId: fallback } : { kind: "silence" };
}


/** 맵 환경음(BGS) 해석 결과. keep = 맵에 설정이 없다(지금 흐르는 환경음을 그대로 둔다). */
export type MapBgsResolution =
  | { readonly kind: "play"; readonly resourceId: string; readonly volume?: number }
  | { readonly kind: "silence" }
  | { readonly kind: "keep" };

/** 맵 진입 시 환경음. BGM 과 달리 상속·프로젝트 기본이 없다 — 설정이 없는 맵은 앞 환경음을 이어 간다. */
export function resolveMapBgs(project: Pick<Project, "maps">, mapId: MapId): MapBgsResolution {
  const setting = project.maps[mapId]?.bgs;
  if (!setting) return { kind: "keep" };
  if (setting.mode === "none") return { kind: "silence" };
  const resourceId = setting.resourceId?.trim();
  if (setting.mode !== "custom" || !resourceId) return { kind: "keep" };
  const volume = typeof setting.volume === "number" && Number.isFinite(setting.volume) ? Math.min(100, Math.max(0, setting.volume)) : undefined;
  return volume === undefined ? { kind: "play", resourceId } : { kind: "play", resourceId, volume };
}

/**
 * 전투곡 해석 순서 하나: 세션 덮어쓰기(m2-027 cue battle — 보스전) → M2 시스템 슬롯 → 그 맵의 전투곡 → 프로젝트 전투곡.
 * 런타임(player/battleAudio.ts enterBattleAudio)·lint(ai/v2/judge/audioVarietyLint.ts)·get_soundtrack 이 같이 쓴다.
 */
export function resolveBattleBgmResourceId(
  project: Pick<Project, "system" | "maps">,
  mapId: MapId | undefined,
  overrideResourceId?: string,
  slotResourceId?: string,
): string | undefined {
  const mapBattle = mapId ? project.maps[mapId]?.battleBgmResourceId?.trim() : undefined;
  return overrideResourceId ?? slotResourceId ?? (mapBattle || undefined) ?? project.system.battleBgmResourceId;
}
