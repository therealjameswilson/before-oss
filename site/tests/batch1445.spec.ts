import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX709 !== "1" && !sources.includes("Intel-Officers-Bookshelf-60.4.pdf#page=19"),
  "Box 709 evidence is not in this public snapshot");

test("Box 709 preserves Sichel's three distinct civilian and military contexts", async ({ page }) => {
  expect((await page.goto("./people/a2d66764-90d0-5d8d-8102-30c2e0b03ba1/"))?.ok()).toBeTruthy();
  const immed = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  const civilian = page.getByRole("region", { name: "Last civilian employer before service" });
  await expect(immed).toContainText("Medical Corps");
  await expect(civilian).toContainText("Stock clerk for a shoe wholesaler");
  await expect(civilian).not.toContainText("Sichel Söhne");
  await expect(page.getByRole("heading", { name: "H. Sichel Söhne", exact: true })).toBeVisible();
  await expect(page.locator('a[href*="Intel-Officers-Bookshelf-60.4.pdf#page=19"]').first()).toBeVisible();
  expect((await page.goto("./people/1bf7bd5e-a790-51d0-9a46-e6046cab07f2/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { name: "H. Sichel Söhne", exact: true })).toHaveCount(0);
  await expect(page.locator("main")).not.toContainText("Stock clerk for a shoe wholesaler");
});

test("Box 709 does not cross-attribute shared or conflicting Army evidence", async ({ page }) => {
  for (const id of ["e2c2a68f-b353-5669-8aec-ea4b0eafad7f", "eef014f1-5e66-5461-b4b8-e0eac04817cd", "68e503f5-ee9c-59cb-a036-089db085afa2"]) {
    expect((await page.goto(`./people/${id}/`))?.ok()).toBeTruthy();
    await expect(page.getByRole("heading", { name: "United States Army", exact: true })).toHaveCount(0);
  }
});

test("Box 709 keeps Sidley's government stenography out of the immediate-affiliation section", async ({ page }) => {
  expect((await page.goto("./people/2de983df-9b40-593f-9277-63a3c13e6755/"))?.ok()).toBeTruthy();
  await expect(page.locator("main")).toContainText("Government stenographer (agency unconfirmed)");
  await expect(page.getByRole("region", { name: "Immediate pre-OSS affiliation" })).not.toContainText("stenographer");
});

test("Box 709 distinguishes Sibley's automobile manufacturing category from aircraft construction", async ({ page }) => {
  expect((await page.goto("./people/442c3d73-8804-5796-a788-91adb4fc15bf/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { name: "Semiskilled automobile manufacturing, not elsewhere classified", exact: true })).toBeVisible();
  await expect(page.getByRole("heading", { name: /aircraft/ })).toHaveCount(0);
});
