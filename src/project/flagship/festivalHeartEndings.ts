/**
 * 『D-7: 축제의 밤에 고백할게!』 (`festival-heart`) 전용 6종 멀티컷 에디토리얼 애니메틱 엔딩 + 포스트 크레딧 쿠키 컷.
 *
 * 오프닝(`festivalHeartOpening.ts`)과 동일한 1280×720 네이티브 HD · `letterbox: 0` · `upscale: "smooth"` 언어로,
 * 6종 엔딩마다 고유한 3~4컷 멀티샷(결말 CG 여운 → 추억 몽타주 → 무언의 호흡 컷 → `airy-serif` 금선 엔딩 타이틀 카드)과
 * 크레딧 직후 쿠키 컷(`afterCredits`)을 조립한다.
 */
import { FH_CG_IDS } from "@/assets/festivalHeartAssets";
import type { CinematicScene, CinematicSequence } from "@/project/cinematicSettings";
import {
  validateOpeningAnimatic,
  type AnimaticCamera,
  type AnimaticKey,
  type AnimaticLayer,
  type OpeningAnimatic,
} from "@/project/openingAnimatic";
import type { EndingDef } from "@/project/types";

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

function makeShot(id: string, durationMs: number, composition: OpeningAnimatic): CinematicScene {
  validateOpeningAnimatic(composition, durationMs);
  return { id, kind: "animatic", narration: "", durationMs, composition };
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
  readonly captionTag?: { readonly text: string; readonly x: number; readonly y: number; readonly align: "left" | "right" };
}): AnimaticLayer[] {
  const fontSize = opts.fontSize ?? 31;
  const appearAt = opts.appearAtMs ?? 380;
  const fadeOutStart = Math.max(appearAt + 900, opts.durationMs - 560);
  const columnGap = Math.round(fontSize * 1.68);
  const letterSpacing = Math.round(fontSize * 0.18);
  const maxChars = Math.max(1, ...opts.lines.map((ln) => Array.from(ln).length));
  const boxW = Math.round(fontSize + (opts.lines.length - 1) * columnGap + fontSize * 0.85);
  const boxH = Math.round(maxChars * (fontSize + letterSpacing) + fontSize);
  const x = opts.align === "right"
    ? Math.max(24, Math.min(W - boxW - 24, Math.round(opts.anchorX * W - boxW)))
    : Math.max(24, Math.min(W - boxW - 24, Math.round(opts.anchorX * W)));
  // 우상단 스킵 버튼(`Esc · 탭 건너뛰기`)과 겹치지 않게 우측 정렬 세로쓰기는 y >= 152px(21%) 아래에서 시작한다.
  const minY = opts.align === "right" ? Math.round(H * 0.21) : 24;
  const y = Math.max(minY, Math.min(H - boxH - 24, Math.round(opts.anchorY * H)));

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
          { atMs: appearAt + 420, value: 0.74, ease: "ease-out" },
          { atMs: fadeOutStart, value: 0.74 },
          { atMs: opts.durationMs, value: 0, ease: "ease-in" },
        ],
      },
    },
    {
      id: `${opts.idPrefix}_text`,
      kind: "text",
      role: "credit",
      text: opts.lines.join("\n"),
      color: "#fffbf0",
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
        weight: 600,
        align: opts.align,
        writingMode: "vertical",
        reveal: "glyph-fade",
        glyphStepMs: 60,
        glyphFadeMs: 280,
        glyphDriftPx: 5,
        columnGap,
        letterSpacing,
        haloColor: "#0a0d18",
        ...(opts.useWash
          ? {
            backdrop: "wash" as const,
            backdropColor: "#090c18",
            backdropOpacity: 0.56,
            backdropFeather: 0.85,
            backdropPadding: 1.32,
          }
          : {}),
      },
    },
  ];

  if (opts.captionTag) {
    const tw = 380;
    const tx = opts.captionTag.align === "right"
      ? Math.max(24, Math.min(W - tw - 24, Math.round(opts.captionTag.x * W - tw)))
      : Math.max(24, Math.min(W - tw - 24, Math.round(opts.captionTag.x * W)));
    const ty = Math.max(24, Math.min(H - 44, Math.round(opts.captionTag.y * H)));
    layers.push({
      id: `${opts.idPrefix}_tag`,
      kind: "text",
      role: "credit",
      text: opts.captionTag.text,
      color: "#f2e2bf",
      x: tx,
      y: ty,
      width: tw,
      height: 34,
      space: "screen",
      opacity: 0,
      keys: {
        opacity: [
          { atMs: 0, value: 0 },
          { atMs: appearAt + 280, value: 0 },
          { atMs: appearAt + 780, value: 0.92, ease: "ease-out" },
          { atMs: fadeOutStart, value: 0.92 },
          { atMs: opts.durationMs, value: 0, ease: "ease-in" },
        ],
      },
      typography: {
        font: "serif",
        fontSize: 16,
        weight: 600,
        align: opts.captionTag.align,
        letterSpacing: 3,
        haloColor: "#080b14",
        backdrop: "wash",
        backdropColor: "#070a14",
        backdropOpacity: 0.52,
        backdropFeather: 0.8,
        backdropPadding: 1.25,
      },
    });
  }
  return layers;
}

