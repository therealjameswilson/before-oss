import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX708 !== "1" && !sources.includes("005-5329_Hanshill_2011_FINAL_NR_nomination.pdf#page=21"),
  "Box 708 evidence is not in this public snapshot");
const immediate = "Immediate pre-OSS affiliation";

test("Box 708 shows Suhling’s qualified military predecessor separately from business", async ({ page }) => {
  expect((await page.goto("./people/32b61688-473e-5ef2-a5a2-2046a9a1cccb/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: immediate })).toContainText("8th Evacuation Hospital");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Suhling & Company");
  await expect(page.getByRole("heading", { name: "Suhling & Company, Inc.", exact: true })).toBeVisible();
  await expect(page.locator('a[href*="005-5329_Hanshill_2011_FINAL_NR_nomination.pdf#page=21"]').first()).toBeVisible();
});

test("Box 708 assigns the qualified New Korea role to Doosik Shynn only", async ({ page }) => {
  expect((await page.goto("./people/095eae2e-b340-5c04-a97b-15bd878cb87e/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { name: "The New Korea", exact: true })).toBeVisible();
  expect((await page.goto("./people/9280576d-2eb9-5f81-b2a9-c714835ad07c/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: "How the person appears in the index" })).toContainText("docume");
  await expect(page.getByRole("heading", { name: "The New Korea", exact: true })).toHaveCount(0);
});

test("Box 708 never treats two disputed cards as employment or Army intake", async ({ page }) => {
  for (const id of ["3e4c5958-fb47-54d0-a18d-494872be0efa", "ad438211-9b83-5907-9413-2d3342879c4a"]) {
    expect((await page.goto(`./people/${id}/`))?.ok()).toBeTruthy();
    await expect(page.getByRole("heading", { name: "United States Army", exact: true })).toHaveCount(0);
  }
});
