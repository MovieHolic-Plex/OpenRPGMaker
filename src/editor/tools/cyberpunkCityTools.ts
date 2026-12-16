// 사이버펑크 네온 시티 (cyberpunk_city v1) 야외 구성 도구 — compose_cyberpunk_city_map, link_cyberpunk_city_interior.
import { applyComposerPlacements } from "@/project/composerPlacements";
import { canMove, isPassable } from "@/project/collision";
import { isCyberpunkCityTileset } from "@/project/defaults/cyberpunkCity";
import { cropExtraLayers, setLayerTileAt } from "@/project/mapLayers";
import { addMapLocation, COMPOSED_LAYOUT_TAG } from "@/project/mapNamedLocations";
import { clearTileStack } from "@/project/mapOverlayTiles";
import { extractTreeNode, insertTreeNode } from "@/project/mapTree";
import type { GameEvent, GameMap, MapId, Project } from "@/project/types";
import {
  CYBERPUNK_DEFAULT_SIZE,
  CYBERPUNK_MIN_SIZE,
  CYBERPUNK_OUTDOOR_STYLES,
  CYBERPUNK_STYLE_KO,
  composeCyberpunkCity,
  cyberpunkPaletteFromTileset,
  type CyberpunkOutdoorStyle,
  type CyberpunkResult,
} from "@/project/cyberpunkCityComposer";
import { claimStartIfBlank } from "./composerStart";
import { requireMap } from "./mapHelpers";
import { resolveComposerSeed } from "./composerSeed";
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

