/**
 * Bun/Node Pi 워커에서 직접 실행하는 생성형 이미지 도구들:
 *  - generate_battle_backdrop (맵 캡처 참고 → 생성형 측면 전투 배경 → 320×180 맵 팔레트 도트화 → 640×360 저장·연결)
 *  - generate_image_asset (범용 picture/title/backdrop 생성 · pixel:true 는 도트 저작 모델)
 *  - generate_game_over_image (게임오버 전용 배경 생성·등록·연결)
 */
import { Buffer } from "node:buffer";
import jpeg from "jpeg-js";
import { PNG } from "pngjs";
import type { GenerateAiImageRequest, GeneratedImageAsset } from "../../src/ai/imageGenerationClient.ts";
import type { ImageReference } from "../../src/ai/imageReferences.ts";
import { generateDotArt, hasDotTextChat } from "../../src/ai/dotTextArt.ts";
import { checkImageDataUrl } from "../../src/ai/v2/judge/imageCheck.ts";
import {
  BACKDROP_STORE_SCALE,
  backdropMachineChecks,
  backdropPrompt,
  hexToRgb,
  inferTimeAndLight,
  mapPalette,
  meanLuma,
  pixelizeBackdrop,
  rgbToHex,
  scaleNearest,
  type BackdropFacts,
  type Rgb,
  type Rgba,
} from "../../src/editor/battleBackdropCore.ts";
import { prepareBattleBackdropRequest } from "../../src/editor/tools/battleBackdropTools.ts";
import { imageAssetDotPrompt, imageAssetPrompt, prepareImageAssetRequest } from "../../src/editor/tools/imageAssetTools.ts";
import type { ToolContext, ToolResult } from "../../src/editor/tools/types.ts";
import { genId } from "../../src/util/id.ts";

export type WorkerImageGenerator = (request: GenerateAiImageRequest) => Promise<GeneratedImageAsset>;
export type WorkerRunTool = (ctx: ToolContext, name: string, args: Record<string, unknown>) => ToolResult;
export type WorkerRenderMapPng = (mapId: string, x: number, y: number, w: number, h: number) => Promise<string>;

export interface WorkerImageToolOutcome {
  readonly execution: ToolResult;
  readonly resourceId?: string;
  readonly name?: string;
  readonly dataUrl?: string;
}

function decodeDataUrlToRgba(dataUrl: string): Rgba | null {
  const m = /^data:image\/(png|jpeg|jpg);base64,([A-Za-z0-9+/=]+)$/iu.exec(dataUrl);
  if (!m) return null;
  const bytes = Buffer.from(m[2]!, "base64");
  if (bytes[0] === 0x89 && bytes[1] === 0x50) {
    const png = PNG.sync.read(bytes);
    return { width: png.width, height: png.height, data: new Uint8Array(png.data) };
  }
  if (bytes[0] === 0xff && bytes[1] === 0xd8) {
    const jpg = jpeg.decode(bytes, { useTArray: true, formatAsRGBA: true });
    return { width: jpg.width, height: jpg.height, data: new Uint8Array(jpg.data) };
  }
  return null;
}

function rgbaToPngDataUrl(img: Rgba): string {
  const png = new PNG({ width: img.width, height: img.height });
  png.data = Buffer.from(img.data);
  return `data:image/png;base64,${PNG.sync.write(png).toString("base64")}`;
}

