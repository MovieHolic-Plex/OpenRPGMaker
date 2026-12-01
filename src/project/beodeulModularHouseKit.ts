import type { StructureKitDef, StructureKitPart } from "@/project/types";
import rawParts from "@/assets/beodeulModularHouseParts.json" with { type: "json" };

export type BeodeulV7WallMaterial =
  | "halftimber-plaster"
  | "log-cabin"
  | "cream-limestone"
  | "red-shop-brick"
  | "gothic-blackstone"
  | "fortress-rubble"
  | "golden-relief"
  | "sanctuary-marble"
  | "imperial-bicolor"
  | "glass-atelier";

export type BeodeulV7JettyBandId = "band-jetty-oak" | "band-stone-cornice";
export type BeodeulV7ParapetBandId = "parapet-crenel-dark" | "parapet-balustrade-white";
export type BeodeulV7ArcadeBandId = "arcade-stone" | "arcade-timber";

export type BeodeulV7BandId =
  | BeodeulV7JettyBandId
  | BeodeulV7ParapetBandId
  | BeodeulV7ArcadeBandId;

export type BeodeulV7RoofMaterial =
  | "thatch-straw"
  | "terracotta-tile"
  | "slate-bluegrey"
  | "snow-heavy"
  | "cobalt-academy"
  | "verdigris-atelier"
  | "gothic-obsidian"
  | "golden-gilded"
  | "mossy-ruin-slab"
  | "glass-vault";

export type BeodeulV7CapId =
  | "cap-dome-lapis"
  | "cap-dome-marble"
  | "cap-spire-gothic"
  | "cap-turret-slate"
  | "cap-turret-terracotta"
  | "cap-belfry-arch";

export type BeodeulV7DoorStampId =
  | "door-cottage-oak"
  | "door-inn-arched"
  | "door-shop-glazed"
  | "door-fortress-iron"
  | "door-cathedral-gothic"
  | "door-golden-ornate"
  | "door-arcane-seal"
  | "door-portcullis-gate";

export type BeodeulV7StampId =
  | BeodeulV7DoorStampId
  | "win-wood-shutter"
  | "win-warm-lantern"
  | "win-stone-lancet"
  | "win-gothic-rose"
  | "win-atelier-round"
  | "win-balcony-iron"
  | "bay-grimoire-shop"
  | "bay-alchemy-herbs"
  | "bay-bakery-bread"
  | "bay-armory-blades"
  | "roof-dormer-slate"
  | "roof-dormer-terracotta"
  | "chimney-stone-smoke"
  | "chimney-brick-twin"
  | "addon-abyss-windmill"
  | "addon-gargoyle-eave"
  | "sign-inn-mug"
  | "sign-guild-swords"
  | "sign-magic-quill"
  | "sign-potion-flask"
  | "sign-smith-anvil"
  | "sign-bistro-pot"
  | "awning-stripe-red"
  | "awning-stripe-green";

export type BeodeulV7HouseShape =
  | "rect"
  | "gable"
  | "twin_gable"
  | "triple_gable"
  | "L_left"
  | "L_right"
  | "T_center"
  | "U_court"
  | "parapet_keep"
  | "dome_palace"
  | "arcade_hall"
  | "atelier_glasshouse";

export interface BeodeulV7AddonPlacement {
  readonly stamp: BeodeulV7StampId;
  readonly dx: number;
  readonly dy: number;
}

export interface BeodeulV7CapPlacement {
  readonly cap: BeodeulV7CapId;
  readonly dx: number;
  readonly dy: number;
}

export interface BeodeulV7HouseSpec {
  readonly id?: string;
  readonly name?: string;
  readonly description?: string;
  readonly width: number;
  readonly height: number;
  readonly shape?: BeodeulV7HouseShape;
  readonly wall: BeodeulV7WallMaterial;
  readonly roof: BeodeulV7RoofMaterial;
  readonly roofHeight?: number;
  readonly wingWidth?: number;
  readonly jettyBand?: BeodeulV7JettyBandId;
  readonly jettyRow?: number;
  readonly groundArcade?: BeodeulV7ArcadeBandId;
  readonly parapet?: BeodeulV7ParapetBandId;
  readonly postCols?: readonly number[];
  readonly cap?: BeodeulV7CapId;
  readonly caps?: readonly BeodeulV7CapPlacement[];
  readonly doorStamp?: BeodeulV7DoorStampId | null;
  readonly doorDx?: number;
  readonly doorDy?: number;
  readonly addons?: readonly BeodeulV7AddonPlacement[];
  readonly tags?: readonly string[];
  readonly themes?: readonly string[];
}

