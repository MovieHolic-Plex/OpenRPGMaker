// K-오컬트 퇴마 & 도심 격리 (occult_zombie) 구성 도구 — compose_occult_zombie_map, link_occult_zombie_interior.
import { isOccultZombieTilesetDef } from "@/ai/occultZombiePolicy";
import { canMove, isPassable } from "@/project/collision";
import { cropExtraLayers, setLayerTileAt } from "@/project/mapLayers";
import { clearTileStack } from "@/project/mapOverlayTiles";
import { addMapLocation, COMPOSED_LAYOUT_TAG } from "@/project/mapNamedLocations";
import { extractTreeNode, insertTreeNode } from "@/project/mapTree";
import {
  OCCULT_ZOMBIE_DEFAULT_SIZE,
  OCCULT_ZOMBIE_MIN_SIZE,
  OCCULT_ZOMBIE_STYLES,
  OCCULT_ZOMBIE_STYLE_KO,
  composeOccultZombie,
  occultZombiePaletteFromTileset,
  type OccultZombieResult,
  type OccultZombieStyle,
} from "@/project/occultZombieComposer";
import type { GameEvent, GameMap, MapId, Project } from "@/project/types";
import { claimStartIfBlank } from "./composerStart";
import { requireMap } from "./mapHelpers";
import { ToolError, type ToolDefinition, type ToolExecResult } from "./types";

type Cell = { readonly x: number; readonly y: number };

const inside = (map: GameMap, c: Cell): boolean => c.x >= 0 && c.y >= 0 && c.x < map.width && c.y < map.height;
const eventAt = (map: GameMap, c: Cell): GameEvent | undefined => (map.events ?? []).find((e) => e.x === c.x && e.y === c.y);
const allEmpty = (arr: readonly number[] | undefined): boolean => !arr || arr.every((t) => t === -1);
const isUntouched = (map: GameMap): boolean =>
  map.lowerTiles.every((t) => t === map.lowerTiles[0])
  && allEmpty(map.upperTiles)
  && allEmpty(map.lowerOverlayTiles)
  && allEmpty(map.upperOverlayTiles)
  && Object.keys(map.lowerTileStacks ?? {}).length === 0
  && Object.keys(map.upperTileStacks ?? {}).length === 0;

function walkable(project: Project, map: GameMap, x: number, y: number): boolean {
  return inside(map, { x, y }) && isPassable(project, map, x, y);
}

function reachable(project: Project, map: GameMap, from: Cell): Set<number> {
  const seen = new Set<number>([from.y * map.width + from.x]);
  const q: Cell[] = [from];
  while (q.length) {
    const c = q.pop()!;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const n = { x: c.x + dx, y: c.y + dy }, k = n.y * map.width + n.x;
      if (!inside(map, n) || seen.has(k) || !canMove(project, map, c.x, c.y, n.x, n.y)) continue;
      seen.add(k);
      q.push(n);
    }
  }
  return seen;
}

function writeAndCheck(next: Project, target: GameMap, r: OccultZombieResult): string[] {
  for (let i = 0; i < target.lowerTiles.length; i++) {
    setLayerTileAt(target, 2, i, -1);
    setLayerTileAt(target, 3, i, -1);
    setLayerTileAt(target, 4, i, -1);
    clearTileStack(target, "upper", i);
    clearTileStack(target, "lower", i);
  }
  target.lowerTiles = [...r.lower];
  target.upperTiles = [...r.upper];
  const errs: string[] = [];
  const W = target.width;
  if (!walkable(next, target, r.start.x, r.start.y)) errs.push(`시작 칸 (${r.start.x},${r.start.y}) 이 막혔다`);
  const seen = walkable(next, target, r.start.x, r.start.y) ? reachable(next, target, r.start) : new Set<number>();
  for (const d of r.buildings) {
    for (const c of d.access) {
      if (!walkable(next, target, c.x, c.y)) errs.push(`${d.name} 접근칸 (${c.x},${c.y}) 이 막혔다`);
      else if (!seen.has(c.y * W + c.x)) errs.push(`${d.name} 접근칸 (${c.x},${c.y}) 에 시작 칸에서 닿지 못한다`);
    }
  }
  return errs;
}

const STYLE_LINE = OCCULT_ZOMBIE_STYLES.map((s) => `${s}=${OCCULT_ZOMBIE_STYLE_KO[s]}(${OCCULT_ZOMBIE_MIN_SIZE[s].w}×${OCCULT_ZOMBIE_MIN_SIZE[s].h} 이상)`).join(" · ");

