/**
 * 대표 데모 #3 『D-7: 축제의 밤에 고백할게!』 (`festival-heart`)
 * **정통 한국 아파트 단지(`한빛 그린빌 아파트`) & 동별 공동현관·엘리베이터 홀 & 한국형 3-Bay 세대 평면 빌더**.
 *
 * 기존 일본식 목조 연립 코타츠 원룸(`old-apartment`)·2층 단독주택(`family-house`) 템플릿을 완전히 폐기하고,
 * 한국 플레이어가 첫눈에 "진짜 한국 아파트 단지다!"라고 느끼도록 9개 주거 맵 전체를 전용 설계로 조립한다.
 *
 *  1. `fh_apt_complex` — 『한빛 그린빌 아파트 단지』 (101동 · 102동 · 201동 · 관리사무소 4개 건물 100% 진입 + 어린이 놀이터 + 분리수거장 + 택배 탑차 + 지상 주차장 + 경비초소·차단기)
 *  2. `fh_guardhouse`  — 『한빛아파트 관리사무소 · 경비실』 (16채널 CCTV 상황실 · 민원 데스크 · 보관 택배/분실물실)
 *  3. `fh_apartment`   — 『한빛아파트 101동 1층 공동현관 · 엘리베이터 홀』 (우편함 · 무인택배함 · 트윈 엘리베이터 · 비상계단 · 102호 방화문)
 *  4. `fh_siwoo_home`  — 『한빛아파트 101동 301호 · 한시우네 집』 (현관 3연동 중문 · 오크 마루 거실 · 남향 통베란다/세탁실 · 시스템 주방/식당 · 한시우의 방 · 부모님 안방 · 가족 욕실 — 7실 한국 3-Bay 평면!)
 *  5. `fh_minjae_home` — 『한빛아파트 101동 102호 · 강민재네 집』 (현관 중문 · 거실/오픈주방 · 1층 화단 베란다 · 강민재의 방 · 욕실)
 *  6. `fh_apt_102`     — 『한빛아파트 102동 1층 공동현관 · 엘리베이터 홀』
 *  7. `fh_dohyun_home` — 『한빛아파트 102동 402호 · 서도현네 집』 (현관 중문 · 월넛 거실/주방 · 서도현 방음 어쿠스틱 홈스튜디오 · 남향 베란다 · 욕실)
 *  8. `fh_apt_201`     — 『한빛아파트 201동 1층 공동현관 · 엘리베이터 홀』
 *  9. `fh_yuna_home`   — 『한빛아파트 201동 504호 · 한유나네 집』 (현관 중문 · 화이트 오크 거실/주방 · 한유나의 방 · 강변 전망 남향 베란다 · 욕실)
 */
import { ensureInteriorApertures } from "@/editor/handInterior/apertures";
import { buildHandInteriorLayers, MODERN_CITY_INTERIOR_SPEC, roomSpecOf, type HandInteriorInput } from "@/editor/handInterior/builder";
import { applyInteriorAtmosphere } from "@/editor/handInterior/interiorAtmosphere";
import { isPassable } from "@/project/collision";
import { MODERN_CITY_ID } from "@/project/defaults/modernCity";
import { lawnTile } from "@/project/modernCityBoard";
import { modernCityPaletteFromTileset } from "@/project/modernCityStreetComposer";
import type { Command, Dir, EventPageMovement, GameEvent, GameMap, Project, TilesetDef, Trigger } from "@/project/types";

export const FH_APT_MAP = {
  aptComplex: "fh_apt_complex",
  guardhouse: "fh_guardhouse",
  apartment: "fh_apartment",
  siwooHome: "fh_siwoo_home",
  minjaeHome: "fh_minjae_home",
  apt102: "fh_apt_102",
  dohyunHome: "fh_dohyun_home",
  apt201: "fh_apt_201",
  yunaHome: "fh_yuna_home",
} as const;

export interface AptGridPoint {
  readonly x: number;
  readonly y: number;
}

export interface BuiltAptInterior {
  readonly mapId: string;
  readonly exitCells: AptGridPoint[];
  readonly exit: AptGridPoint;
  readonly entry: AptGridPoint;
}

export interface BuiltKoreanApartmentDistrict {
  readonly complexEntryFromDowntown: AptGridPoint;
  readonly complexSouthStrip: AptGridPoint[];
  readonly apartmentEntry: AptGridPoint;
  readonly apartmentExit: AptGridPoint;
  readonly siwooHomeEntry: AptGridPoint;
  readonly siwooHomeExit: AptGridPoint;
  readonly siwooBedroomWake: AptGridPoint;
}

const FIXED_MOVEMENT: EventPageMovement = { type: "fixed", speed: 3, frequency: 3 };

function inside(map: GameMap, x: number, y: number): boolean {
  return x >= 0 && y >= 0 && x < map.width && y < map.height;
}

function makeAptTransferEvent(
  id: string,
  name: string,
  at: AptGridPoint,
  toMapId: string,
  to: AptGridPoint,
  direction: Dir,
  triggerKind: "playerTouch" | "action" = "playerTouch",
  _sparkle = false,
  priority: "below" | "same" = "below",
  seId = "easyrpg-sound-move",
): GameEvent {
  const trigger: Trigger = { kind: triggerKind };
  const cmds: Command[] = [
    { kind: "playAudio", resourceId: seId, loop: false, channel: "se" } as Command,
    { kind: "transfer", mapId: toMapId, x: to.x, y: to.y, direction, fade: "black" } as Command,
  ];
  return {
    id,
    name,
    x: at.x,
    y: at.y,
    trigger,
    commands: cmds,
    pages: [
      {
        id: `${id}_p1`,
        name: "이동",
        conditions: [],
        graphic: {},
        trigger,
        priority,
        movement: FIXED_MOVEMENT,
        commands: cmds,
      },
    ],
  };
}

function createBlankCityMap(
  project: Project,
  id: string,
  name: string,
  width: number,
  height: number,
  fillLower: number,
  bgmResourceId: string,
): GameMap {
  const len = width * height;
  const map: GameMap = {
    id,
    name,
    tilesetId: MODERN_CITY_ID,
    tileSize: 16,
    width,
    height,
    lowerTiles: new Array<number>(len).fill(fillLower),
    lowerOverlayTiles: new Array<number>(len).fill(-1),
    upperTiles: new Array<number>(len).fill(-1),
    upperOverlayTiles: new Array<number>(len).fill(-1),
    events: [],
    bgm: { mode: "custom", resourceId: bgmResourceId },
  };
  project.maps[id] = map;
  return map;
}

