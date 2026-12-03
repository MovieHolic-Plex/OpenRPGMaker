#!/usr/bin/env bun
/**
 * 오브젝트 통행성(★/○/×) · 문(entrance) · 상호작용(interact/keeper/seat/board) 자동 매핑 CLI.
 *
 * 다음 에이전트가 한눈에 이해하고 그대로 재사용할 수 있도록 설계된 단일 도구:
 * - 출력 통행성 규약 = `ObjectSpecV1.passage` (`src/project/objectSpec.ts` `OBJECT_SPEC_PASSAGE_CHARS`):
 *     `.` = 밟고 지나감 (○)
 *     `X` = 막힘/충돌 (×)
 *     `*` = 캐릭터 위로 그려지며 뒤로 통과 가능 (★ — 나무 수관, 지붕 처마)
 *     ` ` = 빈 칸(타일 없음)
 * - 출력 부위 규약 = `StructureKitPart` (`src/project/types/base.ts` + `src/project/kitSemantics.ts`):
 *     `{ id, kind, dx, dy, w, h, approach?: { dx, dy }, facing?, note? }`
 * - 기본 모델: `gemini-4-hydrogen` (`effort: medium`, 공식 `agy acp` 경로) — 4× 확대 + 16px 격자 + 축 번호 PNG 입력.
 * - 출력물 (`--out <dir>`):
 *     1) `manifest.json` (`schema: "oprn-object-semantics/1"`, 범례 포함 — 다음 에이전트가 그대로 읽어 적용 가능)
 *     2) `review.html` (4× 오버레이 검수 시트 — 파랑=문, 초록=★통과, 빨강=막힘, 노랑=상호작용, 보라=점원)
 *     3) `<kit>-overlay.png`
 *
 * 사용 예:
 *   bun scripts/content/map-object-semantics.mts --tileset gothic_manor --missing-doors --out /tmp/sem-gothic
 *   bun scripts/content/map-object-semantics.mts --tileset beodeul_city --trees --limit 8 --out /tmp/sem-trees
 *   bun scripts/content/map-object-semantics.mts --tileset joseon_baram --kit jb-thatch_smithy --out /tmp/sem-smithy
 *   bun scripts/content/map-object-semantics.mts --tileset beodeul_city --kit bd-bld-ref-plankfarm-a --dry-inspect
 */
import { mkdirSync, writeFileSync } from "node:fs";
import { resolve } from "node:path";
import { PNG } from "pngjs";
import { createBlankProject } from "../../src/project/defaults";
import { readTileset } from "../../src/project/lazyTilesetRead";
import { KIT_PASSAGE_LEGEND, KIT_SEMANTICS_SCHEMA, kitPassageGrid, validateKitParts } from "../../src/project/kitSemantics";
import { renderMapPng } from "../qa-game/render.mts";
import { agyAdapter } from "../lib/localCliAgent/agy.ts";
import type { Dir, Project, SectionStructureKitDef, StructureKitPart, StructureKitPartKind } from "../../src/project/types";

const argv = process.argv.slice(2);
const flag = (name: string) => argv.includes(`--${name}`);
const opt = (name: string): string | undefined => {
  const i = argv.indexOf(`--${name}`);
  return i >= 0 ? argv[i + 1] : undefined;
};

if (flag("help") || flag("h")) {
  console.log([
    "Usage: bun scripts/content/map-object-semantics.mts --tileset <id> [options]",
    "  --tileset <id>     Target bundled tileset id (e.g. beodeul_city, gothic_manor, joseon_baram)",
    "  --kit <id,id,...>  Specific structureKit id(s) to map",
    "  --missing-doors    Select 3x3+ building-like kits that lack an entrance part",
    "  --trees            Select non-1x1 tree kits whose canopy tiles are currently blocked (X)",
    "  --limit <N>        Max kits to run (default: 10)",
    "  --concurrency <N>  Parallel Hydrogen calls (default: 4)",
    "  --model <id>       Agy model id (default: gemini-4-hydrogen)",
    "  --effort <lvl>     low | medium | high (default: medium)",
    "  --dry-inspect      Print current engine passage grid & parts without calling Hydrogen",
    "  --out <dir>        Output folder for manifest.json + review.html + PNG overlays",
  ].join("\n"));
  process.exit(0);
}

const tilesetId = opt("tileset");
if (!tilesetId) {
  console.error("Error: --tileset <id> is required (use --help for usage).");
  process.exit(2);
}

