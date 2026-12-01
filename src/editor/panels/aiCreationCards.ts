// editor/panels/aiCreationCards.ts
// 조수가 무언가를 만들 때마다 작업 줄에 카드가 하나씩 튀어나온다 — 「조수가 하는 게 구체적으로 보여야 만드는 게 재밌다」
// (2026-11-04 오너). 아이템·장비는 아이콘이 반짝이며, 캐릭터는 얼굴이 떠오르고 걷기 칩이 제자리걸음, 몬스터·스킬·상태는
// 그림/아이콘과 핵심 숫자 한 줄, 대사 이벤트는 말풍선에 첫 줄이 타자처럼, 음악은 그 자리에서 듣는 재생 단추.
//
// 재료는 실제로 스토어에 들어온 프로젝트다(실행 중 체크포인트가 반영될 때마다 `observe`). 「바뀐 것」 카드와 같은
// 목록(`listChangeItems`)으로 새로 생긴 항목만 골라 카드를 만들고, 그림도 도구가 방금 쓴 그 리소스를 그대로 쓴다.
// 카드를 누르면 그 기록의 편집기(자료집 탭·이벤트 편집기)가 그 항목에서 열리고, 「되돌리기」는 「바뀐 것」 카드와
// 같은 `undoChangeItem` 이다(되돌리기 장치는 하나).
import { CHARSET_FRAME_HEIGHT, CHARSET_FRAME_WIDTH, CHARSET_SHEET_COLUMNS, CHARSET_SHEET_ROWS, charsetFrameSource, decodeCharsetFrameIndex } from "@/assets/easyrpgRtp";
import { resolveAssetResourceUrl } from "@/assets/generatedAssetResourceResolver";
import { findBgmTrack } from "@/assets/bgmCatalog";
import type { DatabaseCollection } from "@/editor/databaseActions";
import { recordListThumbnail } from "@/editor/panels/databaseRecordThumbnails";
import { loadKeyedCharsetImage } from "@/ai/toolImageCanvas";
import type { ActorRecord, Command, EnemyRecord, EquipmentRecord, EquipmentStatBonuses, EventPageGraphic, GameEvent, ItemRecord, Project, SkillRecord, StateRecord } from "@/project/types";
import { el } from "@/util/dom";
import { isPlaceholderIcon, type IconCollection } from "@/editor/tools/itemIconTools";
import { getCharacterAppearance, resolveActorAppearance, resolveEventAppearanceGraphic } from "@/project/characterAppearances";
import { audioPlayback } from "./audioResourcePresentation";
import {
  CHANGE_KIND_LABEL, listChangeItems, musicResourceOf, recordCollectionOf, undoChangeItem,
  type ChangeItem, type ChangeUndoDeps,
} from "./aiChangeSummaryCard";

/** 카드 한 장의 내용(순수) — 그림은 DOM 단계에서 붙인다. */
export interface CreationCardModel {
  readonly item: ChangeItem;
  readonly title: string;
  /** 종류 꼬리표 — 「아이템 · 무기」. */
  readonly kindLine: string;
  /** 핵심 숫자 한 줄 — 「공격 +12 · 120G」. 없으면 빈 문자열. */
  readonly stats: string;
  readonly speech?: { readonly speaker?: string; readonly text: string };
  readonly musicId?: string;
  /** 이름에 맞는 그림이 없어 종류 기본 그림을 대신 쓴 아이콘(project.meta.oprnPlaceholderIcons) — 「대신 쓴 그림」 표시. */
  readonly placeholderArt?: boolean;
}

const ITEM_TYPE_LABEL: Readonly<Record<string, string>> = {
  normalGoods: "일반 물품", weapon: "무기", shield: "방패", body: "갑옷", head: "머리", accessory: "장신구",
  medicine: "약", book: "책", seed: "능력치 성장", special: "특수", switch: "장치 작동",
};
const STAT_LABEL: Readonly<Record<string, string>> = { attack: "공격", defense: "방어", mind: "마력", agility: "민첩" };