/** 2-Layer(`tiles` + `upperTiles`) 및 단일 위층 키트를 모두 손실 없이 맵에 찍는다. */
export function stampCityKit2L(ts: TilesetDef, map: GameMap, kitId: string, x0: number, y0: number): void {
  const kit = ts.structureKits?.find((k) => k.id === kitId);
  if (!kit) {
    throw new Error(`[festival-heart:apt] 구조 키트를 찾을 수 없습니다: ${ts.id}/${kitId}`);
  }
  for (let dy = 0; dy < kit.height; dy += 1) {
    const row = kit.rows[dy];
    const hasUpperArr = Array.isArray(row?.upperTiles);
    for (let dx = 0; dx < kit.width; dx += 1) {
      const tx = x0 + dx;
      const ty = y0 + dy;
      if (!inside(map, tx, ty)) continue;
      const idx = ty * map.width + tx;
      const lo = row?.tiles?.[dx];
      const up = row?.upperTiles?.[dx];
      if (hasUpperArr) {
        if (typeof lo === "number" && lo >= 0) map.lowerTiles[idx] = lo;
        if (typeof up === "number" && up >= 0) {
          if (map.upperTiles[idx]! >= 0 && map.upperOverlayTiles) map.upperOverlayTiles[idx] = up;
          else map.upperTiles[idx] = up;
        }
      } else if (typeof lo === "number" && lo >= 0) {
        // 바닥 전용 키트(예: mc-prop-kr-play-floor)는 lowerTiles에, 일반 위층 소품은 upperTiles에 찍는다.
        const isGroundKit = kit.ai?.layerHome === "lower" || kitId === "mc-prop-kr-play-floor";
        if (isGroundKit) {
          map.lowerTiles[idx] = lo;
        } else {
          if (map.upperTiles[idx]! >= 0 && map.upperOverlayTiles) map.upperOverlayTiles[idx] = lo;
          else map.upperTiles[idx] = lo;
        }
      }
    }
  }
}

/** 남향 건물 키트를 스탬프하고 연속된 각 출입문(`doors` · `access`) 좌표를 정확히 반환한다. */
function stampComplexBuilding(
  ts: TilesetDef,
  map: GameMap,
  kitId: string,
  x0: number,
  y0: number,
  paveTile = 7,
): { readonly doors: AptGridPoint[]; readonly access: AptGridPoint[]; readonly doorSpans: { x: number; y: number; w: number }[] } {
  const pal = modernCityPaletteFromTileset(ts);
  const kit = pal.kit(kitId);
  if (!kit) {
    throw new Error(`[festival-heart:apt] 아파트 단지 건물 키트가 없습니다: ${kitId}`);
  }
  stampCityKit2L(ts, map, kitId, x0, y0);
  const rawAcc = kit.access?.length ? kit.access : [{ dx: Math.floor(kit.width / 2), dy: kit.height }];
  const uniqAcc = rawAcc
    .filter((a, i, arr) => arr.findIndex((o) => o.dx === a.dx) === i)
    .sort((a, b) => a.dx - b.dx);
  const access = uniqAcc.map((a) => ({ x: x0 + a.dx, y: y0 + a.dy }));
  const doors = access.map((a) => ({ x: a.x, y: a.y - 1 }));
  for (const a of access) {
    if (inside(map, a.x, a.y)) {
      map.upperTiles[a.y * map.width + a.x] = -1;
      map.lowerTiles[a.y * map.width + a.x] = paveTile;
    }
  }
  // 복도식/계단식 판상형 아파트(101동·102동)처럼 출입구가 2곳인 경우 문 구간을 각각 분리해 등록한다!
  const doorSpans: { x: number; y: number; w: number }[] = [];
  for (const d of doors) {
    const last = doorSpans[doorSpans.length - 1];
    if (last && last.y === d.y && last.x + last.w === d.x) {
      last.w += 1;
    } else {
      doorSpans.push({ x: d.x, y: d.y, w: 1 });
    }
  }
  return { doors, access, doorSpans };
}

function buildCustomKoreanInterior(
  project: Project,
  mapId: string,
  name: string,
  layout: HandInteriorInput,
  bgmResourceId: string,
  exitSide: "south" | "west" | "east" | "north" = "south",
): BuiltAptInterior {
  ensureInteriorApertures(project, MODERN_CITY_ID);
  const ts = project.tilesets[MODERN_CITY_ID]!;
  const spec = roomSpecOf(ts) ?? MODERN_CITY_INTERIOR_SPEC;
  const layers = buildHandInteriorLayers(layout, ts, spec);
  const errs = layers.issues.filter((i) => i.severity === "error");
  if (errs.length > 0) {
    throw new Error(`[festival-heart:apt] ${mapId} 실내 조립 오류: ${JSON.stringify(errs)}`);
  }
  if (layers.unreachedFloor.length > 0) {
    throw new Error(`[festival-heart:apt] ${mapId} 도달 불가 바닥 칸 발생: ${JSON.stringify(layers.unreachedFloor.slice(0, 6))}`);
  }
  const map: GameMap = {
    id: mapId,
    name,
    tilesetId: MODERN_CITY_ID,
    tileSize: 16,
    width: layers.width,
    height: layers.height,
    lowerTiles: [...layers.lowerTiles],
    lowerOverlayTiles: [...layers.lowerOverlayTiles],
    upperTiles: [...layers.upperTiles],
    upperOverlayTiles: [...layers.upperOverlayTiles],
    ...(layers.structurePlacements?.length ? { structurePlacements: [...layers.structurePlacements] } : {}),
    events: [],
    climate: { mode: "indoor" },
    bgm: { mode: "custom", resourceId: bgmResourceId },
  };
  const floorCoords: AptGridPoint[] = [];
  for (let fy = 0; fy < map.height; fy += 1) {
    for (let fx = 0; fx < map.width; fx += 1) {
      if (isPassable(project, map, fx, fy)) floorCoords.push({ x: fx, y: fy });
    }
  }
  applyInteriorAtmosphere(map, MODERN_CITY_ID, layout, spec, floorCoords);
  project.maps[mapId] = map;

  const exitCells: AptGridPoint[] = [];
  if (exitSide === "west" || exitSide === "east") {
    const edgeX = exitSide === "west" ? 0 : map.width - 1;
    const inX = exitSide === "west" ? 1 : map.width - 2;
    for (let y = 1; y < map.height - 1; y += 1) {
      if (isPassable(project, map, edgeX, y) && isPassable(project, map, inX, y)) {
        exitCells.push({ x: edgeX, y });
      }
    }
  } else {
    const edgeY = exitSide === "north" ? 0 : map.height - 1;
    for (let x = 0; x < map.width; x += 1) {
      if (isPassable(project, map, x, edgeY)) exitCells.push({ x, y: edgeY });
    }
  }
  if (exitCells.length === 0) {
    throw new Error(`[festival-heart:apt] ${mapId} (${exitSide}) 출구 칸이 없습니다.`);
  }
  const exit = exitCells[Math.floor(exitCells.length / 2)]!;
  const [dx, dy] = exitSide === "west" ? [1, 0] : exitSide === "east" ? [-1, 0] : exitSide === "north" ? [0, 1] : [0, -1];
  const entry =
    inside(map, exit.x + dx, exit.y + dy) && isPassable(project, map, exit.x + dx, exit.y + dy)
      ? { x: exit.x + dx, y: exit.y + dy }
      : { x: Math.max(1, Math.min(map.width - 2, exit.x + dx * 2)), y: Math.max(1, Math.min(map.height - 2, exit.y + dy * 2)) };
  return { mapId, exitCells, exit, entry };
}

