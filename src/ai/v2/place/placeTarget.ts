// 장소를 어느 맵에 짓나·맵 크기 — 빌더 공통 한 곳(AUDIT §11). 낱말이 아니라 명세 칸과 프로젝트 상태로 정한다.
// spec.target: "current"(지금 보는 빈 맵을 키워·줄여 그 위에 짓는다) · "new"(새 맵에 짓는다). 안 적으면 상태 규칙 —
// 지금 맵이 빈 맵이면 current, 아니면 new. spec.mapSize {w,h}: 맵 크기. 크기를 스스로 정하는 빌더(마을·거리·지형)는 그대로 쓰고,
// 배치·판이 크기를 정하는 빌더(실내·던전·조선·마법 학교·세계 구성기)는 쓰지 않았다고 알린다.
import { isBlankMap } from "@/editor/tools/mapEmptiness";
import type { GameMap, Project } from "@/project/types";
import type { BuildRun, PlaceSpec } from "../shared/types";

export type PlaceTarget = "current" | "new";
export const PLACE_TARGETS: readonly PlaceTarget[] = ["current", "new"];
/** mapSize 가 받는 범위(칸). */
export const MAP_SIZE_MIN = 10;
export const MAP_SIZE_MAX = 200;

/** 상태 규칙: 지금 맵(없으면 시작 맵)이 빈 맵이면 current, 아니면 new. */
export function defaultPlaceTarget(project: Project, currentMapId?: string): PlaceTarget {
  const map = project.maps[currentMapId ?? project.startMapId];
  return map && isBlankMap(map) ? "current" : "new";
}

/** 모델이 적은 target(모르는 값은 버린다). */
export function askedPlaceTarget(spec: Pick<PlaceSpec, "target" | "hints">): PlaceTarget | undefined {
  if (spec.target === "current" || spec.target === "new") return spec.target;
  return spec.hints?.newMap === true ? "new" : undefined;
}

/** 모델이 적은 mapSize — 정수로 내리고 범위 안으로 자른다. 둘 다 있어야 한다. */
export function askedMapSize(spec: Pick<PlaceSpec, "mapSize">): { w: number; h: number } | undefined {
  const s = spec.mapSize as { w?: unknown; h?: unknown } | undefined;
  const clamp = (v: unknown) => (typeof v === "number" && Number.isFinite(v) ? Math.max(MAP_SIZE_MIN, Math.min(MAP_SIZE_MAX, Math.round(v))) : undefined);
  const w = clamp(s?.w), h = clamp(s?.h);
  return w !== undefined && h !== undefined ? { w, h } : undefined;
}

/**
 * 새 맵을 만들지 않고 지을 지금 맵 — 다시 짓기(이전 기록)·명세 mapId 는 빌더가 먼저 본다. 그다음은 이 한 규칙:
 * target 이 new 면 없음(빌더가 새 맵을 만든다), 아니면(current 또는 안 적음) 지금 보는 맵이 빈 맵이고 그 빌더가 받는 맵(accepts)일 때 그 맵.
 */
export function blankCurrentMap(run: BuildRun, spec: PlaceSpec, accepts: (map: GameMap) => boolean = () => true): string | undefined {
  if (askedPlaceTarget(spec) === "new") return undefined;
  const cur = run.ctx.currentMapId ? run.ctx.project.maps[run.ctx.currentMapId] : undefined;
  return cur && isBlankMap(cur) && accepts(cur) ? cur.id : undefined;
}

/** mapSize 를 hints.width·height 로 받는 빌더(마을·한국 거리·일본 거리·깎은 지형). */
const SIZED_BUILDERS: ReadonlySet<string> = new Set(["village", "kr-modern", "jp-city", "sheer-terrain"]);

/** make_place 의 공통 단계 — mapSize 를 빌더가 읽는 칸으로 옮기고(target 은 빌더가 askedPlaceTarget·blankCurrentMap 으로 읽는다), 쓰지 못한 칸은 알림 한 줄로 돌려준다. */
export function withPlaceTarget(spec: PlaceSpec, builderId: string): { spec: PlaceSpec; note?: string } {
  let out = spec;
  const notes: string[] = [];
  const size = askedMapSize(spec);
  if (spec.mapSize && !size) notes.push("spec.mapSize needs both w and h (cells) — ignored.");
  if (size) {
    if (SIZED_BUILDERS.has(builderId)) {
      const h = out.hints ?? {};
      const width = typeof h.width === "number" && h.width > 0 ? h.width : size.w;
      const height = typeof h.height === "number" && h.height > 0 ? h.height : size.h;
      out = { ...out, hints: { ...h, width, height } };
    } else notes.push(`spec.mapSize is not used by the ${builderId} builder — its layout or preset sets the map size.`);
  }
  return notes.length ? { spec: out, note: notes.join(" ") } : { spec: out };
}
