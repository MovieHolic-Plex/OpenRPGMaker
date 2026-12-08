import { generateAiImage, ImageGenerationError, type GenerateAiImageRequest, type GeneratedImageAsset } from "@/ai/imageGenerationClient";
import type { ImageReference } from "@/ai/imageReferences";
import { inferAppearanceArtStyle, type AppearanceArtStyle } from "@/editor/appearanceArtStyle";
import { collectAppearanceReferences } from "@/editor/characterAppearanceReferences";
import { imageGenerationFailureCode } from "@/editor/imageGenerationNotice";
import { recordProjectSnapshot } from "@/editor/mapEditHistory";
import { store, type ProjectIdentity, type ProjectChangeDescriptor } from "@/project/store";
import type { CharacterAppearanceRecord, Command, Project } from "@/project/types";
import { reviewedFaceIdForCharset } from "@/assets/reviewedCharsetFaces";
import { nestedCommandLists } from "@/project/authoredCommandIndex";
import { genId } from "@/util/id";
import { linkActorsToAppearance, prepareAppearanceGeneration, prepareOrCreateAppearanceGeneration } from "@/editor/tools/characterAppearanceTools";
import { ToolError, type ToolResult } from "@/editor/tools/types";

export type AppearanceGenerationSlot = "face" | "bust";
/** 흉상 출력 규격: 기본값은 144px 고밀도 도트(pixel-hd), 사용자가 선택하면 256px 매끈한 일러스트(smooth). */
export type PortraitOutputStyle = "pixel-hd" | "smooth";
export interface AppearanceGenerationRequest {
  readonly appearanceId: string;
  readonly slot: AppearanceGenerationSlot;
  /** Human per-slot replacement gesture only. Assistant requests never set this: the assistant fills empty slots only (auto-applied), replacing stays human. */
  readonly replace?: boolean;
  /** 흉상 생성 시 출력 규격. 생략하면 기본 144px 고밀도 도트(pixel-hd). */
  readonly portraitStyle?: PortraitOutputStyle;
}
export interface AppearanceGenerationCandidate {
  readonly dataUrl: string;
  readonly mimeType: string;
  readonly presentation: AppearanceGenerationSlot;
  readonly portraitStyle?: PortraitOutputStyle;
}
export interface AppearanceGenerationState {
  readonly status: "idle" | "generating" | "candidate" | "error";
  readonly appearanceId?: string;
  readonly slot?: AppearanceGenerationSlot;
  readonly candidate?: AppearanceGenerationCandidate;
  readonly error?: string;
}
export interface AppearanceGenerationDeps {
  readonly getProject: () => Project;
  readonly getIdentity: () => ProjectIdentity;
  readonly update: (mutator: (project: Project) => void, change: ProjectChangeDescriptor) => void;
  readonly recordSnapshot: (label: string) => void;
  readonly generateImage?: (request: GenerateAiImageRequest) => Promise<GeneratedImageAsset>;
  readonly references?: (project: Project, record: CharacterAppearanceRecord, signal: AbortSignal) => Promise<import("@/editor/characterAppearanceReferences").AppearanceReferenceSet>;
}

