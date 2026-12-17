import { expect, test } from "@playwright/test";

const otherWork = "Other documented affiliations and occupations";

test("Dalberg's checked Army observation is July 8 and has no named refinery", async ({ page }) => {
  await page.goto("people/1e53babf-16ab-5529-a74a-1d944e8d413f/");
  const work = page.getByRole("region", { name: otherWork });
  await expect(work).toContainText("Skilled petroleum-refining work");
  await expect(work).toContainText("Recorded 1943-07-08; work dates unknown");
  await expect(page.getByText(/August 7, 1943|7 August 1943|1943-08-07/)).toHaveCount(0);
  await expect(page.getByRole("region", { name: "Last civilian employer before service" }).getByRole("article")).toHaveCount(0);
});

test("Harrison's December 1942 observation is not classified as predating OSS", async ({ page }) => {
  await page.goto("people/b0a4f0fd-f50c-5d91-9b93-80978eb80348/");
  const work = page.getByRole("region", { name: otherWork });
  await expect(work).toContainText("Recorded 1942-12-03; work dates unknown");
  await expect(work).toContainText("medium · qualified lead");
  await expect(page.getByText(/1942-03-12|March 12, 1942/)).toHaveCount(0);
});

test("Stokes's Army note agrees with the bookkeeping and cashier category", async ({ page }) => {
  await page.goto("people/7905888a-9ace-5607-a756-d56d0ee75653/");
  const work = page.getByRole("region", { name: otherWork });
  await expect(work).toContainText("Bookkeepers and cashiers, except bank cashiers");
  await expect(work).toContainText("Recorded 1943-07-06; work dates unknown");
  await expect(page.getByText(/actors and actresses|1943-06-07/)).toHaveCount(0);
});

test("Boettger and Rich have petroleum categories, not named oil-company employers", async ({ page }) => {
  for (const [id, role] of [
    ["9a1c90a5-1814-5512-ab42-215aee2c207d", "Skilled petroleum-refining work"],
    ["e3fb278f-3ed5-5e36-9a90-51230248f510", "Petroleum production work, not further classified"],
  ]) {
    await page.goto(`people/${id}/`);
    await expect(page.getByRole("region", { name: otherWork })).toContainText(role);
    await expect(page.getByRole("region", { name: "Last civilian employer before service" }).getByRole("article")).toHaveCount(0);
  }
});