function writeAndCheck(next: Project, target: GameMap, r: CyberpunkResult): string[] {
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

const STYLE_LINE = CYBERPUNK_OUTDOOR_STYLES.map((s) => `${s}=${CYBERPUNK_STYLE_KO[s]}(${CYBERPUNK_MIN_SIZE[s].w}×${CYBERPUNK_MIN_SIZE[s].h} 이상)`).join(" · ");

export const COMPOSE_CYBERPUNK_CITY_MAP_TOOL: ToolDefinition = {
  name: "compose_cyberpunk_city_map",
  mode: "write",
  domains: ["tile", "map"],
  fillsCurrentMapId: true,
  description: "사이버펑크 도시 칩셋(cyberpunk_city) 야외 맵 한 장을 통째로 짠다(결정론 구성기 — 씨앗마다 다른 배치). style: " + STYLE_LINE + ". "
    + "건물은 모두 남향이며 문 칸은 막힘이고 바로 아래 접근칸은 길·보도다 — 결과 data.buildings[].doors 를 link_cyberpunk_city_interior 에 준다.",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string", description: "대상 맵 id(생략하면 지금 보는 맵). 칩셋이 cyberpunk_city 여야 한다" },
      style: {
        type: "string",
        enum: [...CYBERPUNK_OUTDOOR_STYLES],
        description: "neon_avenue 네온 대로 번화가 | night_market 사이버 나이트마켓 | kowloon_alley 구룡 뒷골목 | megacorp_plaza 메가코프 플라자 | canal_docks 네온 운하 부두 | cyber_mall 네온 사이버몰",
      },
      seed: { type: "integer", minimum: 0, description: "배치 씨앗(생략 0)" },
      replace: { type: "boolean", description: "이미 칠한 맵을 지우고 다시 깐다" },
    },
    required: ["style"],
    additionalProperties: false,
  },
  invalidArgsExample: { style: "neon_avenue", seed: 1 },
  run(draft: Project, args): ToolExecResult {
    const mapId = typeof args.mapId === "string" && args.mapId.trim() ? args.mapId.trim() : "";
    if (!mapId) throw new ToolError("mapId 가 없고 지금 보는 맵도 없다 — cyberpunk_city 맵 id 를 준다", { code: "map-not-found" });
    const map = requireMap(draft, mapId);
    const tileset = draft.tilesets[map.tilesetId];
    if (!isCyberpunkCityTileset(tileset)) throw new ToolError(`맵 '${map.name}'(${mapId}) 의 칩셋 '${map.tilesetId}' 은 사이버펑크 도시(cyberpunk_city)가 아니다`, { code: "wrong-tileset", mapId });
    const style = (CYBERPUNK_OUTDOOR_STYLES as readonly string[]).includes(String(args.style)) ? (args.style as CyberpunkOutdoorStyle) : null;
    if (!style) throw new ToolError(`style 은 ${CYBERPUNK_OUTDOOR_STYLES.join("|")} 중 하나다`, { code: "invalid-args" });
    const untouched = isUntouched(map);
    if (!untouched && args.replace !== true) throw new ToolError("이미 칠한 맵이다 — 지우고 다시 깔려면 replace:true 를 준다(이벤트는 남는다)", { code: "map-not-blank", mapId });
    const min = CYBERPUNK_MIN_SIZE[style], def = CYBERPUNK_DEFAULT_SIZE[style];
    const small = map.width < min.w || map.height < min.h;
    if (small && !untouched) throw new ToolError(`맵이 작다(${map.width}×${map.height}) — ${style} 는 ${min.w}×${min.h} 이상이어야 한다`, { code: "map-too-small", mapId });
    const seed0 = resolveComposerSeed(draft, map, args.seed, style);
    const pal = cyberpunkPaletteFromTileset(tileset!);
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
    let r: CyberpunkResult | null = null, seed = seed0, lastErr = "";
    for (let attempt = 0; attempt < 4 && !r; attempt++, seed++) {
      let cand: CyberpunkResult;
      try { cand = composeCyberpunkCity({ width: target.width, height: target.height, style, seed }, pal); }
      catch (e) { lastErr = (e as Error).message; continue; }
      const errs = writeAndCheck(next, target, cand);
      if (errs.length) { lastErr = errs.slice(0, 4).join(" / "); continue; }
      r = cand;
    }
    if (!r) throw new ToolError(`사이버펑크 도시 야외 맵을 깔지 못했다 — ${lastErr}`, { code: "compose-failed", mapId });
    seed--;
    target.locations = (target.locations ?? []).filter((l) => !(l.tags ?? []).includes("cyberpunk-building"));
    for (const d of r.buildings) {
      const door = d.doors[0]!;
      addMapLocation(target, {
        name: `${d.name}`, x: d.rect.x, y: d.rect.y, w: d.rect.w, h: d.rect.h,
        note: `문 (${door.x},${door.y}) · 접근칸 (${d.access[0]!.x},${d.access[0]!.y}) — 실내를 build_hand_interior_room(tileset:cyberpunk_city) 으로 지어 link_cyberpunk_city_interior 로 잇는다`,
        tags: ["cyberpunk-building", COMPOSED_LAYOUT_TAG, d.kit],
      });
    }
    draft.maps[mapId] = target;
    const startClaim = claimStartIfBlank(draft, mapId, r.start);
    return {
      summary: `${CYBERPUNK_STYLE_KO[style]}을(를) ${target.width}×${target.height} 맵(${mapId})에 짰다(seed ${seed}) — 건물 ${r.buildings.length}채, 소품 ${r.props.length}개.${grew}` + startClaim.note,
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

export const LINK_CYBERPUNK_CITY_INTERIOR_TOOL: ToolDefinition = {
  name: "link_cyberpunk_city_interior",
  mode: "write",
  domains: ["tile", "map"],
  fillsCurrentMapId: true,
  description: "사이버펑크 도시(cyberpunk_city) 야외 건물의 문과 실내 맵을 왕복 이동으로 잇는다.",
  parameters: {
    type: "object",
    properties: {
      mapId: { type: "string", description: "사이버펑크 도시 야외 맵 id(생략하면 지금 보는 맵)" },
      door: { type: "object", properties: { x: { type: "integer", minimum: 0 }, y: { type: "integer", minimum: 0 } }, required: ["x", "y"], additionalProperties: false },
      width: { type: "integer", minimum: 1, maximum: 2 },
      interiorMapId: { type: "string", description: "실내 맵 id" },
      replace: { type: "boolean" },
    },
    required: ["door", "interiorMapId"],
    additionalProperties: false,
  },
  invalidArgsExample: { door: { x: 24, y: 10 }, interiorMapId: "map_ripperdoc" },
  run(draft: Project, args): ToolExecResult {
    const mapId = typeof args.mapId === "string" && args.mapId.trim() ? args.mapId.trim() : "";
    if (!mapId) throw new ToolError("mapId 가 없다", { code: "map-not-found" });
    const outer = requireMap(draft, mapId);
    if (!isCyberpunkCityTileset(draft.tilesets[outer.tilesetId])) throw new ToolError(`맵 ${mapId} 의 칩셋 ${outer.tilesetId} 는 cyberpunk_city 가 아니다`, { code: "tileset-family-mismatch", mapId });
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

    const inBase = `ev_cp_in_${inner.id}`;
    const isGeneratedEntranceFor = (e: GameEvent, targetInteriorId: string): boolean => {
      const base = `ev_cp_in_${targetInteriorId}`;
      const idMatch = e.id === base || (e.id.startsWith(`${base}_`) && /^\d+$/u.test(e.id.slice(base.length + 1)));
      if (!idMatch) return false;
      return (e.pages ?? []).some((pg) => (pg.commands ?? []).some((cmd) => cmd.kind === "transfer" && cmd.mapId === targetInteriorId));
    };
    const isGeneratedExitOnInner = (e: GameEvent): boolean =>
      e.id.startsWith("ev_cp_out_") && (e.pages ?? []).some((pg) => (pg.commands ?? []).some((cmd) => cmd.kind === "transfer"));

    const hasActiveTouchTransfer = (map: GameMap, c: Cell): boolean =>
      (map.events ?? []).some((e) => {
        if (e.x !== c.x || e.y !== c.y) return false;
        if (args.replace === true && (isGeneratedEntranceFor(e, inner.id) || (map.id === inner.id && isGeneratedExitOnInner(e)))) return false;
        if (e.trigger?.kind === "playerTouch" && (e.commands ?? []).some((cmd) => cmd.kind === "transfer")) return true;
        return (e.pages ?? []).some((pg) => pg.trigger?.kind === "playerTouch" && (pg.commands ?? []).some((cmd) => cmd.kind === "transfer"));
      });

    const enterTo = ex.cells.map((c) => ({ x: c.x, y: c.y - 1 })).find((c, i) =>
      walkable(draft, inner, c.x, c.y)
      && canMove(draft, inner, c.x, c.y, ex.cells[i]!.x, ex.cells[i]!.y)
      && !hasActiveTouchTransfer(inner, c));
    if (!enterTo) throw new ToolError(`실내 출입구 바로 위 칸이 막혀 있다`, { code: "interior-entry-blocked", mapId: inner.id });

    const accessKeys = new Set(access.map((c) => `${c.x},${c.y}`));
    let safeLeave: Cell | undefined;
    for (const a of access) {
      for (const cand of [{ x: a.x, y: a.y + 1 }, { x: a.x - 1, y: a.y }, { x: a.x + 1, y: a.y }]) {
        if (accessKeys.has(`${cand.x},${cand.y}`)) continue;
        if (walkable(draft, outer, cand.x, cand.y) && canMove(draft, outer, a.x, a.y, cand.x, cand.y) && !hasActiveTouchTransfer(outer, cand)) {
          safeLeave = cand;
          break;
        }
      }
      if (safeLeave) break;
    }
    if (!safeLeave) {
      throw new ToolError(`문 접근칸 옆에 재진입(playerTouch) 없는 도착 칸이 없다`, { code: "transfer-retrigger", mapId });
    }

    if (args.replace !== true) {
      for (const m of Object.values(draft.maps)) {
        if (m.id !== outer.id && (m.events ?? []).some((e) => isGeneratedEntranceFor(e, inner.id))) {
          throw new ToolError(`실내 '${inner.name}' 이 이미 다른 야외 맵 '${m.name}' 에 연결되어 있다 (replace:true 로 교체)`, { code: "already-linked", mapId: m.id });
        }
      }
      for (const c of access) if (eventAt(outer, c)) throw new ToolError(`문 앞 (${c.x},${c.y}) 에 이미 이벤트가 있다`, { code: "event-collision", mapId });
      for (const c of ex.cells) if (eventAt(inner, c)) throw new ToolError(`실내 출구 (${c.x},${c.y}) 에 이미 이벤트가 있다`, { code: "event-collision", mapId: inner.id });
    } else {
      for (const m of Object.values(draft.maps)) {
        if (m.events?.some((e) => isGeneratedEntranceFor(e, inner.id))) {
          m.events = m.events.filter((e) => !isGeneratedEntranceFor(e, inner.id));
        }
      }
      inner.events = (inner.events ?? []).filter((e) => !isGeneratedExitOnInner(e));
    }
    outer.events = (outer.events ?? []).filter((e) => !access.some((c) => c.x === e.x && c.y === e.y));
    inner.events = (inner.events ?? []).filter((e) => !ex.cells.some((c) => c.x === e.x && c.y === e.y));
    for (const c of access) outer.events.push(gateEvent(uniqueEventId(draft, inBase), `${inner.name} 입구`, c, { mapId: inner.id, x: enterTo.x, y: enterTo.y, direction: "up" }));
    for (const c of ex.cells) inner.events.push(gateEvent(uniqueEventId(draft, `ev_cp_out_${outer.id}`), `${outer.name} 출구`, c, { mapId: outer.id, x: safeLeave.x, y: safeLeave.y, direction: "down" }));
    inner.climate = { mode: "indoor" };
    const node = extractTreeNode(draft.mapTree, inner.id as MapId);
    if (node && !insertTreeNode(draft.mapTree, node, outer.id as MapId)) insertTreeNode(draft.mapTree, node, "");
    return {
      summary: `'${outer.name}' 문 앞 (${access.map((c) => `${c.x},${c.y}`).join("·")}) ↔ 실내 '${inner.name}' 출구 (${ex.cells.map((c) => `${c.x},${c.y}`).join("·")}) 왕복 이동을 걸었다.`,
      data: { mapId: outer.id, interiorMapId: inner.id, access, enterTo, exitCells: ex.cells, leaveTo: safeLeave },
    };
  },
};

export const CYBERPUNK_CITY_TOOLS: readonly ToolDefinition[] = [COMPOSE_CYBERPUNK_CITY_MAP_TOOL, LINK_CYBERPUNK_CITY_INTERIOR_TOOL];
