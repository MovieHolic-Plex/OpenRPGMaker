// 2D 명작 게임 오프닝 8대 확장 템플릿 빌더 (openingDirectorTools.ts 에서 사용)
// 7. tactical-map · 8. stained-glass · 9. crt-terminal · 10. long-march
// 11. shadow-puppet · 12. sketchbook · 13. popup-collage · 14. poem-drop
import type {
  AnimaticGround,
  AnimaticLayer,
  AnimaticPaper,
  AnimaticScanlines,
} from "@/project/openingAnimatic";
import type { Project } from "@/project/types";
import { hasOpeningImage } from "./cinematicTools";

const STAGE_W = 480;
const STAGE_H = 270;
const CX = STAGE_W / 2;
const CY = STAGE_H / 2;

export const EXTENDED_DIRECTOR_TEMPLATES = [
  "tactical-map",
  "stained-glass",
  "crt-terminal",
  "long-march",
  "shadow-puppet",
  "sketchbook",
  "popup-collage",
  "poem-drop",
] as const;
export type ExtendedDirectorTemplate = (typeof EXTENDED_DIRECTOR_TEMPLATES)[number];

export interface TacticalRouteInput {
  readonly points: readonly [number, number][];
  readonly color?: string;
  readonly label?: string;
}

export interface CreditLineInput {
  readonly role: string;
  readonly name: string;
}

export interface ExtendedTemplateShotInput {
  readonly template: ExtendedDirectorTemplate;
  readonly mood?: string;
  readonly resourceId?: string;
  readonly afterResourceId?: string;
  readonly foregroundResourceId?: string;
  readonly portraitResourceId?: string;
  readonly accentColor?: string;
  readonly title?: string;
  readonly subtitle?: string;
  readonly panels?: readonly {
    readonly resourceId?: string;
    readonly label?: string;
    readonly accentColor?: string;
    readonly tintColor?: string;
  }[];
  readonly routes?: readonly TacticalRouteInput[];
  readonly logLines?: readonly string[];
  readonly stampText?: string;
  readonly credits?: readonly CreditLineInput[];
  readonly poemLines?: readonly string[];
}

export interface ExtendedTemplateResult {
  readonly layers: AnimaticLayer[];
  readonly background: string;
  readonly defaultFx: readonly string[];
  readonly vignette?: number;
  readonly grain?: number;
  readonly paper?: AnimaticPaper;
  readonly scanlines?: AnimaticScanlines;
  readonly ground?: AnimaticGround;
  readonly suppressTitleOverlay?: boolean;
  readonly shakeAtMs?: number;
}

function hex(value: string | undefined, fallback: string): string {
  return value && /^#(?:[0-9a-f]{3}|[0-9a-f]{6})$/iu.test(value.trim()) ? value.trim() : fallback;
}

/** 7. 전술 세계지도 · 영토 확장 (Fire Emblem / Tactics Ogre) — 곡선 진군 화살표 + 충격파 링 + 흉상 카드 */
function buildTacticalMap(project: Project, input: ExtendedTemplateShotInput, durationMs: number): ExtendedTemplateResult {
  const layers: AnimaticLayer[] = [];
  const hasMapBg = !!(input.resourceId?.trim() && hasOpeningImage(project, input.resourceId.trim()));
  if (hasMapBg) {
    layers.push(
      {
        id: "tac-map-bg",
        kind: "image",
        role: "background",
        resourceId: input.resourceId!.trim(),
        anchorX: 0,
        anchorY: 0,
        x: 0,
        y: 0,
        width: STAGE_W,
        height: STAGE_H,
        sampling: "linear",
      },
      {
        id: "tac-sepia",
        kind: "shape",
        shape: "rect",
        role: "effect",
        space: "screen",
        anchorX: 0,
        anchorY: 0,
        x: 0,
        y: 0,
        width: STAGE_W,
        height: STAGE_H,
        color: "#6b4b28",
        blend: "multiply",
        opacity: 0.44,
      },
    );
  } else {
    layers.push(
      {
        id: "tac-continent-west",
        kind: "path",
        role: "background",
        space: "screen",
        anchorX: 0,
        anchorY: 0,
        x: 0,
        y: 0,
        width: STAGE_W,
        height: STAGE_H,
        color: "#c8a46e",
        path: {
          points: [[36, 178], [58, 92], [148, 72], [232, 118], [210, 198], [108, 214]],
          lineWidth: 2,
          closed: true,
          smooth: true,
          fillColor: "rgba(107, 79, 50, 0.72)",
        },
      },
      {
        id: "tac-continent-east",
        kind: "path",
        role: "background",
        space: "screen",
        anchorX: 0,
        anchorY: 0,
        x: 0,
        y: 0,
        width: STAGE_W,
        height: STAGE_H,
        color: "#e2b87b",
        path: {
          points: [[262, 68], [398, 54], [446, 128], [412, 206], [288, 196], [250, 134]],
          lineWidth: 2,
          closed: true,
          smooth: true,
          fillColor: "rgba(92, 66, 42, 0.72)",
        },
      },
    );
  }

  // 세력 확장 번짐 (우측 붉은 제국 영역)
  layers.push({
    id: "tac-territory-red",
    kind: "shape",
    shape: "ellipse",
    role: "effect",
    space: "screen",
    anchorX: 0.5,
    anchorY: 0.5,
    x: 342,
    y: 122,
    width: 196,
    height: 126,
    color: "#991b1b",
    blend: "multiply",
    opacity: 0,
    keys: {
      opacity: [
        { atMs: 0, value: 0 },
        { atMs: Math.round(durationMs * 0.22), value: 0.14 },
        { atMs: Math.round(durationMs * 0.7), value: 0.62, ease: "ease-in-out" },
      ],
      scaleX: [{ atMs: 0, value: 0.45 }, { atMs: Math.round(durationMs * 0.74), value: 1.18, ease: "ease-out" }],
      scaleY: [{ atMs: 0, value: 0.45 }, { atMs: Math.round(durationMs * 0.74), value: 1.18, ease: "ease-out" }],
    },
  });

  const routes: readonly TacticalRouteInput[] = input.routes?.length
    ? input.routes.slice(0, 3)
    : [
      { points: [[86, 174], [164, 124], [254, 134], [336, 106]], color: "#facc15", label: "북부 진군로" },
      { points: [[118, 194], [218, 184], [312, 160]], color: "#38bdf8", label: "해안 우회군" },
    ];

  routes.forEach((rt, idx) => {
    const startMs = Math.round(durationMs * (0.14 + idx * 0.2));
    const drawMs = Math.min(durationMs - startMs - 240, Math.round(durationMs * 0.36));
    const col = hex(rt.color, idx === 0 ? "#facc15" : "#38bdf8");
    const pts = rt.points.map(([x, y]) => [x, y] as [number, number]);
    layers.push({
      id: `tac-route-${idx + 1}`,
      kind: "path",
      role: "effect",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      color: col,
      startMs,
      path: { points: pts, lineWidth: 3.2, dash: [9, 5], arrowHead: true, smooth: true, drawMs: Math.max(400, drawMs) },
    });
    const first = pts[0]!;
    const last = pts[pts.length - 1]!;
    layers.push({
      id: `tac-pin-start-${idx + 1}`,
      kind: "shape",
      shape: "ellipse",
      role: "prop",
      space: "screen",
      anchorX: 0.5,
      anchorY: 0.5,
      x: first[0],
      y: first[1],
      width: 10,
      height: 10,
      color: col,
      startMs,
      outline: { color: "#ffffff", width: 1.5 },
    });
    const arriveMs = Math.min(durationMs - 260, startMs + Math.max(400, drawMs));
    const ringEnd = Math.min(durationMs, arriveMs + 650);
    // 거점 도착 충격파 링
    layers.push(
      {
        id: `tac-pulse-${idx + 1}`,
        kind: "shape",
        shape: "ellipse",
        role: "effect",
        space: "screen",
        anchorX: 0.5,
        anchorY: 0.5,
        x: last[0],
        y: last[1],
        width: 24,
        height: 24,
        color: "#f87171",
        blend: "lighter",
        startMs: arriveMs,
        endMs: ringEnd,
        opacity: 0.8,
        keys: {
          scaleX: [{ atMs: arriveMs, value: 0.4 }, { atMs: ringEnd, value: 2.3, ease: "ease-out" }],
          scaleY: [{ atMs: arriveMs, value: 0.4 }, { atMs: ringEnd, value: 2.3, ease: "ease-out" }],
          opacity: [{ atMs: arriveMs, value: 0.78 }, { atMs: ringEnd, value: 0, ease: "ease-out" }],
        },
      },
      {
        id: `tac-pin-end-${idx + 1}`,
        kind: "shape",
        shape: "ellipse",
        role: "prop",
        space: "screen",
        anchorX: 0.5,
        anchorY: 0.5,
        x: last[0],
        y: last[1],
        width: 12,
        height: 12,
        color: "#ef4444",
        startMs: arriveMs,
        outline: { color: "#fef08a", width: 2 },
      },
    );
  });

  if (input.title?.trim()) {
    layers.push(
      {
        id: "tac-banner-bg",
        kind: "shape",
        shape: "rect",
        role: "effect",
        space: "screen",
        anchorX: 0,
        anchorY: 0,
        x: 16,
        y: 38,
        width: 236,
        height: 32,
        color: "rgba(24, 16, 8, 0.86)",
        outline: { color: "#d4af6e", width: 1.2 },
      },
      {
        id: "tac-banner-title",
        kind: "text",
        role: "credit",
        space: "screen",
        anchorX: 0,
        anchorY: 0.5,
        x: 26,
        y: 54,
        width: 218,
        height: 22,
        text: input.title.trim(),
        color: "#f7e6c4",
        typography: { fontSize: 12.5, align: "left", weight: 700, typewriterMs: 850 },
      },
    );
  }

  const portId = input.portraitResourceId?.trim();
  if (portId && hasOpeningImage(project, portId)) {
    const pStart = Math.round(durationMs * 0.38);
    const pSettle = Math.min(durationMs, pStart + 380);
    layers.push(
      {
        id: "tac-port-card",
        kind: "shape",
        shape: "rect",
        role: "foreground",
        space: "screen",
        anchorX: 0.5,
        anchorY: 0.5,
        x: 418,
        y: 186,
        width: 82,
        height: 82,
        color: "rgba(22, 16, 12, 0.88)",
        outline: { color: "#e5c17d", width: 2 },
        startMs: pStart,
        opacity: 0,
        keys: {
          opacity: [{ atMs: pStart, value: 0 }, { atMs: pSettle, value: 1, ease: "ease-out" }],
          y: [{ atMs: pStart, value: 218 }, { atMs: pSettle, value: 186, ease: "back-out" }],
        },
      },
      {
        id: "tac-portrait",
        kind: "image",
        role: "foreground",
        space: "screen",
        resourceId: portId,
        anchorX: 0.5,
        anchorY: 0.5,
        x: 418,
        y: 186,
        width: 78,
        height: 78,
        sampling: "nearest",
        startMs: pStart,
        opacity: 0,
        keys: {
          opacity: [{ atMs: pStart, value: 0 }, { atMs: pSettle, value: 1, ease: "ease-out" }],
          y: [{ atMs: pStart, value: 218 }, { atMs: pSettle, value: 186, ease: "back-out" }],
        },
      },
    );
  }

  return {
    layers,
    background: "#2e2216",
    defaultFx: ["dust"],
    paper: { kind: "parchment", opacity: 0.5 },
    vignette: 0.44,
    suppressTitleOverlay: true,
  };
}

