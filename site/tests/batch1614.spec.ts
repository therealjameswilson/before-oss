import { expect, test } from "@playwright/test";

test("unnamed civilian work is not attributed to a placeholder organization", async ({ page }) => {
  await page.goto("people/5e7905c6-6565-5f51-8b37-03e0f57205a1/");
  await expect(page.getByText("pressman and typesetter", { exact: true }).first()).toBeVisible();
  await expect(page.getByText("Employer not identified by the source.", { exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: /Unidentified Kansas City printer/ })).toHaveCount(0);
  await page.goto("people/66142cc6-36c6-519b-8765-986f995322e3/");
  await expect(page.getByRole("link", { name: "New York Herald Tribune", exact: true }).first()).toBeVisible();
  await expect(page.getByText("Employer not identified by the source.", { exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: /Unidentified Spokane and San Francisco newspapers/ })).toHaveCount(0);
});

test("a documented Army reserve assignment is distinct from civilian work", async ({ page }) => {
  await page.goto("people/8434ed8d-f7c3-58a8-9041-2643061a4d1a/");
  const region = page.getByRole("region", { name: "Immediate pre-OSS affiliation", exact: true });
  await expect(region).toContainText(/Signal Corps Enlisted Reserve Corps/);
  await expect(region).not.toContainText(/Machine.shop/);
});

test("Fordham study is published without a payroll role or degree", async ({ page }) => {
  await page.goto("people/8d9cf9f1-220b-544e-b554-fe0336ec23dc/");
  await expect(page.getByRole("link", { name: "Fordham University", exact: true }).first()).toBeVisible();
  await expect(page.getByText("Law student", { exact: true }).first()).toBeVisible();
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation", exact: true }))
    .not.toContainText("Fordham");
});

test("the Douglas Aircraft lead stays out of verified employment", async ({ page }) => {
  await page.goto("people/87c1940d-257a-546e-b112-2e609262c6bf/");
  await expect(page.getByRole("heading", { name: "Thomas B Yale", exact: true })).toBeVisible();
  await expect(page.getByRole("link", { name: /Douglas Aircraft/i })).toHaveCount(0);
  await expect(page.getByText("Accountant", { exact: true })).toHaveCount(0);
});
