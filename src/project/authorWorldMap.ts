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
  const nx = (x / (width - 1) - 0.5) * 2;
  const ny = (y / (height - 1) - 0.5) * 2;
  const radial = nx * nx * 0.92 + ny * ny * 1.15;
  const edge = Math.min(x, width - 1 - x, y, height - 1 - y);
  if (edge < 2) return -1;
  const margin = edge < 9 ? ((9 - edge) / 9) ** 2 : 0;
  return low * 0.4 + bay * 0.44 + fine * 0.16 - radial * 0.4 - margin * 1.05;
}

function climate(x: number, y: number, seed: number, height: number): Biome {
  const wave = (fbm(x / 8, y / 7, seed + 8) - 0.5) * 0.14
    + (valueNoise(x / 2.2, y / 2.2, seed + 21) - 0.5) * 0.07
    + (valueNoise(x / 1.15, y / 1.15, seed + 33) - 0.5) * 0.04;
  const latitude = y / height + wave;
  if (latitude < 0.3 + (fbm(x / 5.5, y / 5, seed + 4) - 0.5) * 0.12) return "snow";
  if (latitude > 0.76 + (fbm(x / 5.5, y / 5, seed + 6) - 0.5) * 0.16) return "sand";
  return "grass";
}

function ridge(x: number, y: number, seed: number): number {
  const wx = (fbm(x / 11, y / 11, seed + 3) - 0.5) * 18;
  const wy = (fbm(x / 11, y / 11, seed + 8) - 0.5) * 14;
  const n = fbm((x + wx) / 16, (y + wy) / 13, seed + 100);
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
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
    const i = y * width + x;
    if (!mask[i]) land[i] = "sea";
    else if (land[i] === "sea") land[i] = climate(x, y, seed, height);
  }
  for (let pass = 0; pass < 2; pass++) {
    const flips: { i: number; biome: Biome }[] = [];
    for (let y = 2; y < height - 2; y++) for (let x = 2; x < width - 2; x++) {
      const i = y * width + x;
      const here = land[i];
      if (here !== "snow" && here !== "grass") continue;
      for (const [dx, dy] of [[1, 0], [0, 1]] as const) {
        let run = 0;
        for (let step = 0; step < 8; step++) {
          const nx = x + dx * step, ny = y + dy * step;
          if (nx >= width || ny >= height) break;
          const cell = ny * width + nx;
          const side = land[cell + (dx === 0 ? 1 : width)];
          const edge = (land[cell] === "snow" && side === "grass") || (land[cell] === "grass" && side === "snow");
          if (!edge) break;
          run++;
        }
        if (run >= 5 && here === "snow" && cellHash(x, y, seed + 40 + pass) < 0.55) flips.push({ i, biome: "grass" });
      }
    }
    for (const flip of flips) if (mask[flip.i]) land[flip.i] = flip.biome;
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
  const occupied = new Uint8Array(width * height);
  const flowFrom = (sx: number, sy: number) => {
    let x = sx, y = sy;
    let pdx = 0, pdy = 0;
    let straightRun = 0, sideRun = 0, sideRunCount = 0, bendSide = cellHash(sx, sy, seed + 4) < 0.5 ? -1 : 1;
    const path: { x: number; y: number; px: number; py: number }[] = [];
    const seen = new Set<number>();
    let reachedWater = false;
    let sinceDrop = 0;
    let bestDist = dist[sy * width + sx] ?? 0;
    for (let step = 0; step < 140; step++) {
      const i = y * width + x;
      if (seen.has(i) || !mask[i]) break;
      seen.add(i);
      const here = dist[i]!;
      const open: { x: number; y: number; dx: number; dy: number; fall: number; score: number }[] = [];
      let mouth = false;
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
        const nx = x + dx, ny = y + dy;
        if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
        const next = ny * width + nx;
        if (!mask[next]) { if (ocean[next]) mouth = true; continue; }
        if (seen.has(next) || occupied[next]) continue;
        if (path.some((point, index) => path.length - index > 8 && Math.abs(point.x - nx) + Math.abs(point.y - ny) === 1)) continue;
        const fall = here - dist[next]!;
        open.push({ x: nx, y: ny, dx, dy, fall, score: fall });
      }
      const downhill = open.filter((stepTo) => stepTo.fall >= 0).sort((a, b) => b.fall - a.fall);
      const ahead = downhill.find((stepTo) => stepTo.dx === pdx && stepTo.dy === pdy) ?? downhill[0];
      const sides = open.filter((stepTo) => stepTo.fall >= -1 && ahead && (stepTo.dx !== ahead.dx || stepTo.dy !== ahead.dy));
      const sideStep = (ahead && sides.find((stepTo) => stepTo.dx === -bendSide * ahead.dy && stepTo.dy === bendSide * ahead.dx)) ?? sides[0];
      // 직각 대신 한 칸 비껴 간다. 전진 칸과 대각 칸을 같이 찍어 강이 끊기지 않는다.
      if (ahead && sideStep && sinceDrop <= 10 && straightRun >= 1 && sideRun === 0) {
        const nx = x + ahead.dx + sideStep.dx, ny = y + ahead.dy + sideStep.dy;
        const forward = (y + ahead.dy) * width + (x + ahead.dx);
        const diag = ny * width + nx;
        if (nx >= 2 && ny >= 2 && nx < width - 2 && ny < height - 2 && mask[forward] && mask[diag] && !seen.has(forward) && !seen.has(diag) && !occupied[diag]) {
          path.push({ x, y, px: ahead.dx, py: ahead.dy });
          path.push({ x: x + ahead.dx, y: y + ahead.dy, px: sideStep.dx, py: sideStep.dy });
          seen.add(forward);
          straightRun = 0;
          sideRun = 1;
          if (sideRunCount++ % 3 === 2) bendSide = -bendSide;
          pdx = sideStep.dx;
          pdy = sideStep.dy;
          if (dist[diag]! < bestDist) { bestDist = dist[diag]!; sinceDrop = 0; }
          else sinceDrop++;
          x = nx;
          y = ny;
          continue;
        }
      }
      const sideOnly = sides[0];
      let stepTo = ahead ?? open.sort((a, b) => b.fall - a.fall)[0];
      if (ahead && sideOnly && sinceDrop <= 10 && straightRun >= 3) stepTo = sideOnly;
      if (stepTo && ahead && stepTo.dx === ahead.dx && stepTo.dy === ahead.dy) { straightRun++; sideRun = 0; }
      else { sideRun++; straightRun = 0; }
      path.push({ x, y, px: stepTo?.dx ?? pdx, py: stepTo?.dy ?? (pdy || 1) });
      if (mouth && path.length > 16) { reachedWater = true; break; }
      if (!stepTo) break;
      if (dist[stepTo.y * width + stepTo.x]! < bestDist) { bestDist = dist[stepTo.y * width + stepTo.x]!; sinceDrop = 0; }
      else sinceDrop++;
      pdx = stepTo.dx;
      pdy = stepTo.dy;
      x = stepTo.x;
      y = stepTo.y;
    }
    if (!reachedWater) return;
    const mark = (cx: number, cy: number) => {
      if (cx < 2 || cy < 2 || cx >= width - 2 || cy >= height - 2 || !mask[cy * width + cx]) return;
      river[cy * width + cx] = 1;
      occupied[cy * width + cx] = 1;
    };
    path.forEach((point, index) => {
      mark(point.x, point.y);
      const t = index / Math.max(1, path.length - 1);
      if (t < 0.62) return;
      const ox = -point.py, oy = point.px;
      if (!ox && !oy) return;
      mark(point.x + ox, point.y + oy);
      if (t > 0.82) mark(point.x - ox, point.y - oy);
    });
  };
  const peaks: { x: number; y: number; h: number; far: number }[] = [];
  for (let y = 2; y < height - 2; y++) for (let x = 2; x < width - 2; x++) {
    if (!mask[y * width + x] || dist[y * width + x]! < 8) continue;
    const h = ridge(x, y, seed);
    if (h > 0.78) peaks.push({ x, y, h, far: dist[y * width + x]! });
  }
  peaks.sort((a, b) => b.far - a.far || b.h - a.h);
  for (const peak of peaks) {
    if (occupied[peak.y * width + peak.x]) continue;
    const before = occupied[peak.y * width + peak.x];
    flowFrom(peak.x, peak.y);
    if (occupied[peak.y * width + peak.x] !== before) break;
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
    const band = fbm(x / 5, y / 5, seed + 240) > 0.55 ? 1.9 : 1.45;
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
          if (!span.length || nx < 0 || ny < 0 || nx >= width || ny >= height || !mask[ny * width + nx] || iconAt(nx, ny) || river[ny * width + nx]) continue;
          const dest = ny * width + nx;
          const nextCost = cost[cell]! + 4;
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
    const mouths: number[] = [];
    for (let y = 1; y < height - 1; y++) for (let x = 1; x < width - 1; x++) {
      const i = y * width + x;
      if (tileKind(map.lowerTiles[i]!) !== "river") continue;
      if ([[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => tileKind(map.lowerTiles[(y + dy!) * width + (x + dx!)]!) === "sea")) mouths.push(i);
    }
    for (const mouth of mouths) {
      const near = [mouth, mouth - 1, mouth + 1, mouth - width, mouth + width];
      for (const i of near) {
        if (tileKind(map.lowerTiles[i]!) !== "river") continue;
        const biome = land[i] === "sand" || land[i] === "snow" ? land[i] : "grass";
        const body = groupOf(tileset, `worldmap-brush-river-${biome}`)?.variantMap?.["255"];
        if (body !== undefined) map.lowerTiles[i] = body;
      }
    }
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
