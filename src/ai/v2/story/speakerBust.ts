// 말하는 사람의 공용 흉상 — v2 가 지은 대사는 화자의 흉상(걷기 칩의 검토된 짝 얼굴 → 그 표정 세트의 흉상)을 기본으로 띄운다.
// 왜(2026-11-12 오너, r1w-fun): «초상화나 이런 건 미리 만들어둔 거 써도 좋았겠다». 공용 흉상 2,400여 장(76세트 × 16표정)이 있는데
// 사슬·경로 빌더가 지은 사람은 얼굴 명령이 없어 이름표만 떴고, add_people(place_npc)은 48px 얼굴 낱장만 붙였다.
// 그림은 칩에서 결정적으로 나온다(모델에게 묻지 않는다): 칩 → 짝 얼굴(reviewedCharsetFaces) → 표정 세트 → `…-bust-base`.
// 표정은 대사 줄의 emotion 이 고른다(런타임 dialogueFaceForEmotion) — 함수가 기분을 아는 줄(싸우기 직전)에만 적는다.
import { decodeCharsetFrameIndex } from "@/assets/easyrpgRtp";
import { reviewedFaceIdForCharset } from "@/assets/reviewedCharsetFaces";
import { appearanceBustForFace, appearancePrimaryPortrait, findAppearanceForCharset, getCharacterAppearance } from "@/project/characterAppearances";
import { sharedCharsetRow } from "@/project/sharedCharacterFaceResolver";
import { findSharedPortrait, sharedExpressionSetIdOf, sharedPortraitId } from "@/assets/sharedPortraitAssets";
import { startStateOf } from "@/project/session";
import type { Command, EventPage, GameEvent, Project } from "@/project/types";

type Obj = Record<string, unknown>;
type FaceCmd = Extract<Command, { kind: "changeFace" }>;

/** 얼굴(48px 낱장·흉상·전신) → 같은 인물의 흉상 기본 그림. 프로젝트 외형(스토어·char-gen-v2) 먼저 확인하고, 없으면 공용 표정 세트. */
export function bustOfFace(faceResourceId: string | undefined, project?: Pick<Project, "database">): string | undefined {
  const fromAppearance = appearanceBustForFace(project, faceResourceId);
  if (fromAppearance) return fromAppearance;
  const setId = sharedExpressionSetIdOf(faceResourceId);
  const id = setId ? sharedPortraitId(setId, "bust", "base") : undefined;
  return id && findSharedPortrait(id) ? id : undefined;
}

/** 걷기 칩 → 그 인물의 흉상(또는 프로젝트 외형 대표 초상). 짝 얼굴이 없거나 흉상이 안 그려진 칩은 undefined. */
export function bustOfChip(textureKeyOrId: string | undefined, characterIndex = 0, project?: Pick<Project, "database">): string | undefined {
  if (!textureKeyOrId) return undefined;
  const fromAppearance = appearancePrimaryPortrait(findAppearanceForCharset(project, textureKeyOrId, characterIndex), "bust")?.resourceId;
  if (fromAppearance) return fromAppearance;
  return bustOfFace(reviewedFaceIdForCharset(textureKeyOrId, characterIndex), project);
}

/**
 * 걷기 칩 → 그 사람의 모습(성별·나이·머리) — 시트가 달라도 이것이 같으면 같은 사람으로 읽힌다(actor4 «파란 머리 청년» 과 people1 «푸른 머리 청년»).
 * 그림 설명에 셋 가운데 하나라도 없으면 undefined(견줄 수 없다).
 */
export function lookOfChip(textureKeyOrId: string | undefined, characterIndex = 0): string | undefined {
  const a = textureKeyOrId ? sharedCharsetRow(textureKeyOrId, characterIndex)?.attributes as { gender?: string; age?: string; hair?: string } | undefined : undefined;
  return a?.gender && a.age && a.hair ? `${a.gender}|${a.age}|${a.hair}` : undefined;
}

function bustOfGraphic(graphic: unknown, project?: Pick<Project, "database">): string | undefined {
  const g = (graphic ?? {}) as { appearanceId?: unknown; sprite?: { id?: unknown }; pattern?: unknown; transparent?: unknown };
  if (g.transparent === true) return undefined;
  if (typeof g.appearanceId === "string" && project) {
    const byAppearance = appearancePrimaryPortrait(getCharacterAppearance(project, g.appearanceId), "bust")?.resourceId;
    if (byAppearance) return byAppearance;
  }
  if (typeof g.sprite?.id !== "string") return undefined;
  return bustOfChip(g.sprite.id, decodeCharsetFrameIndex(typeof g.pattern === "number" ? g.pattern : 0).characterIndex, project);
}

