import { expect, test, type Page } from "@playwright/test";

const immediate = (p: Page) => p.getByRole("region", { name: "Immediate pre-OSS affiliation" });
const civilian = (p: Page) => p.getByRole("region", { name: "Last civilian employer before service" });
const earlier = (p: Page) => p.getByRole("region", { name: /Earlier pre-OSS affiliations|Other documented affiliations and occupations/ });
const evidence = (p: Page) => p.getByRole("region", { name: "Evidence and citations" });

test("Pendar's library job is cited without calling it a direct OSS transfer", async ({ page }) => {
  await page.goto("people/6e85e460-a5b1-5e91-a53c-be15fe60f958/");
  await expect(earlier(page)).toContainText("Harvard University Library");
  await expect(evidence(page)).toContainText("The American Mercury");
  await expect(immediate(page)).not.toContainText("Harvard");
});

test("Knight's co-owned business remains distinct from the earlier Cartier job", async ({ page }) => {
  await page.goto("people/57b5093e-a82e-5aca-bd18-00561a48ceae/");
  await expect(civilian(page)).toContainText("Bellows and Company");
  await expect(civilian(page)).toContainText("Co-owner and wine importer");
  await expect(earlier(page)).toContainText("Cartier");
  await expect(earlier(page)).toContainText("qualified lead");
  await expect(immediate(page)).not.toContainText("Bellows");
  await expect(evidence(page)).toContainText("Interview with William R. Tyler");
});

test("Canfield's law work precedes the intervening government assignment", async ({ page }) => {
  await page.goto("people/82ae1a79-ab42-52e8-bf56-0cf40af2e080/");
  await expect(earlier(page)).toContainText("Sullivan & Cromwell");
  await expect(earlier(page)).toContainText("Law associate");
  await expect(evidence(page)).toContainText("A Law Unto Itself");
  await expect(immediate(page)).not.toContainText("Sullivan & Cromwell");
});

test("Healy's federal-register namesake is not an employer claim", async ({ page }) => {
  await page.goto("people/997d023c-db56-51e9-9535-4c825dac20a1/");
  await expect(page.getByRole("main")).not.toContainText("Securities and Exchange Commission");
});
