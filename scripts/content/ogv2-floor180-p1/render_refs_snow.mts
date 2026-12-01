import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { PNG } from "pngjs";
import { isPassable } from "@/project/collision";
import { createBlankMap } from "@/project/defaults/defaultMaps";
import { createSnowNorthTileset, SNOW_NORTH_ID } from "@/project/defaults/snowNorth";
import {
  composeSnowNorth,
  SNOW_NORTH_MIN_SIZE,
  SNOW_NORTH_OUTDOOR_STYLES,
  SNOW_NORTH_ROOM_STYLES,
  snowNorthPaletteFromTileset,
  type SnowNorthPalette,
  type SnowNorthResult,
  type SnowNorthStyle,
} from "@/project/snowNorthComposer";
import type { GameMap, Project, TilesetDef } from "@/project/types";

const HERE = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(HERE, "../../..");
const SHEET_PATH = path.join(ROOT, "public/assets/snow-north/snow-north-chipset.png");
const OUT_DIR = path.join(ROOT, "public/assets/snow-north-references");

function verifyScene(
  tileset: TilesetDef,
  palette: SnowNorthPalette,
  style: SnowNorthStyle,
  width: number,
  height: number,
  seed: number,
  res: SnowNorthResult,
): void {
  const map: GameMap = createBlankMap(`${style}_${seed}`, width, height, SNOW_NORTH_ID, tileset.tileSize, tileset);
  map.lowerTiles = [...res.lower];
  map.upperTiles = [...res.upper];
  const project = { tilesets: { [SNOW_NORTH_ID]: tileset }, maps: { [map.id]: map } } as unknown as Project;

  const inside = (x: number, y: number) => x >= 0 && y >= 0 && x < width && y < height;
  const walk = (x: number, y: number) => inside(x, y) && isPassable(project, map, x, y);
  const tag = `[${style} ${width}x${height} seed=${seed}]`;

  if (!walk(res.start.x, res.start.y)) {
    throw new Error(`${tag} start (${res.start.x},${res.start.y}) is blocked`);
  }

  const seen = new Set<number>([res.start.y * width + res.start.x]);
  const queue: { x: number; y: number }[] = [res.start];
  while (queue.length > 0) {
    const cur = queue.pop()!;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const nx = cur.x + dx;
      const ny = cur.y + dy;
      const nk = ny * width + nx;
      if (!inside(nx, ny) || seen.has(nk) || !walk(nx, ny)) continue;
      seen.add(nk);
      queue.push({ x: nx, y: ny });
    }
  }

  for (let i = 0; i < res.buildings.length; i++) {
    const a = res.buildings[i]!;
    for (let j = i + 1; j < res.buildings.length; j++) {
      const b = res.buildings[j]!;
      const overlap =
        a.rect.x < b.rect.x + b.rect.w &&
        a.rect.x + a.rect.w > b.rect.x &&
        a.rect.y < b.rect.y + b.rect.h &&
        a.rect.y + a.rect.h > b.rect.y;
      if (overlap) {
        throw new Error(`${tag} building overlap: ${a.kit} vs ${b.kit}`);
      }
    }
    for (const d of a.doors) {
      if (walk(d.x, d.y)) {
        throw new Error(`${tag} ${a.name} (${a.kit}) door (${d.x},${d.y}) is walkable (must be solid)`);
      }
    }
    for (const acc of a.access) {
      if (!walk(acc.x, acc.y)) {
        throw new Error(`${tag} ${a.name} (${a.kit}) access (${acc.x},${acc.y}) is blocked`);
      }
      if (!seen.has(acc.y * width + acc.x)) {
        throw new Error(`${tag} ${a.name} (${a.kit}) access (${acc.x},${acc.y}) unreachable from start`);
      }
    }
  }

  if (res.exits.length === 0) {
    throw new Error(`${tag} no exits`);
  }
  for (const ex of res.exits) {
    if (!walk(ex.x, ex.y)) {
      throw new Error(`${tag} exit (${ex.x},${ex.y}) is blocked`);
    }
    if (!seen.has(ex.y * width + ex.x)) {
      throw new Error(`${tag} exit (${ex.x},${ex.y}) unreachable from start`);
    }
  }

  const indoor = (SNOW_NORTH_ROOM_STYLES as readonly string[]).includes(style);
  const waterIds = new Set<number>(
    tileset.autotileGroups?.find((g) => g.id === "sn-at-water")?.memberTileIds ?? [],
  );
  const packIds = new Set<number>(
    tileset.autotileGroups?.find((g) => g.id === "sn-at-pack")?.memberTileIds ?? [],
  );

  if (!indoor) {
    const pathKeySet = new Set<number>();
    for (const c of res.pathCells ?? []) {
      const k = c.y * width + c.x;
      pathKeySet.add(k);
      if (!walk(c.x, c.y)) {
        throw new Error(`${tag} path cell (${c.x},${c.y}) is blocked (non-walkable prop or obstacle on path)`);
      }
    }

    for (const p of res.props) {
      const kit = palette.kit(p.kit);
      if (!kit) continue;
      for (let r = 0; r < kit.height; r++) {
        for (let c = 0; c < kit.width; c++) {
          const px = p.x + c;
          const py = p.y + r;
          if (!inside(px, py)) continue;
          const k = py * width + px;
          const lo = kit.rows[r]?.tiles[c] ?? -1;
          const up = kit.rows[r]?.upperTiles?.[c] ?? -1;
          if (lo < 0 && up < 0) continue;
          if (pathKeySet.has(k) && !walk(px, py)) {
            throw new Error(`${tag} solid prop ${p.kit} overlaps path cell (${px},${py})`);
          }
        }
      }
      if (p.kit === "sn-f18-veh-viking-longship") {
        for (let r = 0; r < kit.height; r++) {
          for (let c = 0; c < kit.width; c++) {
            const px = p.x + c;
            const py = p.y + r;
            const loTile = res.lower[py * width + px] ?? -1;
            if (!waterIds.has(loTile)) {
              throw new Error(`${tag} viking-longship cell (${px},${py}) is on non-water tile ${loTile}`);
            }
          }
        }
      }
    }

    // Verify all walkable roadCells (path + plaza + market) AND walkable pack tiles form ONE connected component with start
    const roadNet = new Set<number>();
    for (const c of res.roadCells ?? []) {
      if (walk(c.x, c.y)) roadNet.add(c.y * width + c.x);
    }
    for (let i = 0; i < res.lower.length; i++) {
      const x = i % width;
      const y = Math.floor(i / width);
      if (packIds.has(res.lower[i]!) && walk(x, y)) roadNet.add(i);
    }
    const startKey = res.start.y * width + res.start.x;
    if (!roadNet.has(startKey)) {
      throw new Error(`${tag} start (${res.start.x},${res.start.y}) is not on road network`);
    }
    const roadSeen = new Set<number>([startKey]);
    const rq: number[] = [startKey];
    while (rq.length > 0) {
      const k = rq.pop()!;
      const x = k % width;
      const y = Math.floor(k / width);
      for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
        const nx = x + dx;
        const ny = y + dy;
        const nk = ny * width + nx;
        if (!inside(nx, ny) || roadSeen.has(nk) || !roadNet.has(nk)) continue;
        roadSeen.add(nk);
        rq.push(nk);
      }
    }
    for (const k of roadNet) {
      if (!roadSeen.has(k)) {
        const x = k % width;
        const y = Math.floor(k / width);
        throw new Error(`${tag} disconnected path/pack cell (${x},${y}) not connected to main trunk road`);
      }
    }
  } else if (style === "longhall") {
    const logWalls = res.props.filter((p) => p.kit === "sn-f18-in-carved-log-wall");
    if (logWalls.length === 0) {
      throw new Error(`${tag} missing sn-f18-in-carved-log-wall bays`);
    }
    for (const b of res.props.filter((p) => p.kit === "sn-f18-in-wall-raven-banner")) {
      if (b.y !== 0) {
        throw new Error(`${tag} sn-f18-in-wall-raven-banner at (${b.x},${b.y}) overhangs floor (expected y=0)`);
      }
    }
  }
}