/** 주인공(시작 파티 맨 앞)의 이름과 흉상. */
function heroBust(project: Project): { readonly name: string; readonly bust: string } | undefined {
  const lead = startStateOf(project).partyActorIds[0];
  const actor = lead ? project.database.actors.find((a) => a.id === lead) : undefined;
  const bust = actor
    ? (actor.appearanceId ? appearancePrimaryPortrait(getCharacterAppearance(project, actor.appearanceId), "bust")?.resourceId : undefined)
      ?? bustOfChip(actor.characterResourceId, actor.characterIndex ?? 0, project)
    : undefined;
  return actor && bust ? { name: actor.name.trim(), bust } : undefined;
}

/** 프로젝트에 생성·업로드된 전용 외형(characterAppearances)의 이름 → 커스텀 흉상 resourceId. 기본 번들 흉상보다 항상 우선한다. */
function customAppearanceBusts(project: Project): Map<string, string> {
  const out = new Map<string, string>();
  const uploaded = project.assets?.uploaded ?? {};
  const isCustom = (id: string | undefined): id is string => typeof id === "string" && !!id && !!uploaded[id];
  const appearances = project.database.characterAppearances ?? [];
  for (const app of appearances) {
    const bust = appearancePrimaryPortrait(app, "bust")?.resourceId;
    if (!isCustom(bust)) continue;
    const name = app.name.trim();
    if (name && !out.has(name)) out.set(name, bust);
  }
  for (const actor of project.database.actors ?? []) {
    const app = actor.appearanceId ? getCharacterAppearance(project, actor.appearanceId) : undefined;
    const bust = appearancePrimaryPortrait(app, "bust")?.resourceId ?? (isCustom(actor.faceResourceId) ? actor.faceResourceId : undefined);
    const name = actor.name.trim();
    if (name && isCustom(bust)) out.set(name, bust);
  }
  return out;
}

/** 이름 → 흉상 — 전용 생성 외형(characterAppearances)을 최우선으로, 없으면 맵에 선 사람(이벤트 이름 = 그 사람)과 주인공. */
function castBusts(project: Project): Map<string, string> {
  const cast = customAppearanceBusts(project);
  for (const map of Object.values(project.maps)) for (const ev of map.events ?? []) {
    const name = (ev.name ?? "").trim();
    if (!name || cast.has(name)) continue;
    const bust = (ev.pages ?? []).map((page) => bustOfGraphic(page.graphic, project)).find(Boolean);
    if (bust) cast.set(name, bust);
  }
  const hero = heroBust(project);
  if (hero && !cast.has(hero.name)) cast.set(hero.name, hero.bust);
  return cast;
}

const isStockBustResource = (id: string | undefined): boolean =>
  typeof id === "string" && /^(?:shared-|easyrpg-|generated-faceset-)/u.test(id);

function customBustForSpeaker(custom: ReadonlyMap<string, string>, speaker: string | undefined): string | undefined {
  const name = (speaker ?? "").trim();
  if (!name) return undefined;
  const exact = custom.get(name);
  if (exact) return exact;
  for (const [k, v] of custom) {
    if (k.length >= 2 && (name.includes(k) || k.includes(name))) return v;
  }
  return undefined;
}

const isCmd = (v: unknown): v is Command => !!v && typeof v === "object" && typeof (v as Obj).kind === "string";
const isCmdList = (v: unknown): v is Command[] => Array.isArray(v) && v.length > 0 && v.every(isCmd);

/** 명령 목록 안 어디든(갈래 포함) 그 종류의 명령이 있나. */
function hasKind(list: readonly Command[], kind: string): boolean {
  return list.some((c) => c.kind === kind || Object.values(c as Obj).some((v) => (isCmdList(v) && hasKind(v, kind))
    || (Array.isArray(v) && v.some((o) => o && typeof o === "object" && Object.values(o as Obj).some((b) => isCmdList(b) && hasKind(b, kind))))));
}

