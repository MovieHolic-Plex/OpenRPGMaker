// 무림 강호 · 중원 협객 (murim_wuxia) 야외 구성 도구 — compose_murim_wuxia_map, link_murim_wuxia_interior.
import { isMurimTilesetDef } from "@/ai/murimWuxiaPolicy";
import { applyComposerPlacements } from "@/project/composerPlacements";
import { canMove, isPassable } from "@/project/collision";
import { cropExtraLayers, setLayerTileAt } from "@/project/mapLayers";
import { clearTileStack } from "@/project/mapOverlayTiles";
import { addMapLocation, COMPOSED_LAYOUT_TAG } from "@/project/mapNamedLocations";
import { extractTreeNode, insertTreeNode } from "@/project/mapTree";
import {
  MURIM_DEFAULT_SIZE,
  MURIM_MIN_SIZE,
  MURIM_STYLES,
  MURIM_STYLE_KO,
  composeMurimWuxia,
  murimPaletteFromTileset,
  type MurimResult,
  type MurimStyle,
} from "@/project/murimWuxiaComposer";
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

function writeAndCheck(next: Project, target: GameMap, r: MurimResult): string[] {
  for (let i = 0; i < target.lowerTiles.length; i++) {
    setLayerTileAt(target, 2, i, -1);
    setLayerTileAt(target, 3, i, -1);
    setLayerTileAt(target, 4, i, -1);
    clearTileStack(target, "upper", i);
    clearTileStack(target, "lower", i);
  }
  target.lowerTiles = [...r.lower];
  target.upperTiles = [...r.upper];
  applyComposerPlacements(target, next.tilesets[target.tilesetId], r.placements);
  const errs: string[] = [];
  const W = target.width;
  if (!walkable(next, target, r.start.x, r.start.y)) errs.push(`시작 칸 (${r.start.x},${r.start.y}) 이 막혔다`);
  const seen = walkable(next, target, r.start.x, r.start.y) ? reachable(next, target, r.start) : new Set<number>();
  for (const d of r.buildings) {
    for (const c of d.doors) if (walkable(next, target, c.x, c.y)) errs.push(`${d.name} 문 칸 (${c.x},${c.y}) 이 열려 있다`);
    for (const c of d.access) {
      if (!walkable(next, target, c.x, c.y)) errs.push(`${d.name} 접근칸 (${c.x},${c.y}) 이 막혔다`);
      else if (!seen.has(c.y * W + c.x)) errs.push(`${d.name} 접근칸 (${c.x},${c.y}) 에 시작 칸에서 닿지 못한다`);
    }
  }
  return errs;
}

const STYLE_LINE = MURIM_STYLES.map((s) => `${s}=${MURIM_STYLE_KO[s]}(${MURIM_MIN_SIZE[s].w}×${MURIM_MIN_SIZE[s].h} 이상)`).join(" · ");

