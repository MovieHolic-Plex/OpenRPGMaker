import catalog from "@/assets/beodeulFantasyCatalog.json" with { type: "json" };
import sheet from "@/assets/beodeulFantasySheet.json" with { type: "json" };
import { translateTiles } from "../objectStamp";
import type { PassFlag, StructureKitDef, TileAiMetadata, TilesetDef } from "../types";

type AnimationStrip = NonNullable<TilesetDef["animationStrips"]>[number];

/**
 * 버들항 · 판타지 대서사 세계관 기물 66종(`beodeul_fantasy`, 2026-12-01) —
 * 6대 판타지 서브장르(천년 마법사 여정 · 괴물 사냥꾼 교단 · 변경 마녀와 용병 · 생태 미궁 조리 · 깃펜 마법공방 · 수직 대공동과 단죄 성채)의
 * 멀티프레임 야외·던전 기물(`bd-v7-kit-*`, 총 2,733칸 / 23행 × 128열 시트)을 담는다.
 *
 * `beodeul-city-chipset.png` 본체가 WebGL 상한 `2048 × 8192`px(`65,536`칸)에 정확히 도달하므로,
 * 이 66종 멀티프레임 기물은 동반 번들 시트 `assets/beodeul-fantasy/chipset.png`(`128`열 정렬)에 굽고
 * `ensureBeodeulFantasy(ts)`로 `beodeul_city`에 행 정렬 이식(`tileGrafts` + `animationStrips` + `structureKits`)한다.
 * 그림은 Carbon(`gemini-4-carbon`, `fable-city.json` 잠금 팔레트 `pv=0, av=0, #000000=0`) 저작이며,
 * 3/4 관문 미통과 — 오너 면제(`owner-ogv2-beodeul-v7-fantasy-2026-12-01`)로 번들에 구웠다.
 */
export const BEODEUL_FANTASY_TEXTURE = "tex_beodeul_fantasy";
export const BEODEUL_FANTASY_ID = "beodeul_fantasy";
export const BEODEUL_V7_KIT_PREFIX = "bd-v7-kit-";

type FantasyKitEntry = (typeof catalog.kits)[number];

function buildKitDef(entry: FantasyKitEntry, map?: ReadonlyMap<number, number>): StructureKitDef {
  const tr = (n: number): number => (n < 0 ? -1 : map ? (map.get(n) ?? -1) : n);
  const rows = entry.rows.map((r) => ({
    tiles: r.tiles.map(tr),
    upperTiles: (r.upperTiles ?? []).map(tr),
  }));
  const hasLower = rows.some((r) => r.tiles.some((n) => n >= 0));
  const hasUpper = rows.some((r) => (r.upperTiles ?? []).some((n) => n >= 0));
  const layerHome = hasLower && hasUpper ? "perCell" : hasLower ? "lower" : "upper";
  const bridge = entry.bridge;
  const placementRules =
    bridge === "ew"
      ? "동서(가로)로 물·심연 수로를 건너게 놓는다. 양 끝이 뭍과 이어져야 한다."
      : bridge === "ns"
        ? "남북(세로)로 물·심연 수로를 건너게 놓는다. 위아래 끝이 뭍과 이어져야 한다."
        : "지상·미궁 바닥 위에 놓으며 길 한가운데·출입문 앞을 막지 않는다.";
  return {
    id: entry.id,
    name: entry.name,
    kind: "section",
    width: entry.width,
    height: entry.height,
    tileSize: 16,
    learnedFrom: "pack-preset",
    rows,
    ai: {
      role: "prop",
      repeatability: "fixed",
      layerHome,
      tags: [...entry.tags],
      themes: [...((entry as { themes?: readonly string[] }).themes ?? ["fantasy", "field"])],
      description: entry.description,
      placementRules,
    },
  };
}

export function createBeodeulFantasyTileset(): TilesetDef {
  return {
    id: BEODEUL_FANTASY_ID,
    name: "버들항 · 판타지 대서사 세계관 기물 66종 (Carbon 도트)",
    image: { type: "bundled", id: BEODEUL_FANTASY_TEXTURE },
    kind: "custom",
    family: "oprn-atlas",
    tileSize: 16,
    tilesPerRow: sheet.tilesPerRow,
    count: sheet.count,
    passability: structuredClone(catalog.passability) as PassFlag[],
    priority: [...catalog.priority] as ("lower" | "upper")[],
    terrain: Array(sheet.count).fill(0),
    tileMeta: structuredClone(catalog.tileMeta) as TileAiMetadata[],
    animationStrips: structuredClone(catalog.animationStrips) as AnimationStrip[],
    structureKits: catalog.kits.map((k) => buildKitDef(k)),
    referenceSourceTilesetId: "beodeul_city",
  };
}

