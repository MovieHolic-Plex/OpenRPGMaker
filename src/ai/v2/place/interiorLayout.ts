// 실내 칸 배치(layout) 길 — 모델이 칸 단위 배치 JSON(맵 크기·방 사각형·문 틈·입구·깔개·단·기물, 랜드마크 먼저)을 쓰고 코드는 그대로 깐다.
//
// 왜(2026-10-30 bbox-room 실험, agent/bbox-room scripts/experiments/bbox-room): 영어 칩셋 목록 + 칸 배치 JSON 을 받은 모델이 기준 방 대비
// Opus 판정 16승 6무/28(57%), terra 7승 3무/14 — 방 그래프·구역 설계 길(3회차 5/52)보다 훨씬 강했다. 원칙은 같다: 모델이 모든 칸을 설계하고,
// 코드는 실행·검증만 한다(가구·방 수·배치를 고르지 않는다). 검증 실패는 영어 Rejected / You sent / Fixed call 로 돌려보낸다(고치기 두 번까지).
// 실행은 build_hand_interior_room(plan·zones·objects·lines·daises·start)을 거쳐 buildHandInteriorLayers 가 한다.
// 모델이 받는 글은 모두 영어다(2026-10-30 사용자 결정).
import { buildHandInteriorLayers, type HandInteriorInput, type HandInteriorLayers, type HandInteriorSpec } from "@/editor/handInterior/builder";
import type { TilesetDef } from "@/project/types";
import { checkWallLayout, type WallsLayoutFields, type WallsRoomOut } from "./interiorWalls";
import { carpetMiss, knownObject, LAYOUT_REJECTION_MAX, unknownWordLines } from "./unknownWords";

interface LayoutRect { readonly x: number; readonly y: number; readonly w: number; readonly h: number }
export interface LayoutRegion extends LayoutRect { readonly id: string; readonly floor: string; readonly wall: string; readonly purpose?: string; readonly role?: string; readonly landmark?: string; readonly stairs?: string }
export interface LayoutObject { readonly id: string; readonly x: number; readonly y: number; readonly repeat?: { readonly count?: number; readonly dx?: number; readonly dy?: number }; readonly purpose?: string }
/** 두 형식: 벽 우선(outer_wall·walls·doors·rooms·wall_items — 정본, interiorWalls.ts) 또는 사각형 영역(regions·openings). */
export interface InteriorLayout extends WallsLayoutFields {
  readonly map: { readonly w: number; readonly h: number };
  readonly landmark?: LayoutObject & { readonly wall?: string };
  readonly regions?: readonly LayoutRegion[];
  readonly openings?: readonly (LayoutRect & { readonly purpose?: string })[];
  readonly entrance: { readonly x: number; readonly y: number; readonly width?: number };
  readonly carpets?: readonly (LayoutRect & { readonly id: string; readonly purpose?: string })[];
  readonly daises?: readonly (LayoutRect & { readonly id: string })[];
  readonly objects?: readonly LayoutObject[];
}

const RULE: Record<string, string> = { floor: "f", wall: "w", hang: "h", flat: "d" };
const SIZED = /^([a-z]+) (\d+)x(\d+)$/u;

/** 칩셋 목록(영어, 짧게) — 범주별로 `id WxH k[^N]`. k: f 바닥에 서서 막음 · w 북벽 벽면 바로 아래 첫 바닥 줄 · h 벽면 윗줄(걸이) · d 밟는 바닥 무늬. ^N = 그림이 N칸 위로 솟음. */
export function layoutCatalog(S: HandInteriorSpec, opts: { categories?: readonly string[]; limit?: number } = {}): string {
  const by = new Map<string, string[]>();
  const tableKind = new Map<string, string>();
  for (const [id, o] of Object.entries(S.objects)) {
    if (o.kind === "door" || o.kind === "sidedoor") continue;
    if (opts.categories && !opts.categories.includes(o.category)) continue;
    const up = Math.round((o.up ?? 0) / 16);
    const k = `${o.stairs ? `s${o.stairs === "up" ? "u" : "d"}` : RULE[o.kind] ?? "f"}${up > 0 ? `^${up}` : ""}`;
    // 크기 표(dining 2x1 …)의 구운 크기들은 «sized tables» 줄이 한 번에 말한다 — 크기마다 다시 싣지 않는다(놓는 법은 그 줄에 붙인다).
    const sized = /^(\S+) \d+x\d+$/u.exec(id)?.[1];
    if (sized && S.tables[sized]) { tableKind.set(sized, k); continue; }
    const entry = `${id} ${o.w}x${Math.max(1, o.h)} ${k}`;
    (by.get(o.category) ?? by.set(o.category, []).get(o.category)!).push(entry);
  }
  const groups = [...by.entries()].sort((a, b) => b[1].length - a[1].length);
  const lines = groups.map(([c, ids]) => `${c} (${ids.length}): ${ids.slice(0, opts.limit ?? 999).join(", ")}`);
  const total = groups.reduce((n, [, ids]) => n + ids.length, 0);
  const doorEntries = Object.entries(S.objects)
    .filter(([, o]) => o.kind === "door")
    .map(([id, o]) => `${id} (${Math.max(1, o.w)}w)`);
  const sizedKeys = Object.keys(S.tables), carpetKeys = Object.keys(S.lines).filter((k) => S.lines[k]!.kind === "flat"), daisKeys = Object.keys(S.daises ?? {});
  return [
    `floors: ${Object.keys(S.floors).join(", ")}`,
    `walls: ${Object.keys(S.walls).join(", ")}`,
    ...(doorEntries.length ? [`doors (horizontal-wall doors[].piece — pick 1w single door for toilets/closets/small/utility rooms, 2w wide/double door for main rooms/halls/classrooms/lobbies): ${doorEntries.join(", ")}`] : []),
    // 표에 없는 갈래의 줄은 내지 않는다 — 빈 목록에 붙은 예(«dining 3x2»)를 모델이 그대로 써서 거절됐다(2026-11-15 r6 은행, 버들항 표: 크기 탁자·사각 깔개 없음).
    ...(sizedKeys.length ? [`sized tables (any WxH in the id, e.g. "dining 3x2"; counter/kcounter are 1 row; kind letter as for objects): ${Object.entries(S.tables).map(([k, t]) => `${k}${t.oneRow ? "(1 row)" : ""}${tableKind.has(k) ? ` ${tableKind.get(k)}` : ""}`).join(", ")}`] : []),
    ...(carpetKeys.length ? [`carpets (any rect, walkable): ${carpetKeys.join(", ")}`] : []),
    ...(daisKeys.length ? [`daises (any rect, walkable raised platform): ${daisKeys.join(", ")}`] : []),
    ...(!sizedKeys.length || !carpetKeys.length ? [`not in this chipset: ${[...(sizedKeys.length ? [] : ["sized tables (ids with WxH)"]), ...(carpetKeys.length ? [] : ["rect carpets"])].join(", ")} — tables and rugs are whole pieces in objects below`] : []),
    `objects — ${total} pieces in ${groups.length} categories, grouped as category (count): id WxH kind (f = stands on floor, blocks walking · w = against the north wall, on the first floor row under a wall face · h = wall-mounted, on the UPPER wall-face row · d = walkable floor decal · su/sd = stairs up/down: su is a 3-wide x 3-tall kit on a north wall with free floor south of it, sd a hole in the floor entered from the south · ^N = art N cells taller, drawn upward). Use the whole list, not only the suggested slice: find_pieces(category, tags) returns every piece of a category (or matching words) with its placement and the rooms it is used in.`,
    ...lines,
  ].join("\n");
}

