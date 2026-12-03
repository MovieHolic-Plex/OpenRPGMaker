/**
 * 『폭풍의 수문 요새』 — 크로노식 심리스 현장 커맨드 전투 대표 쇼케이스 데모 (약 5분, 엔딩 2종).
 *
 * 폭풍우가 몰아치는 밤, 버들항 외곽의 고대 수문 요새에서 봉인로가 폭주한다.
 * 수문 기사단 선봉대장 「카이」, 뇌광 전술 사수 「세라」, 빙결 룬 현자 「볼트」 3인 파티가
 * 화면 전환 없이 걷던 타일맵 위에서 곧바로 전술 반경 이동·기둥 엄폐·벽 격돌·전도성 수면 감전 연쇄·
 * 2/3인 공간 합체기(크로스 참격·팔콘 라인·델타 트라이어드)를 구사하며 요새 심부로 진격한다.
 *
 * 맵 3장:
 *   1. map_sb_outpost  수문 전초기지 — 부관 레나 브리핑 · 전술 교본 비석 · 보급 상자
 *   2. map_sb_sluice   뇌광의 수문 해자 — 수문 레버(changeTile 기믹: 전도성 얕은 물 개방) + Monster7·8 4방향 보행 적 편대 2연전
 *   3. map_sb_sanctum  고대 거신 봉인 제단 — 3×3 거대 보스 「태고의 룬 거신병」(FantasyBoss1#1, 48×48 네이티브) 다부위 파괴·차징 파훼 결전 + 엔딩 2분기
 */
import { charsetFrameIndex } from "@/assets/easyrpgRtp";
import { reviewedFaceIdForCharset } from "@/assets/reviewedCharsetFaces";
import { runTool } from "@/editor/tools/toolRunner";
import "@/editor/tools/toolRegistry";
import { createBlankProject } from "@/project/defaults";
import { DEFAULT_ACTOR_ID } from "@/project/defaults/constants";
import { blankFillTileFor, createBlankMap } from "@/project/defaults/defaultMaps";
import { deserialize, serialize } from "@/project/io";
import type {
  ActorRecord,
  Command,
  Dir,
  EventPage,
  EventPageCondition,
  GameEvent,
  GameMap,
  Project,
  TilesetDef,
} from "@/project/types";
import { FLAGSHIP_BEAT_MANIFESTS } from "./beats";
import { loreExec, writeCodex, type CodexEntry, type CodexRelation, type LoreExec } from "./loreKit";
import type { FlagshipDemoBuildResult } from "./types";

const M = {
  outpost: "map_sb_outpost",
  sluice: "map_sb_sluice",
  sanctum: "map_sb_sanctum",
} as const;

const ACTORS = {
  kai: DEFAULT_ACTOR_ID,
  sera: "actor_sb_sera",
  volt: "actor_sb_volt",
} as const;

const SW_BRIEFED = "sw_sb_briefed";
const SW_SUPPLY = "sw_sb_supply_taken";
const SW_SLUICE_OPEN = "sw_sb_sluice_open";
const SW_VANGUARD_CLEAR = "sw_ev_sb_crab_vanguard_clear";
const SW_AMBUSH_CLEAR = "sw_ev_sb_spider_ambush_clear";
const SW_BOSS_CLEAR = "sw_ev_sb_rune_titan_clear";

const END_TRIUMPH = "end_sb_triumph";
const END_SENTINEL = "end_sb_sentinel";

const BGM_OUTPOST = "cc0-bgm-town";
const BGM_SLUICE = "cc0-bgm-rtp-fld-003";
const BGM_SANCTUM = "cc0-bgm-rtp-mys-001";
const BGM_VICTORY = "cc0-bgm-rtp-res-002";
const SE_LEVER = "cc0-se-osx-switch-01";
const SE_CHEST = "cc0-se-orp-interface-interface3";
const SE_HEAL = "easyrpg-sound-flash1";

function exec(project: Project, name: string, args: Record<string, unknown>): void {
  const ctx = { project, assistantRun: false };
  const res = runTool(ctx, name, args, { dryRun: false, advisory: false, commitLint: false, shareUnchangedMaps: true });
  if (!res.ok) {
    throw new Error(`[storm-bastion] ${name} failed: ${res.summary} ${JSON.stringify(res.issues ?? [])}`);
  }
  Object.assign(project, ctx.project);
}

function autotileInterior(ts: TilesetDef, groupId: string): number | undefined {
  const ag = (ts.autotileGroups ?? []).find((g) => g.id === groupId);
  if (!ag) return undefined;
  return ag.variantMap?.[255] ?? ag.phaseVariants?.maps?.[0]?.[255] ?? ag.memberTileIds?.[0];
}

