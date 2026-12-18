// editor/flatGridTerrain.ts
// 안 A: 1칸=1칸 진짜 타일 다중 언덕(1~3단 적층) · 지형 깎기 · 돌계단 · 나무다리 엔진 (map.relief Y-오프셋 없음).
// 화면 좌표 (x, y) 와 타일 데이터 좌표 (x, y) 가 모든 단(0~3단)에서 100% 일치한다:
// - 평지에서 「언덕」을 끌면 1단 언덕 생성/확장, 이미 만들어진 1단 고원 윗면에서 끌면 2단(최대 3단) 적층!
// - 우클릭이나 「땅」 크레용으로 문지르면 3단→2단→1단→0단 순서로 한 단씩 자연스럽게 깎이고 4면 절벽이 다시 감긴다.
// - 「길」 크레용으로 다중 절벽을 넘으면 각 단 절벽마다 돌계단이 연속 시공되고, 강을 건너면 나무다리가 놓인다.

import wildFrontierCliffFamilies from "@/assets/wildFrontierCliffFamilies.json" with { type: "json" };
import { cellPassability } from "@/project/collision";
import { autotileEditTriggersGroup, shapeAutotileGroupAround } from "@/project/defaults/autotileEngine";
import { autotileGroupsForTileset } from "@/project/defaults/autotileGroups";
import { cloneExtraLayers, compactMapLayers, layerTileAt, setLayerTileAt } from "@/project/mapLayers";
import { clearTileStack } from "@/project/mapOverlayTiles";
import { reliefIsFlat } from "@/project/relief/edit";
import { store } from "@/project/store";
import { normalizeTerrainDesign, terrainLocked } from "@/project/terrainDesign";
import type { GameMap, MapId, TilesetDef } from "@/project/types";
import { reliefTopGrassTile } from "./reliefActions";
import { lineCells, symmetryVariants, transformPoint, type TerrainPoint } from "./terrainDesignGeometry";
import { softenShore } from "./terrainLandBrush";
import { terrainMaterialTile, terrainRoadTile } from "./terrainMaterials";

export const MAX_FLAT_HILL_TIER = 3;

export interface FlatClipRegion {
  readonly x: number;
  readonly y: number;
  readonly width: number;
  readonly height: number;
}

function inClipRegion(x: number, y: number, clip?: FlatClipRegion): boolean {
  if (!clip) return true;
  return x >= clip.x && x < clip.x + clip.width && y >= clip.y && y < clip.y + clip.height;
}

function cellClipProtected(map: Pick<GameMap, "width" | "terrainDesign">, index: number, clip?: FlatClipRegion): boolean {
  if (terrainLocked(map.terrainDesign, index)) return true;
  if (!clip) return false;
  return !inClipRegion(index % map.width, Math.floor(index / map.width), clip);
}

export interface FlatCliffSpec {
  readonly groundTile: number;
  readonly plateauTile: number;
  readonly rimNW: number;
  readonly rimN: readonly number[];
  readonly rimNE: number;
  readonly rimW: number;
  readonly rimE: number;
  /** 북·좌·우 잔디 테두리를 충돌(X)로 막는 투명 정적 타일(없으면 -1: 테두리 타일 자체가 막힘일 때). */
  readonly solidOverlayTile: number;
  readonly southUpper: readonly number[];
  readonly southLower: readonly number[];
  readonly southSingle: readonly number[];
  readonly stairTop: { readonly single: number; readonly left: number; readonly mid: number; readonly right: number };
  readonly stairBottom: { readonly single: number; readonly left: number; readonly mid: number; readonly right: number };
  readonly rimStepTile: number;
  readonly bridgeDeck: readonly number[];
  /** 전용 다리 판자 타일에서 유도됐는지 여부(일반 도로 타일 폴백이면 false — 마른 도로를 고아 다리로 오탐 방지). */
  readonly hasDedicatedBridgeDeck: boolean;
  /** 전용 절벽 키트 또는 명시적 절벽 메타 타일에서 유도됐는지 여부(임의 벽/고체 타일 폴백이면 false). */
  readonly hasDedicatedCliffSpec: boolean;
  /** 선택: 남쪽 절벽 림(rim_sw/rim_s/rim_se)·동굴 아치·폭포 등 추가 테두리 타일(고원 경계 인식에만 포함). */
  readonly extraRimTiles?: readonly number[];
  /** 선택: 3층(upperTiles)에 찍히는 45° 사선 절벽 타일(예: wild_frontier 331..334). */
  readonly extraRingUpperTiles?: readonly number[];
  /** 선택: 추가 바이오메 절벽 계단 타일(예: wild_frontier 12패밀리 전용 계단). */
  readonly extraStairTiles?: readonly number[];
  readonly hillSignatureSet: ReadonlySet<number>;
  readonly borderAndStairSet: ReadonlySet<number>;
  readonly stairSet: ReadonlySet<number>;
  readonly southUpperSet: ReadonlySet<number>;
  readonly southLowerSet: ReadonlySet<number>;
  readonly rimSet: ReadonlySet<number>;
}

const specCache = new WeakMap<TilesetDef, { outdoor?: FlatCliffSpec | null; dungeon?: FlatCliffSpec | null }>();

function buildSets(base: Omit<FlatCliffSpec, "hillSignatureSet" | "borderAndStairSet" | "stairSet" | "southUpperSet" | "southLowerSet" | "rimSet">): FlatCliffSpec {
  // solidOverlayTile(2층 막힘 오버레이)로 능선 경계를 구분할 때 테두리 타일이 고원 바닥(plateauTile)과 같으면
  // rimSet에서 고원 바닥 타일을 빼야 내부 평지 전체가 절벽 고리로 오인되지 않는다.
  const rimCandidates = [base.rimNW, ...base.rimN, base.rimNE, base.rimW, base.rimE, ...(base.extraRimTiles ?? [])];
  const rimSet = new Set<number>(
    base.solidOverlayTile >= 0
      ? rimCandidates.filter((t) => t !== base.plateauTile)
      : rimCandidates,
  );
  const southUpperSet = new Set<number>(base.southUpper);
  const southLowerSet = new Set<number>([...base.southLower, ...base.southSingle]);
  const stairSet = new Set<number>([
    base.stairTop.single, base.stairTop.left, base.stairTop.mid, base.stairTop.right,
    base.stairBottom.single, base.stairBottom.left, base.stairBottom.mid, base.stairBottom.right,
    ...(base.extraStairTiles ?? []),
  ]);
  const borderAndStairSet = new Set<number>([...rimSet, ...southUpperSet, ...southLowerSet, ...stairSet]);
  const hillSignatureSet = new Set<number>([base.plateauTile, ...(base.plateauTile === 7528 ? [4618] : []), base.rimStepTile, ...borderAndStairSet]);
  return {
    ...base,
    hillSignatureSet,
    borderAndStairSet,
    stairSet,
    southUpperSet,
    southLowerSet,
    rimSet,
  };
}

function isSolidPass(tileset: TilesetDef, tile: number): boolean {
  if (tile < 0 || tile >= tileset.passability.length) return false;
  const p = tileset.passability[tile];
  return Boolean(p && !p.up && !p.down && !p.left && !p.right);
}

function isOpenPass(tileset: TilesetDef, tile: number): boolean {
  if (tile < 0 || tile >= tileset.passability.length) return false;
  const p = tileset.passability[tile];
  return Boolean(p && p.up && p.down && p.left && p.right);
}

export type FlatCliffStyle = "earth" | "snowfield" | "desert-oasis" | "mining-valley";

export interface FlatHillStyleOptions {
  readonly cliffStyle?: FlatCliffStyle;
  readonly groundStyle?: string;
}

const FLAT_GROUND_STYLE_ALIASES: Readonly<Record<string, string>> = {
  clover: "beodeul_grass_clover",
  tall: "beodeul_grass_tall",
  moss: "beodeul_grass_moss",
  dry: "beodeul_grass_dry",
  heath: "beodeul_grass_heath",
  moonflower: "beodeul_grass_blue_moonflower",
  flowers: "beodeul_grass_white_flower",
  ochre: "beodeul_ground_red_ochre",
  mud: "beodeul_ground_wet_mud",
  sand: "beodeul_ground_beach_sand",
  gravel: "beodeul_ground_river_gravel",
  humus: "beodeul_ground_forest_humus",
  limestone: "beodeul_ground_limestone",
  marble: "beodeul_ground_elven_marble",
  scorched: "beodeul_ground_scorched_battle",
  snow: "beodeul_ground_northern_snow",
  miasma: "beodeul_ground_corrupt_miasma",
};

function resolveGroundStyleTile(tileset: TilesetDef, groundStyle: string | undefined): number | undefined {
  if (!groundStyle || groundStyle === "grass" || groundStyle === "default") return undefined;
  const key = groundStyle.trim().toLowerCase();
  const targetId = FLAT_GROUND_STYLE_ALIASES[key] ?? groundStyle.trim();
  const group = (tileset.autotileGroups ?? []).find((g) => g.id === targetId || g.id.toLowerCase() === targetId.toLowerCase());
  if (!group) return undefined;
  const tile = group.variantMap?.["255"] ?? group.variantMap?.["15"] ?? group.memberTileIds[0];
  return typeof tile === "number" && tile >= 0 ? tile : undefined;
}

function isBeodeulCitySheet(tileset: TilesetDef | undefined): boolean {
  if (!tileset) return false;
  return tileset.id === "beodeul_city" || (tileset.image?.type === "bundled" && tileset.image.id === "tex_beodeul_city");
}

function buildKitCliffSpec(
  tileset: TilesetDef,
  cliffKit: NonNullable<TilesetDef["structureKits"]>[number],
  groundTile: number,
  plateauCandidate: number,
  rimOverride?: {
    rimNW: number;
    rimN: readonly number[];
    rimNE: number;
    rimW: number;
    rimE: number;
    solidOverlayTile: number;
  },
): FlatCliffSpec {
  const r0 = cliffKit.rows[0]!.tiles;
  const r1 = cliffKit.rows[1]!.tiles;
  const r2 = cliffKit.rows[2]!.tiles;
  const isBeodeul = isBeodeulCitySheet(tileset);
  const stairSingle = isBeodeul ? 5256 : (terrainRoadTile(tileset) ?? plateauCandidate);
  const stairTop = isBeodeul
    ? { single: 5256, left: 1858, mid: 1860, right: 1862 }
    : { single: stairSingle, left: stairSingle, mid: stairSingle, right: stairSingle };
  const stairBottom = isBeodeul
    ? { single: 5256, left: 2019, mid: 2021, right: 2022 }
    : { single: stairSingle, left: stairSingle, mid: stairSingle, right: stairSingle };
  const bridgeDeck = isBeodeul
    ? [24121, 24122, 24123]
    : [terrainRoadTile(tileset) ?? plateauCandidate];
  const plateauTile = plateauCandidate === groundTile && isOpenPass(tileset, plateauCandidate + 1) ? plateauCandidate + 1 : plateauCandidate;
  // 3/4 탑뷰 절벽: 남쪽 면(southUpper/southLower)에만 수직 암벽/사암 절벽 타일을 쓰고,
  // 북·서·동 테두리는 얇은 고원 능선 테두리(rimOverride)를 써서 직각 감옥 벽처럼 보이지 않게 한다.
  const southUpper = [r0[0] ?? r1[1]!, r0[1] ?? r1[1]!, r0[2] ?? r1[1]!];
  const southLower = [r2[0] ?? r1[1]!, r2[1] ?? r1[1]!, r2[2] ?? r1[1]!];
  return buildSets({
    groundTile,
    plateauTile,
    rimNW: rimOverride?.rimNW ?? r0[0] ?? r1[1]!,
    rimN: rimOverride?.rimN ?? [r0[1] ?? r1[1]!],
    rimNE: rimOverride?.rimNE ?? r0[2] ?? r1[1]!,
    rimW: rimOverride?.rimW ?? r1[0] ?? r1[1]!,
    rimE: rimOverride?.rimE ?? r1[2] ?? r1[1]!,
    solidOverlayTile: rimOverride?.solidOverlayTile ?? -1,
    southUpper,
    southLower,
    southSingle: southLower,
    stairTop,
    stairBottom,
    rimStepTile: terrainRoadTile(tileset) ?? stairSingle,
    bridgeDeck,
    hasDedicatedBridgeDeck: isBeodeul,
    hasDedicatedCliffSpec: true,
  });
}