/** 벽 우선 형식(정본) — 모델에게 보이는 글(영어). bbox-walls run.py 의 규칙을 옮겼다. */
export const LAYOUT_FORMAT = `{"map":{"w":W,"h":H},
 "landmark":{"id":"<catalog id>","x":X,"y":Y,"wall":"<wall id, only for a wall piece>","purpose":"..."},
 "outer_wall":{"material":"<wall id>","path":[[x,y],...]},
 "walls":[{"id":"w_kitchen","material":"<wall id>","thickness":1,"path":[[x,y],[x,y]],"purpose":"..."}],
 "doors":[{"wall":"w_kitchen","x":X,"y":Y,"width":1,"piece":null,"purpose":"..."}],
 "entrance":{"x":X,"y":Y,"width":2},
 "rooms":[{"id":"hall","at":[x,y],"floor":"<floor id>","purpose":"...","role":"main|side|corridor|stairs","stairs":"up|down|none","repeat":false,"jo":N}],
 "floor_zones":[{"floor":"<floor id>","x":X,"y":Y,"w":W,"h":H,"purpose":"..."}], "daises":[{"id":"<dais id>","x":X,"y":Y,"w":W,"h":H}],
 "wall_items":[{"id":"<catalog id>","wall":"outer","x":X,"y":Y,"purpose":"..."}],
 "objects":[{"id":"<catalog id>","x":X,"y":Y,"repeat":{"count":2,"dx":3,"dy":0},"purpose":"..."}],
 "carpets":[{"id":"<carpet id>","x":X,"y":Y,"w":W,"h":H}], "rails":[{"id":"bars","path":[[x,y],[x,y]]}],
 "required":[{"ask":"<a thing the request names>","ids":["<catalog ids you placed for it>"]}]}`;