const signed = (n: number): string => `${n > 0 ? "+" : ""}${n}`;
function bonusLine(bonuses: EquipmentStatBonuses | undefined): string[] {
  return Object.entries(bonuses ?? {}).filter((entry): entry is [string, number] => typeof entry[1] === "number" && entry[1] !== 0)
    .map(([key, n]) => `${STAT_LABEL[key] ?? key} ${signed(n)}`);
}
function recovery(label: string, cost: { flat?: number; percentMax?: number } | undefined): string[] {
  if (!cost) return [];
  const parts = [cost.flat ? `${cost.flat}` : "", cost.percentMax ? `${cost.percentMax}%` : ""].filter(Boolean);
  return parts.length ? [`${label} +${parts.join("+")}`] : [];
}

function recordOf<T>(project: Project, collection: DatabaseCollection, id: string): T | undefined {
  const list = (project.database as unknown as Record<string, readonly { id: unknown }[] | undefined>)[collection];
  return list?.find((record) => String(record.id) === id) as T | undefined;
}

/** 이벤트의 첫 대사(말풍선 재료) — 첫 페이지부터 처음 만나는 text 명령. */
export function firstSpokenLine(event: GameEvent): { readonly speaker?: string; readonly text: string } | undefined {
  const visit = (commands: readonly Command[] | undefined): { speaker?: string; text: string } | undefined => {
    for (const command of commands ?? []) {
      if (command.kind === "text" && command.body.trim()) {
        const text = command.body.replace(/\\[A-Za-z]+\[[^\]]*\]/gu, "").split(/\r?\n/u).map((line) => line.trim()).find(Boolean);
        if (text) return { ...(command.speaker?.trim() ? { speaker: command.speaker.trim() } : {}), text };
      }
      const nested = command as { branch?: readonly Command[]; then?: readonly Command[]; options?: readonly { branch?: readonly Command[] }[] };
      const inner = visit(nested.then) ?? visit(nested.branch) ?? nested.options?.map((option) => visit(option.branch)).find(Boolean);
      if (inner) return inner;
    }
    return undefined;
  };
  for (const page of event.pages ?? []) {
    const found = visit(page.commands);
    if (found) return found;
  }
  return visit((event as { commands?: readonly Command[] }).commands);
}

/** 이벤트가 틀어 주는 첫 곡(보스전 음악처럼 이벤트 안 playAudio 로 고른 것). */
export function firstPlayedMusic(event: GameEvent): string | undefined {
  const visit = (commands: readonly Command[] | undefined): string | undefined => {
    for (const command of commands ?? []) {
      if (command.kind === "playAudio" && command.resourceId && (command.channel ?? (command.loop ? "bgm" : "se")) === "bgm") return command.resourceId;
      const nested = command as { branch?: readonly Command[]; then?: readonly Command[]; else?: readonly Command[]; options?: readonly { branch?: readonly Command[] }[] };
      const inner = visit(nested.then) ?? visit(nested.else) ?? visit(nested.branch) ?? nested.options?.map((option) => visit(option.branch)).find(Boolean);
      if (inner) return inner;
    }
    return undefined;
  };
  for (const page of event.pages ?? []) {
    const found = visit(page.commands);
    if (found) return found;
  }
  return visit((event as { commands?: readonly Command[] }).commands);
}

/** 이벤트가 이동시키는 첫 대상 맵 ID(출입구 카드 이름용). */
function firstTransferMapId(event: GameEvent): string | undefined {
  const visit = (commands: readonly Command[] | undefined): string | undefined => {
    for (const command of commands ?? []) {
      if (command.kind === "transfer" && command.mapId) return command.mapId;
      const nested = command as { branch?: readonly Command[]; then?: readonly Command[]; else?: readonly Command[]; options?: readonly { branch?: readonly Command[] }[] };
      const inner = visit(nested.then) ?? visit(nested.else) ?? visit(nested.branch) ?? nested.options?.map((option) => visit(option.branch)).find(Boolean);
      if (inner) return inner;
    }
    return undefined;
  };
  for (const page of event.pages ?? []) {
    const found = visit(page.commands);
    if (found) return found;
  }
  return visit((event as { commands?: readonly Command[] }).commands);
}

const INTERNAL_EVENT_ID_RE = /^ev_(?:gate|transfer|door|portal)_[\w-]+$/iu;

