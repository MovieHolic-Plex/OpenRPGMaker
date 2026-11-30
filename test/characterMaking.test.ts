import { describe, expect, it, beforeEach } from "vitest";
import { runTool } from "@/editor/tools/toolRunner";
import { createBlankProject } from "@/project/defaults";
import type { Command, Project } from "@/project/types";
import type { CinematicStillResult } from "@/editor/openingImageGeneration";
import type { ToolContext } from "@/editor/tools/types";
import { facelessFitCharacters, facelessNewAppearances, makeCharacters, misfitCharacters, drawFaces, pointFacesAtAppearance } from "../scripts/lib/piCharacterMaking";
import { reconcileFaceWithCharset, reviewedCharsetFaceRow } from "@/assets/reviewedCharsetFaces";
import { reconcileSharedFaceWithCharset } from "@/project/sharedCharacterFaceResolver";
import { queryNpcGraphics, resolveNpcGraphic, unmatchedNpcGraphicTerms, withNpcGraphicCatalogFilter } from "@/assets/charsetQuery";
import { characterRoleOf, chipFitsRole, charsetEntryOf } from "@/ai/characterFit";
import { compileSimplePage } from "@/editor/tools/eventCompile";
import { resolveActorAppearance } from "@/project/characterAppearances";
import { repairFaceMatches } from "@/project/faceMatchRepair";
import { pointPairedFacesAtAppearance } from "@/editor/characterAppearanceGeneration";
import { resizeMap } from "@/editor/actions";
import { editorState } from "@/editor/editorState";
import { clearSelectionRegion, copySelection, pasteClipboard, selectTileRegion } from "@/editor/mapClipboard";
import { shiftMapContent } from "@/editor/mapShiftActions";
import { EXTRA_LAYER_KEYS, layerTileAt, setLayerTileAt, setShadowAt, shadowAt } from "@/project/mapLayers";
import { deserialize, serialize } from "@/project/io";
import { store } from "@/project/store";
import { isolateTimers } from "./mergedTeardown";