export function resolveFlatCliffSpec(
  tileset: TilesetDef | undefined,
  mode: "outdoor" | "dungeon" = "outdoor",
  style?: FlatHillStyleOptions,
): FlatCliffSpec | null {
  if (!tileset) return null;
  const cliffStyle = style?.cliffStyle;
  const customGroundTile = resolveGroundStyleTile(tileset, style?.groundStyle);
  const hasCustomStyle = Boolean((cliffStyle && cliffStyle !== "earth") || customGroundTile !== undefined);

  // 명시적 테마 절벽(snowfield / desert-oasis / mining-valley) 또는 groundStyle 변형
  if (hasCustomStyle && isBeodeulCitySheet(tileset)) {
    if (cliffStyle && cliffStyle !== "earth") {
      const kitId = `bd-pick-${cliffStyle}-ground-cliff`;
      const kit = tileset.structureKits?.find((k) => k.id === kitId && k.width === 3 && k.height === 3 && k.rows?.length === 3);
      if (kit) {
        if (cliffStyle === "snowfield") {
          const platKit = tileset.structureKits?.find((k) => k.id === "bd-pick-snowfield-ground-plat" && k.rows?.length === 3);
          const pr0 = platKit?.rows[0]?.tiles;
          const pr1 = platKit?.rows[1]?.tiles;
          const snowGround = resolveGroundStyleTile(tileset, "snow") ?? 737;
          const snowPlat = customGroundTile ?? pr1?.[1] ?? snowGround;
          return buildKitCliffSpec(tileset, kit, customGroundTile ?? snowGround, snowPlat, {
            rimNW: pr0?.[0] ?? snowPlat,
            rimN: [pr0?.[1] ?? snowPlat],
            rimNE: pr0?.[2] ?? snowPlat,
            rimW: pr1?.[0] ?? snowPlat,
            rimE: pr1?.[2] ?? snowPlat,
            solidOverlayTile: 557,
          });
        }
        if (cliffStyle === "desert-oasis") {
          const sandGround = resolveGroundStyleTile(tileset, "sand") ?? 737;
          const desertPlat = customGroundTile ?? resolveGroundStyleTile(tileset, "ochre") ?? sandGround;
          return buildKitCliffSpec(tileset, kit, customGroundTile ?? sandGround, desertPlat, {
            rimNW: desertPlat,
            rimN: [desertPlat],
            rimNE: desertPlat,
            rimW: desertPlat,
            rimE: desertPlat,
            solidOverlayTile: 557,
          });
        }
        // mining-valley: 풀 계열 고원(기본·moss·clover 등)은 버들항 능선 풀 테두리(572..4857)를,
        // 자갈·석회암·흙·모래 등 비-풀 groundStyle 고원은 같은 바닥 타일을 테두리로 써서 이질적인 초록 띠를 방지한다.
        const isGrassGroundStyle = !style?.groundStyle || /^(grass|default|clover|tall|moss|dry|heath|moonflower|flowers|beodeul_grass_)/i.test(style.groundStyle.trim());
        const miningPlat = customGroundTile ?? 7528;
        return buildKitCliffSpec(
          tileset,
          kit,
          737,
          miningPlat,
          isGrassGroundStyle
            ? { rimNW: 572, rimN: [573, 574], rimNE: 585, rimW: 1332, rimE: 4857, solidOverlayTile: 557 }
            : { rimNW: miningPlat, rimN: [miningPlat], rimNE: miningPlat, rimW: miningPlat, rimE: miningPlat, solidOverlayTile: 557 },
        );
      }
    }
    if (mode === "outdoor" && tileset.count >= 25300 && customGroundTile !== undefined) {
      const isGrassGroundStyle = !style?.groundStyle || /^(grass|default|clover|tall|moss|dry|heath|moonflower|flowers|beodeul_grass_)/i.test(style.groundStyle.trim());
      return buildSets({
        groundTile: 737,
        plateauTile: customGroundTile,
        rimNW: isGrassGroundStyle ? 572 : customGroundTile,
        rimN: isGrassGroundStyle ? [573, 574] : [customGroundTile],
        rimNE: isGrassGroundStyle ? 585 : customGroundTile,
        rimW: isGrassGroundStyle ? 1332 : customGroundTile,
        rimE: isGrassGroundStyle ? 4857 : customGroundTile,
        solidOverlayTile: 557,
        southUpper: [4631, 4632, 4633, 4634],
        southLower: [5018, 5019, 5020, 5021, 5022],
        southSingle: [5130, 5131, 5132, 5133, 5134],
        stairTop: { single: 5256, left: 1858, mid: 1860, right: 1862 },
        stairBottom: { single: 5256, left: 2019, mid: 2021, right: 2022 },
        rimStepTile: 5125,
        bridgeDeck: [24121, 24122, 24123],
        hasDedicatedBridgeDeck: true,
        hasDedicatedCliffSpec: true,
      });
    }
  }

  let cached = specCache.get(tileset);
  if (!cached) {
    cached = {};
    specCache.set(tileset, cached);
  }
  if (cached[mode] !== undefined) return cached[mode] ?? null;

  // 1. 버들항 야외 정밀 세트 (검증 완료된 원본 풀밭 테두리 + 2단 흙절벽 + 돌계단 + 나무 널다리)
  if (mode === "outdoor" && isBeodeulCitySheet(tileset) && tileset.count >= 25300) {
    const spec = buildSets({
      groundTile: 737,
      plateauTile: 7528,
      rimNW: 572,
      rimN: [573, 574],
      rimNE: 585,
      rimW: 1332,
      rimE: 4857,
      solidOverlayTile: 557,
      southUpper: [4631, 4632, 4633, 4634],
      southLower: [5018, 5019, 5020, 5021, 5022],
      southSingle: [5130, 5131, 5132, 5133, 5134],
      stairTop: { single: 5256, left: 1858, mid: 1860, right: 1862 },
      stairBottom: { single: 5256, left: 2019, mid: 2021, right: 2022 },
      rimStepTile: 5125,
      bridgeDeck: [24121, 24122, 24123],
      hasDedicatedBridgeDeck: true,
      hasDedicatedCliffSpec: true,
    });
    cached[mode] = spec;
    return spec;
  }

  // 1b. 야생의 대지(wild_frontier) 12종 바이오메 45° 고원 절벽·L코너·계단·동굴 전용 세트
  if (mode === "outdoor" && tileset.id === "wild_frontier" && tileset.count >= 350) {
    const fams = Object.values(wildFrontierCliffFamilies);
    const extraRims: number[] = [337, 338]; // waterfall top/mid
    const extraUpper: number[] = [];
    const southUpper: number[] = [];
    const southLower: number[] = [];
    const extraStairs: number[] = [];
    for (const f of fams) {
      extraRims.push(
        f.rimNW, f.rimN, f.rimNE, f.rimW, f.rimE,
        f.rimSW, f.rimS, f.rimSE,
        f.innerNW, f.innerNE, f.innerSW, f.innerSE,
        ...f.caveArch,
      );
      extraUpper.push(f.diagSwTop, f.diagSwBot, f.diagSeTop, f.diagSeBot);
      southUpper.push(f.faceTopL, f.faceTopM, f.faceTopR);
      southLower.push(f.faceBotL, f.faceBotM, f.faceBotR);
      extraStairs.push(f.stairTop, f.stairBot, f.stairLTop, f.stairLBot, f.stairRTop, f.stairRBot);
    }
    const baseLimestone = wildFrontierCliffFamilies.limestone;
    const spec = buildSets({
      groundTile: 1,
      plateauTile: 1,
      rimNW: baseLimestone.rimNW,
      rimN: [baseLimestone.rimN],
      rimNE: baseLimestone.rimNE,
      rimW: baseLimestone.rimW,
      rimE: baseLimestone.rimE,
      extraRimTiles: extraRims,
      extraRingUpperTiles: extraUpper,
      extraStairTiles: extraStairs,
      solidOverlayTile: -1,
      southUpper,
      southLower,
      southSingle: southLower,
      stairTop: {
        single: baseLimestone.stairTop,
        left: baseLimestone.stairLTop,
        mid: baseLimestone.stairTop,
        right: baseLimestone.stairRTop,
      },
      stairBottom: {
        single: baseLimestone.stairBot,
        left: baseLimestone.stairLBot,
        mid: baseLimestone.stairBot,
        right: baseLimestone.stairRBot,
      },
      rimStepTile: 17,
      bridgeDeck: [17],
      hasDedicatedBridgeDeck: false,
      hasDedicatedCliffSpec: true,
    });
    cached[mode] = spec;
    return spec;
  }

  // 2. 버들항 던전 / 3×3 ground-cliff 키트 기반 세트
  const cliffKit = tileset.structureKits?.find((k) =>
    k.width === 3 &&
    k.height === 3 &&
    (mode === "dungeon"
      ? /mining-valley-ground-cliff|snowfield-ground-cliff|ground-cliff/i.test(k.id)
      : /ground-cliff/i.test(k.id)),
  );
  if (cliffKit && cliffKit.rows?.length === 3) {
    const r0 = cliffKit.rows[0]!.tiles;
    const r1 = cliffKit.rows[1]!.tiles;
    const r2 = cliffKit.rows[2]!.tiles;
    const groundTile =
      mode === "dungeon"
        ? (terrainMaterialTile(tileset, "stone") ?? terrainMaterialTile(tileset, "dirt") ?? 0)
        : (reliefTopGrassTile(tileset) ?? terrainMaterialTile(tileset, "grass") ?? 0);
    const plateauCandidate =
      tileset.id === "beodeul_city" && mode === "dungeon"
        ? 25246
        : (terrainMaterialTile(tileset, mode === "dungeon" ? "dirt" : "grass") ?? groundTile);
    const stairSingle = tileset.id === "beodeul_city" ? 5256 : (terrainRoadTile(tileset) ?? plateauCandidate);
    const stairTop = tileset.id === "beodeul_city"
      ? { single: 5256, left: 1858, mid: 1860, right: 1862 }
      : { single: stairSingle, left: stairSingle, mid: stairSingle, right: stairSingle };
    const stairBottom = tileset.id === "beodeul_city"
      ? { single: 5256, left: 2019, mid: 2021, right: 2022 }
      : { single: stairSingle, left: stairSingle, mid: stairSingle, right: stairSingle };
    const bridgeDeck = tileset.id === "beodeul_city"
      ? [24121, 24122, 24123]
      : [terrainRoadTile(tileset) ?? plateauCandidate];
    const spec = buildSets({
      groundTile,
      plateauTile: plateauCandidate === groundTile && isOpenPass(tileset, plateauCandidate + 1) ? plateauCandidate + 1 : plateauCandidate,
      rimNW: r0[0] ?? r1[1]!,
      rimN: [r0[1] ?? r1[1]!],
      rimNE: r0[2] ?? r1[1]!,
      rimW: r1[0] ?? r1[1]!,
      rimE: r1[2] ?? r1[1]!,
      solidOverlayTile: -1,
      southUpper: [r1[1] ?? r2[1]!],
      southLower: [r2[1] ?? r1[1]!],
      southSingle: [r2[1] ?? r1[1]!],
      stairTop,
      stairBottom,
      rimStepTile: terrainRoadTile(tileset) ?? stairSingle,
      bridgeDeck,
      hasDedicatedBridgeDeck: tileset.id === "beodeul_city",
      hasDedicatedCliffSpec: true,
    });
    cached[mode] = spec;
    return spec;
  }

  // 3. 범용 폴백
  const groundTile = reliefTopGrassTile(tileset) ?? terrainMaterialTile(tileset, "grass") ?? terrainMaterialTile(tileset, "stone") ?? 0;
  let explicitCliffTile = -1;
  let cliffTile = -1;
  let stairTile = -1;
  let bridgeTile = -1;
  for (let i = 0; i < (tileset.tileMeta?.length ?? 0); i += 1) {
    const m = tileset.tileMeta?.[i];
    if (!m || m.defaultLayer === "upper") continue;
    const text = `${m.role ?? ""} ${m.label ?? ""} ${(m.tags ?? []).join(" ")}`;
    if (explicitCliffTile < 0 && isSolidPass(tileset, i) && /cliff|절벽|옹벽|석축/i.test(text) && !/canal|quay|운하|물가|부두/i.test(text)) explicitCliffTile = i;
    if (cliffTile < 0 && isSolidPass(tileset, i) && /cliff|절벽|옹벽|바위|석축|wall/i.test(text)) cliffTile = i;
    if (stairTile < 0 && isOpenPass(tileset, i) && /stair|계단|비탈|경사/i.test(text)) stairTile = i;
    if (bridgeTile < 0 && isOpenPass(tileset, i) && /bridge|다리|잔교|널판|plank/i.test(text)) bridgeTile = i;
  }
  if (explicitCliffTile >= 0) cliffTile = explicitCliffTile;
  if (cliffTile < 0) {
    for (let i = 0; i < tileset.passability.length; i += 1) {
      if (isSolidPass(tileset, i)) { cliffTile = i; break; }
    }
  }
  if (cliffTile < 0) {
    cached[mode] = null;
    return null;
  }
  const roadFallback = terrainRoadTile(tileset) ?? groundTile;
  const resolvedStair = stairTile >= 0 ? stairTile : roadFallback;
  const resolvedBridge = bridgeTile >= 0 ? bridgeTile : roadFallback;
  // 메타데이터 폴백에서 1:1 언덕 역추론이 성립하려면 groundTile 과 구분되는 별도 통행 가능 고원 타일이 필요하다.
  let distinctPlateauTile = -1;
  if (explicitCliffTile >= 0) {
    const candidates = [
      terrainMaterialTile(tileset, "dirt"),
      terrainMaterialTile(tileset, "grass"),
      terrainMaterialTile(tileset, "stone"),
      groundTile + 1,
    ];
    for (const cand of candidates) {
      if (cand !== undefined && cand >= 0 && cand !== groundTile && cand !== explicitCliffTile && cand !== resolvedStair && cand !== roadFallback && isOpenPass(tileset, cand)) {
        distinctPlateauTile = cand;
        break;
      }
    }
  }
  const spec = buildSets({
    groundTile,
    plateauTile: distinctPlateauTile >= 0 ? distinctPlateauTile : groundTile,
    rimNW: cliffTile,
    rimN: [cliffTile],
    rimNE: cliffTile,
    rimW: cliffTile,
    rimE: cliffTile,
    solidOverlayTile: -1,
    southUpper: [cliffTile],
    southLower: [cliffTile],
    southSingle: [cliffTile],
    stairTop: { single: resolvedStair, left: resolvedStair, mid: resolvedStair, right: resolvedStair },
    stairBottom: { single: resolvedStair, left: resolvedStair, mid: resolvedStair, right: resolvedStair },
    rimStepTile: roadFallback,
    bridgeDeck: [resolvedBridge],
    hasDedicatedBridgeDeck: bridgeTile >= 0,
    hasDedicatedCliffSpec: explicitCliffTile >= 0 && distinctPlateauTile >= 0,
  });
  cached[mode] = spec;
  return spec;
}

function isBorderOrStairCell(map: GameMap, spec: FlatCliffSpec, index: number): boolean {
  const l1 = layerTileAt(map, 1, index);
  const l2 = layerTileAt(map, 2, index);
  const l3 = layerTileAt(map, 3, index);
  return spec.borderAndStairSet.has(l1)
    || (spec.solidOverlayTile >= 0 && l2 === spec.solidOverlayTile)
    || (Boolean(spec.extraRingUpperTiles?.length) && spec.extraRingUpperTiles!.includes(l3));
}

/**
 * 어니언 필링(양파 껍질 벗기기) BFS로 1:1 타일 격자에서 0~3단 다중 언덕 레벨을 무상태 역추론한다:
 * - 바깥 평지/물(0단)에서 출발해 첫 번째 절벽+계단 폐곡선 고리(ring_1)와 그 안쪽 테라스 평면(terrace_1)을 찾으면 1단.
 * - terrace_1 안쪽에 또 다른 닫힌 절벽+계단 고리(ring_2)가 있으면 그 내부는 2단, 한 번 더 있으면 3단.
 */