function friendlyEventTitle(project: Project, event: GameEvent, fallbackId: string): string {
  const raw = event.name?.trim() || "";
  if (raw && !INTERNAL_EVENT_ID_RE.test(raw)) return raw;
  const targetMapId = firstTransferMapId(event);
  if (targetMapId) {
    const targetName = project.maps[targetMapId]?.name?.trim();
    return targetName ? `${targetName} 출입구` : "출입구";
  }
  if (INTERNAL_EVENT_ID_RE.test(raw || fallbackId)) return "출입구";
  return raw || fallbackId;
}

function eventOf(project: Project, item: ChangeItem): GameEvent | undefined {
  return item.mapId ? project.maps[item.mapId]?.events.find((event) => event.id === item.id) : undefined;
}

/** 카드 내용(순수). 만들 게 없는 항목(맵 칸·지운 것)은 null. */
const PLACEHOLDER_COLLECTION: Partial<Record<ChangeItem["kind"], IconCollection>> = { item: "items", equipment: "equipment", skill: "skills", state: "states" };

/** 이 카드의 그림이 지금 「대신 쓴 그림」인가. 그려서 바꾸면(실행 끝 자동 그리기) 다음 체크포인트에서 false 가 된다. */
export function cardShowsPlaceholder(project: Project, item: ChangeItem): boolean {
  const collection = PLACEHOLDER_COLLECTION[item.kind];
  return collection ? isPlaceholderIcon(project, collection, item.id) : false;
}

export function creationCardModel(project: Project, item: ChangeItem): CreationCardModel | null {
  const model = baseCreationCardModel(project, item);
  return model && cardShowsPlaceholder(project, item) ? { ...model, placeholderArt: true } : model;
}

function baseCreationCardModel(project: Project, item: ChangeItem): CreationCardModel | null {
  if (item.change === "removed" || item.kind === "map") return null;
  const verb = item.change === "added" ? "" : " · 고침";
  switch (item.kind) {
    case "item": {
      const record = recordOf<ItemRecord>(project, "items", item.id);
      if (!record) return null;
      const stats = [...bonusLine(record.equipmentProfile?.statBonuses), ...recovery("HP", record.hpRecovery), ...recovery("MP", record.mpRecovery), record.price ? `${record.price}G` : ""].filter(Boolean);
      return { item, title: record.name, kindLine: `아이템 · ${ITEM_TYPE_LABEL[record.type] ?? record.type}${verb}`, stats: stats.slice(0, 3).join(" · ") };
    }
    case "equipment": {
      const record = recordOf<EquipmentRecord>(project, "equipment", item.id);
      if (!record) return null;
      const stats = [...bonusLine(record.statBonuses), record.price ? `${record.price}G` : ""].filter(Boolean);
      const slotLabel = project.database.equipmentSlots?.find((slot) => slot.id === record.slot)?.label ?? ITEM_TYPE_LABEL[record.slot] ?? record.slot;
      return { item, title: record.name, kindLine: `장비 · ${slotLabel}${verb}`, stats: stats.slice(0, 3).join(" · ") };
    }
    case "actor": {
      const record = recordOf<ActorRecord>(project, "actors", item.id);
      if (!record) return null;
      const className = project.database.classes.find((entry) => entry.id === record.classId)?.name;
      return { item, title: record.name, kindLine: `캐릭터${className ? ` · ${className}` : ""}${verb}`, stats: record.initialLevel ? `Lv ${record.initialLevel}` : "" };
    }
    case "enemy": {
      const record = recordOf<EnemyRecord>(project, "enemies", item.id);
      if (!record) return null;
      const s = record.stats;
      const stats = s ? [`HP ${s.maxHp}`, `공격 ${s.attack}`, `방어 ${s.defense}`] : [];
      if (record.rewards?.exp) stats.push(`경험치 ${record.rewards.exp}`);
      return { item, title: record.name, kindLine: `몬스터${verb}`, stats: stats.join(" · ") };
    }
    case "skill": {
      const record = recordOf<SkillRecord>(project, "skills", item.id);
      if (!record) return null;
      const stats = [record.power ? `위력 ${record.power}` : "", record.mpCost?.flat ? `MP ${record.mpCost.flat}` : ""].filter(Boolean);
      return { item, title: record.name, kindLine: `스킬${verb}`, stats: stats.join(" · ") };
    }
    case "state": {
      const record = recordOf<StateRecord>(project, "states", item.id);
      if (!record) return null;
      return { item, title: record.name, kindLine: `상태${verb}`, stats: record.restriction ? `제약 ${record.restriction}` : "" };
    }
    case "event": {
      const event = eventOf(project, item);
      if (!event) return null;
      const mapName = project.maps[item.mapId!]?.name?.trim() || item.mapId!;
      const speech = firstSpokenLine(event);
      const musicId = firstPlayedMusic(event);
      const track = musicId ? findBgmTrack(musicId) : undefined;
      return { item, title: friendlyEventTitle(project, event, item.id), kindLine: `${speech ? "대사" : "이벤트"} · ${mapName} (${event.x}, ${event.y})${verb}`,
        stats: musicId ? `♪ ${track?.title ?? musicId}` : "", ...(speech ? { speech } : {}), ...(musicId ? { musicId } : {}) };
    }
    case "music": {
      const musicId = musicResourceOf(project, item);
      if (!musicId) return null;
      const track = findBgmTrack(musicId);
      return { item, title: track?.title ?? musicId, kindLine: `${CHANGE_KIND_LABEL.music} · ${item.label}`, stats: track?.category ?? "", musicId };
    }
  }
  return null;
}

