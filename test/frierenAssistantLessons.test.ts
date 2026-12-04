import { describe, expect, it } from "vitest";
import { freshBlankProject } from "./support/blankProject";
import { runTool } from "@/editor/tools";
import { createInterpreter } from "@/player/interpreter";
import { startSession } from "@/project/session";
import { resolveAppearancePortrait } from "@/project/characterAppearances";
import { collectUsedUploadedAssetIds } from "@/project/webExportAssets";
import { lintScenePolish } from "@/project/lint/scenePolishLint";
import { compileSimplePage } from "@/editor/tools/eventCompile";
import type { Command, EventPage, GameEvent, Project, UploadedAsset } from "@/project/types";

function withHeroAppearance(project: Project): void {
  const uploaded = project.assets.uploaded as Record<string, UploadedAsset>;
  for (const id of ["bust_base", "bust_smug", "bust_wistful"]) {
    uploaded[id] = {
      id,
      name: id,
      kind: "faceset",
      dataUrl: "data:image/png;base64,iVBORw0KGgo=",
      meta: { width: 144, height: 144, nativeGaze: "right" },
    };
  }
  project.database.characterAppearances = [
    {
      id: "app_hero",
      name: "프리렌",
      bust: { resourceId: "bust_base" },
      portraitExpressions: {
        bust: { base: "bust_base", smug: "bust_smug", wistful: "bust_wistful" },
      },
    },
  ];
}

function makeEvent(id: string, commands: Command[]): GameEvent {
  const page: EventPage = {
    id: `${id}_p0`,
    name: "main",
    conditions: [],
    trigger: { kind: "action" },
    priority: "same",
    graphic: { transparent: true },
    movement: { type: "fixed", speed: 3, frequency: 3 },
    commands,
  };
  return { id, name: id, x: 2, y: 2, pages: [page] };
}

