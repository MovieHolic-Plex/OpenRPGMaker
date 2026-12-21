import { existsSync, readFileSync } from "node:fs";
import { resolve } from "node:path";
import { PNG } from "pngjs";
import { describe, expect, it } from "vitest";
import { projectCharsetAssets } from "@/assets/charsetCatalog";
import { pickNpcGraphic, queryNpcGraphics } from "@/assets/charsetQuery";
import { charsetFrameIndex, decodeCharsetFrameIndex } from "@/assets/easyrpgRtp";
import {
  GIANT_BOSS_CHARSET_ASSETS,
  GIANT_BOSS_CHARSET_SEMANTICS,
  giantBossFrameSource,
  isHostilePersonRequest,
  matchGiantBossCharset,
} from "@/assets/giantBossCharsets";
import { MULTITILE_SHARD_ASSETS, MULTITILE_SHARD_SEMANTICS } from "@/assets/multitileCatalog";
import { enlargeBoss } from "@/ai/v2/place/builders/dungeon";
import { enemyArtFor } from "@/ai/v2/place/builders/dungeonFoes";
import { buildPeople } from "@/ai/v2/place/people";
import { createBuildRun } from "@/ai/v2/shared/buildRun";
import { buildBossEncounter } from "@/ai/v2/story/sceneVerbs";
import { resolveRegionEventSprites } from "@/ai/toolImageEventSprites";
import { searchResources } from "@/assets/resourceSearch";
import {
  eventGraphicEditableScale,
  eventGraphicRenderScale,
  footprintPreviewLayout,
} from "@/editor/panels/eventEditor/eventGraphicPreview";
import { derivedScaleForBody } from "@/editor/panels/eventEditor/pageFootprint";
import { fitGiantBossPlacement } from "@/project/giantBossPlacement";
import { store } from "@/project/store";
import { charsetWalkFrameIndex, isCharsetLikeTextureKey } from "@/player/charsetMotion";
import { eventSpriteScale, isCharsetSpriteTexture, resolveEventSpriteTexture } from "@/player/eventSpriteResources";
import { createBlankProject } from "@/project/defaults";
import { buildFieldMonsterEvent } from "@/project/fieldMonsterTemplate";
import { footprintBounds, passageBounds } from "@/project/footprint";
import { collectResourceIds } from "@/project/io/resourceReferenceValidation";
import { collectWebExportAssets } from "@/project/webExportAssets";