/** 이 이벤트·배우의 외형이 공방에서 걷기 칩을 그리는 중인가 — 작업 줄 상태로 본다. */
export function eventAppearanceId(project: Project, item: ChangeItem): string | undefined {
  if (item.kind === "event") {
    const event = eventOf(project, item);
    if (!event) return undefined;
    return eventCharsetGraphic(event)?.appearanceId ?? event.pages?.find((page) => page.graphic?.appearanceId)?.graphic.appearanceId;
  }
  if (item.kind === "actor") return recordOf<ActorRecord>(project, "actors", item.id)?.appearanceId;
  return undefined;
}

export function eventCharsetGraphic(event: GameEvent): EventPageGraphic | undefined {
  const pages = event.pages ?? [];
  return pages.find((page) => !page.graphic?.transparent && (page.graphic?.sprite?.id || page.graphic?.appearanceId))?.graphic
    ?? pages.find((page) => page.graphic?.sprite?.id || page.graphic?.appearanceId)?.graphic;
}

/** 이벤트의 실제 걷기 칩(외형 appearanceId 포함)과 칸 번호. */
export function resolvedEventCharset(project: Project, event: GameEvent): { readonly resourceId: string; readonly characterIndex: number } | null {
  const raw = eventCharsetGraphic(event);
  if (!raw) return null;
  const graphic = resolveEventAppearanceGraphic(project, raw);
  if (!graphic.sprite?.id) return null;
  return { resourceId: graphic.sprite.id, characterIndex: charsetIndexOf(graphic) };
}

/** 걷기 칩 아래 방향 3칸을 제자리걸음으로(CSS steps). 칩이 없으면 null. */
export function walkingCharset(project: Project, resourceId: string | undefined, characterIndex: number, size = 48, className = "ai-work-creation-walk"): HTMLElement | null {
  const url = resolveAssetResourceUrl(resourceId, { project });
  if (!url) return null;
  const scale = size / CHARSET_FRAME_HEIGHT;
  const first = charsetFrameSource({ characterIndex, direction: "down", pattern: 0 });
  const node = el("span", { class: className, attrs: { role: "img", "aria-label": "걷기 칩" }, dataset: { testid: "ai-creation-walk" } });
  node.style.width = `${Math.round(CHARSET_FRAME_WIDTH * scale)}px`;
  node.style.height = `${size}px`;
  node.style.backgroundImage = `url("${url}")`;
  node.style.backgroundSize = `${CHARSET_SHEET_COLUMNS * CHARSET_FRAME_WIDTH * scale}px ${CHARSET_SHEET_ROWS * CHARSET_FRAME_HEIGHT * scale}px`;
  node.style.setProperty("--walk-x", `${-first.x * scale}px`);
  node.style.setProperty("--walk-y", `${-first.y * scale}px`);
  node.style.setProperty("--walk-span", `${-3 * CHARSET_FRAME_WIDTH * scale}px`);
  // RTP 걷기 칩은 왼쪽 위 픽셀 색이 투명색인 시트다(청록 배경) — 테두리 추정 키아웃은 그걸 못 잡아
  // 맵 위·카드 위에 청록 상자가 남았다(2026-11-05 캐프처). 편집기·도구 그림과 같은 칩 키아웃(loadKeyedCharsetImage)을 쓴다.
  void loadKeyedCharsetImage(url).then((image) => {
    if (image.src && image.src !== url) node.style.backgroundImage = `url("${image.src}")`;
  }).catch(() => undefined);
  return node;
}

