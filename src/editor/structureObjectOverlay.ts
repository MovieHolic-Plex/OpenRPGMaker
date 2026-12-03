// editor/structureObjectOverlay.ts
// 고른 기물의 캔버스 표시(테두리 상자·막힌 칸)와 그 위에 뜨는 작은 동작 바.
//
// 막힌 칸은 기물 종류별 표가 아니라 **지금 맵의 통행 판정**(collision.isPassable)을 그대로 읽는다 —
// 칩셋 DB 에서 통행을 고치면 표시도 바로 따라간다. 기물이 실제로 그림을 둔 칸만 본다(빈 여백 제외).

import type Phaser from "phaser";
import "@/styles/shell/structure-object-bar.css";
import { structureKitUnitCells } from "@/editor/harnessSuggestion/structureKitModel";
import { buildSvgIcon, type SvgNodeSpec } from "@/editor/panels/tileToolbarIcons";
import { isPassable } from "@/project/collision";
import { paintTargetLayer } from "@/editor/tileActions";
import { blockedCellsInRect, structureRectOf } from "@/project/structureObjectEdit";
import type { GameMap, SectionStructureKitDef, StructurePlacement, TilesetDef } from "@/project/types";
import { el } from "@/util/dom";

const ACCENT = 0x1a6fe0;
const BLOCKED = 0xdc3c34;
/** 기물을 이루는 층: 바닥 타일 칸은 호박색, 상위 타일 칸은 보라 — 잔디(초록)·선택(파랑)·막힘(빨강)과 겹치지 않는 두 색. */
export const STRUCTURE_GROUND_COLOR = 0xe0a030;
export const STRUCTURE_UPPER_COLOR = 0x8b5cf6;

type Cell = { readonly x: number; readonly y: number };
/** 기물이 실제로 칠한 칸을 층별로 — 「기물은 바닥·상위 타일의 묶음」을 그대로 보인다. */
export interface StructureComposition {
  readonly lower: readonly Cell[];
  readonly upper: readonly Cell[];
}

export function structureObjectComposition(
  tileset: TilesetDef | undefined,
  placement: StructurePlacement,
  kit: SectionStructureKitDef | undefined,
): StructureComposition {
  const lower: Cell[] = [];
  const upper: Cell[] = [];
  if (kit) {
    const seen = new Set<string>();
    for (const cell of structureKitUnitCells(kit)) {
      const layer = paintTargetLayer(tileset, cell.layer as "lower" | "upper", cell.tile);
      const key = `${layer}:${cell.dx},${cell.dy}`;
      if (seen.has(key)) continue;
      seen.add(key);
      (layer === "lower" ? lower : upper).push({ x: placement.x + cell.dx, y: placement.y + cell.dy });
    }
    return { lower, upper };
  }
  const tiles = placement.tiles;
  if (!tiles) return { lower, upper };
  const mask = tiles.mask;
  for (let dy = 0; dy < placement.h; dy += 1) {
    for (let dx = 0; dx < placement.w; dx += 1) {
      const i = dy * placement.w + dx;
      if (mask && mask[i] !== 1) continue;
      if ((tiles.lower[i] ?? -1) >= 0 || (tiles.lowerOverlay?.[i] ?? -1) >= 0) {
        lower.push({ x: placement.x + dx, y: placement.y + dy });
      }
      if ((tiles.upper[i] ?? -1) >= 0 || (tiles.upperOverlay?.[i] ?? -1) >= 0) {
        upper.push({ x: placement.x + dx, y: placement.y + dy });
      }
    }
  }
  return { lower, upper };
}