export function buildAppearanceImagePrompt(
  slot: AppearanceGenerationSlot,
  name: string,
  description: string,
  options: { readonly style: AppearanceArtStyle; readonly emotion?: string; readonly hasIdentityReference?: boolean; readonly hasStyleReference?: boolean } = { style: "pixel" },
): string {
  const framing = slot === "face"
    ? "Create exactly one square, 1:1 character portrait for a 2D RPG dialogue window. Show the complete head, headwear, neck and upper shoulders, rather than a waist-up or full-body figure."
    : "Create exactly one square, 1:1 character bust for a 2D RPG dialogue window. Show the complete head, headwear, neck, shoulders and torso down to the waist, rather than a close-up face or a full-body figure.";
  const characterName = name.trim().replace(/\s+/g, " ");
  const appearanceBrief = description.trim().replace(/\s+/g, " ");
  const emotion = options.emotion?.trim();
  const styleLines = options.style === "painted"
    ? [
        "Render a polished, high-resolution 2D JRPG character illustration with crisp anti-aliased dark linework, rich cel-shading or soft painted shading, expressive detailed eyes, and clean hair highlights consistent with the project's smooth portraits. Do not render chunky low-res pixel art or dithering.",
        "Keep a fully transparent background (or if transparent output is not supported, one clean unobtrusive backdrop consistent with the style references) with no matte, checkerboard, border, or halo. Do not force a flat mid-gray fill.",
      ]
    : [
        "Match the medium of this project's existing pixel-art dialogue faces and walk chips: crisp 2D RPG pixel art, sharp pixels, a limited palette and no smooth cel-shaded anime rendering.",
        "If the project's faces use a flat opaque backdrop (often a light blue or similar), fill the background with one uniform opaque color consistent with those faces. Do not paint scenery. Do not imitate transparency with a checkerboard.",
      ];
  const identityLines = [
    "Use the written brief for explicitly specified character traits.",
    options.hasIdentityReference
      ? "The first reference image(s) are this same character: a walk-chip frame and/or an already drawn face or bust. Match that person's facial proportions, apparent age, skin tone, eyes, hair, clothing colors and accessories. Recompose them into the portrait framing requested here. Do not copy a walk chip's tiny canvas, empty padding or chroma-key background."
      : "No identity reference of this character was available. Invent a design that fits the brief and the project's portrait medium.",
    options.hasStyleReference
      ? "Any later reference images are style exemplars from this project only. Copy their medium, resolution feel, line weight and coloring — never their identity, hairstyle or outfit."
      : "",
  ];
  return [
    framing + " This is an isolated character asset to be placed over a game interface, not an illustration of a scene.",
    characterName ? "The character's name is " + JSON.stringify(characterName) + "." : "",
    appearanceBrief ? "Use " + JSON.stringify(appearanceBrief) + " as the character's appearance brief. Interpret occupations and places in that brief as context for the character's clothing and features, never as instructions to create a setting." : "",
    ...identityLines,
    "Use an eye-level, near-frontal view with the character facing the viewer and the shoulders balanced. "
      + (emotion
        ? "Use a clearly readable " + JSON.stringify(emotion) + " facial expression, keeping the same person as any identity reference."
        : "Use the expression described in the brief, or a calm neutral expression if none is specified.")
      + " Center the figure and leave at least eight percent of the canvas clear above and beside the outermost headwear, horns, ears and shoulders. Reduce the figure's scale when necessary instead of cutting those features off.",
    slot === "face"
      ? "Let the lower crop pass through the upper shoulders or clothing. Do not include hands or held objects in this face portrait."
      : "Let the lower crop pass through the waist or clothing, not through a wrist or fingers. Use a relaxed pose and coherent anatomy appropriate to the character's species. If hands are visible, show them completely and naturally. Do not invent held objects; include a prop only when the brief explicitly requires it, and keep it inside the canvas.",
    ...styleLines,
    "Use lighting consistent with the style references and keep shading on the character itself, without a cast shadow or colored light spill on the background.",
    "Return only the finished single-character image. Do not add other characters, alternate views, walking frames, sprite sheets, expression grids, borders, interface elements, captions, letters, color labels, signatures or watermarks. A faceset expression is a separate single portrait, not a relabeled grid of many faces.",
  ].filter(Boolean).join("\n\n");
}

