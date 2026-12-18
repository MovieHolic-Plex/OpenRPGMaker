import type { SectionStructureKitDef, TilesetDef } from "@/project/types";

export const BEODEUL_HOUSE_STYLES = {
  // ── 반목조 저택 · 관저 · 여관 계열 (7종) ──
  "beodeul-manor-a": "버들항 반목조 집 · 붉은 꽃",
  "beodeul-manor-b": "버들항 반목조 집 · 초록 창틀",
  "beodeul-manor-lit": "버들항 반목조 집 · 불 켠 창",
  "beodeul-manor-tower": "버들항 원탑 귀족 저택",
  "beodeul-manor-porch": "버들항 기둥 포치 관저",
  "beodeul-manor-dormer": "버들항 다락창 긴 여관",
  "beodeul-manor-ivy": "버들항 담쟁이 고저택",
  // ── 판자 목조 선술집 · 상점 계열 (2종) ──
  "beodeul-plank-tavern": "버들항 판자 선술집·여관",
  "beodeul-plank-hall": "버들항 판자 상점·민가",
  // ── 통나무 박공 산장 · 상점 · 롱하우스 계열 (6종) ──
  "beodeul-cabin-gable": "버들항 박공 통나무 산장",
  "beodeul-cabin-shop": "버들항 간판 통나무 상점",
  "beodeul-longhouse": "버들항 통나무 롱하우스",
  "beodeul-log-green": "버들항 통나무 집 · 초록 문",
  "beodeul-log-blue": "버들항 통나무 집 · 파랑 문",
  "beodeul-log-red": "버들항 통나무 집 · 붉은 문",
} as const;
export type BeodeulHouseStyle = keyof typeof BEODEUL_HOUSE_STYLES;
export type BeodeulRoofForm = "gable" | "hip";
export function isBeodeulHouseStyle(style: string): style is BeodeulHouseStyle { return Object.hasOwn(BEODEUL_HOUSE_STYLES, style); }

export function beodeulHouseMinWidth(style: BeodeulHouseStyle): number {
  switch (style) {
    case "beodeul-manor-tower": return 11;
    case "beodeul-manor-porch":
    case "beodeul-manor-dormer":
    case "beodeul-manor-ivy": return 9;
    case "beodeul-plank-tavern":
    case "beodeul-longhouse": return 8;
    case "beodeul-manor-a":
    case "beodeul-manor-b":
    case "beodeul-manor-lit":
    case "beodeul-cabin-shop": return 7;
    case "beodeul-plank-hall": return 6;
    default: return 5;
  }
}

export function isBeodeulManorRoofToggleable(style: string): boolean {
  return style === "beodeul-manor-a" || style === "beodeul-manor-b" || style === "beodeul-manor-lit";
}

function manorBaseParts(variant: "a" | "b" | "lit"): string[] {
  return [
    "bd-mpart-roof-l", "bd-mpart-roof-m", "bd-mpart-roof-r", "bd-mpart-gable", "bd-manor-small", "bd-mpart-door-bay",
    ...["l", "r"].flatMap(side => [`bd-mpart-bay-plain-${side}`, `bd-mpart-bay-win-${variant}-${side}`]),
  ];
}

