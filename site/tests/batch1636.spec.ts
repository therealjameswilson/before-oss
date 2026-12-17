import { expect, test } from "@playwright/test";

const immediate = (page: import("@playwright/test").Page) =>
  page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
const civilian = (page: import("@playwright/test").Page) =>
  page.getByRole("region", { name: "Last civilian employer before service" });
const earlier = (page: import("@playwright/test").Page) =>
  page.getByRole("region", { name: "Earlier pre-OSS affiliations" });

test("Murphy's COI appointment supersedes private practice as his immediate predecessor", async ({ page }) => {
  await page.goto("people/c7f766eb-3d2f-5da9-a9f6-9880cfa0f1db/");
  await expect(immediate(page)).toContainText("Special Assistant to the Coordinator");
  await expect(immediate(page)).not.toContainText("Private practice");
  await expect(civilian(page)).toContainText("Attorney in private practice");
  await expect(page.getByRole("region", { name: "Evidence and citations" }).locator('a[href*="9b8a568f52be73c611fdc6f9e12b4648.pdf#page=229"]').first()).toBeVisible();
});

test("Tryon and Langer retain their university appointments separately from COI", async ({ page }) => {
  for (const [id, title, college] of [
    ["fd420531-2b35-5def-bec9-c2c195d0c421", "Chief, Psychology Division", "University of California, Berkeley"],
    ["e9aac0ee-0132-5166-b8ab-1e9e8d89fe93", "Member, Board of Analysts", "Harvard University"],
  ]) {
    await page.goto(`people/${id}/`);
    await expect(immediate(page)).toContainText(title);
    await expect(immediate(page)).not.toContainText(college);
    await expect(civilian(page)).toContainText(college);
  }
});

test("Mason's consulting work is earlier than COI and keeps its interview citation", async ({ page }) => {
  await page.goto("people/e3b15c03-9d62-5a59-8ac0-117fe8e68bef/");
  await expect(immediate(page)).toContainText("Member, Board of Analysts");
  await expect(immediate(page)).not.toContainText("Office of Production Management");
  await expect(civilian(page)).toContainText("Harvard University");
  await expect(earlier(page)).toContainText("Office of Production Management");
  await expect(page.getByRole("region", { name: "Evidence and citations" }).locator('a[href*="oral-histories/masones"]').first()).toBeVisible();
});

test("Kimbel's named assignment does not become a civilian employer or an assumed direct transfer", async ({ page }) => {
  await page.goto("people/451be892-ac44-50fb-940d-59e5e2067adf/");
  await expect(immediate(page)).toContainText(/liaison officer/i);
  await expect(immediate(page)).toContainText(/government assignment/i);
  await expect(immediate(page)).toContainText(/probable immediate/i);
  await expect(civilian(page)).not.toContainText("Coordinator of Information");
});

test("Wolf's newly cited Labor Department title is not promoted to an immediate employer", async ({ page }) => {
  await page.goto("people/95e6405f-438c-5b88-811c-b36a6d02ffdd/");
  await expect(earlier(page)).toContainText("Assistant Solicitor of Labor");
  await expect(earlier(page)).toContainText("National Labor Relations Board");
  await expect(immediate(page)).not.toContainText("Assistant Solicitor of Labor");
});
