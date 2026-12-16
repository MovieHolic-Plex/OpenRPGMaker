// project/counterTiles.ts
// 탁자·책상 너머 대화 속성(구 「카운터」 플래그). 주인공 정면 칸이 '테이블'·'탁자'·'책상'이면 조사 버튼이 그 너머 칸의 이벤트에 닿는다.
// 일반 오브젝트(상자·선반·진열대·조리대·작업대·상점 계산대/카운터 등) 너머 대화는 허용하지 않으며, 오직 테이블·탁자·책상에만 한정한다.
//
// 데이터 계약: `TilesetDef.counterTiles` = 너머 대화 속성을 가진 타일 번호 목록(테이블·탁자·책상 타일만 유효).
//   - undefined = 저자가 정한 적 없음. 이름표(테이블·탁자·책상·식탁·원탁·좌탁·데스크·table·desk) + 막힘 통행에서 고른 기본값을 쓴다
//     (`deriveCounterTiles`).
//   - 배열 = 저자(편집기·조수 set_tile_rules)가 정한 목록이지만, 테이블·탁자·책상이 아닌 타일은 런타임·편집기 모두에서 제외된다. [] 이면 없음.
// 판정은 칸의 1~4층 중 하나라도 유효 목록에 있으면 적용된다(단, 위층에 벽·천장·지붕 타일이 덮여 있으면 제외).

import type { Command, Dir, EventPage, FootprintRect, GameEvent, GameMap, TilesetDef } from "./types";
import { nestedCommandLists } from "./authoredCommandIndex";
import { cellLayerTiles } from "./mapLayers";

/** 조사 버튼이 연속한 테이블·탁자·책상 칸을 몇 칸까지 넘는가. 2×2 탁자까지 넘고, 그 너머 한 칸을 본다. */
export const MAX_COUNTER_REACH = 2;

type CounterSource = Pick<TilesetDef, "counterTiles" | "passability" | "tileMeta" | "count">
  & Partial<Pick<TilesetDef, "priority" | "structureKits">>;

const explicitSets = new WeakMap<object, { list: readonly number[]; tileMeta: unknown; structureKits: unknown; set: ReadonlySet<number> }>();
/** 기본값은 타일셋 객체마다 한 번 고른다. 통행·이름표·기물 배열이 바뀌면(편집기 수정은 새 배열) 다시 고른다. */
const derivedSets = new WeakMap<object, { passability: unknown; tileMeta: unknown; priority: unknown; structureKits: unknown; solid: ReadonlySet<number>; overhang: ReadonlySet<number> }>();

const WALL_OR_CEILING_LABEL = /벽면|^벽\b|(?:^|[\s·:_-])벽(?:$|[\s·:_-])|천장|지붕|ceiling|roof|(?:^|[\s.:_-])wall(?:$|[\s.:_-])/iu;

function isWallOrCeilingTile(tileset: CounterSource, tile: number): boolean {
  if (tile < 0) return false;
  const m = tileset.tileMeta?.[tile];
  if (!m) return false;
  if (m.role === "wall" || m.role === "roof") return true;
  const pass = tileset.passability[tile];
  const blocked = Boolean(pass && !pass.up && !pass.down && !pass.left && !pass.right);
  return blocked && WALL_OR_CEILING_LABEL.test(m.label ?? "");
}

function getDerived(tileset: CounterSource): { solid: ReadonlySet<number>; overhang: ReadonlySet<number> } | null {
  if ((!tileset.tileMeta || tileset.tileMeta.length === 0) && (!tileset.structureKits || tileset.structureKits.length === 0)) return null;
  const cached = derivedSets.get(tileset);
  if (
    cached
    && cached.passability === tileset.passability
    && cached.tileMeta === tileset.tileMeta
    && cached.priority === tileset.priority
    && cached.structureKits === tileset.structureKits
  ) {
    return cached;
  }
  const solid = new Set(deriveCounterTiles(tileset));
  const overhang = new Set(deriveCounterOverhangTiles(tileset));
  const next = {
    passability: tileset.passability,
    tileMeta: tileset.tileMeta,
    priority: tileset.priority,
    structureKits: tileset.structureKits,
    solid,
    overhang,
  };
  derivedSets.set(tileset, next);
  return next;
}

