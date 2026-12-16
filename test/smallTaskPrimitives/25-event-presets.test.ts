/** @vitest-environment happy-dom */
import { expect, it } from "vitest";
import { PrimitiveError, SELECT_EVENT_PAGE } from "@/editor/smallTask/primitives/errors";
import { runPrimitive } from "@/editor/smallTask/primitives/run";
import { PRIMITIVES } from "@/editor/smallTask/primitives/units/25-event-presets";
import { mapTarget, type SmallTaskTarget } from "@/editor/smallTask/target";
import { PASSIVE_MOVEMENT } from "@/editor/tools/eventCompile";
import { createInterpreter } from "@/player/interpreter";
import { isPassable, isPassableLanding } from "@/project/collision";
import { isTableOrDeskTile } from "@/project/counterTiles";
import { ensureSwitchVariableSlots } from "@/project/defaults/blankProject";
import { createBlankMap } from "@/project/defaults/defaultMaps";
import { doorstepArrival } from "@/project/doorEntries";
import { GOLD_MAX } from "@/project/economyValues";
import { resolveFootprintLanding } from "@/project/footprintLanding";
import { resolveEventPage } from "@/project/io/pageResolution";
import { deserialize, serialize } from "@/project/io/serialize";
import { mapDoorDefFor } from "@/project/mapDoorKinds";
import { projectWithEventRevision } from "@/project/projectClone";
import { startSession } from "@/project/session";
import type { Command, EventPage, GameEvent, Project } from "@/project/types";
import { jsonEqual } from "@/util/structuralJson";
import { createBlankProjectCopy, eventTarget, expectApplies, expectUndoRestores, loadFixture } from "./harness";

const selection = { rect: { x: 2, y: 2, w: 1, h: 1 } };
const invalidSelection = { rect: { ...selection.rect, w: 2 } };
const itemId = "item_potion";
const otherMapId = "map_preset_test_room";
const toRoom = { toMapId: otherMapId, toX: 3, toY: 3 };

function blankWithMap(): Project {
  const fixture = loadFixture("blank");
  const sample = createBlankProjectCopy();
  const project = {
    ...fixture,
    maps: sample.maps,
    mapTree: sample.mapTree,
    startMapId: sample.startMapId,
    startPos: sample.startPos,
    database: { ...fixture.database, items: sample.database.items },
  };
  ensureSwitchVariableSlots(project);
  return project;
}

function withRoom(project: Project) {
  const map = createBlankMap("안쪽 방", 8, 8);
  project.maps[otherMapId] = { ...map, id: otherMapId };
  project.mapTree.children.push({ mapId: otherMapId, children: [] });
  return project;
}

function checked(project: Project, target: SmallTaskTarget, id: string, args: Record<string, unknown>) {
  const map = project.maps[project.startMapId];
  const snapshot = structuredClone(map.events);
  const result = expectApplies(project, target, id, args, selection);
  expect(result.sentence).toMatch(/[가-힣].*\.$/u);
  expect(result.sentence).not.toMatch(/[{}\[\]]|\b(?:item_|map_|ev_|sw_)/u);
  expect(result.sentence.length).toBeLessThanOrEqual(80);
  expect(jsonEqual(map.events, snapshot)).toBe(true);
  return result;
}

function eventAt(project: Project, mapId = project.startMapId): GameEvent {
  return project.maps[mapId].events.find(event => event.x === selection.rect.x && event.y === selection.rect.y)!;
}

function runEvent(project: Project, event: GameEvent, session = startSession(project)) {
  const page = resolveEventPage(event, session);
  return createInterpreter(page?.commands ?? event.commands, session, project, { currentEventId: event.id });
}

function stockScenario() {
  const project = loadFixture("built");
  const eq = project.database.equipment[0]!;
  const merchant: GameEvent = {
    id: "ev_preset_test_merchant", name: "약초상", x: 2, y: 2, trigger: { kind: "action" },
    commands: [
      { kind: "text", body: "어서 와요." },
      { kind: "shop", itemIds: [eq.id], stock: [{ itemId: eq.id, priceOverride: 37 }], allowSell: false },
    ],
  };
  project.maps[project.startMapId].events.push(merchant);
  return { project, merchant, eq, target: eventTarget(project, project.startMapId, merchant.id) };
}

function doorScenario() {
  const project = withRoom(blankWithMap());
  const target = mapTarget(project, project.startMapId)!;
  const { after } = runPrimitive(project, target, "event.transfer.place", toRoom, selection);
  const door = eventAt(after);
  return { project: after, door, target: eventTarget(after, after.startMapId, door.id) };
}

