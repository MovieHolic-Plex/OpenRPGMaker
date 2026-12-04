// 화면 기준 위치 계산 유틸 — 자연어 정규식 위치 추측은 제거했다.
// 모델에는 formatViewportContextBlock 과 실제 뷰포트 미리보기 그림이 그대로 전달된다.

import type { MapViewportSnapshot } from "./mapViewportContext";
import type { BuildSpec } from "./buildSpec";

export type SpatialHorizontal = "left" | "center" | "right";
export type SpatialVertical = "top" | "center" | "bottom";

export type SpatialAnchor = {
  readonly horizontal: SpatialHorizontal;
  readonly vertical: SpatialVertical;
};

export type SpatialPhrase = SpatialAnchor & {
  readonly phrase: string;
};

export type TileRect = {
  readonly x: number;
  readonly y: number;
  readonly w: number;
  readonly h: number;
};

export function parseSpatialPhrase(_text: string): SpatialPhrase | null {
  return null;
}

export function resolveSpatialRect(frame: TileRect, anchor: SpatialAnchor): TileRect {
  const xSlice = sliceAxis(frame.x, frame.w, anchor.horizontal === "left" ? "start" : anchor.horizontal === "right" ? "end" : "mid");
  const ySlice = sliceAxis(frame.y, frame.h, anchor.vertical === "top" ? "start" : anchor.vertical === "bottom" ? "end" : "mid");
  const x = anchor.horizontal === "center" && anchor.vertical !== "center" ? frame.x : xSlice.start;
  const w = anchor.horizontal === "center" && anchor.vertical !== "center" ? frame.w : xSlice.size;
  const y = anchor.vertical === "center" && anchor.horizontal !== "center" ? frame.y : ySlice.start;
  const h = anchor.vertical === "center" && anchor.horizontal !== "center" ? frame.h : ySlice.size;
  return { x, y, w, h };
}

export function viewportVisibleFrame(viewport: MapViewportSnapshot): TileRect {
  const viewW = viewport.viewW;
  const viewH = viewport.viewH;
  const viewX = viewport.viewX;
  const viewY = viewport.viewY;
  if (
    typeof viewW === "number" && viewW > 0
    && typeof viewH === "number" && viewH > 0
    && typeof viewX === "number"
    && typeof viewY === "number"
  ) {
    return { x: viewX, y: viewY, w: viewW, h: viewH };
  }
  return { x: viewport.x, y: viewport.y, w: viewport.w, h: viewport.h };
}

export function formatResolvedSpatialBlock(input: {
  readonly phrase: string;
  readonly frame: TileRect;
  readonly rect: TileRect;
}): string {
  const { phrase, frame, rect } = input;
  return [
    "## 위치 지시(코드가 계산함 — 추측 금지)",
    `- 말한 위치: 「${phrase}」`,
    `- 기준: 지금 보고 있는 화면 (${frame.w}×${frame.h}, 원점 ${frame.x},${frame.y})`,
    `- 배치 상자: (${rect.x},${rect.y}) ${rect.w}×${rect.h}`,
    "이 상자 안에만 해당 지형·소품을 놓으세요. 맵 전체의 구석이 아닙니다.",
  ].join("\n");
}

export function implicitSpecFromViewLocation(_input: {
  readonly mapId: string;
  readonly requestText: string;
  readonly rect: TileRect;
}): BuildSpec | null {
  return null;
}

export function resolveTurnViewLocation(
  _requestText: string,
  _viewport: MapViewportSnapshot | null | undefined,
): { readonly phrase: SpatialPhrase; readonly frame: TileRect; readonly rect: TileRect } | null {
  return null;
}

function sliceAxis(origin: number, size: number, which: "start" | "mid" | "end"): { readonly start: number; readonly size: number } {
  if (size <= 1) return { start: origin, size: Math.max(1, size) };
  const half = Math.floor(size / 2);
  if (which === "start") return { start: origin, size: Math.max(1, half) };
  if (which === "end") return { start: origin + half, size: size - half };
  const quarter = Math.floor(size / 4);
  return { start: origin + quarter, size: Math.max(1, size - quarter * 2) };
}