function findTileIndices(ts: TilesetDef): {
  readonly grass: number;
  readonly road: number;
  readonly wall: number;
  readonly water: number;
  readonly pillarUpper: number;
} {
  const grass = blankFillTileFor("beodeul_city", 737, ts);
  const road = autotileInterior(ts, "beodeul_plaza_autotile") ?? autotileInterior(ts, "beodeul_road_autotile") ?? grass;
  const wall = autotileInterior(ts, "beodeul_dungeon_rock_C") ?? autotileInterior(ts, "beodeul_dungeon_rock_B") ?? 1;
  const water = autotileInterior(ts, "beodeul_water_clear_brook") ?? autotileInterior(ts, "beodeul_canal_lake_47") ?? 8;
  let pillarUpper = -1;

  const pass = ts.passability ?? [];
  const meta = ts.tileMeta ?? [];
  for (let i = 0; i < meta.length; i += 1) {
    const m = meta[i];
    if (!m) continue;
    const flag = pass[i] as unknown;
    const isBlocked = flag === 0 || (typeof flag === "object" && flag !== null && !Object.values(flag as Record<string, unknown>).some(Boolean));
    if (!isBlocked) continue;
    const text = `${m.label ?? ""} ${(m.tags ?? []).join(" ")}`.toLowerCase();
    if (/바위|돌기둥|석상|나무통|상자|암석|boulder|rock|pillar|crate/.test(text) && !/지붕|벽면|성벽|건물|절벽|나무 위|계단/.test(text)) {
      pillarUpper = i;
      break;
    }
  }
  return { grass, road, wall, water, pillarUpper };
}

function paintFortressArena(
  map: GameMap,
  tiles: ReturnType<typeof findTileIndices>,
  opts: { readonly hasCanalGate?: boolean; readonly bossChamber?: boolean } = {},
): void {
  const { width: w, height: h } = map;
  map.lowerTiles.fill(tiles.grass);
  map.upperTiles.fill(-1);
  map.terrainDesign = {
    waterDepth: new Array(w * h).fill(0),
  };

  for (let y = 0; y < h; y += 1) {
    for (let x = 0; x < w; x += 1) {
      const idx = y * w + x;
      const isBorder = x === 0 || x === w - 1 || y === 0 || y === h - 1;
      const isNorthExit = y === 0 && x >= 11 && x <= 13 && !opts.bossChamber;
      const isSouthExit = y === h - 1 && x >= 11 && x <= 13;
      if (isBorder && !isNorthExit && !isSouthExit) {
        map.lowerTiles[idx] = tiles.wall;
        continue;
      }
      // 중앙 석조 회랑과 전술 교전 광장
      if ((x >= 5 && x <= w - 6 && y >= 3 && y <= h - 4) || (x >= 10 && x <= 14)) {
        map.lowerTiles[idx] = tiles.road;
      }
    }
  }

  // 수문 해자 맵: 처음엔 중앙 도랑(y=12, x=9..15)이 돌벽으로 막혀 있고, 레버 조작(changeTile) 시 얕은 전도성 수로로 바뀐다
  if (opts.hasCanalGate) {
    for (let x = 6; x <= w - 7; x += 1) {
      if (x >= 10 && x <= 14) {
        // 전도성 얕은 물 도랑 (통행 가능 + 번개 연쇄 전도)
        const idx = 12 * w + x;
        map.lowerTiles[idx] = tiles.road;
        map.terrainDesign.waterDepth![idx] = 1;
      } else {
        map.lowerTiles[12 * w + x] = tiles.water;
      }
    }
    // 수문 개방 전 북쪽 다리 차단석 (12, 9) — 레버의 changeTile 이 길 포석으로 바꿔 길을 연다
    map.lowerTiles[9 * w + 12] = tiles.wall;
    map.lowerTiles[9 * w + 11] = tiles.wall;
    map.lowerTiles[9 * w + 13] = tiles.wall;
    for (const sideX of [6, 7, 8, 9, 10, 14, 15, 16, 17]) {
      map.lowerTiles[9 * w + sideX] = tiles.wall;
    }
  }

  if (tiles.pillarUpper >= 0) {
    const spots = opts.bossChamber
      ? [[8, 11], [16, 11], [8, 7], [16, 7]]
      : [[8, 14], [16, 14]];
    for (const [px, py] of spots) {
      if (px! > 1 && px! < w - 2 && py! > 1 && py! < h - 2) {
        map.upperTiles[py! * w + px!] = tiles.pillarUpper;
      }
    }
  }
}

function sayLine(speaker: string, body: string, faceId?: string, side: "left" | "right" = "left"): Command[] {
  const cmds: Command[] = [];
  if (faceId) {
    cmds.push({ kind: "changeFace", resourceId: faceId, position: side, flipHorizontally: false } as Command);
  } else {
    cmds.push({ kind: "changeFace", resourceId: "", position: "left", flipHorizontally: false } as Command);
  }
  cmds.push({ kind: "text", speaker, body, position: "bottom" } as Command);
  return cmds;
}

function narrate(...lines: string[]): Command[] {
  return [
    { kind: "changeFace", resourceId: "", position: "left", flipHorizontally: false } as Command,
    ...lines.map((body) => ({ kind: "text", body, position: "bottom", context: "narration" } as Command)),
  ];
}