/** 8. 양피지 두루마리 · 스테인드글라스 신화 — 보석 틴트 + 장미창 방사형 납선 + 리본 라벨 + 금박 스윕 */
function buildStainedGlass(project: Project, input: ExtendedTemplateShotInput, durationMs: number): ExtendedTemplateResult {
  const layers: AnimaticLayer[] = [];
  const raw = Array.isArray(input.panels) && input.panels.length >= 2
    ? input.panels.slice(0, 3)
    : [
      { resourceId: input.resourceId, label: "태초의 빛", accentColor: "#38bdf8" },
      { resourceId: input.afterResourceId ?? input.resourceId, label: "봉인의 서약", accentColor: "#fbbf24" },
      { resourceId: input.foregroundResourceId ?? input.resourceId, label: "다시 뜨는 별", accentColor: "#34d399" },
    ];
  const n = raw.length;
  const topY = 42;
  const archTop = 76;
  const botY = 224;
  const padX = 22;
  const gap = 14;
  const w = (STAGE_W - padX * 2 - gap * (n - 1)) / n;
  const glassColors = ["#1c3a63", "#471d54", "#15473e"];
  const tintColors = ["#2563eb", "#9333ea", "#059669"];

  for (let i = 0; i < n; i += 1) {
    const p = raw[i]!;
    const x0 = Math.round(padX + i * (w + gap));
    const x1 = Math.round(x0 + w);
    const xm = Math.round((x0 + x1) / 2);
    const archPts: [number, number][] = [
      [x0, botY],
      [x0, archTop],
      [Math.round(x0 + w * 0.16), Math.round(topY + 12)],
      [xm, topY],
      [Math.round(x1 - w * 0.16), Math.round(topY + 12)],
      [x1, archTop],
      [x1, botY],
    ];
    const startMs = Math.round(i * (durationMs * 0.13));
    const fadeEnd = Math.min(durationMs - 200, startMs + 480);

    layers.push({
      id: `sg-arch-bg-${i + 1}`,
      kind: "shape",
      shape: "rect",
      role: "background",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      color: glassColors[i % glassColors.length],
      startMs,
      opacity: 0,
      clip: { kind: "polygon", points: archPts, borderColor: "#f5c451", borderWidth: 3 },
      keys: { opacity: [{ atMs: startMs, value: 0 }, { atMs: fadeEnd, value: 1, ease: "ease-out" }] },
    });

    const rid = p.resourceId?.trim();
    if (rid && hasOpeningImage(project, rid)) {
      layers.push({
        id: `sg-arch-img-${i + 1}`,
        kind: "image",
        role: "foreground",
        space: "screen",
        resourceId: rid,
        anchorX: 0.5,
        anchorY: 0.5,
        x: xm,
        y: Math.round((topY + botY) / 2),
        width: Math.round(w * 1.44),
        height: Math.round((botY - topY) * 1.08),
        sampling: "linear",
        startMs,
        opacity: 0,
        clip: { kind: "polygon", points: archPts },
        keys: {
          opacity: [{ atMs: startMs, value: 0 }, { atMs: fadeEnd, value: 0.9, ease: "ease-out" }],
          y: [{ atMs: startMs, value: Math.round((topY + botY) / 2) + 8 }, { atMs: durationMs, value: Math.round((topY + botY) / 2) - 8, ease: "ease-in-out" }],
        },
      });
    }

    // 보석색 유리 틴트
    layers.push({
      id: `sg-tint-${i + 1}`,
      kind: "shape",
      shape: "rect",
      role: "effect",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      color: tintColors[i % tintColors.length],
      blend: "screen",
      startMs,
      opacity: 0.14,
      clip: { kind: "polygon", points: archPts },
    });

    // 상단 장미창(Rosette) 방사형 금빛 납선 + 수평 띠
    const roseY = Math.round(topY + 34);
    layers.push(
      {
        id: `sg-lead-h-${i + 1}`,
        kind: "path",
        role: "effect",
        space: "screen",
        anchorX: 0,
        anchorY: 0,
        x: 0,
        y: 0,
        width: STAGE_W,
        height: STAGE_H,
        color: "rgba(245, 196, 81, 0.58)",
        startMs,
        clip: { kind: "polygon", points: archPts },
        path: { points: [[x0, archTop], [x1, archTop], [xm, topY], [x0, archTop], [xm, botY], [x1, archTop]], lineWidth: 1.4 },
      },
      {
        id: `sg-rosette-${i + 1}`,
        kind: "shape",
        shape: "ellipse",
        role: "effect",
        space: "screen",
        anchorX: 0.5,
        anchorY: 0.5,
        x: xm,
        y: roseY,
        width: 24,
        height: 24,
        color: "rgba(253, 224, 71, 0.24)",
        outline: { color: "#f5c451", width: 1.2 },
        startMs,
        clip: { kind: "polygon", points: archPts },
      },
    );

    if (p.label?.trim()) {
      layers.push(
        {
          id: `sg-ribbon-${i + 1}`,
          kind: "shape",
          shape: "rect",
          role: "effect",
          space: "screen",
          anchorX: 0.5,
          anchorY: 0.5,
          x: xm,
          y: botY - 17,
          width: Math.round(w + 4),
          height: 24,
          color: "rgba(12, 8, 18, 0.8)",
          startMs: fadeEnd - 150,
          clip: { kind: "polygon", points: archPts },
        },
        {
          id: `sg-label-${i + 1}`,
          kind: "text",
          role: "credit",
          space: "screen",
          anchorX: 0.5,
          anchorY: 0.5,
          x: xm,
          y: botY - 17,
          width: Math.round(w - 8),
          height: 20,
          text: p.label.trim(),
          color: "#fef3c7",
          typography: { fontSize: 10.5, align: "center", weight: 700 },
          startMs: fadeEnd - 120,
        },
      );
    }
  }

  // 황금빛 광택 스윕
  layers.push({
    id: "sg-sheen",
    kind: "glow",
    role: "effect",
    space: "screen",
    anchorX: 0.5,
    anchorY: 0.5,
    x: -60,
    y: CY,
    width: 165,
    height: 290,
    color: "#ffe7a3",
    blend: "lighter",
    opacity: 0.38,
    glow: { inner: 0.16 },
    keys: { x: [{ atMs: 0, value: -70 }, { atMs: durationMs, value: STAGE_W + 70, ease: "ease-in-out" }] },
  });

  return {
    layers,
    background: "#120c18",
    defaultFx: ["dust"],
    paper: { kind: "parchment", opacity: 0.2 },
    vignette: 0.5,
  };
}