export const COMPOSE_OCCULT_ZOMBIE_MAP_TOOL: ToolDefinition = {
  name: "compose_occult_zombie_map",
  mode: "write",
  domains: ["tile", "map"],
  fillsCurrentMapId: true,
  description: "K-오컬트 퇴마 & 도심 격리 칩셋(occult_zombie) 맵 한 장을 통째로 짠다(결정론 구성기 — 씨앗마다 다른 배치). style: " + STYLE_LINE + ". "
    + "결과 data.buildings[].doors 를 link_occult_zombie_interior 에 준다.",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string", description: "대상 맵 id(생략하면 지금 보는 맵). 칩셋이 occult_zombie 여야 한다" },
      style: { type: "string", enum: [...OCCULT_ZOMBIE_STYLES], description: "quarantine_district 한국 도심 감염 격리구역 | shaman_cursed_village 산속 무당 신당·당산나무 굿판 마을 | hospital_shrine_interior 폐병원·신당 복합 실내" },
      seed: { type: "integer", minimum: 0, description: "배치 씨앗(생략 1)" },
      replace: { type: "boolean", description: "이미 칠한 맵을 지우고 다시 깐다" },
    },
    required: ["style"],
    additionalProperties: false,
  },
  invalidArgsExample: { style: "quarantine_district", seed: 1 },
  run(draft: Project, args): ToolExecResult {
    const mapId = typeof args.mapId === "string" && args.mapId.trim() ? args.mapId.trim() : "";
    if (!mapId) throw new ToolError("mapId 가 없고 지금 보는 맵도 없다 — occult_zombie 맵 id 를 준다", { code: "map-not-found" });
    const map = requireMap(draft, mapId);
    const tileset = draft.tilesets[map.tilesetId];
    if (!isOccultZombieTilesetDef(tileset)) throw new ToolError(`맵 '${map.name}'(${mapId}) 의 칩셋 '${map.tilesetId}' 은 K-오컬트·좀비(occult_zombie)가 아니다 — create_map({tilesetId:"occult_zombie"}) 로 새 맵을 만든다`, { code: "wrong-tileset", mapId });
    const style = (OCCULT_ZOMBIE_STYLES as readonly string[]).includes(String(args.style)) ? (args.style as OccultZombieStyle) : null;
    if (!style) throw new ToolError(`style 은 ${OCCULT_ZOMBIE_STYLES.join("|")} 중 하나다`, { code: "invalid-args" });
    const untouched = isUntouched(map);
    if (!untouched && args.replace !== true) throw new ToolError("이미 칠한 맵이다 — 지우고 다시 깔려면 replace:true 를 준다(이벤트는 남는다)", { code: "map-not-blank", mapId });
    const min = OCCULT_ZOMBIE_MIN_SIZE[style], def = OCCULT_ZOMBIE_DEFAULT_SIZE[style];
    const small = map.width < min.w || map.height < min.h;
    if (small && !untouched) throw new ToolError(`맵이 작다(${map.width}×${map.height}) — ${style} 는 ${min.w}×${min.h} 이상이어야 한다. resize_map 한 뒤 부른다`, { code: "map-too-small", mapId });
    const seed0 = typeof args.seed === "number" && Number.isInteger(args.seed) && args.seed >= 0 ? args.seed : 1;
    const pal = occultZombiePaletteFromTileset(tileset!);
    const next = structuredClone(draft);
    const target = next.maps[mapId]!;
    let grew = "";
    if (small) {
      const W = Math.max(map.width, def.w), H = Math.max(map.height, def.h);
      cropExtraLayers(target, map.width, map.height, 0, 0, W, H);
      delete target.lowerTileStacks;
      delete target.upperTileStacks;
      target.width = W;
      target.height = H;
      target.lowerTiles = new Array<number>(W * H).fill(map.lowerTiles[0] ?? 0);
      target.upperTiles = new Array<number>(W * H).fill(-1);
      grew = ` 빈 맵이 작아서 ${map.width}×${map.height} → ${W}×${H} 로 키웠다.`;
    }
    let r: OccultZombieResult | null = null, seed = seed0, lastErr = "";
    for (let attempt = 0; attempt < 4 && !r; attempt++, seed++) {
      let cand: OccultZombieResult;
      try { cand = composeOccultZombie(pal, { width: target.width, height: target.height, style, seed }); }
      catch (e) { lastErr = (e as Error).message; continue; }
      const errs = writeAndCheck(next, target, cand);
      if (errs.length) { lastErr = errs.slice(0, 4).join(" / "); continue; }
      r = cand;
    }
    if (!r) throw new ToolError(`K-오컬트·좀비 맵을 깔지 못했다 — ${lastErr}. seed 를 바꾸거나 맵을 키워 다시 부른다`, { code: "compose-failed", mapId });
    seed--;
    target.locations = (target.locations ?? []).filter((l) => !(l.tags ?? []).includes("occult-zombie-building"));
    for (const d of r.buildings) {
      const door = d.doors[0];
      const acc = d.access[0];
      if (!door || !acc) continue;
      addMapLocation(target, {
        name: `${d.name}`, x: d.rect.x, y: d.rect.y, w: d.rect.w, h: d.rect.h,
        note: `문 (${door.x},${door.y}) · 접근칸 (${acc.x},${acc.y}) — 실내를 build_hand_interior_room(tileset:occult_zombie) 으로 지어 link_occult_zombie_interior 로 잇는다`,
        tags: ["occult-zombie-building", COMPOSED_LAYOUT_TAG, d.kit],
      });
    }
    draft.maps[mapId] = target;
    const startClaim = claimStartIfBlank(draft, mapId, r.start);
    return {
      summary: `${OCCULT_ZOMBIE_STYLE_KO[style]}을(를) ${target.width}×${target.height} 맵(${mapId})에 짰다(seed ${seed}) — 건물 ${r.buildings.length}채, 기물 ${r.props.length}개.${grew}` + startClaim.note,
      data: {
        mapId, style, seed, width: target.width, height: target.height, start: r.start, startClaimed: startClaim.claimed,
        buildings: r.buildings.map((d) => ({ name: d.name, kit: d.kit, rect: d.rect, doors: d.doors, access: d.access })),
        props: r.props.length,
      },
    };
  },
};

