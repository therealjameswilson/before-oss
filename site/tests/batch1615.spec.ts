import { expect, test } from "@playwright/test";
import type { Page } from "@playwright/test";

const immediate = (p: Page) => p.getByRole("region", { name: "Immediate pre-OSS affiliation", exact: true });

test("Lussier's aircraft employer and ferry assignment remain distinct", async ({ page }) => {
  await page.goto("people/73b65df0-9cd0-5750-b796-ed8693999501/");
  await expect(page.getByRole("link", { name: "Glenn L. Martin Company", exact: true }).first()).toBeVisible();
  await expect(immediate(page)).toContainText(/Air Transport Auxiliary/);
  await expect(immediate(page)).not.toContainText("Glenn L. Martin Company");
});

test("Lambertsen's 1940 company work is not his immediate affiliation", async ({ page }) => {
  await page.goto("people/3566565e-bc22-57c6-945e-88a7c8983bfc/");
  await expect(page.getByRole("link", { name: "Ohio Chemical and Manufacturing Company", exact: true }).first()).toBeVisible();
  await expect(page.getByText("Summer engineering and research worker", { exact: true }).first()).toBeVisible();
  await expect(immediate(page)).toContainText("Senior medical student");
  await expect(immediate(page)).not.toContainText("Ohio Chemical and Manufacturing Company");
});

test("Cushing's documented press employers and Underhill's overlapping job remain distinct", async ({ page }) => {
  await page.goto("people/619d6c35-2402-52a9-890a-52d11c842096/");
  await expect(page.getByRole("link", { name: "Brooklyn Daily Eagle", exact: true }).first()).toBeVisible();
  await expect(page.getByRole("link", { name: "Town Topics (New York magazine)", exact: true }).first()).toBeVisible();
  await expect(immediate(page)).not.toContainText(/Brooklyn Daily Eagle|Town Topics|Columbia Gramophone/);
  await page.goto("people/f2db89b9-b496-5f4d-afbd-1f110e601ad5/");
  await expect(page.getByRole("link", { name: "Philadelphia Housing Authority", exact: true }).first()).toBeVisible();
  await expect(immediate(page)).not.toContainText("Philadelphia Housing Authority");
});