/** 9. 다이아제틱 터미널 · CRT/VHS 부팅 — 인광 네온 글로우 + BIOS 헤더 + 스탬프 붉은 플래시 */
function buildCrtTerminal(input: ExtendedTemplateShotInput, durationMs: number): ExtendedTemplateResult {
  const accent = hex(input.accentColor, "#34d399");
  const lines = input.logLines?.length
    ? input.logLines.slice(0, 5)
    : [
      "> BOOT OPRN-OS v4.2 // TAPE_07 INSERTED",
      "> MOUNT MEMORY_SECTOR [0x04F2] ... OK",
      "> SUBJECT SIGNAL DETECTED : ANOMALY +94%",
      "> WARNING: CHRONO DESYNC — PROCEED?",
    ];
  const layers: AnimaticLayer[] = [
    {
      id: "crt-frame",
      kind: "shape",
      shape: "rect",
      role: "background",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 18,
      y: 38,
      width: STAGE_W - 36,
      height: STAGE_H - 76,
      color: "#04110b",
      outline: { color: accent, width: 1.5 },
    },
    // 상단 BIOS 헤더 띠
    {
      id: "crt-header-bar",
      kind: "shape",
      shape: "rect",
      role: "effect",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 18,
      y: 38,
      width: STAGE_W - 36,
      height: 20,
      color: accent,
      opacity: 0.16,
    },
    {
      id: "crt-header-left",
      kind: "text",
      role: "credit",
      space: "screen",
      anchorX: 0,
      anchorY: 0.5,
      x: 26,
      y: 48,
      width: 220,
      height: 16,
      text: "OPRN-BIOS // CH-03 [TAPE]",
      color: accent,
      typography: { fontSize: 9.5, align: "left", weight: 700, style: "neon" },
    },
    {
      id: "crt-rec",
      kind: "text",
      role: "credit",
      space: "screen",
      anchorX: 0,
      anchorY: 0.5,
      x: 342,
      y: 48,
      width: 112,
      height: 16,
      text: "● REC  00:04:12",
      color: "#f87171",
      typography: { fontSize: 9.5, align: "right", weight: 700, style: "neon" },
    },
  ];

  const stepMs = Math.floor((durationMs * 0.54) / Math.max(1, lines.length));
  lines.forEach((line, idx) => {
    const startMs = 240 + idx * stepMs;
    const isWarn = /warn|error|fail|경고|위험|이상/iu.test(line);
    layers.push({
      id: `crt-log-${idx + 1}`,
      kind: "text",
      role: "credit",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 30,
      y: 70 + idx * 24,
      width: STAGE_W - 64,
      height: 22,
      text: line,
      color: isWarn ? "#f87171" : accent,
      typography: { fontSize: 11.5, align: "left", weight: 700, style: "neon", typewriterMs: Math.min(800, Math.max(240, stepMs - 80)) },
      startMs,
    });
  });

  const barStart = Math.round(durationMs * 0.16);
  const barEnd = Math.round(durationMs * 0.68);
  layers.push(
    {
      id: "crt-bar-bg",
      kind: "shape",
      shape: "rect",
      role: "effect",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 30,
      y: 198,
      width: 216,
      height: 12,
      color: "#0c281c",
      outline: { color: accent, width: 1 },
    },
    {
      id: "crt-bar-fill",
      kind: "shape",
      shape: "rect",
      role: "effect",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 32,
      y: 200,
      width: 212,
      height: 8,
      color: accent,
      keys: { scaleX: [{ atMs: 0, value: 0.02 }, { atMs: barStart, value: 0.05 }, { atMs: barEnd, value: 1, ease: "ease-in-out" }] },
    },
  );

  const stampAt = Math.round(durationMs * 0.68);
  const stampText = input.stampText?.trim() || "CLASSIFIED";
  layers.push(
    // 스탬프 찍히는 순간 붉은 경고 플래시
    {
      id: "crt-warn-flash",
      kind: "shape",
      shape: "rect",
      role: "effect",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      color: "#ef4444",
      blend: "lighter",
      startMs: stampAt,
      endMs: Math.min(durationMs, stampAt + 340),
      opacity: 0,
      keys: {
        opacity: [
          { atMs: stampAt, value: 0.32 },
          { atMs: Math.min(durationMs, stampAt + 340), value: 0, ease: "ease-out" },
        ],
      },
    },
    {
      id: "crt-stamp-box",
      kind: "shape",
      shape: "rect",
      role: "effect",
      space: "screen",
      anchorX: 0.5,
      anchorY: 0.5,
      x: 356,
      y: 186,
      width: 148,
      height: 36,
      rotation: -7,
      color: "rgba(185, 28, 28, 0.28)",
      outline: { color: "#ef4444", width: 2.2 },
      startMs: stampAt,
      keys: {
        scaleX: [{ atMs: stampAt, value: 1.95 }, { atMs: Math.min(durationMs, stampAt + 170), value: 1, ease: "back-out" }],
        scaleY: [{ atMs: stampAt, value: 1.95 }, { atMs: Math.min(durationMs, stampAt + 170), value: 1, ease: "back-out" }],
      },
    },
    {
      id: "crt-stamp-text",
      kind: "text",
      role: "credit",
      space: "screen",
      anchorX: 0.5,
      anchorY: 0.5,
      x: 356,
      y: 186,
      width: 142,
      height: 24,
      rotation: -7,
      text: stampText,
      color: "#fecaca",
      typography: { fontSize: 15, align: "center", weight: 800, style: "neon" },
      startMs: stampAt,
      keys: {
        scaleX: [{ atMs: stampAt, value: 1.95 }, { atMs: Math.min(durationMs, stampAt + 170), value: 1, ease: "back-out" }],
        scaleY: [{ atMs: stampAt, value: 1.95 }, { atMs: Math.min(durationMs, stampAt + 170), value: 1, ease: "back-out" }],
      },
    },
  );

  return {
    layers,
    background: "#020805",
    defaultFx: [],
    scanlines: { opacity: 0.36, step: 3, glitch: 0.72, tint: accent },
    grain: 0.08,
    vignette: 0.58,
    suppressTitleOverlay: true,
    shakeAtMs: stampAt,
  };
}

