import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX707 !== "1" && !sources.includes("The_Ukrainian_Weekly_1939-03.pdf#page=4"),
  "Box 707 evidence is not in this public snapshot");
const last = "Last civilian employer before service";
const immediate = "Immediate pre-OSS affiliation";

test("Box 707 distinguishes the club office from Shpur’s civilian employer", async ({ page }) => {
  expect((await page.goto("./people/d94cc593-2154-595e-b939-33b06f1ee71b/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { name: "Ukrainian Youth Club of Wilkes-Barre", exact: true })).toBeVisible();
  await expect(page.getByRole("region", { name: last })).toContainText("War Department");
  await expect(page.getByRole("region", { name: last })).not.toContainText("Youth Club");
});

test("Box 707 keeps RCA Communications and Sullivan & Cromwell citations precise", async ({ page }) => {
  expect((await page.goto("./people/3944f715-3f69-5d1a-894a-a17ade4b7d40/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { name: "RCA Communications, Inc.", exact: true })).toBeVisible();
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("RCA");
  expect((await page.goto("./people/06667a15-10f6-5349-a163-182a18b478e7/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: last })).toContainText("Sullivan");
  await expect(page.locator('a[href*="american_lawyers_in_ny_1914-1927.pdf#page=32"]').first()).toBeVisible();
});

test("Box 707 documents Shrady’s painting and education without assuming self-employment", async ({ page }) => {
  expect((await page.goto("./people/3d7cdd63-e1ba-566a-b15b-c2f3987eb960/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { name: "Art Students League of New York", exact: true })).toBeVisible();
  await expect(page.getByText("Full-time painter", { exact: true }).first()).toBeVisible();
  await expect(page.getByRole("region", { name: last })).not.toContainText("Self-employed");
});