/** 오프닝 5컷과 호응하는 `airy-serif` 금선·마름모 엔딩 타이틀 피날레 컷. */
function makeEndingTitleShot(opts: {
  readonly id: string;
  readonly resourceId: string;
  readonly badge: string;
  readonly title: string;
  readonly subtitle: string;
  readonly durationMs?: number;
  readonly from: FocusPoint;
  readonly to: FocusPoint;
  readonly sparkColor?: string;
}): CinematicScene {
  const dur = opts.durationMs ?? 4200;
  const fadeKeys = (peak: number): AnimaticKey[] => [
    { atMs: 0, value: 0 },
    { atMs: 360, value: 0 },
    { atMs: 920, value: peak, ease: "ease-out" },
    { atMs: dur - 620, value: peak },
    { atMs: dur, value: 0, ease: "ease-in" },
  ];
  return makeShot(opts.id, dur, {
    width: W,
    height: H,
    background: "#070a14",
    letterbox: 0,
    upscale: "smooth",
    vignette: { strength: 0.22, color: "#050712" },
    transition: { kind: "fade", durationMs: 650 },
    camera: focusedCamera(opts.from, opts.to, dur),
    layers: [
      bgLayer(opts.resourceId),
      {
        id: `${opts.id}_sparks`,
        kind: "particles",
        role: "effect",
        color: opts.sparkColor ?? "#ffe4a8",
        x: 120,
        y: 20,
        width: 1040,
        height: 460,
        opacity: 0.56,
        blend: "lighter",
        particles: { preset: "sparks", count: 30, seed: 507, speed: 26, size: 2.2 },
      },
      {
        id: `${opts.id}_badge`,
        kind: "text",
        role: "credit",
        text: opts.badge,
        color: "#ebd3a2",
        x: 240,
        y: 66,
        width: 800,
        height: 30,
        space: "screen",
        opacity: 0,
        keys: { opacity: fadeKeys(0.92) },
        typography: {
          font: "serif",
          fontSize: 15,
          weight: 600,
          align: "center",
          letterSpacing: 6,
          haloColor: "#0a0d1a",
          backdrop: "wash",
          backdropColor: "#070a16",
          backdropOpacity: 0.6,
          backdropFeather: 0.82,
          backdropPadding: 1.4,
        },
      },
      {
        id: `${opts.id}_rule_l`,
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
        keys: { opacity: fadeKeys(0.85) },
      },
      {
        id: `${opts.id}_diamond`,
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
        keys: { opacity: fadeKeys(0.95) },
      },
      {
        id: `${opts.id}_rule_r`,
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
        keys: { opacity: fadeKeys(0.85) },
      },
      {
        id: `${opts.id}_title`,
        kind: "text",
        role: "credit",
        text: opts.title,
        color: "#fffbf0",
        x: 160,
        y: 120,
        width: 960,
        height: 76,
        space: "screen",
        opacity: 0,
        keys: { opacity: fadeKeys(1) },
        typography: {
          font: "serif",
          fontSize: 46,
          weight: 700,
          align: "center",
          reveal: "glyph-fade",
          glyphStepMs: 48,
          glyphFadeMs: 280,
          glyphDriftPx: 6,
          letterSpacing: 4,
          haloColor: "#060812",
          backdrop: "wash",
          backdropColor: "#070a16",
          backdropOpacity: 0.66,
          backdropFeather: 0.85,
          backdropPadding: 1.45,
        },
      },
      {
        id: `${opts.id}_sub`,
        kind: "text",
        role: "credit",
        text: opts.subtitle,
        color: "#f6ecd8",
        x: 200,
        y: 202,
        width: 880,
        height: 36,
        space: "screen",
        opacity: 0,
        keys: { opacity: fadeKeys(0.94) },
        typography: {
          font: "serif",
          fontSize: 20,
          weight: 500,
          align: "center",
          letterSpacing: 2.5,
          haloColor: "#060812",
          backdrop: "wash",
          backdropColor: "#070a16",
          backdropOpacity: 0.62,
          backdropFeather: 0.82,
          backdropPadding: 1.35,
        },
      },
    ],
  });
}

