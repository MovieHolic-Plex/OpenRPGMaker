import { describe, expect, it } from "vitest";
import { createBlankProject } from "@/project/defaults";
import {
  retimeOpeningAnimatic,
  resolveAnimaticCameraAxis,
  sampleAnimaticTrack,
  shouldUseVerticalWriting,
  validateOpeningAnimatic,
  type OpeningAnimatic,
} from "@/project/openingAnimatic";
import {
  buildEditorialTextLayers,
  buildFocusedCamera,
  OPENING_DIRECTOR_TOOLS,
} from "@/editor/tools/openingDirectorTools";
import { adaptAnimaticStage } from "@/editor/tools/openingStageAdapt";
import { prepareOpeningImageRequest } from "@/editor/tools/cinematicTools";
import { buildCinematicStillPrompt } from "@/editor/openingImageGeneration";
import { animaticFontFamily, computeTextBackdropProgress, segmentGraphemes } from "@/player/openingAnimaticRenderer";

function makeTestProject() {
  const project = createBlankProject("Editorial Opening Test");
  project.system.playResolution = { width: 1280, height: 720 };
  project.assets.uploaded["op_still_1"] = {
    id: "op_still_1",
    name: "Still 1",
    kind: "backdrop",
    dataUrl: "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aN9UAAAAASUVORK5CYII=",
  };
  project.assets.uploaded["op_still_2"] = {
    id: "op_still_2",
    name: "Still 2",
    kind: "backdrop",
    dataUrl: "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+aN9UAAAAASUVORK5CYII=",
  };
  return project;
}

