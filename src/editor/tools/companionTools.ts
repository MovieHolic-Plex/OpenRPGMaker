// editor/tools/companionTools.ts
// 동료(플레이어를 따라오는 액터/마스코트) 전용 저작 툴.
//
// 왜 별도 파일인가: 동료의 단일 진실 원천은 데이터베이스 레코드가 아니라 런타임 세션
// (PlaySession.followers / monsterParty)이다. 저작 수단은 이벤트 커맨드(addFollower)이고,
// 전역 규칙만 project.system.companions 에 산다. 그래서 add_companion 은 event 도메인,
// configure_companion_rules 는 system 도메인으로 노출한다.
//
// 그래픽은 반드시 charsetFollowerGraphic 을 거친다 — addFollower.graphic.pattern 은
// "0~3 패턴"이 아니라 시트 프레임 인덱스이고, 원시 숫자를 넣으면 캐릭터가 0번으로 고정된다.

import { nestedCommandLists } from "@/project/authoredCommandIndex";
import { npcGraphicMissNote, pickNpcGraphic } from "@/assets/charsetQuery";
import { decodeCharsetFrameIndex } from "@/assets/easyrpgRtp";
import { pageAtStart } from "@/project/eventPageNow";
import {
  charsetFollowerGraphic,
  MAX_FOLLOWER_TRAIL_POINTS,
  resolveCompanionRules,
} from "@/project/followers";
import type { Command, EventPage, EventPageGraphic, GameEvent, GameMap, Project, Trigger } from "@/project/types";
import { genId } from "@/util/id";
import { ensureNamedSwitch } from "./flagHelpers";
import { requireMap, inMapBounds } from "./mapHelpers";
import { resolveGraphicQuery } from "./eventCompile";
import { resolveEventPlacement, upsertEventIntoMap } from "./eventTools";
import { heroCharacterResourceId } from "./cutsceneCharacterLock";
import { nested } from "./jrpgVolumeTools";
import { ToolError, type ToolDefinition, type ToolExecResult } from "./types";

const PASSIVE: EventPage["movement"] = { type: "fixed", speed: 3, frequency: 3 };

type CompanionWho =
  | { readonly kind: "actor"; readonly actorId: string }
  | { readonly kind: "graphic"; readonly graphic: EventPageGraphic; readonly label: string };

function resolveWho(project: Project, value: unknown): CompanionWho {
  if (typeof value !== "object" || value === null || Array.isArray(value)) {
    throw new ToolError(
      'who 는 {actorId} | {query} | {textureKey, characterIndex} 객체여야 합니다.',
      { code: "companion-who" }
    );
  }
  const record = value as { actorId?: unknown; query?: unknown; textureKey?: unknown; characterIndex?: unknown };

  if (typeof record.actorId === "string" && record.actorId.trim().length > 0) {
    const actorId = record.actorId.trim();
    const actor = project.database.actors.find((entry) => entry.id === actorId);
    if (!actor) {
      const known = project.database.actors.map((entry) => `${entry.id}(${entry.name})`).slice(0, 12).join(", ");
      throw new ToolError(
        `who.actorId 가 데이터베이스에 없습니다: ${actorId}. 보유 액터: ${known || "없음"}. get_database_records(kind:"actors")로 확인하세요.`,
        { code: "companion-actor-missing" }
      );
    }
    return { kind: "actor", actorId };
  }

  if (typeof record.textureKey === "string" && record.textureKey.trim().length > 0) {
    const characterIndex = typeof record.characterIndex === "number" ? Math.trunc(record.characterIndex) : 0;
    if (characterIndex < 0 || characterIndex > 7) {
      throw new ToolError("who.characterIndex 는 0~7 이어야 합니다(charset 한 장에 캐릭터 8칸).", { code: "companion-character-index" });
    }
    return {
      kind: "graphic",
      graphic: charsetFollowerGraphic(record.textureKey.trim(), characterIndex),
      label: `${record.textureKey.trim()}#${characterIndex}`,
    };
  }

  if (typeof record.query === "string" && record.query.trim().length > 0) {
    const query = record.query.trim();
    const entry = pickNpcGraphic(query, { overrides: project.charsetLabels });
    if (!entry) {
      throw new ToolError(
        `동료 그래픽 검색어에 맞는 charset 을 찾지 못했습니다: "${query}".${npcGraphicMissNote(query, project.charsetLabels)} list_npc_graphics 또는 list_resources(kind:"charset")로 후보를 조회하거나 who 를 {textureKey, characterIndex}로 지정하세요.`,
        { code: "graphic-not-found" }
      );
    }
    return {
      kind: "graphic",
      graphic: charsetFollowerGraphic(entry.textureKey, entry.characterIndex),
      label: query,
    };
  }

  throw new ToolError('who 에 actorId · query · textureKey 중 하나가 필요합니다.', { code: "companion-who" });
}

