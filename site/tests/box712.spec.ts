import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX712 !== "1" && !sources.includes("331573/full#page=63"),
  "Box 712 evidence is not in this public snapshot");

test("Box 712 preserves Simollari's two Army entry dates and the documented OSS assignment", async ({ page }) => {
  expect((await page.goto("./people/3ce317ad-0c2a-5aa2-b654-0056318b7409/"))?.ok()).toBeTruthy();
  const predecessor = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  await expect(predecessor).toContainText("U.S. Army service before OSS");
  const conflict = page.getByRole("region", { name: "Evidence conflicts" });
  await expect(conflict).toContainText("May 25, 1943");
  await expect(conflict).toContainText("June 12, 1943");
  await expect(page.getByRole("main")).toContainText("August 27, 1943");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("Cooks, except private family");
});

test("Box 712 retains James Simmons's regiment without claiming an immediate transfer", async ({ page }) => {
  expect((await page.goto("./people/b400f02a-cd59-593f-9c09-9edb100eb5cd/"))?.ok()).toBeTruthy();
  const earlier = page.getByRole("region", { name: "Other documented affiliations and occupations" });
  await expect(earlier).toContainText("15th Infantry");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("15th Infantry");
});

test("Box 712 leaves Clarence Simms's textiles category without the rejected namesake's employer", async ({ page }) => {
  expect((await page.goto("./people/d4d50f65-0385-5941-8e12-50a35f4b31ac/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: "Other documented affiliations and occupations" })).toContainText("Textile manufacturing occupations");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("Booster Produce Company");
});
