// 대량 추가된 캐릭터 칩셋(FantasyPeople 200·ScarloxyPeople 126·Wizarding 35·Heroes1 8·Undead 16) 및
// 1:1 짝 얼굴·흉상·전신 초상을 AI 조수가 검색·배치·파티 구성에서 제대로 활용하는지 검증한다.
// @vitest-environment node
import { describe, expect, it } from "vitest";
import "@/editor/tools";
import { queryNpcGraphics, resolveNpcGraphic, jrpgHeroesCharsetHint } from "@/assets/charsetQuery";
import { createBlankProject } from "@/project/defaults";
import { familyFits, pickPersonGraphic } from "@/ai/v2/place/people";
import { bustOfChip, settleSpeakerBustsIn } from "@/ai/v2/story/speakerBust";
import { pickChip } from "@/ai/v2/story/shipLookDefaults";
import { projectBrief } from "@/ai/v2/prompt/projectBrief";
import { conditionalCards } from "@/ai/v2/prompt/systemPrompt";
import { v2ToolPool } from "@/ai/v2/request/toolGroups";
import { QUERY_TOOLS } from "@/editor/tools/queryTools";
import { SPATIAL_TOOLS } from "@/editor/tools/spatialTools";
import { STORE_TOOLS } from "@/editor/tools/storeTools";
import { setWorkerStoreAccess, storeAutoSearchActive } from "@/assetStore/storeAccess";
import { setStoreAutoSearch, storeAutoSearchEnabled } from "@/editor/assetStore/storeHint";
import { compileSimplePages, resolveGraphic } from "@/editor/tools/eventCompile";
import { applyPackToProject, buildPack, decodePackBundle, encodePackBundle, storeAppearanceId } from "@/assetStore/pack";
import { STORE_PACK_SCHEMA, storeProjectId, validateManifest, type StorePackManifest } from "@/assetStore/format";
import type { GameMap, Project } from "@/project/types";

