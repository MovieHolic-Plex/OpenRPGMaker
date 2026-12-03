/**
 * 필드 위 전투(system.battlePresentation === "onField", 크로노 트리거식).
 *
 * 전투가 전환 연출 없이 **지금 보이는 필드 위에서** 벌어진다:
 *   - 배경은 필드 스냅샷을 게임 캔버스와 같은 화면 사각형에 1:1 로 깐다(확대·자르기 없음).
 *   - 적은 전투를 건 심볼 이벤트의 발밑 화면 좌표에, 아군은 주인공·동료 스프라이트의 발밑 화면 좌표에 선다.
 *   - 스냅샷에 같은 캐릭터가 두 번 찍히지 않게, 찍기 전에 필드의 해당 스프라이트를 투명하게 하고 끝나면 되돌린다.
 *   - 전투는 플레이어를 옮기지 않는다 — 끝나면 같은 칸·같은 방향 그대로다.
 *
 * 좌표는 **캔버스 비율(0..1)** 로 넘긴다. 전투 DOM 이 매 동기화마다 캔버스와 배틀러 그룹의 화면 사각형을 재서
 * 저작 좌표(0..320 × 0..160)로 바꾼다 — 창 크기·레터박스가 달라도 같은 자리에 선다(battleDom.ts).
 */
import type Phaser from "phaser";
import type { BattleTransition } from "@/player/battleTransition";
import { CHARACTER_FOOTPRINT_AXIS_MAX } from "@/project/footprint";

/** 캔버스 비율 좌표. fx/fy = 캔버스 왼쪽 위 기준 0..1, 발끝(스프라이트 원점 0.5,1). */
export interface OnFieldPoint {
  readonly fx: number;
  readonly fy: number;
}

export interface OnFieldAnchorOptions {
  /** 보행 가능 타일 판정(주면 파티 발도 산개가 벽·물·장애물을 피한다). */
  readonly canStandTile?: (tileX: number, tileY: number) => boolean;
  /** 주인공이 서 있는 타일 좌표(canStandTile 과 짝). */
  readonly originTile?: { readonly x: number; readonly y: number };
  /** 심볼 이벤트 발자국 높이(칸). displayHeight 가 없는 환경에서도 3×3·3×9·10×10 원형 크기를 보존한다. */
  readonly enemyFootprintHeight?: number;
}

export interface OnFieldAnchors {
  /** 좌표의 기준 — 게임 캔버스 엘리먼트. */
  readonly canvas: HTMLElement;
  /** 적 무리의 중심(심볼 이벤트 발밑). 심볼이 없으면 주인공 정면 3칸. */
  readonly enemy: OnFieldPoint;
  /** 파티 순서대로 주인공·동료의 발밑. */
  readonly party: readonly OnFieldPoint[];
  /** 한 타일의 캔버스 비율 크기 — 여러 마리 적을 한 칸 간격으로 벌린다. */
  readonly tileFx: number;
  readonly tileFy: number;
  /** 주인공 등 뒤 방향의 한 칸 걸음(캔버스 비율) — 동료 스프라이트가 없는 파티원이 서는 줄. */
  readonly behindFx?: number;
  readonly behindFy?: number;
  /** 필드 심볼의 실제 세로 타일 체급(3×3=3, 3×9=9, 10×10=10). 미지정이면 기본 1.5칸. */
  readonly enemySpriteTiles?: number;
  /** 보행 가능 타일 검증기 + 기준점(산개 시 벽·장애물 회피). */
  readonly canStandTile?: (tileX: number, tileY: number) => boolean;
  readonly originTile?: { readonly x: number; readonly y: number };
  readonly facing?: "down" | "left" | "right" | "up";
}

/** 적 트룹 좌표(0..320 × 0..160 전투장 단위) → 필드 칸: 24단위 = 한 칸. 트룹의 적 간격(보통 40~60단위)이 필드에서 2칸 안팎으로 벌어진다. */
export const ON_FIELD_UNITS_PER_TILE = 24;

type FieldSprite = Pick<Phaser.GameObjects.Sprite, "x" | "y" | "alpha" | "setAlpha" | "active"> & {
  readonly displayHeight?: number;
  readonly height?: number;
};

export interface OnFieldScene {
  readonly player?: FieldSprite;
  readonly eventSprites?: ReadonlyMap<string, FieldSprite>;
  readonly followerSprites?: ReadonlyMap<string, FieldSprite>;
  readonly cameras?: { readonly main?: { readonly worldView: { readonly x: number; readonly y: number; readonly width: number; readonly height: number } } };
  readonly facing?: "down" | "left" | "right" | "up";
  readonly map?: { readonly tileSize?: number };
}

const FACING_STEP: Readonly<Record<"down" | "left" | "right" | "up", readonly [number, number]>> = {
  down: [0, 1], up: [0, -1], left: [-1, 0], right: [1, 0],
};

