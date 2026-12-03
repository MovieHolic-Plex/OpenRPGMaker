// start/firstRun/stageCollision.ts
// 실제 16×16 타일맵 지형(다리·계단·복도·도로·풀숲·벽·절벽·물)을 그대로 반영한 보행 가능 영역 & 바닥 재질 테이블.
// 캐릭터가 벽·지붕·절벽·물 위를 공중에 떠다니지 않고 실제 타일 위를 밟고 미끄러지듯 이동하게 한다.

export type Rect = readonly [number, number, number, number]; // [x1, y1, x2, y2]
export type SurfaceKind = "stone" | "dirt" | "grass" | "wood" | "ash" | "floor";

export type StageWalkMap = {
  readonly rects: readonly Rect[];
  readonly grassRects?: readonly Rect[];
  readonly surface: SurfaceKind;
  readonly spawn: readonly [number, number];
  readonly bossPos?: readonly [number, number];
  readonly npcPos?: readonly [number, number];
  readonly monPos?: readonly [number, number];
  readonly ghostPos?: readonly [number, number];
  readonly chestPos?: readonly [number, number];
  readonly bonfirePos?: readonly [number, number];
};

const ABYSS_HALL: StageWalkMap = {
  // 왼쪽 석조 다리 + 중앙 석재 보스 아레나 + 오른쪽 석조 다리 (해자 물·해골문 벽 차단!)
  rects: [
    [28, 166, 120, 184],
    [112, 162, 368, 236],
    [360, 166, 452, 184],
  ],
  surface: "stone",
  spawn: [196, 186],
  bossPos: [298, 186],
  chestPos: [130, 188],
};

const VOLCANO_TEMPLE: StageWalkMap = {
  // 아래 용암 다리 + 중앙 돌계단 + 상단 신전 석조 테라스 (절벽·용암 차단!)
  rects: [
    [238, 192, 274, 256],
    [216, 142, 278, 200],
    [146, 130, 358, 154],
  ],
  surface: "ash",
  spawn: [228, 148],
  bossPos: [314, 148],
  bonfirePos: [168, 148],
};

const MONSTER_ROUTE: StageWalkMap = {
  // Stage 1 bg-monster: 중앙 흙길 도로(y=124..152) + 아래 야생 풀숲(x=204..246) + 오른쪽 정원 돌길
  rects: [
    [48, 124, 432, 152],
    [204, 148, 246, 238],
    [322, 148, 354, 214],
  ],
  grassRects: [
    [204, 156, 246, 236],
  ],
  surface: "dirt",
  spawn: [188, 140],
  monPos: [300, 140],
};

const EMERALD_ROUTE: StageWalkMap = {
  // Stage 2 emerald-monster/opening/route.png: S자 흙길 도로 + 중앙/우측 실제 풀숲 패치 (양쪽 숲 나무·절벽 차단!)
  rects: [
    [224, 24, 258, 124],   // 상단 세로 흙길
    [124, 108, 316, 126],  // 중단 가로 흙길
    [284, 112, 316, 186],  // 우측 세로 흙길
    [184, 164, 316, 186],  // 하단 가로 흙길
    [184, 164, 216, 236],  // 하단 세로 흙길
    [124, 126, 260, 148],  // 중단 야생 풀숲 타일
    [316, 150, 404, 188],  // 우측 야생 풀숲 타일
  ],
  grassRects: [
    [124, 126, 260, 148],
    [316, 150, 404, 188],
  ],
  surface: "dirt",
  spawn: [204, 174],
  monPos: [302, 138],
};

const MONSTER_TOWN: StageWalkMap = {
  // 파트너 마을 중앙 십자 흙길 도로 (집 지붕·연못·울타리 차단!)
  rects: [
    [68, 108, 412, 138],
    [216, 24, 264, 248],
  ],
  surface: "dirt",
  spawn: [186, 126],
  monPos: [296, 126],
};

const MONSTER_LAB: StageWalkMap = {
  // 연구소 중앙 타일 바닥 (책장·기계·책상 차단!)
  rects: [
    [164, 114, 412, 158],
    [64, 136, 412, 162],
  ],
  surface: "floor",
  spawn: [186, 146],
  monPos: [302, 146],
};

