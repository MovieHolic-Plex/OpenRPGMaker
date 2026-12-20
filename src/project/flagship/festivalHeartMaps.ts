/**
 * 대표 데모 #3 『D-7: 축제의 밤에 고백할게!』 (`festival-heart`) 16개 현대 캠퍼스·동네·주거 맵 구성기.
 *
 * 비권장/폐기 칩셋을 전혀 쓰지 않고 현행 정식 번들 2종(`modern_campus` + `modern_city`)으로만
 * 16개 맵을 조립하며, **야외에 보이는 모든 건물(100%)과 실내 모든 호실(100%)에 직접 걸어 들어갈 수 있도록**
 * 모든 시작점·문 이동·계단·NPC 앵커를 `isPassable` + BFS 도달성으로 검증한다.
 *
 *  - 학교 권역 (5맵):
 *    1. `fh_campus_plaza` — 한빛고 정문 & 황금 은행나무 가로수길 교정 광장 (본관·별관·실내체육관 3동 100% 진입)
 *    2. `fh_classroom`    — 한빛고 본관 (복도 · 2학년 3반 교실 · 학생회실 · 동쪽 옥상 계단)
 *    3. `fh_clubroom`     — 한빛고 별관 (복도 · 축제 기획부실 · 화장실 · 급식실·매점)
 *    4. `fh_rooftop`      — 한빛고 옥상 (서도현 기타 리듬 · 한유나 노을 데이트 · 파노라마 전망)
 *    5. `fh_gym`          — 한빛고 실내체육관 (로비 · 농구 코트·본부석 · 남·여 라커룸 · 무대기구 창고)
 *  - 동네·주거·상점가 권역 (11맵):
 *    6. `fh_downtown`     — 한빛역 앞 번화가 & 아파트 거리 (7채 전 건물 + 지하철 1번 출구 100% 진입!)
 *    7. `fh_apartment`    — 한빛 아파트 101동 (1층 우편함·무인택배함 복도 · 101호 사랑방 · 102호 강민재네 집 · 3층 계단)
 *    8. `fh_siwoo_home`   — 한빛 아파트 301호 · 한시우네 집 (현관 · 거실 · 주방 · 한시우의 방 · 안방 · 욕실 · 복도홀 7실 개방)
 *    9. `fh_cafe`         — 카페 '커피공방' (창가 부스 · 라떼아트 알바 · 음료)
 *   10. `fh_konbini`      — 24시 편의점 '우리마트' (매장 · 후방 물류 창고 · 채소라 야간 알바)
 *   11. `fh_arcade`       — 한빛 아케이드 · 코노 (아케이드 홀 · 인형뽑기 존 · 코인노래방 · 악보·북코너 · 만화카페)
 *   12. `fh_pharmacy`     — 한빛 약국 (매장 · 조제·상담실 · 구급 비품실)
 *   13. `fh_stationery`   — 한빛 문구 · 화방 (미술·문구 홀 · 선물 포장 코너 · 화구 보관실)
 *   14. `fh_bunsik`       — 학교앞 '한빛분식' (떡볶이·어묵 홀 · 식당 홀 · 김밥 오픈 주방)
 *   15. `fh_station`      — 한빛역 지하철 (중앙 대합실 · 역내 매점 · 역무실 · 스크린도어 승강장)
 *   16. `fh_riverpark`    — 한빛 강변 불꽃공원 (changeTile 야시장 부스/등불 · 비단잉어 연못 · D-DAY 엔딩 본무대)
 */
import "@/editor/tools/toolRegistry";
import { runTool } from "@/editor/tools/toolRunner";
import { isPassable } from "@/project/collision";
import { campusPaletteFromTileset, composeCampus } from "@/project/campusComposer";
import { createModernCampusTileset, MODERN_CAMPUS_ID } from "@/project/defaults/modernCampus";
import { createModernCityTileset, MODERN_CITY_ID } from "@/project/defaults/modernCity";
import { lawnTile } from "@/project/modernCityBoard";
import { modernCityPaletteFromTileset } from "@/project/modernCityStreetComposer";
import { paintRiversidePromenade } from "@/project/startRoutePaint";
import type { Command, Dir, EventPageMovement, GameEvent, GameMap, Project, TilesetDef, Trigger } from "@/project/types";
import { buildKoreanApartmentComplexAndUnits } from "./festivalHeartApartment";

export const FH_MAP = {
  campusPlaza: "fh_campus_plaza",
  clubroom: "fh_clubroom",
  classroom: "fh_classroom",
  rooftop: "fh_rooftop",
  gym: "fh_gym",
  downtown: "fh_downtown",
  aptComplex: "fh_apt_complex",
  guardhouse: "fh_guardhouse",
  apartment: "fh_apartment",
  siwooHome: "fh_siwoo_home",
  minjaeHome: "fh_minjae_home",
  apt102: "fh_apt_102",
  dohyunHome: "fh_dohyun_home",
  apt201: "fh_apt_201",
  yunaHome: "fh_yuna_home",
  cafe: "fh_cafe",
  konbini: "fh_konbini",
  arcade: "fh_arcade",
  pharmacy: "fh_pharmacy",
  stationery: "fh_stationery",
  bunsik: "fh_bunsik",
  station: "fh_station",
  riverpark: "fh_riverpark",
} as const;

export type FestivalHeartMapId = (typeof FH_MAP)[keyof typeof FH_MAP];

export interface GridPoint {
  readonly x: number;
  readonly y: number;
}

export interface TileChangeSpec {
  readonly mapId: FestivalHeartMapId;
  readonly layer: "lower" | "upper" | "lower2" | "upper2";
  readonly x: number;
  readonly y: number;
  readonly tile: number;
}

export interface FestivalHeartMapSpots {
  readonly classroomStart: GridPoint;
  readonly classroomExit: GridPoint;
  readonly classroomDesk: GridPoint;
  readonly classroomMinjae: GridPoint;
  readonly classroomYunaEntry: GridPoint;
  readonly mainHallStairsUp: GridPoint;
  readonly mainHallStairsLanding: GridPoint;

  readonly clubroomEntry: GridPoint;
  readonly clubroomMeetingEntry: GridPoint;
  readonly clubroomExit: GridPoint;
  readonly clubroomWhiteboard: GridPoint;
  readonly clubroomYuna: GridPoint;
  readonly clubroomDohyun: GridPoint;
  readonly clubroomSora: GridPoint;
  readonly clubroomMinjae: GridPoint;
  readonly clubroomPosterChanges: readonly TileChangeSpec[];

  readonly gymEntry: GridPoint;
  readonly gymExit: GridPoint;

  readonly plazaStart: GridPoint;
  readonly plazaSouthGate: GridPoint;
  readonly plazaNotice: GridPoint;
  readonly plazaYuna: GridPoint;
  readonly plazaDohyun: GridPoint;
  readonly plazaSora: GridPoint;
  readonly plazaMinjae: GridPoint;

  readonly rooftopEntry: GridPoint;
  readonly rooftopExit: GridPoint;
  readonly rooftopGuitarSpot: GridPoint;
  readonly rooftopFenceSpot: GridPoint;
  readonly rooftopDohyun: GridPoint;
  readonly rooftopYuna: GridPoint;

  readonly downtownStart: GridPoint;
  readonly downtownNorthExit: GridPoint;
  readonly downtownRiverExit: GridPoint;
  readonly downtownSora: GridPoint;
  readonly downtownMinjae: GridPoint;
  readonly downtownDohyun: GridPoint;

  readonly apartmentEntry: GridPoint;
  readonly apartmentExit: GridPoint;
  readonly siwooHomeEntry: GridPoint;
  readonly siwooHomeExit: GridPoint;
  readonly siwooBedroomWake: GridPoint;

  readonly cafeEntry: GridPoint;
  readonly cafeExit: GridPoint;
  readonly cafeCounter: GridPoint;
  readonly cafeYuna: GridPoint;
  readonly cafeDohyun: GridPoint;

  readonly konbiniEntry: GridPoint;
  readonly konbiniExit: GridPoint;
  readonly konbiniCounter: GridPoint;
  readonly konbiniSora: GridPoint;

  readonly arcadeEntry: GridPoint;
  readonly pharmacyEntry: GridPoint;
  readonly stationeryEntry: GridPoint;
  readonly bunsikEntry: GridPoint;
  readonly stationEntry: GridPoint;

  readonly riverparkEntry: GridPoint;
  readonly riverparkExit: GridPoint;
  readonly riverparkStage: GridPoint;
  readonly riverparkYuna: GridPoint;
  readonly riverparkDohyun: GridPoint;
  readonly riverparkSora: GridPoint;
  readonly riverparkMinjae: GridPoint;
  readonly riverparkFestivalChanges: readonly TileChangeSpec[];
}

function execMapTool(project: Project, name: string, args: Record<string, unknown>): Record<string, unknown> {
  const ctx = { project, assistantRun: false };
  const res = runTool(ctx, name, args, {
    dryRun: false,
    advisory: false,
    commitLint: false,
    shareUnchangedMaps: true,
  });
  if (!res.ok) {
    throw new Error(`[festival-heart:maps] ${name} failed: ${res.summary} ${JSON.stringify(res.issues ?? [])}`);
  }
  Object.assign(project, ctx.project);
  return ((res as { data?: Record<string, unknown> }).data ?? {}) as Record<string, unknown>;
}

function inside(map: GameMap, x: number, y: number): boolean {
  return x >= 0 && y >= 0 && x < map.width && y < map.height;
}