/** 칸 묶음의 바깥 둘레만 긋는다(inset 만큼 안쪽으로) — 칸마다 테두리를 그리면 격자가 그림을 가린다. */
function strokeCellsPerimeter(g: Phaser.GameObjects.Graphics, cells: readonly Cell[], tileSize: number, inset: number): void {
  const keys = new Set(cells.map((cell) => `${cell.x},${cell.y}`));
  for (const cell of cells) {
    const x0 = cell.x * tileSize;
    const y0 = cell.y * tileSize;
    const x1 = x0 + tileSize;
    const y1 = y0 + tileSize;
    const up = !keys.has(`${cell.x},${cell.y - 1}`);
    const down = !keys.has(`${cell.x},${cell.y + 1}`);
    const left = !keys.has(`${cell.x - 1},${cell.y}`);
    const right = !keys.has(`${cell.x + 1},${cell.y}`);
    if (up) g.lineBetween(x0 + (left ? inset : 0), y0 + inset, x1 - (right ? inset : 0), y0 + inset);
    if (down) g.lineBetween(x0 + (left ? inset : 0), y1 - inset, x1 - (right ? inset : 0), y1 - inset);
    if (left) g.lineBetween(x0 + inset, y0 + (up ? inset : 0), x0 + inset, y1 - (down ? inset : 0));
    if (right) g.lineBetween(x1 - inset, y0 + (up ? inset : 0), x1 - inset, y1 - (down ? inset : 0));
  }
}

export function structureObjectBlockedCells(
  project: { readonly tilesets: Record<string, TilesetDef> },
  map: GameMap,
  placement: StructurePlacement,
  kit: SectionStructureKitDef | undefined,
): readonly { readonly x: number; readonly y: number }[] {
  const drawn = kit ? new Set(structureKitUnitCells(kit).map((cell) => `${cell.dx},${cell.dy}`)) : null;
  const mask = !kit ? placement.tiles?.mask : undefined;
  return blockedCellsInRect(structureRectOf(placement), (x, y) => {
    const dx = x - placement.x;
    const dy = y - placement.y;
    if (drawn && !drawn.has(`${dx},${dy}`)) return false;
    if (mask && mask[dy * placement.w + dx] !== 1) return false;
    return !isPassable(project, map, x, y);
  });
}

/** 비정형 조립 기물(tiles.mask에 빈 칸이 있음)이면 실제 차지 칸만 돌려준다. 직사각형이면 null. */
export function maskedCellsOf(placement: StructurePlacement, dx = 0, dy = 0): readonly Cell[] | null {
  const mask = placement.tiles?.mask;
  if (!mask || mask.length !== placement.w * placement.h) return null;
  const cells: Cell[] = [];
  for (let cy = 0; cy < placement.h; cy += 1) {
    for (let cx = 0; cx < placement.w; cx += 1) {
      if (mask[cy * placement.w + cx] === 1) {
        cells.push({ x: placement.x + dx + cx, y: placement.y + dy + cy });
      }
    }
  }
  if (cells.length === 0 || cells.length === placement.w * placement.h) return null;
  return cells;
}

/** 다각형 격자 칸 묶음의 볼록 바깥 꼭짓점(인접 4칸 중 정확히 1칸만 속한 격자점)을 돌려준다. */
export function polygonOuterCorners(cells: readonly Cell[]): readonly { readonly vx: number; readonly vy: number }[] {
  const keys = new Set(cells.map((cell) => `${cell.x},${cell.y}`));
  const seen = new Set<string>();
  const corners: { vx: number; vy: number }[] = [];
  for (const cell of cells) {
    for (const [vx, vy] of [
      [cell.x, cell.y],
      [cell.x + 1, cell.y],
      [cell.x, cell.y + 1],
      [cell.x + 1, cell.y + 1],
    ] as const) {
      const vkey = `${vx},${vy}`;
      if (seen.has(vkey)) continue;
      seen.add(vkey);
      const count =
        (keys.has(`${vx - 1},${vy - 1}`) ? 1 : 0)
        + (keys.has(`${vx},${vy - 1}`) ? 1 : 0)
        + (keys.has(`${vx - 1},${vy}`) ? 1 : 0)
        + (keys.has(`${vx},${vy}`) ? 1 : 0);
      if (count === 1) corners.push({ vx, vy });
    }
  }
  return corners;
}

