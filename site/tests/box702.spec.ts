import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX702 !== "1" && !sources.includes("db2.pdf#page=10"),
  "Box 702 evidence is not in this public snapshot");
const last = "Last civilian employer before service";
const immediate = "Immediate pre-OSS affiliation";

test("Box 702 distinguishes Shepard's historical law firm from his undated OSS transfer", async ({ page }) => {
  expect((await page.goto("./people/a61bdbcc-dc42-5d3e-b264-5b0e82c7f24c/"))?.ok()).toBeTruthy();
  const firm = "Oppenheimer, Dickson, Hodgson, Brown & Donnelly";
  await expect(page.getByRole("region", { name: last }).getByRole("heading", { name: firm, exact: true })).toBeVisible();
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Oppenheimer");
  await expect(page.getByRole("heading", { name: "Yale University", exact: true })).toBeVisible();
  await expect(page.getByRole("region", { name: "Evidence and citations" }).getByText(/immediate pre-OSS affiliation of Gordon/)).toHaveCount(0);
  expect((await page.goto("./organizations/7e8d4bac-e5ee-5ce9-9c31-19454ad9edfd/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { level: 1, name: firm, exact: true })).toBeVisible();
});

test("Box 702 keeps Alfred's study, unnamed newspaper, and magazine distinct", async ({ page }) => {
  expect((await page.goto("./people/f880c129-7b9d-50ca-b42f-f27428f33b28/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { name: "Brooklyn College", exact: true })).toBeVisible();
  await expect(page.getByRole("heading", { name: "The Bridge World", exact: true })).toHaveCount(1);
  await expect(page.getByText("Employer not identified by the source.", { exact: true }).first()).toBeVisible();
  await expect(page.locator('a[href*="db2.pdf#page=10"]').first()).toBeVisible();
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("The Bridge World");
  expect((await page.goto("./people/6ab8415d-4168-5910-8cc4-84f42cff0e89/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { name: "The Bridge World", exact: true })).toHaveCount(0);
});

test("Box 702 keeps reported student status and Reserve intake out of employer results", async ({ page }) => {
  expect((await page.goto("./people/b1e52399-0aa4-5588-b6ca-154d1ad6bc64/"))?.ok()).toBeTruthy();
  await expect(page.getByText("Students (school not identified)", { exact: true }).first()).toBeVisible();
  await expect(page.locator('a[href*="100.1CL_SD.pdf#page=304"]').first()).toBeVisible();
  expect((await page.goto("./people/2e2ab3f0-c697-55b5-834f-1f2de6f07a71/"))?.ok()).toBeTruthy();
  await expect(page.getByText(/Enlisted Reserve Corps entry; first posting/).first()).toBeVisible();
  await expect(page.getByRole("region", { name: last })).not.toContainText("Police");
});