describe("AI 조수 대량 캐릭터 칩셋·페이스셋 활용 회귀 방지", () => {
  it("일반 역할 검색에서 ActorPoses 포즈 전용 시트가 끼어들지 않고, 포즈 질의 시에만 노출된다", () => {
    for (const query of ["대장장이", "기사", "어부", "선원", "연금술사"]) {
      const hits = queryNpcGraphics(query, 20);
      expect(hits.length, query).toBeGreaterThan(0);
      expect(hits.some((m) => m.entry.textureKey.startsWith("tex_oprn_charset_actor_poses")), query).toBe(false);
    }
    const poseHits = queryNpcGraphics("낚시 포즈", 20);
    expect(poseHits.length).toBeGreaterThan(0);
    expect(poseHits.every((m) => m.entry.textureKey.startsWith("tex_oprn_charset_actor_poses"))).toBe(true);
  });

  it("정확 라벨 일치(좀비·왕·수녀·집사·교수)가 신규 팩 후보를 잘라내지 않는다", () => {
    const zombies = queryNpcGraphics("좀비", 20);
    expect(zombies[0]?.entry.textureKey).toBe("tex_easyrpg_charset_monster1");
    expect(zombies.some((m) => m.entry.textureKey.startsWith("tex_oprn_charset_undead"))).toBe(true);
    expect(queryNpcGraphics("수녀", 20).some((m) => m.entry.textureKey.startsWith("tex_oprn_charset_fantasy_people"))).toBe(true);
    expect(queryNpcGraphics("집사", 20).some((m) => m.entry.textureKey.startsWith("tex_oprn_charset_fantasy_people"))).toBe(true);
    expect(resolveNpcGraphic("왕")?.textureKey).toBe("tex_easyrpg_charset_people3");
  });

  it("기본 목록(query:*)과 팩 별칭이 FantasyPeople·Wizarding 등 신규 팩을 바로 노출한다", () => {
    const browse = queryNpcGraphics("*", 20);
    expect(browse.some((m) => m.entry.textureKey.startsWith("tex_oprn_charset_fantasy_people"))).toBe(true);
    expect(queryNpcGraphics("fantasypeople", 50).length).toBe(50);
    expect(queryNpcGraphics("blacksmith", 10)[0]?.entry.textureKey).toMatch(/^tex_oprn_charset_fantasy_people/);
    expect(jrpgHeroesCharsetHint(undefined, "hero")).not.toContain("짝 얼굴이 없으니");
  });

  it("v2 familyFits 와 pickPersonGraphic 이 판타지·마법학교·몬스터·현대 맵별로 신규 팩을 정확히 고른다", () => {
    const project = createBlankProject() as Project;
    const base = project.maps[project.startMapId]!;
    const mapOf = (tilesetId: string): GameMap => ({ ...base, tilesetId });

    expect(familyFits(mapOf("beodeul_city"), "tex_oprn_charset_fantasy_people1")).toBe(true);
    expect(familyFits(mapOf("beodeul_city"), "tex_oprn_charset_heroes1")).toBe(true);
    expect(familyFits(mapOf("beodeul_city"), "tex_oprn_charset_scarloxy_people1")).toBe(false);
    expect(familyFits(mapOf("wizarding_world"), "tex_oprn_charset_wizarding1")).toBe(true);
    expect(familyFits(mapOf("monster_overworld"), "tex_oprn_charset_scarloxy_people1")).toBe(true);
    expect(familyFits(mapOf("modern_city"), "tex_oprn_charset_actor_poses1")).toBe(false);
    expect(familyFits(mapOf("modern_city"), "tex_oprn_charset_undead1")).toBe(false);

    const smith = pickPersonGraphic(project, base, "대장장이", "대장장이", true)!;
    expect(smith.textureKey).toMatch(/^tex_oprn_charset_fantasy_people/);
    expect(bustOfChip(smith.textureKey, smith.characterIndex)).toBeTruthy();

    const mayor = pickPersonGraphic(project, base, "촌장", "마을 촌장", true)!;
    expect(mayor.textureKey).toMatch(/^tex_oprn_charset_fantasy_people/);
    expect(bustOfChip(mayor.textureKey, mayor.characterIndex)).toBeTruthy();
  });

  it("list_resources(faceset) 가 16표정 도배 없이 다양한 신규 흉상·전신을 노출하고 영어·정확 id 검색을 모두 지원한다", () => {
    const listResources = QUERY_TOOLS.find((t) => t.name === "list_resources")!;
    const project = createBlankProject();

    const mageBusts = (listResources.run(project, { kind: "faceset", query: "마법사", portraitMode: "bust", limit: 20 }) as { data: { matches: { id: string }[] } }).data.matches;
    const uniqueSets = new Set(mageBusts.map((m) => m.id.replace(/-(?:bust|full)-[a-z]+$/u, "")));
    expect(uniqueSets.size).toBeGreaterThanOrEqual(15);
    expect(mageBusts.some((m) => m.id.startsWith("shared-fp-"))).toBe(true);

    const smithBusts = (listResources.run(project, { kind: "faceset", query: "blacksmith", portraitMode: "bust", limit: 20 }) as { data: { matches: { id: string }[] } }).data.matches;
    expect(smithBusts.length).toBeGreaterThanOrEqual(4);
    expect(smithBusts.every((m) => m.id.startsWith("shared-fp-"))).toBe(true);

    const browseBusts = (listResources.run(project, { kind: "faceset", query: "*", portraitMode: "bust", limit: 20 }) as { data: { matches: { id: string }[] } }).data.matches;
    expect(browseBusts.some((m) => m.id.startsWith("shared-fp-"))).toBe(true);

    const exact = (listResources.run(project, { kind: "faceset", query: "shared-people1-boy-expressions-full-wink", limit: 20 }) as { data: { matches: { id: string }[] } }).data.matches;
    expect(exact).toHaveLength(1);
    expect(exact[0]?.id).toBe("shared-people1-boy-expressions-full-wink");
  });
});

// 지정한 크기의 PNG 헤더 바이트 생성 (applyPackToProject 의 pngSize 검증 통과용)
function makePngBytes(width: number, height: number): Uint8Array {
  const bytes = Uint8Array.from([
    0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a, 0x00, 0x00, 0x00, 0x0d, 0x49, 0x48, 0x44, 0x52,
    0x00, 0x00, 0x00, 0x01, 0x00, 0x00, 0x00, 0x01, 0x08, 0x06, 0x00, 0x00, 0x00, 0x1f, 0x15, 0xc4,
    0x89, 0x00, 0x00, 0x00, 0x0a, 0x49, 0x44, 0x41, 0x54, 0x78, 0x9c, 0x63, 0x00, 0x01, 0x00, 0x00,
    0x05, 0x00, 0x01, 0x0d, 0x0a, 0x2d, 0xb4, 0x00, 0x00, 0x00, 0x00, 0x49, 0x45, 0x4e, 0x44, 0xae,
    0x42, 0x60, 0x82,
  ]);
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  view.setUint32(16, width, false);
  view.setUint32(20, height, false);
  return bytes;
}
const CHARSET_PNG = makePngBytes(288, 256);
const FACE_PNG = makePngBytes(48, 48);
const BUST_PNG = makePngBytes(128, 128);
const TILESET_PNG = makePngBytes(256, 32);
const SHA_A = "a".repeat(64);
const SHA_B = "b".repeat(64);
const SHA_C = "c".repeat(64);

