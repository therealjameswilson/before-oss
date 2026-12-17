import { expect, test } from "@playwright/test";

const immediate = (page: import("@playwright/test").Page) =>
  page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
const civilian = (page: import("@playwright/test").Page) =>
  page.getByRole("region", { name: "Last civilian employer before service" });

test("Connely's War Department posting is distinct from his investment firm", async ({ page }) => {
  await page.goto("people/bfe66780-626e-5662-8a9c-41cbc9e8efb6/");
  await expect(immediate(page)).toContainText("Chief, Field Office Branch");
  await expect(immediate(page)).toContainText(/military assignment/i);
  await expect(immediate(page)).not.toContainText("First of Michigan Corporation");
  await expect(civilian(page)).toContainText("First of Michigan Corporation");
  await expect(civilian(page)).not.toContainText("1942-07-22");
  await expect(page.getByRole("region", { name: "Evidence and citations" })
    .locator('a[href*="c8a32080209c260c6988fbc61590627a.pdf#page=137"]').first()).toBeVisible();
});

test("variant spellings do not replace the indexed name or create an additional hire", async ({ page }) => {
  await page.goto("people/0481f178-4ac5-565a-8a7a-09733f86f6fa/");
  await expect(page.getByRole("heading", { level: 1 })).toContainText("James P Baxter III");
  await expect(page.getByRole("region", { name: "Evidence and citations" })).toContainText("James B. Baxter III");
  await expect(immediate(page)).toContainText("Director of Research and Analysis");
});

test("the budget officer's wartime roster and a namesake's employer stay out of the pre-OSS timeline", async ({ page }) => {
  const stacy = "c589c231-cb5a-518e-9cdd-114484bc119c";
  await page.goto(`people/${stacy}/`);
  await expect(page.getByRole("heading", { level: 1 })).toContainText("John A Stacy");
  await expect(immediate(page)).not.toContainText("Budget and Procedures");
  await expect(civilian(page)).not.toContainText("Niagara Blower");
});

test("Cheston's relative grade does not turn the Specialist Corps into a military commission", async ({ page }) => {
  await page.goto("people/ec8bf7e8-3975-57c4-b303-8fedc319fac3/");
  await expect(civilian(page)).toContainText("Smith, Barney & Co.");
  await expect(page.getByRole("region", { name: "Evidence and citations" })).toContainText("uniformed civilian government assignment");
  await expect(immediate(page)).not.toContainText("Army Specialist Corps");
});
