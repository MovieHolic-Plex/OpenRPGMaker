/**
 * 『D-7: 축제의 밤에 고백할게!』 (`festival-heart`) 전용 5컷 에디토리얼 애니메틱 오프닝.
 *
 * 1280×720 네이티브 HD · `letterbox: 0` · `upscale: "smooth"` 기반의 담백한 서정·에디토리얼 OP:
 *  - 하단 검은 자막 막대 없이 각 일러스트의 열린 밤하늘 여백에 세로 명조 `glyph-fade` 타이포 배치
 *  - 피사체 시선 유도 카메라(`focusedCamera`, 0px 검은 테두리 보장) + 불꽃·스파클러·조명·초롱 발광 및 입자
 *  - 5컷 피날레는 `airy-serif` 금선·마름모 타이틀 카드 후 암전 커튼으로 교실 오토런에 깨끗이 인계
 */
import { FH_CG_IDS } from "@/assets/festivalHeartAssets";
import {
  validateOpeningAnimatic,
  type AnimaticCamera,
  type AnimaticKey,
  type AnimaticLayer,
  type OpeningAnimatic,
} from "@/project/openingAnimatic";
import type { Project } from "@/project/types";

const W = 1280;
const H = 720;

type FocusPoint = { readonly x: number; readonly y: number; readonly zoom: number };

function clampFocusAxisOffset(norm: number, zoom: number, span: number): number {
  const n = Math.max(0, Math.min(1, Number.isFinite(norm) ? norm : 0.5));
  const halfView = span / (2 * zoom);
  const pad = Math.min(2, Math.max(0, span / 2 - halfView));
  const minCenter = halfView + pad;
  const maxCenter = span - halfView - pad;
  const clampedCenter = minCenter <= maxCenter ? Math.max(minCenter, Math.min(maxCenter, n * span)) : span / 2;
  return Math.round((clampedCenter - span / 2) * 100) / 100;
}

function focusedCamera(from: FocusPoint, to: FocusPoint, durationMs: number): AnimaticCamera {
  const z0 = Math.max(1.01, Math.min(2.0, from.zoom));
  const z1 = Math.max(1.01, Math.min(2.0, to.zoom));
  const x0 = clampFocusAxisOffset(from.x, z0, W);
  const y0 = clampFocusAxisOffset(from.y, z0, H);
  const x1 = clampFocusAxisOffset(to.x, z1, W);
  const y1 = clampFocusAxisOffset(to.y, z1, H);
  return {
    x: x0,
    y: y0,
    zoom: z0,
    keys: {
      x: [{ atMs: 0, value: x0 }, { atMs: durationMs, value: x1, ease: "ease-in-out" }],
      y: [{ atMs: 0, value: y0 }, { atMs: durationMs, value: y1, ease: "ease-in-out" }],
      zoom: [{ atMs: 0, value: z0 }, { atMs: durationMs, value: z1, ease: "ease-in-out" }],
    },
  };
}

function bgLayer(resourceId: string): AnimaticLayer {
  return {
    id: "bg",
    kind: "image",
    role: "background",
    resourceId,
    sampling: "linear",
    x: 0,
    y: 0,
    width: W,
    height: H,
  };
}

