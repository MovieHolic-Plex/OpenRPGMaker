import type { StructureKitDef } from "@/project/types";
import rawParts from "@/assets/cyberpunkBuildingParts.json" with { type: "json" };

export type CyberpunkWallMaterial =
  | "brutalist-concrete"
  | "brutalist-sandstone"
  | "brutalist-petrol"
  | "brutalist-olive"
  | "megacorp-curtainwall"
  | "curtain-cobalt"
  | "kowloon-shanty"
  | "kowloon-terracotta"
  | "kowloon-copper"
  | "dark-polymer"
  | "polymer-charcoal"
  | "neon-atrium";

export type CyberpunkRoofMaterial =
  | "tar-gravel"
  | "tar-warm"
  | "solar-grid"
  | "kowloon-tin"
  | "tin-verdigris"
  | "corp-helideck"
  | "copper-cooling"
  | "cyber-mansard"
  | "mansard-burgundy"
  | "atrium-vault";

export type CyberpunkBuildingShape =
  | "rect"
  | "crown"
  | "rowhouse_2"
  | "rowhouse_3"
  | "L_left"
  | "L_right"
  | "T_center"
  | "U_court"
  | "setback_tower"
  | "corner_penthouse"
  | "helideck_precinct"
  | "conservatory"
  | "conservatory_T";

export type CyberpunkAddonStampId =
  | "win-corp-ribbon"
  | "win-kowloon-cage"
  | "win-holo-roundel"
  | "win-vent-casement"
  | "bay-ripperdoc"
  | "bay-ramen-bar"
  | "bay-cyber-tech"
  | "bay-konbini"
  | "door-corp-sliding"
  | "door-club-neon"
  | "door-alley-shutter"
  | "door-atrium-glass"
  | "sign-fascia-cyan"
  | "sign-fascia-pink"
  | "sign-blade-vertical"
  | "wall-ac-cluster"
  | "roof-hvac-chiller"
  | "roof-water-tank"
  | "roof-holo-antenna"
  | "roof-billboard-frame";

export interface CyberpunkBuildingTemplateMeta {
  readonly id: string;
  readonly name: string;
  readonly shape: CyberpunkBuildingShape;
  readonly width: number;
  readonly height: number;
  readonly wall: CyberpunkWallMaterial;
  readonly roof: CyberpunkRoofMaterial;
  readonly doorDx: number;
  readonly doorDy: number;
  readonly doorW: number;
  readonly tags: readonly string[];
}

export interface CyberpunkAddonPlacement {
  readonly stamp: CyberpunkAddonStampId;
  readonly dx: number;
  readonly dy: number;
}

export interface CyberpunkCustomBuildingSpec {
  readonly id?: string;
  readonly name?: string;
  readonly width: number;
  readonly height: number;
  readonly shape?:
    | "rect"
    | "crown"
    | "L_left"
    | "L_right"
    | "T_center"
    | "U_court"
    | "helideck_precinct"
    | "conservatory";
  readonly wall: CyberpunkWallMaterial;
  readonly roof: CyberpunkRoofMaterial;
  readonly roofHeight?: number;
  readonly cableBeltRow?: number;
  readonly jettyRow?: number;
  readonly postCols?: readonly number[];
  readonly doorStamp?: "door-corp-sliding" | "door-club-neon" | "door-alley-shutter" | "door-atrium-glass";
  readonly doorDx?: number;
  readonly doorDy?: number;
  readonly addons?: readonly CyberpunkAddonPlacement[];
}

interface RawCyberpunkPartsDoc {
  readonly version: number;
  readonly tilesetId: string;
  readonly walls: Readonly<Record<CyberpunkWallMaterial, readonly (readonly number[])[]>>;
  readonly jetty: readonly number[];
  readonly parapet: readonly number[];
  readonly roofs: Readonly<Record<CyberpunkRoofMaterial, readonly (readonly number[])[]>>;
  readonly stamps: Readonly<Record<CyberpunkAddonStampId, readonly (readonly number[])[]>>;
  readonly buildings: readonly CyberpunkBuildingTemplateMeta[];
}

const PARTS = rawParts as unknown as RawCyberpunkPartsDoc;

export const CYBERPUNK_BUILDING_TEMPLATES: readonly CyberpunkBuildingTemplateMeta[] = PARTS.buildings;

export const CYBERPUNK_WALL_MATERIALS: readonly CyberpunkWallMaterial[] = [
  "brutalist-concrete",
  "brutalist-sandstone",
  "brutalist-petrol",
  "brutalist-olive",
  "megacorp-curtainwall",
  "curtain-cobalt",
  "kowloon-shanty",
  "kowloon-terracotta",
  "kowloon-copper",
  "dark-polymer",
  "polymer-charcoal",
  "neon-atrium",
];

export const CYBERPUNK_ROOF_MATERIALS: readonly CyberpunkRoofMaterial[] = [
  "tar-gravel",
  "tar-warm",
  "solar-grid",
  "kowloon-tin",
  "tin-verdigris",
  "corp-helideck",
  "copper-cooling",
  "cyber-mansard",
  "mansard-burgundy",
  "atrium-vault",
];