describe("characterMaking", () => {
  isolateTimers();
  const PNG_1PX = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg==";
  const VILLAGER_WOMAN = "charset:tex_easyrpg_charset_people1:5";
  const DWARF_SMITH = "charset:tex_oprn_charset_fantasy_people1:0";
  function villager(ctx: ToolContext, id: string, name: string, selectionId: string, face?: Record<string, unknown>) {
    const result = runTool(ctx, "make_villager", { mapId: ctx.project.startMapId, id, name, home: { x: 2 + ctx.project.maps[ctx.project.startMapId]!.events.length * 2, y: 3 }, graphic: { selectionId }, dialogue: [{ text: "어서 오세요." }], ...(face ? { face } : {}) }, { dryRun: false });
    expect(result.ok, result.summary).toBe(true);
    return result;
  }
  function faces(project: Project, eventId: string): Extract<Command, { kind: "changeFace" }>[] {
    const event = project.maps[project.startMapId]!.events.find((entry) => entry.id === eventId)!;
    return (event.pages ?? []).flatMap((page) => page.commands).filter((command): command is Extract<Command, { kind: "changeFace" }> => command.kind === "changeFace");
  }
  const drew = (resourceId: string): CinematicStillResult => ({ ok: true, resourceId, name: "얼굴", prompt: "p", dataUrl: PNG_1PX });
  describe("역할에 맞지 않는 칩으로 선 사람을 실행 끝에 만든다", () => {
    it("무기점 주인이 여관 앞치마 칩이면 판정에 걸리고, 대장장이 칩·역할 없는 이름은 걸리지 않는다", () => {
      const base = createBlankProject();
      const ctx: ToolContext = { project: structuredClone(base) };
      const warned = villager(ctx, "ev_weapon", "무기점 주인 도르간", VILLAGER_WOMAN);
      villager(ctx, "ev_smith", "무기점 주인 브론", DWARF_SMITH);
      villager(ctx, "ev_mira", "미라", VILLAGER_WOMAN);
      expect(warned.diff.warnings.some((line) => line.includes("역할과 맞지 않는다"))).toBe(true);
      expect(misfitCharacters(ctx.project, base).map((m) => m.eventId)).toEqual(["ev_weapon"]);
    });

    it("얼굴을 등록한 뒤에만 외형에 넣고 대사 얼굴을 외형으로 돌린다 — 실패하면 원래 얼굴 명령이 그대로다", async () => {
      const base = createBlankProject();
      const ctx: ToolContext = { project: structuredClone(base) };
      villager(ctx, "ev_weapon", "무기점 주인 도르간", VILLAGER_WOMAN, { textureKey: "tex_easyrpg_charset_people1", characterIndex: 5 });
      villager(ctx, "ev_armor", "방어구점 주인 벨몬트", VILLAGER_WOMAN, { textureKey: "tex_easyrpg_charset_people1", characterIndex: 5 });
      const before = faces(ctx.project, "ev_armor").map((command) => command.resourceId);
      const started: string[] = [];
      const outcomes = await makeCharacters(misfitCharacters(ctx.project, base), {
        ctx, runTool: (c, n, a) => runTool(c, n, a, { dryRun: false }), chipsLeft: 5,
        startChip: async (appearanceId) => { started.push(appearanceId); },
        drawFace: async (args) => (args.name as string).includes("벨몬트") ? { ok: false, code: "x", summary: "그림 계정 한도" } : drew("appearance-face_t1"),
      });
      expect(started).toHaveLength(2);
      const weapon = outcomes.find((o) => o.target.eventId === "ev_weapon")!;
      const armor = outcomes.find((o) => o.target.eventId === "ev_armor")!;
      const weaponApp = ctx.project.database.characterAppearances!.find((app) => app.id === weapon.appearanceId)!;
      expect(weaponApp.face?.resourceId).toBe("appearance-face_t1");
      expect(weaponApp.charset?.resourceId).toBe("tex_easyrpg_charset_people1");
      expect(ctx.project.assets.uploaded["appearance-face_t1"]?.kind).toBe("faceset");
      expect(faces(ctx.project, "ev_weapon").length).toBeGreaterThan(0);
      expect(faces(ctx.project, "ev_weapon").every((command) => command.appearanceId === weapon.appearanceId)).toBe(true);
      expect(armor.faceResourceId).toBeUndefined();
      expect(faces(ctx.project, "ev_armor").map((command) => command.resourceId)).toEqual(before);
      expect(faces(ctx.project, "ev_armor").some((command) => command.appearanceId)).toBe(false);
    });

    it("상한을 넘는 사람은 만들지 않고, 모델이 만든 얼굴 없는 외형도 얼굴을 그린다", async () => {
      const base = createBlankProject();
      const ctx: ToolContext = { project: structuredClone(base) };
      villager(ctx, "ev_a", "무기점 주인 A", VILLAGER_WOMAN);
      villager(ctx, "ev_b", "꽃집 소녀 B", VILLAGER_WOMAN);
      const made = await makeCharacters(misfitCharacters(ctx.project, base), { ctx, runTool: (c, n, a) => runTool(c, n, a, { dryRun: false }), chipsLeft: 1, startChip: async () => {}, drawFace: async () => drew("appearance-face_t2") });
      expect(made).toHaveLength(1);
      const chip = runTool(ctx, "generate_walk_chip", { name: "어부 할아버지", description: "old fisherman, straw hat", events: [{ mapId: ctx.project.startMapId, eventId: "ev_b" }] }, { dryRun: false });
      expect(chip.ok, chip.summary).toBe(true);
      const jobs = facelessNewAppearances(ctx.project, base, new Set(made.map((o) => o.appearanceId!)));
      expect(jobs.map((job) => job.target.name)).toEqual(["어부 할아버지"]);
      const [face] = await drawFaces(jobs, { ctx, runTool: (c, n, a) => runTool(c, n, a, { dryRun: false }), drawFace: async () => drew("appearance-face_t3") });
      expect(face!.faceResourceId).toBe("appearance-face_t3");
    });

    it("외형으로 돌린 대사 얼굴은 같은 주민을 다시 갱신해도 남는다", async () => {
      const base = createBlankProject();
      const ctx: ToolContext = { project: structuredClone(base) };
      villager(ctx, "ev_weapon", "무기점 주인 도르간", VILLAGER_WOMAN, { textureKey: "tex_easyrpg_charset_people1", characterIndex: 5 });
      const [made] = await makeCharacters(misfitCharacters(ctx.project, base), { ctx, runTool: (c, n, a) => runTool(c, n, a, { dryRun: false }), chipsLeft: 5, startChip: async () => {}, drawFace: async () => drew("appearance-face_t4") });
      const again = runTool(ctx, "make_villager", { mapId: ctx.project.startMapId, id: "ev_weapon", name: "무기점 주인 도르간", home: { x: 2, y: 3 }, movement: "fixed" }, { dryRun: false });
      expect(again.ok, again.summary).toBe(true);
      expect(faces(ctx.project, "ev_weapon").some((command) => command.appearanceId === made!.appearanceId)).toBe(true);
    });

    it("고유 이름(게오르크)이라도 role 로 받은 역할로 판정한다", () => {
      const base = createBlankProject();
      const ctx: ToolContext = { project: structuredClone(base) };
      const result = runTool(ctx, "make_villager", { mapId: ctx.project.startMapId, id: "ev_georg", name: "게오르크", role: "은퇴한 기사", home: { x: 4, y: 3 }, graphic: { selectionId: VILLAGER_WOMAN }, dialogue: [{ text: "검을 내려놓았네." }] }, { dryRun: false });
      expect(result.ok, result.summary).toBe(true);
      const [misfit] = misfitCharacters(ctx.project, base);
      expect(misfit?.eventId).toBe("ev_georg");
      expect(misfit?.role.elder).toBe(true);
    });

    it("이번 실행 전에 있던 이벤트의 대사 얼굴은 외형으로 돌리지 않는다", async () => {
      const seed: ToolContext = { project: createBlankProject() };
      villager(seed, "ev_old", "도구점 주인 노장", VILLAGER_WOMAN, { textureKey: "tex_easyrpg_charset_people1", characterIndex: 5 });
      const base = structuredClone(seed.project);
      const ctx: ToolContext = { project: structuredClone(base) };
      const chip = runTool(ctx, "generate_walk_chip", { name: "노장", description: "old general-goods shopkeeper with a satchel", events: [{ mapId: ctx.project.startMapId, eventId: "ev_old" }] }, { dryRun: false });
      expect(chip.ok, chip.summary).toBe(true);
      const jobs = facelessNewAppearances(ctx.project, base, new Set());
      expect(jobs[0]!.events).toEqual([]);
      await drawFaces(jobs, { ctx, runTool: (c, n, a) => runTool(c, n, a, { dryRun: false }), drawFace: async () => drew("appearance-face_t5") });
      expect(faces(ctx.project, "ev_old").some((command) => command.appearanceId)).toBe(false);
    });

    it("편집기가 인물 얼굴을 모르면(옛 판) 그린 그림을 얼굴로 쓰지 않는다", async () => {
      const base = createBlankProject();
      const ctx: ToolContext = { project: structuredClone(base) };
      villager(ctx, "ev_weapon", "무기점 주인 도르간", VILLAGER_WOMAN);
      const [made] = await makeCharacters(misfitCharacters(ctx.project, base), { ctx, runTool: (c, n, a) => runTool(c, n, a, { dryRun: false }), chipsLeft: 5, startChip: async () => {}, drawFace: async () => drew("opening-still_x") });
      expect(made!.faceResourceId).toBeUndefined();
      expect(ctx.project.assets.uploaded["opening-still_x"]).toBeUndefined();
    });

    it("v1 에서 얼굴을 적용하면 그 칩의 짝 얼굴 명령만 외형으로 돌린다", () => {
      const ctx: ToolContext = { project: createBlankProject() };
      villager(ctx, "ev_weapon", "무기점 주인 도르간", VILLAGER_WOMAN, { textureKey: "tex_easyrpg_charset_people1", characterIndex: 5 });
      const chip = runTool(ctx, "generate_walk_chip", { name: "도르간", description: "weapon-shop owner with a sword", events: [{ mapId: ctx.project.startMapId, eventId: "ev_weapon" }] }, { dryRun: false });
      expect(chip.ok, chip.summary).toBe(true);
      const appearanceId = ctx.project.database.characterAppearances!.find((app) => app.name === "도르간")!.id;
      expect(pointPairedFacesAtAppearance(ctx.project, appearanceId)).toBeGreaterThan(0);
      expect(faces(ctx.project, "ev_weapon").every((command) => command.appearanceId === appearanceId)).toBe(true);
    });

    // FantasyPeople 1–25 · Heroes1 · Wizarding 1–5 · ScarloxyPeople 1–8#5·9#2–4 는 짝 얼굴·흉상·전신이 채워졌다 — 얼굴 없는 칩 시험은 아직 얼굴이 없는 ScarloxyPeople8#7 을 쓴다.
    it("칩은 맞는데 짝 얼굴이 없는 사람은 걷기 칩 없이 얼굴만 그린다", async () => {
      const base = createBlankProject();
      const ctx: ToolContext = { project: structuredClone(base) };
      villager(ctx, "ev_fisher", "마을 어부", "charset:tex_oprn_charset_scarloxy_people8:7");
      const targets = facelessFitCharacters(ctx.project, base);
      expect(targets.map((t) => t.eventId)).toEqual(["ev_fisher"]);
      const started: string[] = [];
      const [made] = await makeCharacters(targets, { ctx, runTool: (c, n, a) => runTool(c, n, a, { dryRun: false }), chipsLeft: 5, faceOnly: true, startChip: async (id) => { started.push(id); }, drawFace: async () => drew("appearance-face_t6") });
      expect(started).toEqual([]);
      expect(made!.faceResourceId).toBe("appearance-face_t6");
      expect(ctx.project.database.characterAppearances!.find((app) => app.id === made!.appearanceId)!.charset?.resourceId).toBe("tex_oprn_charset_scarloxy_people8");
    });

    it("같은 칩을 입은 사람 여럿은 한 외형·한 얼굴을 나눠 쓴다", async () => {
      const base = createBlankProject();
      const ctx: ToolContext = { project: structuredClone(base) };
      villager(ctx, "ev_fisher1", "마을 어부 A", "charset:tex_oprn_charset_scarloxy_people8:7");
      villager(ctx, "ev_fisher2", "마을 어부 B", "charset:tex_oprn_charset_scarloxy_people8:7");
      const targets = facelessFitCharacters(ctx.project, base);
      expect(targets).toHaveLength(1);
      let draws = 0;
      const seenTargets: unknown[] = [];
      const [made] = await makeCharacters(targets, { ctx, runTool: (c, n, a) => runTool(c, n, a, { dryRun: false }), chipsLeft: 5, faceOnly: true, drawFace: async (args) => { draws += 1; seenTargets.push(args.appearancePortrait); return drew("appearance-face_t7"); } });
      expect(draws).toBe(1);
      expect((seenTargets[0] as { charset?: { resourceId: string; characterIndex: number } }).charset).toEqual({ resourceId: "tex_oprn_charset_scarloxy_people8", characterIndex: 7 });
      const wearing = ctx.project.maps[ctx.project.startMapId]!.events.filter((event) => event.pages?.some((page) => page.graphic?.appearanceId === made!.appearanceId));
      expect(wearing.map((event) => event.id).sort()).toEqual(["ev_fisher1", "ev_fisher2"]);
    });

    it("걷기 칩 시작이 실패하거나 경로가 없으면 외형 연결을 되돌리고 새 얼굴을 그리지 않는다", async () => {
      const base = createBlankProject();
      const ctx: ToolContext = { project: structuredClone(base) };
      villager(ctx, "ev_herb", "약초상 다라", "charset:tex_easyrpg_charset_people5:6", { textureKey: "tex_easyrpg_charset_people5", characterIndex: 6 });
      const beforeFaces = faces(ctx.project, "ev_herb").map((command) => command.resourceId);
      let drawCalls = 0;
      const [failed] = await makeCharacters(misfitCharacters(ctx.project, base), {
        ctx,
        runTool: (c, n, a) => runTool(c, n, a, { dryRun: false }),
        chipsLeft: 5,
        startChip: async () => { throw new Error("char-gen 생성기가 이 컴퓨터에 없어요."); },
        drawFace: async () => { drawCalls += 1; return drew("appearance-face_should_not_exist"); },
      });
      expect(drawCalls).toBe(0);
      expect(failed!.chipStarted).toBe(false);
      expect(failed!.faceResourceId).toBeUndefined();
      expect(ctx.project.database.characterAppearances ?? []).toHaveLength(0);
      expect(ctx.project.maps[ctx.project.startMapId]!.events.find((e) => e.id === "ev_herb")?.pages?.[0]?.graphic?.appearanceId).toBeUndefined();
      expect(faces(ctx.project, "ev_herb").map((command) => command.resourceId)).toEqual(beforeFaces);

      const [noPath] = await makeCharacters(misfitCharacters(ctx.project, base), {
        ctx,
        runTool: (c, n, a) => runTool(c, n, a, { dryRun: false }),
        chipsLeft: 5,
        drawFace: async () => { drawCalls += 1; return drew("appearance-face_should_not_exist_2"); },
      });
      expect(drawCalls).toBe(0);
      expect(noPath!.chipStarted).toBe(false);
      expect(ctx.project.database.characterAppearances ?? []).toHaveLength(0);
    });

    it("대응표에 행이 없는 번들 차셋(ScarloxyPeople9·10)과 공용 흉상 파생도 짝 대조를 통과하지 않는다", () => {
      expect(reviewedCharsetFaceRow("tex_oprn_charset_scarloxy_people9", 0)?.status).toBe("no-face");
      expect(reconcileFaceWithCharset("easyrpg-faceset-people1-03", "tex_oprn_charset_scarloxy_people9", 0).faceResourceId).toBeNull();
      expect(reconcileSharedFaceWithCharset("easyrpg-faceset-people1-03", "tex_oprn_charset_scarloxy_people10", 0).faceResourceId).toBeNull();
      expect(reconcileSharedFaceWithCharset("shared-purple-mage-expressions-bust-base", "tex_easyrpg_charset_people5", 6).faceResourceId).toBe("generated-faceset-missing-party-people-07");
      expect(reconcileSharedFaceWithCharset("shared-people1-old-man-expressions-bust-base", "tex_easyrpg_charset_people1", 6).faceResourceId).toBe("shared-people1-old-man-expressions-bust-base");
    });

    it("역할 동의어(약초상·연금술사·도구상 등)는 태그 일치와 나이 제약을 지킨다", () => {
      expect(queryNpcGraphics("연금술사", 3)[0]?.entry.label).toContain("연금술");
      const herbFemale = queryNpcGraphics("약초상 여자", 20);
      expect(herbFemale.length).toBeGreaterThan(0);
      expect(herbFemale.every((m) => m.entry.gender === "female")).toBe(true);
      expect(unmatchedNpcGraphicTerms("약초상 여자", charsetEntryOf("tex_easyrpg_charset_people1", 3)!)).toEqual(["약초상"]);
      expect(withNpcGraphicCatalogFilter((e) => e.textureKey.startsWith("tex_easyrpg_charset_"), () => resolveNpcGraphic("약초상 여자"))).toBeNull();
      expect(chipFitsRole(charsetEntryOf("tex_oprn_charset_fantasy_people2", 2), "약초상 다라").fits).toBe(false);
      expect(characterRoleOf("어린이 마법사", "어린이 마법사")?.child).toBe(true);
    });

    it("resolveActorAppearance·repairFaceMatches·placeSpeakerFace·pointFacesAtAppearance 가 외형·다른 화자 경계를 지킨다", () => {
      const project = createBlankProject();
      project.database.characterAppearances = [
        { id: "app_fp", name: "영웅", description: "", charset: { resourceId: "tex_oprn_charset_scarloxy_people9", characterIndex: 0 } },
        { id: "app_old", name: "노인", description: "", charset: { resourceId: "tex_easyrpg_charset_people1", characterIndex: 6 } },
      ];
      project.database.actors[0]!.appearanceId = "app_fp";
      project.database.actors[0]!.faceResourceId = "easyrpg-faceset-actor1-00";
      expect(resolveActorAppearance(project, project.database.actors[0]!).faceResourceId).toBeUndefined();
      // 같은 인물의 공용 흉상 파생은 유지한다.
      project.database.actors[0]!.appearanceId = "app_old";
      project.database.actors[0]!.faceResourceId = "shared-people1-old-man-expressions-bust-base";
      expect(resolveActorAppearance(project, project.database.actors[0]!).faceResourceId).toBe("shared-people1-old-man-expressions-bust-base");

      const map = project.maps[project.startMapId]!;
      map.events.push({
        id: "ev_narration_mismatch",
        name: "노인",
        x: 3,
        y: 3,
        pages: [{
          id: "p1",
          conditions: [],
          graphic: { sprite: { type: "bundled", id: "tex_easyrpg_charset_people1" }, pattern: 6 * 3 + 1 },
          trigger: { kind: "action" },
          priority: "same",
          overlapForbidden: true,
          movement: { type: "fixed", speed: 3, frequency: 3 },
          commands: [
            { kind: "changeFace", resourceId: "", position: "left", flipHorizontally: false },
            { kind: "text", body: "바람이 분다." },
            { kind: "changeFace", resourceId: "easyrpg-faceset-people1-00", position: "left", flipHorizontally: false },
            { kind: "text", speaker: "다른NPC", body: "안녕." },
            { kind: "changeFace", resourceId: "easyrpg-faceset-monster-00", position: "left", flipHorizontally: false },
            { kind: "text", speaker: "노인", body: "어서 오게." },
          ],
        }],
      });
      const fixed = repairFaceMatches(project);
      expect(fixed.eventFaces).toBeGreaterThanOrEqual(1);
      const ev = map.events.find((e) => e.id === "ev_narration_mismatch")!;
      expect((ev.pages[0]!.commands[2] as Extract<Command, { kind: "changeFace" }>).resourceId).toBe("easyrpg-faceset-people1-00");
      expect((ev.pages[0]!.commands[4] as Extract<Command, { kind: "changeFace" }>).resourceId).not.toBe("easyrpg-faceset-monster-00");

      // pointFacesAtAppearance 도 다른 화자의 초상은 건드리지 않는다.
      pointFacesAtAppearance(project, project.startMapId, "ev_narration_mismatch", "app_old");
      expect((ev.pages[0]!.commands[2] as Extract<Command, { kind: "changeFace" }>).appearanceId).toBeUndefined();
      expect((ev.pages[0]!.commands[4] as Extract<Command, { kind: "changeFace" }>).appearanceId).toBe("app_old");

      // compileSimplePage 는 appearanceId 기반 changeFace 를 삽입하고 내레이션에서는 appearanceId 를 비운다.
      const compiled = compileSimplePage("p_app", "다라", {
        commands: [
          { kind: "text", speaker: "다라", body: "안녕" },
          { kind: "text", body: "내레이션" },
          { kind: "text", speaker: "다라", body: "다시 안녕" },
        ],
      }, { appearanceId: "app_old", sprite: { type: "bundled", id: "tex_easyrpg_charset_people1" }, pattern: 0, direction: "down", transparent: false });
      const faceCmds = compiled.commands.filter((c): c is Extract<Command, { kind: "changeFace" }> => c.kind === "changeFace");
      expect(faceCmds).toHaveLength(3);
      expect(faceCmds[0]!.appearanceId).toBe("app_old");
      expect(faceCmds[1]!.appearanceId).toBeUndefined();
      expect(faceCmds[1]!.resourceId).toBe("");
      expect(faceCmds[2]!.appearanceId).toBe("app_old");
    });
  });
});

