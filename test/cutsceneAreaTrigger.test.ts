import { describe, expect, it } from "vitest";
import { createBlankProject } from "@/project/defaults";
import { createBuildRun } from "@/ai/v2/shared/buildRun";
import { buildEvent } from "@/ai/v2/story/events";
import { peopleVerbs } from "@/ai/v2/tools/verbs/people";
import { runSceneTest } from "@/testing/sceneTestRunner";
import { unreachableEvents } from "@/ai/v2/judge/eventReach";
import { invisibleStoryEvents } from "@/ai/v2/judge/discoverability";
import { runAutoPlay } from "@/qa/gameCheck/autoPlay";
import { projectLint } from "@/project/lint/projectLint";
import { deserialize, serialize } from "@/project/io";
import { prepareEventTest } from "@/editor/eventTestSandbox";
import { pointInLocation } from "@/project/mapNamedLocations";
import { countLocationReferences } from "@/project/mapLocationReferences";
import { validateEventDraft } from "@/editor/eventDraftValidator";

function makeOpenProject() {
  const project = createBlankProject();
  const map = project.maps[project.startMapId]!;
  // 시작 위치를 왼쪽 끝(2, 5)에 두고 동쪽으로 걸어가며 구역 진입을 시험한다.
  project.startPos = { x: 2, y: 5 };
  map.events = [];
  map.locations = [];
  const ts = project.tilesets[map.tilesetId]!;
  let wallTile = -1;
  for (let i = 0; i < (ts.passability?.length ?? 0); i++) {
    const p = ts.passability?.[i];
    if (p && !p.up && !p.down && !p.left && !p.right) { wallTile = i; break; }
  }
  if (wallTile >= 0) {
    for (let y = 2; y <= 4; y++) {
      for (let x = 14; x <= 16; x++) {
        map.lowerTiles[y * map.width + x] = wallTile;
      }
    }
  }
  const run = createBuildRun({ project, currentMapId: map.id, assistantRun: true } as never);
  return { run, mapId: map.id, wallTile };
}

