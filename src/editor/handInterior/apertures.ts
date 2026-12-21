// 실내 4방향 개구부 도트 확장 키트 — 서·동·남 외벽 단면 유리창 + 3칸 바닥 사선 채광(edgewindow), 3/4 개방형 세로 옆문(sidedoor) & 가정용 슬라이딩 유리 분합문(door).
//
// 왜 별도 roomkit_16_* 이식 시트로 두나:
//  - 번들 시트(public/assets/*-chipset.png)의 기존 칸 번호·화소를 1바이트도 건드리지 않고(object-gate 기준선 불변),
//  - roomKit(src/project/roomKit.ts)과 동일한 `roomkit_16_<해시>_<길이>` 업로드 타일셋 + `tileset.tileGrafts` 경로로
//    에디터 캔버스·플레이어 런타임·미리보기 썸네일·독립 실행 내보내기 전 경로에서 동일하게 렌더링된다.
import { rowAlignedTileCount } from "@/assets/tileGrafts";
import { roomKitBase } from "@/project/roomKit";
import type { TileAiMetadata, TilesetDef } from "@/project/types";
import type { SpecObject } from "./builder";

export const APERTURE_ASSET_ID = "roomkit_16_181d0483_37m";

export const APERTURE_DATA_URL = "data:image/png;base64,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";

export const APERTURE_SIDEDOOR_IDS = new Set([
  "mci-sidedoor-wood",
  "mci-sidedoor-glass",
  "mci-sidedoor-steel",
]);

export const APERTURE_OBJECT_IDS = new Set([
  "mci-window-side-w",
  "mci-window-side-e",
  "mci-window-south",
  "mci-sidedoor-wood",
  "mci-sidedoor-glass",
  "mci-sidedoor-steel",
  "mci-doormat-v",
  "mci-door-veranda",
]);

const PASS = { up: true, down: true, left: true, right: true } as const;
const SOLID = { up: false, down: false, left: false, right: false } as const;

type TileSlotKind = "wallFrame" | "floorFlat" | "doorOver";

const SLOT_DEFS: readonly { readonly kind: TileSlotKind; readonly label: string }[] = [
  { kind: "wallFrame", label: "서벽 단면 유리창(상)" },          // 0
  { kind: "wallFrame", label: "서벽 단면 유리창(하)" },          // 1
  { kind: "floorFlat", label: "서창 사선 햇살(상1)" },           // 2
  { kind: "floorFlat", label: "서창 사선 햇살(상2)" },           // 3
  { kind: "floorFlat", label: "서창 사선 햇살(상3)" },           // 4
  { kind: "floorFlat", label: "서창 사선 햇살(하1)" },           // 5
  { kind: "floorFlat", label: "서창 사선 햇살(하2)" },           // 6
  { kind: "floorFlat", label: "서창 사선 햇살(하3)" },           // 7
  { kind: "wallFrame", label: "동벽 단면 유리창(상)" },          // 8
  { kind: "wallFrame", label: "동벽 단면 유리창(하)" },          // 9
  { kind: "floorFlat", label: "동창 사선 햇살(상3)" },           // 10
  { kind: "floorFlat", label: "동창 사선 햇살(상2)" },           // 11
  { kind: "floorFlat", label: "동창 사선 햇살(상1)" },           // 12
  { kind: "floorFlat", label: "동창 사선 햇살(하3)" },           // 13
  { kind: "floorFlat", label: "동창 사선 햇살(하2)" },           // 14
  { kind: "floorFlat", label: "동창 사선 햇살(하1)" },           // 15
  { kind: "wallFrame", label: "남벽 단면 유리창(좌)" },          // 16
  { kind: "wallFrame", label: "남벽 단면 유리창(우)" },          // 17
  { kind: "floorFlat", label: "남창 바닥 채광(원좌)" },          // 18
  { kind: "floorFlat", label: "남창 바닥 채광(원우)" },          // 19
  { kind: "floorFlat", label: "남창 바닥 채광(근좌)" },          // 20
  { kind: "floorFlat", label: "남창 바닥 채광(근우)" },          // 21
  { kind: "wallFrame", label: "세로벽 원목 옆문(북문설주)" },    // 22
  { kind: "wallFrame", label: "세로벽 원목 옆문(열린문끝)" },    // 23
  { kind: "floorFlat", label: "세로벽 원목 옆문(문턱·남문설주)" }, // 24
  { kind: "wallFrame", label: "세로벽 유리 옆문(북문설주)" },    // 25
  { kind: "wallFrame", label: "세로벽 유리 옆문(포켓유리끝)" },  // 26
  { kind: "floorFlat", label: "세로벽 유리 옆문(레일·남문설주)" }, // 27
  { kind: "wallFrame", label: "세로벽 방화 옆문(북문설주)" },    // 28
  { kind: "wallFrame", label: "세로벽 방화 옆문(도어락문끝)" },  // 29
  { kind: "floorFlat", label: "세로벽 방화 옆문(문턱·남문설주)" }, // 30
  { kind: "floorFlat", label: "측면 현관 도어매트(상)" },        // 31
  { kind: "floorFlat", label: "측면 현관 도어매트(하)" },        // 32
  { kind: "doorOver", label: "가정용 유리 분합문(상인방좌)" },   // 33
  { kind: "doorOver", label: "가정용 유리 분합문(상인방우)" },   // 34
  { kind: "doorOver", label: "가정용 유리 분합문(좌창짝)" },     // 35
  { kind: "doorOver", label: "가정용 유리 분합문(우창짝)" },     // 36
  { kind: "floorFlat", label: "가정용 유리 분합문(하단레일좌)" }, // 37
  { kind: "floorFlat", label: "가정용 유리 분합문(하단레일우)" }, // 38
];

