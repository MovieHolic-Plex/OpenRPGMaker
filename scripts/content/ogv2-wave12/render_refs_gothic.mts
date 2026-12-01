// scripts/content/ogv2-wave12/render_refs_gothic.mts
// Render & verify the 3 Gothic Manor Wave12 Carbon live reference maps via composeGothicManor.
// Run: npx tsx scripts/content/ogv2-wave12/render_refs_gothic.mts
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { PNG } from "pngjs";
import {
  composeGothicManor,
  GOTHIC_MANOR_DEFAULT_SIZE,
  gothicManorPaletteFromTileset,
  type GothicManorResult,
  type GothicManorStyle,
} from "../../../src/project/gothicManorComposer";
import type { AutotileGroup, PassFlag, StructureKitDef, TileAiMetadata, TileGroupMetadata } from "../../../src/project/types";

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const ROOT = path.resolve(__dirname, "../../..");

interface RawTilesetJson {
  readonly tileSize: number;
  readonly tilesPerRow: number;
  readonly count: number;
  readonly passability: readonly PassFlag[];
  readonly priority: readonly ("lower" | "upper")[];
  readonly tileMeta: readonly TileAiMetadata[];
  readonly tileGroups: readonly TileGroupMetadata[];
  readonly autotileGroups: readonly AutotileGroup[];
  readonly structureKits: readonly StructureKitDef[];
}

const rawTs = JSON.parse(
  readFileSync(path.join(ROOT, "src/assets/gothicManorTileset.json"), "utf8"),
) as RawTilesetJson;
const sheet = PNG.sync.read(
  readFileSync(path.join(ROOT, "public/assets/gothic-manor/gothic-manor-chipset.png")),
);
const pal = gothicManorPaletteFromTileset(rawTs);

function renderResultPng(res: GothicManorResult, width: number, height: number): Buffer {
  const tileSize = rawTs.tileSize || 16;
  const tpr = rawTs.tilesPerRow || 48;
  const out = new PNG({ width: width * tileSize, height: height * tileSize });

  for (let i = 0; i < out.data.length; i += 4) {
    out.data[i] = 16;
    out.data[i + 1] = 16;
    out.data[i + 2] = 24;
    out.data[i + 3] = 255;
  }

  const blit = (tid: number | undefined, gx: number, gy: number): void => {
    if (tid === undefined || tid < 0) return;
    const sx0 = (tid % tpr) * tileSize;
    const sy0 = Math.floor(tid / tpr) * tileSize;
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
          out.data[di + 1] = Math.round((sheet.data[si + 1]! * sa + out.data[di + 1]! * inv) / 255);
          out.data[di + 2] = Math.round((sheet.data[si + 2]! * sa + out.data[di + 2]! * inv) / 255);
          out.data[di + 3] = 255;
        }
      }
    }
  };

  for (let y = 0; y < height; y++) {
    for (let x = 0; x < width; x++) {
      const idx = y * width + x;
      blit(res.lower[idx], x, y);
      blit(res.upper[idx], x, y);
    }
  }

  return PNG.sync.write(out);
}

function isPassableTile(tid: number): boolean {
  if (tid < 0) return true;
  const p = rawTs.passability[tid];
  if (!p) return false;
  return Boolean(p.up || p.down || p.left || p.right);
}

