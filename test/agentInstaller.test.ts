import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { dirname, join } from "node:path";
import { gzipSync } from "node:zlib";
import { afterEach, describe, expect, it } from "vitest";
import { detectAgents } from "../electron/main/agentHost";
import { AGENT_PACKAGES, ensureNpmCli, extractTgzArchive, extractLoginUrl, resolveInstalled, type InstallerPaths } from "../electron/main/agentInstaller";

const roots: string[] = [];
afterEach(() => { for (const root of roots.splice(0)) rmSync(root, { recursive: true, force: true }); });

function paths(platform: NodeJS.Platform): InstallerPaths {
  const agentsDir = mkdtempSync(join(tmpdir(), "oprn-agents-"));
  roots.push(agentsDir);
  return { agentsDir, npmCli: null, nodeCommand: "/app/OPRN Studio.exe", nodeEnv: { ELECTRON_RUN_AS_NODE: "1" }, platform, arch: "x64" };
}

function touch(file: string): void {
  mkdirSync(dirname(file), { recursive: true });
  writeFileSync(file, "");
}

describe("resolveInstalled", () => {
  it("runs the Claude ACP adapter through the app runtime and points it at the bundled official claude binary", () => {
    const p = paths("win32");
    const modules = join(p.agentsDir, "claude", "node_modules");
    touch(join(modules, "@agentclientprotocol", "claude-agent-acp", "dist", "index.js"));
    expect(resolveInstalled(p, "claude")).toBeNull();
    touch(join(modules, "@anthropic-ai", "claude-agent-sdk-win32-x64", "claude.exe"));
    const found = resolveInstalled(p, "claude");
    expect(found?.adapter.command).toBe("/app/OPRN Studio.exe");
    expect(found?.adapter.env.ELECTRON_RUN_AS_NODE).toBe("1");
    expect(found?.adapter.env.CLAUDE_CODE_EXECUTABLE).toBe(join(modules, "@anthropic-ai", "claude-agent-sdk-win32-x64", "claude.exe"));
    expect(found?.cli.command).toBe(join(modules, "@anthropic-ai", "claude-agent-sdk-win32-x64", "claude.exe"));
  });

  it("runs the Codex ACP adapter and bundled codex CLI through the app runtime", () => {
    const p = paths("linux");
    const modules = join(p.agentsDir, "codex", "node_modules");
    touch(join(modules, "@agentclientprotocol", "codex-acp", "dist", "index.js"));
    expect(resolveInstalled(p, "codex")).toBeNull();
    touch(join(modules, "@openai", "codex", "bin", "codex.js"));
    const found = resolveInstalled(p, "codex");
    expect(AGENT_PACKAGES.codex.packages).toEqual(["@agentclientprotocol/codex-acp@2.12.1"]);
    expect(found?.adapter.command).toBe("/app/OPRN Studio.exe");
    expect(found?.adapter.env.ELECTRON_RUN_AS_NODE).toBe("1");
    expect(found?.cli.args).toEqual([join(modules, "@openai", "codex", "bin", "codex.js")]);
  });

  it("treats codex-acp on PATH as ready even without a separate global codex CLI", () => {
    const binDir = mkdtempSync(join(tmpdir(), "oprn-agent-path-"));
    roots.push(binDir);
    touch(join(binDir, process.platform === "win32" ? "codex-acp.cmd" : "codex-acp"));
    const codex = detectAgents({ PATH: binDir, HOME: binDir }).find((agent) => agent.id === "codex");
    expect(codex?.adapterFound).toBe(true);
    expect(codex?.cliFound).toBe(true);
    expect(codex?.ready).toBe(true);
  });

  it("finds the opencode baseline binary without running its postinstall", () => {
    const p = paths("win32");
    touch(join(p.agentsDir, "opencode", "node_modules", "opencode-windows-x64-baseline", "bin", "opencode.exe"));
    expect(resolveInstalled(p, "opencode")?.adapter.args).toEqual(["acp"]);
  });
});

describe("extractLoginUrl", () => {
  it("waits until the printed URL is complete", () => {
    expect(extractLoginUrl("visit: https://claude.com/cai/oauth/authorize?code=true&sta")).toBeNull();
    expect(extractLoginUrl("visit: https://claude.com/cai/oauth/authorize?code=true&state=x\nPaste code")).toBe("https://claude.com/cai/oauth/authorize?code=true&state=x");
  });
});

