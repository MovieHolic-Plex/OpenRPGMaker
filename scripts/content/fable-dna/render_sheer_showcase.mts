#!/usr/bin/env bun
/**
 * Real-engine multi-tier variable-height `sheer` showcase renderer.
 * Renders a clean, defect-free 1-tier / 2-tier / 3-tier sheer canyon scene with:
 *   - 0-tier sky chasm + 1-tier (48px) and 2-tier (96px) sheer cliffs
 *   - Separated west 1-tier plateau & east 2-tier mesa (zero colliding cliff-into-cliff vertical seam!)
 *   - Recessed 2-wide stone staircases (`stairs-1` carved 2 rows into tier-2, `stairs-2` carved 4 rows into tier-3 -> 0px overrun onto flat grass!)
 *   - Natural walk-in cliff cavern (`cave-upper` + `cave-lower`) stamped at ground level on the west cliff face
 *   - Rope suspension bridge + climbing ladder + waterfall with plunge splash
 *
 * Usage:
 *   bun scripts/content/fable-dna/render_sheer_showcase.mts <style> <devJsonPath|builtin> <outPng>
 */
import { mkdirSync, readFileSync, writeFileSync } from "node:fs";
import { dirname } from "node:path";
import { PNG } from "pngjs";
import { effectiveHeights, renderRelief, type ReliefGroundSampler } from "../../../src/project/relief/render";
import { reliefRenderOptions } from "../../../src/project/relief/screen";
import { setSheerArt, sheerArt, sheerArtFromJson } from "../../../src/project/relief/sheerArt";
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
const isBeodeulSteppe = styleArg.includes("beodeul-steppe");
const isBeodeulCoast = styleArg.includes("beodeul-coast");
const isBeodeulMosswood = styleArg.includes("beodeul-mosswood");
const isBeodeulTerra = styleArg.includes("beodeul-terra");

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
      const base = h < 20 ? [58, 51, 63] : h > 236 ? [84, 75, 89] : [70, 62, 75];
      out[offset] = base[0]!; out[offset + 1] = base[1]!; out[offset + 2] = base[2]!; out[offset + 3] = 255;
      return true;
    }
    if (isHebra) {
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
      const base = h < 18 ? [92, 134, 146] : h > 238 ? [136, 178, 188] : [112, 156, 168];
      out[offset] = base[0]!; out[offset + 1] = base[1]!; out[offset + 2] = base[2]!; out[offset + 3] = 255;
      return true;
    }
    if (isFaron) {
      const base = h < 20 ? [34, 96, 56] : h > 236 ? [68, 146, 72] : [48, 122, 66];
      out[offset] = base[0]!; out[offset + 1] = base[1]!; out[offset + 2] = base[2]!; out[offset + 3] = 255;
      return true;
    }
    if (isAkkala) {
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
      const base = h < 20 ? [38, 66, 80] : h > 236 ? [68, 108, 122] : [52, 86, 100];
      out[offset] = base[0]!; out[offset + 1] = base[1]!; out[offset + 2] = base[2]!; out[offset + 3] = 255;
      return true;
    }
    if (isBeodeulSteppe) {
      const base = h < 22 ? [150, 144, 76] : h > 234 ? [160, 153, 82] : [155, 149, 79];
      out[offset] = base[0]!; out[offset + 1] = base[1]!; out[offset + 2] = base[2]!; out[offset + 3] = 255;
      return true;
    }
    if (isBeodeulCoast) {
      const wave = Math.sin(wy * 0.22 + Math.sin(wx * 0.07) * 1.3);
      const base = wave > 0.38 ? [207, 192, 146] : wave < -0.38 ? [195, 180, 135] : [201, 185, 140];
      const delta = h < 14 ? -3 : h > 242 ? 3 : 0;
      out[offset] = base[0]! + delta; out[offset + 1] = base[1]! + delta; out[offset + 2] = base[2]! + delta; out[offset + 3] = 255;
      return true;
    }
    if (isBeodeulMosswood) {
      const base = h < 24 ? [50, 100, 69] : h > 232 ? [61, 115, 74] : [55, 107, 71];
      out[offset] = base[0]!; out[offset + 1] = base[1]!; out[offset + 2] = base[2]!; out[offset + 3] = 255;
      return true;
    }
    if (isBeodeulTerra) {
      const base = h < 22 ? [146, 86, 51] : h > 234 ? [159, 98, 57] : [152, 92, 54];
      out[offset] = base[0]!; out[offset + 1] = base[1]!; out[offset + 2] = base[2]!; out[offset + 3] = 255;
      return true;
    }
    const base = h < 18 ? [63, 104, 41] : h > 238 ? [97, 140, 59] : [75, 130, 50];
    out[offset] = base[0]!; out[offset + 1] = base[1]!; out[offset + 2] = base[2]!; out[offset + 3] = 255;
    return true;
  },
};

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
setRect(2, 10, 29, 20, 1);
// Carve deep chasm gorge between west & east lower peninsulas for suspension bridge!
setRect(14, 16, 17, 20, 0);
for (let x = 14; x <= 17; x++) {
  levels[18 * W + x] = 1;
  ramps[18 * W + x] = 9;
}

