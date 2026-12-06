import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX705 !== "1" && !sources.includes("cubanc6714_b277t01_0848_3.pdf#page=18"),
  "Box 705 evidence is not in this public snapshot");
const last = "Last civilian employer before service";
const immediate = "Immediate pre-OSS affiliation";

test("Box 705 distinguishes the research assistant from the Berkeley student", async ({ page }) => {
  expect((await page.goto("./people/db07cc9b-4624-59dc-a0ed-812a14d3978d/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: last })).toContainText("Japanese American Evacuation and Resettlement Study");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Resettlement Study");
  await expect(page.locator('a[href*="cubanc6714_b277t01_0848_3.pdf#page=18"]').first()).toBeVisible();
});

test("Box 705 shows Shils’s prior social work without a guessed employer", async ({ page }) => {
  expect((await page.goto("./people/61638d98-2b07-50f1-b1fd-ee8f1254c3e6/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: last })).toContainText("University of Chicago");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("University of Chicago");
  await expect(page.getByText("Social worker in New York and then Chicago", { exact: true }).first()).toBeVisible();
  await expect(page.getByRole("heading", { name: "University of Pennsylvania", exact: true })).toBeVisible();
});

test("Box 705 separates the two Shields profiles and never imports the two conflicted cards", async ({ page }) => {
  expect((await page.goto("./people/049bc775-6e28-57a0-afec-f798c76b268b/"))?.ok()).toBeTruthy();
  await expect(page.getByText("Welders and flame cutters", { exact: true }).first()).toBeVisible();
  expect((await page.goto("./people/f46f2ff7-44a9-591d-b7ba-c4605f17e3a5/"))?.ok()).toBeTruthy();
  await expect(page.getByText("Engineers, civil", { exact: true }).first()).toBeVisible();
  for (const id of ["36bc514a-b9f2-5a00-90dd-c605e7dceff1", "93df4c98-0e4d-516d-b2f7-620ae5c6eee5"]) {
    expect((await page.goto(`./people/${id}/`))?.ok()).toBeTruthy();
    await expect(page.getByRole("region", { name: "Evidence conflicts" })).toBeVisible();
    await expect(page.getByRole("heading", { name: "United States Army", exact: true })).toHaveCount(0);
  }
});
