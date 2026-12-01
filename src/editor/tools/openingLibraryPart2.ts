// 60종 오프닝 라이브러리 Part 2 — 38~60번 (23종)
// SF/레트로 후반(38~42) · 호러/심리/추리(43~50) · 모험/감성/액션/무대(51~60)
import type { AnimaticLayer } from "@/project/openingAnimatic";
import type { Project } from "@/project/types";
import { hasOpeningImage } from "./cinematicTools";
import type { ExtendedTemplateResult } from "./openingExtendedTemplates";
import type { LibraryShotInput } from "./openingLibraryPart1";

const W = 480;
const H = 270;
const CX = W / 2;
const CY = H / 2;

export const LIBRARY_PART2_TEMPLATES = [
  "warp-starfield",
  "rpg-boot-1bit",
  "handheld-boot",
  "glitch-corrupt",
  "satellite-zoom",
  "venetian-noir",
  "evidence-board",
  "heartbeat-ecg",
  "flashlight-cone",
  "eye-awakening",
  "broken-mirror",
  "blood-moon-eclipse",
  "rainy-window",
  "blossom-breeze",
  "stage-curtain",
  "horizon-highway",
  "ocean-voyage",
  "season-cycle",
  "sword-slash-reveal",
  "party-lineup",
  "comic-impact",
  "storybook-turn",
  "lantern-festival",
] as const;
export type LibraryPart2Template = (typeof LIBRARY_PART2_TEMPLATES)[number];

function hex(v: string | undefined, fb: string): string {
  return v && /^#(?:[0-9a-f]{3}|[0-9a-f]{6})$/iu.test(v.trim()) ? v.trim() : fb;
}
function hasImg(project: Project, id: string | undefined): id is string {
  return !!(id?.trim() && hasOpeningImage(project, id.trim()));
}