export const LAYOUT_GRID_RULES = [
  "Cells are 16px, x to the right, y down, origin top-left. A wall is a line of solid cells (seen from above as a dark cap).",
  "A wall shows a FACE only on its SOUTH side: the 2 cells directly below any wall cell are wall face (drawn as wall, not walkable), so a room's floor starts 3 rows below its north wall cell (wall on row 6 → face rows 7–8 → floor from row 9). Vertical walls and the building's south side show only the cap; nothing hangs on them.",
  "wall_items: wall-mounted pieces (h: windows, shelves, signs, pictures) hang on the UPPER face row y = wall row + 1; against-wall pieces (w: fireplace, bookshelves, beds, cupboards, stairs up, kitchen range) stand on y = wall row + 3. Each names its \"wall\". Windows only on the outer wall.",
  "outer_wall: a closed ring of corner points (straight segments, back to the first point) around the whole building; outside it is void. ★ DO NOT default to a flat 4-corner rectangle (ㅁ) for multi-room or grand interiors! Carve a real architectural silhouette — L-shape, T-shape, U-shape, stepped side wing, or recessed entrance foyer (6–10 vertices), e.g. [[0,0],[16,0],[16,4],[23,4],[23,15],[5,15],[5,12],[0,12],[0,0]]. Only tiny 1-room huts/closets should be a plain rectangle.",
  "walls: partitions, each a path of corner points, thickness 1 (or 2), a material. A partition runs from wall to wall (both ends touch another wall or the ring) so every room is closed; \"stub\": true allows a freestanding wing wall / fireplace alcove / bar partition (for a vertical stub, connect its bottom end cleanly into the south wall or stop at least 3 rows above the south wall — never leave a 1-2 cell vertical gap).",
  "doors: {wall, x, y, width?, piece?} on a partition wall OR a secondary exterior exit on wall:\"outer\" (e.g., back garden door, side terrace door). Horizontal wall: 1-cell or 2-cell gap (\"width\" auto-matches \"piece\" width: 1 for 1w single doors, 2 for 2w wide/double doors; 2–3 allowed for open arches). Vertical wall: (x,y..y+width-1) are walkable floor rows (width 1..3, default 1 — use width:2 for wide side archways!), and (x,y-2),(x,y-1) above them must also be cells of that wall (they automatically draw the 2-row 3/4 wall face above the opening). Optional \"piece\": any door id listed in the catalog's doors line or \"locked door\" | \"iron gate\" | \"iron gate open\" — horizontal-wall doors only.",
  "entrance: the main doorway on ANY side of outer_wall — south (horizontal, width 1..3, flush OR on a recessed porch notch), west or east (vertical side entry: walkable rows y..y+width-1 where width is 1..2 — prefer width:2 for grand side foyers — and (x,y-2),(x,y-1) above them on outer_wall draw the 2-row 3/4 wall face; keep the adjacent interior column at x=1 or W-2 open floor for y..y+width-1), or north (horizontal back/courtyard entry, width 1..3, with at least 3 interior rows south of it). Pick the side and width (e.g., width:2 for grand halls/inns, west/east side entry for L-shaped studies/lounges) that creates the most compelling architectural approach — do NOT always default to a tiny 1-cell south-center hole!",
  "rooms: every space closed by walls needs exactly one entry {id, at:[x,y] any cell inside, floor, purpose}; two labels in one space means a wall is not closed.",
  "objects: floor pieces, x,y = top-left of the footprint, optional repeat {count,dx,dy}. Footprints must not overlap and must be on floor cells (not face rows). Keep every doorway and the cells in front of it free so every room and the landmark are reachable from the entrance. Tall art (^1/^2) draws 1–2 rows UPWARD: leave those north rows clear of other standing pieces, and NEVER hang a wall item (h) on wall-face rows already covered by a tall wall piece (w ^1/^2). Carpets and decals are walkable.",
  "landmark: the one big piece the place is built around, written once (it may also appear in objects/wall_items at the same x,y — counted once).",
  "Stairs up (su) are a KIT 3 wide x 3 tall: they cover the 2 face rows of a NORTH wall plus the first floor row under it. Put them in wall_items with that wall, x,y = the LEFT cell of the floor row (y = wall row + 3); all 3 columns must be under one straight stretch of that wall (no door or corner), and the 3 cells south of them (y+1) must stay free floor — that is where the player walks in. Stairs down (sd) are a hole in the floor (WxH as listed) entered from the south: keep the row under them free. A room with \"stairs\": \"up\"|\"down\" must contain those stairs.",
  "Size each room to its content. Empty floor = a floor cell with nothing on it or next to it (wall, face, furniture). Laid, but listed as open work for your review_layout rounds: an empty area of 3x4 or more off the door-to-door walkways, over 25% of a room's floor empty, a hall of 80+ floor cells with under 20% of its off-walkway floor furnished, a room of 30+ floor cells (corridors aside) under 0.12 standing pieces per floor cell (0.08 from 60 cells, 0.06 from 100). Walkways (shortest paths between doors, entrance and stair entries, 3 cells wide) are never counted as empty. Rugs, carpets and decals do not count as furnishing; at most 1 rug per room (2 in a room of 150+ floor cells). Fix an empty room by moving its walls in or by adding a purposeful group of standing pieces.",
  "Size rooms by importance: main hall > dining or drawing room > bedrooms > closets and storage. Rooms of the same size side by side should be truly repeated rooms (guest rooms, cells — mark them \"repeat\": true).",
  "Shape important rooms by their use where it serves (not every room; storage and cells stay simple): an alcove or niche = a short wall with \"stub\": true that pinches a recess off the room (a bed alcove, a reading nook, a shrine niche); columns = column pieces in a row, or a pair framing an entrance; a half-wall = a \"fence\" or \"altar rail\" rail that divides without closing (a bar corner, a gallery edge); a raised dais = \"daises\" (a stage for the high table, a throne, a teacher's desk) — walkable, furniture may stand on it.",
  "Floors: each room has one \"floor\". floor_zones lays a second floor inside ONE room where its use changes (an entry floor, kitchen tiles, a wet area) — a real area, never a single cell; at most one per room. Tatami: give that room \"jo\": N (number of mats); code lays whole 1x2-cell mats along the walls, so its tatami floor (below the face rows) must be an even rectangle of 2N cells — 6 jo = 4x3, 8 jo = 4x4, 12 jo = 4x6 or 6x4.",
  "A prison cell is shut by iron bars so the guard sees in: its door is in a horizontal wall with \"piece\": \"iron gate\", or its corridor side is a \"bars\" rail with a 1-cell gap holding an \"iron gate\" object.",
  "required: for every thing the request names (equipment, furniture, a counter, cells …), one entry {\"ask\", \"ids\"} with the catalog ids you placed for it. It must show as a standing piece the player sees — not only an overlay drawn over another piece (a footprint of 0 rows). Only if the chipset truly has nothing for it: {\"ask\", \"missing\": \"why nothing fits\"}.",
];

export const LAYOUT_FORMAT_REGIONS = `{"map":{"w":W,"h":H}, "landmark":{"id":"<object id>","x":X,"y":Y,"purpose":"..."},
 "regions":[{"id":"hall","x":X,"y":Y,"w":W,"h":H,"floor":"<floor id>","wall":"<wall id>","purpose":"...","role":"main|side|corridor|stairs","landmark":"<object id in this region>"}],
 "openings":[{"x":X,"y":Y,"w":1,"h":1,"purpose":"door to the kitchen"}], "entrance":{"x":X,"y":H-1},
 "carpets":[{"id":"<carpet id>","x":X,"y":Y,"w":W,"h":H}], "daises":[{"id":"<dais id>","x":X,"y":Y,"w":W,"h":H}],
 "objects":[{"id":"<catalog id>","x":X,"y":Y,"repeat":{"count":3,"dx":2,"dy":0},"purpose":"..."}]}`;

