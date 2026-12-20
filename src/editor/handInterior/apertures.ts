// 실내 4방향 개구부 도트 확장 키트 — 서·동·남 외벽 단면 유리창 + 바닥 사선 채광(edgewindow) & 현대 세로벽 옆문(sidedoor).
//
// 왜 별도 roomkit_16_* 이식 시트로 두나:
//  - 번들 시트(public/assets/*-chipset.png)의 기존 칸 번호·화소를 1바이트도 건드리지 않고(object-gate 기준선 불변),
//  - roomKit(src/project/roomKit.ts)과 동일한 `roomkit_16_<해시>_<길이>` 업로드 타일셋 + `tileset.tileGrafts` 경로로
//    에디터 캔버스·플레이어 런타임·미리보기 썸네일·독립 실행 내보내기 전 경로에서 동일하게 렌더링된다.
import { rowAlignedTileCount } from "@/assets/tileGrafts";
import { roomKitBase } from "@/project/roomKit";
import type { TileAiMetadata, TilesetDef } from "@/project/types";
import type { SpecObject } from "./builder";

export const APERTURE_ASSET_ID = "roomkit_16_4daa53f4_1sy";

export const APERTURE_DATA_URL =
  "data:image/png;base64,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";

export const APERTURE_OBJECT_IDS = new Set([
  "mci-window-side-w",
  "mci-window-side-e",
  "mci-window-south",
  "mci-sidedoor-wood",
  "mci-sidedoor-glass",
  "mci-sidedoor-steel",
  "mci-doormat-v",
]);

const PASS = { up: true, down: true, left: true, right: true } as const;
const SOLID = { up: false, down: false, left: false, right: false } as const;

type TileSlotKind = "wallFrame" | "floorFlat" | "doorOver";

const SLOT_DEFS: readonly { readonly kind: TileSlotKind; readonly label: string }[] = [
  { kind: "wallFrame", label: "서벽 단면 유리창(상)" }, // 0
  { kind: "wallFrame", label: "서벽 단면 유리창(하)" }, // 1
  { kind: "floorFlat", label: "서창 사선 햇살(좌상)" }, // 2
  { kind: "floorFlat", label: "서창 사선 햇살(우상)" }, // 3
  { kind: "floorFlat", label: "서창 사선 햇살(좌하)" }, // 4
  { kind: "floorFlat", label: "서창 사선 햇살(우하)" }, // 5
  { kind: "wallFrame", label: "동벽 단면 유리창(상)" }, // 6
  { kind: "wallFrame", label: "동벽 단면 유리창(하)" }, // 7
  { kind: "floorFlat", label: "동창 사선 햇살(좌상)" }, // 8
  { kind: "floorFlat", label: "동창 사선 햇살(우상)" }, // 9
  { kind: "floorFlat", label: "동창 사선 햇살(좌하)" }, // 10
  { kind: "floorFlat", label: "동창 사선 햇살(우하)" }, // 11
  { kind: "wallFrame", label: "남벽 단면 유리창(좌)" }, // 12
  { kind: "wallFrame", label: "남벽 단면 유리창(우)" }, // 13
  { kind: "floorFlat", label: "남창 바닥 채광(좌)" },   // 14
  { kind: "floorFlat", label: "남창 바닥 채광(우)" },   // 15
  { kind: "doorOver", label: "세로벽 원목 옆문(상인방)" }, // 16
  { kind: "doorOver", label: "세로벽 원목 옆문(문짝)" },   // 17
  { kind: "floorFlat", label: "세로벽 원목 옆문(문턱)" },  // 18
  { kind: "doorOver", label: "세로벽 유리 옆문(상인방)" }, // 19
  { kind: "doorOver", label: "세로벽 유리 옆문(유리문짝)" }, // 20
  { kind: "floorFlat", label: "세로벽 유리 옆문(레일)" },  // 21
  { kind: "doorOver", label: "세로벽 방화 옆문(상인방)" }, // 22
  { kind: "doorOver", label: "세로벽 방화 옆문(철문짝)" }, // 23
  { kind: "floorFlat", label: "세로벽 방화 옆문(문턱)" },  // 24
  { kind: "floorFlat", label: "측면 현관 도어매트(상)" },  // 25
  { kind: "floorFlat", label: "측면 현관 도어매트(하)" },  // 26
];

type ProjectLike = {
  tilesets: Record<string, TilesetDef>;
  assets?: { uploaded: Record<string, unknown> };
};

