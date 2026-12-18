// 읽기·묻기 동사 — read_specs · room_parts · inspect · restore_event · ask_user · ask_helpers.
import type { PiToolShape } from "@/ai/piAgent/toolAdapter";
import { READABLE_SPEC_KINDS } from "../../prompt/placeSpecs";
import { HAND_INTERIOR_TILESET_ID } from "@/editor/handInterior/builder";
import { createBuildRun } from "../../shared/buildRun";
import { builderFor } from "../../place/builders";
import { summarizeChecks } from "../../judge/machineChecks";
import type { PlaceSpec } from "../../shared/types";
import { HELPER_LIMITS, runHelperJobs, type HelperJob } from "../../shared/helpers";
import { restoreEventFromBefore } from "../../story/restoreEvent";
import { roomParts, tableParts, SHAPE_EXAMPLES } from "../../place/roomParts";
import { effectiveSpec, interiorTilesetFor } from "../../place/interiorCatalog";
import { ROOM_IDEA_RULE, roomIdeasFor } from "../../place/roomIdeas";
import { summarizeMapEntrances } from "../../place/doorHouse";
import { isPassable } from "@/project/collision";
import { pngDataUrl } from "@/ai/dotTextImage";
import type { GameMap, Project } from "@/project/types";
import { text, see, withImages } from "../support";
import type { VerbContext } from "../context";

/** 3×5 비트맵 글꼴(숫자 0–9 및 E/P 배지 — 브라우저·패키징 Electron·Node/Bun 워커 모두에서 DOM/pngjs 없이 좌표 눈금을 굽기 위함). */
const GLYPHS_3X5: Readonly<Record<string, readonly number[]>> = {
  "0": [0b111, 0b101, 0b101, 0b101, 0b111],
  "1": [0b010, 0b110, 0b010, 0b010, 0b111],
  "2": [0b111, 0b001, 0b111, 0b100, 0b111],
  "3": [0b111, 0b001, 0b111, 0b001, 0b111],
  "4": [0b101, 0b101, 0b111, 0b001, 0b001],
  "5": [0b111, 0b100, 0b111, 0b001, 0b111],
  "6": [0b111, 0b100, 0b111, 0b101, 0b111],
  "7": [0b111, 0b001, 0b010, 0b010, 0b010],
  "8": [0b111, 0b101, 0b111, 0b101, 0b111],
  "9": [0b111, 0b101, 0b111, 0b001, 0b111],
  E: [0b111, 0b100, 0b110, 0b100, 0b111],
  P: [0b111, 0b101, 0b111, 0b100, 0b100],
};

function base64ToUint8(b64: string): Uint8Array {
  const bin = atob(b64);
  const out = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) out[i] = bin.charCodeAt(i);
  return out;
}

function uint8ToBase64(bytes: Uint8Array): string {
  let bin = "";
  for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(bin);
}

const PNG_CRC_TABLE = (() => {
  const t = new Uint32Array(256);
  for (let n = 0; n < 256; n++) {
    let c = n;
    for (let k = 0; k < 8; k++) c = (c & 1) ? (0xedb88320 ^ (c >>> 1)) : (c >>> 1);
    t[n] = c >>> 0;
  }
  return t;
})();

function pngChunk(type: string, body: Uint8Array): Uint8Array {
  const out = new Uint8Array(12 + body.length);
  const view = new DataView(out.buffer);
  view.setUint32(0, body.length);
  for (let i = 0; i < 4; i++) out[4 + i] = type.charCodeAt(i);
  out.set(body, 8);
  let crc = 0xffffffff;
  for (let i = 4; i < 8 + body.length; i++) crc = PNG_CRC_TABLE[(crc ^ out[i]!) & 0xff]! ^ (crc >>> 8);
  view.setUint32(8 + body.length, (crc ^ 0xffffffff) >>> 0);
  return out;
}

function paeth(a: number, b: number, c: number): number {
  const p = a + b - c;
  const pa = Math.abs(p - a), pb = Math.abs(p - b), pc = Math.abs(p - c);
  return pa <= pb && pa <= pc ? a : pb <= pc ? b : c;
}

