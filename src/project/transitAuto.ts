// project/transitAuto.ts
// 맵의 길 그림에서 탈것 노선을 뽑는다 — 「이 마을에 차 다니게 해 줘」를 칸 좌표 없이 처리하는 순수 계산.
//
// - 차도: 1층의 생활도로 칸(jp-lane-road 오토타일 묶음)이 이룬 **곧은 띠**를 찾는다. 동서 띠는 위 끝 행 y0·높이 h,
//   남북 띠는 왼쪽 끝 열 x0·폭 w. 교차로에서 끊긴 조각은 같은 줄이면 다시 잇는다. 맵 가장자리에서 가장자리까지
//   이어진 띠에만 차를 보낸다(중간에서 끝나는 길에 차가 나타났다 사라지면 어색하다).
//   폭 4칸 이상이면 좌측통행 두 방향(laneOffsetFor), 2~3칸이면 한 방향(동쪽·남쪽행)만.
// - 노면전차: 2층의 레일(tram-rail-h 2줄 / tram-rail-v 2열) 칸이 이룬 곧은 선, 가장자리에서 가장자리까지.
// 막다른 길·굽은 길·고리 노선은 여기서 만들지 않는다 — set_map_transit 의 routes 로 직접 준다.
import { transitLane, transitVehicle, type MapTransitRoute, type MapTransitStop, type TransitDir, type TransitDrive } from "./mapTransit";

export interface RoadBand {
  axis: "ew" | "ns";
  /** 동서 띠: 위 끝 행 · 남북 띠: 왼쪽 끝 열 */
  edge: number;
  /** 띠 폭(칸) */
  width: number;
  /** 동서 띠: x 범위 · 남북 띠: y 범위(양 끝 포함) */
  from: number;
  to: number;
  /** 맵 양쪽 가장자리에 닿는가 */
  edgeToEdge: boolean;
}

export interface GridLike { width: number; height: number }

/** 띠 찾기 — `isRoad(x, y)` 가 참인 칸들의 곧은 띠(폭 minW~maxW, 길이 minLen 이상). */
export function findRoadBands(grid: GridLike, isRoad: (x: number, y: number) => boolean, opts: { minW?: number; maxW?: number; minLen?: number } = {}): RoadBand[] {
  const { width: W, height: H } = grid;
  const minW = opts.minW ?? 2, maxW = opts.maxW ?? 8, minLen = opts.minLen ?? 8;
  const road = (x: number, y: number): boolean => x >= 0 && y >= 0 && x < W && y < H && isRoad(x, y);
  const bands: RoadBand[] = [];
  for (const axis of ["ew", "ns"] as const) {
    const along = axis === "ew" ? W : H, across = axis === "ew" ? H : W;
    const at = (a: number, c: number): boolean => (axis === "ew" ? road(a, c) : road(c, a));
    // 가로지르는 방향으로 길 칸이 연속한 높이 — 띠의 시작(위/왼쪽 끝)에서만 잰다
    const runs = new Map<string, number[]>(); // "edge:width" → 칸 위치들
    for (let c = 0; c < across; c += 1) {
      for (let a = 0; a < along; a += 1) {
        if (!at(a, c) || at(a, c - 1)) continue;
        let h = 0;
        while (at(a, c + h)) h += 1;
        if (h < minW || h > maxW) continue;
        const key = `${c}:${h}`;
        (runs.get(key) ?? runs.set(key, []).get(key)!).push(a);
      }
    }
    for (const [key, cells] of runs) {
      const [edge, width] = key.split(":").map(Number) as [number, number];
      cells.sort((p, q) => p - q);
      // 조각 → 연속 구간. 사이가 교차로(띠 폭 전체가 길 칸)면 잇는다.
      const segs: Array<[number, number]> = [];
      for (const a of cells) {
        const last = segs[segs.length - 1];
        if (last && a === last[1] + 1) { last[1] = a; continue; }
        if (last) {
          let bridged = true;
          for (let g = last[1] + 1; g < a && bridged; g += 1) for (let k = 0; k < width; k += 1) if (!at(g, edge + k)) { bridged = false; break; }
          if (bridged) { last[1] = a; continue; }
        }
        segs.push([a, a]);
      }
      for (const [from0, to0] of segs) {
        // 가장자리 쪽 교차로 칸까지 늘린다(띠 폭 전체가 길이면)
        let from = from0, to = to0;
        const full = (a: number): boolean => { for (let k = 0; k < width; k += 1) if (!at(a, edge + k)) return false; return true; };
        while (from > 0 && full(from - 1)) from -= 1;
        while (to < along - 1 && full(to + 1)) to += 1;
        if (to - from + 1 < minLen) continue;
        bands.push({ axis, edge, width, from, to, edgeToEdge: from === 0 && to === along - 1 });
      }
    }
  }
  // 같은 띠가 두 번 잡히지 않게(교차로 연장으로 같은 구간이 된 조각)
  const seen = new Set<string>();
  return bands.filter((b) => { const k = `${b.axis}:${b.edge}:${b.width}:${b.from}:${b.to}`; if (seen.has(k)) return false; seen.add(k); return true; })
    .sort((p, q) => (p.axis === q.axis ? p.edge - q.edge || p.from - q.from : p.axis === "ew" ? -1 : 1));
}

