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
import { openingMissing } from "@/ai/v2/judge/shipArtChecks";
import { bespokeArtProblems } from "@/ai/v2/judge/finishGate";
import { findingEn } from "@/ai/v2/judge/findingEn";
import { blueprintOpeningReplaceable } from "@/editor/tools/blueprintOpening";
import { clearTurnDeclaration, declareTurn } from "@/ai/v2/request/declaration";
import { declaredToolGroups } from "@/ai/v2/request/toolGroups";
import { smallJobTools } from "@/ai/v2/request/topics";
import { V2Session } from "@/ai/v2/turn/session";
import { exposeV2Tools } from "@/ai/v2/tools/toolExposure";
import { createV2Tools } from "@/ai/v2/tools/verbs";
import { knowledgeCards } from "@/ai/v2/prompt/systemPrompt";
import { summarizeProjectDiff } from "@/ai/v2/judge/advisor";
import { buildSessionRegistryTools } from "@/ai/sessionToolExposure";
import { capabilityEscalatedToolNames } from "@/ai/capabilityEscalation";
import { openingAuthoringStatus } from "@/project/openingAuthoringStatus";
import { romanceCompletionGaps } from "@/qa/gameCheck/romance";
import { jrpgCompletionGaps } from "@/qa/gameCheck/jrpgCompletion";
import { PiOpeningProduction } from "@/ai/piAgent/openingProduction";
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
    const data = out.data as {
      recommendation: { primary: string; approaches?: readonly { id: string; tool: string }[] };
      approaches: readonly { id: string; tool: string }[];
      engines: unknown[];
      archetypes2d: unknown[];
    };
    expect(data.recommendation.primary).toBe("ps1-retro-3d");
    expect(data.approaches.length).toBeGreaterThanOrEqual(3);
    expect(data.engines).toHaveLength(5);
    expect(data.archetypes2d).toHaveLength(14);
  });

  it("diversifies opening recommendations across Eastern/Murim, steampunk, mythic/dark-fantasy, war, storybook, and live-stage genres and passes ship checks", () => {
    const murim = recommendOpeningEngine({ genre: "정통 무협 강호록", setting: "조선 한양과 객잔" });
    expect(murim.tool).toBe("compose_opening");
    expect(murim.suggestedTemplates).toContain("sumi-ink-scroll");
    expect((murim.approaches ?? []).map((a) => a.tool)).toContain("author_opening_stage");

    const steampunk = recommendOpeningEngine({ genre: "스팀펑크 연금술 모험", setting: "증기 시계탑과 열차" });
    expect(steampunk.suggestedTemplates).toContain("clockwork-gears");

    const mythic = recommendOpeningEngine({ genre: "다크 판타지 신화", setting: "봉인된 성당과 시간 여행" });
    expect(mythic.specEngine).toBe("depth-mesh-25d");
    expect(mythic.tool).toBe("compose_3d_opening");

    const war = recommendOpeningEngine({ genre: "왕국 전쟁 원정기", setting: "북부 전선" });
    expect(war.suggestedTemplates).toContain("tactical-map");

    const fable = recommendOpeningEngine({ genre: "전래 동화 어드벤처", stylePreference: "그림책 스토리북" });
    expect(fable.tool).toBe("make_opening_storybook");

    const escape = recommendOpeningEngine({ genre: "밀실 방탈출 코미디", setting: "지하감옥" });
    expect(escape.tool).toBe("author_opening_stage");

    // 1-scene multi-shot compose_3d_opening must satisfy openingMissing ship check without requiring a second scene!
    const project = createBlankProject() as Project;
    compose3dTool.run(project, { spec: sampleSpecs[0] });
    expect(project.system.opening?.scenes).toHaveLength(1);
    expect(openingMissing(project)).toEqual([]);

    // Focused opening turns (topics:["opening"]) must expose all major opening authoring tools up front.
    const groups = declaredToolGroups({
      wholeGame: false,
      editsBuilt: true,
      audio: { only: false, music: false, musicOnly: false, sound: false },
      combat: { encounters: false, foes: false },
      kits: [],
      topics: ["opening"],
    });
    const exposed = smallJobTools(
      ["opening"],
      { people: false, logic: false, moveOnly: false, sells: false },
      groups,
      { only: false, music: false, musicOnly: false, sound: false },
      { encounters: false, foes: false },
    );
    expect(exposed).toEqual(
      expect.arrayContaining([
        "recommend_opening_engine",
        "compose_opening",
        "compose_3d_opening",
        "author_opening_stage",
        "make_opening_storybook",
      ]),
    );

    // PiOpeningProduction accepts declarative compose_3d_opening without demanding legacy plan_opening/pixelGrid.
    const base = createBlankProject() as Project;
    const prod = new PiOpeningProduction(true, "새 게임 오프닝 만들어 줘");
    prod.record("compose_3d_opening", true, project);
    prod.sawAnimatic(project, project.system.opening!.scenes[0]!.id, [1500, 6000]);
    prod.record("review_opening", true, project);
    expect(prod.inspect(project, base)).toEqual([]);
  });

  it("preserves all 6 authored opening paradigms across finishGate, blueprintOpening, and wholeGame tool exposure for every LLM", () => {
    const mkWholeProject = () => {
      const p = createBlankProject() as Project;
      p.gameBlueprint = {
        title: "테스트 모험",
        genre: "모험",
        playerGoal: "섬의 비밀을 밝히자.",
        steps: [{ id: "s1", kind: "talk", place: "시작 마을", action: "장로와 대화", feeling: "설렘" }],
        ending: { name: "여명", how: "비밀을 밝혔다." },
      } as never;
      return p;
    };

    // 1) Whole-game tool group offers all 6 paradigm authoring + inspection tools so V2_UP_FRONT keeps them up-front on every model.
    const wholeGroups = declaredToolGroups({
      wholeGame: true,
      audio: { only: false, music: false, musicOnly: false, sound: false },
      combat: { encounters: false, foes: false },
      kits: [],
      topics: [],
    });
    expect(wholeGroups.extra).toEqual(
      expect.arrayContaining([
        "recommend_opening_engine",
        "compose_3d_opening",
        "compose_opening",
        "author_opening_stage",
        "make_opening_storybook",
        "get_opening",
        "edit_opening",
        "review_opening",
      ]),
    );

    // 2) Auto bp-open-* fallback triggers opening-art with multi-paradigm English/Korean guidance (NOT compose_opening-only!).
    const wholeTask = "test-whole-game-opening-paradigms";
    declareTurn(wholeTask, { scope: "wholeGame" });
    try {
      const bpProj = mkWholeProject();
      bpProj.system.opening = {
        enabled: true,
        skippable: true,
        scenes: [{ id: "bp-open-1", kind: "animatic", durationMs: 4000, composition: { width: 384, height: 216, layers: [] } }] as never,
      };
      const bpFindings = bespokeArtProblems(bpProj, new V2Session(), true, wholeTask);
      const bpOpenArt = bpFindings.find((f) => f.variant === "opening-art");
      expect(bpOpenArt).toBeTruthy();
      const enMsg = findingEn(bpOpenArt!);
      expect(enMsg).toContain("compose_3d_opening");
      expect(enMsg).toContain("compose_opening");
      expect(enMsg).toContain("author_opening_stage");
      expect(enMsg).toContain("make_opening_storybook");
      expect(blueprintOpeningReplaceable(bpProj).replace).toBe(true);

      // 3) 3D engine (compose_3d_opening) passes finishGate opening-art AND is protected from blueprintOpening overwrite!
      const p3d = mkWholeProject();
      compose3dTool.run(p3d, { spec: sampleSpecs[0] });
      expect(bespokeArtProblems(p3d, new V2Session(), true, wholeTask).some((f) => f.variant === "opening-art")).toBe(false);
      expect(blueprintOpeningReplaceable(p3d).replace).toBe(false);

      // 4) Procedural 2D motion (compose_opening sumi-ink-scroll) passes finishGate opening-art AND is protected from blueprintOpening overwrite!
      const p2d = mkWholeProject();
      getTool("compose_opening")!.run(p2d, {
        shots: [
          { id: "ink_1", template: "sumi-ink-scroll", caption: "강호의 새벽이 열린다.", durationSec: 4.2 },
          { id: "title_1", template: "title-card", title: "청풍검록", titleStyle: "ink", durationSec: 3.8 },
        ],
      });
      expect(bespokeArtProblems(p2d, new V2Session(), true, wholeTask).some((f) => f.variant === "opening-art")).toBe(false);
      expect(blueprintOpeningReplaceable(p2d).replace).toBe(false);

      // 5) Live map stage (author_opening_stage) passes finishGate opening-art AND is protected from blueprintOpening overwrite!
      const pStage = mkWholeProject();
      getTool("author_opening_stage")!.run(pStage, {
        mapId: pStage.startMapId,
        beats: [{ kind: "wait", ms: 400 }],
      });
      expect(bespokeArtProblems(pStage, new V2Session(), true, wholeTask).some((f) => f.variant === "opening-art")).toBe(false);
      expect(blueprintOpeningReplaceable(pStage).replace).toBe(false);

      // 6) Interactive storybook (make_opening_storybook) is protected from blueprintOpening overwrite even with bundled stills!
      const pBook = mkWholeProject();
      getTool("make_opening_storybook")!.run(pBook, {
        slides: [
          { id: "b1", role: "world", imageResourceId: "oprn-still-harbor", text: "오래전 등대섬에는 푸른 불꽃이 타올랐다." },
          { id: "b2", role: "rupture", imageResourceId: "oprn-still-dark-citadel", text: "어느 밤 폭풍과 함께 등불이 꺼졌다." },
          { id: "b3", role: "stakes", text: "바닷길이 닫히자 배들은 항구를 떠날 수 없었다." },
          { id: "b4", role: "handoff", text: "이제 소년이 마지막 부싯돌을 쥐고 탑으로 향한다." },
        ],
      });
      expect(blueprintOpeningReplaceable(pBook).replace).toBe(false);
    } finally {
      clearTurnDeclaration(wholeTask);
    }
  });

  it("unifies v1/v2 exposure, 3D cross-tool arg normalization, live stage, and storybook across all completion gates", () => {
    const sharedBlank = createBlankProject() as Project;
    const liteClone = (src: Project): Project => ({
      ...src,
      meta: structuredClone(src.meta),
      maps: structuredClone(src.maps),
      tilesets: { ...src.tilesets },
      system: structuredClone(src.system),
      assets: structuredClone(src.assets),
    });
    const coreTools = [
      "recommend_opening_engine",
      "compose_3d_opening",
      "compose_opening",
      "author_opening_stage",
      "make_opening_storybook",
      "get_opening",
      "edit_opening",
      "preview_opening_animatic",
      "review_opening",
    ];

    // 1) Both topics:["opening"] AND kits:["opening"] expose all 9 core tools upFront (<= 20 total) + load 6-paradigm opening guidance
    for (const [label, decl] of [
      ["edit-topic", { scope: "edit" as const, topics: ["opening" as const] }],
      ["edit-kit", { scope: "edit" as const, kits: ["opening" as const] }],
      ["edit-topic-logic", { scope: "edit" as const, topics: ["opening" as const], jobs: ["logic" as const] }],
      ["whole", { scope: "wholeGame" as const }],
    ]) {
      const p = sharedBlank;
      const task = `deep-opening-exposure:${label}`;
      declareTurn(task, decl);
      try {
        const env = {
          ctx: { project: p, currentMapId: p.startMapId, assistantRun: true },
          request: { task, provider: "local-cli:claude", model: "gemini-3.8-flash", mapIds: [], project: p, projectKey: label },
          canGenerateImages: true,
          generateImage: async () => ({ dataUrl: "", mimeType: "image/png", model: "mock", provider: "mock" }),
          emit() {},
          record() {},
          sideChat: async () => "{}",
          render: async () => "",
          checkpoint: async () => {},
        } as never;
        const exp = exposeV2Tools(env, createV2Tools(env, new V2Session()));
        const upNames = exp.tools.map((t) => t.name);
        if (decl.scope === "edit") expect(upNames.length, label).toBeLessThanOrEqual(20);
        for (const ct of coreTools) expect(upNames, `${label} missing ${ct}`).toContain(ct);
        const cards = knowledgeCards(p, p.startMapId, task, label, { model: "gemini-3.8-flash", canGenerateImages: true }).join("\n");
        expect(cards, `${label} missing 6-paradigm guidance`).toContain("recommend_opening_engine");
        expect(cards, `${label} missing compose_3d_opening`).toContain("compose_3d_opening");
        expect(cards, `${label} missing make_opening_storybook`).toContain("make_opening_storybook");
        if (decl.scope === "edit") expect(cards, `${label} missing openingTierCard`).toContain("Choosing an opening method");
      } finally {
        clearTurnDeclaration(task);
      }
    }

    // 2) v1 / narrow-window sessionToolExposure & capabilityEscalation co-expose all 6 paradigms even if intent only named set_opening
    const v1Sent = buildSessionRegistryTools({
      requestText: "새 게임 오프닝 만들어 줘",
      intent: { source: "llm", tools: ["set_opening"] } as never,
      contextWindow: 128_000,
    }).map((t) => t.function.name);
    for (const ct of coreTools) expect(v1Sent, `v1 narrow-window missing ${ct}`).toContain(ct);
    const escalated = capabilityEscalatedToolNames("새 게임 오프닝 만들어 줘", new Set());
    expect(escalated).toEqual(expect.arrayContaining(["recommend_opening_engine", "compose_3d_opening", "compose_opening", "author_opening_stage", "make_opening_storybook"]));

    // 3) compose_3d_opening normalizes cross-tool args (durationMs, camera.{from,to}, captions, natural-language module synonyms, omitted title)
    const p3d = liteClone(sharedBlank);
    p3d.system.titleScreen = { ...(p3d.system.titleScreen ?? {}), title: "부유섬의 연대기" };
    compose3dTool.run(p3d, {
      spec: {
        engine: "voxel-baked-ao",
        modules: [
          { kind: "floating-island", x: 0, y: 0, z: 0, radius: 14 },
          { kind: "castle", x: 0, y: 3, z: -2 },
          { kind: "sakura", x: 4, y: 2, z: 3 },
        ],
        shots: [
          { durationMs: 4500, camera: { from: [0, 14, 24], to: [3, 11, 18], lookFrom: [0, 2, 0], lookTo: [0, 3, 0] }, captions: ["구름 위 오래된 성채가 잠에서 깨어난다."] },
          { duration: 4000, camFrom: [3, 11, 18], camTo: [0, 8, 12], caption: "바람을 타고 첫 종소리가 울렸다.", showTitle: true },
        ],
      },
    });
    expect(assessOpeningQuality(p3d.system.opening).ok).toBe(true);
    expect(p3d.system.opening?.scenes[0]?.composition?.engine3d?.title).toBe("부유섬의 연대기");

    // 4) author_opening_stage strips untouched factory kingdom-prologue, passes assessOpeningQuality, review_opening, advisor, romance & jrpg checks
    const pStageBefore = liteClone(sharedBlank);
    const pStage = liteClone(pStageBefore);
    getTool("author_opening_stage")!.run(pStage, {
      mapId: pStage.startMapId,
      beats: [{ kind: "say", speaker: "파수꾼", text: "성문 앞 안개가 걷히고 있군!" }],
    });
    expect(pStage.system.opening?.scenes.length).toBe(0);
    expect(pStage.system.opening?.stage).toBeTruthy();
    expect(assessOpeningQuality(pStage.system.opening).ok).toBe(true);
    expect(openingAuthoringStatus(pStage).configuredToPlay).toBe(true);
    const stageReview = getTool("review_opening")!.run(pStage, {});
    expect((stageReview.warnings ?? []).join(" ")).not.toContain("재생되지 않습니다");
    expect(summarizeProjectDiff(pStageBefore, pStage)).toContain("라이브 무대");
    expect(romanceCompletionGaps(pStage).some((g) => g.includes("오프닝"))).toBe(false);
    expect(jrpgCompletionGaps(pStage).some((g) => g.includes("오프닝"))).toBe(false);

    // Custom text scene appended on top of factory opening is preserved when author_opening_stage strips factory scenes
    const pStageWithText = liteClone(sharedBlank);
    getTool("edit_opening")!.run(pStageWithText, {
      op: "append",
      scene: { id: "custom_intro_line", kind: "text", narration: "그날 밤 등대의 종이 세 번 울렸다.", durationMs: 3200 },
    });
    getTool("author_opening_stage")!.run(pStageWithText, {
      mapId: pStageWithText.startMapId,
      beats: [{ kind: "wait", ms: 400 }],
    });
    expect(pStageWithText.system.opening?.scenes.map((s) => s.id)).toEqual(["custom_intro_line"]);

    // 5) make_opening_storybook (both confirm AND auto, with resourceId alias, omitted id, and invitation role) passes quality & completion checks
    const pBookConfirm = liteClone(sharedBlank);
    getTool("make_opening_storybook")!.run(pBookConfirm, {
      slides: [
        { role: "world", resourceId: "oprn-still-harbor", text: "오래전 등대섬에는 꺼지지 않는 푸른 불꽃이 있었다." },
        { role: "rupture", text: "폭풍이 몰아치던 밤 마지막 불씨가 바다로 흩어졌다." },
        { role: "invitation", text: "누군가 다시 탑 꼭대기에 올라 종을 울려야만 했다." },
        { role: "handoff", text: "이제 어린 등대지기가 부싯돌을 쥐고 문을 연다." },
      ],
    });
    expect(openingAuthoringStatus(pBookConfirm).hasStorybook).toBe(true);
    expect(romanceCompletionGaps(pBookConfirm).some((g) => g.includes("오프닝"))).toBe(false);
    expect(jrpgCompletionGaps(pBookConfirm).some((g) => g.includes("오프닝"))).toBe(false);

    const pBookAuto = liteClone(sharedBlank);
    getTool("make_opening_storybook")!.run(pBookAuto, {
      progression: "auto",
      slides: [
        { role: "world", text: "오래전 등대섬에는 꺼지지 않는 푸른 불꽃이 있었다." },
        { role: "rupture", text: "폭풍이 몰아치던 밤 마지막 불씨가 바다로 흩어졌다." },
        { role: "stakes", text: "항로가 닫히자 섬의 배들은 어디로도 떠나지 못했다." },
        { role: "handoff", text: "이제 어린 등대지기가 부싯돌을 쥐고 문을 연다." },
      ],
    });
    expect(assessOpeningQuality(pBookAuto.system.opening).ok).toBe(true);
  });
});
