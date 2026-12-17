// Step 3: Ship Diversity Gate + 5-Genre B-Grade Quick-Game Factory Automated QA Gate.
// Usage: bun scripts/qa/adversarial-game-vqa/diversity-gate.mts --out qa-runs/step3-diversity
import { execFileSync } from "node:child_process";
import { mkdirSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { initLocalProjectStore } from "../../../electron/local-store/store.ts";
import {
  createHeadlessBlankProject,
  prepareHeadlessTool,
  runHeadlessToolWithProject,
  serializeHeadlessProject,
  setHeadlessPublicRoot,
} from "../../../src/headless/index.ts";
import { createBlankMap } from "../../../src/project/defaults/defaultMaps.ts";
import { createPirateIslesTileset, PIRATE_ISLES_ID } from "../../../src/project/defaults/pirateIsles.ts";
import { layerTileAt } from "../../../src/project/mapLayers.ts";
import { PIRATE_SHIP_FACINGS, PIRATE_SHIP_STYLES, type PirateShipFacing, type PirateShipStyle } from "../../../src/project/pirateIslesComposer.ts";
import { COMPOSE_PIRATE_ISLES_MAP_TOOL } from "../../../src/editor/tools/pirateIslesTools.ts";
import type { GameMap, Project } from "../../../src/project/types.ts";

const argv = process.argv.slice(2);
const opt = (name: string, fallback: string) => {
  const i = argv.indexOf(`--${name}`);
  return i >= 0 && argv[i + 1] ? argv[i + 1]! : fallback;
};

const outRoot = resolve(opt("out", "qa-runs/step3-diversity"));
mkdirSync(outRoot, { recursive: true });
setHeadlessPublicRoot(resolve("public"));

function serializeMapLayers(map: GameMap) {
  const n = map.width * map.height;
  const l1 = new Array<number>(n);
  const l2 = new Array<number>(n);
  const l3 = new Array<number>(n);
  const l4 = new Array<number>(n);
  for (let i = 0; i < n; i++) {
    l1[i] = map.lowerTiles[i] ?? -1;
    l2[i] = layerTileAt(map, 2, i);
    l3[i] = layerTileAt(map, 3, i);
    l4[i] = layerTileAt(map, 4, i);
  }
  return {
    width: map.width,
    height: map.height,
    l1, l2, l3, l4,
    lighting: map.defaultLighting ?? null,
    climate: map.climate ?? null,
  };
}

// ── PART A: 7 Consecutive Default "배 만들어줘" Ship Diversity Audit ─────────────
console.log("═══ PART A: 7 Consecutive Default Ship Diversity Audit ═══");
const shipProject = createHeadlessBlankProject();
shipProject.name = "선박 다양성 게이트";
const pirateTs = createPirateIslesTileset();
shipProject.tilesets[PIRATE_ISLES_ID] = pirateTs;

interface ShipRecord {
  index: number;
  mapId: string;
  shipStyle: PirateShipStyle;
  shipFacing: PirateShipFacing;
  weather: string;
  seed: number;
  placed: number;
  unreachable: number;
  cells: string[];
  pngPath: string;
}

const shipsDir = resolve(outRoot, "ships");
mkdirSync(shipsDir, { recursive: true });
const shipRecords: ShipRecord[] = [];
const renderPayload: Record<string, unknown>[] = [];
const ARROW: Record<PirateShipFacing, string> = { east: "->", west: "<-", north: "^", south: "v" };

for (let i = 1; i <= 7; i++) {
  const m = createBlankMap(`항해 선박 ${i}`, 46, 30, PIRATE_ISLES_ID, 16, pirateTs);
  shipProject.maps[m.id] = m;
  // Intentionally omit seed, shipStyle & shipFacing to test default non-repeating behavior!
  const res = COMPOSE_PIRATE_ISLES_MAP_TOOL.run(shipProject, { mapId: m.id, kind: "deck" });
  const d = res.data as { shipStyle: PirateShipStyle; shipFacing: PirateShipFacing; weather: string; seed: number; placed: number; unreachable: number };
  const built = shipProject.maps[m.id]!;
  const cells: string[] = [];
  for (let k = 0; k < built.width * built.height; k++) {
    cells.push(`${built.lowerTiles[k]}:${layerTileAt(built, 2, k)}:${layerTileAt(built, 3, k)}:${layerTileAt(built, 4, k)}`);
  }
  const pngPath = resolve(shipsDir, `ship-${i}-${d.shipStyle}-${d.shipFacing}.png`);
  shipRecords.push({
    index: i,
    mapId: m.id,
    shipStyle: d.shipStyle,
    shipFacing: d.shipFacing,
    weather: d.weather,
    seed: d.seed,
    placed: d.placed,
    unreachable: d.unreachable,
    cells,
    pngPath,
  });
  renderPayload.push({
    label: `#${i} ${d.shipStyle} [${d.shipFacing} ${ARROW[d.shipFacing]}] (${d.weather})`,
    pngPath,
    tilesPerRow: pirateTs.tilesPerRow,
    tileSize: pirateTs.tileSize,
    ...serializeMapLayers(built),
  });
  console.log(`  [#${i}] style=${d.shipStyle.padEnd(9)} facing=${d.shipFacing.padEnd(5)} ${ARROW[d.shipFacing]} weather=${d.weather.padEnd(6)} seed=${String(d.seed).padStart(5)} placed=${d.placed} unreachable=${d.unreachable}`);
}

// Compute pairwise tile-grid difference
let minTileDiff = 100;
let sumTileDiff = 0;
let pairCount = 0;
for (let a = 0; a < shipRecords.length; a++) {
  for (let b = a + 1; b < shipRecords.length; b++) {
    let diff = 0;
    const len = shipRecords[a]!.cells.length;
    for (let k = 0; k < len; k++) {
      if (shipRecords[a]!.cells[k] !== shipRecords[b]!.cells[k]) diff++;
    }
    const pct = (diff / len) * 100;
    if (pct < minTileDiff) minTileDiff = pct;
    sumTileDiff += pct;
    pairCount++;
  }
}
const avgTileDiff = sumTileDiff / Math.max(1, pairCount);
const uniqueStyles = new Set(shipRecords.map((r) => r.shipStyle)).size;
const uniqueFacings = new Set(shipRecords.map((r) => r.shipFacing)).size;
const totalUnreachable = shipRecords.reduce((s, r) => s + r.unreachable, 0);

// Render pixel-accurate PNGs + contact sheet + visual pixel diff via Python Pillow
const payloadPath = resolve(shipsDir, "render-payload.json");
const contactSheetPath = resolve(shipsDir, "ships-7-contact-sheet.png");
writeFileSync(payloadPath, JSON.stringify({
  sheetPath: resolve("public/assets/pirate-isles/pirate-isles-chipset.png"),
  contactSheetPath,
  maps: renderPayload,
}));

const pyOut = execFileSync("python3", ["-c", `
import json, math
from PIL import Image, ImageDraw, ImageChops

with open(${JSON.stringify(payloadPath)}) as f:
    cfg = json.load(f)

sheet = Image.open(cfg["sheetPath"]).convert("RGBA")
rendered = []

def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))

for m in cfg["maps"]:
    W, H, ts, tpr = m["width"], m["height"], m["tileSize"], m["tilesPerRow"]
    canvas = Image.new("RGBA", (W * ts, H * ts), (16, 36, 58, 255))
    for layer_key in ("l1", "l2", "l3", "l4"):
        arr = m[layer_key]
        for idx, tid in enumerate(arr):
            if tid is None or tid < 0:
                continue
            sx = (tid % tpr) * ts
            sy = (tid // tpr) * ts
            tile = sheet.crop((sx, sy, sx + ts, sy + ts))
            dx = (idx % W) * ts
            dy = (idx // W) * ts
            canvas.alpha_composite(tile, (dx, dy))
    lighting = m.get("lighting")
    if lighting and lighting.get("ambient", 0) > 0:
        amb = float(lighting["ambient"])
        cr, cg, cb = hex_rgb(lighting.get("color", "#142444"))
        tint = Image.new("RGBA", canvas.size, (
            int(255 * (1 - amb) + cr * amb),
            int(255 * (1 - amb) + cg * amb),
            int(255 * (1 - amb) + cb * amb),
            255,
        ))
        rgb = ImageChops.multiply(canvas.convert("RGB"), tint.convert("RGB"))
        canvas = rgb.convert("RGBA")
    canvas.save(m["pngPath"])
    rendered.append((m["label"], canvas.convert("RGB")))

# Compute pairwise visual pixel diff %
min_vis, sum_vis, pairs = 100.0, 0.0, 0
for i in range(len(rendered)):
    for j in range(i + 1, len(rendered)):
        a = rendered[i][1].resize((184, 120), Image.Resampling.BILINEAR)
        b = rendered[j][1].resize((184, 120), Image.Resampling.BILINEAR)
        diff = ImageChops.difference(a, b)
        px = list(diff.get_flattened_data() if hasattr(diff, "get_flattened_data") else diff.getdata())
        changed = sum(1 for r, g, bl in px if (r + g + bl) > 24)
        pct = changed * 100.0 / len(px)
        min_vis = min(min_vis, pct)
        sum_vis += pct
        pairs += 1

# Build 4x2 contact sheet
tw, th = 368, 240
pad = 12
cols, rows = 4, 2
sheet_img = Image.new("RGB", (cols * tw + (cols + 1) * pad, rows * (th + 24) + (rows + 1) * pad), (15, 20, 28))
draw = ImageDraw.Draw(sheet_img)
for idx, (label, im) in enumerate(rendered):
    c = idx % cols
    r = idx // cols
    x = pad + c * (tw + pad)
    y = pad + r * (th + 24 + pad)
    thumb = im.resize((tw, th), Image.Resampling.NEAREST)
    sheet_img.paste(thumb, (x, y + 20))
    draw.text((x + 4, y + 3), label, fill=(230, 238, 248))
sheet_img.save(cfg["contactSheetPath"])
print(json.dumps({"minVisualDiffPct": round(min_vis, 2), "avgVisualDiffPct": round(sum_vis / max(1, pairs), 2)}))
`], { encoding: "utf8" }).trim();

const visStats = JSON.parse(pyOut) as { minVisualDiffPct: number; avgVisualDiffPct: number };
console.log(`  Ship Diversity: uniqueStyles=${uniqueStyles}/${PIRATE_SHIP_STYLES.length}, uniqueFacings=${uniqueFacings}/${PIRATE_SHIP_FACINGS.length}, minTileDiff=${minTileDiff.toFixed(1)}%, avgTileDiff=${avgTileDiff.toFixed(1)}%, minVisualDiff=${visStats.minVisualDiffPct}%, avgVisualDiff=${visStats.avgVisualDiffPct}%`);

// ── PART B: 5-Genre (+2 Ship Archetype) B-Grade One-Click Game Factory + QA Gate ─
console.log("\n═══ PART B: 6 B-Grade Games via scaffold_quick_game + qa-game check ═══");
const factoryJobs: { id: string; args: Record<string, unknown> }[] = [
  { id: "01-voyage-boarding", args: { genre: "voyage", shipStyle: "boarding", shipFacing: "north", title: "북상 접현 전투! 두 척의 바다", seed: 401 } },
  { id: "02-voyage-ghost", args: { genre: "voyage", shipStyle: "ghost", shipFacing: "west", title: "서쪽 안개 속 유령선", seed: 402 } },
  { id: "03-village-desert", args: { genre: "village-dungeon", world: "desert_east", title: "황금 오아시스와 모래의 왕", seed: 403 } },
  { id: "04-mystery-gothic", args: { genre: "mystery", world: "gothic", title: "황혼 저택의 암호", seed: 404 } },
  { id: "05-survival-sf", args: { genre: "survival", world: "sf_station", title: "오르빗 섹터 9 탈출", seed: 405 } },
  { id: "06-expedition-sky", args: { genre: "expedition", world: "sky_island", title: "구름나루와 바람의 성유물", seed: 406 } },
];

interface GameQaSummary {
  id: string;
  title: string;
  genre: string;
  world: string;
  shipStyle?: string;
  uiLook: string;
  buildMs: number;
  blockers: number;
  warnings: number;
  endingReached: boolean;
  livePath: string;
  projectDir: string;
}

const gameResults: GameQaSummary[] = [];
for (const job of factoryJobs) {
  const t0 = Date.now();
  let project: Project = createHeadlessBlankProject();
  await prepareHeadlessTool("scaffold_quick_game", job.args, project);
  const runRes = runHeadlessToolWithProject(project, "scaffold_quick_game", job.args);
  if (!runRes.result.ok) throw new Error(`run scaffold_quick_game failed for ${job.id}: ${runRes.result.summary}`);
  project = runRes.project;
  const data = runRes.result.data as { title: string; genre: string; world: string; shipStyle?: string; uiLook: string };

  const gameDir = resolve(outRoot, job.id);
  const projectDir = resolve(gameDir, "project");
  rmSync(gameDir, { recursive: true, force: true });
  mkdirSync(projectDir, { recursive: true });
  const localStore = await initLocalProjectStore({ projectDir, projectId: `step3-${job.id}` });
  try {
    const saved = await localStore.saveProject(project);
    if (saved.kind !== "saved") throw new Error(`SQLite save conflict for ${job.id}`);
  } finally {
    localStore.close();
  }
  const livePath = resolve(gameDir, "live.json");
  const serialized = serializeHeadlessProject(project);
  writeFileSync(livePath, serialized);
  writeFileSync(resolve(gameDir, "project.json"), serialized);
  const buildMs = Date.now() - t0;

  // Run real qa-game/check.mts static + autoplay ending verification (writes check.json into gameDir)
  execFileSync("bun", ["scripts/qa-game/check.mts", "--project", livePath, "--out", gameDir, "--quiet"], { encoding: "utf8" });
  const qaJson = JSON.parse(readFileSync(resolve(gameDir, "check.json"), "utf8")) as {
    counts?: { blocker?: number; warning?: number };
    autoPlay?: { runs?: { ok?: boolean; endingReached?: string }[] };
    findings?: { severity: string; code: string; message: string }[];
  };
  const blockers = qaJson.counts?.blocker ?? 0;
  const warnings = qaJson.counts?.warning ?? 0;
  const runs = qaJson.autoPlay?.runs ?? [];
  const endingReached = runs.some((r) => r.ok === true && Boolean(r.endingReached));
  if (blockers > 0 || warnings > 0) {
    console.log("    findings:", (qaJson.findings ?? []).map((f) => `${f.severity}:${f.code}:${f.message}`).join(" | "));
  }

  gameResults.push({
    id: job.id,
    title: data.title,
    genre: data.genre,
    world: data.world,
    ...(data.shipStyle ? { shipStyle: data.shipStyle } : {}),
    uiLook: data.uiLook,
    buildMs,
    blockers,
    warnings,
    endingReached,
    livePath,
    projectDir,
  });
  console.log(`  [${job.id}] ${data.title} (${data.genre}/${data.world}${data.shipStyle ? `/${data.shipStyle}` : ""}) built=${buildMs}ms blockers=${blockers} warnings=${warnings} ending=${endingReached}`);
}

// ── Gate Assertions ────────────────────────────────────────────────────────────
const gateChecks = {
  uniqueShipStylesAll7: uniqueStyles === PIRATE_SHIP_STYLES.length,
  uniqueShipFacingsAll4: uniqueFacings === PIRATE_SHIP_FACINGS.length,
  zeroUnreachableShips: totalUnreachable === 0,
  minTileDiffPass: minTileDiff >= 20,
  minVisualDiffPass: visStats.minVisualDiffPct >= 15,
  allGamesZeroBlockers: gameResults.every((g) => g.blockers === 0),
  allGamesZeroWarnings: gameResults.every((g) => g.warnings === 0),
  allGamesReachEnding: gameResults.every((g) => g.endingReached),
};

const allPassed = Object.values(gateChecks).every(Boolean);
const report = {
  passed: allPassed,
  generatedAt: new Date().toISOString(),
  shipDiversity: {
    count: shipRecords.length,
    uniqueStyles,
    uniqueFacings,
    styles: shipRecords.map((r) => ({ index: r.index, shipStyle: r.shipStyle, shipFacing: r.shipFacing, weather: r.weather, seed: r.seed, placed: r.placed, unreachable: r.unreachable, pngPath: r.pngPath })),
    minTileDiffPct: Number(minTileDiff.toFixed(2)),
    avgTileDiffPct: Number(avgTileDiff.toFixed(2)),
    ...visStats,
    contactSheetPath,
  },
  bGradeFactory: {
    count: gameResults.length,
    avgBuildMs: Math.round(gameResults.reduce((s, g) => s + g.buildMs, 0) / gameResults.length),
    games: gameResults,
  },
  gateChecks,
};

const reportPath = resolve(outRoot, "diversity-gate-report.json");
writeFileSync(reportPath, JSON.stringify(report, null, 2));
console.log("\n═══ DIVERSITY & B-GRADE GATE SUMMARY ═══");
console.log(JSON.stringify({ passed: allPassed, gateChecks, reportPath }, null, 2));
if (!allPassed) process.exit(1);