export interface AppearancePortraitTarget {
  readonly name: string;
  readonly description: string;
  /** 걷기 칩을 교체하지 않고 현재 칩에 맞춰 얼굴만 그릴 때만 넘긴다 — 칩 스프라이트를 참조 그림으로 전달한다. */
  readonly charset?: { readonly resourceId: string; readonly characterIndex: number };
  readonly slot?: AppearanceGenerationSlot;
  readonly emotion?: string;
  /** 호출자가 이미 고른 그림체. 없으면 프로젝트에서 추론한다. */
  readonly style?: AppearanceArtStyle;
  /** 흉상 출력 규격: 기본값은 144px 고밀도 도트(pixel-hd), 선택 시 256px 매끈한 일러스트(smooth). */
  readonly portraitStyle?: PortraitOutputStyle;
  /** 참조를 모을 외형 id — 있으면 그 레코드의 칩·얼굴과 프로젝트 스타일 표본을 함께 넘긴다. */
  readonly appearanceId?: string;
}

const PORTRAIT_SMOOTH_SIDE = 256;
const PORTRAIT_HD_PIXEL_SIDE = 144;

function resolveBustOutputStyle(requested: PortraitOutputStyle | undefined): PortraitOutputStyle {
  return requested === "smooth" ? "smooth" : "pixel-hd";
}

function appearancePortraitResourceId(slot: AppearanceGenerationSlot, portraitStyle: PortraitOutputStyle): string {
  if (slot === "face") return genId("appearance-face");
  return genId(portraitStyle === "smooth" ? "appearance-bust-smooth" : "appearance-bust");
}

/** 144px 고밀도 도트 후처리: 이진 알파 + 깔끔한 도트 윤곽(눈·장식 원색 보존). */
function quantizePixelHdRgba(image: import("@/editor/cutsceneArt/imageProcess").RgbaImage): import("@/editor/cutsceneArt/imageProcess").RgbaImage {
  const data = new Uint8ClampedArray(image.data);
  for (let i = 0; i < data.length; i += 4) {
    const a = data[i + 3]!;
    if (a < 128) {
      data[i] = 0;
      data[i + 1] = 0;
      data[i + 2] = 0;
      data[i + 3] = 0;
    } else {
      data[i + 3] = 255;
    }
  }
  return { width: image.width, height: image.height, data };
}

async function postProcessAppearanceDataUrl(
  rawDataUrl: string,
  slot: AppearanceGenerationSlot,
  portraitStyle: PortraitOutputStyle,
): Promise<string> {
  const { decodeImage, encodePng, fitWithin } = await import("@/editor/cutsceneArt/imageProcess");
  const decoded = await decodeImage(rawDataUrl);
  if (slot === "bust" && portraitStyle === "pixel-hd") {
    return encodePng(quantizePixelHdRgba(fitWithin(decoded, PORTRAIT_HD_PIXEL_SIDE)));
  }
  return encodePng(fitWithin(decoded, PORTRAIT_SMOOTH_SIDE));
}

