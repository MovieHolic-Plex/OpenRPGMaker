// scripts/content/ogv2-wave12/render_refs_hunter.mts
// Render & verify the 3 Hunter Gate (`hunter_gate`) reference scenes via `composeHunterGate`.
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { PNG } from "pngjs";
import {
  composeHunterGate,
  HUNTER_GATE_DEFAULT_SIZE,
  hunterGatePaletteFromTileset,
  type HunterGateResult,
  type HunterGateStyle,
} from "../../../src/project/hunterGateComposer";
import type { TilesetDef } from "../../../src/project/types";

function renderComposedPng(
  res: HunterGateResult,
  sheet: PNG,
  tilesPerRow = 48,
  tileSize = 16,
): Buffer {
  const out = new PNG({
    width: res.width * tileSize,
    height: res.height * tileSize,
  });

  // Dark obsidian backdrop fallback
  for (let i = 0; i < out.data.length; i += 4) {
    out.data[i] = 16;
    out.data[i + 1] = 18;
    out.data[i + 2] = 26;
    out.data[i + 3] = 255;
  }

  const blitTile = (tileId: number | undefined, gx: number, gy: number): void => {
    if (tileId === undefined || tileId < 0) return;
    const sx0 = (tileId % tilesPerRow) * tileSize;
    const sy0 = Math.floor(tileId / tilesPerRow) * tileSize;
    if (sx0 + tileSize > sheet.width || sy0 + tileSize > sheet.height) return;
    const dx0 = gx * tileSize;
    const dy0 = gy * tileSize;
    for (let py = 0; py < tileSize; py++) {
      for (let px = 0; px < tileSize; px++) {
        const si = ((sy0 + py) * sheet.width + (sx0 + px)) * 4;
        const sa = sheet.data[si + 3]!;
        if (sa === 0) continue;
        const di = ((dy0 + py) * out.width + (dx0 + px)) * 4;
        if (sa === 255) {
          out.data[di] = sheet.data[si]!;
          out.data[di + 1] = sheet.data[si + 1]!;
          out.data[di + 2] = sheet.data[si + 2]!;
          out.data[di + 3] = 255;
        } else {
          const inv = 255 - sa;
          out.data[di] = Math.round((sheet.data[si]! * sa + out.data[di]! * inv) / 255);
          out.data[di + 1] = Math.round(
            (sheet.data[si + 1]! * sa + out.data[di + 1]! * inv) / 255,
          );
          out.data[di + 2] = Math.round(
            (sheet.data[si + 2]! * sa + out.data[di + 2]! * inv) / 255,
          );
          out.data[di + 3] = 255;
        }
      }
    }
  };

  for (let y = 0; y < res.height; y++) {
    for (let x = 0; x < res.width; x++) {
      const idx = y * res.width + x;
      blitTile(res.lower[idx], x, y);
      blitTile(res.upper[idx], x, y);
    }
  }

  return PNG.sync.write(out);
}

const rawTs = JSON.parse(
  readFileSync("src/assets/hunterGateTileset.json", "utf8"),
) as TilesetDef;
const sheet = PNG.sync.read(
  readFileSync("public/assets/hunter-gate/hunter-gate-chipset.png"),
);
const pal = hunterGatePaletteFromTileset(rawTs);

const outDir = "public/assets/hunter-gate-references";
mkdirSync(outDir, { recursive: true });

const targets: readonly {
  readonly style: HunterGateStyle;
  readonly filename: string;
}[] = [
  { style: "red_gate_outbreak", filename: "w12-red-gate-outbreak.png" },
  { style: "abyss_boss_raid", filename: "w12-abyss-boss-raid.png" },
  { style: "guild_awakening_hq", filename: "w12-guild-awakening-hq.png" },
];

const seenKits = new Set<string>();

for (const t of targets) {
  const dim = HUNTER_GATE_DEFAULT_SIZE[t.style];
  const res = composeHunterGate(pal, {
    style: t.style,
    width: dim.w,
    height: dim.h,
    seed: 1,
  });

  const missingLower = res.lower.filter((id) => id < 0).length;
  if (missingLower > 0) {
    throw new Error(`${t.style}: found ${missingLower} negative lower tiles`);
  }

  // Multi-seed smoke check
  for (const seed of [2, 3, 4]) {
    const r2 = composeHunterGate(pal, {
      style: t.style,
      width: dim.w,
      height: dim.h,
      seed,
    });
    if (r2.lower.length !== dim.w * dim.h || r2.upper.length !== dim.w * dim.h) {
      throw new Error(`${t.style} seed=${seed}: invalid layer length`);
    }
  }

  for (const bld of res.buildings) seenKits.add(bld.kit);
  for (const p of res.props) seenKits.add(p.kit);

  const outPath = `${outDir}/${t.filename}`;
  const pngBuf = renderComposedPng(
    res,
    sheet,
    rawTs.tilesPerRow ?? 48,
    rawTs.tileSize ?? 16,
  );
  writeFileSync(outPath, pngBuf);

  const uniqueInScene = new Set([
    ...res.buildings.map((b) => b.kit),
    ...res.props.map((p) => p.kit),
  ]);
  console.log(
    `[hunter_gate] ${t.style} (${res.width}x${res.height}) -> ${outPath} | buildings=${res.buildings.length}, props=${res.props.length}, uniqueKits=${uniqueInScene.size}, start=(${res.start.x},${res.start.y})`,
  );
}

console.log(`[hunter_gate] Total distinct structure/prop/building kits stamped across 3 scenes: ${seenKits.size}`);
