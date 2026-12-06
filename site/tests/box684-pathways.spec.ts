import { expect, test } from "@playwright/test";

const staged = process.env.BEFORE_OSS_EXPECT_BOX684 === "1";
const immediate = "Immediate pre-OSS affiliation";
const civilian = "Last civilian employer before service";
const earlier = /Earlier pre-OSS affiliations|Other documented affiliations and occupations/;

test("Schmitt's overlapping Chicago roles are not shown as a final employer or transfer", async ({ page }) => {
  expect((await page.goto("./people/fe7d32f6-0a70-5cf5-a57f-8515a9d9d945/"))?.ok()).toBeTruthy();
  const main = page.locator("main");
  test.skip(!staged && !(await main.getByText("Founding editor", { exact: true }).count()), "Box 684 is not in this snapshot.");
  await expect(main).toContainText("Western Reserve University");
  await expect(main).toContainText("The Journal of Modern History");
  await expect(main).toContainText("Army service during World War I");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("University of Chicago");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("University of Chicago");
  await expect(page.getByRole("region", { name: earlier }).first()).toContainText("University of Chicago");
});

test("Schlickenmaie's indexed name remains visible and the waiters category does not become an employer", async ({ page }) => {
  expect((await page.goto("./people/b1685556-2f90-53f4-bff3-bde745f8dd47/"))?.ok()).toBeTruthy();
  const main = page.locator("main");
  test.skip(!staged && !(await main.getByText("Waiters and waitresses, except private family", { exact: true }).count()), "Box 684 is not in this snapshot.");
  await expect(page.getByRole("heading", { level: 1, name: "Herbert W Schlickenmaie" })).toBeVisible();
  await expect(main).toContainText("H. W. Schlickenmaier");
  await expect(main).toContainText("Waiters and waitresses, except private family");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Waiters and waitresses");
});

test("Army reserve intake and Adolph Schmidt's education stay separate from civilian employment", async ({ page }) => {
  expect((await page.goto("./people/7dd68572-ec0d-5ee4-8946-45c1d8e4d121/"))?.ok()).toBeTruthy();
  test.skip(!staged && !(await page.getByText("Enlisted Reserve Corps intake", { exact: true }).count()), "Box 684 is not in this snapshot.");
  await expect(page.locator("main")).toContainText("Enlisted Reserve Corps intake");
  await expect(page.getByRole("region", { name: immediate })).not.toContainText("Reserve Corps");
  expect((await page.goto("./people/5b9db8ec-1bc3-5fd2-9b71-d965b5c376b7/"))?.ok()).toBeTruthy();
  await expect(page.getByRole("region", { name: civilian })).toContainText("Mellon National Bank");
  await expect(page.getByRole("region", { name: civilian })).not.toContainText("Harvard");
  await expect(page.locator("main")).toContainText("Graduate business student");
});