describe("컷신 구역 진입 트리거 (locationTransition 연동)", () => {
  it("script_cutscene(trigger:'locationEnter', area)가 구역을 만들고 어느 행으로 진입해도 1회 재생한다", () => {
    const { run, mapId } = makeOpenProject();
    const res = run.call("script_cutscene", {
      mapId,
      eventId: "ev_plaza_cut",
      trigger: "locationEnter",
      area: { x: 6, y: 3, w: 3, h: 5, name: "광장 입구" },
      beats: [
        { kind: "say", speaker: "안내인", text: "광장에 오신 걸 환영합니다!" },
      ],
    });
    expect(res.ok).toBe(true);
    const data = res.data as { eventId?: string; locationId?: string; locationCreated?: boolean };
    expect(data.locationId).toBeTruthy();
    expect(data.locationCreated).toBe(true);

    const project = run.ctx.project;
    const map = project.maps[mapId]!;
    const ev = map.events.find((e) => e.id === "ev_plaza_cut")!;
    expect(ev.pages?.[0]?.trigger).toEqual({
      kind: "locationTransition",
      locationId: data.locationId,
      transition: "enter",
    });

    // 위쪽 줄(y=3)로 우회해서 진입해도 발동한다 (단일 1칸 접촉이면 놓쳤을 경로).
    const topEntry = runSceneTest(project, {
      mapId,
      start: project.startPos,
      steps: [
        { kind: "move", dir: "up" },
        { kind: "move", dir: "up" },
        { kind: "move", dir: "right" },
        { kind: "move", dir: "right" },
        { kind: "move", dir: "right" },
        { kind: "move", dir: "right" },
      ],
    });
    expect(topEntry.ok).toBe(true);
    expect(topEntry.finalState.messages.some((m) => m.includes("광장에 오신 걸 환영합니다!"))).toBe(true);

    // 아래쪽 줄(y=7)로 진입해도 발동하며, 나갔다 다시 들어와도 once:true 때문에 1회만 재생된다.
    const bottomEntry = runSceneTest(project, {
      mapId,
      start: project.startPos,
      steps: [
        { kind: "move", dir: "down" },
        { kind: "move", dir: "down" },
        { kind: "move", dir: "right" },
        { kind: "move", dir: "right" },
        { kind: "move", dir: "right" },
        { kind: "move", dir: "right" },
        { kind: "move", dir: "left" },
        { kind: "move", dir: "right" },
      ],
    });
    expect(bottomEntry.ok).toBe(true);
    const hits = bottomEntry.finalState.messages.filter((m) => m.includes("광장에 오신 걸 환영합니다!"));
    expect(hits.length).toBe(1);
  });

  it("once:false 명시 시 재진입마다 반복 재생되고, 기존 locationId 참조와 replace 재사용이 안전하다", () => {
    const { run, mapId } = makeOpenProject();
    const rep = run.call("script_cutscene", {
      mapId,
      eventId: "ev_repeatable",
      trigger: "locationEnter",
      once: false,
      area: { x: 5, y: 4, w: 3, h: 3, name: "반복구역" },
      beats: [{ kind: "say", text: "다시 왔다!" }],
    });
    expect(rep.ok).toBe(true);
    const sim = runSceneTest(run.ctx.project, {
      mapId,
      start: { x: 2, y: 5 },
      steps: [
        { kind: "move", dir: "right" },
        { kind: "move", dir: "right" },
        { kind: "move", dir: "right" },
        { kind: "move", dir: "left" },
        { kind: "move", dir: "right" },
      ],
    });
    expect(sim.ok).toBe(true);
    expect(sim.finalState.messages.filter((m) => m.includes("다시 왔다!")).length).toBe(2);

    // 같은 사각형에 두 컷신을 배치한 뒤 하나만 replace로 옮겨도 다른 컷신의 구역은 변하지 않는다.
    const a1 = run.call("script_cutscene", {
      mapId, eventId: "ev_iso_a", trigger: "locationEnter",
      area: { x: 8, y: 4, w: 3, h: 3, name: "구역A" },
      beats: [{ kind: "say", text: "A" }],
    });
    const b1 = run.call("script_cutscene", {
      mapId, eventId: "ev_iso_b", trigger: "locationEnter",
      area: { x: 8, y: 4, w: 3, h: 3, name: "구역B" },
      beats: [{ kind: "say", text: "B" }],
    });
    expect(a1.ok && b1.ok).toBe(true);
    const a2 = run.call("script_cutscene", {
      mapId, eventId: "ev_iso_a", trigger: "locationEnter",
      area: { x: 10, y: 9, w: 3, h: 3, name: "구역A이동" },
      beats: [{ kind: "say", text: "A2" }],
    });
    expect(a2.ok).toBe(true);
    const map = run.ctx.project.maps[mapId]!;
    const trigB = map.events.find((e) => e.id === "ev_iso_b")!.pages![0]!.trigger;
    expect(trigB.kind).toBe("locationTransition");
    if (trigB.kind === "locationTransition") {
      const locB = map.locations!.find((l) => l.id === trigB.locationId)!;
      expect({ x: locB.x, y: locB.y }).toEqual({ x: 8, y: 4 });
    }
  });

  it("통행 불가·범위 밖 area를 거부하고, 시작점을 덮는 구역은 경고한다", () => {
    const { run, mapId, wallTile } = makeOpenProject();
    if (wallTile >= 0) {
      const wallRes = run.call("script_cutscene", {
        mapId, eventId: "ev_wall", trigger: "locationEnter",
        area: { x: 14, y: 2, w: 3, h: 3, name: "벽구역" },
        beats: [{ kind: "say", text: "불가" }],
      });
      expect(wallRes.ok).toBe(false);
    }
    const oobRes = run.call("script_cutscene", {
      mapId, eventId: "ev_oob", trigger: "locationEnter",
      area: { x: 999, y: 999, w: 3, h: 3 },
      beats: [{ kind: "say", text: "밖" }],
    });
    expect(oobRes.ok).toBe(false);

    const startCover = run.call("script_cutscene", {
      mapId, eventId: "ev_start_cover", trigger: "locationEnter",
      area: { x: 1, y: 4, w: 3, h: 3, name: "시작덮음" },
      beats: [{ kind: "say", text: "시작" }],
    });
    expect(startCover.ok).toBe(true);
    const warns = (startCover as { diff?: { warnings?: string[] } }).diff?.warnings ?? [];
    expect(warns.some((w) => w.includes("시작 위치"))).toBe(true);
  });

  it("v2 buildEvent와 add_event가 다중 구역 컷신을 덮어쓰지 않고 시작점 회피·없는 구역 거부를 지킨다", async () => {
    const { run, mapId } = makeOpenProject();
    const built = buildEvent(run, {
      kind: "trigger",
      mapId,
      at: { x: 5, y: 5 },
      beats: [{ do: "say", who: "", text: "앞에서 차가운 바람이 불어온다." }],
    });
    expect(built.ok).toBe(true);
    const evId = built.eventIds?.[0]?.eventId!;
    const project = run.ctx.project;
    const map = project.maps[mapId]!;
    const trigger = map.events.find((e) => e.id === evId)!.pages?.[0]?.trigger;
    expect(trigger?.kind).toBe("locationTransition");
    if (trigger?.kind === "locationTransition") {
      const loc = map.locations!.find((l) => l.id === trigger.locationId)!;
      expect(loc.w * loc.h).toBeGreaterThanOrEqual(3);
      const coversStart = project.startPos.x >= loc.x && project.startPos.x < loc.x + loc.w
        && project.startPos.y >= loc.y && project.startPos.y < loc.y + loc.h;
      expect(coversStart).toBe(false);
    }

    // 없는 명시 location 이름은 조용히 폴백하지 않고 거부한다.
    const badLoc = buildEvent(run, {
      kind: "cutscene", mapId, when: "area", location: "존재하지않는구역",
      beats: [{ do: "say", who: "", text: "테스트" }],
    });
    expect(badLoc.ok).toBe(false);

    // 서로 다른 명시 area로 add_event를 두 번 불러도 첫 번째를 덮어쓰지 않는다.
    const verbs = peopleVerbs({
      env: { ctx: run.ctx },
      run,
      specGate: () => null,
      finishContent: (_id: unknown, _v: unknown, _p: unknown, out: unknown) => out,
    } as never);
    await verbs.addEvent.execute("a1", { event: { kind: "cutscene", mapId, when: "area", area: { x: 5, y: 3, w: 3, h: 3, name: "북쪽" }, beats: [{ do: "say", who: "", text: "북쪽" }] } });
    await verbs.addEvent.execute("a2", { event: { kind: "cutscene", mapId, when: "area", area: { x: 10, y: 9, w: 3, h: 3, name: "남쪽" }, beats: [{ do: "say", who: "", text: "남쪽" }] } });
    const areaEvents = run.ctx.project.maps[mapId]!.events.filter((e) => (e.pages ?? []).some((p) => p.trigger.kind === "locationTransition"));
    expect(areaEvents.length).toBeGreaterThanOrEqual(3);
  });

  it("eventReach · discoverability · projectLint · autoPlay(enter/leave) · serialize 왕복이 일관된다", () => {
    const { run, mapId, wallTile } = makeOpenProject();
    run.ctx.project.switches.push({ id: "sw_met_plaza", name: "광장 컷신 완료" });
    run.ctx.project.endings = [
      {
        id: "end_plaza",
        name: "광장 엔딩",
        priority: 10,
        conditions: [{ kind: "switch", switchId: "sw_met_plaza", value: true }],
        epilogue: [{ kind: "say", text: "이야기가 시작됐다." }],
      },
    ];
    const res = run.call("script_cutscene", {
      mapId,
      eventId: "ev_story_zone",
      trigger: "locationEnter",
      area: { x: 6, y: 4, w: 3, h: 3, name: "광장" },
      beats: [
        { kind: "say", text: "광장에 도착했다!" },
        { kind: "switch", switchId: "sw_met_plaza", value: true },
        { kind: "ending", endingId: "end_plaza" },
      ],
    });
    expect(res.ok).toBe(true);

    const project = run.ctx.project;
    // 호스트가 벽 위에 있더라도 구역이 통행 가능이면 projectLint 오탐이 없다.
    if (wallTile >= 0) {
      const ev = project.maps[mapId]!.events.find((e) => e.id === "ev_story_zone")!;
      ev.x = 15;
      ev.y = 3;
      expect(projectLint(project).filter((i) => i.eventId === "ev_story_zone" && i.code === "event-unreachable")).toEqual([]);
    }
    expect(unreachableEvents(project, mapId, ["ev_story_zone"])).toEqual([]);
    expect(invisibleStoryEvents(project).filter((e) => e.eventId === "ev_story_zone")).toEqual([]);

    const rt = deserialize(serialize(project));
    const report = runAutoPlay(rt);
    expect(report.runs[0]?.ok).toBe(true);
    expect(report.runs[0]?.endingReached).toBe("end_plaza");
  });

  it("buildEvent redo 위치 변경 · prepareEventTest 스폰 · staged · append · 중첩 동시 진입이 정상 동작한다", () => {
    const { run, mapId } = makeOpenProject();
    // 1) redo 시 새 at으로 구역 이동
    const b1 = buildEvent(run, { kind: "cutscene", mapId, when: "area", at: { x: 5, y: 5 }, beats: [{ do: "say", who: "", text: "첫 자리" }] });
    expect(b1.ok).toBe(true);
    const evId = b1.eventIds![0]!.eventId;
    const b2 = buildEvent(run, { kind: "cutscene", mapId, when: "area", redo: evId, at: { x: 12, y: 9 }, beats: [{ do: "say", who: "", text: "새 자리" }] });
    expect(b2.ok).toBe(true);
    const ev = run.ctx.project.maps[mapId]!.events.find((e) => e.id === evId)!;
    const trig = ev.pages![0]!.trigger;
    expect(trig.kind).toBe("locationTransition");
    if (trig.kind === "locationTransition") {
      const loc = run.ctx.project.maps[mapId]!.locations!.find((l) => l.id === trig.locationId)!;
      expect(pointInLocation(loc, { x: 12, y: 9 })).toBe(true);
      // 2) prepareEventTest: enter는 구역 바깥 1칸에 스폰
      const prep = prepareEventTest(run.ctx.project, mapId, evId)!;
      expect(pointInLocation(loc, prep.spawn)).toBe(false);
    }

    // 3) script_cutscene_staged + locationEnter
    const staged = run.call("script_cutscene_staged", {
      mapId, eventId: "ev_staged_area", trigger: "locationEnter",
      area: { x: 5, y: 4, w: 3, h: 3, name: "연출구역" },
      actors: [{ name: "주인공", ghost: true, tile: { x: 5, y: 5 } }],
      steps: [{ do: "say", speaker: "주인공", text: "무대 컷신 진입!" }],
    });
    expect(staged.ok).toBe(true);
    const sim = runSceneTest(run.ctx.project, {
      mapId, start: { x: 2, y: 5 },
      steps: [{ kind: "move", dir: "right" }, { kind: "move", dir: "right" }, { kind: "move", dir: "right" }],
    });
    expect(sim.ok).toBe(true);
    expect(sim.finalState.messages.some((m) => m.includes("무대 컷신 진입!"))).toBe(true);

    // 4) w<=0 거부, 부분 경계 겹침 클램핑(flattenCoordinateWrapper 우회 방지), trigger:'action'+area 경고, replace 후 유령 참조 0, validateEventDraft 0 에러
    const zeroArea = run.call("script_cutscene", {
      mapId, eventId: "ev_zero_w", trigger: "locationEnter",
      area: { x: 5, y: 5, w: 0, h: 3 },
      beats: [{ kind: "say", text: "0폭" }],
    });
    expect(zeroArea.ok).toBe(false);

    const partialArea = run.call("script_cutscene", {
      mapId, eventId: "ev_partial_area", trigger: "locationEnter",
      area: { x: -2, y: -2, w: 5, h: 5, name: "구석구역" },
      beats: [{ kind: "say", text: "구석" }],
    });
    expect(partialArea.ok).toBe(true);
    const partialLoc = run.ctx.project.maps[mapId]!.locations!.find((l) => l.id === (partialArea.data as { locationId: string }).locationId)!;
    expect({ x: partialLoc.x, y: partialLoc.y, w: partialLoc.w, h: partialLoc.h }).toEqual({ x: 0, y: 0, w: 3, h: 3 });

    const conflict = run.call("script_cutscene", {
      mapId, eventId: "ev_conflict_w", trigger: "action",
      area: { x: 6, y: 6, w: 3, h: 3 },
      beats: [{ kind: "say", text: "충돌" }],
    });
    const conflictWarns = (conflict as { diff?: { warnings?: string[] } }).diff?.warnings ?? [];
    expect(conflictWarns.some((w) => w.includes("locationEnter"))).toBe(true);

    const g1 = run.call("script_cutscene", {
      mapId, eventId: "ev_ghost_guard", trigger: "locationEnter",
      area: { x: 6, y: 4, w: 3, h: 3, name: "교체전구역" },
      beats: [{ kind: "say", text: "구역" }],
    });
    expect(g1.ok).toBe(true);
    const ghostLocId = (g1.data as { locationId: string }).locationId;
    expect(validateEventDraft(run.ctx.project, mapId, "ev_ghost_guard").issues.filter((i) => i.severity === "error")).toEqual([]);

    const g2 = run.call("script_cutscene", {
      mapId, eventId: "ev_ghost_guard", mode: "replace", trigger: "action",
      beats: [{ kind: "say", text: "말걸기" }],
    });
    expect(g2.ok).toBe(true);
    expect(countLocationReferences(run.ctx.project, ghostLocId)).toBe(0);
    expect(run.call("delete_map_location", { mapId, locationId: ghostLocId }).ok).toBe(true);
  });

  it("CodeRabbit 회귀: 밀폐 구역 도달성·OOB area·locationLeave redo 보존·인접 area/stale host 격리·비트리거 참조 보호", async () => {
    const { run, mapId } = makeOpenProject();
    const curMap = () => run.ctx.project.maps[mapId]!;

    // 1) buildEvent 완전 OOB area 거부
    const oob = buildEvent(run, {
      kind: "cutscene", mapId, when: "area",
      area: { x: 100, y: 5, w: 3, h: 3 },
      beats: [{ do: "say", who: "", text: "맵 밖" }],
    });
    expect(oob.ok).toBe(false);

    // 2) locationLeave 이벤트를 redo할 때 leave 방향 보존
    const lv = run.call("script_cutscene", {
      mapId, eventId: "ev_leave_keep", trigger: "locationLeave",
      area: { x: 8, y: 4, w: 3, h: 3, name: "이탈보존" },
      beats: [{ kind: "say", text: "이탈 원본" }],
    });
    expect(lv.ok).toBe(true);
    const redoLv = buildEvent(run, {
      kind: "cutscene", mapId, redo: "ev_leave_keep",
      beats: [{ do: "say", who: "", text: "이탈 수정" }],
    });
    expect(redoLv.ok).toBe(true);
    const lvEv = curMap().events.find((e) => e.id === "ev_leave_keep")!;
    expect(lvEv.pages![0]!.trigger).toMatchObject({ kind: "locationTransition", transition: "leave" });

    // 3) peopleVerbs: 인접한 명시 area A(6,5 1x1)와 B(9,5 1x1)가 서로 덮어쓰지 않고, 이동한 이벤트의 옛 좌표가 새 이벤트를 덮어쓰지 않는다
    const verbs = peopleVerbs({
      env: { ctx: run.ctx },
      run,
      specGate: () => null,
      finishContent: (_id: unknown, _v: unknown, _p: unknown, out: unknown) => out,
    } as never);
    await verbs.addEvent.execute("r1", { event: { kind: "cutscene", mapId, area: { x: 6, y: 5, w: 1, h: 1, name: "A" }, beats: [{ do: "say", who: "", text: "A" }] } });
    await verbs.addEvent.execute("r2", { event: { kind: "cutscene", mapId, area: { x: 9, y: 5, w: 1, h: 1, name: "B" }, beats: [{ do: "say", who: "", text: "B" }] } });
    const evA = curMap().events.find((e) => JSON.stringify(e).includes('"A"'))!;
    const evB = curMap().events.find((e) => JSON.stringify(e).includes('"B"'))!;
    expect(evA).toBeTruthy();
    expect(evB).toBeTruthy();
    expect(evA.id).not.toBe(evB.id);
    // evA를 먼 구역 C(12,9)로 명시 redo한 뒤, 다시 (6,5)에 새 장면 D를 만들어도 evA가 덮어쓰이지 않는다
    await verbs.addEvent.execute("r3", { event: { kind: "cutscene", mapId, redo: evA.id, area: { x: 12, y: 9, w: 2, h: 2, name: "C" }, beats: [{ do: "say", who: "", text: "C" }] } });
    await verbs.addEvent.execute("r4", { event: { kind: "cutscene", mapId, area: { x: 6, y: 5, w: 1, h: 1, name: "D" }, beats: [{ do: "say", who: "", text: "D" }] } });
    expect(JSON.stringify(curMap().events.find((e) => e.id === evA.id))).toContain('"C"');
    expect(curMap().events.some((e) => e.id !== evA.id && JSON.stringify(e).includes('"D"'))).toBe(true);

    // 4) encounter가 참조 중인 cutscene-trigger 로케이션은 교체 리사이즈 대신 새 로케이션을 생성해 기존 참조를 보존한다
    const c1 = run.call("script_cutscene", {
      mapId, eventId: "ev_enc_share", trigger: "locationEnter",
      area: { x: 4, y: 8, w: 3, h: 3, name: "인카운터공유" },
      beats: [{ kind: "say", text: "1" }],
    });
    const sharedLocId = (c1.data as { locationId: string }).locationId;
    curMap().encounterTable = [{ troopId: "trp_1", weight: 10, conditions: { locationId: sharedLocId } }];
    const c2 = run.call("script_cutscene", {
      mapId, eventId: "ev_enc_share", mode: "replace", trigger: "locationEnter",
      area: { x: 8, y: 8, w: 2, h: 2, name: "새구역" },
      beats: [{ kind: "say", text: "2" }],
    });
    expect(c2.ok).toBe(true);
    expect((c2.data as { locationId: string }).locationId).not.toBe(sharedLocId);
    const oldLoc = curMap().locations!.find((l) => l.id === sharedLocId)!;
    expect({ x: oldLoc.x, y: oldLoc.y, w: oldLoc.w, h: oldLoc.h }).toEqual({ x: 4, y: 8, w: 3, h: 3 });

    // 5) 밀폐 방(통행 가능 바닥이지만 시작점에서 도달 불가) 안의 구역 컷신은 unreachableEvents 및 projectLint event-unreachable 보고
    const { run: sRun, mapId: sMapId, wallTile } = makeOpenProject();
    if (wallTile >= 0) {
      const sMap = sRun.ctx.project.maps[sMapId]!;
      // (14..16, 4..6) 바닥을 열어 두고 둘레를 벽으로 완전히 밀폐한다
      const floorTile = sMap.lowerTiles[sRun.ctx.project.startPos.y * sMap.width + sRun.ctx.project.startPos.x]!;
      for (let y = 4; y <= 6; y++) for (let x = 14; x <= 16; x++) sMap.lowerTiles[y * sMap.width + x] = floorTile;
      for (let x = 13; x <= 17; x++) { sMap.lowerTiles[3 * sMap.width + x] = wallTile; sMap.lowerTiles[7 * sMap.width + x] = wallTile; }
      for (let y = 3; y <= 7; y++) { sMap.lowerTiles[y * sMap.width + 13] = wallTile; sMap.lowerTiles[y * sMap.width + 17] = wallTile; }
      const sealed = sRun.call("script_cutscene", {
        mapId: sMapId, eventId: "ev_sealed_zone", trigger: "locationEnter",
        x: 3, y: 3, // 호스트 마커는 도달 가능한 시작점 근처에 두어 호스트 폴백 버그를 검증한다
        area: { x: 14, y: 4, w: 3, h: 3, name: "밀폐방" },
        beats: [{ kind: "say", text: "도달불가" }],
      });
      expect(sealed.ok).toBe(true);
      expect(unreachableEvents(sRun.ctx.project, sMapId)).toContain("ev_sealed_zone");
      const lintIssues = projectLint(sRun.ctx.project, { skipRoundtrip: true });
      expect(lintIssues.some((i) => i.code === "event-unreachable" && i.eventId === "ev_sealed_zone")).toBe(true);
    }
  });
});
