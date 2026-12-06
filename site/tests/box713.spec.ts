import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX713 !== "1" && !sources.includes("iv4427-1931-313-0001.pdf"),
  "Box 713 evidence is not in this public snapshot");

test("Box 713 shows Simons's earlier appointments without assuming an immediate OSS transfer", async ({ page }) => {
  expect((await page.goto("./people/8dc403c5-f442-581c-9112-2a9dba40f025/"))?.ok()).toBeTruthy();
  const earlier = page.getByRole("region", { name: "Other documented affiliations and occupations" });
  await expect(earlier).toContainText("Acting regional president, Stettin");
  await expect(earlier).toContainText("Regional president, Liegnitz");
  await expect(earlier).toContainText("Professor of political science and international relations");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("New School");
  await expect(page.getByRole("region", { name: "Evidence conflicts" })).toContainText("1922");
});

test("Box 713 distinguishes the two Alfred Simon cards", async ({ page }) => {
  expect((await page.goto("./people/866e4bc5-0439-535a-8f85-8827eaf0a4ef/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Mechanics and repairmen");
  await expect(page.getByRole("main")).not.toContainText("Student category; school not identified");
  expect((await page.goto("./people/cb86bafe-d0da-56cf-81c0-4726696b7f85/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Student category; school not identified");
  await expect(page.getByRole("main")).not.toContainText("Mechanics and repairmen");
});

test("Box 713 does not turn Simonelli's post-dissolution card into an earlier affiliation", async ({ page }) => {
  expect((await page.goto("./people/92eaa7a4-c385-5b86-a5b9-0ba2f0dd9524/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: "Evidence and citations" })).toContainText("January 1946");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("Army intake");
});
