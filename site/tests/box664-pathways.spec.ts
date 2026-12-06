import { expect, test } from "@playwright/test";

test("Alvin Rowe’s documented diplomatic postings do not imply an OSS transfer", async ({ page }) => {
  expect((await page.goto("./people/8c31386d-898e-57f5-b6f9-afe24d84f85b/"))?.ok()).toBeTruthy();
  const other = page.getByRole("region", { name: "Other documented affiliations and occupations" });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX664 !== "1" && !(await other.count()), "Box 664 is not in this snapshot.");
  await expect(other).toContainText("Bluefields");
  await expect(other).toContainText("Bogotá");
  await expect(other).toContainText("Kobe");
  await expect(other).toContainText("Managua");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("Managua");
  const civilian = page.getByRole("region", { name: "Last civilian employer before service" });
  await expect(civilian).toContainText("United States Department of State");
  await expect(civilian).toContainText("1942-08-11");
});

test("Princeton remained distinct from David Rowe’s qualified COI posting", async ({ page }) => {
  expect((await page.goto("./people/0ae56377-47e6-5278-8c31-e6e10fbff78e/"))?.ok()).toBeTruthy();
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  const coi = immediate.getByRole("link", { name: "Office of the Coordinator of Information", exact: true });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX664 !== "1" && !(await coi.count()), "Box 664 is not in this snapshot.");
  await expect(coi).toBeVisible();
  await expect(immediate).toContainText("exact transition into formal OSS unresolved");
  const civilian = page.getByRole("region", { name: "Last civilian employer before service" });
  await expect(civilian).toContainText("Princeton University");
  await expect(civilian).not.toContainText("Coordinator of Information");
});

test("Morton Royse’s April 1942 affiliation is with the OSS predecessor", async ({ page }) => {
  expect((await page.goto("./people/7235ed9e-6b23-5081-bcda-78b787ab7bd8/"))?.ok()).toBeTruthy();
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  const coi = immediate.getByRole("link", { name: "Office of the Coordinator of Information", exact: true });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX664 !== "1" && !(await coi.count()), "Box 664 is not in this snapshot.");
  await expect(coi).toBeVisible();
  await expect(immediate).toContainText("April 1942; it passed to OSS June 13, 1942");
  await expect(page.getByRole("region", { name: "Earlier pre-OSS affiliations" })).toContainText("Federal Writers");
});