const VALID_PART_KINDS: ReadonlySet<string> = new Set<StructureKitPartKind>([
  "entrance", "interact", "keeper", "seat", "board", "sign", "anchor", "window",
]);
const VALID_DIRS: ReadonlySet<string> = new Set<Dir>(["up", "down", "left", "right"]);

const DIGITS: Record<string, string[]> = {
  "0": ["111", "101", "101", "101", "111"],
  "1": ["010", "110", "010", "010", "111"],
  "2": ["111", "001", "111", "100", "111"],
  "3": ["111", "001", "111", "001", "111"],
  "4": ["101", "101", "111", "001", "001"],
  "5": ["111", "100", "111", "001", "111"],
  "6": ["111", "100", "111", "101", "111"],
  "7": ["111", "001", "001", "001", "001"],
  "8": ["111", "101", "111", "101", "111"],
  "9": ["111", "101", "111", "001", "111"],
};

function putPx(png: PNG, x: number, y: number, r: number, g: number, b: number, a = 255) {
  if (x < 0 || y < 0 || x >= png.width || y >= png.height) return;
  const i = (y * png.width + x) * 4;
  if (a === 255) {
    png.data[i] = r; png.data[i + 1] = g; png.data[i + 2] = b; png.data[i + 3] = 255;
  } else {
    const t = a / 255;
    png.data[i] = Math.round(r * t + png.data[i]! * (1 - t));
    png.data[i + 1] = Math.round(g * t + png.data[i + 1]! * (1 - t));
    png.data[i + 2] = Math.round(b * t + png.data[i + 2]! * (1 - t));
    png.data[i + 3] = 255;
  }
}

function drawNum(png: PNG, num: number, cx: number, cy: number, scale = 2) {
  const s = String(num);
  const totalW = s.length * 4 * scale - scale;
  let ox = Math.round(cx - totalW / 2);
  const oy = Math.round(cy - (5 * scale) / 2);
  for (const ch of s) {
    const bmp = DIGITS[ch];
    if (!bmp) continue;
    for (let r = 0; r < 5; r++) for (let c = 0; c < 3; c++) {
      if (bmp[r]![c] !== "1") continue;
      for (let dy = 0; dy < scale; dy++) for (let dx = 0; dx < scale; dx++) {
        putPx(png, ox + c * scale + dx, oy + r * scale + dy, 245, 248, 255, 255);
      }
    }
    ox += 4 * scale;
  }
}

function drawBox(png: PNG, x: number, y: number, w: number, h: number, rgb: [number, number, number], fillA: number, borderW = 2) {
  for (let py = y; py < y + h; py++) {
    for (let px = x; px < x + w; px++) {
      const border = px - x < borderW || y + h - 1 - py < borderW || py - y < borderW || x + w - 1 - px < borderW;
      putPx(png, px, py, rgb[0], rgb[1], rgb[2], border ? 235 : fillA);
    }
  }
}

function makeGriddedPng(raw1x: Buffer, ox: number, oy: number, w: number, h: number, tileSize: number) {
  const src = PNG.sync.read(raw1x);
  const scale = Math.max(2, Math.round(64 / tileSize));
  const cellPx = tileSize * scale;
  const pad = 28;
  const dst = new PNG({ width: pad + w * cellPx + 4, height: pad + h * cellPx + 4 });
  for (let y = 0; y < dst.height; y++) for (let x = 0; x < dst.width; x++) putPx(dst, x, y, 22, 26, 36, 255);
  for (let py = 0; py < h * tileSize; py++) {
    for (let px = 0; px < w * tileSize; px++) {
      const si = ((oy * tileSize + py) * src.width + (ox * tileSize + px)) * 4;
      for (let dy = 0; dy < scale; dy++) for (let dx = 0; dx < scale; dx++) {
        putPx(dst, pad + px * scale + dx, pad + py * scale + dy, src.data[si]!, src.data[si + 1]!, src.data[si + 2]!, 255);
      }
    }
  }
  for (let gx = 0; gx <= w; gx++) for (let y = pad; y <= pad + h * cellPx; y++) putPx(dst, pad + gx * cellPx, y, 255, 255, 255, 130);
  for (let gy = 0; gy <= h; gy++) for (let x = pad; x <= pad + w * cellPx; x++) putPx(dst, x, pad + gy * cellPx, 255, 255, 255, 130);
  for (let gx = 0; gx < w; gx++) drawNum(dst, gx, pad + gx * cellPx + cellPx / 2, pad / 2, 2);
  for (let gy = 0; gy < h; gy++) drawNum(dst, gy, pad / 2, pad + gy * cellPx + cellPx / 2, 2);
  return { png: dst, buf: PNG.sync.write(dst), pad, cellPx };
}

