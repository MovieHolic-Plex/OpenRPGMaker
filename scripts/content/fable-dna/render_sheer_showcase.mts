#!/usr/bin/env npx tsx
/**
 * Real-engine multi-tier variable-height `sheer` showcase renderer.
 * Renders a dramatic 1-tier / 2-tier / 3-tier sheer canyon scene with:
 *   - 0-tier sky chasm + 1-tier (48px), 2-tier (96px), and 3-tier (144px) sheer cliffs
 *   - Rounded peninsula lobes + 45° corners
 *   - Carved 2-wide staircases (1-tier & 2-tier) + rope suspension bridge + waterfall
 *
 * Usage:
 *   npx tsx scripts/content/fable-dna/render_sheer_showcase.mts <style> <devJsonPath|builtin> <outPng>
 */
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname } from "node:path";
import { PNG } from "pngjs";
import { effectiveHeights, renderRelief, type ReliefGroundSampler } from "../../../src/project/relief/render";
import { reliefRenderOptions } from "../../../src/project/relief/screen";
import { setSheerArt, sheerArtFromJson } from "../../../src/project/relief/sheerArt";
import { gridFromRelief, type ReliefData } from "../../../src/project/relief/types";

const [, , styleArg = "sheer", jsonArg = "builtin", outPng = "/tmp/sheer-showcase.png"] = process.argv;

if (jsonArg !== "builtin") {
  const raw = JSON.parse(readFileSync(jsonArg, "utf-8"));
  const art = sheerArtFromJson(raw);
  if (!art) throw new Error(`Invalid sheerArt JSON: ${jsonArg}`);
  setSheerArt(art, styleArg);
}

const isGerudo = styleArg.includes("gerudo");
const isEldin = styleArg.includes("eldin");
const isHebra = styleArg.includes("hebra");
const isZora = styleArg.includes("zora");
const isFaron = styleArg.includes("faron");
const isAkkala = styleArg.includes("akkala");
const isSky = styleArg.includes("sky");
const isDepths = styleArg.includes("depths");

