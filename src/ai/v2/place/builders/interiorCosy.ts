// 실내 방 꾸밈 — 쓰임에 맞는 아늑한 소품 한 벌(cosyFor·swapForPurpose), 깔개 구역(coverZones), 설계 받은 방 읽기(designedRoom), 빈 방 꾸미기(dressEmptyRooms).
import { type HandInteriorSpec } from "@/editor/handInterior/builder";
import type { BuildRun, PlaceSpec, ZoneSpec } from "../../shared/types";
import { purposeOf, purposeSwap } from "../roomPurpose";
import type { HandInteriorNotch } from "@/editor/handInterior/rooms";
import { normalizeDoor, shapeNotches, type RoomDesign } from "@/editor/handInterior/designRoom";
import { Rebuild, GENERIC_HOME } from "./interiorKind";

const COSY = ["fur rug", "armchair", "potted plant", "candle stand", "round rug", "tall vase red", "bookshelf 1w", "firewood bundle"];

/** 「아늑하게」 소품 — 집 방은 위 거실 소품, 쓰임이 있는 방은 그 쓰임에 맞는 소품만(예배당 안락의자·장난감 가게 모피 깔개 금지, J42). */
const COSY_BY_PURPOSE: Readonly<Record<string, readonly string[]>> = {
  chapel: ["votive stand", "candelabra", "holy water font", "tall stained window"],
  toyshop: ["shelf:toy", "cabinet:toy", "rocking horse", "music box", "wall clock"],
  shop: ["cabinet:candle", "shelf:jar+jarb+jarg", "crate", "wall clock"],
  weaponshop: ["weapon rack", "shield", "armor stand", "weapon barrel"],
  workshop: ["tool wall", "crate", "barrel", "sack"],
  library: ["bookshelf 1w", "candelabra", "globe", "book pile"],
};

/** 방마다 그 쓰임의 swaps 표로 견본 가구를 바꾼다 — 같은 크기·같은 종류(벽·바닥·걸이) 부품만(배치가 그대로 맞는다). */
export function swapForPurpose(spec: HandInteriorSpec, rb: Rebuild, kinds: ReadonlyMap<string, string>, context: string, zoneOf: (roomId: string) => ZoneSpec | undefined): { rb: Rebuild; count: number } {
  let count = 0;
  const turn = new Map<string, number>();
  const objects = rb.objects.map((o) => {
    const room = rb.rooms.find((r) => o.x >= r.x0 && o.x <= r.x1 && o.y >= r.y0 && o.y <= r.y1);
    if (!room) return o;
    const kind = kinds.get(room.id) ?? room.id;
    if (GENERIC_HOME.has(kind)) return o;
    const zone = zoneOf(room.id);
    const purpose = purposeOf(`${kind.replaceAll("_", " ").replaceAll("-", " ")} ${zone?.id ?? ""} ${zone?.purpose ?? ""} ${context}`);
    if (!purpose?.swaps) return o;
    const base = o.id.split("@")[0]!;
    const from = spec.objects[base];
    if (!from) return o;
    const n = turn.get(base) ?? 0;
    const to = purposeSwap(purpose, base, n, (id) => { const d = spec.objects[id]; return !!d && d.kind === from.kind && d.w === from.w && d.h === from.h; });
    if (!to || to === base) return o;
    turn.set(base, n + 1);
    count++;
    return { ...o, id: to };
  });
  return { rb: { ...rb, objects }, count };
}

export function cosyFor(kind: string, context: string): readonly string[] {
  const purpose = GENERIC_HOME.has(kind) ? undefined : purposeOf(`${kind.replaceAll("_", " ").replaceAll("-", " ")} ${context}`);
  return purpose ? COSY_BY_PURPOSE[purpose.id] ?? [] : COSY;
}

/** 구역 병합 휴리스틱 제거 — 모델이 넘긴 구역 목록을 그대로 유지한다. */
export function coverZones(_tilesetId: string, _spec: PlaceSpec, zones: readonly ZoneSpec[], _notes: string[]): readonly ZoneSpec[] {
  return zones;
}

/** 모델 설계(zone.design)로 방 한 칸의 layout 요청을 만든다 — 모양 → 도려 낼 귀퉁이, 크기·재질·문 자리. 모르는 재질은 알리고 뺀다. */
export function designedRoom(zone: ZoneSpec, kind: string, n: number, design: RoomDesign, S: HandInteriorSpec, notes: string[]) {
  const w = Math.max(5, Math.min(24, Math.round(design.w ?? 8))), fh = Math.max(4, Math.min(18, Math.round(design.h ?? 6)));
  // 모양은 모델 몫 — 바닥이 그 모양 최소보다 작으면 함수가 크기를 키우지 않고 네모로 지은 뒤 알린다.
  const sn = shapeNotches(design, w, fh);
  const shape = sn.shape;
  const notches: HandInteriorNotch[] = sn.notches;
  if (sn.dropped) notes.push(`고침: 「${zone.purpose ?? zone.kind}」 ${sn.dropped}`);
  const floor = design.floor && S.floors[design.floor] ? design.floor : undefined;
  const wall = design.wall && S.walls[design.wall] ? design.wall : undefined;
  if (design.floor && !floor) notes.push(`설계 바닥 「${design.floor}」는 칩셋에 없어 기본 바닥으로 지었다(있는 것: ${Object.keys(S.floors).slice(0, 12).join("·")}…)`);
  if (design.wall && !wall) notes.push(`설계 벽면 「${design.wall}」는 칩셋에 없어 기본 벽면으로 지었다(있는 것: ${Object.keys(S.walls).slice(0, 12).join("·")}…)`);
  const exitAt = normalizeDoor(design.door) ?? (shape === "T" ? 0.5 : undefined);
  return { id: zone.id ?? (n > 1 ? `${kind}${n}` : kind), kind, vig: false, tplId: undefined as string | undefined, composed: false, designed: true, design,
    w, h: fh + 2, min: { w: 5, h: 6 }, ...(floor ? { floor } : {}), ...(wall ? { wall } : {}), ...(notches.length ? { notches } : {}), ...(exitAt !== undefined ? { exitAt } : {}), zone };
}

/** 자동 방 채우기(dress_room)는 비활성화되었다(#5735) — 호환 시그니처만 유지하는 no-op. */
export function dressEmptyRooms(_run: BuildRun, _mapId: string, _rooms: readonly { kind: string; id: string; purpose?: string }[], _notes: string[]): void {
  // 자동 채우기 비활성화
}
