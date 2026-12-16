import { sharedContentMiddleware } from "../../scripts/lib/sharedContentSqlite";
import { SHARED_CONTENT_ENDPOINT, SHARED_CONTENT_PREVIEW_ENDPOINT } from "../../src/project/sharedContentSchema";
import { SHARED_REFERENCE_IMAGE_PREFIX } from "../../src/project/bundledReferenceImagePath";
import { sharedTileReferencesBody } from "../../scripts/lib/sharedTileReferencesSqlite";
import { SHARED_TILE_REFERENCES_ENDPOINT } from "../../src/project/sharedTileReferences";
import { createHash, randomUUID } from "node:crypto";
import { mkdir, readFile, realpath, rm, writeFile, rename, readdir } from "node:fs/promises";
import { createServer, type IncomingMessage, type ServerResponse } from "node:http";
import { hostname as osHostname, networkInterfaces, tmpdir } from "node:os";
import { extname, join, normalize, resolve, sep, basename } from "node:path";
import { createStoreHandlers } from "../main/dispatch";
import { createProjectSessionRegistry, separateInlineMediaOnOpen, type SessionRegistry } from "../main/sessions";
import { ASSET_RESPONSE_CSP, assetCacheControl, safeAssetContentType } from "../shared/assetMime";
import { OPRN_CHANNELS } from "../shared/channels";
import { isCompanionPath } from "../../scripts/lib/ohMyPiHttp.mjs";
import { createCompanionMiddleware } from "../../scripts/lib/companion/middleware.mjs";
import { createActivityMirrorMiddleware } from "../../scripts/lib/activityMirrorMiddleware.mjs";
import { isActivityMirrorPath } from "../../scripts/lib/activityMirror.mjs";
import { sharedCharacterGraphicsMiddleware } from "../../scripts/lib/sharedCharacterGraphics";
import { SHARED_CHARACTER_GRAPHICS_ENDPOINT } from "../../src/project/sharedCharacterGraphicsSchema";

import { loginPage, teamPage } from "./teamPage";
import { sendHttpBody } from "./httpBody";
import { BridgeRequestBodyError, readBridgeRequestBody } from "./bridgeRequestBody";
import { localNetworkHosts, preferredLanAddresses } from "./localNetwork";
import { createAssetBlobIndex } from "./assetBlobs";
import { createProjectEventHub } from "./projectEvents";
import { createAgentHost, dispatchAgentChannel, isAgentChannel, type AgentHost } from "../main/agentHost";

const BRIDGE_PATH = "/__oprn/bridge";
const BRIDGE_SCRIPT_PATH = "/__oprn/bridge.js";
/** 이미 열린 페이지가 서버 재시작 뒤 새 토큰을 받아 가는 곳(electron/browser/bridge.ts refreshConnection). */
const HANDSHAKE_PATH = "/__oprn/handshake";
const ASSET_PATH_PREFIX = "/__oprn/asset/";
/** 저장 리비전 푸시(Server-Sent Events). electron/browser/bridge.ts `project.onChanged` 가 구독한다. */
const EVENTS_PATH = "/__oprn/events";
const LOOPBACK = "127.0.0.1";

/** Stamp the request title onto a canonical project seed without parsing the rest of the document. */
function projectSeedWithTitle(serialized: string, title: string): string {
  const match = /^\{"version":\d+,"meta":\{"title":"(?:\\.|[^"\\])*"/.exec(serialized);
  if (!match) throw new Error("invalid project seed");
  const prefix = match[0].slice(0, match[0].lastIndexOf('"title":') + '"title":'.length);
  return `${prefix}${JSON.stringify(title)}${serialized.slice(match[0].length)}`;
}

const MIME_BY_EXTENSION: Record<string, string> = {
  ".html": "text/html; charset=utf-8",
  ".js": "text/javascript; charset=utf-8",
  ".mjs": "text/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".png": "image/png",
  ".jpg": "image/jpeg",
  ".jpeg": "image/jpeg",
  ".gif": "image/gif",
  ".webp": "image/webp",
  ".svg": "image/svg+xml",
  ".ico": "image/x-icon",
  ".woff2": "font/woff2",
  ".mp3": "audio/mpeg",
  ".mid": "audio/midi",
  ".ogg": "audio/ogg",
  ".wav": "audio/wav",
  ".mp4": "video/mp4",
  ".webm": "video/webm",
  ".webmanifest": "application/manifest+json",
};

