// 조수 v2 — 이벤트(컷신) 빌더.
//
// 모델은 «누가 나타나고, 누가 어디로 걷고, 무슨 말을 하는가»(EventBeat)만 쓴다. 칸 번호·이벤트 id 는 이 파일이 정한다:
//  - 비트를 차례로 «실제 통행 격자 위에서» 되짚는다(무대 모의). 걷기마다 런타임과 같은 길찾기(project/staging/approach planApproach)로
//    실제 걸음 수·도착 칸을 재고, 3칸 미만이거나 목적지에 못 닿으면 다른 목적 칸을 고른다(2026-10-23 눈가림 비교: 목표 칸이 집에 막혀
//    주인공이 1~2걸음만 걸었는데 검사·비평 모두 문제 0).
//  - «길로 걸어 나온다»: 시작 칸에서 가장 가까운 길(포석) 칸으로 들어서 길을 따라 4~9칸, 마을 안쪽으로. 굽은 곳마다 경유 칸을 둬
//    런타임 길찾기가 풀밭으로 질러가지 않게 한다.
//  - «다가온다»: 다가오는 사람은 그 순간 주인공에게서 걸어서 4~8칸(가능하면 길 위·주인공 앞쪽)에서 나타나 바로 옆까지 걸어와 마주 선다.
//  - 레터박스 켜고 시작 → 끝에 걷기, 다가온 뒤 마주 보기, 등장인물은 컷신 뒤에도 말을 걸면 대답한다(appear.talk 또는 역할 기본 한 줄).
//  - 게임 시작 컷신은 맵마다 하나 — add_event 를 다시 부르면 앞 컷신(과 그 컷신이 만든 사람)을 바꾼다(겹쳐 쌓지 않는다).
//  - 결과에 무대(stage: 걷기 기록·기계 검사 cutscene-walk·장면 그림 틀)를 싣는다 — 동사가 그 틀을 1배로 그려 비평가에게 보인다.
// «나타남»은 컷신 비트에 따로 없다 — 처음에 투명(look alpha 0)으로 두었다가 그 순간 alpha 1 로 켠다(걸어 들어오는 게 아니라 «팍» 나타남).
import type { Command, GameMap, MapNamedLocation, Project } from "@/project/types";
import { isPassable } from "@/project/collision";
import { findLocationById, resolveLocation } from "@/project/mapNamedLocations";
import { chebyshev } from "@/project/staging/approach";
import { probeCutscene } from "@/editor/cutscenePreview/probe";
import { searchResources } from "@/assets/resourceSearch";
import { horrorSoundFor } from "./horrorSounds";
import { readStoreSoundMeta } from "@/assets/storeSoundMeta";
import { rankStoreAmbience } from "@/assetStore/storeSoundPick";
import type { MachineCheck } from "../judge/machineChecks";
import { placeNpcWithGraphic } from "../place/people";
import { resolveWhere } from "../place/where";
import { eventsOf, findMap, walkStart } from "../place/cells";
import type { BuildRun, ContentBuildResult, EventBeat, EventSpec } from "../shared/types";
import { Cell, PLAYER, WalkRecord, CutsceneStage, StageSim } from "./eventStage";
import { ROAD, HERO_NEAR, MIN_WALK, roadsFor, planRoadWalk, approachSpot, approachSteps, towardSpot, arrivalCell, nearHero, dirTo } from "./eventWalks";
import { AFTER_SCENE_LABEL, isHero, leaderCharset, npcFace, heroFace, defaultFollowUp, findNpcByName, afterPageChoice, CHOOSE_LABEL, chooseCommand } from "./eventCast";
import { planClashBeat } from "./eventClash";

export const EVENT_CARD =
  "Events spec: {kind:'cutscene'|'talk'|'trigger', when?:'game-start'|'enter'|'area'|'touch'|'talk', mapId?, where?, at?, location?, area?, radius?, after?, afterPage?, afterTalk?, beats:[…]}. " +
  "after:'촌장' appends once to that NPC's talk (use afterPage when multi-page; afterTalk updates their later lines). " +
  "game-start/enter replace any earlier auto cutscene on that map; area plays once when the player enters a named zone (location/where) or auto-sized area around where/at (preferred for approach/zone cutscenes so the player cannot sidestep a single tile); touch is only for exact single-tile step triggers. Spot words 주인공 옆/앞 put a person 2–3 cells from the hero. Beat do: " +
  "walk{who,to} = walk (to = spot word or person's name; {x,y} only when needed) / " +
  "say{who,text} = line (empty who = narration) / appear{who,where?,looks?,talk?} = «pops» into spot (omitted where picks a road cell 4–8 away before walking to hero; talk = post-cutscene lines) / " +
  "face{who,toward} / wait{ms} / fade{dir:'in'|'out'} / " +
  "tint{tone:'night'|'dusk'|'dawn'|'sepia'|'clear'} (persists until clear) / weather{weather:'rain'|'storm'|'snow'|'fog'|'meteor'|'petals'|'none',intensity?:0~1} (real weather, not tint; persists) / shake{strength?,axis?,ms?} (vertical=quake/thud, horizontal=impact; not camera) / flash{color?,ms?} (not fade) / music{action:'bgm'|'se'|'bgs'|'stop'|'fade',query} (query = sound word; horror SFX synthesized) / emote{who,emote} (emotion icon over head, not a line) / camera{to} (spot/person/'x,y'/'back') / " +
  "look{who,as:'shadow'|'ghost'|'normal'} / vanish{who} = vanish like smoke (a «passing» shadow walks across and vanishes) / " +
  "clash{a,b,fighters?,rounds?,style?,pace?,mood?,finisher?} = 2-NPC or 3+ simultaneous melee on map (auto-approaches; duel/brawl/shove/cross; slow/normal/fast; comic/serious/heavy/desperate; kneel/fall/knockback; any NPC) / " +
  "particles{who?,preset,ms?} = burst particles / " +
  "choose{who,text?,options} = player choice branch (replies, gold, item; runs once with after:'<NPC>'; beats after choose play in every branch). " +
  "Town and person names in lines must be the ones already in map names and existing NPC lines (do not invent new ones). " +
  "who: 주인공·player·hero = the player; any other name = a person appearing in the cutscene (bring them in with appear first, or use an NPC name already on the map). " +
  "The function simulates every walk on the real passability grid and fixes walks under 3 cells or unreachable ones, adds letterbox and facing, and the critic looks at a few scene pictures. " +
  "redo:'<scene event id>' rewrites that existing scene in place (same spot and trigger) — use it to fix a scene instead of adding a second event. " +
  "Writing the scene (the player feels a scene through change and bodies; one announced line is not a scene): situation → turn → consequence, usually 4–8 lines. " +
  "1) Open on the place before the first word — music, tint/weather, a camera move or a short wait. " +
  "2) Each speaker sounds like one person: word choice, sentence length, 반말/존댓말 and habits only they have (a demon lord does not talk like the village chief). " +
  "3) Lines are an exchange: the other side answers — the hero reacts with an emote or a short line, or the player chooses. " +
  "4) Bodies carry the feeling: approach to press, turn away to hide, step back in shock, walk off to end; an emote marks the moment a line lands. " +
  "5) End on a consequence the player can see — someone leaves or joins, a door opens, the music changes, the objective changes. " +
  "6) Never write the same line twice; when talked to again, say what changed, shorter. Put the name in who, never «이름: …» inside text. " +
  "Do not add hints that repeat what the scene already showed.";
/** 연기와 함께 나타나는 초자연적인 등장인물 낱말. */
const UNCANNY = /마왕|환영|유령|망령|그림자|악마|악령|정령|마녀|사신|demon|ghost|spirit|phantom|shadow|wraith/iu;
/** 게임 시작 컷신 자리(맵마다 하나)와 그 컷신이 만든 사람의 id 머리 — 다시 부르면 이것들을 바꾼다. */
const START_HOST_ID = "ev_v2cut_start";
const START_ACTOR_PREFIX = "ev_v2cut_a_";
const ENTER_HOST_ID = "ev_v2cut_enter";
/** 장면에만 나오는 사람이 한 장면에서 걷는 걸음 상한(한 걸음 약 ¼초 — 24걸음이면 6초 남짓). */
const SCENE_WALK_BUDGET = 24;
/** 그중 한 번 걷기 상한 — 첫 걷기가 예산을 다 먹지 않게. */
const SCENE_WALK_LEG = 14;
/** tint 비트의 화면 색 — 'r,g,b,알파' 덮개(밤은 푸른 어둠), sepia 는 회상 필터, clear 는 원래대로. */
// 밤은 알파 0.3 — 0.5 는 장면 뒤 필드 전체를 대화 배경처럼 덮어 새 플레이어가 화면이 멈춘 줄 알았다(2026-10-27 toy-j91 J98).
const TINT_TONES: Record<string, string> = { night: "20,30,80,0.3", dusk: "170,80,40,0.28", dawn: "255,190,150,0.18", sepia: "sepia", clear: "" };
/** 말하는 사람이 없는 say = 내레이션(2026-10-25 장난감 가게 A/B: who 없는 say 가 「who.trim」 으로 도구를 죽였다). */
const NARRATOR = /^(내레이션|나레이션|해설|narration|narrator|-)?$/iu;
export type EventBuildResult = ContentBuildResult & { readonly stage?: CutsceneStage };

/** 구역 트리거로 쓰면 안 되는 빌더 내부 메타 로케이션 태그. */
const META_LOCATION_TAGS = new Set(["interior-layout", "room-graph", "decl"]);

function isTriggerableLocation(map: GameMap, loc: MapNamedLocation): boolean {
  const tags = loc.tags ?? [];
  if (tags.some((t) => META_LOCATION_TAGS.has(t) || t.startsWith("template:"))) return false;
  // 맵 거의 전체(75% 이상)를 덮는 구역은 접근 트리거가 아니라 맵 전체이므로 제외한다.
  return loc.w * loc.h < map.width * map.height * 0.75;
}

