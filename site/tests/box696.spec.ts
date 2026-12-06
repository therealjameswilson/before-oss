import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX696 !== "1" && !sources.includes("CUHSLSSP_M448.pdf#page=7"),
  "Box 696 evidence is not in this public snapshot");
const earlier = "Earlier pre-OSS affiliations";
const other = "Other documented affiliations and occupations";
const last = "Last civilian employer before service";
const immediate = "Immediate pre-OSS affiliation";
const citations = "Evidence and citations";

test("Box 696 keeps Semolich's disputed Army dates separate from the Palmer House job", async ({ page }) => {
  expect((await page.goto("./people/b19e86ea-78c0-5a49-85b6-b90266f818fd/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: last })).toContainText("Palmer House");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Palmer House");
  await expect(page.getByRole("region", { name: citations })).toContainText("May 21, 1943");
  await expect(page.getByRole("region", { name: citations })).toContainText("May 23, 1943");
  await expect(page.locator('a[href*="331573/full#page=27"]').first()).toBeVisible();
});

test("Box 696 distinguishes Sera's schooling and WAC service from a pharmacy employer", async ({ page }) => {
  expect((await page.goto("./people/35064936-f3ed-5d82-82e4-964a2f5aca50/"))?.ok()).toBeTruthy();
  const affiliations = page.getByRole("region", { name: other });
  await expect(affiliations).toContainText("University of Colorado");
  await expect(affiliations).toContainText("Pharmacy student; 1943 graduate");
  await expect(affiliations).toContainText("Women's Army Corps intake");
  await expect(affiliations).toContainText("Pharmacists");
  await expect(page.getByRole("region", { name: last })).not.toContainText("University of Colorado");
  expect((await page.goto("./people/1ad7c019-7110-572b-be27-61b077db5e6b/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: other })).toContainText("Women's Army Auxiliary Corps");
  await expect(page.getByRole("region", { name: other })).toContainText("Maids, general");
  await expect(page.getByText("Hotel clerks", { exact: false })).toHaveCount(0);
});

test("Box 696 shows a worksite without inventing a contractor or final employer", async ({ page }) => {
  expect((await page.goto("./people/72cffa14-7c38-586d-a02c-833e417a81bd/"))?.ok()).toBeTruthy();
  const previous = page.getByRole("region", { name: earlier });
  await expect(previous).toContainText("Holland Tunnel construction project");
  await expect(previous).toContainText("Employer not identified");
  await expect(previous).toContainText("Helicopter Corporation of America");
  await expect(page.getByRole("region", { name: last })).not.toContainText("Helicopter Corporation of America");
});