function gateEvent(id: string, name: string, at: Cell, to: { mapId: string; x: number; y: number; direction?: "up" | "down" | "left" | "right" }): GameEvent {
  return {
    id, x: at.x, y: at.y, name, trigger: { kind: "playerTouch" }, commands: [],
    pages: [{
      id: `${id}_page`, name, conditions: [], graphic: { transparent: true }, trigger: { kind: "playerTouch" },
      priority: "below", overlapForbidden: false, movement: { type: "fixed", speed: 3, frequency: 3 },
      commands: [{ kind: "transfer", mapId: to.mapId as MapId, x: to.x, y: to.y, ...(to.direction ? { direction: to.direction } : {}), fade: "black" }],
    }],
  } as GameEvent;
}

function uniqueEventId(project: Project, base: string): string {
  const used = new Set(Object.values(project.maps).flatMap((m) => (m.events ?? []).map((e) => e.id)));
  let id = base, n = 2;
  while (used.has(id)) id = `${base}_${n++}`;
  return id;
}

function interiorExit(project: Project, map: GameMap): { runs: number; cells: Cell[] } {
  const y = map.height - 1;
  const cells: Cell[] = [];
  let runs = 0, prev = false;
  for (let x = 0; x < map.width; x++) {
    const ok = isPassable(project, map, x, y);
    if (ok) { cells.push({ x, y }); if (!prev) runs++; }
    prev = ok;
  }
  return { runs, cells };
}

