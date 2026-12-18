// 칩셋 표면 계약 — «이 칩셋에서 어느 칸이 길이고, 새 길은 무엇으로 까는가». 번들마다 제 꼬리표·역할 말로 선언하고, 읽는 쪽은 칸 번호 집합만 본다.
// 왜: 길 판정이 네 군데에서 이름표 낱말로 따로 돌아(«오토타일» 이 든 이름표만 길 등) 구성기 칩셋에서는 출구 길 잇기·길 폭 출구가 말없이 아무 일도 안 했다.
// 새 번들은 SURFACES 에 한 줄을 더한다(test/tilesetSurface.test.ts 가 길 칸·까는 재료가 실제로 풀리는지 본다). 선언 없는 칩셋(올린 것)은 FALLBACK 으로 읽는다.
import type { TilesetDef } from "./types";

/** 번들이 제 칸을 고르는 말 — 하나라도 맞으면 그 칸이다. */
export interface TilePick {
  /** tileMeta.tags 에 이 꼬리표가 (글자 그대로) 있는 칸. */
  readonly tags?: readonly string[];
  /** tileMeta.role 이 이것인 칸. */
  readonly roles?: readonly string[];
  /** 이름표가 이 식에 맞는 칸 — 꼬리표가 없는 칩셋만 쓴다. */
  readonly label?: RegExp;
}

export interface SurfaceDecl {
  /** 길 — 사람이 걸어 다니라고 깐 줄(흙길·포석길·보도·부두 널). 찻길은 뺀다. */
  readonly road: TilePick;
  /** 길에서 빼는 칸(같은 말을 쓰는 실내 바닥·소품). */
  readonly notRoad?: TilePick;
  /** 계단 — 오르내리는 칸. 안 적으면 번들 공통 말(STAIRS)로 읽는다. 다른 꼬리표를 쓰는 번들만 적는다. */
  readonly stairs?: TilePick;
  /** 낱장 문 — 벽에 붙이는 문 타일(건물 키트 밖). 안 적으면 번들 공통 말(DOORS)로 읽는다. 다른 꼬리표를 쓰는 번들만 적는다. */
  readonly doors?: TilePick;
  /** 새 길 칸을 까는 재료 — 오토타일 묶음 id 와 fill_region 에 주는 재료 말. 맵에 가장 많이 깔린 것을 쓴다. 없으면 이 칩셋의 길은 구성기만 낸다. */
  readonly lay?: readonly { readonly group: string; readonly material: string }[];
}

export interface TilesetSurface {
  /** 번들이 선언한 칩셋인가(아니면 낱말 추정). */
  readonly declared: boolean;
  readonly road: ReadonlySet<number>;
  /** 계단 칸 — 이름표 낱말이 아니라 굽기가 적은 역할·꼬리표(「지구라트(계단 신전)」「비상계단 아파트」는 계단이 아니다). */
  readonly stairs: ReadonlySet<number>;
  /** 낱장 문 칸 — 굽기가 문이라 적은 역할·꼬리표. 건물 타일은 뺀다(건물의 문은 그 구조 키트가 입구 부품으로 적는다 — 「목책 문」「에어록 모듈」은 통째로 문이 아니다). */
  readonly doors: ReadonlySet<number>;
  readonly lay: readonly { readonly material: string; readonly tiles: ReadonlySet<number> }[];
}