function makeCharGenPackManifest(): StorePackManifest {
  return {
    schema: STORE_PACK_SCHEMA,
    title: "별빛 기사단 커스텀 팩",
    summary: "char-gen-v2 로 제작한 커스텀 캐릭터 팩",
    description: "커스텀 성기사와 짝 흉상·얼굴 초상",
    tags: ["fantasy", "knight"],
    kind: "character",
    license: "CC0-1.0",
    aiGenerated: true,
    credits: "local char-gen-v2",
    previewBlobs: [SHA_A],
    blobs: [
      { sha256: SHA_A, mime: "image/png", bytes: CHARSET_PNG.byteLength },
      { sha256: SHA_B, mime: "image/png", bytes: FACE_PNG.byteLength },
      { sha256: SHA_C, mime: "image/png", bytes: BUST_PNG.byteLength },
    ],
    content: {
      tilesets: {},
      assets: {
        sheet1: { id: "sheet1", name: "StarlightSheet1", kind: "charset", blob: SHA_A, mime: "image/png", meta: {} },
        paladinFace: { id: "paladinFace", name: "별빛 성기사 얼굴", kind: "faceset", blob: SHA_B, mime: "image/png", meta: {} },
        paladinBustBase: { id: "paladinBustBase", name: "별빛 성기사 흉상", kind: "picture", blob: SHA_C, mime: "image/png", meta: {} },
      },
      characters: [
        {
          asset: "sheet1",
          characterIndex: 0,
          label: "별빛 성기사",
          gender: "female",
          age: "youth",
          tags: ["성기사", "기사", "커스텀"],
          appearance: "은빛 갑옷과 푸른 망토의 여성 성기사",
          portraits: {
            face: "paladinFace",
            bust: { base: "paladinBustBase" },
          },
        },
      ],
    },
  };
}

function makeObjectGenPackManifest(): StorePackManifest {
  return {
    schema: STORE_PACK_SCHEMA,
    title: "황금 등불 공방 오브젝트 팩",
    summary: "object-gen-v2 로 제작한 거리 소품",
    description: "가로등과 분수 오브젝트 킷",
    tags: ["props", "lantern"],
    kind: "tileset",
    license: "CC0-1.0",
    aiGenerated: true,
    credits: "local object-gen-v2",
    previewBlobs: [SHA_A],
    blobs: [{ sha256: SHA_A, mime: "image/png", bytes: TILESET_PNG.byteLength }],
    content: {
      assets: {
        objSheet: { id: "objSheet", name: "황금 등불 시트", kind: "tileset", blob: SHA_A, mime: "image/png", meta: {} },
      },
      tilesets: {
        objTileset: {
          id: "objTileset",
          name: "황금 등불 오브젝트",
          image: { type: "uploaded", id: "objSheet" },
          kind: "custom",
          tileSize: 16,
          tilesPerRow: 16,
          count: 16,
          structureKits: [
            {
              id: "golden_lantern",
              kind: "section",
              name: "황금 가로등",
              width: 1,
              height: 2,
              rows: [{ tiles: [-1], upperTiles: [0] }, { tiles: [1], upperTiles: [-1] }],
              ai: { tags: ["가로등", "조명", "등불"], description: "object-gen-v2 황금 가로등" },
            },
          ],
        } as never,
      },
    },
  };
}