function npcPage(
  id: string,
  conditions: EventPageCondition[],
  commands: Command[],
  opts: {
    readonly tex?: string;
    readonly charIdx?: number;
    readonly dir?: Dir;
    readonly trigger?: "action" | "playerTouch" | "auto";
    readonly priority?: "below" | "same";
  } = {},
): EventPage {
  const dir = opts.dir ?? "down";
  const hasSprite = Boolean(opts.tex);
  return {
    id,
    name: id,
    conditions,
    graphic: hasSprite
      ? {
          sprite: { type: "bundled", id: opts.tex! },
          direction: dir,
          pattern: charsetFrameIndex({ characterIndex: opts.charIdx ?? 0, direction: dir, pattern: 1 }),
          transparent: false,
        }
      : { direction: dir, pattern: 0, transparent: true },
    movement: { type: "fixed", speed: 3, frequency: 3 },
    priority: opts.priority ?? (hasSprite ? "same" : "below"),
    overlapForbidden: hasSprite,
    trigger: { kind: opts.trigger ?? "action" },
    commands,
  } as unknown as EventPage;
}

function makeEvent(id: string, name: string, x: number, y: number, pages: EventPage[]): GameEvent {
  return {
    id,
    name,
    x,
    y,
    trigger: pages[0]?.trigger ?? { kind: "action" },
    commands: [],
    pages,
  } as GameEvent;
}

function configureSquadParty(project: Project): void {
  const baseHero = project.database.actors.find((a) => a.id === ACTORS.kai) ?? project.database.actors[0]!;
  const classBlade = project.database.classes[0]?.id ?? "class_1";
  const classArcher = project.database.classes[1]?.id ?? classBlade;
  const classMage = project.database.classes[2]?.id ?? classBlade;

  const kaiFace = reviewedFaceIdForCharset("oprn-charset-heroes1", 0) ?? baseHero.faceResourceId ?? "easyrpg-faceset-actor1-00";
  const seraFace = reviewedFaceIdForCharset("oprn-charset-heroes1", 1) ?? "easyrpg-faceset-actor1-01";
  const voltFace = reviewedFaceIdForCharset("oprn-charset-heroes1", 2) ?? "easyrpg-faceset-actor1-04";

  const kai: ActorRecord = {
    ...baseHero,
    id: ACTORS.kai,
    name: "카이",
    nickname: "수문 기사단 선봉장",
    classId: classBlade,
    initialLevel: 8,
    characterResourceId: "oprn-charset-heroes1",
    characterIndex: 0,
    faceResourceId: kaiFace,
  };
  const sera: ActorRecord = {
    ...JSON.parse(JSON.stringify(baseHero)),
    id: ACTORS.sera,
    name: "세라",
    nickname: "뇌광 전술 사수",
    classId: classArcher,
    initialLevel: 8,
    characterResourceId: "oprn-charset-heroes1",
    characterIndex: 1,
    faceResourceId: seraFace,
  };
  const volt: ActorRecord = {
    ...JSON.parse(JSON.stringify(baseHero)),
    id: ACTORS.volt,
    name: "볼트",
    nickname: "빙결 룬 현자",
    classId: classMage,
    initialLevel: 8,
    characterResourceId: "oprn-charset-heroes1",
    characterIndex: 2,
    faceResourceId: voltFace,
  };

  const partySet = new Set<string>([ACTORS.kai, ACTORS.sera, ACTORS.volt]);
  project.database.actors = [
    kai,
    sera,
    volt,
    ...project.database.actors.filter((a) => !partySet.has(a.id)),
  ];
  project.system.startActorIds = [ACTORS.kai, ACTORS.sera, ACTORS.volt];
  project.session.partyActorIds = [ACTORS.kai, ACTORS.sera, ACTORS.volt];
}