function companionDisplayName(project: Project, who: CompanionWho, nameArg: unknown): string {
  if (typeof nameArg === "string" && nameArg.trim().length > 0) return nameArg.trim();
  if (who.kind === "actor") {
    const actor = project.database.actors.find((entry) => entry.id === who.actorId);
    return actor?.name?.trim() || who.actorId;
  }
  return who.label;
}

function companionEventGraphic(project: Project, who: CompanionWho | undefined): EventPageGraphic {
  if (who?.kind === "graphic") return who.graphic;
  const actor = who?.kind === "actor"
    ? project.database.actors.find((entry) => entry.id === who.actorId)
    : undefined;
  const resourceId = actor?.characterResourceId?.trim();
  if (resourceId) return charsetFollowerGraphic(resourceId, actor?.characterIndex ?? 0);
  // 액터에 걷는 그림이 없으면 주민 그림으로 대체하지 않는다 — 고양이 동료가 마을 사람으로 서 있었다(2026-09-27 전수 조사).
  if (actor) {
    throw new ToolError(
      `동료 '${actor.name || actor.id}' 에 걷는 그림(characterResourceId)이 없습니다. 다른 그림으로 대체하지 않습니다 — ` +
        `upsert_actor 로 그림을 정하거나 who 를 {textureKey, characterIndex} 로 주세요.`,
      { code: "graphic-not-found" },
    );
  }
  return resolveGraphicQuery("villager");
}

function addFollowerCommand(who: CompanionWho, name: string, hidden: boolean): Command {
  if (who.kind === "actor") {
    return { kind: "addFollower", actorId: who.actorId, name } as Command;
  }
  const graphic = hidden ? { ...who.graphic, transparent: true } : who.graphic;
  return { kind: "addFollower", name, graphic } as Command;
}

function findEvent(project: Project, eventId: string, mapId: unknown): { map: GameMap; event: GameEvent } {
  const maps = typeof mapId === "string" && mapId.trim().length > 0
    ? [requireMap(project, mapId.trim())]
    : Object.values(project.maps);
  for (const map of maps) {
    const event = map.events.find((entry) => entry.id === eventId);
    if (event) return { map, event };
  }
  throw new ToolError(`이벤트를 찾지 못했습니다: ${eventId}. find_events 로 id 를 확인하세요.`, { code: "companion-event-missing" });
}

/**
 * 명령을 붙일 페이지 — 게임을 막 시작한 상태에서 말을 걸면 도는 페이지다.
 * 왜: 마지막 페이지에 무조건 붙이면 「보스를 잡은 뒤」 같은 조건 페이지에 들어가 말을 걸어도 안 돈다(2026-11-11 파수꾼 데릭).
 * 시작 상태에서 맞는 페이지가 없으면(전부 조건 페이지) 마지막 페이지에 붙인다.
 */
function talkPage(project: Project, event: GameEvent): EventPage | undefined {
  return pageAtStart(project, event) ?? event.pages?.at(-1);
}

/** who 가 비었는가 — 모든 칸을 채우는 모델이 보내는 빈 문자열 채움도 「안 줬다」로 읽는다. */
function blankWho(value: unknown): boolean {
  if (typeof value !== "object" || value === null || Array.isArray(value)) return true;
  const record = value as Record<string, unknown>;
  return !["actorId", "query", "textureKey"].some((key) => typeof record[key] === "string" && (record[key] as string).trim().length > 0);
}