function makeTarHeader(name: string, size: number, typeFlag: string, prefix = ""): Buffer {
  const header = Buffer.alloc(512, 0);
  header.write(name, 0, Math.min(name.length, 100), "utf8");
  header.write("0000644\0", 100, 8, "ascii");
  header.write("0000000\0", 108, 8, "ascii");
  header.write("0000000\0", 116, 8, "ascii");
  header.write(`${size.toString(8).padStart(11, "0")}\0`, 124, 12, "ascii");
  header.write("00000000000\0", 136, 12, "ascii");
  header.fill(0x20, 148, 156);
  header.write(typeFlag, 156, 1, "ascii");
  header.write("ustar\0", 257, 6, "ascii");
  header.write("00", 263, 2, "ascii");
  if (prefix) header.write(prefix, 345, Math.min(prefix.length, 155), "utf8");
  let sum = 0;
  for (let i = 0; i < 512; i += 1) sum += header[i]!;
  header.write(`${sum.toString(8).padStart(6, "0")}\0 `, 148, 8, "ascii");
  return header;
}

function makeTarEntry(name: string, content: Buffer | string, options: { paxPath?: string; prefix?: string } = {}): Buffer {
  const chunks: Buffer[] = [];
  if (options.paxPath) {
    const body = `path=${options.paxPath}\n`;
    let len = Buffer.byteLength(body) + 2;
    while (Buffer.byteLength(`${len} ${body}`) !== len) len = Buffer.byteLength(`${len} ${body}`);
    const paxBuf = Buffer.from(`${len} ${body}`, "utf8");
    chunks.push(makeTarHeader("PaxHeader", paxBuf.length, "x"));
    const padded = Buffer.alloc(Math.ceil(paxBuf.length / 512) * 512, 0);
    paxBuf.copy(padded);
    chunks.push(padded);
  }
  const payload = Buffer.isBuffer(content) ? content : Buffer.from(content, "utf8");
  chunks.push(makeTarHeader(name, payload.length, "0", options.prefix));
  if (payload.length > 0) {
    const padded = Buffer.alloc(Math.ceil(payload.length / 512) * 512, 0);
    payload.copy(padded);
    chunks.push(padded);
  }
  return Buffer.concat(chunks);
}

function writeSyntheticTgz(filePath: string, entries: readonly Buffer[]): void {
  const tar = Buffer.concat([...entries, Buffer.alloc(1024, 0)]);
  writeFileSync(filePath, gzipSync(tar));
}

describe("ensureNpmCli & extractTgzArchive", () => {
  it("extracts a bundled .tgz once into agentsDir/.npm-runtime-<hash>, reuses it, and sweeps stale runtimes", () => {
    const p = paths("win32");
    const archive = join(p.agentsDir, "agent-npm.tgz");
    const longSubpath = "node_modules/@npmcli/very-long-package-name-for-pax-verification/lib/nested/deeply/index.js";
    writeSyntheticTgz(archive, [
      makeTarEntry("package/bin/npm-cli.js", "console.log('npm-ok');\n"),
      makeTarEntry("package/truncated", "export const ok = true;\n", { paxPath: `package/${longSubpath}` }),
    ]);

    const staleDir = join(p.agentsDir, ".npm-runtime-000000000000");
    mkdirSync(staleDir, { recursive: true });
    writeFileSync(join(staleDir, "old.txt"), "stale");

    const cli1 = ensureNpmCli({ agentsDir: p.agentsDir, npmCli: null, npmArchive: archive });
    expect(cli1).not.toBeNull();
    expect(existsSync(cli1!)).toBe(true);
    expect(readFileSync(cli1!, "utf8")).toContain("npm-ok");
    expect(readFileSync(join(dirname(dirname(cli1!)), longSubpath), "utf8")).toContain("ok = true");
    expect(existsSync(staleDir)).toBe(false);

    // Second call reuses the already extracted runtime without failing or changing path.
    const cli2 = ensureNpmCli({ agentsDir: p.agentsDir, npmCli: null, npmArchive: archive });
    expect(cli2).toBe(cli1);

    // If antivirus removes bin/npm-cli.js while leaving other files behind, ensureNpmCli recovers cleanly.
    rmSync(cli1!, { force: true });
    expect(existsSync(cli1!)).toBe(false);
    const cli3 = ensureNpmCli({ agentsDir: p.agentsDir, npmCli: null, npmArchive: archive });
    expect(cli3).toBe(cli1);
    expect(existsSync(cli3!)).toBe(true);
    expect(readFileSync(cli3!, "utf8")).toContain("npm-ok");
  });

  it("rejects path traversal entries in .tgz archives", () => {
    const dir = mkdtempSync(join(tmpdir(), "oprn-tgz-unsafe-"));
    roots.push(dir);
    const badArchive = join(dir, "bad.tgz");
    writeSyntheticTgz(badArchive, [makeTarEntry("package/../../escape.txt", "nope")]);
    expect(() => extractTgzArchive(badArchive, join(dir, "out"), 1)).toThrow(/Unsafe archive entry path/);
  });
});