/** 10. 원근 롱테이크 행진 + 오프닝 크레딧 (FF6) — 원근 둔덕 설원 + 발밑 그림자 + 전진 스케일 + 은빛 크레딧 */
function buildLongMarch(project: Project, input: ExtendedTemplateShotInput, durationMs: number): ExtendedTemplateResult {
  const isDesert = input.mood === "warm";
  const ground: AnimaticGround = isDesert
    ? { horizonY: 126, colorA: "#7c5a36", colorB: "#3d2917", fogColor: "#26160e", speed: 1.5, style: "desert" }
    : { horizonY: 126, colorA: "#3d5578", colorB: "#182438", fogColor: "#0c172b", speed: 1.7, style: "snow" };

  const layers: AnimaticLayer[] = [
    // 먼 2겹 산맥 실루엣
    {
      id: "march-mnt-far",
      kind: "path",
      role: "background",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      color: "rgba(28, 44, 72, 0.8)",
      path: {
        points: [[0, 128], [44, 86], [116, 108], [186, 68], [260, 102], [344, 72], [420, 100], [480, 88], [480, 130], [0, 130]],
        lineWidth: 1,
        closed: true,
        fillColor: isDesert ? "#3a2216" : "#182944",
      },
    },
    {
      id: "march-mnt-near",
      kind: "path",
      role: "background",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      color: "rgba(14, 24, 42, 0.95)",
      path: {
        points: [[0, 128], [76, 98], [146, 118], [224, 88], [296, 116], [378, 92], [446, 114], [480, 104], [480, 130], [0, 130]],
        lineWidth: 1,
        closed: true,
        fillColor: isDesert ? "#26150d" : "#0f1b30",
      },
    },
    {
      id: "march-moon-glow",
      kind: "glow",
      role: "effect",
      space: "screen",
      anchorX: 0.5,
      anchorY: 0.5,
      x: 356,
      y: 66,
      width: 164,
      height: 164,
      color: isDesert ? "#fbbf24" : "#bae6fd",
      blend: "lighter",
      opacity: 0.36,
      glow: { inner: 0.14, pulse: { hz: 0.3, amount: 0.14, pattern: "pulse", seed: 11 } },
    },
  ];

  const rid = input.resourceId?.trim();
  const hasSprite = !!(rid && hasOpeningImage(project, rid));
  const walkers = [
    { id: "w-left", x: 192, y: 184, size: 46, phase: 0 },
    { id: "w-center", x: 240, y: 206, size: 58, phase: 160 },
    { id: "w-right", x: 288, y: 184, size: 46, phase: 310 },
  ];
  for (const w of walkers) {
    const stepMs = 400;
    const yKeys: { atMs: number; value: number; ease?: "ease-in-out" }[] = [];
    for (let t = 0; t <= durationMs; t += stepMs) {
      const bob = Math.floor((t + w.phase) / stepMs) % 2 === 0 ? 0 : -3.5;
      yKeys.push({ atMs: Math.min(durationMs, t), value: w.y + bob, ease: "ease-in-out" });
    }
    if (yKeys[yKeys.length - 1]!.atMs < durationMs) yKeys.push({ atMs: durationMs, value: w.y });

    // 발밑 원근 타원 그림자
    layers.push({
      id: `march-sh-${w.id}`,
      kind: "shape",
      shape: "ellipse",
      role: "effect",
      space: "screen",
      anchorX: 0.5,
      anchorY: 0.5,
      x: w.x,
      y: w.y - 2,
      width: Math.round(w.size * 0.65),
      height: Math.round(w.size * 0.18),
      color: "rgba(4, 8, 16, 0.62)",
      keys: {
        scaleX: [{ atMs: 0, value: 0.94 }, { atMs: durationMs, value: 1.12, ease: "linear" }],
        scaleY: [{ atMs: 0, value: 0.94 }, { atMs: durationMs, value: 1.12, ease: "linear" }],
      },
    });

    if (hasSprite) {
      layers.push({
        id: `march-${w.id}`,
        kind: "image",
        role: "actor",
        space: "screen",
        resourceId: rid!,
        anchorX: 0.5,
        anchorY: 1,
        x: w.x,
        y: w.y,
        width: w.size,
        height: w.size,
        sampling: "nearest",
        tint: { color: "#0b1322", amount: 0.82 },
        keys: {
          y: yKeys,
          scaleX: [{ atMs: 0, value: 0.94 }, { atMs: durationMs, value: 1.12, ease: "linear" }],
          scaleY: [{ atMs: 0, value: 0.94 }, { atMs: durationMs, value: 1.12, ease: "linear" }],
        },
      });
    } else {
      layers.push({
        id: `march-${w.id}`,
        kind: "shape",
        shape: "rect",
        role: "actor",
        space: "screen",
        anchorX: 0.5,
        anchorY: 1,
        x: w.x,
        y: w.y,
        width: Math.round(w.size * 0.42),
        height: Math.round(w.size * 0.72),
        color: "#0b1322",
        outline: { color: "#7dd3fc", width: 1 },
        keys: { y: yKeys },
      });
    }
  }

  const credits: readonly CreditLineInput[] = input.credits?.length
    ? input.credits.slice(0, 3)
    : [
      { role: "DIRECTED BY", name: "OPRN STUDIO" },
      { role: "ORIGINAL SCORE", name: "CHRONO ENSEMBLE" },
    ];
  const slotMs = Math.floor((durationMs - 600) / Math.max(1, credits.length));
  credits.forEach((cr, idx) => {
    const t0 = 360 + idx * slotMs;
    const tIn = Math.min(durationMs - 200, t0 + 520);
    const tOutStart = Math.min(durationMs - 100, t0 + slotMs - 520);
    const tEnd = Math.min(durationMs, t0 + slotMs);
    if (tOutStart <= tIn) return;
    layers.push(
      {
        id: `march-cr-role-${idx + 1}`,
        kind: "text",
        role: "credit",
        space: "screen",
        anchorX: 0,
        anchorY: 0,
        x: 24,
        y: 48,
        width: 220,
        height: 16,
        text: cr.role,
        color: "#93c5fd",
        typography: { fontSize: 9.5, align: "left", weight: 700 },
        startMs: t0,
        endMs: tEnd,
        opacity: 0,
        keys: { opacity: [{ atMs: t0, value: 0 }, { atMs: tIn, value: 0.92 }, { atMs: tOutStart, value: 0.92 }, { atMs: tEnd, value: 0 }] },
      },
      {
        id: `march-cr-name-${idx + 1}`,
        kind: "text",
        role: "credit",
        space: "screen",
        anchorX: 0,
        anchorY: 0,
        x: 24,
        y: 63,
        width: 260,
        height: 24,
        text: cr.name,
        color: "#f8fafc",
        typography: { fontSize: 15, align: "left", weight: 700 },
        startMs: t0,
        endMs: tEnd,
        opacity: 0,
        keys: { opacity: [{ atMs: t0, value: 0 }, { atMs: tIn, value: 1 }, { atMs: tOutStart, value: 1 }, { atMs: tEnd, value: 0 }] },
      },
      {
        id: `march-cr-rule-${idx + 1}`,
        kind: "shape",
        shape: "rect",
        role: "effect",
        space: "screen",
        anchorX: 0,
        anchorY: 0,
        x: 24,
        y: 86,
        width: 112,
        height: 1.5,
        color: "#93c5fd",
        startMs: t0,
        endMs: tEnd,
        opacity: 0,
        keys: {
          opacity: [{ atMs: t0, value: 0 }, { atMs: tIn, value: 0.7 }, { atMs: tOutStart, value: 0.7 }, { atMs: tEnd, value: 0 }],
          scaleX: [{ atMs: t0, value: 0.05 }, { atMs: tIn, value: 1, ease: "ease-out" }],
        },
      },
    );
  });

  return {
    layers,
    background: isDesert ? "#1d110a" : "#070f1f",
    defaultFx: isDesert ? ["dust"] : ["snow", "stars"],
    ground,
    vignette: 0.52,
    grain: 0.05,
    suppressTitleOverlay: true,
  };
}