export interface BeodeulV7HouseTemplateMeta {
  readonly id: string;
  readonly name: string;
  readonly description?: string;
  readonly shape: BeodeulV7HouseShape;
  readonly width: number;
  readonly height: number;
  readonly wall: BeodeulV7WallMaterial;
  readonly roof: BeodeulV7RoofMaterial;
  readonly doorStamp?: BeodeulV7DoorStampId | null;
  readonly doorDx: number;
  readonly doorDy: number;
  readonly doorW: number;
  readonly tags: readonly string[];
}

export interface BeodeulV7HousePartsDoc {
  readonly version: number;
  readonly tilesetId: string;
  readonly walls: Readonly<Record<BeodeulV7WallMaterial, readonly (readonly number[])[]>>;
  readonly bands: Readonly<Record<BeodeulV7BandId, readonly (readonly number[])[]>>;
  readonly roofs: Readonly<Record<BeodeulV7RoofMaterial, readonly (readonly number[])[]>>;
  readonly caps: Readonly<Record<BeodeulV7CapId, readonly (readonly number[])[]>>;
  readonly stamps: Readonly<Record<BeodeulV7StampId, readonly (readonly number[])[]>>;
  readonly houses?: readonly BeodeulV7HouseTemplateMeta[];
}

export interface BeodeulV7InteriorRoomItem {
  readonly role: string;
  readonly itemId: string;
  readonly x: number;
  readonly y: number;
  readonly note?: string;
}

export interface BeodeulV7InteriorRoomZone {
  readonly id: string;
  readonly label: string;
  readonly x: number;
  readonly y: number;
  readonly w: number;
  readonly h: number;
}

export interface BeodeulV7InteriorRoomSpec {
  readonly id: string;
  readonly name: string;
  readonly description: string;
  readonly kind: string;
  readonly theme: string;
  readonly width: number;
  readonly height: number;
  readonly floorMaterial: string;
  readonly wallMaterial: string;
  readonly entryTile: Readonly<{ x: number; y: number }>;
  readonly recommendedBuildingIds: readonly string[];
  readonly zones: readonly BeodeulV7InteriorRoomZone[];
  readonly furniture: readonly BeodeulV7InteriorRoomItem[];
  readonly lighting: string;
  readonly tags: readonly string[];
}

const DEFAULT_PARTS = rawParts as unknown as BeodeulV7HousePartsDoc;

export const BEODEUL_V7_HOUSE_TEMPLATES: readonly BeodeulV7HouseTemplateMeta[] =
  DEFAULT_PARTS.houses ?? [];

export const BEODEUL_V7_WALL_MATERIALS: readonly BeodeulV7WallMaterial[] = [
  "halftimber-plaster",
  "log-cabin",
  "cream-limestone",
  "red-shop-brick",
  "gothic-blackstone",
  "fortress-rubble",
  "golden-relief",
  "sanctuary-marble",
  "imperial-bicolor",
  "glass-atelier",
];

export const BEODEUL_V7_BAND_IDS: readonly BeodeulV7BandId[] = [
  "band-jetty-oak",
  "band-stone-cornice",
  "parapet-crenel-dark",
  "parapet-balustrade-white",
  "arcade-stone",
  "arcade-timber",
];

export const BEODEUL_V7_ROOF_MATERIALS: readonly BeodeulV7RoofMaterial[] = [
  "thatch-straw",
  "terracotta-tile",
  "slate-bluegrey",
  "snow-heavy",
  "cobalt-academy",
  "verdigris-atelier",
  "gothic-obsidian",
  "golden-gilded",
  "mossy-ruin-slab",
  "glass-vault",
];

export const BEODEUL_V7_CAP_IDS: readonly BeodeulV7CapId[] = [
  "cap-dome-lapis",
  "cap-dome-marble",
  "cap-spire-gothic",
  "cap-turret-slate",
  "cap-turret-terracotta",
  "cap-belfry-arch",
];