/** 크레딧 직후 1컷 포스트 크레딧 쿠키 시퀀스. */
function makeStingerSequence(opts: {
  readonly id: string;
  readonly resourceId: string;
  readonly lines: readonly string[];
  readonly anchorX: number;
  readonly anchorY: number;
  readonly align: "left" | "right";
  readonly from: FocusPoint;
  readonly to: FocusPoint;
  readonly tag: string;
  readonly sparkColor?: string;
}): CinematicSequence {
  const dur = 4000;
  return {
    enabled: true,
    skippable: true,
    scenes: [
      makeShot(opts.id, dur, {
        width: W,
        height: H,
        background: "#060913",
        letterbox: 0,
        upscale: "smooth",
        vignette: { strength: 0.24, color: "#05070e" },
        transition: { kind: "fade", durationMs: 700 },
        camera: focusedCamera(opts.from, opts.to, dur),
        layers: [
          bgLayer(opts.resourceId),
          {
            id: `${opts.id}_dust`,
            kind: "particles",
            role: "effect",
            color: opts.sparkColor ?? "#ffe4a8",
            x: 80,
            y: 40,
            width: 1120,
            height: 620,
            opacity: 0.48,
            blend: "lighter",
            particles: { preset: "dust", count: 24, seed: 811, speed: 18, size: 2.0 },
          },
          ...verticalEditorialLayers({
            idPrefix: `${opts.id}_ed`,
            lines: opts.lines,
            anchorX: opts.anchorX,
            anchorY: opts.anchorY,
            align: opts.align,
            durationMs: dur,
            appearAtMs: 420,
            fontSize: 32,
            useWash: true,
            captionTag: { text: opts.tag, x: opts.align === "right" ? 0.94 : 0.06, y: 0.88, align: opts.align },
          }),
          {
            id: `${opts.id}_curtain`,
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
                { atMs: dur - 650, value: 0 },
                { atMs: dur, value: 1, ease: "ease-in" },
              ],
            },
          },
        ],
      }),
    ],
  };
}