function linkComplexBuildingToInterior(
  complexMap: GameMap,
  interiorMap: GameMap,
  interiorMeta: BuiltAptInterior,
  slug: string,
  enterLabel: string,
  exitLabel: string,
  building: { readonly doors: AptGridPoint[]; readonly access: AptGridPoint[]; readonly doorSpans: { x: number; y: number; w: number }[] },
): void {
  building.doors.forEach((door, idx) => {
    const suffix = idx === 0 ? "" : `_${idx + 1}`;
    complexMap.events.push(
      makeAptTransferEvent(
        `fh_tr_cplx_to_${slug}${suffix}`,
        enterLabel,
        door,
        interiorMeta.mapId,
        interiorMeta.entry,
        "up",
        "playerTouch",
        false,
        "same",
      ),
    );
  });
  complexMap.doors = [
    ...(complexMap.doors ?? []),
    ...building.doorSpans.map((sp) => ({
      x: sp.x,
      y: sp.y,
      w: sp.w,
      h: 1,
      style: "slide" as const,
      hinge: "both" as const,
      fit: "art" as const,
      auto: true,
    })),
  ];
  const outLanding = building.access[Math.floor(building.access.length / 2)]!;
  interiorMeta.exitCells.forEach((ex, idx) => {
    const suffix = idx === 0 ? "" : `_${idx + 1}`;
    interiorMap.events.push(
      makeAptTransferEvent(
        `fh_tr_${slug}_to_cplx${suffix}`,
        exitLabel,
        ex,
        FH_APT_MAP.aptComplex,
        outLanding,
        "down",
        "playerTouch",
        false,
        "below",
      ),
    );
  });
}

/**
 * 한국형 아파트 단지 야외 맵(`fh_apt_complex`) + 관리사무소 + 3개 동 공동현관 엘리베이터 홀 + 4개 세대 평면을 일괄 생성하고,
 * `fh_downtown` 북동쪽 은행나무 단지 진입로(`x=40..45, y=0..10`)와 왕복 연결한다.
 */