export function inferFlatHillLevels(map: GameMap, spec: FlatCliffSpec): Uint8Array {
  const w = map.width;
  const h = map.height;
  const total = w * h;
  const isRingTile = new Uint8Array(total);
  let hasAnyRing = false;

  for (let i = 0; i < total; i += 1) {
    if ((map.terrainDesign?.waterDepth?.[i] ?? 0) > 0) continue;
    if (isBorderOrStairCell(map, spec, i)) {
      isRingTile[i] = 1;
      hasAnyRing = true;
    }
  }
  // 절벽·테두리·계단 타일이 맵 전체에 단 한 칸도 없으면 완전 평지다(보도·광장 타일을 3단 고원으로 오인하지 않는다).
  if (!hasAnyRing) return new Uint8Array(total);

  // Step 0: 0단(외부 평지/물) 판별
  const assigned = new Int8Array(total).fill(-1);
  const queue = new Int32Array(total);
  let qEnd = 0;

  const seedZero = (i: number): void => {
    if (assigned[i] !== -1 || isRingTile[i]) return;
    const l1 = layerTileAt(map, 1, i);
    if (spec.plateauTile !== spec.groundTile && l1 === spec.plateauTile) return;
    assigned[i] = 0;
    queue[qEnd++] = i;
  };

  for (let x = 0; x < w; x += 1) {
    seedZero(x);
    seedZero((h - 1) * w + x);
  }
  for (let y = 0; y < h; y += 1) {
    seedZero(y * w);
    seedZero(y * w + (w - 1));
  }
  for (let i = 0; i < total; i += 1) {
    if (assigned[i] !== -1 || isRingTile[i]) continue;
    const l1 = layerTileAt(map, 1, i);
    if ((map.terrainDesign?.waterDepth?.[i] ?? 0) > 0 || (spec.plateauTile !== spec.groundTile && l1 === spec.groundTile) || l1 < 0) {
      assigned[i] = 0;
      queue[qEnd++] = i;
    }
  }

  for (let q = 0; q < qEnd; q += 1) {
    const cur = queue[q]!;
    const cx = cur % w;
    const cy = Math.floor(cur / w);
    const nbrs = [
      cx > 0 ? cur - 1 : -1,
      cx + 1 < w ? cur + 1 : -1,
      cy > 0 ? cur - w : -1,
      cy + 1 < h ? cur + w : -1,
    ];
    for (const ni of nbrs) {
      if (ni < 0 || assigned[ni] !== -1 || isRingTile[ni]) continue;
      if (spec.plateauTile !== spec.groundTile && layerTileAt(map, 1, ni) === spec.plateauTile) continue;
      assigned[ni] = 0;
      queue[qEnd++] = ni;
    }
  }

  // Step 1..MAX_FLAT_HILL_TIER: 각 단의 외곽 절벽 고리(ring_k)와 테라스(terrace_k)를 차례로 벗겨낸다.
  for (let tier = 1; tier <= MAX_FLAT_HILL_TIER; tier += 1) {
    const prevTier = tier - 1;
    const inCurrentRing = new Uint8Array(total);

    // prevTier 에 8방향으로 맞닿은 절벽/테두리/계단 칸은 현재 단의 외곽 고리(ring_tier)다.
    for (let y = 0; y < h; y += 1) {
      for (let x = 0; x < w; x += 1) {
        const i = y * w + x;
        if (assigned[i] !== -1 || !isRingTile[i]) continue;
        let touchesPrev = x === 0 || y === 0 || x === w - 1 || y === h - 1;
        for (let dy = -1; dy <= 1 && !touchesPrev; dy += 1) {
          for (let dx = -1; dx <= 1; dx += 1) {
            if (dx === 0 && dy === 0) continue;
            const nx = x + dx;
            const ny = y + dy;
            if (nx >= 0 && ny >= 0 && nx < w && ny < h && assigned[ny * w + nx] === prevTier) {
              touchesPrev = true;
              break;
            }
          }
        }
        if (touchesPrev) inCurrentRing[i] = 1;
      }
    }

    // 2줄짜리 남쪽 절벽/계단의 윗줄(southUpper / stairTop)도 바로 아랫칸이 ring_tier 면 같은 고리에 포함한다.
    for (let y = h - 2; y >= 0; y -= 1) {
      for (let x = 0; x < w; x += 1) {
        const i = y * w + x;
        const below = (y + 1) * w + x;
        if (assigned[i] !== -1 || inCurrentRing[i] || !isRingTile[i] || !inCurrentRing[below]) continue;
        const l1 = layerTileAt(map, 1, i);
        if (spec.southUpperSet.has(l1) || spec.stairSet.has(l1)) {
          inCurrentRing[i] = 1;
        }
      }
    }

    for (let i = 0; i < total; i += 1) {
      if (inCurrentRing[i]) assigned[i] = tier;
    }

    if (tier === MAX_FLAT_HILL_TIER) {
      for (let i = 0; i < total; i += 1) {
        if (assigned[i] === -1) assigned[i] = tier;
      }
      break;
    }

    // ring_tier 안쪽에 맞닿은 비-테두리 평면 칸에서 시작해 다음 내부 절벽 고리(ring_{tier+1}) 전까지 terrace_tier 를 채운다.
    let tEnd = 0;
    for (let y = 0; y < h; y += 1) {
      for (let x = 0; x < w; x += 1) {
        const i = y * w + x;
        if (assigned[i] !== -1 || isRingTile[i]) continue;
        const touchesRing =
          (x > 0 && inCurrentRing[i - 1] === 1) ||
          (x + 1 < w && inCurrentRing[i + 1] === 1) ||
          (y > 0 && inCurrentRing[i - w] === 1) ||
          (y + 1 < h && inCurrentRing[i + w] === 1);
        if (touchesRing) {
          assigned[i] = tier;
          queue[tEnd++] = i;
        }
      }
    }
    for (let q = 0; q < tEnd; q += 1) {
      const cur = queue[q]!;
      const cx = cur % w;
      const cy = Math.floor(cur / w);
      const nbrs = [
        cx > 0 ? cur - 1 : -1,
        cx + 1 < w ? cur + 1 : -1,
        cy > 0 ? cur - w : -1,
        cy + 1 < h ? cur + w : -1,
      ];
      for (const ni of nbrs) {
        if (ni < 0 || assigned[ni] !== -1 || isRingTile[ni]) continue;
        assigned[ni] = tier;
        queue[tEnd++] = ni;
      }
    }
  }

  const out = new Uint8Array(total);
  for (let i = 0; i < total; i += 1) {
    out[i] = Math.max(0, assigned[i]!);
  }
  return out;
}

export function inferFlatHillMask(map: GameMap, spec: FlatCliffSpec): Uint8Array {
  const levels = inferFlatHillLevels(map, spec);
  const mask = new Uint8Array(levels.length);
  for (let i = 0; i < levels.length; i += 1) mask[i] = levels[i]! > 0 ? 1 : 0;
  return mask;
}

/**
 * 첫 클릭 위치 (x, y) 의 작업 목표 단차를 결정한다:
 * - action === "raise":
 *   - 평지(0단) 또는 현재 단의 절벽 테두리 위에서 시작 → 그 단(최소 1단)을 넓히기
 *   - 이미 만들어진 고원의 안쪽 평면(잔디/길) 위에서 시작 → 한 단 더 높은 언덕(최대 3단) 적층!
 * - action === "flatten":
 *   - 고원(k단) 위에서 시작 → (k - 1)단으로 한 단 깎아 내리기 (평지면 0단 유지)
 */
export function resolveFlatHillTargetTier(
  map: GameMap,
  tileset: TilesetDef | undefined,
  x: number,
  y: number,
  action: "raise" | "flatten",
  contextMode: "outdoor" | "dungeon" = "outdoor",
): number {
  const spec = resolveFlatCliffSpec(tileset, contextMode);
  if (!spec || x < 0 || y < 0 || x >= map.width || y >= map.height) {
    return action === "raise" ? 1 : 0;
  }
  const idx = y * map.width + x;
  const levels = inferFlatHillLevels(map, spec);
  const curLevel = levels[idx] ?? 0;

  if (action === "flatten") {
    return Math.max(0, curLevel - 1);
  }

  if (curLevel === 0) return 1;
  // 절벽 벽면이나 테두리를 잡고 바깥으로 끌 때는 같은 단을 넓히고, 고원 안쪽 바닥을 누르고 끌 때는 한 단 위로 쌓는다!
  if (isBorderOrStairCell(map, spec, idx)) {
    return curLevel;
  }
  return Math.min(MAX_FLAT_HILL_TIER, curLevel + 1);
}

function openRectangles(mask: Uint8Array, width: number, height: number, minW = 3, minH = 4): Uint8Array {
  const out = new Uint8Array(width * height);
  if (width < minW || height < minH) return out;
  for (let y0 = 0; y0 <= height - minH; y0 += 1) {
    for (let x0 = 0; x0 <= width - minW; x0 += 1) {
      let full = true;
      for (let dy = 0; dy < minH && full; dy += 1) {
        const rowOffset = (y0 + dy) * width + x0;
        for (let dx = 0; dx < minW; dx += 1) {
          if (!mask[rowOffset + dx]) {
            full = false;
            break;
          }
        }
      }
      if (!full) continue;
      for (let dy = 0; dy < minH; dy += 1) {
        const rowOffset = (y0 + dy) * width + x0;
        for (let dx = 0; dx < minW; dx += 1) {
          out[rowOffset + dx] = 1;
        }
      }
    }
  }
  return out;
}

/**
 * 상위 단(k단)이 하위 단(k-1단) 위에 자연스럽게 얹히려면:
 * 좌·우·북쪽에 최소 2칸(외곽 테두리 1 + 걸을 수 있는 테라스 1), 남쪽에 최소 3칸(걸을 수 있는 테라스 1 + 남쪽 2단 절벽 2)의 받침이 필요하다.
 * - expandBase === true (적층 그리기 중): 상위 단에 맞춰 하위 단 받침을 자동으로 살짝 넓혀 준다.
 * - expandBase === false (깎기 중): 하위 단이 깎여 받침을 잃은 상위 단 가장자리를 함께 깎아 내린다.
 */
function normalizeMultiTierMasks(
  masks: Uint8Array[],
  width: number,
  height: number,
  locks: Pick<GameMap, "terrainDesign">,
  expandBase: boolean,
  forbidExpand?: ReadonlySet<number>,
): void {
  if (expandBase) {
    // 위에서 아래로: 상위 단을 먼저 3×4 정리한 뒤, 하위 단이 상위 단 둘레(좌우2, 북2, 남3)를 품도록 자동 확장한다.
    for (let k = masks.length - 1; k >= 1; k -= 1) {
      masks[k] = openRectangles(masks[k]!, width, height, 3, 4);
      if (k > 1) {
        const upper = masks[k]!;
        const lower = masks[k - 1]!;
        for (let y = 0; y < height; y += 1) {
          for (let x = 0; x < width; x += 1) {
            if (!upper[y * width + x]) continue;
            for (let dy = -2; dy <= 3; dy += 1) {
              for (let dx = -2; dx <= 2; dx += 1) {
                const nx = Math.min(width - 1, Math.max(0, x + dx));
                const ny = Math.min(height - 1, Math.max(0, y + dy));
                const ni = ny * width + nx;
                if (!terrainLocked(locks.terrainDesign, ni) && !forbidExpand?.has(ni)) lower[ni] = 1;
              }
            }
          }
        }
      }
    }
  }

  // 아래에서 위로: 하위 단(3×4 정리) 안쪽 여백 안에 실제로 들어오는 상위 단만 남기고 다시 3×4 정리한다.
  for (let k = 1; k < masks.length; k += 1) {
    if (k > 1) {
      const lower = masks[k - 1]!;
      const upper = masks[k]!;
      for (let y = 0; y < height; y += 1) {
        for (let x = 0; x < width; x += 1) {
          const i = y * width + x;
          if (!upper[i]) continue;
          let supported = true;
          for (let dy = -2; dy <= 3 && supported; dy += 1) {
            for (let dx = -2; dx <= 2; dx += 1) {
              const nx = x + dx;
              const ny = y + dy;
              if (nx < 0 || ny < 0 || nx >= width || ny >= height || !lower[ny * width + nx]) {
                supported = false;
                break;
              }
            }
          }
          if (!supported) upper[i] = 0;
        }
      }
    }
    masks[k] = openRectangles(masks[k]!, width, height, 3, 4);
  }
}

function expandHillAdditionCells(
  map: Pick<GameMap, "width" | "height" | "terrainDesign">,
  cells: readonly number[],
): number[] {
  if (!cells.length) return [];
  let minX = map.width;
  let maxX = -1;
  let minY = map.height;
  let maxY = -1;
  for (const i of cells) {
    const x = i % map.width;
    const y = Math.floor(i / map.width);
    if (x < minX) minX = x;
    if (x > maxX) maxX = x;
    if (y < minY) minY = y;
    if (y > maxY) maxY = y;
  }
  const spanW = maxX - minX + 1;
  const spanH = maxY - minY + 1;
  const padL = spanW < 3 ? Math.ceil((3 - spanW) / 2) : 0;
  const padR = spanW < 3 ? Math.floor((3 - spanW) / 2) : 0;
  const padT = spanH < 4 ? Math.floor((4 - spanH) / 2) : 0;
  const padB = spanH < 4 ? Math.ceil((4 - spanH) / 2) : 0;

  const out = new Set<number>();
  for (const i of cells) {
    const cx = i % map.width;
    const cy = Math.floor(i / map.width);
    for (let dy = -padT; dy <= padB; dy += 1) {
      for (let dx = -padL; dx <= padR; dx += 1) {
        const x = Math.min(map.width - 1, Math.max(0, cx + dx));
        const y = Math.min(map.height - 1, Math.max(0, cy + dy));
        const idx = y * map.width + x;
        if (!terrainLocked(map.terrainDesign, idx)) out.add(idx);
      }
    }
  }
  return [...out];
}

function neighbourhood(map: Pick<GameMap, "width" | "height">, cells: Iterable<number>): { x: number; y: number; layer: "lower" }[] {
  const dirty = new Map<number, { x: number; y: number; layer: "lower" }>();
  for (const i of cells) {
    const cx = i % map.width;
    const cy = Math.floor(i / map.width);
    for (let dy = -2; dy <= 2; dy += 1) {
      for (let dx = -2; dx <= 2; dx += 1) {
        const x = cx + dx;
        const y = cy + dy;
        if (x >= 0 && y >= 0 && x < map.width && y < map.height) {
          dirty.set(y * map.width + x, { x, y, layer: "lower" });
        }
      }
    }
  }
  return [...dirty.values()];
}

function clearLegacyReliefCells(draft: GameMap, indices: Iterable<number>): void {
  if (!draft.relief) return;
  const levels = draft.relief.levels.slice();
  const ramps = draft.relief.ramps?.slice();
  let changed = false;
  for (const i of indices) {
    if (levels[i]) { levels[i] = 0; changed = true; }
    if (ramps && ramps[i]) { ramps[i] = 0; changed = true; }
  }
  if (!changed) return;
  const nextRelief = { ...draft.relief, levels, ...(ramps ? { ramps } : {}) };
  if (reliefIsFlat(nextRelief)) delete draft.relief;
  else draft.relief = nextRelief;
}