/** 프로젝트의 16px 실내 타일셋에 4방향 창문·사선 채광·세로 옆문 타일을 멱등 이식한다. */
export function ensureInteriorApertures(project: ProjectLike, tilesetId: string): number | undefined {
  const tileset = project.tilesets[tilesetId];
  if (!tileset || tileset.tileSize !== 16) return undefined;

  if (project.assets && !project.assets.uploaded[APERTURE_ASSET_ID]) {
    project.assets.uploaded[APERTURE_ASSET_ID] = {
      id: APERTURE_ASSET_ID,
      name: "실내 4방향 창문·채광·세로 옆문 부품",
      kind: "tileset",
      dataUrl: APERTURE_DATA_URL,
      meta: { tileSize: 16, width: 256, height: 32 },
    };
  }

  const existing = tileset.tileGrafts?.find((g) => g.sourceChipset === APERTURE_ASSET_ID && g.sourceTile === 0);
  if (existing) return existing.targetTile;

  const base = roomKitBase(tileset);
  const totalCount = rowAlignedTileCount(base + SLOT_DEFS.length, tileset.tilesPerRow);
  while (tileset.passability.length < totalCount) tileset.passability.push({ ...PASS });
  while (tileset.priority.length < totalCount) tileset.priority.push("lower");
  while (tileset.terrain.length < totalCount) tileset.terrain.push(0);
  if (tileset.tileMeta) {
    while (tileset.tileMeta.length < totalCount) {
      tileset.tileMeta.push({ label: "개구부 이식 예비 칸", description: "", source: "user" } as TileAiMetadata);
    }
  }

  const nextGrafts = [...(tileset.tileGrafts ?? [])];
  SLOT_DEFS.forEach((slot, i) => {
    const id = base + i;
    nextGrafts.push({ sourceChipset: APERTURE_ASSET_ID, sourceTile: i, targetTile: id });
    if (slot.kind === "wallFrame") {
      tileset.passability[id] = { ...SOLID };
      tileset.priority[id] = "lower";
      if (tileset.tileMeta) {
        tileset.tileMeta[id] = {
          label: slot.label,
          description: "외벽 단면에 매립된 유리창 새시 프레임",
          source: "user",
          role: "wall",
          passage: "solid",
          defaultLayer: "upper",
          tags: ["window", "aperture"],
          userLocked: true,
        };
      }
    } else if (slot.kind === "doorOver") {
      tileset.passability[id] = { ...PASS };
      tileset.priority[id] = "upper";
      if (tileset.tileMeta) {
        tileset.tileMeta[id] = {
          label: slot.label,
          description: "세로 칸막이 3줄 틈 위 2줄에 걸리는 3/4 옆문 문틀·문짝(★)",
          source: "user",
          role: "door",
          passage: "star",
          defaultLayer: "upper",
          tags: ["door", "sidedoor", "aperture"],
          userLocked: true,
        };
      }
    } else {
      tileset.passability[id] = { ...PASS };
      tileset.priority[id] = "lower";
      if (tileset.tileMeta) {
        tileset.tileMeta[id] = {
          label: slot.label,
          description: "창문 바닥 채광 또는 세로 옆문 문턱·매트(통행 가능)",
          source: "user",
          role: "floor",
          passage: "passable",
          defaultLayer: "lower",
          tags: ["sunbeam", "sill", "aperture"],
          userLocked: true,
        };
      }
    }
  });

  tileset.tileGrafts = nextGrafts;
  tileset.count = Math.max(tileset.count, totalCount);
  return base;
}

