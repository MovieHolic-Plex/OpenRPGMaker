// project/modernCityKoreanCompounds.ts
// 한국 도시 특수 복합 부지(Compound) 배치기 — 단일 건물 외관만 덩그러니 찍지 않고 주변 부속 공간까지 한 단위로 조성한다:
// 1) 고속·시외버스터미널(kr-terminal): 터미널 본관 + 뒤편·측면 승강장·박차장(시외·고속·시내버스 다수 대기 + 홈 캐노피)
// 2) 초·중·고등학교(kr-elementary / school): 북측 후퇴 교사동 + 마사토 운동장·축구골대 좌우·구령대(국기게양대)·철봉·화강석 교문·투시 담장
// 3) 자동차운전전문학원(kr-drivingschool): 학원 본관 + 장내기능 T자(직각주차)·굴절/S자 검정선 코스 + 교육용 차량·차단기·안전콘
// 4) 119 안전센터(kr-firestation): 청사 + 출동 대기 앞·옆마당(119 소방펌프차 + 119 특수구급차 + 소화전)
// 5) 경찰 지구대·파출소(kr-policebox): 청사 + 112 순찰차 전용 대기장
// 6) 셀프 주유소(kr-gas): 주유 캐노피동 + 자동세차기 터널 부스·주유 대기 진·출입 마당
// 7) 단위농협·하나로마트(kr-nonghyup): 본관 + 경제사업장 물류 하역마당(포터·봉고 트럭 + 비료 팔레트 야적)
import { pick, type Board, type MCPalette, type Use } from "./modernCityBoard";
import type { KRCand, KRPlaced, KRRowState } from "./modernCityKoreanBuildings";
import type { KRGround } from "./modernCityKoreanGround";
import { putDecal, putOn, slotKits } from "./modernCityKoreanLots";

export interface CompoundSpec {
  readonly types: readonly string[];
  /** 복합 부지 전체 권장 가로 폭(건물 폭 + 옆 부속 마당 폭) */
  readonly minW: number;
  readonly maxW: number;
  /** 이 복합 부지가 제 모습을 갖추는 최소 띠 높이(fitStrips 가 확보 시도) */
  readonly idealH: number;
  readonly minH: number;
  /** barePal(소품·차량 키트가 전무한 시트)에서는 복합 마당을 예약하지 않고 일반 건물로 폴백 */
  readonly requiredAnyProp: readonly string[];
}

export const COMPOUND_SPECS: readonly CompoundSpec[] = [
  {
    types: ["kr-terminal"],
    minW: 16,
    maxW: 18,
    idealH: 12,
    minH: 8,
    requiredAnyProp: ["mc-prop-kr-express-bus-r", "mc-prop-kr-intercity-bus-3d-r", "mc-prop-kr-bus-nose-a", "mc-veh-bus-a"],
  },
  {
    types: ["kr-elementary", "school"],
    minW: 15,
    maxW: 17,
    idealH: 12,
    minH: 10,
    requiredAnyProp: ["mc-prop-kr-soccer-goal-l", "mc-prop-kr-school-gate", "mc-prop-kr-assembly-podium"],
  },
  {
    types: ["kr-drivingschool"],
    minW: 15,
    maxW: 18,
    idealH: 11,
    minH: 8,
    requiredAnyProp: ["mc-prop-kr-edu-car-r", "mc-prop-kr-course-tpark", "mc-prop-kr-edu-car-nose"],
  },
  {
    types: ["kr-firestation"],
    minW: 12,
    maxW: 14,
    idealH: 9,
    minH: 7,
    requiredAnyProp: ["mc-prop-kr-firetruck-r", "mc-prop-kr-ambulance-119-l", "mc-veh-firetruck-a"],
  },
  {
    types: ["kr-policebox"],
    minW: 10,
    maxW: 12,
    idealH: 8,
    minH: 6,
    requiredAnyProp: ["mc-prop-kr-patrol-car-r", "mc-veh-police-a"],
  },
  {
    types: ["kr-gas"],
    minW: 12,
    maxW: 14,
    idealH: 8,
    minH: 6,
    requiredAnyProp: ["mc-prop-kr-carwash-tunnel", "mc-prop-cone-a"],
  },
  {
    types: ["kr-nonghyup"],
    minW: 12,
    maxW: 13,
    idealH: 8,
    minH: 7,
    requiredAnyProp: ["mc-prop-kr-fertilizer-pallet", "mc-prop-kr-porter-blue-r"],
  },
];