function partsFor(style: BeodeulHouseStyle): string[] {
  switch (style) {
    case "beodeul-manor-a": return manorBaseParts("a");
    case "beodeul-manor-b": return manorBaseParts("b");
    case "beodeul-manor-lit": return manorBaseParts("lit");
    case "beodeul-manor-tower":
      return [...manorBaseParts("a"), "bd-mpart-tower", "bd-mpart-porch", "bd-mpart-stairs", "bd-mpart-dormer", "bd-mpart-gable-s", "bd-mpart-chimney"];
    case "beodeul-manor-porch":
      return [...manorBaseParts("b"), "bd-mpart-porch", "bd-mpart-stairs", "bd-mpart-dormer", "bd-mpart-chimney"];
    case "beodeul-manor-dormer":
      return [...manorBaseParts("lit"), "bd-mpart-dormer-lit", "bd-mpart-porch", "bd-mpart-chimney"];
    case "beodeul-manor-ivy":
      return [...manorBaseParts("b"), "bd-mpart-gable-s", "bd-mpart-chimney", "bd-mpart-ivy-eave-l", "bd-mpart-ivy-eave-r", "bd-mpart-ivy-wall-a", "bd-mpart-ivy-wall-b"];
    case "beodeul-plank-tavern":
      return ["bd-out-roof-l", "bd-out-roof-m", "bd-out-roof-m2", "bd-out-roof-r", "bd-out-gable-3", "bd-out-chimney", "bd-out-hanging-sign", "bd-out-ivy",
        "bd-out-plank-l", "bd-out-plank-r", "bd-out-plank-wall", "bd-out-plank-window", "bd-out-plank-window-shut", "bd-out-plank-door"];
    case "beodeul-plank-hall":
      return ["bd-out-roof-l", "bd-out-roof-m", "bd-out-roof-m2", "bd-out-roof-r", "bd-out-chimney", "bd-out-hanging-sign",
        "bd-out-plank-l", "bd-out-plank-r", "bd-out-plank-wall", "bd-out-plank-window", "bd-out-plank-window-shut", "bd-out-plank-door"];
    case "beodeul-cabin-gable":
      return ["bd-out-roof-l", "bd-out-roof-m", "bd-out-roof-m2", "bd-out-roof-r", "bd-out-gable-5", "bd-out-chimney", "bd-out-ivy",
        "bd-out-log-l", "bd-out-log-r", "bd-out-log-wall", "bd-out-log-window-box", "bd-out-log-window-shut",
        "bd-out-logg-l", "bd-out-logg-r", "bd-out-logg-wall", "bd-out-logg-window-box", "bd-out-logg-window-shut", "bd-out-logg-door-green"];
    case "beodeul-cabin-shop":
      return ["bd-out-roof-l", "bd-out-roof-m", "bd-out-roof-m2", "bd-out-roof-r", "bd-out-gable-3", "bd-out-chimney", "bd-out-hanging-sign",
        "bd-out-log-l", "bd-out-log-r", "bd-out-log-wall", "bd-out-log-arch", "bd-out-log-window-box", "bd-out-log-door-red"];
    case "beodeul-longhouse":
      return ["bd-out-roof-l", "bd-out-roof-m", "bd-out-roof-m2", "bd-out-roof-r", "bd-out-chimney", "bd-out-ivy",
        "bd-out-log-l", "bd-out-log-r", "bd-out-log-wall", "bd-out-log-window-box", "bd-out-log-window-shut", "bd-out-log-door-blue"];
    default:
      return ["bd-out-roof-hl", "bd-out-roof-m", "bd-out-roof-m2", "bd-out-roof-hr", "bd-out-log-l", "bd-out-log-r",
        "bd-out-log-wall", "bd-out-log-window-box", "bd-out-log-window-shut", `bd-out-log-door-${style.slice("beodeul-log-".length)}`];
  }
}

/** Parts are the shipped Beodeul reference recipes, including their authored tile numbers and layers. */
export function beodeulHouseStyles(tileset: TilesetDef): BeodeulHouseStyle[] {
  if (tileset.id !== "beodeul_city" || tileset.tileSize !== 16) return [];
  const parts = new Map(tileset.structureKits?.map(p => [p.id, p]));
  return (Object.keys(BEODEUL_HOUSE_STYLES) as BeodeulHouseStyle[]).filter(style => partsFor(style).every(id => {
    const p = parts.get(id);
    return p?.kind === "section" && p.rows.length === p.height && p.rows.every(r => r.tiles.length === p.width
      && r.upperTiles?.length === p.width && [...r.tiles, ...r.upperTiles].every(t => t === -1 || t >= 0 && t < tileset.count));
  }));
}

type GridRow = { tiles: number[]; upperTiles: number[] };

function makeGrid(width: number, height: number): GridRow[] {
  return Array.from({ length: height }, () => ({
    tiles: Array<number>(width).fill(-1),
    upperTiles: Array<number>(width).fill(-1),
  }));
}