/** 테두리 상자 + 모서리 손잡이 + 막힌 칸 빗금. 비정형 조립 기물(mask)은 빈 마당을 빼고 다각형 외곽선을 그린다. */
export function drawStructureObjectSelection(
  scene: Phaser.Scene,
  layer: Phaser.GameObjects.Container,
  input: {
    readonly placement: StructurePlacement;
    readonly blocked: readonly { readonly x: number; readonly y: number }[];
    readonly composition?: StructureComposition;
    readonly tileSize: number;
    readonly offset?: { readonly dx: number; readonly dy: number };
  },
): void {
  layer.removeAll(true);
  const { placement, tileSize } = input;
  const dx = input.offset?.dx ?? 0;
  const dy = input.offset?.dy ?? 0;
  const maskedCells = maskedCellsOf(placement, dx, dy);
  const g = scene.add.graphics();
  layer.add(g);
  // 막힌 칸: 옅은 붉은 빗금 + 영역 둘레선. 끄는 중에는 원래 자리 기준이라 숨긴다(옮긴 자리의 통행은 놓은 뒤 다시 읽는다).
  if (dx === 0 && dy === 0) {
    const step = Math.max(3, Math.round(tileSize / 4));
    const edge = Math.max(1, tileSize / 16);
    const fillAlpha = placement.tiles ? 0.05 : 0.1;
    const lineAlpha = placement.tiles ? 0.22 : 0.35;
    // 막힌 칸: 옅은 붉은 빗금만 — 둘레선은 층(바닥·상위) 표시가 쓴다.
    for (const cell of input.blocked) {
      const x = cell.x * tileSize;
      const y = cell.y * tileSize;
      g.fillStyle(BLOCKED, fillAlpha);
      g.fillRect(x, y, tileSize, tileSize);
      g.lineStyle(edge, BLOCKED, lineAlpha);
      for (let k = step; k < tileSize * 2; k += step) {
        g.lineBetween(x + Math.min(k, tileSize), y + Math.max(0, k - tileSize), x + Math.max(0, k - tileSize), y + Math.min(k, tileSize));
      }
    }
    // 이 기물이 어느 칸에 바닥 타일, 어느 칸에 상위 타일을 두었는지 — 가는 둘레선 두 색.
    // 비정형 인라인 조립 기물은 바깥 파란 다각형 윤곽으로 충분히 경계가 보이므로 내부 칸 노이즈를 생략한다.
    if (input.composition && !placement.tiles) {
      g.lineStyle(edge, STRUCTURE_GROUND_COLOR, 0.95);
      strokeCellsPerimeter(g, input.composition.lower, tileSize, edge * 1.5);
      g.lineStyle(edge, STRUCTURE_UPPER_COLOR, 0.95);
      strokeCellsPerimeter(g, input.composition.upper, tileSize, edge * 3.5);
    }
  }
  const line = Math.max(1, tileSize / 8);
  const handle = Math.max(3, tileSize / 3.5);
  if (maskedCells) {
    if (dx !== 0 || dy !== 0) {
      g.fillStyle(ACCENT, 0.14);
      for (const cell of maskedCells) {
        g.fillRect(cell.x * tileSize, cell.y * tileSize, tileSize, tileSize);
      }
    }
    g.lineStyle(line * 2.2, 0xffffff, 0.88);
    strokeCellsPerimeter(g, maskedCells, tileSize, 0);
    g.lineStyle(line, ACCENT, 1);
    strokeCellsPerimeter(g, maskedCells, tileSize, 0);
    for (const { vx, vy } of polygonOuterCorners(maskedCells)) {
      const hx = vx * tileSize;
      const hy = vy * tileSize;
      g.fillStyle(0xffffff, 1);
      g.fillRect(hx - handle / 2, hy - handle / 2, handle, handle);
      g.lineStyle(line, ACCENT, 1);
      g.strokeRect(hx - handle / 2, hy - handle / 2, handle, handle);
    }
    return;
  }
  const x = (placement.x + dx) * tileSize;
  const y = (placement.y + dy) * tileSize;
  const w = placement.w * tileSize;
  const h = placement.h * tileSize;
  // 바깥 흰 선이 어두운 타일 위에서도 파란 테두리를 떼어 낸다.
  g.lineStyle(line * 2.2, 0xffffff, 0.85);
  g.strokeRect(x, y, w, h);
  g.lineStyle(line, ACCENT, 1);
  g.strokeRect(x, y, w, h);
  if (dx !== 0 || dy !== 0) {
    g.fillStyle(ACCENT, 0.1);
    g.fillRect(x, y, w, h);
  }
  for (const [hx, hy] of [[x, y], [x + w, y], [x, y + h], [x + w, y + h]] as const) {
    g.fillStyle(0xffffff, 1);
    g.fillRect(hx - handle / 2, hy - handle / 2, handle, handle);
    g.lineStyle(line, ACCENT, 1);
    g.strokeRect(hx - handle / 2, hy - handle / 2, handle, handle);
  }
}