function counterSet(tileset: CounterSource): ReadonlySet<number> | null {
  const list = tileset.counterTiles;
  if (list) {
    if (list.length === 0) return null;
    const cached = explicitSets.get(tileset);
    if (cached && cached.list === list && cached.tileMeta === tileset.tileMeta && cached.structureKits === tileset.structureKits) {
      return cached.set.size > 0 ? cached.set : null;
    }
    const filtered = new Set(list.filter((tile) => isTableOrDeskTile(tileset, tile)));
    explicitSets.set(tileset, { list, tileMeta: tileset.tileMeta, structureKits: tileset.structureKits, set: filtered });
    return filtered.size > 0 ? filtered : null;
  }
  const derived = getDerived(tileset);
  return derived && derived.solid.size ? derived.solid : null;
}

/**
 * 2행 카운터·탁자의 통과 가능한 윗줄(오버행) 타일 집합.
 * 저자가 `counterTiles: []` 로 카운터를 명시적으로 끈 타일셋은 오버행도 비운다.
 */
function counterOverhangSet(tileset: CounterSource): ReadonlySet<number> | null {
  if (tileset.counterTiles && tileset.counterTiles.length === 0) return null;
  const derived = getDerived(tileset);
  return derived && derived.overhang.size ? derived.overhang : null;
}

/** 지금 효력이 있는 카운터 타일 목록(저자 목록, 없으면 기본값). 편집기 표시·조수 응답용. */
export function effectiveCounterTiles(tileset: CounterSource): number[] {
  return [...(counterSet(tileset) ?? [])].sort((a, b) => a - b);
}

export function isCounterTile(tileset: CounterSource, tile: number): boolean {
  return tile >= 0 && (counterSet(tileset)?.has(tile) ?? false);
}

/** 칸 (x,y) 가 막힌 카운터인가. 맵 밖·속성 없는 타일셋이거나 위층에 벽·천장이 덮였으면 false. */
export function isCounterCell(tileset: CounterSource | null | undefined, map: GameMap, x: number, y: number): boolean {
  if (!tileset) return false;
  const set = counterSet(tileset);
  if (!set) return false;
  if (x < 0 || y < 0 || x >= map.width || y >= map.height) return false;
  const i = y * map.width + x;
  let found = false;
  for (const tile of cellLayerTiles(map, i)) {
    if (tile < 0) continue;
    if (set.has(tile)) { found = true; continue; }
    if (found && isWallOrCeilingTile(tileset, tile)) return false;
  }
  return found;
}

/**
 * 칸 (x,y) 가 2행 카운터·탁자의 통과 가능한 윗줄(오버행)인가.
 * 단독으로는 카운터로 취급하지 않고, 막힌 카운터 칸과 연속될 때만 함께 넘는다.
 */
export function isCounterOverhangCell(tileset: CounterSource | null | undefined, map: GameMap, x: number, y: number): boolean {
  if (!tileset) return false;
  const set = counterOverhangSet(tileset);
  if (!set) return false;
  if (x < 0 || y < 0 || x >= map.width || y >= map.height) return false;
  const i = y * map.width + x;
  let found = false;
  for (const tile of cellLayerTiles(map, i)) {
    if (tile < 0) continue;
    if (set.has(tile)) { found = true; continue; }
    if (found && isWallOrCeilingTile(tileset, tile)) return false;
  }
  return found;
}

export interface CounterReachOptions {
  /**
   * 2칸 연속 카운터의 중간 칸(front 다음 칸)에 막힌 장애물·비대화 이벤트가 서 있을 때
   * 그 칸을 뚫고 더 멀리 넘어가지 않게 멈춘다.
   */
  readonly isBlockedStep?: (x: number, y: number) => boolean;
}

function reliefLevelAt(map: GameMap, x: number, y: number): number {
  const relief = map.relief;
  if (!relief || !Array.isArray(relief.levels)) return 0;
  return relief.levels[y * map.width + x] ?? 0;
}

