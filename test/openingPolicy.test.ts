import { describe, expect, it } from "vitest";
import { createBlankProject } from "@/project/defaults";
import type { Project } from "@/project/types";
import { resolveOpeningPolicy } from "@/ai/v2/request/openingPolicy";
import { buildV2SystemPrompt } from "@/ai/v2/prompt/systemPrompt";
import { exposeV2Tools } from "@/ai/v2/tools/toolExposure";
import { createV2Tools } from "@/ai/v2/tools/verbs";
import { V2Session } from "@/ai/v2/turn/session";
import { DIRECTOR_TEMPLATES, OPENING_DIRECTOR_TOOLS } from "@/editor/tools/openingDirectorTools";
import { validateOpeningAnimatic } from "@/project/openingAnimatic";
import { isMovingPictureShot } from "@/project/openingQuality";
import { OPENING_STAGE_TOOLS } from "@/editor/tools/openingStageTools";
import { coerceToolArgs } from "@/ai/piAgent/argCoerce";
import { declared } from "./support/declare";

describe("openingPolicy", () => {
  // 2026-11-30 §10 1번: 오프닝 일인지는 낱말이 아니라 모델의 선언(topics·kits opening)이 정한다.
  declared("새 게임 오프닝 만들어 줘", { scope: "edit", topics: ["opening"], kits: ["opening"] });
  it("gives every model the same opening tools — only image generation hides generate_art (no model-name tiers)", () => {
    const p = createBlankProject() as Project;
    const runExposure = (model: string, canGenerateImages: boolean) => {
      const env = {
        ctx: { project: p, currentMapId: p.startMapId, assistantRun: true },
        request: { task: "새 게임 오프닝 만들어 줘", provider: "local-cli:claude", model, mapIds: [], project: p, projectKey: "policy-test" },
        canGenerateImages,
        ...(canGenerateImages ? { generateImage: async () => ({ dataUrl: "", mimeType: "image/png", model: "mock", provider: "mock" }) } : {}),
        emit() {},
        record() {},
        sideChat: async () => "{}",
        render: async () => "",
        checkpoint: async () => {},
      } as never;
      const exposed = exposeV2Tools(env, createV2Tools(env, new V2Session()));
      return new Set([...exposed.tools.map((t) => t.name), ...exposed.offered]);
    };
    const smallNoImg = runExposure("gemini-3.8-flash", false);
    const bigWithImg = runExposure("claude-sonnet-5-5", true);
    for (const tool of ["compose_opening", "author_opening_stage", "animate_opening_camera", "upsert_opening_layer"]) {
      expect(smallNoImg.has(tool), tool).toBe(true);
      expect(bigWithImg.has(tool), tool).toBe(true);
    }
    expect(smallNoImg.has("generate_art")).toBe(false);
    expect(bigWithImg.has("generate_art")).toBe(true);
  });

  it("compose_opening builds full-bleed 480x270 animatics without pixelGrid and preserves stage", () => {
    const p = createBlankProject() as Project;
    p.system.opening = {
      enabled: true,
      skippable: true,
      scenes: [],
      stage: { mapId: p.startMapId, eventId: "ev_stage" },
    };
    p.assets.uploaded["cg-1"] = {
      id: "cg-1",
      kind: "backdrop",
      name: "cg.png",
      mimeType: "image/png",
      dataUrl: "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=",
      width: 480,
      height: 270,
    };
    const compose = OPENING_DIRECTOR_TOOLS.find((t) => t.name === "compose_opening")!;
    const out = compose.run(p, {
      bpm: 80,
      shots: [
        { template: "night-sky", motion: "tilt-down", fx: ["stars", "meteors"], captions: ["별빛이 항구 위로 내려앉던 밤."], sfx: "bell" },
        { template: "key-cg", resourceId: "cg-1", motion: "zoom-in", fx: ["shaft", "dust"], captions: ["등대 너머 바다로 유성이 떨어졌다."], sfx: "gong" },
        { template: "map-tour", motion: "pan-right", fx: ["night-tint", "sparks"], captions: ["항구 광장의 불빛이 깨어난다."] },
        { template: "title-card", mood: "noir", title: "붉은 안개의 요새", subtitle: "사라진 성주의 밀서", fx: ["rain", "flash-hit"], sfx: "impact" },
      ],
    });
    expect(out.summary).toContain("4샷");
    expect(p.system.opening?.scenes.length).toBe(4);
    expect(p.system.opening?.stage).toEqual({ mapId: p.startMapId, eventId: "ev_stage" });
    const titleLayers = p.system.opening?.scenes[3]?.composition?.layers ?? [];
    expect(titleLayers.some((l) => l.resourceId === "oprn-pano-night")).toBe(false);
    for (const scene of p.system.opening?.scenes ?? []) {
      expect(scene.kind).toBe("animatic");
      expect(scene.composition?.width).toBe(480);
      expect(scene.composition?.height).toBe(270);
      expect(scene.composition?.upscale).toBe("smooth");
      expect(scene.composition?.pixelGrid).toBeUndefined();
    }
  });

  it("argCoerce preserves author_opening_stage beats[].kind = say", () => {
    const stageTool = OPENING_STAGE_TOOLS.find((t) => t.name === "author_opening_stage")!;
    const { args: coerced } = coerceToolArgs(stageTool.parameters, {
      beats: [{ kind: "say", speaker: "어부", text: "방금 등대 쪽 하늘 봤어?" }],
    });
    expect(((coerced as Record<string, unknown>).beats as Array<{ kind: string; text?: string }>)[0]?.kind).toBe("say");
    expect(((coerced as Record<string, unknown>).beats as Array<{ kind: string; text?: string }>)[0]?.text).toBe("방금 등대 쪽 하늘 봤어?");
  });

  it("adapts v2 system prompt guidance to image generation only", () => {
    const p = createBlankProject() as Project;
    const noImg = buildV2SystemPrompt(p, p.startMapId, "새 게임 오프닝 만들어 줘", undefined, "k", { model: "gemini-4-neon", canGenerateImages: false }).join("\n");
    expect(noImg).toContain("Opening (use compose_opening first)");
    expect(noImg).toContain("No image generation in this run");
    expect(noImg).not.toMatch(/(high|medium) tier/u);
    const withImg = buildV2SystemPrompt(p, p.startMapId, "새 게임 오프닝 만들어 줘", undefined, "k", { model: "claude-haiku-5-5", canGenerateImages: true }).join("\n");
    expect(withImg).toContain("Opening (use compose_opening first)");
    expect(withImg).toContain("generate_art{target:'opening'");
    expect(withImg).toContain("referenceResourceId");
  });

  it("resolves only the image-generation flags", () => {
    expect(resolveOpeningPolicy({ canGenerateImages: false })).toEqual({ canGenerateImages: false, allowGeneratedOpeningCg: false });
    expect(resolveOpeningPolicy({ canGenerateImages: true })).toEqual({ canGenerateImages: true, allowGeneratedOpeningCg: true });
  });

  it("compose_opening honors explicit entry (including new-game) and preserves existing attract config when omitted", () => {
    const p = createBlankProject() as Project;
    p.system.opening = {
      enabled: true,
      skippable: true,
      entry: { mode: "attract", idleMs: 12000, repeatDelayMs: 25000 },
      scenes: [],
    };
    const compose = OPENING_DIRECTOR_TOOLS.find((t) => t.name === "compose_opening")!;
    compose.run(p, { shots: [{ template: "title-card", title: "테스트" }] });
    expect(p.system.opening?.entry).toEqual({ mode: "attract", idleMs: 12000, repeatDelayMs: 25000 });

    compose.run(p, { entry: "new-game", shots: [{ template: "title-card", title: "테스트" }] });
    expect(p.system.opening?.entry).toBeUndefined();

    compose.run(p, { entry: "before-title", shots: [{ template: "title-card", title: "테스트" }] });
    expect(p.system.opening?.entry).toEqual({ mode: "before-title" });
  });

  it("author_opening_stage keeps walkable startPos intact and snaps unwalkable startPos", () => {
    const p = createBlankProject() as Project;
    const origPos = { ...p.startPos };
    const stageTool = OPENING_STAGE_TOOLS.find((t) => t.name === "author_opening_stage")!;
    stageTool.run(p, { mapId: p.startMapId, beats: [{ kind: "wait", ms: 300 }] });
    expect(p.startPos).toEqual(origPos);
    expect(p.system.opening?.stage).toMatchObject({ mapId: p.startMapId, x: origPos.x, y: origPos.y });

    // Out-of-bounds startPos should snap to a passable tile on startMap
    p.startPos = { x: -1, y: -1 };
    stageTool.run(p, { mapId: p.startMapId, beats: [{ kind: "wait", ms: 300 }] });
    expect(p.startPos.x).toBeGreaterThanOrEqual(0);
    expect(p.startPos.y).toBeGreaterThanOrEqual(0);
  });

  it("exposes the animatic tools when request.model is omitted", () => {
    const p = createBlankProject() as Project;
    const env = {
      ctx: { project: p, currentMapId: p.startMapId, assistantRun: true },
      request: { task: "새 게임 오프닝 만들어 줘", provider: "anthropic", mapIds: [], project: p, projectKey: "default-model-test" },
      canGenerateImages: false,
      emit() {},
      record() {},
      sideChat: async () => "{}",
      render: async () => "",
      checkpoint: async () => {},
    } as never;
    const exposed = exposeV2Tools(env, createV2Tools(env, new V2Session()));
    const visible = new Set([...exposed.tools.map((t) => t.name), ...exposed.offered]);
    expect(visible.has("animate_opening_camera")).toBe(true);
  });

  it("composes and validates all 60+ director templates without errors", () => {
    const compose = OPENING_DIRECTOR_TOOLS.find((t) => t.name === "compose_opening")!;
    const p = createBlankProject() as Project;
    p.assets.uploaded["cg-1"] = {
      id: "cg-1",
      kind: "backdrop",
      name: "cg1.png",
      mimeType: "image/png",
      dataUrl: "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNkYAAAAAYAAjCB0C8AAAAASUVORK5CYII=",
      width: 480,
      height: 270,
    };
    p.assets.uploaded["cg-2"] = { ...p.assets.uploaded["cg-1"], id: "cg-2", name: "cg2.png" };
    expect(DIRECTOR_TEMPLATES.length).toBeGreaterThanOrEqual(66);
    for (const template of DIRECTOR_TEMPLATES) {
      compose.run(p, {
        bpm: 92,
        shots: [
          {
            template,
            resourceId: "cg-1",
            afterResourceId: "cg-2",
            title: "테스트 타이틀",
            subtitle: "부제목",
            captions: ["첫 번째 대사", "두 번째 대사"],
            durationMs: 2400,
          },
        ],
      });
      const scene = p.system.opening?.scenes[0];
      expect(scene?.kind, template).toBe("animatic");
      expect(scene?.composition, template).toBeDefined();
      expect(() => validateOpeningAnimatic(scene!.composition!, scene!.durationMs), template).not.toThrow();
      if (template !== "title-card") {
        expect(isMovingPictureShot(scene!), `${template} should count as moving shot`).toBe(true);
      }
    }
  });
});