/** 그 NPC 를 파티에 넣을 배우 — 같은 이름의 배우(시작 파티 밖)가 있으면 그것, 없으면 그 사람의 이름·걷는 그림으로 새로 만든다. */
function actorForNpc(project: Project, event: GameEvent, page: EventPage | undefined): { actorId: string; created: boolean } {
  const spoken = (page?.commands ?? []).find((command) => command.kind === "text" && command.speaker?.trim());
  const name = (spoken?.kind === "text" ? spoken.speaker?.trim() : undefined) || event.name?.trim() || page?.name?.trim() || event.id;
  const party = new Set(project.session?.partyActorIds ?? []);
  const known = project.database.actors.find((actor) => actor.name === name && !party.has(actor.id));
  if (known) return { actorId: known.id, created: false };
  const sprite = page?.graphic?.sprite?.id;
  const lead = project.database.actors.find((actor) => party.has(actor.id)) ?? project.database.actors[0];
  const classId = lead?.classId ?? project.database.classes[0]?.id;
  if (!sprite || !classId) {
    throw new ToolError(`joinParty: '${event.id}' has no walking sprite (or the database has no class) to make a party actor from. Give who:{actorId} of a database actor instead (get_database_records collection:"actors").`, { code: "companion-who" });
  }
  const actorId = `actor_${event.id.replace(/^ev_/u, "").replace(/[^a-zA-Z0-9_]/gu, "_")}`;
  nested(project, "upsert_actor", {
    actor: { id: actorId, name, classId, initialLevel: lead?.initialLevel ?? 1, characterResourceId: heroCharacterResourceId(sprite), characterIndex: decodeCharsetFrameIndex(page?.graphic?.pattern ?? 0).characterIndex },
  });
  return { actorId, created: true };
}

/** 합류한 사람이 맵에서 떠나는 마지막 페이지를 붙이고, 그 페이지를 켜는 명령을 돌려준다. 이 이벤트가 안 쓰는 셀프 스위치를 고른다. */
function leaveAfterJoining(project: Project, event: GameEvent, page: EventPage): Command {
  const used = JSON.stringify(event.pages ?? []);
  const key = (["A", "B", "C", "D"] as const).find((candidate) => !used.includes(`"key":"${candidate}"`));
  const switchId = `sw_${event.id}_joined`;
  if (!key) ensureNamedSwitch(project, switchId, `${event.name ?? event.id} joined the party`);
  event.pages!.push({
    ...structuredClone(page), id: `${event.id}_joined`, name: "joined", conditions: [key ? { kind: "selfSwitch", key, value: true } : { kind: "switch", switchId, value: true }],
    graphic: { transparent: true }, trigger: { kind: "action" }, priority: "below", overlapForbidden: false, movement: PASSIVE, commands: [],
  });
  return (key ? { kind: "setSelfSwitch", key, value: true } : { kind: "setSwitch", switchId, value: true }) as Command;
}

/**
 * addFollower 는 걸어서 따라오는 모습뿐이다 — 전투 파티(partyActorIds)는 changeParty 만 바꾼다.
 * 「파티에 합류시켜 줘」 수정 턴에서 조수가 추종만 붙이고 「검증 완료」라 보고했다(2026-09-23 도그푸딩).
 */
function partyJoinWarning(event: GameEvent, who: CompanionWho | undefined): string[] {
  const actorId = who && "actorId" in who ? (who as { actorId?: string }).actorId : undefined;
  if (!actorId) return [];
  const joins = (commands: readonly Command[] | undefined): boolean => (commands ?? []).some(command =>
    (command.kind === "changeParty" && command.actorId === actorId && command.action === "add")
    || nestedCommandLists(command).some(branch => joins(branch)));
  if (joins(event.commands) || (event.pages ?? []).some(page => joins(page.commands))) return [];
  return [`${event.id}: only the walking follower (addFollower) was attached — '${actorId}' is NOT in the battle party. If the request is «joins the party», call add_companion again with joinParty:true, then confirm with run_scene_test expect partyIncludes:"${actorId}".`];
}

