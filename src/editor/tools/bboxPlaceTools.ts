// 모델이 칸 단위로 쓴 장소 배치를 그대로 까는 쓰기 도구(2026-10-31 조수 v2 bbox 장소). 함수는 검사하고 깔기만 한다.
//   lay_dungeon_layout — 던전 한 층(src/editor/dungeonKit/bboxFloor.ts). 다시 깔기(rebuild)는 같은 맵 자리에서: 바깥에서 들어오는 문은 새 입구 계단 앞으로,
//                        이 층의 바깥 문 이벤트는 새 입구 계단 칸으로 옮기고, 짓기 도구 밖에서 붙은 이벤트(사람·컷신)는 가장 가까운 걷는 칸으로 옮겨 싣는다.
//   lay_village_layout — 코드 지형 위 마을(src/editor/tools/bboxVillage.ts).
// 조수 v2 빌더(src/ai/v2/place/builders/placeLayoutBuild.ts)가 부른다. 레지스트리에는 있지만 v2 는 레지스트리 도구를 모델에게 보이지 않는다.
import { isPassable } from "@/project/collision";
import { addMapLocation, COMPOSED_LAYOUT_TAG } from "@/project/mapNamedLocations";
import type { GameEvent, GameMap, Project } from "@/project/types";
import { layBboxDungeon, type BboxDungeonLayout } from "../dungeonKit/bboxFloor";
import { assertMapIdAvailable } from "./mapHelpers";
import { MAP_TOOLS } from "./mapTools";
import { upsertEventIntoMap } from "./eventTools";
import { resolveGraphic } from "./eventCompile";
import { DUNGEON_ENTRANCE_TAG, linkEntranceInDraft } from "./dungeonLinkTools";
import { ToolError, type ToolDefinition } from "./types";
import { isBlankMap } from "./mapEmptiness";
import { layBboxVillageInDraft, type BboxVillageLayout } from "./bboxVillage";
import { layVillageCanvasInDraft, villageCanvasCatalog, VILLAGE_CANVAS_SCHEMA, type CanvasPlacedBuilding, type VillageCanvasLayout } from "./villageCanvas";

const createMapTool = MAP_TOOLS.find((tool) => tool.name === "create_map")!;
const resizeMapTool = MAP_TOOLS.find((tool) => tool.name === "resize_map")!;
/** 칸 배치로 지은 맵 표식(모델이 쓴 배치 요약 — 할 일 확인 placeLayoutChecks 가 읽는다). */
export const BBOX_DECL_TAG = "bbox-layout";

type Pt = { x: number; y: number };
function walkTransfers(node: unknown, visit: (cmd: Record<string, unknown>) => void): void {
  if (Array.isArray(node)) { for (const n of node) walkTransfers(n, visit); return; }
  if (!node || typeof node !== "object") return;
  const o = node as Record<string, unknown>;
  if (o.kind === "transfer" && typeof o.mapId === "string") visit(o);
  for (const v of Object.values(o)) if (v && typeof v === "object") walkTransfers(v, visit);
}
const transfersTo = (ev: GameEvent, mapId: string) => { let hit = false; walkTransfers(ev.pages ?? [], (c) => { if (c.mapId === mapId) hit = true; }); return hit; };
const transfersOut = (ev: GameEvent, self: string) => { let hit = false; walkTransfers(ev.pages ?? [], (c) => { if (c.mapId !== self) hit = true; }); return hit; };

function nearestFree(draft: Project, map: GameMap, want: Pt, taken: Set<string>): Pt | undefined {
  for (let r = 0; r < map.width + map.height; r += 1) for (let dx = -r; dx <= r; dx += 1) {
    const dy = r - Math.abs(dx);
    for (const sy of dy ? [-dy, dy] : [0]) {
      const x = want.x + dx, y = want.y + sy;
      if (x < 0 || y < 0 || x >= map.width || y >= map.height || taken.has(`${x},${y}`) || !isPassable(draft, map, x, y)) continue;
      return { x, y };
    }
  }
  return undefined;
}