/** 외부 패키지(pngjs)·DOM 없이 Web Streams(DecompressionStream)만으로 8비트 PNG dataURL 을 RGBA 로 복호화한다(패키징된 Electron 워커에서도 100% 동작). */
async function decodePngDataUrl(dataUrl: string): Promise<{ width: number; height: number; data: Uint8ClampedArray } | null> {
  if (!/^data:image\/png;base64,/u.test(dataUrl) || typeof DecompressionStream !== "function") return null;
  const bytes = base64ToUint8(dataUrl.slice(dataUrl.indexOf(",") + 1));
  if (bytes.length < 33 || bytes[0] !== 137 || bytes[1] !== 80 || bytes[2] !== 78 || bytes[3] !== 71) return null;
  const view = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
  let width = 0, height = 0, bitDepth = 0, colorType = 0, interlace = 0;
  const idatParts: Uint8Array[] = [];
  let off = 8;
  while (off + 12 <= bytes.length) {
    const len = view.getUint32(off);
    const type = String.fromCharCode(bytes[off + 4]!, bytes[off + 5]!, bytes[off + 6]!, bytes[off + 7]!);
    const start = off + 8, end = start + len;
    if (end + 4 > bytes.length) break;
    if (type === "IHDR" && len >= 13) {
      width = view.getUint32(start);
      height = view.getUint32(start + 4);
      bitDepth = bytes[start + 8]!;
      colorType = bytes[start + 9]!;
      interlace = bytes[start + 12]!;
    } else if (type === "IDAT") {
      idatParts.push(bytes.subarray(start, end));
    } else if (type === "IEND") {
      break;
    }
    off = end + 4;
  }
  if (!width || !height || bitDepth !== 8 || interlace !== 0) return null;
  const bpp = colorType === 6 ? 4 : colorType === 2 ? 3 : colorType === 4 ? 2 : colorType === 0 ? 1 : 0;
  if (!bpp || idatParts.length === 0) return null;
  const totalIdat = idatParts.reduce((s, p) => s + p.length, 0);
  const idat = new Uint8Array(totalIdat);
  let ioff = 0;
  for (const part of idatParts) { idat.set(part, ioff); ioff += part.length; }
  const inflated = new Uint8Array(await new Response(new Blob([idat]).stream().pipeThrough(new DecompressionStream("deflate"))).arrayBuffer());
  const stride = width * bpp;
  if (inflated.length < height * (1 + stride)) return null;
  const raw = new Uint8Array(height * stride);
  for (let y = 0; y < height; y++) {
    const filter = inflated[y * (1 + stride)]!;
    const srcOff = y * (1 + stride) + 1;
    const dstOff = y * stride;
    for (let x = 0; x < stride; x++) {
      const f = inflated[srcOff + x]!;
      const left = x >= bpp ? raw[dstOff + x - bpp]! : 0;
      const up = y > 0 ? raw[dstOff - stride + x]! : 0;
      const upLeft = y > 0 && x >= bpp ? raw[dstOff - stride + x - bpp]! : 0;
      let val = f;
      if (filter === 1) val = (f + left) & 255;
      else if (filter === 2) val = (f + up) & 255;
      else if (filter === 3) val = (f + ((left + up) >>> 1)) & 255;
      else if (filter === 4) val = (f + paeth(left, up, upLeft)) & 255;
      raw[dstOff + x] = val;
    }
  }
  const rgba = new Uint8ClampedArray(width * height * 4);
  if (colorType === 6) {
    rgba.set(raw);
  } else {
    for (let p = 0, q = 0; p < raw.length; p += bpp, q += 4) {
      if (colorType === 2) { rgba[q] = raw[p]!; rgba[q + 1] = raw[p + 1]!; rgba[q + 2] = raw[p + 2]!; rgba[q + 3] = 255; }
      else if (colorType === 4) { rgba[q] = raw[p]!; rgba[q + 1] = raw[p]!; rgba[q + 2] = raw[p]!; rgba[q + 3] = raw[p + 1]!; }
      else { rgba[q] = raw[p]!; rgba[q + 1] = raw[p]!; rgba[q + 2] = raw[p]!; rgba[q + 3] = 255; }
    }
  }
  return { width, height, data: rgba };
}