/**
 * 중심 칸 주변의 컷신 진입 트리거 사각형을 계산한다.
 * - 기본 반경(기본 1 → 3×3)에서 시작하되, 양옆이 막힌 통로(폭 2~5칸)이면 길목 전체 폭을 가로막도록 확장한다.
 * - 시작점·착지점이 안에 들어가면 진입 판정이 씹히거나 워프 직후 오발동하므로 그 칸을 피하도록 변을 잘라낸다.
 */
function computeCutsceneAreaRect(
  project: Project,
  map: GameMap,
  center: Cell,
  radius: number | undefined,
  avoidPoints: readonly Cell[],
): { x: number; y: number; w: number; h: number } {
  const r = Math.max(1, Math.min(4, Math.trunc(radius ?? 1)));
  let left = Math.max(0, center.x - r);
  let right = Math.min(map.width - 1, center.x + r);
  let top = Math.max(0, center.y - r);
  let bottom = Math.min(map.height - 1, center.y + r);

  // 통로 폭 자동 확장(가로·세로): 중심 행/열에서 연속 통행 폭이 2~5칸이고 양쪽 끝이 벽이면 길목 전체를 덮는다.
  const scanSpan = (axis: "x" | "y"): [number, number] | undefined => {
    const limit = axis === "x" ? map.width : map.height;
    const origin = axis === "x" ? center.x : center.y;
    const pass = (v: number) => (axis === "x" ? isPassable(project, map, v, center.y) : isPassable(project, map, center.x, v));
    if (!pass(origin)) return undefined;
    let lo = origin;
    let hi = origin;
    while (lo > 0 && pass(lo - 1) && hi - (lo - 1) + 1 <= 6) lo -= 1;
    while (hi + 1 < limit && pass(hi + 1) && (hi + 1) - lo + 1 <= 6) hi += 1;
    const span = hi - lo + 1;
    const wallLo = lo === 0 || !pass(lo - 1);
    const wallHi = hi === limit - 1 || !pass(hi + 1);
    return span >= 2 && span <= 5 && wallLo && wallHi ? [lo, hi] : undefined;
  };
  const hSpan = scanSpan("x");
  if (hSpan) { left = Math.min(left, hSpan[0]); right = Math.max(right, hSpan[1]); }
  const vSpan = scanSpan("y");
  if (vSpan) { top = Math.min(top, vSpan[0]); bottom = Math.max(bottom, vSpan[1]); }

  // 플레이어 시작점/착지점은 구역 밖으로 클리핑(중심과 같을 때 제외).
  for (const avoid of avoidPoints) {
    if (avoid.x < left || avoid.x > right || avoid.y < top || avoid.y > bottom) continue;
    if (avoid.x === center.x && avoid.y === center.y) continue;
    const dx = center.x - avoid.x;
    const dy = center.y - avoid.y;
    if (Math.abs(dx) >= Math.abs(dy)) {
      if (dx > 0) left = Math.max(left, avoid.x + 1);
      else right = Math.min(right, avoid.x - 1);
    } else {
      if (dy > 0) top = Math.max(top, avoid.y + 1);
      else bottom = Math.min(bottom, avoid.y - 1);
    }
  }
  if (right < left) { left = center.x; right = center.x; }
  if (bottom < top) { top = center.y; bottom = center.y; }
  return { x: left, y: top, w: right - left + 1, h: bottom - top + 1 };
}

/** 구역 안에서 플레이어가 접근해 처음 발을 들일 가능성이 높은 통행 가능 칸(모의 기준). */
function entryCellForRect(
  project: Project,
  map: GameMap,
  rect: { readonly x: number; readonly y: number; readonly w: number; readonly h: number },
  approachFrom: Cell,
): Cell {
  let best: Cell | undefined;
  let bestDist = Infinity;
  for (let y = rect.y; y < rect.y + rect.h; y += 1) {
    for (let x = rect.x; x < rect.x + rect.w; x += 1) {
      if (x < 0 || y < 0 || x >= map.width || y >= map.height || !isPassable(project, map, x, y)) continue;
      const d = Math.abs(x - approachFrom.x) + Math.abs(y - approachFrom.y);
      if (d < bestDist) { bestDist = d; best = { x, y }; }
    }
  }
  return best ?? { x: rect.x + Math.floor(rect.w / 2), y: rect.y + Math.floor(rect.h / 2) };
}

