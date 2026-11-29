// 월드맵 한 장. 외부 월드맵 키트 없이, 저장소에 있는 연결 붓(worldmap_authoring)으로
// 바다·대륙·설원·사막·숲·산맥을 깔고 마을·던전 입구를 잇는다.
// 조수 도구 author_world_map 과 make_place type "world" 가 이 함수를 쓴다.
import { ensureBundledTilesets } from "@/project/defaults/defaultAssets";
import { createBlankMap } from "@/project/defaults/defaultMaps";
import { DEFAULT_TILESET_ID } from "@/project/defaults/constants";
import { shapeAllAutotileGroupsAround } from "@/project/defaults/autotileEngine";
import { WORLDMAP_AUTHORING_ID } from "@/project/defaults/worldmapAuthoring";
import { WORLDMAP_SELECTED_ICONS } from "@/project/defaults/worldmapSelected";
import { appendToTree } from "@/project/mapTree";
import { worldMapDefaultBgm } from "@/assets/worldmapBgmAssets";
import { EXTRA_LAYER_KEYS } from "@/project/mapLayers";
import { stampSelectedWorldmapIcon } from "@/project/worldmapIconStamp";
import { genId } from "@/util/id";
import type { AutotileGroup, GameEvent, GameMap, MapId, Project, TilesetDef } from "@/project/types";

export const AUTHORED_WORLD_WIDTH = 64;
export const AUTHORED_WORLD_HEIGHT = 48;

export interface AuthoredWorldMap {
  readonly worldMapId: MapId;
  readonly townMapId: MapId;
  readonly dungeonMapId: MapId;
  readonly start: { readonly x: number; readonly y: number };
  readonly summary: string;
}

const fade = (t: number) => t * t * (3 - 2 * t);
const cellHash = (x: number, y: number, seed: number): number => {
  let n = Math.imul(x + seed * 13, 374761393) ^ Math.imul(y + seed * 17, 668265263);
  n = Math.imul(n ^ (n >>> 13), 1274126177);
  return ((n ^ (n >>> 16)) >>> 0) / 4294967296;
};
const valueNoise = (x: number, y: number, seed: number): number => {
  const x0 = Math.floor(x), y0 = Math.floor(y);
  const fx = fade(x - x0), fy = fade(y - y0);
  const a = cellHash(x0, y0, seed), b = cellHash(x0 + 1, y0, seed);
  const c = cellHash(x0, y0 + 1, seed), d = cellHash(x0 + 1, y0 + 1, seed);
  return a + (b - a) * fx + (c - a) * fy + (a - b - c + d) * fx * fy;
};
const fbm = (x: number, y: number, seed: number): number =>
  valueNoise(x, y, seed) * 0.62 + valueNoise(x * 2, y * 2, seed + 3) * 0.28 + valueNoise(x * 4, y * 4, seed + 9) * 0.1;

type Biome = "sea" | "grass" | "sand" | "snow";
const AROUND: readonly (readonly [number, number])[] = [[0, -1], [1, -1], [1, 0], [1, 1], [0, 1], [-1, 1], [-1, 0], [-1, -1]];

/** 큰 대륙(낮은 주파수) 위에 만·곶(중간)과 들쭉날쭉한 해안(잔물결)을 얹는다. 맵 가장자리는 바다로 남긴다. */
function continentField(x: number, y: number, seed: number, width: number, height: number): number {
  const wx = (fbm(x / 20, y / 20, seed) - 0.5) * 11 + (fbm(x / 7, y / 7, seed + 4) - 0.5) * 4;
  const wy = (fbm(x / 20, y / 20, seed + 11) - 0.5) * 11 + (fbm(x / 7, y / 7, seed + 19) - 0.5) * 4;
  const px = x + wx, py = y + wy;
  const low = fbm(px / 26, py / 22, seed + 30);
  const bay = fbm(px / 8, py / 7.5, seed + 60);
  const edge = Math.min(x, width - 1 - x, y, height - 1 - y);
  if (edge < 3) return -1;
  const soft = edge < 8 ? (8 - edge) / 5 * 0.55 : 0;
  return low * 0.62 + bay * 0.38 - soft;
}