it("주민을 선택 칸에 세우고 대사를 실행한 뒤 한 번에 되돌린다", async () => {
  const project = blankWithMap();
  const target = mapTarget(project, project.startMapId)!;
  const nearby: GameEvent = {
    id: "ev_existing_merchant", name: "잡화점 주인", x: 3, y: 2, trigger: { kind: "action" }, commands: [],
  };
  project.maps[project.startMapId].events.push(nearby);
  const args = { name: "나루 상인", dialogue: "배는 정오에 떠나요." };
  const id = "event.npc.place";
  const { after, sentence } = checked(project, target, id, args);
  expect(sentence).toBe("선택한 칸에 주민 「나루 상인」을 놓아요.");
  expect(after.maps[after.startMapId].events[0]).toBe(nearby);
  const npc = eventAt(after);
  expect(npc).toMatchObject({ name: args.name, x: 2, y: 2, placementRole: "npc", pages: [{ movement: { type: "fixed" } }] });
  expect(npc.pages![0].graphic.sprite?.id).toBeTruthy();
  expect(npc.pages![0].commands).toContainEqual({ kind: "text", speaker: args.name, body: args.dialogue });
  expect(runEvent(after, npc).start()).toMatchObject({ kind: "text", body: args.dialogue });
  expect(() => runPrimitive(project, target, id, args, invalidSelection)).toThrow("범위 밖");
  await expectUndoRestores(project, after, target);
});

it("받침이 없는 주민 이름에는 '를'을 붙인다", () => {
  const project = blankWithMap();
  const target = mapTarget(project, project.startMapId)!;
  const npc = PRIMITIVES.find(primitive => primitive.id === "event.npc.place")!;
  expect(npc.describe({ project, target, selection }, { name: "루나" })).toBe("선택한 칸에 주민 「루나」를 놓아요.");
});

it("상자는 포션 세 개를 한 번만 지급하고 한 작업으로 되돌린다", async () => {
  const project = blankWithMap();
  const target = mapTarget(project, project.startMapId)!;
  const id = "event.chest.place";
  const args = { itemId, count: 3 };
  const { after, sentence } = checked(project, target, id, args);
  const chest = eventAt(after);
  expect(sentence).toContain("3개");
  expect(chest.pages!.map(page => page.conditions)).toEqual([
    [{ kind: "selfSwitch", key: "A", value: false }],
    [{ kind: "selfSwitch", key: "A", value: true }],
  ]);
  expect(chest.pages![0].commands).toContainEqual({ kind: "changeItem", itemId, op: "+=", amount: 3 });
  const session = startSession(after);
  const initialCount = session.inventory[itemId] ?? 0;
  const interpreter = runEvent(after, chest, session);
  let result = interpreter.start();
  for (let step = 0; result.kind !== "done" && step < 12; step++) result = interpreter.resume();
  expect(result.kind).toBe("done");
  expect(session.inventory[itemId]).toBe(initialCount + 3);
  expect(runEvent(after, chest, session).start()).toMatchObject({ kind: "text", body: "상자는 비어 있다." });
  expect(() => runPrimitive(project, target, id, args, invalidSelection)).toThrow("범위 밖");
  expect(() => runPrimitive(project, target, id, { itemId: "item_missing" }, selection)).toThrow("찾을 수 없어요");
  await expectUndoRestores(project, after, target);
});

it.each(["addStock", "removeStock"] as const)("상점 상품 %s는 나머지 설정을 보존하고 되돌릴 수 있다", async operation => {
  const { project, merchant, eq, target } = stockScenario();
  const adding = operation === "addStock";
  const id = `event.shop.${operation}`;
  const args = adding ? { itemId, price: 21 } : { itemId: eq.id };
  const { after, sentence } = checked(project, target, id, args);
  expect(sentence).toContain(adding ? "기본 판매가 21골드로 진열해요" : "빼요");
  const saved = after.maps[after.startMapId].events.find(event => event.id === merchant.id)!;
  const itemIds = adding ? [eq.id, itemId] : [];
  expect(saved.commands).toEqual([
    merchant.commands[0],
    {
      kind: "shop", itemIds, allowSell: false,
      stock: adding ? [{ itemId: eq.id, priceOverride: 37 }, { itemId, priceOverride: 21 }] : [],
    },
  ]);
  const interpreter = runEvent(after, saved);
  expect(interpreter.start()).toMatchObject({ kind: "text", body: "어서 와요." });
  expect(interpreter.resume()).toMatchObject({ kind: "shop", itemIds });
  expect(() => runPrimitive(project, { ...target, x: 3 }, id, args)).toThrow("범위 밖");
  await expectUndoRestores(project, after, target);
});

it("상점 가격 상한은 저장 형식과 맞고, 초과하면 원본을 보존한다", () => {
  const { project, merchant, eq, target } = stockScenario();
  const id = "event.shop.addStock";
  const max = 999_999;
  const args = { itemId, price: max };
  const original = structuredClone(merchant.commands);
  expect(() => runPrimitive(project, target, id, { ...args, price: max + 1 })).toThrow(PrimitiveError);
  expect(merchant.commands).toEqual(original);

  const { after } = runPrimitive(project, target, id, args);
  const reloaded = deserialize(serialize(after));
  const saved = reloaded.maps[reloaded.startMapId].events.find(event => event.id === merchant.id)!;
  const interpreter = runEvent(reloaded, saved);
  interpreter.start();
  expect(interpreter.resume()).toMatchObject({ kind: "shop", items: [
    { itemId: eq.id }, { itemId, price: max },
  ] });
});