/** 11. 역광 그림자 인형극 — 막대 x좌표 완벽 동기화 + 상단 프로시니엄 커튼 + 중앙 격돌 섬광 */
function buildShadowPuppet(project: Project, input: ExtendedTemplateShotInput, durationMs: number): ExtendedTemplateResult {
  const glowColor = hex(input.accentColor, "#f59e0b");
  const clashAt = Math.round(durationMs * 0.68);
  const leftXKeys = [
    { atMs: 0, value: 92 },
    { atMs: Math.round(durationMs * 0.42), value: 160, ease: "ease-out" as const },
    { atMs: clashAt, value: 194, ease: "ease-in" as const },
    { atMs: Math.min(durationMs, clashAt + 420), value: 174, ease: "ease-out" as const },
  ];
  const rightXKeys = [
    { atMs: 0, value: 392 },
    { atMs: Math.round(durationMs * 0.42), value: 318, ease: "ease-out" as const },
    { atMs: clashAt, value: 288, ease: "ease-in" as const },
    { atMs: Math.min(durationMs, clashAt + 420), value: 306, ease: "ease-out" as const },
  ];

  const layers: AnimaticLayer[] = [
    {
      id: "sp-lamp",
      kind: "glow",
      role: "background",
      space: "screen",
      anchorX: 0.5,
      anchorY: 0.5,
      x: CX,
      y: Math.round(STAGE_H * 0.52),
      width: 450,
      height: 265,
      color: glowColor,
      blend: "lighter",
      opacity: 0.88,
      glow: { inner: 0.22, pulse: { hz: 1.6, amount: 0.14, pattern: "flicker", seed: 55 } },
    },
    {
      id: "sp-lamp-core",
      kind: "glow",
      role: "background",
      space: "screen",
      anchorX: 0.5,
      anchorY: 0.5,
      x: CX,
      y: Math.round(STAGE_H * 0.5),
      width: 240,
      height: 170,
      color: "#fef3c7",
      blend: "lighter",
      opacity: 0.68,
      glow: { inner: 0.25, pulse: { hz: 0.5, amount: 0.1, pattern: "pulse", seed: 13 } },
    },
    // 인형과 완벽히 같이 움직이는 조작 막대 2개
    { id: "sp-rod-l", kind: "shape", shape: "rect", role: "prop", space: "screen", anchorX: 0.5, anchorY: 0, x: 160, y: 150, width: 2.2, height: 120, color: "#0b0806", opacity: 0.8, keys: { x: leftXKeys } },
    { id: "sp-rod-r", kind: "shape", shape: "rect", role: "prop", space: "screen", anchorX: 0.5, anchorY: 0, x: 318, y: 140, width: 2.2, height: 130, color: "#0b0806", opacity: 0.8, keys: { x: rightXKeys } },
  ];

  const leftId = input.resourceId?.trim();
  if (leftId && hasOpeningImage(project, leftId)) {
    layers.push({
      id: "sp-puppet-left",
      kind: "image",
      role: "actor",
      space: "screen",
      resourceId: leftId,
      anchorX: 0.5,
      anchorY: 1,
      x: 160,
      y: 232,
      width: 134,
      height: 134,
      sampling: "nearest",
      tint: { color: "#080605", amount: 1 },
      boil: { fps: 8, px: 0.9, seed: 21 },
      keys: {
        x: leftXKeys,
        rotation: [
          { atMs: 0, value: -6 },
          { atMs: Math.round(durationMs * 0.28), value: 4, ease: "ease-in-out" },
          { atMs: clashAt, value: 11, ease: "ease-in" },
          { atMs: Math.min(durationMs, clashAt + 380), value: -4, ease: "ease-out" },
          { atMs: durationMs, value: 1, ease: "ease-in-out" },
        ],
      },
    });
  }

  const rightId = input.afterResourceId?.trim();
  if (rightId && hasOpeningImage(project, rightId)) {
    layers.push({
      id: "sp-puppet-right",
      kind: "image",
      role: "actor",
      space: "screen",
      resourceId: rightId,
      anchorX: 0.5,
      anchorY: 1,
      x: 318,
      y: 236,
      width: 168,
      height: 168,
      sampling: "nearest",
      tint: { color: "#080605", amount: 1 },
      boil: { fps: 8, px: 1.1, seed: 37 },
      keys: {
        x: rightXKeys,
        rotation: [
          { atMs: 0, value: 7 },
          { atMs: Math.round(durationMs * 0.34), value: -4, ease: "ease-in-out" },
          { atMs: clashAt, value: -10, ease: "ease-in" },
          { atMs: Math.min(durationMs, clashAt + 380), value: 5, ease: "ease-out" },
          { atMs: durationMs, value: -2, ease: "ease-in-out" },
        ],
      },
    });
  }

  // 중앙 격돌 시 번쩍이는 불꽃 섬광
  layers.push({
    id: "sp-clash-glow",
    kind: "glow",
    role: "effect",
    space: "screen",
    anchorX: 0.5,
    anchorY: 0.5,
    x: CX,
    y: 156,
    width: 160,
    height: 160,
    color: "#fff7cc",
    blend: "lighter",
    startMs: clashAt - 20,
    endMs: Math.min(durationMs, clashAt + 420),
    opacity: 0,
    glow: { inner: 0.3 },
    keys: {
      opacity: [
        { atMs: clashAt - 20, value: 0 },
        { atMs: clashAt + 40, value: 0.95, ease: "ease-out" },
        { atMs: Math.min(durationMs, clashAt + 420), value: 0, ease: "ease-in" },
      ],
    },
  });

  // 좌우 + 상단 프로시니엄 극장 커튼
  layers.push(
    {
      id: "sp-curtain-l",
      kind: "path",
      role: "foreground",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      color: "#050403",
      path: { points: [[0, 0], [68, 0], [44, 128], [24, 270], [0, 270]], closed: true, fillColor: "#050403" },
    },
    {
      id: "sp-curtain-r",
      kind: "path",
      role: "foreground",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      color: "#050403",
      path: { points: [[STAGE_W, 0], [STAGE_W - 68, 0], [STAGE_W - 44, 128], [STAGE_W - 24, 270], [STAGE_W, 270]], closed: true, fillColor: "#050403" },
    },
    {
      id: "sp-curtain-top",
      kind: "path",
      role: "foreground",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      color: "#050403",
      path: { points: [[0, 32], [120, 48], [CX, 38], [360, 48], [STAGE_W, 32], [STAGE_W, 0], [0, 0]], closed: true, fillColor: "#050403" },
    },
  );

  return {
    layers,
    background: "#261408",
    defaultFx: ["dust"],
    paper: { kind: "parchment", opacity: 0.3 },
    vignette: 0.62,
    grain: 0.06,
    shakeAtMs: clashAt,
  };
}

