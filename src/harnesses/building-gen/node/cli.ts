/**
 * npm run harness -- building-gen <verb> [options]
 * (호환 별칭: npm run harness -- building-kit <stage> [options])
 *
 * 통합 4대 동사 + 레거시 building-kit 단계를 모두 src/harnesses/building-gen/cli.py 로 넘긴다.
 *   status [theme]
 *   parts   list | palette | validate | draw | dry | gate | projection ...
 *   combine catalog | plan | build | verify ...
 *   vqa     sheet | review | finish | pick | reject | village | objgate ...
 *   pack    <build-dir> --out <pack-dir> [--id <id>] [--title <title>] ...
 *   (레거시 pass-through: palette|validate|list|draw|dry|gate|assemble|finish|review|sheet|pick|reject|objgate|village|projection)
 */
import { spawnSync } from "node:child_process";
import { resolve } from "node:path";

export async function run(argv: string[]): Promise<number> {
  const script = resolve(import.meta.dirname, "../cli.py");
  const result = spawnSync("python3", [script, ...argv], { stdio: "inherit" });
  return result.status ?? 1;
}
