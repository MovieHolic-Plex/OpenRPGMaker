// 선택 영역 오버레이(건축 팔레트 / AI 칩) 화면 좌표. Phaser 비의존 순수 함수.

export type OverlayRect = {
  readonly x: number;
  readonly y: number;
  readonly width: number;
  readonly height: number;
};

export type OverlaySize = {
  readonly width: number;
  readonly height: number;
};

export type OverlayPoint = {
  readonly x: number;
  readonly y: number;
};

/**
 * 타일 사각형 -> 클라이언트(뷰포트) 사각형. `position: fixed` 오버레이용.
 *
 * 카메라 기준은 `worldView` 다. `scrollX/scrollY` 를 쓰면 zoom !== 1 에서
 * `(캔버스폭/2)(zoom-1)` 만큼 어긋난다 — Phaser 의 scroll 은 줌 이전 좌상단이고,
 * 실제로 보이는 월드 사각형은 worldView 이기 때문이다. 편집기는 `cam.setZoom(state.zoom)`
 * 으로 진짜 카메라 줌을 쓰므로(`editSceneRender.ts`) 이 구분이 실제로 드러난다.
 */
export function tileRectToClientRect(input: {
  readonly tileRect: OverlayRect;
  readonly worldView: OverlayPoint;
  readonly zoom: number;
  readonly canvasOrigin: OverlayPoint;
  readonly tileSize: number;
}): OverlayRect {
  const { tileRect, worldView, zoom, canvasOrigin, tileSize } = input;
  return {
    x: Math.round(canvasOrigin.x + (tileRect.x * tileSize - worldView.x) * zoom),
    y: Math.round(canvasOrigin.y + (tileRect.y * tileSize - worldView.y) * zoom),
    width: Math.max(1, Math.round(tileRect.width * tileSize * zoom)),
    height: Math.max(1, Math.round(tileRect.height * tileSize * zoom)),
  };
}

export const SELECTION_OVERLAY_GAP_PX = 8;
export const SELECTION_OVERLAY_PADDING_PX = 8;

function clampNumber(value: number, min: number, max: number): number {
  return Math.min(max, Math.max(min, value));
}

/** 건축 팔레트: 선택 우측(자리 없으면 좌), 세로 중앙. */
export function anchoredBuildPalettePosition(input: {
  readonly selectionRect: OverlayRect;
  readonly popupSize: OverlaySize;
  readonly canvasSize: OverlaySize;
  readonly gap?: number;
  readonly padding?: number;
}): OverlayPoint {
  const gap = input.gap ?? SELECTION_OVERLAY_GAP_PX;
  const padding = input.padding ?? SELECTION_OVERLAY_PADDING_PX;
  const maxX = Math.max(padding, input.canvasSize.width - input.popupSize.width - padding);
  const maxY = Math.max(padding, input.canvasSize.height - input.popupSize.height - padding);
  const rightX = input.selectionRect.x + input.selectionRect.width + gap;
  const leftX = input.selectionRect.x - input.popupSize.width - gap;
  const preferredX = rightX + input.popupSize.width + padding <= input.canvasSize.width ? rightX : leftX;
  const centeredY = input.selectionRect.y + input.selectionRect.height / 2 - input.popupSize.height / 2;
  return {
    x: clampNumber(preferredX, padding, maxX),
    y: clampNumber(centeredY, padding, maxY),
  };
}

function overlapArea(a: OverlayRect, b: OverlayRect): number {
  const x = Math.max(0, Math.min(a.x + a.width, b.x + b.width) - Math.max(a.x, b.x));
  const y = Math.max(0, Math.min(a.y + a.height, b.y + b.height) - Math.max(a.y, b.y));
  return x * y;
}

/** 선택 액션 바: 선택 영역을 가리지 않고, 그 바로 아래(자리 없으면 위·옆)에 붙인다. */
export function anchoredSelectionChipsPosition(input: {
  readonly selectionRect: OverlayRect;
  readonly popupSize: OverlaySize;
  readonly canvasSize: OverlaySize;
  /** 우클릭 드래그 놓은 점(캔버스 내 좌표). 가로 정렬에만 쓰고, 영역 위에는 올리지 않는다. */
  readonly pointer?: OverlayPoint;
  readonly gap?: number;
  readonly padding?: number;
}): OverlayPoint {
  const gap = input.gap ?? SELECTION_OVERLAY_GAP_PX;
  const padding = input.padding ?? SELECTION_OVERLAY_PADDING_PX;
  const sel = input.selectionRect;
  const w = input.popupSize.width;
  const h = input.popupSize.height;
  const canvas = input.canvasSize;
  const maxX = Math.max(padding, canvas.width - w - padding);
  const maxY = Math.max(padding, canvas.height - h - padding);
  const clampX = (x: number) => clampNumber(x, padding, maxX);
  const clampY = (y: number) => clampNumber(y, padding, maxY);

  const px = input.pointer?.x;
  const py = input.pointer?.y;
  const hasPointer = typeof px === "number" && typeof py === "number";
  const baseX = hasPointer ? px - w / 2 : sel.x + sel.width / 2 - w / 2;
  const baseY = hasPointer ? py - h / 2 : sel.y + sel.height / 2 - h / 2;

  const fits = (point: OverlayPoint): boolean => {
    if (point.x < padding - 0.5 || point.y < padding - 0.5) return false;
    if (point.x + w > canvas.width - padding + 0.5) return false;
    if (point.y + h > canvas.height - padding + 0.5) return false;
    return overlapArea({ x: point.x, y: point.y, width: w, height: h }, sel) === 0;
  };

  // 아래 → 위 → 오른쪽 → 왼쪽. 축을 클램프해서 영역 위로 끌어오지 않는다.
  const candidates: readonly OverlayPoint[] = [
    { x: clampX(baseX), y: sel.y + sel.height + gap },
    { x: clampX(baseX), y: sel.y - h - gap },
    { x: sel.x + sel.width + gap, y: clampY(baseY) },
    { x: sel.x - w - gap, y: clampY(baseY) },
  ];
  const fitted = candidates.find(fits);
  if (fitted) return fitted;

  let best: OverlayPoint = { x: clampX(baseX), y: clampY(sel.y + sel.height + gap) };
  let bestOverlap = Number.POSITIVE_INFINITY;
  for (const raw of [
    { x: clampX(baseX), y: clampY(sel.y + sel.height + gap) },
    { x: clampX(baseX), y: clampY(sel.y - h - gap) },
    { x: clampX(sel.x + sel.width + gap), y: clampY(baseY) },
    { x: clampX(sel.x - w - gap), y: clampY(baseY) },
  ]) {
    const area = overlapArea({ x: raw.x, y: raw.y, width: w, height: h }, sel);
    if (area < bestOverlap) {
      bestOverlap = area;
      best = raw;
    }
  }
  return best;
}

