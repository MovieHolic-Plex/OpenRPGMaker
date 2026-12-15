/**
 * 『첫사랑: 10년 전의 주파수』 맵 빌더 — 100% 현행 modern_city · modern_campus 에셋 전용.
 *
 * 구형 퇴역 jp_city 실내 오브젝트를 완전히 폐기하고,
 * - 거리: modern_city 한국 권역(region: "kr") mc-bgen-* 건물 + mc-ogv2-* 소품
 * - 실내(승강장·사무실·야근 사무실·편의점·옥상): modern_city 현행 비퇴역(active) 실내 사양
 * - 10년 전 성하고 방송실: modern_campus Carbon Medium ogv2 방송실 콘솔·ON AIR 벽면·그랜드피아노
 * 만으로 모든 9개 맵을 구축한다.
 */
import { normalizeAtmosphereEffects } from "@/project/atmosphere";
import { canMove, isPassable } from "@/project/collision";
import { carLaneCells } from "@/editor/tools/streetWalkersTool";
import type { GameMap, LightSource, Project } from "@/project/types";
import roomsJson from "./firstLoveRooms.json" with { type: "json" };

export type ExecTool = (name: string, args: Record<string, unknown>) => { data?: unknown };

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
  readonly platform: { readonly arrive: Cell; readonly exit: Cell; readonly exitOut: Cell; readonly jihu: Cell; readonly heroMeet: Cell };
  readonly street: {
    readonly officeDoor: Cell; readonly officeOut: Cell;
    readonly konbiniDoor: Cell; readonly konbiniOut: Cell;
    readonly subway: Cell; readonly subwayOut: Cell;
    readonly arrive: Cell;
    readonly otherExits: readonly { readonly n: number; readonly stair: Cell }[];
    readonly exitNo: number;
  };
  readonly office: {
    readonly elevator: Cell; readonly elevatorOut: Cell; readonly npcExit: Cell;
    readonly stairs: Cell; readonly stairsOut: Cell;
    readonly meetLead: Cell; readonly meetJihu: Cell;
    readonly heroDesk: Cell; readonly jihuDesk: Cell; readonly leadDesk: Cell;
    readonly pantry: Cell; readonly coffee: Cell; readonly meeting: Cell; readonly meetingSeat: Cell; readonly whiteboard: Cell;
    readonly meetSeats: readonly Cell[];
  };
  readonly rooftop: { readonly door: Cell; readonly doorOut: Cell; readonly rail: Cell; readonly railHero: Cell; readonly bench: Cell };
  readonly konbini: { readonly door: Cell; readonly doorOut: Cell; readonly npcExit: Cell; readonly cooler: Cell; readonly counter: Cell };
  readonly broadcast: { readonly start: Cell; readonly mailbox: Cell; readonly booth: Cell };
}

type RoomSpec = {
  tileset: "modern_city" | "modern_campus";
  name: string;
  plan: string[];
  floor: string;
  wall: string;
  zones?: unknown[];
  objects?: unknown[];
  start: [number, number];
};

const ROOMS = roomsJson as unknown as Record<"office" | "officePm" | "konbini" | "rooftop" | "platform" | "broadcast", RoomSpec>;

function buildRoom(exec: ExecTool, mapId: string, name: string, spec: RoomSpec): void {
  exec("build_hand_interior_room", {
    tileset: spec.tileset,
    mapId,
    name,
    plan: spec.plan,
    floor: spec.floor,
    wall: spec.wall,
    zones: spec.zones ?? [],
    objects: spec.objects ?? [],
    start: [{ x: spec.start[0], y: spec.start[1] }],
    links: [],
    replace: true,
  });
}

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

const light = (id: string, at: Cell, radius: number, color: string, intensity = 1): LightSource =>
  ({ id, at: { x: at.x, y: at.y }, radius, color, intensity });