function makeStampers(source: Map<string, SectionStructureKitDef>, rows: GridRow[]) {
  const height = rows.length;
  const width = rows[0]?.tiles.length ?? 0;
  const inBounds = (x: number, y: number) => x >= 0 && y >= 0 && x < width && y < height;

  const stampRows = (partId: string, x: number, y: number, sourceRows?: number[]) => {
    const part = source.get(partId)!;
    for (const [dy, sy] of (sourceRows ?? Array.from({ length: part.height }, (_, n) => n)).entries()) {
      const row = part.rows[sy]!;
      for (let dx = 0; dx < part.width; dx++) {
        if (!inBounds(x + dx, y + dy)) continue;
        const lower = row.tiles[dx]!, upper = row.upperTiles?.[dx] ?? -1;
        if (lower >= 0) rows[y + dy]!.tiles[x + dx] = lower;
        if (upper >= 0) rows[y + dy]!.upperTiles[x + dx] = upper;
      }
    }
  };

  /**
   * 투명 배경을 가진 상단 장식(포치·도머·굴뚝·담쟁이·간판·작은 박공)을 얹는다.
   * 아래에 깔려 있던 불투명 벽·지붕 타일(upper)을 lower로 보존해 투명 구멍이 생기지 않게 한다.
   */
  const overlayPart = (partId: string, x: number, y: number, preserveFilter?: (prev: number) => boolean) => {
    const part = source.get(partId)!;
    for (let dy = 0; dy < part.height; dy++) {
      const row = part.rows[dy]!;
      for (let dx = 0; dx < part.width; dx++) {
        const tx = x + dx, ty = y + dy;
        if (!inBounds(tx, ty)) continue;
        const lower = row.tiles[dx]!, upper = row.upperTiles?.[dx] ?? -1;
        if (lower >= 0) rows[ty]!.tiles[tx] = lower;
        if (upper >= 0) {
          const prev = rows[ty]!.upperTiles[tx]!;
          if (prev >= 0 && rows[ty]!.tiles[tx] === -1 && (!preserveFilter || preserveFilter(prev))) {
            rows[ty]!.tiles[tx] = prev;
          }
          rows[ty]!.upperTiles[tx] = upper;
        }
      }
    }
  };

  return { stampRows, overlayPart };
}

function opaqueManorRoofSet(source: Map<string, SectionStructureKitDef>): Set<number> {
  const roofM = source.get("bd-mpart-roof-m")!;
  const roofL = source.get("bd-mpart-roof-l")!;
  const roofR = source.get("bd-mpart-roof-r")!;
  return new Set<number>([
    roofM.rows[0]!.upperTiles![0]!,
    roofM.rows[1]!.upperTiles![0]!,
    roofM.rows[2]!.upperTiles![0]!,
    roofL.rows[1]!.upperTiles![1]!,
    roofL.rows[1]!.upperTiles![2]!,
    roofR.rows[1]!.upperTiles![0]!,
    roofR.rows[1]!.upperTiles![1]!,
    ...roofL.rows[2]!.upperTiles!,
    ...roofR.rows[2]!.upperTiles!,
  ]);
}

function opaqueOutRoofSet(source: Map<string, SectionStructureKitDef>): Set<number> {
  const m = source.get("bd-out-roof-m")!;
  const m2 = source.get("bd-out-roof-m2")!;
  const l = source.get("bd-out-roof-l")!;
  const r = source.get("bd-out-roof-r")!;
  return new Set<number>([
    ...m.rows.map(row => row.upperTiles![0]!),
    ...m2.rows.map(row => row.upperTiles![0]!),
    l.rows[1]!.upperTiles![0]!, l.rows[2]!.upperTiles![0]!,
    r.rows[1]!.upperTiles![0]!, r.rows[2]!.upperTiles![0]!,
  ]);
}

const cache = new WeakMap<TilesetDef, Map<string, SectionStructureKitDef>>();