/** 배치 요약을 맵 이름표 하나에 싣는다(사람에게 보이는 장소 목록에는 «배치 선언»). */
export function writeLayoutDecl(map: GameMap, kind: "dungeon" | "village", decl: Record<string, unknown>): void {
  map.locations = (map.locations ?? []).filter((l) => !(l.tags ?? []).includes(BBOX_DECL_TAG));
  addMapLocation(map, { name: kind === "dungeon" ? "배치 선언(던전)" : "배치 선언(마을)", x: 0, y: 0, w: 1, h: 1, note: JSON.stringify(decl), tags: [BBOX_DECL_TAG, "decl", kind, COMPOSED_LAYOUT_TAG] });
}
export function readLayoutDecl(map: GameMap): { kind: string; decl: Record<string, unknown> } | undefined {
  const l = (map.locations ?? []).find((q) => (q.tags ?? []).includes(BBOX_DECL_TAG));
  if (!l) return undefined;
  try { return { kind: (l.tags ?? []).includes("village") ? "village" : "dungeon", decl: JSON.parse(l.note ?? "{}") as Record<string, unknown> }; } catch { return undefined; }
}

/** 새 맵을 만들거나(이름) 있는 맵을 다시 깐다. 다시 까는 맵의 이벤트는 돌려준다(옮겨 싣기는 부른 쪽). */
function prepareMap(draft: Project, args: Record<string, unknown>, W: number, H: number, tilesetId: string, role: "dungeon" | "village"): { map: GameMap; old: GameEvent[] } {
  let mapId = typeof args.mapId === "string" && args.mapId ? args.mapId : "";
  let old: GameEvent[] = [];
  if (mapId) {
    const existing = draft.maps[mapId];
    if (!existing) throw new ToolError(`map ${mapId} does not exist.`, { code: "map-not-found", mapId });
    if (existing.tilesetId !== tilesetId) {
      if (!isBlankMap(existing)) {
        throw new ToolError(`map ${mapId} is not a ${tilesetId} map — leave mapId out to build a new map.`, { code: "tileset-family-mismatch", mapId });
      }
      existing.tilesetId = tilesetId;
    }
    old = existing.events;
    existing.events = [];
    delete existing.lowerTileStacks; delete existing.upperTileStacks;
    if (existing.width !== W || existing.height !== H) resizeMapTool.run(draft, { mapId, width: W, height: H });
    if (typeof args.name === "string" && args.name.trim()) existing.name = args.name.trim();
  } else {
    mapId = typeof args.id === "string" && args.id.trim() ? args.id.trim() : "";
    if (mapId) assertMapIdAvailable(draft, mapId);
    const created = createMapTool.run(draft, { ...(mapId ? { id: mapId } : {}), name: typeof args.name === "string" && args.name.trim() ? args.name.trim() : role === "dungeon" ? "던전" : "마을", width: W, height: H, tilesetId, border: "none" });
    mapId = (created.data as { mapId?: string; id?: string } | undefined)?.mapId ?? (created.data as { id?: string } | undefined)?.id ?? mapId;
    if (!mapId || !draft.maps[mapId]) throw new ToolError("could not create the map.", { code: "create-map-failed" });
  }
  const map = draft.maps[mapId]!;
  for (const layer of ["lowerOverlayTiles", "upperOverlayTiles"] as const) if (map[layer]) map[layer] = new Array<number>(W * H).fill(-1);
  delete map.relief;
  return { map, old };
}

/** 다시 깐 맵: 바깥에서 들어오는 문 → 새 착지, 이 맵의 바깥 문 → 새 문 칸, 그 밖 손으로 붙인 이벤트 → 가까운 걷는 칸. */
function carryEvents(draft: Project, map: GameMap, old: readonly GameEvent[], gate: Pt | undefined, land: Pt, notes: string[]): void {
  const taken = new Set(map.events.map((e) => `${e.x},${e.y}`));
  const builder = `ev_${map.id}_`;
  for (const ev of old) {
    if (transfersOut(ev, map.id) && gate) {
      const moved = { ...structuredClone(ev), x: gate.x, y: gate.y } as GameEvent;
      upsertEventIntoMap(map, moved); taken.add(`${gate.x},${gate.y}`); continue;
    }
    if (ev.id.startsWith(builder)) continue;
    const at = isPassable(draft, map, ev.x, ev.y) && !taken.has(`${ev.x},${ev.y}`) ? { x: ev.x, y: ev.y } : nearestFree(draft, map, { x: Math.min(ev.x, map.width - 1), y: Math.min(ev.y, map.height - 1) }, taken);
    if (!at) { notes.push(`event "${ev.name ?? ev.id}" had no free cell on the relaid map and was dropped.`); continue; }
    upsertEventIntoMap(map, { ...structuredClone(ev), x: at.x, y: at.y } as GameEvent); taken.add(`${at.x},${at.y}`);
  }
  let retargeted = 0;
  for (const m of Object.values(draft.maps)) {
    if (m.id === map.id) continue;
    for (const ev of m.events) if (transfersTo(ev, map.id)) { walkTransfers(ev.pages ?? [], (c) => { if (c.mapId === map.id) { c.x = land.x; c.y = land.y; } }); retargeted += 1; }
  }
  if (retargeted) notes.push(`${retargeted} door(s) from other maps now arrive at the new entrance (${land.x},${land.y}).`);
}