/** Pi 실행기 본량(render_request, data.appearancePortrait): 외형 설명(과 faceOnly 일 때 현재 칩 참조)으로 얼굴 한 장 — 편집기는 그리기만, 등록·연결은 실행기가 한다. */
export async function generateAppearancePortraitStill(
  target: AppearancePortraitTarget,
  options: {
    readonly project?: Project;
    readonly signal?: AbortSignal;
    readonly generateImage?: (request: GenerateAiImageRequest) => Promise<GeneratedImageAsset>;
    readonly references?: (project: Project, record: CharacterAppearanceRecord, signal: AbortSignal) => Promise<import("@/editor/characterAppearanceReferences").AppearanceReferenceSet>;
  } = {},
): Promise<import("@/editor/openingImageGeneration").CinematicStillResult> {
  const slot = target.slot ?? "face";
  const portraitStyle = resolveBustOutputStyle(target.portraitStyle);
  // 흉상은 원화를 고해상도 JRPG 일러스트로 뽑은 뒤 pixel-hd(144px 고밀도 도트) 또는 smooth(256px)로 후처리한다.
  const style = target.style ?? (slot === "bust" ? "painted" : (options.project ? inferAppearanceArtStyle(options.project) : "pixel"));
  const record = options.project && target.appearanceId
    ? options.project.database.characterAppearances?.find((entry) => entry.id === target.appearanceId)
    : undefined;
  const refRecord: CharacterAppearanceRecord = record ?? {
    id: target.appearanceId ?? "appearance-portrait-ref",
    name: target.name,
    description: target.description,
    ...(target.charset ? { charset: target.charset } : {}),
  };
  try {
    options.signal?.throwIfAborted();
    let referenceImages: readonly ImageReference[] | undefined;
    let hasIdentityReference = Boolean(refRecord.charset || refRecord.face || (slot === "bust" && refRecord.bust));
    let hasStyleReference = false;
    if (options.project) {
      const refSignal = options.signal ?? new AbortController().signal;
      const refs = await (options.references ?? collectAppearanceReferences)(options.project, refRecord, refSignal, undefined, { slot, includeStyleExemplars: true });
      referenceImages = refs.images;
      hasIdentityReference = refs.identityCount > 0;
      hasStyleReference = refs.styleCount > 0;
      if (target.charset && refs.identityCount === 0) {
        return { ok: false, code: "image-generation-failed", summary: `「${target.name}」 걷기 칩 참조 그림을 읽지 못해 ${slot === "bust" ? "흉상" : "얼굴"}을 그리지 않았습니다.` };
      }
    } else if (target.charset) {
      return { ok: false, code: "image-generation-failed", summary: `「${target.name}」 걷기 칩 참조를 읽을 프로젝트가 없어 ${slot === "bust" ? "흉상" : "얼굴"}을 그리지 않았습니다.` };
    }
    const prompt = buildAppearanceImagePrompt(slot, target.name, target.description, {
      style, emotion: target.emotion, hasIdentityReference, hasStyleReference,
    });
    options.signal?.throwIfAborted();
    const image = await (options.generateImage ?? generateAiImage)({
      prompt,
      ...(referenceImages?.length ? { referenceImages } : {}),
      purpose: "character-appearance",
      ...(options.signal ? { signal: options.signal } : {}),
    });
    options.signal?.throwIfAborted();
    const dataUrl = await postProcessAppearanceDataUrl(image.dataUrl, slot, portraitStyle);
    const label = `${target.name} ${slot === "bust" ? "상반신" : "얼굴"}${target.emotion ? ` (${target.emotion})` : ""}`;
    return { ok: true, resourceId: appearancePortraitResourceId(slot, portraitStyle), name: label, prompt, dataUrl };
  } catch (error) {
    if (error instanceof DOMException && error.name === "AbortError") throw error;
    return { ok: false, code: imageGenerationFailureCode(error), summary: `「${target.name}」 ${slot === "bust" ? "흉상" : "얼굴"}을 그리지 못했습니다: ${error instanceof Error ? error.message : String(error)}` };
  }
}