it.each(["last", "orphan", "empty"] as const)("진열 상태(%s)에서 상품을 빼면 재로드 뒤 다른 상품이 판매되는 경우 거절한다", mode => {
  const { project, merchant, eq, target } = stockScenario();
  const shop = merchant.commands[1] as Extract<Command, { kind: "shop" }>;
  shop.itemIds.push(itemId);
  if (mode === "orphan") shop.stock!.push({ itemId: project.database.items.find(item => item.id !== itemId)!.id });
  if (mode === "empty") shop.stock = [];
  const page: EventPage = {
    id: "p_preset_stock", name: "상점", conditions: [], graphic: { transparent: true },
    trigger: merchant.trigger, priority: "same", movement: PASSIVE_MOVEMENT, commands: merchant.commands,
  };
  merchant.pages = [page];
  merchant.commands = [];
  const original = structuredClone(page.commands);
  const interpreter = runEvent(project, merchant);
  interpreter.start();
  expect(interpreter.resume()).toMatchObject({ kind: "shop", items: (shop.stock ?? []).map(row => ({ itemId: row.itemId })) });
  expect(() => runPrimitive(project, target, "event.shop.removeStock", { itemId: eq.id }))
    .toThrow("상품 목록과 진열 설정이 서로 달라요");
  expect(page.commands).toEqual(original);
});

it("상점 상품을 뺀 뒤 저장해도 목록의 미진열 상품은 판매하지 않는다", () => {
  const { project, merchant, eq, target } = stockScenario();
  const unlisted = project.database.items.find(item => item.id !== itemId)!;
  const page: EventPage = {
    id: "p_preset_stock", name: "상점", conditions: [], graphic: { transparent: true },
    trigger: merchant.trigger, priority: "same", movement: PASSIVE_MOVEMENT, commands: [{
      kind: "shop", itemIds: [eq.id, itemId, unlisted.id], stock: [{ itemId: eq.id, priceOverride: 75 }, { itemId }],
    }],
  };
  merchant.pages = [page];
  merchant.commands = [];

  const { after } = runPrimitive(project, target, "event.shop.removeStock", { itemId });
  const reloaded = deserialize(serialize(after));
  expect(runEvent(reloaded, eventAt(reloaded)).start()).toMatchObject({
    kind: "shop", itemIds: [eq.id, unlisted.id], items: [{ itemId: eq.id, price: 75 }],
  });
});

it("선택한 상점 페이지의 여러 분기를 편집하고 기존 가격·계절·다른 페이지를 보존한다", async () => {
  const { project, merchant, eq } = stockScenario();
  const offer = { itemId, priceOverride: 5, priceBySeason: { winter: 12 }, seasons: ["winter"] as const, displayTileId: 0 };
  const firstShop: Command = { kind: "shop", itemIds: [itemId, eq.id], stock: [offer, { itemId: eq.id }], allowSell: false };
  const nestedShop: Command = { kind: "shop", itemIds: [eq.id], title: "밤 상점" };
  const inn: Command = { kind: "inn", price: 3, branchOnNotEnoughGold: true, notEnoughBranch: [nestedShop] };
  const choice: Command = {
    kind: "choices", options: [
      { text: "상점", branch: [firstShop] },
      { text: "숙박", branch: [inn] },
    ],
    cancelBehavior: "branch", cancelBranch: [{ kind: "text", body: "다음에 오세요." }],
  };
  const page: EventPage = {
    id: "p_selected_shop", name: "상점", conditions: [], graphic: { transparent: true },
    trigger: { kind: "action" }, priority: "below", movement: PASSIVE_MOVEMENT, commands: [choice],
  };
  const sibling = { ...page, id: "p_other_shop", commands: [{ kind: "shop", itemIds: [eq.id] }] } satisfies EventPage;
  merchant.pages = [page, sibling];
  const wholeEvent = eventTarget(project, project.startMapId, merchant.id);
  const target = eventTarget(project, project.startMapId, merchant.id, page.id);
  const id = "event.shop.addStock";
  expect(() => runPrimitive(project, wholeEvent, id, { itemId, price: 0 })).toThrow(SELECT_EVENT_PAGE);
  expect(() => runPrimitive(project, wholeEvent, "event.shop.removeStock", { itemId })).toThrow(SELECT_EVENT_PAGE);
  const { after } = checked(project, target, id, { itemId, price: 0 });
  const saved = after.maps[after.startMapId].events.find(event => event.id === merchant.id)!;
  expect(saved.pages![0]!.commands).toEqual([{ ...choice, options: [
    { text: "상점", branch: [{ ...firstShop, stock: [{ ...offer, priceOverride: 0 }, { itemId: eq.id }] }] },
    { text: "숙박", branch: [{ ...inn, notEnoughBranch: [{ ...nestedShop, itemIds: [eq.id, itemId], stock: [{ itemId: eq.id }, { itemId, priceOverride: 0 }] }] }] },
  ] }]);
  expect(saved.pages![1]).toBe(sibling);
  expect(saved.commands).toBe(merchant.commands);
  expect(() => runPrimitive(project, target, id, { itemId, price: GOLD_MAX + 1 })).toThrow(PrimitiveError);
  expect(() => runPrimitive(project, target, id, { itemId, pageId: sibling.id })).toThrow(PrimitiveError);
  await expectUndoRestores(project, after, target);

  const addedPage = saved.pages![0]!;
  const removed = runPrimitive(after, target, "event.shop.removeStock", { itemId }).after;
  const edited = removed.maps[removed.startMapId].events.find(event => event.id === merchant.id)!;
  expect(edited.pages![0]!.commands).toEqual([{ ...addedPage.commands[0], options: [
    { text: "상점", branch: [{ ...firstShop, itemIds: [eq.id], stock: [{ itemId: eq.id }] }] },
    { text: "숙박", branch: [{ ...inn, notEnoughBranch: [{ ...nestedShop, stock: [{ itemId: eq.id }] }] }] },
  ] }]);
  expect(edited.pages![1]).toBe(sibling);
});