export function buildEvent(run: BuildRun, spec: EventSpec): EventBuildResult {
  const firstCall = run.calls.length;
  const warnings: string[] = [];
  const fail = (summary: string, mapIds: string[] = []): EventBuildResult => ({
    ok: false, mapIds, summary, warnings, missingArt: [], calls: run.calls.slice(firstCall),
  });

  // after(NPC 대화 뒤)는 언제나 말 걸기 장면이다 — kind:'cutscene' 이어도 게임 시작 컷신으로 만들지 않는다.
  const mapId = spec.mapId ?? run.ctx.project.startMapId;
  let map = findMap(run.ctx.project, mapId);
  if (!map) return fail(`맵 '${mapId}' 이 없다.`);
  // redo: 이미 있는 장면 이벤트를 그 자리에서 다시 쓴다(장면 손질 검사 «Fix: add_event{… redo}» — 2026-10-31). 언제(trigger)는 그 이벤트의 것을 따른다.
  const redoEv = spec.redo ? eventsOf(map).find((e) => e.id === spec.redo) : undefined;
  if (spec.redo && !redoEv) {
    const scenes = eventsOf(map).filter((e) => (e.pages ?? []).some((pg) => (pg.commands ?? []).some((c) => (c as { kind?: string }).kind === "text"))).map((e) => `${e.id}${e.name ? ` «${e.name}»` : ""}`);
    return fail(`redo: there is no event '${spec.redo}' on map '${mapId}'. Events with lines on this map: ${scenes.slice(0, 10).join(", ") || "none"}.`, [mapId]);
  }
  const redoPage = redoEv ? ((redoEv.pages ?? []).find((pg) => pg.name === "컷신") ?? redoEv.pages?.[0]) : undefined;
  const redoTriggerObj = redoPage?.trigger;
  const redoTrigger = redoEv ? String(redoTriggerObj?.kind ?? "") : "";
  const redoWhen = redoTrigger === "action"
    ? "talk"
    : redoTrigger === "locationTransition"
      ? "area"
      : redoTrigger === "playerTouch" || redoTrigger === "eventTouch"
        ? "touch"
        : redoTrigger === "auto" && redoEv?.id === START_HOST_ID
          ? "game-start"
          : redoTrigger === "auto"
            ? "enter"
            : redoTrigger
              ? "touch"
              : undefined;
  // enter = 그 맵에 들어오면 한 번 저절로(맵마다 하나) — 안에서는 게임 시작 컷신과 같은 자리(맵의 자동 컷신)를 쓴다. 다른 점은 주인공이 서는 칸:
  // 시작 맵의 게임 시작은 시작 칸, 그 밖은 그 맵으로 들어오는 이동의 착지 칸이다(2026-10-31 마왕 등장 terra: «들어가면» 을 touch 칸 하나로 짓다 막혔다).
  // area = 특정 영역(기존 명명 로케이션 또는 자동 생성 사각형)에 접근 시 1회 재생 — 보편적 접근 컷신 기본값.
  const whenRaw = spec.after
    ? "talk"
    : spec.when
      ?? (spec.location || spec.area ? "area" : undefined)
      ?? redoWhen
      ?? (spec.kind === "talk" ? "talk" : spec.kind === "trigger" ? "area" : (spec.where || spec.at) ? "area" : "game-start");
  const entering = whenRaw === "enter" || (whenRaw === "game-start" && mapId !== run.ctx.project.startMapId);
  const when: "game-start" | "area" | "touch" | "talk" = whenRaw === "enter" ? "game-start" : whenRaw;
  if (spec.beats.length === 0) return fail("비트가 비었다.");
  if (whenRaw === "game-start" && mapId !== run.ctx.project.startMapId) {
    warnings.push(`game-start 는 시작 맵(${run.ctx.project.startMapId}) 에서만 게임이 열 때 돈다 — '${mapId}' 의 자동 컷신은 그 맵에 들어갈 때 돈다.`);
  }

  // 0) 게임 시작 컷신은 맵마다 하나 — 다시 부르면 앞 컷신이 만든 사람을 지우고 같은 자리 이벤트의 컷신 페이지를 바꾼다.
  // 맵마다 하나인 자동 장면 자리: 게임 시작은 ev_v2cut_start, 들어오면(enter)은 ev_v2cut_enter — 시작 맵에서 둘이 서로를 지우지 않게.
  // 함수끼리 부를 때(엔딩 장면)는 hostId 를 따로 준다(모델에게는 보이지 않는 칸).
  const hostId = spec.hostId ?? (whenRaw === "enter" ? ENTER_HOST_ID : when === "game-start" ? START_HOST_ID : undefined);
  const actorPrefix = hostId === START_HOST_ID ? START_ACTOR_PREFIX : `${hostId ?? "ev_v2cut"}_a_`;
  if (hostId && eventsOf(map).some((e) => e.id === hostId)) {
    const old = eventsOf(map).filter((e) => e.id.startsWith(actorPrefix));
    for (const e of old) run.call("remove_event", { mapId, eventId: e.id });
    warnings.push(`이 맵의 게임 시작 컷신을 새 비트로 바꿨다(앞 컷신이 세운 사람 ${old.length}명은 지우고 다시 세웠다).`);
    map = findMap(run.ctx.project, mapId) ?? map;
  }

  // 1) 등장 인물 이름 모으기.
  const appearBeat = new Map<string, Extract<EventBeat, { do: "appear" }>>();
  const names: string[] = [];
  const noteName = (n: string | undefined): void => { if (!n || NARRATOR.test(n.trim())) return; if (!isHero(n) && !names.includes(n)) names.push(n); };
  for (const b of spec.beats) {
    if (b.do === "appear") { noteName(b.who); if (!appearBeat.has(b.who)) appearBeat.set(b.who, b); }
    else if (b.do === "say" || b.do === "walk" || b.do === "face" || b.do === "look" || b.do === "vanish") noteName(b.who);
    else if (b.do === "clash") {
      noteName(b.a);
      noteName(b.b);
      for (const f of b.fighters ?? []) noteName(f);
    }
    else if (b.do === "particles") noteName(b.who);
  }
  const knownName = (s: string): boolean => names.includes(s) || !!findNpcByName(map!, s);
  for (const b of spec.beats) {
    if (b.do === "walk" && typeof b.to === "string" && !isHero(b.to) && !ROAD.test(b.to.trim()) && knownName(b.to)) noteName(b.to);
    if (b.do === "face" && !isHero(b.toward) && knownName(b.toward)) noteName(b.toward);
  }

  // 2) 무대 모의 준비 — 주인공은 시작 칸, 맵에 이미 있는 사람은 그 자리.
  const project = (): Project => run.ctx.project;
  const roads = roadsFor(project(), map);
  const sim = new StageSim(project(), map, new Set(), roads);
  const actorIds = new Map<string, string>(); // 이름 → 이벤트 id
  const hiddenFromStart: string[] = [];
  const used: Cell[] = [];
  let start = walkStart(project(), map);
  // 「누구와 대화가 끝나면」 장면은 주인공이 그 NPC 바로 앞에서 시작한다(말을 건 자리).
  const afterNpc = spec.after ? findNpcByName(map, spec.after) : undefined;
  if (afterNpc) start = resolveWhere(project(), map, undefined, { at: { x: afterNpc.x, y: afterNpc.y + 1 }, avoid: [{ x: afterNpc.x, y: afterNpc.y }] }).cell;
  // 밟으면 / 구역 진입 시 도는 장면: 주인공은 그 칸(또는 구역 진입 경계 칸) 위에 있다 — 무대 모의도 그 칸에서 시작한다.
  let earlyHost: { cell: Cell; note?: string } | undefined;
  let triggerLocationId: string | undefined;
  let triggerArea: { x: number; y: number; w: number; h: number; name?: string } | undefined;
  if (!afterNpc && when === "area") {
    const avoidPoints: Cell[] = [];
    if (project().startMapId === map.id) avoidPoints.push(project().startPos);
    const arrival = arrivalCell(project(), map);
    if (arrival) avoidPoints.push(arrival);
    const approachOrigin = arrival ?? start;
    // 1) redo 시 새 위치(location/area/where/at)를 주지 않았을 때만 기존 locationTransition 구역을 유지한다.
    const redoLocId = redoTriggerObj?.kind === "locationTransition" ? redoTriggerObj.locationId : undefined;
    const redoLoc = redoLocId && !spec.location && !spec.area && !spec.where && !spec.at ? findLocationById(map, redoLocId) : undefined;
    const explicitLoc = spec.location ? resolveLocation(map, spec.location) : undefined;
    if (spec.location && !explicitLoc) {
      const m = map;
      const known = (m.locations ?? []).filter((l) => isTriggerableLocation(m, l)).map((l) => `${l.name}(${l.id})`).join(", ") || "(없음)";
      return fail(`구역 '${spec.location}' 을(를) '${m.name}' 에서 찾을 수 없다 — 있는 구역: ${known}. 기존 구역 이름을 쓰거나 area:{x,y,w,h} 또는 where 자리 낱말을 주라.`, [mapId]);
    }
    const whereLoc = !spec.area && !explicitLoc && spec.where ? resolveLocation(map, spec.where) : undefined;
    const matchedLoc = redoLoc ?? explicitLoc ?? (whereLoc && isTriggerableLocation(map, whereLoc) ? whereLoc : undefined);
    if (matchedLoc) {
      triggerLocationId = matchedLoc.id;
      const entry = entryCellForRect(project(), map, matchedLoc, approachOrigin);
      earlyHost = { cell: entry };
      start = entry;
    } else if (spec.area) {
      const ix = Math.trunc(spec.area.x);
      const iy = Math.trunc(spec.area.y);
      const iw = Math.trunc(spec.area.w);
      const ih = Math.trunc(spec.area.h);
      if (iw < 1 || ih < 1) {
        return fail(`컷신 구역 area 의 w, h 는 1 이상이어야 한다: w=${iw}, h=${ih}`, [mapId]);
      }
      if (ix >= map.width || iy >= map.height || ix + iw <= 0 || iy + ih <= 0) {
        return fail(`컷신 구역 area (${ix},${iy} ${iw}×${ih}) 가 맵 '${map.name}' (${map.width}×${map.height}) 범위 밖이다.`, [mapId]);
      }
      const ax1 = Math.max(0, ix);
      const ay1 = Math.max(0, iy);
      const ax2 = Math.min(map.width - 1, ix + iw - 1);
      const ay2 = Math.min(map.height - 1, iy + ih - 1);
      triggerArea = { x: ax1, y: ay1, w: ax2 - ax1 + 1, h: ay2 - ay1 + 1, ...(spec.area.name ? { name: spec.area.name } : {}) };
      const entry = entryCellForRect(project(), map, triggerArea, approachOrigin);
      earlyHost = { cell: entry };
      start = entry;
    } else {
      const centerRes = redoEv && !spec.where && !spec.at
        ? { cell: { x: redoEv.x, y: redoEv.y }, note: undefined as string | undefined }
        : resolveWhere(project(), map, spec.where, { ...(spec.at ? { at: spec.at } : {}), avoid: avoidPoints, lockRegion: run.ctx.lockRegion });
      const rect = computeCutsceneAreaRect(project(), map, centerRes.cell, spec.radius, avoidPoints);
      const areaName = spec.where ? `${spec.where.trim()} 진입` : "컷신 구역";
      triggerArea = { ...rect, name: areaName };
      const entry = entryCellForRect(project(), map, rect, approachOrigin);
      earlyHost = { cell: centerRes.cell, ...(centerRes.note ? { note: centerRes.note } : {}) };
      start = entry;
    }
  } else if (!afterNpc && when === "touch" && !redoEv && (spec.where || spec.at)) {
    const eh = resolveWhere(project(), map, spec.where, { ...(spec.at ? { at: spec.at } : {}), avoid: [], lockRegion: run.ctx.lockRegion });
    earlyHost = eh;
    start = eh.cell;
  } else if (!afterNpc && when === "touch" && redoEv) start = { x: redoEv.x, y: redoEv.y };
  else if (!afterNpc && entering) start = arrivalCell(project(), map) ?? start;
  sim.actors.set(PLAYER, { cell: start, dir: "down", visible: true, name: "주인공" });
  used.push(start);
  for (const name of names) {
    const existing = findNpcByName(map, name);
    if (!existing) continue;
    const ab = appearBeat.get(name);
    if (ab) warnings.push(`${name}: 맵에 같은 이름 NPC 가 이미 있어 그 사람을 나타나게 한다(새로 만들지 않는다).`);
    actorIds.set(name, existing.id);
    sim.actors.set(existing.id, { cell: { x: existing.x, y: existing.y }, dir: "down", visible: !ab, name });
    if (ab) hiddenFromStart.push(existing.id);
    used.push({ x: existing.x, y: existing.y });
  }
  const refresh = (): void => {
    map = findMap(run.ctx.project, mapId) ?? map;
    sim.refreshMap(map!, new Set(actorIds.values()), hostId);
  };
  refresh();

  let actorSeq = 0;
  const createdActors = new Set<string>();
  const effects: string[] = [];
  const vanished = new Set<string>();
  const followUps = new Map<string, string[]>();
  const sceneSteps = new Map<string, number>();
  const lookedEarly = new Set<number>();
  const lookCommand = (target: string, as: unknown): Record<string, unknown> => (as === "shadow" ? { kind: "look", target, tint: "black", tintFill: true }
    : as === "ghost" ? { kind: "look", target, pose: "float", alpha: 0.6 }
    : { kind: "look", target, reset: true });
  /** 아직 맵에 없는 사람을 지금(비트 i 시점) 세운다. */
  const ensureActor = (name: string, beatIndex: number): string | undefined => {
    const have = actorIds.get(name);
    if (have) return have;
    const ab = appearBeat.get(name);
    const approachesHero = spec.beats.slice(beatIndex).some((b) => b.do === "walk" && b.who === name && typeof b.to === "string" && isHero(b.to));
    const hero = sim.actors.get(PLAYER)!;
    let cell: Cell | undefined;
    const whereWord = ab && typeof ab.where === "string" ? ab.where : undefined;
    const whereAt = ab && ab.where && typeof ab.where !== "string" ? ab.where : undefined;
    if (approachesHero) {
      // 다가오는 사람: 낱말 자리가 주인공에게서 걸어서 3~10칸이면 그대로, 아니면 4~8칸 앞 길 위.
      if (whereWord || whereAt) {
        const r = resolveWhere(project(), map!, whereWord, { ...(whereAt ? { at: whereAt } : {}), avoid: used });
        const d = approachSteps(sim, r.cell, hero.cell);
        if (d !== undefined && d >= MIN_WALK && d <= 10) cell = r.cell;
        else warnings.push(`${name}: '${whereWord ?? `${whereAt?.x},${whereAt?.y}`}' 자리(${r.cell.x},${r.cell.y})에서 주인공 곁까지 ${d === undefined ? "걸어 닿지 못해" : `${d}걸음이라`} 다가오는 장면이 한 화면에 안 읽혀, 4~9걸음 떨어진 자리로 옮겼다.`);
      }
      cell ??= approachSpot(sim, hero.cell, hero.dir, used);
      if (!cell) warnings.push(`${name}: 주인공에게서 4~8칸 떨어져 걸어올 수 있는 자리를 못 찾았다.`);
    }
    if (!cell && whereWord && HERO_NEAR.test(whereWord.trim())) {
      cell = nearHero(sim, hero, used);
      if (!cell) warnings.push(`${name}: '${whereWord}' — 주인공 둘레 2~3칸에 설 빈 칸이 없다.`);
    }
    if (!cell) {
      const r = whereWord && ROAD.test(whereWord.trim())
        ? (() => { const wp = planRoadWalk(sim, PLAYER); return wp ? { cell: wp.at(-1)!, note: undefined as string | undefined } : resolveWhere(project(), map!, undefined, { avoid: used }); })()
        : resolveWhere(project(), map!, whereWord, { ...(whereAt ? { at: whereAt } : {}), avoid: used });
      if (r.note) warnings.push(`${name}: ${r.note}`);
      cell = r.cell;
    }
    if (!ab) warnings.push(`${name}: appear 비트가 없고 맵에도 없어 새로 세우고 처음부터 보이게 둔다.`);
    const talk = (ab as { talk?: unknown } | undefined)?.talk;
    // 장면 끝에 사라지는 사람(지나가는 그림자 등)은 다시 말 걸 일이 없다 — 기본 «또 보세» 를 달지 않는다(2026-10-24 눈가림: 그림자가 «또 보세» 라 말한다).
    const leaves = spec.beats.some((b) => b.do === "vanish" && b.who === name);
    const lines = Array.isArray(talk) ? talk.map((t) => String(t).trim()).filter(Boolean) : typeof talk === "string" && talk.trim() ? [talk.trim()] : leaves ? [] : defaultFollowUp(name, ab?.looks);
    if (lines.length) followUps.set(name, lines);
    const base: Record<string, unknown> = { mapId, name, x: cell.x, y: cell.y, movement: "fixed", pages: [{ name, lines }] };
    if (hostId) base.id = `${actorPrefix}${++actorSeq}`;
    const placed = placeNpcWithGraphic(run, map!, base, name, ab?.looks, name, warnings, true);
    if (!placed.result.ok) { warnings.push(`${name} 을(를) 놓지 못했다 — ${String(placed.result.summary).slice(0, 160)}`); return undefined; }
    const d = (placed.result.data ?? {}) as { eventId?: string; x?: number; y?: number };
    if (!d.eventId) return undefined;
    const at = { x: d.x ?? cell.x, y: d.y ?? cell.y };
    actorIds.set(name, d.eventId);
    createdActors.add(d.eventId);
    // 다가오는 사람은 처음부터 보이게 둔다 — 숨겼다가 «팍» 나타나면 어색하고 끝 정리에서 깜빡였다(2026-10-23 6차 눈가림 컷신 v1 8 · v2 6.5).
    const hide = !!ab && !approachesHero;
    sim.actors.set(d.eventId, { cell: at, dir: "down", visible: !hide, name });
    if (hide) hiddenFromStart.push(d.eventId);
    used.push(at);
    refresh();
    return d.eventId;
  };

  // 3) 비트를 차례로 모의하며 script_cutscene 비트로 옮긴다.
  const out: Record<string, unknown>[] = [];
  const chooses: Extract<EventBeat, { do: "choose" }>[] = [];
  const sayMoments: { who: string; text: string; x: number; y: number; visible: boolean; hx: number; hy: number }[] = [];
  const letterbox = spec.kind === "cutscene";
  const keyOf = (who: string): string | undefined => (isHero(who) ? PLAYER : actorIds.get(who));
  const idFor = (key: string): string => key; // "player" 또는 이벤트 id 그대로
  sim.snapshot("시작");
  const recordWalk = (who: string, intent: string, legs: { steps: number; path: Cell[]; goal: Cell; reached: boolean }[], besideAlready = false): WalkRecord => {
    const path = legs.flatMap((l, i) => (i === 0 ? l.path : l.path.slice(1)));
    const rec: WalkRecord = { who, from: path[0]!, goal: legs.at(-1)!.goal, intent, steps: legs.reduce((n, l) => n + l.steps, 0), reached: legs.every((l) => l.reached), onRoad: sim.onRoadCount(path), path, ...(besideAlready ? { besideAlready } : {}) };
    sim.walks.push(rec);
    return rec;
  };
  const midFrame = (key: string, rec: WalkRecord, label: string): void => {
    if (rec.steps < 4) return;
    const a = sim.actors.get(key)!;
    const keep = { ...a, cell: { ...a.cell } };
    const mid = rec.path[Math.floor(rec.path.length / 2)]!;
    a.cell = mid;
    sim.snapshot(label);
    a.cell = keep.cell;
  };

  spec.beats.forEach((b, i) => {
    // 누가(who) 가 꼭 있어야 하는 비트인데 비었다 — 도구를 죽이지 말고 건너뛰며 알린다.
    if ((b.do === "appear" || b.do === "walk" || b.do === "face" || b.do === "look" || b.do === "vanish") && !String((b as { who?: unknown }).who ?? "").trim()) {
      warnings.push(`${b.do}: who(누가)가 비어 이 비트를 건너뛰었다.`);
      return;
    }
    switch (b.do) {
      case "appear": {
        if (isHero(b.who)) { warnings.push("appear: 주인공은 처음부터 있다."); break; }
        const id = ensureActor(b.who, i);
        if (!id) break;
        const a = sim.actors.get(id)!;
        if (!a.visible) {
          a.visible = true;
          const hero = sim.actors.get(PLAYER)!;
          a.dir = dirTo(a.cell, hero.cell);
          // 바로 뒤 look(그림자·유령)은 보이기 전에 건다 — 맨 모습이 잠깐 보였다가 검게 바뀌었다(2026-10-24 밤 컷신 눈가림).
          const nb = spec.beats[i + 1];
          if (nb && nb.do === "look" && nb.who === b.who && nb.as !== "normal") { out.push(lookCommand(id, nb.as)); lookedEarly.add(i + 1); }
          // 초자연적인 등장(마왕·환영·유령·그림자 모습)은 빈 땅에서 «팍» 켜지면 그림이 깜빡 바뀐 것처럼 읽힌다(2026-10-31 씬 벤치 마왕 등장:
          // 판정자 「나타나는 순간을 뚜렷하게 보기 어렵다」). 사라질 때(vanish)와 같은 연기를 먼저 피워 등장 순간을 보이게 한다. 보통 사람은 그대로.
          if (UNCANNY.test(`${b.who} ${b.looks ?? ""}`) || (nb && nb.do === "look" && nb.who === b.who && nb.as !== "normal")) {
            out.push({ kind: "particles", preset: "smoke", target: id, durationMs: 700 });
            out.push({ kind: "wait", ms: 250 });
          }
          out.push({ kind: "look", target: id, alpha: 1 });
          out.push({ kind: "faceToward", actor: id, target: PLAYER });
          out.push({ kind: "wait", ms: 300 });
          sim.snapshot(`${b.who} 나타남`);
        }
        break;
      }
      case "walk": {
        const key = isHero(b.who) ? PLAYER : ensureActor(b.who, i);
        if (!key) { warnings.push(`walk: 누군지 모르는 '${b.who}'.`); break; }
        const toName = typeof b.to === "string" ? b.to.trim() : "";
        // 사람에게 걸어가기: 곁(1칸)까지, 그다음 서로 마주 본다.
        const targetKey = typeof b.to === "string" && !ROAD.test(toName) ? (isHero(toName) ? PLAYER : (knownName(toName) ? ensureActor(toName, i) : undefined)) : undefined;
        if (targetKey && targetKey !== key) {
          const target = sim.actors.get(targetKey)!;
          const leg = sim.walk(key, target.cell, 1);
          // 장면에만 나오는 사람은 멀리서 들어와야 걷는 장면으로 읽힌다. 맵에 서 있던 사람은 선 자리에서 다가선다.
          const rec = recordWalk(b.who, toName, [leg], !createdActors.has(key));
          out.push({ kind: "approach", actor: idFor(key), target: idFor(targetKey), distance: 1, wait: true });
          out.push({ kind: "faceEachOther", a: idFor(key), b: idFor(targetKey) });
          target.dir = dirTo(target.cell, sim.actors.get(key)!.cell);
          sim.actors.get(key)!.dir = dirTo(sim.actors.get(key)!.cell, target.cell);
          midFrame(key, rec, `${b.who} 다가오는 중`);
          sim.snapshot(`${b.who} → ${toName} 곁`);
          break;
        }
        // 길로: 길에 들어서 길을 따라 4~9칸.
        let waypoints: Cell[] | undefined;
        if (ROAD.test(toName)) {
          waypoints = planRoadWalk(sim, key);
          if (!waypoints) warnings.push(`${b.who}: '${toName}' 로 걸을 길(포석) 칸을 못 찾아 다른 곳으로 걸었다.`);
        }
        let intent = typeof b.to === "string" ? toName : `(${b.to.x},${b.to.y})`;
        if (!waypoints) {
          const r = typeof b.to === "string" ? resolveWhere(project(), map!, ROAD.test(toName) ? undefined : toName, { avoid: used }) : resolveWhere(project(), map!, undefined, { at: b.to, avoid: used });
          if (r.note) warnings.push(`${b.who}: ${r.note}`);
          waypoints = [r.cell];
        }
        // 미리 걸어 보고, 3칸 미만이거나 못 닿으면 목적지 쪽 4~7칸 칸으로 바꾼다.
        const keep = { ...sim.actors.get(key)!, cell: { ...sim.actors.get(key)!.cell } };
        let legs = waypoints.map((wp) => sim.walk(key, wp, 0));
        const total = legs.reduce((n, l) => n + l.steps, 0);
        if (total < MIN_WALK || !legs.every((l) => l.reached)) {
          const aim = waypoints.at(-1)!;
          Object.assign(sim.actors.get(key)!, keep);
          const alt = towardSpot(sim, key, aim);
          if (alt) {
            warnings.push(`${b.who}: '${intent}' 목적 칸 (${aim.x},${aim.y}) 은 ${legs.every((l) => l.reached) ? `${total}걸음뿐이라` : "막혀 닿지 못해"} 그쪽으로 걸어서 4~7칸인 (${alt.x},${alt.y}) 로 바꿨다.`);
            intent = `${intent}→(${alt.x},${alt.y})`;
            waypoints = [alt];
            legs = [sim.walk(key, alt, 0)];
          } else {
            Object.assign(sim.actors.get(key)!, keep);
            legs = waypoints.map((wp) => sim.walk(key, wp, 0));
          }
        }
        // 장면에만 나오는 사람은 장면 전체 24걸음까지만 걷는다 — 넘으면 같은 길 위 그 걸음째 칸에서 멈춘다
        // (2026-10-24 밤 컷신: 그림자가 52~62걸음을 걸어 한 번 말 걸기 안에 장면이 안 끝나 보였다).
        if (createdActors.has(key)) {
          const room = Math.min(SCENE_WALK_LEG, SCENE_WALK_BUDGET - (sceneSteps.get(key) ?? 0));
          const total2 = legs.reduce((n, l) => n + l.steps, 0);
          if (room < MIN_WALK) {
            // 걸음 예산을 다 썼다 — 이 걷기는 빼고 그 자리에 둔다.
            Object.assign(sim.actors.get(key)!, { ...keep, cell: { ...keep.cell } });
            warnings.push(`${b.who}: 장면 걸음 상한(${SCENE_WALK_BUDGET})을 다 써서 '${intent}' 걷기는 뺐다.`);
            break;
          }
          if (total2 > room) {
            const flat = legs.flatMap((l, li) => (li === 0 ? l.path : l.path.slice(1)));
            const cut = flat[room]!;
            Object.assign(sim.actors.get(key)!, { ...keep, cell: { ...keep.cell } });
            warnings.push(`${b.who}: 장면에서 ${(sceneSteps.get(key) ?? 0) + total2}걸음은 길어 '${intent}' 쪽으로 ${room}걸음째 (${cut.x},${cut.y}) 에서 멈추게 했다.`);
            intent = `${intent}→(${cut.x},${cut.y})`;
            waypoints = [cut];
            legs = [sim.walk(key, cut, 0)];
          }
          sceneSteps.set(key, (sceneSteps.get(key) ?? 0) + legs.reduce((n, l) => n + l.steps, 0));
        }
        for (const wp of waypoints) out.push({ kind: "approach", actor: idFor(key), x: wp.x, y: wp.y, distance: 0, wait: true });
        const rec = recordWalk(b.who, intent, legs);
        midFrame(key, rec, `${b.who} 걷는 중`);
        sim.snapshot(`${b.who} 도착`);
        break;
      }
      case "say": {
        if (NARRATOR.test(String(b.who ?? "").trim())) { out.push({ kind: "say", text: b.text, context: "narration" }); break; }
        const key = keyOf(b.who) ?? ensureActor(b.who, i);
        if (!key) { warnings.push(`say: 누군지 모르는 '${b.who}'.`); break; }
        const beat: Record<string, unknown> = { kind: "say", text: b.text, actor: idFor(key) };
        if (key !== PLAYER) beat.speaker = b.who;
        // 말하는 사람 얼굴 — NPC 는 그 이벤트 첫 쪽의 얼굴(place_npc 가 그림에 맞춰 넣은 것), 주인공은 파티 맨 앞 배우의 얼굴.
        const faceId = key === PLAYER ? heroFace(project()) : npcFace(map!, idFor(key));
        if (faceId) beat.face = { resourceId: faceId, position: "left" };
        out.push(beat);
        // 대사 순간의 자리·보임을 그때 적어 둔다(끝 프레임은 vanish 뒤라 사라질 사람의 모든 대사가 «안 보임»으로 잡혔다 — 2026-10-31).
        if (key !== PLAYER) { const a = sim.actors.get(key), h = sim.actors.get(PLAYER); if (a && h) sayMoments.push({ who: b.who, text: b.text, x: a.cell.x, y: a.cell.y, visible: a.visible, hx: h.cell.x, hy: h.cell.y }); }
        break;
      }
      case "face": {
        const key = keyOf(b.who) ?? ensureActor(b.who, i);
        if (!key) { warnings.push(`face: 누군지 모르는 '${b.who}'.`); break; }
        const t = isHero(b.toward) ? PLAYER : actorIds.get(b.toward);
        if (t) { out.push({ kind: "faceToward", actor: idFor(key), target: idFor(t) }); sim.actors.get(key)!.dir = dirTo(sim.actors.get(key)!.cell, sim.actors.get(t)!.cell); }
        else {
          const r = resolveWhere(project(), map!, b.toward, { avoid: used });
          out.push({ kind: "faceToward", actor: idFor(key), x: r.cell.x, y: r.cell.y });
        }
        break;
      }
      case "wait":
        out.push({ kind: "wait", ms: Math.max(0, Math.round(b.ms)) });
        break;
      case "fade":
        out.push({ kind: "fade", direction: b.dir, durationMs: 600, wait: true });
        break;
      case "tint": {
        const value = TINT_TONES[b.tone];
        if (value === undefined) { warnings.push(`tint: 모르는 색 '${b.tone}' — night·dusk·dawn·sepia·clear.`); break; }
        out.push({ kind: "tint", value, durationMs: 900, wait: true });
        effects.push(b.tone === "clear" ? "the screen tint is cleared back to normal" : `the whole screen is tinted ${b.tone === "night" ? "dark night blue" : b.tone} from here on (stays after the scene)`);
        break;
      }
      case "weather": {
        const kinds = ["rain", "storm", "snow", "fog", "meteor", "petals", "none"];
        if (!kinds.includes(b.weather)) { warnings.push(`weather: 모르는 날씨 '${String(b.weather)}' — rain·storm·snow·fog·none.`); break; }
        const intensity = Math.min(1, Math.max(0.1, Number.isFinite(b.intensity) ? Number(b.intensity) : 0.6));
        out.push({ kind: "weather", weather: b.weather, intensity, durationMs: 1200 });
        effects.push(b.weather === "none" ? "the weather clears" : `real ${b.weather} weather starts (particles over the whole map, stays after the scene)`);
        break;
      }
      case "shake": {
        const intensity = b.strength === "weak" ? 3 : b.strength === "strong" ? 10 : 6;
        const durationMs = Math.min(4000, Math.max(200, Number.isFinite(b.ms) ? Math.round(Number(b.ms)) : 900));
        out.push({ kind: "shake", intensity, durationMs, axis: b.axis ?? "both" });
        effects.push(`the screen shakes (${b.axis ?? "both"}, ${durationMs} ms)`);
        break;
      }
      case "flash": {
        const color = typeof b.color === "string" && /^#[0-9a-f]{6}$/iu.test(b.color) ? b.color : /red|빨/iu.test(String(b.color ?? "")) ? "#ff4040" : "#ffffff";
        const durationMs = Math.min(2000, Math.max(100, Number.isFinite(b.ms) ? Math.round(Number(b.ms)) : 400));
        out.push({ kind: "flash", color, durationMs });
        effects.push(`the screen flashes ${color}`);
        break;
      }
      case "choose": {
        // 고르는 말: script_cutscene 에는 선택 비트가 없어 자리 표지(label)만 두고, 컷신을 지은 뒤 그 자리를 choices 명령으로 바꾼다.
        const opts = (b.options ?? []).filter((o) => String(o?.label ?? "").trim());
        if (opts.length < 2) { warnings.push("choose: options 가 둘 이상 필요하다(각 {label, lines?, gold?, item?})."); break; }
        out.push({ kind: "label", name: `${CHOOSE_LABEL}${chooses.length}` });
        chooses.push(b);
        effects.push(`the player picks one of ${opts.length} answers (${opts.map((o) => `«${o.label}»`).join(" / ")})`);
        break;
      }
      case "emote": {
        const key = keyOf(b.who) ?? ensureActor(b.who, i);
        if (!key) { warnings.push(`emote: 누군지 모르는 '${b.who}'.`); break; }
        const raw = String(b.emote ?? "").trim();
        const table: [RegExp, string][] = [[/^!|놀|exclam|surpri/iu, "exclamation"], [/^\?|물음|question|confus/iu, "question"], [/♥|하트|heart|love|사랑/iu, "heart"], [/땀|sweat|당황/iu, "sweat"], [/화|분노|anger|angry|💢/iu, "anger"], [/…|\.\.\.|ellipsis|말없/iu, "ellipsis"], [/z{2,}|잠|sleep/iu, "sleep"], [/반짝|sparkle|✨/iu, "sparkle"], [/전구|idea|생각났/iu, "idea"], [/♪|노래|music/iu, "music"], [/미소|smile|웃/iu, "smile"]];
        const emote = table.find(([re]) => re.test(raw))?.[1] ?? "exclamation";
        out.push({ kind: "emote", target: idFor(key), emote, durationMs: 900 });
        effects.push(`a '${emote}' balloon pops over ${b.who}'s head`);
        break;
      }
      case "music": {
        const action = b.action ?? "bgm";
        if ((action === "bgm" || action === "se" || action === "bgs") && !b.query?.trim()) { warnings.push("music: bgm·se·bgs 는 query(음원 낱말)가 필요하다."); break; }
        // 음원 낱말을 실제 음원 id 로 — 없는 낱말(sad·ghost)은 장면 전체를 «없는 리소스»로 실패시켰다(2026-10-24 h-fog-ghost).
        let resourceId: string | undefined;
        if (action === "bgm" || action === "se" || action === "bgs") {
          const q = b.query!.trim().toLowerCase();
          // 공포 효과음·환경음(비명·심장·삐걱·물방울·웅웅·속삭임·쾅·발소리)은 묶음에 없다 — 내장 합성으로 한 번 만들어 다시 쓴다.
          const horror = action !== "bgm" ? horrorSoundFor(q) : undefined;
          if (horror) {
            const have = Object.values(project().assets.uploaded ?? {}).find((a) => a.kind === "sound" && a.name === horror.name);
            if (have) resourceId = have.id;
            else {
              const made = run.call("generate_original_se", { name: horror.name, brief: horror.brief, patch: horror.patch });
              const id = (made.data as { resourceId?: string } | undefined)?.resourceId;
              if (made.ok && id) resourceId = id;
            }
          }
          const SYN: [RegExp, string[]][] = [[/sad|sorrow|슬픈|슬픔|비극|애도|tear/u, ["mystery", "night", "town"]], [/ghost|horror|유령|공포|귀신|scary|eerie|으스스/u, ["mystery", "dungeon", "night"]], [/festival|party|축제|잔치|celebrat/u, ["축제", "festival", "town"]], [/battle|fight|전투|싸움|boss|보스/u, ["battle"]], [/thunder|천둥|번개|lightning/u, ["explosion", "폭발", "boom"]], [/calm|peace|평화|잔잔|town|마을/u, ["town"]], [/wind|바람/u, ["wind"]]];
          // 환경음: 프로젝트에 이미 넣은 스토어 환경음(oprnSound group ambient)을 장소·날씨 낱말로 먼저 고른다 — store_find_sound{ambient} 와 같은 순위.
          if (!resourceId && action === "bgs") {
            const installed = Object.values(project().assets.uploaded ?? {}).flatMap((a) => {
              const sound = a.kind === "sound" ? readStoreSoundMeta(a.meta) : null;
              return sound?.ambient ? [{ slug: "", version: 0, assetId: a.id, name: a.name, packTitle: "", blob: "", license: "", aiGenerated: false, credits: "", sound }] : [];
            });
            resourceId = rankStoreAmbience(installed, { query: q }, 1)[0]?.assetId;
          }
          const tries = [q, ...(SYN.find(([re]) => re.test(q))?.[1] ?? [])];
          const kind = action === "bgm" ? "bgm" : "se";
          if (!resourceId) for (const t of tries) { const hit = searchResources(kind, t)[0]; if (hit) { resourceId = hit.id.replace(/^(?:bgm|se):/u, ""); break; } }
          if (!resourceId) { warnings.push(`music: '${b.query}' 에 맞는 ${action} 음원을 못 찾아 이 비트는 뺐다 — ${action === "bgs" ? "store_find_sound{ambient:true, query} 로 환경음을 넣거나 " : ""}list_resources 로 음원 id 를 찾아 다시 준다.`); break; }
        }
        out.push(action === "stop" || action === "fade" ? { kind: "music", action } : { kind: "music", action, resourceId: resourceId! });
        effects.push(action === "bgm" ? `the background music changes to a '${b.query}' track (stays after the scene)` : action === "se" ? `a '${b.query}' sound effect plays` : action === "bgs" ? `a looping '${b.query}' ambient sound starts under the music (stays after the scene)` : "the music stops");
        break;
      }
      case "camera": {
        const to = b.to;
        if (typeof to === "string" && /^(back|return|복귀|돌아옴|주인공)$/iu.test(to.trim())) { out.push({ kind: "camera", mode: "return", durationMs: 600, wait: true }); break; }
        let cell: Cell | undefined;
        if (typeof to === "string") {
          const key = keyOf(to) ?? (knownName(to.trim()) ? ensureActor(to.trim(), i) : undefined);
          if (key) cell = sim.actors.get(key)?.cell;
          else {
            const r = resolveWhere(project(), map!, to.trim(), { avoid: [] });
            if (r.note) warnings.push(`camera: ${r.note}`);
            cell = r.cell;
          }
        } else cell = to;
        if (!cell) { warnings.push(`camera: '${String(to)}' 자리를 못 찾았다.`); break; }
        out.push({ kind: "camera", mode: "pan", x: cell.x, y: cell.y, durationMs: 900, wait: true });
        effects.push(`the camera pans to (${cell.x},${cell.y}) and holds, then returns to the hero`);
        out.push({ kind: "wait", ms: 700 });
        break;
      }
      case "look": {
        const key = keyOf(b.who) ?? ensureActor(b.who, i);
        if (!key) { warnings.push(`look: 누군지 모르는 '${b.who}'.`); break; }
        if (!lookedEarly.has(i)) out.push(lookCommand(idFor(key), b.as));
        if (b.as !== "normal") effects.push(`${b.who} is drawn as ${b.as === "shadow" ? "a solid black silhouette" : "a floating translucent ghost"} in the game (the frames show the plain sprite)`);
        break;
      }
      case "vanish": {
        const key = keyOf(b.who) ?? actorIds.get(b.who);
        if (!key || key === PLAYER) { warnings.push(`vanish: 사라지게 할 사람 '${b.who}' 이 없다(주인공은 못 사라진다).`); break; }
        out.push({ kind: "particles", preset: "smoke", target: idFor(key), durationMs: 700 });
        out.push({ kind: "look", target: idFor(key), alpha: 0 });
        out.push({ kind: "wait", ms: 400 });
        const a = sim.actors.get(key); if (a) a.visible = false;
        vanished.add(key);
        effects.push(`${b.who} vanishes in a puff of smoke and is removed from the map`);
        sim.snapshot(`${b.who} 사라짐`);
        break;
      }
      case "clash": {
        planClashBeat(b, i, { sim, out, warnings, effects, keyOf, ensureActor, idFor });
        break;
      }
      case "particles": {
        const key = b.who ? (keyOf(b.who) ?? ensureActor(b.who, i)) : PLAYER;
        if (!key) { warnings.push(`particles: 대상 '${b.who}' 을(를) 찾지 못했다.`); break; }
        out.push({ kind: "particles", preset: b.preset, target: idFor(key), durationMs: Math.max(200, Math.min(5000, Math.round(b.ms ?? 900))), sizePercent: 180 });
        effects.push(`${b.preset} particles burst on ${b.who ?? "player"}`);
        break;
      }
    }
  });
  if (out.length === 0) return fail("옮길 수 있는 비트가 하나도 없다.", [mapId]);
  sim.snapshot("끝");
  // 말 걸기·밟기로 도는 장면이 새로 세운 «나타나는» 사람은 장면 전까지 맵에 서 있으면 안 된다(밤 그림자가 낮부터 보였다).
  // 그 사람의 페이지에 「장면 시작」 스위치 조건을 걸고, 장면 첫 명령으로 그 스위치를 켠다.
  // 게임 시작 장면만 곧바로 돌므로 숨김 스위치가 필요 없다. 들어오면(enter)·엔딩 장면은 그 전까지 한참 맵에 서 있게 되니 같이 가린다.
  // 걸어서 다가오는 사람(처음부터 보이게 둔다)도 장면이 늦게 도는 엔딩·들어오면 장면에서는 그 전까지 맵에 서 있으면 안 된다 — 함께 가린다.
  const gated = whenRaw === "game-start" && !spec.hostId ? [] : [...new Set([...hiddenFromStart, ...(whenRaw === "enter" || spec.hostId ? [...createdActors] : [])])].filter((id) => createdActors.has(id));
  let gateSwitch: string | undefined;
  if (gated.length > 0) {
    const key = `v2scene_${(run.calls.length * 7919 + gated.length * 104729 + Date.now()) % 1_000_000}`;
    // 스위치 하나만 선언한다 — create_quest_flags 는 안 쓰는 _done·_progress 까지 만들어 「선언만 하고 안 쓰는 깃발」이 됐다(2026-10-24 스위트).
    const fl = run.call("declare_story_flag", { action: "declare", id: key.replace(/_/gu, "-"), kind: "switch", targetId: `sw_${key}_shown`, description: "장면 전에는 숨겨 둔 사람(장면이 켠다)" });
    gateSwitch = fl.ok ? ((fl.data ?? {}) as { flag?: { targetId?: string } }).flag?.targetId
      // 앞서 실패한 장면이 같은 스위치를 이미 선언했으면 그것을 그대로 쓴다(「이미 등록되어 있습니다」로 장면이 깨졌다 — h-fog-ghost).
      : /이미 등록/u.test(String(fl.summary)) ? `sw_${key}_shown` : undefined;
    if (gateSwitch) {
      const cur = findMap(run.ctx.project, mapId);
      for (const id of gated) {
        const e = cur ? eventsOf(cur).find((x) => x.id === id) : undefined;
        if (!e?.pages?.length) continue;
        run.call("upsert_event", { mapId, replacePages: true, event: { id, pages: e.pages.map((pg) => ({ ...structuredClone(pg), conditions: [...(pg.conditions ?? []), { kind: "switch", switchId: gateSwitch, value: true }] })) } });
      }
    } else warnings.push("장면 전 숨김 스위치를 못 만들어 나타나는 사람이 장면 전에도 보인다.");
  }
  // 장면에서 사라진(vanish) 새 사람은 장면이 끝난 뒤에도 맵에서 없어야 한다 — 투명도는 실행 중에만 남아 다시 들어오거나 불러오면
  // 회상 속 인물이 가게에 말 없는 손님처럼 다시 섰다(2026-10-25 장난감 가게 G37). 「사라짐」 스위치를 장면 끝에 켜고, 그 사람 페이지는 꺼져 있을 때만 보인다.
  const shownHandled = gateSwitch !== undefined && gated.every((id) => vanished.has(id));
  const gone = [...vanished].filter((id) => createdActors.has(id) && !(shownHandled && gated.includes(id)));
  let goneSwitch: string | undefined;
  if (gone.length > 0) {
    const key = `v2gone_${(run.calls.length * 7919 + gone.length * 104729 + Date.now()) % 1_000_000}`;
    const fl = run.call("declare_story_flag", { action: "declare", id: key.replace(/_/gu, "-"), kind: "switch", targetId: `sw_${key}`, description: "장면에서 사라진 사람(장면 끝에 켜면 맵에서 없어진다)" });
    goneSwitch = fl.ok ? ((fl.data ?? {}) as { flag?: { targetId?: string } }).flag?.targetId : /이미 등록/u.test(String(fl.summary)) ? `sw_${key}` : undefined;
    if (goneSwitch) {
      const cur = findMap(run.ctx.project, mapId);
      for (const id of gone) {
        const e = cur ? eventsOf(cur).find((x) => x.id === id) : undefined;
        if (!e?.pages?.length) continue;
        run.call("upsert_event", { mapId, replacePages: true, event: { id, pages: e.pages.map((pg) => ({ ...structuredClone(pg), conditions: [...(pg.conditions ?? []), { kind: "switch", switchId: goneSwitch, value: false }] })) } });
      }
    } else warnings.push("장면에서 사라진 사람을 장면 뒤에도 숨길 스위치를 못 만들어, 다시 들어오면 그 사람이 다시 보일 수 있다.");
  }
  const beats: Record<string, unknown>[] = [
    ...(gateSwitch ? [{ kind: "switch", switchId: gateSwitch, value: true }] : []),
    ...hiddenFromStart.map((id) => ({ kind: "look", target: id, alpha: 0 })),
    ...(letterbox ? [{ kind: "letterbox", show: true, size: 12, durationMs: 500, wait: true }] : []),
    ...out,
    ...(letterbox ? [{ kind: "letterbox", show: false, durationMs: 400 }] : []),
    // 장면 전용 사람이 모두 사라졌으면 스위치를 다시 꺼서 맵에서 아주 없앤다(다시 들어와도 안 보이게).
    ...(shownHandled ? [{ kind: "switch", switchId: gateSwitch, value: false }] : []),
    ...(goneSwitch ? [{ kind: "switch", switchId: goneSwitch, value: true }] : []),
  ];

  // 4) 기계 검사 — 걷기마다 3칸 이상·목적지 도착, 대사는 듣는 사람 곁(2칸)에서.
  const checks: MachineCheck[] = [];
  for (const w of sim.walks) {
    // 곁에 서 있던 사람이 다가서는 걷기는 짧아도 된다 — 3걸음을 채우라고 하면 모델이 그 사람의 자리를 멀리 옮겼다
    // (2026-11-11 작은 일 둘째 묶음 walk-up-greet-starter: 한 칸 옆의 미루를 move_event 로 두 칸 물렸다).
    const ok = w.reached && (w.steps >= MIN_WALK || !!w.besideAlready);
    checks.push({ id: "cutscene-walk", mapId, ok, at: w.goal,
      detail: `${w.who} (${w.from.x},${w.from.y})→(${w.goal.x},${w.goal.y}) ${w.steps}걸음${w.onRoad ? `(길 위 ${w.onRoad}칸)` : ""} — ${ok ? "통과" : w.reached ? `${MIN_WALK}걸음 미만이라 걷는 장면으로 안 읽힌다` : `목적지 '${w.intent}' 에 닿지 못한다`}` });
  }
  {
    // 장면 길이: 한 사람이 장면 안에서 30걸음 넘게 걸으면(한 걸음 약 ¼초 + 정지) 플레이어가 15초 넘게 서서 본다 —
    // 2026-10-24 밤 컷신: 그림자 62걸음, 한 번 말 걸기 안에 안 끝나 보였다. 지나가는 사람은 짧은 한 구간으로.
    const per = new Map<string, number>();
    for (const w of sim.walks) per.set(w.who, (per.get(w.who) ?? 0) + w.steps);
    for (const [who, n] of per) if (!isHero(who) && n > 30) {
      checks.push({ id: "cutscene-length", mapId, ok: false, detail: `${who} 이(가) 장면 안에서 ${n}걸음 걷는다 — 너무 길다(30걸음 이하로: 걷기 비트를 줄이거나 가까운 자리 낱말로)` });
    }
  }
  {
    // 대사 순간 위치: 그 대사 비트를 옮길 때 적어 둔 자리.
    for (const m of sayMoments) {
      const b = { who: m.who, text: m.text };
      const a = { x: m.x, y: m.y, visible: m.visible };
      const d = chebyshev(a, { x: m.hx, y: m.hy });
      checks.push({ id: "cutscene-talk", mapId, ok: d <= 2 && a.visible, at: { x: a.x, y: a.y }, detail: `${b.who} 의 대사 «${b.text.slice(0, 20)}» — 주인공과 ${d}칸${a.visible ? "" : "(안 보임)"}${d <= 2 ? "" : ", 멀리서 말한다"}` });
    }
  }

  // 5) 컷신 이벤트 자리(보이지 않는 연출 이벤트) — 사람·주인공 칸을 피한 빈 칸.
  const areaTrigger = redoTriggerObj?.kind === "locationTransition" && redoTriggerObj.transition === "leave" ? "locationLeave" : "locationEnter";
  const trigger = when === "game-start" ? "auto" : when === "talk" ? "action" : when === "area" ? areaTrigger : "playerTouch";
  // 말 걸기 장면의 where 가 그 맵에 이미 있는 물건·사람 이벤트 이름 하나와 같으면 그 이벤트가 자리다(새 투명 칸을 만들지 않는다).
  // 2026-11-01 cheap r6 flash: add_event({kind:"talk", where:"책상"}) 이 「자리 낱말 '책상' 을 몰라」 시작 근처 빈 칸에 새 이벤트를 세워
  // 플레이어가 책상을 조사해도 단서가 안 나왔다.
  const namedHost = !redoEv && !hostId && when === "talk" && typeof spec.where === "string" && spec.where.trim()
    ? (() => { const want = spec.where.trim(); const hits = eventsOf(map!).filter((e) => (e as { name?: string }).name?.trim() === want); return hits.length === 1 ? hits[0] : undefined; })()
    : undefined;
  if (namedHost) warnings.push(`컷신 자리: 이 맵의 「${spec.where}」 이벤트(${namedHost.id} (${namedHost.x},${namedHost.y}))에 붙였다 — 그것을 조사하면 이 장면이 돈다.`);
  const existingHost = redoEv ? eventsOf(map!).find((e) => e.id === redoEv.id) : hostId ? eventsOf(map!).find((e) => e.id === hostId) : namedHost;
  const hostCell = existingHost ? { cell: { x: existingHost.x, y: existingHost.y }, note: undefined as string | undefined }
    : earlyHost ?? resolveWhere(project(), map!, when === "game-start" ? undefined : spec.where, { ...(spec.at ? { at: spec.at } : {}), avoid: [...used, ...sim.walks.flatMap((w) => w.path)], lockRegion: run.ctx.lockRegion });
  if (hostCell.note && when !== "game-start") warnings.push(`컷신 자리: ${hostCell.note}`);
  const args: Record<string, unknown> = {
    mapId, x: hostCell.cell.x, y: hostCell.cell.y, trigger, beats, skippable: true, mode: "replace",
    once: when === "game-start" || when === "area" || when === "touch",
    ...(when === "area" && triggerLocationId ? { locationId: triggerLocationId } : {}),
    ...(when === "area" && !triggerLocationId && triggerArea ? { area: triggerArea } : {}),
    ...(existingHost ? { eventId: existingHost.id } : hostId ? { eventId: hostId } : {}),
  };
  // after NPC 의 페이지를 못 고르면 장면을 만들기 전에 멈춘다(장면 배우·투명 이벤트를 남기지 않는다).
  if (spec.after) {
    const pre = findMap(run.ctx.project, mapId);
    const npc0 = pre ? findNpcByName(pre, spec.after) : undefined;
    const pre0 = npc0?.pages?.length ? afterPageChoice(npc0, spec.afterPage) : undefined;
    if (pre0?.problem) return fail(pre0.problem, [mapId]);
  }
  const cut = run.call("script_cutscene", args);
  for (const w of cut.warnings ?? []) warnings.push(`컷신: ${w}`);
  if (!cut.ok) return fail(`컷신을 만들지 못했다 — ${String(cut.summary).slice(0, 200)}`, [mapId]);
  const cd = (cut.data ?? {}) as { eventId?: string; pageId?: string; unsupportedCommands?: unknown };
  const cutId = cd.eventId ?? hostId;
  if (!cutId) return fail("script_cutscene 가 이벤트 id 를 안 돌려줬다.", [mapId]);
  if (Array.isArray(cd.unsupportedCommands) && cd.unsupportedCommands.length > 0) warnings.push(`지원 안 되는 명령: ${JSON.stringify(cd.unsupportedCommands).slice(0, 160)}`);
  if (chooses.length) {
    // 고르는 말 자리 표지를 choices 명령으로 바꾼다(2026-10-31 씬 벤치 terra 흥정: add_event 에 선택이 없어 patch_event_page 로 중첩 선택지를 손으로
    // 쓰다 changeGold 형식으로 두 번 거절 → 막힘. 판정 「흥정 선택지 없음 — 일반 상점 창만」).
    const m0 = findMap(run.ctx.project, mapId);
    const e0 = m0 ? eventsOf(m0).find((e) => e.id === cutId) : undefined;
    const pi = e0?.pages ? Math.max(0, e0.pages.findIndex((p) => (cd.pageId ? p.id === cd.pageId : p.name === "컷신"))) : -1;
    const pg = pi >= 0 ? e0!.pages![pi] : undefined;
    if (pg) {
      const swapped = (pg.commands ?? []).flatMap((c): Command[] => {
        const name = (c as { kind?: string; name?: string }).kind === "label" ? String((c as { name?: string }).name ?? "") : "";
        if (!name.startsWith(CHOOSE_LABEL)) return [c];
        const ch = chooses[Number(name.slice(CHOOSE_LABEL.length))];
        const faceFor = (who: string): string | undefined => {
          if (!who || isHero(who)) return heroFace(run.ctx.project);
          const id = actorIds.get(who) ?? (m0 ? findNpcByName(m0, who)?.id : undefined);
          return id && m0 ? npcFace(m0, id) : undefined;
        };
        return ch ? chooseCommand(run.ctx.project, ch, warnings, faceFor) : [c];
      });
      const res = run.call("patch_event_page", { mapId, eventId: cutId, pageIndex: pi, set: { commands: swapped } });
      if (!res.ok) warnings.push(`choose: 선택지를 넣지 못했다 — ${String(res.summary).slice(0, 200)}`);
    }
  }

  // 6) 컷신 검사(probe).
  const after = findMap(run.ctx.project, mapId);
  const ev = after ? eventsOf(after).find((e) => e.id === cutId) : undefined;
  const page = ev?.pages?.find((p) => (cd.pageId ? p.id === cd.pageId : p.name === "컷신")) ?? ev?.pages?.[0];
  const commands = ((page?.commands ?? ev?.commands ?? []) as Command[]);
  let probeNote = "";
  if (commands.length > 0) {
    try {
      const p = probeCutscene(run.ctx.project, commands, { width: 640, height: 360 });
      for (const issue of p.issues) warnings.push(`probe: ${issue}`);
      probeNote = ` · probe ${Math.round(p.durationMs / 100) / 10}초, 대사 ${p.sayCount}줄, 문제 ${p.issues.length}`;
    } catch (e) {
      warnings.push(`probe 실행 실패: ${String((e as Error).message ?? e).slice(0, 120)}`);
    }
  } else {
    warnings.push("만든 페이지에서 명령을 못 읽어 probe 를 돌리지 못했다.");
  }

  // 7) 「누구와 대화가 끝나면」 — 만든 장면 명령을 그 NPC 의 말 걸기 페이지 끝에 붙이고(셀프 스위치 D 로 한 번만),
  //    D 가 켜진 뒤엔 원래 대사만 하는 페이지를 덧붙인다. 장면을 담았던 투명 이벤트는 지운다.
  let hostEventId = cutId;
  if (spec.after) {
    const cur = findMap(run.ctx.project, mapId);
    const npc = cur ? findNpcByName(cur, spec.after) : undefined;
    if (!npc || !npc.pages?.length) warnings.push(`after: '${spec.after}' NPC 를 이 맵에서 못 찾아 따로 선 장면 이벤트로 남겼다.`);
    else if (commands.length === 0) warnings.push("after: 장면 명령을 못 읽어 NPC 에 잇지 못했다.");
    else {
      // 어느 페이지에 이을까: 말 걸기 페이지가 여럿이면(낮·밤, 사건 전·후) 모델이 afterPage 로 고른다.
      // 예전엔 늘 0번(낮 기본) 끝에 붙이고 「장면 뒤」 페이지를 맨 끝에 둬서, 셀프 스위치 D 가 켜진 뒤 밤 페이지의 기존 회상까지 가렸다
      // (2026-10-25 장난감 가게 고치기 2턴: 오르골 추억이 밤 페이지에 있었다).
      const choice = afterPageChoice(npc, spec.afterPage);
      const pick = choice.pick;
      if (pick === undefined) {
        run.call("remove_event", { mapId, eventId: cutId });
        return fail(choice.problem!, [mapId]);
      } else {
      const p0 = npc.pages[pick]!;
      const talked = { ...structuredClone(p0), id: undefined, name: `${p0.name ?? "대화"} (장면 뒤)`, conditions: [...(p0.conditions ?? []), { kind: "selfSwitch", key: "D", value: true }] };
      const afterLines = (spec.afterTalk ?? []).map((t) => String(t).trim()).filter(Boolean);
      if (afterLines.length) {
        const face = (p0.commands ?? []).find((c) => (c as { kind?: string }).kind === "changeFace");
        talked.commands = [...(face ? [structuredClone(face)] : []), ...afterLines.map((body) => ({ kind: "text", speaker: npc.name, body }))] as typeof talked.commands;
      }
      delete (talked as { id?: string }).id;
      // 같은 사람에게 장면을 다시 이으면(고치기·다시 부르기) 앞 장면을 떼고 바꾼다 — 전에는 대화 끝에 장면이 두 번·네 번 쌓이고
      // 「장면 뒤」 페이지도 늘어 같은 대사가 되풀이됐다(2026-10-31 씬 벤치 terra 배신 r1: add_event 네 번 → 판정 「같은 대사가 여러 번」).
      const baseCmds = (p0.commands ?? []) as unknown as { kind?: string; name?: string }[];
      const mark = baseCmds.findIndex((c) => c.kind === "label" && c.name === AFTER_SCENE_LABEL);
      const prevAfter = mark >= 0 ? npc.pages[pick + 1] : undefined;
      const isAfter = !!prevAfter && /\(장면 뒤\)$/u.test(String(prevAfter.name ?? "")) && (prevAfter.conditions ?? []).some((c) => (c as { kind?: string; key?: string }).kind === "selfSwitch" && (c as { key?: string }).key === "D");
      // 첫 대화에서 뺀 상점 창은 앞 「장면 뒤」 페이지에 남아 있다 — 다시 이을 때 원래 대사에 되살린다.
      const keptShops = isAfter ? ((prevAfter!.commands ?? []) as unknown as { kind?: string }[]).filter((c) => c.kind === "shop") : [];
      const original = mark >= 0 ? [...baseCmds.slice(0, mark), ...keptShops] : baseCmds;
      const srcPages = npc.pages.slice();
      if (!afterLines.length) talked.commands = structuredClone(original) as unknown as typeof talked.commands;
      if (mark >= 0) {
        // 앞 장면의 「장면 뒤」 페이지(고른 페이지 바로 뒤, 셀프 스위치 D 조건)를 걷는다 — 새 것으로 바꾼다.
        if (isAfter) srcPages.splice(pick + 1, 1);
        warnings.push(`'${spec.after}' 에 이어 둔 앞 장면을 이 장면으로 바꿨다(겹쳐 쌓지 않는다).`);
      }
      // 상점 NPC 의 첫 대화는 상점 창을 빼고 곧장 장면으로 간다 — 상점 창이 먼저 떠 장면 도입을 가리고(판정 「시작하자마자 상점 창이 먼저」), 흥정은
      // 정가로 산 뒤에 흥정하는 꼴이 됐다(2026-10-31 sc-narr-a1 배신·흥정). 상점은 장면 뒤 대화(afterTalk 가 없으면 원래 대사)에 남는다.
      const opener = (original as unknown as { kind?: string }[]).filter((c) => c.kind !== "shop");
      if (opener.length !== original.length) warnings.push(`'${spec.after}' 첫 대화에서는 상점 창을 빼고 바로 장면으로 간다(그 뒤 대화에서 상점이 열린다${afterLines.length ? " — afterTalk 를 줬으니 상점 없이 그 대사만" : ""}).`);
      const first = { ...structuredClone(p0), commands: [...structuredClone(opener), { kind: "label", name: AFTER_SCENE_LABEL }, ...structuredClone(commands), { kind: "setSelfSwitch", key: "D", value: true }] };
      // 「장면 뒤」 페이지는 고른 페이지 바로 뒤에 둔다 — 뒤쪽 페이지(밤·사건 뒤)가 조건이 맞으면 여전히 이긴다.
      const pages: unknown[] = srcPages.map((pg) => structuredClone(pg));
      pages.splice(pick, 1, first, talked);
      const up = run.call("upsert_event", { mapId, replacePages: true, event: { id: npc.id, pages } });
      if (!up.ok) warnings.push(`after: NPC 에 잇지 못했다 — ${String(up.summary).slice(0, 160)}`);
      else {
        run.call("remove_event", { mapId, eventId: cutId });
        hostEventId = npc.id;
        warnings.push(`장면을 '${spec.after}' ${pick}번 페이지 대화 끝에 이었다(한 번만 — 그 뒤엔 원래 대사).`);
      }
      }
    }
  }

  // 말없이 글만 나오는 조사·읽기(걷는 사람·나타나는 사람 없이 내레이션 한두 줄)는 연출한 장면이 아니다 — 무대(stage)를 싣지 않는다.
  // 실으면 연출 비평가가 「두 인물이 멀다」「표지판이 가려진다」 로 고치기 할 일을 열고, 고칠 장면이 없어 막힘으로 닫힌다(2026-11-11 작은 일 재측정 sign·examine).
  const plainRead = when !== "game-start" && !spec.after && !sim.walks.length && !actorIds.size
    && spec.beats.every((b) => b.do === "say" && NARRATOR.test(String(b.who ?? "").trim()));
  const walkLine = sim.walks.map((w) => `${w.who} ${w.steps}걸음${w.onRoad ? `(길 ${w.onRoad})` : ""}→(${w.goal.x},${w.goal.y})`).join(", ");
  const bad = checks.filter((c) => !c.ok);
  const eventIds = [{ mapId, eventId: hostEventId }, ...[...actorIds.values()].map((eventId) => ({ mapId, eventId }))];
  const hero = leaderCharset(run.ctx.project);
  return {
    ok: true,
    mapIds: [mapId],
    summary: `${plainRead ? (when === "talk" ? "조사 글" : "밟으면 나오는 글") : "컷신"} '${cutId}' (${trigger}, 비트 ${beats.length}, ${when === "game-start" ? "한 번만" : when}${letterbox ? ", 레터박스" : ""}) 을 ${mapId} 에 만듦 — 걷기 ${walkLine || "없음"}` +
      `${[...followUps].length ? ` · 컷신 뒤 대화: ${[...followUps].map(([n, l]) => `${n} «${l[0]?.slice(0, 24)}»`).join(", ")}` : ""}${probeNote}${bad.length ? ` · 무대 검사 문제 ${bad.length}` : ""}`,
    warnings,
    missingArt: [],
    calls: run.calls.slice(firstCall),
    eventIds,
    ...(plainRead ? {} : { stage: { mapId, hostEventId: cutId, frames: sim.frames, walks: sim.walks, checks, letterbox, effects, ...(hero ? { hero } : {}) } }),
  };
}