export async function executeWorkerBattleBackdrop(
  ctx: ToolContext,
  params: Record<string, unknown>,
  deps: {
    readonly generateImage: WorkerImageGenerator;
    readonly runTool: WorkerRunTool;
    readonly renderMap?: WorkerRenderMapPng;
    readonly signal?: AbortSignal;
  },
): Promise<WorkerImageToolOutcome> {
  const request = prepareBattleBackdropRequest(ctx.project, params);
  const map = ctx.project.maps[request.mapId]!;
  const tileset = ctx.project.tilesets[map.tilesetId];
  const indoor = map.climate?.mode === "indoor" || /실내|indoor|interior/iu.test(tileset?.name ?? "");
  const tl = inferTimeAndLight({ lighting: map.defaultLighting, texts: [...request.texts, map.name], indoor });
  const troop = request.troopId ? ctx.project.database.troops.find((t) => t.id === request.troopId) : undefined;

  let captureRgba: Rgba | null = null;
  const referenceImages: ImageReference[] = [];
  if (deps.renderMap) {
    try {
      const capW = Math.min(24, map.width);
      const capH = Math.min(16, map.height);
      const cx = request.focus ? Math.max(0, Math.min(map.width - capW, request.focus.x - Math.floor(capW / 2))) : Math.max(0, Math.floor((map.width - capW) / 2));
      const cy = request.focus ? Math.max(0, Math.min(map.height - capH, request.focus.y - Math.floor(capH / 2))) : Math.max(0, Math.floor((map.height - capH) / 2));
      const base64OrUrl = await deps.renderMap(map.id, cx, cy, capW, capH);
      const mapUrl = base64OrUrl.startsWith("data:") ? base64OrUrl : `data:image/png;base64,${base64OrUrl}`;
      captureRgba = decodeDataUrlToRgba(mapUrl);
      const refMatch = /^data:(image\/(?:png|jpeg|webp));base64,([A-Za-z0-9+/=]+)$/u.exec(mapUrl);
      if (refMatch) referenceImages.push({ mimeType: refMatch[1] as ImageReference["mimeType"], data: refMatch[2]! });
    } catch {
      /* 참고 맵 렌더 실패 시 텍스트 설명만으로 생성 */
    }
  }

  const paletteRgb: Rgb[] = captureRgba ? mapPalette(captureRgba) : [];
  const facts: BackdropFacts = {
    mapId: map.id,
    mapName: map.name,
    tilesetName: tileset?.name ?? map.tilesetId,
    indoor,
    timeOfDay: tl.time,
    timeCertain: tl.certain,
    light: tl.light,
    evidence: tl.evidence,
    placeWords: [map.name, ...(troop ? [troop.name] : [])],
    captureLuma: captureRgba ? meanLuma(captureRgba) : (tl.time === "night" ? 0.24 : tl.time === "dusk" ? 0.42 : 0.54),
    palette: paletteRgb.map(rgbToHex),
    ...(request.note ? { note: request.note } : {}),
  };

  const basePrompt = backdropPrompt(facts, 0);
  const fullPrompt = referenceImages.length
    ? basePrompt
    : `${basePrompt}\n(No map screenshot attached — infer authentic architecture, palette, and lighting directly from the location name ${JSON.stringify(map.name)}, tileset ${JSON.stringify(facts.tilesetName)}, and time/light notes above.)`;

  const generated = await deps.generateImage({
    prompt: fullPrompt,
    ...(referenceImages.length ? { referenceImages } : {}),
    purpose: "backdrop",
    ...(deps.signal ? { signal: deps.signal } : {}),
  });
  deps.signal?.throwIfAborted();

  const decodable = checkImageDataUrl(generated.dataUrl);
  if (!decodable.ok) {
    return { execution: { ok: false, summary: `생성된 전투 배경 그림이 올바르지 않습니다(${decodable.reason}). 등록하지 않았습니다.` } };
  }

  let finalDataUrl = generated.dataUrl;
  let colors = 0;
  let checksSummary = "";
  const rawRgba = decodeDataUrlToRgba(generated.dataUrl);
  if (rawRgba) {
    const palInput = paletteRgb.length ? paletteRgb : facts.palette.map((hex) => hexToRgb(hex)).filter((c): c is Rgb => c !== null);
    const px = pixelizeBackdrop(rawRgba, palInput);
    const stored = scaleNearest(px.native, BACKDROP_STORE_SCALE);
    finalDataUrl = rgbaToPngDataUrl(stored);
    colors = px.colors;
    const checks = backdropMachineChecks(px.native, facts);
    checksSummary = ` (320×180→640×360 도트화, ${colors}색, 검사 ${Object.values(checks).filter((c) => c.ok).length}/${Object.keys(checks).length})`;
  }

  const resourceId = genId("battle_backdrop");
  const name = `전투 배경 · ${map.name}`;
  const reg = deps.runTool(ctx, "upsert_resource", {
    resource: { id: resourceId, name, kind: "backdrop", dataUrl: finalDataUrl },
  });
  if (!reg.ok) return { execution: reg };

  let attachedLabel = "";
  if (request.target === "troop" && request.troopId) {
    const liveTroop = ctx.project.database.troops.find((t) => t.id === request.troopId);
    if (!liveTroop) {
      return { execution: { ok: false, summary: `전투 배경(${resourceId})은 등록했지만 트룹 ${request.troopId} 을 찾지 못했습니다.` }, resourceId, name, dataUrl: finalDataUrl };
    }
    const upd = deps.runTool(ctx, "upsert_troop", { troop: { ...liveTroop, previewBackgroundResourceId: resourceId } });
    if (!upd.ok) return { execution: upd, resourceId, name, dataUrl: finalDataUrl };
    attachedLabel = `트룹 ${liveTroop.name}(${liveTroop.id})`;
  } else {
    const set = deps.runTool(ctx, "set_map_properties", { mapId: map.id, battleBackground: resourceId });
    if (!set.ok) return { execution: set, resourceId, name, dataUrl: finalDataUrl };
    attachedLabel = `맵 ${map.name}(${map.id})`;
  }

  return {
    resourceId,
    name,
    dataUrl: finalDataUrl,
    execution: {
      ok: true,
      summary: `측면 전투 배경 ${resourceId} 을 생성·등록하고 ${attachedLabel} 에 연결했습니다${checksSummary}.`,
      data: {
        status: "generated",
        resourceId,
        name,
        target: request.target,
        mapId: map.id,
        ...(request.troopId ? { troopId: request.troopId } : {}),
        colors,
        usedMapReference: referenceImages.length > 0,
      },
    },
  };
}