describe("Multilingual Editorial Opening Engine", () => {
  it("auto-detects vertical writing for CJK (ko/ja/zh) and horizontal for Latin/European/RTL", () => {
    expect(shouldUseVerticalWriting("「열 해의 여정이」\n「끝난 아침」", "auto")).toBe(true);
    expect(shouldUseVerticalWriting("「忘れられた神々の」\n「静かな帰り道」", "auto")).toBe(true);
    expect(shouldUseVerticalWriting("「十載遠行終」\n「故城曉霧開」", "auto")).toBe(true);
    expect(shouldUseVerticalWriting("When the sea forgot its name,\none lantern stayed lit.", "auto")).toBe(false);
    expect(shouldUseVerticalWriting("Quand la mer oublia son nom.", "auto")).toBe(false);
    expect(shouldUseVerticalWriting("Когда море забыло своё имя.", "auto")).toBe(false);
    expect(shouldUseVerticalWriting("عندما نسي البحر اسمه", "auto")).toBe(false);
    expect(shouldUseVerticalWriting("Hello", "vertical")).toBe(true);
    expect(shouldUseVerticalWriting("안녕", "horizontal")).toBe(false);
  });

  it("segments Unicode graphemes cleanly across multilingual scripts", () => {
    expect(segmentGraphemes("「열 해」")).toEqual(["「", "열", " ", "해", "」"]);
    expect(segmentGraphemes("静かな帰り道")).toEqual(["静", "か", "な", "帰", "り", "道"]);
    expect(segmentGraphemes("Café naïve")).toEqual(["C", "a", "f", "é", " ", "n", "a", "ï", "v", "e"]);
  });

  it("exposes multilingual serif font stacks", () => {
    expect(animaticFontFamily("serif")).toContain("NanumMyeongjo");
    expect(animaticFontFamily("serif")).toContain("Noto Serif JP");
    expect(animaticFontFamily("serif")).toContain("Georgia");
    expect(animaticFontFamily("mono")).toContain("monospace");
  });

  it("validates, retimes, and adapts extended typography fields", () => {
    const comp: OpeningAnimatic = {
      width: 480,
      height: 270,
      background: "#f4efe6",
      letterbox: 0,
      layers: [
        {
          id: "t1",
          kind: "text",
          role: "credit",
          space: "screen",
          x: 340,
          y: 32,
          width: 110,
          height: 200,
          text: "「열 해의 여정」",
          color: "#26201a",
          typography: {
            fontSize: 14,
            weight: 500,
            align: "right",
            style: "ink",
            font: "serif",
            writingMode: "auto",
            reveal: "glyph-fade",
            glyphStepMs: 135,
            glyphFadeMs: 260,
            glyphDriftPx: 4,
            letterSpacing: 2,
            columnGap: 24,
            haloColor: "#f8f4ec",
            backdrop: "paper-strip",
            backdropColor: "#faf6ee",
            backdropOpacity: 0.82,
            backdropRevealMs: 1200,
            backdropFeather: 0.65,
            backdropPadding: 1.15,
          },
        },
      ],
    };
    expect(() => validateOpeningAnimatic(comp, 6000)).not.toThrow();

    const retimed = retimeOpeningAnimatic(comp, 6000, 9000);
    expect(retimed.layers[0]?.typography?.glyphStepMs).toBe(203);
    expect(retimed.layers[0]?.typography?.glyphFadeMs).toBe(390);
    expect(retimed.layers[0]?.typography?.backdropRevealMs).toBe(1800);
    expect(retimed.layers[0]?.typography?.backdropFeather).toBe(0.65);
    expect(retimed.layers[0]?.typography?.backdropPadding).toBe(1.15);

    const adapted = adaptAnimaticStage(comp, 1280, 720);
    expect(adapted.layers[0]?.typography?.fontSize).toBeGreaterThan(30);
    expect(adapted.layers[0]?.typography?.columnGap).toBeGreaterThan(60);
    expect(adapted.layers[0]?.typography?.letterSpacing).toBeGreaterThan(5);
  });

  it("clamps cameraFocus strictly inside image boundaries with zero black borders at any zoom", () => {
    const W = 1280;
    const H = 720;
    const cam = buildFocusedCamera(
      { from: { x: 0.02, y: 0.98, zoom: 1.35 }, to: { x: 0.99, y: 0.01, zoom: 1.95 } },
      W,
      H,
      6000,
      false,
      750,
    );
    // Check both endpoints and midpoint after resolveAnimaticCameraAxis
    for (const atMs of [0, 3000, 6000]) {
      const rawX = sampleAnimaticTrack(cam.keys?.x, atMs, cam.x ?? 0);
      const rawY = sampleAnimaticTrack(cam.keys?.y, atMs, cam.y ?? 0);
      const zoom = sampleAnimaticTrack(cam.keys?.zoom, atMs, cam.zoom ?? 1);
      const cx = resolveAnimaticCameraAxis(rawX, cam.keys?.x, cam.x ?? 0, W);
      const cy = resolveAnimaticCameraAxis(rawY, cam.keys?.y, cam.y ?? 0, H);
      expect(cx - W / (2 * zoom)).toBeGreaterThanOrEqual(-0.01);
      expect(cx + W / (2 * zoom)).toBeLessThanOrEqual(W + 0.01);
      expect(cy - H / (2 * zoom)).toBeGreaterThanOrEqual(-0.01);
      expect(cy + H / (2 * zoom)).toBeLessThanOrEqual(H + 0.01);
    }
  });

  it("builds vertical CJK editorialText and horizontal Latin editorialText automatically", () => {
    const jpLayers = buildEditorialTextLayers(
      { lines: ["「忘れられた神々の」", "「静かな帰り道」"], writingMode: "auto", tone: "ink" },
      6500,
      1280,
      720,
    );
    const jpText = jpLayers.find(l => l.id === "editorial-text");
    expect(jpText?.typography?.writingMode).toBe("vertical");
    expect(jpText?.typography?.font).toBe("serif");
    expect(jpText?.typography?.reveal).toBe("glyph-fade");
    expect(jpText?.typography?.haloColor).toBe("#f7f3eb");
    expect(jpLayers.some(l => l.id === "editorial-rule")).toBe(true);

    const enLayers = buildEditorialTextLayers(
      { lines: ["When the sea forgot its name,", "one lantern stayed lit."], writingMode: "auto", tone: "ivory", backdrop: "wash", backdropOpacity: 0.72 },
      6500,
      1280,
      720,
    );
    const enText = enLayers.find(l => l.id === "editorial-text");
    expect(enText?.typography?.writingMode).toBe("horizontal");
    expect(enText?.typography?.font).toBe("serif");
    expect(enText?.typography?.reveal).toBe("glyph-fade");
    expect(enText?.color).toBe("#f6f0e4");
    expect(enText?.typography?.haloColor).toBe("#19140f");
    expect(enText?.typography?.backdrop).toBe("wash");
    expect(enText?.typography?.backdropColor).toBe("#161210");
    expect(enText?.typography?.backdropOpacity).toBe(0.72);

    // paper-strip omits redundant external accentRule unless accentRule: true is passed
    const stripLayers = buildEditorialTextLayers(
      {
        lines: ["「후일담 판타지」"],
        writingMode: "auto",
        tone: "ink",
        backdrop: "paper-strip",
        backdropRevealMs: 1400,
        backdropFeather: 0.75,
        backdropPadding: 0.85,
      },
      4800,
      1280,
      720,
    );
    expect(stripLayers.some(l => l.id === "editorial-rule")).toBe(false);
    const stripText = stripLayers.find(l => l.id === "editorial-text");
    expect(stripText?.typography?.backdrop).toBe("paper-strip");
    expect(stripText?.typography?.backdropColor).toBe("#faf6ee");
    expect(stripText?.typography?.backdropRevealMs).toBe(1400);
    expect(stripText?.typography?.backdropFeather).toBe(0.75);
    expect(stripText?.typography?.backdropPadding).toBe(0.85);
  });

  it("composes a full restrained opening via compose_opening with cameraFocus, editorialText, and airy-serif title (no scrim)", () => {
    const project = makeTestProject();
    const composeOpening = OPENING_DIRECTOR_TOOLS.find(t => t.name === "compose_opening")!;
    const res = composeOpening.run(project, {
      letterbox: 0,
      bpm: 72,
      shots: [
        {
          id: "op_1",
          template: "key-cg",
          resourceId: "op_still_1",
          durationMs: 6500,
          transition: "fade",
          cameraFocus: { from: { x: 0.25, y: 0.55, zoom: 1.25 }, to: { x: 0.70, y: 0.45, zoom: 1.06 } },
          editorialText: {
            lines: ["「열 해의 여정이」", "「끝난 아침」"],
            writingMode: "auto",
            tone: "ink",
            anchor: { x: 0.90, y: 0.14 },
          },
        },
        {
          id: "op_2",
          template: "title-card",
          resourceId: "op_still_2",
          durationMs: 7500,
          transition: "fade",
          cameraFocus: { from: { x: 0.50, y: 0.56, zoom: 1.09 }, to: { x: 0.50, y: 0.46, zoom: 1.03 } },
          title: "THE LAST LIGHTHOUSE",
          titleEn: "A   N O R T H E R N   S E A   E L E G Y",
          subtitle: "Prologue · The Foghorn Watch",
          titleStyle: "airy-serif",
          titleTone: "ink",
          titleY: 0.28,
        },
      ],
    });

    expect(res.summary).toContain("1280×720");
    const scenes = project.system.opening?.scenes ?? [];
    expect(scenes).toHaveLength(2);
    const s1 = scenes[0]!;
    const s2 = scenes[1]!;
    expect(s1.kind).toBe("animatic");
    expect(s2.kind).toBe("animatic");
    if (s1.kind === "animatic" && s2.kind === "animatic") {
      expect(s1.narration).toBe("");
      expect(s1.composition.letterbox).toBe(0);
      expect(s1.composition.layers.some(l => l.id === "editorial-text")).toBe(true);
      expect(s1.composition.layers.some(l => l.kind === "caption")).toBe(false);
      expect(s2.composition.layers.some(l => l.id === "title-scrim")).toBe(false);
      expect(s2.composition.layers.some(l => l.id === "title-rule")).toBe(true);
      expect(s2.composition.layers.some(l => l.id === "title-diamond")).toBe(true);
      expect(s2.composition.layers.some(l => l.id === "title-en")).toBe(true);
      const heading = s2.composition.layers.find(l => l.id === "title-heading");
      expect(heading?.typography?.font).toBe("serif");
      expect(heading?.typography?.reveal).toBe("glyph-fade");
    }
  });

  it("injects anti-slop matte watercolor and castBible directives in generate_opening_image briefs", () => {
    const brief = prepareOpeningImageRequest({
      prompt: "Quiet stone bridge under a broad morning sky",
      aesthetic: "matte-anime-watercolor",
      castBible: "Tall priest with slicked-back olive hair and thin rectangular glasses",
    });
    expect(brief.aesthetic).toBe("matte-anime-watercolor");
    expect(brief.castBible).toContain("rectangular glasses");

    const prompt = buildCinematicStillPrompt(brief.prompt, "opening", brief);
    expect(prompt).toContain("RESTRAINED ANIME EDITORIAL ART DIRECTION");
    expect(prompt).toContain("STRICTLY NO HDR bloom");
    expect(prompt).toContain("CHARACTER DESIGN INVARIANTS");
    expect(prompt).toContain("rectangular glasses");
  });

  it("unrolls editorial text backdrops progressively ahead of glyph reveal and settles smoothly at 1", () => {
    expect(computeTextBackdropProgress(-10, 1500)).toEqual({ alphaEase: 0, unrollEase: 0 });
    expect(computeTextBackdropProgress(0, 1500)).toEqual({ alphaEase: 0, unrollEase: 0 });

    const early = computeTextBackdropProgress(200, 1600);
    const mid = computeTextBackdropProgress(700, 1600);
    const done = computeTextBackdropProgress(1600, 1600);

    expect(early.alphaEase).toBeGreaterThan(0.5);
    expect(early.unrollEase).toBeGreaterThan(0.2);
    expect(early.unrollEase).toBeLessThan(0.55);
    expect(mid.unrollEase).toBeGreaterThan(early.unrollEase);
    expect(mid.unrollEase).toBeGreaterThan(700 / 1600); // leads smoothly ahead of linear glyph stream
    expect(done.alphaEase).toBe(1);
    expect(done.unrollEase).toBe(1);

    // Explicit backdropRevealMs overrides automatic glyph span tracking
    const fast = computeTextBackdropProgress(200, 1800, 200);
    const slow = computeTextBackdropProgress(200, 1800, 2400);
    expect(fast.alphaEase).toBe(1);
    expect(fast.unrollEase).toBe(1);
    expect(slow.unrollEase).toBeLessThan(0.25);
  });
});
