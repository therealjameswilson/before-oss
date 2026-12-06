import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX698 !== "1" && !sources.includes("1513374.pdf#page=8"),
  "Box 698 evidence is not in this public snapshot");
const early = "Earlier pre-OSS affiliations";
const other = "Other documented affiliations and occupations";
const immediate = "Immediate pre-OSS affiliation";
const last = "Last civilian employer before service";

test("Box 698 shows Shaheen's historic banking department, not a refinery or last job", async ({ page }) => {
  expect((await page.goto("./people/c8ed2783-9177-526e-969c-33b714aff89f/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: other })).toContainText("Banking Department, State of Illinois");
  await expect(page.getByRole("region", { name: other })).toContainText("Ensign called to active duty");
  await expect(page.getByRole("region", { name: last })).not.toContainText("Banking Department");
  await expect(page.locator('a[href*="1513374.pdf#page=8"]').first()).toBeVisible();
  expect((await page.goto("./oil-companies/"))?.ok()).toBeTruthy();
  await expect(page.locator('a[href*="c8ed2783-9177-526e-969c-33b714aff89f"]')).toHaveCount(0);
});

test("Box 698 keeps Pratt schooling, Binder employment and military art service separate", async ({ page }) => {
  expect((await page.goto("./people/e32be85b-52cb-5b8f-97d5-7dc9c66d3da8/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: last })).toContainText("Binder Studio");
  await expect(page.getByRole("region", { name: immediate })).toContainText("Training-poster and display artist");
  await expect(page.getByRole("region", { name: early })).toContainText("Pratt Institute");
  await expect(page.getByRole("region", { name: last })).not.toContainText("Fawcett");
});

test("Box 698 leaves Shallcross's transfer unproved and does not backdate Shamsee", async ({ page }) => {
  expect((await page.goto("./people/31437b87-a645-5618-9b6f-e18a2831d029/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: other })).toContainText("Ninth Army");
  await expect(page.getByRole("region", { name: other })).toContainText("Third Army");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Third Army");
  await expect(page.locator('a[href*="104-10165-10120.pdf#page=80"]').first()).toBeVisible();
  expect((await page.goto("./people/d443d3fe-4959-55ee-8cdf-d8b8d58c53c6/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: last })).not.toContainText("United Nations");
});
