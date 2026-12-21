// 실내 4방향 개구부 도트 확장 키트 — 서·동·남 외벽 단면 유리창 + 3칸 바닥 사선 채광(edgewindow) & 현대 세로벽 옆문(sidedoor).
//
// 왜 별도 roomkit_16_* 이식 시트로 두나:
//  - 번들 시트(public/assets/*-chipset.png)의 기존 칸 번호·화소를 1바이트도 건드리지 않고(object-gate 기준선 불변),
//  - roomKit(src/project/roomKit.ts)과 동일한 `roomkit_16_<해시>_<길이>` 업로드 타일셋 + `tileset.tileGrafts` 경로로
//    에디터 캔버스·플레이어 런타임·미리보기 썸네일·독립 실행 내보내기 전 경로에서 동일하게 렌더링된다.
import { rowAlignedTileCount } from "@/assets/tileGrafts";
import { roomKitBase } from "@/project/roomKit";
import type { TileAiMetadata, TilesetDef } from "@/project/types";
import type { SpecObject } from "./builder";

export const APERTURE_ASSET_ID = "roomkit_16_28e5b8d6_2oa";

export const APERTURE_DATA_URL = "data:image/png;base64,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";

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
  { kind: "wallFrame", label: "서벽 단면 유리창(상)" },    // 0
  { kind: "wallFrame", label: "서벽 단면 유리창(하)" },    // 1
  { kind: "floorFlat", label: "서창 사선 햇살(상1)" },     // 2
  { kind: "floorFlat", label: "서창 사선 햇살(상2)" },     // 3
  { kind: "floorFlat", label: "서창 사선 햇살(상3)" },     // 4
  { kind: "floorFlat", label: "서창 사선 햇살(하1)" },     // 5
  { kind: "floorFlat", label: "서창 사선 햇살(하2)" },     // 6
  { kind: "floorFlat", label: "서창 사선 햇살(하3)" },     // 7
  { kind: "wallFrame", label: "동벽 단면 유리창(상)" },    // 8
  { kind: "wallFrame", label: "동벽 단면 유리창(하)" },    // 9
  { kind: "floorFlat", label: "동창 사선 햇살(상3)" },     // 10
  { kind: "floorFlat", label: "동창 사선 햇살(상2)" },     // 11
  { kind: "floorFlat", label: "동창 사선 햇살(상1)" },     // 12
  { kind: "floorFlat", label: "동창 사선 햇살(하3)" },     // 13
  { kind: "floorFlat", label: "동창 사선 햇살(하2)" },     // 14
  { kind: "floorFlat", label: "동창 사선 햇살(하1)" },     // 15
  { kind: "wallFrame", label: "남벽 단면 유리창(좌)" },    // 16
  { kind: "wallFrame", label: "남벽 단면 유리창(우)" },    // 17
  { kind: "floorFlat", label: "남창 바닥 채광(원좌)" },    // 18
  { kind: "floorFlat", label: "남창 바닥 채광(원우)" },    // 19
  { kind: "floorFlat", label: "남창 바닥 채광(근좌)" },    // 20
  { kind: "floorFlat", label: "남창 바닥 채광(근우)" },    // 21
  { kind: "doorOver", label: "세로벽 원목 옆문(상인방)" }, // 22
  { kind: "doorOver", label: "세로벽 원목 옆문(문짝)" },   // 23
  { kind: "floorFlat", label: "세로벽 원목 옆문(문턱)" },  // 24
  { kind: "doorOver", label: "세로벽 유리 옆문(상인방)" }, // 25
  { kind: "doorOver", label: "세로벽 유리 옆문(유리문짝)" }, // 26
  { kind: "floorFlat", label: "세로벽 유리 옆문(레일)" },  // 27
  { kind: "doorOver", label: "세로벽 방화 옆문(상인방)" }, // 28
  { kind: "doorOver", label: "세로벽 방화 옆문(철문짝)" }, // 29
  { kind: "floorFlat", label: "세로벽 방화 옆문(문턱)" },  // 30
  { kind: "floorFlat", label: "측면 현관 도어매트(상)" },  // 31
  { kind: "floorFlat", label: "측면 현관 도어매트(하)" },  // 32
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
      meta: { tileSize: 16, width: 256, height: 48 },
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
          description: "창문 바닥 사선 채광 또는 세로 옆문 문턱·매트(통행 가능)",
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
      desc: "서쪽 벽 단면('#')에 매립된 이중창 새시와 실내 바닥 3칸 깊이로 드리우는 창살 사선 햇살. 서쪽 막힌 벽 칸 (x, y)에 두며 바로 오른쪽 두 칸이 실내 바닥이어야 한다.",
      tags: ["창문", "서쪽", "측면창", "채광", "햇살"],
      place: "서쪽 외벽('#', x=0 등) 세로 2칸",
      use: ["light"],
      cells: [
        [0, 0, b + 0, 3],
        [0, 1, b + 1, 3],
        [1, 0, b + 2, 2],
        [2, 0, b + 3, 2],
        [3, 0, b + 4, 2],
        [1, 1, b + 5, 2],
        [2, 1, b + 6, 2],
        [3, 1, b + 7, 2],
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
      desc: "동쪽 벽 단면('#')에 매립된 이중창 새시와 실내 바닥 3칸 깊이로 드리우는 창살 사선 햇살. 동쪽 막힌 벽 칸 (x, y)에 두며 바로 왼쪽 두 칸이 실내 바닥이어야 한다.",
      tags: ["창문", "동쪽", "측면창", "채광", "햇살"],
      place: "동쪽 외벽('#', x=W-1 등) 세로 2칸",
      use: ["light"],
      cells: [
        [0, 0, b + 8, 3],
        [0, 1, b + 9, 3],
        [-3, 0, b + 10, 2],
        [-2, 0, b + 11, 2],
        [-1, 0, b + 12, 2],
        [-3, 1, b + 13, 2],
        [-2, 1, b + 14, 2],
        [-1, 1, b + 15, 2],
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
      desc: "남쪽 외벽 단면('#', 베란다·거실 남벽)에 매립된 2칸 폭 이중창 새시와 실내로 2칸 깊게 비치는 창가 햇살. 남쪽 막힌 벽 칸 (x, y)에 두며 바로 위 두 칸이 실내 바닥이어야 한다.",
      tags: ["창문", "남향", "남쪽", "베란다", "채광"],
      place: "남쪽 외벽('#', y=H-1 등) 가로 2칸",
      use: ["light"],
      cells: [
        [0, 0, b + 16, 3],
        [1, 0, b + 17, 3],
        [0, -2, b + 18, 2],
        [1, -2, b + 19, 2],
        [0, -1, b + 20, 2],
        [1, -1, b + 21, 2],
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
        [0, -2, b + 22, 3],
        [0, -1, b + 23, 3],
        [0, 0, b + 24, 2],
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
        [0, -2, b + 25, 3],
        [0, -1, b + 26, 3],
        [0, 0, b + 27, 2],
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
        [0, -2, b + 28, 3],
        [0, -1, b + 29, 3],
        [0, 0, b + 30, 2],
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
        [0, 0, b + 31, 2],
        [0, 1, b + 32, 2],
      ],
    },
  };
}