function buildYunaEnding(): { sequence: CinematicSequence; afterCredits: CinematicSequence } {
  const s1Dur = 3800;
  const s2Dur = 3400;
  const s3Dur = 3000;
  const scenes: CinematicScene[] = [
    // 1. 한유나 옥상 스파클러 여운 + 좌측 열린 불꽃 하늘 세로 명조
    makeShot("fh_ed_yuna_01", s1Dur, {
      width: W,
      height: H,
      background: "#090d1a",
      letterbox: 0,
      upscale: "smooth",
      vignette: { strength: 0.14, color: "#080a16" },
      transition: { kind: "fade", durationMs: 650 },
      camera: focusedCamera({ x: 0.58, y: 0.42, zoom: 1.22 }, { x: 0.50, y: 0.49, zoom: 1.05 }, s1Dur),
      layers: [
        bgLayer(FH_CG_IDS.yuna),
        {
          id: "yuna_ed_glow",
          kind: "glow",
          role: "effect",
          color: "#ffe49e",
          x: 325,
          y: 195,
          width: 240,
          height: 240,
          opacity: 0.38,
          blend: "lighter",
          glow: { inner: 0.18, pulse: { hz: 5.2, amount: 0.48, pattern: "flicker", seed: 31 } },
        },
        {
          id: "yuna_ed_sparks",
          kind: "particles",
          role: "effect",
          color: "#ffdf96",
          x: 220,
          y: 120,
          width: 440,
          height: 380,
          opacity: 0.68,
          blend: "lighter",
          particles: { preset: "sparks", count: 30, seed: 301, speed: 42, size: 2.2 },
        },
        ...verticalEditorialLayers({
          idPrefix: "yuna_ed_s1",
          lines: ["작년의 후회가", "올가을 가장 빛나는", "기억이 되었어"],
          anchorX: 0.08,
          anchorY: 0.13,
          align: "left",
          durationMs: s1Dur,
          appearAtMs: 360,
          fontSize: 30,
          useWash: true,
          captionTag: { text: "한유나 · 한빛고 옥상", x: 0.06, y: 0.88, align: "left" },
        }),
      ],
    }),
    // 2. 함께 달려 준 다섯의 부실 밤샘 준비 몽타주 (전용 CG)
    makeShot("fh_ed_yuna_02", s2Dur, {
      width: W,
      height: H,
      background: "#080c18",
      letterbox: 0,
      upscale: "smooth",
      vignette: { strength: 0.16, color: "#070914" },
      transition: { kind: "fade", durationMs: 600 },
      camera: focusedCamera({ x: 0.44, y: 0.48, zoom: 1.14 }, { x: 0.56, y: 0.46, zoom: 1.04 }, s2Dur),
      layers: [
        bgLayer(FH_CG_IDS.clubLateSnacks),
        {
          id: "yuna_ed_s2_sparks",
          kind: "particles",
          role: "effect",
          color: "#ffe4b2",
          x: 160,
          y: 30,
          width: 960,
          height: 420,
          opacity: 0.42,
          blend: "lighter",
          particles: { preset: "dust", count: 22, seed: 302, speed: 20, size: 2.0 },
        },
        ...verticalEditorialLayers({
          idPrefix: "yuna_ed_s2",
          lines: ["서툰 일주일을", "함께 달려 준 밤"],
          anchorX: 0.92,
          anchorY: 0.21,
          align: "right",
          durationMs: s2Dur,
          appearAtMs: 340,
          fontSize: 31,
          useWash: true,
        }),
      ],
    }),
    // 3. 무언(沈黙)의 호흡 컷 — 글자 없이 다음 가을 약속 투샷(전용 CG)만 남기는 3초 정적
    makeShot("fh_ed_yuna_03_breath", s3Dur, {
      width: W,
      height: H,
      background: "#080b16",
      letterbox: 0,
      upscale: "smooth",
      vignette: { strength: 0.12, color: "#060812" },
      transition: { kind: "fade", durationMs: 650 },
      camera: focusedCamera({ x: 0.52, y: 0.46, zoom: 1.09 }, { x: 0.50, y: 0.50, zoom: 1.01 }, s3Dur),
      layers: [
        bgLayer(FH_CG_IDS.yunaEndingPromise),
        {
          id: "yuna_ed_s3_glow",
          kind: "glow",
          role: "effect",
          color: "#ffd99c",
          x: 60,
          y: 20,
          width: 560,
          height: 360,
          opacity: 0.26,
          blend: "screen",
          glow: { inner: 0.2, pulse: { hz: 0.65, amount: 0.4, pattern: "pulse", seed: 33 } },
        },
        {
          id: "yuna_ed_s3_sparks",
          kind: "particles",
          role: "effect",
          color: "#ffe3a8",
          x: 100,
          y: 20,
          width: 1080,
          height: 520,
          opacity: 0.58,
          blend: "lighter",
          particles: { preset: "sparks", count: 32, seed: 303, speed: 24, size: 2.3 },
        },
      ],
    }),
    // 4. `airy-serif` 금선·마름모 엔딩 타이틀 피날레
    makeEndingTitleShot({
      id: "fh_ed_yuna_04_title",
      resourceId: FH_CG_IDS.ddayFireworksLaunch,
      badge: "TRUE ENDING 1/6  ·  YUNA",
      title: "노을빛 약속",
      subtitle: "딸기 샌드위치 두 개와 옥상 불꽃놀이, 그리고 두 사람의 가을",
      from: { x: 0.48, y: 0.46, zoom: 1.12 },
      to: { x: 0.52, y: 0.50, zoom: 1.02 },
    }),
  ];

  const afterCredits = makeStingerSequence({
    id: "fh_ed_yuna_stinger",
    resourceId: FH_CG_IDS.yunaEndingPromise,
    lines: ["다음 가을에도,", "이 옥상에서 기다릴게"],
    anchorX: 0.08,
    anchorY: 0.16,
    align: "left",
    from: { x: 0.54, y: 0.45, zoom: 1.15 },
    to: { x: 0.50, y: 0.48, zoom: 1.03 },
    tag: "EPILOGUE  ·  한유나",
  });

  return { sequence: { enabled: true, skippable: true, scenes }, afterCredits };
}