/** 번들 칩셋의 선언(칩셋 id). 꼬리표는 그 번들의 굽기가 tileMeta 에 쓴 말 그대로다. */
export const SURFACES: Readonly<Record<string, SurfaceDecl>> = {
  beodeul_city: {
    road: { tags: ["road", "sand", "farm_lane"] }, notRoad: { tags: ["prop"] },
    lay: [{ group: "beodeul_road_autotile", material: "버들항 · 길 포석 오토타일" }, { group: "beodeul_sand_autotile", material: "버들항 · 모랫길 오토타일" }],
  },
  snow_north: { road: { tags: ["길", "눈길", "다진 눈길", "판석"] }, lay: [{ group: "sn-at-pack", material: "다진 눈길 (모양 0)" }] },
  desert_east: {
    road: { tags: ["흙길", "포석", "길"] },
    notRoad: { tags: ["de-interior"] },
    lay: [
      { group: "de-at-road-on-sand", material: "사막 다진 흙길 (모래 위 8방 오토타일)" },
      { group: "de-at-flag-on-sand", material: "사암 포석 마당 (모래 위 8방 오토타일)" },
    ],
  },
  prehistoric: {
    road: { tags: ["흙길", "다리", "길"] },
    lay: [{ group: "ph-at-dirt-on-grass", material: "원시 밟힌 흙길 (풀밭 위 8방 오토타일)" }],
  },
  sengoku_edo: {
    road: { tags: ["흙길", "돌길", "길"] },
    lay: [
      { group: "se-at-dirt-on-grass", material: "에도 다진 흙길 (풀밭 위 8방 오토타일)" },
      { group: "se-at-stone-on-grass", material: "이시다타미 돌길 (풀밭 위 8방 오토타일)" },
    ],
  },
  murim_wuxia: {
    road: { tags: ["흙길", "돌길", "산길", "청석"] },
    lay: [
      { group: "mu-at-dirt-on-grass", material: "강호 황토 산길 (풀밭 위 8방 오토타일)" },
      { group: "mu-at-stone-on-grass", material: "연무장 청석 박석 (풀밭 위 8방 오토타일)" },
    ],
  },
  gothic_manor: { road: { tags: ["길", "포석", "판석", "흙길", "묘지 다진 흙바닥", "젖은 밤안개 성채 판석 바닥"] } },
  farm_valley: {
    road: { tags: ["길", "흙길", "포석", "농장 다진 흙길 오토타일 (목초지 잔디 위)", "농장 돌포석 마당 오토타일 (목초지 잔디 위)", "다진 농장 황토 흙길", "농장 마당 둥근 돌포석"] },
    lay: [
      { group: "fm-at-dirt-on-grass", material: "농장 다진 흙길 오토타일 (목초지 잔디 위)" },
      { group: "fm-at-cobble-on-grass", material: "농장 돌포석 마당 오토타일 (목초지 잔디 위)" },
    ],
  },
  wild_frontier: {
    road: { tags: ["길", "흙길", "포석", "석재", "하이랄 흙길 오토타일 (초원 위)", "고대 사당 석재 바닥 오토타일"] },
    lay: [
      { group: "wf-at-trail-on-steppe", material: "하이랄 흙길 오토타일 (초원 위)" },
      { group: "wf-at-shrine-floor", material: "고대 사당 석재 바닥 오토타일" },
    ],
  },
  hunter_gate: {
    road: { tags: ["길", "도로", "광장", "헌터 협회 화강석 광장 오토타일 (도심 아스팔트 위)", "심연 던전 현무암 길 오토타일 (마정석 암반 위)", "도심 통제 구역 아스팔트 도로", "헌터 협회 광장 화강석 바닥", "차원 던전 내부 암회색 현무암 판석"] },
    lay: [
      { group: "hg-at-plaza-on-asphalt", material: "헌터 협회 화강석 광장 오토타일 (도심 아스팔트 위)" },
      { group: "hg-at-slate-on-cavern", material: "심연 던전 현무암 길 오토타일 (마정석 암반 위)" },
    ],
  },
  occult_zombie: {
    road: { tags: ["길", "도로", "보도", "격리 구역 보도블록 오토타일 (골목 아스팔트 위)", "신당 황토 마당 오토타일 (골목 아스팔트 위)", "음산한 골목 젖은 아스팔트 바닥", "격리 구역 회색 보도블록 바닥", "무당집 뒷산 황토 마당 바닥"] },
    lay: [
      { group: "oz-at-pave-on-asphalt", material: "격리 구역 보도블록 오토타일 (골목 아스팔트 위)" },
      { group: "oz-at-earth-on-asphalt", material: "신당 황토 마당 오토타일 (골목 아스팔트 위)" },
    ],
  },
  steampunk_city: {
    road: {
      tags: [
        "길",
        "도로",
        "보도",
        "포석",
        "그을음 낀 빅토리아 화강암 포석",
        "헤링본 적벽돌 광장 포장",
        "화강암 연석 포석길 (공원 잔디 위)",
        "화강암 연석 포석길 (석탄재 마당 위)",
        "빅토리아 적벽돌 광장 (화강암 포석 위)",
        "석탄재 공업 오솔길 (공원 잔디 위)",
      ],
    },
    lay: [
      { group: "sp-v2-at-cobble-on-turf", material: "화강암 연석 포석길 (공원 잔디 위)" },
      { group: "sp-v2-at-brick-on-cobble", material: "빅토리아 적벽돌 광장 (화강암 포석 위)" },
    ],
  },
  cyberpunk_city: {
    road: {
      tags: [
        "도로",
        "길",
        "보도",
        "포석",
        "사이버 폴리머 보도 판석",
        "젖은 도심 아스팔트 도로",
        "구룡 뒷골목 노후 콘크리트 판석",
        "사이버 보도 연석 오토타일 (젖은 아스팔트 바탕)",
        "구룡 골목 콘크리트 오토타일 (젖은 아스팔트 바탕)",
        "메가코프 기하 광장 타일 오토타일 (사이버 보도 바탕)",
      ],
    },
    lay: [
      { group: "cp-v1-at-sidewalk-on-tarmac", material: "사이버 보도 연석 오토타일 (젖은 아스팔트 바탕)" },
      { group: "cp-v1-at-alley-on-tarmac", material: "구룡 골목 콘크리트 오토타일 (젖은 아스팔트 바탕)" },
    ],
  },
  pirate_isles: {
    road: { tags: ["길", "포석", "부두", "방파제"] },
    lay: [{ group: "pi-at-sandpath", material: "packed sand village path autotile sheet over grass, 47 varia" }, { group: "pi-at-path", material: "packed dirt jungle path autotile sheet over grass, 47 varian" }],
  },
  sky_island: {
    road: { tags: ["길", "광장", "다리", "잔교", "포석", "디딤돌"] },
    lay: [
      { group: "si-at-plaza-on-grass", material: "하늘섬 자갈 포석 (풀밭 위 8방 오토타일)" },
      { group: "si-at-stepstone-on-grass", material: "하늘섬 디딤돌 길 (풀밭 위 8방 오토타일)" },
    ],
  },
  sf_station: {
    road: { tags: ["도로", "길", "보도", "차선", "횡단보도"] },
    lay: [{ group: "sf-at-road", material: "night city asphalt road autotile with concrete curb on open sides, 16 variants" }, { group: "sf-at-regolith-path", material: "compacted moon regolith road autotile with wheel ruts and berm edges, 16 variants" }],
  },
  wasteland_ruins: {
    road: { tags: ["도로", "보도", "길", "포석", "콘크리트", "아스팔트", "갈라진 황무지 아스팔트 바닥"] },
    lay: [
      { group: "wl-asphalt", material: "금 간 아스팔트" },
      { group: "wl-at-tarmac-on-dirt", material: "갈라진 황무지 아스팔트 (황무지 흙 위 8방 오토타일)" },
      { group: "wl-at-slab-on-dirt", material: "금 간 콘크리트 판 (황무지 흙 위 8방 오토타일)" },
    ],
  },
  // 굽기가 «surfaces» 로 묶은 칸은 성채·도서관·탑 바닥 포석이다(맵 바탕). 같은 «포석» 꼬리표라도 길이 아니다.
  wizarding_world: {
    road: { tags: ["흙길", "골목", "포석", "돌길", "눈길", "오솔길"] },
    notRoad: { tags: ["surfaces"] },
    doors: { tags: ["문", "door", "출입구", "입구"] },
    lay: [
      { group: "wz-v3-at-flagstone-road", material: "마법학교 석회암 판석 길" },
      { group: "wz-v3-at-forest-dirt", material: "금지된 숲 이끼 오솔길" },
      { group: "wz-v3-at-snow-cobble", material: "호그스미드 눈둑 조약돌 거리" },
    ],
  },
  joseon_baram: {
    road: { tags: ["road64", "road16", "fld_trail32", "slab_edge16", "slab", "slab_dirt", "흙길", "돌길", "도로"] },
    stairs: { tags: ["in_stairs_wood_3", "in_stairs_wood_2", "in_stairs_stone_3", "in_stairs_down", "bank_stairs"] },
    lay: [
      { group: "jb_road64_autotile", material: "조선 흙길 (4변형)" }, { group: "jb_road16_autotile", material: "조선 흙길" },
      { group: "jb_slab_edge16_autotile", material: "국내성 석판 길 (오토타일)" }, { group: "jb_fld_trail32_autotile", material: "사냥터 짐승길" },
    ],
  },
  jp_city: {
    road: { roles: ["path"], tags: ["sidewalk", "lane", "crosswalk", "횡단보도"] }, doors: { tags: ["door"] },
    lay: [
      { group: "jp-sidewalk-curb", material: "보도 연석" }, { group: "jp-lane-road", material: "생활도로" },
      { group: "jp-gravel-lawn", material: "자갈 참배길" }, { group: "jp-inaka-at-dirt", material: "시골 흙길" },
    ],
  },
  modern_city: {
    road: { tags: ["walk", "sidewalk", "path", "crosswalk", "road", "도로", "길", "흙길", "판석", "보도"] },
    lay: [
      { group: "mc-sidewalk-curb", material: "보도 포석" },
      { group: "mc-at-dirt-on-grass", material: "시골 흙길·마당 (잔디 위 8방 오토타일)" },
      { group: "mc-at-pave-on-grass", material: "읍내 판석 보도 (잔디 위 8방 오토타일)" },
      { group: "mc-at-road-urban-asphalt", material: "현대 아스팔트 자유도로 (8방 오토타일)" },
      { group: "mc-at-road-damaged", material: "파손된 아스팔트 도로 (노면파손·포트홀 8방 오토타일)" },
      { group: "mc-at-road-apocalypse", material: "아포칼립스 폐허 도로 (균열·잡초 8방 오토타일)" },
      { group: "mc-at-road-zombieland", material: "좀비랜드 방치·감염 도로 (8방 오토타일)" },
      { group: "mc-at-road-badlands", material: "배드랜드 황무지 도로 (적토·바퀴자국 8방 오토타일)" },
      { group: "mc-at-road-snow", material: "눈길·빙판 겨울 도로 (8방 오토타일)" },
      { group: "mc-at-road-wet-neon", material: "비 젖은 네온 야간 도로 (8방 오토타일)" },
      { group: "mc-at-road-medieval-cobble", material: "중세 자갈길·코블스톤 (8방 오토타일)" },
      { group: "mc-at-road-medieval-dirt", material: "중세 마차 흙길 (비포장 8방 오토타일)" },
      { group: "mc-at-road-ancient-ruin", material: "고대 유적 이끼 석판길 (8방 오토타일)" },
      { group: "mc-at-road-east-asian", material: "동양·조선·무림 박석길 (8방 오토타일)" },
      { group: "mc-at-road-desert-sand", material: "사막·오아시스 사암길 (8방 오토타일)" },
      { group: "mc-at-road-cyber-metal", material: "SF·사이버펑크 금속 도로 (8방 오토타일)" },
      { group: "mc-at-road-boardwalk", material: "목재 판자길·부두 보드워크 (8방 오토타일)" },
      { group: "mc-at-road-gravel", material: "시골 자갈길·농로 (8방 오토타일)" },
      { group: "mc-at-road-lava-ash", material: "화산·마왕성 흑요석 길 (8방 오토타일)" },
    ],
  },
  modern_campus: {
    road: { tags: ["길", "보도", "포석", "횡단보도", "판석", "벽돌", "흙길"] },
    lay: [
      { group: "mcmp-at-brick-on-grass", material: "캠퍼스 붉은 벽돌 보도 (잔디 위 8방 오토타일)" },
      { group: "mcmp-at-pave-on-grass", material: "캠퍼스 화강암 판석 광장 (잔디 위 8방 오토타일)" },
    ],
  },
};

