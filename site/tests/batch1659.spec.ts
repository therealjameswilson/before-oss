import { expect, test, type Page } from "@playwright/test";

const immediate = (page: Page) => page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
const civilian = (page: Page) => page.getByRole("region", { name: "Last civilian employer before service" });
const earlier = (page: Page) => page.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });
const evidence = (page: Page) => page.getByRole("region", { name: "Evidence and citations" });

test("Hecker has earlier study, not a Sorbonne employer", async ({ page }) => {
  await page.goto("people/ebeba6c1-56af-51a3-ae73-2efa88d60980/");
  await expect(earlier(page)).toContainText("Sorbonne");
  await expect(earlier(page)).toContainText("Graduate student");
  await expect(civilian(page)).not.toContainText("Sorbonne");
  await expect(immediate(page)).not.toContainText("Sorbonne");
});

test("Kull's research affiliation is separate from his Tufts role", async ({ page }) => {
  await page.goto("people/f2b5b4a4-a488-5eb9-9dfb-a3636fe8921b/");
  await expect(immediate(page)).toContainText("Royal Institute of International Affairs");
  await expect(immediate(page)).toContainText("Research fellow");
  await expect(earlier(page)).toContainText("Tufts College");
  await expect(earlier(page)).toContainText("Graduate assistant");
  await expect(civilian(page)).not.toContainText("Royal Institute of International Affairs");
});

test("Miner's three teaching employers and Yale degree remain distinct", async ({ page }) => {
  await page.goto("people/8d99f639-5574-5618-8a41-01a2b468df13/");
  for (const employer of ["Athens College", "Robert College", "Hamilton College"]) {
    await expect(earlier(page)).toContainText(employer);
    await expect(immediate(page)).not.toContainText(employer);
  }
  await expect(earlier(page)).toContainText("Yale University");
  await expect(earlier(page)).toContainText("OSS start month unknown");
});

test("Mueller's Cornell appointment is the last confirmed civilian employer", async ({ page }) => {
  await page.goto("people/7230fd63-18fd-58f3-86d9-d696786aaa80/");
  await expect(civilian(page)).toContainText("Cornell University");
  await expect(immediate(page)).not.toContainText("Cornell University");
  await expect(evidence(page)).toContainText("Cornell University Board of Trustees proceedings");
});

test("Eisenberg's Federal Reserve Board is a civilian staff role, not a regional Reserve Bank", async ({ page }) => {
  await page.goto("people/7ef0f565-3cb5-5ad8-9ee5-31e9a02ae11c/");
  await expect(civilian(page)).toContainText("Board of Governors of the Federal Reserve System");
  await expect(civilian(page)).toContainText("Documented civilian government employment");
  await expect(civilian(page)).not.toContainText("Federal Reserve Bank of New York");
  await expect(immediate(page)).not.toContainText("Board of Governors");
});

test("Giovetti's located Army training remains qualified and out of civilian employment", async ({ page }) => {
  await page.goto("people/7ca24f45-a35c-5df0-a4a7-ad680be648d0/");
  await expect(earlier(page)).toContainText("Signal Corps officer candidate");
  await expect(earlier(page)).toContainText("OSS transfer date unknown");
  await expect(earlier(page)).toContainText("qualified lead");
  await expect(civilian(page)).not.toContainText("Signal Corps");
  await expect(evidence(page)).toContainText("Survey of Board Recommendations");
});

test("Clarke's Library of Congress role immediately precedes the first documented OSS role", async ({ page }) => {
  await page.goto("people/feb323df-2ba4-5414-8be3-46281841ba2b/");
  await expect(immediate(page)).toContainText("Library of Congress");
  await expect(immediate(page)).toContainText("Documented civilian government employment");
  await expect(earlier(page)).toContainText("College of Idaho");
  await expect(earlier(page)).toContainText("Cambridge Junior College");
});

test("an unnamed possible oil employer does not enter the Oil Companies list", async ({ page }) => {
  await page.goto("people/5937f99c-4296-5834-b7a9-08414ef18953/");
  await expect(immediate(page)).not.toContainText("oil company");
  await page.goto("oil-companies/");
  await expect(page.getByRole("link", { name: /Fred (E\.? )?Hubbard/i })).toHaveCount(0);
});
