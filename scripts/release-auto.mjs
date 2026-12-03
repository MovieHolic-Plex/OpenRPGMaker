#!/usr/bin/env node
// scripts/release-auto.mjs
// 릴리스를 "잊지 않게" 하는 로컬 자동화. 두 단계가 있고 둘 다 멱등하다.
//
//   ① 발행 — 릴리스 PR 이 머지됐는데 태그가 없으면: 태그 + GitHub Release
//   ② 제안 — 마지막 태그 이후 커밋이 있으면: release/next 브랜치와 PR 생성/갱신
//
// 왜 로컬인가 — 이 저장소의 GitHub Actions 가 꺼져 있다(repos/.../actions/permissions
// → enabled:false). 대신 이 machine 에 이미 PR 감시 타이머가 있고, 여기서 돌리면
// 릴리스 산출물 생성기를 하나 더 만들지 않아도 된다(scripts/lib/releaseFiles.mjs 공유).
// release-please 와 **같은 의미**다: 자동은 제안까지, 결정은 PR 머지.
//
// 태그를 자동으로 만드는 시점은 **머지된 뒤**뿐이다. 그래서 이 스크립트는
// 사람이 PR 을 머지하지 않으면 아무 릴리스도 내지 않는다.
//
// 사용:
//   node scripts/release-auto.mjs                  # ① + ②
//   node scripts/release-auto.mjs --dry-run        # 계획만 (아무것도 쓰지 않음)
//   node scripts/release-auto.mjs --skip-publish   # 제안만
//   node scripts/release-auto.mjs --skip-publish --direct-main [--expected-base <sha>]  # fast-forward 로 main 직접 커밋·푸시
//   node scripts/release-auto.mjs --skip-propose   # 발행만
//   node scripts/release-auto.mjs --no-gh          # PR 없이 브랜치 푸시까지만
//   node scripts/release-auto.mjs --kind minor     # 자동 판정 덮어쓰기