function buildDohyunEnding(): { sequence: CinematicSequence; afterCredits: CinematicSequence } {
  const s1Dur = 3800;
  const s2Dur = 3200;
  const s3Dur = 3000;
  const scenes: CinematicScene[] = [
    makeShot("fh_ed_dohyun_01", s1Dur, {
      width: W,
      height: H,
      background: "#080d1a",
      letterbox: 0,
      upscale: "smooth",
      vignette: { strength: 0.15, color: "#060914" },
      transition: { kind: "fade", durationMs: 650 },
      camera: focusedCamera({ x: 0.52, y: 0.42, zoom: 1.20 }, { x: 0.49, y: 0.49, zoom: 1.04 }, s1Dur),
      layers: [
        bgLayer(FH_CG_IDS.dohyun),
        {
          id: "dohyun_ed_glow",
          kind: "glow",
          role: "effect",
          color: "#a8d4ff",
          x: 420,
          y: 0,
          width: 440,
          height: 460,
          opacity: 0.28,
          blend: "screen",
          glow: { inner: 0.22, pulse: { hz: 0.9, amount: 0.35, pattern: "pulse", seed: 41 } },
        },
        {
          id: "dohyun_ed_dust",
          kind: "particles",
          role: "effect",
          color: "#d4e8ff",
          x: 160,
          y: 40,
          width: 960,
          height: 580,
          opacity: 0.54,
          blend: "lighter",
          particles: { preset: "dust", count: 28, seed: 401, speed: 22, size: 2.1 },
        },
        ...verticalEditorialLayers({
          idPrefix: "dohyun_ed_s1",
          lines: ["멈출 뻔했던 선율이", "네 박자 위에서", "다시 울렸어"],
          anchorX: 0.08,
          anchorY: 0.14,
          align: "left",
          durationMs: s1Dur,
          appearAtMs: 360,
          fontSize: 30,
          useWash: true,
          captionTag: { text: "서도현 · 강변 앙코르 무대", x: 0.06, y: 0.88, align: "left" },
        }),
      ],
    }),
    makeShot("fh_ed_dohyun_02", s2Dur, {
      width: W,
      height: H,
      background: "#080c18",
      letterbox: 0,
      upscale: "smooth",
      vignette: { strength: 0.16, color: "#070914" },
      transition: { kind: "fade", durationMs: 600 },
      camera: focusedCamera({ x: 0.56, y: 0.46, zoom: 1.14 }, { x: 0.46, y: 0.50, zoom: 1.03 }, s2Dur),
      layers: [
        bgLayer(FH_CG_IDS.dohyunD4Studio),
        ...verticalEditorialLayers({
          idPrefix: "dohyun_ed_s2",
          lines: ["유자차 향기처럼", "길게 번지는 밤"],
          anchorX: 0.92,
          anchorY: 0.21,
          align: "right",
          durationMs: s2Dur,
          appearAtMs: 340,
          fontSize: 31,
          useWash: true,
        }),
      ],
    }),
    makeShot("fh_ed_dohyun_03_breath", s3Dur, {
      width: W,
      height: H,
      background: "#080b16",
      letterbox: 0,
      upscale: "smooth",
      vignette: { strength: 0.12, color: "#060812" },
      transition: { kind: "fade", durationMs: 650 },
      camera: focusedCamera({ x: 0.50, y: 0.44, zoom: 1.10 }, { x: 0.50, y: 0.50, zoom: 1.01 }, s3Dur),
      layers: [
        bgLayer(FH_CG_IDS.dohyunEndingWalk),
        {
          id: "dohyun_ed_s3_sparks",
          kind: "particles",
          role: "effect",
          color: "#ffe4b5",
          x: 120,
          y: 30,
          width: 1040,
          height: 460,
          opacity: 0.55,
          blend: "lighter",
          particles: { preset: "sparks", count: 28, seed: 403, speed: 24, size: 2.2 },
        },
      ],
    }),
    makeEndingTitleShot({
      id: "fh_ed_dohyun_04_title",
      resourceId: FH_CG_IDS.ddayFireworksLaunch,
      badge: "TRUE ENDING 2/6  ·  DOHYUN",
      title: "끝나지 않을 앙코르",
      subtitle: "멈출 뻔했던 기타 선율이 강변 불꽃과 함께 다시 울려 퍼졌다",
      from: { x: 0.52, y: 0.46, zoom: 1.12 },
      to: { x: 0.48, y: 0.50, zoom: 1.02 },
      sparkColor: "#d6ecff",
    }),
  ];

  const afterCredits = makeStingerSequence({
    id: "fh_ed_dohyun_stinger",
    resourceId: FH_CG_IDS.dohyunEndingWalk,
    lines: ["다음 곡의 첫 소절은,", "네 이름에서 시작할게"],
    anchorX: 0.08,
    anchorY: 0.16,
    align: "left",
    from: { x: 0.52, y: 0.44, zoom: 1.16 },
    to: { x: 0.50, y: 0.48, zoom: 1.04 },
    tag: "EPILOGUE  ·  서도현",
    sparkColor: "#d6ecff",
  });

  return { sequence: { enabled: true, skippable: true, scenes }, afterCredits };
}

