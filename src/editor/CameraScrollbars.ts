import { el } from "@/util/dom";
import { CAMERA_INSPECTION_PADDING, type CanvasRect } from "@/editor/cameraFocusViewport";
import { publishEditorCameraViewport } from "@/editor/editorCameraViewport";

type Area = { readonly canvas: CanvasRect; readonly unoccluded: CanvasRect; readonly worldView: CanvasRect; readonly zoom: number };

/** Track thickness in CSS pixels — the `--space-4` tracks in 05-canvas-statusbar.css. */
const TRACK_PX = 16;

/**
 * Native scroll chrome is a projection of the camera, never another viewport store.
 * The tracks are mounted on `.editor-layout`, outside `.canvas-area`.
 * A 16px `overflow-x: scroll` track inside that overflow-hidden column makes Chromium
 * leave the top 16 canvas pixels black for as long as the track stays there.
 */
export class CameraScrollbars {
  private readonly axes;
  private readonly mount;
  private readonly anchor;
  private zoom = 1;
  private projection = "";
  private boxKey = "";

  constructor(host: HTMLElement, panBy: (x: number, y: number) => void) {
    this.anchor = host;
    this.mount = host.closest<HTMLElement>(".editor-layout") ?? host.ownerDocument.body ?? host;
    this.axes = (["x", "y"] as const).map(axis => {
      const spacer = el("div", { attrs: { "aria-hidden": "true" } });
      const node = el("div", {
        class: `editor-camera-scroll editor-camera-scroll-${axis}`,
        attrs: { role: "region", tabindex: "0", "aria-label": axis === "x" ? "맵 가로 이동" : "맵 세로 이동" },
        dataset: { testid: `editor-camera-scroll-${axis}`, editorNavigationOwner: "true" },
        children: [spacer],
      });
      node.style.contain = "layout style";
      const entry = { axis, node, spacer, position: 0, layoutKey: "", boxKey: "", ratio: 1 };
      node.addEventListener("scroll", () => {
        const position = axis === "x" ? node.scrollLeft : node.scrollTop;
        const delta = (position - entry.position) / this.zoom / entry.ratio;
        entry.position = position;
        if (delta !== 0) panBy(axis === "x" ? delta : 0, axis === "y" ? delta : 0);
      });
      this.mount.append(node);
      return entry;
    });
  }

  /** Viewport box of the canvas host. Tracks are position:fixed, so the mount's offset does not matter. */
  private trackBox(): { x: number; y: number; width: number; height: number } {
    const box = this.anchor.getBoundingClientRect();
    return { x: box.left, y: box.top, width: box.width, height: box.height };
  }

