import { saveMinimalPrompt } from "./helpers/mocks";
import { BuilderPage } from "./pages/BuilderPage";
import { LibraryPage } from "./pages/LibraryPage";
import { RunnerPage } from "./pages/RunnerPage";
import { expect, test } from "./base";

test.describe("API interception", () => {
  test("intercept POST /api/runs returning 500 — error card shown per model", async ({
    page,
  }) => {
    await saveMinimalPrompt(page);

    await page.route("**/api/runs", async (route) => {
      if (route.request().method() !== "POST") {
        await route.continue();
        return;
      }
      await route.fulfill({
        status: 500,
        contentType: "application/json",
        body: JSON.stringify({ detail: "Run failed" }),
      });
    });

    const runner = new RunnerPage(page);
    await runner.selectModel("groq");
    await runner.clickRun();
    await expect(runner.errorCard("groq")).toBeVisible({ timeout: 10_000 });
  });

  test("intercept POST /api/prompts returning 500 — error banner shown in builder", async ({
    page,
  }) => {
    const builder = new BuilderPage(page);
    await builder.goto();

    await page.route("**/api/prompts", async (route) => {
      if (route.request().method() !== "POST") {
        await route.continue();
        return;
      }
      await route.fulfill({
        status: 500,
        contentType: "application/json",
        body: JSON.stringify({ detail: "Save failed" }),
      });
    });

    await builder.typeSystemPrompt("System");
    await builder.typeHumanPrompt("Human");
    await builder.setPromptName("Fail Save");
    await builder.savePrompt();
    await expect(page.getByTestId("save-error-banner")).toBeVisible();
    await expect(page.getByTestId("save-error-banner")).toContainText(
      "Save failed",
    );
  });

  test("intercept GET /api/prompts returning empty — library shows empty state", async ({
    page,
  }) => {
    await page.route("**/api/prompts", async (route) => {
      if (route.request().method() !== "GET") {
        await route.continue();
        return;
      }
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify([]),
      });
    });

    const library = new LibraryPage(page);
    await library.goto();
    await expect(library.emptyState()).toBeVisible();
  });

  test("intercept GET /api/runs returning slow response — loading state visible during delay, outputs appear after", async ({
    page,
  }) => {
    await saveMinimalPrompt(page);

    await page.route("**/api/runs", async (route) => {
      if (route.request().method() !== "POST") {
        await route.continue();
        return;
      }
      await new Promise((resolve) => setTimeout(resolve, 2000));
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({
          run_id: "slow-intercept-run",
          outputs: [
            {
              id: "slow-out",
              run_id: "slow-intercept-run",
              model_name: "groq",
              output_text: "Slow intercepted output",
              response_time_ms: 2100,
              manual_score: null,
              auto_score: 7.0,
              score_breakdown: {
                relevance: 7.0,
                clarity: 7.0,
                completeness: 7.0,
                judge_model: "gemini-1.5-flash",
              },
            },
          ],
        }),
      });
    });

    const runner = new RunnerPage(page);
    await runner.selectModel("groq");
    const loadingVisible = page
      .getByTestId("loading-indicator-groq")
      .waitFor({ state: "visible", timeout: 3000 });
    await runner.clickRun();
    await loadingVisible;
    await runner.waitForOutputs(["groq"]);
    await expect(page.getByTestId("output-text-groq")).toContainText(
      "Slow intercepted output",
    );
  });
});