function buildSoraEnding(): { sequence: CinematicSequence; afterCredits: CinematicSequence } {
  const s1Dur = 3800;
  const s2Dur = 3200;
  const s3Dur = 3000;
  const scenes: CinematicScene[] = [
    makeShot("fh_ed_sora_01", s1Dur, {
      width: W,
      height: H,
      background: "#090c18",
      letterbox: 0,
      upscale: "smooth",
      vignette: { strength: 0.15, color: "#070914" },
      transition: { kind: "fade", durationMs: 650 },
      camera: focusedCamera({ x: 0.42, y: 0.45, zoom: 1.20 }, { x: 0.50, y: 0.49, zoom: 1.04 }, s1Dur),
      layers: [
        bgLayer(FH_CG_IDS.sora),
        {
          id: "sora_ed_glow",
          kind: "glow",
          role: "effect",
          color: "#ffcf8a",
          x: 780,
          y: 120,
          width: 340,
          height: 340,
          opacity: 0.30,
          blend: "screen",
          glow: { inner: 0.2, pulse: { hz: 0.8, amount: 0.38, pattern: "pulse", seed: 51 } },
        },
        ...verticalEditorialLayers({
          idPrefix: "sora_ed_s1",
          lines: ["닫혀 있던 스케치북에", "다시 색이 번지기", "시작했어"],
          anchorX: 0.92,
          anchorY: 0.14,
          align: "right",
          durationMs: s1Dur,
          appearAtMs: 360,
          fontSize: 30,
          useWash: true,
          captionTag: { text: "채소라 · 초롱불 강변 벤치", x: 0.94, y: 0.88, align: "right" },
        }),
      ],
    }),
    makeShot("fh_ed_sora_02", s2Dur, {
      width: W,
      height: H,
      background: "#080c18",
      letterbox: 0,
      upscale: "smooth",
      vignette: { strength: 0.16, color: "#070914" },
      transition: { kind: "fade", durationMs: 600 },
      camera: focusedCamera({ x: 0.46, y: 0.48, zoom: 1.13 }, { x: 0.54, y: 0.47, zoom: 1.03 }, s2Dur),
      layers: [
        bgLayer(FH_CG_IDS.soraDdayBooth),
        ...verticalEditorialLayers({
          idPrefix: "sora_ed_s2",
          lines: ["저녁 마트 불빛에서", "강변의 불꽃까지"],
          anchorX: 0.08,
          anchorY: 0.15,
          align: "left",
          durationMs: s2Dur,
          appearAtMs: 340,
          fontSize: 31,
          useWash: true,
        }),
      ],
    }),
    makeShot("fh_ed_sora_03_breath", s3Dur, {
      width: W,
      height: H,
      background: "#080b16",
      letterbox: 0,
      upscale: "smooth",
      vignette: { strength: 0.12, color: "#060812" },
      transition: { kind: "fade", durationMs: 650 },
      camera: focusedCamera({ x: 0.48, y: 0.47, zoom: 1.09 }, { x: 0.50, y: 0.50, zoom: 1.01 }, s3Dur),
      layers: [
        bgLayer(FH_CG_IDS.soraEndingPage),
        {
          id: "sora_ed_s3_sparks",
          kind: "particles",
          role: "effect",
          color: "#ffe4b2",
          x: 100,
          y: 30,
          width: 1080,
          height: 500,
          opacity: 0.52,
          blend: "lighter",
          particles: { preset: "sparks", count: 26, seed: 503, speed: 22, size: 2.1 },
        },
      ],
    }),
    makeEndingTitleShot({
      id: "fh_ed_sora_04_title",
      resourceId: FH_CG_IDS.ddayBoothsOpen,
      badge: "TRUE ENDING 3/6  ·  SORA",
      title: "스케치북의 첫 페이지",
      subtitle: "저녁 마트 불빛 아래서 시작된 인연이 불꽃빛 수채화로 번졌다",
      from: { x: 0.48, y: 0.46, zoom: 1.12 },
      to: { x: 0.52, y: 0.50, zoom: 1.02 },
    }),
  ];

  const afterCredits = makeStingerSequence({
    id: "fh_ed_sora_stinger",
    resourceId: FH_CG_IDS.soraEndingPage,
    lines: ["다음 페이지엔,", "우리 둘을 그려 둘게"],
    anchorX: 0.92,
    anchorY: 0.21,
    align: "right",
    from: { x: 0.44, y: 0.45, zoom: 1.15 },
    to: { x: 0.49, y: 0.48, zoom: 1.04 },
    tag: "EPILOGUE  ·  채소라",
  });

  return { sequence: { enabled: true, skippable: true, scenes }, afterCredits };
}