function renderOverlay(base: PNG, pad: number, cellPx: number, passage: readonly string[], parts: readonly StructureKitPart[]): Buffer {
  const out = new PNG({ width: base.width, height: base.height });
  base.data.copy(out.data);
  for (let y = 0; y < passage.length; y++) {
    const row = passage[y] ?? "";
    for (let x = 0; x < row.length; x++) {
      const ch = row[x];
      const px = pad + x * cellPx + 2, py = pad + y * cellPx + 2, sz = cellPx - 4;
      if (ch === "X") drawBox(out, px, py, sz, sz, [235, 75, 75], 54, 2);
      else if (ch === "*") drawBox(out, px, py, sz, sz, [60, 220, 120], 60, 2);
    }
  }
  for (const pt of parts) {
    const px = pad + pt.dx * cellPx + 4;
    const py = pad + (pt.kind === "entrance" ? pt.dy + pt.h - 1 : pt.dy) * cellPx + 4;
    const ph = pt.kind === "entrance" ? 1 : pt.h;
    const col: [number, number, number] =
      pt.kind === "entrance" ? [70, 155, 255] :
      pt.kind === "keeper" ? [200, 100, 255] :
      [255, 200, 50];
    drawBox(out, px, py, pt.w * cellPx - 8, ph * cellPx - 8, col, 48, 4);
  }
  return PNG.sync.write(out);
}

