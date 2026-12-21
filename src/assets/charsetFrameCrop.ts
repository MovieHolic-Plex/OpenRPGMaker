import {
  CHARSET_DIRECTIONS,
  CHARSET_FRAME_HEIGHT,
  CHARSET_FRAME_WIDTH,
  CHARSET_SHEET_COLUMNS,
  CHARSET_SHEET_ROWS,
  charsetFrameIndex,
  type CharsetDirection,
  type CharsetFrameSelection,
} from "@/assets/easyrpgRtp";
import { applyTransparentColorKeyBackground } from "@/assets/transparentColorKeyBackground";

/**
 * 캐릭터 그림(charset) 시트에서 프레임 한 칸을 요소에 픽셀 단위로 정확히 맞춘다.
 *
 * 두 가지를 못박기 때문에 이 헬퍼를 거치지 않는 크롭을 만들면 안 된다:
 *  - `box-sizing: content-box` — 전역 리셋이 border-box 라서 인라인 크기를 그대로 두면
 *    테두리만큼 패딩 박스(=배경 배치 영역)가 줄어 프레임 오른쪽·아래가 잘린다.
 *  - `background-clip: padding-box` — 배경 배치 영역은 패딩 박스인데 그리는 범위 기본값은
 *    테두리 박스라, 테두리 아래로 **이웃 프레임 픽셀**이 드러난다. Monster3(몬스터 3)처럼
 *    셀 경계에 불투명 픽셀이 닿는 시트에서 프레임 위에 위 행 프레임의 하단이 보였다.
 */
/**
 * 보이는 칸만 시트를 읽고 색상 키를 뺀다. 같은 경로의 칸은 `transparentColorKeyDataUrl` 캐시를 공유한다.
 * 테스트 DOM 은 관찰자가 없거나 전부 교차로 알려 주므로 바로 그린다.
 */
export type CharsetSheetGrid = {
  /** 시트 전체 가로 셀 수 (표준 8인 시트 = 12, 단독 $single 시트 = 3). */
  readonly columns: number;
  /** 시트 전체 세로 셀 수 (표준 8인 시트 = 8, 단독 $single 시트 = 1 | 2 | 4). */
  readonly rows: number;
  /** 방향별 물리 행 인덱스(0-based). 생략 시 rows=1→0, rows=2→right/down:0·left/up:1, rows=4→RM2000 표준. */
  readonly directionRows?: Readonly<Record<CharsetDirection, number>>;
};

export type CharsetCellDimensions = {
  readonly cellWidth?: number;
  readonly cellHeight?: number;
  readonly sheetGrid?: CharsetSheetGrid;
};

/**
 * 표준 8인(12×8) 시트와 단독 `$single`(3×1·3×2·3×4) 멀티타일 시트 모두에서
 * 논리 선택(`characterIndex`, `direction`, `pattern`)을 실제 시트의 물리 `(column, row)` 셀 좌표로 해석한다.
 */
export function resolveCharsetSheetCoords(
  selection: CharsetFrameSelection,
  sheetGrid?: CharsetSheetGrid,
): { readonly column: number; readonly row: number; readonly columns: number; readonly rows: number } {
  if (!sheetGrid) {
    const frameIndex = charsetFrameIndex(selection);
    return {
      column: frameIndex % CHARSET_SHEET_COLUMNS,
      row: Math.floor(frameIndex / CHARSET_SHEET_COLUMNS),
      columns: CHARSET_SHEET_COLUMNS,
      rows: CHARSET_SHEET_ROWS,
    };
  }
  const columns = Math.max(1, Math.trunc(sheetGrid.columns));
  const rows = Math.max(1, Math.trunc(sheetGrid.rows));
  const pattern = Math.max(0, Math.min(2, Math.trunc(selection.pattern)));

  // 단독($single) 시트: 가로 3칸 이내(3×1 정면 · 3×2 좌우 · 3×4 전방향)
  if (columns <= 3) {
    const col = pattern % columns;
    const explicitRow = sheetGrid.directionRows?.[selection.direction];
    let row: number;
    if (typeof explicitRow === "number" && Number.isFinite(explicitRow)) {
      row = Math.max(0, Math.min(rows - 1, Math.trunc(explicitRow)));
    } else if (rows === 1) {
      row = 0;
    } else if (rows === 2) {
      row = selection.direction === "left" || selection.direction === "up" ? 1 : 0;
    } else {
      const dirIdx = CHARSET_DIRECTIONS.indexOf(selection.direction);
      row = Math.max(0, Math.min(rows - 1, dirIdx >= 0 ? dirIdx : 0));
    }
    return { column: col, row, columns, rows };
  }

  // 비표준 다중 슬롯 시트 폴백
  const frameIndex = charsetFrameIndex(selection);
  return {
    column: Math.min(columns - 1, frameIndex % CHARSET_SHEET_COLUMNS),
    row: Math.min(rows - 1, Math.floor(frameIndex / CHARSET_SHEET_COLUMNS)),
    columns,
    rows,
  };
}

