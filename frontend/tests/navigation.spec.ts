import { expect, test } from "./base";

test.describe("Navigation", () => {
  test("/ redirects to /builder", async ({ page }) => {
    await page.goto("/");
    await expect(page).toHaveURL(/\/builder$/);
  });

  test("navbar Builder link navigates to /builder", async ({ page }) => {
    await page.goto("/library");
    await page.getByTestId("nav-builder").click();
    await expect(page).toHaveURL(/\/builder$/);
  });

  test("navbar Library link navigates to /library", async ({ page }) => {
    await page.goto("/builder");
    await page.getByTestId("nav-library").click();
    await expect(page).toHaveURL(/\/library$/);
  });

  test("navbar Stats link navigates to /stats", async ({ page }) => {
    await page.goto("/builder");
    await page.getByTestId("nav-stats").click();
    await expect(page).toHaveURL(/\/stats$/);
  });

  test("active nav link has visually distinct style from inactive links", async ({
    page,
  }) => {
    await page.goto("/builder");
    const builderLink = page.getByTestId("nav-builder");
    const libraryLink = page.getByTestId("nav-library");

    await expect(builderLink).toHaveClass(/bg-purple-100/);
    await expect(libraryLink).not.toHaveClass(/bg-purple-100/);
  });

  test("direct URL /library loads library page without error", async ({
    page,
  }) => {
    await page.goto("/library");
    await expect(page.getByRole("heading", { name: "Library" })).toBeVisible();
  });

  test("direct URL /builder loads builder page without error", async ({
    page,
  }) => {
    await page.goto("/builder");
    await expect(page.getByRole("heading", { name: "Builder" })).toBeVisible();
  });
});