export function ensureBeodeulFantasyTileset(ts: TilesetDef): boolean {
  if (ts.id !== BEODEUL_FANTASY_ID || ts.image.id !== BEODEUL_FANTASY_TEXTURE) return false;
  const fresh = createBeodeulFantasyTileset();
  let changed = false;
  for (const key of ["count", "tilesPerRow", "priority", "passability", "terrain", "tileMeta", "animationStrips"] as const) {
    if (JSON.stringify(ts[key]) !== JSON.stringify(fresh[key])) {
      (ts as unknown as Record<string, unknown>)[key] = fresh[key];
      changed = true;
    }
  }
  if (JSON.stringify(ts.structureKits) !== JSON.stringify(fresh.structureKits)) {
    ts.structureKits = fresh.structureKits;
    changed = true;
  }
  return changed;
}

/**
 * `beodeul_city`에 66종 멀티프레임 판타지 기물(`bd-v7-kit-*`)과 애니메이션 스트립을 행 정렬로 이식한다.
 * 전체 시트(`0..count-1`, `128`열 배수)를 순서대로 이식하므로 멀티프레임 연속 칸과 행 경계가 100% 보존된다.
 */
export function ensureBeodeulFantasy(ts: TilesetDef): boolean {
  if (ts.id !== "beodeul_city" || ts.image.id !== "tex_beodeul_city") return false;
  const source = createBeodeulFantasyTileset();
  const usedSet = new Set<number>();
  for (const k of catalog.kits) {
    for (const r of k.rows) {
      for (const n of r.tiles) if (n >= 0) usedSet.add(n);
      for (const n of r.upperTiles ?? []) if (n >= 0) usedSet.add(n);
    }
  }
  for (const s of catalog.animationStrips) {
    for (let f = 0; f < s.frames; f += 1) usedSet.add(s.baseTile + f);
  }
  const usedIndices = [...usedSet].sort((a, b) => a - b);
  const graft = translateTiles(source, ts, usedIndices);
  let changed = graft.slotsAdded > 0;

  for (const [n, target] of graft.map) {
    if (target < 0) continue;
    if (ts.priority[target] !== source.priority[n]) {
      ts.priority[target] = source.priority[n]!;
      changed = true;
    }
    if (JSON.stringify(ts.passability[target]) !== JSON.stringify(source.passability[n])) {
      ts.passability[target] = structuredClone(source.passability[n]!);
      changed = true;
    }
    const srcMeta = source.tileMeta?.[n];
    if (srcMeta && JSON.stringify(ts.tileMeta?.[target]) !== JSON.stringify(srcMeta)) {
      (ts.tileMeta ??= [])[target] = structuredClone(srcMeta);
      changed = true;
    }
  }

  const graftedTargets = new Set<number>(graft.map.values());
  const desiredStrips: AnimationStrip[] = (source.animationStrips ?? [])
    .map((s) => ({
      baseTile: graft.map.get(s.baseTile) ?? -1,
      frames: s.frames,
      fps: s.fps,
    }))
    .filter((s) => s.baseTile >= 0);

  const curStrips = ts.animationStrips ?? [];
  const otherStrips = curStrips.filter((s) => !graftedTargets.has(s.baseTile));
  const nextStrips = [...otherStrips, ...desiredStrips].sort((a, b) => a.baseTile - b.baseTile);
  if (JSON.stringify(curStrips) !== JSON.stringify(nextStrips)) {
    ts.animationStrips = nextStrips;
    changed = true;
  }

  const kits = (ts.structureKits ??= []);
  for (const entry of catalog.kits) {
    const k = buildKitDef(entry, graft.map);
    const at = kits.findIndex((old) => old.id === k.id);
    if (at < 0) {
      kits.push(k);
      changed = true;
    } else if (JSON.stringify(kits[at]) !== JSON.stringify(k)) {
      kits[at] = k;
      changed = true;
    }
  }
  const keep = new Set(catalog.kits.map((entry) => entry.id));
  const filteredKits = kits.filter((k) => !k.id.startsWith(BEODEUL_V7_KIT_PREFIX) || keep.has(k.id));
  if (filteredKits.length !== kits.length) {
    ts.structureKits = filteredKits;
    changed = true;
  }
  return changed;
}
