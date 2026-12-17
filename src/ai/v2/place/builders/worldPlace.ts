// 조수 v2 세계 장소 빌더 — 게임 세계(world.ts)의 장소 종류 하나를 그 칩셋의 결정론 구성기 한 번으로 짓는다(style "world:<세계>:<종류>").
// 새 그림·새 시공기는 없다: 맵을 만들고(구성기가 스스로 만드는 세계는 newMap) compose_*_map 을 부른 뒤, 잇기에 쓸 들어오는 칸과 집 문 앞 칸을 결과에 싣는다.
import { isPassable } from "@/project/collision";
import { isUntouchedMap } from "@/project/projectBlankness";
import { prepareTool } from "@/editor/tools/asyncToolRunner";
import { joseonDoorsOfMap } from "@/editor/tools/joseonInteriorLink";
import type { GameMap, Project } from "@/project/types";
import { parseWorldStyle, ROOM_PROGRAM_TOOL, type WorldKind, type WorldSetting } from "../world";
import type { BuildRun, PlaceBuildResult, PlaceBuilder, PlaceRecord, PlaceSpec } from "../../shared/types";
import { onePassRefusal } from "../onePass";
import { roadExitNote } from "./villagePool";

type Cell = { readonly x: number; readonly y: number };
type Door = Cell & { readonly kit?: string };
/** 구성기마다 씨앗에 따라 짜지 못하는 판이 있다 — 씨앗을 바꿔 몇 번 더. */
const SEED_TRIES = 4;

const cellOf = (v: unknown): Cell | undefined => {
  const c = v as { x?: unknown; y?: unknown } | undefined;
  return c && Number.isInteger(c.x) && Number.isInteger(c.y) ? { x: Number(c.x), y: Number(c.y) } : undefined;
};
const walkable = (project: Project, map: GameMap, c: Cell | undefined): c is Cell => !!c && c.x >= 0 && c.y >= 0 && c.x < map.width && c.y < map.height && isPassable(project, map, c.x, c.y);

/** 맨 아래에서 위로, 가운데에서 바깥으로 처음 만나는 걸을 수 있는 칸 — 실내는 아래 출입구 틈, 바깥은 남쪽 길 끝. */
function lowestWalk(project: Project, map: GameMap): Cell | undefined {
  const cx = Math.floor(map.width / 2);
  for (let y = map.height - 1; y >= 0; y--) for (let d = 0; d < map.width; d++) for (const x of [cx + d, cx - d]) {
    if (x >= 0 && x < map.width && isPassable(project, map, x, y)) return { x, y };
  }
  return undefined;
}

/**
 * 구성기 결과에서 집 문 앞 칸(걸어 설 수 있는 접근 칸)과 그 집 이름 — 구성기마다 모양이 다르다:
 * buildings[{name, kit, doors[], access[]}](북방·에도·사막·하늘섬·증기·선사) 또는 areas[{name, tag, door, access?}](해적·SF·황무지).
 */