function stampSouthStairSpan(
  nextL1: Int32Array,
  nextL2: Int32Array,
  width: number,
  x0: number,
  x1: number,
  yTop: number,
  yBot: number,
  spec: FlatCliffSpec,
): void {
  const span = x1 - x0 + 1;
  for (let x = x0; x <= x1; x += 1) {
    const topIdx = yTop * width + x;
    const botIdx = yBot * width + x;
    if (span === 1) {
      nextL1[topIdx] = spec.stairTop.single;
      nextL1[botIdx] = spec.stairBottom.single;
    } else if (x === x0) {
      nextL1[topIdx] = spec.stairTop.left;
      nextL1[botIdx] = spec.stairBottom.left;
    } else if (x === x1) {
      nextL1[topIdx] = spec.stairTop.right;
      nextL1[botIdx] = spec.stairBottom.right;
    } else {
      nextL1[topIdx] = spec.stairTop.mid;
      nextL1[botIdx] = spec.stairBottom.mid;
    }
    nextL2[topIdx] = -1;
    nextL2[botIdx] = -1;
  }
}

function applyHillLevelsToDraft(
  beforeMap: GameMap,
  draft: GameMap,
  tileset: TilesetDef,
  spec: FlatCliffSpec,
  prevLevels: Uint8Array,
  nextLevels: Uint8Array,
  protectedStairMask: Uint8Array,
  forceGroundCells: ReadonlySet<number>,
  clipRegion?: FlatClipRegion,
): Set<number> {
  const w = draft.width;
  const h = draft.height;
  const lvlAt = (x: number, y: number): number => (x >= 0 && y >= 0 && x < w && y < h ? nextLevels[y * w + x]! : 0);
  const changed = new Set<number>();

  const nextL1 = new Int32Array(w * h);
  const nextL2 = new Int32Array(w * h);
  for (let i = 0; i < w * h; i += 1) {
    nextL1[i] = layerTileAt(draft, 1, i);
    nextL2[i] = layerTileAt(draft, 2, i);
  }

  const structureCells = new Set<number>();
  for (const p of beforeMap.structurePlacements ?? []) {
    for (let sy = p.y; sy < p.y + p.h; sy += 1) {
      for (let sx = p.x; sx < p.x + p.w; sx += 1) {
        if (sx >= 0 && sy >= 0 && sx < w && sy < h) structureCells.add(sy * w + sx);
      }
    }
  }

  for (let y = 0; y < h; y += 1) {
    for (let x = 0; x < w; x += 1) {
      const i = y * w + x;
      if (cellClipProtected(draft, i, clipRegion)) continue;
      const curLvl = nextLevels[i]!;

      if (curLvl >= 1) {
        const n = lvlAt(x, y - 1) >= curLvl;
        const s = lvlAt(x, y + 1) >= curLvl;
        const s2 = lvlAt(x, y + 2) >= curLvl;
        const west = lvlAt(x - 1, y) >= curLvl;
        const east = lvlAt(x + 1, y) >= curLvl;

        let targetL1 = spec.plateauTile;
        let targetL2 = -1;

        if (!s) {
          targetL1 = !n
            ? spec.southSingle[Math.abs(x * 3 + y) % spec.southSingle.length]!
            : spec.southLower[Math.abs(x * 3 + y) % spec.southLower.length]!;
        } else if (!s2 && n) {
          targetL1 = spec.southUpper[Math.abs(x) % spec.southUpper.length]!;
        } else if (!n && !west) {
          targetL1 = spec.rimNW;
          targetL2 = spec.solidOverlayTile;
        } else if (!n && !east) {
          targetL1 = spec.rimNE;
          targetL2 = spec.solidOverlayTile;
        } else if (!n) {
          targetL1 = spec.rimN[Math.abs(x + y) % spec.rimN.length]!;
          targetL2 = spec.solidOverlayTile;
        } else if (!west) {
          targetL1 = spec.rimW;
          targetL2 = spec.solidOverlayTile;
        } else if (!east) {
          targetL1 = spec.rimE;
          targetL2 = spec.solidOverlayTile;
        } else {
          const prevTile = layerTileAt(beforeMap, 1, i);
          const prevL2 = layerTileAt(beforeMap, 2, i);
          const keepStructure = structureCells.has(i) && !forceGroundCells.has(i) && prevTile >= 0;
          const keepCustomFloor =
            keepStructure || (
              prevLevels[i] === curLvl &&
              !forceGroundCells.has(i) &&
              prevTile >= 0 &&
              prevTile !== spec.groundTile &&
              !spec.hillSignatureSet.has(prevTile)
            );
          targetL1 = keepCustomFloor ? prevTile : spec.plateauTile;
          targetL2 = keepCustomFloor && prevL2 !== spec.solidOverlayTile ? prevL2 : -1;
        }

        nextL1[i] = targetL1;
        nextL2[i] = targetL2;
      } else if (prevLevels[i]! >= 1 || forceGroundCells.has(i)) {
        nextL1[i] = spec.groundTile;
        nextL2[i] = -1;
      }
    }
  }

  // 각 단의 남쪽 절벽에 원래 있던 돌계단 보존
  for (let tier = 1; tier <= MAX_FLAT_HILL_TIER; tier += 1) {
    for (let y = 1; y < h; y += 1) {
      let x = 0;
      while (x < w) {
        const botIdx = y * w + x;
        const topIdx = (y - 1) * w + x;
        const isTierSouthWallPair =
          !cellClipProtected(draft, botIdx, clipRegion) &&
          !cellClipProtected(draft, topIdx, clipRegion) &&
          nextLevels[botIdx] === tier &&
          lvlAt(x, y + 1) < tier &&
          nextLevels[topIdx] === tier &&
          (protectedStairMask[botIdx] === 1 || protectedStairMask[topIdx] === 1);
        if (!isTierSouthWallPair) {
          x += 1;
          continue;
        }
        let xEnd = x;
        while (
          xEnd + 1 < w &&
          !cellClipProtected(draft, y * w + (xEnd + 1), clipRegion) &&
          !cellClipProtected(draft, (y - 1) * w + (xEnd + 1), clipRegion) &&
          nextLevels[y * w + (xEnd + 1)] === tier &&
          lvlAt(xEnd + 1, y + 1) < tier &&
          nextLevels[(y - 1) * w + (xEnd + 1)] === tier &&
          (protectedStairMask[y * w + (xEnd + 1)] === 1 || protectedStairMask[(y - 1) * w + (xEnd + 1)] === 1)
        ) {
          xEnd += 1;
        }
        stampSouthStairSpan(nextL1, nextL2, w, x, xEnd, y - 1, y, spec);
        x = xEnd + 1;
      }
    }
  }

  const prevTiles: { index: number; prev: number; next: number }[] = [];
  for (let i = 0; i < w * h; i += 1) {
    if (cellClipProtected(draft, i, clipRegion)) continue;
    const cur1 = layerTileAt(draft, 1, i);
    const cur2 = layerTileAt(draft, 2, i);
    if (cur1 !== nextL1[i] || cur2 !== nextL2[i]) {
      clearTileStack(draft, "lower", i);
      setLayerTileAt(draft, 1, i, nextL1[i]!);
      setLayerTileAt(draft, 2, i, nextL2[i]!);
      prevTiles.push({ index: i, prev: cur1, next: nextL1[i]! });
      changed.add(i);
    }
  }

  if (draft.terrainDesign?.waterDepth) {
    const depth = draft.terrainDesign.waterDepth.slice();
    let depthChanged = false;
    for (let i = 0; i < w * h; i += 1) {
      if (!cellClipProtected(draft, i, clipRegion) && (nextLevels[i]! >= 1 || forceGroundCells.has(i)) && depth[i]! > 0) {
        depth[i] = 0;
        depthChanged = true;
        changed.add(i);
      }
    }
    if (depthChanged) {
      draft.terrainDesign = { ...draft.terrainDesign, waterDepth: depth };
      const norm = normalizeTerrainDesign(draft.terrainDesign, w * h);
      if (norm) draft.terrainDesign = norm;
      else delete draft.terrainDesign;
    }
  }

  if (prevTiles.length) {
    const canWrite = (x: number, y: number): boolean => !cellClipProtected(draft, y * w + x, clipRegion);
    const points = prevTiles.map((e) => ({ x: e.index % w, y: Math.floor(e.index / w) }));
    for (const group of autotileGroupsForTileset(tileset)) {
      if ((group.layer ?? "lower") !== "lower") continue;
      if (prevTiles.some((e) => autotileEditTriggersGroup(group, e.prev, e.next))) {
        shapeAutotileGroupAround(draft, group, points, canWrite);
      }
    }
  }

  clearLegacyReliefCells(draft, changed);
  compactMapLayers(draft);
  return changed;
}

/**
 * 1:1 다중 언덕 그리기("raise") 및 순차 지형 깎기("flatten"):
 * - mode === "raise": targetTier(1~3단) 마스크에 칠한 칸을 추가하고 하위 받침 테라스까지 정돈해 다중 절벽을 만든다.
 * - mode === "flatten": 칠한 칸을 targetTier(0~2단) 이하로 한 단 깎아 내리고 남은 각 단 절벽을 다시 감싼다.
 */
export function paintFlatHillOrGroundCells(
  mapId: MapId,
  cells: readonly number[],
  mode: "raise" | "flatten",
  contextMode: "outdoor" | "dungeon" = "outdoor",
  targetTier?: number,
): boolean {
  const project = store.getCurrent();
  const map = project.maps[mapId];
  if (!map || !cells.length) return false;
  const tileset = project.tilesets[map.tilesetId];
  const spec = resolveFlatCliffSpec(tileset, contextMode);
  if (!tileset || !spec) return false;

  const editable = cells.filter((i) => i >= 0 && i < map.width * map.height && !terrainLocked(map.terrainDesign, i));
  if (!editable.length) return false;

  const prevLevels = inferFlatHillLevels(map, spec);
  const masks: Uint8Array[] = [new Uint8Array(prevLevels.length)];
  for (let k = 1; k <= MAX_FLAT_HILL_TIER; k += 1) {
    const m = new Uint8Array(prevLevels.length);
    for (let i = 0; i < prevLevels.length; i += 1) m[i] = prevLevels[i]! >= k ? 1 : 0;
    masks.push(m);
  }

  const touchedSet = new Set<number>();
  const resolvedTier = targetTier !== undefined
    ? Math.max(0, Math.min(MAX_FLAT_HILL_TIER, targetTier))
    : (mode === "raise" ? 1 : 0);

  if (mode === "raise") {
    const tier = Math.max(1, resolvedTier);
    const expanded = expandHillAdditionCells(map, editable);
    for (const i of expanded) {
      for (let k = 1; k <= tier; k += 1) masks[k]![i] = 1;
      touchedSet.add(i);
    }
    normalizeMultiTierMasks(masks, map.width, map.height, map, true);
  } else {
    const capTier = Math.max(0, resolvedTier);
    for (const i of editable) {
      for (let k = capTier + 1; k <= MAX_FLAT_HILL_TIER; k += 1) {
        masks[k]![i] = 0;
      }
      touchedSet.add(i);
    }
    normalizeMultiTierMasks(masks, map.width, map.height, map, false);
  }

  const nextLevels = new Uint8Array(prevLevels.length);
  for (let k = 1; k <= MAX_FLAT_HILL_TIER; k += 1) {
    const m = masks[k]!;
    for (let i = 0; i < nextLevels.length; i += 1) {
      if (m[i]) nextLevels[i] = k;
    }
  }

  const protectedStairMask = new Uint8Array(map.width * map.height);
  for (let i = 0; i < map.width * map.height; i += 1) {
    if (!touchedSet.has(i) && spec.stairSet.has(layerTileAt(map, 1, i))) {
      protectedStairMask[i] = 1;
    }
  }

  const forceGround = mode === "flatten" && resolvedTier === 0 ? new Set<number>(editable) : new Set<number>();
  let anyDiff = false;
  for (let i = 0; i < nextLevels.length; i += 1) {
    if (prevLevels[i] !== nextLevels[i]) { anyDiff = true; break; }
  }
  if (!anyDiff && forceGround.size > 0) {
    anyDiff = editable.some((i) =>
      layerTileAt(map, 1, i) !== spec.groundTile ||
      layerTileAt(map, 2, i) >= 0 ||
      (map.terrainDesign?.waterDepth?.[i] ?? 0) > 0 ||
      (map.relief?.levels[i] ?? 0) > 0,
    );
  }
  if (!anyDiff) return false;

  const dirtyEstimate = new Set<number>(touchedSet);
  for (let i = 0; i < nextLevels.length; i += 1) {
    if (prevLevels[i] !== nextLevels[i]) dirtyEstimate.add(i);
  }

  let didChange = false;
  store.updateMapTiles(
    mapId,
    (draft) => {
      const changed = applyHillLevelsToDraft(map, draft, tileset, spec, prevLevels, nextLevels, protectedStairMask, forceGround);
      didChange = changed.size > 0;
    },
    {
      label: mode === "raise" ? `지형 · ${Math.max(1, resolvedTier)}단 언덕` : "지형 · 땅(깎기)",
      cells: neighbourhood(map, dirtyEstimate),
      ...(map.relief ? { relief: true } : {}),
    },
  );
  return didChange;
}