/** 맵 밖으로 나가 사라질 여유(칸) — 가장 긴 탈것보다 길어야 몸이 다 빠진다. normalizeMapTransit 의 허용 여유 안. */
const OFF = 12;

/** 띠 하나의 한 방향 칸 경로(꺾이는 점 두 개). 가장자리에 닿은 끝은 맵 밖 OFF 칸까지 늘인다. */
export function bandLanePath(band: RoadBand, dir: TransitDir, grid: GridLike, drive: TransitDrive = "left"): Array<{ x: number; y: number }> {
  const { lane } = transitLane(dir, band.edge, band.width, drive);
  const along = band.axis === "ew" ? grid.width : grid.height;
  const lo = band.from === 0 ? -OFF : band.from;
  const hi = band.to === along - 1 ? along - 1 + OFF : band.to;
  const [a, b] = dir === "right" || dir === "down" ? [lo, hi] : [hi, lo];
  return band.axis === "ew" ? [{ x: a, y: lane }, { x: b, y: lane }] : [{ x: lane, y: a }, { x: lane, y: b }];
}

/** 경로(꺾이는 점 두 개, 곧은 선)에서 머리가 (x, y) 에 오는 칸 번호. 선 위가 아니면 null. */
export function straightPathIndex(path: ReadonlyArray<{ x: number; y: number }>, x: number, y: number): number | null {
  const [a, b] = [path[0]!, path[path.length - 1]!];
  if (a.y === b.y) { if (y !== a.y && y !== a.y + 1) return null; const i = b.x >= a.x ? x - a.x : a.x - x; return i >= 0 && i <= Math.abs(b.x - a.x) ? i : null; }
  if (x !== a.x && x !== a.x + 1) return null;
  const i = b.y >= a.y ? y - a.y : a.y - y;
  return i >= 0 && i <= Math.abs(b.y - a.y) ? i : null;
}

/** 정류장 (x, y) 가 가리키는 것: head = 탈것 머리 칸, center = 서 있을 때 몸 가운데 칸(정문·계단 앞에 문을 맞출 때). */
export type StopAnchor = "head" | "center";
/** 몸 가운데 칸 번호 → 머리 칸 번호. 경로 칸 번호는 진행 방향으로 늘고 몸은 머리 뒤(작은 번호)로 뻗는다. */
export const headIndexFromCenter = (centerIndex: number, length: number): number => centerIndex + Math.floor((length - 1) / 2);
export const DEFAULT_CAR_MIX = ["jp-car-white", "jp-car-silver", "jp-car-kei-yellow", "jp-car-black", "jp-car-taxi", "jp-car-red", "jp-truck-kei", "jp-car-blue", "jp-car-kei-mint", "jp-truck-box"];
export const DEFAULT_MODERN_CAR_MIX = [
  "mc-veh-car2-c-red",
  "mc-veh-taxi-b",
  "mc-veh-sedan-a-navy",
  "mc-veh-police-a",
  "mc-veh-sedan-a-white",
  "mc-veh-van-a",
  "mc-veh-car2-c-beige",
  "mc-veh-truck-a",
  "mc-veh-car2-c-green",
  "mc-veh-sedan-a-black",
  "mc-veh-ambulance-a",
  "mc-veh-firetruck-b",
  "mc-veh-scooter-delivery",
];
/** 한국 일반 도심·동네 거리 기본 차량 구성 — 평화로운 거리에 사이렌 긴급차가 14초마다 난입하지 않도록 민간 차량 위주로 구성한다. */
export const DEFAULT_KOREAN_CAR_MIX = [
  "mc-veh-sedan-a-white",
  "mc-veh-taxi-b",
  "mc-veh-sedan-a-black",
  "mc-veh-sedan-a-navy",
  "mc-veh-sedan-a",
  "mc-veh-car2-c-beige",
  "mc-veh-van-a",
  "mc-veh-sedan-a-white",
  "mc-veh-taxi-b",
  "mc-veh-car2-c-red",
  "mc-veh-truck-a",
  "mc-veh-car2-c-green",
  "mc-veh-scooter-delivery",
];