export const LINK_OCCULT_ZOMBIE_INTERIOR_TOOL: ToolDefinition = {
  name: "link_occult_zombie_interior",
  mode: "write",
  domains: ["tile", "map"],
  fillsCurrentMapId: true,
  description: "K-오컬트·좀비(occult_zombie) 야외 건물의 문과 실내 맵(build_hand_interior_room, tileset:occult_zombie)을 왕복 이동으로 잇는다.",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string", description: "K-오컬트·좀비 야외 맵 id(생략하면 지금 보는 맵)" },
      door: { type: "object", properties: { x: { type: "integer", minimum: 0 }, y: { type: "integer", minimum: 0 } }, required: ["x", "y"], additionalProperties: false },
      width: { type: "integer", minimum: 1, maximum: 2 },
      interiorMapId: { type: "string", description: "실내 맵 id" },
      replace: { type: "boolean" },
    },
    required: ["door", "interiorMapId"],
    additionalProperties: false,
  },
  invalidArgsExample: { door: { x: 20, y: 10 }, interiorMapId: "map_hospital_ward" },
  run(draft: Project, args): ToolExecResult {
    const mapId = typeof args.mapId === "string" && args.mapId.trim() ? args.mapId.trim() : "";
    if (!mapId) throw new ToolError("mapId 가 없다", { code: "map-not-found" });
    const outer = requireMap(draft, mapId);
    if (!isOccultZombieTilesetDef(draft.tilesets[outer.tilesetId])) throw new ToolError(`맵 ${mapId} 의 칩셋 ${outer.tilesetId} 는 occult_zombie 가 아니다`, { code: "tileset-family-mismatch", mapId });
    const inner = requireMap(draft, String(args.interiorMapId));
    if (inner.id === outer.id) throw new ToolError("야외 맵과 실내 맵이 같다", { code: "same-map", mapId });
    const d0 = args.door as Cell;
    const w = args.width === 2 ? 2 : 1;
    const given = Array.from({ length: w }, (_, i) => ({ x: d0.x + i, y: d0.y }));
    const givenBlocked = given.every((c) => inside(outer, c) && !isPassable(draft, outer, c.x, c.y));
    const access = givenBlocked ? given.map((c) => ({ x: c.x, y: c.y + 1 })) : given;
    for (const c of access) {
      if (!walkable(draft, outer, c.x, c.y)) throw new ToolError(`문 접근칸 (${c.x},${c.y}) 이 걸을 수 있는 칸이 아니다`, { code: "door-access-blocked", mapId });
    }
    const ex = interiorExit(draft, inner);
    if (ex.runs !== 1 || ex.cells.length < 1 || ex.cells.length > 4) throw new ToolError(`실내 맵 '${inner.name}' 맨 아래 줄 출입구 틈이 한 군데(1~4칸)가 아니다`, { code: "bad-interior-exit", mapId: inner.id });
    const enterTo = ex.cells.map((c) => ({ x: c.x, y: c.y - 1 })).find((c) => walkable(draft, inner, c.x, c.y));
    if (!enterTo) throw new ToolError(`실내 출입구 바로 위 칸이 막혀 있다`, { code: "interior-entry-blocked", mapId: inner.id });
    const leaveTo: Cell = { x: access[0]!.x, y: access[0]!.y + 1 };
    const safeLeave = walkable(draft, outer, leaveTo.x, leaveTo.y) ? leaveTo : access[0]!;
    if (args.replace !== true) {
      for (const c of access) if (eventAt(outer, c)) throw new ToolError(`문 앞 (${c.x},${c.y}) 에 이미 이벤트가 있다`, { code: "event-collision", mapId });
      for (const c of ex.cells) if (eventAt(inner, c)) throw new ToolError(`실내 출구 (${c.x},${c.y}) 에 이미 이벤트가 있다`, { code: "event-collision", mapId: inner.id });
    }
    outer.events = (outer.events ?? []).filter((e) => !access.some((c) => c.x === e.x && c.y === e.y));
    inner.events = (inner.events ?? []).filter((e) => !ex.cells.some((c) => c.x === e.x && c.y === e.y));
    for (const c of access) outer.events.push(gateEvent(uniqueEventId(draft, `ev_oz_in_${inner.id}`), `${inner.name} 입구`, c, { mapId: inner.id, x: enterTo.x, y: enterTo.y, direction: "up" }));
    for (const c of ex.cells) inner.events.push(gateEvent(uniqueEventId(draft, `ev_oz_out_${outer.id}`), `${outer.name} 출구`, c, { mapId: outer.id, x: safeLeave.x, y: safeLeave.y, direction: "down" }));
    inner.climate = { mode: "indoor" };
    const node = extractTreeNode(draft.mapTree, inner.id as MapId);
    if (node && !insertTreeNode(draft.mapTree, node, outer.id as MapId)) insertTreeNode(draft.mapTree, node, "");
    return {
      summary: `'${outer.name}' 문 앞 (${access.map((c) => `${c.x},${c.y}`).join("·")}) ↔ 실내 '${inner.name}' 출구 (${ex.cells.map((c) => `${c.x},${c.y}`).join("·")}) 왕복 이동을 걸었다.`,
      data: { mapId: outer.id, interiorMapId: inner.id, access, enterTo, exitCells: ex.cells, leaveTo: safeLeave },
    };
  },
};

export const OCCULT_ZOMBIE_TOOLS: readonly ToolDefinition[] = [COMPOSE_OCCULT_ZOMBIE_MAP_TOOL, LINK_OCCULT_ZOMBIE_INTERIOR_TOOL];