function verticalEditorialLayers(opts: {
  readonly idPrefix: string;
  readonly lines: readonly string[];
  readonly anchorX: number;
  readonly anchorY: number;
  readonly align: "left" | "right";
  readonly durationMs: number;
  readonly appearAtMs?: number;
  readonly fontSize?: number;
  readonly useWash?: boolean;
  readonly creditTag?: { readonly text: string; readonly x: number; readonly y: number; readonly align: "left" | "right" };
}): AnimaticLayer[] {
  const fontSize = opts.fontSize ?? 32;
  const appearAt = opts.appearAtMs ?? 420;
  const fadeOutStart = Math.max(appearAt + 900, opts.durationMs - 560);
  const columnGap = Math.round(fontSize * 1.68);
  const letterSpacing = Math.round(fontSize * 0.18);
  const maxChars = Math.max(1, ...opts.lines.map((ln) => Array.from(ln).length));
  const boxW = Math.round(fontSize + (opts.lines.length - 1) * columnGap + fontSize * 0.85);
  const boxH = Math.round(maxChars * (fontSize + letterSpacing) + fontSize);
  const x = opts.align === "right"
    ? Math.max(24, Math.min(W - boxW - 24, Math.round(opts.anchorX * W - boxW)))
    : Math.max(24, Math.min(W - boxW - 24, Math.round(opts.anchorX * W)));
  const y = Math.max(24, Math.min(H - boxH - 24, Math.round(opts.anchorY * H)));

  const fadeKeys: AnimaticKey[] = [
    { atMs: 0, value: 0 },
    { atMs: appearAt, value: 1, ease: "step" },
    { atMs: fadeOutStart, value: 1 },
    { atMs: opts.durationMs, value: 0, ease: "ease-in" },
  ];

  const ruleX = opts.align === "right" ? x + boxW + 10 : x - 14;
  const ruleH = Math.min(boxH - 12, Math.round(fontSize * 3.8));
  const layers: AnimaticLayer[] = [
    {
      id: `${opts.idPrefix}_rule`,
      kind: "shape",
      role: "credit",
      shape: "rect",
      color: "#ebd3a2",
      x: ruleX,
      y: y + 8,
      width: 2,
      height: Math.max(24, ruleH),
      space: "screen",
      opacity: 0,
      keys: {
        opacity: [
          { atMs: 0, value: 0 },
          { atMs: appearAt, value: 0 },
          { atMs: appearAt + 420, value: 0.72, ease: "ease-out" },
          { atMs: fadeOutStart, value: 0.72 },
          { atMs: opts.durationMs, value: 0, ease: "ease-in" },
        ],
      },
    },
    {
      id: `${opts.idPrefix}_text`,
      kind: "text",
      role: "credit",
      text: opts.lines.join("\n"),
      color: "#f8f3e8",
      x,
      y,
      width: boxW,
      height: boxH,
      space: "screen",
      opacity: 0,
      keys: { opacity: fadeKeys },
      typography: {
        font: "serif",
        fontSize,
        weight: 500,
        align: opts.align,
        writingMode: "vertical",
        reveal: "glyph-fade",
        glyphStepMs: 115,
        glyphFadeMs: 280,
        glyphDriftPx: 7,
        letterSpacing,
        columnGap,
        haloColor: "#0e1120",
        ...(opts.useWash
          ? {
              backdrop: "wash",
              backdropColor: "#0b0e1a",
              backdropOpacity: 0.42,
              backdropFeather: 0.85,
              backdropPadding: 1.35,
            }
          : {}),
      },
    },
  ];

  if (opts.creditTag) {
    const tagW = 360;
    const tagX = opts.creditTag.align === "right" ? Math.round(opts.creditTag.x * W - tagW) : Math.round(opts.creditTag.x * W);
    const tagY = Math.round(opts.creditTag.y * H);
    const tagIn = appearAt + 520;
    layers.push({
      id: `${opts.idPrefix}_tag`,
      kind: "text",
      role: "credit",
      text: opts.creditTag.text,
      color: "#e6cfa0",
      x: Math.max(24, Math.min(W - tagW - 24, tagX)),
      y: Math.max(24, Math.min(H - 44, tagY)),
      width: tagW,
      height: 36,
      space: "screen",
      opacity: 0,
      keys: {
        opacity: [
          { atMs: 0, value: 0 },
          { atMs: tagIn, value: 0 },
          { atMs: Math.min(fadeOutStart - 100, tagIn + 420), value: 0.92, ease: "ease-out" },
          { atMs: fadeOutStart, value: 0.92 },
          { atMs: opts.durationMs, value: 0, ease: "ease-in" },
        ],
      },
      typography: {
        font: "serif",
        fontSize: 18,
        weight: 500,
        align: opts.creditTag.align,
        writingMode: "horizontal",
        letterSpacing: 3,
        haloColor: "#0a0d18",
        backdrop: "wash",
        backdropColor: "#0b0e1a",
        backdropOpacity: 0.34,
        backdropFeather: 0.85,
        backdropPadding: 1.15,
      },
    });
  }

  return layers;
}

function makeShot(
  id: string,
  durationMs: number,
  composition: OpeningAnimatic,
): { id: string; kind: "animatic"; narration: string; durationMs: number; composition: OpeningAnimatic } {
  validateOpeningAnimatic(composition, durationMs, `festival-heart:${id}`);
  return {
    id,
    kind: "animatic",
    narration: "",
    durationMs,
    composition,
  };
}