export const BEODEUL_V7_DOOR_STAMPS: readonly BeodeulV7DoorStampId[] = [
  "door-cottage-oak",
  "door-inn-arched",
  "door-shop-glazed",
  "door-fortress-iron",
  "door-cathedral-gothic",
  "door-golden-ornate",
  "door-arcane-seal",
  "door-portcullis-gate",
];

export const BEODEUL_V7_STAMP_IDS: readonly BeodeulV7StampId[] = [
  ...BEODEUL_V7_DOOR_STAMPS,
  "win-wood-shutter",
  "win-warm-lantern",
  "win-stone-lancet",
  "win-gothic-rose",
  "win-atelier-round",
  "win-balcony-iron",
  "bay-grimoire-shop",
  "bay-alchemy-herbs",
  "bay-bakery-bread",
  "bay-armory-blades",
  "roof-dormer-slate",
  "roof-dormer-terracotta",
  "chimney-stone-smoke",
  "chimney-brick-twin",
  "addon-abyss-windmill",
  "addon-gargoyle-eave",
  "sign-inn-mug",
  "sign-guild-swords",
  "sign-magic-quill",
  "sign-potion-flask",
  "sign-smith-anvil",
  "sign-bistro-pot",
  "awning-stripe-red",
  "awning-stripe-green",
];

export const BEODEUL_V7_HOUSE_SHAPES: readonly BeodeulV7HouseShape[] = [
  "rect",
  "gable",
  "twin_gable",
  "triple_gable",
  "L_left",
  "L_right",
  "T_center",
  "U_court",
  "parapet_keep",
  "dome_palace",
  "arcade_hall",
  "atelier_glasshouse",
];

function pickDefaultDoorStamp(
  spec: BeodeulV7HouseSpec,
  width: number,
  shape: BeodeulV7HouseShape,
): BeodeulV7DoorStampId {
  if (spec.wall === "glass-atelier" || shape === "atelier_glasshouse") {
    return "door-shop-glazed";
  }
  if (shape === "parapet_keep") {
    return width >= 8 ? "door-portcullis-gate" : "door-fortress-iron";
  }
  if (spec.wall === "gothic-blackstone") {
    return width >= 7 ? "door-cathedral-gothic" : "door-inn-arched";
  }
  if (spec.wall === "golden-relief" || spec.wall === "imperial-bicolor" || spec.wall === "sanctuary-marble") {
    return width >= 7 ? "door-golden-ornate" : "door-inn-arched";
  }
  if (spec.roof === "cobalt-academy" && width >= 7) {
    return "door-arcane-seal";
  }
  if (spec.wall === "fortress-rubble") {
    return width >= 7 ? "door-fortress-iron" : "door-cottage-oak";
  }
  if (spec.wall === "red-shop-brick") {
    return "door-shop-glazed";
  }
  return width >= 8 ? "door-inn-arched" : "door-cottage-oak";
}

function pickDefaultDomeCap(spec: BeodeulV7HouseSpec): "cap-dome-lapis" | "cap-dome-marble" {
  if (
    spec.wall === "sanctuary-marble" ||
    spec.wall === "imperial-bicolor" ||
    spec.wall === "glass-atelier" ||
    spec.roof === "glass-vault" ||
    spec.roof === "snow-heavy"
  ) {
    return "cap-dome-marble";
  }
  return "cap-dome-lapis";
}

function computeGableOffsets(
  shape: BeodeulV7HouseShape,
  width: number,
  roof: BeodeulV7RoofMaterial,
  hasCenteredDome: boolean,
): number[] {
  if (roof === "glass-vault" || width < 3) return [];
  if (shape === "gable") {
    return [Math.floor((width - 3) / 2)];
  }
  if (shape === "twin_gable") {
    if (width < 6) return [Math.floor((width - 3) / 2)];
    const gx0 = width >= 8 ? Math.floor((width - 6) / 3) : 0;
    const gx1 = width - 3 - gx0;
    return [gx0, gx1];
  }
  if (shape === "triple_gable") {
    if (width < 9) {
      return computeGableOffsets("twin_gable", width, roof, hasCenteredDome);
    }
    const gxMid = Math.floor((width - 3) / 2);
    const gxLeft = width >= 11 ? Math.max(1, Math.floor((gxMid - 3) / 2)) : 0;
    const gxRight = width - 3 - gxLeft;
    return [gxLeft, gxMid, gxRight];
  }
  if ((shape === "U_court" || shape === "arcade_hall") && width >= 9 && !hasCenteredDome) {
    return [Math.floor((width - 3) / 2)];
  }
  return [];
}

