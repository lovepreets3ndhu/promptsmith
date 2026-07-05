import type { Page } from "@playwright/test";

export class BuilderPage {
  constructor(private readonly page: Page) {}

  async goto(promptId?: string): Promise<void> {
    const url = promptId ? `/builder?promptId=${promptId}` : "/builder";
    await this.page.goto(url);
  }

  systemPromptEditor() {
    return this.page.getByTestId("system-prompt-editor");
  }

  humanPromptEditor() {
    return this.page.getByTestId("human-prompt-editor");
  }

  variablePanel() {
    return this.page.getByTestId("variable-panel");
  }

  promptNameInput() {
    return this.page.getByTestId("prompt-name-input");
  }

  saveButton() {
    return this.page.getByTestId("save-prompt-button");
  }

  versionBadge() {
    return this.page.getByTestId("version-badge");
  }

  async typeSystemPrompt(text: string): Promise<void> {
    await this.systemPromptEditor().fill(text);
  }

  async typeHumanPrompt(text: string): Promise<void> {
    await this.humanPromptEditor().fill(text);
  }

  async getDetectedVariables(): Promise<string[]> {
    const entries = this.variablePanel().locator("[data-testid^='variable-entry-']");
    const count = await entries.count();
    const names: string[] = [];
    for (let index = 0; index < count; index += 1) {
      const testId = await entries.nth(index).getAttribute("data-testid");
      if (testId?.startsWith("variable-entry-")) {
        names.push(testId.replace("variable-entry-", ""));
      }
    }
    return names;
  }

  async fillVariable(name: string, value: string): Promise<void> {
    await this.page.getByTestId(`variable-input-${name}`).fill(value);
  }

  async setPromptName(name: string): Promise<void> {
    await this.promptNameInput().fill(name);
  }

  async savePrompt(): Promise<void> {
    await this.saveButton().click();
  }

  async getVersionBadgeText(): Promise<string> {
    return (await this.versionBadge().textContent()) ?? "";
  }
}