export type StructureObjectAction = "edit" | "duplicate" | "flip" | "front" | "back" | "unpack" | "delete";

const ICONS: Record<StructureObjectAction, readonly SvgNodeSpec[]> = {
  edit: [
    { tag: "path", attrs: { d: "M4 6h14M4 11h14M4 16h14" } },
    { tag: "circle", attrs: { cx: "8", cy: "6", r: "1.8" } },
    { tag: "circle", attrs: { cx: "14", cy: "11", r: "1.8" } },
    { tag: "circle", attrs: { cx: "10", cy: "16", r: "1.8" } },
  ],
  duplicate: [
    { tag: "rect", attrs: { x: "7.5", y: "7.5", width: "11", height: "11", rx: "2" } },
    { tag: "path", attrs: { d: "M14.5 7.5V5a1 1 0 0 0-1-1H5a1 1 0 0 0-1 1v8.5a1 1 0 0 0 1 1h2.5" } },
  ],
  flip: [
    { tag: "path", attrs: { d: "M11 3v16", "stroke-dasharray": "2 2.5" } },
    { tag: "path", attrs: { d: "M8 7L3 16h5zM14 7l5 9h-5z" } },
  ],
  front: [
    { tag: "rect", attrs: { x: "8", y: "8", width: "10", height: "10", rx: "1.5" } },
    { tag: "path", attrs: { d: "M14 4.5V4H4v10h.5" } },
  ],
  back: [
    { tag: "rect", attrs: { x: "4", y: "4", width: "10", height: "10", rx: "1.5" } },
    { tag: "path", attrs: { d: "M17.5 8h.5v10H8v-.5" } },
  ],
  unpack: [
    { tag: "rect", attrs: { x: "4", y: "4", width: "6", height: "6", rx: "1" } },
    { tag: "rect", attrs: { x: "12", y: "4", width: "6", height: "6", rx: "1" } },
    { tag: "rect", attrs: { x: "4", y: "12", width: "6", height: "6", rx: "1" } },
    { tag: "rect", attrs: { x: "12", y: "12", width: "6", height: "6", rx: "1" } },
  ],
  delete: [
    { tag: "path", attrs: { d: "M4 6.5h14M9.5 10v5.5M12.5 10v5.5M5.8 6.5l1 12h8.4l1-12M8.5 6.5V4h5v2.5" } },
  ],
};

const LABELS: Record<StructureObjectAction, string> = {
  edit: "기물 편집",
  duplicate: "복제",
  flip: "뒤집기",
  front: "앞으로",
  back: "뒤로",
  unpack: "타일로 풀기",
  delete: "삭제",
};

