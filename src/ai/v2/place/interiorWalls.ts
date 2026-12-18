// 실내 칸 배치의 벽 우선 형식 — 모델이 바깥 벽 고리·칸막이 벽 경로·벽 위 문·방 이름표·벽에 묶인 기물을 쓰고, 코드는 칸으로 펴고 검사해 그대로 깐다.
//
// 왜(2026-10-31, agent/bbox-walls scripts/experiments/bbox-walls/lay.mts): 사각형 영역 형식(57%)보다 벽을 1급 재료로 준 형식이
// Opus 판정 31승 10무 3패/44, 벽 점수 7.6 으로 더 강했다. 함수는 벽·방·가구를 고르지 않는다 — 펴기·검사·영어 거절만 한다.
// 실험 lay.mts 를 함수로 옮겼다(칩셋 사양 S 를 받는다 — v5 밖 roomKit 칩셋도 같은 규칙).
import { analyseHandInteriorPlan, buildHandInteriorLayers, type HandInteriorInput, type HandInteriorSpec } from "@/editor/handInterior/builder";
import type { TilesetDef } from "@/project/types";
import type { LayoutCheck, LayoutObject } from "./interiorLayout";

interface WallPath { readonly id?: string; readonly material: string; readonly path: readonly (readonly [number, number])[]; readonly thickness?: number; readonly stub?: boolean; readonly purpose?: string }
interface WallDoor { readonly wall: string; readonly x: number; readonly y: number; readonly width?: number; readonly piece?: string | null; readonly purpose?: string }
interface WallRoom { readonly id: string; readonly at: readonly [number, number]; readonly floor: string; readonly purpose?: string; readonly role?: string; readonly landmark?: string; readonly stairs?: string; readonly repeat?: boolean; readonly jo?: number }
interface WallItem extends LayoutObject { readonly wall?: string }
export interface WallsLayoutFields {
  readonly outer_wall?: WallPath;
  readonly walls?: readonly WallPath[];
  readonly doors?: readonly WallDoor[];
  readonly rooms?: readonly WallRoom[];
  readonly wall_items?: readonly WallItem[];
  readonly rails?: readonly { readonly id: string; readonly path: readonly (readonly [number, number])[] }[];
  /** 단(밟는 높은 바닥) — 사각형, 칩셋 dais id. 가구가 그 위에 설 수 있다. */
  readonly daises?: readonly { readonly id: string; readonly x: number; readonly y: number; readonly w: number; readonly h: number }[];
  /** 방 안 하위 바닥 구역(현관 흙바닥·부엌 타일·다다미) — 방 바닥 위에 덮는다. */
  readonly floor_zones?: readonly { readonly floor: string; readonly x: number; readonly y: number; readonly w: number; readonly h: number; readonly purpose?: string }[];
  /** 요청이 이름 댄 물건과 그것을 위해 놓은 조각 id(또는 맞는 조각이 없는 이유) — interiorRoomChecks.requiredCheck. */
  readonly required?: readonly RequiredEntry[];
}

/** 지은 방(벽으로 닫힌 공간) — 상자는 방 칸의 바깥 상자, cells 는 방 칸 수. */
export interface WallsRoomOut { id: string; x: number; y: number; w: number; h: number; cells: number; floor: string; purpose?: string; role?: string; landmark?: string; stairs?: string }

import { spaceChecks } from "./interiorSpace";
import { carpetMiss, isInteriorDoorLeaf, knownObject, unknownWordLines } from "./unknownWords";
import { cellFrontNote, floorChecks, isPrisonCell, requiredCheck, varietyNotes, type RequiredEntry, type RequiredResult } from "../judge/interiorRoomChecks";

const isWindowId = (id: string): boolean => {
  const low = id.toLowerCase();
  return low.includes("window") || low.includes("stained glass");
};
const SIZED = /^([a-z-]+) (\d+)x(\d+)$/u;
const N4: readonly (readonly [number, number])[] = [[1, 0], [-1, 0], [0, 1], [0, -1]];