const LAYOUT_ANY = { type: "object", description: "the model-written layout (see the v2 card)" } as const;

export const LAY_DUNGEON_LAYOUT_TOOL: ToolDefinition = {
  name: "lay_dungeon_layout",
  description: "Lays a model-written dungeon floor layout exactly (rooms, corridors, doors, hazards, pieces) on the beodeul dungeon chipset and checks it. Rejects with English problems and cell coordinates when the layout breaks the grid rules. Used by the v2 assistant path.",
  mode: "write",
  parameters: { type: "object", properties: { layout: LAYOUT_ANY, name: { type: "string" }, mapId: { type: "string" }, id: { type: "string" },
    entrance: { type: "object", properties: { fromMapId: { type: "string" }, x: { type: "integer" }, y: { type: "integer" } } } }, required: ["layout"] },
  run(draft, args) {
    const tilesetId = "beodeul_city";
    const ts = draft.tilesets[tilesetId];
    if (!ts) throw new ToolError("the beodeul_city chipset is not in this project.", { code: "tileset-missing" });
    const L = args.layout as BboxDungeonLayout;
    const res = layBboxDungeon(ts, L);
    if (!res.ok || !res.out) throw new ToolError(`Rejected: ${res.errors.slice(0, 30).join(" | ")}`, { code: "layout-rejected" });
    const o = res.out;
    const notes: string[] = [...res.warnings];
    const { map, old } = prepareMap(draft, args, o.W, o.H, tilesetId, "dungeon");
    map.lowerTiles = o.lower.slice();
    map.upperTiles = o.upper.slice();
    map.mapRole = "dungeon";
    map.locations = (map.locations ?? []).filter((l) => !(l.tags ?? []).some((t) => t === "dungeon-room" || t === DUNGEON_ENTRANCE_TAG || t === BBOX_DECL_TAG));
    const LABEL: Record<string, string> = { entrance: "입구", guard: "경비실", puzzle: "수수께끼 방", treasure: "보물 방", antechamber: "보스 앞방", boss: "보스방", other: "방" };
    for (const r of o.rooms) addMapLocation(map, { name: `${LABEL[r.purpose] ?? "방"} ${r.id}`, x: r.x, y: r.y, w: r.w, h: r.h, note: `${r.purpose} · ${r.cells.length} cells`, tags: ["dungeon-room", COMPOSED_LAYOUT_TAG, r.kind, r.purpose, "bbox-room"] });
    const gate = { x: o.stairsUp.x, y: o.stairsUp.y }, land = o.stairsUp.front;
    addMapLocation(map, { name: "던전 입구", x: gate.x, y: gate.y, w: 1, h: 1, note: `야외로 나가는 문 칸 (${gate.x},${gate.y}) · 도착 칸 (${land.x},${land.y})`, tags: [DUNGEON_ENTRANCE_TAG, COMPOSED_LAYOUT_TAG, `gate:${gate.x},${gate.y}`, `land:${land.x},${land.y}`] });
    writeLayoutDecl(map, "dungeon", {
      theme: o.type, rooms: o.rooms.map((r) => ({ id: r.id, purpose: r.purpose, x: r.x, y: r.y, w: r.w, h: r.h })),
      pieces: o.stamped.map((s) => [s.kitId, s.x, s.y, s.name]), stairsUp: { ...gate, front: land }, stairsDown: o.stairsDown,
      boss: o.boss ?? null, enemies: o.enemies, chests: o.chests, locked: o.locked,
    });
    // 잠긴 문 = 쇠창살(조사해도 열리지 않는 막힘 이벤트). 열쇠·레버는 조수가 add_event 로 붙인다.
    // 그림 고정(fixedGraphic) — 없으면 조사 때 대화 방향 맞추기가 창살을 플레이어 쪽으로 돌려 다른 칸(문짝 반쪽)이 그려졌다(fs-vqa-well D3).
    const bars = resolveGraphic({ textureKey: "tex_easyrpg_charset_object1", characterIndex: 5 } as never);
    o.locked.forEach((d, k) => upsertEventIntoMap(map, { id: `ev_${map.id}_locked${k + 1}`, name: "잠긴 문", x: d.x, y: d.y, trigger: { kind: "action" }, commands: [],
      pages: [{ id: `ev_${map.id}_locked${k + 1}_p1`, name: "잠긴 문", conditions: [], graphic: bars, animationType: "fixedGraphic", trigger: { kind: "action" }, priority: "same", overlapForbidden: true, movement: { type: "fixed", speed: 3, frequency: 3 }, commands: [{ kind: "text", body: "굳게 잠긴 쇠창살이다." }] }] } as unknown as GameEvent));
    if (old.length) carryEvents(draft, map, old, gate, land, notes);
    const entrance = args.entrance as { fromMapId?: string; x?: number; y?: number } | undefined;
    if (!old.some((e) => transfersOut(e, map.id)) && entrance?.fromMapId && draft.maps[entrance.fromMapId] && Number.isInteger(entrance.x) && Number.isInteger(entrance.y)) {
      const link = linkEntranceInDraft(draft, { fromMapId: entrance.fromMapId, x: entrance.x, y: entrance.y, toMapId: map.id });
      notes.push(`linked ${entrance.fromMapId} (${link.fromGate.x},${link.fromGate.y}) <-> this dungeon's entrance stairs both ways.`, ...link.notes);
    }
    if (draft.startMapId === map.id && isPassable(draft, map, land.x, land.y)) draft.startPos = { ...draft.startPos, x: land.x, y: land.y };
    return {
      summary: `laid dungeon floor ${map.id} (${o.W}x${o.H}, ${o.rooms.length} rooms, ${o.stamped.length} pieces) exactly as written`,
      warnings: notes,
      data: { mapId: map.id, floors: [map.id], width: o.W, height: o.H, entrance: land, entryStair: { x: gate.x, y: gate.y, front: land },
        rooms: o.rooms.map((r) => ({ id: r.id, kind: r.kind, purpose: r.purpose, x: r.x, y: r.y, w: r.w, h: r.h })),
        anchors: { boss: o.rooms.find((r) => r.purpose === "boss")?.id, antechamber: o.rooms.find((r) => r.purpose === "antechamber")?.id },
        boss: o.boss ?? null, enemies: o.enemies, chests: o.chests, stats: o.stats },
    };
  },
};