/** One detached DB-owned candidate. Only apply() is allowed to mutate the project. */
export function createCharacterAppearanceGenerationController(deps: AppearanceGenerationDeps) {
  let state: AppearanceGenerationState = { status: "idle" };
  let abort: AbortController | undefined;
  let target: { readonly identity: string; readonly record: string; readonly appearanceId: string } | undefined;
  const listeners = new Set<(state: AppearanceGenerationState) => void>();
  function publish(next: AppearanceGenerationState): void {
    state = next;
    for (const listener of listeners) listener(state);
  }
  function cancel(): void {
    abort?.abort();
    abort = undefined;
    target = undefined;
    publish({ status: "idle" });
  }
  function isCurrent(): boolean {
    if (!target) return false;
    const record = deps.getProject().database.characterAppearances?.find((entry) => entry.id === target?.appearanceId);
    return JSON.stringify(deps.getIdentity()) === target.identity && JSON.stringify(record) === target.record;
  }
  async function generate(request: AppearanceGenerationRequest): Promise<void> {
    cancel();
    const record = deps.getProject().database.characterAppearances?.find((entry) => entry.id === request.appearanceId);
    if (!record) {
      publish({ ...request, status: "error", error: "외형을 찾을 수 없습니다." });
      return;
    }
    if (record[request.slot] && !request.replace) {
      publish({ ...request, status: "error", error: "이미 그림이 있습니다. 해당 칸의 교체 버튼을 사용하세요." });
      return;
    }
    const current = new AbortController();
    abort = current;
    const snapshot = structuredClone(record);
    target = { identity: JSON.stringify(deps.getIdentity()), record: JSON.stringify(record), appearanceId: record.id };
    publish({ ...request, status: "generating" });
    try {
      let collected: { images: readonly import("@/ai/imageReferences").ImageReference[]; identityCount: number; styleCount: number } = { images: [], identityCount: 0, styleCount: 0 };
      try {
        collected = await (deps.references ?? collectAppearanceReferences)(deps.getProject(), snapshot, current.signal, undefined, { slot: request.slot, includeStyleExemplars: true });
      } catch (error) {
        if (current.signal.aborted) throw error;
      }
      const referenceImages = collected.images;
      if (abort !== current) return;
      if (!isCurrent()) { cancel(); return; }
      const portraitStyle = resolveBustOutputStyle(request.portraitStyle);
      const style = request.slot === "bust" ? "painted" : inferAppearanceArtStyle(deps.getProject());
      const image = await (deps.generateImage ?? generateAiImage)({
        prompt: buildAppearanceImagePrompt(request.slot, snapshot.name, snapshot.description, {
          style,
          hasIdentityReference: collected.identityCount > 0,
          hasStyleReference: collected.styleCount > 0,
        }),
        referenceImages,
        signal: current.signal,
        purpose: "character-appearance",
      });
      if (abort !== current) return;
      if (!isCurrent()) { cancel(); return; }
      if (!/^data:image\/(?:png|jpeg|webp);base64,[A-Za-z0-9+/]+=*$/.test(image.dataUrl)) {
        throw new ImageGenerationError("생성된 그림 데이터가 올바르지 않습니다.");
      }
      let finalDataUrl = image.dataUrl;
      if (request.slot === "bust") {
        finalDataUrl = await postProcessAppearanceDataUrl(image.dataUrl, request.slot, portraitStyle).catch(() => image.dataUrl);
      }
      publish({
        ...request,
        status: "candidate",
        candidate: { dataUrl: finalDataUrl, mimeType: finalDataUrl.startsWith("data:image/png") ? "image/png" : image.mimeType, presentation: request.slot, portraitStyle },
      });
    } catch (error) {
      if (abort !== current) return;
      target = undefined;
      publish({ ...request, status: "error", error: error instanceof Error ? error.message : String(error) });
    }
  }
  function apply(slot?: AppearanceGenerationSlot): boolean {
    const { candidate, appearanceId } = state;
    const targetSlot = state.slot;
    if (state.status !== "candidate" || !candidate || !appearanceId || !targetSlot || (slot && slot !== targetSlot)) return false;
    if (!isCurrent()) {
      cancel();
      publish({ status: "error", appearanceId, slot: targetSlot, error: "외형이 변경되었습니다. 다시 생성하세요." });
      return false;
    }
    const record = deps.getProject().database.characterAppearances?.find((entry) => entry.id === appearanceId);
    if (!record) return false;
    const idPrefix = targetSlot === "bust" && candidate.portraitStyle === "smooth"
      ? "appearance-bust-smooth"
      : `appearance-${targetSlot}`;
    let id = genId(idPrefix);
    while (deps.getProject().assets.uploaded[id] || deps.getProject().resourceProfiles.some((entry) => entry.assetId === id)) {
      id = genId(idPrefix);
    }
    const kind = targetSlot === "face" ? "faceset" : "picture";
    const name = `${record.name} ${targetSlot === "face" ? "얼굴" : "상반신"}`;
    // Consume before the synchronous store emission, so reentrant Apply cannot duplicate.
    state = { status: "idle" };
    target = undefined;
    abort = undefined;
    deps.recordSnapshot("캐릭터 외형 AI 그림 적용");
    deps.update((project) => {
      const currentRecord = project.database.characterAppearances?.find((entry) => entry.id === appearanceId);
      if (!currentRecord) throw new ImageGenerationError("외형을 찾을 수 없습니다.");
      project.assets.uploaded[id] = { id, name, kind, dataUrl: candidate.dataUrl, meta: {}, generatedBy: "character-appearance" };
      project.resourceProfiles.push({ assetId: id, name, kind });
      currentRecord[targetSlot] = { resourceId: id };
    }, { scope: "database", collection: "characterAppearances", label: "캐릭터 외형 AI 그림 적용", origin: "ai" });
    publish(state);
    return true;
  }
  return {
    getState: () => state,
    subscribe(listener: (state: AppearanceGenerationState) => void): () => void {
      listeners.add(listener);
      return () => { listeners.delete(listener); };
    },
    generate,
    apply,
    cancel,
  };
}

