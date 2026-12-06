import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX706 !== "1" && !sources.includes("c9924.pdf#page=8"),
  "Box 706 evidence is not in this public snapshot");
const last = "Last civilian employer before service";
const immediate = "Immediate pre-OSS affiliation";

test("Box 706 displays Shire’s qualified report without inventing a last job", async ({ page }) => {
  expect((await page.goto("./people/74f04cba-7fc7-5a17-aa9f-1c04c485067e/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { name: /École de Travail|Ecole de Travail/ }).first()).toBeVisible();
  await expect(page.getByRole("heading", { name: "Harry Winston", exact: true })).toBeVisible();
  await expect(page.getByRole("region", { name: last })).not.toContainText("Harry Winston");
  await expect(page.locator('a[href*="maurice-shire-honored-by-agta"]').first()).toBeVisible();
});

test("Box 706 limits the Air Staff role to the supported Sholar filing", async ({ page }) => {
  expect((await page.goto("./people/6a07b2e4-a988-57d7-b0b5-8769c3b4ce23/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: last })).toContainText("Air Staff");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Air Staff");
  expect((await page.goto("./people/31642b74-4ab5-5552-8fb9-6ff12ee33c72/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: last })).not.toContainText("Air Staff");
  await expect(page.getByRole("heading", { name: "United States Army", exact: true })).toHaveCount(0);
});

test("Box 706 leaves Shiskin’s immediate predecessor open", async ({ page }) => {
  expect((await page.goto("./people/0f8ebc59-fdda-5a1d-9545-64a3086e455a/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { name: "Columbia University", exact: true })).toBeVisible();
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("War Production Board");
  await expect(page.locator('a[href*="CHRG-95shrg99122O.pdf#page=23"]').first()).toBeVisible();
});