export const COMPOSE_MURIM_WUXIA_MAP_TOOL: ToolDefinition = {
  name: "compose_murim_wuxia_map",
  mode: "write",
  domains: ["tile", "map"],
  fillsCurrentMapId: true,
  description: "무림 강호 칩셋(murim_wuxia) 야외 맵 한 장을 통째로 짠다(결정론 구성기 — 씨앗마다 다른 배치). style: " + STYLE_LINE + ". "
    + "건물은 모두 남향이며 문 칸은 막힘이고 바로 아래 접근칸은 길이다 — 결과 data.buildings[].doors 를 link_murim_wuxia_interior 에 준다. "
    + "시작 칸에서 모든 접근칸에 닿는지 엔진 통행으로 확인하고, 안 되면 맵을 바꾸지 않는다.",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string", description: "대상 맵 id(생략하면 지금 보는 맵). 칩셋이 murim_wuxia 여야 한다" },
      style: { type: "string", enum: [...MURIM_STYLES], description: "sect_mountain 명문정파 본산 | jianghu_town 강호 객잔 거리 | bamboo_hermitage 죽림 은거지 | martial_dojo 무관·비무대 | scholar_quarter 강남 사합원 | demon_sanctum 마교 총단" },
      seed: { type: "integer", minimum: 0, description: "배치 씨앗(생략 0). 바꾸면 다른 배치" },
      replace: { type: "boolean", description: "이미 칠한 맵을 지우고 다시 깐다" },
    },
    required: ["style"],
    additionalProperties: false,
  },
  invalidArgsExample: { style: "sect_mountain", seed: 2 },
  run(draft: Project, args): ToolExecResult {
    const mapId = typeof args.mapId === "string" && args.mapId.trim() ? args.mapId.trim() : "";
    if (!mapId) throw new ToolError("mapId 가 없고 지금 보는 맵도 없다 — murim_wuxia 맵 id 를 준다", { code: "map-not-found" });
    const map = requireMap(draft, mapId);
    const tileset = draft.tilesets[map.tilesetId];
    if (!isMurimTilesetDef(tileset)) throw new ToolError(`맵 '${map.name}'(${mapId}) 의 칩셋 '${map.tilesetId}' 은 무림 강호(murim_wuxia)가 아니다 — create_map({tilesetId:"murim_wuxia"}) 로 새 맵을 만든다`, { code: "wrong-tileset", mapId });
    const style = (MURIM_STYLES as readonly string[]).includes(String(args.style)) ? (args.style as MurimStyle) : null;
    if (!style) throw new ToolError(`style 은 ${MURIM_STYLES.join("|")} 중 하나다`, { code: "invalid-args" });
    const untouched = isUntouched(map);
    if (!untouched && args.replace !== true) throw new ToolError("이미 칠한 맵이다 — 지우고 다시 깔려면 replace:true 를 준다(이벤트는 남는다)", { code: "map-not-blank", mapId });
    const min = MURIM_MIN_SIZE[style], def = MURIM_DEFAULT_SIZE[style];
    const small = map.width < min.w || map.height < min.h;
    if (small && !untouched) throw new ToolError(`맵이 작다(${map.width}×${map.height}) — ${style} 는 ${min.w}×${min.h} 이상이어야 한다. resize_map 한 뒤 부른다`, { code: "map-too-small", mapId });
    const seed0 = typeof args.seed === "number" && Number.isInteger(args.seed) && args.seed >= 0 ? args.seed : 0;
    const pal = murimPaletteFromTileset(tileset!);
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
    let r: MurimResult | null = null, seed = seed0, lastErr = "";
    for (let attempt = 0; attempt < 4 && !r; attempt++, seed++) {
      let cand: MurimResult;
      try { cand = composeMurimWuxia({ width: target.width, height: target.height, style, seed }, pal); }
      catch (e) { lastErr = (e as Error).message; continue; }
      const errs = writeAndCheck(next, target, cand);
      if (errs.length) { lastErr = errs.slice(0, 4).join(" / "); continue; }
      r = cand;
    }
    if (!r) throw new ToolError(`무림 강호 맵을 깔지 못했다 — ${lastErr}. seed 를 바꾸거나 맵을 키워 다시 부른다`, { code: "compose-failed", mapId });
    seed--;
    target.locations = (target.locations ?? []).filter((l) => !(l.tags ?? []).includes("murim-building"));
    for (const d of r.buildings) {
      const door = d.doors[0]!;
      addMapLocation(target, {
        name: `${d.name}`, x: d.rect.x, y: d.rect.y, w: d.rect.w, h: d.rect.h,
        note: `문 (${door.x},${door.y}) · 접근칸 (${d.access[0]!.x},${d.access[0]!.y}) — 실내를 build_hand_interior_room(tileset:murim_wuxia) 으로 지어 link_murim_wuxia_interior 로 잇는다`,
        tags: ["murim-building", COMPOSED_LAYOUT_TAG, d.kit],
      });
    }
    draft.maps[mapId] = target;
    const startClaim = claimStartIfBlank(draft, mapId, r.start);
    return {
      summary: `${MURIM_STYLE_KO[style]}을(를) ${target.width}×${target.height} 맵(${mapId})에 짰다(seed ${seed}) — 건물 ${r.buildings.length}채, 소품 ${r.props.length}개, 시작 칸 (${r.start.x},${r.start.y}) 에서 모든 문 접근칸에 닿음.${grew}` + startClaim.note,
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

export const LINK_MURIM_WUXIA_INTERIOR_TOOL: ToolDefinition = {
  name: "link_murim_wuxia_interior",
  mode: "write",
  domains: ["tile", "map"],
  fillsCurrentMapId: true,
  description: "무림 강호(murim_wuxia) 야외 건물의 문과 실내 맵(build_hand_interior_room, tileset:murim_wuxia)을 왕복 이동으로 잇는다.",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string", description: "무림 강호 야외 맵 id(생략하면 지금 보는 맵)" },
      door: { type: "object", properties: { x: { type: "integer", minimum: 0 }, y: { type: "integer", minimum: 0 } }, required: ["x", "y"], additionalProperties: false },
      width: { type: "integer", minimum: 1, maximum: 2 },
      interiorMapId: { type: "string", description: "실내 맵 id" },
      replace: { type: "boolean" },
    },
    required: ["door", "interiorMapId"],
    additionalProperties: false,
  },
  invalidArgsExample: { door: { x: 20, y: 10 }, interiorMapId: "map_inn" },
  run(draft: Project, args): ToolExecResult {
    const mapId = typeof args.mapId === "string" && args.mapId.trim() ? args.mapId.trim() : "";
    if (!mapId) throw new ToolError("mapId 가 없다", { code: "map-not-found" });
    const outer = requireMap(draft, mapId);
    if (!isMurimTilesetDef(draft.tilesets[outer.tilesetId])) throw new ToolError(`맵 ${mapId} 의 칩셋 ${outer.tilesetId} 는 murim_wuxia 가 아니다`, { code: "tileset-family-mismatch", mapId });
    const inner = requireMap(draft, String(args.interiorMapId));
    if (inner.id === outer.id) throw new ToolError("야외 맵과 실내 맵이 같다", { code: "same-map", mapId });
    const d0 = args.door as Cell;
    const w = args.width === 2 ? 2 : 1;
    const given = Array.from({ length: w }, (_, i) => ({ x: d0.x + i, y: d0.y }));
    const givenBlocked = given.every((c) => inside(outer, c) && !isPassable(draft, outer, c.x, c.y));
    const access = givenBlocked ? given.map((c) => ({ x: c.x, y: c.y + 1 })) : given;
    for (const c of access) {
      if (!walkable(draft, outer, c.x, c.y)) throw new ToolError(`문 접근칸 (${c.x},${c.y}) 이 걸을 수 있는 칸이 아니다`, { code: "door-access-blocked", mapId });
      if (!givenBlocked) {
        const above = { x: c.x, y: c.y - 1 };
        if (!inside(outer, above) || isPassable(draft, outer, above.x, above.y)) throw new ToolError(`(${c.x},${c.y}) 는 건물 문 칸도 접근칸도 아니다`, { code: "not-a-door", mapId });
      }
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
    for (const c of access) outer.events.push(gateEvent(uniqueEventId(draft, `ev_mu_in_${inner.id}`), `${inner.name} 입구`, c, { mapId: inner.id, x: enterTo.x, y: enterTo.y, direction: "up" }));
    for (const c of ex.cells) inner.events.push(gateEvent(uniqueEventId(draft, `ev_mu_out_${outer.id}`), `${outer.name} 출구`, c, { mapId: outer.id, x: safeLeave.x, y: safeLeave.y, direction: "down" }));
    inner.climate = { mode: "indoor" };
    const node = extractTreeNode(draft.mapTree, inner.id as MapId);
    if (node && !insertTreeNode(draft.mapTree, node, outer.id as MapId)) insertTreeNode(draft.mapTree, node, "");
    return {
      summary: `'${outer.name}' 문 앞 (${access.map((c) => `${c.x},${c.y}`).join("·")}) ↔ 실내 '${inner.name}' 출구 (${ex.cells.map((c) => `${c.x},${c.y}`).join("·")}) 왕복 이동을 걸었다.`,
      data: { mapId: outer.id, interiorMapId: inner.id, access, enterTo, exitCells: ex.cells, leaveTo: safeLeave },
    };
  },
};

export const MURIM_WUXIA_TOOLS: readonly ToolDefinition[] = [COMPOSE_MURIM_WUXIA_MAP_TOOL, LINK_MURIM_WUXIA_INTERIOR_TOOL];
