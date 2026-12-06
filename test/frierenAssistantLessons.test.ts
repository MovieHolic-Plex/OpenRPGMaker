import { describe, expect, it } from "vitest";
import { freshBlankProject } from "./support/blankProject";
import { runTool } from "@/editor/tools";
import { createInterpreter } from "@/player/interpreter";
import { startSession } from "@/project/session";
import { resolveAppearancePortrait } from "@/project/characterAppearances";
import { collectUsedUploadedAssetIds } from "@/project/webExportAssets";
import { lintScenePolish } from "@/project/lint/scenePolishLint";
import { textureSunlightArt, type SunlightTextureLike } from "@/project/sunlightArtCanvas";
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

  it("lintScenePolish catches ending-card fadeOut blackout, duplicate epilogue replay, and dev-note action event names", () => {
    const project = freshBlankProject();
    project.endings = [
      {
        id: "end_part1",
        name: "모험의 끝",
        presentation: { backgroundResourceId: "art_ending_ep1" },
        epilogue: [{ kind: "say", text: "중복 에필로그" }],
      } as unknown as Project["endings"][number],
    ];
    const map = project.maps[project.startMapId]!;
    map.events.push(
      makeEvent("ev_ending_bug", [
        { kind: "showPicture", pictureId: 1, resourceId: "art_ending_ep1" } as unknown as Command,
        { kind: "text", body: "긴 여정이 끝났다." },
        { kind: "m2Command", commandId: "m2-202-screen-effect", fields: { effect: "fadeOut" } } as unknown as Command,
        { kind: "triggerEnding", endingId: "end_part1" } as unknown as Command,
      ]),
      {
        ...makeEvent("ev_p3_tavern", [{ kind: "text", body: "어서 오세요." }]),
        name: "ev_p3_tavern — 회상 1~3 트리거",
      },
      {
        ...makeEvent("door_out", [{ kind: "transfer", mapId: map.id, x: 1, y: 1, direction: "down" }]),
        name: "door_out",
      },
    );

    const codes = new Set(lintScenePolish(project).map((i) => i.code));
    expect(codes.has("scene-ending-under-fade")).toBe(true);
    expect(codes.has("scene-ending-duplicate-epilogue")).toBe(true);
    expect(codes.has("scene-event-name-dev-note")).toBe(true);

    // Fix all three: remove fadeOut before triggerEnding, clear duplicate epilogue, use concise Korean event.name
    project.endings[0] = {
      id: "end_part1",
      name: "모험의 끝",
      presentation: { backgroundResourceId: "art_ending_ep1" },
      epilogue: [],
    } as unknown as Project["endings"][number];
    map.events = [
      makeEvent("ev_ending_clean", [
        { kind: "showPicture", pictureId: 1, resourceId: "art_ending_ep1" } as unknown as Command,
        { kind: "text", body: "긴 여정이 끝났다." },
        { kind: "triggerEnding", endingId: "end_part1" } as unknown as Command,
      ]),
      {
        ...makeEvent("ev_p3_tavern", [{ kind: "text", body: "어서 오세요." }]),
        name: "야외 주점",
      },
    ];

    const afterCodes = new Set(lintScenePolish(project).map((i) => i.code));
    expect(afterCodes.has("scene-ending-under-fade")).toBe(false);
    expect(afterCodes.has("scene-ending-duplicate-epilogue")).toBe(false);
    expect(afterCodes.has("scene-event-name-dev-note")).toBe(false);
  });

  it("textureSunlightArt safely handles multi-band/grafted textures without __BASE frame and reads tile frames", () => {
    // 1) Missing or invalid textures never throw
    expect(textureSunlightArt(null, 16, 16)).toBeUndefined();
    expect(textureSunlightArt({ key: "__MISSING" }, 16, 16)).toBeUndefined();

    // 2) Simulated Phaser multi-band grafted texture (no __BASE frame; calling getSourceImage throws!)
    const fakeBandImage = { width: 32, height: 32 } as unknown as CanvasImageSource;
    const bandedTexture: SunlightTextureLike = {
      key: "tex_beodeul_city__grafts_d3aed7ba",
      source: [{ image: fakeBandImage }, { image: fakeBandImage }],
      frames: {
        "42": { source: { image: fakeBandImage }, cutX: 16, cutY: 0 },
      },
      getSourceImage() {
        throw new TypeError("Cannot read properties of undefined (reading 'source')");
      },
    };

    // Mock minimal 2D canvas environment if running in Node without DOM
    const prevDoc = (globalThis as { document?: unknown }).document;
    let drawCalls = 0;
    const fakeCtx = {
      clearRect() {},
      drawImage(_img: unknown, sx: number, sy: number) {
        drawCalls++;
        expect(sx).toBe(16);
        expect(sy).toBe(0);
      },
      getImageData(_x: number, _y: number, w: number, h: number) {
        const data = new Uint8ClampedArray(w * h * 4);
        // Mark bottom-half pixels opaque so rasterSunlightArt produces a non-empty mask
        for (let i = 0; i < data.length; i += 4) data[i + 3] = 255;
        return { width: w, height: h, data };
      },
    };
    (globalThis as { document?: unknown }).document = {
      createElement: () => ({ width: 0, height: 0, getContext: () => fakeCtx }),
    };
    try {
      const art = textureSunlightArt(bandedTexture, 16, 16);
      expect(art).toBeDefined();
      const mask = art!.tileMask(42);
      expect(mask).toBeInstanceOf(Uint8Array);
      expect(mask!.length).toBe(16);
      expect(Array.from(mask!)).toEqual(new Array(16).fill(1));
      expect(drawCalls).toBe(1);
      // Cached second call does not re-draw; missing tile returns null safely
      expect(art!.tileMask(42)).toBe(mask);
      expect(drawCalls).toBe(1);
      expect(art!.tileMask(99999)).toBeNull();
    } finally {
      if (prevDoc === undefined) delete (globalThis as { document?: unknown }).document;
      else (globalThis as { document?: unknown }).document = prevDoc;
    }
  });

  it("exposes new rpg-prestige-and-playtest skill and updated Frieren 20-round lessons via assistant skill tools", () => {
    const ctx = { project: freshBlankProject() };
    const listed = runTool(ctx, "list_assistant_skills", {});
    expect(listed.ok).toBe(true);
    const ids = (listed.data as { skills: Array<{ id: string }> }).skills.map((s) => s.id);
    expect(ids).toContain("rpg-prestige-and-playtest");

    const readFullSkill = (id: string): string => {
      let full = "";
      let offset: number | undefined = 0;
      while (offset !== undefined) {
        const res = runTool(ctx, "read_assistant_skill", offset ? { id, offset } : { id });
        expect(res.ok).toBe(true);
        const data = res.data as { content: string; nextOffset: number | null };
        full += data.content;
        offset = data.nextOffset ?? undefined;
      }
      return full;
    };

    const prestigeText = readFullSkill("rpg-prestige-and-playtest");
    expect(prestigeText).toContain("gilded");
    expect(prestigeText).toContain("scene-ending-duplicate-epilogue");

    const stagedText = readFullSkill("staged-cutscene-choreography");
    expect(stagedText).toContain("48512");
  });
});
