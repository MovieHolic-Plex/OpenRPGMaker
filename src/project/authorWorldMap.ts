// 월드맵 한 장. 외부 월드맵 키트 없이, 저장소에 있는 연결 붓(worldmap_authoring)으로
// 바다·대륙·설원·사막·숲·산맥을 깔고 마을·던전 입구를 잇는다.
// 조수 도구 author_world_map 과 make_place type "world" 가 이 함수를 쓴다.
import { WORLDMAP_ICON_TOOLS } from "@/editor/tools/worldmapIconTools";
import { ensureBundledTilesets } from "@/project/defaults/defaultAssets";
import { createBlankMap, DEFAULT_TILESET_ID } from "@/project/defaults/defaultMaps";
import { shapeAllAutotileGroupsAround } from "@/project/defaults/autotileEngine";
import { WORLDMAP_AUTHORING_ID } from "@/project/defaults/worldmapAuthoring";
import { WORLDMAP_SELECTED_ICONS } from "@/project/defaults/worldmapSelected";
import { appendToTree } from "@/project/mapTree";
import { worldMapDefaultBgm } from "@/assets/worldmapBgmAssets";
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

/** 시드로 크기·위치가 다른 대륙 몇 개의 높이. 가장자리는 휘어진 좌표와 만 잡음으로 들쭉날쭉하다. */
function landLift(x: number, y: number, seed: number, width: number, height: number): number {
  const wx = (fbm(x / 16, y / 16, seed) - 0.5) * 12;
  const wy = (fbm(x / 16, y / 16, seed + 5) - 0.5) * 12;
  const px = x + wx, py = y + wy;
  let lift = 0;
  for (let i = 0; i < 3; i++) {
    const cx = (0.16 + cellHash(i, 1, seed) * 0.68) * width;
    const cy = (0.16 + cellHash(i, 2, seed) * 0.68) * height;
    const rx = (0.08 + cellHash(i, 3, seed) * 0.18) * width;
    const ry = (0.07 + cellHash(i, 4, seed) * 0.16) * height;
    const dx = (px - cx) / rx, dy = (py - cy) / ry;
    lift = Math.max(lift, 1.05 - Math.sqrt(dx * dx + dy * dy));
  }
  const bay = (fbm(px / 6.5, py / 6.5, seed + 21) - 0.48) * 0.62 + (fbm(px / 3.1, py / 3.1, seed + 44) - 0.5) * 0.24;
  return lift + bay;
}

function climate(x: number, y: number, seed: number, height: number): Biome {
  const wx = (fbm(x / 12, y / 12, seed + 8) - 0.5) * 9;
  const wy = (fbm(x / 12, y / 12, seed + 13) - 0.5) * 9;
  const latitude = (y + wy) / height;
  const heat = fbm((x + wx) / 10, (y + wy) / 10, seed + 30);
  const dry = fbm((x + wx) / 9, (y + wy) / 9, seed + 17);
  if (latitude + (heat - 0.5) * 0.4 < 0.36) return "snow";
  if (dry < 0.44 && latitude > 0.2) return "sand";
  return "grass";
}

/** 한 칸짜리 계단·돌기는 지우고, 한 칸짜리 만은 메워 해안이 톱날로 안 보이게 한다. */
function smoothShore(land: Uint8Array, width: number, height: number): void {
  const next = new Uint8Array(land);
  const landAt = (x: number, y: number) => x >= 0 && y >= 0 && x < width && y < height && land[y * width + x] === 1;
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
    let neighbors = 0;
    for (const [dx, dy] of AROUND) if (landAt(x + dx, y + dy)) neighbors++;
    const i = y * width + x;
    if (land[i] && neighbors < 3) next[i] = 0;
    else if (!land[i] && neighbors >= 6) next[i] = 1;
  }
  land.set(next);
}

function shaveSpikes(land: Uint8Array, width: number, height: number): void {
  let changed = true;
  while (changed) {
    changed = false;
    const drop: number[] = [];
    for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
      const i = y * width + x;
      if (!land[i]) continue;
      let neighbors = 0;
      if (y > 0 && land[i - width]) neighbors++;
      if (y + 1 < height && land[i + width]) neighbors++;
      if (x > 0 && land[i - 1]) neighbors++;
      if (x + 1 < width && land[i + 1]) neighbors++;
      if (neighbors <= 1) drop.push(i);
    }
    if (drop.length) {
      changed = true;
      for (const cell of drop) land[cell] = 0;
    }
  }
}