describe("mapLayersEditing", () => {
  isolateTimers();
  const id = () => store.getCurrent().startMapId;
  const map = () => store.getCurrent().maps[id()];
  const at = (x: number, y: number) => y * map().width + x;
  beforeEach(() => {
    store.replace(createBlankProject());
    editorState.set({ currentMapId: null, tool: "select", layer: "lower", selection: null, clipboard: null });
    store.updateMapTiles(id(), (m) => {
      setLayerTileAt(m, 2, 1 * m.width + 1, 5);
      setLayerTileAt(m, 4, 1 * m.width + 1, 6);
      setShadowAt(m, 1 * m.width + 1, 9);
    });
  });
  describe("새 층 — 편집 동작", () => {
    it("크기 바꾸기는 남는 칸의 2·4층·그림자를 지킨다", () => {
      resizeMap(id(), 4, 4);
      expect(layerTileAt(map(), 2, at(1, 1))).toBe(5);
      expect(layerTileAt(map(), 4, at(1, 1))).toBe(6);
      expect(shadowAt(map(), at(1, 1))).toBe(9);
      expect(map().lowerOverlayTiles?.length).toBe(16);
    });
    it("밀기는 새 칸도 함께 민다", () => {
      expect(shiftMapContent(id(), { dx: 1, dy: 0 })).toBe(true);
      expect(layerTileAt(map(), 2, at(2, 1))).toBe(5);
      expect(layerTileAt(map(), 4, at(2, 1))).toBe(6);
      expect(shadowAt(map(), at(2, 1))).toBe(9);
      expect(layerTileAt(map(), 2, at(1, 1))).toBe(-1);
      expect(layerTileAt(map(), 4, at(1, 1))).toBe(-1);
    });
    it("복사·붙여넣기는 2·4층·그림자를 옮긴다", () => {
      selectTileRegion(id(), { mapId: id(), x: 1, y: 1, width: 1, height: 1 });
      expect(copySelection(id())).toBe(true);
      expect(pasteClipboard(id(), 5, 5)).toBe(true);
      expect(layerTileAt(map(), 2, at(5, 5))).toBe(5);
      expect(layerTileAt(map(), 4, at(5, 5))).toBe(6);
      expect(shadowAt(map(), at(5, 5))).toBe(9);
    });
    it("영역 지우기는 새 칸도 비운다", () => {
      selectTileRegion(id(), { mapId: id(), x: 1, y: 1, width: 1, height: 1 });
      expect(clearSelectionRegion(id())).toBe(true);
      expect(layerTileAt(map(), 2, at(1, 1))).toBe(-1);
      expect(layerTileAt(map(), 4, at(1, 1))).toBe(-1);
      expect(shadowAt(map(), at(1, 1))).toBe(0);
    });
    it("마지막 새 칸을 지우면 선택 층 키가 사라진다(옛 맵 모양으로 돌아간다)", () => {
      selectTileRegion(id(), { mapId: id(), x: 1, y: 1, width: 1, height: 1 });
      expect(clearSelectionRegion(id())).toBe(true);
      for (const key of EXTRA_LAYER_KEYS) expect(key in map()).toBe(false);
    });
    it("빈 칸을 붙여 마지막 새 칸을 덮어도 키가 사라진다", () => {
      selectTileRegion(id(), { mapId: id(), x: 3, y: 3, width: 1, height: 1 });
      expect(copySelection(id())).toBe(true);
      expect(pasteClipboard(id(), 1, 1)).toBe(true);
      for (const key of EXTRA_LAYER_KEYS) expect(key in map()).toBe(false);
    });
  });
  describe("새 층 — resize_map 도구", () => {
    function layeredToolContext(): { context: ToolContext; mapId: string } {
      const context: ToolContext = { project: createBlankProject() };
      expect(runTool(context, "create_map", { name: "층 크기", width: 6, height: 5, id: "map_layers_resize" }).ok).toBe(true);
      const m = context.project.maps.map_layers_resize;
      setLayerTileAt(m, 2, 1 * 6 + 1, 5);
      setLayerTileAt(m, 4, 4 * 6 + 5, 6);
      setShadowAt(m, 2 * 6 + 3, 9);
      return { context, mapId: "map_layers_resize" };
    }

    it("넓히면 칸이 같은 좌표에 남고 길이가 새 크기다", () => {
      const { context, mapId } = layeredToolContext();
      expect(runTool(context, "resize_map", { mapId, width: 9, height: 7 }).ok).toBe(true);
      const m = context.project.maps[mapId];
      for (const key of EXTRA_LAYER_KEYS) expect(m[key]).toHaveLength(9 * 7);
      expect(layerTileAt(m, 2, 1 * 9 + 1)).toBe(5);
      expect(layerTileAt(m, 4, 4 * 9 + 5)).toBe(6);
      expect(shadowAt(m, 2 * 9 + 3)).toBe(9);
      expect(layerTileAt(m, 2, 1 * 9 + 7)).toBe(-1);
      expect(() => deserialize(serialize(context.project))).not.toThrow();
    });

    it("줄이면 밖으로 나간 칸은 버리고, 모두 비면 키를 뺀다", () => {
      const { context, mapId } = layeredToolContext();
      expect(runTool(context, "resize_map", { mapId, width: 4, height: 3 }).ok).toBe(true);
      const m = context.project.maps[mapId];
      expect(m.lowerOverlayTiles).toHaveLength(12);
      expect(layerTileAt(m, 2, 1 * 4 + 1)).toBe(5);
      expect(m.shadowBits).toHaveLength(12);
      expect(shadowAt(m, 2 * 4 + 3)).toBe(9);
      expect("upperOverlayTiles" in m).toBe(false);
    });
  });
});
