import { describe, expect, it } from "vitest";
import type { StorePackManifest } from "@/assetStore/format";
import { explainStoreMusicPick, rankStoreMusic, scoreStoreMusic, storeMusicTracks } from "@/assetStore/storeMusicPick";
import { buildAutoMusicWant, inferMapStoreScene, pickSeededStoreTracks, tilesetMusicHint } from "@/ai/v2/place/autoStoreBgm";
import { resolveInstalledAudioId } from "@/editor/tools/musicAuthoringTools";
import { createBlankProject } from "@/project/defaults";
import { runTool } from "@/editor/tools/toolRunner";

const sha = (n: number): string => n.toString(16).padStart(64, "0");
let seq = 0;
function makeTrack(id: string, oprnMusic: Record<string, unknown>) {
  return { id, name: id, kind: "music" as const, blob: sha(++seq), mime: "audio/ogg" as const, meta: { oprnMusic } };
}
function makePack(slug: string, assets: ReturnType<typeof makeTrack>[]) {
  const manifest = {
    schema: "oprn-store-pack/1", title: slug, summary: "", description: "", tags: [], kind: "music",
    license: "OPRN-GAME", aiGenerated: true, credits: "", previews: [],
    content: { tilesets: {}, characters: [], objects: [], assets: Object.fromEntries(assets.map((a) => [a.id, a])) },
    blobs: assets.map((a) => ({ sha256: a.blob, mime: "audio/ogg", bytes: 10 })),
  } as unknown as StorePackManifest;
  return storeMusicTracks({ slug, latestVersion: 1, title: slug }, manifest);
}