/** `origin`에서 BFS로 도달 가능한 모든 통행 가능 칸 집합(`y * width + x`)을 구한다. */
export function reachablePassableSet(project: Project, map: GameMap, origin: GridPoint): Set<number> {
  const start = nearestPassable(project, map, origin);
  const visited = new Set<number>([start.y * map.width + start.x]);
  const queue: GridPoint[] = [start];
  while (queue.length > 0) {
    const cur = queue.shift()!;
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const nx = cur.x + dx;
      const ny = cur.y + dy;
      if (!inside(map, nx, ny)) continue;
      const k = ny * map.width + nx;
      if (visited.has(k) || !isPassable(project, map, nx, ny)) continue;
      visited.add(k);
      queue.push({ x: nx, y: ny });
    }
  }
  return visited;
}

/** 목표 좌표와 가장 가까운 통행 가능 칸(선택적으로 `reserved`와 `reachable` 조건 만족)을 찾는다.
 * 기본값으로 `upperTiles >= 0`(가구·사물함·뽑기 기계·나무 오버행 등) 위는 피해 NPC가 기물 속에 파묻히지 않게 한다. */
export function nearestPassable(
  project: Project,
  map: GameMap,
  target: GridPoint,
  options: {
    readonly reserved?: ReadonlySet<string>;
    readonly reachable?: ReadonlySet<number>;
    readonly margin?: number;
    readonly allowUpperOverhang?: boolean;
  } = {},
): GridPoint {
  const margin = options.margin ?? 1;
  const check = (x: number, y: number, requireClearUpper: boolean): boolean => {
    if (x < margin || y < margin || x >= map.width - margin || y >= map.height - margin) return false;
    if (!isPassable(project, map, x, y)) return false;
    if (requireClearUpper && (map.upperTiles[y * map.width + x] ?? -1) >= 0) return false;
    if (options.reserved?.has(`${x},${y}`)) return false;
    if (options.reachable && !options.reachable.has(y * map.width + x)) return false;
    return true;
  };
  const cx = Math.max(margin, Math.min(map.width - 1 - margin, Math.round(target.x)));
  const cy = Math.max(margin, Math.min(map.height - 1 - margin, Math.round(target.y)));
  const passes = options.allowUpperOverhang ? [false] : [true, false];
  for (const requireClearUpper of passes) {
    if (check(cx, cy, requireClearUpper)) return { x: cx, y: cy };
    const maxR = Math.max(map.width, map.height);
    for (let r = 1; r <= maxR; r += 1) {
      for (let dy = -r; dy <= r; dy += 1) {
        for (let dx = -r; dx <= r; dx += 1) {
          if (Math.abs(dx) !== r && Math.abs(dy) !== r) continue;
          if (check(cx + dx, cy + dy, requireClearUpper)) return { x: cx + dx, y: cy + dy };
        }
      }
    }
  }
  for (let y = 0; y < map.height; y += 1) {
    for (let x = 0; x < map.width; x += 1) {
      if (isPassable(project, map, x, y) && !options.reserved?.has(`${x},${y}`)) return { x, y };
    }
  }
  throw new Error(`[festival-heart:maps] 통행 가능 칸을 찾지 못했습니다: ${map.id}`);
}

/**
 * 실제 보이는 막힌 기물(위층 타일 `upperTiles >= 0` & `!isPassable`) 칸 중
 * 인접 상하좌우에 `reachable` 서 있을 칸이 있는 가장 가까운 칸을 찾는다.
 * 허공(빈 바닥)에 기물 조사 이벤트가 떨어지는 사고를 원천 차단한다.
 */
export function nearestBlockedObject(
  project: Project,
  map: GameMap,
  reach: ReadonlySet<number>,
  target: GridPoint,
  options: {
    readonly reserved?: ReadonlySet<string>;
    readonly maxRadius?: number;
  } = {},
): GridPoint {
  const maxR = options.maxRadius ?? 6;
  const hasReachableFront = (x: number, y: number): number => {
    const dirs: readonly [number, number, number][] = [
      [0, 1, 3],
      [-1, 0, 2],
      [1, 0, 2],
      [0, -1, 1],
    ];
    let bestScore = 0;
    for (const [dx, dy, score] of dirs) {
      const nx = x + dx;
      const ny = y + dy;
      if (!inside(map, nx, ny)) continue;
      if (reach.has(ny * map.width + nx) && score > bestScore) bestScore = score;
    }
    return bestScore;
  };
  const isRealBlockedProp = (x: number, y: number): boolean => {
    if (!inside(map, x, y)) return false;
    if (options.reserved?.has(`${x},${y}`)) return false;
    const idx = y * map.width + x;
    if ((map.upperTiles[idx] ?? -1) < 0) return false;
    if (isPassable(project, map, x, y)) return false;
    return hasReachableFront(x, y) > 0;
  };
  const cx = Math.max(0, Math.min(map.width - 1, Math.round(target.x)));
  const cy = Math.max(0, Math.min(map.height - 1, Math.round(target.y)));
  if (isRealBlockedProp(cx, cy)) return { x: cx, y: cy };
  for (let r = 1; r <= maxR; r += 1) {
    let best: { x: number; y: number; dist: number; front: number } | undefined;
    for (let dy = -r; dy <= r; dy += 1) {
      for (let dx = -r; dx <= r; dx += 1) {
        if (Math.abs(dx) !== r && Math.abs(dy) !== r) continue;
        const x = cx + dx;
        const y = cy + dy;
        if (!isRealBlockedProp(x, y)) continue;
        const dist = dx * dx + dy * dy;
        const front = hasReachableFront(x, y);
        if (!best || dist < best.dist || (dist === best.dist && front > best.front)) {
          best = { x, y, dist, front };
        }
      }
    }
    if (best !== undefined) return { x: best.x, y: best.y };
  }
  throw new Error(
    `[festival-heart:maps] 허공 방지 실패: ${map.id} (${target.x},${target.y}) 반경 ${maxR} 안에 도달 가능한 실제 막힌 기물 타일이 없습니다.`,
  );
}

/** 타일셋의 구조 키트(`structureKits`)를 맵 위층(`upperTiles`)에 정확히 스탬프한다. */
function stampStructureKit(ts: TilesetDef, map: GameMap, kitId: string, x0: number, y0: number): void {
  const kit = ts.structureKits?.find((k) => k.id === kitId);
  if (!kit) {
    throw new Error(`[festival-heart:maps] 구조 키트를 찾을 수 없습니다: ${ts.id}/${kitId}`);
  }
  for (let dy = 0; dy < kit.height; dy += 1) {
    const row = kit.rows[dy];
    for (let dx = 0; dx < kit.width; dx += 1) {
      const tx = x0 + dx;
      const ty = y0 + dy;
      if (!inside(map, tx, ty)) continue;
      const lo = row?.tiles?.[dx];
      const up = row?.upperTiles?.[dx];
      if (typeof up === "number" && up >= 0) {
        map.upperTiles[ty * map.width + tx] = up;
        if (typeof lo === "number" && lo >= 0 && row?.upperTiles) {
          map.lowerTiles[ty * map.width + tx] = lo;
        }
      } else if (typeof lo === "number" && lo >= 0) {
        map.upperTiles[ty * map.width + tx] = lo;
      }
    }
  }
}

/**
 * 번화가의 어색한 건물 부지(`서울호텔`, `중앙은행`, 중복 `편의점 2` 등)를 깨끗하게 걷어내고,
 * 실제 한국 동네 건축 키트(`mc-bld-kr-*`)로 1:1 교체한 뒤 문·접근칸 좌표를 반환한다.
 */
function replaceCityBuildingLot(
  ts: TilesetDef,
  map: GameMap,
  clearRect: { readonly x: number; readonly y: number; readonly w: number; readonly h: number },
  accessY: number,
  newKitId: string,
  newX: number,
): { readonly doors: GridPoint[]; readonly access: GridPoint[] } {
  const pal = modernCityPaletteFromTileset(ts);
  const sidewalkTile = pal.group("mc:sidewalk")[0] ?? 7;
  const kit = pal.kit(newKitId);
  if (!kit) {
    throw new Error(`[festival-heart:maps] 한국 도시 건물 키트를 찾을 수 없습니다: ${newKitId}`);
  }
  // 1) 기존 건물·옥상 오버레이 완전 정리 + 뒤뜰은 잔디, 보도 경계 줄은 보도 포석으로 복원
  for (let y = clearRect.y; y < clearRect.y + clearRect.h; y += 1) {
    for (let x = clearRect.x; x < clearRect.x + clearRect.w; x += 1) {
      if (!inside(map, x, y)) continue;
      const idx = y * map.width + x;
      map.upperTiles[idx] = -1;
      if (map.upperOverlayTiles) map.upperOverlayTiles[idx] = -1;
      map.lowerTiles[idx] = y >= accessY - 1 ? sidewalkTile : lawnTile(pal, x, y);
    }
  }
  // 2) 새 한국 동네 건물 키트 남향 스탬프 (문 아랫줄 = accessY - 1, 접근칸 = accessY)
  const newY = accessY - kit.height;
  for (let dy = 0; dy < kit.height; dy += 1) {
    const row = kit.rows[dy];
    for (let dx = 0; dx < kit.width; dx += 1) {
      const tx = newX + dx;
      const ty = newY + dy;
      if (!inside(map, tx, ty)) continue;
      const idx = ty * map.width + tx;
      const lo = row?.tiles?.[dx];
      const up = row?.upperTiles?.[dx];
      if (typeof lo === "number" && lo >= 0) map.lowerTiles[idx] = lo;
      if (typeof up === "number" && up >= 0) map.upperTiles[idx] = up;
    }
  }
  const rawAcc = kit.access?.length ? kit.access : [{ dx: Math.floor(kit.width / 2), dy: kit.height }];
  const uniqAcc = rawAcc.filter((a, i, arr) => arr.findIndex((o) => o.dx === a.dx) === i);
  const access = uniqAcc.map((a) => ({ x: newX + a.dx, y: newY + a.dy }));
  const doors = access.map((a) => ({ x: a.x, y: a.y - 1 }));
  for (const a of access) {
    if (inside(map, a.x, a.y)) {
      map.upperTiles[a.y * map.width + a.x] = -1;
      map.lowerTiles[a.y * map.width + a.x] = sidewalkTile;
    }
  }
  return { doors, access };
}