/**
 * Assemble an arbitrary tile-modular Beodeul v7 fantasy building (`4×5` village cottages up to `18×12`
 * multi-wing guild inns, academies, cathedrals, fortresses, palaces, arcade halls, and glasshouses)
 * into a 2-layer `StructureKitDef` (`tiles` = lower solid walls/roofs/arcades/jetties,
 * `upperTiles` = top ridges/front gables/parapets/caps/doors/windows/bays/signs/awnings).
 */
export function assembleBeodeulModularHouse(
  spec: BeodeulV7HouseSpec,
  parts: BeodeulV7HousePartsDoc = DEFAULT_PARTS,
): StructureKitDef {
  const W = Math.max(4, Math.min(18, Math.floor(spec.width)));
  const H = Math.max(5, Math.min(12, Math.floor(spec.height)));
  const shape: BeodeulV7HouseShape =
    spec.shape ?? (spec.wall === "glass-atelier" ? "atelier_glasshouse" : "gable");
  const rh = Math.max(2, Math.min(Math.min(4, H - 2), Math.floor(spec.roofHeight ?? 3)));
  const postSet = new Set<number>(spec.postCols ?? []);

  const lower: number[][] = Array.from({ length: H }, () => new Array<number>(W).fill(-1));
  const upper: number[][] = Array.from({ length: H }, () => new Array<number>(W).fill(-1));

  const putBandRow = (
    bandId: BeodeulV7JettyBandId | BeodeulV7ParapetBandId,
    x0: number,
    gy: number,
    bw: number,
    layer: "lower" | "upper",
  ) => {
    if (gy < 0 || gy >= H) return;
    const bRow = parts.bands[bandId]?.[0];
    if (!bRow || bRow.length < 3) return;
    const target = layer === "upper" ? upper : lower;
    for (let rx = 0; rx < bw; rx++) {
      const gx = x0 + rx;
      if (gx < 0 || gx >= W) continue;
      const tid = bRow[rx === 0 ? 0 : rx === bw - 1 ? 2 : 1] ?? -1;
      if (layer === "lower" || tid >= 0) {
        target[gy]![gx] = tid;
      }
    }
  };

  const putWallBox = (
    wMat: BeodeulV7WallMaterial,
    x0: number,
    y0: number,
    bw: number,
    bh: number,
    opts?: {
      jettyBand?: BeodeulV7JettyBandId;
      jettyRel?: number;
      groundArcade?: BeodeulV7ArcadeBandId;
    },
  ) => {
    const wGrid = parts.walls[wMat];
    if (!wGrid || wGrid.length === 0) return;

    const arcadeGrid = opts?.groundArcade && bh >= 2 ? parts.bands[opts.groundArcade] : undefined;
    const arcadeStartRy = arcadeGrid ? bh - 2 : bh;

    let jettyRel = opts?.jettyRel;
    if (opts?.jettyBand && jettyRel === undefined && bh >= 3) {
      jettyRel = arcadeGrid ? Math.max(0, bh - 3) : bh >= 4 ? bh - 3 : 1;
    }

    for (let ry = 0; ry < bh; ry++) {
      const gy = y0 + ry;
      if (gy < 0 || gy >= H) continue;

      if (arcadeGrid && ry >= arcadeStartRy) {
        const aRowIdx = Math.min(arcadeGrid.length - 1, ry - arcadeStartRy);
        const aRow = arcadeGrid[aRowIdx];
        if (aRow && aRow.length >= 4) {
          for (let rx = 0; rx < bw; rx++) {
            const gx = x0 + rx;
            if (gx < 0 || gx >= W) continue;
            const aCol =
              rx === 0 ? 0 : rx === bw - 1 ? 3 : postSet.has(rx) || rx % 2 === 0 ? 2 : 1;
            lower[gy]![gx] = aRow[aCol] ?? -1;
          }
          continue;
        }
      }

      if (opts?.jettyBand && jettyRel !== undefined && ry === jettyRel) {
        putBandRow(opts.jettyBand, x0, gy, bw, "lower");
        continue;
      }

      const wRow =
        wGrid.length <= 2
          ? ry < bh - 1
            ? 0
            : Math.min(1, wGrid.length - 1)
          : ry === 0
            ? 0
            : ry === bh - 1
              ? 2
              : 1;
      const rowTiles = wGrid[wRow];
      if (!rowTiles || rowTiles.length < 4) continue;
      for (let rx = 0; rx < bw; rx++) {
        const gx = x0 + rx;
        if (gx < 0 || gx >= W) continue;
        const wCol = rx === 0 ? 0 : rx === bw - 1 ? 3 : postSet.has(rx) ? 2 : 1;
        lower[gy]![gx] = rowTiles[wCol] ?? -1;
      }
    }
  };

  const putRoofBox = (
    rMat: BeodeulV7RoofMaterial,
    x0: number,
    y0: number,
    rw: number,
    rbh: number,
    gableXs: readonly number[],
  ) => {
    const rGrid = parts.roofs[rMat];
    if (!rGrid || rGrid.length < 3) return;
    for (let ry = 0; ry < rbh; ry++) {
      const gy = y0 + ry;
      if (gy < 0 || gy >= H) continue;
      const rRow = ry === 0 ? 0 : ry === rbh - 1 ? 2 : 1;
      const rowTiles = rGrid[rRow];
      if (!rowTiles || rowTiles.length < 3) continue;
      for (let rx = 0; rx < rw; rx++) {
        const gx = x0 + rx;
        if (gx < 0 || gx >= W) continue;
        const rCol = rx === 0 ? 0 : rx === rw - 1 ? 2 : 1;
        const tid = rowTiles[rCol] ?? -1;
        if (rRow === 0) {
          upper[gy]![gx] = tid;
        } else {
          lower[gy]![gx] = tid;
        }
      }
    }

    // Seat each 3-tile front gable flush on top of the front wall (`gy = y0 + rbh - 2 .. y0 + rbh - 1`).
    if (rMat !== "glass-vault" && rw >= 3 && (rGrid[0]?.length ?? 0) >= 6 && (rGrid[1]?.length ?? 0) >= 6) {
      const gy0 = y0 + rbh - 2;
      for (const relGx of gableXs) {
        const gx0 = x0 + relGx;
        if (gx0 < 0 || gx0 + 2 >= W) continue;
        for (let dx = 0; dx < 3; dx++) {
          const topTid = rGrid[0]![3 + dx] ?? -1;
          const botTid = rGrid[1]![3 + dx] ?? -1;
          if (gy0 >= 0 && gy0 < H && topTid >= 0) {
            upper[gy0]![gx0 + dx] = topTid;
          }
          if (gy0 + 1 >= 0 && gy0 + 1 < H) {
            lower[gy0 + 1]![gx0 + dx] = botTid;
          }
        }
      }
    }
  };

  const putSouthWing = (wx0: number, wingW: number, wingWallH: number) => {
    const rGrid = parts.roofs[spec.roof];
    if (!rGrid || rGrid.length < 3 || (rGrid[2]?.length ?? 0) < 6) return;
    const joinY = rh - 1;
    const wingEaveY = Math.max(joinY + 1, H - wingWallH - 1);
    const actualWallH = Math.max(1, H - wingEaveY - 1);

    const leftVal = wx0 === 0 ? (rGrid[1]![0] ?? -1) : (rGrid[2]![3] ?? -1);
    const rightVal = wx0 + wingW === W ? (rGrid[1]![2] ?? -1) : (rGrid[2]![5] ?? -1);
    const nsRidge = rGrid[2]![4] ?? -1;

    if (joinY >= 0 && joinY < H) {
      lower[joinY]![wx0] = leftVal;
      for (let dx = 1; dx < wingW - 1; dx++) {
        lower[joinY]![wx0 + dx] = nsRidge;
      }
      lower[joinY]![wx0 + wingW - 1] = rightVal;
    }

    for (let ry = joinY + 1; ry < wingEaveY; ry++) {
      if (ry < 0 || ry >= H) continue;
      lower[ry]![wx0] = rGrid[1]![0] ?? -1;
      for (let dx = 1; dx < wingW - 1; dx++) {
        lower[ry]![wx0 + dx] = nsRidge;
      }
      lower[ry]![wx0 + wingW - 1] = rGrid[1]![2] ?? -1;
    }

    if (wingEaveY >= 0 && wingEaveY < H) {
      lower[wingEaveY]![wx0] = rGrid[2]![0] ?? -1;
      for (let dx = 1; dx < wingW - 1; dx++) {
        lower[wingEaveY]![wx0 + dx] = rGrid[2]![1] ?? -1;
      }
      lower[wingEaveY]![wx0 + wingW - 1] = rGrid[2]![2] ?? -1;
    }

    putWallBox(spec.wall, wx0, wingEaveY + 1, wingW, actualWallH, {
      jettyBand: actualWallH >= 3 ? spec.jettyBand : undefined,
      jettyRel: actualWallH >= 3 ? spec.jettyRow : undefined,
    });
  };

  const putOverlayGrid = (grid: readonly (readonly number[])[] | undefined, dx: number, dy: number) => {
    if (!grid) return;
    for (let sy = 0; sy < grid.length; sy++) {
      const gy = dy + sy;
      if (gy < 0 || gy >= H) continue;
      const row = grid[sy];
      if (!row) continue;
      for (let sx = 0; sx < row.length; sx++) {
        const gx = dx + sx;
        const tid = row[sx] ?? -1;
        if (gx >= 0 && gx < W && tid >= 0) {
          upper[gy]![gx] = tid;
        }
      }
    }
  };

  const putStamp = (stampId: BeodeulV7StampId, dx: number, dy: number) => {
    putOverlayGrid(parts.stamps[stampId], dx, dy);
  };

  const putCap = (capId: BeodeulV7CapId, dx: number, dy: number) => {
    putOverlayGrid(parts.caps[capId], dx, dy);
  };

  const isMultiWing =
    shape === "L_left" || shape === "L_right" || shape === "T_center" || shape === "U_court";
  const wingW = Math.max(3, Math.min(4, Math.floor(spec.wingWidth ?? 3)));
  const remH = H - rh;
  const mainWallH = isMultiWing
    ? remH >= 4
      ? Math.max(2, Math.min(remH - 2, Math.ceil(remH * 0.55)))
      : Math.max(2, remH - 1)
    : remH;
  const wingWallH = isMultiWing ? Math.max(2, Math.min(mainWallH, H - rh - 2)) : 0;

  const effectiveArcade: BeodeulV7ArcadeBandId | undefined =
    spec.groundArcade ??
    (shape === "arcade_hall"
      ? spec.wall === "halftimber-plaster" || spec.wall === "log-cabin"
        ? "arcade-timber"
        : "arcade-stone"
      : undefined);

  const hasCenteredDome =
    shape === "dome_palace" ||
    spec.cap === "cap-dome-lapis" ||
    spec.cap === "cap-dome-marble";

  const gableXs = computeGableOffsets(shape, W, spec.roof, hasCenteredDome);

  putWallBox(spec.wall, 0, rh, W, mainWallH, {
    jettyBand: spec.jettyBand,
    jettyRel: spec.jettyRow,
    groundArcade: effectiveArcade,
  });
  putRoofBox(spec.roof, 0, 0, W, rh, gableXs);

  if (shape === "parapet_keep") {
    const parapetId: BeodeulV7ParapetBandId = spec.parapet ?? "parapet-crenel-dark";
    putBandRow(parapetId, 0, 0, W, "upper");
    putBandRow(parapetId, 0, rh - 1, W, "upper");
  } else if (spec.parapet) {
    putBandRow(spec.parapet, 0, rh - 1, W, "upper");
  }

  if (isMultiWing) {
    // Outside-polygon courtyard cells remain -1 so live ground autotiles show seamlessly.
    if (shape === "L_left") {
      putSouthWing(0, wingW, wingWallH);
    } else if (shape === "L_right") {
      putSouthWing(W - wingW, wingW, wingWallH);
    } else if (shape === "T_center") {
      putSouthWing(Math.floor((W - wingW) / 2), wingW, wingWallH);
    } else if (shape === "U_court") {
      putSouthWing(0, wingW, wingWallH);
      putSouthWing(W - wingW, wingW, wingWallH);
    }
  }

  // Place centered cap (explicit `spec.cap` or automatic dome for `dome_palace`).
  const hasExplicitDomeInCaps = (spec.caps ?? []).some(
    (c) => c.cap === "cap-dome-lapis" || c.cap === "cap-dome-marble",
  );
  const centeredCap: BeodeulV7CapId | undefined =
    spec.cap ?? (shape === "dome_palace" && !hasExplicitDomeInCaps ? pickDefaultDomeCap(spec) : undefined);

  if (centeredCap) {
    const cGrid = parts.caps[centeredCap];
    const capH = cGrid?.length ?? 3;
    const capW = cGrid?.[0]?.length ?? 2;
    const capDx = Math.max(0, Math.floor((W - capW) / 2));
    const capDy = Math.max(0, Math.min(H - capH, rh - capH));
    putCap(centeredCap, capDx, capDy);
  }

  for (const cp of spec.caps ?? []) {
    putCap(cp.cap, cp.dx, cp.dy);
  }

  for (const ad of spec.addons ?? []) {
    putStamp(ad.stamp, ad.dx, ad.dy);
  }

  const kitParts: StructureKitPart[] = [];
  if (spec.doorStamp !== null) {
    const doorStamp: BeodeulV7DoorStampId =
      spec.doorStamp ?? pickDefaultDoorStamp(spec, W, shape);
    const dGrid = parts.stamps[doorStamp];
    const doorH = Math.max(1, dGrid?.length ?? 2);
    const doorW = Math.max(1, dGrid?.[0]?.length ?? 1);
    const defaultDoorDy =
      shape === "L_left" || shape === "L_right" || shape === "U_court"
        ? rh + mainWallH - 1
        : H - 1;
    const doorDy = Math.max(doorH - 1, Math.min(H - 1, spec.doorDy ?? defaultDoorDy));
    const defaultDoorDx =
      shape === "L_left"
        ? Math.min(W - doorW - 1, Math.max(wingW, Math.floor((W + wingW - doorW) / 2)))
        : shape === "L_right"
          ? Math.max(1, Math.floor((W - wingW - doorW) / 2))
          : Math.floor((W - doorW) / 2);
    const doorDx = Math.max(0, Math.min(W - doorW, spec.doorDx ?? defaultDoorDx));

    putStamp(doorStamp, doorDx, doorDy - doorH + 1);

    const isPortcullis = doorStamp === "door-portcullis-gate";
    kitParts.push({
      id: isPortcullis ? "gate" : "door",
      kind: "entrance",
      dx: doorDx,
      dy: doorDy,
      w: doorW,
      h: 1,
      note: isPortcullis ? "성문 통과 입구" : "출입구",
    });
  }

  const id = spec.id ?? `bd-v7-custom-${spec.wall}-${spec.roof}-${W}x${H}`;
  const name = spec.name ?? `맞춤 판타지 조립 건물 (${W}×${H})`;
  const tags = Array.from(
    new Set([
      "beodeul",
      "beodeul-v7",
      "building",
      "modular-house",
      shape,
      spec.wall,
      spec.roof,
      ...(spec.tags ?? []),
    ]),
  );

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
    parts: kitParts,
    learnedFrom: "db-authored",
    ai: {
      description:
        spec.description ??
        `${name} — 모듈형 외벽(${spec.wall})·지붕(${spec.roof}) 타일 조립 건물.`,
      placementRules:
        kitParts[0]?.id === "gate"
          ? "성문 통로 앞뒤를 도로로 연결해 통과할 수 있게 배치한다."
          : "출입문 아래 접근칸을 길로 연결한다.",
      tags,
      role: "building",
      repeatability: "fixed",
      layerHome: "upper",
      themes: spec.themes ? [...spec.themes] : ["판타지 마을", "버들항"],
      origin: "ai",
      confidence: "high",
    },
  };
}
