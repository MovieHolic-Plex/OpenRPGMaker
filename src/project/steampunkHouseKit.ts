import type { StructureKitDef } from "@/project/types";
import rawParts from "@/assets/steampunkHouseParts.json" with { type: "json" };

export type SteampunkWallMaterial =
  | "victorian-brick"
  | "brass-iron"
  | "soot-ashlar"
  | "timber-industrial"
  | "copper-arcade"
  | "bath-honey-stone"
  | "oxblood-glazed"
  | "prussian-enamel-iron"
  | "racing-green-arcade"
  | "burnished-copper-plate"
  | "sage-half-timber"
  | "portland-imperial";

export type SteampunkRoofMaterial =
  | "soot-slate"
  | "verdigris-copper"
  | "rusted-iron"
  | "mansard-lead"
  | "crimson-tile"
  | "sawtooth-glass"
  | "copper-vault"
  | "welsh-plum-slate"
  | "burnished-copper-seam"
  | "prussian-mansard"
  | "emerald-glazed-tile";

export type SteampunkHouseShape =
  | "rect"
  | "gable"
  | "flush_gable"
  | "dutch_gable"
  | "twin_gable"
  | "triple_gable"
  | "L_left"
  | "L_right"
  | "T_center"
  | "U_court"
  | "parapet_keep"
  | "left_turret"
  | "right_turret"
  | "conservatory"
  | "conservatory_T";

export type SteampunkAddonStampId =
  | "win-factory-arch"
  | "win-victorian-sash"
  | "win-brass-clock"
  | "win-brass-porthole"
  | "bay-clockmaker"
  | "bay-automaton"
  | "bay-apothecary"
  | "bay-bakery"
  | "bay-bookshop"
  | "bay-haberdasher"
  | "door-iron-double"
  | "door-victorian-pub"
  | "door-shop-brass"
  | "door-arcade-glass"
  | "roof-dormer"
  | "roof-smokestack-brick"
  | "roof-exhaust-brass"
  | "wall-steam-pipe"
  | "turret-belfry-copper"
  | "sign-gear-hanging";

export interface SteampunkHouseTemplateMeta {
  readonly id: string;
  readonly name: string;
  readonly shape: SteampunkHouseShape;
  readonly width: number;
  readonly height: number;
  readonly wall: SteampunkWallMaterial;
  readonly roof: SteampunkRoofMaterial;
  readonly doorDx: number;
  readonly doorDy: number;
  readonly doorW: number;
  readonly tags: readonly string[];
}

export interface SteampunkAddonPlacement {
  readonly stamp: SteampunkAddonStampId;
  readonly dx: number;
  readonly dy: number;
}

export interface SteampunkCustomHouseSpec {
  readonly id?: string;
  readonly name?: string;
  readonly width: number;
  readonly height: number;
  readonly shape?:
    | "rect"
    | "gable"
    | "dutch_gable"
    | "L_left"
    | "L_right"
    | "T_center"
    | "U_court"
    | "parapet_keep"
    | "conservatory";
  readonly wall: SteampunkWallMaterial;
  readonly roof: SteampunkRoofMaterial;
  readonly roofHeight?: number;
  readonly jettyRow?: number;
  readonly postCols?: readonly number[];
  readonly doorStamp?: "door-shop-brass" | "door-victorian-pub" | "door-iron-double" | "door-arcade-glass";
  readonly doorDx?: number;
  readonly doorDy?: number;
  readonly addons?: readonly SteampunkAddonPlacement[];
}

interface RawSteampunkHousePartsDoc {
  readonly version: number;
  readonly tilesetId: string;
  readonly walls: Readonly<Record<SteampunkWallMaterial, readonly (readonly number[])[]>>;
  readonly jetty: readonly number[];
  readonly parapet: readonly number[];
  readonly roofs: Readonly<Record<SteampunkRoofMaterial, readonly (readonly number[])[]>>;
  readonly stamps: Readonly<Record<SteampunkAddonStampId, readonly (readonly number[])[]>>;
  readonly houses: readonly SteampunkHouseTemplateMeta[];
}

const PARTS = rawParts as unknown as RawSteampunkHousePartsDoc;

export const STEAMPUNK_HOUSE_TEMPLATES: readonly SteampunkHouseTemplateMeta[] = PARTS.houses;

export const STEAMPUNK_WALL_MATERIALS: readonly SteampunkWallMaterial[] = [
  "victorian-brick",
  "brass-iron",
  "soot-ashlar",
  "timber-industrial",
  "copper-arcade",
  "bath-honey-stone",
  "oxblood-glazed",
  "prussian-enamel-iron",
  "racing-green-arcade",
  "burnished-copper-plate",
  "sage-half-timber",
  "portland-imperial",
];

export const STEAMPUNK_ROOF_MATERIALS: readonly SteampunkRoofMaterial[] = [
  "soot-slate",
  "verdigris-copper",
  "rusted-iron",
  "mansard-lead",
  "crimson-tile",
  "sawtooth-glass",
  "copper-vault",
  "welsh-plum-slate",
  "burnished-copper-seam",
  "prussian-mansard",
  "emerald-glazed-tile",
];