function auditMap(style: GothicManorStyle, width: number, height: number, res: GothicManorResult): void {
  let layerErrors = 0;
  for (let i = 0; i < width * height; i++) {
    const lo = res.lower[i]!;
    const up = res.upper[i]!;
    if (lo < 0) throw new Error(`[${style}] void lower tile at index ${i}`);
    if (rawTs.priority[lo] === "upper" && rawTs.tileMeta[lo]?.defaultLayer === "upper") {
      layerErrors++;
    }
    if (up >= 0 && rawTs.priority[up] === "lower" && !rawTs.tileMeta[up]?.locked) {
      layerErrors++;
    }
  }
  if (layerErrors > 0) {
    throw new Error(`[${style}] GM-LAYER mismatch count: ${layerErrors}`);
  }

  const walk = new Array<boolean>(width * height).fill(false);
  for (let i = 0; i < width * height; i++) {
    walk[i] = isPassableTile(res.lower[i]!) && isPassableTile(res.upper[i]!);
  }

  const startIdx = res.start.y * width + res.start.x;
  if (!walk[startIdx]) {
    throw new Error(`[${style}] start cell (${res.start.x},${res.start.y}) is blocked!`);
  }

  const visited = new Array<boolean>(width * height).fill(false);
  const stack = [startIdx];
  visited[startIdx] = true;
  let reachableCount = 0;
  while (stack.length > 0) {
    const cur = stack.pop()!;
    reachableCount++;
    const cx = cur % width;
    const cy = Math.floor(cur / width);
    for (const [nx, ny] of [
      [cx + 1, cy],
      [cx - 1, cy],
      [cx, cy + 1],
      [cx, cy - 1],
    ] as const) {
      if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
      const ni = ny * width + nx;
      if (walk[ni] && !visited[ni]) {
        visited[ni] = true;
        stack.push(ni);
      }
    }
  }

  for (const bld of res.buildings) {
    const ok = bld.access.some((ac) => {
      if (ac.x < 0 || ac.y < 0 || ac.x >= width || ac.y >= height) return false;
      return visited[ac.y * width + ac.x];
    });
    if (!ok) {
      throw new Error(
        `[${style}] building ${bld.kit} at (${bld.rect.x},${bld.rect.y}) door access ${JSON.stringify(bld.access)} not reachable from start!`,
      );
    }
  }

  // Strict Gate-Chokepoint & Watertight Perimeter Check for outdoor fenced styles:
  // Verify that blocking ONLY the 2 carriageway columns (start.x, start.x+1) at the gate threshold
  // completely isolates `start` from the interior courtyard (proving 0 fence/corner/edge leaks!).
  if (style !== "detective_manor_interior") {
    const gateRowY = height - 3; // fenceSouthY + 1 (stone pier base row)
    for (const gx of [res.start.x, res.start.x + 1]) {
      for (let gy = height - 6; gy <= height - 3; gy++) {
        if (!walk[gy * width + gx]) {
          throw new Error(`[${style}] main gate carriageway cell (${gx},${gy}) is NOT passable!`);
        }
      }
    }
    const sealed = walk.slice();
    sealed[gateRowY * width + res.start.x] = false;
    sealed[gateRowY * width + (res.start.x + 1)] = false;
    const seenLeak = new Array<boolean>(width * height).fill(false);
    const q = [startIdx];
    seenLeak[startIdx] = true;
    while (q.length > 0) {
      const cur = q.pop()!;
      const cx = cur % width;
      const cy = Math.floor(cur / width);
      for (const [nx, ny] of [
        [cx + 1, cy],
        [cx - 1, cy],
        [cx, cy + 1],
        [cx, cy - 1],
      ] as const) {
        if (nx < 0 || ny < 0 || nx >= width || ny >= height) continue;
        const ni = ny * width + nx;
        if (sealed[ni] && !seenLeak[ni]) {
          seenLeak[ni] = true;
          q.push(ni);
        }
      }
    }
    for (const bld of res.buildings) {
      for (const ac of bld.access) {
        if (seenLeak[ac.y * width + ac.x]) {
          throw new Error(
            `[${style}] PERIMETER LEAK: start reached ${bld.kit} door (${ac.x},${ac.y}) by sneaking around the perimeter fence!`,
          );
        }
      }
    }
  }

  const uniqueKits = Array.from(new Set([...res.buildings.map((b) => b.kit), ...res.props.map((p) => p.kit)]));
  console.log(
    `[OK] ${style} (${width}x${height}): buildings=${res.buildings.length}, props=${res.props.length}, reachableCells=${reachableCount}, uniqueKits=${uniqueKits.length}`,
  );
  console.log(`     kits: ${uniqueKits.join(", ")}`);
}

const outDir = path.join(ROOT, "public/assets/gothic-manor-references");
mkdirSync(outDir, { recursive: true });

const targets: readonly { style: GothicManorStyle; filename: string }[] = [
  { style: "manor_estate", filename: "w12-manor-estate.png" },
  { style: "crimson_chapel_graveyard", filename: "w12-chapel-graveyard.png" },
  { style: "detective_manor_interior", filename: "w12-detective-interior.png" },
];

for (const t of targets) {
  const size = GOTHIC_MANOR_DEFAULT_SIZE[t.style];
  const res = composeGothicManor(pal, {
    style: t.style,
    width: size.w,
    height: size.h,
    seed: 1,
  });
  auditMap(t.style, size.w, size.h, res);
  const pngBuf = renderResultPng(res, size.w, size.h);
  const outPath = path.join(outDir, t.filename);
  writeFileSync(outPath, pngBuf);
  console.log(`     wrote -> ${outPath} (${pngBuf.length} bytes)`);
}
