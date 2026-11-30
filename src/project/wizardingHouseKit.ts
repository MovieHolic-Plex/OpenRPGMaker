import type { StructureKitDef } from "@/project/types";
import rawParts from "@/assets/wizardingHouseParts.json" with { type: "json" };

export type WizardingWallMaterial =
  | "gothic-ashlar"
  | "tudor-cream"
  | "dark-brick"
  | "slate-tower"
  | "glass-conservatory";

export type WizardingRoofMaterial =
  | "slate"
  | "amethyst"
  | "verdigris"
  | "crimson"
  | "mint"
  | "snow-slate"
  | "snow-timber"
  | "glass-arch";

export type WizardingHouseShape =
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
  | "conservatory"
  | "conservatory_T";

export type WizardingAddonStampId =
  | "win-gothic-lancet"
  | "win-gothic-rose"
  | "win-tudor-lattice"
  | "win-arched-stone"
  | "bay-tomes"
  | "bay-potions"
  | "bay-sweets"
  | "bay-artifacts"
  | "door-gothic-double"
  | "door-castle-single"
  | "door-shop-wood"
  | "door-conservatory"
  | "roof-dormer"
  | "roof-chimney-stone"
  | "roof-chimney-brick"
  | "turret-cone-slate"
  | "parapet-crenel"
  | "sign-hanging-iron";

export interface WizardingHouseTemplateMeta {
  readonly id: string;
  readonly name: string;
  readonly shape: WizardingHouseShape;
  readonly width: number;
  readonly height: number;
  readonly wall: WizardingWallMaterial;
  readonly roof: WizardingRoofMaterial;
  readonly snow: boolean;
  readonly doorDx: number;
  readonly doorDy: number;
  readonly doorW: number;
  readonly tags: readonly string[];
}

export interface WizardingAddonPlacement {
  readonly stamp: WizardingAddonStampId;
  readonly dx: number;
  readonly dy: number;
}

export interface WizardingCustomHouseSpec {
  readonly id?: string;
  readonly name?: string;
  readonly width: number;
  readonly height: number;
  readonly shape?: "rect" | "gable" | "dutch_gable" | "L_left" | "L_right" | "T_center" | "U_court" | "parapet_keep" | "conservatory";
  readonly wall: WizardingWallMaterial;
  readonly roof: WizardingRoofMaterial;
  readonly roofHeight?: number;
  readonly jettyRow?: number;
  readonly postCols?: readonly number[];
  readonly snowForecourt?: boolean;
  readonly doorStamp?: "door-shop-wood" | "door-castle-single" | "door-gothic-double" | "door-conservatory";
  readonly doorDx?: number;
  readonly doorDy?: number;
  readonly addons?: readonly WizardingAddonPlacement[];
}

interface RawHousePartsDoc {
  readonly version: number;
  readonly tilesetId: string;
  readonly walls: Readonly<Record<WizardingWallMaterial, readonly (readonly number[])[]>>;
  readonly jetty: readonly number[];
  readonly parapet: readonly number[];
  readonly roofs: Readonly<Record<WizardingRoofMaterial, readonly (readonly number[])[]>>;
  readonly stamps: Readonly<Record<WizardingAddonStampId, readonly (readonly number[])[]>>;
  readonly forecourts: Readonly<{ stone: number; snow: number }>;
  readonly houses: readonly WizardingHouseTemplateMeta[];
}

const PARTS = rawParts as unknown as RawHousePartsDoc;

export const WIZARDING_HOUSE_TEMPLATES: readonly WizardingHouseTemplateMeta[] = PARTS.houses;

export const WIZARDING_WALL_MATERIALS: readonly WizardingWallMaterial[] = [
  "gothic-ashlar",
  "tudor-cream",
  "dark-brick",
  "slate-tower",
  "glass-conservatory",
];

export const WIZARDING_ROOF_MATERIALS: readonly WizardingRoofMaterial[] = [
  "slate",
  "amethyst",
  "verdigris",
  "crimson",
  "mint",
  "snow-slate",
  "snow-timber",
  "glass-arch",
];

/**
 * Assemble an arbitrary tile-modular Wizarding house, shop, L/T/U manor, castle keep, or glasshouse
 * into a 2-layer `StructureKitDef` (`tiles` = solid walls/roofs/forecourts, `upperTiles` = ridges/windows/bays/doors/turrets).
 */
export function assembleWizardingHouse(spec: WizardingCustomHouseSpec): StructureKitDef {
  const W = Math.max(4, Math.min(16, Math.floor(spec.width)));
  const H = Math.max(5, Math.min(12, Math.floor(spec.height)));
  const shape = spec.shape ?? (spec.wall === "glass-conservatory" ? "conservatory" : "gable");
  const rh = Math.max(2, Math.min(4, spec.roofHeight ?? 3));
  const postSet = new Set<number>(spec.postCols ?? []);

  const lower: number[][] = Array.from({ length: H }, () => new Array<number>(W).fill(-1));
  const upper: number[][] = Array.from({ length: H }, () => new Array<number>(W).fill(-1));

  const putWallBox = (wMat: WizardingWallMaterial, x0: number, y0: number, bw: number, bh: number, jettyRel?: number) => {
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
      const wRow = wMat === "glass-conservatory"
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

  const putRoofBox = (rMat: WizardingRoofMaterial, x0: number, y0: number, rw: number, rbh: number, withGable: boolean) => {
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
    if (withGable && rMat !== "glass-arch" && rw >= 3) {
      const gx0 = x0 + Math.floor((rw - 3) / 2);
      const gy0 = y0 + rbh - 2;
      for (let dx = 0; dx < 3; dx++) {
        if (gy0 === 0) {
          upper[0]![gx0 + dx] = rGrid[0]![3 + dx]!;
        } else if (gy0 > 0 && gy0 < H) {
          upper[gy0]![gx0 + dx] = rGrid[0]![3 + dx]!;
        }
        if (gy0 + 1 >= 0 && gy0 + 1 < H) lower[gy0 + 1]![gx0 + dx] = rGrid[1]![3 + dx]!;
      }
    }
  };

  const putSouthWing = (wx0: number, wingWallH: number) => {
    const rGrid = PARTS.roofs[spec.roof];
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

  const putStamp = (stampId: WizardingAddonStampId, dx: number, dy: number) => {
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

  const doorStamp = spec.doorStamp
    ?? (spec.wall === "glass-conservatory" ? "door-conservatory" : W >= 7 ? "door-gothic-double" : "door-shop-wood");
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

  const id = spec.id ?? `wz-v5-custom-${spec.wall}-${spec.roof}-${W}x${H}`;
  const name = spec.name ?? `맞춤 조립 건물 (${W}×${H})`;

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
      description: `${name} — 모듈형 외벽(${spec.wall})·지붕(${spec.roof}) 타일 조립 건물.`,
      placementRules: "출입문 아래 접근칸을 길로 연결한다.",
      tags: ["wizarding", "building", "modular-house", shape],
      role: "building",
      repeatability: "fixed",
      layerHome: "upper",
      themes: ["마법 학교"],
      origin: "ai",
      confidence: "high",
    },
  };
}
