// 그림 동사 — generate_art(타이틀·엔딩·오프닝·컷신 CG·게임오버·전투 배경).
import type { PiToolShape } from "@/ai/piAgent/toolAdapter";
import type { ImageReference } from "@/ai/imageReferences";
import { checkImageDataUrl } from "../../judge/imageCheck";
import { resolveOpeningStageSize } from "@/editor/tools/openingStageAdapt";
import { text } from "../support";
import type { VerbContext } from "../context";

export type GenerateArtTarget = "title" | "ending" | "opening" | "cg" | "gameOver" | "battleBackdrop";
const ART_TARGETS: readonly GenerateArtTarget[] = ["title", "ending", "opening", "cg", "gameOver", "battleBackdrop"];

const DEFAULT_PIXEL_GAME_ART_STYLE =
  "rich modern 16-bit/32-bit pixel art key illustration (SNES/GBA/Sea of Stars/Eastward/Katana Zero craft): crisp intentional pixel clusters, tactile dithered atmospheric lighting, expressive silhouettes, and a cohesive palette that harmonizes seamlessly with 16px pixel-art RPG maps and sprites. Avoid photographic rendering, smooth 3D/airbrushed painting, and blurry plastic gradients.";

function aspectLabelFor(width: number, height: number): string {
  const ratio = width / Math.max(1, height);
  if (Math.abs(ratio - 4 / 3) < 0.08) return "4:3";
  if (Math.abs(ratio - 16 / 9) < 0.1) return "16:9";
  if (Math.abs(ratio - 1) < 0.08) return "1:1";
  if (ratio < 0.8) return "9:16 vertical";
  return `${width}:${height}`;
}

function parseDataUrlRef(dataUrl: string | undefined): ImageReference | undefined {
  if (!dataUrl) return undefined;
  const m = /^data:(image\/(?:png|jpeg|webp));base64,([A-Za-z0-9+/=]+)$/u.exec(dataUrl);
  return m ? { mimeType: m[1] as ImageReference["mimeType"], data: m[2]! } : undefined;
}

