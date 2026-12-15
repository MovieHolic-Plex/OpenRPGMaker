/**
 * 『첫사랑』 맵 — 실내는 jp_city 손 도트 예제 평면(firstLoveRooms.json)을 build_hand_interior_room 으로,
 * 회사 앞 거리는 modern_city 거리 구성기로 짓는다(간판에 일본 글자가 없는 거리).
 *
 * 낮·밤은 같은 맵을 복사해 조명만 바꾼다(밤 거리·야근 사무실·막차 승강장). 같은 장소가 시간에 따라 바뀌는 것을
 * 같은 그림으로 보여 준다 — 새 그림은 그리지 않는다.
 *
 * 이 파일은 시각 담당(맵·배치)이 다듬는다. 이야기 쪽(firstLove.ts)은 아래 FL_MAP 의 id 와
 * FirstLoveAnchors 의 칸만 쓴다 — 배치를 바꿔도 앵커 계약(걸어서 닿는 바닥 칸)을 지키면 이야기는 그대로 돈다.
 */
import { normalizeAtmosphereEffects } from "@/project/atmosphere";
import { canMove, isPassable } from "@/project/collision";
import { carLaneCells } from "@/editor/tools/streetWalkersTool";
import { createJpCityTileset, JP_CITY_ID } from "@/project/defaults/jpCity";
import type { GameMap, LightSource, Project } from "@/project/types";
import roomsJson from "./firstLoveRooms.json" with { type: "json" };
import { clearMapCellForBackground } from "@/project/mapBackgroundVisibility";
import { mapBackgroundFromPanoramaSet } from "@/assets/oprnPanoramas";

export type ExecTool = (name: string, args: Record<string, unknown>) => { data?: unknown };

/** 금요일 밤 승강장: 켜면 막차가 들어온다 / 켜면 선 막차가 문을 닫고 떠난다. */
export const FL_TRAIN_CALL = "sw_fl_train_call";
export const FL_TRAIN_GO = "sw_fl_train_go";
export const FL_MAP = {
  platformAm: "fl_platform_am",
  platformPm: "fl_platform_pm",
  street: "fl_street",
  streetPm: "fl_street_pm",
  office: "fl_office",
  officePm: "fl_office_pm",
  officeFri: "fl_office_fri",
  rooftop: "fl_rooftop",
  konbini: "fl_konbini",
  broadcast: "fl_broadcast",
} as const;

export type Cell = { x: number; y: number };

export interface FirstLoveAnchors {
  /** 승강장: 내린 자리 · 계단(거리로) · 막차 장면의 지후 자리. */
  readonly platform: { readonly arrive: Cell; readonly exit: Cell; readonly exitOut: Cell; readonly jihu: Cell; readonly heroMeet: Cell };
  /** 거리: 회사 문 · 편의점 문 · 지하철 입구, 각 문 앞에서 다시 나오는 칸. */
  readonly street: {
    readonly officeDoor: Cell; readonly officeOut: Cell;
    readonly konbiniDoor: Cell; readonly konbiniOut: Cell;
    readonly subway: Cell; readonly subwayOut: Cell;
    readonly arrive: Cell;
    /** 다른 지하철 출구(번호·계단 칸) — 들어가지 않는 출구(「여긴 2번 출구다」). */
    readonly otherExits: readonly { readonly n: number; readonly stair: Cell }[];
    /** 서하가 나오는 출구 번호. */
    readonly exitNo: number;
  };
  /** 사무층: 엘리베이터(거리로) · 계단(옥상으로) · 서하 자리 · 지후 자리 · 팀장 자리 · 탕비실 · 회의실. */
  readonly office: {
    readonly elevator: Cell; readonly elevatorOut: Cell; readonly npcExit: Cell;
    readonly stairs: Cell; readonly stairsOut: Cell;
    /** 엘리베이터 앞 첫 만남 자리(팀장·지후) — 트인 바닥. */
    readonly meetLead: Cell; readonly meetJihu: Cell;
    readonly heroDesk: Cell; readonly jihuDesk: Cell; readonly leadDesk: Cell;
    /** 탕비실 — pantry 는 커피 머신 앞 바닥, coffee 는 머신 칸(카운터 왼쪽 반, 김이 오르는 자리). */
    readonly pantry: Cell; readonly coffee: Cell; readonly meeting: Cell; readonly meetingSeat: Cell; readonly whiteboard: Cell;
    /** 회의 탁자 둘레의 빈 바닥 다섯 칸(서하·고객·팀장·지후·민호). */
    readonly meetSeats: readonly Cell[];
  };
  readonly rooftop: { readonly door: Cell; readonly doorOut: Cell; readonly rail: Cell; readonly railHero: Cell; readonly bench: Cell };
  readonly konbini: { readonly door: Cell; readonly doorOut: Cell; readonly npcExit: Cell; readonly cooler: Cell; readonly counter: Cell };
  readonly broadcast: { readonly start: Cell; readonly mailbox: Cell; readonly booth: Cell };
}

type RoomSpec = {
  name: string; plan: string[]; floor: string; wall: string; zones?: unknown[]; objects?: unknown[]; tables?: unknown[]; goods?: unknown[];
  rooms?: unknown[]; narrow?: unknown[]; exitWidth?: number; start: [number, number];
  /** 옥상: 난간 너머로 보이는 도시(칸 번호 줄 — 쉼표로 이은 숫자 줄들). */
  view?: { w: number; h: number; lower: string[]; upper: string[]; upper2: string[] };
};
const ROOMS = roomsJson as unknown as Record<"office" | "konbini" | "rooftop" | "platform" | "broadcast", RoomSpec>;

function buildRoom(exec: ExecTool, mapId: string, name: string, spec: RoomSpec): void {
  exec("build_hand_interior_room", {
    tileset: JP_CITY_ID, mapId, name, plan: spec.plan, floor: spec.floor, wall: spec.wall,
    zones: spec.zones ?? [], objects: spec.objects ?? [], tables: spec.tables ?? [], goods: spec.goods ?? [],
    ...(spec.exitWidth ? { exitWidth: spec.exitWidth } : {}),
    start: [{ x: spec.start[0], y: spec.start[1] }], links: [], replace: true,
  });
}

/** origin 에서 가장 가까운, 걸어 들어갈 수 있는 빈 칸(이벤트 없는 칸). */
/**
 * 지나갈 수는 있지만 위층(★) 그림이 늘 인물 위에 그려지는 칸(의자 등받이·수관·차양) — 거기 세운 인물은 그림에 덮인다.
 * 밟고 오르는 계단 칸은 렌더러가 인물 아래에 그리므로 뺀다(characterDepth isWalkableStairTile 과 같은 규칙).
 * 수요일 밤 지후가 의자 칸(★)에 서서 의자가 몸 위로 그려졌다(VQA r22).
 */
export function drawnOverActor(project: Project, map: GameMap, x: number, y: number): boolean {
  const tileset = project.tilesets?.[map.tilesetId];
  const tile = (map as { upperTiles?: readonly number[] }).upperTiles?.[y * map.width + x];
  if (!tileset || tile === undefined || tile < 0 || tileset.priority?.[tile] !== "upper") return false;
  const tags = tileset.tileMeta?.[tile]?.tags ?? [];
  return !tags.some((tag) => /stair/i.test(tag) || tag.includes("계단") || tag.includes("사다리") || /^foot-dy:/.test(tag));
}