function charsetIndexOf(graphic: EventPageGraphic | undefined, fallback?: number): number {
  if (fallback !== undefined) return fallback;
  try { return decodeCharsetFrameIndex(graphic?.pattern ?? 0).characterIndex; } catch { return 0; }
}

function cardArt(project: Project, model: CreationCardModel, chipStatus: AppearanceChipStatus | null = null): HTMLElement | null {
  const { item } = model;
  const collection = recordCollectionOf(item.kind);
  if (item.kind === "actor") {
    const raw = recordOf<ActorRecord>(project, "actors", item.id);
    if (!raw) return null;
    const record = resolveActorAppearance(project, raw);
    const face = record.faceResourceId ? recordListThumbnail("actors", record, project, 48) : null;
    // 걷기 칩 생성 중·실패(임시 번들 칩)이고 새 얼굴이 이미 있으면 어긋난 임시 걷기 칩을 얼굴 옆에 나란히 세우지 않는다.
    const walk = chipStatus && face ? null : walkingCharset(project, record.characterResourceId, record.characterIndex ?? 0);
    const parts = [face, walk].filter((node): node is HTMLElement => Boolean(node));
    return parts.length ? el("span", { class: "ai-work-creation-pair", children: parts }) : null;
  }
  if (item.kind === "event") {
    const event = eventOf(project, item);
    const raw = event ? eventCharsetGraphic(event) : undefined;
    const graphic = raw ? resolveEventAppearanceGraphic(project, raw) : undefined;
    const faceId = getCharacterAppearance(project, raw?.appearanceId)?.face?.resourceId;
    const faceUrl = faceId ? resolveAssetResourceUrl(faceId, { project }) : undefined;
    const face = faceUrl ? el("img", { class: "ai-work-creation-face", attrs: { src: faceUrl, alt: "", width: "48", height: "48" }, dataset: { testid: "ai-creation-face" } }) : null;
    // 걷기 칩 생성 중·실패(임시 칩)이고 새 얼굴이 이미 있으면 어긋난 임시 걷기 칩을 나란히 세우지 않고 새 얼굴 + 상태 배지만 보인다.
    const walk = chipStatus && face ? null : graphic ? walkingCharset(project, graphic.sprite?.id, charsetIndexOf(graphic)) : null;
    const parts = [face, walk].filter((node): node is HTMLElement => Boolean(node));
    return parts.length > 1 ? el("span", { class: "ai-work-creation-pair", children: parts }) : parts[0] ?? null;
  }
  if (item.kind === "music") return null;
  if (!collection) return null;
  const record = recordOf<never>(project, collection, item.id);
  return record ? withoutPlaceholder(recordListThumbnail(collection, record, project, 48)) : null;
}

function cardArtKey(project: Project, item: ChangeItem, status: AppearanceChipStatus | null): string {
  const appearanceId = eventAppearanceId(project, item);
  const app = getCharacterAppearance(project, appearanceId);
  if (item.kind === "actor") {
    const actor = recordOf<ActorRecord>(project, "actors", item.id);
    return JSON.stringify([actor?.appearanceId, actor?.characterResourceId, actor?.characterIndex, actor?.faceResourceId, app?.charset, app?.face, status?.state]);
  }
  if (item.kind === "event") {
    const ev = eventOf(project, item);
    const resolved = ev ? resolvedEventCharset(project, ev) : null;
    return JSON.stringify([appearanceId, resolved, app?.charset, app?.face, status?.state]);
  }
  return "";
}

