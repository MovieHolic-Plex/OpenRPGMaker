// 조수 v2 공용 야외 캔버스 빌더(Track C 탈빌더 — 모든 야외 칩셋 공용).
// 모델이 spec.villageCanvas(곡선 길·강·연못·광장·건물·담장·다리·소품)를 직접 작성해 보내면,
// 고정 스켈레톤 구성기(compose_*_map)를 거치지 않고 lay_village_canvas 로 그대로 시공한다.
// 문 좌표(state.doors)와 구조물 배치(structurePlacements)를 남겨 뒤이은 실내 방 연결(linkWorldRoom·hints.door)과
// 장소 조회(resolveWhere)가 모든 칩셋에서 그대로 이어지게 한다.
import { isBlankMap } from "@/editor/tools/mapEmptiness";
import { isPassable } from "@/project/collision";
import type { GameMap, Project } from "@/project/types";
import { askedPlaceTarget } from "../placeTarget";
import { parseWorldStyle, worldById, worldOf } from "../world";
import type { BuildRun, PlaceBuildResult, PlaceBuilder, PlaceRecord, PlaceSpec } from "../../shared/types";

/** style id / 별칭 → 야외 캔버스 칩셋 id. */
export const OUTDOOR_CANVAS_STYLE_TILESETS: Readonly<Record<string, string>> = {
  fantasy: "beodeul_city",
  beodeul: "beodeul_city",
  beodeul_city: "beodeul_city",
  joseon: "joseon_baram",
  joseon_baram: "joseon_baram",
  "kr-modern": "modern_city",
  modern_city: "modern_city",
  "jp-modern": "jp_city",
  jp_city: "jp_city",
  wizarding: "wizarding_world",
  wizarding_world: "wizarding_world",
  steampunk: "steampunk_city",
  steampunk_city: "steampunk_city",
  cyberpunk: "cyberpunk_city",
  cyberpunk_city: "cyberpunk_city",
  sengoku: "sengoku_edo",
  sengoku_edo: "sengoku_edo",
  murim: "murim_wuxia",
  murim_wuxia: "murim_wuxia",
  campus: "modern_campus",
  modern_campus: "modern_campus",
  gothic: "gothic_manor",
  gothic_manor: "gothic_manor",
  snow_north: "snow_north",
  desert_east: "desert_east",
  pirate_isles: "pirate_isles",
  sky_island: "sky_island",
  prehistoric: "prehistoric",
  sf_station: "sf_station",
  wasteland: "wasteland_ruins",
  wasteland_ruins: "wasteland_ruins",
  farm_valley: "farm_valley",
  hunter_gate: "hunter_gate",
  occult_zombie: "occult_zombie",
  wild_frontier: "wild_frontier",
};

/**
 * 1회차 make_place 에서 정적 구성기 대신 villageCanvas 카탈로그를 돌려줘 모델이 직접 설계하게 할 야외 칩셋 집합.
 * beodeul_city 도 라이브 턴(env.contextEpoch)에서는 직접 설계 캔버스를 우선한다 —
 * 대형 판타지 성곽 왕도·항구 교역 도시·마을을 bd-bgen-* 랜드마크·bd-block-* 시가지 블록·3/4 석조 성벽(wallRings)으로
 * 모델이 자유롭게 조합할 수 있다(기존 hints.layout / villageLayout / terrainSeed / preset 요청은 레거시 경로 유지).
 */
export const CANVAS_FIRST_TILESETS: ReadonlySet<string> = new Set([
  "beodeul_city",
  "joseon_baram",
  "snow_north",
  "desert_east",
  "pirate_isles",
  "sky_island",
  "steampunk_city",
  "prehistoric",
  "sengoku_edo",
  "sf_station",
  "cyberpunk_city",
  "wasteland_ruins",
  "wizarding_world",
  "gothic_manor",
  "murim_wuxia",
  "farm_valley",
  "hunter_gate",
  "occult_zombie",
  "jp_city",
  "modern_city",
  "modern_campus",
  "wild_frontier",
]);