/** 이미 있는 얼굴 명령의 낱장 얼굴을 같은 인물의 흉상으로, 또 기본 번들 흉상(shared- · easyrpg-)이 붙어 있는데 그 화자의 전용 생성 흉상이 있으면 전용 흉상으로 교체한다. */
function upgradeFaces(list: readonly Command[], count: { n: number }, project: Pick<Project, "database">, custom: ReadonlyMap<string, string>): Command[] {
  return list.map((c, idx) => {
    if (c.kind === "changeFace") {
      if (!c.presentation && !c.appearanceId && c.resourceId) {
        if (isStockBustResource(c.resourceId) && custom.size > 0) {
          const nextText = list.slice(idx + 1).find((cmd) => cmd.kind === "text") as { speaker?: string } | undefined;
          const customBust = customBustForSpeaker(custom, nextText?.speaker);
          if (customBust && customBust !== c.resourceId) {
            count.n += 1;
            return { ...c, resourceId: customBust };
          }
        }
        const bust = bustOfFace(c.resourceId, project);
        if (bust && bust !== c.resourceId) {
          count.n += 1;
          return { ...c, resourceId: bust };
        }
      }
      return c;
    }
    return nested(c, (branch) => upgradeFaces(branch, count, project, custom));
  });
}

/** 명령 하나의 갈래(선택지 branch · 조건 then/else …)마다 f 를 돌린 사본. 갈래가 없으면 그대로. */
function nested(command: Command, f: (branch: Command[]) => Command[]): Command {
  let next: Obj | undefined;
  for (const [key, value] of Object.entries(command as Obj)) {
    if (isCmdList(value)) (next ??= { ...(command as Obj) })[key] = f(value);
    else if (Array.isArray(value) && value.some((o) => o && typeof o === "object" && Object.values(o as Obj).some(isCmdList))) {
      (next ??= { ...(command as Obj) })[key] = value.map((o) => (o && typeof o === "object"
        ? Object.fromEntries(Object.entries(o as Obj).map(([k, b]) => [k, isCmdList(b) ? f(b) : b])) : o));
    }
  }
  return (next ?? command) as Command;
}

/**
 * 얼굴 명령이 없는 목록에 화자마다 흉상을 건다 — 그 사람이 말하는 줄 바로 앞에만, 내레이션·모르는 화자 줄 앞에서는 지운다(바뀔 때만 넣는다).
 * 갈래는 갈래마다 따로 따지고, 갈래 뒤 첫 줄은 다시 정한다(eventCompile.placeSpeakerFace 와 같은 규칙 — 화자가 여럿이고 갈래가 깊어도 된다).
 */
function placeBusts(list: readonly Command[], bustFor: (speaker: string | undefined) => string, start: string | undefined, angryBefore: boolean, count: { n: number }): Command[] {
  const out: Command[] = [];
  let current = start;
  const fightAt = angryBefore ? list.findIndex((c) => c.kind === "battleProcessing") : -1;
  list.forEach((command, i) => {
    if (command.kind === "text") {
      const want = bustFor(command.speaker);
      if (want !== current) { out.push({ kind: "changeFace", resourceId: want, position: "left", flipHorizontally: false } satisfies FaceCmd); current = want; if (want) count.n += 1; }
      // 싸우기 직전의 그 사람 말은 화난 얼굴 — 함수가 기분을 아는 유일한 줄이다.
      out.push(want && i < fightAt && !command.emotion ? { ...command, emotion: "angry" } : command);
      return;
    }
    // 갈래 뒤에는 걸린 얼굴을 모른다 — 모르는 채로 넘긴다(다음 갈래의 첫 줄이 얼굴을 다시 정한다. "" 로 넘기면 둘째 갈래부터 서술 줄 앞의 얼굴 지우기가 빠진다).
    const inner = nested(command, (branch) => placeBusts(branch, bustFor, current, false, count));
    if (inner !== command) current = undefined;
    out.push(inner);
  });
  return out;
}

function normalizeSpeakerIdentity(raw: string | undefined, leadName: string): string {
  const sp = (raw ?? "").trim();
  if (!sp) return "";
  if (leadName && /^(?:@player|@hero|@lead|@주인공|주인공)$/iu.test(sp)) return leadName;
  return sp;
}

/**
 * 이미 changeFace 가 있는 명령 목록에서도, 화자가 다른 인물로 바뀌었는데 중간에 changeFace 해제가 빠져
 * 이전 화자 흉상이 남는 문제(JRPG R6 04 도깨비·06 브로커 P1)를 교정한다.
 */