  sync(area: Area, mapWidth: number, mapHeight: number, mapId?: string): void {
    const { canvas, unoccluded: view, worldView, zoom } = area;
    const projection = [mapId ?? "", mapWidth, mapHeight, canvas.x, canvas.y, canvas.width, canvas.height, view.x, view.y, view.width, view.height, worldView.x, worldView.y, zoom].join("|");
    if (projection === this.projection) return;
    this.projection = projection;
    this.zoom = zoom;
    publishEditorCameraViewport({
      ...(mapId ? { mapId } : {}),
      mapWidthPx: mapWidth,
      mapHeightPx: mapHeight,
      viewX: worldView.x + (view.x - canvas.x) / zoom,
      viewY: worldView.y + (view.y - canvas.y) / zoom,
      viewWidthPx: view.width / zoom,
      viewHeightPx: view.height / zoom,
      zoom,
      worldViewX: worldView.x,
      worldViewY: worldView.y,
      canvasX: canvas.x,
      canvasY: canvas.y,
    });
    // Measure the anchor box at most once per canvas-geometry change (never twice inside the x/y loop
    // after mutating styles, which forced two synchronous layouts on every pan pixel).
    const nextCanvasKey = `${canvas.x}|${canvas.y}|${canvas.width}|${canvas.height}`;
    let measuredBox: { x: number; y: number; width: number; height: number } | null = null;
    if (nextCanvasKey !== this.boxKey) {
      this.boxKey = nextCanvasKey;
      measuredBox = this.trackBox();
    }
    // Batch DOM reads before DOM writes across both axes so zoom/pan updates never interleave
    // spacer style writes with scrollLeft/scrollTop reads (which forced two layouts per sync).
    const plan = this.axes.map((entry) => {
      const horizontal = entry.axis === "x";
      const span = horizontal ? view.width : view.height;
      const mapSpan = horizontal ? mapWidth : mapHeight;
      const offset = horizontal ? view.x - canvas.x : view.y - canvas.y;
      const worldStart = horizontal ? worldView.x : worldView.y;
      const position = worldStart * zoom + offset + span / 2 + CAMERA_INSPECTION_PADDING;
      // The track belongs to the canvas edge, never the unobstructed edge. Measuring
      // it against the assistant teleported the vertical bar into mid-canvas the
      // moment the deck opened, and resized the horizontal one under the pointer.
      const track = horizontal ? canvas.width - TRACK_PX : canvas.height;
      const layoutKey = `${span}|${track}|${mapSpan}|${zoom}`;
      const layoutChanged = entry.layoutKey !== layoutKey;
      const boxChanged = measuredBox !== null || entry.boxKey !== nextCanvasKey;
      let skip = false;
      let nativePosition = 0;
      if (!layoutChanged && !boxChanged) {
        nativePosition = horizontal ? entry.node.scrollLeft : entry.node.scrollTop;
        // A native scroll notification may arrive after the next engine frame.
        // Never overwrite that input with the camera's previous position.
        if (nativePosition !== entry.position) skip = true;
      }
      return { entry, horizontal, span, mapSpan, position, track, layoutKey, layoutChanged, boxChanged, skip, nativePosition };
    });
    for (const item of plan) {
      if (item.skip) continue;
      const { entry, horizontal, span, mapSpan, track, layoutKey, layoutChanged, boxChanged } = item;
      if (boxChanged) {
        const box = measuredBox ?? this.trackBox();
        measuredBox = box;
        entry.boxKey = nextCanvasKey;
        Object.assign(entry.node.style, {
          position: "fixed",
          left: `${box.x + (horizontal ? 0 : box.width - TRACK_PX)}px`,
          // The horizontal track sits just under the canvas. Overlapping the canvas bottom
          // paints a black strip across the top of the WebGL buffer.
          top: `${box.y + (horizontal ? box.height : 0)}px`,
          width: horizontal ? `${Math.max(0, box.width - TRACK_PX)}px` : `${TRACK_PX}px`,
          height: horizontal ? `${TRACK_PX}px` : `${Math.max(0, box.height)}px`,
        });
      }
      if (layoutChanged) {
        entry.layoutKey = layoutKey;
        // The track now spans the canvas while the thumb must still report the
        // unobstructed span, so scale every metric by track/visible. Excluding the
        // corner keeps both ratios intact, exactly as the equal-span form did.
        const ratio = track / span;
        const content = (mapSpan * zoom + span + CAMERA_INSPECTION_PADDING * 2) * ratio;
        entry.spacer.style.width = horizontal ? `${content}px` : "1px";
        entry.spacer.style.height = horizontal ? "1px" : `${content}px`;
        // Native pixels are scaled by the track ratio; the handler reverses it below.
        entry.ratio = ratio;
        const ratioText = String(ratio);
        if (entry.node.dataset.trackRatio !== ratioText) entry.node.dataset.trackRatio = ratioText;
      }
    }
    for (const item of plan) {
      if (item.skip) continue;
      const { entry, horizontal, position, layoutChanged, boxChanged, nativePosition } = item;
      const nextScroll = position * entry.ratio;
      if (!layoutChanged && !boxChanged) {
        if (Math.abs(nativePosition - nextScroll) < 0.5) {
          entry.position = nativePosition;
          continue;
        }
        if (horizontal) {
          entry.node.scrollLeft = nextScroll;
          entry.position = entry.node.scrollLeft;
        } else {
          entry.node.scrollTop = nextScroll;
          entry.position = entry.node.scrollTop;
        }
        continue;
      }
      if (horizontal) {
        if (Math.abs(entry.node.scrollLeft - nextScroll) >= 0.5) entry.node.scrollLeft = nextScroll;
        entry.position = entry.node.scrollLeft;
      } else {
        if (Math.abs(entry.node.scrollTop - nextScroll) >= 0.5) entry.node.scrollTop = nextScroll;
        entry.position = entry.node.scrollTop;
      }
    }
  }

  destroy(): void { for (const { node } of this.axes) node.remove(); }
}
