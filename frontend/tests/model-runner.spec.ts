import { mockRunApi, mockRunApiError, saveMinimalPrompt } from "./helpers/mocks";
import { BuilderPage } from "./pages/BuilderPage";
import { RunnerPage } from "./pages/RunnerPage";
import { expect, test } from "./base";

test.describe("Model selection", () => {
  test.beforeEach(async ({ page }) => {
    await page.goto("/builder");
  });

  test("all three models are deselected by default", async ({ page }) => {
    const runner = new RunnerPage(page);
    for (const model of ["groq", "gemini", "cohere"] as const) {
      const className = await runner.modelToggle(model).getAttribute("class");
      expect(className).not.toContain("border-purple-500");
    }
  });

  test("clicking Groq toggle enables it — card gets active style", async ({
    page,
  }) => {
    const runner = new RunnerPage(page);
    await runner.selectModel("groq");
    const className = await runner.modelToggle("groq").getAttribute("class");
    expect(className).toContain("border-purple-500");
  });

  test("clicking enabled Groq again disables it", async ({ page }) => {
    const runner = new RunnerPage(page);
    await runner.selectModel("groq");
    await runner.deselectModel("groq");
    const className = await runner.modelToggle("groq").getAttribute("class");
    expect(className).not.toContain("border-purple-500");
  });

  test("run button is disabled when no models are selected", async ({ page }) => {
    await saveMinimalPrompt(page);
    const runner = new RunnerPage(page);
    await expect(runner.runButton()).toBeDisabled();
  });

  test("run button is disabled when system prompt is empty", async ({
    page,
  }) => {
    const builder = new BuilderPage(page);
    await builder.goto();
    await builder.typeHumanPrompt("Human only");
    await builder.setPromptName("Empty System Run");
    await builder.savePrompt();

    const runner = new RunnerPage(page);
    await runner.selectModel("groq");
    await builder.typeSystemPrompt("");
    await expect(runner.runButton()).toBeDisabled();
  });

  test("run button is enabled when at least one model selected and prompts filled", async ({
    page,
  }) => {
    await saveMinimalPrompt(page);
    const runner = new RunnerPage(page);
    await runner.selectModel("groq");
    await expect(runner.runButton()).toBeEnabled();
  });
});

test.describe("Running", () => {
  test.beforeEach(async ({ page }) => {
    await saveMinimalPrompt(page);
    await mockRunApi(page, [{ model: "groq" }]);
  });

  test("clicking Run with Groq selected shows loading state on Groq output card", async ({
    page,
  }) => {
    await page.unroute("**/api/runs");
    await page.route("**/api/runs", async (route) => {
      if (route.request().method() !== "POST") {
        await route.continue();
        return;
      }
      await new Promise((resolve) => setTimeout(resolve, 1500));
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({
          run_id: "slow-run",
          outputs: [
            {
              id: "out-groq",
              run_id: "slow-run",
              model_name: "groq",
              output_text: "Delayed response",
              response_time_ms: 200,
              manual_score: null,
              auto_score: 7.5,
              score_breakdown: {
                relevance: 7.5,
                clarity: 7.5,
                completeness: 7.5,
                judge_model: "gemini-1.5-flash",
              },
            },
          ],
        }),
      });
    });

    const runner = new RunnerPage(page);
    await runner.selectModel("groq");
    const loadingPromise = page
      .getByTestId("loading-indicator-groq")
      .waitFor({ state: "visible", timeout: 3000 });
    await runner.clickRun();
    await loadingPromise;
    await runner.waitForOutputs(["groq"]);
  });

  test("after run completes, Groq output card shows text content", async ({
    page,
  }) => {
    const runner = new RunnerPage(page);
    await runner.selectModel("groq");
    await runner.clickRun();
    await runner.waitForOutputs(["groq"]);
    const text = await runner.getOutputText("groq");
    expect(text.length).toBeGreaterThan(0);
  });

  test("running with all three models shows three output cards", async ({
    page,
  }) => {
    await page.unroute("**/api/runs");
    await mockRunApi(page, [
      { model: "groq" },
      { model: "gemini" },
      { model: "cohere" },
    ]);

    const runner = new RunnerPage(page);
    await runner.selectModel("groq");
    await runner.selectModel("gemini");
    await runner.selectModel("cohere");
    await runner.clickRun();
    await runner.waitForOutputs(["groq", "gemini", "cohere"]);
    await expect(runner.outputCard("groq")).toBeVisible();
    await expect(runner.outputCard("gemini")).toBeVisible();
    await expect(runner.outputCard("cohere")).toBeVisible();
  });

  test("response time chip appears on each output card after run", async ({
    page,
  }) => {
    const runner = new RunnerPage(page);
    await runner.selectModel("groq");
    await runner.clickRun();
    await runner.waitForOutputs(["groq"]);
    const responseTime = await runner.getResponseTime("groq");
    expect(responseTime).toBeGreaterThan(0);
  });

  test("error card appears if a model fails (intercept API and return 500)", async ({
    page,
  }) => {
    await page.unroute("**/api/runs");
    await mockRunApiError(page);

    const runner = new RunnerPage(page);
    await runner.selectModel("groq");
    await runner.clickRun();
    await expect(runner.errorCard("groq")).toBeVisible({ timeout: 10_000 });
  });
});