export function compoundSpecForType(type: string, pal?: MCPalette): CompoundSpec | undefined {
  const s = COMPOUND_SPECS.find((c) => c.types.includes(type));
  if (!s) return undefined;
  if (pal && !s.requiredAnyProp.some((id) => Boolean(pal.kit(id)))) return undefined;
  return s;
}

export interface CompoundResult {
  readonly placed: KRPlaced;
  /** 복합 부지가 점유한 마지막 x 좌표(포함). 호출자는 filled = endX + 1 부터 이어 간다. */
  readonly endX: number;
  /** 이미 뒤편·옆편 부지를 전용 공간으로 채웠으므로 일반 backYard 를 건너뛴다. */
  readonly ownsBackyard: true;
}

function registerBuilding(b: Board, st: KRRowState, c: KRCand, bx: number, by: number): KRPlaced {
  const kit = b.kit(c.id);
  b.stamp(c.id, bx, by, "bld");
  st.usedKits.add(c.id);
  st.counts.set(c.type, (st.counts.get(c.type) ?? 0) + 1);
  if (c.type === "kr-elementary") st.counts.set("school", (st.counts.get("school") ?? 0) + 1);
  if (c.type === "school") st.counts.set("kr-elementary", (st.counts.get("kr-elementary") ?? 0) + 1);
  st.row.set(c.type, (st.row.get(c.type) ?? 0) + 1);
  if (c.program) {
    const acc = (kit.access?.length ? kit.access : [{ dx: Math.floor(kit.width / 2), dy: kit.height }])
      .filter((a, i, all) => all.findIndex((o) => o.dx === a.dx) === i);
    const access = acc.map((a) => ({ x: bx + a.dx, y: by + a.dy }));
    for (const a of access) {
      for (const dx of [-1, 0, 1]) {
        for (const dy of [0, 1]) {
          if (b.in(a.x + dx, a.y + dy)) b.keep[b.k(a.x + dx, a.y + dy)] = true;
        }
      }
    }
    b.buildings.push({
      name: c.name,
      kind: c.type,
      kit: c.id,
      rect: { x: bx, y: by, w: c.w, h: c.h },
      doors: access.map((a) => ({ x: a.x, y: a.y - 1 })),
      access,
      program: c.program,
    });
  }
  if (c.tier === "xlarge" || c.tier === "landmark") st.big = c.id;
  st.last = { h: c.h, type: c.type };
  return { x: bx, y: by, w: c.w, h: c.h, type: c.type, kit: c.id };
}

function putVeh(b: Board, id: string, x: number, y: number, allow: readonly Use[]): boolean {
  const k = b.pal.kit(id);
  if (!k) return false;
  if (id.startsWith("mc-prop-kr-")) {
    const n = b.krCount.get(id) ?? 0;
    const max = Number(k.tags?.find((t) => t.startsWith("max:"))?.slice(4) ?? 3);
    if (n >= max) return false;
  }
  if (!b.fits(id, x, y, allow)) return false;
  b.stamp(id, x, y, "veh");
  b.props.push({ kit: id, x, y });
  if (id.startsWith("mc-prop-kr-")) b.krCount.set(id, (b.krCount.get(id) ?? 0) + 1);
  return true;
}

function putGroundKit(b: Board, id: string, x: number, y: number, use: Use): boolean {
  const k = b.pal.kit(id);
  if (!k) return false;
  for (let dy = 0; dy < k.height; dy++) {
    for (let dx = 0; dx < k.width; dx++) {
      if (!b.in(x + dx, y + dy)) return false;
      const u = b.use[b.k(x + dx, y + dy)];
      if (u === "bld" || u === "road") return false;
    }
  }
  b.ground(id, x, y, use);
  return true;
}

