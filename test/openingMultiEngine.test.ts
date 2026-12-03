import { describe, expect, it } from "vitest";
import { createBlankProject } from "@/project/defaults";
import { encodeCinematicWire, decodeCinematicWire } from "@/project/cinematicWire";
import { animaticCaptionText, animaticResourceIds, validateOpeningAnimatic } from "@/project/openingAnimatic";
import {
  HD2D_BUNDLED_ASSET_MAP,
  OPENING_2D_ARCHETYPES,
  OPENING_ENGINE_CATALOG,
  opening3DBundledPublicPaths,
  recommendOpeningEngine,
  validateOpening3DSpec,
  type Opening3DEngineSpec,
} from "@/project/openingEngineCatalog";
import { collectWebExportAssets } from "@/project/webExportAssets";
import { assessOpeningQuality, isMovingPictureShot } from "@/project/openingQuality";
import { OPENING_3D_TOOLS } from "@/editor/tools/opening3dTools";
import { getTool } from "@/editor/tools";
import type { Project } from "@/project/types";

const recommendTool = OPENING_3D_TOOLS.find((t) => t.name === "recommend_opening_engine")!;
const compose3dTool = OPENING_3D_TOOLS.find((t) => t.name === "compose_3d_opening")!;

const sampleSpecs: readonly Opening3DEngineSpec[] = [
  {
    engine: "hd2d-diorama",
    title: "버들항의 첫 물결",
    subtitle: "THE FIRST TIDE",
    mood: "dawn",
    world: {
      water: [{ x: 10, z: 0, w: 5.5, d: 36, bridgeAtZ: 2.5 }],
      roads: [{ x: 0, z: 2.5, w: 22, d: 3.6 }],
    },
    placements: [
      { assetId: "church-native", x: -8, z: -12, scale: 1.1 },
      { assetId: "brick-native", x: -4, z: -3, scale: 1.0 },
      { assetId: "tree-oak", x: 4, z: -4, scale: 1.0 },
    ],
    actors: [{ characterId: "hero_boy", from: [-6, 2.5], to: [8, 2.5], dir: "right" }],
    shots: [
      { duration: 5.2, camFrom: [-9, 4.5, 14], camTo: [-2, 4.2, 12], lookFrom: [-3, 2, -2], lookTo: [2, 2, 0], subtitle: "작은 성당의 첫 종소리가 부두까지 닿았다." },
      { duration: 5.4, camFrom: [2, 5.2, 13], camTo: [4, 9.5, 22], lookFrom: [5, 1.8, 1], lookTo: [1, 2.5, -4], showTitle: true },
    ],
  },
  {
    engine: "ps1-retro-3d",
    title: "망각의 증인",
    subtitle: "WITNESS TO OBLIVION",
    fogColor: "#15223d",
    modules: [
      { kind: "cyber-tower", x: -18, y: 0, z: 10, w: 9, h: 28, d: 8, variant: "cyan", color: "#5ef2ff" },
      { kind: "monorail-viaduct", y: 8.4, z: -10, speed: 12 },
      { kind: "monolith-spire", x: 0, y: 0, z: -34, scale: 1.2, color: "#56f5ff" },
      { kind: "orbital-planet", x: 20, y: 32, z: -108, scale: 1.1 },
    ],
    shots: [
      { duration: 5, camFrom: [2.5, 1, 28], camTo: [3, 2, -8], lookFrom: [0, 5, -10], lookTo: [0, 10, -28], subtitle: "눈을 뜨자 빗물이 흘러들었다." },
      { duration: 5.5, camFrom: [-5, 16, -15], camTo: [-1, 24, 6], lookFrom: [0, 17, -38], lookTo: [1, 19, -42], showTitle: true },
    ],
  },
  {
    engine: "pixelated-3d",
    title: "황혼 군도의 등불",
    subtitle: "LANTERN OF THE TWILIGHT ISLES",
    mood: "twilight",
    modules: [
      { kind: "cliff-island", x: 0, y: 0, z: 0, radius: 9.5, height: 5 },
      { kind: "lighthouse", x: -0.7, y: 4.9, z: -1.9, scale: 1 },
      { kind: "sky-airship", from: [-24, 15, -6], to: [22, 16, -4], scale: 1 },
    ],
    shots: [
      { duration: 5, camFrom: [-11, 2.5, 25], camTo: [-4, 5.5, 17], lookFrom: [0, 5.5, 0], lookTo: [0, 8, -2], subtitle: "해가 잠긴 바다에 등대가 불을 밝힌다." },
      { duration: 5.5, camFrom: [10, 12, 14], camTo: [12, 21, 36], lookFrom: [1, 9, -2], lookTo: [2, 8, -14], showTitle: true },
    ],
  },
  {
    engine: "voxel-baked-ao",
    title: "노을에 닻을 내린 왕국",
    subtitle: "WHERE THE SKY DROPS ANCHOR",
    mood: "golden-hour",
    modules: [
      { kind: "sky-island", x: 0, y: 0, z: 0, radius: 21 },
      { kind: "river-waterfall", x: 6 },
      { kind: "torii-shrine", x: -6, y: 6, z: -9 },
      { kind: "timber-forge", x: -11, y: 1, z: 6 },
      { kind: "windmill", x: 13, y: 1, z: -7 },
      { kind: "voxel-airship", x: 24, y: 10, z: 12, rotY: -0.5 },
    ],
    shots: [
      { duration: 5, camFrom: [22, -1, 29], camTo: [16, 6.5, 20], lookFrom: [3, -2, 8], lookTo: [2, 2, 3], subtitle: "폭포가 구름 바다로 스며들 무렵, 대장간에 불이 켜진다." },
      { duration: 5.5, camFrom: [-11, 14.5, 19], camTo: [-26, 29, 31], lookFrom: [-2, 4, -2], lookTo: [1, 1, 0], showTitle: true },
    ],
  },
  {
    engine: "depth-mesh-25d",
    title: "안개 등대의 나침반",
    subtitle: "COMPASS OF THE MIST",
    shots: [
      { duration: 5.2, resourceId: "cg_1", subtitle: "안개 낀 항구 끝, 소년은 부두에 섰다.", rain: true },
      { duration: 5.4, resourceId: "cg_2", depthResourceId: "cg_2_depth", chapter: "PROLOGUE · 01", chapterTitle: "잠든 나침반의 각성", showTitle: true },
    ],
  },
];