function largestBody(land: Uint8Array, width: number, height: number): Uint8Array {
  const seen = new Uint8Array(land.length);
  let best: number[] = [];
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
    if (body.length > best.length) best = body;
  }
  const keep = new Uint8Array(land.length);
  for (const cell of best) keep[cell] = 1;
  return keep;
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
  const mask = new Uint8Array(width * height);
  for (let y = 1; y < height - 1; y++) for (let x = 1; x < width - 1; x++) {
    if (landLift(x, y, seed, width, height) > 0.2) mask[y * width + x] = 1;
  }
  smoothShore(mask, width, height);
  shaveSpikes(mask, width, height);
  keepBodies(mask, width, height, 12);
  thickenNecks(mask, width, height, seed);
  const mainLand = largestBody(mask, width, height);
  const land: Biome[] = new Array(width * height);
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
    land[y * width + x] = mask[y * width + x] ? climate(x, y, seed, height) : "sea";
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
    const tile = background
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
  const clear = (x: number, y: number, w: number, h: number) => {
    for (let dy = 0; dy < h; dy++) for (let dx = 0; dx < w; dx++) {
      const nx = x + dx, ny = y + dy;
      if (nx < 0 || ny < 0 || nx >= width || ny >= height || !mainLand[ny * width + nx]) return false;
    }
    return true;
  };
  const inland = (x: number, y: number, w: number, h: number) => {
    for (let r = 1; r <= 7; r++) {
      for (let dy = -r; dy <= h - 1 + r; dy++) for (let dx = -r; dx <= w - 1 + r; dx++) {
        if (Math.max(-dx, dx - (w - 1), -dy, dy - (h - 1)) !== r) continue;
        if (atBiome(x + dx, y + dy) === "sea") return r;
      }
    }
    return 8;
  };
  const spot = (w: number, h: number, prefer: (x: number, y: number) => number) => {
    let best: { x: number; y: number; score: number } | undefined;
    for (let y = 2; y < height - h - 2; y++) for (let x = 2; x < width - w - 2; x++) {
      if (!clear(x, y, w, h + 1)) continue;
      const score = prefer(x, y);
      if (!best || score > best.score) best = { x, y, score };
    }
    return best;
  };
  const townAt = spot(townSize.width, townSize.height, (x, y) => inland(x, y, townSize.width, townSize.height) * 20 + cellHash(x, y, seed));
  const caveAt = townAt && spot(caveSize.width, caveSize.height, (x, y) => {
    const far = Math.hypot(x - townAt.x, y - townAt.y);
    if (far < townSize.width + caveSize.width + 4) return -100;
    return inland(x, y, caveSize.width, caveSize.height) * 12 + far;
  });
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

  const cover = (kind: string) => groupOf(tileset, `worldmap-brush-${kind}-any`)?.variantMap?.["0"];
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
    const i = y * width + x;
    if (land[i] === "sea" || reserved.has(i)) continue;
    if (AROUND.some(([dx, dy]) => atBiome(x + dx, y + dy) !== land[i])) continue;
    const n = fbm(x / 5, y / 5, seed + 20);
    const tile = n > 0.74 ? cover(land[i] === "snow" ? "snowmountain" : "mountain")
      : n > 0.6 ? cover(land[i] === "snow" ? "snowforest" : land[i] === "sand" ? "deadforest" : "forest")
      : undefined;
    if (tile !== undefined) map.upperTiles[i] = tile;
  }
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

  const stamp = WORLDMAP_ICON_TOOLS.find((tool) => tool.name === "stamp_worldmap_icon");
  if (!stamp) throw new Error("월드맵 아이콘 찍기 도구가 없다.");
  const townStamp = stamp.run(project, { mapId: map.id, iconId: townIcon.id, at: { x: townAt.x, y: townAt.y } });
  const caveStamp = stamp.run(project, { mapId: map.id, iconId: caveIcon.id, at: { x: caveAt.x, y: caveAt.y } });
  const placed = (result: { data?: unknown }, label: string) => {
    const data = result.data as { entrance?: { x: number; y: number }; approach?: { x: number; y: number } } | undefined;
    if (!data?.entrance || !data.approach) throw new Error(`${label} 입구 칸을 받지 못했다.`);
    return data as { entrance: { x: number; y: number }; approach: { x: number; y: number } };
  };
  const townPlace = placed(townStamp, townIcon.name);
  const cavePlace = placed(caveStamp, caveIcon.name);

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
  const starterEmpty = !starter || (starter.events.length === 0 && starter.lowerTiles.every((tile, index) => tile === starter.lowerTiles[0]) && starter.upperTiles.every((tile) => tile < 0));
  if (starterEmpty) {
    project.startMapId = map.id;
    project.startPos = { x: start.x, y: start.y };
  }

  const summary = `월드맵 「${map.name}」 ${width}×${height} (${map.id}). 바다·대륙·설원·사막·숲·산맥. 마을 입구 (${townPlace.entrance.x},${townPlace.entrance.y}) → ${town.map.name}, 던전 입구 (${cavePlace.entrance.x},${cavePlace.entrance.y}) → ${dungeon.map.name}. 걸음은 월드맵에서 절반, 곡은 ${map.bgm.resourceId}.`;
  return { worldMapId: map.id, townMapId: town.map.id, dungeonMapId: dungeon.map.id, start, summary };
}
