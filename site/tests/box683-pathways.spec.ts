import { expect, test } from "@playwright/test";

const staged = process.env.BEFORE_OSS_EXPECT_BOX683 === "1";
const earlier = /Earlier pre-OSS affiliations|Other documented affiliations and occupations/;
const civilian = "Last civilian employer before service";

test("Schlesinger's two wartime offices and student fellowship remain separate", async ({ page }) => {
  expect((await page.goto("./people/7f111cc6-d046-5eac-93ab-63f6387c204b/"))?.ok()).toBeTruthy();
  const immediate = page.getByRole("region", { name: "Immediate pre-OSS affiliation" });
  test.skip(!staged && !(await immediate.getByText("Writers Bureau, Domestic Branch", { exact: true }).count()), "Box 683 is not in this snapshot.");
  await expect(immediate).toContainText("Writers Bureau, Domestic Branch");
  await expect(immediate).toContainText("April 1943");
  await expect(immediate).not.toContainText("Peterhouse");
  await expect(page.getByRole("region", { name: earlier }).first()).toContainText("Office of Facts and Figures");
  await expect(page.locator("main")).toContainText("Henry Fellow");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Peterhouse");
  await expect(page.getByRole("link", { name: /The London Operation: Recollections of a Historian/ }).first()).toHaveAttribute("href", "https://znaci.org/00001/294.pdf#page=70");
});

test("the numbered Schiff files an Army observation; the unnumbered Schiff does not inherit it", async ({ page }) => {
  expect((await page.goto("./people/d4c32c6f-1691-5c06-85af-5a21fc012fa7/"))?.ok()).toBeTruthy();
  const intake = page.locator("main");
  test.skip(!staged && !(await intake.getByText("Army intake; first posting not established", { exact: true }).count()), "Box 683 is not in this snapshot.");
  await expect(intake).toContainText("Occupations in the manufacture of miscellaneous products");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("miscellaneous products");
  expect((await page.goto("./people/417c3e14-08fc-557e-9df8-717962661f4f/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { level: 1, name: "Robert M Schiff" })).toBeVisible();
  await expect(page.locator("main")).not.toContainText("Army intake; first posting not established");
  await expect(page).toHaveURL(/417c3e14-08fc-557e-9df8-717962661f4f\/$/);
});

test("reserve entry, spelling variant and separate civilian category stay visible", async ({ page }) => {
  expect((await page.goto("./people/ac61e02f-2e7d-5359-b0a3-1fdab0134f61/"))?.ok()).toBeTruthy();
  test.skip(!staged && !(await page.getByText("Enlisted Reserve Corps intake", { exact: true }).count()), "Box 683 is not in this snapshot.");
  await expect(page.locator("main")).toContainText("Enlisted Reserve Corps intake");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Draftsmen");
  expect((await page.goto("./people/42f4688e-a1ab-5ecd-a7a4-35e11dce4c6c/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("heading", { level: 1, name: "Louis A Schlafani" })).toBeVisible();
  await expect(page.locator("main")).toContainText("Louis A. Sclafani");
  await expect(page.locator("main")).toContainText("Construction occupations, not elsewhere classified");
});