/** 심볼 이벤트가 없을 때 적이 서는 거리(칸) — 주인공 정면. */
const FALLBACK_ENEMY_TILES = 3;

/** 라이브 Phaser 캔버스가 전투 호스트(playStage) 안에 살아 있으면 정지 스냅샷 없이 투명 무대로 직결한다. */
export function isLiveOnFieldCanvas(host: HTMLElement | null | undefined, canvas: HTMLElement | null | undefined): boolean {
  return Boolean(host && canvas && host.contains(canvas));
}

function measureEnemySpriteTiles(owner: FieldSprite | undefined, tileSize: number, fallbackTiles?: number): number | undefined {
  const pxHeight = owner?.displayHeight ?? owner?.height;
  const fromSprite = typeof pxHeight === "number" && pxHeight > 0 && tileSize > 0 ? pxHeight / tileSize : undefined;
  const raw = Math.max(fromSprite ?? 0, fallbackTiles ?? 0);
  if (!(raw > 0)) return undefined;
  return Math.max(1.5, Math.min(CHARACTER_FOOTPRINT_AXIS_MAX, Number(raw.toFixed(2))));
}

export function computeOnFieldAnchors(
  scene: OnFieldScene,
  canvas: HTMLElement | undefined,
  ownerEventId: string | undefined,
  tileSize: number,
  options?: OnFieldAnchorOptions,
): OnFieldAnchors | undefined {
  const view = scene.cameras?.main?.worldView;
  const player = scene.player;
  if (!canvas || !view || !player || view.width <= 0 || view.height <= 0) return undefined;
  const toPoint = (x: number, y: number): OnFieldPoint => ({ fx: (x - view.x) / view.width, fy: (y - view.y) / view.height });
  const owner = ownerEventId ? scene.eventSprites?.get(ownerEventId) : undefined;
  const [dx, dy] = FACING_STEP[scene.facing ?? "down"];
  const enemy = owner
    ? toPoint(owner.x, owner.y)
    : toPoint(player.x + dx * tileSize * FALLBACK_ENEMY_TILES, player.y + dy * tileSize * FALLBACK_ENEMY_TILES);
  const party = [toPoint(player.x, player.y), ...[...(scene.followerSprites?.values() ?? [])].map((sprite) => toPoint(sprite.x, sprite.y))];
  const tileFx = tileSize / view.width, tileFy = tileSize / view.height;
  const enemySpriteTiles = measureEnemySpriteTiles(owner, tileSize, options?.enemyFootprintHeight);
  return {
    canvas,
    enemy,
    party,
    tileFx,
    tileFy,
    behindFx: -dx * tileFx,
    behindFy: -dy * tileFy,
    ...(enemySpriteTiles !== undefined ? { enemySpriteTiles } : {}),
    ...(options?.canStandTile ? { canStandTile: options.canStandTile } : {}),
    ...(options?.originTile ? { originTile: options.originTile, facing: scene.facing ?? "down" } : {}),
  };
}

/**
 * 전투 동안 필드의 주인공·동료·심볼 스프라이트를 투명하게 한다. 전투 DOM 이 같은 자리에 배틀러를 세우므로
 * 스냅샷과 살아 있는 캔버스에 두 번 보이지 않게 한다. visible 이 아니라 alpha 를 쓴다 — 주인공 visible 은
 * 매 프레임 은신 상태로 다시 정해진다(playSceneMovement). 돌려주는 함수가 원래 alpha 로 되돌린다
 * (전투 뒤 지워진 심볼처럼 파괴된 스프라이트는 건너뛴다).
 */
export function hideOnFieldSprites(scene: OnFieldScene, ownerEventId: string | undefined): () => void {
  const sprites: FieldSprite[] = [];
  if (scene.player) sprites.push(scene.player);
  for (const sprite of scene.followerSprites?.values() ?? []) sprites.push(sprite);
  const owner = ownerEventId ? scene.eventSprites?.get(ownerEventId) : undefined;
  if (owner) sprites.push(owner);
  const saved = sprites.map((sprite) => [sprite, sprite.alpha] as const);
  for (const sprite of sprites) sprite.setAlpha(0);
  let restored = false;
  return () => {
    if (restored) return;
    restored = true;
    for (const [sprite, alpha] of saved) if (sprite.active !== false) sprite.setAlpha(alpha);
  };
}

/**
 * 필드 스냅샷을 전투 무대(host 크기) 안에서 게임 캔버스와 **같은 화면 사각형**에 깐다. 무대 뒤판이라 전장·HUD 가
 * 그 위에 그려진다. 무대는 host 를 덮는 불투명 판이므로 캔버스 밖 여백(레터박스)은 그대로 무대 색이다.
 */