const TITLES: Record<StructureObjectAction, string> = {
  edit: "기물 편집 (통행 ○/✕/★ · 층 · 카운터 · 기능 지점 · AI 변형)",
  duplicate: "같은 기물을 바로 옆에 하나 더 놓기 (Ctrl+D)",
  flip: "좌우 뒤집기",
  front: "겹친 기물보다 앞(위)에 그리기",
  back: "겹친 기물보다 뒤(아래)에 그리기",
  unpack: "기물 묶음을 풀어 칸마다 고칠 수 있는 타일로 남기기",
  delete: "기물 지우기 — 놓기 전 바닥으로 되돌립니다 (Delete)",
};

export interface StructureObjectBarState {
  readonly placementId: string;
  readonly label: string;
  /** 앞/뒤로 보낼 겹친 기물이 있는가 — 없으면 단추를 끈다. */
  readonly canFront: boolean;
  readonly canBack: boolean;
  /** 원본 기물 정의가 있는가 — 없으면 옮기기·복제·앞뒤가 안 된다. */
  readonly hasKit: boolean;
  /** 이 기물을 이루는 바닥·상위 타일 칸 수 — 이름 옆에 작게 보인다. */
  readonly groundCells: number;
  readonly upperCells: number;
}

type ScreenRect = { readonly left: number; readonly top: number; readonly width: number; readonly height: number };

function overlapArea(a: ScreenRect, b: ScreenRect): number {
  const w = Math.min(a.left + a.width, b.left + b.width) - Math.max(a.left, b.left);
  const h = Math.min(a.top + a.height, b.top + b.height) - Math.max(a.top, b.top);
  return w > 0 && h > 0 ? w * h : 0;
}

/** 바 위 짧은 이름 — 끝의 괄호 설명(「정원 정문 (돌기둥·열린 쇠문)」의 괄호)은 툴팁에만 남긴다. */
export function structureShortName(label: string): string {
  return label.replace(/\s*[(（][^()（）]*[)）]\s*$/, "").trim() || label;
}

/** 「바닥 6칸 · 상위 14칸」 — 이름 툴팁의 구성 한 줄(캔버스 호박/보라 둘레선과 같은 말). */
export function structureCompositionText(groundCells: number, upperCells: number): string {
  const parts = [groundCells > 0 ? `바닥 ${groundCells}칸` : "", upperCells > 0 ? `상위 ${upperCells}칸` : ""].filter(Boolean);
  return parts.join(" · ");
}

/**
 * 동작 바 자리. 후보: 상자 위·아래(가운데·왼끝·오른끝 맞춤과 캔버스 폭을 훑는 가로 자리), 상자 왼쪽·오른쪽,
 * 그리고 HUD(줌 컨트롤·AI 입력창 등 `hardAvoid`) 바로 위 줄.
 * 점수 = HUD 덮음 ×16 + 자기 상자 덮음 ×4 + 다른 기물 덮음 ×1.
 * 하나도 안 덮는 자리가 있으면 그중 「위 가운데」에 가장 가까운 곳, 없으면 덮는 넓이가 가장 작은 곳. 모든 좌표는 뷰포트 px.
 */