function climate(x: number, y: number, seed: number, height: number): Biome {
  const wy = (fbm(x / 10, y / 10, seed + 8) - 0.5) * 14;
  const latitude = (y + wy) / height;
  const dry = fbm(x / 12, y / 11, seed + 17);
  if (latitude < 0.24 + (dry - 0.5) * 0.1) return "snow";
  if (latitude > 0.7 && dry < 0.62) return "sand";
  if (dry < 0.36 && latitude > 0.32 && latitude < 0.72) return "sand";
  return "grass";
}

function ridge(x: number, y: number, seed: number): number {
  const n = fbm((x + (fbm(x / 14, y / 14, seed + 3) - 0.5) * 6) / 9, y / 7.5, seed + 100);
  const m = fbm(x / 13, (y + 4) / 11, seed + 140);
  return Math.max(1 - Math.abs(n * 2 - 1), (1 - Math.abs(m * 2 - 1)) * 0.85);
}

function keepBodies(land: Uint8Array, width: number, height: number, min: number): void {
  const seen = new Uint8Array(land.length);
  for (let start = 0; start < land.length; start++) {
    if (!land[start] || seen[start]) continue;
    const body: number[] = [];
    const stack = [start];
    seen[start] = 1;
    while (stack.length) {
      const cell = stack.pop()!;
      body.push(cell);
      const x = cell % width, y = Math.floor(cell / width);
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
        const nx = x + dx, ny = y + dy;
        if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
        const next = ny * width + nx;
        if (!land[next] || seen[next]) continue;
        seen[next] = 1;
        stack.push(next);
      }
    }
    if (body.length < min) for (const cell of body) land[cell] = 0;
  }
}

/** 한 칸짜리 곧은 다리는 옆 칸을 붙여 두 칸 너비의 구불한 지협으로 만든다. */
function thickenNecks(land: Uint8Array, width: number, height: number, seed: number): void {
  const extra: number[] = [];
  for (let y = 1; y < height - 1; y++) for (let x = 1; x < width - 1; x++) {
    const i = y * width + x;
    if (!land[i]) continue;
    const north = land[i - width], south = land[i + width], east = land[i + 1], west = land[i - 1];
    const vertical = north && south && !east && !west;
    const horizontal = east && west && !north && !south;
    if (!vertical && !horizontal) continue;
    const side = cellHash(x, y, seed + 2) < 0.5 ? -1 : 1;
    extra.push(vertical ? i + side : i + side * width);
  }
  for (const cell of extra) if (cell >= 0 && cell < land.length) land[cell] = 1;
}

function groupOf(tileset: TilesetDef, id: string): AutotileGroup | undefined {
  return tileset.autotileGroups?.find((group) => group.id === id);
}

function solidTile(tileset: TilesetDef | undefined): number {
  const index = tileset?.passability.findIndex((pass) => pass && !pass.up && !pass.down && !pass.left && !pass.right) ?? -1;
  return index >= 0 ? index : 1;
}

function gate(id: string, name: string, x: number, y: number, to: { mapId: string; x: number; y: number; direction: "up" | "down" }): GameEvent {
  return {
    id, x, y, name,
    trigger: { kind: "playerTouch" },
    commands: [],
    pages: [{
      id: `${id}_page`, name, conditions: [], graphic: { transparent: true },
      trigger: { kind: "playerTouch" }, priority: "below", overlapForbidden: false,
      movement: { type: "fixed", speed: 3, frequency: 3 },
      commands: [{ kind: "transfer", mapId: to.mapId, x: to.x, y: to.y, fade: "black", direction: to.direction }],
    }],
  } as GameEvent;
}

function linkedRoom(project: Project, name: string, role: "town" | "dungeon", bgmId: string, width: number, height: number): { map: GameMap; door: { x: number; y: number } } {
  const tileset = project.tilesets[DEFAULT_TILESET_ID];
  const map = createBlankMap(name, width, height, DEFAULT_TILESET_ID, tileset?.tileSize ?? 16, tileset);
  map.mapRole = role;
  map.bgm = { mode: "custom", resourceId: bgmId, fadeInMs: 400 };
  map.minimap = { enabled: true };
  const wall = solidTile(tileset);
  const doorX = Math.floor(width / 2);
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
    const edge = x === 0 || y === 0 || x === width - 1 || y === height - 1;
    const house = role === "town" && x >= 3 && x <= 7 && y >= 2 && y <= 5 && !(x === 5 && y === 5);
    if ((edge && !(y === height - 1 && x === doorX)) || house) map.lowerTiles[y * width + x] = wall;
  }
  const door = { x: doorX, y: height - 2 };
  return { map, door };
}