export function buildFirstLoveMaps(project: Project, exec: ExecTool): FirstLoveAnchors {
  // ── 1) 현행 비퇴역 modern_city · modern_campus 실내 6개 구축 ───────────
  buildRoom(exec, FL_MAP.office, "스튜디오 늘봄 · 7층 사무실", ROOMS.office);
  buildRoom(exec, FL_MAP.officePm, "스튜디오 늘봄 · 금요일 밤", ROOMS.officePm);
  buildRoom(exec, FL_MAP.konbini, "회사 앞 편의점", ROOMS.konbini);
  buildRoom(exec, FL_MAP.rooftop, "늘봄 빌딩 옥상", ROOMS.rooftop);
  buildRoom(exec, FL_MAP.platformAm, "한결 플랫폼", ROOMS.platform);
  project.maps[FL_MAP.platformAm]!.name = "한결역 승강장 · 아침";
  buildRoom(exec, FL_MAP.broadcast, "성하고 방송실 · 10년 전", ROOMS.broadcast);

  // ── 2) 한국 도심 거리 (modern_city, region: "kr" → 비퇴역 mc-bgen-* + mc-ogv2-*) ─
  exec("create_map", { id: FL_MAP.street, name: "늘봄 빌딩 앞 거리", width: 50, height: 50, tilesetId: "modern_city" });
  const composed = exec("compose_modern_city_street", {
    mapId: FL_MAP.street,
    seed: 5,
    region: "kr",
    shops: ["conv", "cafe"],
    landmark: "office",
    subwayExits: 3,
    korean: true,
    replace: true,
  });
  const streetData = composed.data as {
    start: Cell;
    buildings: { kind: string; name?: string; kit?: string; doors: Cell[]; access: Cell[] }[];
    subwayExits: { n: number; stair: Cell; step: Cell }[];
    propList: { kit: string; x: number; y: number }[];
  };

  // 민간 차량만 남김
  const EMERGENCY_VEHICLES = new Set(["mc-veh-ambulance-a", "mc-veh-firetruck-b", "mc-veh-police-a"]);
  const civilOf = (v: string) => !EMERGENCY_VEHICLES.has(v) && !/scooter|moto|bike/.test(v);
  for (const route of project.maps[FL_MAP.street]?.transit?.routes ?? []) {
    const civil = route.vehicles.filter(civilOf);
    if (civil.length > 0) route.vehicles = civil;
  }

  // 늘봄 빌딩(오피스) & 편의점(가장 가까운 상업 건물) 선택
  const office = streetData.buildings.find((b) => b.kind === "office" || b.kind === "tower10" || /office|tower/i.test(b.kit ?? ""))
    ?? streetData.buildings[0];
  const near = (c: Cell) => (b: { access: Cell[] }) => Math.abs(b.access[0]!.x - c.x) + Math.abs(b.access[0]!.y - c.y);
  const convCandidates = streetData.buildings.filter((b) => b !== office && (b.kind === "conv" || b.kind === "commercial" || b.kind === "cafe" || /conv|mart|shop|cafe/i.test(b.kit ?? "")));
  const conv = office
    ? ([...convCandidates].sort((p, q) => near(office.access[0]!)(p) - near(office.access[0]!)(q))[0]
        ?? streetData.buildings.find((b) => b !== office))
    : undefined;
  if (!office || !conv) throw new Error("[first-love] 거리에 늘봄 빌딩·편의점이 없다");

  const exits = [...streetData.subwayExits].sort((p, q) => near(office.access[0]!)({ access: [q.step] }) - near(office.access[0]!)({ access: [p.step] }));
  const mainExit = exits[0];
  if (!mainExit) throw new Error("[first-love] 거리에 지하철 출구가 없다");

  const officeRoom = project.maps[FL_MAP.office]!;
  const officePm = project.maps[FL_MAP.officePm]!;
  const konbiniRoom = project.maps[FL_MAP.konbini]!;
  const roofRoom = project.maps[FL_MAP.rooftop]!;
  const platform = project.maps[FL_MAP.platformAm]!;
  const broadcast = project.maps[FL_MAP.broadcast]!;

  // 편의점·방송실은 2배 줌으로 꽉 차게 연출
  konbiniRoom.cameraZoom = 2;
  broadcast.cameraZoom = 2;

  const anchors: FirstLoveAnchors = {
    platform: {
      arrive: nearestFree(project, platform, { x: 11, y: 6 }),
      exit: nearestFree(project, platform, { x: 30, y: 5 }),
      exitOut: nearestFree(project, platform, { x: 30, y: 6 }),
      jihu: nearestFree(project, platform, { x: 24, y: 7 }),
      heroMeet: nearestFree(project, platform, { x: 23, y: 7 }),
    },
    street: {
      officeDoor: office.doors[0]!,
      officeOut: office.access[0]!,
      konbiniDoor: conv.doors[1] ?? conv.doors[0]!,
      konbiniOut: conv.access[1] ?? conv.access[0]!,
      subway: mainExit.stair,
      subwayOut: mainExit.step,
      arrive: mainExit.step,
      otherExits: exits.slice(1).map((e) => ({ n: e.n, stair: e.stair })),
      exitNo: mainExit.n,
    },
    office: {
      elevator: nearestFree(project, officeRoom, { x: 16, y: 4 }),
      elevatorOut: nearestFree(project, officeRoom, { x: 16, y: 5 }),
      npcExit: nearestFree(project, officeRoom, { x: 17, y: 4 }),
      stairs: nearestFree(project, officeRoom, { x: 12, y: 5 }),
      stairsOut: nearestFree(project, officeRoom, { x: 12, y: 6 }),
      meetLead: nearestFree(project, officeRoom, { x: 18, y: 5 }),
      meetJihu: nearestFree(project, officeRoom, { x: 17, y: 5 }),
      heroDesk: nearestFree(project, officeRoom, { x: 13, y: 11 }),
      jihuDesk: nearestFree(project, officeRoom, { x: 17, y: 11 }),
      leadDesk: nearestFree(project, officeRoom, { x: 21, y: 11 }),
      pantry: nearestFree(project, officeRoom, { x: 5, y: 5 }),
      coffee: nearestFree(project, officeRoom, { x: 5, y: 5 }),
      meeting: nearestFree(project, officeRoom, { x: 9, y: 14 }),
      meetingSeat: nearestFree(project, officeRoom, { x: 6, y: 14 }),
      meetSeats: [
        nearestFree(project, officeRoom, { x: 4, y: 14 }),
        nearestFree(project, officeRoom, { x: 6, y: 14 }),
        nearestFree(project, officeRoom, { x: 8, y: 14 }),
        nearestFree(project, officeRoom, { x: 5, y: 19 }),
        nearestFree(project, officeRoom, { x: 7, y: 19 }),
      ],
      whiteboard: nearestFree(project, officeRoom, { x: 21, y: 16 }),
    },
    rooftop: {
      door: nearestFree(project, roofRoom, { x: 3, y: 5 }),
      doorOut: nearestFree(project, roofRoom, { x: 3, y: 6 }),
      rail: nearestFree(project, roofRoom, { x: 13, y: 6 }),
      railHero: nearestFree(project, roofRoom, { x: 12, y: 6 }),
      bench: nearestFree(project, roofRoom, { x: 11, y: 11 }),
    },
    konbini: {
      door: nearestFree(project, konbiniRoom, { x: 9, y: 13 }),
      doorOut: nearestFree(project, konbiniRoom, { x: 9, y: 12 }),
      npcExit: nearestFree(project, konbiniRoom, { x: 10, y: 13 }),
      cooler: nearestFree(project, konbiniRoom, { x: 6, y: 5 }),
      counter: nearestFree(project, konbiniRoom, { x: 13, y: 7 }),
    },
    broadcast: {
      start: nearestFree(project, broadcast, { x: 10, y: 10 }),
      mailbox: nearestFree(project, broadcast, { x: 6, y: 9 }),
      booth: nearestFree(project, broadcast, { x: 9, y: 6 }),
    },
  };

  // ── 3) 야간·막차 맵 복제 및 조명·대기 효과 ─────────────────────────────
  const streetPm = cloneMap(project, FL_MAP.street, FL_MAP.streetPm, "늘봄 빌딩 앞 거리 · 밤");
  const platformPm = cloneMap(project, FL_MAP.platformAm, FL_MAP.platformPm, "한결역 승강장 · 막차");

  const lamps: LightSource[] = [];
  const streetLamps: Array<[number, number]> = streetData.propList.filter((p) => /lamp/.test(p.kit)).map((p) => [p.x, p.y + 1]);
  for (const [i, [x, y]] of streetLamps.entries()) lamps.push(light(`fl_lamp_${i}`, { x, y: y + 1 }, 2.3, "#ffd98a", 0.6));
  lamps.push(light("fl_subway", anchors.street.subway, 3, "#cfe4ff", 0.8));
  const kb = anchors.street.konbiniOut;
  lamps.push(
    light("fl_kb_front_l", { x: kb.x - 1, y: kb.y - 2 }, 2, "#effff6", 1),
    light("fl_kb_front_r", { x: kb.x + 2, y: kb.y - 2 }, 2, "#effff6", 1),
    light("fl_kb_spill", { x: kb.x, y: kb.y + 1 }, 2.6, "#fff0c4", 0.8),
  );
  streetPm.defaultLighting = { ambient: 0.72, color: "#0b1230", sources: lamps };
  streetPm.atmosphereEffects = normalizeAtmosphereEffects([{ kind: "rain", amount: 0.65, speed: 1.1, size: 1, opacity: 0.7 }]);

  officePm.defaultLighting = {
    ambient: 0.56,
    color: "#18183a",
    sources: [
      light("fl_desk_hero", anchors.office.heroDesk, 5, "#ffe6b8"),
      light("fl_desk_jihu", anchors.office.jihuDesk, 5, "#ffe6b8"),
      light("fl_pantry", anchors.office.pantry, 5, "#fff2d0"),
      light("fl_meeting", anchors.office.meetingSeat, 5, "#ffeecc", 0.8),
    ],
  };

  platformPm.defaultLighting = {
    ambient: 0.46,
    color: "#101836",
    sources: [
      light("fl_led_a", { x: 7, y: 3 }, 2.4, "#bfe0ff", 0.75),
      light("fl_led_b", { x: 17, y: 3 }, 2.4, "#bfe0ff", 0.75),
      light("fl_led_c", { x: 26, y: 3 }, 2.4, "#bfe0ff", 0.75),
      light("fl_vend_a", { x: 3, y: 4 }, 2.2, "#d9f4ff", 0.8),
    ],
  };

  konbiniRoom.defaultLighting = {
    ambient: 0.42,
    color: "#0f1a3c",
    sources: [
      light("fl_kb_a", { x: 6, y: 6 }, 7, "#f4fbff", 1),
      light("fl_kb_b", { x: 14, y: 6 }, 7, "#f4fbff", 1),
      light("fl_kb_door", anchors.konbini.doorOut, 5, "#f4fbff", 0.9),
      light("fl_kb_counter", anchors.konbini.counter, 4, "#ffe2a8", 0.75),
    ],
  };

  roofRoom.defaultLighting = { ambient: 0.08, color: "#ffd29a", sources: [] };
  roofRoom.atmosphereEffects = normalizeAtmosphereEffects([{ kind: "sunrays", amount: 0.5, speed: 0.4, size: 1, opacity: 0.5 }]);

  broadcast.defaultLighting = {
    ambient: 0.16,
    color: "#3a2818",
    sources: [
      light("fl_bc_booth", anchors.broadcast.booth, 5.5, "#ffdca8", 0.95),
      light("fl_bc_mail", anchors.broadcast.mailbox, 4.5, "#ffe6be", 0.8),
    ],
  };

  addStreetWalkers(project, exec, streetData, office, conv, exits);

  return anchors;
}