export async function executeWorkerImageAsset(
  ctx: ToolContext,
  params: Record<string, unknown>,
  deps: {
    readonly generateImage: WorkerImageGenerator;
    readonly runTool: WorkerRunTool;
    readonly signal?: AbortSignal;
  },
): Promise<WorkerImageToolOutcome> {
  const req = prepareImageAssetRequest(params);
  let dataUrl: string;
  let modelLabel: string;

  if (req.pixel) {
    if (!hasDotTextChat()) {
      return { execution: { ok: false, summary: "도트 저작 모델이 준비되지 않아 pixel:true 그림을 그릴 수 없습니다. generate_item_icon 을 사용하거나 pixel:false 로 일러스트를 생성하세요." } };
    }
    const dot = await generateDotArt({
      purpose: "chat-pixel-art",
      prompt: imageAssetDotPrompt(req.prompt),
      width: 32,
      height: 32,
      ...(deps.signal ? { signal: deps.signal } : {}),
    });
    dataUrl = dot.dataUrl;
    modelLabel = `${dot.provider} ${dot.model}`;
  } else {
    const basePrompt = imageAssetPrompt(req.kind, req.prompt);
    const fullPrompt = `${basePrompt}\n\nDefault visual medium: crisp 16-bit/32-bit pixel-art game illustration that harmonizes with 2D pixel-art RPG maps and sprites (unless the subject brief explicitly specifies another medium such as watercolor, oil painting, or anime cel).`;
    const purpose = req.kind === "title" ? "title-picture" : req.kind;
    const generated = await deps.generateImage({
      prompt: fullPrompt,
      purpose,
      ...(deps.signal ? { signal: deps.signal } : {}),
    });
    deps.signal?.throwIfAborted();
    const decodable = checkImageDataUrl(generated.dataUrl);
    if (!decodable.ok) {
      return { execution: { ok: false, summary: `생성된 그림이 올바르지 않습니다(${decodable.reason}). 등록하지 않았습니다.` } };
    }
    dataUrl = generated.dataUrl;
    modelLabel = `${generated.provider} ${generated.model}`;
  }

  const resourceId = genId(`gen_${req.kind}`);
  const reg = deps.runTool(ctx, "upsert_resource", {
    resource: {
      id: resourceId,
      name: req.name,
      kind: req.kind,
      dataUrl,
      ...(req.tags.length ? { tags: req.tags } : {}),
    },
  });
  if (!reg.ok) return { execution: reg };

  return {
    resourceId,
    name: req.name,
    dataUrl,
    execution: {
      ok: true,
      summary: `그림 리소스 ${resourceId}(${req.kind}, ${req.name})를 생성·등록했습니다(${modelLabel}). 반환된 resourceId를 이벤트 그림 표시(picture), 타이틀(set_title_screen), 게임오버(set_game_over) 등에 바로 연결하세요.`,
      data: { status: "generated", resourceId, kind: req.kind, name: req.name },
    },
  };
}

