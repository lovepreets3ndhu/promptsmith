export default async function globalTeardown(): Promise<void> {
  const pid = process.env.E2E_BACKEND_PID;
  if (!pid) {
    return;
  }

  try {
    process.kill(Number(pid), "SIGTERM");
  } catch {
    // process may already be stopped
  }
}