function doorsOf(project: Project, map: GameMap, data: Record<string, unknown>): Door[] {
  const doors: Door[] = [];
  const add = (cell: Cell | undefined, kit: string) => { if (walkable(project, map, cell) && !doors.some((d) => d.x === cell.x && d.y === cell.y)) doors.push({ ...cell, kit }); };
  for (const b of (Array.isArray(data.buildings) ? data.buildings : []) as Record<string, unknown>[]) {
    const kit = `${String(b.kit ?? "")} ${String(b.name ?? "")}`.trim();
    const access = (Array.isArray(b.access) ? b.access : []).map(cellOf);
    const door = (Array.isArray(b.doors) ? b.doors : []).map(cellOf)[0];
    add(access[0] ?? (door ? { x: door.x, y: door.y + 1 } : undefined), kit);
  }
  for (const a of (Array.isArray(data.areas) ? data.areas : []) as Record<string, unknown>[]) {
    if (a.tag === "exit") continue;   // 방 자신의 나가는 문 — 들어오는 칸(exitCell)으로 쓴다
    const door = cellOf(a.door);
    add(cellOf(a.access) ?? (door ? { x: door.x, y: door.y + 1 } : undefined), `${String(a.tag ?? "")} ${String(a.name ?? "")}`.trim());
  }
  const entrances = (Array.isArray(data.entrances) ? data.entrances : []) as Record<string, unknown>[];
  const dedupEntrances = entrances.filter((e, i, all) => !all.some((o, j) => j < i && o.kit === e.kit && o.y === e.y && Math.abs(Number(o.x) - Number(e.x)) === 1));
  const yardTokens = ["fountain", "well", "gazebo", "folly"];
  const isYardProp = (kit: unknown): boolean => { const k = String(kit ?? "").toLowerCase(); return yardTokens.some((tok) => k.includes(tok)); };
  for (const e of [...dedupEntrances.filter((x) => !isYardProp(x.kit)), ...dedupEntrances.filter((x) => isYardProp(x.kit))]) {
    const door = cellOf(e);
    add(cellOf(e.access) ?? (door ? { x: door.x, y: door.y + 1 } : undefined), `${String(e.kit ?? "")} ${String(e.building ?? "")}`.trim());
  }
  for (const jd of joseonDoorsOfMap(map)) {
    add({ x: jd.step[0], y: jd.step[1] }, `${jd.piece} ${jd.name}`.trim());
  }
  const nCells = ((Array.isArray(data.doorCells) ? data.doorCells : []) as Record<string, unknown>[]).filter((d) => d.side === "n");
  for (const [i, d] of nCells.entries()) {
    if (nCells.some((o, j) => j < i && o.y === d.y && Math.abs(Number(o.x) - Number(d.x)) === 1)) continue;
    const c = cellOf(d);
    if (!c) continue;
    const hit = [c.y - 1, c.y].map((y) => ({ x: c.x, y })).find((p) => walkable(project, map, p) && p.y > 0 && !isPassable(project, map, p.x, p.y - 1));
    add(hit, "castle-door 성채 문");
  }
  return doors;
}

/** 해적 실내처럼 나가는 문을 areas[{tag:"exit", door}] 로 돌려주는 구성기의 그 칸. */
function exitCell(project: Project, map: GameMap, data: Record<string, unknown>): Cell | undefined {
  for (const a of (Array.isArray(data.areas) ? data.areas : []) as Record<string, unknown>[]) {
    if (a.tag !== "exit") continue;
    const hit = [cellOf(a.door), cellOf(a.access)].find((c): c is Cell => walkable(project, map, c));
    if (hit) return hit;
  }
  return undefined;
}

function skyFurnishFromSpec(spec?: PlaceSpec): Record<string, unknown> | undefined {
  if (!spec) return undefined;
  const zoneAnchors = (spec.zones ?? []).flatMap((z) => z.anchors ?? []);
  const zoneVignettes = (spec.zones ?? []).flatMap((z) => z.vignettes ?? []);
  const features = spec.features ?? [];
  const anchor = zoneAnchors[0];
  const props = [...zoneAnchors.slice(1), ...zoneVignettes, ...features].filter((s) => typeof s === "string" && s.trim().length > 0);
  const layout = spec.preset?.trim() || spec.theme?.trim() || undefined;
  if (!anchor && !props.length && !layout) return undefined;
  return { ...(anchor ? { anchor } : {}), ...(props.length ? { props } : {}), ...(layout ? { layout } : {}) };
}