export function applyCharsetFrameCropWhenVisible(
  target: HTMLElement,
  imagePath: string,
  selection: CharsetFrameSelection,
  scale = 1,
  root?: Element | null,
  cellSize?: CharsetCellDimensions,
): void {
  const cellW = cellSize?.cellWidth ?? CHARSET_FRAME_WIDTH;
  const cellH = cellSize?.cellHeight ?? CHARSET_FRAME_HEIGHT;
  target.style.boxSizing = "content-box";
  target.style.backgroundClip = "padding-box";
  target.style.width = `${cellW * scale}px`;
  target.style.height = `${cellH * scale}px`;
  const paint = (): void => applyCharsetFrameCrop(target, imagePath, selection, scale, cellSize);
  const testDom = typeof navigator !== "undefined" && /happy-?dom|jsdom/i.test(navigator.userAgent);
  if (testDom || typeof IntersectionObserver !== "function") {
    paint();
    return;
  }
  const arm = (): void => {
    if (!target.isConnected) {
      paint();
      return;
    }
    const observer = new IntersectionObserver((entries) => {
      if (!entries.some((entry) => entry.isIntersecting)) return;
      observer.disconnect();
      paint();
    }, { root: root ?? null });
    observer.observe(target);
  };
  if (typeof queueMicrotask === "function") queueMicrotask(arm);
  else arm();
}

export function applyCharsetFrameCrop(
  target: HTMLElement,
  imagePath: string,
  selection: CharsetFrameSelection,
  scale = 1,
  cellSize?: CharsetCellDimensions,
): void {
  const cellW = cellSize?.cellWidth ?? CHARSET_FRAME_WIDTH;
  const cellH = cellSize?.cellHeight ?? CHARSET_FRAME_HEIGHT;
  const coords = resolveCharsetSheetCoords(selection, cellSize?.sheetGrid);
  target.style.boxSizing = "content-box";
  target.style.backgroundClip = "padding-box";
  target.style.backgroundRepeat = "no-repeat";
  target.style.width = `${cellW * scale}px`;
  target.style.height = `${cellH * scale}px`;
  applyTransparentColorKeyBackground(target, imagePath);
  target.style.backgroundSize = `${coords.columns * cellW * scale}px ${
    coords.rows * cellH * scale
  }px`;
  target.style.backgroundPosition = `-${coords.column * cellW * scale}px -${coords.row * cellH * scale}px`;
}

/** 같은 시트의 다른 프레임 배경 위치 — 걷기 애니메이션 CSS 변수에 넣는 값. */
export function charsetFrameCropPosition(
  selection: CharsetFrameSelection,
  scale = 1,
  cellSize?: CharsetCellDimensions,
): string {
  const cellW = cellSize?.cellWidth ?? CHARSET_FRAME_WIDTH;
  const cellH = cellSize?.cellHeight ?? CHARSET_FRAME_HEIGHT;
  const coords = resolveCharsetSheetCoords(selection, cellSize?.sheetGrid);
  return `-${coords.column * cellW * scale}px -${coords.row * cellH * scale}px`;
}
