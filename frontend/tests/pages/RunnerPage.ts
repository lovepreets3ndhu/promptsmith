import type { Page } from "@playwright/test";

export type ModelName = "groq" | "gemini" | "cohere";

export class RunnerPage {
  constructor(private readonly page: Page) {}

  modelToggle(model: ModelName) {
    return this.page.getByTestId(`model-toggle-${model}`);
  }

  runButton() {
    return this.page.getByTestId("run-button");
  }

  async selectModel(model: ModelName): Promise<void> {
    const toggle = this.modelToggle(model);
    const className = await toggle.getAttribute("class");
    if (!className?.includes("border-purple-500")) {
      await toggle.click();
    }
  }

  async deselectModel(model: ModelName): Promise<void> {
    const toggle = this.modelToggle(model);
    const className = await toggle.getAttribute("class");
    if (className?.includes("border-purple-500")) {
      await toggle.click();
    }
  }

  async setTemperature(value: number): Promise<void> {
    await this.page.getByTestId("temperature-slider").fill(String(value));
  }

  async setMaxTokens(value: number): Promise<void> {
    await this.page.getByTestId("max-tokens-input").fill(String(value));
  }

  async clickRun(): Promise<void> {
    await this.runButton().click();
  }

  async waitForOutputs(models: string[]): Promise<void> {
    for (const model of models) {
      await this.page.getByTestId(`output-text-${model}`).waitFor({
        state: "visible",
        timeout: 30_000,
      });
    }
  }

  async getOutputText(model: string): Promise<string> {
    return (
      (await this.page.getByTestId(`output-text-${model}`).textContent()) ?? ""
    );
  }

  async getResponseTime(model: string): Promise<number> {
    const text =
      (await this.page.getByTestId(`response-time-${model}`).textContent()) ??
      "0ms";
    return Number.parseInt(text.replace("ms", ""), 10);
  }

  async rateOutput(model: string, stars: 1 | 2 | 3 | 4 | 5): Promise<void> {
    await this.page.getByTestId(`star-${model}-${stars}`).click();
  }

  async getAutoScore(model: string): Promise<number> {
    const text =
      (await this.page.getByTestId(`auto-score-${model}`).textContent()) ?? "";
    const match = text.match(/([\d.]+)\/10/);
    return match ? Number.parseFloat(match[1]) : 0;
  }

  async getJudgeModel(model: string): Promise<string> {
    return (
      (await this.page.getByTestId(`judge-model-${model}`).textContent()) ?? ""
    );
  }

  async copyOutput(model: string): Promise<void> {
    await this.page.getByTestId(`copy-button-${model}`).click();
  }

  outputCard(model: string) {
    return this.page.getByTestId(`output-card-${model}`);
  }

  errorCard(model: string) {
    return this.page.getByTestId(`error-card-${model}`);
  }

  winnerBadge() {
    return this.page.getByTestId("winner-badge");
  }
}
