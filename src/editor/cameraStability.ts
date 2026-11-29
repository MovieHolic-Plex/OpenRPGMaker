// Phaser 3.90 scales around the viewport center: centerOn sets scroll = center - size/2.
// Zoom changes the visible span, not this inverse.

export interface CameraViewport {
  readonly scrollX: number;
  readonly scrollY: number;
  readonly width: number;
  readonly height: number;
  readonly zoom: number;
}

export interface EditorCameraCenterInput {
  readonly mapWidthPx: number;
  readonly mapHeightPx: number;
  readonly previousCenter: { readonly x: number; readonly y: number } | null;
  /** 같은 맵에서 줌·크기만 바뀐 경우 true. 맵 전환이면 false 로 한가운데에 둔다. */
  readonly preserveLookAt: boolean;
  readonly devFocusWorld: { readonly x: number; readonly y: number } | null;
}

/**
 * 레이아웃이 캔버스 상자를 바꿀 때, 같은 월드 점이 같은 화면 픽셀에 남도록 더할 스크롤.
 * Phaser 는 줌을 카메라 중심 기준으로 적용한다. 폭만 바뀌어도 중심이 움직이므로
 * 왼쪽 모서리 이동과 폭 변화를 같이 넣어야 한다. 줌 1 에서는 폭 항이 0 이다.
 */
export function screenStableScrollDelta(input: {
  readonly previousX: number;
  readonly previousY: number;
  readonly previousWidth: number;
  readonly previousHeight: number;
  readonly nextX: number;
  readonly nextY: number;
  readonly nextWidth: number;
  readonly nextHeight: number;
  readonly zoom: number;
}): { dx: number; dy: number } {
  const zoom = input.zoom > 0 && Number.isFinite(input.zoom) ? input.zoom : 1;
  const orbit = 1 - 1 / zoom;
  return {
    dx: (input.nextX - input.previousX) / zoom - ((input.nextWidth - input.previousWidth) / 2) * orbit,
    dy: (input.nextY - input.previousY) / zoom - ((input.nextHeight - input.previousHeight) / 2) * orbit,
  };
}

/** Inverse of Phaser Camera.centerOn, including before the next preRender. */
export function viewportCenterWorld(view: CameraViewport): { x: number; y: number } {
  return {
    x: view.scrollX + view.width / 2,
    y: view.scrollY + view.height / 2,
  };
}

/**
 * 편집 카메라를 다시 세울 때 바라볼 월드 점.
 * 줌만 바뀌면(조수가 fit 줌을 제안하거나 사용자가 +/- 를 누른 경우) 맵 한가운데로
 * 붙이지 않는다 — 그 스냅이 프로그램 팬의 출발점이 되어 "중앙으로 튕긴 뒤 슬라이드"가 된다.
 */
export function planEditorCameraCenter(input: EditorCameraCenterInput): { x: number; y: number } {
  if (input.devFocusWorld) return { x: input.devFocusWorld.x, y: input.devFocusWorld.y };
  if (input.preserveLookAt && input.previousCenter) {
    return { x: input.previousCenter.x, y: input.previousCenter.y };
  }
  return { x: input.mapWidthPx / 2, y: input.mapHeightPx / 2 };
}