/** [x0..maxX, y0..y1] 구간 맨 앞에서 특수 복합 부지 건설을 시도한다. */
export function tryPlaceSpecialCompound(
  b: Board,
  r: () => number,
  g: KRGround,
  cat: readonly KRCand[],
  st: KRRowState,
  wantTypes: readonly string[],
  x0: number,
  maxX: number,
  y0: number,
  y1: number,
): CompoundResult | undefined {
  const Hs = y1 - y0 + 1;
  const availW = maxX - x0 + 1;

  for (const type of wantTypes) {
    const spec = compoundSpecForType(type, b.pal);
    if (!spec || Hs < spec.minH || availW < spec.minW) continue;
    const compW = Math.min(spec.maxW, availW);
    const maxBldW = type === "kr-elementary" || type === "school" ? compW - 1 : compW - 4;
    const isBig = (c: KRCand) => c.tier === "xlarge" || c.tier === "landmark";
    const cands = cat.filter(
      (c) =>
        c.type === type &&
        c.w <= maxBldW &&
        c.h <= Hs &&
        !(isBig(c) && st.big) &&
        !st.usedKits.has(c.id) &&
        (st.counts.get(c.type) ?? 0) < 1,
    );
    if (!cands.length) continue;
    const cand = cands[Math.floor(r() * cands.length)]!;
    const x1 = x0 + compW - 1;

    // 영역 전체가 깨끗한지(기존 건물·지하철 출구·예약칸 침범 금지) 확인
    let clean = true;
    for (let y = y0; y <= y1 && clean; y++) {
      for (let x = x0; x <= x1; x++) {
        const i = b.k(x, y);
        if (!b.in(x, y) || b.upper[i]! >= 0 || b.keep[i] || (b.use[i] !== "ground" && b.use[i] !== "walk")) {
          clean = false;
          break;
        }
      }
    }
    if (!clean) continue;

    // 1. 학교 캠퍼스(북측 교사동 후퇴 배치 + 남측·측면 마사토 운동장 + 교문·담장)
    if (type === "kr-elementary" || type === "school") {
      const yardRowsBelow = Hs - cand.h;
      if (yardRowsBelow < 3) continue;
      for (let y = y0; y <= y1; y++) {
        for (let x = x0; x <= x1; x++) g.schoolSand(x, y);
      }
      const bx = x0 + 1;
      const by = y0;
      const placed = registerBuilding(b, st, cand, bx, by);
      const doorAcc = b.buildings[b.buildings.length - 1]?.access ?? [{ x: bx + Math.floor(cand.w / 2), y: by + cand.h }];
      // 교문 좌측 기둥(gx)이 x0 로부터 짝수 간격에 놓이도록 맞춰 2×2 학교 담장이 빈 1칸 틈 없이 양옆에 밀착되게 한다.
      const rawGx = Math.max(x0 + 2, Math.min(x1 - 5, doorAcc[0]!.x - 1));
      const gx = x0 + Math.floor((rawGx - x0) / 2) * 2;
      const gateCenterLeft = gx + 1;
      // 교문(4×2: 양쪽 기둥 막힘, 가운데 2칸 통행 열림) → 교사동 현관까지 보도 진입로 연결
      for (const a of doorAcc) {
        if (b.in(a.x, by + cand.h)) {
          g.walk(a.x, by + cand.h);
          b.keep[b.k(a.x, by + cand.h)] = true;
        }
      }
      for (let y = by + cand.h; y <= y1; y++) {
        for (const wx of [gateCenterLeft, gateCenterLeft + 1]) {
          g.walk(wx, y);
          b.keep[b.k(wx, y)] = true;
        }
      }
      if (b.pal.kit("mc-prop-kr-school-gate")) {
        // 가운데 2칸 keep 을 잠시 풀어 기둥만 찍고 4칸 진입로 전체를 다시 통행로로 보호
        b.keep[b.k(gateCenterLeft, y1)] = false;
        b.keep[b.k(gateCenterLeft + 1, y1)] = false;
        b.keep[b.k(gateCenterLeft, y1 - 1)] = false;
        b.keep[b.k(gateCenterLeft + 1, y1 - 1)] = false;
        b.propOver("mc-prop-kr-school-gate", gx, y1 - 1, ["park", "walk"]);
        b.keep[b.k(gateCenterLeft, y1)] = true;
        b.keep[b.k(gateCenterLeft + 1, y1)] = true;
        b.keep[b.k(gateCenterLeft, y1 - 1)] = true;
        b.keep[b.k(gateCenterLeft + 1, y1 - 1)] = true;
      }
      // 교문 바로 앞 보도(y1+1)에 전봇대·쓰레기통이 기둥과 겹치지 않게 보호
      for (let kx = gx; kx <= gx + 3; kx++) {
        if (b.in(kx, y1 + 1)) b.keep[b.k(kx, y1 + 1)] = true;
      }
      // 남쪽 경계 학교 담장(교문 양옆 빈틈 없이 연결)
      if (b.pal.kit("mc-prop-kr-school-wall")) {
        for (let wx = x0; wx + 1 < gx; wx += 2) {
          b.propOver("mc-prop-kr-school-wall", wx, y1 - 1, ["park", "walk"]);
        }
        for (let wx = gx + 4; wx + 1 <= x1; wx += 2) {
          b.propOver("mc-prop-kr-school-wall", wx, y1 - 1, ["park", "walk"]);
        }
      }
      // 동쪽 넓은 운동장 트랙·축구장 구역(bx + cand.w + 1 .. x1)
      const fx0 = bx + cand.w + 1;
      const fyGoal = Math.max(y0 + 1, Math.min(y1 - 4, y0 + Math.floor((Hs - 3) / 2)));
      if (x1 - fx0 + 1 >= 6) {
        putOn(b, "mc-prop-kr-soccer-goal-l", fx0, fyGoal + 2, ["park"]);
        putOn(b, "mc-prop-kr-soccer-goal-r", x1 - 1, fyGoal + 2, ["park"]);
      } else if (yardRowsBelow >= 4) {
        putOn(b, "mc-prop-kr-soccer-goal-l", gateCenterLeft + 3, y1 - 2, ["park"]);
      }
      // 구령대(국기게양대: 운동장 북측 중앙) + 3단 철봉 + 교정 느티나무
      const podiumX = fx0 + Math.max(0, Math.min(x1 - fx0 - 5, Math.floor((x1 - fx0 - 2) / 2)));
      if (!putOn(b, "mc-prop-kr-assembly-podium", podiumX, y0 + 1, ["park"])) {
        putOn(b, "mc-prop-kr-assembly-podium", x0, by + cand.h + 1, ["park"]);
      }
      putOn(b, "mc-prop-kr-horizontal-bars", Math.max(fx0, x1 - 2), y0 + 1, ["park"]);
      const trees = slotKits(b, "yardTree");
      if (trees.length) putOn(b, pick(r, trees), x0, y1 - 2, ["park"]);
      b.notes.push(`school campus (${x0},${y0})..(${x1},${y1})`);
      return { placed, endX: x1, ownsBackyard: true };
    }

    // 나머지 복합 시설은 본관이 남쪽 가로변(y1)을 마주 보고, 뒤편(북쪽) + 옆편(동쪽)을 전용 마당으로 쓴다.
    const bx = x0;
    const by = y1 - cand.h + 1;
    for (let y = y0; y <= y1; y++) {
      for (let x = x0; x <= x1; x++) g.compound(x, y);
    }
    const placed = registerBuilding(b, st, cand, bx, by);
    const sx0 = bx + cand.w; // 옆 부속 마당 시작 열
    const rearH = by - y0;   // 건물 바로 뒤편(북쪽) 깊이
    const protectDriveway = (dx0: number, dx1: number) => {
      for (let kx = dx0; kx <= dx1; kx++) {
        if (b.in(kx, y1 + 1)) b.keep[b.k(kx, y1 + 1)] = true;
      }
    };
    const lockCompoundApron = () => {
      for (let ly = y0; ly <= y1; ly++) {
        for (let lx = x0; lx <= x1; lx++) {
          if (b.in(lx, ly)) b.keep[b.k(lx, ly)] = true;
        }
      }
    };
    protectDriveway(sx0 + 1, Math.min(x1 - 1, sx0 + 3));
    if (type === "kr-firestation" || type === "kr-gas") protectDriveway(bx, bx + cand.w - 1);
    if (type === "kr-drivingschool") protectDriveway(sx0, x1);

    // 2. 고속·시외버스터미널 + 뒤편 승강장 홈(남향 정면·북향 후면 3×5 대기버스) & 옆 박차장(동·서향 6×3 3/4 버스)
    if (type === "kr-terminal") {
      const bayBuses = [
        "mc-prop-kr-bus-nose-a",
        "mc-prop-kr-bus-back-b",
        "mc-prop-kr-bus-nose-b",
        "mc-prop-kr-bus-back-a",
      ].filter((id) => b.pal.kit(id));
      const sideBuses = [
        "mc-prop-kr-express-bus-r",
        "mc-prop-kr-intercity-bus-3d-l",
        "mc-prop-kr-intercity-bus-3d-r",
        "mc-prop-kr-express-bus-l",
        "mc-prop-kr-city-bus-blue-r",
        "mc-veh-bus-a",
      ].filter((id) => b.pal.kit(id));

      // (A) 터미널 바로 뒤편(북쪽 y0 .. by-1) 승강장 홈 + 남향·북향 3×5 대기 버스들!
      if (rearH >= 5) {
        if (b.pal.kit("mc-prop-kr-bus-platform-canopy")) {
          putOn(b, "mc-prop-kr-bus-platform-canopy", x0, by - 1, ["yard"]);
        }
        let nx = b.pal.kit("mc-prop-kr-bus-platform-canopy") ? x0 + 4 : x0;
        let idx = 0;
        while (nx + 2 <= x1 && bayBuses.length > 0) {
          const bid = bayBuses[idx % bayBuses.length]!;
          if (putVeh(b, bid, nx, y0, ["yard"])) {
            nx += 4;
            idx++;
          } else {
            nx += 2;
          }
        }
      } else {
        if (rearH >= 3) {
          for (const bid of sideBuses) {
            if (putVeh(b, bid, x0 + 1, y0, ["yard"])) break;
          }
        }
        let nx = sx0 + 1;
        let idx = 0;
        while (nx + 2 <= x1 && Hs >= 7 && bayBuses.length > 0) {
          const bid = bayBuses[idx % bayBuses.length]!;
          if (putVeh(b, bid, nx, y0, ["yard"])) {
            nx += 4;
            idx++;
          } else {
            break;
          }
        }
      }

      // (B) 옆 박차장 회차·출발 구역(sx0 .. x1): 동·서향 6×3 3/4 대형 버스 정차(최소 2칸 차선 확보)
      let byRow = rearH >= 5 ? y0 + 5 : y0 + 1;
      let sIdx = 0;
      while (sIdx < sideBuses.length) {
        const bid = sideBuses[sIdx]!;
        const kit = b.kit(bid);
        if (byRow + kit.height - 1 > y1 - 1) break;
        const px = sx0 + Math.max(0, Math.floor((x1 - sx0 + 1 - kit.width) / 2));
        if (putVeh(b, bid, px, byRow, ["yard"])) {
          byRow += kit.height;
        }
        sIdx++;
      }
      // 진출입 차단기·버스정차 노면표시·안전콘
      putDecal(b, "mc-prop-kr-bus-bay", sx0 + 1, y1, ["yard"]);
      putOn(b, "mc-prop-barrier-a", sx0, y1, ["yard"]);
      putOn(b, "mc-prop-cone-a", x1, y1, ["yard"]);
      lockCompoundApron();
      b.notes.push(`bus terminal compound (${x0},${y0})..(${x1},${y1})`);
      return { placed, endX: x1, ownsBackyard: true };
    }

    // 3. 자동차운전전문학원 + 차선당 2칸(32px) 보장 닫힌 순환 장내기능(출발선 → S자 곡선 → 회차 → T자 직각주차) 코스
    if (type === "kr-drivingschool") {
      const sideW = x1 - sx0 + 1;
      const hasLoopKits = Boolean(
        b.pal.kit("mc-prop-kr-course-corner-nw") &&
        b.pal.kit("mc-prop-kr-course-corner-ne") &&
        b.pal.kit("mc-prop-kr-course-corner-sw") &&
        b.pal.kit("mc-prop-kr-course-corner-se") &&
        b.pal.kit("mc-prop-kr-course-straight-h") &&
        b.pal.kit("mc-prop-kr-course-straight-v") &&
        b.pal.kit("mc-prop-kr-course-start-v"),
      );

      if (hasLoopKits && sideW >= 12 && Hs >= 9) {
        // Regime 1 (표준 12칸 이상 × 9칸 이상): 출발·정지선 + 6×5 T자 직각주차 + 6×4 S자 곡선 + 4코너 완전 순환 서킷
        const cx0 = sx0;
        const cyBot = Hs >= 10 ? y1 - 1 : y1;
        const scY = cyBot - 3;
        putGroundKit(b, "mc-prop-kr-course-corner-nw", cx0, y0, "yard");
        putGroundKit(b, "mc-prop-kr-course-tpark", cx0 + 3, y0, "yard");
        putGroundKit(b, "mc-prop-kr-course-corner-ne", cx0 + 9, y0, "yard");
        putGroundKit(b, "mc-prop-kr-course-start-v", cx0, y0 + 3, "yard");
        for (let vy = y0 + 5; vy < scY; vy++) {
          putGroundKit(b, "mc-prop-kr-course-straight-v", cx0, vy, "yard");
        }
        for (let vy = y0 + 3; vy <= scY; vy++) {
          putGroundKit(b, "mc-prop-kr-course-straight-v", cx0 + 9, vy, "yard");
        }
        putGroundKit(b, "mc-prop-kr-course-corner-sw", cx0, scY, "yard");
        putGroundKit(b, "mc-prop-kr-course-scurve", cx0 + 3, scY, "yard");
        putGroundKit(b, "mc-prop-kr-course-corner-se", cx0 + 9, scY + 1, "yard");

        putVeh(b, "mc-prop-kr-edu-car-nose", cx0 + 5, y0 + 2, ["yard"]);
        putVeh(b, "mc-prop-kr-edu-car-r", cx0 + 4, scY + 1, ["yard"]);
        if (rearH >= 3) {
          putVeh(b, "mc-prop-kr-edu-car-r", x0 + 1, y0 + 1, ["yard"]);
        }

        putOn(b, "mc-prop-barrier-a", sx0, y1, ["yard"]);
        putOn(b, "mc-prop-cone-a", sx0 + 2, y1, ["yard"]);
        if (cyBot < y1) {
          for (let fx = sx0 + 3; fx + 1 <= x1 - 1; fx += 2) {
            putOn(b, "mc-prop-fence-a", fx, y1, ["yard"]);
          }
          putOn(b, "mc-prop-cone-b", x1, y1, ["yard"]);
        } else {
          for (let fx = cx0 + 12; fx + 1 <= x1; fx += 2) {
            putOn(b, "mc-prop-fence-a", fx, y1, ["yard"]);
          }
        }
      } else if (hasLoopKits && sideW >= 12 && Hs >= 8) {
        // Regime 2 (12칸 × 8칸 저고도 띠): 출발선 + 6×5 T자 직각주차 + 직선 복귀로 완전 순환 서킷
        const cx0 = sx0;
        putGroundKit(b, "mc-prop-kr-course-corner-nw", cx0, y0, "yard");
        putGroundKit(b, "mc-prop-kr-course-tpark", cx0 + 3, y0, "yard");
        putGroundKit(b, "mc-prop-kr-course-corner-ne", cx0 + 9, y0, "yard");
        putGroundKit(b, "mc-prop-kr-course-start-v", cx0, y0 + 3, "yard");
        putGroundKit(b, "mc-prop-kr-course-straight-v", cx0 + 9, y0 + 3, "yard");
        putGroundKit(b, "mc-prop-kr-course-straight-v", cx0 + 9, y0 + 4, "yard");
        putGroundKit(b, "mc-prop-kr-course-corner-sw", cx0, y0 + 5, "yard");
        for (let hx = cx0 + 3; hx <= cx0 + 8; hx++) {
          putGroundKit(b, "mc-prop-kr-course-straight-h", hx, y0 + 5, "yard");
        }
        putGroundKit(b, "mc-prop-kr-course-corner-se", cx0 + 9, y0 + 5, "yard");

        putVeh(b, "mc-prop-kr-edu-car-nose", cx0 + 5, y0 + 2, ["yard"]);
        putVeh(b, "mc-prop-kr-edu-car-r", cx0 + 4, y0 + 6, ["yard"]);
        if (rearH >= 2) putOn(b, "mc-prop-cone-a", x0 + 1, y0, ["yard"]);
      } else if (hasLoopKits && sideW >= 8 && Hs >= 8) {
        // Regime 3 (협소 가로폭 8~11칸): 4코너 + 출발 정지선 + 직선 구간 닫힌 트랙 순환 서킷
        const cyBot = Hs >= 9 ? y1 - 1 : y1;
        putGroundKit(b, "mc-prop-kr-course-corner-nw", sx0, y0, "yard");
        for (let hx = sx0 + 3; hx <= x1 - 3; hx++) {
          putGroundKit(b, "mc-prop-kr-course-straight-h", hx, y0, "yard");
        }
        putGroundKit(b, "mc-prop-kr-course-corner-ne", x1 - 2, y0, "yard");
        putGroundKit(b, "mc-prop-kr-course-start-v", sx0, y0 + 3, "yard");
        for (let vy = y0 + 5; vy <= cyBot - 3; vy++) {
          putGroundKit(b, "mc-prop-kr-course-straight-v", sx0, vy, "yard");
        }
        for (let vy = y0 + 3; vy <= cyBot - 3; vy++) {
          putGroundKit(b, "mc-prop-kr-course-straight-v", x1 - 2, vy, "yard");
        }
        putGroundKit(b, "mc-prop-kr-course-corner-sw", sx0, cyBot - 2, "yard");
        for (let hx = sx0 + 3; hx <= x1 - 3; hx++) {
          putGroundKit(b, "mc-prop-kr-course-straight-h", hx, cyBot - 2, "yard");
        }
        putGroundKit(b, "mc-prop-kr-course-corner-se", x1 - 2, cyBot - 2, "yard");

        putVeh(b, "mc-prop-kr-edu-car-r", sx0 + 2, cyBot - 1, ["yard"]);
        if (rearH >= 3) putVeh(b, "mc-prop-kr-edu-car-r", x0 + 1, y0 + 1, ["yard"]);
        if (cyBot < y1) {
          putOn(b, "mc-prop-barrier-a", sx0, y1, ["yard"]);
          for (let fx = sx0 + 3; fx + 1 <= x1 - 1; fx += 2) {
            putOn(b, "mc-prop-fence-a", fx, y1, ["yard"]);
          }
          putOn(b, "mc-prop-cone-a", x1, y1, ["yard"]);
        }
      } else if (sideW >= 6 && Hs >= 6) {
        const tx = sx0 + Math.max(0, Math.floor((sideW - 6) / 2));
        putGroundKit(b, "mc-prop-kr-course-tpark", tx, y0, "yard");
        putVeh(b, "mc-prop-kr-edu-car-nose", tx + 2, y0 + 2, ["yard"]);
        if (y1 - 2 >= y0 + 6) {
          putVeh(b, "mc-prop-kr-edu-car-r", tx + 1, y1 - 2, ["yard"]);
        }
        putOn(b, "mc-prop-barrier-a", sx0, y1, ["yard"]);
      }
      lockCompoundApron();
      b.notes.push(`driving academy compound (${x0},${y0})..(${x1},${y1})`);
      return { placed, endX: x1, ownsBackyard: true };
    }

    // 4. 119 안전센터(소방서) + 긴급출동 대기마당(119 소방펌프차 + 119 구급차)
    if (type === "kr-firestation") {
      const ft = b.pal.kit("mc-prop-kr-firetruck-r") ? "mc-prop-kr-firetruck-r" : "mc-veh-firetruck-a";
      const amb = b.pal.kit("mc-prop-kr-ambulance-119-l") ? "mc-prop-kr-ambulance-119-l" : "mc-veh-ambulance-a";
      putVeh(b, ft, sx0 + 1, Math.max(y0 + 1, y1 - 5), ["yard"]);
      putVeh(b, amb, sx0 + 1, Math.max(y0 + 4, y1 - 2), ["yard"]);
      if (rearH >= 2) putOn(b, "mc-prop-boxes-b", x0 + 1, y0 + 1, ["yard"]);
      putOn(b, "mc-prop-hydrant-a", sx0, y1, ["yard"]);
      putOn(b, "mc-prop-cone-a", x1, y1, ["yard"]);
      lockCompoundApron();
      b.notes.push(`fire station apron (${x0},${y0})..(${x1},${y1})`);
      return { placed, endX: x1, ownsBackyard: true };
    }

    // 5. 경찰 지구대·파출소 + 112 순찰차 전용 대기장
    if (type === "kr-policebox") {
      const pc = b.pal.kit("mc-prop-kr-patrol-car-r") ? "mc-prop-kr-patrol-car-r" : "mc-veh-police-a";
      putVeh(b, pc, sx0 + 1, Math.max(y0 + 1, y1 - 4), ["yard"]);
      if (Hs >= 8) putVeh(b, pc, sx0 + 1, y1 - 1, ["yard"]);
      putOn(b, "mc-prop-barrier-a", sx0, y1, ["yard"]);
      putOn(b, "mc-prop-cone-b", x1, y1, ["yard"]);
      lockCompoundApron();
      b.notes.push(`police patrol yard (${x0},${y0})..(${x1},${y1})`);
      return { placed, endX: x1, ownsBackyard: true };
    }

    // 6. 셀프 주유소 + 자동세차기 터널 부지
    if (type === "kr-gas") {
      if (b.pal.kit("mc-prop-kr-carwash-tunnel")) {
        putOn(b, "mc-prop-kr-carwash-tunnel", sx0 + 2, y0 + 3, ["yard"]);
      }
      for (const cid of ["mc-prop-kr-ev-silver-r", "mc-prop-kr-sedan-white-r"]) {
        if (putVeh(b, cid, sx0 + 1, y1 - 1, ["yard"])) break;
      }
      putOn(b, "mc-prop-cone-a", sx0, y1, ["yard"]);
      putOn(b, "mc-prop-cone-b", x1, y1, ["yard"]);
      lockCompoundApron();
      b.notes.push(`gas & carwash forecourt (${x0},${y0})..(${x1},${y1})`);
      return { placed, endX: x1, ownsBackyard: true };
    }

    // 7. 단위농협·하나로마트 + 농자재·경제사업장 물류 하역마당
    if (type === "kr-nonghyup") {
      putVeh(b, "mc-prop-kr-porter-blue-r", sx0 + 1, Math.max(y0 + 1, y1 - 5), ["yard"]);
      putVeh(b, "mc-prop-kr-bongo-white-l", sx0 + 1, Math.max(y0 + 4, y1 - 2), ["yard"]);
      putOn(b, "mc-prop-kr-fertilizer-pallet", sx0 + 1, y0 + 1, ["yard"]);
      if (rearH >= 2) {
        putOn(b, "mc-prop-kr-fertilizer-pallet", x0 + 1, y0 + 1, ["yard"]);
        putOn(b, "mc-prop-kr-fertilizer-pallet", x0 + 4, y0 + 1, ["yard"]);
      }
      putOn(b, "mc-prop-boxes-a", x1 - 1, y1, ["yard"]);
      lockCompoundApron();
      b.notes.push(`nonghyup co-op yard (${x0},${y0})..(${x1},${y1})`);
      return { placed, endX: x1, ownsBackyard: true };
    }
  }
  return undefined;
}