/** 12. 스케치북 선 떨림 · 목판 잉크 리빌 — 순수 잉크 필기체(style:ink) + 유기적 5겹 먹물 블롯 + 바인더 구멍 */
function buildSketchbook(project: Project, input: ExtendedTemplateShotInput, durationMs: number): ExtendedTemplateResult {
  const inkAccent = hex(input.accentColor, "#dc2626");
  const inkAt = Math.round(durationMs * 0.22);
  const inkFull = Math.round(durationMs * 0.68);
  const blotParts = [
    { id: "sk-ink-1", x: 320, y: 132, w: 162, h: 142, delay: 0, seed: 11 },
    { id: "sk-ink-2", x: 382, y: 92, w: 68, h: 64, delay: 180, seed: 17 },
    { id: "sk-ink-3", x: 266, y: 84, w: 54, h: 48, delay: 260, seed: 23 },
    { id: "sk-ink-4", x: 374, y: 184, w: 46, h: 42, delay: 340, seed: 31 },
  ];
  const layers: AnimaticLayer[] = [
    ...blotParts.map((b): AnimaticLayer => ({
      id: b.id,
      kind: "shape",
      shape: "ellipse",
      role: "effect",
      space: "screen",
      anchorX: 0.5,
      anchorY: 0.5,
      x: b.x,
      y: b.y,
      width: b.w,
      height: b.h,
      color: "#18181b",
      opacity: 0.94,
      boil: { fps: 8, px: 1.8, seed: b.seed },
      keys: {
        scaleX: [{ atMs: 0, value: 0.06 }, { atMs: Math.min(durationMs - 400, inkAt + b.delay), value: 0.3 }, { atMs: inkFull, value: 1.12, ease: "ease-out" }],
        scaleY: [{ atMs: 0, value: 0.06 }, { atMs: Math.min(durationMs - 400, inkAt + b.delay), value: 0.3 }, { atMs: inkFull, value: 1.08, ease: "ease-out" }],
      },
    })),
    {
      id: "sk-ink-red",
      kind: "shape",
      shape: "ellipse",
      role: "effect",
      space: "screen",
      anchorX: 0.5,
      anchorY: 0.5,
      x: 256,
      y: 174,
      width: 66,
      height: 60,
      color: inkAccent,
      opacity: 0.9,
      boil: { fps: 8, px: 1.6, seed: 29 },
      startMs: Math.round(durationMs * 0.36),
      keys: {
        scaleX: [{ atMs: Math.round(durationMs * 0.36), value: 0.08 }, { atMs: Math.round(durationMs * 0.64), value: 1.06, ease: "back-out" }],
        scaleY: [{ atMs: Math.round(durationMs * 0.36), value: 0.08 }, { atMs: Math.round(durationMs * 0.64), value: 1.06, ease: "back-out" }],
      },
    },
    {
      id: "sk-ink-red-drop",
      kind: "shape",
      shape: "ellipse",
      role: "effect",
      space: "screen",
      anchorX: 0.5,
      anchorY: 0.5,
      x: 228,
      y: 196,
      width: 18,
      height: 16,
      color: inkAccent,
      opacity: 0.88,
      boil: { fps: 8, px: 1.2, seed: 43 },
      startMs: Math.round(durationMs * 0.44),
    },
    {
      id: "sk-frame-sketch",
      kind: "path",
      role: "effect",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      color: "#18181b",
      boil: { fps: 8, px: 1.4, seed: 73 },
      path: {
        points: [[54, 48], [224, 46], [226, 206], [52, 208], [54, 48]],
        lineWidth: 2,
        drawMs: Math.min(1100, Math.round(durationMs * 0.3)),
      },
    },
  ];

  const rid = input.resourceId?.trim();
  if (rid && hasOpeningImage(project, rid)) {
    layers.push({
      id: "sk-subject",
      kind: "image",
      role: "foreground",
      space: "screen",
      resourceId: rid,
      anchorX: 0.5,
      anchorY: 0.5,
      x: 320,
      y: 132,
      width: 138,
      height: 138,
      sampling: "nearest",
      tint: { color: "#f8f4eb", amount: 0.88 },
      boil: { fps: 8, px: 1.5, seed: 61 },
      startMs: Math.round(durationMs * 0.24),
      opacity: 0,
      keys: { opacity: [{ atMs: Math.round(durationMs * 0.24), value: 0 }, { atMs: Math.round(durationMs * 0.48), value: 1, ease: "ease-out" }] },
    });
  }

  const noteTitle = input.title?.trim() || "11월 30일의 기록";
  const noteSub = input.subtitle?.trim() || "그 문 너머의 소리를\n다시는 잊을 수 없다.";
  layers.push(
    {
      id: "sk-note-title",
      kind: "text",
      role: "credit",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 68,
      y: 66,
      width: 150,
      height: 28,
      text: noteTitle,
      color: "#18181b",
      typography: { fontSize: 15, align: "left", weight: 800, style: "ink", typewriterMs: 850 },
      boil: { fps: 8, px: 0.8, seed: 7 },
    },
    {
      id: "sk-note-underline",
      kind: "path",
      role: "effect",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      color: "#18181b",
      boil: { fps: 8, px: 0.8, seed: 13 },
      startMs: 320,
      path: { points: [[68, 92], [198, 90]], lineWidth: 1.4, drawMs: 520 },
    },
    {
      id: "sk-note-body",
      kind: "text",
      role: "credit",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 68,
      y: 106,
      width: 150,
      height: 84,
      text: noteSub,
      color: inkAccent,
      typography: { fontSize: 11.5, align: "left", weight: 700, style: "ink", typewriterMs: 1350 },
      startMs: Math.round(durationMs * 0.22),
      boil: { fps: 8, px: 0.7, seed: 19 },
    },
  );

  return {
    layers,
    background: "#f3ede0",
    defaultFx: [],
    paper: { kind: "notebook", opacity: 0.65 },
    grain: 0.08,
    vignette: 0.34,
    suppressTitleOverlay: true,
  };
}