export function nearestFree(project: Project, map: GameMap, origin: Cell, maxR = 8, avoid: readonly Cell[] = [], allowCovered = false): Cell {
  for (let r = 0; r <= maxR; r++) {
    for (let dy = -r; dy <= r; dy++) {
      for (let dx = -r; dx <= r; dx++) {
        if (Math.max(Math.abs(dx), Math.abs(dy)) !== r) continue;
        const x = origin.x + dx, y = origin.y + dy;
        if (x < 1 || y < 1 || x >= map.width - 1 || y >= map.height - 1) continue;
        if (!isPassable(project, map, x, y)) continue;
        if (!allowCovered && drawnOverActor(project, map, x, y)) continue;
        if (map.events.some((e) => e.x === x && e.y === y)) continue;
        if (avoid.some((c) => c.x === x && c.y === y)) continue;
        const open = (["up", "down", "left", "right"] as const).some((d) => {
          const nx = x + (d === "left" ? -1 : d === "right" ? 1 : 0), ny = y + (d === "up" ? -1 : d === "down" ? 1 : 0);
          return canMove(project, map, x, y, nx, ny);
        });
        if (open) return { x, y };
      }
    }
  }
  throw new Error(`[first-love] ${map.id}: (${origin.x},${origin.y}) 근처에 빈 칸이 없다`);
}

function cloneMap(project: Project, fromId: string, toId: string, name: string): GameMap {
  const src = project.maps[fromId];
  if (!src) throw new Error(`[first-love] 복사할 맵 없음: ${fromId}`);
  const copy = structuredClone(src);
  copy.id = toId;
  copy.name = name;
  copy.events = [];
  project.maps[toId] = copy;
  return copy;
}

function light(id: string, at: Cell, radius: number, color: string, intensity = 0.9): LightSource {
  return { id, at: { x: at.x, y: at.y }, radius, color, intensity };
}


/**
 * 맵 폭이 화면(30칸)보다 좁으면 카메라 둘레가 검다(옥상 24칸 = 화면 20% 검정, 전체 VQA 축 1). 왼쪽 left·오른쪽 right 칸을 덧대고
 * 모든 칸 배열·이벤트를 left 만큼 민다. 덧댄 칸은 pick(y, side) 가 고른 원래 열을 그대로 복사한다.
 */
function padMapX(map: GameMap, left: number, right: number, pick: (y: number, side: "left" | "right") => number): void {
  const W = map.width, H = map.height, NW = W + left + right;
  const bag = map as unknown as Record<string, unknown>;
  for (const [key, value] of Object.entries(bag)) {
    if (!Array.isArray(value) || value.length !== W * H || !value.every((v) => v === null || typeof v === "number")) continue;
    const src = value as number[];
    const out = new Array<number>(NW * H);
    for (let y = 0; y < H; y++) {
      for (let x = 0; x < NW; x++) {
        const sx = x < left ? pick(y, "left") : x >= left + W ? pick(y, "right") : x - left;
        out[y * NW + x] = src[y * W + sx]!;
      }
    }
    bag[key] = out;
  }
  map.width = NW;
  for (const e of map.events) e.x += left;
}

/** 맵 아래에 bottom 줄을 덧댄다(덧댄 줄 = pick(y) 가 고른 원래 줄의 복사). 좌표는 그대로다. */
function padMapBottom(map: GameMap, bottom: number, pick: (y: number) => number): void {
  const W = map.width, H = map.height, NH = H + bottom;
  const bag = map as unknown as Record<string, unknown>;
  for (const [key, value] of Object.entries(bag)) {
    if (!Array.isArray(value) || value.length !== W * H || !value.every((v) => v === null || typeof v === "number")) continue;
    const src = value as number[];
    const out = src.slice();
    for (let y = H; y < NH; y++) {
      const sy = pick(y);
      for (let x = 0; x < W; x++) out.push(src[sy * W + x]!);
    }
    bag[key] = out;
  }
  map.height = NH;
}