it("없는 진열품과 상점 명령이 없는 페이지는 이유를 알려 주고 원본을 보존한다", () => {
  const { project, merchant, target } = stockScenario();
  expect(() => runPrimitive(project, target, "event.shop.removeStock", { itemId })).toThrow("팔고 있는 상품이 아니에요");
  const page: EventPage = {
    id: "p_quest", name: "의뢰", conditions: [], graphic: { transparent: true },
    trigger: { kind: "action" }, priority: "below", movement: PASSIVE_MOVEMENT, commands: [{ kind: "text", body: "길을 찾아 주세요." }],
  };
  const pagedMerchant = { ...merchant, pages: [page, { ...page, id: "p_shop", commands: merchant.commands }] };
  const paged = projectWithEventRevision(project, project.startMapId, merchant.id, pagedMerchant);
  const pageTarget = eventTarget(paged, project.startMapId, merchant.id, page.id);
  const original = structuredClone(pagedMerchant);
  expect(() => runPrimitive(paged, pageTarget, "event.shop.addStock", { itemId })).toThrow("상점을 찾을 수 없어요");
  expect(() => runPrimitive(paged, { ...pageTarget, pageId: "p_old" }, "event.shop.addStock", { itemId })).toThrow("페이지를 다시 선택");
  expect(pagedMerchant).toEqual(original);
});

it("표지판은 그림과 안내 한 줄을 저장하고 원래 칸을 복원한다", async () => {
  const project = blankWithMap();
  const target = mapTarget(project, project.startMapId)!;
  const id = "event.sign.place";
  const args = { text: "환영합니다. 북쪽은 시장입니다." };
  const { after, sentence } = checked(project, target, id, args);
  const sign = eventAt(after);
  expect(sentence).toContain("북쪽은 시장입니다.");
  expect(sign).toMatchObject({ name: "표지판", x: 2, y: 2, pages: [{ trigger: { kind: "action" }, commands: [{ kind: "text", body: args.text }] }] });
  expect(sign.pages![0].graphic.sprite?.id).toBeTruthy();
  expect(runEvent(after, sign).start()).toMatchObject({ kind: "text", body: args.text });
  expect(() => runPrimitive(project, target, id, args, invalidSelection)).toThrow("범위 밖");
  await expectUndoRestores(project, after, target);
});

it("표지판은 통행 가능한 칸도 사방이 이벤트로 막혀 있으면 거절한다", () => {
  const project = blankWithMap();
  const map = project.maps[project.startMapId];
  map.events = [[1, 2], [2, 1], [2, 3], [3, 2]].map(([x, y], index) => ({
    x, y, id: `blocker_${index}`, name: "장애물", trigger: { kind: "action" }, commands: [],
  }));
  const before = structuredClone(map.events);
  expect(() => runPrimitive(project, mapTarget(project, map.id)!, "event.sign.place",
    { text: "시장" }, selection)).toThrow("표지판을 읽을 수 없어요");
  expect(map.events).toEqual(before);
});

it("표지판은 배치 후 주인공 통행 사각을 가리는 자리만 남으면 거절한다", () => {
  const project = blankWithMap();
  project.system.playerFootprint = { width: 3, height: 1 };
  const map = project.maps[project.startMapId];
  const floor = map.lowerTiles[0]!;
  map.lowerTiles.fill(-1);
  for (let x = 0; x <= 4; x++) map.lowerTiles[2 * map.width + x] = floor;
  expect(() => runPrimitive(project, mapTarget(project, map.id)!, "event.sign.place",
    { text: "시장" }, selection)).toThrow("표지판을 읽을 수 없어요");
  expect(map.events).toEqual([]);
});