/**
 * 프로젝트에 월드맵·마을·던전을 더한다. 시작 위치가 비어 있으면 월드맵 마을 앞으로 옮긴다.
 */
export function authorWorldMap(project: Project, options: { readonly name?: string; readonly seed?: number } = {}): AuthoredWorldMap {
  ensureBundledTilesets(project);
  const tileset = project.tilesets[WORLDMAP_AUTHORING_ID];
  if (!tileset) throw new Error("월드맵 연결 붓 타일셋이 없다.");
  const seed = options.seed ?? 11;
  const width = AUTHORED_WORLD_WIDTH, height = AUTHORED_WORLD_HEIGHT;
  const map = createBlankMap(options.name?.trim() || "세계", width, height, WORLDMAP_AUTHORING_ID, 16, tileset);
  const sampleMask = (threshold: number) => {
    const next = new Uint8Array(width * height);
    for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
      if (continentField(x, y, seed, width, height) > threshold) next[y * width + x] = 1;
    }
    return next;
  };
  let lo = 0.22, hi = 0.72;
  let mask = sampleMask(0.45);
  for (let step = 0; step < 8; step++) {
    const mid = (lo + hi) / 2;
    mask = sampleMask(mid);
    let count = 0;
    for (const cell of mask) count += cell;
    if (count / mask.length > 0.46) lo = mid;
    else hi = mid;
  }
  mask = sampleMask((lo + hi) / 2);
  const grow: number[] = [], shrink: number[] = [];
  for (let y = 1; y < height - 1; y++) for (let x = 1; x < width - 1; x++) {
    const i = y * width + x;
    let sea = 0, solid = 0;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      if (mask[(y + dy) * width + (x + dx)]) solid++; else sea++;
    }
    const flick = fbm(x / 1.7, y / 1.7, seed + 90);
    if (!mask[i] && solid > 0 && flick > 0.66) grow.push(i);
    if (mask[i] && sea > 0 && solid > 0 && flick < 0.34) shrink.push(i);
  }
  for (const cell of grow) mask[cell] = 1;
  for (const cell of shrink) mask[cell] = 0;
  const breakRun = (cells: number[], seaOf: (cell: number) => number) => {
    if (cells.length < 6) return;
    const mid = cells[Math.floor(cells.length / 2)]!;
    const sea = seaOf(mid);
    const inland = mid + (mid - sea);
    if (cellHash(mid, 2, seed) < 0.5) {
      if (sea >= 0 && sea < mask.length) mask[sea] = 1;
      const beyond = sea + (sea - mid);
      if (beyond >= 0 && beyond < mask.length) mask[beyond] = 1;
    } else if (inland >= 0 && inland < mask.length && mask[inland]) {
      mask[mid] = 0;
      mask[inland] = 0;
    }
  };
  for (let y = 1; y < height - 1; y++) {
    let run: number[] = [];
    const flush = () => { breakRun(run, (cell) => cell - width); run = []; };
    for (let x = 1; x < width - 1; x++) {
      const cell = y * width + x;
      if (mask[cell] && !mask[cell - width]) run.push(cell);
      else flush();
    }
    flush();
  }
  for (let x = 1; x < width - 1; x++) {
    let run: number[] = [];
    const flush = () => { breakRun(run, (cell) => cell - 1); run = []; };
    for (let y = 1; y < height - 1; y++) {
      const cell = y * width + x;
      if (mask[cell] && !mask[cell - 1]) run.push(cell);
      else flush();
    }
    flush();
  }
  const isletCount = 2 + Math.floor(cellHash(4, 4, seed) * 3);
  for (let n = 0; n < isletCount; n++) {
    const cx = 4 + Math.floor(cellHash(n, 8, seed) * (width - 8));
    const cy = 4 + Math.floor(cellHash(n, 9, seed) * (height - 8));
    const radius = 1.6 + cellHash(n, 10, seed) * 1.6;
    let crowded = false;
    for (let dy = -5; dy <= 5 && !crowded; dy++) for (let dx = -5; dx <= 5; dx++) {
      const nx = cx + dx, ny = cy + dy;
      if (nx >= 0 && ny >= 0 && nx < width && ny < height && mask[ny * width + nx] && Math.hypot(dx, dy) < radius + 3) crowded = true;
    }
    if (crowded) continue;
    for (let dy = -4; dy <= 4; dy++) for (let dx = -4; dx <= 4; dx++) {
      const nx = cx + dx, ny = cy + dy;
      if (nx < 1 || ny < 1 || nx >= width - 1 || ny >= height - 1) continue;
      const wobble = (fbm(nx / 2.2, ny / 2.2, seed + 210 + n) - 0.5) * 0.45;
      if (Math.hypot(dx, dy) < radius + wobble) mask[ny * width + nx] = 1;
    }
  }
  keepBodies(mask, width, height, 4);
  thickenNecks(mask, width, height, seed);
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
    if (x < 3 || y < 3 || x >= width - 3 || y >= height - 3) mask[y * width + x] = 0;
  }
  const land: Biome[] = new Array(width * height);
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) land[y * width + x] = mask[y * width + x] ? climate(x, y, seed, height) : "sea";
  const dist = new Uint16Array(width * height);
  dist.fill(999);
  const queue: number[] = [];
  for (let i = 0; i < mask.length; i++) if (!mask[i]) { dist[i] = 0; queue.push(i); }
  for (let head = 0; head < queue.length; head++) {
    const cell = queue[head]!;
    const x = cell % width, y = Math.floor(cell / width);
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const nx = x + dx, ny = y + dy;
      if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
      const next = ny * width + nx;
      if (dist[next]! <= dist[cell]! + 1) continue;
      dist[next] = dist[cell]! + 1;
      queue.push(next);
    }
  }
  for (let n = 0; n < 2; n++) {
    let best = -1, bestDry = 1;
    for (let y = 3; y < height - 3; y++) for (let x = 3; x < width - 3; x++) {
      const i = y * width + x;
      if (!mask[i] || dist[i]! < 6) continue;
      const wet = fbm(x / 9, y / 9, seed + 160 + n * 20);
      if (wet < bestDry) { bestDry = wet; best = i; }
    }
    if (best < 0 || bestDry > 0.42) continue;
    const cx = best % width, cy = Math.floor(best / width);
    const radius = 1.8 + cellHash(n, 12, seed);
    for (let dy = -4; dy <= 4; dy++) for (let dx = -4; dx <= 4; dx++) {
      const nx = cx + dx, ny = cy + dy;
      if (nx < 1 || ny < 1 || nx >= width - 1 || ny >= height - 1) continue;
      if (dist[ny * width + nx]! < 3) continue;
      const wobble = (fbm(nx / 2.4, ny / 2.4, seed + 180) - 0.5) * 0.8;
      if (Math.hypot(dx, dy) < radius + wobble) { mask[ny * width + nx] = 0; land[ny * width + nx] = "sea"; }
    }
  }
  const river = new Uint8Array(width * height);
  const occupied = new Uint8Array(width * height);
  const flowFrom = (sx: number, sy: number) => {
    let x = sx, y = sy;
    const path: { x: number; y: number; px: number; py: number }[] = [];
    const seen = new Set<number>();
    let bendLeft = 0;
    for (let step = 0; step < 72; step++) {
      const i = y * width + x;
      if (seen.has(i) || !mask[i] || x < 3 || y < 3 || x >= width - 3 || y >= height - 3) break;
      seen.add(i);
      const here = dist[i]!;
      const open: { x: number; y: number; dx: number; dy: number; fall: number }[] = [];
      let mouth = false;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
        const nx = x + dx, ny = y + dy;
        if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
        const next = ny * width + nx;
        if (!mask[next]) { mouth = true; continue; }
        if (seen.has(next) || occupied[next]) continue;
        open.push({ x: nx, y: ny, dx, dy, fall: here - dist[next]! });
      }
      const downhill = open.filter((stepTo) => stepTo.fall >= 0).sort((a, b) => b.fall - a.fall);
      const best = downhill[0];
      const alternate = downhill.find((stepTo) => stepTo.dx !== best?.dx || stepTo.dy !== best?.dy);
      const wantBend = bendLeft > 0 || (step > 1 && step % (2 + (cellHash(x, y, seed + 11) * 2 | 0)) === 0);
      let stepTo = best;
      if (wantBend && alternate) {
        stepTo = alternate;
        bendLeft = bendLeft > 0 ? bendLeft - 1 : 2;
      } else bendLeft = 0;
      path.push({ x, y, px: stepTo?.dx ?? 0, py: stepTo?.dy ?? 1 });
      if (mouth && path.length > 12) break;
      if (!stepTo) break;
      x = stepTo.x;
      y = stepTo.y;
    }
    if (path.length < 12) return;
    const mark = (cx: number, cy: number) => {
      if (cx < 3 || cy < 3 || cx >= width - 3 || cy >= height - 3 || !mask[cy * width + cx]) return;
      river[cy * width + cx] = 1;
      occupied[cy * width + cx] = 1;
    };
    path.forEach((point, index) => {
      const t = index / (path.length - 1);
      mark(point.x, point.y);
      const side = cellHash(point.x, point.y, seed + index) < 0.5 ? 1 : -1;
      const ox = -point.py * side, oy = point.px * side;
      if (t > 0.62) mark(point.x + ox, point.y + oy);
      if (t > 0.84) mark(point.x - ox, point.y - oy);
    });
  };
  const peaks: { x: number; y: number; h: number }[] = [];
  for (let y = 2; y < height - 2; y++) for (let x = 2; x < width - 2; x++) {
    if (!mask[y * width + x] || dist[y * width + x]! < 8) continue;
    const h = ridge(x, y, seed);
    if (h > 0.62) peaks.push({ x, y, h });
  }
  peaks.sort((a, b) => b.h - a.h);
  let rivers = 0;
  for (const peak of peaks) {
    if (occupied[peak.y * width + peak.x]) continue;
    const before = occupied[peak.y * width + peak.x];
    flowFrom(peak.x, peak.y);
    if (occupied[peak.y * width + peak.x] !== before) rivers++;
    if (rivers >= 2) break;
  }
  const atBiome = (x: number, y: number): Biome => (x < 0 || y < 0 || x >= width || y >= height) ? "sea" : land[y * width + x]!;
  const plain = (kind: string) => tileset.tileGroups?.find((group) => group.id === `worldmap-brush-plain-${kind}`)?.tileIds[0];
  const seaTile = plain("sea") ?? 0;
  for (let i = 0; i < land.length; i++) if (land[i] === "sea") map.lowerTiles[i] = seaTile;
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
    const biome = atBiome(x, y);
    if (biome === "sea") continue;
    const counts = new Map<Biome, number>();
    for (const [dx, dy] of AROUND) {
      const other = atBiome(x + dx, y + dy);
      if (other !== biome) counts.set(other, (counts.get(other) ?? 0) + 1);
    }
    let background: Biome | undefined;
    if (counts.has("sea")) background = "sea";
    else for (const [kind, count] of counts) if (!background || count > counts.get(background)!) background = kind;
    const tile = river[y * width + x]
      ? groupOf(tileset, `worldmap-brush-river-${biome}`)?.variantMap?.["0"]
      : background
        ? groupOf(tileset, `worldmap-brush-${biome}-${background}`)?.variantMap?.["0"]
        : plain(biome);
    if (tile !== undefined) map.lowerTiles[y * width + x] = tile;
  }

  const iconsFor = (role: string) => {
    const icons = WORLDMAP_SELECTED_ICONS.filter((icon) => icon.theme === "fantasy" && icon.role === role);
    if (!icons.length) throw new Error(`판타지 ${role} 아이콘이 없다.`);
    return icons;
  };
  const townIcons = iconsFor("large_town");
  const caveIcons = iconsFor("cave");
  const townSize = townIcons[0]!;
  const caveSize = caveIcons[0]!;
  let townAnchor: { x: number; y: number } | undefined;
  const clear = (x: number, y: number, w: number, h: number, biome?: Biome) => {
    for (let dy = 0; dy < h; dy++) for (let dx = 0; dx < w; dx++) {
      const nx = x + dx, ny = y + dy;
      if (nx < 0 || ny < 0 || nx >= width || ny >= height) return false;
      const i = ny * width + nx;
      if (!mask[i] || river[i]) return false;
      if (townAnchor && nx >= townAnchor.x - 1 && nx <= townAnchor.x + townSize.width && ny >= townAnchor.y - 1 && ny <= townAnchor.y + townSize.height) return false;
      if (biome && land[i] !== biome) return false;
    }
    return true;
  };
  const spot = (w: number, h: number, biome: Biome | undefined, prefer: (x: number, y: number) => number) => {
    let best: { x: number; y: number; score: number } | undefined;
    for (let y = 2; y < height - h - 2; y++) for (let x = 2; x < width - w - 2; x++) {
      if (!clear(x, y, w, h + 1, biome)) continue;
      const score = prefer(x, y);
      if (score < 0) continue;
      if (!best || score > best.score) best = { x, y, score };
    }
    return best;
  };
  const mountNear = (x: number, y: number, w: number, h: number) => {
    let best = 0;
    for (let dy = -3; dy <= h + 2; dy++) for (let dx = -3; dx <= w + 2; dx++) {
      const nx = x + dx, ny = y + dy;
      if (nx < 0 || ny < 0 || nx >= width || ny >= height || !mask[ny * width + nx]) continue;
      best = Math.max(best, ridge(nx, ny, seed));
    }
    return best;
  };
  const townAt = spot(townSize.width, townSize.height, "grass", (x, y) => dist[y * width + x]! * 3 + (1 - mountNear(x, y, townSize.width, townSize.height)) * 8 + cellHash(x, y, seed));
  townAnchor = townAt;
  const reachable = new Uint8Array(width * height);
  if (townAt) {
    const origin = (townAt.y + townSize.height) * width + townAt.x + Math.floor(townSize.width / 2);
    const queue = [origin];
    reachable[origin] = 1;
    for (let head = 0; head < queue.length; head++) {
      const cell = queue[head]!;
      const x = cell % width, y = Math.floor(cell / width);
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
        const nx = x + dx, ny = y + dy;
        if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
        const next = ny * width + nx;
        if (reachable[next] || !mask[next]) continue;
        reachable[next] = 1;
        queue.push(next);
      }
    }
  }
  const caveAt = townAt && spot(caveSize.width, caveSize.height, undefined, (x, y) => {
    const ax = x + Math.floor(caveSize.width / 2), ay = y + caveSize.height;
    if (!reachable[ay * width + ax]) return -100;
    if (Math.min(ax, ay, width - 1 - ax, height - 1 - ay) < 6) return -100;
    const far = Math.hypot(ax - townAt.x, ay - townAt.y);
    if (far < 14) return -100;
    return far + mountNear(x, y, caveSize.width, caveSize.height) * 28;
  }) || (townAt && spot(caveSize.width, caveSize.height, undefined, (x, y) => {
    const ax = x + Math.floor(caveSize.width / 2), ay = y + caveSize.height;
    if (!reachable[ay * width + ax] || dist[ay * width + ax]! < 4) return -100;
    return Math.hypot(ax - townAt.x, ay - townAt.y);
  }));
  if (!townAt || !caveAt) throw new Error("마을·던전을 놓을 열린 땅이 없다.");
  const snowyIcon = (icon: { id: string }) => /snow|igloo/i.test(icon.id);
  const pickIcon = (icons: typeof townIcons, at: { x: number; y: number }, salt: number) => {
    const biome = atBiome(at.x + Math.floor(icons[0]!.width / 2), at.y + icons[0]!.height - 1);
    const matched = icons.filter((icon) => snowyIcon(icon) === (biome === "snow"));
    const pool = matched.length ? matched : icons;
    return pool[Math.floor(cellHash(salt, 3, seed) * pool.length)]!;
  };
  const townIcon = pickIcon(townIcons, townAt, 1);
  const caveIcon = pickIcon(caveIcons, caveAt, 2);

  const reserved = new Set<number>();
  const hold = (x: number, y: number, w: number, h: number) => {
    for (let dy = -1; dy <= h; dy++) for (let dx = -1; dx <= w; dx++) {
      const nx = x + dx, ny = y + dy;
      if (nx >= 0 && ny >= 0 && nx < width && ny < height) reserved.add(ny * width + nx);
    }
  };
  hold(townAt.x, townAt.y, townIcon.width, townIcon.height);
  hold(caveAt.x, caveAt.y, caveIcon.width, caveIcon.height);
  const approachOf = (at: { x: number; y: number }, icon: { width: number; height: number }) => ({ x: at.x + Math.floor(icon.width / 2), y: at.y + icon.height });
  const from = approachOf(townAt, townIcon), goal = approachOf(caveAt, caveIcon);
  const prev = new Int32Array(width * height).fill(-1);
  const walk: number[] = [from.y * width + from.x];
  prev[walk[0]!] = walk[0]!;
  let found = false;
  for (let head = 0; head < walk.length && !found; head++) {
    const cell = walk[head]!;
    if (cell === goal.y * width + goal.x) { found = true; break; }
    const x = cell % width, y = Math.floor(cell / width);
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const nx = x + dx, ny = y + dy;
      if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
      const next = ny * width + nx;
      if (prev[next] !== -1 || !mask[next] || river[next] || ridge(nx, ny, seed) > 0.9) continue;
      prev[next] = cell;
      walk.push(next);
    }
  }
  if (found) {
    for (let cell = goal.y * width + goal.x; cell !== from.y * width + from.x; cell = prev[cell]!) {
      const x = cell % width, y = Math.floor(cell / width);
      const onIcon = (at: { x: number; y: number }, icon: { width: number; height: number }) => x >= at.x && x < at.x + icon.width && y >= at.y && y < at.y + icon.height;
      if (onIcon(townAt, townIcon) || onIcon(caveAt, caveIcon)) continue;
      const biome = land[cell]!;
      const tile = groupOf(tileset, `worldmap-brush-road-${biome}`)?.variantMap?.["0"];
      if (tile !== undefined) map.lowerTiles[cell] = tile;
    }
  }

  const cover = (kind: string) => groupOf(tileset, `worldmap-brush-${kind}-any`)?.variantMap?.["0"];
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
    const i = y * width + x;
    if (land[i] === "sea" || river[i] || reserved.has(i)) continue;
    if (dist[i]! < 2) continue;
    if (ridge(x, y, seed) > 0.84) {
      const tile = cover(land[i] === "snow" ? "snowmountain" : "mountain");
      if (tile !== undefined) map.upperTiles[i] = tile;
    }
  }
  const plant = (kind: Biome, brush: string, count: number, salt: number) => {
    let planted = 0;
    for (let n = 0; n < count * 6 && planted < count; n++) {
      const x = 4 + Math.floor(cellHash(n, salt, seed) * (width - 8));
      const y = 4 + Math.floor(cellHash(n, salt + 1, seed) * (height - 8));
      const origin = y * width + x;
      if (land[origin] !== kind || river[origin] || (dist[origin] ?? 0) < 2 || reserved.has(origin)) continue;
      let crowded = false;
      for (let dy = -5; dy <= 5 && !crowded; dy++) for (let dx = -5; dx <= 5; dx++) {
        const nx = x + dx, ny = y + dy;
        if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
        if ((map.upperTiles[ny * width + nx] ?? -1) >= 0 && Math.hypot(dx, dy) < 4) crowded = true;
      }
      if (crowded) continue;
      const radius = 1.3 + cellHash(n, salt + 2, seed) * 2.8;
      const tile = cover(brush);
      if (tile === undefined) continue;
      for (let dy = -6; dy <= 6; dy++) for (let dx = -6; dx <= 6; dx++) {
        const nx = x + dx, ny = y + dy;
        if (nx < 3 || ny < 3 || nx >= width - 3 || ny >= height - 3) continue;
        const cell = ny * width + nx;
        if (land[cell] !== kind || river[cell] || reserved.has(cell) || (dist[cell] ?? 0) < 2) continue;
        if ((map.upperTiles[cell] ?? -1) >= 0) continue;
        const wobble = (fbm(nx / 1.8, ny / 1.8, seed + salt + n) - 0.5) * 1.7;
        if (Math.hypot(dx, dy) < radius + wobble) map.upperTiles[cell] = tile;
      }
      planted++;
    }
  };
  plant("grass", "forest", 7, 30);
  plant("snow", "snowforest", 3, 70);
  plant("sand", "deadforest", 3, 90);
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
    const i = y * width + x;
    if ((map.upperTiles[i] ?? -1) < 0) continue;
    const beside = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => {
      const nx = x + dx!, ny = y + dy!;
      return nx >= 0 && ny >= 0 && nx < width && ny < height && (map.upperTiles[ny * width + nx] ?? -1) >= 0;
    });
    if (!beside) map.upperTiles[i] = -1;
  }
  const points = Array.from({ length: width * height }, (_, i) => ({ x: i % width, y: Math.floor(i / width) }));
  shapeAllAutotileGroupsAround(map, tileset.autotileGroups ?? [], points);

  map.mapRole = "world";
  map.bgm = worldMapDefaultBgm();
  map.characterScale = 0.5;
  map.minimap = { enabled: true, showEvents: true };
  const troop = project.database.troops[0];
  if (troop) {
    map.encounterRate = 28;
    map.troopIds = [troop.id];
  }

  project.maps[map.id] = map;
  appendToTree(project.mapTree, map.id);

  const clearUpper = (at: { x: number; y: number }, icon: { width: number; height: number }) => {
    for (let dy = 0; dy <= icon.height; dy++) for (let dx = 0; dx < icon.width; dx++) {
      const nx = at.x + dx, ny = at.y + dy;
      if (nx >= 0 && ny >= 0 && nx < width && ny < height) map.upperTiles[ny * width + nx] = -1;
    }
  };
  clearUpper(townAt, townIcon);
  clearUpper(caveAt, caveIcon);
  const townPlace = stampSelectedWorldmapIcon(project, map.id, townIcon.id, { x: townAt.x, y: townAt.y });
  const cavePlace = stampSelectedWorldmapIcon(project, map.id, caveIcon.id, { x: caveAt.x, y: caveAt.y });

  const town = linkedRoom(project, "바람마을", "town", "oprn-bgm-world-home", 18, 14);
  const dungeon = linkedRoom(project, "바위굴", "dungeon", "oprn-bgm-world-ruin", 16, 12);
  project.maps[town.map.id] = town.map;
  project.maps[dungeon.map.id] = dungeon.map;
  appendToTree(project.mapTree, town.map.id, map.id);
  appendToTree(project.mapTree, dungeon.map.id, map.id);

  map.events.push(
    gate(genId("ev"), `${town.map.name} 입구`, townPlace.entrance.x, townPlace.entrance.y, { mapId: town.map.id, ...town.door, direction: "up" }),
    gate(genId("ev"), `${dungeon.map.name} 입구`, cavePlace.entrance.x, cavePlace.entrance.y, { mapId: dungeon.map.id, ...dungeon.door, direction: "up" }),
  );
  town.map.events.push(gate(genId("ev"), "세계로", town.door.x, town.map.height - 1, { mapId: map.id, ...townPlace.approach, direction: "down" }));
  dungeon.map.events.push(gate(genId("ev"), "세계로", dungeon.door.x, dungeon.map.height - 1, { mapId: map.id, ...cavePlace.approach, direction: "down" }));

  const start = townPlace.approach;
  const starter = project.maps[project.startMapId];
  const overlayAuthored = !!starter && EXTRA_LAYER_KEYS.some((key) => starter[key]?.some((tile) => key === "shadowBits" ? tile !== 0 : tile >= 0));
  const starterEmpty = !starter || (!overlayAuthored && starter.events.length === 0 && starter.lowerTiles.every((tile) => tile === starter.lowerTiles[0]) && starter.upperTiles.every((tile) => tile < 0));
  if (starterEmpty) {
    project.startMapId = map.id;
    project.startPos = { x: start.x, y: start.y };
  }

  const summary = `월드맵 「${map.name}」 ${width}×${height} (${map.id}). 바다·대륙·설원·사막·숲·산맥. 마을 입구 (${townPlace.entrance.x},${townPlace.entrance.y}) → ${town.map.name}, 던전 입구 (${cavePlace.entrance.x},${cavePlace.entrance.y}) → ${dungeon.map.name}. 걸음은 월드맵에서 절반, 곡은 ${map.bgm.resourceId}.`;
  return { worldMapId: map.id, townMapId: town.map.id, dungeonMapId: dungeon.map.id, start, summary };
}