export interface AutoTrafficOptions {
  /** 차 흐름 간격(초). 기본 7. */
  headwaySec?: number;
  vehicles?: string[];
  busVehicle?: string;
  /** 교차로에서 90° 회전(동서↔남북) 노선도 함께 깔지. */
  includeTurns?: boolean;
  /** 버스 정류장: (x, y) = 버스 머리가 서는 차선 칸. 그 칸을 지나는 방향의 띠에 버스 노선을 하나 만든다. */
  busStops?: Array<{ x: number; y: number; at?: StopAnchor; name?: string; waitSec?: number; board?: MapTransitStop["board"] }>;
  busHeadwaySec?: number;
  /** 띠마다 차를 보낼지 거르는 함수(기본: 가장자리→가장자리 띠만). */
  accept?: (band: RoadBand) => boolean;
  /** 통행 방향. 기본: modern_city 차(mc-veh-*)면 우측통행, 아니면 좌측통행. */
  drive?: TransitDrive;
}
/** 찾은 띠마다 차 흐름 노선(두 방향)을 만들고, 정류장이 있으면 그 차선에 버스 노선을 더한다. */
export function autoTrafficRoutes(bands: readonly RoadBand[], grid: GridLike, opts: AutoTrafficOptions = {}): { routes: MapTransitRoute[]; unmatchedStops: Array<{ x: number; y: number }> } {
  const routes: MapTransitRoute[] = [];
  const accept = opts.accept ?? ((b: RoadBand) => b.edgeToEdge);
  const drive: TransitDrive = opts.drive ?? (opts.vehicles?.[0]?.startsWith("mc-veh-") ? "right" : "left");
  const lanes: Array<{ id: string; dir: TransitDir; path: Array<{ x: number; y: number }>; laneShift?: MapTransitRoute["laneShift"] }> = [];
  const accepted = bands.filter(accept);
  /** 차선 가운데 맞춤 — 폭 2 차가 반쪽 한가운데 서도록 띠 축의 나머지 0.5칸. 0 이면 넣지 않는다. */
  const shiftOf = (band: RoadBand, dir: TransitDir): MapTransitRoute["laneShift"] | undefined => {
    const { shift } = transitLane(dir, band.edge, band.width, drive);
    return shift ? (band.axis === "ew" ? { ew: shift } : { ns: shift }) : undefined;
  };
  // 폭 2~3칸 일방 차로 둘이 같은 축으로 나란하면(가운데 노면전차 궤도·중앙분리대) 한 길의 양쪽 차로다 — 좌측통행으로
  // 동서 길은 위 차로 동쪽행·아래 차로 서쪽행, 남북 길은 왼쪽 차로 북쪽행·오른쪽 차로 남쪽행(우측통행이면 반대).
  const narrowDir = (band: RoadBand): TransitDir => {
    const mate = accepted.find((o) => o !== band && o.axis === band.axis && o.width < 4 && o.from <= band.to && band.from <= o.to && Math.abs(o.edge - band.edge) <= 16);
    if (!mate) return band.axis === "ew" ? "right" : "down";
    const first = band.edge < mate.edge;
    if (drive === "right") return band.axis === "ew" ? (first ? "left" : "right") : (first ? "down" : "up");
    return band.axis === "ew" ? (first ? "right" : "left") : (first ? "up" : "down");
  };
  for (const band of accepted) {
    const dirs: TransitDir[] = band.width >= 4 ? (band.axis === "ew" ? ["right", "left"] : ["down", "up"]) : [narrowDir(band)];
    for (const dir of dirs) {
      const id = `traffic-${band.axis}${band.edge}-${dir}`;
      const path = bandLanePath(band, dir, grid, drive);
      const laneShift = shiftOf(band, dir);
      lanes.push({ id, dir, path, ...(laneShift ? { laneShift } : {}) });
      const baseMix = opts.vehicles?.length ? opts.vehicles : DEFAULT_CAR_MIX;
      const nsMix = baseMix.filter((vid) => { const k = transitVehicle(vid)?.kind; return k === "car" || k === "taxi" || k === "kei" || k === "moto" || vid === "mc-veh-van-a" || vid === "mc-veh-bus-a"; });
      const laneMix = band.axis === "ns" && nsMix.length ? nsMix : baseMix;
      routes.push({ id, name: `${band.axis === "ew" ? "동서" : "남북"} 길 ${band.edge} ${({ right: "동쪽행", left: "서쪽행", down: "남쪽행", up: "북쪽행" } as const)[dir]}`, kind: "road", path, vehicles: rotate(laneMix, routes.length * 3), headwaySec: opts.headwaySec ?? 7, ...(laneShift ? { laneShift } : {}) });
    }
  }
  if (opts.includeTurns) {
    const baseMix = opts.vehicles?.length ? opts.vehicles : DEFAULT_CAR_MIX;
    const turnMix = baseMix.filter((id) => { const k = transitVehicle(id)?.kind; return k === "car" || k === "taxi" || k === "kei" || k === "moto" || id === "mc-veh-van-a"; });
    const mix = turnMix.length ? turnMix : baseMix;
    const ews = accepted.filter((b) => b.axis === "ew" && b.width >= 4);
    const nss = accepted.filter((b) => b.axis === "ns" && b.width >= 2);
    let crossIdx = 0;
    for (const ew of ews) {
      for (const ns of nss) {
        if (ns.edge < ew.from || ns.edge > ew.to || ew.edge < ns.from || ew.edge > ns.to) continue;
        const ewRightY = transitLane("right", ew.edge, ew.width, drive).lane;
        const nsDownX = transitLane("down", ns.edge, ns.width, drive).lane;
        const ewShift = shiftOf(ew, "right")?.ew, nsDownShift = shiftOf(ns, "down")?.ns;
        const downShift = ewShift || nsDownShift ? { ...(ewShift ? { ew: ewShift } : {}), ...(nsDownShift ? { ns: nsDownShift } : {}) } : undefined;
        const loX = ew.from === 0 ? -OFF : ew.from;
        const hiX = ew.to === grid.width - 1 ? grid.width - 1 + OFF : ew.to;
        const loY = ns.from === 0 ? -OFF : ns.from;
        const hiY = ns.to === grid.height - 1 ? grid.height - 1 + OFF : ns.to;
        const turnHeadway = Math.max(11, (opts.headwaySec ?? 7) * 2 - 1);
        if (ns.width >= 4) {
          const nsUpX = transitLane("up", ns.edge, ns.width, drive).lane;
          const nsUpShift = shiftOf(ns, "up")?.ns;
          const upShift = ewShift || nsUpShift ? { ...(ewShift ? { ew: ewShift } : {}), ...(nsUpShift ? { ns: nsUpShift } : {}) } : undefined;
          if (crossIdx % 2 === 0) {
            routes.push({
              id: `turn-ew${ew.edge}-ns${ns.edge}-up`,
              name: `교차로 (${ns.edge},${ew.edge}) 동행→북행 좌회전`,
              kind: "road",
              path: [{ x: loX, y: ewRightY }, { x: nsUpX, y: ewRightY }, { x: nsUpX, y: loY }],
              vehicles: rotate(mix, routes.length * 2),
              headwaySec: turnHeadway,
              ...(upShift ? { laneShift: upShift } : {}),
            });
          } else {
            routes.push({
              id: `turn-ns${ns.edge}-ew${ew.edge}-right`,
              name: `교차로 (${ns.edge},${ew.edge}) 남행→동행 좌회전`,
              kind: "road",
              path: [{ x: nsDownX, y: loY }, { x: nsDownX, y: ewRightY }, { x: hiX, y: ewRightY }],
              vehicles: rotate(mix, routes.length * 2 + 1),
              headwaySec: turnHeadway,
              ...(downShift ? { laneShift: downShift } : {}),
            });
          }
          if (ews.length === 1 && nss.length === 1) {
            routes.push({
              id: `turn-ns${ns.edge}-ew${ew.edge}-right`,
              name: `교차로 (${ns.edge},${ew.edge}) 남행→동행 좌회전`,
              kind: "road",
              path: [{ x: nsDownX, y: loY }, { x: nsDownX, y: ewRightY }, { x: hiX, y: ewRightY }],
              vehicles: rotate(mix, routes.length * 2 + 1),
              headwaySec: turnHeadway + 2,
              ...(downShift ? { laneShift: downShift } : {}),
            });
          }
        } else {
          // 폭 2~3칸 일방 남북 이면도로 × 대로 교차로: narrowDir(ns)이 배정한 주행 방향에 맞춰 회전 노선 생성
          const nsDir = narrowDir(ns);
          if (nsDir === "up") {
            const nsUpX = transitLane("up", ns.edge, ns.width, drive).lane;
            const nsUpShift = shiftOf(ns, "up")?.ns;
            const ewLeftY = transitLane("left", ew.edge, ew.width, drive).lane;
            const ewLeftShift = shiftOf(ew, "left")?.ew;
            const rightUpShift = ewShift || nsUpShift ? { ...(ewShift ? { ew: ewShift } : {}), ...(nsUpShift ? { ns: nsUpShift } : {}) } : undefined;
            const leftUpShift = ewLeftShift || nsUpShift ? { ...(ewLeftShift ? { ew: ewLeftShift } : {}), ...(nsUpShift ? { ns: nsUpShift } : {}) } : undefined;
            routes.push({
              id: `turn-ew${ew.edge}-ns${ns.edge}-up`,
              name: `교차로 (${ns.edge},${ew.edge}) 동행→북행 좌회전`,
              kind: "road",
              path: [{ x: loX, y: ewRightY }, { x: nsUpX, y: ewRightY }, { x: nsUpX, y: loY }],
              vehicles: rotate(mix, routes.length * 2),
              headwaySec: Math.max(18, turnHeadway + 4),
              ...(rightUpShift ? { laneShift: rightUpShift } : {}),
            });
            routes.push({
              id: `turn-ns${ns.edge}-ew${ew.edge}-left`,
              name: `교차로 (${ns.edge},${ew.edge}) 북행→서행 좌회전`,
              kind: "road",
              path: [{ x: nsUpX, y: hiY }, { x: nsUpX, y: ewLeftY }, { x: loX, y: ewLeftY }],
              vehicles: rotate(mix, routes.length * 2 + 1),
              headwaySec: Math.max(20, turnHeadway + 6),
              ...(leftUpShift ? { laneShift: leftUpShift } : {}),
            });
          } else {
            routes.push({
              id: `turn-ew${ew.edge}-ns${ns.edge}-down`,
              name: `교차로 (${ns.edge},${ew.edge}) 동행→남행 우회전`,
              kind: "road",
              path: [{ x: loX, y: ewRightY }, { x: nsDownX, y: ewRightY }, { x: nsDownX, y: hiY }],
              vehicles: rotate(mix, routes.length * 2),
              headwaySec: Math.max(18, turnHeadway + 4),
              ...(downShift ? { laneShift: downShift } : {}),
            });
            routes.push({
              id: `turn-ns${ns.edge}-ew${ew.edge}-right`,
              name: `교차로 (${ns.edge},${ew.edge}) 남행→동행 좌회전`,
              kind: "road",
              path: [{ x: nsDownX, y: loY }, { x: nsDownX, y: ewRightY }, { x: hiX, y: ewRightY }],
              vehicles: rotate(mix, routes.length * 2 + 1),
              headwaySec: Math.max(20, turnHeadway + 6),
              ...(downShift ? { laneShift: downShift } : {}),
            });
          }
        }
        crossIdx += 1;
      }
    }
  }
  const unmatchedStops: Array<{ x: number; y: number }> = [];
  const busByLane = new Map<string, MapTransitRoute>();
  const busId = opts.busVehicle ?? (opts.vehicles?.[0]?.startsWith("mc-veh-") ? "mc-veh-bus-a" : "jp-bus-city");
  const busLen = transitVehicle(busId)?.length ?? 9;
  for (const stop of opts.busStops ?? []) {
    const lane = lanes.find((l) => straightPathIndex(l.path, stop.x, stop.y) !== null);
    if (!lane) { unmatchedStops.push({ x: stop.x, y: stop.y }); continue; }
    const raw = straightPathIndex(lane.path, stop.x, stop.y)!;
    const index = stop.at === "center" ? headIndexFromCenter(raw, busLen) : raw;
    let bus = busByLane.get(lane.id);
    if (!bus) {
      bus = { id: `bus-${lane.id.slice("traffic-".length)}`, name: "시내버스", kind: "bus", path: lane.path.map((p) => ({ ...p })), vehicles: [busId], headwaySec: opts.busHeadwaySec ?? 35, stops: [], ...(lane.laneShift ? { laneShift: lane.laneShift } : {}) };
      busByLane.set(lane.id, bus);
      routes.push(bus);
    }
    bus.stops!.push({ index, ...(stop.name ? { name: stop.name } : {}), ...(stop.waitSec !== undefined ? { waitSec: stop.waitSec } : {}), ...(stop.board ? { board: stop.board } : {}) });
  }
  return { routes, unmatchedStops };
}

const rotate = <T,>(xs: readonly T[], k: number): T[] => xs.map((_, i) => xs[(i + k) % xs.length]!);
