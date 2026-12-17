import { expect, test } from "@playwright/test";

test("Collins's transfer, earlier War Department work, and degree are distinct", async ({ page }) => {
  await page.goto("people/a60422b0-3cb0-5b18-a1fe-91fac1e026c4/");
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  await expect(immediate).toContainText("Military Intelligence Service (U.S. Army)");
  await expect(immediate).toContainText("Research clerk and analyst");
  await expect(immediate).not.toContainText("Vassar College");
  await expect(earlier).toContainText("San Juan");
  await expect(earlier).toContainText("Student (B.A. in Italian)");
  await expect(page.getByRole("region", { name: "Evidence and citations" }).locator('a[href*="gpo182541.pdf#page=28"]').first()).toBeVisible();
});

test("Burks's teaching is earlier employment, not a proven immediate predecessor", async ({ page }) => {
  await page.goto("people/8e0ab758-4e19-52ce-b162-ed1e1ce37549/");
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  await expect(immediate).not.toContainText("Wayne University");
  await expect(page.getByRole("region", { name: "Earlier pre-OSS affiliations" })).toContainText("Wayne University");
  await expect(page.getByRole("region", { name: "Evidence and citations" }).locator('a[href*="331573/full#page=10"]').first()).toBeVisible();
});

test("Hollinngshead's index spelling survives alongside the embassy evidence", async ({ page }) => {
  await page.goto("people/fe4a1fb0-083a-5160-9921-68ca47a89bcb/");
  await expect(page.getByRole("heading", { level: 1 })).toContainText("Hollinngshead");
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  await expect(immediate).toContainText("U.S. Embassy in Rome");
  await expect(immediate).toContainText("Chief clerk to the naval attaché");
  await expect(page.getByRole("region", { name: "Evidence and citations" }).locator('a[href*="331573/full#page=4"]').first()).toBeVisible();
});

test("Dulles's released extract is not presented as a complete file review", async ({ page }) => {
  await page.goto("people/7fcfdbed-345d-5e4d-8166-edde0efc8ffb/");
  await expect(page.getByText("Personnel-file material examined", { exact: true })).toBeVisible();
  await expect(page.getByText("This may cover selected released pages rather than the complete file.")).toBeVisible();
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).toContainText("Coordinator of Information");
});