/** 그림이 없는 기록(아이콘 없이 만든 아이템)은 깨진 그림 표시 대신 이름 첫 글자 — 게임 상자 창과 같다. */
export function withoutPlaceholder(thumb: HTMLElement | null): HTMLElement | null {
  return thumb && !thumb.classList.contains("empty") && !thumb.classList.contains("db-image-placeholder") ? thumb : null;
}

function playButton(project: Project, musicId: string): HTMLElement {
  const playback = audioPlayback(musicId, project);
  const button = el("button", { class: "ai-work-creation-play", attrs: { type: "button", "aria-label": "들어 보기", "aria-pressed": "false" }, dataset: { testid: "ai-creation-play" }, text: "▶" }) as HTMLButtonElement;
  if (!playback.url || !playback.playable) {
    button.disabled = true;
    button.title = playback.midi ? "MIDI 는 미리 듣기 못 해요" : "재생할 파일이 없어요";
    return button;
  }
  let audio: HTMLAudioElement | null = null;
  const stop = (): void => { audio?.pause(); audio = null; button.textContent = "▶"; button.setAttribute("aria-pressed", "false"); button.setAttribute("aria-label", "들어 보기"); };
  button.addEventListener("click", (event) => {
    event.stopPropagation();
    if (audio) { stop(); return; }
    audio = new Audio(playback.url!);
    audio.volume = 0.6;
    audio.addEventListener("ended", stop, { once: true });
    void audio.play().catch(stop);
    button.textContent = "■";
    button.setAttribute("aria-pressed", "true");
    button.setAttribute("aria-label", "멈추기");
  });
  return button;
}

const TYPE_MS = 28;
/** 말풍선 — 첫 줄을 한 글자씩. 움직임을 줄인 사용자는 한 번에. */
function speechBubble(speech: NonNullable<CreationCardModel["speech"]>, reduced: boolean): HTMLElement {
  const text = el("span", { class: "ai-work-creation-speech-text", dataset: { testid: "ai-creation-speech" } });
  const bubble = el("span", { class: "ai-work-creation-speech", children: [
    ...(speech.speaker ? [el("strong", { text: speech.speaker })] : []), text,
  ] });
  const chars = [...speech.text.slice(0, 80)];
  if (reduced) { text.textContent = chars.join(""); return bubble; }
  let shown = 0;
  const tick = (): void => {
    shown += 1;
    text.textContent = chars.slice(0, shown).join("");
    if (shown < chars.length && text.isConnected !== false) setTimeout(tick, TYPE_MS);
  };
  setTimeout(tick, 120);
  return bubble;
}

export interface AppearanceChipStatus {
  readonly state: "making" | "failed";
  readonly error?: string;
}

export interface CreationFeedDeps extends ChangeUndoDeps {
  readonly open: (item: ChangeItem) => void;
  /** 맵에 놓인 인물·이벤트를 맵 위에 잠깐 보인다(이름표). */
  readonly announcePlacement?: (project: Project, item: ChangeItem) => void;
  readonly reducedMotion?: () => boolean;
  /** 이 외형의 걷기 칩을 공방이 그리는 중인가(작업 줄). */
  readonly makingAppearance?: (appearanceId: string | undefined) => boolean;
  /** 이 외형의 공방 걷기 칩 작업 상태(진행 중·실패). 있으면 makingAppearance 보다 우선한다. */
  readonly appearanceChipState?: (appearanceId: string | undefined) => AppearanceChipStatus | null;
}

export interface CreationFeed {
  readonly root: HTMLElement;
  /** 스토어에 새 프로젝트가 들어올 때마다. 이번 실행 기준(base)에서 새로 생긴 것만 카드로. */
  observe(project: Project): void;
  /** 작업 줄·스토어가 바뀌면(턴이 끝난 뒤에도) 「걷기 칩 만드는 중」과 그림을 다시 본다. */
  refreshCharacters(project: Project): void;
  readonly count: number;
}

/** 카드가 너무 많으면 마지막 몇 장만 펼쳐 둔다(작업 줄이 카드로 뒤덮이지 않게). */
const VISIBLE_CARDS = 12;