/** 모델이 직접 좌표·곡선 길·강·건물·소품을 쓴 평면 캔버스 배치가 왔는가. */
export function hasVillageCanvas(spec: Pick<PlaceSpec, "villageCanvas"> | undefined): boolean {
  const c = spec?.villageCanvas;
  return !!c && typeof c === "object" && (
    (Array.isArray(c.surfaces) && c.surfaces.length > 0)
    || (Array.isArray(c.buildings) && c.buildings.length > 0)
    || (Array.isArray(c.plateaus) && c.plateaus.length > 0)
    || (Array.isArray(c.forests) && c.forests.length > 0)
  );
}

/** 명세와 프로젝트에서 야외 캔버스 대상 칩셋 id 를 결정한다. */
export function canvasTilesetFor(
  spec: Pick<PlaceSpec, "style" | "villageCanvas"> | undefined,
  project: Pick<Project, "tilesets" | "maps" | "startMapId" | "gameBlueprint">,
  currentMapId?: string,
): string | undefined {
  const explicit = spec?.villageCanvas?.tilesetId?.trim();
  if (explicit && project.tilesets[explicit]) return explicit;

  const rawStyle = (spec?.style ?? "").trim();
  if (rawStyle) {
    const parsedWorld = parseWorldStyle(rawStyle);
    if (parsedWorld && project.tilesets[parsedWorld.world.tilesetId]) return parsedWorld.world.tilesetId;
    if (rawStyle.startsWith("world:")) {
      const worldId = rawStyle.slice("world:".length).split(":")[0];
      const w = worldById(worldId);
      if (w && project.tilesets[w.tilesetId]) return w.tilesetId;
    }
    if (rawStyle.startsWith("pool:")) {
      const tid = rawStyle.slice("pool:".length).trim();
      if (tid && project.tilesets[tid]) return tid;
    }
    const mapped = OUTDOOR_CANVAS_STYLE_TILESETS[rawStyle.toLowerCase()];
    if (mapped && project.tilesets[mapped]) return mapped;
    if (project.tilesets[rawStyle]) return rawStyle;
  }

  const bpWorld = worldOf(project);
  if (bpWorld && project.tilesets[bpWorld.tilesetId]) return bpWorld.tilesetId;

  const curTs = project.maps[currentMapId ?? project.startMapId]?.tilesetId;
  if (curTs && CANVAS_FIRST_TILESETS.has(curTs) && project.tilesets[curTs]) return curTs;

  return project.tilesets.beodeul_city ? "beodeul_city" : undefined;
}

/**
 * 야외 마을·거리 요청이 정적 프리셋(spec.preset)을 명시하지 않았고 아직 캔버스 배치도 안 줬으며
 * 대상 칩셋이 캔버스 우선 야외 칩셋(CANVAS_FIRST_TILESETS)인가.
 * true 이면 라이브 모델 턴(env.contextEpoch)에서 make_place 가 1회 카탈로그를 돌려줘 직접 설계하게 한다.
 */
export function wantsOutdoorCanvas(
  spec: Partial<PlaceSpec> | undefined,
  project: Pick<Project, "tilesets" | "maps" | "startMapId" | "gameBlueprint">,
  currentMapId?: string,
): string | undefined {
  if (!spec || (spec.type !== "village" && spec.type !== "street")) return undefined;
  if (hasVillageCanvas(spec)) return undefined;
  if (typeof spec.preset === "string" && spec.preset.trim()) return undefined;
  if (spec.villageLayout || (spec.hints && typeof spec.hints.layout === "object") || (spec.hints && (spec.hints.terrainSeed !== undefined || spec.hints.terrainGen !== undefined))) return undefined;
  const rawStyle = (spec.style ?? "").trim().toLowerCase();
  if (rawStyle === "monster") return undefined;
  // 전용 선박 갑판 구성기(world:pirate_isles:deck)는 수동 villageCanvas 대신 compose_pirate_isles_map{kind:"deck"} 로 직행한다.
  if (rawStyle === "world:pirate_isles:deck") return undefined;
  const tid = canvasTilesetFor(spec, project, currentMapId);
  if (!tid || !CANVAS_FIRST_TILESETS.has(tid) || !project.tilesets[tid]) return undefined;
  if (!rawStyle && !worldOf(project)) {
    const curMap = project.maps[currentMapId ?? project.startMapId];
    if (!curMap || curMap.tilesetId !== tid) return undefined;
  }
  return tid;
}

