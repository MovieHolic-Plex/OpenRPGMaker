/**
 * 대표 데모 #3 『D-7: 축제의 밤에 고백할게!』 (`festival-heart`) 8개 현대 맵 구성기.
 *
 * 비권장/폐기 칩셋을 전혀 쓰지 않고 현행 정식 번들 2종(`modern_campus` + `modern_city`)으로만
 * 8개 맵을 조립하고, 모든 시작점·문 이동·NPC 앵커를 `isPassable` + BFS 도달성으로 검증한다.
 *
 *  - `modern_campus` (4맵):
 *    1. `fh_campus_plaza` — 한빛고 정문 & 교정 광장 (허브)
 *    2. `fh_clubroom`     — 축제 기획부실 (아지트 · changeTile 포스터/게시판 장식)
 *    3. `fh_classroom`    — 2학년 3반 교실 (아침 오프닝 · 민재 팁 · 서류 정리 핫스팟)
 *    4. `fh_rooftop`      — 학교 옥상 (서도현 기타 리듬 · 한유나 노을 데이트)
 *  - `modern_city` (4맵):
 *    5. `fh_downtown`     — 한빛역 앞 번화가 (교정·카페·편의점·강변공원 연결 허브)
 *    6. `fh_cafe`         — 카페 '블루아워' (라떼아트 알바 · 음료)
 *    7. `fh_konbini`      — 24시 편의점 '별빛마트' (선물 숍 · 채소라 야간 알바)
 *    8. `fh_riverpark`    — 한빛 강변 불꽃공원 (changeTile 야시장 부스/등불 · D-DAY 엔딩)
 */
import "@/editor/tools/toolRegistry";
import { runTool } from "@/editor/tools/toolRunner";
import { isPassable } from "@/project/collision";
import { campusPaletteFromTileset, composeCampus } from "@/project/campusComposer";
import { createModernCampusTileset, MODERN_CAMPUS_ID } from "@/project/defaults/modernCampus";
import { createModernCityTileset, MODERN_CITY_ID } from "@/project/defaults/modernCity";
import { paintRiversidePromenade } from "@/project/startRoutePaint";
import type { Command, Dir, EventPageMovement, GameEvent, GameMap, Project, TilesetDef, Trigger } from "@/project/types";

export const FH_MAP = {
  campusPlaza: "fh_campus_plaza",
  clubroom: "fh_clubroom",
  classroom: "fh_classroom",
  rooftop: "fh_rooftop",
  downtown: "fh_downtown",
  cafe: "fh_cafe",
  konbini: "fh_konbini",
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

  readonly cafeEntry: GridPoint;
  readonly cafeExit: GridPoint;
  readonly cafeCounter: GridPoint;
  readonly cafeYuna: GridPoint;
  readonly cafeDohyun: GridPoint;

  readonly konbiniEntry: GridPoint;
  readonly konbiniExit: GridPoint;
  readonly konbiniCounter: GridPoint;
  readonly konbiniSora: GridPoint;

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
  // 최후 수단: margin=0 로 재시도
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
  const maxR = options.maxRadius ?? 5;
  const hasReachableFront = (x: number, y: number): number => {
    // 남쪽 앞칸(플레이어가 위를 보고 기물 정면을 마주봄)을 최우선, 다음 서·동·북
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
      const tile = row?.upperTiles?.[dx] ?? row?.tiles?.[dx];
      const tx = x0 + dx;
      const ty = y0 + dy;
      if (typeof tile === "number" && tile >= 0 && inside(map, tx, ty)) {
        map.upperTiles[ty * map.width + tx] = tile;
      }
    }
  }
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

function extractPrimaryExit(data: Record<string, unknown>, map: GameMap, project: Project): GridPoint {
  const exits = Array.isArray(data.exits) ? (data.exits as { x?: number; y?: number }[]) : [];
  const first = exits[0];
  if (first && typeof first.x === "number" && typeof first.y === "number" && inside(map, first.x, first.y)) {
    return { x: first.x, y: first.y };
  }
  return nearestPassable(project, map, { x: Math.floor(map.width / 2), y: map.height - 2 }, { margin: 0 });
}