export function buildKoreanApartmentComplexAndUnits(project: Project): BuiltKoreanApartmentDistrict {
  const ts = project.tilesets[MODERN_CITY_ID]!;
  const pal = modernCityPaletteFromTileset(ts);
  const sidewalkTile = pal.group("mc:sidewalk")[0] ?? 7;
  const plazaTiles = pal.group("mc:plaza");
  const brickA = plazaTiles[0] ?? 20;
  const brickB = plazaTiles[1] ?? 21;
  const roadTile = pal.group("mc:road")[0] ?? 1;

  // ── 1. 한빛아파트 관리사무소 · 경비실 (`fh_guardhouse`, 16×12) ──────────────
  const guardhouseMeta = buildCustomKoreanInterior(
    project,
    FH_APT_MAP.guardhouse,
    "한빛아파트 관리사무소 · 경비실",
    {
      plan: [
        "################",
        "#........#.....#",
        "#........#.....#",
        "#........#.....#",
        "#........#.....#",
        "#........#.....#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#........#.....#",
        "#........#.....#",
        "####..##########",
      ],
      floor: "mci-stone-lobby",
      wall: "mci-wall-office",
      zones: [{ x0: 10, y0: 1, x1: 14, y1: 10, floor: "mci-vinyl-store", wall: "mci-wall-lobby" }],
      objects: [
        { id: "mci-window-day-park", x: 1, y: 1 },
        { id: "mci-tv-wall", x: 4, y: 1 },
        { id: "mci-wall-clock", x: 7, y: 1 },
        { id: "mci-notice-board", x: 13, y: 1 },
        { id: "mci-window-side-w", x: 0, y: 5 },
        { id: "mci-window-side-e", x: 15, y: 5 },
        { id: "mci-window-south", x: 11, y: 11 },
        { id: "mci-sidedoor-glass", x: 9, y: 8 },
        { id: "mci-filing", x: 1, y: 3 },
        { id: "mci-coffee-station", x: 7, y: 3 },
        { id: "mci-rack", x: 10, y: 3 },
        { id: "mci-chair-office-s", x: 4, y: 5 },
        { id: "mci-desk-pc", x: 4, y: 6 },
        { id: "mci-wait-bench", x: 1, y: 9 },
        { id: "home-monstera", x: 8, y: 10 },
      ],
    },
    "cc0-bgm-rtp-qui-001",
  );
  stampCityKit2L(ts, project.maps[FH_APT_MAP.guardhouse]!, "mo2k-c20-parcel-doorstep", 12, 7);

  // ── 2. 101동 1층 공동현관 · 엘리베이터 홀 (`fh_apartment`, 22×15, 남쪽 주현관 + 동쪽 102호 방화 옆문!) ──
  const apt101LobbyMeta = buildCustomKoreanInterior(
    project,
    FH_APT_MAP.apartment,
    "한빛아파트 101동 1층 공동현관 · 엘리베이터 홀",
    {
      plan: [
        "######################",
        "#.............#......#",
        "#.............#......#",
        "#.............#......#",
        "#....................#",
        "#....................#",
        "#....................#",
        "#....................#",
        "#....................#",
        "#.............###..###",
        "#.............#.......",
        "#.............#.......",
        "#.............#.......",
        "#.............#......#",
        "#######..#############",
      ],
      floor: "mci-stone-lobby",
      wall: "mci-wall-lobby",
      objects: [
        { id: "mci-notice-board", x: 1, y: 1 },
        { id: "elev-floor-led", x: 8, y: 1 },
        { id: "elev-hall-lantern", x: 11, y: 1 },
        { id: "mci-wall-clock", x: 16, y: 1 },
        { id: "mci-window-side-w", x: 0, y: 6 },
        { id: "mci-window-side-w", x: 0, y: 9 },
        { id: "mci-window-south", x: 3, y: 14 },
        { id: "mci-window-south", x: 11, y: 14 },
        { id: "mci-mailboxes", x: 2, y: 3 },
        { id: "mci-mailboxes", x: 4, y: 3 },
        // (6..7, 3) 은 5프레임 무인 택배함(`fh_iprop_parcel_locker`) 자리로 비워 둔다!
        { id: "mci-elevator", x: 9, y: 3 },
        { id: "mci-elevator", x: 12, y: 3 },
        { id: "stairs-up-wall-stone", x: 17, y: 3 },
        { id: "mci-door-steel", x: 17, y: 9 },
        { id: "mci-sidedoor-steel", x: 21, y: 12 },
        { id: "home-monstera", x: 1, y: 12 },
        { id: "home-monstera", x: 12, y: 12 },
      ],
    },
    "cc0-bgm-rtp-qui-001",
  );
  stampCityKit2L(ts, project.maps[FH_APT_MAP.apartment]!, "mo2k-c20-parcel-doorstep", 15, 12);

  // ── 3. 101동 301호 · 한시우네 집 (`fh_siwoo_home`, 28×24 정통 한국 3-Bay + 남향 통베란다!) ──
  const siwooHomeMeta = buildCustomKoreanInterior(
    project,
    FH_APT_MAP.siwooHome,
    "한빛아파트 101동 301호 (한시우네 집)",
    {
      plan: [
        "############################",
        "#.........#......#.........#",
        "#.........#......#.........#",
        "#.........#......#.........#",
        "#.........#......#.........#",
        "#.........#......#.........#",
        "#.........#......#.........#",
        "#.........#......#.........#",
        "#.........#......#.........#",
        "####..#######.#####..#######",
        "#..........................#",
        "#..........................#",
        "#..........................#",
        "#..........................#",
        "#..........................#",
        "#..........................#",
        "#..........................#",
        "#..........................#",
        "#####..######..########..###",
        "#..................#.......#",
        "#..................#.......#",
        "#..................#.......#",
        "#..................#.......#",
        "#######################..###",
      ],
      floor: "mci-wood-oak",
      wall: "mci-wall-home",
      zones: [
        { x0: 11, y0: 1, x1: 16, y1: 8, floor: "mci-tile-small", wall: "mci-wall-tile" },
        { x0: 1, y0: 19, x1: 18, y1: 22, floor: "mci-tile-small", wall: "mci-wall-lobby" },
        { x0: 20, y0: 19, x1: 26, y1: 23, floor: "mci-stone-lobby", wall: "mci-wall-lobby" },
      ],
      objects: [
        // (A) 부모님 안방 (x=1..9, y=1..8) — 북창 + 서쪽 측면창·사선 햇살!
        { id: "mci-window-curtain", x: 4, y: 1 },
        { id: "mci-art-frame", x: 7, y: 1 },
        { id: "mci-window-side-w", x: 0, y: 5 },
        { id: "mc-ogv2-wardrobe-mirror", x: 1, y: 3 },
        { id: "mci-bedside", x: 4, y: 3 },
        { id: "mci-bed-double", x: 5, y: 3 },
        { id: "mci-bedside", x: 7, y: 3 },
        { id: "home-low-shelf", x: 8, y: 3 },
        { id: "mci-rug", x: 4, y: 6 },
        { id: "home-floor-lamp", x: 1, y: 7 },
        { id: "mci-door-wood", x: 4, y: 9 },

        // (B) 가족 욕실 (x=11..16, y=1..8)
        { id: "mci-window-blind", x: 13, y: 1 },
        { id: "home-vanity-sink", x: 11, y: 3 },
        { id: "mci-toilet", x: 14, y: 3 },
        { id: "home-ofuro", x: 14, y: 5 },
        { id: "home-bath-stool", x: 11, y: 6 },
        { id: "mci-door-toilet", x: 13, y: 9 },

        // (C) 한시우의 방 (x=18..26, y=1..8) — cg-siwoo-home-morning.png 와 좌측 침대·옷장·동쪽 측면창 햇살·우측 노트북 책상 1:1 일치!
        { id: "mci-wall-clock", x: 21, y: 1 },
        { id: "mci-window-day-park", x: 24, y: 1 },
        { id: "mci-window-side-e", x: 27, y: 4 },
        { id: "mci-wardrobe", x: 18, y: 3 },
        { id: "book-shelf", x: 21, y: 3 },
        { id: "mc-ogv2-desk-home", x: 24, y: 3 },
        { id: "mci-chair-office-n", x: 24, y: 4 },
        { id: "mc-ogv2-bed-single", x: 18, y: 5 },
        { id: "home-school-bag", x: 25, y: 5 },
        { id: "mci-door-wood", x: 19, y: 9 },

        // (D) 오크 강마루 거실 (x=1..15, y=10..17) — 서쪽 외벽 유리창·사선 채광 + 와이드 스마트 TV + 벽걸이 에어컨 + 소파!
        { id: "mci-art-frame", x: 2, y: 10 },
        { id: "home-wall-ac", x: 6, y: 10 },
        { id: "mci-window-side-w", x: 0, y: 14 },
        { id: "mc-ogv2-tv-console", x: 9, y: 12 },
        { id: "home-floor-lamp", x: 1, y: 13 },
        { id: "mci-coffee-table", x: 9, y: 14 },
        { id: "mci-sofa-n", x: 9, y: 16 },
        { id: "home-monstera", x: 2, y: 16 },

        // (E) 시스템 주방 · 식당 (x=15..26, y=10..17) — 동쪽 식탁 옆 측면창·사선 햇살!
        { id: "mci-window-side-e", x: 27, y: 14 },
        { id: "home-sink-counter", x: 15, y: 12 },
        { id: "home-appliance-rack", x: 17, y: 12 },
        { id: "mci-kitchen", x: 21, y: 12 },
        { id: "mci-fridge", x: 25, y: 12 },
        { id: "mci-chair-wood-e", x: 21, y: 15 },
        { id: "home-dining-set", x: 22, y: 15 },
        { id: "mci-chair-wood-w", x: 24, y: 15 },

        // (F) 남향 통베란다 & 다용도 세탁실 (x=1..18, y=19..22) — 실제 남쪽 외벽(y=23) 4연속 남향 유리창 + 서창!
        { id: "mci-door-glass", x: 5, y: 18 },
        { id: "mci-door-glass", x: 13, y: 18 },
        { id: "mci-window-side-w", x: 0, y: 21 },
        { id: "mci-window-south", x: 2, y: 23 },
        { id: "mci-window-south", x: 6, y: 23 },
        { id: "mci-window-south", x: 10, y: 23 },
        { id: "mci-window-south", x: 14, y: 23 },
        { id: "home-washing-machine", x: 17, y: 21 },
        { id: "home-laundry-basket", x: 15, y: 22 },

        // (G) 301호 현관 & 3연동 유리 중문 (x=20..26, y=19..23)
        { id: "mci-door-glass", x: 23, y: 18 },
        { id: "home-shoe-cabinet", x: 20, y: 21 },
        { id: "home-umbrella-stand", x: 26, y: 21 },
        { id: "home-genkan-shoes", x: 20, y: 22 },
      ],
    },
    "cc0-bgm-rtp-qui-001",
  );
  // 남향 통베란다에 한국 아파트 베란다 화분 선반 + 베란다 홈카페 원형 티테이블 배치!
  stampCityKit2L(ts, project.maps[FH_APT_MAP.siwooHome]!, "mo2k-c20-balcony-plant-sh", 1, 20);
  stampCityKit2L(ts, project.maps[FH_APT_MAP.siwooHome]!, "mo2k-c20-balcony-bistro-2", 8, 21);

  // ── 4. 101동 102호 · 강민재네 집 (`fh_minjae_home`, 24×22 서쪽 현관문·세로 중문 + 남향 전폭 1층 정원 베란다!) ──
  const minjaeHomeMeta = buildCustomKoreanInterior(
    project,
    FH_APT_MAP.minjaeHome,
    "한빛아파트 101동 102호 (강민재네 집)",
    {
      plan: [
        "########################",
        "#............#.........#",
        "#............#.........#",
        "#............#.........#",
        "#............#.........#",
        "#............#.........#",
        "#............#.........#",
        "#............#.........#",
        "######..#########.######",
        "#....#.................#",
        "#....#.................#",
        ".......................#",
        ".......................#",
        ".......................#",
        "#....#.................#",
        "#....#.................#",
        "########..######..######",
        "#......................#",
        "#......................#",
        "#......................#",
        "#......................#",
        "########################",
      ],
      floor: "mci-wood-oak",
      wall: "mci-wall-home",
      zones: [
        { x0: 14, y0: 1, x1: 22, y1: 7, floor: "mci-tile-small", wall: "mci-wall-tile" },
        { x0: 0, y0: 9, x1: 4, y1: 15, floor: "mci-stone-lobby", wall: "mci-wall-lobby" },
        { x0: 1, y0: 17, x1: 22, y1: 20, floor: "mci-tile-small", wall: "mci-wall-lobby" },
      ],
      objects: [
        // 강민재의 방 (x=1..12, y=1..7)
        { id: "mci-window-day-park", x: 3, y: 1 },
        { id: "pcb3-esports-poster", x: 10, y: 1 },
        { id: "mci-window-side-w", x: 0, y: 4 },
        { id: "mci-wardrobe", x: 1, y: 3 },
        { id: "book-shelf", x: 5, y: 3 },
        { id: "mc-ogv2-desk-home", x: 8, y: 3 },
        { id: "mci-chair-office-n", x: 8, y: 4 },
        { id: "mc-ogv2-bed-single", x: 1, y: 5 },
        { id: "home-school-bag", x: 11, y: 5 },
        { id: "mci-door-wood", x: 6, y: 8 },

        // 욕실 (x=14..22, y=1..7)
        { id: "mci-window-blind", x: 17, y: 1 },
        { id: "home-vanity-sink", x: 14, y: 3 },
        { id: "mci-toilet", x: 18, y: 3 },
        { id: "home-ofuro", x: 20, y: 5 },
        { id: "mci-door-toilet", x: 17, y: 8 },

        // 서쪽 현관 전실 (x=0..4, y=9..15) & 세로 유리 중문(x=5)
        { id: "mci-sidedoor-steel", x: 0, y: 13 },
        { id: "mci-doormat-v", x: 1, y: 13 },
        { id: "home-shoe-cabinet", x: 2, y: 11 },
        { id: "home-umbrella-stand", x: 4, y: 11 },
        { id: "mci-sidedoor-glass", x: 5, y: 13 },

        // 거실 & 오픈 주방 (x=6..22, y=9..15)
        { id: "home-wall-ac", x: 9, y: 9 },
        { id: "mci-window-side-e", x: 23, y: 13 },
        { id: "mc-ogv2-tv-console", x: 10, y: 11 },
        { id: "mci-coffee-table", x: 10, y: 13 },
        { id: "mci-sofa-n", x: 10, y: 15 },
        { id: "home-sink-counter", x: 14, y: 11 },
        { id: "mci-kitchen", x: 18, y: 11 },
        { id: "mci-fridge", x: 21, y: 11 },
        { id: "home-dining-set", x: 19, y: 14 },

        // 전폭 남향 1층 정원 베란다 (x=1..22, y=17..20)
        { id: "mci-door-glass", x: 8, y: 16 },
        { id: "mci-door-glass", x: 16, y: 16 },
        { id: "mci-window-side-w", x: 0, y: 19 },
        { id: "mci-window-south", x: 3, y: 21 },
        { id: "mci-window-south", x: 11, y: 21 },
        { id: "mci-window-south", x: 18, y: 21 },
        { id: "home-washing-machine", x: 21, y: 19 },
      ],
    },
    "cc0-bgm-rtp-qui-001",
    "west",
  );
  stampCityKit2L(ts, project.maps[FH_APT_MAP.minjaeHome]!, "mo2k-c20-balcony-plant-sh", 1, 18);

  // ── 5. 102동 1층 공동현관 · 엘리베이터 홀 (`fh_apt_102`, 16×12) ────────────
  const apt102LobbyMeta = buildCustomKoreanInterior(
    project,
    FH_APT_MAP.apt102,
    "한빛아파트 102동 1층 공동현관 · 엘리베이터 홀",
    {
      plan: [
        "################",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#######..#######",
      ],
      floor: "mci-stone-lobby",
      wall: "mci-wall-lobby",
      objects: [
        { id: "mci-notice-board", x: 2, y: 1 },
        { id: "elev-floor-led", x: 6, y: 1 },
        { id: "elev-hall-lantern", x: 9, y: 1 },
        { id: "mci-wall-clock", x: 10, y: 1 },
        { id: "mci-window-side-w", x: 0, y: 5 },
        { id: "mci-window-side-e", x: 15, y: 5 },
        { id: "mci-window-south", x: 3, y: 11 },
        { id: "mci-window-south", x: 11, y: 11 },
        { id: "mci-mailboxes", x: 3, y: 3 },
        { id: "mci-elevator", x: 7, y: 3 },
        { id: "stairs-up-wall-stone", x: 11, y: 3 },
        { id: "home-monstera", x: 1, y: 9 },
        { id: "home-monstera", x: 14, y: 9 },
      ],
    },
    "cc0-bgm-rtp-qui-001",
  );

  // ── 6. 102동 402호 · 서도현네 집 (`fh_dohyun_home`, 24×22 어쿠스틱 홈스튜디오 세대!) ──
  const dohyunHomeMeta = buildCustomKoreanInterior(
    project,
    FH_APT_MAP.dohyunHome,
    "한빛아파트 102동 402호 (서도현네 집)",
    {
      plan: [
        "########################",
        "#............#.........#",
        "#............#.........#",
        "#............#.........#",
        "#............#.........#",
        "#............#.........#",
        "#............#.........#",
        "#............#.........#",
        "#####..##########.######",
        "#......................#",
        "#......................#",
        "#......................#",
        "#......................#",
        "#......................#",
        "#......................#",
        "#......................#",
        "####..############..####",
        "#..............#.......#",
        "#..............#.......#",
        "#..............#.......#",
        "#..............#.......#",
        "###################..###",
      ],
      floor: "mci-wood-dark",
      wall: "mci-wall-home",
      zones: [
        { x0: 14, y0: 1, x1: 22, y1: 7, floor: "mci-tile-small", wall: "mci-wall-tile" },
        { x0: 1, y0: 17, x1: 15, y1: 20, floor: "mci-tile-small", wall: "mci-wall-lobby" },
        { x0: 16, y0: 17, x1: 22, y1: 21, floor: "mci-stone-lobby", wall: "mci-wall-lobby" },
      ],
      objects: [
        // 서도현의 방음 어쿠스틱 홈스튜디오 방 (x=1..12, y=1..7)
        { id: "mci-window-day-park", x: 3, y: 1 },
        { id: "mci-art-frame", x: 10, y: 1 },
        { id: "mci-jazz-turntable-rack", x: 1, y: 3 },
        { id: "book-shelf", x: 4, y: 3 },
        { id: "mc-ogv2-desk-home", x: 7, y: 3 },
        { id: "mci-chair-office-n", x: 7, y: 4 },
        { id: "kr2-piano-booth", x: 11, y: 5 },
        { id: "mc-ogv2-bed-single", x: 1, y: 5 },
        { id: "mci-door-wood", x: 5, y: 8 },

        // 욕실 (x=14..22, y=1..7)
        { id: "mci-window-blind", x: 17, y: 1 },
        { id: "home-vanity-sink", x: 14, y: 3 },
        { id: "mci-toilet", x: 18, y: 3 },
        { id: "home-ofuro", x: 20, y: 5 },
        { id: "mci-door-toilet", x: 17, y: 8 },

        // 월넛 거실 & 주방 (x=1..22, y=9..15)
        { id: "home-wall-ac", x: 7, y: 9 },
        { id: "mc-ogv2-tv-console", x: 10, y: 11 },
        { id: "mci-coffee-table", x: 10, y: 13 },
        { id: "mci-sofa-n", x: 10, y: 15 },
        { id: "home-floor-lamp", x: 1, y: 11 },
        { id: "home-sink-counter", x: 14, y: 11 },
        { id: "mc-ogv2-kitchen-compact", x: 18, y: 11 },
        { id: "mci-fridge", x: 21, y: 11 },
        { id: "home-dining-set", x: 19, y: 14 },

        // 남향 베란다 & 402호 현관 (실제 남쪽·서쪽·동쪽 외벽 유리창!)
        { id: "mci-window-side-w", x: 0, y: 4 },
        { id: "mci-window-side-w", x: 0, y: 13 },
        { id: "mci-window-side-e", x: 23, y: 13 },
        { id: "mci-door-glass", x: 4, y: 16 },
        { id: "mci-window-south", x: 3, y: 21 },
        { id: "mci-window-south", x: 8, y: 21 },
        { id: "mci-window-south", x: 12, y: 21 },
        { id: "home-washing-machine", x: 14, y: 19 },
        { id: "mci-door-glass", x: 18, y: 16 },
        { id: "home-shoe-cabinet", x: 21, y: 19 },
      ],
    },
    "cc0-bgm-rtp-bks-001",
  );
  stampCityKit2L(ts, project.maps[FH_APT_MAP.dohyunHome]!, "mo2k-c20-balcony-bistro-2", 8, 19);

  // ── 7. 201동 1층 공동현관 · 엘리베이터 홀 (`fh_apt_201`, 16×12) ────────────
  const apt201LobbyMeta = buildCustomKoreanInterior(
    project,
    FH_APT_MAP.apt201,
    "한빛아파트 201동 1층 공동현관 · 엘리베이터 홀",
    {
      plan: [
        "################",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#..............#",
        "#######..#######",
      ],
      floor: "mci-stone-lobby",
      wall: "mci-wall-lobby",
      objects: [
        { id: "mci-notice-board", x: 2, y: 1 },
        { id: "elev-floor-led", x: 6, y: 1 },
        { id: "elev-hall-lantern", x: 9, y: 1 },
        { id: "mci-wall-clock", x: 10, y: 1 },
        { id: "mci-window-side-w", x: 0, y: 5 },
        { id: "mci-window-side-e", x: 15, y: 5 },
        { id: "mci-window-south", x: 3, y: 11 },
        { id: "mci-window-south", x: 11, y: 11 },
        { id: "mci-mailboxes", x: 3, y: 3 },
        { id: "mci-elevator", x: 7, y: 3 },
        { id: "stairs-up-wall-stone", x: 11, y: 3 },
        { id: "home-monstera", x: 1, y: 9 },
        { id: "home-monstera", x: 14, y: 9 },
      ],
    },
    "cc0-bgm-rtp-qui-001",
  );

  // ── 8. 201동 504호 · 한유나네 집 (`fh_yuna_home`, 24×22 강변 전망 브랜드 세대!) ──
  const yunaHomeMeta = buildCustomKoreanInterior(
    project,
    FH_APT_MAP.yunaHome,
    "한빛아파트 201동 504호 (한유나네 집)",
    {
      plan: [
        "########################",
        "#............#.........#",
        "#............#.........#",
        "#............#.........#",
        "#............#.........#",
        "#............#.........#",
        "#............#.........#",
        "#............#.........#",
        "#####..##########.######",
        "#......................#",
        "#......................#",
        "#......................#",
        "#......................#",
        "#......................#",
        "#......................#",
        "#......................#",
        "####..############..####",
        "#..............#.......#",
        "#..............#.......#",
        "#..............#.......#",
        "#..............#.......#",
        "###################..###",
      ],
      floor: "mci-wood-oak",
      wall: "mci-wall-home",
      zones: [
        { x0: 14, y0: 1, x1: 22, y1: 7, floor: "mci-tile-small", wall: "mci-wall-tile" },
        { x0: 1, y0: 17, x1: 15, y1: 20, floor: "mci-tile-small", wall: "mci-wall-lobby" },
        { x0: 16, y0: 17, x1: 22, y1: 21, floor: "mci-stone-lobby", wall: "mci-wall-lobby" },
      ],
      objects: [
        // 한유나의 방 (x=1..12, y=1..7)
        { id: "mci-window-day-park", x: 3, y: 1 },
        { id: "mci-art-frame", x: 10, y: 1 },
        { id: "mc-ogv2-wardrobe-mirror", x: 1, y: 3 },
        { id: "book-shelf", x: 5, y: 3 },
        { id: "mc-ogv2-desk-home", x: 8, y: 3 },
        { id: "mci-chair-office-n", x: 8, y: 4 },
        { id: "mc-ogv2-bed-single", x: 1, y: 5 },
        { id: "mci-bedroom-bench", x: 10, y: 6 },
        { id: "mci-door-wood", x: 5, y: 8 },

        // 욕실 (x=14..22, y=1..7)
        { id: "mci-window-blind", x: 17, y: 1 },
        { id: "home-vanity-sink", x: 14, y: 3 },
        { id: "mci-toilet", x: 18, y: 3 },
        { id: "home-ofuro", x: 20, y: 5 },
        { id: "mci-door-toilet", x: 17, y: 8 },

        // 거실 & 다이닝 주방 (x=1..22, y=9..15)
        { id: "home-wall-ac", x: 7, y: 9 },
        { id: "mc-ogv2-tv-console", x: 10, y: 11 },
        { id: "mci-coffee-table", x: 10, y: 13 },
        { id: "mci-sofa-n", x: 10, y: 15 },
        { id: "home-monstera", x: 2, y: 14 },
        { id: "home-sink-counter", x: 14, y: 11 },
        { id: "mci-kitchen", x: 18, y: 11 },
        { id: "mci-fridge", x: 21, y: 11 },
        { id: "home-dining-set", x: 19, y: 14 },

        // 강변 불꽃공원 전망 베란다 & 504호 현관 (실제 남쪽·서쪽·동쪽 외벽 유리창!)
        { id: "mci-window-side-w", x: 0, y: 4 },
        { id: "mci-window-side-w", x: 0, y: 13 },
        { id: "mci-window-side-e", x: 23, y: 13 },
        { id: "mci-door-glass", x: 4, y: 16 },
        { id: "mci-window-south", x: 3, y: 21 },
        { id: "mci-window-south", x: 8, y: 21 },
        { id: "mci-window-south", x: 12, y: 21 },
        { id: "home-washing-machine", x: 14, y: 19 },
        { id: "mci-door-glass", x: 18, y: 16 },
        { id: "home-shoe-cabinet", x: 21, y: 19 },
      ],
    },
    "cc0-bgm-rtp-qui-001",
  );
  stampCityKit2L(ts, project.maps[FH_APT_MAP.yunaHome]!, "mo2k-c20-balcony-plant-sh", 1, 18);
  stampCityKit2L(ts, project.maps[FH_APT_MAP.yunaHome]!, "mo2k-c20-balcony-bistro-2", 8, 19);

  // ── 9. 『한빛 그린빌 아파트 단지』 야외 단지 맵 (`fh_apt_complex`, 42×34) ──
  const W = 42;
  const H = 34;
  const complexMap = createBlankCityMap(
    project,
    FH_APT_MAP.aptComplex,
    "한빛 그린빌 아파트 단지",
    W,
    H,
    sidewalkTile,
    "cc0-bgm-rtp-qui-001",
  );

  // (1) 단지 조경 바닥: 외곽 녹지 화단 + 단지 내부 화강석 보행광장 + 단지 순환 차로 & 지상 주차장 + 중앙 어린이 놀이터 고무매트!
  for (let y = 0; y < H; y += 1) {
    for (let x = 0; x < W; x += 1) {
      const idx = y * W + x;
      const isSouthGate = x >= 15 && x <= 26 && y >= 28;
      const isOuterLawn = !isSouthGate && (x <= 1 || x >= W - 2 || y === 0 || y >= H - 2);
      if (isOuterLawn) {
        complexMap.lowerTiles[idx] = lawnTile(pal, x, y);
      } else {
        complexMap.lowerTiles[idx] = sidewalkTile;
      }
    }
  }
  // 동 앞 포켓 산책 광장 체크무늬 벽돌 포장 (`101동` · `102동` · `201동` · `관리사무소` 전면)
  for (let y = 12; y <= 14; y += 1) {
    for (let x = 2; x <= 31; x += 1) {
      complexMap.lowerTiles[y * W + x] = (x + y) % 2 === 0 ? brickA : brickB;
    }
  }
  for (let y = 18; y <= 19; y += 1) {
    for (let x = 32; x <= 40; x += 1) {
      complexMap.lowerTiles[y * W + x] = (x + y) % 2 === 0 ? brickA : brickB;
    }
  }
  // 단지 정문 차량 진입로 (`x=19..22, y=25..33`) + 남동쪽 지상 주차장 아스팔트 (`x=30..39, y=24..31`)
  for (let y = 25; y < H; y += 1) {
    for (let x = 19; x <= 22; x += 1) {
      complexMap.lowerTiles[y * W + x] = roadTile;
    }
  }
  for (let y = 24; y <= 31; y += 1) {
    for (let x = 23; x <= 39; x += 1) {
      if (y >= 25 && y <= 27 && x <= 29) {
        complexMap.lowerTiles[y * W + x] = roadTile;
      } else if (x >= 31) {
        complexMap.lowerTiles[y * W + x] = roadTile;
      }
    }
  }
  // 단지 중앙 어린이 놀이터 청록 충격흡수 고무매트 (`x=15..28, y=16..23`, 14×8 짝수 격자)
  for (let py = 16; py <= 22; py += 2) {
    for (let px = 15; px <= 27; px += 2) {
      stampCityKit2L(ts, complexMap, "mc-prop-kr-play-floor", px, py);
    }
  }
  // 서쪽 화단 잔디 포켓 (`101동` 앞 조경 녹지)
  for (let y = 16; y <= 20; y += 1) {
    for (let x = 2; x <= 4; x += 1) {
      complexMap.lowerTiles[y * W + x] = lawnTile(pal, x, y);
    }
  }

  // (2) 4개 단지 건물 스탬프 — **단지에 서 있는 모든 건물(101동 · 102동 · 201동 · 관리사무소) 100% 진입 가능!**
  const dong101 = stampComplexBuilding(ts, complexMap, "mc-bgen-g2000-m014-jugong-corridor-101", 2, 1, brickA);
  const dong102 = stampComplexBuilding(ts, complexMap, "mc-bgen-g2000-m014-staircase-slab-102", 17, 0, brickA);
  const dong201 = stampComplexBuilding(ts, complexMap, "mc-bgen-g2000-m014-tower-type-201", 32, 3, brickA);
  const mgmtBldg = stampComplexBuilding(ts, complexMap, "mc-bgen-g2000-m014-management-office", 5, 22, sidewalkTile);

  // (3) 한국 아파트 단지 시그니처 야외 시설물 배치!
  //   - 단지 정문 경비초소 부스 + 노란 자동 차량 차단기 바 (보행자 통로 x=15..18, 23..26 은 완전히 개방!)
  stampCityKit2L(ts, complexMap, "mo2k-c11-guard-booth-sm", 13, 27);
  stampCityKit2L(ts, complexMap, "mo2k-c11-parking-boom-gate", 19, 29);
  //   - 중앙 어린이 놀이터 (조합놀이대 미끄럼틀 · 2인용 그네 · 시소 · 놀이터 안전수칙 안내판 · 부모님 휴식 벤치)
  stampCityKit2L(ts, complexMap, "mo2k-c14-play-slide-tower", 16, 16);
  stampCityKit2L(ts, complexMap, "mo2k-c14-play-swing-2seat", 23, 16);
  stampCityKit2L(ts, complexMap, "mo2k-c14-play-seesaw-2p", 17, 21);
  stampCityKit2L(ts, complexMap, "mo2k-c14-play-rules-sign", 25, 21);
  stampCityKit2L(ts, complexMap, "mo2k-c14-park-bench-wood", 15, 14);
  stampCityKit2L(ts, complexMap, "mo2k-c14-park-bench-wood", 25, 14);
  //   - 단지 분리수거장 (`201동` 앞: 초록 폴리카보네이트 지붕 분리수거대 + 4색 재활용 마대 거치대)
  stampCityKit2L(ts, complexMap, "mc-prop-kr-recycle-shed", 31, 20);
  stampCityKit2L(ts, complexMap, "mo2k-c13-apt-recycle-row", 35, 20);
  //   - `101동` 앞 택배 배송 탑차 + 공공자전거 거치대 + 지상 주차장 승용차 2대
  stampCityKit2L(ts, complexMap, "mc-prop-kr-parcel-truck-l", 7, 16);
  stampCityKit2L(ts, complexMap, "mc-prop-kr-bike-share", 5, 19);
  stampCityKit2L(ts, complexMap, "mc-veh-sedan-a-white", 33, 24);
  stampCityKit2L(ts, complexMap, "mc-veh-sedan-b-navy-l", 33, 28);
  //   - 가을 황금 은행나무 조경수 & 태양광 보행등 & 화단 플라워박스
  stampCityKit2L(ts, complexMap, "mo2k-c20-tree-ginkgo-aut", 2, 16);
  stampCityKit2L(ts, complexMap, "mc-ul-tree-ginkgo-golden", 15, 8);
  stampCityKit2L(ts, complexMap, "mc-ul-tree-ginkgo-golden", 29, 13);
  stampCityKit2L(ts, complexMap, "mc-ul-tree-ginkgo-golden", 2, 26);
  stampCityKit2L(ts, complexMap, "mc-ul-tree-ginkgo-golden", 27, 28);
  stampCityKit2L(ts, complexMap, "mo2k-c14-park-flower-box", 15, 24);
  stampCityKit2L(ts, complexMap, "mo2k-c13-solar-park-lamp", 14, 15);
  stampCityKit2L(ts, complexMap, "mo2k-c13-solar-park-lamp", 29, 18);

  // ── 10. 모든 최신 맵 참조를 다시 꺼내 건물 ↔ 로비 ↔ 엘리베이터 ↔ 세대 현관 양방향 연결! ──
  const latestComplex = project.maps[FH_APT_MAP.aptComplex]!;
  const latestGuard = project.maps[FH_APT_MAP.guardhouse]!;
  const latestApt101 = project.maps[FH_APT_MAP.apartment]!;
  const latestSiwoo = project.maps[FH_APT_MAP.siwooHome]!;
  const latestMinjae = project.maps[FH_APT_MAP.minjaeHome]!;
  const latestApt102 = project.maps[FH_APT_MAP.apt102]!;
  const latestDohyun = project.maps[FH_APT_MAP.dohyunHome]!;
  const latestApt201 = project.maps[FH_APT_MAP.apt201]!;
  const latestYuna = project.maps[FH_APT_MAP.yunaHome]!;

  // (A) 단지 야외 4개 건물 ↔ 각 1층 로비/관리사무소 연결
  linkComplexBuildingToInterior(
    latestComplex,
    latestApt101,
    apt101LobbyMeta,
    "apt101",
    "한빛아파트 101동 공동현관 들어가기",
    "한빛 아파트 단지로 나가기",
    dong101,
  );
  linkComplexBuildingToInterior(
    latestComplex,
    latestApt102,
    apt102LobbyMeta,
    "apt102",
    "한빛아파트 102동 공동현관 들어가기",
    "한빛 아파트 단지로 나가기",
    dong102,
  );
  linkComplexBuildingToInterior(
    latestComplex,
    latestApt201,
    apt201LobbyMeta,
    "apt201",
    "한빛아파트 201동 공동현관 들어가기",
    "한빛 아파트 단지로 나가기",
    dong201,
  );
  linkComplexBuildingToInterior(
    latestComplex,
    latestGuard,
    guardhouseMeta,
    "guard",
    "한빛아파트 관리사무소 들어가기",
    "한빛 아파트 단지로 나가기",
    mgmtBldg,
  );

  // (B) 101동 1층 엘리베이터(1·2호기) & 비상계단 ↔ 3층 301호(한시우네 집) 왕복 연결!
  const apt101ElevTriggers: AptGridPoint[] = [
    { x: 9, y: 3 },
    { x: 10, y: 3 },
    { x: 12, y: 3 },
    { x: 13, y: 3 },
  ];
  apt101ElevTriggers.forEach((pt, idx) => {
    latestApt101.events.push(
      makeAptTransferEvent(
        idx === 0 ? "fh_tr_apt_to_siwoo" : `fh_tr_apt_to_siwoo_e${idx + 1}`,
        "엘리베이터 타고 3층 301호(우리 집)로 올라가기",
        pt,
        FH_APT_MAP.siwooHome,
        siwooHomeMeta.entry,
        "up",
        "playerTouch",
        idx === 0 || idx === 2,
        "below",
        "easyrpg-sound-chime2",
      ),
    );
  });
  for (const sx of [17, 18, 19]) {
    latestApt101.events.push(
      makeAptTransferEvent(
        `fh_tr_apt_stair_siwoo_${sx}`,
        "비상계단으로 3층 301호 올라가기",
        { x: sx, y: 3 },
        FH_APT_MAP.siwooHome,
        siwooHomeMeta.entry,
        "up",
        "playerTouch",
        false,
      ),
    );
  }
  const apt101ElevLanding: AptGridPoint = { x: 10, y: 4 };
  siwooHomeMeta.exitCells.forEach((ex, idx) => {
    const suffix = idx === 0 ? "" : `_${idx + 1}`;
    latestSiwoo.events.push(
      makeAptTransferEvent(
        `fh_tr_siwoo_to_apt${suffix}`,
        "엘리베이터 타고 101동 1층 로비로 내려가기",
        ex,
        FH_APT_MAP.apartment,
        apt101ElevLanding,
        "down",
        "playerTouch",
        false,
        "below",
        "easyrpg-sound-chime2",
      ),
    );
  });

  // (C) 101동 1층 우측(동쪽 외벽) 102호 방화 옆문(`x=21, y=12`) ↔ `101동 102호 강민재네 집` 서쪽 현관문(`x=0, y=13`) 동↔서 직결!
  latestApt101.events.push(
    makeAptTransferEvent(
      "fh_tr_apt101_to_minjae_17",
      "102호 강민재네 집 들어가기",
      { x: 21, y: 12 },
      FH_APT_MAP.minjaeHome,
      minjaeHomeMeta.entry,
      "right",
      "playerTouch",
      false,
    ),
  );
  minjaeHomeMeta.exitCells.forEach((ex, idx) => {
    const suffix = idx === 0 ? "" : `_${idx + 1}`;
    latestMinjae.events.push(
      makeAptTransferEvent(
        `fh_tr_minjae_to_apt101${suffix}`,
        "101동 1층 홀로 나가기",
        ex,
        FH_APT_MAP.apartment,
        { x: 20, y: 12 },
        "left",
        "playerTouch",
      ),
    );
  });

  // (D) 102동 1층 엘리베이터·계단 ↔ 4층 402호(서도현네 집) 왕복 연결!
  for (const pt of [
    { x: 7, y: 3, elev: true },
    { x: 8, y: 3, elev: true },
    { x: 11, y: 3, elev: false },
    { x: 12, y: 3, elev: false },
  ]) {
    latestApt102.events.push(
      makeAptTransferEvent(
        `fh_tr_apt102_to_dohyun_${pt.x}`,
        "4층 402호(서도현네 집)로 올라가기",
        { x: pt.x, y: pt.y },
        FH_APT_MAP.dohyunHome,
        dohyunHomeMeta.entry,
        "up",
        "playerTouch",
        pt.x === 7,
        "below",
        pt.elev ? "easyrpg-sound-chime2" : "easyrpg-sound-move",
      ),
    );
  }
  dohyunHomeMeta.exitCells.forEach((ex, idx) => {
    const suffix = idx === 0 ? "" : `_${idx + 1}`;
    latestDohyun.events.push(
      makeAptTransferEvent(
        `fh_tr_dohyun_to_apt102${suffix}`,
        "102동 1층 로비로 내려가기",
        ex,
        FH_APT_MAP.apt102,
        { x: 7, y: 4 },
        "down",
        "playerTouch",
        false,
        "below",
        "easyrpg-sound-chime2",
      ),
    );
  });

  // (E) 201동 1층 엘리베이터·계단 ↔ 5층 504호(한유나네 집) 왕복 연결!
  for (const pt of [
    { x: 7, y: 3, elev: true },
    { x: 8, y: 3, elev: true },
    { x: 11, y: 3, elev: false },
    { x: 12, y: 3, elev: false },
  ]) {
    latestApt201.events.push(
      makeAptTransferEvent(
        `fh_tr_apt201_to_yuna_${pt.x}`,
        "5층 504호(한유나네 집)로 올라가기",
        { x: pt.x, y: pt.y },
        FH_APT_MAP.yunaHome,
        yunaHomeMeta.entry,
        "up",
        "playerTouch",
        pt.x === 7,
        "below",
        pt.elev ? "easyrpg-sound-chime2" : "easyrpg-sound-move",
      ),
    );
  }
  yunaHomeMeta.exitCells.forEach((ex, idx) => {
    const suffix = idx === 0 ? "" : `_${idx + 1}`;
    latestYuna.events.push(
      makeAptTransferEvent(
        `fh_tr_yuna_to_apt201${suffix}`,
        "201동 1층 로비로 내려가기",
        ex,
        FH_APT_MAP.apt201,
        { x: 7, y: 4 },
        "down",
        "playerTouch",
        false,
        "below",
        "easyrpg-sound-chime2",
      ),
    );
  });

  // 단지 정문 남쪽 출구 띠 (`y = 33`, 보행자 통로 `x = 15..18` 및 `x = 23..26` + 차로 `x = 19..22`)
  const complexSouthStrip: AptGridPoint[] = [];
  for (let x = 15; x <= 26; x += 1) {
    if (isPassable(project, latestComplex, x, H - 1)) {
      complexSouthStrip.push({ x, y: H - 1 });
    }
  }
  const complexEntryFromDowntown: AptGridPoint = { x: 17, y: H - 3 };

  return {
    complexEntryFromDowntown,
    complexSouthStrip,
    apartmentEntry: apt101LobbyMeta.entry,
    apartmentExit: apt101LobbyMeta.exit,
    siwooHomeEntry: siwooHomeMeta.entry,
    siwooHomeExit: siwooHomeMeta.exit,
    siwooBedroomWake: { x: 20, y: 6 },
  };
}