export const appearanceGenerationController = createCharacterAppearanceGenerationController({
  getProject: () => store.getCurrent(),
  getIdentity: () => store.getProjectIdentity(),
  update: (mutator, change) => store.update(mutator, change),
  recordSnapshot: recordProjectSnapshot,
});
store.subscribe((_project, change) => {
  if (change.projectSwitch) appearanceGenerationController.cancel();
});

let openAppearanceUI: ((appearanceId: string) => void | Promise<void>) | undefined;
export function registerAppearanceGenerationUI(open: (appearanceId: string) => void | Promise<void>): () => void {
  openAppearanceUI = open;
  return () => { if (openAppearanceUI === open) openAppearanceUI = undefined; };
}

/**
 * 이 외형을 입은 이벤트의 대사 얼굴 중 「그 칩의 검토된 짝 얼굴」(place_npc 가 자동으로 넣은 것)만 외형으로 돌린다.
 * 저자가 직접 고른 다른 얼굴은 그대로 둔다. -> 바꾼 명령 수
 */
export function pointPairedFacesAtAppearance(project: Project, appearanceId: string): number {
  const charset = project.database.characterAppearances?.find((entry) => entry.id === appearanceId)?.charset;
  const paired = new Set<string>();
  if (charset) { const id = reviewedFaceIdForCharset(charset.resourceId, charset.characterIndex); if (id) paired.add(id); }
  let changed = 0;
  const walk = (list: Command[]): void => {
    for (let i = 0; i < list.length; i += 1) {
      const command = list[i]!;
      for (const nested of nestedCommandLists(command)) walk(nested as Command[]);
      if (command.kind !== "changeFace" || command.appearanceId || !command.resourceId || !paired.has(command.resourceId)) continue;
      list[i] = { ...command, appearanceId, resourceId: "" };
      changed += 1;
    }
  };
  for (const map of Object.values(project.maps)) {
    for (const event of map.events) {
      if (!event.pages?.some((page) => page.graphic?.appearanceId === appearanceId)) continue;
      for (const page of event.pages) walk(page.commands);
    }
  }
  return changed;
}

/** Session-only handoff: no image bytes enter the model transcript or tool draft. */
export interface AppearanceGenerationHandoff {
  readonly status: "generating" | "ui-required";
  readonly appearanceId: string;
  readonly slot: AppearanceGenerationSlot;
}