function compose(run: BuildRun, world: WorldSetting, kind: WorldKind, name: string, seed0: number, exits: PlaceSpec["exits"], program?: PlaceSpec["program"], spec?: PlaceSpec): { map?: GameMap; data: Record<string, unknown>; seed: number; error?: string } {
  const composer = world.composer!, c = kind.compose!;
  const tool = c.tool ?? composer.tool;
  if (tool === "import_region_reference") {
    const res = run.call(tool, { id: c.value, name });
    const data = (res.data ?? {}) as Record<string, unknown>;
    const builtId = data.mapId as string | undefined;
    const map = builtId ? run.ctx.project.maps[builtId] : undefined;
    return res.ok && map ? { map, data, seed: 1 } : { data: {}, seed: 1, error: String(res.summary ?? "").slice(0, 240) };
  }
  // 목적표(바깥 장소, 그 종류를 선언한 세계만): 맵 크기는 종류의 고정 크기가 아니라 목적표의 건물 수에서 나오고, 구성기는 그 역할 건물과 채움 집만 놓는다.
  const planned = program && !kind.indoor && world.program?.decl.kinds[c.value] ? program : undefined;
  const size = planned ? world.program!.size(c.value, planned) : { w: c.size[0], h: c.size[1] };
  const skyFurnish = tool === "compose_sky_island_map" && kind.indoor ? skyFurnishFromSpec(spec) : undefined;
  let mapId: string | undefined;
  let error = "";
  for (let t = 0; t < SEED_TRIES; t++) {
    const seed = (seed0 + t * 97) % 9000 + 1;
    let res;
    // 다른 맵으로 나가는 변(바깥 장소만) — exits 를 받는 구성기가 그 변까지 길을 낸다.
    const out = {
      ...(exits?.length && !kind.indoor && composer.exits ? { exits } : {}),
      ...(planned ? { program: planned } : {}),
      ...(skyFurnish ? { furnish: skyFurnish } : {}),
    };
    // 방 구성 도구는 맵을 스스로 만든다(크기는 방 구성이 정한다) — 못 지으면 맵이 남지 않아 씨앗만 바꿔 다시 부른다.
    if (tool === ROOM_PROGRAM_TOOL) res = run.call(tool, { tileset: world.tilesetId, name, layout: { program: c.value, seed } });
    else if (tool === "build_wizarding_space" || tool === "build_gothic_place") {
      const [base, variant] = c.value.split(":");
      const hubDoors = tool === "build_wizarding_space" && !kind.indoor && base === "shared"
        ? (variant === "corridor"
          ? { doors: [{ side: "s", kind: "double" }, { side: "n", offset: 2 }, { side: "n", offset: 6 }, { side: "w" }, { side: "e" }] }
          : { doors: [{ side: "s", kind: "double" }, { side: "n", offset: 6 }, { side: "n", offset: 14, kind: "double" }, { side: "n", offset: 23 }, { side: "w" }, { side: "e" }] })
        : {};
      res = run.call(tool, { [composer.param]: base, ...(variant ? { variant } : {}), name, seed, ...hubDoors });
    } else if (composer.newMap && !mapId) res = run.call(tool, { [composer.param]: c.value, newMap: { name }, seed, ...out });
    else {
      if (!mapId) {
        const made = run.call("create_map", { name, width: size.w, height: size.h, tilesetId: world.tilesetId });
        mapId = (made.data as { mapId?: string } | undefined)?.mapId;
        if (!made.ok || !mapId) return { data: {}, seed, error: `create_map: ${String(made.summary ?? "").slice(0, 200)}` };
      }
      res = run.call(tool, { mapId, [composer.param]: c.value, seed, ...(t > 0 ? { replace: true } : {}), ...out });
    }
    const data = (res.data ?? {}) as Record<string, unknown>;
    const builtId = (data.mapId as string | undefined) ?? mapId;
    const map = builtId ? run.ctx.project.maps[builtId] : undefined;
    if (res.ok && map) return { map, data, seed };
    error = String(res.summary ?? "").slice(0, 240);
  }
  // 짜지 못한 채 남은 빈 맵은 치운다(세는 맵도 아니고 길도 없는 맵이 프로젝트에 남는다).
  if (mapId && run.ctx.project.maps[mapId] && isUntouchedMap(run.ctx.project.maps[mapId]!)) run.call("remove_map", { mapId });
  return { data: {}, seed: seed0, error };
}

/** 들어오는 칸: 실내는 아래 출입구 틈(구성기 exits·doors, 없으면 맨 아래 걸음 칸), 바깥은 구성기 시작 칸. */
function entryOf(project: Project, map: GameMap, kind: WorldKind, data: Record<string, unknown>): { entry: Cell; start?: Cell } {
  const exits = (Array.isArray(data.exits) ? data.exits : []).map(cellOf).filter((c): c is Cell => walkable(project, map, c));
  const sDoors = ((Array.isArray(data.doorCells) ? data.doorCells : []) as Record<string, unknown>[]).filter((d) => d.side === "s").map(cellOf).filter((c): c is Cell => walkable(project, map, c));
  const start = [cellOf(data.start), cellOf(data.spawn)].find((c): c is Cell => walkable(project, map, c));
  const entry = (kind.indoor ? exits[0] ?? sDoors[0] ?? exitCell(project, map, data) ?? lowestWalk(project, map) : start ?? exits[0] ?? sDoors[0] ?? lowestWalk(project, map)) ?? { x: 0, y: 0 };
  return { entry, ...(start ? { start } : {}) };
}