/** 타일셋에 개구부 이식이 설치되어 있으면 해당 타일 번호로 바인딩된 SpecObject 사전을 돌려준다. */
export function apertureSpecObjects(tileset: Pick<TilesetDef, "tileGrafts"> | undefined): Record<string, SpecObject> {
  const first = tileset?.tileGrafts?.find((g) => g.sourceChipset === APERTURE_ASSET_ID && g.sourceTile === 0);
  if (!first) return {};
  const b = first.targetTile;
  return {
    "mci-window-side-w": {
      ko: "서쪽 벽 유리창·채광",
      category: "window",
      category_ko: "창문",
      kind: "edgewindow",
      facing: "W",
      w: 1,
      h: 2,
      up: 0,
      desc: "서쪽 벽 단면('#')에 매립된 이중창 새시와 실내 바닥으로 드리우는 사선 햇살. 서쪽 막힌 벽 칸 (x, y)에 두며 바로 오른쪽 두 칸이 실내 바닥이어야 한다.",
      tags: ["창문", "서쪽", "측면창", "채광", "햇살"],
      place: "서쪽 외벽('#', x=0 등) 세로 2칸",
      use: ["light"],
      cells: [
        [0, 0, b + 0, 3],
        [0, 1, b + 1, 3],
        [1, 0, b + 2, 2],
        [2, 0, b + 3, 2],
        [1, 1, b + 4, 2],
        [2, 1, b + 5, 2],
      ],
    },
    "mci-window-side-e": {
      ko: "동쪽 벽 유리창·채광",
      category: "window",
      category_ko: "창문",
      kind: "edgewindow",
      facing: "E",
      w: 1,
      h: 2,
      up: 0,
      desc: "동쪽 벽 단면('#')에 매립된 이중창 새시와 실내 바닥으로 드리우는 사선 햇살. 동쪽 막힌 벽 칸 (x, y)에 두며 바로 왼쪽 두 칸이 실내 바닥이어야 한다.",
      tags: ["창문", "동쪽", "측면창", "채광", "햇살"],
      place: "동쪽 외벽('#', x=W-1 등) 세로 2칸",
      use: ["light"],
      cells: [
        [0, 0, b + 6, 3],
        [0, 1, b + 7, 3],
        [-2, 0, b + 8, 2],
        [-1, 0, b + 9, 2],
        [-2, 1, b + 10, 2],
        [-1, 1, b + 11, 2],
      ],
    },
    "mci-window-south": {
      ko: "남쪽 벽 유리창·채광",
      category: "window",
      category_ko: "창문",
      kind: "edgewindow",
      facing: "S",
      w: 2,
      h: 1,
      up: 0,
      desc: "남쪽 외벽 단면('#', 베란다·거실 남벽)에 매립된 2칸 폭 이중창 새시와 바닥 창가 채광. 남쪽 막힌 벽 칸 (x, y)에 두며 바로 위 두 칸이 실내 바닥이어야 한다.",
      tags: ["창문", "남향", "남쪽", "베란다", "채광"],
      place: "남쪽 외벽('#', y=H-1 등) 가로 2칸",
      use: ["light"],
      cells: [
        [0, 0, b + 12, 3],
        [1, 0, b + 13, 3],
        [0, -1, b + 14, 2],
        [1, -1, b + 15, 2],
      ],
    },
    "mci-sidedoor-wood": {
      ko: "세로벽 원목 옆문(열림)",
      category: "door",
      category_ko: "문",
      kind: "sidedoor",
      w: 1,
      h: 0,
      up: 0,
      desc: "세로 칸막이 또는 서·동 외벽 3줄 틈의 통로 칸(셋째 줄)에 다는 3/4 원목 여닫이 옆문과 바닥 문턱.",
      tags: ["문", "옆문", "원목", "방문", "세로벽"],
      place: "세로 벽 3줄 틈의 통로 칸(셋째 줄)",
      use: ["travel"],
      cells: [
        [0, -2, b + 16, 3],
        [0, -1, b + 17, 3],
        [0, 0, b + 18, 2],
      ],
    },
    "mci-sidedoor-glass": {
      ko: "세로벽 유리 옆문(열림)",
      category: "door",
      category_ko: "문",
      kind: "sidedoor",
      w: 1,
      h: 0,
      up: 0,
      desc: "세로 칸막이 또는 서·동 외벽 3줄 틈의 통로 칸(셋째 줄)에 다는 알루미늄 강화유리 미닫이 옆문과 레일.",
      tags: ["문", "옆문", "유리문", "미닫이", "중문", "사무실"],
      place: "세로 벽 3줄 틈의 통로 칸(셋째 줄)",
      use: ["travel"],
      cells: [
        [0, -2, b + 19, 3],
        [0, -1, b + 20, 3],
        [0, 0, b + 21, 2],
      ],
    },
    "mci-sidedoor-steel": {
      ko: "세로벽 방화·현관 옆문(열림)",
      category: "door",
      category_ko: "문",
      kind: "sidedoor",
      w: 1,
      h: 0,
      up: 0,
      desc: "서·동 외벽 현관 출입구나 세로 방화 구획 3줄 틈의 통로 칸(셋째 줄)에 다는 스틸 방화 옆문.",
      tags: ["문", "옆문", "현관문", "방화문", "아파트"],
      place: "서·동 외벽 또는 세로 벽 3줄 틈의 통로 칸(셋째 줄)",
      use: ["travel"],
      cells: [
        [0, -2, b + 22, 3],
        [0, -1, b + 23, 3],
        [0, 0, b + 24, 2],
      ],
    },
    "mci-doormat-v": {
      ko: "측면 현관 도어매트",
      category: "door",
      category_ko: "문",
      kind: "flat",
      w: 1,
      h: 2,
      up: 0,
      desc: "서쪽·동쪽 현관 출입구 안쪽 바닥에 까는 세로형 도어매트.",
      tags: ["현관", "매트", "출입구"],
      place: "서·동 출입구 바로 안쪽 바닥",
      use: ["walk"],
      cells: [
        [0, 0, b + 25, 2],
        [0, 1, b + 26, 2],
      ],
    },
  };
}
