import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(!sources.includes("Bounded Box 725 exact and literal comparisons"), "Box 725 is not in this snapshot");

test("Box 725 cites Sunday B Smith's OSS order but does not imply oil-company employment", async ({ page }) => {
  expect((await page.goto("./people/da092c48-923d-5c64-8cbc-52f2c0791c8c/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Special Orders Number 9");
  await expect(page.getByRole("main")).toContainText("filling stations and parking lots");
  await expect(page.getByRole("region",{ name: "Immediate pre-OSS affiliation" })).not.toContainText("Reconnaissance");
  expect((await page.goto("./oil-companies/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).not.toContainText("Sunday B Smith");
});

test("Box 725 separates Warren J Smith's student category, reserve entry and wartime order", async ({ page }) => {
  expect((await page.goto("./people/b4c7ef21-37da-55d7-9fdc-90d0299ce416/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Enlisted Reserve Corps entry");
  await expect(page.getByRole("main")).toContainText("Student");
  await expect(page.getByRole("main")).toContainText("Special Orders Number 9");
  await expect(page.getByRole("region",{ name: "Last civilian employer before service" })).not.toContainText("Student");
  expect((await page.goto("./people/c846f651-e6d8-5f65-a725-b1fcb019c602/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region",{ name: "Evidence conflicts" })).toContainText("surname differs");
  await expect(page.getByRole("main")).not.toContainText("Special Orders Number 9");
});

test("Box 725 keeps the three Thomas R Smith filings and their evidence independent", async ({ page }) => {
  expect((await page.goto("./people/3c9ff555-1615-5324-b1b6-e25c40aa0e17/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Teachers (secondary school) and principals");
  expect((await page.goto("./people/e794dbca-f53d-5846-ac82-69643cd2de0f/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region",{ name: "Evidence conflicts" })).toContainText("differing given name and suffix");
  await expect(page.getByRole("main")).not.toContainText("Photoengravers");
  expect((await page.goto("./people/bb64788e-1247-50a2-8f5a-c0496897f046/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).not.toContainText("Teachers (secondary school) and principals");
  await expect(page.getByRole("main")).not.toContainText("Photoengravers");
});
