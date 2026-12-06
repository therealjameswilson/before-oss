import { readFileSync } from "node:fs";
import { expect, test } from "@playwright/test";

const sources = readFileSync(new URL("../src/data/generated/sources.json", import.meta.url), "utf8");
test.skip(process.env.BEFORE_OSS_EXPECT_BOX701 !== "1" && !sources.includes("104-10165-10143.pdf#page=76"),
  "Box 701 evidence is not in this public snapshot");
const last = "Last civilian employer before service";
const immediate = "Immediate pre-OSS affiliation";

test("Box 701 separates Sheeline's student editorial work and his Air Forces assignment", async ({ page }) => {
  expect((await page.goto("./people/fce2cdd5-a5e3-59aa-b01a-64eb0284a154/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { name: "The Harvard Crimson", exact: true })).toBeVisible();
  await expect(page.getByRole("region", { name: immediate })).toContainText("United States Army Air Forces");
  await expect(page.getByRole("region", { name: last })).not.toContainText("Harvard");
  await expect(page.locator('a[href*="104-10165-10143.pdf#page=76"]').first()).toBeVisible();
});

test("Box 701 keeps Sheeler's student status distinct from the Army card and civilian code", async ({ page }) => {
  expect((await page.goto("./people/5aee1959-50fe-5d56-a0f0-3bd469bb52e2/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { name: "Harvard University", exact: true })).toHaveCount(1);
  await expect(page.getByRole("region", { name: immediate })).toContainText("student in further linguistic study");
  await expect(page.getByRole("region", { name: last })).not.toContainText("Harvard");
  await expect(page.getByText("Ticket, station, and express agents, transportation", { exact: true }).first()).toBeVisible();
});

test("Box 701 preserves Charles's two source rows and withholds unresolved speculative work", async ({ page }) => {
  expect((await page.goto("./people/8a07b7a9-b2e5-5ea0-bc47-021df641535e/"))?.ok()).toBeTruthy();
  await expect(page.getByText(/Rows 33 and 34 repeat/)).toBeVisible();
  for (const id of ["b30e376c-848b-5d18-9d2a-a2065457a5b7", "2f09ffb4-a915-5a30-8092-14ec955aec10"]) {
    expect((await page.goto(`./people/${id}/`))?.ok()).toBeTruthy();
    await expect(page.getByRole("heading", { name: "Douglas G Shearer", exact: true })).toBeVisible();
    await expect(page.locator("main")).not.toContainText("MGM");
    await expect(page.locator("main")).not.toContainText("Metro-Goldwyn-Mayer");
  }
});
