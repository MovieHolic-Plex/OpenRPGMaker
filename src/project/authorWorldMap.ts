// 월드맵 한 장. 외부 월드맵 키트 없이, 저장소에 있는 연결 붓(worldmap_authoring)으로
// 바다·대륙·설원·사막·숲·산맥을 깔고 마을·던전 입구를 잇는다.
// 조수 도구 author_world_map 과 make_place type "world" 가 이 함수를 쓴다.
import { WORLDMAP_ICON_TOOLS } from "@/editor/tools/worldmapIconTools";
import { ensureBundledTilesets } from "@/project/defaults/defaultAssets";
import { createBlankMap, DEFAULT_TILESET_ID } from "@/project/defaults/defaultMaps";
import { WORLDMAP_AUTHORING_ID } from "@/project/defaults/worldmapAuthoring";
import { appendToTree } from "@/project/mapTree";
import { worldMapDefaultBgm } from "@/assets/worldmapBgmAssets";
import { genId } from "@/util/id";
import type { AutotileGroup, GameEvent, GameMap, MapId, Project, TilesetDef } from "@/project/types";

export const AUTHORED_WORLD_WIDTH = 64;
export const AUTHORED_WORLD_HEIGHT = 48;

const N = 1, E = 2, S = 4, W = 8;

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

function ellipse(x: number, y: number, cx: number, cy: number, rx: number, ry: number): number {
  const dx = (x - cx) / rx, dy = (y - cy) / ry;
  return dx * dx + dy * dy;
}

