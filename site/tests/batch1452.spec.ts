import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX716 !== "1" && !sources.includes("ASU_General_Catalog_1932-1933"),
  "Batch 1452 evidence is not in this public snapshot");

test("Box 716 displays Selby Skinner's earlier teaching separately from his degree-date conflict", async ({ page }) => {
  expect((await page.goto("./people/e2091fc8-1b40-5fc6-80ba-f872a77d80c0/"))?.ok()).toBeTruthy();
  const earlier = page.getByRole("region", { name: "Earlier pre-OSS affiliations" });
  await expect(earlier).toContainText("Canton Christian College");
  await expect(earlier).toContainText("Arizona State Teachers College (Tempe)");
  const conflict = page.getByRole("region", { name: "Evidence conflicts" });
  await expect(conflict).toContainText("1932");
  await expect(conflict).toContainText("1933");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("Canton Christian College");
});

test("Box 716 separates Einar Skinnarland's dam work from his British SOE company", async ({ page }) => {
  expect((await page.goto("./people/17aaf245-c010-5293-9c13-d5d7521152ab/"))?.ok()).toBeTruthy();
  const other = page.getByRole("region", { name: "Other documented affiliations and occupations" });
  await expect(other).toContainText("Norwegian Independent Company");
  await expect(other).toContainText("Dam construction work after his return");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("Mårvatn");
});

test("Box 716 no longer treats intended French enlistment as actual military service", async ({ page }) => {
  expect((await page.goto("./people/4b69316a-508c-5861-ba82-40c916108f83/"))?.ok()).toBeTruthy();
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  await expect(immediate).not.toContainText("French Army");
  await expect(page.getByRole("main")).not.toContainText("Intended enlistment; actual service not documented");
});
