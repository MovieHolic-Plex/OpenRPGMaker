// Declarative 3D / 2.5D Multi-Engine Opening Authoring Tools (`recommend_opening_engine`, `compose_3d_opening`).
// Pairs cleanly with `compose_opening` (2D 60-technique / 14-archetype timeline) so AI assistants and editors
// can pick the best opening engine for any game genre and author a full WebGL Pro opening in one declarative call.
import { STARTER_TITLE_BGM_ID } from "@/assets/bgmStarterTracks";
import { keepOpeningStage, type CinematicScene, type CinematicSequence } from "@/project/cinematicSettings";
import { validateOpeningAnimatic, type OpeningAnimatic } from "@/project/openingAnimatic";
import {
  ALL_3D_MODULE_KINDS,
  HD2D_BUNDLED_ASSET_MAP,
  HD2D_CHARACTER_PRESETS,
  normalizeOpening3DSpecInput,
  OPENING_2D_ARCHETYPES,
  OPENING_3D_ENGINE_KINDS,
  OPENING_ENGINE_CATALOG,
  opening3DTotalDurationMs,
  PIXELATED_3D_MODULE_KINDS,
  PS1_MODULE_KINDS,
  recommendOpeningEngine,
  validateOpening3DSpec,
  VOXEL_MODULE_KINDS,
  type Opening3DEngineSpec,
} from "@/project/openingEngineCatalog";
import type { Project } from "@/project/types";
import { resolveOpeningStageSize } from "./openingStageAdapt";
import { ToolError, type JsonSchema, type ToolDefinition, type ToolExecResult } from "./types";

const recommendSchema: JsonSchema = {
  type: "object",
  properties: {
    genre: { type: "string", description: "게임 장르 (예: 정통 JRPG, 사이버펑크 느와르, 해양 모험, 동화 SRPG, 비주얼노벨 추리)" },
    setting: { type: "string", description: "세계관·배경 (예: 새벽 항구 마을, 네온 메가시티, 황혼 군도 등대, 부유섬 신사)" },
    mood: { type: "string", description: "분위기 (예: dawn, dusk, noir, cozy, epic, horror)" },
    stylePreference: { type: "string", description: "사용자가 명시한 화풍·엔진 선호 (예: hd-2d, ps1, pixel3d, voxel, 2d)" },
  },
};

