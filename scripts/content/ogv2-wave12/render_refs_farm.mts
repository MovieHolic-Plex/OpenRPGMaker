// scripts/content/ogv2-wave12/render_refs_farm.mts
// Farm Valley (`farm_valley`): Standalone composer verification & live reference PNG renderer.
// Run via: npx tsx scripts/content/ogv2-wave12/render_refs_farm.mts
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { PNG } from "pngjs";
import {
  composeFarmValley,
  farmValleyPaletteFromTileset,
  type FarmValleyResult,
  type FarmValleyStyle,
} from "@/project/farmValleyComposer";
import type { TilesetDef } from "@/project/types";

function renderComposedPng(
  res: FarmValleyResult,
  sheet: PNG,
  tilesPerRow = 48,
  tileSize = 16,
): Buffer {
  const out = new PNG({
    width: res.width * tileSize,
    height: res.height * tileSize,
  });

  // Clean dark slate background for cutaway interior void cells
  for (let i = 0; i < out.data.length; i += 4) {
    out.data[i] = 18;
    out.data[i + 1] = 20;
    out.data[i + 2] = 28;
    out.data[i + 3] = 255;
  }

  const blitTile = (tileId: number | undefined, gx: number, gy: number): void => {
    if (tileId === undefined || tileId < 0) return;
    const sx0 = (tileId % tilesPerRow) * tileSize;
    const sy0 = Math.floor(tileId / tilesPerRow) * tileSize;
    if (sy0 + tileSize > sheet.height) return;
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

const tilesetJson = JSON.parse(
  readFileSync("src/assets/farmValleyTileset.json", "utf8"),
) as TilesetDef;
const sheet = PNG.sync.read(
  readFileSync("public/assets/farm-valley/farm-valley-chipset.png"),
);
const pal = farmValleyPaletteFromTileset(tilesetJson);

const OUT_DIR = "public/assets/farm-valley-references";
mkdirSync(OUT_DIR, { recursive: true });

const SCENES: readonly {
  readonly style: FarmValleyStyle;
  readonly width: number;
  readonly height: number;
  readonly seed: number;
  readonly outFile: string;
}[] = [
  {
    style: "homestead_farm",
    width: 50,
    height: 40,
    seed: 1,
    outFile: `${OUT_DIR}/w12-homestead-farm.png`,
  },
  {
    style: "orchard_winery_market",
    width: 48,
    height: 38,
    seed: 1,
    outFile: `${OUT_DIR}/w12-orchard-winery.png`,
  },
  {
    style: "cozy_farmhouse_interior",
    width: 42,
    height: 32,
    seed: 1,
    outFile: `${OUT_DIR}/w12-farmhouse-interior.png`,
  },
];

const usedKits = new Set<string>();

for (const s of SCENES) {
  const res = composeFarmValley(pal, {
    style: s.style,
    width: s.width,
    height: s.height,
    seed: s.seed,
  });
  for (const b of res.buildings) usedKits.add(b.kit);
  for (const p of res.props) usedKits.add(p.kit);

  const buf = renderComposedPng(
    res,
    sheet,
    tilesetJson.tilesPerRow ?? 48,
    tilesetJson.tileSize ?? 16,
  );
  writeFileSync(s.outFile, buf);
  console.log(
    `[farm_valley] ${s.style} (${res.width}x${res.height}) -> ${s.outFile} | buildings=${res.buildings.length} props=${res.props.length} bytes=${buf.length}`,
  );
}

const nonTerrainKits = (tilesetJson.structureKits ?? [])
  .map((k) => k.id)
  .filter((id) => !id.startsWith("fm-ter-"));
const missing = nonTerrainKits.filter((id) => !usedKits.has(id));
console.log(
  `[farm_valley] Non-terrain kit coverage: ${nonTerrainKits.length - missing.length}/${nonTerrainKits.length}`,
);
if (missing.length > 0) {
  console.log(`  Missing kits: ${missing.join(", ")}`);
}