export function buildFestivalHeartOpening(project: Project, musicResourceId: string): void {
  // ── 1. 옥상 불꽃 야경: D-7 오프닝 도입 (좌측 열린 밤하늘 세로 명조 + 불꽃 발광·불티) ──
  const d1 = 4400;
  const shot1 = makeShot("fh_op_01_sky", d1, {
    width: W,
    height: H,
    background: "#090d1a",
    letterbox: 0,
    upscale: "smooth",
    vignette: { strength: 0.16, color: "#060812" },
    transition: { kind: "fade", durationMs: 600 },
    camera: focusedCamera({ x: 0.44, y: 0.56, zoom: 1.16 }, { x: 0.56, y: 0.40, zoom: 1.04 }, d1),
    layers: [
      bgLayer(FH_CG_IDS.title),
      {
        id: "fw_glow",
        kind: "glow",
        role: "effect",
        color: "#ffd699",
        x: 690,
        y: 35,
        width: 480,
        height: 360,
        opacity: 0.24,
        blend: "screen",
        glow: { inner: 0.2, pulse: { hz: 0.75, amount: 0.45, pattern: "pulse", seed: 11 } },
      },
      {
        id: "fw_sparks",
        kind: "particles",
        role: "effect",
        color: "#ffe3a8",
        x: 520,
        y: 40,
        width: 720,
        height: 460,
        opacity: 0.62,
        blend: "lighter",
        particles: { preset: "sparks", count: 34, seed: 101, speed: 34, size: 2.4 },
      },
      {
        id: "d7_eyebrow",
        kind: "text",
        role: "credit",
        text: "D  —  7",
        color: "#ebd3a2",
        x: 84,
        y: 66,
        width: 240,
        height: 34,
        space: "screen",
        opacity: 0,
        keys: {
          opacity: [
            { atMs: 0, value: 0 },
            { atMs: 260, value: 0 },
            { atMs: 760, value: 0.9, ease: "ease-out" },
            { atMs: d1 - 560, value: 0.9 },
            { atMs: d1, value: 0, ease: "ease-in" },
          ],
        },
        typography: { font: "serif", fontSize: 18, weight: 600, align: "left", letterSpacing: 6, haloColor: "#0a0d18" },
      },
      ...verticalEditorialLayers({
        idPrefix: "s1_ed",
        lines: ["가을 불꽃까지", "남은 시간, 일주일"],
        anchorX: 0.09,
        anchorY: 0.16,
        align: "left",
        durationMs: d1,
        appearAtMs: 420,
        fontSize: 33,
      }),
    ],
  });

  // ── 2. 한유나 · 옥상 스파클러 (스파클러 실시간 깜박임 + 우측 열린 여백 세로 명조) ──
  const d2 = 4000;
  const shot2 = makeShot("fh_op_02_yuna", d2, {
    width: W,
    height: H,
    background: "#090d1a",
    letterbox: 0,
    upscale: "smooth",
    vignette: { strength: 0.14, color: "#080a16" },
    transition: { kind: "fade", durationMs: 560 },
    camera: focusedCamera({ x: 0.56, y: 0.44, zoom: 1.20 }, { x: 0.49, y: 0.50, zoom: 1.04 }, d2),
    layers: [
      bgLayer(FH_CG_IDS.yuna),
      {
        id: "sparkler_glow",
        kind: "glow",
        role: "effect",
        color: "#ffe49e",
        x: 325,
        y: 195,
        width: 220,
        height: 220,
        opacity: 0.36,
        blend: "lighter",
        glow: { inner: 0.18, pulse: { hz: 5.5, amount: 0.52, pattern: "flicker", seed: 23 } },
      },
      {
        id: "sparkler_sparks",
        kind: "particles",
        role: "effect",
        color: "#ffdf96",
        x: 240,
        y: 140,
        width: 390,
        height: 360,
        opacity: 0.68,
        blend: "lighter",
        particles: { preset: "sparks", count: 28, seed: 202, speed: 46, size: 2.2 },
      },
      ...verticalEditorialLayers({
        idPrefix: "s2_ed",
        lines: ["올해 축제는", "절대 망치면 안 돼"],
        anchorX: 0.93,
        anchorY: 0.14,
        align: "right",
        durationMs: d2,
        appearAtMs: 360,
        fontSize: 31,
        useWash: true,
        creditTag: { text: "한유나 · 축제 기획부장", x: 0.94, y: 0.87, align: "right" },
      }),
    ],
  });

  // ── 3. 서도현 · 강변 야외 무대 (무대 스포트라이트 빔 + 먼지 부유 + 좌측 여백 세로 명조) ──
  const d3 = 4000;
  const shot3 = makeShot("fh_op_03_dohyun", d3, {
    width: W,
    height: H,
    background: "#080d1a",
    letterbox: 0,
    upscale: "smooth",
    vignette: { strength: 0.16, color: "#060a14" },
    transition: { kind: "fade", durationMs: 560 },
    camera: focusedCamera({ x: 0.54, y: 0.58, zoom: 1.18 }, { x: 0.50, y: 0.40, zoom: 1.04 }, d3),
    layers: [
      bgLayer(FH_CG_IDS.dohyun),
      {
        id: "stage_shaft_l",
        kind: "shaft",
        role: "effect",
        color: "#8ce2ff",
        x: 260,
        y: -20,
        width: 240,
        height: 620,
        rotation: -18,
        opacity: 0.16,
        blend: "screen",
        shaft: { spread: 0.72, softness: 0.65, pulse: { hz: 0.55, amount: 0.3, pattern: "pulse", seed: 31 } },
      },
      {
        id: "stage_dust",
        kind: "particles",
        role: "effect",
        color: "#ffe7b8",
        x: 100,
        y: 60,
        width: 1080,
        height: 600,
        opacity: 0.45,
        blend: "screen",
        particles: { preset: "dust", count: 36, seed: 303, speed: 18, size: 2.5 },
      },
      ...verticalEditorialLayers({
        idPrefix: "s3_ed",
        lines: ["이 무대가 끝나면", "마지막 앙코르"],
        anchorX: 0.08,
        anchorY: 0.18,
        align: "left",
        durationMs: d3,
        appearAtMs: 360,
        fontSize: 31,
        useWash: true,
        creditTag: { text: "서도현 · 밴드부 3학년", x: 0.06, y: 0.87, align: "left" },
      }),
    ],
  });

  // ── 4. 채소라 · 초롱불 강변 벤치 (스케치북→미소 패닝 + 따뜻한 초롱 발광 + 불꽃 플래시 전환) ──
  const d4 = 4000;
  const shot4 = makeShot("fh_op_04_sora", d4, {
    width: W,
    height: H,
    background: "#0a0d18",
    letterbox: 0,
    upscale: "smooth",
    vignette: { strength: 0.15, color: "#090a14" },
    transition: { kind: "flash", durationMs: 420, color: "#fff5e4" },
    camera: focusedCamera({ x: 0.60, y: 0.60, zoom: 1.22 }, { x: 0.48, y: 0.44, zoom: 1.04 }, d4),
    layers: [
      bgLayer(FH_CG_IDS.sora),
      {
        id: "lantern_glow",
        kind: "glow",
        role: "effect",
        color: "#ffbe82",
        x: 120,
        y: -30,
        width: 360,
        height: 260,
        opacity: 0.24,
        blend: "screen",
        glow: { inner: 0.22, pulse: { hz: 0.65, amount: 0.35, pattern: "pulse", seed: 41 } },
      },
      {
        id: "river_petals",
        kind: "particles",
        role: "effect",
        color: "#ffd9c4",
        x: 0,
        y: 0,
        width: W,
        height: H,
        opacity: 0.48,
        blend: "screen",
        particles: { preset: "petals", count: 22, seed: 404, speed: 24, size: 3.0 },
      },
      ...verticalEditorialLayers({
        idPrefix: "s4_ed",
        lines: ["말하지 못한 마음은", "스케치북 한 페이지에"],
        anchorX: 0.08,
        anchorY: 0.20,
        align: "left",
        durationMs: d4,
        appearAtMs: 360,
        fontSize: 30,
        useWash: true,
        creditTag: { text: "채소라 · 미술부", x: 0.06, y: 0.87, align: "left" },
      }),
    ],
  });

  // ── 5. 다섯 친구 & 불꽃 피날레: airy-serif 타이틀 카드 + 깨끗한 암전 커튼 인계 ──
  const d5 = 4800;
  const titleIn = 760;
  const titleHoldEnd = d5 - 900;
  const titleFadeKeys = (peak = 1): AnimaticKey[] => [
    { atMs: 0, value: 0 },
    { atMs: titleIn, value: 0 },
    { atMs: titleIn + 650, value: peak, ease: "ease-out" },
    { atMs: titleHoldEnd, value: peak },
    { atMs: d5 - 220, value: 0, ease: "ease-in" },
  ];

  const shot5 = makeShot("fh_op_05_promise", d5, {
    width: W,
    height: H,
    background: "#080b16",
    letterbox: 0,
    upscale: "smooth",
    vignette: { strength: 0.18, color: "#050710" },
    transition: { kind: "fade", durationMs: 520 },
    camera: focusedCamera({ x: 0.50, y: 0.58, zoom: 1.15 }, { x: 0.50, y: 0.45, zoom: 1.02 }, d5),
    layers: [
      bgLayer(FH_CG_IDS.group),
      {
        id: "finale_glow",
        kind: "glow",
        role: "effect",
        color: "#ffd9a8",
        x: 340,
        y: 10,
        width: 600,
        height: 400,
        opacity: 0.28,
        blend: "screen",
        glow: { inner: 0.22, pulse: { hz: 0.85, amount: 0.42, pattern: "pulse", seed: 51 } },
      },
      {
        id: "finale_sparks",
        kind: "particles",
        role: "effect",
        color: "#ffe6b0",
        x: 160,
        y: 20,
        width: 960,
        height: 520,
        opacity: 0.65,
        blend: "lighter",
        particles: { preset: "sparks", count: 44, seed: 505, speed: 32, size: 2.5 },
      },
      {
        id: "finale_en",
        kind: "text",
        role: "credit",
        text: "F E S T I V A L   H E A R T",
        color: "#ebd3a2",
        x: 240,
        y: 66,
        width: 800,
        height: 30,
        space: "screen",
        opacity: 0,
        keys: { opacity: titleFadeKeys(0.92) },
        typography: {
          font: "serif",
          fontSize: 16,
          weight: 600,
          align: "center",
          letterSpacing: 7,
          haloColor: "#0a0d1a",
          backdrop: "wash",
          backdropColor: "#070a16",
          backdropOpacity: 0.62,
          backdropFeather: 0.82,
          backdropPadding: 1.4,
        },
      },
      {
        id: "finale_rule_l",
        kind: "shape",
        role: "credit",
        shape: "rect",
        color: "#ebd3a2",
        x: 470,
        y: 104,
        width: 150,
        height: 2,
        space: "screen",
        opacity: 0,
        keys: { opacity: titleFadeKeys(0.85) },
      },
      {
        id: "finale_diamond",
        kind: "shape",
        role: "credit",
        shape: "diamond",
        color: "#f7e3b5",
        x: 635,
        y: 100,
        width: 10,
        height: 10,
        space: "screen",
        opacity: 0,
        keys: { opacity: titleFadeKeys(0.95) },
      },
      {
        id: "finale_rule_r",
        kind: "shape",
        role: "credit",
        shape: "rect",
        color: "#ebd3a2",
        x: 660,
        y: 104,
        width: 150,
        height: 2,
        space: "screen",
        opacity: 0,
        keys: { opacity: titleFadeKeys(0.85) },
      },
      {
        id: "finale_title",
        kind: "text",
        role: "credit",
        text: "D-7 : 축제의 밤에 고백할게!",
        color: "#fffbf0",
        x: 160,
        y: 120,
        width: 960,
        height: 76,
        space: "screen",
        opacity: 0,
        keys: { opacity: titleFadeKeys(1) },
        typography: {
          font: "serif",
          fontSize: 48,
          weight: 700,
          align: "center",
          reveal: "glyph-fade",
          glyphStepMs: 42,
          glyphFadeMs: 260,
          glyphDriftPx: 6,
          letterSpacing: 3,
          haloColor: "#060812",
          backdrop: "wash",
          backdropColor: "#070a16",
          backdropOpacity: 0.66,
          backdropFeather: 0.85,
          backdropPadding: 1.45,
        },
      },
      {
        id: "finale_sub",
        kind: "text",
        role: "credit",
        text: "일주일 뒤, 강변 하늘에 불꽃이 터지는 밤",
        color: "#f6ecd8",
        x: 240,
        y: 204,
        width: 800,
        height: 36,
        space: "screen",
        opacity: 0,
        keys: { opacity: titleFadeKeys(0.96) },
        typography: {
          font: "serif",
          fontSize: 21,
          weight: 500,
          align: "center",
          letterSpacing: 3,
          haloColor: "#060812",
          backdrop: "wash",
          backdropColor: "#070a16",
          backdropOpacity: 0.62,
          backdropFeather: 0.82,
          backdropPadding: 1.35,
        },
      },
      // 교실 진입 직전 깔끔한 암전 커튼(배경 맵과 겹치는 고스트 프레임 제거)
      {
        id: "finale_curtain",
        kind: "shape",
        role: "foreground",
        shape: "rect",
        color: "#05070e",
        x: 0,
        y: 0,
        width: W,
        height: H,
        space: "screen",
        opacity: 0,
        keys: {
          opacity: [
            { atMs: 0, value: 0 },
            { atMs: d5 - 700, value: 0 },
            { atMs: d5, value: 1, ease: "ease-in" },
          ],
        },
      },
    ],
  });

  project.system.opening = {
    enabled: true,
    skippable: false,
    musicResourceId,
    scenes: [shot1, shot2, shot3, shot4, shot5],
  };
}