export function applyStormBastionLore(project: Project, run: LoreExec = loreExec): void {
  run(project, "set_world_canon", {
    canon: {
      name: "버들항 북쪽 폭풍의 수문 요새",
      premise:
        "버들항 북쪽 해협을 지키는 고대 마도 수문 요새가 폭풍우 속 마력 역류로 깨어나, 3인 전술 분대가 현장 교전으로 봉인 코어를 제압하는 전술 판타지 단편.",
      tones: ["hopeful", "mythic"],
      era: "중세 마도 판타지 해항 왕국",
      techCeiling: "수문 레버 장치, 고대 룬 마력로, 냉병기와 원소 마법",
      absences: ["현대 화기", "스마트폰", "자동차"],
      laws: {
        power: { present: true, note: "얕은 물 수로를 따라 번개 마력이 연쇄 전도되며, 3인 삼각 진형에서 합체기 델타 트라이어드가 발동한다." },
        gods: { present: true, note: "고대 해안 도시의 룬 현자들이 해일 방어용 수호 거신을 제단에 봉인했다." },
        death: { present: true, note: "수호 거신은 생명체가 아닌 마도 병기이며 코어를 정화하면 폭주가 멈춘다." },
        money: { present: true, note: "왕국 은화와 기사단 보급품을 사용한다." },
      },
      body: [
        "버들항 북쪽 해협의 『폭풍의 수문 요새』는 고대 해안 도시가 해일과 심해 마수를 막기 위해 세운 거대 수로 성채다.",
        "요새의 수문을 열면 바닥의 돌 도랑을 따라 얕은 마력수가 흐르며, 이 물줄기는 번개 마법을 맞았을 때 물 위의 모든 적에게 전류를 연쇄 전도하는 특성이 있다.",
        "수문 기사단의 선봉대장 카이, 뇌광 사수 세라, 빙결 현자 볼트는 화면이 잘리지 않는 현장 전술 대형으로 요새에 진입한다.",
        "돌기둥 뒤에 숨어 적의 직선 사격을 막고, 방패 충격파로 적을 벽과 기둥에 격돌시켜 기절시키며, 세 동료가 삼각형 진형을 이루는 순간 고대 합체기 『델타 트라이어드』가 발동한다.",
        "요새 최심부 제단에서는 마력 역류로 재가동된 3×3 거대 수호병기 『태고의 룬 거신병』이 과부하 광선을 충전하며 일행을 가로막는다.",
      ].join("\n\n"),
      status: "canon",
    },
  });

  const entries: readonly CodexEntry[] = [
    { id: "codex_sb_kai", type: "character", name: "카이", summary: "수문 기사단 선봉대장. 돌진 베기와 방패 충격파로 적을 돌기둥에 격돌시킨다.", refs: [{ kind: "actor", id: ACTORS.kai }] },
    { id: "codex_sb_sera", type: "character", name: "세라", summary: "뇌광 전술 사수. 직선 관통 번개창으로 수면 해자 위의 적들을 한꺼번에 감전시킨다.", refs: [{ kind: "actor", id: ACTORS.sera }] },
    { id: "codex_sb_volt", type: "character", name: "볼트", summary: "빙결 룬 현자. 빙창으로 거신병의 과부하 차징을 끊고 아군을 치유한다.", refs: [{ kind: "actor", id: ACTORS.volt }] },
    { id: "codex_sb_lena", type: "character", name: "부관 레나", summary: "전초기지에서 수문 개방 절차와 합체기 진형을 브리핑하는 작전 부관.", refs: [{ kind: "map", id: M.outpost }] },
    { id: "codex_sb_outpost", type: "place", name: "수문 전초기지", summary: "수문 기사단이 폭풍 속 출격을 준비하는 남쪽 성벽 교두보.", refs: [{ kind: "map", id: M.outpost }] },
    { id: "codex_sb_sluice", type: "place", name: "뇌광의 수문 해자", summary: "레버로 수문을 열면 전도성 얕은 물 도랑이 흐르는 중앙 전술 교전 구역.", refs: [{ kind: "map", id: M.sluice }] },
    { id: "codex_sb_sanctum", type: "place", name: "고대 거신 봉인 제단", summary: "요새 최심부의 마력로 제단. 태고의 룬 거신병이 잠들어 있다.", refs: [{ kind: "map", id: M.sanctum }] },
    { id: "codex_sb_order", type: "faction", name: "버들항 수문 기사단", summary: "해협 수문과 고대 마력로를 관리·수호하는 정예 전술 부대." },
    { id: "codex_sb_titan", type: "character", name: "태고의 룬 거신병", summary: "48×48 3×3 규모의 고대 마도 수호병기. 양팔 건틀릿과 흉부 코어 부위 파괴가 핵심이다.", refs: [{ kind: "map", id: M.sanctum }] },
    { id: "codex_sb_moat_rule", type: "concept", name: "전도성 수면 연쇄 감전", summary: "얕은 물 타일 위에 선 적 한 마리에게 번개 기술을 맞히면 연결된 수면 전체로 감전 피해가 번진다." },
    { id: "codex_sb_pillar_rule", type: "concept", name: "엄폐 기둥과 벽 격돌", summary: "돌기둥은 적의 직선 투사체를 막아 주며, 넉백 기술로 적을 기둥·성벽에 부딪치면 추가 격돌 피해를 입힌다." },
    { id: "codex_sb_triad", type: "concept", name: "삼각 공간 합체기 (델타 트라이어드)", summary: "카이·세라·볼트 3인이 적 주변에 삼각 포위 진형을 잡으면 발동하는 궁극 공간 합체기." },
  ];

  const relations: readonly CodexRelation[] = [
    { a: "codex_sb_kai", b: "codex_sb_order", kind: "memberOf", note: "선봉대장" },
    { a: "codex_sb_sera", b: "codex_sb_order", kind: "memberOf", note: "전술 사수" },
    { a: "codex_sb_volt", b: "codex_sb_order", kind: "memberOf", note: "룬 현자" },
    { a: "codex_sb_kai", b: "codex_sb_sera", kind: "allyOf", note: "2인 크로스 참격 파트너" },
    { a: "codex_sb_sera", b: "codex_sb_volt", kind: "allyOf", note: "2인 팔콘 라인 파트너" },
    { a: "codex_sb_titan", b: "codex_sb_sanctum", kind: "locatedIn", note: "제단 수호 거신" },
  ];

  writeCodex(project, run, entries, relations);

  for (const [characterId, displayName, note, nameColor] of [
    ["kai", "카이", "수문 기사단 선봉대장. 근접 돌파와 벽 격돌 넉백 담당.", "#60a5fa"],
    ["sera", "세라", "뇌광 전술 사수. 직선 번개창과 수면 감전 연쇄 담당.", "#facc15"],
    ["volt", "볼트", "빙결 룬 현자. 차징 차단 빙창과 범위 회복 담당.", "#38bdf8"],
    ["lena", "부관 레나", "수문 요새 전초기지 작전 부관.", "#f472b6"],
  ] as const) {
    run(project, "upsert_character_profile", {
      characterId,
      profile: { displayName, note, dialogue: { nameColor } },
    });
  }
}

