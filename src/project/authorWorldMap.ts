// 월드맵 한 장. 외부 월드맵 키트 없이, 저장소에 있는 연결 붓(worldmap_authoring)으로
// 바다·대륙·설원·사막·숲·산맥을 깔고 마을·던전 입구를 잇는다.
// 조수 도구 author_world_map 과 make_place type "world" 가 이 함수를 쓴다.
import { ensureBundledTilesets } from "@/project/defaults/defaultAssets";
import { createBlankMap } from "@/project/defaults/defaultMaps";
import { DEFAULT_TILESET_ID } from "@/project/defaults/constants";
import { shapeAllAutotileGroupsAround } from "@/project/defaults/autotileEngine";
import { WORLDMAP_AUTHORING_ID } from "@/project/defaults/worldmapAuthoring";
import { WORLDMAP_SELECTED_ICONS, WORLDMAP_SELECTED_ID } from "@/project/defaults/worldmapSelected";
import { appendToTree } from "@/project/mapTree";
import { worldMapDefaultBgm } from "@/assets/worldmapBgmAssets";
import { EXTRA_LAYER_KEYS } from "@/project/mapLayers";
import { canMove } from "@/project/collision";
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

/** 타원 감쇠와 여러 겹 잡음. 해안은 가장자리 여백보다 안쪽에서 만과 곶으로 굽는다. */
function continentField(x: number, y: number, seed: number, width: number, height: number): number {
  const wx = (fbm(x / 16, y / 16, seed) - 0.5) * 14 + (fbm(x / 6, y / 6, seed + 4) - 0.5) * 5;
  const wy = (fbm(x / 16, y / 16, seed + 11) - 0.5) * 14 + (fbm(x / 6, y / 6, seed + 19) - 0.5) * 5;
  const px = x + wx, py = y + wy;
  const low = fbm(px / 24, py / 19, seed + 30);
  const bay = fbm(px / 8.5, py / 7.2, seed + 60);
  const fine = fbm(px / 3.6, py / 3.6, seed + 90);
  const grain = valueNoise(px / 1.9, py / 1.9, seed + 95);
  const nx = (x / (width - 1) - 0.5) * 2;
  const ny = (y / (height - 1) - 0.5) * 2;
  const radial = nx * nx * 0.92 + ny * ny * 1.15;
  const edge = Math.min(x, width - 1 - x, y, height - 1 - y);
  if (edge < 2) return -1;
  const margin = edge < 9 ? ((9 - edge) / 9) ** 2 : 0;
  return low * 0.4 + bay * 0.44 + fine * 0.2 + (grain - 0.5) * 0.1 - radial * 0.4 - margin * 1.05;
}

/** 위도에 두 겹 영역 비틀기를 얹는다. 눈·사막 경계가 해안선처럼 만과 곶으로 굽는다. */
function climate(x: number, y: number, seed: number, height: number): Biome {
  const wx = (fbm(x / 9, y / 9, seed + 141) - 0.5) * 16 + (fbm(x / 3.5, y / 3.5, seed + 143) - 0.5) * 6;
  const wy = (fbm(x / 8, y / 8, seed + 147) - 0.5) * 30 + (fbm(x / 3.2, y / 3.2, seed + 149) - 0.5) * 11;
  const px = x + wx, py = y + wy;
  const latitude = py / height + (fbm(px / 7, py / 6, seed + 8) - 0.5) * 0.12 + (valueNoise(x / 2.4, y / 2.4, seed + 151) - 0.5) * 0.09;
  if (latitude < 0.3) return "snow";
  if (latitude > 0.78) return "sand";
  return "grass";
}

/** 2×2 덩이에 들지 못한 칸. 연결 붓은 이보다 가는 땅·물·눈을 줄이나 점으로 그린다. */
function inBlock(i: number, width: number, height: number, same: (cell: number) => boolean): boolean {
  const x = i % width, y = Math.floor(i / width);
  for (const [ox, oy] of [[0, 0], [-1, 0], [0, -1], [-1, -1]] as const) {
    const bx = x + ox, by = y + oy;
    if (bx < 0 || by < 0 || bx + 1 >= width || by + 1 >= height) continue;
    const c = by * width + bx;
    if (same(c) && same(c + 1) && same(c + width) && same(c + width + 1)) return true;
  }
  return false;
}

/**
 * 한 줄로 길게 곧은 경계를 2~4칸 마디로 끊어 한두 칸씩 밀거나 판다.
 * 칸 단위 지도에서 잡음만으로는 해안·설원 경계에 자로 그은 계단이 남는다.
 */
function breakRuns(width: number, height: number, seed: number, inside: (i: number) => boolean, set: (i: number, on: boolean) => void, can: (i: number, on: boolean) => boolean): void {
  for (const [dx, dy] of [[0, -1], [0, 1], [-1, 0], [1, 0]] as const) {
    const ax = dy ? 1 : 0, ay = dy ? 0 : 1;
    const edge = (x: number, y: number) => x >= 1 && y >= 1 && x < width - 1 && y < height - 1
      && x + dx >= 0 && y + dy >= 0 && x + dx < width && y + dy < height
      && inside(y * width + x) && !inside((y + dy) * width + x + dx);
    const runs: number[][] = [];
    const used = new Uint8Array(width * height);
    for (let y = 1; y < height - 1; y++) for (let x = 1; x < width - 1; x++) {
      if (used[y * width + x] || !edge(x, y) || edge(x - ax, y - ay)) continue;
      const run: number[] = [];
      for (let cx = x, cy = y; edge(cx, cy); cx += ax, cy += ay) { run.push(cy * width + cx); used[cy * width + cx] = 1; }
      if (run.length >= 5) runs.push(run);
    }
    for (const run of runs) {
      const salt = run[0]! * 7 + dx * 3 + dy * 5;
      // 경계를 잡음 곡선만큼 밀고 판다. 양 끝은 0으로 줄여 이웃 경계와 이어지고,
      // 한 칸짜리 마디는 이웃 마디에 붙여 2×2 덩이를 지킨다. 톱니처럼 고른 홈은 생기지 않는다.
      const amp = Math.min(2, 0.9 + run.length / 9);
      const phase = cellHash(salt, 1, seed) * 50;
      const profile = run.map((_, j) => {
        const taper = Math.sin(Math.PI * (j + 0.5) / run.length);
        return Math.max(-2, Math.min(2, Math.round((valueNoise(phase + j / 3.4, salt % 97, seed + 91) - 0.5) * 2.6 * amp * Math.min(1, taper * 1.6))));
      });
      for (let pass = 0; pass < 3; pass++) for (let j = 0; j < profile.length; j++) {
        const prev = profile[j - 1], next = profile[j + 1];
        if (profile[j] === prev || profile[j] === next) continue;
        profile[j] = prev ?? next ?? 0;
      }
      for (const [j, cell] of run.entries()) {
        const depth = profile[j]!;
        if (!depth) continue;
        const x = cell % width, y = Math.floor(cell / width);
        for (let d = 0; d < Math.abs(depth); d++) {
          const nx = depth > 0 ? x + dx * (d + 1) : x - dx * d, ny = depth > 0 ? y + dy * (d + 1) : y - dy * d;
          if (nx < 1 || ny < 1 || nx >= width - 1 || ny >= height - 1) break;
          const next = ny * width + nx;
          if (depth > 0 ? !can(next, true) : !inside(next) || !can(next, false)) break;
          set(next, depth > 0);
        }
      }
    }
  }
}