export function paintFlatWaterCells(
  mapId: MapId,
  cells: readonly number[],
  soften = false,
  contextMode: "outdoor" | "dungeon" = "outdoor",
): boolean {
  const project = store.getCurrent();
  const map = project.maps[mapId];
  if (!map || !cells.length) return false;
  const tileset = project.tilesets[map.tilesetId];
  if (!tileset) return false;

  const lakeshore = autotileGroupsForTileset(tileset).find((g) => g.id === "beodeul_lakeshore_grass");
  const waterTile = lakeshore ? lakeshore.variantMap["255"] : terrainMaterialTile(tileset, "water");
  if (waterTile === undefined || waterTile < 0) return false;

  const points = (soften ? softenShore(map, cells) : [...cells]).filter(
    (i) => i >= 0 && i < map.width * map.height && !terrainLocked(map.terrainDesign, i),
  );
  if (!points.length) return false;

  const spec = resolveFlatCliffSpec(tileset, contextMode);
  const prevLevels = spec ? inferFlatHillLevels(map, spec) : null;
  let nextLevels: Uint8Array | null = null;
  const protectedStairMask = new Uint8Array(map.width * map.height);

  if (spec && prevLevels) {
    const masks: Uint8Array[] = [new Uint8Array(prevLevels.length)];
    for (let k = 1; k <= MAX_FLAT_HILL_TIER; k += 1) {
      const m = new Uint8Array(prevLevels.length);
      for (let i = 0; i < prevLevels.length; i += 1) m[i] = prevLevels[i]! >= k ? 1 : 0;
      for (const p of points) m[p] = 0;
      masks.push(m);
    }
    normalizeMultiTierMasks(masks, map.width, map.height, map, false);
    nextLevels = new Uint8Array(prevLevels.length);
    for (let k = 1; k <= MAX_FLAT_HILL_TIER; k += 1) {
      const m = masks[k]!;
      for (let i = 0; i < nextLevels.length; i += 1) if (m[i]) nextLevels[i] = k;
    }
    const pointSet = new Set(points);
    for (let i = 0; i < prevLevels.length; i += 1) {
      if (!pointSet.has(i) && spec.stairSet.has(layerTileAt(map, 1, i))) {
        protectedStairMask[i] = 1;
      }
    }
  }

  const depthBefore = map.terrainDesign?.waterDepth;
  const wet = new Set<number>(points);
  for (let i = 0; i < map.width * map.height; i += 1) {
    if ((depthBefore?.[i] ?? 0) > 0) wet.add(i);
  }
  const depth = new Array<number>(map.width * map.height).fill(0);
  const queue: number[] = [];
  for (const i of wet) {
    const x = i % map.width;
    const y = Math.floor(i / map.width);
    const shore = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => {
      const nx = x + dx!;
      const ny = y + dy!;
      return nx < 0 || ny < 0 || nx >= map.width || ny >= map.height || !wet.has(ny * map.width + nx);
    });
    if (shore) {
      depth[i] = 1;
      queue.push(i);
    }
  }
  for (let n = 0; n < queue.length; n += 1) {
    const i = queue[n]!;
    const x = i % map.width;
    const y = Math.floor(i / map.width);
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const nx = x + dx;
      const ny = y + dy;
      const j = ny * map.width + nx;
      if (nx < 0 || ny < 0 || nx >= map.width || ny >= map.height || !wet.has(j) || depth[j]) continue;
      depth[j] = Math.min(14, depth[i]! + 1);
      queue.push(j);
    }
  }

  const groups = autotileGroupsForTileset(tileset).filter((g) => (g.layer ?? "lower") === "lower");
  const waterGroup = lakeshore ?? groups.find((g) => g.memberTileIds.includes(waterTile));
  const affected = new Set<number>(points);
  if (prevLevels && nextLevels) {
    for (let i = 0; i < prevLevels.length; i += 1) {
      if (prevLevels[i] !== nextLevels[i]) affected.add(i);
    }
  }

  store.updateMapTiles(
    mapId,
    (draft) => {
      if (spec && prevLevels && nextLevels) {
        applyHillLevelsToDraft(map, draft, tileset, spec, prevLevels, nextLevels, protectedStairMask, new Set());
      }
      const prevTiles = points.map((i) => layerTileAt(draft, 1, i));
      const xy = points.map((i) => ({ x: i % draft.width, y: Math.floor(i / draft.width) }));
      for (const i of points) {
        clearTileStack(draft, "lower", i);
        setLayerTileAt(draft, 1, i, waterTile);
        setLayerTileAt(draft, 2, i, -1);
      }
      const nextDepth = depth.map((d, i) => (terrainLocked(map.terrainDesign, i) ? depthBefore?.[i] ?? 0 : d));
      draft.terrainDesign = { ...draft.terrainDesign, waterDepth: nextDepth };
      const canWrite = (x: number, y: number): boolean => !terrainLocked(draft.terrainDesign, y * draft.width + x);
      for (const group of groups) {
        if (group !== waterGroup && prevTiles.some((v) => autotileEditTriggersGroup(group, v, waterTile))) {
          shapeAutotileGroupAround(draft, group, xy, canWrite);
        }
      }
      if (waterGroup) shapeAutotileGroupAround(draft, waterGroup, xy, canWrite);
      clearLegacyReliefCells(draft, points);
      compactMapLayers(draft);
    },
    {
      label: "지형 · 물",
      cells: neighbourhood(map, affected),
      ...(map.relief ? { relief: true } : {}),
    },
  );
  return true;
}

function roadFootprint(map: Pick<GameMap, "width" | "height">, points: readonly TerrainPoint[], width: number): TerrainPoint[] {
  const cells = new Map<number, TerrainPoint>();
  const half = Math.floor((width - 1) / 2);
  points.forEach((p, n) => {
    const neighbours = [points[n - 1], points[n + 1]].filter((q): q is TerrainPoint => Boolean(q));
    if (!neighbours.length) neighbours.push({ x: p.x, y: p.y + 1 });
    for (const q of neighbours) {
      for (let side = -half; side < width - half; side += 1) {
        const x = p.x + (q.y !== p.y ? side : 0);
        const y = p.y + (q.x !== p.x ? side : 0);
        if (x >= 0 && y >= 0 && x < map.width && y < map.height) {
          cells.set(y * map.width + x, { x, y });
        }
      }
    }
  });
  return [...cells.values()];
}

function isBlockedWaterTile(tileset: TilesetDef, tileId: number): boolean {
  const pass = tileset.passability?.[tileId];
  if (!pass) return true;
  return !(pass.up && pass.down && pass.left && pass.right);
}

export function buildWaterTileSet(tileset: TilesetDef): Set<number> {
  const set = new Set<number>();
  const baseWater = terrainMaterialTile(tileset, "water");
  if (baseWater !== undefined && baseWater >= 0 && isBlockedWaterTile(tileset, baseWater)) set.add(baseWater);
  for (const g of autotileGroupsForTileset(tileset)) {
    if (/water|river|lake|canal|lakeshore|lava|물|강|호수|운하|용암/i.test(`${g.id} ${g.name}`)) {
      for (const id of g.memberTileIds) {
        if (isBlockedWaterTile(tileset, id)) set.add(id);
      }
    }
  }
  return set;
}

export function paintFlatRoadStroke(
  mapId: MapId,
  rawPoints: readonly TerrainPoint[],
  width: number,
  symmetry: GameMap["terrainDesign"] extends never ? never : import("./editorState").EditorState["terrainSymmetry"],
  contextMode: "outdoor" | "dungeon" = "outdoor",
): { ok: boolean; stairs: number; bridges: number; cells: number } {
  const project = store.getCurrent();
  const map = project.maps[mapId];
  if (!map || rawPoints.length < 2) return { ok: false, stairs: 0, bridges: 0, cells: 0 };
  const tileset = project.tilesets[map.tilesetId];
  if (!tileset) return { ok: false, stairs: 0, bridges: 0, cells: 0 };

  const spec = resolveFlatCliffSpec(tileset, contextMode);
  const roadTile = terrainRoadTile(tileset) ?? terrainMaterialTile(tileset, "dirt") ?? spec?.rimStepTile ?? 0;
  const waterSet = buildWaterTileSet(tileset);

  const footprintIndices = new Set<number>();
  const centerlineIndices = new Set<number>();
  for (const variant of symmetryVariants(symmetry, map.width, map.height)) {
    const transformed = rawPoints.map((p) => transformPoint(p, map.width, map.height, variant));
    const line = lineCells(transformed);
    for (const lp of line) {
      if (lp.x >= 0 && lp.y >= 0 && lp.x < map.width && lp.y < map.height) {
        centerlineIndices.add(lp.y * map.width + lp.x);
      }
    }
    for (const pt of roadFootprint(map, line, width)) {
      const idx = pt.y * map.width + pt.x;
      if (!terrainLocked(map.terrainDesign, idx)) footprintIndices.add(idx);
    }
  }
  if (!footprintIndices.size) return { ok: false, stairs: 0, bridges: 0, cells: 0 };

  const stairColumnsByBotY = new Map<number, Set<number>>();
  const stairCellSet = new Set<number>();
  const half = Math.floor((width - 1) / 2);

  if (spec) {
    for (const idx of centerlineIndices) {
      const cx = idx % map.width;
      const cy = Math.floor(idx / map.width);
      const t = layerTileAt(map, 1, idx);
      let botY = -1;
      if (spec.southLowerSet.has(t) || spec.stairSet.has(t)) {
        const upIdx = cy > 0 ? (cy - 1) * map.width + cx : -1;
        const upTile = upIdx >= 0 ? layerTileAt(map, 1, upIdx) : -1;
        botY = upIdx >= 0 && (spec.southUpperSet.has(upTile) || spec.stairSet.has(upTile))
          ? cy
          : (cy + 1 < map.height && spec.southLowerSet.has(layerTileAt(map, 1, (cy + 1) * map.width + cx)) ? cy + 1 : cy);
      } else if (spec.southUpperSet.has(t) && cy + 1 < map.height) {
        botY = cy + 1;
      }
      if (botY < 0) continue;
      let set = stairColumnsByBotY.get(botY);
      if (!set) { set = new Set<number>(); stairColumnsByBotY.set(botY, set); }
      for (let side = -half; side < width - half; side += 1) {
        const x = cx + side;
        if (x < 0 || x >= map.width) continue;
        const botTile = layerTileAt(map, 1, botY * map.width + x);
        if (spec.southLowerSet.has(botTile) || spec.stairSet.has(botTile)) {
          set.add(x);
        }
      }
    }
  }

  const nextL1 = new Int32Array(map.width * map.height);
  const nextL2 = new Int32Array(map.width * map.height);
  for (let i = 0; i < map.width * map.height; i += 1) {
    nextL1[i] = layerTileAt(map, 1, i);
    nextL2[i] = layerTileAt(map, 2, i);
  }

  let stairSpans = 0;
  if (spec) {
    for (const [botY, cols] of stairColumnsByBotY) {
      const sorted = [...cols].sort((a, b) => a - b);
      let k = 0;
      while (k < sorted.length) {
        const x0 = sorted[k]!;
        let x1 = x0;
        while (k + 1 < sorted.length && sorted[k + 1] === x1 + 1) {
          k += 1;
          x1 = sorted[k]!;
        }
        const topY = Math.max(0, botY - 1);
        const topHasUpper = topY < botY && (spec.southUpperSet.has(layerTileAt(map, 1, topY * map.width + x0)) || spec.stairSet.has(layerTileAt(map, 1, topY * map.width + x0)));
        if (topHasUpper) {
          stampSouthStairSpan(nextL1, nextL2, map.width, x0, x1, topY, botY, spec);
          for (let x = x0; x <= x1; x += 1) {
            stairCellSet.add(topY * map.width + x);
            stairCellSet.add(botY * map.width + x);
          }
        } else {
          for (let x = x0; x <= x1; x += 1) {
            const bi = botY * map.width + x;
            nextL1[bi] = spec.stairBottom.single;
            nextL2[bi] = -1;
            stairCellSet.add(bi);
          }
        }
        stairSpans += 1;
        k += 1;
      }
    }
  }

  const bridgeCells = new Set<number>();
  const roadCells: number[] = [];

  for (const idx of footprintIndices) {
    if (stairCellSet.has(idx)) continue;
    if (layerTileAt(map, 3, idx) >= 0 || layerTileAt(map, 4, idx) >= 0) continue;
    if (map.events.some((e) => e.x === idx % map.width && e.y === Math.floor(idx / map.width))) continue;

    const cur1 = layerTileAt(map, 1, idx);
    const cur2 = layerTileAt(map, 2, idx);
    const isWet = (map.terrainDesign?.waterDepth?.[idx] ?? 0) > 0 || waterSet.has(cur1);

    if (isWet && spec) {
      const deck = spec.bridgeDeck[Math.abs(idx) % spec.bridgeDeck.length]!;
      nextL1[idx] = deck;
      nextL2[idx] = -1;
      bridgeCells.add(idx);
      continue;
    }

    if (spec && (spec.southUpperSet.has(cur1) || spec.southLowerSet.has(cur1) || spec.stairSet.has(cur1))) {
      continue;
    }

    if (spec && (spec.rimSet.has(cur1) || (spec.solidOverlayTile >= 0 && cur2 === spec.solidOverlayTile))) {
      if (!centerlineIndices.has(idx)) continue;
      nextL1[idx] = roadTile;
      nextL2[idx] = -1;
      roadCells.push(idx);
      stairSpans += 1;
      continue;
    }

    nextL1[idx] = roadTile;
    nextL2[idx] = -1;
    roadCells.push(idx);
  }

  const allTouched = new Set<number>([...stairCellSet, ...bridgeCells, ...roadCells]);
  if (!allTouched.size) return { ok: false, stairs: 0, bridges: 0, cells: 0 };

  store.updateMapTiles(
    mapId,
    (draft) => {
      const prevRoadEdits: { index: number; prev: number; next: number }[] = [];
      for (const idx of allTouched) {
        const prev1 = layerTileAt(draft, 1, idx);
        clearTileStack(draft, "lower", idx);
        setLayerTileAt(draft, 1, idx, nextL1[idx]!);
        setLayerTileAt(draft, 2, idx, nextL2[idx]!);
        if (!stairCellSet.has(idx) && !bridgeCells.has(idx)) {
          prevRoadEdits.push({ index: idx, prev: prev1, next: nextL1[idx]! });
        }
      }

      if (bridgeCells.size > 0 && draft.terrainDesign?.waterDepth) {
        const depth = draft.terrainDesign.waterDepth.slice();
        for (const bi of bridgeCells) depth[bi] = 0;
        draft.terrainDesign = { ...draft.terrainDesign, waterDepth: depth };
        const norm = normalizeTerrainDesign(draft.terrainDesign, draft.width * draft.height);
        if (norm) draft.terrainDesign = norm;
        else delete draft.terrainDesign;
      }

      if (prevRoadEdits.length > 0) {
        const canWrite = (x: number, y: number): boolean => !terrainLocked(draft.terrainDesign, y * draft.width + x);
        const roadPts = prevRoadEdits.map((e) => ({ x: e.index % draft.width, y: Math.floor(e.index / draft.width) }));
        for (const group of autotileGroupsForTileset(tileset)) {
          if ((group.layer ?? "lower") !== "lower") continue;
          if (waterSet.has(group.memberTileIds[0] ?? -1)) continue;
          if (prevRoadEdits.some((e) => autotileEditTriggersGroup(group, e.prev, e.next))) {
            shapeAutotileGroupAround(draft, group, roadPts, canWrite);
          }
        }
      }

      clearLegacyReliefCells(draft, allTouched);
      compactMapLayers(draft);
    },
    {
      label: "지형 · 길",
      cells: neighbourhood(map, allTouched),
      ...(map.relief ? { relief: true } : {}),
    },
  );

  return {
    ok: true,
    stairs: stairSpans,
    bridges: bridgeCells.size,
    cells: allTouched.size,
  };
}