/** 선언 없는 칩셋(사용자가 올린 것·옛 시트) — 꼬리표·이름표의 흔한 길 낱말로 읽는다. 물·벽·지붕·풀·표지 이름표는 뺀다. */
const FALLBACK: SurfaceDecl = {
  road: { tags: ["road", "street", "path", "sidewalk", "길", "흙길", "도로", "보도", "인도", "포석"], label: /길|도로|포석|보도|인도|road|street|path|sidewalk|pavement|cobble/iu },
  notRoad: { label: /풀|잔디|grass|물|water|강|운하|벽|wall|지붕|roof|표지|이정표/iu },
};

/** 계단의 번들 공통 말 — 굽기들이 계단 칸에 쓰는 역할·꼬리표 그대로. */
const STAIRS: TilePick = { roles: ["stairs"], tags: ["계단", "stairs", "stair"] };
/** 낱장 문의 번들 공통 말 — 굽기들이 문 타일에 쓰는 역할·꼬리표 그대로(이름표의 「문」 글자가 아니다: 「가문비」「문루」「활 구멍」). */
const DOORS: TilePick = { roles: ["door"], tags: ["door", "문"] };

type Meta = { readonly label?: string; readonly tags?: readonly string[]; readonly role?: string } | null | undefined;

function picks(pick: TilePick | undefined, meta: Meta): boolean {
  if (!pick || !meta) return false;
  if (pick.roles && meta.role && pick.roles.includes(meta.role)) return true;
  if (pick.tags && meta.tags?.some((tag) => pick.tags!.includes(tag))) return true;
  return !!pick.label && pick.label.test(meta.label ?? "");
}