/** 13. 2.5D 팝업북 · 컷아웃 콜라주 — 접힌 종이 그림자 + back-out 탄성 스탠디 + 팝 리본 배지 */
function buildPopupCollage(project: Project, input: ExtendedTemplateShotInput, durationMs: number, beatMs: number): ExtendedTemplateResult {
  const accent = hex(input.accentColor, "#e11d48");
  const layers: AnimaticLayer[] = [
    {
      id: "pop-bg-slash",
      kind: "shape",
      shape: "rect",
      role: "background",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      color: accent,
      clip: { kind: "polygon", points: [[0, 0], [218, 0], [156, STAGE_H], [0, STAGE_H]] },
    },
    {
      id: "pop-bg-yellow",
      kind: "shape",
      shape: "rect",
      role: "background",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      color: "#facc15",
      clip: { kind: "polygon", points: [[224, 0], [244, 0], [182, STAGE_H], [162, STAGE_H]] },
    },
    {
      id: "pop-floor",
      kind: "path",
      role: "background",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      color: "#09090b",
      path: {
        points: [[36, 210], [444, 210], [472, 240], [8, 240]],
        lineWidth: 2.5,
        closed: true,
        fillColor: "#f8fafc",
      },
    },
  ];

  const standees = Array.isArray(input.panels) && input.panels.length >= 2
    ? input.panels.slice(0, 3)
    : [
      { resourceId: input.resourceId, label: "HERO", accentColor: "#38bdf8" },
      { resourceId: input.afterResourceId ?? input.resourceId, label: "RIVAL", accentColor: "#fbbf24" },
      { resourceId: input.foregroundResourceId ?? input.resourceId, label: "BOSS", accentColor: "#fb7185" },
    ];
  const xs = standees.length === 2 ? [168, 316] : [130, 240, 350];
  const stagger = Math.min(Math.round(beatMs * 0.65), 420);
  const badgeColors = ["#38bdf8", "#facc15", "#fb7185"];

  standees.forEach((st, idx) => {
    const startMs = 220 + idx * stagger;
    const tSettle = Math.min(durationMs, startMs + 380);
    const rid = st.resourceId?.trim();
    const cx = xs[idx]!;
    // 스탠디 바닥 접힌 그림자
    layers.push({
      id: `pop-shadow-${idx + 1}`,
      kind: "shape",
      shape: "ellipse",
      role: "effect",
      space: "screen",
      anchorX: 0.5,
      anchorY: 0.5,
      x: cx,
      y: 221,
      width: idx === 1 ? 88 : 76,
      height: 14,
      color: "rgba(9, 9, 11, 0.34)",
      startMs,
      keys: {
        scaleX: [{ atMs: startMs, value: 0.1 }, { atMs: tSettle, value: 1, ease: "back-out" }],
      },
    });
    if (rid && hasOpeningImage(project, rid)) {
      layers.push({
        id: `pop-standee-${idx + 1}`,
        kind: "image",
        role: "actor",
        space: "screen",
        resourceId: rid,
        anchorX: 0.5,
        anchorY: 1,
        x: cx,
        y: 220,
        width: idx === 1 ? 126 : 110,
        height: idx === 1 ? 126 : 110,
        sampling: "nearest",
        outline: { color: "#ffffff", width: 3.5 },
        startMs,
        keys: {
          scaleY: [{ atMs: startMs, value: 0.04 }, { atMs: tSettle, value: 1, ease: "back-out" }],
        },
      });
    } else {
      layers.push({
        id: `pop-card-${idx + 1}`,
        kind: "shape",
        shape: "rect",
        role: "actor",
        space: "screen",
        anchorX: 0.5,
        anchorY: 1,
        x: cx,
        y: 218,
        width: 72,
        height: 102,
        color: hex(st.accentColor, badgeColors[idx % badgeColors.length]!),
        outline: { color: "#ffffff", width: 3 },
        startMs,
        keys: { scaleY: [{ atMs: startMs, value: 0.04 }, { atMs: tSettle, value: 1, ease: "back-out" }] },
      });
    }
    if (st.label?.trim()) {
      const badgeStart = Math.min(durationMs - 100, startMs + 160);
      layers.push(
        {
          id: `pop-badge-${idx + 1}`,
          kind: "shape",
          shape: "rect",
          role: "effect",
          space: "screen",
          anchorX: 0.5,
          anchorY: 0.5,
          x: cx,
          y: 228,
          width: 78,
          height: 16,
          rotation: idx === 1 ? 0 : idx === 0 ? -3 : 3,
          color: hex(st.accentColor, badgeColors[idx % badgeColors.length]!),
          outline: { color: "#09090b", width: 1.5 },
          startMs: badgeStart,
        },
        {
          id: `pop-label-${idx + 1}`,
          kind: "text",
          role: "credit",
          space: "screen",
          anchorX: 0.5,
          anchorY: 0.5,
          x: cx,
          y: 228,
          width: 76,
          height: 16,
          rotation: idx === 1 ? 0 : idx === 0 ? -3 : 3,
          text: st.label.trim(),
          color: "#09090b",
          typography: { fontSize: 10, align: "center", weight: 900, style: "ink" },
          startMs: badgeStart,
        },
      );
    }
  });

  if (input.title?.trim()) {
    layers.push({
      id: "pop-title",
      kind: "text",
      role: "credit",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 20,
      y: 44,
      width: 240,
      height: 36,
      rotation: -4,
      text: input.title.trim(),
      color: "#ffffff",
      typography: { fontSize: 22, align: "left", weight: 900 },
      keys: {
        scaleX: [{ atMs: 0, value: 1.4 }, { atMs: 260, value: 1, ease: "back-out" }],
        scaleY: [{ atMs: 0, value: 1.4 }, { atMs: 260, value: 1, ease: "back-out" }],
      },
    });
  }

  return {
    layers,
    background: "#18181b",
    defaultFx: ["sparks"],
    paper: { kind: "halftone", opacity: 0.44 },
    vignette: 0.24,
    suppressTitleOverlay: true,
  };
}

