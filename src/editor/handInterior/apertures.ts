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

export const APERTURE_ASSET_ID = "roomkit_16_bd173041_2uy";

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
      ko: "동쪽 벽 유리창(간접 채광)",
      category: "window",
      category_ko: "창문",
      kind: "edgewindow",
      facing: "E",
      w: 1,
      h: 2,
      up: 0,
      desc: "동쪽 벽 단면('#')에 매립된 이중창 새시와 창턱 주변 은은한 하늘 반사광(좌측 고정 태양광과 충돌하는 역방향 직사 빛줄기 없음). 동쪽 막힌 벽 칸 (x, y)에 두며 바로 왼쪽 두 칸이 실내 바닥이어야 한다.",
      tags: ["창문", "동쪽", "측면창", "채광"],
      place: "동쪽 외벽('#', x=W-1 등) 세로 2칸",
      use: ["light"],
      cells: [
        [0, 0, b + 8, 3],
        [0, 1, b + 9, 3],
        [-1, 0, b + 12, 2],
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