export type LocalProjectServerOptions = {
  /** 기본 프로젝트. 추가 프로젝트는 이 폴더의 .oprn-projects 아래에 저장한다. */
  readonly projectDir: string;
  readonly sessions?: SessionRegistry;
  readonly distDir: string;
  /** 빌드된 브라우저 브리지 원문(electron/browser/bridge.ts 의 산출물). */
  readonly browserBridgeSource: string;
  readonly port?: number;
  /** Non-loopback hosting requires the exact externally visible origin (TLS at a reverse proxy is supported). */
  readonly host?: string;
  readonly publicOrigin?: string;
  /**
   * 데스크톱 앱이 여는 LAN 팀 호스트. 공개 주소 하나 대신 이 컴퓨터가 가진 모든 주소(IP·호스트 이름)로 오는
   * 요청을 받는다. 앞에 프록시가 없는 경우에만 쓴다 — 프록시 뒤라면 publicOrigin 을 준다.
   */
  readonly localNetwork?: boolean;
  /** Explicit host-owner access to the host AI credentials. Other members remain denied. */
  readonly enableOwnerAi?: boolean;
  /**
   * 에이전트 모드(실험): 이 컴퓨터의 코딩 에이전트를 띄울 MCP 서버 스크립트. 루프백 호스트에서만 켠다 —
   * 공유 호스트의 접속자가 호스트 PC 에 프로세스를 띄우면 안 된다.
   */
  readonly agentMcpScript?: string;
};

export type LocalProjectServer = {
  readonly url: string;
  /** 팀원에게 안내할 주소. localNetwork 호스트는 LAN 주소 순서, 그 밖에는 url 하나. */
  readonly urls: readonly string[];
  readonly port: number;
  readonly token: string;
  readonly ownerAccessCode: string | null;
  /** 동반 서비스(AI) 실행별 토큰(설계 7.4). 페이지는 브리지 설정에서 받는다. */
  readonly companionToken: string;
  readonly projectDir: string;
  close(): Promise<void>;
};

function readRequestBody(request: IncomingMessage, maxBytes = 64 * 1024 * 1024): Promise<string> {
  return new Promise((resolvePromise, reject) => {
    const chunks: Buffer[] = [];
    let size = 0;
    let exceeded = false;
    request.on("data", (chunk: Buffer) => {
      if (exceeded) return;
      size += chunk.length;
      if (size > maxBytes) { exceeded = true; chunks.length = 0; reject(new Error(`request exceeds ${maxBytes} bytes`)); request.resume(); return; }
      chunks.push(chunk);
    });
    request.on("end", () => resolvePromise(Buffer.concat(chunks).toString("utf8")));
    request.on("error", reject);
  });
}