/** 14. 침묵의 시 → 수직 급강하 — 수평 빛선 + 0.25s 숨고르기 정적 + 2겹 스피드라인 + 추락 잔상 + 착지 충격파 */
function buildPoemDrop(project: Project, input: ExtendedTemplateShotInput, durationMs: number): ExtendedTemplateResult {
  const lines = input.poemLines?.length
    ? input.poemLines.slice(0, 2)
    : ["\"가장 깊은 어둠 밑에,", "아직 꺼지지 않은 별이 잠들어 있다.\""];
  const silenceAt = Math.round(durationMs * 0.52);
  const dropAt = Math.round(durationMs * 0.56);
  const flashPeak = Math.min(durationMs - 420, dropAt + 760);
  const layers: AnimaticLayer[] = [];

  // 전반부: 칠흑 속 고요한 시 2줄 + 중앙 얇은 수평 빛선
  lines.forEach((line, idx) => {
    const tIn = Math.max(40, Math.round(silenceAt * (idx === 0 ? 0.1 : 0.32)));
    const tSolid = Math.max(tIn + 60, Math.round(silenceAt * (idx === 0 ? 0.34 : 0.58)));
    const tOut = Math.max(tSolid + 60, Math.min(silenceAt - 40, Math.round(silenceAt * 0.86)));
    layers.push({
      id: `poem-line-${idx + 1}`,
      kind: "text",
      role: "credit",
      space: "screen",
      anchorX: 0.5,
      anchorY: 0.5,
      x: CX,
      y: CY - 16 + idx * 28,
      width: STAGE_W - 72,
      height: 26,
      text: line,
      color: idx === 0 ? "#f8fafc" : "#cbd5e1",
      typography: { fontSize: 15, align: "center", weight: 600 },
      endMs: silenceAt,
      opacity: 0,
      keys: {
        opacity: [
          { atMs: 0, value: 0 },
          { atMs: tIn, value: 0 },
          { atMs: tSolid, value: 1, ease: "ease-out" },
          { atMs: tOut, value: 1 },
          { atMs: silenceAt, value: 0, ease: "ease-in" },
        ],
      },
    });
  });

  const hlStart = Math.max(40, Math.round(silenceAt * 0.16));
  const hlMid = Math.max(hlStart + 60, Math.round(silenceAt * 0.45));
  layers.push({
    id: "poem-hairline",
    kind: "shape",
    shape: "rect",
    role: "effect",
    space: "screen",
    anchorX: 0.5,
    anchorY: 0.5,
    x: CX,
    y: CY + 32,
    width: 120,
    height: 1,
    color: "#93c5fd",
    endMs: silenceAt,
    opacity: 0,
    keys: {
      opacity: [{ atMs: hlStart, value: 0 }, { atMs: hlMid, value: 0.55 }, { atMs: silenceAt, value: 0 }],
      scaleX: [{ atMs: hlStart, value: 0.1 }, { atMs: hlMid, value: 1, ease: "ease-out" }],
    },
  });

  // 후반부: 고속 + 초고속 2겹 수직 스피드라인
  layers.push(
    {
      id: "drop-speed-1",
      kind: "particles",
      role: "effect",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      color: "#60a5fa",
      blend: "lighter",
      opacity: 0.55,
      startMs: dropAt,
      particles: { preset: "rain", count: 64, seed: 88, speed: 680, size: 1.2 },
    },
    {
      id: "drop-speed-2",
      kind: "particles",
      role: "effect",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      color: "#e0f2fe",
      blend: "lighter",
      opacity: 0.78,
      startMs: dropAt,
      particles: { preset: "rain", count: 38, seed: 131, speed: 1050, size: 1.8 },
    },
  );

  // 추락 실루엣 + 2겹 잔상(Afterimage)
  const rid = input.resourceId?.trim();
  if (rid && hasOpeningImage(project, rid)) {
    [
      { id: "drop-ghost-2", lag: 90, op: 0.24, tint: "#38bdf8" },
      { id: "drop-ghost-1", lag: 45, op: 0.45, tint: "#7dd3fc" },
      { id: "drop-figure", lag: 0, op: 0.96, tint: "#f0f9ff" },
    ].forEach((g) => {
      const s = dropAt + g.lag;
      const e = Math.min(durationMs, flashPeak + g.lag);
      if (e <= s) return;
      layers.push({
        id: g.id,
        kind: "image",
        role: "actor",
        space: "screen",
        resourceId: rid,
        anchorX: 0.5,
        anchorY: 0.5,
        x: CX,
        y: -40,
        width: 80,
        height: 80,
        sampling: "nearest",
        opacity: g.op,
        tint: { color: g.tint, amount: g.lag > 0 ? 0.9 : 0.48 },
        startMs: s,
        endMs: Math.min(durationMs, e + 120),
        keys: {
          y: [{ atMs: s, value: -34 }, { atMs: e, value: STAGE_H + 46, ease: "ease-in" }],
          rotation: [{ atMs: s, value: -16 }, { atMs: e, value: 28, ease: "ease-in" }],
        },
      });
    });
  } else {
    layers.push({
      id: "drop-star",
      kind: "glow",
      role: "effect",
      space: "screen",
      anchorX: 0.5,
      anchorY: 0.5,
      x: CX,
      y: -20,
      width: 96,
      height: 96,
      color: "#bae6fd",
      blend: "lighter",
      opacity: 0.95,
      startMs: dropAt,
      endMs: flashPeak + 150,
      glow: { inner: 0.35 },
      keys: { y: [{ atMs: dropAt, value: -20 }, { atMs: flashPeak, value: STAGE_H + 30, ease: "ease-in" }] },
    });
  }

  // 착지 충격파 링 + 백색 섬광 + 타이틀 맥동 글로우
  const ringEnd = Math.min(durationMs, flashPeak + 750);
  layers.push(
    {
      id: "drop-shock-ring",
      kind: "shape",
      shape: "ellipse",
      role: "effect",
      space: "screen",
      anchorX: 0.5,
      anchorY: 0.5,
      x: CX,
      y: CY,
      width: 120,
      height: 120,
      color: "#93c5fd",
      blend: "lighter",
      startMs: flashPeak,
      endMs: ringEnd,
      opacity: 0.65,
      keys: {
        scaleX: [{ atMs: flashPeak, value: 0.2 }, { atMs: ringEnd, value: 3.4, ease: "ease-out" }],
        scaleY: [{ atMs: flashPeak, value: 0.2 }, { atMs: ringEnd, value: 3.4, ease: "ease-out" }],
        opacity: [{ atMs: flashPeak, value: 0.65 }, { atMs: ringEnd, value: 0, ease: "ease-out" }],
      },
    },
    {
      id: "drop-title-glow",
      kind: "glow",
      role: "effect",
      space: "screen",
      anchorX: 0.5,
      anchorY: 0.5,
      x: CX,
      y: CY,
      width: 310,
      height: 120,
      color: "#7dd3fc",
      blend: "lighter",
      startMs: flashPeak,
      opacity: 0.32,
      glow: { inner: 0.12, pulse: { hz: 0.6, amount: 0.22, pattern: "pulse", seed: 19 } },
    },
    {
      id: "drop-flash",
      kind: "shape",
      shape: "rect",
      role: "effect",
      space: "screen",
      anchorX: 0,
      anchorY: 0,
      x: 0,
      y: 0,
      width: STAGE_W,
      height: STAGE_H,
      color: "#ffffff",
      blend: "lighter",
      opacity: 0,
      keys: {
        opacity: [
          { atMs: 0, value: 0 },
          { atMs: Math.max(1, flashPeak - 110), value: 0 },
          { atMs: flashPeak, value: 0.96, ease: "ease-out" },
          { atMs: Math.min(durationMs, flashPeak + 480), value: 0, ease: "ease-in" },
        ],
      },
    },
  );

  const finalTitle = input.title?.trim() || project.system.titleScreen?.title || project.meta.title || "ABYSS STAR";
  layers.push({
    id: "drop-title",
    kind: "text",
    role: "credit",
    space: "screen",
    anchorX: 0.5,
    anchorY: 0.5,
    x: CX,
    y: CY,
    width: STAGE_W - 64,
    height: 44,
    text: finalTitle,
    color: "#f8fafc",
    typography: { fontSize: 29, align: "center", weight: 800, style: "neon" },
    startMs: flashPeak,
    opacity: 0,
    keys: {
      opacity: [{ atMs: flashPeak, value: 0 }, { atMs: Math.min(durationMs, flashPeak + 240), value: 1, ease: "ease-out" }],
      scaleX: [{ atMs: flashPeak, value: 1.24 }, { atMs: Math.min(durationMs, flashPeak + 380), value: 1, ease: "back-out" }],
      scaleY: [{ atMs: flashPeak, value: 1.24 }, { atMs: Math.min(durationMs, flashPeak + 380), value: 1, ease: "back-out" }],
    },
  });

  return {
    layers,
    background: "#04050a",
    defaultFx: ["dust"],
    vignette: 0.65,
    suppressTitleOverlay: true,
    shakeAtMs: flashPeak,
  };
}

export function buildExtendedDirectorTemplate(
  project: Project,
  input: ExtendedTemplateShotInput,
  durationMs: number,
  beatMs: number,
): ExtendedTemplateResult {
  switch (input.template) {
    case "tactical-map": return buildTacticalMap(project, input, durationMs);
    case "stained-glass": return buildStainedGlass(project, input, durationMs);
    case "crt-terminal": return buildCrtTerminal(input, durationMs);
    case "long-march": return buildLongMarch(project, input, durationMs);
    case "shadow-puppet": return buildShadowPuppet(project, input, durationMs);
    case "sketchbook": return buildSketchbook(project, input, durationMs);
    case "popup-collage": return buildPopupCollage(project, input, durationMs, beatMs);
    case "poem-drop": return buildPoemDrop(project, input, durationMs);
  }
}