function clearStaleSpeakerFaces(
  list: readonly Command[],
  cast: ReadonlyMap<string, string>,
  count: { n: number },
  leadName: string,
  inheritedFace = false,
  inheritedSpeaker = "",
): Command[] {
  const out: Command[] = [];
  let hasFace = inheritedFace;
  let faceSpeaker = inheritedSpeaker;
  let faceJustSet = false;
  for (const command of list) {
    if (command.kind === "changeFace") {
      hasFace = Boolean(command.resourceId || command.appearanceId);
      faceSpeaker = "";
      faceJustSet = true;
      out.push(command);
      continue;
    }
    if (command.kind === "text") {
      const sp = normalizeSpeakerIdentity(command.speaker, leadName);
      if (faceJustSet) {
        faceSpeaker = sp;
        faceJustSet = false;
      } else if (hasFace && sp && faceSpeaker && sp !== faceSpeaker) {
        const nextBust = cast.get(sp) ?? "";
        out.push({ kind: "changeFace", resourceId: nextBust, position: "left", flipHorizontally: false } satisfies FaceCmd);
        hasFace = Boolean(nextBust);
        faceSpeaker = sp;
        count.n += 1;
      }
      out.push(command);
      continue;
    }
    const inner = nested(command, (branch) => clearStaleSpeakerFaces(branch, cast, count, leadName, hasFace, faceSpeaker));
    if (inner !== command) {
      // 분기 내부에서 changeFace 가 바뀌었을 수 있으므로 합류 지점의 정적 화자 추적은 비워 런타임 화자 가드에 맡긴다.
      faceSpeaker = "";
      faceJustSet = false;
    }
    out.push(inner);
  }
  return out;
}

/** 이 페이지의 명령을 흉상 규칙으로 맞춘 사본(바뀐 것이 없으면 undefined). */
function settlePage(page: EventPage, cast: ReadonlyMap<string, string>, custom: ReadonlyMap<string, string>, count: { n: number }, project: Pick<Project, "database">, leadName: string): EventPage | undefined {
  const commands = (page.commands ?? []) as Command[];
  if (!commands.length) return undefined;
  const before = count.n;
  const next = hasKind(commands, "changeFace")
    ? clearStaleSpeakerFaces(upgradeFaces(commands, count, project, custom), cast, count, leadName)
    : placeBusts(commands, (speaker) => cast.get(normalizeSpeakerIdentity(speaker, leadName)) ?? "", "", true, count);
  return count.n === before ? undefined : { ...page, commands: next };
}

/**
 * 프로젝트(또는 그 이벤트들)의 대사에 화자 흉상을 건다. 되풀이 안전 — 이미 흉상이 걸린 페이지는 그대로다.
 *  - 얼굴 명령이 이미 있는 페이지: 낱장 얼굴을 같은 인물의 흉상으로, 기본 번들 흉상은 해당 화자의 전용 생성 흉상으로 바꾼다.
 *  - 얼굴 명령이 없는 페이지: 화자 이름이 맵에 선 사람·주인공이면 그 줄 앞에 흉상을 건다.
 * 바꾼 것 한 줄(없으면 빈 목록).
 */
export function settleSpeakerBustsIn(project: Project, only?: readonly { readonly mapId: string; readonly eventId: string }[]): string[] {
  const custom = customAppearanceBusts(project);
  const cast = castBusts(project);
  const leadId = startStateOf(project).partyActorIds[0];
  const leadName = (leadId ? project.database.actors.find((a) => a.id === leadId)?.name : "")?.trim() ?? "";
  const wanted = only ? new Set(only.map((r) => `${r.mapId}\u0000${r.eventId}`)) : undefined;
  const count = { n: 0 };
  let events = 0;
  for (const map of Object.values(project.maps)) {
    let touched = false;
    const next = (map.events ?? []).map((ev): GameEvent => {
      if (wanted && !wanted.has(`${map.id}\u0000${ev.id}`)) return ev;
      let changed = false;
      const pages = (ev.pages ?? []).map((page) => { const settled = settlePage(page, cast, custom, count, project, leadName); if (settled) changed = true; return settled ?? page; });
      if (!changed) return ev;
      touched = true; events += 1;
      return { ...ev, pages };
    });
    if (touched) map.events = next;
  }
  return events ? [`대사 ${count.n}곳에 화자 흉상(이벤트 ${events}개)`] : [];
}