/**
 * 정면 칸부터 연속한 카운터 칸을 넘으며 조사 대상 칸을 고른다. 각 칸에서 `hasTarget` 가 참이면 그 칸이 대상이다.
 * 2행 카운터·탁자의 통과 가능한 윗줄(`isCounterOverhangCell`)도 연속해서 넘을 수 있지만,
 * 지나온 칸 중 막힌 카운터(`isCounterCell`)가 최소 1칸 이상 포함된 경우에만 대상을 인정한다.
 * 고저차 지형(`map.relief`)에서는 플레이어·카운터·대상 칸이 같은 높이일 때만 건넌다(절벽 위아래 대화 차단).
 * 카운터가 아닌 칸을 만나면 그 칸까지만 보고 멈춘다. 대상이 없으면 null.
 * 첫 칸(정면)은 호출자가 이미 봤으므로 넘긴다 — 여기서는 정면이 카운터일 때 그 너머만 본다.
 */
export function counterReachTarget(
  tileset: CounterSource | null | undefined,
  map: GameMap,
  front: { readonly x: number; readonly y: number },
  delta: { readonly x: number; readonly y: number },
  hasTarget: (x: number, y: number) => boolean,
  options?: CounterReachOptions,
): { x: number; y: number } | null {
  if (!tileset || !counterSet(tileset)) return null;
  const originX = front.x - delta.x;
  const originY = front.y - delta.y;
  const checkRelief = Boolean(map.relief && Array.isArray(map.relief.levels));
  const originLevel = checkRelief && originX >= 0 && originY >= 0 && originX < map.width && originY < map.height
    ? reliefLevelAt(map, originX, originY)
    : 0;
  let x = front.x;
  let y = front.y;
  let crossedSolid = false;
  for (let crossed = 0; crossed < MAX_COUNTER_REACH; crossed += 1) {
    if (x < 0 || y < 0 || x >= map.width || y >= map.height) return null;
    if (checkRelief && reliefLevelAt(map, x, y) !== originLevel) return null;
    if (crossed > 0 && options?.isBlockedStep?.(x, y)) return null;
    const solid = isCounterCell(tileset, map, x, y);
    const overhang = !solid && isCounterOverhangCell(tileset, map, x, y);
    if (!solid && !overhang) return null;
    if (solid) crossedSolid = true;
    x += delta.x;
    y += delta.y;
    if (x < 0 || y < 0 || x >= map.width || y >= map.height) return null;
    if (checkRelief && reliefLevelAt(map, x, y) !== originLevel) return null;
    if (crossedSolid && hasTarget(x, y)) return { x, y };
  }
  return null;
}

const APPROACH_DIRS: readonly { readonly dx: number; readonly dy: number; readonly face: Dir }[] = [
  { dx: 0, dy: 1, face: "up" },
  { dx: 0, dy: -1, face: "down" },
  { dx: -1, dy: 0, face: "right" },
  { dx: 1, dy: 0, face: "left" },
];

/**
 * 대상 칸(또는 몸 사각)에 카운터 너머로 말을 걸 수 있는 플레이어 위치와 바라볼 방향을 모두 돌려준다.
 * 포인터 클릭 이동·배치 도달성 검사·맵 검사가 런타임 `counterReachTarget` 과 똑같은 규칙을 쓰게 하는 공용 계산이다.
 * `options.isBlockedStep` 이 주어지면 중간 카운터 칸에 막힌 이벤트가 서 있을 때 그 너머 접근 칸을 끊는다.
 */