function ridge(x: number, y: number, seed: number): number {
  const wx = (fbm(x / 11, y / 11, seed + 3) - 0.5) * 18;
  const wy = (fbm(x / 11, y / 11, seed + 8) - 0.5) * 14;
  // 잔 비틀기를 더해 능선이 자로 그은 선이 아니라 구불한 사슬이 된다.
  const jx = (fbm(x / 4, y / 4, seed + 13) - 0.5) * 7, jy = (fbm(x / 4, y / 4, seed + 17) - 0.5) * 7;
  const n = fbm((x + wx + jx) / 16, (y + wy + jy) / 13, seed + 100);
  return 1 - Math.abs(n * 2 - 1);
}

/** 능선 값의 마루만. 두꺼운 산맥은 이 선을 1~2칸 넓혀 만든다. */
function ridgeCenter(x: number, y: number, seed: number): boolean {
  const here = ridge(x, y, seed);
  if (here < 0.74) return false;
  const across = Math.abs(ridge(x + 1, y, seed) - ridge(x - 1, y, seed));
  const along = Math.abs(ridge(x, y + 1, seed) - ridge(x, y - 1, seed));
  if (across >= along) return here > ridge(x + 1, y, seed) && here >= ridge(x - 1, y, seed);
  return here > ridge(x, y + 1, seed) && here >= ridge(x, y - 1, seed);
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
  if (tileset.tileSize !== 16 || !project.tilesets[WORLDMAP_SELECTED_ID]) throw new Error("16px 월드맵 연결 붓과 아이콘 타일셋이 필요하다.");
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
    if (count / mask.length > 0.5) lo = mid;
    else hi = mid;
  }
  mask = sampleMask((lo + hi) / 2);
  for (let pass = 0; pass < 3; pass++) {
    const next = new Uint8Array(mask);
    for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
      const i = y * width + x;
      const edge = Math.min(x, width - 1 - x, y, height - 1 - y);
      if (edge < 3) { next[i] = 0; continue; }
      let around = 0, orthogonal = 0;
      for (const [dx, dy] of AROUND) {
        const nx = x + dx, ny = y + dy;
        if (nx < 0 || ny < 0 || nx >= width || ny >= height || !mask[ny * width + nx]) continue;
        around++;
        if (dx === 0 || dy === 0) orthogonal++;
      }
      // 한 칸 튀어나온 톱니와, 육지로 세 면이 막힌 한 칸 홈만 깎는다.
      if (mask[i] && orthogonal <= 1) next[i] = 0;
      else if (!mask[i] && orthogonal >= 3 && around >= 5) next[i] = 1;
    }
    mask.set(next);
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
  {
    let best = -1, bestDry = 1;
    for (let y = 4; y < height - 4; y++) for (let x = 4; x < width - 4; x++) {
      const i = y * width + x;
      if (!mask[i] || dist[i]! < 7) continue;
      const wet = fbm(x / 10, y / 10, seed + 160);
      if (wet < bestDry) { bestDry = wet; best = i; }
    }
    if (best >= 0 && bestDry < 0.4) {
      const cx = best % width, cy = Math.floor(best / width);
      const radius = 2.2 + cellHash(1, 12, seed) * 1.4;
      for (let dy = -6; dy <= 6; dy++) for (let dx = -6; dx <= 6; dx++) {
        const nx = cx + dx, ny = cy + dy;
        if (nx < 2 || ny < 2 || nx >= width - 2 || ny >= height - 2) continue;
        if (dist[ny * width + nx]! < 4) continue;
        const wobble = (fbm(nx / 2.6, ny / 2.6, seed + 180) - 0.5) * 1.6;
        if (Math.hypot(dx, dy) < radius + wobble) { mask[ny * width + nx] = 0; land[ny * width + nx] = "sea"; }
      }
    }
  }
  for (let pass = 0; pass < 2; pass++) {
    const next = new Uint8Array(mask);
    for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
      const i = y * width + x;
      if (Math.min(x, width - 1 - x, y, height - 1 - y) < 3) { next[i] = 0; continue; }
      let around = 0, orthogonal = 0;
      for (const [dx, dy] of AROUND) {
        const nx = x + dx, ny = y + dy;
        if (nx < 0 || ny < 0 || nx >= width || ny >= height || !mask[ny * width + nx]) continue;
        around++;
        if (dx === 0 || dy === 0) orthogonal++;
      }
      if (mask[i] && orthogonal <= 1) next[i] = 0;
      else if (!mask[i] && orthogonal >= 3 && around >= 5) next[i] = 1;
    }
    mask.set(next);
  }
  // 호수 모서리를 깎는다. 작은 원을 칸으로 찍으면 네모난 웅덩이가 된다.
  {
    const lake = new Uint8Array(width * height);
    const seen = new Uint8Array(width * height);
    for (let start = 0; start < mask.length; start++) {
      if (mask[start] || seen[start]) continue;
      const body: number[] = [];
      const stack = [start];
      seen[start] = 1;
      let open = false;
      while (stack.length) {
        const cell = stack.pop()!;
        body.push(cell);
        const x = cell % width, y = Math.floor(cell / width);
        if (x === 0 || y === 0 || x === width - 1 || y === height - 1) open = true;
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
          const nx = x + dx, ny = y + dy;
          if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
          const next = ny * width + nx;
          if (mask[next] || seen[next]) continue;
          seen[next] = 1;
          stack.push(next);
        }
      }
      if (open) continue;
      // 열여섯 칸이 안 되는 호수는 네모난 구멍으로 보인다. 땅으로 메운다.
      if (body.length < 16) { for (const cell of body) mask[cell] = 1; continue; }
      const xs = body.map((c) => c % width), ys = body.map((c) => Math.floor(c / width));
      const spanX = Math.max(...xs) - Math.min(...xs) + 1, spanY = Math.max(...ys) - Math.min(...ys) + 1;
      if (Math.min(spanX, spanY) < 3 || Math.max(spanX, spanY) < 4) continue;
      for (const cell of body) lake[cell] = 1;
    }
    const cut: number[] = [];
    for (let i = 0; i < lake.length; i++) {
      if (!lake[i]) continue;
      const x = i % width, y = Math.floor(i / width);
      for (const [dx, dy] of [[1, 1], [1, -1], [-1, 1], [-1, -1]] as const) {
        if (mask[y * width + x + dx] && mask[(y + dy) * width + x] && mask[(y + dy) * width + x + dx]) { cut.push(i); break; }
      }
    }
    for (const cell of cut) mask[cell] = 1;
  }
  for (let round = 0; round < 1; round++) breakRuns(width, height, seed + round * 7, (i) => mask[i] === 1, (i, on) => { mask[i] = on ? 1 : 0; },
    (i) => { const x = i % width, y = Math.floor(i / width); return Math.min(x, y, width - 1 - x, height - 1 - y) >= 3; });
  for (let pass = 0; pass < 8; pass++) {
    let changed = false;
    for (let y = 3; y < height - 3; y++) for (let x = 3; x < width - 3; x++) {
      const i = y * width + x;
      const here = mask[i];
      if (inBlock(i, width, height, (c) => mask[c] === here)) continue;
      mask[i] = here ? 0 : 1;
      changed = true;
    }
    if (!changed) break;
  }
  // 모서리를 깎고 다듬은 뒤에도 작게 남은 호수는 메운다.
  {
    const water = new Uint8Array(width * height);
    for (let i = 0; i < mask.length; i++) water[i] = mask[i] ? 0 : 1;
    keepBodies(water, width, height, 12);
    for (let i = 0; i < mask.length; i++) if (!mask[i] && !water[i]) mask[i] = 1;
  }
  keepBodies(mask, width, height, 6);
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
    const i = y * width + x;
    land[i] = mask[i] ? climate(x, y, seed, height) : "sea";
  }
  // 섞인 점은 다수 쪽으로, 2×2 덩이에 못 드는 눈·모래는 이웃 땅으로 돌린다.
  const neighborBiome = (i: number, not: Biome): Biome | undefined => {
    const x = i % width, y = Math.floor(i / width);
    const counts = new Map<Biome, number>();
    for (const [dx, dy] of AROUND) {
      const other = land[(y + dy) * width + x + dx];
      if (!other || other === "sea" || other === not) continue;
      counts.set(other, (counts.get(other) ?? 0) + 1);
    }
    let best: Biome | undefined, most = 0;
    for (const [biome, count] of counts) if (count > most) { most = count; best = biome; }
    return best;
  };
  for (let pass = 0; pass < 2; pass++) {
    const next = land.slice();
    for (let y = 1; y < height - 1; y++) for (let x = 1; x < width - 1; x++) {
      const i = y * width + x;
      const here = land[i]!;
      if (here === "sea") continue;
      let own = 0, other = 0;
      for (const [dx, dy] of AROUND) {
        const n = land[(y + dy) * width + x + dx]!;
        if (n === here) own++;
        else if (n !== "sea") other++;
      }
      if (own <= 2 && other >= 4) next[i] = neighborBiome(i, here) ?? here;
    }
    land.splice(0, land.length, ...next);
  }
  for (const kind of ["snow", "sand"] as const) {
    for (let round = 0; round < 1; round++) breakRuns(width, height, seed + 300 + round * 11 + (kind === "sand" ? 50 : 0), (i) => land[i] === kind,
      (i, on) => { land[i] = on ? kind : "grass"; },
      (i, on) => land[i] !== "sea" && (on ? land[i] === "grass" : true));
  }
  for (let pass = 0; pass < 10; pass++) {
    let changed = false;
    for (let y = 1; y < height - 1; y++) for (let x = 1; x < width - 1; x++) {
      const i = y * width + x;
      const here = land[i]!;
      if (here === "sea") continue;
      const fits = here === "grass"
        ? inBlock(i, width, height, (c) => land[c] === "grass" || land[c] === "sea")
        : inBlock(i, width, height, (c) => land[c] === here);
      if (fits) continue;
      land[i] = neighborBiome(i, here) ?? "grass";
      changed = true;
    }
    if (!changed) break;
  }
  // 본 설원·사막에서 떨어진 작은 눈·모래 조각은 둘레 땅으로 돌린다. 풀밭 가운데 눈 웅덩이는 어색하다.
  {
    const seen = new Uint8Array(width * height);
    for (let start = 0; start < land.length; start++) {
      const kind = land[start];
      if (seen[start] || (kind !== "snow" && kind !== "sand")) continue;
      const body: number[] = [];
      const stack = [start];
      seen[start] = 1;
      while (stack.length) {
        const cell = stack.pop()!;
        body.push(cell);
        const x = cell % width, y = Math.floor(cell / width);
        for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
          const next = (y + dy) * width + x + dx;
          if (x + dx < 0 || y + dy < 0 || x + dx >= width || y + dy >= height || seen[next] || land[next] !== kind) continue;
          seen[next] = 1;
          stack.push(next);
        }
      }
      // 모래는 바닷가에 붙어야 해변·사막으로 읽힌다. 내륙에 작게 뜬 모래는 산 틈으로 네모나게 비친다.
      const beach = kind === "sand" && body.some((cell) => AROUND.some(([dx, dy]) => land[cell + dy * width + dx] === "sea"));
      if (body.length < 14 || (kind === "sand" && !beach && body.length < 60)) for (const cell of body) land[cell] = "grass";
    }
  }
  const ocean = new Uint8Array(width * height);
  dist.fill(999);
  queue.length = 0;
  for (let i = 0; i < mask.length; i++) {
    if (mask[i]) continue;
    const x = i % width, y = Math.floor(i / width);
    if (x === 0 || y === 0 || x === width - 1 || y === height - 1) { ocean[i] = 1; queue.push(i); }
  }
  for (let head = 0; head < queue.length; head++) {
    const cell = queue[head]!;
    const x = cell % width, y = Math.floor(cell / width);
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const nx = x + dx, ny = y + dy;
      if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
      const next = ny * width + nx;
      if (mask[next] || ocean[next]) continue;
      ocean[next] = 1;
      queue.push(next);
    }
  }
  queue.length = 0;
  for (let i = 0; i < ocean.length; i++) if (ocean[i]) { dist[i] = 0; queue.push(i); }
  for (let head = 0; head < queue.length; head++) {
    const cell = queue[head]!;
    const x = cell % width, y = Math.floor(cell / width);
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const nx = x + dx, ny = y + dy;
      if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
      const next = ny * width + nx;
      if (!mask[next] || dist[next]! <= dist[cell]! + 1) continue;
      dist[next] = dist[cell]! + 1;
      queue.push(next);
    }
  }
  const shore = new Uint16Array(width * height);
  shore.fill(999);
  const waterQueue: number[] = [];
  for (let i = 0; i < mask.length; i++) if (!mask[i]) { shore[i] = 0; waterQueue.push(i); }
  for (let head = 0; head < waterQueue.length; head++) {
    const cell = waterQueue[head]!;
    const x = cell % width, y = Math.floor(cell / width);
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const nx = x + dx, ny = y + dy;
      if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
      const next = ny * width + nx;
      if (!mask[next] || shore[next]! <= shore[cell]! + 1) continue;
      shore[next] = shore[cell]! + 1;
      waterQueue.push(next);
    }
  }
  const river = new Uint8Array(width * height);
  const riverHead = new Set<number>();
  const inside = (x: number, y: number) => x >= 2 && y >= 2 && x < width - 2 && y < height - 2;
  const touchesWater = (cell: number) => {
    const x = cell % width, y = Math.floor(cell / width);
    return ([[1, 0], [-1, 0], [0, 1], [0, -1]] as const).some(([dx, dy]) => !mask[(y + dy) * width + x + dx]);
  };
  // 물가 거리의 내리막. 5×5 창으로 고르게 해서 정수 거리장의 계단을 무시한다.
  const downhill = (px: number, py: number): [number, number] => {
    const cx = Math.floor(px), cy = Math.floor(py);
    const here = dist[cy * width + cx] ?? 0;
    let gx = 0, gy = 0;
    for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) {
      if (!dx && !dy) continue;
      const nx = cx + dx, ny = cy + dy;
      if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
      const fall = here - (dist[ny * width + nx] ?? 0);
      const len = Math.hypot(dx, dy);
      gx += fall * dx / len / len;
      gy += fall * dy / len / len;
    }
    return [gx, gy];
  };
  /** 실수 좌표로 굽이치며 흘러 칸으로 옮긴다. 대각 이동은 한 칸 비껴 찍어 강이 끊기지 않는다. */
  const traceRiver = (sx: number, sy: number): number[] | undefined => {
    let px = sx + 0.5, py = sy + 0.5;
    const [g0x, g0y] = downhill(px, py);
    if (!g0x && !g0y) return undefined;
    let heading = Math.atan2(g0y, g0x);
    const phase = cellHash(sx, sy, seed + 51) * Math.PI * 2;
    const wave = 8 + cellHash(sx, sy, seed + 52) * 5;
    const cells = [sy * width + sx];
    const order = new Map<number, number>([[cells[0]!, 0]]);
    let travelled = 0;
    const accept = (cell: number): "ok" | "end" | "fail" => {
      const x = cell % width, y = Math.floor(cell / width);
      if (!inside(x, y) || !mask[cell] || order.has(cell)) return "fail";
      const last = cells.length - 1;
      for (const [dx, dy] of AROUND) {
        const index = order.get((y + dy) * width + x + dx);
        if (index === undefined) continue;
        // 바로 앞 칸(대각이면 그 앞 칸까지)만 닿을 수 있다. 강이 제 몸에 붙으면 웅덩이처럼 보인다.
        if (index < last - (dx && dy ? 1 : 0)) return "fail";
      }
      order.set(cell, cells.length);
      cells.push(cell);
      return touchesWater(cell) ? "end" : "ok";
    };
    for (let step = 0; step < 700; step++) {
      const [gx, gy] = downhill(px, py);
      let want = gx || gy ? Math.atan2(gy, gx) : heading;
      // 바다가 가까우면 굽이를 줄여 물로 곧장 든다. 해안을 따라 나란히 흐르면 운하처럼 보인다.
      const calm = Math.min(1, ((shore[Math.floor(py) * width + Math.floor(px)] ?? 0) - 1) / 4);
      const swing = Math.sin(travelled / wave * Math.PI * 2 + phase) * 0.95 + (valueNoise(travelled / 4, 0.5, seed + 57) - 0.5) * 1.0;
      want += swing * Math.max(0, calm);
      let turn = want - heading;
      while (turn > Math.PI) turn -= Math.PI * 2;
      while (turn < -Math.PI) turn += Math.PI * 2;
      heading += turn * 0.42;
      px += Math.cos(heading) * 0.4;
      py += Math.sin(heading) * 0.4;
      travelled += 0.4;
      const cx = Math.floor(px), cy = Math.floor(py);
      const last = cells[cells.length - 1]!;
      const lx = last % width, ly = Math.floor(last / width);
      if (cx === lx && cy === ly) continue;
      const steps: number[] = [];
      if (cx !== lx && cy !== ly) {
        // 대각으로 건너뛰면 실제 곡선에 더 가까운 옆 칸을 먼저 찍는다.
        const a = { x: cx, y: ly }, b = { x: lx, y: cy };
        const da = Math.hypot(a.x + 0.5 - px, a.y + 0.5 - py), db = Math.hypot(b.x + 0.5 - px, b.y + 0.5 - py);
        const first = da <= db ? a : b, second = da <= db ? b : a;
        steps.push(mask[first.y * width + first.x] && !order.has(first.y * width + first.x) ? first.y * width + first.x : second.y * width + second.x);
      }
      steps.push(cy * width + cx);
      for (const cell of steps) {
        const verdict = accept(cell);
        if (verdict === "fail") return undefined;
        if (verdict === "end") return cells.length >= 16 ? cells : undefined;
      }
      // 같은 방향으로 서너 칸 넘게 곧게 가면 흐름을 비튼다. 직선 마디와 직각 꺾임만 이어지면 운하처럼 보인다.
      const n = cells.length;
      if (n >= 5) {
        const step = (k: number) => cells[k]! - cells[k - 1]!;
        const limit = 3 + Math.floor(cellHash(n, sx, seed + 58) * 2);
        let run = 1;
        while (run < limit && n - 1 - run >= 1 && step(n - 1 - run) === step(n - 1)) run++;
        if (run >= limit) {
          const ax = Math.sign(cells[n - 1]! % width - cells[n - 2]! % width), ay = Math.sign(Math.floor(cells[n - 1]! / width) - Math.floor(cells[n - 2]! / width));
          const along = Math.atan2(ay, ax);
          const side = Math.sign(Math.sin(want - along)) || (swing >= 0 ? 1 : -1);
          // 방향만 틀면 다음 걸음에 도로 곧아진다. 옆 칸을 바로 찍어 물길이 한 칸 비껴 나간다.
          const sx2 = -ay * side, sy2 = ax * side;
          const lx2 = cells[n - 1]! % width, ly2 = Math.floor(cells[n - 1]! / width);
          const verdict = accept((ly2 + sy2) * width + lx2 + sx2);
          if (verdict === "fail") return undefined;
          if (verdict === "end") return cells.length >= 16 ? cells : undefined;
          px = lx2 + sx2 + 0.5 + ax * 0.3;
          py = ly2 + sy2 + 0.5 + ay * 0.3;
          heading = along + side * 0.6;
        }
      }
    }
    return undefined;
  };
  /** 하구로 갈수록 넓어진다. 뒤쪽 삼분의 일은 2×2, 마지막 마디는 3×3 붓으로 덧칠해 굽이에서도 너비가 고르다. */
  const widen = (cells: number[]) => {
    const from = Math.floor(cells.length * 0.66);
    const broad = Math.floor(cells.length * 0.88);
    const index = new Map(cells.map((cell, i) => [cell, i]));
    const tail = cells.slice(from);
    const first = tail[0]!, last = tail[tail.length - 1]!;
    const hx = last % width - first % width, hy = Math.floor(last / width) - Math.floor(first / width);
    let best: { cells: number[]; room: number } | undefined;
    for (const [ox, oy] of [[1, 1], [1, -1], [-1, 1], [-1, -1]] as const) {
      // 흐름과 같은 쪽으로 덧칠하면 너비가 늘지 않는다. 흐름을 가로지르는 쪽만 쓴다.
      if (ox * Math.sign(hx) + oy * Math.sign(hy) === 2) continue;
      const extra = new Set<number>();
      let room = 0, ok = true;
      for (const [t, cell] of tail.entries()) {
        const x = cell % width, y = Math.floor(cell / width);
        const brush: (readonly [number, number])[] = [[ox, 0], [0, oy], [ox, oy]];
        if (from + t >= broad) brush.push([ox * 2, 0], [0, oy * 2], [ox * 2, oy], [ox, oy * 2], [ox * 2, oy * 2]);
        for (const [dx, dy] of brush) {
          const nx = x + dx, ny = y + dy, next = ny * width + nx;
          if (index.has(next) || extra.has(next)) continue;
          if (!inside(nx, ny)) { ok = false; break; }
          if (!mask[next]) continue;
          if (AROUND.some(([ex, ey]) => (index.get((ny + ey) * width + nx + ex) ?? cells.length) < from - 2)) { ok = false; break; }
          extra.add(next);
          room += shore[next] ?? 0;
        }
        if (!ok) break;
      }
      if (ok && (!best || room > best.room)) best = { cells: [...extra], room };
    }
    return best ? [...cells, ...best.cells] : cells;
  };
  // 샘은 산맥 속에 둔다. 산 칸이 샘을 감싸 강이 산에서 흘러나온다. 들 한가운데서 솟는 강은 어색하다.
  const ridgeLines: { x: number; y: number }[] = [];
  for (let y = 2; y < height - 2; y++) for (let x = 2; x < width - 2; x++) {
    if (mask[y * width + x] && dist[y * width + x]! >= 2 && ridgeCenter(x, y, seed)) ridgeLines.push({ x, y });
  }
  const springs: { x: number; y: number; far: number }[] = [];
  for (let y = 3; y < height - 3; y++) for (let x = 3; x < width - 3; x++) {
    if (!mask[y * width + x] || shore[y * width + x]! < 6) continue;
    let nearest = 99;
    for (const line of ridgeLines) nearest = Math.min(nearest, Math.hypot(line.x - x, line.y - y));
    if (nearest >= 0.9 && nearest <= 1.9) springs.push({ x, y, far: shore[y * width + x]! + cellHash(x, y, seed + 61) });
  }
  springs.sort((a, b) => b.far - a.far);
  // 가장 긴 물길을 고른다. 바다까지 가는 강이 웅덩이에 닿고 끝나는 강보다 낫다.
  let traced: number[] | undefined, tracedScore = 0;
  for (const spring of springs.slice(0, 160)) {
    const cells = traceRiver(spring.x, spring.y);
    if (!cells) continue;
    const end = cells[cells.length - 1]!;
    const ex = end % width, ey = Math.floor(end / width);
    const toOcean = ([[1, 0], [-1, 0], [0, 1], [0, -1]] as const).some(([dx, dy]) => ocean[(ey + dy) * width + ex + dx]);
    const score = Math.min(cells.length, 46) + (toOcean ? 12 : 0);
    if (score > tracedScore) { traced = cells; tracedScore = score; }
  }
  if (traced) {
    for (const cell of widen(traced)) river[cell] = 1;
    for (const cell of traced.slice(0, 3)) riverHead.add(cell);
  }
  // 물에 닿는 끝 칸은 물로 연다. 강 둑이 바닷가 칸보다 길게 바다로 삐져나오지 않는다.
  for (const cell of [...river.keys()].filter((i) => river[i] && touchesWater(i))) {
    river[cell] = 0;
    mask[cell] = 0;
    land[cell] = "sea";
  }
  // 하구 옆에 남은 한 칸짜리 곶은 지운다.
  for (let pass = 0; pass < 3; pass++) {
    let changed = false;
    for (let y = 2; y < height - 2; y++) for (let x = 2; x < width - 2; x++) {
      const i = y * width + x;
      if (!mask[i] || river[i] || inBlock(i, width, height, (c) => mask[c] === 1)) continue;
      mask[i] = 0;
      land[i] = "sea";
      changed = true;
    }
    if (!changed) break;
  }
  const crests: { x: number; y: number }[] = [];
  for (let y = 2; y < height - 2; y++) for (let x = 2; x < width - 2; x++) {
    if (!mask[y * width + x] || river[y * width + x] || dist[y * width + x]! < 2) continue;
    if (ridgeCenter(x, y, seed)) crests.push({ x, y });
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
    // 경계는 위에 얹히는 쪽에서만 그린다. 풀이 눈·모래를 다시 그리면 흰 줄이 풀밭으로 나간다.
    let background: Biome | undefined;
    if (counts.has("sea")) background = "sea";
    else if (biome === "snow" && counts.has("grass")) background = "grass";
    else if (biome === "snow" && counts.has("sand")) background = "sand";
    else if (biome === "sand" && counts.has("grass")) background = "grass";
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
  // 마을은 물에서 조금만 떨어지면 된다. 가장 깊은 내륙은 동굴 몫으로 남긴다.
  const townAt = spot(townSize.width, townSize.height, "grass", (x, y) => Math.min(dist[y * width + x]!, 6) * 3 + (1 - mountNear(x, y, townSize.width, townSize.height)) * 8 + cellHash(x, y, seed));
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
  const footprintInland = (x: number, y: number, w: number, h: number) => {
    let nearest = 99;
    for (let dy = 0; dy < h; dy++) for (let dx = 0; dx < w; dx++) nearest = Math.min(nearest, shore[(y + dy) * width + (x + dx)] ?? 0);
    return nearest;
  };
  const caveAt = townAt && spot(caveSize.width, caveSize.height, undefined, (x, y) => {
    const ax = x + Math.floor(caveSize.width / 2), ay = y + caveSize.height;
    if (!reachable[ay * width + ax]) return -100;
    const inland = footprintInland(x, y, caveSize.width, caveSize.height);
    if (inland < 10 || atBiome(x + Math.floor(caveSize.width / 2), y + caveSize.height - 1) === "snow") return -100;
    let snowNear = 99;
    for (let dy = -5; dy <= caveSize.height + 4; dy++) for (let dx = -5; dx <= caveSize.width + 4; dx++) {
      const nx = x + dx, ny = y + dy;
      if (nx < 0 || ny < 0 || nx >= width || ny >= height || land[ny * width + nx] !== "snow") continue;
      snowNear = Math.min(snowNear, Math.hypot(dx, dy));
    }
    if (snowNear < 4) return -100;
    let nearestCrest = 99;
    for (let dy = 0; dy <= caveSize.height; dy++) for (let dx = 0; dx < caveSize.width; dx++) {
      for (const crest of crests) nearestCrest = Math.min(nearestCrest, Math.hypot(crest.x - (x + dx), crest.y - (y + dy)));
    }
    if (nearestCrest < 1 || nearestCrest > 4) return -100;
    const hills = mountNear(x, y, caveSize.width, caveSize.height);
    const far = Math.hypot(ax - townAt.x, ay - townAt.y);
    if (far < 12) return -100;
    return hills * 40 + inland + Math.min(far, 20);
  }) || (townAt && spot(caveSize.width, caveSize.height, undefined, (x, y) => {
    const ax = x + Math.floor(caveSize.width / 2), ay = y + caveSize.height;
    const far = Math.hypot(ax - townAt.x, ay - townAt.y);
    const inland = footprintInland(x, y, caveSize.width, caveSize.height);
    let nearestCrest = 99;
    for (const crest of crests) nearestCrest = Math.min(nearestCrest, Math.hypot(crest.x - ax, crest.y - ay));
    if (!reachable[ay * width + ax] || inland < 10 || nearestCrest > 8 || far < 12 || atBiome(ax, ay - 1) === "snow") return -100;
    return mountNear(x, y, caveSize.width, caveSize.height) * 20 + (6 - nearestCrest) * 4 + inland;
  }));
  if (!townAt || !caveAt) throw new Error("마을·던전을 놓을 열린 땅이 없다.");
  // 그림이 딛고 선 땅(시트의 ground)이 놓일 자리와 같아야 한다. 눈 지붕 마을이 풀밭에, 부두 마을이 내륙에 서지 않는다.
  const pickIcon = (icons: typeof townIcons, at: { x: number; y: number }, salt: number) => {
    const biome = atBiome(at.x + Math.floor(icons[0]!.width / 2), at.y + icons[0]!.height - 1);
    const want = biome === "snow" ? "snow" : "land";
    const matched = icons.filter((icon) => (icon.ground ?? "land") === want);
    const pool = matched.length ? matched : icons.filter((icon) => icon.ground !== "water");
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
  const plainUnder = (at: { x: number; y: number }, icon: { width: number; height: number }) => {
    const biome = land[at.y * width + at.x];
    const tile = plain(biome && biome !== "sea" ? biome : "grass");
    if (tile === undefined) return;
    for (let dy = 0; dy <= icon.height; dy++) for (let dx = -1; dx <= icon.width; dx++) {
      const nx = at.x + dx, ny = at.y + dy;
      if (nx < 0 || ny < 0 || nx >= width || ny >= height || !mask[ny * width + nx] || river[ny * width + nx]) continue;
      map.lowerTiles[ny * width + nx] = tile;
    }
  };
  plainUnder(townAt, townIcon);
  plainUnder(caveAt, caveIcon);

  const cover = (kind: string) => groupOf(tileset, `worldmap-brush-${kind}-any`)?.variantMap?.["0"];
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
    const i = y * width + x;
    if (land[i] === "sea" || river[i] || reserved.has(i) || dist[i]! < 2) continue;
    let nearest = 99;
    for (const crest of crests) {
      const gap = Math.hypot(crest.x - x, crest.y - y);
      if (gap < nearest) nearest = gap;
    }
    // 띠 너비를 칸마다 흔들어 산맥 가장자리가 자로 그은 벽이 되지 않게 한다.
    const band = 1.05 + fbm(x / 4, y / 4, seed + 240) * 1.1 + (valueNoise(x / 1.6, y / 1.6, seed + 244) - 0.5) * 0.9;
    if (nearest > band) continue;
    const tile = cover(land[i] === "snow" ? "snowmountain" : "mountain");
    if (tile !== undefined) map.upperTiles[i] = tile;
  }
  for (let pass = 0; pass < 2; pass++) {
    const grow: { i: number; tile: number }[] = [];
    for (let y = 2; y < height - 2; y++) for (let x = 2; x < width - 2; x++) {
      const i = y * width + x;
      const tile = map.upperTiles[i] ?? -1;
      const kind = tileset.tileMeta?.[tile]?.tags?.[1];
      if (kind !== "mountain" && kind !== "snowmountain") continue;
      const friends = [[1, 0], [-1, 0], [0, 1], [0, -1]].filter(([dx, dy]) => {
        const next = tileset.tileMeta?.[map.upperTiles[(y + dy!) * width + (x + dx!)] ?? -1]?.tags?.[1];
        return next === "mountain" || next === "snowmountain";
      });
      if (friends.length !== 1) continue;
      const [dx, dy] = friends[0]!;
      const px = -dy, py = dx;
      for (const sign of [1, -1]) {
        const nx = x + px * sign, ny = y + py * sign;
        const cell = ny * width + nx;
        if (nx < 2 || ny < 2 || nx >= width - 2 || ny >= height - 2) continue;
        if (land[cell] === "sea" || river[cell] || reserved.has(cell) || (map.upperTiles[cell] ?? -1) >= 0) continue;
        grow.push({ i: cell, tile });
        break;
      }
    }
    for (const cell of grow) if ((map.upperTiles[cell.i] ?? -1) < 0) map.upperTiles[cell.i] = cell.tile;
  }
  /** 위층 덮개(산·숲)도 2×2 덩이로만 남긴다. 한 줄짜리 능선은 옆 칸을 채우고, 채울 수 없으면 지운다. */
  const thickenCover = (isKind: (tile: number) => boolean, tileFor: (cell: number) => number | undefined, canGrow: (cell: number) => boolean) => {
    for (let pass = 0; pass < 4; pass++) {
      let changed = false;
      for (let i = 0; i < map.upperTiles.length; i++) {
        const here = map.upperTiles[i] ?? -1;
        if (!isKind(here) || inBlock(i, width, height, (c) => isKind(map.upperTiles[c] ?? -1))) continue;
        const x = i % width, y = Math.floor(i / width);
        let best: number[] | undefined;
        for (const [ox, oy] of [[0, 0], [-1, 0], [0, -1], [-1, -1]] as const) {
          const bx = x + ox, by = y + oy;
          if (bx < 0 || by < 0 || bx + 1 >= width || by + 1 >= height) continue;
          const block = [by * width + bx, by * width + bx + 1, (by + 1) * width + bx, (by + 1) * width + bx + 1];
          const add = block.filter((c) => !isKind(map.upperTiles[c] ?? -1));
          if (add.every((c) => canGrow(c) && tileFor(c) !== undefined) && (!best || add.length < best.length)) best = add;
        }
        if (best) for (const c of best) map.upperTiles[c] = tileFor(c)!;
        else map.upperTiles[i] = -1;
        changed = true;
      }
      if (!changed) break;
    }
  };
  const isMountain = (tile: number) => { const kind = tileset.tileMeta?.[tile]?.tags?.[1]; return kind === "mountain" || kind === "snowmountain"; };
  const openGround = (cell: number) => land[cell] !== "sea" && !river[cell] && !reserved.has(cell) && (dist[cell] ?? 0) >= 2 && (map.upperTiles[cell] ?? -1) < 0;
  // 샘 둘레는 산으로 감싼다. 강이 들 한가운데서 뚝 끊긴 듯 보이지 않고 산에서 흘러나온다.
  for (const head of [...riverHead].slice(0, 2)) {
    const hx = head % width, hy = Math.floor(head / width);
    for (const [dx, dy] of AROUND) {
      const cell = (hy + dy) * width + hx + dx;
      if (openGround(cell)) map.upperTiles[cell] = cover(land[cell] === "snow" ? "snowmountain" : "mountain") ?? -1;
    }
  }
  thickenCover(isMountain, (cell) => cover(land[cell] === "snow" ? "snowmountain" : "mountain"), openGround);
  const forestTile = cover("forest");
  const snowForestTile = cover("snowforest");
  const isCanopy = (tile: number) => tile >= 0 && (tile === forestTile || tile === snowForestTile);
  const paintDisk = (x: number, y: number, radius: number, tile: number, kind: Biome) => {
    const angle = cellHash(x, y, seed + 5) * Math.PI;
    const scaleX = 0.6 + cellHash(x, y, seed + 6) * 0.75;
    const scaleY = 0.6 + cellHash(x + 2, y, seed + 7) * 0.8;
    const reach = Math.ceil(radius * 2.2 + 2);
    for (let dy = -reach; dy <= reach; dy++) for (let dx = -reach; dx <= reach; dx++) {
      const nx = x + dx, ny = y + dy;
      if (nx < 2 || ny < 2 || nx >= width - 2 || ny >= height - 2) continue;
      const cell = ny * width + nx;
      if (land[cell] !== kind || river[cell] || reserved.has(cell) || (dist[cell] ?? 0) < 2) continue;
      if ((map.upperTiles[cell] ?? -1) >= 0) continue;
      const rx = dx * Math.cos(angle) - dy * Math.sin(angle);
      const ry = dx * Math.sin(angle) + dy * Math.cos(angle);
      const wobble = (fbm(nx / 2.2, ny / 2.2, seed + 80) - 0.5) * 2.2 + (valueNoise(nx / 1.7, ny / 1.7, seed + 88) - 0.5) * 1.1;
      if (Math.hypot(rx / scaleX, ry / scaleY) < radius + wobble) map.upperTiles[cell] = tile;
    }
  };
  const besideMountain = (x: number, y: number) => {
    for (let dy = -2; dy <= 2; dy++) for (let dx = -2; dx <= 2; dx++) {
      const nx = x + dx, ny = y + dy;
      if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
      const kind = tileset.tileMeta?.[map.upperTiles[ny * width + nx] ?? -1]?.tags?.[1];
      if (kind === "mountain" || kind === "snowmountain") return true;
    }
    return false;
  };
  const origins: { x: number; y: number }[] = [];
  const takeOrigin = (kind: Biome, salt: number, wantMountain: boolean) => {
    let best: { x: number; y: number; score: number } | undefined;
    for (let n = 0; n < 48; n++) {
      const x = 4 + Math.floor(cellHash(n, salt, seed) * (width - 8));
      const y = 4 + Math.floor(cellHash(n, salt + 1, seed) * (height - 8));
      const cell = y * width + x;
      if (land[cell] !== kind || river[cell] || reserved.has(cell) || (dist[cell] ?? 0) < 3) continue;
      if (wantMountain && !besideMountain(x, y)) continue;
      if (origins.some((origin) => Math.hypot(origin.x - x, origin.y - y) < 9)) continue;
      const score = cellHash(x, y, seed + salt);
      if (!best || score > best.score) best = { x, y, score };
    }
    return best;
  };
  const blobs: { kind: Biome; tile: number; salt: number; near: boolean; radius: number }[] = [];
  if (forestTile !== undefined) for (let n = 0; n < 6; n++) blobs.push({ kind: "grass", tile: forestTile, salt: 30 + n * 5, near: n < 2, radius: 3.4 + cellHash(n, 41, seed) * 2.6 });
  if (snowForestTile !== undefined) {
    blobs.push({ kind: "snow", tile: snowForestTile, salt: 70, near: false, radius: 2.8 + cellHash(1, 72, seed) * 1.5 });
    blobs.push({ kind: "snow", tile: snowForestTile, salt: 76, near: true, radius: 2.5 + cellHash(2, 78, seed) * 1.4 });
  }
  for (const blob of blobs) {
    const origin = takeOrigin(blob.kind, blob.salt, blob.near) ?? takeOrigin(blob.kind, blob.salt + 11, false);
    if (!origin) continue;
    origins.push(origin);
    paintDisk(origin.x, origin.y, blob.radius, blob.tile, blob.kind);
  }
  const landCount = land.filter((biome) => biome !== "sea").length;
  const canopy = () => map.upperTiles.reduce((sum, tile) => sum + (isCanopy(tile ?? -1) ? 1 : 0), 0);
  let grew = 0;
  while (canopy() < landCount * 0.1 && grew++ < 3) {
    const grow: number[] = [];
    for (let y = 2; y < height - 2; y++) for (let x = 2; x < width - 2; x++) {
      const cell = y * width + x;
      if (!isCanopy(map.upperTiles[cell] ?? -1)) continue;
      const kind = land[cell]!;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
        const nx = x + dx, ny = y + dy;
        const next = ny * width + nx;
        if (land[next] !== kind || river[next] || reserved.has(next) || (dist[next] ?? 0) < 2) continue;
        if ((map.upperTiles[next] ?? -1) >= 0) continue;
        if (fbm(nx / 2.2, ny / 2.2, seed + 91) < 0.58) continue;
        grow.push(next);
      }
    }
    if (!grow.length) break;
    for (const cell of grow) {
      const tile = land[cell] === "snow" ? snowForestTile : forestTile;
      if (tile !== undefined && (map.upperTiles[cell] ?? -1) < 0) map.upperTiles[cell] = tile;
    }
  }
  let shrunk = 0;
  while (canopy() > landCount * 0.145 && shrunk++ < 900) {
    let victim = -1, lonely = 9;
    for (let i = 0; i < map.upperTiles.length; i++) {
      if (!isCanopy(map.upperTiles[i] ?? -1)) continue;
      const x = i % width, y = Math.floor(i / width);
      let beside = 0;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
        const nx = x + dx, ny = y + dy;
        if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
        if (isCanopy(map.upperTiles[ny * width + nx] ?? -1)) beside++;
      }
      if (beside < lonely) { lonely = beside; victim = i; }
    }
    if (victim < 0) break;
    map.upperTiles[victim] = -1;
  }
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
    const i = y * width + x;
    if (!isCanopy(map.upperTiles[i] ?? -1)) continue;
    const beside = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => {
      const nx = x + dx!, ny = y + dy!;
      return nx >= 0 && ny >= 0 && nx < width && ny < height && (map.upperTiles[ny * width + nx] ?? -1) >= 0;
    });
    if (!beside) map.upperTiles[i] = -1;
  }
  thickenCover((tile) => isCanopy(tile), (cell) => land[cell] === "snow" ? snowForestTile : land[cell] === "grass" ? forestTile : undefined, openGround);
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

  const tileKind = (tile: number) => tileset.tileMeta?.[tile]?.tags?.[1] ?? "";
  const iconAt = (x: number, y: number) => (tileset.tileMeta?.[map.upperTiles[y * width + x] ?? -1]?.tags ?? []).includes("worldmap-icon");
  const walks = (from: { x: number; y: number }, to: { x: number; y: number }) => {
    const pending = [from];
    const seen = new Set([`${from.x},${from.y}`]);
    while (pending.length) {
      const cell = pending.shift()!;
      if (cell.x === to.x && cell.y === to.y) return true;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
        const next = { x: cell.x + dx, y: cell.y + dy };
        const key = `${next.x},${next.y}`;
        if (seen.has(key) || !canMove(project, map, cell.x, cell.y, next.x, next.y)) continue;
        seen.add(key);
        pending.push(next);
      }
    }
    return false;
  };
  const bridgeTile = (horizontal: boolean, biome: Biome) => {
    const id = biome === "sand"
      ? horizontal ? "worldmap-brush-bridge-horizontal-sand" : "worldmap-brush-bridge-vertical-sand"
      : biome === "snow"
        ? horizontal ? "worldmap-brush-bridge-horizontal-snow" : "worldmap-brush-bridge-vertical-snow"
        : horizontal ? "worldmap-brush-bridge-horizontal" : "worldmap-brush-bridge-vertical";
    return groupOf(tileset, id)?.variantMap?.["0"];
  };
  const clearCover = (x: number, y: number) => {
    const kind = tileKind(map.upperTiles[y * width + x] ?? -1);
    if (kind === "mountain" || kind === "snowmountain" || kind === "forest" || kind === "snowforest") map.upperTiles[y * width + x] = -1;
  };
  // 산·숲·강이 마을과 동굴을 갈라 두면 고개나 다리를 낸다. 강은 직선으로만 건넌다.
  const openTrail = (from: { x: number; y: number }, to: { x: number; y: number }) => {
    if (walks(from, to)) return;
    const nodes = width * height;
    const cost = new Float64Array(nodes).fill(1e9);
    const prev = new Int32Array(nodes).fill(-1);
    const via: ({ x: number; y: number; horizontal: boolean }[] | null)[] = new Array(nodes).fill(null);
    const startI = from.y * width + from.x;
    const goalI = to.y * width + to.x;
    cost[startI] = 0;
    const heap: { i: number; c: number }[] = [{ i: startI, c: 0 }];
    const bubble = (index: number) => {
      let n = index;
      while (n > 0) {
        const parent = (n - 1) >> 1;
        if (heap[parent]!.c <= heap[n]!.c) break;
        [heap[parent], heap[n]] = [heap[n]!, heap[parent]!];
        n = parent;
      }
    };
    const pop = () => {
      const top = heap[0]!;
      const last = heap.pop()!;
      if (!heap.length) return top;
      heap[0] = last;
      let n = 0;
      for (;;) {
        const left = n * 2 + 1, right = left + 1;
        let smaller = n;
        if (left < heap.length && heap[left]!.c < heap[smaller]!.c) smaller = left;
        if (right < heap.length && heap[right]!.c < heap[smaller]!.c) smaller = right;
        if (smaller === n) break;
        [heap[n], heap[smaller]] = [heap[smaller]!, heap[n]!];
        n = smaller;
      }
      return top;
    };
    const settled = new Uint8Array(nodes);
    while (heap.length) {
      const item = pop();
      const cell = item.i;
      if (item.c !== cost[cell] || settled[cell]) continue;
      settled[cell] = 1;
      if (cell === goalI) break;
      const x = cell % width, y = Math.floor(cell / width);
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
        let nx = x + dx, ny = y + dy;
        if (nx < 0 || ny < 0 || nx >= width || ny >= height || iconAt(nx, ny)) continue;
        if (river[ny * width + nx]) {
          const span: { x: number; y: number; horizontal: boolean }[] = [];
          while (nx >= 0 && ny >= 0 && nx < width && ny < height && river[ny * width + nx] && span.length < 4) {
            span.push({ x: nx, y: ny, horizontal: dx !== 0 });
            nx += dx;
            ny += dy;
          }
          // 샘 바로 아래에 다리를 놓으면 강이 다리에서 솟는 것처럼 보인다. 샘은 돌아간다.
          if (span.some((point) => riverHead.has(point.y * width + point.x))) continue;
          // 다리는 강을 가로지른다. 강을 따라 길게 놓이면 물 위에 난 길이 된다.
          if (span.some((point) => !river[(point.y + dx) * width + point.x + dy] && !river[(point.y - dx) * width + point.x - dy])) continue;
          if (!span.length || nx < 0 || ny < 0 || nx >= width || ny >= height || !mask[ny * width + nx] || iconAt(nx, ny) || river[ny * width + nx]) continue;
          const dest = ny * width + nx;
          const nextCost = cost[cell]! + 14; // 굽이마다 다리를 놓지 않게 한 번만 건넌다.
          if (nextCost < cost[dest]!) { cost[dest] = nextCost; prev[dest] = cell; via[dest] = span; heap.push({ i: dest, c: nextCost }); bubble(heap.length - 1); }
          continue;
        }
        if (!mask[ny * width + nx]) continue;
        const upper = tileKind(map.upperTiles[ny * width + nx] ?? -1);
        const stepCost = canMove(project, map, x, y, nx, ny) ? 1 : upper === "forest" || upper === "snowforest" ? 7 : 4;
        const dest = ny * width + nx;
        const nextCost = cost[cell]! + stepCost;
        if (nextCost < cost[dest]!) { cost[dest] = nextCost; prev[dest] = cell; via[dest] = null; heap.push({ i: dest, c: nextCost }); bubble(heap.length - 1); }
      }
    }
    const steps: number[] = [];
    for (let cell = goalI; cell >= 0 && steps.length <= nodes; cell = prev[cell]!) {
      steps.push(cell);
      if (cell === startI) break;
    }
    steps.reverse();
    if (steps[0] !== startI) throw new Error("마을과 던전 입구가 이어지지 않는다.");
    for (let index = 1; index < steps.length; index++) {
      const cell = steps[index]!;
      for (const span of via[cell] ?? []) {
        const biome = land[span.y * width + span.x] ?? "grass";
        const tile = bridgeTile(span.horizontal, biome === "sea" ? "grass" : biome);
        if (tile !== undefined) map.lowerTiles[span.y * width + span.x] = tile;
        map.upperTiles[span.y * width + span.x] = -1;
        river[span.y * width + span.x] = 0;
      }
      const previous = steps[index - 1]!;
      clearCover(previous % width, Math.floor(previous / width));
      clearCover(cell % width, Math.floor(cell / width));
    }
    shapeAllAutotileGroupsAround(map, tileset.autotileGroups ?? [], points);
    if (!walks(from, to)) throw new Error("마을과 던전 입구가 이어지지 않는다.");
  };
  openTrail(townPlace.approach, cavePlace.approach);

  const start = townPlace.approach;
  const starter = project.maps[project.startMapId];
  const overlayAuthored = !!starter && EXTRA_LAYER_KEYS.some((key) => starter[key]?.some((tile) => key === "shadowBits" ? tile !== 0 : tile >= 0));
  const stacksAuthored = !!starter && [starter.lowerTileStacks, starter.upperTileStacks].some((stacks) => Object.keys(stacks ?? {}).length > 0);
  const starterEmpty = !starter || (!overlayAuthored && !stacksAuthored && starter.events.length === 0 && starter.lowerTiles.every((tile) => tile === starter.lowerTiles[0]) && starter.upperTiles.every((tile) => tile < 0));
  if (starterEmpty) {
    project.startMapId = map.id;
    project.startPos = { x: start.x, y: start.y };
  }

  const summary = `월드맵 「${map.name}」 ${width}×${height} (${map.id}). 바다·대륙·설원·사막·숲·산맥. 마을 입구 (${townPlace.entrance.x},${townPlace.entrance.y}) → ${town.map.name}, 던전 입구 (${cavePlace.entrance.x},${cavePlace.entrance.y}) → ${dungeon.map.name}. 걸음은 월드맵에서 절반, 곡은 ${map.bgm.resourceId}.`;
  return { worldMapId: map.id, townMapId: town.map.id, dungeonMapId: dungeon.map.id, start, summary };
}
