// 60종 오프닝 라이브러리 Part 1 — 15~37번 (23종)
// 시네마틱(15~19) · 신화/예술(20~26) · 그래픽/팝아트(27~33) · 다이아제틱/SF 전반(34~37)
import type { AnimaticLayer } from "@/project/openingAnimatic";
import type { Project } from "@/project/types";
import { hasOpeningImage } from "./cinematicTools";
import type { ExtendedTemplateResult, ExtendedTemplateShotInput } from "./openingExtendedTemplates";

const W = 480;
const H = 270;
const CX = W / 2;
const CY = H / 2;

export const LIBRARY_PART1_TEMPLATES = [
  "clockwork-gears",
  "vertical-ascent",
  "underwater-descent",
  "train-window",
  "campfire-cosmos",
  "sumi-ink-scroll",
  "tarot-spread",
  "constellation-draw",
  "woodcut-fable",
  "mosaic-tiles",
  "ukiyo-waves",
  "alchemy-circle",
  "saul-bass-noir",
  "newspaper-montage",
  "polaroid-memory",
  "film-strip-reel",
  "duotone-clash",
  "wanted-bounty",
  "neon-billboard",
  "blueprint-spec",
  "radar-sonar",
  "cctv-quad",
  "cassette-deck",
] as const;
export type LibraryPart1Template = (typeof LIBRARY_PART1_TEMPLATES)[number];

export type LibraryShotInput = Omit<ExtendedTemplateShotInput, "template"> & {
  readonly template: string;
  readonly labels?: readonly string[];
  readonly captions?: readonly string[];
};

function hasImg(project: Project, id: string | undefined): id is string {
  return !!(id?.trim() && hasOpeningImage(project, id.trim()));
}
function gearSpokes(cx: number, cy: number, r: number, count: number): [number, number][] {
  const pts: [number, number][] = [];
  for (let i = 0; i < count; i += 1) {
    const a = (i / count) * Math.PI * 2;
    pts.push([Math.round(cx + Math.cos(a) * r), Math.round(cy + Math.sin(a) * r)]);
    pts.push([cx, cy]);
  }
  return pts;
}