export function counterApproachCells(
  tileset: CounterSource | null | undefined,
  map: GameMap,
  target: { readonly x: number; readonly y: number } | FootprintRect,
  options?: { readonly isBlockedStep?: (x: number, y: number) => boolean },
): { readonly x: number; readonly y: number; readonly face: Dir }[] {
  if (!tileset || !counterSet(tileset)) return [];
  const rect: FootprintRect = "left" in target
    ? target
    : { left: target.x, right: target.x, top: target.y, bottom: target.y };
  const inRect = (x: number, y: number): boolean => x >= rect.left && x <= rect.right && y >= rect.top && y <= rect.bottom;
  const checkRelief = Boolean(map.relief && Array.isArray(map.relief.levels));
  const seen = new Set<string>();
  const out: { readonly x: number; readonly y: number; readonly face: Dir }[] = [];
  for (let ty = rect.top; ty <= rect.bottom; ty += 1) {
    for (let tx = rect.left; tx <= rect.right; tx += 1) {
      if (tx < 0 || ty < 0 || tx >= map.width || ty >= map.height) continue;
      const targetLevel = checkRelief ? reliefLevelAt(map, tx, ty) : 0;
      for (const { dx, dy, face } of APPROACH_DIRS) {
        let cx = tx + dx;
        let cy = ty + dy;
        let crossedSolid = false;
        for (let crossed = 0; crossed < MAX_COUNTER_REACH; crossed += 1) {
          if (cx < 0 || cy < 0 || cx >= map.width || cy >= map.height || inRect(cx, cy)) break;
          if (checkRelief && reliefLevelAt(map, cx, cy) !== targetLevel) break;
          const solid = isCounterCell(tileset, map, cx, cy);
          const overhang = !solid && isCounterOverhangCell(tileset, map, cx, cy);
          if (!solid && !overhang) break;
          if (solid) crossedSolid = true;
          const sx = cx + dx;
          const sy = cy + dy;
          if (sx < 0 || sy < 0 || sx >= map.width || sy >= map.height) break;
          if (crossedSolid && !inRect(sx, sy) && (!checkRelief || reliefLevelAt(map, sx, sy) === targetLevel)) {
            const key = `${sx},${sy}:${face}`;
            if (!seen.has(key)) {
              seen.add(key);
              out.push({ x: sx, y: sy, face });
            }
          }
          // counterReachTarget 은 플레이어 쪽 첫 카운터(crossed=0)에는 isBlockedStep 을 걸지 않고
          // 그보다 안쪽 중간 칸(crossed>0)에서만 멈춘다. 반대 방향(NPC→플레이어)으로 걷는 여기서는
          // 현재 (cx,cy)가 바로 앞 첫 카운터인 접근 칸 (sx,sy)는 남기고, 그보다 먼 접근 칸(현재 칸이 중간 칸이 되는 경우)만 끊는다.
          if (options?.isBlockedStep?.(cx, cy)) break;
          cx = sx;
          cy = sy;
        }
      }
    }
  }
  return out;
}

const OBJECT_SPRITE_ID = /(?:^|[_-])object\d+(?:$|[_-])/iu;

function hasNamedSpeakerInCommands(commands: readonly Command[]): boolean {
  return commands.some((command) =>
    (command.kind === "text" && typeof command.speaker === "string" && command.speaker.trim() !== "")
    || nestedCommandLists(command).some(hasNamedSpeakerInCommands));
}

function isCounterTravelOnlyCommands(commands: readonly Command[], visibleSprite: boolean): boolean {
  if (!commands.some((command) => command.kind === "transfer")) return false;
  return !(visibleSprite && hasNamedSpeakerInCommands(commands));
}

/**
 * 이벤트 페이지(또는 단일 이벤트)가 카운터 너머 대화 대상으로 자격이 있는가.
 * 런타임(`counterActionTarget`)과 정적 도달 판정(`eventReach`)이 같은 제외 규칙(숨기·밀기·propId·이동 전용·빈 명령·무발화 오브젝트)을 공유한다.
 */