function buildFriendshipEnding(): { sequence: CinematicSequence; afterCredits: CinematicSequence } {
  const s1Dur = 3600;
  const s2Dur = 3000;
  const scenes: CinematicScene[] = [
    makeShot("fh_ed_group_01", s1Dur, {
      width: W,
      height: H,
      background: "#080c18",
      letterbox: 0,
      upscale: "smooth",
      vignette: { strength: 0.14, color: "#060914" },
      transition: { kind: "fade", durationMs: 650 },
      camera: focusedCamera({ x: 0.46, y: 0.48, zoom: 1.18 }, { x: 0.52, y: 0.48, zoom: 1.03 }, s1Dur),
      layers: [
        bgLayer(FH_CG_IDS.endingFriendsJump),
        {
          id: "group_ed_sparks",
          kind: "particles",
          role: "effect",
          color: "#ffe4a8",
          x: 100,
          y: 20,
          width: 1080,
          height: 460,
          opacity: 0.62,
          blend: "lighter",
          particles: { preset: "sparks", count: 34, seed: 601, speed: 30, size: 2.3 },
        },
        ...verticalEditorialLayers({
          idPrefix: "group_ed_s1",
          lines: ["다섯이 함께 올려다본", "한빛 강변의 가을 밤"],
          anchorX: 0.08,
          anchorY: 0.14,
          align: "left",
          durationMs: s1Dur,
          appearAtMs: 360,
          fontSize: 31,
          useWash: true,
          captionTag: { text: "한빛고 축제 기획부 전원", x: 0.06, y: 0.88, align: "left" },
        }),
      ],
    }),
    makeShot("fh_ed_group_02_breath", s2Dur, {
      width: W,
      height: H,
      background: "#080b16",
      letterbox: 0,
      upscale: "smooth",
      vignette: { strength: 0.12, color: "#060812" },
      transition: { kind: "fade", durationMs: 600 },
      camera: focusedCamera({ x: 0.50, y: 0.45, zoom: 1.10 }, { x: 0.50, y: 0.50, zoom: 1.01 }, s2Dur),
      layers: [
        bgLayer(FH_CG_IDS.clubLateSnacks),
        {
          id: "group_ed_s2_sparks",
          kind: "particles",
          role: "effect",
          color: "#ffdca8",
          x: 100,
          y: 20,
          width: 1080,
          height: 480,
          opacity: 0.56,
          blend: "lighter",
          particles: { preset: "sparks", count: 28, seed: 602, speed: 24, size: 2.2 },
        },
      ],
    }),
    makeEndingTitleShot({
      id: "fh_ed_group_03_title",
      resourceId: FH_CG_IDS.ddayFireworksLaunch,
      badge: "GROUP ENDING 4/6  ·  FRIENDSHIP",
      title: "우리 모두의 불꽃",
      subtitle: "함께 땀 흘린 일주일이 평생 잊지 못할 추억으로 남았다",
      from: { x: 0.48, y: 0.46, zoom: 1.12 },
      to: { x: 0.52, y: 0.50, zoom: 1.02 },
    }),
  ];

  const afterCredits = makeStingerSequence({
    id: "fh_ed_group_stinger",
    resourceId: FH_CG_IDS.endingFriendsAfter,
    lines: ["내년 가을에도,", "다섯이서 다시 모이자"],
    anchorX: 0.92,
    anchorY: 0.21,
    align: "right",
    from: { x: 0.50, y: 0.46, zoom: 1.12 },
    to: { x: 0.50, y: 0.50, zoom: 1.02 },
    tag: "EPILOGUE  ·  축제 기획부",
  });

  return { sequence: { enabled: true, skippable: true, scenes }, afterCredits };
}