const MAKING_TITLE = "맞는 걷기 칩이 없어 가장 비슷한 칩을 잠시 세웠습니다 — 공방이 이 인물의 칩을 그리면(보통 5~12분) 저절로 바뀝니다.";
const FAILED_TITLE = "걷기 칩 생성이 실패해 임시 칩이 그대로 남아 있습니다. 공방 작업 줄에서 다시 시도하거나 외형에서 칩을 바꿔 주세요.";

function applyMakingBadge(badge: HTMLElement, status: AppearanceChipStatus | null): void {
  if (!status) {
    badge.hidden = true;
    delete badge.dataset.state;
    return;
  }
  badge.hidden = false;
  badge.dataset.state = status.state;
  if (status.state === "failed") {
    badge.textContent = "걷기 칩 생성 실패 · 임시 칩";
    badge.title = status.error ? `${FAILED_TITLE} (${status.error})` : FAILED_TITLE;
  } else {
    badge.textContent = "걷기 칩 만드는 중";
    badge.title = MAKING_TITLE;
  }
}

function makingBadge(status: AppearanceChipStatus | null): HTMLElement {
  const badge = el("span", { class: "ai-work-creation-standin", text: "걷기 칩 만드는 중", attrs: { title: MAKING_TITLE }, dataset: { testid: "ai-creation-making" } });
  applyMakingBadge(badge, status);
  return badge;
}

function placeholderBadge(shown: boolean): HTMLElement {
  const badge = el("span", { class: "ai-work-creation-standin", text: "대신 쓴 그림", attrs: { title: "이름에 맞는 그림이 없어 종류 기본 그림을 잠시 대신 썼습니다 — 조수가 이름에 맞게 새로 그립니다." }, dataset: { testid: "ai-creation-standin" } });
  badge.hidden = !shown;
  return badge;
}