export function structureBarPosition(
  bar: { readonly width: number; readonly height: number },
  anchor: ScreenRect,
  canvas: ScreenRect,
  avoid: readonly ScreenRect[],
  hardAvoid: readonly ScreenRect[] = [],
): { left: number; top: number } {
  const { width, height } = bar;
  const gap = 8;
  const clampLeft = (value: number): number => Math.round(Math.max(canvas.left + 6, Math.min(value, canvas.left + canvas.width - width - 6)));
  const clampTop = (value: number): number => Math.round(Math.max(canvas.top + 6, Math.min(value, canvas.top + canvas.height - height - 6)));
  const visLeft = Math.max(canvas.left, anchor.left);
  const visRight = Math.min(canvas.left + canvas.width, anchor.left + anchor.width);
  const visTop = Math.max(canvas.top, anchor.top);
  const visBottom = Math.min(canvas.top + canvas.height, anchor.top + anchor.height);
  const visW = Math.max(1, visRight - visLeft);
  const visH = Math.max(1, visBottom - visTop);
  const centered = visLeft + visW / 2 - width / 2;
  const preferred = { left: clampLeft(centered), top: clampTop(visTop - gap - height) };
  const lefts = new Set<number>([centered, anchor.left, anchor.left + anchor.width - width, visLeft, visRight - width]);
  for (let x = canvas.left; x <= canvas.left + canvas.width - width; x += 24) lefts.add(x);
  const tops = new Set<number>([
    anchor.top - gap - height,
    anchor.top + anchor.height + gap,
    visTop - gap - height,
    visBottom + gap,
  ]);
  for (const hud of hardAvoid) {
    tops.add(hud.top - gap - height);
  }
  const candidates: { left: number; top: number }[] = [];
  for (const top of tops) {
    for (const x of lefts) candidates.push({ left: clampLeft(x), top: clampTop(top) });
  }
  for (const x of [anchor.left - gap - width, anchor.left + anchor.width + gap, visLeft - gap - width]) {
    for (const y of [anchor.top, anchor.top + anchor.height / 2 - height / 2, anchor.top + anchor.height - height, visTop, visTop + visH / 2 - height / 2]) {
      candidates.push({ left: clampLeft(x), top: clampTop(y) });
    }
  }
  let best = preferred;
  let bestCost = Number.POSITIVE_INFINITY;
  let bestDistance = Number.POSITIVE_INFINITY;
  for (const candidate of candidates) {
    const rect = { ...candidate, width, height };
    const hudCost = hardAvoid.reduce((sum, hud) => sum + overlapArea(rect, hud), 0) * 16;
    const cost = hudCost + overlapArea(rect, anchor) * 4 + avoid.reduce((sum, other) => sum + overlapArea(rect, other), 0);
    const distance = Math.hypot(candidate.left - preferred.left, candidate.top - preferred.top);
    if (cost < bestCost || (cost === bestCost && distance < bestDistance)) {
      best = candidate;
      bestCost = cost;
      bestDistance = distance;
    }
  }
  return best;
}

/** 고른 기물 위에 뜨는 동작 바. 노드는 한 번 만들고 상태·자리만 고쳐 쓴다. */
export class StructureObjectActionBar {
  private root: HTMLElement | null = null;
  private title: HTMLElement | null = null;
  private buttons = new Map<StructureObjectAction, HTMLButtonElement>();
  private key = "";

  constructor(private readonly onAction: (action: StructureObjectAction, placementId: string) => void) {}

  element(): HTMLElement | null {
    return this.root;
  }

  private build(): HTMLElement {
    const title = el("span", { class: "structure-object-bar-name", attrs: { translate: "no" } });
    const root = el("div", {
      class: "structure-object-bar",
      attrs: { role: "toolbar", "aria-label": "기물 동작" },
      dataset: { testid: "structure-object-bar" },
    });
    // 짧은 이름 + 아이콘 단추만 — 글자 이름표·구성 수는 그리지 않는다(구성은 이름 툴팁에, 캔버스에는 호박/보라 둘레선).
    root.append(title, el("span", { class: "structure-object-bar-sep", attrs: { "aria-hidden": "true" } }));
    const order: readonly (StructureObjectAction | "|")[] = ["edit", "|", "duplicate", "flip", "front", "back", "|", "unpack", "|", "delete"];
    for (const action of order) {
      if (action === "|") {
        root.append(el("span", { class: "structure-object-bar-sep", attrs: { "aria-hidden": "true" } }));
        continue;
      }
      const button = el("button", {
        class: `structure-object-bar-btn${action === "delete" ? " is-danger" : ""}`,
        attrs: { type: "button", title: TITLES[action], "aria-label": LABELS[action] },
        dataset: { testid: `structure-object-${action}` },
        on: {
          click: (event: Event) => {
            event.stopPropagation();
            const id = root.dataset.placementId;
            if (id && !(event.currentTarget as HTMLButtonElement).disabled) this.onAction(action, id);
          },
        },
      }) as HTMLButtonElement;
      button.prepend(buildSvgIcon(ICONS[action]));
      // 캔버스 제스처로 새지 않게 — 바를 누른 것이 맵 클릭(선택 해제)으로 읽히면 안 된다.
      button.addEventListener("pointerdown", (event) => event.stopPropagation());
      this.buttons.set(action, button);
      root.append(button);
    }
    root.addEventListener("pointerdown", (event) => event.stopPropagation());
    this.title = title;
    return root;
  }