/**
 * Assemble an arbitrary tile-modular Victorian Steampunk shop, rowhouse, L/T/U guildhall, boiler keep, or copper-glass arcade
 * into a 2-layer `StructureKitDef` (`tiles` = solid walls/roofs, `upperTiles` = ridges/windows/bays/doors/stacks/turrets).
 */
export function assembleSteampunkHouse(spec: SteampunkCustomHouseSpec): StructureKitDef {
  const W = Math.max(4, Math.min(16, Math.floor(spec.width)));
  const H = Math.max(5, Math.min(12, Math.floor(spec.height)));
  const shape = spec.shape ?? (spec.wall === "copper-arcade" ? "conservatory" : "gable");
  const rh = Math.max(2, Math.min(4, spec.roofHeight ?? 3));
  const postSet = new Set<number>(spec.postCols ?? []);

  const lower: number[][] = Array.from({ length: H }, () => new Array<number>(W).fill(-1));
  const upper: number[][] = Array.from({ length: H }, () => new Array<number>(W).fill(-1));

  const putWallBox = (wMat: SteampunkWallMaterial, x0: number, y0: number, bw: number, bh: number, jettyRel?: number) => {
    const wGrid = PARTS.walls[wMat];
    for (let ry = 0; ry < bh; ry++) {
      const gy = y0 + ry;
      if (gy < 0 || gy >= H) continue;
      if (jettyRel !== undefined && ry === jettyRel) {
        for (let rx = 0; rx < bw; rx++) {
          const gx = x0 + rx;
          if (gx >= 0 && gx < W) {
            lower[gy]![gx] = PARTS.jetty[rx === 0 ? 0 : rx === bw - 1 ? 2 : 1]!;
          }
        }
        continue;
      }
      const wRow = wMat === "copper-arcade"
        ? (ry < bh - 1 ? 0 : 1)
        : (ry === 0 ? 0 : ry === bh - 1 ? 2 : 1);
      for (let rx = 0; rx < bw; rx++) {
        const gx = x0 + rx;
        if (gx < 0 || gx >= W) continue;
        const wCol = rx === 0 ? 0 : rx === bw - 1 ? 3 : postSet.has(rx) ? 2 : 1;
        lower[gy]![gx] = wGrid[wRow]![wCol]!;
      }
    }
  };

  const putRoofBox = (rMat: SteampunkRoofMaterial, x0: number, y0: number, rw: number, rbh: number, withGable: boolean) => {
    const rGrid = PARTS.roofs[rMat];
    for (let ry = 0; ry < rbh; ry++) {
      const gy = y0 + ry;
      if (gy < 0 || gy >= H) continue;
      const rRow = ry === 0 ? 0 : ry === rbh - 1 ? 2 : 1;
      for (let rx = 0; rx < rw; rx++) {
        const gx = x0 + rx;
        if (gx < 0 || gx >= W) continue;
        const rCol = rx === 0 ? 0 : rx === rw - 1 ? 2 : 1;
        const tid = rGrid[rRow]![rCol]!;
        if (rRow === 0) {
          upper[gy]![gx] = tid;
        } else {
          lower[gy]![gx] = tid;
        }
      }
    }
    // Always seat front gable flush on top of the front wall (`gy = y0 + rbh - 2 .. y0 + rbh - 1`)!
    if (withGable && rMat !== "copper-vault" && rw >= 3) {
      const gx0 = x0 + Math.floor((rw - 3) / 2);
      const gy0 = y0 + rbh - 2;
      for (let dx = 0; dx < 3; dx++) {
        if (gy0 >= 0 && gy0 < H) {
          upper[gy0]![gx0 + dx] = rGrid[0]![3 + dx]!;
        }
        if (gy0 + 1 >= 0 && gy0 + 1 < H) {
          lower[gy0 + 1]![gx0 + dx] = rGrid[1]![3 + dx]!;
        }
      }
    }
  };

  const putSouthWing = (wx0: number, wingWallH: number) => {
    const rGrid = PARTS.roofs[spec.roof === "copper-vault" ? "verdigris-copper" : spec.roof];
    const joinY = rh - 1;
    const wingEaveY = H - wingWallH - 1;
    const leftVal = wx0 === 0 ? rGrid[1]![0]! : rGrid[2]![3]!;
    const rightVal = wx0 + 3 === W ? rGrid[1]![2]! : rGrid[2]![5]!;
    lower[joinY]![wx0] = leftVal;
    lower[joinY]![wx0 + 1] = rGrid[2]![4]!;
    lower[joinY]![wx0 + 2] = rightVal;
    for (let ry = joinY + 1; ry < wingEaveY; ry++) {
      lower[ry]![wx0] = rGrid[1]![0]!;
      lower[ry]![wx0 + 1] = rGrid[2]![4]!;
      lower[ry]![wx0 + 2] = rGrid[1]![2]!;
    }
    lower[wingEaveY]![wx0] = rGrid[2]![0]!;
    lower[wingEaveY]![wx0 + 1] = rGrid[2]![1]!;
    lower[wingEaveY]![wx0 + 2] = rGrid[2]![2]!;
    putWallBox(spec.wall, wx0, wingEaveY + 1, 3, wingWallH);
  };

  const putStamp = (stampId: SteampunkAddonStampId, dx: number, dy: number) => {
    const sGrid = PARTS.stamps[stampId];
    if (!sGrid) return;
    for (let sy = 0; sy < sGrid.length; sy++) {
      const gy = dy + sy;
      if (gy < 0 || gy >= H) continue;
      const sRow = sGrid[sy]!;
      for (let sx = 0; sx < sRow.length; sx++) {
        const gx = dx + sx;
        const tid = sRow[sx] ?? -1;
        if (gx >= 0 && gx < W && tid >= 0) {
          upper[gy]![gx] = tid;
        }
      }
    }
  };

  const isMultiWing = shape === "L_left" || shape === "L_right" || shape === "T_center" || shape === "U_court";
  const mainWallH = isMultiWing ? 3 : H - rh;
  putWallBox(spec.wall, 0, rh, W, mainWallH, spec.jettyRow);
  putRoofBox(spec.roof, 0, 0, W, rh, shape === "gable" || shape === "dutch_gable" || (shape === "U_court" && W >= 9));

  if (shape === "parapet_keep") {
    for (let rx = 0; rx < W; rx++) {
      upper[0]![rx] = PARTS.parapet[rx === 0 ? 0 : rx === W - 1 ? 2 : 1]!;
      upper[rh - 1]![rx] = PARTS.parapet[rx === 0 ? 0 : rx === W - 1 ? 2 : 1]!;
    }
  } else if (isMultiWing) {
    // Leave outside-polygon forecourt cells transparent (-1) so live map autotiles flow seamlessly!
    if (shape === "L_left") {
      putSouthWing(0, 3);
    } else if (shape === "L_right") {
      putSouthWing(W - 3, 3);
    } else if (shape === "T_center") {
      putSouthWing(Math.floor((W - 3) / 2), 3);
    } else if (shape === "U_court") {
      putSouthWing(0, 3);
      putSouthWing(W - 3, 3);
    }
  }

  for (const ad of spec.addons ?? []) {
    putStamp(ad.stamp, ad.dx, ad.dy);
  }

  // Ensure south parapet iron railing occludes any roof smokestack/exhaust bases on parapet_keep
  if (shape === "parapet_keep") {
    for (let rx = 0; rx < W; rx++) {
      upper[rh - 1]![rx] = PARTS.parapet[rx === 0 ? 0 : rx === W - 1 ? 2 : 1]!;
    }
  }

  const doorStamp = spec.doorStamp
    ?? (spec.wall === "copper-arcade"
      ? "door-arcade-glass"
      : W >= 7
        ? (spec.wall === "brass-iron" || spec.roof === "sawtooth-glass" ? "door-iron-double" : "door-victorian-pub")
        : "door-shop-brass");
  const dGrid = PARTS.stamps[doorStamp];
  const doorH = dGrid.length;
  const doorW = dGrid[0]?.length ?? 1;
  const defaultDoorDy = (shape === "L_left" || shape === "L_right" || shape === "U_court")
    ? rh + mainWallH - 1
    : H - 1;
  const doorDy = spec.doorDy ?? defaultDoorDy;
  const defaultDoorDx = shape === "L_left"
    ? Math.min(W - doorW - 1, Math.max(3, Math.floor((W + 3 - doorW) / 2)))
    : shape === "L_right"
      ? Math.max(1, Math.floor((W - 3 - doorW) / 2))
      : Math.floor((W - doorW) / 2);
  const doorDx = spec.doorDx ?? defaultDoorDx;
  putStamp(doorStamp, doorDx, doorDy - doorH + 1);

  const id = spec.id ?? `sp-v2-custom-${spec.wall}-${spec.roof}-${W}x${H}`;
  const name = spec.name ?? `맞춤 스팀펑크 조립 건물 (${W}×${H})`;

  return {
    id,
    kind: "section",
    name,
    width: W,
    height: H,
    tileSize: 16,
    rows: Array.from({ length: H }, (_, ry) => ({
      tiles: lower[ry]!,
      upperTiles: upper[ry]!,
    })),
    parts: [{ id: "door", kind: "entrance", dx: doorDx, dy: doorDy, w: doorW, h: 1, note: "출입구" }],
    learnedFrom: "db-authored",
    ai: {
      description: `${name} — 빅토리아 스팀펑크 모듈형 외벽(${spec.wall})·지붕(${spec.roof}) 타일 조립 건물.`,
      placementRules: "출입문 아래 접근칸을 길로 연결한다.",
      tags: ["steampunk", "building", "modular-house", shape],
      role: "building",
      repeatability: "fixed",
      layerHome: "upper",
      themes: ["스팀펑크"],
      origin: "ai",
      confidence: "high",
    },
  };
}
