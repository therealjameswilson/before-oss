import { expect, test, type Page } from "@playwright/test";

const previous = (page: Page) => page.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });
const civilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });

test("Cheston's earlier partnership is not his last civilian employer", async ({ page }) => {
  await page.goto("people/ec8bf7e8-3975-57c4-b303-8fedc319fac3/");
  await expect(previous(page)).toContainText("Edward B. Smith & Co.");
  await expect(civilian(page)).toContainText("Smith, Barney");
  await expect(civilian(page)).not.toContainText("Edward B. Smith");
  await expect(evidence(page)).toContainText("June 1935");
});

test("Mason's student oil work is not employment at a named oil company", async ({ page }) => {
  await page.goto("people/e3b15c03-9d62-5a59-8ac0-117fe8e68bef/");
  await expect(previous(page)).toContainText("Oil field work");
  await expect(previous(page)).toContainText("Zinc mining");
  await expect(civilian(page)).toContainText("Harvard");
  await page.goto("oil-companies/");
  await expect(page.getByRole("heading", {level:1})).toBeVisible();
  await expect(page.locator(".oil-directory__person")).toHaveCount(22);
  await expect(page.locator('main a[href*="e3b15c03-9d62-5a59-8ac0-117fe8e68bef"]')).toHaveCount(0);
});

test("Remer's earlier teaching does not replace Michigan employment", async ({ page }) => {
  await page.goto("people/2da25f0d-1148-57f0-b356-810e445c281b/");
  await expect(previous(page)).toContainText("Orrin Sage Professor of Economics");
  await expect(civilian(page)).toContainText("University of Michigan");
  await expect(page.getByRole("region",{name:"Immediate pre-OSS affiliation"})).toContainText("Coordinator of Information");
});

test("Ream's possible appointment stays qualified", async ({ page }) => {
  await page.goto("people/b057a874-02bb-5ac5-972a-e8a6f124f4a4/");
  await expect(previous(page)).toContainText("Possible appointment as board secretary");
  await expect(evidence(page)).toContainText("not conclusive");
  await expect(civilian(page)).not.toContainText("Trustees");
});

test("Smith namesakes stay separate and neither inherits an unverified government job", async ({ page }) => {
  for (const id of ["b11baf40-7e25-5fd2-81a2-ea737792e016","0949e62d-df9f-5a21-bb88-65c0013c8cb8"]) {
    await page.goto("people/"+id+"/");
    await expect(page.getByRole("heading",{level:1})).toContainText("Robert B Smith");
    await expect(page.getByRole("main")).not.toContainText("Federal Housing Administration");
  }
});