describe("char-gen-v2 · object-gen-v2 · 에셋 스토어 구조 통합 회귀 방지", () => {
  it("char-gen-v2/스토어 캐릭터 팩을 넣으면 검색 최상단·짝 초상·place_npc·v2 NPC 배치·대화 흉상이 end-to-end 로 동작한다", () => {
    const project = createBlankProject() as Project;
    const slug = "local-char-gen-starlight";
    applyPackToProject(project, makeCharGenPackManifest(), {
      slug,
      version: 1,
      author: "user",
      storeUrl: "local:char-gen-v2",
      itemUrl: "local:char-gen-v2/starlight",
      blob: (sha) => (sha === SHA_A ? CHARSET_PNG : sha === SHA_B ? FACE_PNG : BUST_PNG),
    });

    const sheetId = storeProjectId(slug, "sheet1");
    const faceId = storeProjectId(slug, "paladinFace");
    const bustId = storeProjectId(slug, "paladinBustBase");
    const appId = storeAppearanceId(slug, "sheet1", 0);

    // 1) list_npc_graphics 기본 목록 최상단 + appearanceId·face·portraitOptions 자동 연결
    const listNpc = QUERY_TOOLS.find((t) => t.name === "list_npc_graphics")!;
    const browse = (listNpc.run(project, {}) as { data: { matches: { textureKey: string; appearanceId?: string; face?: { resourceId: string } | null; portraitOptions: { mode: string; resourceId: string }[] }[] } }).data.matches;
    expect(browse[0]?.textureKey).toBe(sheetId);
    expect(browse[0]?.appearanceId).toBe(appId);
    expect(browse[0]?.face?.resourceId).toBe(faceId);
    expect(browse[0]?.portraitOptions.some((o) => o.mode === "bust" && o.resourceId === bustId)).toBe(true);

    // 2) list_resources(faceset, portraitMode:'bust') 가 파일명에 -bust 가 없어도 characterAppearances 로 흉상을 최상단 노출
    const listResources = QUERY_TOOLS.find((t) => t.name === "list_resources")!;
    const busts = (listResources.run(project, { kind: "faceset", query: "성기사", portraitMode: "bust", limit: 10 }) as { data: { matches: { id: string }[] } }).data.matches;
    expect(busts[0]?.id).toBe(bustId);

    // 3) resolveGraphic + compileSimplePages 가 uploaded 캐릭터를 에러 없이 해석하고 짝 외형 changeFace 를 자동 주입
    const graphic = resolveGraphic({ selectionId: `charset:${sheetId}:0` }, { project, overrides: project.charsetLabels });
    expect(graphic.sprite).toEqual({ type: "uploaded", id: sheetId });
    const [page] = compileSimplePages("ev_paladin", "세라", [{ lines: ["별빛이 인도하길."] }], graphic, { project });
    expect(page?.commands.some((c) => c.kind === "changeFace" && c.appearanceId === appId)).toBe(true);

    // 4) v2 familyFits·pickPersonGraphic·settleSpeakerBustsIn 이 uploaded 캐릭터를 offFamily 감점 없이 최우선 선택 + 흉상 해결
    const startMap = project.maps[project.startMapId]!;
    expect(familyFits(startMap, sheetId, false, project)).toBe(true);
    const picked = pickPersonGraphic(project, startMap, "성기사", "여성 성기사", true)!;
    expect(picked.textureKey).toBe(sheetId);
    expect(picked.faceResourceId).toBe(faceId);
    expect(bustOfChip(sheetId, 0, project)).toBe(bustId);

    const heroPick = pickChip("여성 성기사 세라", new Set(), project.charsetLabels, project)!;
    expect(heroPick.resourceId).toBe(sheetId);
    expect(heroPick.face).toBe(faceId);
    expect(heroPick.appearanceId).toBe(appId);
    // 역할이 다른 동료("여성 마법사")는 커스텀 성기사가 엉뚱하게 덮지 않고 마법사 칩을 고른다.
    const magePick = pickChip("여성 마법사 리나", new Set(), project.charsetLabels, project)!;
    expect(magePick.resourceId).not.toBe(sheetId);

    startMap.events.push({
      id: "ev_test_bust",
      name: "세라",
      x: 2,
      y: 2,
      trigger: { kind: "action" },
      commands: [],
      pages: [{ id: "p0", name: "세라", conditions: [], graphic, trigger: { kind: "action" }, priority: "same", overlapForbidden: true, movement: { type: "fixed", speed: 3, frequency: 3 }, commands: [{ kind: "text", speaker: "세라", body: "준비됐나요?" }] }],
    });
    const settled = settleSpeakerBustsIn(project);
    expect(settled.length).toBeGreaterThan(0);
    const settledFace = startMap.events.find((e) => e.id === "ev_test_bust")?.pages?.[0]?.commands.find((c) => c.kind === "changeFace");
    expect(settledFace && settledFace.kind === "changeFace" ? settledFace.resourceId : undefined).toBe(bustId);
  });

  it("object-gen-v2 오브젝트 팩이 list_spatial_designs 최상단에 노출되고 projectBrief 에 요약된다", () => {
    const project = createBlankProject() as Project;
    expect(projectBrief(project)).not.toContain("[Project custom/imported assets");

    const slug = "local-obj-gen-lanterns";
    applyPackToProject(project, makeObjectGenPackManifest(), {
      slug,
      version: 1,
      author: "user",
      storeUrl: "local:object-gen-v2",
      itemUrl: "local:object-gen-v2/lanterns",
      blob: () => TILESET_PNG,
    });

    const listSpatial = SPATIAL_TOOLS.find((t) => t.name === "list_spatial_designs")!;
    const res = listSpatial.run(project, { kind: "object", query: "가로등", mapId: project.startMapId, limit: 10 }) as { data: { shared: { rows: { id: string; name: string }[] } } };
    expect(res.data.shared.rows[0]?.name).toBe("황금 가로등");
    expect(res.data.shared.rows[0]?.id).toContain("golden_lantern");

    const brief = projectBrief(project);
    expect(brief).toContain("[Project custom/imported assets");
    expect(brief).toContain("황금 등불 공방 오브젝트 팩");
    expect(brief).toContain("황금 가로등");
  });

  it("AI v2 도구 풀에 store_search 와 store_install 이 포함되어 스토어 에셋을 검색·설치할 수 있다", () => {
    const pool = new Set(v2ToolPool());
    expect(pool.has("store_search")).toBe(true);
    expect(pool.has("store_install")).toBe(true);
  });

  it("스토어 자동 검색 옵션은 기본 On 이며, 끄면 자동 검색 카드·호출을 막고 직접 요청만 허용한다", async () => {
    const project = createBlankProject() as Project;
    const storeSearch = STORE_TOOLS.find((t) => t.name === "store_search")!;
    const catalogCalls: unknown[] = [];
    const baseAccess = {
      url: "https://store.openrpgmaker.com",
      autoInstall: true,
      catalog: async (input: unknown) => {
        catalogCalls.push(input);
        return { items: [], total: 0, page: 1, pageSize: 20 };
      },
      item: async () => { throw new Error("unused"); },
      manifest: async () => { throw new Error("unused"); },
      blob: async () => new Uint8Array(),
    };

    try {
      // 기본값 On
      expect(storeAutoSearchEnabled()).toBe(true);
      setWorkerStoreAccess({ ...baseAccess, autoSearch: true, userMentionedStore: false });
      expect(storeAutoSearchActive()).toBe(true);
      expect(conditionalCards(project, project.startMapId, "기사 캐릭터 놓아줘").some((c) => c.includes("[Asset store auto-search: ON]"))).toBe(true);
      await storeSearch.prepare!({ query: "기사", kind: "character" }, project);
      expect(storeSearch.run(project, { query: "기사", kind: "character" }).summary).toContain("스토어");
      expect(catalogCalls.length).toBe(1);

      // Off 상태: 자동 검색 카드 제거 + 자발적 store_search 차단
      setWorkerStoreAccess({ ...baseAccess, autoSearch: false, userMentionedStore: false });
      expect(storeAutoSearchActive()).toBe(false);
      expect(conditionalCards(project, project.startMapId, "기사 캐릭터 놓아줘").some((c) => c.includes("[Asset store auto-search: ON]"))).toBe(false);
      await storeSearch.prepare!({ query: "마법사", kind: "character" }, project);
      expect(() => storeSearch.run(project, { query: "마법사", kind: "character" })).toThrow(/스토어 에셋 자동 검색/);
      expect(catalogCalls.length).toBe(1);

      // Off 상태라도 사용자가 스토어를 직접 언급하면 허용
      setWorkerStoreAccess({ ...baseAccess, autoSearch: false, userMentionedStore: true });
      await storeSearch.prepare!({ query: "마법사", kind: "character", userAsked: true }, project);
      expect(storeSearch.run(project, { query: "마법사", kind: "character", userAsked: true }).summary).toContain("스토어");
      expect(catalogCalls.length).toBe(2);

      // localStorage 토글 확인 (Node 환경에서는 안전하게 무시/복원)
      setStoreAutoSearch(false);
      setStoreAutoSearch(true);
    } finally {
      setWorkerStoreAccess(null);
    }
  });

  it("에디터에서 생성한 캐릭터(charset + 짝 초상)를 buildPack 으로 스토어 팩으로 묶어 다른 프로젝트에 넣으면 AI 조수가 1순위로 사용한다", async () => {
    const author = createBlankProject() as Project;
    author.assets.uploaded["gen_hero_sheet"] = {
      id: "gen_hero_sheet", name: "생성 기사 시트", kind: "charset", dataUrl: "", meta: { width: 288, height: 256 }, generatedBy: "character-appearance",
    };
    author.assets.uploaded["gen_hero_face"] = {
      id: "gen_hero_face", name: "생성 기사 얼굴", kind: "faceset", dataUrl: "", meta: { width: 48, height: 48 }, generatedBy: "character-appearance",
    };
    author.assets.uploaded["gen_hero_bust"] = {
      id: "gen_hero_bust", name: "생성 기사 흉상", kind: "picture", dataUrl: "", meta: { width: 128, height: 128 }, generatedBy: "character-appearance",
    };
    author.charsetLabels = [
      ...(author.charsetLabels ?? []),
      { textureKey: "gen_hero_sheet", characterIndex: 0, label: "여명 수호기사", gender: "male", age: "youth", tags: ["기사", "수호기사"], appearance: "황금 갑옷의 젊은 수호기사", spriteType: "uploaded" },
    ];
    author.database.characterAppearances = [
      ...(author.database.characterAppearances ?? []),
      {
        id: "app_gen_hero",
        name: "여명 수호기사",
        description: "황금 갑옷의 젊은 수호기사",
        charset: { resourceId: "gen_hero_sheet", characterIndex: 0 },
        face: { resourceId: "gen_hero_face" },
        bust: { resourceId: "gen_hero_bust" },
      },
    ];

    const byteMap: Record<string, Uint8Array> = {
      gen_hero_sheet: CHARSET_PNG,
      gen_hero_face: FACE_PNG,
      gen_hero_bust: BUST_PNG,
    };
    const shaMap = new Map<Uint8Array, string>([[CHARSET_PNG, SHA_A], [FACE_PNG, SHA_B], [BUST_PNG, SHA_C]]);
    // charset 하나만 선택해도 closeSelection 이 연결된 face·bust 초상까지 자동 동반 패키징
    const built = await buildPack(
      author,
      { tilesetIds: [], assetIds: ["gen_hero_sheet"] },
      { title: "여명 수호기사 팩", summary: "생성 캐릭터 테스트", description: "테스트", tags: ["knight"], kind: "character", license: "CC0", aiGenerated: false, credits: "tester" },
      { readAsset: async (a) => byteMap[a.id]!, sha256: async (b) => shaMap.get(b) ?? SHA_A },
    );
    expect(built.manifest.aiGenerated).toBe(true);
    expect(validateManifest(built.manifest).ok).toBe(true);
    expect(built.manifest.content.characters?.[0]?.portraits).toEqual({
      face: "gen_hero_face",
      bust: { base: "gen_hero_bust" },
    });

    // 바이너리 번들(OPK1) 왕복 → 다른 빈 프로젝트에 설치
    const bundle = encodePackBundle(built.manifest, (sha) => built.blobs.get(sha)!.bytes);
    const decoded = decodePackBundle(bundle);
    const target = createBlankProject() as Project;
    const slug = "dawn-guardian-pack";
    applyPackToProject(target, decoded.manifest, {
      slug,
      version: 1,
      author: "tester",
      storeUrl: "https://store.openrpgmaker.com",
      itemUrl: `https://store.openrpgmaker.com/items/${slug}`,
      blob: (sha) => decoded.blobs.get(sha)!,
    });

    const installedSheet = storeProjectId(slug, "gen_hero_sheet");
    const installedBust = storeProjectId(slug, "gen_hero_bust");
    const listNpc = QUERY_TOOLS.find((t) => t.name === "list_npc_graphics")!;
    const matches = (listNpc.run(target, { query: "여명 수호기사" }) as { data: { matches: { textureKey: string; portraitOptions: { mode: string; resourceId: string }[] }[] } }).data.matches;
    expect(matches[0]?.textureKey).toBe(installedSheet);
    expect(matches[0]?.portraitOptions.some((o) => o.mode === "bust" && o.resourceId === installedBust)).toBe(true);
    const listResources = QUERY_TOOLS.find((t) => t.name === "list_resources")!;
    const busts = (listResources.run(target, { kind: "faceset", query: "수호기사", portraitMode: "bust", limit: 10 }) as { data: { matches: { id: string }[] } }).data.matches;
    expect(busts[0]?.id).toBe(installedBust);
  });
});