/** createV2Tools 에서 뗀 것 — generateArtVerb. (artVerbs) */
export function artVerbs(c: VerbContext) {
  const { env, session, run } = c;
  /**
   * generate_art — 타이틀·엔딩·오프닝·컷신 CG·게임오버·전투 배경 그림을 이미지 모델로 만들어 등록·연결한다.
   * 생성기가 이 실행에 없거나 던지면 그 사실(오류)을 session.artAttempts 에 남기고 실패로 돌려준다 — 끝맺음 관문이 그 기록이 있으면 맵 화면 그림을 받아 준다.
   */
  const generateArtVerb: PiToolShape = {
    name: "generate_art", label: "게임 원화·CG·배경 그림 만들기", concurrency: "exclusive",
    description: "Generate bespoke key-art or scene illustration with the image model and register/attach it: title screen (target:'title'), opening CG (target:'opening', returns resourceId for compose_opening), ending background (target:'ending'), event/cutscene/flashback CG (target:'cg', registered as picture for show-picture/cutscene events), game-over background (target:'gameOver', auto-attached via set_game_over), or side-view battle backdrop (target:'battleBackdrop', auto-attached to troopId and/or mapId). DEFAULT STYLE IS PIXEL ART harmonizing with pixel-art RPG maps and sprites; omit style or pass a genre-matched pixel-art style unless the user explicitly asks for another medium. Pass referenceResourceId from an earlier generated CG to keep art style and palette consistent. Never use for 16px map tiles, walk chips, or enemy sprites. No text or letters in the picture.",
    parameters: { type: "object", properties: {
      target: { type: "string", enum: [...ART_TARGETS], description: "title | opening | ending | cg (cutscene/event illustration) | gameOver | battleBackdrop (side-view battle background)" },
      prompt: { type: "string", description: "the scene of THIS game's story, 1-2 sentences matching this game's exact genre and setting; no text, logos or borders" },
      name: { type: "string", description: "optional short readable display name for the registered resource (e.g. '비 오는 종탑 회상 CG', '폐성당 보스 전투 배경')" },
      style: { type: "string", description: "optional visual style; defaults to high-craft 16-bit/32-bit pixel art harmonizing with the pixel-art game (e.g. 'rainy noir 32-bit pixel art', 'warm 16-bit JRPG pixel art', 'moody dark-fantasy 16-bit pixel art'). Only pass a non-pixel medium (anime cel, watercolor, oil, ink wash) when the user explicitly asked for it." },
      referenceResourceId: { type: "string", description: "optional resourceId of an earlier generated CG in this project to match its exact art style, pixel density, lighting, and palette" },
      endingId: { type: "string", description: "ending target only: the ending id (default: every ending without its own picture)" },
      mapId: { type: "string", description: "battleBackdrop target: source/destination map id (reads map visual reference when available and sets map battleBackground when troopId is omitted or attachToMap is true)" },
      troopId: { type: "string", description: "battleBackdrop target: troop id to attach previewBackgroundResourceId to" },
    }, required: ["target", "prompt"] },
    async execute(_id, params, signal) {
      const p = params as {
        target?: string;
        prompt?: string;
        name?: string;
        style?: string;
        referenceResourceId?: string;
        endingId?: string;
        mapId?: string;
        troopId?: string;
      };
      const target: GenerateArtTarget = ART_TARGETS.includes(p.target as GenerateArtTarget) ? (p.target as GenerateArtTarget) : "title";
      const prompt = String(p.prompt ?? "").replace(/\s+/gu, " ").trim();
      const customName = typeof p.name === "string" ? p.name.replace(/\s+/gu, " ").trim().slice(0, 80) : "";
      const style = typeof p.style === "string" ? p.style.replace(/\s+/gu, " ").trim() : "";
      const refId = typeof p.referenceResourceId === "string" ? p.referenceResourceId.trim() : "";
      const mapId = typeof p.mapId === "string" ? p.mapId.trim() : "";
      const troopId = typeof p.troopId === "string" ? p.troopId.trim() : "";
      if (prompt.length < 8) return text({ ok: false, summary: "prompt must describe the scene in at least a sentence" });
      if (!env.generateImage) {
        session.artAttempts.set(target, { status: "unavailable", error: "image generation is not available in this run" });
        if (target === "opening") {
          return text({ ok: false, summary: "Picture generation is unavailable in this run — recorded. Finish the opening without generated CG via recommend_opening_engine → compose_3d_opening (hd2d-diorama / voxel-baked-ao / ps1-retro-3d / pixelated-3d), compose_opening (2D 60-technique / custom vector layers / map-tour / editorial title-card), make_opening_storybook, or author_opening_stage." });
        }
        if (target === "cg" || target === "gameOver" || target === "battleBackdrop") {
          return text({ ok: false, summary: `Picture generation is unavailable in this run — recorded. Proceed without generated ${target} art and note in the report that image generation was unavailable.` });
        }
        return text({ ok: false, summary: `Picture generation is unavailable in this run — recorded. A map-view ${target} picture is then accepted; say in the final report that the picture could not be generated.` });
      }
      const referenceImages: ImageReference[] = [];
      if (refId) {
        const ref = parseDataUrlRef(env.ctx.project.assets.uploaded?.[refId]?.dataUrl);
        if (ref) referenceImages.push(ref);
      }
      // battleBackdrop + mapId: 맵 실제 화면을 참고 그림으로 붙여 팔레트·조명·장소를 맞춘다.
      const sourceMap = mapId ? env.ctx.project.maps[mapId] : undefined;
      if (target === "battleBackdrop" && sourceMap && env.render && referenceImages.length < 2) {
        try {
          const rendered = await env.render(sourceMap.id, 0, 0, Math.min(24, sourceMap.width), Math.min(16, sourceMap.height));
          const mapRef = parseDataUrlRef(rendered);
          if (mapRef) referenceImages.push(mapRef);
        } catch { /* 참고 맵 렌더 실패 시 텍스트 프롬프트만으로 진행 */ }
      }
      const stageSize = resolveOpeningStageSize(env.ctx.project);
      const aspect = target === "battleBackdrop" ? "16:9" : aspectLabelFor(stageSize.width, stageSize.height);
      const styleLine = style
        ? `Visual style & art direction: ${JSON.stringify(style)}.`
        : `Visual style & art direction: ${DEFAULT_PIXEL_GAME_ART_STYLE}`;
      const continuityLine = refId && referenceImages.length
        ? "Match the exact art style, pixel/line craft, character/environment proportions, and color grading of the attached reference image, while depicting a NEW scene and camera angle described below."
        : "";
      const full = target === "opening"
        ? [
          `Create exactly one ${aspect} cinematic key-art still for the opening sequence of a 2D pixel-art RPG.`,
          styleLine,
          ...(continuityLine ? [continuityLine] : []),
          `Scene (this game's own story): ${JSON.stringify(prompt)}.`,
          "Keep the lower 15% calm and uncluttered so a subtitle caption stays readable. Do not add any text, letters, logos, titles, watermarks, menus, buttons, borders or letterboxing.",
        ].join("\n\n")
        : target === "cg"
          ? [
            `Create exactly one ${aspect} dramatic story event CG illustration for a key cutscene or flashback in a 2D pixel-art RPG.`,
            styleLine,
            ...(continuityLine ? [continuityLine] : []),
            `Scene (this game's own story): ${JSON.stringify(prompt)}.`,
            "Compose with expressive focal framing and keep the bottom 20% calm so a dialogue box can sit cleanly over it. Do not add any text, letters, speech bubbles, logos, UI, watermarks, borders or letterboxing.",
          ].join("\n\n")
          : target === "gameOver"
            ? [
              `Create exactly one ${aspect} atmospheric Game Over screen background for a 2D pixel-art RPG.`,
              styleLine,
              ...(continuityLine ? [continuityLine] : []),
              `Scene (this game's mood on defeat): ${JSON.stringify(prompt)}.`,
              "Keep the center and lower-center calm and low-contrast so the Game Over title and retry menu stay highly legible. Do not add any text, letters, logos, UI, buttons, borders or watermarks.",
            ].join("\n\n")
            : target === "battleBackdrop"
              ? [
                "Create exactly one 16:9 side-view JRPG battle background (battleback) like classic SNES Final Fantasy VI / Chrono Trigger / RPG Maker 2003 battle backgrounds.",
                styleLine,
                ...(sourceMap && referenceImages.length ? [`The attached map image shows the exact top-down location (${JSON.stringify(sourceMap.name)}). Read its architecture, walls, floor material, lighting, and color palette, then REDRAW THE SAME PLACE seen from the side at eye level (NOT top-down).`] : []),
                `Battle location & mood: ${JSON.stringify(prompt)}.`,
                "Composition: keep walls, landmarks, sky, and distinctive scenery in the UPPER HALF. The LOWER 45% MUST be an open, flat, uncluttered matte floor or ground plane where battle sprites stand (no furniture, pillars, holes, glossy reflections, or strong patterns on the lower floor).",
                "Forbidden: NO characters, people, silhouettes, animals, or monsters. NO text, letters, numbers, logos, UI, borders, or watermarks.",
              ].join("\n\n")
              : [
                `Create exactly one ${aspect} key-art background for the ${target === "title" ? "title screen" : "ending screen"} of a 2D pixel-art RPG.`,
                styleLine,
                ...(continuityLine ? [continuityLine] : []),
                `Scene (this game's own story): ${JSON.stringify(prompt)}.`,
                "Keep the left third calm so a menu or credits stay readable. Do not add any text, letters, logos, titles, watermarks, menus, buttons, borders or letterboxing.",
              ].join("\n\n");
      let image: Awaited<ReturnType<NonNullable<typeof env.generateImage>>>;
      try { image = await env.generateImage({ prompt: full, ...(referenceImages.length ? { referenceImages } : {}), ...(signal ? { signal } : {}) }); }
      catch (error) {
        const message = error instanceof Error ? error.message : String(error);
        const prior = session.artAttempts.get(target);
        // 한 번 성공한 그림은 뒤의 실패가 지우지 않는다(ok 가 이긴다). 일시 오류 한 번으로 문이 열리지 않게 같은 대상에서 두 번 실패해야 «실패 기록»이다.
        const failures = (prior?.failures ?? 0) + 1;
        if (prior?.status !== "ok") session.artAttempts.set(target, { status: "failed", error: message.slice(0, 300), failures });
        if (target === "opening") {
          return text({ ok: false, summary: `Opening CG generation failed (${failures}/2 recorded): ${message.slice(0, 200)}. Finish cleanly via recommend_opening_engine → compose_3d_opening (hd2d-diorama / voxel-baked-ao / ps1-retro-3d / pixelated-3d), compose_opening (2D 60-technique / custom vector layers / map-tour), make_opening_storybook, or author_opening_stage without stalling.` });
        }
        if (target === "cg" || target === "gameOver" || target === "battleBackdrop") {
          return text({ ok: false, summary: `${target} art generation failed (${failures}/2 recorded): ${message.slice(0, 200)}. Try once more with a simpler scene prompt or fall back cleanly without stalling.` });
        }
        return text({ ok: false, summary: `Picture generation failed (${failures}/2 recorded): ${message.slice(0, 200)}. Try again once with a different prompt; after two recorded failures a map-view ${target} picture is accepted — say so in the final report.` });
      }
      // 제공자가 돌려준 그림이 «끝까지 온 파일» 인지 본다 — 잘린 JPEG·깨진 base64 를 등록하면 타이틀이 검은 칸인데 관문은 그림이 있다고 본다(리드 2026-11-09).
      const decodable = checkImageDataUrl(image.dataUrl);
      if (!decodable.ok) {
        const prior = session.artAttempts.get(target);
        const failures = (prior?.failures ?? 0) + 1;
        if (prior?.status !== "ok") session.artAttempts.set(target, { status: "failed", error: `undecodable image: ${decodable.reason}`.slice(0, 300), failures });
        if (target === "opening") {
          return text({ ok: false, summary: `The generated opening CG is not a valid image (${decodable.reason}) — it was NOT registered. Fall back via recommend_opening_engine → compose_3d_opening (hd2d-diorama / voxel-baked-ao / ps1-retro-3d / pixelated-3d), compose_opening (2D 60-technique / custom layers / map-tour), make_opening_storybook, or author_opening_stage.` });
        }
        if (target === "cg" || target === "gameOver" || target === "battleBackdrop") {
          return text({ ok: false, summary: `The generated ${target} image is not a valid image (${decodable.reason}) — it was NOT registered (${failures}/2 recorded).` });
        }
        return text({ ok: false, summary: `The generated picture is not a valid image (${decodable.reason}) — it was NOT registered (${failures}/2 recorded). Try again once with a different prompt; after two recorded failures a map-view ${target} picture is accepted — say so in the final report.` });
      }
      const slug = target === "gameOver" ? "gameover" : target === "battleBackdrop" ? "battle-bg" : target;
      const resourceId = `gen-${slug}-${Date.now().toString(36)}-${Math.random().toString(36).slice(2, 6)}`;
      const defaultLabels: Record<GenerateArtTarget, string> = {
        title: "Title art",
        ending: "Ending art",
        opening: "Opening art",
        cg: "Event CG",
        gameOver: "Game Over art",
        battleBackdrop: sourceMap ? `Battle backdrop · ${sourceMap.name}` : "Battle backdrop",
      };
      const resourceKind = target === "title" ? "title" : target === "cg" ? "picture" : "backdrop";
      const reg = run.call("upsert_resource", { resource: { id: resourceId, name: customName || defaultLabels[target], kind: resourceKind, dataUrl: image.dataUrl } });
      if (!reg.ok) { session.artAttempts.set(target, { status: "failed", error: String(reg.summary).slice(0, 300) }); return text({ ok: false, summary: `The picture was made but could not be registered: ${reg.summary}` }); }
      const attached: string[] = [];
      if (target === "title") {
        const set = run.call("set_title_screen", { backgroundResourceId: resourceId, backgroundFit: "cover", backgroundRendering: "smooth" });
        if (!set.ok) return text({ ok: false, summary: `The title picture was registered but not set: ${set.summary}` });
        attached.push("titleScreen");
      } else if (target === "ending") {
        const wanted = p.endingId ? [p.endingId] : (env.ctx.project.endings ?? []).map((e) => e.id);
        if (!wanted.length) return text({ ok: false, summary: "No ending is defined yet — define the ending first (define_ending), then generate its picture." });
        for (const eid of wanted) {
          const ending = (env.ctx.project.endings ?? []).find((e) => e.id === eid);
          if (!ending) return text({ ok: false, summary: `No ending ${eid}` });
          const wrote = run.call("define_ending", { id: ending.id, name: ending.name, presentation: { ...(ending.presentation ?? {}), backgroundResourceId: resourceId } });
          if (!wrote.ok) return text({ ok: false, summary: `Could not set the ending picture: ${wrote.summary}` });
          attached.push(`ending:${ending.id}`);
        }
      } else if (target === "gameOver") {
        const set = run.call("set_game_over", { backgroundResourceId: resourceId });
        if (!set.ok) return text({ ok: false, summary: `The game-over picture was registered (${resourceId}) but could not be attached: ${set.summary}` });
        attached.push("gameOver");
      } else if (target === "battleBackdrop") {
        if (troopId) {
          const troop = env.ctx.project.database.troops.find((t) => t.id === troopId);
          if (!troop) return text({ ok: false, summary: `Battle backdrop was registered (${resourceId}), but troop ${troopId} was not found.` });
          const wrote = run.call("upsert_troop", { troop: { id: troop.id, previewBackgroundResourceId: resourceId } });
          if (!wrote.ok) return text({ ok: false, summary: `Battle backdrop was registered (${resourceId}) but not attached to troop ${troopId}: ${wrote.summary}` });
          attached.push(`troop:${troopId}`);
        }
        if (mapId && env.ctx.project.maps[mapId]) {
          const currentBg = env.ctx.project.maps[mapId]!.battleBackground;
          const isDefaultBg = !currentBg || currentBg.startsWith("battle-scenery-");
          if (!troopId || isDefaultBg) {
            const set = run.call("set_map_properties", { mapId, battleBackground: resourceId });
            if (set.ok) attached.push(`map:${mapId}`);
            else if (!troopId) return text({ ok: false, summary: `Battle backdrop was registered (${resourceId}) but not attached to map ${mapId}: ${set.summary}` });
          }
        }
      }
      session.artAttempts.set(target, { status: "ok" });
      await env.checkpoint("generate_art");
      if (target === "opening") {
        return text({ ok: true, summary: `Opening key-art CG generated (${image.provider} ${image.model}) and registered as ${resourceId}. Attach it in your chosen paradigm — compose_opening (any of the 60 motion templates, editorial OP, or template:'custom', not just key-cg), compose_3d_opening{spec:{engine:'depth-mesh-25d', ...}}, or make_opening_storybook. Pass referenceResourceId:'${resourceId}' on next generate_art{target:'opening'} calls to keep the exact same art style and palette.`, data: { resourceId } });
      }
      if (target === "cg") {
        return text({ ok: true, summary: `Event CG generated (${image.provider} ${image.model}) and registered as ${resourceId} (kind:'picture'). Display it in an event or cutscene with a picture command ({ kind:'picture', action:'show', pictureId:1, resourceId:'${resourceId}', x:0, y:0, opacity:255 }) and erase it afterwards ({ kind:'picture', action:'erase', pictureId:1 }). Pass referenceResourceId:'${resourceId}' for visual continuity in follow-up CGs.`, data: { resourceId } });
      }
      if (target === "battleBackdrop") {
        const where = attached.length ? ` and attached to ${attached.join(", ")}` : " — attach via upsert_troop{previewBackgroundResourceId} or set_map_properties{battleBackground}";
        return text({ ok: true, summary: `Side-view battle backdrop generated (${image.provider} ${image.model}), registered as ${resourceId}${where}.`, data: { resourceId, attached } });
      }
      return text({ ok: true, summary: `The ${target} picture is generated (${image.provider} ${image.model}) and set (${resourceId}).`, data: { resourceId, attached } });
    },
  };
  return { generateArtVerb };
}