/**
 * Assemble an arbitrary tile-modular Cyberpunk building, shophouse, L/T/U megablock, NCPD precinct, or neon glass atrium
 * into a 2-layer `StructureKitDef` (`tiles` = solid walls & 3/4 rooftop decks, `upperTiles` = north coping/windows/bays/doors/neon/rooftop gear).
 */
export function assembleCyberpunkBuilding(spec: CyberpunkCustomBuildingSpec): StructureKitDef {
  const W = Math.max(4, Math.min(16, Math.floor(spec.width)));
  const H = Math.max(5, Math.min(12, Math.floor(spec.height)));
  const shape = spec.shape ?? (spec.wall === "neon-atrium" ? "conservatory" : "rect");
  const rh = Math.max(2, Math.min(4, spec.roofHeight ?? 3));
  const beltRow = spec.cableBeltRow ?? spec.jettyRow;
  const postSet = new Set<number>(spec.postCols ?? []);

  const lower: number[][] = Array.from({ length: H }, () => new Array<number>(W).fill(-1));
  const upper: number[][] = Array.from({ length: H }, () => new Array<number>(W).fill(-1));

  const putWallBox = (wMat: CyberpunkWallMaterial, x0: number, y0: number, bw: number, bh: number, beltRel?: number) => {
    const wGrid = PARTS.walls[wMat];
    for (let ry = 0; ry < bh; ry++) {
      const gy = y0 + ry;
      if (gy < 0 || gy >= H) continue;
      if (beltRel !== undefined && ry === beltRel) {
        for (let rx = 0; rx < bw; rx++) {
          const gx = x0 + rx;
          if (gx >= 0 && gx < W) {
            lower[gy]![gx] = PARTS.jetty[rx === 0 ? 0 : rx === bw - 1 ? 2 : 1]!;
          }
        }
        continue;
      }
      const wRow = wMat === "neon-atrium"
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

  const putRoofBox = (rMat: CyberpunkRoofMaterial, x0: number, y0: number, rw: number, rbh: number, withCrown: boolean) => {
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
    if (withCrown && rMat !== "atrium-vault" && (rGrid[0]?.length ?? 0) >= 6 && rw >= 3) {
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
    const rGrid = PARTS.roofs[spec.roof];
    const hasWingCols = (rGrid[2]?.length ?? 0) >= 6;
    const joinY = rh - 1;
    const wingEaveY = H - wingWallH - 1;
    const leftTurn = hasWingCols ? rGrid[2]![3]! : rGrid[1]![0]!;
    const contDeck = hasWingCols ? rGrid[2]![4]! : rGrid[1]![1]!;
    const rightTurn = hasWingCols ? rGrid[2]![5]! : rGrid[1]![2]!;
    lower[joinY]![wx0] = wx0 === 0 ? rGrid[1]![0]! : leftTurn;
    lower[joinY]![wx0 + 1] = contDeck;
    lower[joinY]![wx0 + 2] = wx0 + 3 === W ? rGrid[1]![2]! : rightTurn;
    for (let ry = joinY + 1; ry < wingEaveY; ry++) {
      lower[ry]![wx0] = rGrid[1]![0]!;
      lower[ry]![wx0 + 1] = contDeck;
      lower[ry]![wx0 + 2] = rGrid[1]![2]!;
    }
    lower[wingEaveY]![wx0] = rGrid[2]![0]!;
    lower[wingEaveY]![wx0 + 1] = rGrid[2]![1]!;
    lower[wingEaveY]![wx0 + 2] = rGrid[2]![2]!;
    putWallBox(spec.wall, wx0, wingEaveY + 1, 3, wingWallH);
  };

  const putStamp = (stampId: CyberpunkAddonStampId, dx: number, dy: number) => {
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
  putWallBox(spec.wall, 0, rh, W, mainWallH, beltRow);
  putRoofBox(spec.roof, 0, 0, W, rh, shape === "crown" || (shape === "U_court" && W >= 10));

  if (shape === "helideck_precinct") {
    for (let rx = 0; rx < W; rx++) {
      upper[0]![rx] = PARTS.parapet[rx === 0 ? 0 : rx === W - 1 ? 2 : 1]!;
      upper[rh - 1]![rx] = PARTS.parapet[rx === 0 ? 0 : rx === W - 1 ? 2 : 1]!;
    }
  } else if (isMultiWing) {
    // Outside-polygon forecourt cells stay transparent (-1) so map autotiles flow seamlessly!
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
    ?? (spec.wall === "neon-atrium"
      ? "door-atrium-glass"
      : spec.wall === "kowloon-shanty"
        ? "door-alley-shutter"
        : W >= 7
          ? "door-corp-sliding"
          : "door-club-neon");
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

  const id = spec.id ?? `cp-v1-custom-${spec.wall}-${spec.roof}-${W}x${H}`;
  const name = spec.name ?? `맞춤 사이버펑크 조립 건물 (${W}×${H})`;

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
      description: `${name} — 모듈형 외벽(${spec.wall})·3/4 옥상 슬래브(${spec.roof}) 타일 조립 건물.`,
      placementRules: "출입문 아래 접근칸을 도로·보도로 연결한다.",
      tags: ["cyberpunk", "building", "modular-building", shape],
      role: "building",
      repeatability: "fixed",
      layerHome: "upper",
      themes: ["사이버펑크"],
      origin: "ai",
      confidence: "high",
    },
  };
}
