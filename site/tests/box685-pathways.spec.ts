import { expect, test } from "@playwright/test";

const staged = process.env.BEFORE_OSS_EXPECT_BOX685 === "1";
const civilian = "Last civilian employer before service";
const immediate = "Immediate pre-OSS affiliation";

test("Schnabel's cast credits do not establish a studio or theater as the final employer", async ({ page }) => {
  expect((await page.goto("./people/07d68c4c-f757-5f8c-877e-456b26b4aa00/"))?.ok()).toBeTruthy();
  const main = page.locator("main");
  test.skip(!staged && !(await main.getByText("Repertory actor; Charles in As You Like It", { exact: true }).count()), "Box 685 is not in this snapshot.");
  await expect(main).toContainText("Old Vic Company");
  await expect(main).toContainText("Actor as Nicholas Jorga in Glamour Preferred");
  await expect(main).toContainText("Actor as the Purser in Journey into Fear");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Old Vic");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Journey into Fear");
});

test("Schmitz's October entry is separate from the June commission and OSS assignment", async ({ page }) => {
  expect((await page.goto("./people/d469a280-1e8e-59c0-bf34-8d3f673e91db/"))?.ok()).toBeTruthy();
  const main = page.locator("main");
  test.skip(!staged && !(await main.getByText("Army entry; initial posting not stated", { exact: true }).count()), "Box 685 is not in this snapshot.");
  await expect(main).toContainText("Army entry; initial posting not stated");
  const next = page.getByRole("region", { name: immediate });
  await expect(next).toContainText("OSS assignment June 23");
  await expect(next).not.toContainText("October 1942 Army entry");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Infantry OCS");
});

test("reserve intake and reported recruitment do not become employer or commissioning claims", async ({ page }) => {
  expect((await page.goto("./people/59f204f9-dfc8-5603-9048-34724092e637/"))?.ok()).toBeTruthy();
  test.skip(!staged && !(await page.getByText("Enlisted Reserve Corps intake", { exact: true }).count()), "Box 685 is not in this snapshot.");
  await expect(page.locator("main")).toContainText("Laboratory technicians and assistants");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Laboratory");
  expect((await page.goto("./people/bcf44f3d-8bee-56ae-acb8-b30d16b542cf/"))?.ok()).toBeTruthy();
  await expect(page.locator("main")).toContainText("Reported October 23, 1942");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Mechanic recruit");
});
