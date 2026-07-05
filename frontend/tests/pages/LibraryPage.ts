import type { Page } from "@playwright/test";

export class LibraryPage {
  constructor(private readonly page: Page) {}

  async goto(): Promise<void> {
    await this.page.goto("/library");
  }

  searchInput() {
    return this.page.getByTestId("search-input");
  }

  categoryFilter() {
    return this.page.getByTestId("category-filter");
  }

  promptCards() {
    return this.page.getByTestId("prompt-card");
  }

  emptyState() {
    return this.page.getByTestId("library-empty-state");
  }

  async searchPrompts(query: string): Promise<void> {
    await this.searchInput().fill(query);
  }

  async filterByCategory(category: string): Promise<void> {
    await this.categoryFilter().selectOption(category);
  }

  async getPromptCards(): Promise<number> {
    return this.promptCards().count();
  }

  async openPrompt(name: string): Promise<void> {
    await this.page.getByTestId("prompt-card").filter({ hasText: name }).click();
  }
}