/** 배치 JSON 을 읽어 고칠 말(영어)과 짓기 인자를 낸다. 함수는 칸을 고르지 않는다 — 막힌 것은 무엇이 어디서 막혔는지만 말한다. */
export interface LayoutCheck {
  readonly errors: string[]; readonly warnings: string[];
  readonly input?: HandInteriorInput; readonly built?: HandInteriorLayers;
  /** 문제의 기물(지워도 되는 것) 인덱스 — 고치기 횟수를 다 쓴 뒤 «되는 것만 깔기»에 쓴다. */
  readonly badObjects: Set<number>;
  readonly objects: (LayoutObject & { readonly region?: string })[];
  /** 벽 우선 형식만: 벽으로 닫힌 방·문으로 이은 방 쌍·입구가 여는 방. */
  readonly rooms?: WallsRoomOut[];
  /** 모델이 쓴 기물 목록(랜드마크 먼저) — badObjects 인덱스가 가리킨다. */
  readonly sources?: readonly LayoutObject[];
  readonly connections?: { a: string; b: string; type: string }[];
  readonly entranceRoom?: string;
  /** 공간 문제(빈 바닥·큰 빈 사각형·복도 폭·큰 방 채움·깔개 상한) — 고치기가 남았으면 거절 글로, 다 썼으면 경고로 깐다(interiorSpace.ts). */
  readonly soft?: string[];
  /** 공간 실측(방마다 빈 칸 %·가장 큰 빈 사각형·깔개 수·기물 수) — 선언에 남겨 측정에 쓴다. */
  readonly space?: { emptyPct: number; roomCV: number; rooms: Record<string, import("./interiorSpace").SpaceRoomStat>; islands?: number; tatamiMats?: number; distinctPerRoom?: number; repetition?: number; cellFronts?: { barred: number; open: number }; daises?: number };
  /** 요청 물건(layout.required) 검사 결과 — 선언에 남겨 할 일 검사 layout_built 가 읽는다. */
  readonly required?: readonly import("../judge/interiorRoomChecks").RequiredResult[];
}

/** 칸 배치가 실제로 왔나 — 엄격 스키마로 빈 껍데기({regions:[], outer_wall:{path:[]}})를 채워 보내는 모델이 있다. */
export const layoutGiven = (raw: unknown): boolean => !!raw && typeof raw === "object" && ((Array.isArray((raw as { regions?: unknown }).regions) && ((raw as { regions: unknown[] }).regions.length > 0)) || isWallsLayout(raw));
/** 벽 우선 형식인가(바깥 벽 고리가 있다). */
const isWallsLayout = (raw: unknown): boolean => !!(raw && typeof raw === "object" && (raw as WallsLayoutFields).outer_wall && Array.isArray((raw as WallsLayoutFields).outer_wall?.path) && (raw as WallsLayoutFields).outer_wall!.path.length > 0);

const int = (v: unknown): v is number => typeof v === "number" && Number.isInteger(v);
const footprint = (S: HandInteriorSpec, id: string): { w: number; h: number } => {
  const d = S.objects[id]; const s = SIZED.exec(id);
  return { w: d?.w ?? Number(s?.[2] ?? 1), h: Math.max(1, d?.h ?? Number(s?.[3] ?? 1)) };
};