it.each(["벽", "탁자"])("표지판은 %s 주변에 읽을 자리가 있으면 고른 칸을 유지한다", surface => {
  const project = blankWithMap();
  const map = project.maps[project.startMapId];
  const floor = map.lowerTiles[0]!;
  map.lowerTiles.fill(-1);
  if (surface === "벽") {
    map.lowerTiles[2 * map.width + 3] = floor;
  } else {
    const tileset = project.tilesets[map.tilesetId];
    const tableTile = tileset.passability.findIndex((pass, idx) => pass && !pass.up && !pass.down && !pass.left && !pass.right && isTableOrDeskTile(tileset, idx));
    expect(tableTile).toBeGreaterThanOrEqual(0);
    project.tilesets = { ...project.tilesets, [map.tilesetId]: { ...tileset, counterTiles: [tableTile] } };
    map.lowerTiles[2 * map.width + 2] = floor;
    map.lowerTiles[2 * map.width + 3] = tableTile;
    map.lowerTiles[2 * map.width + 4] = floor;
    expect([[1, 2], [2, 1], [2, 3], [3, 2]].some(([x, y]) => isPassable(project, map, x, y))).toBe(false);
  }
  const target = mapTarget(project, map.id)!;
  const { after } = checked(project, target, "event.sign.place", { text: "시장" });
  expect(eventAt(after)).toMatchObject({ name: "표지판", x: 2, y: 2 });
  expect(after.maps[map.id].lowerTiles).toEqual(map.lowerTiles);
});

it("편도 출입구는 출발 칸만 쓰고 지정한 칸에 도착하며 한 번에 되돌린다", async () => {
  const project = withRoom(blankWithMap());
  const target = mapTarget(project, project.startMapId)!;
  const id = "event.transfer.place";
  const { after, sentence } = checked(project, target, id, toRoom);
  expect(sentence).toBe("「안쪽 방」으로 가는 출입구를 놓아요.");
  const gate = eventAt(after);
  const expected = { kind: "transfer", mapId: otherMapId, x: 3, y: 3, direction: "retain", fade: "black" };
  expect(gate.pages![0].commands).toEqual([expected]);
  expect(after.maps[otherMapId]).toBe(project.maps[otherMapId]);
  expect(runEvent(after, gate).start()).toMatchObject(expected);
  expect(() => runPrimitive(project, target, id, toRoom, invalidSelection)).toThrow("범위 밖");
  expect(() => runPrimitive(project, target, id, { ...toRoom, toMapId: "map_missing" }, selection)).toThrow("찾을 수 없어요");
  await expectUndoRestores(project, after, target);
});

it("편도 출입구의 착지 칸에서 고정 NPC가 유일한 길을 막으면 거절한다", () => {
  const project = withRoom(blankWithMap());
  const room = project.maps[otherMapId];
  const floor = room.lowerTiles[0]!;
  room.lowerTiles.fill(-1);
  for (const x of [3, 4, 5]) room.lowerTiles[3 * room.width + x] = floor;
  const page: EventPage = {
    id: "p_blocker", name: "길목", conditions: [], graphic: { transparent: true }, trigger: { kind: "action" },
    priority: "same", overlapForbidden: true, movement: PASSIVE_MOVEMENT, commands: [],
  };
  const blocker: GameEvent = { id: "ev_blocker", name: "경비", x: 4, y: 3, trigger: page.trigger, commands: [], pages: [page] };
  room.events.push(blocker);
  const target = mapTarget(project, project.startMapId)!;

  expect(isPassableLanding(project, room, 3, 3)).toBe(true);
  expect(() => runPrimitive(project, target, "event.transfer.place", toRoom, selection)).toThrow("걸어서 나갈 수 있어야 해요");
  expect(project.maps[project.startMapId].events).toEqual([]);
  const cleared = projectWithEventRevision(project, room.id, blocker.id, { ...blocker, pages: [{ ...page, priority: "below" }] });
  expect(runPrimitive(cleared, target, "event.transfer.place", toRoom, selection).after.maps[otherMapId]).toBe(cleared.maps[otherMapId]);
});

it("편도 출입구는 다중 칸 주인공이 밀려나는 착지를 거절하고 통행 행을 따른다", () => {
  const project = withRoom(blankWithMap());
  const room = project.maps[otherMapId];
  const footprint = { width: 1, height: 2 };
  project.system.playerFootprint = footprint;
  room.lowerTiles[2 * room.width + 3] = -1;
  const target = mapTarget(project, project.startMapId)!;
  expect(resolveFootprintLanding(project, room, startSession(project), {}, 3, 3, footprint)).not.toEqual({ x: 3, y: 3 });
  expect(() => runPrimitive(project, target, "event.transfer.place", toRoom, selection)).toThrow("정확히 도착해");
  expect(project.maps[project.startMapId].events).toEqual([]);
  const narrowPassage = { ...project, system: { ...project.system, playerPassRows: 1 } };
  const { after } = runPrimitive(narrowPassage, target, "event.transfer.place", toRoom, selection);
  expect(runEvent(after, eventAt(after)).start()).toMatchObject({ kind: "transfer", x: 3, y: 3 });
});