/** 외부 패키지 없이 CompressionStream("deflate") 로 압축 PNG dataURL 을 만든다(미지원 환경은 dotTextImage 의 무압축 PNG 폴백). */
async function encodePngDataUrl(width: number, height: number, rgba: Uint8ClampedArray): Promise<string> {
  if (typeof CompressionStream !== "function") return pngDataUrl(width, height, rgba);
  const stride = 1 + width * 4;
  const raw = new Uint8Array(stride * height);
  for (let y = 0; y < height; y++) raw.set(rgba.subarray(y * width * 4, (y + 1) * width * 4), y * stride + 1);
  const compressed = new Uint8Array(await new Response(new Blob([raw]).stream().pipeThrough(new CompressionStream("deflate"))).arrayBuffer());
  const ihdr = new Uint8Array(13);
  const hv = new DataView(ihdr.buffer);
  hv.setUint32(0, width); hv.setUint32(4, height);
  ihdr[8] = 8; ihdr[9] = 6;
  const parts = [new Uint8Array([137, 80, 78, 71, 13, 10, 26, 10]), pngChunk("IHDR", ihdr), pngChunk("IDAT", compressed), pngChunk("IEND", new Uint8Array())];
  const png = new Uint8Array(parts.reduce((s, p) => s + p.length, 0));
  let off = 0;
  for (const part of parts) { png.set(part, off); off += part.length; }
  return `data:image/png;base64,${uint8ToBase64(png)}`;
}

