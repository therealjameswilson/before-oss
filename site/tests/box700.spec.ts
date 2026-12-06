import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX700 !== "1" && !sources.includes("530676.pdf#page=26"),
  "Box 700 evidence is not in this public snapshot");
const last = "Last civilian employer before service";
const immediate = "Immediate pre-OSS affiliation";
const evidence = "Evidence and citations";

test("Box 700 keeps Sharrar on the oil company page with corrected primary citations", async ({ page }) => {
  expect((await page.goto("./people/ca8ef372-f24e-56ae-8b8e-8f5571ff73fe/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { name: "Humble Oil and Refining Company", exact: true })).toBeVisible();
  await expect(page.getByRole("region", { name: last })).not.toContainText("Humble Oil");
  await expect(page.locator('a[href*="269135.pdf#page=92"]').first()).toBeVisible();
  await expect(page.locator('a[href*="530676.pdf#page=26"]').first()).toBeVisible();
  await expect(page.getByRole("region", { name: evidence })).toContainText("Acting Dean");
  expect((await page.goto("./oil-companies/"))?.ok()).toBeTruthy();
  await expect(page.locator('a[href*="ca8ef372-f24e-56ae-8b8e-8f5571ff73fe"]').first()).toBeVisible();
});

test("Box 700 separates Doris’s schooling and Shaw’s British service from civilian employment", async ({ page }) => {
  expect((await page.goto("./people/6cf300e3-bf39-5847-a2ab-50c7320d26cd/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { name: "Montgomery Blair High School", exact: true })).toBeVisible();
  await expect(page.getByRole("region", { name: last })).not.toContainText("Montgomery Blair High School");
  expect((await page.goto("./people/38f509ac-ab7c-552b-94ed-5f65907afc26/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { name: "Farm Hall", exact: true })).toBeVisible();
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Farm Hall");
  await expect(page.getByRole("region", { name: evidence })).toContainText("501 Squadron");
});

test("Box 700 never applies the lower William Shaul card to the upper entry", async ({ page }) => {
  expect((await page.goto("./people/dcdeab11-47b7-5a6a-bfbb-28f8f8d4e416/"))?.ok()).toBeTruthy();
  await expect(page.getByText("Clerks, general office", { exact: true }).first()).toBeVisible();
  expect((await page.goto("./people/48e08cb7-9350-5cb0-a6f3-c41c7f29eda5/"))?.ok()).toBeTruthy();
  await expect(page.getByText(/different surname, not a spelling or spacing variant/).first()).toBeVisible();
  await expect(page.getByText("Clerks, general office", { exact: true })).toHaveCount(0);
});