// Calm sunlit ground sampler matching each biome's top rim palette
const ground: ReliefGroundSampler = {
  sample(wx: number, wy: number, out: Uint8ClampedArray, offset: number): boolean {
    const h = (Math.imul((wx * 73856093) ^ (wy * 19349663), 0x27d4eb2d) >>> 24) & 255;
    if (isGerudo) {
      const wave = Math.sin(wy * 0.28 + Math.sin(wx * 0.09) * 1.4);
      const base = wave > 0.35 ? [222, 184, 126] : wave < -0.35 ? [204, 162, 108] : [214, 174, 118];
      const delta = h < 14 ? -9 : h > 242 ? 9 : 0;
      out[offset] = Math.max(0, Math.min(255, base[0]! + delta));
      out[offset + 1] = Math.max(0, Math.min(255, base[1]! + delta));
      out[offset + 2] = Math.max(0, Math.min(255, base[2]! + delta));
      out[offset + 3] = 255;
      return true;
    }
    if (isEldin) {
      // Calm compacted dark volcanic ash & warm basalt dust
      const base = h < 20 ? [58, 51, 63] : h > 236 ? [84, 75, 89] : [70, 62, 75];
      out[offset] = base[0]!;
      out[offset + 1] = base[1]!;
      out[offset + 2] = base[2]!;
      out[offset + 3] = 255;
      return true;
    }
    if (isHebra) {
      // Sunlit pillowy alpine snowfield with subtle blue-lavender wind drifts
      const wave = Math.sin(wy * 0.22 + Math.cos(wx * 0.08) * 1.2);
      const base = wave > 0.35 ? [234, 243, 250] : wave < -0.35 ? [206, 224, 240] : [220, 235, 246];
      const delta = h < 12 ? -8 : h > 244 ? 6 : 0;
      out[offset] = Math.max(0, Math.min(255, base[0]! + delta));
      out[offset + 1] = Math.max(0, Math.min(255, base[1]! + delta));
      out[offset + 2] = Math.max(0, Math.min(255, base[2]! + delta));
      out[offset + 3] = 255;
      return true;
    }
    if (isZora) {
      // Luminous Zora silver-blue mist turf & wet mineral limestone
      const base = h < 18 ? [92, 134, 146] : h > 238 ? [136, 178, 188] : [112, 156, 168];
      out[offset] = base[0]!;
      out[offset + 1] = base[1]!;
      out[offset + 2] = base[2]!;
      out[offset + 3] = 255;
      return true;
    }
    if (isFaron) {
      // Deep lush Faron tropical emerald rainforest floor matching canopy lip
      const base = h < 20 ? [34, 96, 56] : h > 236 ? [68, 146, 72] : [48, 122, 66];
      out[offset] = base[0]!;
      out[offset + 1] = base[1]!;
      out[offset + 2] = base[2]!;
      out[offset + 3] = 255;
      return true;
    }
    if (isAkkala) {
      // Warm Akkala autumn golden-russet meadow turf with gentle maple breeze patches
      const wave = Math.sin(wx * 0.07 + wy * 0.11);
      const base = wave > 0.35 ? [216, 124, 52] : wave < -0.35 ? [174, 78, 42] : [196, 102, 46];
      const delta = h < 16 ? -10 : h > 240 ? 10 : 0;
      out[offset] = Math.max(0, Math.min(255, base[0]! + delta));
      out[offset + 1] = Math.max(0, Math.min(255, base[1]! + delta));
      out[offset + 2] = Math.max(0, Math.min(255, base[2]! + delta));
      out[offset + 3] = 255;
      return true;
    }
    if (isSky) {
      // Sunlit Great Sky Island golden-amber meadow grass
      const wave = Math.sin(wy * 0.18 + Math.sin(wx * 0.08) * 1.1);
      const base = wave > 0.35 ? [232, 194, 82] : wave < -0.35 ? [202, 156, 56] : [218, 176, 68];
      const delta = h < 16 ? -8 : h > 240 ? 8 : 0;
      out[offset] = Math.max(0, Math.min(255, base[0]! + delta));
      out[offset + 1] = Math.max(0, Math.min(255, base[1]! + delta));
      out[offset + 2] = Math.max(0, Math.min(255, base[2]! + delta));
      out[offset + 3] = 255;
      return true;
    }
    if (isDepths) {
      // Calm nocturnal Depths twilight-teal fungal floor
      const base = h < 20 ? [38, 66, 80] : h > 236 ? [68, 108, 122] : [52, 86, 100];
      out[offset] = base[0]!;
      out[offset + 1] = base[1]!;
      out[offset + 2] = base[2]!;
      out[offset + 3] = 255;
      return true;
    }
    // Calm highland meadow turf matching sheer grass lip (#4b8232 base)
    const base = h < 18 ? [63, 104, 41] : h > 238 ? [97, 140, 59] : [75, 130, 50];
    out[offset] = base[0]!;
    out[offset + 1] = base[1]!;
    out[offset + 2] = base[2]!;
    out[offset + 3] = 255;
    return true;
  },
};

// Build a 32x24 multi-tier sheer landscape demonstrating variable cliff heights (1, 2, 3 tiers!)
const W = 32;
const H = 24;
const levels = new Array<number>(W * H).fill(0);
const ramps = new Array<number>(W * H).fill(0);
const setRect = (x0: number, y0: number, x1: number, y1: number, lv: number) => {
  for (let y = y0; y <= y1; y++) {
    for (let x = x0; x <= x1; x++) {
      if (x >= 0 && y >= 0 && x < W && y < H) levels[y * W + x] = lv;
    }
  }
};

// Base valley plateau (tier 1 = 48px sheer drop into chasm at bottom!)
setRect(2, 11, 29, 20, 1);
// Carve deep chasm gorge between west & east lower peninsulas for suspension bridge!
setRect(14, 16, 17, 20, 0);
// Suspension bridge (code 9) spanning cleanly across the open chasm at y=18, x=14..17 at tier 1
for (let x = 14; x <= 17; x++) {
  levels[18 * W + x] = 1;
  ramps[18 * W + x] = 9;
}

