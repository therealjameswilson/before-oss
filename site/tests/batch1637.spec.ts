import { expect, test } from "@playwright/test";

const immediate = (page: import("@playwright/test").Page) =>
  page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
const civilian = (page: import("@playwright/test").Page) =>
  page.getByRole("region", { name: "Last civilian employer before service" });

test("COI postings take precedence over documented civilian employers", async ({ page }) => {
  for (const [id, title, employer] of [
    ["5dd07840-484a-5a8d-be2c-4b1b16545ed6", "Member, Board of Analysts", "University of Michigan"],
    ["ae91f5d4-44b6-5096-89e9-9f6debbf5a24", "Chief, Economics Division", "Board of Governors of the Federal Reserve System"],
  ]) {
    await page.goto(`people/${id}/`);
    await expect(immediate(page)).toContainText(title);
    await expect(immediate(page)).not.toContainText(employer);
    await expect(civilian(page)).toContainText(employer);
  }
});

test("Buxton's textile presidency is visible without being labeled his last job", async ({ page }) => {
  await page.goto("people/4004a23d-52bc-5ce6-b450-36238827b287/");
  await expect(immediate(page)).toContainText("Assistant Coordinator");
  await expect(civilian(page)).not.toContainText("B. B. & R. Knight Company");
  await expect(page.getByRole("region", { name: "Earlier pre-OSS affiliations" })).toContainText("B. B. & R. Knight Company");
});

test("Ford's field photography remains a military assignment", async ({ page }) => {
  await page.goto("people/7d6735a8-041f-5f74-9a6b-d59f868201d8/");
  await expect(immediate(page)).toContainText("Field Photographic Division");
  await expect(immediate(page)).toContainText(/military assignment/i);
  await expect(civilian(page)).not.toContainText("Field Photographic Division");
  await expect(page.getByRole("region", { name: "Evidence and citations" })
    .locator('a[href*="21a6d72d00265a500a9c6f79417ac800.pdf#page=316"]').first()).toBeVisible();
});

test("an in-service post confirms the indexed colonel without implying prior employment", async ({ page }) => {
  await page.goto("people/280e3886-14b8-571b-8a70-92bbf4333411/");
  await expect(page.getByRole("region", { name: "Evidence and citations" })).toContainText("Service Liaison Officer");
  await expect(immediate(page)).not.toContainText("Service Liaison Officer");
  await expect(civilian(page)).not.toContainText("Service Liaison Officer");
});