function renderScenePng(sheet: PNG, tilesPerRow: number, tileSize: number, width: number, height: number, res: SnowNorthResult): Buffer {
  const out = new PNG({ width: width * tileSize, height: height * tileSize });
  for (let i = 0; i < out.data.length; i += 4) {
    out.data[i] = 0;
    out.data[i + 1] = 0;
    out.data[i + 2] = 0;
    out.data[i + 3] = 255;
  }

  const blitTile = (tileId: number, dstX: number, dstY: number) => {
    if (tileId < 0) return;
    const srcX = (tileId % tilesPerRow) * tileSize;
    const srcY = Math.floor(tileId / tilesPerRow) * tileSize;
    for (let py = 0; py < tileSize; py++) {
      for (let px = 0; px < tileSize; px++) {
        const si = ((srcY + py) * sheet.width + (srcX + px)) * 4;
        const sa = sheet.data[si + 3] ?? 0;
        if (sa === 0) continue;
        const di = ((dstY + py) * out.width + (dstX + px)) * 4;
        if (sa === 255) {
          out.data[di] = sheet.data[si]!;
          out.data[di + 1] = sheet.data[si + 1]!;
          out.data[di + 2] = sheet.data[si + 2]!;
          out.data[di + 3] = 255;
        } else {
          const inv = 255 - sa;
          out.data[di] = Math.round((sheet.data[si]! * sa + out.data[di]! * inv) / 255);
          out.data[di + 1] = Math.round((sheet.data[si + 1]! * sa + out.data[di + 1]! * inv) / 255);
          out.data[di + 2] = Math.round((sheet.data[si + 2]! * sa + out.data[di + 2]! * inv) / 255);
          out.data[di + 3] = 255;
        }
      }
    }
  };

  for (const layer of [res.lower, res.upper]) {
    for (let i = 0; i < layer.length; i++) {
      const t = layer[i]!;
      if (t < 0) continue;
      const gx = (i % width) * tileSize;
      const gy = Math.floor(i / width) * tileSize;
      blitTile(t, gx, gy);
    }
  }
  return PNG.sync.write(out);
}