it("편도 출입구는 옛 문 발판으로 보정되는 착지를 거절한다", () => {
  const project = withRoom(blankWithMap());
  const room = project.maps[otherMapId];
  room.doors = [mapDoorDefFor("swing", { x: 3, y: 1, w: 1, h: 1 })];
  room.events.push({
    id: "ev_doorstep", name: "돌아가는 문", x: 3, y: 2, trigger: { kind: "playerTouch" },
    commands: [{ kind: "transfer", mapId: project.startMapId, x: 1, y: 1 }],
  });
  const target = mapTarget(project, project.startMapId)!;

  expect(doorstepArrival(project, room, 3, 3, project.startMapId)).toMatchObject({ x: 3, y: 2, moved: true });
  expect(() => runPrimitive(project, target, "event.transfer.place", toRoom, selection)).toThrow("정확히 도착해");
});

it("양쪽 출입구를 쓰는 왕복 요청은 선택한 한 칸의 범위 가드가 거절한다", async () => {
  const project = withRoom(blankWithMap());
  const target = mapTarget(project, project.startMapId)!;
  const id = "event.transfer.placePair";
  const original = Object.values(project.maps).map(map => map.events.length);
  const pair = PRIMITIVES.find(primitive => primitive.id === id)!;
  const ctx = { project, target, selection };
  expect(pair.describe(ctx, toRoom)).toBe("「안쪽 방」과 오가는 출입구를 놓아요.");
  expect(() => runPrimitive(project, target, id, toRoom, selection)).toThrow(/범위 밖.*두 곳을 고치는 일/u);
  expect(() => pair.apply(ctx, toRoom)).toThrow(/범위 밖.*두 곳을 고치는 일/u);
  expect(Object.values(project.maps).map(map => map.events.length)).toEqual(original);
  const { after: one } = runPrimitive(project, target, "event.transfer.place", toRoom, selection);
  const returnTarget = mapTarget(one, otherMapId)!;
  const { after: both } = runPrimitive(one, returnTarget, "event.transfer.place", {
    toMapId: project.startMapId, toX: 3, toY: 2,
  }, selection);
  expect(both.maps[project.startMapId].events).toHaveLength(original[0] + 1);
  expect(both.maps[otherMapId].events).toHaveLength(original[1] + 1);
  await expectUndoRestores(one, both, returnTarget);
});

it("나중 페이지의 발자국까지 확인해 배치와 출입구 도착을 거절한다", () => {
  const { project, door } = doorScenario();
  const room = project.maps[otherMapId];
  const original = door.pages![0]!;
  const prop = { ...door, id: "ev_wide_prop", x: 3, y: 4, pages: [
    { ...original, id: "p_small", commands: [] },
    { ...original, id: "p_wide", footprint: { width: 3, height: 2 }, commands: [] },
  ] };
  const revised = projectWithEventRevision(project, room.id, prop.id, prop);
  const destinationTarget = mapTarget(revised, otherMapId)!;
  const cell = { rect: { x: 3, y: 3, w: 1, h: 1 } };
  expect(() => runPrimitive(revised, destinationTarget, "event.chest.place", { gold: 10 }, cell)).toThrow("이미 이벤트가 있어요");
  expect(() => runPrimitive(revised, mapTarget(revised, revised.startMapId)!, "event.transfer.place", toRoom, {
    rect: { ...selection.rect, x: 5 },
  })).toThrow("도착할 수 있는 빈 칸");
  expect(revised.maps[room.id].events).toEqual([prop]);
  expect(room.events).toEqual([]);
});

it("막힌 선택 칸에 놓는 상자와 출입구는 주변 칸으로 옮기지 않고 거절한다", () => {
  const project = withRoom(blankWithMap());
  const map = project.maps[project.startMapId];
  const floor = map.lowerTiles[0]!;
  map.lowerTiles.fill(-1);
  map.lowerTiles[5 * map.width + 5] = floor;
  const target = mapTarget(project, map.id)!;
  expect(() => runPrimitive(project, target, "event.chest.place", { gold: 50 }, selection)).toThrow(PrimitiveError);
  expect(() => runPrimitive(project, target, "event.transfer.place", toRoom, selection)).toThrow(PrimitiveError);
  expect(map.events).toEqual([]);
});

it.each([
  ["event.npc.place", { name: "   " }],
  ["event.chest.place", { count: 100, itemId }],
  ["event.chest.place", { gold: GOLD_MAX + 1 }],
  ["event.sign.place", { text: " \n " }],
  ["event.transfer.place", { ...toRoom, toX: 8 }],
  ["event.transfer.place", { ...toRoom, toX: 2.5 }],
] as const)("잘못된 %s 입력에는 한국어 거절을 반환한다", (id, args) => {
  const project = withRoom(blankWithMap());
  expect(() => runPrimitive(project, mapTarget(project, project.startMapId)!, id, args, selection)).toThrow(PrimitiveError);
  expect(project.maps[project.startMapId].events).toEqual([]);
});

