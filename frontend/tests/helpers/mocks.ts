import type { Page } from "@playwright/test";

interface MockOutputOptions {
  model: string;
  outputText?: string;
  responseTimeMs?: number;
  autoScore?: number;
  judgeModel?: string;
  manualScore?: number | null;
  outputId?: string;
  error?: string;
}

export function buildMockRunResponse(outputs: MockOutputOptions[]): string {
  return JSON.stringify({
    run_id: "e2e-run-id",
    outputs: outputs.map((output, index) => ({
      id: output.outputId ?? `output-${output.model}-${index}`,
      run_id: "e2e-run-id",
      model_name: output.model,
      output_text: output.outputText ?? `Mock response from ${output.model}`,
      response_time_ms: output.responseTimeMs ?? 120,
      manual_score: output.manualScore ?? null,
      auto_score: output.autoScore ?? 8.0,
      score_breakdown: output.error
        ? null
        : {
            relevance: 8.0,
            clarity: 8.0,
            completeness: 8.0,
            judge_model:
              output.judgeModel ??
              (output.model === "groq"
                ? "gemini-1.5-flash"
                : "llama3-70b-8192"),
          },
      error: output.error ?? null,
    })),
  });
}

export async function mockRunApi(
  page: Page,
  outputs: MockOutputOptions[],
): Promise<void> {
  await page.route("**/api/runs", async (route) => {
    if (route.request().method() !== "POST") {
      await route.continue();
      return;
    }
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: buildMockRunResponse(outputs),
    });
  });
}

export async function mockRunApiError(page: Page): Promise<void> {
  await page.route("**/api/runs", async (route) => {
    if (route.request().method() !== "POST") {
      await route.continue();
      return;
    }
    await route.fulfill({
      status: 500,
      contentType: "application/json",
      body: JSON.stringify({ detail: "Internal server error" }),
    });
  });
}

export async function mockRunApiSlow(
  page: Page,
  delayMs: number,
  outputs: MockOutputOptions[],
): Promise<void> {
  await page.route("**/api/runs", async (route) => {
    if (route.request().method() !== "POST") {
      await route.continue();
      return;
    }
    await new Promise((resolve) => setTimeout(resolve, delayMs));
    await route.fulfill({
      status: 200,
      contentType: "application/json",
      body: buildMockRunResponse(outputs),
    });
  });
}

export async function saveMinimalPrompt(
  page: Page,
  options?: { name?: string; category?: string; system?: string; human?: string },
): Promise<void> {
  const uniqueSuffix = Date.now().toString(36);
  const name = options?.name ?? `E2E Test Prompt ${uniqueSuffix}`;
  const system = options?.system ?? "You are a helpful {{role}} assistant.";
  const human = options?.human ?? "Help with {{topic}}.";

  await page.goto("/builder");
  await page.getByTestId("prompt-name-input").fill(name);
  if (options?.category) {
    await page.locator('input[placeholder="e.g. support"]').fill(options.category);
  }
  await page.getByTestId("system-prompt-editor").fill(system);
  await page.getByTestId("human-prompt-editor").fill(human);
  await page.getByTestId("save-prompt-button").click();
  await page.getByTestId("version-badge").waitFor({ state: "visible" });
}
