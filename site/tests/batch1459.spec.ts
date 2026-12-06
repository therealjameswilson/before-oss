import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(!sources.includes("Bounded Box 723 comparisons"), "Box 723 is not in this snapshot");

test("Box 723 keeps the two Howard Smith Army records separate", async ({ page }) => {
  expect((await page.goto("./people/ef7f9746-be90-564e-b2d1-d4dc57cfbf99/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Farm hands, general farms");
  await expect(page.getByRole("main")).not.toContainText("Decorators and window dressers");
  expect((await page.goto("./people/9305644e-88f3-556e-8f26-d32d2bc666e3/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Decorators and window dressers");
  await expect(page.getByRole("main")).not.toContainText("Farm hands, general farms");
});

test("Box 723 distinguishes the reserve entry, student category and employment", async ({ page }) => {
  expect((await page.goto("./people/4479d86b-9fc9-5d99-84b1-07765318f69a/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("Enlisted Reserve Corps entry");
  await expect(page.getByRole("main")).toContainText("Student (civilian classification)");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("Reserve Corps");
  await expect(page.getByRole("region", { name: "Last civilian employer before service" })).not.toContainText("Student");
});

test("Box 723 preserves the Jesse Smith conflict without publishing the occupation", async ({ page }) => {
  expect((await page.goto("./people/c11f411d-69ee-530b-9aba-fccd1e1bd4bf/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: "Evidence conflicts" })).toContainText("surname differs");
  await expect(page.getByRole("main")).not.toContainText("Chauffeurs and drivers");
});

test("Box 723 distinguishes an oil-related occupation from a named oil employer", async ({ page }) => {
  expect((await page.goto("./people/a8f0b92a-a130-5abb-8479-431ce6d9166b/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).toContainText("miscellaneous petroleum and coal products");
  expect((await page.goto("./oil-companies/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("main")).not.toContainText("Jack C Smith");
});

test("Box 723 keeps the out-of-sequence printed name and does not assign a namesake's study", async ({ page }) => {
  expect((await page.goto("./people/94e9842e-05f1-5794-a1fb-3f2005d23840/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { level: 1 })).toHaveText("Mehlon B Smith");
  await expect(page.getByRole("main")).toContainText("723");
  await expect(page.getByRole("main")).toContainText("435");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("Reed");
});