// West mid-level plateau (tier 2 = 48px sheer face over tier 1): x=2..14, y=5..13
// Separated cleanly from the east peak mesa by a 2-tile canyon pass (x=15..16 at tier 1) so cliffs NEVER collide sideways!
setRect(2, 5, 14, 13, 2);

// East monumental peak mesa (tier 3 = 96px sheer face over tier 1): x=17..29, y=3..12
setRect(17, 3, 29, 12, 3);

// Recessed 1-tier stone staircase (`stairs-1` 32x80): carved into the southernmost 2 rows (y=12..13) of west tier-2 plateau -> 0px lawn overrun!
for (const y of [12, 13]) {
  for (const x of [7, 8]) {
    levels[y * W + x] = 1;
    ramps[y * W + x] = 5;
  }
}

// Recessed 2-tier monumental stone staircase (`stairs-2` 32x160): carved into the southernmost 4 rows (y=9..12) of east tier-3 mesa -> 0px lawn overrun!
for (const y of [9, 10, 11, 12]) {
  for (const x of [22, 23]) {
    levels[y * W + x] = 1;
    ramps[y * W + x] = 5;
  }
}

// Climbing ladder (code 10) on west cliff face (x=4, y=14)
ramps[14 * W + 4] = 10;

const relief: ReliefData = {
  width: W,
  height: H,
  levels,
  ramps,
  style: styleArg,
  falls: [
    // Dramatic 2-tier tall waterfall pouring off tier 3 east mesa (x=26..27, y=12 -> y=13)!
    { x: 26, y: 12, w: 2 },
  ],
};

const r = renderRelief(effectiveHeights(gridFromRelief(relief)), reliefRenderOptions(relief, ground));

