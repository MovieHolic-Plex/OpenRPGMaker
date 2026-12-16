import { bundledJson } from '@/project/defaults/bundledJson';
const worldmapBrushes = () => bundledJson('worldmapAuthoringSheet').brushes;
import type { GameMap, TileGroupMetadata, TilesetDef } from './types';
import { resolveWorldmapTerrainV2Exact } from './worldmapTerrainV2';

type Material = { kind: string; background: string };
type Point = { x: number; y: number };
const LAND = new Set(['grass', 'sand', 'snow', 'dirt', 'swamp', 'tundra', 'ash', 'red', 'savanna', 'jungle', 'glacier', 'dune', 'farm', 'crop']);
const ALIASES: Record<string, string> = {
  '초원': 'grass', '잔디': 'grass', '사막': 'sand', '모래': 'sand', '설원': 'snow', '눈': 'snow',
  '강': 'river', '하천': 'river', '길': 'road', '도로': 'road', '흙길': 'road',
  '물': 'sea', '호수': 'sea', '연못': 'sea', '바다·호수': 'sea',
  '숲': 'forest', '활엽수 숲': 'forest', '침엽수 숲': 'conifer', '눈 숲': 'snowforest', '설원 숲': 'snowforest',
  '눈 덮인 숲': 'snowforest', '눈 덮인 침엽수 숲': 'snowforest', '설원 침엽수림': 'snowforest',
  '산': 'mountain', '산맥': 'mountain', '설산': 'snowmountain', '눈 산맥': 'snowmountain',
  // worldmap-terrain-v2 miniature overworld aliases (all 29 brushes)
  '심해': 'wm_v2_deep_ocean', '대양': 'wm_v2_deep_ocean', '에메랄드 평원': 'wm_v2_emerald_plains', '고원 숲': 'wm_v2_highland_forest',
  '알파인 산맥': 'wm_v2_alpine_peaks', '만년설 산맥': 'wm_v2_alpine_peaks',
  '벚꽃숲': 'wm_v2_sakura_grove', '동양 숲': 'wm_v2_sakura_grove', '카르스트 산맥': 'wm_v2_karst_peaks', '기암산맥': 'wm_v2_karst_peaks',
  '계단식 논': 'wm_v2_terraced_fields', '황금 모래언덕': 'wm_v2_golden_dunes', '산호초 바다': 'wm_v2_coral_atoll',
  '붉은 메사 산맥': 'wm_v2_red_canyon_peaks', '메가시티': 'wm_v2_megacity_sprawl', '고속도로망': 'wm_v2_highway_network',
  '황무지 분화구': 'wm_v2_wasteland_crater', '운해': 'wm_v2_cloud_sea', '구름바다': 'wm_v2_cloud_sea',
  '수정 산맥': 'wm_v2_crystal_peaks', '가시숲': 'wm_v2_blighted_mire', '저주받은 숲': 'wm_v2_blighted_mire',
  '청류강': 'wm_v2_azure_river', '대륙강': 'wm_v2_azure_river', 'v2강': 'wm_v2_azure_river',
  '용암바다': 'wm_v2_volcanic_lava', '마그마호수': 'wm_v2_volcanic_lava', 'v2용암': 'wm_v2_volcanic_lava',
  '독늪': 'wm_v2_toxic_bog', '부패늪': 'wm_v2_toxic_bog', 'v2독수': 'wm_v2_toxic_bog',
  '빙해': 'wm_v2_frozen_sea', '유빙바다': 'wm_v2_frozen_sea', '북극해': 'wm_v2_frozen_sea',
  '만년설원': 'wm_v2_frost_tundra', 'v2설원': 'wm_v2_frost_tundra', '툰드라평원': 'wm_v2_frost_tundra',
  '열대우림': 'wm_v2_jungle_canopy', '정글숲': 'wm_v2_jungle_canopy', '밀림': 'wm_v2_jungle_canopy',
  '화산산맥': 'wm_v2_volcano_peaks', '분화구산': 'wm_v2_volcano_peaks',
  '밀밭': 'wm_v2_golden_farmland', '농경지': 'wm_v2_golden_farmland', '황금들판': 'wm_v2_golden_farmland',
  '대륙흙길': 'wm_v2_dirt_trail', '마차길': 'wm_v2_dirt_trail', 'v2흙길': 'wm_v2_dirt_trail',
  '왕도': 'wm_v2_royal_cobble_road', '석판대도': 'wm_v2_royal_cobble_road', '제국도로': 'wm_v2_royal_cobble_road',
  '철도': 'wm_v2_steam_railway', '증기철도': 'wm_v2_steam_railway', '기찻길': 'wm_v2_steam_railway',
  '타이가': 'wm_v2_pine_taiga', '침엽수림': 'wm_v2_pine_taiga', 'v2눈숲': 'wm_v2_pine_taiga',
  '붉은황야': 'wm_v2_badlands_mesa', '사바나대지': 'wm_v2_badlands_mesa', '황토평원': 'wm_v2_badlands_mesa',
};
export function worldmapBrushMaterial(t: TilesetDef | undefined, tile: number): Material | undefined {
  const tags = t?.tileMeta?.[tile]?.tags;
  return tags?.[0] === 'worldmap-brush' ? { kind: tags[1]!, background: tags[2]! } : undefined;
}
/** Generic material names choose a brush; explicit background names retain their contract. */
export function worldmapMaterialGroup(t: TilesetDef, query: unknown): TileGroupMetadata | undefined {
  if (typeof query !== 'string' || !t.autotileGroups?.some(g => g.id === 'worldmap-brush-grass-sea')) return;
  const brushes = worldmapBrushes();
  const raw = query.trim();
  const kind = ALIASES[raw] ?? brushes.find(b => b.name === raw)?.kind;
  if (!kind) {
    const v2 = resolveWorldmapTerrainV2Exact(raw);
    return v2 ? t.tileGroups?.find(g => g.id === v2.brushId) : undefined;
  }
  const brush = brushes.find(b => b.kind === kind && b.background === (LAND.has(kind) ? 'sea' : 'any'))
    ?? brushes.find(b => b.kind === kind && b.background === 'grass')
    ?? brushes.find(b => b.kind === kind);
  return t.tileGroups?.find(g => g.id === brush?.id);
}
function representative(t: TilesetDef, kind: string, background: string): number | undefined {
  const brush = worldmapBrushes().find(b => b.kind === kind && b.background === background);
  const auto = t.autotileGroups?.find(g => g.id === brush?.id);
  return auto?.variantMap['0'] ?? t.tileGroups?.find(g => g.id === brush?.id)?.tileIds[0];
}
function at(map: GameMap, t: TilesetDef, x: number, y: number): Material | undefined {
  if (x < 0 || y < 0 || x >= map.width || y >= map.height) return;
  return worldmapBrushMaterial(t, map.lowerTiles[y * map.width + x]!);
}
function ground(material: Material | undefined): string | undefined {
  if (!material) return;
  if (LAND.has(material.kind)) return material.kind === 'glacier' ? 'snow' : material.kind === 'dune' ? 'sand' : material.kind;
  return ['grass', 'sand', 'snow'].includes(material.background) ? material.background : undefined;
}
function nearbyGround(map: GameMap, t: TilesetDef, x: number, y: number): string {
  for (let distance = 1; distance <= 8; distance++) {
    for (const [dx, dy] of [[-distance, 0], [distance, 0], [0, -distance], [0, distance]]) {
      const bg = ground(at(map, t, x + dx!, y + dy!));
      if (bg) return bg;
    }
  }
  return 'grass';
}
/** Per-cell context shared by the native brush, hover and AI fill/path tools. */
export function worldmapAutoTile(map: GameMap, t: TilesetDef, tile: number, x: number, y: number, points: readonly Point[] = []): number {
  const selected = worldmapBrushMaterial(t, tile);
  if (!selected || selected.background === 'any' || selected.background === 'plain') return tile;
  const previous = at(map, t, x, y);
  let kind = selected.kind;
  let bg = ground(previous) ?? nearbyGround(map, t, x, y);
  if (LAND.has(kind)) {
    if (previous?.kind === 'sea' && previous.background === 'plain'
      || previous?.kind === kind && previous.background === 'sea') bg = 'sea';
    if (kind === bg) return t.tileGroups?.find(g => g.id === 'worldmap-brush-plain-' + kind)?.tileIds[0] ?? tile;
  }
  if (kind === 'road' && (previous?.kind === 'river' || previous?.kind.startsWith('bridge-'))) {
    const has = (dx: number, dy: number) => points.some(p => p.x === x + dx && p.y === y + dy)
      || ['road', 'bridge-horizontal', 'bridge-vertical'].includes(at(map, t, x + dx, y + dy)?.kind ?? '');
    const horizontal = Number(has(-1, 0)) + Number(has(1, 0));
    const vertical = Number(has(0, -1)) + Number(has(0, 1));
    // A single click follows the river banks; a stroke follows its road axis.
    const riverVertical = at(map, t, x, y - 1)?.kind === 'river' || at(map, t, x, y + 1)?.kind === 'river';
    kind = horizontal === vertical ? previous?.kind.startsWith('bridge-') ? previous.kind : riverVertical ? 'bridge-horizontal' : 'bridge-vertical'
      : horizontal > vertical ? 'bridge-horizontal' : 'bridge-vertical';
  }
  if (kind.startsWith('bridge-') && bg !== 'sand' && bg !== 'snow') bg = 'water';
  return representative(t, kind, bg) ?? representative(t, kind, 'grass') ?? tile;
}

/** Removing a bridge restores its river; removing a path restores its own ground. */
export function worldmapEraseTile(t: TilesetDef | undefined, tile: number): number | undefined {
  const material = worldmapBrushMaterial(t, tile);
  if (!t || !material || material.background === 'any') return;
  if (material.kind.startsWith('bridge-')) return representative(t, 'river', material.background === 'water' ? 'grass' : material.background);
  const kind = material.background === 'sea' || material.background === 'plain' ? 'sea' : material.background;
  return t.tileGroups?.find(g => g.id === 'worldmap-brush-plain-' + kind)?.tileIds[0];
}
