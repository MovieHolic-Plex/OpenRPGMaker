import { describe, expect, it, afterEach } from "vitest";
import { charsetFrameIndex, EASYRPG_RTP_ASSETS } from "@/assets/easyrpgRtp";
import { resolveAssetResourceUrl, builtinGeneratedResourceIds, resolveGeneratedAssetResourceUrl } from "@/assets/generatedAssetResourceResolver";
import { searchResources } from "@/assets/resourceSearch";
import { captureActivityVisuals } from "@/ai/activityVisual";
import type { Project } from "@/project/types";
import { createBlankProject } from "@/project/defaults";
import { CHARSET_ASSETS } from "@/assets/charsetCatalog";
import { findCharsetSemantic } from "@/assets/charsetSemantics";
import { FALLEN_MIRROR_TEXTURE } from "@/assets/fallenMirrorCharsets";
import { charsetFamilyOf } from "@/project/charsetFamily";
import { existsSync, readFileSync, readdirSync } from "node:fs";
import { deserialize } from "@/project/io";
import battleFixture from "./fixtures/projects/battle-v3.json";
import { hasInlineAssets, inlineAssetUrl, registerInlineAssets, withInlineAsset } from "@/assets/inlineAssetStore";
import { FACESET_FACE_ASSETS } from "@/assets/facesetFaceAssets";
import { GENERATED_ASSET_PLAN } from "@/assets/oprnGeneratedAssetPlan";
import { SCARLOXY_BATTLE_ANIMATION_ASSETS } from "@/assets/scarloxyPack";
import { createBattleRuntime } from "@/battle/runtime";
import { RETRO_PIXEL_FX_KEYS, retroPixelAnimationId, retroPixelFxResourceId } from "@/assets/retroPixelAnimations";
import { GENERATED_EFFECT_SHEETS, generatedEffectDatabaseAnimationId, generatedEffectResourceId } from "@/assets/generatedEffectSheets";
import { resolve, join } from "node:path";
import { mapBackgroundFromPanoramaSet, OPRN_PANORAMA_ASSETS, OPRN_PANORAMA_SETS } from "@/assets/oprnPanoramas";
import { applyMapBackgroundMotion, detectMapBackgroundMotion, mapBackgroundCoverCentre, mapBackgroundCoverScale, MAP_BACKGROUND_MOTIONS, normalizeMapBackground } from "@/project/mapBackground";
import { mapBackgroundVisibility, startPosAfterBackgroundClear } from "@/project/mapBackgroundVisibility";
import { collectWebExportAssets } from "@/project/webExportAssets";
import { PLAYER_RUNTIME_AUDIO_RESOURCE_IDS } from "@/player/playerRuntimeAudioIds";
import { createStatusMenuDetail } from "@/player/playerStatusMenuDetails";
import { renderStatusMenuDetailPanel } from "@/player/playerStatusMenuDetailRenderer";
import { startSession, type PlaySession } from "@/project/session";
import { normalizeBattleAnimationRecord } from "@/project/databaseAnimationRecordModel";
import type { StatusMenuDetailOptions } from "@/player/playerStatusMenuDetailTypes";
import { findByTestId, installFakeDom, renderWithFakeDom } from "./fakeDom";
import { isolateTimers } from "./mergedTeardown";
import { applyTransparentColorKeys, applyAutoTransparencyKey, resolveBackgroundColor, STANDARD_COLOR_KEYS, type RgbColor } from "@/assets/transparentColorKey";