export function mountOnFieldBackdrop(stage: HTMLElement, canvas: HTMLElement, url: string): HTMLElement {
  const layer = document.createElement("div");
  layer.className = "battle-onfield-backdrop";
  layer.dataset.testid = "battle-onfield-backdrop";
  layer.setAttribute("aria-hidden", "true");
  const s = stage.getBoundingClientRect();
  const c = canvas.getBoundingClientRect();
  // stage 가 transform: scale(--play-scale) 조상 안에 있으면 getBoundingClientRect 가 화면 배율만큼
  // 곱해져 돌아온다. stage 레이아웃 좌표계로 되나눠 이중 확대를 막는다.
  const sx = stage.clientWidth > 0 && s.width > 0 ? s.width / stage.clientWidth : 1;
  const sy = stage.clientHeight > 0 && s.height > 0 ? s.height / stage.clientHeight : 1;
  Object.assign(layer.style, {
    position: "absolute",
    left: `${(c.left - s.left) / sx}px`,
    top: `${(c.top - s.top) / sy}px`,
    width: `${c.width / sx}px`,
    height: `${c.height / sy}px`,
    backgroundImage: `url("${url}")`,
    backgroundSize: "100% 100%",
    pointerEvents: "none",
  });
  stage.prepend(layer);
  return layer;
}

/** 필드 위 전투는 전환이 없다 — 같은 계약을 즉시 끝나는 약속으로 채운다. */
export function instantBattleTransition(): BattleTransition {
  const done = (): Promise<void> => Promise.resolve();
  return { cover: done, reveal: done, exit: done, destroy: () => {} };
}

/** 저작 좌표 공간(battleFieldDom.positionBattleNode: 0..320 × 0..160). */
const AUTHOR_W = 320;
const AUTHOR_H = 160;

/**
 * 캔버스 비율 좌표를 배틀러 그룹의 저작 좌표로 바꾼다. 둘 다 화면 사각형을 재서 계산하므로
 * 전투 무대의 CSS 배율(bindBattleStageScale)·레터박스와 무관하다. 재지 못하면 undefined.
 */
export function onFieldPointToAuthored(point: OnFieldPoint, canvas: HTMLElement, group: HTMLElement): { x: number; y: number } | undefined {
  const c = canvas.getBoundingClientRect();
  const g = group.getBoundingClientRect();
  if (c.width <= 0 || c.height <= 0 || g.width <= 0 || g.height <= 0) return undefined;
  const sx = c.left + point.fx * c.width;
  const sy = c.top + point.fy * c.height;
  return { x: ((sx - g.left) / g.width) * AUTHOR_W, y: ((sy - g.top) / g.height) * AUTHOR_H };
}

/**
 * 적 i/n 의 자리. 트룹에 저작한 좌표(authored)가 모든 적에 있으면 **저작 배치 그대로**(트룹 무게중심을 심볼 발밑에 두고
 * 나머지는 ON_FIELD_UNITS_PER_TILE 단위로 환산한 상대 위치), 없으면 심볼을 중심으로 한 칸 간격 가로줄.
 */
export function onFieldEnemyPoint(
  anchors: OnFieldAnchors,
  index: number,
  count: number,
  authored?: readonly ({ readonly x?: number; readonly y?: number } | undefined)[],
): OnFieldPoint {
  const own = authored?.[index];
  if (authored && authored.length === count && authored.every((entry) => entry && Number.isFinite(entry.x)) && own) {
    const ys = authored.map((entry, i) => (Number.isFinite(entry?.y) ? (entry!.y as number) : 156 + (i % 2) * 28));
    const cx = authored.reduce((sum, entry) => sum + entry!.x!, 0) / count;
    const cy = ys.reduce((sum, y) => sum + y, 0) / count;
    return {
      fx: anchors.enemy.fx + ((own.x! - cx) / ON_FIELD_UNITS_PER_TILE) * anchors.tileFx,
      fy: anchors.enemy.fy + ((ys[index]! - cy) / ON_FIELD_UNITS_PER_TILE) * anchors.tileFy,
    };
  }
  return { fx: anchors.enemy.fx + (index - (count - 1) / 2) * anchors.tileFx, fy: anchors.enemy.fy };
}

/**
 * 지형 통행을 고려해 동료 slot 의 발도 산개 타일 오프셋(dx, dy)을 찾는다.
 * 등 뒤 좌·우 대각선 삼각 진형을 우선 탐색하고, 막혀 있으면 반경 3칸 BFS 나선에서 가장 가까운 보행 가능 칸을 고른다.
 */