function paintMask(tiles: number[], width: number, height: number, cells: readonly boolean[], group: AutotileGroup | undefined): void {
  if (!group?.variantMap) return;
  const conn = (x: number, y: number, dx: number, dy: number) => {
    const nx = x + dx, ny = y + dy;
    return nx >= 0 && ny >= 0 && nx < width && ny < height && cells[ny * width + nx] === true;
  };
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
    const i = y * width + x;
    if (!cells[i]) continue;
    const mask = (conn(x, y, 0, -1) ? N : 0) | (conn(x, y, 1, 0) ? E : 0) | (conn(x, y, 0, 1) ? S : 0) | (conn(x, y, -1, 0) ? W : 0);
    const tile = group.variantMap[String(mask)] ?? group.variantMap["15"];
    if (tile !== undefined) tiles[i] = tile;
  }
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
  const land: Biome[] = new Array(width * height).fill("sea");
  for (let y = 2; y < height - 2; y++) for (let x = 2; x < width - 2; x++) {
    const west = ellipse(x, y, width * 0.32, height * 0.46, width * 0.22, height * 0.3);
    const east = ellipse(x, y, width * 0.72, height * 0.4, width * 0.16, height * 0.22);
    const isle = ellipse(x, y, width * 0.52, height * 0.78, width * 0.09, height * 0.07);
    const shape = Math.min(west, east, isle);
    const wobble = (fbm(x / 8, y / 8, seed) - 0.5) * 0.45;
    if (shape > 1.02 + wobble) continue;
    const snow = y < height * 0.3 && west < 1.1;
    const sand = east < 0.72 && y > height * 0.28;
    land[y * width + x] = snow ? "snow" : sand ? "sand" : "grass";
  }
  const isLand = land.map((biome) => biome !== "sea");
  const lower = map.lowerTiles;
  for (const biome of ["grass", "sand", "snow"] as const) {
    const cells = land.map((value) => value === biome);
    const tiles = lower;
    const group = groupOf(tileset, `worldmap-brush-${biome}-sea`);
    if (!group?.variantMap) continue;
    for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
      const i = y * width + x;
      if (!cells[i]) continue;
      const neighborLand = (dx: number, dy: number) => {
        const nx = x + dx, ny = y + dy;
        return nx >= 0 && ny >= 0 && nx < width && ny < height && isLand[ny * width + nx] === true;
      };
      const mask = (neighborLand(0, -1) ? N : 0) | (neighborLand(1, 0) ? E : 0) | (neighborLand(0, 1) ? S : 0) | (neighborLand(-1, 0) ? W : 0);
      const tile = group.variantMap[String(mask)];
      if (tile !== undefined) tiles[i] = tile;
    }
  }

  const clear = (x: number, y: number, w: number, h: number) => {
    for (let dy = 0; dy < h; dy++) for (let dx = 0; dx < w; dx++) {
      const i = (y + dy) * width + (x + dx);
      if (land[i] !== "grass" && land[i] !== "sand" && land[i] !== "snow") return false;
    }
    return true;
  };
  const spot = (w: number, h: number, prefer: (x: number, y: number) => number) => {
    let best: { x: number; y: number; score: number } | undefined;
    for (let y = 4; y < height - h - 2; y++) for (let x = 4; x < width - w - 2; x++) {
      if (!clear(x, y, w, h + 1)) continue;
      const score = prefer(x, y);
      if (!best || score > best.score) best = { x, y, score };
    }
    return best;
  };
  const townAt = spot(3, 3, (x, y) => -Math.hypot(x - width * 0.28, y - height * 0.55));
  const caveAt = spot(2, 2, (x, y) => {
    if (townAt && Math.hypot(x - townAt.x, y - townAt.y) < 10) return -100;
    return -Math.hypot(x - width * 0.74, y - height * 0.36);
  });
  if (!townAt || !caveAt) throw new Error("마을·던전을 놓을 열린 땅이 없다.");

  const reserved = new Set<number>();
  const hold = (x: number, y: number, w: number, h: number) => {
    for (let dy = -1; dy <= h; dy++) for (let dx = -1; dx <= w; dx++) {
      const nx = x + dx, ny = y + dy;
      if (nx >= 0 && ny >= 0 && nx < width && ny < height) reserved.add(ny * width + nx);
    }
  };
  hold(townAt.x, townAt.y, 3, 3);
  hold(caveAt.x, caveAt.y, 2, 2);

  const forest: boolean[] = new Array(width * height).fill(false);
  const mountain: boolean[] = new Array(width * height).fill(false);
  const snowMountain: boolean[] = new Array(width * height).fill(false);
  for (let y = 0; y < height; y++) for (let x = 0; x < width; x++) {
    const i = y * width + x;
    if (!isLand[i] || reserved.has(i)) continue;
    const n = fbm(x / 5, y / 5, seed + 20);
    const coast = [[0, -1], [1, 0], [0, 1], [-1, 0]].some(([dx, dy]) => {
      const nx = x + dx!, ny = y + dy!;
      return nx < 0 || ny < 0 || nx >= width || ny >= height || !isLand[ny * width + nx];
    });
    if (coast) continue;
    if (n > 0.72) (land[i] === "snow" ? snowMountain : mountain)[i] = true;
    else if (land[i] === "grass" && n > 0.58 && n < 0.7) forest[i] = true;
    else if (land[i] === "snow" && n > 0.55 && n < 0.68) forest[i] = false;
  }
  paintMask(map.upperTiles, width, height, forest, groupOf(tileset, "worldmap-brush-forest-any"));
  const snowForest: boolean[] = land.map((biome, i) => biome === "snow" && !snowMountain[i] && !reserved.has(i) && fbm((i % width) / 5, Math.floor(i / width) / 5, seed + 40) > 0.6);
  paintMask(map.upperTiles, width, height, snowForest, groupOf(tileset, "worldmap-brush-snowforest-any"));
  paintMask(map.upperTiles, width, height, mountain, groupOf(tileset, "worldmap-brush-mountain-any"));
  paintMask(map.upperTiles, width, height, snowMountain, groupOf(tileset, "worldmap-brush-snowmountain-any"));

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
  stamp.run(project, { mapId: map.id, iconId: "fantasy/town_red", at: { x: townAt.x, y: townAt.y } });
  stamp.run(project, { mapId: map.id, iconId: "fantasy/cave_rock", at: { x: caveAt.x, y: caveAt.y } });

  const town = linkedRoom(project, "바람마을", "town", "oprn-bgm-world-home", 18, 14);
  const dungeon = linkedRoom(project, "바위굴", "dungeon", "oprn-bgm-world-ruin", 16, 12);
  project.maps[town.map.id] = town.map;
  project.maps[dungeon.map.id] = dungeon.map;
  appendToTree(project.mapTree, town.map.id, map.id);
  appendToTree(project.mapTree, dungeon.map.id, map.id);

  const townDoor = { x: townAt.x + 1, y: townAt.y + 3 };
  const caveDoor = { x: caveAt.x + 1, y: caveAt.y + 2 };
  map.events.push(
    gate(genId("ev"), "바람마을 입구", townDoor.x, townDoor.y, { mapId: town.map.id, ...town.door, direction: "up" }),
    gate(genId("ev"), "바위굴 입구", caveDoor.x, caveDoor.y, { mapId: dungeon.map.id, ...dungeon.door, direction: "up" }),
  );
  town.map.events.push(gate(genId("ev"), "세계로", town.door.x, town.map.height - 1, { mapId: map.id, x: townDoor.x, y: Math.min(height - 1, townDoor.y + 1), direction: "down" }));
  dungeon.map.events.push(gate(genId("ev"), "세계로", dungeon.door.x, dungeon.map.height - 1, { mapId: map.id, x: caveDoor.x, y: Math.min(height - 1, caveDoor.y + 1), direction: "down" }));

  const start = { x: townDoor.x, y: Math.min(height - 1, townDoor.y + 1) };
  const starter = project.maps[project.startMapId];
  const starterEmpty = !starter || (starter.events.length === 0 && starter.lowerTiles.every((tile, index) => tile === starter.lowerTiles[0]) && starter.upperTiles.every((tile) => tile < 0));
  if (starterEmpty) {
    project.startMapId = map.id;
    project.startPos = { x: start.x, y: start.y };
  }

  const summary = `월드맵 「${map.name}」 ${width}×${height} (${map.id}). 바다·대륙·설원·사막·숲·산맥. 마을 입구 (${townDoor.x},${townDoor.y}) → ${town.map.name}, 던전 입구 (${caveDoor.x},${caveDoor.y}) → ${dungeon.map.name}. 걸음은 월드맵에서 절반, 곡은 ${map.bgm.resourceId}.`;
  return { worldMapId: map.id, townMapId: town.map.id, dungeonMapId: dungeon.map.id, start, summary };
}