it("문 잠금은 기존 조건과 이동을 보존하며 열쇠가 있을 때 통과시킨다", async () => {
  const { project, door, target } = doorScenario();
  const switchId = project.switches[0]!.id;
  const opening = door.pages![0];
  opening.conditions = [{ kind: "switch", switchId, value: true }];
  const id = "event.door.setLock";
  const args = { itemId, text: "열쇠가 필요하다." };
  const { after, sentence } = checked(project, target, id, args);
  const locked = eventAt(after);
  expect(sentence).toContain("있어야 문이 열리게");
  expect(locked.pages![0]).toEqual(opening);
  expect(locked.pages![1].conditions).toEqual([
    ...opening.conditions, { kind: "not", condition: { kind: "item", itemId, present: true } },
  ]);
  expect(locked.pages![1].conditions[0]).not.toBe(opening.conditions[0]);
  const session = startSession(after);
  session.inventory[itemId] = 0;
  expect(resolveEventPage(locked, session)).toBeUndefined();
  session.switches[switchId] = true;
  expect(runEvent(after, locked, session).start()).toMatchObject({ kind: "text", body: args.text });
  session.inventory[itemId] = 1;
  expect(runEvent(after, locked, session).start()).toMatchObject({ kind: "transfer", mapId: otherMapId });
  const again = runPrimitive(after, target, id, args);
  expect(again.after.maps[after.startMapId].events).toEqual(after.maps[after.startMapId].events);
  expect(() => runPrimitive(project, { ...target, x: 4 }, id, args)).toThrow("범위 밖");
  expect(() => runPrimitive(project, target, id, { switchId: "sw_missing" })).toThrow("스위치를 찾을 수 없어요");
  await expectUndoRestores(project, after, target);
});

it("문을 다시 잠글 때 앞뒤 페이지와 기존 명령을 보존하고 잠금만 갱신한다", () => {
  const { project, door } = doorScenario();
  const original = door.pages![0]!;
  const switchId = project.switches[0]!.id;
  const later: EventPage = {
    ...original, id: "p_later", conditions: [{ kind: "switch", switchId, value: true }],
    commands: [{ kind: "text", body: "수리 중에는 다른 문을 써 주세요." }],
  };
  door.pages!.push(later);
  const id = "event.door.setLock";
  const target = mapTarget(project, project.startMapId, door.id)!;
  const after = runPrimitive(project, target, id, { itemId }).after;
  const replaced = runPrimitive(after, target, id, { switchId, text: "문이 굳게 닫혔어요." }).after;
  const pages = eventAt(replaced).pages!;
  expect(pages).toHaveLength(3);
  expect(pages[0]).toBe(original);
  expect(pages[1]).toMatchObject({ conditions: [{ kind: "not", condition: { kind: "switch", switchId, value: true } }] });
  expect(pages[2]).toBe(later);
  const session = startSession(replaced);
  expect(runEvent(replaced, eventAt(replaced), session).start()).toMatchObject({ kind: "text", body: "문이 굳게 닫혔어요." });
  session.switches[switchId] = true;
  expect(resolveEventPage(eventAt(replaced), session)).toBe(later);
});

it("기존 잠금 페이지와 식별자가 겹치거나 분기에서 이동하면 원본을 보존하며 거절한다", () => {
  const { project, door, target } = doorScenario();
  const original = door.pages![0]!;
  const custom: EventPage = {
    ...original, id: `${original.id}_preset_locked`, commands: [{ kind: "text", body: "별도로 만든 안내입니다." }],
  };
  door.pages!.push(custom);
  const id = "event.door.setLock";
  expect(() => runPrimitive(project, target, id, { itemId })).toThrow("잠금 페이지를 구분할 수 없어요");
  expect(door.pages).toEqual([original, custom]);

  const branched: EventPage = {
    ...original, id: "p_branch", commands: [{ kind: "choices", options: [{ text: "나가기", branch: original.commands }], cancelBehavior: "disallow" }],
  };
  const branchedDoor = { ...door, pages: [original, branched] };
  const revised = projectWithEventRevision(project, project.startMapId, door.id, branchedDoor);
  expect(() => runPrimitive(revised, target, id, { itemId })).toThrow("분기, 다른 이벤트 호출, 페이지 밖 명령");
  expect(door.pages).toEqual([original, custom]);
  expect(branchedDoor.pages).toEqual([original, branched]);
});

it("페이지 하나를 골랐을 때는 다른 페이지를 추가하거나 이미 있는 잠금을 바꾸지 않는다", () => {
  const { project, door, target: eventTarget } = doorScenario();
  const first = door.pages![0]!;
  const target = mapTarget(project, project.startMapId, door.id, first.id)!;
  const id = "event.door.setLock";
  expect(() => runPrimitive(project, target, id, { itemId })).toThrow("맵에서 문 이벤트 전체를 골라 주세요");
  expect(door.pages).toEqual([first]);

  const { after } = runPrimitive(project, eventTarget, id, { itemId });
  const pages = structuredClone(eventAt(after).pages);
  expect(() => runPrimitive(after, target, id, { itemId, text: "새 잠금 안내" })).toThrow("범위 밖");
  expect(eventAt(after).pages).toEqual(pages);
});