const addCompanion: ToolDefinition = {
  name: "add_companion",
  description:
    "플레이어를 따라오는 동료를 저작한다. target.eventId 면 그 이벤트의 「지금 말을 걸면 도는 페이지」 끝에 붙이고(조건이 아직 안 맞는 뒤 페이지에는 안 붙인다), target.mapId/x/y 면 새 이벤트를 만든다(trigger:\"talk\"=말 걸면 합류하고 사라짐, \"autorun\"=맵 진입 시 1회 자동 합류). who 는 {actorId} 또는 {query:\"고양이\"} 또는 {textureKey, characterIndex}. action:\"remove\" 면 동료를 해제하는 커맨드를 넣는다. 간격·인원 상한 같은 전역 규칙은 configure_companion_rules 가 담당한다. joinParty:true 면 전투 파티에도 넣는다(changeParty add) — 기존 NPC(target.eventId)는 합류 뒤 맵에서 떠나는 페이지가 붙고, who 를 비우면 그 NPC 의 이름·걷는 그림으로 배우를 만든다. 「말을 걸면 동료가 되어 파티에 들어온다」는 이 한 호출이다. joinParty 없이는 걸어서 따라오는 모습(addFollower)만 만든다. run_scene_test expect partyIncludes 로 확인한다.",
  mode: "write",
  parameters: {
    type: "object",
    properties: {
      action: { type: "string", enum: ["add", "remove"], description: "기본 add" },
      who: {
        type: "object",
        description: '{actorId} | {query:"고양이"} | {textureKey:"tex_easyrpg_charset_animal", characterIndex:1}',
        properties: {
          actorId: { type: "string" },
          query: { type: "string" },
          textureKey: { type: "string" },
          characterIndex: { type: "integer" },
        },
      },
      target: {
        type: "object",
        description: "{eventId} 로 기존 이벤트에 추가하거나 {mapId,x,y} 로 새 이벤트를 만든다.",
        properties: {
          eventId: { type: "string" },
          mapId: { type: "string" },
          x: { type: "integer" },
          y: { type: "integer" },
        },
      },
      trigger: { type: "string", enum: ["talk", "autorun"], description: "새 이벤트를 만들 때만 쓴다. 기본 talk" },
      name: { type: "string", description: "동료 표시 이름. 생략 시 액터명/검색어" },
      hidden: { type: "boolean", description: "true 면 투명 동료(그래픽 지정 경로만)" },
      joinParty: { type: "boolean", description: "true = also joins the battle party (changeParty add). Needs who.actorId — or, with target.eventId, leave who out to make the actor from that NPC. The existing NPC gets a final page so it leaves the map after joining." },
      dialogue: {
        description: "선택 합류 대사(문자열 배열 또는 {before?:string[], joined?:string[]})",
        oneOf: [
          { type: "string" },
          { type: "array", items: { type: "string" } },
          {
            type: "object",
            properties: {
              before: { type: "array", items: { type: "string" } },
              joined: { type: "array", items: { type: "string" } },
            },
            additionalProperties: false,
          },
        ],
      },
      all: { type: "boolean", description: "action:\"remove\" 에서 전원 해제" },
    },
    required: ["target"],
    additionalProperties: false,
  },
  invalidArgsExample: {
    who: { query: "고양이" },
    target: { mapId: "map_start", x: 6, y: 5 },
    trigger: "talk",
    name: "야옹이",
  },
  run(draft, args): ToolExecResult {
    const action = args.action === "remove" ? "remove" : "add";
    const target = args.target;
    if (typeof target !== "object" || target === null || Array.isArray(target)) {
      throw new ToolError("target 은 {eventId} 또는 {mapId,x,y} 객체여야 합니다.", { code: "companion-target" });
    }
    const targetRecord = target as { eventId?: unknown; mapId?: unknown; x?: unknown; y?: unknown };

    const joinParty = action === "add" && args.joinParty === true;
    const existing = typeof targetRecord.eventId === "string" && targetRecord.eventId.trim().length > 0
      ? findEvent(draft, targetRecord.eventId.trim(), targetRecord.mapId)
      : undefined;
    const sink = existing ? talkPage(draft, existing.event) : undefined;

    let who: CompanionWho | undefined;
    let name = "";
    let madeActor = false;
    if (action === "add") {
      if (joinParty && existing && blankWho(args.who)) {
        const made = actorForNpc(draft, existing.event, sink);
        who = { kind: "actor", actorId: made.actorId };
        madeActor = made.created;
      } else who = resolveWho(draft, args.who);
      name = companionDisplayName(draft, who, args.name);
    } else if (typeof args.name === "string") {
      name = args.name.trim();
    }
    if (joinParty && who?.kind !== "actor") {
      throw new ToolError('joinParty needs a database actor: give who:{actorId} (get_database_records collection:"actors"), or use target:{eventId} of an existing NPC and leave who out — the actor is then made from that NPC.', { code: "companion-who" });
    }

    const command: Command = action === "add"
      ? addFollowerCommand(who as CompanionWho, name, args.hidden === true)
      : args.all === true || name.length === 0
        ? ({ kind: "removeFollower", all: true } as Command)
        : ({ kind: "removeFollower", name } as Command);
    const join: Command[] = joinParty && who?.kind === "actor" ? [{ kind: "changeParty", actorId: who.actorId, action: "add" } as Command] : [];
    const beforeLines: string[] = typeof args.dialogue === "string"
      ? [args.dialogue.trim()].filter(Boolean)
      : Array.isArray(args.dialogue)
        ? args.dialogue.filter((l): l is string => typeof l === "string" && l.trim().length > 0)
        : typeof args.dialogue === "object" && args.dialogue !== null && Array.isArray((args.dialogue as { before?: unknown }).before)
          ? ((args.dialogue as { before: unknown[] }).before).filter((l): l is string => typeof l === "string" && l.trim().length > 0)
          : [];
    const joinedLines: string[] = typeof args.dialogue === "object" && args.dialogue !== null && !Array.isArray(args.dialogue) && Array.isArray((args.dialogue as { joined?: unknown }).joined)
      ? ((args.dialogue as { joined: unknown[] }).joined).filter((l): l is string => typeof l === "string" && l.trim().length > 0)
      : [];
    const beforeCmds: Command[] = beforeLines.map((body) => (name ? { kind: "text", speaker: name, body } : { kind: "text", body }) as Command);
    const joinedCmds: Command[] = joinedLines.map((body) => ({ kind: "text", body } as Command));

    if (existing) {
      const { map, event } = existing;
      const pages = event.pages ?? [];
      const commands = sink ? (sink.commands ??= []) : (event.commands ??= []);
      commands.push(...beforeCmds, command, ...join, ...joinedCmds);
      if (joinParty && sink) commands.push(leaveAfterJoining(draft, event, sink));
      const warnings = action === "add" && !joinParty ? partyJoinWarning(event, who) : [];
      const where = sink
        ? `page ${pages.indexOf(sink) + 1} of ${pages.length - (joinParty ? 1 : 0)} ('${sink.id}', the page that runs when the player talks at game start${pages.indexOf(sink) < pages.length - (joinParty ? 2 : 1) ? "; later pages run under their own conditions and do not have it" : ""})`
        : "the event's command list";
      return {
        summary: joinParty
          ? `${map.name} '${event.id}': talking to it now puts '${name}' (${(who as { actorId: string }).actorId}${madeActor ? ", new actor made from this NPC" : ""}) in the battle party and behind the player — added to ${where}.${sink ? ` After joining, the NPC leaves the map (last page '${event.id}_joined').` : ""}`
          : action === "add"
            ? `${map.name} '${event.id}': follower '${name}' added to ${where}.`
            : `${map.name} '${event.id}': remove-follower command added to ${where}.`,
        ...(warnings.length ? { warnings } : {}),
        data: { eventId: event.id, mapId: map.id, action, name, ...(sink ? { pageId: sink.id } : {}), ...(joinParty ? { actorId: (who as { actorId: string }).actorId, joinParty: true } : {}) },
      };
    }

    if (typeof targetRecord.mapId !== "string" || typeof targetRecord.x !== "number" || typeof targetRecord.y !== "number") {
      throw new ToolError("target 에 eventId 또는 {mapId,x,y} 가 필요합니다.", { code: "companion-target" });
    }
    const map = requireMap(draft, targetRecord.mapId);
    const requestedX = Math.trunc(targetRecord.x);
    const requestedY = Math.trunc(targetRecord.y);
    if (!inMapBounds(map, requestedX, requestedY)) {
      throw new ToolError(`동료 이벤트 위치가 맵 밖입니다: (${requestedX}, ${requestedY})`, {
        code: "companion-out-of-bounds",
        mapId: map.id,
        x: requestedX,
        y: requestedY,
      });
    }
    const triggerKind = args.trigger === "autorun" ? "autorun" : "talk";
    const placement = resolveEventPlacement(draft, map, requestedX, requestedY, {
      kind: triggerKind === "talk" ? "interaction" : "character",
      label: "동료 이벤트",
      code: "companion-impassable",
    });
    const id = genId("ev_companion");
    // 이름이 이미 「… 합류」로 끝나면 접미사를 다시 붙이지 않는다(「루카 합류 합류」 방지).
    const eventName = action === "add" ? `${name.replace(/\s*합류$/u, "") || name} 합류` : "동료 해제";
    const graphic: EventPageGraphic = action === "add"
      ? companionEventGraphic(draft, who)
      : { transparent: true };

    let pages: EventPage[];
    if (triggerKind === "autorun") {
      // 자동 실행은 스위치 가드 없이 두면 맵에 들어올 때마다 다시 붙는다.
      const switchId = `sw_${id}_done`;
      ensureNamedSwitch(draft, switchId, `${eventName} 완료`);
      const trigger: Trigger = { kind: "auto" };
      pages = [
        {
          id: `${id}_page`,
          name: eventName,
          conditions: [{ kind: "switch", switchId, value: false }],
          graphic: { transparent: true },
          trigger,
          priority: "below",
          overlapForbidden: false,
          animationType: "fixedGraphic",
          movement: PASSIVE,
          commands: [...beforeCmds, command, ...join, ...joinedCmds, { kind: "setSwitch", switchId, value: true } as Command],
        },
      ];
    } else {
      // 합류한 NPC 가 제자리에 남으면 중복 합류로 읽힌다 — 셀프 스위치 페이지로 사라지게 한다.
      const trigger: Trigger = { kind: "action" };
      // 뒤 페이지가 이긴다 — 「합류 후」 페이지가 뒤에 있어야 합류한 사람이 사라진다(앞에 두면 조건 없는 합류 페이지에 영원히 가려졌다).
      pages = [
        {
          id: `${id}_page`,
          name: eventName,
          conditions: [],
          graphic,
          trigger,
          priority: "same",
          overlapForbidden: true,
          animationType: "fixedGraphic",
          movement: PASSIVE,
          commands: [...beforeCmds, command, ...join, ...joinedCmds, { kind: "setSelfSwitch", key: "A", value: true } as Command],
        },
        {
          id: `${id}_page_joined`,
          name: `${eventName} 후`,
          conditions: [{ kind: "selfSwitch", key: "A", value: true }],
          graphic: { transparent: true },
          trigger,
          priority: "below",
          overlapForbidden: false,
          animationType: "fixedGraphic",
          movement: PASSIVE,
          commands: [],
        },
      ];
    }

    const event: GameEvent = {
      id,
      x: placement.x,
      y: placement.y,
      trigger: pages[0]?.trigger ?? { kind: "action" },
      commands: [],
      pages,
    };
    upsertEventIntoMap(map, event);
    return {
      summary: `${map.name} (${placement.x}, ${placement.y}): placed companion event '${eventName}' — ${triggerKind === "autorun" ? "joins once on map entry" : "joins when talked to, then leaves the map"}${join.length ? "; also added to the battle party" : ""}.`,
      data: { eventId: id, mapId: map.id, x: placement.x, y: placement.y, trigger: triggerKind, action, name },
      ...(placement.adjusted
        ? { warnings: [`동료 이벤트 위치 자동 조정: (${requestedX}, ${requestedY}) → (${placement.x}, ${placement.y})`] }
        : {}),
    };
  },
};