function findPassableFanOutOffset(
  anchors: OnFieldAnchors,
  occupiedTiles: ReadonlySet<string>,
  slot: number,
): { readonly dx: number; readonly dy: number } | undefined {
  const canStand = anchors.canStandTile;
  const origin = anchors.originTile;
  if (!canStand || !origin) return undefined;
  const [fdx, fdy] = FACING_STEP[anchors.facing ?? "down"];
  const bdx = -fdx, bdy = -fdy;
  // 등 뒤 방향에 수직인 좌·우 측면 단위 벡터
  const sdx = bdy !== 0 ? 1 : 0;
  const sdy = bdx !== 0 ? 1 : 0;
  const sideSign = slot % 2 === 1 ? 1 : -1;
  const rank = Math.ceil(slot / 2);

  const preferred: Array<readonly [number, number]> = [
    [bdx * rank + sdx * sideSign, bdy * rank + sdy * sideSign],
    [bdx * rank - sdx * sideSign, bdy * rank - sdy * sideSign],
    [sdx * sideSign * rank, sdy * sideSign * rank],
    [bdx * rank, bdy * rank],
  ];
  for (let r = 1; r <= 3; r += 1) {
    for (let dy = -r; dy <= r; dy += 1) {
      for (let dx = -r; dx <= r; dx += 1) {
        if (Math.max(Math.abs(dx), Math.abs(dy)) === r) preferred.push([dx, dy]);
      }
    }
  }
  for (const [dx, dy] of preferred) {
    if (dx === 0 && dy === 0) continue;
    const tx = origin.x + dx, ty = origin.y + dy;
    const key = `${tx},${ty}`;
    if (occupiedTiles.has(key)) continue;
    if (canStand(tx, ty)) return { dx, dy };
  }
  return undefined;
}

/**
 * 아군 i 의 자리 — 필드에 선 주인공·동료 스프라이트 자리가 정본. 파티가 필드에 보이는 동료보다 많거나
 * 걸음을 멈춰 앞 사람과 포개져 있으면, 지형 통행 검증(canStandTile)이 있을 때는 보행 가능한 삼각 산개 타일로,
 * 없을 때는 등 뒤로 한 칸씩 좌우 엇갈린 대형 칸으로 보낸다 — 한 점에 겹치거나 벽 속에 박히지 않는다.
 */
export function onFieldPartyPoint(anchors: OnFieldAnchors, index: number): OnFieldPoint {
  const placed: OnFieldPoint[] = [];
  const occupiedTiles = new Set<string>();
  if (anchors.originTile) occupiedTiles.add(`${anchors.originTile.x},${anchors.originTile.y}`);
  const near = (a: OnFieldPoint, b: OnFieldPoint): boolean =>
    Math.abs(a.fx - b.fx) < anchors.tileFx * 0.5 && Math.abs(a.fy - b.fy) < anchors.tileFy * 0.5;
  for (let i = 0; i <= index; i += 1) {
    const known = anchors.party[i];
    if (known && !placed.some((entry) => near(entry, known))) {
      if (anchors.originTile && anchors.party[0] && anchors.tileFx > 0 && anchors.tileFy > 0) {
        const tx = anchors.originTile.x + Math.round((known.fx - anchors.party[0].fx) / anchors.tileFx);
        const ty = anchors.originTile.y + Math.round((known.fy - anchors.party[0].fy) / anchors.tileFy);
        if (!anchors.canStandTile || i === 0 || anchors.canStandTile(tx, ty)) {
          occupiedTiles.add(`${tx},${ty}`);
          placed.push(known);
          continue;
        }
      } else {
        placed.push(known);
        continue;
      }
    }
    const base = placed[0] ?? anchors.party[0] ?? anchors.enemy;
    const slot = Math.max(1, placed.length);
    const passableOffset = findPassableFanOutOffset(anchors, occupiedTiles, slot);
    if (passableOffset && anchors.originTile) {
      occupiedTiles.add(`${anchors.originTile.x + passableOffset.dx},${anchors.originTile.y + passableOffset.dy}`);
      placed.push({
        fx: base.fx + passableOffset.dx * anchors.tileFx,
        fy: base.fy + passableOffset.dy * anchors.tileFy,
      });
      continue;
    }
    const bx = anchors.behindFx ?? anchors.tileFx, by = anchors.behindFy ?? 0;
    // 등 뒤가 가로면 세로로, 세로면 가로로 엇갈린다: 1번 뒤-왼쪽, 2번 뒤-오른쪽, 3번 두 칸 뒤 …
    const rank = Math.ceil(slot / 2);
    const side = (slot % 2 === 1 ? 1 : -1) * 0.6;
    const vertical = Math.abs(by) > Math.abs(bx);
    placed.push({
      fx: base.fx + rank * bx * 0.8 + (vertical ? side * anchors.tileFx : 0),
      fy: base.fy + rank * by * 0.8 + (vertical ? 0 : side * anchors.tileFy),
    });
  }
  return placed[index]!;
}
