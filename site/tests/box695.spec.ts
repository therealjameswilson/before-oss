import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX695 !== "1" && !sources.includes("transcript_selz.pdf#page=5"),
  "Box 695 evidence is not in this public snapshot");
const last = "Last civilian employer before service";
const immediate = "Immediate pre-OSS affiliation";

test("Box 695: Peter Selz has separate school, brewery and Signal Corps evidence", async ({ page }) => {
  expect((await page.goto("./people/a3f4d0d6-d47f-5c05-9534-a161d6edae5e/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: immediate })).toContainText("Army Signal Corps");
  await expect(page.getByRole("region", { name: last })).toContainText("Liebmann Breweries, Inc.");
  await expect(page.getByRole("region", { name: last })).toContainText("Rheingold Brewery");
  await expect(page.getByRole("region", { name: "Earlier pre-OSS affiliations" })).toContainText("University student");
  await expect(page.locator('a[href*="transcript_selz.pdf#page=5"]').first()).toBeVisible();
});

test("Box 695: merchant service and nonprofit office do not supply payroll employers", async ({ page }) => {
  expect((await page.goto("./people/5aabfd31-fd0e-50b5-9ce1-4e5dd492c573/"))?.ok()).toBeTruthy();
  const marine = page.getByRole("region", { name: last });
  await expect(marine).toContainText("M/T New Zealand");
  await expect(marine).toContainText("Employer not identified");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Nortraship");
  expect((await page.goto("./people/a119a443-2e06-52f2-9b14-07cf9fd39d5c/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: "Earlier pre-OSS affiliations" })).toContainText("Short Wave Research, Inc.");
  await expect(page.getByRole("region", { name: last })).not.toContainText("Short Wave Research");
});

test("Box 695: the lower Seiple filing does not inherit the upper row's occupation", async ({ page }) => {
  expect((await page.goto("./people/ce3008ce-9292-506b-9537-f28a68c5c4fc/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: "Other documented affiliations and occupations" })).toContainText("Lithographers");
  expect((await page.goto("./people/c36ad91d-bbea-5e65-99a9-d5020f6368d5/"))?.ok()).toBeTruthy();
  await expect(page.getByText("Lithographers", { exact: true })).toHaveCount(0);
  await expect(page.getByRole("region", { name: "How the person appears in the index" })).toContainText("Robert | N");
});