it("다른 페이지가 공용 이벤트와 맵 이벤트를 거쳐서 이동하면 잠금을 거절한다", () => {
  const { project, door, target } = doorScenario();
  const open = door.pages![0]!;
  const relayId = "ev_preset_relay";
  const commonId = "ce_preset_relay";
  const relay: GameEvent = {
    id: relayId, name: "이동 중계", x: 6, y: 6, trigger: { kind: "action" }, commands: [...open.commands],
  };
  project.maps[project.startMapId].events.push(relay);
  const withRelay = { ...project, commonEvents: [...project.commonEvents, {
    id: commonId, name: "문 이동", trigger: "none",
    commands: [{ kind: "callMapEvent", eventId: relayId }, { kind: "callCommonEvent", commonEventId: commonId }],
  }] } satisfies Project;
  const later: EventPage = {
    ...open, id: "p_preset_indirect_transfer", commands: [{ kind: "callCommonEvent", commonEventId: commonId }],
  };
  door.pages!.push(later);
  const original = structuredClone(project.maps[project.startMapId].events);
  expect(() => runPrimitive(withRelay, target, "event.door.setLock", { itemId })).toThrow("다른 이벤트 호출");
  expect(project.maps[project.startMapId].events).toEqual(original);
});

it("다른 페이지에서 저장한 위치로도 이동할 수 있으면 잠금을 거절한다", () => {
  const { project, door, target } = doorScenario();
  door.pages!.push({ ...door.pages![0]!, id: "p_return", commands: [{ kind: "recallParty", partySetId: "return" }] });
  expect(() => runPrimitive(project, target, "event.door.setLock", { itemId })).toThrow("이동할 수 있어요");
});

it.each<Command>([
  { kind: "recallParty", partySetId: "return" },
  { kind: "m2Command", commandId: "m2-223-teleport-menu", fields: {} },
])("인접한 이동 이벤트의 목적지가 런타임에 정해지면 ($kind) 잠금을 거절한다", command => {
  const { project, door, target } = doorScenario();
  const map = project.maps[project.startMapId];
  map.events.push({ id: "ev_nearby_exit", name: "옆길", x: door.x + 1, y: door.y, trigger: { kind: "action" }, commands: [command] });
  const before = structuredClone(map.events);
  expect(() => runPrimitive(project, target, "event.door.setLock", { itemId })).toThrow("붙어 있는 이동 칸");
  expect(map.events).toEqual(before);
});

it.each([false, "false"] as const)("옆 순간이동 메뉴의 이동 설정이 %s면 문 잠금의 범위를 넓히지 않는다", transfer => {
  const { project, door, target } = doorScenario();
  project.maps[project.startMapId].events.push({
    id: "ev_nearby_menu", name: "장소 선택", x: door.x + 1, y: door.y, trigger: { kind: "action" },
    commands: [{ kind: "m2Command", commandId: "m2-223-teleport-menu", fields: { transfer } }],
  });
  expect(runPrimitive(project, target, "event.door.setLock", { itemId }).after.maps[project.startMapId].events[0].pages).toHaveLength(2);
});

it("문 잠금은 저장 후에도 안내를 닫으면 물러나고 같은 페이지 잠금을 다시 적용할 수 있다", () => {
  const { project, target } = doorScenario();
  const id = "event.door.setLock";
  const { after } = runPrimitive(project, target, id, { itemId });
  const reloaded = deserialize(serialize(after));
  const door = eventAt(reloaded);
  const session = startSession(reloaded);
  session.inventory[itemId] = 0;
  const interpreter = runEvent(reloaded, door, session);
  expect(interpreter.start()).toMatchObject({ kind: "text", body: "문이 잠겨 있다." });
  expect(interpreter.resume()).toMatchObject({ kind: "moveEvent", eventId: "@player", moves: [{ kind: "move" }], wait: true });
  expect(interpreter.resume()).toMatchObject({ kind: "done" });
  const updated = runPrimitive(reloaded, target, id, { itemId, text: "열쇠를 가져오세요." }).after;
  expect(eventAt(updated).pages).toHaveLength(2);
  expect(runEvent(updated, eventAt(updated), session).start()).toMatchObject({ kind: "text", body: "열쇠를 가져오세요." });
});

it.each(["auto", "parallel"] as const)("자동 이동(%s)은 잠금 안내가 반복될 수 있어 거절한다", kind => {
  const { project, door, target } = doorScenario();
  door.pages![0]!.trigger = { kind };
  const pages = structuredClone(door.pages);
  expect(() => runPrimitive(project, target, "event.door.setLock", { itemId })).toThrow("잠금 안내가 반복될 수 있으니");
  expect(door.pages).toEqual(pages);
});

it("마왕 프로젝트의 여러 칸짜리 출구 잠금은 다른 이벤트까지 바꾸므로 거절한다", () => {
  const project = loadFixture("maou");
  const map = Object.values(project.maps).find(candidate =>
    candidate.events.some(event => event.id.startsWith("ev_mk_pk_exit_")))!;
  const door = map.events.find(event => event.id.startsWith("ev_mk_pk_exit_"))!;
  const target = mapTarget(project, map.id, door.id)!;
  const before = structuredClone(map.events);
  expect(() => runPrimitive(project, target, "event.door.setLock", {
    switchId: project.switches[0].id,
  })).toThrow("범위 밖");
  expect(map.events).toEqual(before);
}, 600_000);