const cache = new WeakMap<object, TilesetSurface>();
const NONE: TilesetSurface = { declared: false, road: new Set(), stairs: new Set(), doors: new Set(), lay: [] };

/** 칩셋의 표면 — 선언(없으면 낱말 추정)을 칸 번호 집합으로 푼다. tileMeta 배열마다 한 번만 센다. */
export function tilesetSurface(tileset: Pick<TilesetDef, "id" | "tileMeta" | "autotileGroups"> | undefined): TilesetSurface {
  const meta = tileset?.tileMeta as readonly Meta[] | undefined;
  if (!tileset || !meta) return NONE;
  const hit = cache.get(meta);
  if (hit) return hit;
  const decl = SURFACES[tileset.id];
  const spec = decl ?? FALLBACK;
  const road = new Set<number>();
  const stairs = new Set<number>();
  const doors = new Set<number>();
  meta.forEach((m, tile) => {
    if (picks(spec.road, m) && !picks(spec.notRoad, m)) road.add(tile);
    if (picks(spec.stairs ?? STAIRS, m)) stairs.add(tile);
    if (m?.role !== "building" && picks(spec.doors ?? DOORS, m)) doors.add(tile);
  });
  const lay = (spec.lay ?? []).flatMap(({ group, material }) => {
    const members = tileset.autotileGroups?.find((g) => g.id === group)?.memberTileIds;
    return members?.length ? [{ material, tiles: new Set(members) }] : [];
  });
  const surface: TilesetSurface = { declared: !!decl, road, stairs, doors, lay };
  cache.set(meta, surface);
  return surface;
}
