import { expect, test } from "@playwright/test";

test("the Toledo News-Bee is earlier employment, not a government clerkship", async ({ page }) => {
  await page.goto("people/157e35dc-5ebf-54d0-ab54-17c138da29c4/");
  const earlier = page.getByRole("region", { name: "Other documented affiliations and occupations" });
  await expect(earlier).toContainText("Newspaper illustrator and cartoonist");
  await expect(earlier).not.toContainText("Clerk in charge of the Congressional Record");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("News-Bee");
  await expect(page.getByRole("region", { name: "Evidence and citations" })).toContainText("National Academy of Design");
  await page.goto("organizations/38cc0643-64db-5685-a6de-cfb8df3e4f8a/");
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Toledo News-Bee");
  await expect(page.getByRole("link", { name: /William A\.? Smith/ })).toBeVisible();
});

test("Eastwood's Army posting is immediate but not a civilian employer", async ({ page }) => {
  await page.goto("people/288915d1-7be8-5bd3-9d25-43004d5f3d47/");
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  await expect(immediate).toContainText("Quartermaster Corps");
  await expect(immediate).toContainText("Truck driver");
  await expect(immediate).toContainText(/military assignment/i);
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("Quartermaster Corps");
  await expect(page.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ })).toHaveCount(0);
  await expect(page.getByRole("region", { name: "Evidence and citations" })).toContainText("May 12, 1943");
});

test("the judge with a different middle name is not attached to Green's record", async ({ page }) => {
  await page.goto("people/604949e5-e7cc-5abd-88c5-742b6bac8610/");
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("William Roy Green");
  await expect(page.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ })).toHaveCount(0);
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("Court of Claims");
});