// Composite the biome's natural walk-in cliff cavern (`caveUpper` 32x32 + `caveLower` 32x48) flush at the base of the east tier-3 cliff (x=19..20, y=12)!
// Blits ONLY the organic dark cavern void (`in_opening`) + 1px dark craggy shadow rim directly into the continuous `face-96` boulder field so surrounding boulders & cracks continue right up to the cave mouth with ZERO pasted stone strip or vertical seam!
const art = sheerArt(styleArg);
if (art.caveUpper && art.caveLower) {
  const caveX0 = 19 * 16;
  // East tier-3 cliff (y=12, hi=9, lo=3): faceTop = 13*16 + r.pad - 9*16, faceBase = faceTop + 96
  const faceTop = 13 * 16 + r.pad - 9 * 16;
  const faceBase = faceTop + 96;
  const lowerY0 = faceBase - art.caveLower.h; // faceBase - 48
  const upperY0 = lowerY0 - art.caveUpper.h;  // faceBase - 80 (= faceTop + 16, safely below the 16px top grass rim!)
  const [darkR, darkG, darkB] = art.rock[1] ?? art.rock[0]!;
  const [midR, midG, midB] = art.rock[2] ?? art.rock[1] ?? art.rock[0]!;
  const blitCave = (patch: { w: number; h: number; rgba: Uint8ClampedArray }, ox: number, oy: number, globalYOffset: number, skipTopRows = 0) => {
    for (let py = skipTopRows; py < patch.h; py++) {
      const sy = oy + py;
      if (sy < 0 || sy >= r.SH) continue;
      const gy = globalYOffset + py; // 0..79 across combined 32x80 cave
      const bulgeL = 1.45 * Math.sin(gy * 0.21 + 0.4) + 0.85 * Math.cos(gy * 0.39 + 1.4);
      const bulgeR = 1.45 * Math.sin(gy * 0.19 + 2.5) + 0.85 * Math.cos(gy * 0.36 + 0.5);
      const mouthL = 9.7 + Math.max(-2.0, Math.min(2.2, bulgeL));
      const mouthR = 22.1 + Math.max(-2.2, Math.min(2.0, bulgeR));
      for (let px = 0; px < patch.w; px++) {
        const xc = (px - 15.8) / 7.8;
        const archCeil = Math.abs(xc) < 1.18
          ? 15.2 + 11.8 * (1.0 - Math.sqrt(Math.max(0.0, 1.0 - Math.min(1.0, xc * xc)))) + 1.0 * Math.sin(px * 0.61 + 0.7)
          : 29.5;
        const inMouth = (gy >= archCeil) && (px >= mouthL) && (px <= mouthR);
        const nearRim = !inMouth
          && (gy >= archCeil - 1.35)
          && (px >= mouthL - 1.15)
          && (px <= mouthR + 1.15);
        if (!inMouth && !nearRim) continue;
        const sx = ox + px;
        if (sx < 0 || sx >= r.PW) continue;
        const si = (py * patch.w + px) * 4;
        if (patch.rgba[si + 3]! === 0) continue;
        const di = (sy * r.PW + sx) * 4;
        if (inMouth) {
          r.rgba[di] = patch.rgba[si]!;
          r.rgba[di + 1] = patch.rgba[si + 1]!;
          r.rgba[di + 2] = patch.rgba[si + 2]!;
          r.rgba[di + 3] = 255;
        } else {
          // 1px shaded rock chamfer on the existing face-96 boulder right at the cave opening edge (never replaces outer boulders!)
          const dstLuma = 0.299 * r.rgba[di]! + 0.587 * r.rgba[di + 1]! + 0.114 * r.rgba[di + 2]!;
          if (dstLuma > 34) {
            const useDark = (px > 16 || gy < archCeil);
            r.rgba[di] = useDark ? darkR : midR;
            r.rgba[di + 1] = useDark ? darkG : midG;
            r.rgba[di + 2] = useDark ? darkB : midB;
          }
        }
      }
    }
  };
  blitCave(art.caveUpper, caveX0, upperY0, 0, 12);
  blitCave(art.caveLower, caveX0, lowerY0, 32, 0);
}

const scale = 2;
const image = new PNG({ width: r.PW * scale, height: r.SH * scale });
for (let y = 0; y < r.SH; y++) {
  const t = y / Math.max(1, r.SH - 1);
  const bgR = isGerudo ? Math.round(234 - 38 * t) : isEldin ? Math.round(78 + 44 * t) : isHebra ? Math.round(168 + 38 * t) : isZora ? Math.round(126 + 44 * t) : isFaron ? Math.round(92 + 34 * t) : isAkkala ? Math.round(212 - 22 * t) : isSky ? Math.round(142 + 64 * t) : isDepths ? Math.round(18 + 18 * t) : Math.round(138 + 42 * t);
  const bgG = isGerudo ? Math.round(190 - 44 * t) : isEldin ? Math.round(46 + 24 * t) : isHebra ? Math.round(196 + 32 * t) : isZora ? Math.round(186 + 34 * t) : isFaron ? Math.round(142 + 40 * t) : isAkkala ? Math.round(176 - 24 * t) : isSky ? Math.round(196 + 40 * t) : isDepths ? Math.round(16 + 22 * t) : Math.round(176 + 34 * t);
  const bgB = isGerudo ? Math.round(156 - 26 * t) : isEldin ? Math.round(54 + 14 * t) : isHebra ? Math.round(224 + 22 * t) : isZora ? Math.round(204 + 28 * t) : isFaron ? Math.round(148 + 32 * t) : isAkkala ? Math.round(164 - 16 * t) : isSky ? Math.round(238 + 14 * t) : isDepths ? Math.round(34 + 34 * t) : Math.round(198 + 26 * t);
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