/**
 * 거리 행인 — 현행 char-gen-v2 ModernCity1~5 · ModernSchool1~4 칩만 사용(구형 Modern1~3 폐기).
 */
function addStreetWalkers(
  project: Project,
  exec: ExecTool,
  data: { propList: { kit: string; x: number; y: number }[] },
  office: { access: Cell[]; doors: Cell[] },
  conv: { access: Cell[]; doors: Cell[] },
  exits: readonly { n: number; stair: Cell; step: Cell }[],
): void {
  const street = project.maps[FL_MAP.street]!;
  const arrivals: Cell[] = [...exits.map((e) => e.step), ...office.access, ...conv.access];
  const lanesOf = new Map<string, Set<number>>();
  const free = (map: GameMap, c: Cell): Cell => {
    const lanes = lanesOf.get(map.id) ?? carLaneCells(project, map);
    lanesOf.set(map.id, lanes);
    const laneAvoid: Cell[] = [];
    for (let dy = -5; dy <= 5; dy++) {
      for (let dx = -5; dx <= 5; dx++) {
        const x = c.x + dx, y = c.y + dy;
        if (x >= 0 && y >= 0 && x < map.width && y < map.height && lanes.has(y * map.width + x)) laneAvoid.push({ x, y });
      }
    }
    return nearestFree(project, map, c, 6, [...arrivals, ...laneAvoid]);
  };

  const shelter = data.propList.find((p) => p.kit.includes("bus-shelter"));
  const city = (sheet: number, index: number) => ({ selectionId: `charset:tex_oprn_charset_modern_city${sheet}:${index}` });
  const school = (sheet: number, index: number) => ({ selectionId: `charset:tex_oprn_charset_modern_school${sheet}:${index}` });

  const SUIT_M = city(2, 2);       // mc-office-m01
  const SUIT_W = city(2, 6);       // mc-office-f01
  const TRENCH_M = city(2, 4);     // mc-office-m03
  const TRENCH_W = city(3, 1);     // mc-office-f04
  const CASUAL_M = city(1, 0);     // mc-casual-m01
  const CASUAL_W = city(1, 4);     // mc-casual-f01
  const STUDENT_M = school(1, 1);  // ms-boy-02
  const STUDENT_W = school(2, 3);  // ms-girl-02

  const tower = office.access[0]!, towerDoor = office.doors[1] ?? office.doors[0]!, konDoor = conv.doors[0]!;
  const W = street.width;
  const nWalk = tower.y, sWalk = Math.min(street.height - 6, nWalk + 10);
  const ex = (i: number) => exits[i] ?? exits[0]!;

  const morning = [
    { name: "출근하는 회사원", graphic: SUIT_M, speed: 4, stops: [{ ...free(street, { x: ex(0).step.x + 1, y: ex(0).step.y + 2 }) }, { ...free(street, { x: 31, y: sWalk }) }, { ...towerDoor, vanish: true, waitSec: 9 }, { ...free(street, { x: 31, y: sWalk }) }] },
    { name: "커피를 든 회사원", graphic: SUIT_W, speed: 3, stops: [{ ...free(street, { x: 27, y: nWalk + 1 }) }, { ...towerDoor, vanish: true, waitSec: 6 }, { ...free(street, { x: 30, y: nWalk }) }, { ...konDoor, vanish: true, waitSec: 5 }] },
    { name: "외근 중인 직장인", graphic: TRENCH_M, speed: 4, stops: [{ ...free(street, { x: ex(1).step.x + 2, y: ex(1).step.y + 1 }) }, { ...free(street, { x: W - 4, y: nWalk + 1 }) }, { ...free(street, { x: 3, y: nWalk + 1 }) }, { ...ex(1).stair, vanish: true, waitSec: 8 }] },
    ...(shelter ? [{ name: "정류장에서 기다리는 학생", graphic: STUDENT_W, speed: 2, stops: [{ ...free(street, { x: shelter.x + 1, y: shelter.y + 2 }), waitSec: 28, face: "up" as const }, { ...free(street, { x: 12, y: sWalk + 1 }) }, { ...ex(2).stair, vanish: true, waitSec: 10 }, { ...ex(2).step }] }] : []),
    { name: "등교하는 학생", graphic: STUDENT_M, speed: 3, stops: [{ ...free(street, { x: 4, y: sWalk + 1 }) }, { ...free(street, { x: 15, y: sWalk + 1 }) }, { ...free(street, { x: 4, y: sWalk + 1 }) }] },
    { name: "산책하는 시민", graphic: CASUAL_W, speed: 2, stops: [{ ...free(street, { x: 34, y: sWalk + 1 }) }, { ...free(street, { x: W - 4, y: sWalk + 1 }), waitSec: 4 }, { ...free(street, { x: 33, y: sWalk }) }] },
    { name: "통화하며 걷는 직장인", graphic: TRENCH_W, speed: 3, stops: [{ ...free(street, { x: 33, y: nWalk }) }, { ...free(street, { x: 44, y: nWalk + 1 }), waitSec: 3 }] },
  ];
  exec("add_street_walkers", { mapId: FL_MAP.street, walkers: morning, replace: true });

  const night = [
    { name: "퇴근하는 회사원", graphic: SUIT_M, speed: 3, stops: [{ ...free(project.maps[FL_MAP.streetPm]!, { x: 26, y: nWalk + 1 }) }, { ...ex(1).stair, vanish: true, waitSec: 10 }, { ...ex(1).step }, { ...free(project.maps[FL_MAP.streetPm]!, { x: 8, y: nWalk + 1 }) }] },
    { name: "늦게 퇴근하는 시민", graphic: CASUAL_M, speed: 2, stops: [{ ...free(project.maps[FL_MAP.streetPm]!, { x: 34, y: sWalk + 1 }) }, { ...free(project.maps[FL_MAP.streetPm]!, { x: W - 4, y: sWalk + 1 }), waitSec: 5 }, { ...free(project.maps[FL_MAP.streetPm]!, { x: 34, y: sWalk }) }] },
  ];
  exec("add_street_walkers", { mapId: FL_MAP.streetPm, walkers: night, replace: true });
}