describe("OPRN Multi-Engine Opening System (5 Core Engines × 14 Archetypes)", () => {
  it("exposes all 5 Core Engines and 14 2D archetypes in the catalog and tool registry", () => {
    expect(OPENING_ENGINE_CATALOG).toHaveLength(5);
    expect(OPENING_2D_ARCHETYPES).toHaveLength(14);
    expect(Object.keys(HD2D_BUNDLED_ASSET_MAP).length).toBeGreaterThan(20);
    expect(getTool("recommend_opening_engine")).toBeDefined();
    expect(getTool("compose_3d_opening")).toBeDefined();
  });

  it("routes game genres deterministically to the optimal opening engine", () => {
    expect(recommendOpeningEngine({ genre: "정통 중세 판타지 JRPG", setting: "새벽 항구 마을" }).primary).toBe("hd2d-diorama");
    expect(recommendOpeningEngine({ genre: "사이버펑크 SF 느와르 수사", mood: "noir" }).primary).toBe("ps1-retro-3d");
    expect(recommendOpeningEngine({ genre: "해양 군도 모험", setting: "등대와 비공정" }).primary).toBe("pixelated-3d");
    expect(recommendOpeningEngine({ genre: "동화 부유섬 SRPG", setting: "벚꽃 신사와 풍차" }).primary).toBe("voxel-baked-ao");
    expect(recommendOpeningEngine({ genre: "비주얼노벨 연애 추리", setting: "현대 학원" }).primary).toBe("2d-animatic");
    expect(recommendOpeningEngine({ genre: "판타지", stylePreference: "voxel" }).primary).toBe("voxel-baked-ao");
  });

  it("validates, composes, assesses quality, and round-trips wire format for all 5 3D/2.5D engine specs", () => {
    for (const spec of sampleSpecs) {
      expect(() => validateOpening3DSpec(spec)).not.toThrow();

      const project = createBlankProject() as Project;
      project.system.opening = {
        enabled: true,
        skippable: true,
        scenes: [],
        stage: { mapId: project.startMapId, x: 5, y: 5, eventId: "ev_stage" },
      };

      const res = compose3dTool.run(project, { spec });
      expect(res.summary).toContain(spec.title);
      expect(project.system.opening?.enabled).toBe(true);
      expect(project.system.opening?.stage?.eventId).toBe("ev_stage");

      const scene = project.system.opening!.scenes[0]!;
      expect(scene.kind).toBe("animatic");
      if (scene.kind !== "animatic") throw new Error("expected animatic");

      expect(() => validateOpeningAnimatic(scene.composition, scene.durationMs)).not.toThrow();
      expect(isMovingPictureShot(scene)).toBe(true);
      expect(assessOpeningQuality(project.system.opening).ok).toBe(true);
      expect(animaticCaptionText(scene.composition).length).toBeGreaterThan(0);

      if (spec.engine === "depth-mesh-25d") {
        expect(animaticResourceIds(scene.composition)).toEqual(["cg_1", "cg_2", "cg_2_depth"]);
      } else if (spec.engine === "hd2d-diorama") {
        // Bundled HD-2D sprite IDs are not treated as missing project-uploaded resources.
        expect(animaticResourceIds(scene.composition)).toEqual([]);
      }

      // Wire encode/decode must preserve the full engine3d spec losslessly!
      const wired = encodeCinematicWire(project);
      const restored = decodeCinematicWire(structuredClone(wired));
      const restoredScene = restored.system.opening?.scenes[0];
      expect(restoredScene?.kind).toBe("animatic");
      if (restoredScene?.kind === "animatic") {
        expect(restoredScene.composition.engine3d).toEqual(spec);
      }
    }
  });

  it("rejects malformed engine3d specs with clear validation errors", () => {
    expect(() => validateOpening3DSpec({ engine: "unknown", title: "X", shots: [] })).toThrow(/engine/i);
    expect(() =>
      validateOpening3DSpec({
        engine: "ps1-retro-3d",
        title: "Bad Module",
        modules: [{ kind: "voxel-airship" }],
        shots: [{ duration: 5, camFrom: [0, 1, 5], lookFrom: [0, 0, 0] }],
      }),
    ).toThrow(/invalid kind/i);
    expect(() =>
      validateOpening3DSpec({
        engine: "voxel-baked-ao",
        title: "Empty Shots",
        modules: [{ kind: "sky-island" }],
        shots: [],
      }),
    ).toThrow(/1\.\.8 camera shots required/i);
    expect(() =>
      validateOpening3DSpec({
        engine: "depth-mesh-25d",
        title: "Bad Subtitle",
        shots: [{ duration: 5, resourceId: "cg_1", subtitle: 42 }],
      }),
    ).toThrow(/subtitle/i);
    expect(() =>
      validateOpening3DSpec({
        engine: "voxel-baked-ao",
        title: "Huge Radius",
        modules: [{ kind: "sky-island", radius: 100000 }],
        shots: [{ duration: 5, camFrom: [0, 10, 20], lookFrom: [0, 0, 0] }],
      }),
    ).toThrow(/radius/i);
  });

  it("ships bundled HD-2D architecture sprites and FantasyPeople preset sheets in web exports", () => {
    const project = createBlankProject() as Project;
    compose3dTool.run(project, {
      spec: {
        ...sampleSpecs[0]!,
        actors: [
          { characterId: "hero_boy", from: [-4, 2], to: [4, 2] },
          { characterId: "guard", from: [2, 2], to: [6, 2] },
        ],
      },
    });
    const bundledPaths = opening3DBundledPublicPaths(
      project.system.opening?.scenes[0]?.kind === "animatic" ? project.system.opening.scenes[0].composition.engine3d : undefined,
    );
    expect(bundledPaths).toContain("assets/beodeul-architecture/church-native.png");
    expect(bundledPaths).toContain("assets/generated/charsets/FantasyPeople1.png");
    expect(bundledPaths).toContain("assets/generated/charsets/FantasyPeople3.png");

    const exported = new Set(collectWebExportAssets(project).map((a) => a.zipPath));
    expect(exported.has("assets/beodeul-architecture/church-native.png")).toBe(true);
    expect(exported.has("assets/generated/charsets/FantasyPeople1.png")).toBe(true);
    expect(exported.has("assets/generated/charsets/FantasyPeople3.png")).toBe(true);
  });

  it("returns engine recommendations and bundled HD-2D catalog from recommend_opening_engine", () => {
    const project = createBlankProject() as Project;
    const out = recommendTool.run(project, { genre: "사이버펑크", mood: "noir" });
    const data = out.data as { recommendation: { primary: string }; engines: unknown[]; archetypes2d: unknown[] };
    expect(data.recommendation.primary).toBe("ps1-retro-3d");
    expect(data.engines).toHaveLength(5);
    expect(data.archetypes2d).toHaveLength(14);
  });
});