const SUNSET_ROOFTOP: StageWalkMap = {
  // 콘크리트 옥상 통로 + 나무 데크 (울타리·옥상 문 건물 차단!)
  rects: [
    [90, 162, 214, 236],
    [206, 142, 382, 234],
  ],
  surface: "wood",
  spawn: [244, 158],
  npcPos: [298, 158],
};

const MIDNIGHT_SCHOOL: StageWalkMap = {
  // 아래 메인 복도(y=196..218) + 중앙 세로 복도(x=240..256)
  rects: [
    [24, 196, 456, 218],
    [240, 56, 256, 218],
  ],
  surface: "floor",
  spawn: [220, 208],
  ghostPos: [348, 206],
};

const DEFAULT_OPEN: StageWalkMap = {
  rects: [[40, 96, 440, 216]],
  surface: "stone",
  spawn: [216, 166],
  bossPos: [316, 166],
  npcPos: [296, 162],
  monPos: [300, 140],
  ghostPos: [348, 156],
  chestPos: [148, 172],
  bonfirePos: [152, 166],
};

export function resolveStageWalkMap(stageImage: string | undefined, bladeId: string): StageWalkMap {
  const s = (stageImage ?? "").toLowerCase();
  if (s.includes("abyss-boss-hall")) return ABYSS_HALL;
  if (s.includes("volcano-temple")) return VOLCANO_TEMPLE;
  if (s.includes("emerald-monster/opening/route")) return EMERALD_ROUTE;
  if (s.includes("bg-monster")) return MONSTER_ROUTE;
  if (s.includes("emerald-monster/opening/town")) return MONSTER_TOWN;
  if (s.includes("emerald-monster/opening/lab")) return MONSTER_LAB;
  if (s.includes("sunset-rooftop")) return SUNSET_ROOFTOP;
  if (s.includes("midnight-school")) return MIDNIGHT_SCHOOL;
  if (bladeId === "rpg") return { ...DEFAULT_OPEN, surface: "stone" };
  if (bladeId === "souls") return { ...DEFAULT_OPEN, surface: "ash" };
  if (bladeId === "monster") return { ...DEFAULT_OPEN, surface: "dirt", spawn: [186, 140], monPos: [300, 140] };
  if (bladeId === "story") return { ...DEFAULT_OPEN, surface: "wood" };
  return { ...DEFAULT_OPEN, surface: "floor" };
}

export function isWalkable(map: StageWalkMap, x: number, y: number): boolean {
  for (const [x1, y1, x2, y2] of map.rects) {
    if (x >= x1 && x <= x2 && y >= y1 && y <= y2) return true;
  }
  return false;
}

export function isInTallGrass(map: StageWalkMap, x: number, y: number): boolean {
  if (!map.grassRects) return false;
  for (const [x1, y1, x2, y2] of map.grassRects) {
    if (x >= x1 && x <= x2 && y >= y1 && y <= y2) return true;
  }
  return false;
}

export function clampToWalkable(map: StageWalkMap, x: number, y: number): { x: number; y: number } {
  if (isWalkable(map, x, y)) return { x, y };
  let bestX = x;
  let bestY = y;
  let bestDist = Infinity;
  for (const [x1, y1, x2, y2] of map.rects) {
    const cx = Math.max(x1, Math.min(x2, x));
    const cy = Math.max(y1, Math.min(y2, y));
    const d = Math.hypot(cx - x, cy - y);
    if (d < bestDist) {
      bestDist = d;
      bestX = cx;
      bestY = cy;
    }
  }
  return { x: bestX, y: bestY };
}

export function dustColorsForSurface(surface: SurfaceKind, inGrass = false): readonly string[] {
  if (inGrass) return ["#4ade80", "#22c55e", "#bbf7d0"];
  if (surface === "dirt") return ["#e7d5a8", "#d4be8a", "#f5ebd0"];
  if (surface === "ash") return ["#94a3b8", "#64748b", "#fb923c"];
  if (surface === "wood") return ["#d6b38c", "#f1d7b8"];
  if (surface === "floor") return ["#cbd5e1", "#94a3b8"];
  return ["#94a3b8", "#cbd5e1", "#64748b"];
}