export function isCounterTalkablePage(
  page: Pick<EventPage, "trigger" | "graphic" | "interaction" | "commands"> | undefined,
  fallback?: Pick<GameEvent, "trigger" | "commands">,
): boolean {
  const rawTrigger = page ? page.trigger : fallback?.trigger;
  const triggerKind = typeof rawTrigger === "string" ? rawTrigger : rawTrigger?.kind;
  if (triggerKind !== "action") return false;
  const graphic = page?.graphic;
  const sprite = graphic?.sprite;
  const hasVisibleGraphic = Boolean(graphic && !graphic.transparent && (sprite || graphic.appearanceId));
  if (!hasVisibleGraphic) return false;
  const interaction = page?.interaction;
  if (interaction?.kind === "hiding" || interaction?.kind === "pushable") return false;
  if (typeof (interaction as { propId?: unknown } | undefined)?.propId === "string" && (interaction as { propId: string }).propId.trim() !== "") {
    return false;
  }
  const commands = page ? page.commands : fallback?.commands;
  if (!Array.isArray(commands) || commands.length === 0) return false;
  if (isCounterTravelOnlyCommands(commands, hasVisibleGraphic)) return false;
  const spriteId = sprite && sprite.type === "bundled" ? sprite.id : "";
  if (OBJECT_SPRITE_ID.test(spriteId) && !hasNamedSpeakerInCommands(commands)) return false;
  return true;
}