const configureCompanionRules: ToolDefinition = {
  name: "configure_companion_rules",
  description:
    "동료 추종 규칙을 설정한다. formation 은 대형(line=일렬, beside=플레이어 옆에 붙어 다니기). gap 은 일렬 대형의 동료 사이 간격(칸, 1~16): 1이면 바로 뒤, 8이면 여덟 칸씩 벌어져 멀리서 따라온다. maxCompanions 는 동시 추종 인원 상한이고 overflow 는 상한 초과 시 정책(reject=새 동료 거부, replaceOldest=가장 오래된 동료를 밀어냄). clearOnTransfer:true 면 맵 이동 시 동료가 해제된다. fromParty:true 면 파티 선두 뒤 활성 멤버(최대 activeSlots, 기본 4명)가 addFollower 없이 자동으로 따라온다(크로노 트리거식 — 새 게임·불러오기·changeParty 마다 갱신, addFollower 로 이미 붙은 배우는 중복하지 않음). display:\"scenesOnly\" 면 FF6 식 — 필드에서는 선두만 걷고 동료는 숨었다가, 컷신(제어 잠금) 중이거나 이벤트 안에서 선두가 아닌 파티원이 대사를 할 때만 주인공 옆에 나타난다(일반 NPC 대화로는 안 나타남). display:\"follow\"(기본)는 크로노 트리거식 뒤따르기. sceneFormation:\"abreast\" 면 컷신 동안(뒤따르기든 FF6 식이든) 동료가 주인공 좌우 고정 횡대로 서서 주인공과 같은 쪽을 본다(보스와 마주 서는 대형). 몬스터 동행(포켓몬식)은 display 와 별개다. followMode 는 뒤따르는 방식 — breadcrumb(기본) 고전 빵부스러기: 앞사람이 밟은 칸을 한 걸음 뒤에서 그대로 밟음, spaced 옛 띄워 서기. reset:true 면 규칙을 지워 기본값(일렬·간격 1·무제한·유지)으로 되돌린다. 몬스터 열차는 monsterParty 가 지배하므로 상한에 포함되지 않는다.",
  mode: "write",
  domains: ["system"],
  parameters: {
    type: "object",
    properties: {
      gap: { type: "integer", description: "동료 사이 간격(칸). 1~16" },
      maxCompanions: { type: "integer", description: "동시 추종 액터 동료 수 상한. 1~8" },
      overflow: { type: "string", enum: ["reject", "replaceOldest"], description: "상한 초과 시 정책. 기본 reject" },
      formation: { type: "string", enum: ["line", "beside"], description: "line(기본)=일렬로 뒤따라옴, beside=플레이어 사방 인접 칸에 붙어 다님(앞 4명, gap 무시)" },
      clearOnTransfer: { type: "boolean", description: "true 면 맵을 옮길 때 동료가 해제된다. 기본 false(유지)" },
      fromParty: { type: "boolean", description: "true 면 파티 멤버(선두 제외)가 자동으로 따라온다. 기본 false" },
      display: { type: "string", enum: ["follow", "scenesOnly"], description: "follow(기본)=크로노 트리거식 뒤따르기, scenesOnly=FF6 식 — 필드엔 선두만, 이야기 장면에서만 동료가 옆에 선다" },
      sceneFormation: { type: "string", enum: ["nearest", "abreast"], description: "이야기 장면(컷신 중)에서 동료가 서는 자리 — display follow·scenesOnly 둘 다. nearest(기본)=가장 가까운 빈 칸(주인공 앞을 막을 수 있음), abreast=고정 횡대 — 주인공 좌우에 한 줄로 서서 주인공과 같은 쪽을 본다(보스와 마주 서는 장면: 먼저 주인공을 상대 쪽으로 돌린다)" },
      followMode: { type: "string", enum: ["breadcrumb", "spaced"], description: "breadcrumb(기본)=고전 빵부스러기 — 동료마다 앞사람이 밟은 칸을 그대로 한 걸음 뒤에서 밟는다(포켓몬·마더·크로노 트리거: 길 찾기·모퉁이 가로지르기 없음, 주인공이 서면 그 자리에 섬, 맵 이동 직후엔 주인공 칸에 겹쳐 같은 쪽을 보고 섰다가 걸으면 한 명씩 풀려 나옴). spaced=옛 동작(몸 길이만큼 떨어지려고 기다리거나 건너뜀)" },
      reset: { type: "boolean", description: "true 면 규칙 제거(기본값 복귀)" },
    },
    additionalProperties: false,
  },
  invalidArgsExample: { gap: 3, maxCompanions: 2, overflow: "replaceOldest" },
  run(draft, args): ToolExecResult {
    if (args.reset === true) {
      delete draft.system.companions;
      return { summary: "동료 규칙 초기화 — 간격 1칸, 인원 무제한.", data: { reset: true } };
    }
    const current = draft.system.companions ?? {};
    const next = { ...current };
    if (args.gap !== undefined) {
      const gap = Math.trunc(Number(args.gap));
      if (!Number.isFinite(gap) || gap < 1 || gap > 16) {
        throw new ToolError("gap 은 1~16 칸이어야 합니다.", { code: "companion-gap" });
      }
      next.gap = gap;
    }
    if (args.maxCompanions !== undefined) {
      const max = Math.trunc(Number(args.maxCompanions));
      if (!Number.isFinite(max) || max < 1 || max > 8) {
        throw new ToolError("maxCompanions 는 1~8 명이어야 합니다.", { code: "companion-max" });
      }
      next.maxCompanions = max;
    }
    if (args.formation !== undefined) {
      if (args.formation !== "line" && args.formation !== "beside") {
        throw new ToolError('formation 은 "line" 또는 "beside" 여야 합니다.', { code: "companion-formation" });
      }
      next.formation = args.formation;
    }
    if (args.clearOnTransfer !== undefined) {
      next.clearOnTransfer = args.clearOnTransfer === true;
    }
    if (args.fromParty !== undefined) {
      if (args.fromParty === true) next.fromParty = true;
      else delete next.fromParty;
    }
    if (args.display !== undefined) {
      if (args.display !== "follow" && args.display !== "scenesOnly") {
        throw new ToolError('display 는 "follow" 또는 "scenesOnly" 여야 합니다.', { code: "companion-display" });
      }
      if (args.display === "scenesOnly") next.display = "scenesOnly";
      else delete next.display;
    }
    if (args.sceneFormation !== undefined) {
      if (args.sceneFormation !== "nearest" && args.sceneFormation !== "abreast") {
        throw new ToolError('sceneFormation 은 "nearest" 또는 "abreast" 여야 합니다.', { code: "companion-scene-formation" });
      }
      if (args.sceneFormation === "abreast") next.sceneFormation = "abreast";
      else delete next.sceneFormation;
    }
    if (args.followMode !== undefined) {
      if (args.followMode !== "breadcrumb" && args.followMode !== "spaced") {
        throw new ToolError('followMode 는 "breadcrumb" 또는 "spaced" 여야 합니다.', { code: "companion-follow-mode" });
      }
      if (args.followMode === "spaced") next.followMode = "spaced";
      else delete next.followMode;
    }
    if (args.overflow !== undefined) {
      if (args.overflow !== "reject" && args.overflow !== "replaceOldest") {
        throw new ToolError('overflow 는 "reject" 또는 "replaceOldest" 여야 합니다.', { code: "companion-overflow" });
      }
      next.overflow = args.overflow;
    }

    const rules = resolveCompanionRules(next);
    const needed = (rules.maxCompanions ?? 1) * rules.gap;
    if (rules.formation === "line" && needed > MAX_FOLLOWER_TRAIL_POINTS) {
      throw new ToolError(
        `간격 ${rules.gap}칸 × 동료 ${rules.maxCompanions}명 = 궤적 ${needed}칸이 필요하지만 궤적 버퍼는 ${MAX_FOLLOWER_TRAIL_POINTS}칸입니다. 뒤 동료가 플레이어 칸에 겹칩니다 — 간격이나 인원을 줄이세요.`,
        { code: "companion-trail-overflow" }
      );
    }

    draft.system.companions = next;
    const displayNote = (next.display === "scenesOnly" ? " 표시: 선두만(FF6식) — 동료는 이야기 장면에서만 나타남." : "")
      + (next.sceneFormation === "abreast" ? " 장면 대형: 고정 횡대(주인공 좌우 한 줄)." : "")
      + (next.followMode === "spaced" ? " 뒤따르기: 띄워 서기(옛 방식)." : " 뒤따르기: 고전 빵부스러기(밟은 칸 그대로).");
    return {
      summary: (rules.formation === "beside"
        ? `동료 규칙 — 옆에 붙어 다니기(앞 4명), 상한 ${rules.maxCompanions ?? "무제한"}, 맵 이동 시 ${rules.clearOnTransfer ? "해제" : "유지"}.`
        : `동료 규칙 — 간격 ${rules.gap}칸, 상한 ${rules.maxCompanions ?? "무제한"}, 초과 시 ${rules.overflow === "reject" ? "거부" : "가장 오래된 동료 교체"}, 맵 이동 시 ${rules.clearOnTransfer ? "해제" : "유지"}${next.fromParty ? ", 파티 멤버 자동 동행" : ""}.`) + displayNote,
      data: {
        gap: rules.gap,
        maxCompanions: rules.maxCompanions ?? null,
        overflow: rules.overflow,
        formation: rules.formation,
        clearOnTransfer: rules.clearOnTransfer,
        fromParty: next.fromParty === true,
        display: next.display ?? "follow",
        sceneFormation: next.sceneFormation ?? "nearest",
        followMode: next.followMode ?? "breadcrumb",
      },
    };
  },
};

export const COMPANION_TOOLS: readonly ToolDefinition[] = [addCompanion, configureCompanionRules];