describe("3x3 Giant Boss Walking Charset (UndeadBoss1, 48x48 native 1:1)", () => {
  it("ships RGBA giant boss & $single multi-tile sheets matching their declared cell dimensions and sheetGrid", () => {
    const legacySheets = GIANT_BOSS_CHARSET_ASSETS.filter((sheet) => !sheet.sheetGrid);
    const singleSheets = GIANT_BOSS_CHARSET_ASSETS.filter((sheet) => Boolean(sheet.sheetGrid));
    expect(legacySheets).toHaveLength(9);
    expect(singleSheets).toHaveLength(MULTITILE_SHARD_ASSETS.length);
    expect(singleSheets.length).toBeGreaterThanOrEqual(1500);

    const PNG_SIG = Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]);
    for (const sheet of GIANT_BOSS_CHARSET_ASSETS) {
      const file = [resolve(sheet.path), resolve("public", sheet.path)].find(existsSync);
      expect(file, sheet.path).toBeDefined();
      const raw = readFileSync(file!);
      expect(raw.subarray(0, 8).equals(PNG_SIG), sheet.id).toBe(true);
      let width: number;
      let height: number;
      if (sheet.sheetGrid) {
        width = raw.readUInt32BE(16);
        height = raw.readUInt32BE(20);
      } else {
        const png = PNG.sync.read(raw);
        width = png.width;
        height = png.height;
      }
      const cols = sheet.sheetGrid?.columns ?? 12;
      const rows = sheet.sheetGrid?.rows ?? 8;
      expect(width, sheet.id).toBe(sheet.cellWidth * cols);
      expect(height, sheet.id).toBe(sheet.cellHeight * rows);
      if (sheet.sheetGrid) {
        expect(sheet.passRows, sheet.id).toBeGreaterThanOrEqual(1);
        expect(sheet.passRows, sheet.id).toBeLessThanOrEqual(sheet.footprint.height);
        expect(sheet.occupiedSlots, sheet.id).toEqual([0]);
      } else {
        expect(sheet.passRows, sheet.id).toBe(2);
      }
    }
    expect(GIANT_BOSS_CHARSET_SEMANTICS).toHaveLength(58 + MULTITILE_SHARD_SEMANTICS.length);

    // $single 3x4 multi-tile sheet frame cropping maps RM2000 directions directly onto rows 0..3, cols 0..2
    const sampleSingle = singleSheets[0]!;
    expect(
      giantBossFrameSource(
        { characterIndex: 0, direction: "down", pattern: 1 },
        sampleSingle.cellWidth,
        sampleSingle.cellHeight,
        sampleSingle.sheetGrid,
      ),
    ).toEqual({
      x: sampleSingle.cellWidth,
      y: sampleSingle.cellHeight * 2,
      width: sampleSingle.cellWidth,
      height: sampleSingle.cellHeight,
    });
  }, 60_000);

  it("resolves all 8 undead & fantasy giant bosses by Korean & English semantic queries", () => {
    expect(pickNpcGraphic("리치 대군주")?.characterIndex).toBe(0);
    expect(pickNpcGraphic("고대 해골 드래곤")?.characterIndex).toBe(1);
    expect(pickNpcGraphic("거대 시체 누더기 괴수")?.characterIndex).toBe(2);
    expect(pickNpcGraphic("심연 사령 기마왕")?.characterIndex).toBe(3);
    expect(pickNpcGraphic("고대 화염 드래곤")).toMatchObject({ textureKey: "tex_oprn_boss_charset_fantasy1", characterIndex: 0 });
    expect(pickNpcGraphic("태고의 룬 거신병")).toMatchObject({ textureKey: "tex_oprn_boss_charset_fantasy1", characterIndex: 1 });
    expect(pickNpcGraphic("심연의 대마왕")).toMatchObject({ textureKey: "tex_oprn_boss_charset_fantasy1", characterIndex: 2 });
    expect(pickNpcGraphic("삼두 마수 히드라")).toMatchObject({ textureKey: "tex_oprn_boss_charset_fantasy1", characterIndex: 3 });
    expect(queryNpcGraphics("언데드 보스", 10).length).toBeGreaterThanOrEqual(4);
    expect(queryNpcGraphics("판타지 보스", 10).length).toBeGreaterThanOrEqual(4);
  });

  it("renders 1:1 (scale 1 on 16px, scale 3 on 48px) without 3x mixel inflation and walks across 12 frames", () => {
    const project = createBlankProject();
    expect(projectCharsetAssets(project).some((a) => a.textureKey === "tex_oprn_boss_charset_undead1")).toBe(true);
    expect(isCharsetLikeTextureKey("tex_oprn_boss_charset_undead1")).toBe(true);

    const baseFrame = charsetFrameIndex({ characterIndex: 2, direction: "down", pattern: 1 });
    const tex = resolveEventSpriteTexture(project, "tex_oprn_boss_charset_undead1", baseFrame);
    expect(tex).not.toBeNull();
    expect(isCharsetSpriteTexture(tex)).toBe(true);
    expect(eventSpriteScale(tex, { width: 48, height: 48 }, 1, 16, "auto", 16)).toBe(1);
    expect(eventSpriteScale(tex, { width: 48, height: 48 }, 1, 48, "auto", 48)).toBe(3);
    expect(charsetWalkFrameIndex(baseFrame, "left", 2)).toBe(
      charsetFrameIndex({ characterIndex: 2, direction: "left", pattern: 2 }),
    );

    const bossGraphic = {
      sprite: { type: "bundled" as const, id: "tex_oprn_boss_charset_undead1" },
      direction: "down" as const,
      pattern: baseFrame,
      scale: 1,
      scaleMode: "auto" as const,
    };
    expect(derivedScaleForBody({ width: 3, height: 3 }, bossGraphic)).toBe(1);
  });

  it("attaches 3x3 footprint & passRows=2 on field boss events and renders 48x48 in show_map_region & web export", () => {
    const project = createBlankProject();
    const mapId = Object.keys(project.maps)[0]!;
    const map = project.maps[mapId]!;
    const frame = charsetFrameIndex({ characterIndex: 3, direction: "down", pattern: 1 });
    const ev = buildFieldMonsterEvent({
      eventId: "ev_deathlord",
      x: 5,
      y: 6,
      troopId: project.database.troops[0]?.id ?? "troop_1",
      clearSwitchId: "sw_deathlord_clear",
      graphic: {
        sprite: { type: "bundled", id: "tex_oprn_boss_charset_undead1" },
        direction: "down",
        pattern: frame,
      },
    });
    expect(ev.pages?.[0]?.footprint).toEqual({ width: 3, height: 3 });
    expect(ev.pages?.[0]?.passRows).toBe(2);
    expect(footprintBounds(5, 6, ev.pages![0]!.footprint!)).toEqual({ left: 4, right: 6, top: 4, bottom: 6 });
    expect(passageBounds(5, 6, ev.pages![0]!.footprint!, ev.pages![0]!.passRows)).toEqual({ left: 4, right: 6, top: 5, bottom: 6 });

    map.events.push(ev);
    const region = resolveRegionEventSprites(project, map, { x: 0, y: 0, w: 12, h: 12 }, 16);
    expect(region.ok).toBe(true);
    if (region.ok) {
      const sprite = region.sprites.find((s) => s.eventId === "ev_deathlord");
      expect(sprite?.destW).toBe(48);
      expect(sprite?.destH).toBe(48);
      expect(sprite?.frame).toEqual(giantBossFrameSource({ characterIndex: 3, direction: "down", pattern: 1 }));
    }

    expect(collectResourceIds(project).has("tex_oprn_boss_charset_undead1")).toBe(true);
    expect(collectWebExportAssets(project).some((a) => a.sourcePath === "assets/generated/boss-charsets/UndeadBoss1.png")).toBe(true);
  }, 60_000);

  it("keeps authored scale separate from 48px render scale without clamping above 8 and avoids golem tag collision", () => {
    const project = createBlankProject();
    store.replace(project);
    const graphic = {
      sprite: { type: "bundled" as const, id: "tex_oprn_boss_charset_undead1" },
      direction: "down" as const,
      pattern: 1,
      scale: 4,
      scaleMode: "manual" as const,
    };
    expect(eventGraphicEditableScale(graphic, 48)).toBe(4);
    expect(eventGraphicRenderScale(graphic, 48)).toBe(12);
    const layout = footprintPreviewLayout({
      footprint: { width: 3, height: 3 },
      scale: 12,
      clampScale: false,
      tileSize: 48,
      spriteWidth: 48,
      spriteHeight: 48,
    });
    expect(layout.sprite).toEqual({ x: 0, y: 0, width: 576, height: 576 });
    expect(searchResources("charset", "golem").some((r) => r.id.includes("boss_charset"))).toBe(false);

    project.database.characterAppearances = [{
      id: "look_boss",
      name: "Boss Look",
      charset: { resourceId: "tex_oprn_boss_charset_undead1", index: 1 },
    }];
    store.replace(project);
    expect(derivedScaleForBody({ width: 3, height: 3 }, { appearanceId: "look_boss" })).toBe(1);
  });

  it("wires all 4 AI assistant placement paths (add_boss_encounter, dungeon enlargeBoss, place_field_enemy, add_people/place_npc)", () => {
    const project = createBlankProject();
    const mapId = project.startMapId;
    const map = project.maps[mapId]!;
    map.width = 20;
    map.height = 16;
    const ts = project.tilesets[map.tilesetId]!;
    const walkTile = ts.passability.findIndex((p) => p && typeof p === "object" ? p.up && p.down && p.left && p.right : p === 15);
    map.lowerTiles = new Array(20 * 16).fill(walkTile >= 0 ? walkTile : 0);
    map.upperTiles = new Array(20 * 16).fill(-1);
    map.name = "고대 지하묘지";
    project.startPos = { x: 10, y: 14 };

    // 1) v2 add_boss_encounter: keeps 3x3 UndeadBoss1#1 instead of overwriting with static battler
    const run = createBuildRun({ project, currentMapId: mapId });
    const bossRes = buildBossEncounter(run, {
      mapId,
      boss: { name: "고대 해골 드래곤", enemy: "generated-enemy-dragon-blue", where: "북쪽" },
      lines: ["산 자여, 내 뼈날개 앞에 꿇어라."],
      afterWin: ["재로 돌아가마…"],
    });
    expect(bossRes.ok).toBe(true);
    const placedBoss = run.ctx.project.maps[mapId]!.events.find((e) => e.id === bossRes.eventIds?.[0]?.eventId)!;
    expect(placedBoss.pages?.[0]?.graphic.sprite?.id).toBe("tex_oprn_boss_charset_undead1");
    expect(decodeCharsetFrameIndex(placedBoss.pages?.[0]?.graphic.pattern ?? 0).characterIndex).toBe(1);
    expect(placedBoss.pages?.[0]?.footprint).toEqual({ width: 3, height: 3 });
    expect(placedBoss.pages?.[0]?.passRows).toBe(2);
    expect(placedBoss.pages?.at(-1)?.footprint).toEqual({ width: 1, height: 1 });

    // 2) v2 add_people / place_npc: explicit chip UndeadBoss1#0 for 리치 대군주 & injects 3x3 footprint
    const peopleRes = buildPeople(run, [{
      mapId,
      role: "리치 대군주",
      name: "리치 대군주 말자하르",
      chip: "tex_oprn_boss_charset_undead1#0",
      at: { x: 4, y: 6 },
      firstTalk: ["심연의 마도서를 보았느냐."],
    }]);
    expect(peopleRes.ok).toBe(true);
    const lichEv = run.ctx.project.maps[mapId]!.events.find((e) => e.id === peopleRes.eventIds?.[0]?.eventId)!;
    expect(lichEv.pages?.[0]?.graphic.sprite?.id).toBe("tex_oprn_boss_charset_undead1");
    expect(decodeCharsetFrameIndex(lichEv.pages?.[0]?.graphic.pattern ?? 0).characterIndex).toBe(0);
    expect(lichEv.pages?.[0]?.footprint).toEqual({ width: 3, height: 3 });
    expect(lichEv.pages?.[0]?.passRows).toBe(2);

    // 3) place_field_enemy: preserves explicit/query 3x3 boss instead of forcing 1x1 FIELD_CELL_BY_SLUG
    const troopId = run.ctx.project.database.troops[0]!.id;
    const fieldRes = run.call("place_field_enemy", {
      mapId,
      x: 15,
      y: 6,
      troopId,
      graphic: { query: "심연 사령 기마왕" },
      behavior: "stationary",
      canEscape: false,
    });
    expect(fieldRes.ok).toBe(true);
    const fieldEvId = (fieldRes.data as { eventId: string }).eventId;
    const fieldEv = run.ctx.project.maps[mapId]!.events.find((e) => e.id === fieldEvId)!;
    expect(fieldEv.pages?.[0]?.graphic.sprite?.id).toBe("tex_oprn_boss_charset_undead1");
    expect(decodeCharsetFrameIndex(fieldEv.pages?.[0]?.graphic.pattern ?? 0).characterIndex).toBe(3);
    expect(fieldEv.pages?.[0]?.footprint).toEqual({ width: 3, height: 3 });
    expect(fieldEv.pages?.[0]?.passRows).toBe(2);

    // 4) dungeon enlargeBoss: upgrades matching boss ("거대 시체 누더기 괴수") from 1x1 chip to 3x3 UndeadBoss1#2
    run.ctx.project.maps[mapId]!.events.push({
      id: `${mapId}_boss`,
      name: "거대 시체 누더기 괴수",
      x: 10,
      y: 10,
      trigger: { kind: "eventTouch" },
      commands: [],
      pages: [{
        id: "p_boss",
        name: "보스",
        conditions: [],
        graphic: { sprite: { type: "bundled", id: "tex_easyrpg_charset_monster1" }, direction: "down", pattern: 1 },
        trigger: { kind: "eventTouch" },
        priority: "same",
        movement: { type: "fixed", speed: 3, frequency: 3 },
        commands: [{ kind: "battleProcessing", troopId, canEscape: false, canLose: false }],
      }],
    });
    const warnings: string[] = [];
    const bigSummary = enlargeBoss(run, mapId, undefined, /_boss$/, 2.5, warnings, true, "거대 시체 누더기 괴수");
    expect(bigSummary).toContain("몸 3×3");
    const dBoss = run.ctx.project.maps[mapId]!.events.find((e) => e.id === `${mapId}_boss`)!;
    expect(dBoss.pages?.[0]?.graphic.sprite?.id).toBe("tex_oprn_boss_charset_undead1");
    expect(decodeCharsetFrameIndex(dBoss.pages?.[0]?.graphic.pattern ?? 0).characterIndex).toBe(2);
    expect(dBoss.pages?.[0]?.footprint).toEqual({ width: 3, height: 3 });
    expect(dBoss.pages?.[0]?.passRows).toBe(2);
  }, 60_000);

  it("accounts for existing blocking events, drag-region lock bounds, and 1x1 corridor graphic fallback", () => {
    const project = createBlankProject();
    const mapId = project.startMapId;
    const map = project.maps[mapId]!;
    map.width = 5;
    map.height = 7;
    const ts = project.tilesets[map.tilesetId]!;
    const walkTile = ts.passability.findIndex((p) => (p && typeof p === "object" ? p.up && p.down && p.left && p.right : p === 15));
    const wallTile = ts.passability.findIndex((p) => (p && typeof p === "object" ? !p.up && !p.down && !p.left && !p.right : p === 0));
    expect(walkTile).toBeGreaterThanOrEqual(0);
    expect(wallTile).toBeGreaterThanOrEqual(0);
    map.lowerTiles = new Array(35).fill(walkTile);
    map.upperTiles = new Array(35).fill(-1);
    map.name = "지하 회랑";
    project.startPos = { x: 2, y: 6 };

    // Blocking NPCs at (0,3) and (4,3) prevent a stationary 3x3 body at (2,4) from sealing the row
    const npcPage = {
      id: "p_npc",
      name: "npc",
      conditions: [],
      graphic: { sprite: { type: "bundled" as const, id: "tex_easyrpg_charset_people1" }, direction: "down" as const, pattern: 1 },
      trigger: { kind: "action" as const },
      priority: "same" as const,
      overlapForbidden: true,
      movement: { type: "fixed" as const, speed: 3 as const, frequency: 3 as const },
      commands: [],
    };
    map.events = [
      { id: "npc_l", name: "좌측 파수꾼", x: 0, y: 3, trigger: { kind: "action" }, commands: [], pages: [npcPage] },
      { id: "npc_r", name: "우측 파수꾼", x: 4, y: 3, trigger: { kind: "action" }, commands: [], pages: [npcPage] },
    ];
    const fitBlocked = fitGiantBossPlacement(project, map, { x: 2, y: 4 }, { allowMove: false });
    expect(fitBlocked.footprint).toEqual({ width: 1, height: 1 });

    // 1x1 corridor fallback in enlargeBoss still upgrades the boss graphic to UndeadBoss1
    map.lowerTiles = new Array(35).fill(wallTile);
    for (let y = 1; y <= 5; y++) map.lowerTiles[y * 5 + 2] = walkTile;
    project.startPos = { x: 2, y: 5 };
    const troopId = project.database.troops[0]!.id;
    map.events = [{
      id: `${mapId}_boss`,
      name: "심연 사령 기마왕",
      x: 2,
      y: 3,
      trigger: { kind: "eventTouch" },
      commands: [],
      pages: [{
        id: "p_boss",
        name: "보스",
        conditions: [],
        graphic: { sprite: { type: "bundled", id: "tex_easyrpg_charset_monster1" }, direction: "down", pattern: 1 },
        trigger: { kind: "eventTouch" },
        priority: "same",
        movement: { type: "fixed", speed: 3, frequency: 3 },
        commands: [{ kind: "battleProcessing", troopId, canEscape: false, canLose: false }],
      }],
    }];
    const run = createBuildRun({ project, currentMapId: mapId });
    const warnings: string[] = [];
    expect(enlargeBoss(run, mapId, undefined, /_boss$/, 2.5, warnings, true, "심연 사령 기마왕")).toBeUndefined();
    const corridorBoss = run.ctx.project.maps[mapId]!.events[0]!;
    expect(corridorBoss.pages?.[0]?.graphic.sprite?.id).toBe("tex_oprn_boss_charset_undead1");
    expect(decodeCharsetFrameIndex(corridorBoss.pages?.[0]?.graphic.pattern ?? 0).characterIndex).toBe(3);
    expect(corridorBoss.pages?.[0]?.footprint).toEqual({ width: 1, height: 1 });

    // Drag-region lock bounds prevent moving outside the locked region
    const lockedProject = createBlankProject();
    const lMap = lockedProject.maps[lockedProject.startMapId]!;
    lMap.width = 20;
    lMap.height = 16;
    lMap.lowerTiles = new Array(320).fill(walkTile);
    lMap.upperTiles = new Array(320).fill(-1);
    lMap.name = "봉인 구역";
    lockedProject.startPos = { x: 2, y: 14 };
    const lockRun = createBuildRun({
      project: lockedProject,
      currentMapId: lMap.id,
      lockRegion: { mapId: lMap.id, x: 10, y: 6, width: 1, height: 1 },
    });
    const lockRes = lockRun.call("place_field_enemy", {
      mapId: lMap.id,
      x: 10,
      y: 6,
      troopId: lockRun.ctx.project.database.troops[0]!.id,
      graphic: { query: "리치 대군주" },
      behavior: "stationary",
      canEscape: false,
    });
    expect(lockRes.ok).toBe(true);
    const lockEv = lockRun.ctx.project.maps[lMap.id]!.events.find((e) => e.id === (lockRes.data as { eventId: string }).eventId)!;
    expect([lockEv.x, lockEv.y]).toEqual([10, 6]);
    expect(lockEv.pages?.[0]?.footprint).toEqual({ width: 1, height: 1 });
  });

  it("enforces word boundaries, hostile name disambiguation, explicit troop precedence, villager/schedule fitting, and patrol footprint checks", () => {
    expect(matchGiantBossCharset("Bone Dragonfly")).toBeUndefined();
    expect(matchGiantBossCharset("Undead-Dragon")?.characterIndex).toBe(1);
    expect(matchGiantBossCharset("Dracolich King")?.characterIndex).toBe(1);

    const project = createBlankProject();
    expect(enemyArtFor(project, "enemy_dragon_bone")).toBe("enemy_dragon_bone");
    expect(enemyArtFor(project, "dragon_bone")).toBe("enemy_dragon_bone");
    expect(enemyArtFor(project, "본 드래곤")).toBe("enemy_dragon_bone");
    expect(enemyArtFor(project, "undead-dragon")).toBeUndefined();
    expect(enemyArtFor(project, "Dracolich King")).toBeUndefined();
    expect(enemyArtFor(project, "Bone Dragonfly")).toBeUndefined();

    const mapId = project.startMapId;
    const map = project.maps[mapId]!;
    const ts = project.tilesets[map.tilesetId]!;
    const walkTile = ts.passability.findIndex((p) => (p && typeof p === "object" ? p.up && p.down && p.left && p.right : p === 15));
    const wallTile = ts.passability.findIndex((p) => (p && typeof p === "object" ? !p.up && !p.down && !p.left && !p.right : p === 0));
    expect(walkTile).toBeGreaterThanOrEqual(0);
    expect(wallTile).toBeGreaterThanOrEqual(0);
    map.width = 20;
    map.height = 16;
    map.lowerTiles = new Array(320).fill(walkTile);
    map.upperTiles = new Array(320).fill(-1);
    map.name = "검증 광장";
    project.startPos = { x: 10, y: 14 };

    // "여관 주인 리치몬드" and "사령부 경비병" stay non-hostile humans, while explicit chip picks UndeadBoss1 slot 2
    const peopleRun = createBuildRun({ project: structuredClone(project), currentMapId: mapId });
    const pRes = buildPeople(peopleRun, [
      { mapId, name: "여관 주인 리치몬드", role: "여관 주인 리치몬드", at: { x: 4, y: 6 }, firstTalk: ["어서 오세요."] },
      { mapId, name: "사령부 경비병", role: "사령부 경비병", looks: "경비병", at: { x: 8, y: 6 }, firstTalk: ["이상이 없습니다."] },
      { mapId, name: "Corpse Giant", role: "Corpse Giant", chip: "tex_oprn_boss_charset_undead1#2", at: { x: 14, y: 6 }, firstTalk: ["크오오..."] },
    ]);
    expect(pRes.ok).toBe(true);
    const richmond = peopleRun.ctx.project.maps[mapId]!.events.find((e) => e.name === "여관 주인 리치몬드")!;
    const hqGuard = peopleRun.ctx.project.maps[mapId]!.events.find((e) => e.name === "사령부 경비병")!;
    const corpseGiant = peopleRun.ctx.project.maps[mapId]!.events.find((e) => e.name === "Corpse Giant")!;
    expect(richmond.pages?.[0]?.graphic.sprite?.id).not.toBe("tex_oprn_boss_charset_undead1");
    expect(hqGuard.pages?.[0]?.graphic.sprite?.id).not.toBe("tex_oprn_boss_charset_undead1");
    expect(corpseGiant.pages?.[0]?.graphic.sprite?.id).toBe("tex_oprn_boss_charset_undead1");
    expect(decodeCharsetFrameIndex(corpseGiant.pages?.[0]?.graphic.pattern ?? 0).characterIndex).toBe(2);

    // Explicit non-undead boss.troopId is respected without forcing UndeadBoss1 (and clears stale giant body when adopting)
    const explicitRun = createBuildRun({ project: structuredClone(project), currentMapId: mapId });
    const slimeTroop = explicitRun.ctx.project.database.troops[0]!;
    const firstBoss = buildBossEncounter(explicitRun, {
      mapId,
      boss: { name: "Deathlord", enemy: "generated-enemy-golem-iron", where: "북쪽" },
      lines: ["덤벼라!"],
      afterWin: ["물러가마."],
      laterTalk: ["이제 조용하다."],
    });
    expect(firstBoss.ok).toBe(true);
    const adoptedEvId = firstBoss.eventIds?.[0]?.eventId!;
    // Defeated laterTalk page preserves its 1x1 footprint even after set_npc_schedule
    expect(explicitRun.call("set_npc_schedule", { mapId, eventId: adoptedEvId, schedule: [] }).ok).toBe(true);
    expect(explicitRun.ctx.project.maps[mapId]!.events.find((e) => e.id === adoptedEvId)!.pages?.at(-1)?.footprint).toEqual({ width: 1, height: 1 });

    const expRes = buildBossEncounter(explicitRun, {
      mapId,
      boss: { name: "Deathlord", troopId: slimeTroop.id, where: "북쪽" },
      lines: ["나는 사실 슬라임이다!"],
      afterWin: ["물러가마."],
    });
    expect(expRes.ok).toBe(true);
    const expEv = explicitRun.ctx.project.maps[mapId]!.events.find((e) => e.id === adoptedEvId)!;
    expect(expEv.pages?.[0]?.graphic.sprite?.id).not.toBe("tex_oprn_boss_charset_undead1");
    expect(expEv.pages?.[0]?.footprint).toBeUndefined();

    // make_villager shifts a giant sprite away from a wall, and set_npc_schedule downgrades to 1x1 when a destination is tight
    const vilProject = structuredClone(project);
    const vilMap = vilProject.maps[mapId]!;
    for (let ry = 0; ry < 16; ry++) vilMap.lowerTiles[ry * 20 + 0] = wallTile;
    for (let ry = 0; ry <= 5; ry++) {
      for (let rx = 14; rx <= 19; rx++) {
        if (rx === 18 && ry >= 2) continue;
        vilMap.lowerTiles[ry * 20 + rx] = wallTile;
      }
    }
    const vilRun = createBuildRun({ project: vilProject, currentMapId: mapId });
    const vRes = vilRun.call("make_villager", {
      mapId,
      name: "봉인된 해골룡",
      home: { x: 1, y: 3 },
      graphic: { query: "고대 해골 드래곤" },
      greeting: "오래된 봉인이다.",
    });
    expect(vRes.ok).toBe(true);
    const vilId = (vRes.data as { eventId: string }).eventId;
    const vilEv = vilRun.ctx.project.maps[mapId]!.events.find((e) => e.id === vilId)!;
    expect(vilEv.x).toBeGreaterThanOrEqual(2);
    expect(vilEv.pages?.[0]?.footprint).toEqual({ width: 3, height: 3 });

    const schedRes = vilRun.call("set_npc_schedule", {
      mapId,
      eventId: vilId,
      schedule: [{ when: { timePhase: "night" }, at: { mapId, x: 18, y: 2 } }],
    });
    expect(schedRes.ok).toBe(true);
    const schedEv = vilRun.ctx.project.maps[mapId]!.events.find((e) => e.id === vilId)!;
    expect(schedEv.pages?.[0]?.footprint).toEqual({ width: 1, height: 1 });

    // Patrol with clear starting 3x3 body at (6,6) rejects a rightward step whose 3x3 body hits a wall at (8,6)
    const patProject = structuredClone(project);
    patProject.maps[mapId]!.name = "지하 묘지";
    patProject.maps[mapId]!.lowerTiles[6 * 20 + 8] = wallTile;
    const patRun = createBuildRun({ project: patProject, currentMapId: mapId });
    const patRes = patRun.call("place_field_enemy", {
      mapId,
      x: 6,
      y: 6,
      troopId: patRun.ctx.project.database.troops[0]!.id,
      graphic: { query: "리치 대군주" },
      behavior: "patrol",
      patrol: { directions: ["right", "left"] },
      canEscape: false,
    });
    expect(patRes.ok).toBe(false);
    expect(JSON.stringify(patRes)).toContain("field-enemy-patrol-blocked");

    // R4 edge cases: English word boundary, Korean particles on 리치, switch-controlled doors, blocking gates, and 1x1 schedule alcoves
    expect(matchGiantBossCharset("Wishbone Dragon")).toBeUndefined();
    expect(matchGiantBossCharset("Bone Dragon")?.characterIndex).toBe(1);
    expect(matchGiantBossCharset("Undead-Dragon")?.characterIndex).toBe(1);
    expect(isHostilePersonRequest("리치인 수문장")).toBe(true);
    expect(isHostilePersonRequest("여관 주인 리치몬드")).toBe(false);

    // Switch-controlled door at (5,4) between two chambers: boss at (3,4) must not cover (4,4) (the only approach when the door opens)
    const doorProject = structuredClone(project);
    const doorMap = doorProject.maps[mapId]!;
    doorMap.name = "지하 성소";
    for (let ry = 0; ry < 16; ry++) {
      doorMap.lowerTiles[ry * 20 + 5] = wallTile;
    }
    doorMap.lowerTiles[4 * 20 + 5] = 0;
    doorMap.lowerTiles[3 * 20 + 4] = wallTile;
    doorMap.lowerTiles[5 * 20 + 4] = wallTile;
    doorProject.startMapId = mapId;
    doorProject.startPos = { x: 1, y: 4 };
    doorMap.events = [
      {
        id: "ev_switch_door",
        name: "봉인문",
        x: 5,
        y: 4,
        pages: [
          {
            id: "door_closed",
            name: "닫힘",
            conditions: [],
            graphic: { transparent: false, sprite: { type: "bundled", id: "tex_easyrpg_charset_object1" }, direction: "down", pattern: 1 },
            trigger: { kind: "action" },
            priority: "same",
            overlapForbidden: true,
            movement: { type: "fixed", speed: 3, frequency: 3 },
            commands: [],
          },
          {
            id: "door_open",
            name: "열림",
            conditions: [{ kind: "switch", switchId: "sw_open", value: true }],
            graphic: { transparent: true },
            trigger: { kind: "action" },
            priority: "below",
            overlapForbidden: false,
            movement: { type: "fixed", speed: 3, frequency: 3 },
            commands: [],
          },
        ],
      } as never,
    ];
    const doorFit = fitGiantBossPlacement(doorProject, doorMap, { x: 3, y: 4 }, { allowMove: true, maxMoveDist: 4 });
    const blockedSet = new Set<string>();
    const dRect = passageBounds(doorFit.x, doorFit.y, doorFit.footprint, doorFit.passRows);
    for (let ry = dRect.top; ry <= dRect.bottom; ry++) {
      for (let rx = dRect.left; rx <= dRect.right; rx++) blockedSet.add(`${rx},${ry}`);
    }
    expect(blockedSet.has("4,4")).toBe(false);

    // Blocking gate boss in a 1-cell corridor stays solid (overlapForbidden !== false) until defeated
    const gateProject = structuredClone(project);
    const gateMap = gateProject.maps[mapId]!;
    gateMap.name = "외길 회랑";
    for (let ry = 0; ry < 16; ry++) {
      if (ry === 4) continue;
      for (let rx = 0; rx < 20; rx++) gateMap.lowerTiles[ry * 20 + rx] = wallTile;
    }
    gateProject.startMapId = mapId;
    gateProject.startPos = { x: 1, y: 4 };
    const gateRun = createBuildRun({ project: gateProject, currentMapId: mapId });
    const gateRes = buildBossEncounter(gateRun, {
      mapId,
      boss: { name: "리치 대군주", enemy: "generated-enemy-wraith-dark", at: { x: 8, y: 4 }, blocks: true },
      lines: ["이 길은 지나갈 수 없다!"],
      afterWin: ["길이 열렸다..."],
    });
    expect(gateRes.ok).toBe(true);
    expect(gateRes.summary).toContain("It bars the way");
    const gateEv = gateRun.ctx.project.maps[mapId]!.events.find((e) => e.id === gateRes.eventIds?.[0]?.eventId)!;
    expect(gateEv.pages?.[0]?.overlapForbidden).not.toBe(false);

    // Scheduled giant NPC with a 1-cell corridor + adjacent alcove retains the fitted 1x1 alcove coordinate
    const alcProject = structuredClone(project);
    const alcMap = alcProject.maps[mapId]!;
    for (let ry = 0; ry <= 3; ry++) {
      if (ry === 2) continue;
      for (let rx = 12; rx < 20; rx++) alcMap.lowerTiles[ry * 20 + rx] = wallTile;
    }
    alcMap.lowerTiles[1 * 20 + 15] = 0; // 1x1 alcove off the corridor (15,2)
    alcProject.startMapId = mapId;
    alcProject.startPos = { x: 2, y: 8 };
    const alcRun = createBuildRun({ project: alcProject, currentMapId: mapId });
    const alcNpc = alcRun.call("make_villager", {
      mapId,
      name: "순찰 해골룡",
      home: { x: 5, y: 8 },
      graphic: { query: "고대 해골 드래곤" },
      greeting: "잠시 비켜 서마.",
      schedule: [{ when: { timePhase: "night" }, at: { mapId, x: 15, y: 2 } }],
    });
    expect(alcNpc.ok).toBe(true);
    const alcId = (alcNpc.data as { eventId: string }).eventId;
    const alcEv = alcRun.ctx.project.maps[mapId]!.events.find((e) => e.id === alcId)!;
    expect(alcEv.pages?.[0]?.footprint).toEqual({ width: 1, height: 1 });
    expect(alcEv.schedule?.[0]?.at).toMatchObject({ x: 15, y: 1 });
    expect(alcEv.pages?.[0]?.overlapForbidden).not.toBe(false);
  }, 90_000);
});