function buildQuietEnding(opts: {
  readonly idPrefix: string;
  readonly mainResourceId: string;
  readonly breathResourceId: string;
  readonly badge: string;
  readonly title: string;
  readonly subtitle: string;
  readonly lyricLines: readonly string[];
  readonly stingerLines?: readonly string[];
  readonly stingerTag?: string;
}): { sequence: CinematicSequence; afterCredits?: CinematicSequence } {
  const s1Dur = 3600;
  const s2Dur = 2800;
  const scenes: CinematicScene[] = [
    makeShot(`${opts.idPrefix}_01`, s1Dur, {
      width: W,
      height: H,
      background: "#070b15",
      letterbox: 0,
      upscale: "smooth",
      vignette: { strength: 0.2, color: "#050712" },
      transition: { kind: "fade", durationMs: 650 },
      camera: focusedCamera({ x: 0.46, y: 0.44, zoom: 1.16 }, { x: 0.54, y: 0.49, zoom: 1.04 }, s1Dur),
      layers: [
        bgLayer(opts.mainResourceId),
        {
          id: `${opts.idPrefix}_sparks`,
          kind: "particles",
          role: "effect",
          color: "#ffe4b0",
          x: 240,
          y: 30,
          width: 840,
          height: 440,
          opacity: 0.44,
          blend: "lighter",
          particles: { preset: "sparks", count: 20, seed: 701, speed: 22, size: 2.0 },
        },
        ...verticalEditorialLayers({
          idPrefix: `${opts.idPrefix}_s1`,
          lines: opts.lyricLines,
          anchorX: 0.09,
          anchorY: 0.15,
          align: "left",
          durationMs: s1Dur,
          appearAtMs: 380,
          fontSize: 31,
          useWash: true,
        }),
      ],
    }),
    makeShot(`${opts.idPrefix}_02_breath`, s2Dur, {
      width: W,
      height: H,
      background: "#070a14",
      letterbox: 0,
      upscale: "smooth",
      vignette: { strength: 0.18, color: "#050712" },
      transition: { kind: "fade", durationMs: 600 },
      camera: focusedCamera({ x: 0.52, y: 0.48, zoom: 1.08 }, { x: 0.50, y: 0.50, zoom: 1.01 }, s2Dur),
      layers: [bgLayer(opts.breathResourceId)],
    }),
    makeEndingTitleShot({
      id: `${opts.idPrefix}_03_title`,
      resourceId: opts.mainResourceId,
      badge: opts.badge,
      title: opts.title,
      subtitle: opts.subtitle,
      from: { x: 0.50, y: 0.46, zoom: 1.10 },
      to: { x: 0.50, y: 0.50, zoom: 1.02 },
    }),
  ];

  const afterCredits = opts.stingerLines
    ? makeStingerSequence({
      id: `${opts.idPrefix}_stinger`,
      resourceId: opts.breathResourceId,
      lines: opts.stingerLines,
      anchorX: 0.91,
      anchorY: 0.17,
      align: "right",
      from: { x: 0.50, y: 0.46, zoom: 1.10 },
      to: { x: 0.50, y: 0.50, zoom: 1.02 },
      tag: opts.stingerTag ?? "EPILOGUE  ·  한빛고",
    })
    : undefined;

  return { sequence: { enabled: true, skippable: true, scenes }, ...(afterCredits ? { afterCredits } : {}) };
}

/** `festival-heart`의 6종 엔딩 전체에 극장판급 멀티컷 에디토리얼 시퀀스 + 포스트 크레딧 쿠키를 연결한다. */
export function attachFestivalHeartEndingCinematics(endings: readonly EndingDef[]): void {
  const builders: Readonly<Record<string, () => { sequence: CinematicSequence; afterCredits?: CinematicSequence }>> = {
    fh_ending_yuna: buildYunaEnding,
    fh_ending_dohyun: buildDohyunEnding,
    fh_ending_sora: buildSoraEnding,
    fh_ending_friendship: buildFriendshipEnding,
    fh_ending_normal: () => buildQuietEnding({
      idPrefix: "fh_ed_normal",
      mainResourceId: FH_CG_IDS.endingNormalWalk,
      breathResourceId: FH_CG_IDS.plazaGinkgoWalk,
      badge: "NORMAL ENDING 5/6",
      title: "달콤한 시작",
      subtitle: "고백의 타이밍은 조금 아껴 두었다. 대신 더 가까워진 내일이 기다린다",
      lyricLines: ["아직 전하지 못한 말은", "내일의 하굣길에"],
      stingerLines: ["2학기는 아직,", "충분히 길어"],
      stingerTag: "EPILOGUE  ·  한빛고",
    }),
    fh_ending_solo: () => buildQuietEnding({
      idPrefix: "fh_ed_solo",
      mainResourceId: FH_CG_IDS.endingSoloRiver,
      breathResourceId: FH_CG_IDS.ddayFireworksLaunch,
      badge: "SOLO ENDING 6/6",
      title: "전학생의 첫 축제",
      subtitle: "낯설던 학교와 거리가 어느새 익숙한 풍경이 되었다",
      lyricLines: ["강물 위로 흩어지는", "첫 축제의 불꽃"],
    }),
  };

  for (const ending of endings) {
    const build = builders[ending.id];
    if (!build || !ending.presentation) continue;
    const { sequence, afterCredits } = build();
    ending.presentation = {
      ...ending.presentation,
      skipEpilogueCard: true,
      sequence: {
        ...sequence,
        ...(ending.presentation.musicResourceId ? { musicResourceId: ending.presentation.musicResourceId } : {}),
      },
      ...(afterCredits ? { afterCredits } : {}),
    };
  }
}
