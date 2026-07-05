import { test as base, expect } from "@playwright/test";

export const test = base;

export { expect };

test.beforeEach(async ({ request }) => {
  const response = await request.delete("/api/test/reset");
  expect(response.status()).toBe(204);
});