import { execFileSync } from "node:child_process";
import { existsSync, readFileSync, rmSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { buildReleaseSections, bumpVersion, collectReleaseItems, decideReleaseKind, enrichReleaseItems, renderReleaseNotes } from "./lib/releaseNotes.mjs";
import { bumpManifestVersion, changelogEntryFor, ghReleaseCreateArgs, gitAnnotateTagArgs, localDate, writeChangelog, writeReleaseNotesFile } from "./lib/releaseFiles.mjs";
import { highestReleaseTag } from "./lib/releaseAssets.mjs";
import { isManifestDiffOnlyRootVersion, selectShippedAppFiles } from "./lib/releaseGate.mjs";

const PROPOSE_BRANCH = "release/next";
const PROPOSE_BRANCH_TITLE = "release/next";
const root = process.cwd();

function run(command, args, { allowFailure = false } = {}) {
  try {
    return execFileSync(command, args, { cwd: root, encoding: "utf8", stdio: ["ignore", "pipe", "pipe"] }).trim();
  } catch (error) {
    if (allowFailure) return null;
    const stderr = error?.stderr ? String(error.stderr).trim() : "";
    throw new Error(`${command} ${args.join(" ")} 실패${stderr ? `: ${stderr}` : ""}`);
  }
}

const git = (args, options) => run("git", args, options);
const gh = (args, options = {}) => run("gh", args, options);

function parseArgs(argv) {
  const args = { dryRun: false, skipPublish: false, skipPropose: false, useGh: true, kind: null, directMain: false, expectedBase: null };
  for (let i = 0; i < argv.length; i += 1) {
    const arg = argv[i];
    if (arg === "--dry-run") args.dryRun = true;
    else if (arg === "--skip-publish") args.skipPublish = true;
    else if (arg === "--skip-propose") args.skipPropose = true;
    else if (arg === "--no-gh") args.useGh = false;
    else if (arg === "--direct-main") args.directMain = true;
    else if (arg === "--expected-base") {
      const value = argv[++i];
      if (!value || !/^[0-9a-f]{40}$/iu.test(value.trim())) {
        throw new Error(`--expected-base 에는 40자리 전체 커밋 SHA 가 필요합니다: ${value ?? "(없음)"}`);
      }
      args.expectedBase = value.trim().toLowerCase();
    }
    else if (arg === "--kind") args.kind = argv[++i] ?? null;
    else throw new Error(`모르는 인자입니다: ${arg}`);
  }
  return args;
}


/** 머지된 PR 본문. --no-gh 이거나 gh 실패면 null — 커밋 제목으로 폴백한다. */
function fetchPrBody(number) {
  const raw = gh(["pr", "view", String(number), "--json", "body"], { allowFailure: true });
  if (!raw) return null;
  try {
    return JSON.parse(raw).body ?? null;
  } catch {
    return null;
  }
}

/**
 * PR 본문을 GraphQL 한 번(청크당 40개)으로 묶어 읽는다.
 * 커밋 100건마다 `gh pr view` 를 직렬로 부르면 auto-release 제안 단계만 ~90초 걸린다.
 * GraphQL 실패 시 개별 `fetchPrBody` 로 폴백한다.
 */
function fetchPrBodiesBatch(numbers) {
  const bodies = new Map();
  const unique = [...new Set(numbers.filter((n) => Number.isInteger(n) && n > 0))];
  if (unique.length === 0) return bodies;
  const slug = process.env.GITHUB_REPOSITORY || gh(["repo", "view", "--json", "nameWithOwner", "-q", ".nameWithOwner"], { allowFailure: true });
  const [owner, name] = String(slug ?? "").split("/");
  if (!owner || !name) return bodies;
  const CHUNK = 40;
  for (let i = 0; i < unique.length; i += CHUNK) {
    const slice = unique.slice(i, i + CHUNK);
    const fields = slice.map((num) => `pr_${num}: pullRequest(number: ${num}) { body }`).join(" ");
    const query = `query($owner: String!, $name: String!) { repository(owner: $owner, name: $name) { ${fields} } }`;
    const raw = gh(["api", "graphql", "-f", `query=${query}`, "-f", `owner=${owner}`, "-f", `name=${name}`], { allowFailure: true });
    if (!raw) continue;
    try {
      const repoData = JSON.parse(raw)?.data?.repository ?? {};
      for (const num of slice) {
        const entry = repoData[`pr_${num}`];
        if (entry && typeof entry.body === "string") bodies.set(num, entry.body);
        else if (entry !== undefined) bodies.set(num, null);
      }
    } catch {
      /* 개별 폴백 */
    }
  }
  return bodies;
}

function commitsSince(base, tag) {
  const range = tag ? [base, `^${tag}`] : [base];
  const output = git(["log", "--no-merges", "--pretty=format:%H%x09%s", ...range], { allowFailure: true }) ?? "";
  return output
    .split("\n")
    .filter((line) => line.trim())
    .map((line) => {
      const [sha, ...rest] = line.split("\t");
      return { sha, subject: rest.join("\t") };
    });
}

function manifestVersionAt(rev) {
  const raw = git(["show", `${rev}:package.json`], { allowFailure: true });
  if (!raw) return null;
  return JSON.parse(raw).version ?? null;
}

function nearestTag(rev) {
  return git(["describe", "--tags", "--match", "v*", "--abbrev=0", rev], { allowFailure: true });
}

function hasTag(tag) {
  return Boolean(git(["rev-parse", "-q", "--verify", `refs/tags/${tag}`], { allowFailure: true }));
}

function versionGreater(left, right) {
  const a = left.split(".").map(Number);
  const b = right.split(".").map(Number);
  for (let i = 0; i < 3; i += 1) if ((a[i] ?? 0) !== (b[i] ?? 0)) return (a[i] ?? 0) > (b[i] ?? 0);
  return false;
}

function nextReleaseVersion(packageVersion, tag, kind) {
  const tagged = (tag ?? "").replace(/^v/, "");
  const base = tagged && versionGreater(tagged, packageVersion) ? tagged : packageVersion;
  let next = bumpVersion(base, kind);
  while (hasTag(`v${next}`)) next = bumpVersion(next, "patch");
  return next;
}

/**
 * ① 발행 — main 의 package.json 버전과 마지막 태그가 어긋나면 그 버전이 머지된 것이므로
 * 그 커밋에 주석 태그를 만들고 GitHub Release 를 낸다. 본문은 CHANGELOG 의 그 절을 --notes-file 로 올린다.
 *
 * 릴리스는 **초안(draft)** 으로만 만든다(2026-11-07). 데스크톱 산출물을 올리는
 * desktop-release 가 이름·크기 검증을 마친 뒤에 발행한다. 이 순서를 뒤집었을 때
 * v0.408.0 처럼 «자산 0개인 릴리스» 가 latest 가 되어 README 의 다운로드가 404 가 됐다.
 */
function publish(args) {
  const version = manifestVersionAt("origin/main");
  if (!version) return { step: "publish", result: "package.json 을 못 읽음" };
  const tag = `v${version}`;
  if (nearestTag("origin/main") === tag || hasTag(tag)) {
    return { step: "publish", result: `${tag} 이미 있음` };
  }
  if (args.dryRun) return { step: "publish", result: `${tag} 초안을 만들 것`, dryRun: true };

  const commit = (git(["log", "--format=%H", "-1", "-S", `"version": "${version}"`, "origin/main", "--", "package.json"], { allowFailure: true }) ?? "")
    .split("\n")[0];
  if (!commit) return { step: "publish", result: `version ${version} 를 올린 커밋을 못 찾음` };

  const changelog = git(["show", `${commit}:CHANGELOG.md`], { allowFailure: true }) ?? "";
  const body = changelogEntryFor(changelog, version) ?? `${tag} 릴리스`;
  const notesFile = writeReleaseNotesFile(join(tmpdir(), `oprn-release-notes-${tag}.md`), body);
  git(gitAnnotateTagArgs(tag, notesFile, commit));
  git(["push", "origin", tag]);
  // --draft: 자산이 0개인 동안 latest 를 가리키지 않게 한다. desktop-release 가 검증 뒤 발행한다.
  // 본문은 태그에서 읽지 않고 CHANGELOG 절을 --notes-file 로 올린다(# 제목 유지).
  if (args.useGh) gh(ghReleaseCreateArgs(tag, notesFile, { draft: true }));
  return { step: "publish", result: `${tag} 초안 생성(자산 검증 뒤 desktop-release 가 발행)`, commit: commit.slice(0, 9) };
}

function prBody(version, kind, notes) {
  const why = kind === "minor" ? "기능 또는 깨지는 변경" : "버그·정리";
  return [
    "이 PR 은 **자동 제안**이다. 머지하는 순간이 릴리스 결정이다.",
    "",
    `- 다음 버전: \`${version}\` (${why}) — \`package.json\`·\`package-lock.json\` 범프 + \`CHANGELOG.md\` 항목`,
    `- 머지하면 \`scripts/release-auto.mjs\` 가 태그 \`v${version}\` 과 GitHub Release 를 만든다`,
    `- 지금 손으로 내려면: \`npm run release -- --${kind}\``,
    "",
    "---",
    "",
    notes,
  ].join("\n");
}

/**
 * ② 제안 — 마지막 태그 이후 커밋으로 다음 버전을 정하고 release/next 브랜치를 다시 만든다.
 * 브랜치는 매번 origin/main 에서 다시 만들고, 트리가 같으면 아무것도 하지 않는다(멱등).
 */
function propose(args) {
  const base = "origin/main";
  const version = manifestVersionAt(base);
  if (!version) return { step: "propose", result: "package.json 을 못 읽음" };
  const tag = nearestTag(base);
  const commits = commitsSince(base, tag);
  if (commits.length === 0) return { step: "propose", result: `${tag ?? "태그"} 이후 커밋 없음` };

  let hasShippedAppChanges = false;
  if (tag) {
    const rawDiff = git(["diff", "--name-only", `${tag}..${base}`], { allowFailure: true });
    if (rawDiff !== null) {
      const changedFiles = rawDiff.split("\n").map((line) => line.trim()).filter(Boolean);
      let packageManifestDiffOnlyVersion = true;
      let lockfileDiffOnlyVersion = true;
      if (changedFiles.includes("package.json")) {
        const beforePkg = git(["show", `${tag}:package.json`], { allowFailure: true });
        const afterPkg = git(["show", `${base}:package.json`], { allowFailure: true });
        packageManifestDiffOnlyVersion = isManifestDiffOnlyRootVersion(beforePkg, afterPkg);
      }
      if (changedFiles.includes("package-lock.json")) {
        const beforeLock = git(["show", `${tag}:package-lock.json`], { allowFailure: true });
        const afterLock = git(["show", `${base}:package-lock.json`], { allowFailure: true });
        lockfileDiffOnlyVersion = isManifestDiffOnlyRootVersion(beforeLock, afterLock);
      }
      hasShippedAppChanges = selectShippedAppFiles(changedFiles, { packageManifestDiffOnlyVersion, lockfileDiffOnlyVersion }).length > 0;
    }
  }

  const kind = args.kind ?? decideReleaseKind(commits, { hasShippedAppChanges });
  if (!kind) return { step: "propose", result: "낼 만한 변경 없음(문서·테스트·잡무만)" };

  // 긴 브랜치 병합이 package.json 버전을 태그보다 뒤로 되돌리면(실측 #1818 → 0.53.0, 태그는 v0.54.0)
  // 계산된 다음 태그가 이미 있다. 그때 멈추지 않고 태그 버전에서 이어서 올린다.
  const next = nextReleaseVersion(version, tag, kind);
  const nextTag = `v${next}`;
  if (hasTag(nextTag)) return { step: "propose", result: `${nextTag} 이미 있음` };

  const collected = collectReleaseItems(commits);
  let items = collected;
  if (args.useGh) {
    const prBodies = fetchPrBodiesBatch(collected.map((item) => item.prNumber).filter(Boolean));
    items = enrichReleaseItems(collected, (number) => (prBodies.has(number) ? prBodies.get(number) : fetchPrBody(number)));
  }
  const sections = buildReleaseSections(items);
  const notes = renderReleaseNotes({ version: next, date: localDate(), sections });
  if (args.dryRun) {
    return { step: "propose", result: `${nextTag} 제안(커밋 ${commits.length}건)`, dryRun: true, notes };
  }

  const scratch = join(tmpdir(), args.directMain ? "oprn-release-direct-main" : "oprn-release-next");
  if (existsSync(scratch)) rmSync(scratch, { recursive: true, force: true });
  git(["worktree", "prune"]);
  const baseSha = git(["rev-parse", base]);
  if (args.directMain && args.expectedBase && baseSha.toLowerCase() !== args.expectedBase.trim().toLowerCase()) {
    throw new Error(`origin/main 이동 감지 (${args.expectedBase.trim().slice(0, 9)} → ${baseSha.slice(0, 9)})`);
  }
  // 전체 워킹 트리(수 GB)를 체크아웃하지 않고 릴리스 파일 3개만 sparse-checkout 한다 — write-tree 해시는 전체 트리와 동일하다.
  if (args.directMain) {
    git(["worktree", "add", "--no-checkout", "--detach", scratch, baseSha]);
  } else {
    git(["worktree", "add", "--no-checkout", "--force", "-B", PROPOSE_BRANCH, scratch, base]);
  }
  let tree;
  let directCommitSha = null;
  try {
    git(["-C", scratch, "sparse-checkout", "set", "--no-cone", "/package.json", "/package-lock.json", "/CHANGELOG.md"]);
    git(["-C", scratch, "checkout", "--force", args.directMain ? baseSha : PROPOSE_BRANCH]);
    const touched = ["package.json", "CHANGELOG.md"];
    bumpManifestVersion(scratch, "package.json", version, next, 1);
    if (existsSync(join(scratch, "package-lock.json"))) {
      bumpManifestVersion(scratch, "package-lock.json", version, next, 2);
      touched.push("package-lock.json");
    }
    writeChangelog(scratch, notes);
    git(["-C", scratch, "add", "--", ...touched]);
    tree = git(["-C", scratch, "write-tree"]);
    if (!args.directMain) {
      const remoteTree = git(["rev-parse", `refs/remotes/origin/${PROPOSE_BRANCH}^{tree}`], { allowFailure: true });
      if (remoteTree && remoteTree === tree) {
        return { step: "propose", result: `${nextTag} 제안이 이미 열려 있음` };
      }
    }
    git(["-C", scratch, "commit", "-qm", `chore(release): ${nextTag}`]);
    if (args.directMain) {
      directCommitSha = git(["-C", scratch, "rev-parse", "HEAD"]);
      // 순수 fast-forward push 만 허용(절대 force 하지 않는다). 동시 머지로 거절되면 상위 스크립트가 PR 경로로 폴백한다.
      git(["-C", scratch, "push", "origin", "HEAD:refs/heads/main"]);
    } else {
      git(["push", "--force-with-lease", "origin", `${PROPOSE_BRANCH}:${PROPOSE_BRANCH}`]);
    }
  } finally {
    git(["worktree", "remove", "--force", scratch], { allowFailure: true });
  }

  if (args.directMain) {
    return { step: "propose", result: `${nextTag} main 직접 푸시`, version: next, commit: directCommitSha?.slice(0, 9) };
  }

  if (!args.useGh) return { step: "propose", result: `${nextTag} 브랜치 푸시(--no-gh)`, version: next };

  const head = PROPOSE_BRANCH_TITLE;
  const listed = gh(["pr", "list", "--head", head, "--state", "open", "--json", "number,body"], { allowFailure: true }) ?? "[]";
  const open = JSON.parse(listed || "[]");
  const title = `chore(release): ${nextTag}`;
  const bodyFile = join(tmpdir(), `oprn-release-pr-${next}.md`);
  writeFileSync(bodyFile, prBody(next, kind, notes));
  if (open.length === 0) {
    const url = gh(["pr", "create", "--base", "main", "--head", head, "--title", title, "--body-file", bodyFile]);
    return { step: "propose", result: `${nextTag} PR 생성`, version: next, pr: url.split("/").pop() };
  }
  const existing = open[0];
  const same = String(existing.body ?? "").trim() === readFileSync(bodyFile, "utf8").trim();
  if (!same) gh(["pr", "edit", String(existing.number), "--title", title, "--body-file", bodyFile]);
  return { step: "propose", result: same ? `${nextTag} PR 그대로` : `${nextTag} PR 갱신`, version: next, pr: `#${existing.number}` };
}

const args = parseArgs(process.argv.slice(2));
const results = [];
try {
  git(["fetch", "origin", "--tags", "--quiet"], { allowFailure: true });
  if (!args.skipPublish) results.push(publish(args));
  if (!args.skipPropose) results.push(propose(args));
} catch (error) {
  console.error(`[release-auto] ${error instanceof Error ? error.message : String(error)}`);
  process.exit(1);
}
for (const entry of results) {
  const extra = entry.pr ? ` · PR ${entry.pr}` : entry.commit ? ` · ${entry.commit}` : entry.version ? ` · ${entry.version}` : "";
  console.log(`[release-auto] ${entry.step}: ${entry.result}${extra}`);
  if (entry.notes) console.log(`\n${entry.notes}`);
}