export function buildLibraryPart1(
  project: Project,
  input: LibraryShotInput,
  d: number,
  beatMs: number,
): ExtendedTemplateResult | undefined {
  const title = input.title?.trim() || project.system.titleScreen?.title || project.meta.title || "CHRONO TALE";
  const sub = input.subtitle?.trim();
  const bgImg = (id: string, extra: Partial<AnimaticLayer> = {}): AnimaticLayer => ({
    id: `lib-bg-${id}`, kind: "image", role: "background", resourceId: id,
    anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: Math.round(W * 1.14), height: Math.round(H * 1.14),
    sampling: "linear", ...extra,
  });

  switch (input.template as LibraryPart1Template) {
    // 15. 크로노 트리거식 회전 톱니바퀴 · 진자
    case "clockwork-gears": {
      const layers: AnimaticLayer[] = [];
      if (hasImg(project, input.resourceId)) layers.push(bgImg(input.resourceId.trim(), { opacity: 0.35 }));
      const gears = [
        { id: "g1", x: 144, y: 142, r: 96, col: "#d97706", dir: 1 },
        { id: "g2", x: 294, y: 108, r: 68, col: "#f59e0b", dir: -1.4 },
        { id: "g3", x: 348, y: 190, r: 52, col: "#fbbf24", dir: 1.8 },
      ];
      for (const g of gears) {
        layers.push(
          {
            id: `cw-ring-${g.id}`, kind: "shape", shape: "ring", role: "effect", space: "screen",
            anchorX: 0.5, anchorY: 0.5, x: g.x, y: g.y, width: g.r * 2, height: g.r * 2,
            color: g.col, outline: { color: g.col, width: 6 }, opacity: 0.85,
            keys: { rotation: [{ atMs: 0, value: 0 }, { atMs: d, value: 180 * g.dir }] },
          },
          {
            id: `cw-sp-${g.id}`, kind: "path", role: "effect", space: "screen",
            anchorX: 0.5, anchorY: 0.5, x: g.x, y: g.y, width: g.r * 2, height: g.r * 2,
            color: g.col, opacity: 0.72,
            path: { points: gearSpokes(g.r, g.r, g.r - 4, 8), lineWidth: 3 },
            keys: { rotation: [{ atMs: 0, value: 0 }, { atMs: d, value: 180 * g.dir }] },
          },
        );
      }
      // 흔들리는 황금 시계추
      layers.push({
        id: "cw-pendulum", kind: "shape", shape: "rect", role: "prop", space: "screen",
        anchorX: 0.5, anchorY: 0, x: CX, y: 26, width: 4, height: 184, color: "#fef3c7",
        keys: {
          rotation: [
            { atMs: 0, value: -18 }, { atMs: Math.round(d * 0.25), value: 18, ease: "ease-in-out" },
            { atMs: Math.round(d * 0.5), value: -18, ease: "ease-in-out" },
            { atMs: Math.round(d * 0.75), value: 18, ease: "ease-in-out" }, { atMs: d, value: -14, ease: "ease-in-out" },
          ],
        },
      });
      return { layers, background: "#140e08", defaultFx: ["dust"], vignette: 0.52, grain: 0.05 };
    }

    // 16. 수직 크레인 상승 (탑·마천루 훑어 올리기)
    case "vertical-ascent": {
      const layers: AnimaticLayer[] = [];
      if (hasImg(project, input.resourceId)) {
        layers.push({
          id: "va-bg", kind: "image", role: "background", space: "screen", resourceId: input.resourceId.trim(),
          anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: Math.round(W * 1.15), height: Math.round(H * 1.48),
          sampling: "linear",
          keys: { y: [{ atMs: 0, value: CY - 54 }, { atMs: d, value: CY + 54, ease: "ease-in-out" }] },
        });
      }
      layers.push(
        {
          id: "va-pillar-l", kind: "shape", shape: "rect", role: "foreground", space: "screen",
          anchorX: 0, anchorY: 0, x: 0, y: 0, width: 32, height: H, color: "#080c16", opacity: 0.82,
        },
        {
          id: "va-pillar-r", kind: "shape", shape: "rect", role: "foreground", space: "screen",
          anchorX: 0, anchorY: 0, x: W - 32, y: 0, width: 32, height: H, color: "#080c16", opacity: 0.82,
        },
        {
          id: "va-glow-top", kind: "glow", role: "effect", space: "screen",
          anchorX: 0.5, anchorY: 0.5, x: CX, y: 42, width: 320, height: 140, color: "#93c5fd",
          blend: "lighter", opacity: 0.36, glow: { inner: 0.14, pulse: { hz: 0.5, amount: 0.2, pattern: "pulse", seed: 7 } },
        },
      );
      return { layers, background: "#090f1d", defaultFx: ["dust"], vignette: 0.45 };
    }

    // 17. 심해 잠수정 하강 (BioShock 스타일)
    case "underwater-descent": {
      const layers: AnimaticLayer[] = [];
      if (hasImg(project, input.resourceId)) layers.push(bgImg(input.resourceId.trim(), { opacity: 0.72 }));
      layers.push(
        { id: "uw-tint", kind: "shape", shape: "rect", role: "effect", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: H, color: "#0c4a6e", blend: "multiply", opacity: 0.52 },
        { id: "uw-bubbles", kind: "particles", role: "effect", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: H, color: "#bae6fd", blend: "lighter", opacity: 0.75, particles: { preset: "dust", count: 54, seed: 44, speed: 46, size: 2.6 } },
        { id: "uw-porthole", kind: "shape", shape: "ring", role: "foreground", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: 256, height: 256, color: "#334155", outline: { color: "#1e293b", width: 16 }, opacity: 0.9 },
        { id: "uw-depth", kind: "text", role: "credit", space: "screen", anchorX: 0, anchorY: 0, x: 24, y: 40, width: 180, height: 20, text: "DEPTH :: -1,420m", color: "#7dd3fc", typography: { fontSize: 10.5, align: "left", weight: 700, style: "neon", typewriterMs: 1200 } },
      );
      return { layers, background: "#041a2b", defaultFx: [], vignette: 0.68 };
    }

    // 18. 달리는 열차 차창 (스피릿페어러 / 야간열차)
    case "train-window": {
      const layers: AnimaticLayer[] = [];
      if (hasImg(project, input.resourceId)) {
        layers.push({
          id: "tr-scenery", kind: "image", role: "background", space: "screen", resourceId: input.resourceId.trim(),
          anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: Math.round(W * 1.4), height: H, sampling: "linear",
          keys: { x: [{ atMs: 0, value: CX + 72 }, { atMs: d, value: CX - 72, ease: "linear" }] },
        });
      }
      // 빠르게 스치는 전신주 기둥 4회
      for (let i = 0; i < 4; i += 1) {
        const s = Math.round((d / 4) * i);
        const e = Math.min(d, s + 320);
        layers.push({
          id: `tr-pole-${i}`, kind: "shape", shape: "rect", role: "effect", space: "screen",
          anchorX: 0.5, anchorY: 0, x: W + 20, y: 0, width: 16, height: H, color: "#05070d", opacity: 0.85,
          startMs: s, endMs: e, keys: { x: [{ atMs: s, value: W + 24 }, { atMs: e, value: -24 }] },
        });
      }
      // 열차 차창 프레임 (상하좌우 + 중앙 기둥)
      layers.push(
        { id: "tr-frame-t", kind: "shape", shape: "rect", role: "foreground", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: 50, color: "#0b0d14" },
        { id: "tr-frame-b", kind: "shape", shape: "rect", role: "foreground", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: H - 56, width: W, height: 56, color: "#0b0d14" },
        { id: "tr-mullion", kind: "shape", shape: "rect", role: "foreground", space: "screen", anchorX: 0.5, anchorY: 0, x: 318, y: 46, width: 12, height: H - 96, color: "#141824" },
        { id: "tr-reflect", kind: "glow", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: 164, y: 126, width: 180, height: 120, color: "#fde68a", blend: "screen", opacity: 0.16, glow: { inner: 0.1 } },
      );
      return { layers, background: "#080d18", defaultFx: ["dust"], vignette: 0.44 };
    }

    // 19. 모닥불 야영 + 회전하는 우주 궤도 (Outer Wilds)
    case "campfire-cosmos": {
      const layers: AnimaticLayer[] = [
        { id: "cc-orbit-1", kind: "shape", shape: "ring", role: "background", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: 92, width: 220, height: 84, color: "rgba(186,230,253,0.34)", outline: { color: "rgba(186,230,253,0.34)", width: 1.2 }, keys: { rotation: [{ atMs: 0, value: -8 }, { atMs: d, value: 14 }] } },
        { id: "cc-orbit-2", kind: "shape", shape: "ring", role: "background", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: 92, width: 320, height: 124, color: "rgba(253,224,71,0.28)", outline: { color: "rgba(253,224,71,0.28)", width: 1.2 }, keys: { rotation: [{ atMs: 0, value: 12 }, { atMs: d, value: -10 }] } },
        { id: "cc-planet", kind: "shape", shape: "ellipse", role: "prop", space: "screen", anchorX: 0.5, anchorY: 0.5, x: 326, y: 68, width: 22, height: 22, color: "#38bdf8", outline: { color: "#bae6fd", width: 2 } },
        { id: "cc-hill", kind: "shape", shape: "ellipse", role: "foreground", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: H + 34, width: 540, height: 140, color: "#0b0e18" },
        { id: "cc-fire-glow", kind: "glow", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: 214, width: 220, height: 130, color: "#fb923c", blend: "lighter", opacity: 0.72, glow: { inner: 0.24, pulse: { hz: 3.1, amount: 0.28, pattern: "flicker", seed: 19 } } },
        { id: "cc-sparks", kind: "particles", role: "effect", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: H, color: "#fdba74", blend: "lighter", opacity: 0.92, particles: { preset: "sparks", count: 42, seed: 31, speed: 42, size: 2 } },
      ];
      return { layers, background: "#050814", defaultFx: ["stars"], vignette: 0.5 };
    }

    // 20. 한지 수묵 붓터치 + 붉은 낙관 (Okami / Muramasa)
    case "sumi-ink-scroll": {
      const layers: AnimaticLayer[] = [];
      if (hasImg(project, input.resourceId)) {
        layers.push(bgImg(input.resourceId.trim(), { opacity: 0.55, tint: { color: "#1c1917", amount: 0.72 } }));
      }
      const stampAt = Math.round(d * 0.58);
      layers.push(
        { id: "sm-stroke-1", kind: "path", role: "effect", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: H, color: "#111111", path: { points: [[34, 178], [136, 118], [248, 152], [358, 96], [446, 134]], lineWidth: 18, smooth: true, drawMs: Math.round(d * 0.45) }, opacity: 0.78 },
        { id: "sm-title", kind: "text", role: "credit", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY - 6, width: 340, height: 48, text: title, color: "#111111", typography: { fontSize: 28, align: "center", weight: 900, style: "ink" } },
        { id: "sm-seal-box", kind: "shape", shape: "rect", role: "prop", space: "screen", anchorX: 0.5, anchorY: 0.5, x: 386, y: 174, width: 34, height: 34, color: "#b91c1c", outline: { color: "#7f1d1d", width: 2 }, startMs: stampAt, keys: { scaleX: [{ atMs: stampAt, value: 1.7 }, { atMs: Math.min(d, stampAt + 180), value: 1, ease: "back-out" }], scaleY: [{ atMs: stampAt, value: 1.7 }, { atMs: Math.min(d, stampAt + 180), value: 1, ease: "back-out" }] } },
        { id: "sm-seal-txt", kind: "text", role: "credit", space: "screen", anchorX: 0.5, anchorY: 0.5, x: 386, y: 174, width: 32, height: 22, text: "印", color: "#fef2f2", typography: { fontSize: 16, align: "center", weight: 900, style: "ink" }, startMs: stampAt },
      );
      return { layers, background: "#f4ede0", defaultFx: ["petals"], paper: { kind: "hanji", opacity: 0.65 }, vignette: 0.36, suppressTitleOverlay: true, shakeAtMs: stampAt };
    }

    // 21. 타로 카드 3장 순차 뒤집힘 (Persona Arcana)
    case "tarot-spread": {
      const cards = [
        { x: 118, num: "0", name: "THE FOOL", col: "#38bdf8", rid: input.resourceId },
        { x: 240, num: "XVI", name: "THE TOWER", col: "#f43f5e", rid: input.afterResourceId ?? input.resourceId },
        { x: 362, num: "XVII", name: "THE STAR", col: "#fbbf24", rid: input.foregroundResourceId ?? input.resourceId },
      ];
      const layers: AnimaticLayer[] = [];
      cards.forEach((c, i) => {
        const s = 260 + i * Math.min(520, Math.round(beatMs * 0.7));
        const flipMid = Math.min(d - 200, s + 220);
        const flipEnd = Math.min(d - 50, s + 440);
        layers.push(
          { id: `tr-c-${i}`, kind: "shape", shape: "rect", role: "prop", space: "screen", anchorX: 0.5, anchorY: 0.5, x: c.x, y: CY, width: 92, height: 148, color: "#151226", outline: { color: "#e5c17d", width: 2.5 }, startMs: s, keys: { scaleX: [{ atMs: s, value: 0.05 }, { atMs: flipMid, value: 0.08 }, { atMs: flipEnd, value: 1, ease: "back-out" }] } },
          { id: `tr-dia-${i}`, kind: "shape", shape: "diamond", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: c.x, y: CY - 8, width: 48, height: 68, color: c.col, outline: { color: "#fef3c7", width: 1.5 }, startMs: flipMid, opacity: 0.88 },
          { id: `tr-num-${i}`, kind: "text", role: "credit", space: "screen", anchorX: 0.5, anchorY: 0.5, x: c.x, y: CY - 58, width: 82, height: 16, text: c.num, color: "#fde68a", typography: { fontSize: 10, align: "center", weight: 700 }, startMs: flipMid },
          { id: `tr-nm-${i}`, kind: "text", role: "credit", space: "screen", anchorX: 0.5, anchorY: 0.5, x: c.x, y: CY + 56, width: 84, height: 16, text: c.name, color: "#f8fafc", typography: { fontSize: 9.5, align: "center", weight: 800 }, startMs: flipMid },
        );
        if (hasImg(project, c.rid)) {
          layers.push({ id: `tr-im-${i}`, kind: "image", role: "foreground", space: "screen", resourceId: c.rid.trim(), anchorX: 0.5, anchorY: 0.5, x: c.x, y: CY - 6, width: 64, height: 64, sampling: "nearest", startMs: flipMid, opacity: 0.95 });
        }
      });
      return { layers, background: "#0b0816", defaultFx: ["stars", "dust"], vignette: 0.54 };
    }

    // 22. 밤하늘 별자리 황금선 연결
    case "constellation-draw": {
      const pts: [number, number][] = [[92, 166], [156, 94], [228, 122], [298, 72], [362, 134], [326, 188], [228, 122]];
      const layers: AnimaticLayer[] = [
        { id: "cs-path", kind: "path", role: "effect", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: H, color: "#fde047", path: { points: pts, lineWidth: 2, drawMs: Math.round(d * 0.65) } },
        ...pts.slice(0, 6).map(([px, py], i): AnimaticLayer => ({
          id: `cs-star-${i}`, kind: "glow", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: px, y: py, width: 26, height: 26, color: "#fef9c3", blend: "lighter", opacity: 0.95, startMs: Math.round((d * 0.6 / 6) * i), glow: { inner: 0.35, pulse: { hz: 1.2, amount: 0.3, pattern: "pulse", seed: 10 + i } },
        })),
      ];
      return { layers, background: "#050a1c", defaultFx: ["stars", "meteors"], vignette: 0.45 };
    }

    // 23. 목판화 우화 (Darkest Dungeon / Pentiment)
    case "woodcut-fable": {
      const layers: AnimaticLayer[] = [];
      if (hasImg(project, input.resourceId)) layers.push(bgImg(input.resourceId.trim(), { tint: { color: "#1c1917", amount: 0.82 }, opacity: 0.88 }));
      layers.push(
        { id: "wc-accent", kind: "shape", shape: "rect", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: 320, height: 150, color: "rgba(18,14,10,0.68)", outline: { color: "#e7d5b5", width: 2.5 } },
        { id: "wc-red-line", kind: "shape", shape: "rect", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY + 12, width: 220, height: 2.5, color: "#b91c1c" },
        { id: "wc-title", kind: "text", role: "credit", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY - 16, width: 290, height: 40, text: title, color: "#f5ebd6", typography: { fontSize: 22, align: "center", weight: 800 } },
      );
      if (sub) layers.push({ id: "wc-sub", kind: "text", role: "credit", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY + 36, width: 280, height: 22, text: sub, color: "#fca5a5", typography: { fontSize: 11, align: "center", weight: 700 } });
      return { layers, background: "#14100d", defaultFx: ["dust"], paper: { kind: "woodcut", opacity: 0.62 }, grain: 0.1, vignette: 0.65, suppressTitleOverlay: true };
    }

    // 24. 고대 유적 모자이크 타일 복원
    case "mosaic-tiles": {
      const layers: AnimaticLayer[] = [];
      const cols = 4, rows = 2, tw = 96, th = 76, ox = 48, oy = 58;
      const palette = ["#1e3a5f", "#7c2d12", "#14532d", "#581c87", "#78350f", "#1e40af", "#881337", "#115e59"];
      for (let r = 0; r < rows; r += 1) {
        for (let c = 0; c < cols; c += 1) {
          const idx = r * cols + c;
          const s = idx * 240;
          const e = Math.min(d, s + 320);
          layers.push({
            id: `ms-t-${idx}`, kind: "shape", shape: "rect", role: "background", space: "screen",
            anchorX: 0.5, anchorY: 0.5, x: ox + c * tw + tw / 2, y: oy + r * th + th / 2, width: tw - 6, height: th - 6,
            color: palette[idx % palette.length], outline: { color: "#d4af6e", width: 2 }, startMs: s, opacity: 0,
            keys: { opacity: [{ atMs: s, value: 0 }, { atMs: e, value: 0.92, ease: "ease-out" }], scaleX: [{ atMs: s, value: 0.7 }, { atMs: e, value: 1, ease: "back-out" }], scaleY: [{ atMs: s, value: 0.7 }, { atMs: e, value: 1, ease: "back-out" }] },
          });
        }
      }
      if (hasImg(project, input.resourceId)) layers.push(bgImg(input.resourceId.trim(), { opacity: 0.42, blend: "screen" }));
      return { layers, background: "#1a140f", defaultFx: ["dust"], paper: { kind: "parchment", opacity: 0.35 }, vignette: 0.48 };
    }

    // 25. 우키요에 파도 + 붉은 태양 (에도 활극 / 무협)
    case "ukiyo-waves": {
      const layers: AnimaticLayer[] = [
        { id: "uk-sun", kind: "shape", shape: "ellipse", role: "background", space: "screen", anchorX: 0.5, anchorY: 0.5, x: 332, y: 102, width: 96, height: 96, color: "#dc2626", opacity: 0.92 },
        { id: "uk-wave-1", kind: "path", role: "foreground", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: H, color: "#fef3c7", path: { points: [[0, 210], [80, 152], [176, 198], [284, 146], [392, 194], [480, 162], [480, 270], [0, 270]], lineWidth: 3, smooth: true, closed: true, fillColor: "#1e3a5f" }, keys: { x: [{ atMs: 0, value: -16 }, { atMs: d, value: 16, ease: "ease-in-out" }] } },
        { id: "uk-wave-2", kind: "path", role: "foreground", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: H, color: "#e0f2fe", path: { points: [[0, 232], [110, 186], [230, 224], [350, 182], [480, 220], [480, 270], [0, 270]], lineWidth: 2.5, smooth: true, closed: true, fillColor: "#0f2342" }, keys: { x: [{ atMs: 0, value: 18 }, { atMs: d, value: -18, ease: "ease-in-out" }] } },
      ];
      return { layers, background: "#efe5cf", defaultFx: ["petals"], paper: { kind: "hanji", opacity: 0.48 }, vignette: 0.36 };
    }

    // 26. 연금술 / 마법진 회전 + 에너지 폭주
    case "alchemy-circle": {
      const layers: AnimaticLayer[] = [
        { id: "al-outer", kind: "shape", shape: "ring", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: 196, height: 196, color: "#38bdf8", outline: { color: "#38bdf8", width: 2.5 }, keys: { rotation: [{ atMs: 0, value: 0 }, { atMs: d, value: 180 }] } },
        { id: "al-inner", kind: "shape", shape: "ring", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: 132, height: 132, color: "#a78bfa", outline: { color: "#a78bfa", width: 2 }, keys: { rotation: [{ atMs: 0, value: 0 }, { atMs: d, value: -240 }] } },
        { id: "al-dia-1", kind: "shape", shape: "diamond", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: 164, height: 164, color: "rgba(56,189,248,0.12)", outline: { color: "#7dd3fc", width: 2 }, keys: { rotation: [{ atMs: 0, value: 0 }, { atMs: d, value: 120 }] } },
        { id: "al-dia-2", kind: "shape", shape: "diamond", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: 164, height: 164, color: "rgba(167,139,250,0.12)", outline: { color: "#c4b5fd", width: 2 }, keys: { rotation: [{ atMs: 0, value: 45 }, { atMs: d, value: -75 }] } },
        { id: "al-core", kind: "glow", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: 160, height: 160, color: "#38bdf8", blend: "lighter", opacity: 0.65, glow: { inner: 0.2, pulse: { hz: 1.5, amount: 0.35, pattern: "pulse", seed: 27 } } },
      ];
      return { layers, background: "#070918", defaultFx: ["sparks"], vignette: 0.52 };
    }

    // 27. 사울 배스 · 카우보이 비밥 기하 컷아웃 느와르
    case "saul-bass-noir": {
      const layers: AnimaticLayer[] = [
        { id: "sb-red", kind: "shape", shape: "rect", role: "background", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: H, color: "#dc2626", clip: { kind: "polygon", points: [[0, 0], [310, 0], [184, H], [0, H]] } },
        { id: "sb-white", kind: "shape", shape: "rect", role: "background", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: H, color: "#f8fafc", clip: { kind: "polygon", points: [[318, 0], [352, 0], [226, H], [192, H]] } },
        { id: "sb-title", kind: "text", role: "credit", space: "screen", anchorX: 0, anchorY: 0.5, x: 28, y: CY - 14, width: 250, height: 48, rotation: -6, text: title, color: "#0a0a0a", typography: { fontSize: 28, align: "left", weight: 900, style: "ink" }, keys: { x: [{ atMs: 0, value: -80 }, { atMs: 320, value: 28, ease: "back-out" }] } },
      ];
      if (hasImg(project, input.resourceId)) {
        layers.push({ id: "sb-sil", kind: "image", role: "foreground", space: "screen", resourceId: input.resourceId.trim(), anchorX: 0.5, anchorY: 0.5, x: 382, y: CY, width: 164, height: 164, sampling: "nearest", tint: { color: "#f8fafc", amount: 1 } });
      }
      return { layers, background: "#09090b", defaultFx: [], grain: 0.1, vignette: 0.25, suppressTitleOverlay: true };
    }

    // 28. 호외 신문 1면 몽타주
    case "newspaper-montage": {
      const lb = (input.labels ?? []).map((s) => s.trim()).filter(Boolean);
      const caps = (input.captions ?? []).map((s) => s.trim()).filter(Boolean);
      const head0 = lb[0] || caps[0] || `EXTRA! ${title}`;
      const head1 = lb[1] || caps[1] || sub || `${title} — 속보`;
      const head2 = lb[2] || title;
      const papers = [
        { rot: -8, x: 156, y: 124, head: head0, s: 120 },
        { rot: 6, x: 312, y: 144, head: head1, s: Math.round(d * 0.34) },
        { rot: -2, x: CX, y: CY, head: head2, s: Math.round(d * 0.64) },
      ];
      const layers: AnimaticLayer[] = [];
      papers.forEach((p, i) => {
        const settle = Math.min(d, p.s + 260);
        layers.push(
          { id: `np-p-${i}`, kind: "shape", shape: "rect", role: "prop", space: "screen", anchorX: 0.5, anchorY: 0.5, x: p.x, y: p.y, width: 230, height: 146, rotation: p.rot, color: "#ece3cf", outline: { color: "#1c1917", width: 2.5 }, startMs: p.s, keys: { scaleX: [{ atMs: p.s, value: 1.8 }, { atMs: settle, value: 1, ease: "back-out" }], scaleY: [{ atMs: p.s, value: 1.8 }, { atMs: settle, value: 1, ease: "back-out" }] } },
          { id: `np-h-${i}`, kind: "text", role: "credit", space: "screen", anchorX: 0.5, anchorY: 0.5, x: p.x, y: p.y - 36, width: 210, height: 32, rotation: p.rot, text: p.head, color: "#1c1917", typography: { fontSize: 14, align: "center", weight: 900, style: "ink" }, startMs: p.s },
        );
      });
      return { layers, background: "#1b1713", defaultFx: ["dust"], paper: { kind: "newspaper", opacity: 0.45 }, grain: 0.09, vignette: 0.46, suppressTitleOverlay: true, shakeAtMs: Math.round(d * 0.64) };
    }

    // 29. 폴라로이드 회상 사진 3장 셔터 현상
    case "polaroid-memory": {
      const lb = (input.labels ?? []).map((s) => s.trim()).filter(Boolean);
      const shots = [
        { x: 118, y: 136, rot: -10, rid: input.resourceId, cap: lb[0] || "기억 01" },
        { x: 242, y: 126, rot: 4, rid: input.afterResourceId ?? input.resourceId, cap: lb[1] || "기억 02" },
        { x: 362, y: 140, rot: 9, rid: input.foregroundResourceId ?? input.resourceId, cap: lb[2] || "기억 03" },
      ];
      const layers: AnimaticLayer[] = [];
      shots.forEach((p, i) => {
        const s = 220 + i * Math.round(d * 0.24);
        const e = Math.min(d, s + 340);
        layers.push(
          { id: `pol-f-${i}`, kind: "shape", shape: "rect", role: "prop", space: "screen", anchorX: 0.5, anchorY: 0.5, x: p.x, y: p.y, width: 116, height: 136, rotation: p.rot, color: "#f8fafc", outline: { color: "#cbd5e1", width: 1.5 }, startMs: s, keys: { y: [{ atMs: s, value: p.y - 36 }, { atMs: e, value: p.y, ease: "back-out" }] } },
          { id: `pol-c-${i}`, kind: "text", role: "credit", space: "screen", anchorX: 0.5, anchorY: 0.5, x: p.x, y: p.y + 52, width: 104, height: 18, rotation: p.rot, text: p.cap, color: "#334155", typography: { fontSize: 10, align: "center", weight: 700, style: "ink" }, startMs: s + 120 },
        );
        if (hasImg(project, p.rid)) {
          layers.push({ id: `pol-i-${i}`, kind: "image", role: "foreground", space: "screen", resourceId: p.rid.trim(), anchorX: 0.5, anchorY: 0.5, x: p.x, y: p.y - 10, width: 102, height: 96, rotation: p.rot, sampling: "linear", startMs: s, opacity: 0, keys: { opacity: [{ atMs: s, value: 0 }, { atMs: Math.min(d, s + 650), value: 1, ease: "ease-out" }] } });
        }
      });
      return { layers, background: "#231a15", defaultFx: ["dust"], vignette: 0.46, grain: 0.06 };
    }

    // 30. 35mm 필름 스프로킷 릴 스크롤
    case "film-strip-reel": {
      const layers: AnimaticLayer[] = [];
      if (hasImg(project, input.resourceId)) {
        layers.push({
          id: "fs-frame", kind: "image", role: "background", space: "screen", resourceId: input.resourceId.trim(),
          anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: 416, height: 234, sampling: "linear",
          keys: { y: [{ atMs: 0, value: CY + 14 }, { atMs: d, value: CY - 14, ease: "linear" }] },
        });
      }
      layers.push({ id: "fs-sepia", kind: "shape", shape: "rect", role: "effect", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: H, color: "#785a32", blend: "multiply", opacity: 0.36 });
      return { layers, background: "#0c0a09", defaultFx: ["dust"], paper: { kind: "film-sprocket", opacity: 0.9 }, grain: 0.14, vignette: 0.55 };
    }

    // 31. 대각선 듀오톤 라이벌 충돌 (격투/대결)
    case "duotone-clash": {
      const layers: AnimaticLayer[] = [
        { id: "dc-l", kind: "shape", shape: "rect", role: "background", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: H, color: "#1d4ed8", clip: { kind: "polygon", points: [[0, 0], [268, 0], [208, H], [0, H]] } },
        { id: "dc-r", kind: "shape", shape: "rect", role: "background", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: H, color: "#b91c1c", clip: { kind: "polygon", points: [[274, 0], [W, 0], [W, H], [214, H]] } },
        { id: "dc-bolt", kind: "path", role: "effect", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: H, color: "#fef08a", path: { points: [[272, 0], [234, 94], [254, 118], [214, 270]], lineWidth: 5, drawMs: 360 } },
      ];
      if (hasImg(project, input.resourceId)) {
        layers.push({ id: "dc-p1", kind: "image", role: "actor", space: "screen", resourceId: input.resourceId.trim(), anchorX: 0.5, anchorY: 0.5, x: 124, y: CY + 12, width: 152, height: 152, sampling: "nearest", outline: { color: "#ffffff", width: 3 }, keys: { x: [{ atMs: 0, value: -40 }, { atMs: 360, value: 124, ease: "back-out" }] } });
      }
      if (hasImg(project, input.afterResourceId)) {
        layers.push({ id: "dc-p2", kind: "image", role: "actor", space: "screen", resourceId: input.afterResourceId.trim(), anchorX: 0.5, anchorY: 0.5, x: 356, y: CY + 12, width: 152, height: 152, sampling: "nearest", outline: { color: "#ffffff", width: 3 }, keys: { x: [{ atMs: 0, value: W + 40 }, { atMs: 360, value: 356, ease: "back-out" }] } });
      }
      return { layers, background: "#09090b", defaultFx: ["sparks"], paper: { kind: "halftone", opacity: 0.32 }, vignette: 0.3, shakeAtMs: 320 };
    }

    // 32. 서부/해적 현상수배 포스터
    case "wanted-bounty": {
      const lb = (input.labels ?? []).map((s) => s.trim()).filter(Boolean);
      const layers: AnimaticLayer[] = [
        { id: "wb-card", kind: "shape", shape: "rect", role: "prop", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: 196, height: 224, color: "#e8d6b3", outline: { color: "#451a03", width: 3 } },
        { id: "wb-head", kind: "text", role: "credit", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: 56, width: 180, height: 28, text: lb[0] || input.stampText || "WANTED", color: "#451a03", typography: { fontSize: 24, align: "center", weight: 900, style: "ink" } },
        { id: "wb-price", kind: "text", role: "credit", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: 214, width: 180, height: 24, text: lb[1] || sub || title, color: "#991b1b", typography: { fontSize: 11.5, align: "center", weight: 800, style: "ink", typewriterMs: 900 } },
      ];
      if (hasImg(project, input.resourceId)) {
        layers.push({ id: "wb-mug", kind: "image", role: "foreground", space: "screen", resourceId: input.resourceId.trim(), anchorX: 0.5, anchorY: 0.5, x: CX, y: 134, width: 116, height: 116, sampling: "nearest", outline: { color: "#451a03", width: 2 } });
      }
      return { layers, background: "#2c1b0e", defaultFx: ["dust"], paper: { kind: "parchment", opacity: 0.55 }, vignette: 0.55, suppressTitleOverlay: true };
    }

    // 33. 빗속 사이버펑크 네온 간판 + 젖은 도로 반사
    case "neon-billboard": {
      const layers: AnimaticLayer[] = [
        { id: "nb-sign-box", kind: "shape", shape: "rect", role: "prop", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: 92, width: 280, height: 74, color: "rgba(12, 8, 28, 0.85)", outline: { color: "#ec4899", width: 3 } },
        { id: "nb-title", kind: "text", role: "credit", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: 92, width: 260, height: 42, text: title, color: "#38bdf8", typography: { fontSize: 26, align: "center", weight: 900, style: "neon" } },
        { id: "nb-glow-pink", kind: "glow", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: 92, width: 340, height: 120, color: "#ec4899", blend: "lighter", opacity: 0.45, glow: { inner: 0.14, pulse: { hz: 3.4, amount: 0.35, pattern: "flicker", seed: 12 } } },
        { id: "nb-reflect", kind: "glow", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: 204, width: 280, height: 84, color: "#38bdf8", blend: "lighter", opacity: 0.32, glow: { inner: 0.1 } },
      ];
      return { layers, background: "#070512", defaultFx: ["rain"], ground: { horizonY: 148, colorA: "#1c1033", colorB: "#070512", fogColor: "#140826", speed: 1.6, style: "grid" }, scanlines: { opacity: 0.22, step: 3, glitch: 0.28 }, vignette: 0.48, suppressTitleOverlay: true };
    }

    // 34. 청사진 기체/유물 설계도 (메카·스팀펑크)
    case "blueprint-spec": {
      const lb = (input.labels ?? []).map((s) => s.trim()).filter(Boolean);
      const specText = lb.length ? lb.join("\n") : `SPEC // ${title}\n${sub || "UNIT ARCHIVE"}`;
      const layers: AnimaticLayer[] = [
        { id: "bp-frame", kind: "path", role: "effect", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: H, color: "#bfdbfe", path: { points: [[42, 46], [286, 46], [286, 212], [42, 212], [42, 46]], lineWidth: 1.6, drawMs: 900 } },
        { id: "bp-dim", kind: "path", role: "effect", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: H, color: "#93c5fd", path: { points: [[308, 72], [442, 72], [442, 192]], lineWidth: 1.4, dash: [4, 4], arrowHead: true, drawMs: 1100 } },
        { id: "bp-spec", kind: "text", role: "credit", space: "screen", anchorX: 0, anchorY: 0, x: 306, y: 84, width: 150, height: 110, text: specText, color: "#dbeafe", typography: { fontSize: 10.5, align: "left", weight: 700, style: "neon", typewriterMs: 1400 } },
      ];
      if (hasImg(project, input.resourceId)) {
        layers.push({ id: "bp-unit", kind: "image", role: "foreground", space: "screen", resourceId: input.resourceId.trim(), anchorX: 0.5, anchorY: 0.5, x: 164, y: 130, width: 140, height: 140, sampling: "nearest", tint: { color: "#e0f2fe", amount: 0.85 }, outline: { color: "#60a5fa", width: 1.5 } });
      }
      return { layers, background: "#0c234a", defaultFx: [], paper: { kind: "blueprint", opacity: 0.8 }, vignette: 0.42, suppressTitleOverlay: true };
    }

    // 35. 녹색 회전 레이더 소나 + 적 블립
    case "radar-sonar": {
      const lb = (input.labels ?? []).map((s) => s.trim()).filter(Boolean);
      const layers: AnimaticLayer[] = [
        { id: "rd-sweep", kind: "path", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: 240, height: 240, color: "#34d399", path: { points: [[120, 120], [120, 4]], lineWidth: 3 }, keys: { rotation: [{ atMs: 0, value: 0 }, { atMs: d, value: 720 }] } },
        { id: "rd-blip-1", kind: "glow", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: 294, y: 98, width: 26, height: 26, color: "#ef4444", blend: "lighter", opacity: 0.95, glow: { inner: 0.3, pulse: { hz: 2.2, amount: 0.65, pattern: "pulse", seed: 5 } } },
        { id: "rd-blip-2", kind: "glow", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: 174, y: 164, width: 22, height: 22, color: "#34d399", blend: "lighter", opacity: 0.9, glow: { inner: 0.3, pulse: { hz: 1.6, amount: 0.6, pattern: "pulse", seed: 11 } } },
        { id: "rd-txt", kind: "text", role: "credit", space: "screen", anchorX: 0, anchorY: 0, x: 22, y: 38, width: 210, height: 24, text: lb[0] || "SCAN ACTIVE · 2 CONTACTS", color: "#34d399", typography: { fontSize: 10.5, align: "left", weight: 700, style: "neon", typewriterMs: 1000 } },
      ];
      return { layers, background: "#03120b", defaultFx: [], paper: { kind: "radar", opacity: 0.72 }, scanlines: { opacity: 0.3, step: 3, glitch: 0.2, tint: "#10b981" }, vignette: 0.56, suppressTitleOverlay: true };
    }

    // 36. 4분할 CCTV 감시카메라 (호러·잠입)
    case "cctv-quad": {
      const lb = (input.labels ?? []).map((s) => s.trim()).filter(Boolean);
      const cams = [
        { x: 16, y: 36, label: lb[0] || "CAM-01", rid: input.resourceId },
        { x: 246, y: 36, label: lb[1] || "CAM-02", rid: input.afterResourceId ?? input.resourceId },
        { x: 16, y: 138, label: lb[2] || "CAM-03", rid: input.foregroundResourceId ?? input.resourceId },
        { x: 246, y: 138, label: lb[3] || "CAM-04 · [SIGNAL LOST]", rid: undefined },
      ];
      const layers: AnimaticLayer[] = [];
      cams.forEach((c, i) => {
        const cw = 218, ch = 94;
        layers.push({ id: `cc-box-${i}`, kind: "shape", shape: "rect", role: "background", space: "screen", anchorX: 0, anchorY: 0, x: c.x, y: c.y, width: cw, height: ch, color: i === 3 ? "#18080a" : "#0b1116", outline: { color: i === 3 ? "#ef4444" : "#475569", width: 1.5 } });
        if (hasImg(project, c.rid)) {
          layers.push({ id: `cc-img-${i}`, kind: "image", role: "foreground", space: "screen", resourceId: c.rid.trim(), anchorX: 0, anchorY: 0, x: c.x, y: c.y, width: cw, height: ch, sampling: "linear", opacity: 0.72, clip: { kind: "rect", x: c.x, y: c.y, width: cw, height: ch }, keys: { x: [{ atMs: 0, value: c.x }, { atMs: d, value: c.x - (i % 2 === 0 ? 8 : -8), ease: "ease-in-out" }] } });
        }
        layers.push({ id: `cc-rec-${i}`, kind: "shape", shape: "ellipse", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: c.x + cw - 12, y: c.y + 12, width: 6, height: 6, color: i === 3 ? "#f87171" : "#22c55e", keys: { opacity: [{ atMs: 0, value: 1 }, { atMs: Math.round(d * 0.33), value: 0.2 }, { atMs: Math.round(d * 0.66), value: 1 }, { atMs: d, value: 0.2 }] } });
        layers.push({ id: `cc-lb-${i}`, kind: "text", role: "credit", space: "screen", anchorX: 0, anchorY: 0, x: c.x + 6, y: c.y + 6, width: cw - 24, height: 16, text: c.label, color: i === 3 ? "#f87171" : "#e2e8f0", typography: { fontSize: 9, align: "left", weight: 700, style: "neon" } });
      });
      return { layers, background: "#050709", defaultFx: [], scanlines: { opacity: 0.34, step: 3, glitch: 0.55 }, grain: 0.12, vignette: 0.45, suppressTitleOverlay: true };
    }

    // 37. 80s 카세트 데크 회전 릴 (Katana Zero / Synthwave)
    case "cassette-deck": {
      const layers: AnimaticLayer[] = [
        { id: "cd-body", kind: "shape", shape: "rect", role: "prop", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY - 4, width: 268, height: 156, color: "#1e1b2e", outline: { color: "#f472b6", width: 2.5 } },
        { id: "cd-label", kind: "shape", shape: "rect", role: "prop", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY - 34, width: 232, height: 54, color: "#fef3c7" },
        { id: "cd-title", kind: "text", role: "credit", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY - 34, width: 218, height: 26, text: `SIDE A :: ${title}`, color: "#1e1b2e", typography: { fontSize: 13, align: "center", weight: 900, style: "ink" } },
        { id: "cd-reel-l", kind: "shape", shape: "ring", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: 176, y: CY + 24, width: 46, height: 46, color: "#38bdf8", outline: { color: "#38bdf8", width: 4 }, keys: { rotation: [{ atMs: 0, value: 0 }, { atMs: d, value: 540 }] } },
        { id: "cd-reel-r", kind: "shape", shape: "ring", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: 304, y: CY + 24, width: 46, height: 46, color: "#f472b6", outline: { color: "#f472b6", width: 4 }, keys: { rotation: [{ atMs: 0, value: 0 }, { atMs: d, value: 540 }] } },
      ];
      return { layers, background: "#0b0718", defaultFx: [], ground: { horizonY: 168, colorA: "#3b0764", colorB: "#0b0718", fogColor: "#2e1065", speed: 1.5, style: "grid" }, scanlines: { opacity: 0.26, step: 3, glitch: 0.25 }, vignette: 0.45, suppressTitleOverlay: true };
    }

    default:
      return undefined;
  }
}