export function checkLayout(raw: unknown, S: HandInteriorSpec, tileset: TilesetDef, opts: { dropObjects?: ReadonlySet<number> } = {}): LayoutCheck {
  if (isWallsLayout(raw)) return checkWallLayout(raw, S, tileset, opts);
  const errors: string[] = [], warnings: string[] = [];
  const badObjects = new Set<number>();
  const L = (raw ?? {}) as Partial<InteriorLayout>;
  const W = L.map?.w, H = L.map?.h;
  const out = (extra: Partial<LayoutCheck> = {}): LayoutCheck => ({ errors, warnings, badObjects, objects: [], ...extra });
  if (!int(W) || !int(H) || W < 5 || H < 5 || W > 60 || H > 50) { errors.push(`map.w/map.h must be integers, 5..60 wide and 5..50 tall (got ${W}x${H}).`); return out(); }
  const grid: string[][] = Array.from({ length: H }, () => Array<string>(W).fill("#"));
  const inMap = (x: number, y: number) => x >= 0 && y >= 0 && x < W && y < H;
  const regions = Array.isArray(L.regions) ? L.regions : [];
  if (!regions.length) errors.push("No regions: give at least one region rect.");
  const ids = new Set<string>();
  for (const r of regions) {
    const tag = `region "${r.id}"`;
    if (!r.id || ids.has(r.id)) errors.push(`region id "${r.id}" is missing or used twice — give each region its own id.`);
    ids.add(r.id);
    if (![r.x, r.y, r.w, r.h].every(int) || r.w < 1 || r.h < 3) { errors.push(`${tag}: x,y,w,h must be integers, w >= 1, h >= 3 (two wall-face rows + floor).`); continue; }
    if (r.x < 1 || r.y < 1 || r.x + r.w > W - 1 || r.y + r.h > H - 1) errors.push(`${tag} rect (${r.x},${r.y},${r.w}x${r.h}) leaves the solid border — keep regions inside x 1..${W - 2}, y 1..${H - 2}.`);
    for (let y = r.y; y < r.y + r.h; y++) for (let x = r.x; x < r.x + r.w; x++) if (inMap(x, y)) grid[y]![x] = ".";
  }
  const openings = Array.isArray(L.openings) ? L.openings : [];
  for (const o of openings) {
    const w = o.w ?? 1, h = o.h ?? 1;
    if (![o.x, o.y, w, h].every(int)) { errors.push(`opening ${JSON.stringify(o).slice(0, 80)}: x,y (and optional w,h) must be integers.`); continue; }
    for (let y = o.y; y < o.y + h; y++) for (let x = o.x; x < o.x + w; x++) { if (inMap(x, y)) grid[y]![x] = "."; else errors.push(`opening cell (${x},${y}) is out of bounds.`); }
  }
  const ent = L.entrance;
  if (!ent || !int(ent.x) || !int(ent.y)) errors.push(`entrance {x,y} is missing — one cell on the bottom row y=${H - 1}.`);
  else if (ent.y !== H - 1) errors.push(`entrance (${ent.x},${ent.y}) must be on the bottom map row y=${H - 1}.`);
  else if (!inMap(ent.x, ent.y)) errors.push(`entrance (${ent.x},${ent.y}) is out of bounds.`);
  else { grid[ent.y]![ent.x] = "."; if (grid[ent.y - 1]?.[ent.x] !== ".") errors.push(`entrance (${ent.x},${ent.y}) must sit directly below a region cell (${ent.x},${ent.y - 1}).`); }
  for (let x = 0; x < W; x++) if (grid[H - 1]![x] === "." && !(ent && x === ent.x)) errors.push(`cell (${x},${H - 1}) on the bottom row is open but is not the entrance — end regions at y <= ${H - 2}.`);

  // 기물: 랜드마크 먼저, 모델이 쓴 순서대로(반복은 펼친다).
  const regionAt = (x: number, y: number) => regions.find((r) => x >= r.x && x < r.x + r.w && y >= r.y && y < r.y + r.h)?.id;
  const objs: (LayoutObject & { region?: string; src: number })[] = [];
  // 랜드마크를 objects 에 또 적은 것(같은 id·자리, 반복 없음)은 하나로 친다 — 겹침으로 거절하지 않는다(2026-10-31 감독 지적).
  const lmSame = (o: LayoutObject) => !!L.landmark && o?.id === L.landmark.id && o.x === L.landmark.x && o.y === L.landmark.y && !((o.repeat?.count ?? 1) > 1);
  const srcList = [...(L.landmark ? [L.landmark] : []), ...(Array.isArray(L.objects) ? L.objects : []).filter((o) => !lmSame(o))];
  if (!L.landmark) warnings.push(`no landmark — name the one big piece the place is built around next time: "landmark":{"id":"<object id>","x":X,"y":Y,"purpose":"..."}.`);
  // 표에 없는 낱말(벽 · 바닥 · 기물)은 갈래마다 한 줄로 한 번에 알린다 — 가까운 표의 id 와 함께(unknownWords.ts).
  errors.push(...unknownWordLines(S, {
    walls: regions.map((r) => [String(r?.wall), `region ${String(r?.id ?? "?")}`] as const),
    floors: regions.map((r) => [String(r?.floor), `region ${String(r?.id ?? "?")}`] as const),
    objects: srcList.flatMap((o, i) => (opts.dropObjects?.has(i) || typeof o?.id !== "string" ? [] : Array<string>(Math.max(1, Math.min(40, Number(o.repeat?.count ?? 1) || 1))).fill(o.id))),
  }));
  srcList.forEach((o, i) => {
    if (opts.dropObjects?.has(i)) return;
    if (typeof o?.id !== "string" || !int(o.x) || !int(o.y)) { errors.push(`object ${JSON.stringify(o).slice(0, 80)}: needs id and integer x, y.`); badObjects.add(i); return; }
    if (!knownObject(S, o.id)) { badObjects.add(i); return; }
    const n = Math.max(1, Math.min(40, Number(o.repeat?.count ?? 1) || 1)), dx = Number(o.repeat?.dx ?? 0) || 0, dy = Number(o.repeat?.dy ?? 0) || 0;
    for (let k = 0; k < n; k++) {
      const p = { id: o.id, x: o.x + k * dx, y: o.y + k * dy, purpose: o.purpose, src: i };
      const f = footprint(S, p.id);
      if (p.x < 0 || p.y < 0 || p.x + f.w > W || p.y + f.h > H) { errors.push(`"${p.id}" at (${p.x},${p.y}) (${f.w}x${f.h}) is out of bounds of the ${W}x${H} map.`); badObjects.add(i); continue; }
      objs.push({ ...p, region: regionAt(p.x, p.y) });
    }
  });
  const lines = (Array.isArray(L.carpets) ? L.carpets : []).flatMap((c) => {
    if (!S.lines[c.id] || S.lines[c.id]!.kind !== "flat") { warnings.push(`left out — ${carpetMiss(S, String(c.id))}`); return []; }
    if (![c.x, c.y, c.w, c.h].every(int)) { warnings.push(`left out — carpet ${c.id}: x,y,w,h must be integers.`); return []; }
    return [{ id: c.id, rect: { x0: c.x, y0: c.y, x1: c.x + c.w - 1, y1: c.y + c.h - 1 } }];
  });
  const daises = (Array.isArray(L.daises) ? L.daises : []).flatMap((d) => {
    if (!S.daises[d.id]) { warnings.push(`left out — unknown dais id "${d.id}" — use one of: ${Object.keys(S.daises).join(", ") || "(this chipset has no daises)"}.`); return []; }
    if (![d.x, d.y, d.w, d.h].every(int)) { warnings.push(`left out — dais ${d.id}: x,y,w,h must be integers.`); return []; }
    return [{ id: d.id, x: d.x, y: d.y, w: d.w, h: d.h }];
  });
  for (const r of regions) if (r.landmark && !objs.some((o) => o.id === r.landmark && o.region === r.id)) warnings.push(`region "${r.id}" names landmark "${r.landmark}" but no such object stands in it.`);
  if (errors.length) return out({ objects: objs, sources: srcList });

  const plan = grid.map((row) => row.join(""));
  const input: HandInteriorInput = {
    plan, floor: regions[0]!.floor, wall: regions[0]!.wall,
    zones: regions.map((r) => ({ x0: r.x, y0: r.y, x1: r.x + r.w - 1, y1: r.y + r.h - 1, floor: r.floor, wall: r.wall })),
    objects: objs.map(({ id, x, y }) => ({ id, x, y })), lines, daises, start: ent ? [{ x: ent.x, y: ent.y }] : undefined,
    strictVisualOverlap: true,
  };
  const built = buildHandInteriorLayers(input, tileset, S);
  const EN: Record<string, string> = {
    overlap: "two pieces overlap visually or on the floor — move one apart (leave 1-2 rows north of tall ^1/^2 pieces clear, and do not hang wall items over tall wall furniture)",
    "not-on-floor": "this footprint cell is not walkable floor (solid, or a wall-face row: the two rows under any solid cell are wall face)",
    "hang-not-on-face": "an h (wall-mounted) piece must be on the UPPER wall-face row (the first row below a solid cell)",
    "wall-piece-needs-face": "a w (against-wall) piece must stand on the first floor row directly below a north wall face",
    "stairs-not-at-wall": "stairs up must stand on the first floor row directly below a north wall face",
    "table-one-row": "counter/kcounter can only be 1 row tall",
    "out-of-bounds": "the piece's art goes out of the map",
    "no-entrance": "the entrance cell is blocked or not walkable",
  };
  const hits = (x?: number, y?: number) => x === undefined || y === undefined ? [] : objs.filter((p) => { const f = footprint(S, p.id); return x >= p.x && x < p.x + f.w && y >= p.y && y < p.y + f.h; });
  const visualHits = (x?: number, y?: number) => x === undefined || y === undefined ? [] : objs.filter((p) => {
    const d = S.objects[p.id];
    if (d?.cells?.length) {
      if (d.kind === "flat") return false;
      return d.cells.some(([dx, dy]) => p.x + dx === x && p.y + dy === y);
    }
    const f = footprint(S, p.id);
    const s = SIZED.exec(p.id);
    const upRows = s && S.tables[s[1]!] ? Math.ceil((S.tables[s[1]!]!.up ?? 0) / 16) : 0;
    return x >= p.x && x < p.x + f.w && y >= p.y - upRows && y < p.y + f.h;
  });
  for (const i of built.issues) {
    const at = i.x !== undefined ? ` at (${i.x},${i.y})` : "";
    const vh = visualHits(i.x, i.y);
    const who = vh.length ? vh : hits(i.x, i.y);
    const txt = `${EN[i.code] ?? i.code}${at}${who.length ? ` [${who.map((p) => `"${p.id}"@(${p.x},${p.y})`).join(", ")}]` : ""}`;
    if (i.severity === "error") {
      errors.push(txt);
      const offender = i.offenderIndex !== undefined ? objs[i.offenderIndex] : undefined;
      if (offender) badObjects.add(offender.src);
      else for (const p of who) badObjects.add(p.src);
    }
    else if (i.code === "unreachable-piece") { warnings.push(`a piece has no reachable free side${at}${who.length ? ` [${who.map((p) => `"${p.id}"@(${p.x},${p.y})`).join(", ")}]` : ""}`); }
    else if (i.code === "too-many-layers") warnings.push(`too many stacked pieces${at}`);
  }
  // 닿기: 문 틈·방·랜드마크는 입구에서 걸어 닿아야 한다(거절), 나머지 닿지 않는 바닥은 경고.
  const unreached = new Set(built.unreachedFloor.map((c) => `${c.x},${c.y}`));
  for (const o of openings) for (let y = o.y; y < o.y + (o.h ?? 1); y++) for (let x = o.x; x < o.x + (o.w ?? 1); x++) {
    // 세로 벽 3줄 틈은 위 두 칸이 벽면이라 맨 아래 칸만 통로다.
    if ((o.h ?? 1) >= 3 && y < o.y + (o.h ?? 1) - 1) continue;
    if (unreached.has(`${x},${y}`)) errors.push(`opening at (${x},${y}) is not reachable from the entrance — furniture blocks it, or it is not between two regions (a vertical-wall opening needs 3 cells, the bottom one is the passage).`);
  }
  for (const r of regions) {
    let floor = 0, reached = 0;
    for (let y = r.y + 2; y < r.y + r.h; y++) for (let x = r.x; x < r.x + r.w; x++) { floor++; if (!unreached.has(`${x},${y}`)) reached++; }
    if (floor > 0 && reached === 0) errors.push(`region "${r.id}" cannot be reached from the entrance — carve an opening into it (or move the furniture that closes it off).`);
  }
  const lm = objs.find((o) => o.src === 0 && L.landmark);
  if (lm && built.issues.some((i) => i.code === "unreachable-piece" && hits(i.x, i.y).some((p) => p.src === 0))) warnings.push(`landmark "${lm.id}" at (${lm.x},${lm.y}) has no reachable free side — clear a cell next to it that connects to the entrance (review_layout).`);
  const rest = built.unreachedFloor.length;
  if (rest) warnings.push(`${rest} floor cells are not reachable from the entrance (e.g. ${built.unreachedFloor.slice(0, 6).map((c) => `(${c.x},${c.y})`).join(" ")}).`);
  return { errors, warnings, badObjects, input, built, objects: objs, sources: srcList };
}