/** 옥상 한 판 = 위 18줄 도시 풍경 + 아래 옥상(24×12). 난간 줄의 y. */
const ROOF_FENCE_Y = 18;
const ROOF_PAD = 3;
// 사무층(34x20)·편의점·방송실(30x17)은 원래 방을 더 큰 평면 가운데에 놓았다 — 카메라가 맵 밖(검정)을 비추지 않게.
export function buildFirstLoveMaps(project: Project, exec: ExecTool): FirstLoveAnchors {
  project.tilesets[JP_CITY_ID] = createJpCityTileset();

  // ── 실내 (jp_city 손 도트) ──
  buildRoom(exec, FL_MAP.office, "스튜디오 늘봄 · 7층 사무실", ROOMS.office);
  buildRoom(exec, FL_MAP.konbini, "회사 앞 편의점", ROOMS.konbini);
  buildRoom(exec, FL_MAP.rooftop, "늘봄 빌딩 옥상", ROOMS.rooftop);
  // 도구가 맵 이름에서 「승강장」 같은 낱말을 보면 평면을 버리고 무작위 씨앗의 역 구성으로 바꾼다 — 짓는 동안은 낱말 없는 이름으로 짓고 뒤에 이름을 붙인다.
  buildRoom(exec, FL_MAP.platformAm, "한결 플랫폼", ROOMS.platform);
  project.maps[FL_MAP.platformAm]!.name = "한결역 승강장 · 아침";
  // 승강장은 선로 아래가 바로 바깥이다 — 화면(17칸)보다 낮으면 아래가 검은 둘레로 남는다. 어두운 천장 줄을 덧대 화면 높이를 채운다.
  {
    const pl = project.maps[FL_MAP.platformAm]!, h0 = pl.height, pad = Math.max(0, 17 - h0);
    if (pad > 0) {
      padMapBottom(pl, pad, () => h0 - 1);
      for (let y = h0; y < h0 + pad; y++) for (let x = 0; x < pl.width; x++) clearMapCellForBackground(pl, y * pl.width + x);
    }
  }
  buildRoom(exec, FL_MAP.broadcast, "성하고 방송실 · 10년 전", ROOMS.broadcast);

  // ── 거리 (modern_city 구성기) ──
  // 사용자 2026-10-24: 「거리를 50×50 정도의 한국 업무 지구로 — 높은 빌딩, 지하철 출구가 여럿, 오가는 사람」.
  // 늘봄 빌딩 = 랜드마크 유리 오피스 타워(가장 넓은 블록 가운데). 지하철 출구 셋(번호 표지 1·2·3), 보도 점자 블록·가로수 보호판·한글 입간판.
  exec("create_map", { id: FL_MAP.street, name: "늘봄 빌딩 앞 거리", width: 50, height: 50, tilesetId: "modern_city" });
  const composed = exec("compose_modern_city_street", { mapId: FL_MAP.street, seed: 5, shops: ["conv", "cafe"], landmark: "tower10", subwayExits: 3, korean: true, replace: true });
  const streetData = composed.data as {
    start: Cell;
    buildings: { kind: string; doors: Cell[]; access: Cell[] }[];
    subwayExits: { n: number; stair: Cell; step: Cell }[];
    propList: { kit: string; x: number; y: number }[];
  };
  // 퇴근길 사무가 거리에 소방차·구급차·경찰차가 도는 것은 이야기와 맞지 않는다 — 민간 차량만 남긴다(데모 전용 후처리).
  const EMERGENCY_VEHICLES = new Set(["mc-veh-ambulance-a", "mc-veh-firetruck-b", "mc-veh-police-a"]);
  // 오토바이·스쿠터도 뺀다(사용자 r2 「돌아다니는 오토바이」). 승용차·택시·버스·트럭만 다닌다.
  const civilOf = (v: string) => !EMERGENCY_VEHICLES.has(v) && !/scooter|moto|bike/.test(v);
  for (const id of [FL_MAP.street, FL_MAP.streetPm]) for (const route of project.maps[id]?.transit?.routes ?? []) {
    const civil = route.vehicles.filter(civilOf);
    if (civil.length > 0) route.vehicles = civil;
  }
  // 늘봄 빌딩 = 랜드마크 타워(buildings[0]). 편의점은 타워에서 가장 가까운 것.
  const office = streetData.buildings[0]?.kind === "tower10" ? streetData.buildings[0] : undefined;
  const near = (c: Cell) => (b: { access: Cell[] }) => Math.abs(b.access[0]!.x - c.x) + Math.abs(b.access[0]!.y - c.y);
  const conv = office ? [...streetData.buildings.filter((b) => b.kind === "conv")].sort((p, q) => near(office.access[0]!)(p) - near(office.access[0]!)(q))[0] : undefined;
  if (!office || !conv) throw new Error("[first-love] 거리에 늘봄 빌딩(타워)·편의점이 없다");
  // 지하철 출구: 서하가 내리는 출구 = 타워에서 가장 먼 출구(큰길을 건너 걸어오게), 나머지는 다른 출구. 계단 칸은 막혀 있고(그림), 바로 아래가 나오는 칸.
  const exits = [...streetData.subwayExits].sort((p, q) => near(office.access[0]!)({ access: [q.step] }) - near(office.access[0]!)({ access: [p.step] }));
  const mainExit = exits[0];
  if (!mainExit) throw new Error("[first-love] 거리에 지하철 출구가 없다");
  const subway: Cell = mainExit.stair;
  const subwayStep: Cell = mainExit.step;

  const officeRoom = project.maps[FL_MAP.office]!;
  const konbiniRoom = project.maps[FL_MAP.konbini]!;
  const roofRoom = project.maps[FL_MAP.rooftop]!;
  const platform = project.maps[FL_MAP.platformAm]!;
  // 편집기 예제 가게는 바깥(옆 벽돌 띠·앞 보도 두 줄)까지 그려져 있다 — 실내 장면에서는 «상자 속 상자»로 읽혔다(VQA r25).
  // 앞면(문·유리 두 줄)까지만 남기고 옆 세 열과 보도 세 줄(화분 줄 포함)은 비운다(실내 둘레는 어둠). 비운 칸은 아무도 밟지 않는다(문은 앞면 칸).
  for (let y = 0; y < konbiniRoom.height; y++) for (let x = 0; x < konbiniRoom.width; x++) {
    if (x <= 2 || x >= konbiniRoom.width - 3 || y >= konbiniRoom.height - 3) clearMapCellForBackground(konbiniRoom, y * konbiniRoom.width + x);
  }
  // r7 블라인드 3차(S3): 그려진 부분이 20×16칸뿐이라 1배면 화면의 37% 가 검다 — 방의 기본 배율을 2 로 둔다(입장 장면의 panTo 가 가게 가운데를 잡는다).
  konbiniRoom.cameraZoom = 2;
  // 옥상(24칸)을 화면 폭 30칸으로: 옥상 줄은 바깥 벽 열을 복사한다. 아래 옥상 좌표는 모두 +ROOF_PAD.
  padMapX(roofRoom, ROOF_PAD, ROOF_PAD, (_y, side) => (side === "left" ? 0 : 23));
  // 난간 너머는 하늘이다 — 같은 크기의 길·벤치·우체통(땅에서 본 거리)을 그리면 옥상이 1층 광장으로 읽힌다(VQA r10).
  // 난간 위 줄을 모두 비우고 맑은 낮 하늘 배경(빈 칸에도 보이기)을 깐다.
  for (let i = 0; i < ROOF_FENCE_Y * roofRoom.width; i++) clearMapCellForBackground(roofRoom, i);
  // 덧댄 옆 열도 하늘로 — 검은 난간 벽을 4칸씩 늘리면 검은 띠로 읽힌다(VQA r10). 맨 아래 두 줄(건물 앞면)만 이어 붙인 그대로 둔다.
  for (let y = ROOF_FENCE_Y; y < roofRoom.height - 2; y++) {
    for (let k = 0; k < ROOF_PAD; k++) {
      clearMapCellForBackground(roofRoom, y * roofRoom.width + k);
      clearMapCellForBackground(roofRoom, y * roofRoom.width + roofRoom.width - 1 - k);
    }
  }
  // 둘레 빌딩 숲(VQA r22: 하늘만 두르면 옥상이 공중에 뜬 상자로 읽혔다) — 옆 빈 칸과 난간 위로 이웃 빌딩이 보인다.
  roofRoom.background = mapBackgroundFromPanoramaSet("oprn-sky-day-city");
  // 난간 너머 빌딩 숲(사용자 2026-10-30 「옥상 하늘이 이상」): 예전엔 거리 맵을 1/4 로 줄인 띠를 하늘에 깔았는데, 도착 화면에서는
  // 옥상 바닥 뒤에 숨어 있다가 대사 창이 카메라를 들어 올리면 띠만 제자리에 남아 하늘 한가운데 떴다(구름 아래 거리·그 아래 다시 하늘).
  // 이제 세트의 먼 빌딩·가까운 빌딩 실루엣을 난간 바로 뒤에 앉힌다(offsetY). 세로로 반복하지 않는 층은 맵에 붙어 다니므로
  // (playSceneMapBackground pinY) 카메라가 움직여도 빌딩 밑동은 늘 난간 뒤에 있다.
  // 도착 화면(문 앞 칸)에서 난간 윗줄은 화면 위에서 46px(논리 480×270) — 표지 그림(720×270 으로 덮기) 기준으로 먼 빌딩은 60, 가까운 빌딩은 130 올린다.
  {
    const bg = roofRoom.background;
    if (bg) {
      roofRoom.background = {
        ...bg,
        layers: (bg.layers ?? []).map((layer) => layer.imageId.endsWith("-city-far") ? { ...layer, offsetY: -60 }
          : layer.imageId.endsWith("-city-near") ? { ...layer, offsetY: -130 } : layer),
      };
    }
  }
  // 옥상 양옆의 검은 벽 열(원래 맵 바깥벽)과 덧댄 하늘 열이 «하늘에 뜬 액자»로 읽혔다(VQA r25·r26). 옥상 바닥과 철망 난간을
  // 화면 양 끝까지 이어 «화면 밖으로 이어지는 넓은 옥상»으로 만든다 — 같은 줄의 빈 바닥 칸·난간 칸 그림을 그대로 복사한다.
  {
    const W = roofRoom.width, H = roofRoom.height;
    const copyCell = (from: number, to: number): void => {
      roofRoom.lowerTiles[to] = roofRoom.lowerTiles[from]!;
      roofRoom.upperTiles[to] = roofRoom.upperTiles[from]!;
      if (roofRoom.lowerOverlayTiles) roofRoom.lowerOverlayTiles[to] = roofRoom.lowerOverlayTiles[from]!;
      if (roofRoom.upperOverlayTiles) roofRoom.upperOverlayTiles[to] = roofRoom.upperOverlayTiles[from]!;
      if (roofRoom.shadowBits) roofRoom.shadowBits[to] = 0;
    };
    const edgeCols = [...Array.from({ length: ROOF_PAD + 1 }, (_, k) => k), ...Array.from({ length: ROOF_PAD + 1 }, (_, k) => W - 1 - k)];
    for (let y = ROOF_FENCE_Y; y < H - 2; y++) {
      // 같은 줄 가운데 쪽에서 위층 그림이 없는 칸(난간 줄은 난간 칸)을 고른다.
      let src = -1;
      for (let x = ROOF_PAD + 7; x < W - ROOF_PAD - 1 && src < 0; x++) {
        const i = y * W + x;
        if (y === ROOF_FENCE_Y ? roofRoom.upperTiles[i]! >= 0 || !isPassable(project, roofRoom, x, y) : roofRoom.upperTiles[i]! < 0 && isPassable(project, roofRoom, x, y)) src = i;
      }
      if (src >= 0) { for (const x of edgeCols) copyCell(src, y * W + x); continue; }
      // 바닥 칸이 없는 줄(난간 아래 턱·건물 앞면 윗단)은 원래 맵의 바깥 열을 그대로 늘린다 — 비워 두면 그 줄 양 끝에
      // 하늘이 비쳐 옥상 아래 모서리에 하늘색 조각이 떴다(사용자 2026-10-30 「옥상 하늘이 이상」).
      for (const x of edgeCols) copyCell(y * W + (x < W / 2 ? ROOF_PAD : W - 1 - ROOF_PAD), y * W + x);
    }
  }
  const broadcast = project.maps[FL_MAP.broadcast]!;
  // 방송실도 편의점처럼 2배 줌으로 채워 검은 여백 속 상자 느낌을 없앤다(풀 도트 감성 어드벤처 리부트).
  broadcast.cameraZoom = 2;

  // 사무층 좌표(예제 office-floor 평면 기준): 위 큰 방 = 자리, 아래 왼쪽 = 회의실, 가운데 = 탕비실, 계단실, 엘리베이터 홀.
  const anchors: FirstLoveAnchors = {
    platform: {
      // 내린 자리: 아침 승강장 가운데쯤 — 한 화면에 노란 점자 끝선과 선로가 같이 보인다(끝선은 아래 두 줄).
      arrive: nearestFree(project, platform, { x: 14, y: 8 }),
      // 나가는 계단은 승강장 동쪽 끝 북쪽 벽에 박혀 있다(나무 계단 2칸 폭 그림, 그림 칸을 밟을 수 있다) — 왼 칸이 계단 칸, 바로 아래가 나오는 칸.
      // 사용자 r2: 「승강장이 작고 답답하다」 — 50칸 길이 승강장(양 끝 벽까지 보인다)·선로 두 줄. 계단은 동쪽 끝.
      exit: { x: 46, y: 3 }, exitOut: { x: 46, y: 4 },
      // 막차 장면의 지후는 계단(동쪽 끝) 가까이, 서는 열차의 머리 칸 문 앞 탑승 표시(x 37) 바로 위.
      // 옛 자리(x≈25)는 계단에서 23칸이라 서하가 텅 빈 승강장을 한참 걸었고(VQA r25), 문 가운데와도 반 칸 어긋났다.
      // 열차 몸은 x 10~39(정류장 머리 x=39, 길이 30), 문 가운데는 그림 기준 x≈11.8·15.0·18.1·…·38.1.
      jihu: nearestFree(project, platform, { x: 37, y: 8 }),
      heroMeet: nearestFree(project, platform, { x: 36, y: 8 }),
    },
    street: {
      // 문 칸 = 건물 정면의 문 그림 칸(막혀 있다 — 부딪히면 이동이 발동한다), 나오는 칸 = 그 바로 아래(바깥) 접근칸.
      officeDoor: office.doors[0]!, officeOut: office.access[0]!,
      konbiniDoor: conv.doors[1] ?? conv.doors[0]!, konbiniOut: conv.access[1] ?? conv.access[0]!,
      subway, subwayOut: subwayStep,
      // 내린 사람은 계단 바로 아래 칸(나오는 칸)에 선다 — 문 그림에 붙어 아래를 본다.
      arrive: subwayStep,
      otherExits: exits.slice(1).map((e) => ({ n: e.n, stair: e.stair })),
      exitNo: mainExit.n,
    },
    office: {
      // 엘리베이터·계단 그림은 북쪽 벽면에 박혀 있고 그림 칸 자체를 밟을 수 있다 — 문 칸 = 그림 칸, 나오는 칸 = 바로 아래(안쪽) 칸.
      elevator: { x: 16, y: 3 }, elevatorOut: { x: 16, y: 4 }, npcExit: { x: 21, y: 3 },
      // 계단(옥상으로)은 엘리베이터 홀 옆 계단실 자리(사용자 r2: 사무실 한가운데 벽의 계단이 어색하다) — 바로 아래 칸이 바닥.
      stairs: { x: 12, y: 3 }, stairsOut: { x: 12, y: 4 },
      // 엘리베이터 앞 첫 만남: 서하는 elevatorOut, 팀장은 두 칸 아래(트인 사무실 쪽), 지후는 그 옆 — 전부 석재 로비 바닥 위, 벽·엘리베이터 그림에 안 가린다.
      // 사용자 r2: 「대화를 너무 멀리서 한다」 — 팀장은 서하 바로 오른쪽(같은 줄, 한 칸), 민호는 바로 왼쪽, 지후는 두 칸 앞에서 서하를 마주 본다.
      // 위아래로 붙어 서면 3/4 시점에서 그림이 겹치므로(VQA r14) 바로 앞 칸은 비운다.
      // r7: 지후가 서하 두 칸 «아래»(16,6)에 서면 배율 2 재회 장면이 지후 뒤통수만 찍었다 — 지후는 같은 줄 한 칸 띄운 옆(18,4)에서
      // 서쪽을 보고, 팀장은 그 사이 아래(17,5)로 물러난다(서하와 한 칸 안, 위아래 한 열 아님). 경고 scene-talk-stacked.
      // 한 줄 더 아래(17,6)는 선택창 밑이라 팀장 머리만 창 위로 삐져나왔다(블라인드 1차) — 선택창 위(셋째 줄)에 둔다.
      // r7 블라인드 4차(M1): 세 리뷰어가 «줄 선 무리»로 읽었다 — 서하(16,4) 옆 줄(y4)에 민호·지후까지 셋이 한 줄이었고 팀장(17,5)은 대각선이라 빈 칸을 봤다.
      // ∩ 대형: 핵심 둘(서하·지후)만 y4 에서 한 칸 사이로 마주 서고, 팀장(18,5)·민호(15,5)는 한 줄 앞(카메라 쪽) 바깥에서 안쪽을 본다. 같은 열은 없다.
      meetLead: { x: 18, y: 5 }, meetJihu: { x: 17, y: 4 },
      // 한 팀 책상 무리(3열 6자리) 옆에 서하·지후, 팀장 책상은 그 동쪽.
      heroDesk: nearestFree(project, officeRoom, { x: 13, y: 9 }),
      jihuDesk: nearestFree(project, officeRoom, { x: 17, y: 9 }),
      leadDesk: nearestFree(project, officeRoom, { x: 20, y: 10 }),
      pantry: nearestFree(project, officeRoom, { x: 5, y: 4 }),
      coffee: { x: 5, y: 3 },
      // 회의실: 유리문(10,12) 바로 안쪽이 meeting, 탁자(4×2) 둘레의 빈 바닥 다섯 칸이 meetSeats(의자·탁자 위가 아니다).
      meeting: nearestFree(project, officeRoom, { x: 10, y: 14 }),
      // 발표 배치(VQA r4 M3): 발표자 둘은 탁자 동쪽 끝에 나란히 서서 서쪽(탁자)을 본다 — 한 열로 쌓이지 않는다.
      // 본부장은 유리문 가까운 북쪽 의자(6,16), 민호는 남쪽 의자(5,19)에 앉고, 팀장은 서쪽 끝(3,17)에 선다.
      // 금요일 발표(VQA r14 M: 발표자 둘이 위아래로 겹쳐 섰다): 발표자 서하·지후는 탁자 동쪽 끝 북쪽 줄(y16)에 나란히 서서
      // 아래를 보고, 본부장·팀장·민호는 남쪽 줄(y19)에 나란히 서서 위를 본다. 아무도 위아래로 붙어 서지 않고, 모두 x≥7 이라 왼쪽 흉상에 가리지 않는다.
      // 금요일 발표(VQA r21·r22: 다섯이 탁자 옆 2×3 덩어리로 섰다): 발표자 서하·지후는 탁자 북쪽 양 끝(4,16)·(7,16)에 서서 아래를 보고,
      // 듣는 셋(팀장·민호·본부장)은 탁자 남쪽 의자(4·5·6,19)에 앉아 위를 본다 — 탁자를 사이에 둔 맞은편 3칸(scene-talk-far 의 탁자 건너편).
      meetingSeat: { x: 4, y: 16 },
      // 본부장은 탁자 서쪽 머리(3,17)에 서서 탁자 쪽(동)을 본다 — 남쪽 의자에 팀원과 어깨를 붙여 앉히면 손님이 팀원 줄에 끼어 보였다(VQA r23).
      // r27: 지후는 발표자 줄(북쪽, 의자 없는 칸)이 아니라 남쪽 의자 줄 끝 의자(6,19)에 앉는다 — 빈 의자 둘 사이에 선 사람으로 읽혔다.
      meetSeats: [{ x: 4, y: 16 }, { x: 6, y: 19 }, { x: 5, y: 19 }, { x: 4, y: 19 }, { x: 3, y: 17 }],
      whiteboard: nearestFree(project, officeRoom, { x: 23, y: 10 }),
    },
    rooftop: {
      // 탑옥(계단탑) 철문 그림은 북쪽 벽면에 박혀 있다(두 칸 높이, 막힘 — 부딪히면 이동) — door = 문 그림 맨 아랫칸, doorOut = 그 바로 아래(안쪽) 바닥 칸.
      door: { x: ROOF_PAD + 3, y: ROOF_FENCE_Y + 3 }, doorOut: nearestFree(project, roofRoom, { x: ROOF_PAD + 3, y: ROOF_FENCE_Y + 4 }),
      // 난간(철망 펜스) 바로 아래 줄 가운데 — 북쪽을 보고 선다. 옆 칸은 서하 자리.
      rail: nearestFree(project, roofRoom, { x: ROOF_PAD + 14, y: ROOF_FENCE_Y + 1 }), railHero: nearestFree(project, roofRoom, { x: ROOF_PAD + 13, y: ROOF_FENCE_Y + 1 }),
      bench: nearestFree(project, roofRoom, { x: ROOF_PAD + 11, y: ROOF_FENCE_Y + 8 }),
    },
    konbini: {
      // 자동문 그림 두 칸(12,14)(13,14)이 남쪽 벽 틈에 박혀 있고 밟을 수 있다 — 왼 칸이 문 칸, 오른 칸이 점원·손님이 사라지는 문 칸, 나오는 칸 = 바로 위(안쪽) 칸.
      door: { x: 12, y: 14 }, doorOut: { x: 12, y: 13 }, npcExit: { x: 13, y: 14 },
      // 음료 쿨러(북쪽 벽, 두 줄 높이) 바로 앞 통로 칸 — 양옆이 비어 있다. 계산대는 점원 쪽(계산대 줄 뒤).
      cooler: nearestFree(project, konbiniRoom, { x: 7, y: 7 }), counter: nearestFree(project, konbiniRoom, { x: 17, y: 8 }),
    },
    broadcast: {
      // 방송실(왼쪽 위, 흡음벽) 문(11,9)에서 복도로 나오는 세로 한 줄(x=11)이 비어 있다 — 부스 칸에서 문을 지나 복도 아래까지 곧장 걸어 내려온다.
      start: nearestFree(project, broadcast, { x: 16, y: 13 }),
      mailbox: nearestFree(project, broadcast, { x: 13, y: 13 }),
      booth: nearestFree(project, broadcast, { x: 11, y: 5 }),
    },
  };

  // ── 낮·밤 복사 ──
  const streetPm = cloneMap(project, FL_MAP.street, FL_MAP.streetPm, "늘봄 빌딩 앞 거리 · 밤");
  // (옛 48×36 거리는 편의점 문 앞이 맵 맨 아래라 아래로 네 줄을 덧댔다(VQA r22). 50×50 거리는 편의점이 북쪽 띠라 덧대지 않는다.)
  const officePm = cloneMap(project, FL_MAP.office, FL_MAP.officePm, "스튜디오 늘봄 · 야근");
  const officeFri = cloneMap(project, FL_MAP.office, FL_MAP.officeFri, "스튜디오 늘봄 · 금요일");
  // 금요일 회의실은 사무층 맨 아래(y 13~20)라 카메라가 맵 끝에 걸려 다섯 사람이 흉상·대화창 사이에 끼었다(VQA r10).
  // 바깥 채움 두 줄(맨 아래 두 줄 무늬)을 FRI_PAD 줄 더 덧대 카메라가 회의실을 화면 위쪽에 둘 수 있게 한다 — 덧댄 줄은 대화창 뒤다.
  const FRI_PAD = 3, friH = officeFri.height;
  padMapBottom(officeFri, FRI_PAD, (y) => friH - 2 + ((y - friH) % 2));
  // 덧댄 줄은 빈 칸(맵 밖과 같은 어둠)이다 — 바깥벽 무늬를 되풀이하면 대화창이 없을 때 빈 띠가 화면 1/3을 채웠다(VQA r12).
  for (let y = friH; y < friH + FRI_PAD; y++) for (let x = 0; x < officeFri.width; x++) clearMapCellForBackground(officeFri, y * officeFri.width + x);
  // 회의실 탁자 북쪽의 빈 의자 둘을 걷어 낸다 — 발표자(서하·본부장)는 서 있고 듣는 셋은 남쪽 의자에 앉으므로 북쪽 의자는 늘 비어
  // «다들 서 있는데 의자는 비었다»로 읽혔고(VQA r29), 서하가 회의실을 나갈 때 그 의자 위로 걸었다. 탁자(y 17) 위 줄의 의자 그림만 지운다.
  {
    const up = (officeFri as { upperTiles?: number[] }).upperTiles;
    const chairTop = up?.[15 * officeFri.width + 5];
    if (up && chairTop !== undefined && chairTop >= 0) {
      const chairIds = new Set([chairTop, up[16 * officeFri.width + 5]!]);
      for (let y = 13; y < 17; y++) for (let x = 1; x < 12; x++) if (chairIds.has(up[y * officeFri.width + x]!)) up[y * officeFri.width + x] = -1;
    }
  }
  const platformPm = cloneMap(project, FL_MAP.platformAm, FL_MAP.platformPm, "한결역 승강장 · 막차");

  // 밤 거리: 푸른 어둠 + 실제 가로등(3칸 기둥의 머리 높이)·공원 가로등·간판 빛.
  // 좌표는 거리 맵(modern_city, 시드 5)에 찍힌 mc-prop-lamp-a 기둥 윗칸 + 1 이다.
  const lamps: LightSource[] = [];
  // 가로등 = 구성기가 찍은 가로등·공원 가로등 키트(3칸 기둥) 윗칸 + 1 — 거리 배치가 바뀌어도 기둥을 따라간다.
  const streetLamps: Array<[number, number]> = streetData.propList.filter((p) => /lamp/.test(p.kit)).map((p) => [p.x, p.y + 1]);
  // 반지름 5 는 화면 밖 가로등의 빛 웅덩이가 잔디·지붕까지 번져 «광원 없는 빛»으로 읽혔다(VQA r25) — 기둥 둘레만 밝힌다.
  // 빛은 기둥 발치(밑칸)에 작게 — 기둥 가운데에 반지름 3.5 로 두면 둥근 웅덩이가 지붕·잔디까지 번져 «아무 데나 뜬 빛»이었다(VQA r30 중대).
  for (const [i, [x, y]] of streetLamps.entries()) lamps.push(light(`fl_lamp_${i}`, { x, y: y + 1 }, 2.3, "#ffd98a", 0.6));
  // 가게 문 앞 웅덩이는 뺐다 — 가로등 없는 데 뜬 원반으로 읽혔다(VQA r30). 불 켜진 가게는 편의점 하나다(아래 fl_kb_*).
  // 불 켜진 창(VQA r22: 「밤거리가 밤으로 덜 읽힌다」) — 건물마다 문 위 막힌 덩어리(건물 그림)를 찾아 앞면 아래 두 줄에
  // 한 칸 건너 작은 따뜻한 빛을 둔다. 모든 창이 켜지지 않게 칸 좌표로 정한 절반만(같은 맵이면 늘 같은 창).
  for (const [i, b] of streetData.buildings.entries()) {
    const d = b.doors[0] ?? b.access[0];
    // 편의점은 문 앞 가게 불빛(fl_kb_spill)이 맡는다 — 낮은 건물이라 «앞면 아래 세 줄»이 지붕에 걸려 지붕 위에 불이 떴다(VQA r25).
    if (!d || b.kind === "conv") continue;
    const seen = new Set<string>(), queue: Cell[] = [{ x: d.x, y: d.y - 1 }];
    const cells: Cell[] = [];
    while (queue.length && cells.length < 400) {
      const c = queue.pop()!; const k = `${c.x},${c.y}`;
      if (seen.has(k) || c.x < 0 || c.y < 0 || c.x >= streetPm.width || c.y >= streetPm.height) continue;
      seen.add(k);
      if (Math.abs(c.x - d.x) > 8 || d.y - c.y > 14 || c.y > d.y) continue;
      if (isPassable(project, streetPm, c.x, c.y) && !(c.x === d.x && c.y === d.y)) continue;
      cells.push(c);
      queue.push({ x: c.x + 1, y: c.y }, { x: c.x - 1, y: c.y }, { x: c.x, y: c.y - 1 }, { x: c.x, y: c.y + 1 });
    }
    if (cells.length < 6) continue;
    const minX = Math.min(...cells.map((c) => c.x)), maxX = Math.max(...cells.map((c) => c.x));
    const bottom = Math.max(...cells.map((c) => c.y));
    // 낮은 건물은 앞면이 두세 줄뿐이라 아래 세 줄에 지붕이 섞인다 — 키 큰 건물(여섯 줄 넘게)만 창에 불을 켠다.
    if (bottom - Math.min(...cells.map((c) => c.y)) < 6) continue;
    for (let y = bottom - 3; y <= bottom - 1; y++) for (let x = minX + 1; x < maxX; x += 2) {
      if (x === d.x || !cells.some((c) => c.x === x && c.y === y) || ((x * 7 + y * 3 + i) % 3 === 0)) continue;
      lamps.push(light(`fl_win_${i}_${x}_${y}`, { x, y }, 0.7, "#ffc86e", 0.7)); // 창 한 칸만(1.1 은 창들이 뭉쳐 앞면에 얼룩, r30)
    }
  }
  lamps.push(light("fl_subway", anchors.street.subway, 3, "#cfe4ff", 0.8));
  // 편의점 문 앞 보도로 새어 나오는 따뜻한 가게 불빛(밤에 들르는 곳이 한눈에 읽히게).
  // 편의점: 가게 앞면(유리창)을 환하게 — «편의점 불빛이 환하다»에 창이 어두웠다(VQA r30). 문 위 두 줄(앞면 유리) 양옆에 흰 빛,
  // 문 앞 보도에 작은 웅덩이 하나.
  const kb = anchors.street.konbiniOut;
  lamps.push(
    light("fl_kb_front_l", { x: kb.x - 1, y: kb.y - 2 }, 2, "#effff6", 1),
    light("fl_kb_front_r", { x: kb.x + 2, y: kb.y - 2 }, 2, "#effff6", 1),
    light("fl_kb_spill", { x: kb.x, y: kb.y + 1 }, 2.6, "#fff0c4", 0.8),
  );
  streetPm.defaultLighting = { ambient: 0.74, color: "#0b1230", sources: lamps };
  officePm.defaultLighting = {
    // 야근 밤: 너무 어두우면 인물이 안 읽힌다(VQA r3) — 어둠은 한 단계 줄이고 책상·탕비실·회의 자리 불을 넓힌다.
    // 밤 10시대 사무실이 낮과 같은 밝기로 읽혔다(VQA r16) — 한 단계 더 어둡게, 책상 불은 그대로.
    // 0.42 도 «낮 사무실»로 읽혔다(r4 블라인드) — 0.58 까지, 책상·탕비실 불은 그대로 남긴다.
    ambient: 0.58, color: "#18183a",
    sources: [
      light("fl_desk_hero", anchors.office.heroDesk, 5, "#ffe6b8"), light("fl_desk_jihu", anchors.office.jihuDesk, 5, "#ffe6b8"),
      light("fl_pantry", anchors.office.pantry, 5, "#fff2d0"), light("fl_meeting", anchors.office.meetingSeat, 5, "#ffeecc", 0.8),
    ],
  };
  platformPm.defaultLighting = {
    // 지하 승강장은 형광등으로 고르게 밝다 — 바닥의 큰 빛 웅덩이 사이가 구름 그림자처럼 얼룩졌다(VQA r16). 고른 밤색만 얇게 깔고 간판 불만 둔다.
    // 아침 승강장과 같은 밝기로 읽혔다(VQA r23) — 막차 시간의 푸른 밤색을 한 단계 더(얼룩이 생기지 않게 큰 빛은 더하지 않는다).
    // 0.32 도 «아침과 같은 밝은 승강장»으로 읽혔다(VQA r31) — 막차 밤색을 0.46 까지.
    ambient: 0.46, color: "#101836",
    // 승강장에는 가로등이 없다 — 실제로 빛나는 것(발차 LED 판·자판기·매표기·벽시계·역명 간판)만 켠다.
    sources: [
      // 둥근 빛 웅덩이 여럿이 바닥에 겹쳐 «지하에 비스듬히 드는 햇살»처럼 읽혔다(VQA r34) — 역명 간판 불(바닥 한가운데 줄)을 빼고,
      // 발차 LED·자판기·매표기는 그 기계 둘레만 작게 밝힌다.
      light("fl_led_a", { x: 10, y: 3 }, 2.2, "#bfe0ff", 0.7), light("fl_led_b", { x: 24, y: 3 }, 2.2, "#bfe0ff", 0.7), light("fl_led_c", { x: 38, y: 3 }, 2.2, "#bfe0ff", 0.7),
      light("fl_vend_a", { x: 2, y: 4 }, 2, "#d9f4ff", 0.8), light("fl_vend_b", { x: 4, y: 4 }, 2, "#d9f4ff", 0.8),
      light("fl_kiosk", { x: 19, y: 4 }, 2.2, "#fff0c8", 0.7),
    ],
  };
  // 편의점은 밤에만 들른다 — 바깥 광장은 어두운 밤, 가게 안은 형광등이 켜진 밝은 바닥. 거리의 어두운 조명을 물려받지 않게 따로 건다.
  konbiniRoom.defaultLighting = {
    ambient: 0.5, color: "#0f1a3c",
    sources: [
      light("fl_kb_a", { x: 8, y: 7 }, 7, "#f4fbff", 1), light("fl_kb_b", { x: 16, y: 7 }, 7, "#f4fbff", 1),
      light("fl_kb_c", { x: 8, y: 11 }, 7, "#f4fbff", 1), light("fl_kb_d", { x: 16, y: 11 }, 7, "#f4fbff", 1),
      light("fl_kb_door", { x: 12, y: 13 }, 5, "#f4fbff", 0.9),
      // 계산대 쪽은 따뜻한 온장고·커피 불빛.
      light("fl_kb_counter", anchors.konbini.counter, 4, "#ffe2a8", 0.7),
      // 문 앞 보도에 새어 나오는 가게 불빛(희미하게).
      light("fl_kb_glow", { x: 12, y: 16 }, 4, "#dfeeff", 0.45),
    ],
  };
  roofRoom.defaultLighting = { ambient: 0.06, color: "#ffd9a8", sources: [] };
  roofRoom.atmosphereEffects = normalizeAtmosphereEffects([{ kind: "sunrays", amount: 0.5, speed: 0.4, size: 1, opacity: 0.5 }]);
  // 행인 도구(exec)는 프로젝트 맵 객체를 새로 만든다 — 위 조명·대기 효과를 잡아 둔 맵 참조에 쓴 뒤에 부른다. 앞에서 부르면
  // 야근 사무실·막차 승강장·편의점·옥상 조명이 끊긴 옛 객체에 써져 사라졌다(r3 리뷰: 수요일 밤 사무실이 낮처럼 밝다).
  addStreetWalkers(project, exec, streetData, office, conv, exits);

  // 도구 실행(exec)은 프로젝트 맵 객체를 새로 만들 수 있다 — 위에서 잡아 둔 맵 참조(조명 등)가 끊기지 않게 맨 끝에 둔다(VQA r10: 밤거리 조명 사라짐).
  // 열차가 실제로 들어와 서고 떠난다(VQA r8: 「열차가 들어오고 있습니다」 안내만 있고 열차가 없다).
  // 탈것 도구는 1층 jp-subway-track(2줄) 선로를 찾는다 — 방 키트가 노란 끝선 바로 아래 그린 가까운 선로 두 줄(y 11·12)을
  // 같은 계열의 그 선로 칸으로 바꾼다. 열차가 승강장 끝에 붙어 서고, 대화창(y192~) 위로 몸이 보인다. 맨 아래 두 줄은 건너편 선로 그대로.
  const TRACK_TOP = 8597, TRACK_BOTTOM = 8598, NEAR_TRACK_Y = 11;
  for (const id of [FL_MAP.platformAm, FL_MAP.platformPm]) {
    const m = project.maps[id]!;
    for (let x = 0; x < m.width; x++) {
      m.lowerTiles[NEAR_TRACK_Y * m.width + x] = TRACK_TOP;
      m.lowerTiles[(NEAR_TRACK_Y + 1) * m.width + x] = TRACK_BOTTOM;
      if (m.upperTiles) { m.upperTiles[NEAR_TRACK_Y * m.width + x] = -1; m.upperTiles[(NEAR_TRACK_Y + 1) * m.width + x] = -1; }
    }
  }
  for (const id of [FL_MAP.platformAm, FL_MAP.platformPm]) {
    try {
      // 막차(밤)는 두 사람(x 36·37) 바로 앞에 선다 — 가운데 25 면 몸이 10~39 라 열차가 두 사람 왼쪽 옆에 섰다(r4 검수).
      exec("set_map_transit", { mapId: id, auto: { subway: { vehicle: "jp-subway", name: "한결선", stopName: "한결역", headwaySec: 50, waitSec: 10, centerX: id === FL_MAP.platformPm ? 37 : 25 } } });
    } catch (error) {
      console.warn(`[first-love] ${id} 열차를 깔지 못했다: ${(error as Error).message}`);
    }
    // 건너편 선로 — 승강장 아래가 검은 허공으로 끝나지 않게 선로를 한 벌 더 깐다(열차는 안 다닌다). 탈것 도구가 선로 띠를 찾은 뒤에 칠한다
    // (두 벌이 붙어 있으면 도구가 4줄 띠를 선로로 못 읽는다). 선로 칸은 막힘이라 걸을 수 있는 고립 바닥이 되지 않는다.
    const m = project.maps[id]!;
    // 맨 아래 두 줄(덧댄 줄)도 선로를 한 벌 더 — 그대로 두면 화면 아래 1/5이 검은 띠였다(VQA r20).
    for (const ty of [NEAR_TRACK_Y + 2, NEAR_TRACK_Y + 4]) {
      if (ty + 1 >= m.height) continue;
      for (let x = 0; x < m.width; x++) {
        m.lowerTiles[ty * m.width + x] = TRACK_TOP;
        m.lowerTiles[(ty + 1) * m.width + x] = TRACK_BOTTOM;
        if (m.upperTiles) { m.upperTiles[ty * m.width + x] = -1; m.upperTiles[(ty + 1) * m.width + x] = -1; }
      }
    }
  }
  // 금요일 밤 막차는 장면이 부른다 — 대화 도중 아무 열차나 드나들면 「지후가 탈 열차가 지후를 두고 떠난다」(VQA r17).
  // 안내 방송에서 FL_TRAIN_CALL 을 켜면 한 대가 들어와 서고, 지후가 탄 뒤 FL_TRAIN_GO 를 켜야 문을 닫고 떠난다.
  // 들어오는 열차가 맵 밖 먼 데서 출발하면 부른 뒤 10초 넘게 빈 선로를 보게 된다 — 머리가 맵 왼쪽 끝 바로 밖에서 출발하게 경로 앞을 자른다
  // (정류장 번호도 같은 만큼 당긴다). 건너편 선로(반대 방향)는 이 장면에서 끈다 — 대화 중 다른 열차가 지나가지 않게.
  const pmRoutes = project.maps[FL_MAP.platformPm]?.transit?.routes ?? [];
  pmRoutes.forEach((route) => {
    const head = route.path[0];
    // 승강장 바로 앞 선로(위 두 줄, 머리 행 y=11)를 동쪽으로 달리는 노선만 막차다.
    if (!head || head.y !== 11 || route.path.length < 2 || route.path[1]!.y !== head.y || route.path[1]!.x <= head.x) { route.enabled = false; return; }
    const cut = Math.max(0, -1 - head.x);
    route.path[0] = { x: head.x + cut, y: head.y };
    for (const stop of route.stops ?? []) { stop.index -= cut; stop.departSwitch = FL_TRAIN_GO; }
    route.callSwitch = FL_TRAIN_CALL;
    route.headwaySec = 600;
    route.speed = 8;
  });
  return anchors;
}