export function buildLibraryPart2(
  project: Project,
  input: LibraryShotInput,
  d: number,
  beatMs: number,
): ExtendedTemplateResult | undefined {
  const title = input.title?.trim() || project.system.titleScreen?.title || project.meta.title || "STAR ODYSSEY";
  const sub = input.subtitle?.trim();
  const ac = hex(input.accentColor, "#38bdf8");

  switch (input.template as LibraryPart2Template) {
    // 38. 하이퍼스페이스 워프 스타필드 (Xenogears / 우주 오페라)
    case "warp-starfield": {
      const layers: AnimaticLayer[] = [
        { id: "ws-glow", kind: "glow", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: 220, height: 220, color: "#38bdf8", blend: "lighter", opacity: 0.45, glow: { inner: 0.18, pulse: { hz: 1.2, amount: 0.3, pattern: "pulse", seed: 13 } } },
        { id: "ws-title", kind: "text", role: "credit", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: 380, height: 46, text: title, color: "#f8fafc", typography: { fontSize: 28, align: "center", weight: 900, style: "neon" }, keys: { scaleX: [{ atMs: 0, value: 0.65 }, { atMs: Math.round(d * 0.45), value: 1.04, ease: "ease-out" }], scaleY: [{ atMs: 0, value: 0.65 }, { atMs: Math.round(d * 0.45), value: 1.04, ease: "ease-out" }] } },
      ];
      return { layers, background: "#030510", defaultFx: [], ground: { horizonY: CY, colorA: "#e0f2fe", colorB: "#38bdf8", speed: 2.8, style: "starfield" }, vignette: 0.45, suppressTitleOverlay: true };
    }

    // 39. 1-Bit 맥/월드 오브 호러 레트로 OS 창
    case "rpg-boot-1bit": {
      const lb = (input.labels ?? []).map((s) => s.trim()).filter(Boolean);
      const layers: AnimaticLayer[] = [
        { id: "os-shadow", kind: "shape", shape: "rect", role: "background", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX + 6, y: CY + 6, width: 300, height: 154, color: "#111111" },
        { id: "os-win", kind: "shape", shape: "rect", role: "prop", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: 300, height: 154, color: "#f4f4f0", outline: { color: "#111111", width: 3 } },
        { id: "os-bar", kind: "shape", shape: "rect", role: "prop", space: "screen", anchorX: 0.5, anchorY: 0, x: CX, y: CY - 77, width: 300, height: 22, color: "#111111" },
        { id: "os-meter", kind: "shape", shape: "rect", role: "effect", space: "screen", anchorX: 0, anchorY: 0.5, x: CX - 110, y: CY + 54, width: 220, height: 8, color: "#111111", keys: { scaleX: [{ atMs: 0, value: 0.05 }, { atMs: Math.round(d * 0.72), value: 1, ease: "ease-out" }] } },
        { id: "os-bar-t", kind: "text", role: "credit", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY - 66, width: 280, height: 16, text: lb[0] || input.stampText || "SYSTEM // BOOT", color: "#f4f4f0", typography: { fontSize: 10.5, align: "center", weight: 800, style: "ink" } },
        { id: "os-body", kind: "text", role: "credit", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY - 2, width: 268, height: 76, text: lb[1] || sub || `${title}\n\n[ Y / N ]`, color: "#111111", typography: { fontSize: 12, align: "center", weight: 700, style: "ink", typewriterMs: Math.min(1400, Math.round(d * 0.65)) } },
      ];
      return { layers, background: "#d4d4ce", defaultFx: [], paper: { kind: "halftone", opacity: 0.42 }, vignette: 0.25, suppressTitleOverlay: true };
    }

    // 40. 휴대용 게임기 LCD 부팅 오마주 (GBA / GameBoy)
    case "handheld-boot": {
      const dropEnd = Math.round(d * 0.42);
      const layers: AnimaticLayer[] = [
        { id: "hb-bezel", kind: "shape", shape: "rect", role: "background", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: 310, height: 184, color: "#1e293b", outline: { color: "#475569", width: 4 } },
        { id: "hb-lcd", kind: "shape", shape: "rect", role: "background", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: 264, height: 144, color: "#9bbc0f", outline: { color: "#0f380f", width: 2 } },
        { id: "hb-logo", kind: "text", role: "credit", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: 244, height: 34, text: title, color: "#0f380f", typography: { fontSize: 21, align: "center", weight: 900, style: "ink" }, clip: { kind: "rect", x: CX - 132, y: CY - 72, width: 264, height: 144 }, keys: { y: [{ atMs: 0, value: CY - 92 }, { atMs: dropEnd, value: CY, ease: "linear" }] } },
        { id: "hb-led", kind: "shape", shape: "ellipse", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: 100, y: CY - 24, width: 8, height: 8, color: "#ef4444", startMs: dropEnd },
      ];
      return { layers, background: "#0f172a", defaultFx: [], scanlines: { opacity: 0.18, step: 2 }, vignette: 0.42, suppressTitleOverlay: true };
    }

    // 41. 평온함 오염 글리치 호러 (Doki Doki / Meta Horror)
    case "glitch-corrupt": {
      const corruptAt = Math.round(d * 0.5);
      const lb = (input.labels ?? []).map((s) => s.trim()).filter(Boolean);
      const calmLine = lb[0] || input.title || "평온한 하루가 시작된다.";
      const errLine = lb[1] || input.stampText || sub || "MEMORY CORRUPTED";
      const layers: AnimaticLayer[] = [];
      if (hasImg(project, input.resourceId)) {
        layers.push({ id: "gc-bg", kind: "image", role: "background", resourceId: input.resourceId.trim(), anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: W, height: H, sampling: "linear" });
      }
      layers.push(
        { id: "gc-calm", kind: "text", role: "credit", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: 340, height: 36, text: calmLine, color: "#ffffff", typography: { fontSize: 16, align: "center", weight: 700 }, endMs: corruptAt },
        { id: "gc-red", kind: "shape", shape: "rect", role: "effect", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: H, color: "#7f1d1d", blend: "multiply", startMs: corruptAt, opacity: 0.72 },
        { id: "gc-err", kind: "text", role: "credit", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: 380, height: 48, text: errLine, color: "#f87171", typography: { fontSize: 22, align: "center", weight: 900, style: "neon" }, startMs: corruptAt, boil: { fps: 14, px: 3.5, seed: 99 } },
      );
      return { layers, background: "#0a0406", defaultFx: [], scanlines: { opacity: 0.34, step: 3, glitch: 0.85, tint: "#ef4444" }, grain: 0.12, vignette: 0.56, suppressTitleOverlay: true, shakeAtMs: corruptAt };
    }

    // 42. 위성 궤도 타깃 락온 3단계 줌인 (현대 첩보/군사)
    case "satellite-zoom": {
      const lb = (input.labels ?? []).map((s) => s.trim()).filter(Boolean);
      const layers: AnimaticLayer[] = [];
      if (hasImg(project, input.resourceId)) {
        layers.push({
          id: "sz-map", kind: "image", role: "background", space: "screen", resourceId: input.resourceId.trim(),
          anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: W, height: H, sampling: "linear",
          keys: {
            scaleX: [{ atMs: 0, value: 1 }, { atMs: Math.round(d * 0.33), value: 1.25, ease: "step" }, { atMs: Math.round(d * 0.66), value: 1.6, ease: "step" }],
            scaleY: [{ atMs: 0, value: 1 }, { atMs: Math.round(d * 0.33), value: 1.25, ease: "step" }, { atMs: Math.round(d * 0.66), value: 1.6, ease: "step" }],
          },
        });
      }
      layers.push(
        { id: "sz-ring", kind: "shape", shape: "ring", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: 136, height: 136, color: "#38bdf8", outline: { color: "#38bdf8", width: 2 }, keys: { scaleX: [{ atMs: 0, value: 1.7 }, { atMs: Math.round(d * 0.66), value: 0.72, ease: "back-out" }], scaleY: [{ atMs: 0, value: 1.7 }, { atMs: Math.round(d * 0.66), value: 0.72, ease: "back-out" }] } },
        { id: "sz-lock", kind: "text", role: "credit", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY + 62, width: 240, height: 22, text: lb[0] || input.stampText || "TARGET LOCKED", color: "#f87171", typography: { fontSize: 10.5, align: "center", weight: 800, style: "neon" }, startMs: Math.round(d * 0.64) },
      );
      return { layers, background: "#040b14", defaultFx: [], paper: { kind: "radar", opacity: 0.45 }, scanlines: { opacity: 0.26, step: 3, glitch: 0.3 }, vignette: 0.52, suppressTitleOverlay: true, shakeAtMs: Math.round(d * 0.66) };
    }

    // 43. 베네치안 블라인드 필름 느와르
    case "venetian-noir": {
      const layers: AnimaticLayer[] = [];
      if (hasImg(project, input.resourceId)) {
        layers.push({ id: "vn-bg", kind: "image", role: "background", space: "screen", resourceId: input.resourceId.trim(), anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: W, height: H, sampling: "linear", tint: { color: "#1e293b", amount: 0.55 } });
      }
      for (let i = 0; i < 8; i += 1) {
        layers.push({ id: `vn-slat-${i}`, kind: "shape", shape: "rect", role: "effect", space: "screen", anchorX: 0, anchorY: 0, x: -20, y: 26 + i * 28, width: W + 40, height: 14, rotation: -4, color: "#040509", opacity: 0.76 });
      }
      return { layers, background: "#080a10", defaultFx: ["dust"], grain: 0.12, vignette: 0.68 };
    }

    // 44. 탐정 증거 보드 + 붉은 수사 실 (Ace Attorney / Detective)
    case "evidence-board": {
      const lb = (input.labels ?? []).map((s) => s.trim()).filter(Boolean);
      const pins: [number, number][] = [[104, 104], [242, 86], [374, 126], [192, 182], [336, 192]];
      const cardImgs = [input.resourceId, input.afterResourceId, input.foregroundResourceId];
      const layers: AnimaticLayer[] = [
        ...pins.map(([px, py], i): AnimaticLayer => ({
          id: `eb-note-${i}`, kind: "shape", shape: "rect", role: "prop", space: "screen", anchorX: 0.5, anchorY: 0.5, x: px, y: py, width: 82, height: 56, rotation: (i % 2 === 0 ? -4 : 5), color: i % 2 === 0 ? "#fef3c7" : "#f1f5f9", outline: { color: "#451a03", width: 1.5 },
        })),
        ...pins.flatMap(([px, py], i): AnimaticLayer[] => {
          const rid = cardImgs[i];
          if (hasImg(project, rid)) {
            return [{ id: `eb-img-${i}`, kind: "image", role: "foreground", space: "screen", resourceId: rid.trim(), anchorX: 0.5, anchorY: 0.5, x: px, y: py + 2, width: 70, height: 42, rotation: (i % 2 === 0 ? -4 : 5), sampling: "linear" }];
          }
          if (lb[i]) {
            return [{ id: `eb-txt-${i}`, kind: "text", role: "credit", space: "screen", anchorX: 0.5, anchorY: 0.5, x: px, y: py + 2, width: 72, height: 34, rotation: (i % 2 === 0 ? -4 : 5), text: lb[i]!, color: "#1c1917", typography: { fontSize: 8.5, align: "center", weight: 700, style: "ink" } }];
          }
          return [];
        }),
        { id: "eb-string", kind: "path", role: "effect", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: H, color: "#dc2626", path: { points: [pins[0]!, pins[1]!, pins[2]!, pins[4]!, pins[3]!, pins[1]!], lineWidth: 2.2, drawMs: Math.round(d * 0.72) } },
        ...pins.map(([px, py], i): AnimaticLayer => ({
          id: `eb-pin-${i}`, kind: "shape", shape: "ellipse", role: "prop", space: "screen", anchorX: 0.5, anchorY: 0.5, x: px, y: py - 20, width: 9, height: 9, color: "#ef4444", outline: { color: "#ffffff", width: 1.2 },
        })),
      ];
      return { layers, background: "#4a321e", defaultFx: ["dust"], paper: { kind: "parchment", opacity: 0.45 }, vignette: 0.55 };
    }

    // 45. 심전도(ECG) 박동 → 플랫라인 호러
    case "heartbeat-ecg": {
      const flatAt = Math.round(d * 0.62);
      const lb = (input.labels ?? []).map((s) => s.trim()).filter(Boolean);
      const ecgPts: [number, number][] = [[16, CY], [90, CY], [110, CY - 12], [124, CY + 14], [142, CY - 56], [156, CY + 42], [174, CY], [230, CY], [248, CY - 12], [262, CY + 14], [278, CY - 46], [292, CY + 32], [308, CY], [464, CY]];
      const layers: AnimaticLayer[] = [
        { id: "hb-wave", kind: "path", role: "effect", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: H, color: "#22c55e", path: { points: ecgPts, lineWidth: 2.8, drawMs: Math.round(d * 0.78) } },
        { id: "hb-warn", kind: "text", role: "credit", space: "screen", anchorX: 0, anchorY: 0, x: 280, y: 42, width: 178, height: 22, text: lb[0] || input.stampText || "BPM : 00 [FLATLINE]", color: "#ef4444", typography: { fontSize: 11, align: "right", weight: 800, style: "neon" }, startMs: flatAt },
      ];
      return { layers, background: "#030906", defaultFx: [], scanlines: { opacity: 0.34, step: 3, glitch: 0.4, tint: "#22c55e" }, vignette: 0.62, suppressTitleOverlay: true, shakeAtMs: flatAt };
    }

    // 46. 칠흑 속 손전등 원뿔 탐색 (Silent Hill)
    case "flashlight-cone": {
      const layers: AnimaticLayer[] = [];
      if (hasImg(project, input.resourceId)) {
        layers.push({ id: "fl-monster", kind: "image", role: "actor", space: "screen", resourceId: input.resourceId.trim(), anchorX: 0.5, anchorY: 0.5, x: 318, y: CY + 10, width: 136, height: 136, sampling: "nearest", opacity: 0.22, tint: { color: "#cbd5e1", amount: 0.65 } });
      }
      layers.push({
        id: "fl-beam", kind: "glow", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: 140, y: CY, width: 170, height: 170, color: "#fef9c3", blend: "lighter", opacity: 0.58,
        glow: { inner: 0.32, pulse: { hz: 4, amount: 0.14, pattern: "flicker", seed: 77 } },
        keys: { x: [{ atMs: 0, value: 110 }, { atMs: Math.round(d * 0.55), value: 320, ease: "ease-in-out" }, { atMs: d, value: 302, ease: "ease-out" }] },
      });
      return { layers, background: "#030407", defaultFx: ["dust"], grain: 0.14, vignette: 0.85 };
    }

    // 47. 눈꺼풀 각성 (1인칭 기억상실 오프닝)
    case "eye-awakening": {
      const layers: AnimaticLayer[] = [];
      if (hasImg(project, input.resourceId)) {
        layers.push({ id: "ea-view", kind: "image", role: "background", space: "screen", resourceId: input.resourceId.trim(), anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: W, height: H, sampling: "linear" });
      }
      const lidTopY = [
        { atMs: 0, value: 0 }, { atMs: Math.round(d * 0.28), value: -82, ease: "ease-out" as const },
        { atMs: Math.round(d * 0.42), value: -14, ease: "ease-in" as const },
        { atMs: Math.round(d * 0.72), value: -138, ease: "ease-out" as const },
      ];
      const lidBotY = [
        { atMs: 0, value: CY }, { atMs: Math.round(d * 0.28), value: CY + 82, ease: "ease-out" as const },
        { atMs: Math.round(d * 0.42), value: CY + 14, ease: "ease-in" as const },
        { atMs: Math.round(d * 0.72), value: H + 8, ease: "ease-out" as const },
      ];
      layers.push(
        { id: "ea-lid-t", kind: "shape", shape: "rect", role: "foreground", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: CY + 2, color: "#000000", keys: { y: lidTopY } },
        { id: "ea-lid-b", kind: "shape", shape: "rect", role: "foreground", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: CY, width: W, height: CY + 2, color: "#000000", keys: { y: lidBotY } },
      );
      return { layers, background: "#05070e", defaultFx: ["dust"], vignette: 0.6 };
    }

    // 48. 깨진 거울 파편 균열 (심리 스릴러)
    case "broken-mirror": {
      const crackAt = Math.round(d * 0.35);
      const cracks: [number, number][][] = [
        [[CX, CY], [140, 44], [60, 12]],
        [[CX, CY], [344, 56], [462, 22]],
        [[CX, CY], [392, 186], [472, 248]],
        [[CX, CY], [116, 212], [28, 258]],
        [[CX, CY], [218, 260]],
      ];
      const layers: AnimaticLayer[] = [];
      if (hasImg(project, input.resourceId)) {
        layers.push({ id: "bm-bg", kind: "image", role: "background", space: "screen", resourceId: input.resourceId.trim(), anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: W, height: H, sampling: "linear", opacity: 0.85 });
      }
      cracks.forEach((pts, i) => {
        layers.push({ id: `bm-c-${i}`, kind: "path", role: "effect", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: H, color: "#e2e8f0", startMs: crackAt + i * 50, path: { points: pts, lineWidth: 2.4, drawMs: 240 } });
      });
      return { layers, background: "#0d1320", defaultFx: ["sparks"], vignette: 0.56, shakeAtMs: crackAt };
    }

    // 49. 붉은 개기월식 (Castlevania / Dark Fantasy)
    case "blood-moon-eclipse": {
      const layers: AnimaticLayer[] = [
        { id: "be-halo", kind: "glow", role: "background", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: 112, width: 220, height: 220, color: "#dc2626", blend: "lighter", opacity: 0.72, glow: { inner: 0.25, pulse: { hz: 0.6, amount: 0.25, pattern: "pulse", seed: 13 } } },
        { id: "be-moon", kind: "shape", shape: "ellipse", role: "prop", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: 112, width: 102, height: 102, color: "#ef4444", outline: { color: "#fecaca", width: 2 } },
        { id: "be-shadow", kind: "shape", shape: "ellipse", role: "prop", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX - 78, y: 112, width: 96, height: 96, color: "#080308", keys: { x: [{ atMs: 0, value: CX - 82 }, { atMs: Math.round(d * 0.72), value: CX - 4, ease: "ease-in-out" }] } },
        { id: "be-castle", kind: "path", role: "foreground", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: H, color: "#050207", path: { points: [[0, 270], [0, 212], [116, 206], [156, 152], [178, 178], [218, 134], [240, 166], [268, 138], [308, 184], [362, 204], [480, 214], [480, 270]], closed: true, fillColor: "#050207" } },
      ];
      return { layers, background: "#0d0309", defaultFx: ["stars", "sparks"], vignette: 0.62 };
    }

    // 50. 비 오는 창가 도시 보케 (감성·느와르)
    case "rainy-window": {
      const bokeh = [
        { x: 110, y: 146, col: "#fbbf24", w: 68 }, { x: 204, y: 118, col: "#38bdf8", w: 84 },
        { x: 312, y: 158, col: "#f472b6", w: 74 }, { x: 386, y: 116, col: "#fde047", w: 62 },
      ];
      const layers: AnimaticLayer[] = [
        ...bokeh.map((b, i): AnimaticLayer => ({
          id: `rw-b-${i}`, kind: "glow", role: "background", space: "screen", anchorX: 0.5, anchorY: 0.5, x: b.x, y: b.y, width: b.w, height: b.w, color: b.col, blend: "lighter", opacity: 0.45, glow: { inner: 0.28, pulse: { hz: 0.5 + i * 0.2, amount: 0.2, pattern: "pulse", seed: 10 + i } },
        })),
        { id: "rw-bar-v", kind: "shape", shape: "rect", role: "foreground", space: "screen", anchorX: 0.5, anchorY: 0, x: CX, y: 0, width: 10, height: H, color: "#07090f", opacity: 0.88 },
        { id: "rw-bar-h", kind: "shape", shape: "rect", role: "foreground", space: "screen", anchorX: 0, anchorY: 0.5, x: 0, y: 164, width: W, height: 10, color: "#07090f", opacity: 0.88 },
      ];
      return { layers, background: "#0b1120", defaultFx: ["rain"], vignette: 0.54 };
    }

    // 51. 봄바람 벚꽃 학원/연애 리본
    case "blossom-breeze": {
      const layers: AnimaticLayer[] = [];
      if (hasImg(project, input.resourceId)) {
        layers.push({ id: "bb-bg", kind: "image", role: "background", resourceId: input.resourceId.trim(), anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: Math.round(W * 1.12), height: Math.round(H * 1.12), sampling: "linear" });
      }
      layers.push(
        { id: "bb-sun", kind: "glow", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: 392, y: 54, width: 240, height: 200, color: "#fff1f2", blend: "screen", opacity: 0.52, glow: { inner: 0.16 } },
        { id: "bb-ribbon", kind: "shape", shape: "rect", role: "effect", space: "screen", anchorX: 0, anchorY: 0.5, x: 0, y: CY + 12, width: W, height: 48, rotation: -3, color: "rgba(255, 228, 236, 0.86)", keys: { scaleX: [{ atMs: 0, value: 0.02 }, { atMs: 420, value: 1, ease: "ease-out" }] } },
        { id: "bb-title", kind: "text", role: "credit", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY + 12, width: 340, height: 34, rotation: -3, text: title, color: "#881337", typography: { fontSize: 22, align: "center", weight: 800, style: "ink" }, startMs: 220 },
      );
      return { layers, background: "#fbcfe8", defaultFx: ["petals"], vignette: 0.22, suppressTitleOverlay: true };
    }

    // 52. 붉은 벨벳 극장 막 개막 + 스포트라이트
    case "stage-curtain": {
      const openEnd = Math.round(d * 0.55);
      const layers: AnimaticLayer[] = [
        { id: "sc-spot", kind: "glow", role: "background", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: 126, width: 220, height: 240, color: "#fef3c7", blend: "lighter", opacity: 0.56, glow: { inner: 0.24 } },
      ];
      if (hasImg(project, input.resourceId)) {
        layers.push({ id: "sc-star", kind: "image", role: "actor", space: "screen", resourceId: input.resourceId.trim(), anchorX: 0.5, anchorY: 1, x: CX, y: 226, width: 132, height: 132, sampling: "nearest" });
      }
      layers.push(
        { id: "sc-curt-l", kind: "shape", shape: "rect", role: "foreground", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: CX + 4, height: H, color: "#7f1d1d", outline: { color: "#f59e0b", width: 2 }, keys: { x: [{ atMs: 0, value: 0 }, { atMs: openEnd, value: -CX + 46, ease: "ease-in-out" }] } },
        { id: "sc-curt-r", kind: "shape", shape: "rect", role: "foreground", space: "screen", anchorX: 0, anchorY: 0, x: CX - 4, y: 0, width: CX + 4, height: H, color: "#7f1d1d", outline: { color: "#f59e0b", width: 2 }, keys: { x: [{ atMs: 0, value: CX - 4 }, { atMs: openEnd, value: W - 46, ease: "ease-in-out" }] } },
      );
      return { layers, background: "#14080e", defaultFx: ["dust"], vignette: 0.52 };
    }

    // 53. 노을 고속도로 질주 (로드무비 / 아웃런)
    case "horizon-highway": {
      const layers: AnimaticLayer[] = [
        { id: "hh-sun", kind: "shape", shape: "ellipse", role: "background", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: 124, width: 116, height: 116, color: "#f97316" },
        { id: "hh-glow", kind: "glow", role: "background", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: 124, width: 260, height: 160, color: "#fb7185", blend: "lighter", opacity: 0.55, glow: { inner: 0.16 } },
      ];
      return { layers, background: "#1e1033", defaultFx: ["stars"], ground: { horizonY: 136, colorA: "#3b1745", colorB: "#110a1f", fogColor: "#f43f5e", speed: 2.6, style: "road" }, scanlines: { opacity: 0.16, step: 3 }, vignette: 0.42 };
    }

    // 54. 대항해 바다 + 회전 나침반 로즈
    case "ocean-voyage": {
      const layers: AnimaticLayer[] = [
        { id: "ov-sun", kind: "glow", role: "background", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: 112, width: 240, height: 150, color: "#fde68a", blend: "lighter", opacity: 0.62, glow: { inner: 0.2 } },
        { id: "ov-comp-ring", kind: "shape", shape: "ring", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: 396, y: 86, width: 72, height: 72, color: "#fef3c7", outline: { color: "#f59e0b", width: 2 }, opacity: 0.82 },
        { id: "ov-comp-needle", kind: "shape", shape: "diamond", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: 396, y: 86, width: 14, height: 58, color: "#ef4444", outline: { color: "#fef3c7", width: 1 }, keys: { rotation: [{ atMs: 0, value: -24 }, { atMs: Math.round(d * 0.5), value: 18, ease: "ease-in-out" }, { atMs: d, value: -6, ease: "ease-in-out" }] } },
      ];
      return { layers, background: "#0c2d57", defaultFx: ["dust"], ground: { horizonY: 128, colorA: "#0369a1", colorB: "#082f49", fogColor: "#7dd3fc", speed: 1.6, style: "ocean" }, vignette: 0.36 };
    }

    // 55. 사계절 순환 색조 타임랩스
    case "season-cycle": {
      const q = Math.round(d / 4);
      const layers: AnimaticLayer[] = [];
      if (hasImg(project, input.resourceId)) {
        layers.push({ id: "sc-bg", kind: "image", role: "background", resourceId: input.resourceId.trim(), anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: Math.round(W * 1.1), height: Math.round(H * 1.1), sampling: "linear" });
      }
      const seasons = [
        { id: "spring", col: "#fbcfe8", s: 0, e: q + 200, preset: "petals" as const },
        { id: "autumn", col: "#ea580c", s: q * 2, e: q * 3 + 200, preset: "sparks" as const },
        { id: "winter", col: "#1d4ed8", s: q * 3, e: d, preset: "snow" as const },
      ];
      for (const sn of seasons) {
        layers.push(
          { id: `sn-tint-${sn.id}`, kind: "shape", shape: "rect", role: "effect", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: H, color: sn.col, blend: "multiply", startMs: sn.s, endMs: sn.e, opacity: 0.3 },
          { id: `sn-p-${sn.id}`, kind: "particles", role: "effect", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: H, color: sn.col, startMs: sn.s, endMs: sn.e, opacity: 0.85, particles: { preset: sn.preset, count: 36, seed: sn.s + 7, speed: 28, size: 2.2 } },
        );
      }
      return { layers, background: "#0f172a", defaultFx: [], vignette: 0.38 };
    }

    // 56. 대각선 일섬 검광 리빌 (사무라이 / 무협 액션)
    case "sword-slash-reveal": {
      const slashAt = Math.round(d * 0.3);
      const layers: AnimaticLayer[] = [];
      if (hasImg(project, input.resourceId)) {
        layers.push({ id: "sw-bg", kind: "image", role: "background", space: "screen", resourceId: input.resourceId.trim(), anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: W, height: H, sampling: "linear", startMs: slashAt, opacity: 0, keys: { opacity: [{ atMs: slashAt, value: 0 }, { atMs: Math.min(d, slashAt + 240), value: 1, ease: "ease-out" }] } });
      }
      layers.push(
        { id: "sw-cut", kind: "path", role: "effect", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: H, color: "#ffffff", startMs: slashAt - 80, endMs: Math.min(d, slashAt + 420), path: { points: [[34, 232], [448, 38]], lineWidth: 8, drawMs: 140 } },
        { id: "sw-flash", kind: "shape", shape: "rect", role: "effect", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: H, color: "#e0f2fe", blend: "lighter", startMs: slashAt, endMs: Math.min(d, slashAt + 320), opacity: 0, keys: { opacity: [{ atMs: slashAt, value: 0.85 }, { atMs: Math.min(d, slashAt + 320), value: 0, ease: "ease-out" }] } },
        { id: "sw-title", kind: "text", role: "credit", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: 380, height: 48, text: title, color: "#f8fafc", typography: { fontSize: 28, align: "center", weight: 900, style: "neon" }, startMs: slashAt + 80 },
      );
      return { layers, background: "#05060b", defaultFx: ["sparks"], vignette: 0.5, suppressTitleOverlay: true, shakeAtMs: slashAt };
    }

    // 57. 수호전/JRPG 파티원 4인 순차 스포트라이트 정렬
    case "party-lineup": {
      const members = [
        { x: 96, rid: input.resourceId, col: "#38bdf8", role: "KNIGHT" },
        { x: 192, rid: input.afterResourceId ?? input.resourceId, col: "#a78bfa", role: "MAGE" },
        { x: 288, rid: input.foregroundResourceId ?? input.resourceId, col: "#fbbf24", role: "ROGUE" },
        { x: 384, rid: input.portraitResourceId ?? input.resourceId, col: "#fb7185", role: "GUARDIAN" },
      ];
      const layers: AnimaticLayer[] = [
        { id: "pl-band", kind: "shape", shape: "rect", role: "background", space: "screen", anchorX: 0, anchorY: 0.5, x: 0, y: CY, width: W, height: 146, color: "#0f172a", outline: { color: "#334155", width: 2 } },
      ];
      members.forEach((m, i) => {
        const s = 180 + i * Math.min(480, Math.round(beatMs * 0.6));
        const e = Math.min(d, s + 320);
        layers.push(
          { id: `pl-glow-${i}`, kind: "glow", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: m.x, y: CY - 6, width: 92, height: 136, color: m.col, blend: "lighter", startMs: s, opacity: 0.36, glow: { inner: 0.14 } },
          { id: `pl-role-${i}`, kind: "text", role: "credit", space: "screen", anchorX: 0.5, anchorY: 0.5, x: m.x, y: CY + 54, width: 84, height: 16, text: m.role, color: m.col, typography: { fontSize: 9.5, align: "center", weight: 800 }, startMs: s },
        );
        if (hasImg(project, m.rid)) {
          layers.push({ id: `pl-im-${i}`, kind: "image", role: "actor", space: "screen", resourceId: m.rid.trim(), anchorX: 0.5, anchorY: 0.5, x: m.x, y: CY - 8, width: 84, height: 84, sampling: "nearest", outline: { color: "#ffffff", width: 2 }, startMs: s, opacity: 0, keys: { opacity: [{ atMs: s, value: 0 }, { atMs: e, value: 1 }], y: [{ atMs: s, value: CY + 24 }, { atMs: e, value: CY - 8, ease: "back-out" }] } });
        }
      });
      return { layers, background: "#060913", defaultFx: ["stars"], vignette: 0.44 };
    }

    // 58. 소년만화 방사형 집중선 임팩트
    case "comic-impact": {
      const rays: [number, number][][] = [];
      for (let i = 0; i < 16; i += 1) {
        const a = (i / 16) * Math.PI * 2;
        rays.push([[Math.round(CX + Math.cos(a) * 86), Math.round(CY + Math.sin(a) * 62)], [Math.round(CX + Math.cos(a) * 280), Math.round(CY + Math.sin(a) * 220)]]);
      }
      const layers: AnimaticLayer[] = [
        ...rays.map((pts, i): AnimaticLayer => ({
          id: `ci-ray-${i}`, kind: "path", role: "effect", space: "screen", anchorX: 0, anchorY: 0, x: 0, y: 0, width: W, height: H, color: i % 2 === 0 ? "#ffffff" : "#facc15", path: { points: pts, lineWidth: i % 2 === 0 ? 3 : 1.5 }, boil: { fps: 12, px: 2, seed: 10 + i },
        })),
        { id: "ci-title", kind: "text", role: "credit", space: "screen", anchorX: 0.5, anchorY: 0.5, x: CX, y: CY, width: 340, height: 52, rotation: -4, text: `${title}!`, color: "#ffffff", typography: { fontSize: 32, align: "center", weight: 900 }, keys: { scaleX: [{ atMs: 0, value: 1.9 }, { atMs: 260, value: 1, ease: "back-out" }], scaleY: [{ atMs: 0, value: 1.9 }, { atMs: 260, value: 1, ease: "back-out" }] } },
      ];
      return { layers, background: ac, defaultFx: ["sparks"], paper: { kind: "halftone", opacity: 0.36 }, suppressTitleOverlay: true, shakeAtMs: 180 };
    }

    // 59. 양면 펼친 동화책 페이지 (좌 삽화 · 우 고전 본문)
    case "storybook-turn": {
      const layers: AnimaticLayer[] = [
        { id: "sb-page-l", kind: "shape", shape: "rect", role: "background", space: "screen", anchorX: 0, anchorY: 0, x: 24, y: 36, width: 214, height: 196, color: "#f4ebd6", outline: { color: "#78350f", width: 2 } },
        { id: "sb-page-r", kind: "shape", shape: "rect", role: "background", space: "screen", anchorX: 0, anchorY: 0, x: 242, y: 36, width: 214, height: 196, color: "#efe3c6", outline: { color: "#78350f", width: 2 } },
        { id: "sb-spine", kind: "shape", shape: "rect", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0, x: CX, y: 36, width: 8, height: 196, color: "rgba(69,26,3,0.45)" },
        { id: "sb-ch", kind: "text", role: "credit", space: "screen", anchorX: 0, anchorY: 0, x: 260, y: 56, width: 180, height: 26, text: `Chapter I · ${title}`, color: "#78350f", typography: { fontSize: 13, align: "left", weight: 800, style: "ink" } },
        { id: "sb-txt", kind: "text", role: "credit", space: "screen", anchorX: 0, anchorY: 0, x: 260, y: 92, width: 178, height: 120, text: sub || "아주 먼 옛날,\n빛과 그림자가 나뉘기 전\n작은 등불 하나가\n숲을 비추고 있었다.", color: "#292524", typography: { fontSize: 11.5, align: "left", weight: 600, style: "ink", typewriterMs: 2200 } },
      ];
      if (hasImg(project, input.resourceId)) {
        layers.push({ id: "sb-ill", kind: "image", role: "foreground", space: "screen", resourceId: input.resourceId.trim(), anchorX: 0.5, anchorY: 0.5, x: 131, y: 134, width: 184, height: 156, sampling: "linear", outline: { color: "#92400e", width: 2 } });
      }
      return { layers, background: "#23170d", defaultFx: ["dust"], paper: { kind: "parchment", opacity: 0.4 }, vignette: 0.45, suppressTitleOverlay: true };
    }

    // 60. 밤하늘 풍등 축제 (동양 판타지 / 감동 서사)
    case "lantern-festival": {
      const lanterns = [
        { x: 86, y0: 256, y1: 72, w: 18 }, { x: 158, y0: 274, y1: 102, w: 24 },
        { x: 242, y0: 262, y1: 68, w: 28 }, { x: 326, y0: 280, y1: 96, w: 22 },
        { x: 398, y0: 258, y1: 78, w: 16 },
      ];
      const layers: AnimaticLayer[] = [];
      lanterns.forEach((ln, i) => {
        layers.push(
          { id: `lf-g-${i}`, kind: "glow", role: "effect", space: "screen", anchorX: 0.5, anchorY: 0.5, x: ln.x, y: ln.y0, width: ln.w * 3.4, height: ln.w * 3.4, color: "#fb923c", blend: "lighter", opacity: 0.52, glow: { inner: 0.2, pulse: { hz: 0.9 + i * 0.2, amount: 0.22, pattern: "pulse", seed: 20 + i } }, keys: { y: [{ atMs: 0, value: ln.y0 }, { atMs: d, value: ln.y1, ease: "ease-out" }] } },
          { id: `lf-b-${i}`, kind: "shape", shape: "rect", role: "prop", space: "screen", anchorX: 0.5, anchorY: 0.5, x: ln.x, y: ln.y0, width: ln.w, height: Math.round(ln.w * 1.3), color: "#fde68a", outline: { color: "#ea580c", width: 1.5 }, keys: { y: [{ atMs: 0, value: ln.y0 }, { atMs: d, value: ln.y1, ease: "ease-out" }] } },
        );
      });
      return { layers, background: "#080d22", defaultFx: ["stars", "sparks"], vignette: 0.48 };
    }

    default:
      return undefined;
  }
}