/** Repeat whole native floor bands; roof ends, arch windows, towers, porches, dormers and doors keep their original pixels. */
export function quickBeodeulHouse(tileset: TilesetDef, options: { style: BeodeulHouseStyle; width: number; stories: number; height?: number; roofWidth?: number; roofRows?: number; roofForm?: BeodeulRoofForm }): SectionStructureKitDef | undefined {
  if (!beodeulHouseStyles(tileset).includes(options.style)) return undefined;
  const style = options.style;
  const minW = beodeulHouseMinWidth(style);
  const wallWidth = Math.max(minW, Math.min(24, Math.round(options.width)));
  const source = new Map(tileset.structureKits!.map(p => [p.id, p]));

  let entries = cache.get(tileset);
  if (!entries) { entries = new Map(); cache.set(tileset, entries); }

  const finalize = (id: string, name: string, width: number, height: number, rows: GridRow[], roofRows: number, wallX: number, bodyWallW: number, wallH: number, doorX: number): SectionStructureKitDef => {
    const kit: SectionStructureKitDef = {
      id, kind: "section", name, width, height, rows, tileSize: tileset.tileSize,
      learnedFrom: "db-authored", createdAt: "2026-10-03T00:00:00.000Z",
      parts: [
        { id: "roof", kind: "anchor", dx: 0, dy: 0, w: width, h: roofRows },
        { id: "walls", kind: "anchor", dx: wallX, dy: roofRows, w: bodyWallW, h: wallH },
        { id: "door", kind: "entrance", dx: doorX, dy: height - 2, w: 1, h: 2 },
      ],
      ai: { role: "building", tags: ["버들항", "house", "조립식", style], description: `${BEODEUL_HOUSE_STYLES[style]}. 입구 아래 한 칸이 문 앞 길.`, placementRules: "문 앞 한 칸이 길에 닿게 두고, 입구를 길로 향하게 놓는다." },
    };
    entries!.set(id, kit);
    return kit;
  };

  // ── 1. 원탑 귀족 저택 (bd-manor-tower 정본 확장형: 좌측 3×9 원탑 + 우측 본채 + 포치·돌계단·도머·작은 박공·굴뚝) ──
  if (style === "beodeul-manor-tower") {
    const stories = 2; // 원탑(3×9) 높이에 정확히 맞춘 2층 본채 + 앞 2칸 돌계단
    const roofRows = 4; // y=0 탑 꼭대기·굴뚝 상단, y=1..3 본채 지붕
    const mainW = wallWidth - 3;
    const width = wallWidth;
    const bodyHeight = 9; // roofRows(4) + 2F(2) + 1F(3)
    const height = bodyHeight + 2; // + 2 rows marble stairs
    const id = `quick_house_${style}_${wallWidth}_${stories}`;
    const cached = entries.get(id); if (cached) return cached;

    const rows = makeGrid(width, height);
    const { stampRows, overlayPart } = makeStampers(source, rows);
    const opaqueRoof = opaqueManorRoofSet(source);
    const mainX = 3;
    const doorX = mainX + Math.floor(mainW / 2);

    // 본채 지붕 (y=1..3, x=3..width-1 — 좌측은 탑에 자연스럽게 붙도록 roof-m 으로 채움)
    const roofSourceRows = [0, 1, 2];
    for (let x = mainX; x < width - 3; x++) stampRows("bd-mpart-roof-m", x, 1, roofSourceRows);
    stampRows("bd-mpart-roof-r", width - 3, 1, roofSourceRows);

    // 본채 2층 + 1층 벽
    for (let floor = 0; floor < 2; floor++) {
      const ground = floor === 1, sourceRows = ground ? [2, 3, 4] : [0, 1], y = roofRows + floor * 2;
      for (let x = 0; x < mainW; x++) {
        const absX = mainX + x;
        const side = absX < doorX ? "l" : "r";
        const isWin = x % 2 === 0;
        stampRows(`bd-mpart-bay-${isWin ? "win-a" : "plain"}-${side}`, absX, y, sourceRows);
      }
      stampRows("bd-mpart-door-bay", doorX - 1, y, sourceRows);
    }

    // 지붕 위 장식: 현관 위 작은 박공(3×3) + 좌측 도머 창(2×2) + 굴뚝(1×2)
    overlayPart("bd-mpart-gable-s", doorX - 1, 1, (t) => opaqueRoof.has(t));
    if (doorX - mainX >= 4) {
      overlayPart("bd-mpart-dormer", mainX + 1, 2, (t) => opaqueRoof.has(t));
    }
    overlayPart("bd-mpart-chimney", Math.max(mainX + 1, doorX - 2), 0, (t) => opaqueRoof.has(t));

    // 현관 기둥 포치(3×3) + 돌계단(5×2)
    overlayPart("bd-mpart-porch", doorX - 1, bodyHeight - 3);
    stampRows("bd-mpart-stairs", Math.max(mainX, Math.min(width - 5, doorX - 2)), bodyHeight);

    // 좌측 3×9 원뿔지붕 원탑 (본채 좌측 끝에 딱 붙여 스탬핑)
    stampRows("bd-mpart-tower", 0, 0);

    return finalize(id, `${BEODEUL_HOUSE_STYLES[style]} · 폭 ${width}칸 2층`, width, height, rows, roofRows, 0, width, bodyHeight - roofRows, doorX);
  }

  // ── 2. 기둥 포치 관저 / 다락창 긴 여관 / 담쟁이 고저택 (반목조 아키텍처 변형 3종) ──
  if (style === "beodeul-manor-porch" || style === "beodeul-manor-dormer" || style === "beodeul-manor-ivy") {
    const hasStairs = style === "beodeul-manor-porch";
    const roofRows = 4; // y=0 굴뚝 상단, y=1..3 지붕
    const groundRows = 3, floorRows = 2;
    const baseStories = style === "beodeul-manor-dormer" ? 2 : options.stories;
    const stories = Math.max(1, Math.min(6, options.height === undefined ? baseStories : 1 + Math.round((options.height - roofRows - groundRows - (hasStairs ? 2 : 0)) / floorRows)));
    const bodyHeight = roofRows + groundRows + (stories - 1) * floorRows;
    const height = bodyHeight + (hasStairs ? 2 : 0);
    const width = wallWidth;
    const id = `quick_house_${style}_${wallWidth}_${stories}`;
    const cached = entries.get(id); if (cached) return cached;

    const rows = makeGrid(width, height);
    const { stampRows, overlayPart } = makeStampers(source, rows);
    const opaqueRoof = opaqueManorRoofSet(source);
    const doorX = Math.floor(width / 2);
    const variant = style === "beodeul-manor-dormer" ? "lit" : "b";

    // 지붕 (y=1..3)
    const roofSourceRows = [0, 1, 2];
    stampRows("bd-mpart-roof-l", 0, 1, roofSourceRows);
    for (let x = 3; x < width - 3; x++) stampRows("bd-mpart-roof-m", x, 1, roofSourceRows);
    stampRows("bd-mpart-roof-r", width - 3, 1, roofSourceRows);

    // 벽 (1~N층)
    for (let floor = 0; floor < stories; floor++) {
      const ground = floor === stories - 1, sourceRows = ground ? [2, 3, 4] : [0, 1], y = roofRows + floor * floorRows;
      for (let x = 0; x < width; x++) {
        const side = x < doorX ? "l" : "r";
        const isWin = x % 2 === 0;
        stampRows(`bd-mpart-bay-${isWin ? `win-${variant}` : "plain"}-${side}`, x, y, sourceRows);
      }
      stampRows("bd-mpart-door-bay", doorX - 1, y, sourceRows);
    }

    if (style === "beodeul-manor-porch") {
      // 좌·우 쌍도머 + 굴뚝 + 기둥 포치 + 5×2 대형 돌계단
      const leftD = Math.max(2, doorX - 3);
      const rightD = Math.min(width - 4, doorX + 2);
      if (leftD + 2 <= rightD) {
        overlayPart("bd-mpart-dormer", leftD, 2, (t) => opaqueRoof.has(t));
        overlayPart("bd-mpart-dormer", rightD, 2, (t) => opaqueRoof.has(t));
      } else {
        overlayPart("bd-mpart-dormer", doorX - 1, 2, (t) => opaqueRoof.has(t));
      }
      overlayPart("bd-mpart-chimney", Math.max(3, doorX), 0, (t) => opaqueRoof.has(t));
      overlayPart("bd-mpart-porch", doorX - 1, bodyHeight - 3);
      stampRows("bd-mpart-stairs", Math.max(0, Math.min(width - 5, doorX - 2)), bodyHeight);
    } else if (style === "beodeul-manor-dormer") {
      // 불 켠 다락창 2~3개 + 굴뚝 + 포치 (긴 여관/숙소 실루엣)
      const step = width >= 13 ? 4 : 3;
      for (let dx = 2; dx + 2 <= width - 2; dx += step) {
        overlayPart("bd-mpart-dormer-lit", dx, 2, (t) => opaqueRoof.has(t));
      }
      overlayPart("bd-mpart-chimney", Math.min(width - 4, 3), 0, (t) => opaqueRoof.has(t));
      overlayPart("bd-mpart-porch", doorX - 1, bodyHeight - 3);
    } else {
      // 담쟁이 고저택: 작은 박공 + 굴뚝 + 좌/우 처마 담쟁이 + 벽 기둥 담쟁이
      overlayPart("bd-mpart-gable-s", doorX - 1, 1, (t) => opaqueRoof.has(t));
      overlayPart("bd-mpart-chimney", Math.max(3, doorX - 2), 0, (t) => opaqueRoof.has(t));
      overlayPart("bd-mpart-ivy-eave-l", 0, roofRows);
      overlayPart("bd-mpart-ivy-eave-r", width - 3, roofRows);
      overlayPart("bd-mpart-ivy-wall-a", 1, bodyHeight - 3);
      overlayPart("bd-mpart-ivy-wall-b", width - 2, bodyHeight - 3);
    }

    return finalize(id, `${BEODEUL_HOUSE_STYLES[style]} · 폭 ${width}칸 ${stories}층`, width, height, rows, roofRows, 0, width, bodyHeight - roofRows, doorX);
  }

  // ── 3. 판자 선술집·여관 & 판자 상점·민가 (bd-out-plank-* 3칸 높이 목조 벽 + 우측 박공 + 걸이 간판 + 굴뚝) ──
  if (style === "beodeul-plank-tavern" || style === "beodeul-plank-hall") {
    const isTavern = style === "beodeul-plank-tavern";
    const roofRows = 3;
    const floorRows = 3;
    const stories = Math.max(1, Math.min(4, options.height === undefined ? options.stories : Math.round((options.height - roofRows) / floorRows)));
    const width = wallWidth;
    const height = roofRows + stories * floorRows;
    const id = `quick_house_${style}_${wallWidth}_${stories}`;
    const cached = entries.get(id); if (cached) return cached;

    const rows = makeGrid(width, height);
    const { stampRows, overlayPart } = makeStampers(source, rows);
    const opaqueOut = opaqueOutRoofSet(source);
    const wingX = isTavern ? width - 3 : width;
    const doorX = isTavern ? width - 2 : Math.floor(width / 2);

    // 지붕
    stampRows("bd-out-roof-l", 0, 0);
    for (let x = 1; x < wingX - (isTavern ? 0 : 1); x++) {
      stampRows(x % 4 === 3 ? "bd-out-roof-m2" : "bd-out-roof-m", x, 0);
    }
    if (isTavern) {
      stampRows("bd-out-gable-3", wingX, 0);
    } else {
      stampRows("bd-out-roof-r", width - 1, 0);
    }

    // 3칸 높이 판자 벽
    for (let floor = 0; floor < stories; floor++) {
      const ground = floor === stories - 1;
      const y = roofRows + floor * floorRows;
      for (let x = 0; x < width; x++) {
        let part: string;
        if (x === 0 || (isTavern && x === wingX)) part = "bd-out-plank-l";
        else if (x === width - 1) part = "bd-out-plank-r";
        else if (ground && x === doorX) part = "bd-out-plank-door";
        else if (isTavern && x > wingX) part = "bd-out-plank-wall";
        else if (Math.abs(x - doorX) === 0) part = "bd-out-plank-window";
        else part = x % 2 === 1 ? "bd-out-plank-window-shut" : "bd-out-plank-wall";
        stampRows(part, x, y);
      }
    }

    // 굴뚝(간판 열과 겹치지 않게 비켜 배치) + 걸이 간판 + (선술집은 벽 담쟁이)
    const chimneyX = isTavern
      ? Math.max(1, Math.min(wingX - 2, Math.floor(wingX / 2)))
      : Math.max(1, doorX - 2);
    overlayPart("bd-out-chimney", chimneyX, 0, (t) => opaqueOut.has(t));
    overlayPart("bd-out-hanging-sign", doorX, roofRows - 1);
    if (isTavern && wingX >= 4) {
      overlayPart("bd-out-ivy", wingX - 1, height - 2);
    }

    return finalize(id, `${BEODEUL_HOUSE_STYLES[style]} · 폭 ${width}칸 ${stories}층`, width, height, rows, roofRows, 0, width, height - roofRows, doorX);
  }

  // ── 4. 박공 통나무 산장 (bd-out-gable-5 5×4 정면 박공 + bd-out-logg-* + 굴뚝 + 담쟁이) ──
  if (style === "beodeul-cabin-gable") {
    const roofRows = 4; // 5×4 큰 통나무 박공
    const floorRows = 2;
    const stories = Math.max(1, Math.min(4, options.height === undefined ? options.stories : Math.round((options.height - roofRows) / floorRows)));
    const width = wallWidth;
    const height = roofRows + stories * floorRows;
    const id = `quick_house_${style}_${wallWidth}_${stories}`;
    const cached = entries.get(id); if (cached) return cached;

    const rows = makeGrid(width, height);
    const { stampRows, overlayPart } = makeStampers(source, rows);
    const opaqueOut = opaqueOutRoofSet(source);
    const gx = Math.floor((width - 5) / 2);
    const doorX = gx + 2;

    // 폭이 5보다 넓으면 양옆 지붕(y=1..3)을 먼저 깔고 가운데 5×4 박공을 얹는다
    if (width > 5) {
      stampRows("bd-out-roof-l", 0, 1);
      for (let x = 1; x < width - 1; x++) stampRows(x % 4 === 3 ? "bd-out-roof-m2" : "bd-out-roof-m", x, 1);
      stampRows("bd-out-roof-r", width - 1, 1);
    }
    overlayPart("bd-out-gable-5", gx, 0, (t) => opaqueOut.has(t));

    // 벽: 박공 아래(gx..gx+4)는 박공 전용 logg-*, 바깥 날개는 일반 log-*
    for (let floor = 0; floor < stories; floor++) {
      const ground = floor === stories - 1;
      const y = roofRows + floor * floorRows;
      for (let x = 0; x < width; x++) {
        const prefix = x >= gx && x < gx + 5 ? "bd-out-logg" : "bd-out-log";
        let part: string;
        if (x === 0) part = `${prefix}-l`;
        else if (x === width - 1) part = `${prefix}-r`;
        else if (ground && x === doorX) part = "bd-out-logg-door-green";
        else if (x === doorX) part = `${prefix}-window-box`;
        else part = x % 2 === 1 ? `${prefix}-window-box` : `${prefix}-window-shut`;
        stampRows(part, x, y);
      }
    }

    overlayPart("bd-out-chimney", gx + 1, 0, (t) => opaqueOut.has(t));
    if (width >= 5) overlayPart("bd-out-ivy", Math.min(width - 2, doorX + 1), height - 2);

    return finalize(id, `${BEODEUL_HOUSE_STYLES[style]} · 폭 ${width}칸 ${stories}층`, width, height, rows, roofRows, 0, width, height - roofRows, doorX);
  }

  // ── 5. 간판 통나무 상점 (아치창 + 우측/중앙 박공 + 걸이 간판 + 굴뚝) & 통나무 롱하우스 ──
  if (style === "beodeul-cabin-shop" || style === "beodeul-longhouse") {
    const isShop = style === "beodeul-cabin-shop";
    const roofRows = 3;
    const floorRows = 2;
    const stories = Math.max(1, Math.min(4, options.height === undefined ? options.stories : Math.round((options.height - roofRows) / floorRows)));
    const width = wallWidth;
    const height = roofRows + stories * floorRows;
    const id = `quick_house_${style}_${wallWidth}_${stories}`;
    const cached = entries.get(id); if (cached) return cached;

    const rows = makeGrid(width, height);
    const { stampRows, overlayPart } = makeStampers(source, rows);
    const opaqueOut = opaqueOutRoofSet(source);
    const doorX = isShop ? width - 2 : Math.floor(width / 2);

    stampRows("bd-out-roof-l", 0, 0);
    for (let x = 1; x < width - 1; x++) stampRows(x % 4 === 3 ? "bd-out-roof-m2" : "bd-out-roof-m", x, 0);
    stampRows("bd-out-roof-r", width - 1, 0);
    if (isShop) {
      stampRows("bd-out-gable-3", width - 3, 0);
    }

    for (let floor = 0; floor < stories; floor++) {
      const ground = floor === stories - 1;
      const y = roofRows + floor * floorRows;
      for (let x = 0; x < width; x++) {
        let part: string;
        if (x === 0) part = "bd-out-log-l";
        else if (x === width - 1) part = "bd-out-log-r";
        else if (ground && x === doorX) part = isShop ? "bd-out-log-door-red" : "bd-out-log-door-blue";
        else if (isShop && x < width - 3) part = x % 2 === 1 ? "bd-out-log-arch" : "bd-out-log-wall";
        else if (!isShop && Math.abs(x - doorX) <= 1) part = "bd-out-log-wall";
        else part = x % 2 === 1 ? "bd-out-log-window-box" : "bd-out-log-window-shut";
        stampRows(part, x, y);
      }
    }

    overlayPart("bd-out-chimney", isShop ? Math.max(1, Math.floor((width - 3) / 2)) : Math.max(2, width - 3), 0, (t) => opaqueOut.has(t));
    if (isShop) {
      overlayPart("bd-out-hanging-sign", doorX, roofRows - 1);
    } else {
      overlayPart("bd-out-ivy", Math.max(1, doorX - 1), height - 2);
    }

    return finalize(id, `${BEODEUL_HOUSE_STYLES[style]} · 폭 ${width}칸 ${stories}층`, width, height, rows, roofRows, 0, width, height - roofRows, doorX);
  }

  // ── 6. 기존 표준 반목조(manor-a/b/lit) & 표준 통나무(log-green/blue/red) — 100% 하위 호환 ──
  const manor = style.startsWith("beodeul-manor-");
  const width = Math.max(wallWidth, Math.min(24, Math.round(options.roofWidth ?? wallWidth)));
  const wallX = Math.floor((width - wallWidth) / 2);
  const gabled = manor && options.roofForm !== "hip";
  const roofRows = Math.max(gabled ? 4 : 3, Math.min(12, Math.round(options.roofRows ?? (gabled ? 4 : 3))));
  const groundRows = manor ? 3 : 2, floorRows = 2;
  const stories = Math.max(1, Math.min(9, options.height === undefined ? options.stories : 1 + Math.round((options.height - roofRows - groundRows) / floorRows)));
  const height = roofRows + groundRows + (stories - 1) * floorRows;
  const id = `quick_house_${style}_${wallWidth}_${stories}${width === wallWidth && roofRows === 3 ? "" : `_roof${width}x${roofRows}`}${gabled ? "_joined_gable" : ""}`;
  const old = entries.get(id); if (old) return old;

  const rows = makeGrid(width, height);
  const { stampRows } = makeStampers(source, rows);
  const doorColumn = Math.floor(wallWidth / 2), doorX = wallX + doorColumn;
  const roofOffset = gabled ? 1 : 0;
  const roofSourceRows = [0, ...Array<number>(roofRows - roofOffset - 2).fill(1), 2];

  if (manor) {
    stampRows("bd-mpart-roof-l", 0, roofOffset, roofSourceRows);
    for (let x = 3; x < width - 3; x++) stampRows("bd-mpart-roof-m", x, roofOffset, roofSourceRows);
    stampRows("bd-mpart-roof-r", width - 3, roofOffset, roofSourceRows);
    if (gabled) {
      const gx = Math.max(0, Math.min(width - 5, doorX - 2));
      const gablePart = source.get("bd-mpart-gable")!;
      const opaqueRoofTiles = opaqueManorRoofSet(source);
      for (let dy = 0; dy < gablePart.height; dy += 1) {
        const gRow = gablePart.rows[dy]!;
        const y = roofRows - 4 + dy;
        for (let dx = 0; dx < gablePart.width; dx += 1) {
          const lower = gRow.tiles[dx]!;
          const upper = gRow.upperTiles?.[dx] ?? -1;
          const x = gx + dx;
          if (lower >= 0) rows[y]!.tiles[x] = lower;
          if (upper >= 0) {
            const prevUpper = rows[y]!.upperTiles[x]!;
            if ((dy === 1 || dy === 2) && opaqueRoofTiles.has(prevUpper)) {
              rows[y]!.tiles[x] = prevUpper;
            }
            if (dy === 1 && (dx === 0 || dx === 4) && prevUpper >= 0 && !opaqueRoofTiles.has(prevUpper)) {
              continue;
            }
            rows[y]!.upperTiles[x] = upper;
          }
        }
      }
    }
    const variant = style.slice("beodeul-manor-".length);
    for (let floor = 0; floor < stories; floor++) {
      const ground = floor === stories - 1, sourceRows = ground ? [2, 3, 4] : [0, 1], y = roofRows + floor * floorRows;
      for (let x = 0; x < wallWidth; x++) {
        const side = x < doorColumn ? "l" : "r", window = x % 2 === 0;
        stampRows(`bd-mpart-bay-${window ? `win-${variant}` : "plain"}-${side}`, wallX + x, y, sourceRows);
      }
      stampRows("bd-mpart-door-bay", doorX - 1, y, sourceRows);
    }
  } else {
    stampRows("bd-out-roof-hl", 0, 0, roofSourceRows);
    for (let x = 1; x < width - 1; x++) stampRows(x % 4 === 3 ? "bd-out-roof-m2" : "bd-out-roof-m", x, 0, roofSourceRows);
    stampRows("bd-out-roof-hr", width - 1, 0, roofSourceRows);
    for (let floor = 0; floor < stories; floor++) {
      const y = roofRows + floor * floorRows;
      for (let x = 0; x < wallWidth; x++) stampRows(x === 0 ? "bd-out-log-l" : x === wallWidth - 1 ? "bd-out-log-r"
        : x === doorColumn && floor === stories - 1 ? `bd-out-log-door-${style.slice("beodeul-log-".length)}`
        : x === doorColumn || Math.abs(x - doorColumn) === 1 ? "bd-out-log-wall"
        : x % 2 === 0 ? "bd-out-log-window-box" : "bd-out-log-window-shut", wallX + x, y);
    }
  }
  return finalize(id, `${BEODEUL_HOUSE_STYLES[style]} · 벽 ${wallWidth}칸 ${stories}층 · ${gabled ? "박공" : "모임"} 지붕 ${width}×${roofRows}칸`, width, height, rows, roofRows, wallX, wallWidth, height - roofRows, doorX);
}