describe("activityVisual", () => {
  isolateTimers();
  describe("activityVisual", () => {
    isolateTimers();
    const project = { maps: {}, tilesets: {}, assets: { uploaded: {} }, database: {} } as unknown as Project;
    function preview(kind: "backdrop" | "charset" | "monster" | "tile", query: string) {
      const matches = searchResources(kind, query, { monsterProject: { resourceProfiles: [], assets: { uploaded: {} } } });
      return captureActivityVisuals(project, "list_resources", { kind, query }, { ok: true, data: { matches } });
    }
    describe("captureActivityVisuals resource search", () => {
      it("draws a charset hit from the sheet file, not the search id", () => {
        const [visual] = preview("charset", "남자아이");
        expect(visual?.title).toBe("남자아이");
        expect(visual?.caption).toBe("검색된 소재");
        expect(visual?.resourceId).toBe("tex_easyrpg_charset_people1");
        expect(visual?.pattern).toBe(charsetFrameIndex({ characterIndex: 0, direction: "down", pattern: 1 }));
        expect(resolveAssetResourceUrl(visual?.resourceId)).toBe("/assets/easyrpg/charset/People1.png");
        expect(resolveAssetResourceUrl("charset:tex_easyrpg_charset_people1:0")).toBeNull();
      });

      it("draws a backdrop hit from the asset id behind the search prefix", () => {
        const [visual] = preview("backdrop", "oprn-pano-sky-day");
        expect(visual?.resourceId).toBe("oprn-pano-sky-day");
        expect(resolveAssetResourceUrl(visual?.resourceId)).toBe("/assets/panoramas/oprn-pano-sky-day.png");
      });

      it("keeps a monster catalog id that already resolves", () => {
        const [visual] = preview("monster", "slime");
        expect(visual?.resourceId).toMatch(/^generated-enemy-slime/);
        expect(resolveAssetResourceUrl(visual?.resourceId)).toMatch(/\.png$/);
      });

      it("does not attach a tile card whose search id is not a file", () => {
        expect(searchResources("tile", "표지판").some((match) => match.id === "tile:320")).toBe(true);
        expect(preview("tile", "표지판").some((visual) => visual.resourceId?.startsWith("tile:"))).toBe(false);
      });
    });
  });
  describe("defaultMonsterSpeciesDiversity", () => {
    isolateTimers();
    // 기본 DB 종족 다양성 계약. 2026-08-28 다이어트 때 6종 전부가
    // normal/포획 0.4/skill_attack 하나로 평탄화된 회귀를 막는다.
    describe("default monster species diversity", () => {
      it("ships starter trio plus wild species with distinct types, capture rates, and skills", () => {
        const project = createBlankProject();
        const species = project.database.monsterSpecies ?? [];
        const byId = new Map(species.map((record) => [record.id, record]));

        // 스타터 3종 + 야생 5종 + 광산 해골이 전부 있어야 한다.
        for (const id of [
          "species_leafling",
          "species_sparkit",
          "species_aqualing",
          "species_wild_slime",
          "species_king_slime",
          "species_cave_bat",
          "species_stone_golem",
          "species_ember_drake",
          "species_forest_hornet",
          "species_mine_skeleton",
        ]) {
          expect(byId.has(id), `missing ${id}`).toBe(true);
        }

        // 타입이 한 가지로 뭉개지지 않는다 — 기본 차트(fire/water/grass)가 전부 등장한다.
        const types = new Set(species.flatMap((record) => record.types ?? []));
        expect([...types].sort()).toEqual(["fire", "grass", "water"]);

        // 포획률이 전원 동일하지 않다 — 잡기 쉬운 잡몹부터 보스급까지 구배가 있다.
        const rates = new Set(species.map((record) => record.captureRate));
        expect(rates.size).toBeGreaterThanOrEqual(5);
        expect(byId.get("species_wild_slime")!.captureRate).toBeGreaterThan(
          byId.get("species_king_slime")!.captureRate,
        );
        expect(byId.get("species_ember_drake")!.captureRate).toBeLessThanOrEqual(0.15);

        // L1 skill_attack 외에 종족 정체성 기술이 있다.
        const skillSets = new Set(
          species.flatMap((record) => (record.skillsByLevel ?? []).map((entry) => entry.skillId)),
        );
        expect(skillSets.has("skill_leaf")).toBe(true);
        expect(skillSets.has("skill_fire")).toBe(true);
        expect(skillSets.has("skill_water")).toBe(true);

        // 슬라임 진화 데모 체인이 살아 있다.
        expect(byId.get("species_wild_slime")!.evolutions?.[0]).toMatchObject({
          toSpeciesId: "species_king_slime",
          requires: { level: 7 },
        });

        // 참조 무결성: 종족 기술·아트가 전부 실재한다.
        const skillIds = new Set(project.database.skills.map((skill) => skill.id));
        for (const record of species) {
          for (const entry of record.skillsByLevel ?? []) {
            expect(skillIds.has(entry.skillId), `${record.id} missing skill ${entry.skillId}`).toBe(true);
          }
          expect(
            resolveAssetResourceUrl(record.graphic.monsterResourceId),
            `${record.id} missing art ${record.graphic.monsterResourceId}`,
          ).toBeTruthy();
        }
      });
    });
  });
  describe("fallenTowerMirror", () => {
    isolateTimers();
    // fs-vqa-obs(2026-11-10): 하늘탑 3층 거울이 RTP 누름 버튼·바위 칸이라 거울로 읽히지 않았다 — 렌즈 거울 칩 FallenMirror1.
    describe("fallen tower lens mirror charset", () => {
      it("is a bundled object chip that the player can load", () => {
        const asset = CHARSET_ASSETS.find((a) => a.textureKey === FALLEN_MIRROR_TEXTURE);
        expect(asset?.path).toBe("assets/generated/charsets/FallenMirror1.png");
        expect(resolveAssetResourceUrl(FALLEN_MIRROR_TEXTURE)).toMatch(/assets\/generated\/charsets\/FallenMirror1\.png$/u);
        expect(charsetFamilyOf(undefined, FALLEN_MIRROR_TEXTURE)).toBe("object");
        for (const index of [0, 1]) expect(findCharsetSemantic(FALLEN_MIRROR_TEXTURE, index)?.tags).toContain("거울");
      });
    });
  });
  describe("heroBattleSheetContract", () => {
    isolateTimers();
    // The old painted hero sheets were removed by user request. Their IDs still load,
    // while the bundled catalog and renderer cannot request those PNGs.
    describe("retired starter hero sheets", () => {
      const ids = ["hero", ...[1, 2, 3, 4, 5, 6].map(i => `generated-actor-hero-0${i}-battle`)];

      it("removes the directory and excludes retired IDs from available artwork", () => {
        expect(existsSync(new URL("../public/assets/generated/starter", import.meta.url))).toBe(false);
        for (const id of ids) {
          expect(resolveGeneratedAssetResourceUrl(id)).toBeNull();
          expect(builtinGeneratedResourceIds()).not.toContain(id);
          expect(builtinGeneratedResourceIds(true)).toContain(id);
        }
      });

      it("still loads projects that refer to retired hero IDs", () => {
        expect(() => deserialize(JSON.stringify(battleFixture))).not.toThrow();
      });
    });
  });
  describe("inlineAssetStore", () => {
    isolateTimers();
    const DATA_URL = "data:image/png;base64,AA==";
    afterEach(() => registerInlineAssets(null));
    describe("inline asset store", () => {
      // 표가 없을 때 아무 것도 바뀌지 않아야 한다. 웹 서버 배포는 이 경로로 돈다.
      it("표가 없으면 경로를 그대로 둔다", () => {
        // Given
        const path = "assets/a.png";

        // When
        const kept = withInlineAsset(path);

        // Then
        expect(hasInlineAssets()).toBe(false);
        expect(kept).toBe(path);
        expect(inlineAssetUrl(path)).toBeNull();
      });

      it("앞의 슬래시 유무와 무관하게 같은 항목을 찾는다", () => {
        // Given
        registerInlineAssets({ "assets/a.png": DATA_URL });

        // When
        const found = ["assets/a.png", "/assets/a.png", "./assets/a.png"].map(withInlineAsset);

        // Then
        expect(found).toEqual([DATA_URL, DATA_URL, DATA_URL]);
      });

      it("이미 data URL 이거나 외부 주소면 건드리지 않는다", () => {
        // Given
        registerInlineAssets({ "assets/a.png": DATA_URL });

        // When
        const passthrough = [DATA_URL, "https://cdn.example.com/a.png"].map(withInlineAsset);

        // Then
        expect(passthrough).toEqual([DATA_URL, "https://cdn.example.com/a.png"]);
      });

      it("표에 없는 경로는 원본을 남긴다", () => {
        // Given
        registerInlineAssets({ "assets/a.png": DATA_URL });

        // When
        const kept = withInlineAsset("assets/b.png");

        // Then
        expect(kept).toBe("assets/b.png");
      });

      // 리소스 id → URL 을 만드는 곳이 곧 인라인 교체 지점이다. 여기가 끊기면 소비처 13곳이 전부
      // 원본 경로로 요청해 file:// 에서 통째로 깨진다.
      it("리소스 해석 결과가 인라인 표를 거친다", () => {
        // Given
        const before = resolveAssetResourceUrl("easyrpg-sound-decision1");
        expect(before?.startsWith("/")).toBe(true);
        registerInlineAssets({ [before!.slice(1)]: "data:audio/wav;base64,BB==" });

        // When
        const after = resolveAssetResourceUrl("easyrpg-sound-decision1");

        // Then
        expect(after).toBe("data:audio/wav;base64,BB==");
      });
    });
  });
  describe("koreanLocalizationDefaults", () => {
    isolateTimers();
    const MOJIBAKE_PATTERN = /[占�]|[?][\u3131-\uD7A3]|[\u00C0-\u00FF]{2,}/u;
    function collectStrings(value: unknown): string[] {
      if (typeof value === "string") return [value];
      if (Array.isArray(value)) return value.flatMap((entry) => collectStrings(entry));
      if (typeof value !== "object" || value === null) return [];
      return Object.values(value).flatMap((entry) => collectStrings(entry));
    }
    describe("Korean default localization and EasyRPG RTP defaults", () => {
      it("creates the default database with readable Korean labels and no mojibake", () => {
        // Given: a blank project builds the default Korean database seed.
        const project = createBlankProject();

        // When: user-facing seed strings are collected from database and system records.
        const checkedStrings = collectStrings({
          terms: project.meta.terms,
          database: project.database,
          system: project.system,
        });

        // Then: the visible defaults remain readable Korean, not mojibake.
        expect(project.database.actors[0]?.name).toBe("주인공");
        expect(project.database.classes[0]?.name).toBe("전사");
        expect(project.database.items[0]?.name).toBe("회복약");
        expect(project.database.equipment[0]?.name).toBe("청동 검");
        expect(project.database.enemies[0]?.name).toBe("슬라임");
        expect(checkedStrings.filter((value) => MOJIBAKE_PATTERN.test(value))).toEqual([]);
      });

      it("uses inspected EasyRPG RTP image references for non-tileset default surfaces where available", () => {
        // Given: the EasyRPG RTP asset manifest is bundled with the project.
        const project = createBlankProject();
        const ids: ReadonlySet<string> = new Set(EASYRPG_RTP_ASSETS.map((asset) => asset.id));
        const generatedIds: ReadonlySet<string> = new Set(GENERATED_ASSET_PLAN.assets.map((asset) => asset.resourceId));
        // 얼굴은 낱장 파일이다 — 시트를 잘라 만든 112장이 번들 리소스로 함께 등록된다.
        const faceIds: ReadonlySet<string> = new Set(FACESET_FACE_ASSETS.map((face) => face.id));
        const allKnownIds: ReadonlySet<string> = new Set([
          ...ids,
          ...generatedIds,
          ...faceIds,
          ...builtinGeneratedResourceIds(),
        ]);

        // When: default resource IDs are read from actors, enemies, and system settings.
        const defaultIds = [
          project.database.actors[0]?.faceResourceId,
          project.database.actors[0]?.characterResourceId,
          project.database.enemies[0]?.monsterResourceId,
          project.system.titleResourceId,
          project.system.systemResourceId,
          project.system.battleSystemResourceId,
        ];

        // Then: each default resource points at an existing RTP 또는 generated asset.
        expect(project.database.actors[0]?.faceResourceId).toBe("easyrpg-faceset-actor1-00");
        expect(project.database.actors[0]?.characterResourceId).toBe("easyrpg-charset-actor1");
        expect(project.database.enemies[0]?.monsterResourceId).toBe("generated-enemy-slime-green");
        expect(project.system.titleResourceId).toBe("oprn-title-field");
        expect(project.system.systemResourceId).toBe("windowskin-warm");
        // System2(전투 게이지 시트)는 저작권 정리(2026-10-07)로 지워져 기본값이 없다.
        expect(project.system.battleSystemResourceId).toBeUndefined();
        for (const id of defaultIds) {
          if (id === undefined) continue;
          expect(allKnownIds.has(id)).toBe(true);
        }
      });

      it("ships RTP-backed early battle defaults with valid enemy, troop, and animation references", () => {
        // Given: the default DB combines EasyRPG RTP resources and generated battle resources.
        const project = createBlankProject();
        const easyRpgIds = new Set<string>(EASYRPG_RTP_ASSETS.map((asset) => asset.id));
        const generatedIds = new Set<string>(GENERATED_ASSET_PLAN.assets.map((asset) => asset.resourceId));
        const resourceIds = new Set<string>([
          ...easyRpgIds, ...generatedIds, ...builtinGeneratedResourceIds(),
          ...GENERATED_EFFECT_SHEETS.map((effect) => generatedEffectResourceId(effect.slug)),
          ...RETRO_PIXEL_FX_KEYS.map(retroPixelFxResourceId),
        ]);

        // When: battle seed records are inspected and a starter troop runtime is created.
        const enemyIds = new Set(project.database.enemies.map((enemy) => enemy.id));
        const troopIds = new Set(project.database.troops.map((troop) => troop.id));
        const animationIds = new Set(project.database.battleAnimations.map((animation) => animation.id));

        // Then: battle DB records are unique, resource-backed, and runtime-loadable.
        expect(enemyIds.size).toBe(project.database.enemies.length);
        expect(troopIds.size).toBe(project.database.troops.length);
        expect(animationIds.size).toBe(project.database.battleAnimations.length);
        expect(project.database.enemies).toHaveLength(106);
        expect(project.database.troops).toHaveLength(13);
        expect(animationIds).toEqual(
          new Set([
            "anim_hit",
            "anim_sword",
            "anim_arrow",
            "anim_magic",
            "anim_heal",
            "anim_poison",
            "anim_scarloxy_explosion",
            "anim_scarloxy_fire",
            "anim_scarloxy_green",
            "anim_scarloxy_ice",
            "anim_scarloxy_scratch",
            "anim_scarloxy_splash",
            ...GENERATED_EFFECT_SHEETS.map((effect) => generatedEffectDatabaseAnimationId(effect.slug)),
            // 도트 측면 전투 전용 도트 효과 anim_px_* 17종이 시작 기록에 함께 들어온다.
            ...RETRO_PIXEL_FX_KEYS.map(retroPixelAnimationId),
          ])
        );

        for (const enemy of project.database.enemies) expect(resourceIds.has(enemy.monsterResourceId ?? "")).toBe(true);
        for (const troop of project.database.troops) {
          expect(resourceIds.has(troop.previewBackgroundResourceId ?? "")).toBe(true);
          for (const member of troop.members ?? []) expect(enemyIds.has(member.enemyId)).toBe(true);
        }
        const scarloxyAnimationIds = new Set(SCARLOXY_BATTLE_ANIMATION_ASSETS.map((asset) => asset.id));
        for (const animation of project.database.battleAnimations) {
          expect(resourceIds.has(animation.resourceId ?? "") || scarloxyAnimationIds.has(animation.resourceId ?? "")).toBe(true);
        }

        const runtime = createBattleRuntime({
          project,
          troopId: "troop_golem_guard",
          canEscape: true,
          canLose: true,
        });
        expect(runtime.snapshot().enemies.map((enemy) => enemy.recordId)).toEqual([
          "enemy_cave_bat",
          "enemy_stone_golem",
          "enemy_cave_bat",
        ]);
      });
    });
  });
  // OPRN 자체 파노라마 견본·움직임 프리셋·비칠 칸 판정 (2026-10-21 파노라마 사용성 감사).
  describe("mapBackgroundPanoramas", () => {
    isolateTimers();
    describe("OPRN 파노라마 견본", () => {
      it("다섯 세트(하늘·노을·밤하늘·바다·구름)가 있고 그림 파일이 저장소에 있다", () => {
        // + oprn-sky-day-city (rooftop street view, #3375); + cloud sea / far mountains / far forest (sheer terrain backdrops, #4757).
        expect(OPRN_PANORAMA_SETS.map((set) => set.id)).toEqual(["oprn-sky-day", "oprn-sky-day-city", "oprn-sunset", "oprn-night-stars", "oprn-sea", "oprn-clouds", "oprn-cloud-sea", "oprn-far-mountains", "oprn-far-forest"]);
        for (const asset of OPRN_PANORAMA_ASSETS) expect(existsSync(resolve("public", asset.path)), asset.path).toBe(true);
      });

      it("그림 id 가 런타임 URL 로 풀리고 내보내기에 실린다", () => {
        const project = createBlankProject();
        const map = Object.values(project.maps)[0]!;
        map.background = mapBackgroundFromPanoramaSet("oprn-sunset");
        expect(resolveAssetResourceUrl("oprn-pano-sunset", { project })).toBe("/assets/panoramas/oprn-pano-sunset.png");
        const paths = collectWebExportAssets(project).map((asset) => asset.zipPath);
        expect(paths).toContain("assets/panoramas/oprn-pano-sunset.png");
        expect(paths).toContain("assets/panoramas/oprn-pano-sunset-skyline.png");
      });

      it("세트를 펴면 빈 칸에도 보이고 정규화를 그대로 통과한다", () => {
        for (const set of OPRN_PANORAMA_SETS) {
          const background = mapBackgroundFromPanoramaSet(set.id)!;
          expect(background.showInEmptyCells).toBe(true);
          expect(normalizeMapBackground(background)).toEqual(background);
        }
      });

      it("지평선 세트는 320×240 화면에 배율 1 로 깔린다(도트가 뭉개지지 않는다)", () => {
        const sky = OPRN_PANORAMA_SETS.find((set) => set.view === "horizon")!.layers[0]!;
        expect(mapBackgroundCoverScale(sky.fit, { width: 320, height: 240 }, sky)).toBe(1);
      });

      it("sheer-terrain backdrops are 640x240 horizon layers that wrap without a seam", async () => {
        const { PNG } = await import("pngjs");
        const { readFileSync } = await import("node:fs");
        for (const id of ["oprn-cloud-sea", "oprn-far-mountains", "oprn-far-forest"]) {
          const set = OPRN_PANORAMA_SETS.find((entry) => entry.id === id)!;
          expect(set.view).toBe("horizon");
          for (const layer of set.layers) {
            const png = PNG.sync.read(readFileSync(resolve("public", layer.path)));
            expect([png.width, png.height, layer.fit, layer.loopY], layer.id).toEqual([640, 240, "cover", false]);
            // seam: the last column and the first column differ no more than neighbouring columns do on average
            const px = (x: number, y: number) => png.data.readUInt32BE((y * png.width + x) * 4);
            const diff = (a: number, b: number) => { let n = 0; for (let y = 0; y < png.height; y++) if (px(a, y) !== px(b, y)) n++; return n; };
            let mean = 0;
            for (let x = 0; x + 1 < png.width; x++) mean += diff(x, x + 1);
            mean /= png.width - 1;
            expect(diff(png.width - 1, 0), layer.id).toBeLessThanOrEqual(Math.max(4, mean * 3));
          }
        }
      });
    });
    describe("화면에 맞춤 가운데 맞춤", () => {
      it("16:9 그림을 4:3 화면에 깔면 넘치는 가로를 반씩 자른다(왼쪽 위 고정 아님)", () => {
        expect(mapBackgroundCoverCentre("cover", { width: 320, height: 240 }, { width: 1920, height: 1080 })).toEqual({ x: 53, y: 0 });
        expect(mapBackgroundCoverCentre("cover", { width: 320, height: 240 }, { width: 640, height: 240 })).toEqual({ x: 160, y: 0 });
        expect(mapBackgroundCoverCentre("native", { width: 320, height: 240 }, { width: 1920, height: 1080 })).toEqual({ x: 0, y: 0 });
      });
    });
    describe("움직임 프리셋", () => {
      const base = mapBackgroundFromPanoramaSet("oprn-sky-day")!;

      it("프리셋을 걸면 같은 프리셋으로 다시 알아본다", () => {
        for (const motion of MAP_BACKGROUND_MOTIONS) {
          expect(detectMapBackgroundMotion(applyMapBackgroundMotion(base, motion))).toBe(motion);
        }
      });

      it("고정은 모든 층의 흐름·깊이를 지우고, 타일과 같이는 깊이 1", () => {
        const fixed = applyMapBackgroundMotion(base, "fixed");
        for (const layer of [fixed, ...(fixed.layers ?? [])]) {
          expect(layer.scrollX ?? 0).toBe(0);
          expect(layer.cameraFollow ?? 0).toBe(0);
        }
        const follow = applyMapBackgroundMotion(base, "followCamera");
        for (const layer of [follow, ...(follow.layers ?? [])]) expect(layer.cameraFollow).toBe(1);
      });

      it("세로 흐름은 세로 반복을 켠다(지평선 그림의 loopY:false 를 지운다)", () => {
        const flowY = applyMapBackgroundMotion(base, "flowY");
        expect(base.loopY).toBe(false);
        expect(flowY.loopY).toBeUndefined();
        expect(flowY.scrollY).toBeGreaterThan(0);
      });
    });
    describe("비칠 칸 판정", () => {
      it("빈 칸에도 보이기가 꺼져 있으면 0칸, 켜면 빈 칸 수", () => {
        const map = { lowerTiles: [0, -1, -1, 5], upperTiles: [-1, -1, -1, -1], background: { imageId: "oprn-pano-sky-day" } };
        expect(mapBackgroundVisibility(map, { image: { type: "bundled", id: "beodeul_city" } } as never)).toEqual({ visible: 0, empty: 2, total: 4 });
        expect(mapBackgroundVisibility({ ...map, background: { imageId: "x", showInEmptyCells: true } }).visible).toBe(2);
      });

      it("합본 마을이 아닌 칩셋에서는 #233 을 창 타일로 세지 않는다", () => {
        const map = { lowerTiles: [233], upperTiles: [-1], background: { imageId: "x" } };
        expect(mapBackgroundVisibility(map, { image: { type: "bundled", id: "beodeul_city" } } as never).visible).toBe(0);
      });
    });
    describe("배경 자리 비우기와 시작 위치", () => {
      const map = { id: "m", width: 4, height: 4, lowerTiles: Array.from({ length: 16 }, () => 1), upperTiles: Array.from({ length: 16 }, () => -1), events: [] } as never;
      const topTwoRows = new Set([0, 1, 2, 3, 4, 5, 6, 7]);
      const standOnTiles = (m: { width: number; lowerTiles: number[] }, x: number, y: number): boolean => (m.lowerTiles[y * m.width + x] ?? -1) >= 0;

      it("시작 칸이 비울 자리면 설 수 있는 가장 가까운 칸으로 옮긴다", () => {
        expect(startPosAfterBackgroundClear(map, { x: 1, y: 0 }, topTwoRows, standOnTiles as never)).toEqual({ kind: "moved", x: 1, y: 2, reason: "cleared" });
      });

      it("타일이 남아도 설 수 없는 칸(벽 줄)은 건너뛴다", () => {
        const wallRow = (m: { width: number; lowerTiles: number[] }, x: number, y: number): boolean => y !== 2 && standOnTiles(m, x, y);
        expect(startPosAfterBackgroundClear(map, { x: 1, y: 0 }, topTwoRows, wallRow as never)).toEqual({ kind: "moved", x: 1, y: 3, reason: "cleared" });
      });

      it("시작 칸이 비울 자리 밖이면 그대로, 설 칸이 하나도 안 남으면 stuck", () => {
        expect(startPosAfterBackgroundClear(map, { x: 1, y: 3 }, topTwoRows, standOnTiles as never)).toEqual({ kind: "unaffected" });
        const all = new Set(Array.from({ length: 16 }, (_, index) => index));
        expect(startPosAfterBackgroundClear(map, { x: 1, y: 3 }, all, standOnTiles as never)).toEqual({ kind: "stuck" });
      });
    });
  });
  describe("playerRuntimeAudioIds", () => {
    isolateTimers();
    const AUDIO_ID_PATTERN = /"(easyrpg-sound|easyrpg-music|cc0-bgm|cc0-se)-[a-z0-9-]+"/g;
    const PLAYER_DIR = "src/player";
    // 목록 파일 자신과 카탈로그 정의는 「재생」 이 아니라 「선언」 이다.
    const NOT_PLAYBACK = new Set(["playerRuntimeAudioIds.ts"]);
    function playerSourceFiles(dir: string): string[] {
      const out: string[] = [];
      for (const entry of readdirSync(dir, { withFileTypes: true })) {
        const path = join(dir, entry.name);
        if (entry.isDirectory()) { out.push(...playerSourceFiles(path)); continue; }
        if (!entry.name.endsWith(".ts") || NOT_PLAYBACK.has(entry.name)) continue;
        out.push(path);
      }
      return out;
    }
    // 플레이어가 재생하지만 src/player 밖으로 옮긴 정의 — FALLBACK_BGM_RESOURCE_ID 는 project/mapMusic.ts 로 옮겨
    // player/mapBgm.ts 가 다시 내보낸다(공개 기준 커밋 0d4f13e7c8 시점부터).
    // containerFx·mapDoorKinds·liftRide 는 플레이어가 기본값으로 재생하는 cc0-se 표다(상자 획득음이 출하본에서 404 였다, 2026-11-08).
    const PLAYER_PLAYBACK_FILES_OUTSIDE_PLAYER = [
      "src/project/mapMusic.ts",
      "src/project/containerFx.ts",
      "src/project/mapDoorKinds.ts",
      "src/project/eventCommands/liftRide.ts",
    ];
    function hardcodedIdsInPlayerSource(): Map<string, string[]> {
      const found = new Map<string, string[]>();
      for (const file of [...playerSourceFiles(PLAYER_DIR), ...PLAYER_PLAYBACK_FILES_OUTSIDE_PLAYER]) {
        const text = readFileSync(file, "utf8");
        for (const match of text.matchAll(AUDIO_ID_PATTERN)) {
          const id = match[0].slice(1, -1);
          found.set(id, [...(found.get(id) ?? []), file]);
        }
      }
      return found;
    }
    describe("player runtime audio ids", () => {
      // 이 테스트가 드리프트 방지 장치다. src/player 어딘가에 오디오 id 를 새로 박으면 여기서
      // 먼저 걸린다 — 그러지 않으면 내보낸 게임에서만 404 로 드러난다(실제로 그렇게 났다).
      it("소스에 박힌 오디오 id 를 하나도 빠뜨리지 않는다", () => {
        // Given
        const listed = new Set(PLAYER_RUNTIME_AUDIO_RESOURCE_IDS);

        // When
        const found = hardcodedIdsInPlayerSource();

        // Then
        expect(found.size).toBeGreaterThan(0);
        const missing = [...found.entries()]
          .filter(([id]) => !listed.has(id))
          .map(([id, files]) => `${id} (${files.join(", ")})`);
        expect(missing).toEqual([]);
      });

      it("목록에 죽은 id 를 남겨두지 않는다", () => {
        // Given
        const found = hardcodedIdsInPlayerSource();

        // When
        const stale = PLAYER_RUNTIME_AUDIO_RESOURCE_IDS.filter((id) => !found.has(id));

        // Then
        expect(stale).toEqual([]);
      });

      it("목록의 모든 id 가 내보내기 산출물에 실린다", () => {
        // Given
        const project = createBlankProject();

        // When
        const shipped = new Set(collectWebExportAssets(project).map((asset) => asset.zipPath));

        // Then
        const missing = PLAYER_RUNTIME_AUDIO_RESOURCE_IDS
          .map((id) => ({ id, url: resolveAssetResourceUrl(id, { project }) }))
          .filter(({ url }) => url?.startsWith("/") === true)
          .filter(({ url }) => !shipped.has(url!.slice(1)))
          .map(({ id, url }) => `${id} -> ${url}`);
        expect(missing).toEqual([]);
      });
    });
  });
  describe("playerStatusMenuEntryIcons", () => {
    isolateTimers();
    type DetailOverrides = Omit<StatusMenuDetailOptions, "project" | "session" | "slots" | "waitModeEnabled">;
    function renderDetail(project: Project, session: PlaySession, overrides: DetailOverrides) {
      const detail = createStatusMenuDetail({
        project,
        session,
        slots: [],
        waitModeEnabled: true,
        ...overrides,
      });
      return { detail, panel: renderWithFakeDom(() => renderStatusMenuDetailPanel(project, detail)) };
    }
    describe("status menu entry icons", () => {
      it.each([
        { frameWidth: 384, frameHeight: 384, columns: 10, width: 100, height: 100 },
        { frameWidth: 96, frameHeight: 48, columns: 3, width: 100, height: 50 },
        { frameWidth: 48, frameHeight: 96, columns: 3, width: 50, height: 100 },
        { frameWidth: 96, frameHeight: 96, columns: 5, width: 100, height: 100, legacy: true },
      ])("crops one skill animation cell in the row and showcase for $frameWidth x $frameHeight", (sheet) => {
        const project = createBlankProject();
        const actor = project.database.actors[0];
        const skill = project.database.skills[0];
        if (!actor || !skill) throw new Error("The starter project must have an actor and skill");
        const animation = normalizeBattleAnimationRecord({
          id: "anim_menu_crop",
          name: "Menu crop",
          resourceId: "generated-battle-anim-fire-burst",
          sheet,
        });
        if ("legacy" in sheet) delete animation.sheet;
        project.database.battleAnimations.push(animation);
        skill.animationId = animation.id;
        actor.learnedSkills = [{ level: 1, skillId: skill.id }];
        const session = startSession(project);
        const detail = createStatusMenuDetail({
          project, session, slots: [], waitModeEnabled: true,
          selectedCommand: "skills", skillActorId: actor.id, onSelectSkill: () => {},
        });
        const restoreDom = installFakeDom();
        try {
          const panel = renderWithFakeDom(() => renderStatusMenuDetailPanel(project, detail, { showcase: true }));
          for (const testId of [`status-menu-entry-icon-skill-${skill.id}`, "status-menu-showcase-art"]) {
            const icon = findByTestId(panel, testId);
            const crop = icon?.children[0];
            expect(crop, `${testId} must isolate one cell instead of containing the entire sheet`).toBeDefined();
            expect(crop?.getAttribute("style")).toContain(`width:${sheet.width}%`);
            expect(crop?.getAttribute("style")).toContain(`height:${sheet.height}%`);
            expect(crop?.getAttribute("style")).toContain(`background-size:${sheet.columns * 100}% auto`);
            expect(crop?.getAttribute("style")).toContain("background-position:0 0");
            expect(crop?.getAttribute("style")).toContain('background-image:url("/assets/generated/effects/effect-fire-burst.png")');
          }
        } finally {
          restoreDom();
        }
      });

      it.each(["missing-animation", "missing-resource"])("keeps the skill placeholder for %s", (missing) => {
        const project = createBlankProject();
        const actor = project.database.actors[0];
        const skill = project.database.skills[0];
        if (!actor || !skill) throw new Error("The starter project must have an actor and skill");
        skill.animationId = "anim_menu_missing";
        if (missing === "missing-resource") {
          project.database.battleAnimations.push({ id: skill.animationId, name: "Missing resource" });
        }
        actor.learnedSkills = [{ level: 1, skillId: skill.id }];
        const restoreDom = installFakeDom();
        try {
          const { panel } = renderDetail(project, startSession(project), {
            selectedCommand: "skills", skillActorId: actor.id,
          });
          const icon = findByTestId(panel, `status-menu-entry-icon-skill-${skill.id}`);
          expect(icon?.className).toContain("missing");
          expect(icon?.getAttribute("style") ?? "").not.toContain("background-image");
        } finally {
          restoreDom();
        }
      });

      it("carries the authored item icon resource id on every inventory row", () => {
        const project = createBlankProject();
        const session = startSession(project);
        const potion = project.database.items.find((record) => record.id === "item_potion")!;
        session.inventory[potion.id] = 2;

        const detail = createStatusMenuDetail({
          project,
          session,
          slots: [],
          waitModeEnabled: true,
          selectedCommand: "items",
        });

        const entry = detail.entries.find((candidate) => candidate.testId === `status-menu-item-${potion.id}`);
        expect(potion.iconResourceId).toBeTruthy();
        expect(entry?.icon?.resourceId).toBe(potion.iconResourceId);
        expect(entry?.icon?.testId).toBe(`status-menu-entry-icon-item-${potion.id}`);
        expect(entry?.icon?.alt).toBe(potion.name);
      });

      it("paints the resolved item icon url inline on the rendered row", () => {
        const restoreDom = installFakeDom();
        try {
          const project = createBlankProject();
          const session = startSession(project);
          const potion = project.database.items.find((record) => record.id === "item_potion")!;
          session.inventory[potion.id] = 3;
          const url = resolveAssetResourceUrl(potion.iconResourceId, { project });
          expect(url).toBeTruthy();

          const { panel } = renderDetail(project, session, { selectedCommand: "items" });

          const icon = findByTestId(panel, `status-menu-entry-icon-item-${potion.id}`);
          expect(icon).not.toBeNull();
          expect(icon?.className).toContain("status-menu-entry-icon");
          expect(icon?.className).not.toContain("missing");
          expect(icon?.getAttribute("style")).toContain(`background-image:url("${url}")`);
          expect(icon?.getAttribute("style")).toContain("image-rendering:pixelated");
          expect(icon?.getAttribute("role")).toBe("img");
          expect(icon?.getAttribute("aria-label")).toBe(potion.name);
        } finally {
          restoreDom();
        }
      });

      it("paints the resolved equipment icon url on candidate rows", () => {
        const restoreDom = installFakeDom();
        try {
          const project = createBlankProject();
          const session = startSession(project);
          const actorId = session.partyActorIds[0]!;
          const weapon = project.database.equipment.find((record) => record.id === "equip_sword")!;
          session.inventory[weapon.id] = 1;
          const url = resolveAssetResourceUrl(weapon.iconResourceId, { project });
          expect(url).toBeTruthy();

          const { detail, panel } = renderDetail(project, session, {
            selectedCommand: "equipment",
            equipmentActorId: actorId,
            equipmentSlotId: "weapon",
          });

          const entry = detail.entries.find((candidate) => candidate.testId === `status-menu-equipment-item-${weapon.id}`);
          expect(entry?.icon?.resourceId).toBe(weapon.iconResourceId);
          const icon = findByTestId(panel, `status-menu-entry-icon-equipment-${weapon.id}`);
          expect(icon).not.toBeNull();
          expect(icon?.getAttribute("style")).toContain(`background-image:url("${url}")`);
          expect(icon?.getAttribute("aria-label")).toBe(weapon.name);
        } finally {
          restoreDom();
        }
      });

      it("marks a graphic-less record with the missing class and no background image", () => {
        const restoreDom = installFakeDom();
        try {
          const project = createBlankProject();
          const session = startSession(project);
          const plain = project.database.items.find((record) => record.id === "item_old_key")!;
          delete plain.iconResourceId;
          delete plain.imageResourceId;
          session.inventory[plain.id] = 1;

          const { panel } = renderDetail(project, session, { selectedCommand: "items" });

          const icon = findByTestId(panel, `status-menu-entry-icon-item-${plain.id}`);
          expect(icon).not.toBeNull();
          expect(icon?.className).toContain("missing");
          expect(icon?.getAttribute("style") ?? "").not.toContain("background-image");
          expect(icon?.getAttribute("aria-label")).toBe(`${plain.name} missing`);
        } finally {
          restoreDom();
        }
      });
    });
  });
  // 내보낸 게임에서 맵 배경(파노라마) PNG 를 실제로 찾을 수 있는지.
  //
  // 왜 이 테스트가 필요한가: 맵 배경은 번들 자산이 아니라 public 아래 낱장 파일
  // (assets/easyrpg/backdrop/Sky1.png)이다. vite.player.config.ts 는 publicDir:false 라 플레이어
  // 번들이 public/ 를 복사하지 않으므로, 내보내기 자산 목록에 그 경로가 없으면 내보낸 게임에서
  // 하늘만 404 로 사라진다 — 런타임은 조용히 아무것도 그리지 않아 화면만 보고는 알 수 없다.
  //
  // 실측(2026-09-14): 빈 프로젝트도 배경 프로필 13개를 등록하므로(`resourceProfiles`) 배경 PNG 는
  // **맵 배경을 저작하지 않아도** 내보내기에 들어간다(총 688개 자산). 그래서 «저작하면 담긴다» 는
  // 단정은 아무것도 증명하지 못한다. 여기서 못박는 것은 **런타임이 만드는 URL 과 내보낸 경로가
  // 같은가**, 그리고 스탠드얼론 인라인 표가 그 경로를 키로 받는가다.
  describe("webExportMapBackground", () => {
    isolateTimers();
    // EasyRPG 배경(Sky1)은 2026-10-07 저작권 정리로 지웠다 — 지금 맵 배경 고르기에 나오는 OPRN 파노라마로 잰다.
    const BACKDROP_ID = "oprn-pano-sky-day";
    const BACKDROP_PATH = "assets/panoramas/oprn-pano-sky-day.png";
    /** 시작 맵 배경을 이 그림으로 저작한 빈 프로젝트. */
    function projectWithBackdrop() {
      const project = createBlankProject();
      project.maps[project.startMapId]!.background = { imageId: BACKDROP_ID };
      return project;
    }
    describe("내보내기의 맵 배경", () => {
      it("런타임이 배경 id 로 만드는 경로가 내보내기 자산 목록에 있다", () => {
        const url = resolveAssetResourceUrl(BACKDROP_ID, { project: createBlankProject() });
        expect(url).toBe(`/${BACKDROP_PATH}`);
        const paths = collectWebExportAssets(projectWithBackdrop()).map((asset) => asset.zipPath);
        expect(paths).toContain(BACKDROP_PATH);
      });

      it("런타임 URL 이 스탠드얼론 인라인 표의 키(= zip 경로)로 치환된다", () => {
        // 스탠드얼론 HTML 은 zip 경로를 키로 data URL 을 심는다. 런타임이 만드는 URL 이 그 키로
        // 해석되지 않으면 실행형 HTML 에서만 배경이 사라진다(출하 경로 전용 결함).
        const dataUrl = "data:image/png;base64,iVBORw0KGgo=";
        registerInlineAssets({ [BACKDROP_PATH]: dataUrl });
        try {
          expect(resolveAssetResourceUrl(BACKDROP_ID, { project: createBlankProject() })).toBe(dataUrl);
        } finally {
          registerInlineAssets(null);
        }
      });
    });
  });
  describe("webExportUsagePruning", () => {
    isolateTimers();
    function exportedPaths(project: Project): Set<string> {
      return new Set(collectWebExportAssets(project).map((asset) => asset.zipPath));
    }
    function audioPaths(project: Project): string[] {
      return [...exportedPaths(project)].filter((path) => path.includes("/audio/"));
    }
    function audioFileOf(project: Project, resourceId: string | undefined): string | null {
      const url = resolveAssetResourceUrl(resourceId, { project });
      if (!url?.startsWith("/") || !url.includes("/audio/")) return null;
      return url.slice(1);
    }
    describe("web export usage pruning", () => {
      it("ships exactly the tracks the project plays plus the ones the player hardcodes", () => {
        // Given
        const project = createBlankProject();
        // 2026-09-21: 기본 오프닝이 스타터 타이틀 곡(cc0-bgm-rtp-ttl-001)을 시퀀스 BGM 으로 쓴다.
        const played = [
          project.system.defaultBgmResourceId,
          project.system.battleBgmResourceId,
          project.system.opening?.musicResourceId,
        ]
          .map((id) => audioFileOf(project, id))
          .filter((path): path is string => path !== null);
        // 맵에 BGM 이 없을 때의 폴백처럼 소스에 박힌 재생 — 프로젝트 문자열에는 없다.
        const hardcoded = PLAYER_RUNTIME_AUDIO_RESOURCE_IDS
          .map((id) => audioFileOf(project, id))
          .filter((path): path is string => path !== null);

        // When
        const audio = audioPaths(project);

        // Then
        expect(played.length).toBe(3);
        expect(hardcoded.length).toBeGreaterThan(0);
        // 「0 개가 아니다」 로는 카탈로그 전량이 실려도 통과한다 — 집합 자체를 고정한다.
        expect([...audio].sort()).toEqual([...new Set([...played, ...hardcoded])].sort());
      });

      it("does not ship the file behind a catalog row that nothing references", () => {
        // Given
        const project = createBlankProject();
        const played = new Set([project.system.defaultBgmResourceId, project.system.battleBgmResourceId]);
        const unreferenced = (project.resourceProfiles ?? [])
          .map((profile) => profile.assetId)
          .filter((id): id is string => typeof id === "string" && !played.has(id))
          .map((id) => audioFileOf(project, id))
          .find((path): path is string => path !== null);

        // When
        const paths = exportedPaths(project);

        // Then
        expect(unreferenced).toBeDefined();
        expect(paths.has(unreferenced!)).toBe(false);
      });

      it("starts shipping a catalog track once the project points at it", () => {
        // Given
        const project = createBlankProject();
        const baseline = audioPaths(project);
        const spare = (project.resourceProfiles ?? [])
          .map((profile) => profile.assetId)
          .filter((id): id is string => typeof id === "string" && id.startsWith("cc0-bgm-"))
          .find((id) => !baseline.some((path) => path.includes(id.replace("cc0-bgm-", ""))));

        // When
        const pointed: Project = spare
          ? { ...project, system: { ...project.system, defaultBgmResourceId: spare } }
          : project;
        const after = audioPaths(pointed);

        // Then
        expect(spare).toBeDefined();
        expect(after).not.toEqual(baseline);
      });

      // 좁힌 대상은 오디오 카탈로그 **뿐** 이다. 이미지 카탈로그(등록된 얼굴 등)까지 같이 자르면
      // webExportFacesetFaces.test.ts 가 못 박은 "등록만 한 얼굴도 나간다" 계약이 깨진다.
      it("leaves the image catalog alone while pruning the audio catalog", () => {
        // Given
        const project = createBlankProject();
        const imageRow = (project.resourceProfiles ?? []).find((profile) => {
          const url = resolveAssetResourceUrl(profile.assetId, { project });
          return url?.startsWith("/") === true && url.includes("/faceset/");
        });

        // When
        const paths = exportedPaths(project);

        // Then
        expect(imageRow).toBeDefined();
        const file = resolveAssetResourceUrl(imageRow!.assetId, { project })!.slice(1);
        expect(paths.has(file)).toBe(true);
      });

      it("still prunes uploaded assets by static reference", () => {
        // Given
        const project = createBlankProject();
        project.assets.uploaded.unused_upload = {
          id: "unused_upload",
          name: "Unused",
          kind: "picture",
          dataUrl: "data:image/png;base64,AA==",
          meta: { width: 1, height: 1 },
        };

        // When
        const paths = exportedPaths(project);

        // Then
        expect([...paths].some((path) => path.includes("unused_upload"))).toBe(false);
      });
    });
  });
});