export function createCreationFeed(base: Project, deps: CreationFeedDeps): CreationFeed {
  const root = el("ol", { class: "ai-work-creation-feed", attrs: { "aria-label": "조수가 만든 것" }, dataset: { testid: "ai-creation-feed" } });
  root.hidden = true;
  const seen = new Map<string, { readonly card: HTMLElement; readonly item: ChangeItem }>();
  let last: Project = base;
  const reduced = (): boolean => deps.reducedMotion?.() ?? false;

  const chipStatus = (appearanceId: string | undefined): AppearanceChipStatus | null =>
    deps.appearanceChipState ? deps.appearanceChipState(appearanceId) : deps.makingAppearance?.(appearanceId) === true ? { state: "making" } : null;

  const glyphFallback = (model: CreationCardModel): HTMLElement =>
    el("span", { class: "ai-work-creation-glyph", text: model.musicId ? "♪" : [...model.title.trim()][0] ?? CHANGE_KIND_LABEL[model.item.kind].slice(0, 1) });

  const artKeys = new Map<HTMLElement, string>();

  const buildCard = (project: Project, model: CreationCardModel): HTMLElement => {
    const { item } = model;
    const status = chipStatus(eventAppearanceId(project, item));
    const art = cardArt(project, model, status);
    const undo = el("button", { class: "ai-work-creation-undo", text: "되돌리기", attrs: { type: "button", "aria-label": `${model.title} 되돌리기` }, dataset: { testid: "ai-creation-undo" } }) as HTMLButtonElement;
    const open = el("button", { class: "ai-work-creation-open", attrs: { type: "button", "aria-label": `${model.title} 열기` }, dataset: { testid: "ai-creation-open" }, children: [
      el("span", { class: "ai-work-creation-art", attrs: { "aria-hidden": "true" }, children: [art ?? glyphFallback(model)] }),
      el("span", { class: "ai-work-creation-text", children: [
        el("span", { class: "ai-work-creation-kind", text: model.kindLine }),
        placeholderBadge(model.placeholderArt === true),
        makingBadge(status),
        el("strong", { class: "ai-work-creation-title", text: model.title }),
        ...(model.stats ? [el("span", { class: "ai-work-creation-stats", dataset: { testid: "ai-creation-stats" }, text: model.stats })] : []),
      ] }),
    ] }) as HTMLButtonElement;
    const card = el("li", { class: `ai-work-creation is-${item.kind}${reduced() ? " is-still" : ""}`, dataset: { testid: "ai-creation-card", kind: item.kind, id: item.id }, children: [open] });
    if (item.kind === "event" || item.kind === "actor") artKeys.set(card, cardArtKey(project, item, status));
    card.append(el("span", { class: "ai-work-creation-actions", children: [...(model.musicId ? [playButton(project, model.musicId)] : []), undo] }));
    if (model.speech) card.append(speechBubble(model.speech, reduced()));
    open.addEventListener("click", () => deps.open(item));
    undo.addEventListener("click", async () => {
      const ok = await undoChangeItem(item, base, last, deps);
      if (!ok) return;
      card.classList.add("is-reverted");
      undo.disabled = true;
      undo.textContent = "되돌림";
    });
    return card;
  };

  // 인물 카드(이벤트·배우): 작업 줄 상태로 「걷기 칩 만드는 중 / 생성 실패」를 켜고 끄고(외형 해제·되돌리기 포함), 칩·얼굴이 바뀌었으면 그림을 다시 그린다.
  const refreshCharacterCards = (project: Project): void => {
    for (const { card, item } of seen.values()) {
      if (item.kind !== "event" && item.kind !== "actor") continue;
      const making = card.querySelector<HTMLElement>("[data-testid=ai-creation-making]");
      const appearanceId = eventAppearanceId(project, item);
      const status = appearanceId ? chipStatus(appearanceId) : null;
      if (making) applyMakingBadge(making, status);
      const key = cardArtKey(project, item, status);
      if (artKeys.get(card) === key) continue;
      artKeys.set(card, key);
      const model = creationCardModel(project, item);
      const art = model ? cardArt(project, model, status) : null;
      const slot = card.querySelector(".ai-work-creation-art");
      if (slot && model) slot.replaceChildren(art ?? glyphFallback(model));
    }
  };

  return {
    root,
    get count() { return seen.size; },
    refreshCharacters: (project) => refreshCharacterCards(project),
    observe(project) {
      if (project === last) return;
      const previous = last;
      last = project;
      // 이번 체크포인트가 새로 들인 항목만(맵 칸 제외). 실행 기준에 이미 있던 것은 「새로 만든 것」이 아니다 —
      // 고친 것은 끝의 「바뀐 것」 카드가 보인다. 음악은 곡 칸을 「정한」 것이므로 고침도 카드로 낸다.
      // 고친 기록도 카드로 낸다(「· 고침」) — 「보스 몬스터 하나랑 전투 음악」을 조수가 있던 보스를 강화하고 곡을 건 이벤트를
      // 고쳐 해내면 새로 만든 것만 보는 카드 줄이 텐 빈 채로 끝났다(2026-11-05 녹화). 이벤트는 대사나 곡이 있을 때만.
      // 대신 쓴 그림을 나중에 그려 바꾸면(실행 끝 자동 그리기) 이미 나온 카드의 그림·표시도 바꾼다.
      refreshCharacterCards(project);
      for (const { card, item } of seen.values()) {
        const badge = card.querySelector<HTMLElement>("[data-testid=ai-creation-standin]");
        if (!badge || badge.hidden || cardShowsPlaceholder(project, item)) continue;
        badge.hidden = true;
        const model = creationCardModel(project, item);
        const art = model ? cardArt(project, model) : null;
        const slot = card.querySelector(".ai-work-creation-art");
        if (art && slot) slot.replaceChildren(art);
      }
      const fresh = listChangeItems(previous, project, { skipMapTiles: true }).filter((item) => item.change !== "removed");
      if (!fresh.length) return;
      for (const item of fresh) {
        const key = `${item.kind}:${item.mapId ?? ""}:${item.id}`;
        if (seen.has(key)) continue;
        const model = creationCardModel(project, item);
        if (!model) continue;
        if (item.kind === "event" && item.change === "modified" && !model.speech && !model.musicId) continue;
        const card = buildCard(project, model);
        seen.set(key, { card, item });
        root.append(card);
        root.hidden = false;
        if (item.kind === "event") deps.announcePlacement?.(project, item);
      }
      const cards = [...root.children] as HTMLElement[];
      cards.forEach((card, index) => { card.classList.toggle("is-folded", index < cards.length - VISIBLE_CARDS); });
    },
  };
}
