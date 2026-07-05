import { mockRunApi, saveMinimalPrompt } from "./helpers/mocks";
import { LibraryPage } from "./pages/LibraryPage";
import { RunnerPage } from "./pages/RunnerPage";
import { expect, test } from "./base";

test.describe("Auto scoring", () => {
  test.beforeEach(async ({ page }) => {
    await saveMinimalPrompt(page);
    await mockRunApi(page, [
      { model: "groq", autoScore: 8.2, judgeModel: "gemini-1.5-flash" },
      { model: "gemini", autoScore: 7.5, judgeModel: "llama3-70b-8192" },
      { model: "cohere", autoScore: 9.1, judgeModel: "llama3-70b-8192" },
    ]);
  });

  test("after run, auto score is displayed on each output card", async ({
    page,
  }) => {
    const runner = new RunnerPage(page);
    await runner.selectModel("groq");
    await runner.selectModel("gemini");
    await runner.selectModel("cohere");
    await runner.clickRun();
    await runner.waitForOutputs(["groq", "gemini", "cohere"]);

    await expect(page.getByTestId("auto-score-groq")).toBeVisible();
    await expect(page.getByTestId("auto-score-gemini")).toBeVisible();
    await expect(page.getByTestId("auto-score-cohere")).toBeVisible();
  });

  test("score value is between 0.0 and 10.0", async ({ page }) => {
    const runner = new RunnerPage(page);
    await runner.selectModel("groq");
    await runner.clickRun();
    await runner.waitForOutputs(["groq"]);
    const score = await runner.getAutoScore("groq");
    expect(score).toBeGreaterThanOrEqual(0);
    expect(score).toBeLessThanOrEqual(10);
  });

  test("judge model label is shown below score", async ({ page }) => {
    const runner = new RunnerPage(page);
    await runner.selectModel("groq");
    await runner.clickRun();
    await runner.waitForOutputs(["groq"]);
    await expect(page.getByTestId("judge-model-groq")).toBeVisible();
  });

  test('Groq output card does not show "groq" in judge model label', async ({
    page,
  }) => {
    const runner = new RunnerPage(page);
    await runner.selectModel("groq");
    await runner.clickRun();
    await runner.waitForOutputs(["groq"]);
    const judge = await runner.getJudgeModel("groq");
    expect(judge.toLowerCase()).not.toContain("groq");
  });

  test('Gemini output card does not show "gemini" in judge model label', async ({
    page,
  }) => {
    const runner = new RunnerPage(page);
    await runner.selectModel("gemini");
    await runner.clickRun();
    await runner.waitForOutputs(["gemini"]);
    const judge = await runner.getJudgeModel("gemini");
    expect(judge.toLowerCase()).not.toContain("gemini");
  });
});

test.describe("Manual scoring", () => {
  test.beforeEach(async ({ page }) => {
    await saveMinimalPrompt(page);
    await mockRunApi(page, [
      { model: "groq", outputId: "persist-output-1" },
    ]);
  });

  test("clicking 3rd star sets manual score to 3 stars filled", async ({
    page,
  }) => {
    const runner = new RunnerPage(page);
    await runner.selectModel("groq");
    await runner.clickRun();
    await runner.waitForOutputs(["groq"]);
    await runner.rateOutput("groq", 3);

    const filledStars = page
      .getByTestId("star-rating-groq")
      .locator(".fill-yellow-400");
    await expect(filledStars).toHaveCount(3);
  });

  test("clicking 5th star sets manual score to 5 stars filled", async ({
    page,
  }) => {
    const runner = new RunnerPage(page);
    await runner.selectModel("groq");
    await runner.clickRun();
    await runner.waitForOutputs(["groq"]);
    await runner.rateOutput("groq", 5);

    const filledStars = page
      .getByTestId("star-rating-groq")
      .locator(".fill-yellow-400");
    await expect(filledStars).toHaveCount(5);
  });

  test("after rating and refreshing, rating persists", async ({ page }) => {
    let persistedScore = 0;

    await page.route("**/api/outputs/*/score", async (route) => {
      const body = route.request().postDataJSON() as { score: number };
      persistedScore = body.score;
      await route.fulfill({
        status: 200,
        contentType: "application/json",
        body: JSON.stringify({
          id: "persist-output-1",
          manual_score: body.score,
        }),
      });
    });

    const runner = new RunnerPage(page);
    await runner.selectModel("groq");
    await runner.clickRun();
    await runner.waitForOutputs(["groq"]);
    await runner.rateOutput("groq", 5);

    const promptName = await page.getByTestId("prompt-name-input").inputValue();
    await page.reload();

    const library = new LibraryPage(page);
    await library.goto();
    await library.openPrompt(promptName);

    await page.unroute("**/api/runs");
    await mockRunApi(page, [
      {
        model: "groq",
        outputId: "persist-output-1",
        manualScore: persistedScore,
      },
    ]);

    await runner.selectModel("groq");
    await runner.clickRun();
    await runner.waitForOutputs(["groq"]);

    const filledStars = page
      .getByTestId("star-rating-groq")
      .locator(".fill-yellow-400");
    await expect(filledStars).toHaveCount(5);
  });
});

test.describe("Winner badge", () => {
  test("after all three models run, a winner badge shows the highest scoring model", async ({
    page,
  }) => {
    await saveMinimalPrompt(page);
    await mockRunApi(page, [
      { model: "groq", autoScore: 7.0 },
      { model: "gemini", autoScore: 8.5 },
      { model: "cohere", autoScore: 6.0 },
    ]);

    const runner = new RunnerPage(page);
    await runner.selectModel("groq");
    await runner.selectModel("gemini");
    await runner.selectModel("cohere");
    await runner.clickRun();
    await runner.waitForOutputs(["groq", "gemini", "cohere"]);

    await expect(runner.winnerBadge()).toBeVisible();
    await expect(runner.winnerBadge()).toContainText("Gemini");
  });

  test("winner badge shows the model name and score", async ({ page }) => {
    await saveMinimalPrompt(page);
    await mockRunApi(page, [
      { model: "groq", autoScore: 6.0 },
      { model: "gemini", autoScore: 9.2 },
      { model: "cohere", autoScore: 7.0 },
    ]);

    const runner = new RunnerPage(page);
    await runner.selectModel("groq");
    await runner.selectModel("gemini");
    await runner.selectModel("cohere");
    await runner.clickRun();
    await runner.waitForOutputs(["groq", "gemini", "cohere"]);

    await expect(runner.winnerBadge()).toContainText("9.2/10");
    await expect(runner.winnerBadge()).toContainText("Gemini");
  });
});