export function detectFlatTerrainMode(map: Pick<GameMap, "name" | "width" | "height" | "lowerTiles"> | undefined, tileset: TilesetDef | undefined): "outdoor" | "dungeon" {
  if (!tileset) return "outdoor";
  if (/dungeon|cave|동굴|던전/i.test(`${tileset.id} ${tileset.name}`) && !/beodeul_city/i.test(tileset.id)) return "dungeon";
  if (!map) return "outdoor";
  const dSpec = resolveFlatCliffSpec(tileset, "dungeon");
  const oSpec = resolveFlatCliffSpec(tileset, "outdoor");
  let dungeonCount = 0;
  let outdoorCount = 0;
  let outdoorGrass = 0;
  const step = Math.max(1, Math.floor((map.width * map.height) / 180));
  for (let i = 0; i < map.lowerTiles.length; i += step) {
    const tile = map.lowerTiles[i] ?? -1;
    if (tile < 0) continue;
    const meta = tileset.tileMeta?.[tile];
    const text = `${meta?.label ?? ""} ${(meta?.tags ?? []).join(" ")}`;
    if (/던전|동굴|용암|얼음굴|바위 채움|dungeon|cave/i.test(text)) dungeonCount += 1;
    else outdoorCount += 1;
    if (oSpec && tile === oSpec.groundTile) outdoorGrass += 1;
  }
  let dungeonExclusiveHill = 0;
  let outdoorExclusiveHill = 0;
  if (dSpec && dSpec.hasDedicatedCliffSpec && oSpec && dSpec.groundTile !== oSpec.groundTile) {
    for (let i = 0; i < map.lowerTiles.length; i += 1) {
      const tile = map.lowerTiles[i] ?? -1;
      if (tile < 0) continue;
      const inD = dSpec.hillSignatureSet.has(tile);
      const inO = oSpec.hillSignatureSet.has(tile);
      if (inD && !inO) dungeonExclusiveHill += 1;
      else if (inO && !inD) outdoorExclusiveHill += 1;
    }
    if (dungeonExclusiveHill > 0 && dungeonExclusiveHill > outdoorExclusiveHill) return "dungeon";
    if (outdoorExclusiveHill > 0 && outdoorExclusiveHill >= dungeonExclusiveHill) return "outdoor";
  }
  if (dungeonCount >= 6 && dungeonCount > outdoorCount) return "dungeon";
  if (/던전|동굴|지하|미궁|유적|폐광|광산|dungeon|cave|mine/i.test(map.name)) {
    if (map.lowerTiles.every((t) => t < 0) || (outdoorGrass === 0 && outdoorExclusiveHill === 0)) return "dungeon";
  }
  return "outdoor";
}

export interface FlatHillStats {
  readonly spec: FlatCliffSpec;
  readonly levels: Uint8Array;
  readonly maxTier: number;
  readonly highCells: number;
  readonly stairCells: number;
}

export function flatHillStats(
  map: GameMap,
  tileset: TilesetDef | undefined,
  contextMode?: "outdoor" | "dungeon",
  style?: FlatHillStyleOptions,
): FlatHillStats | null {
  const mode = contextMode ?? detectFlatTerrainMode(map, tileset);
  const primarySpec = resolveFlatCliffSpec(tileset, mode, style);
  if (!primarySpec || !primarySpec.hasDedicatedCliffSpec) return null;

  const evalSpec = (spec: FlatCliffSpec): FlatHillStats & { southHits: number } => {
    const levels = inferFlatHillLevels(map, spec);
    let maxTier = 0;
    let highCells = 0;
    let stairCells = 0;
    let southHits = 0;
    for (let i = 0; i < levels.length; i += 1) {
      const lv = levels[i]!;
      if (lv > maxTier) maxTier = lv;
      if (lv > 0) highCells += 1;
      const l1 = layerTileAt(map, 1, i);
      if (spec.stairSet.has(l1)) stairCells += 1;
      if (spec.southLowerSet.has(l1) || spec.southUpperSet.has(l1)) southHits += 1;
    }
    return { spec, levels, maxTier, highCells, stairCells, southHits };
  };

  let best = evalSpec(primarySpec);
  if (mode === "outdoor" && !style?.cliffStyle && isBeodeulCitySheet(tileset)) {
    for (const altStyle of ["snowfield", "desert-oasis", "mining-valley"] as const) {
      const altSpec = resolveFlatCliffSpec(tileset, mode, { cliffStyle: altStyle });
      if (!altSpec) continue;
      const alt = evalSpec(altSpec);
      if (alt.southHits > best.southHits || (alt.southHits === best.southHits && alt.highCells > best.highCells)) {
        best = alt;
      }
    }
  }
  return { spec: best.spec, levels: best.levels, maxTier: best.maxTier, highCells: best.highCells, stairCells: best.stairCells };
}

export function activeFlatCliffSpec(map: GameMap, tileset: TilesetDef, mode: "outdoor" | "dungeon", style?: FlatHillStyleOptions): FlatCliffSpec | null {
  if (style?.cliffStyle || style?.groundStyle) return resolveFlatCliffSpec(tileset, mode, style);
  return flatHillStats(map, tileset, mode)?.spec ?? resolveFlatCliffSpec(tileset, mode);
}

/**
 * AI 도구·헤드리스용 순수 초안(draft) 1:1 평지 격자 언덕 적용기 (store 의존 없음, map.relief Y-오프셋 생성 안 함).
 * targetGrid(H×W)의 각 칸 높이를 0~3단으로 정규화해 원본 절벽/테두리/고원 타일을 1:1 정위치 격자에 직접 굽는다.
 */
export function applyFlatHillGridToDraft(
  draft: GameMap,
  tileset: TilesetDef,
  targetGrid: readonly (readonly number[])[],
  options?: {
    contextMode?: "outdoor" | "dungeon";
    reset?: boolean;
    clearLegacyCells?: Iterable<number>;
    /** 정규화 결과가 0단인 칸 중 고아 절벽·테두리 잔재를 바닥 타일로 강제 복구할 셀 인덱스 목록. */
    forceGroundCells?: Iterable<number>;
    clipRegion?: FlatClipRegion;
    cliffStyle?: FlatCliffStyle;
    groundStyle?: string;
  },
): { ok: boolean; changed: number; levels: Uint8Array; maxTier: number; stairCells: number; reason: string } {
  const mode = options?.contextMode ?? detectFlatTerrainMode(draft, tileset);
  const clipRegion = options?.clipRegion;
  const style: FlatHillStyleOptions | undefined = options?.cliffStyle || options?.groundStyle
    ? { ...(options.cliffStyle ? { cliffStyle: options.cliffStyle } : {}), ...(options.groundStyle ? { groundStyle: options.groundStyle } : {}) }
    : undefined;
  const spec = activeFlatCliffSpec(draft, tileset, mode, style);
  const w = draft.width;
  const h = draft.height;
  const total = w * h;
  if (!spec || !spec.hasDedicatedCliffSpec) {
    return { ok: false, changed: 0, levels: new Uint8Array(total), maxTier: 0, stairCells: 0, reason: "이 칩셋에는 1:1 평지 격자 절벽 타일이 없습니다" };
  }

  const beforeSnapshot: GameMap = {
    ...draft,
    lowerTiles: draft.lowerTiles.slice(),
    upperTiles: draft.upperTiles.slice(),
    ...cloneExtraLayers(draft),
  };
  const prevLevels = inferFlatHillLevels(beforeSnapshot, spec);
  const reset = options?.reset === true;

  const masks: Uint8Array[] = [new Uint8Array(total)];
  for (let k = 1; k <= MAX_FLAT_HILL_TIER; k += 1) masks.push(new Uint8Array(total));

  let hasRaise = false;
  const forbidExpand = new Set<number>();
  const forceGround = new Set<number>();

  for (let y = 0; y < h; y += 1) {
    const row = targetGrid[y];
    for (let x = 0; x < w; x += 1) {
      const i = y * w + x;
      const inClip = inClipRegion(x, y, clipRegion);
      const locked = terrainLocked(draft.terrainDesign, i) || !inClip;
      if (!inClip) forbidExpand.add(i);
      const prev = prevLevels[i]!;
      const raw = row?.[x] ?? 0;
      const desired = locked ? prev : Math.max(0, Math.min(MAX_FLAT_HILL_TIER, Math.round(raw)));
      if (desired > prev) hasRaise = true;
      if (desired < prev) {
        forbidExpand.add(i);
        if (desired === 0) forceGround.add(i);
      } else if (!locked && reset && desired === 0 && (prev > 0 || (draft.relief?.levels[i] ?? 0) > 0)) {
        forbidExpand.add(i);
        forceGround.add(i);
      }
      for (let k = 1; k <= desired; k += 1) masks[k]![i] = 1;
    }
  }

  // 기존 1:1 고원에서 낮춤이 섞이지 않은 올림이면 상위 단의 받침 테라스를 자동 확보해 상위 단이 증발하지 않게 한다.
  normalizeMultiTierMasks(masks, w, h, draft, hasRaise, forbidExpand);

  const nextLevels = new Uint8Array(total);
  let maxTier = 0;
  for (let k = 1; k <= MAX_FLAT_HILL_TIER; k += 1) {
    const m = masks[k]!;
    for (let i = 0; i < total; i += 1) {
      if (m[i]) {
        nextLevels[i] = k;
        if (k > maxTier) maxTier = k;
      }
    }
  }
  if (clipRegion) {
    maxTier = 0;
    for (let i = 0; i < total; i += 1) {
      if (!inClipRegion(i % w, Math.floor(i / w), clipRegion)) nextLevels[i] = prevLevels[i]!;
      if (nextLevels[i]! > maxTier) maxTier = nextLevels[i]!;
    }
  }

  if (options?.forceGroundCells) {
    for (const i of options.forceGroundCells) {
      if (i >= 0 && i < total && !terrainLocked(draft.terrainDesign, i) && nextLevels[i] === 0) {
        forceGround.add(i);
      }
    }
  }

  const protectedStairMask = new Uint8Array(total);
  if (!reset) {
    for (let i = 0; i < total; i += 1) {
      if (prevLevels[i] === nextLevels[i] && spec.stairSet.has(layerTileAt(beforeSnapshot, 1, i))) {
        protectedStairMask[i] = 1;
      }
    }
  }

  const changed = applyHillLevelsToDraft(beforeSnapshot, draft, tileset, spec, prevLevels, nextLevels, protectedStairMask, forceGround, clipRegion);

  // 설원(snowfield)·사막(desert-oasis) 절벽은 여름 초록 잔디(737) 위에 갑자기 솟지 않도록
  // 절벽 발치 2칸 둘레에 자연 오토타일 눈밭/모래 앞치마를 깐다(클립 영역·잠금·구조물 엄격 준수).
  if ((options?.cliffStyle === "snowfield" || options?.cliffStyle === "desert-oasis") && isBeodeulCitySheet(tileset)) {
    const apronGroupId = options.cliffStyle === "snowfield" ? "beodeul_ground_northern_snow" : "beodeul_ground_beach_sand";
    const apronGroup = (tileset.autotileGroups ?? []).find((g) => g.id === apronGroupId);
    const apronBody = apronGroup ? (apronGroup.variantMap?.["255"] ?? apronGroup.variantMap?.["15"] ?? apronGroup.memberTileIds[0]) : undefined;
    if (apronGroup && typeof apronBody === "number" && apronBody >= 0) {
      const apronPts: { x: number; y: number }[] = [];
      const apronSet = new Set<number>();
      for (let y = 0; y < h; y += 1) {
        for (let x = 0; x < w; x += 1) {
          const i = y * w + x;
          if (nextLevels[i]! !== 0 || cellClipProtected(draft, i, clipRegion)) continue;
          if (layerTileAt(draft, 1, i) !== 737) continue;
          let nearHill = false;
          for (let dy = -2; dy <= 2 && !nearHill; dy += 1) {
            for (let dx = -2; dx <= 2; dx += 1) {
              if (Math.abs(dx) + Math.abs(dy) > 3) continue;
              const nx = x + dx, ny = y + dy;
              if (nx >= 0 && ny >= 0 && nx < w && ny < h && nextLevels[ny * w + nx]! > 0) {
                nearHill = true;
                break;
              }
            }
          }
          if (nearHill) {
            setLayerTileAt(draft, 1, i, apronBody);
            changed.add(i);
            apronSet.add(i);
            apronPts.push({ x, y });
          }
        }
      }
      if (apronPts.length) {
        shapeAutotileGroupAround(draft, apronGroup, apronPts, (cx, cy) => {
          const idx = cy * w + cx;
          return !cellClipProtected(draft, idx, clipRegion) && apronSet.has(idx);
        });
      }
    }
  }

  // 구 렌더링 들어올림(map.relief) 잔재 정리:
  // - reset: 잠기지 않은 모든 칸의 구 relief 를 제거한다(잠긴 구 relief 칸·클립 영역 밖은 보존).
  // - 부분 편집(!reset): 실제로 타일·단이 바뀐 칸, 명시적 낮춤(forceGround), 그리고 호출자가 지정한 변환 영역(clearLegacyCells)만 제거한다.
  if (draft.relief) {
    if (reset) {
      const unlocked: number[] = [];
      for (let i = 0; i < total; i += 1) {
        if (!cellClipProtected(draft, i, clipRegion)) unlocked.push(i);
      }
      clearLegacyReliefCells(draft, unlocked);
    } else {
      const clearSet = new Set<number>(changed);
      for (let i = 0; i < total; i += 1) {
        if (cellClipProtected(draft, i, clipRegion)) continue;
        if (nextLevels[i] !== prevLevels[i] || forceGround.has(i)) clearSet.add(i);
      }
      if (options?.clearLegacyCells) {
        for (const i of options.clearLegacyCells) {
          if (i >= 0 && i < total && !cellClipProtected(draft, i, clipRegion)) clearSet.add(i);
        }
      }
      clearLegacyReliefCells(draft, clearSet);
    }
  }

  let stairCells = 0;
  for (let i = 0; i < total; i += 1) {
    if (spec.stairSet.has(layerTileAt(draft, 1, i))) stairCells += 1;
  }
  return {
    ok: true,
    changed: changed.size,
    levels: nextLevels,
    maxTier,
    stairCells,
    reason: maxTier > 0 ? `1:1 평지 격자 언덕 최대 ${maxTier}단 · 변경 ${changed.size}칸` : `평지화 완료 · 변경 ${changed.size}칸`,
  };
}

