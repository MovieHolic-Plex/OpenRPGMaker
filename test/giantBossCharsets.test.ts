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
} from "@/assets/giantBossCharsets";
import { enlargeBoss } from "@/ai/v2/place/builders/dungeon";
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
import { store } from "@/project/store";
import { charsetWalkFrameIndex, isCharsetLikeTextureKey } from "@/player/charsetMotion";
import { eventSpriteScale, isCharsetSpriteTexture, resolveEventSpriteTexture } from "@/player/eventSpriteResources";
import { createBlankProject } from "@/project/defaults";
import { buildFieldMonsterEvent } from "@/project/fieldMonsterTemplate";
import { footprintBounds, passageBounds } from "@/project/footprint";
import { collectResourceIds } from "@/project/io/resourceReferenceValidation";
import { collectWebExportAssets } from "@/project/webExportAssets";

describe("3x3 Giant Boss Walking Charset (UndeadBoss1, 48x48 native 1:1)", () => {
  it("ships a 576x384 RGBA sheet with 4 occupied 48x48 boss slots", () => {
    expect(GIANT_BOSS_CHARSET_ASSETS).toHaveLength(1);
    const sheet = GIANT_BOSS_CHARSET_ASSETS[0]!;
    const file = [resolve(sheet.path), resolve("public", sheet.path)].find(existsSync);
    expect(file).toBeDefined();
    const png = PNG.sync.read(readFileSync(file!));
    expect(png.width).toBe(576);
    expect(png.height).toBe(384);
    expect(sheet.cellWidth).toBe(48);
    expect(sheet.cellHeight).toBe(48);
    expect(sheet.footprint).toEqual({ width: 3, height: 3 });
    expect(sheet.passRows).toBe(2);
    expect(GIANT_BOSS_CHARSET_SEMANTICS).toHaveLength(4);
  });

  it("resolves all 4 undead giant bosses by Korean & English semantic queries", () => {
    expect(pickNpcGraphic("리치 대군주")?.characterIndex).toBe(0);
    expect(pickNpcGraphic("고대 해골 드래곤")?.characterIndex).toBe(1);
    expect(pickNpcGraphic("거대 시체 누더기 괴수")?.characterIndex).toBe(2);
    expect(pickNpcGraphic("심연 사령 기마왕")?.characterIndex).toBe(3);
    expect(queryNpcGraphics("언데드 보스", 10).length).toBeGreaterThanOrEqual(4);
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
  });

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
      boss: { name: "고대 해골 드래곤", where: "북쪽" },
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

    // 2) v2 add_people / place_npc: picks UndeadBoss1#0 for 리치 대군주 & injects 3x3 footprint
    const peopleRes = buildPeople(run, [{
      mapId,
      role: "리치 대군주",
      name: "리치 대군주 말자하르",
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
  });
});