export function createStormBastionFlagshipDemo(): FlagshipDemoBuildResult {
  const project = createBlankProject();
  project.meta.title = "폭풍의 수문 요새";
  project.meta.author = "OPRN Studio";
  project.system.playResolution = { width: 480, height: 270 };

  configureSquadParty(project);

  const ts = project.tilesets["beodeul_city"]!;
  const tiles = findTileIndices(ts);

  // 기존 빈 시작 맵 정리 후 3개 전술 맵 생성
  for (const oldId of Object.keys(project.maps)) {
    delete project.maps[oldId];
  }

  const outpost = createBlankMap("수문 전초기지", 24, 18, "beodeul_city", 16, ts);
  outpost.id = M.outpost;
  outpost.bgm = { mode: "custom", resourceId: BGM_OUTPOST };
  paintFortressArena(outpost, tiles);

  const sluice = createBlankMap("뇌광의 수문 해자", 24, 20, "beodeul_city", 16, ts);
  sluice.id = M.sluice;
  sluice.bgm = { mode: "custom", resourceId: BGM_SLUICE };
  paintFortressArena(sluice, tiles, { hasCanalGate: true });

  const sanctum = createBlankMap("고대 거신 봉인 제단", 24, 20, "beodeul_city", 16, ts);
  sanctum.id = M.sanctum;
  sanctum.bgm = { mode: "custom", resourceId: BGM_SANCTUM };
  paintFortressArena(sanctum, tiles, { bossChamber: true });

  project.maps[M.outpost] = outpost;
  project.maps[M.sluice] = sluice;
  project.maps[M.sanctum] = sanctum;
  project.startMapId = M.outpost;
  project.startPos = { x: 12, y: 14 };
  project.mapTree = {
    mapId: M.outpost,
    children: [
      { mapId: M.sluice, children: [{ mapId: M.sanctum, children: [] }] },
    ],
  };

  // 스위치 등록
  for (const [id, name] of [
    [SW_BRIEFED, "수문 요새 · 작전 브리핑 완료"],
    [SW_SUPPLY, "수문 요새 · 전술 보급 수령"],
    [SW_SLUICE_OPEN, "수문 요새 · 해자 수문 개방"],
    [SW_VANGUARD_CLEAR, "수문 요새 · 해자 전위대 제압"],
    [SW_AMBUSH_CLEAR, "수문 요새 · 내성 교량 복병 제압"],
    [SW_BOSS_CLEAR, "수문 요새 · 태고의 룬 거신병 제압"],
  ] as const) {
    if (!project.switches.some((s) => s.id === id)) {
      project.switches.push({ id, name });
    }
  }

  const kaiFace = project.database.actors[0]?.faceResourceId;
  const seraFace = project.database.actors[1]?.faceResourceId;
  const voltFace = project.database.actors[2]?.faceResourceId;
  const lenaFace = reviewedFaceIdForCharset("oprn-charset-fantasy-people1", 3) ?? "easyrpg-faceset-actor1-05";

  // 1) 전초기지 이벤트: 부관 레나 브리핑 · 전술 교본 비석 · 보급함 · 북쪽 출구
  outpost.events.push(
    makeEvent("ev_sb_lena", "부관 레나", 11, 11, [
      npcPage(
        "p_lena_brief",
        [],
        [
          ...sayLine("부관 레나", "카이 대장님! 폭풍우로 요새 마력로가 역류하면서 고대 수호병기들이 깨어났습니다.", lenaFace, "right"),
          ...sayLine("세라", "해자 수문을 열면 바닥 도랑에 얕은 물이 차올라요. 제 직선 번개창으로 한꺼번에 감전시킬 수 있어요!", seraFace, "left"),
          ...sayLine("볼트", "돌기둥 뒤에 서면 적의 사격을 막아 주고, 거신병이 과부하 포격을 모을 땐 내 빙창으로 끊으면 돼.", voltFace, "left"),
          ...sayLine("카이", "좋아. 북쪽 수문 해자를 돌파해 제단의 룬 거신병을 멈춘다!", kaiFace, "left"),
          { kind: "setSwitch", switchId: SW_BRIEFED, value: true } as Command,
        ],
        { tex: "tex_oprn_charset_fantasy_people1", charIdx: 3, dir: "down" },
      ),
    ]),
    makeEvent("ev_sb_tactical_stone", "전술 교본 비석", 14, 11, [
      npcPage(
        "p_stone",
        [],
        narrate(
          "【현장 커맨드 3대 전술 수칙】\n1. 전술 이동으로 돌기둥 뒤에 엄폐하거나 방패 충격파로 적을 벽·기둥에 격돌시키세요.",
          "2. 얕은 물 해자 위의 적에게 세라의 『번개창』을 쏘면 수면을 타고 연쇄 감전이 폭발합니다.",
          "3. 세 동료가 적 주위에 삼각 대형을 잡으면 3인 합체기 『델타 트라이어드』가 열립니다!",
        ),
        { tex: "tex_easyrpg_charset_object1", charIdx: 2, dir: "down" },
      ),
    ]),
    makeEvent("ev_sb_supply", "전술 보급함", 9, 12, [
      npcPage(
        "p_chest_closed",
        [{ kind: "switch", switchId: SW_SUPPLY, value: false }],
        [
          { kind: "playAudio", resourceId: SE_CHEST, loop: false, channel: "se" } as Command,
          { kind: "changeItem", itemId: project.database.items[0]?.id ?? "item_1", op: "+=", amount: 3 } as Command,
          { kind: "setSwitch", switchId: SW_SUPPLY, value: true } as Command,
          ...narrate("전술 보급함에서 응급 회복약을 3개 챙겼다!"),
        ],
        { tex: "tex_easyrpg_charset_object1", charIdx: 1, dir: "down" },
      ),
      npcPage(
        "p_chest_open",
        [{ kind: "switch", switchId: SW_SUPPLY, value: true }],
        narrate("보급함은 이미 비어 있다."),
        { tex: "tex_easyrpg_charset_object1", charIdx: 1, dir: "up" },
      ),
    ]),
    makeEvent("ev_sb_outpost_to_sluice", "해자로 진격", 12, 1, [
      npcPage(
        "p_to_sluice",
        [],
        [{ kind: "transfer", mapId: M.sluice, x: 12, y: 17, direction: "up", fade: "black" } as Command],
        { trigger: "playerTouch", priority: "below" },
      ),
    ]),
  );

  // 2) 뇌광의 수문 해자: 현장 커맨드 장면 2개(Monster7·Monster8 4방향 보행 적) + changeTile 수문 레버 + 남/북 출구
  exec(project, "author_field_command_scene", {
    mapId: M.sluice,
    preset: "terrainPhysics",
    anchorX: 12,
    anchorY: 12,
    troopId: "troop_sb_crab_vanguard",
    enemyIds: ["enemy_crab_rock", "enemy_eel_electric", "enemy_bat_cave"],
    waterTrench: true,
    coverPillars: true,
    equipPartyKit: true,
    eventId: "ev_sb_crab_vanguard",
    eventName: "수문 해자 바위대게 전위대",
    introLine: "얕은 물 해자 위로 바위 대게와 전기 뱀장어 무리가 몰려온다! 번개창으로 수면을 감전시켜라!",
    victoryLine: "수면 연쇄 감전으로 해자 전위대를 단숨에 제압했다!",
  });

  exec(project, "author_field_command_scene", {
    mapId: M.sluice,
    preset: "terrainPhysics",
    anchorX: 12,
    anchorY: 5,
    troopId: "troop_sb_spider_ambush",
    enemyIds: ["enemy_spider_widow", "enemy_mantis_blade", "enemy_sword_flying"],
    waterTrench: false,
    coverPillars: true,
    equipPartyKit: true,
    eventId: "ev_sb_spider_ambush",
    eventName: "내성 교량 독거미·마검 매복대",
    introLine: "과부 거미와 부유하는 마검이 기둥 사이를 포위한다! 크로스 참격과 벽 격돌로 돌파하자!",
    victoryLine: "교량 매복대를 돌파했다! 저 앞이 고대 거신 봉인 제단이다!",
  });

  project.maps[M.sluice]!.events.push(
    makeEvent("ev_sb_sluice_lever", "수문 개방 레버", 8, 10, [
      npcPage(
        "p_lever_off",
        [{ kind: "switch", switchId: SW_SLUICE_OPEN, value: false }],
        [
          { kind: "playAudio", resourceId: SE_LEVER, loop: false, channel: "se" } as Command,
          { kind: "changeTile", mapId: M.sluice, x: 11, y: 9, layer: "lower", tile: tiles.road } as Command,
          { kind: "changeTile", mapId: M.sluice, x: 12, y: 9, layer: "lower", tile: tiles.road } as Command,
          { kind: "changeTile", mapId: M.sluice, x: 13, y: 9, layer: "lower", tile: tiles.road } as Command,
          { kind: "setSwitch", switchId: SW_SLUICE_OPEN, value: true } as Command,
          ...sayLine("카이", "수문 차단석이 내려갔다! 내성 교량으로 진격한다!", kaiFace, "left"),
        ],
        { tex: "tex_easyrpg_charset_object1", charIdx: 4, dir: "down" },
      ),
      npcPage(
        "p_lever_on",
        [{ kind: "switch", switchId: SW_SLUICE_OPEN, value: true }],
        narrate("수문 차단석이 열려 내성 제단으로 가는 길이 뚫려 있다."),
        { tex: "tex_easyrpg_charset_object1", charIdx: 4, dir: "up" },
      ),
    ]),
    makeEvent("ev_sb_sluice_to_outpost", "전초기지로 귀환", 12, 18, [
      npcPage(
        "p_back_outpost",
        [],
        [{ kind: "transfer", mapId: M.outpost, x: 12, y: 2, direction: "down", fade: "black" } as Command],
        { trigger: "playerTouch", priority: "below" },
      ),
    ]),
    makeEvent("ev_sb_sluice_to_sanctum", "봉인 제단으로", 12, 1, [
      npcPage(
        "p_to_sanctum",
        [],
        [{ kind: "transfer", mapId: M.sanctum, x: 12, y: 17, direction: "up", fade: "black" } as Command],
        { trigger: "playerTouch", priority: "below" },
      ),
    ]),
  );

  // 3) 고대 거신 봉인 제단: 회복 결정 + 3×3 거대 판타지 보스(태고의 룬 거신병, FantasyBoss1#1) + 결말 제단(엔딩 2종)
  exec(project, "author_field_command_scene", {
    mapId: M.sanctum,
    preset: "terrainPhysics",
    anchorX: 12,
    anchorY: 9,
    troopId: "troop_sb_rune_titan",
    enemyIds: ["enemy_golem_stone", "enemy_scorpion_sand", "enemy_eye_floating"],
    boss: {
      enemyId: "enemy_golem_stone",
      name: "태고의 룬 거신병",
      giant3x3: true,
      widthTiles: 3,
      heightTiles: 3,
      chargeTitle: "태고 마력 과부하포",
      chargeKind: "cone",
      chargeLocks: ["ice", "lightning", "physical"],
      counterBreakerElement: "ice",
    },
    waterTrench: true,
    coverPillars: true,
    equipPartyKit: true,
    eventId: "ev_sb_rune_titan",
    eventName: "태고의 룬 거신병",
    introLine: "3×3 거대 수호병기 『태고의 룬 거신병』이 깨어났다! 양팔과 코어를 부수고 삼각 합체기로 끝내라!",
    victoryLine: "태고의 룬 거신병의 폭주 코어가 멈추며 제단에 푸른 평온이 돌아왔다!",
  });

  project.maps[M.sanctum]!.events.push(
    makeEvent("ev_sb_heal_crystal", "봉인 회복 결정", 9, 15, [
      npcPage(
        "p_heal",
        [],
        [
          { kind: "playAudio", resourceId: SE_HEAL, loop: false, channel: "se" } as Command,
          { kind: "recoverAll" } as Command,
          ...narrate("맑은 마력 결정의 빛이 파티 전원의 HP와 MP를 완전히 회복시켰다!"),
        ],
        { tex: "tex_easyrpg_charset_object1", charIdx: 6, dir: "down" },
      ),
    ]),
    makeEvent("ev_sb_sanctum_to_sluice", "수문 해자로", 12, 18, [
      npcPage(
        "p_back_sluice",
        [],
        [{ kind: "transfer", mapId: M.sluice, x: 12, y: 2, direction: "down", fade: "black" } as Command],
        { trigger: "playerTouch", priority: "below" },
      ),
    ]),
    makeEvent("ev_sb_core_altar", "고대 마력로 제어핵", 12, 4, [
      npcPage(
        "p_altar_locked",
        [{ kind: "switch", switchId: SW_BOSS_CLEAR, value: false }],
        narrate("거신병의 폭주 마력장이 제어핵을 감싸고 있다. 먼저 『태고의 룬 거신병』을 제압해야 한다!"),
        { tex: "tex_easyrpg_charset_object1", charIdx: 5, dir: "down" },
      ),
      npcPage(
        "p_altar_ready",
        [{ kind: "switch", switchId: SW_BOSS_CLEAR, value: true }],
        [
          ...sayLine("볼트", "마력로 제어핵이 안정됐어. 이제 봉인을 완전히 닫을지, 해협 방어막으로 전환할지 결정하자.", voltFace, "left"),
          {
            kind: "choices",
            cancelBehavior: "disallow",
            options: [
              {
                text: "역류 코어를 정화해 버들항에 새벽을 되찾는다 (정화 엔딩)",
                branch: [
                  { kind: "playAudio", resourceId: BGM_VICTORY, loop: true, channel: "bgm", fadeInMs: 600 } as Command,
                  ...sayLine("세라", "수문 해자의 먹구름이 걷히고 있어… 해냈어, 대장!", seraFace, "right"),
                  ...sayLine("카이", "모두 수고했다. 버들항으로 개선하자!", kaiFace, "left"),
                  { kind: "triggerEnding", endingId: END_TRIUMPH } as Command,
                ],
              },
              {
                text: "수호 룬을 재기동해 요새 파수꾼으로 남는다 (파수꾼 엔딩)",
                branch: [
                  { kind: "playAudio", resourceId: BGM_VICTORY, loop: true, channel: "bgm", fadeInMs: 600 } as Command,
                  ...sayLine("카이", "이 마력로를 우리 손으로 조율하면 어떤 해일도 항구를 덮치지 못할 거야.", kaiFace, "left"),
                  ...sayLine("볼트", "하하, 오늘부터 여기가 우리 전술 연구소네!", voltFace, "right"),
                  { kind: "triggerEnding", endingId: END_SENTINEL } as Command,
                ],
              },
            ],
          } as Command,
        ],
        { tex: "tex_easyrpg_charset_object1", charIdx: 5, dir: "down" },
      ),
    ]),
  );

  // 5컷 오프닝 (validateFlagshipStyleLock 최소 5컷 충족 + lockDemoOpening 이 skippable:false 고정)
  project.system.opening = {
    enabled: true,
    skippable: false,
    musicResourceId: BGM_SANCTUM,
    scenes: [
      { id: "sb_op_1", kind: "text", narration: "폭풍우가 해협을 가르는 한밤중,\n버들항 북쪽 『폭풍의 수문 요새』의 고대 마력로가 붉게 역류하기 시작했다.", durationMs: 2600 },
      { id: "sb_op_2", kind: "text", narration: "수문을 열면 성채 바닥을 적시는 전도성 물줄기.\n그 위로 심해와 동굴의 마물 무리가 줄지어 깨어난다.", durationMs: 2600 },
      { id: "sb_op_3", kind: "text", narration: "수문 기사단 선봉대장 카이, 뇌광 사수 세라, 빙결 현자 볼트 —\n세 사람은 화면 전환 없는 현장 전술 진형으로 성문을 넘는다.", durationMs: 2600 },
      { id: "sb_op_4", kind: "text", narration: "돌기둥 뒤에 몸을 숨기고, 수면 위로 연쇄 번개를 흘리며,\n삼각 포위가 완성되는 순간 합체기 『델타 트라이어드』가 작렬한다.", durationMs: 2600 },
      { id: "sb_op_5", kind: "text", narration: "목표는 최심부 제단의 거대 수호병기 『태고의 룬 거신병』.\n지금, 수문 요새 탈환 작전이 시작된다!", durationMs: 2600 },
    ],
  };

  const credits = [
    "폭풍의 수문 요새 — 현장 커맨드 전술 쇼케이스",
    "",
    "선봉대장 카이 · 뇌광 사수 세라 · 빙결 현자 볼트",
    "OPRN Heroes1 · Monster7~8 · FantasyBoss1 (3×3)",
    "",
    "만든 도구   OPRN Studio",
  ].join("\n");

  exec(project, "define_ending", {
    id: END_TRIUMPH,
    name: "뇌광과 빙결의 개선",
    priority: 10,
    conditions: [],
    presentation: { kicker: "폭풍의 수문 요새", badge: "정화 엔딩", musicResourceId: BGM_VICTORY, tone: "warm", portraits: "none", credits },
    epilogue: [],
  });
  exec(project, "define_ending", {
    id: END_SENTINEL,
    name: "수문 요새의 파수꾼",
    priority: 5,
    conditions: [],
    presentation: { kicker: "폭풍의 수문 요새", badge: "파수꾼 엔딩", musicResourceId: BGM_VICTORY, tone: "warm", portraits: "none", credits },
    epilogue: [],
  });

  // 미사용 타일셋 정리 (직렬화 용량 경량화)
  const keepTilesets = new Set(Object.values(project.maps).map((m) => m.tilesetId));
  for (const id of [...keepTilesets]) {
    for (const graft of project.tilesets[id]?.tileGrafts ?? []) keepTilesets.add(graft.sourceChipset);
  }
  for (const id of Object.keys(project.tilesets)) {
    if (!keepTilesets.has(id)) delete project.tilesets[id];
  }

  applyStormBastionLore(project);

  const serialized = serialize(project);
  const reloaded = deserialize(serialized);
  return {
    id: "storm-bastion",
    manifest: {
      ...FLAGSHIP_BEAT_MANIFESTS["storm-bastion"],
      mapCount: Object.keys(reloaded.maps).length,
      endingCount: reloaded.endings?.length ?? 0,
    },
    project: reloaded,
    serialized,
  };
}
