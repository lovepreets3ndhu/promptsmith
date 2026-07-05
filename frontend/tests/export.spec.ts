import { BuilderPage } from "./pages/BuilderPage";
import { expect, test } from "./base";

test.describe("Export panel", () => {
  test.beforeEach(async ({ page }) => {
    const builder = new BuilderPage(page);
    await builder.goto();
    await builder.typeSystemPrompt("You are a helpful assistant for {{company}}.");
    await builder.typeHumanPrompt("Help with {{topic}} today.");
    await builder.fillVariable("company", "Acme Corp");
    await builder.fillVariable("topic", "billing");
  });

  test("export panel has three tabs: Python, TypeScript, curl", async ({
    page,
  }) => {
    await expect(page.getByTestId("export-tab-python")).toBeVisible();
    await expect(page.getByTestId("export-tab-typescript")).toBeVisible();
    await expect(page.getByTestId("export-tab-curl")).toBeVisible();
  });

  test("Python tab is active by default", async ({ page }) => {
    await expect(page.getByTestId("export-tab-python")).toHaveClass(
      /bg-purple-100/,
    );
  });

  test("Python code block contains the system prompt text", async ({ page }) => {
    const codeBlock = page.getByTestId("export-code-block");
    await expect(codeBlock).toContainText("Acme Corp");
  });

  test("TypeScript tab shows TypeScript import syntax", async ({ page }) => {
    await page.getByTestId("export-tab-typescript").click();
    const codeBlock = page.getByTestId("export-code-block");
    await expect(codeBlock).toContainText('import Groq from "groq-sdk"');
  });

  test("curl tab shows curl -X POST syntax", async ({ page }) => {
    await page.getByTestId("export-tab-curl").click();
    const codeBlock = page.getByTestId("export-code-block");
    await expect(codeBlock).toContainText("curl");
    await expect(codeBlock).toContainText("chat/completions");
  });

  test("variables are substituted in all three export formats", async ({
    page,
  }) => {
    await expect(page.getByTestId("export-code-block")).toContainText(
      "Acme Corp",
    );
    await page.getByTestId("export-tab-typescript").click();
    await expect(page.getByTestId("export-code-block")).toContainText(
      "Acme Corp",
    );
    await page.getByTestId("export-tab-curl").click();
    await expect(page.getByTestId("export-code-block")).toContainText(
      "Acme Corp",
    );
  });

  test("clicking copy button copies code to clipboard", async ({
    page,
    context,
  }) => {
    await context.grantPermissions(["clipboard-read", "clipboard-write"]);
    await page.getByTestId("copy-export-button").click();
    await expect(page.getByTestId("copy-export-button")).toContainText("Copied");

    const clipboardText = await page.evaluate(() =>
      navigator.clipboard.readText(),
    );
    expect(clipboardText).toContain("Acme Corp");
  });

  test("clicking download button triggers file download with .py extension", async ({
    page,
  }) => {
    const downloadPromise = page.waitForEvent("download");
    await page.getByTestId("download-export-button").click();
    const download = await downloadPromise;
    expect(download.suggestedFilename()).toMatch(/\.py$/);
  });
});