const compose3dSchema: JsonSchema = {
  type: "object",
  required: ["spec"],
  properties: {
    shotId: { type: "string", description: "생성할 오프닝 씬 ID (생략 시 'opening_<engine>')" },
    target: { type: "string", enum: ["opening", "title-intro"], description: "기록 대상 시퀀스 (기본 'opening')" },
    musicResourceId: { type: "string", description: "오프닝 배경음악 resourceId (생략 시 기존 오프닝 BGM 또는 기본 타이틀 BGM 유지)" },
    skippable: { type: "boolean", description: "Esc/탭으로 건너뛰기 허용 여부 (기본 true)" },
    width: { type: "number", description: "논리 무대 너비 (기본 프로젝트 playResolution 또는 1280)" },
    height: { type: "number", description: "논리 무대 높이 (기본 프로젝트 playResolution 또는 720)" },
    spec: {
      type: "object",
      required: ["engine", "title", "shots"],
      description:
        "5대 오프닝 엔진 중 3D/2.5D 선언형 명세. engine: 'hd2d-diorama' | 'depth-mesh-25d' | 'ps1-retro-3d' | 'pixelated-3d' | 'voxel-baked-ao'.",
      properties: {
        engine: { type: "string", enum: [...OPENING_3D_ENGINE_KINDS] },
        title: { type: "string" },
        subtitle: { type: "string" },
        tag: { type: "string" },
        mood: { type: "string" },
        fogColor: { type: "string" },
        displacementScale: { type: "number" },
        world: {
          type: "object",
          description: "HD-2D 지형 설정 (groundTile, terraces, water, roads)",
          properties: {
            groundTile: { type: "string" },
            terraces: {
              type: "array",
              items: {
                type: "object",
                properties: {
                  x: { type: "number" },
                  z: { type: "number" },
                  w: { type: "number" },
                  d: { type: "number" },
                  h: { type: "number" },
                  stairs: {
                    type: "object",
                    properties: {
                      x: { type: "number" },
                      w: { type: "number" },
                    },
                  },
                },
              },
            },
            water: {
              type: "array",
              items: {
                type: "object",
                properties: {
                  x: { type: "number" },
                  z: { type: "number" },
                  w: { type: "number" },
                  d: { type: "number" },
                  bridgeAtZ: { type: "number" },
                },
              },
            },
            roads: {
              type: "array",
              items: {
                type: "object",
                properties: {
                  x: { type: "number" },
                  z: { type: "number" },
                  y: { type: "number" },
                  w: { type: "number" },
                  d: { type: "number" },
                },
              },
            },
          },
        },
        placements: {
          type: "array",
          description: "For hd2d-diorama: sprite placements (church-native, brick-native, cream-native, ochre-native, cabin-native, tree-oak, tree-emerald, birch_tree, well_wooden_roof, campfire, bell_post_harbor, flowerbed, barrel, etc.).",
          items: {
            type: "object",
            properties: {
              assetId: { type: "string", description: "Bundled HD-2D assetId (e.g. church-native, brick-native, cabin-native, tree-oak, well_wooden_roof, campfire) or uploaded resourceId." },
              x: { type: "number" },
              z: { type: "number" },
              y: { type: "number" },
              scale: { type: "number" },
            },
          },
        },
        lamps: {
          type: "array",
          items: {
            type: "object",
            properties: {
              x: { type: "number" },
              z: { type: "number" },
              y: { type: "number" },
              color: { type: "string" },
              intensity: { type: "number" },
            },
          },
        },
        actors: {
          type: "array",
          description: "For hd2d-diorama: walking 24x32 billboard actors.",
          items: {
            type: "object",
            properties: {
              characterId: { type: "string", description: "Preset id: hero_boy | hero_girl | knight | mage | ranger | cleric | merchant | elder | sailor | blacksmith | guard | noble." },
              from: { type: "array", items: { type: "number" }, description: "[x, z] start ground coordinates." },
              to: { type: "array", items: { type: "number" }, description: "[x, z] end ground coordinates." },
              y: { type: "number" },
              dir: { type: "string", enum: ["down", "up", "left", "right"] },
              scale: { type: "number" },
              startTime: { type: "number" },
              endTime: { type: "number" },
            },
          },
        },
        modules: {
          type: "array",
          description: "3D scene modules for ps1-retro-3d (cyber-tower, neon-sign, monorail-viaduct, monolith-spire, hover-drone, orbital-planet), pixelated-3d (cliff-island, lighthouse, cottage, stone-ruins, pine-grove, wooden-pier, sailboat, sky-airship, sky-lanterns), or voxel-baked-ao (sky-island, river-waterfall, citadel-keep, torii-shrine, timber-forge, windmill, cherry-blossom, autumn-maple, emerald-pine, lantern-post, voxel-airship).",
          items: {
            type: "object",
            properties: {
              kind: { type: "string", enum: [...ALL_3D_MODULE_KINDS] },
              x: { type: "number" },
              y: { type: "number" },
              z: { type: "number" },
              w: { type: "number" },
              h: { type: "number" },
              d: { type: "number" },
              radius: { type: "number" },
              height: { type: "number" },
              scale: { type: "number" },
              rotY: { type: "number" },
              variant: { type: "string" },
              color: { type: "string" },
              label: { type: "string" },
              speed: { type: "number" },
              roof: { type: "string" },
              count: { type: "number" },
              from: { type: "array", items: { type: "number" } },
              to: { type: "array", items: { type: "number" } },
            },
          },
        },
        shots: {
          type: "array",
          description: "1..8 3D/2.5D camera shots (total >= 8s recommended; include subtitle on story shots).",
          items: {
            type: "object",
            properties: {
              duration: { type: "number", description: "Shot duration in seconds (1..30, e.g. 4.5)." },
              camFrom: { type: "array", items: { type: "number" }, description: "[x, y, z] camera start position." },
              camTo: { type: "array", items: { type: "number" }, description: "[x, y, z] camera end position." },
              lookFrom: { type: "array", items: { type: "number" }, description: "[x, y, z] look-at start target." },
              lookTo: { type: "array", items: { type: "number" }, description: "[x, y, z] look-at end target." },
              roll: { type: "array", items: { type: "number" } },
              focusDist: { type: "number" },
              subtitle: { type: "string", description: "On-screen narrative subtitle for this shot (<= 200 chars)." },
              showTitle: { type: "boolean", description: "Show title/subtitle overlay on this shot (typically last shot)." },
              resourceId: { type: "string", description: "For depth-mesh-25d: image resourceId." },
              depthResourceId: { type: "string", description: "Optional grayscale depth-map resourceId for depth-mesh-25d." },
              chapter: { type: "string" },
              chapterTitle: { type: "string" },
              chapterCoords: { type: "string" },
              rain: { type: "boolean" },
              camera: {
                type: "object",
                description: "Camera rig for depth-mesh-25d (or alias for camFrom/camTo/lookFrom/lookTo).",
                properties: {
                  from: { type: "array", items: { type: "number" } },
                  to: { type: "array", items: { type: "number" } },
                  lookFrom: { type: "array", items: { type: "number" } },
                  lookTo: { type: "array", items: { type: "number" } },
                },
              },
            },
          },
        },
      },
    },
  },
};