// Mid-level terrace (tier 2 = 48px above tier 1, 96px above chasm) on west & center
setRect(3, 6, 17, 13, 2);
// High dramatic peak mesa (tier 3 = 96px sheer wall directly over tier 1 on the east!)
setRect(19, 3, 28, 11, 3);
// Connect tier 2 west to tier 3 peak via north ridge
setRect(13, 4, 19, 8, 2);

// 1-tier stone staircase (north uphill = code 5) climbing from tier 1 -> tier 2 at x=8..9, y=14..15
for (const y of [14, 15]) for (const x of [8, 9]) ramps[y * W + x] = 5;
// 2-tier long monumental staircase climbing tier 1 -> tier 3 at x=22..23, y=12..14
for (const y of [12, 13, 14]) for (const x of [22, 23]) ramps[y * W + x] = 5;
// Climbing ladder (code 10) on west cliff face x=5, y=14
ramps[14 * W + 5] = 10;

const relief: ReliefData = {
  width: W,
  height: H,
  levels,
  ramps,
  style: styleArg,
  falls: [
    // Dramatic 2-tier tall waterfall pouring off tier 3 east mesa into tier 1 basin!
    { x: 25, y: 11, w: 2 },
  ],
};

const r = renderRelief(effectiveHeights(gridFromRelief(relief)), reliefRenderOptions(relief, ground));

// Paint a warm sky/canyon atmosphere gradient behind transparent 0-tier chasm pixels!
const scale = 2;
const image = new PNG({ width: r.PW * scale, height: r.SH * scale });
for (let y = 0; y < r.SH; y++) {
  const t = y / Math.max(1, r.SH - 1);
  const bgR = isGerudo ? Math.round(234 - 38 * t) : isEldin ? Math.round(78 + 44 * t) : isHebra ? Math.round(168 + 38 * t) : isZora ? Math.round(126 + 44 * t) : isFaron ? Math.round(92 + 34 * t) : isAkkala ? Math.round(212 - 22 * t) : isSky ? Math.round(142 + 64 * t) : isDepths ? Math.round(18 + 18 * t) : Math.round(138 + 42 * t);
  const bgG = isGerudo ? Math.round(190 - 44 * t) : isEldin ? Math.round(46 + 24 * t) : isHebra ? Math.round(196 + 32 * t) : isZora ? Math.round(186 + 34 * t) : isFaron ? Math.round(142 + 40 * t) : isAkkala ? Math.round(176 - 24 * t) : isSky ? Math.round(196 + 40 * t) : isDepths ? Math.round(16 + 22 * t) : Math.round(176 + 34 * t);
  const bgB = isGerudo ? Math.round(156 - 26 * t) : isEldin ? Math.round(54 + 14 * t) : isHebra ? Math.round(224 + 22 * t) : isZora ? Math.round(204 + 28 * t) : isFaron ? Math.round(148 + 32 * t) : isAkkala ? Math.round(164 - 16 * t) : isSky ? Math.round(238 + 14 * t) : isDepths ? Math.round(34 + 34 * t) : Math.round(212 + 22 * t);
  for (let x = 0; x < r.PW; x++) {
    const idx = (y * r.PW + x) * 4;
    const a = r.rgba[idx + 3]!;
    const pxR = a > 0 ? r.rgba[idx]! : bgR;
    const pxG = a > 0 ? r.rgba[idx + 1]! : bgG;
    const pxB = a > 0 ? r.rgba[idx + 2]! : bgB;
    for (let dy = 0; dy < scale; dy++) {
      for (let dx = 0; dx < scale; dx++) {
        const o = ((y * scale + dy) * image.width + (x * scale + dx)) * 4;
        image.data[o] = pxR;
        image.data[o + 1] = pxG;
        image.data[o + 2] = pxB;
        image.data[o + 3] = 255;
      }
    }
  }
}

mkdirSync(dirname(outPng), { recursive: true });
writeFileSync(outPng, PNG.sync.write(image));
console.log(`Rendered ${styleArg} (${r.PW}x${r.SH} @${scale}x) -> ${outPng}`);