/**
 * 거절 글(영어): 몇 가지가 막았나 → 무엇을 다시 보내나 → 막은 것 전부 → 보낸 것.
 * 고칠 호출이 맨 앞이다 — 동사 거절 틀(failureText)이 한 줄로 접어 뒤를 자르므로, 뒤에 두면 모델은 «3 problems» 중 하나와 엉뚱한 다음 호출만 봤다(2026-11-11 깔기 24판).
 */
export function rejectionText(name: string, check: LayoutCheck, _sent: unknown, left: number): string {
  // 짧게: 동사 거절 틀(formatV2VerbFailure)이 이 글을 한 줄로 접는다 — 머리말이 440자였을 때 문제 10~15건 중 6건만 모델에 닿았다(2026-11-15 r6 은행).
  // 보낸 것(You sent)은 그 틀이 따로 붙이므로 여기서 다시 싣지 않는다. 같은 글귀의 문제는 ×n 으로 묶는다.
  const all = groupSame([...check.errors, ...(check.soft ?? [])]);
  const head = `Rejected: the interior layout for "${name}" is not laid — every problem is below. Fix them all and send make_place again (same name, whole layout) or edit_place patch.layoutPatch (only the changes). ${left > 0 ? `${left} repair${left === 1 ? "" : "s"} left, then failing pieces are left out.` : "Last repair: next time failing pieces are left out."}`;
  const warn = check.warnings.length ? ["Warnings (fix if you can):", ...check.warnings.slice(0, 8).map((w) => `- ${w}`)] : [];
  const size = (lines: readonly string[]) => lines.reduce((n, l) => n + l.length + 1, 0);
  const whole = [head, ...all.slice(0, 30).map((e) => `- ${e}`), ...warn];
  if (size(whole) <= LAYOUT_REJECTION_MAX) return whole.join("\n");
  // 상한을 넘으면 잘리지 않게 스스로 줄인다(틀이 자르면 문장 가운데서 끊긴다): 가까운 id 가 붙은 낱말은 그대로 두고,
  // 가까운 것이 없는 낱말은 개수와 앞 셋만, 경고는 빼고, 그래도 넘으면 뒤 문제는 개수로 알린다(고쳐 다시 보내면 그때 온다).
  const NONE_MARK = "o near id in this table (";
  const lines = all.map((e) => {
    const start = e.indexOf(NONE_MARK);
    if (start < 0 || !e.endsWith(".")) return e;
    const sep = e.indexOf("): ", start + NONE_MARK.length);
    if (sep < 0) return e;
    const prefix = e.slice(0, sep + 3);
    const body = e.slice(sep + 3, -1);
    const ids = body.split(', "').map((part, idx) => (idx === 0 ? part : `"${part}`));
    return ids.length <= 3 ? e : `${prefix}${ids.slice(0, 3).join(", ")} and ${ids.length - 3} more.`;
  });
  const out = [head]; let rest = 0;
  const TAIL = 110;
  for (const e of lines) { if (!rest && size(out) + e.length + 3 <= LAYOUT_REJECTION_MAX - TAIL) out.push(`- ${e}`); else rest += 1; }
  if (rest) out.push(`- and ${rest} more problem${rest === 1 ? "" : "s"} not shown here — fix the ones above and send again to get the rest.`);
  return out.join("\n");
}
/** 자리만 다른 같은 문제는 한 줄로(«… at (3,5)» 넷 → «… at (3,5) (9,5) … ×4»가 아니라 글귀 한 번 + 자리 목록). */
function groupSame(list: readonly string[]): string[] {
  const isDigits = (s: string) => s.length > 0 && [...s].every((c) => c >= "0" && c <= "9");
  const parseAt = (e: string): { key: string; coord: string } | undefined => {
    let from = 0;
    while (from < e.length) {
      const at = e.indexOf(" at (", from);
      if (at < 0) return undefined;
      const close = e.indexOf(")", at + 5);
      if (close < 0) return undefined;
      const inner = e.slice(at + 5, close);
      const comma = inner.indexOf(",");
      if (comma > 0 && isDigits(inner.slice(0, comma)) && isDigits(inner.slice(comma + 1))) {
        return { key: `${e.slice(0, at)} at @${e.slice(close + 1)}`, coord: `(${inner})` };
      }
      from = at + 5;
    }
    return undefined;
  };
  const by = new Map<string, string[]>(); const order: string[] = [];
  for (const e of list) {
    const m = parseAt(e); const key = m ? m.key : e;
    if (!by.has(key)) { by.set(key, []); order.push(key); }
    by.get(key)!.push(m ? m.coord : "");
  }
  return order.map((key) => { const at = by.get(key)!; return at.length === 1 ? key.replace(" at @", ` at ${at[0]}`) : at[0] ? key.replace(" at @", ` at ${at.slice(0, 8).join(" ")}${at.length > 8 ? " …" : ""}`) + ` ×${at.length}` : `${key} ×${at.length}`; });
}