  /**
   * 자리: 상자 위 가운데. 위에 자리가 없으면 아래로 내린다. 좌우는 캔버스 안으로 당긴다.
   * anchor·canvas 는 뷰포트 좌표(px).
   */
  sync(
    host: HTMLElement,
    state: StructureObjectBarState,
    anchor: ScreenRect,
    canvas: ScreenRect,
    /** 피해야 할 다른 기물의 화면 사각형 — 위·아래 중 덜 가리는 쪽에 선다. */
    avoid: readonly ScreenRect[] = [],
    /** 줌 바·AI 프롬프트 등 절대 덮으면 안 되는 캔버스 HUD 사각형. */
    hardAvoid: readonly ScreenRect[] = [],
  ): void {
    if (!this.root || !this.root.isConnected || this.root.parentElement !== host) {
      this.root?.remove();
      this.root = this.build();
      this.key = "";
      host.append(this.root);
    }
    const root = this.root;
    const key = `${state.placementId}|${state.label}|${state.canFront}|${state.canBack}|${state.hasKit}|${state.groundCells}|${state.upperCells}`;
    if (key !== this.key) {
      this.key = key;
      root.dataset.placementId = state.placementId;
      if (this.title) {
        this.title.textContent = structureShortName(state.label);
        const composition = structureCompositionText(state.groundCells, state.upperCells);
        this.title.title = composition ? `${state.label}\n${composition}` : state.label;
        root.dataset.groundCells = String(state.groundCells);
        root.dataset.upperCells = String(state.upperCells);
      }
      const setDisabled = (action: StructureObjectAction, disabled: boolean, reason?: string): void => {
        const button = this.buttons.get(action);
        if (!button) return;
        button.disabled = disabled;
        button.title = disabled && reason ? `${TITLES[action]} — ${reason}` : TITLES[action];
      };
      setDisabled("edit", !state.hasKit, "원본 기물 정의가 없습니다");
      setDisabled("duplicate", !state.hasKit, "원본 기물 정의가 없습니다");
      // 칩셋 타일에는 좌우 반전 그림이 없다(타일 번호만 저장한다). 반전 그림이 생기기 전까지는 끈 채로 이유를 보인다.
      setDisabled("flip", true, "이 칩셋에는 좌우 반전 그림이 없어 아직 뒤집을 수 없습니다");
      setDisabled("front", !state.hasKit || !state.canFront, state.hasKit ? "위에 겹친 기물이 없습니다" : "원본 기물 정의가 없습니다");
      setDisabled("back", !state.hasKit || !state.canBack, state.hasKit ? "아래에 겹친 기물이 없습니다" : "원본 기물 정의가 없습니다");
    }
    const width = root.offsetWidth || 240;
    const height = root.offsetHeight || 34;
    const { left, top } = structureBarPosition({ width, height }, anchor, canvas, avoid, hardAvoid);
    const nextLeft = `${left}px`;
    const nextTop = `${top}px`;
    if (root.style.left !== nextLeft) root.style.left = nextLeft;
    if (root.style.top !== nextTop) root.style.top = nextTop;
  }

  clear(): void {
    this.root?.remove();
    this.root = null;
    this.title = null;
    this.buttons.clear();
    this.key = "";
  }
}
