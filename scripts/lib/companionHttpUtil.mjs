import { gunzipSync } from "node:zlib";

/**
 * 받은(압축된) 몸통 상한. 풀어낸 상한(maxOutputLength)·워커 상한(oh-my-pi-worker MAX_BODY_BYTES)과 같다.
 * 예전 64MiB(2026-09-28) → 256MiB(2026-12-15 20월드 번들 타일셋 204MB가 heavyBlobs 이중 이스케이프로 281.5MB가 되어
 * gunzipSync ERR_BUFFER_TOO_LARGE 로 실패). 타일셋은 이제 bundledTilesetDiff(~1~2.5MB)로 보내지만, 대형 커스텀 에셋
 * 프로젝트를 위해 V8 문자열 상한(512MiB) 아래 여유치인 500MiB 로 올리고 초과 시 413 을 돌려준다.
 */
export const MAX_REQUEST_BYTES = 500 * 1024 * 1024;

export async function readRequestJson(req, options = {}) {
  if (req.method === "GET" || req.method === "OPTIONS") return {};
  const maxBytes = typeof options.maxBytes === "number" && options.maxBytes > 0 ? options.maxBytes : MAX_REQUEST_BYTES;
  const encoding = req.headers?.["content-encoding"] ?? "identity";
  if (encoding !== "identity" && encoding !== "gzip") throw new Error("Unsupported request content encoding");
  const chunks = [];
  let size = 0;
  for await (const chunk of req) {
    size += chunk.length;
    if (size > maxBytes) throw Object.assign(new Error("Request body is too large"), { status: 413 });
    chunks.push(Buffer.isBuffer(chunk) ? chunk : Buffer.from(chunk));
  }
  const wire = Buffer.concat(chunks);
  // Bound decompression independently of the compressed cap, and surface overflows as 413 instead of raw ERR_BUFFER_TOO_LARGE 500.
  let decoded;
  if (encoding === "gzip") {
    try {
      decoded = gunzipSync(wire, { maxOutputLength: maxBytes });
    } catch (error) {
      if (error && typeof error === "object" && error.code === "ERR_BUFFER_TOO_LARGE") {
        throw Object.assign(new Error(`Request body is too large after decompression (limit ${Math.round(maxBytes / (1024 * 1024))}MiB)`), { status: 413 });
      }
      throw error;
    }
  } else {
    decoded = wire;
  }
  const raw = decoded.toString("utf8") || "{}";
  return JSON.parse(raw);
}

export function writeCompanionResult(res, result, extraHeaders = {}) {
  if (result.stream && result.ndjson) {
    // Pi 에이전트 진행 스트림 — 워커 본문을 줄 단위로 그대로 흘린다(모아서 보내면 진행 표시가 죽는다).
    res.writeHead(200, {
      "Content-Type": "application/x-ndjson; charset=utf-8",
      "Cache-Control": "no-cache",
      Connection: "keep-alive",
      ...(result.headers ?? {}),
      ...extraHeaders,
    });
    pipeWebStream(result.ndjson, res);
    return;
  }
  if (result.stream) {
    res.writeHead(200, {
      "Content-Type": "text/event-stream; charset=utf-8",
      "Cache-Control": "no-cache",
      Connection: "keep-alive",
      ...extraHeaders,
    });
    for (const chunk of result.chunks ?? []) res.write(`data: ${JSON.stringify(chunk)}\n\n`);
    res.end("data: [DONE]\n\n");
    return;
  }
  const headers = {
    "Content-Type": "application/json; charset=utf-8",
    ...extraHeaders,
  };
  if (result.status === 204) {
    res.writeHead(204, extraHeaders);
    res.end();
    return;
  }
  if (result.status === 302 && result.headers?.Location) {
    res.writeHead(302, { Location: result.headers.Location, ...extraHeaders });
    res.end();
    return;
  }
  res.writeHead(result.status ?? 200, headers);
  res.end(JSON.stringify(result.body ?? {}));
}

async function pipeWebStream(readable, res) {
  const reader = readable.getReader();
  // 브라우저가 끊으면 이 리더만 취소한다. 실행 기록 스트림(piRunRelay)이면 실행 자체는 계속되고, 브라우저가 이어 받는다.
  res.on("close", () => { if (!res.writableFinished) void reader.cancel().catch(() => undefined); });
  try {
    for (;;) {
      const { value, done } = await reader.read();
      if (done) break;
      if (value && !res.destroyed) res.write(Buffer.from(value));
    }
  } catch (error) {
    if (!res.destroyed) res.write(`${JSON.stringify({ type: "error", message: error instanceof Error ? error.message : String(error) })}\n`);
  } finally {
    res.end();
  }
}