function entranceOf(project: Project, map: GameMap): { x: number; y: number } {
  let best: { x: number; y: number; d: number } | undefined;
  const cx = Math.floor(map.width / 2);
  for (let y = map.height - 1; y >= 0; y--) {
    for (let x = 0; x < map.width; x++) {
      if (!isPassable(project, map, x, y)) continue;
      const d = (map.height - 1 - y) * 3 + Math.abs(x - cx);
      if (!best || d < best.d) best = { x, y, d };
    }
    if (best && map.height - 1 - y > 4) break;
  }
  return best ? { x: best.x, y: best.y } : { x: cx, y: Math.floor(map.height / 2) };
}

function targetMap(run: BuildRun, spec: PlaceSpec, previous?: PlaceRecord): { reuse?: string; newId?: string; refuse?: string } {
  const project = run.ctx.project;
  const own = previous?.result.mapIds[0] ?? spec.mapId;
  if (own) {
    const map = project.maps[own];
    if (!map) return { newId: own };
    if (isBlankMap(map) || (previous && map.events.length === 0)) return { reuse: own };
    if (previous) return { refuse: `${map.name} 에 이미 이벤트·사람 ${map.events.length}개가 있어 다시 짓지 않는다 — 다시 지으면 다 지워진다. 남은 문제는 add_people·move_event·stamp_object 로 고치거나 보고에 적는다.` };
    return {};
  }
  for (const id of askedPlaceTarget(spec) === "new" ? [] : [run.ctx.currentMapId, project.startMapId]) {
    const map = id ? project.maps[id] : undefined;
    if (map && isBlankMap(map)) return { reuse: map.id };
  }
  return {};
}