export async function executeWorkerGameOverImage(
  ctx: ToolContext,
  params: Record<string, unknown>,
  deps: {
    readonly generateImage: WorkerImageGenerator;
    readonly runTool: WorkerRunTool;
    readonly signal?: AbortSignal;
  },
): Promise<WorkerImageToolOutcome> {
  const prompt = typeof params.prompt === "string" ? params.prompt.replace(/\s+/gu, " ").trim() : "";
  if (prompt.length < 4) {
    return { execution: { ok: false, summary: "prompt 는 4자 이상의 게임오버 배경 설명이어야 합니다." } };
  }
  const name = (typeof params.name === "string" ? params.name.trim() : "") || `게임오버 배경: ${prompt.slice(0, 24)}`;
  const fullPrompt = [
    "Create exactly one 16:9 atmospheric Game Over screen background for a 2D pixel-art RPG.",
    "Visual style: rich modern 16-bit/32-bit pixel art illustration harmonizing with pixel-art RPG maps and sprites (unless the prompt explicitly requests another medium).",
    `Scene: ${JSON.stringify(prompt)}.`,
    "Keep the center and lower-center calm and low-contrast so Game Over title and retry menu remain clearly legible. Do not add any text, letters, logos, UI, buttons, borders, or watermarks.",
  ].join("\n\n");

  const generated = await deps.generateImage({
    prompt: fullPrompt,
    purpose: "opening-still",
    ...(deps.signal ? { signal: deps.signal } : {}),
  });
  deps.signal?.throwIfAborted();
  const decodable = checkImageDataUrl(generated.dataUrl);
  if (!decodable.ok) {
    return { execution: { ok: false, summary: `생성된 게임오버 배경이 올바르지 않습니다(${decodable.reason}). 등록하지 않았습니다.` } };
  }

  const resourceId = genId("gen_gameover");
  const reg = deps.runTool(ctx, "upsert_resource", {
    resource: { id: resourceId, name, kind: "backdrop", dataUrl: generated.dataUrl },
  });
  if (!reg.ok) return { execution: reg };

  const attached = deps.runTool(ctx, "set_game_over", { backgroundResourceId: resourceId });
  return {
    resourceId,
    name,
    dataUrl: generated.dataUrl,
    execution: {
      ok: true,
      summary: attached.ok
        ? `게임오버 배경 ${resourceId} 을 생성·등록하고 게임오버 화면에 연결했습니다(${generated.provider} ${generated.model}).`
        : `게임오버 배경 ${resourceId} 을 생성·등록했습니다(${generated.provider} ${generated.model}). set_game_over({backgroundResourceId:'${resourceId}'}) 로 연결하세요.`,
      data: { status: "generated", resourceId, name, attached: attached.ok },
    },
  };
}
