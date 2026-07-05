import { BuilderPage } from "./pages/BuilderPage";
import { LibraryPage } from "./pages/LibraryPage";
import { expect, test } from "./base";

test.describe("Library", () => {
  test("library page shows empty state when no prompts saved", async ({
    page,
  }) => {
    const library = new LibraryPage(page);
    await library.goto();
    await expect(page.getByText("Loading prompts...")).toHaveCount(0, {
      timeout: 10_000,
    });
    await expect(library.emptyState()).toBeVisible();
    await expect(library.emptyState()).toContainText("No prompts saved yet");
  });

  test("after saving a prompt from builder it appears in library", async ({
    page,
  }) => {
    const builder = new BuilderPage(page);
    await builder.goto();
    await builder.typeSystemPrompt("Library system");
    await builder.typeHumanPrompt("Library human");
    await builder.setPromptName("Library Appear Prompt");
    await builder.savePrompt();

    const library = new LibraryPage(page);
    await library.goto();
    await expect(
      library.promptCards().filter({ hasText: "Library Appear Prompt" }),
    ).toBeVisible();
  });

  test("search by prompt name filters visible cards", async ({ page }) => {
    const builder = new BuilderPage(page);
    await builder.goto();
    await builder.typeSystemPrompt("System");
    await builder.typeHumanPrompt("Human");
    await builder.setPromptName("Alpha Search Prompt");
    await builder.savePrompt();

    await builder.goto();
    await builder.typeSystemPrompt("System");
    await builder.typeHumanPrompt("Human");
    await builder.setPromptName("Beta Other Prompt");
    await builder.savePrompt();

    const library = new LibraryPage(page);
    await library.goto();
    await library.searchPrompts("Alpha");
    await expect(library.promptCards()).toHaveCount(1);
    await expect(library.promptCards()).toContainText("Alpha Search Prompt");
  });

  test("search with no match shows empty state message", async ({ page }) => {
    const builder = new BuilderPage(page);
    await builder.goto();
    await builder.typeSystemPrompt("System");
    await builder.typeHumanPrompt("Human");
    await builder.setPromptName("Findable Prompt");
    await builder.savePrompt();

    const library = new LibraryPage(page);
    await library.goto();
    await library.searchPrompts("zzznomatch");
    await expect(library.emptyState()).toContainText("No prompts match");
  });

  test("filtering by category shows only matching prompts", async ({ page }) => {
    const builder = new BuilderPage(page);
    await builder.goto();
    await builder.typeSystemPrompt("System");
    await builder.typeHumanPrompt("Human");
    await builder.setPromptName("Support Prompt");
    await page.locator('input[placeholder="e.g. support"]').fill("support");
    await builder.savePrompt();

    await builder.goto();
    await builder.typeSystemPrompt("System");
    await builder.typeHumanPrompt("Human");
    await builder.setPromptName("Sales Prompt");
    await page.locator('input[placeholder="e.g. support"]').fill("sales");
    await builder.savePrompt();

    const library = new LibraryPage(page);
    await library.goto();
    await library.filterByCategory("support");
    await expect(library.promptCards()).toHaveCount(1);
    await expect(library.promptCards()).toContainText("Support Prompt");
  });

  test("clicking a prompt card navigates to builder with that prompt loaded", async ({
    page,
  }) => {
    const builder = new BuilderPage(page);
    await builder.goto();
    await builder.typeSystemPrompt("Card click system");
    await builder.typeHumanPrompt("Card click human");
    await builder.setPromptName("Card Navigation Prompt");
    await builder.savePrompt();

    const library = new LibraryPage(page);
    await library.goto();
    await library.openPrompt("Card Navigation Prompt");

    await expect(page).toHaveURL(/\/builder\?promptId=/);
    await expect(builder.systemPromptEditor()).toHaveValue("Card click system");
  });
});