const FIXED_MOVEMENT: EventPageMovement = { type: "fixed", speed: 3, frequency: 3 };

function makeTransferEvent(
  id: string,
  name: string,
  at: GridPoint,
  toMapId: FestivalHeartMapId,
  to: GridPoint,
  direction: Dir,
  triggerKind: "playerTouch" | "action" = "playerTouch",
  sparkle = false,
  priority: "below" | "same" = "below",
): GameEvent {
  const trigger: Trigger = { kind: triggerKind };
  const cmds: Command[] = [
    { kind: "playAudio", resourceId: "easyrpg-sound-move", loop: false, channel: "se" } as Command,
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
        ...(sparkle ? { nearSparkle: { radius: 4, preset: "sparkle" as const } } : {}),
        commands: cmds,
      },
    ],
  };
}

function createBlankThemedMap(
  project: Project,
  id: FestivalHeartMapId,
  name: string,
  tilesetId: string,
  width: number,
  height: number,
  fillLower: number,
  bgmResourceId: string,
): GameMap {
  const len = width * height;
  const map: GameMap = {
    id,
    name,
    tilesetId,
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

function extractSouthExitCells(project: Project, map: GameMap, data: Record<string, unknown>): GridPoint[] {
  const bottomY = map.height - 1;
  const cells: GridPoint[] = [];
  for (let x = 0; x < map.width; x += 1) {
    if (isPassable(project, map, x, bottomY)) cells.push({ x, y: bottomY });
  }
  if (cells.length > 0) return cells;
  const exits = Array.isArray(data.exits) ? (data.exits as { x?: number; y?: number }[]) : [];
  const first = exits[0];
  if (first && typeof first.x === "number" && typeof first.y === "number" && inside(map, first.x, first.y)) {
    return [{ x: first.x, y: first.y }];
  }
  return [nearestPassable(project, map, { x: Math.floor(map.width / 2), y: map.height - 2 }, { margin: 0 })];
}

function findInteriorEntryFromExit(project: Project, map: GameMap, exit: GridPoint): GridPoint {
  for (const cand of [
    { x: exit.x, y: exit.y - 1 },
    { x: exit.x, y: exit.y - 2 },
    { x: exit.x - 1, y: exit.y - 1 },
    { x: exit.x + 1, y: exit.y - 1 },
  ]) {
    if (inside(map, cand.x, cand.y) && isPassable(project, map, cand.x, cand.y)) return cand;
  }
  return nearestPassable(project, map, { x: exit.x, y: Math.max(1, exit.y - 2) });
}

function buildModernInterior(
  project: Project,
  mapId: FestivalHeartMapId,
  name: string,
  tilesetId: string,
  program: string,
  seed: number,
  bgmResourceId: string,
): { readonly map: GameMap; readonly exitCells: GridPoint[]; readonly exit: GridPoint; readonly entry: GridPoint; readonly reach: Set<number> } {
  createBlankThemedMap(project, mapId, name, tilesetId, 24, 16, tilesetId === MODERN_CAMPUS_ID ? 1 : 17, bgmResourceId);
  const data = execMapTool(project, "build_hand_interior_room", {
    mapId,
    name,
    tileset: tilesetId,
    replace: true,
    layout: { program, seed },
  });
  const map = project.maps[mapId]!;
  map.bgm = { mode: "custom", resourceId: bgmResourceId };
  if (tilesetId === MODERN_CITY_ID) {
    // 아침·낮에도 야경이 고정되던 밤 창문(mc-in-mci-window-city)을 주간 공원 창문으로 통일해 시간대 조명이 자연스럽게 먹도록 한다.
    swapStructureKitTiles(project.tilesets[MODERN_CITY_ID]!, map, "mc-in-mci-window-city", "mc-in-ogv2-mci-window-day-park");
  }
  const exitCells = extractSouthExitCells(project, map, data);
  const exit = exitCells[Math.floor(exitCells.length / 2)]!;
  const entry = findInteriorEntryFromExit(project, map, exit);
  const reach = reachablePassableSet(project, map, entry);
  return { map, exitCells, exit, entry, reach };
}

/**
 * 번화가 건물의 막힌 문 타일(`doors`) ↔ 실내 맵 남쪽 출구(`exitCells`)를 양방향으로 깔끔하게 연결한다.
 * - 거리 쪽: 막힌 문 타일 위에 `playerTouch`(`priority: "same"`, 부딪힘 진입) + `action`(Z키 진입 모두 지원되도록 `doorEntries.ts`가 문 앞 걸음 밀기로 처리!)
 * - 실내 쪽: 남쪽 출구 전 폭(`exitCells`)에 `playerTouch` 나가기 이벤트를 깔아 문 바로 앞 보도(`access`)에 남향으로 안전 착지!
 */
function linkStreetBuildingDoors(
  outerMap: GameMap,
  interiorMap: GameMap,
  outerMapId: FestivalHeartMapId,
  interiorMapId: FestivalHeartMapId,
  idSlug: string,
  enterLabel: string,
  doors: readonly GridPoint[],
  access: readonly GridPoint[],
  interiorEntry: GridPoint,
  interiorExitCells: readonly GridPoint[],
): void {
  const outLanding = access[Math.floor(access.length / 2)]!;
  doors.forEach((door, idx) => {
    const suffix = idx === 0 ? "" : `_${idx + 1}`;
    // 막힌 문 칸 위 playerTouch + priority:"same": doorEntries.ts 가 문 앞 보도에서 위(문 쪽)로 걸어 밀 때 즉시 진입시키고,
    // Z키로 문을 조사할 때도 열리도록 2번째 보조 action 이벤트를 피하지 않고 단일 표준 문 계약으로 통일한다.
    outerMap.events.push(
      makeTransferEvent(`fh_tr_dt_to_${idSlug}${suffix}`, enterLabel, door, interiorMapId, interiorEntry, "up", "playerTouch", false, "same"),
    );
  });
  // `map.doors`에도 문 영역을 명시해 클릭/탭 이동 및 `doorEntriesForMap` 인식을 100% 보장!
  const minX = Math.min(...doors.map((d) => d.x));
  const maxX = Math.max(...doors.map((d) => d.x));
  const doorY = doors[0]!.y;
  outerMap.doors = [
    ...(outerMap.doors ?? []),
    { x: minX, y: doorY, w: maxX - minX + 1, h: 1, style: "slide", hinge: "both", fit: "art", auto: true },
  ];
  interiorExitCells.forEach((ex, idx) => {
    const suffix = idx === 0 ? "" : `_${idx + 1}`;
    interiorMap.events.push(
      makeTransferEvent(`fh_tr_${idSlug}_to_dt${suffix}`, "번화가로 나가기", ex, outerMapId, outLanding, "down", "playerTouch", false, "below"),
    );
  });
}

function collectKitChangeTiles(
  ts: TilesetDef,
  kitId: string,
  mapId: FestivalHeartMapId,
  x0: number,
  y0: number,
): TileChangeSpec[] {
  const kit = ts.structureKits?.find((k) => k.id === kitId);
  if (!kit) return [];
  const out: TileChangeSpec[] = [];
  for (let dy = 0; dy < kit.height; dy += 1) {
    const row = kit.rows[dy];
    for (let dx = 0; dx < kit.width; dx += 1) {
      const tile = row?.upperTiles?.[dx] ?? row?.tiles?.[dx];
      if (typeof tile === "number" && tile >= 0) {
        out.push({ mapId, layer: "upper", x: x0 + dx, y: y0 + dy, tile });
      }
    }
  }
  return out;
}

function swapStructureKitTiles(ts: TilesetDef, map: GameMap, fromKitId: string, toKitId: string): void {
  const fromKit = ts.structureKits?.find((k) => k.id === fromKitId);
  const toKit = ts.structureKits?.find((k) => k.id === toKitId);
  if (!fromKit || !toKit || fromKit.width !== toKit.width || fromKit.height !== toKit.height) return;
  const tileMap = new Map<number, number>();
  for (let dy = 0; dy < fromKit.height; dy += 1) {
    const fr = fromKit.rows[dy];
    const tr = toKit.rows[dy];
    for (let dx = 0; dx < fromKit.width; dx += 1) {
      const fu = fr?.upperTiles?.[dx];
      const tu = tr?.upperTiles?.[dx];
      if (typeof fu === "number" && fu >= 0 && typeof tu === "number" && tu >= 0) tileMap.set(fu, tu);
      const fl = fr?.tiles?.[dx];
      const tl = tr?.tiles?.[dx];
      if (typeof fl === "number" && fl >= 0 && typeof tl === "number" && tl >= 0) tileMap.set(fl, tl);
    }
  }
  if (tileMap.size === 0) return;
  for (const layer of [map.lowerTiles, map.lowerOverlayTiles, map.upperTiles, map.upperOverlayTiles]) {
    if (!layer) continue;
    for (let i = 0; i < layer.length; i += 1) {
      const repl = tileMap.get(layer[i]!);
      if (repl !== undefined) layer[i] = repl;
    }
  }
}

function upgradeStaticCityFountainToAnimated(map: GameMap): void {
  const staticStart = 24232;
  const animStart = 7737;
  const count = 14;
  for (let i = 0; i < map.upperTiles.length; i += 1) {
    const t = map.upperTiles[i]!;
    if (t >= staticStart && t < staticStart + count) {
      map.upperTiles[i] = animStart + (t - staticStart);
    }
  }
}

/**
 * 16개 현대 캠퍼스·동네·주거·상점가 맵 전체를 생성·연결하고 모든 앵커 좌표를 `isPassable` 검증해 반환한다.
 */
export function buildFestivalHeartMaps(project: Project): FestivalHeartMapSpots {
  project.tilesets[MODERN_CAMPUS_ID] = createModernCampusTileset();
  project.tilesets[MODERN_CITY_ID] = createModernCityTileset();

  for (const oldId of Object.keys(project.maps)) {
    delete project.maps[oldId];
  }

  // ── A. 학교 3개 건물 실내 다실 평면 생성 (본관 · 별관 · 실내체육관 100% 개방!) ──
  const classroomBuilt = buildModernInterior(
    project,
    FH_MAP.classroom,
    "한빛고 본관 (복도 · 2학년 3반 · 학생회실)",
    MODERN_CAMPUS_ID,
    "school-class-wing",
    1,
    "cc0-bgm-rtp-qui-001",
  );
  const clubroomBuilt = buildModernInterior(
    project,
    FH_MAP.clubroom,
    "한빛고 별관 (축제 기획부실 · 매점)",
    MODERN_CAMPUS_ID,
    "school-cafeteria-club-wing",
    2,
    "cc0-bgm-rtp-qui-001",
  );
  // 기획부실·급식실 벽면에 실제 햇살 교사 창문(`mc-in-mc-window-class` / `mc-rfp-bay-window`)을 달아 재생성한 부실 CG 7종과 배경을 일치시킨다!
  const campusTs = project.tilesets[MODERN_CAMPUS_ID]!;
  stampStructureKit(campusTs, clubroomBuilt.map, "mc-rfp-bay-window", 4, 1);
  stampStructureKit(campusTs, clubroomBuilt.map, "mc-in-mc-window-class", 18, 1);
  stampStructureKit(campusTs, clubroomBuilt.map, "mc-in-mc-window-class", 23, 1);

  const gymBuilt = buildModernInterior(
    project,
    FH_MAP.gym,
    "한빛고 실내체육관",
    MODERN_CITY_ID,
    "gymnasium",
    1,
    "cc0-bgm-rtp-qui-001",
  );

  // ── B. 한빛고 정문 & 황금 은행나무 가로수길 교정 광장 (3개 건물 100% 진입 연결!) ──
  createBlankThemedMap(project, FH_MAP.campusPlaza, "한빛고 교정 광장", MODERN_CAMPUS_ID, 48, 36, 1, "cc0-bgm-rtp-qui-001");
  const plazaData = execMapTool(project, "compose_campus_grounds", {
    mapId: FH_MAP.campusPlaza,
    style: "school",
    buildings: ["school-12", "school-annex", "gym"],
    seed: 7,
    replace: true,
    entrances: [
      { building: "school-12", interiorMapId: FH_MAP.classroom },
      { building: "school-annex", interiorMapId: FH_MAP.clubroom },
      { building: "gym", interiorMapId: FH_MAP.gym },
    ],
  });
  const plazaMap = project.maps[FH_MAP.campusPlaza]!;
  plazaMap.bgm = { mode: "custom", resourceId: "cc0-bgm-rtp-qui-001" };
  // 3개 교사(서쪽 별관 · 중앙 본관 · 동쪽 실내체육관) 현관문을 모두 `map.doors`에 등록해
  // 문 앞 벽돌길(y=14)을 가로질러 걸을 때 본의 아니게 빨려 들어가지 않고, 문 쪽(위)으로 밀거나 Z키로 자연스럽게 문을 열고 들어가도록 보장!
  plazaMap.doors = [
    { x: 10, y: 13, w: 2, h: 1, style: "swing", hinge: "both", fit: "art", auto: true },
    { x: 22, y: 13, w: 2, h: 1, style: "swing", hinge: "both", fit: "art", auto: true },
    { x: 36, y: 13, w: 2, h: 1, style: "swing", hinge: "both", fit: "art", auto: true },
  ];
  // 1) 가을 불꽃축제 시즌 정합: 봄 벚꽃 → 황금 은행나무
  swapStructureKitTiles(campusTs, plazaMap, "mc-tree-cherry", "mc-tree-ginkgo");
  // 2) 교정 CG 6종(`plaza-ginkgo-walk`, `yuna-plaza-lamps`, `yuna-gift-sandwich` 등)과 1:1 일치하는
  //    정문 메인 돌길(x=11..14) 양옆 **대칭 황금 은행나무 가로수길 + 나무 벤치 + 따뜻한 캠퍼스 가로등** 조성!
  //    (어색하게 야외 벽돌 마당에 놓여 있던 음료 자판기는 별관 실내 매점 복도로 이전!)
  stampStructureKit(campusTs, plazaMap, "mc-tree-ginkgo", 8, 16);
  stampStructureKit(campusTs, plazaMap, "mc-tree-ginkgo", 16, 16);
  stampStructureKit(campusTs, plazaMap, "mc-c-campus-lamp-post", 10, 18);
  stampStructureKit(campusTs, plazaMap, "mc-c-campus-lamp-post", 15, 18);
  stampStructureKit(campusTs, plazaMap, "mc-c-campus-bench", 8, 20);
  stampStructureKit(campusTs, plazaMap, "mc-c-campus-bench", 17, 20);
  stampStructureKit(campusTs, plazaMap, "mc-c-campus-lamp-post", 10, 22);
  stampStructureKit(campusTs, plazaMap, "mc-c-campus-lamp-post", 15, 21);
  stampStructureKit(campusTs, plazaMap, "mc-c-campus-notice-board", 16, 23);
  stampStructureKit(campusTs, plazaMap, "mc-ogv2-welcome-arch-banner", 11, 24);
  stampStructureKit(campusTs, plazaMap, "mc-fountain-anim", 20, 17);
  stampStructureKit(campusTs, plazaMap, "mc-w04-water-eco-lotus-pond", 2, 16);
  stampStructureKit(campusTs, plazaMap, "mc-w04-tree-avenue-ginkgo", 44, 14);

  const plazaRawStart = (plazaData.start as GridPoint | undefined) ?? { x: 24, y: 20 };
  const plazaStart = nearestPassable(project, plazaMap, plazaRawStart);
  const plazaReach = reachablePassableSet(project, plazaMap, plazaStart);

  // ── C. 한빛고 옥상 (본관 복도 동쪽 계단 ↔ 옥상 계단실 문 양방향 연결) ──────
  const rooftopMap = createBlankThemedMap(project, FH_MAP.rooftop, "한빛고 옥상", MODERN_CAMPUS_ID, 28, 20, 1, "cc0-bgm-rtp-lnd-001");
  const rooftopComposed = composeCampus(
    { width: 28, height: 20, style: "rooftop", seed: 3, entrances: ["all"] },
    campusPaletteFromTileset(campusTs),
  );
  rooftopMap.lowerTiles = [...rooftopComposed.lower];
  rooftopMap.upperTiles = [...rooftopComposed.upper];
  const puddleKit = campusTs.structureKits?.find((k) => k.id === "mc-roof-puddle-drain");
  if (puddleKit) {
    const puddleTiles = new Set<number>();
    for (const row of puddleKit.rows) {
      for (const t of row.tiles ?? []) if (typeof t === "number" && t >= 0) puddleTiles.add(t);
      for (const t of row.upperTiles ?? []) if (typeof t === "number" && t >= 0) puddleTiles.add(t);
    }
    const cleanRoofFloor = campusPaletteFromTileset(campusTs).tile("roof-floor");
    for (let i = 0; i < rooftopMap.upperTiles.length; i += 1) {
      if (puddleTiles.has(rooftopMap.upperTiles[i]!)) rooftopMap.upperTiles[i] = -1;
      if (cleanRoofFloor >= 0 && puddleTiles.has(rooftopMap.lowerTiles[i]!)) rooftopMap.lowerTiles[i] = cleanRoofFloor;
    }
  }
  const rooftopStart = nearestPassable(project, rooftopMap, rooftopComposed.start);
  const rooftopReach = reachablePassableSet(project, rooftopMap, rooftopStart);
  const rooftopExit =
    rooftopComposed.buildings[0]?.access?.[0] &&
    isPassable(project, rooftopMap, rooftopComposed.buildings[0].access[0].x, rooftopComposed.buildings[0].access[0].y)
      ? rooftopComposed.buildings[0].access[0]
      : nearestPassable(project, rooftopMap, { x: Math.floor(rooftopMap.width / 2), y: 8 }, { reachable: rooftopReach });
  const rooftopEntry = nearestPassable(
    project,
    rooftopMap,
    { x: rooftopExit.x, y: rooftopExit.y + 1 },
    { reserved: new Set([`${rooftopExit.x},${rooftopExit.y}`]), reachable: rooftopReach },
  );

  // 주의: compose_campus_grounds가 project.maps를 새 참조로 복제하므로 최신 맵 참조를 다시 꺼낸다!
  const latestClassroomMap = project.maps[FH_MAP.classroom]!;
  const latestClubroomMap = project.maps[FH_MAP.clubroom]!;
  const latestGymMap = project.maps[FH_MAP.gym]!;
  const classroomReach = reachablePassableSet(project, latestClassroomMap, classroomBuilt.entry);
  const clubroomReach = reachablePassableSet(project, latestClubroomMap, clubroomBuilt.entry);
  void latestGymMap;

  const mainClassDoor = plazaMap.events.find((e) => e.id.includes("fh_classroom")) ?? plazaMap.events[0];
  const mainHallStairsUp = nearestPassable(
    project,
    latestClassroomMap,
    { x: latestClassroomMap.width - 2, y: latestClassroomMap.height - 4 },
    { reachable: classroomReach },
  );
  const mainHallStairsLeft: GridPoint = { x: mainHallStairsUp.x - 1, y: mainHallStairsUp.y };
  const mainHallStairsLanding = nearestPassable(
    project,
    latestClassroomMap,
    { x: mainHallStairsUp.x, y: mainHallStairsUp.y + 2 },
    {
      reachable: classroomReach,
      reserved: new Set([
        `${mainHallStairsUp.x},${mainHallStairsUp.y}`,
        `${mainHallStairsLeft.x},${mainHallStairsLeft.y}`,
        `${mainHallStairsUp.x},${mainHallStairsUp.y + 1}`,
      ]),
    },
  );
  latestClassroomMap.events.push(
    makeTransferEvent("fh_tr_hall_to_rooftop", "옥상 계단 올라가기", mainHallStairsUp, FH_MAP.rooftop, rooftopEntry, "down", "playerTouch", false),
  );
  if (inside(latestClassroomMap, mainHallStairsLeft.x, mainHallStairsLeft.y) && isPassable(project, latestClassroomMap, mainHallStairsLeft.x, mainHallStairsLeft.y)) {
    latestClassroomMap.events.push(
      makeTransferEvent("fh_tr_hall_to_rooftop_l", "옥상 계단 올라가기", mainHallStairsLeft, FH_MAP.rooftop, rooftopEntry, "down", "playerTouch", false),
    );
  }
  rooftopMap.events.push(
    makeTransferEvent("fh_tr_rooftop_to_hall", "본관 복도로 내려가기", rooftopExit, FH_MAP.classroom, mainHallStairsLanding, "down", "playerTouch", false),
  );

  // 남쪽 교문·횡단보도 출구 좌표
  const plazaGateCells = Array.isArray(plazaData.gate) ? (plazaData.gate as GridPoint[]) : [];
  const plazaGateXs = plazaGateCells
    .filter((g) => inside(plazaMap, g.x, g.y) && isPassable(project, plazaMap, g.x, g.y))
    .map((g) => g.x)
    .sort((a, b) => a - b);
  const plazaCrosswalkY = plazaMap.height - 1;
  const plazaSouthStrip: GridPoint[] = (plazaGateXs.length ? plazaGateXs : [11, 12, 13, 14])
    .filter((x) => inside(plazaMap, x, plazaCrosswalkY) && isPassable(project, plazaMap, x, plazaCrosswalkY))
    .map((x) => ({ x, y: plazaCrosswalkY }));
  const plazaSouthGate =
    plazaSouthStrip[Math.floor(plazaSouthStrip.length / 2)] ??
    nearestPassable(project, plazaMap, { x: Math.floor(plazaMap.width / 2), y: plazaMap.height - 1 }, { reachable: plazaReach, margin: 0 });

  // ── D. 동네·주거·상점가 실내 9맵 전체 생성 (전 건물·전 호실 100% 개방!) ─────
  const cafeBuilt = buildModernInterior(project, FH_MAP.cafe, "카페 '커피공방'", MODERN_CITY_ID, "cafe", 5, "cc0-bgm-rtp-bks-001");
  const konbiniBuilt = buildModernInterior(project, FH_MAP.konbini, "24시 편의점 '우리마트'", MODERN_CITY_ID, "konbini", 6, "cc0-bgm-rtp-twn-001");
  // 우리마트 계산대 모서리 파고들기 차단
  konbiniBuilt.map.lowerTiles[10 * konbiniBuilt.map.width + 12] = 457;
  konbiniBuilt.map.lowerTiles[9 * konbiniBuilt.map.width + 14] = 457;

  const arcadeBuilt = buildModernInterior(
    project,
    FH_MAP.arcade,
    "한빛 아케이드 · 코인노래방",
    MODERN_CITY_ID,
    "game-center",
    1,
    "cc0-bgm-rtp-twn-001",
  );
  const pharmacyBuilt = buildModernInterior(
    project,
    FH_MAP.pharmacy,
    "한빛 약국",
    MODERN_CITY_ID,
    "pharmacy",
    1,
    "cc0-bgm-rtp-bks-001",
  );
  const stationeryBuilt = buildModernInterior(
    project,
    FH_MAP.stationery,
    "한빛 문구 · 화방",
    MODERN_CITY_ID,
    "stationery-shop",
    1,
    "cc0-bgm-rtp-bks-001",
  );
  const bunsikBuilt = buildModernInterior(
    project,
    FH_MAP.bunsik,
    "학교앞 '한빛분식'",
    MODERN_CITY_ID,
    "korean-bunsik",
    1,
    "cc0-bgm-rtp-twn-001",
  );
  const stationBuilt = buildModernInterior(
    project,
    FH_MAP.station,
    "한빛역 지하철 대합실 · 승강장",
    MODERN_CITY_ID,
    "subway-station",
    1,
    "cc0-bgm-rtp-twn-001",
  );

  // ── E. 한빛역 앞 번화가 (6채 상가 전 건물 + 지하철 입구 + 북동쪽 『한빛 그린빌 아파트 단지』 진입 대로 100% 개방!) ──
  createBlankThemedMap(project, FH_MAP.downtown, "한빛역 앞 번화가", MODERN_CITY_ID, 48, 36, 17, "cc0-bgm-rtp-twn-001");
  const downtownData = execMapTool(project, "compose_modern_city_street", {
    mapId: FH_MAP.downtown,
    seed: 11,
    shops: ["카페", "편의점"],
    korean: true,
    traffic: false,
    replace: true,
  });
  // 정통 한국 아파트 단지(`fh_apt_complex`) + 관리사무소 + 3개 동 엘리베이터 로비 + 4개 세대(301·102·402·504호) 생성!
  const krApt = buildKoreanApartmentComplexAndUnits(project);
  const downtownMap = project.maps[FH_MAP.downtown]!;
  // 주의: compose_modern_city_street가 project.maps를 새 참조로 복제하므로 모든 실내 맵은 최신 참조를 꺼내 출구·계단을 연결한다!
  const latestCafeMap = project.maps[FH_MAP.cafe]!;
  const latestKonbiniMap = project.maps[FH_MAP.konbini]!;
  const latestArcadeMap = project.maps[FH_MAP.arcade]!;
  const latestPharmacyMap = project.maps[FH_MAP.pharmacy]!;
  const latestStationeryMap = project.maps[FH_MAP.stationery]!;
  const latestBunsikMap = project.maps[FH_MAP.bunsik]!;
  const latestStationMap = project.maps[FH_MAP.station]!;

  downtownMap.bgm = { mode: "custom", resourceId: "cc0-bgm-rtp-twn-001" };
  const cityTsDowntown = project.tilesets[MODERN_CITY_ID]!;
  const cityPalDowntown = modernCityPaletteFromTileset(cityTsDowntown);

  // 1) 번화가에 있던 차가운 업무·숙박 빌딩(`서울호텔`·`병원`·`중앙은행`·중복 `편의점 2`)을
  //    고교 생활권 한국 상가 4채(아케이드·약국·문구화방·한빛분식)로 교체하고,
  //    북동쪽(x=40..46, y=0..10)에는 상가 한 칸짜리 가짜 건물이 아닌 **『한빛 그린빌 아파트 단지』 정문으로 이어지는 은행나무 진입 산책로**를 연다!
  const arcadeLot = replaceCityBuildingLot(cityTsDowntown, downtownMap, { x: 10, y: 0, w: 7, h: 11 }, 11, "mc-bld-kr-pcnorae", 11);
  const pharmacyLot = replaceCityBuildingLot(cityTsDowntown, downtownMap, { x: 33, y: 0, w: 7, h: 11 }, 11, "mc-bld-kr-pharmacy", 34);
  // 약국 지붕 뒤쪽(x=33, y=0..3)에 생울타리(tile 24) 경계를 세워 북쪽 학교 차도(x=19..31, y=0)와 아파트 단지 진입로(x=41..44)가 지붕 뒤 잔디로 섞이지 않게 분리하고,
  // 보도 줄(y=11, x=41..44)도 깨끗하게 비워 메인 보도에서 북동쪽 은행나무 단지 진입로로 곧장 걸어 올라가게 한다!
  for (let y = 0; y <= 3; y += 1) {
    downtownMap.lowerTiles[y * downtownMap.width + 33] = 24;
  }
  for (let y = 0; y <= 11; y += 1) {
    for (let x = 40; x <= 46; x += 1) {
      const idx = y * downtownMap.width + x;
      downtownMap.upperTiles[idx] = -1;
      if (downtownMap.upperOverlayTiles) downtownMap.upperOverlayTiles[idx] = -1;
      if (y === 11) {
        downtownMap.lowerTiles[idx] = 7;
      } else if (x >= 41 && x <= 44) {
        downtownMap.lowerTiles[idx] = (x + y) % 2 === 0 ? 20 : 21;
      } else if (x === 40 && y <= 9) {
        downtownMap.lowerTiles[idx] = 24;
      } else {
        downtownMap.lowerTiles[idx] = y >= 10 ? 7 : lawnTile(cityPalDowntown, x, y);
      }
    }
  }
  stampStructureKit(cityTsDowntown, downtownMap, "mc-ul-tree-ginkgo-golden", 45, 2);
  stampStructureKit(cityTsDowntown, downtownMap, "mc-ul-tree-ginkgo-golden", 45, 6);
  const stationeryLot = replaceCityBuildingLot(cityTsDowntown, downtownMap, { x: 33, y: 25, w: 7, h: 9 }, 34, "mc-bld-kr-stationery", 34);
  const bunsikLot = replaceCityBuildingLot(cityTsDowntown, downtownMap, { x: 41, y: 28, w: 7, h: 6 }, 34, "mc-bld-kr-bunsik", 41);

  // 교체한 저층 상가 뒤뜰 잔디에 가을 황금 은행나무를 심어 거리 스카이라인과 `downtown-dusk` CG 분위기를 맞춘다.
  stampStructureKit(cityTsDowntown, downtownMap, "mc-ul-tree-ginkgo-golden", 38, 6);
  stampStructureKit(cityTsDowntown, downtownMap, "mc-ul-tree-ginkgo-golden", 38, 29);

  // 2) 번화가 광장 12프레임 8fps 실시간 애니메이션 분수대 + 바람에 일렁이는 황금 은행나무 통일!
  upgradeStaticCityFountainToAnimated(downtownMap);
  swapStructureKitTiles(cityTsDowntown, downtownMap, "mc-prop-ginkgo-a", "mc-ul-tree-ginkgo-golden");

  // 3) 기물 맥락 정합 배치:
  //    - 4열 캡슐 뽑기 기계(`mo2k-c13-gacha-row-4`)는 아케이드 앞 보도에 깔끔하게 배치(몸통 파고들기 차단).
  //    - 야외 보도에 뜬금없이 서 있던 인형뽑기 크레인(`fh_iprop_claw_machine`)은 『한빛 아케이드』 실내로,
  //      무인 택배 보관함(`fh_iprop_parcel_locker`)은 『한빛 아파트 101동』 1층 공동현관 실내로 이동!
  //    - 초록 공원 잔디 위에 어색한 사각 볏짚단처럼 보이던 `ginkgo-carpet` 패치 2개 제거!
  stampStructureKit(cityTsDowntown, downtownMap, "mo2k-c13-gacha-row-4", 17, 20);
  for (let gx = 17; gx <= 19; gx += 1) {
    downtownMap.lowerTiles[21 * downtownMap.width + gx] = 457;
  }
  for (let px = 16; px <= 19; px += 1) {
    downtownMap.lowerTiles[23 * downtownMap.width + px] = 7;
  }
  stampStructureKit(cityTsDowntown, downtownMap, "mc-ul-street-banner-flag", 20, 1);
  stampStructureKit(cityTsDowntown, downtownMap, "mc-ul-street-banner-flag", 31, 1);
  stampStructureKit(cityTsDowntown, downtownMap, "mc-ul-street-banner-flag", 46, 9);
  stampStructureKit(cityTsDowntown, downtownMap, "mc-ul-street-banner-flag", 46, 21);
  stampStructureKit(cityTsDowntown, downtownMap, "mc-ul-park-pigeon-bench", 5, 24);
  stampStructureKit(cityTsDowntown, downtownMap, "mc-ul-street-led-vending", 20, 8);

  const downtownRawStart = (downtownData.start as GridPoint | undefined) ?? { x: 24, y: 18 };
  const downtownStart = nearestPassable(project, downtownMap, downtownRawStart);
  const downtownReach = reachablePassableSet(project, downtownMap, downtownStart);

  // 4) 번화가 7채 건물 전체 + 한빛역 지하철 1번 출구 100% 왕복 연결 (단 하나의 죽은 건물도 없음!)
  const cafeDoor: GridPoint = { x: 2, y: 10 };
  const cafeDoorAccess: GridPoint = { x: 2, y: 11 };
  const konbiniDoor: GridPoint = { x: 7, y: 10 };
  const konbiniDoorAccess: GridPoint = { x: 7, y: 11 };

  linkStreetBuildingDoors(downtownMap, latestCafeMap, FH_MAP.downtown, FH_MAP.cafe, "cafe", "카페 '커피공방' 들어가기", [cafeDoor], [cafeDoorAccess], cafeBuilt.entry, cafeBuilt.exitCells);
  linkStreetBuildingDoors(downtownMap, latestKonbiniMap, FH_MAP.downtown, FH_MAP.konbini, "konbini", "우리마트 들어가기", [konbiniDoor], [konbiniDoorAccess], konbiniBuilt.entry, konbiniBuilt.exitCells);
  linkStreetBuildingDoors(downtownMap, latestArcadeMap, FH_MAP.downtown, FH_MAP.arcade, "arcade", "한빛 아케이드 들어가기", arcadeLot.doors, arcadeLot.access, arcadeBuilt.entry, arcadeBuilt.exitCells);
  linkStreetBuildingDoors(downtownMap, latestPharmacyMap, FH_MAP.downtown, FH_MAP.pharmacy, "pharmacy", "한빛 약국 들어가기", pharmacyLot.doors, pharmacyLot.access, pharmacyBuilt.entry, pharmacyBuilt.exitCells);
  linkStreetBuildingDoors(downtownMap, latestStationeryMap, FH_MAP.downtown, FH_MAP.stationery, "stationery", "한빛 문구 · 화방 들어가기", stationeryLot.doors, stationeryLot.access, stationeryBuilt.entry, stationeryBuilt.exitCells);
  linkStreetBuildingDoors(downtownMap, latestBunsikMap, FH_MAP.downtown, FH_MAP.bunsik, "bunsik", "학교앞 '한빛분식' 들어가기", bunsikLot.doors, bunsikLot.access, bunsikBuilt.entry, bunsikBuilt.exitCells);

  // 번화가 북동쪽 아파트 단지 진입 대로 (`x=41..44, y=0`) ↔ 『한빛 그린빌 아파트 단지』 정문(`y=33`) 왕복 연결!
  const aptAvenueStrip: GridPoint[] = [
    { x: 41, y: 0 },
    { x: 42, y: 0 },
    { x: 43, y: 0 },
    { x: 44, y: 0 },
  ];
  aptAvenueStrip.forEach((pt, idx) => {
    downtownMap.events.push(
      makeTransferEvent(
        idx === 0 ? "fh_tr_dt_to_apt_complex" : `fh_tr_dt_to_apt_complex_${pt.x}`,
        "한빛 그린빌 아파트 단지로",
        pt,
        FH_MAP.aptComplex,
        krApt.complexEntryFromDowntown,
        "up",
        "playerTouch",
        idx === 1,
      ),
    );
  });
  const latestAptComplexMap = project.maps[FH_MAP.aptComplex]!;
  krApt.complexSouthStrip.forEach((pt, idx) => {
    latestAptComplexMap.events.push(
      makeTransferEvent(
        idx === 0 ? "fh_tr_apt_complex_to_dt" : `fh_tr_apt_complex_to_dt_${pt.x}`,
        "한빛역 앞 번화가로",
        pt,
        FH_MAP.downtown,
        { x: 42, y: 2 },
        "down",
        "playerTouch",
        false,
      ),
    );
  });

  // 한빛역 지하철 1번 출구 계단(`mc-prop-subway-a` @(15,32), 계단 구멍 `(16,34)`, 앞 보도 `(16,35)`) ↔ `fh_station` 양방향 연결!
  const subwayExits = Array.isArray(downtownData.subwayExits)
    ? (downtownData.subwayExits as { stair: GridPoint; step: GridPoint }[])
    : [];
  const subwayStair = subwayExits[0]?.stair ?? { x: 16, y: 34 };
  const subwayStep = subwayExits[0]?.step && isPassable(project, downtownMap, subwayExits[0].step.x, subwayExits[0].step.y)
    ? subwayExits[0].step
    : nearestPassable(project, downtownMap, { x: 16, y: 35 }, { reachable: downtownReach, margin: 0 });
  const subwayOutLanding = nearestPassable(
    project,
    downtownMap,
    { x: subwayStep.x - 1, y: subwayStep.y },
    { reachable: downtownReach, reserved: new Set([`${subwayStep.x},${subwayStep.y}`]), margin: 0 },
  );
  downtownMap.events.push(
    makeTransferEvent("fh_tr_dt_to_station_step", "한빛역 지하철 내려가기", subwayStep, FH_MAP.station, stationBuilt.entry, "up", "playerTouch", true),
    makeTransferEvent("fh_tr_dt_to_station_door", "한빛역 지하철 내려가기", subwayStair, FH_MAP.station, stationBuilt.entry, "up", "action", false, "same"),
  );
  stationBuilt.exitCells.forEach((ex, idx) => {
    const suffix = idx === 0 ? "" : `_${idx + 1}`;
    latestStationMap.events.push(
      makeTransferEvent(`fh_tr_station_to_dt${suffix}`, "번화가 1번 출구로 올라가기", ex, FH_MAP.downtown, subwayOutLanding, "left", "playerTouch", false),
    );
  });

  // ── F. 한빛 강변 불꽃공원 (modern_city riverside promenade) ────────────────
  const riverparkMap = createBlankThemedMap(
    project,
    FH_MAP.riverpark,
    "한빛 강변 불꽃공원",
    MODERN_CITY_ID,
    36,
    24,
    17,
    "cc0-bgm-rtp-prk-001",
  );
  paintRiversidePromenade(project, riverparkMap, { seed: 7 });
  const cityTsRiver = project.tilesets[MODERN_CITY_ID]!;
  upgradeStaticCityFountainToAnimated(riverparkMap);
  swapStructureKitTiles(cityTsRiver, riverparkMap, "mc-prop-blossom-a", "mc-ul-tree-ginkgo-golden");
  swapStructureKitTiles(cityTsRiver, riverparkMap, "mc-prop-blossom-b", "mc-ul-tree-ginkgo-golden");
  swapStructureKitTiles(cityTsRiver, riverparkMap, "mc-prop-ginkgo-a", "mc-ul-tree-ginkgo-golden");
  riverparkMap.upperTiles[10 * riverparkMap.width + 18] = -1;
  riverparkMap.upperTiles[11 * riverparkMap.width + 18] = -1;
  stampStructureKit(cityTsRiver, riverparkMap, "mo2k-c20-festival-stage-s", 16, 10);
  stampStructureKit(cityTsRiver, riverparkMap, "mc-ul-water-park-koi-pond", 28, 16);
  stampStructureKit(cityTsRiver, riverparkMap, "mc-ul-street-banner-flag", 11, 9);
  stampStructureKit(cityTsRiver, riverparkMap, "mc-ul-street-banner-flag", 23, 9);
  stampStructureKit(cityTsRiver, riverparkMap, "mc-ul-street-banner-flag", 1, 9);
  stampStructureKit(cityTsRiver, riverparkMap, "mc-prop-kr-lantern-string", 16, 12);

  const riverparkCenter = nearestPassable(project, riverparkMap, { x: 18, y: 14 });
  const riverparkReach = reachablePassableSet(project, riverparkMap, riverparkCenter);
  const riverparkWestStrip: GridPoint[] = [];
  for (let y = 11; y <= 16; y += 1) {
    if (inside(riverparkMap, 0, y) && isPassable(project, riverparkMap, 0, y) && riverparkReach.has(y * riverparkMap.width)) {
      riverparkWestStrip.push({ x: 0, y });
    }
  }
  const riverparkExit =
    riverparkWestStrip.find((p) => p.y === 14) ??
    riverparkWestStrip[Math.floor(riverparkWestStrip.length / 2)] ??
    nearestPassable(project, riverparkMap, { x: 0, y: 14 }, { reachable: riverparkReach, margin: 0 });
  const riverparkEntry = nearestPassable(
    project,
    riverparkMap,
    { x: 2, y: riverparkExit.y },
    { reachable: riverparkReach, reserved: new Set(riverparkWestStrip.map((p) => `${p.x},${p.y}`)) },
  );

  // ── G. 교정 광장 ↔ 번화가 ↔ 강변공원 전폭 도로 경계 왕복 연결 ───────────
  const downtownReserved = new Set<string>(
    [
      cafeDoorAccess,
      konbiniDoorAccess,
      ...arcadeLot.access,
      ...pharmacyLot.access,
      ...aptAvenueStrip,
      { x: 42, y: 2 },
      ...stationeryLot.access,
      ...bunsikLot.access,
      subwayStep,
      subwayOutLanding,
    ].map((c) => `${c.x},${c.y}`),
  );
  const downtownNorthStrip: GridPoint[] = [];
  for (let x = 19; x <= 31; x += 1) {
    if (inside(downtownMap, x, 0) && isPassable(project, downtownMap, x, 0) && downtownReach.has(x)) {
      downtownNorthStrip.push({ x, y: 0 });
      downtownReserved.add(`${x},0`);
    }
  }
  const downtownNorthExit =
    downtownNorthStrip.find((p) => p.x === 20) ??
    downtownNorthStrip[0] ??
    nearestPassable(project, downtownMap, { x: downtownStart.x, y: 0 }, { reachable: downtownReach, reserved: downtownReserved, margin: 0 });
  const downtownFromCampus = nearestPassable(
    project,
    downtownMap,
    { x: downtownNorthExit.x, y: 2 },
    { reachable: downtownReach, reserved: downtownReserved },
  );
  const plazaFromDowntown = nearestPassable(
    project,
    plazaMap,
    { x: plazaSouthGate.x, y: 31 },
    { reachable: plazaReach, reserved: new Set(plazaSouthStrip.map((p) => `${p.x},${p.y}`)) },
  );

  const downtownEastX = downtownMap.width - 1;
  const downtownEastStrip: GridPoint[] = [];
  for (let y = 11; y <= 22; y += 1) {
    if (inside(downtownMap, downtownEastX, y) && isPassable(project, downtownMap, downtownEastX, y) && downtownReach.has(y * downtownMap.width + downtownEastX)) {
      downtownEastStrip.push({ x: downtownEastX, y });
      downtownReserved.add(`${downtownEastX},${y}`);
    }
  }
  const downtownRiverExit =
    downtownEastStrip.find((p) => p.y === 21) ??
    downtownEastStrip[downtownEastStrip.length - 1] ??
    nearestPassable(project, downtownMap, { x: downtownEastX, y: downtownStart.y }, { reachable: downtownReach, reserved: downtownReserved, margin: 0 });
  const downtownFromRiver = nearestPassable(
    project,
    downtownMap,
    { x: Math.max(2, downtownEastX - 2), y: downtownRiverExit.y },
    { reachable: downtownReach, reserved: downtownReserved },
  );

  const pushTransferStrip = (
    map: GameMap,
    primaryId: string,
    name: string,
    strip: readonly GridPoint[],
    primaryPt: GridPoint,
    targetMapId: FestivalHeartMapId,
    targetFor: (pt: GridPoint) => GridPoint,
    direction: Dir,
  ): void => {
    const pts = strip.length ? strip : [primaryPt];
    const primaryKey = `${primaryPt.x},${primaryPt.y}`;
    const hasPrimary = pts.some((p) => `${p.x},${p.y}` === primaryKey);
    const ordered = hasPrimary ? pts : [primaryPt, ...pts];
    for (const pt of ordered) {
      const isPrimary = `${pt.x},${pt.y}` === primaryKey;
      const evId = isPrimary ? primaryId : `${primaryId}_${pt.x}_${pt.y}`;
      map.events.push(
        makeTransferEvent(evId, name, pt, targetMapId, targetFor(pt), direction, "playerTouch", false),
      );
    }
  };

  pushTransferStrip(project.maps[FH_MAP.campusPlaza]!, "fh_tr_plaza_to_dt", "한빛역 앞 번화가로", plazaSouthStrip, plazaSouthGate, FH_MAP.downtown, () => downtownFromCampus, "down");
  pushTransferStrip(project.maps[FH_MAP.downtown]!, "fh_tr_dt_to_plaza", "한빛고 교정으로", downtownNorthStrip, downtownNorthExit, FH_MAP.campusPlaza, () => plazaFromDowntown, "up");
  pushTransferStrip(project.maps[FH_MAP.downtown]!, "fh_tr_dt_to_river", "한빛 강변 불꽃공원으로", downtownEastStrip, downtownRiverExit, FH_MAP.riverpark, () => riverparkEntry, "right");
  pushTransferStrip(project.maps[FH_MAP.riverpark]!, "fh_tr_river_to_dt", "한빛역 앞 번화가로", riverparkWestStrip, riverparkExit, FH_MAP.downtown, () => downtownFromRiver, "left");

  // ── H. 각 맵 핵심 NPC · 기물 앵커 확정 ────────────────────────────────────
  const pickUnique = (map: GameMap, reach: ReadonlySet<number>, used: Set<string>, hint: GridPoint): GridPoint => {
    const pt = nearestPassable(project, map, hint, { reachable: reach, reserved: used });
    used.add(`${pt.x},${pt.y}`);
    return pt;
  };
  const pickBlockedProp = (map: GameMap, reach: ReadonlySet<number>, used: Set<string>, hint: GridPoint): GridPoint => {
    const pt = nearestBlockedObject(project, map, reach, hint, { reserved: used });
    used.add(`${pt.x},${pt.y}`);
    return pt;
  };

  // 1) 본관 (`fh_classroom`)
  const clsUsed = new Set<string>([
    `${classroomBuilt.exit.x},${classroomBuilt.exit.y}`,
    `${classroomBuilt.entry.x},${classroomBuilt.entry.y}`,
    `${mainHallStairsUp.x},${mainHallStairsUp.y}`,
    `${mainHallStairsLeft.x},${mainHallStairsLeft.y}`,
    `${mainHallStairsLanding.x},${mainHallStairsLanding.y}`,
  ]);
  const classroomStart = pickUnique(latestClassroomMap, classroomReach, clsUsed, { x: 5, y: 8 });
  const classroomDesk = pickBlockedProp(latestClassroomMap, classroomReach, clsUsed, { x: 6, y: 3 });
  const classroomMinjae = pickUnique(latestClassroomMap, classroomReach, clsUsed, { x: 8, y: 8 });
  const classroomYunaEntry = pickUnique(latestClassroomMap, classroomReach, clsUsed, { x: 7, y: 9 });

  // 2) 별관 (`fh_clubroom`)
  const clbUsed = new Set<string>([
    `${clubroomBuilt.exit.x},${clubroomBuilt.exit.y}`,
    `${clubroomBuilt.entry.x},${clubroomBuilt.entry.y}`,
  ]);
  const clubroomMeetingEntry = pickUnique(latestClubroomMap, clubroomReach, clbUsed, { x: 4, y: 6 });
  const clubroomWhiteboard = pickBlockedProp(latestClubroomMap, clubroomReach, clbUsed, { x: 5, y: 2 });
  const clubroomYuna = pickUnique(latestClubroomMap, clubroomReach, clbUsed, { x: 3, y: 5 });
  const clubroomDohyun = pickUnique(latestClubroomMap, clubroomReach, clbUsed, { x: 6, y: 4 });
  const clubroomSora = pickUnique(latestClubroomMap, clubroomReach, clbUsed, { x: 6, y: 6 });
  const clubroomMinjae = pickUnique(latestClubroomMap, clubroomReach, clbUsed, { x: 2, y: 6 });

  const clubroomPosterChanges: TileChangeSpec[] = [
    { mapId: FH_MAP.clubroom, layer: "upper", x: 2, y: 1, tile: 3608 },
    { mapId: FH_MAP.clubroom, layer: "upper", x: 3, y: 1, tile: 3609 },
    { mapId: FH_MAP.clubroom, layer: "upper", x: 2, y: 2, tile: 3610 },
    { mapId: FH_MAP.clubroom, layer: "upper", x: 3, y: 2, tile: 3611 },
  ];

  // 3) 교정 광장 (`fh_campus_plaza`) — 황금 은행나무 가로수길(x=11..14)을 따라 유나·민재가 CG 구도 그대로 위치!
  const plzUsed = new Set<string>(plazaMap.events.map((e) => `${e.x},${e.y}`));
  plzUsed.add(`${plazaStart.x},${plazaStart.y}`);
  plzUsed.add(`${plazaSouthGate.x},${plazaSouthGate.y}`);
  const plazaCenterAnchor = mainClassDoor
    ? { x: Math.max(12, mainClassDoor.x - 4), y: mainClassDoor.y + 1 }
    : { x: 13, y: 19 };
  const plazaNotice = pickBlockedProp(plazaMap, plazaReach, plzUsed, { x: 16, y: 24 });
  // 밤 교정 유나는 은행나무 가로등 벤치 앞(`cg-yuna-plaza-lamps.png` 1:1 매칭!)
  const plazaYuna = pickUnique(plazaMap, plazaReach, plzUsed, { x: 13, y: 19 });
  const plazaDohyun = pickUnique(plazaMap, plazaReach, plzUsed, { x: plazaCenterAnchor.x + 5, y: plazaCenterAnchor.y + 1 });
  const plazaSora = pickUnique(plazaMap, plazaReach, plzUsed, { x: plazaCenterAnchor.x - 4, y: plazaCenterAnchor.y + 1 });
  // 노을 교정 민재도 은행나무 가로수길 한가운데(`cg-minjae-plaza-cheer.png` 1:1 매칭!)
  const plazaMinjae = pickUnique(plazaMap, plazaReach, plzUsed, { x: 12, y: 21 });

  // 4) 옥상 (`fh_rooftop`)
  const roofUsed = new Set<string>([
    `${rooftopExit.x},${rooftopExit.y}`,
    `${rooftopEntry.x},${rooftopEntry.y}`,
  ]);
  const rooftopGuitarSpot = pickUnique(rooftopMap, rooftopReach, roofUsed, { x: 8, y: 10 });
  const rooftopFenceSpot = pickBlockedProp(rooftopMap, rooftopReach, roofUsed, { x: 18, y: 16 });
  const rooftopDohyun = pickUnique(rooftopMap, rooftopReach, roofUsed, { x: 10, y: 10 });
  const rooftopYuna = pickUnique(rooftopMap, rooftopReach, roofUsed, { x: 17, y: 10 });

  // 5) 번화가 (`fh_downtown`) — 밤 민재는 애니메이션 분수대 & 공원 벤치 바로 옆(`cg-minjae-downtown-soda.png` 1:1 매칭!)
  const dtUsed = new Set<string>(downtownMap.events.map((e) => `${e.x},${e.y}`));
  dtUsed.add(`${downtownStart.x},${downtownStart.y}`);
  for (const r of downtownReserved) dtUsed.add(r);
  const downtownSora = pickUnique(downtownMap, downtownReach, dtUsed, { x: konbiniDoorAccess.x + 1, y: konbiniDoorAccess.y + 1 });
  const downtownMinjae = pickUnique(downtownMap, downtownReach, dtUsed, { x: 7, y: 26 });
  const downtownDohyun = pickUnique(downtownMap, downtownReach, dtUsed, { x: cafeDoorAccess.x + 1, y: cafeDoorAccess.y + 1 });

  // 6) 카페 '커피공방' (`fh_cafe`) — 도현은 햇살 창가 테이블 앞(`cg-dohyun-cafe-corner.png` 1:1 매칭!)
  const cafeUsed = new Set<string>([
    `${cafeBuilt.exit.x},${cafeBuilt.exit.y}`,
    `${cafeBuilt.entry.x},${cafeBuilt.entry.y}`,
  ]);
  const cafeCounter = pickBlockedProp(latestCafeMap, cafeBuilt.reach, cafeUsed, { x: 5, y: 5 });
  const cafeYuna = pickUnique(latestCafeMap, cafeBuilt.reach, cafeUsed, { x: 5, y: 7 });
  const cafeDohyun = pickUnique(latestCafeMap, cafeBuilt.reach, cafeUsed, { x: 11, y: 4 });

  // 7) 우리마트 (`fh_konbini`)
  const konUsed = new Set<string>([
    `${konbiniBuilt.exit.x},${konbiniBuilt.exit.y}`,
    `${konbiniBuilt.entry.x},${konbiniBuilt.entry.y}`,
  ]);
  const konbiniCounter = pickBlockedProp(latestKonbiniMap, konbiniBuilt.reach, konUsed, { x: 13, y: 10 });
  const konbiniSora = pickUnique(latestKonbiniMap, konbiniBuilt.reach, konUsed, { x: 10, y: 6 });

  // 8) 한시우네 집 (`fh_siwoo_home`) — 한시우 방(`x=18..26, y=1..8`) 침대 옆 기상 좌표
  const siwooBedroomWake = krApt.siwooBedroomWake;

  // 9) 강변 불꽃공원 (`fh_riverpark`)
  const rivUsed = new Set<string>([
    `${riverparkExit.x},${riverparkExit.y}`,
    `${riverparkEntry.x},${riverparkEntry.y}`,
  ]);
  const riverparkStage = pickBlockedProp(riverparkMap, riverparkReach, rivUsed, { x: 17, y: 11 });
  const riverparkYuna = pickUnique(riverparkMap, riverparkReach, rivUsed, { x: 15, y: 14 });
  const riverparkDohyun = pickUnique(riverparkMap, riverparkReach, rivUsed, { x: 21, y: 14 });
  const riverparkSora = pickUnique(riverparkMap, riverparkReach, rivUsed, { x: 16, y: 16 });
  const riverparkMinjae = pickUnique(riverparkMap, riverparkReach, rivUsed, { x: 20, y: 16 });

  const cityTs = project.tilesets[MODERN_CITY_ID]!;
  const stallAnchor = { x: Math.min(riverparkMap.width - 4, 24), y: Math.min(riverparkMap.height - 4, 17) };
  const lampAnchor1 = { x: Math.max(4, 14), y: Math.min(riverparkMap.height - 4, 17) };
  const lampAnchor2 = { x: Math.min(riverparkMap.width - 4, 22), y: Math.min(riverparkMap.height - 4, 17) };
  const riverparkFestivalChanges: TileChangeSpec[] = [
    ...collectKitChangeTiles(cityTs, "mc-ul-street-pojang-lantern", FH_MAP.riverpark, stallAnchor.x, stallAnchor.y),
    ...collectKitChangeTiles(cityTs, "mc-prop-park-lamp-a", FH_MAP.riverpark, lampAnchor1.x, lampAnchor1.y),
    ...collectKitChangeTiles(cityTs, "mc-prop-park-lamp-a", FH_MAP.riverpark, lampAnchor2.x, lampAnchor2.y),
  ];

  project.startMapId = FH_MAP.classroom;
  project.startPos = { x: classroomStart.x, y: classroomStart.y };

  return {
    classroomStart,
    classroomExit: classroomBuilt.exit,
    classroomDesk,
    classroomMinjae,
    classroomYunaEntry,
    mainHallStairsUp,
    mainHallStairsLanding,
    clubroomEntry: clubroomBuilt.entry,
    clubroomMeetingEntry,
    clubroomExit: clubroomBuilt.exit,
    clubroomWhiteboard,
    clubroomYuna,
    clubroomDohyun,
    clubroomSora,
    clubroomMinjae,
    clubroomPosterChanges,
    gymEntry: gymBuilt.entry,
    gymExit: gymBuilt.exit,
    plazaStart,
    plazaSouthGate,
    plazaNotice,
    plazaYuna,
    plazaDohyun,
    plazaSora,
    plazaMinjae,
    rooftopEntry,
    rooftopExit,
    rooftopGuitarSpot,
    rooftopFenceSpot,
    rooftopDohyun,
    rooftopYuna,
    downtownStart,
    downtownNorthExit,
    downtownRiverExit,
    downtownSora,
    downtownMinjae,
    downtownDohyun,
    apartmentEntry: krApt.apartmentEntry,
    apartmentExit: krApt.apartmentExit,
    siwooHomeEntry: krApt.siwooHomeEntry,
    siwooHomeExit: krApt.siwooHomeExit,
    siwooBedroomWake,
    cafeEntry: cafeBuilt.entry,
    cafeExit: cafeBuilt.exit,
    cafeCounter,
    cafeYuna,
    cafeDohyun,
    konbiniEntry: konbiniBuilt.entry,
    konbiniExit: konbiniBuilt.exit,
    konbiniCounter,
    konbiniSora,
    arcadeEntry: arcadeBuilt.entry,
    pharmacyEntry: pharmacyBuilt.entry,
    stationeryEntry: stationeryBuilt.entry,
    bunsikEntry: bunsikBuilt.entry,
    stationEntry: stationBuilt.entry,
    riverparkEntry,
    riverparkExit,
    riverparkStage,
    riverparkYuna,
    riverparkDohyun,
    riverparkSora,
    riverparkMinjae,
    riverparkFestivalChanges,
  };
}