/** 지은 뒤 남기는 선언(맵 위치 note) — 할 일 검사 layout_built 가 읽는다. 좌표는 지은 맵 좌표. */
interface LayoutDecl {
  /** 방 상자(벽 우선 형식은 방 칸의 바깥 상자, cells = 방 칸 수). */
  readonly regions: readonly { id: string; x: number; y: number; w: number; h: number; cells?: number; purpose?: string; role?: string }[];
  readonly objects: readonly { id: string; x: number; y: number; w: number; h: number }[];
  readonly landmark?: { id: string; x: number; y: number; w: number; h: number };
  readonly entrance: { x: number; y: number };
  /** 자기 검토(review_layout) 바퀴 수 — 할 일 검사 layout_review 가 읽는다. */
  readonly reviews?: number;
  readonly reviewNotes?: readonly string[];
}
export const LAYOUT_TAG = "interior-layout";

export function layoutDecl(L: InteriorLayout, check: LayoutCheck, S: HandInteriorSpec): LayoutDecl {
  const fp = (o: { id: string; x: number; y: number }) => ({ id: o.id, x: o.x, y: o.y, ...footprint(S, o.id) });
  const lm = L.landmark && check.objects.find((o) => o.id === L.landmark!.id && o.x === L.landmark!.x && o.y === L.landmark!.y);
  if (check.rooms) return {
    regions: check.rooms.map((r) => ({ id: r.id, x: r.x, y: r.y, w: r.w, h: r.h, cells: r.cells, ...(r.purpose ? { purpose: r.purpose } : {}), ...(r.role ? { role: r.role } : {}) })),
    objects: check.objects.map(fp),
    ...(lm ? { landmark: fp(lm) } : {}),
    entrance: L.entrance,
  };
  return {
    regions: (L.regions ?? []).map((r) => ({ id: r.id, x: r.x, y: r.y, w: r.w, h: r.h, ...(r.purpose ? { purpose: String(r.purpose).slice(0, 60) } : {}), ...(r.role ? { role: String(r.role) } : {}) })),
    objects: check.objects.map(fp),
    ...(lm ? { landmark: fp(lm) } : {}),
    entrance: L.entrance,
  };
}