function sendJson(response: ServerResponse, status: number, body: unknown): Promise<void> {
  const text = JSON.stringify(body);
  return sendHttpBody(response, status, text, { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" });
}

function pageCsp(nonce: string): string {
  return [
    "default-src 'self'",
    `script-src 'self' 'nonce-${nonce}'`,
    "style-src 'self' 'unsafe-inline'",
    "img-src 'self' data: blob: https://cdn.openrpgmaker.com",
    "media-src 'self' data: blob:",
    "font-src 'self' data:",
    "connect-src 'self' blob:",
    "worker-src 'self' blob:",
    "base-uri 'none'",
    "object-src 'none'",
    "frame-ancestors 'none'",
  ].join("; ");
}

/** Inline host pages get one nonce. Injected script tags without it do not run. */
function sendHtml(response: ServerResponse, html: string, status = 200): void {
  const nonce = randomUUID().replaceAll("-", "");
  const stamped = html.replaceAll("<script>", `<script nonce="${nonce}">`);
  response.writeHead(status, {
    "content-type": "text/html; charset=utf-8",
    "cache-control": "no-store",
    "content-security-policy": pageCsp(nonce),
  });
  response.end(stamped);
}

export async function startLocalProjectServer(options: LocalProjectServerOptions): Promise<LocalProjectServer> {
  const host = options.host ?? LOOPBACK;
  const localNetwork = options.localNetwork === true && !options.publicOrigin;
  const shared = !!options.publicOrigin || localNetwork || (host !== LOOPBACK && host !== 'localhost' && host !== '::1');
  if (shared && !options.publicOrigin && !localNetwork) throw new Error('공유 호스트에는 --public-origin 이 필요합니다');
  let publicOrigin = options.publicOrigin ? new URL(options.publicOrigin).origin : null;
  if (publicOrigin && !/^https?:/.test(publicOrigin)) throw new Error('HTTP(S) origin required');
  const clients = new Map<string, number>();
  const root = resolve(options.distDir);
  const projectDir = resolve(options.projectDir);
  const sessions = options.sessions ?? createProjectSessionRegistry();
  const SESSION_KEY = `host:${randomUUID()}`;
  await sessions.open(SESSION_KEY, projectDir);
  // 앱이 이미 연 폴더면 세션을 재사용하므로 여는 순간의 미디어 분리가 돌지 않는다. 새 프로젝트는 첫 세션 내내 공용
  // 그림 dataUrl(실측 414장·85MB)을 문서에 들고 있어, 팀 저장마다 호스트가 그 전체를 다시 해시했다(저장 한 번 4–5s).
  // 팀을 열 때 한 번 파일로 분리한다. 호스트 창의 다음 저장은 기준이 달라 한 번 병합 경로를 탄다.
  await separateInlineMediaOnOpen(sessions.require(SESSION_KEY).store);
  const projectsRoot = resolve(sessions.require(SESSION_KEY).projectDir, '.oprn-projects');
  const handlers = createStoreHandlers(sessions);
  const projectEvents = createProjectEventHub(sessions);
  // 프로젝트 폴더마다 하나. 참여자 여럿이 같은 본문을 받는다.
  const assetBlobIndexes = new Map<string, ReturnType<typeof createAssetBlobIndex>>();
  const assetBlobIndex = (dir: string) => assetBlobIndexes.get(dir) ?? assetBlobIndexes.set(dir, createAssetBlobIndex()).get(dir)!;
  const team = sessions.require(SESSION_KEY).team;
  const cookieName = `oprn_session_${createHash('sha256').update(sessions.require(SESSION_KEY).projectDir).digest('hex').slice(0, 24)}`;
  let ownerAccessCode: string | null = null;
  {
    const accessPath = resolve(projectDir, '.oprn-host-access');
    let existing: string | undefined;
    try { existing = (await readFile(accessPath, 'utf8')).trim(); }
    catch (error) { if ((error as NodeJS.ErrnoException).code !== 'ENOENT') throw error; }
    ownerAccessCode = team.ownerToken(existing);
    if (ownerAccessCode !== existing) {
      const pending = `${accessPath}.${randomUUID()}.tmp`;
      await writeFile(pending, ownerAccessCode + '\n', { mode: 0o600, flag: 'wx' });
      await rename(pending, accessPath);
    }
  }
  // 접속 코드는 팀 관리에서 켤 때만 요구한다. 0.0.0.0 바인드도 기동 때 켜지 않는다.
  // 동반 서비스도 실행별 토큰을 요구한다(설계 7.4) — 루프백·페이지 출처 모두 같은 머신의 다른
  // 프로세스에 열려 있다. 렌더러는 브리지 설정에서 토큰을 받아 fetch 헤더로 실어 보낸다.
  const companionToken = randomUUID();
  const companion = createCompanionMiddleware({ token: companionToken });
  // 활동 미러 2종도 같은 본체를 쓴다 — 예전에는 vite 플러그인에만 있어서 로컬 서버로 연
  // 브라우저 탭의 편집·AI 로그가 404 로 조용히 사라졌다(I3). 페이지와 같은 출처라 CORS 는 없다.
  const activityMirror = createActivityMirrorMiddleware({ baseDir: projectDir });
  const token = randomUUID();

  const isProjectId = (id: string): boolean => /^[A-Za-z0-9][A-Za-z0-9._-]{0,127}$/.test(id);
  const projectPath = async (id: string): Promise<string> => {
    if (!id) return projectDir;
    if (!isProjectId(id)) throw new Error('invalid project id');
    const path = resolve(projectsRoot, id);
    if (await realpath(projectsRoot) !== projectsRoot || await realpath(path) !== path || !sessions.directoryExists(path)) {
      throw new Error('unknown project');
    }
    return path;
  };

  let agentHost: AgentHost | null = null;
  const requireAgentHost = (): AgentHost => {
    if (shared || !options.agentMcpScript) throw new Error("이 호스트에서는 에이전트 모드를 쓸 수 없습니다");
    agentHost ??= createAgentHost({
      mcpCommand: { command: process.execPath, args: [options.agentMcpScript] },
      // 프로젝트 폴더 밖에 작업 폴더를 둔다 — projectDir 안쪽에 두면 에이전트가 상위 폴더의 project.sqlite 에 닿거나 폴더를 오염시킬 수 있다.
      workDir: join(tmpdir(), "oprn-agent-workspace", createHash("sha256").update(projectDir).digest("hex").slice(0, 12)),
    });
    return agentHost;
  };
  const dispatchBridge = async (payload: unknown, key: string): Promise<unknown> => {
    if (!payload || typeof payload !== "object") throw new Error("invalid request");
    const body = payload as { readonly channel?: unknown; readonly payload?: unknown };
    const channel = typeof body.channel === "string" ? body.channel : "";
    if (isAgentChannel(channel)) return await dispatchAgentChannel(requireAgentHost(), channel, body.payload);
    if (channel === OPRN_CHANNELS.startRecentProjects) {
      const entries = await readdir(projectsRoot, { withFileTypes: true }).catch(() => []);
      return entries.filter((entry) => entry.isDirectory() && isProjectId(entry.name)).map((entry) => ({ projectDir: entry.name, title: entry.name }));
    }
    if (channel === OPRN_CHANNELS.startCreateProject) {
      if (sessions.member(key).role !== 'owner') throw new Error('새 프로젝트는 팀 소유자만 만들 수 있습니다.');
      const input = body.payload as { title?: unknown; seed?: unknown } | null;
      if (typeof input?.title !== 'string' || !input.title.trim() || input.title.length > 200 || typeof input.seed !== 'string') {
        throw new Error('프로젝트 이름과 시작 데이터가 필요합니다.');
      }
      const title = input.title.trim();
      const seedText = projectSeedWithTitle(input.seed, title);
      const id = randomUUID();
      await mkdir(projectsRoot, { recursive: true });
      if (await realpath(projectsRoot) !== projectsRoot) throw new Error('invalid projects directory');
      const dir = resolve(projectsRoot, id);
      await mkdir(dir);
      const temporaryKey = `create:${id}`;
      try {
        const created = await sessions.open(temporaryKey, dir, team);
        const saved = await created.store.saveSerialized(seedText, null);
        if (saved.kind !== 'saved' || created.store.info().title !== title) throw new Error('새 프로젝트 저장을 확인하지 못했습니다.');
        return { projectDir: id, projectId: created.store.projectId };
      } catch (error) {
        sessions.close(temporaryKey);
        await rm(dir, { recursive: true, force: true });
        throw error;
      } finally {
        sessions.close(temporaryKey);
      }
    }
    if (channel === OPRN_CHANNELS.startOpenFolder) {
      if (sessions.member(key).role !== 'owner') throw new Error('프로젝트 열기는 팀 소유자만 할 수 있습니다.');
      const input = body.payload as { bytes?: unknown } | null;
      if (typeof (input as { projectDir?: unknown } | null)?.projectDir === 'string') {
        const id = (input as { projectDir: string }).projectDir;
        const dir = await projectPath(id);
        const opened = await sessions.open(`open:${id}`, dir, team);
        return { projectDir: id, isNew: false, projectId: opened.store.projectId };
      }
      if (typeof input?.bytes !== 'string') throw new Error('project.sqlite 파일이 필요합니다.');
      const id = randomUUID();
      await mkdir(projectsRoot, { recursive: true });
      const dir = resolve(projectsRoot, id);
      await mkdir(dir);
      try {
        await writeFile(resolve(dir, 'project.sqlite'), Buffer.from(input.bytes, 'base64'), { flag: 'wx' });
        const opened = await sessions.open(`open:${id}`, dir, team);
        return { projectDir: id, isNew: false, projectId: opened.store.projectId };
      } catch (error) {
        sessions.close(`open:${id}`);
        await rm(dir, { recursive: true, force: true });
        throw error;
      }
    }
    const handler = Object.hasOwn(handlers, channel) ? handlers[channel] : undefined;
    if (channel === OPRN_CHANNELS.projectAssetBlobs) {
      // 읽기 전용 채널. 본문은 이 탭이 방금 연 프로젝트의 loadFolded 가 기억한 것만 준다.
      const input = body.payload as { readonly sha256s?: unknown } | null;
      const shas = Array.isArray(input?.sha256s) ? input.sha256s.filter((sha): sha is string => typeof sha === 'string' && /^[0-9a-f]{64}$/.test(sha)).slice(0, 4096) : [];
      return assetBlobIndex(sessions.require(key).projectDir).read(shas);
    }
    if (!handler) throw new Error(`${channel}: 알 수 없는 채널입니다`);

    // 클라이언트가 보낸 디스크 경로 대신 인증된 탭의 프로젝트를 연다.
    if (channel === OPRN_CHANNELS.projectOpen) {
      const opened = await handler(key, { projectDir: sessions.require(key).projectDir });
      return shared ? { ...(opened as object), projectDir: 'host-project' } : opened;
    }

    if (channel === OPRN_CHANNELS.assetsPut) {
      const input = body.payload as { readonly bytes?: unknown };
      const bytes = typeof input?.bytes === "string" ? new Uint8Array(Buffer.from(input.bytes, "base64")) : input?.bytes;
      return await handler(key, { ...(body.payload as object), bytes });
    }

    const result = await handler(key, body.payload, { recoveryRoot: projectsRoot });
    if (channel === OPRN_CHANNELS.projectLoadFolded && (body.payload as { readonly assetBlobs?: unknown } | null)?.assetBlobs === true
      && result && typeof result === 'object' && typeof (result as { folded?: unknown }).folded === 'string') {
      const row = result as { readonly folded: string; readonly sha256: string; readonly revision: number };
      const stripped = assetBlobIndex(sessions.require(key).projectDir).strip(row.folded);
      return { ...row, folded: stripped.folded, assetBlobShas: stripped.assetBlobShas, assetBlobHints: stripped.assetBlobHints };
    }
    if (channel === OPRN_CHANNELS.projectRestoreBackup && result && typeof result === 'object') {
      return { ...result, projectDir: basename(String((result as { projectDir: string }).projectDir)) };
    }
    if (channel === OPRN_CHANNELS.teamStatus) return { ...(result as object), accessCodeRequired: team.accessCodeRequired() };
    if (channel === OPRN_CHANNELS.assetsRead && result instanceof Uint8Array) {
      return Buffer.from(result).toString("base64");
    }
    if (shared && channel === OPRN_CHANNELS.projectBackup) return `${basename(resolve(String(result), '..'))}/project.sqlite`;
    if (shared && channel === OPRN_CHANNELS.projectStatus && result && typeof result === 'object') {
      return { ...result, projectDir: 'host-project', url: 'host-project' };
    }
    return result;
  };

  const inject = (html: string): string => {
    const config = `<script>window.__OPRN_BRIDGE__=${JSON.stringify({ endpoint: BRIDGE_PATH, token, requestBodyEncoding: "gzip", companionToken: shared ? null : companionToken })}</script>`;
    // <head> 맨 앞에 심는다. 끝(</head>)에 두면 앞의 modulepreload 수십 개가 HTTP/1.1 연결 6개를 다 쥐고 있어 이 «파서 차단» 스크립트가
    // 연결을 기다리느라 첫 화면(스플래시)이 늦는다 — 실측(2026-10-15, 10Mbps 제한): bridge.js 응답 시작 2.1s, 첫 페인트 1.9s → 앞으로 옮기면 약 0.15s.
    const injected = `${config}<script src="${BRIDGE_SCRIPT_PATH}"></script>`;
    // <meta charset> 은 문서 앞 1024바이트 안에 있어야 하므로 그 뒤에 넣는다(없으면 <head> 바로 뒤).
    for (const anchor of [/<meta\s+charset=[^>]*>/i, /<head(?:\s[^>]*)?>/i]) {
      if (anchor.test(html)) return html.replace(anchor, (tag) => `${tag}${injected}`);
    }
    return html.replace('</head>', `${injected}</head>`);
  };
  const serveStatic = async (pathname: string, response: ServerResponse): Promise<void> => {
    // URL.pathname 은 퍼센트 인코딩 그대로다 — 번들 BGM 「Town 1.mid」는 `Town%201.mid` 로 와서
    // 디코드 없이는 디스크에서 못 찾고 404 가 났다(2026-09-23 도그푸딩). 검사는 디코드한 뒤에 한다.
    let decoded: string;
    try { decoded = decodeURIComponent(pathname); } catch { response.writeHead(400).end("bad path"); return; }
    if (decoded.includes("\0")) { response.writeHead(400).end("bad path"); return; }
    const relative = decoded === "/" || decoded === "" ? "index.html" : decoded.replace(/^\//, "");
    const target = resolve(root, normalize(relative));
    if (relative.split("/").some(part => part.startsWith(".")) || (target !== root && !target.startsWith(root + sep))) {
      response.writeHead(403).end("forbidden");
      return;
    }
    let bytes: Buffer;
    try {
      bytes = await readFile(target);
    } catch {
      response.writeHead(404).end("not found");
      return;
    }
    const extension = extname(target);
    const contentType = MIME_BY_EXTENSION[extension] ?? "application/octet-stream";
    // SDK files are hashed by the exporter, including player.html. Injecting
    // the editor bridge changes those bytes and rejects every hosted ZIP export.
    if (extension !== ".html" || relative.startsWith("export-player/")) {
      // The shipped player's hashed chunks live under export-player/assets/ — the ?demo= links and test plays
      // re-read ~50MB of them on every visit while they were marked no-cache. The bundled tileset definitions
      // (assets/jpCityTileset-<hash>.json …, up to 12MB each) are fingerprinted the same way.
      const fingerprinted = /^(?:export-player\/)?assets\/[^/]+-[A-Za-z0-9_-]{8}\.(?:js|css|woff2|png|json)$/.test(relative);
      await sendHttpBody(response, 200, bytes, {
        "content-type": contentType,
        "cache-control": fingerprinted ? "private, max-age=31536000, immutable" : "no-cache",
      });
      return;
    }
    sendHtml(response, inject(bytes.toString("utf8")));
  };

  const server = createServer((request, response) => {
    void (async () => {
      const url = new URL(request.url ?? "/", `http://${LOOPBACK}`);
      const requestedProject = url.searchParams.get('hostProject') ?? '';
      const returnUrl = /^[0-9a-f-]{36}$/.test(requestedProject) ? `/?hostProject=${requestedProject}` : '/';
      const entryLoginPage = loginPage.replace('action="/__oprn/login"', `action="/__oprn/login${returnUrl === '/' ? '' : returnUrl.slice(1)}"`);
      // Reject DNS rebinding and cross-origin requests before any filesystem/AI handler.
      // LAN 호스트는 이 컴퓨터가 실제로 가진 주소 전부를 받는다. 팀원마다 들어오는 주소가 다를 수 있다.
      const requestHost = (request.headers.host ?? '').toLowerCase();
      const hostAccepted = localNetwork
        ? currentLocalHosts().has(requestHost)
        : request.headers.host === (publicOrigin ? new URL(publicOrigin).host : new URL(serverUrl).host);
      const expectedOrigin = localNetwork ? `http://${requestHost}` : publicOrigin ?? `http://${request.headers.host}`;
      if (!hostAccepted || (request.headers.origin && request.headers.origin.toLowerCase() !== expectedOrigin)) {
        await sendJson(response, 403, { error: 'origin' }); return;
      }
      response.setHeader('x-content-type-options', 'nosniff');
      response.setHeader('referrer-policy', 'same-origin');
      const cookie = (request.headers.cookie ?? '').split(';').map(value => value.trim()).find(value => value.startsWith(cookieName + '='))?.slice(cookieName.length + 1);
      const signedIn = team.accessCodeRequired() ? (cookie ? team.sessionMember(cookie) : null) : team.owner();
      if (url.pathname === '/__oprn/login' && request.method === 'POST') {
        const member = team.authenticate(new URLSearchParams(await readRequestBody(request, 4096)).get('token') ?? '');
        if (!member) { sendHtml(response, entryLoginPage.replace('id="login-error" hidden', 'id="login-error"'), 401); return; }
        const id = team.createSession(member.id, Date.now() + 12 * 60 * 60 * 1000);
        if (!id) { await sendJson(response, 429, { error: '접속 세션이 너무 많습니다' }); return; }
        response.writeHead(303, { location: returnUrl, 'set-cookie': `${cookieName}=${id}; HttpOnly; SameSite=Strict; Path=/; Max-Age=43200${publicOrigin?.startsWith('https:') ? '; Secure' : ''}`, 'cache-control': 'no-store' }).end(); return;
      }
      if (url.pathname === '/__oprn/logout' && request.method === 'POST') {
        if (cookie) team.deleteSession(cookie);
        response.writeHead(303, { location: '/', 'set-cookie': `${cookieName}=; HttpOnly; SameSite=Strict; Path=/; Max-Age=0` }).end(); return;
      }
      if (!signedIn) {
        if (request.method === 'GET' && (url.pathname === '/' || url.pathname === '/index.html')) {
          sendHtml(response, entryLoginPage);
        } else await sendJson(response, 401, { error: '팀 접속 코드로 로그인하세요' });
        return;
      }
      // 서버가 다시 시작되면 열린 페이지는 HTML 에 박힌 옛 토큰을 쥐고 있다 — 새로고침 없이 지금 토큰을 다시 받는다.
      // 노출 범위는 같은 토큰을 싣는 페이지 HTML(GET /)과 같다: 호스트·출처 검사와 팀 로그인을 이미 지났다.
      if (url.pathname === HANDSHAKE_PATH && request.method === 'GET') {
        await sendJson(response, 200, { token, companionToken: shared ? null : companionToken }); return;
      }
      // 열린 편집기에 저장 리비전을 밀어 준다(코딩 에이전트가 브리지로 저장하면 편집기가 1초 안에 다시 받는다).
      // EventSource 는 머리글을 못 싣어 브리지 토큰을 주소로 받는다. 호스트·출처·로그인 검사는 이미 지났다.
      if (url.pathname === EVENTS_PATH && request.method === 'GET') {
        if (url.searchParams.get('token') !== token) { await sendJson(response, 403, { error: 'token' }); return; }
        await projectEvents.subscribe(response, await projectPath(url.searchParams.get('hostProject') ?? '')); return;
      }
      if (url.pathname === '/__oprn/team' && request.method === 'GET') {
        sendHtml(response, inject(teamPage.replaceAll('href="/"', `href="${returnUrl}"`))); return;
      }
      if (url.pathname === SHARED_CONTENT_ENDPOINT || url.pathname === SHARED_CONTENT_PREVIEW_ENDPOINT || url.pathname.startsWith(SHARED_REFERENCE_IMAGE_PREFIX)) { sharedContentMiddleware(request, response, () => {}); return; }
      if (url.pathname === SHARED_TILE_REFERENCES_ENDPOINT) {
        if (request.method !== 'GET') { await sendJson(response, 405, { error: 'Read only' }); return; }
        const ifNoneMatch = typeof request.headers['if-none-match'] === 'string' ? request.headers['if-none-match'] : undefined;
        const { body, gzip, etag, notModified } = sharedTileReferencesBody(request.headers['accept-encoding'], ifNoneMatch);
        // 본문이 커서 브라우저 HTTP 캐시가 남기지 않는다 — 클라이언트가 IndexedDB 에 판본별로 들고 If-None-Match 를 보낸다.
        if (notModified) { response.writeHead(304, { 'cache-control': 'no-store', etag, vary: 'accept-encoding' }).end(); return; }
        response.writeHead(200, { 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', etag, 'content-length': body.length, ...(gzip ? { 'content-encoding': 'gzip', vary: 'accept-encoding' } : {}) }).end(body);
        return;
      }
      if (url.pathname === SHARED_CHARACTER_GRAPHICS_ENDPOINT) {
        if (request.method !== 'GET' && signedIn?.role !== 'owner') {
          await sendJson(response, 403, { error: '호스트 공용 자료는 팀 소유자만 수정할 수 있습니다.' }); return;
        }
        sharedCharacterGraphicsMiddleware(request, response, () => {});
        return;
      }
      // 활동 미러(조수·편집 로그)는 호스트 디스크(projectDir/output/)에 쓴다. 공유 호스트에서도
      // 소유자는 이 로그로 조수를 진단하므로 붙이되, 팀원은 호스트 디스크에 쓰거나 남의 로그를
      // 읽지 못하게 403 으로 막는다. 예전엔 공유 모드에서 통째로 빠져 405 로 떨어졌고, 클라이언트는
      // 첫 실패에 미러를 끄므로 소유자 로그까지 조용히 0줄이 됐다(2026-09-23 도그푸딩).
      if (isActivityMirrorPath(url.pathname)) {
        if ((shared || team.accessCodeRequired()) && signedIn?.role !== 'owner') {
          await sendJson(response, 403, { error: '활동 로그는 팀 소유자만 호스트에 남길 수 있습니다.' }); return;
        }
        let passedThrough = false;
        activityMirror(request, response, () => { passedThrough = true; });
        if (!passedThrough) return;
      }
      if (isCompanionPath(request.url ?? '')) {
        if (shared || team.accessCodeRequired()) {
          if (signedIn?.role !== 'owner') { await sendJson(response, 403, { error: '호스트 AI는 팀 소유자만 사용할 수 있습니다.' }); return; }
          if (shared && !options.enableOwnerAi) { await sendJson(response, 503, { error: '호스트 AI 연결이 꺼져 있습니다. OPRN_HOST_OWNER_AI=1로 활성화하세요.' }); return; }
          // Authenticated owner + same-origin validation replaces the browser token here.
          request.headers['x-oprn-companion-token'] = companionToken;
        }
        let passedThrough = false;
        await companion(request, response, () => { passedThrough = true; });
        if (!passedThrough) return;
      }
      if (request.method === "POST" && url.pathname === BRIDGE_PATH) {
        if (request.headers["x-oprn-bridge-token"] !== token) {
          await sendJson(response, 403, { error: "token" });
          return;
        }
        try {
          const tab = request.headers['x-oprn-session'];
          if (tab !== undefined && (typeof tab !== 'string' || !/^[a-zA-Z0-9-]{1,80}$/.test(tab))) throw new Error('invalid tab id');
          const project = request.headers['x-oprn-project'] ?? '';
          if (typeof project !== 'string') throw new Error('invalid project id');
          const body = await readBridgeRequestBody(request);
          const selectedDir = await projectPath(project);
          const key = `${cookie ?? 'local'}:${tab ?? 'default'}:${project}`;
          if (!clients.has(key)) {
            if (clients.size >= 256) throw new Error('too many sessions');
            await sessions.open(key, selectedDir, team);
          }
          clients.set(key, Date.now());
          sessions.setMember(key, (signedIn ?? team.owner()).id);
          if (body?.channel === 'oprn:host.access') {
            if (sessions.member(key).role !== 'owner') { await sendJson(response, 403, { error: '접속 설정은 소유자만 변경할 수 있습니다.' }); return; }
            const required = (body.payload as { required?: unknown } | null)?.required;
            if (typeof required !== 'boolean') throw new Error('invalid access setting');
            // Establish the current owner's login before enabling the gate.
            if (required) {
              const id = team.createSession(team.owner().id, Date.now() + 12 * 60 * 60 * 1000);
              if (!id) throw new Error('접속 세션이 너무 많습니다');
              response.setHeader('set-cookie', `${cookieName}=${id}; HttpOnly; SameSite=Strict; Path=/; Max-Age=43200${publicOrigin?.startsWith('https:') ? '; Secure' : ''}`);
            }
            team.setAccessCodeRequired(required);
            await sendJson(response, 200, { accessCodeRequired: required, ownerAccessCode: required ? ownerAccessCode : null });
          } else await sendJson(response, 200, await dispatchBridge(body, key));
        } catch (error) {
          await sendJson(response, error instanceof BridgeRequestBodyError ? error.statusCode : 400, { error: error instanceof Error ? error.message : String(error) });
        }
        return;
      }
      if (request.method === "GET" && url.pathname === BRIDGE_SCRIPT_PATH) {
        response.writeHead(200, { "content-type": MIME_BY_EXTENSION[".js"] ?? "text/javascript", "cache-control": "no-store" });
        response.end(options.browserBridgeSource);
        return;
      }
      if (request.method === "GET" && url.pathname.startsWith(ASSET_PATH_PREFIX)) {
        const parts = url.pathname.slice(ASSET_PATH_PREFIX.length).split('/');
        const project = parts.length === 2 ? parts[0]! : '';
        const sha256 = parts.at(-1);
        const assetKey = `asset:${randomUUID()}`;
        const assetSession = await sessions.open(assetKey, await projectPath(project), team);
        try {
          const asset = sha256 ? assetSession.store.findAsset(sha256) : null;
          if (!asset) {
            response.writeHead(404).end("unknown asset");
            return;
          }
          const bytes = await assetSession.store.assetBytes(asset.sha256);
          // SHA-256 paths of allowlisted types are immutable. Opaque MIME stays uncached.
          response.writeHead(200, {
            "content-type": safeAssetContentType(asset.mime),
            "cache-control": assetCacheControl(asset.mime),
            "content-security-policy": ASSET_RESPONSE_CSP,
            "x-content-type-options": "nosniff",
          });
          response.end(Buffer.from(bytes));
        } finally { sessions.close(assetKey); }
        return;
      }
      if (request.method === "GET" || request.method === "HEAD") {
        await serveStatic(url.pathname, response);
        return;
      }
      response.writeHead(405).end("method not allowed");
    })().catch(error => {
      if (!response.headersSent) void sendJson(response, 500, { error: error instanceof Error ? error.message : 'request failed' });
      else response.end();
    });
  });

  let serverUrl = '';
  let listenPort = 0;
  let localHostsCache: { readonly at: number; readonly hosts: ReadonlySet<string> } | null = null;
  // Wi-Fi 를 바꾸면 주소가 바뀐다. 요청마다 다시 읽되 짧게 캐시한다(에셋 요청이 몰린다).
  const currentLocalHosts = (): ReadonlySet<string> => {
    const now = Date.now();
    if (!localHostsCache || now - localHostsCache.at > 5_000) {
      localHostsCache = { at: now, hosts: localNetworkHosts(listenPort, networkInterfaces(), osHostname()) };
    }
    return localHostsCache.hosts;
  };
  const cleanup = setInterval(() => {
    for (const [key, touched] of clients) if (Date.now() - touched > 5 * 60_000) { sessions.close(key); clients.delete(key); }
  }, 60_000);
  cleanup.unref();
  await new Promise<void>((resolvePromise, reject) => {
    server.once('error', reject);
    server.listen(options.port ?? 0, host, resolvePromise);
  }).catch(error => { clearInterval(cleanup); companion.dispose(); sessions.close(SESSION_KEY); throw error; });
  const address = server.address();
  const port = typeof address === "object" && address ? address.port : (options.port ?? 0);
  listenPort = port;

  if (publicOrigin && new URL(publicOrigin).port === '0') {
    const address = new URL(publicOrigin); address.port = String(port); publicOrigin = address.origin;
  }
  const lanUrls = localNetwork ? preferredLanAddresses(networkInterfaces()).map((ip) => `http://${ip}:${port}`) : [];
  serverUrl = publicOrigin ?? lanUrls[0] ?? `http://${host === '::1' || (localNetwork && host === '::') ? '[::1]' : localNetwork ? LOOPBACK : host}:${port}`;
  return {
    url: serverUrl,
    urls: lanUrls.length > 0 ? lanUrls : [serverUrl],
    port,
    ownerAccessCode,
    token,
    companionToken,
    projectDir,
    async close(): Promise<void> {
      clearInterval(cleanup);
      projectEvents.close();
      agentHost?.close();
      companion.dispose();
      await new Promise<void>((resolvePromise) => server.close(() => resolvePromise()));
      for (const key of clients.keys()) sessions.close(key);
      sessions.close(SESSION_KEY);
    },
  };
}
