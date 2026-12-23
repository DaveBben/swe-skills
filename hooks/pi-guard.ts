/**
 * Zero-dependency Pi extension delegating tool_call safety checks to hooks/guard.py.
 * Loaded automatically when installed via `pi install git:github.com/DaveBben/swe-skills`
 * or `pi -e ./hooks/pi-guard.ts`.
 */
import { spawnSync } from "node:child_process";
import { realpathSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const GUARD_PY = join(dirname(realpathSync(fileURLToPath(import.meta.url))), "guard.py");

function runGuard(flag: "--check-cmd" | "--check-path", value: string): string | null {
  if (!value) return null;
  const res = spawnSync("python3", ["-I", GUARD_PY, flag, value], { encoding: "utf8" });
  if (res.status === 2) {
    return (res.stderr || res.stdout || "Blocked by swe safety guard.").trim();
  }
  return null;
}

interface PiToolCallEvent {
  toolName: string;
  input?: Record<string, unknown>;
}

interface PiExtensionAPI {
  on(
    event: "tool_call",
    handler: (event: PiToolCallEvent) => Promise<{ block: true; reason: string } | undefined>,
  ): void;
}

export default function (pi: PiExtensionAPI) {
  pi.on("tool_call", async (event) => {
    const input = event.input ?? {};
    let reason: string | null = null;

    if (event.toolName === "bash") {
      reason = runGuard("--check-cmd", String(input.command ?? ""));
    } else if (event.toolName === "edit" || event.toolName === "write") {
      reason = runGuard("--check-path", String(input.path ?? input.filePath ?? ""));
    }

    return reason ? { block: true, reason } : undefined;
  });
}