/** AI 도구·헤드리스용 순수 초안(draft) 평지 물/호수 적용기 (map.relief 생성 없음). */
export function applyFlatWaterToDraft(
  draft: GameMap,
  tileset: TilesetDef,
  cells: readonly number[],
  options?: { soften?: boolean; contextMode?: "outdoor" | "dungeon"; maxDepth?: number; shallowWidth?: number; clipRegion?: FlatClipRegion },
): { ok: boolean; changed: number; reason: string } {
  const mode = options?.contextMode ?? detectFlatTerrainMode(draft, tileset);
  const clipRegion = options?.clipRegion;
  const lakeshore = autotileGroupsForTileset(tileset).find((g) => g.id === "beodeul_lakeshore_grass");
  const waterTile = lakeshore ? lakeshore.variantMap["255"] : terrainMaterialTile(tileset, "water");
  if (waterTile === undefined || waterTile < 0) {
    return { ok: false, changed: 0, reason: "이 칩셋에는 물 재질이 없습니다" };
  }

  const points = (options?.soften ? softenShore(draft, cells) : [...cells]).filter(
    (i) => i >= 0 && i < draft.width * draft.height && !cellClipProtected(draft, i, clipRegion),
  );
  if (!points.length) {
    return { ok: false, changed: 0, reason: "잠금을 피해 물 영역을 지정하세요" };
  }

  const beforeSnapshot: GameMap = {
    ...draft,
    lowerTiles: draft.lowerTiles.slice(),
    upperTiles: draft.upperTiles.slice(),
    ...cloneExtraLayers(draft),
  };
  const rawSpec = activeFlatCliffSpec(beforeSnapshot, tileset, mode);
  const spec = rawSpec?.hasDedicatedCliffSpec ? rawSpec : null;
  const prevLevels = spec ? inferFlatHillLevels(beforeSnapshot, spec) : null;
  let nextLevels: Uint8Array | null = null;
  const protectedStairMask = new Uint8Array(draft.width * draft.height);
  const pointSet = new Set(points);

  if (spec && prevLevels) {
    const masks: Uint8Array[] = [new Uint8Array(prevLevels.length)];
    for (let k = 1; k <= MAX_FLAT_HILL_TIER; k += 1) {
      const m = new Uint8Array(prevLevels.length);
      for (let i = 0; i < prevLevels.length; i += 1) m[i] = prevLevels[i]! >= k ? 1 : 0;
      for (const p of points) m[p] = 0;
      masks.push(m);
    }
    normalizeMultiTierMasks(masks, draft.width, draft.height, draft, false);
    nextLevels = new Uint8Array(prevLevels.length);
    for (let k = 1; k <= MAX_FLAT_HILL_TIER; k += 1) {
      const m = masks[k]!;
      for (let i = 0; i < nextLevels.length; i += 1) if (m[i]) nextLevels[i] = k;
    }
    if (clipRegion) {
      for (let i = 0; i < nextLevels.length; i += 1) {
        if (!inClipRegion(i % draft.width, Math.floor(i / draft.width), clipRegion)) nextLevels[i] = prevLevels[i]!;
      }
    }
    for (let i = 0; i < prevLevels.length; i += 1) {
      if (!pointSet.has(i) && spec.stairSet.has(layerTileAt(beforeSnapshot, 1, i))) {
        protectedStairMask[i] = 1;
      }
    }
  }

  const depthBefore = draft.terrainDesign?.waterDepth;
  const wet = new Set<number>(points);
  for (let i = 0; i < draft.width * draft.height; i += 1) {
    if ((depthBefore?.[i] ?? 0) > 0) wet.add(i);
  }
  const maxDepth = Math.max(1, Math.min(14, options?.maxDepth ?? 3));
  const shallowWidth = Math.max(0, options?.shallowWidth ?? 1);
  const dist = new Int32Array(draft.width * draft.height).fill(-1);
  const queue: number[] = [];
  for (const i of wet) {
    const x = i % draft.width;
    const y = Math.floor(i / draft.width);
    const shore = [[1, 0], [-1, 0], [0, 1], [0, -1]].some(([dx, dy]) => {
      const nx = x + dx!;
      const ny = y + dy!;
      return nx < 0 || ny < 0 || nx >= draft.width || ny >= draft.height || !wet.has(ny * draft.width + nx);
    });
    if (shore) {
      dist[i] = 0;
      queue.push(i);
    }
  }
  for (let n = 0; n < queue.length; n += 1) {
    const i = queue[n]!;
    const x = i % draft.width;
    const y = Math.floor(i / draft.width);
    for (const [dx, dy] of [[1, 0], [-1, 0], [0, 1], [0, -1]] as const) {
      const nx = x + dx;
      const ny = y + dy;
      const j = ny * draft.width + nx;
      if (nx < 0 || ny < 0 || nx >= draft.width || ny >= draft.height || !wet.has(j) || dist[j] !== -1) continue;
      dist[j] = dist[i]! + 1;
      queue.push(j);
    }
  }
  // 기존 호수·연못의 깊이는 보존하고, 이번에 새로 칠하는 칸(pointSet)에만 새 깊이 설정을 적용한다(인접 수역은 호숫가 거리 문맥으로만 사용).
  const nextDepth = new Array<number>(draft.width * draft.height).fill(0);
  for (let i = 0; i < draft.width * draft.height; i += 1) {
    if (pointSet.has(i) && !terrainLocked(draft.terrainDesign, i)) {
      const d = Math.max(0, dist[i]!);
      nextDepth[i] = Math.min(maxDepth, d < shallowWidth ? 1 : d - shallowWidth + 2);
    } else {
      nextDepth[i] = depthBefore?.[i] ?? 0;
    }
  }

  const groups = autotileGroupsForTileset(tileset).filter((g) => (g.layer ?? "lower") === "lower");
  const waterGroup = lakeshore ?? groups.find((g) => g.memberTileIds.includes(waterTile));

  if (spec && prevLevels && nextLevels) {
    applyHillLevelsToDraft(beforeSnapshot, draft, tileset, spec, prevLevels, nextLevels, protectedStairMask, new Set(), clipRegion);
  }
  const prevTiles = points.map((i) => layerTileAt(draft, 1, i));
  const xy = points.map((i) => ({ x: i % draft.width, y: Math.floor(i / draft.width) }));
  for (const i of points) {
    clearTileStack(draft, "lower", i);
    setLayerTileAt(draft, 1, i, waterTile);
    setLayerTileAt(draft, 2, i, -1);
  }
  draft.terrainDesign = { ...draft.terrainDesign, waterDepth: nextDepth };
  const norm = normalizeTerrainDesign(draft.terrainDesign, draft.width * draft.height);
  if (norm) draft.terrainDesign = norm;
  else delete draft.terrainDesign;

  const canWrite = (x: number, y: number): boolean => !cellClipProtected(draft, y * draft.width + x, clipRegion);
  for (const group of groups) {
    if (group !== waterGroup && prevTiles.some((v) => autotileEditTriggersGroup(group, v, waterTile))) {
      shapeAutotileGroupAround(draft, group, xy, canWrite);
    }
  }
  if (waterGroup) shapeAutotileGroupAround(draft, waterGroup, xy, canWrite);
  clearLegacyReliefCells(draft, points);
  compactMapLayers(draft);

  return { ok: true, changed: points.length, reason: `호수 ${points.length}칸 · 얕은 물 ${shallowWidth}칸 (1:1 평지 격자)` };
}

/** AI 도구·헤드리스용 순수 초안(draft) 1:1 길 + 돌계단 + 나무다리 시공기 (map.relief 생성 없음). */
export function applyFlatRoadToDraft(
  draft: GameMap,
  tileset: TilesetDef,
  rawPoints: readonly TerrainPoint[],
  width: number,
  symmetry: import("./editorState").EditorState["terrainSymmetry"] = "none",
  contextMode?: "outdoor" | "dungeon",
  clipRegion?: FlatClipRegion,
): { ok: boolean; stairs: number; bridges: number; cells: number; touched: number[]; reason: string } {
  if (rawPoints.length < 2) {
    return { ok: false, stairs: 0, bridges: 0, cells: 0, touched: [], reason: "도로 점은 두 개 이상 필요합니다" };
  }
  const mode = contextMode ?? detectFlatTerrainMode(draft, tileset);
  const spec = activeFlatCliffSpec(draft, tileset, mode);
  const cliffSpec = spec?.hasDedicatedCliffSpec ? spec : null;
  const roadTile = terrainRoadTile(tileset) ?? terrainMaterialTile(tileset, "dirt") ?? spec?.rimStepTile ?? 0;
  const waterSet = buildWaterTileSet(tileset);

  const footprintIndices = new Set<number>();
  const centerlineIndices = new Set<number>();
  for (const variant of symmetryVariants(symmetry, draft.width, draft.height)) {
    const transformed = rawPoints.map((p) => transformPoint(p, draft.width, draft.height, variant));
    const line = lineCells(transformed);
    for (const lp of line) {
      if (lp.x >= 0 && lp.y >= 0 && lp.x < draft.width && lp.y < draft.height) {
        centerlineIndices.add(lp.y * draft.width + lp.x);
      }
    }
    for (const pt of roadFootprint(draft, line, width)) {
      const idx = pt.y * draft.width + pt.x;
      if (!cellClipProtected(draft, idx, clipRegion)) footprintIndices.add(idx);
    }
  }
  if (!footprintIndices.size) {
    return { ok: false, stairs: 0, bridges: 0, cells: 0, touched: [], reason: "잠금을 피해 빈 영역에 길을 놓으세요" };
  }

  const eventCells = new Set<number>();
  for (const e of draft.events) {
    if (e.x >= 0 && e.y >= 0 && e.x < draft.width && e.y < draft.height) {
      eventCells.add(e.y * draft.width + e.x);
    }
  }
  const structureCells = new Set<number>();
  for (const p of draft.structurePlacements ?? []) {
    for (let sy = p.y; sy < p.y + p.h; sy += 1) {
      for (let sx = p.x; sx < p.x + p.w; sx += 1) {
        if (sx >= 0 && sy >= 0 && sx < draft.width && sy < draft.height) {
          structureCells.add(sy * draft.width + sx);
        }
      }
    }
  }
  const cellRoadEditable = (idx: number): boolean => {
    if (cellClipProtected(draft, idx, clipRegion)) return false;
    if (layerTileAt(draft, 3, idx) >= 0 || layerTileAt(draft, 4, idx) >= 0) return false;
    if (eventCells.has(idx) || structureCells.has(idx)) return false;
    return true;
  };

  const stairColumnsByBotY = new Map<number, Map<number, boolean>>();
  const stairCellSet = new Set<number>();
  const half = Math.floor((width - 1) / 2);

  if (cliffSpec) {
    for (const idx of centerlineIndices) {
      const cx = idx % draft.width;
      const cy = Math.floor(idx / draft.width);
      const t = layerTileAt(draft, 1, idx);
      let botY = -1;
      const upIdx = cy > 0 ? (cy - 1) * draft.width + cx : -1;
      const upTile = upIdx >= 0 ? layerTileAt(draft, 1, upIdx) : -1;
      const downTile = cy + 1 < draft.height ? layerTileAt(draft, 1, (cy + 1) * draft.width + cx) : -1;
      if (cliffSpec.southLowerSet.has(t)) {
        botY = cy;
      } else if (cliffSpec.southUpperSet.has(t) && cy + 1 < draft.height) {
        botY = cy + 1;
      } else if (cliffSpec.stairSet.has(t)) {
        const upIsPair = upIdx >= 0 && (cliffSpec.southUpperSet.has(upTile) || cliffSpec.stairSet.has(upTile));
        const downIsPair = downTile >= 0 && (cliffSpec.southLowerSet.has(downTile) || cliffSpec.stairSet.has(downTile));
        botY = upIsPair ? cy : (downIsPair ? cy + 1 : cy);
      }
      if (botY < 0) continue;
      let colMap = stairColumnsByBotY.get(botY);
      if (!colMap) { colMap = new Map<number, boolean>(); stairColumnsByBotY.set(botY, colMap); }
      for (let side = -half; side < width - half; side += 1) {
        const x = cx + side;
        if (x < 0 || x >= draft.width) continue;
        const botIdx = botY * draft.width + x;
        if (!cellRoadEditable(botIdx)) continue;
        const botTile = layerTileAt(draft, 1, botIdx);
        if (!cliffSpec.southLowerSet.has(botTile) && !cliffSpec.stairSet.has(botTile)) continue;
        const topY = botY - 1;
        const topIdx = topY >= 0 ? topY * draft.width + x : -1;
        const topTile = topIdx >= 0 ? layerTileAt(draft, 1, topIdx) : -1;
        const hasUpper = topIdx >= 0 && (cliffSpec.southUpperSet.has(topTile) || cliffSpec.stairSet.has(topTile));
        if (hasUpper && !cellRoadEditable(topIdx)) continue;
        colMap.set(x, hasUpper);
      }
    }
  }

  const nextL1 = new Int32Array(draft.width * draft.height);
  const nextL2 = new Int32Array(draft.width * draft.height);
  for (let i = 0; i < draft.width * draft.height; i += 1) {
    nextL1[i] = layerTileAt(draft, 1, i);
    nextL2[i] = layerTileAt(draft, 2, i);
  }

  let stairSpans = 0;
  if (cliffSpec) {
    for (const [botY, colMap] of stairColumnsByBotY) {
      const sorted = [...colMap.keys()].sort((a, b) => a - b);
      let k = 0;
      while (k < sorted.length) {
        const x0 = sorted[k]!;
        const spanHasUpper = colMap.get(x0) === true;
        let x1 = x0;
        while (k + 1 < sorted.length && sorted[k + 1] === x1 + 1 && (colMap.get(sorted[k + 1]!) === true) === spanHasUpper) {
          k += 1;
          x1 = sorted[k]!;
        }
        if (spanHasUpper && botY > 0) {
          const topY = botY - 1;
          stampSouthStairSpan(nextL1, nextL2, draft.width, x0, x1, topY, botY, cliffSpec);
          for (let x = x0; x <= x1; x += 1) {
            stairCellSet.add(topY * draft.width + x);
            stairCellSet.add(botY * draft.width + x);
          }
        } else {
          for (let x = x0; x <= x1; x += 1) {
            const bi = botY * draft.width + x;
            nextL1[bi] = cliffSpec.stairBottom.single;
            nextL2[bi] = -1;
            stairCellSet.add(bi);
          }
        }
        stairSpans += 1;
        k += 1;
      }
    }
  }

  const bridgeCells = new Set<number>();
  const roadCells: number[] = [];
  let unbridgedWetCells = 0;

  let bridgeDeck: readonly number[] | null = spec ? spec.bridgeDeck : null;
  if (!bridgeDeck) {
    for (let i = 0; i < (tileset.tileMeta?.length ?? 0); i += 1) {
      const m = tileset.tileMeta?.[i];
      if (!m || m.defaultLayer === "upper") continue;
      const text = `${m.role ?? ""} ${m.label ?? ""} ${(m.tags ?? []).join(" ")}`;
      if (isOpenPass(tileset, i) && /bridge|다리|잔교|널판|plank/i.test(text)) {
        bridgeDeck = [i];
        break;
      }
    }
  }

  for (const idx of footprintIndices) {
    if (stairCellSet.has(idx)) continue;
    if (!cellRoadEditable(idx)) continue;

    const cur1 = layerTileAt(draft, 1, idx);
    const cur2 = layerTileAt(draft, 2, idx);
    const isWet = (draft.terrainDesign?.waterDepth?.[idx] ?? 0) > 0 || waterSet.has(cur1);

    if (isWet) {
      if (!bridgeDeck) {
        unbridgedWetCells += 1;
        continue;
      }
      const deck = bridgeDeck[Math.abs(idx) % bridgeDeck.length]!;
      nextL1[idx] = deck;
      nextL2[idx] = -1;
      bridgeCells.add(idx);
      continue;
    }

    if (cliffSpec && (cliffSpec.southUpperSet.has(cur1) || cliffSpec.southLowerSet.has(cur1) || cliffSpec.stairSet.has(cur1))) {
      continue;
    }

    if (cliffSpec && (cliffSpec.rimSet.has(cur1) || (cliffSpec.solidOverlayTile >= 0 && cur2 === cliffSpec.solidOverlayTile))) {
      if (!centerlineIndices.has(idx)) continue;
      nextL1[idx] = roadTile;
      nextL2[idx] = -1;
      roadCells.push(idx);
      stairSpans += 1;
      continue;
    }

    nextL1[idx] = roadTile;
    nextL2[idx] = -1;
    roadCells.push(idx);
  }

  if (unbridgedWetCells > 0) {
    return { ok: false, stairs: 0, bridges: 0, cells: 0, touched: [], reason: `이 칩셋에는 물을 건너는 다리 타일이 없어 수역 ${unbridgedWetCells}칸을 지나는 길을 시공할 수 없습니다` };
  }

  const allTouched = new Set<number>([...stairCellSet, ...bridgeCells, ...roadCells]);
  if (!allTouched.size) {
    return { ok: false, stairs: 0, bridges: 0, cells: 0, touched: [], reason: "물체·잠금을 피해 길 경로를 지정하세요" };
  }

  const prevRoadEdits: { index: number; prev: number; next: number }[] = [];
  for (const idx of allTouched) {
    const prev1 = layerTileAt(draft, 1, idx);
    clearTileStack(draft, "lower", idx);
    setLayerTileAt(draft, 1, idx, nextL1[idx]!);
    setLayerTileAt(draft, 2, idx, nextL2[idx]!);
    if (!stairCellSet.has(idx) && !bridgeCells.has(idx)) {
      prevRoadEdits.push({ index: idx, prev: prev1, next: nextL1[idx]! });
    }
  }

  if (bridgeCells.size > 0 && draft.terrainDesign?.waterDepth) {
    const depth = draft.terrainDesign.waterDepth.slice();
    for (const bi of bridgeCells) depth[bi] = 0;
    draft.terrainDesign = { ...draft.terrainDesign, waterDepth: depth };
    const norm = normalizeTerrainDesign(draft.terrainDesign, draft.width * draft.height);
    if (norm) draft.terrainDesign = norm;
    else delete draft.terrainDesign;
  }

  if (prevRoadEdits.length > 0) {
    const canWrite = (x: number, y: number): boolean => !cellClipProtected(draft, y * draft.width + x, clipRegion);
    const roadPts = prevRoadEdits.map((e) => ({ x: e.index % draft.width, y: Math.floor(e.index / draft.width) }));
    for (const group of autotileGroupsForTileset(tileset)) {
      if ((group.layer ?? "lower") !== "lower") continue;
      if (waterSet.has(group.memberTileIds[0] ?? -1)) continue;
      if (prevRoadEdits.some((e) => autotileEditTriggersGroup(group, e.prev, e.next))) {
        shapeAutotileGroupAround(draft, group, roadPts, canWrite);
      }
    }
  }

  clearLegacyReliefCells(draft, allTouched);
  compactMapLayers(draft);

  const summary = [
    `길 ${roadCells.length + bridgeCells.size}칸`,
    stairSpans ? `돌계단 ${stairSpans}곳` : "",
    bridgeCells.size ? `나무다리 ${bridgeCells.size}칸` : "",
  ].filter(Boolean).join(" · ");

  return {
    ok: true,
    stairs: stairSpans,
    bridges: bridgeCells.size,
    cells: allTouched.size,
    touched: [...allTouched],
    reason: `${summary} (1:1 평지 격자)`,
  };
}

