import { BuilderPage } from "./pages/BuilderPage";
import { LibraryPage } from "./pages/LibraryPage";
import { expect, test } from "./base";

test.describe("Variable detection", () => {
  test.beforeEach(async ({ page }) => {
    const builder = new BuilderPage(page);
    await builder.goto();
  });

  test("typing {{topic}} in system prompt adds topic to variable panel", async ({
    page,
  }) => {
    const builder = new BuilderPage(page);
    await builder.typeSystemPrompt("Write about {{topic}}");
    await expect(page.getByTestId("variable-entry-topic")).toBeVisible();
  });

  test("typing {{topic}} twice only shows one variable entry", async ({
    page,
  }) => {
    const builder = new BuilderPage(page);
    await builder.typeSystemPrompt("{{topic}} and {{topic}} again");
    const variables = await builder.getDetectedVariables();
    expect(variables).toEqual(["topic"]);
  });

  test("deleting {{topic}} from the prompt removes it from variable panel", async ({
    page,
  }) => {
    const builder = new BuilderPage(page);
    await builder.typeSystemPrompt("{{topic}}");
    await expect(page.getByTestId("variable-entry-topic")).toBeVisible();
    await builder.typeSystemPrompt("No variables here");
    await expect(page.getByTestId("variable-entry-topic")).toHaveCount(0);
  });

  test("multiple variables {{a}} and {{b}} both appear in variable panel", async ({
    page,
  }) => {
    const builder = new BuilderPage(page);
    await builder.typeSystemPrompt("{{a}} and {{b}}");
    const variables = await builder.getDetectedVariables();
    expect(variables.sort()).toEqual(["a", "b"]);
  });

  test("variable names with underscores {{my_var}} are detected correctly", async ({
    page,
  }) => {
    const builder = new BuilderPage(page);
    await builder.typeSystemPrompt("Value: {{my_var}}");
    const variables = await builder.getDetectedVariables();
    expect(variables).toContain("my_var");
  });
});

test.describe("Saving", () => {
  test.beforeEach(async ({ page }) => {
    const builder = new BuilderPage(page);
    await builder.goto();
  });

  test("saving with a name shows version badge v1", async ({ page }) => {
    const builder = new BuilderPage(page);
    await builder.typeSystemPrompt("System prompt");
    await builder.typeHumanPrompt("Human prompt");
    await builder.setPromptName("My First Prompt");
    await builder.savePrompt();
    await expect(builder.versionBadge()).toHaveText("v1");
  });

  test("saving again shows version badge v2", async ({ page }) => {
    const builder = new BuilderPage(page);
    await builder.typeSystemPrompt("System v1");
    await builder.typeHumanPrompt("Human v1");
    await builder.setPromptName("Versioned Prompt");
    await builder.savePrompt();
    await expect(builder.versionBadge()).toHaveText("v1");
    await builder.typeSystemPrompt("System v2");
    await builder.savePrompt();
    await expect(builder.versionBadge()).toHaveText("v2");
  });

  test("saving without a name shows a validation error", async ({ page }) => {
    const builder = new BuilderPage(page);
    await builder.typeSystemPrompt("System");
    await builder.typeHumanPrompt("Human");
    await expect(page.getByTestId("name-validation-hint")).toContainText(
      "Prompt name is required",
    );
  });

  test("saving with empty system prompt shows a validation error", async ({
    page,
  }) => {
    const builder = new BuilderPage(page);
    await builder.typeHumanPrompt("Human only");
    await builder.setPromptName("No System");
    await builder.savePrompt();
    await expect(page.getByTestId("save-error-banner")).toContainText(
      "System prompt is required",
    );
  });

  test("save button is disabled when prompt name is empty", async ({ page }) => {
    const builder = new BuilderPage(page);
    await builder.typeSystemPrompt("System");
    await builder.typeHumanPrompt("Human");
    await expect(builder.saveButton()).toBeDisabled();
  });
});

test.describe("Loading", () => {
  test("navigating to library and clicking a prompt loads it into the editor", async ({
    page,
  }) => {
    const builder = new BuilderPage(page);
    await builder.goto();
    await builder.typeSystemPrompt("Loaded system");
    await builder.typeHumanPrompt("Loaded human");
    await builder.setPromptName("Load Test Prompt");
    await builder.savePrompt();

    const library = new LibraryPage(page);
    await library.goto();
    await library.openPrompt("Load Test Prompt");

    await expect(page).toHaveURL(/\/builder\?promptId=/);
    await expect(builder.systemPromptEditor()).toHaveValue("Loaded system");
  });

  test("loaded prompt shows correct system and human prompt text", async ({
    page,
  }) => {
    const builder = new BuilderPage(page);
    await builder.goto();
    await builder.typeSystemPrompt("System for load");
    await builder.typeHumanPrompt("Human for load");
    await builder.setPromptName("Prompt Text Check");
    await builder.savePrompt();

    const library = new LibraryPage(page);
    await library.goto();
    await library.openPrompt("Prompt Text Check");

    await expect(builder.systemPromptEditor()).toHaveValue("System for load");
    await expect(builder.humanPromptEditor()).toHaveValue("Human for load");
  });

  test("loaded prompt shows its detected variables", async ({ page }) => {
    const builder = new BuilderPage(page);
    await builder.goto();
    await builder.typeSystemPrompt("Hello {{customer}}");
    await builder.typeHumanPrompt("Fix {{issue}}");
    await builder.setPromptName("Variable Load Prompt");
    await builder.savePrompt();

    const library = new LibraryPage(page);
    await library.goto();
    await library.openPrompt("Variable Load Prompt");

    const variables = await builder.getDetectedVariables();
    expect(variables.sort()).toEqual(["customer", "issue"]);
  });
});