export function checkWallLayout(raw: unknown, S: HandInteriorSpec, tileset: TilesetDef, opts: { dropObjects?: ReadonlySet<number> } = {}): LayoutCheck {
  const errors: string[] = [], warnings: string[] = [];
  const badObjects = new Set<number>();
  const L = (raw ?? {}) as WallsLayoutFields & { map?: { w?: number; h?: number }; entrance?: { x?: number; y?: number; width?: number }; landmark?: WallItem; objects?: readonly LayoutObject[]; carpets?: readonly { id: string; x: number; y: number; w: number; h: number }[] };
  const num = (v: unknown): v is number => typeof v === "number" && Number.isInteger(v);
  const unknownLines: string[] = [];
  const out = (extra: Partial<LayoutCheck> = {}): LayoutCheck => ({ errors: [...unknownLines, ...errors], warnings, badObjects, objects: [], ...extra });
  const W = L.map?.w, H = L.map?.h;
  if (!num(W) || !num(H) || W < 8 || H < 8 || W > 60 || H > 60) { errors.push(`map.w/map.h must be integers 8..60 (got ${W}x${H}).`); return out(); }
  const inMap = (x: number, y: number) => x >= 0 && y >= 0 && x < W && y < H;
  const idx = (x: number, y: number) => y * W + x;
  const P = (x: number, y: number) => `(${x},${y})`;
  const fp = (id: string) => { const d = S.objects[id]; const s = SIZED.exec(id); return d ? { w: d.w, h: Math.max(1, d.h) } : { w: Number(s?.[2] ?? 1), h: Number(s?.[3] ?? 1) }; };

  const lmRaw = L.landmark;
  const same = (a: { id?: string; x?: number; y?: number }, b: { id?: string; x?: number; y?: number }) => a.id === b.id && a.x === b.x && a.y === b.y;
  const objList = (Array.isArray(L.objects) ? L.objects : []).filter((o) => !(lmRaw && o && same(o, lmRaw) && !(o.repeat && (o.repeat.count ?? 1) > 1)));
  const itemList = (Array.isArray(L.wall_items) ? L.wall_items : []).filter((o) => !(lmRaw && o && same(o, lmRaw) && !(o.repeat && (o.repeat.count ?? 1) > 1)));
  // 랜드마크가 걸이·벽붙이면 wall_items 쪽 규칙으로 본다(벽을 안 적었으면 바로 위 벽을 쓴다 — 그 벽이 없으면 거절 글이 자리를 알려 준다).
  const lmKind = lmRaw ? S.objects[lmRaw.id]?.kind : undefined;
  const lmIsItem = lmKind === "hang" || lmKind === "wall";
  // 목록을 잘못 고른 기물은 옮겨 깐다(거절은 게임이 깨질 때만 — 2026-11-16 r6 「대성당」: 벽붙이 «stairs down» 을 objects 에 적어 두 번 거절됐다).
  // 벽붙이·걸이를 objects 에 적었으면 wall_items 로, 바닥 기물을 wall_items 에 적었으면 objects 로 — 무엇을 옮겼는지 경고에 적는다.
  const onWallKind = (id: unknown): boolean | undefined => { const k = typeof id === "string" ? S.objects[id]?.kind : undefined; return k === undefined ? undefined : k === "hang" || k === "wall"; };
  const srcList: { o: WallItem; item: boolean }[] = [
    ...(lmRaw ? [{ o: lmRaw, item: lmIsItem }] : []),
    ...objList.map((o) => { const w = onWallKind(o?.id) === true; if (w) warnings.push(`fixed — "${o.id}" at (${o.x},${o.y}) is a wall piece: laid from wall_items instead of objects.`); return { o: o as WallItem, item: w }; }),
    ...itemList.map((o) => { const f = onWallKind(o?.id) === false && !(S.objects[o.id]?.kind === "door" || S.objects[o.id]?.kind === "sidedoor"); if (f) warnings.push(`fixed — "${o.id}" at (${o.x},${o.y}) is a floor piece: laid from objects instead of wall_items.`); return { o: o as WallItem, item: !f }; }),
  ];
  // 표에 없는 낱말(벽 · 바닥 · 기물)은 단계로 내지 않고 여기서 한 번에 알린다 — 갈래마다 한 줄, 가까운 표의 id 와 함께(unknownWords.ts).
  // 자리 검사는 아래에서 그대로 한다(없는 기물은 badObjects 로만 표시하고 글은 여기 한 줄이 맡는다). 이 줄들은 단계 검사(errors)와 따로 들고 가
  // 낱말 때문에 뒤 단계가 멈추지 않는다 — 없는 기물을 badObjects 로 표시하는 데까지 가야 고치기를 다 쓴 뒤 «되는 것만 깔기»가 된다.
  const repeatN = (o: { repeat?: { count?: number } }) => Math.max(1, Math.min(40, Number(o?.repeat?.count ?? 1) || 1));
  unknownLines.push(...unknownWordLines(S, {
    walls: [...(L.outer_wall ? [[String(L.outer_wall.material), "outer_wall"] as const] : []), ...(Array.isArray(L.walls) ? L.walls : []).map((w) => [String(w?.material), `wall ${String(w?.id ?? "?")}`] as const)],
    floors: [...(Array.isArray(L.rooms) ? L.rooms : []).map((r) => [String(r?.floor), `room ${String(r?.id ?? "?")}`] as const), ...(Array.isArray(L.floor_zones) ? L.floor_zones : []).map((z) => [String(z?.floor), "floor_zone"] as const)],
    objects: srcList.flatMap(({ o }, src) => (opts.dropObjects?.has(src) || typeof o?.id !== "string" ? [] : Array<string>(repeatN(o)).fill(o.id))),
  }));
  // ---- 벽: 경로를 칸으로 편다 ----
  type Wall = { id: string; material: string; outer: boolean; thickness: number; stub: boolean; cells: number[]; ends: [number, number][]; horiz: Set<number>; vert: Set<number> };
  const wallOf = new Int32Array(W * H).fill(-1);
  const walls: Wall[] = [];
  const raster = (id: string, path: unknown, thickness: number, outer: boolean): Omit<Wall, "id" | "material" | "outer" | "stub"> | undefined => {
    if (!Array.isArray(path) || path.length < 2 || !path.every((p) => Array.isArray(p) && p.length === 2 && num(p[0]) && num(p[1]))) { errors.push(`wall "${id}": path must be a list of at least 2 [x,y] integer points.`); return undefined; }
    const pts: [number, number][] = path.map((p: [number, number]) => [p[0], p[1]]);
    if (outer) {
      const a = pts[0]!, b = pts[pts.length - 1]!;
      if (a[0] !== b[0] || a[1] !== b[1]) { if (a[0] === b[0] || a[1] === b[1]) pts.push([a[0], a[1]]); else { errors.push(`outer wall path is not closed: last point ${P(...b)} must return to the first point ${P(...a)} with straight segments.`); return undefined; } }
    }
    const cells: number[] = [], horiz = new Set<number>(), vert = new Set<number>();
    for (let k = 0; k + 1 < pts.length; k++) {
      const [x0, y0] = pts[k]!, [x1, y1] = pts[k + 1]!;
      if (x0 !== x1 && y0 !== y1) { errors.push(`wall "${id}": segment ${P(x0, y0)}->${P(x1, y1)} is diagonal — every segment must be horizontal or vertical.`); return undefined; }
      const n = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0)), sx = Math.sign(x1 - x0), sy = Math.sign(y1 - y0);
      for (let s = 0; s <= n; s++) for (let t = 0; t < thickness; t++) {
        const x = x0 + s * sx + (sy !== 0 ? t : 0), y = y0 + s * sy + (sx !== 0 ? t : 0);
        if (!inMap(x, y)) { errors.push(`wall "${id}" cell ${P(x, y)} is outside the ${W}x${H} map.`); return undefined; }
        cells.push(idx(x, y)); (sx !== 0 ? horiz : vert).add(idx(x, y));
      }
    }
    return { thickness, cells, ends: outer ? [] : [pts[0]!, pts[pts.length - 1]!], horiz, vert };
  };
  const ow = L.outer_wall;
  if (!ow) { errors.push(`outer_wall is missing — a closed ring of wall cells around the building: {"material":"<wall id>","path":[[x,y],...]}.`); return out(); }
  const r0 = raster("outer", ow.path, 1, true);
  if (r0) walls.push({ id: "outer", material: ow.material, outer: true, stub: false, ...r0 });
  for (const w of Array.isArray(L.walls) ? L.walls : []) {
    let id = String(w?.id ?? `wall${walls.length}`);
    if (id === "outer" || walls.some((x) => x.id === id)) { const to = `${id}_${walls.length}`; warnings.push(`fixed — wall id "${id}" is used twice; the second is laid as "${to}" (its doors and wall_items keep naming the first).`); id = to; }
    const t0 = w.thickness ?? 1, t = t0 === 2 ? 2 : 1;
    if (t0 !== 1 && t0 !== 2) warnings.push(`fixed — wall "${id}": thickness ${String(t0)} laid as 1 (only 1 or 2).`);
    const r = raster(id, w.path, t, false);
    if (r) walls.push({ id, material: w.material, outer: false, stub: Boolean(w.stub), ...r });
  }
  if (errors.length) return out();
  walls.forEach((w, k) => { for (const i of w.cells) if (wallOf[i]! < 0 || w.outer) wallOf[i] = k; });
  const wallByName = new Map(walls.map((w, k) => [w.id, k]));
  // 바깥 = 맵 가장자리에서 벽 아닌 칸으로 번진 곳
  const outside = new Uint8Array(W * H);
  {
    const q: number[] = [];
    const seed = (x: number, y: number) => { const i = idx(x, y); if (wallOf[i]! < 0 && !outside[i]) { outside[i] = 1; q.push(i); } };
    for (let x = 0; x < W; x++) { seed(x, 0); seed(x, H - 1); }
    for (let y = 0; y < H; y++) { seed(0, y); seed(W - 1, y); }
    while (q.length) { const i = q.pop()!, x = i % W, y = (i - x) / W; for (const [dx, dy] of N4) { const X = x + dx, Y = y + dy; if (inMap(X, Y)) seed(X, Y); } }
  }
  let interiorN = 0; for (let i = 0; i < W * H; i++) if (!outside[i] && wallOf[i]! < 0) interiorN++;
  if (!interiorN) { errors.push("outer wall encloses no interior cells — the ring must surround the building (its inside must be at least 1 cell from the ring on every side)."); return out(); }
  for (let wi = 0; wi < walls.length; wi++) {
    const w = walls[wi]!;
    if (w.outer) continue;
    const bad = w.cells.filter((i) => { const x = i % W, y = (i - x) / W; return N4.some(([dx, dy]) => inMap(x + dx, y + dy) && outside[idx(x + dx, y + dy)]); });
    const self = new Set(w.cells);
    const onOuter = w.cells.filter((i) => walls[wallOf[i]!]!.outer);
    if (bad.length) errors.push(`wall "${w.id}" runs outside the outer wall near ${P(bad[0]! % W, Math.floor(bad[0]! / W))} — partitions must stay inside the outer ring.`);
    if (onOuter.length > 2) warnings.push(`wall "${w.id}" lies on the outer wall for ${onOuter.length} cells — partitions should only touch the outer wall at their ends.`);
    // 세로 칸막이(또는 stub)의 남쪽 끝이 아래 벽과 1칸만 띄워져 있으면 그 1칸은 3/4 투시상 반쪽 높이 벽면으로 깨지고 보행도 못한다 → T자 접합으로 자동 잇는다.
    for (const [ex, ey] of w.ends) {
      const ei = idx(ex, ey);
      const isVertEnd = w.vert.has(ei) && !w.horiz.has(ei);
      if (isVertEnd && inMap(ex, ey + 2) && !outside[idx(ex, ey + 1)] && wallOf[idx(ex, ey + 1)]! < 0 && wallOf[idx(ex, ey + 2)]! >= 0) {
        const gapIdx = idx(ex, ey + 1);
        w.cells.push(gapIdx);
        w.vert.add(gapIdx);
        self.add(gapIdx);
        wallOf[gapIdx] = wi;
        warnings.push(`fixed — vertical wall "${w.id}" stopped 1 cell short of the wall at ${P(ex, ey + 2)} (which creates a broken 1-row front wall face); extended through ${P(ex, ey + 1)} into a clean T-junction.`);
      } else if (isVertEnd && w.stub && inMap(ex, ey + 3) && !outside[idx(ex, ey + 1)] && !outside[idx(ex, ey + 2)] && wallOf[idx(ex, ey + 1)]! < 0 && wallOf[idx(ex, ey + 2)]! < 0 && wallOf[idx(ex, ey + 3)]! >= 0) {
        for (const dy of [1, 2]) {
          const gi = idx(ex, ey + dy);
          w.cells.push(gi);
          w.vert.add(gi);
          self.add(gi);
          wallOf[gi] = wi;
        }
        warnings.push(`fixed — stub wall "${w.id}" stopped 2 cells short of the wall at ${P(ex, ey + 3)} (leaving 2 blocked face-only rows with no walkable passage); extended into a clean T-junction.`);
      }
    }
    if (!w.stub) for (const [ex, ey] of w.ends) {
      const touch = N4.some(([dx, dy]) => { const X = ex + dx, Y = ey + dy; return inMap(X, Y) && wallOf[idx(X, Y)]! >= 0 && !self.has(idx(X, Y)); }) || walls[wallOf[idx(ex, ey)]!]!.id !== w.id;
      // 벽 끝이 다른 벽에 닿지 않는 칸막이는 선 벽(stub)으로 깐다 — 두 방이 트여 하나로 읽힐 뿐 게임은 깨지지 않는다(그 경우 아래 «한 공간» 알림이 따른다).
      if (!touch) warnings.push(`fixed — wall "${w.id}" end ${P(ex, ey)} does not touch another wall; laid as a freestanding wall (to close a room, extend the path by one cell until it meets the other wall).`);
    }
  }
  const grid: string[][] = Array.from({ length: H }, (_, y) => Array.from({ length: W }, (_, x) => (outside[idx(x, y)] || wallOf[idx(x, y)]! >= 0 ? "#" : ".")));

  // ---- 문 (칸막이 문 + 선택적 외벽 보조 출구) ----
  type OuterPortal = { side: "south" | "north" | "west" | "east"; cells: number[]; passages: { x: number; y: number }[]; start: { x: number; y: number }[]; roomCell: number; width: number };
  type Door = { wall: string; cells: number[]; piece?: string; x: number; y: number; vertical: boolean; a: number; b: number };
  const doors: Door[] = [];
  const outerPortals: OuterPortal[] = [];
  const doorCell = new Set<number>();
  const doorSoft: string[] = [];
  const isDoorPiece = (id: string) => isInteriorDoorLeaf(S, id);
  const leftOutDoor = (msg: string) => warnings.push(`left out — ${msg}`);
  const outerWallIdx = walls.findIndex((w) => w.outer);
  const outerWallSet = new Set<number>(outerWallIdx >= 0 ? walls[outerWallIdx]!.cells : []);

  /** 외벽 개구부(남/북/서/동 4방향, 가로 폭 1..3 또는 세로 3칸 높이) 검증 및 좌표 계산. */
  const parseOuterOpening = (x: number, y: number, rawWidth: number | undefined, label: string): { portal?: OuterPortal; error?: string } => {
    if (!inMap(x, y) || !outerWallSet.has(idx(x, y))) {
      return { error: `${label} ${P(x, y)} must be a cell on the outer_wall along a map edge (south y=${H - 1}, north y=0, west x=0, or east x=${W - 1}).` };
    }
    const ew = Math.max(1, Math.min(3, Math.floor(Number(rawWidth) || 1)));
    const onSouth = y === H - 1 && inMap(x, y - 1) && grid[y - 1]![x] === ".";
    const onNorth = y === 0 && inMap(x, 1) && grid[1]![x] === ".";
    const onWest = x === 0 && inMap(1, y) && grid[y]![1] === ".";
    const onEast = x === W - 1 && inMap(W - 2, y) && grid[y]![W - 2] === ".";
    if (onSouth) {
      const cells: number[] = [];
      const start: { x: number; y: number }[] = [];
      for (let s = 0; s < ew; s++) {
        const cx = x + s;
        if (!inMap(cx, y) || !outerWallSet.has(idx(cx, y)) || grid[y - 1]![cx] !== ".") {
          return { error: `${label} ${P(x, y)} (width ${ew}) on south outer wall needs outer_wall cells with room floor directly above at y=${y - 1}.` };
        }
        cells.push(idx(cx, y));
        start.push({ x: cx, y });
      }
      return { portal: { side: "south", cells, passages: [], start, roomCell: idx(x, y - 1), width: ew } };
    }
    if (onNorth) {
      const cells: number[] = [];
      const passages: { x: number; y: number }[] = [];
      const start: { x: number; y: number }[] = [];
      for (let s = 0; s < ew; s++) {
        const cx = x + s;
        if (!inMap(cx, 0) || !outerWallSet.has(idx(cx, 0)) || !inMap(cx, 3) || grid[1]![cx] !== "." || grid[2]![cx] !== "." || grid[3]![cx] !== ".") {
          return { error: `${label} ${P(x, y)} (width ${ew}) on north outer wall needs outer_wall at y=0 and 3 open interior rows below it (y=1..3).` };
        }
        cells.push(idx(cx, 0));
        passages.push({ x: cx, y: 0 }, { x: cx, y: 1 });
        start.push({ x: cx, y: 0 });
      }
      return { portal: { side: "north", cells, passages, start, roomCell: idx(x, 1), width: ew } };
    }
    if (onWest || onEast) {
      const side = onWest ? "west" : "east";
      const inX = onWest ? 1 : W - 2;
      const vh = Math.max(1, Math.min(2, Math.floor(Number(rawWidth) || 1)));
      // 서/동 외벽 출구: (x, y..y+vh-1) 이 실제 보행 통로(바닥), 바로 위 (x, y-2) 와 (x, y-1) 은 3/4 시점 북벽면 2줄(face=1,2)로 남겨
      // 천장 캡 바로 아래 바닥이 뚫리는 결함과 안쪽 1칸 돌출 벽면 불일치를 막는다.
      if (y < 3 || !outerWallSet.has(idx(x, y - 1)) || !outerWallSet.has(idx(x, y - 2))) {
        return { error: `${label} ${P(x, y)} on ${side} outer wall needs outer_wall at ${P(x, y - 2)}, ${P(x, y - 1)}, and ${P(x, y)} (y >= 3 so the 2-row north wall face sits above the walkable opening).` };
      }
      const cells: number[] = [idx(x, y - 2), idx(x, y - 1)];
      const start: { x: number; y: number }[] = [];
      for (let s = 0; s < vh; s++) {
        const cy = y + s;
        const innerFloorOk = inMap(inX, cy) && grid[cy]![inX] === "." && cy >= 2 && grid[cy - 1]![inX] === "." && grid[cy - 2]![inX] === ".";
        if (!inMap(x, cy) || !outerWallSet.has(idx(x, cy)) || !innerFloorOk) {
          return { error: `${label} ${P(x, y)} (height ${vh}) on ${side} outer wall needs outer_wall at ${P(x, cy)} directly beside walkable room floor ${P(inX, cy)} (at least 3 rows below any north wall at x=${inX}).` };
        }
        cells.push(idx(x, cy));
        start.push({ x, y: cy });
      }
      return {
        portal: {
          side,
          cells,
          passages: [],
          start,
          roomCell: idx(inX, y),
          width: vh,
        },
      };
    }
    return { error: `${label} ${P(x, y)} must sit on a map-edge segment of outer_wall (south y=${H - 1}, north y=0, west x=0, or east x=${W - 1}) directly adjacent to an interior room.` };
  };

  for (const d of Array.isArray(L.doors) ? L.doors : []) {
    const k = wallByName.get(d?.wall);
    if (k === undefined) { leftOutDoor(`door ${P(d?.x, d?.y)}: unknown wall "${d?.wall}" — use a partition wall id or "outer".`); continue; }
    if (!num(d.x) || !num(d.y)) { leftOutDoor(`door on "${d.wall}": x,y must be integers.`); continue; }
    const w = walls[k]!;
    if (w.outer) {
      const res = parseOuterOpening(d.x, d.y, d.width, "outer door");
      if (res.error || !res.portal) { leftOutDoor(res.error ?? `outer door ${P(d.x, d.y)} invalid.`); continue; }
      outerPortals.push(res.portal);
      for (const ci of res.portal.cells) doorCell.add(ci);
      continue;
    }
    const i0 = idx(d.x, d.y);
    if (!inMap(d.x, d.y) || !w.cells.includes(i0)) { leftOutDoor(`door ${P(d.x, d.y)} is not on wall "${w.id}" — x,y must be a cell of that wall's path.`); continue; }
    const vertical = w.vert.has(i0) && !w.horiz.has(i0);
    const badLeaf = d.piece !== undefined && d.piece !== null && d.piece !== "" && !isDoorPiece(d.piece);
    const pieceDef = !badLeaf && d.piece ? S.objects[d.piece] : undefined;
    const isCatalogDoor = !vertical && pieceDef?.kind === "door";
    const pieceW = isCatalogDoor ? Math.max(1, pieceDef.w) : 1;
    if (isCatalogDoor && d.width !== undefined && d.width !== pieceW) {
      warnings.push(`adjusted — door ${P(d.x, d.y)} "${d.piece}" uses its exact ${pieceW}-cell piece width instead of width ${d.width}.`);
    }
    const hWidth = isCatalogDoor ? pieceW : Math.max(1, d.width ?? 1);
    const vHeight = vertical ? Math.max(1, Math.min(3, d.width ?? 1)) : 1;
    const cells: number[] = [];
    if (!vertical) { for (let s = 0; s < hWidth; s++) for (let t = 0; t < w.thickness; t++) cells.push(idx(d.x + s, d.y + t)); }
    else {
      for (let t = 0; t < w.thickness; t++) {
        for (const dy of [-2, -1]) cells.push(idx(d.x + t, d.y + dy));
        for (let s = 0; s < vHeight; s++) cells.push(idx(d.x + t, d.y + s));
      }
    }
    const off = cells.filter((i) => !w.cells.includes(i));
    if (off.length) {
      leftOutDoor(vertical
        ? `door ${P(d.x, d.y)} in vertical wall "${w.id}": a vertical-wall doorway needs (x,y-2),(x,y-1) above it (which become the 2-row 3/4 wall face) plus walkable row(s) y..${d.y + vHeight - 1} on "${w.id}"; ${off.map((i) => P(i % W, Math.floor(i / W))).join(" ")} are not. Move the door down or lengthen the wall.`
        : `door ${P(d.x, d.y)} width ${hWidth} runs off wall "${w.id}" at ${off.map((i) => P(i % W, Math.floor(i / W))).join(" ")}.`);
      continue;
    }
    const [a, b] = vertical ? [[d.x - 1, d.y], [d.x + w.thickness, d.y]] : [[d.x, d.y - 1], [d.x, d.y + w.thickness]];
    const open = (p: number[]) => inMap(p[0]!, p[1]!) && grid[p[1]!]![p[0]!] === ".";
    const spanOpen = vertical
      ? Array.from({ length: vHeight }, (_, s) => open([d.x - 1, d.y + s]) && open([d.x + w.thickness, d.y + s])).every(Boolean)
      : Array.from({ length: hWidth }, (_, s) => open([d.x + s, d.y - 1]) && open([d.x + s, d.y + w.thickness])).every(Boolean);
    if (!spanOpen) { leftOutDoor(`door ${P(d.x, d.y)} on "${w.id}" does not join two rooms: ${P(a![0]!, a![1]!)} and ${P(b![0]!, b![1]!)} (across width ${vertical ? 1 : hWidth}) must all be room cells (not wall).`); continue; }
    if (badLeaf) warnings.push(`fixed — door ${P(d.x, d.y)}: "${d.piece}" is not a door piece, laid as an open doorway.`);
    for (const i of cells) doorCell.add(i);
    let piece = badLeaf ? undefined : d.piece ?? undefined;
    if (vertical && piece) { doorSoft.push(`door ${P(d.x, d.y)} in vertical wall "${w.id}": a "${piece}" leaf is drawn facing south, so it only fits a doorway in a horizontal wall — in a side wall it shows as a stray tile and blocks the way. Leave this doorway open ("piece": null), or move the door to a horizontal wall.`); piece = undefined; }
    doors.push({ wall: w.id, cells, ...(piece ? { piece } : {}), x: d.x, y: d.y, vertical, a: idx(a![0]!, a![1]!), b: idx(b![0]!, b![1]!) });
  }
  const ent = L.entrance;
  if (!ent || !num(ent.x) || !num(ent.y)) { errors.push("entrance {x,y,width?} is missing — a doorway on any map-edge side of outer_wall (south, west, east, or north)."); return out(); }
  const entRes = parseOuterOpening(ent.x, ent.y, ent.width, "entrance");
  if (entRes.error || !entRes.portal) { errors.push(entRes.error ?? "entrance is invalid."); return out(); }
  const mainPortal = entRes.portal;
  const allOuterPortals: OuterPortal[] = [mainPortal, ...outerPortals];

  // ---- 방 = 벽으로 닫힌 공간(문은 닫힌 채로 센다) ----
  const comp = new Int32Array(W * H).fill(-1); const comps: number[][] = [];
  for (let i = 0; i < W * H; i++) if (grid[Math.floor(i / W)]![i % W] === "." && comp[i]! < 0) {
    const c = comps.length, q = [i], cells: number[] = []; comp[i] = c;
    while (q.length) { const j: number = q.pop()!; cells.push(j); const x: number = j % W, y: number = (j - x) / W;
      for (const [dx, dy] of N4) { const X = x + dx, Y = y + dy; if (inMap(X, Y) && grid[Y]![X] === "." && comp[idx(X, Y)]! < 0) { comp[idx(X, Y)] = c; q.push(idx(X, Y)); } } }
    comps.push(cells);
  }
  const rooms = Array.isArray(L.rooms) ? L.rooms : [];
  const roomOfComp = new Map<number, WallRoom>();
  for (const r of rooms) {
    const at = r?.at;
    if (!Array.isArray(at) || !num(at[0]) || !num(at[1]) || !inMap(at[0], at[1])) { warnings.push(`left out — room label "${r?.id}": "at" must be an [x,y] cell inside the room.`); continue; }
    const c = comp[idx(at[0], at[1])]!;
    if (c < 0) { warnings.push(`left out — room label "${r.id}" ${P(at[0], at[1])} is on a wall or outside the outer wall — put "at" on a cell inside the room.`); continue; }
    const prev = roomOfComp.get(c);
    if (prev) {
      const xs = comps[c]!.map((i) => i % W), ys = comps[c]!.map((i) => Math.floor(i / W));
      // 두 이름표가 한 공간이면 한 방으로 깐다(앞 이름표) — 칸막이가 닫히지 않아 방이 하나가 됐다는 것을 알린다.
      warnings.push(`fixed — rooms "${prev.id}" and "${r.id}" are one connected space (cells ${P(Math.min(...xs), Math.min(...ys))}..${P(Math.max(...xs), Math.max(...ys))}), laid as one room "${prev.id}" — the wall between them is not closed (walls run wall to wall; only a door makes a gap).`);
      continue;
    }
    roomOfComp.set(c, r);
  }
  // 이름표 없는 닫힌 공간은 방으로 깐다(이웃 방의 바닥) — 남은 주머니가 게임을 깨지는 않는다. 입구에서 닿지 않으면 아래 «닿지 않는 방» 이 거절한다.
  const firstFloor = rooms.find((r) => r && typeof r.floor === "string")?.floor ?? Object.keys(S.floors)[0] ?? "";
  const autoRooms = new Set<string>();
  comps.forEach((cells, c) => {
    if (roomOfComp.has(c)) return;
    const xs = cells.map((i) => i % W), ys = cells.map((i) => Math.floor(i / W));
    const id = `space_${c}`;
    autoRooms.add(id);
    roomOfComp.set(c, { id, at: [xs[0]!, ys[0]!], floor: firstFloor });
    warnings.push(`fixed — enclosed space ${P(Math.min(...xs), Math.min(...ys))}..${P(Math.max(...xs), Math.max(...ys))} (${cells.length} cells) had no room label; laid as room "${id}" with floor "${firstFloor}" (label it in "rooms" or close it off with wall).`);
  });
  for (const [c, r] of roomOfComp) {
    const floorN = comps[c]!.filter((i) => { const x = i % W, y = (i - x) / W; return !(y >= 1 && grid[y - 1]![x] === "#") && !(y >= 2 && grid[y - 2]![x] === "#"); }).length;
    if (floorN < 4) warnings.push(`room "${r.id}" has only ${floorN} floor cells — the two rows under every north wall are wall face (not floor), so make the room taller.`);
  }
  if (!roomOfComp.size || errors.length) return out();

  for (const i of doorCell) grid[Math.floor(i / W)]![i % W] = ".";
  for (const p of allOuterPortals) for (const ci of p.cells) grid[Math.floor(ci / W)]![ci % W] = ".";
  const plan = grid.map((r) => r.join(""));
  const A = analyseHandInteriorPlan(plan);
  const wallAbove = (x: number, y: number): number => { for (let k = 1; k <= 2; k++) { const Y = y - k; if (Y < 0) return -1; if (grid[Y]![x] === "#") return wallOf[idx(x, Y)]!; } return -1; };

  // ---- 기물: 랜드마크 먼저(같은 id·자리가 objects/wall_items 에 또 있으면 하나로 친다), objects, wall_items ----
  const roomList = [...roomOfComp.entries()];
  const roomIdAt = (x: number, y: number): string | undefined => { const c = inMap(x, y) ? comp[idx(x, y)]! : -1; return c >= 0 ? roomOfComp.get(c)?.id : undefined; };
  type Pl = { id: string; x: number; y: number; wall?: string; src: number; purpose?: string };
  const objs: Pl[] = [];
  if (!lmRaw) warnings.push(`no landmark — name the one big piece the place is built around next time: "landmark":{"id":"<catalog id>","x":X,"y":Y,"purpose":"..."} (add "wall" if it is a wall piece).`);
  const expand = (o: WallItem, src: number): Pl[] => {
    const n = Math.max(1, Math.min(40, Number(o.repeat?.count ?? 1) || 1)), dx = Number(o.repeat?.dx ?? 0) || 0, dy = Number(o.repeat?.dy ?? 0) || 0;
    return Array.from({ length: n }, (_, i) => ({ id: o.id, x: o.x + i * dx, y: o.y + i * dy, ...(o.wall ? { wall: o.wall } : {}), src, ...(o.purpose ? { purpose: o.purpose } : {}) }));
  };
  srcList.forEach(({ o, item }, src) => {
    if (opts.dropObjects?.has(src)) return;
    const bad = (msg: string) => { errors.push(msg); badObjects.add(src); };
    if (typeof o?.id !== "string" || !num(o.x) || !num(o.y)) return bad(`${item ? "wall_item" : "object"} ${JSON.stringify(o).slice(0, 80)}: needs id and integer x, y.`);
    const d = S.objects[o.id];
    if (!knownObject(S, o.id)) { badObjects.add(src); return; }
    if (!item) {
      if (d && (d.kind === "hang" || d.kind === "wall")) return bad(`"${o.id}" at ${P(o.x, o.y)} is a wall piece — move it to "wall_items" with the "wall" it belongs to.`);
      if (isDoorPiece(o.id) && doors.some((dd) => dd.cells.includes(idx(o.x, o.y)))) return bad(`"${o.id}" at ${P(o.x, o.y)} sits in a wall door — give it as "piece" on that door instead.`);
      objs.push(...expand(o, src));
      return;
    }
    if (!d || (d.kind !== "hang" && d.kind !== "wall")) return bad(`"${o.id}" is not a wall piece — put it in "objects".`);
    let wname = o.wall;
    if (!wname) { const k0 = wallAbove(o.x, d.kind === "hang" ? o.y : o.y - 1); if (k0 >= 0) wname = walls[k0]!.id; }
    let k = wname === undefined ? undefined : wallByName.get(wname);
    // 하나짜리 벽 기물이 벽면에 닿지 않으면(벽을 안 적었거나 · 자리가 어긋났다) 가장 가까운 맞는 벽면 자리로 옮겨 깔고 알린다 — 2026-11-16 r6 「대성당」의
    // «stairs down» 은 벽 이름 없이 방 가운데 적혀 두 번 거절됐다. 같은 방 안의 자리가 먼저, 다른 기물과 겹치지 않는 자리만.
    if (!(Number(o.repeat?.count ?? 1) > 1)) {
      const fits = (x: number, y: number, kk: number) => Array.from({ length: Math.max(1, d.w) }, (_, i) => x + i).every((c) => d.kind === "hang" ? A.face[y]?.[c] === 1 && wallOf[idx(c, y - 1)] === kk : A.face[y - 1]?.[c] === 2 && wallOf[idx(c, y - 3)] === kk);
      if (k === undefined || !fits(o.x, o.y, k)) {
        const taken = new Set<number>();
        srcList.forEach(({ o: q }, s2) => {
          if (s2 === src || opts.dropObjects?.has(s2) || typeof q?.id !== "string" || !num(q.x) || !num(q.y)) return;
          const qd = S.objects[q.id];
          if (qd?.kind === "flat") return;
          const f = fp(q.id);
          const n = Math.max(1, Math.min(40, Number(q.repeat?.count ?? 1) || 1));
          const rdx = Number(q.repeat?.dx ?? 0) || 0, rdy = Number(q.repeat?.dy ?? 0) || 0;
          for (let r = 0; r < n; r++) {
            const qx = q.x + r * rdx, qy = q.y + r * rdy;
            if (qd?.cells?.length) {
              for (const [cdx, cdy] of qd.cells) {
                if (inMap(qx + cdx, qy + cdy)) taken.add(idx(qx + cdx, qy + cdy));
              }
            } else {
              for (let yy = 0; yy < f.h; yy++) for (let xx = 0; xx < f.w; xx++) if (inMap(qx + xx, qy + yy)) taken.add(idx(qx + xx, qy + yy));
            }
          }
        });
        const home = roomIdAt(o.x, o.y) ?? roomIdAt(o.x, o.y + 1) ?? roomIdAt(o.x, o.y + 2);
        let best: { x: number; y: number; k: number; cost: number } | undefined;
        for (let y = 1; y < H; y++) for (let x = 0; x + Math.max(1, d.w) <= W; x++) {
          const kk = wallOf[idx(x, d.kind === "hang" ? y - 1 : y - 3)] ?? -1;
          const row = (yy: number) => Array.from({ length: Math.max(1, d.w) }, (_, i) => ({ x: x + i, y: yy }));
          const visualBlocked = d.cells?.length
            ? d.cells.some(([cdx, cdy]) => inMap(x + cdx, y + cdy) && taken.has(idx(x + cdx, y + cdy)))
            : row(y).some((c) => taken.has(idx(c.x, c.y)));
          if (kk < 0 || !fits(x, y, kk) || visualBlocked || row(y).some((c) => doorCell.has(idx(c.x, c.y)))) continue;
          // 계단은 남쪽 한 줄로 들어선다 — 그 줄이 비어 있는 바닥이어야 한다
          if (d.stairs && row(y + Math.max(1, d.h)).some((c) => !inMap(c.x, c.y) || !A.isFloor(c.x, c.y) || taken.has(idx(c.x, c.y)) || doorCell.has(idx(c.x, c.y)))) continue;
          const cost = Math.abs(x - o.x) + Math.abs(y - o.y) + (home && roomIdAt(x, d.kind === "hang" ? y + 2 : y) !== home ? 100 : 0);
          if (!best || cost < best.cost) best = { x, y, k: kk, cost };
        }
        if (best) {
          warnings.push(`fixed — "${o.id}" at ${P(o.x, o.y)} did not touch a wall face; laid at ${P(best.x, best.y)} on wall "${walls[best.k]!.id}" (the nearest free face).`);
          o = { ...o, x: best.x, y: best.y, wall: walls[best.k]!.id }; wname = walls[best.k]!.id; k = best.k;
          srcList[src] = { o, item: true };
        }
      }
    }
    if (k === undefined) return bad(`wall_item "${o.id}" at ${P(o.x, o.y)}: unknown wall "${o.wall ?? ""}" — name the wall it hangs on / stands against.`);
    if (isWindowId(o.id) && !walls[k]!.outer) bad(`"${o.id}" at ${P(o.x, o.y)} is a window on interior wall "${wname}" — windows go on the outer wall only.`);
    for (const p of expand({ ...o, wall: wname }, src)) {
      const cols = Array.from({ length: Math.max(1, d.w) }, (_, i) => p.x + i);
      const hang = d.kind === "hang";
      const off: number[] = cols.filter((x: number) => hang ? !(A.face[p.y]?.[x] === 1 && wallOf[idx(x, p.y - 1)] === k) : !(A.face[p.y - 1]?.[x] === 2 && wallOf[idx(x, p.y - 3)] === k));
      if (off.length) {
        const x0: number = off[0]!; let hint = "";
        for (let y = 0; y < H; y++) if (wallOf[idx(x0, y)] === k && A.face[y + 1]?.[x0] === 1) { hint = ` — the face of "${wname}" in column ${x0} starts at y=${y + 1}, so ${hang ? `hang it at y=${y + 1}` : `stand it at y=${y + 3}`}`; break; }
        if (!hint) hint = ` — "${wname}" has no visible face in column ${x0} (only the south side of a horizontal wall shows a face; vertical walls and the south outer wall show no face, so nothing can hang on them)`;
        bad(`"${o.id}" at ${P(p.x, p.y)} does not touch the face of wall "${wname}" at column(s) ${off.join(",")}: ${hang ? "a wall-mounted piece goes on the UPPER face row (the row right below the wall cap)" : "an against-wall piece stands on the first floor row right below the 2-row face"}${hint}.`);
      }
      objs.push(p);
    }
  });
  for (const d of doors) if (d.piece) objs.push({ id: d.piece, x: d.x, y: d.y, src: -1 });
  const lines: { id: string; cells?: { x: number; y: number }[]; rect?: { x0: number; y0: number; x1: number; y1: number } }[] = [];
  for (const c of Array.isArray(L.carpets) ? L.carpets : []) {
    if (!S.lines[c?.id] || S.lines[c.id]!.kind !== "flat") { warnings.push(`left out — ${carpetMiss(S, String(c?.id))}`); continue; }
    if (![c.x, c.y, c.w, c.h].every(num)) { warnings.push(`left out — carpet ${c.id}: x,y,w,h must be integers.`); continue; }
    lines.push({ id: c.id, rect: { x0: c.x, y0: c.y, x1: c.x + c.w - 1, y1: c.y + c.h - 1 } });
  }
  const railCells = new Set<number>();
  for (const r of Array.isArray(L.rails) ? L.rails : []) {
    if (!S.lines[r?.id] || S.lines[r.id]!.kind !== "floor") { warnings.push(`left out — unknown rail id "${r?.id}"${Object.keys(S.lines).some((k) => S.lines[k]!.kind === "floor") ? ` (rails: ${Object.keys(S.lines).filter((k) => S.lines[k]!.kind === "floor").join(", ")})` : " (this chipset has no rails)"}.`); continue; }
    const pts = Array.isArray(r.path) ? r.path : [];
    const cells: { x: number; y: number }[] = [];
    for (let k = 0; k + 1 < pts.length; k++) {
      const [x0, y0] = pts[k]!, [x1, y1] = pts[k + 1]!;
      if (x0 !== x1 && y0 !== y1) { warnings.push(`fixed — rail ${r.id}: segment ${P(x0, y0)}->${P(x1, y1)} is diagonal; the rail is laid up to ${P(x0, y0)}.`); break; }
      const n = Math.max(Math.abs(x1 - x0), Math.abs(y1 - y0));
      for (let s = 0; s <= n; s++) cells.push({ x: x0 + s * Math.sign(x1 - x0), y: y0 + s * Math.sign(y1 - y0) });
    }
    // 바닥이 아닌 칸은 한 줄로 묶어 알린다 — 쇠창살을 벽 줄 위에 그은 경우(2026-11-04 조수 대조 B1 Argon: 감방 남쪽 벽 y=8 위에
    // bars 를 그어 「cell (x,8) is not floor」 8건만 받고 무엇을 고칠지 몰랐다)는 그 벽을 짚어 「창살이 벽을 대신한다」고 말한다.
    const offFloor = cells.filter((c) => !A.isFloor(c.x, c.y));
    // 바닥 아닌 칸에 그은 쇠창살은 그 칸만 빼고 깐다(벽 위면 벽이 그대로 막는다) — 어디가 왜 빠졌는지는 아래 글 그대로 알린다.
    if (offFloor.length) {
      const onWalls = [...new Set(offFloor.map((c) => wallOf[idx(c.x, c.y)]!).filter((k) => k >= 0).map((k) => walls[k]!.id))];
      const span = offFloor.length === 1 ? P(offFloor[0]!.x, offFloor[0]!.y) : `${P(offFloor[0]!.x, offFloor[0]!.y)}..${P(offFloor[offFloor.length - 1]!.x, offFloor[offFloor.length - 1]!.y)}`;
      warnings.push(`left out — ` + (onWalls.length
        ? `rail "${r.id}" cells ${span} (${offFloor.length}) lie on wall ${onWalls.map((w) => `"${w}"`).join(", ")} — a rail is a floor line that stands instead of a wall, not on one. Either drop that wall where the rail runs and draw the rail on the floor cells there (a barred cell then shares one room with the corridor: label it once; leave a 1-cell gap in the rail for a gate and put the gate piece, e.g. "iron gate", in "objects" at that gap), or keep the wall with a door and remove the rail.`
        : `rail "${r.id}" cells ${span} (${offFloor.length}) are not floor — rails go on floor cells (not walls, not the 2 face rows under a north wall).`));
    }
    const onFloor = cells.filter((c) => A.isFloor(c.x, c.y));
    for (const c of onFloor) railCells.add(idx(c.x, c.y));
    if (onFloor.length) lines.push({ id: r.id, cells: onFloor });
  }
  const daises: { id: string; x: number; y: number; w: number; h: number }[] = [];
  const daisCell = new Set<number>();
  for (const d of Array.isArray(L.daises) ? L.daises : []) {
    if (!S.daises?.[d?.id]) { warnings.push(`left out — unknown dais id "${d?.id}" — use one of: ${Object.keys(S.daises ?? {}).join(", ") || "(this chipset has no daises)"}.`); continue; }
    if (![d.x, d.y, d.w, d.h].every(num) || d.w < 1 || d.h < 1) { warnings.push(`left out — dais ${d.id}: x,y,w,h must be integers >= 1.`); continue; }
    const off: string[] = [], mine: number[] = [];
    for (let y = d.y; y < d.y + d.h; y++) for (let x = d.x; x < d.x + d.w; x++) { if (!inMap(x, y) || !A.isFloor(x, y)) off.push(P(x, y)); else mine.push(idx(x, y)); }
    if (off.length) { warnings.push(`left out — dais ${d.id} at ${P(d.x, d.y)} ${d.w}x${d.h} covers cells that are not floor (${off.slice(0, 4).join(" ")}) — a dais lies on floor cells only (not wall or the 2 face rows).`); continue; }
    for (const i of mine) daisCell.add(i);
    daises.push({ id: d.id, x: d.x, y: d.y, w: d.w, h: d.h });
  }
  const floorZones: { x0: number; y0: number; x1: number; y1: number; floor: string }[] = [];
  for (const z of Array.isArray(L.floor_zones) ? L.floor_zones : []) {
    if (!S.floors[z?.floor]) continue;
    if (![z.x, z.y, z.w, z.h].every(num) || z.w < 1 || z.h < 1) { warnings.push(`left out — floor_zone ${z.floor}: x,y,w,h must be integers >= 1.`); continue; }
    const rs = new Set<string>(); let floorN = 0;
    for (let y = z.y; y < z.y + z.h; y++) for (let x = z.x; x < z.x + z.w; x++) if (inMap(x, y) && A.isFloor(x, y)) { floorN++; const r = roomIdAt(x, y); if (r) rs.add(r); }
    if (!floorN) { warnings.push(`left out — floor_zone ${z.floor} at ${P(z.x, z.y)} ${z.w}x${z.h} covers no floor cell — put it on a room's floor (below the 2 face rows).`); continue; }
    if (rs.size > 1) { warnings.push(`left out — floor_zone ${z.floor} at ${P(z.x, z.y)} ${z.w}x${z.h} spans rooms ${[...rs].map((r) => `"${r}"`).join(", ")} — a floor zone lies inside one room (give each room its own "floor" instead).`); continue; }
    floorZones.push({ x0: z.x, y0: z.y, x1: z.x + z.w - 1, y1: z.y + z.h - 1, floor: z.floor });
  }
  for (const p of objs) { const { w, h } = fp(p.id); if (p.x < 0 || p.y < 0 || p.x + w > W || p.y + h > H) { errors.push(`"${p.id}" at ${P(p.x, p.y)} (${w}x${h}) is out of the map.`); if (p.src >= 0) badObjects.add(p.src); } }
  const stairSoft: string[] = [];
  // ---- 계단: 칩셋 계단 킷 그대로 — 위로 가는 계단은 3칸 폭 x 3줄(북벽 벽면 두 줄 + 첫 바닥 줄), 남쪽 한 줄이 들어오는 자리(비운 바닥) ----
  {
    const occ = new Map<number, string>();
    for (const p of objs) { const d = S.objects[p.id]; if (d && (d.kind === "hang" || d.kind === "flat" || d.stairs)) continue; if (isDoorPiece(p.id)) continue;
      const { w, h } = fp(p.id); for (let dy = 0; dy < h; dy++) for (let dx = 0; dx < w; dx++) if (inMap(p.x + dx, p.y + dy)) occ.set(idx(p.x + dx, p.y + dy), `"${p.id}"@${P(p.x, p.y)}`); }
    for (const i of railCells) occ.set(i, "a rail");
    const upWhy = (id: string, x: number, y: number, k: number): string | null => {
      const d = S.objects[id]!; const cols = Array.from({ length: d.w }, (_, i) => x + i);
      const badCol = cols.filter((c) => !(A.face[y - 2]?.[c] === 1 && A.face[y - 1]?.[c] === 2 && inMap(c, y - 3) && wallOf[idx(c, y - 3)] === k && A.isFloor(c, y) && !occ.has(idx(c, y))));
      if (badCol.length) return `its ${d.w}x3 kit does not fit: column(s) ${badCol.join(",")} are not [2 face rows of one straight wall at rows ${y - 2},${y - 1}] + [free floor at row ${y}] (no door, corner or furniture in those ${d.w} columns)`;
      const blocked = cols.filter((c) => !A.isFloor(c, y + 1) || occ.has(idx(c, y + 1)) || doorCell.has(idx(c, y + 1)));
      if (blocked.length) return `its entry side (south) is blocked: ${blocked.map((c) => P(c, y + 1) + (occ.has(idx(c, y + 1)) ? ` by ${occ.get(idx(c, y + 1))}` : doorCell.has(idx(c, y + 1)) ? " (a doorway)" : " (not floor)")).join(", ")} — the ${d.w} cells ${P(x, y + 1)}..${P(x + d.w - 1, y + 1)} must stay free walkable floor`;
      return null;
    };
    const upSpots = (id: string, k?: number) => { const out: { x: number; y: number; k: number }[] = [];
      for (let y = 3; y < H - 1; y++) for (let x = 0; x < W; x++) { const kk = wallOf[idx(x, y - 3)]!; if (kk < 0 || (k !== undefined && kk !== k)) continue; if (!upWhy(id, x, y, kk)) out.push({ x, y, k: kk }); }
      return out; };
    const fixedUp = (id: string, x: number, y: number, k?: number): string => {
      let c = k !== undefined ? upSpots(id, k) : []; if (!c.length) c = upSpots(id);
      if (!c.length) return ` No wall in this layout has a free straight ${S.objects[id]!.w}-cell north face with free floor in front: lengthen a room northward or clear a stretch of a north wall.`;
      c.sort((a, b) => Math.abs(a.x - x) + Math.abs(a.y - y) - Math.abs(b.x - x) - Math.abs(b.y - y));
      const f = c[0]!; return ` Fixed call: wall_items entry {"id": "${id}", "wall": "${walls[f.k]!.id}", "x": ${f.x}, "y": ${f.y}} (kit covers ${P(f.x, f.y - 2)}..${P(f.x + S.objects[id]!.w - 1, f.y)}, entry ${P(f.x, f.y + 1)}..${P(f.x + S.objects[id]!.w - 1, f.y + 1)}).`;
    };
    const seen = new Set<number>();
    for (const p of objs) {
      const d = S.objects[p.id]; if (!d?.stairs || seen.has(p.src)) continue;
      if (d.stairs === "up" && d.kind === "wall") {
        const k = p.wall !== undefined ? wallByName.get(p.wall) : undefined;
        if (k === undefined) continue; // 벽 이름이 틀린 것은 위에서 이미 거절했다
        const why = upWhy(p.id, p.x, p.y, k);
        if (why) { seen.add(p.src); errors.push(`"${p.id}" at ${P(p.x, p.y)} on wall "${walls[k]!.id}": ${why}.${fixedUp(p.id, p.x, p.y, k)}`); if (p.src >= 0) badObjects.add(p.src); }
      } else if (d.stairs === "down") {
        const bad = Array.from({ length: d.w }, (_, i) => [p.x + i, p.y + Math.max(1, d.h)] as const).filter(([c, r]) => !inMap(c, r) || !A.isFloor(c, r) || occ.has(idx(c, r)));
        if (bad.length) { seen.add(p.src); errors.push(`"${p.id}" at ${P(p.x, p.y)} is a ${d.w}x${Math.max(1, d.h)} hole in the floor entered from the south: ${bad.map(([c, r]) => P(c, r)).join(" ")} must stay free walkable floor — move it so the row below it is open floor.`); if (p.src >= 0) badObjects.add(p.src); }
      }
    }
    // 방이 계단을 선언했는데 계단이 없다 — 고치기 글(soft): 고치기를 다 쓰면(걸린 계단을 뺀 뒤에도) 경고로 남기고 깐다
    for (const [c, r] of roomOfComp) {
      const want = r.stairs === "up" || r.stairs === "down" ? r.stairs : undefined; if (!want) continue;
      const cells = new Set(comps[c]!);
      const has = objs.some((p) => S.objects[p.id]?.stairs === want && (cells.has(idx(p.x, p.y)) || cells.has(idx(p.x, p.y + 1))));
      if (has) continue;
      const ids = Object.keys(S.objects).filter((id) => S.objects[id]!.stairs === want);
      if (!ids.length) continue;
      if (want === "up") {
        const id = ids.find((i) => i.includes("wood")) ?? ids[0]!;
        const spots = upSpots(id).filter((s) => cells.has(idx(s.x, s.y)));
        const xs = comps[c]!.map((i) => i % W), ys = comps[c]!.map((i) => Math.floor(i / W));
        stairSoft.push(`room "${r.id}" says "stairs": "up" but has no stairs up (${ids.map((i) => `"${i}"`).join(" / ")}, a ${S.objects[id]!.w}x3 kit on a north wall, in "wall_items").${spots.length ? fixedUp(id, spots[0]!.x, spots[0]!.y, spots[0]!.k) : fixedUp(id, Math.round((Math.min(...xs) + Math.max(...xs)) / 2), Math.max(...ys))}`);
      } else stairSoft.push(`room "${r.id}" says "stairs": "down" but has no stairs down (${ids.map((i) => `"${i}" ${S.objects[i]!.w}x${Math.max(1, S.objects[i]!.h)}`).join(", ")} in "objects", with free floor on the row below it).`);
    }
  }
  const objectsOut = objs.map((p) => ({ id: p.id, x: p.x, y: p.y, ...(p.purpose ? { purpose: p.purpose } : {}), region: roomIdAt(p.x, p.y + fp(p.id).h - 1) ?? roomIdAt(p.x, p.y) }));
  if (errors.length || unknownLines.length) return out({ objects: objectsOut, sources: srcList.map((x) => x.o) });

  // ---- 바닥 구역: 방 바닥, 벽면 재질 = 위 벽의 재질 ----
  const zones: { x0: number; y0: number; x1: number; y1: number; floor?: string; wall?: string }[] = [];
  const roomAt = new Int32Array(W * H).fill(-1);
  roomList.forEach(([c], k) => { for (const i of comps[c]!) roomAt[i] = k; });
  for (const d of doors) for (const i of d.cells) {
    const x = i % W, y = (i - x) / W; const nb = d.vertical ? idx(x + 1, y) : idx(x, y + 1);
    roomAt[i] = roomAt[nb]! >= 0 ? roomAt[nb]! : roomAt[d.vertical ? idx(x - 1, y) : idx(x, y - 1)]!;
  }
  for (const p of allOuterPortals) {
    const rk = roomAt[p.roomCell]!;
    for (const ci of p.cells) roomAt[ci] = rk;
    for (const ps of p.passages) if (roomAt[idx(ps.x, ps.y)]! < 0) roomAt[idx(ps.x, ps.y)] = rk;
  }
  for (let y = 0; y < H; y++) { let x = 0; while (x < W) { const k = roomAt[idx(x, y)]!; let x1 = x; while (x1 + 1 < W && roomAt[idx(x1 + 1, y)] === k) x1++; if (k >= 0) zones.push({ x0: x, y0: y, x1, y1: y, floor: roomList[k]![1].floor }); x = x1 + 1; } }
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (A.face[y]![x]) { const k = wallAbove(x, y); if (k >= 0) zones.push({ x0: x, y0: y, x1: x, y1: y, wall: walls[k]!.material }); }
  zones.push(...floorZones);

  // 북쪽 외벽 출구만 상단 2줄(y=0,1)을 열린 바닥 통로로 그린다 — 세로 칸막이 문과 서/동 외벽 출구는 위 2줄을 3/4 시점 남향 벽면(face=1,2)으로 유지해
  // 천장 캡 바로 아래 벽면 없이 바닥이 뚫리는 투시 깨짐을 막는다.
  const passages = allOuterPortals.filter((p) => p.side === "north").flatMap((p) => p.passages);
  const southExitPortal = allOuterPortals.find((p) => p.side === "south");
  const exitWidth = southExitPortal ? southExitPortal.width : 0;
  const input: HandInteriorInput = { plan, floor: roomList[0]![1].floor, wall: ow.material, exitWidth, zones, objects: objs.map(({ id, x, y }) => ({ id, x, y })), lines, ...(daises.length ? { daises } : {}), start: mainPortal.start, ...(passages.length ? { passages } : {}), strictVisualOverlap: true };
  const built = buildHandInteriorLayers(input, tileset, S);
  const EN: Record<string, string> = {
    overlap: "two pieces overlap visually or on the floor — move one apart (leave 1-2 rows north of tall ^1/^2 pieces clear, and do not hang wall items over tall wall furniture)",
    "not-on-floor": "this footprint cell is not walkable floor (it is wall, or one of the 2 face rows under a wall)",
    "hang-not-on-face": "wall-mounted piece is not on the upper face row",
    "wall-piece-needs-face": "against-wall piece must stand on the first floor row right below a 2-row wall face",
    "stairs-not-at-wall": "stairs up must stand on the first floor row right below a north wall face",
    "table-one-row": "counter/kcounter can only be 1 row tall",
    "out-of-bounds": "piece art goes out of the map",
    "no-entrance": "the entrance cell is blocked",
    "stair-entrance-blocked": "the stairs' front cell is blocked or not floor",
    "travel-landing-unreached": "the cell in front of the stairs cannot be reached",
  };
  const hits = (x?: number, y?: number) => x === undefined || y === undefined ? [] : objs.filter((p) => { const { w, h } = fp(p.id); return x >= p.x && x < p.x + w && y >= p.y && y < p.y + h; });
  const visualHits = (x?: number, y?: number) => x === undefined || y === undefined ? [] : objs.filter((p) => {
    const d = S.objects[p.id];
    if (d?.cells?.length) {
      if (d.kind === "flat") return false;
      const lift = d.kind === "wall" && d.h === 1 && d.cells.every(([, dy]) => dy <= 0) && (d.use?.includes("travel") || Boolean(d.stairs)) ? 1 : 0;
      return d.cells.some(([dx, dy]) => p.x + dx === x && p.y + dy - lift === y);
    }
    const { w, h } = fp(p.id);
    const s = SIZED.exec(p.id);
    const upRows = s && S.tables[s[1]!] ? Math.ceil((S.tables[s[1]!]!.up ?? 0) / 16) : 0;
    return x >= p.x && x < p.x + w && y >= p.y - upRows && y < p.y + h;
  });
  const who = (x?: number, y?: number) => {
    const h = visualHits(x, y);
    const list = h.length ? h : hits(x, y);
    return list.length ? ` [${list.map((p) => `"${p.id}"@${P(p.x, p.y)}`).join(", ")}]` : "";
  };
  const stuck: string[] = [];
  for (const i of built.issues) {
    const at = i.x !== undefined ? ` at ${P(i.x, i.y!)}` : "";
    if (i.severity === "error") {
      errors.push((EN[i.code] ?? i.code) + at + who(i.x, i.y));
      const offender = i.offenderIndex !== undefined ? objs[i.offenderIndex] : undefined;
      if (offender && offender.src >= 0) {
        badObjects.add(offender.src);
      } else {
        const list = visualHits(i.x, i.y);
        for (const p of (list.length ? list : hits(i.x, i.y))) if (p.src >= 0) badObjects.add(p.src);
      }
    }
    else if (i.code === "unreachable-piece") {
      const piece = hits(i.x, i.y)[0];
      stuck.push(piece ? `"${piece.id}"@${P(piece.x, piece.y)}` : i.x !== undefined && i.y !== undefined ? `a table @${P(i.x, i.y)}` : `a piece${at}${who(i.x, i.y)}`);
    }
    else if (i.code === "too-many-layers") warnings.push(`too many stacked pieces${at}${who(i.x, i.y)}`);
  }
  if (stuck.length) warnings.push(`${stuck.length} piece${stuck.length === 1 ? " has" : "s have"} no free side you can walk up to (each needs one reachable floor cell beside it — a seat beside it counts): ${stuck.slice(0, 12).join(", ")}${stuck.length > 12 ? ", …" : ""}.`);
  // 방마다 입구에서 닿아야 한다(문짝은 지나갈 수 있는 문으로 친다)
  const block = new Uint8Array(W * H);
  for (const p of objs) { const d = S.objects[p.id]; if (d && (d.kind === "hang" || d.kind === "flat")) continue; if (isDoorPiece(p.id)) continue;
    const { w, h } = fp(p.id); for (let dy = 0; dy < h; dy++) for (let dx = 0; dx < w; dx++) if (inMap(p.x + dx, p.y + dy)) block[idx(p.x + dx, p.y + dy)] = 1; }
  for (const i of railCells) block[i] = 1;
  const outerWalkSet = new Set<number>([
    ...allOuterPortals.flatMap((p) => p.start.map((s) => idx(s.x, s.y))),
    ...allOuterPortals.filter((p) => p.side === "north").flatMap((p) => p.passages.map((ps) => idx(ps.x, ps.y))),
  ]);
  const isWalkableForBfs = (x: number, y: number): boolean => A.isFloor(x, y) || outerWalkSet.has(idx(x, y));
  const seen = new Uint8Array(W * H);
  { const q = mainPortal.start.map((s) => idx(s.x, s.y)); for (const si of q) seen[si] = 1;
    while (q.length) { const i = q.pop()!, x = i % W, y = (i - x) / W;
      for (const [dx, dy] of N4) { const X = x + dx, Y = y + dy; const j = idx(X, Y); if (inMap(X, Y) && !seen[j] && isWalkableForBfs(X, Y) && !block[j]) { seen[j] = 1; q.push(j); } } } }
  // 닿지 않는 방: 입구 쪽에서 그 방까지 가장 적게 막힌 길(0-1 BFS, 막힌 칸 = 1)을 찾아 그 길을 막는 기물·난간을 이름으로 짚는다.
  // 왜(2026-11-04 조수 대조 B1 Argon): 가로 벽 문은 북벽 아래 벽면 두 줄을 지나 드나드는데, 그 줄 끝 (5,11) 의 화로가 감방 문 앞을 막았고
  // 거절 글은 「문 곁 칸을 비워라」뿐이라 무엇을 옮길지 몰라 감방을 끝내 못 지었다.
  const blockerHint = (target: readonly number[]): string => {
    const goal = new Set(target);
    const dist = new Int32Array(W * H).fill(-1), from = new Int32Array(W * H).fill(-1);
    const dq: number[] = [];
    for (let i = 0; i < W * H; i++) if (seen[i]) { dist[i] = 0; dq.push(i); }
    let hit = -1;
    for (let head = 0; head < dq.length; head++) {
      const i = dq[head]!; if (goal.has(i)) { hit = i; break; }
      const x = i % W, y = (i - x) / W;
      for (const [dx, dy] of N4) {
        const X = x + dx, Y = y + dy; if (!inMap(X, Y) || !A.isFloor(X, Y)) continue;
        const j = idx(X, Y), nd = dist[i]! + (block[j] ? 1 : 0);
        if (dist[j]! >= 0 && dist[j]! <= nd) continue;
        dist[j] = nd; from[j] = i; dq.push(j);
      }
      dq.sort((a, b) => dist[a]! - dist[b]!);
    }
    if (hit < 0) return "";
    const names: string[] = [];
    for (let i = hit; i >= 0 && !seen[i]; i = from[i]!) {
      if (!block[i]) continue;
      const x = i % W, y = (i - x) / W;
      for (const p of hits(x, y)) if (p.src >= 0) badObjects.add(p.src);   // 길을 막은 기물은 빼고 깔 수 있다(짓는 쪽이 빼 보고 닿으면 깐다 — 무엇을 뺐는지 알린다)
      const h = hits(x, y).map((p) => `"${p.id}"@${P(p.x, p.y)}`);
      names.push(h.length ? h.join(", ") : railCells.has(i) ? `rail cell ${P(x, y)}` : P(x, y));
    }
    return names.length ? ` The shortest way in is blocked by ${[...new Set(names)].join(", ")} — move or remove ${names.length === 1 ? "it" : "them"} (a doorway in a horizontal wall is entered through the 2 face rows under that wall, so the floor cell right after them must stay free too).` : "";
  };
  const roomsOut: WallsRoomOut[] = [];
  for (const [c, r] of roomList) {
    const fl = comps[c]!.filter((i) => A.isFloor(i % W, Math.floor(i / W)));
    // 코드가 이름 붙인 주머니(문 없는 닫힌 공간)는 닿지 않아도 게임을 깨지 않는다 — 알리기만 한다. 모델이 이름 붙인 방이 닿지 않으면 거절한다(문이 안 닿음).
    if (!fl.some((i) => seen[i]) && autoRooms.has(r.id)) warnings.push(`room "${r.id}" (an unlabelled pocket) has no door — it stays closed off.`);
    else if (!fl.some((i) => seen[i])) errors.push(`room "${r.id}" cannot be reached from the entrance — give it a door, and keep the doorway and the cell on each side of it free of furniture.${blockerHint(fl)}`);
    const xs = comps[c]!.map((i) => i % W), ys = comps[c]!.map((i) => Math.floor(i / W));
    const x0 = Math.min(...xs), y0 = Math.min(...ys);
    roomsOut.push({ id: r.id, x: x0, y: y0, w: Math.max(...xs) - x0 + 1, h: Math.max(...ys) - y0 + 1, cells: comps[c]!.length, floor: r.floor,
      ...(r.purpose ? { purpose: String(r.purpose).slice(0, 60) } : {}), ...(r.role ? { role: String(r.role) } : {}), ...(r.landmark ? { landmark: r.landmark } : {}), ...(r.stairs ? { stairs: r.stairs } : {}) });
  }
  if (lmRaw && built.issues.some((i) => i.code === "unreachable-piece" && hits(i.x, i.y).some((p) => p.src === 0))) warnings.push(`landmark "${lmRaw.id}" at ${P(lmRaw.x, lmRaw.y)} has no reachable free side — clear a cell next to it that connects to the entrance (review_layout).`);
  // 닿지 않는 바닥 8칸 이상은 고칠 말(bbox-walls-5: 가구·난간이 방 한쪽을 막아 플레이어가 못 들어갔다), 그 아래는 알림.
  // 문짝(잠긴 문·쇠창살 문)은 지나갈 수 있는 문으로 친다 — 위 seen 과 같은 규칙(감방 안을 «닿지 않는다»고 하지 않게).
  const unreachedSoft: string[] = [];
  const cut: { x: number; y: number }[] = [];
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (A.isFloor(x, y) && !block[idx(x, y)] && !seen[idx(x, y)] && !outside[idx(x, y)]) cut.push({ x, y });
  if (cut.length >= 8) unreachedSoft.push(`${cut.length} floor cells cannot be reached from the entrance (e.g. ${cut.slice(0, 6).map((c) => P(c.x, c.y)).join(" ")}) — furniture or a rail closes them off. Open a path (move the pieces that block it), or move the walls in so that floor is not inside the room.`);
  else if (cut.length) warnings.push(`${cut.length} floor cells are not reachable from the entrance (e.g. ${cut.slice(0, 6).map((c) => P(c.x, c.y)).join(" ")}) — furniture blocks the way.`);
  const compRoom = (i: number) => { const c = comp[i]!; return c >= 0 ? roomOfComp.get(c)?.id : undefined; };
  // ---- 공간 검사(빈 바닥·큰 빈 사각형·복도 폭·큰 방 채움·깔개 상한·방 크기 위계) — 구조가 맞을 때만, 고치기 글은 soft 로 ----
  let soft: string[] = [], notes: string[] = [], space: LayoutCheck["space"], requiredOut: RequiredResult[] | undefined;
  if (!errors.length) {
    const roomIdx = new Map<string, number>(); roomList.forEach(([c, r]) => roomIdx.set(r.id, c));
    const rugs = new Map<string, number>(), pieces = new Map<string, number>();
    for (const cp of Array.isArray(L.carpets) ? L.carpets : []) { const id = num(cp?.x) && num(cp?.y) && inMap(cp.x, cp.y) ? compRoom(idx(cp.x, cp.y)) : undefined; if (id) rugs.set(id, (rugs.get(id) ?? 0) + 1); }
    for (const p of objs) {
      const d = S.objects[p.id]; const id = roomIdAt(p.x, p.y + fp(p.id).h - 1) ?? roomIdAt(p.x, p.y); if (!id) continue;
      if (d?.kind === "flat") { const low = p.id.toLowerCase(); if (low.includes("rug") || low.includes("runner") || low.includes("carpet")) rugs.set(id, (rugs.get(id) ?? 0) + 1); continue; }
      if (d?.kind === "hang" || isDoorPiece(p.id)) continue;
      pieces.set(id, (pieces.get(id) ?? 0) + 1);
    }
    const portals = [...doorCell, idx(ent.x, ent.y)];
    for (const p of objs) { const d = S.objects[p.id]; if (d?.stairs === "up") for (let c = 0; c < d.w; c++) portals.push(idx(p.x + c, p.y + 1)); else if (d?.stairs === "down") for (let c = 0; c < d.w; c++) portals.push(idx(p.x + c, p.y + Math.max(1, d.h))); }
    const spaceRooms = roomList.map(([c, r]) => {
      const ws = new Set<string>();
      for (const i of comps[c]!) { const x = i % W, y = (i - x) / W; for (const [dx, dy] of N4) { const X = x + dx, Y = y + dy; if (inMap(X, Y) && wallOf[idx(X, Y)]! >= 0 && !doorCell.has(idx(X, Y))) ws.add(walls[wallOf[idx(X, Y)]!]!.id); } }
      return { id: r.id, cells: comps[c]!, ...(r.purpose ? { purpose: String(r.purpose) } : {}), ...(r.role ? { role: String(r.role) } : {}), ...(r.repeat ? { repeat: true } : {}), walls: [...ws] };
    });
    const res = spaceChecks({ W, H, isFloor: A.isFloor, block, dais: daisCell, rooms: spaceRooms, portals, rugs, pieces });
    // 바닥 재질(다다미 통짜·외톨이 칸·재질 수), 요청 물건, 다양성·감방 앞 — interiorRoomChecks.ts
    const floorAt = (i: number): string | null => { const x = i % W, y = (i - x) / W; if (!A.isFloor(x, y)) return null; let f: string | null = null; for (const z of zones) if (z.floor && z.x0 <= x && x <= z.x1 && z.y0 <= y && y <= z.y1) f = z.floor; return f; };
    const fl = floorChecks(W, H, floorAt, roomList.map(([c, r]) => ({ id: r.id, floorCells: comps[c]!.filter((i) => A.isFloor(i % W, Math.floor(i / W))), ...(r.jo !== undefined ? { jo: r.jo } : {}) })), S);
    // 요청 물건은 기물뿐 아니라 깔개·난간·단으로도 놓인다 — «붉은 융단» 을 carpets 에 깔았는데 «rug red 를 놓지 않았다» 로 알현실이 네 번 거절됐다(2026-11-11 map-vqa 깔기 throne-room).
    const laidIds = [...objs.map((p) => p.id), ...[L.carpets, L.rails, L.daises].flatMap((list) => (Array.isArray(list) ? list : []).map((e) => String((e as { id?: unknown })?.id ?? ""))).filter(Boolean)];
    const req = requiredCheck(L.required, laidIds, S);
    requiredOut = req.results;
    const byRoom = new Map<string, string[]>();
    for (const p of objs) { const d = S.objects[p.id]; if (isDoorPiece(p.id) || d?.kind === "flat") continue; const id = roomIdAt(p.x, p.y + fp(p.id).h - 1) ?? roomIdAt(p.x, d?.kind === "hang" ? p.y + 2 : p.y); if (id) byRoom.set(id, [...(byRoom.get(id) ?? []), p.id]); }
    const vr = varietyNotes(roomList.map(([, r]) => ({ id: r.id, ...(r.purpose ? { purpose: String(r.purpose) } : {}), ...(r.repeat ? { repeat: true } : {}), pieces: byRoom.get(r.id) ?? [] })), S);
    // 감방 앞: 가로 벽 문의 쇠창살 문짝 또는 bars 난간이 방에 맞닿아야 한다
    const barred = (cells: Set<number>) => doors.some((d) => d.piece && (d.piece.includes("iron gate") || d.piece.includes("bars")) && d.cells.some((j) => near(cells, j))) || [...railCells].some((j) => near(cells, j) && lines.some((l) => l.id === "bars" && l.cells?.some((c) => idx(c.x, c.y) === j)));
    const near = (cells: Set<number>, j: number) => { const x = j % W, y = (j - x) / W; return ([[0, 0], [1, 0], [-1, 0], [0, 1], [0, -1]] as const).some(([dx, dy]) => inMap(x + dx, y + dy) && cells.has(idx(x + dx, y + dy))); };
    let barredN = 0, openN = 0; const cellNotes: string[] = [];
    for (const [c, r] of roomList) if (isPrisonCell({ id: r.id, ...(r.purpose ? { purpose: String(r.purpose) } : {}) })) { if (barred(new Set(comps[c]!))) barredN++; else { openN++; cellNotes.push(cellFrontNote(r.id)); } }
    // 공간·바닥 문제(빈 바닥·성긴 방·깔개 상한·바닥 재질)는 짓기를 막지 않는다 — 깐 뒤 그림을 보며 자기 검토 바퀴에서 고친다. 막는 것은 문·계단·닿지 않는 바닥·요청 물건뿐이다.
    // 전에는 고치기 두 번 동안 거절해, 싼 모델의 실내 첫 짓기 12번 중 10번이 거절로 시작했고 그 뒤 고치기 고리에서 장소가 서지 못한 판이 나왔다(2026-11-11 map-vqa 깔기 weapon-shop 0장).
    const open = [...res.problems, ...fl.problems].map((p) => `open (the room is laid; fix it in a review_layout round) — ${p}`);
    // 외곽 ㅁ자 단순 직사각형 검사: 큰/다중 방 실내가 4꼭짓점 네모 외곽이고 stub 알코브도 없으면 review_layout 개선 항목으로 알린다.
    let owMinX = W, owMaxX = -1, owMinY = H, owMaxY = -1, filledArea = 0;
    for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) if (!outside[idx(x, y)]) {
      filledArea++; owMinX = Math.min(owMinX, x); owMaxX = Math.max(owMaxX, x); owMinY = Math.min(owMinY, y); owMaxY = Math.max(owMaxY, y);
    }
    const boxArea = owMaxX >= owMinX ? (owMaxX - owMinX + 1) * (owMaxY - owMinY + 1) : 0;
    const hasStubAlcove = walls.some((w) => !w.outer && w.stub);
    if (interiorN >= 110 && boxArea > 0 && filledArea === boxArea && !hasStubAlcove) {
      open.push("open (architecture — fix in review_layout) — outer_wall is a plain 4-corner rectangle (ㅁ) with no notches or stub alcoves. Reshape outer_wall into an L/T/U/stepped-foyer silhouette (6–10 vertices) or add a stub:true alcove.");
    }
    // 같은 방 안에 동일 히어로/벽붙이 가구 복제 경고
    const HERO_DUP_RE = /fireplace|bookcase|bookshelf|organ|throne|altar|sideboard|backbar|clock|desk|hearth|stove|counter/iu;
    for (const [rid, pids] of byRoom) {
      const counts = new Map<string, number>();
      for (const pid of pids) if (HERO_DUP_RE.test(pid)) counts.set(pid, (counts.get(pid) ?? 0) + 1);
      for (const [pid, cnt] of counts) if (cnt >= 2) {
        open.push(`open (duplication — fix in review_layout) — room "${rid}" repeats identical hero/wall piece "${pid}" ×${cnt}; replace duplicates with distinct pieces from find_pieces.`);
      }
    }
    soft = [...doorSoft, ...stairSoft, ...unreachedSoft, ...req.problems]; notes = [...open, ...res.notes, ...fl.notes, ...vr.notes, ...cellNotes];
    space = { emptyPct: res.emptyPct, roomCV: res.roomCV, rooms: res.rooms, islands: fl.islands, tatamiMats: fl.tatamiMats, distinctPerRoom: vr.distinctPerRoom, repetition: vr.repetition, cellFronts: { barred: barredN, open: openN }, daises: daises.length };
  }
  const connections = doors.flatMap((d) => { const a = compRoom(d.a), b = compRoom(d.b); return a && b && a !== b ? [{ a, b, type: "door" }] : []; });
  return { errors, warnings: [...warnings, ...notes], soft, ...(space ? { space } : {}), ...(requiredOut?.length ? { required: requiredOut } : {}), badObjects, input, built, objects: objectsOut, sources: srcList.map((x) => x.o), rooms: roomsOut, connections, entranceRoom: compRoom(mainPortal.roomCell) };
}
