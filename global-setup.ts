import { type ChildProcess, spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

const BACKEND_DIR = path.join(process.cwd(), "backend");
const BACKEND_PORT = "8791";
const HEALTH_URL = `http://127.0.0.1:${BACKEND_PORT}/api/health`;
const MAX_ATTEMPTS = 120;
const POLL_MS = 500;

async function waitForBackend(): Promise<void> {
  for (let attempt = 0; attempt < MAX_ATTEMPTS; attempt += 1) {
    try {
      const response = await fetch(HEALTH_URL);
      if (response.ok) {
        return;
      }
    } catch {
      // backend not ready yet
    }
    await new Promise((resolve) => setTimeout(resolve, POLL_MS));
  }
  throw new Error("FastAPI backend did not become healthy in time");
}

export default async function globalSetup(): Promise<void> {
  fs.mkdirSync(path.join(BACKEND_DIR, "data"), { recursive: true });

  const backendProcess = spawn(
    "python",
    ["-m", "uvicorn", "main:app", "--host", "127.0.0.1", `--port`, BACKEND_PORT],
    {
      cwd: BACKEND_DIR,
      env: {
        ...process.env,
        ENVIRONMENT: "test",
        DATABASE_URL: "sqlite+aiosqlite:///./data/e2e_test.db",
        GROQ_API_KEY: process.env.GROQ_API_KEY ?? "test-groq-key",
        GEMINI_API_KEY: process.env.GEMINI_API_KEY ?? "test-gemini-key",
        COHERE_API_KEY: process.env.COHERE_API_KEY ?? "test-cohere-key",
        ALLOWED_ORIGIN: "http://localhost:5173",
      },
      stdio: "pipe",
      shell: process.platform === "win32",
    },
  );

  backendProcess.stdout?.on("data", (chunk: Buffer) => {
    process.stdout.write(`[backend] ${chunk.toString()}`);
  });
  backendProcess.stderr?.on("data", (chunk: Buffer) => {
    process.stderr.write(`[backend] ${chunk.toString()}`);
  });

  process.env.E2E_BACKEND_PID = String(backendProcess.pid ?? "");

  await waitForBackend();
}