export interface FlatStairPlan {
  readonly ok: boolean;
  readonly reason: string;
  readonly cells: readonly TerrainPoint[];
  readonly apply?: (draft: GameMap) => void;
}

/**
 * 1:1 평지 격자 언덕의 남쪽 절벽(우선) 또는 북·동·서 테두리에 돌계단/오름길을 놓는다 (map.relief 생성 없음).
 */
export function planFlatStairOnDraft(
  map: GameMap,
  tileset: TilesetDef,
  at: TerrainPoint,
  width = 2,
  contextMode?: "outdoor" | "dungeon",
  clipRegion?: FlatClipRegion,
): FlatStairPlan {
  const mode = contextMode ?? detectFlatTerrainMode(map, tileset);
  const spec = activeFlatCliffSpec(map, tileset, mode);
  if (!spec || !spec.hasDedicatedCliffSpec) return { ok: false, reason: "이 칩셋에는 1:1 절벽 돌계단 규격이 없습니다", cells: [] };
  const w = map.width;
  const h = map.height;
  const levels = inferFlatHillLevels(map, spec);
  const clampedW = Math.max(1, Math.min(6, Math.round(width)));
  const cellFree = (x: number, y: number): boolean => {
    if (x < 0 || y < 0 || x >= w || y >= h) return false;
    const i = y * w + x;
    if (terrainLocked(map.terrainDesign, i)) return false;
    if (layerTileAt(map, 3, i) >= 0 || layerTileAt(map, 4, i) >= 0) return false;
    if (map.events.some((e) => e.x === x && e.y === y)) return false;
    return true;
  };
  const landingPassable = (x: number, y: number): boolean => {
    if (!cellFree(x, y)) return false;
    const i = y * w + x;
    if ((map.terrainDesign?.waterDepth?.[i] ?? 0) > 0) return false;
    const pass = cellPassability(tileset, map, i);
    return pass.up && pass.down && pass.left && pass.right;
  };

  // 1. 남쪽 절벽(2줄 southUpper + southLower 또는 1줄 southSingle) 탐색
  const southCandidates: { x: number; yTop: number; yBot: number; tier: number; dist2: number }[] = [];
  for (let dy = -3; dy <= 3; dy += 1) {
    for (let dx = -3; dx <= 3; dx += 1) {
      const x = at.x + dx;
      const y = at.y + dy;
      if (x < 0 || y < 0 || x >= w || y >= h) continue;
      const i = y * w + x;
      const l1 = layerTileAt(map, 1, i);
      const tier = levels[i]!;
      if (tier < 1) continue;
      if (spec.southLowerSet.has(l1) || spec.stairSet.has(l1)) {
        const upL1 = y > 0 ? layerTileAt(map, 1, (y - 1) * w + x) : -1;
        const hasUpper = y > 0 && levels[(y - 1) * w + x] === tier && (spec.southUpperSet.has(upL1) || spec.stairSet.has(upL1));
        const yTop = hasUpper ? y - 1 : y;
        const yBot = y;
        if (yTop > 0 && yBot + 1 < h && levels[(yTop - 1) * w + x] === tier && levels[(yBot + 1) * w + x]! < tier) {
          southCandidates.push({ x, yTop, yBot, tier, dist2: dx * dx + dy * dy });
        }
      } else if (spec.southUpperSet.has(l1) && y + 1 < h) {
        const botL1 = layerTileAt(map, 1, (y + 1) * w + x);
        if (levels[(y + 1) * w + x] === tier && (spec.southLowerSet.has(botL1) || spec.stairSet.has(botL1))) {
          const yTop = y;
          const yBot = y + 1;
          if (yTop > 0 && yBot + 1 < h && levels[(yTop - 1) * w + x] === tier && levels[(yBot + 1) * w + x]! < tier) {
            southCandidates.push({ x, yTop, yBot, tier, dist2: dx * dx + dy * dy });
          }
        }
      }
    }
  }
  southCandidates.sort((a, b) => a.dist2 - b.dist2);

  for (const cand of southCandidates) {
    const validCol = (col: number): boolean => {
      if (col < 0 || col >= w) return false;
      if (!inClipRegion(col, cand.yTop, clipRegion) || !inClipRegion(col, cand.yBot, clipRegion)) return false;
      const topIdx = cand.yTop * w + col;
      const botIdx = cand.yBot * w + col;
      if (levels[topIdx] !== cand.tier || levels[botIdx] !== cand.tier) return false;
      if (!cellFree(col, cand.yTop) || !cellFree(col, cand.yBot)) return false;
      const topL1 = layerTileAt(map, 1, topIdx);
      const botL1 = layerTileAt(map, 1, botIdx);
      const wallOk = cand.yTop < cand.yBot
        ? (spec.southUpperSet.has(topL1) || spec.stairSet.has(topL1)) && (spec.southLowerSet.has(botL1) || spec.stairSet.has(botL1))
        : (spec.southLowerSet.has(botL1) || spec.stairSet.has(botL1));
      if (!wallOk) return false;
      return levels[(cand.yTop - 1) * w + col] === cand.tier && landingPassable(col, cand.yTop - 1)
        && levels[(cand.yBot + 1) * w + col]! < cand.tier && landingPassable(col, cand.yBot + 1);
    };
    if (!validCol(cand.x)) continue;
    let x0 = cand.x;
    let x1 = cand.x;
    while (x1 - x0 + 1 < clampedW) {
      const canRight = validCol(x1 + 1);
      const canLeft = validCol(x0 - 1);
      if (!canRight && !canLeft) break;
      if (canRight && (!canLeft || (x1 - cand.x) <= (cand.x - x0))) x1 += 1;
      else if (canLeft) x0 -= 1;
    }
    const cells: TerrainPoint[] = [];
    for (let x = x0; x <= x1; x += 1) {
      cells.push({ x, y: cand.yTop });
      if (cand.yBot !== cand.yTop) cells.push({ x, y: cand.yBot });
    }
    const spanW = x1 - x0 + 1;
    return {
      ok: true,
      reason: `남쪽 절벽 돌계단 · 폭 ${spanW}칸 (1:1 평지 격자)`,
      cells,
      apply: (draft) => {
        const nextL1 = new Int32Array(w * h);
        const nextL2 = new Int32Array(w * h);
        for (let i = 0; i < w * h; i += 1) {
          nextL1[i] = layerTileAt(draft, 1, i);
          nextL2[i] = layerTileAt(draft, 2, i);
        }
        if (cand.yTop < cand.yBot) {
          stampSouthStairSpan(nextL1, nextL2, w, x0, x1, cand.yTop, cand.yBot, spec);
        } else {
          for (let x = x0; x <= x1; x += 1) {
            const bi = cand.yBot * w + x;
            nextL1[bi] = spec.stairBottom.single;
            nextL2[bi] = -1;
          }
        }
        const indices: number[] = [];
        for (const p of cells) {
          const i = p.y * w + p.x;
          clearTileStack(draft, "lower", i);
          setLayerTileAt(draft, 1, i, nextL1[i]!);
          setLayerTileAt(draft, 2, i, nextL2[i]!);
          indices.push(i);
        }
        clearLegacyReliefCells(draft, indices);
        compactMapLayers(draft);
      },
    };
  }

  // 2. 북·동·서 테두리 오름길(통행 개방) 폴백
  const rimCandidates: { x: number; y: number; axis: "h" | "v"; tier: number; dist2: number }[] = [];
  for (let dy = -3; dy <= 3; dy += 1) {
    for (let dx = -3; dx <= 3; dx += 1) {
      const x = at.x + dx;
      const y = at.y + dy;
      if (x <= 0 || y <= 0 || x >= w - 1 || y >= h - 1) continue;
      const i = y * w + x;
      const tier = levels[i]!;
      if (tier < 1 || !cellFree(x, y) || !inClipRegion(x, y, clipRegion)) continue;
      const l1 = layerTileAt(map, 1, i);
      const l2 = layerTileAt(map, 2, i);
      if (!spec.rimSet.has(l1) && !(spec.solidOverlayTile >= 0 && l2 === spec.solidOverlayTile)) continue;
      const ns = (levels[(y - 1) * w + x]! < tier && levels[(y + 1) * w + x] === tier && landingPassable(x, y - 1) && landingPassable(x, y + 1));
      const ew = (levels[y * w + (x - 1)]! < tier && levels[y * w + (x + 1)] === tier && landingPassable(x - 1, y) && landingPassable(x + 1, y))
        || (levels[y * w + (x + 1)]! < tier && levels[y * w + (x - 1)] === tier && landingPassable(x + 1, y) && landingPassable(x - 1, y));
      if (ns) rimCandidates.push({ x, y, axis: "h", tier, dist2: dx * dx + dy * dy });
      else if (ew) rimCandidates.push({ x, y, axis: "v", tier, dist2: dx * dx + dy * dy });
    }
  }
  rimCandidates.sort((a, b) => a.dist2 - b.dist2);

  if (rimCandidates.length > 0) {
    const c = rimCandidates[0]!;
    const roadTile = terrainRoadTile(tileset) ?? spec.rimStepTile;
    const cells: TerrainPoint[] = [{ x: c.x, y: c.y }];
    return {
      ok: true,
      reason: `언덕 가장자리 오름길 개방 (${c.x},${c.y}) (1:1 평지 격자)`,
      cells,
      apply: (draft) => {
        const i = c.y * w + c.x;
        clearTileStack(draft, "lower", i);
        setLayerTileAt(draft, 1, i, roadTile);
        setLayerTileAt(draft, 2, i, -1);
        clearLegacyReliefCells(draft, [i]);
        compactMapLayers(draft);
      },
    };
  }

  return { ok: false, reason: "가까운 1:1 절벽 가장자리에 돌계단을 놓을 수 없습니다. 남쪽 절벽 중앙이나 막히지 않은 가장자리 좌표를 지정하세요", cells: [] };
}

export { cloneExtraLayers };