const ALLOWED_RAW_PASSAGE_RE = /^[.X*O#D ]*$/u;

/** 모델이 반환한 통행 행렬의 크기·문자 형식을 먼저 검증한다(누락·오형식을 모두 '.'로 덮지 않게). */
function validateRawPassageGrid(kit: SectionStructureKitDef, rawGrid: unknown): string[] {
  if (!Array.isArray(rawGrid) || rawGrid.length !== kit.height) {
    return [`passage grid must have ${kit.height} rows (got ${Array.isArray(rawGrid) ? rawGrid.length : typeof rawGrid})`];
  }
  const errors: string[] = [];
  for (let y = 0; y < kit.height; y++) {
    const row = rawGrid[y];
    if (typeof row !== "string" || row.length !== kit.width) {
      errors.push(`passage row ${y} must be string of length ${kit.width}`);
    } else if (!ALLOWED_RAW_PASSAGE_RE.test(row)) {
      errors.push(`passage row ${y} contains disallowed characters: ${JSON.stringify(row)}`);
    }
  }
  return errors;
}

/** 타일이 아예 없는 빈 칸은 모델이 `*`/`X`를 넣어도 강제로 ` `(공백)으로 정리한다. */
function normalizePassageWithEmptyCells(kit: SectionStructureKitDef, rawGrid: readonly string[]): string[] {
  const out: string[] = [];
  for (let y = 0; y < kit.height; y++) {
    const row = kit.rows[y];
    const pred = rawGrid[y] ?? "";
    let line = "";
    for (let x = 0; x < kit.width; x++) {
      const hasTile = [row?.upperTiles?.[x], row?.tiles?.[x]]
        .some((id) => typeof id === "number" && id >= 0);
      if (!hasTile) { line += " "; continue; }
      const ch = pred[x];
      line += ch === "*" || ch === "O" ? "*" : ch === "X" || ch === "#" || ch === "D" ? "X" : ".";
    }
    out.push(line);
  }
  return out;
}

function normalizeParts(kit: SectionStructureKitDef, rawParts: readonly any[]): StructureKitPart[] {
  const out: StructureKitPart[] = [];
  let seq = 0;
  for (const raw of rawParts ?? []) {
    if (!raw || typeof raw !== "object" || !VALID_PART_KINDS.has(String(raw.kind))) continue;
    const dx = Number(raw.dx ?? raw.x);
    const dy = Number(raw.dy ?? raw.y);
    const w = raw.w === undefined ? 1 : Number(raw.w);
    const h = raw.h === undefined ? 1 : Number(raw.h);
    if (!Number.isInteger(dx) || !Number.isInteger(dy) || !Number.isInteger(w) || !Number.isInteger(h) || w < 1 || h < 1) continue;
    if (dx < 0 || dy < 0 || dx + w > kit.width || dy + h > kit.height) continue;
    seq += 1;
    const approachRaw = raw.approach;
    const approach = approachRaw && Number.isInteger(approachRaw.dx ?? approachRaw.x) && Number.isInteger(approachRaw.dy ?? approachRaw.y)
      ? { dx: Number(approachRaw.dx ?? approachRaw.x), dy: Number(approachRaw.dy ?? approachRaw.y) }
      : undefined;
    const facing = VALID_DIRS.has(String(raw.facing)) ? (String(raw.facing) as Dir) : undefined;
    out.push({
      id: typeof raw.id === "string" && raw.id.trim() ? raw.id.trim() : `${raw.kind}_${seq}`,
      kind: raw.kind as StructureKitPartKind,
      dx,
      dy,
      w,
      h,
      ...(approach ? { approach } : {}),
      ...(facing ? { facing } : {}),
      ...(typeof raw.note === "string" && raw.note.trim() ? { note: raw.note.trim() } : {}),
    });
  }
  return out;
}

const baseProject = createBlankProject() as Project;
const ts = readTileset(baseProject.tilesets, tilesetId);
if (!ts) {
  console.error(`Unknown tileset: ${tilesetId}`);
  process.exit(2);
}

const kitsAll = (ts.structureKits ?? []).filter((k): k is SectionStructureKitDef => k.kind === "section");
const kitFilter = opt("kit")?.split(",").map((s) => s.trim()).filter(Boolean);
const limit = Math.max(1, Number(opt("limit") ?? 10));
const concurrency = Math.max(1, Number(opt("concurrency") ?? 4));
const model = opt("model") ?? "gemini-4-hydrogen";
const effort = (opt("effort") ?? "medium") as "low" | "medium" | "high";

const BLD_RE = /(?:^|[-_ ])(?:bld|house|shop|inn|tavern|store|cafe|bakery|smithy|church|temple|shrine|mansion|cabin|hut|barn|station|clinic|school|conv|apt|office|hotel|bank|dojo|manor|villa|palace|hall|barrack|fort|kura|machiya|sento|giwa|thatch)|(?:살림집|민가|오두막|초가|기와집|대장간|방앗간|여관|주점|객잔|도장|상점|가게|편의점|카페|빵집|약국|병원|학교|교회|성당|신전|사당|저택|관아|성문|대문|별관|본당|창고|이층집|통나무집|빌딩|아파트|호텔|극장|식당)/iu;
const EXCL_BLD_RE = /나무|은행나무|가로수|소품|진열|더미|지붕|담장|울타리|바닥|기초|조각|간판|창문|벽|prop|tree|roof|wall|fence|floor|foundation|part|sign|window|lamp|bench|chair|table|cabinet|rack|stand|pile|stone|rock|pagoda/iu;
const TREE_RE = /tree|oak|pine|willow|sakura|ginkgo|zelkova|나무|벚나무|은행나무|느티나무|소나무/iu;

let selected: SectionStructureKitDef[];
if (kitFilter?.length) {
  const want = new Set(kitFilter);
  selected = kitsAll.filter((k) => want.has(k.id));
} else if (flag("missing-doors")) {
  selected = kitsAll
    .filter((k) => k.width >= 3 && k.height >= 3 && !(k.parts ?? []).some((p) => p.kind === "entrance"))
    .filter((k) => BLD_RE.test(`${k.id} ${k.name ?? ""}`) && !EXCL_BLD_RE.test(`${k.id} ${k.name ?? ""}`))
    .slice(0, limit);
} else if (flag("trees")) {
  selected = kitsAll
    .filter((k) => (k.width > 1 || k.height > 1) && TREE_RE.test(`${k.id} ${k.name ?? ""}`))
    .filter((k) => !kitPassageGrid(ts, k).some((line) => line.includes("*")))
    .slice(0, limit);
} else {
  selected = kitsAll.filter((k) => k.width > 1 || k.height > 1).slice(0, limit);
}

if (selected.length === 0) {
  console.log(`No matching kits in ${tilesetId}.`);
  process.exit(0);
}

if (flag("dry-inspect")) {
  const inspected = selected.map((kit) => ({
    tilesetId,
    kitId: kit.id,
    name: kit.name ?? kit.id,
    size: { w: kit.width, h: kit.height },
    currentPassage: kitPassageGrid(ts, kit),
    currentParts: kit.parts ?? [],
  }));
  console.log(JSON.stringify({ schema: KIT_SEMANTICS_SCHEMA, legend: KIT_PASSAGE_LEGEND, items: inspected }, null, 2));
  process.exit(0);
}

const outDir = resolve(opt("out") ?? `/tmp/oprn-object-semantics-${tilesetId}`);
mkdirSync(outDir, { recursive: true });

const floorTile = Math.max(
  0,
  ts.passability.findIndex((ps, i) => ps && ps.up && ps.down && ps.left && ps.right && (ts.tileMeta?.[i]?.role === "terrain" || ts.tileMeta?.[i]?.role === "floor")),
  ts.passability.findIndex((ps, i) => ps && ps.up && ps.down && ps.left && ps.right && ts.tileMeta?.[i]?.role !== "empty" && ts.tileMeta?.[i]?.role !== "wall"),
);

async function mapOne(kit: SectionStructureKitDef) {
  const proj = structuredClone(baseProject);
  const mapId = proj.startMapId;
  const map = proj.maps[mapId]!;
  map.tilesetId = tilesetId!;
  map.width = Math.max(16, kit.width + 4);
  map.height = Math.max(16, kit.height + 4);
  map.lowerTiles = new Array(map.width * map.height).fill(floorTile);
  map.lowerOverlayTiles = new Array(map.width * map.height).fill(-1);
  map.upperTiles = new Array(map.width * map.height).fill(-1);
  map.upperOverlayTiles = new Array(map.width * map.height).fill(-1);
  map.events = [];
  const ox = 2, oy = 2;
  for (let dy = 0; dy < kit.height; dy++) {
    const row = kit.rows[dy];
    if (!row) continue;
    for (let dx = 0; dx < kit.width; dx++) {
      const idx = (oy + dy) * map.width + (ox + dx);
      if (typeof row.tiles?.[dx] === "number" && row.tiles[dx] >= 0) map.lowerTiles[idx] = row.tiles[dx];
      if (typeof row.upperTiles?.[dx] === "number" && row.upperTiles[dx] >= 0) map.upperTiles[idx] = row.upperTiles[dx];
    }
  }

  const tileSize = kit.tileSize ?? ts!.tileSize ?? 16;
  const raw1x = renderMapPng({ ...proj, startMapId: "" } as Project, map, 1).png;
  const { png: gridPng, buf: gridBuf, pad, cellPx } = makeGriddedPng(raw1x, ox, oy, kit.width, kit.height, tileSize);

  const prompt = [
    `Annotate a ${tileSize}px-tile 3/4 top-down RPG pixel-art object using OpenRPGMaker's canonical ObjectSpecV1 passage grid and StructureKitPart schema.`,
    `Kit: "${kit.name ?? kit.id}" (${kit.id}) | Size: ${kit.width} cols (dx=0..${kit.width - 1}) x ${kit.height} rows (dy=0..${kit.height - 1}).`,
    `Image has ${tileSize}px tile grid lines with column indices along top and row indices along left.`,
    ``,
    `passage[dy] (exact length ${kit.width}, ${kit.height} rows) uses ONLY these 4 characters:`,
    `  "." = walkable floor / flat ground`,
    `  "*" = OVERHEAD walk-behind (rendered ABOVE player — tree canopy/leaves, roof eaves/chimney tips)`,
    `  "X" = SOLID/BLOCKED (tree trunk base, building walls, solid furniture body, entrance door tile)`,
    `  " " = empty background (no object pixels)`,
    ``,
    `parts[] lists key semantic spots (empty array for plain trees/rocks):`,
    `  kind "entrance": bottom row of front door(s) {id, kind:"entrance", dx, dy, w, h:1, approach:{dx,dy}, note}`,
    `  kind "interact": front interactive cell(s) (counter front, anvil, forge, vending, sign) {id, kind:"interact", dx, dy, w, h, approach:{dx,dy}, note}`,
    `  kind "keeper": behind-counter NPC cell {id, kind:"keeper", dx, dy, w:1, h:1, facing:"down", note}`,
    `  kind "seat" | "board" | "sign" | "anchor"`,
    ``,
    `Return ONLY raw JSON (no markdown fences):`,
    `{"objectType":"building|tree|counter|furniture|prop|vehicle|other","passage":["..."],"parts":[...],"note":"short Korean summary"}`,
  ].join("\n");

  const t0 = Date.now();
  const reply = await agyAdapter.complete(prompt, {
    model,
    effort,
    images: [{ mimeType: "image/png", data: gridBuf.toString("base64") }],
  });
  const ms = Date.now() - t0;
  const match = reply.match(/\{[\s\S]*\}/u);
  const parsed = JSON.parse(match ? match[0] : reply);
  const currentPassage = kitPassageGrid(ts!, kit);
  const passageErrors = validateRawPassageGrid(kit, parsed.passage);
  const passage = passageErrors.length === 0 ? normalizePassageWithEmptyCells(kit, parsed.passage as string[]) : currentPassage;
  const parts = normalizeParts(kit, Array.isArray(parsed.parts) ? parsed.parts : []);
  const validationErrors = [...passageErrors, ...validateKitParts(kit, parts)];
  const overlayFile = `${kit.id.replace(/[^a-zA-Z0-9._-]/gu, "_")}-overlay.png`;
  const overlayBuf = renderOverlay(gridPng, pad, cellPx, passage, parts);
  writeFileSync(resolve(outDir, overlayFile), overlayBuf);

  return {
    tilesetId,
    kitId: kit.id,
    name: kit.name ?? kit.id,
    size: { w: kit.width, h: kit.height },
    objectType: String(parsed.objectType ?? "other"),
    currentPassage,
    proposedPassage: passage,
    currentParts: kit.parts ?? [],
    proposedParts: parts,
    validationErrors,
    note: String(parsed.note ?? ""),
    ms,
    overlayFile,
    overlayDataUrl: `data:image/png;base64,${overlayBuf.toString("base64")}`,
  };
}

const items: any[] = [];
for (let i = 0; i < selected.length; i += concurrency) {
  const batch = selected.slice(i, i + concurrency);
  console.log(`[map-object-semantics] batch ${Math.floor(i / concurrency) + 1}: ${batch.map((k) => k.id).join(", ")}`);
  items.push(...(await Promise.all(batch.map(mapOne))));
}

const manifest = {
  schema: KIT_SEMANTICS_SCHEMA,
  generatedAt: new Date().toISOString(),
  model: `${model} (${effort})`,
  tilesetId,
  legend: KIT_PASSAGE_LEGEND,
  partKinds: ["entrance", "interact", "keeper", "seat", "board", "sign", "anchor", "window"],
  items: items.map(({ overlayDataUrl: _img, ...rest }) => rest),
};
writeFileSync(resolve(outDir, "manifest.json"), JSON.stringify(manifest, null, 2));

const esc = (s: string) => s.replace(/[&<>"]/gu, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", "\"": "&quot;" }[c]!));
const reviewHtml = `<!doctype html><html lang="ko"><head><meta charset="utf-8"><title>Object Semantics — ${esc(tilesetId)}</title>
<style>body{margin:20px;background:#12151c;color:#e6eaf2;font:13px/1.45 system-ui,sans-serif}h1{margin:0 0 8px}.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:14px}.card{background:#1a1f2b;border:1px solid #2b3244;border-radius:10px;overflow:hidden}.img{background:#0f1218;padding:10px;display:flex;justify-content:center;align-items:center;min-height:200px}.img img{max-width:100%;max-height:280px;image-rendering:pixelated}.meta{padding:10px 12px}pre{background:#0f1218;padding:6px 8px;border-radius:6px;font-size:11px;overflow:auto;margin:6px 0 0}</style>
</head><body><h1>${esc(tilesetId)} — ${items.length} kits (${esc(model)} ${effort})</h1>
<p>파랑=입구(entrance) · 초록=뒤로 통과(★) · 빨강=막힘(×) · 노랑=상호작용(interact) · 보라=점원(keeper)</p>
<div class="grid">${items.map((it) => `<div class="card"><div class="img"><img src="${it.overlayDataUrl}" alt="${esc(it.kitId)}"/></div><div class="meta"><strong>${esc(it.name)}</strong> <code>${esc(it.kitId)}</code> (${it.size.w}×${it.size.h} · ${(it.ms / 1000).toFixed(1)}s)<br/><small>${esc(it.note)}</small><pre>${esc(it.proposedPassage.join("\n"))}\nparts: ${esc(JSON.stringify(it.proposedParts))}</pre></div></div>`).join("")}</div>
</body></html>`;
writeFileSync(resolve(outDir, "review.html"), reviewHtml);
console.log(`[map-object-semantics] Wrote ${items.length} items → ${resolve(outDir, "manifest.json")} + review.html`);