export const recommendOpeningEngineTool: ToolDefinition = {
  name: "recommend_opening_engine",
  description:
    "게임 장르·세계관·분위기에 가장 어울리는 OPRN 5대 핵심 오프닝 엔진(HD-2D 디오라마, 2D 60기법+14양식+Depth-V2, PS1 레트로 3D, RenderPixelatedPass 3D, Ultra-HD 마이크로 복셀 v2)을 추천하고, 사용 가능한 프리팹·HD-2D 실전 에셋 ID·다음 호출 도구를 반환한다.",
  mode: "read",
  parameters: recommendSchema,
  run(_project: Project, args: Record<string, unknown>): ToolExecResult {
    const rec = recommendOpeningEngine({
      genre: typeof args.genre === "string" ? args.genre : undefined,
      setting: typeof args.setting === "string" ? args.setting : undefined,
      mood: typeof args.mood === "string" ? args.mood : undefined,
      stylePreference: typeof args.stylePreference === "string" ? args.stylePreference : undefined,
    });
    const chosen = OPENING_ENGINE_CATALOG.find((e) => e.id === rec.primary)!;
    const approachSummary = (rec.approaches ?? [])
      .map((a, idx) => `[방식 ${idx + 1}: ${a.label} → ${a.tool}${a.engine ? ` (${a.engine})` : ""}${a.templates?.length ? ` {${a.templates.join(", ")}}` : ""}]`)
      .join(" / ");
    return {
      summary: `추천 오프닝 엔진: ${chosen.label} (${rec.specEngine ?? rec.primary}) → 기본 도구: ${rec.tool}. ${rec.reason}${approachSummary ? ` 선택 가능한 연출 방식: ${approachSummary}` : ""}`,
      data: {
        recommendation: rec,
        approaches: rec.approaches ?? [],
        suggestedTemplates: rec.suggestedTemplates ?? [],
        engines: OPENING_ENGINE_CATALOG,
        archetypes2d: OPENING_2D_ARCHETYPES,
        hd2dBundledAssets: Object.keys(HD2D_BUNDLED_ASSET_MAP),
        hd2dCharacterPresets: HD2D_CHARACTER_PRESETS,
        moduleCatalog: {
          "ps1-retro-3d": [...PS1_MODULE_KINDS],
          "pixelated-3d": [...PIXELATED_3D_MODULE_KINDS],
          "voxel-baked-ao": [...VOXEL_MODULE_KINDS],
        },
      },
    };
  },
};