/** 1x 맵 PNG 위에 5칸 좌표 눈금 · 통행불가 틴트 · 기존 출입구(E)/NPC(P) 박스 오버레이를 그린다(패키징 Electron·Node/Bun 워커·브라우저 공용, 외부 패키지 0). */
async function annotateInspectGrid(dataUrl: string, project: Project, map: GameMap): Promise<string> {
  try {
    const src = await decodePngDataUrl(dataUrl);
    if (!src || !src.width || !src.height) return dataUrl;
    const tileW = src.width / Math.max(1, map.width);
    const tileH = src.height / Math.max(1, map.height);
    const hasTopPad = tileW >= 1 && src.height > Math.round(map.height * tileW) + 1;
    const scale = src.width * 2 <= 1400 && src.height * 2 <= 1400 ? 2 : 1;
    const cellW = tileW * scale;
    const cellH = (hasTopPad ? tileW : tileH) * scale;
    const margin = 18;
    const topPad = hasTopPad ? Math.max(0, src.height - map.height * tileW) * scale : 0;
    const outW = margin + src.width * scale;
    const outH = margin + src.height * scale;
    const cellX = (x: number): number => margin + Math.round(x * cellW);
    const cellY = (y: number): number => margin + Math.round(topPad + y * cellH);
    const out = new Uint8ClampedArray(outW * outH * 4);

    // 1) 배경(#16181f) 채우기
    for (let i = 0; i < out.length; i += 4) {
      out[i] = 22; out[i + 1] = 24; out[i + 2] = 31; out[i + 3] = 255;
    }

    // 2) 원본 맵 이미지를 최근접 이웃(pixel-crisp)으로 복사
    for (let sy = 0; sy < src.height; sy++) {
      for (let sx = 0; sx < src.width; sx++) {
        const si = (sy * src.width + sx) * 4;
        const r = src.data[si]!, g = src.data[si + 1]!, b = src.data[si + 2]!, a = src.data[si + 3]!;
        for (let dy = 0; dy < scale; dy++) {
          const oy = margin + sy * scale + dy;
          for (let dx = 0; dx < scale; dx++) {
            const ox = margin + sx * scale + dx;
            const oi = (oy * outW + ox) * 4;
            if (a === 255) {
              out[oi] = r; out[oi + 1] = g; out[oi + 2] = b; out[oi + 3] = 255;
            } else if (a > 0) {
              const fa = a / 255, inv = 1 - fa;
              out[oi] = Math.round(r * fa + out[oi]! * inv);
              out[oi + 1] = Math.round(g * fa + out[oi + 1]! * inv);
              out[oi + 2] = Math.round(b * fa + out[oi + 2]! * inv);
              out[oi + 3] = 255;
            }
          }
        }
      }
    }

    const blend = (x: number, y: number, r: number, g: number, b: number, alpha: number): void => {
      if (x < 0 || y < 0 || x >= outW || y >= outH) return;
      const i = (y * outW + x) * 4;
      const inv = 1 - alpha;
      out[i] = Math.round(r * alpha + out[i]! * inv);
      out[i + 1] = Math.round(g * alpha + out[i + 1]! * inv);
      out[i + 2] = Math.round(b * alpha + out[i + 2]! * inv);
      out[i + 3] = 255;
    };
    const fillRect = (x0: number, y0: number, w: number, h: number, r: number, g: number, b: number, alpha: number): void => {
      const x1 = Math.min(outW, x0 + w), y1 = Math.min(outH, y0 + h);
      for (let y = Math.max(0, y0); y < y1; y++) {
        for (let x = Math.max(0, x0); x < x1; x++) blend(x, y, r, g, b, alpha);
      }
    };
    const strokeRect = (x0: number, y0: number, w: number, h: number, thick: number, r: number, g: number, b: number): void => {
      fillRect(x0, y0, w, thick, r, g, b, 1);
      fillRect(x0, y0 + h - thick, w, thick, r, g, b, 1);
      fillRect(x0, y0, thick, h, r, g, b, 1);
      fillRect(x0 + w - thick, y0, thick, h, r, g, b, 1);
    };
    const drawText = (str: string, x0: number, y0: number, r: number, g: number, b: number, px = 2): void => {
      let cx = x0;
      for (const ch of str) {
        const rows = GLYPHS_3X5[ch];
        if (!rows) { cx += 3 * px; continue; }
        for (let ry = 0; ry < 5; ry++) {
          const bits = rows[ry]!;
          for (let rx = 0; rx < 3; rx++) {
            if ((bits >> (2 - rx)) & 1) fillRect(cx + rx * px, y0 + ry * px, px, px, r, g, b, 1);
          }
        }
        cx += 4 * px;
      }
    };

    // 3) 통행 불가 칸 옅은 붉은 음영(문·벽·나무와 통행 바닥을 시각적으로 구분)
    for (let y = 0; y < map.height; y++) {
      const y0 = cellY(y), h = Math.max(1, cellY(y + 1) - y0);
      for (let x = 0; x < map.width; x++) {
        if (!isPassable(project, map, x, y)) {
          const x0 = cellX(x), w = Math.max(1, cellX(x + 1) - x0);
          fillRect(x0, y0, w, h, 255, 45, 45, 0.18);
        }
      }
    }

    // 4) 1칸 미세 눈금 + 5칸 주 눈금 + 좌표 숫자
    const topGridY = margin + Math.round(topPad);
    for (let x = 0; x <= map.width; x++) {
      const major = x % 5 === 0 && x < map.width;
      if (!major && cellW < 6 && x < map.width) continue;
      const gx = cellX(x);
      fillRect(gx, major ? margin : topGridY, 1, outH - (major ? margin : topGridY), 255, 255, 255, major ? 0.45 : 0.12);
      if (major) drawText(String(x), gx + 2, 4, 230, 235, 245, x >= 100 ? 1 : 2);
    }
    for (let y = 0; y <= map.height; y++) {
      const major = y % 5 === 0 && y < map.height;
      if (!major && cellH < 6 && y < map.height) continue;
      const gy = cellY(y);
      fillRect(margin, gy, outW - margin, 1, 255, 255, 255, major ? 0.45 : 0.12);
      if (major) drawText(String(y), 2, gy + 2, 230, 235, 245, y >= 100 ? 1 : 2);
    }

    // 5) 기존 이동 이벤트(파랑 E) · NPC/기타 이벤트(노랑 P) 표시
    for (const ev of map.events ?? []) {
      const isTr = JSON.stringify(ev.pages ?? ev.commands ?? []).includes('"kind":"transfer"');
      const px = cellX(ev.x), py = cellY(ev.y);
      const pw = Math.max(4, cellX(ev.x + 1) - px - 2), ph = Math.max(4, cellY(ev.y + 1) - py - 2);
      const [cr, cg, cb] = isTr ? [59, 130, 246] : [250, 204, 21];
      strokeRect(px + 1, py + 1, pw, ph, 2, cr, cg, cb);
      const bx = px, by = Math.max(margin, py - 11);
      fillRect(bx, by, 10, 11, cr, cg, cb, 1);
      drawText(isTr ? "E" : "P", bx + 2, by + 1, 11, 13, 18, 2);
    }

    return await encodePngDataUrl(outW, outH, out);
  } catch {
    return dataUrl;
  }
}