describe("frierenAssistantLessons — 조수·런타임·린트 실전 교훈 수정", () => {
  it("set_project_settings(dialogue.style) clears conflicting meta.oprnVnLook and get_project_summary exposes vnLook", () => {
    const ctx = { project: freshBlankProject() };
    ctx.project.meta.oprnVnLook = { version: 1, preset: "bar-tab", nameplate: "pill" };

    const beforeInfo = runTool(ctx, "get_project_summary", {});
    expect((beforeInfo.data as { appearance: { vnLook: { preset: string } | null } }).appearance.vnLook?.preset).toBe("bar-tab");

    const updated = runTool(ctx, "set_project_settings", {
      dialogue: { style: "pixel-cinematic" },
    }, { dryRun: false });
    expect(updated.summary).toContain("VN 룩 해제");
    expect(ctx.project.system.dialogueStyle).toBe("pixel-cinematic");
    expect(ctx.project.meta.oprnVnLook).toBeUndefined();

    const afterInfo = runTool(ctx, "get_project_summary", {});
    expect((afterInfo.data as { appearance: { vnLook: unknown } }).appearance.vnLook).toBeNull();
  });

  it("changeFace honors appearanceId+expression and registered expression resourceId without breaking fallback", () => {
    const project = freshBlankProject();
    withHeroAppearance(project);

    expect(resolveAppearancePortrait(project, "app_hero", "bust", "smug")?.resourceId).toBe("bust_smug");
    expect(resolveAppearancePortrait(project, "app_hero", "bust", "unknown")?.resourceId).toBe("bust_base");

    // 1) appearanceId + expression
    const stepExpr = createInterpreter(
      [
        { kind: "changeFace", appearanceId: "app_hero", expression: "wistful", resourceId: "", presentation: "bust", position: "right", flipHorizontally: false },
        { kind: "text", speaker: "프리렌", body: "그렇구나." },
      ],
      startSession(project, 1),
      project,
    ).start();
    expect(stepExpr.kind).toBe("text");
    if (stepExpr.kind === "text") {
      expect(stepExpr.face?.resourceId).toBe("bust_wistful");
    }

    // 2) appearanceId + explicit expression resourceId in portraitExpressions
    const stepExplicit = createInterpreter(
      [
        { kind: "changeFace", appearanceId: "app_hero", resourceId: "bust_smug", presentation: "bust", position: "right", flipHorizontally: true },
        { kind: "text", speaker: "프리렌", body: "후후." },
      ],
      startSession(project, 1),
      project,
    ).start();
    expect(stepExplicit.kind).toBe("text");
    if (stepExplicit.kind === "text") {
      expect(stepExplicit.face?.resourceId).toBe("bust_smug");
      expect(stepExplicit.face?.flipHorizontally).toBe(true);
    }

    // 3) appearanceId + unrelated legacy fallback resourceId still resolves appearance default
    const stepFallback = createInterpreter(
      [
        { kind: "changeFace", appearanceId: "app_hero", resourceId: "legacy_other_face", presentation: "bust", position: "left", flipHorizontally: false },
        { kind: "text", speaker: "프리렌", body: "기본 표정." },
      ],
      startSession(project, 1),
      project,
    ).start();
    expect(stepFallback.kind).toBe("text");
    if (stepFallback.kind === "text") {
      expect(stepFallback.face?.resourceId).toBe("bust_base");
    }
  });

  it("compileSimplePage strips conflicting appearanceId when explicit resourceId is given on changeFace", () => {
    const warnings: string[] = [];
    const page = compileSimplePage(
      "ev_frieren_p0",
      "프리렌",
      {
        commands: [
          { kind: "changeFace", appearanceId: "app_hero", resourceId: "bust_smug", position: "right" } as unknown as Command,
          { kind: "text", speaker: "프리렌", body: "마도서다." },
        ],
      },
      { transparent: true },
      { warnings, injectFace: false },
    );
    const face = page.commands[0] as Extract<Command, { kind: "changeFace" }>;
    expect(face.resourceId).toBe("bust_smug");
    expect(face.appearanceId).toBeUndefined();
    expect(face.flipHorizontally).toBe(false);
    expect(warnings.some((w) => w.includes("appearanceId"))).toBe(true);
  });

  it("collectUsedUploadedAssetIds tolerates uploaded assets missing meta", () => {
    const project = freshBlankProject();
    (project.assets.uploaded as Record<string, unknown>).raw_bust = {
      id: "raw_bust",
      name: "raw_bust",
      kind: "faceset",
      dataUrl: "data:image/png;base64,iVBORw0KGgo=",
    };
    const map = project.maps[project.startMapId]!;
    map.events.push(makeEvent("ev_raw", [
      { kind: "changeFace", resourceId: "raw_bust", position: "left", flipHorizontally: false },
      { kind: "text", body: "안녕" },
    ]));
    expect(() => collectUsedUploadedAssetIds(project)).not.toThrow();
    expect(collectUsedUploadedAssetIds(project).has("raw_bust")).toBe(true);
  });

  it("lintScenePolish catches vnLook override, shadowed changeFace, uploaded nativeGaze double-flip, and diagonal river seams", () => {
    const project = freshBlankProject();
    withHeroAppearance(project);
    project.system.dialogueStyle = "pixel-cinematic";
    project.meta.oprnVnLook = { version: 1, preset: "bar-tab" };

    const map = project.maps[project.startMapId]!;
    map.events.push(
      makeEvent("ev_shadowed", [
        { kind: "changeFace", appearanceId: "app_hero", resourceId: "unrelated_face", position: "left", flipHorizontally: false },
        { kind: "changeFace", resourceId: "bust_base", position: "right", flipHorizontally: true },
        { kind: "text", body: "테스트" },
      ]),
    );

    // Create 2 diagonal water checkerboard seams on the ground layer
    const ts = project.tilesets[map.tilesetId]!;
    project.tilesets[map.tilesetId] = {
      ...ts,
      tileMeta: { ...(ts.tileMeta ?? {}), 77: { label: "강물", category: "water" } },
    };
    const w = map.width;
    map.lowerTiles[1 * w + 1] = 77;
    map.lowerTiles[2 * w + 2] = 77;
    map.lowerTiles[3 * w + 3] = 77;

    const codes = new Set(lintScenePolish(project).map((i) => i.code));
    expect(codes.has("scene-vnlook-overrides-dialogue-style")).toBe(true);
    expect(codes.has("scene-changeface-shadowed-resource")).toBe(true);
    expect(codes.has("scene-bust-faces-away")).toBe(true);
    expect(codes.has("scene-river-diagonal-seam")).toBe(true);

    // Fix all four and verify warnings clear
    delete project.meta.oprnVnLook;
    map.events = [
      makeEvent("ev_fixed", [
        { kind: "changeFace", appearanceId: "app_hero", expression: "smug", resourceId: "", position: "right", flipHorizontally: false },
        { kind: "text", body: "해결됨" },
      ]),
    ];
    // Bridge the diagonal water into a clean orthogonal block
    map.lowerTiles[1 * w + 2] = 77;
    map.lowerTiles[2 * w + 1] = 77;
    map.lowerTiles[2 * w + 3] = 77;
    map.lowerTiles[3 * w + 2] = 77;

    const afterCodes = new Set(lintScenePolish(project).map((i) => i.code));
    expect(afterCodes.has("scene-vnlook-overrides-dialogue-style")).toBe(false);
    expect(afterCodes.has("scene-changeface-shadowed-resource")).toBe(false);
    expect(afterCodes.has("scene-bust-faces-away")).toBe(false);
    expect(afterCodes.has("scene-river-diagonal-seam")).toBe(false);
  });
});
