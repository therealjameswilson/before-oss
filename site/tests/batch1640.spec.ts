import { expect, test, type Page } from "@playwright/test";

const immediate = (page: Page) =>
  page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
const civilian = (page: Page) =>
  page.getByRole("region", { name: "Last civilian employer before service" });
const earlier = (page: Page) =>
  page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
const evidence = (page: Page) =>
  page.getByRole("region", { name: "Evidence and citations" });

test("Wilson's federal assignment is separate from his university directorship", async ({ page }) => {
  await page.goto("people/59926a38-b0c7-5f33-9064-e2146d797ad5/");
  await expect(immediate(page)).toContainText("Chief, Special Information Division");
  await expect(immediate(page)).not.toContainText("Chief, Slavic Division");
  await expect(civilian(page)).toContainText("Oriental Institute of the University of Chicago");
  await expect(civilian(page)).not.toContainText("Library of Congress");
  await expect(evidence(page)).toContainText("Printed p. 7 (PDF image 25)");
});

test("the 1935 campaign does not become a second employer for Frantz", async ({ page }) => {
  await page.goto("people/eb8033c7-3161-5b98-bf1a-5d836b347867/");
  await expect(earlier(page)).toContainText("Photographer for the 1935 Agora excavation campaign");
  await expect(earlier(page)).toContainText(/professional affiliation/i);
  await expect(immediate(page)).toContainText("Grant-supported indexer for Hesperia");
  await expect(civilian(page)).not.toContainText("American School of Classical Studies");
});

test("the register's Treasury post is not attached to any of the Sullivan namesakes", async ({ page }) => {
  const profiles = [
    "8aaf8dbf-7222-50a3-87a3-229778ac91d5",
    "cca2cffa-2270-5b47-9ef6-666706057b05",
    "1bf7a6a5-b2b8-575c-98c7-2c2dabd79a48",
  ];
  for (const id of profiles) {
    await page.goto(`people/${id}/`);
    await expect(page.getByRole("heading", { level: 1 })).toHaveText(/John L\.? Sullivan/);
    await expect(immediate(page)).not.toContainText("Treasury");
    await expect(civilian(page)).not.toContainText("Assistant Secretary");
  }
});

test("the Hoff General Hospital colonel is not matched to the indexed Allen PFC", async ({ page }) => {
  await page.goto("people/066f8af2-ba44-5e37-9593-9af30d53a1ec/");
  await expect(immediate(page)).not.toContainText("Hoff General Hospital");
  await expect(civilian(page)).not.toContainText("Commanding Officer");
});