type ProjectLike = {
  tilesets: Record<string, TilesetDef>;
  assets?: { uploaded: Record<string, unknown> };
};

/** 프로젝트의 16px 실내 타일셋에 4방향 창문·사선 채광·세로 옆문·가정용 분합문 타일을 멱등 이식한다. */
export function ensureInteriorApertures(project: ProjectLike, tilesetId: string): number | undefined {
  const tileset = project.tilesets[tilesetId];
  if (!tileset || tileset.tileSize !== 16) return undefined;

  if (project.assets && !project.assets.uploaded[APERTURE_ASSET_ID]) {
    project.assets.uploaded[APERTURE_ASSET_ID] = {
      id: APERTURE_ASSET_ID,
      name: "실내 4방향 창문·채광·개방형 옆문·분합문 부품",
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
          description: "외벽 단면 유리창 새시 또는 세로 옆문 북쪽 문설주(통행 막힘, 인물 뒤 정렬)",
          source: "user",
          role: "wall",
          passage: "solid",
          defaultLayer: "upper",
          tags: i >= 22 ? ["door", "sidedoor", "aperture"] : ["window", "aperture"],
          userLocked: true,
        };
      }
    } else if (slot.kind === "doorOver") {
      tileset.passability[id] = { ...PASS };
      tileset.priority[id] = "upper";
      if (tileset.tileMeta) {
        tileset.tileMeta[id] = {
          label: slot.label,
          description: "가로 칸막이 2칸 틈에 다는 가정용 슬라이딩 유리 분합문·중문 상부(★)",
          source: "user",
          role: "door",
          passage: "star",
          defaultLayer: "upper",
          tags: ["door", "veranda", "aperture"],
          userLocked: true,
        };
      }
    } else {
      tileset.passability[id] = { ...PASS };
      tileset.priority[id] = "lower";
      if (tileset.tileMeta) {
        tileset.tileMeta[id] = {
          label: slot.label,
          description: "창문 바닥 사선 채광 또는 문턱·슬라이딩 레일·도어매트(통행 가능)",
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
      ko: "세로벽 원목 옆문(개방 통로)",
      category: "door",
      category_ko: "문",
      kind: "sidedoor",
      w: 1,
      h: 0,
      up: 0,
      desc: "세로 칸막이 또는 서·동 외벽 3줄 틈의 통로 칸(셋째 줄)에 다는 동서 개방형 원목 옆문 문설주와 바닥 문턱.",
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
      ko: "세로벽 포켓 슬라이딩 유리 옆문(개방 통로)",
      category: "door",
      category_ko: "문",
      kind: "sidedoor",
      w: 1,
      h: 0,
      up: 0,
      desc: "세로 칸막이 또는 서·동 외벽 3줄 틈의 통로 칸(셋째 줄)에 다는 동서 개방형 포켓 슬라이딩 유리 중문과 바닥 2줄 레일.",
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
      ko: "세로벽 현관·방화 옆문(개방 통로)",
      category: "door",
      category_ko: "문",
      kind: "sidedoor",
      w: 1,
      h: 0,
      up: 0,
      desc: "서·동 외벽 세대 현관 출입구나 세로 방화 구획 3줄 틈의 통로 칸(셋째 줄)에 다는 동서 개방형 도어락 스틸 방화 옆문.",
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
    "mci-door-veranda": {
      ko: "가정용 슬라이딩 유리 분합문·중문(열림)",
      category: "door",
      category_ko: "문",
      kind: "door",
      w: 2,
      h: 0,
      up: 0,
      desc: "아파트 거실↔남향 베란다 분합문이나 현관 유리 중문 자리(가로 칸막이 2칸 틈)에 다는 아이보리·원목 몰딩 가정용 슬라이딩 유리문(상업용 적외선 센서 없음).",
      tags: ["문", "분합문", "베란다", "중문", "아파트", "집", "미닫이"],
      place: "가로 칸막이('#' 줄)의 2칸 틈",
      use: ["travel"],
      cells: [
        [0, 0, b + 33, 3],
        [1, 0, b + 34, 3],
        [0, 1, b + 35, 3],
        [1, 1, b + 36, 3],
        [0, 2, b + 37, 2],
        [1, 2, b + 38, 2],
      ],
    },
  };
}