const TABLE_OR_DESK_LABEL = /테이블|탁자|책상|식탁|원탁|좌탁|데스크|(?<![a-z])(?:table|desk)s?(?![a-z])/iu;
/** 탁자 위에 얹는 물건·의자·무덤·모이대·선반·카운터 등 테이블/탁자/책상이 아닌 오브젝트 제외. */
const NOT_TABLE_OR_DESK_LABEL = /(?:책상|식탁|탁자|테이블|데스크)\s*(?:의자|걸상|스툴|방석|벤치)|(?:^|[\s·:_-])(?:바\s*)?(?:의자|스툴|방석|벤치|stool|chair)s?(?:$|[\s·:(_-])|탁상\s*물건|탁자\s*위|테이블\s*위|책상\s*위|on\s+(?:the\s+)?(?:table|desk)|tabletop|무덤|tomb|모이대|feeder|계수기|로프트\s*침대|침대|소파|벽난로|화로|말뚝|수납장|서랍장|옷장|책장|선반|진열대|작업대|조리대|배식대|계산대|카운터|매대|판매대|창구|교탁|독서대|지붕|아케이드|처마|roof|(?<![a-z])(?:counter|register|workbench|reception|lectern|podium|shelf|shelves|rack|stall)s?(?![a-z])/iu;
const TABLE_OR_DESK_ROLE = /furniture|object|prop|detail|decor|decoration|가구|기물/iu;

/** 이름표가 '테이블'·'탁자'·'책상'(식탁·원탁·좌탁·데스크·table·desk 포함) 기물을 가리키는가. */
export function isTableOrDeskLabel(label: string | undefined): boolean {
  const text = (label ?? "").trim();
  if (!text) return false;
  return TABLE_OR_DESK_LABEL.test(text) && !NOT_TABLE_OR_DESK_LABEL.test(text);
}

const kitTableTilesCache = new WeakMap<object, { structureKits: unknown; tiles: ReadonlySet<number> }>();

function kitTableTileSet(
  tileset: Partial<Pick<TilesetDef, "structureKits">>,
): ReadonlySet<number> {
  const kits = tileset.structureKits;
  if (!kits || kits.length === 0) return new Set<number>();
  const cached = kitTableTilesCache.get(tileset);
  if (cached && cached.structureKits === kits) return cached.tiles;
  const tiles = new Set<number>();
  for (const kit of kits) {
    if (kit.kind !== "section" || !isTableOrDeskLabel(kit.name)) continue;
    for (const row of kit.rows ?? []) {
      for (const t of row.tiles ?? []) if (t >= 0) tiles.add(t);
      for (const t of row.upperTiles ?? []) if (t >= 0) tiles.add(t);
    }
  }
  kitTableTilesCache.set(tileset, { structureKits: kits, tiles });
  return tiles;
}

/** 타일이 너머 대화가 허용되는 '테이블'·'탁자'·'책상' 타일인가. 태그(tags)는 보지 않고 실제 이름표(또는 소속 기물 이름)만 본다. */
export function isTableOrDeskTile(
  tileset: Pick<TilesetDef, "tileMeta"> & Partial<Pick<TilesetDef, "structureKits">> | null | undefined,
  tile: number,
): boolean {
  if (!tileset || tile < 0) return false;
  const m = tileset.tileMeta?.[tile];
  const label = (m?.label ?? "").trim();
  if (kitTableTileSet(tileset).has(tile)) {
    return !label || !NOT_TABLE_OR_DESK_LABEL.test(label);
  }
  if (m?.role && !TABLE_OR_DESK_ROLE.test(m.role)) return false;
  return Boolean(label && isTableOrDeskLabel(label));
}

/** 구조물 기물(SectionStructureKitDef)이 '테이블'·'탁자'·'책상' 기물인가. */
export function isTableOrDeskKit(
  tileset: (Pick<TilesetDef, "tileMeta"> & Partial<Pick<TilesetDef, "structureKits">>) | null | undefined,
  kit: { readonly name?: string; readonly rows?: readonly { readonly tiles: readonly number[]; readonly upperTiles?: readonly number[] }[] } | null | undefined,
): boolean {
  if (!kit) return false;
  if (isTableOrDeskLabel(kit.name)) return true;
  if (!tileset) return false;
  for (const row of kit.rows ?? []) {
    for (const t of row.upperTiles ?? []) if (t >= 0 && isTableOrDeskTile(tileset, t)) return true;
    for (const t of row.tiles ?? []) if (t >= 0 && isTableOrDeskTile(tileset, t)) return true;
  }
  return false;
}

/**
 * 이름표와 통행에서 막힌 테이블·탁자·책상 칸을 고른다: 막힘(네 방향 모두 닫힘) + 테이블/탁자/책상 이름표.
 * 윗면처럼 지나갈 수 있는 칸(★·통과)은 넣지 않는다 — 그 칸은 `deriveCounterOverhangTiles` 가 따로 본다.
 */
export function deriveCounterTiles(
  tileset: Pick<TilesetDef, "passability" | "tileMeta" | "count"> & Partial<Pick<TilesetDef, "structureKits">>,
): number[] {
  const out: number[] = [];
  const count = Math.min(tileset.count, tileset.passability.length);
  for (let tile = 0; tile < count; tile += 1) {
    const pass = tileset.passability[tile];
    if (!pass || pass.up || pass.down || pass.left || pass.right) continue;
    if (!isTableOrDeskTile(tileset, tile)) continue;
    out.push(tile);
  }
  return out;
}

/**
 * 2행 테이블·탁자·책상의 통과 가능한 윗줄(상판·오버행) 타일을 고른다.
 * 3/4 시점에서 상대가 탁자 윗줄 바로 북쪽 바닥에 서 있거나, 플레이어가 북쪽에서 남쪽으로 말을 걸 때
 * 막힌 아랫줄과 함께 건너갈 수 있게 한다.
 */
export function deriveCounterOverhangTiles(
  tileset: Pick<TilesetDef, "passability" | "tileMeta" | "count"> & Partial<Pick<TilesetDef, "priority" | "structureKits">>,
): number[] {
  const out: number[] = [];
  const priority = tileset.priority;
  const count = Math.min(tileset.count, tileset.passability.length);
  for (let tile = 0; tile < count; tile += 1) {
    const pass = tileset.passability[tile];
    if (!pass || (!pass.up && !pass.down && !pass.left && !pass.right)) continue;
    if (priority && priority[tile] === "lower") continue;
    if (!isTableOrDeskTile(tileset, tile)) continue;
    out.push(tile);
  }
  return out;
}

/**
 * 편집기·조수 공용: 한 타일의 탁자·책상 너머 대화 속성을 켜고 끈다.
 * '테이블'·'탁자'·'책상'이 아닌 일반 오브젝트 타일은 켤 수 없다(false 반환).
 */
export function setCounterTile(tileset: TilesetDef, tile: number, on: boolean): boolean {
  if (on && !isTableOrDeskTile(tileset, tile)) return false;
  const list = tileset.counterTiles ? tileset.counterTiles.filter((t) => isTableOrDeskTile(tileset, t)) : effectiveCounterTiles(tileset);
  const has = list.includes(tile);
  if (has === on) return false;
  tileset.counterTiles = on ? [...list, tile].sort((a, b) => a - b) : list.filter((t) => t !== tile);
  return true;
}