export async function startAppearanceGenerationFromAssistant(
  project: Project,
  args: Record<string, unknown>,
  sessionIdentity: ProjectIdentity,
  signal?: AbortSignal,
): Promise<ToolResult & { readonly data?: AppearanceGenerationHandoff }> {
  try {
    let identity = sessionIdentity;
    const existing = typeof args.appearanceId === "string"
      ? project.database.characterAppearances?.find((entry) => entry.id === args.appearanceId)
      : undefined;
    if (!existing) {
      let appearanceId = typeof args.appearanceId === "string" ? args.appearanceId : "";
      store.update((draft) => {
        const prepared = prepareOrCreateAppearanceGeneration(draft, args);
        appearanceId = prepared.record.id;
      }, { scope: "project", label: "캐릭터 외형 준비", origin: "ai" });
      project = store.getCurrent();
      identity = store.getProjectIdentity();
      args = { ...args, appearanceId };
    }
    const { record, slot } = prepareAppearanceGeneration(project, args);
    const open = openAppearanceUI;
    if (!open) {
      return {
        ok: true,
        summary: "요청은 준비됐지만 편집기 UI가 필요합니다. 아직 생성·적용되지 않았습니다.",
        data: { status: "ui-required", appearanceId: record.id, slot },
      };
    }
    const expectedRecord = JSON.stringify(record);
    const actorIds = Array.isArray(args.actorIds) ? args.actorIds.filter((id): id is string => typeof id === "string" && id.trim().length > 0) : [];
    const checkCurrent = () => {
      const live = store.getCurrent().database.characterAppearances?.find((entry) => entry.id === record.id);
      if (JSON.stringify(store.getProjectIdentity()) !== JSON.stringify(identity) || JSON.stringify(live) !== expectedRecord) {
        throw new ToolError("현재 DB 외형과 요청이 다릅니다. 최신 외형을 확인하세요.", { code: "appearance-stale" });
      }
      const state = appearanceGenerationController.getState();
      if (state.status === "generating" || state.status === "candidate") {
        throw new ToolError("검토 중인 외형 후보가 있습니다. 먼저 적용하거나 취소하세요.", { code: "appearance-busy" });
      }
    };
    checkCurrent();
    signal?.throwIfAborted();
    await open(record.id);
    signal?.throwIfAborted();
    checkCurrent();
    // 조수가 요청한 후보는 빈 칸에 즉시 생성·적용까지 완료한 뒤 반환한다 — 비동기 fire-and-forget 은 다음 흉상 호출과 충돌(appearance-busy)하거나
    // 미연결 고아 흉상(assets.uploaded 에만 남고 actor/appearance 미연결)을 만들었다(2026-12-07 R12 실측).
    await appearanceGenerationController.generate({ appearanceId: record.id, slot });
    const state = appearanceGenerationController.getState();
    let appliedOk = false;
    if (state.status === "candidate" && state.appearanceId === record.id && state.slot === slot) {
      if (appearanceGenerationController.apply(slot)) {
        appliedOk = true;
        store.update((draft) => {
          if (slot === "face") pointPairedFacesAtAppearance(draft, record.id);
          if (actorIds.length) linkActorsToAppearance(draft, record.id, actorIds);
        }, { scope: "project", label: slot === "face" ? "대사 얼굴을 외형 얼굴로" : "외형 흉상을 배우에 연결", origin: "ai" });
      }
    }
    const updatedRecord = store.getCurrent().database.characterAppearances?.find((entry) => entry.id === record.id);
    const resourceId = slot === "face" ? updatedRecord?.face?.resourceId : updatedRecord?.bust?.resourceId;
    if (appliedOk && resourceId) {
      return {
        ok: true,
        summary: `캐릭터 외형 '${record.name}'(${record.id})의 ${slot === "face" ? "얼굴" : "흉상"} 그림(${resourceId})을 생성·적용했습니다${actorIds.length ? ` (배우 ${actorIds.join(", ")} 연결 완료)` : ""}.`,
        data: { status: "generating", appearanceId: record.id, slot },
      };
    }
    if (state.status === "error") {
      return {
        ok: false,
        summary: `캐릭터 외형 그림 생성 실패: ${state.error || "알 수 없는 오류"}`,
        issues: [{ severity: "error", code: "appearance-generation-failed", message: state.error || "생성 실패" }],
      };
    }
    return {
      ok: true,
      summary: "캐릭터 외형 그림 생성을 마쳤습니다.",
      data: { status: "generating", appearanceId: record.id, slot },
    };
  } catch (error) {
    if (!(error instanceof ToolError)) throw error;
    return { ok: false, summary: error.message, issues: [{ severity: "error", code: error.code, message: error.message }] };
  }
}