function main(): void {
  const tileset = createSnowNorthTileset();
  const palette = snowNorthPaletteFromTileset(tileset);
  const allStyles: readonly SnowNorthStyle[] = [...SNOW_NORTH_OUTDOOR_STYLES, ...SNOW_NORTH_ROOM_STYLES];

  for (const style of allStyles) {
    const min = SNOW_NORTH_MIN_SIZE[style];
    for (const seed of [0, 1, 2]) {
      const res = composeSnowNorth({ width: min.w, height: min.h, style, seed }, palette);
      verifyScene(tileset, palette, style, min.w, min.h, seed, res);
      const f18Count =
        res.buildings.filter((b) => b.kit.startsWith("sn-f18-")).length +
        res.props.filter((p) => p.kit.startsWith("sn-f18-")).length;
      console.log(
        `[PASS min] ${style.padEnd(9)} ${min.w}x${min.h} seed=${seed} | blds=${res.buildings.length} props=${res.props.length} f18=${f18Count}`,
      );
    }
  }

  const sheet = PNG.sync.read(fs.readFileSync(SHEET_PATH));
  fs.mkdirSync(OUT_DIR, { recursive: true });

  const showcases: readonly { file: string; style: SnowNorthStyle; width: number; height: number; seed: number }[] = [
    { file: "f18-village.png", style: "village", width: 48, height: 36, seed: 1 },
    { file: "f18-lake.png", style: "lake", width: 44, height: 32, seed: 1 },
    { file: "f18-longhall.png", style: "longhall", width: 24, height: 16, seed: 1 },
  ];

  for (const sc of showcases) {
    const res = composeSnowNorth({ width: sc.width, height: sc.height, style: sc.style, seed: sc.seed }, palette);
    verifyScene(tileset, palette, sc.style, sc.width, sc.height, sc.seed, res);
    const png = renderScenePng(sheet, tileset.tilesPerRow, tileset.tileSize, sc.width, sc.height, res);
    const outPath = path.join(OUT_DIR, sc.file);
    fs.writeFileSync(outPath, png);
    const f18Blds = res.buildings.filter((b) => b.kit.startsWith("sn-f18-")).map((b) => b.kit);
    const f18Props = [...new Set(res.props.filter((p) => p.kit.startsWith("sn-f18-")).map((p) => p.kit))];
    console.log(
      `[RENDERED] ${sc.file} (${sc.width}x${sc.height}, seed=${sc.seed}) -> blds=[${f18Blds.join(", ")}] f18Props(${f18Props.length})=[${f18Props.join(", ")}]`,
    );
  }
}

main();
