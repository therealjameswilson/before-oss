import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX704 !== "1" && !sources.includes("WRAP_Theses_Ma_2019.pdf#page=160"),
  "Box 704 evidence is not in this public snapshot");
const last = "Last civilian employer before service";
const immediate = "Immediate pre-OSS affiliation";
const evidence = "Evidence and citations";

test("Box 704 shows Bowden Sherrod’s petroleum grouping without inventing an employer", async ({ page }) => {
  const id = "5cd1c35e-6d36-5924-b56d-ee9bc4bf5144";
  expect((await page.goto(`./people/${id}/`))?.ok()).toBeTruthy();
  await expect(page.getByText("Occupations in production of petroleum", { exact: true }).first()).toBeVisible();
  await expect(page.getByRole("region", { name: last })).not.toContainText("production of petroleum");
  expect((await page.goto("./oil-companies/"))?.ok()).toBeTruthy();
  await expect(page.locator(`a[href*="${id}"]`)).toHaveCount(0);
});

test("Box 704 retains Becker as last civilian work without claiming a direct transfer", async ({ page }) => {
  expect((await page.goto("./people/91e3e442-b31e-5359-9e6e-e87c2a080845/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: last })).toContainText("elected vice president in 1935");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Becker");
  await expect(page.getByRole("heading", { name: "Cornell University", exact: true })).toBeVisible();
});

test("Box 704 keeps Sherriff’s wartime chronology open and Shestople’s identity evidence separate", async ({ page }) => {
  expect((await page.goto("./people/65c9654c-3d56-578c-9dbd-f30b6e5bc6f4/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { name: "Rockford College", exact: true })).toBeVisible();
  await expect(page.getByRole("heading", { name: "Wesleyan College", exact: true })).toBeVisible();
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Wesleyan College");
  expect((await page.goto("./people/13b10031-f321-5480-a334-61af96397b63/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: evidence })).toContainText("November 1945");
  await expect(page.getByRole("region", { name: last })).not.toContainText("Field Photographic");
});