function build(run: BuildRun, spec: PlaceSpec, previous?: PlaceRecord): PlaceBuildResult {
  const first = run.calls.length;
  const warnings: string[] = [];
  const canvas = spec.villageCanvas;
  if (!canvas) {
    return { ok: false, mapIds: [], summary: "villageCanvas is missing.", warnings, missingArt: [], calls: [] };
  }
  const tilesetId = canvasTilesetFor(spec, run.ctx.project, run.ctx.currentMapId);
  if (!tilesetId || !run.ctx.project.tilesets[tilesetId]) {
    return { ok: false, mapIds: [], summary: `chipset "${canvas.tilesetId ?? spec.style ?? ""}" is not in this project.`, warnings, missingArt: [], calls: [] };
  }
  const where = targetMap(run, spec, previous);
  if (where.refuse) {
    return { ok: false, mapIds: previous?.result.mapIds ?? [], summary: where.refuse, warnings, missingArt: [], calls: [], state: previous?.result.state };
  }

  const reuse = where.reuse;
  const existingMap = reuse ? run.ctx.project.maps[reuse] : undefined;
  let reuseId: string | undefined;
  let spare: string | undefined;
  if (reuse && existingMap && existingMap.tilesetId !== tilesetId) {
    const tmp = run.call("create_map", { name: "임시", width: 3, height: 3, tilesetId: existingMap.tilesetId });
    spare = tmp.ok ? (tmp.data as { mapId?: string } | undefined)?.mapId : undefined;
    const removed = run.call("remove_map", { mapId: reuse });
    if (removed.ok) reuseId = reuse;
    else warnings.push(`빈 맵 ${reuse} 를 비우지 못해 새 맵에 지었다(${String(removed.summary ?? "").slice(0, 120)})`);
  }
  const sameTsReuse = reuse && existingMap && existingMap.tilesetId === tilesetId ? reuse : undefined;

  const res = run.call("lay_village_canvas", {
    canvas: { ...canvas, tilesetId },
    tilesetId,
    name: spec.name,
    ...(sameTsReuse ? { mapId: sameTsReuse } : reuseId ?? where.newId ? { id: reuseId ?? where.newId } : {}),
  });
  if (spare && run.ctx.project.maps[spare]) run.call("remove_map", { mapId: spare });

  const data = (res.data ?? {}) as {
    mapId?: string;
    tilesetId?: string;
    entrance?: { x: number; y: number } | null;
    doors?: readonly { piece: string; name: string; door: readonly [number, number]; step: readonly [number, number]; front: readonly [number, number] }[];
    stats?: { buildingsCount?: number; doorsReachable?: number; doorsTotal?: number; bareGrassPct?: number; stampedProps?: number };
  };
  const mapId = data.mapId;
  if (!res.ok || !mapId || !run.ctx.project.maps[mapId]) {
    return { ok: false, mapIds: [], summary: `${tilesetId} 캔버스 시공 실패: ${String(res.summary ?? "").slice(0, 300)}`, warnings, missingArt: [], calls: run.calls.slice(first) };
  }
  warnings.push(...(res.warnings ?? []));

  const project = run.ctx.project;
  const map = project.maps[mapId]!;
  const ent = data.entrance ?? entranceOf(project, map);
  if ((reuseId ?? sameTsReuse) && (reuseId ?? sameTsReuse) === project.startMapId) {
    run.call("set_start_position", { mapId, x: ent.x, y: ent.y });
  }
  const entrance = project.startMapId === mapId && project.startPos
    ? { mapId, x: project.startPos.x, y: project.startPos.y }
    : { mapId, x: ent.x, y: ent.y };

  const doors = (data.doors ?? []).map((d) => ({
    x: d.front[0],
    y: d.front[1],
    door: d.door,
    front: d.front,
    kit: d.piece,
    label: d.name,
  }));
  const doorSummary = doors.length
    ? ` — 건물 문: ${doors.slice(0, 8).map((d) => `${d.label} door(${d.door[0]},${d.door[1]}) front(${d.front[0]},${d.front[1]})`).join(", ")}${doors.length > 8 ? ` 외 ${doors.length - 8}곳` : ""}`
    : "";
  const s = data.stats ?? {};
  return {
    ok: true,
    mapIds: [mapId],
    entrance,
    summary: `${spec.name}: ${tilesetId} 직접 설계 캔버스 (${map.width}×${map.height}, 건물 ${s.buildingsCount ?? 0}채, 소품/담장 ${s.stampedProps ?? 0}, 문 도달 ${s.doorsReachable ?? 0}/${s.doorsTotal ?? 0})${doorSummary}`,
    warnings,
    missingArt: [],
    calls: run.calls.slice(first),
    state: { canvas: true, tilesetId, doors: doors.map(({ x, y, door, front, kit, label }) => ({ x, y, door, front, kit, label })) },
  };
}

/** 모든 야외 칩셋의 직접 설계 캔버스(spec.villageCanvas)를 1순위로 받는 공용 빌더(조선은 zone 실내 연결이 있어 joseon 빌더가 받는다). */
export const VILLAGE_CANVAS_BUILDER: PlaceBuilder = {
  id: "village-canvas",
  accepts: (spec) => {
    const st = (spec.style ?? "").trim().toLowerCase();
    return (spec.type === "village" || spec.type === "street")
      && (hasVillageCanvas(spec) || st === "wild_frontier")
      && st !== "joseon"
      && (spec.villageCanvas?.tilesetId ?? "").trim().toLowerCase() !== "joseon_baram";
  },
  build,
};