describe("transparentColorKey", () => {
  isolateTimers();
  describe("chipsetTransparency", () => {
    isolateTimers();
    describe("chipset transparency", () => {
      it("makes only the EasyRPG interior object background transparent", () => {
        const pixels = new Uint8ClampedArray([
          60, 143, 75, 255,
          255, 103, 139, 255,
          0, 0, 0, 255,
          255, 103, 139, 128,
        ]);

        applyTransparentColorKeys(pixels, [{ r: 255, g: 103, b: 139 }]);

        expect(Array.from(pixels.slice(0, 4))).toEqual([60, 143, 75, 255]);
        expect(Array.from(pixels.slice(4, 8))).toEqual([255, 103, 139, 0]);
        expect(Array.from(pixels.slice(8, 12))).toEqual([0, 0, 0, 255]);
        expect(Array.from(pixels.slice(12, 16))).toEqual([255, 103, 139, 0]);
      });
    });
  });
  describe("transparentColorKeyAuto", () => {
    isolateTimers();
    function makePixels(
      width: number,
      height: number,
      fill: (x: number, y: number, out: Uint8ClampedArray, offset: number) => void
    ): Uint8ClampedArray {
      const pixels = new Uint8ClampedArray(width * height * 4);
      for (let y = 0; y < height; y += 1) {
        for (let x = 0; x < width; x += 1) {
          fill(x, y, pixels, (y * width + x) * 4);
        }
      }
      return pixels;
    }
    function solidBackground(width: number, height: number, bg: RgbColor): Uint8ClampedArray {
      const pixels = new Uint8ClampedArray(width * height * 4);
      for (let off = 0; off < pixels.length; off += 4) {
        pixels[off] = bg.r;
        pixels[off + 1] = bg.g;
        pixels[off + 2] = bg.b;
        pixels[off + 3] = 255;
      }
      return pixels;
    }
    describe("STANDARD_COLOR_KEYS", () => {
      it("마젠타(#FF00FF) 와 연보라(#FF678B) 를 포함한다", () => {
        expect(STANDARD_COLOR_KEYS).toContainEqual({ r: 255, g: 0, b: 255 });
        expect(STANDARD_COLOR_KEYS).toContainEqual({ r: 255, g: 103, b: 139 });
      });
    });
    describe("resolveBackgroundColor", () => {
      it("테두리가 이미 투명(alpha=0) 이면 null", () => {
        const pixels = makePixels(8, 8, (_x, _y, out, off) => {
          out[off + 3] = 0;
        });
        expect(resolveBackgroundColor(pixels, 8, 8)).toBeNull();
      });
      it("균일한 마젠타 배경이면 마젠타 반환", () => {
        expect(resolveBackgroundColor(solidBackground(8, 8, { r: 255, g: 0, b: 255 }), 8, 8)).toEqual({ r: 255, g: 0, b: 255 });
      });
      it("균일한 녹색 배경이면 녹색 반환", () => {
        expect(resolveBackgroundColor(solidBackground(8, 8, { r: 0, g: 255, b: 0 }), 8, 8)).toEqual({ r: 0, g: 255, b: 0 });
      });
      it("균일한 검은 배경이면 검은색 반환 (RM2K3)", () => {
        expect(resolveBackgroundColor(solidBackground(8, 8, { r: 0, g: 0, b: 0 }), 8, 8)).toEqual({ r: 0, g: 0, b: 0 });
      });
      it("테두리 색이 섞여 있으면 null", () => {
        const pixels = makePixels(8, 8, (x, y, out, off) => {
          const isTopOrBottom = y === 0 || y === 7;
          const bg: RgbColor = isTopOrBottom ? { r: 255, g: 0, b: 255 } : { r: 0, g: 255, b: 0 };
          out[off] = bg.r; out[off + 1] = bg.g; out[off + 2] = bg.b; out[off + 3] = 255;
        });
        expect(resolveBackgroundColor(pixels, 8, 8)).toBeNull();
      });
    });
    describe("applyAutoTransparencyKey", () => {
      it("투명 PNG(테두리 alpha=0) 에는 손대지 않는다", () => {
        const pixels = makePixels(8, 8, (x, y, out, off) => {
          const isBorder = x === 0 || x === 7 || y === 0 || y === 7;
          if (isBorder) { out[off + 3] = 0; }
          else { out[off] = 200; out[off + 1] = 100; out[off + 2] = 50; out[off + 3] = 255; }
        });
        const contentAlpha = pixels[(4 * 8 + 4) * 4 + 3];
        applyAutoTransparencyKey(pixels, 8, 8);
        expect(pixels[(4 * 8 + 4) * 4 + 3]).toBe(contentAlpha);
        expect(pixels[3]).toBe(0);
      });
      it("마젠타 배경을 키아웃", () => {
        const px = solidBackground(8, 8, { r: 255, g: 0, b: 255 });
        applyAutoTransparencyKey(px, 8, 8);
        expect(px[3]).toBe(0);
      });
      it("녹색 배경을 키아웃", () => {
        const px = solidBackground(8, 8, { r: 0, g: 255, b: 0 });
        applyAutoTransparencyKey(px, 8, 8);
        expect(px[3]).toBe(0);
      });
      it("검은 배경을 키아웃 (RM2K3 RTP)", () => {
        const px = solidBackground(8, 8, { r: 0, g: 0, b: 0 });
        applyAutoTransparencyKey(px, 8, 8);
        expect(px[3]).toBe(0);
      });
      it("콘텐츠 색(배경과 다른)은 보존", () => {
        const px = makePixels(8, 8, (x, y, out, off) => {
          const isContent = x >= 3 && x <= 4 && y >= 3 && y <= 4;
          const c: RgbColor = isContent ? { r: 220, g: 20, b: 20 } : { r: 255, g: 0, b: 255 };
          out[off] = c.r; out[off + 1] = c.g; out[off + 2] = c.b; out[off + 3] = 255;
        });
        applyAutoTransparencyKey(px, 8, 8);
        expect(px[(4 * 8 + 4) * 4 + 3]).toBe(255);
        expect(px[(4 * 8 + 4) * 4]).toBe(220);
        expect(px[3]).toBe(0);
      });
      it("흰 배경에서도 표준 마젠타 키가 적용된다", () => {
        const px = makePixels(8, 8, (x, y, out, off) => {
          const isMagenta = x === 3 && y === 4;
          const c: RgbColor = isMagenta ? { r: 255, g: 0, b: 255 } : { r: 255, g: 255, b: 255 };
          out[off] = c.r; out[off + 1] = c.g; out[off + 2] = c.b; out[off + 3] = 255;
        });
        applyAutoTransparencyKey(px, 8, 8);
        expect(px[3]).toBe(0);
        expect(px[(4 * 8 + 3) * 4 + 3]).toBe(0);
      });
    });
  });
});