function findInteriorEntryFromExit(project: Project, map: GameMap, exit: GridPoint): GridPoint {
  // 출구 바로 위(실내 안쪽) 1칸 우선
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

/** 동일 규격 구조 키트의 타일 ID를 1:1 치환한다(예: 봄 벚꽃 → 10월 가을 은행나무, 밤 고정 창문 → 주간 창문). */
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

/**
 * `modern_city`의 정지 4×4 분수대(`mc-ogv2-prop-fountain-a`, 타일 24232..24245)를
 * 동일 4×4 규격의 **12프레임 8fps 실시간 물줄기 애니메이션 분수대(7737..7750)**로 1:1 교체한다.
 * 모든 14개 타일이 막힘(blocked) + 위층 애니메이션 스트립(`animationStrips`)이라 충돌·조사 앵커가 완벽히 유지된다.
 */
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
 * 8개 현대 캠퍼스/도시 맵을 생성·연결하고 모든 앵커 좌표를 `isPassable` 검증해 반환한다.
 */
export function buildFestivalHeartMaps(project: Project): FestivalHeartMapSpots {
  // 1. 현행 정식 번들 타일셋 2종 등록
  project.tilesets[MODERN_CAMPUS_ID] = createModernCampusTileset();
  project.tilesets[MODERN_CITY_ID] = createModernCityTileset();

  // 기존 빈 맵 제거
  for (const oldId of Object.keys(project.maps)) {
    delete project.maps[oldId];
  }

  // ── A. 학교 본관·별관 다실 평면 생성 (현관·복도를 거쳐 교실·기획부실·실내 옥상 계단으로 연결) ──
  // 본관: `school-class-wing` (30×17) — 남쪽 현관·복도(신발장·사물함·식수대·실내 계단) + 북서 2학년 3반 교실 + 북동 학생회실
  createBlankThemedMap(project, FH_MAP.classroom, "한빛고 본관 (복도 · 2학년 3반)", MODERN_CAMPUS_ID, 30, 17, 1, "cc0-bgm-rtp-qui-001");
  const classroomData = execMapTool(project, "build_hand_interior_room", {
    mapId: FH_MAP.classroom,
    name: "한빛고 본관 (복도 · 2학년 3반)",
    tileset: MODERN_CAMPUS_ID,
    replace: true,
    layout: { program: "school-class-wing", seed: 1 },
  });
  const classroomMap = project.maps[FH_MAP.classroom]!;
  classroomMap.bgm = { mode: "custom", resourceId: "cc0-bgm-rtp-qui-001" };
  const classroomExit = extractPrimaryExit(classroomData, classroomMap, project);
  const classroomEntry = findInteriorEntryFromExit(project, classroomMap, classroomExit);
  const classroomReach = reachablePassableSet(project, classroomMap, classroomEntry);

  // 별관: `school-cafeteria-club-wing` (32×15) — 남쪽 현관·복도 + 북서 축제 기획부실 + 화장실 + 급식실·매점
  createBlankThemedMap(project, FH_MAP.clubroom, "한빛고 별관 (복도 · 축제 기획부실)", MODERN_CAMPUS_ID, 32, 15, 1, "cc0-bgm-rtp-qui-001");
  const clubroomData = execMapTool(project, "build_hand_interior_room", {
    mapId: FH_MAP.clubroom,
    name: "한빛고 별관 (복도 · 축제 기획부실)",
    tileset: MODERN_CAMPUS_ID,
    replace: true,
    layout: { program: "school-cafeteria-club-wing", seed: 2 },
  });
  const clubroomMap = project.maps[FH_MAP.clubroom]!;
  clubroomMap.bgm = { mode: "custom", resourceId: "cc0-bgm-rtp-qui-001" };
  const clubroomExit = extractPrimaryExit(clubroomData, clubroomMap, project);
  const clubroomEntry = findInteriorEntryFromExit(project, clubroomMap, clubroomExit);
  const clubroomReach = reachablePassableSet(project, clubroomMap, clubroomEntry);

  // ── B. 한빛고 정문 & 교정 광장 (modern_campus school) ─────────────────────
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
    ],
  });
  const plazaMap = project.maps[FH_MAP.campusPlaza]!;
  plazaMap.bgm = { mode: "custom", resourceId: "cc0-bgm-rtp-qui-001" };
  const campusTsForPlaza = project.tilesets[MODERN_CAMPUS_ID]!;
  // 10월 가을 불꽃축제 시즌이므로 교정의 봄 벚꽃(mc-tree-cherry)을 황금빛 은행나무(mc-tree-ginkgo)로 통일한다.
  swapStructureKitTiles(campusTsForPlaza, plazaMap, "mc-tree-cherry", "mc-tree-ginkgo");
  // 교정 메인 산책로 동쪽 가장자리(경비실 북쪽·스탠드 남쪽)에 실제 나무 학교 게시판(`mc-c-campus-notice-board` 2×2)을 세운다.
  stampStructureKit(campusTsForPlaza, plazaMap, "mc-c-campus-notice-board", 16, 23);
  // 살아 움직이는 캠퍼스 축제 랜드마크:
  // 1) 정문 메인 산책로(x=12..13) 위를 가로지르는 8프레임 6fps 애니메이션 축제 환영 아치(`mc-ogv2-welcome-arch-banner` 4×3)
  stampStructureKit(campusTsForPlaza, plazaMap, "mc-ogv2-welcome-arch-banner", 11, 24);
  // 2) 교정 중앙 잔디밭의 3프레임 4fps 실시간 물결 애니메이션 캠퍼스 분수대(`mc-fountain-anim` 3×3)
  stampStructureKit(campusTsForPlaza, plazaMap, "mc-fountain-anim", 20, 17);
  // 3) 서쪽 잔디 정원(`lo=1`)의 4프레임 6fps 애니메이션 생태 수련연못(`mc-w04-water-eco-lotus-pond` 4×3 — 운동장 트랙 밖!)
  stampStructureKit(campusTsForPlaza, plazaMap, "mc-w04-water-eco-lotus-pond", 2, 16);
  // 4) 동쪽 체육관 옆 잔디밭의 가을 바람에 일렁이는 황금 은행나무(`mc-w04-tree-avenue-ginkgo` 3×4, 4프레임 3.5fps)
  stampStructureKit(campusTsForPlaza, plazaMap, "mc-w04-tree-avenue-ginkgo", 44, 14);
  const plazaRawStart = (plazaData.start as GridPoint | undefined) ?? { x: 24, y: 20 };
  const plazaStart = nearestPassable(project, plazaMap, plazaRawStart);
  const plazaReach = reachablePassableSet(project, plazaMap, plazaStart);

  // ── C. 학교 옥상 (modern_campus rooftop · 순수 composeCampus + 양방향 계단 이동) ──
  const rooftopMap = createBlankThemedMap(project, FH_MAP.rooftop, "한빛고 옥상", MODERN_CAMPUS_ID, 28, 20, 1, "cc0-bgm-rtp-lnd-001");
  const campusTs = project.tilesets[MODERN_CAMPUS_ID]!;
  const rooftopComposed = composeCampus(
    { width: 28, height: 20, style: "rooftop", seed: 3, entrances: ["all"] },
    campusPaletteFromTileset(campusTs),
  );
  rooftopMap.lowerTiles = [...rooftopComposed.lower];
  rooftopMap.upperTiles = [...rooftopComposed.upper];
  // 맑은 가을 불꽃축제 주간 옥상에서 빗물 웅덩이(mc-roof-puddle-drain) 타일을 정리해 콘크리트 바닥을 깔끔하게 유지한다.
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

  // 본관 복도 동쪽 끝 실내 콘크리트 계단(`sc-stairs-up` @(27..28, 13)) ↔ 한빛고 옥상 계단실 문 왕복 연결!
  // 야외 교정에서 옥상으로 곧장 워프하지 않고, 반드시 본관 현관·복도를 지나 실내 계단으로 오르내린다.
  // 주의: compose_campus_grounds가 project.maps를 새 참조로 갱신하므로 반드시 project.maps[FH_MAP.classroom]에서 최신 맵을 꺼낸다.
  const latestClassroomMap = project.maps[FH_MAP.classroom]!;
  const mainClassDoor = plazaMap.events.find((e) => e.id === "ev_mc_enter_fh_classroom") ?? plazaMap.events[0];
  const mainHallStairsUp = nearestPassable(
    project,
    latestClassroomMap,
    { x: latestClassroomMap.width - 2, y: latestClassroomMap.height - 4 },
    { reachable: classroomReach },
  );
  const mainHallStairsLeft: GridPoint = { x: mainHallStairsUp.x - 1, y: mainHallStairsUp.y };
  // 옥상 계단실 문(북쪽)을 위로 눌러 진입할 때 도착 직후 관성으로 다시 옥상 계단(y=13)을 밟고 되튀지 않도록
  // 계단에서 남쪽 2칸 떨어진 복도 중앙 통로(y=15)에 안전 착지시킨다.
  const mainHallStairsLanding = nearestPassable(
    project,
    latestClassroomMap,
    { x: mainHallStairsUp.x, y: mainHallStairsUp.y + 2 },
    { reachable: classroomReach, reserved: new Set([`${mainHallStairsUp.x},${mainHallStairsUp.y}`, `${mainHallStairsLeft.x},${mainHallStairsLeft.y}`, `${mainHallStairsUp.x},${mainHallStairsUp.y + 1}`]) },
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

  // 남쪽 정문·횡단보도 전폭 출구 좌표 (번화가로 연결)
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

  // ── D. 도시 실내 2맵 (실제 번화가 건물 간판과 100% 일치: 카페 '커피공방' · 우리마트) ────
  createBlankThemedMap(project, FH_MAP.cafe, "카페 '커피공방'", MODERN_CITY_ID, 18, 14, 17, "cc0-bgm-rtp-bks-001");
  const cafeData = execMapTool(project, "build_hand_interior_room", {
    mapId: FH_MAP.cafe,
    name: "카페 '커피공방'",
    tileset: MODERN_CITY_ID,
    replace: true,
    layout: { program: "cafe", seed: 5 },
  });
  const cafeMap = project.maps[FH_MAP.cafe]!;
  cafeMap.bgm = { mode: "custom", resourceId: "cc0-bgm-rtp-bks-001" };
  // 아침 08:00에도 야경이 고정되던 밤 창문(mc-in-mci-window-city)을 주간 공원 창문(mc-in-ogv2-mci-window-day-park)으로 교체해 시간대 조명이 자연스럽게 먹도록 한다.
  swapStructureKitTiles(project.tilesets[MODERN_CITY_ID]!, cafeMap, "mc-in-mci-window-city", "mc-in-ogv2-mci-window-day-park");
  const cafeExit = extractPrimaryExit(cafeData, cafeMap, project);
  const cafeEntry = findInteriorEntryFromExit(project, cafeMap, cafeExit);
  const cafeReach = reachablePassableSet(project, cafeMap, cafeEntry);

  createBlankThemedMap(project, FH_MAP.konbini, "우리마트", MODERN_CITY_ID, 18, 14, 17, "cc0-bgm-rtp-twn-001");
  const konbiniData = execMapTool(project, "build_hand_interior_room", {
    mapId: FH_MAP.konbini,
    name: "우리마트",
    tileset: MODERN_CITY_ID,
    replace: true,
    layout: { program: "konbini", seed: 6 },
  });
  const konbiniMap = project.maps[FH_MAP.konbini]!;
  konbiniMap.bgm = { mode: "custom", resourceId: "cc0-bgm-rtp-twn-001" };
  // 우리마트 계산대(`mc-in-mci-counter-register` @(12..14, 9..10))의 좌하단`(12,10)`·우상단`(14,9)` 오버행 타일이 통행 가능이라
  // 주인공이 계산대 모서리 안으로 파고들던 현상 차단 — 아래층에 깔끔한 회색 막힘 타일(457)을 깔아 정면 `(13,11)`에서만 응대!
  konbiniMap.lowerTiles[10 * konbiniMap.width + 12] = 457;
  konbiniMap.lowerTiles[9 * konbiniMap.width + 14] = 457;
  const konbiniExit = extractPrimaryExit(konbiniData, konbiniMap, project);
  const konbiniEntry = findInteriorEntryFromExit(project, konbiniMap, konbiniExit);
  const konbiniReach = reachablePassableSet(project, konbiniMap, konbiniEntry);

  // ── E. 한빛역 앞 번화가 (modern_city street) ───────────────────────────────
  createBlankThemedMap(project, FH_MAP.downtown, "한빛역 앞 번화가", MODERN_CITY_ID, 48, 36, 17, "cc0-bgm-rtp-twn-001");
  const downtownData = execMapTool(project, "compose_modern_city_street", {
    mapId: FH_MAP.downtown,
    seed: 11,
    shops: ["카페", "편의점"],
    korean: true,
    traffic: false,
    replace: true,
  });
  const downtownMap = project.maps[FH_MAP.downtown]!;
  downtownMap.bgm = { mode: "custom", resourceId: "cc0-bgm-rtp-twn-001" };
  const cityTsDowntown = project.tilesets[MODERN_CITY_ID]!;
  // 1) 번화가 광장 정지 분수대(24232..24245) → 12프레임 8fps 실시간 물줄기 애니메이션 분수대(7737..7750)로 업그레이드!
  upgradeStaticCityFountainToAnimated(downtownMap);
  // 2) 정지 가로수(`mc-prop-ginkgo-a` 2×3) → 바람에 흔들리는 황금 은행나무(`mc-ul-tree-ginkgo-golden` 2×3, 4f@3fps)!
  swapStructureKitTiles(cityTsDowntown, downtownMap, "mc-prop-ginkgo-a", "mc-ul-tree-ginkgo-golden");
  // 3) 번화가 남쪽 보도(버스정류장·은행나무 동쪽, 횡단보도 앞)에 실제 4열 캡슐 뽑기 기계(`mo2k-c13-gacha-row-4` 3×3)를 설치하고,
  //    기계 몸통 3칸(`(17..19, 21)`) 바닥을 보도색 막힘 타일(457)로 막아 플레이어·NPC 누구도 기계 뒤로 파고들지 못하게 차단!
  stampStructureKit(cityTsDowntown, downtownMap, "mo2k-c13-gacha-row-4", 17, 20);
  for (let gx = 17; gx <= 19; gx += 1) {
    downtownMap.lowerTiles[21 * downtownMap.width + gx] = 457;
  }
  for (let px = 16; px <= 19; px += 1) {
    downtownMap.lowerTiles[23 * downtownMap.width + px] = 7;
  }
  // 4) 동쪽 남부 보도의 인형뽑기(`33..34, 21..22`)·무인택배함(`37..38, 21..22`) 자리 및 정면 발판(`y=23`)을 깔끔한 보도 포석(7)으로 정돈
  for (const bx of [33, 34, 37, 38]) {
    downtownMap.lowerTiles[21 * downtownMap.width + bx] = 7;
    downtownMap.lowerTiles[22 * downtownMap.width + bx] = 7;
    downtownMap.lowerTiles[23 * downtownMap.width + bx] = 7;
  }
  // 5) 살아 움직이는 번화가 랜드마크: 축제 깃발(교정·강변 출구 안내), 비둘기 공원 벤치, 은행잎 낙엽 카펫, 네온 자판기
  stampStructureKit(cityTsDowntown, downtownMap, "mc-ul-street-banner-flag", 20, 1);
  stampStructureKit(cityTsDowntown, downtownMap, "mc-ul-street-banner-flag", 32, 1);
  stampStructureKit(cityTsDowntown, downtownMap, "mc-ul-street-banner-flag", 46, 9);
  stampStructureKit(cityTsDowntown, downtownMap, "mc-ul-street-banner-flag", 46, 21);
  stampStructureKit(cityTsDowntown, downtownMap, "mc-ul-park-pigeon-bench", 5, 24);
  stampStructureKit(cityTsDowntown, downtownMap, "mc-ul-decal-ginkgo-carpet", 11, 23);
  stampStructureKit(cityTsDowntown, downtownMap, "mc-ul-decal-ginkgo-carpet", 4, 30);
  stampStructureKit(cityTsDowntown, downtownMap, "mc-ul-street-led-vending", 20, 8);
  const downtownRawStart = (downtownData.start as GridPoint | undefined) ?? { x: 24, y: 18 };
  const downtownStart = nearestPassable(project, downtownMap, downtownRawStart);
  const downtownReach = reachablePassableSet(project, downtownMap, downtownStart);

  // 번화가 건물 문 ↔ 카페 / 편의점 왕복 연결
  const cityBuildings = Array.isArray(downtownData.buildings)
    ? (downtownData.buildings as { name?: string; kind?: string; kit?: string; program?: string; access?: GridPoint[] }[])
    : [];
  const cafeBld = cityBuildings.find((b) => b.program === "cafe" || b.kind === "cafe" || (b.kit ?? "").includes("cafe"));
  const konbiniBld = cityBuildings.find((b) => b.program === "konbini" || b.kind === "conv" || (b.kit ?? "").includes("conv"));

  const cafeDoorAccess = cafeBld?.access?.[0]
    ? nearestPassable(project, downtownMap, cafeBld.access[0], { reachable: downtownReach })
    : nearestPassable(project, downtownMap, { x: 14, y: 18 }, { reachable: downtownReach });
  const konbiniDoorAccess = konbiniBld?.access?.[0]
    ? nearestPassable(project, downtownMap, konbiniBld.access[0], {
        reachable: downtownReach,
        reserved: new Set([`${cafeDoorAccess.x},${cafeDoorAccess.y}`]),
      })
    : nearestPassable(project, downtownMap, { x: 32, y: 18 }, {
        reachable: downtownReach,
        reserved: new Set([`${cafeDoorAccess.x},${cafeDoorAccess.y}`]),
      });

  // 번화가 상점 진입 이벤트는 빈 보도(`y=11`, 허공!)가 아니라 실제 건물 유리문 타일(`y=10`, 막힌 위층 타일) 위에 직접 올린다!
  // 퇴장 시에는 문 바로 앞 보도(`cafeDoorAccess` / `konbiniDoorAccess`)에 아래를 보며 안전 착지한다.
  const cafeDoorTile: GridPoint =
    cafeDoorAccess.y > 0 && (downtownMap.upperTiles[(cafeDoorAccess.y - 1) * downtownMap.width + cafeDoorAccess.x] ?? -1) >= 0
      ? { x: cafeDoorAccess.x, y: cafeDoorAccess.y - 1 }
      : cafeDoorAccess;
  const konbiniDoorTile: GridPoint =
    konbiniDoorAccess.y > 0 && (downtownMap.upperTiles[(konbiniDoorAccess.y - 1) * downtownMap.width + konbiniDoorAccess.x] ?? -1) >= 0
      ? { x: konbiniDoorAccess.x, y: konbiniDoorAccess.y - 1 }
      : konbiniDoorAccess;
  project.maps[FH_MAP.downtown]!.events.push(
    makeTransferEvent("fh_tr_dt_to_cafe", "카페 '커피공방' 들어가기", cafeDoorTile, FH_MAP.cafe, cafeEntry, "up", "action", false, "same"),
    makeTransferEvent("fh_tr_dt_to_konbini", "우리마트 들어가기", konbiniDoorTile, FH_MAP.konbini, konbiniEntry, "up", "action", false, "same"),
  );
  project.maps[FH_MAP.cafe]!.events.push(
    makeTransferEvent(
      "fh_tr_cafe_to_dt",
      "번화가로 나가기",
      cafeExit,
      FH_MAP.downtown,
      cafeDoorAccess,
      "down",
    ),
  );
  project.maps[FH_MAP.konbini]!.events.push(
    makeTransferEvent(
      "fh_tr_konbini_to_dt",
      "번화가로 나가기",
      konbiniExit,
      FH_MAP.downtown,
      konbiniDoorAccess,
      "down",
    ),
  );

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
  // 1) 강변 공원 정지 분수대(24232..24245) → 12프레임 8fps 실시간 물줄기 애니메이션 분수대(7737..7750)!
  upgradeStaticCityFountainToAnimated(riverparkMap);
  // 2) 10월 가을 강변공원 시즌 정합: 봄 벚꽃·정지 은행나무를 바람에 일렁이는 황금 은행나무(`mc-ul-tree-ginkgo-golden` 4f@3fps)로 통일!
  swapStructureKitTiles(cityTsRiver, riverparkMap, "mc-prop-blossom-a", "mc-ul-tree-ginkgo-golden");
  swapStructureKitTiles(cityTsRiver, riverparkMap, "mc-prop-blossom-b", "mc-ul-tree-ginkgo-golden");
  swapStructureKitTiles(cityTsRiver, riverparkMap, "mc-prop-ginkgo-a", "mc-ul-tree-ginkgo-golden");
  // 3) 강변 중앙 산책로 북쪽 잔디(x=16..19, y=10..11)의 가운데 가로등 하나를 정리하고,
  //    기타·마이크·앰프·축제 가랜드가 달린 실제 야외 축제 본무대(`mo2k-c20-festival-stage-s` 4×2)를 설치한다.
  riverparkMap.upperTiles[10 * riverparkMap.width + 18] = -1;
  riverparkMap.upperTiles[11 * riverparkMap.width + 18] = -1;
  stampStructureKit(cityTsRiver, riverparkMap, "mo2k-c20-festival-stage-s", 16, 10);
  // 4) 살아 움직이는 강변 축제 경관 (중앙 산책로 y=12..15 를 전혀 막지 않도록 공원 테라스·북쪽 잔디에 배치!):
  //    - 남동쪽 공원 테라스 비단잉어 수경 연못(`mc-ul-water-park-koi-pond` 3×2 @(28..30, 16..17), 4f@3.6fps)
  //    - 북쪽 잔디 위 무대 좌우 & 서쪽 진입부 축제 배너 깃발(`mc-ul-street-banner-flag` 1×3, 4f@4.2fps)
  //    - 무대 앞 머리위 청사초롱 줄장식(`mc-prop-kr-lantern-string` 3×1, 8f@6fps)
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
  const downtownReserved = new Set<string>([
    `${cafeDoorAccess.x},${cafeDoorAccess.y}`,
    `${konbiniDoorAccess.x},${konbiniDoorAccess.y}`,
  ]);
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
      // 빈 도로·횡단보도 출구 위에 떠다니는 노란 화살표(nearSparkle)를 띄우지 않는다 — 실제 축제 배너 깃발이 출구를 안내한다.
      map.events.push(
        makeTransferEvent(evId, name, pt, targetMapId, targetFor(pt), direction, "playerTouch", false),
      );
    }
  };

  pushTransferStrip(
    project.maps[FH_MAP.campusPlaza]!,
    "fh_tr_plaza_to_dt",
    "한빛역 앞 번화가로",
    plazaSouthStrip,
    plazaSouthGate,
    FH_MAP.downtown,
    () => downtownFromCampus,
    "down",
  );
  pushTransferStrip(
    project.maps[FH_MAP.downtown]!,
    "fh_tr_dt_to_plaza",
    "한빛고 교정으로",
    downtownNorthStrip,
    downtownNorthExit,
    FH_MAP.campusPlaza,
    () => plazaFromDowntown,
    "up",
  );
  pushTransferStrip(
    project.maps[FH_MAP.downtown]!,
    "fh_tr_dt_to_river",
    "한빛 강변 불꽃공원으로",
    downtownEastStrip,
    downtownRiverExit,
    FH_MAP.riverpark,
    () => riverparkEntry,
    "right",
  );
  pushTransferStrip(
    project.maps[FH_MAP.riverpark]!,
    "fh_tr_river_to_dt",
    "한빛역 앞 번화가로",
    riverparkWestStrip,
    riverparkExit,
    FH_MAP.downtown,
    () => downtownFromRiver,
    "left",
  );

  // ── H. 각 맵 NPC·상호작용 앵커 좌표 확정 (중복 없이 100% 통행 가능 · 기물 핫스팟은 실제 막힌 기물 칸 위에!) ──
  const pickUnique = (
    map: GameMap,
    reach: ReadonlySet<number>,
    used: Set<string>,
    hint: GridPoint,
  ): GridPoint => {
    const pt = nearestPassable(project, map, hint, { reachable: reach, reserved: used });
    used.add(`${pt.x},${pt.y}`);
    return pt;
  };
  const pickBlockedProp = (
    map: GameMap,
    reach: ReadonlySet<number>,
    used: Set<string>,
    hint: GridPoint,
  ): GridPoint => {
    const pt = nearestBlockedObject(project, map, reach, hint, { reserved: used });
    used.add(`${pt.x},${pt.y}`);
    return pt;
  };

  // 1) 본관 (`school-class-wing` 30×17) — 북서쪽 2학년 3반 교실(x=1..13, y=3..9) 안에 교실 이벤트 배치!
  const clsUsed = new Set<string>([
    `${classroomExit.x},${classroomExit.y}`,
    `${classroomEntry.x},${classroomEntry.y}`,
    `${mainHallStairsUp.x},${mainHallStairsUp.y}`,
    `${mainHallStairsLeft.x},${mainHallStairsLeft.y}`,
    `${mainHallStairsLanding.x},${mainHallStairsLanding.y}`,
  ]);
  const classroomStart = pickUnique(classroomMap, classroomReach, clsUsed, { x: 5, y: 8 });
  // 실제 교탁(`mc-ogv2-in-sc-teacher-desk` @(6,3)) 타일 위에 직접 배치!
  const classroomDesk = pickBlockedProp(classroomMap, classroomReach, clsUsed, { x: 6, y: 3 });
  const classroomMinjae = pickUnique(classroomMap, classroomReach, clsUsed, { x: 8, y: 8 });
  const classroomYunaEntry = pickUnique(classroomMap, classroomReach, clsUsed, { x: 7, y: 9 });

  // 2) 별관 (`school-cafeteria-club-wing` 32×15) — 북서쪽 축제 기획부실(x=1..7, y=3..8) 안에 부실 이벤트 배치!
  const clbUsed = new Set<string>([
    `${clubroomExit.x},${clubroomExit.y}`,
    `${clubroomEntry.x},${clubroomEntry.y}`,
  ]);
  const clubroomMeetingEntry = pickUnique(clubroomMap, clubroomReach, clbUsed, { x: 4, y: 6 });
  // 실제 화이트보드(`mc-ogv2-in-sc-whiteboard` @(5..6, 1..2)) 아래 막힌 타일 `(5,2)` 위에 직접 배치!
  const clubroomWhiteboard = pickBlockedProp(clubroomMap, clubroomReach, clbUsed, { x: 5, y: 2 });
  const clubroomYuna = pickUnique(clubroomMap, clubroomReach, clbUsed, { x: 3, y: 5 });
  const clubroomDohyun = pickUnique(clubroomMap, clubroomReach, clbUsed, { x: 6, y: 4 });
  const clubroomSora = pickUnique(clubroomMap, clubroomReach, clbUsed, { x: 6, y: 6 });
  const clubroomMinjae = pickUnique(clubroomMap, clubroomReach, clbUsed, { x: 2, y: 6 });

  // 부실 changeTile 장식: 북서쪽 기획부실 북쪽 벽면 코르크 포스터 보드(`mc-ogv2-in-mc-cork-board` @(2..3, 1..2))
  const posterX = 2;
  const posterY = 1;
  const clubroomPosterChanges: TileChangeSpec[] = [
    { mapId: FH_MAP.clubroom, layer: "upper", x: posterX, y: posterY, tile: 3608 },
    { mapId: FH_MAP.clubroom, layer: "upper", x: posterX + 1, y: posterY, tile: 3609 },
    { mapId: FH_MAP.clubroom, layer: "upper", x: posterX, y: posterY + 1, tile: 3610 },
    { mapId: FH_MAP.clubroom, layer: "upper", x: posterX + 1, y: posterY + 1, tile: 3611 },
  ];

  // 3) Campus Plaza
  const plzUsed = new Set<string>(plazaMap.events.map((e) => `${e.x},${e.y}`));
  plzUsed.add(`${plazaStart.x},${plazaStart.y}`);
  plzUsed.add(`${plazaSouthGate.x},${plazaSouthGate.y}`);
  const plazaCenterAnchor = mainClassDoor
    ? { x: Math.max(12, mainClassDoor.x - 4), y: mainClassDoor.y + 1 }
    : { x: plazaStart.x + 2, y: Math.max(15, plazaStart.y - 12) };
  // 스탬프한 실제 나무 학교 게시판(`mc-c-campus-notice-board` @(16..17, 23..24)) 아래 막힌 타일 `(16,24)` 위에 직접 배치!
  const plazaNotice = pickBlockedProp(plazaMap, plazaReach, plzUsed, { x: 16, y: 24 });
  const plazaYuna = pickUnique(plazaMap, plazaReach, plzUsed, { x: plazaCenterAnchor.x, y: plazaCenterAnchor.y });
  const plazaDohyun = pickUnique(plazaMap, plazaReach, plzUsed, { x: plazaCenterAnchor.x + 5, y: plazaCenterAnchor.y + 1 });
  const plazaSora = pickUnique(plazaMap, plazaReach, plzUsed, { x: plazaCenterAnchor.x - 4, y: plazaCenterAnchor.y + 1 });
  const plazaMinjae = pickUnique(plazaMap, plazaReach, plzUsed, { x: plazaStart.x + 1, y: Math.max(18, plazaStart.y - 9) });

  // 4) Rooftop
  const roofUsed = new Set<string>([
    `${rooftopExit.x},${rooftopExit.y}`,
    `${rooftopEntry.x},${rooftopEntry.y}`,
  ]);
  const rooftopGuitarSpot = pickUnique(rooftopMap, rooftopReach, roofUsed, { x: 8, y: 10 });
  // 실제 옥상 남쪽 철조망 난간(`mc-roof-fence-s` y=16) 타일 `(18,16)` 위에 직접 배치해 노을 아래 시가지를 내려다보며 조사!
  const rooftopFenceSpot = pickBlockedProp(rooftopMap, rooftopReach, roofUsed, { x: 18, y: 16 });
  const rooftopDohyun = pickUnique(rooftopMap, rooftopReach, roofUsed, { x: 10, y: 10 });
  const rooftopYuna = pickUnique(rooftopMap, rooftopReach, roofUsed, { x: 17, y: 10 });

  // 5) Downtown
  const dtUsed = new Set<string>(downtownMap.events.map((e) => `${e.x},${e.y}`));
  dtUsed.add(`${downtownStart.x},${downtownStart.y}`);
  const downtownSora = pickUnique(downtownMap, downtownReach, dtUsed, { x: konbiniDoorAccess.x + 2, y: konbiniDoorAccess.y + 1 });
  // 공원 북동쪽 탁 트인 산책로(뽑기 기계 뒤 오버행 회피!)
  const downtownMinjae = pickUnique(downtownMap, downtownReach, dtUsed, { x: 15, y: 24 });
  const downtownDohyun = pickUnique(downtownMap, downtownReach, dtUsed, { x: cafeDoorAccess.x - 2, y: cafeDoorAccess.y + 1 });

  // 6) Cafe
  const cafeUsed = new Set<string>([
    `${cafeExit.x},${cafeExit.y}`,
    `${cafeEntry.x},${cafeEntry.y}`,
  ]);
  // 실제 카페 쇼케이스·카운터(`mc-c-pastry-case` @(5..6, 5)) 타일 `(5,5)` 위에 직접 배치!
  const cafeCounter = pickBlockedProp(cafeMap, cafeReach, cafeUsed, { x: 5, y: 5 });
  const cafeYuna = pickUnique(cafeMap, cafeReach, cafeUsed, { x: Math.floor(cafeMap.width / 2) - 3, y: 7 });
  // 의자·화분 틈이 아닌 커피 테이블 바로 앞 탁 트인 통로 `(9, 8)` 배치
  const cafeDohyun = pickUnique(cafeMap, cafeReach, cafeUsed, { x: 9, y: 8 });

  // 7) Konbini
  const konUsed = new Set<string>([
    `${konbiniExit.x},${konbiniExit.y}`,
    `${konbiniEntry.x},${konbiniEntry.y}`,
  ]);
  // 실제 계산대 카운터(`mc-in-mci-counter-register` @(12..14, 9..10)) 앞쪽 막힌 타일 `(13,10)` 위에 직접 배치!
  const konbiniCounter = pickBlockedProp(konbiniMap, konbiniReach, konUsed, { x: 13, y: 10 });
  const konbiniSora = pickUnique(konbiniMap, konbiniReach, konUsed, { x: Math.floor(konbiniMap.width / 2) + 2, y: 6 });

  // 8) Riverpark (스탬프한 실제 축제 야외 본무대 `(16..19, 10..11)` 정면에 주연 4인을 반원으로 정렬)
  const rivUsed = new Set<string>([
    `${riverparkExit.x},${riverparkExit.y}`,
    `${riverparkEntry.x},${riverparkEntry.y}`,
  ]);
  // 실제 축제 본무대(`mo2k-c20-festival-stage-s` @(16..19, 10..11)) 중앙 계단 `(17,11)` 위에 직접 배치!
  const riverparkStage = pickBlockedProp(riverparkMap, riverparkReach, rivUsed, { x: 17, y: 11 });
  const riverparkYuna = pickUnique(riverparkMap, riverparkReach, rivUsed, { x: 15, y: 14 });
  const riverparkDohyun = pickUnique(riverparkMap, riverparkReach, rivUsed, { x: 21, y: 14 });
  const riverparkSora = pickUnique(riverparkMap, riverparkReach, rivUsed, { x: 16, y: 16 });
  const riverparkMinjae = pickUnique(riverparkMap, riverparkReach, rivUsed, { x: 20, y: 16 });

  // 강변공원 changeTile 장식: 일렁이는 야시장 포장마차 스트링 전구대(`mc-ul-street-pojang-lantern` 4f@3.5fps) + 공원 등불
  const cityTs = project.tilesets[MODERN_CITY_ID]!;
  const stallAnchor = { x: Math.min(riverparkMap.width - 4, 24), y: Math.min(riverparkMap.height - 4, 17) };
  const lampAnchor1 = { x: Math.max(4, 14), y: Math.min(riverparkMap.height - 4, 17) };
  const lampAnchor2 = { x: Math.min(riverparkMap.width - 4, 22), y: Math.min(riverparkMap.height - 4, 17) };
  const riverparkFestivalChanges: TileChangeSpec[] = [
    ...collectKitChangeTiles(cityTs, "mc-ul-street-pojang-lantern", FH_MAP.riverpark, stallAnchor.x, stallAnchor.y),
    ...collectKitChangeTiles(cityTs, "mc-prop-park-lamp-a", FH_MAP.riverpark, lampAnchor1.x, lampAnchor1.y),
    ...collectKitChangeTiles(cityTs, "mc-prop-park-lamp-a", FH_MAP.riverpark, lampAnchor2.x, lampAnchor2.y),
  ];

  // 시작 맵/시작 위치 지정
  project.startMapId = FH_MAP.classroom;
  project.startPos = { x: classroomStart.x, y: classroomStart.y };

  return {
    classroomStart,
    classroomExit,
    classroomDesk,
    classroomMinjae,
    classroomYunaEntry,
    mainHallStairsUp,
    mainHallStairsLanding,
    clubroomEntry,
    clubroomMeetingEntry,
    clubroomExit,
    clubroomWhiteboard,
    clubroomYuna,
    clubroomDohyun,
    clubroomSora,
    clubroomMinjae,
    clubroomPosterChanges,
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
    cafeEntry,
    cafeExit,
    cafeCounter,
    cafeYuna,
    cafeDohyun,
    konbiniEntry,
    konbiniExit,
    konbiniCounter,
    konbiniSora,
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