export const LAY_VILLAGE_LAYOUT_TOOL: ToolDefinition = {
  name: "lay_village_layout",
  description: "Lays a model-written village layout exactly on a code terrain (roads, plazas, stairs, buildings, fields, fences, forests, trees, props) on the beodeul chipset and checks walking rules. Used by the v2 assistant path.",
  mode: "write",
  parameters: { type: "object", properties: { layout: LAYOUT_ANY, terrain: { type: "object" }, name: { type: "string" }, mapId: { type: "string" }, id: { type: "string" } }, required: ["layout", "terrain"] },
  run(draft, args) {
    // terrain 은 코드 지형이어야 한다 — 빈 객체가 오면 배치 검사(checkBboxVillage)가 T.levels.slice 에서 TypeError 로 죽어
    // 부른 쪽이 고칠 수 없는 「실행 실패: Cannot read properties of undefined (reading 'slice')」 가 됐다(toolHostileArgs deepHoles). 읽을 수 있는 거절로 바꾼다.
    const terrain = args.terrain as { W?: unknown; H?: unknown; levels?: unknown; water?: unknown } | null | undefined;
    const cellList = (value: unknown): boolean => Array.isArray(value) || ArrayBuffer.isView(value);
    if (!terrain || typeof terrain !== "object" || !Number.isInteger(terrain.W) || !Number.isInteger(terrain.H) || (terrain.W as number) <= 0 || (terrain.H as number) <= 0
      || !cellList(terrain.levels) || !cellList(terrain.water)) {
      throw new ToolError("terrain must be the code terrain { W, H, levels, water }: integers W,H > 0, and levels/water as lists with one entry per cell (W*H).", { code: "invalid-args" });
    }
    let old: GameEvent[] = [];
    const res = layBboxVillageInDraft(draft, args.layout as BboxVillageLayout, args.terrain as never, { prepare: (W, H) => { const p = prepareMap(draft, args, W, H, "beodeul_city", "village"); old = p.old; return p; } });
    const data = res.data as { mapId: string; entrance: Pt | null; doors: unknown[]; stats: unknown };
    const map = draft.maps[data.mapId]!;
    map.locations = (map.locations ?? []).filter((l) => !(l.tags ?? []).includes(BBOX_DECL_TAG));
    const T = args.terrain as { W: number; H: number; levels: number[]; water: number[] };
    // 지형도 싣는다(한 칸 한 글자) — 배치 상자 그림·측정이 같은 땅을 다시 그린다.
    writeLayoutDecl(map, "village", { doors: data.doors, entrance: data.entrance, stats: data.stats, terrain: { W: T.W, H: T.H, levels: T.levels.join(""), water: T.water.join("") } });
    const notes = [...(res.warnings ?? [])];
    // 다시 깐 마을: 손으로 붙인 이벤트(사람·문)는 가까운 걷는 칸으로, 다른 맵에서 오는 문은 마을 입구로.
    if (old.length && data.entrance) carryEvents(draft, map, old, undefined, data.entrance, notes);
    return { ...res, warnings: notes };
  },
};

