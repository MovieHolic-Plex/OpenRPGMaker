// Sharded $single multi-tile (2x2..12x12, 3x4 4-direction) charset catalog.
// Organized into 6 genre pillar shards so the library scales cleanly from 100 -> 3,000+ entities.
import type { CharsetSheetGrid } from "@/assets/charsetFrameCrop";
import type { CharsetSemanticEntry } from "@/assets/charsetSemantics";
import type { EasyRpgCharsetAsset } from "@/assets/easyrpgRtp";
import fantasyShard from "@/assets/multitileCatalog/fantasy.json" with { type: "json" };
import modernShard from "@/assets/multitileCatalog/modern.json" with { type: "json" };
import cavalryShard from "@/assets/multitileCatalog/cavalry.json" with { type: "json" };
import easternShard from "@/assets/multitileCatalog/eastern.json" with { type: "json" };
import scifiShard from "@/assets/multitileCatalog/scifi.json" with { type: "json" };
import steampunkShard from "@/assets/multitileCatalog/steampunk.json" with { type: "json" };

export type MultiTilePillarId = "fantasy" | "modern" | "cavalry" | "eastern" | "scifi" | "steampunk";

export interface MultiTileShardEntry {
  readonly id: string;
  readonly textureKey: string;
  readonly fileName: string;
  readonly path: string;
  readonly label: string;
  readonly desc: string;
  readonly genre: string;
  readonly role: string;
  readonly cellWidth: number;
  readonly cellHeight: number;
  readonly sheetGrid: CharsetSheetGrid;
  readonly footprint: { readonly width: number; readonly height: number };
  readonly passRows: number;
  readonly occupiedSlots: readonly number[];
  readonly tags: readonly string[];
  readonly sha256: string;
}

export interface MultiTileShardDocument {
  readonly pillar: MultiTilePillarId;
  readonly label: string;
  readonly entries: readonly MultiTileShardEntry[];
}

export interface MultiTileCharsetAsset extends EasyRpgCharsetAsset {
  readonly pillar: MultiTilePillarId;
  readonly cellWidth: number;
  readonly cellHeight: number;
  readonly sheetGrid: CharsetSheetGrid;
  readonly footprint: { readonly width: number; readonly height: number };
  readonly passRows: number;
  readonly occupiedSlots: readonly number[];
}

export const MULTITILE_PILLAR_SHARDS: readonly MultiTileShardDocument[] = [
  fantasyShard as unknown as MultiTileShardDocument,
  modernShard as unknown as MultiTileShardDocument,
  cavalryShard as unknown as MultiTileShardDocument,
  easternShard as unknown as MultiTileShardDocument,
  scifiShard as unknown as MultiTileShardDocument,
  steampunkShard as unknown as MultiTileShardDocument,
];

export const MULTITILE_SHARD_ASSETS: readonly MultiTileCharsetAsset[] = MULTITILE_PILLAR_SHARDS.flatMap((shard) =>
  shard.entries.map((e) => ({
    category: "charset" as const,
    pillar: shard.pillar,
    id: e.id,
    name: `${e.label} (${e.footprint.width}×${e.footprint.height} · ${e.cellWidth}×${e.cellHeight}) · OPRN`,
    sourcePath: `oprn/multitile/${shard.pillar}/${e.fileName.replace(/^\$|\.png$/gu, "").toLowerCase()}`,
    path: e.path,
    fileName: e.fileName,
    textureKey: e.textureKey,
    group: "GiantBoss",
    cellWidth: e.cellWidth,
    cellHeight: e.cellHeight,
    sheetGrid: e.sheetGrid,
    footprint: e.footprint,
    passRows: e.passRows,
    occupiedSlots: e.occupiedSlots,
  })),
);

export const MULTITILE_SHARD_SEMANTICS: readonly CharsetSemanticEntry[] = MULTITILE_PILLAR_SHARDS.flatMap((shard) =>
  shard.entries.map((e) => ({
    textureKey: e.textureKey,
    characterIndex: 0,
    label: e.label,
    gender: "none" as const,
    tags: [...new Set([e.label, e.genre, e.role, shard.pillar, shard.label, e.id, ...e.tags])],
    appearance: e.desc,
  })),
);
