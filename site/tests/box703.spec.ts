import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX703 !== "1" && !sources.includes("GPO-CRECB-1924-pt1-v65-13.pdf#page=2"),
  "Box 703 evidence is not in this public snapshot");
const last = "Last civilian employer before service";
const immediate = "Immediate pre-OSS affiliation";

test("Box 703 shows Shepardson’s employers separately from his school and board roles", async ({ page }) => {
  expect((await page.goto("./people/3f476b5c-bf12-532d-8879-1646130029e0/"))?.ok()).toBeTruthy();
  for (const name of ["United States Shipping Board", "International Railways of Central America", "Bates International Bag Co.", "Harvard Law School"]) {
    await expect(page.getByRole("heading", { name, exact: true })).toBeVisible();
  }
  await expect(page.getByRole("region", { name: last })).not.toContainText("International Railways");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("United States Embassy");
  await expect(page.locator('a[href*="GPO-CRECB-1924-pt1-v65-13.pdf#page=2"]').first()).toBeVisible();
});

test("Box 703 qualifies Shera’s COI pathway without burying the documented Library of Congress role", async ({ page }) => {
  expect((await page.goto("./people/99c59741-0680-5320-8b6c-c451cdcba6b2/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: last })).toContainText("Supervisor, Census Library Project");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Library of Congress");
  await expect(page.getByRole("heading", { name: "Coordinator of Information", exact: true })).toBeVisible();
  await expect(page.getByText("Reported assignment to the OSS predecessor", { exact: true }).first()).toBeVisible();
  await expect(page.locator('a[href*="crl-10115.pdf#page=2"]').first()).toBeVisible();
});

test("Box 703 withholds the unmatched Sherack card and keeps the Sheperd spelling", async ({ page }) => {
  expect((await page.goto("./people/453522c1-2c50-5051-a607-cd386229b10a/"))?.ok()).toBeTruthy();
  await expect(page.getByText(/wholly different Army surname/).first()).toBeVisible();
  await expect(page.getByRole("heading", { name: "United States Army", exact: true })).toHaveCount(0);
  expect((await page.goto("./people/d5ed9f49-285c-5854-9ad3-15caaeadb3f0/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { level: 1, name: "Cleatus E Sheperd", exact: true })).toBeVisible();
  await expect(page.getByText("Students (school not identified)", { exact: true }).first()).toBeVisible();
});