export const READ_VILLAGE_CANVAS_CATALOG_TOOL: ToolDefinition = {
  name: "read_village_canvas_catalog",
  description:
    "Returns the compact role-grouped outdoor catalog (surfaces, autotiles, tileGroups, repeating road/paving kits, buildings with door coordinates, trees, fences/hedges, and props) for any flat chipset so you can author a new outdoor map or batch-dress an existing map with lay_village_canvas.",
  mode: "read",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string", description: "optional target map id (uses its tilesetId)" },
      tilesetId: { type: "string", description: "optional chipset id (e.g. modern_city, joseon_baram, jp_city, farm_valley)" },
      tag: { type: "string", description: "optional tag filter (e.g. 'country:kr' for Korean modern_city kits)" },
      query: { type: "string", description: "optional search words to narrow kits" },
      maxPerGroup: { type: "integer", description: "max items per role section (10–80, default 36)" },
    },
  },
  run(project, args) {
    const mapId = typeof args.mapId === "string" && args.mapId.trim() ? args.mapId.trim() : "";
    const map = mapId ? project.maps[mapId] : undefined;
    if (mapId && !map) throw new ToolError(`map ${mapId} does not exist.`, { code: "map-not-found", mapId });
    const tilesetId = (typeof args.tilesetId === "string" && args.tilesetId.trim()) || map?.tilesetId || project.maps[project.startMapId]?.tilesetId || "joseon_baram";
    const ts = project.tilesets[tilesetId];
    if (!ts) throw new ToolError(`tileset "${tilesetId}" is not in this project.`, { code: "tileset-missing" });
    const catalog = villageCanvasCatalog(ts, {
      ...(typeof args.query === "string" && args.query.trim() ? { query: args.query.trim() } : {}),
      ...(typeof args.tag === "string" && args.tag.trim() ? { tag: args.tag.trim() } : {}),
      ...(typeof args.maxPerGroup === "number" ? { maxPerGroup: args.maxPerGroup } : {}),
    });
    return {
      summary: `${tilesetId} 야외 캔버스 카탈로그 (${catalog.length}자)`,
      data: { tilesetId, catalog },
    };
  },
};