/**
 * 거리 행인(사용자 2026-10-24: 「사람들이 돌아다녔으면」) — add_street_walkers(조수도 쓰는 일반 도구)로 놓는다.
 * 아침: 출근 인파(지하철 출구 → 횡단보도 → 타워·카페), 정류장에서 기다리는 사람, 출구로 들어갔다 나오는 사람, 보도를 오가는 사람.
 * 밤: 퇴근길 몇 명(더 적고 느리게). 빠르기는 사람마다 다르다. 그림은 현대 인물 칩(Actor/People 바탕, charset-actor 하네스) 중 주인공 넷이 아닌 칸.
 */
function addStreetWalkers(project: Project, exec: ExecTool, data: { propList: { kit: string; x: number; y: number }[] },
  office: { access: Cell[]; doors: Cell[] }, conv: { access: Cell[]; doors: Cell[] }, exits: readonly { n: number; stair: Cell; step: Cell }[]): void {
  const street = project.maps[FL_MAP.street]!;
  // 서하가 들어서는 칸(출구·회사·편의점 나오는 칸)에는 행인을 세우지 않는다.
  const arrivals: Cell[] = [...exits.map((e) => e.step), ...office.access, ...conv.access];
  // 들를 곳은 보도·횡단보도 칸만 — 도구가 차도 칸을 거절한다(add_street_walkers 와 같은 판정 carLaneCells).
  const lanesOf = new Map<string, Set<number>>();
  const free = (map: GameMap, c: Cell): Cell => {
    const lanes = lanesOf.get(map.id) ?? carLaneCells(project, map);
    lanesOf.set(map.id, lanes);
    const laneAvoid: Cell[] = [];
    for (let dy = -5; dy <= 5; dy++) for (let dx = -5; dx <= 5; dx++) {
      const x = c.x + dx, y = c.y + dy;
      if (x >= 0 && y >= 0 && x < map.width && y < map.height && lanes.has(y * map.width + x)) laneAvoid.push({ x, y });
    }
    return nearestFree(project, map, c, 5, [...arrivals, ...laneAvoid]);
  };
  const shelter = data.propList.find((p) => p.kit.startsWith("mc-prop-bus-shelter"));
  const sel = (sheet: number, index: number) => ({ selectionId: `charset:tex_oprn_charset_modern${sheet}:${index}` });
  const SUIT_M = sel(3, 0), SUIT_W = sel(3, 2), STUDENT_M = sel(1, 1), STUDENT_W = sel(1, 4), CASUAL_M = sel(2, 3), CASUAL_W = sel(2, 4), CASUAL_W2 = sel(2, 5), STUDENT_W2 = sel(1, 7);
  // 들어가는 사람은 문 그림 칸(막힌 칸)에서 사라진다 — 접근칸에서 사라지면 투명한 채 서하의 길을 막는다.
  const tower = office.access[0]!, towerDoor = office.doors[1] ?? office.doors[0]!, konDoor = conv.doors[0]!;
  const W = street.width;
  // 가로 도로 두 줄의 보도: 북쪽 보도 바깥 줄 = 접근칸 줄(타워·편의점 앞), 남쪽 보도.
  const nWalk = tower.y, sWalk = nWalk + 10;
  const ex = (i: number) => exits[i] ?? exits[0]!;
  // 시작 자리는 서하가 내리는 칸(첫 출구 나오는 칸)을 피한다 — 그 칸에서 시작한 행인과 서하가 한 칸에 겹쳐 서하가 못 움직였다(VQA r39).
  const morning = [
    // 출근: 먼 출구에서 나와 큰길을 건너 타워 앞까지, 들어가서(사라졌다가) 다시 나와 출구로 돌아간다.
    // 첫 장면 부딪힘 횡단보도(21열)는 비워 둔다 — 남쪽 큰길 건널목(35줄)과 동쪽 건널목(30열)으로 돌아 건넌다.
    // 보도만 걷게 된 뒤(차도 질러가기 금지) 22열로 건너던 사람이 부딪힘 건널목을 타서 정지 화면에 끼었다(op5).
    { name: "출근하는 회사원", graphic: SUIT_M, speed: 4, stops: [{ ...free(street, { x: ex(0).step.x + 1, y: ex(0).step.y + 2 }) }, { ...free(street, { x: 31, y: sWalk + 11 }) }, { ...free(street, { x: 31, y: sWalk }) }, { ...towerDoor, vanish: true, waitSec: 9 }, { ...free(street, { x: 31, y: sWalk }) }] },
    { name: "커피를 든 회사원", graphic: SUIT_W, speed: 3, stops: [{ ...free(street, { x: 27, y: nWalk + 1 }) }, { ...towerDoor, vanish: true, waitSec: 6 }, { ...free(street, { x: 30, y: nWalk }) }, { ...konDoor, vanish: true, waitSec: 5 }] },
    { name: "바쁜 직장인", graphic: CASUAL_M, speed: 5, stops: [{ ...free(street, { x: ex(1).step.x + 2, y: ex(1).step.y + 1 }) }, { ...free(street, { x: W - 3, y: nWalk + 1 }) }, { ...free(street, { x: 2, y: nWalk + 1 }) }, { ...ex(1).stair, vanish: true, waitSec: 8 }] },
    // 정류장: 쉘터 앞에서 버스 쪽(위, 차도)을 보고 한참 기다렸다가 다른 데로.
    ...(shelter ? [{ name: "정류장에서 기다리는 학생", graphic: STUDENT_W, speed: 2, stops: [{ ...free(street, { x: shelter.x + 1, y: shelter.y + 2 }), waitSec: 28, face: "up" as const }, { ...free(street, { x: 12, y: sWalk + 1 }) }, { ...ex(2).stair, vanish: true, waitSec: 10 }, { ...ex(2).step }] }] : []),
    // 첫 장면 부딪힘 자리(얼룩말 발치 20~21열)를 피해 15열로 건넌다 — 19열로 건너던 학생이 정지 화면에 끼어들었다(VQA op4).
    { name: "가방을 멘 학생", graphic: STUDENT_M, speed: 3, stops: [{ ...free(street, { x: 4, y: sWalk + 1 }) }, { ...free(street, { x: 15, y: sWalk + 1 }) }, { ...free(street, { x: 15, y: sWalk + 12 }), waitSec: 2 }, { ...free(street, { x: 4, y: sWalk + 11 }) }] },
    { name: "산책하는 사람", graphic: CASUAL_W, speed: 2, stops: [{ ...free(street, { x: 34, y: sWalk + 1 }) }, { ...free(street, { x: W - 3, y: sWalk + 1 }), waitSec: 4 }, { ...free(street, { x: 33, y: sWalk }) }] },
    { name: "통화하며 걷는 회사원", graphic: SUIT_W, speed: 3, stops: [{ ...free(street, { x: 33, y: nWalk }) }, { ...free(street, { x: 33, y: nWalk + 11 }) }, { ...free(street, { x: 45, y: nWalk + 10 }), waitSec: 3 }, { ...free(street, { x: 45, y: nWalk + 1 }) }] },
    // 서하가 내리는 출구(ex 0)로는 드나들지 않는다 — 나오는 칸이 하나뿐이라 서하가 서 있으면 행인이 옆에서 기다리며 길을 막았다(VQA r39).
    { name: "출구로 내려가는 사람", graphic: CASUAL_W2, speed: 4, stops: [{ ...free(street, { x: 8, y: nWalk + 1 }) }, { ...ex(2).stair, vanish: true, waitSec: 12 }, { ...ex(2).step }, { ...free(street, { x: 14, y: sWalk + 11 }) }] },
  ];
  exec("add_street_walkers", { mapId: FL_MAP.street, walkers: morning, replace: true });
  const night = [
    { name: "퇴근하는 회사원", graphic: SUIT_M, speed: 3, stops: [{ ...free(project.maps[FL_MAP.streetPm]!, { x: 26, y: nWalk + 1 }) }, { ...ex(1).stair, vanish: true, waitSec: 10 }, { ...ex(1).step }, { ...free(project.maps[FL_MAP.streetPm]!, { x: 8, y: nWalk + 1 }) }] },
    { name: "늦게 퇴근하는 사람", graphic: STUDENT_W2, speed: 2, stops: [{ ...free(project.maps[FL_MAP.streetPm]!, { x: 34, y: sWalk + 1 }) }, { ...free(project.maps[FL_MAP.streetPm]!, { x: W - 3, y: sWalk + 1 }), waitSec: 5 }, { ...free(project.maps[FL_MAP.streetPm]!, { x: 34, y: sWalk }) }] },
    ...(shelter ? [{ name: "정류장의 늦은 퇴근객", graphic: CASUAL_M, speed: 2, stops: [{ ...free(project.maps[FL_MAP.streetPm]!, { x: shelter.x + 1, y: shelter.y + 2 }), waitSec: 40, face: "up" as const }, { ...free(project.maps[FL_MAP.streetPm]!, { x: 44, y: sWalk + 1 }) }] }] : []),
  ];
  exec("add_street_walkers", { mapId: FL_MAP.streetPm, walkers: night, replace: true });
}