describe("music selection fixes (2026-12-05)", () => {
  const loop = { loopable: true, lengthSec: 60 };

  describe("storeMusicPick tokenization, Korean stemming, and English mood mapping", () => {
    const POOL = [
      ...makePack("snes", [
        makeTrack("snes-morning", { ...loop, genre: "snes-jrpg", genreKo: "16비트 클래식 JRPG", sceneRoles: ["town"], mood: ["경쾌한", "생기 넘치는"], feelTags: ["16비트 SNES", "레트로"], summaryKo: "햇살 비치는 아침 광장." }),
        makeTrack("oprn-bgm-snes-jrpg-town-1", { ...loop, genre: "snes-jrpg", genreKo: "16비트 클래식 JRPG", sceneRoles: ["town"], mood: ["경쾌한", "따스한"], feelTags: ["16비트", "브라이트"], summaryKo: "햇살 비치는 광장." }),
      ]),
      ...makePack("joseon", [
        makeTrack("oprn-bgm-joseon-town-200-r2", { ...loop, genreLine: "joseon", genreKo: "조선 전통", cultureHeard: "yes", sceneRoles: ["town"], mood: ["차분한", "쓸쓸한"], summaryKo: "국악 실내악." }),
        makeTrack("joseon-night", { ...loop, genreLine: "joseon", genreKo: "조선 전통", cultureHeard: "yes", sceneRoles: ["town", "sad"], mood: ["서정적인", "슬픈", "고요한"], summaryKo: "비 내리는 밤 한옥 회랑." }),
      ]),
      ...makePack("school", [
        makeTrack("school-sad", { ...loop, genre: "school-horror", genreKo: "학교 호러", sceneRoles: ["tense"], mood: ["애잔한", "쓸쓸한"], feelTags: ["애절한 바이올린"], summaryKo: "쓸쓸한 욕실." }),
        makeTrack("school-creepy", { ...loop, genre: "school-horror", genreKo: "학교 호러", sceneRoles: ["dungeon", "tense"], mood: ["기묘한", "불안한"], feelTags: ["eerie atmosphere"], summaryKo: "뒤틀린 교실의 그림자." }),
      ]),
      ...makePack("fantasy", [
        makeTrack("fan-peaceful", { ...loop, genreLine: "fantasy", genreKo: "판타지 JRPG", sceneRoles: ["town"], mood: ["평화로운", "따뜻한", "포근한"], summaryKo: "평화로운 마을." }),
      ]),
      ...makePack("sym", [
        makeTrack("sym-happy", { ...loop, genre: "symphonic-jrpg", genreKo: "심포닉 판타지 JRPG", sceneRoles: ["town"], mood: ["경쾌한", "희망찬"], summaryKo: "밝고 경쾌한 동료 합류." }),
        makeTrack("sym-solemn", { ...loop, genre: "symphonic-jrpg", genreKo: "심포닉 판타지 JRPG", sceneRoles: ["town"], mood: ["장엄한", "비장한"], summaryKo: "어두운 폐허 성채." }),
      ]),
    ];

    it("does not let 1-char Korean '비' or '이' boost 16-bit SNES tracks", () => {
      const picked = rankStoreMusic(POOL, { scene: "town", query: "비 오는 밤의 고요하고 쓸쓸한 조선 마을", mood: "고요하고 쓸쓸한" });
      expect(picked[0]?.assetId).toBe("joseon-night");
      const why = explainStoreMusicPick(POOL[0]!, { scene: "town", query: "이 마을 비 오는 밤" }).why;
      expect(why).not.toMatch(/낱말 [^,]*(?:^|·)(?:비|이)(?:·|$)/u);
    });

    it("matches Korean inflected mood words and English mood words against Korean track moods", () => {
      const fan = POOL.find((t) => t.assetId === "fan-peaceful")!;
      expect(scoreStoreMusic(fan, { scene: "town", mood: "peaceful" })).toBeGreaterThan(scoreStoreMusic(fan, { scene: "town" }));
      expect(scoreStoreMusic(fan, { scene: "town", mood: "따뜻하고 평화롭게" })).toBeGreaterThan(scoreStoreMusic(fan, { scene: "town" }));
      const picked = rankStoreMusic(POOL, { scene: "town", query: "이 마을에 어울리는 평화로운 판타지 마을", mood: "peaceful" });
      expect(picked[0]?.assetId).toBe("fan-peaceful");
    });

    it("ranks genuinely eerie horror tracks above melancholic violin ballads for scary school requests", () => {
      const picked = rankStoreMusic(POOL, { scene: "tense", query: "폐교 교실 공포 학교 괴담", mood: "으스스하고 불안감" });
      expect(picked[0]?.assetId).toBe("school-creepy");
    });

    it("penalizes strictly cheerful tracks when a dark/cursed setting is requested", () => {
      const picked = rankStoreMusic(POOL, { scene: "town", query: "심포닉 판타지", mood: "어둡 저주 폐허" });
      expect(picked[0]?.assetId).toBe("sym-solemn");
    });

    it("handles Object.prototype keys like 'constructor' safely and matches 'bright' to '밝은'", () => {
      const brightTrack = makePack("bright-test", [
        makeTrack("bright-1", { ...loop, genreLine: "fantasy", genreKo: "판타지 JRPG", sceneRoles: ["town"], mood: ["밝은"], summaryKo: "햇살 마을." }),
      ])[0]!;
      expect(() => scoreStoreMusic(brightTrack, { scene: "town", mood: "constructor toString" })).not.toThrow();
      expect(scoreStoreMusic(brightTrack, { scene: "town", mood: "bright" })).toBeGreaterThan(
        scoreStoreMusic(brightTrack, { scene: "town" }),
      );
    });
  });

  describe("autoStoreBgm declaredTurn and mood/scene inference", () => {
    it("honors declared genre:'horror' on modern_campus instead of falling back to modern pop", () => {
      const scene = inferMapStoreScene({ name: "폐교 2층 공포 교실", mapRole: undefined }, { indoor: true }, { turn: { scope: "place", genre: "horror", kits: ["horror"] }, text: "폐교 2층 공포 교실 맵을 만들어 줘" });
      expect(scene).toBe("tense");
      const tsHint = tilesetMusicHint("modern_campus", "oprn-modern", 1, true);
      const want = buildAutoMusicWant(tsHint, "폐교 2층 공포 교실 맵을 만들어 줘", "", "폐교 2층 공포 교실", false, { turn: { scope: "place", genre: "horror", kits: ["horror"] }, tilesetId: "modern_campus" });
      expect(want.query).toContain("학교 공포");
      expect(want.query).not.toContain("현대");
      expect(want.mood).toContain("으스스");
    });

    it("honors declared genre:'romance' on modern_city instead of acid jazz city street", () => {
      const tsHint = tilesetMusicHint("modern_city", "oprn-modern", 1, false);
      const want = buildAutoMusicWant(tsHint, "따뜻하고 설레는 현대 연애 일상물 카페 실내 맵", "", "오후의 안부 카페", false, { turn: { scope: "place", genre: "romance" }, tilesetId: "modern_city" });
      expect(want.query).toContain("연애");
      expect(want.query).not.toContain("현대");
      expect(want.mood).toContain("따뜻");
    });

    it("preserves guarded game names like '이브' with feel suffix so expandStoreMusicQuery matches", () => {
      const tsHint = tilesetMusicHint("modern_city", "oprn-modern", 1, false);
      const want = buildAutoMusicWant(tsHint, "이브 스타일 공포 미술관 1층 전시실", "", "붉은 그림의 미술관", false);
      expect(want.query).toContain("이브 느낌");
    });

    it("infers dungeon scene for indoor underground prison maps", () => {
      expect(inferMapStoreScene({ name: "어두운 지하 감옥", mapRole: undefined }, { indoor: true })).toBe("dungeon");
      expect(inferMapStoreScene({ name: "Abandoned Mine", mapRole: undefined }, { indoor: true })).toBe("dungeon");
      expect(inferMapStoreScene({ name: "Jasmine Cafe", mapRole: undefined }, { indoor: true })).toBe("town");
    });

    it("does not extract 'sf' from ordinary words like 'Transform'", () => {
      const tsHint = tilesetMusicHint("joseon_baram", "oprn-joseon", 1, false);
      const want = buildAutoMusicWant(tsHint, "Transform this empty map into a peaceful village", "", "Peaceful Village", false);
      expect(want.query).toContain("조선");
      expect(want.query).not.toMatch(/\bsf\b/i);
    });

    it("excludes battle/boss/chase-primary tracks when auto-picking ambient tense map BGM", () => {
      const tracks = makePack("school-horror", [
        makeTrack("school-panic", { ...loop, genre: "school-horror", genreKo: "학교 호러", sceneRoles: ["battle", "tense"], mood: ["긴박한", "불안한"], summaryKo: "뒤틀린 복도의 추격." }),
        makeTrack("school-classroom", { ...loop, genre: "school-horror", genreKo: "학교 호러", sceneRoles: ["dungeon", "tense"], mood: ["기묘한", "불안한"], summaryKo: "뒤틀린 교실의 그림자." }),
      ]);
      for (const seed of ["seed-a", "seed-b", "seed-c", "seed-d"]) {
        const picked = pickSeededStoreTracks(tracks, { scene: "tense", query: "학교 호러", mood: "불안" }, seed, 4);
        expect(picked[0]?.assetId).toBe("school-classroom");
      }
    });
  });

  describe("set_game_audio installed store assetId resolution", () => {
    it("resolves unambiguous installed store assetId suffix to its full uploaded resourceId", () => {
      const project = createBlankProject();
      project.assets.uploaded["store_oprn_bgm_fantasy_jrpg_vol_1__oprn-bgm-fantasy-town-1"] = {
        id: "store_oprn_bgm_fantasy_jrpg_vol_1__oprn-bgm-fantasy-town-1",
        name: "Fantasy Town",
        kind: "music",
        ref: { sha256: sha(99), mime: "audio/ogg" },
        meta: { oprnMusic: { id: "oprn-bgm-fantasy-town-1" } },
      } as never;
      expect(resolveInstalledAudioId(project, "oprn-bgm-fantasy-town-1", "music")).toBe(
        "store_oprn_bgm_fantasy_jrpg_vol_1__oprn-bgm-fantasy-town-1",
      );
    });
  });

  describe("recommend_bgm scene coverage and punctuation/stopword filtering", () => {
    it("finds tense, sad, and victory tracks in the local catalog without falling back to unrelated savanna/worldmap tracks", () => {
      const project = createBlankProject();
      const tense = runTool({ project }, "recommend_bgm", { scene: "tense", query: "폐교 공포 교실 — 낮은 드론, 조용한 긴장감", limit: 5 }, { dryRun: false });
      expect(tense.ok).toBe(true);
      const tenseData = tense.data as { candidates: Array<{ resourceId: string; name: string }>; sceneFallback?: boolean };
      expect(tenseData.sceneFallback).toBeUndefined();
      expect(tenseData.candidates.length).toBeGreaterThan(0);
      expect(tenseData.candidates[0]!.name).not.toContain("사바나");

      const victory = runTool({ project }, "recommend_bgm", { scene: "victory", query: "승리 팡파르", limit: 5 }, { dryRun: false });
      expect((victory.data as { sceneFallback?: boolean }).sceneFallback).toBeUndefined();
    });
  });
});
