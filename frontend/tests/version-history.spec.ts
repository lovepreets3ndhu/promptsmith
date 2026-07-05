import { BuilderPage } from "./pages/BuilderPage";
import { expect, test } from "./base";

test.describe("Version history", () => {
  test.beforeEach(async ({ page }) => {
    const builder = new BuilderPage(page);
    await builder.goto();
  });

  test('after first save, version list shows one item labelled "v1"', async ({
    page,
  }) => {
    const builder = new BuilderPage(page);
    await builder.typeSystemPrompt("Version one system");
    await builder.typeHumanPrompt("Version one human");
    await builder.setPromptName("Version History Prompt");
    await builder.savePrompt();

    await expect(page.getByTestId("version-item-1")).toBeVisible();
    await expect(page.getByTestId("version-item-1")).toContainText("v1");
  });

  test("after second save, version list shows two items", async ({ page }) => {
    const builder = new BuilderPage(page);
    await builder.typeSystemPrompt("First version");
    await builder.typeHumanPrompt("Human");
    await builder.setPromptName("Two Version Prompt");
    await builder.savePrompt();
    await builder.typeSystemPrompt("Second version");
    await builder.savePrompt();

    await expect(page.getByTestId("version-item-1")).toBeVisible();
    await expect(page.getByTestId("version-item-2")).toBeVisible();
  });

  test('clicking "Restore v1" loads v1 content into the editor', async ({
    page,
  }) => {
    const builder = new BuilderPage(page);
    await builder.typeSystemPrompt("Original v1 system");
    await builder.typeHumanPrompt("Original v1 human");
    await builder.setPromptName("Restore Prompt");
    await builder.savePrompt();
    await builder.typeSystemPrompt("Changed v2 system");
    await builder.typeHumanPrompt("Changed v2 human");
    await builder.savePrompt();

    await page.getByTestId("restore-version-1").click();
    await expect(builder.systemPromptEditor()).toHaveValue("Original v1 system");
    await expect(builder.humanPromptEditor()).toHaveValue("Original v1 human");
  });

  test("editor shows v1 system prompt text after restore", async ({ page }) => {
    const builder = new BuilderPage(page);
    await builder.typeSystemPrompt("Restore me system");
    await builder.typeHumanPrompt("Human");
    await builder.setPromptName("Restore System Prompt");
    await builder.savePrompt();
    await builder.typeSystemPrompt("Newer system");
    await builder.savePrompt();

    await page.getByTestId("restore-version-1").click();
    await expect(builder.systemPromptEditor()).toHaveValue("Restore me system");
  });

  test("version diff panel shows lines removed in red and lines added in green", async ({
    page,
  }) => {
    const builder = new BuilderPage(page);
    await builder.typeSystemPrompt("Line one\nLine two");
    await builder.typeHumanPrompt("Human v1");
    await builder.setPromptName("Diff Prompt");
    await builder.savePrompt();
    await builder.typeSystemPrompt("Line one\nLine three");
    await builder.typeHumanPrompt("Human v2");
    await builder.savePrompt();

    await page.getByTestId("version-select-1").click();
    await expect(page.getByTestId("version-diff-panel")).toBeVisible();
    await expect(
      page.getByTestId("version-diff-panel").locator(".bg-red-100").first(),
    ).toBeVisible();
    await expect(
      page.getByTestId("version-diff-panel").locator(".bg-green-100").first(),
    ).toBeVisible();
  });

  test('tagging a version as "stable" shows a green stable badge on that item', async ({
    page,
  }) => {
    const builder = new BuilderPage(page);
    await builder.typeSystemPrompt("Stable system");
    await builder.typeHumanPrompt("Stable human");
    await builder.setPromptName("Stable Tag Prompt");
    await builder.savePrompt();

    await page.getByTestId("tag-stable-1").click();
    const tagBadge = page.getByTestId("version-tag-1");
    await expect(tagBadge).toHaveText("stable");
    await expect(tagBadge).toHaveClass(/bg-green-100/);
  });
});