/** 칸 배치 고침(자기 검토·고치기): 기물 빼기/더하기, 벽에 붙인 기물 빼기/더하기, 칸 통째 바꾸기. 함수는 고른 것 없이 그대로 적용하고 검증은 짓기가 한다. */
export interface LayoutPatch {
  readonly remove_objects?: readonly { id: string; x: number; y: number }[];
  readonly add_objects?: readonly LayoutObject[];
  readonly remove_wall_items?: readonly { id: string; x: number; y: number }[];
  readonly add_wall_items?: readonly (LayoutObject & { wall?: string })[];
  readonly replace?: Readonly<Record<string, unknown>>;
}
const REPLACEABLE = new Set(["map", "landmark", "outer_wall", "walls", "doors", "entrance", "rooms", "wall_items", "objects", "carpets", "rails", "regions", "openings", "daises", "floor_zones", "required"]);
/**
 * replace 에서 실제로 바꾸는 칸. 엄격 스키마 모델은 모든 칸을 0·빈 값으로 채워 보낸다 — 그 껍데기는 «보내지 않았다» 다:
 * map{w:0} · landmark{id:""} · outer_wall{path:[]} · entrance{x:0,y:0} · 빈 배열. 빈 walls·doors·carpets 는 방을 다시 나눈 고침(rooms 도 같이 옴)에서만
 * «전부 뺀다» 로 읽는다 — 껍데기의 walls:[] 를 그대로 적용해 칸막이·문이 사라지고 «두 방이 한 공간» 거절이 났다(2026-11-11 map-vqa 깔기 inn·prison).
 */
function replaceEntries(replace: LayoutPatch["replace"]): [string, unknown][] {
  const all = Object.entries(replace ?? {});
  const replan = all.some(([k, v]) => k === "rooms" && Array.isArray(v) && v.length > 0);
  return all.filter(([k, v]) => {
    if (v === null || v === undefined) return false;
    if (Array.isArray(v)) return v.length > 0 || (replan && (k === "walls" || k === "doors" || k === "carpets"));
    if (typeof v !== "object") return true;
    if (!Object.keys(v as object).length) return false;
    if (k === "map") return (v as { w?: number }).w! > 0;
    if (k === "landmark") return !!(v as { id?: string }).id;
    if (k === "outer_wall") return !!(v as { path?: unknown[] }).path?.length;
    if (k === "entrance") return !!(v as { y?: number }).y;
    return true;
  });
}
export function layoutPatchIsEmpty(p: LayoutPatch | undefined): boolean {
  if (!p) return true;
  const real = (v: unknown) => Array.isArray(v) ? v.some((o) => o && typeof o === "object" && typeof (o as { id?: unknown }).id === "string" && (o as { id: string }).id !== "") : false;
  return !real(p.remove_objects) && !real(p.add_objects) && !real(p.remove_wall_items) && !real(p.add_wall_items) && !replaceEntries(p.replace).some(([k]) => REPLACEABLE.has(k));
}
/** 고침이 배치 전체를 새로 보냈나(replace 에 맵 크기·바깥 벽·방이 다 있다) — 아직 짓지 않은 장소면 그것이 곧 새 배치다. */
export function patchedWholeLayout(p: LayoutPatch | undefined): InteriorLayout | undefined {
  const keys = new Set(replaceEntries(p?.replace).map(([k]) => k));
  if (!p || !keys.has("map") || !keys.has("outer_wall") || !(keys.has("rooms") || keys.has("regions"))) return undefined;
  return applyLayoutPatch({} as InteriorLayout, p).layout;
}
export function applyLayoutPatch(L: InteriorLayout, p: LayoutPatch): { layout: InteriorLayout; errors: string[] } {
  const errors: string[] = [];
  const out: Record<string, unknown> = structuredClone(L) as unknown as Record<string, unknown>;
  const take = (key: "objects" | "wall_items", rm: readonly { id: string; x: number; y: number }[] | undefined, add: readonly LayoutObject[] | undefined) => {
    const list = [...((out[key] as LayoutObject[] | undefined) ?? [])];
    for (const r of rm ?? []) {
      if (!r || typeof r.id !== "string" || r.id === "") continue;
      const i = list.findIndex((o) => o.id === r.id && o.x === r.x && o.y === r.y);
      if (i >= 0) list.splice(i, 1);
      else if (key === "objects" && L.landmark && L.landmark.id === r.id && L.landmark.x === r.x && L.landmark.y === r.y) errors.push(`remove_objects: "${r.id}" at (${r.x},${r.y}) is the landmark — move it with replace.landmark instead.`);
      else errors.push(`remove_${key}: no entry "${r.id}" at (${r.x},${r.y}) in "${key}" — use the exact id and x,y of an entry in the current layout.`);
    }
    // 같은 것(id·칸)이 이미 있으면 더하지 않는다 — 새 기물을 replace.objects 와 add_objects 양쪽에 적어 보내 «두 기물이 겹친다» 거절이 났다(같은 판 house·prison).
    for (const a of add ?? []) if (a && typeof a.id === "string" && a.id !== "" && !list.some((o) => o.id === a.id && o.x === a.x && o.y === a.y)) list.push(a);
    out[key] = list;
  };
  // replace 먼저, 그다음 빼기/더하기 — 엄격 스키마 모델은 replace 의 모든 칸을 지금 값 그대로 채워 보낸다(5회차 terra: replace.objects 가 add_objects 를 지웠다).
  for (const [k, v] of replaceEntries(p.replace)) {
    if (REPLACEABLE.has(k)) out[k] = v; else errors.push(`replace: unknown field "${k}".`);
  }
  take("objects", p.remove_objects, p.add_objects);
  if (p.remove_wall_items?.length || p.add_wall_items?.length) take("wall_items", p.remove_wall_items, p.add_wall_items);
  return { layout: out as unknown as InteriorLayout, errors };
}