export const LAY_VILLAGE_CANVAS_TOOL: ToolDefinition = {
  name: "lay_village_canvas",
  description:
    "Lays a model-authored outdoor canvas on ANY flat chipset (modern_city, joseon_baram, jp_city, farm_valley, snow_north, desert_east, etc.) in one atomic pass: paints surfaces (autotiles, tileGroups, kit:<id>, tile:<n>), repeats lines (fences, hedges, tree borders, 2-lane roads, street lamps), stamps wallRings/bridges/buildings/stamps, and checks overlaps, door reachability & ground density. Use canvas.mode:'replace' (default) for a fresh map or canvas.mode:'patch' with mapId to richly dress an existing map while preserving events & layout.",
  mode: "write",
  parameters: {
    type: "object",
    properties: {
      canvas: VILLAGE_CANVAS_SCHEMA,
      tilesetId: { type: "string", description: "chipset id (defaults to target map's tileset or joseon_baram)" },
      name: { type: "string" },
      mapId: { type: "string", description: "existing map id (required when canvas.mode is 'patch')" },
      id: { type: "string" },
    },
    required: ["canvas"],
  },
  run(draft, args) {
    const canvas = args.canvas as VillageCanvasLayout | null | undefined;
    const mode = canvas?.mode === "patch" ? "patch" : "replace";
    if (!canvas || typeof canvas !== "object") {
      throw new ToolError("canvas must be an object.", { code: "invalid-args" });
    }
    const hasForests = Array.isArray(canvas.forests) && canvas.forests.length > 0;
    if (mode === "replace" && !hasForests && !Array.isArray(canvas.plateaus) && (!Array.isArray(canvas.surfaces) || (!Array.isArray(canvas.buildings) && !Array.isArray(canvas.vignettes) && !Array.isArray(canvas.buildingRows)))) {
      throw new ToolError("replace mode canvas must include width, height, surfaces[] and buildings[] (or buildingRows[] / vignettes[] / plateaus[] / forests[]).", { code: "invalid-args" });
    }
    const existingMap = typeof args.mapId === "string" && args.mapId.trim() ? draft.maps[args.mapId.trim()] : undefined;
    if (mode === "patch" && !existingMap) {
      throw new ToolError("patch mode requires an existing mapId.", { code: "map-not-found" });
    }
    let old: GameEvent[] = [];
    const tilesetId = (typeof args.tilesetId === "string" && args.tilesetId.trim())
      || canvas.tilesetId?.trim()
      || existingMap?.tilesetId
      || "joseon_baram";
    const res = layVillageCanvasInDraft(draft, { ...canvas, ...(typeof args.name === "string" && args.name.trim() ? { name: args.name.trim() } : {}) }, {
      tilesetId,
      prepare: (W, H, tsId, m) => {
        if (m === "patch") {
          return { map: existingMap! };
        }
        const p = prepareMap(draft, args, W, H, tsId, "village");
        old = p.old;
        return p;
      },
    });
    const data = res.data as { mapId: string; tilesetId: string; mode: "replace" | "patch"; entrance: Pt | null; doors: unknown[]; buildings?: CanvasPlacedBuilding[]; stats: unknown };
    const map = draft.maps[data.mapId]!;
    if (mode === "replace") {
      map.locations = (map.locations ?? []).filter((l) => !(l.tags ?? []).some((t) => t === BBOX_DECL_TAG || t === "canvas-building" || t === COMPOSED_LAYOUT_TAG));
      writeLayoutDecl(map, "village", { canvas: true, tilesetId: data.tilesetId, doors: data.doors, entrance: data.entrance, stats: data.stats });
    }
    for (const b of data.buildings ?? []) {
      const note = b.door && b.front ? `문 (${b.door[0]},${b.door[1]}) · 접근칸 (${b.front[0]},${b.front[1]})` : `건물 (${b.kitId})`;
      addMapLocation(map, {
        name: b.name,
        x: b.x,
        y: b.y,
        w: b.w,
        h: b.h,
        note,
        tags: ["canvas-building", `${data.tilesetId}-building`, COMPOSED_LAYOUT_TAG, b.kitId],
      });
    }
    const notes = [...(res.warnings ?? [])];
    if (mode === "replace") {
      if (old.length && data.entrance) carryEvents(draft, map, old, undefined, data.entrance, notes);
      if (draft.startMapId === map.id && data.entrance && isPassable(draft, map, data.entrance.x, data.entrance.y)) {
        draft.startPos = { ...draft.startPos, x: data.entrance.x, y: data.entrance.y };
      }
    }
    return { ...res, warnings: notes };
  },
};

export const BBOX_PLACE_TOOLS: readonly ToolDefinition[] = [
  LAY_DUNGEON_LAYOUT_TOOL,
  LAY_VILLAGE_LAYOUT_TOOL,
  READ_VILLAGE_CANVAS_CATALOG_TOOL,
  LAY_VILLAGE_CANVAS_TOOL,
];
export { carryEvents as carryRelaidEvents };