/** 목적표가 짓는 방(place/programRooms.ts) — 세계의 실내 종류 하나를 구성기로 짓고 들어오는 칸을 돌려준다. 장소 기록·시작 자리는 건드리지 않는다. */
export function composeWorldRoom(run: BuildRun, world: WorldSetting, kind: WorldKind, name: string, seed: number): { mapId: string; entrance: Cell } | { error: string } {
  const made = compose(run, world, kind, name, seed, undefined);
  if (!made.map) return { error: made.error ?? "" };
  const map = run.ctx.project.maps[made.map.id]!;
  if (map.name !== name) run.call("set_map_properties", { mapId: map.id, name });
  return { mapId: map.id, entrance: entryOf(run.ctx.project, run.ctx.project.maps[map.id]!, kind, made.data).entry };
}

function build(run: BuildRun, spec: PlaceSpec, previous?: PlaceRecord): PlaceBuildResult {
  const first = run.calls.length;
  const fail = (summary: string): PlaceBuildResult => ({ ok: false, mapIds: previous?.result.mapIds ?? [], summary, warnings: [], missingArt: [], calls: run.calls.slice(first) });
  const parsed = parseWorldStyle(spec.style);
  if (!parsed) return fail(`unknown world place style «${spec.style ?? ""}».`);
  const { world, kind } = parsed;
  if (previous && !spec.villageCanvas && !spec.layout) return fail(onePassRefusal(spec.name));
  if (!run.ctx.project.tilesets[world.tilesetId]) return fail(`this project has no ${world.tilesetId} chipset — the ${world.name} world cannot be built here.`);
  const made = compose(run, world, kind, spec.name, spec.salt ?? 1, spec.exits, spec.program, spec);
  if (!made.map) return fail(`${world.name} ${kind.id} «${spec.name}» could not be composed: ${made.error ?? ""}`);
  const mapId = made.map.id;
  if (made.map.name !== spec.name) run.call("set_map_properties", { mapId, name: spec.name });
  // 위험한 종류는 맵 성격을 적어 둔다 — 이름에 «도시»·«마을»이 들면(「폐허 도시」) 이름 추정이 마을로 보아 보이는 적을 거절했다.
  if (kind.danger) run.call("set_map_properties", { mapId, mapRole: kind.indoor ? "dungeon" : "field" });
  const project = run.ctx.project, map = project.maps[mapId]!;
  const { entry, start } = entryOf(project, map, kind, made.data);
  const startMap = project.maps[project.startMapId];
  if (project.startMapId !== mapId && (!startMap || isUntouchedMap(startMap))) {
    const spot = start ?? entry;
    run.call("set_start_position", { mapId, x: spot.x, y: spot.y });
  }
  const doors = kind.indoor ? [] : doorsOf(run.ctx.project, run.ctx.project.maps[mapId]!, made.data);
  return {
    ok: true,
    mapIds: [mapId],
    entrance: { mapId, x: entry.x, y: entry.y },
    summary: `${spec.name}: ${world.name} ${kind.id} ${map.width}×${map.height} (${mapId}, seed ${made.seed})${doors.length ? `, ${doors.length} house doors` : ""}${roadExitNote(made.data)}`,
    warnings: [],
    missingArt: [],
    calls: run.calls.slice(first),
    state: { tilesetId: world.tilesetId, world: world.id, kind: kind.id, seed: made.seed, doors, start: start ?? entry },
  };
}

export const WORLD_PLACE_BUILDER: PlaceBuilder = {
  id: "world",
  onePass: true,
  accepts: (spec) => !!parseWorldStyle(spec.style),
  prepare: async (spec) => {
    const parsed = parseWorldStyle(spec.style);
    const tool = parsed?.kind.compose?.tool ?? parsed?.world.composer?.tool;
    if (tool === "import_region_reference" && parsed?.kind.compose?.value) {
      await prepareTool("import_region_reference", { id: parsed.kind.compose.value });
    }
  },
  build,
};
