import { expect, test } from "@playwright/test";

const staged = process.env.BEFORE_OSS_EXPECT_BOX675 === "1";
const immediate = "Immediate pre-OSS affiliation";
const civilian = "Last civilian employer before service";
const other = "Other documented affiliations and occupations";
const evidence = "Evidence and citations";

test("Sandoe's wartime school record supports student status, not employment", async ({ page }) => {
  expect((await page.goto("./people/9582770b-b66a-541b-b5f1-4b39f14de879/"))?.ok()).toBeTruthy();
  const first = page.getByRole("region", { name: immediate });
  const date = first.getByText(/listed in OSS by August 1943/);
  test.skip(!staged && !(await date.count()), "Box 675 is not in this snapshot.");
  await expect(date).toBeVisible();
  await expect(first).toContainText("undergraduate student");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Dartmouth");
});

test("Sandresky's index initial, student music and Princeton assignment stay distinct", async ({ page }) => {
  expect((await page.goto("./people/8b9ea5f9-8585-5365-91c0-bcb385544476/"))?.ok()).toBeTruthy();
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  const ensemble = earlier.getByRole("link", { name: "Dartmouth College Glee Club", exact: true });
  test.skip(!staged && !(await ensemble.count()), "Box 675 is not in this snapshot.");
  await expect(ensemble).toBeVisible();
  await expect(page.getByRole("region", { name: evidence })).toContainText("where the index gives M");
  await expect(earlier).toContainText("Actor occupational category");
  await expect(page.getByRole("region", { name: immediate })).toContainText("Arabic");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText(/Dartmouth|Harvard|Princeton/);
});

test("Sands's signed identity evidence does not attach the namesake bank or date a transfer", async ({ page }) => {
  expect((await page.goto("./people/73d98a8d-53c8-554b-b18d-2dd68761e669/"))?.ok()).toBeTruthy();
  const history = page.getByRole("region", { name: other });
  test.skip(!staged && !(await history.count()), "Box 675 is not in this snapshot.");
  await expect(history).toContainText("Field Artillery Reserve service");
  await expect(history.getByText("medium", { exact: true })).toHaveCount(3);
  await expect(page.getByRole("region", { name: evidence })).toContainText("May 31, 1944");
  for (const name of [immediate, civilian]) {
    await expect(page.getByRole("region", { name })).not.toContainText(/American National Bank|Field Artillery/);
  }
});

test("a coded filling-station category does not put Sander in Oil Companies", async ({ page }) => {
  expect((await page.goto("./people/61632266-2fe7-5c30-9cf8-60ba519916a0/"))?.ok()).toBeTruthy();
  const history = page.getByRole("region", { name: other });
  test.skip(!staged && !(await history.count()), "Box 675 is not in this snapshot.");
  await expect(history).toContainText("Filling-station and parking-lot attendants category");
  expect((await page.goto("./oil-companies/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("link", { name: "Robert J Sander", exact: true })).toHaveCount(0);
});