/** createV2Tools 에서 뗀 것 — readSpecs · refPictures · roomPartsVerb · inspect · restoreEvent · askUser · askHelpers. (readVerbs) */
export function readVerbs(c: VerbContext) {
  const { env, session, task, showSpecs, withSpecText } = c;
  const readSpecs: PiToolShape = {
    name: "read_specs", label: "장소 카드 읽기", concurrency: "shared",
    description: "Read specs that are not in your prompt. interior = inns, shops, studies, jails, houses inside (with the interior chipset catalog); village; dungeon (also caves); street (modern Japan/Korea streets and houses); people (NPCs); scene (two-choice dialogue scene: romance, confession); world_map (overworld concept). Read the kinds you will build, once, before the first build call of that kind.",
    parameters: { type: "object", properties: { names: { type: "array", items: { type: "string", enum: [...READABLE_SPEC_KINDS, "all"] } } }, required: ["names"], additionalProperties: false },
    async execute(_id, params) {
      const asked = ((params as { names?: unknown })?.names ?? []) as unknown[];
      const kinds = asked.includes("all") ? [...READABLE_SPEC_KINDS] : READABLE_SPEC_KINDS.filter((k) => asked.includes(k));
      if (!kinds.length) return text({ ok: false, summary: `Pass names from: ${READABLE_SPEC_KINDS.join(", ")} (or all).` });
      return withSpecText({ ok: true, summary: `Specs for ${kinds.join(", ")} follow — use them in your build calls.` }, showSpecs(kinds));
    },
  };
  // ───── room_parts: 방을 직접 설계하기 전에 보는 재료(기물 이름표 + 손 견본 배치 요약·그림). 읽기만 한다 ─────
  const refPictures = new Map<string, string>();
  const roomPartsVerb: PiToolShape = {
    name: "room_parts", label: "방 재료 보기", concurrency: "shared",
    description: "Call before designing a hand-pixel interior room yourself (make_place zones[].design). Returns the chipset part labels for that use (id, size, where it goes), floor/wall/rug ids, a summary of sample layouts for the same use, and reference rooms players liked (structure summaries + a 1x picture: several rooms, stairs, side rooms, one big landmark per room). Borrow structure, not the plan — a plan that matches a reference's room count, sizes and positions is sent back. Compose rooms, connections, groups and spots fresh for the request.",
    parameters: { type: "object", properties: { purpose: { type: "string", description: "room use — e.g. 서재 study, 마법사의 서재 wizard's study, 침실 bedroom" }, query: { type: "string", description: "(optional) more part words to look up" } }, required: ["purpose"] },
    async execute(_id, params) {
      const p = params as { purpose: string; query?: string };
      // 글은 가볍게(기본 slim): 기물 40줄·모양 예 하나 — 2026-10-30 서재 시험에서 결과 글 1.2~1.3만 자 뒤 flash 가 도구 호출을 글로 쓰거나 «I'm having a hard time»으로 멈췄다.
      // 더 필요한 기물은 query 로 다시 묻는다.
      const slim = (env.roomPartsText ?? "slim") === "slim";
      // 어느 표로 답하나는 한 규칙(interiorTilesetFor) — 목록 카드·find_pieces·칸 배치 빌더와 같다. v5 가 아닌 표(버들항 …)면 그 표의 낱말만 낸다.
      const table = interiorTilesetFor(env.ctx.project, env.ctx.currentMapId);
      const tableSpec = table && table.id !== HAND_INTERIOR_TILESET_ID ? effectiveSpec(table) : undefined;
      if (table && tableSpec) return text({ ok: true, ...tableParts(table, tableSpec, String(p.purpose ?? ""), p.query, slim ? 40 : 90) });
      const full = roomParts(env.ctx.project, String(p.purpose ?? ""), p.query, undefined, slim ? 40 : 90);
      if (!full) return text({ ok: false, summary: "손 도트 실내 칩셋이 이 프로젝트에 없다" });
      const plans = roomIdeasFor(`${p.purpose ?? ""} ${p.query ?? ""}`, 3, `${String(env.request.projectKey ?? "")}|${session.nonce}`).map((x) => ({ id: x.id, structure: x.idea }));
      const out = slim ? { ...full, references: full.references.slice(0, 2), referenceIds: full.referenceIds.slice(0, 2), shapeExamples: full.shapeExamples.slice(0, 1), more: "Only the 40 part lines that fit this use are shown — call again with words in query to look up more. One shape example as text; the other shapes are in the picture." } : full;
      const result = text({ ok: true, ...out, referenceRooms: plans, how: "One room: zones:[{kind, purpose, design:{shape, corner?, w, h, door, floor, wall, areas?:[{name, purpose, focal, visit}], groups:[{name, area?, at, pos?, rug?, items:[{id, dx?, dy?, count?}]}]}}]. Several rooms (what the reference rooms players liked do — see referenceRooms and the picture): one zone per room, each with id, x, y (rough top-left cell), design (w, h, groups), landmark (one part id from its groups that the room is built around — big multi-cell parts are welcome), optional stairs:\"up\"|\"down\" and role (main · side · corridor); plus connections:[{a, b, type:\"door\"|\"open\"}] and entrance (the southernmost room; the exit is in its south wall). One map can hold several rooms even when the request asks for one place. You choose how many rooms, their sizes, rough positions and connections; the function only snaps neighbours to a one-cell wall, carves the doors and checks reachability, and rejects impossible geometry with a fixed call. Groups are everything placed (the function adds nothing; it fixes only name matching, overlap, chair facing, the aisle in front of doors and reachability). Part coordinates: the floor's top-left is 0,0; hangings use y -2. Wall furniture and hangings stand under the north wall (also under a lowered north wall)." });
      // 그림: 구성 아이디어(사용자가 실내 기준으로 고른 assistant-rooms-2 방 — 동선·초점·묶음만 보고 베끼지 않는다) + 모양 예시(shapeExamples 를 지금 빌더로 지은 것).
      // 옛 사람 견본 그림(견본을 지어 찍은 것)은 더 보여 주지 않는다 — 2026-10-29 감사에서 모델이 그 서재를 그대로 옮겨 방탈출 방이 다 같아졌다.
      // 기본은 한 장으로 합쳐 싣는다(env.roomPartsPictures): 2026-10-30 서재 3d 에서 그림 8장·글 1.3만 자 결과 뒤 Gemini 계열이 짓지 못한 판이 늘었다(인계 handoff-study.md).
      const mode = env.roomPartsPictures ?? "one";
      const panels: { label: string; url: string }[] = [];
      if (mode !== "none" && env.readPublicAsset) for (const idea of roomIdeasFor(`${p.purpose ?? ""} ${p.query ?? ""}`, 3, `${String(env.request.projectKey ?? "")}|${session.nonce}`)) {
        const key = `idea:${idea.id}`;
        let url = refPictures.get(key);
        if (!url) { try { url = await env.readPublicAsset(idea.file); } catch { url = undefined; } if (url) refPictures.set(key, url); }
        if (url) panels.push({ label: `reference room ${idea.id}`, url });
      }
      if (mode !== "none" && env.render && out.tileset === HAND_INTERIOR_TILESET_ID) for (const ex of SHAPE_EXAMPLES) {
        const key = `shape:${ex.shape}`;
        let url = refPictures.get(key);
        if (!url) {
          const scratch = { project: env.ctx.project, currentMapId: env.ctx.currentMapId, assistantRun: true } as typeof env.ctx;
          const sp = { name: `모양 예시 ${ex.ko}`, type: "interior", hints: { newMap: true }, zones: ex.zones.map((z) => ({ ...z })) } as unknown as PlaceSpec;
          const built = builderFor(sp)?.build(createBuildRun(scratch), sp);
          const mapId = built?.ok ? built.mapIds[0] : undefined;
          const m = mapId ? scratch.project.maps[mapId] : undefined;
          if (m && mapId) {
            const keep = env.ctx.project;
            try { env.ctx.project = scratch.project; url = await env.render(mapId, 0, 0, m.width, m.height); } catch { url = undefined; } finally { env.ctx.project = keep; }
            if (url) refPictures.set(key, url);
          }
        }
        if (url) panels.push({ label: `shape ${ex.shape} example (built from shapeExamples)`, url });
      }
      const img = (url: string) => ({ type: "image" as const, mimeType: "image/png", data: url.slice(url.indexOf(",") + 1) });
      if (panels.length && mode === "each") for (const x of panels) { result.content.push({ type: "text", text: `${x.label} (1x):` }); result.content.push(img(x.url)); }
      else if (panels.length && mode === "one") {
        const sheet = env.combinePictures ? await env.combinePictures(panels.map((x) => x.url)).catch(() => undefined) : undefined;
        const first = sheet ?? panels[0]!.url;
        const shown = sheet ? panels : panels.slice(0, 1);
        result.content.push({ type: "text", text: `One picture (1x, ${shown.length} panels from the top left): ${shown.map((x, i) => `${i + 1}) ${x.label}`).join(" / ")}. ${ROOM_IDEA_RULE}` });
        result.content.push(img(first));
      }
      return result;
    },
  };
  const inspect: PiToolShape = {
    name: "inspect", label: "맵 보기", concurrency: "shared",
    description: "Look at one map's 1x picture, machine checks, exact building doors / room exits / edge roads / existing transfers, and event list (no critic). Use it to read real door/exit coordinates before create_transfer_pair or event edits.",
    parameters: { type: "object", properties: { mapId: { type: "string" } } },
    async execute(_id, params) {
      const mapId = (params as { mapId?: string }).mapId ?? env.ctx.currentMapId ?? env.ctx.project.startMapId;
      const map = env.ctx.project.maps[mapId];
      if (!map) return text({ ok: false, summary: `맵 ${mapId} 이 없다` });
      const rawSeen = await see(env, session, task, "content", [mapId], undefined, false);
      const seen = rawSeen.images.length > 0
        ? { ...rawSeen, images: [{ ...rawSeen.images[0]!, dataUrl: await annotateInspectGrid(rawSeen.images[0]!.dataUrl, env.ctx.project, map) }, ...rawSeen.images.slice(1)] }
        : rawSeen;
      const entrances = summarizeMapEntrances(env.ctx.project, map);
      const transferById = new Map((entrances.transfers ?? []).map((t) => [t.id, t]));
      const events = (map.events ?? []).slice(0, 30).map((e) => {
        const tr = transferById.get(e.id);
        const p0 = e.pages?.[0];
        const trig = String((p0?.trigger ?? e.trigger)?.kind ?? "action");
        const tag = tr ? ` [transfer→${tr.toMapName}(${tr.toMapId})@${tr.to[0]},${tr.to[1]}${tr.locked ? " locked" : ""}]`
          : p0?.graphic?.sprite || p0?.graphic?.appearanceId ? ` [${trig}]`
            : ` [${trig}]`;
        return `${e.id} ${e.name ?? ""}(${e.x},${e.y})${tag}`;
      });
      return withImages({ ok: true, map: { id: map.id, name: map.name, tileset: map.tilesetId, size: `${map.width}×${map.height}` }, record: session.placeOf(mapId)?.spec, entrances, machineChecks: summarizeChecks(seen.checks), events }, seen, 1);
    },
  };
  const restoreEvent: PiToolShape = {
    name: "restore_event", label: "이벤트 되살리기", concurrency: "exclusive",
    description: "Restore an event that existed before this request exactly as it was (pages, conditions, switches, art, original lines) — to undo a deletion or overwrite. Do not rewrite it from memory with upsert_event (names and conditions drift). eventId is an id or a name.",
    parameters: { type: "object", properties: { eventId: { type: "string" }, mapId: { type: "string" } }, required: ["eventId"] },
    async execute(_id, params) {
      const p = params as { eventId: string; mapId?: string };
      const result = restoreEventFromBefore(env.request.project, env.ctx.project, String(p.eventId ?? ""), p.mapId);
      if (result.ok) await env.checkpoint("restore_event");
      return text({ ...result, ...(result.ok ? { next: "get_event 로 읽어 확인하고, 보고에는 「요청 전 그대로 되살렸다」고 쓴다." } : {}) });
    },
  };
  const askUser: PiToolShape = {
    name: "ask_user", label: "사용자에게 묻기", concurrency: "shared",
    description: "Ask only when the request truly splits two or more ways and a wrong pick means rebuilding. After calling, do not build; end the turn with the question.",
    parameters: { type: "object", properties: { question: { type: "string" }, choices: { type: "array", items: { type: "string" } } }, required: ["question"] },
    async execute(_id, params) {
      const p = params as { question: string; choices?: string[] };
      // 아직 아무것도 안 바꿨으면 한 번은 되돌려 보낸다 — 「다리가 없어 어디에?」처럼 고칠 수 있는 빈칸은 가장 그럴듯하게 지어 보고하는 편이 낫다(2026-10-24 g2-toll).
      if (!session.askBounced && JSON.stringify(env.ctx.project.maps) === JSON.stringify(env.request.project.maps) && JSON.stringify(env.ctx.project.database) === JSON.stringify(env.request.project.database)) {
        session.askBounced = true;
        return text({ ok: false, summary: "아직 아무것도 짓지 않았다. 요청이 가리키는 자리·물건이 맵에 없으면 묻지 말고 가장 그럴듯한 자리에 만들어(덧그리기·make_place·add_people) 짓고, 보고에 「~가 없어 ~로 정했다」고 쓴다. 그래도 정말 두 갈래로 갈려 잘못 고르면 다시 지어야 하는 경우에만 다시 ask_user 를 부른다." });
      }
      session.questions.push(p.question);
      return text({ ok: true, summary: "질문을 기록했다. 지금 응답 끝에 이 질문(과 고를 거리)을 그대로 쓰고 턴을 끝낸다.", question: p.question, choices: p.choices ?? [] });
    },
  };
  // 잔일 일꾼 — 주 모델이 계획·검수하고, 틀이 정해진 글 일은 잔일 모델(assistantRoles.smol, 예: Flash)이 나눠 한다. 일꾼은 도구가 없다(읽기·쓰기 없음).
  const askHelpers: PiToolShape = {
    name: "ask_helpers", label: "잔일 맡기기", concurrency: "shared",
    description: `Hand short, fixed-format text jobs to a cheap worker model in bulk (${HELPER_LIMITS.parallel} at a time, at most ${HELPER_LIMITS.jobs}). E.g. draft lines for several NPCs, name candidates, item/skill descriptions, summaries of long scripts, polishing speech style. Workers cannot see the project — put the needed characters, scenes and speech style in context. With fields (+count) it checks and returns JSON with those keys. Results are drafts: check them and put them in yourself with write tools (add_people, add_event, upsert_* etc.). Do not hand off building or fixing maps and events, or anything that needs judgment.`,
    parameters: { type: "object", properties: { jobs: { type: "array", maxItems: HELPER_LIMITS.jobs, items: { type: "object", properties: {
      id: { type: "string", description: "name to tell results apart (e.g. npc_baker)" },
      task: { type: "string", description: "the job in one or two sentences" },
      context: { type: "string", description: "material the worker sees (character notes, scene, speech examples). It cannot see the project, so put everything needed here" },
      fields: { type: "array", items: { type: "string" }, description: "keys to receive as JSON (e.g. [\"speaker\",\"line\"])" },
      count: { type: "integer", description: "how many fields-shaped objects to receive (as an array)" },
    }, required: ["task"] } } }, required: ["jobs"] },
    async execute(_id, params, signal) {
      const jobs = ((params as { jobs?: HelperJob[] }).jobs ?? []).filter(Boolean);
      if (!jobs.length) return text({ ok: false, summary: "jobs 가 비었다" });
      const smol = env.request.assistantRoles?.smol;
      const usable = smol && smol !== "off" && env.roleChat && (smol.provider.startsWith("local-cli:") || env.keyedProviders?.has(smol.provider));
      const chat = usable ? (messages: readonly unknown[], s?: AbortSignal) => env.roleChat!(smol, messages, s) : env.sideChat;
      const model = usable ? `${smol.provider}/${smol.model}` : "주 모델(잔일 칸이 비었거나 그 계정 키가 없음)";
      env.emit({ type: "execution_status", name: "v2.helpers", ok: true, summary: `잔일 ${Math.min(jobs.length, HELPER_LIMITS.jobs)}개를 일꾼(${model})에게 맡기는 중` });
      const results = await runHelperJobs(jobs, chat, signal ?? env.signal);
      const failed = results.filter((r) => !r.ok).length;
      env.emit({ type: "execution_status", name: "v2.helpers", ok: failed === 0, summary: `잔일 ${results.length}개 끝(실패 ${failed}) · ${model}`, data: { model, jobs: results.map((r) => ({ id: r.id, ok: r.ok, ms: r.ms, ...(r.problem ? { problem: r.problem } : {}) })) } });
      return text({ ok: failed < results.length, summary: `잔일 ${results.length}개 중 ${results.length - failed}개 받음${jobs.length > HELPER_LIMITS.jobs ? ` (앞 ${HELPER_LIMITS.jobs}개만)` : ""}`, model, results, next: "초안이다 — 맞는지 보고 쓰기 도구로 직접 넣는다. 실패한 일은 고쳐 다시 맡기거나 직접 쓴다." });
    },
  };
  return { readSpecs, roomPartsVerb, inspect, restoreEvent, askUser, askHelpers };
}