export const compose3DOpeningTool: ToolDefinition = {
  name: "compose_3d_opening",
  description:
    "HD-2D 디오라마(실제 OPRN 에셋)·PS1 레트로 3D·RenderPixelatedPass 3D·Ultra-HD 마이크로 복셀 v2·Depth-Mesh 2.5D 중 하나의 선언형 JSON 명세를 1회 호출로 프로젝트 오프닝에 조립·검증한다.",
  mode: "write",
  parameters: compose3dSchema,
  run(draft: Project, args: Record<string, unknown>): ToolExecResult {
    const fallbackTitle =
      draft.system.titleScreen?.title?.trim()
      || draft.gameBlueprint?.title?.trim()
      || draft.meta.title?.trim()
      || "Opening";
    const rawSpec = normalizeOpening3DSpecInput(args.spec, fallbackTitle);
    try {
      validateOpening3DSpec(rawSpec, "spec");
    } catch (err) {
      throw new ToolError(err instanceof Error ? err.message : String(err), { code: "INVALID_ARGS" });
    }
    const spec = structuredClone(rawSpec) as Opening3DEngineSpec;
    const shotId =
      typeof args.shotId === "string" && args.shotId.trim()
        ? args.shotId.trim()
        : `opening_${spec.engine.replace(/[^a-z0-9]/gi, "_")}`;
    const target = args.target === "title-intro" ? "title-intro" : "opening";
    const durationMs = opening3DTotalDurationMs(spec);

    const stage = resolveOpeningStageSize(draft, {
      width: typeof args.width === "number" ? args.width : 1280,
      height: typeof args.height === "number" ? args.height : 720,
    });
    const composition: OpeningAnimatic = {
      width: stage.width,
      height: stage.height,
      background: "#06080d",
      layers: [],
      engine3d: spec,
    };
    try {
      validateOpeningAnimatic(composition, durationMs, "composition");
    } catch (err) {
      throw new ToolError(err instanceof Error ? err.message : String(err), { code: "INVALID_ARGS" });
    }

    const firstSubtitle = spec.shots.find((s) => typeof s.subtitle === "string" && s.subtitle.trim())?.subtitle?.trim() ?? spec.title;
    const scene: CinematicScene = {
      id: shotId,
      kind: "animatic",
      narration: firstSubtitle,
      durationMs,
      composition,
    };

    const existing = target === "title-intro" ? draft.system.titleIntro : draft.system.opening;
    const musicId =
      typeof args.musicResourceId === "string" && args.musicResourceId.trim()
        ? args.musicResourceId.trim()
        : existing?.musicResourceId ?? draft.system.titleScreen?.musicResourceId ?? STARTER_TITLE_BGM_ID;

    const nextSeqBase: CinematicSequence = {
      enabled: true,
      skippable: typeof args.skippable === "boolean" ? args.skippable : true,
      ...(musicId ? { musicResourceId: musicId } : {}),
      scenes: [scene],
      ...(existing?.entry ? { entry: existing.entry } : {}),
    };
    const nextSeq = target === "opening" ? keepOpeningStage(existing, nextSeqBase) : nextSeqBase;

    if (target === "title-intro") draft.system.titleIntro = nextSeq;
    else {
      draft.system.opening = nextSeq;
      delete draft.meta.oprnOpeningBook;
    }

    const sampleTimes = [
      Math.round(durationMs * 0.16),
      Math.round(durationMs * 0.48),
      Math.round(durationMs * 0.84),
    ];

    return {
      summary: `${spec.engine} 오프닝 「${spec.title}」 조립 완료 (${(durationMs / 1000).toFixed(1)}초, ${spec.shots.length}샷, shotId: ${shotId}). preview_opening_animatic({ shotId: "${shotId}", atMs: [${sampleTimes.join(", ")}] })로 실제 프레임을 검수하세요.`,
      data: {
        shotId,
        target,
        engine: spec.engine,
        durationMs,
        shotCount: spec.shots.length,
        musicResourceId: musicId,
        recommendedPreviewAtMs: sampleTimes,
      },
    };
  },
};

export const OPENING_3D_TOOLS: readonly ToolDefinition[] = [
  recommendOpeningEngineTool,
  compose3DOpeningTool,
];
