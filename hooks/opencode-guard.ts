/**
 * Zero-dependency OpenCode plugin delegating tool.execute.before checks to hooks/guard.py.
 * Symlink into ~/.config/opencode/plugins/swe-guard.ts or .opencode/plugins/swe-guard.ts.
 */
import { spawnSync } from "node:child_process";
import { realpathSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const GUARD_PY = join(dirname(realpathSync(fileURLToPath(import.meta.url))), "guard.py");

function checkOrThrow(flag: "--check-cmd" | "--check-path", value: string): void {
  if (!value) return;
  const res = spawnSync("python3", ["-I", GUARD_PY, flag, value], { encoding: "utf8" });
  if (res.status === 2) {
    throw new Error((res.stderr || res.stdout || "Blocked by swe safety guard.").trim());
  }
}

interface OpenCodeToolInput {
  tool: string;
}

interface OpenCodeToolOutput {
  args?: Record<string, unknown>;
}

export const SweGuardPlugin = async () => ({
  "tool.execute.before": async (input: OpenCodeToolInput, output: OpenCodeToolOutput) => {
    const args = output?.args ?? {};
    const tool = (input?.tool ?? "").toLowerCase();

    if (tool === "bash") {
      checkOrThrow("--check-cmd", String(args.command ?? ""));
    } else if (tool === "edit" || tool === "write") {
      checkOrThrow("--check-path", String(args.filePath ?? args.path ?? ""));
    }
  },
});

export default SweGuardPlugin;
