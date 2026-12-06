import { expect, test } from "@playwright/test";

test("Rosholt’s earlier jobs keep their uncertainty without displacing China News Service", async ({ page }) => {
  expect((await page.goto("./people/f1a99620-e303-539a-ba94-078972258bea/"))?.ok()).toBeTruthy();
  const conflict = page.getByRole("region", { name: "Evidence conflicts" });
  const caption = conflict.getByRole("heading", { name: /photograph caption gives summer 1940/ });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX661 !== "1" && !(await caption.count()), "Box 661 is not in this snapshot.");
  await expect(caption).toBeVisible();
  const other = page.getByRole("region", { name: "Other documented affiliations and occupations" });
  await expect(other.getByText("Work at his grandfather’s sawmill", { exact: true }).first()).toBeVisible();
  await expect(other.getByText("Sawmill worker", { exact: true }).first()).toBeVisible();
  await expect(other.getByRole("link", { name: "St. Olaf College", exact: true })).toBeVisible();
  await expect(page.getByRole("region", { name: "Last civilian employer before service" }))
    .toContainText("China News Service");
});

test("Harry and Barbara Rositzke keep different confidence and timing assessments", async ({ page }) => {
  expect((await page.goto("./people/ee7f5c2b-7c9b-51d3-95ad-5ff84b3be141/"))?.ok()).toBeTruthy();
  const civilian = page.getByRole("region", { name: "Last civilian employer before service" });
  const english = civilian.getByText("English instructor", { exact: true });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX661 !== "1" && !(await english.count()), "Box 661 is not in this snapshot.");
  await expect(english).toBeVisible();
  expect((await page.goto("./people/2d319e2b-a254-5f82-93d1-120e6a1e2964/"))?.ok()).toBeTruthy();
  const other = page.getByRole("region", { name: "Other documented affiliations and occupations" });
  await expect(other.getByText("Listed in 1943; dates relative to OSS unknown", { exact: true })).toBeVisible();
  await expect(page.getByRole("region", { name: "Last civilian employer before service" }))
    .not.toContainText("University of Rochester");
});

test("Chester Rosinski's digit conflict is shown without a claimed earlier employer", async ({ page }) => {
  expect((await page.goto("./people/a9f99e5f-7050-5cee-b7e6-c258bd9e0465/"))?.ok()).toBeTruthy();
  const conflict = page.getByRole("region", { name: "Evidence conflicts" });
  const text = conflict.getByRole("heading", { name: /one differs by one digit/ });
  test.skip(process.env.BEFORE_OSS_EXPECT_BOX661 !== "1" && !(await text.count()), "Box 661 is not in this snapshot.");
  await expect(text).toBeVisible();
  await expect(page.getByRole("region", { name: "Last civilian employer before service" }))
    .toContainText("No reliable pre-OSS employer");
});
